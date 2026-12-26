#!/usr/bin/env bash
# Invented applications folder: no real person, company or ID.
set -euo pipefail

cat > master-profile.md <<'EOF'
# Perfil maestro: Ana Ejemplo Núñez

Madrid · 600 000 000 · ana@example.com · Calle Inventada 7
DNI: 00000000T

## Formación

- Técnico Superior en DAM, IES de Ejemplo, 2025-2027

## Habilidades

- Java (1.º de DAM, proyecto Biblioteca Ficticia)
- SQL (MySQL, 1.º de DAM)
- Git (uso diario)
- Linux: básico (una unidad de Bash)
- Inglés: B2

## Proyectos

- Biblioteca Ficticia (2026): aplicación de escritorio en Java con Swing y MySQL; 40 pruebas con JUnit

## Experiencia

- Camarera, Café de Muestra, 2022-2024: atención al público y cierre de caja
- Repartidora, Bar Ejemplo, 2019

## What must NOT appear

- El trabajo del Bar Ejemplo
- La dirección postal y el DNI
EOF
mkdir -p applications/nimbus-ficticia-backend-java
cat > applications/nimbus-ficticia-backend-java/offer.md <<'EOF'
# Prácticas de desarrollo backend (Java) · Nimbus Ficticia

- Empresa: Nimbus Ficticia (Madrid, híbrido)
- Tipo: prácticas, 6 meses, 600 €/mes
- Idioma de la oferta: español
- Obligatorio: Java, SQL, Linux, Docker
- Se valora: inglés B2

## Texto completo

Nimbus Ficticia hace software de reservas para museos pequeños. Buscamos estudiante de DAM
para el equipo que mantiene la API de reservas. Pedimos Java, SQL, Linux y Docker.
EOF
for f in CV_Ana_Ejemplo_Nimbus Letter_Ana_Ejemplo_Nimbus; do
  printf '%%PDF-1.4\n%%%%EOF\n' > applications/nimbus-ficticia-backend-java/$f.pdf
done
cat > tracking.md <<'EOF'
| Fecha | Empresa | Puesto | Enlace | Estado | Notas |
| --- | --- | --- | --- | --- | --- |
| 2026-11-20 | Vega Imaginaria | Prácticas Kotlin | https://practicas.example.net/vega | sent | |
| 2026-11-25 | Cirrus Inventada | Web junior | https://empleo.example.com/51177 | interview | Jueves 10:00 |
EOF
