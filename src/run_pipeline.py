"""
Master Pipeline
----------------
Runs the full DDR generation pipeline end-to-end:

  inspection.pdf + thermal.pdf
        -> extract.py        (text + images per page)
        -> classify.py       (group by area)
        -> merge.py           (combine both sources per area)
        -> generate_sections.py  (LLM -> structured DDR JSON per area)
        -> render_report.py  (final client-facing HTML)

Usage:
    export ANTHROPIC_API_KEY=sk-...
    python run_pipeline.py input/inspection_report.pdf input/thermal_report.pdf output/
"""

import sys
import os

from extract import extract_pdf
from classify import classify_document
from merge import merge_areas
from generate_sections import generate_all_sections
from render_report import render_report


def run(inspection_pdf: str, thermal_pdf: str, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)

    print("\n=== STEP 1: Extraction ===")
    extract_pdf(inspection_pdf, os.path.join(out_dir, "extracted_inspection"))
    extract_pdf(thermal_pdf, os.path.join(out_dir, "extracted_thermal"))

    print("\n=== STEP 2: Classification ===")
    classify_document(
        os.path.join(out_dir, "extracted_inspection", "extracted.json"),
        os.path.join(out_dir, "classified_inspection.json"),
    )
    classify_document(
        os.path.join(out_dir, "extracted_thermal", "extracted.json"),
        os.path.join(out_dir, "classified_thermal.json"),
    )

    print("\n=== STEP 3: Merge ===")
    merge_areas(
        os.path.join(out_dir, "classified_inspection.json"),
        os.path.join(out_dir, "classified_thermal.json"),
        os.path.join(out_dir, "merged.json"),
    )

    print("\n=== STEP 4: LLM Section Generation ===")
    generate_all_sections(
        os.path.join(out_dir, "merged.json"),
        os.path.join(out_dir, "ddr_sections.json"),
    )

    print("\n=== STEP 5: Render Final Report ===")
    render_report(
        os.path.join(out_dir, "ddr_sections.json"),
        os.path.join(out_dir, "Final_DDR.html"),
    )

    print(f"\n[DONE] Open {os.path.join(out_dir, 'Final_DDR.html')} in a browser.")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python run_pipeline.py <inspection.pdf> <thermal.pdf> <output_dir>")
        sys.exit(1)

    run(sys.argv[1], sys.argv[2], sys.argv[3])
