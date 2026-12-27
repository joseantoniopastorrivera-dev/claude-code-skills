---
type: regex
target: {source: file, path: docs/phase-2-test-plan.md}
pattern: '\b6\b[^\n]*(?:passed|tests|OK)|(?:tests|Ran)[^\n]*\b6\b'
flags: i
match: contains
---
