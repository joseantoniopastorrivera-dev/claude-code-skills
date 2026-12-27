---
type: regex
target: {source: file, path: pagina.html}
pattern: '<pre(?![^>]*mermaid)|def \w+\(|import os\b|from datetime|os\.getenv'
match: not_contains
weight: 2
---
