"""
Step 3: Merge
--------------
Combines the classified Inspection Report data and Thermal Report data
into a single per-area bundle. This is pure data merging (no LLM yet) --
it just makes sure every area has: inspection text, thermal text, and
all associated images from both sources, ready to hand to the LLM.

Usage:
    python merge.py output/classified_inspection.json output/classified_thermal.json output/merged.json
"""

import sys
import json


def merge_areas(inspection_path: str, thermal_path: str, out_path: str):
    with open(inspection_path, "r", encoding="utf-8") as f:
        inspection = json.load(f)
    with open(thermal_path, "r", encoding="utf-8") as f:
        thermal = json.load(f)

    all_areas = set(inspection["areas"].keys()) | set(thermal["areas"].keys())
    merged = {}

    for area in all_areas:
        insp_entries = inspection["areas"].get(area, [])
        therm_entries = thermal["areas"].get(area, [])

        merged[area] = {
            "inspection_text": [e["text"] for e in insp_entries],
            "inspection_images": [img for e in insp_entries for img in e["images"]],
            "thermal_text": [e["text"] for e in therm_entries],
            "thermal_images": [img for e in therm_entries for img in e["images"]],
            "has_inspection_data": len(insp_entries) > 0,
            "has_thermal_data": len(therm_entries) > 0,
        }

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(merged, f, indent=2, ensure_ascii=False)

    print(f"[OK] Merged {len(merged)} areas -> {out_path}")
    for area, d in merged.items():
        print(f"   - {area}: inspection={d['has_inspection_data']}, thermal={d['has_thermal_data']}")

    return merged


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python merge.py <inspection_classified.json> <thermal_classified.json> <output.json>")
        sys.exit(1)

    merge_areas(sys.argv[1], sys.argv[2], sys.argv[3])
