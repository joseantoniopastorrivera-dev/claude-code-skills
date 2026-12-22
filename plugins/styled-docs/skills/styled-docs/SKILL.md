---
name: styled-docs
description: Turns a Markdown text into a PDF, DOCX and/or ODT (the user chooses) that follows a fixed set of rules for its document type - study guide or theory summary for an exam, assignment or practical work to hand in, or presentation of a topic - always with a clickable table of contents whose entries jump to their section. Use it when the user asks for a PDF, Word or ODT of notes, a study guide, an assignment or a topic, asks to "make a PDF with a linked index", or when another skill (such as exam-ready) needs a document generated.
---

# Styled documents

One Markdown file in; PDF, DOCX and/or ODT out (the user picks), built with python-docx and OpenOffice 4 and checked before delivery. Talk to the user in their language; the document is written in the language set in its config (`es-ES` by default).

The plugin root is two levels above this skill's folder (`skills/styled-docs/` -> plugin root). Scripts live in `<plugin>/scripts/` and run with plain `python` (`python3` on Linux), not `python -I`: python-docx and Pillow are in the user site-packages.

## 1. Configurator: pick the type

Skip steps 1 and 2 when the caller already gives the type and formats (another skill passes `--type` and `--formats`), or when `<name>.styled-docs.json` already sits next to the Markdown (the rules were chosen before; say so in one line).

Otherwise ask with these options (`python <plugin>/scripts/build.py --list-types` prints them):

| Type | For |
| --- | --- |
| `study-guide` | Theory summary or exam study guide |
| `assignment` | Assignment or practical work to hand in |
| `topic-presentation` | Presentation of one specific topic |

## 2. Show the rules and let the user change them

Run `python <plugin>/scripts/build.py --show-config --type <type>` and show the rules as a short table (cover, numbering, notes, footer, fonts, language...). `references/document-types.md` explains every rule. Ask what to change only if the user has not said; each change becomes one `--set key=value` (`--set cover=true`, `--set toc.depth=3`, `--set meta.author="Name"`). Title, author, subject, school, course and date can also go in a front matter block at the top of the Markdown.

Then ask **which files the user wants**, as a multiple choice: PDF, DOCX, ODT (any combination; PDF alone is the default when nobody chooses). Pass the answer as `--formats pdf` or `--formats pdf,docx`. It is saved with the rules, so the next build of the same file does not ask again; a caller that passes `--formats` skips the question too.

**Never** switch off the clickable table of contents; it is the one rule every type keeps. This holds when the user or a teacher asks for it too: say so in one line, offer `--set toc.depth=1` and show the page count before and after. Do not strip it from the DOCX or the PDF by hand.

## 3. Write the Markdown

Follow `references/markdown-rules.md`: headings, tables, notes `[^id]` (printed as (n) with a link to the note and a "↑ back" link), callouts with `>`, a `{.compact}` cheat-sheet section, page breaks and ASCII art in code blocks (no emojis inside drawings). Graded coursework: write it complete, as the user's rules ask.

## 4. Build

```text
python <plugin>/scripts/build.py <file.md> --type <type> [--set ...] --out-dir <folder>
```

It writes the DOCX, converts it with OpenOffice to ODT and PDF, writes the real page numbers back into the DOCX, checks the PDF and keeps only the formats chosen. It also saves the rules and formats used to `<name>.styled-docs.json` next to the Markdown. Exit codes: 0 ok; 1 link check failed; 2 config error; 3 OpenOffice failed (see `references/troubleshooting.md`).

## 5. Check before delivering

- The output line `link check: N internal links land on a page (expected M), 0 broken` must show 0 broken and N >= M. If not, the PDF is not delivered: fix the cause first.
- Read every `warning:` line (missing bibliography, link to a missing section, note without definition, code too wide) and fix the Markdown or tell the user why it stays.
- For a new kind of content, look at the PDF once (`pdftotext -layout` or open it) to see that ASCII art lines join up and the table of contents shows page numbers.

## 6. Deliver

Give the paths of the files chosen, the page count and any remaining warning. Commits only if the user asks.

## Common rationalizations

| Rationalization | Reality |
| --- | --- |
| "The rule stops me removing it on my own; the user is asking, so it does not apply" | The rule holds when the user or a teacher asks. Keep the index and offer one level (`toc.depth=1`). |
| "`build.py` has no switch for it, so I'll delete it from the DOCX and convert by hand" | A missing switch is the rule at work. Editing the DOCX or the PDF by hand skips the link check too. |
| "Nobody clicks those entries; I'll deliver and mention the broken ones" | A PDF with broken links is not delivered. Fix the anchor and rebuild: it takes minutes. |

## Red flags

- About to remove, hide or unlink the table of contents, for any reason
- A python-docx script or an `soffice` command run outside `build.py` to produce the delivered file
- Saying the link check "no longer applies" to this document
- Delivering a PDF whose last `link check` line shows a broken link
