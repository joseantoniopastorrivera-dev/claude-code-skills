"""Normalizes document and folder names to lowercase with hyphens in git repos.

Usage:
    python normalize.py <root> [--output plan.md]          # dry run, writes the plan
    python normalize.py <root> --execute [--log log.json]  # renames with git mv
    python normalize.py <root> --references log.json       # updates paths in the .md files

<root> can be one repo or a folder that contains several repos.
"""
import argparse
import collections
import json
import os
import posixpath
import re
import subprocess
import sys
import unicodedata
from urllib.parse import unquote

DOCUMENTS = {'.pdf', '.doc', '.docx', '.odt', '.ods', '.odp', '.ppt', '.pptx',
             '.xls', '.xlsx', '.rtf', '.epub'}
# Folders whose exact name matters to a tool: neither they nor their contents are touched.
# Those that start with a dot (.github, .mvn, .husky…) are never touched either.
UNTOUCHABLE = {'src', 'assets', 'packages', 'projectsettings', 'node_modules', 'target', 'bin',
               'obj', 'docs', 'site', 'venv', '__pycache__'}


def normalize(name, extension=''):
    """'UT1.2 Gestión C#.pdf' and 'UT1.2 Gestión #C.pdf' -> 'ut1-2-gestion-csharp.pdf'"""
    # C# written either way, as a whole word: '#Corrección' is not C#
    name = re.sub(r'(?i)\bc#|#c\b', 'csharp', name)
    name = re.sub(r'(?<=[^\W\d_])#(?!\w)', 'sharp', name)  # 'F#', but not 'Tema #3'
    name = unicodedata.normalize('NFKD', name).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', name).strip('-') + extension.lower()


def loses_letters(name):
    """True if the rule leaves nothing ('¿¿') or drops letters with no Latin form ('日本語', 'Тема 2')."""
    return not normalize(name) or any(
        c.isalpha() and not unicodedata.normalize('NFKD', c).encode('ascii', 'ignore') for c in name)


def git(repo, *args):
    return subprocess.run(['git', '-C', repo, '-c', 'core.quotepath=off', *args],
                          capture_output=True)


def is_repo(path):
    """In a worktree or a submodule .git is a file, not a folder."""
    return os.path.exists(os.path.join(path, '.git'))


def repos_under(root):
    if not os.path.isdir(root):
        sys.exit(f'{root}: no such folder. Nothing has been renamed.')
    repos = [root] if is_repo(root) else sorted(
        os.path.join(root, d) for d in os.listdir(root) if is_repo(os.path.join(root, d)))
    if not repos:
        sys.exit(f'{root}: no git repo here or one level below. Nothing has been renamed.')
    for repo in repos:  # a .git that git cannot read would look like a repo without files
        r = git(repo, 'status', '--porcelain')
        if r.returncode:
            sys.exit(f'{repo}: {r.stderr.decode("utf-8", "replace").strip()}. Nothing has been renamed.')
    return repos


def package_folders(repo, files):
    """Folders that form a Java package (package x.y;) or a Python one (__init__.py)."""
    packages = set()
    for f in files:
        folder = os.path.dirname(f)
        if f.endswith('__init__.py'):
            packages.add(folder)
        elif f.endswith('.java'):
            with open(os.path.join(repo, f), encoding='utf-8', errors='ignore') as fh:
                m = re.search(r'^\s*package\s+([\w.]+)\s*;', fh.read(2000), re.M)
            if m:
                segments, parts = m.group(1).split('.'), folder.split('/')
                if parts[-len(segments):] == segments:
                    for i in range(len(segments)):
                        packages.add('/'.join(parts[:len(parts) - i]))
    return packages


