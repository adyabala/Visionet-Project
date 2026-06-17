# PPT Generator — Reference Skill

This file is a developer reference. ppt_generator.py does NOT call an LLM —
it is pure Python (python-pptx). No system prompt is needed.

## Input Contract
Function signature: run_ppt_generator(structured_json_str: str) -> str

Expected JSON keys:
- "report_title"   : str  — shown on the title slide
- "metrics"        : list — [{"label": str, "value": str}, ...]
- "key_takeaways"  : list — [str, ...]

## Slide Structure (3 slides)
Slide 1 — layouts[0] Title Slide
  - Title     : report_title
  - Subtitle  : "Automated Executive Performance Briefing"

Slide 2 — layouts[6] Blank (custom table slide)
  - Textbox   : "Key Financial Performance Indicators", 28pt bold
                position: left=0.5", top=0.5", width=9", height=0.8"
  - Table     : len(metrics)+1 rows x 2 cols
                position: left=0.5", top=1.5", width=9", height=rows*0.5"
                Header row: "Performance Metric" | "Value"
                Data rows : metric["label"] | metric["value"]

Slide 3 — layouts[1] Title + Content
  - Title     : "Strategic Insights & Takeaways"
  - Body      : "Summary points:" followed by one paragraph per key_takeaway

## Return Values
Success : "Success: Presentation generated as 'Performance_Presentation.pptx'."
Failure : "PPTX Error: Failed to parse structural data. <exception>"

## Dependencies
python-pptx >= 0.6.21