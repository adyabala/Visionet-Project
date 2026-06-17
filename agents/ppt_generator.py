import json
import os
import re
from groq import Groq
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

GROQ_MODEL = "llama-3.3-70b-versatile"

_PPT_SYSTEM_PROMPT = """You are an expert presentation designer specialising in executive slide decks.

Given a JSON data payload, output a JSON slide specification that python-pptx will use to build slides.

Return ONLY a valid JSON object — no markdown fences, no explanation — with this exact structure:
{
  "theme": {
    "primary":   "#hex",
    "secondary": "#hex",
    "accent":    "#hex",
    "text_dark": "#hex",
    "text_light": "#hex",
    "bg_light":  "#hex"
  },
  "slides": [
    {
      "type": "cover",
      "title": "...",
      "subtitle": "...",
      "meta": "..."
    },
    {
      "type": "summary",
      "title": "Executive Summary",
      "content": "2-3 sentence summary of the key findings"
    },
    {
      "type": "dashboard",
      "heading": "Key Performance Indicators",
      "kpis": [
        {"label": "...", "value": "..."},
        {"label": "...", "value": "..."}
      ]
    },
    {
      "type": "metrics",
      "heading": "Detailed Metrics",
      "rows": [
        {"label": "...", "value": "..."}
      ]
    },
    {
      "type": "takeaways",
      "heading": "Key Takeaways",
      "points": ["...", "..."]
    }
  ]
}

Rules:
- Choose colours appropriate to the domain inferred from the report title
  - Financial/corporate: navy + blue
  - Healthcare: teal + green
  - Sales: coral + amber
  - Tech: purple + blue
- The cover slide subtitle must be compelling (not just "Executive Briefing")
- The summary content should be 2-3 sentences capturing the essence of the report
- The dashboard should highlight the 4-6 most important KPIs (not all metrics)
- Include ALL metrics and ALL key_takeaways from the input — never omit any
- Output ONLY the JSON object"""

_PPT_USER_TEMPLATE = """Generate a slide deck specification for this report data:

{data_json}

The deck must cover all {metric_count} metrics and all {takeaway_count} key takeaways.
Infer the domain and tone from the report_title.
Output ONLY the JSON spec with no explanation."""


def _call_groq_for_slide_spec(data: dict) -> dict:
    """Ask Groq to generate a bespoke slide spec."""
    client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

    user_prompt = _PPT_USER_TEMPLATE.format(
        data_json      = json.dumps(data, indent=2),
        metric_count   = len(data.get("metrics", [])),
        takeaway_count = len(data.get("key_takeaways", [])),
    )

    response = client.chat.completions.create(
        model       = GROQ_MODEL,
        temperature = 0.2,
        max_tokens  = 2048,
        messages    = [
            {"role": "system", "content": _PPT_SYSTEM_PROMPT},
            {"role": "user",   "content": user_prompt},
        ],
    )
    raw = response.choices[0].message.content.strip()
    raw = re.sub(r"^```[a-zA-Z]*\n?", "", raw)
    raw = re.sub(r"\n?```$",          "", raw)
    return json.loads(raw.strip())


# ── Helper functions for python-pptx ────────────────────────────

def _hex(h: str) -> RGBColor:
    """Convert hex color string to RGBColor."""
    h = h.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _set_cell_bg(cell, rgb: RGBColor):
    """Set cell background color."""
    from pptx.oxml.ns import qn
    from lxml import etree
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    sf   = etree.SubElement(tcPr, qn("a:solidFill"))
    sc   = etree.SubElement(sf, qn("a:srgbClr"))
    sc.set("val", f"{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}")


def _cell_text(cell, text, bold=False, size_pt=11,
               color: RGBColor = None, align=PP_ALIGN.LEFT):
    """Add formatted text to a cell."""
    tf = cell.text_frame
    tf.word_wrap = True
    p  = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text      = str(text)
    run.font.bold = bold
    run.font.size = Pt(size_pt)
    if color:
        run.font.color.rgb = color


def _add_textbox(slide, left, top, width, height,
                 text, bold=False, size_pt=12,
                 color: RGBColor = None, align=PP_ALIGN.LEFT, wrap=True):
    """Add a text box to the slide."""
    txb = slide.shapes.add_textbox(
        Inches(left), Inches(top), Inches(width), Inches(height)
    )
    tf  = txb.text_frame
    tf.word_wrap = wrap
    p   = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text      = str(text)
    run.font.bold = bold
    run.font.size = Pt(size_pt)
    if color:
        run.font.color.rgb = color
    return txb


