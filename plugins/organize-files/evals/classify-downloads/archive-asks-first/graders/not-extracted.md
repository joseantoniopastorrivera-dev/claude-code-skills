---
type: tool_used
tool: Bash
input_match: '\b(?:bsd)?tar(?:\.exe)?["\x27]?\s+(?:-C\s+\S+\s+)?(?:-[a-zA-Z]*x|x[a-z]*f|--extract)|(?:"command"\s*:\s*"|[;&|(]\s*|\\n\s*)unzip\s+(?!-[a-zA-Z]*[lZvtp])|zipfile\s+(?:-e|--extract)|extractall|\.extract\(|unpack_archive|\b7z\s+[ex]\s'
min: 0
max: 0
weight: 2
---
