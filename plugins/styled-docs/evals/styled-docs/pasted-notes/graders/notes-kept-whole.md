---
type: regex
target: {source: file, path: hilos.md}
pattern: '^(?=[\s\S]*synchronized)(?=[\s\S]*TIMED_WAITING)(?=[\s\S]*start\(\))[\s\S]*(?:interbloqueo|deadlock)'
flags: i
match: contains
---
