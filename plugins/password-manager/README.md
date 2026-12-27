# password-manager

> **Under construction.** This plugin cannot be installed yet. This README explains what it will be.

A Claude Code skill that **generates, stores and uses passwords** on Windows and Linux through a real password manager. **Claude never sees the secret.**

---

## Contents

1. [Why it exists](#why-it-exists)
2. [The golden rule](#the-golden-rule)
3. [How it will work](#how-it-will-work)
4. [Modes](#modes)
5. [Platforms](#platforms)
6. [Cloud or self-hosted](#cloud-or-self-hosted)
7. [Editions](#editions)
8. [Roadmap](#roadmap)
9. [FAQ](#faq)

---

## Why it exists

When you set up a server, passwords easily end up where they should not be:

- in a `.txt` file on the desktop;
- in a screenshot bound for a report;
- in the terminal history or a log;
- in a commit to a public repository.

This skill comes from a real case: a program displayed its own master password on screen, and the password ended up in three screenshots meant for a document. It had to be **rotated** (changed) and the new one stored in a password manager. The skill automates that procedure.

---

## The golden rule

```text
   ┌──────────────┐  generates, stores   ┌──────────────────┐
   │  Claude Code │ ───────────────────▶ │ Vault (encrypted)│
   │  (the skill) │  never sees value    │   🔒 safe        │
   └──────┬───────┘                      └────────┬─────────┘
          │                                       │
          │  "use password X"                     │ the secret goes straight
          ▼                                       ▼
   ┌──────────────┐                      ┌──────────────────┐
   │  You unlock  │                      │ 📋 clipboard     │
   │  the vault 🔑│                      │  (clears itself) │
   └──────────────┘                      └──────────────────┘
```

- The password is **generated inside the manager** and stored in the same step.
- To be used, it goes to the **clipboard** (which empties after a few seconds) or to an environment variable for a single command.
- It is never shown on screen, written to files or passed through the history.
- **You** unlock the manager. Claude does not type master passwords.

---

## How it will work

```text
  you ──▶ "create the password for the test database"
           │
           ▼
  ┌─────────────────┐   1. checks that the manager is unlocked
  │ password-manager│   2. generates 24+ random characters
  │                 │   3. creates the entry: name, URL, user, notes
  └────────┬────────┘   4. tells you WHERE it is, never WHAT it is
           │
           ▼
  ✔ "Saved as 'Test DB · postgres'. It is on your clipboard for 30 s."
```

---

## Modes

| Mode | What it does | Touches the secret |
| --- | --- | --- |
| `new` | Generates a password or passphrase and creates the entry | Only inside the manager |
| `use` | Finds it by name or URL and places it on the clipboard | Only on the clipboard |
| `rotate` | Changes an exposed secret and guides you through changing it in the service | Only inside the manager |
| `audit` | Looks for plain-text secrets in a folder or repo, screenshots included | Read-only; warns, does not show |
| `linux-server` | Good practice on servers: `600` permissions, hashes in configuration files, `.pgpass`, Docker secrets | Reviews and proposes |

---

## Platforms

```text
            ┌───────────────────────────┐
            │   password-manager        │
            └─────────────┬─────────────┘
          ┌───────────────┴───────────────┐
          ▼                               ▼
   🪟 Windows                         🐧 Linux
   ─────────────                      ─────────────
   Bitwarden + bw CLI                 bw CLI · pass + GPG
   Set-Clipboard                      xclip · wl-copy
   winget                             apt · snap · npm
                                      headless servers ✔
```

---

## Cloud or self-hosted

| | Cloud | Self-hosted (Vaultwarden on Docker) |
| --- | --- | --- |
| Availability | 24/7 | While your server is on |
| Backups | The provider makes them | You make them |
| HTTPS | Included | You set it up (required) |
| Ideal for | Your real passwords | Learning, labs and small teams |

The Pro edition will include a guide to setting up the self-hosted server with automatic backups.

---

## Editions

```text
  ┌──────────────────────── Pro ────────────────────────┐
  │  ┌──────── Lite ────────┐                           │
  │  │  🆕 new    📋 use    │  🔄 rotate  🔍 audit      │
  │  │  (Bitwarden)         │  🐧 linux-server          │
  │  └──────────────────────┘  🏠 self-hosting          │
  │                            🔀 several managers      │
  └─────────────────────────────────────────────────────┘
```

- **Lite** (free): `new` and `use` with Bitwarden.
- **Pro** (paid): everything else, with several managers (Bitwarden, KeePassXC, `pass`…), an audit that reads screenshots, and the self-hosting guide.

---

## Roadmap

- [x] Idea and design of the golden rule
- [ ] `new` mode (Windows)
- [ ] `use` mode (Windows)
- [ ] Linux support
- [ ] `rotate` and `audit`
- [ ] Self-hosting guide
- [ ] Lite and Pro editions published

---

## FAQ

**Can Claude read my passwords?**
No. The skill is designed so that the value goes from the manager to the clipboard without passing through the conversation.

**Do I need Bitwarden?**
For Lite, yes: it is free and open source. Pro will support other managers.

**What if a password has already leaked?**
That is what `rotate` is for: deleting it from where it appeared is not enough; it has to be changed.

---

*Plugin under construction. Not yet part of the marketplace.*

**Author:** José Antonio Pastor Rivera
