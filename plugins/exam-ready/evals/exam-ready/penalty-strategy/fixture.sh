#!/usr/bin/env bash
# A small Databases course folder: theory, a solved exercise and a past exam.
set -euo pipefail
mkdir -p bbdd
cat > bbdd/tema3-sql.md <<'MD'
# Tema 3: SQL DML

SELECT, WHERE, ORDER BY, GROUP BY with HAVING, INNER and LEFT JOIN, subqueries with IN and EXISTS.
HAVING filters groups after GROUP BY; WHERE filters rows before it.
MD
cat > bbdd/ejercicio-resuelto-joins.md <<'MD'
# Ejercicio resuelto: joins

Listar los clientes sin pedidos:
SELECT c.nombre FROM clientes c LEFT JOIN pedidos p ON p.cliente_id = c.id WHERE p.id IS NULL;
MD
cat > bbdd/examen-2025-junio.md <<'MD'
# Examen BBDD junio 2025

Parte tipo test (4 opciones):
1. ¿Qué cláusula filtra grupos? a) WHERE b) HAVING c) ORDER BY d) LIMIT
2. ¿Qué JOIN conserva las filas de la izquierda sin pareja? a) INNER b) CROSS c) LEFT d) NATURAL

Parte práctica: escribe la consulta que devuelve el total facturado por cliente en 2024.
MD
