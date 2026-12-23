#!/usr/bin/env python3
"""Build the pieces of a GitHub release for one plugin of this repository.

A release is triggered by a tag `<plugin>-v<version>` (e.g. skill-lifecycle-v0.4.0).
Several plugins live in one repository and version independently, hence the prefix.

  python release.py check   --tag skill-lifecycle-v0.4.0      # tag matches plugin.json
  python release.py notes   --tag skill-lifecycle-v0.4.0      # Markdown release notes
  python release.py package --tag skill-lifecycle-v0.4.0 --out dist/

Notes come from the Conventional Commits that touched the plugin's folder since
its previous tag: features and fixes are listed, while docs, test, chore, style
and ci commits are left out, as GoReleaser does. `package` writes the plugin zip,
copies the latest report PDFs (kept outside the plugin, in the repository's
docs/informes/<plugin>/) and writes SHA256SUMS.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

TAG = re.compile(r"^(?P<plugin>[a-z0-9][a-z0-9-]*?)-v(?P<version>\d+\.\d+\.\d+)$")
COMMIT = re.compile(r"^(?P<type>[a-z]+)(?:\((?P<scope>[^)]*)\))?(?P<breaking>!)?: (?P<summary>.+)$")
SECTIONS = [("feat", "Features"), ("fix", "Fixes"), ("perf", "Performance"),
            ("refactor", "Refactoring")]
# Not shipped: internal test material, forge logs and reports (reports are attached
# as separate PDFs), build output and caches.
EXCLUDED_DIRS = {"tests", "evals", "docs", "dist", "__pycache__", ".pytest_cache"}
EXCLUDED_FILES = re.compile(r"(\.pyc$|^guia-defensa-.*\.md$|^CLAUDE\.md$)")


def parse_tag(tag: str) -> tuple[str, str]:
    m = TAG.match(tag)
    if not m:
        raise ValueError(f"{tag!r} is not <plugin>-v<major.minor.patch>")
    return m.group("plugin"), m.group("version")


def git(*args: str, cwd: Path) -> str:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True,
                          encoding="utf-8", check=True).stdout


def previous_tag(tag: str, repo: Path) -> str | None:
    """The newest earlier tag of the same plugin, by version order."""
    plugin, version = parse_tag(tag)
    current = tuple(int(x) for x in version.split("."))
    older = []
    for t in git("tag", "--list", f"{plugin}-v*", cwd=repo).split():
        try:
            p, v = parse_tag(t)
        except ValueError:
            continue
        vt = tuple(int(x) for x in v.split("."))
        if p == plugin and vt < current:
            older.append((vt, t))
    return max(older)[1] if older else None


def commit_subjects(tag: str, repo: Path) -> list[tuple[str, str]]:
    """(short hash, subject) of the commits that touched the plugin since its previous tag."""
    plugin, _ = parse_tag(tag)
    prev = previous_tag(tag, repo)
    rng = f"{prev}..{tag}" if prev else tag
    out = git("log", "--format=%h%x09%s", rng, "--", f"plugins/{plugin}", cwd=repo)
    return [tuple(line.split("\t", 1)) for line in out.splitlines() if "\t" in line]


def build_notes(tag: str, commits: list[tuple[str, str]], previous: str | None) -> str:
    """Markdown notes: one section per kept commit type, breaking changes first."""
    plugin, version = parse_tag(tag)
    grouped: dict[str, list[str]] = {}
    breaking: list[str] = []
    for short, subject in commits:
        m = COMMIT.match(subject)
        if not m:
            continue
        line = f"- {m.group('summary')} ({short})"
        if m.group("breaking"):
            breaking.append(line)
        if m.group("type") in dict(SECTIONS):
            grouped.setdefault(m.group("type"), []).append(line)
    lines = [f"## {plugin} {version}", ""]
    if breaking:
        lines += ["### Breaking changes", *breaking, ""]
    for kind, title in SECTIONS:
        if grouped.get(kind):
            lines += [f"### {title}", *grouped[kind], ""]
    if not grouped and not breaking:
        lines += ["Maintenance release: documentation, tests and tooling only.", ""]
    since = f"`{previous}`" if previous else "the first commit"
    lines.append(f"Changes since {since}.")
    return "\n".join(lines) + "\n"


def check(tag: str, repo: Path) -> None:
    """Fail unless the plugin exists and its plugin.json has the tagged version."""
    plugin, version = parse_tag(tag)
    manifest = repo / "plugins" / plugin / ".claude-plugin" / "plugin.json"
    if not manifest.is_file():
        raise SystemExit(f"{plugin}: no .claude-plugin/plugin.json in {repo}")
    declared = json.loads(manifest.read_text(encoding="utf-8"))["version"]
    if declared != version:
        raise SystemExit(f"{tag}: plugin.json says {declared}")


def shipped_files(plugin_dir: Path) -> list[Path]:
    """Files that go into the plugin zip, relative to the plugin folder."""
    files = []
    for path in sorted(plugin_dir.rglob("*")):
        rel = path.relative_to(plugin_dir)
        if not path.is_file() or EXCLUDED_DIRS & set(rel.parts[:-1]):
            continue
        if EXCLUDED_FILES.search(rel.name):
            continue
        files.append(rel)
    return files


def latest_reports(repo: Path, plugin: str) -> list[Path]:
    """The current report PDFs of a plugin, from docs/informes/<plugin>/ at the
    repository root and its per-skill subfolders, without the archived copies
    in historicos/."""
    folder = repo / "docs" / "informes" / plugin
    return sorted(p for p in folder.rglob("*.pdf") if "historicos" not in p.relative_to(folder).parts)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def package(tag: str, repo: Path, out: Path) -> list[Path]:
    plugin, version = parse_tag(tag)
    plugin_dir = repo / "plugins" / plugin
    out.mkdir(parents=True, exist_ok=True)
    archive = out / f"{plugin}-{version}.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in shipped_files(plugin_dir):
            z.write(plugin_dir / rel, f"{plugin}/{rel.as_posix()}")
    assets = [archive]
    for pdf in latest_reports(repo, plugin):
        target = out / pdf.name
        target.write_bytes(pdf.read_bytes())
        assets.append(target)
    sums = out / "SHA256SUMS"
    sums.write_text("".join(f"{sha256(a)}  {a.name}\n" for a in assets), encoding="utf-8")
    return assets + [sums]


def main(argv: list[str] | None = None) -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["check", "notes", "package"])
    p.add_argument("--tag", required=True, help="<plugin>-v<version>")
    p.add_argument("--repo", type=Path, default=Path.cwd(), help="repository root to read from")
    p.add_argument("--out", type=Path, default=Path("dist"), help="where package writes the assets")
    args = p.parse_args(argv)
    if args.command == "check":
        check(args.tag, args.repo)
        print(f"{args.tag}: ok")
    elif args.command == "notes":
        print(build_notes(args.tag, commit_subjects(args.tag, args.repo),
                          previous_tag(args.tag, args.repo)), end="")
    else:
        check(args.tag, args.repo)
        for asset in package(args.tag, args.repo, args.out):
            print(asset)


if __name__ == "__main__":
    main()
