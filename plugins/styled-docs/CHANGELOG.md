# Changelog

## 0.2.0

Every build now checks its links, whichever format you ask for, and a mistake in a rule stops the build with a message that names it.

- Asking only for a DOCX or an ODT also gives real page numbers in the index and a link check. Without OpenOffice you still get the DOCX, with a warning that nobody checked the links.
- `--set` rejects a rule that does not exist and suggests the closest name. It also rejects values that make no sense, such as `toc.depth=0`. Builds that passed with a misspelt rule now stop with exit code 2.
- Changing the document type of a file you built before applies the rules of the new type and keeps only the rules you had changed.
- Numbered lists with blank lines between items keep counting (1, 2, 3), start at the number you wrote and may hold code blocks.
- Escaped marks such as `\*this\*` print as you wrote them.
- A heading inside a quote no longer breaks the build. When two sections share an id, links go to the first one and the build warns you.
- Files saved with a BOM keep their title block. A missing or unreadable file gives a short message instead of a traceback.
- Emojis sit level with the text, without a gap, and the whole footer has one text size.
