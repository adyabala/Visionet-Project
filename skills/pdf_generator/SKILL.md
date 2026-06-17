# PDF Generator — Reference Skill

This file is a developer reference. pdf_generator.py does NOT call an LLM —
it is pure Python (ReportLab). No system prompt is needed.

## Input Contract
Function signature: run_pdf_generator(structured_json_str: str) -> str

Expected JSON keys:
- "report_title"   : str  — document H1 title
- "metrics"        : list — [{"label": str, "value": str}, ...]
- "key_takeaways"  : list — [str, ...]

## Document Layout (3 sections, in order)
1. Title            — report_title, 22pt Helvetica-Bold, color #1A365D
2. Metrics table    — two columns: "Financial Metric Indicator" | "Reported Value"
                      Header row bg #1A365D (white text), alternating rows #F7FAFC / white
                      Column widths: 300pt (label) | 200pt (value)
3. Key takeaways    — bulleted list, 10pt Helvetica, color default

## Page Settings
- Size: Letter (8.5" x 11")
- Margins: 40pt all sides
- Output file: Financial_Performance_Report.pdf (written to working directory)

## Return Values
Success : "Success: PDF generated layout locally as 'Financial_Performance_Report.pdf'."
Failure : "PDF Error: Failed to parse structural data. <exception>"

## Dependencies
reportlab >= 4.0