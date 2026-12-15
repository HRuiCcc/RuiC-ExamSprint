# Exam Sprint · 临时抱佛脚

**English** | [中文](README.md)

> A **universal Agent Skill** — no host lock-in and no model lock-in: any Agent that can read `SKILL.md` and run local commands can use it.

Turn the exam points scattered across your lecture notes into an offline courseware you can click through, search and practise with. The night before the exam, start with the mind map to get the big picture, then take apart the hardest sentences, and finally check against the teacher's own words.

[Download the interactive lesson](https://raw.githubusercontent.com/HRuiCcc/RuiC-ExamSprint/main/example/lesson.html) · [View the five-page A4 review sheet](example/review.pdf) · [View the sample materials](example/materials) · [Download the project ZIP](https://github.com/HRuiCcc/RuiC-ExamSprint/archive/refs/heads/main.zip)

## 🚀 Installation

The skill itself is `SKILL.md` + Markdown + a single plain Python script — **it is host-agnostic and bound to no particular model**. Any host that can read `SKILL.md`, run local commands and read/write files in the workspace can use it. Put the repository root in the host's skills directory (the directory name is the skill name; the common convention is `~/.agents/skills/`, and other hosts have their own skills directory). Naming it `exam-sprint` is recommended, and make sure `SKILL.md`, `scripts` and `assets` are all present at the root. If files with the same name already exist, keep your local edits. Reopen the task and invoke it by name — 「临时抱佛脚」 or `exam-sprint`. Installation entry points and skills directories vary between hosts; follow the host's own skill installation method.

Or just tell the Agent you normally use:

> Install HRuiCcc/RuiC-ExamSprint from GitHub as a skill named exam-sprint in your skills directory.

Once installed, drop your lecture notes into the input box and try this prompt:

> Use 临时抱佛脚 to organise these materials. I only have one night — first draw an expandable knowledge map, focus on explaining non-finite verbs, break each sentence into its core, modifiers and clauses, give one source quote with page number for each exam point, keep the teacher's annotations, add one quiz question, and finally give me an offline interactive lesson and an A4-printable review sheet.

### Click a phrase to see what each part does

![The English example sentence, quotes and quiz on the breakdown desk](preview/desk.png)

Click 「逐步拆解」 to go from the original sentence to its core, modifiers and full structure. Click any English fragment on its own to see an explanation. The panel on the right switches between multiple quotes and jumps straight back to the extracted text from the source page. Use the left/right arrow keys to move between exam points, Space to switch breakdown stages, and 1–5 to answer. ⌘ K or Ctrl K searches the source text, exam points and your own notes.

### Follow a line to see where you are stuck

![Click a node to expand five branches: the current path turns blue and the rest stay black](preview/map.png)

The knowledge map connects nodes with black lines by default. Expanding an exam point turns the current branch blue; click a leaf node to see the rule, common traps, example sentence, quote and quiz. Drag the canvas to pan. Wrong answers join the mistake list and disappear once corrected.

## Run the example

Download example/lesson.html and open it directly in a browser — no server, account or API key is needed. The sample is 8 original mock exercise sets totalling 346 pages, with 12 selected exam points. Annotations, exam-frequency data and questions are for demonstration only and must not be used as real exam data.

To regenerate from PDFs, run the following commands from the project root with Python 3.9+. PDFs need one of PyMuPDF, pypdf or pdftotext; the sample is tested with PyMuPDF. TXT, Markdown, DOCX and PPTX are read with the Python standard library. Installing dependencies in a virtual environment is recommended.

```sh
python3 -m pip install pymupdf
python3 scripts/sprint.py scan example/materials -o build/index
python3 scripts/sprint.py read build/index/sources.json D05:18
python3 scripts/sprint.py check build/index/sources.json example/course.json
python3 scripts/sprint.py build build/index/sources.json example/course.json -o build/lesson.html
```

Open build/lesson.html and choose 「复习单 → 打印 / 存为 PDF」. If Playwright and Chromium are installed, or a usable Chrome is available on the machine, append `--pdf build/review.pdf` to the build command.

## Using other materials

The model reads the source text, selects exam points, writes explanations and creates questions according to the [skill instructions](SKILL.md). The Python tool handles page-by-page indexing, quote and sentence checks, the interface and file export. If you run the commands yourself, write a matching course.json for the new materials following the [data format](references/format.md). Use english mode for English and general mode for other subjects.

- The single-file lesson embeds all imported text, which suits personal offline revision. Before sharing, make sure you have the right to share the material and avoid publishing private notes. How the host AI handles attachments depends on its settings.
- The page has no remote scripts and no tracking. Progress, wrong answers and notes stay in the current browser. Reading aloud uses the device's local English voice; if no voice is available, reading still works.
- PDFs are counted by the actual page order in the file. Word and text files are located by paragraph groups. Two-column layouts, scans, formulas and handwritten annotations may extract incompletely. Passing verification only means the source text matches; explanations and reasoning still need to be checked against the context.

---

## License

[MIT](LICENSE) © 2026 HRuiCcc

---

## Support

<div align="center">
  <img src="assets/wechat-donate.png" width="300" alt="WeChat donation QR code" />
  <p><strong>Scan with WeChat to support this project</strong></p>
</div>
