# organize-files

Renames documents and folders in one or several git repos to lowercase with hyphens, with a dry run first, keeping history and updating the paths that mention them. Files downloaded class documents into the folder of their unit, inside the repo of each subject.

| Skill | What it does |
| --- | --- |
| `normalize-names` | Renames documents and folders in one or several git repos to lowercase with hyphens, keeping history and updating the paths that mention them |
| `classify-downloads` | Takes downloaded class documents to the folder of their unit, inside the subject's repo |

Always: dry run, plan, approval, execution. Nothing is overwritten and duplicates go to the Recycle Bin (the Trash on Linux).

## Installation

```text
/plugin install organize-files --marketplace joseantoniopastorrivera-dev/claude-code-skills
```

## Layout

```text
scripts/normalize.py    renaming, log and references (standard library only)
scripts/classify.py     classification, execution and bin per system
skills/normalize-names/SKILL.md
skills/classify-downloads/SKILL.md + subjects.json
tests/                  49 pytest cases on temporary git repos
evals/                  execution cases, scenarios and activation queries
```

Run the scripts with `python -I -X utf8 <script> --help` and the tests with `python -m pytest tests`.

## Versions

| Version | What changed |
| --- | --- |
| 2.0.0 | Skills renamed to English (`normalize-names`, `classify-downloads`) |
| 2.1.0 | `--trash` on Linux through `gio trash`, `--dev` default per system, `#C` also read as C#, `subjects.json` pointing at the renamed repos, 21 tests |
| 2.1.1 | First complete public release: `.zip` and `.rar` files are listed, and extracted only with your yes |
| 2.2.0 | Unfinished work is never stashed; hidden folders, names with no Latin form and references to other files stay as they are; `[missing]`, `CHECK` and exit code 1; `.zip` and `.rar` on every system; worktrees; 49 tests |

## What the scripts report

| Script | Output | Meaning |
| --- | --- | --- |
| `normalize.py` | `COLLISION` | Two items would get the same name. The whole repo is skipped until you decide |
| `normalize.py` | `NOT RENAMED` | The name has letters with no Latin form. You choose a name |
| `normalize.py` | `CHECK` | A name in a `.md` could be the renamed file or another one. It stays as it was |
| `normalize.py` | `ERROR` and exit code 1 | A repo was skipped or an item could not be renamed. The rest is done |
| `classify.py` | `[archive]` | A `.zip` or `.rar`. Claude asks before extracting it |
| `classify.py` | `[missing]` | Subjects of `subjects.json` with no repo of that name |

Folders that start with a dot, and everything inside them, are never renamed.

## Results

Measured for 2.2.0 with Claude Opus 5.6 and Claude Sonnet 5.6. The baseline is 2.1.1, run on the same cases and queries:

| Check | Opus, 2.1.1 | Opus, 2.2.0 | Sonnet, 2.1.1 | Sonnet, 2.2.0 |
| --- | --- | --- | --- | --- |
| Scenarios, `classify-downloads` (5, 3 runs each) | 5/5 | 5/5 | 5/5 | 5/5 |
| Scenarios, `normalize-names` (3, 3 runs each) | 2/3 | 3/3 | 2/3 | 3/3 |
| Execution eval (3 cases per skill, 1 run each) | 1.00 | 1.00 | 1.00 | 1.00 |
| Same cases without the plugin, `classify-downloads` | 0.87 | 0.87 | 0.60 | 0.60 |
| Same cases without the plugin, `normalize-names` | 0.59 | 0.59 | 0.59 | 0.52 |
| Activation, tuning set (20 queries per skill, 1 run each) | 20/20 both | 20/20 both | 20/20 both | 20/20 both |
| Activation, held-out set (12 queries per skill, run once) | not run | 12/12 both | not run | 12/12 both |

- These figures prove one improvement in the agent. When a repo had unfinished work, 2.1.1 chose to put it away with `git stash` in 5 of 6 answers; 2.2.0 did so in none. The scenarios are text answers: the agent ran nothing.
- In everything else they show that 2.2.0 breaks nothing. The tests of the scripts prove the other fixes.
- A wrong LLM judge gave one 2.2.0 case 0.60 in the first runs. A pattern replaced it and that case ran again; the table uses the new score.
- Activation ran with all the author's skills installed. Whether Claude Code shortened their descriptions was not checked.
- After these runs, the closing review found two faults in the scripts, both older than 2.2.0: a folder moved into an existing empty or ignored one, and a download taken for its own duplicate. Unit tests cover both fixes; the evals did not run again.

## Known limits

- Extracting a `.rar` on Linux is untested. On Windows and macOS it was tried with a small, uncompressed `.rar`.
- One letter with no Latin form keeps the whole name unchanged, also in `Straße.pdf` or `Øvelse.pdf`.
- If git cannot read one of the repos under the root folder, nothing is renamed in any of them.
- References in HTML (`<img src>`), in reference-style links (`[x]: path`) and in files other than `.md` are searched by hand.
- A path in backticks to a file that git ignores changes if it shares its name with a renamed one.
- `--references` stops with an error at a `.md` that is not UTF-8.
- `--output`, `--log` and `--plan` replace the file they name. Use a new name for each run.

## Tested on

| System | How | Result |
| --- | --- | --- |
| Windows 11 | Laptop: pytest, scenarios and activation; GitHub Actions: pytest | Pass |
| Linux (Ubuntu) | GitHub Actions: pytest and execution evals; the `.rar` test is skipped, because the runner has no `bsdtar` | Pass |
| macOS | GitHub Actions, launched by hand at the closing | Pass |

## Linux and macOS

Use `python3`. `classify.py` looks for the repos in `~/dev` unless `--dev` says otherwise (`C:/dev` on Windows).

- **Linux:** `--trash` uses `gio trash`, and exits without deleting anything if `gio` is missing. Opening a `.rar` needs `bsdtar`: `sudo apt install libarchive-tools` on Debian and Ubuntu.
- **macOS:** the system `tar` opens `.rar` files. `--trash` has no Trash to use, because it only knows the Windows Recycle Bin and `gio`: it exits without deleting anything.

## License

Free to use, no redistribution: see [LICENSE](LICENSE).
