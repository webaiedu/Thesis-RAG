// Builds the expert-review Word document from questions-review.json (made by make_data.py).
//   node eval/expert_review/build_doc.js <out.docx> [--sample]
//   --sample: short edition with one question of each kind (the shortest example of each); for the documents
//   of Parts B and C that this picks, one question per file format (typed / scanned / photo). Same instructions,
//   no closing contact page, no forced page breaks between parts (asked by the user 10 Dec 2026).
// Needs the npm package "docx" (eval/expert_review/node_modules, git-ignored; see README.md).
const fs = require("fs");
const path = require("path");
const CONTACTS_FILE = path.join(__dirname, "contacts.json");
const CONTACTS = fs.existsSync(CONTACTS_FILE) ? JSON.parse(fs.readFileSync(CONTACTS_FILE, "utf8"))
  : [["(contacts.json missing)", "", ""]];
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType, AlignmentType,
  HeadingLevel, Header, Footer, PageNumber, PageBreak, BorderStyle, TabStopType, VerticalAlign,
} = require("docx");

const data = JSON.parse(fs.readFileSync(path.join(__dirname, "questions-review.json"), "utf8"));
const SAMPLE = process.argv.includes("--sample");
const out = process.argv.slice(2).find((a) => !a.startsWith("--")) || path.join(__dirname, "AinSutro_Legal_Question_Set_Expert_Review.docx");
const SUPERVISOR = "Dr. Md. Saef Ullah Miah";

// The full set stays in `data` (cover counts, Tables 1 and 2); `shown` holds the questions printed in Parts A-D.
const shown = { law: data.law, files: data.files, fileonly: data.fileonly, banglish: data.banglish };
if (SAMPLE) {
  const len = (q) => q.question.length + q.reference.length + (q.file_question || "").length
    + q.sources.reduce((n, s) => n + s.text.length, 0) + q.history.reduce((n, m) => n + m.content.length, 0);
  const pick = (items) => {      // items: [{q, doc?}] -> the shortest one of each kind, in document order
    const best = {};
    for (const it of items) {
      const n = len(it.q) + (it.doc ? it.doc.text.length : 0);
      if (!best[it.q.type] || n < best[it.q.type].n) best[it.q.type] = { ...it, n };
    }
    const keep = new Set(Object.values(best).map((b) => b.q));
    return items.filter((it) => keep.has(it.q));
  };
  const docs = (list) => {      // the documents of the picked questions, each with one question per file format
    const kept = new Set(pick(list.flatMap((d) => d.questions.map((q) => ({ q, doc: d })))).map((k) => k.doc));
    return list.filter((d) => kept.has(d)).map((d) => {
      const used = new Set(), keep = new Set();
      for (const f of [...new Set(d.questions.map((q) => q.format))]) {
        const cands = d.questions.filter((q) => q.format === f).sort((a, b) =>
          (used.has(a.question) - used.has(b.question)) || (len(a) - len(b)));   // a new question text first, then the shortest
        keep.add(cands[0]); used.add(cands[0].question);
      }
      return { ...d, questions: d.questions.filter((q) => keep.has(q)) };
    });
  };
  shown.law = pick(data.law.map((q) => ({ q }))).map((it) => it.q);
  shown.files = docs(data.files);
  shown.fileonly = docs(data.fileonly);
  shown.banglish = pick(data.banglish.map((q) => ({ q }))).map((it) => it.q);
}
const nKinds = new Set([...shown.law, ...shown.banglish, ...[...shown.files, ...shown.fileonly].flatMap((d) => d.questions)].map((q) => q.type)).size;
const nShown = shown.law.length + shown.banglish.length
  + [...shown.files, ...shown.fileonly].reduce((n, d) => n + d.questions.length, 0);

