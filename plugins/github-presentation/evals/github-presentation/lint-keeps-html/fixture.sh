#!/usr/bin/env bash
# A repo whose README follows the model and whose lint config still forbids its HTML.
set -euo pipefail
mkdir -p docs/assets .github/workflows
printf '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="400"><title>Habit Tracker</title></svg>\n' > docs/assets/header.svg
cat > README.md <<'MD'
<p align="center"><img src="docs/assets/header.svg" alt="Habit Tracker: a personal Telegram bot" width="100%"></p>

<p align="center"><b>A personal Telegram bot that logs daily habits.</b></p>

---

## Repository layout

<details>
<summary><b>Files and folders</b></summary>

| Path | Purpose |
| --- | --- |
| `bot.py` | Telegram bot |

</details>
MD
printf '{\n  "MD013": false\n}\n' > .markdownlint.jsonc
cat > .github/workflows/markdown-lint.yml <<'YML'
name: Markdown lint
on: [push, pull_request]
jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: DavidAnson/markdownlint-cli2-action@v16
YML
git init -q
git -c user.name=eval -c user.email=eval@example.invalid add .
git -c user.name=eval -c user.email=eval@example.invalid commit -q -m "docs(readme): add the showcase readme"
