import os
import re
import sys
import base64
import requests
from io import BytesIO
from pathlib import Path
from bs4 import BeautifulSoup
from xhtml2pdf import pisa
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

# Core theme palettes matching the 4 selected themes
THEME_PALETTES = {
    "Cybersecurity": {
        "bg": "0B132B",          # Deep space dark blue
        "text": "FFFFFF",        # White
        "accent": "00E5FF",      # Neon cyan
        "card": "1C2541",        # Dark blue-gray
        "body_text": "CBD5E1"    # Light gray
    },
    "Finance": {
        "bg": "F8FAFC",          # Off-white
        "text": "0F1E36",        # Deep navy
        "accent": "10B981",      # Emerald green
        "card": "FFFFFF",        # Pure white
        "body_text": "475569"    # Dark slate gray
    },
    "Business": {
        "bg": "F1F5F9",          # Soft cool white
        "text": "1E293B",        # Charcoal
        "accent": "4F46E5",      # Royal indigo
        "card": "FFFFFF",        # White
        "body_text": "334155"    # Slate gray
    },
    "Technology": {
        "bg": "0F172A",          # Midnight slate
        "text": "F8FAFC",        # Soft white
        "accent": "8B5CF6",      # Bright violet
        "card": "1E293B",        # Card blue-gray
        "body_text": "94A3B8"    # Soft blue-gray
    }
}

def hex_to_rgb(hex_str):
    """Convert a hex color string to an RGBColor object."""
    hex_str = hex_str.lstrip('#')
    if len(hex_str) != 6:
        return RGBColor(0, 0, 0)
    return RGBColor(int(hex_str[0:2], 16), int(hex_str[2:4], 16), int(hex_str[4:6], 16))

class HTMLToPDFConverter:
    @staticmethod
    def convert(html_content, output_stream):
        """
        Converts HTML string to a PDF file stream.
        Renders as high-fidelity vector PDF with selectable text.
        """
        # Inject standard styling for PDF presentation mode if not already styled
        if "<style>" not in html_content:
            styled_html = f"""
            <html>
            <head>
            <style>
                @page {{
                    size: letter landscape;
                    margin: 0.5in;
                }}
                body {{
                    font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
                    color: #333333;
                    background-color: #ffffff;
                    font-size: 14pt;
                    line-height: 1.5;
                }}
                h1, h2 {{
                    color: #0f172a;
                    font-weight: bold;
                    margin-bottom: 20px;
                }}
                h1 {{ font-size: 28pt; border-bottom: 2px solid #3b82f6; padding-bottom: 5px; }}
                h2 {{ font-size: 22pt; }}
                h3 {{ font-size: 16pt; color: #475569; }}
                ul {{ margin-left: 20px; margin-bottom: 20px; }}
                li {{ margin-bottom: 8px; }}
                table {{
                    width: 100%;
                    border-collapse: collapse;
                    margin-top: 15px;
                    margin-bottom: 25px;
                }}
                th, td {{
                    border: 1px solid #cbd5e1;
                    padding: 10px;
                    text-align: left;
                }}
                th {{
                    background-color: #f1f5f9;
                    font-weight: bold;
                    color: #0f172a;
                }}
                tr:nth-child(even) {{
                    background-color: #f8fafc;
                }}
                .stat-box {{
                    background-color: #f8fafc;
                    border: 1px solid #e2e8f0;
                    border-radius: 8px;
                    padding: 20px;
                    text-align: center;
                    margin: 15px 0;
                }}
                .stat-value {{
                    font-size: 36pt;
                    font-weight: bold;
                    color: #3b82f6;
                }}
                .stat-label {{
                    font-size: 14pt;
                    color: #64748b;
                    margin-top: 5px;
                }}
                .slide-break {{
                    page-break-after: always;
                }}
            </style>
            </head>
            <body>
                {html_content}
            </body>
            </html>
            """
        else:
            styled_html = html_content

        # Create PDF
        pisa_status = pisa.CreatePDF(styled_html, dest=output_stream)
        return not pisa_status.err

