# Expert review document of the benchmark questions

`build.sh [folder]` makes `AinSutro_Legal_Question_Set_Expert_Review.docx` (+ PDF) with all 441 benchmark
questions (365 law, 76 about 16 documents): question, earlier conversation (follow-ups), reference answer,
expected behaviour (out-of-scope / non-legal), cited source with its law text, and boxes for the expert's
verdict and comments. Requested by the supervisor (29 Nov 2026) so legal professionals can check the questions.

- `make_data.py` reads exactly what the AinSutro Scoring Page shows (`eval/data/human/upload/questions.csv`)
  and **stops if it differs** from `eval/data/test.jsonl` / `test_files.jsonl` (ids, questions, reference
  answers, conversation history). Sources = the gold chunks in `backend/data`. Output `questions-review.json`.
- `build_doc.js` lays out the Word file (npm `docx`, installed into `node_modules/` by `build.sh`).
- Numbers A-001…A-365 and B-001…B-076 plus the question ID let every correction be matched back.
- Contact names and e-mails for section 6: `contacts.json` (gitignored, personal data; `[[name, student id, e-mail], …]`).
