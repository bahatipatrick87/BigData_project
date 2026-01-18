from PIL import Image, ImageDraw, ImageFont
import os

def create_alert_image():
    # Configuration
    WIDTH = 1000  # Wider to prevent overlap
    HEIGHT = 450
    BG_COLOR = (14, 17, 23)
    HEADER_BG = (26, 28, 36)
    TEXT_WHITE = (250, 250, 250)
    TEXT_GREY = (160, 160, 160)
    
    # Gradient/Highlight Colors
    RED_ACCENT = (255, 75, 75)
    GREEN_ACCENT = (0, 200, 83)
    RED_BG_FADE = (60, 20, 20)
    
    img = Image.new('RGB', (WIDTH, HEIGHT), color=BG_COLOR)
    draw = ImageDraw.Draw(img)
    
    try:
        # Use cleaner fonts if available
        title_font = ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", 40)
        header_font = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 16)
        cell_font = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 18)
    except:
        title_font = ImageFont.load_default()
        header_font = ImageFont.load_default()
        cell_font = ImageFont.load_default()

    # Main Title
    draw.text((30, 30), "Live Fraud Alerts Feed", font=title_font, fill=TEXT_WHITE)
    
    # Define Columns with specific order from user
    # Headers
    headers = ["TRANSACTION ID", "AMOUNT", "PROBABILITY", "TIMESTAMP"]
    # Coords: ID=30, Amt=250, Prob=400, Time=600
    cols_x = [30, 250, 400, 600]
    
    # Draw Header Background Strip
    draw.rectangle([(20, 90), (WIDTH-20, 125)], fill=HEADER_BG)
    
    for i, h in enumerate(headers):
        draw.text((cols_x[i], 100), h, font=header_font, fill=TEXT_GREY)
        
    # User Provided Data
    data = [
        ["TXN00125342", "$106.90", "98.92%", "2026-01-10 00:42:12"],
        ["TXN00124115", "$1.00",   "52.56%", "2026-01-10 00:42:01"],
        ["TXN00123141", "$254.76", "99.58%", "2026-01-10 00:41:52"],
        ["TXN00122479", "$219.80", "99.12%", "2026-01-10 00:41:47"],
        ["TXN00120837", "$99.90",  "99.02%", "2026-01-10 00:41:32"],
        ["TXN00120505", "$99.85",  "99.28%", "2026-01-10 00:41:30"],
        ["TXN00120085", "$109.90", "95.81%", "2026-01-10 00:41:26"],
        ["TXN00119781", "$124.53", "98.39%", "2026-01-10 00:41:23"]
    ]
    
    y = 150
    for row in data:
        # Determine color based on probability
        prob_val = float(row[2].replace('%',''))
        is_high_risk = prob_val > 90
        
        if is_high_risk:
            # Highlight high risk
            draw.rectangle([(20, y-5), (WIDTH-20, y+35)], fill=RED_BG_FADE, outline=None)
            text_color = RED_ACCENT
        else:
            text_color = TEXT_WHITE
            # Divider
            draw.line([(20, y+35), (WIDTH-20, y+35)], fill=(50,50,50), width=1)

        for i, val in enumerate(row):
            draw.text((cols_x[i], y), val, font=cell_font, fill=text_color)
        
        y += 50

    output_path = '/Users/bahatipatrick/big_data/docs/dashboard_results.png'
    img.save(output_path)
    print(f"Image saved to {output_path}")

if __name__ == "__main__":
    create_alert_image()
