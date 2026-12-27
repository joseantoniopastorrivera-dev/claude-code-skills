---
name: styled-docs
description: Turns notes or a Markdown text into a finished PDF, Word (DOCX) and/or ODT that follows the rules of its document type - study guide or theory summary for an exam, assignment or practical work to hand in, or presentation of a topic - always with a clickable table of contents and checked links. Use it whenever the user wants a PDF, Word or ODT made from notes, a .md file or text pasted in the chat ("pásalo a Word", "hazme un PDF con esto", "make a PDF of this summary"), has to hand in work written in Markdown, asks for an index that jumps to each section, or has edited the Markdown and wants the document generated again, and when another skill (such as exam-ready) needs a document, even if a single conversion command looks enough. Not for reading, merging, filling in or editing a PDF or Word file that already exists, nor for slides or CVs.
---

# Styled documents

One Markdown file in; PDF, DOCX and/or ODT out (the user picks), built with python-docx and OpenOffice 4 and checked before delivery. Talk to the user in their language; the document is written in the language set in its config (`es-ES` by default).

The plugin root is two levels above this skill's folder (`skills/styled-docs/` -> plugin root). Scripts live in `<plugin>/scripts/` and run with plain `python` (`python3` on Linux), not `python -I`: python-docx and Pillow are in the user site-packages.

## When to use

- Notes, a summary, a study guide, an assignment or a topic has to become a PDF, Word or ODT file, from a Markdown file or from text pasted in the chat.
- The Markdown of a document made here has changed and the files must be built again.
- Another skill (`exam-ready`, `finalize-skill`) needs its document generated.

**Not for:** reading, merging, filling in or editing a PDF or Word file that already exists, slides, spreadsheets, CVs, or a repository README.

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

**Never** switch off the clickable table of contents; it is the one rule every type keeps. This holds when the user or a teacher asks for it too: say so in one line, offer `--set toc.depth=1` and show the page count before and after. Do not strip it from the DOCX or the PDF by hand. Deliver the document with its index, and tell the user that the file is theirs and they can delete that page in Word.

## 3. Write the Markdown

Follow `references/markdown-rules.md`: headings, tables, notes `[^id]` (printed as (n) with a link to the note and a "↑ back" link), callouts with `>`, a `{.compact}` cheat-sheet section, page breaks and ASCII art in code blocks (no emojis inside drawings). Graded coursework: write it complete, as the user's rules ask.

## 4. Build

```text
python <plugin>/scripts/build.py <file.md> --type <type> [--set ...] --out-dir <folder>
```

It writes the DOCX, converts it with OpenOffice to ODT and PDF, writes the real page numbers back into the DOCX, checks the links on the PDF and keeps only the formats chosen. The check runs even when the user wants only DOCX or ODT. It also saves the rules and formats used to `<name>.styled-docs.json` next to the Markdown. Exit codes: 0 ok; 1 link check failed; 2 wrong rule, type or format, or a Markdown file that cannot be read; 3 OpenOffice failed (see `references/troubleshooting.md`).

Without OpenOffice only a DOCX can be made. The build then prints a warning instead of the `link check` line: pass on to the user that the links are not checked and that Word fills in the page numbers when it opens the file and they accept the update.

## 5. Deliver

Go through "Verification" first. Then give the paths of the files chosen, the page count and any remaining warning. Commits only if the user asks.

## Common rationalizations

| Rationalization | Reality |
| --- | --- |
| "The rule stops me removing it on my own; the user is asking, so it does not apply" | The rule holds when the user or a teacher asks. Keep the index and offer one level (`toc.depth=1`). |
| "`build.py` has no switch for it, so I'll delete it from the DOCX and convert by hand" | A missing switch is the rule at work. Editing the DOCX or the PDF by hand skips the link check too. |
| "It is their own file and they asked for it plainly" | It is, and they can delete the index in Word as soon as they have the file: say so. What you hand over is what `build.py` made and checked. |
| "Nobody clicks those entries; I'll deliver and mention the broken ones" | A PDF with broken links is not delivered. Fix the anchor and rebuild: it takes minutes. |

## Red flags

- About to remove, hide or unlink the table of contents, for any reason
- A python-docx script or an `soffice` command run outside `build.py` to produce the delivered file
- Saying the link check "no longer applies" to this document
- Delivering a PDF whose last `link check` line shows a broken link

## Verification

Before giving the files to the user:

- [ ] The build ended with exit code 0, and its line `link check: N internal links land on a page (expected M), 0 broken` shows 0 broken and N >= M. If not, nothing is delivered: fix the cause and build again.
- [ ] Every `warning:` line was read (missing bibliography, link to a missing section, note without definition, code too wide) and the Markdown fixed, or the user told why it stays.
- [ ] The table of contents is in the document.
- [ ] For a new kind of content, the PDF was looked at once (`pdftotext -layout` or open it): ASCII art lines join up and the index shows page numbers.
