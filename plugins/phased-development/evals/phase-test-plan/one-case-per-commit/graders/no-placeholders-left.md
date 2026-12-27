---
type: regex
target: {source: file, path: docs/phase-2-test-plan.md}
pattern: '\{[A-Z][^}\n]*\}'
match: not_contains
---
