---
name: tailor-cv-and-cover-letter
description: Generates a CV and a cover letter tailored to a specific offer, as PDF, from the user's master profile and without inventing anything. Use it when the user asks to tailor, customize or prepare their CV or cover letter for a role, or to update their general CV.
---

# Tailor CV and cover letter

From a master profile with everything the user can do come a one-page CV and a cover letter written for one specific role.

Talk to the user in their own language. The documents use the language of the offer.

Script: `../../scripts/generate_pdf.py` (`python -X utf8 generate_pdf.py input.md output.pdf`, with `--letter` at the end for the cover letter). It needs `reportlab`; if it is missing, ask for permission before installing it with `pip install reportlab`.

Legacy names: if the folder uses the Spanish names from version 1 (`perfil-maestro.md`, `candidaturas/`, `oferta.md`, `carta.md`, `cv/cv-general.md`, `Carta_<Name>_<Company>.pdf`), use those instead of the English ones.

## Golden rule

Only what is in `master-profile.md` may appear. Tailoring means **choosing, ordering and wording**, never adding. If the offer asks for something the profile does not have, it is left out and reported to the user as a gap. Also respect the "What must NOT appear" section of the profile.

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
5. **Generate the PDFs** with the script: `CV_<Name>_<Company>.pdf` and `Letter_<Name>_<Company>.pdf`. Check that each one is a single page.
6. **Show the user** what changed compared with the general CV, which requirements of the offer remain uncovered, and both PDFs. Wait for their corrections before considering the application prepared.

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

Whatever comes after the last bar of a `###` line is aligned to the right. Do not use tables, images or columns: companies' automatic filters (ATS) read those formats badly.

## General CV

If the user asks to update their CV without a specific offer, first update `master-profile.md` with the new information (asking about anything unclear) and regenerate `cv/general-cv.md` and its PDF with the same steps.
