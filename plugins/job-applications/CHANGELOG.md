# Changelog

## 1.1.0

The assistant never sends an application now, even when you confirm it: it fills everything in and leaves you the last click.

- Asked to send one, the assistant tells you what is left to do and gives you the link.
- A cover letter comes out in letter format, with the contact details at the top and the text at a readable size.
- A new check warns you about words in the CV's skills that your master profile does not back. It compares words, so it can miss a level raised with a word the profile uses elsewhere, or a lowercase name the profile only mentions outside its skills.
- Advice about an offer no longer suggests telling the company what you are missing. You see the gap; the letter leaves it out.
- The PDF generator warns you when a document takes more than one page or holds characters it cannot draw, and exits with code 1. A script of yours that checks the exit code will now see those cases fail.
- Requests such as "add my B2 certificate to my CV" or "which applications have had no reply?" now load the right skill, even when you have so many skills installed that Claude Code shortens their descriptions.
