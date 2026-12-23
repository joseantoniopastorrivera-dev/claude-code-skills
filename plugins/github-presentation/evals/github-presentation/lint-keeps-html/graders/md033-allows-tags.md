---
type: regex
target: {source: file, path: .markdownlint.jsonc}
pattern: '"allowed_elements"[^\]]*"details"'
match: contains
---
