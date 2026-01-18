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
rf = RandomForestClassifier(labelCol="Class", featuresCol="features", numTrees=10, seed=42)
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
    "num_trees": 10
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

# --- ENHANCEMENT: Confusion Matrix ---
print("\n   [Evaluation] Calculating Confusion Matrices...")
def get_confusion_matrix(predictions):
    tp = predictions.filter("prediction = 1 AND Class = 1").count()
    fp = predictions.filter("prediction = 1 AND Class = 0").count()
    fn = predictions.filter("prediction = 0 AND Class = 1").count()
    tn = predictions.filter("prediction = 0 AND Class = 0").count()
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn}

results["models"]["random_forest"]["confusion_matrix"] = get_confusion_matrix(pred_rf)
results["models"]["logistic_regression"]["confusion_matrix"] = get_confusion_matrix(pred_lr)
print("      ✓ Confusion matrices generated.")

# 5. Model Comparison & Best Model Selection
print("\n[5/6] Comparing Models...")
best_name = "logistic_regression" if auc_lr > auc_rf else "random_forest"
best_model = model_lr if auc_lr > auc_rf else model_rf
best_auc = max(auc_lr, auc_rf)

# Store outcomes in the results dictionary for the Dashboard
results["best_model"] = {"name": best_name, "auc_roc": round(best_auc, 4)}

# 6. Save Best Model to HDFS (for Streaming Job)
print(f"\n[6/6] Saving best model: {best_name.upper()}...")
model_path = f"hdfs://namenode:9000/fraud/models/{best_name}_model"
try:
    best_model.write().overwrite().save(model_path)
    print(f"   ✓ Model saved to HDFS: {model_path}")
except Exception as e:
    print(f"   ⚠ Note: Could not save to HDFS (Check if HDFS is in Safe Mode). Error: {e}")

# Save results JSON (for Dashboard Sidebar stats)
try:
    with open("/home/jovyan/work/training_results.json", "w") as f:
        json.dump(results, f, indent=4)
    print("   ✓ Stats saved to training_results.json")
except:
    pass

# Final Summary
print("\n" + "="*80)
print("TRAINING SUMMARY")
print("="*80)
print(f"Random Forest AUC-ROC:      {auc_rf:.4f}")
print(f"Logistic Regression AUC-ROC: {auc_lr:.4f}")
print("-" * 80)
print(f"WINNER: {best_name.upper()} (Used for real-time detection)")
print("="*80 + "\n")

spark.stop()
