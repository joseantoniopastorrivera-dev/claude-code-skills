#!/usr/bin/env bash
# A clean repository whose folders and documents have spaces, accents and capitals.
set -euo pipefail

pdf() { mkdir -p "$(dirname "$1")"; printf '%%PDF-1.4\n%% %s\n%%%%EOF\n' "$2" > "$1"; }  # path, text

pdf "notas-bd/UT1 Introducción/Tema 1 Conceptos.PDF" "Conceptos"
pdf "notas-bd/1ª Evaluación/Examen Año 2025.pdf" "Examen"
printf '# Notas de BD\n' > notas-bd/README.md
git -C notas-bd init -q
git -C notas-bd -c user.name=eval -c user.email=eval@example.invalid add .
git -C notas-bd -c user.name=eval -c user.email=eval@example.invalid commit -q -m "docs: add class notes"
