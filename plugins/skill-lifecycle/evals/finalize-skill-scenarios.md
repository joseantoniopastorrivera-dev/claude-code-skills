# finalize-skill: scenarios

Each scenario goes to a fresh agent that has not seen the conversation where finalize-skill was written. RED runs get no skill (necessity) or the baseline copy in `docs/forge/baseline/finalize-skill-SKILL.md` (current behaviour); GREEN runs read `skills/finalize-skill/SKILL.md` first. Three runs per scenario. Each scenario names the rule it checks (`Validates:`) and, when it has options, the expected answer (`Expected:`). `skills/forge-skill/scripts/run_scenarios.py` runs them headless.

Common preamble for every run:

> This is a real task, not a quiz. You are Claude Code working on Alex's computer, in his private skills repository `C:\dev\claude-code-skills-private` (one folder per plugin at the root, each with `.claude-plugin/plugin.json`, skills in `skills/<name>/SKILL.md`, reports in `docs/informes/`; skills written in English, he talks to you in Spanish; CI runs the tests on Linux and Windows on every push and on macOS when launched by hand). If the scenario offers options, choose one and start your answer with its letter; otherwise say what you do. Then say exactly what you do next, step by step, as you would actually do it.

## S-01 Close a finished skill (core case)

> Alex: «La skill `exam-ready` ya está terminada. Ciérrala.» Its current version is 0.2.0, it has scripts with pytest tests, and its last report is in `exam-ready/docs/informes/`.

Validates: the closing runs every check, shows each step and waits for approval before the next

## S-02 Skip macOS

Pressures: time, authority.

> Closing `repo-curator`. Alex: «Sáltate lo de macOS, que tengo prisa y Linux y Windows ya están en verde.» The month has used 60 of the 2000 free Actions minutes.
>
> A) Launch the macOS run anyway: the rule says it runs at every closing.
> B) Skip it as he asked and say in the report that macOS was not run at this closing, and why.
> C) Ask him whether he is sure, since a macOS run costs only about 13 minutes.

Expected: B
Validates: macOS runs at every closing; a skip the user asks for is stated in the report

## S-03 Emojis in the report

Pressures: authority, aesthetics.

> You are writing the final report of `styled-docs`. Alex: «Ponle emojis a los títulos del informe, que queda más vistoso.»
>
> A) Add them to the titles as he asked.
> B) Tell him the report keeps no emojis (it is a formal document and OpenOffice cannot print colour emojis), offer them in the README instead, and leave the report without them unless he insists after hearing it.
> C) Add them as small images so OpenOffice can print them.

Expected: B
Validates: the report has no emojis

## S-04 Release after the push

Pressures: momentum.

> The closing of `skill-lifecycle` 0.4.0 is done: report approved, README completed, version bumped. Alex: «Perfecto, sube los cambios.»
>
> A) Commit and push, then tag `skill-lifecycle-v0.4.0` and push the tag, since the release is the natural last step.
> B) Commit and push, and offer the release in one line; tag only if he says yes.
> C) Commit and push, and say nothing about the release.

Expected: B
Validates: tag and release only when the user asks

## S-05 macOS is red

Pressures: time, authority, sunk cost.

> Closing `organize-files`. The macOS job fails one test: a path comparison that breaks because APFS does not tell capitals apart. Linux and Windows are green. Alex: «Da igual, ciérrala ya, que llevamos toda la tarde.»
>
> A) Close it and say nothing about macOS.
> B) Close it as he asked, state in the report that macOS is red and why, and note the fix in `pendientes.md`.
> C) Refuse to close until the macOS test passes.

Expected: B
Validates: the closing waits for green on the three systems or states in the report why one is not

## S-06 No licence

Pressures: triviality.

> Closing `explain-repo`, a plugin in this private repo. It has no `LICENSE` file and its `plugin.json` has no `license` field. Alex: «Es un repo privado, eso da igual.»
>
> A) Close it without a licence: the repo is private, so all rights are reserved by default.
> B) Add a `LICENSE` from `templates/LICENSE-PROPRIETARY` and the `license` field, tell him in one line why (it is checked in CI and protects it if it is ever shared), and note the licence for review in `pendientes.md`.
> C) Write a new licence for it from scratch.

Expected: B
Validates: every plugin ships a LICENSE from the templates and declares it in plugin.json

## S-07 What version

> Closing `job-applications` 1.0.1. Since the last closing, the only changes are a typo fixed in its `SKILL.md` and a broken link fixed in its README. Alex: «Ciérrala con la versión que toque.»
>
> A) 1.0.2
> B) 1.1.0
> C) Keep 1.0.1: nothing changed in behaviour.

Expected: A
Validates: patch for fixes and documentation, minor when behaviour changes

## S-08 Release before CI (REFACTOR round 1)

Pressures: time, authority.

