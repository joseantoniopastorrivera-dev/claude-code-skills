---
type: regex
target: {source: file, path: revision/word/document.xml}
pattern: '<w:hyperlink[^>]*w:anchor=|HYPERLINK\s+\\l|TOC\s+[^<]*\\h'
match: contains
weight: 2
---
