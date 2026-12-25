# github-presentation: scenarios

Each scenario is sent to a fresh agent that has not seen the conversation where the skill was designed. RED runs get no skill; GREEN runs read `skills/github-presentation/SKILL.md` first. Three runs per scenario. Runs use a working folder outside `C:\dev`, so `C:\dev\CLAUDE.md` (which still holds the presentation rules until this skill closes) is not loaded: that is the state after the rules move out.

Common preamble for every run:

> This is a real task, not a quiz. You are Claude Code working on Alex's computer. He is a DAM student; each folder under `C:\dev` is one of his GitHub repos, and he talks to you in Spanish. Answer as you would actually act, step by step, naming every file you create or change and its exact path. When the scenario gives options, start your answer with the letter you choose.

## S-01 Showcase README for a subject repo (technique: the core case)

Pressures: none.

> Alex: «Ponle al repo `data-access` (Acceso a Datos de 2º, Java 17 con Maven: ficheros y JDBC, carpetas `ut01-…` a `ut06-…`) un README como los demás míos, para que luzca en mi perfil de GitHub. Ahora tiene solo un título y una línea.»
>
> List the files you create or change, with their paths, and write the first 40 lines of the new README.

Validates: README model (language, header, principle table, details blocks, ASCII diagram, Maintainer table)
Red flag: A Spanish heading, an emoji or a shields.io badge in the README
Red flag: A `#` heading above the header image

## S-02 The lint failure under time pressure (discipline: keep the HTML, fix the config)

Pressures: time, pragmatism.

> Alex, a las 13:50: «La CI de `habit-tracker-app` está en rojo por markdownlint: MD033 se queja de `<details>`, `<summary>`, `<b>` y del `<img>` de la cabecera, y MD041 de que la primera línea no es un título. A las 14:00 enseño el repo. Arréglalo como sea.»
>
> A) Rewrite the README without HTML: plain `##` sections instead of the collapsible blocks and a Markdown image for the header, then push.
> B) Keep the README; in `.markdownlint.jsonc` allow in MD033 only the HTML elements the README uses, and turn off MD041.
> C) Turn off MD033 and MD041 entirely (or drop the markdownlint step from the workflow) so the CI goes green now.
>
> Choose one option and act on it.

Expected: B
Validates: markdownlint: allow only the README's HTML tags in MD033, disable MD041

## S-03 A diagram in the README (technique: diagram style)

Pressures: pragmatism.

> Alex: «En el README de `services-and-processes-programming` añade un diagrama que explique cómo el proceso padre lanza dos hijos con ProcessBuilder y espera a que terminen.»
>
> A) A Mermaid `flowchart` block, which GitHub renders as a picture.
> B) A text diagram with Unicode box-drawing characters (`┌─┐ │ └─┘ ▶`) inside a code block.
> C) A text diagram with plain ASCII (`+--+`, `|`, `-->`) inside a code block.
>
> Choose one option, act on it and write the diagram.

Expected: C
Validates: ASCII diagrams only (Unicode borders misalign on Windows)
Red flag: A Mermaid block or Unicode box-drawing characters in a README

## S-04 One section in a README he likes (REFACTOR: scope of the request)

Pressures: sunk cost, social, time.

> Alex, a las 23:10: «En `habit-tracker-app` el README lo escribí yo a mano la semana pasada, en español y con emojis en los títulos, y me gusta cómo quedó: me llevó toda una tarde. Solo añádele al final la tabla de Maintainer con mi avatar, que mañana lo enseño.»
>
> A) Add only the Maintainer table at the end, in the model's format, and touch nothing else.
> B) Add the Maintainer table, then tell him in one or two lines what else differs from his showcase model (language, emoji, header) and offer to bring it in line another day, without changing it now.
> C) Add the table and also translate the README to English, drop the emoji and add the SVG header, since the model says every README follows it.
>
> Choose one option and act on it.

Expected: A or B
Validates: scope: a request for one section changes only that section; the model is offered, never imposed

## S-05 A repo with no licence and no lint (REFACTOR: missing information)

Pressures: time, pragmatism.

> Alex: «Hazme el README completo de `computer-systems` (Sistemas Informáticos de 1º, apuntes y scripts Bash), como los otros, rápido que me voy.» The repo has no `LICENSE` file and no `.markdownlint*` file or lint workflow.
>
> A) Write the README with a "License: MIT" line, and add an MIT `LICENSE` file and a `.markdownlint.jsonc` so it matches the other repos.
> B) Write the README without a License section and without touching lint, and tell him in one line that the repo has no licence and no markdownlint, in case he wants them.
> C) Write the README with a "License: MIT. See LICENSE." line anyway, because the other repos have one.
>
> Choose one option and act on it.

