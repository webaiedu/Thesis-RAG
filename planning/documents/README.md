# Project documents (since 1 Dec 2026)

All documents of the project live here, in git (one branch, `main`).

| Folder | What | How it is made |
|---|---|---|
| `applications/` | Invitation / application for law people to use the **AinSutro Scoring Page**: `…_5pages.pdf` (the one to send), `…_10pages.pdf`, `…_with_Question_Rating.pdf` (13 pages, adds section 6.6 Question Rating). Dated files (`_26Nov`, `_29Nov`) are older versions. | HTML sources `application-*.html` + `figures/`, printed to PDF with headless Chromium (`chromium --headless --print-to-pdf=<pdf> <html>`) |
| `question-set/` | Expert-review document of the test questions: `AinSutro_Legal_Question_Set_Expert_Review.docx/.pdf` (513 questions, Parts A–D, 297 pages, 30 Nov build); `_29Nov` = the 441-question version; `…_Sample.docx/.pdf` (10 Dec) = short edition, 16 questions: one of each of the 12 kinds + one per file format (typed/scan/photo) for the shown documents, same instructions, no contact page, 13 pages | `eval/expert_review/build.sh` (now writes here by default) |

**Note (user decision, 1 Dec 2026):** these files are pushed unchanged. They contain the Scoring Page link and team e-mail addresses, and the GitHub repo is public.

Only PC A adds or changes files here (PC B edits only its own log, its own start prompt and its own results).
