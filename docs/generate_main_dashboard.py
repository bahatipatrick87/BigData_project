from PIL import Image, ImageDraw, ImageFont
import os

def create_main_dashboard():
    # Configuration
    WIDTH = 1200
    HEIGHT = 800
    BG_COLOR = (14, 17, 23) # Streamlit Dark
    SIDEBAR_BG = (38, 39, 48)
    TEXT_WHITE = (250, 250, 250)
    TEXT_GREY = (180, 180, 180)
    GREEN = (0, 200, 83)
    RED = (255, 75, 75)
    RED_BG = (60, 20, 20)
    BLUE = (0, 120, 215)
    
    img = Image.new('RGB', (WIDTH, HEIGHT), color=BG_COLOR)
    draw = ImageDraw.Draw(img)
    
    # Fonts
    try:
        title_font = ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", 40)
        h2_font = ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", 30)
        h3_font = ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", 22)
        body_font = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 16)
        metric_val_font = ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", 36)
        metric_lbl_font = ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", 16)
    except:
        title_font = ImageFont.load_default()
        h2_font = ImageFont.load_default()
        h3_font = ImageFont.load_default()
        body_font = ImageFont.load_default()
        metric_val_font = ImageFont.load_default()
        metric_lbl_font = ImageFont.load_default()

    # --- SIDEBAR (Left) ---
    sidebar_width = 320
    draw.rectangle([(0, 0), (sidebar_width, HEIGHT)], fill=SIDEBAR_BG)
    
    # System Monitor
    y = 30
    draw.text((20, y), "System Monitor", font=h3_font, fill=TEXT_WHITE)
    y += 40
    services = ["Kafka: Active", "Hadoop NameNode", "Spark Master", "HDFS UI"]
    for svc in services:
        draw.ellipse([(20, y+5), (30, y+15)], fill=GREEN)
        draw.text((40, y), svc, font=body_font, fill=TEXT_WHITE)
        y += 30
        
    y += 20
    # Active Model
    draw.text((20, y), "Active Model", font=h3_font, fill=TEXT_WHITE)
    y += 40
    draw.text((20, y), "Model: Logistic Regression", font=body_font, fill=TEXT_WHITE)
    y += 25
    draw.text((20, y), "Accuracy: 99.9153%", font=body_font, fill=GREEN)
    y += 25
    draw.text((20, y), "AUC-ROC: 0.9695", font=body_font, fill=GREEN)
    y += 25
    draw.text((20, y), "Trained: 2026-01-09 23:13:11", font=body_font, fill=TEXT_GREY)
    
    y += 50
    # Alert Control Center
    draw.text((20, y), "Alert Control Center", font=h3_font, fill=TEXT_WHITE)
    y += 40
    draw.text((20, y), "Sound: MUTED 🔇", font=body_font, fill=RED)

    # --- MAIN CONTENT (Right) ---
    main_x = sidebar_width + 40
    y = 30
    
    # Title
    draw.text((main_x, y), "Real-Time Fraud Detection Dashboard", font=title_font, fill=TEXT_WHITE)
    y += 70
    
    # Critical Alert Banner
    draw.rectangle([(main_x, y), (WIDTH-40, y+100)], fill=RED_BG, outline=RED, width=2)
    draw.text((main_x + 20, y+15), "🚨 CRITICAL FRAUD DETECTED 🚨", font=h2_font, fill=RED)
    draw.text((main_x + 20, y+60), "Amount: $1,354.25   |   Transaction ID: TXN00095597", font=h3_font, fill=TEXT_WHITE)
    
    y += 140
    
    # Metrics Grid (4 items)
    metrics = [
        ("Total Frauds", "2,244", RED),
        ("Fraud Amount", "$343,019.67", RED),
        ("Live Avg Amount", "$152.86", TEXT_WHITE),
        ("Processed", "2,244", GREEN)
    ]
    
    grid_start_y = y
    col_width = (WIDTH - main_x - 60) // 4
    
    for i, (lbl, val, color) in enumerate(metrics):
        x = main_x + (i * col_width)
        # Card BG
        draw.rectangle([(x, y), (x+col_width-20, y+100)], fill=(26, 28, 36))
        # Label
        draw.text((x+10, y+10), lbl, font=metric_lbl_font, fill=TEXT_GREY)
        # Value
        draw.text((x+10, y+50), val, font=metric_val_font, fill=color)

    y += 140
    
    # Comparison Section
    x = main_x
    # Speed Layer Card
    draw.rectangle([(x, y), (x+col_width*2-20, y+100)], fill=(26, 28, 36))
    draw.text((x+10, y+10), "Speed Layer (Live)", font=metric_lbl_font, fill=TEXT_GREY)
    draw.text((x+10, y+50), "$154.09", font=metric_val_font, fill=BLUE)
    
    # Batch Layer Card
    x = main_x + col_width*2
    draw.rectangle([(x, y), (x+col_width*2-20, y+100)], fill=(26, 28, 36))
    draw.text((x+10, y+10), "Batch Layer (Historical)", font=metric_lbl_font, fill=TEXT_GREY)
    draw.text((x+10, y+50), "$122.21", font=metric_val_font, fill=TEXT_WHITE)
    draw.text((x+200, y+60), "+$31.88", font=h3_font, fill=GREEN) # Diff

    output_path = '/Users/bahatipatrick/big_data/docs/main_dashboard_view.png'
    img.save(output_path)
    print(f"Main dashboard saved to {output_path}")

if __name__ == "__main__":
    create_main_dashboard()
