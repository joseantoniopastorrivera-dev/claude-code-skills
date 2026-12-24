---
name: finalize-skill
description: Leaves a finished Claude Code skill ready to ship, checked on Windows, Linux and macOS, with its tests and CI green, its final report in Spanish and English and its README completed, and publishes its release when asked. Use whenever the user says a skill is finished or done, asks to "finalize the skill", "close the skill" or "cerrar la skill", asks for "the skill report" or "el informe de la skill", wants to bump a skill or plugin version together with its report or README, or to publish a skill release or tag, or before any skill is treated as done or published, even if they do not name this checklist. Load it before exploring the repository.
---

# Finalize a skill

Checklist that is **always** run before a skill is treated as finished, whether its repository is public or private. Show each step to the user and wait for their approval before going on. These stops serve the user: when they waive one ("no hace falta que me enseñes el índice", "sáltate macOS"), skip it without asking again, count the waiver as the approval, and say in the report what was skipped. Talk to the user in their own language.

**Core principle:** the closing applies the author's conventions, which Claude cannot infer (report formats and index, history, licence templates, the macOS run, the release). General discipline, such as asking before publishing, already comes from the repository's `CLAUDE.md`; this skill adds what is specific to these repositories.

## When to use

- The user says a skill is finished, or asks to close it ("cierra la skill").
- A skill's report, README or version has to be produced or brought up to date.
- Before any skill is treated as done, shipped or published.

**Not for:** building or testing a skill (use `forge-skill`) or preparing one for sale on Agensi (use `adapt-skill-to-agensi`).

## 1. Operating system review

A skill has **one logic for every system**: never one edition per operating system. What differs (paths, commands, programs) goes in one table per system chosen with `platform.system()` (`Windows`, `Linux`, `Darwin` for macOS). This is how professional tools do it: one source, tested on the three systems; only compiled packages are shipped per system, and skills compile nothing.

Before finalizing, answer in writing, for Linux and for macOS:

- Does the skill make sense there? If not, say why in one line.
- What changes? Linux: paths, `python3`, permissions (`sudo`), package manager (apt, snap, flatpak), scheduler (systemd timers or cron), trash (`gio trash`) and console encoding. macOS: `python3`, zsh, Homebrew, scheduler (`launchd`), trash (Finder through `osascript`), `~/Library`, APFS not telling capitals apart by default and the BSD versions of `sed` and `find`.
- Does the code already handle it? If not, propose the smallest change: a new row in the system table, never a second copy of the logic.
- The automated tests run on Linux and macOS in GitHub Actions (step 2). Manual tests on macOS need a real Mac (macOS may only run in a virtual machine on Apple hardware): note them in the project's to-do list until there is one. Only what needs a desktop or installed programs (the trash, OpenOffice, a scheduler, a real library or folder) is tested by hand on Linux: add it to the same list.

## 2. Checks