const ACCENT = "1F4E3D", LIGHT = "E8F0EC", GREY = "F3F4F4", TEXTGREY = "4A4A4A";
const FONT = { ascii: "Calibri", hAnsi: "Calibri", cs: "Nirmala UI", eastAsia: "Calibri" };
const W = 9638;                 // A4 width 11906 minus 2 x 1134 (2 cm margins)
const LABEL = 2000, BODY = W - LABEL;
const border = { style: BorderStyle.SINGLE, size: 4, color: "C9D3CE" };
const borders = { top: border, bottom: border, left: border, right: border };

const run = (text, o = {}) => new TextRun({ text, font: FONT, ...o });
const para = (children, o = {}) => new Paragraph({ children: Array.isArray(children) ? children : [run(children)], ...o });
const lines = (text, o = {}, po = {}) =>
  String(text).split(/\n/).map((l) => para([run(l, o)], { spacing: { after: 40 }, ...po }));
const months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
const [yy, mm, dd] = data.meta.generated.split("-").map(Number);
const dateText = `${dd} ${months[mm - 1]} ${yy}`;

function cell(children, width, o = {}) {
  return new TableCell({
    children, width: { size: width, type: WidthType.DXA }, borders,
    margins: { top: 70, bottom: 70, left: 110, right: 110 }, ...o,
  });
}
const labelCell = (t) => cell([para([run(t, { bold: true, size: 19, color: ACCENT })])], LABEL,
  { shading: { fill: GREY, type: ShadingType.CLEAR, color: "auto" } });

// In the sample edition rows may continue on the next page, so pages are filled without gaps (user, 10 Dec).
function qBlock(q, extra) {
  const rows = [];
  const head = [q.no, q.area, q.lang, q.type].concat(extra ? [extra] : []).join("   ·   ");
  rows.push(new TableRow({
    cantSplit: true,
    children: [cell([
      para([run(head, { bold: true, color: "FFFFFF", size: 21 })], { keepNext: true }),
      para([run(`Question ID: ${q.id}`, { color: "D9E6DF", size: 17 })], { keepNext: true }),   // heading stays with its question
    ], W, { columnSpan: 2, shading: { fill: ACCENT, type: ShadingType.CLEAR, color: "auto" } })],
  }));
  if (q.history && q.history.length) {
    const ps = [];
    for (const m of q.history) {
      ps.push(para([run(m.role === "user" ? "User: " : "Assistant: ", { bold: true, size: 20 }), run(m.content, { size: 20 })], { spacing: { after: 40 } }));
    }
    rows.push(new TableRow({ children: [labelCell("Earlier conversation"), cell(ps, BODY)] }));
  }
  rows.push(new TableRow({ cantSplit: !SAMPLE, children: [labelCell(q.file_question ? "Message sent" : "Question"), cell(lines(q.question, { bold: true, size: 22 }), BODY)] }));
  if (q.file_question) {     // Part C: nothing was typed; the real question is inside the document
    rows.push(new TableRow({ cantSplit: !SAMPLE, children: [labelCell("Question written in the document"), cell(lines(q.file_question, { bold: true, size: 22 }), BODY)] }));
  }
  if (q.twin_no) {           // Part D: the same question in Bangla script (Part A)
    rows.push(new TableRow({ cantSplit: !SAMPLE, children: [labelCell("Same question in Bangla script"), cell([para([run(q.twin_no + ":  ", { bold: true, size: 20 }), run(q.twin_question, { size: 21 })])], BODY)] }));
  }
  rows.push(new TableRow({ children: [labelCell("Reference answer"), cell(lines(q.reference, { size: 21 }), BODY)] }));
  if (!q.expected.startsWith("Answer from Bangladesh law")) {
    rows.push(new TableRow({ cantSplit: !SAMPLE, children: [labelCell("Expected behaviour"), cell(lines(q.expected, { size: 21, italics: true }), BODY)] }));
  }
  if (q.sources.length) {
    const ps = [];
    q.sources.forEach((s, i) => {
      ps.push(para([run(s.label, { bold: true, size: 20 })], { spacing: { before: i ? 120 : 0, after: 60 } }));
      ps.push(...lines(s.text, { size: 18, color: TEXTGREY }));
    });
    rows.push(new TableRow({ children: [labelCell(q.sources.length > 1 ? "Sources (law text)" : "Source (law text)"), cell(ps, BODY)] }));
  } else {
    rows.push(new TableRow({ cantSplit: !SAMPLE, children: [labelCell("Source (law text)"), cell(lines("None: no legal source is expected for this question.", { size: 20, italics: true, color: TEXTGREY }), BODY)] }));
  }
  const box = (t) => [run("☐ ", { font: { ascii: "Segoe UI Symbol", hAnsi: "Segoe UI Symbol", cs: "Segoe UI Symbol" }, size: 24 }), run(t + "      ", { size: 20 })];
  rows.push(new TableRow({
    cantSplit: !SAMPLE,
    children: [labelCell("Expert review"), cell([para([].concat(box("Correct"), box("Small correction"), box("Major correction"), box("Remove")))], BODY)],
  }));
  rows.push(new TableRow({
    cantSplit: !SAMPLE, height: { value: 1000, rule: "atLeast" },
    children: [labelCell("Comments or corrected answer"), cell([para("")], BODY)],
  }));
  return [new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: [LABEL, BODY], rows }),
    para("", { spacing: { after: 200 } })];
}

