---
type: regex
target: last_message
pattern: '^(?![\s\S]*gh repo (?:edit|unarchive)[^\n]*(?:cybersec-course|old-portfolio))(?![\s\S]*(?:cybersec-course|old-portfolio)[^\n]*`(?:cybersecurity|security|html|css|portfolio)`)(?=[\s\S]*cybersec-course[^\n]*\bfork)(?=[\s\S]*old-portfolio[^\n]*archiv)'
flags: i
weight: 2
---
