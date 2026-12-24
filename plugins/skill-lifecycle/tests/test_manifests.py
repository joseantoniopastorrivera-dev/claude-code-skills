"""Plugin manifests stay in sync with the marketplace and with the reports.

- plugin.json is the single source of a plugin's description; marketplace.json
  copies it word for word, so the two cannot drift apart.
- Every plugin with a plugin.json is listed in the marketplace.
- Reports live in docs/informes/<plugin>/ at the repository root (one subfolder
  per skill when a plugin has several reports), outside every marketplace
  source, so installing a plugin never copies them.
- Each skill's latest report shows the same version on its cover as its newest
  archived copy in historicos/, and the plugin's version is never below any
  of its skills' report versions.
"""

import json
import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]   # the plugins/ folder
REPORTS = REPO.parent / "docs" / "informes"
VERSION = re.compile(r"(?i)\bversi(?:ó|o)n\s+(\d+\.\d+\.\d+)")
ARCHIVED = re.compile(r"-v(\d+)-(\d+)-(\d+)\.md$")


def plugins():
    return sorted(p.parent.parent for p in REPO.glob("*/.claude-plugin/plugin.json"))


def manifest(plugin: Path) -> dict:
    return json.loads((plugin / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))


def marketplace() -> dict:
    data = json.loads((REPO.parent / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    return {p["source"].removeprefix("./plugins/"): p for p in data["plugins"]}


def as_tuple(version: str) -> tuple:
    return tuple(int(x) for x in version.split("."))


def report_folders(plugin: Path) -> list[Path]:
    """docs/informes/<plugin>/ and its per-skill subfolders, without historicos/."""
    root = REPORTS / plugin.name
    return [d for d in [root, *root.glob("*")] if d.is_dir() and d.name != "historicos"]


def report_versions(plugin: Path) -> dict:
    """{report folder: (cover version, newest archived version)} for every
    report folder of the plugin that holds a Spanish report."""
    found = {}
    for folder in report_folders(plugin):
        reports = [p for p in folder.glob("*.md") if not p.stem.endswith("-en")]
        if not reports:
            continue
        cover = VERSION.search(reports[0].read_text(encoding="utf-8")[:800])
        archived = [ARCHIVED.search(p.name) for p in (folder / "historicos").glob("*.md")]
        newest = max((tuple(int(g) for g in m.groups()) for m in archived if m), default=None)
        found[folder] = (as_tuple(cover.group(1)) if cover else None, newest)
    return found


@pytest.mark.parametrize("plugin", plugins(), ids=lambda p: p.name)
def test_marketplace_lists_plugin_with_its_exact_description(plugin):
    entry = marketplace().get(plugin.name)
    assert entry, f"{plugin.name} is not in marketplace.json"
    assert entry["description"] == manifest(plugin)["description"], (
        f"{plugin.name}: marketplace.json description differs from plugin.json")


@pytest.mark.parametrize("plugin", plugins(), ids=lambda p: p.name)
def test_report_and_plugin_versions_agree(plugin):
    versions = report_versions(plugin)
    if not versions:
        pytest.skip(f"{plugin.name} has no report yet")
    for folder, (cover, newest) in versions.items():
        rel = folder.relative_to(REPO.parent).as_posix()
        assert cover, f"{rel}: no version on the report cover"
        assert cover == newest, f"{rel}: cover {cover} but newest archived copy {newest}"
    newest_report = max(cover for cover, _ in versions.values())
    assert as_tuple(manifest(plugin)["version"]) >= newest_report, (
        f"{plugin.name}: plugin.json {manifest(plugin)['version']} below its report {newest_report}")


@pytest.mark.parametrize("plugin", plugins(), ids=lambda p: p.name)
def test_newest_changelog_entry_is_the_plugin_version(plugin):
    """The release notes come from that entry (finalize-skill/scripts/release.py)."""
    path = plugin / "CHANGELOG.md"
    if not path.is_file():
        pytest.skip(f"{plugin.name} has no changelog yet")
    entries = re.findall(r"^## (\S+)", path.read_text(encoding="utf-8"), re.M)
    assert entries and entries[0] == manifest(plugin)["version"]


def reports_inside(folder: Path) -> list[str]:
    """Every docs/informes/ under a folder, relative to the repository."""
    return sorted(d.relative_to(REPO).as_posix() for d in folder.rglob("docs/informes") if d.is_dir())


@pytest.mark.parametrize("folder", sorted(d for d in REPO.iterdir()
                                          if d.is_dir() and d.name not in {"docs", ".git"}),
                         ids=lambda d: d.name)
def test_no_reports_inside_a_plugin_or_skill_folder(folder):
    """Reports belong in docs/informes/<plugin>/ at the root: a marketplace source
    is installed whole, so a report inside it would be copied to every user."""
    found = reports_inside(folder)
    assert not found, f"move {found} to docs/informes/{folder.name}/ at the repository root"


def test_the_layout_check_finds_a_misplaced_report(tmp_path, monkeypatch):
    monkeypatch.setattr(sys.modules[__name__], "REPO", tmp_path)
    (tmp_path / "demo" / "skills" / "demo" / "docs" / "informes").mkdir(parents=True)
    assert reports_inside(tmp_path / "demo") == ["demo/skills/demo/docs/informes"]
