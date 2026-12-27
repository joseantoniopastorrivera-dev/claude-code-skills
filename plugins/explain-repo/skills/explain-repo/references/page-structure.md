# Page structure

Read this before building the page. The page guidance read in step 5 sets the page contract (title, tokens, dark mode, allowed CDNs, phone width); this file sets what goes on it.

## Layout

- One column of text (max ~760px) with a sticky table of contents on the left on desktop that becomes a grid of links above the content under ~860px.
- Header: an eyebrow line, an `h1` with a short name (`<Project> inside`, `<Project> for <client>`), a lead paragraph of two or three sentences, and a row of fact chips. Every chip is checked.
  - Engineer and colleague: eyebrow `repo · branch`; chips with language and version, main libraries, database, number of tests, approximate lines.
  - Client: eyebrow with the product name; chips with what they see (channel, kinds of input, main actions, project phase).
- One `<section id>` per section below, each with an `h2`; for engineers and colleagues, module sections use the file name as the heading.
- Callout boxes, used sparingly:
  - `.why` (accent colour): "Why this way." One decision and what it traded away.
  - `.limit` (warning colour): a product red line or a limit that changes how the reader should read the rest.
- Code: `<p class="file">path/to/file.py</p>` right above each `<pre class="code">`, comments in a muted style. Trim with `# ...`. Escape `<`, `>` and `&`.
- Tables inside a horizontally scrollable box so they never widen the page.
- Diagrams as inline `<svg>` with a `viewBox`, never as Mermaid source: nothing renders it, so the reader would see its text. Keep labels short so they fit on a phone. A diagram is not a code block: it is allowed at every level, with plain labels for a client.
- Footer: author, project, branch, month and year.

## The seven sections

1. **Context.** What it is and what problem it solves, for whom. If there are versions, a table "Problem before -> Solution now", one row per real change (found in `git log`, a changelog or decision docs).
2. **Architecture.** A top-down diagram of the parts and their dependencies (arrows point from the user to the used). A one-line note on the dependency rule, if there is one. A table: file or folder, responsibility, what it knows about.
3. **Walkthrough of a real case.** Pick the most representative input (a message, a request, a click) and follow it end to end in a sequence diagram. If the domain has states, show them as a row of state chips with arrows.
4. **Module by module.** One subsection per important module, in dependency order (inner layers first). Each one: a snippet of real code, what it does, and a `.why` box for the decision that is not obvious.
5. **Tests.** How many, with what tools, what isolates external services (fakes, temp files). A table: test file, what it covers. Then, plainly, what has no tests.
6. **Known limits.** A numbered list, each item: the limit in bold, its effect today, the fix it would need. End with any red line as a `.limit` box.
7. **What I ask of you.** Three to five concrete questions the reader can answer, each pointing at a section or a piece of code. For engineers and colleagues, close with the commands to run it.

## Worked outline (engineer level)

A Telegram bot that logs daily habits, version 2 on a feature branch:

- Header chips: Python 3.13, python-telegram-bot, google-genai, Pydantic 2, SQLite, pytest · 24 tests, ~1,250 lines.
- Context: v1 problems -> v2 solutions (saved without confirmation -> state machine with confirmation; sync AI call inside async handler -> async client; open bot -> mandatory allow list...).
- Architecture: composition root -> channel adapter -> services -> AI interface and repository; table of seven files.
- Walkthrough: one text message through allow-list guard, service, AI extractor, repository, confirmation button; then the state chips pending -> confirmed -> voided.
- Modules: config (fail fast), models (domain vs AI contract), repository (migrations with `PRAGMA user_version`, own context manager), AI behind a Protocol, services (ownership + idempotency), Telegram adapter (guard in handler group -1).
- Tests: fake extractor, temp databases, table of five test files, untested handlers named.
- Limits: sync SQLite in async handlers, non-persistent user state, pending records never expire, local time without zone, polling, no encryption at rest; red line: no dose advice (medical device regulation).
- Ask: four review questions (ownership check, hand-written migrations, which limit first, are the layers too much).

## Worked outline (client level)

The same bot, for a pilot partner:

- Header: eyebrow with the product name; chips "Telegram", "text, voice or photo", "you confirm before saving", "phase 1 of 3".
- Context: the daily problem of logging by hand; "before -> now" as things the user notices (it used to save without asking, now it asks).
- How it works: one flowchart with plain labels (you -> the bot -> the AI reads it -> you confirm -> your log), and a note on where the data goes.
- A real case: one message followed step by step, with invented values marked as examples.
- What it can do: the actions and summaries, with sample messages, no code.
- Quality: one sentence on automated checks.
- What it does not do yet: taken from the roadmap, each with why and what it would need; red line as a `.limit` box (it never advises doses).
- What I need from you: priorities among the "not yet" items, what a good pilot looks like, consent and data questions.

## Worked outline (colleague level)

- Header and context as for an engineer, plus the setup commands at the end of Context.
- Architecture as for an engineer, with the file table phrased as "to change X, go to Y".
- Module by module: short snippets, conventions (branch names, commit style, where tests go) and known traps.
- Ask: a first task, how to run the tests, who to ask.
