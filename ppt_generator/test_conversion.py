import unittest
import json
from io import BytesIO
from pptx import Presentation
from pptx.util import Pt
from server import app
from html_converter import HTMLToPPTConverter, HTMLToPDFConverter

class TestHTMLConverter(unittest.TestCase):
    def setUp(self):
        # Configure Flask test client
        self.app = app.test_client()
        self.app.testing = True
        self.converter = HTMLToPPTConverter()

    def test_slide_titles_match_h1(self):
        """Assert slide titles match heading (h1 or h2) text."""
        html = """
        <section class="slide">
            <h1>Introduction Slide Title</h1>
            <p>Some intro body text</p>
        </section>
        <section class="slide">
            <h2>Methodology Slide Title</h2>
            <p>Some methodology body text</p>
        </section>
        """
        prs = self.converter.convert(html, "Business")
        self.assertEqual(len(prs.slides), 2)
        
        slide_0_title = self._get_slide_title(prs.slides[0])
        slide_1_title = self._get_slide_title(prs.slides[1])
        
        self.assertEqual(slide_0_title, "Introduction Slide Title")
        self.assertEqual(slide_1_title, "Methodology Slide Title")

    def test_bullet_count_matches_li(self):
        """Assert bullet count per slide matches <li> count."""
        html = """
        <section class="slide">
            <h1>Bullet List Test</h1>
            <ul>
                <li>First core bullet point</li>
                <li>Second key bullet point</li>
                <li>Third actionable bullet point</li>
                <li>Fourth analytical bullet point</li>
            </ul>
        </section>
        """
        prs = self.converter.convert(html, "Business")
        self.assertEqual(len(prs.slides), 1)
        
        bullets = self._get_slide_bullets(prs.slides[0])
        self.assertEqual(len(bullets), 4)
        self.assertEqual(bullets[0], "First core bullet point")
        self.assertEqual(bullets[1], "Second key bullet point")
        self.assertEqual(bullets[2], "Third actionable bullet point")
        self.assertEqual(bullets[3], "Fourth analytical bullet point")

    def test_table_slide_exists_when_table_present(self):
        """Assert a slide with a native table shape exists when <table> present."""
        html = """
        <section class="slide">
            <h1>Financial Data Summary</h1>
            <table>
                <tr>
                    <th>Quarter</th>
                    <th>EBITDA</th>
                </tr>
                <tr>
                    <td>Q1 FY25</td>
                    <td>$4.2M</td>
                </tr>
                <tr>
                    <td>Q2 FY25</td>
                    <td>$4.9M</td>
                </tr>
            </table>
        </section>
        """
        prs = self.converter.convert(html, "Finance")
        self.assertEqual(len(prs.slides), 1)
        
        has_table = False
        for shape in prs.slides[0].shapes:
            if shape.has_table:
                has_table = True
                table = shape.table
                # Header row + 2 data rows = 3 rows
                self.assertEqual(len(table.rows), 3)
                # 2 columns (Quarter, EBITDA)
                self.assertEqual(len(table.columns), 2)
                self.assertEqual(table.cell(0, 0).text, "Quarter")
                self.assertEqual(table.cell(0, 1).text, "EBITDA")
                self.assertEqual(table.cell(1, 0).text, "Q1 FY25")
                self.assertEqual(table.cell(1, 1).text, "$4.2M")
                
        self.assertTrue(has_table, "Slide should contain a native PowerPoint table shape")

    def test_api_convert_pptx_endpoint(self):
        """Test the /api/convert/pptx endpoint directly (not just the class)."""
        payload = {
            "html": "<h1>API PPTX Response</h1><ul><li>Direct endpoint test point A</li><li>Direct endpoint test point B</li></ul>",
            "theme": "Technology",
            "filename": "api_test_presentation.pptx"
        }
        response = self.app.post(
            "/api/convert/pptx",
            data=json.dumps(payload),
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "application/vnd.openxmlformats-officedocument.presentationml.presentation")
        self.assertTrue(len(response.data) > 0, "Response data should not be empty")
        
        # Deserialize output to ensure it is a valid PPTX
        file_bytes = BytesIO(response.data)
        prs = Presentation(file_bytes)
        self.assertEqual(len(prs.slides), 1)
        self.assertEqual(self._get_slide_title(prs.slides[0]), "API PPTX Response")

    def test_api_convert_pdf_endpoint(self):
        """Test the /api/convert/pdf endpoint directly (not just the class)."""
        payload = {
            "html": "<h1>API PDF Response</h1><p>Verifying vector PDF content is rendered.</p>",
            "filename": "api_test_document.pdf"
        }
        response = self.app.post(
            "/api/convert/pdf",
            data=json.dumps(payload),
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "application/pdf")
        self.assertTrue(len(response.data) > 0, "Response PDF data should not be empty")

    def test_malformed_and_empty_html_input(self):
        """Test with malformed / empty HTML input to verify the server handles them gracefully without crashing."""
        # 1. Empty HTML
        response_empty = self.app.post(
            "/api/convert/pptx",
            data=json.dumps({"html": "", "theme": "Finance", "filename": "empty.pptx"}),
            content_type="application/json"
        )
        self.assertEqual(response_empty.status_code, 200)
        file_bytes = BytesIO(response_empty.data)
        prs = Presentation(file_bytes)
        self.assertTrue(len(prs.slides) >= 1)
        self.assertEqual(self._get_slide_title(prs.slides[0]), "Empty Presentation")

        # 2. Whitespace-only HTML
        response_whitespace = self.app.post(
            "/api/convert/pdf",
            data=json.dumps({"html": "    \n   ", "filename": "whitespace.pdf"}),
            content_type="application/json"
        )
        self.assertEqual(response_whitespace.status_code, 200)
        self.assertTrue(len(response_whitespace.data) > 0)

        # 3. Mismatched and unclosed tags
        malformed_html = "<div><h2>Malformed Slide Header</h1><p>Missing close tags<span>nested unclosed tag"
        prs_malformed = self.converter.convert(malformed_html, "Cybersecurity")
        self.assertTrue(len(prs_malformed.slides) >= 1)
        self.assertEqual(self._get_slide_title(prs_malformed.slides[0]), "Malformed Slide Header")

    # Scrapers to inspect python-pptx structures
    def _get_slide_title(self, slide):
        for shape in slide.shapes:
            if shape.has_text_frame:
                tf = shape.text_frame
                for p in tf.paragraphs:
                    # In our header or title template, the main title has font Pt(44) or Pt(30) and is bold
                    if p.font.size in [Pt(44), Pt(30)] and p.font.bold:
                        return p.text
        return ""

    def _get_slide_bullets(self, slide):
        bullets = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                tf = shape.text_frame
                for p in tf.paragraphs:
                    if p.text.startswith("•  "):
                        # strip bullet and spaces
                        bullets.append(p.text.replace("•  ", "").strip())
                    elif p.text.startswith("• "):
                        bullets.append(p.text.replace("• ", "").strip())
        return bullets

if __name__ == "__main__":
    unittest.main()
