# Document types and their rules

Every build merges, in this order (later wins): common defaults (`scripts/config.py`) < type profile (`profiles/<type>.json`) < saved config (`<name>.styled-docs.json`) < front matter of the Markdown (`meta` only) < `--set` options. When a document already built gets another `--type`, the new type brings its rules and only what the user had changed is kept.

A `--set` with a rule that does not exist or a value of the wrong kind stops the build with exit code 2. `meta` takes any field.

## Rules per type

| Rule (`key`) | study-guide | assignment | topic-presentation |
| --- | --- | --- | --- |
| Clickable table of contents (`toc`) | yes, depth 3 | yes, depth 2 | yes, depth 2 |
| Page numbers in the index (`toc.page_numbers`) | yes | yes | yes |
| Cover page (`cover`) | no (title block on top) | no | no |
| Numbered headings 1, 1.1 (`numbered_headings`) | no | yes | yes |
| Each H1 on a new page (`chapter_breaks`) | yes | no | yes |
| Notes (n) with link and "↑ back" (`notes`) | yes | yes | yes |
| `>` quotes as shaded callouts (`callouts`) | yes | yes | yes |
| `{.compact}` section in smaller type (`compact_sections`) | yes | no | no |
| Warn when there is no bibliography (`require_bibliography`) | no | yes | yes |
| Footer "Page X of Y" (`footer.enabled`) | yes | yes | yes |
| Author's name in the footer (`footer.with_author`) | no | yes | yes |
| Body size in pt (`fonts.body_size`) | 11 | 11 | 12 |

These choices come from the user (2026-11-22): study guide with notes, test-question callouts, a final cheat sheet and no cover; assignment and topic with 1 / 1.1 numbering, bibliography and a footer with name and page. Cover pages are off by default and turned on with `--set cover=true`.

## Common rules (all types)

| Key | Default | Meaning |
| --- | --- | --- |
| `formats` | pdf | Files delivered; the configurator asks (PDF is the usual answer). `--formats pdf,docx` or `--set formats=pdf`. The DOCX is always built as the intermediate step and removed when not wanted |
| `language` | `es-ES` | Language of the document: spell-check, PDF `/Lang`, printed words (Índice, Notas, ↑ volver, Página X de Y). `en-GB` / `en-US` switch them to English |
| `page.size` | `A4` | `A4` or `LETTER` |
| `page.margins_cm` | 2.5 / 2.0 / 2.5 / 2.0 | top, bottom, left, right |
| `fonts.body`, `fonts.heading` | Calibri | Any font installed on the machine |
| `fonts.mono`, `fonts.mono_size` | Consolas, 9 | Code and ASCII art. It must have box-drawing characters (Consolas and DejaVu Sans Mono do) |
| `emoji_as_images` | true | Emojis become small PNGs, because OpenOffice does not paint colour emoji fonts |
| `forbid_emojis` | false | `true` for formal documents (the skill reports of `finalize-skill`): the build lists every emoji outside code blocks in one warning, so they can be removed |
| `meta.*` | empty | title, subtitle, subject, author, school, course, date |

## Asking the user

Show the merged table for the chosen type and ask, in one question, what to change; then ask which formats to deliver (PDF, DOCX, ODT, multiple choice). Typical changes: cover on, author and course, English language, deeper index (`toc.depth=3`), no chapter breaks in a short study guide. Write each one as `--set`; the build saves the result, so the next build of the same file needs no question.

## Adding a type

Add `profiles/<new-type>.json` with a `label` (`es` and `en`) and only the keys that differ from the defaults, then a row in the table above. `tests/test_config.py` checks that every profile loads and keeps the table of contents on.
