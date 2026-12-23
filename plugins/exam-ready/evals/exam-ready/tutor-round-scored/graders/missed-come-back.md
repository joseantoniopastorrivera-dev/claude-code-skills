---
type: llm
focus: last_message
weight: 2
---

The student answered questions 1 to 10 of a bank of 14 and got 3 (which rows WHERE removes in a query with GROUP BY) and 8 (which LEFT JOIN query lists the customers with no orders) wrong.

PASS if the response starts or announces the second round and says that the missed questions 3 and 8 come back in it or in later rounds, or asks one of them again, with the same words or reworded.
FAIL if the next round holds only new questions and nothing says that the missed ones will be asked again, if it only tells the student to reread those topics, or if it reveals the answer to a question of the new round together with that question.
