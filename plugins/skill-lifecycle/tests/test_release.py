"""Tests for finalize-skill's release script. Git is exercised in a temporary repo."""

import json
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "finalize-skill" / "scripts"))

import release  # noqa: E402


@pytest.mark.parametrize("tag, parsed", [
    ("skill-lifecycle-v0.4.0", ("skill-lifecycle", "0.4.0")),
    ("exam-ready-v1.12.3", ("exam-ready", "1.12.3")),
])
def test_parse_tag(tag, parsed):
    assert release.parse_tag(tag) == parsed


@pytest.mark.parametrize("bad", ["v0.4.0", "skill-lifecycle-0.4.0", "skill-lifecycle-v0.4", "Skill-v1.0.0"])
def test_parse_tag_rejects(bad):
    with pytest.raises(ValueError):
        release.parse_tag(bad)


def test_notes_group_features_and_fixes_and_drop_the_rest():
    commits = [("a1", "feat(forge-skill): add stability column"),
               ("b2", "fix(forge-skill): stop reading letters from open scenarios"),
               ("c3", "docs(forge-skill): log the battery"),
               ("d4", "test(skill-lifecycle): enforce sections"),
               ("e5", "feat!: drop Python 3.10"),
               ("f6", "merge branch main")]
    notes = release.build_notes("skill-lifecycle-v0.4.0", "You see unstable answers.\n\n- One.",
                                commits, "skill-lifecycle-v0.3.0")
    assert notes.startswith("## skill-lifecycle 0.4.0\n\nYou see unstable answers.\n\n- One.\n")
    assert "### Breaking changes\n- drop Python 3.10 (e5)" in notes
    assert "### Features\n- add stability column (a1)\n- drop Python 3.10 (e5)" in notes
    assert "### Fixes\n- stop reading letters from open scenarios (b2)" in notes
    assert "log the battery" not in notes and "enforce sections" not in notes
    commits_at = notes.index("<summary>Commits since skill-lifecycle-v0.3.0</summary>")
    assert commits_at < notes.index("### Breaking changes") < notes.index("</details>")


def test_notes_without_features_say_maintenance():
    notes = release.build_notes("exam-ready-v0.2.1", "Clearer guide.", [("a1", "docs: fix typo")],
                                "exam-ready-v0.2.0")
    assert "Maintenance release" in notes


def test_notes_of_a_first_tag_have_no_commit_list():
    """phased-development 2.1.0 said "Changes since the first commit." on its first tag."""
    notes = release.build_notes("exam-ready-v2.1.0", "It asks less.", [("a1", "feat: x")], None)
    assert notes == "## exam-ready 2.1.0\n\nIt asks less.\n"


