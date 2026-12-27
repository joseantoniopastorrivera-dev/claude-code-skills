# Changelog

## 0.2.0

Every build now checks its links, whichever format you ask for, and a mistake in a rule stops the build with a message that names it.

- Asking only for a DOCX or an ODT also gives real page numbers in the index and a link check. Without OpenOffice you still get the DOCX, with a warning that nobody checked the links.
- Asking only for a PDF or an ODT no longer overwrites and deletes a DOCX with the same name in that folder.
- When OpenOffice fails, the files of the folder stay as they were. Before, a DOCX could end up with marks such as `[[pg:sd_h1]]` in its index.
- A file open in another program, a folder that cannot be written or a wrong value in the saved rules gives one line and exit code 2. Before, it ended with exit code 1, which stands for broken links.
- DOCX and ODT builds also fail on a link to a file of your computer, as PDF builds did.
- A note called in a heading no longer sends the index to the wrong pages.
- A picture that cannot be read, such as an SVG, prints its caption and a warning instead of stopping the build.
- The link check fails when an entry of the index leads nowhere. Before, it could pass.
- The page numbers in the DOCX index match the PDF, also when the text has emojis.
- The ODT no longer prints a copy of a large picture over the first title.
- A note that you define but never call no longer leaves an error line in the index.
- `forbid_emojis=true` lists the emojis on Windows instead of crashing.
- `--set` rejects a rule that does not exist and suggests the closest name. It also rejects values that make no sense, such as `toc.depth=0`. Builds that passed with a misspelt rule now stop with exit code 2.
- Changing the document type of a file you built before applies the rules of the new type and keeps only the rules you had changed.
- Numbered lists with blank lines between items keep counting (1, 2, 3), start at the number you wrote and may hold code blocks.
- Escaped marks such as `\*this\*` print as you wrote them.
- A heading inside a quote no longer breaks the build. When two sections share an id, links go to the first one and the build warns you.
- Files saved with a BOM keep their title block. A missing or unreadable file gives a short message instead of a traceback.
- Emojis sit level with the text, without a gap, and the whole footer has one text size.
