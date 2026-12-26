# Changelog

## 0.3.0

The safety scan now catches the names of real people, and secrets that used to slip through.

- Claude passes the scan the names of the testers, patients or clients it met in the repo. A name on the page blocks the publication, and the report never prints it.
- The scan finds a Telegram token inside a URL, a secret split by the colours of a code block, passwords in JSON and in Spanish (`contraseña`, `clave`), and real values that start with `test`, `fake`, `dummy` or `example`.
- It also finds more formats of phone numbers, DNI and NIE, negative chat ids, emails with accents, and Windows paths with accents or double backslashes.
- `TOKEN = os.getenv("...")` no longer blocks a page.
- `--allow` needs the whole reviewed text. Before, one letter was enough to hide a real key.
- When the scan cannot run, it exits with code 3. Before, a wrong command returned the code of a blocked page, and a file that is not UTF-8 returned the code of a page to review. If you call `scan_page.py` from your own scripts, check for 3.
- Diagrams are drawn as SVG, so the reader sees them and not their Mermaid source.
- Counting the tests of a repo works in PowerShell too.
- The description says what the skill does and when to use it in its first 120 characters, so both survive when Claude Code shortens a long list of skills.
