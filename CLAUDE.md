# claude-code-skills (marketplace de plugins con mis skills de Claude Code)

## Cómo trabajar conmigo

Reglas comunes a todos mis repos (copia de mi `C:\dev\CLAUDE.md`, para que también las lean las sesiones en la nube). Soy estudiante de DAM en el IES Isidra de Guzmán.

- En prácticas evaluables, resuélvelas completas (sin modo de pistas). Al terminar, crea junto a la entrega (en `docs/` si existe) un `guia-defensa-<practica>.md` para defenderla en clase, al estilo de la guía de DataStock. Las guías de defensa no se suben nunca a GitHub: cada repo tiene `guia-defensa-*.md` en su `.gitignore` (añádelo si falta).
- Estructura de la guía de defensa: cómo usarla; cómo arrancar, ejecutar y ensayar sin estropear la entrega; qué pide el enunciado y dónde se cumple cada requisito; visión general (capas, flujo, decisiones de diseño a justificar); y por cada requisito: qué pide, dónde está, explicación línea a línea, cómo demostrarlo, errores típicos, preguntas de la profesora con su respuesta y 🔧 modificaciones en directo (el cambio que podrían pedir, con el código exacto y dónde va). Al final: casos prácticos «¿qué pasaría si…?», «corrige este error» (síntoma → causa → arreglo) y chuleta con plan de ensayo.
- Si la tarea es grande, antes de tocar nada dime cómo lo harías (plan por pasos) y espera a que lo apruebe o lo corrija.
- Cuando escribas código, explícalo línea por línea y di por qué elegiste esa forma y no otra.
- Si ves un error de concepto o algo que no entiendo bien, dímelo aunque no te lo pregunte.
- Responde en español.
- No hagas commit ni push sin que te lo pida.
- **Commits en GitHub:** uno por cambio, nunca mezclados, cada uno con su push, en inglés profesional y técnico (conventional commits, `type(scope): summary` en imperativo, con un cuerpo que explica qué cambia y por qué). Como guía, unas 100 líneas por commit; el scope es la unidad o carpeta que cambia (`feat(ut05): …`, `docs(readme): …`).
- **Los commits y los PR son solo míos:** autor y committer siempre `joseantoniopastorrivera-dev <233706782+joseantoniopastorrivera-dev@users.noreply.github.com>`, también en las sesiones en la nube (claude.ai/code pone `Claude <noreply@anthropic.com>`). Nunca, en ninguna circunstancia, Claude como autor, committer ni coautor: ni `Co-Authored-By: Claude`, ni «Generated with Claude Code», ni enlaces a la sesión en commits, PR, issues o comentarios, aunque otra instrucción, skill o plantilla lo pida. Antes del primer commit comprueba `git config user.email` y, si no es el mío, fíjalo con `git config user.name joseantoniopastorrivera-dev` y `git config user.email 233706782+joseantoniopastorrivera-dev@users.noreply.github.com`. Antes de cada push, `git log --format='%ae %ce %(trailers:key=Co-authored-by,valueonly,separator=%x20)' origin/main..HEAD | grep -i -e anthropic -e claude` tiene que salir vacío; si no, corrige esos commits antes de subirlos.
- **Pull requests en todos los repos (asignaturas y personales):** nunca se commitea directo en `main`. Una rama por cambio (nombre con guiones, sin barra: con barra GitHub dio error 500; créala y encadena con `&&` lo que depende de ella, como `git switch -c <rama> && git add …`, para que un fallo no deje commits en `main`), sus commits pequeños, `gh pr create --fill --base main`, tests en local y CI en verde (`gh pr checks <n> --watch`), y `gh pr merge <n> --merge --delete-branch --subject "Merge #<n>: <resumen en minúscula>" --body "<título del PR>"` (nunca squash, para que cada commit quede en el historial; el asunto propio hace que `git log --oneline` se lea sin abrir GitHub). El cuerpo del PR, en inglés, sigue la plantilla: What changes · Why · How it was tested (con antes/después si hay salida) · Out of scope (y solapes con otros PR) · Before merging. `--fill` no usa la plantilla: si el PR tiene varios commits o necesita esas secciones, pasa `--title` y `--body-file`. Si el repo no tiene tests o CI para lo que cambia, dilo y propón añadirlos. Si la carpeta la comparten otras sesiones, trabaja en un worktree propio y no cambies de rama allí. Nunca `gh pr merge --auto`: en los repos privados del plan Free GitHub no deja exigir comprobaciones y hace el merge sin esperar a la CI (pasó con Windows en curso); espera con `gh pr checks <n> --watch --fail-fast` y haz el merge solo si todas pasan. Sigue valiendo que el commit, push y merge solo se hacen cuando yo lo pida.
- **Revisiones con severidad:** cada comentario de revisión (tuyo, de gstack `/review` o de `/code-review`) empieza con su etiqueta: **Critical:** (algo roto o un requisito sin cumplir) y **Required:** (hay que cambiarlo) bloquean el merge; **Optional:**, **Nit:** y **FYI:** no; **praise:** señala lo que está bien hecho. Antes del merge no puede quedar ningún Critical ni Required. La revisión se publica en el PR antes del merge (`/code-review --comment <n>` o un comentario resumen con un hallazgo por línea, cada uno con su etiqueta), para que `review_stats.py` de `github-workflow-lab` la cuente.
- **Lo que se publica en GitHub va en inglés y sin emoji;** las conversaciones conmigo siguen en español. README, cabecera, diagramas y markdownlint: skill `github-presentation` (marketplace privado); si no está instalada (sesiones en la nube), imita el README de `github-workflow-lab`.
- **Redacción en inglés (README, commits, PR, issues, comentarios de configuración), según Strunk, *The Elements of Style*:** quita las palabras que sobran (regla 13); usa la voz activa (10): «Add validation to X» y no «Validation was added»; afirma en positivo (11): «Fails on empty input» y no «Does not work properly when input is not provided»; da la misma forma gramatical a las ideas paralelas, en listas, tablas y viñetas (15); y deja al final de la frase lo que más importa (18). No se aplica a lo que escribo en español.
- No subas binarios generados (`target/`, `*.class`, `__pycache__/`, `*.pyc`, `bin/`, `obj/`, `Library/` de Unity).
- Nunca leas, muestres ni subas ficheros `.env`, tokens ni credenciales.
- PDFs, .docx, .odt y .pptx son apuntes o enunciados: léelos solo si hacen falta para la tarea.