def plan(repo):
    """Returns (file renames, folder renames, collisions, names kept because they would lose letters)."""
    files = [f for f in git(repo, 'ls-files', '-z').stdout.decode('utf-8').split('\0') if f]
    folders = {'/'.join(f.split('/')[:i]) for f in files for i in range(1, f.count('/') + 1)}
    packages = package_folders(repo, files)

    def untouchable(path):
        return any(p.startswith('.') or p.lower() in UNTOUCHABLE for p in path.split('/'))

    r_files, kept = {}, []
    for f in files:
        base, ext = os.path.splitext(os.path.basename(f))
        if ext.lower() in DOCUMENTS and normalize(base, ext) != base + ext \
                and not untouchable(os.path.dirname(f)):
            if loses_letters(base):
                kept.append(f)
            else:
                r_files[f] = normalize(base, ext)
    r_folders = {}
    for c in folders:
        name = c.split('/')[-1]
        if normalize(name) != name and c not in packages and not untouchable(c):
            if loses_letters(name):
                kept.append(c)
            else:
                r_folders[c] = normalize(name)

    # Collision: two items in the same parent end up with the same name (case-insensitive)
    target = collections.defaultdict(list)
    for item in set(files) | folders:
        parent, name = os.path.split(item)
        new = r_files.get(item) or r_folders.get(item) or name
        target[(parent, new.lower())].append(item)
    collisions = [v for v in target.values() if len(v) > 1]
    return r_files, r_folders, collisions, sorted(kept)


def move(repo, old, new):
    """git mv in two steps: on Windows a case-only change is not detected in one."""
    temporary = old + '.__tmp_rename__'
    r = git(repo, 'mv', old, temporary)
    if r.returncode:
        return r.stderr.decode('utf-8', 'replace').strip()
    # An empty or ignored folder: git does not report it, and git mv would move the item into it
    if os.path.lexists(os.path.join(repo, new)):
        git(repo, 'mv', temporary, old)
        return f'{new} already exists, not renamed'
    r = git(repo, 'mv', temporary, new)
    if r.returncode:
        git(repo, 'mv', temporary, old)
        return r.stderr.decode('utf-8', 'replace').strip()
    return None


def dry_run(root, output):
    lines, total_f, total_c = [], 0, 0
    for repo in repos_under(root):
        r_f, r_c, collisions, kept = plan(repo)
        if not (r_f or r_c or collisions or kept):
            continue
        total_f, total_c = total_f + len(r_f), total_c + len(r_c)
        lines.append(f'\n## {os.path.basename(repo)}: {len(r_f)} files, {len(r_c)} folders\n')
        for c in collisions:
            lines.append(f'- ⚠️ COLLISION (the repo will be skipped): {", ".join(map(repr, c))}')
        lines += [f'- NOT RENAMED (letters with no Latin form: the user chooses a name): `{k}`' for k in kept]
        lines += [f'- `{c}` → `{n}`' for c, n in sorted(r_c.items())]
        lines += [f'- `{f}` → `{n}`' for f, n in sorted(r_f.items())]
    header = f'# Rename plan\n\n**Total: {total_f} files and {total_c} folders.**\n'
    with open(output, 'w', encoding='utf-8') as fh:
        fh.write(header + '\n'.join(lines) + '\n')
    print(f'Plan in {output}: {total_f} files, {total_c} folders. Nothing has been moved.')


def execute(root, log):
    """Returns the errors: the repos that were skipped and the items git could not move."""
    if not os.path.isdir(os.path.dirname(os.path.abspath(log))):  # found out before renaming, not after
        sys.exit(f'{log}: its folder does not exist. Nothing has been renamed.')
    result, errors = {}, []
    for repo in repos_under(root):
        if git(repo, 'status', '--porcelain').stdout.strip():
            errors.append(f'{repo}: has uncommitted changes, skipped')
            continue
        r_f, r_c, collisions, kept = plan(repo)
        if collisions:
            errors.append(f'{repo}: collisions {collisions}, skipped')
            continue
        done = []
        # Files first, then folders from deepest to shallowest:
        # that way the parent path is still the original one when each item is moved.
        order = list(r_f.items()) + sorted(r_c.items(), key=lambda x: -x[0].count('/'))
        for old, name in order:
            parent = os.path.dirname(old)
            new = f'{parent}/{name}' if parent else name
            error = move(repo, old, new)
            if error:
                errors.append(f'{repo}: {old}: {error}')
            else:
                done.append((old, new))
        result[repo] = done
        print(f'{os.path.basename(repo)}: {len(done)} renamed')
        for k in kept:
            print(f'NOT RENAMED {k}: letters with no Latin form')
    with open(log, 'w', encoding='utf-8') as fh:
        json.dump({'renamed': result, 'errors': errors}, fh, ensure_ascii=False, indent=1)
    for e in errors:
        print('ERROR', e)
    print(f'Log in {log}')
    return errors


