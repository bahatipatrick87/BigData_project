import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

def apply_slide_background(slide, color_rgb):
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = RGBColor(*color_rgb)

def add_accent_bar(slide, color_rgb):
    # Add a thin stylish accent line at the top
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(10), Inches(0.1)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = RGBColor(*color_rgb)
    line.line.visible = False

def set_text_style(shape, font_size=None, bold=False, color_rgb=(255, 255, 255), alignment=PP_ALIGN.LEFT):
    for paragraph in shape.text_frame.paragraphs:
        paragraph.alignment = alignment
        for run in paragraph.runs:
            if font_size:
                run.font.size = Pt(font_size)
            run.font.bold = bold
            run.font.color.rgb = RGBColor(*color_rgb)
            run.font.name = 'Arial'

def create_pro_presentation():
    prs = Presentation()
    
    # Define Color Palette (Modern Dark Theme)
    BG_COLOR = (18, 18, 18) # Dark Charcoal
    ACCENT_COLOR = (0, 120, 212) # Modern Blue
    TEXT_COLOR = (240, 240, 240)
    HIGHLIGHT_COLOR = (255, 191, 0) # Amber/Gold for labels

    # Slide 1: Title
    slide_layout = prs.slide_layouts[0]
    slide = prs.slides.add_slide(slide_layout)
    apply_slide_background(slide, BG_COLOR)
    add_accent_bar(slide, ACCENT_COLOR)

    title = slide.shapes.title
    title.text = "NEXT-GEN FRAUD DETECTION"
    set_text_style(title, font_size=44, bold=True, color_rgb=HIGHLIGHT_COLOR, alignment=PP_ALIGN.CENTER)
    
    subtitle = slide.placeholders[1]
    subtitle.text = "Distributed Real-Time Intelligence with Kafka, Spark & Hadoop\nPresented by: Bahati Patrick (573868)"
    set_text_style(subtitle, font_size=20, color_rgb=TEXT_COLOR, alignment=PP_ALIGN.CENTER)

    # Slide 2: The High-Stakes Problem
    slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(slide_layout)
    apply_slide_background(slide, BG_COLOR)
    add_accent_bar(slide, ACCENT_COLOR)

    title = slide.shapes.title
    title.text = "THE PROBLEM: WHY TRADITIONAL SYSTEMS FAIL"
    set_text_style(title, font_size=32, bold=True, color_rgb=HIGHLIGHT_COLOR)

    content = slide.placeholders[1]
    tf = content.text_frame
    tf.text = "Modern banking faces massive threats:"
    p = tf.add_paragraph(); p.text = "• Velocity: Millisecond swiping across the globe."
    p = tf.add_paragraph(); p.text = "• Imbalance: Identifying a 'needle in a haystack' (<0.2% fraud)."
    p = tf.add_paragraph(); p.text = "• Legacy Lag: Batch processing catches fraud 'too late'."
    set_text_style(content, font_size=22, color_rgb=TEXT_COLOR)

    # Slide 3: Speed vs Batch (Lambda)
    slide = prs.slides.add_slide(slide_layout)
    apply_slide_background(slide, BG_COLOR)
    add_accent_bar(slide, ACCENT_COLOR)
    
    title = slide.shapes.title
    title.text = "THE SOLUTION: LAMBDA ARCHITECTURE"
    set_text_style(title, font_size=32, bold=True, color_rgb=HIGHLIGHT_COLOR)

    content = slide.placeholders[1]
    tf = content.text_frame
    p = tf.add_paragraph(); p.text = "⚡ SPEED LAYER (Kafka + Spark Streaming)"
    p.font.bold = True; p.font.color.rgb = RGBColor(*ACCENT_COLOR)
    p = tf.add_paragraph(); p.text = "Real-time inference. Stop transactions before they clear."
    
    p = tf.add_paragraph(); p.text = "\n📦 BATCH LAYER (Hadoop HDFS + MapReduce)"
    p.font.bold = True; p.font.color.rgb = RGBColor(100, 200, 100) # Green for Hadoop
    p = tf.add_paragraph(); p.text = "Deep historical memory. Pattern discovery & model retraining."
    set_text_style(content, font_size=20, color_rgb=TEXT_COLOR)

    # Slide 4: Real-World Performance
    slide = prs.slides.add_slide(slide_layout)
    apply_slide_background(slide, BG_COLOR)
    add_accent_bar(slide, ACCENT_COLOR)
    
    title = slide.shapes.title
    title.text = "RESULTS: MODEL ACCURACY & PERFORMANCE"
    set_text_style(title, font_size=32, bold=True, color_rgb=HIGHLIGHT_COLOR)

    if os.path.exists('confusion_matrix_viz.png'):
        slide.shapes.add_picture('confusion_matrix_viz.png', Inches(5), Inches(1.5), height=Inches(5))
    
    left_content = slide.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(4), Inches(5))
    tf = left_content.text_frame
    p = tf.add_paragraph(); p.text = "Model: Random Forest Ensemble"
    p = tf.add_paragraph(); p.text = "Accuracy: 99.98%"
    p = tf.add_paragraph(); p.text = "Recall: 0.85 (High Catch Rate)"
    p = tf.add_paragraph(); p.text = "Latency: < 0.2s Processing Time"
    set_text_style(left_content, font_size=24, color_rgb=TEXT_COLOR)

    # Slide 5: Real-Time Dashboard
    slide = prs.slides.add_slide(slide_layout)
    apply_slide_background(slide, BG_COLOR)
    add_accent_bar(slide, ACCENT_COLOR)
    
    title = slide.shapes.title
    title.text = "OPERATIONAL MONITORING"
    set_text_style(title, font_size=32, bold=True, color_rgb=HIGHLIGHT_COLOR)

    if os.path.exists('uploaded_image_0_1767376136241.png'):
        slide.shapes.add_picture('uploaded_image_0_1767376136241.png', Inches(1), Inches(1.5), width=Inches(8))
    
    # Slide 6: Conclusion
    slide = prs.slides.add_slide(slide_layout)
    apply_slide_background(slide, BG_COLOR)
    add_accent_bar(slide, ACCENT_COLOR)
    
    title = slide.shapes.title
    title.text = "CONCLUSION: A PRODUCTION-READY FUTURE"
    set_text_style(title, font_size=32, bold=True, color_rgb=HIGHLIGHT_COLOR, alignment=PP_ALIGN.CENTER)

    content = slide.placeholders[1]
    tf = content.text_frame
    tf.text = "Key Takeaways:"
    p = tf.add_paragraph(); p.text = "✅ Distributed scaling using Spark Cluster nodes."
    p = tf.add_paragraph(); p.text = "✅ Fault-tolerant storage with Hadoop replication."
    p = tf.add_paragraph(); p.text = "✅ Real-time intelligence reduces financial risk immediately."
    set_text_style(content, font_size=22, color_rgb=TEXT_COLOR, alignment=PP_ALIGN.CENTER)

    prs.save('Fraud_Detection_Pro.pptx')
    print("Pro Presentation saved.")

if __name__ == "__main__":
    create_pro_presentation()
