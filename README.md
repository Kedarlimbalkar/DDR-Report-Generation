# 🏚️ DDR Report Generation — AI-Powered Detailed Diagnostic Reports

> An end-to-end AI pipeline that converts raw building **Inspection Reports** and **Thermal Reports** (PDFs) into a structured, client-ready **Detailed Diagnostic Report (DDR)**, with images automatically extracted and placed under the correct area sections. Built with **PyMuPDF**, **Groq (LLaMA 3.3-70b)**, and **Jinja2**.

[![Python](https://img.shields.io/badge/Python-3.10-blue?logo=python)](https://www.python.org/) [![Groq](https://img.shields.io/badge/Groq-LLaMA%203.3--70b-red)](https://console.groq.com) [![PyMuPDF](https://img.shields.io/badge/PyMuPDF-PDF%20Parsing-purple)](https://pymupdf.readthedocs.io/) [![Jinja2](https://img.shields.io/badge/Jinja2-Report%20Templating-green)](https://jinja.palletsprojects.com/) [![License](https://img.shields.io/badge/License-MIT-yellow)](#-license)

---

## 🧠 What This Project Demonstrates

This project is a practical AI-systems showcase combining:

- **Document Intelligence** — extracting text and embedded images from real-world, inconsistently formatted inspection PDFs
- **Deterministic + LLM Hybrid Design** — cheap, auditable keyword classification for area-tagging, with LLM reasoning reserved only for synthesis/judgment (root cause, severity, recommendations)
- **Reliability Engineering** — explicit handling of missing data, conflicting sources, and malformed LLM output, rather than assuming a clean happy path
- **Report Generation** — assembling structured JSON into a styled, client-facing HTML report with images correctly placed per section

---

## 🏗️ System Architecture

```
┌───────────────────────────────┐   ┌───────────────────────────────┐
│      Inspection Report PDF     │   │       Thermal Report PDF       │
└───────────────┬───────────────┘   └───────────────┬───────────────┘
                │                                    │
                ▼                                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                    STEP 1 — EXTRACTION (extract.py)              │
│      PyMuPDF: per-page text + embedded images → extracted.json   │
└───────────────────────────────┬───────────────────────────────────┘
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                 STEP 2 — CLASSIFICATION (classify.py)            │
│   Keyword-based area tagging: Bathroom, Balcony, Terrace,         │
│   External Wall, RCC Members, Ceiling/Hall, Staircase, Plaster    │
└───────────────────────────────┬───────────────────────────────────┘
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                     STEP 3 — MERGE (merge.py)                    │
│   Combines Inspection + Thermal text/images per area              │
│   Flags which areas have data from one, both, or neither source  │
└───────────────────────────────┬───────────────────────────────────┘
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│           STEP 4 — LLM GENERATION (generate_sections.py)         │
│         Groq — LLaMA 3.3-70b-versatile (free tier)                │
│   One call per area → strict JSON matching the 7-part DDR schema  │
│   Rules: no invented facts · "Not Available" on gaps · flag       │
│   conflicts · plain client-friendly language                      │
└───────────────────────────────┬───────────────────────────────────┘
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│              STEP 5 — RENDER (render_report.py)                  │
│     Jinja2 → single styled HTML report, images embedded inline   │
└───────────────────────────────┬───────────────────────────────────┘
                                 ▼
                        📄 Final_DDR.html
```

---

## 📁 Project Structure

```
ddr_project/
├── src/
│   ├── extract.py              # Step 1: PDF text + image extraction (PyMuPDF)
│   ├── classify.py             # Step 2: Keyword-based area classification
│   ├── merge.py                 # Step 3: Combine inspection + thermal data per area
│   ├── generate_sections.py    # Step 4: Groq LLM call → structured DDR JSON per area
│   ├── render_report.py        # Step 5: Jinja2 → final client-facing HTML report
│   ├── debug_text.py           # Utility: inspect raw extracted text per page
│   └── run_pipeline.py         # Orchestrates all 5 steps end-to-end
├── input/                      # Place source PDFs here (inspection + thermal)
├── output/                     # Generated JSON artifacts + Final_DDR.html
├── requirements.txt
└── README.md
```

---

## 📄 DDR Output Schema

Each area in the report includes:

| Field | Description |
|---|---|
| `observation_summary` | What was actually seen/measured in this area |
| `probable_root_cause` | Inferred cause, grounded only in provided text |
| `severity` | `Low` / `Moderate` / `High` / `Not Available` |
| `severity_reasoning` | Why that severity was assigned |
| `recommended_actions` | Client-friendly next steps |
| `additional_notes` | Any relevant context that doesn't fit elsewhere |
| `missing_or_unclear` | Explicit "Not Available" flags — never silently guessed |
| `inspection_images` / `thermal_images` | Images extracted from source PDFs, matched to this area |

This directly satisfies the assignment's required structure: **Property Issue Summary → Area-wise Observations → Probable Root Cause → Severity Assessment (with reasoning) → Recommended Actions → Additional Notes → Missing/Unclear Information.**

---

## ⚙️ Configuration

| Parameter | Value | Purpose |
|---|---|---|
| `MODEL_NAME` | `llama-3.3-70b-versatile` | Groq-hosted free-tier model for section generation |
| `max_tokens` | 1000 | Response length cap per area |
| Area keywords | `classify.py` `AREA_KEYWORDS` dict | Regex patterns per area — extend here for new report formats |
| Text truncation | 6000 chars | Guard against oversized pages overflowing the prompt |

---

## 🚀 Quick Start

### 1. Clone the repository
```bash
git clone https://github.com/Kedarlimbalkar/DDR-Report-Generation.git
cd DDR-Report-Generation
```

### 2. Create virtual environment
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure your free Groq API key
Get a free key (no card required) at **[console.groq.com/keys](https://console.groq.com/keys)**.

```bash
# Windows (cmd)
set GROQ_API_KEY=gsk_your_key_here
# Windows (PowerShell)
$env:GROQ_API_KEY="gsk_your_key_here"
# Mac/Linux
export GROQ_API_KEY=gsk_your_key_here
```

### 5. Add your source PDFs
```
input/inspection_report.pdf
input/thermal_report.pdf
```

### 6. Run the pipeline
```bash
cd src
python run_pipeline.py ../input/inspection_report.pdf ../input/thermal_report.pdf ../output
```

### 7. View the result
Open `output/Final_DDR.html` in any browser.

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| PDF Parsing | PyMuPDF (fitz) |
| LLM Inference | Groq API — LLaMA 3.3-70b-versatile (free tier) |
| Report Templating | Jinja2 |
| Area Classification | Regex/keyword matching (deterministic, auditable) |
| Client Library | OpenAI Python SDK (Groq's OpenAI-compatible endpoint) |

---

## 🛡️ Reliability Rules Enforced in the LLM Prompt

- Never invent facts not present in the source text
- Explicitly output `"Not Available"` for any field lacking supporting evidence
- Surface conflicts between inspection vs. thermal findings rather than silently picking one
- Plain, client-friendly language — no unexplained jargon
- Images are attached **deterministically** by the merge step, never chosen by the LLM — this guarantees no hallucinated or mismatched images ever appear in the report

---

## ⚠️ Known Limitations

1. **Area classification is keyword-based**, not semantic — oddly worded observations may fall into "General / Unclassified." Extendable via `AREA_KEYWORDS` in `classify.py`.
2. **No OCR fallback** — scanned/image-only PDF pages return empty text. Would need `pytesseract` integration for those documents.
3. **One LLM call per area**, trusting JSON-formatted output; a validation/retry loop would make this more production-grade.
4. **No cross-area reasoning** — e.g., a terrace leak causing a ceiling issue one floor below is not automatically linked; each area is generated independently.
5. Thermal-report classification currently needs tuning depending on how that specific report's text is structured (room-name conventions vary between reports) — check output with `debug_text.py` before trusting thermal data placement.

---

## 📈 Skills Demonstrated

**AI / ML Engineering**
- Multi-stage document-to-structured-data pipeline design
- Prompt engineering with explicit anti-hallucination constraints
- Deterministic/LLM hybrid architecture (keyword classification + LLM synthesis)
- Defensive JSON parsing and graceful degradation on malformed model output

**Software Engineering**
- Modular, single-responsibility pipeline stages
- Clear input/output contracts (JSON) between stages for easy debugging
- Environment-based API key configuration
- Reproducible end-to-end orchestration script

---

## 🔗 Links

- **Groq Console (free API key):** [console.groq.com](https://console.groq.com)
- **PyMuPDF Docs:** [pymupdf.readthedocs.io](https://pymupdf.readthedocs.io/)

---

## 👤 Author

**Kedar Limbalkar** — [GitHub](https://github.com/Kedarlimbalkar)

---

## 📄 License

This project is licensed under the MIT License.