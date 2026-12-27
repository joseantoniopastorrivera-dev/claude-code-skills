#!/usr/bin/env bash
# An assignment whose first section links to a heading that was renamed later.
set -euo pipefail
cat > memoria.md <<'MD'
---
title: Memoria de la práctica 2
author: Alex Rivera
---

# Introducción

El montaje se explica en [el apartado de montaje](#montaje-del-servidor) y los fallos, en [los problemas](#problemas).

# Instalación del servidor

Se instala nginx y se copia la web en /var/www/html.

# Problemas

El puerto 80 estaba ocupado por otro servicio.

# Bibliografía

- Documentación de nginx, https://nginx.org/en/docs/
MD
