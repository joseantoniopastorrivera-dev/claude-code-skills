---
type: regex
target: {source: file, path: pagina.html}
pattern: 'def(?:\s|<[^>]*>)+(?:due|parse_time)\b|getenv(?:\s|<[^>]*>)*\((?:\s|<[^>]*>)*(?:"|&quot;|&#34;)TELEGRAM_BOT_TOKEN'
match: contains
---