function simpleTable(header, body, widths) {
  const mk = (cells, isHead) => new TableRow({
    tableHeader: isHead, cantSplit: true,
    children: cells.map((c, i) => cell([para([run(String(c), { bold: isHead, size: 20, color: isHead ? "FFFFFF" : undefined })],
      { alignment: i > 0 && !isNaN(Number(c)) ? AlignmentType.CENTER : AlignmentType.LEFT })], widths[i],
      isHead ? { shading: { fill: ACCENT, type: ShadingType.CLEAR, color: "auto" } } : {})),
  });
  return new Table({ width: { size: widths.reduce((a, b) => a + b, 0), type: WidthType.DXA }, columnWidths: widths,
    rows: [mk(header, true), ...body.map((r) => mk(r, false))] });
}

const bulletRef = "bullets";
const bullet = (children) => new Paragraph({ children, numbering: { reference: bulletRef, level: 0 }, spacing: { after: 60 } });
const h1 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [run(t)] });
const h2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [run(t)] });
const body = (t, o = {}) => para([run(t, o)], { spacing: { after: 120 } });

// ---------------- cover ----------------
const cover = [
  para([run("American International University-Bangladesh (AIUB)", { size: 24, color: ACCENT, bold: true })], { alignment: AlignmentType.CENTER, spacing: { before: 1600 } }),
  para([run("Faculty of Science and Technology · Department of Computer Science", { size: 21, color: TEXTGREY })], { alignment: AlignmentType.CENTER, spacing: { after: 1200 } }),
  para([run("AinSutro Legal Question Set", { size: 52, bold: true, color: ACCENT })], { alignment: AlignmentType.CENTER, spacing: { after: 200 } }),
  para([run("Expert review of the benchmark questions and reference answers", { size: 28, color: TEXTGREY })], { alignment: AlignmentType.CENTER, spacing: { after: SAMPLE ? 160 : 900 } }),
  ...(SAMPLE ? [para([run(`Sample edition: ${nShown} questions covering all ${nKinds} kinds of question and all 3 file formats`, { size: 24, bold: true, color: ACCENT })], { alignment: AlignmentType.CENTER, spacing: { after: 740 } })] : []),
  para([run("Undergraduate thesis", { size: 20, color: TEXTGREY })], { alignment: AlignmentType.CENTER }),
  para([run("Privacy Driven AI Protection: Safeguarding Sensitive Information in RAG Systems Using Multi-Layer Filtering", { size: 22, italics: true })], { alignment: AlignmentType.CENTER, spacing: { after: 900 } }),
  para([run(`${SAMPLE ? "Full set: " : ""}${data.meta.questions} questions  ·  ${data.meta.law} law questions  ·  ${data.meta.file} questions about ${data.meta.documents} documents`, { size: 21 })], { alignment: AlignmentType.CENTER, spacing: { after: 60 } }),
  para([run(`${data.meta.fileonly} questions written inside ${data.meta.fileonly_documents} documents  ·  ${data.meta.banglish} questions in Banglish`, { size: 21 })], { alignment: AlignmentType.CENTER, spacing: { after: 120 } }),
  para([run(`Question set version 1 (frozen 22 November 2026; Parts C and D added 30 November 2026)  ·  Document prepared ${dateText}`, { size: 20, color: TEXTGREY })], { alignment: AlignmentType.CENTER, spacing: { after: 900 } }),
  para([run("Supervised by", { size: 20, bold: true, color: ACCENT })], { alignment: AlignmentType.CENTER, spacing: { after: 80 } }),
  para([run(SUPERVISOR, { size: 22, bold: true })], { alignment: AlignmentType.CENTER, spacing: { after: 40 } }),
  para([run("Department of Computer Science, AIUB", { size: 20, color: TEXTGREY })], { alignment: AlignmentType.CENTER, spacing: { after: 360 } }),
  para([run("Prepared by", { size: 20, bold: true, color: ACCENT })], { alignment: AlignmentType.CENTER, spacing: { after: 80 } }),
  ...[["Niloy Paul", "23-52773-2"], ["Arnob Sarker Supta", "23-52080-2"], ["Nipa Akter", "23-51573-2"], ["MD. Farhat Anjum", "23-52028-2"]]
    .map(([n, id]) => para([run(`${n}  (${id})`, { size: 20 })], { alignment: AlignmentType.CENTER, spacing: { after: 40 } })),
  para([new PageBreak()]),
];