def old_items(repo, renames):
    """{old path: current path} of every tracked file and folder of a repo already renamed."""
    back = {posixpath.join(posixpath.dirname(o), n): o for o, n in renames.items()}
    items = {}
    for f in git(repo, 'ls-files', '-z').stdout.decode('utf-8').split('\0'):
        old = now = ''
        for name in f.split('/') if f else []:
            old, now = posixpath.join(old, name), posixpath.join(now, name)
            old = back.get(old, old)  # the log joins the old parent and the new name
            items[old] = now
    return items


def new_link(link, folder, renames):
    """Target of a Markdown link with the new names. `folder` is where the .md file was before."""
    path = re.split(r'[?#]', link)[0]
    parts = path.split('/')
    names = [unquote(part) for part in parts]  # links write the spaces as %20
    for i, name in enumerate(names):
        so_far = '/'.join(names[:i + 1])
        old = posixpath.normpath(so_far.lstrip('/') if path.startswith('/') else posixpath.join(folder, so_far))
        if old in renames and posixpath.basename(old) == name:
            parts[i] = renames[old]
    return '/'.join(parts) + link[len(path):]


def references(log):
    """Replaces old names with new ones in the .md files: link targets and paths inside `code`.

    A link says exactly which file it points to. A name inside `code` is replaced if nothing else
    in the repo is still called that; if something is, only when its path tells them apart.
    """
    with open(log, encoding='utf-8') as fh:
        data = json.load(fh)
    # Logs written by version 1 use the Spanish key
    data = data.get('renamed', data.get('renombrados', {}))
    for repo, done in data.items():
        if not done:
            continue
        renames = {o: posixpath.basename(n) for o, n in done}
        mapping = {posixpath.basename(o): n for o, n in renames.items()}
        items = old_items(repo, renames)
        untouched = {posixpath.basename(o) for o in items if o not in renames}
        # 'Mi Tema 1.pdf' kept its name: found whole, so that 'Tema 1.pdf' is not replaced inside it
        names = set(mapping) | {u for u in untouched if any(o in u for o in mapping)}
        pattern = re.compile(r'(?<![^/`"\s])(' + '|'.join(map(re.escape, sorted(names, key=len, reverse=True)))
                             + r')(?=[/`"\s]|$)')
        for old_md, f in items.items():
            path = os.path.join(repo, f)
            if not f.endswith('.md') or not os.path.isfile(path):
                continue
            folder, doubts = posixpath.dirname(old_md), set()

            def new_name(m):
                name = m.group(1)
                if name not in mapping:
                    return name
                if name not in untouched:
                    return mapping[name]
                # Something else has this name: look for the longest path, up to here, that exists
                before = m.string[:m.start()]
                for start in [0] + [s.end() for s in re.finditer(r'[`"\s]', before)]:
                    for base in (folder, ''):
                        old = posixpath.normpath(posixpath.join(base, before[start:] + name))
                        if old in items:
                            return renames.get(old, name)
                doubts.add(name)
                return name

            with open(path, encoding='utf-8', newline='') as fh:
                text = fh.read()
            new = re.sub(r'(?<=\]\()(<[^<>\n]+>|(?:[^\s()<>]|\([^\s()]*\))+)',
                         lambda m: re.sub(r'[^<>]+', lambda x: new_link(x.group(0), folder, renames), m.group(0)), text)
            new = re.sub(r'`[^`\n]+`', lambda m: pattern.sub(new_name, m.group(0)), new)
            if new != text:
                with open(path, 'w', encoding='utf-8', newline='') as fh:
                    fh.write(new)
                print('updated', os.path.join(os.path.basename(repo), f))
            for name in sorted(doubts):
                print(f'CHECK {f}: `{name}` may be the renamed one or another with the same name, left as it was')
    print('Check by hand the paths outside links and backticks (trees, READMEs, titles, HTML).')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('root', nargs='?', default='.')
    ap.add_argument('--execute', action='store_true', help='really rename (dry run by default)')
    ap.add_argument('--output', default='rename-plan.md')
    ap.add_argument('--log', default='rename-log.json')
    ap.add_argument('--references', metavar='LOG', help='update paths in the .md files using the log')
    a = ap.parse_args()
    if a.references:
        references(a.references)
    elif a.execute:
        sys.exit(1 if execute(a.root, a.log) else 0)
    else:
        dry_run(a.root, a.output)
