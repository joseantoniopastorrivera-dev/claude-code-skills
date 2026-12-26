# Changelog

## 0.4.0

The skill now builds and marks a mock exam from your question bank, and remembers the questions you miss.

- `mock_exam.py` draws a mock test by the weight of each block and puts the answers in a separate file. It also marks your answers, with the penalty of your exam, and shows the result by block.
- `review_missed.py` keeps your missed and blank questions in a file, if you agree, so a new session goes on where the last one stopped. A question leaves the list after two right answers in a row.
- The bank check warns when the right option gives itself away: when it is too often the longest, or the only one with a word such as "usually".
- Shuffling the options moves each one whole, with its extra lines and its code, and updates forms such as "option b" in the solutions.
- `shuffle_bank.py` stops if the file in `--out` exists. Before, it replaced it. If you ran it twice with the same `--out`, choose another name or remove the old file.
- A penalty written as 0.3333 or 33.33% counts as one third, like 0.33.
- The description says what the skill does and when to use it in its first 120 characters, so both survive when Claude Code shortens a long list of skills.
