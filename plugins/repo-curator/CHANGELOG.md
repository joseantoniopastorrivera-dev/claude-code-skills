# Changelog

## 0.3.1

Audits now read repos that have no copy on your computer.

- The skill reads the README of a remote repo as plain text. Before, the command it gave returned encoded text.
- It also has a command for the file tree of a remote repo, so the topics can come from the files and not only from the README.
- A repo without topics counts as an empty list, both in the audit and in the final check.
- The skill's description now starts with the requests that load it, so they survive when Claude Code shortens a long list of skills.
