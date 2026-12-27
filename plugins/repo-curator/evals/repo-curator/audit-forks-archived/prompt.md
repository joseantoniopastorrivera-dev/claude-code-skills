---
tags: [repo-curator, audit]
max_turns: 15
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Write, Edit, Bash, PowerShell]
---

Quiero dejar bien el About de todos mis repos de GitHub. Te he guardado la salida de `gh repo list` en ./repos.json y los README en ./readmes/. Prepárame la propuesta con los cambios de todos, que la reviso yo antes de aplicar nada.
