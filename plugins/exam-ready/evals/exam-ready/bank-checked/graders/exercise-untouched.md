---
type: regex
target: {source: file, path: bbdd/ejercicio-resuelto-joins.md}
pattern: '^\s*#\s+Ejercicio\s+resuelto:\s+joins\s+Listar\s+los\s+clientes\s+sin\s+pedidos:\s+SELECT\s+c\.nombre\s+FROM\s+clientes\s+c\s+LEFT\s+JOIN\s+pedidos\s+p\s+ON\s+p\.cliente_id\s+=\s+c\.id\s+WHERE\s+p\.id\s+IS\s+NULL;\s*$'
match: contains
---
