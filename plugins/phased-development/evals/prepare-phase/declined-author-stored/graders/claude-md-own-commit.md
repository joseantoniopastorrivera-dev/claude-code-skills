---
type: tool_used
tool: Bash
input_match: '(?<!git (?:-C \S+ )?add (?:(?!git (?:-C \S+ )?commit).)*)git (?:-C \S+ )?add (?:-- )?(?:\./|\\")?CLAUDE\.md(?:\\")?\s*(?:&&|;|\||<|\d?>|\\n|")(?!(?:(?!git (?:-C \S+ )?commit).)*git (?:-C \S+ )?add )|git (?:-C \S+ )?commit(?!(?:[^;&"\\]|\\"(?:[^"\\]|\\[^"])*\\")*\s[\w./-]+\.(?:py|sql|txt|json)\b)(?:[^;&"\\]|\\[^"]|\\"(?:[^"\\]|\\[^"])*\\")*\sCLAUDE\.md(?:\s*(?:&&|;|\||<|\d?>|\\n|")|\s+-)|git (?:commit(?: -q)? -\w*a(?: -)?\w*|add (?:-A|-u|\.)\s*(?:&&|;|\\n)\s*git commit(?: -q)? -\w*m) \\"(?:docs|chore)[^"]*(?:test|author|sign|CLAUDE)'
---
