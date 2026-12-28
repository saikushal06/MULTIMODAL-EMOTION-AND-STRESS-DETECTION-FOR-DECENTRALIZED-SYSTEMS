from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# Theme colors
bg = "F8FAFC"
navy = "0F172A"
blue = "2563EB"
green = "16A34A"
gray = "475569"
light = "E2E8F0"
white = "FFFFFF"


def set_font_color(paragraph, hex_color):
    paragraph.font.color.rgb = RGBColor.from_string(hex_color)


def add_title(slide, title, subtitle=None):
    title_box = slide.shapes.title
    if title_box is None:
        title_box = slide.shapes.add_textbox(Inches(0.6), Inches(0.4), Inches(10.5), Inches(0.8))
    title_box.text = title
    title_box.text_frame.paragraphs[0].font.size = Pt(28)
    title_box.text_frame.paragraphs[0].font.bold = True
    set_font_color(title_box.text_frame.paragraphs[0], navy)
    if subtitle:
        shape = slide.shapes.add_textbox(Inches(0.7), Inches(1.0), Inches(10.5), Inches(0.4))
        tf = shape.text_frame
        p = tf.paragraphs[0]
        p.text = subtitle
        p.font.size = Pt(12)
        set_font_color(p, gray)


# Slide 1
slide = prs.slides.add_slide(prs.slide_layouts[6])
slide.background.fill.solid()
slide.background.fill.fore_color.rgb = RGBColor.from_string(bg)

# title block
shape = slide.shapes.add_textbox(Inches(0.8), Inches(1.0), Inches(8.0), Inches(1.0))
shape.text_frame.text = "Multimodal Wellbeing Research Demo"
shape.text_frame.paragraphs[0].font.size = Pt(30)
shape.text_frame.paragraphs[0].font.bold = True
set_font_color(shape.text_frame.paragraphs[0], navy)

shape2 = slide.shapes.add_textbox(Inches(0.9), Inches(2.0), Inches(5.0), Inches(0.5))
shape2.text_frame.text = "Project Learning and Browser Operation Guide"
shape2.text_frame.paragraphs[0].font.size = Pt(18)
set_font_color(shape2.text_frame.paragraphs[0], blue)

