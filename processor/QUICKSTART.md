# Quick Start Guide - Model Training

## Files Created

✅ **processor/train_model_enhanced.py** - Enhanced training script with detailed output  
✅ **processor/view_training_results.py** - Results viewer utility  
✅ **processor/training_results.json** - Complete training results (JSON)  
✅ **processor/TRAINING_REPORT.md** - Comprehensive analysis report  
✅ **processor/README_TRAINING.md** - Detailed training documentation  

## Quick Commands

### 1. Train Models (Enhanced Version)
```bash
docker exec -it jupyter-spark spark-submit work/train_model_enhanced.py
```

### 2. Copy Results to Local
```bash
docker cp jupyter-spark:/home/jovyan/work/training_results.json ./processor/
```

### 3. View Results (Pretty Format)
```bash
python processor/view_training_results.py
```

## What Each Script Does

### train_model_enhanced.py
- Loads creditcard.csv dataset (284,807 transactions)
- Trains Random Forest Classifier (50 trees)
- Trains Logistic Regression (20 iterations)
- Evaluates both models on 7 metrics:
  - AUC-ROC
  - AUC-PR
  - Accuracy
  - Precision
  - Recall
  - F1-Score
  - Training Time
- Saves best model to HDFS
- Exports results to training_results.json

### view_training_results.py
- Reads training_results.json
- Displays formatted comparison table
- Shows winner for each metric
- Presents best model selection

## Training Results Summary

### 🏆 Winner: Logistic Regression

**Logistic Regression Metrics:**
- AUC-ROC: **0.9695** (Best for fraud detection)
- Training Time: **2.60s** (50% faster)
- Accuracy: 99.92%

**Random Forest Metrics:**
- AUC-ROC: 0.9561
- AUC-PR: **0.7898** (Better for imbalanced data)
- Training Time: 5.26s
- Accuracy: 99.93%

### Key Insights

1. **Both models are excellent** (>99.9% accuracy)
2. **Logistic Regression wins on AUC-ROC** (primary metric)
3. **Random Forest wins on AUC-PR** (better for rare fraud cases)
4. **Logistic Regression trains 2x faster**
5. **Model saved to HDFS**: `/fraud/models/logistic_regression_model`

## Next Steps

### Option 1: Use in Production
The trained model is ready at:
```
hdfs://namenode:9000/fraud/models/logistic_regression_model
```

### Option 2: Retrain with Different Parameters
Edit `train_model_enhanced.py`:
```python
# Line 38-39: Adjust model parameters
rf = RandomForestClassifier(numTrees=100)  # More trees
lr = LogisticRegression(maxIter=50)  # More iterations
```

### Option 3: View Detailed Analysis
```bash
cat processor/TRAINING_REPORT.md
```

## Files to Share/Review

📄 **training_results.json** - Raw data for further analysis  
📊 **TRAINING_REPORT.md** - Executive summary and recommendations  
📖 **README_TRAINING.md** - Full documentation  

## Troubleshooting

**Error: File not found**
```bash
# Make sure Docker container is running
docker ps | grep jupyter-spark
```

**Error: Can't find training_results.json**
```bash
# Copy from container first
docker cp jupyter-spark:/home/jovyan/work/training_results.json ./processor/
```

**Want to see raw output?**
```bash
docker exec -it jupyter-spark cat /home/jovyan/work/training_results.json | python -m json.tool
```

---

**Last Updated:** 2025-12-20  
**Model Version:** v1.0  
**Best Model:** Logistic Regression (AUC-ROC: 0.9695)
