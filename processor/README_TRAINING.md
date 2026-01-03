# Model Training Scripts

This directory contains scripts for training and comparing fraud detection models.

## Files

- **train_model.py** - Original simple training script
- **train_model_enhanced.py** - Enhanced training script with detailed metrics and comparison
- **view_training_results.py** - Utility to display training results in a formatted way
- **fraud_detection_stream.py** - Real-time fraud detection streaming script

## Usage

### 1. Train Models (Enhanced Version)

Run the enhanced training script that compares Random Forest and Logistic Regression:

```bash
docker exec -it jupyter-spark spark-submit work/train_model_enhanced.py
```

This will:
- Load the creditcard dataset
- Train both Random Forest and Logistic Regression models
- Compare their performance across multiple metrics:
  - AUC-ROC (Area Under ROC Curve)
  - AUC-PR (Area Under Precision-Recall Curve)
  - Accuracy
  - Precision
  - Recall
  - F1-Score
  - Training Time
- Save the best model to HDFS
- Generate a detailed JSON report: `training_results.json`

### 2. View Training Results

After training, view the formatted results:

```bash
docker exec -it jupyter-spark python work/view_training_results.py
```

Or from your local machine (if you copied the results file):

```bash
python processor/view_training_results.py
```

### 3. Copy Results to Local Machine

To copy the training results JSON from the container to your local machine:

```bash
docker cp jupyter-spark:/home/jovyan/work/training_results.json ./processor/
```

## Output Files

### training_results.json

Contains comprehensive training information:

```json
{
    "timestamp": "2025-12-20 00:10:00",
    "dataset": {
        "total_records": 284807,
        "fraud_count": 492,
        "normal_count": 284315,
        "fraud_percentage": 0.1727
    },
    "models": {
        "random_forest": {
            "auc_roc": 0.9648,
            "accuracy": 0.9995,
            ...
        },
        "logistic_regression": {
            "auc_roc": 0.9695,
            "accuracy": 0.9991,
            ...
        }
    },
    "comparison": { ... },
    "best_model": {
        "name": "logistic_regression",
        "auc_roc": 0.9695
    }
}
```

## Model Comparison Metrics

### AUC-ROC (Area Under ROC Curve)
- Measures the model's ability to distinguish between fraud and normal transactions
- Range: 0 to 1 (higher is better)
- > 0.9 is considered excellent

### AUC-PR (Area Under Precision-Recall)
- Important for imbalanced datasets (like fraud detection)
- Focuses on the positive class (fraud)
- Higher values indicate better fraud detection

### Accuracy
- Overall correctness of predictions
- Can be misleading with imbalanced data

### Precision
- Of all predicted frauds, how many were actually fraud
- High precision = fewer false alarms

### Recall
- Of all actual frauds, how many were detected
- High recall = fewer missed frauds

### F1-Score
- Harmonic mean of precision and recall
- Balanced metric for overall performance

## Example Output

```
================================================================================
  MODEL COMPARISON
================================================================================

  Metric                    Random Forest      Log. Regression    Winner       
  ----------------------------------------------------------------------------
  AUC-ROC                   0.964797           0.969499           🏆 LR        
  AUC-PR                    0.812345           0.825678           🏆 LR        
  Accuracy                  0.999456           0.999123           🏆 RF        
  Precision                 0.987654           0.991234           🏆 LR        
  Recall                    0.876543           0.891234           🏆 LR        
  F1-Score                  0.928765           0.938234           🏆 LR        
  Training Time             12.45              8.32               🏆 LR        
  ----------------------------------------------------------------------------

🏆 BEST MODEL: LOGISTIC REGRESSION (AUC-ROC: 0.9695)
```

## Notes

- The best model is automatically saved to HDFS at `/fraud/models/{model_name}/`
- Training typically takes 10-30 seconds depending on your system
- Results may vary slightly between runs due to random initialization
- For production use, consider cross-validation and hyperparameter tuning
