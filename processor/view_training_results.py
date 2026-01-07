import json
import os

def format_metric(val):
    if isinstance(val, float):
        return f"{val:.4f}"
    return str(val)

def view_results():
    # Detect location relative to this script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    results_path = os.path.join(script_dir, 'training_results.json')
    
    if not os.path.exists(results_path):
        # Fallback for manual host execution if script moved
        results_path = 'processor/training_results.json'
        
    if not os.path.exists(results_path):
        print("❌ Error: training_results.json not found.")
        return

    with open(results_path, 'r') as f:
        data = json.load(f)

    print("\n" + "="*80)
    print("📈 FRAUD DETECTION TRAINING RESULTS SUMMARY")
    print("="*80)
    print(f"Timestamp: {data['timestamp']}")
    print(f"Dataset Size: {data['dataset']['total_records']:,} transactions")
    print(f"Fraud Proportion: {data['dataset']['fraud_percentage']:.4f}%")
    print("-" * 80)

    # Metrics Table
    print(f"{'Metric':<20} | {'Random Forest':<15} | {'Logistic Reg.':<15} | {'Winner':<10}")
    print("-" * 80)
    
    metrics = [
        ('auc_roc', 'AUC-ROC'),
        ('auc_pr', 'AUC-PR'),
        ('f1_score', 'F1-Score'),
        ('precision', 'Precision'),
        ('recall', 'Recall'),
        ('accuracy', 'Accuracy'),
        ('training_time_s', 'Time (s)')
    ]

    for key, label in metrics:
        comp = data['comparison'][key]
        rf = data['models']['random_forest'].get(key if key != 'training_time_s' else 'training_time_seconds', 'N/A')
        lr = data['models']['logistic_regression'].get(key if key != 'training_time_s' else 'training_time_seconds', 'N/A')
        
        print(f"{label:<20} | {format_metric(rf):<15} | {format_metric(lr):<15} | {comp['winner']}")

    print("-" * 80)
    best = data['best_model']
    print(f"🏆 BEST MODEL: {best['name'].upper().replace('_', ' ')}")
    print(f"⭐ AUC-ROC: {best['auc_roc']:.4f}")
    
    # Logistic Regression Details (Confusion Matrix)
    lr_data = data['models']['logistic_regression']
    if 'confusion_matrix' in lr_data:
        cm = lr_data['confusion_matrix']
        print("\n[Confusion Matrix: Logistic Regression]")
        print(f"  True Positives (Fraud Caught):   {cm['tp']}")
        print(f"  False Positives (Bothersome):    {cm['fp']}")
        print(f"  False Negatives (Missed Fraud):  {cm['fn']}")
        print(f"  True Negatives (Normal OK):      {cm['tn']}")

    print("="*80 + "\n")

if __name__ == "__main__":
    view_results()