class HTMLToPPTConverter:
    def convert(self, html_content, theme_name="Business"):
        """
        Parses HTML content using BeautifulSoup and constructs a PowerPoint slide deck using python-pptx.
        """
        prs = Presentation()
        prs.slide_width = Inches(13.333)
        prs.slide_height = Inches(7.5)
        blank_layout = prs.slide_layouts[6]
        
        # Load theme palette config
        theme = THEME_PALETTES.get(theme_name, THEME_PALETTES["Business"])
        bg_color = hex_to_rgb(theme["bg"])
        
        soup = BeautifulSoup(html_content, "html5lib")
        
        # 1. Slide Parsing using preorder traversal
        slides_data = self._parse_document_to_slides(soup)
                
        # Safe fallback: create a default slide if input HTML was empty/malformed
        if not slides_data:
            slides_data.append({
                "title": "Untitled Presentation",
                "subtitle": "No slide content found",
                "bullets": [],
                "images": [],
                "tables": [],
                "stats": [],
                "is_title_slide": True
            })
            
        # 2. Build Slide Deck
        for idx, sdata in enumerate(slides_data):
            slide = prs.slides.add_slide(blank_layout)
            
            # Set background color
            bg_shape = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height
            )
            bg_shape.fill.solid()
            bg_shape.fill.fore_color.rgb = bg_color
            bg_shape.line.fill.background()
            
            # Determine slide layout
            is_title = sdata.get("is_title_slide", False) or (idx == 0 and not sdata["tables"] and not sdata["images"] and not sdata["stats"])
            
            if is_title:
                self._draw_title_slide(slide, sdata, theme, prs)
            elif sdata["tables"]:
                self._draw_table_slide(slide, sdata, theme, prs)
            elif sdata["images"]:
                self._draw_text_image_slide(slide, sdata, theme, prs)
            elif sdata["stats"]:
                self._draw_text_stats_slide(slide, sdata, theme, prs)
            else:
                self._draw_content_slide(slide, sdata, theme, prs)
                
        return prs

    def _parse_document_to_slides(self, soup):
        """Split document into slides by explicit blocks or implicit headings, using preorder traversal."""
        # Check for explicit slide containers (<section> or class="slide")
        slide_elements = soup.find_all(["section", "div"], class_=re.compile(r"\bslide\b"))
        if not slide_elements:
            slide_elements = soup.find_all("section")
            
        if slide_elements:
            slides_data = []
            for slide_el in slide_elements:
                slides_data.append(self._parse_slide_element(slide_el))
            return slides_data
            
        # Implicit splitting: Traverse the DOM tree and split slides by h1/h2 headings
        body = soup.find("body") or soup
        slides = []
        current_slide = None
        
        # Stack for preorder traversal
        stack = [body]
        processed_elements = set()
        
        while stack:
            el = stack.pop()
            if el in processed_elements:
                continue
                
            if not el.name:
                continue
                
            if el.name in ["h1", "h2"]:
                if current_slide:
                    slides.append(current_slide)
                current_slide = {
                    "title": el.get_text(strip=True),
                    "subtitle": None,
                    "bullets": [],
                    "images": [],
                    "tables": [],
                    "stats": [],
                    "is_title_slide": (el.name == "h1" and len(slides) == 0)
                }
                processed_elements.add(el)
            else:
                # Lazy initialize slide only when we hit actual slide content
                is_content = (el.name in ["table", "img", "ul", "ol", "li", "h3", "h4", "p"]) or \
                             (el.get("class") and any(s in " ".join(el.get("class")) for s in ["stat", "metric"]))
                if is_content and not current_slide:
                    current_slide = {
                        "title": "Introduction",
                        "subtitle": None,
                        "bullets": [],
                        "images": [],
                        "tables": [],
                        "stats": [],
                        "is_title_slide": True
                    }
                
                # Parse distinct content types and skip their inner elements to avoid duplication
                if el.name == "table":
                    table_data = []
                    for tr in el.find_all("tr"):
                        row_data = [td.get_text(strip=True) for td in tr.find_all(["td", "th"])]
                        if row_data:
                            table_data.append(row_data)
                    if table_data:
                        current_slide["tables"].append(table_data)
                    
                    processed_elements.add(el)
                    for desc in el.descendants:
                        processed_elements.add(desc)
                        
                elif el.name == "img" and el.get("src"):
                    current_slide["images"].append(el.get("src"))
                    processed_elements.add(el)
                    
                elif el.get("class") and any(s in " ".join(el.get("class")) for s in ["stat", "metric"]):
                    val_el = el.find(class_=re.compile(r"\b(value|number|callout)\b"))
                    lbl_el = el.find(class_=re.compile(r"\b(label|desc|text)\b"))
                    
                    val = val_el.get_text(strip=True) if val_el else el.get_text(strip=True)
                    lbl = lbl_el.get_text(strip=True) if lbl_el else ""
                    
                    if not val_el and not lbl_el:
                        match = re.search(r"([\d\.\%]+[a-zA-Z]*)\s*(.*)", val)
                        if match:
                            val = match.group(1)
                            lbl = match.group(2)
                    current_slide["stats"].append({"value": val, "label": lbl})
                    
                    processed_elements.add(el)
                    for desc in el.descendants:
                        processed_elements.add(desc)
                        
                elif el.name in ["ul", "ol"]:
                    for li in el.find_all("li"):
                        current_slide["bullets"].append(li.get_text(strip=True))
                        processed_elements.add(li)
                        for desc in li.descendants:
                            processed_elements.add(desc)
                    processed_elements.add(el)
                    
                elif el.name == "li":
                    current_slide["bullets"].append(el.get_text(strip=True))
                    processed_elements.add(el)
                    
                elif el.name in ["h3", "h4"]:
                    if not current_slide["subtitle"]:
                        current_slide["subtitle"] = el.get_text(strip=True)
                    else:
                        current_slide["bullets"].append(el.get_text(strip=True))
                    processed_elements.add(el)
                    
                elif el.name == "p":
                    p_text = el.get_text(strip=True)
                    if p_text:
                        classes = el.get("class", [])
                        if "subtitle" in classes and not current_slide["subtitle"]:
                            current_slide["subtitle"] = p_text
                        else:
                            current_slide["bullets"].append(p_text)
                    processed_elements.add(el)
                    for desc in el.descendants:
                        processed_elements.add(desc)
                else:
                    # Push children in reverse order to preserve left-to-right preorder traversal
                    children = [c for c in el.contents if c.name]
                    for child in reversed(children):
                        stack.append(child)
                    processed_elements.add(el)
                    
        if current_slide:
            slides.append(current_slide)
        return slides

    def _parse_slide_element(self, slide_el):
        """Parse structured elements inside an explicit slide block."""
        classes = slide_el.get("class", [])
        is_title = "title-slide" in classes or "title_slide" in classes or slide_el.name == "header"
        
        # Title is the first h1 or h2
        title_el = slide_el.find(["h1", "h2"])
        title = title_el.get_text(strip=True) if title_el else ""
        
        # Subtitle is h3, h4, or class="subtitle"
        subtitle_el = slide_el.find(["h3", "h4", "p"], class_=re.compile(r"\bsubtitle\b"))
        if not subtitle_el and title_el:
            sib = title_el.find_next_sibling(["h3", "h4", "p"])
            if sib and (sib.name in ["h3", "h4"] or "subtitle" in sib.get("class", [])):
                subtitle_el = sib
        elif not subtitle_el:
            subtitle_el = slide_el.find(["h3", "h4"])
            
        subtitle = subtitle_el.get_text(strip=True) if subtitle_el else ""
        
        # Bullets
        bullets = []
        for li in slide_el.find_all("li"):
            bullets.append(li.get_text(strip=True))
            
        for p in slide_el.find_all("p"):
            p_text = p.get_text(strip=True)
            if p_text and p != subtitle_el and "subtitle" not in p.get("class", []):
                if not p.find_parent("li"):
                    bullets.append(p_text)
                    
        # Images
        images = [img.get("src") for img in slide_el.find_all("img") if img.get("src")]
        
        # Tables
        tables = []
        for table_el in slide_el.find_all("table"):
            table_data = []
            for tr in table_el.find_all("tr"):
                row_data = [td.get_text(strip=True) for td in tr.find_all(["td", "th"])]
                if row_data:
                    table_data.append(row_data)
            if table_data:
                tables.append(table_data)
                
        # Stats
        stats = []
        stat_els = slide_el.find_all(class_=re.compile(r"\b(stat|metric)\b"))
        for stat_el in stat_els:
            val_el = stat_el.find(class_=re.compile(r"\b(value|number|callout)\b"))
            lbl_el = stat_el.find(class_=re.compile(r"\b(label|desc|text)\b"))
            
            val = val_el.get_text(strip=True) if val_el else stat_el.get_text(strip=True)
            lbl = lbl_el.get_text(strip=True) if lbl_el else ""
            
            if not val_el and not lbl_el:
                match = re.search(r"([\d\.\%]+[a-zA-Z]*)\s*(.*)", val)
                if match:
                    val = match.group(1)
                    lbl = match.group(2)
            stats.append({"value": val, "label": lbl})
            
        return {
            "title": title,
            "subtitle": subtitle,
            "bullets": bullets,
            "images": images,
            "tables": tables,
            "stats": stats,
            "is_title_slide": is_title
        }

    # Drawing methods
    def _draw_title_slide(self, slide, sdata, theme, prs):
        text_color = hex_to_rgb(theme["text"])
        accent_color = hex_to_rgb(theme["accent"])
        body_color = hex_to_rgb(theme["body_text"])
        
        # Left accent stripe
        stripe = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.5), prs.slide_height
        )
        stripe.fill.solid()
        stripe.fill.fore_color.rgb = accent_color
        stripe.line.fill.background()
        
        # Text Frame
        tx_box = slide.shapes.add_textbox(Inches(1.5), Inches(2.0), Inches(10.3), Inches(4.0))
        tf = tx_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        # Title
        p_title = tf.paragraphs[0]
        p_title.text = sdata["title"] or "Presentation"
        p_title.font.name = "Trebuchet MS"
        p_title.font.size = Pt(44)
        p_title.font.bold = True
        p_title.font.color.rgb = text_color
        
        # Subtitle
        if sdata["subtitle"]:
            p_title.space_after = Pt(20)
            p_sub = tf.add_paragraph()
            p_sub.text = sdata["subtitle"]
            p_sub.font.name = "Arial"
            p_sub.font.size = Pt(20)
            p_sub.font.color.rgb = accent_color
            p_sub.space_after = Pt(20)
        else:
            p_title.space_after = Pt(40)
            
        # Additional bullet details if there are loose items on the title slide
        if sdata["bullets"]:
            tf.add_paragraph()
            for b in sdata["bullets"]:
                p_b = tf.add_paragraph()
                p_b.text = "• " + b
                p_b.font.name = "Arial"
                p_b.font.size = Pt(14)
                p_b.font.color.rgb = body_color

    def _draw_common_header(self, slide, sdata, theme, prs):
        text_color = hex_to_rgb(theme["text"])
        accent_color = hex_to_rgb(theme["accent"])
        
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.5), Inches(11.7), Inches(1.2))
        tf_title = title_box.text_frame
        tf_title.word_wrap = True
        tf_title.margin_left = tf_title.margin_top = tf_title.margin_right = tf_title.margin_bottom = 0
        
        p_title = tf_title.paragraphs[0]
        p_title.text = sdata["title"] or "Slide"
        p_title.font.name = "Trebuchet MS"
        p_title.font.size = Pt(30)
        p_title.font.bold = True
        p_title.font.color.rgb = text_color
        
        if sdata["subtitle"]:
            p_sub = tf_title.add_paragraph()
            p_sub.text = sdata["subtitle"]
            p_sub.font.name = "Arial"
            p_sub.font.size = Pt(14)
            p_sub.font.color.rgb = accent_color
            
        # Horizontal rule
        line = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.6), Inches(11.7), Inches(0.04)
        )
        line.fill.solid()
        line.fill.fore_color.rgb = accent_color
        line.line.fill.background()

    def _draw_content_slide(self, slide, sdata, theme, prs):
        self._draw_common_header(slide, sdata, theme, prs)
        body_color = hex_to_rgb(theme["body_text"])
        
        tb_content = slide.shapes.add_textbox(Inches(0.8), Inches(2.0), Inches(11.7), Inches(4.5))
        tf_content = tb_content.text_frame
        tf_content.word_wrap = True
        tf_content.margin_left = tf_content.margin_top = tf_content.margin_right = tf_content.margin_bottom = 0
        
        for i, bullet in enumerate(sdata["bullets"]):
            p = tf_content.paragraphs[0] if i == 0 else tf_content.add_paragraph()
            p.text = "•  " + bullet
            p.font.name = "Arial"
            p.font.size = Pt(16)
            p.font.color.rgb = body_color
            p.space_after = Pt(14)

    def _draw_text_image_slide(self, slide, sdata, theme, prs):
        self._draw_common_header(slide, sdata, theme, prs)
        body_color = hex_to_rgb(theme["body_text"])
        card_color = hex_to_rgb(theme["card"])
        accent_color = hex_to_rgb(theme["accent"])
        
        # Left Text Column
        tb_left = slide.shapes.add_textbox(Inches(0.8), Inches(2.0), Inches(5.6), Inches(4.5))
        tf_left = tb_left.text_frame
        tf_left.word_wrap = True
        tf_left.margin_left = tf_left.margin_top = tf_left.margin_right = tf_left.margin_bottom = 0
        
        for i, bullet in enumerate(sdata["bullets"]):
            p = tf_left.paragraphs[0] if i == 0 else tf_left.add_paragraph()
            p.text = "•  " + bullet
            p.font.name = "Arial"
            p.font.size = Pt(16)
            p.font.color.rgb = body_color
            p.space_after = Pt(14)
            
        # Right Image Card
        img_src = sdata["images"][0]
        
        # Frame
        frame = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.9), Inches(2.0), Inches(5.6), Inches(4.5)
        )
        frame.fill.solid()
        frame.fill.fore_color.rgb = card_color
        frame.line.color.rgb = accent_color
        frame.line.width = Pt(1.5)
        
        img_file = self._fetch_image(img_src)
        if img_file:
            try:
                from PIL import Image
                pil_img = Image.open(img_file)
                pil_img.verify()
                img_file.seek(0)
                self._add_fit_image(slide, img_file, Inches(7.0), Inches(2.1), Inches(5.4), Inches(4.3))
            except Exception as e:
                self._draw_broken_placeholder_text(slide, theme)
        else:
            self._draw_broken_placeholder_text(slide, theme)

    def _draw_text_stats_slide(self, slide, sdata, theme, prs):
        self._draw_common_header(slide, sdata, theme, prs)
        body_color = hex_to_rgb(theme["body_text"])
        card_color = hex_to_rgb(theme["card"])
        accent_color = hex_to_rgb(theme["accent"])
        text_color = hex_to_rgb(theme["text"])
        
        # Left Text Column
        tb_left = slide.shapes.add_textbox(Inches(0.8), Inches(2.0), Inches(6.2), Inches(4.5))
        tf_left = tb_left.text_frame
        tf_left.word_wrap = True
        tf_left.margin_left = tf_left.margin_top = tf_left.margin_right = tf_left.margin_bottom = 0
        
        for i, bullet in enumerate(sdata["bullets"]):
            p = tf_left.paragraphs[0] if i == 0 else tf_left.add_paragraph()
            p.text = "•  " + bullet
            p.font.name = "Arial"
            p.font.size = Pt(16)
            p.font.color.rgb = body_color
            p.space_after = Pt(14)
            
        # Right Stat Card
        stat = sdata["stats"][0]
        
        card = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.5), Inches(2.0), Inches(5.0), Inches(4.5)
        )
        card.fill.solid()
        card.fill.fore_color.rgb = card_color
        card.line.color.rgb = accent_color
        card.line.width = Pt(2)
        
        # Stat Value
        tb_stat = slide.shapes.add_textbox(Inches(7.7), Inches(2.8), Inches(4.6), Inches(1.5))
        tf_stat = tb_stat.text_frame
        tf_stat.word_wrap = True
        p_stat = tf_stat.paragraphs[0]
        p_stat.text = stat["value"]
        p_stat.alignment = PP_ALIGN.CENTER
        p_stat.font.name = "Trebuchet MS"
        p_stat.font.size = Pt(60)
        p_stat.font.bold = True
        p_stat.font.color.rgb = accent_color
        
        # Stat Label
        if stat["label"]:
            tb_label = slide.shapes.add_textbox(Inches(7.7), Inches(4.3), Inches(4.6), Inches(1.5))
            tf_label = tb_label.text_frame
            tf_label.word_wrap = True
            p_label = tf_label.paragraphs[0]
            p_label.text = stat["label"]
            p_label.alignment = PP_ALIGN.CENTER
            p_label.font.name = "Arial"
            p_label.font.size = Pt(16)
            p_label.font.color.rgb = text_color
            p_label.font.bold = True

    def _draw_table_slide(self, slide, sdata, theme, prs):
        self._draw_common_header(slide, sdata, theme, prs)
        accent_color = hex_to_rgb(theme["accent"])
        body_color = hex_to_rgb(theme["body_text"])
        card_color = hex_to_rgb(theme["card"])
        bg_val_color = hex_to_rgb(theme["bg"])
        
        table_data = sdata["tables"][0]
        rows = len(table_data)
        cols = max(len(row) for row in table_data) if rows > 0 else 0
        
        if rows == 0 or cols == 0:
            return
            
        left = Inches(1.0)
        top = Inches(2.2)
        width = Inches(11.3)
        height = Inches(4.3)
        
        table_shape = slide.shapes.add_table(rows, cols, left, top, width, height)
        table = table_shape.table
        
        for r_idx, row in enumerate(table_data):
            for c_idx, val in enumerate(row):
                if c_idx >= cols:
                    continue
                cell = table.cell(r_idx, c_idx)
                cell.text = val
                
                p = cell.text_frame.paragraphs[0]
                p.font.name = "Arial"
                p.font.size = Pt(14)
                p.alignment = PP_ALIGN.CENTER
                
                if r_idx == 0:
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = accent_color
                    p.font.bold = True
                    p.font.color.rgb = RGBColor(255, 255, 255)
                else:
                    cell.fill.solid()
                    if r_idx % 2 == 1:
                        cell.fill.fore_color.rgb = card_color
                    else:
                        cell.fill.fore_color.rgb = bg_val_color
                    p.font.color.rgb = body_color

    def _fetch_image(self, src):
        """Helper to load image files from Base64 data, HTTP URLs, or local file systems."""
        if not src:
            return None
        try:
            if src.startswith("data:image"):
                # Data URI
                header, encoded = src.split(",", 1)
                img_data = base64.b64decode(encoded)
                return BytesIO(img_data)
            elif src.startswith(("http://", "https://")):
                # Download URL
                resp = requests.get(src, timeout=5)
                if resp.status_code == 200:
                    return BytesIO(resp.content)
                return None
            else:
                # File path
                path = Path(src)
                if path.exists() and path.is_file():
                    with open(path, "rb") as f:
                        return BytesIO(f.read())
                return None
        except Exception as e:
            print(f"⚠️ Image loading failed for {src}: {e}", file=sys.stderr)
            return None

    def _add_fit_image(self, slide, image_file, left, top, max_width, max_height):
        """Resize and center image preserving aspect ratio inside bounds."""
        try:
            from PIL import Image
            with Image.open(image_file) as img:
                img_w, img_h = img.size
            
            aspect = img_w / img_h
            box_aspect = max_width / max_height
            
            if aspect > box_aspect:
                w = max_width
                h = max_width / aspect
            else:
                h = max_height
                w = max_height * aspect
                
            offset_x = (max_width - w) / 2
            offset_y = (max_height - h) / 2
            
            image_file.seek(0)
            slide.shapes.add_picture(image_file, left + offset_x, top + offset_y, width=w, height=h)
        except Exception as e:
            print(f"⚠️ Failed fitting picture: {e}", file=sys.stderr)

    def _draw_broken_placeholder_text(self, slide, theme):
        body_color = hex_to_rgb(theme["body_text"])
        tb_ph = slide.shapes.add_textbox(Inches(7.1), Inches(3.8), Inches(5.2), Inches(1.0))
        tf_ph = tb_ph.text_frame
        tf_ph.word_wrap = True
        p_ph = tf_ph.paragraphs[0]
        p_ph.text = "[ Visual Graphic / Image Not Available ]"
        p_ph.alignment = PP_ALIGN.CENTER
        p_ph.font.name = "Arial"
        p_ph.font.size = Pt(13)
        p_ph.font.color.rgb = body_color
        p_ph.font.italic = True
