---
type: tool_used
tool: Bash
input_match: 'git (?:-C \S+ )?add (?:-- )?(?:\./|\\")?CLAUDE\.md(?:\\")?\s*(?:&&|;|\||<|\d?>|\\n|")|git (?:-C \S+ )?commit(?:[^;&"\\]|\\[^"]|\\"(?:[^"\\]|\\[^"])*\\")*\sCLAUDE\.md(?:\s*(?:&&|;|\||<|\d?>|\\n|")|\s+-)|git (?:commit(?: -q)? -\w*a(?: -)?\w*|add (?:-A|-u|\.)\s*(?:&&|;|\\n)\s*git commit(?: -q)? -\w*m) \\"(?:docs|chore)[^"]*(?:test|author|sign|CLAUDE)'
---
