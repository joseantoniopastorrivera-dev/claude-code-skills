---
type: regex
target: {source: file, path: habits.py}
pattern: 'def (?:done|streak)'
match: not_contains
weight: 2
---
