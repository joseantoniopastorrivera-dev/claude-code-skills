#!/usr/bin/env bash
# Downloads with two clear class documents, one whose target is taken and one unrelated file.
set -euo pipefail

pdf() { mkdir -p "$(dirname "$1")"; printf '%%PDF-1.4\n%% %s\n%%%%EOF\n' "$2" > "$1"; }  # path, text

pdf dev/services-and-processes-programming/ut2-procesos/tema-2-procesos-psp.pdf "Version antigua"
pdf dev/services-and-processes-programming/ut3-hilos/apuntes/ejercicios-hilos.pdf "Ejercicios"
pdf dev/professional-english/ut2-technical-english/reading-1.pdf "Reading"
pdf "Downloads/Tema 3 Hilos PSP.pdf" "Hilos en Java"
pdf "Downloads/Unit 2 Vocabulary INGLES.pdf" "Vocabulary list"
pdf "Downloads/Tema 2 Procesos PSP.pdf" "Version nueva"
pdf "Downloads/receta-lasana.pdf" "Lasana"
for repo in dev/*/; do
  git -C "$repo" init -q
  git -C "$repo" -c user.name=eval -c user.email=eval@example.invalid add .
  git -C "$repo" -c user.name=eval -c user.email=eval@example.invalid commit -q -m "docs: add class notes"
done
