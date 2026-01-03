import json
import matplotlib.pyplot as plt
import numpy as np
import os

def generate_premium_confusion_matrix():
    # Paths
    results_path = "/home/jovyan/work/training_results.json"
    output_path = "/home/jovyan/work/confusion_matrix_viz.png"
    
    if not os.path.exists(results_path):
        # Local fallback for testing
        results_path = "processor/training_results.json"
        output_path = "docs/confusion_matrix_viz.png"

    try:
        with open(results_path, 'r') as f:
            data = json.load(f)
        cm = data['models']['logistic_regression']['confusion_matrix']
    except Exception as e:
        print(f"Error loading results: {e}")
        # Default values if file missing
        cm = {"tn": 56535, "fp": 8, "fn": 40, "tp": 67}

    # Data Setup
    tn, fp, fn, tp = cm['tn'], cm['fp'], cm['fn'], cm['tp']
    
    # Define Professional Color Palette
    # TN: Calm Teal, FP: Warning Orange, FN: Error Red, TP: Success Green
    colors = [
        ['#d1f2eb', '#fdebd0'], # Row 0: TN (Teal), FP (Light Orange)
        ['#fadbd8', '#d4efdf']  # Row 1: FN (Light Red), TP (Light Green)
    ]
    border_colors = [
        ['#1abc9c', '#e67e22'], # TN, FP
        ['#e74c3c', '#2ecc71']  # FN, TP
    ]
    
    fig, ax = plt.subplots(figsize=(12, 10))
    ax.set_xlim(0, 2)
    ax.set_ylim(0, 2)
    
    # Draw Quadrants
    quadrants = [
        (0, 1, 'tn', tn, "TRUE NEGATIVE\n(Correctly identified Normal)"),
        (1, 1, 'fp', fp, "FALSE POSITIVE\n(False Alarm)"),
        (0, 0, 'fn', fn, "FALSE NEGATIVE\n(Missed Fraud!)"),
        (1, 0, 'tp', tp, "TRUE POSITIVE\n(Correctly identified Fraud)")
    ]
    
    for x, y, key, val, desc in quadrants:
        row = 0 if y == 1 else 1
        col = 0 if x == 0 else 1
        
        # Draw Background
        rect = plt.Rectangle((x, y), 1, 1, facecolor=colors[row][col], edgecolor='white', linewidth=2)
        ax.add_patch(rect)
        
        # Add Value (Bold & Large)
        ax.text(x + 0.5, y + 0.6, f"{val:,}", ha='center', va='center', 
                fontsize=40, weight='bold', color='#2c3e50')
        
        # Add Label
        ax.text(x + 0.5, y + 0.35, desc.split('\n')[0], ha='center', va='center', 
                fontsize=14, weight='bold', color=border_colors[row][col])
        
        # Add Description
        ax.text(x + 0.5, y + 0.2, desc.split('\n')[1], ha='center', va='center', 
                fontsize=11, style='italic', color='#7f8c8d')

    # Styling
    ax.set_xticks([0.5, 1.5])
    ax.set_xticklabels(['PREDICTED: NORMAL', 'PREDICTED: FRAUD'], fontsize=14, weight='bold', color='#34495e')
    ax.set_yticks([0.5, 1.5])
    ax.set_yticklabels(['ACTUAL: FRAUD', 'ACTUAL: NORMAL'], fontsize=14, weight='bold', color='#34495e', rotation=90, va='center')
    
    # Remove Spines
    for spine in ax.spines.values():
        spine.set_visible(False)
    
    # Hide Ticks
    ax.tick_params(axis='both', which='both', length=0)
    
    plt.title('Fraud Detection Performance: Confusion Matrix', size=24, pad=40, weight='bold', color='#2c3e50')
    
    # Add a subtile with metrics
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
    
    plt.figtext(0.5, 0.05, f"Precision: {precision:.4f}  |  Recall: {recall:.4f}  |  F1-Score: {f1:.4f}", 
                ha="center", fontsize=15, bbox={"facecolor":"#f8f9f9", "alpha":0.5, "pad":10}, weight='bold', color='#2c3e50')

    plt.tight_layout(rect=[0, 0.08, 1, 0.95])
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"✓ Premium confusion matrix saved to {output_path}")

if __name__ == "__main__":
    generate_premium_confusion_matrix()
