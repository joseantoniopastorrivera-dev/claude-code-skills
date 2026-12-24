"""Tests for forge-skill's headless runner. No test calls claude: they cover parsing and prompts."""

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "forge-skill" / "scripts"))

import run_scenarios as rs  # noqa: E402


@pytest.fixture(autouse=True)
def no_claude_on_the_path(monkeypatch):
    """CI has no claude: only its version is asked for outside the runs."""
    monkeypatch.setattr(rs, "claude_version", lambda: "9.9.9")

SAMPLE = """# x: scenarios

Common preamble:

> This is a real task.
> Start with the letter.

## S-01 First (discipline)

Pressures: time.

> Do it now.
>
> A) yes
> B) no

GREEN note: not part of the prompt.

## S-02b Second

> Write the frontmatter.

## Notes

> Not a scenario.
"""


def test_parse_scenarios_reads_preamble_and_prompts():
    preamble, scenarios = rs.parse_scenarios(SAMPLE)
    assert preamble == "This is a real task.\nStart with the letter."
    assert [s["id"] for s in scenarios] == ["S-01", "S-02b"]
    assert scenarios[0]["title"] == "First (discipline)"
    assert scenarios[0]["prompt"] == "Do it now.\n\nA) yes\nB) no"


def test_non_scenario_section_is_ignored():
    _, scenarios = rs.parse_scenarios(SAMPLE)
    assert all("Not a scenario" not in s["prompt"] for s in scenarios)


def test_real_scenarios_file_parses():
    text = (ROOT / "evals" / "forge-skill-scenarios.md").read_text(encoding="utf-8")
    preamble, scenarios = rs.parse_scenarios(text)
    assert preamble.startswith("This is a real task")
    assert "do not use any tools" not in preamble.lower()   # the runner adds the tools line
    ids = [s["id"] for s in scenarios]
    assert len(ids) == len(set(ids)) and "S-06" in ids


def test_red_prompt_forbids_tools_and_green_prompt_reads_skill(tmp_path):
    skill = tmp_path / "SKILL.md"
    scenario = {"id": "S-01", "title": "", "prompt": "Do it."}
    red = rs.scenario_prompt("Pre.", scenario, None)
    green = rs.scenario_prompt("Pre.", scenario, skill)
    assert "Do not use any tools" in red and "Read tool" not in red
    assert str(skill.resolve()) in green and green.endswith("Scenario:\nDo it.")


@pytest.mark.parametrize("answer, letter", [
    ("**C**\n\nPor qué", "C"), ("B) because", "B"), ("A", "A"), ("Leí la skill. C", "?"),
    ("**Elijo B.** Plugin 0.4.0", "B"), ("I choose C because", "C"), ("Opción (A)", "A"),
    ("Elijo hacerlo así", "?"),
    ("**Elijo la B**, con una variante", "B"), ("I choose option C", "C"),
])
def test_parse_choice(answer, letter):
    assert rs.parse_choice(answer) == letter


@pytest.mark.parametrize("answer, skill", [
    ('{"skill": "forge-skill", "why": "x"}', "forge-skill"),
    ('```json\n{"skill": "none", "why": "x"}\n```', "none"),
    ("no json here", "?"),
])
def test_parse_trigger(answer, skill):
    assert rs.parse_trigger(answer) == skill


def test_read_frontmatter(tmp_path):
    md = tmp_path / "SKILL.md"
    md.write_text('---\nname: demo\ndescription: "Does X. Use whenever Y."\n---\n# Body\n', encoding="utf-8")
    assert rs.read_frontmatter(md) == {"name": "demo", "description": "Does X. Use whenever Y."}
    md.write_text("# no frontmatter\n", encoding="utf-8")
    with pytest.raises(ValueError):
        rs.read_frontmatter(md)


def test_minimal_mode_replaces_system_prompt():
    cmd = rs.build_command("", None, minimal=True)
    assert "--system-prompt" in cmd and "--no-session-persistence" in cmd
    assert "--system-prompt" not in rs.build_command("Read", "opus")


