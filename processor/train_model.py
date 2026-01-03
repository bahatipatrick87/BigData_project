from pyspark.sql import SparkSession
from pyspark.ml.feature import VectorAssembler, StandardScaler
from pyspark.ml.classification import RandomForestClassifier, LogisticRegression
from pyspark.ml.evaluation import BinaryClassificationEvaluator
from pyspark.ml import Pipeline

# No functions, simpler code

spark = SparkSession.builder \
    .appName("FraudDetection-Training") \
    .config("spark.hadoop.fs.defaultFS", "hdfs://namenode:9000") \
    .getOrCreate()

spark.sparkContext.setLogLevel("WARN")

# 1. Load Data (Simulating Historical)
print("Loading data...")
# In a real scenario, we might read from HDFS: spark.read.parquet("hdfs://namenode:9000/fraud/transactions")
# But for first run, we read the CSV mounted
csv_path = "file:///home/jovyan/data/creditcard.csv"
# Fallback to local if running outside container
import os
if not os.path.exists("/home/jovyan/data/creditcard.csv"):
    csv_path = "../data/creditcard.csv"

df = spark.read.csv(csv_path, header=True, inferSchema=True)

# 2. Preprocessing
# Target labels need double
feature_cols = [c for c in df.columns if c != 'Class']
assembler = VectorAssembler(inputCols=feature_cols, outputCol="features_raw")
scaler = StandardScaler(inputCol="features_raw", outputCol="features")

# 3. Split
train, test = df.randomSplit([0.8, 0.2], seed=42)

# 4. Define Models
rf = RandomForestClassifier(labelCol="Class", featuresCol="features", numTrees=50)
lr = LogisticRegression(labelCol="Class", featuresCol="features", maxIter=20)

pipeline_rf = Pipeline(stages=[assembler, scaler, rf])
pipeline_lr = Pipeline(stages=[assembler, scaler, lr])

# 5. Train & Evaluate
evaluator = BinaryClassificationEvaluator(labelCol="Class")

print("Training Random Forest...")
model_rf = pipeline_rf.fit(train)
pred_rf = model_rf.transform(test)
auc_rf = evaluator.evaluate(pred_rf)
print(f"Random Forest AUC: {auc_rf}")

print("Training Logistic Regression...")
model_lr = pipeline_lr.fit(train)
pred_lr = model_lr.transform(test)
auc_lr = evaluator.evaluate(pred_lr)
print(f"Logistic Regression AUC: {auc_lr}")

# 6. Save Best Model
best_model = model_rf if auc_rf > auc_lr else model_lr
best_name = "rf_model" if auc_rf > auc_lr else "lr_model"

print(f"Best Model is {best_name}. Saving to HDFS...")
path = f"hdfs://namenode:9000/fraud/models/{best_name}"
best_model.write().overwrite().save(path)
print("Model saved.")

spark.stop()
