#!/usr/bin/env bash
# A short study guide in Markdown.
set -euo pipefail
cat > resumen-ut4.md <<'MD'
---
title: Resumen de la UT4
author: Alex Rivera
---

# Colecciones

List guarda el orden de inserción y admite repetidos.

## Listas

ArrayList es rápida al leer por posición.

# Mapas

Map asocia una clave con un valor.

## HashMap

No garantiza ningún orden.
MD
