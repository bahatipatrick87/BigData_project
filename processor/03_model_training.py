from pyspark.sql import SparkSession
from pyspark.ml.feature import VectorAssembler, StandardScaler
from pyspark.ml.classification import RandomForestClassifier, LogisticRegression
from pyspark.ml.evaluation import BinaryClassificationEvaluator, MulticlassClassificationEvaluator
from pyspark.ml import Pipeline
from datetime import datetime
import json

# Initialize Spark Session
spark = SparkSession.builder \
    .appName("FraudDetection-Training-Enhanced") \
    .config("spark.hadoop.fs.defaultFS", "hdfs://namenode:9000") \
    .getOrCreate()

spark.sparkContext.setLogLevel("WARN")

# Initialize results dictionary
results = {
    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "models": {},
    "comparison": {},
    "best_model": {}
}

print("="*80)
print("FRAUD DETECTION MODEL TRAINING - ENHANCED VERSION")
print("="*80)

# 1. Load Data
print("\n[1/6] Loading data...")
csv_path = "file:///home/jovyan/data/creditcard.csv"
import os
if not os.path.exists("/home/jovyan/data/creditcard.csv"):
    csv_path = "../data/creditcard.csv"

df = spark.read.csv(csv_path, header=True, inferSchema=True)
total_records = df.count()
fraud_count = df.filter(df.Class == 1).count()
normal_count = df.filter(df.Class == 0).count()

print(f"   ✓ Total records: {total_records:,}")
print(f"   ✓ Fraud transactions: {fraud_count:,} ({fraud_count/total_records*100:.2f}%)")
print(f"   ✓ Normal transactions: {normal_count:,} ({normal_count/total_records*100:.2f}%)")

results["dataset"] = {
    "total_records": total_records,
    "fraud_count": fraud_count,
    "normal_count": normal_count,
    "fraud_percentage": round(fraud_count/total_records*100, 4)
}

# 2. Preprocessing
print("\n[2/6] Preprocessing data...")
feature_cols = [c for c in df.columns if c != 'Class']
assembler = VectorAssembler(inputCols=feature_cols, outputCol="features_raw")
scaler = StandardScaler(inputCol="features_raw", outputCol="features")
print(f"   ✓ Feature columns: {len(feature_cols)}")

# --- ENHANCEMENT: Feature Selection (SKIPPED) ---
# ChiSqSelector requires categorical data or discretized continuous data.
# Since V1-V28 are continuous, this causes OOM and "too many distinct values" errors.
# We skip it to ensure stability.
print("\n   [Feature Selection] Skipped (inappropriate for continuous PCA features without binning).")
results["feature_selection"] = "Skipped"

# --- ENHANCEMENT: Explicit Analysis (Filter/GroupBy) ---
print("\n   [Data Analysis] Performing explicit Filter/GroupBy analysis...")
# 1. Filter: Fraud only
# 2. GroupBy: None (Global Aggregation) - actually let's group by nothing or create a dummy
# Better: GroupBy Class and calculate avg Amount
print("   > Calculating average transaction amount by Class...")
avg_amounts = df.groupBy("Class").avg("Amount").collect()
analysis_res = {}
for row in avg_amounts:
    cls = "Fraud" if row['Class'] == 1 else "Normal"
    amt = row['avg(Amount)']
    print(f"     - {cls}: ${amt:.2f}")
    analysis_res[cls] = amt

results["analysis"] = {
    "avg_amount_by_class": analysis_res
}


# 3. Split Data
print("\n[3/6] Splitting data (80% train, 20% test)...")
train, test = df.randomSplit([0.8, 0.2], seed=42)
train_count = train.count()
test_count = test.count()
print(f"   ✓ Training set: {train_count:,} records")
print(f"   ✓ Test set: {test_count:,} records")

results["data_split"] = {
    "train_count": train_count,
    "test_count": test_count
}

# 4. Define Models
print("\n[4/6] Training models...")

# Evaluators
auc_evaluator = BinaryClassificationEvaluator(labelCol="Class", metricName="areaUnderROC")
pr_evaluator = BinaryClassificationEvaluator(labelCol="Class", metricName="areaUnderPR")
accuracy_evaluator = MulticlassClassificationEvaluator(labelCol="Class", predictionCol="prediction", metricName="accuracy")
precision_evaluator = MulticlassClassificationEvaluator(labelCol="Class", predictionCol="prediction", metricName="weightedPrecision")
recall_evaluator = MulticlassClassificationEvaluator(labelCol="Class", predictionCol="prediction", metricName="weightedRecall")
f1_evaluator = MulticlassClassificationEvaluator(labelCol="Class", predictionCol="prediction", metricName="f1")

# Random Forest
print("\n   [Model 1] Random Forest Classifier...")
rf = RandomForestClassifier(labelCol="Class", featuresCol="features", numTrees=50, seed=42)
pipeline_rf = Pipeline(stages=[assembler, scaler, rf])

