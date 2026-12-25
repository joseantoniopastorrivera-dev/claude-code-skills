# Changelog

## 2.1.0

Different songs that share a name, such as two tracks called "Intro", no longer show up as extra copies, so the list of what can go is safer to follow.

- A file name counts as a duplicate signal only when it tells the artist, or when the tags do. Track and disc numbers and "Unknown Artist" are no artist, and tags that name someone else keep two files apart. Exact copies and identical FLAC audio are still found whatever their names.
- Titles in Cyrillic, Japanese and other alphabets are compared in full.
- Two files with the same artist and title but more than 3 seconds apart are marked `REVIEW` instead of `EXTRA`: they may be a radio edit and a long mix. Their size is not in the total.
- AIFF files count as lossless, and half-finished AIFF downloads are detected.
- A mistyped folder gives an error instead of being created and reported as empty.
- Running `duplicates.py` before `inventory.py` tells you what to do.
- `--lang=es` works like `--lang es`.
- Asked to delete or move the extra copies, Claude hands you the list and explains what breaks in your player or DJ program.

If you read `files.csv` with a script of your own, add the new `REVIEW` value. The figures of a library may change: run both steps again.
