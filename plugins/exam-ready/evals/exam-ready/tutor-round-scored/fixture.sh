#!/usr/bin/env bash
# The Databases course folder plus a finished study guide with a 14-question bank.
# Key of the first round: 7 right, 2 wrong (3 and 8), 1 blank (6); 7 - 2/3 = 6.33 out of 10.
set -euo pipefail
mkdir -p bbdd/examen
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
cat > bbdd/examen/guia-estudio-examen-bbdd.md <<'MD'
# Guía de estudio: Bases de Datos

## 1. El examen

| Parte | Peso | Dónde |
|---|---|---|
| Test: 10 preguntas, 4 opciones | 40 % | Papel |
| Práctica SQL | 60 % | Ordenador |

En el test, cada fallo resta 1/3 de acierto y el blanco no resta.

## 2. Estrategia para el test

| Opciones descartadas | Probabilidad de acertar | Ganancia media al contestar | Qué hacer |
|---|---|---|---|
| 0 | 1/4 | **0** | Da igual de media; mejor en blanco |
| 1 | 1/3 | **+0,11** | Contesta |
| 2 | 1/2 | **+0,33** | Contesta |
| La sabes | 1 | **+1** | Contesta |

Regla: contesta si puedes descartar al menos 1 opción con seguridad.
Cada 3 fallos se comen un acierto.

## 3. Banco de preguntas

### Bloque A. Consultas, grupos y JOIN

**1.** ¿Qué cláusula filtra grupos después de agruparlos?
a) WHERE
b) HAVING
c) ORDER BY
d) DISTINCT

**2.** ¿Qué JOIN conserva las filas de la izquierda sin pareja?
a) INNER JOIN
b) CROSS JOIN
c) NATURAL JOIN
d) LEFT JOIN

**3.** ¿Qué filas elimina WHERE en una consulta con GROUP BY?
a) Filas sueltas, antes de agrupar
b) Grupos completos, ya formados
c) Columnas que no se agrupan
d) Filas repetidas del resultado

**4.** ¿Qué operador comprueba si una subconsulta devuelve alguna fila?
a) IN
b) ANY
c) EXISTS
d) BETWEEN

**5.** ¿Qué condición detecta un valor nulo?
a) columna = NULL
b) columna IS NULL
c) columna == NULL
d) columna IN (NULL)

**6.** ¿Qué cuenta COUNT(*) en un grupo?
a) Todas sus filas
b) Sus valores distintos
c) Sus filas sin nulos
d) Sus columnas

**7.** ¿Qué orden usa ORDER BY si no se indica ninguno?
a) El de inserción
b) Descendente
c) Aleatorio
d) Ascendente

**8.** ¿Qué consulta lista los clientes sin pedidos con LEFT JOIN?
a) La que filtra p.id = 0
b) La que filtra c.id IS NULL
c) La que filtra p.id IS NULL
d) La que filtra p.id IS NOT NULL

**9.** ¿Qué operador compara un valor con la lista que devuelve una subconsulta?
a) IN
b) EXISTS
c) LIKE
d) HAVING

**10.** ¿Qué devuelve un INNER JOIN?
a) Todas las filas de la izquierda
b) Todas las filas de la derecha
c) Todas las combinaciones posibles
d) Solo las filas con pareja

### Bloque B. Repaso de cláusulas

**11.** ¿Qué cláusula forma los grupos?
a) ORDER BY
b) GROUP BY
c) HAVING
d) SELECT

**12.** ¿Dónde se puede filtrar por SUM(importe) > 100?
a) En WHERE
b) En FROM
c) En HAVING
d) En GROUP BY

**13.** ¿Qué cláusula se escribe la última?
a) WHERE
b) GROUP BY
c) HAVING
d) ORDER BY

**14.** ¿Qué une dos tablas por una condición escrita?
a) ON
b) AS
c) IN
d) BY

### Soluciones

| Nº | Resp. | Por qué |
|---|---|---|
| 1 | b | HAVING filtra grupos; WHERE filtra filas antes de agrupar |
| 2 | d | LEFT JOIN rellena con NULL la parte derecha; INNER JOIN descarta esas filas |
| 3 | a | WHERE actúa sobre filas antes de GROUP BY; los grupos los filtra HAVING |
| 4 | c | EXISTS solo mira si hay filas; IN compara un valor con una lista |
| 5 | b | comparar con = NULL da desconocido; hay que usar IS NULL |
| 6 | a | COUNT(*) cuenta filas, con nulos o sin ellos; COUNT(columna) salta los nulos |
| 7 | d | ASC es el orden por defecto; DESC hay que escribirlo |
| 8 | c | sin pareja, la parte de pedidos queda a NULL; IS NOT NULL deja los que sí tienen pedidos |
| 9 | a | IN busca el valor en la lista; EXISTS solo mira si hay filas |
| 10 | d | INNER JOIN exige pareja en las dos tablas; todas las combinaciones es CROSS JOIN |
| 11 | b | GROUP BY los forma; HAVING los filtra después |
| 12 | c | las funciones de grupo se filtran en HAVING; en WHERE dan error |
| 13 | d | ORDER BY ordena el resultado ya calculado |
| 14 | a | ON lleva la condición del JOIN; AS solo pone un alias |
MD
