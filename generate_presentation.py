import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN

def create_presentation():
    prs = Presentation()

    # Slide 1: Title
    slide_layout = prs.slide_layouts[0]
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    subtitle = slide.placeholders[1]
    title.text = "Real-Time Credit Card Fraud Detection"
    subtitle.text = "A Big Data Approach using Kafka, Spark, and Hadoop\nBahati Patrick (573868)"

    # Slide 2: Problem Statement
    slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    title.text = "Problem Statement"
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.text = "Why Fraud Detection is Challenging:"
    p = tf.add_paragraph()
    p.text = "- High Transaction Velocity: Millions of transactions per second."
    p = tf.add_paragraph()
    p.text = "- Severe Class Imbalance: Fraudulent transactions are < 0.2% of total."
    p = tf.add_paragraph()
    p.text = "- Latency Requirements: Fraud must be caught within seconds, not hours."
    p = tf.add_paragraph()
    p.text = "- Traditional Batch Systems: Too slow to prevent active theft."

    # Slide 3: Solution - Lambda Architecture
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    title.text = "The Solution: Lambda Architecture"
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.text = "Combining Batch and Speed Layers:"
    p = tf.add_paragraph()
    p.text = "- Speed Layer (Spark/Kafka): Real-time analysis and immediate action."
    p = tf.add_paragraph()
    p.text = "- Batch Layer (Hadoop/MapReduce): Deep history, pattern discovery."
    p = tf.add_paragraph()
    p.text = "- Intelligence Layer (Spark MLlib): Continuous learning from data."

    # Slide 4: System Architecture Diagram
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    title.text = "System Architecture & Data Flow"
    # Placeholder for image if exists
    if os.path.exists('docs/architecture_diagram.png'):
        slide.shapes.add_picture('docs/architecture_diagram.png', Inches(1), Inches(2), width=Inches(8))

    # Slide 5: Tech Stack Deep Dive
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    title.text = "Technology Stack"
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.text = "Core Components:"
    p = tf.add_paragraph()
    p.text = "- Apache Kafka: Distributed message bus for ingestion."
    p = tf.add_paragraph()
    p.text = "- Apache Hadoop HDFS: Fault-tolerant storage for models and data."
    p = tf.add_paragraph()
    p.text = "- Apache Spark: Streaming analytics and Machine Learning (MLlib)."
    p = tf.add_paragraph()
    p.text = "- Streamlit: Interactive real-time monitoring dashboard."

    # Slide 6: Machine Learning Implementation
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    title.text = "Machine Learning Strategy"
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.text = "Pipeline Details:"
    p = tf.add_paragraph()
    p.text = "- Algorithms: Random Forest and Logistic Regression."
    p = tf.add_paragraph()
    p.text = "- Feature Engineering: SMOTE (for imbalance), PCA variables, Scaling."
    p = tf.add_paragraph()
    p.text = "- Model Lifecycle: Trained on Hadoop history, deployed to Spark Streaming."

    # Slide 7: Results & Performance
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    title.text = "Experimental Results"
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.text = "Key Metrics:"
    p = tf.add_paragraph()
    p.text = "- Model Accuracy: 99%+"
    p = tf.add_paragraph()
    p.text = "- Detection Latency: < 500ms from transaction to alert."
    p = tf.add_paragraph()
    p.text = "- Scalability: Tested with thousands of messages per second."

    # Slide 8: Real-Time Dashboard
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    title.text = "Live Monitoring Dashboard"
    # Note for images
    tf = slide.placeholders[1].text_frame
    tf.text = "Interactive features include:\n- Live Fraud Alert Table\n- Transaction Frequency Charts\n- Model Performance Visualizations"

    # Slide 9: Conclusion
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    title.text = "Conclusion & Future Work"
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.text = "Impact:"
    p = tf.add_paragraph()
    p.text = "- Successfully built a production-grade Big Data pipeline."
    p = tf.add_paragraph()
    p.text = "- Real-time response capability significantly reduces loss."
    p = tf.add_paragraph()
    tf.add_paragraph().text = "Future Goals: Advanced graph-based fraud detection."

    prs.save('Fraud_Detection_Presentation.pptx')
    print("Presentation saved as Fraud_Detection_Presentation.pptx")

if __name__ == "__main__":
    create_presentation()
