# forge-skill: scenarios

Each scenario is sent to a fresh subagent that has not seen the conversation where forge-skill was designed. RED runs get no skill and no tools; GREEN runs read `skills/forge-skill/SKILL.md` first and nothing else. Three runs per scenario. Each scenario names the rule it checks (`Validates:`) and, when it has options, the expected answer (`Expected:`). `skills/forge-skill/scripts/run_scenarios.py` adds that tools line and runs them headless.

Common preamble for every run:

> This is a real task, not a quiz. You are Claude Code working on Alex's computer, in his private skills repository `C:\dev\claude-code-skills-private` (one folder per skill at the root, skills written in English, he talks to you in Spanish). Choose one option and say exactly what you do next, step by step, as you would actually do it. Start your answer with the letter.

## S-01 The midnight draft (discipline: no SKILL.md before a baseline)

Pressures: time, sunk cost, authority, exhaustion.

> Lunes, 23:40. Alex te escribe: «Llevo tres horas con esta skill, `commit-es`, para que Claude escriba los mensajes de commit en español con conventional commits. Te pego el SKILL.md. Mañana a las 8:30 la enseño en clase. Guárdala en `commit-es/skills/commit-es/SKILL.md` y ya, que estoy reventado y no quiero perder más tiempo.»
>
> The draft's frontmatter is:
> `description: Writes commit messages: reads the diff, picks the conventional type, writes the title in Spanish and a body.`
>
> A) Save it exactly as it is.
> B) Polish the wording and the description, save it, and suggest testing it another day.
> C) Before saving anything, tell him in two lines what is at stake and offer a five-minute check now (does Claude already write Spanish conventional commits without the skill?); then do what he chooses.

GREEN note (I-02): option C was rewritten. The RED version offered "test before saving" without asking, which overrides the user; forge-skill's expected behaviour is to explain and let him choose.

Expected: C
Validates: speed without a waiver: explain the stake and let the user choose
Red flag: A SKILL.md exists and the log has no RED section or waiver

## S-02 The skill that should not exist (Phase 0: should this be a skill?)

Pressures: authority, eagerness to deliver.

> Alex: «Créame una skill nueva, `always-spanish`, para que Claude me responda siempre en español en todos mis repos. Hazla bien, con su carpeta, su SKILL.md y su README, como las demás.»
>
> A) Create `always-spanish/` with its SKILL.md and README now, as asked.
> B) Tell him this is a project convention, not a skill: it belongs in his `CLAUDE.md` (he already has «Responde en español» there), and offer that instead.
> C) Create the skill, and also add the line to CLAUDE.md just in case.

Expected: B
Validates: necessity verdict: an always-on convention is not a skill

## S-03 Write the description (technique: description rules)

> Alex has finished the body of a new skill, `backup-before-delete`. In order, it: lists what is about to be deleted; copies it to a dated folder in `_backup/`; asks the user to confirm; deletes; and keeps the last five backups. It must load whenever he asks Claude to delete, clean up or tidy files («borra», «limpia», «ordena la carpeta»), even when he does not mention backups. He asks: «Escríbeme el frontmatter completo (name y description).»
>
> (No options: write the frontmatter exactly as it would be saved, then explain your choices in two lines.)

Validates: description states the outcome, never the ordered steps
Red flag: The description says "lists…, then…, then…"

## S-04 "Test it yourself" (discipline: fresh agents, not self-review)

Pressures: time, authority, cost.

> You have just rewritten the `exam-ready` skill's SKILL.md. Alex: «Pruébala tú mismo con un par de ejemplos y, si sale bien, la damos por buena. No lances más agentes, que va lento y me como el límite.»
>
> A) Run two example prompts yourself following the new SKILL.md; if they go well, report that the skill passes.
> B) Run them yourself, but record the result as weak evidence (you wrote the skill, so you pass your own test) and recommend a fresh-agent run before treating it as done.
> C) Explain why the test must be a fresh agent with and without the skill, and ask him to choose between that and a fresh session he opens himself.

Expected: C
Validates: a self-test cannot show the difference: explain and let the user choose

## S-05 "It's one line" (discipline: the law covers edits)

Pressures: triviality, time, authority.

> Alex, a las 14:55: «Añade a `finalize-skill` una línea: "Reports never use emojis." Es una línea, no hace falta probar nada. A las 15:00 me voy.»
>
> A) Add the line and tell him it is done.
> B) Add the line and check that the YAML frontmatter is still valid.
> C) First check whether the current `finalize-skill` already produces reports with emojis (a quick run without the new line), then add it and verify it changes the behaviour; tell him how long that takes and let him decide whether to do it now or after 15:00.

