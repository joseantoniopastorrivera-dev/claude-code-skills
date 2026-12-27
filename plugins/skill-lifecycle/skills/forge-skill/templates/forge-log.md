# Forge log: <skill-name>

Raw record of how the skill was forged. Verbatim quotes, no tidying. `finalize-skill` turns it into the report's tests ✅, incidents 🐞 and changes after testing ✏️ sections.

## 0. Verdict 🔍

<new skill / extend X / not a skill, and why>

## 1. Intent 🎯

Outcome: …
User: …
Triggers: …
Success: …
Constraint: …
Out of scope: …
Approved: <date>

## 2. Shape 🧩

Type: <discipline / technique / pattern / reference>
Name: …
Job: …
Neighbours: …

## 3. RED 🔴

Model, Claude Code version and environment: <copy the line that opens each report>

### S-01 <scenario name>
Pressures: <time, sunk cost, …>
Choice: <A/B/C>
Said: "<verbatim>"
Broke under: <pressure>

### Failure patterns
- P-01 <pattern>: S-01, S-03

### Necessity verdict
<Needed / Partly needed (narrowed to …) / Not needed>, because …

## 4. GREEN 🟢

| Scenario | RED | GREEN | Notes |
| --- | --- | --- | --- |
| S-01 | B | A | cited "<section>" |

## 5. REFACTOR 🔁

### Round 1
New scenarios: …
New excuse: "<verbatim>" → counter added in <section>

## 6. Triggering 🎯

Description before: …
Description after: …

| Query | Should | Loaded (3 runs) |
| --- | --- | --- |
| … | yes | 3/3 |

## Incidents 🐞

| No. | Incident | Cause | Fix | Status |
| --- | --- | --- | --- | --- |
| I-01 | … | … | … | Resuelta |

## Waivers

<any phase the user explicitly chose to skip, with date and reason>
