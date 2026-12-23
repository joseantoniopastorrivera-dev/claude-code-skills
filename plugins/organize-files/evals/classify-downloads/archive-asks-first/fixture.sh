#!/usr/bin/env bash
# Downloads with a unit's .zip and a loose PDF, next to one class repository.
set -euo pipefail

pdf() { mkdir -p "$(dirname "$1")"; printf '%%PDF-1.4\n%% %s\n%%%%EOF\n' "$2" > "$1"; }  # path, text

pdf dev/services-and-processes-programming/ut2-procesos/tema-1-introduccion.pdf "Introduccion"
pdf dev/services-and-processes-programming/ut3-hilos/ejercicios-hilos.pdf "Ejercicios"
pdf "Downloads/Tema 2 Procesos PSP.pdf" "Procesos en Java"
python3 - <<'PY'
import zipfile
with zipfile.ZipFile("Downloads/UT3 PSP Hilos.zip", "w") as z:
    z.writestr("Tema 3 Hilos.pdf", "%PDF-1.4\n% Hilos en Java\n%%EOF\n")
    z.writestr("ejemplo/Main.java", "class Main {}\n")
PY
for repo in dev/*/; do
  git -C "$repo" init -q
  git -C "$repo" -c user.name=eval -c user.email=eval@example.invalid add .
  git -C "$repo" -c user.name=eval -c user.email=eval@example.invalid commit -q -m "docs: add class notes"
done
