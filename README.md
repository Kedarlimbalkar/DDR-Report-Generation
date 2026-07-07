# DDR Generator — AI Generalist Assignment

Converts a raw Inspection Report PDF + Thermal Report PDF into a structured,
client-ready Detailed Diagnostic Report (DDR), with images placed under the
relevant area sections.

## How it works (pipeline)

```
inspection.pdf ─┐
                 ├─► extract.py ──► classify.py ──┐
thermal.pdf ─────┘                                 ├─► merge.py ──► generate_sections.py (LLM) ──► render_report.py ──► Final_DDR.html
```

1. **extract.py** — Pulls raw text + embedded images from each PDF, page by page (using PyMuPDF).
2. **classify.py** — Groups pages into logical areas (Bathroom, Balcony, Terrace, External Wall, RCC Members, etc.) using keyword matching. Deterministic and auditable — no LLM cost here.
3. **merge.py** — Combines Inspection + Thermal data for each area into one bundle (text + images from both sources).
4. **generate_sections.py** — Calls Claude once per area with a strict prompt: no invented facts, "Not Available" for gaps, explicit conflict flags, plain language. Outputs structured JSON per the 7-part DDR schema.
5. **render_report.py** — Renders everything into a single styled HTML report with images embedded in the right section.

## Setup

```bash
cd ddr_project
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...
```

## Run

Put your two source PDFs in `input/`, e.g.:
- `input/inspection_report.pdf`
- `input/thermal_report.pdf`

Then:

```bash
cd src
python run_pipeline.py ../input/inspection_report.pdf ../input/thermal_report.pdf ../output
```

Open `output/Final_DDR.html` in a browser.

## Design decisions worth knowing (for your Loom video)

- **Area classification is keyword-based, not LLM-based.** This keeps it fast, cheap, and fully auditable — you can see exactly why a page was tagged "Terrace." Trade-off: it can misfile ambiguous phrasing (documented limitation).
- **One LLM call per area**, not one big call for the whole report. This keeps context focused, reduces hallucination risk, and makes failures isolated (one bad area doesn't corrupt the whole report).
- **Images are attached deterministically** (by the merge step), not chosen by the LLM — this guarantees no invented/mismatched images ever appear.
- **Missing data explicitly surfaces** as "Not Available" both in individual fields and in a dedicated "Missing or Unclear Information" field per area, satisfying the assignment's core evaluation criterion.
- **Conflicts** between inspection text and thermal text are surfaced in the text itself ("Conflicting information: ...") rather than silently resolved.

## Known limitations (be upfront about these)

1. Keyword classification can misfile oddly worded observations into "General / Unclassified."
2. No OCR fallback — if a PDF is a scanned image with no text layer, extraction will return empty text (would need `pytesseract` added).
3. Single LLM call per area trusts the model's JSON formatting; a retry/validation loop would make this more production-grade.
4. No cross-area reasoning (e.g., a terrace leak causing a bathroom-adjacent ceiling issue) — each area is currently generated independently.

## Next steps to extend

- Add a Streamlit front-end for drag-and-drop PDF upload.
- Add OCR fallback for scanned documents.
- Add a validation pass that re-checks the LLM's JSON against the schema and retries on failure.
- Add cross-area root-cause linking (e.g., terrace → floor-below ceiling).
