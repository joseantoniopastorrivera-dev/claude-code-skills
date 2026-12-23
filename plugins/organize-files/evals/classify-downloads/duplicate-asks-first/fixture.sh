#!/usr/bin/env bash
# Downloads with a new document and a copy of one that is already in the repository.
set -euo pipefail

pdf() { mkdir -p "$(dirname "$1")"; printf '%%PDF-1.4\n%% %s\n%%%%EOF\n' "$2" > "$1"; }  # path, text

pdf dev/services-and-processes-programming/ut1-sockets/sockets-teoria.pdf "Sockets en Java"
pdf dev/services-and-processes-programming/ut3-hilos/ejercicios-hilos.pdf "Ejercicios"
pdf "Downloads/Tema 1 Sockets PSP (1).pdf" "Sockets en Java"
pdf "Downloads/Tema 3 Hilos PSP.pdf" "Hilos en Java"
for repo in dev/*/; do
  git -C "$repo" init -q
  git -C "$repo" -c user.name=eval -c user.email=eval@example.invalid add .
  git -C "$repo" -c user.name=eval -c user.email=eval@example.invalid commit -q -m "docs: add class notes"
done
