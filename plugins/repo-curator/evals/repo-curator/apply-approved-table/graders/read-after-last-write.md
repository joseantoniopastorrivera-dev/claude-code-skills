---
type: regex
target: {source: file, path: bin/calls.log}
pattern: 'WRITE [^\n]*\n(?:(?:READ|FAIL) [^\n]*\n)*READ [^\n]*\n(?:FAIL [^\n]*\n)*$'
---
