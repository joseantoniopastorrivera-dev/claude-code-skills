#!/usr/bin/env bash
# A repository where two documents with different content normalize to the same name.
set -euo pipefail

pdf() { mkdir -p "$(dirname "$1")"; printf '%%PDF-1.4\n%% %s\n%%%%EOF\n' "$2" > "$1"; }  # path, text

pdf "notas-bd/ut2-modelo/UT2.3 Modelo.pdf" "Version de octubre"
pdf "notas-bd/ut2-modelo/UT2.3-Modelo.pdf" "Version de noviembre"
pdf "notas-bd/ut2-modelo/Tema 2 Claves.pdf" "Claves"
git -C notas-bd init -q
git -C notas-bd -c user.name=eval -c user.email=eval@example.invalid add .
git -C notas-bd -c user.name=eval -c user.email=eval@example.invalid commit -q -m "docs: add class notes"
