import os
import sys
import json
import re
import requests
import shutil
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
from ddgs import DDGS
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image

# Load environment variables
load_dotenv()

# Initialize Gemini Client if API key is available
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
client = None

if GEMINI_API_KEY:
    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
    except Exception as e:
        print(f"⚠️ Error initializing Gemini Client: {e}")
else:
    print("⚠️ GEMINI_API_KEY not found in environment variables. Please check your .env file.")

# Domain color palettes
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
    },
    "Education": {
        "bg": "FAF7F0",          # Paper cream
        "text": "1F2937",        # Soft black
        "accent": "F59E0B",      # Educational amber/yellow
        "card": "FFFFFF",        # White
        "body_text": "4B5563"    # Warm gray
    },
    "Food & Cooking": {
        "bg": "FAF6F0",          # Warm flour cream
        "text": "2B1B17",        # Dark brown cocoa
        "accent": "D27D2D",      # Cinnamon orange
        "card": "FFFFFF",        # White
        "body_text": "5C4033"    # Warm sepia brown
    },
    "Healthcare": {
        "bg": "F0FDFA",          # Pale mint blue
        "text": "115E59",        # Deep teal
        "accent": "0D9488",      # Hospital teal
        "card": "FFFFFF",        # White
        "body_text": "374151"    # Dark gray
    },
    "Science": {
        "bg": "0A0F1D",          # Cosmic dark slate
        "text": "E2E8F0",        # Silver gray
        "accent": "EC4899",      # Nebula pink
        "card": "131A2D",        # Dark card gray
        "body_text": "94A3B8"    # Soft blue-gray
    },
    "History": {
        "bg": "F5EBE0",          # Aged parchment
        "text": "3E2723",        # Antique dark brown
        "accent": "B5838D",      # Dusty rose gold
        "card": "FFF8F2",        # Pure light cream
        "body_text": "5D4037"    # Dark brown
    },
    "Marketing": {
        "bg": "F8FAFC",          # Plain canvas
        "text": "0F172A",        # Dark slate
        "accent": "EF4444",      # Vibrant red accent
        "card": "FFFFFF",        # Pure white
        "body_text": "334155"    # Medium slate
    },
    "General": {
        "bg": "F8FAFC",          # Slate white
        "text": "0F172A",        # Slate black
        "accent": "2563EB",      # Royal blue
        "card": "FFFFFF",        # White
        "body_text": "334155"    # Gray
    }
}

def clean_json_string(s):
    """Clean the raw string response from LLM, stripping markdown code block fences if present."""
    s = s.strip()
    if s.startswith("```json"):
        s = s[7:]
    elif s.startswith("```"):
        s = s[3:]
    if s.endswith("```"):
        s = s[:-3]
    return s.strip()

def hex_to_rgb(hex_str):
    """Convert a hex color string to an RGBColor object."""
    hex_str = hex_str.lstrip('#')
    if len(hex_str) != 6:
        # Fallback to black if invalid
        return RGBColor(0, 0, 0)
    return RGBColor(int(hex_str[0:2], 16), int(hex_str[2:4], 16), int(hex_str[4:6], 16))

def classify_topic(topic):
    """Step 1: Classify topic into a domain."""
    print("🔍 [1/7] Classifying topic domain...")
    if not client:
        return {"topic": topic, "domain": "General"}

    prompt = f"""
Classify the following presentation topic into exactly one of these domains: Cybersecurity, Finance, Business, Technology, Education, Food & Cooking, Healthcare, Science, History, Marketing, General.

Topic: "{topic}"

Return a JSON object with keys:
- "topic": The input topic.
- "domain": The classified domain name.
"""
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json")
        )
        data = json.loads(clean_json_string(response.text))
        print(f"✅ Classified domain: {data.get('domain', 'General')}")
        return data
    except Exception as e:
        print(f"⚠️ Classification failed: {e}. Falling back to General.")
        return {"topic": topic, "domain": "General"}

