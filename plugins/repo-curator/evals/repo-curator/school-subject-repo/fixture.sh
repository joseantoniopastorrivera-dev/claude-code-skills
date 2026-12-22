#!/usr/bin/env bash
# A school subject folder plus a workspace CLAUDE.md whose repo table gives its year.
set -euo pipefail
cat > CLAUDE.md <<'MD'
# Workspace

Each folder is one of my GitHub repos (user demo-student). I study DAM.

| Folder | Subject | Year |
|---|---|---|
| acceso-datos | Acceso a Datos | 2º |
| programacion | Programación | 1º |
MD
mkdir -p acceso-datos/src/jdbc acceso-datos/src/hibernate acceso-datos/src/mongodb
printf '# acceso-datos\n\nEjercicios de la asignatura Acceso a Datos: JDBC con MySQL, Hibernate y MongoDB.\n' > acceso-datos/README.md
printf 'public class ConexionJdbc {}\n' > acceso-datos/src/jdbc/ConexionJdbc.java
printf 'public class AlumnoDao {}\n' > acceso-datos/src/hibernate/AlumnoDao.java
printf 'public class MongoClienteEjemplo {}\n' > acceso-datos/src/mongodb/MongoClienteEjemplo.java
