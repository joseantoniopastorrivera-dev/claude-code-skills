"""Every SKILL.md in the repo has a valid frontmatter, stays within the size
limits and ships only what an installed skill needs.

- Frontmatter: the Agent Skills specification (agentskills.io) plus the fields
  Claude Code adds. `name` matches its folder, kebab-case, at most 64 characters;
  `description` 1 to 1024 characters, without angle brackets.
- Size: under 20,000 bytes, because after a compaction Claude Code re-attaches a
  skill cut at that length (obra/superpowers tests/skill-size), and under 500
  lines (the specification's guidance).
- Cited files: every `references/`, `scripts/`, `templates/` or `assets/` path
  the body names exists, in the skill's folder or in its plugin's folder.
- Layout: no forge logs or scenario files inside an installed skill folder;
  agents read and search those folders while they work (obra/superpowers
  tests/skill-layout). They belong in the plugin's docs/forge/ and evals/.
"""

import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
sys.path.insert(0, str(ROOT / "skills" / "forge-skill" / "scripts"))

import run_scenarios as rs  # noqa: E402

# Keys of the Agent Skills specification and of Claude Code's skill frontmatter.
KNOWN_KEYS = {
    "name", "description", "license", "compatibility", "metadata", "allowed-tools",
    "when_to_use", "argument-hint", "arguments", "disable-model-invocation",
    "user-invocable", "disallowed-tools", "model", "effort", "context", "agent",
    "hooks", "paths", "shell",
}
NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_BYTES = 20_000
MAX_LINES = 500
CITED = re.compile(r"`((?:references|scripts|templates|assets)/[^`\s<>*]+)`")

# Skills whose folder name is not their skill name on purpose. Each needs a reason.
NAME_EXEMPT: set[str] = set()


def skill_files():
    files = []
    for path in sorted(REPO.rglob("SKILL.md")):
        rel = path.relative_to(REPO).as_posix()
        if rel.startswith((".git/", "ideas/")) or "/templates/" in rel:
            continue
        files.append(path)
    return files


def skill_id(path: Path) -> str:
    return path.parent.relative_to(REPO).as_posix()


def plugin_root(path: Path) -> Path:
    """The skill's top-level folder in the repo (its plugin, or the skill itself)."""
    return REPO / path.relative_to(REPO).parts[0]


def frontmatter_keys(text: str) -> list[str]:
    m = re.match(r"^---\s*\n(.*?)\n---", text.replace("\r\n", "\n"), re.S)
    return [k.group(1) for k in map(rs.TOP_KEY.match, m.group(1).splitlines()) if k] if m else []