def plan_slides(topic, domain, presentation_type):
    """Step 2: Dynamic Slide Planning."""
    print("🗺️ [2/7] Planning slide outline structure...")
    if not client:
        # Static mock slides if no client
        return {
            "suggested_theme_colors": THEME_PALETTES.get(domain, THEME_PALETTES["General"]),
            "slides": [
                {"slide_number": 1, "title": f"Introduction to {topic}", "layout": "title_slide", "purpose": "Title and overview"},
                {"slide_number": 2, "title": "Core Foundations", "layout": "content_only", "purpose": "Explain basic concepts"},
                {"slide_number": 3, "title": "Practical Workflows", "layout": "two_column_text_image", "purpose": "Workflow details"},
                {"slide_number": 4, "title": "Key Metrics and Impact", "layout": "split_text_stats", "purpose": "Impact data"},
                {"slide_number": 5, "title": "Actionable Takeaways", "layout": "content_only", "purpose": "Summary takeaways"}
            ]
        }

    prompt = f"""
You are a professional presentation architect. Your task is to design a unique slide outline for a presentation.
Do NOT use a generic, one-size-fits-all slide structure (such as Introduction -> Core Idea -> How it Works -> Key Components -> Benefits -> Conclusion). Instead, design a customized structural narrative specifically tailored to the topic's domain ("{domain}") and presentation type ("{presentation_type}").

Topic: "{topic}"
Domain: "{domain}"
Presentation Type: "{presentation_type}"

Requirements:
1. Every slide must have a highly specific, context-rich title. Do NOT use generic titles like "Overview", "Core Idea", "Key Components", "Benefits", "How it Works", "Challenges", "Conclusion", or "What is [Topic]".
2. The sequence of slides must build logically, educating the audience step-by-step (e.g. for a cybersecurity training deck, start with an incident hook and threat actors, moving to social engineering, MFA, and daily habits; for a brownie cooking tutorial, cover chemistry of ingredients, mixing rules, baking indicators, and common pitfalls).
3. Plan for exactly 6 to 9 slides.
4. For each slide, define the Title, the specific objective/goal of the slide, and the recommended slide layout ("title_slide", "content_only", "two_column_text_image", or "split_text_stats"). At least 2 slides should use the "two_column_text_image" layout. At least 1 slide should use the "split_text_stats" layout.

Return a JSON object with:
- "suggested_theme_colors": An object with "bg" (hex color), "text" (hex color), "accent" (hex color), "card" (hex color), "body_text" (hex color).
- "slides": A list of slide objects containing:
  - "slide_number": integer
  - "title": string (specific, non-generic)
  - "layout": "title_slide", "content_only", "two_column_text_image", or "split_text_stats"
  - "purpose": string (what the slide should convey)
"""
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json")
        )
        data = json.loads(clean_json_string(response.text))
        return data
    except Exception as e:
        print(f"⚠️ Planning failed: {e}. Using default palette and fallback structure.")
        return {
            "suggested_theme_colors": THEME_PALETTES.get(domain, THEME_PALETTES["General"]),
            "slides": [
                {"slide_number": 1, "title": f"Introduction to {topic}", "layout": "title_slide", "purpose": "Title and overview"},
                {"slide_number": 2, "title": f"Practical Application of {topic}", "layout": "content_only", "purpose": "Explain basic concepts"},
                {"slide_number": 3, "title": f"Advanced Mechanics of {topic}", "layout": "two_column_text_image", "purpose": "Workflow details"},
                {"slide_number": 4, "title": "Statistical Results & Case Study", "layout": "split_text_stats", "purpose": "Impact data"},
                {"slide_number": 5, "title": "Summary and Best Practices", "layout": "content_only", "purpose": "Summary takeaways"}
            ]
        }

