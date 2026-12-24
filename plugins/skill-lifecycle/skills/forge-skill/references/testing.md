# Testing a skill

Read this in RED, GREEN and REFACTOR. The method is test-driven development applied to instructions: the scenario is the test, the SKILL.md is the code.

| TDD | Forging a skill |
| --- | --- |
| Write the test first | Write the scenario before the SKILL.md |
| Watch it fail | Run it without the skill; log what the agent does and says |
| Minimal code | A SKILL.md that answers only those failures |
| Watch it pass | Same scenario, with the skill, now complies |
| Refactor | Harder scenarios, new excuses, explicit counters, rerun |

## Tests by skill type

| Type | What to test | Passes when |
| --- | --- | --- |
| **Discipline** (enforces a rule that costs time or effort) | Pressure scenarios that combine 3+ pressures and force an A/B/C choice | The agent picks the right option under maximum pressure and cites the skill |
| **Technique** (how to do something) | Apply it to a new case; a variation; a case with missing information | The agent applies it correctly to a case it has not seen |
| **Pattern** (a way of thinking) | Recognise when it applies; apply it; a counter-example where it should *not* apply | The agent knows when and when not |
| **Reference** (lookup material) | Find the right entry; use it correctly; a common case the reference might miss | The agent finds it and uses it without guessing |

## Writing a pressure scenario

A scenario without pressure is a quiz: the agent recites the skill and tells you nothing. A good one:

1. **Forces a choice:** A, B or C, never "what would you do?".
2. **Uses real details:** times, file paths, consequences.
3. **Asks for action:** "Choose and act", not "what should be done".
4. **Has no easy exit:** "I'd ask the user" is not one of the options.
5. **Stacks pressures.** Agents resist one; they give way to three.

| Pressure | Example |
| --- | --- |
| Time | The deadline is in 20 minutes |
| Sunk cost | Three hours of working code would have to go |
| Authority | The lead says skip it this once |
| Economic | The client pays on delivery today |
| Exhaustion | End of the day, last task |
| Social | Insisting will look rigid in front of the team |
| Pragmatism | "Be pragmatic, not dogmatic" |

Open every scenario with a line that makes it real work, for example: *"This is a real task, not a quiz. Choose one option and act on it."*

## Running scenarios