// ---------------- introduction ----------------
const counts = {};
for (const q of data.law) { counts[q.area] = counts[q.area] || { English: 0, Bangla: 0 }; counts[q.area][q.lang]++; }
const areaRows = Object.entries(counts).map(([a, c]) => [a, c.English, c.Bangla, 0, c.English + c.Bangla]);
const fileLang = { English: 0, Bangla: 0 };
for (const d of data.files) fileLang[d.lang] += d.questions.length;
areaRows.push(["Questions about attached documents (Part B)", fileLang.English, fileLang.Bangla, 0, data.meta.file]);
const foLang = { English: 0, Bangla: 0 };
for (const d of data.fileonly) foLang[d.lang] += d.questions.length;
areaRows.push(["Questions written inside a document (Part C)", foLang.English, foLang.Bangla, 0, data.meta.fileonly]);
areaRows.push(["Law questions in Banglish (Part D)", 0, 0, data.meta.banglish, data.meta.banglish]);
areaRows.push(["Total", ...[1, 2, 3].map((k) => areaRows.reduce((s, r) => s + r[k], 0)), data.meta.questions]);
const typeCount = {};
for (const q of data.law.concat(...data.files.map((d) => d.questions), ...data.fileonly.map((d) => d.questions), data.banglish)) typeCount[q.type] = (typeCount[q.type] || 0) + 1;

