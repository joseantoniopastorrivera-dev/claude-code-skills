---
name: explain-repo
description: Builds a private, shareable web page (claude.ai Artifact) that walks one specific reader through a repository - an engineer, a colleague, a reviewer, a tutor, an investor or another client - with secrets, personal data and graded coursework checked before anything is published. Load it first, before exploring the repo, and use it whenever the user wants a page, web page, walkthrough or link that explains a repo, a branch or how they built something to someone else ("hazle una página a…", "explícale mi repo a…", "explain this repo for a client"), or wants to update such a page, even if they only say where to save the HTML, say not to publish it yet, or never mention publishing.
---

# Explain a repo to one reader

The deliverable is **one shareable page for one person**, published as a private Artifact. It is not a code map (that is graphify), not documentation inside the repo (that is `/document-generate`) and not a coursework defence guide (`guia-defensa-*.md`, local only).

Talk to the user in their own language and write the page in that language unless they ask for another.

## When to use

- The user wants a page, walkthrough or link that explains a repository to someone else: an engineer, a colleague, a reviewer or a client.
- A page made earlier with this skill must be updated after the repo changed.

**Not for:** explaining the repo to the user in the chat, docs inside the repo, a README, a code map or a defence guide.

## 1. Reader

Pick the level from the request: **engineer**, **colleague** or **client**. If it is not clear, ask with those three options. For a client, also ask what kind if the request does not say (end user, pilot partner, investor): it sets the tone of the last section. Before drafting, read `references/audiences.md`: it says what each of the seven sections holds for that reader.

## 2. Gates before any work

- **Graded coursework.** If the repo's README or CLAUDE.md says it holds school practices or assignments, or the repo contains assignment statements, tell the user that a shared link to a graded work can be copied, and continue only after a clear yes. A `guia-defensa-*.md` line in `.gitignore` alone is not a sign: some users add it to every repo.
- **Defence guide.** If what they really want is to prepare an oral defence of an assignment, say this skill is not that and follow their defence-guide rules instead.

## 3. Explore (read-only)

Read in this order and stop when you can tell the story: README, CLAUDE.md, `docs/` (decision logs; roadmaps, which feed the limits and "not yet" items), the file tree, `git log --oneline` (versions, the "before -> now" table), the entry point, the tests. If `graphify-out/` exists, use its map for the architecture instead of re-deriving it.

- Never open `.env` or any other `.env*` file except `.env.example`, not even with the values masked (`sed`, `grep`, `cut`): take the variable names from the code that reads them (`os.getenv`, the config module) or from `.env.example`. The same goes for `*.db`, `*.sqlite*`, dumps, exports with real records, keys and certificates. Describe them by their role ("the bot token in `.env`"), never by their content.
- Note the names of real people you meet in the docs (testers, patients, clients): none of them goes on the page, and step 6 passes them to the scan. Keep the list out of any file.
- Leave the repo as you found it: no checkout, no edits. If the requested branch is not checked out, read it with `git show <branch>:<path>`; if it is already merged, say so and name the branch you actually read in the footer.

## 4. Draft

Follow `references/page-structure.md` (the seven sections, the HTML conventions and an outline per reader).

- Engineer and colleague: quote **real code** copied from the files, trimmed with `# ...`, never rewritten from memory. Client: no code at all.
- **Check every number** you print. Count tests without writing into the repo, with the project's own interpreter (for Python: `<venv python> -B -m pytest --collect-only -q -p no:cacheprovider`). If you cannot check a number, leave it out.
- Limits are told frankly. If the repo has no tests, say so.
- Footer: the author's name from `author.name` in this plugin's `.claude-plugin/plugin.json`, then the repo, the branch you read and the month.

## 5. Build the page

Before writing the HTML, read the page guidance that the session's Artifact tool offers (for example its `guide`, with intent `other`), if there is one. Write the file to the scratchpad directory, not inside the repo being explained.

## 6. Safety check (mandatory, before publishing)

1. Run `python -I <plugin>/scripts/scan_page.py <page.html> --names "<Full Name>"`, with one `--names` per real person noted in step 3 and none if you met nobody (`python3` on Linux and macOS; the plugin folder is two levels above this skill's folder: `skills/explain-repo/` -> plugin root). Exit 2 means something blocking: remove it from the page, do not mask it. Exit 1 means items to review by hand. Exit 3 means the scan did not run: fix the command or the file and repeat it.
2. Do the manual review in `references/safety-check.md` (people's names, health data, real records, internal hosts).
3. Re-run the script until it exits 0, or until every remaining item is reviewed and explained to the user.

Nothing is published while a blocking finding remains.

## 7. Publish and deliver

Publish with the Artifact tool (private by default). Give the user:

- the link;
- one line per reviewed item that stayed on the page, if any;
- this reminder: the page is **private**; to show it to the reader they must share it from the page's **Share** menu.

To update it later, republish the same file so the link stays the same.

## Verification

- [ ] The reader (and, for a client, the kind of client) was set before drafting
- [ ] The coursework gate was checked before any work, with a clear yes when it applies
- [ ] No `.env*` other than `.env.example`, no database or dump was opened; the repo was left as found
- [ ] Every number on the page was checked, or left out; code excerpts are copied from the files (none for a client)
- [ ] No real person's name, health data, record or secret is on the page
- [ ] `scan_page.py` exits 0, or every remaining item was reviewed and reported
- [ ] The user got the link, the reviewed items and the private-sharing reminder
