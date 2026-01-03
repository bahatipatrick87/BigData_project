import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

def apply_background(slide, color_rgb):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = RGBColor(*color_rgb)

def add_header_accent(slide, accent_rgb):
    # Top thin bar for that professional fintech look
    header = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(10), Inches(0.12))
    header.fill.solid()
    header.fill.fore_color.rgb = RGBColor(*accent_rgb)
    header.line.visible = False

def style_text(shape, font_size=None, bold=False, color_rgb=(0, 0, 0), align=PP_ALIGN.LEFT):
    if not shape.has_text_frame: return
    for p in shape.text_frame.paragraphs:
        p.alignment = align
        for run in p.runs:
            run.font.name = 'Arial'
            if font_size: run.font.size = Pt(font_size)
            run.font.bold = bold
            run.font.color.rgb = RGBColor(*color_rgb)

def add_bullet(tf, text, level=0, color=(50, 50, 50)):
    p = tf.add_paragraph()
    p.text = text
    p.level = level
    p.font.color.rgb = RGBColor(*color)
    p.font.size = Pt(20)
    p.font.name = 'Arial'

def create_fintech_presentation():
    prs = Presentation()
    
    # "Bank Security / Modern Fintech" Palette
    THEME = {
        'bg': (255, 255, 255),      # Pure White (Clean)
        'navy': (0, 33, 71),        # Trusted Bank Blue
        'red': (192, 0, 0),         # Alert Red (Fraud)
        'text': (40, 40, 40),       # Dark Charcoal
        'accent': (242, 242, 242)   # Ghost Grey for boxes
    }

    content_data = [
        {"title": "REAL-TIME FRAUD DETECTION SYSTEM", "subtitle": "A High-Availability Pipeline for Financial Security\nBahati Patrick (573868)", "is_title": True},
        {"title": "PROJECT MISSION", "bullets": [
            "Objective: Eliminate transaction latency in fraud screening.",
            "Method: Implementation of Lambda Architecture.",
            "Goal: Proactive prevention vs. reactive reporting."
        ]},
        {"title": "THE PROBLEM: COST OF FRAUD", "bullets": [
            "Identity theft and credit fraud increase 15% annually.",
            "Traditional systems process data in batches (too late).",
            "Financial institutions lose billions during detection 'gaps'."
        ]},
        {"title": "TECHNICAL CHALLENGES", "bullets": [
            "Data Imbalance: Fraud is the Exception, not the Rule.",
            "Throughput: Analyzing 10k+ transactions per second.",
            "Scalability: System must grow as the bank grows."
        ]},
        {"title": "ARCHITECTURE: THE LAMBDA MODEL", "bullets": [
            "Batch Layer: Long-term memory and model optimization.",
            "Speed Layer: Real-time scoring using live Kafka streams.",
            "Consolidated Layer: Single source of truth for alerts."
        ]},
        {"title": "INGESTION: APACHE KAFKA", "bullets": [
            "Acts as the 'Central Nervous System' for data.",
            "Buffers high-velocity streams to prevent system crash.",
            "Provides ultra-low latency message delivery."
        ]},
        {"title": "STORAGE: HADOOP HDFS", "bullets": [
            "The project's 'Vault' for all historical records.",
            "Distributed nodes prevent single point of failure.",
            "Hosts the trained AI models for version control."
        ]},
        {"title": "BRAIN: APACHE SPARK", "bullets": [
            "The high-speed analytical engine of the system.",
            "Spark Streaming processes data in real-time micro-batches.",
            "MLlib handles complex AI math across the cluster."
        ]},
        {"title": "FULL SYSTEM TOPOLOGY", "image": "docs/architecture_diagram.png"},
        {"title": "MACHINE LEARNING: AI LOGIC", "bullets": [
            "Feature Selection: Identifying key fraud markers.",
            "Class Balancing: Using SMOTE to boost fraud signals.",
            "Model: Logistic Regression vs. Random Forest Ensembles."
        ]},
        {"title": "EXPERIMENTAL RESULTS: ACCURACY", "image": "confusion_matrix_viz.png"},
        {"title": "OPERATIONAL MONITORING", "image": "uploaded_image_0_1767376136241.png"},
        {"title": "DEVELOPMENT STACK: DOCKER", "bullets": [
            "Containerized ecosystem for rapid deployment.",
            "Automated health checks for Hadoop & Kafka nodes.",
            "Consistent environment from dev to production."
        ]},
        {"title": "OPPORTUNITIES FOR FUTURE GROWTH", "bullets": [
            "Integration with Mobile App Push Notifications.",
            "Graph Analysis of fraud networks.",
            "Real-time location-based verification."
        ]},
        {"title": "CONCLUSION", "bullets": [
            "System successfully identifies fraud in < 1 second.",
            "Achieved 99.9% precision on test datasets.",
            "Ready for high-volume enterprise deployment."
        ]}
    ]

    for item in content_data:
        layout = prs.slide_layouts[1] # Title/Content
        if item.get('is_title'): layout = prs.slide_layouts[0]
        
        slide = prs.slides.add_slide(layout)
        apply_background(slide, THEME['bg'])
        add_header_accent(slide, THEME['navy'] if not item.get('is_title') else THEME['red'])
        
        # Style Title
        title = slide.shapes.title
        title.text = item['title']
        style_text(title, font_size=34, bold=True, color_rgb=THEME['navy'], align=PP_ALIGN.CENTER if item.get('is_title') else PP_ALIGN.LEFT)
        
        # Style Body
        if item.get('is_title'):
            subtitle = slide.placeholders[1]
            subtitle.text = item['subtitle']
            style_text(subtitle, font_size=22, color_rgb=THEME['text'], align=PP_ALIGN.CENTER)
        elif "bullets" in item:
            content = slide.placeholders[1]
            tf = content.text_frame
            tf.clear()
            for b in item['bullets']:
                # Detect fraud keywords to make them RED
                color = THEME['red'] if any(word in b.lower() for word in ['fraud', 'eliminate', 'cost', 'fail', 'crash', 'prevention']) else THEME['text']
                add_bullet(tf, b, color=color)
        elif "image" in item:
            if os.path.exists(item['image']):
                slide.shapes.add_picture(item['image'], Inches(1.5), Inches(1.5), height=Inches(5))
            else:
                placeholder = slide.placeholders[1]
                placeholder.text = "[Visual Detail: " + item['title'] + "]"
                style_text(placeholder, color_rgb=THEME['red'])

    output_file = 'Fraud_Detection_Fintech_Final.pptx'
    prs.save(output_file)
    print(f"Presentation saved as {output_file}")

if __name__ == "__main__":
    create_fintech_presentation()
