# Collecting independent questions

This is the most useful thing a person can do for the project now. About 150 questions from people who have not worked on the search would show whether it works. Everything needed is ready, and **no human question has been collected yet**.

## Who and what

* 10 to 20 people: tenants, owners, buyers, agents, students of law. At least two people should be lawyers or law students who can label.
* 8 to 15 questions from each, in the words they would really use. English, Roman Urdu, Urdu and mixed.
* Do not show them the tool, the topic list or older questions.
* About 1 in 5 should be questions that laws cannot answer.

## What must never be written down

Names, exact addresses, plot or house numbers with a street, CNIC numbers, phone numbers and e-mail addresses. The check refuses rows with them. A person gets a code such as `P004`. The list of codes and people stays outside the project.

## Steps

1. Fill `question_templates/questions.csv`, or open `question_templates/annotate.html` in a browser. The form works without internet and sends nothing. It saves a JSONL file.
2. Check and store:

   ```powershell
   backend\.venv\Scripts\python scripts\question_set.py validate filled.csv
   backend\.venv\Scripts\python scripts\question_set.py import filled.csv
   ```
3. Look for repeated situations. The command prints ids. Read both texts, then join them:

   ```powershell
   backend\.venv\Scripts\python scripts\question_set.py copies --meaning
   ```
4. Someone who did not build the search labels each question: the laws, one group for each legal point, exceptions, and whether the collection can support it. A second person checks. A lawyer's review is recorded separately.
5. Split and freeze. The split keeps one situation in one part and depends only on the word you choose:

   ```powershell
   backend\.venv\Scripts\python scripts\question_set.py split --seed karachi
   ```

   ```powershell
   backend\.venv\Scripts\python scripts\question_set.py freeze first-blind-set
   ```
6. Run the frozen set once for the frozen settings:

   ```powershell
   backend\.venv\Scripts\python scripts\retrieval_experiments.py blind first-blind-set
   ```

The questions stay in `data/raw/questions/`, which Git ignores. Only a fingerprint and counts are published. The blind command refuses a set that changed after freezing and refuses a second run with the same settings. Questions written by an AI or by the project owner can never enter the blind part.

After a blind run, move the set to the diagnostic part. The next claim needs new questions.