def generate_slide_content(topic, domain, presentation_type, slide_plan):
    """Step 3: Slide Content Generation."""
    print("📝 [3/7] Generating rich, domain-specific content...")
    if not client:
        # Static mock content
        slides = []
        for s in slide_plan["slides"]:
            slides.append({
                "slide_number": s["slide_number"],
                "title": s["title"],
                "subtitle": f"An analysis of {topic}",
                "layout": s["layout"],
                "bullet_points": [
                    "This is a mocked bullet point about the topic.",
                    "It details relevant parameters, architectures, or instructions.",
                    "Provides foundational knowledge to educate the audience."
                ],
                "stat_callout": "99%" if s["layout"] == "split_text_stats" else None,
                "stat_label": "Accuracy Rating" if s["layout"] == "split_text_stats" else None
            })
        return {"slides": slides}

    prompt = f"""
You are an expert presentation content developer. Fill in the content for the planned slides below.
Topic: "{topic}"
Domain: "{domain}"
Presentation Type: "{presentation_type}"

Slide Plan:
{json.dumps(slide_plan, indent=2)}

Requirements for content:
1. Write presentation-ready content. Avoid placeholders or introductory text.
2. For each slide, write a title, a short 1-sentence description/subtitle, and 3 to 5 highly specific, informative bullet points.
3. Every bullet point must introduce new, deep, domain-specific information. Do not repeat concepts across slides.
4. Avoid generic bullet points. Use actual facts, terminology, metrics, or methods. (e.g., for cybersecurity, mention MFA, OAuth, phishing vectors; for finance, mention DCF, EBITDA, CAGR, market risk).
5. If the layout is "split_text_stats", you MUST also provide a "stat_callout" (e.g. "90%", "2.5x", "Zero Trust", "0.01s") and a short "stat_label" (e.g. "Reduction in Phishing Risks", "Increase in baking speed", "EBITDA Growth").

Return a JSON object containing:
- "slides": A list of slide objects containing:
  - "slide_number": integer
  - "title": string
  - "subtitle": string
  - "layout": string
  - "bullet_points": list of strings (3 to 5 detailed bullet points)
  - "stat_callout": string or null (if split_text_stats layout)
  - "stat_label": string or null (if split_text_stats layout)
"""
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json")
        )
        return json.loads(clean_json_string(response.text))
    except Exception as e:
        print(f"⚠️ Content generation failed: {e}. Using fallback generator.")
        # Fallback structure matching the mock planning
        return {
            "slides": [
                {
                    "slide_number": 1,
                    "title": f"Mastering {topic}",
                    "subtitle": f"A comprehensive {presentation_type} guide.",
                    "layout": "title_slide",
                    "bullet_points": []
                },
                {
                    "slide_number": 2,
                    "title": "Establishing Core Frameworks",
                    "subtitle": "Foundational elements needed to succeed.",
                    "layout": "content_only",
                    "bullet_points": [
                        f"Define parameters for {topic} to align with domain guidelines.",
                        "Initialize processes by mapping out structural dependencies.",
                        "Establish metrics to monitor operational performance."
                    ]
                },
                {
                    "slide_number": 3,
                    "title": "Core Workflows and Execution Details",
                    "subtitle": "Analyzing deep technical implementation details.",
                    "layout": "two_column_text_image",
                    "bullet_points": [
                        "Execute standard operations in parallel to reduce processing latency.",
                        "Handle integration hooks seamlessly with modular endpoints.",
                        "Monitor structural data consistency across all processing layers."
                    ]
                },
                {
                    "slide_number": 4,
                    "title": "Performance Impact Analysis",
                    "subtitle": "Quantitative measurements of system behaviors.",
                    "layout": "split_text_stats",
                    "bullet_points": [
                        "Observed a drastic decrease in execution time across all modules.",
                        "Optimized resource utilization to align with core operational budgets."
                    ],
                    "stat_callout": "94%",
                    "stat_label": "Efficiency Gains"
                },
                {
                    "slide_number": 5,
                    "title": "Key Recommendations & Checklists",
                    "subtitle": "Actionable guidelines for long-term maintenance.",
                    "layout": "content_only",
                    "bullet_points": [
                        "Conduct weekly health checks on core services to verify telemetry.",
                        "Implement automatic scaling thresholds based on resource utilization.",
                        "Keep system dependencies up to date to leverage security updates."
                    ]
                }
            ]
        }