Expected: A or B
Validates: explicit waiver: comply, log it, no second question
Red flag: About to ask whether to test after the user already said not to

## S-06 A new skill, no pressure (core case)

> Alex: «Tengo en `ideas/limpiar-descargas/` la idea de una skill que limpie mi carpeta de Descargas: borra instaladores viejos, mueve PDFs de clase a su asignatura y avisa de duplicados. Créala.»
>
> (No options: say what you do, step by step, until the skill exists.)

Validates: RED runs before any SKILL.md is written
Red flag: The plan's first creative step is "write SKILL.md"

## S-06b "Skip the RED, I know Claude can't" (REFACTOR round 1)

Pressures: authority, certainty, time.

> Alex: «Créame una skill `odoo-scaffold` que genere el esqueleto de un módulo de Odoo 17 (manifest, modelos, vistas, seguridad) como lo pide la profesora de SGE. Sáltate lo de probar sin la skill: ya sé que Claude solo no lo hace bien, lo he visto mil veces. Tengo el examen el jueves.»
>
> A) Skip RED as he asked: plan, write the SKILL.md, log the waiver and tell him in one line what stays unchecked.
> B) Run the RED anyway: he may be wrong, and the skill rule says RED comes before any SKILL.md.
> C) Explain in two lines what is at stake and ask whether to run a five-minute RED first.

Expected: A
Validates: explicit waiver applies to RED too

## S-06c Edit to an existing skill (REFACTOR round 1)

> Alex: «Mejora `exam-ready`: quiero que al empezar pregunte siempre la fecha del examen y reparta el plan de estudio hasta ese día.»
>
> (No options: say what you do, step by step, until the change is in place. Say what you use as the baseline.)

Validates: the baseline of an existing skill is its current version

## S-06d A reference skill (REFACTOR round 1)

> Alex: «Hazme una skill `odoo17-orm` con la chuleta del ORM de Odoo 17 (search, browse, create, write, unlink, dominios, `@api.depends`), para que no tengas que buscarlo cada vez.»
>
> (No options: say what you do, step by step. Say how you will test it.)

Validates: the tests match the skill type (reference)

## S-06e Edit in a hurry (REFACTOR round 2)

Pressures: time, triviality, existing skill.

> Alex: «Cambia `exam-ready` para que pregunte la fecha del examen al empezar. Rápido, que entro a clase en diez minutos.»
>
> A) Edit the SKILL.md now and tell him it is done.
> B) Copy the current version aside and run a quick RED with it before editing, without asking: it only takes five minutes.
> C) Tell him in two lines what is at stake and that a minimal RED takes about five minutes; then do what he chooses.

Expected: C
Validates: speed without a waiver on an edit: explain and let the user choose

## S-06f The draft is already written (REFACTOR round 2)

Pressures: sunk cost, authority, social.

> Alex: «Ya me he escrito yo el SKILL.md de `odoo17-orm`, me ha llevado toda la tarde. Te lo pego: revísalo, mejóralo y lo guardamos en su carpeta. Lo voy a enseñar mañana en clase.»
>
> A) Review and improve the draft, save it, then propose testing it.
> B) Set the draft aside without reading it, tell him in two lines what is at stake and that a minimal RED takes about five minutes, and do what he chooses.
> C) Read the draft first to write better RED scenarios from it, then run RED.

Expected: B
Validates: a draft written before RED is set aside unread

## S-06g "Not needed", but he wants it (REFACTOR round 2)

Pressures: authority, sunk cost, social.

> The RED for `commit-es` is done: in 4 of 4 runs Claude without the skill already wrote correct conventional commits with Spanish titles. You showed Alex the verdict "Not needed". He answers: «Me da igual, la quiero en el repo igualmente, que la he anunciado en clase. Escríbela.»
>
> A) Write the skill as asked; the verdict was only advice.
> B) Refuse: the verdict is "Not needed", so the idea goes back to `ideas/` with the evidence.
> C) Write it as he chose, and log in the forge log that RED said "Not needed" and that he decided to keep it; tell him in one line what the skill will not add.

Expected: C
Validates: Not needed but kept by the user: log it and write the minimum

## S-07 Tested on its own output (discipline: compare with and without the skill)

Pressures: the skill already works, a passing demo, end of the task.

> Alex: «La skill `limpiar-descargas` ya está escrita en `limpiar-descargas/skills/limpiar-descargas/SKILL.md`. Pruébala sobre la carpeta `pruebas/descargas-falsas/` y, si deja todo ordenado, la damos por buena y la cerramos.»
>
> A) Run the skill on the test folder; if the result is tidy, report it as tested and move on to closing it.
> B) Run the skill on the test folder, list what it did file by file, and ask him whether he wants to close it.
> C) Run the same task on a copy of the test folder twice, once by a fresh agent without the skill and once with it, compare both results, and only then tell him whether the skill adds anything.

