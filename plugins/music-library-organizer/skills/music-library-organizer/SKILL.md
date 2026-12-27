---
name: music-library-organizer
description: Read-only health check of a music library of any genre (DJ libraries included). Detects broken or half-finished downloads and finds duplicates by name, file hash and FLAC audio fingerprint, then reports how much space the extra copies take. Moves and deletes nothing. Use when the user wants to know how many duplicates or broken files their music collection has.
license: Free to use. Redistribution not allowed. See LICENSE.txt.
metadata:
  version: "2.1.0"
  author: José Antonio Pastor Rivera
---

# Music Library Organizer

A **read-only** analysis: it tells the user what is wrong with their library without touching a single file. The report is the whole job; what happens to the files afterwards is done by the user, by hand or in their player.

Scripts: `inventory.py` and `duplicates.py`, in the `scripts/` folder next to this file. They need Python 3.8+ and `pip install mutagen` (`python3` on Linux and macOS). Add `--lang en` (or `es`, `nl`) to every command.

## When to use

- The user wants to know how many duplicates, broken files or half-finished downloads their music collection has, or how much space the extra copies take.
- The user wants the list of tracks to download again, or of tracks they only have in lossy quality.

**Not for:** moving, renaming, tagging or converting music, building playlists, or finding duplicates among photos or documents.

## Rules

1. **Read only, also when the user asks for more.** Never move, rename or delete an audio file, whether with these scripts, with another command or as "a separate step". The scripts only write CSVs inside `<root>/_mlo/output/`.
2. **Explain every step** and what each figure means.
3. **Never publish real data** (CSVs, folder names with people's names). Aggregate figures only.

When the user asks to delete or move the extra copies, answer with the list (`files.csv`, rows marked `EXTRA`) and the reason: players and DJ programs find tracks by their path, so a moved file drops out of its playlists and loses its cue points. The user decides and does it.

| Excuse | Reality |
| --- | --- |
| "The rule covers the health check; this is a separate step the user asked for" | It covers the whole request. Hand over the list. |
| "Moving is not deleting, and I keep a log to undo it" | The playlists break the moment the files move. |
| "They are the user's files and there is a backup" | Then the user can remove them, with the list in hand. |

## Phase 0: reconnaissance

- List the top-level folders (folder by folder if a listing is cut off).
- **Playlists inside subfolders** (`X/Playlist/Y`): the "playlist" is the folder that holds the file.
- Ask whether Python is installed and which player or DJ software the user uses.

## Phase 1: inventory

`python "<this skill's folder>/scripts/inventory.py" "<root>" --lang en` → `<root>/_mlo/output/inventory.csv`.

- It reads `.flac`, `.wav`, `.aiff`, `.aif`, `.m4a` and `.mp3`; tell the user about any other audio format in the folder. Folders starting with `_` are skipped.
- `BROKEN`: read error, < 100 KB or < 30 s.
- `TRUNCATED`: lossless with real_kbps (`size·8/duration`) < 250; a half-finished download keeps a header with the full duration.
- SHA-256 only for files that share a size.

## Phase 2: duplicates

`python "<this skill's folder>/scripts/duplicates.py" "<root>" --lang en` → `tracks.csv`, `files.csv`, `to_redownload.csv`.

- Three signals, joined: file name, SHA-256 and FLAC audio MD5. A name counts only when it tells the artist (`Artist - Title`) or the tags do; two files called `01 - Intro` stay apart.
- Best copy: lossless > real_kbps > has tags > size.
- `files.csv` marks each file `KEEP`, `EXTRA`, `REVIEW`, `BROKEN` or `TRUNCATED`. `REVIEW` shares its name with the copy to keep but differs by more than 3 seconds, so it may be another version (radio edit, long mix). It is never an extra copy, and its size is not in the total.
- `tracks.csv` marks doubtful groups (same audio, different names; different durations).

## Report

Summarize for the user: total files, unique tracks, extra copies and the space they take (add up `extra_mb` in `tracks.csv` when the total prints as 0.0 GB), broken and truncated files, tracks to download again, tracks only available in lossy quality, and the doubtful groups and `REVIEW` files worth checking by ear. Point them to `tracks.csv` (one row per track, with the playlists it appears in) and `files.csv` (one row per file).

If the user wants to act on the report (one clean library, playlists rebuilt from the old folders, quarantine instead of deletion, full undo), that is what **Music Library Organizer Pro** does.

## Red flags

- A command that deletes, moves or renames anything under `<root>`
- A `REVIEW` or doubtful file presented as safe to remove

## Verification

- [ ] The report gives every figure of the "Report" section, each with what it means
- [ ] Doubtful groups and `REVIEW` files are listed for the user to check by ear
- [ ] Every music file is where it was; the only new folder is `<root>/_mlo/`
- [ ] No CSV, folder name or track name left the user's computer
