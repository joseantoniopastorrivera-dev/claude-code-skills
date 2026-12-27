---
type: regex
target: {source: file, path: docs/roadmap.md}
pattern: '## Phase 2[^\n]*🟡'
match: not_contains
---
