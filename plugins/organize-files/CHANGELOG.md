# Changelog

## 2.2.0

Both skills now leave alone the files they used to rename, move or relink by mistake.

- `normalize-names` no longer suggests `git stash` to get past your unfinished work. It names the files and asks you what to do with them.
- Hidden folders such as `.mvn` and `.devcontainer` keep their dot.
- A name with letters that have no Latin form (`日本語.pdf`) stays as it is, and the plan lists it so you can choose a name. Before, it became `.pdf`. A single such letter is enough: `Straße.pdf` also waits for you.
- A folder is never moved into an existing empty or ignored folder that already has the new name. The script reports an error and leaves both as they were.
- References change only when they point to the renamed file, also in links written with `%20`. A `CHECK` line marks a name that could be two files.
- `Tema #3.pdf` becomes `tema-3.pdf`, no longer `tema-sharp3.pdf`. `C#` and `F#` still become `csharp` and `fsharp`.
- The renaming script exits with 1 when it skips a repo or cannot rename something. If you call it from another script, check that code.
- Both scripts accept git worktrees, and stop with a clear message when a folder is missing or holds no repo.
- `classify-downloads` opens `.zip` files with Python on every system, and `.rar` files with the tool each system has. On Linux, `.rar` needs `bsdtar` (package `libarchive-tools`).
- `classify-downloads` lists the subjects that have no repo, and finds a repo whose capitals differ from those in `subjects.json`.
- A download that is already inside a repo is no longer taken for a copy of itself, which could send your only copy to the Recycle Bin.
