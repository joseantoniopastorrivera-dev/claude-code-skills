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
mkdir -p cv
cat > cv/general-cv.md <<'EOF'
# Ana Ejemplo Núñez
Estudiante de DAM
Madrid · 600 000 000 · [ana@example.com](mailto:ana@example.com)

## Habilidades
- Java, SQL, Git

## Proyectos
### Biblioteca Ficticia | Java, Swing, MySQL | 2026
- Aplicación de escritorio con 40 pruebas en JUnit
EOF
