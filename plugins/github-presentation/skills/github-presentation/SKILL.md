---
name: github-presentation
description: Writes or fixes a GitHub repo's README in the user's showcase style. Use whenever they ask to write, redo or tidy a README, make a repo look good on their GitHub profile, add a header, banner, diagram or section to a README, say "ponle un README como los demás", "que luzca en mi perfil" or "arregla el README", or markdownlint fails on the README's HTML (MD033, MD041), even if they only ask for one section or a quick fix. Leaves an English README with a generated SVG header (big title and coloured pills), principle tables, collapsible blocks, plain-ASCII diagrams and a Maintainer table, and markdownlint set to accept them.
---

# GitHub presentation

Every repo of the user shows the same face on GitHub: an English README built from one model, `github-workflow-lab`, so the profile reads as one body of work. Follow the model even when the repo's current README, or Claude's habit, looks different: the user chose this look on purpose.

## When to use

- Writing a new README, or rebuilding one that is short, Spanish, or full of badges and emoji.
- Adding a header image, a diagram, a principle table or a section to a README.
- markdownlint fails on the README's HTML or its first line.

**Not for:** the repo's name, description or topics (`repo-curator`); PDF, DOCX or ODT documents (`styled-docs`); a page that explains a repo to a reader (`explain-repo`); commit messages and pull request bodies (the rules in `CLAUDE.md`).

## Process

### 1. Read the repo

Read what the repo really holds (folder tree, build file, existing README, `LICENSE`, workflows) and the model: the README of the user's `github-workflow-lab` repo (its local clone, or `gh api repos/<user>/github-workflow-lab/readme`) when it exists. Never invent units, commands or licences: a README that promises a file the repo lacks is worse than a short one.

### 2. Generate the header

```powershell
python "<this skill's folder>/scripts/make_header.py" docs/assets/header.svg "<Title>" "<one-line subtitle>" "<Pill1>,<Pill2>,<Pill3>,<Pill4>"
```

Title: the repo's subject in English (`Data Access`). Pills: 3 to 6 short words for what the repo covers (`Files`, `JDBC`, `Maven`). Add `--arrows` when the pills are steps of a flow. On Linux and macOS call `python3`.

If the script cannot run, leave the header out: no line in the README links `docs/assets/header.svg`, and the README opens with the bold sentence of step 3. Tell the user that the header is missing and why, and give them the exact command, with its title, subtitle and pills filled in, plus the line to paste at the top once the file exists.

### 3. Write the README in this order

1. The header, once step 2 has generated it: `<p align="center"><img src="docs/assets/header.svg" alt="<Title>: <subtitle>" width="100%"></p>`. Its alt text carries the title, so there is no `#` heading above it.
2. One bold, centred sentence saying what the repo is: `<p align="center"><b>…</b></p>`.
3. A plain-ASCII diagram of the main flow or structure, if the repo has one (see below).
4. `---` between sections, `##` headings in English.
5. Getting started: the real commands to clone and run it.
6. The content as a table whose last column states the key principle or idea of each row (units, steps, modules).
7. Long lists (file layout, every command) inside `<details><summary><b>…</b></summary>` … `</details>`, with a blank line after `<summary>` and before `</details>`.
8. Maintainer table, exactly:
   `| | Name | GitHub | Role |` with the avatar `<img src="https://github.com/<user>.png?size=120" width="60" height="60" alt="<Name>">`, the bold name, the `@user` link and `Creator`.
9. License: one line pointing to `LICENSE`, only if the file exists.

Prose: English, short sentences, active voice. No emoji anywhere (headings, tables, header, templates, config comments) and no shields.io badges: the header and the tables do that job.

**Diagrams are plain ASCII in a `text` code block:** boxes with `+--+` and `|`, arrows with `-->`, at most about 60 characters wide. Not Unicode box-drawing characters (`┌─┐ │ ▶`): they misalign in Windows terminals and fonts. Not Mermaid either: the diagram must read the same in a terminal, an editor and on GitHub.

### 4. markdownlint

If the repo runs markdownlint (a `.markdownlint*` file or a workflow step), keep the README's HTML and set `.markdownlint.jsonc`, with comments in English:

```jsonc
{
  "MD013": false,
  // Inline HTML is allowed only for the README header, folds and maintainer table.
  "MD033": { "allowed_elements": ["p", "img", "picture", "source", "details", "summary", "b", "br", "code"] },
  // The README opens with the header image; its alt text carries the title.
  "MD041": false
}
```

Run `npx markdownlint-cli2 "**/*.md"` (or the workflow's own command) before saying it passes. Show the user the README and wait for their word before any commit.

## Red flags

- A Mermaid block or Unicode box-drawing characters in a README
- A Spanish heading, an emoji or a shields.io badge in the README
- A `#` heading above the header image
- A link to a `docs/assets/header.svg` that does not exist, or a header drawn by hand instead of with the script

## Verification

- [ ] `docs/assets/header.svg` generated with `make_header.py`, and the README opens with it; or no link to it, and the user has the pending command
- [ ] README in English, without emoji or badges, in the order of step 3
- [ ] Every diagram in plain ASCII inside a `text` block
- [ ] Maintainer table present, with the avatar
- [ ] Every command, unit and file the README names exists in the repo
- [ ] markdownlint passes locally when the repo runs it

## Not done here

`repo-curator` sets the name, description and topics. Commit, push and pull request follow the user's `CLAUDE.md`.
