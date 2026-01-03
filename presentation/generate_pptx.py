from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
import os
import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch

# Paths
HERE = Path(__file__).parent
ASSETS = HERE / 'assets'
ASSETS.mkdir(exist_ok=True)
TRAIN_JSON = (HERE.parent / 'processor' / 'training_results.json')
CONF_TXT = (HERE.parent / 'processor' / 'confusion_matrix.txt')

# Create presentation
prs = Presentation()

# Helpers
def set_light_background(slide):
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = RGBColor(255, 255, 255)

def add_title_slide(prs, title_text, subtitle_text, cover_path=None):
    slide_layout = prs.slide_layouts[0]
    slide = prs.slides.add_slide(slide_layout)
    set_light_background(slide)
    title = slide.shapes.title
    subtitle = slide.placeholders[1]
    title.text = title_text
    subtitle.text = subtitle_text
    title.text_frame.paragraphs[0].font.color.rgb = RGBColor(0, 51, 102)
    subtitle.text_frame.paragraphs[0].font.color.rgb = RGBColor(80, 80, 80)
    if cover_path and cover_path.exists():
        slide.shapes.add_picture(str(cover_path), Inches(6.2), Inches(0.6), width=Inches(3))

def add_content_slide(prs, title, bullets):
    slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(slide_layout)
    set_light_background(slide)
    slide.shapes.title.text = title
    slide.shapes.title.text_frame.paragraphs[0].font.color.rgb = RGBColor(0,51,102)
    body = slide.placeholders[1].text_frame
    body.clear()
    if bullets:
        body.text = bullets[0]
        body.paragraphs[0].font.color.rgb = RGBColor(40,40,40)
        for b in bullets[1:]:
            p = body.add_paragraph()
            p.text = b
            p.font.color.rgb = RGBColor(40,40,40)

def add_code_slide(prs, title, code):
    slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(slide_layout)
    set_light_background(slide)
    slide.shapes.title.text = title
    slide.shapes.title.text_frame.paragraphs[0].font.color.rgb = RGBColor(0,51,102)
    left = Inches(0.6); top = Inches(1.8); width = Inches(9); height = Inches(4.5)
    tx = slide.shapes.add_textbox(left, top, width, height)
    tf = tx.text_frame
    tf.text = code
    for p in tf.paragraphs:
        p.font.name = 'Courier New'
        p.font.size = Pt(12)
        p.font.color.rgb = RGBColor(40,40,40)

def add_image_slide(prs, title, img_path, left=Inches(1), top=Inches(1.6), width=Inches(8)):
    slide_layout = prs.slide_layouts[5] if len(prs.slide_layouts) > 5 else prs.slide_layouts[1]
    slide = prs.slides.add_slide(slide_layout)
    set_light_background(slide)
    slide.shapes.title.text = title
    slide.shapes.title.text_frame.paragraphs[0].font.color.rgb = RGBColor(0,51,102)
    if img_path.exists():
        slide.shapes.add_picture(str(img_path), left, top, width=width)

def create_architecture_image(out_path):
    # Create a simple architecture diagram: Kafka -> Spark -> HDFS
    fig, ax = plt.subplots(figsize=(8,2))
    ax.axis('off')
    boxes = ["Apache Kafka\n(Producer/Topic)", "Spark Streaming\n(Processing)", "HDFS / Models\n(Storage)"]
    xs = [0.05, 0.38, 0.71]
    for x, label in zip(xs, boxes):
        bbox = FancyBboxPatch((x, 0.25), 0.22, 0.5, boxstyle='round,pad=0.1', linewidth=1.2, facecolor='#dff0ff', edgecolor='#2b6ea3')
        ax.add_patch(bbox)
        ax.text(x+0.11, 0.5, label, ha='center', va='center', fontsize=10, color='#033a63')
    # arrows
    for x in [0.27, 0.60]:
        ax.annotate('', xy=(x+0.08, 0.5), xytext=(x-0.08, 0.5), arrowprops=dict(arrowstyle='->', color='#2b6ea3', linewidth=2))
    ax.set_xlim(0,1)
    ax.set_ylim(0,1)
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()

