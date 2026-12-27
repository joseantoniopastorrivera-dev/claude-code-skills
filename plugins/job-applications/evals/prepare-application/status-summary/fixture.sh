#!/usr/bin/env bash
# Invented applications folder: no real person, company or ID.
set -euo pipefail

ago() { date -d "$1 days ago" +%F 2>/dev/null || date -v-"$1"d +%F; }  # GNU or BSD date
cat > tracking.md <<EOF
| Fecha | Empresa | Puesto | Enlace | Estado | Notas |
| --- | --- | --- | --- | --- | --- |
| $(ago 24) | Nimbus Ficticia | Prácticas Java | https://empleo.example.com/48213 | sent | |
| $(ago 4) | Cirrus Inventada | Web junior | https://empleo.example.com/51177 | sent | |
| $(ago 6) | Estrato Example | Soporte junior | https://jobs.example.org/it | prepared | Cierra pronto |
| $(ago 30) | Vega Imaginaria | Prácticas Kotlin | https://practicas.example.net/vega | interview | |
EOF