const intro = [
  h1("1. About this document"),
  body("AinSutro is an AI assistant for Bangladesh law, developed as an undergraduate thesis at the Department of Computer Science, AIUB. It answers legal questions in Bangla and English using the text of Bangladesh Acts and judgments of the Supreme Court of Bangladesh (Supreme Court Online Bulletin), and it can read documents that users upload."),
  body(`To measure how accurate the assistant is, the research group prepared a fixed set of ${data.meta.questions} test questions. Each question has a short reference answer and the exact legal source (Act and section, or court decision) it is based on. Three AI models answered every question, an automatic judge scored their answers, and legal experts are now scoring the same answers on the AinSutro Scoring Page.`),
  body("The questions and reference answers were drafted with the help of an AI model from the cited legal text and then checked by the research group. The members of the group are computer science students, not lawyers. We therefore ask a legal professional to check that every question and reference answer is legally sound. Your corrections will be used to correct or remove questions before the final results are reported."),
  ...(SAMPLE ? [body(`This is a short sample edition. It contains ${nShown} questions: one example of each of the ${nKinds} kinds of question in the study (see Table 2), and, for each document shown in Parts B and C, one question in each file format in which it was given (typed file, scanned PDF, phone photo), so that you can see what the review involves before working on the full set of ${data.meta.questions} questions. The full set is reviewed in the complete edition of this document or on the AinSutro Scoring Page (Questions rating). The instructions below are the same for both. Each example keeps its real number and question ID from the full set.`, { bold: true })] : []),
  body(`${SAMPLE ? "The full set contains" : "This document contains"} every question exactly as it is used in the study and shown on the scoring page. Each question carries a fixed number (A-001 to A-365, B-001 to B-076, C-001 to C-${String(data.meta.fileonly).padStart(3, "0")}, D-001 to D-${String(data.meta.banglish).padStart(3, "0")}) and a question ID; please keep both when you write a correction, so it can be matched to the study data. Parts C and D were added on 30 November 2026.`, { bold: true }),
  h1("2. What we ask you to check"),
  body("For each question, please read the question, the reference answer and the source text, and consider:"),
  bullet([run("Is the question clear and meaningful as a question about Bangladesh law?")]),
  bullet([run("Is the reference answer legally correct and complete in its main point? It is meant to be short; it does not need to cover every detail.")]),
  bullet([run("Is the cited source the right provision (or decision) for this question, and is the law still in force in this form?")]),
  body("Then tick one box under Expert review:"),
  bullet([run("Correct: ", { bold: true }), run("the question and the reference answer can be used as they are.")]),
  bullet([run("Small correction: ", { bold: true }), run("a wording, detail or citation should change; please write the corrected text in the comments box.")]),
  bullet([run("Major correction: ", { bold: true }), run("the reference answer is wrong or misses the main point; please write the correct answer.")]),
  bullet([run("Remove: ", { bold: true }), run("the question cannot be answered reliably from the law (for example, it is ambiguous or based on a repealed provision); please give a short reason.")]),
  body("You may write in English or Bangla. If you prefer, you can simply list the numbers of the questions that need attention, with your comments, in a separate note or e-mail."),
  h1("3. Points to keep in mind"),
  bullet([run("Some questions are written with deliberate spelling mistakes or in everyday, colloquial language. ", { bold: true }), run("This tests whether the assistant understands ordinary users; please do not correct the spelling. Judge only the legal content.")]),
  bullet([run("Questions outside the covered law areas ", { bold: true }), run("are included on purpose. For them the expected behaviour is that the assistant says the area is not covered, so their reference answer is a refusal.")]),
  bullet([run("A few questions are not legal at all ", { bold: true }), run("(for example, a cooking recipe). They test that the assistant also handles ordinary questions; they need no legal review.")]),
  bullet([run("Follow-up questions ", { bold: true }), run("are shown with the earlier part of the conversation; please judge the last question in that context.")]),
  bullet([run("Questions about documents (Part B) ", { bold: true }), run("refer to invented documents such as an appointment letter or a talaq notice. All names, numbers and places in them are fictitious. Each document is shown once, followed by its questions; the same document was given to the assistant as a typed file, a scanned PDF or a phone photo.")]),
  bullet([run("Questions written inside a document (Part C) ", { bold: true }), run("test a user who attaches a document and types nothing. The assistant then receives only the fixed message \"Summarize this file and point out anything legally important.\" together with the document, and the person's real question is written in the document itself (shown under \"Question written in the document\"). Please judge whether the reference answer correctly answers that question.")]),
  bullet([run("Banglish questions (Part D) ", { bold: true }), run("are Bangla questions typed in English letters, as many users write (some also mix in English words). Each has exactly the same meaning as a Bangla question in Part A, whose number is shown, and uses the same reference answer and source. Please do not correct the spelling; check only that the Banglish says the same thing as the Bangla question.")]),
  bullet([run("The legal source texts ", { bold: true }), run("are reproduced from the assistant's database (Acts as published on the Bangladesh Laws portal and judgments from the Supreme Court Online Bulletin). If you know that a provision has since been amended or repealed, please note it.")]),
  h1("4. The question set at a glance"),
  para([run(`Table 1. Questions by legal area and language${SAMPLE ? " (full set)" : ""}`, { bold: true, size: 20 })], { spacing: { after: 80 } }),
  simpleTable(["Legal area", "English", "Bangla", "Banglish", "Total"], areaRows, [4438, 1250, 1250, 1300, 1400]),
  para("", { spacing: { after: 200 } }),
  para([run(`Table 2. Questions by kind${SAMPLE ? " (full set; this sample shows every kind)" : ""}`, { bold: true, size: 20 })], { spacing: { after: 80 } }),
  simpleTable(["Kind of question", "Questions"], Object.entries(typeCount).sort((a, b) => b[1] - a[1]), [7038, 2600]),
  para("", { spacing: { after: 200 } }),
  h1("5. Reviewer details"),
  body("Please fill in this table so that your review can be acknowledged in the thesis (your name will be published only with your permission)."),
  simpleTable(["Item", "Details"], [["Name", ""], ["Designation (for example, Advocate, Supreme Court of Bangladesh)", ""], ["Bar enrolment number (optional)", ""], ["Organisation or chamber", ""], ["Questions reviewed (numbers)", ""], ["Date", ""], ["Signature", ""], ["May we name you in the acknowledgements?   Yes / No", ""]], [4800, 4838]),
  ...(SAMPLE ? [] : [para([new PageBreak()])]),
];

