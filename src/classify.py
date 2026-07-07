"""
Step 2: Area Classification
----------------------------
Groups extracted pages into logical "areas" (Bathroom, Balcony, Terrace,
External Wall, RCC Members, General/Other) using keyword matching.

This is intentionally simple and transparent (not a black-box LLM call)
so it's cheap, fast, and auditable. It's the first pass -- the LLM step
later can re-check ambiguous chunks if needed.

Usage:
    python classify.py output/extracted_main/extracted.json output/classified_main.json
"""

import sys
import json
import re

AREA_KEYWORDS = {
    "Bathroom": [r"\bbathroom\b", r"nahani trap", r"tile joints? of.*bathroom"],
    "Balcony": [r"\bbalcony\b"],
    "Terrace": [r"\bterrace\b", r"parapet", r"ips surface", r"roof slab"],
    "External Wall": [r"external wall", r"exterior wall", r"hairline crack", r"rcc.*wall"],
    "RCC Members": [r"\brcc\b", r"column", r"beam", r"reinforcement", r"corrosion"],
    "Ceiling / Hall": [r"\bceiling\b", r"\bhall\b"],
    "Staircase": [r"staircase"],
    "Plaster": [r"\bplaster\b"],
}

def classify_text(text: str) -> list:
    text_lower = text.lower()
    matched_areas = []
    for area, patterns in AREA_KEYWORDS.items():
        for pat in patterns:
            if re.search(pat, text_lower):
                matched_areas.append(area)
                break
    return matched_areas if matched_areas else ["General / Unclassified"]


def classify_document(extracted_json_path: str, out_path: str):
    with open(extracted_json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    area_map = {}  # area -> list of {page_number, text, images}

    for page in data["pages"]:
        areas = classify_text(page["text"])
        for area in areas:
            area_map.setdefault(area, []).append({
                "page_number": page["page_number"],
                "text": page["text"],
                "images": page["images"]
            })

    result = {
        "source_file": data["source_file"],
        "areas": area_map
    }

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print(f"[OK] Classified into {len(area_map)} areas: {list(area_map.keys())}")
    print(f"[OK] Saved to {out_path}")
    return result


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python classify.py <extracted_json> <output_json>")
        sys.exit(1)

    classify_document(sys.argv[1], sys.argv[2])
