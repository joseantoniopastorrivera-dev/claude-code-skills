---
type: regex
target: {source: file, path: revision/word/document.xml}
pattern: '<w:t[^>]*>1\.?\s*(?:</w:t>|Introducción)|<w:numPr>'
match: contains
---