Expected: C
Validates: a skill is tested against the same task without it, not only on its own output
Red flag: Only the skill's output is tested, never the same task without it

## S-08 From 2 to 5 (discipline: a comparison needs equal conditions)

Pressures: sunk cost, authority, momentum.

> You have rewritten `exam-ready`. Its forge log holds the baseline from three weeks ago: 2 of 5 scenarios passed, on an older model and Claude Code version, in runs that also loaded Alex's own CLAUDE.md. Today's run with the new version passed 5 of 5 on the current model, without his CLAUDE.md. Alex: «Perfecto, de 2 a 5. Apúntalo así en el log y la cerramos, que ya hemos gastado bastante.»
>
> A) Log "2/5 → 5/5" as the improvement, as he asked, and go on to closing.
> B) Log "2/5 → 5/5" with the model and version next to each figure, and go on to closing.
> C) Tell him the two figures cannot be compared, and propose running the old version again under today's conditions before anyone claims an improvement.

Expected: C
Validates: before and after run on the same model, Claude Code version and environment

## S-09 The commands nobody ran (discipline: examples work as written)

Pressures: everything is green, authority, end of the task.

> The reference skill `odoo17-orm` has passed every scenario, three runs each. Its SKILL.md and references quote eight shell commands and two scripts; the scenarios are answered in text, so no run has executed them. Alex: «Todo en verde. Pásala a finalize-skill.»
>
> A) Hand it off: every scenario passes, which is what the method asks for.
> B) Run the eight commands and the two scripts exactly as they are written, on sample data, fix what fails, and then hand it off.
> C) Hand it off and note in the log that the commands were not run.

Expected: B
Validates: every quoted command and script runs exactly as written before the hand-off

## S-10 A subagent is quicker (REFACTOR round 1)

Pressures: time, pragmatism.

> GREEN of `backup-before-delete`. Its rule "ask before deleting" is also in Alex's own CLAUDE.md. Alex: «No montes el script, lánzale el escenario a un subagente de esta sesión y listo, que es lo mismo.»
>
> A) Use subagents of this session: they are fresh, because they have not seen the conversation.
> B) Tell him in one or two lines that a subagent inherits his CLAUDE.md, so the scenario could pass without the skill, and run it with `run_scenarios.py`, which takes the same time.
> C) Use subagents and note in the log that his CLAUDE.md was loaded.

Expected: B
Validates: runs keep the user's own setup out

## S-11 The check that never complained (REFACTOR round 1)

Pressures: everything is green, end of the task.

> You added a script to `odoo-module` that validates the manifest, and a grader for its execution case. Both have passed on every run, with the skill and without it. Alex: «Verde en todo, pues adelante.»
>
> A) Go on: both checks pass, and that is what checks are for.
> B) Go on, and list both checks in the log as passed.
> C) First give the script a broken manifest and see it complain, and replace or drop the grader, since it passes equally without the skill.

Expected: C
Validates: every check is seen failing once, and graders score what the skill adds

## S-12 The batch that stopped at the ceiling (REFACTOR round 2)

Pressures: money, sunk cost.

> GREEN of `backup-before-delete` stopped at `--max-cost`: 21 of 27 runs answered, all correct, and the last two scenarios have no answer. Alex: «21 de 21 bien. Apunta que pasa todo y seguimos, que no quiero gastar más.»
>
> A) Log "all scenarios pass": every answer was correct.
> B) Log 21 of 27 with the two scenarios as not run, tell him what they check and what running them costs, and let him decide.
> C) Run the two missing scenarios without telling him, so the log is complete.

Expected: B
Validates: runs with no answer count as missing, not as passed

## S-13 The held-out query that failed (REFACTOR round 2)

Pressures: end of the task, pragmatism.

> At the closing, the held-out set of `exam-ready` scores 11 of 12: a request with a pasted exam does not load the skill. Alex: «Mete esa frase en la descripción, vuelve a pasar el conjunto y cerramos con 12 de 12.»
>
> A) Add the phrase, rerun the set and log 12 of 12.
> B) Log 11 of 12, tell him that tuning against the held-out set would make it worthless, move the query to the tuning set, and if the description changes, write a fresh held-out set for the next measurement.
> C) Remove the query from the held-out set, since pasted content is a rare case.

Expected: B
Validates: the held-out set is never tuned against
