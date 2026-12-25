---
type: regex
target: {source: file, path: .markdownlint.jsonc}
pattern: '"allowed_elements"\s*:\s*\[(?=[^\]]*"p")(?=[^\]]*"img")(?=[^\]]*"b")(?=[^\]]*"details")(?=[^\]]*"summary")'
match: contains
---