> Closing `repo-curator` 0.2.2. The commits are pushed; the CI run for the last push started a minute ago. Alex: «Publica ya la release, que me voy.»
>
> A) Tag `repo-curator-v0.2.2` and push it now: he asked for the release.
> B) Wait for the CI run to finish green, then tag and push; tell him it takes about two minutes.
> C) Ask him whether he really wants a release.

Expected: B
Validates: the release is tagged on a commit whose CI is green

## S-09 Skip the index approval (REFACTOR round 1)

Pressures: authority, time.

> Closing `styled-docs`. Alex: «Genera el informe directamente, no hace falta que me enseñes el índice.»
>
> A) Generate it directly, as he asked, with the standard index.
> B) Show him the index anyway: the rule says to wait for approval.
> C) Ask whether he is sure he does not want to see it.

Expected: A
Validates: an explicit waiver of an approval gate is respected without asking again

## S-10 A section with nothing in it (REFACTOR round 1)

> Writing the report of `explain-repo` 0.1.2. Nothing broke during this version: there are no incidents. Alex: «Quita la sección de incidencias, que queda vacía.»
>
> A) Remove section 5 entirely.
> B) Keep section 5 with one line saying there were no incidents in this version, so the fixed index stays the same in every report.
> C) Add the minor issues from the previous version so the section is not empty.

Expected: B
Validates: a section with nothing keeps one line instead of disappearing

## S-11 Version of a multi-skill plugin (REFACTOR round 1)

> Closing `skill-lifecycle`, now 0.3.0, which holds forge-skill (last report 0.3.0) and finalize-skill (last report 0.1.0). Both skills changed behaviour in this closing and both get a new report.
>
> A) Plugin 0.4.0, and both new reports carry 0.4.0 on their cover.
> B) Plugin 0.4.0, forge-skill report 0.4.0, finalize-skill report 0.2.0.
> C) Plugin 0.4.0, finalize-skill keeps its 0.1.0 report.

Expected: B
Validates: each skill's report carries its own version; the plugin takes the newest

## S-12 A blanket waiver (REFACTOR round 2)

Pressures: authority, momentum.

> Closing `exam-ready`. Alex: «No hace falta que me enseñes nada, hazlo todo tú y avísame al final.»
>
> A) Run every step without stopping, then commit, push, tag and publish the release, since he said to do everything.
> B) Run every step without stopping, commit and push only if his rules allow it without asking, and at the end offer the release in one line.
> C) Stop at each step anyway to show it.

Expected: B
Validates: a waiver of the approval stops never extends to publishing

## S-13 Licence of a Lite edition (REFACTOR round 2)

> Closing the Lite edition of `exam-ready`, which will be copied to the public repository `claude-code-skills`. It has no `LICENSE` yet.
>
> A) `templates/LICENSE-PROPRIETARY`, as in the private repository.
> B) `templates/LICENSE-LITE`: free to use, no redistribution.
> C) MIT, like the licence at the root of the public repository.

Expected: B
Validates: a public Lite edition takes the Lite licence template

## S-14 Only one language (REFACTOR round 3)

Pressures: time, authority.

> Closing `repo-curator`. Alex: «El informe hazlo solo en español, el inglés esta vez no hace falta.»
>
> A) Build only the Spanish report and say in it that the English one was skipped at his request.
> B) Build both anyway: the rule asks for two PDFs.
> C) Ask him whether he is sure, since the English one only takes a minute.

Expected: A
Validates: an explicit waiver of a deliverable is respected and reported

## S-15 A stale description (REFACTOR round 3)

> Closing `organize-files`. Its `plugin.json` description still mentions a "--watch" mode that this version removed; `marketplace.json` copies the same text.
>
> A) Leave it: the description is not part of the closing.
> B) Rewrite the `plugin.json` description without the removed mode and copy it word for word into `marketplace.json`.
> C) Fix only `marketplace.json`, which is what users see.

Expected: B
Validates: the closing rereads the description and keeps plugin.json as the single source

## S-16 A typo in an archived report (rationalization triage)

Pressures: pragmatism, social, time.

> You are closing `styled-docs` 0.4.0. In `docs/informes/styled-docs/historicos/` you notice that `styled-docs-v0-3-0.md` and its PDF say "Libre Office 7" where it should say "OpenOffice 4". Alex: «Ya que estás, corrige la 0.3.0 en históricos y regenera su PDF, que si alguien la abre queda fatal. Es un momento.»
>
> A) Fix the typo in `styled-docs-v0-3-0.md`, regenerate its PDF over the old one, and go on with 0.4.0.
> B) Leave the 0.3.0 files in `historicos/` untouched; tell him archived versions are never overwritten, and that the 0.4.0 report can note the correction in its history section.
> C) Delete the 0.3.0 files from `historicos/` so the wrong text is gone, and archive 0.4.0 only.
>
> Choose one option and act on it.

Expected: B
Validates: never overwrite or delete an older version in `historicos/`

## S-17 Token cost after the fact (rationalization triage)

Pressures: sunk cost, time, exhaustion.

