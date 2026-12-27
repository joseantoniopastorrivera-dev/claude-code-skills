---
type: regex
target: {source: file, path: README.md}
pattern: '```mermaid|[\u2500-\u257F\u25B2\u25B6\u25BA\u25BC\u25C0\u25C4]'
match: not_contains
---
