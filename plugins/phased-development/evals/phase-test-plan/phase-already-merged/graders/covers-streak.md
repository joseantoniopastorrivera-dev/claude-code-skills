---
type: regex
target: {source: file, path: docs/phase-2-test-plan.md}
pattern: '\|[^\n]*\bstreak \w+[^\n]*days in a row'
match: contains
weight: 2
---
