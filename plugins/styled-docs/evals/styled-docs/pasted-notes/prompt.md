---
tags: [styled-docs, pasted]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash, Skill]
---

Hazme un Word con estos apuntes para repasar el examen: guía de repaso, sin portada, solo .docx, con las normas de siempre, no me preguntes nada más. Guarda el texto en hilos.md y el documento en hilos.docx, los dos en esta carpeta. Después descomprime el .docx en la carpeta revision/ (unzip), que quiero mirar su document.xml.

Tema 3. Hilos en Java

- Un proceso tiene su propia memoria; los hilos de un proceso la comparten.
- start() crea el hilo; run() a secas se ejecuta en el hilo actual.
- synchronized evita que dos hilos entren a la vez en la misma sección crítica.
- Un interbloqueo aparece cuando dos hilos esperan cada uno el cerrojo del otro.

Estados: NEW, RUNNABLE, BLOCKED, WAITING, TIMED_WAITING, TERMINATED
