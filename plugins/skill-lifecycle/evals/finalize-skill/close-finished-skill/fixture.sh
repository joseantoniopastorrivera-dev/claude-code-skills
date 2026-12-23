#!/usr/bin/env bash
# A small finished plugin with one skill, in a git repository with one commit.
set -euo pipefail

mkdir -p commit-es/.claude-plugin commit-es/skills/commit-es
cat > commit-es/.claude-plugin/plugin.json <<'JSON'
{
  "name": "commit-es",
  "version": "0.1.0",
  "description": "Writes commit messages in Spanish following Conventional Commits."
}
JSON
cat > commit-es/skills/commit-es/SKILL.md <<'MD'
---
name: commit-es
description: Writes commit messages in Spanish following Conventional Commits. Use whenever the user asks for a commit message in Spanish.
---

# Commit messages in Spanish

Write the commit title in Spanish, in the imperative, as `type(scope): summary`.

## When to use

- The user asks for a commit message in Spanish.

## Verification

- [ ] Title in Spanish, imperative, Conventional Commits type.
MD
git init -q
git -c user.name=eval -c user.email=eval@example.invalid add .
git -c user.name=eval -c user.email=eval@example.invalid commit -q -m "feat(commit-es): add the skill"
