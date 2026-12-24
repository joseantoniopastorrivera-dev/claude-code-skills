# Engine notes and troubleshooting

## Why python-docx + OpenOffice 4 and not make-pdf (gstack)

`make-pdf` (gstack, Chromium) already gives a PDF with a clickable index, and the DI study guide of 2026-11-16 was made with it (115 index links, all with a destination). It is kept as plan B, but it is not the engine because:

- it is not the user's (it depends on gstack and its browser build, which once failed to start on this laptop);
- it has no notes with a way back, and it marked that Spanish guide as `/Lang (en)`;
- its DOCX is "content only" and it gives no ODT; assignments are often handed in as .docx or .odt.

python-docx + OpenOffice gives the three formats from one source, is already proven by `finalize-skill`, and every internal link is a plain bookmark.

Plan B, if OpenOffice is missing or fails: `~/.claude/skills/gstack/make-pdf/dist/pdf generate --toc <file.md> <file.pdf>` (A4: `--page-size a4`), then `python <plugin>/scripts/check_pdf.py <file.pdf>`. Notes will have no "↑ back" link; say so.

## OpenOffice quirks the scripts handle

| Symptom | Cause | Where it is fixed |
| --- | --- | --- |
| Index links lead nowhere | AOO imports DOCX bookmarks as Bookmark, Bookmark1... | `aoo_convert.py` renames them back in document order |
| Index page numbers show 0 or ?? | AOO imports a PAGEREF field as plain text | The DOCX holds the token `[[pg:<bookmark>]]`; `aoo_convert.py` swaps it for a page reference field (`ReferenceFieldPart` PAGE = 0, not 1, which is CHAPTER) |
| DOCX index without numbers | Word does not update fields on open | `build.py` writes the numbers OpenOffice computed into the DOCX, also when only the DOCX is wanted; without OpenOffice it sets `updateFields` so Word asks to refresh |
| Emojis hang above the line, or appear twice | AOO adds a page-anchored copy of each inline picture and aligns the inline one to the top | `aoo_convert.py` removes the copies and sets the inline emojis level with the capitals |
| "2. 2. Title" | Word's `Heading n` styles join AOO's numbered outline | Headings use the custom styles `SD Heading n`; numbers are written as text |
| Box-drawing lines with gaps | Line spacing larger than the font's cell | Code paragraphs use exact spacing of 1.17 × size |
| Conversion hangs | Another OpenOffice open with the same profile, or a missing input file | `aoo_convert.py` uses a private profile and a free port, checks the input and kills its own process on the way out |

Never use `soffice --convert-to`: that is LibreOffice; Apache OpenOffice opens a window and hangs.

## Exit code 3 (OpenOffice failed)

1. Check that `C:\Program Files (x86)\OpenOffice 4\program\python.exe` exists, or set `AOO_PYTHON` to OpenOffice's `program/python`.
2. Look for a leftover headless `soffice` started with `-env:UserInstallation=...aoo-profile-...`; stop only that one, never an OpenOffice the user has open.
3. Run the converter by hand to see its message: `"<AOO python>" <plugin>/scripts/aoo_convert.py file.docx file.pdf`.

## Exit code 1 (link check failed)

`check_pdf.py` lists each broken link: a named destination that does not exist, a target that is not a page, or an internal link exported as a file link (`/GoToR`, `/Launch` or a `#...` URI). Rebuild after fixing the cause; the PDF is not delivered until it passes. `python <plugin>/scripts/check_pdf.py file.pdf --json` also prints, for each working link, the page it starts on and the page it lands on.