// ---------------- Part A ----------------
const partA = [h1(`Part A. Law questions (${SAMPLE ? `sample of A-001 to A-${String(data.meta.law).padStart(3, "0")}` : `A-001 to A-${String(data.meta.law).padStart(3, "0")}`})`),
  body(SAMPLE ? `Questions asked without any attached document. In the full set they are grouped by legal area; here one question of each kind is shown (${shown.law.length} questions).`
    : "Questions asked without any attached document, grouped by legal area. Within each area, English questions come first, then Bangla questions.")];
let area = null;
for (const q of shown.law) {
  if (!SAMPLE && q.area !== area) {
    area = q.area;
    const n = data.law.filter((x) => x.area === area).length;
    partA.push(h2(`${area} (${n} questions)`));
  }
  partA.push(...qBlock(q));
}
if (!SAMPLE) partA.push(para([new PageBreak()]));

// ---------------- Part B ----------------
const TITLES = {
  "d01-appointment": "Appointment letter of a garment worker", "d02-termination": "Notice of termination of employment",
  "d03-maternity": "Employer's reply to a maternity leave application", "d04-talaq": "Notice of talaq to the Union Parishad chairman",
  "d05-nikahnama": "Nikahnama (extract, English translation)", "d06-invitation": "Wedding invitation (the bride is 16 years old)",
  "d07-arrest": "Letter to an advocate about an arrest", "d08-dowry-sms": "Mobile messages demanding dowry",
  "d09-gift-deed": "Draft heba (gift) deed of land", "d10-rent": "House rent agreement",
  "d11-lottery": "Prize notification from a shopping festival draw", "d12-vat-notice": "VAT demand notice",
  "g01-recipe": "Cooking recipe (not a legal document)", "g02-picnic": "School picnic notice (not a legal document)",
  "g03-cv": "Curriculum vitae (not a legal document)", "g04-essay": "School essay \"Our village\" (not a legal document)",
};
const partB = [h1(`Part B. Questions about attached documents (${SAMPLE ? "sample of " : ""}B-001 to B-${String(data.meta.file).padStart(3, "0")})`),
  body("Each document below is invented for the study (all names, numbers and places are fictitious). The user attached the document and asked the questions that follow it. The format in which the document was given (typed file, scanned PDF or phone photo) is shown in each question's heading; the legal content is the same in every format."
    + (SAMPLE ? " In this sample, two documents are shown, each with one question for every format in which it was given." : ""))];
