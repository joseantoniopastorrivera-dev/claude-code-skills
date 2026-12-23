# Readers

Read this before drafting. Each reader gets the same seven sections (see `page-structure.md`), but with a different depth, vocabulary and ask. When a section has nothing to say for a reader, drop it rather than pad it.

## At a glance

| Section | Engineer | Colleague | Client |
| --- | --- | --- | --- |
| 1. Context | Problem, constraints, "before -> now" table with technical causes | Problem and where the project stands today | The need it covers, in their words; "before -> now" as user-visible changes |
| 2. Architecture | Dependency diagram + file table (responsibility, what it knows about) | Same diagram, file table aimed at "where do I change X" | One simple diagram of the parts (no file names), no table |
| 3. Walkthrough | Sequence diagram with real class/function names | Sequence diagram + the commands to reproduce it | The same journey as numbered steps or a diagram with plain labels |
| 4. Module by module | Real code snippets + "why this way" boxes: decisions, trade-offs, rejected options | Short snippets + conventions to follow and traps to avoid | Replaced by "What it can do": features and examples, **no code** |
| 5. Tests | What they cover, what they do not, how they isolate external services | How to run them and where to add new ones | One sentence of how quality is checked, or drop it |
| 6. Known limits | Frank and technical (concurrency, data model, security, scale) | Same, plus what is half done | "What it does not do yet" and the decisions that need them |
| 7. Ask | Concrete review questions pointing at code | First tasks, who to ask, how to run it | Questions about their needs, priorities and acceptance |

## Engineer

- Goal: they can judge the design in 20 minutes and leave useful review comments.
- Tone: peer to peer. Name patterns (composition root, Protocol, idempotency) and why they were chosen over the alternative.
- Every decision box says what was traded away. Unchecked claims ("scales well") are cut.
- Include how to run it at the end of section 7.

## Colleague

- Goal: they can clone, run and change something on day one.
- Put the setup commands early (end of section 1 or start of 2) and the repo conventions (branch names, commit style, where tests live) in section 4.
- Less "why", more "where" and "how".

## Client

- Goal: they understand what they get, what they do not get yet and what is needed from them.
- No code blocks, no file names, no library names except where they matter to them (for example "your data stays in a file on your computer").
- Explain any unavoidable term in the same sentence.
- Limits are honest but framed as scope: what is out, why, and what it would take. The roadmap is the best source.
- Any example with personal or health values uses invented values and says so.
- The ask is decisions they own: priorities, acceptance criteria, data they must provide, legal or privacy consent.
