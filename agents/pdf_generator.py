import io
import json
import os
import re
from groq import Groq
from datetime import datetime
from playwright.sync_api import sync_playwright
import matplotlib.pyplot as plt
import re
import base64

GROQ_MODEL = "llama-3.3-70b-versatile"


def _image_to_base64(path):

    with open(path, "rb") as f:

        return base64.b64encode(
            f.read()
        ).decode("utf-8")

def _create_chart(metrics):

    labels = []
    values = []

    for metric in metrics:

        label = metric.get("label", "")
        value = str(metric.get("value", ""))

        # only growth/margin/rate metrics
        if (
            "rate" in label.lower()
            or "margin" in label.lower()
            or "%" in value
        ):

            match = re.search(r"-?\d+\.?\d*", value)

            if match:

                labels.append(label)
                values.append(float(match.group()))

    if len(values) < 2:
        return None

    chart_path = "metrics_chart.png"

    plt.figure(figsize=(10,5))

    plt.bar(labels, values)

    plt.ylabel("Percentage")

    plt.title("Growth and Margin Metrics")

    plt.xticks(rotation=30, ha="right")

    plt.tight_layout()

    plt.savefig(chart_path)

    plt.close()

    return chart_path



def _generate_summary(data: dict) -> dict:
    """Call Groq to generate executive summary and key observations."""
    client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

    prompt = f"""
        Analyze the following report data.

        Return ONLY valid JSON.

        Format:

        {{
            "executive_summary": "2-3 paragraph summary",
            "overall_assessment": "Strong / Moderate / Weak",
            "key_observations": [
                "Observation 1",
                "Observation 2",
                "Observation 3"
            ],
            "recommendations": [
                "Recommendation 1",
                "Recommendation 2",
                "Recommendation 3"
            ]
        }}

        Data:
        {json.dumps(data, indent=2)}

        Do not return markdown.
        Do not return explanations.
        Return JSON only.
        """
    
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        temperature=0.3,
        messages=[
            {
                "role": "system",
                "content": "You are a senior business analyst."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    raw = response.choices[0].message.content.strip()
    raw = raw.replace("```json", "")
    raw = raw.replace("```", "")
    raw = raw.strip()

    return json.loads(raw)


def _html_to_pdf(html_content: str, pdf_filename: str):
    """Convert HTML to PDF using Playwright headless browser."""
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()

        page.set_content(
            html_content,
            wait_until="domcontentloaded"
        )

        page.pdf(
            path=pdf_filename,
            format="A4",
            print_background=True,
            display_header_footer=True,
            header_template="<div></div>",
            footer_template="""
            <div style="
                width:100%;
                text-align:center;
                font-size:10px;
                color:gray;
            ">
                Page <span class="pageNumber"></span>
                of
                <span class="totalPages"></span>
            </div>
            """
        )

        browser.close()


def _build_html_report(data: dict, summary: dict, chart_path=None) -> str:
    """Build a professional HTML report with metrics, observations, and recommendations."""
    metrics = data.get("metrics", [])
    takeaways = data.get("key_takeaways", [])


    chart_html = ""

    if chart_path:

        image_b64 = _image_to_base64(chart_path)

        chart_html = f"""
        <div class="section">

            <div class="section-title">
                Performance Visualization
            </div>

            <img
                src="data:image/png;base64,{image_b64}"
                style="
                    width:100%;
                    max-width:700px;
                    display:block;
                    margin:auto;
                    border:1px solid #e5e7eb;
                    border-radius:8px;
                "
            >

        </div>
        """

    # Build metrics grid (3 columns)
    metrics_html = ""
    for i, metric in enumerate(metrics):
        if i % 3 == 0:
            metrics_html += "<tr>"

        metrics_html += f"""
        <td style="padding:10px;width:33%;">
            <div class="metric-card">
                <div class="metric-name">
                    {metric.get('label','')}
                </div>
                <div class="metric-value">
                    {metric.get('value','')}
                </div>
            </div>
        </td>
        """

        if i % 3 == 2:
            metrics_html += "</tr>"

    if len(metrics) % 3 != 0:
        metrics_html += "</tr>"

    # Build observations list
    observations_html = ""
    for observation in summary.get("key_observations", []):
        observations_html += f"<li>{observation}</li>"

    # Build recommendations list
    recommendations_html = ""
    for recommendation in summary.get("recommendations", []):
        recommendations_html += f"<li>{recommendation}</li>"

    # Build takeaways
    takeaways_html = ""
    for takeaway in takeaways:
        takeaways_html += f'<div class="takeaway">• {takeaway}</div>'

    return f"""
<!DOCTYPE html>
<html>
<head>
<style>

@page {{
    size:A4;
    margin:20mm;
}}

body {{
    font-family: "Segoe UI", Arial, sans-serif;
    color:#1f2937;
    background:white;
    line-height:1.6;
}}

.cover {{
    text-align:center;
    padding-top:250px;
}}

.report-title {{
    font-size:32px;
    font-weight:bold;
    color:#1e3a8a;
}}

.date {{
    color:#666;
    margin-top:20px;
}}

.section {{
    margin-top:30px;
}}

.section-title {{
    font-size:20px;
    font-weight:bold;
    color:#1e3a8a;
    border-bottom:2px solid #2563eb;
    padding-bottom:5px;
    margin-bottom:15px;
}}

.metric-card {{
    background:white;
    border-radius:12px;
    padding:20px;
    text-align:center;
    border:1px solid #e5e7eb;
    box-shadow:0 4px 12px rgba(0,0,0,0.08);
}}

.metric-name {{
    color:#6b7280;
    font-size:11px;
    font-weight:600;
    line-height:1.4;
    min-height:45px;
}}

.metric-value {{
    margin-top:12px;
    font-size:26px;
    font-weight:bold;
    color:#1e3a8a;
}}

.takeaway {{
    background:#eff6ff;
    border-left:4px solid #2563eb;
    padding:12px;
    margin-bottom:10px;
    border-radius:4px;
}}

.summary-box {{
    background:#f8fafc;
    border:1px solid #e5e7eb;
    padding:15px;
    border-radius:6px;
}}

.assessment-box {{
    margin-top:15px;
    padding:12px;
    background:#dbeafe;
    border-left:5px solid #2563eb;
    font-weight:bold;
    border-radius:4px;
}}

ul {{
    padding-left: 25px;
}}

li {{
    margin-bottom: 10px;
    line-height: 1.6;
}}

table {{
    width:100%;
}}

</style>
</head>
<body>

<div class="cover">
    <div class="report-title">
        {data.get("report_title","Report")}
    </div>
    <div style="font-size:18px;color:#6b7280;margin-top:10px;">
        Executive Performance Report
    </div>
    <div class="date">
        Generated on {datetime.now().strftime("%d %B %Y")}
    </div>
</div>

<div style="page-break-after:always;"></div>

<div class="section">
    <div class="section-title">Executive Summary</div>
    <div class="summary-box">
        {summary.get("executive_summary", "")}
    </div>
    <div class="assessment-box">
        Overall Assessment: {summary.get("overall_assessment", "N/A")}
    </div>
</div>

<div class="section">
    <div class="section-title">Key Observations</div>
    <ul>
        {observations_html}
    </ul>
</div>

<div class="section">
    <div class="section-title">Recommendations</div>
    <ul>
        {recommendations_html}
    </ul>
</div>

{chart_html}

<div class="section">
    <div class="section-title">Key Metrics</div>
    <table>
        {metrics_html}
    </table>
</div>

<div class="section">
    <div class="section-title">Key Takeaways</div>
    {takeaways_html}
</div>

</body>
</html>
"""


def run_pdf_generator(structured_json_str: str) -> str:
    """Subagent 3: Generate executive summary → Build HTML → Render PDF with Playwright."""
    clean_str = structured_json_str.replace("```json", "").replace("```", "").strip()
    try:
        data = json.loads(clean_str)
    except Exception as e:
        return f"PDF Error: Failed to parse structural data. {str(e)}"

    try:
        print("  🎨 [pdf_generator] Generating executive summary via Groq...")
        summary = _generate_summary(data)

        chart_path = _create_chart(
            data.get("metrics", [])
        )
        print("Chart path:", chart_path)

        print("  🎨 [pdf_generator] Building HTML report...")
        html_out = _build_html_report(data=data, summary=summary, chart_path=chart_path)

        pdf_filename = "Financial_Performance_Report.pdf"
        print("  🎨 [pdf_generator] Rendering PDF with Playwright...")
        _html_to_pdf(html_out, pdf_filename)

        return f"Success: PDF generated as '{pdf_filename}'."

    except Exception as e:
        return f"PDF Error: {str(e)}"