def make_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    plugin = repo / "plugins" / "demo"
    for rel, text in {
        ".claude-plugin/plugin.json": json.dumps({"name": "demo", "version": "0.2.0"}),
        "LICENSE": "demo\nAll rights reserved.\n",
        "README.md": "# demo\n",
        "CHANGELOG.md": "# Changelog\n\n## 0.2.0\n\nDemo greets you.\n\n- It says hi.\n\n"
                        "## 0.1.0\n\nFirst version.\n",
        "skills/demo/SKILL.md": "---\nname: demo\n---\n# Demo\n",
        "skills/demo/scripts/run.py": "print('hi')\n",
        "skills/demo/scripts/__pycache__/run.cpython-313.pyc": "x",
        "../../docs/informes/demo/demo.pdf": "%PDF es",
        "../../docs/informes/demo/demo-en.pdf": "%PDF en",
        "../../docs/informes/demo/historicos/demo-v0-1-0.pdf": "%PDF old",
        "../../docs/informes/other/other.pdf": "%PDF another plugin",
        "tests/test_demo.py": "def test(): pass\n",
        "evals/demo-scenarios.md": "> x\n",
        "docs/forge/demo-log.md": "log\n",
        "CLAUDE.md": "private notes\n",
        "guia-defensa-demo.md": "private\n",
    }.items():
        path = plugin / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    run = lambda *a: subprocess.run(["git", *a], cwd=repo, check=True, capture_output=True)
    run("init", "-q")
    run("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "chore: init")
    run("tag", "demo-v0.1.0")
    run("add", ".")
    run("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "feat(demo): first skill")
    (plugin / "README.md").write_text("# demo\n\nMore.\n", encoding="utf-8")
    run("add", ".")
    run("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "docs(demo): expand README")
    run("tag", "demo-v0.2.0")
    return repo


def test_notes_from_git_use_the_previous_tag_of_the_same_plugin(tmp_path):
    repo = make_repo(tmp_path)
    assert release.previous_tag("demo-v0.2.0", repo) == "demo-v0.1.0"
    subjects = [s for _, s in release.commit_subjects("demo-v0.2.0", repo)]
    assert subjects == ["docs(demo): expand README", "feat(demo): first skill"]


def test_notes_can_be_previewed_before_tagging(tmp_path):
    repo = make_repo(tmp_path)
    assert release.commit_subjects("demo-v0.3.0", repo) == []      # nothing after 0.2.0
    subprocess.run(["git", "tag", "-d", "demo-v0.2.0"], cwd=repo, check=True, capture_output=True)
    assert len(release.commit_subjects("demo-v0.2.0", repo)) == 2


def test_check_rejects_a_tag_that_does_not_match_plugin_json(tmp_path):
    repo = make_repo(tmp_path)
    release.check("demo-v0.2.0", repo)
    with pytest.raises(SystemExit):
        release.check("demo-v0.3.0", repo)


def test_changelog_entry_is_the_section_of_that_version_only(tmp_path):
    repo = make_repo(tmp_path)
    assert release.changelog_entry("demo-v0.2.0", repo) == "Demo greets you.\n\n- It says hi."
    assert release.changelog_entry("demo-v0.1.0", repo) == "First version."
    assert release.changelog_entry("demo-v0.1.1", repo) == ""
    assert release.changelog_entry("other-v0.1.0", repo) == ""


@pytest.mark.parametrize("changelog", [
    None, "## 0.1.0\n\nOld.\n", "## 0.2.0\n\n## 0.1.0\n\nOld.\n", "## 0.2.0\n\n- a commit subject\n"])
def test_check_rejects_a_version_without_a_summary_sentence(tmp_path, changelog):
    repo = make_repo(tmp_path)
    path = repo / "plugins" / "demo" / "CHANGELOG.md"
    path.unlink() if changelog is None else path.write_text(changelog, encoding="utf-8")
    with pytest.raises(SystemExit, match="opens with one sentence"):
        release.check("demo-v0.2.0", repo)


def test_latest_reports_come_from_the_root_folder_of_that_plugin_only(tmp_path):
    repo = make_repo(tmp_path)
    reports = [p.relative_to(repo).as_posix() for p in release.latest_reports(repo, "demo")]
    assert reports == ["docs/informes/demo/demo-en.pdf", "docs/informes/demo/demo.pdf"]


def test_latest_reports_include_per_skill_subfolders(tmp_path):
    folder = tmp_path / "docs" / "informes" / "kit"
    for rel in ["one/one.pdf", "two/two-en.pdf", "two/historicos/two-v0-1-0.pdf"]:
        (folder / rel).parent.mkdir(parents=True, exist_ok=True)
        (folder / rel).write_text("%PDF", encoding="utf-8")
    assert [p.name for p in release.latest_reports(tmp_path, "kit")] == ["one.pdf", "two-en.pdf"]


def test_package_ships_the_plugin_without_internal_material(tmp_path):
    repo = make_repo(tmp_path)
    assets = release.package("demo-v0.2.0", repo, tmp_path / "dist")
    names = sorted(a.name for a in assets)
    assert names == ["SHA256SUMS", "demo-0.2.0.zip", "demo-en.pdf", "demo.pdf"]
    with zipfile.ZipFile(tmp_path / "dist" / "demo-0.2.0.zip") as z:
        inside = sorted(z.namelist())
    assert inside == ["demo/.claude-plugin/plugin.json", "demo/CHANGELOG.md", "demo/LICENSE", "demo/README.md",
                      "demo/skills/demo/SKILL.md", "demo/skills/demo/scripts/run.py"]
    sums = (tmp_path / "dist" / "SHA256SUMS").read_text(encoding="utf-8")
    assert sums.count("\n") == 3 and "demo-0.2.0.zip" in sums
