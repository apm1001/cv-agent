# CV Agent (OpenCode)

Generate an ATS-friendly, JD-tailored CV with one prompt.

This repo is built for agent-first usage: you provide your experience and a JD, and the OpenCode agent does the full flow.

## What the agent does

- Selects only relevant experience for the target JD.
- Writes a concise ATS-safe CV draft.
- Runs a strict fact-check reviewer (`PASS` / `REVISE`).
- Saves `output/review_report.md`.
- Renders final PDF automatically.

## One-time setup

- Add your experience in `context/experience.md` (use `context/experience.example.md` as template).
- Set contact links in `icons/links.txt`.
- Put the JD file in `jd/`.

Install dependencies once:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Use with one prompt

Open this repo in OpenCode TUI and send:

```text
here is the jd @jd/<your_jd_file>.pdf
generate ATS CV tailored to this JD using my context, run fact review, and produce final PDF
```

That is it. The agent handles drafting, review, revisions, and rendering.

## Output

- CV markdown: `output/*.md`
- Final CV PDF: `output/*.pdf`
- Review log: `output/review_report.md`

## Important notes

- Private data is kept local by default (`.gitignore` excludes private/generated files).
- Renderer supports dynamic paths and is called by the agent (`scripts/render_cv_pdf.py`).