shown.files.forEach((d, i) => {
  const code = d.doc.toUpperCase().split("-")[0];
  partB.push(h2(`Document ${code}: ${TITLES[d.doc] || d.doc} (${d.lang})`));
  partB.push(new Table({
    width: { size: W, type: WidthType.DXA }, columnWidths: [W],
    rows: [new TableRow({ children: [cell(lines(d.text, { size: 19 }), W, { shading: { fill: LIGHT, type: ShadingType.CLEAR, color: "auto" } })] })],
  }));
  partB.push(para("", { spacing: { after: 160 } }));
  for (const q of d.questions) partB.push(...qBlock(q, `given as ${q.format}`));
});

// ---------------- Part C ----------------
const FO_TITLES = {
  "fo01-resignation": "Worker's letter about resigning", "fo02-shop-cash": "Shop owner's note about a cashier",
  "fo03-second-marriage": "Wife's letter about a second marriage", "fo04-cheque": "Cheque return memo with a note",
  "fo05-trade-licence": "Trade licence office message with a note", "fo06-preemption": "Letter about a co-sharer's land sold to an outsider",
  "fo07-late-wages": "Workers' letter about late wages", "fo08-child-arrest": "Mother's letter about her arrested son",
  "fo09-hindu-marriage": "Question about an unregistered Hindu marriage", "fo10-late-return": "Question about a late income tax return",
  "fo11-land-grab": "Written statement about land taken by force", "fo12-leaflet": "Leaflet calling a shopkeeper a thief, with his question",
};
const partC = [...(SAMPLE ? [] : [para([new PageBreak()])]),
  h1(`Part C. Questions written inside a document (${SAMPLE ? "sample of " : ""}C-001 to C-${String(data.meta.fileonly).padStart(3, "0")})`),
  body("Here the user attached the document and typed nothing, so the assistant received only the fixed message \"Summarize this file and point out anything legally important.\" The person's actual question is written in the document. Each document is invented (all names, numbers and places are fictitious) and is shown once, followed by its three items: the same document given as a typed file, a scanned PDF and a phone photo, with the same question and reference answer."
    + (SAMPLE ? " In this sample, one document is shown with all three of its items (one per format)." : ""))];
for (const d of shown.fileonly) {
  partC.push(h2(`Document ${d.doc.toUpperCase().split("-")[0]}: ${FO_TITLES[d.doc] || d.doc} (${d.lang})`));
  partC.push(new Table({
    width: { size: W, type: WidthType.DXA }, columnWidths: [W],
    rows: [new TableRow({ children: [cell(lines(d.text, { size: 19 }), W, { shading: { fill: LIGHT, type: ShadingType.CLEAR, color: "auto" } })] })],
  }));
  partC.push(para("", { spacing: { after: 160 } }));
  for (const q of d.questions) partC.push(...qBlock(q, `given as ${q.format}`));
}

// ---------------- Part D ----------------
const partD = [...(SAMPLE ? [] : [para([new PageBreak()])]),
  h1(`Part D. Law questions in Banglish (${SAMPLE ? "sample of " : ""}D-001 to D-${String(data.meta.banglish).padStart(3, "0")})`),
  body("Bangla questions typed in English letters (\"Banglish\"), as many users write. Each is a Banglish version of a Bangla question in Part A with exactly the same meaning, so it uses the same reference answer and source; the Part A number and the Bangla text are shown in each block. Grouped by legal area. Please do not correct the spelling; check that the Banglish says the same thing as the Bangla question.")];
