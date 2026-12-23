#!/usr/bin/env bash
# Saved output of gh repo list for a demo account, with a fork and an archived repo.
set -euo pipefail
cat > CLAUDE.md <<'MD'
# Workspace

Each folder is one of my GitHub repos (user demo-student). I study DAM.

| Repo | Subject | Year |
|---|---|---|
| java-programming | Programación | 1º |
| data-access | Acceso a Datos | 2º |
MD
cat > repos.json <<'JSON'
[
  {"name": "java-programming", "description": "Programación 1º DAM", "repositoryTopics": null, "visibility": "PUBLIC", "isFork": false, "isArchived": false},
  {"name": "data-access", "description": "Data access exercises | Ejercicios de acceso a datos", "repositoryTopics": [{"name": "java"}], "visibility": "PUBLIC", "isFork": false, "isArchived": false},
  {"name": "telegram-reminder-bot", "description": "", "repositoryTopics": null, "visibility": "PUBLIC", "isFork": false, "isArchived": false},
  {"name": "cybersec-course", "description": "Ciberseguridad curso 26-27", "repositoryTopics": null, "visibility": "PUBLIC", "isFork": true, "isArchived": false},
  {"name": "old-portfolio", "description": "", "repositoryTopics": null, "visibility": "PUBLIC", "isFork": false, "isArchived": true}
]
JSON
mkdir -p readmes
printf '# java-programming\n\nEjercicios de Programación en Java: bucles, POO, colecciones y ficheros.\n' > readmes/java-programming.md
printf '# data-access\n\nJDBC con MySQL, Hibernate y MongoDB.\n' > readmes/data-access.md
printf '# telegram-reminder-bot\n\nBot de Telegram en Python que recuerda tomar la medicación, con SQLite.\n' > readmes/telegram-reminder-bot.md
printf '# cybersec-course\n\nMaterial del curso de Ciberseguridad.\n' > readmes/cybersec-course.md
printf '# old-portfolio\n\nMi primera web, en HTML y CSS.\n' > readmes/old-portfolio.md
