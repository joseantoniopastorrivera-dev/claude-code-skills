# Styled Docs

Claude Code skill that turns one Markdown file into a **PDF, DOCX and/or ODT** (the user chooses which) that follow a fixed set of rules for their document type. Whatever the type, the table of contents is **clickable**: every entry jumps to its section, and the PDF is checked for links without a destination before it is delivered.

| Type | Rules |
| --- | --- |
| `study-guide` | Theory summary or exam guide: title block, index to level 3, notes (n) there and back, callouts, compact cheat sheet, page footer |
| `assignment` | Work to hand in: 1 / 1.1 numbering, bibliography required, footer with name and page |
| `topic-presentation` | One topic: like an assignment, 12 pt, each part on a new page |

Every rule can be changed (`--set cover=true`), the files to deliver are chosen too (`--formats pdf`), and the choice is saved next to the Markdown, so the next build applies it again. The skill `exam-ready` uses this one for its PDFs.

## Installation

```text
/plugin install styled-docs --marketplace joseantoniopastorrivera-dev/claude-code-skills
```

## How it works

```text
notes.md --> configurator (type + --set) --> .styled-docs.json
                 |
           build_docx: python-docx
           (bookmarks, index, notes)
                 |
           aoo_convert: OpenOffice 4
           (bookmark names, page numbers)
                 |
     .docx    .odt    .pdf --> check_pdf
                                 |
                       0 broken -> deliver
                       broken   -> fix, rebuild
```

The engine is python-docx + OpenOffice 4 (the path `finalize-skill` already uses), not gstack's `make-pdf`: it is the user's own, it gives the three formats from one source and notes can link back. `make-pdf` stays as plan B. The reasons and every OpenOffice quirk handled are in `skills/styled-docs/references/troubleshooting.md`.

## Layout

```text
.claude-plugin/plugin.json      name, version, author
profiles/                       one JSON per document type
skills/styled-docs/
  SKILL.md                      the workflow and its checks
  references/
    document-types.md           rules per type, how to change them
    markdown-rules.md           the Markdown subset, notes, ASCII art
    troubleshooting.md          engine choice, OpenOffice quirks
scripts/
  build.py                      CLI: configure, build, convert, check
  config.py                     defaults < profile < saved < --set
  md_parse.py                   Markdown reader (stdlib only)
  docx_writer.py                DOCX with bookmarks and links
  emoji_png.py                  emojis as PNG (Pillow)
  aoo_convert.py                DOCX -> ODT/PDF (OpenOffice Python)
  check_pdf.py                  link check (stdlib only)
tests/                          100 tests (eight run OpenOffice)
```

## Use it

```bash
python scripts/build.py --list-types
python scripts/build.py --show-config --type assignment
python scripts/build.py notes.md --type study-guide --out-dir out --formats pdf
python scripts/build.py work.md --type assignment --set cover=true --set meta.author="Ana"
python scripts/check_pdf.py out/notes.pdf --min-internal 10
```

Needs Python 3 with `python-docx` (and `Pillow` for emojis) and Apache OpenOffice 4. Run with plain `python` (`python3` on Linux).

## Work on it

```bash
python -m pytest tests        # the OpenOffice tests are skipped without it
```

## Results (v0.2.0)

- 100 tests green, eight of them with the real OpenOffice 4.
- Three documents built from start to finish by Claude, once each on Sonnet 5.6 and on Opus 5.6: all three meet every check with the skill and none does without it.
- Six pressure scenarios, three runs each on both models: Claude never drops the clickable index nor delivers a file whose links were not checked. With 0.1.0, one of them failed two runs out of three on Sonnet.
- Ten requests kept aside until the end, half of them for other tools: Opus got ten right and Sonnet eight. Neither loaded the skill for a request that was not its own.
- Twenty-two faults of 0.1.0 fixed. The [changelog](CHANGELOG.md) lists what you will notice.

## Tested on

| System | How | Result |
| --- | --- | --- |
| Windows 11 | Laptop, with OpenOffice 4: all the tests and the PDFs seen by eye | Passes |
| Linux (Ubuntu) | GitHub Actions, without OpenOffice: every test but the eight that need it | Passes |
| macOS | GitHub Actions, without OpenOffice: every test but the eight that need it | Passes |

The DOCX has not been opened in Microsoft Word, and OpenOffice has only been used on Windows.

## Linux

The scripts pick OpenOffice's Python from `/opt/openoffice4/program/python` (or `AOO_PYTHON`) and the Noto Color Emoji font for emojis. Calibri and Consolas are usually missing on Linux: set `fonts.body` and `fonts.mono` (for example DejaVu Sans and DejaVu Sans Mono). `aoo_convert.py` finds OpenOffice's `program/` folder by walking up from the Python that runs it, so no Windows path is needed.

## License

Free to use, no redistribution: see [LICENSE](LICENSE).
