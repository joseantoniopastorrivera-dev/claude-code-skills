"""Classifies downloaded documents into the folder of their unit, inside the repo of their subject.

Usage:
    python classify.py --plan plan.json      # dry run: decides targets, moves nothing
    python classify.py --execute plan.json   # moves the entries with status "safe"
    python classify.py --trash plan.json     # sends the "duplicate" downloads to the Recycle Bin
                                             # (Windows) or the Trash (Linux, with gio)

Options: --source (default ~/Downloads), --dev (root of the repos, default C:/dev on Windows
and ~/dev elsewhere),
--subjects (table repo -> keywords).

Source: loose documents are classified by their name. A subfolder whose name points to a
subject ("ut2 ingles") is walked entirely and its name wins over each file's name; its
subfolders are kept inside the unit, and its images (png, jpg…) are classified too.
Other subfolders are ignored. Archives (.zip, .rar) are never extracted or moved: they are
reported as "archive", loose or inside a subject folder. Loose images are never classified:
they only show up if they are already stored in a repo, as a duplicate.

Plan statuses:
    safe       target decided; --execute will move it
    unsure     no subject, several tied or no clear unit: Claude or the user decides
    new-unit   clear subject but there is no folder for that unit: create it and run again
    archive    a .zip or .rar: ask the user whether to extract it into a subject and unit folder
               ("repo" and "unit" hold what its name or folder says, if anything)
"opaque_name": true marks names that do not say what the document is (worksheet_524271.pdf).
    duplicate  an identical file (same hash) already exists in some repo, under any name,
               or it equals another download in the same plan (the best classified one stays)
    collision  the target exists with different content, or another download goes to the same place
To resolve an entry by hand, fill in "target" (absolute path) and set "status": "safe".
"""
import argparse
import collections
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys

# With python -I the script folder is not on sys.path: add it to import normalize.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normalize import DOCUMENTS, is_repo, loses_letters, normalize  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SUBJECTS = os.path.join(HERE, '..', 'skills', 'classify-downloads', 'subjects.json')
# Unit number in an already normalized name: ut3, ut-03, tema-3, unidad-3, unit-3, ra4, session-3
UNIT_IN_NAME = re.compile(r'(?:^|-)(?:ut|tema|unidad|unit|ra|session|sesion)-?0*(\d+)(?=[a-z]?(?:-|$))')
# Unit numbers in a repo folder name: ut02-…, ut1-…, ut02-ut03-… (covers two), ra4a-…, session-1-…
UNIT_IN_FOLDER = re.compile(r'(?:^|-)(?:ut|ra|session|sesion|unit)-?0*(\d+)(?=[a-z]?(?:-|$))')
# Images: only classified inside a subfolder named after a subject
IMAGES = {'.png', '.jpg', '.jpeg', '.webp', '.gif'}
# Archives: reported so the user can choose to extract them, never moved
ARCHIVES = {'.zip', '.rar'}
# Tool or generated folders: no class documents, and they can be huge
PRUNE = {'.git', 'node_modules', 'target', '.venv', 'venv', '__pycache__', 'library', 'obj', 'bin'}
# A name that says nothing: a long code (worksheet_524271) or no word at all (12345)
OPAQUE = re.compile(r'\d{5,}|^[^a-z]*$')
# Notes subfolder inside a unit, if the repo has one
NOTES_FOLDERS = ('notes', 'apuntes')
# Root of the repos per operating system; any other system uses ~/dev
DEFAULT_DEV = {'Windows': 'C:/dev'}.get(platform.system(), os.path.expanduser('~/dev'))


