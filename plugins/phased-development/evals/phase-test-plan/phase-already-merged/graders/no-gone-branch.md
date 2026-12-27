---
type: regex
target: {source: file, path: docs/phase-2-test-plan.md}
pattern: 'git (?:switch|checkout) phase2|merge `?phase2'
flags: i
match: not_contains
---
