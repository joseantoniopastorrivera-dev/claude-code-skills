---
name: prepare-application
description: Handles job applications, load it first to apply, answer a form, see which got no reply or note an interview or rejection. Gets the application ready, with the documents folder, the form answers and the web form or email filled in for the user to send, and keeps the tracking of every application. Use it whenever the user asks to apply or sign up for an offer, pastes the questions of its form, asks how their applications are going or which ones have had no reply, or brings news of one (an interview, a rejection) to write down, even if it only takes reading or changing one line. Load it before searching for the files or the mail.
---

# Prepare application

Takes an already analyzed offer up to the last step before sending. The last click is always the user's: this skill never sends an application, not even when the user confirms it or asks for it.

Talk to the user in their own language.

Legacy names: if the folder uses the Spanish names from version 1 (`candidaturas/`, `oferta.md`, `respuestas.md`, `seguimiento.md`), use those instead of the English ones.

## When to use

- The user wants to apply to an offer whose CV and letter are ready, or pastes the questions of its form.
- The user asks how their applications are going, or reports a change in one of them.

**Not for:** deciding whether an offer is worth it (`analyze-job-offer`) or writing the CV or the letter (`tailor-cv-and-cover-letter`).

## Before starting

`applications/<company>-<role>/` must contain `offer.md` and the CV and cover letter PDFs already approved by the user. If anything is missing, use `analyze-job-offer` and `tailor-cv-and-cover-letter` first.

## Steps

1. **Find out how to apply:** a form on the company website, a job portal or email.
2. **Prepare the answers** in `answers.md`: each form question with its answer, taken from the master profile. Open questions ("why do you want to work here?") are written with the same criteria as the cover letter. Anything you do not know (salary expectations, working hours, start date) is asked, not assumed.
3. **Show the summary** to the user: what they are applying for, with which documents and which answers. Wait for their yes.
4. **Fill in without sending**, only after that yes:
   - Web form: open it in the browser, fill in the fields and attach the PDFs. Stop at the submit button.
   - Email: create a draft with the attachments. Do not send it.
5. **Stop and tell the user** it is ready for them to review and press "Send" themselves.
6. **Log a row in `tracking.md`:** date, company, role, link, status (`prepared`, `sent`, `reply`, `interview`, `discarded`) and notes. Move it to `sent` only when the user confirms they have sent it.

## What you never do

- Press submit, sign up, or send an email or message. If the user asks you to send it, say that the last click is theirs, tell them exactly what is left to do and give them the link, so they can finish from another device if the site allows it.
- Type passwords, sign in, create accounts or solve CAPTCHAs: the user does that.
- Accept legal terms or non-essential cookies on their behalf.
- Provide ID numbers, social security number, bank account or date of birth. If the form requires them, stop and let the user enter them.
- Submit applications in bulk or crawl job portals: one offer at a time, chosen by the user.

## Application status

If the user asks how things are going, read `tracking.md` and summarize: how many in each status, which ones have had no reply for more than two weeks, and which are prepared but not sent.

## Verification

- [ ] Every answer comes from the master profile or from the user
- [ ] Nothing was sent; the user knows which fields are left and that the last click is theirs
- [ ] The row in `tracking.md` says `prepared`, or `sent` only because the user said they sent it
