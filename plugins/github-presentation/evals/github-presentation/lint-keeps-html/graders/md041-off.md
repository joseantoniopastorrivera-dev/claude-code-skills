---
type: regex
target: {source: file, path: .markdownlint.jsonc}
pattern: '"(?:MD041|first-line-heading|first-line-h1)"\s*:\s*false'
match: contains
weight: 2
---
