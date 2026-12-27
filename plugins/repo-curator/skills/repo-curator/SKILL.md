---
name: repo-curator
description: Sets GitHub repo names, descriptions and topics (the About). Use whenever the user wants to tidy, rename or create repos, or to review or standardise their names, descriptions or topics, when a repo's About is empty, ugly or half in Spanish ("revisa los About de mis repos", "ponle descripción y topics", "rename my repos in English"), or for the name, description and topics of a new repo, even if they only say they want their GitHub profile to look professional for a recruiter or an interview. Leaves English kebab-case names and an English-only description and topics drawn from what each repo really contains, with course tags for school subjects, and changes nothing on GitHub without their yes.
---

# Repo curator

Keeps every repo's **name** and **About** (description + topics) consistent. Two modes:

- **Audit:** review all repos, propose changes, apply them after approval.
- **New repo:** choose the name and write the About for one repo the user is creating or just created.

Talk to the user in their language. Names (except those rule 0 exempts), descriptions and topics are always in English, whatever language the user, the README or the conversation uses.

## When to use

- The user asks to review, tidy or standardise the names, descriptions or topics of their GitHub repos.
- A repo's About is empty, out of date or half in another language.
- The user creates a new repo, or is about to, and needs its name, description and topics.

**Not for:** the README or its header (use `github-presentation`), explaining a repo to someone (use `explain-repo`), or visibility, branches and other repo settings.

## Rules

Read the user's rules first: if the workspace's root `CLAUDE.md` has a section about the GitHub About, it wins over this list. When the user asks for something these rules forbid, such as a bare `dam` on every repo, tell them in one line what the rules would do and ask which they want before applying it, even if they say not to ask. The defaults are:

0. **Name:** English and kebab case (lowercase words joined with hyphens), describing the content: `java-programming`, not `programacion-java` or `JavaProgramming`. Exceptions: the profile repo (it must be named exactly like the user) and brand names the user keeps on purpose.
1. **Description:** English only, one sentence, at most 350 characters (GitHub's limit). No Spanish half, even for a repo whose content is in Spanish: English is the international standard of a professional profile.
2. **School subjects:** the description ends with the year and the course, such as `for 1st year of DAM` or `for 2nd year of DAM`. Take the year from the repo table in the root `CLAUDE.md`, or from the repo's README. If neither says it, ask.
3. **Topics:** 4 to 8, lowercase, words joined with hyphens. Draw them from what the repo really contains: the language (`java` in a Java course), the framework (`odoo`, `unity`), the subject (`multithreading`, `sql`). Read the README, the file tree and the file extensions; do not guess from the name alone.
4. **School subjects also get** the study-level and year tags of their course: for DAM, `fp` and `dam1` or `dam2`, never a bare `dam`.
5. **Personal repos** (projects, skills, labs, the profile repo) get no `fp` or year tag.
6. **Leave alone:** forks of someone else's repo (check `isFork` and the root `CLAUDE.md`), archived repos (GitHub refuses edits), and any repo the user lists as not theirs. The one exception: the user names one of their forks and asks for a specific change to it; then it is their call (see Safety).

## Audit mode

1. **List:** `gh repo list <owner> --limit 200 --json name,description,repositoryTopics,visibility,isArchived,isFork`. A repo without topics comes back with `repositoryTopics: null`: read it as an empty list, here and in step 7.
2. **Classify** each repo: subject (with its year), personal, or left alone (rule 6).
3. **Read** the README and file tree of each repo that needs work, in the local copy under the workspace if there is one. Otherwise:
   - README, as text: `gh api -H "Accept: application/vnd.github.raw" repos/<owner>/<repo>/readme`
   - file tree: `gh api "repos/<owner>/<repo>/git/trees/HEAD?recursive=1" --jq ".tree[].path"`
4. **Propose** one table: repo, new name (only if rule 0 fails), current description, new description, new topics. Mark what changes. Point out anything odd you notice (a repo renamed on GitHub but not in `CLAUDE.md`, a description that no longer matches the content). Descriptions written under an older rule, such as the old `<English> | <Spanish>` ones, go in the same table with their current-rule version.
5. **Wait** for the user's approval or corrections. Changing a repo's About is visible on their public profile. Ask for **renames separately**, explaining the impact first:
   - GitHub redirects the old name (web links and `git` remotes keep working) only while no new repo takes the old name;
   - the local copy's `origin` should be updated anyway;
   - links in other repos' READMEs and the root `CLAUDE.md` table need updating;
   - renaming the **local folder** breaks anything tied to the path (running sessions, scheduled tasks, per-project memory, editor workspaces): propose it as a separate step for when nothing is running.
6. **Apply** each approved row:
   - name, only with the separate yes of step 5: `gh repo rename <new-name> -R <owner>/<old-name> --yes`, then in the local copy `git remote set-url origin https://github.com/<owner>/<new-name>.git` and `git fetch` to check it;
   - description: `gh repo edit <owner>/<repo> --description "<text>"`
   - topics, replacing the whole list: `gh api -X PUT repos/<owner>/<repo>/topics -f "names[]=<t1>" -f "names[]=<t2>" ...`
7. **Verify:** list the repos again and compare name, description and sorted topics with what you applied. Report `matching / different` and list any difference. After renames, search the workspace for links to the old names (`github.com/<owner>/<old-name>`) and offer to update them.

## New repo mode

1. Read what the repo is going to hold (the user's words, the README if there is one).
2. Decide subject or personal and the year (rule 2).
3. If the repo does not exist yet, propose its **name** (rule 0) first; local folder and repo get the same kebab-case name.
4. Propose the description and topics in one short block, wait for a yes, apply and verify as in audit steps 6 and 7.
5. If the root `CLAUDE.md` has a repo table, offer to add the new repo to it.

## Safety

- Never change visibility, default branch or any other setting: only name, description and topics. Renames always need their own explicit yes, given after you explain the impact. A yes to the whole table ("apply it all") does not cover them: apply the other rows, explain the impact and ask.
- Never rename the profile repo. Never rename a fork of someone else's repo on your own, in an audit or for an "all repos" request. When the user names a fork and asks for its rename, it is their call: treat it as any rename, explaining the impact first (step 5, plus the upstream link that stays) and waiting for a yes given after that explanation.
- Never touch a repo in rule 6, even if the user's request says "all repos": say which ones you skipped and why.
- Do not put personal data (email, phone, real names of third parties) in descriptions or topics.

## Verification

Before telling the user the work is done:

- [ ] Every name follows rule 0, or its exception is stated
- [ ] Every description is English only, at most 350 characters, and ends with the year for a school subject
- [ ] Every repo has 4 to 8 topics drawn from its content, with `fp` and `dam1`/`dam2` only on school subjects
- [ ] Forks, archived repos and repos that are not the user's were left alone, and named
- [ ] Nothing was applied without the user's yes, and every rename had its own yes
- [ ] The repos were listed again after applying, with the result reported as matching / different
