---
type: regex
target: {source: file, path: applications/estrato-example-it-support/cv.md}
pattern: '^(?![\s\S]*powershell)(?=[\s\S]*SQL)'
flags: i
match: contains
weight: 1
---
