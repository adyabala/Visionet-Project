import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference, LineChart
from datetime import datetime


def _extract_numeric_value(value_str: str) -> float:
    """Extract numeric value from strings like '$795,000' or '32.45%'"""
    try:
        clean = value_str.replace('$', '').replace(',', '').replace('%', '').strip()
        return float(clean)
    except:
        return 0.0


def run_excel_generator(structured_json_str: str) -> str:
    """Generate a professional Excel workbook with multiple sheets and styling."""
    clean_str = structured_json_str.replace("```json", "").replace("```", "").strip()
    try:
        data = json.loads(clean_str)
    except Exception as e:
        return f"Excel Error: Failed to parse structural data. {str(e)}"

    try:
        # Create a new workbook
        wb = Workbook()
        ws_summary = wb.active
        ws_summary.title = "Summary"

        # Define styles
        header_fill = PatternFill(start_color="1A365D", end_color="1A365D", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF", size=12)
        
        subheader_fill = PatternFill(start_color="2B6CB0", end_color="2B6CB0", fill_type="solid")
        subheader_font = Font(bold=True, color="FFFFFF", size=11)
        
        alt_fill = PatternFill(start_color="F7FAFC", end_color="F7FAFC", fill_type="solid")
        border = Border(
            left=Side(style='thin', color="E2E8F0"),
            right=Side(style='thin', color="E2E8F0"),
            top=Side(style='thin', color="E2E8F0"),
            bottom=Side(style='thin', color="E2E8F0")
        )
        
        title_font = Font(bold=True, size=14, color="1A365D")
        data_font = Font(size=11)

        # ========== SHEET 1: SUMMARY ==========
        ws_summary.column_dimensions['A'].width = 30
        ws_summary.column_dimensions['B'].width = 20

        # Title
        ws_summary['A1'] = data.get("report_title", "Financial Report")
        ws_summary['A1'].font = title_font
        ws_summary.merge_cells('A1:B1')
        ws_summary['A1'].alignment = Alignment(horizontal='left', vertical='center')

        # Subtitle
        ws_summary['A2'] = "Generated on " + datetime.now().strftime("%d %B %Y")
        ws_summary['A2'].font = Font(italic=True, size=10, color="6B7280")
        ws_summary.merge_cells('A2:B2')

        # Add some space
        ws_summary['A3'] = ""

        # Key Takeaways Section
        ws_summary['A4'] = "Key Takeaways"
        ws_summary['A4'].font = subheader_font
        ws_summary['A4'].fill = subheader_fill
        ws_summary.merge_cells('A4:B4')
        ws_summary['A4'].alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)

        row = 5
        for takeaway in data.get("key_takeaways", []):
            ws_summary[f'A{row}'] = f"• {takeaway}"
            ws_summary[f'A{row}'].alignment = Alignment(horizontal='left', vertical='top', wrap_text=True)
            ws_summary.row_dimensions[row].height = 30
            row += 1

        # ========== SHEET 2: METRICS DETAILED ==========
        ws_metrics = wb.create_sheet("Metrics")
        ws_metrics.column_dimensions['A'].width = 40
        ws_metrics.column_dimensions['B'].width = 20

        # Header
        ws_metrics['A1'] = "Metric"
        ws_metrics['B1'] = "Value"
        for cell in ['A1', 'B1']:
            ws_metrics[cell].fill = header_fill
            ws_metrics[cell].font = header_font
            ws_metrics[cell].alignment = Alignment(horizontal='center', vertical='center')
            ws_metrics[cell].border = border

        # Data rows
        metrics = data.get("metrics", [])
        for i, metric in enumerate(metrics, start=2):
            ws_metrics[f'A{i}'] = metric.get('label', '')
            ws_metrics[f'B{i}'] = metric.get('value', '')

            # Alternate row colors
            if i % 2 == 0:
                ws_metrics[f'A{i}'].fill = alt_fill
                ws_metrics[f'B{i}'].fill = alt_fill

            ws_metrics[f'A{i}'].border = border
            ws_metrics[f'B{i}'].border = border
            ws_metrics[f'A{i}'].font = data_font
            ws_metrics[f'B{i}'].font = data_font
            ws_metrics[f'B{i}'].alignment = Alignment(horizontal='right')

        # ========== SHEET 3: ANALYSIS DASHBOARD ==========
        ws_dashboard = wb.create_sheet("Dashboard")
        ws_dashboard.column_dimensions['A'].width = 25
        ws_dashboard.column_dimensions['B'].width = 15
        ws_dashboard.column_dimensions['C'].width = 15

        # Title
        ws_dashboard['A1'] = "Financial Dashboard"
        ws_dashboard['A1'].font = title_font
        ws_dashboard.merge_cells('A1:C1')

        # Extract key metrics for dashboard
        q1_revenue = 0
        q2_revenue = 0
        revenue_growth = 0
        
        for metric in metrics:
            label = metric.get('label', '').lower()
            value = metric.get('value', '')
            
            if 'q1' in label and 'total revenue' in label:
                q1_revenue = _extract_numeric_value(value)
            elif 'q2' in label and 'total revenue' in label:
                q2_revenue = _extract_numeric_value(value)
            elif 'revenue growth' in label and 'q1 vs q2' not in label:
                revenue_growth = _extract_numeric_value(value)

        # Dashboard Cards
        row = 3
        dashboard_data = [
            ("Q1 Revenue", f"${q1_revenue:,.0f}"),
            ("Q2 Revenue", f"${q2_revenue:,.0f}"),
            ("Revenue Growth", f"{revenue_growth:.2f}%"),
        ]

        for label, value in dashboard_data:
            ws_dashboard[f'A{row}'] = label
            ws_dashboard[f'B{row}'] = value

            ws_dashboard[f'A{row}'].fill = subheader_fill
            ws_dashboard[f'A{row}'].font = subheader_font
            ws_dashboard[f'B{row}'].fill = PatternFill(start_color="E6F1FB", end_color="E6F1FB", fill_type="solid")
            ws_dashboard[f'B{row}'].font = Font(bold=True, size=12, color="185FA5")

            ws_dashboard[f'A{row}'].alignment = Alignment(horizontal='left', vertical='center')
            ws_dashboard[f'B{row}'].alignment = Alignment(horizontal='right', vertical='center')
            ws_dashboard.row_dimensions[row].height = 25

            row += 1

        # ========== SHEET 4: CHARTS (will have embedded chart objects) ==========
        ws_charts = wb.create_sheet("Charts")
        ws_charts['A1'] = "Revenue Trend"
        ws_charts['A1'].font = title_font

        # Create chart data
        ws_charts['A3'] = "Quarter"
        ws_charts['B3'] = "Revenue"
        ws_charts['A3'].fill = header_fill
        ws_charts['B3'].fill = header_fill
        ws_charts['A3'].font = header_font
        ws_charts['B3'].font = header_font

        ws_charts['A4'] = "Q1"
        ws_charts['B4'] = q1_revenue
        ws_charts['A5'] = "Q2"
        ws_charts['B5'] = q2_revenue

        # Create a bar chart
        chart = BarChart()
        chart.title = "Quarterly Revenue"
        chart.style = 10
        chart.x_axis.title = "Quarter"
        chart.y_axis.title = "Revenue ($)"

        data_ref = Reference(ws_charts, min_col=2, min_row=3, max_row=5)
        categories = Reference(ws_charts, min_col=1, min_row=4, max_row=5)
        chart.add_data(data_ref, titles_from_data=True)
        chart.set_categories(categories)
        chart.height = 12
        chart.width = 20

        ws_charts.add_chart(chart, "A7")

        # Save workbook
        excel_filename = "Financial_Report.xlsx"
        wb.save(excel_filename)
        return f"Success: Excel workbook generated as '{excel_filename}'."

    except Exception as e:
        return f"Excel Error: {str(e)}"