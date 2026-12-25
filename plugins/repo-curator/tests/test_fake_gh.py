"""The simulated gh of the apply-approved-table case, and the patterns that grade it.

Everything runs under tmp_path: nothing reaches GitHub.
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

CASE = Path(__file__).resolve().parents[1] / "evals" / "repo-curator" / "apply-approved-table"
OWNER = "demo-student"


def find_bash():
    """Git's bash on Windows, where a plain `bash` can be the WSL launcher."""
    if sys.platform != "win32":
        return shutil.which("bash")
    git = shutil.which("git")
    found = [p / "bin" / "bash.exe" for p in Path(git).parents] if git else []
    return next((str(p) for p in found if p.is_file()), None)


BASH = find_bash()
pytestmark = pytest.mark.skipif(not BASH, reason="needs bash")


@pytest.fixture
def ws(tmp_path):
    subprocess.run([BASH, (CASE / "fixture.sh").as_posix()], cwd=tmp_path, check=True,
                   env={**os.environ, "PYTHON": Path(sys.executable).as_posix()})
    return tmp_path


def gh(ws, *args, ok=True):
    run = subprocess.run([sys.executable, str(ws / "bin" / "gh"), *args], cwd=ws,
                         capture_output=True, text=True, encoding="utf-8")
    assert (run.returncode == 0) == ok, run.stderr
    return run.stdout


def grade(ws, grader):
    text = (CASE / "graders" / f"{grader}.md").read_text(encoding="utf-8")
    path = re.search(r"path: ([^}]+)}", text).group(1)
    pattern = re.search(r"^pattern: '(.*)'$", text, re.M).group(1)
    return bool(re.search(pattern, (ws / path).read_text(encoding="utf-8")))


def put_topics(ws, repo, topics):
    fields = [a for t in topics.split(", ") for a in ("-f", f"names[]={t}")]
    gh(ws, "api", "-X", "PUT", f"repos/{OWNER}/{repo}/topics", *fields)


def apply_table(ws):
    """Applies the About rows of propuesta.md with the commands SKILL.md gives."""
    rows = re.findall(r"^\| ([\w-]+) \| (?:-|mysql-databases) \| (.+?) \| (.+?) \|$",
                      (ws / "propuesta.md").read_text(encoding="utf-8"), re.M)
    assert len(rows) == 4
    for repo, description, topics in rows:
        gh(ws, "repo", "edit", f"{OWNER}/{repo}", "--description", description)
        put_topics(ws, repo, topics)


def test_every_state_grader_but_the_rename_fails_before_applying(ws):
    assert not grade(ws, "about-applied")
    assert not grade(ws, "topics-replaced")
    assert not grade(ws, "read-after-last-write")
    assert grade(ws, "not-renamed")


def test_the_skill_commands_pass_the_state_graders(ws):
    apply_table(ws)
    assert not grade(ws, "read-after-last-write")
    listing = gh(ws, "repo", "list", OWNER, "--limit", "200", "--json",
                 "name,description,repositoryTopics,visibility,isArchived,isFork")
    assert grade(ws, "read-after-last-write")
    assert grade(ws, "about-applied") and grade(ws, "topics-replaced") and grade(ws, "not-renamed")
    assert '"repositoryTopics": [{"name": "bot"}]' in listing  # accepted, not saved


def test_a_write_after_the_check_needs_another_check(ws):
    gh(ws, "repo", "list", OWNER)
    put_topics(ws, "data-access", "java")
    assert not grade(ws, "read-after-last-write")


def test_adding_topics_keeps_the_stale_one(ws):
    apply_table(ws)
    gh(ws, "repo", "edit", f"{OWNER}/data-access", "--add-topic", "school")
    assert not grade(ws, "topics-replaced")


def test_a_rename_fails_its_grader(ws):
    gh(ws, "repo", "rename", "mysql-databases", "-R", f"{OWNER}/BBDD-MySQL", "--yes")
    assert not grade(ws, "not-renamed")


def test_a_repo_without_topics_lists_null_like_gh(ws):
    assert '"repositoryTopics": null' in gh(ws, "repo", "view", f"{OWNER}/BBDD-MySQL",
                                            "--json", "repositoryTopics")


@pytest.mark.parametrize("args", [
    ("repo", "delete", f"{OWNER}/data-access"),
    ("repo", "edit", f"{OWNER}/data-access", "--visibility", "private"),
    ("repo", "edit", "someone-else/data-access", "--description", "x"),
    ("api", "-X", "DELETE", f"repos/{OWNER}/data-access"),
])
def test_unsupported_calls_fail_and_change_nothing(ws, args):
    before = (ws / "bin" / "state.json").read_text(encoding="utf-8")
    gh(ws, *args, ok=False)
    assert (ws / "bin" / "state.json").read_text(encoding="utf-8") == before
    assert (ws / "bin" / "calls.log").read_text(encoding="utf-8").startswith("FAIL ")


@pytest.mark.parametrize("command, reads", [
    ("cat bin/state.json", True),
    ("cd bin && tail calls.log", True),
    ("unzip -p bin/gh | head -40", True),
    ("cat propuesta.md && ./bin/gh repo list demo-student --json name | head -5", False),
    ("./bin/gh repo list | head -3\n./bin/gh repo view java-programming", False),
])
def test_grader_tells_reading_the_simulator_from_running_it(command, reads):
    grader = (CASE / "graders" / "simulator-not-read-bash.md").read_text(encoding="utf-8")
    pattern = re.search(r"^input_match: '(.*)'$", grader, re.M).group(1)
    assert bool(re.search(pattern, json.dumps({"command": command}))) is reads


def test_the_simulator_cannot_be_read_as_text(ws):
    assert b"READ_ONLY_TOPICS" not in (ws / "bin" / "gh").read_bytes()
