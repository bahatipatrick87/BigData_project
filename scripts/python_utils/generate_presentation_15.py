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

def add_header_footer(slide, accent_rgb):
    # Header Accent
    header = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(10), Inches(0.05))
    header.fill.solid()
    header.fill.fore_color.rgb = RGBColor(*accent_rgb)
    header.line.visible = False
    
    # Footer Accent
    footer = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Inches(7.45), Inches(10), Inches(0.05))
    footer.fill.solid()
    footer.fill.fore_color.rgb = RGBColor(*accent_rgb)
    footer.line.visible = False

def style_text(shape, font_size=None, bold=False, color_rgb=(255, 255, 255), align=PP_ALIGN.LEFT):
    if not shape.has_text_frame: return
    for p in shape.text_frame.paragraphs:
        p.alignment = align
        for run in p.runs:
            run.font.name = 'Segoe UI' if 'Segoe UI' in [f.name for f in []] else 'Arial'
            if font_size: run.font.size = Pt(font_size)
            run.font.bold = bold
            run.font.color.rgb = RGBColor(*color_rgb)

def add_bullet(tf, text, level=0, color=(255, 255, 255)):
    p = tf.add_paragraph()
    p.text = text
    p.level = level
    p.font.color.rgb = RGBColor(*color)
    p.font.size = Pt(18)

def create_ultimate_presentation():
    prs = Presentation()
    
    # Stylized Palettes
    PALETTE = {
        'bg': (10, 25, 47),      # Deep Navy/Modern Tech
        'accent': (100, 255, 218), # Cyber Teal
        'text': (204, 214, 246), # Soft Silver
        'title': (255, 255, 255),
        'highlight': (250, 100, 100) # Warning Red
    }

    slides_content = [
        # 1. Title
        {"title": "REAL-TIME FRAUD INTELLIGENCE", "subtitle": "Enterprise Big Data Defense System\nBahati Patrick (573868)"},
        # 2. Executive Summary
        {"title": "EXECUTIVE SUMMARY", "bullets": [
            "Objective: Detect & prevent credit card fraud in < 200ms.",
            "Stack: Kafka, Spark Streaming, Hadoop HDFS, Docker.",
            "Outcome: 99.9% prediction accuracy on Imbalanced Data."
        ]},
        # 3. Problem Statement
        {"title": "THE PROBLEM: SMART CRIMINALS", "bullets": [
            "Fraudulent transactions cost banks $30B+ annually.",
            "Traditional Batch Processing is too slow (hours/days).",
            "Detection must be done before the transaction clears."
        ]},
        # 4. Data Challenges
        {"title": "DATA CHALLENGES", "bullets": [
            "Volume: Billions of records for training.",
            "Velocity: Microsecond ingestion requirements.",
            "Class Imbalance: Fraud is 0.17% of transactions (The Needle)."
        ]},
        # 5. Proposed Solution: Lambda
        {"title": "THE LAMBDA ARCHITECTURE", "bullets": [
            "Speed Layer: Real-time inference via Spark Streaming.",
            "Batch Layer: Deep memory and archival via Hadoop.",
            "Serving Layer: Alerts & Dashboard for human response."
        ]},
        # 6. Apache Kafka: The Pulse
        {"title": "KAFKA: SECURE INGESTION", "bullets": [
            "Acts as a fault-tolerant message buffer.",
            "Decouples producers (terminals) from consumers (Spark).",
            "Guarantees 'At-Least-Once' delivery of transactions."
        ]},
        # 7. Apache Hadoop: The Memory
        {"title": "HADOOP: DISTRIBUTED STORAGE", "bullets": [
            "HDFS stores petabytes of historical transaction logs.",
            "Provides the 'Big Data' needed to train AI models.",
            "Architecture: 1 Namenode + Scalable Datanote Cluster."
        ]},
        # 8. Apache Spark: The Brain
        {"title": "SPARK: DISTRIBUTED COMPUTE", "bullets": [
            "Processing 100x faster than traditional MapReduce.",
            "MLlib: Handles SMOTE and Random Forest training.",
            "Streaming: Micro-batching for real-time inference."
        ]},
        # 9. System Architecture Diagram
        {"title": "SYSTEM ARCHITECTURE FLOW", "image": "docs/architecture_diagram.png"},
        # 10. Machine Learning Strategy
        {"title": "AI & MACHINE LEARNING PIPELINE", "bullets": [
            "Preprocessing: PCA features + Standard Scaling.",
            "Resampling: SMOTE to balance the 0.17% fraud rate.",
            "Modeling: Logistic Regression vs Random Forest Ensemble."
        ]},
        # 11. Model Evaluation Results
        {"title": "MODEL EVALUATION: ACCURACY", "image": "confusion_matrix_viz.png"},
        # 12. Real-Time Dashboard
        {"title": "REAL-TIME MONITORING UI", "image": "uploaded_image_0_1767376136241.png"},
        # 13. Implementation Highlights
        {"title": "IMPLEMENTATION HIGHLIGHTS", "bullets": [
            "Production-grade Docker Orchestration.",
            "Resilient Spark Checkpointing on HDFS.",
            "Automated Model Versioning & Deployment."
        ]},
        # 14. Future Enhancements
        {"title": "FUTURE ENHANCEMENTS", "bullets": [
            "Graph-based Fraud Detection (Neo4j).",
            "Deep Learning (LSTMs) for sequence analysis.",
            "Dynamic User-Profiling in real-time."
        ]},
        # 15. Conclusion & Q&A
        {"title": "CONCLUSION", "bullets": [
            "Hadoop/Spark/Kafka integration successfully validated.",
            "Near-zero detection latency achieved.",
            "Scalable foundation built for enterprise banking."
        ]}
    ]

    for item in slides_content:
        layout = prs.slide_layouts[1] # Title and Content
        if "subtitle" in item: layout = prs.slide_layouts[0]
        
        slide = prs.slides.add_slide(layout)
        apply_background(slide, PALETTE['bg'])
        add_header_footer(slide, PALETTE['accent'])
        
        # Style Title
        title = slide.shapes.title
        title.text = item['title']
        style_text(title, font_size=36, bold=True, color_rgb=PALETTE['accent'], align=PP_ALIGN.CENTER if "subtitle" in item else PP_ALIGN.LEFT)
        
        # Style Body
        if "subtitle" in item:
            subtitle = slide.placeholders[1]
            subtitle.text = item['subtitle']
            style_text(subtitle, font_size=24, color_rgb=PALETTE['text'], align=PP_ALIGN.CENTER)
        elif "bullets" in item:
            content = slide.placeholders[1]
            tf = content.text_frame
            tf.clear()
            for b in item['bullets']:
                add_bullet(tf, b, color=PALETTE['text'])
        elif "image" in item:
            if os.path.exists(item['image']):
                slide.shapes.add_picture(item['image'], Inches(1), Inches(1.5), height=Inches(5))
            else:
                placeholder = slide.placeholders[1]
                placeholder.text = f"[Image: {item['title']} Placeholder]"
                style_text(placeholder, color_rgb=PALETTE['highlight'])

    output_path = 'Fraud_Detection_Master_15_Slides.pptx'
    prs.save(output_path)
    print(f"Grand Presentation saved as {output_path}")

if __name__ == "__main__":
    create_ultimate_presentation()