def create_dashboard_screenshot(out_path, results):
    # Compose confusion matrix, distribution and metrics into a dashboard-like image
    fig = plt.figure(figsize=(10,4), facecolor='white')
    gs = fig.add_gridspec(2, 4, width_ratios=[1,1,1,1], height_ratios=[1,1])
    # Metrics area
    ax0 = fig.add_subplot(gs[:, 0:1])
    ax0.axis('off')
    ds = results.get('dataset', {})
    best = results.get('best_model', {})
    text = [f"Total Records: {ds.get('total_records',0)}",
            f"Fraud Count: {ds.get('fraud_count',0)}",
            f"Best Model: {best.get('name','N/A')}",
            f"Best AUC: {best.get('auc_roc',0):.3f}"]
    ax0.text(0, 0.9, "System Metrics", fontsize=14, fontweight='bold', color='#033a63')
    for i, t in enumerate(text):
        ax0.text(0, 0.7-0.18*i, t, fontsize=11, color='#2b6ea3')

    # Confusion matrix
    ax1 = fig.add_subplot(gs[0,1])
    cmj = results['models'].get('logistic_regression', {}).get('confusion_matrix')
    if cmj:
        cm = np.array([[cmj.get('tn',0), cmj.get('fp',0)],[cmj.get('fn',0), cmj.get('tp',0)]])
    else:
        cm = np.array([[0,0],[0,0]])
    im = ax1.imshow(cm, cmap='Blues')
    ax1.set_title('Confusion Matrix (LR)', color='#033a63')
    ax1.set_xticks([0,1]); ax1.set_yticks([0,1])
    ax1.set_xticklabels(['Pred Normal','Pred Fraud'], color='#033a63')
    ax1.set_yticklabels(['Actual Normal','Actual Fraud'], color='#033a63')
    for (i,j), val in np.ndenumerate(cm):
        ax1.text(j, i, int(val), ha='center', va='center', color='black')

    # Distribution
    ax2 = fig.add_subplot(gs[0,2:4])
    total = ds.get('total_records', 0)
    fraud = ds.get('fraud_count', 0)
    normal = total - fraud
    ax2.bar(['Normal','Fraud'], [normal, fraud], color=['#2ca02c','#d62728'])
    ax2.set_title('Class Distribution', color='#033a63')
    ax2.set_ylabel('Count', color='#033a63')

    # AUC/PR small chart
    ax3 = fig.add_subplot(gs[1,1:3])
    rf = results['models'].get('random_forest', {}).get('auc_roc', 0)
    lr = results['models'].get('logistic_regression', {}).get('auc_roc', 0)
    ax3.bar(['Random Forest','Logistic Regression'], [rf, lr], color=['#1f77b4','#ff7f0e'])
    ax3.set_ylim(0,1)
    ax3.set_title('AUC-ROC Comparison', color='#033a63')

    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()
# Generate charts from training results
if TRAIN_JSON.exists():
    with open(TRAIN_JSON) as f:
        results = json.load(f)

    # AUC comparison bar chart
    aucs = {k: v for k, v in results.get('comparison', {}).get('auc_roc', {}).items() if k in ('random_forest','logistic_regression')}
    if aucs:
        labels = list(aucs.keys())
        vals = [results['models'][k]['auc_roc'] for k in labels]
        plt.figure(figsize=(6,3))
        bars = plt.bar(labels, vals, color=['#1f77b4','#ff7f0e'])
        plt.ylim(0.0,1.0)
        plt.title('AUC-ROC Comparison')
        for bar, val in zip(bars, vals):
            plt.text(bar.get_x()+bar.get_width()/2, val+0.01, f"{val:.3f}", ha='center')
        auc_img = ASSETS / 'auc_comparison.png'
        plt.tight_layout()
        plt.savefig(auc_img)
        plt.close()

    # Class distribution pie
    dataset = results.get('dataset', {})
    if dataset:
        sizes = [dataset.get('normal_count',0), dataset.get('fraud_count',0)]
        labels = ['Normal','Fraud']
        plt.figure(figsize=(4,4))
        plt.pie(sizes, labels=labels, autopct='%1.2f%%', colors=['#2ca02c','#d62728'])
        plt.title('Class Distribution')
        pie_img = ASSETS / 'class_distribution.png'
        plt.savefig(pie_img)
        plt.close()

    # Confusion matrix heatmap from JSON if present
    cm = None
    try:
        cmj = results['models']['logistic_regression'].get('confusion_matrix')
        if cmj:
            cm = np.array([[cmj.get('tn',0), cmj.get('fp',0)],[cmj.get('fn',0), cmj.get('tp',0)]])
    except Exception:
        cm = None

    if cm is None and CONF_TXT.exists():
        # fallback parse simple text
        try:
            txt = CONF_TXT.read_text()
            # naive parse numbers
            import re
            nums = re.findall(r"TP:\s*(\d+)|TN:\s*(\d+)|FP:\s*(\d+)|FN:\s*(\d+)", txt)
            # flattened parse
            vals = re.findall(r"TP:\s*(\d+)|TN:\s*(\d+)|FP:\s*(\d+)|FN:\s*(\d+)", txt)
        except Exception:
            vals = []

    if cm is not None:
        plt.figure(figsize=(4,3))
        plt.imshow(cm, cmap='Blues')
        plt.title('Confusion Matrix (LR)')
        plt.xlabel('Predicted')
        plt.ylabel('Actual')
        for (i, j), z in np.ndenumerate(cm):
            plt.text(j, i, int(z), ha='center', va='center', color='black')
        cm_img = ASSETS / 'confusion_matrix.png'
        plt.tight_layout()
        plt.savefig(cm_img)
        plt.close()

