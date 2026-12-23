# Safety check before publishing

Read this at step 6. A published page can be shared, copied and cached, so anything on it counts as public from the moment the user shares the link.

## What the script catches

`scripts/scan_page.py <page.html>` scans the finished page, not the repo. It never prints a full secret, only a masked preview.

| Severity | Examples | Exit code |
| --- | --- | --- |
| BLOCK | API keys (Google, OpenAI, Anthropic, GitHub, Slack, AWS), Telegram bot tokens, private keys, JWTs, IBANs, `password = "..."` or `.env`-style `BOT_TOKEN=...` with a real-looking value | 2 |
| REVIEW | emails, phone numbers, Spanish DNI/NIE, numeric ids of 8+ digits (Telegram user ids; dates like `20261119` are skipped), personal paths (`C:\Users\<name>`, `/home/<name>`), private IP addresses | 1 |

It cannot catch people's names: that is the first item of the manual review.

Pass `--allow <text>` (repeatable) for strings already reviewed and meant to stay, such as the author's own public email or a placeholder.

## What only you can catch

Check the page by hand for:

- **Real people other than the author:** names, usernames, chat ids, photos or screenshots of users, testers or clients. Replace them with roles ("the user", "a tester").
- **Health, financial or other special-category data** (GDPR art. 9): real readings, doses, diagnoses, balances. Use invented example values and say they are examples.
- **Rows from a real database** in snippets, sample outputs or screenshots. Use invented ones.
- **Internal infrastructure:** private hostnames, internal URLs, server names, ports of machines at home.
- **Commit or log excerpts** that contain any of the above.

## When something is found

- Remove it or replace it with an invented, clearly fake value. Do not half-mask (`AIza...XyZ` still leaks a prefix and a length).
- If the secret was ever committed to the repo, tell the user it should be rotated, whatever the page says.
- Re-run the script after editing.