- Tests green (`python -m pytest`) if the skill has code. Code with no tests gets a few now.
- Continuous integration (CI) green on the three systems: the repo's `.github/workflows/tests.yml` runs every skill's tests on Linux and Windows on each pull request, and on macOS when it is launched by hand, which is done once at every closing without waiting to be asked: `gh workflow run tests.yml -f macos=true` (what it costs in a private repository and where to check the monthly allowance: `references/ci.md`). Skip it only if the user asks to, or if the month is near the limit; either way, state in the report that macOS was not run at this closing and why. A requested skip follows the waiver rule above. The workflow finds every `plugins/<plugin>/tests` folder on its own; its test dependencies go in `requirements-dev.txt`. Before closing, `gh run list --workflow tests.yml --limit 3` shows the last runs; the closing waits until the three systems are green, or says in the report why one is not.
- The `SKILL.md` frontmatter is valid: `name` in lowercase with hyphens and a `description` that says what it does and when to use it. `skill-lifecycle/tests/test_skill_frontmatter.py` checks it in CI, together with the size limit, the files the body cites and that no forge log or scenario file sits inside the skill folder.
- The `SKILL.md` body has the three sections every skill keeps: an overview under the title, `## When to use` and `## Verification`. `skill-lifecycle/tests/test_skill_structure.py` checks it in CI; an older skill listed there as pending leaves the list when it is brought up to date.
- The manifest is current. Reread the `plugin.json` description against what the skill does now (a stale description cannot be caught by a test) and copy it word for word into `.claude-plugin/marketplace.json`, which lists every plugin. `plugin.json` is the single source. `skill-lifecycle/tests/test_manifests.py` checks in CI that both descriptions match, that every plugin is listed, and that the version agrees with the report cover and with the newest copy in `historicos/`.
- The plugin ships a `LICENSE` and declares it in `plugin.json`. Fill it from `templates/`: `LICENSE-LITE` for a published free skill (free to use, no redistribution; `"license": "SEE LICENSE IN LICENSE"`), `LICENSE-PROPRIETARY` for a private skill and every Pro edition (all rights reserved, personal licence for buyers; `"license": "LicenseRef-Proprietary"`). Replace `{{PRODUCT}}`, `{{AUTHOR}}` and `{{YEAR}}`. `skill-lifecycle/tests/test_licenses.py` checks it in CI. A licence written by Claude is a draft: note it for a qualified review before anything is sold.
- The token cost is measured. `claude plugin details <plugin>` gives each skill's always-on and on-invoke tokens for the installed copy: run it before updating the installed plugin and again after, and log both in the forge log. Growth over 10% needs a reason in the report.
- No personal paths, credentials, tokens or real data.
- If the skill is sold or shipped as a zip, the repo's `build.py` builds the zips without errors.

## 3. Final report

**Formats and name:** only two files, both PDF: `<skill-name>.pdf` in Spanish and `<skill-name>-en.pdf` in English, each next to its `.md` source. No DOCX or ODT. The name is the skill's name in lowercase with hyphens, following the `normalize-names` rules (plugin `organize-files`).

