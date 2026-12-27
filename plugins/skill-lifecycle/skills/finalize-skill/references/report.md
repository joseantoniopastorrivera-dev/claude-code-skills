# Report structure and generation

Read this at step 3 of `finalize-skill`, when writing and building the final report.

## Structure

The same for every skill; never drop or reorder a section. One with nothing to tell keeps its number and its title, with one line that says so.

- **Cover:** skill name, one line of what it does, author, date and version.
- **Table of contents with links** that jump to each section (internal bookmarks, not only page numbers).

1. **Idea**: what the skill does and when to use it, presented the way skill guidelines describe a skill (what it achieves, then when to use it), and where it comes from. Never a list of what it does not do: a professional report presents what the skill is.
2. **Design**: flow (ASCII diagram), structure and the decisions taken.
3. **Implementation**: files, scripts and how they work.
4. **Tests**: automated tests, tests with real material and cold tests.
5. **Incidents**: one table with No. (I-01…), incident, cause, fix and status (Resuelta / No resuelta / Sin impacto). The other sections cite them as **I-0N**; there is no second incident table.
6. **Changes after testing**: what was rewritten because of the tests, before → after.
7. **Integration with other skills**: which skills it calls or is called by, and why those.
8. **Operating system review** (in Spanish, «Revisión por sistema»): step 1 of the checklist, with the «Tested on» table of step 4.
9. **Lessons learned**: each one as a short paragraph that says what happened in this skill and what it teaches for the next one. Concrete, with the example; no slogans the reader has to decode.
10. **Use of AI**: say that it was developed with **Claude Code** (Anthropic), with the model used, under the author's direction and review. List the tools and their use, and summarise the main instructions in formal, correct wording: never transcribe the user's prompts literally.
11. **Proposed improvements**: the proposals of step 5, so they stay in the report.
12. **References**

Sections follow the order of the work **without repeating content** between them.

## Generation

Preferably with the `styled-docs` skill, which does steps 1 to 3 below: `python <styled-docs>/scripts/build.py <report>.md --type assignment --set cover=true --set forbid_emojis=true --formats pdf --no-save --out-dir docs/informes/<plugin>` and, for English, the same with `--set language=en-US` added. `forbid_emojis` makes the build warn about any emoji left; remove them before delivering. `styled-docs` still writes a DOCX on the way (OpenOffice turns it into the PDF) and deletes it when only the PDF is asked for. Keep the `.md` sources next to the reports so they can be regenerated.

By hand (on a failure, note it in this file):

1. `python-docx` creates a temporary `.docx` (it is not delivered): table of contents with hyperlinks to bookmarks, tables and images. Run it with plain `python`, not `python -I` (Pillow and python-docx live in the user site-packages). Level-1 titles use a custom paragraph style, not `Heading 1`: OpenOffice puts `Heading 1` in its numbered outline and prints "2. 2. Design".
2. OpenOffice 4 converts it to PDF with `scripts/aoo_convert.py` (in the skill's folder), run with OpenOffice's own Python, the one inside its `program` folder. Never use `soffice --convert-to`: that is LibreOffice, and Apache OpenOffice opens a window and hangs. Delete the `.docx` afterwards.

   | System | OpenOffice's Python |
   | --- | --- |
   | Windows | `C:\Program Files (x86)\OpenOffice 4\program\python.exe` |
   | Linux | `/opt/openoffice4/program/python` |

   ```text
   <OpenOffice python> scripts/aoo_convert.py <file>.docx <file>.pdf
   ```

   The script also restores the bookmark names, which OpenOffice renames to Bookmark, Bookmark1… on import (the table of contents links would otherwise lead nowhere).
3. Check the PDF: every table of contents link has a destination, the images show, no accents are broken and there are no emojis.
4. Repeat with the English text only for `<skill-name>-en.pdf`.