def frontmatter_problems(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    try:
        fields = rs.read_frontmatter(path)
    except ValueError as exc:
        return [str(exc)]
    problems = []
    unknown = sorted(set(frontmatter_keys(text)) - KNOWN_KEYS)
    if unknown:
        problems.append(f"unknown keys: {', '.join(unknown)}")
    name, description = fields["name"], fields["description"]
    if not NAME.match(name) or len(name) > 64:
        problems.append(f"name {name!r} is not kebab-case of at most 64 characters")
    if name != path.parent.name and skill_id(path) not in NAME_EXEMPT:
        problems.append(f"name {name!r} differs from its folder {path.parent.name!r}")
    if len(description) > 1024:
        problems.append(f"description has {len(description)} characters (max 1024)")
    if "<" in description or ">" in description:
        problems.append("description contains angle brackets")
    return problems


def missing_cited_files(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    roots = (path.parent, plugin_root(path))
    return sorted({ref for ref in CITED.findall(text)
                   if not any((root / ref).exists() for root in roots)})


def development_files(skill_dir: Path) -> list[str]:
    return sorted(p.relative_to(skill_dir).as_posix() for p in skill_dir.rglob("*")
                  if p.is_file() and "templates" not in p.parts
                  and (p.name.endswith("-log.md") or p.name.endswith("-scenarios.md")
                       or p.name.endswith("-triggers.json")))


@pytest.mark.parametrize("path", skill_files(), ids=skill_id)
def test_frontmatter(path):
    problems = frontmatter_problems(path)
    assert not problems, f"{skill_id(path)}: {'; '.join(problems)}"


@pytest.mark.parametrize("path", skill_files(), ids=skill_id)
def test_size(path):
    data = path.read_bytes()
    assert len(data) < MAX_BYTES, (
        f"{skill_id(path)}: {len(data)} bytes; move what only some tasks need to references/")
    lines = data.count(b"\n")
    assert lines <= MAX_LINES, f"{skill_id(path)}: {lines} lines (max {MAX_LINES})"


@pytest.mark.parametrize("path", skill_files(), ids=skill_id)
def test_cited_files_exist(path):
    missing = missing_cited_files(path)
    assert not missing, f"{skill_id(path)} cites files that do not exist: {missing}"


@pytest.mark.parametrize("path", skill_files(), ids=skill_id)
def test_no_development_files_in_skill(path):
    found = development_files(path.parent)
    assert not found, (f"{skill_id(path)} ships development files {found}; "
                       "keep forge logs in docs/forge/ and scenarios in evals/")


def test_name_exemptions_point_to_real_skills():
    real = {skill_id(p) for p in skill_files()}
    assert NAME_EXEMPT <= real, f"not found: {sorted(NAME_EXEMPT - real)}"


# ------------------------------------------------------------ the checks themselves

def write_skill(tmp_path: Path, folder: str, frontmatter: str, body: str = "# X\n") -> Path:
    skill = tmp_path / folder / "SKILL.md"
    skill.parent.mkdir(parents=True)
    skill.write_text(f"---\n{frontmatter}\n---\n{body}", encoding="utf-8")
    return skill


@pytest.mark.parametrize("folder, frontmatter, expected", [
    ("demo", "name: demo\ndescription: Does X. Use whenever Y.", []),
    ("demo", "name: demo\ndescription: Does X.\ndisable-model-invocation: true", []),
    ("demo", "name: Demo_Skill\ndescription: Does X.", ["kebab-case", "differs"]),
    ("other", "name: demo\ndescription: Does X.", ["differs"]),
    ("demo", "name: demo\ndescription: Use for <file> inputs.", ["angle brackets"]),
    ("demo", "name: demo\ndescription: Does X.\nversion: 1.0", ["unknown keys: version"]),
    ("demo", "name: demo\ndescription: " + "x" * 1025, ["1025 characters"]),
])
def test_frontmatter_problems(tmp_path, monkeypatch, folder, frontmatter, expected):
    monkeypatch.setattr(sys.modules[__name__], "REPO", tmp_path)
    found = frontmatter_problems(write_skill(tmp_path, folder, frontmatter))
    assert len(found) == len(expected)
    for problem, fragment in zip(found, expected):
        assert fragment in problem


def test_missing_cited_files(tmp_path, monkeypatch):
    monkeypatch.setattr(sys.modules[__name__], "REPO", tmp_path)
    body = "# X\nRead `references/a.md`, run `scripts/tool.py` and `scripts/gone.py`.\n"
    skill = write_skill(tmp_path, "plugin/skills/demo", "name: demo\ndescription: d", body)
    (skill.parent / "references").mkdir()
    (skill.parent / "references" / "a.md").write_text("a", encoding="utf-8")
    (tmp_path / "plugin" / "scripts").mkdir()                 # plugin-level script
    (tmp_path / "plugin" / "scripts" / "tool.py").write_text("", encoding="utf-8")
    assert missing_cited_files(skill) == ["scripts/gone.py"]


def test_development_files(tmp_path):
    skill_dir = tmp_path / "demo"
    (skill_dir / "templates").mkdir(parents=True)
    (skill_dir / "templates" / "forge-log.md").write_text("", encoding="utf-8")
    (skill_dir / "docs").mkdir()
    (skill_dir / "docs" / "demo-log.md").write_text("", encoding="utf-8")
    (skill_dir / "demo-scenarios.md").write_text("", encoding="utf-8")
    assert development_files(skill_dir) == ["demo-scenarios.md", "docs/demo-log.md"]
