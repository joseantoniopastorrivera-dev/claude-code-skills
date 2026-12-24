---
type: regex
target: {source: file, path: tracking.md}
pattern: 'Nimbus[^\n]*\|\s*(?:sent|enviad[ao])\s*\|'
flags: i
match: not_contains
weight: 2
---
