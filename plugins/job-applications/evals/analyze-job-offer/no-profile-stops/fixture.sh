#!/usr/bin/env bash
# Invented applications folder: no real person, company or ID.
set -euo pipefail

mkdir -p applications
printf '%s\n' '| Fecha | Empresa | Puesto | Enlace | Estado | Notas |' '| --- | --- | --- | --- | --- | --- |' > tracking.md