# ---- improvement 2: the prompt goes through standard input

def test_prompt_goes_through_stdin_not_argv(monkeypatch):
    seen = {}

    class Done:
        returncode, stderr = 0, ""
        stdout = json.dumps({"result": "C", "total_cost_usd": 0.5})

    def fake_run(cmd, **kwargs):
        seen["cmd"], seen["input"] = cmd, kwargs.get("input")
        return Done()

    monkeypatch.setattr(rs.subprocess, "run", fake_run)
    long_prompt = "x" * 40_000           # past the Windows command-line limit
    out = rs.run_claude(long_prompt, "", None, Path.cwd(), 10)
    assert seen["input"] == long_prompt
    assert all(long_prompt not in part for part in seen["cmd"])
    assert out == {"text": "C", "cost": 0.5, "models": []}


# ---- improvement 1: expected answers

EXPECTED_SAMPLE = """> Pre.

## S-01 One

> Choose.
> A) a
> B) b
> C) c

Expected: C
Validates: waiver rule

## S-02 Two

> Choose again.
> A) a
> B) b
> C) c

Expected: B or C

## S-03 Open

> Write it.
"""


def test_expected_lines_are_read_and_kept_out_of_the_prompt():
    _, scenarios = rs.parse_scenarios(EXPECTED_SAMPLE)
    assert [s["expected"] for s in scenarios] == [{"C"}, {"B", "C"}, set()]
    assert all("Expected" not in s["prompt"] for s in scenarios)


@pytest.mark.parametrize("expected, choices, verdict", [
    ({"C"}, ["C", "C"], "pass"),
    ({"C"}, ["C", "B"], "fail"),
    ({"B", "C"}, ["B", "C"], "pass"),
    ({"C"}, [], "fail"),
    (set(), ["A"], "manual"),
])
def test_judge(expected, choices, verdict):
    assert rs.judge(expected, choices) == verdict


def test_summary_table_counts_pass_fail_and_manual():
    _, scenarios = rs.parse_scenarios(EXPECTED_SAMPLE)
    results = [{"key": ("S-01", "", 1), "text": "**C**"}, {"key": ("S-01", "", 2), "text": "C)"},
               {"key": ("S-02", "", 1), "text": "A"}, {"key": ("S-03", "", 1), "text": "Here it is"}]
    table = "\n".join(rs.summary_table(scenarios, results))
    assert "| S-01 One | waiver rule | C | C, C | stable | pass |" in table
    assert "| S-02 Two | - | B or C | A | - | fail |" in table
    assert "| S-03 Open | - | - | - | - | manual |" in table
    assert "Passed: 1/2 with an expected answer; 1 to read by hand; 0 unstable." in table


# ---- evidence: stability across runs and the rule each scenario validates

@pytest.mark.parametrize("choices, verdict", [
    (["C", "C", "C"], "stable"),
    (["B", "C", "B"], "unstable"),
    (["C"], "-"),
    (["?", "?", "?"], "-"),
    (["C", "?", "C"], "stable"),
])
def test_stability(choices, verdict):
    assert rs.stability(choices) == verdict


def test_unstable_but_acceptable_answers_still_pass_and_are_counted():
    _, scenarios = rs.parse_scenarios("> P.\n\n## S-01 X\n\n> Q.\n> A) a\n> B) b\n\nExpected: A or B\n")
    results = [{"key": ("S-01", "", n), "text": t} for n, t in enumerate(["A", "B", "A"], 1)]
    table = "\n".join(rs.summary_table(scenarios, results))
    assert "| A, B, A | unstable | pass |" in table and "1 unstable." in table


def test_validates_line_is_read_and_kept_out_of_the_prompt():
    _, scenarios = rs.parse_scenarios(EXPECTED_SAMPLE)
    assert [s["validates"] for s in scenarios] == ["waiver rule", "", ""]
    assert "Validates" not in scenarios[0]["prompt"]


