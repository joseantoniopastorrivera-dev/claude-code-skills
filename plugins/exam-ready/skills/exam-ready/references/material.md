# Analysing the course material

## Inventory

1. List the folder recursively. Skip build output (`target/`, `bin/`, `obj/`, `node_modules/`, `__pycache__/`), `.git/`, `.env*`, keys and anything that looks like credentials: never open them.
2. Office files and PDFs: convert to Markdown before reading (the user's `convert-documents-to-markdown` skill, `npx -y @firecrawl/anydoc <file> -o <out>.md`). Write the `.md` files to the scratchpad (or the output folder the student named), never next to the student's files. Never use a hosted OCR option without asking: it uploads the file.
3. Read only what is needed: headings and the first lines first, then the blocks the plan needs.

## Classify each file

| Kind | Signs | Weight |
| --- | --- | --- |
| Past exam | "examen", "exam", a year, "convocatoria", a score per question | Highest for topics and level. Same teacher: also the format. Another course or format: topics and style only. Its questions may or may not come again |
| Set or solved by the teacher in class | Teacher's name, "clase", dated exercise, project the student copied in class | Very high: the practical usually looks like it |
| Solved exercises | Statement plus solution | High: method and traps |
| Theory | Units, slides, course notes, book chapters | The base of the test; weigh each topic by how often it appears in the evidence above |
| Student's own work | Their practicals and projects | Shows what they already know: skip it in the plan |

Show the inventory as a short table (file or folder, kind, what it says about the exam) before the attack plan.

## What to extract

- **Lists and numbers** (closed lists, dates, authors, "the 10 heuristics", "7 stages"): the commonest test questions. Each one becomes a test-question box.
- **Definitions with an exact wording**: the test often swaps one word.
- **Contradictions**: if the notes say something wrong, keep both in a box: what the notes say (what the test will expect) and what is actually right.
- **The practical's minimum**: the smallest program that meets what was set in class. That is the version to know by heart; extras come after.

## Gaps

If there is no past exam and no statement, say so in the guide ("there is no published statement; the practical part is built around what was set in class") and ask the student what the teacher said.

If an exercise set in class has no material at all, build it from what the student says the teacher asked, and mark it in the guide as not checked against a statement.
