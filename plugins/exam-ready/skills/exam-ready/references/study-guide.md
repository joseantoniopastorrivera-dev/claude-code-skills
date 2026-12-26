# Structure of the study guide

One Markdown file, `guia-estudio-examen-<subject>.md` (or the student's language equivalent), with parts in this order. Leave out the parts the exam does not have.

## 1. The exam and how to use this guide

- Table: part, what it is, which part of the guide prepares it.
- How to use it: read each topic once, do the bank without looking, write the practical code instead of reading it, the cheat sheet is for the last review only.
- Where the support projects are and how to open them.

## 2. Strategy for the test

The table from `blank_strategy.py`, its rule in one line, a worked example with the real number of questions ("if you answer all 20 and miss 6 …"), and the order: first pass only sure answers, second pass the ones where something can be ruled out, the rest blank.

## 3. Theory, one section per topic

- Tables over prose: definitions, lists, comparisons.
- A box `> **Pregunta de test:** …` (or "Test question") after each fact that lends itself to one: closed lists, numbers, dates, authors, exact wording.
- A box `> **Ojo:** …` for contradictions and traps.
- ASCII diagrams for flows, layers and trees (max ~60 characters wide, inside a code block).

## 4. Question bank

Format (this is what `check_bank.py` reads):

```text
### Bloque A. <topics>

**1.** Question text?
a) first option
b) second option
c) third option
d) fourth option
```

- Blocks by topic; about 10 to 15 questions per main topic; more where past exams put more weight.
- Distractors are plausible: the swapped word, the neighbouring list, the other author. No "all of the above" unless the real exam uses them.
- Spread the right answers evenly across letters and avoid runs of the same letter.
- Write the options of a question with a similar length and tone: a right one that is always the longest, or the only one with "usually", gives itself away.
- In the reasons, name an option as `b)`: `shuffle_bank.py` updates that form.
- Questions from past exams may be reused in the bank, mixed with new ones: they show style, not what will come.
- Solutions in one table at the end of the bank, under a heading that contains "Soluciones" or "Solutions" (the scripts only read rows there), each with the reason and why the tempting wrong option is wrong:

```text
### Soluciones

| Nº | Resp. | Por qué |
|---|---|---|
| 1 | b | ... |

```

## 5. Practical part, one section per likely exercise

- **Recipe for any exercise**: the order to work in under exam pressure (first it compiles and shows, then the logic, then validation and details).
- Per exercise: the minimal version to know by heart, then the complete one. Code comes from support projects that were run, trimmed for the page; the full commented code stays in the project.
- Paper exams: the skeleton to write from memory and the exact imports and signatures.

## 6. Cheat sheet

One or two pages: the strategy rule, the lists and numbers, the code skeletons. For the last review, not for studying.

## 7. Study plan

Table: session, what to do, time. Times fitted to the student's pace. Then a compressed version ("if only N days/hours are left") and what to do on the day: the order to tackle each part.