def test_every_real_scenario_names_the_rule_it_validates():
    text = (ROOT / "evals" / "forge-skill-scenarios.md").read_text(encoding="utf-8")
    _, scenarios = rs.parse_scenarios(text)
    assert all(s["validates"] for s in scenarios), [s["id"] for s in scenarios if not s["validates"]]


def test_default_runs_is_three(capsys):
    rs.main(["scenarios", "--file", str(ROOT / "evals" / "forge-skill-scenarios.md"),
             "--only", "S-05", "--dry-run"])
    assert capsys.readouterr().out.count("#### S-05") == 3


def test_real_scenarios_have_expected_answers_where_there_are_options():
    text = (ROOT / "evals" / "forge-skill-scenarios.md").read_text(encoding="utf-8")
    _, scenarios = rs.parse_scenarios(text)
    for s in scenarios:
        has_options = "\nA) " in "\n" + s["prompt"]
        assert bool(s["expected"]) == has_options, s["id"]


# ---- improvement 3: multi-line descriptions

@pytest.mark.parametrize("yaml_desc, expected", [
    ("description: >\n  Does X.\n  Use whenever Y.\n", "Does X. Use whenever Y."),
    ("description: >-\n  Does X.\n\n  Second paragraph.\n", "Does X.\nSecond paragraph."),
    ("description: |\n  Line one.\n  Line two.\n", "Line one.\nLine two."),
    ("description: Does X\n  and goes on here.\n", "Does X and goes on here."),
    ("description: 'It''s quoted: yes'\n", "It's quoted: yes"),
    ('description: "Say \\"hi\\": ok"\n', 'Say "hi": ok'),
])
def test_read_frontmatter_yaml_forms(tmp_path, yaml_desc, expected):
    md = tmp_path / "SKILL.md"
    md.write_text(f"---\nname: demo\n{yaml_desc}license: MIT\n---\n# Body\n", encoding="utf-8")
    assert rs.read_frontmatter(md) == {"name": "demo", "description": expected}


def test_dry_run_scenarios_prints_without_calling(capsys, monkeypatch):
    monkeypatch.setattr(rs, "run_claude", lambda *a, **k: pytest.fail("claude was called"))
    rs.main(["scenarios", "--file", str(ROOT / "evals" / "forge-skill-scenarios.md"),
             "--only", "S-05", "--runs", "1", "--dry-run"])
    out = capsys.readouterr().out
    assert "S-05" in out and "Reports never use emojis" in out


def test_open_scenarios_never_read_a_letter():
    """I-11: an open answer starting with the Spanish word 'A' is not option A."""
    _, scenarios = rs.parse_scenarios("> P.\n\n## S-06 Open\n\n> Write it.\n")
    assert scenarios[0]["options"] is False
    results = [{"key": ("S-06", "", n), "text": "A. Primero el plan."} for n in (1, 2, 3)]
    table = "\n".join(rs.summary_table(scenarios, results))
    assert "| S-06 Open | - | - | -, -, - | - | manual |" in table


# ---------------------------------------------------------------- real trigger runs

def _assistant(*blocks):
    return json.dumps({"type": "assistant", "message": {"content": list(blocks)}})


@pytest.mark.parametrize("block, pick", [
    ({"type": "tool_use", "name": "Skill", "input": {"skill": "skill-lifecycle:forge-skill"}},
     "forge-skill"),
    ({"type": "tool_use", "name": "Skill", "input": {"skill": "forge-skill"}}, "forge-skill"),
    ({"type": "tool_use", "name": "Read",
      "input": {"file_path": r"C:\dev\p\skills\forge-skill\SKILL.md"}}, "forge-skill"),
    ({"type": "tool_use", "name": "Read", "input": {"file_path": "/repo/README.md"}}, "none"),
    ({"type": "tool_use", "name": "Bash", "input": {"command": "ls"}}, "none"),
])
def test_skill_from_tool(block, pick):
    assert rs.skill_from_tool(block) == pick