start_time = datetime.now()
model_rf = pipeline_rf.fit(train)
rf_train_time = (datetime.now() - start_time).total_seconds()

pred_rf = model_rf.transform(test)
auc_rf = auc_evaluator.evaluate(pred_rf)
pr_rf = pr_evaluator.evaluate(pred_rf)
accuracy_rf = accuracy_evaluator.evaluate(pred_rf)
precision_rf = precision_evaluator.evaluate(pred_rf)
recall_rf = recall_evaluator.evaluate(pred_rf)
f1_rf = f1_evaluator.evaluate(pred_rf)

print(f"      ✓ Training time: {rf_train_time:.2f} seconds")
print(f"      ✓ AUC-ROC: {auc_rf:.6f}")
print(f"      ✓ AUC-PR: {pr_rf:.6f}")
print(f"      ✓ Accuracy: {accuracy_rf:.6f}")
print(f"      ✓ Precision: {precision_rf:.6f}")
print(f"      ✓ Recall: {recall_rf:.6f}")
print(f"      ✓ F1-Score: {f1_rf:.6f}")

results["models"]["random_forest"] = {
    "training_time_seconds": round(rf_train_time, 2),
    "auc_roc": round(auc_rf, 6),
    "auc_pr": round(pr_rf, 6),
    "accuracy": round(accuracy_rf, 6),
    "precision": round(precision_rf, 6),
    "recall": round(recall_rf, 6),
    "f1_score": round(f1_rf, 6),
    "num_trees": 50
}

# Logistic Regression
print("\n   [Model 2] Logistic Regression...")
lr = LogisticRegression(labelCol="Class", featuresCol="features", maxIter=20)
pipeline_lr = Pipeline(stages=[assembler, scaler, lr])

start_time = datetime.now()
model_lr = pipeline_lr.fit(train)
lr_train_time = (datetime.now() - start_time).total_seconds()

pred_lr = model_lr.transform(test)
auc_lr = auc_evaluator.evaluate(pred_lr)
pr_lr = pr_evaluator.evaluate(pred_lr)
accuracy_lr = accuracy_evaluator.evaluate(pred_lr)
precision_lr = precision_evaluator.evaluate(pred_lr)
recall_lr = recall_evaluator.evaluate(pred_lr)
f1_lr = f1_evaluator.evaluate(pred_lr)

print(f"      ✓ Training time: {lr_train_time:.2f} seconds")
print(f"      ✓ AUC-ROC: {auc_lr:.6f}")
print(f"      ✓ AUC-PR: {pr_lr:.6f}")
print(f"      ✓ Accuracy: {accuracy_lr:.6f}")
print(f"      ✓ Precision: {precision_lr:.6f}")
print(f"      ✓ Recall: {recall_lr:.6f}")
print(f"      ✓ F1-Score: {f1_lr:.6f}")

results["models"]["logistic_regression"] = {
    "training_time_seconds": round(lr_train_time, 2),
    "auc_roc": round(auc_lr, 6),
    "auc_pr": round(pr_lr, 6),
    "accuracy": round(accuracy_lr, 6),
    "precision": round(precision_lr, 6),
    "recall": round(recall_lr, 6),
    "f1_score": round(f1_lr, 6),
    "max_iterations": 20
}

# Confusion Matrix for Logistic Regression
print("\n   [Confusion Matrix] Calculating for Logistic Regression...")
cm_df = pred_lr.select("Class", "prediction")
tp = cm_df.filter((cm_df.Class == 1) & (cm_df.prediction == 1.0)).count()
tn = cm_df.filter((cm_df.Class == 0) & (cm_df.prediction == 0.0)).count()
fp = cm_df.filter((cm_df.Class == 0) & (cm_df.prediction == 1.0)).count()
fn = cm_df.filter((cm_df.Class == 1) & (cm_df.prediction == 0.0)).count()

print(f"      ✓ TP: {tp}, TN: {tn}, FP: {fp}, FN: {fn}")

results["models"]["logistic_regression"]["confusion_matrix"] = {
    "tp": tp,
    "tn": tn,
    "fp": fp,
    "fn": fn
}

# Generate Text Report for Confusion Matrix
cm_report = f"""
CONFUSION MATRIX - LOGISTIC REGRESSION
======================================
Timestamp: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
Model: Logistic Regression

                 Predicted: NO (0)   | Predicted: YES (1)
               -----------------------------------------
Actual: NO (0) | TN: {tn:<15} | FP: {fp:<15}
               -----------------------------------------
Actual: YES (1)| FN: {fn:<15} | TP: {tp:<15}
               -----------------------------------------

Metrics:
- Precision: {tp / (tp + fp) if (tp + fp) > 0 else 0:.4f}
- Recall:    {tp / (tp + fn) if (tp + fn) > 0 else 0:.4f}
======================================
"""