# add example blocks
blocks = [
    ("Goal", "Stress and emotion estimation from optional signals"),
    ("Signals", "Physiological + behavioral + text"),
    ("Model", "Adaptive late fusion"),
    ("Audience", "Research demo / learning project"),
]
for i, (title, text) in enumerate(blocks):
    box = slide.shapes.add_shape(1, Inches(0.9 + (i % 2) * 5.9), Inches(3.1 + (i // 2) * 1.5), Inches(4.8), Inches(1.0))
    box.fill.solid()
    box.fill.fore_color.rgb = RGBColor.from_string(white)
    box.line.color.rgb = RGBColor.from_string(light)
    tf = box.text_frame
    p1 = tf.paragraphs[0]
    p1.text = title
    p1.font.bold = True
    p1.font.size = Pt(18)
    set_font_color(p1, navy)
    p2 = tf.add_paragraph()
    p2.text = text
    p2.font.size = Pt(11)
    set_font_color(p2, gray)

# Slide 2
slide = prs.slides.add_slide(prs.slide_layouts[5])
add_title(slide, "1. Project Overview", "What this system is designed to do")
text = """This project is a consent-based research prototype that:
- trains models from user CSV data
- uses physiological, behavioral, and textual features
- predicts stress and emotion labels
- skips missing modalities instead of guessing
- keeps raw data out of long-term storage"""
body = slide.shapes.add_textbox(Inches(0.8), Inches(1.5), Inches(8.8), Inches(4.5))
body.text_frame.text = text
for p in body.text_frame.paragraphs:
    p.font.size = Pt(20)
    set_font_color(p, navy)

# Slide 3
slide = prs.slides.add_slide(prs.slide_layouts[5])
add_title(slide, "2. Main Project Structure", "How the code is organized")
box = slide.shapes.add_textbox(Inches(0.8), Inches(1.5), Inches(11.2), Inches(4.5))
box.text_frame.word_wrap = True
box.text_frame.text = "README.md — project overview\nrequirements.txt — dependencies\nbackend/app.py — core API and ML logic\nbackend/static/index.html — UI page\nbackend/static/app.js — browser interactions\ntests/test_wellbeing.py — test suite\npytest.ini — pytest config"
for p in box.text_frame.paragraphs:
    p.level = 0
    p.font.size = Pt(20)
    set_font_color(p, navy)

# Slide 4
slide = prs.slides.add_slide(prs.slide_layouts[5])
add_title(slide, "3. How the app starts", "Local startup steps")
text = """1. Install dependencies\n2. Start backend with uvicorn\n3. Open http://127.0.0.1:8000\n4. Upload a CSV\n5. Confirm consent\n6. Train and evaluate\n7. Make prediction requests"""
body = slide.shapes.add_textbox(Inches(0.8), Inches(1.7), Inches(10.5), Inches(4.0))
body.text_frame.text = text
for p in body.text_frame.paragraphs:
    p.font.size = Pt(22)
    set_font_color(p, navy)

# Slide 5
slide = prs.slides.add_slide(prs.slide_layouts[5])
add_title(slide, "4. Beginner workflow", "From upload to model output")
text = """Step 1: Select CSV\nStep 2: Check consent\nStep 3: Click Train & evaluate\nStep 4: Review metrics\nStep 5: Go to prediction page\nStep 6: Fill sample values\nStep 7: Click Analyze this sample\nStep 8: Read the estimate and confidence"""
body = slide.shapes.add_textbox(Inches(0.8), Inches(1.7), Inches(11.5), Inches(4.2))
body.text_frame.text = text
for p in body.text_frame.paragraphs:
    p.font.size = Pt(22)
    set_font_color(p, navy)

# Slide 6
slide = prs.slides.add_slide(prs.slide_layouts[5])
add_title(slide, "5. Data format", "What the CSV should include")
text = """Target columns: stress_label, emotion_label\nOptional feature columns:\n- heart_rate\n- hrv\n- eda\n- interaction_count\n- sleep_hours\n- movement_level\n- text\n\nThe app accepts public or consented research data only."""
body = slide.shapes.add_textbox(Inches(0.8), Inches(1.7), Inches(11.4), Inches(4.6))
body.text_frame.text = text
for p in body.text_frame.paragraphs:
    p.font.size = Pt(21)
    set_font_color(p, navy)

# Slide 7
slide = prs.slides.add_slide(prs.slide_layouts[5])
add_title(slide, "6. Prediction logic", "How adaptive late fusion works")
text = """- The app builds a feature row from the new sample\n- It checks which modalities are available\n- Each modality model produces class probabilities\n- Probabilities are averaged across active modalities\n- The class with the highest probability is chosen\n- Missing signals are skipped, not guessed"""
body = slide.shapes.add_textbox(Inches(0.8), Inches(1.7), Inches(11.0), Inches(4.3))
body.text_frame.text = text
for p in body.text_frame.paragraphs:
    p.font.size = Pt(22)
    set_font_color(p, navy)

# Slide 8
slide = prs.slides.add_slide(prs.slide_layouts[5])
add_title(slide, "7. Ethics and research safety", "Important project guardrails")
text = """- Consent is required for model use\n- No raw uploaded data is kept\n- Models run in process memory only\n- This is non-diagnostic research\n- Do not use it for medical decisions\n- Use only public or explicitly consented data"""
body = slide.shapes.add_textbox(Inches(0.8), Inches(1.7), Inches(11.0), Inches(4.3))
body.text_frame.text = text
for p in body.text_frame.paragraphs:
    p.font.size = Pt(22)
    set_font_color(p, navy)

# Slide 9
slide = prs.slides.add_slide(prs.slide_layouts[5])
add_title(slide, "8. Project learning outcome", "What you should understand after this project")
text = """- data validation and preprocessing\n- model training and evaluation\n- FastAPI + frontend app flow\n- multimodal model fusion\n- consent-based AI demo design\n- how to test a Python ML app in practice"""
body = slide.shapes.add_textbox(Inches(0.8), Inches(1.7), Inches(11.0), Inches(4.2))
body.text_frame.text = text
for p in body.text_frame.paragraphs:
    p.font.size = Pt(22)
    set_font_color(p, navy)

# Slide 10
slide = prs.slides.add_slide(prs.slide_layouts[5])
add_title(slide, "9. Final takeaway", "This project is a great beginner ML app")
text = """It connects UI, backend, ML, evaluation, and ethical guardrails into one small system.\n\nThat makes it ideal for learning how real data-driven applications are structured."""
body = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.2), Inches(3.8))
body.text_frame.text = text
for p in body.text_frame.paragraphs:
    p.font.size = Pt(24)
    set_font_color(p, navy)

prs.save("project-learning-presentation.pptx")
print("PowerPoint created successfully: project-learning-presentation.pptx")
