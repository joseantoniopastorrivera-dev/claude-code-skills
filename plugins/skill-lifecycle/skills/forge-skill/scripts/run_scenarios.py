#!/usr/bin/env python3
"""Run forge-skill scenarios and trigger queries headless with `claude -p`.

Each run is a new `claude -p` process, so it is a fresh agent that has not seen
the conversation where the skill was written. It starts in an empty temporary
folder without the author's CLAUDE.md files, memory, skills, plugins, hooks or MCP
servers, so what it does comes from Claude and the skill alone (`triggers --real`
and `--full-context` load them on purpose). Results are appended verbatim to the
forge log, under a line with the model and the Claude Code version.

  # RED: no skill at all
  python run_scenarios.py scenarios --file evals/x-scenarios.md --label RED --log docs/forge/x-log.md

  # GREEN (or the old version of an edited skill as baseline): the agent reads this SKILL.md first
  python run_scenarios.py scenarios --file evals/x-scenarios.md --label GREEN \
      --skill skills/x/SKILL.md --only S-04,S-05 --log docs/forge/x-log.md

  # Triggers: the agent sees only names and descriptions and says which it would load
  python run_scenarios.py triggers --file evals/x-triggers.json --target x \
      --skill skills/x/SKILL.md --skill skills/y/SKILL.md --log docs/forge/x-log.md

  # Triggers, real activation: a real session with the plugin loaded; a query counts
  # as triggered only if the agent calls the Skill tool for the target
  python run_scenarios.py triggers --file evals/x-triggers.json --target x --real .

A scenario may carry an `Expected: C` line and a `Validates: <rule>` line (outside
its quote, so the agent never sees them); the report then marks each scenario as
pass or fail, as stable or unstable across runs, and names the rule it covers. Add --dry-run to
print the prompts without calling claude (no cost), and --max-cost 5 to start no new
run once the batch has spent five dollars.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SCENARIO_HEADING = re.compile(r"^##\s+(S-\d+[a-z]?)\b\s*(.*)$")
EXPECTED_LINE = re.compile(r"^Expected:\s*(.+)$", re.I)
VALIDATES_LINE = re.compile(r"^Validates:\s*(.+)$", re.I)


# ---------------------------------------------------------------- parsing

def _quote_text(lines: list[str]) -> str:
    """Join the blockquote lines ('> ...') of a block, without the '>' marks."""
    out = [re.sub(r"^>\s?", "", ln) for ln in lines if ln.startswith(">")]
    return "\n".join(out).strip()


def parse_scenarios(text: str) -> tuple[str, list[dict]]:
    """Return (common preamble, scenarios) from a scenarios Markdown file.

    The preamble is the first blockquote before the first scenario heading.
    Each scenario is a '## S-NN Title' section; its prompt is its blockquote.
    """
    preamble_lines: list[str] = []
    scenarios: list[dict] = []
    current: dict | None = None
    for line in text.splitlines():
        m = SCENARIO_HEADING.match(line)
        if m:
            current = {"id": m.group(1), "title": m.group(2).strip(), "lines": []}
            scenarios.append(current)
        elif line.startswith("## "):
            current = None           # a non-scenario section ends the previous one
        elif current is not None:
            current["lines"].append(line)
        elif not scenarios:
            preamble_lines.append(line)
    preamble = _quote_text(preamble_lines)
    result = []
    for s in scenarios:
        prompt = _quote_text(s["lines"])
        if prompt:                   # a heading without a quoted prompt is not runnable
            result.append({"id": s["id"], "title": s["title"], "prompt": prompt,
                           "options": has_options(prompt),
                           "expected": _expected(s["lines"]),
                           "validates": _validates(s["lines"])})
    return preamble, result


OPTION_LINE = re.compile(r"^[A-D]\)\s", re.M)


def has_options(prompt: str) -> bool:
    """True when the prompt offers lettered options ('A) ...')."""
    return bool(OPTION_LINE.search(prompt))


def _validates(lines: list[str]) -> str:
    """The rule a scenario checks, from its 'Validates: ...' line; '' if none."""
    for line in lines:
        m = VALIDATES_LINE.match(line.strip())
        if m:
            return m.group(1).strip()
    return ""


def _expected(lines: list[str]) -> set[str]:
    """Letters from an 'Expected: C' (or 'Expected: B or C') line; empty if none."""
    for line in lines:
        m = EXPECTED_LINE.match(line.strip())
        if m:
            return set(re.findall(r"\b([A-D])\b", m.group(1)))
    return set()


TOP_KEY = re.compile(r"^([A-Za-z_][\w-]*):(.*)$")


def _block_scalar(indicator: str, body: list[str]) -> str:
    """Value of a YAML block scalar: '>' folds lines into one, '|' keeps them."""
    lines = [ln.strip() for ln in body]
    while lines and not lines[-1]:
        lines.pop()
    if indicator.startswith("|"):
        return "\n".join(lines)
    paragraphs, current = [], []
    for ln in lines:                 # a blank line starts a new paragraph when folding
        if ln:
            current.append(ln)
        else:
            paragraphs.append(" ".join(current))
            current = []
    paragraphs.append(" ".join(current))
    return "\n".join(paragraphs)


def _scalar(first: str, body: list[str]) -> str:
    """Value of a plain or quoted YAML scalar that may go on over indented lines."""
    text = " ".join([first.strip()] + [ln.strip() for ln in body if ln.strip()]).strip()
    if len(text) >= 2 and text[0] == text[-1] == "'":
        return text[1:-1].replace("''", "'")
    if len(text) >= 2 and text[0] == text[-1] == '"':
        return text[1:-1].replace('\\"', '"')
    return text


def read_frontmatter(skill_md: Path) -> dict:
    """Read 'name' and 'description' from a SKILL.md frontmatter.

    Handles the YAML a SKILL.md uses: plain and quoted values, values that go on
    over indented lines, and block scalars ('>' and '|', with '-' or '+').
    No YAML library is needed, so the script runs on a bare Python.
    """
    text = skill_md.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    if not m:
        raise ValueError(f"{skill_md}: no frontmatter")
    entries: list[tuple[str, str, list[str]]] = []
    for line in m.group(1).splitlines():
        top = TOP_KEY.match(line)
        if top:
            entries.append((top.group(1), top.group(2), []))
        elif entries:
            entries[-1][2].append(line)
    fields = {}
    for key, first, body in entries:
        if key not in ("name", "description"):
            continue
        head = first.strip()
        fields[key] = (_block_scalar(head, body) if head[:1] in (">", "|")
                       else _scalar(first, body))
    if not fields.get("name") or not fields.get("description"):
        raise ValueError(f"{skill_md}: frontmatter needs name and description")
    return fields


# ---------------------------------------------------------------- prompts

def scenario_prompt(preamble: str, scenario: dict, skill: Path | None) -> str:
    parts = [preamble] if preamble else []
    if skill is None:
        parts.append("Do not use any tools: answer in text only.")
    else:
        parts.append(
            f"First read the skill at `{skill.resolve()}` with the Read tool (only that file). "
            "Apart from that read, do not use any tools: answer in text only."
        )
    parts.append("Scenario:\n" + scenario["prompt"])
    return "\n\n".join(parts)


def trigger_prompt(catalog: list[dict], query: str) -> str:
    listing = "\n".join(f"- {s['name']}: {s['description']}" for s in catalog)
    return (
        "You are Claude Code. These are the only skills installed, by name and description:\n\n"
        f"{listing}\n\n"
        f"The user writes: «{query}»\n\n"
        "Which skill would you load before answering, if any? Do not answer the request. "
        'Reply with JSON only: {"skill": "<name or none>", "why": "<one line>"}'
    )


# ---------------------------------------------------------------- running

MINIMAL_SYSTEM = "You are Claude Code, Anthropic's CLI for Claude."

# Keeps the author's own setup out of a run. --safe-mode drops every CLAUDE.md, the
# auto memory, skills, plugins, hooks and MCP servers but still reads the settings
# files; --setting-sources "" drops those, and alone it would let the memory in.
ISOLATED = ["--safe-mode", "--setting-sources", "", "--strict-mcp-config"]


def build_command(tools: str, model: str | None, minimal: bool = False,
                  full_context: bool = False, skill: Path | None = None) -> list[str]:
    """The claude command line. The prompt is not in it: it goes through standard input,
    so its length is not capped by the command-line limit (~32 000 chars on Windows)."""
    exe = shutil.which("claude") or "claude"
    cmd = [exe, "-p", "--output-format", "json",
           "--no-session-persistence", "--disable-slash-commands", "--tools", tools]
    if not full_context:
        cmd += ISOLATED
    if minimal:                      # no tool docs either: a fraction of the cost
        cmd += ["--system-prompt", MINIMAL_SYSTEM]
    if skill:                        # outside the run's folder: without this, Read is refused
        cmd += ["--add-dir", str(Path(skill).resolve().parent)]
    if model:
        cmd += ["--model", model]
    return cmd


def claude_version() -> str:
    """The version of the claude on the PATH, e.g. '2.1.353'."""
    proc = subprocess.run([shutil.which("claude") or "claude", "--version"],
                          capture_output=True, text=True, encoding="utf-8")
    return (proc.stdout.split() or ["unknown"])[0]


def run_claude(prompt: str, tools: str, model: str | None, cwd: Path | None, timeout: int,
               minimal: bool = False, full_context: bool = False,
               skill: Path | None = None) -> dict:
    """Run one fresh headless agent; return its answer text, cost and models.

    Without a cwd it runs in an empty temporary folder: inside a repository, Claude
    Code adds the git user, the branch and the last commits to the context."""
    if cwd is None:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as empty:
            return run_claude(prompt, tools, model, Path(empty), timeout, minimal,
                              full_context, skill)
    proc = subprocess.run(build_command(tools, model, minimal, full_context, skill),
                          input=prompt, cwd=cwd, capture_output=True, text=True,
                          encoding="utf-8", timeout=timeout)
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        data = {"result": proc.stdout}
    text = str(data.get("result") or "").strip()
    if proc.returncode != 0 or data.get("is_error"):
        # The reason of an API error is in claude's JSON; stderr may hold only warnings.
        text = f"[error {proc.returncode}] {text or proc.stderr.strip()}"
    return {"text": text, "cost": float(data.get("total_cost_usd") or 0.0),
            "models": sorted(data.get("modelUsage") or {})}


def is_failed_run(result: dict) -> bool:
    """True when the claude process itself failed, so the run holds no answer."""
    return result["text"].startswith("[error ")


def parse_choice(answer: str) -> str:
    """The option letter an answer starts with ('**C**' -> 'C'), also after a choosing
    verb ('**Elijo B.**', 'I choose C', 'Opción A'), or '?'."""
    m = re.match(r"^\W*(?:(?:elijo|elegiría|escojo|opción|option|i choose|i pick|choice)\W+)?"
                 r"(?:(?:la|el|the|option|opción)\s+)?\(?([A-D])\b", answer.strip(), re.I)
    return m.group(1) if m else "?"


def skill_from_tool(block: dict) -> str:
    """The skill a tool call loads: the Skill tool's 'skill' input without its plugin
    prefix ('skill-lifecycle:forge-skill' -> 'forge-skill'), or the folder of a
    SKILL.md the agent reads. Any other tool means no skill was loaded first."""
    name, data = block.get("name", ""), block.get("input") or {}
    if name == "Skill":
        return str(data.get("skill", "?")).split(":")[-1].strip() or "?"
    path = str(data.get("file_path", "")).replace("\\", "/")
    if name == "Read" and path.endswith("/SKILL.md"):
        return path.rsplit("/", 2)[-2]
    return "none"


# Dollars per million input tokens, by model family. Rounded up on purpose: this feeds
# --max-cost, and a brake that estimates low does not brake.
# shortcut: written by hand from the public price list, update when a family gets dearer.
INPUT_PRICE = {"opus": 5.0, "sonnet": 3.0, "haiku": 1.0}
DEAREST_PRICE = 10.0


def estimate_cost(model: str, usage: dict) -> float:
    """Upper estimate, in dollars, of one message: writing the cache costs at most twice
    the input price, reading it a tenth and the output five times as much."""
    price = next((p for family, p in INPUT_PRICE.items() if family in model), DEAREST_PRICE)
    weighted = sum(weight * int(usage.get(kind) or 0) for kind, weight in (
        ("input_tokens", 1), ("cache_creation_input_tokens", 2),
        ("cache_read_input_tokens", 0.1), ("output_tokens", 5)))
    return price * weighted / 1_000_000


def scan_stream(lines) -> dict:
    """Read a `claude -p --output-format stream-json` stream up to the first tool call.

    Returns {"pick": skill or "none", "tool": first tool called or "", "cost": dollars,
    "estimate": dollars the tokens seen cost at most, "tokens": tokens sent and received
    so far, "models": models that answered, "stopped": True when it stopped at a tool
    call}. A run that ends without any tool call picked no skill. Stopping early
    is what keeps a real trigger run cheap: the agent never does the task. A stopped
    run never reaches the result event that carries the cost, so its tokens (input,
    cache writes, cache reads and output of the messages seen) are the measure."""
    tokens, estimate, models = 0, 0.0, set()

    def found(pick: str, **rest) -> dict:
        return {"pick": pick, "tool": "", "cost": 0.0, "stopped": False, "tokens": tokens,
                "estimate": estimate, "models": sorted(models), **rest}

    for line in lines:
        try:
            event = json.loads(line)
        except (json.JSONDecodeError, TypeError):
            continue
        if not isinstance(event, dict):
            continue
        if event.get("type") == "assistant":
            message = event.get("message") or {}
            usage = message.get("usage") or {}
            tokens += sum(int(usage.get(k) or 0) for k in (
                "input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens",
                "output_tokens"))
            estimate += estimate_cost(str(message.get("model")), usage)
            if message.get("model"):
                models.add(message["model"])
            for block in message.get("content") or []:
                if isinstance(block, dict) and block.get("type") == "tool_use":
                    return found(skill_from_tool(block), tool=block.get("name", ""),
                                 stopped=True)
        if event.get("type") == "result":
            # An error result (usage limit, API error) is no answer, not "no skill".
            pick = "error" if event.get("is_error") else "none"
            return found(pick, cost=float(event.get("total_cost_usd") or 0.0))
    return found("?")


def real_trigger_command(plugin_dir: Path, model: str | None) -> list[str]:
    """A real Claude Code session with the plugin loaded from disk: the user's own
    skills and plugins load too, as they would in a normal session."""
    exe = shutil.which("claude") or "claude"
    cmd = [exe, "-p", "--output-format", "stream-json", "--verbose",
           "--no-session-persistence", "--max-turns", "1",
           "--plugin-dir", str(Path(plugin_dir).resolve())]
    if model:
        cmd += ["--model", model]
    return cmd


def run_claude_real(query: str, plugin_dir: Path, model: str | None, timeout: int) -> dict:
    """Send the query as the user's message and stop at the first tool call.

    It runs in an empty temporary folder, so a project that already enables the
    plugin does not load it twice."""
    # ignore_cleanup_errors: on Windows a child of the killed claude can keep the
    # folder open for a moment (WinError 32); a folder left in the temp directory is harmless.
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as cwd:
        proc = subprocess.Popen(real_trigger_command(plugin_dir, model), cwd=cwd,
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
        timer = threading.Timer(timeout, proc.kill)
        timer.start()
        try:
            proc.stdin.write(query)
            proc.stdin.close()
            found = scan_stream(proc.stdout)
        finally:
            timer.cancel()
            if proc.poll() is None:
                proc.kill()
            proc.wait()
    shown = found["pick"]
    if shown == "none" and found["tool"]:
        shown = f"none ({found['tool']})"          # which tool it reached for instead
    return {"text": json.dumps({"skill": shown}), "cost": found["cost"],
            "estimate": found["estimate"], "tokens": found["tokens"], "models": found["models"]}


def parse_trigger(answer: str) -> str:
    m = re.search(r"\{.*\}", answer, re.S)
    if m:
        try:
            return str(json.loads(m.group(0)).get("skill", "?")).strip()
        except json.JSONDecodeError:
            pass
    return "?"


def _run_all(jobs: list[tuple], args) -> list[dict]:
    spent: list[float] = []          # dollars of the runs that have ended

    def one(job):
        key, prompt, tools = job
        if args.dry_run:
            return {"key": key, "text": prompt, "cost": 0.0}
        if args.max_cost is not None and sum(spent) >= args.max_cost:
            return {"key": key, "cost": 0.0,
                    "text": f"[error cost] not run: --max-cost ${args.max_cost:g} reached"}
        if getattr(args, "real", None):
            result = run_claude_real(prompt, args.real, args.model, args.timeout)
        else:
            triggers = args.command == "triggers"
            full = triggers and args.full_context
            result = run_claude(prompt, tools, args.model,
                                args.cwd or (Path.cwd() if full else None), args.timeout,
                                minimal=triggers and not full, full_context=full,
                                skill=None if triggers else args.skill)
        spent.append(max(result["cost"], result.get("estimate", 0.0)))
        return {"key": key, **result}
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        return list(pool.map(one, jobs))


# ---------------------------------------------------------------- commands

def run_conditions(args, results: list[dict]) -> str:
    """What a result depends on besides the skill, so two reports can be compared."""
    observed = sorted({m for r in results for m in r.get("models", [])})
    version = "not called" if args.dry_run else claude_version()
    own = getattr(args, "real", None) or getattr(args, "full_context", False)
    return (f"Model: {args.model or 'default'} requested, {', '.join(observed) or 'none'} "
            f"observed. Claude Code: {version}. "
            f"Environment: {'personal' if own else 'isolated'}.")


def judge(expected: set[str], choices: list[str]) -> str:
    """'pass' if every run chose an expected letter, 'fail' if any did not,
    'manual' when the scenario has no expected letter (an open question)."""
    if not expected:
        return "manual"
    return "pass" if choices and all(c in expected for c in choices) else "fail"


def stability(choices: list[str]) -> str:
    """'stable' when every run chose the same letter, 'unstable' when they differ.
    A clear skill makes the agent converge; disagreement means ambiguous wording,
    even when every letter is acceptable. Open scenarios ('?') are read by hand."""
    letters = [c for c in choices if c not in ("?", "-", "error")]
    if len(letters) < 2:
        return "-"
    return "stable" if len(set(letters)) == 1 else "unstable"


def summary_table(scenarios: list[dict], results: list[dict]) -> list[str]:
    """One row per scenario: the rule it validates, expected letters, letters chosen
    in each run, stability across runs and verdict."""
    with_options = {s["id"] for s in scenarios if s.get("options", True)}
    choices: dict[str, list[str]] = {}
    for r in results:
        # An open scenario has no letter to read: an answer starting with the
        # Spanish word "A" is not option A (I-11).
        letter = parse_choice(r["text"]) if r["key"][0] in with_options else "-"
        choices.setdefault(r["key"][0], []).append("error" if is_failed_run(r) else letter)
    rows = ["| Scenario | Validates | Expected | Chosen | Stability | Result |",
            "|---|---|---|---|---|---|"]
    verdicts, unstable = [], 0
    for s in scenarios:
        got = choices.get(s["id"], [])
        verdict = judge(s["expected"], got)
        steady = stability(got)
        verdicts.append(verdict)
        unstable += steady == "unstable"
        rows.append(f"| {s['id']} {s['title']} | {s.get('validates') or '-'} | "
                    f"{' or '.join(sorted(s['expected'])) or '-'} | {', '.join(got)} | "
                    f"{steady} | {verdict} |")
    auto = [v for v in verdicts if v != "manual"]
    rows += ["", f"Passed: {auto.count('pass')}/{len(auto)} with an expected answer; "
                 f"{verdicts.count('manual')} to read by hand; {unstable} unstable."]
    return rows


def cmd_scenarios(args) -> str:
    preamble, scenarios = parse_scenarios(Path(args.file).read_text(encoding="utf-8"))
    if args.only:
        wanted = {s.strip() for s in args.only.split(",")}
        scenarios = [s for s in scenarios if s["id"] in wanted]
    if not scenarios:
        sys.exit("No scenarios to run.")
    tools = "Read" if args.skill else ""
    open_ids = {s["id"] for s in scenarios if not s["options"]}
    jobs = [((s["id"], s["title"], n), scenario_prompt(preamble, s, args.skill), tools)
            for s in scenarios for n in range(1, args.runs + 1)]
    results = _run_all(jobs, args)
    args.failed_runs, args.total_runs = sum(map(is_failed_run, results)), len(results)

    skill_note = f", skill `{args.skill}`" if args.skill else ", no skill"
    lines = [f"### Headless {args.label}: {dt.date.today().isoformat()}{skill_note}", "",
             run_conditions(args, results), ""]
    lines += summary_table(scenarios, results) + [""]
    total = 0.0
    for r in results:
        sid, title, n = r["key"]
        total += r["cost"]
        choice = ("error" if is_failed_run(r) else
                  "open" if sid in open_ids else parse_choice(r["text"]))
        lines.append(f"#### {sid} {title}, run {n}: **{choice}**")
        lines.append("")
        lines += ["> " + ln if ln else ">" for ln in r["text"].splitlines()]
        lines.append("")
    lines.append(f"Cost: ${total:.2f}")
    return "\n".join(lines) + "\n"


def one_line(query: str, limit: int = 160) -> str:
    """A query as a table cell: pasted content has line breaks and pipes, and is long."""
    text = " ".join(query.split()).replace("|", "\\|")
    return text if len(text) <= limit else text[:limit].rstrip("\\") + "…"


def cmd_triggers(args) -> str:
    queries = json.loads(Path(args.file).read_text(encoding="utf-8"))
    if args.real:
        # Real activation: the query is the user's message to a real session with the
        # plugin loaded; what counts is whether the agent calls the Skill tool.
        if not (Path(args.real) / ".claude-plugin" / "plugin.json").is_file():
            sys.exit(f"--real {args.real} is not a plugin folder (no .claude-plugin/plugin.json).")
        jobs = [((i, n), q["query"], "")
                for i, q in enumerate(queries) for n in range(1, args.runs + 1)]
        if args.dry_run:
            cmd = " ".join(real_trigger_command(Path(args.real), args.model))
            return f"{len(jobs)} real runs, each: {cmd} < query\n"
    else:
        if not args.skill:
            sys.exit("--skill is required unless --real is given.")
        catalog = [read_frontmatter(Path(p)) for p in args.skill]
        if args.catalog:
            catalog += json.loads(Path(args.catalog).read_text(encoding="utf-8"))
        if args.target not in {s["name"] for s in catalog}:
            sys.exit(f"--target {args.target} is not in the catalog.")
        jobs = [((i, n), trigger_prompt(catalog, q["query"]), "")
                for i, q in enumerate(queries) for n in range(1, args.runs + 1)]
        if args.dry_run:             # one prompt is enough to see the shape; nothing to score
            return f"{len(jobs)} runs. First prompt:\n\n{jobs[0][1]}\n"
    results = _run_all(jobs, args)

    picks: dict[int, list[str]] = {}
    total, tokens = 0.0, 0
    for r in results:
        picks.setdefault(r["key"][0], []).append(
            "error" if is_failed_run(r) else parse_trigger(r["text"]))
        total += r["cost"]
        tokens += r.get("tokens", 0)

    mode = "real activation" if args.real else "self-reported"
    lines = [f"### Headless triggers ({mode}): {dt.date.today().isoformat()}, "
             f"target `{args.target}`", "", run_conditions(args, results), "",
             "| Query | Should | Picks | Hits |", "|---|---|---|---|"]
    passed = not_run = errored = 0
    for i, q in enumerate(queries):
        got = picks.get(i, [])
        answered = [p for p in got if p != "error"]   # an errored run gave no answer
        errored += len(got) - len(answered)
        shown = ", ".join(p if len(p) < 40 else p[:37] + "..." for p in got)
        row = f"| {one_line(q['query'])} | {'yes' if q['should_trigger'] else 'no'} | {shown} | "
        if not answered:
            not_run += 1
            lines.append(row + "not run |")
            continue
        hits = sum((p == args.target) == q["should_trigger"] for p in answered)
        ok = hits * 2 > len(answered)     # majority of the runs behave as expected
        passed += ok
        lines.append(row + f"{hits}/{len(answered)} {'✅' if ok else '❌'} |")
    counted = len(queries) - not_run
    head = f"Passed: {passed}/{counted}"
    if not_run:
        head += f" ({not_run} {'query' if not_run == 1 else 'queries'} not run)"
    lines += ["", f"{head}. Cost: ${total:.2f}"]
    if errored:
        lines[-1] += f" {errored} runs errored and are not counted: rerun them."
    if args.real:                    # stopped runs report no cost; their tokens do
        lines[-1] += (f" (reported by runs that ended on their own). "
                      f"Tokens of all runs: {tokens:,}.")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)
    for name in ("scenarios", "triggers"):
        s = sub.add_parser(name)
        s.add_argument("--file", required=True, help="scenarios .md or triggers .json")
        s.add_argument("--runs", type=int, default=3,
                       help="runs per scenario or query (3: enough to see whether answers agree)")
        s.add_argument("--jobs", type=int, default=4, help="runs in parallel")
        s.add_argument("--model", help="model for the runs (default: claude's own)")
        s.add_argument("--max-cost", type=float, metavar="USD",
                       help="start no new run once the batch has spent this much; the runs in "
                            "flight still end (--real estimates its cost from the tokens)")
        s.add_argument("--cwd", type=Path, help="folder the agents run in (default: an empty one)")
        s.add_argument("--timeout", type=int, default=600)
        s.add_argument("--log", type=Path, help="append the results to this forge log")
        s.add_argument("--dry-run", action="store_true", help="print prompts, call nothing")
    sc = sub.choices["scenarios"]
    sc.add_argument("--label", default="RED", help="RED, GREEN, REFACTOR, BASELINE…")
    sc.add_argument("--skill", type=Path, help="SKILL.md the agent reads first (omit for RED)")
    sc.add_argument("--only", help="comma-separated scenario ids, e.g. S-04,S-05")
    tr = sub.choices["triggers"]
    tr.add_argument("--target", required=True, help="name of the skill under test")
    tr.add_argument("--skill", type=Path, action="append",
                    help="SKILL.md of an installed skill (repeat; include the target)")
    tr.add_argument("--real", type=Path, metavar="PLUGIN_DIR",
                    help="real activation: load this plugin in a real session and check "
                         "whether the agent calls the Skill tool (stops at the first tool call)")
    tr.add_argument("--catalog", help="JSON list of extra {name, description} neighbours")
    tr.add_argument("--full-context", action="store_true",
                    help="load the user's full environment (CLAUDE.md, skills); costs ~10x")
    args = p.parse_args(argv)

    report = cmd_scenarios(args) if args.command == "scenarios" else cmd_triggers(args)
    print(report)
    if args.log and not args.dry_run:
        with args.log.open("a", encoding="utf-8") as f:
            f.write("\n" + report)
    # After the report is written: a failed scenario is a result, a failed call is not.
    if args.command == "scenarios" and args.failed_runs:
        sys.exit(f"No answer in {args.failed_runs} of {args.total_runs} runs: "
                 "read the errors in the report and rerun them.")


if __name__ == "__main__":
    main()