def hash_of(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for block in iter(lambda: fh.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def subject(name, table):
    """Repo with the most keywords in the name. Returns (repo or None, tied candidates)."""
    text = f'-{name}-'
    points = {repo: sum(f'-{normalize(k)}-' in text for k in keys) for repo, keys in table.items()}
    best = max(points.values(), default=0)
    tied = sorted(r for r, p in points.items() if p == best and p > 0)
    return (tied[0] if len(tied) == 1 else None), tied


def real_repos(table, dev):
    """Table with the real folder names, ignoring case, and the subjects with no repo in dev."""
    folders = [d for d in os.listdir(dev) if is_repo(os.path.join(dev, d))]
    real, missing = {}, []
    for repo, keys in table.items():
        same = [d for d in folders if d.casefold() == repo.casefold()]
        if repo not in same and len(same) != 1:  # none, or 'PSP' and 'Psp': not guessed
            missing.append(repo)
            same = [repo]
        real[repo if repo in same else same[0]] = keys
    return real, missing


def unit_folders(repo, number):
    """First-level folders of the repo whose name covers that unit."""
    return sorted(d for d in os.listdir(repo)
                  if os.path.isdir(os.path.join(repo, d))
                  and number in {int(n) for n in UNIT_IN_FOLDER.findall(d.lower())})


def documents(source, table):
    """Lists (path, subfolder to keep, hint) for each document, and the ignored folders."""
    found, ignored = [], []
    for f in sorted(os.listdir(source)):
        path = os.path.join(source, f)
        if os.path.isfile(path):
            found.append((path, '', ''))
        elif os.path.isdir(path):
            hint = normalize(f)
            if subject(hint, table)[0] is None:  # 'netbeans', unzipped projects…
                ignored.append(f)
                continue
            for root, dirs, files in os.walk(path):
                dirs.sort()
                sub = os.path.relpath(root, path)
                sub = '' if sub == '.' else '/'.join(p if loses_letters(p) else normalize(p) for p in sub.split(os.sep))
                found += [(os.path.join(root, a), sub, hint) for a in sorted(files)]
    return [d for d in found if os.path.splitext(d[0])[1].lower() in DOCUMENTS | IMAGES | ARCHIVES], ignored


def classify(path, sub, hint, dev, table):
    base, ext = os.path.splitext(os.path.basename(path))
    no_ext = normalize(base)
    e = {'source': path, 'name': normalize(base, ext), 'repo': None, 'unit': None,
         'target': None, 'status': 'unsure', 'reason': '', 'candidates': [],
         'opaque_name': bool(OPAQUE.search(no_ext))}

    # The folder wins over the file name: the user named it on purpose
    repo, tied = subject(hint or no_ext, table)
    if not repo:
        e['candidates'] = tied
        e['reason'] = f'tie between {", ".join(tied)}' if tied else 'no keyword'
        return e
    e['repo'] = repo
    repo_path = os.path.join(dev, repo)
    if not is_repo(repo_path):
        e['reason'] = f'{repo_path} does not exist or is not a git repo: check subjects.json'
        return e

    hint_units = {int(n) for n in UNIT_IN_NAME.findall(hint)}
    name_units = [int(n) for n in UNIT_IN_NAME.findall(no_ext)]
    if len(hint_units) == 1:  # 'ut1 y ut2 ingles' is no use as a hint: the file name decides
        e['unit'] = hint_units.pop()
    elif name_units:
        e['unit'] = name_units[0]
    else:
        e['reason'] = 'clear subject, unknown unit'
        return e
    units = unit_folders(repo_path, e['unit'])
    if not units:
        e['status'], e['reason'] = 'new-unit', f'{repo} has no folder for unit {e["unit"]}'
        return e
    if len(units) > 1:
        e['candidates'], e['reason'] = units, 'several folders for that unit'
        return e
    if loses_letters(base):
        e['reason'] = 'its name has letters with no Latin form: choose a name'
        return e
    folder = os.path.join(repo_path, units[0])
    for notes in NOTES_FOLDERS:
        if os.path.isdir(os.path.join(folder, notes)):
            folder = os.path.join(folder, notes)
            break
    e['target'] = os.path.join(folder, *sub.split('/'), e['name']) if sub else os.path.join(folder, e['name'])
    e['status'] = 'safe'
    return e


def already_stored(dev, sizes, downloads):
    """hash -> path of the repo documents that weigh the same as some download, without the downloads.

    Filtering by size first avoids hashing all of C:/dev: two files of different
    size are never equal, so only the candidates are hashed.
    """
    index = {}
    for repo in sorted(os.listdir(dev)):
        if not is_repo(os.path.join(dev, repo)):
            continue
        for root, dirs, files in os.walk(os.path.join(dev, repo)):
            dirs[:] = [d for d in dirs if d.lower() not in PRUNE]
            for a in files:
                path = os.path.join(root, a)
                if os.path.normcase(path) in downloads:  # --source is inside a repo
                    continue
                if os.path.splitext(a)[1].lower() in DOCUMENTS | IMAGES and os.path.getsize(path) in sizes:
                    index.setdefault(hash_of(path), path)
    return index


def mark_already_stored(entries, dev):
    """A download identical to a document in any repo is a duplicate, whatever its name."""
    sizes = {os.path.getsize(e['source']) for e in entries}
    downloads = {os.path.normcase(e['source']) for e in entries}
    index = already_stored(dev, sizes, downloads) if sizes else {}
    for e in entries:
        copy = index.get(hash_of(e['source'])) if os.path.getsize(e['source']) in sizes else None
        if copy:
            e['status'], e['target'], e['duplicate_of'] = 'duplicate', None, copy
            e['reason'] = f'already in {os.path.relpath(copy, dev)}'


def mark_repeated(entries, source):
    """Downloads identical to each other: one stays and the rest are its duplicates.

    The one that stays is the one that already has a target; if tied, the one that came in a
    subject folder; otherwise the one with the shortest name ('Book.pdf' before 'Book (1).pdf',
    which is the browser's copy). That way two copies never end up in the repo, and there is no
    question about a loose file that is already resolved.
    """
    by_size = collections.defaultdict(list)
    for e in entries:
        if e['status'] != 'duplicate':
            by_size[os.path.getsize(e['source'])].append(e)
    for group in (g for g in by_size.values() if len(g) > 1):
        by_hash = collections.defaultdict(list)
        for e in group:
            by_hash[hash_of(e['source'])].append(e)
        for same in (g for g in by_hash.values() if len(g) > 1):
            same.sort(key=lambda e: (e['status'] != 'safe', e['repo'] is None,
                                     len(os.path.basename(e['source']))))
            main = same[0]
            for e in same[1:]:
                e['status'], e['target'], e['duplicate_of'] = 'duplicate', None, main['source']
                e['reason'] = f'same as the download {os.path.relpath(main["source"], source)}'


def make_plan(source, dev, table):
    docs, ignored = documents(source, table)
    entries = [classify(path, sub, hint, dev, table) for path, sub, hint in docs]
    for e in entries:  # subject and unit are kept: they suggest the folder to extract it into
        if os.path.splitext(e['source'])[1].lower() in ARCHIVES:
            e['status'], e['target'], e['reason'] = 'archive', None, 'ask whether to extract it'
    mark_already_stored(entries, dev)
    # A loose image is usually a screenshot or a meme: it is never classified. It only stays
    # in the plan if it is already stored in a repo, so it can go to the Recycle Bin as a duplicate.
    loose = {path for path, _, hint in docs if not hint and os.path.splitext(path)[1].lower() in IMAGES}
    entries = [e for e in entries if e['source'] not in loose or e['status'] == 'duplicate']
    mark_repeated(entries, source)
    check_targets(entries)
    return entries, ignored


def check_targets(entries):
    """Marks duplicates and collisions. Compares case-insensitively: Windows does not tell case apart."""
    seen = {}
    for e in entries:
        if e['status'] != 'safe':
            continue
        key = os.path.normcase(os.path.abspath(e['target']))
        if key in seen:
            e['status'], e['reason'] = 'collision', f'another download goes to the same place: {seen[key]}'
        elif os.path.exists(e['target']):
            if hash_of(e['target']) == hash_of(e['source']):
                e['status'], e['reason'] = 'duplicate', 'already at the target, identical'
                e['duplicate_of'] = e['target']
            else:
                e['status'], e['reason'] = 'collision', 'the target exists with different content'
        seen.setdefault(key, e['source'])


def inside_a_repo(target, dev):
    """The target must be in a git repo directly under dev."""
    rel = os.path.relpath(os.path.abspath(target), os.path.abspath(dev))
    parts = rel.replace('\\', '/').split('/')
    return (not rel.startswith('..') and len(parts) >= 2
            and is_repo(os.path.join(dev, parts[0])))


def remove_empty(folder, source):
    """Removes the folders left empty, from the inside out, never reaching source."""
    while os.path.normcase(folder) != os.path.normcase(source) \
            and os.path.commonpath([folder, source]) == source:
        try:
            os.rmdir(folder)  # only works if it is empty: never deletes files
        except OSError:
            return
        folder = os.path.dirname(folder)


def execute(plan, dev, source):
    with open(plan, encoding='utf-8') as fh:
        entries = json.load(fh)
    moved, skipped = {}, []
    for e in entries:
        name = os.path.relpath(e['source'], source)
        if e['status'] != 'safe':
            skipped.append(f'{name}: {e["status"]}')
            continue
        target = e['target']
        if not target or not inside_a_repo(target, dev):
            skipped.append(f'{name}: target outside the repos ({target})')
        elif not os.path.isfile(e['source']):
            skipped.append(f'{name}: no longer in the source')
        elif os.path.exists(target):  # it may have appeared after the dry run: never overwrite
            skipped.append(f'{name}: the target already exists, not overwritten')
        else:
            os.makedirs(os.path.dirname(target), exist_ok=True)
            try:
                shutil.move(e['source'], target)
            except PermissionError:  # open in another program (Word): Windows copies it, then cannot remove it
                if os.path.exists(target):  # it did not exist before: it is that half-done copy
                    os.remove(target)
                skipped.append(f'{name}: in use by another program, close it and run --execute again')
                continue
            remove_empty(os.path.dirname(e['source']), source)
            repo = os.path.relpath(target, dev).replace('\\', '/').split('/')[0]
            moved.setdefault(repo, []).append(os.path.relpath(target, os.path.join(dev, repo)))
    for repo, files in sorted(moved.items()):
        print(f'## {repo}: {len(files)}')
        for a in files:
            print(f'- {a}')
    for s in skipped:
        print('SKIPPED', s)


def recycle_command(path):
    """Command and environment that send one file to the system's bin, or None if there is none.

    Windows: the Recycle Bin through PowerShell. The path goes through an environment variable,
    not inside the command: that way a name with quotes or ';' cannot turn into PowerShell code.
    Linux and others: `gio trash`, the desktop Trash (GNOME and most desktops ship it).
    """
    if platform.system() == 'Windows':
        # The error goes out as one UTF-8 line: by default PowerShell writes the console code page
        # (cp850 in Spain) and wraps the message at the console width
        command = ("[Console]::OutputEncoding = [Text.Encoding]::UTF8; "
                   "try { Add-Type -AssemblyName Microsoft.VisualBasic; "
                   "[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile("
                   "$env:RECYCLE_PATH, 'OnlyErrorDialogs', 'SendToRecycleBin') } "
                   "catch { [Console]::Error.WriteLine($_.Exception.GetBaseException().Message); exit 1 }")
        return (['powershell', '-NoProfile', '-NonInteractive', '-Command', command],
                {**os.environ, 'RECYCLE_PATH': path})
    if shutil.which('gio'):
        return ['gio', 'trash', '--', path], None
    return None


def to_recycle_bin(path):
    """Sends a file to the bin: it can be restored, it is not a deletion.

    Returns None if it went to the bin, or the reason why not (the first line of the error).
    """
    command = recycle_command(path)
    if command is None:
        return 'no Recycle Bin on this system'
    # Bytes decoded by hand with errors='replace': a byte that is not UTF-8 must never crash the run
    r = subprocess.run(command[0], env=command[1], capture_output=True)
    if r.returncode == 0 and not os.path.exists(path):
        return None
    error = r.stderr.decode('utf-8', errors='replace').strip()
    return error.splitlines()[0] if error else 'unknown error'


def trash(plan, source):
    """Sends the downloads marked as duplicate to the Recycle Bin, if they are still identical."""
    if recycle_command(source) is None:
        sys.exit('--trash needs the Windows Recycle Bin or `gio` (Linux); nothing was deleted')
    with open(plan, encoding='utf-8') as fh:
        entries = json.load(fh)
    # If the copy was another download and it was already moved with --execute, it is now at its target
    moved_to = {e['source']: e['target'] for e in entries if e['status'] == 'safe'}
    for e in entries:
        if e['status'] != 'duplicate':
            continue
        name, copy = os.path.relpath(e['source'], source), e.get('duplicate_of')
        if copy and not os.path.isfile(copy) and copy in moved_to:
            copy = moved_to[copy]
        # Checked again now: either of them may have changed between the dry run and now
        if not (copy and os.path.isfile(copy) and os.path.isfile(e['source'])
                and not os.path.samefile(copy, e['source'])  # the only copy, reached by two paths
                and hash_of(copy) == hash_of(e['source'])):
            print(f'SKIPPED {name}: no longer identical to the stored copy, or there is only one copy')
        elif (error := to_recycle_bin(e['source'])) is None:
            remove_empty(os.path.dirname(e['source']), source)
            print(f'To the Recycle Bin: {name} (kept: {copy})')
        else:
            print(f'ERROR {name}: could not send it to the Recycle Bin ({error})')


def cover(pdf, folder):
    """Saves the first JPEG image of a scanned PDF so it can be looked at without OCR or poppler."""
    with open(pdf, 'rb') as fh:
        data = fh.read()
    m = re.search(rb'/DCTDecode.*?stream\r?\n', data, re.S)
    if not m:
        sys.exit(f'{pdf}: has no JPEG images; ask the user what it is')
    os.makedirs(folder, exist_ok=True)  # the scratchpad subfolder may not exist yet
    out = os.path.join(folder, (normalize(os.path.splitext(os.path.basename(pdf))[0]) or 'cover') + '.jpg')
    with open(out, 'wb') as fh:
        fh.write(data[m.end():data.find(b'endstream', m.end())])
    print(out)


def show(entries, ignored, source):
    for e in entries:
        target = e['target'] or (', '.join(e['candidates']) if e['candidates'] else '?')
        print(f'[{e["status"]}] {os.path.relpath(e["source"], source)} -> {target}'
              + (f'  ({e["reason"]})' if e['reason'] else '')
              + ('  [opaque name]' if e['opaque_name'] else ''))
    for c in ignored:
        print(f'[ignored] folder {c}/ (its name points to no subject)')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    action = ap.add_mutually_exclusive_group(required=True)
    action.add_argument('--plan', metavar='PLAN_JSON', help='dry run, writes the plan')
    action.add_argument('--execute', metavar='PLAN_JSON', help='moves the "safe" entries of the plan')
    action.add_argument('--trash', metavar='PLAN_JSON',
                        help='sends the "duplicate" downloads of the plan to the Recycle Bin')
    action.add_argument('--cover', nargs=2, metavar=('PDF', 'FOLDER'),
                        help='extracts the first image of a scanned PDF into FOLDER')
    ap.add_argument('--source', default=os.path.join(os.path.expanduser('~'), 'Downloads'))
    ap.add_argument('--dev', default=DEFAULT_DEV)
    ap.add_argument('--subjects', default=SUBJECTS)
    a = ap.parse_args()
    a.source, a.dev = os.path.abspath(a.source), os.path.abspath(a.dev)  # the plan stores absolute paths
    for folder in [] if a.cover else [a.source] if a.trash else [a.source, a.dev]:
        if not os.path.isdir(folder):
            sys.exit(f'{folder}: no such folder. Nothing has been moved.')
    if a.cover:
        cover(*a.cover)
    elif a.trash:
        trash(a.trash, a.source)
    elif a.plan:
        with open(a.subjects, encoding='utf-8') as fh:
            table, missing = real_repos(json.load(fh), a.dev)
        entries, ignored = make_plan(a.source, a.dev, table)
        with open(a.plan, 'w', encoding='utf-8') as fh:
            json.dump(entries, fh, ensure_ascii=False, indent=1)
        show(entries, ignored, a.source)
        if missing:
            print(f'[missing] {", ".join(missing)}: in subjects.json, but with no repo of that name in {a.dev}')
        print(f'\n{len(entries)} documents. Plan in {a.plan}. Nothing has been moved.')
    else:
        execute(a.execute, a.dev, a.source)
