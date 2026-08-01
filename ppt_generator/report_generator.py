import os
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_elements(num_pages)
            super().showPage()
        super().save()

    def draw_page_elements(self, page_count):
        # Suppress headers/footers on cover page (page 1)
        if self._pageNumber == 1:
            return

        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748b"))

        # Retrieve metadata stored on the canvas by doc builder
        company_name = getattr(self, "company_name", "FinAI Platform")
        report_title = getattr(self, "report_title", "Investment Report")
        confidentiality = getattr(self, "confidentiality_label", "CONFIDENTIAL")

        # Draw running header
        self.drawString(54, 750, f"{company_name}  |  {report_title}")
        self.setStrokeColor(colors.HexColor("#e2e8f0"))
        self.setLineWidth(0.5)
        self.line(54, 742, 558, 742)

        # Draw running footer
        self.drawString(54, 40, confidentiality)
        self.drawRightString(558, 40, f"Page {self._pageNumber} of {page_count}")
        self.restoreState()


def generate_investment_report(data, output_stream):
    """
    Natively generates a highly professional PDF using ReportLab Platypus elements.
    """
    m = data.get("metadata", {})
    es = data.get("executiveSummary", {})
    fm = data.get("financialMetrics", {})
    val = data.get("valuation", {})
    ma = data.get("marketAnalysis", {})
    qi = data.get("qualitativeInsights", {})
    ai = data.get("aiInsights", {})
    risks = data.get("riskAssessment", [])
    recs = data.get("recommendations", [])
    audit = data.get("auditTrail", [])

    # Setup document document template
    doc = SimpleDocTemplate(
        output_stream,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=72,
        bottomMargin=72
    )

    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CoverTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=30,
        textColor=colors.HexColor("#ffffff"),
        spaceAfter=15
    )
    
    subtitle_style = ParagraphStyle(
        'CoverSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#94a3b8"),
        spaceAfter=40
    )
    
    h1_style = ParagraphStyle(
        'SectionH1',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=20,
        textColor=colors.HexColor("#0f172a"),
        spaceBefore=18,
        spaceAfter=10,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'SectionH2',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=15,
        textColor=colors.HexColor("#1e3a8a"),
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'ReportBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=14,
        textColor=colors.HexColor("#1e293b"),
        spaceAfter=8
    )

    bold_body_style = ParagraphStyle(
        'ReportBodyBold',
        parent=body_style,
        fontName='Helvetica-Bold'
    )
    
    th_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#0f172a")
    )
    
    td_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#1e293b")
    )

    td_bold_style = ParagraphStyle(
        'TableCellBold',
        parent=td_style,
        fontName='Helvetica-Bold'
    )
    
    italic_box_style = ParagraphStyle(
        'ItalicBox',
        parent=body_style,
        fontName='Helvetica-Oblique',
        textColor=colors.HexColor("#334155")
    )

    story = []

    # ==========================================
    # 1. COVER PAGE
    # ==========================================
    # Deep Blue background container simulated using table
    cover_data = [
        [Paragraph(m.get("logoText", "QD"), ParagraphStyle('CoverLogo', fontName='Helvetica-Bold', fontSize=28, textColor=colors.HexColor("#3b82f6")))],
        [Spacer(1, 40)],
        [Paragraph(m.get("companyName", "Quantum Dynamics Inc."), title_style)],
        [Paragraph("Investment Research Report", ParagraphStyle('CoverType', fontName='Helvetica', fontSize=16, textColor=colors.HexColor("#10b981"), spaceAfter=10))],
        [Paragraph(m.get("reportTitle", "Valuation Report"), subtitle_style)],
        [Spacer(1, 100)]
    ]
    
    # Metadata sub-table
    meta_table_data = [
        [Paragraph("REPORT DATE:", td_bold_style), Paragraph(m.get("reportDate", "2026-06-19"), td_style)],
        [Paragraph("GENERATED BY:", td_bold_style), Paragraph(m.get("generatedBy", "AI Agent"), td_style)],
        [Paragraph("MODEL VERSION:", td_bold_style), Paragraph(m.get("modelVersion", "v2.5"), td_style)],
        [Paragraph("CLASSIFICATION:", td_bold_style), Paragraph(m.get("confidentialityLabel", "CONFIDENTIAL"), ParagraphStyle('MetaConf', parent=td_style, textColor=colors.HexColor("#10b981"), fontName='Helvetica-Bold'))]
    ]
    meta_table = Table(meta_table_data, colWidths=[120, 300], hAlign='LEFT')
    meta_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor("#cbd5e1")),
    ]))
    
    cover_data.append([meta_table])

    cover_table = Table(cover_data, colWidths=[504])
    cover_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#0b1329")),
        ('TOPPADDING', (0, 0), (-1, -1), 100),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 100),
        ('LEFTPADDING', (0, 0), (-1, -1), 40),
        ('RIGHTPADDING', (0, 0), (-1, -1), 40),
    ]))
    
    story.append(cover_table)
    story.append(PageBreak())

    # ==========================================
    # 2. TABLE OF CONTENTS
    # ==========================================
    story.append(Paragraph("Table of Contents", h1_style))
    story.append(Spacer(1, 10))
    
    toc_items = [
        "1. Executive Summary",
        "2. Financial Performance & Key Metrics",
        "3. Valuation Analysis & DCF",
        "4. Market & Industry Landscape",
        "5. Qualitative Insights & Management Commentary",
        "6. Risk Assessment Matrix",
        "7. AI Generated Insights",
        "8. Audit Trail & Data Lineage"
    ]
    
    toc_data = []
    for idx, item in enumerate(toc_items):
        toc_data.append([
            Paragraph(item, ParagraphStyle('TOCItem', parent=body_style, fontSize=11, spaceAfter=8)),
            Paragraph(f"Page {idx + 3}", ParagraphStyle('TOCPage', parent=body_style, fontSize=11, alignment=2))
        ])
    
    toc_table = Table(toc_data, colWidths=[350, 154])
    toc_table.setStyle(TableStyle([
        ('LINEBELOW', (0, 0), (-1, -1), 0.5, colors.HexColor("#f1f5f9")),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(toc_table)
    story.append(PageBreak())

    # ==========================================
    # 3. EXECUTIVE SUMMARY
    # ==========================================
    story.append(Paragraph("1. Executive Summary", h1_style))
    
    # Thesis and Rec block in a side-by-side table
    summary_box_data = [
        [
            Paragraph(f"<b>Investment Thesis Summary:</b><br/>{es.get('investmentThesis', '')}", body_style),
            Table([
                [Paragraph("<b>RECOMMENDATION</b>", ParagraphStyle('RecLabel', fontSize=7, leading=9, textColor=colors.HexColor("#64748b"), alignment=1))],
                [Paragraph(es.get("recommendation", "BUY"), ParagraphStyle('RecVal', fontSize=14, leading=16, fontName='Helvetica-Bold', textColor=colors.HexColor("#10b981"), alignment=1))],
                [Paragraph("<b>TARGET PRICE</b>", ParagraphStyle('PriceLabel', fontSize=7, leading=9, textColor=colors.HexColor("#64748b"), alignment=1))],
                [Paragraph(es.get("targetPrice", "$0"), ParagraphStyle('PriceVal', fontSize=12, leading=14, fontName='Helvetica-Bold', textColor=colors.HexColor("#0f172a"), alignment=1))],
                [Paragraph(f"Confidence: {es.get('confidenceScore', 0)}%", ParagraphStyle('ConfVal', fontSize=8, leading=10, textColor=colors.HexColor("#3b82f6"), alignment=1))]
            ], colWidths=[130])
        ]
    ]
    summary_table = Table(summary_box_data, colWidths=[350, 154])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#eff6ff")),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ('LINELEFT', (0, 0), (0, 0), 4, colors.HexColor("#3b82f6")),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 10))
    
    story.append(Paragraph("Key Thesis Highlights", h2_style))
    for h in es.get("highlights", []):
        story.append(Paragraph(f"• {h}", body_style))
        
    story.append(Spacer(1, 15))

    # ==========================================
    # 4. FINANCIAL PERFORMANCE
    # ==========================================
    story.append(Paragraph("2. Financial Performance & Key Metrics", h1_style))
    story.append(Paragraph("The metrics from upstream data pipelines highlight growth tracks for the corporate targets:", body_style))
    
    # Financial metrics table
    fin_headers = [Paragraph("Performance KPI", th_style), Paragraph("FY2024 (A)", th_style), Paragraph("FY2025 (A)", th_style), Paragraph("FY2026 (E)", th_style), Paragraph("YoY growth", th_style)]
    fin_table_data = [fin_headers]
    
    for row in fm.get("kpis", []):
        fin_table_data.append([
            Paragraph(row.get("metric", ""), td_bold_style),
            Paragraph(row.get("fy24", ""), td_style),
            Paragraph(row.get("fy25", ""), td_style),
            Paragraph(row.get("fy26", ""), td_style),
            Paragraph(row.get("growth", ""), ParagraphStyle('GrowthCell', parent=td_bold_style, textColor=colors.HexColor("#10b981")))
        ])
        
    fin_table = Table(fin_table_data, colWidths=[180, 80, 80, 80, 84])
    fin_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#f8fafc")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(fin_table)
    
    for highlight in fm.get("highlights", []):
        story.append(Paragraph(f"• {highlight}", body_style))
        
    story.append(PageBreak())

    # ==========================================
    # 5. VALUATION ANALYSIS
    # ==========================================
    story.append(Paragraph("3. Valuation Analysis & DCF", h1_style))
    story.append(Paragraph(val.get("dcfResults", ""), body_style))
    
    story.append(Paragraph("Comparable Peer Multiples", h2_style))
    story.append(Paragraph(val.get("comparableAnalysis", ""), body_style))
    
    # Valuation Multiples table
    mult_table_data = [
        [Paragraph("Valuation Multiple", th_style), Paragraph("Calculated Value / Price", th_style)],
        [Paragraph("EV / EBITDA (Forward)", td_style), Paragraph("<b>24.2x</b>", td_style)],
        [Paragraph("EV / Sales", td_style), Paragraph("<b>8.8x</b>", td_style)],
        [Paragraph("Target Implied P/E", td_style), Paragraph("<b>60.1x</b>", td_style)],
        [Paragraph("Implied Fair Value Share Price", td_bold_style), Paragraph(f"<b>{val.get('fairValue', '')}</b>", ParagraphStyle('FairValCell', parent=td_bold_style, textColor=colors.HexColor("#10b981")))]
    ]
    mult_table = Table(mult_table_data, colWidths=[250, 254])
    mult_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#f8fafc")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(mult_table)
    story.append(Spacer(1, 10))
    
    story.append(Paragraph("Valuation Sensitivity Assumptions", h2_style))
    story.append(Paragraph(val.get("sensitivityAnalysis", ""), body_style))
    
    ass_table_data = [[Paragraph("Model Assumption Parameter", th_style), Paragraph("Assumed Value", th_style)]]
    for ass in val.get("assumptions", []):
        ass_table_data.append([
            Paragraph(ass.get("label", ""), td_style),
            Paragraph(ass.get("value", ""), td_bold_style)
        ])
    ass_table = Table(ass_table_data, colWidths=[300, 204])
    ass_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#f8fafc")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(ass_table)
    
    story.append(Spacer(1, 15))

    # ==========================================
    # 6. MARKET LANDSCAPE
    # ==========================================
    story.append(Paragraph("4. Market & Industry Landscape", h1_style))
    story.append(Paragraph(ma.get("overview", ""), body_style))
    
    story.append(Paragraph("Competitor Landscapes & Market Share", h2_style))
    story.append(Paragraph(f"Quantum Dynamics market share was validated by the Market Analysis Agent at <b>{ma.get('marketShare', '22.4%')}</b>.", body_style))
    
    comp_table_data = [
        [Paragraph("Competitor Company", th_style), Paragraph("Estimated Market Share", th_style)],
        [Paragraph("IBM Corp", td_style), Paragraph("31.5%", td_style)],
        [Paragraph("<b>Quantum Dynamics (QD)</b>", td_bold_style), Paragraph("<b>22.4%</b>", td_bold_style)],
        [Paragraph("D-Wave Systems", td_style), Paragraph("14.2%", td_style)],
        [Paragraph("Rigetti Computing", td_style), Paragraph("8.1%", td_style)],
    ]
    comp_table = Table(comp_table_data, colWidths=[250, 254])
    comp_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#f8fafc")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(comp_table)
    
    story.append(PageBreak())

    # ==========================================
    # 7. QUALITATIVE & MANAGEMENT
    # ==========================================
    story.append(Paragraph("5. Qualitative Insights & Management Commentary", h1_style))
    story.append(Paragraph("<b>Management Commentary Quote:</b>", h2_style))
    
    quote_data = [[Paragraph(f'"{qi.get("managementCommentary", "")}"', italic_box_style)]]
    quote_table = Table(quote_data, colWidths=[504])
    quote_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
        ('LINELEFT', (0, 0), (-1, -1), 3, colors.HexColor("#94a3b8")),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
    ]))
    story.append(quote_table)
    story.append(Spacer(1, 10))
    story.append(Paragraph(qi.get("strategicDirection", ""), body_style))
    
    story.append(Spacer(1, 15))

    # ==========================================
    # 8. RISK ASSESSMENT
    # ==========================================
    story.append(Paragraph("6. Risk Assessment Matrix", h1_style))
    story.append(Paragraph("The Risk Assessment Agent validated the following risk profiles and active mitigation procedures:", body_style))
    
    risk_headers = [Paragraph("Identified Risk", th_style), Paragraph("Category", th_style), Paragraph("Likelihood", th_style), Paragraph("Impact", th_style), Paragraph("Mitigation Plan", th_style)]
    risk_table_data = [risk_headers]
    for r in risks:
        risk_table_data.append([
            Paragraph(r.get("risk", ""), td_bold_style),
            Paragraph(r.get("category", ""), td_style),
            Paragraph(r.get("likelihood", ""), ParagraphStyle('LikeCell', parent=td_bold_style, textColor=colors.HexColor("#f59e0b"))),
            Paragraph(r.get("impact", ""), ParagraphStyle('ImpCell', parent=td_bold_style, textColor=colors.HexColor("#ef4444"))),
            Paragraph(r.get("mitigation", ""), td_style)
        ])
    risk_table = Table(risk_table_data, colWidths=[110, 80, 70, 64, 180])
    risk_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#f8fafc")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(risk_table)
    
    story.append(PageBreak())

    # ==========================================
    # 9. AI INSIGHTS
    # ==========================================
    story.append(Paragraph("7. AI Generated Insights", h1_style))
    
    ai_box_data = [
        [Paragraph("<b>System Reasoning Summary:</b>", ParagraphStyle('AIRHeader', fontName='Helvetica-Bold', fontSize=10, textColor=colors.HexColor("#15803d")))],
        [Paragraph(ai.get("summary", ""), body_style)],
        [Spacer(1, 5)],
        [Paragraph(f"<b>Underlying Reasoning Model:</b> {ai.get('reasoning', '')}", td_style)],
        [Paragraph(f"<b>Factual Observations Root:</b> {ai.get('factualObservations', '')}", td_style)]
    ]
    ai_table = Table(ai_box_data, colWidths=[504])
    ai_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#f0fdf4")),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor("#22c55e"), None, (2, 2)), # Dashed border simulated
        ('TOPPADDING', (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
    ]))
    story.append(ai_table)
    story.append(Spacer(1, 15))
    
    # Recommendations
    story.append(Paragraph("Actionable Recommendations", h2_style))
    recs_table_data = [[Paragraph("Recommendation", th_style), Paragraph("Priority", th_style), Paragraph("Evidence Base", th_style), Paragraph("Portfolio Impact", th_style)]]
    for r in recs:
        recs_table_data.append([
            Paragraph(r.get("rec", ""), td_bold_style),
            Paragraph(r.get("priority", ""), ParagraphStyle('PrioCell', parent=td_bold_style, textColor=colors.HexColor("#ef4444") if r.get("priority")=="High" else colors.HexColor("#d97706"))),
            Paragraph(r.get("evidence", ""), td_style),
            Paragraph(r.get("impact", ""), td_style)
        ])
    recs_table = Table(recs_table_data, colWidths=[150, 60, 150, 144])
    recs_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#f8fafc")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(recs_table)
    
    story.append(Spacer(1, 15))

    # ==========================================
    # 10. AUDIT TRAIL
    # ==========================================
    story.append(Paragraph("8. Audit Trail & Data Lineage", h1_style))
    story.append(Paragraph("Traceability log verifying compilation nodes mapping back to source documents:", body_style))
    
    audit_table_data = [[Paragraph("Source Agent", th_style), Paragraph("Citation Key", th_style), Paragraph("Verification Document", th_style), Paragraph("Timestamp", th_style), Paragraph("Confidence", th_style)]]
    for a in audit:
        audit_table_data.append([
            Paragraph(a.get("agent", ""), td_bold_style),
            Paragraph(f"<font face='Courier'>{a.get('citation', '')}</font>", td_style),
            Paragraph(a.get("doc", ""), td_style),
            Paragraph(a.get("time", ""), td_style),
            Paragraph(a.get("conf", ""), ParagraphStyle('ConfCell', parent=td_bold_style, textColor=colors.HexColor("#3b82f6")))
        ])
    audit_table = Table(audit_table_data, colWidths=[120, 80, 120, 100, 84])
    audit_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#f8fafc")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(audit_table)

    # Attach properties to canvas before building
    def on_first_page(canvas_obj, doc_obj):
        pass

    def on_later_pages(canvas_obj, doc_obj):
        canvas_obj.company_name = m.get("companyName", "Quantum Dynamics Inc.")
        canvas_obj.report_title = m.get("reportTitle", "Valuation Report")
        canvas_obj.confidentiality_label = m.get("confidentialityLabel", "CONFIDENTIAL")

    # Build the document programmatically using the NumberedCanvas
    doc.build(
        story,
        canvasmaker=NumberedCanvas,
        onFirstPage=on_first_page,
        onLaterPages=on_later_pages
    )