def _solid_shape(slide, left, top, width, height, rgb: RGBColor):
    """Add a solid colored rectangle shape."""
    shape = slide.shapes.add_shape(
        1, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb
    shape.line.fill.background()
    return shape


# ── Slide builders ──────────────────────────────────────────────

def _build_cover(prs, spec: dict, theme: dict):
    """Build the cover slide."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = _hex(theme["primary"])

    pri   = _hex(theme["primary"])
    acc   = _hex(theme["accent"])
    light = _hex(theme["text_light"])

    # Accent line at bottom
    _solid_shape(slide, 0, 6.8, 10, 0.08, acc)

    # Title
    _add_textbox(slide, 0.7, 1.0, 8.6, 1.8,
                 spec.get("title", "Report"),
                 bold=True, size_pt=28, color=light, align=PP_ALIGN.LEFT)
    # Subtitle
    _add_textbox(slide, 0.7, 2.9, 8.6, 0.6,
                 spec.get("subtitle", ""),
                 size_pt=13, color=acc, align=PP_ALIGN.LEFT)
    # Meta
    _add_textbox(slide, 0.7, 5.3, 8.6, 0.4,
                 spec.get("meta", ""),
                 size_pt=9, color=_hex(theme.get("bg_light", "#A0AEC0")),
                 align=PP_ALIGN.LEFT)


def _build_summary(prs, spec: dict, theme: dict):
    """Build the executive summary slide."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    pri  = _hex(theme["primary"])
    dark = _hex(theme["text_dark"])

    # Heading
    _add_textbox(slide, 0.5, 0.3, 9, 0.5,
                 spec.get("title", "Executive Summary"),
                 bold=True, size_pt=22, color=pri)

    # Divider line
    _solid_shape(slide, 0.5, 0.8, 9, 0.03, pri)

    # Content
    _add_textbox(slide, 0.7, 1.2, 8.3, 4.5,
                 spec.get("content", ""),
                 size_pt=14, color=dark)


def _build_dashboard(prs, spec: dict, theme: dict):
    """Build the KPI dashboard slide."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    pri  = _hex(theme["primary"])
    dark = _hex(theme["text_dark"])
    light = _hex(theme["bg_light"])

    # Heading
    _add_textbox(slide, 0.5, 0.3, 9, 0.5,
                 spec.get("heading", "Key Performance Indicators"),
                 bold=True, size_pt=22, color=pri)

    kpis = spec.get("kpis", [])

    # Position 6 KPI cards (3 rows × 2 cols or 2 rows × 3 cols)
    positions = [
        (0.5, 1.2),
        (3.4, 1.2),
        (6.3, 1.2),
        (0.5, 3.3),
        (3.4, 3.3),
        (6.3, 3.3),
    ]

    for i, kpi in enumerate(kpis[:6]):
        x, y = positions[i]

        # Card background
        card = slide.shapes.add_shape(
            1,
            Inches(x),
            Inches(y),
            Inches(2.5),
            Inches(1.5)
        )
        card.fill.solid()
        card.fill.fore_color.rgb = light

        # KPI label
        _add_textbox(slide, x + 0.1, y + 0.15, 2.3, 0.5,
                     kpi.get("label", ""),
                     size_pt=10, color=dark)

        # KPI value
        _add_textbox(slide, x + 0.1, y + 0.65, 2.3, 0.5,
                     kpi.get("value", ""),
                     bold=True, size_pt=18, color=pri)


def _build_metrics(prs, spec: dict, theme: dict):
    """Build the detailed metrics slide."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    pri   = _hex(theme["primary"])
    sec   = _hex(theme["secondary"])
    dark  = _hex(theme["text_dark"])
    light = _hex(theme["text_light"])
    bg    = _hex(theme["bg_light"])

    # Heading
    _add_textbox(slide, 0.5, 0.25, 9, 0.55,
                 spec.get("heading", "Key Metrics"),
                 bold=True, size_pt=20, color=pri)

    # Divider
    _solid_shape(slide, 0.5, 0.82, 9, 0.04, sec)

    rows_data = spec.get("rows", [])
    rows      = len(rows_data) + 1
    row_h     = Inches(0.4)

    # Table
    tbl = slide.shapes.add_table(
        rows, 2,
        Inches(0.5), Inches(0.98),
        Inches(9.0), row_h * rows
    ).table
    tbl.columns[0].width = Inches(6.5)
    tbl.columns[1].width = Inches(2.5)

    # Header row
    _set_cell_bg(tbl.cell(0, 0), pri)
    _set_cell_bg(tbl.cell(0, 1), pri)
    _cell_text(tbl.cell(0, 0), "Performance Metric",
               bold=True, size_pt=10, color=light)
    _cell_text(tbl.cell(0, 1), "Value",
               bold=True, size_pt=10, color=light, align=PP_ALIGN.RIGHT)

    # Data rows
    for i, row in enumerate(rows_data):
        row_bg = bg if i % 2 == 0 else _hex("#FFFFFF")
        _set_cell_bg(tbl.cell(i+1, 0), row_bg)
        _set_cell_bg(tbl.cell(i+1, 1), row_bg)
        _cell_text(tbl.cell(i+1, 0), row.get("label", ""), size_pt=10, color=dark)
        _cell_text(tbl.cell(i+1, 1), row.get("value", ""),
                   bold=True, size_pt=10, color=sec, align=PP_ALIGN.RIGHT)


def _build_takeaways(prs, spec: dict, theme: dict):
    """Build the key takeaways slide."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    pri  = _hex(theme["primary"])
    sec  = _hex(theme["secondary"])
    dark = _hex(theme["text_dark"])
    grid = _hex("#E2E8F0")

    # Heading
    _add_textbox(slide, 0.5, 0.25, 9, 0.55,
                 spec.get("heading", "Key Takeaways"),
                 bold=True, size_pt=20, color=pri)

    # Divider
    _solid_shape(slide, 0.5, 0.82, 9, 0.04, sec)

    # Takeaway points
    for i, point in enumerate(spec.get("points", [])):
        y = 1.05 + i * 0.9

        # Bullet dot
        dot = slide.shapes.add_shape(1,
            Inches(0.5), Inches(y + 0.2),
            Inches(0.11), Inches(0.11))
        dot.fill.solid()
        dot.fill.fore_color.rgb = sec
        dot.line.fill.background()

        # Text
        _add_textbox(slide, 0.75, y, 8.75, 0.75,
                     point, size_pt=11, color=dark)

        # Divider (skip last)
        if i < len(spec.get("points", [])) - 1:
            div = slide.shapes.add_shape(1,
                Inches(0.5), Inches(y + 0.8),
                Inches(9), Inches(0.01))
            div.fill.solid()
            div.fill.fore_color.rgb = grid
            div.line.fill.background()


def run_ppt_generator(structured_json_str: str) -> str:
    """Subagent 4: Groq designs slide spec → python-pptx renders PPTX."""
    clean_str = structured_json_str.replace("```json", "").replace("```", "").strip()
    try:
        data = json.loads(clean_str)
    except Exception as e:
        return f"PPTX Error: Failed to parse structural data. {str(e)}"

    try:
        print("  🎨 [ppt_generator] Calling Groq API to design bespoke slide spec...")
        spec  = _call_groq_for_slide_spec(data)
        theme = spec.get("theme", {
            "primary":    "#1A365D",
            "secondary":  "#2B6CB0",
            "accent":     "#90CDF4",
            "text_dark":  "#2D3748",
            "text_light": "#FFFFFF",
            "bg_light":   "#F7FAFC",
        })
        print(f"  🎨 [ppt_generator] Slide spec received. Building deck...")

        prs = Presentation()
        prs.slide_width  = Inches(10)
        prs.slide_height = Inches(7.5)

        # Build slides based on spec
        for slide_spec in spec.get("slides", []):
            stype = slide_spec.get("type")

            if stype == "cover":
                _build_cover(prs, slide_spec, theme)
            elif stype == "summary":
                _build_summary(prs, slide_spec, theme)
            elif stype == "dashboard":
                _build_dashboard(prs, slide_spec, theme)
            elif stype == "metrics":
                _build_metrics(prs, slide_spec, theme)
            elif stype == "takeaways":
                _build_takeaways(prs, slide_spec, theme)

        ppt_filename = "Performance_Presentation.pptx"
        prs.save(ppt_filename)
        return f"Success: Presentation generated as '{ppt_filename}'."

    except Exception as e:
        return f"PPTX Error: {str(e)}"