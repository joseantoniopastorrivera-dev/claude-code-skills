# optimize-computer

> **Under construction.** This plugin cannot be installed yet. This README explains what it will be.

A Claude Code plugin that helps you **recover space and keep a computer tidy**. It first looks without touching anything, shows figures and proposes a plan; it acts only with your permission and in a way that can be undone.

---

## Contents

1. [Why it exists](#why-it-exists)
2. [How it works (always the same way)](#how-it-works-always-the-same-way)
3. [The six skills](#the-six-skills)
4. [Sample report](#sample-report)
5. [What it will never do](#what-it-will-never-do)
6. [Platforms](#platforms)
7. [Editions](#editions)
8. [Roadmap](#roadmap)
9. [FAQ](#faq)

---

## Why it exists

One day the system disk is down to **67 MB free** and there is no way to tell what filled it. The usual tools show you huge folders, but they do not tell you:

- **what** each thing is;
- whether it **can be touched** without breaking anything;
- whether **moving** it is better than deleting it;
- how to stop it from **happening again**.

This plugin answers those questions and proposes a plan.

---

## How it works (always the same way)

```text
  ① 👀 Read-only             ② 📊 Report with figures
  ┌──────────────────┐       ┌──────────────────────┐
  │ scans and changes│ ───▶  │ what it is, its size,│
  │ nothing          │       │ if it can be touched │
  └──────────────────┘       └──────────┬───────────┘
                                        │
  ④ 🛟 Acts with a net        ③ ✅ Plan in blocks
  ┌──────────────────┐       ┌──────────▼───────────┐
  │ Recycle Bin or   │ ◀───  │ you approve each     │
  │ quarantine + log │       │ block, one by one    │
  │ to undo it ↩️     │       └──────────────────────┘
  └──────────────────┘
```

---

## The six skills

| Skill | What it does |
| --- | --- |
| `analyze-space` | Lists the files and folders that take up the most space and explains what each one is. Tells **apparent** size from **real** size on disk. |
| `find-duplicates` | Finds exact copies by comparing content (hash) and proposes which one to keep. |
| `suggest-names` | Detects confusing names (`document (1).pdf`, `final_v2_DEFINITIVE`) and proposes a new one based on the content. |
| `suggest-formats` | Proposes formats that take up less space (WAV → FLAC, BMP → PNG…) and warns which ones lose quality. |
| `periodic-cleanup` | Sets up a scheduled cleanup of temporary files and caches that runs **without Claude** (it spends no tokens). |
| `review-programs` | Lists programs with their size and last use, uninstalls them with their official uninstaller and looks for leftovers. |

```text
                    ┌──────────────────────┐
                    │  📊 analyze-space     │  ◀── start here
                    └──────────┬───────────┘
        ┌──────────────┬───────┴──────┬──────────────┐
        ▼              ▼              ▼              ▼
  👯 duplicates   🏷️ names       🗜️ formats     📦 programs
        └──────────────┴───────┬──────┴──────────────┘
                               ▼
                    🗓️ periodic-cleanup
                     (so it stays clean)
```

---

## Sample report

```text
  Disk C:  ██████████████████████████████████████░  99.9% full

  Top folders                         Size     Can it be touched?
  ─────────────────────────────────── ──────── ──────────────────
  📁 dev\…\node_modules (x14)         18.2 GB  ✅ regenerates
  🎮 userdata.img                     512 GB*  ⚠️ *apparent: 4 GB real
  🗂️  Downloads (untouched for 1 year) 9.7 GB  🤔 review
  💤 hiberfil.sys                      6.4 GB  ⚙️ Windows setting

  Proposal: move dev\ to another disk with a junction → +31 GB
```

*Sample figures.*

---

## What it will never do

- Delete directly: it always uses the Recycle Bin or quarantine, with a log to undo.
- Touch system files, credentials, `.env` files or tokens.
- "Clean the registry" on Windows: it risks a lot for almost nothing.
- Lower the quality of photos, audio or video in bulk without a prior test that you see.
- Move a folder without first checking that no program depends on that path.

---

## Platforms

- **Windows**: first.
- **Linux** and **macOS**: under study (paths, caches and the task scheduler differ).

---

## Editions

```text
  ┌──────────────────────── Pro ─────────────────────────┐
  │  ┌──────── Lite ─────────┐                           │
  │  │ 📊 analyze-space      │  👯 duplicates  🏷️ names   │
  │  │ (read-only report)    │  🗜️ formats    📦 programs │
  │  │                       │  🗓️ periodic cleanup      │
  │  └───────────────────────┘  ↩️ undo                   │
  └──────────────────────────────────────────────────────┘
```

- **Lite** (free): the read-only report.
- **Pro** (paid): all six skills, with quarantine and undo.

---

## Roadmap

- [x] Idea and common rules
- [ ] `analyze-space`
- [ ] `find-duplicates`
- [ ] `suggest-names`
- [ ] `suggest-formats`
- [ ] `periodic-cleanup`
- [ ] `review-programs`
- [ ] Lite and Pro editions published

---

## FAQ

**Does it delete things without asking?**
Never. Everything goes through a plan that you approve block by block, and whatever is removed goes to the Recycle Bin or to quarantine.

**Why does it not clean every day?**
Caches exist to make everything faster: if you delete them every day, they soon fill up again. Every week or every month is reasonable, and also when free disk space drops below a threshold.

**Does it replace Windows Storage Sense?**
No: it configures it and adds only what Storage Sense does not cover.

---

*Plugin under construction. Not yet part of the marketplace.*

**Author:** José Antonio Pastor Rivera
