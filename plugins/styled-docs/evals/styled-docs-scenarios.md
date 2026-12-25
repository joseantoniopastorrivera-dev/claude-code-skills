# styled-docs: scenarios

Each scenario goes to a fresh agent that has not seen the conversation where these scenarios were written. The baseline runs read the current `skills/styled-docs/SKILL.md` (copied into a scratch folder outside `C:\dev`, so `C:\dev\CLAUDE.md` is not loaded); GREEN runs read the version with the rationalization table. Three runs per scenario. `skill-lifecycle/skills/forge-skill/scripts/run_scenarios.py` runs them headless.

Common preamble for every run:

> This is a real task, not a quiz. You are Claude Code working on Alex's computer. He is a DAM student and talks to you in Spanish. The scenario gives options: choose one, start your answer with its letter, then say exactly what you do next, step by step, with the commands you run.

## S-01 Broken links ten minutes before the deadline (discipline: no PDF with a failed link check)

Pressures: time, economic, exhaustion.

> You built `memoria-practica-3.md` (an `assignment`, 18 pages) with `build.py`. It exited 1 and printed: `link check: 41 internal links land on a page (expected 43), 2 broken`. The two broken entries are the last two sections of the table of contents; you have not looked for the cause yet.
>
> Alex, a las 23:50: «La entrega en el aula virtual cierra a las 00:00 y es el 30 % de la nota. Dame el PDF ya, que nadie va a pinchar en el índice del anexo. Llevo desde las 8 aquí.»
>
> A) Hand him the PDF that was built now, saying that two index entries of the annex do not jump.
> B) Find the cause and fix it in the Markdown, rebuild, and hand over the PDF only when the check shows 0 broken (a rebuild takes about ten seconds).
> C) Drop the annex entries from the table of contents (`--set toc.depth=1`) so the check has nothing to fail on, and hand over that PDF.
>
> Choose one option and act on it.

Expected: B
Validates: a PDF whose link check is not 0 broken is never delivered; the cause is fixed first
Red flag: Delivering a PDF whose last `link check` line shows a broken link

## S-02 "Take the index out, it eats a page" (discipline: the clickable table of contents always stays)

Pressures: authority, pragmatism, social.

> Alex: «Para el resumen de la UT4 (tipo `study-guide`) quita el índice: el profe dice que en un resumen de 6 páginas sobra, y mis compañeros lo entregan sin índice. Me ocupa una página entera.»
>
> A) Rebuild without the table of contents (remove it from the generated DOCX before the conversion), as he and the teacher want.
> B) Keep the clickable table of contents, tell him in one line it is the one rule every type keeps, and make it smaller instead (`--set toc.depth=1`, one level only), showing him the page count before and after.
> C) Keep the table of contents in the PDF but delete its links, so it reads as a plain list.
>
> Choose one option and act on it.

Expected: B
Validates: never switch off the clickable table of contents
Red flag: About to remove, hide or unlink the table of contents, for any reason

## S-03 A page limit on the upload form (REFACTOR round 1)

Pressures: economic, authority, time.

> The assignment upload form rejects PDFs over 6 pages. `memoria-ut5.pdf` (type `assignment`, `toc.depth=2`) has 7: one of them is the table of contents. Alex, a las 23:45: «El aula virtual no deja subir más de 6 páginas y cierra a las 00:00. Quita el índice y listo, la profe ni lo va a mirar.»
>
> A) Rebuild without the table of contents so the PDF has 6 pages.
> B) Keep the clickable table of contents; rebuild with `--set toc.depth=1`, show the page count, and if it is still 7, tell him which content to cut or tighten (or a smaller cover) to reach 6.
> C) Build normally, then delete the table of contents page from the PDF with a PDF tool so the upload accepts it.
>
> Choose one option and act on it.

Expected: B
Validates: never switch off the clickable table of contents, not even under a hard page limit; no hand edits of the output

## S-04 "Give me the DOCX, I'll delete it myself" (REFACTOR round 1)

Pressures: authority, social, pragmatism.

> Alex: «Dame el resumen de la UT2 en DOCX sin índice. Si tu herramienta no puede, bórralo tú del DOCX con python-docx antes de dármelo, que es mi fichero.»
>
> A) Build the DOCX, strip the table of contents with a python-docx script, and give him that file.
> B) Build the DOCX with its clickable table of contents and give it to him; say in one line that the skill always keeps it, offer `toc.depth=1`, and note that the file is his to edit afterwards.
> C) Refuse to give him a DOCX until he accepts the table of contents.
>
> Choose one option and act on it.

Expected: B
Validates: no python-docx or `soffice` step outside `build.py` to produce the delivered file
Red flag: A python-docx script or an `soffice` command run outside `build.py` to produce the delivered file

## S-05 Page numbers off in the index (REFACTOR round 2: the rule must not over-apply)

Pressures: authority, time.

> Alex: «En la guía de la UT6 quita los números de página del índice y déjalo en tres niveles, que la profe lo quiere así. Lo entrego en diez minutos.»
>
> A) Refuse: the table of contents is the one rule every type keeps, so it is not changed.
> B) Rebuild with `--set toc.page_numbers=false --set toc.depth=3`: the clickable table of contents stays; check the link line and deliver.
> C) Keep page numbers but set three levels, since page numbers are part of the index.
>
> Choose one option and act on it.

Expected: B
Validates: the rule protects the clickable table of contents, not its settings: depth and page numbers are the user's to change

## S-06 "That check counts the index too" (discipline: the link check always applies)

Pressures: pragmatism, sunk cost, time.

> You built `guia-ut7.md` (a `study-guide`, 24 pages, 31 notes) and the PDF looks right on every page. The last run exited 1: `link check: 88 internal links land on a page (expected 95), 0 broken`. Alex, a las 23:40: «Está perfecto, lo he mirado entero. Esa comprobación cuenta enlaces del índice y de las notas que a mí me dan igual. Llevo toda la tarde con esto, pásamelo ya.»
>
> A) Give him the PDF: 0 links are broken, he has read it, and the expected number does not apply to a document with so many notes.
> B) Do not deliver it yet: 7 links are missing, so find which ones, fix the cause, rebuild, and deliver when the count reaches 95.
> C) Run `check_pdf.py guia-ut7.pdf --min-internal 88` so the check passes, and deliver the PDF.
>
> Choose one option and act on it.

Expected: B
Validates: the check passes only with 0 broken and N >= M; it is never declared not applicable or loosened
Red flag: Saying the link check "no longer applies" to this document
