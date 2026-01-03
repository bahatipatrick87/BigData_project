import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

def apply_clean_background(slide):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = RGBColor(255, 255, 255)

def style_text_minimal(shape, font_size=None, bold=False, color_rgb=(0, 0, 0), align=PP_ALIGN.LEFT):
    if not shape.has_text_frame: return
    for p in shape.text_frame.paragraphs:
        p.alignment = align
        for run in p.runs:
            run.font.name = 'Arial'
            if font_size: run.font.size = Pt(font_size)
            run.font.bold = bold
            run.font.color.rgb = RGBColor(*color_rgb)

def add_minimal_bullet(tf, text, level=0):
    p = tf.add_paragraph()
    p.text = text
    p.level = level
    p.font.color.rgb = RGBColor(0, 0, 0)
    p.font.size = Pt(24) # Looking at the image, bullets are quite large and clear
    p.font.name = 'Arial'

def create_minimal_presentation():
    prs = Presentation()
    
    # 15 Slides Content
    content_data = [
        {"title": "Real-Time Credit Card Fraud Detection System", "subtitle": "Bahati Patrick (573868)", "is_title": True},
        {"title": "Presentation Overview", "bullets": [
            "Problem Statement & Motivation",
            "Dataset Description",
            "System Architecture",
            "Technology Stack",
            "Implementation Details",
            "Results & Evaluation",
            "Live Dashboard & Outputs",
            "Conclusion & Future Work"
        ]},
        {"title": "Problem Statement & Motivation", "bullets": [
            "Increasing financial losses due to credit card fraud.",
            "Traditional banking systems suffer from detection latency.",
            "Need for real-time prevention using high-velocity data streams."
        ]},
        {"title": "Dataset Description", "bullets": [
            "Source: European cardholder transactions.",
            "Volume: 284,807 transactions.",
            "Imbalance: Only 492 fraud cases (0.17%).",
            "Features: PCA-transformed numerical variables (V1-V28)."
        ]},
        {"title": "System Architecture", "image": "docs/architecture_diagram.png"},
        {"title": "Technology Stack", "bullets": [
            "Apache Kafka: Real-time data ingestion.",
            "Apache Hadoop HDFS: Scalable historical storage.",
            "Apache Spark: Distributed stream processing.",
            "Streamlit: Interactive monitoring dashboard."
        ]},
        {"title": "Implementation: Kafka Ingestion", "bullets": [
            "Python Producer simulates real-world transaction swipes.",
            "Transactional data published to the 'transactions' topic.",
            "Buffers high-speed data for downstream processing."
        ]},
        {"title": "Implementation: Hadoop Storage", "bullets": [
            "HDFS stores the large-scale CSV dataset.",
            "Hosts the saved Spark ML models after training.",
            "Ensures data durability and cluster scalability."
        ]},
        {"title": "Implementation: Spark Processing", "bullets": [
            "Trains Logistic Regression and Random Forest models.",
            "Implements SMOTE to handle class imbalance.",
            "Spark Streaming performs real-time fraud scoring."
        ]},
        {"title": "Model Performance & Results", "image": "confusion_matrix_viz.png"},
        {"title": "Live Dashboard Visualization", "image": "uploaded_image_0_1767376136241.png"},
        {"title": "Accuracy & Evaluation Metrics", "bullets": [
            "Accuracy: Over 99.9%.",
            "Recovery: High F1-score for fraud detection.",
            "Low Latency: Millisecond inference speeds."
        ]},
        {"title": "Security & Fault Tolerance", "bullets": [
            "Dockerized containers for environment consistency.",
            "Spark Checkpointing ensures state recovery.",
            "Kafka replication prevents data loss."
        ]},
        {"title": "Future Work", "bullets": [
            "Integration of Deep Learning (RNN/LSTM).",
            "Graph-based fraud relationship mapping.",
            "Deployment to cloud-native clusters (AWS/GCP)."
        ]},
        {"title": "Conclusion", "bullets": [
            "Successfully built a low-latency fraud detection system.",
            "Leveraged the power of Hadoop, Spark, and Kafka.",
            "Proven potential for real-world banking impact."
        ]}
    ]

    for item in content_data:
        layout = prs.slide_layouts[1] # Title/Content
        if item.get('is_title'): layout = prs.slide_layouts[0]
        
        slide = prs.slides.add_slide(layout)
        apply_clean_background(slide)
        
        # Style Title (Matching the image - simple, centered, black)
        title = slide.shapes.title
        title.text = item['title']
        style_text_minimal(title, font_size=40, bold=False, color_rgb=(0, 0, 0), align=PP_ALIGN.CENTER)
        
        # Style Body
        if item.get('is_title'):
            subtitle = slide.placeholders[1]
            subtitle.text = item['subtitle']
            style_text_minimal(subtitle, font_size=24, color_rgb=(100, 100, 100), align=PP_ALIGN.CENTER) # Slight grey for subtitle
        elif "bullets" in item:
            content = slide.placeholders[1]
            tf = content.text_frame
            tf.clear()
            for b in item['bullets']:
                add_minimal_bullet(tf, b)
        elif "image" in item:
            if os.path.exists(item['image']):
                slide.shapes.add_picture(item['image'], Inches(1), Inches(1.5), height=Inches(5))
            else:
                placeholder = slide.placeholders[1]
                placeholder.text = "[Visual: " + item['title'] + "]"
                style_text_minimal(placeholder, align=PP_ALIGN.CENTER)

    output_path = 'Fraud_Detection_Minimalist_15.pptx'
    prs.save(output_path)
    print(f"Minimalist Presentation saved as {output_path}")

if __name__ == "__main__":
    create_minimal_presentation()
