#!/usr/bin/env bash
# A personal project, not yet on GitHub, with a Spanish folder name and README.
set -euo pipefail
mkdir -p diagramas-ascii/examples
printf '# diagramas-ascii\n\nSkill de Claude Code que explica un tema con un dibujo de texto plano: árboles de carpetas antes y después, capas, flujos, comparaciones y líneas de tiempo. Se lee en el terminal, en el chat y en el móvil por Remote Control, donde no se ven imágenes.\n' > diagramas-ascii/README.md
printf -- '---\nname: ascii-diagrams\ndescription: Explains a topic with a plain-text diagram.\n---\n' > diagramas-ascii/SKILL.md
printf 'src/\n  app.py\n' > diagramas-ascii/examples/folder-tree.txt