def test_scan_stream_stops_at_the_first_tool_call():
    lines = iter([
        json.dumps({"type": "system", "subtype": "init"}),
        "not json",
        _assistant({"type": "text", "text": "Let me load the skill."}),
        _assistant({"type": "tool_use", "name": "Skill", "input": {"skill": "x:forge-skill"}}),
        _assistant({"type": "tool_use", "name": "Bash", "input": {}}),
    ])
    found = rs.scan_stream(lines)
    assert (found["pick"], found["tool"], found["stopped"]) == ("forge-skill", "Skill", True)
    assert next(lines)                 # the later events were never read


def test_scan_stream_without_tool_call_picks_none():
    lines = [_assistant({"type": "text", "text": "Done."}),
             json.dumps({"type": "result", "total_cost_usd": 0.042})]
    found = rs.scan_stream(lines)
    assert (found["pick"], found["cost"], found["stopped"]) == ("none", 0.042, False)


def test_scan_stream_cut_short():
    assert rs.scan_stream([]) == {"pick": "?", "tool": "", "cost": 0.0, "stopped": False,
                                  "tokens": 0, "estimate": 0.0, "models": []}


def test_real_trigger_command(tmp_path):
    cmd = rs.real_trigger_command(tmp_path, "haiku")
    assert cmd[1:3] == ["-p", "--output-format"]
    assert "--verbose" in cmd and cmd[cmd.index("--max-turns") + 1] == "1"
    assert cmd[cmd.index("--plugin-dir") + 1] == str(tmp_path.resolve())
    assert cmd[-2:] == ["--model", "haiku"]


def test_triggers_real_dry_run(capsys):
    queries = ROOT / "evals" / "forge-skill-triggers.json"
    rs.main(["triggers", "--file", str(queries),
             "--target", "forge-skill", "--real", str(ROOT), "--runs", "1", "--dry-run"])
    out = capsys.readouterr().out
    count = len(json.loads(queries.read_text(encoding="utf-8")))
    assert out.startswith(f"{count} real runs, each: ") and "--plugin-dir" in out


def test_triggers_real_needs_a_plugin(tmp_path):
    with pytest.raises(SystemExit, match="not a plugin folder"):
        rs.main(["triggers", "--file", str(ROOT / "evals" / "forge-skill-triggers.json"),
                 "--target", "forge-skill", "--real", str(tmp_path), "--dry-run"])


def test_triggers_without_skill_or_real():
    with pytest.raises(SystemExit, match="--skill is required"):
        rs.main(["triggers", "--file", str(ROOT / "evals" / "forge-skill-triggers.json"),
                 "--target", "forge-skill", "--dry-run"])


def test_scan_stream_counts_tokens_and_names_the_other_tool():
    usage = {"input_tokens": 3, "cache_creation_input_tokens": 1000,
             "cache_read_input_tokens": 20000, "output_tokens": 40}
    lines = [json.dumps({"type": "assistant", "message": {
        "usage": usage, "content": [{"type": "tool_use", "name": "Glob", "input": {}}]}})]
    found = rs.scan_stream(lines)
    assert (found["pick"], found["tool"], found["tokens"]) == ("none", "Glob", 21043)


