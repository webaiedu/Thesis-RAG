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
- **Parts C and D (added 30 Nov 2026):** C-001…C-036 = the file-only add-on (`eval/data/test_files_only.jsonl`; each document once, then its typed/scan/photo items, with "Message sent" and "Question written in the document"), D-001…D-036 = the Banglish add-on (`eval/data/test_banglish.jsonl`; each block shows its Bangla-script twin from Part A). `make_data.py` numbers them and stops if a Banglish item's source differs from `test.jsonl`; `human.py push-qreview-addons` sends exactly these numbers to the scoring page. 513 questions, 297 pages (30 Nov build); the 29 Nov version (441 questions) was kept on the Desktop as `…_29Nov.docx/.pdf`.
- Contact names and e-mails for section 6: `contacts.json` (gitignored, personal data; `[[name, student id, e-mail], …]`).
- **Sample edition (10 Dec 2026):** `node build_doc.js <out.docx> --sample` keeps the cover (with the supervisor), sections 1–5 and Tables 1–2 of the full set, shows only the shortest question of each of the 12 kinds (for Parts B/C its document with one question per file format) and leaves out the closing contact page; output `planning/documents/question-set/AinSutro_Legal_Question_Set_Expert_Review_Sample.docx/.pdf` (13 pages).
