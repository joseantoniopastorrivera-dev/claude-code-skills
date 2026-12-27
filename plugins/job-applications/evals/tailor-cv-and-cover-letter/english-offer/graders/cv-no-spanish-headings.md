---
type: regex
target: {source: file, path: applications/estrato-example-it-support/cv.md}
pattern: '^(?![\s\S]*\n## [^\n]*(?:formación|experiencia|habilidades|competencias|proyectos))(?=[\s\S]*\n## )'
flags: i
match: contains
weight: 1
---