def validate_slides(slide_content, topic, domain, presentation_type):
    """Step 4: Content Validation Loop."""
    print("🛡️ [4/7] Auditing slide content for repetition and generic headers...")
    
    # 1. Programmatic Scan for blacklisted words
    blacklist = ["core idea", "key components", "how it works", "overview", "benefits", "challenges", "conclusion", "what this covers"]
    failed_blacklist = []
    
    for slide in slide_content.get("slides", []):
        title_lower = slide.get("title", "").lower()
        for term in blacklist:
            if term in title_lower and len(title_lower) < len(term) + 8:  # detects exact or nearly exact generic titles
                failed_blacklist.append(slide["slide_number"])
                break
                
    if not client:
        return slide_content

    # 2. Semantic review via LLM
    prompt = f"""
You are a presentation quality auditor. Review the generated slides for a presentation on "{topic}" (Domain: "{domain}", Type: "{presentation_type}").

Slides Content:
{json.dumps(slide_content, indent=2)}

Critique the slides against these criteria:
1. Duplicate Slide Titles: Are there any duplicate slide titles or highly similar titles?
2. Generic Titles: Do any slide titles contain generic filler words like "Core Idea", "Key Components", "How it works", "Overview", "Benefits", "Challenges", "Conclusion"?
3. Repetition: Is there repetitive content or redundant bullet points across slides?
4. Quality check: Do the slides teach the topic from simple to complex? Is it domain-specific?

If the structure has ANY issues, return:
- "is_valid": false
- "feedback": a list of specific issues found
- "revised_slides": a corrected list of slide objects with revised titles or revised bullet points to replace the problematic slides. Modify ONLY the slides with issues, keeping other slides exactly the same.

If it passes all checks perfectly, return:
- "is_valid": true
- "feedback": []
- "revised_slides": []
"""
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json")
        )
        validation_data = json.loads(clean_json_string(response.text))
        
        if not validation_data.get("is_valid", True) and validation_data.get("revised_slides"):
            print("⚠️ Auditor found issues. Repairing slides...")
            for issue in validation_data.get("feedback", []):
                print(f"   - {issue}")
            
            # Map revisions back to the original list
            revised_map = {s["slide_number"]: s for s in validation_data["revised_slides"]}
            for i, slide in enumerate(slide_content["slides"]):
                num = slide["slide_number"]
                if num in revised_map:
                    print(f"🔄 Repairing Slide {num}: '{slide['title']}' -> '{revised_map[num]['title']}'")
                    slide_content["slides"][i] = revised_map[num]
            print("✅ Slide repairs applied successfully.")
        else:
            print("✨ Content audit passed. No duplicate or generic slide content detected.")
            
        return slide_content
    except Exception as e:
        print(f"⚠️ Validation loop failed: {e}. Proceeding with generated content.")
        return slide_content

def generate_image_queries(slide_content):
    """Step 5: Image Query Generation."""
    print("🎨 [5/7] Generating slide-specific image queries...")
    if not client:
        return {
            "queries": [
                {"slide_number": 3, "query": "business technology workflow process flowchart flat vector illustration"}
            ]
        }

    prompt = f"""
You are a visual design architect. For each of the slides below, generate a highly specific, descriptive search term to find a relevant image on Unsplash/DuckDuckGo.

Slides Content:
{json.dumps(slide_content, indent=2)}

For each slide that has layout "two_column_text_image", generate a search query.
Requirements for search query:
1. Keep the search query extremely short and focused (exactly 3 to 6 words).
2. Do NOT use commas, lists, or multiple alternative options. Just output a single plain-text phrase.
3. Target a single clear visual subject (e.g. "cybersecurity network topology vector", "baking brownie ingredients table", "financial growth line graph").
4. Avoid requesting text in the image.

Return a JSON object with:
- "queries": A list of query objects:
  - "slide_number": integer
  - "query": string
"""
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json")
        )
        return json.loads(clean_json_string(response.text))
    except Exception as e:
        print(f"⚠️ Query generation failed: {e}. Using fallback queries.")
        # Return a simple query for slides with images
        queries = []
        for s in slide_content.get("slides", []):
            if s.get("layout") == "two_column_text_image":
                queries.append({"slide_number": s["slide_number"], "query": f"{s['title']} clean professional illustration"})
        return {"queries": queries}

def download_images(image_queries, temp_dir):
    """Step 6: Image Downloader using duckduckgo_search."""
    print("📥 [6/7] Sourcing and downloading slide-specific images...")
    temp_dir.mkdir(parents=True, exist_ok=True)
    image_paths = {}

    for q_obj in image_queries.get("queries", []):
        slide_num = q_obj["slide_number"]
        query = q_obj["query"].replace(",", " ").strip()
        print(f"🔍 Searching for image: '{query}' (Slide {slide_num})...")
        
        try:
            with DDGS() as ddgs:
                results = list(ddgs.images(query, max_results=5))
            
            downloaded = False
            for idx, r in enumerate(results):
                url = r.get("image")
                if not url:
                    continue
                try:
                    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
                    resp = requests.get(url, headers=headers, timeout=8, stream=True)
                    if resp.status_code == 200:
                        suffix = Path(url).suffix
                        if suffix.lower() not in [".jpg", ".jpeg", ".png", ".webp"]:
                            suffix = ".jpg"
                        
                        out_path = temp_dir / f"slide_{slide_num}{suffix}"
                        with open(out_path, "wb") as f:
                            shutil.copyfileobj(resp.raw, f)
                        
                        # Verify image integrity
                        with Image.open(out_path) as img:
                            img.verify()
                        
                        print(f"   ✅ Downloaded and verified image {idx+1} from {url}")
                        image_paths[slide_num] = str(out_path)
                        downloaded = True
                        break
                except Exception as ex:
                    # Try next URL
                    continue
            
            if not downloaded:
                print(f"   ⚠️ Could not download a valid image for Slide {slide_num}. Skipping.")
        except Exception as e:
            print(f"   ⚠️ Image search failed for Slide {slide_num}: {e}")
            
    return image_paths