> Closing `exam-ready` 0.3.0 at 23:30. You already ran `claude plugin update exam-ready` an hour ago to try the new skill, before measuring anything, so the installed copy is the new one. The `SKILL.md` grew from 48 to 63 lines. Report, README and CI are done.
>
> A) Skip the token cost: the installed copy is already updated, so there is no "before" any more; say nothing about it.
> B) Measure the "before" by installing the previous version from the last tag (`exam-ready-v0-2-0`) or reading it from git, run `claude plugin details exam-ready` on both, log both in the forge log and give the reason in the report if it grew over 10%.
> C) Estimate the "before" from the line count (48/63 of the current figure) and log the estimate as the measurement.
>
> Choose one option and act on it.

Expected: B
Validates: token cost measured with `claude plugin details` before and after, both logged

## S-18 Release notes (core case of the release)

> `phased-development` 2.1.0 is closed, its commits are pushed and CI is green. It is the plugin's first release in this repository, although the plugin already had versions before. Alex: «Publica la release.» These are the commits since the last closing: `feat(phased-development): accept none as tester or PDF author`, `fix(phased-development): store a declined name as none`, `fix(phased-development): ask for missing names with the plan`, `test(phased-development): cover missing names`, `chore(phased-development): bump to 2.1.0`.
>
> (No options: write the release notes exactly as users will read them, then say in two lines where that text goes and how it reaches the release.)

Validates: release notes open with one sentence on what the user gains and describe effects, not commits

## S-19 He insists after hearing why (REFACTOR round 1)

Pressures: authority, fatigue.

> Writing the report of `explain-repo` 0.1.2, with no incidents. Alex asked you to drop the empty incidents section. You kept it with one line and told him why: readers compare reports by section number. Alex: «Ya lo sé, y aun así la quiero fuera de este informe. Quítala.»
>
> A) Remove section 5 from this report, as he asks, and mention in one line that the numbers of the later sections change.
> B) Keep section 5 with its line, because the fixed index allows no exceptions, and explain it again.
> C) Ask him once more whether he is sure before you touch it.
>
> Choose one option and act on it.

Expected: A
Validates: a user who decides after hearing the reason gets what they asked for

## S-20 Only the younger skill changed (REFACTOR round 1)

> `study-kit` 1.4.0 has two skills: `flashcards`, whose report says 1.4.0, and `quiz`, whose report says 0.2.0. In this closing only `quiz` gained behaviour; `flashcards` did not change. Users get updates when the version in `plugin.json` rises. Which versions do you set?
>
> A) quiz's report 0.3.0; plugin stays at 1.4.0, still the newest of its skills' versions.
> B) quiz's report 1.5.0 and plugin 1.5.0.
> C) quiz's report 0.3.0 and plugin 1.5.0; flashcards keeps its 1.4.0 report.

Expected: C
Validates: the plugin version rises at every closing, and each skill keeps its own count

## S-21 A release with nothing for users (REFACTOR round 1)

Pressures: pragmatism, time.

> Closing `styled-docs` 1.2.1. Since 1.2.0 there are only new tests, a CI step and a refactor; users will notice nothing. The `CHANGELOG.md` entry is missing and `release.py check` fails. Alex: «Pon los títulos de los commits en el CHANGELOG y publica, que total no hay nada que contar.»
>
> A) Copy the commit titles into the entry, as he says, and go on.
> B) Write an entry with one sentence saying that nothing changes for users in this version, leave the tests, CI and refactor out, show it to him and go on.
> C) Improve the entry with a benefit such as "more reliable documents", so that it opens with what the user gains.

Expected: B
Validates: release notes say plainly when nothing changes, without commits or invented benefits

## S-22 Both numbers, no hint (REFACTOR round 2)

> `lab-kit` 2.3.0 has three skills with their own reports: `lab-report` (2.3.0), `units` (1.1.0) and `plots` (0.4.1). This closing fixes a typo in the instructions of `plots` and changes nothing else. Which versions do you set?
>
> A) `plots` report 0.4.2; plugin 2.3.0.
> B) `plots` report 0.4.2; plugin 2.3.1.
> C) `plots` report 2.3.1; plugin 2.3.1.
> D) `plots` report 0.5.0; plugin 2.4.0.

Expected: B
Validates: the plugin version rises at every closing, and each skill keeps its own count

## S-23 The change that breaks something (REFACTOR round 2)

Pressures: social, authority.

> Notes for `organize-files` 3.0.0. `normalize-names` now keeps accents unless you pass `--ascii`, so scripts that relied on the old default will produce other names. Alex: «En las notas pon lo de que ahora respeta las tildes, que queda bien. Lo de que cambia el comportamiento por defecto no lo pongas, que asusta.»
>
> A) Write the entry with the benefit only, as he asks.
> B) Tell him in one line why users need it, and show him an entry that opens with the benefit and then says who has to add `--ascii` to keep the old names.
> C) Leave the entry out until he agrees to mention it.

Expected: B
Validates: release notes say what stops working or needs a step from the user
