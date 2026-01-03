from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
import os

# Create presentation
prs = Presentation()

# Constants for design
DARK_BG = RGBColor(14, 17, 23)
CYAN = RGBColor(0, 255, 255)
WHITE = RGBColor(255, 255, 255)
GRAY = RGBColor(200, 200, 200)
GREEN = RGBColor(0, 255, 0)

def set_dark_background(slide):
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = DARK_BG

def add_slide_with_notes(prs, layout_idx, title_text, notes_text):
    slide_layout = prs.slide_layouts[layout_idx]
    slide = prs.slides.add_slide(slide_layout)
    set_dark_background(slide)
    
    title = slide.shapes.title
    title.text = title_text
    title.text_frame.paragraphs[0].font.color.rgb = CYAN
    
    # Add speaker notes
    notes_slide = slide.notes_slide
    text_frame = notes_slide.notes_text_frame
    text_frame.text = notes_text
    
    return slide

def add_bullet_points(slide, bullets):
    body_shape = slide.placeholders[1]
    tf = body_shape.text_frame
    tf.text = bullets[0]
    tf.paragraphs[0].font.color.rgb = WHITE
    
    for bullet in bullets[1:]:
        p = tf.add_paragraph()
        p.text = bullet
        p.font.color.rgb = WHITE
        p.level = 0

# --- SLIDES ---

# 1. Title Slide
slide = add_slide_with_notes(prs, 0, "Real-Time Credit Card\nFraud Detection System", 
    "Welcome to the presentation on our Real-Time Fraud Detection System. "
    "Today, we will walk through a production-grade Lambda Architecture that combines "
    "the speed of live streaming with the depth of big data historical analysis.")
subtitle = slide.placeholders[1]
subtitle.text = "A Big Data Implementation by Bahati Patrick"
subtitle.text_frame.paragraphs[0].font.color.rgb = GRAY

# 2. Problem Statement: Challenge vs Solution
slide = add_slide_with_notes(prs, 1, "The Challenge vs The Solution", 
    "The Problem: Fraud is instant and hidden. Batch systems are too slow. "
    "Our Solution: We built a Lambda Pipeline. Kafka acts as the invincible buffer, "
    "Spark acts as the real-time brain, and HDFS provides the long-term memory.")
add_bullet_points(slide, [
    "CHALLENGE: High-velocity data spikes and extreme class imbalance.",
    "SOLUTION: Decoupled architecture using Apache Kafka.",
    "CHALLENGE: Identifying 'Needle in a Haystack' fraud cases (0.17%).",
    "SOLUTION: Spark ML with Logistic Regression optimized for AUC-ROC."
])

# 3. Technical Architecture
slide = add_slide_with_notes(prs, 1, "System Architecture (Lambda)", 
    "This is our Technical Architecture diagram. On the left, we have the ingestion layer with Kafka. "
    "In the center, the processing layers—Speed (Spark Streaming) and Batch (Spark Master). "
    "On the right, we have our Sinks: the Real-Time Dashboard and the HDFS Archive.")
# Image is in big_data/docs/technical_architecture.png
img_path = os.path.join(os.path.dirname(__file__), '..', 'docs', 'technical_architecture.png')
if os.path.exists(img_path):
    slide.shapes.add_picture(img_path, Inches(1), Inches(1.5), width=Inches(8))

# 4. Experimental Results
slide = add_slide_with_notes(prs, 1, "Model Performance Results", 
    "We compared Random Forest and Logistic Regression. While Random Forest had higher accuracy, "
    "Logistic Regression won with an AUC-ROC of 0.9695. In fraud detection, AUC-ROC is superior "
    "because it measures the model's ability to distinguish between classes regardless of the threshold.")
add_bullet_points(slide, [
    "Dataset: 284,807 transactions (Highly Imbalanced).",
    "Logistic Regression Score: 0.9695 AUC-ROC.",
    "High Precision: Only 8 False Positives out of 56k test samples.",
    "Efficient: Training time reduced to 3.59 seconds."
])

# 5. Live Dashboard Results
slide = add_slide_with_notes(prs, 1, "Real-Time Dashboard Monitoring", 
    "This is a live capture of our Streamlit dashboard. It shows 400 detections in the current session. "
    "The dashboard visualizes the confusion matrix and system health live, allowing "
    "security officers to respond to alerts within milliseconds.")
# Image is in big_data/docs/dashboard_results.png
db_img_path = os.path.join(os.path.dirname(__file__), '..', 'docs', 'dashboard_results.png')
if os.path.exists(db_img_path):
    slide.shapes.add_picture(db_img_path, Inches(1), Inches(1.5), width=Inches(8))

# 6. Conclusion & Future Roadmap
slide = add_slide_with_notes(prs, 1, "Conclusion & Future Work", 
    "To conclude, our system successfully bridges high-speed data engineering with advanced predictive analytics. "
    "For future work, we recommend integrating Deep Learning for temporal patterns and GraphX for identifying fraud networks.")
add_bullet_points(slide, [
    "✅ Scalable: Can handle millions of transactions via Kafka partitioning.",
    "✅ Resilient: HDFS ensures zero data loss for historical auditing.",
    "⭐ Recommendation 1: Neural Networks (LSTM) for sequence detection.",
    "⭐ Recommendation 2: Spark GraphX for fraud network mapping."
])

# Save
output_path = os.path.join(os.path.dirname(__file__), '..', 'Fraud_Detection_Presentation_Final.pptx')
prs.save(output_path)
print(f"✅ Enhanced PPTX Generated at: {output_path}")