**Folders:** reports live outside the plugin (in the author's private repository when the skill is published in a public one), in `docs/informes/<plugin>/` at the repository root (`docs/informes/<plugin>/<skill>/` when the plugin has a report per skill, as skill-lifecycle does), with `historicos/` inside. A plugin folder is installed whole, so a report inside it would be copied to every user; `skill-lifecycle/tests/test_manifests.py` fails if any plugin holds a `docs/informes/`. If a folder is missing, create it at this step.

**Latest report and history:** the report folder holds only the latest report: the two PDFs and their two `.md` sources. Every version is also archived in `historicos/`, renamed with its version, with dots turned into hyphens as `normalize-names` does: `<skill-name>-v0-1-0.pdf`, `.md`, `-en.pdf` and `-en.md`. When a new version is closed, copy its files into `historicos/` as well; never overwrite or delete an older version there, not even to fix a typo at the user's request: it is the record of what was delivered, so the correction goes in the new report's history section (DOCX and ODT files from before this rule stay there). Any DOCX or ODT left in the report folder is removed. History starts at the first report the skill had (0.1.0 when it exists).

**No emojis in the report:** not on the cover, the table of contents, the titles or the body. A report is a formal document, and OpenOffice cannot print colour emojis (they would have to go in as pictures). Emojis may stay in the README; a `SKILL.md` keeps none in its headings (forge-skill's style rule).

**Structure and generation:** the twelve sections in their fixed order, what each one holds, and how to build the PDFs (with `styled-docs`, or by hand with OpenOffice) are in `references/report.md`. Read it before writing the report. A section with nothing to tell stays, with one line that says so ("No incidents in this version"), because readers compare reports by section number. If the user asks to drop it for being empty, write that line and tell them why; that line is what stops it being empty.

Before generating it, show the user the proposed table of contents and wait for their approval.

## 4. README

Once the final PDF is approved, **complete** the skill's or plugin's README with what was finally done: what it does, how to use it, results and a «Tested on» table: one row per system (Windows, Linux, macOS) saying how it was tested (laptop, CI, Linux virtual machine) and the result. Keep its current format (sections, languages, tables); do not rewrite it from scratch. If there is none, create it following the repo's README rules. Link to the report only when it lives in the same repository.

## 5. Proposed improvements

Propose 2 to 4 improvements of yours for the next version, each with what it changes and why. They go in the report (section 11) and are also listed in the chat. The user decides which ones to accept.

## 6. Release

Only when the user asks for it: a release publishes the version. After the commits are pushed and CI is green, tag the commit that bumps the version and push the tag:

```text
git tag -a <plugin>-v<version> -m "<plugin> <version>"
git push origin <plugin>-v<version>
```

**Release notes.** Write them before tagging, as the version's entry at the top of the plugin's `CHANGELOG.md` (`plugins/<plugin>/CHANGELOG.md`), in the same pull request as the version bump, so they are reviewed with it:

```text
## <version>

<One sentence: what the user can do now, or no longer suffers.>

- <Effect of one change, as the user notices it.>
```

Users read them, so describe effects, never commits: "Declining to give a name is remembered", not "store a declined name as none". Leave out tests, CI and refactors, and say what stops working or needs a step from the user. Check with `python <this skill>/scripts/release.py check --tag <plugin>-v<version>`, which fails without that entry, and preview with `notes`.

The tag carries the plugin name because several plugins version independently in one repository. It is `<plugin>-v<version>`, not the `<plugin>--v<version>` that `claude plugin tag` creates: the release workflow reads the plugin name as everything before `-v`, and every earlier tag uses this form. Before tagging, `claude plugin tag <plugin-folder> --dry-run` is a free check, on a clean working tree, that `plugin.json` and the marketplace entry agree; never run it without `--dry-run`, which would create the other tag form. Pushing the tag starts `.github/workflows/release.yml`, which checks that the tag matches `plugin.json`, runs the plugin's tests and publishes a GitHub release with the plugin zip, the latest report PDFs if the repository holds them, `SHA256SUMS` and the notes: the `CHANGELOG.md` entry, then the plugin's `feat` and `fix` commits since its previous tag, folded (`scripts/release.py`). For a tag that already exists, run the workflow by hand with the tag name. Show the user the release link at the end.

## Versions

Every closing that changes the skill gets a new version in `plugin.json` and on the cover: patch (0.1.0 → 0.1.1) for fixes and documentation only, minor (0.1.0 → 0.2.0) when the skill gains or changes behaviour. In a plugin with several skills, each skill has its own version, on its own report cover, and raises it from its own last number: a skill at 0.1.0 that gains behaviour goes to 0.2.0, whatever the plugin's number is. The plugin version rises at every closing too, by the largest change among its skills and never below any of their versions: installed copies update only when it rises, even if the skill that changed is still far behind it.

## Commits

Follow the repository's commit rule (in its `CLAUDE.md`): one commit per change, in professional English with Conventional Commits, each pushed on its own. In a closing that is typically the skill, its report, its README and version, and any rule changed on the way.

## Verification

Tick every box before telling the user the skill is closed:

- [ ] Operating system review written for Linux and macOS
- [ ] Tests and CI green on Windows, Linux and macOS, or the report says which system was not and why
- [ ] `SKILL.md` frontmatter valid and its overview, "When to use" and "Verification" present
- [ ] `plugin.json` description reread and copied into `marketplace.json`; `LICENSE` present
- [ ] Token cost from `claude plugin details` logged before and after
- [ ] Report index approved (or waived by the user), two PDFs built without emojis, copies archived in `historicos/`
- [ ] README completed with the "Tested on" table
- [ ] Version bumped (patch for fixes and docs, minor for behaviour), with its `CHANGELOG.md` entry
- [ ] Proposed improvements listed in the report and in the chat

## Not done here

- Commit, push, tag and release: only if the user asks.
- Uploading the reports to a website or marketplace: the user decides.
