# Changelog

## 0.2.0

When the header cannot be generated, the README no longer shows a broken or hand-drawn image, and long titles stay inside the header.

- In a session where `make_header.py` cannot run, the README leaves the header out. You get the exact command to generate it and the line to paste afterwards.
- A long title or subtitle shrinks to fit the header, and a pill widens to hold its word. Before, the text could run past the edge. Headers whose text already fitted come out the same, except for titles of 33 to 36 letters, which are slightly smaller.
- Calling `make_header.py` with an argument missing prints how to use it and exits with code 2. Before, it ended in a traceback. An option it does not know also stops it, where 0.1.1 ignored it.
- `--dark` works in any position, and an empty pill (`"Files,,JDBC"`) is dropped.
- The skill's description now starts with the requests that load it, so they survive when Claude Code shortens a long list of skills.
