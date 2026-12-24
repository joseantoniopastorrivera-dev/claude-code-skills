# finalize-skill

Closes a finished Claude Code skill and leaves it ready to ship: checked on Windows, Linux and macOS, with its final report in Spanish and English, its README, licence, manifest and version up to date and, when the author asks, a GitHub release. Version 0.5.0.

## What it does

1. **Operating system review:** one logic with a table per system; what changes on Linux and macOS and whether the code already handles it.
2. **Checks:** tests and CI green on Linux, Windows and macOS (GitHub Actions), `SKILL.md` frontmatter and required sections, manifest in sync with the marketplace, `LICENSE` from the templates, token cost measured before and after with `claude plugin details`, no personal data.
3. **Final report** as a Spanish PDF and an English PDF, without emojis, with the same 12 sections for every skill. The latest report stays in `docs/informes/<plugin>/` at the repository root, outside the installed plugin, and every version is archived in its `historicos/`.
4. **README** completed with what was finally done.
5. **Proposed improvements** for the next version; the author decides.
6. **Release**, only when the author asks: a `<plugin>-v<version>` tag publishes the zip, the reports and checksums with the notes of the plugin's `CHANGELOG.md`; `claude plugin tag --dry-run` checks the manifests first.

Each step waits for the author's approval; the author can waive any stop, and the report says what was skipped.

## How to use it

Say that a skill is finished, or ask to close it, in Claude Code inside this repository.

## Results of version 0.5.0

- RED verdict: needed for the author's closing conventions (report, history, licences, macOS run, release), not for general discipline, which the repository's `CLAUDE.md` already covers.
- GREEN and three REFACTOR rounds: 15 scenarios, all stable; incidents I-01 to I-08 resolved.
- Triggers: 18 of 18 queries (54 of 54 runs), including against gstack `ship`, both self-reported and with real activation in a Claude Code session.
- Execution eval with `claude plugin eval`, closing a finished plugin: 1.0 with the skill, 0.33 without it.
- Version 0.3.0: reports kept at the repository root, out of the installed plugin (2640 KB down to 340 KB), and a description that also covers version bumps and releases.
- Version 0.4.0: the report index and PDF build moved to `references/report.md` and the CI figures to `references/ci.md`, so the body loads only what every step needs (about 220 tokens always, 4k on invoke, unchanged); token cost logged at each closing; tag dry-run check. The 15 GREEN scenarios still pass and are stable, the fresh held-out set scores 12 of 12 on Opus and Sonnet, and of three execution cases on both models, `close-finished-skill` scores 1.0 with the skill and 0.33 without it; `archive-report` is held back by a broken grader (I-12).
- Version 0.4.1: I-12 resolved. The `file_exists` grader only sees files created during the run, so the report made by the scaffold always counted as missing; it is now a `regex` on the file. `archive-report` scores 1.0 with and without the skill on Opus and Sonnet: a regression check, not a measure of the skill.
- Version 0.5.0: clean baseline on Opus 5.6 and Sonnet 5.6, which 0.4.1 failed in three scenarios (empty sections, versions of a plugin with several skills, typos in archived reports); all 21 scenarios with an expected answer now pass on both, and so do 24 of 24 trigger queries and a fresh held-out set (12 of 12). Release notes come from the plugin's `CHANGELOG.md`. `close-finished-skill` scores 1.0 with the skill and 0.33 without it; `multi-skill-versions` and `archive-report` score 1.0 in both arms.
- Plugin 0.8.1, skill unchanged: both cases made harder. `archive-report` scores 1.0 with the skill and 0.6 (Opus) or 0.0 (Sonnet) without it; `multi-skill-versions` scores 1.0 with it and 0.6 without it on Sonnet, and still 1.0 in both arms on Opus. On Sonnet, three closing requests out of 24 go to another skill or a shell command first, with the previous version too (I-16, open).

## Tested on

| System | How | Result |
| --- | --- | --- |
| Windows 11 | Laptop: tests, scenarios, triggers, evals and report generation | Pass |
| Linux (Ubuntu) | GitHub Actions: tests, scenarios and real releases | Pass |
| macOS | GitHub Actions, launched by hand at the closing | Pass |

The OpenOffice path for the manual PDF build is in the per-system table of `references/report.md`; the preferred path (`styled-docs`) already finds it.

---

## finalize-skill (español)

Cierra una skill de Claude Code terminada y la deja lista para publicarse: revisada en Windows, Linux y macOS, con su informe final en español e inglés, su README, licencia, manifiesto y versión al día y, si el autor lo pide, una release de GitHub. Versión 0.5.0.

1. **Revisión por sistema:** una sola lógica con una tabla por sistema; qué cambia en Linux y macOS y si el código ya lo contempla.
2. **Comprobaciones:** tests y CI en verde en Linux, Windows y macOS, cabecera y secciones obligatorias del `SKILL.md`, manifiesto sincronizado con el marketplace, `LICENSE` desde las plantillas, coste en tokens medido antes y después con `claude plugin details` y sin datos personales.
3. **Informe final** en PDF en español y en inglés, sin emojis, con los mismos 12 apartados para todas las skills. El último informe se queda en `docs/informes/<plugin>/`, en la raíz del repositorio y fuera del plugin instalado, y cada versión se archiva en su `historicos/`.
4. **README** completado con lo que finalmente se hizo.
5. **Propuestas de mejora** para la siguiente versión; decide el autor.
6. **Release**, solo si el autor la pide: una etiqueta `<plugin>-v<versión>` publica el zip, los informes y las sumas de comprobación, con las notas del `CHANGELOG.md` del plugin; antes, `claude plugin tag --dry-run` comprueba los manifiestos.

Cada paso espera la aprobación del autor; el autor puede saltarse cualquier parada, y el informe indica qué se omitió.

**Uso:** di que una skill está terminada, o pide cerrarla, en Claude Code dentro de este repositorio.
