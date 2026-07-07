"""
Step 4: LLM Generation
-----------------------
For each area in the merged data, calls a free Groq-hosted model to produce
a strict JSON object matching the DDR schema required by the assignment.
The prompt is designed to:
  - forbid inventing facts
  - force "Not Available" when data is missing
  - explicitly flag conflicts between inspection vs thermal findings
  - keep language client-friendly (no jargon)

Get a free API key (no card required) at: https://console.groq.com/keys

Usage (Mac/Linux):
    export GROQ_API_KEY=gsk_...
Usage (Windows PowerShell):
    $env:GROQ_API_KEY="gsk_..."
Usage (Windows cmd):
    set GROQ_API_KEY=gsk_...

    python generate_sections.py output/merged.json output/ddr_sections.json
"""

import sys
import json
import os
from openai import OpenAI

# Groq offers a free tier (no credit card required) with an OpenAI-compatible API.
# Get a free key at: https://console.groq.com/keys
client = OpenAI(
    api_key=os.environ.get("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)

# Free, fast, strong open model hosted on Groq
MODEL_NAME = "llama-3.3-70b-versatile"

SYSTEM_PROMPT = """You are an assistant that converts raw building-inspection notes \
into a structured Detailed Diagnostic Report (DDR) section for ONE area of a property.

STRICT RULES (do not violate):
1. Only use facts present in the provided inspection_text and thermal_text. Never invent details.
2. If a required field has no supporting text, output exactly: "Not Available"
3. If inspection_text and thermal_text disagree or seem inconsistent, do NOT silently pick one.
   Write both observations and explicitly state: "Conflicting information: ..."
4. Use plain, client-friendly language. No engineering jargon without a short explanation.
5. Do not repeat the same observation twice within a section.
6. severity must be one of: "Low", "Moderate", "High", "Not Available"
7. Output must be valid JSON only, matching the schema given. No markdown, no commentary.
"""

USER_PROMPT_TEMPLATE = """AREA: {area_name}

INSPECTION REPORT TEXT (raw, may contain unrelated boilerplate -- extract only what's relevant to {area_name}):
---
{inspection_text}
---

THERMAL REPORT TEXT (raw, temperature readings / thermal notes if any):
---
{thermal_text}
---

Produce a JSON object with exactly these fields:
{{
  "area": "{area_name}",
  "observation_summary": "...",
  "probable_root_cause": "...",
  "severity": "Low | Moderate | High | Not Available",
  "severity_reasoning": "...",
  "recommended_actions": "...",
  "additional_notes": "...",
  "missing_or_unclear": "..."
}}
"""


def generate_area_section(area_name: str, area_data: dict) -> dict:
    inspection_text = "\n".join(area_data["inspection_text"]) or "Not Available"
    thermal_text = "\n".join(area_data["thermal_text"]) or "Not Available"

    user_prompt = USER_PROMPT_TEMPLATE.format(
        area_name=area_name,
        inspection_text=inspection_text[:6000],  # guard against huge pages
        thermal_text=thermal_text[:6000],
    )

    response = client.chat.completions.create(
        model=MODEL_NAME,
        max_tokens=1000,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    )

    raw_text = response.choices[0].message.content.strip()
    # Defensive parsing: strip accidental code fences
    raw_text = raw_text.replace("```json", "").replace("```", "").strip()

    try:
        parsed = json.loads(raw_text)
    except json.JSONDecodeError:
        parsed = {
            "area": area_name,
            "observation_summary": "Not Available",
            "probable_root_cause": "Not Available",
            "severity": "Not Available",
            "severity_reasoning": "Model output could not be parsed as JSON.",
            "recommended_actions": "Not Available",
            "additional_notes": "Parsing error -- raw model output logged for review.",
            "missing_or_unclear": raw_text[:500],
        }

    # Attach images regardless of what the LLM said (images are handled deterministically)
    parsed["inspection_images"] = area_data["inspection_images"]
    parsed["thermal_images"] = area_data["thermal_images"]

    return parsed


def generate_all_sections(merged_path: str, out_path: str):
    with open(merged_path, "r", encoding="utf-8") as f:
        merged = json.load(f)

    sections = []
    for area_name, area_data in merged.items():
        print(f"[..] Generating section for: {area_name}")
        section = generate_area_section(area_name, area_data)
        sections.append(section)

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(sections, f, indent=2, ensure_ascii=False)

    print(f"[OK] Generated {len(sections)} sections -> {out_path}")
    return sections


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python generate_sections.py <merged.json> <output.json>")
        sys.exit(1)

    generate_all_sections(sys.argv[1], sys.argv[2])