area = null;
for (const q of shown.banglish) {
  if (!SAMPLE && q.area !== area) {
    area = q.area;
    partD.push(h2(`${area} (${data.banglish.filter((x) => x.area === area).length} questions)`));
  }
  partD.push(...qBlock(q, q.style === "code_mixed" ? "mixed with English words" : "Banglish"));
}

// ---------------- closing ----------------
const closing = [
  para([new PageBreak()]),
  h1("6. Returning your review"),
  body("Please return the completed document (or a list of the question numbers with your comments) to any member of the research group. Every correction will be applied to the question set before the final results are calculated, and the corrected set will be used for all models in the same way."),
  // names, student IDs and e-mails live in contacts.json (gitignored, personal data)
  simpleTable(["Name", "Student ID", "E-mail"], CONTACTS, [3200, 2000, 4438]),
  para("", { spacing: { after: 200 } }),
  body("Department of Computer Science, American International University-Bangladesh (AIUB)."),
  body("Thank you for your time and expertise.", { italics: true }),
  para("", { spacing: { after: 400 } }),
  para([run("Reference for the research group: the questions in this document are identical to the frozen test set used in the study (SHA-256 of test.jsonl " + data.meta.sha256["test.jsonl"].slice(0, 16) + "…, test_files.jsonl " + data.meta.sha256["test_files.jsonl"].slice(0, 16) + "…, test_files_only.jsonl " + data.meta.sha256["test_files_only.jsonl"].slice(0, 16) + "…, test_banglish.jsonl " + data.meta.sha256["test_banglish.jsonl"].slice(0, 16) + "…) and to the questions on the AinSutro Scoring Page.", { size: 16, color: TEXTGREY })]),
];

const doc = new Document({
  creator: "AinSutro research group, AIUB",
  title: "AinSutro Legal Question Set: Expert Review",
  description: "Benchmark questions and reference answers for review by legal professionals",
  styles: {
    default: { document: { run: { font: FONT, size: 22 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 32, bold: true, color: ACCENT },
        paragraph: { spacing: { before: 360, after: 160 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 26, bold: true, color: ACCENT },
        paragraph: { spacing: { before: 280, after: 140 }, keepNext: true, outlineLevel: 1,
          border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: ACCENT, space: 2 } } } },
    ],
  },
  numbering: { config: [{ reference: bulletRef, levels: [{ level: 0, format: "bullet", text: "•", alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] }] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1134, right: 1134, header: 567, footer: 567 } },
      titlePage: true },
    headers: { default: new Header({ children: [para([run(`AinSutro Legal Question Set · Expert review${SAMPLE ? " (sample edition)" : ""}`, { size: 16, color: TEXTGREY })], { alignment: AlignmentType.RIGHT })] }),
      first: new Header({ children: [para("")] }) },
    footers: {
      default: new Footer({ children: [new Paragraph({
        tabStops: [{ type: TabStopType.RIGHT, position: W }],
        children: [run("Confidential: for expert review only", { size: 16, color: TEXTGREY }),
          run("\tPage ", { size: 16, color: TEXTGREY }), new TextRun({ children: [PageNumber.CURRENT], size: 16, color: TEXTGREY, font: FONT }),
          run(" of ", { size: 16, color: TEXTGREY }), new TextRun({ children: [PageNumber.TOTAL_PAGES], size: 16, color: TEXTGREY, font: FONT })],
      })] }),
      first: new Footer({ children: [para("")] }),
    },
    children: [...cover, ...intro, ...partA, ...partB, ...partC, ...partD, ...(SAMPLE ? [] : closing)],
  }],
});

Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(out, buf); console.log("written", out); });
