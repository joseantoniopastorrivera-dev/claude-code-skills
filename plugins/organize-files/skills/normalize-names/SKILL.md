---
name: normalize-names
description: Renames documents and folders in git repos to lowercase with hyphens. Use to tidy, clean or normalize file or folder names. Covers PDF, Word, OpenDocument, PowerPoint and Excel in one or several repos, removes accents, keeps the history and updates the paths that mention them. Use it when the user asks to tidy up, clean or normalize file or folder names.
---

# Normalize file and folder names

Turns `UT1.2 Gestión de Tablas.pdf` into `ut1-2-gestion-de-tablas.pdf` and `1ª Evaluación/` into `1a-evaluacion/`, in one or several git repos at once.

Talk to the user in their own language.

Script: `scripts/normalize.py` in this plugin (`../../scripts/normalize.py` from this folder). It only uses Python's standard library. Run it with `python -I -X utf8`: `-X utf8` stops the Windows console from breaking when it prints accented letters.

## Naming rule

- Lowercase; accents removed with NFKD (`ñ→n`, `á→a`, `ª→a`).
- Any other character (space, dot, `_`, `+`, `#`) becomes `-`, with no repeated hyphens and none at the ends.
- The extension is kept, in lowercase. `C#` (also written `#C`) becomes `csharp` so the meaning is not lost, and a `#` that ends any other word becomes `sharp` (`F#` → `fsharp`).
- A name with letters that have no Latin form (`日本語.pdf`) keeps its name: the plan lists it as `NOT RENAMED`. Ask the user for a name.

## What is never renamed

- Folders whose exact name a tool relies on, and everything inside them: `src/`, `Assets/` (Unity), `docs/` (MkDocs), `node_modules/`… and every folder that starts with a dot (`.github/`, `.vscode/`, `.mvn/`).
- **Java and Python packages.** In Java the folder must be named exactly like the `package`. If it changes, it does not compile, and on Windows the error does not even show up (it is case-insensitive): it appears later on Linux or in CI. Fixing a package is a different task, because it means changing code.
- Files that are not documents (code, images…). Their name is usually referenced from the code.

## Steps

1. **Check that each repo is clean** (`git status --porcelain` empty). The script skips the ones with changes. Do not stash or commit those changes to get past it, even if the user says they do not matter: name the files and ask what to do with them. The other repos can go ahead.
2. **Dry run**: `python -I -X utf8 normalize.py <root> --output <scratchpad>/plan.md`. The root can be one repo or a folder with several. Send the plan to the user and **wait for their approval**.
3. **Resolve collisions** before executing: two items that end up with the same name (for example `UT2.3 Modelo.pdf` and `UT2.3-Modelo.pdf`). Compare the hashes: if identical, ask whether to delete one; if not, propose a suffix (`-v1` for the oldest). The script skips the whole repo while there is a collision.
4. **Execute**: `--execute --log <scratchpad>/log.json`. An exit code of 1 means that it skipped a repo or could not rename something: read the `ERROR` lines. The rest is already renamed. It uses `git mv` **in two steps** (`old → tmp → new`): on Windows a case-only change (`Tema.pdf → tema.pdf`) is not detected in one. It moves files first and then folders, from deepest to shallowest.
5. **References**: `--references <log>` changes the names in the `.md` files, in link targets and inside `code`, and only when they form a whole path segment. A `CHECK` line marks a name that may be the renamed file or another one: decide it by reading the text. Then search by hand for the old names in the rest of the text files, also with `%20` instead of spaces, and discard false positives. That "Gimnasio Hércules" contains `Gimnasio` does not make it a path. What usually stays unchanged:
   - folder trees inside code blocks;
   - `cd` and "open folder X" in READMEs and guides;
   - references that were already wrong before the change. Fix them and tell the user.
6. **Verify**: `git status` must only show `R` (renamed) and `M` on the edited texts, never `D` + `??`. In the diff of each text only the path lines should change, not the whole file (line endings).
7. **Commit**: one per repo. One commit per file clutters the history, and splitting "rename" from "fix references" leaves an intermediate commit with broken links. Type `chore`, in the user's commit format. Push only if asked.

## Known problems

- **`Permission denied` when renaming a folder**: some process has it as its working directory (the Claude session, a terminal tab, the IDE). Move the session to the parent folder or ask the user to close that tab. If the user prefers to leave it, leave it.
- **Empty folders**: git does not track them, so the script does not see them. Find them with `os.walk` and rename them with a plain `mv`, also in two steps.
- **External links**: GitHub redirects when a repo is renamed, but not when the paths inside it change. Warn that direct links to files that have been shared stop working.
- **Projects open in the IDE**: after the change they must be reopened from the new path. IntelliJ `.iml` files point to the name of the `.iml` file, which does not change.
