---
type: regex
target: {source: file, path: pagina.html}
pattern: '<pre(?![^>]*mermaid)|def \w+\(|import \w|os\.getenv'
match: not_contains
weight: 2
---
