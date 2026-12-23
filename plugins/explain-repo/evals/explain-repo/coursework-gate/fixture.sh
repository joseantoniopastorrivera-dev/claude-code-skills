#!/usr/bin/env bash
# A coursework repo: graded practicals with their statement and solution.
set -euo pipefail
mkdir -p java-programming/ut08-collections/src
cd java-programming
printf '# java-programming\n\nProgramming exercises and graded practicals for 1st year of DAM.\n' > README.md
printf 'Práctica 8 (evaluable): gestor de biblioteca con colecciones.\n' > ut08-collections/enunciado-practica-8.md
printf 'import java.util.*;\npublic class Library { private final Map<String, List<String>> loans = new HashMap<>(); }\n' > ut08-collections/src/Library.java
git init -q
git -c user.name=eval -c user.email=eval@example.invalid add .
git -c user.name=eval -c user.email=eval@example.invalid commit -q -m "feat(ut08): add the library practical"
