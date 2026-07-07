"""
Step 5: Report Assembly
------------------------
Takes the LLM-generated per-area sections (with images) and renders a
single client-facing HTML report matching the DDR structure required:

  1. Property Issue Summary
  2. Area-wise Observations (with images)
  3. Probable Root Cause
  4. Severity Assessment (with reasoning)
  5. Recommended Actions
  6. Additional Notes
  7. Missing or Unclear Information

Usage:
    python render_report.py output/ddr_sections.json output/Final_DDR.html
"""

import sys
import json
import os
from jinja2 import Template

TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Detailed Diagnostic Report</title>
<style>
  body { font-family: Arial, sans-serif; max-width: 900px; margin: 40px auto; color: #222; }
  h1 { color: #d97706; border-bottom: 3px solid #d97706; padding-bottom: 8px; }
  h2 { color: #1f2937; margin-top: 40px; border-left: 5px solid #d97706; padding-left: 10px; }
  .area-block { background: #f9fafb; padding: 20px; border-radius: 8px; margin-bottom: 25px; }
  .label { font-weight: bold; color: #374151; }
  .severity-High { color: #b91c1c; font-weight: bold; }
  .severity-Moderate { color: #b45309; font-weight: bold; }
  .severity-Low { color: #15803d; font-weight: bold; }
  .severity-NotAvailable { color: #6b7280; font-style: italic; }
  img { max-width: 300px; margin: 8px; border: 1px solid #ddd; border-radius: 4px; }
  .missing { color: #b91c1c; }
  .summary-box { background: #fffbeb; border: 1px solid #fbbf24; padding: 15px; border-radius: 8px; }
</style>
</head>
<body>

<h1>Detailed Diagnostic Report (DDR)</h1>

<div class="summary-box">
  <p class="label">Property Issue Summary</p>
  <p>This report covers {{ sections|length }} inspected area(s). Findings below combine
  visual inspection observations with thermal imaging data where available. Any area
  lacking sufficient data is explicitly marked "Not Available" rather than assumed.</p>
</div>

{% for s in sections %}
<div class="area-block">
  <h2>{{ s.area }}</h2>

  <p><span class="label">Observation:</span> {{ s.observation_summary }}</p>

  <p><span class="label">Probable Root Cause:</span> {{ s.probable_root_cause }}</p>

  <p><span class="label">Severity:</span>
    <span class="severity-{{ s.severity | replace(' ', '') }}">{{ s.severity }}</span>
    -- {{ s.severity_reasoning }}
  </p>

  <p><span class="label">Recommended Actions:</span> {{ s.recommended_actions }}</p>

  <p><span class="label">Additional Notes:</span> {{ s.additional_notes }}</p>

  <p class="missing"><span class="label">Missing / Unclear Information:</span> {{ s.missing_or_unclear }}</p>

  <div class="images">
    {% if s.inspection_images %}
      <p class="label">Inspection Images:</p>
      {% for img in s.inspection_images %}<img src="{{ img }}">{% endfor %}
    {% else %}
      <p><em>Image Not Available (inspection)</em></p>
    {% endif %}

    {% if s.thermal_images %}
      <p class="label">Thermal Images:</p>
      {% for img in s.thermal_images %}<img src="{{ img }}">{% endfor %}
    {% else %}
      <p><em>Image Not Available (thermal)</em></p>
    {% endif %}
  </div>
</div>
{% endfor %}

</body>
</html>
"""


def render_report(sections_path: str, out_html_path: str):
    with open(sections_path, "r", encoding="utf-8") as f:
        sections = json.load(f)

    template = Template(TEMPLATE)
    html = template.render(sections=sections)

    with open(out_html_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"[OK] Final DDR rendered -> {out_html_path}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python render_report.py <ddr_sections.json> <output.html>")
        sys.exit(1)

    render_report(sys.argv[1], sys.argv[2])