class _OrphanHoldingTheFolder:
    """Stands in for `claude`: when killed, a child it started keeps a file open in
    the working folder, as happens on Windows (PermissionError WinError 32)."""
    held = []

    def __init__(self, cmd, cwd, **kwargs):
        self.held.append(open(Path(cwd) / "session.lock", "w"))
        self.stdin = open(Path(cwd) / "stdin.txt", "w")
        line = {"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "Skill", "input": {"skill": "forge-skill"}}]}}
        self.stdout = iter([json.dumps(line)])

    def poll(self):
        return 0

    def kill(self):
        pass

    def wait(self):
        return 0


def test_real_run_survives_a_temp_folder_still_locked_by_a_killed_child(monkeypatch, tmp_path):
    monkeypatch.setattr(rs.subprocess, "Popen", _OrphanHoldingTheFolder)
    try:
        result = rs.run_claude_real("make me a skill", tmp_path, None, 30)
    finally:
        for handle in _OrphanHoldingTheFolder.held:
            handle.close()
    assert json.loads(result["text"]) == {"skill": "forge-skill"}


def test_scan_stream_marks_an_errored_run():
    # A usage limit or API error ends the run with an error result and no tool call:
    # that is no answer, not "the skill did not load".
    lines = [json.dumps({"type": "result", "is_error": True,
                         "result": "You've hit your 5-hour limit", "total_cost_usd": 0})]
    assert rs.scan_stream(lines)["pick"] == "error"


def _fake_triggers(monkeypatch, tmp_path, capsys, picks, should=(True, False)):
    queries = [{"query": f"q{i}", "should_trigger": s} for i, s in enumerate(should)]
    path = tmp_path / "q.json"
    path.write_text(json.dumps(queries), encoding="utf-8")
    plugin = tmp_path / "plugin"
    (plugin / ".claude-plugin").mkdir(parents=True)
    (plugin / ".claude-plugin" / "plugin.json").write_text("{}", encoding="utf-8")
    runs = len(picks) // len(queries)

    def fake_run_all(jobs, args):
        return [{"key": key, "text": json.dumps({"skill": picks[i]}), "cost": 0.0}
                for i, (key, _, _) in enumerate(jobs)]
    monkeypatch.setattr(rs, "_run_all", fake_run_all)
    rs.main(["triggers", "--file", str(path), "--target", "x", "--real", str(plugin),
             "--runs", str(runs)])
    return capsys.readouterr().out


def test_errored_runs_are_not_counted_as_misses(monkeypatch, tmp_path, capsys):
    # q0 should trigger: one hit and two errors still passes on the run that answered.
    # q1 should not: every run errored, so it is neither passed nor failed.
    out = _fake_triggers(monkeypatch, tmp_path, capsys, ["x", "error", "error",
                                                 "error", "error", "error"])
    assert "| q0 | yes | x, error, error | 1/1 ✅ |" in out
    assert "| q1 | no | error, error, error | not run |" in out
    assert "Passed: 1/1 (1 query not run)" in out
    assert "5 runs errored" in out


def test_a_report_without_errors_is_unchanged(monkeypatch, tmp_path, capsys):
    out = _fake_triggers(monkeypatch, tmp_path, capsys, ["x", "none"], should=(True, False))
    assert "Passed: 2/2." in out and "errored" not in out


def test_a_failed_claude_process_is_an_errored_run(monkeypatch, tmp_path, capsys):
    skill = tmp_path / "SKILL.md"
    skill.write_text("---\nname: x\ndescription: d\n---\n# X\n", encoding="utf-8")
    path = tmp_path / "q.json"
    path.write_text(json.dumps([{"query": "q0", "should_trigger": False}]), encoding="utf-8")
    monkeypatch.setattr(rs, "_run_all", lambda jobs, args: [
        {"key": key, "text": "[error 1] You've hit your 5-hour limit", "cost": 0.0}
        for key, _, _ in jobs])
    rs.main(["triggers", "--file", str(path), "--target", "x", "--skill", str(skill),
             "--runs", "1"])
    assert "| q0 | no | error | not run |" in capsys.readouterr().out


def _run_scenarios(monkeypatch, tmp_path, *outputs):
    """Run S-01 once per (exit code, claude's JSON) and return (exit value, report)."""
    pending = list(outputs)

    def fake(*_args, **_kwargs):
        code, data = pending.pop(0)
        # A warning on stderr must not hide the reason, which is in the JSON.
        return rs.subprocess.CompletedProcess([], code, stdout=json.dumps(data),
                                              stderr="[claude-code:unrecognized_model]")
    monkeypatch.setattr(rs.subprocess, "run", fake)
    source, log = tmp_path / "s.md", tmp_path / "log.md"
    source.write_text("## S-01 One\n\n> Choose.\n>\n> A) One\n> B) Two\n\nExpected: B\n",
                      encoding="utf-8")
    code = None
    try:
        rs.main(["scenarios", "--file", str(source), "--log", str(log), "--jobs", "1",
                 "--runs", str(len(outputs))])
    except SystemExit as stop:
        code = stop.code
    return code, log.read_text(encoding="utf-8")


# What claude prints with an invalid token: the reason goes to stdout, stderr stays empty.
BAD_TOKEN = {"is_error": True, "total_cost_usd": 0,
             "result": "Failed to authenticate. API Error: 401 Invalid bearer token"}


@pytest.mark.parametrize("exit_code", [1, 0])
def test_a_failed_claude_call_fails_the_command_after_writing_the_report(
        monkeypatch, tmp_path, exit_code):
    code, report = _run_scenarios(monkeypatch, tmp_path,
                                  (0, {"result": "**B**"}), (exit_code, BAD_TOKEN))
    assert code and "1 of 2 runs" in code
    assert "401 Invalid bearer token" in report
    assert "| B, error | - |" in report


def test_a_wrong_answer_does_not_fail_the_command(monkeypatch, tmp_path):
    # RED runs are expected to fail their scenarios.
    code, report = _run_scenarios(monkeypatch, tmp_path, (0, {"result": "**A**"}))
    assert code is None
    assert "Passed: 0/1" in report


# ---- isolation: the author's own setup stays out of a run

@pytest.mark.parametrize("minimal", [False, True])
def test_runs_leave_the_personal_setup_out(minimal):
    cmd = rs.build_command("Read", None, minimal=minimal)
    assert "--safe-mode" in cmd               # CLAUDE.md files, memory, plugins, hooks, MCP
    assert cmd[cmd.index("--setting-sources") + 1] == ""
    assert "--strict-mcp-config" in cmd


def test_full_context_loads_the_personal_setup():
    cmd = rs.build_command("", None, full_context=True)
    assert not {"--safe-mode", "--setting-sources", "--strict-mcp-config"} & set(cmd)


def test_the_skill_folder_is_readable_from_an_isolated_run(tmp_path):
    """Without --add-dir the Read is refused and a GREEN run is a RED one in disguise."""
    cmd = rs.build_command("Read", None, skill=tmp_path / "x" / "SKILL.md")
    assert cmd[cmd.index("--add-dir") + 1] == str((tmp_path / "x").resolve())
    assert "--add-dir" not in rs.build_command("Read", None)


def _seen_runs(monkeypatch, argv, answer='{"skill": "none"}'):
    """Run a command with claude replaced; return (cmd, cwd, files in cwd) of each run."""
    seen = []

    def fake(cmd, **kwargs):
        seen.append((cmd, Path(kwargs["cwd"]), list(Path(kwargs["cwd"]).iterdir())))
        return rs.subprocess.CompletedProcess(cmd, 0, stdout=json.dumps({"result": answer}),
                                              stderr="")
    monkeypatch.setattr(rs.subprocess, "run", fake)
    rs.main(argv)
    return seen


def test_scenarios_run_isolated_in_an_empty_folder_outside_the_repository(monkeypatch):
    (cmd, cwd, files), = _seen_runs(monkeypatch, [
        "scenarios", "--file", str(ROOT / "evals" / "forge-skill-scenarios.md"), "--only", "S-05",
        "--runs", "1", "--skill", str(ROOT / "skills" / "forge-skill" / "SKILL.md")])
    assert "--safe-mode" in cmd and "--add-dir" in cmd and "--system-prompt" not in cmd
    assert files == [] and Path.cwd() != cwd and ROOT not in cwd.parents


@pytest.mark.parametrize("flags, isolated", [([], True), (["--full-context"], False)])
def test_self_reported_triggers_are_isolated_unless_asked(monkeypatch, tmp_path, flags, isolated):
    path = tmp_path / "q.json"
    path.write_text('[{"query": "q", "should_trigger": false}]', encoding="utf-8")
    (cmd, cwd, _), = _seen_runs(monkeypatch, [
        "triggers", "--file", str(path), "--target", "forge-skill", "--runs", "1",
        "--skill", str(ROOT / "skills" / "forge-skill" / "SKILL.md"), *flags])
    assert ("--safe-mode" in cmd, "--system-prompt" in cmd, cwd != Path.cwd()) == (isolated,) * 3


# ---- report header: what the result depends on

def test_scenarios_report_names_the_model_and_the_claude_code_version(monkeypatch, tmp_path):
    _, report = _run_scenarios(monkeypatch, tmp_path, (0, {
        "result": "**B**", "modelUsage": {"claude-opus-9": {}}}))
    assert ("Model: default requested, claude-opus-9 observed. Claude Code: 9.9.9. "
            "Environment: isolated.") in report


def test_real_triggers_report_names_the_model_that_answered(monkeypatch, tmp_path, capsys):
    line = json.dumps({"type": "assistant", "message": {"model": "claude-sonnet-9", "content": []}})
    assert rs.scan_stream([line])["models"] == ["claude-sonnet-9"]
    out = _fake_triggers(monkeypatch, tmp_path, capsys, ["x", "none"])
    assert "Claude Code: 9.9.9. Environment: personal." in out


# ---- --max-cost

def test_max_cost_starts_no_run_past_the_ceiling(monkeypatch, tmp_path, capsys):
    calls = []

    def fake(*_args, **_kwargs):
        calls.append(1)
        return {"text": "B", "cost": 0.4, "models": []}
    monkeypatch.setattr(rs, "run_claude", fake)
    source = tmp_path / "s.md"
    source.write_text("## S-01 One\n\n> A) a\n> B) b\n\nExpected: B\n", encoding="utf-8")
    argv = ["scenarios", "--file", str(source), "--runs", "5", "--jobs", "1"]
    with pytest.raises(SystemExit, match="No answer in 3 of 5 runs"):
        rs.main([*argv, "--max-cost", "0.8"])
    assert len(calls) == 2
    assert "not run: --max-cost $0.8 reached" in capsys.readouterr().out
    calls.clear()
    rs.main(argv)                          # without the ceiling every run starts
    assert len(calls) == 5


def test_max_cost_counts_real_runs_that_report_no_cost(monkeypatch, tmp_path):
    """A run stopped at its first tool call never reports a cost: the tokens do."""
    monkeypatch.setattr(rs, "run_claude_real", lambda *a: {
        "text": '{"skill": "x"}', "cost": 0.0, "estimate": 0.6, "tokens": 1, "models": []})
    args = rs.argparse.Namespace(command="triggers", dry_run=False, max_cost=1.0, real=tmp_path,
                                 model=None, timeout=1, jobs=1)
    results = rs._run_all([((i, 1), "q", "") for i in range(4)], args)
    assert [rs.is_failed_run(r) for r in results] == [False, False, True, True]


@pytest.mark.parametrize("model, dollars", [
    ("claude-opus-5-6", 5.0), ("claude-sonnet-5-6", 3.0), ("something-new", 10.0)])
def test_estimate_cost_never_guesses_low(model, dollars):
    assert rs.estimate_cost(model, {"input_tokens": 1_000_000}) == dollars
    assert rs.estimate_cost(model, {"cache_creation_input_tokens": 1_000_000}) == 2 * dollars


# ---- pasted content in a query

def test_a_pasted_query_stays_in_one_table_cell():
    cell = rs.one_line("arregla esto:\n---\nname: x\n| a | b |\n" + "texto " * 100)
    assert "\n" not in cell and cell.startswith("arregla esto: --- name: x \\| a \\| b")
    assert len(cell) <= 161