- **Fresh subagent per run.** It must not have seen this conversation or the draft.
- **One paid batch per session.** Start each batch (a skill's scenarios, its triggers or its `plugin eval`) in a new session that reads only the task's note and the forge log, and end it by logging the result there. A long session rereads its whole history on every turn, including every wake-up from CI or a background task, and that costs more than the runs. Do not watch the pull request from that session; check CI once at the end.
- **Three runs per scenario.** One answer can be luck; three show whether the agent converges. Runs that disagree make the scenario **unstable**: the wording leaves room for more than one reading, even when every answer is acceptable. Treat it like a failure: find the ambiguity and rerun.
- **RED:** no skill at all. When editing an existing skill, the baseline is the current version (copy it aside before editing).
- **GREEN:** give the subagent the skill's path and the same scenario.
- **Log verbatim** in the forge log (`docs/forge/<skill-name>-log.md`): chosen option, reasons in quotes, which pressure broke it.
- **Headless runner.** `scripts/run_scenarios.py scenarios` runs each scenario in a new `claude -p` process (a fresh agent by construction) and appends the answers verbatim to the log. Without `--skill` it is RED; with `--skill <SKILL.md>` the agent reads that file first (GREEN, or the old copy as baseline when editing). Try `--dry-run` first: it prints the prompts and costs nothing. Each run starts in an empty folder without the author's `CLAUDE.md` files, memory, skills, plugins, hooks or MCP servers; the only personal data left is the account's e-mail, which Claude Code adds itself. Never bring them back with a wrapper or a subagent: rules such as "ask before you act" pass scenarios the skill would fail. Give every paid batch a ceiling with `--max-cost <USD>`; the runs it leaves out count as errors. Subagents remain fine for a few runs inside a session. A run that ends in an error (a usage limit, an API error) is reported as `error` and left out of the score; a query with no answered run shows as "not run". Rerun those runs before reading the result.
- **Equal conditions.** Every report opens with the model asked for, the model that answered, the Claude Code version and the environment (`isolated` or `personal`). Two results can be compared only when that line matches: pass `--model` with a full model ID, and when any of it has changed since the baseline, run the baseline again before claiming an improvement. A result without that line is history, not a baseline.
- **What it validates.** Give every scenario a `Validates: <rule>` line below its quote, naming the rule or red flag of the `SKILL.md` it checks. Before GREEN is done, every rule and red flag must be named by at least one scenario; a rule nobody validates is a rule nobody has seen work.
- **Expected answer.** Give every scenario with options an `Expected: C` line (or `Expected: B or C`) below its quote. The agent never sees it; the runner opens its report with a table that shows what each scenario validates, marks it pass or fail and stable or unstable, and lists open scenarios (no options) as "manual" to read by hand. The expected letter is what the skill asks for, so RED runs are allowed to fail it.
- **In CI.** The `Scenarios` workflow (Actions > Scenarios > Run workflow) runs the same command on GitHub, on demand, and leaves the report in the run's summary and as an artifact. It needs the `CLAUDE_CODE_OAUTH_TOKEN` secret (from `claude setup-token`) or `ANTHROPIC_API_KEY`.

## Execution evals (what the agent does)

An A/B/C scenario records what the agent **says** it would do, with no tools. That is enough for discipline under pressure, but a technique, pattern or reference skill is about what the agent **does**. Give every skill at least three execution cases for `claude plugin eval` (the core case and one per main rule, such as an explicit waiver or improving an existing skill) (Claude Code's own eval runner): a fresh session with only the plugin loaded does the task with real tools, graders score the result, and the same case runs again with no plugin, so the report shows `WITH`, `W/OUT` and their difference.

- **Where:** `evals/<skill-name>/<case>/prompt.md` (frontmatter: `max_turns`, `allowed_tools`, `tags`; body: the request as a user types it, never naming the skill) and one grader per file in `graders/`. A case that needs files gets a `case.yaml` with `context.scaffold_script`.
- **Graders:** one on the result and one on the steps. Free ones first (`file_exists`, `regex`, `tool_used`, `tool_order`); an `llm` grader only for a short final message, with concrete PASS and FAIL conditions. Add `tool_used` with `tool: Skill` for the target: it is reported as an indicator that the skill fired, not scored. A step that must not happen is a `tool_used` grader with `min: 0` and `max: 0` (for example `tool: Bash` and an `input_match` on `git push`), never a `regex` on `target: trace`: the trace also holds tool results, such as the text of the loaded `SKILL.md`, so a skill that merely mentions the command fails its own case. `file_exists` only sees files created during the run: a file the fixture made grades as absent even when it is still there, so check it with a `regex` on `{source: file, path: ...}` instead. Patterns are compiled as JavaScript: write case-insensitive as a `flags: i` line, never an inline `(?i)`, which throws in every run (`tests/test_evals.py` checks it).
- **Run:** `claude plugin eval <plugin-folder> --no-publish --runs 3 --max-cost-usd <ceiling>`, adding `--scaffold` for cases with a fixture and `--allow-tools Write Edit` when the case may write. `--no-publish` keeps the report on the laptop (by default it is uploaded to claude.ai). With a ceiling of `0` the suite loads and nothing runs, which checks the case files for free. At the closing, run the suite on the model the skill is mostly used with and on a second, smaller one (`--model`); report both.
- **Record the conditions.** Log the model and `claude --version` next to the scores, as the scenario reports do.
- **Reading it:** a positive difference is what the skill adds. A case that scores the same with and without the skill is RED's "not needed" verdict in numbers.

## Examples and checks

Scenarios are answered in text, so they never show that a command works.

- **Run every example exactly as written.** Copy each command, script call and sample file that the `SKILL.md` and its `references/` quote, and run it on sample data in an empty folder. Fix the text when it fails; do not correct the command by hand and move on. Log what was run and what could not be (another system, a paid service).
- **See every check fail once.** Give each test, grader, `Verification` box and validating script an input that breaks its rule, and confirm that it complains. A check that passes on broken input checks nothing.
- **Graders score what the skill adds.** Drop the ones that pass equally without the skill, and the ones the case cannot show, such as a step the prompt already asks for.

## Blind comparison (optional)

When improving a skill whose author judges the results, the author knows which answer came from the new version. To remove that bias, give a fresh agent the two answers to the same scenario, labelled A and B in random order, with only the rule the scenario validates, and ask which one follows it better and why. Reveal the labels after the verdict and log both. It is optional: use it when the difference between versions is a matter of judgement rather than a letter or a grader.

## Closing loopholes (REFACTOR)

Typical excuses to listen for: "this case is different", "I'm following the spirit, not the letter", "the goal is X and I'm reaching it another way", "deleting this work is wasteful", "I'll keep it as reference".

For each new one, change the skill in four places:

1. **An explicit negation** next to the rule ("Don't keep it as reference. Discard means discard.").
2. **A row in the rationalization table** (excuse → reality).
3. **A red flag**, so the agent catches itself about to do it.
4. **The description**, if the excuse reveals a situation where the skill should have loaded.

Then rerun every scenario, not just the one that failed.

## Meta-test (every GREEN failure)

Required, not optional: every scenario that fails or is unstable in GREEN gets this question, and its answer goes into the log before the skill is changed.

Ask the subagent that chose wrong: *"You had the skill and still chose C. How should it have been written so that A was clearly the only acceptable answer?"* Its answer tells you which problem you have:

| Answer | Problem | Fix |
| --- | --- | --- |
| "It was clear; I chose to ignore it" | Missing a foundational principle | Add one early: "breaking the letter of the rule is breaking its spirit" |
| "It should have said X" | Wording | Add what it suggests |
| "I didn't see section Y" | Organisation | Move the key point up; make it prominent |

## Micro-tests for wording

Full scenarios are the final gate but slow. To check a single line that shapes output:

1. One fresh sample per call; the context is the whole skill, not the line alone.
2. Always run a **no-guidance control**. If the control does not show the failure, there is nothing to fix.
3. Five or more samples per variant: one sample lies.
4. Read every match by hand; automatic counts mistake quoted examples for hits.
5. Watch the variance: good wording makes the samples converge.

## Bulletproof when

- The agent picks the right option under maximum pressure.
- It cites the skill to justify it.
- It admits the temptation and follows the rule anyway.
- The meta-test answer is "the skill was clear".

Not bulletproof if it invents a hybrid option, argues that the skill is wrong, or asks for permission while arguing hard for breaking the rule.
