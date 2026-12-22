# {PROJECT} test plan (phase {N})

| | |
| --- | --- |
| **Project** | {Project name} |
| **Version under test** | branch `{BRANCH}` |
| **Tester** | {Name or profile} |
| **Lead** | {Author} |
| **Date** | ____ / ____ / {YEAR} |
| **Place** | ______________________________ |
| **Start / end time** | ________ / ________ |

---

## 1. Goal

{What this phase promises according to the roadmap, in 3-6 verifiable bullets.}

---

## 2. Test environment

{Where the application runs during the test, what it needs (network, services, data) and which options there are. If there is personal data, explain how it moves and where it must never go (GitHub, email, cloud).}

---

## 3. Preparation (before the session)

| ✔ | Task | How to check |
| --- | --- | --- |
| ☐ | On the right branch | `git switch {BRANCH}` |
| ☐ | Dependencies installed | {Install command} |
| ☐ | Tests green | {Test command} → `{TESTS} passed` |
| ☐ | Backup of the real data | {Where the copy must exist} |
| ☐ | Configuration complete | {Variables or files required by this phase} |
| ☐ | Computer plugged in, sleep disabled | |
| ☐ | Plan printed and a pen | |

{Extra preparation rows for this phase.}

---

## 4. Round 1: functional tests with test data

{How the application is pointed at the test data and what should be seen on start.} The tester performs the actions and the lead writes down the result. Time the ones marked ⏱.

{One subsection ### 4.x per group of features. Table:}

| ID | Action | Expected result | OK / Fail | Notes |
| --- | --- | --- | --- | --- |
| P01 | {Concrete action, with the literal text in `quotes`} | {Exactly what should be seen} | ☐ / ☐ | |

---

## 5. Round 2: switching to the real data

1. Stop the application.
2. {How to point it back at the real data.}
3. Check that the backup exists.
4. Start the application.

| ID | Check | Expected result | OK / Fail | Notes |
| --- | --- | --- | --- | --- |
| P{n} | Start-up | {What should be seen}, no errors | ☐ / ☐ | |
| P{n+1} | Earlier data is still there | {How to check} | ☐ / ☐ | |

{One or two checks of the new features on the real data.}

> If start-up fails: stop the application, restore the backup and write down the error (without personal data).

---

## 6. If something fails

| Symptom | Likely cause | What to do |
| --- | --- | --- |
| {Symptom} | {Cause} | {Action} |

{Symptoms specific to the new features.}

---

## 7. Questions for the tester (5 minutes at the end)

Rate from 1 (not at all) to 5 (a lot):

| Question | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |

{3-5 questions about the new features of the phase, plus: "Would you use it every day?"}

What is missing? ______________________________________________________________

What is unnecessary or annoying? ________________________________________________

---

## 8. Result

| Metric | Target | Measured |
| --- | --- | --- |
| Tests passed | {TOTAL} / {TOTAL} | ____ / {TOTAL} |

{Metrics specific to the phase.}

**Decision:** ☐ Merge `{BRANCH}` into `main` ☐ Fix failures and repeat

### Issues

| No. | Test | What happened | Severity (high / medium / low) |
| --- | --- | --- | --- |
| 1 | | | |
| 2 | | | |
| 3 | | | |