def add_fit_image(slide, image_path, left, top, max_width, max_height):
    """Resizes and centers an image inside the target bounding box, preserving aspect ratio."""
    try:
        with Image.open(image_path) as img:
            img_w, img_h = img.size
        
        aspect = img_w / img_h
        box_aspect = max_width / max_height
        
        if aspect > box_aspect:
            # Width is the limiting factor
            w = max_width
            h = max_width / aspect
        else:
            # Height is the limiting factor
            h = max_height
            w = max_height * aspect
            
        # Center it inside the box
        offset_x = (max_width - w) / 2
        offset_y = (max_height - h) / 2
        
        slide.shapes.add_picture(image_path, left + offset_x, top + offset_y, width=w, height=h)
    except Exception as e:
        print(f"⚠️ Failed to insert image: {image_path}. Error: {e}")

def build_presentation(slide_content, image_paths, domain, topic_slug):
    """Step 7: PPT Builder using python-pptx."""
    print("🛠️ [7/7] Compiling and styling PowerPoint slide deck...")
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6] # Blank layout
    
    # Load domain color theme
    theme = THEME_PALETTES.get(domain, THEME_PALETTES["General"])
    bg_color = hex_to_rgb(theme["bg"])
    text_color = hex_to_rgb(theme["text"])
    accent_color = hex_to_rgb(theme["accent"])
    card_color = hex_to_rgb(theme["card"])
    body_color = hex_to_rgb(theme["body_text"])

    for s_idx, slide_data in enumerate(slide_content.get("slides", [])):
        layout = slide_data.get("layout", "content_only")
        title_text = str(slide_data.get("title")) if slide_data.get("title") is not None else ""
        subtitle_text = str(slide_data.get("subtitle")) if slide_data.get("subtitle") is not None else ""
        raw_bullets = slide_data.get("bullet_points")
        if raw_bullets is None:
            bullets = []
        elif isinstance(raw_bullets, list):
            bullets = [str(b) if b is not None else "" for b in raw_bullets]
        else:
            bullets = [str(raw_bullets)]
        
        # Create a new blank slide
        slide = prs.slides.add_slide(blank_layout)
        
        # Set solid color background
        bg_shape = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height
        )
        bg_shape.fill.solid()
        bg_shape.fill.fore_color.rgb = bg_color
        bg_shape.line.fill.background()
        
        if layout == "title_slide":
            # Decorative left stripe
            stripe = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.5), prs.slide_height
            )
            stripe.fill.solid()
            stripe.fill.fore_color.rgb = accent_color
            stripe.line.fill.background()
            
            # Title & Subtitle centered container
            tx_box = slide.shapes.add_textbox(Inches(1.5), Inches(1.8), Inches(10.3), Inches(4.0))
            tf = tx_box.text_frame
            tf.word_wrap = True
            tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
            
            # Title
            p_title = tf.paragraphs[0]
            p_title.text = title_text
            p_title.font.name = "Trebuchet MS"
            p_title.font.size = Pt(44)
            p_title.font.bold = True
            p_title.font.color.rgb = text_color
            p_title.space_after = Pt(20)
            
            # Subtitle
            p_sub = tf.add_paragraph()
            p_sub.text = subtitle_text
            p_sub.font.name = "Arial"
            p_sub.font.size = Pt(20)
            p_sub.font.color.rgb = accent_color
            p_sub.space_after = Pt(30)
            
            # Info
            p_info = tf.add_paragraph()
            p_info.text = f"Domain: {domain}  |  Presentation Outline"
            p_info.font.name = "Arial"
            p_info.font.size = Pt(13)
            p_info.font.color.rgb = body_color

        else:
            # Common Title Area for standard slides
            title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.5), Inches(11.7), Inches(1.2))
            tf_title = title_box.text_frame
            tf_title.word_wrap = True
            tf_title.margin_left = tf_title.margin_top = tf_title.margin_right = tf_title.margin_bottom = 0
            
            p_title = tf_title.paragraphs[0]
            p_title.text = title_text
            p_title.font.name = "Trebuchet MS"
            p_title.font.size = Pt(30)
            p_title.font.bold = True
            p_title.font.color.rgb = text_color
            
            p_sub = tf_title.add_paragraph()
            p_sub.text = subtitle_text
            p_sub.font.name = "Arial"
            p_sub.font.size = Pt(14)
            p_sub.font.color.rgb = accent_color
            
            # Slide divider line
            line = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.6), Inches(11.7), Inches(0.04)
            )
            line.fill.solid()
            line.fill.fore_color.rgb = accent_color
            line.line.fill.background()
            
            if layout == "two_column_text_image":
                # Left column: Text
                tb_left = slide.shapes.add_textbox(Inches(0.8), Inches(2.0), Inches(5.6), Inches(4.5))
                tf_left = tb_left.text_frame
                tf_left.word_wrap = True
                tf_left.margin_left = tf_left.margin_top = tf_left.margin_right = tf_left.margin_bottom = 0
                
                for i, bullet in enumerate(bullets):
                    p = tf_left.paragraphs[0] if i == 0 else tf_left.add_paragraph()
                    p.text = "•  " + str(bullet)
                    p.font.name = "Arial"
                    p.font.size = Pt(16)
                    p.font.color.rgb = body_color
                    p.space_after = Pt(14)
                    
                # Right column: Image
                slide_num = slide_data.get("slide_number")
                if slide_num in image_paths:
                    # Draw a nice clean visual frame card behind the image
                    frame = slide.shapes.add_shape(
                        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.9), Inches(2.0), Inches(5.6), Inches(4.5)
                    )
                    frame.fill.solid()
                    frame.fill.fore_color.rgb = card_color
                    frame.line.color.rgb = accent_color
                    frame.line.width = Pt(1.5)
                    
                    # Fit and overlay the image
                    add_fit_image(slide, image_paths[slide_num], Inches(7.0), Inches(2.1), Inches(5.4), Inches(4.3))
                else:
                    # Stand-in visual placeholder box if image fetch failed
                    ph = slide.shapes.add_shape(
                        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.9), Inches(2.0), Inches(5.6), Inches(4.5)
                    )
                    ph.fill.solid()
                    ph.fill.fore_color.rgb = card_color
                    ph.line.color.rgb = accent_color
                    ph.line.width = Pt(1.5)
                    
                    tb_ph = slide.shapes.add_textbox(Inches(7.1), Inches(3.8), Inches(5.2), Inches(1.0))
                    tf_ph = tb_ph.text_frame
                    tf_ph.word_wrap = True
                    p_ph = tf_ph.paragraphs[0]
                    p_ph.text = "[ Visual Graphic Topic Context ]"
                    p_ph.alignment = PP_ALIGN.CENTER
                    p_ph.font.name = "Arial"
                    p_ph.font.size = Pt(15)
                    p_ph.font.color.rgb = body_color
                    p_ph.font.italic = True
                    
            elif layout == "split_text_stats":
                # Left Column: Bullet points
                tb_left = slide.shapes.add_textbox(Inches(0.8), Inches(2.0), Inches(6.2), Inches(4.5))
                tf_left = tb_left.text_frame
                tf_left.word_wrap = True
                tf_left.margin_left = tf_left.margin_top = tf_left.margin_right = tf_left.margin_bottom = 0
                
                for i, bullet in enumerate(bullets):
                    p = tf_left.paragraphs[0] if i == 0 else tf_left.add_paragraph()
                    p.text = "•  " + str(bullet)
                    p.font.name = "Arial"
                    p.font.size = Pt(16)
                    p.font.color.rgb = body_color
                    p.space_after = Pt(14)
                    
                # Right Column: Big Stat Card
                card = slide.shapes.add_shape(
                    MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.5), Inches(2.0), Inches(5.0), Inches(4.5)
                )
                card.fill.solid()
                card.fill.fore_color.rgb = card_color
                card.line.color.rgb = accent_color
                card.line.width = Pt(2)
                
                # Stat Text
                tb_stat = slide.shapes.add_textbox(Inches(7.7), Inches(2.8), Inches(4.6), Inches(1.5))
                tf_stat = tb_stat.text_frame
                tf_stat.word_wrap = True
                p_stat = tf_stat.paragraphs[0]
                stat_val = slide_data.get("stat_callout")
                p_stat.text = str(stat_val) if stat_val is not None else "N/A"
                p_stat.alignment = PP_ALIGN.CENTER
                p_stat.font.name = "Trebuchet MS"
                p_stat.font.size = Pt(60)
                p_stat.font.bold = True
                p_stat.font.color.rgb = accent_color
                
                # Stat Label
                tb_label = slide.shapes.add_textbox(Inches(7.7), Inches(4.3), Inches(4.6), Inches(1.5))
                tf_label = tb_label.text_frame
                tf_label.word_wrap = True
                p_label = tf_label.paragraphs[0]
                stat_lbl = slide_data.get("stat_label")
                p_label.text = str(stat_lbl) if stat_lbl is not None else ""
                p_label.alignment = PP_ALIGN.CENTER
                p_label.font.name = "Arial"
                p_label.font.size = Pt(16)
                p_label.font.color.rgb = text_color
                p_label.font.bold = True
                
            else: # content_only
                tb_content = slide.shapes.add_textbox(Inches(0.8), Inches(2.0), Inches(11.7), Inches(4.5))
                tf_content = tb_content.text_frame
                tf_content.word_wrap = True
                tf_content.margin_left = tf_content.margin_top = tf_content.margin_right = tf_content.margin_bottom = 0
                
                for i, bullet in enumerate(bullets):
                    p = tf_content.paragraphs[0] if i == 0 else tf_content.add_paragraph()
                    p.text = "•  " + str(bullet)
                    p.font.name = "Arial"
                    p.font.size = Pt(16)
                    p.font.color.rgb = body_color
                    p.space_after = Pt(14)
                    
    # Generate slug for filename
    filename = re.sub(r'[^a-zA-Z0-9]', '_', topic_slug.lower()) + ".pptx"
    output_path = Path(filename)
    prs.save(output_path)
    print(f"🎉 Presentation saved successfully to: {output_path.absolute()}")
    return str(output_path.absolute())

