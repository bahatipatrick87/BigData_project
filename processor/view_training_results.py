#!/usr/bin/env python3
"""
View Model Training Results
Displays the comparison and metrics from training_results.json
"""

import json
import sys
from pathlib import Path

def print_section(title):
    """Print a formatted section header"""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80)

def print_metric_row(name, value, width=30):
    """Print a metric in formatted way"""
    if isinstance(value, float):
        print(f"  {name:<{width}} {value:.6f}")
    else:
        print(f"  {name:<{width}} {value}")

def main():
    # Try to find the results file
    possible_paths = [
        "/home/jovyan/work/training_results.json",
        "training_results.json",
        "../training_results.json",
        "processor/training_results.json"
    ]
    
    results_file = None
    for path in possible_paths:
        if Path(path).exists():
            results_file = path
            break
    
    if not results_file:
        print("❌ Error: training_results.json not found!")
        print("   Please run the training script first.")
        sys.exit(1)
    
    # Load results
    with open(results_file, 'r') as f:
        results = json.load(f)
    
    # Display header
    print("\n" + "╔" + "="*78 + "╗")
    print("║" + " "*20 + "FRAUD DETECTION MODEL TRAINING RESULTS" + " "*20 + "║")
    print("╚" + "="*78 + "╝")
    
    # Timestamp
    print(f"\n📅 Training Date: {results['timestamp']}")
    
    # Dataset Info
    print_section("📊 DATASET INFORMATION")
    dataset = results['dataset']
    print_metric_row("Total Transactions:", f"{dataset['total_records']:,}")
    print_metric_row("Fraud Cases:", f"{dataset['fraud_count']:,} ({dataset['fraud_percentage']:.2f}%)")
    print_metric_row("Normal Cases:", f"{dataset['normal_count']:,}")
    
    # Data Split
    split = results['data_split']
    print(f"\n  Training Set: {split['train_count']:,} records")
    print(f"  Test Set:     {split['test_count']:,} records")
    
    # Model Performance
    print_section("🤖 MODEL PERFORMANCE")
    
    # Random Forest
    rf = results['models']['random_forest']
    print("\n  🌲 Random Forest Classifier:")
    print_metric_row("    AUC-ROC:", rf['auc_roc'])
    print_metric_row("    AUC-PR:", rf['auc_pr'])
    print_metric_row("    Accuracy:", rf['accuracy'])
    print_metric_row("    Precision:", rf['precision'])
    print_metric_row("    Recall:", rf['recall'])
    print_metric_row("    F1-Score:", rf['f1_score'])
    print_metric_row("    Training Time:", f"{rf['training_time_seconds']} seconds")
    
    # Logistic Regression
    lr = results['models']['logistic_regression']
    print("\n  📈 Logistic Regression:")
    print_metric_row("    AUC-ROC:", lr['auc_roc'])
    print_metric_row("    AUC-PR:", lr['auc_pr'])
    print_metric_row("    Accuracy:", lr['accuracy'])
    print_metric_row("    Precision:", lr['precision'])
    print_metric_row("    Recall:", lr['recall'])
    print_metric_row("    F1-Score:", lr['f1_score'])
    print_metric_row("    Training Time:", f"{lr['training_time_seconds']} seconds")
    
    # Comparison Table
    print_section("⚖️  MODEL COMPARISON")
    print("\n  " + "-"*76)
    print(f"  {'Metric':<25} {'Random Forest':<18} {'Log. Regression':<18} {'Winner':<13}")
    print("  " + "-"*76)
    
    comp = results['comparison']
    metrics_display = [
        ("AUC-ROC", "auc_roc"),
        ("AUC-PR", "auc_pr"),
        ("Accuracy", "accuracy"),
        ("Precision", "precision"),
        ("Recall", "recall"),
        ("F1-Score", "f1_score"),
        ("Training Time", "training_time_s")
    ]
    
    for display_name, key in metrics_display:
        if key in comp:
            metric = comp[key]
            rf_val = metric['random_forest']
            lr_val = metric['logistic_regression']
            winner = "🏆 RF" if metric['winner'] == "Random Forest" else "🏆 LR"
            
            if key == "training_time_s":
                print(f"  {display_name:<25} {rf_val:<18.2f} {lr_val:<18.2f} {winner:<13}")
            else:
                print(f"  {display_name:<25} {rf_val:<18.6f} {lr_val:<18.6f} {winner:<13}")
    
    print("  " + "-"*76)
    
    # Best Model
    print_section("🏆 BEST MODEL")
    best = results['best_model']
    print(f"\n  Model: {best['name'].upper()}")
    print(f"  AUC-ROC: {best['auc_roc']:.6f}")
    print(f"  Improvement: {best['improvement_over_other']:.6f} over the other model")
    
    # Footer
    print("\n" + "="*80)
    print(f"  ✅ Results loaded from: {results_file}")
    print("="*80 + "\n")

if __name__ == "__main__":
    main()
