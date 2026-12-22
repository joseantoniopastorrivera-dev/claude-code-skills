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
tests/                  21 pytest cases on temporary git repos
```

Run the scripts with `python -I -X utf8 <script> --help` and the tests with `python -m pytest tests`.

## Versions

| Version | What changed |
| --- | --- |
| 2.0.0 | Skills renamed to English (`normalize-names`, `classify-downloads`) |
| 2.1.0 | `--trash` on Linux through `gio trash`, `--dev` default per system, `#C` also read as C#, `subjects.json` pointing at the renamed repos, 21 tests |

## Linux

`normalize.py` works as is. `classify.py` defaults `--dev` to `C:/dev` on Windows and `~/dev` elsewhere, and `--trash` uses `gio trash` on Linux (it exits without deleting anything if `gio` is missing). Use `python3`.

## License

Free to use, no redistribution: see [LICENSE](LICENSE).
