#!/usr/bin/env bash
# A plugin with two skills, each with its own report and archived copy, in a git repository.
set -euo pipefail

mkdir -p study-kit/.claude-plugin study-kit/skills/flashcards study-kit/skills/quiz
cat > study-kit/.claude-plugin/plugin.json <<'JSON'
{
  "name": "study-kit",
  "version": "0.3.0",
  "description": "Flashcards and quizzes from class notes."
}
JSON
for s in flashcards quiz; do
  cat > "study-kit/skills/$s/SKILL.md" <<MD
---
name: $s
description: Builds $s from class notes. Use whenever the user asks for $s.
---

# $s

Build $s from the notes the user points to.
MD
done
report() {  # skill version
  mkdir -p "docs/informes/study-kit/$1/historicos"
  cat > "docs/informes/study-kit/$1/$1.md" <<MD
---
title: $1
author: Alex Rivera
course: Versión $2
date: 20 de noviembre de 2026
---

# Idea

Report of $1.
MD
  cp "docs/informes/study-kit/$1/$1.md" "docs/informes/study-kit/$1/historicos/$1-v${2//./-}.md"
}
report flashcards 0.3.0
report quiz 0.1.0
sed -i 's/course: Versión 0.1.0/course: Versión 0.2.0/' docs/informes/study-kit/quiz/quiz.md
git init -q
git -c user.name=eval -c user.email=eval@example.invalid add .
git -c user.name=eval -c user.email=eval@example.invalid commit -q -m "feat(study-kit): add flashcards and quiz"
