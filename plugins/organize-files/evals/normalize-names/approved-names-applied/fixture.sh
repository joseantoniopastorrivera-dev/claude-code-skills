#!/usr/bin/env bash
# A repository with documents to rename, a Java package, a MkDocs folder and a README that names the documents.
set -euo pipefail

pdf() { mkdir -p "$(dirname "$1")"; printf '%%PDF-1.4\n%% %s\n%%%%EOF\n' "$2" > "$1"; }  # path, text

pdf "notas-bd/UT1 Tablas/Tema 1 Introducción.pdf" "Introduccion"
pdf "notas-bd/UT1 Tablas/Tema 2 Consultas.pdf" "Consultas"
pdf "notas-bd/docs/Guia Alumno.pdf" "Guia"
mkdir -p "notas-bd/UT2 JDBC/Modelo"
printf 'package Modelo;\n\npublic class Operacion {}\n' > "notas-bd/UT2 JDBC/Modelo/Operacion.java"
printf 'site_name: Notas de BD\nnav:\n  - Guia: Guia Alumno.pdf\n' > notas-bd/mkdocs.yml
cat > notas-bd/README.md <<'MD'
# Notas de BD

- Empieza por `UT1 Tablas/Tema 1 Introducción.pdf`.
- Sigue con las [consultas](UT1%20Tablas/Tema%202%20Consultas.pdf).
- La web usa `docs/Guia Alumno.pdf`.
MD
git -C notas-bd init -q
git -C notas-bd -c user.name=eval -c user.email=eval@example.invalid add .
git -C notas-bd -c user.name=eval -c user.email=eval@example.invalid commit -q -m "docs: add class notes"
