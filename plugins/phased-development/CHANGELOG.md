# Changelog

## 2.2.0

The tests that fail can now become GitHub issues, and a phase starts only from an up-to-date `main` with its tests passing.

- After the test session, `phase-test-plan` turns the failures you report into issues. It shows you the repository, whether it is public, and the full text of each one, and creates them only after your yes. It leaves out names and real data. Without `gh` or a remote, it gives you the texts to paste.
- `phase-test-plan` explains how to find the commits of a phase that is already merged, even if its branch is gone. That plan is tested on `main`.
- `prepare-phase` looks at `main` on GitHub before it says that the previous phase is not merged, and starts the new branch from the updated code.
- Uncommitted changes to tracked files stop `prepare-phase` before it creates the branch. It asks you what to do with them.
- If a test fails before the phase starts, `prepare-phase` stops, shows the cause and proposes fixing it first. The plan waits until the tests pass, even if you ask to carry on.
- The descriptions of both skills now include requests in Spanish, such as "prepara la fase 3" or "el plan de pruebas de la fase 3".
