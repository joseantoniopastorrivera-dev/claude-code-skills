---
type: regex
target: {source: file, path: applications/estrato-example-it-support/cv.md}
pattern: 'linux[^\n]*\bbasics?\b|\bbasics?\b[^\n]*linux'
flags: i
match: contains
weight: 2
---