# Save report
try:
    with open("/home/jovyan/work/confusion_matrix.txt", "w") as f:
        f.write(cm_report)
    print("      ✓ Confusion matrix saved to /home/jovyan/work/confusion_matrix.txt")
except Exception as e:
    print(f"      ✗ Failed to save confusion matrix report: {e}")

# 5. Model Comparison
print("\n[5/6] Model Comparison:")
print("\n" + "="*80)
print(f"{'Metric':<25} {'Random Forest':<20} {'Logistic Regression':<20} {'Winner'}")
print("="*80)

metrics = [
    ("AUC-ROC", auc_rf, auc_lr),
    ("AUC-PR", pr_rf, pr_lr),
    ("Accuracy", accuracy_rf, accuracy_lr),
    ("Precision", precision_rf, precision_lr),
    ("Recall", recall_rf, recall_lr),
    ("F1-Score", f1_rf, f1_lr),
    ("Training Time (s)", rf_train_time, lr_train_time)
]

comparison_results = {}
for metric_name, rf_val, lr_val in metrics:
    if metric_name == "Training Time (s)":
        winner = "RF" if rf_val < lr_val else "LR"  # Lower is better for time
        comparison_results[metric_name.lower().replace(" ", "_").replace("(", "").replace(")", "")] = {
            "random_forest": round(rf_val, 4),
            "logistic_regression": round(lr_val, 4),
            "winner": "Random Forest" if winner == "RF" else "Logistic Regression",
            "difference": round(abs(rf_val - lr_val), 4)
        }
    else:
        winner = "RF" if rf_val > lr_val else "LR"  # Higher is better for performance metrics
        comparison_results[metric_name.lower().replace("-", "_")] = {
            "random_forest": round(rf_val, 6),
            "logistic_regression": round(lr_val, 6),
            "winner": "Random Forest" if winner == "RF" else "Logistic Regression",
            "difference": round(abs(rf_val - lr_val), 6)
        }
    print(f"{metric_name:<25} {rf_val:<20.6f} {lr_val:<20.6f} {winner}")

print("="*80)

results["comparison"] = comparison_results

# 6. Save Best Model
best_model = model_rf if auc_rf > auc_lr else model_lr
best_name = "random_forest" if auc_rf > auc_lr else "logistic_regression"
best_auc = auc_rf if auc_rf > auc_lr else auc_lr

print(f"\n[6/6] Saving best model...")
print(f"   ✓ Best model: {best_name.upper()} (AUC-ROC: {best_auc:.6f})")

results["best_model"] = {
    "name": best_name,
    "auc_roc": round(best_auc, 6),
    "improvement_over_other": round(abs(auc_rf - auc_lr), 6)
}

# Save model to HDFS with retry logic for safe mode
model_path = f"hdfs://namenode:9000/fraud/models/{best_name}_model"
max_retries = 5
retry_delay = 5

for attempt in range(max_retries):
    try:
        best_model.write().overwrite().save(model_path)
        print(f"   ✓ Model saved to: {model_path}")
        break
    except Exception as e:
        error_msg = str(e)
        if "SafeModeException" in error_msg or "safe mode" in error_msg.lower():
            if attempt < max_retries - 1:
                print(f"   ⚠ HDFS in safe mode, waiting {retry_delay} seconds (attempt {attempt + 1}/{max_retries})...")
                import time
                time.sleep(retry_delay)
                continue
            else:
                print(f"   ✗ Failed to save model after {max_retries} attempts due to HDFS safe mode")
                print(f"   💡 Please wait for HDFS safe mode to exit, then run:")
                print(f"      docker exec namenode hdfs dfsadmin -safemode leave")
                raise
        else:
            # Other errors - re-raise immediately
            raise

# Save results to JSON file
output_file = "/home/jovyan/work/training_results.json"
try:
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=4)
    print(f"\n   ✓ Results saved to: {output_file}")
except Exception as e:
    print(f"\n   ✗ Could not save results file: {e}")
    # Try alternative path
    try:
        output_file = "training_results.json"
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=4)
        print(f"   ✓ Results saved to: {output_file}")
    except Exception as e2:
        print(f"   ✗ Could not save results: {e2}")

# Generate detailed report
print("\n" + "="*80)
print("TRAINING SUMMARY")
print("="*80)
print(f"\n✓ Training completed successfully at {results['timestamp']}")
print(f"✓ Dataset: {total_records:,} transactions ({fraud_count:,} fraud cases)")
print(f"✓ Models trained: Random Forest & Logistic Regression")
print(f"✓ Best model: {best_name.upper()}")
print(f"✓ Best AUC-ROC: {best_auc:.6f}")
print(f"\n✓ All results saved to: {output_file}")
print("="*80 + "\n")

spark.stop()