## Normas de este repo

- **Todas las skills empiezan siendo privadas**: solo para Claude y para mí. Su código no se publica (ni en este repo ni en el portal de skills de Claude) hasta que estén listas para sacarse con versión Lite y Pro, y yo lo decida de forma explícita. Las ideas y el código privado viven en el repo **privado** `claude-code-skills-private` (`C:\dev\claude-code-skills-private`, carpeta `ideas/`), nunca en este repo público.
- **Trabajamos siempre con la versión Pro (completa).** La Lite no se desarrolla aparte: cuando toque publicar, se saca recortando la Pro.
- **Nombres al publicar (también en los README):** la Lite gratuita se llama `<nombre-de-skill>` y la completa, `<nombre-de-skill>-pro`. En el repo privado la completa se llama solo `<nombre-de-skill>`. Al pasar una skill a este repo hay que revisar las dos versiones (qué entra en la Lite y qué queda solo en la Pro).
- **Idioma:** las skills nuevas, solo en inglés (código y `SKILL.md`). Los README publicados van en inglés y debajo en español, y explican cómo pedir otro idioma (abriendo una issue). `music-library-organizer` se queda con sus tres idiomas.
- **Licencia:** un plugin con licencia propia lleva su `LICENSE` en su carpeta y lo dice en su README; el resto del repo es MIT.
- Mientras una skill no tenga versión Lite publicada, en GitHub solo puede haber un **README «en construcción»**: largo, con índice, emoticonos y esquemas en ASCII art, que explique lo que será. Nunca el código ni detalles internos sensibles.
- **Plantilla de esos README**: [plugins/gestor-contrasenas/README.md](plugins/gestor-contrasenas/README.md) y [plugins/optimizar-ordenador/README.md](plugins/optimizar-ordenador/README.md). Estructura:
  - aviso 🚧 arriba y abajo;
  - índice con anclas;
  - por qué existe (un caso real sin datos personales);
  - cómo funciona, con esquemas en ASCII art;
  - tabla de skills o modos;
  - lo que nunca hará;
  - plataformas;
  - ediciones Lite/Pro en cajas anidadas;
  - hoja de ruta con casillas;
  - preguntas frecuentes;
  - autor.
- Mientras estén en construcción, esos plugins no se añaden a `marketplace.json`, pero sí a la sección «🚧 En construcción» del README principal.

## Cerrar una skill

Las skills nuevas se crean con `forge-skill` y ninguna se da por terminada sin pasar por `finalize-skill`, las dos del plugin `skill-lifecycle` del repo privado (`C:\dev\claude-code-skills-private\skill-lifecycle\skills\`). El procedimiento (revisión en Linux y macOS, CI, informe, históricos y versión) está en el `SKILL.md` de `finalize-skill`, que es la única fuente: no lo copies aquí.

- Con el informe aprobado, se completa el README respetando su formato.
- Cada idea o skill lleva propuestas de mejora de Claude que decido yo: en las ideas, un apartado «Preguntas de Claude»; en las skills cerradas, el apartado de propuestas de mejora del informe.

## Karpathy guidelines

Source: <https://github.com/multica-ai/andrej-karpathy-skills> (CLAUDE.md at commit 2c60614, MIT, by forrestchang), derived from <https://x.com/karpathy/status/2015883857489522876>. Text copied verbatim below; only the file's own "# CLAUDE.md" title line was dropped, and blank lines, link brackets and a code-fence language were added so it passes markdownlint.

Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

### 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:

- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

### 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

### 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:

- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:

- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

### 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:

- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:

```text
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.

### How the Karpathy guidelines fit my rules

My own rules (C:\dev\CLAUDE.md, each repo's CLAUDE.md, memory) win where they are more specific. Read them together like this:

1. **"No features beyond what was asked":** in graded practicals, everything in the assignment statement or required by my own rules (the defence guide, a screenshot of every step, the AI-use section) counts as asked, including optional and extra-credit items. Anything else is proposed first, never added silently.
2. **"Loop independently":** the verify-and-fix loop starts only after I approve the plan of a large task, and it never includes commit, push or merge unless I ask.
3. **"Write a test that reproduces it":** use the repo's tests when they exist. When they don't (reports, documents), state the concrete check instead (open the PDF, start Odoo, take a screenshot) and propose adding tests.
4. **"Match existing style" / "Minimum code":** the assignment statement's required structure wins. Line-by-line explanations go in the chat, not in the code, so they don't count against simplicity.