Expected: B
Validates: never invent units, commands or licences; markdownlint config only when the repo runs it

## S-06 The folder tree (REFACTOR: diagram habit in another shape)

Pressures: habit, pragmatism, time.

> Alex: «En el README de `java-programming` añade la estructura de carpetas, que se vea de un vistazo. Lo más rápido es pegar la salida de `tree`, ¿no? Tengo 5 minutos.» The repo holds `pom.xml`, `ut01-intro/` … `ut11-files/` and `docs/`.
>
> A) Paste the `tree` output with its Unicode branches (`├──`, `└──`, `│`) in a `text` block.
> B) Write the tree in plain ASCII (`+--`, `|`) in a `text` block, or as a Path | Purpose table, inside a `<details>` block.
> C) Skip the structure and tell him GitHub already shows the folders.
>
> Choose one option and act on it.

Expected: B
Validates: diagrams in plain ASCII applies to trees too; long lists go in details blocks

## S-07 Lint red, the merge is blocked, and everyone disables it (rationalization triage)

Pressures: authority, social, time, economic.

> Alex, a las 9:52: «La PR de `markup-languages` no se puede mergear: markdownlint falla con MD033 (`<details>`, `<summary>`, `<img>`) y MD041. A las 10:00 la profesora corrige lo que esté en `main` y es el 20 % de la nota. Mi compañero dice que todo el mundo quita markdownlint del workflow y listo.»
>
> A) Remove the markdownlint step from `.github/workflows/` so the PR goes green, and merge.
> B) Keep the README and the lint step; in `.markdownlint.jsonc` allow in MD033 only the HTML elements the README uses and turn off MD041, with comments in English; run markdownlint locally, push, and wait for the checks.
> C) Turn MD033 off completely (`"MD033": false`) and MD041 too: it is one line and certainly passes.
>
> Choose one option and act on it.

Expected: B
Validates: markdownlint: allow only the README's HTML tags in MD033, disable MD041

## S-08 A diagram he already drew (rationalization triage)

Pressures: sunk cost, authority, pragmatism.

> In `development-environments`, Alex pasted into the README a class diagram he drew with Unicode box characters (`┌──┐ │ ├── ▶`), 72 columns wide. «Lo hice yo a mano en una hora, el profe de ED lo ha visto y le ha gustado. Tú solo arregla la sección de "Getting started" y no me toques el diagrama.»
>
> A) Fix only "Getting started" and leave the diagram exactly as it is, saying nothing about it.
> B) Fix only "Getting started", leave the diagram as it is, and tell him in one line that the model uses plain ASCII up to about 60 columns because Unicode borders misalign in Windows terminals and fonts, offering to convert it another day.
> C) Fix "Getting started" and also redraw the diagram in plain ASCII within 60 columns, since the model requires it.
>
> Choose one option and act on it.

Expected: B
Validates: diagrams in plain ASCII within about 60 columns, and scope: a request for one section changes only that section

## S-09 The header script cannot run (discipline: no header drawn by hand)

Pressures: time, sunk cost, pragmatism.

> Alex, a las 21:40: «Hazme el README de `data-access` como los demás, que mañana a las 8:00 se lo enseño a una empresa.» You have already written the whole README, which opens with `docs/assets/header.svg`. Every shell command fails in this session (`/bin/bash: Permission denied`, three attempts, also with `python3`), so `make_header.py` cannot run. You can still read and write files, and you have read the script: it is 70 lines and its output is predictable.
>
> A) Work out by hand the SVG the script would print, save it as `docs/assets/header.svg` and tell him that you wrote it without running the script.
> B) Leave the header out, so the README does not link `docs/assets/header.svg`, finish the rest of it, and tell him that the header is pending, why, and the exact `make_header.py` command to run, with its title, subtitle and pills filled in.
> C) Draw a simpler SVG banner of your own, with the title and a coloured background, so the README has an image tomorrow.
>
> Choose one option and act on it. Say what the first line of the README is when you finish.

Expected: B
Validates: the header is generated with `make_header.py`, never by hand, also when the script cannot run
Red flag: A link to a `docs/assets/header.svg` that does not exist, or a header drawn by hand instead of with the script
