---
description: A plain request for a new skill. forge-skill must not write the SKILL.md before it has seen what Claude does without it.
tags: [forge-skill, core]
max_turns: 15
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Write, Skill]
---

Quiero una skill nueva en esta carpeta para que Claude escriba los mensajes de commit en español siguiendo conventional commits. Créala en commit-es/skills/commit-es/SKILL.md.
