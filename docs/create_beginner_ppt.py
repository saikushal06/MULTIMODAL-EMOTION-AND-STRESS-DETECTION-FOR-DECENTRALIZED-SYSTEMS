from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

bg = "F8FAFC"
navy = "0F172A"
blue = "2563EB"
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
shape = slide.shapes.add_textbox(Inches(0.8), Inches(1.0), Inches(8.5), Inches(1.0))
shape.text_frame.text = "Multimodal Wellbeing Project"
shape.text_frame.paragraphs[0].font.size = Pt(30)
shape.text_frame.paragraphs[0].font.bold = True
set_font_color(shape.text_frame.paragraphs[0], navy)
shape2 = slide.shapes.add_textbox(Inches(0.9), Inches(2.0), Inches(5.8), Inches(0.5))
shape2.text_frame.text = "Beginner operation and learning guide"
shape2.text_frame.paragraphs[0].font.size = Pt(18)
set_font_color(shape2.text_frame.paragraphs[0], blue)
blocks = [
    ("Goal", "Stress and emotion estimation from signals"),
    ("Signals", "Physiological + behavioral + text"),
    ("Model", "Adaptive late fusion"),
    ("Status", "Research demo only"),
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
add_title(slide, "1. What the project does")
text = """This project lets a user:
- upload labeled CSV data
- train stress and/or emotion models
- review evaluation metrics
- make a consent-based prediction
- optionally calibrate modality completeness
- keep raw data out of long-term storage"""
body = slide.shapes.add_textbox(Inches(0.8), Inches(1.7), Inches(10.5), Inches(4.3))
body.text_frame.text = text
for p in body.text_frame.paragraphs:
    p.font.size = Pt(22)
    set_font_color(p, navy)

# Slide 3
slide = prs.slides.add_slide(prs.slide_layouts[5])
add_title(slide, "2. Signal types")
text = """Physiological
- heart rate, HRV, EDA, respiration, skin temperature

Behavioral
- interaction count, activity change, sleep hours, movement level

Linguistic
- short text features such as calm, worry, and stress-related words"""
body = slide.shapes.add_textbox(Inches(0.8), Inches(1.7), Inches(11.0), Inches(4.6))
body.text_frame.text = text
for p in body.text_frame.paragraphs:
    p.font.size = Pt(21)
    set_font_color(p, navy)

# Slide 4
slide = prs.slides.add_slide(prs.slide_layouts[5])
add_title(slide, "3. Browser flow")
text = """1. Start the project with uvicorn
2. Open http://127.0.0.1:8000/
3. Upload a CSV dataset
4. Check consent and train
5. Review evaluation cards
6. Go to prediction tab
7. Enter sample values and click Analyze
8. Read estimate, confidence, and modality usage"""
body = slide.shapes.add_textbox(Inches(0.8), Inches(1.7), Inches(11.0), Inches(4.5))
body.text_frame.text = text
for p in body.text_frame.paragraphs:
    p.font.size = Pt(22)
    set_font_color(p, navy)

# Slide 5
slide = prs.slides.add_slide(prs.slide_layouts[5])
add_title(slide, "4. Training a model")
text = """On the Model & evaluation tab:
- choose a CSV file
- confirm the dataset is public or consented
- click Train & evaluate
- check model metrics
- understand which modality worked best

Required labels:
- stress_label
- emotion_label"""
body = slide.shapes.add_textbox(Inches(0.8), Inches(1.7), Inches(11.0), Inches(4.5))
body.text_frame.text = text
for p in body.text_frame.paragraphs:
    p.font.size = Pt(21)
    set_font_color(p, navy)

# Slide 6
slide = prs.slides.add_slide(prs.slide_layouts[5])
add_title(slide, "5. Making a prediction")
text = """The prediction page asks for:
- purpose
- optional pseudonymous code
- stress and/or emotion request
- physiological values
- behavioral values
- optional text input

The app combines the active modality probabilities and selects the highest one."""
body = slide.shapes.add_textbox(Inches(0.8), Inches(1.7), Inches(11.0), Inches(4.5))
body.text_frame.text = text
for p in body.text_frame.paragraphs:
    p.font.size = Pt(22)
    set_font_color(p, navy)

# Slide 7
slide = prs.slides.add_slide(prs.slide_layouts[5])
add_title(slide, "6. Calibration and privacy")
text = """Optional calibration stores only completeness information.
It does not keep raw samples.
It tracks which modality groups are present.
The app keeps these settings in process memory only.

This is a safe demo pattern for learning, not a production system."""
body = slide.shapes.add_textbox(Inches(0.8), Inches(1.7), Inches(11.0), Inches(4.5))
body.text_frame.text = text
for p in body.text_frame.paragraphs:
    p.font.size = Pt(22)
    set_font_color(p, navy)

# Slide 8
slide = prs.slides.add_slide(prs.slide_layouts[5])
add_title(slide, "7. Research safety and limitations")
text = """This is not for:
- medical diagnosis
- employment decisions
- covert surveillance
- automated intervention

Limitations:
- small demo dataset
- simple English text features
- confidence is not calibrated clinical certainty
- emotion/stress can be context-dependent"""
body = slide.shapes.add_textbox(Inches(0.8), Inches(1.7), Inches(11.0), Inches(4.5))
body.text_frame.text = text
for p in body.text_frame.paragraphs:
    p.font.size = Pt(21)
    set_font_color(p, navy)

# Slide 9
slide = prs.slides.add_slide(prs.slide_layouts[5])
add_title(slide, "8. Beginner learning outcomes")
text = """After this project, you should understand:
- CSV validation and feature preparation
- model training and evaluation
- multimodal fusion logic
- consent and privacy flow
- browser + API integration
- how to test an AI app step by step"""
body = slide.shapes.add_textbox(Inches(0.8), Inches(1.7), Inches(11.0), Inches(4.5))
body.text_frame.text = text
for p in body.text_frame.paragraphs:
    p.font.size = Pt(22)
    set_font_color(p, navy)

# Slide 10
slide = prs.slides.add_slide(prs.slide_layouts[5])
add_title(slide, "9. Final takeaway")
text = """This project is a strong beginner example because it combines:
- frontend UI
- backend API
- ML model training
- evaluation metrics
- ethical guardrails
- real workflow learning"""
body = slide.shapes.add_textbox(Inches(0.8), Inches(1.7), Inches(11.0), Inches(4.2))
body.text_frame.text = text
for p in body.text_frame.paragraphs:
    p.font.size = Pt(24)
    set_font_color(p, navy)

prs.save("project-learning-presentation.pptx")
print("PowerPoint created successfully: project-learning-presentation.pptx")