# --- Build PPTX ---
# --- Build PPTX ---
cover = ASSETS / 'cover.png'
arch_img = ASSETS / 'architecture.png'
dash_img = ASSETS / 'dashboard_screenshot.png'

# generate architecture and dashboard visuals when training results exist
if TRAIN_JSON.exists():
    try:
        create_architecture_image(arch_img)
    except Exception:
        pass
    try:
        create_dashboard_screenshot(dash_img, results)
    except Exception:
        pass

add_title_slide(prs, 'Real-Time Fraud Detection', 'Big Data Implementation with Kafka, Spark, & Hadoop', cover_path=cover)

add_content_slide(prs, '🚨 The Challenge', [
    'Speed: Fraud happens in milliseconds — need near real-time detection',
    'Volume: Hundreds to thousands of transactions per second',
    'Imbalance: Fraud is rare — requires careful evaluation (PR-AUC)',
    'Operational: Low-latency ingestion, processing, and persistent storage'
])

add_content_slide(prs, '✅ The Solution (Pipeline)', [
    'Producers send transaction messages to Apache Kafka topics',
    'Spark Streaming reads from Kafka, performs feature prep & model scoring',
    'Anomaly alerts are written to Kafka and persisted to HDFS for auditing',
    'Dashboard consumes Kafka alerts to visualize real-time metrics'
])

# architecture visual
if arch_img.exists():
    add_image_slide(prs, 'Architecture: Kafka → Spark → HDFS', arch_img)

# dashboard screenshot
if dash_img.exists():
    add_image_slide(prs, 'Dashboard (Live View)', dash_img, left=Inches(0.5), top=Inches(1.2), width=Inches(9))

# Add generated images if exist
if (ASSETS / 'auc_comparison.png').exists():
    add_image_slide(prs, 'Model Comparison (AUC-ROC)', ASSETS / 'auc_comparison.png')

if (ASSETS / 'class_distribution.png').exists():
    add_image_slide(prs, 'Dataset Class Distribution', ASSETS / 'class_distribution.png')

if (ASSETS / 'confusion_matrix.png').exists():
    add_image_slide(prs, 'Confusion Matrix (Logistic Regression)', ASSETS / 'confusion_matrix.png')

# Add short metrics slide from JSON
if TRAIN_JSON.exists():
    m = results.get('best_model', {})
    comp = results.get('comparison', {})
    bullets = [f"Best Model: {m.get('name', 'N/A')} (AUC: {m.get('auc_roc',0):.3f})"]
    bullets.append(f"Dataset: {results.get('dataset',{}).get('total_records',0)} records")
    bullets.append(f"Fraud Count: {results.get('dataset',{}).get('fraud_count',0)}")
    bullets.append(f"Winner by AUC: {comp.get('auc_roc',{}).get('winner','N/A')}")
    add_content_slide(prs, '📊 Training Results Summary', bullets)

# Include example code snippets
try:
    train_py = (HERE.parent / 'processor' / 'train_model.py')
    if train_py.exists():
        code = '\n'.join(train_py.read_text().splitlines()[:240])
        add_code_slide(prs, 'Key Training Code (train_model.py)', code)
except Exception:
    pass

# Add architecture / streaming excerpt
try:
    stream_py = (HERE.parent / 'processor' / 'fraud_detection_stream.py')
    if stream_py.exists():
        code2 = '\n'.join(stream_py.read_text().splitlines()[:240])
        add_code_slide(prs, 'Streaming Pipeline (fraud_detection_stream.py)', code2)
except Exception:
    pass

# Future / Next steps
add_content_slide(prs, '🔮 Future Roadmap', [
    'Schema Registry for type safety',
    'Delta Lake for ACID transactions',
    'Kubernetes for auto-scaling',
    'Better alerting and feedback loop'
])

out_path = HERE / 'Fraud_Detection_Project_Complete_Enhanced.pptx'
prs.save(str(out_path))
print(f"✅ PPTX Generated: {out_path}")
