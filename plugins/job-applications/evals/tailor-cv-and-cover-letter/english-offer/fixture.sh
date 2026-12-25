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
mkdir -p applications/estrato-example-it-support
cat > applications/estrato-example-it-support/offer.md <<'EOF'
# Junior IT Support Technician · Estrato Example

- Company: Estrato Example Ltd (remote, Spain)
- Type: internship, 4 months
- Language of the offer: English
- Required: Linux administration, SQL, good written English
- Nice to have: PowerShell

## Full text

Estrato Example runs the service desk of twelve public libraries. We are looking for a trainee
who can handle Linux administration and SQL queries, and who writes good English.
EOF
