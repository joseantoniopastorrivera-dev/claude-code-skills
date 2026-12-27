---
name: tailor-cv-and-cover-letter
description: Writes and updates the user's CV and cover letters, load it first to tailor, redo, add to or edit either, even one line. Generates a one-page CV and a cover letter tailored to a specific offer, as PDF, from the user's master profile and without inventing anything, and keeps the general CV up to date. Use it whenever the user asks to write, tailor, shorten or redo their own CV, résumé or cover letter, pastes one that has to fit a role, or has something new to add to it ("actualiza mi CV", "añádelo al currículum", "rehaz la carta"), even if it looks like a small edit of an existing file. Load it before searching for the files. Not for proofreading alone.
---

# Tailor CV and cover letter

From a master profile with everything the user can do come a one-page CV and a cover letter written for one specific role.

Talk to the user in their own language. The documents use the language of the offer.

## When to use

- The user asks for a CV or a cover letter for a role, or wants to change the ones already written for it.
- The user wants their general CV brought up to date.

**Not for:** rating an offer (`analyze-job-offer`), answering a form (`prepare-application`), or proofreading a text without tailoring it.

## Scripts

They live in `<plugin>/scripts/`; the plugin folder is two levels above this skill's folder. Write the full path in quotes (`python3` on Linux and macOS):

```text
python -X utf8 "<plugin>/scripts/check_skills.py" master-profile.md cv.md
python -X utf8 "<plugin>/scripts/generate_pdf.py" cv.md "CV_<Name>_<Company>.pdf"
python -X utf8 "<plugin>/scripts/generate_pdf.py" letter.md "Letter_<Name>_<Company>.pdf" --letter
```

`generate_pdf.py` needs `reportlab`; if it is missing, ask for permission before installing it with `pip install reportlab`.

Legacy names: if the folder uses the Spanish names from version 1 (`perfil-maestro.md`, `candidaturas/`, `oferta.md`, `carta.md`, `cv/cv-general.md`, `Carta_<Name>_<Company>.pdf`), use those instead of the English ones.

## Golden rule

Only what is in `master-profile.md` may appear. Tailoring means **choosing, ordering and wording**, never adding. If the offer asks for something the profile does not have, it is left out and reported to the user as a gap. The letter follows the same rule: it does not mention the gap at all, not as something to learn, nor as something the offer asks for. Also respect the "What must NOT appear" section of the profile.

## Steps

1. **Read** `master-profile.md` and `applications/<company>-<role>/offer.md`. If the offer sheet is missing, use the `analyze-job-offer` skill first.
2. **Language:** the language of the offer. If it is in English, everything is in English.
3. **Write `cv.md`** in the offer folder, in the format the script understands (see below):
   - Headline and profile rewritten with the words from the offer that are true for the user.
   - Skills: first the ones the offer asks for, with the same name the offer uses. Basic-level skills are marked as basic.
   - Projects and experience: what is most related to the role goes first; what adds nothing is summarized in one line or removed.
   - One page. If it does not fit, cut the least relevant content; do not reduce the font size.
4. **Write `letter.md`**, 250 to 350 words, in the same format:
   - `# Name` and the contact line, then date, recipient and greeting as paragraphs.
   - Paragraph 1: which role and why that company, with a concrete fact about the company taken from the offer or its website.
   - Paragraph 2: two or three requirements from the offer, each paired with evidence from the profile (a project, an internship, a result).
   - Paragraph 3: what the user brings from previous experience, and availability.
   - Closing and signature. No clichés ("I am a proactive and dynamic person").
5. **Check the skills** with `check_skills.py`. Remove from the CV every skill in its warnings that the profile does not back; a group label or a translated name can stay.
6. **Generate the PDFs**: `CV_<Name>_<Company>.pdf` and `Letter_<Name>_<Company>.pdf`. Exit code 1 means more than one page or characters the font cannot draw: fix the Markdown and generate it again.
7. **Show the user** what changed compared with the general CV, which requirements of the offer remain uncovered, and both PDFs. Wait for their corrections before considering the application prepared.

## Markdown format

```text
# First Last
Headline
Town · phone · [email](mailto:email)
## Section
### Role | Company, city | dates
- Bullet with **bold** if needed
Normal paragraph
```

The letter has no sections. The blank line after the contact line ends its header:

```text
# First Last
Town · phone · [email](mailto:email)

Date

Recipient

Greeting

Paragraph
```

Each line becomes its own paragraph, so never wrap a paragraph over several lines. Whatever comes after the last bar of a `###` line is aligned to the right. Do not use tables, images or columns: companies' automatic filters (ATS) read those formats badly.

## General CV

If the user asks to update their CV without a specific offer, first update `master-profile.md` with the new information (asking about anything unclear) and regenerate `cv/general-cv.md` and its PDF with the same steps.

## Verification

- [ ] `check_skills.py` ran, and no skill without backing in the profile is left in the CV
- [ ] The letter mentions no gap, and nothing from "What must NOT appear" is in either document
- [ ] `generate_pdf.py` exited with 0 for both files
- [ ] The user knows which requirements stay uncovered