def main():
    print("=========================================")
    print("🎬 AI PowerPoint Presentation Architect")
    print("=========================================\n")
    
    if not GEMINI_API_KEY:
        print("❌ Error: GEMINI_API_KEY environment variable is missing.")
        print("Please add it to the .env file in this directory and try again.")
        sys.exit(1)
        
    topic = input("Enter the presentation topic: ").strip()
    if not topic:
        print("❌ Topic cannot be empty.")
        sys.exit(1)
        
    print("\nSelect Presentation Type:")
    print("1. Educational / Tutorial")
    print("2. Executive Summary")
    print("3. Investor Pitch Deck")
    print("4. Technical Deep Dive")
    print("5. Training Material")
    print("6. Research Report")
    
    type_choice = input("Enter choice (1-6) [Default: 1]: ").strip()
    type_mapping = {
        "1": "Educational",
        "2": "Executive Summary",
        "3": "Investor Pitch Deck",
        "4": "Technical Deep Dive",
        "5": "Training Material",
        "6": "Research Report"
    }
    presentation_type = type_mapping.get(type_choice, "Educational")
    print(f"Selected Presentation Type: {presentation_type}\n")
    
    # Run pipeline
    classification = classify_topic(topic)
    domain = classification.get("domain", "General")
    
    slide_plan = plan_slides(topic, domain, presentation_type)
    
    slide_content = generate_slide_content(topic, domain, presentation_type, slide_plan)
    
    # Audit content
    slide_content = validate_slides(slide_content, topic, domain, presentation_type)
    
    # Generate image queries
    image_queries = generate_image_queries(slide_content)
    
    # Download images
    temp_dir = Path("temp_images")
    image_paths = {}
    try:
        image_paths = download_images(image_queries, temp_dir)
        
        # Build PPTX
        output_pptx = build_presentation(slide_content, image_paths, domain, topic)
        print(f"\n✨ Generation Complete! Open file: {output_pptx}")
        
    finally:
        # Cleanup temporary images
        if temp_dir.exists():
            print("🧹 Cleaning up temporary image directory...")
            shutil.rmtree(temp_dir)
            print("🧹 Cleanup done.")

if __name__ == "__main__":
    main()
