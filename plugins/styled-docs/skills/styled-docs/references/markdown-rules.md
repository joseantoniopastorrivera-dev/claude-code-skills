# Markdown the builder understands

A small, fixed subset (`scripts/md_parse.py`, no third-party packages). Anything else prints as plain text.

## Front matter (optional)

```text
---
title: Guía de repaso de DI
subtitle: Unidades 1 y 4
subject: Desarrollo de Interfaces
author: Ana Pérez
school: Example School
course: 2º DAM
date: Noviembre 2026
---
```

Without `title`, a first line `# Title` becomes the title and is not a section.

## Blocks

| Write | Becomes |
| --- | --- |
| `#` to `####` | Sections with a bookmark each; levels up to `toc.depth` go in the index |
| `# Chuleta {.compact}` | Section on a new page in smaller type, until the next heading of the same level (study guide) |
| `## Title {#my-id}` | Section reachable with `[text](#my-id)`; without it, the GitHub-style slug works (`#tema-2-arquitectura`). If two sections share an id, links go to the first and the build warns |
| `- item` / `1. item`, two-space indent for level 2 | Bullets • ◦ and numbers. Blank lines between items keep the list going, and a list starts at the number written |
| Pipe table with a delimiter row of dashes | Table with a shaded header row that repeats on each page |
| Fenced code block | Monospace block on a grey band, spacing kept (ASCII art goes here) |
| `> text` | Shaded callout with a blue left bar ("Pregunta de test", "Idea clave"). A heading inside it prints in bold and is not a section |
| `![caption](img/file.png)` | Centred image (path relative to the .md), caption underneath |
| `---` | Horizontal rule |
| `<!-- pagebreak -->` | New page |

## Inline

`**bold**`, `*italic*`, `***both***`, `` `code` ``, `[text](#section)`, `[text](https://...)`, `<https://...>`, `\*` for a literal star. `snake_case_words` stay as they are.

## Notes (n), there and back

```text
Hick's law[^hick] says...

[^hick]: Hick and Hyman, 1952.
```

The call prints as a superscript **(1)** linked to the note; the notes go together in a **Notas** section at the end (listed in the index); each note ends with **↑ volver**, which jumps back to the first call. Numbers follow the order of first call. A note called twice keeps one number. A call without a definition, or a definition never called, prints a warning.

## ASCII art

Rules from `ideas/crear-ascii-art/README.md`: inside a code block, about 60 characters wide at most, box-drawing characters (`┌─┐│└┘├┤`) or plain ASCII, **no emojis inside the drawing** (they take two columns; the builder warns). Code lines wider than the page (about 94 characters at 9 pt on A4) wrap and print a warning.

## Emojis

Outside code they are allowed (headings, callouts, text): each one becomes a PNG drawn with the system colour emoji font (Segoe UI Emoji on Windows, Noto Color Emoji on Linux). Without Pillow or the font they stay as text. Formal documents built with `--set forbid_emojis=true` (the skill reports of `finalize-skill`) must have none: the build warns with the list of emojis found.
