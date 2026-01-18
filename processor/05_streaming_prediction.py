from pyspark.sql import SparkSession
from pyspark.sql.functions import from_json, col, struct, to_json, udf
from pyspark.sql.types import StructType, StringType, DoubleType, IntegerType, ArrayType
from pyspark.ml import PipelineModel
import sys
import json

# Initialize Spark
spark = SparkSession.builder \
    .appName("FraudDetection-Streaming") \
    .config("spark.hadoop.fs.defaultFS", "hdfs://namenode:9000") \
    .config("spark.jars.packages", "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0") \
    .config("spark.sql.streaming.checkpointLocation", "hdfs://namenode:9000/fraud/checkpoints/master") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

# 1. Load Model
# 1. Load Model logic
try:
    with open("/home/jovyan/work/training_results.json", "r") as f:
        results = json.load(f)
        best_model_name = results.get("best_model", {}).get("name", "logistic_regression")
        print(f"📖 Configuration: Using best model '{best_model_name}'", flush=True)
except Exception as e:
    print(f"⚠️ Could not read training_results.json: {e}")
    best_model_name = "logistic_regression"

model_path = f"hdfs://namenode:9000/fraud/models/{best_model_name}_model"
print(f"📂 Loading Model from: {model_path}...", flush=True)

try:
    model = PipelineModel.load(model_path)
    print(f"✅ Model Loaded Successfully: {best_model_name}", flush=True)
except Exception as e:
    print(f"❌ CRITICAL ERROR: Could not load model from {model_path}", flush=True)
    print(f"Error details: {e}", flush=True)
    sys.exit(1)

# 2. Setup Kafka Source
df_kafka = spark.readStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", "kafka:29092") \
    .option("subscribe", "transactions") \
    .option("startingOffsets", "latest") \
    .option("failOnDataLoss", "false") \
    .load()

# 3. schema and Parsing
schema = StructType() \
    .add("transaction_id", StringType()) \
    .add("time", DoubleType()) \
    .add("amount", DoubleType()) \
    .add("features", ArrayType(DoubleType())) \
    .add("timestamp", StringType())

df_parsed = df_kafka.select(from_json(col("value").cast("string"), schema).alias("data")).select("data.*")
exprs = [col("features")[i].alias(f"V{i+1}") for i in range(28)]
df_ready = df_parsed.select("transaction_id", col("time").alias("Time"), col("amount").alias("Amount"), "timestamp", *exprs).dropna()

# 4. Predictions
predictions = model.transform(df_ready)

# Probability extraction helper
def get_prob(v):
    try: return float(v[1])
    except: return 1.0
extract_prob = udf(get_prob, DoubleType())

# 5. The "Master Sink" (One function to do it all)
def process_batch(batch_df, batch_id):
    count = batch_df.count()
    print(f"📦 Batch {batch_id}: Processing {count} transactions...", flush=True)
    
    if count > 0:
        # Filter for fraud
        fraud_df = batch_df.filter("prediction == 1.0") \
            .withColumn("fraud_probability", extract_prob(col("probability")))
        
        fraud_count = fraud_df.count()
        if fraud_count > 0:
            print(f"🔥 Batch {batch_id}: Found {fraud_count} FRAUD cases!", flush=True)
            
            # Send to Kafka (Dashboard)
            fraud_df.select(
                col("transaction_id"),
                col("Amount").alias("amount"),
                col("fraud_probability"),
                col("timestamp")
            ).select(to_json(struct("*")).alias("value")) \
                .write \
                .format("kafka") \
                .option("kafka.bootstrap.servers", "kafka:29092") \
                .option("topic", "fraud-alerts") \
                .save()
            
        # Archive all to HDFS
        batch_df.select("transaction_id", "Time", "Amount", "prediction", "timestamp") \
            .write \
            .mode("append") \
            .format("parquet") \
            .save("hdfs://namenode:9000/fraud/archive")

# Start the stream
print("🚀 STREAMING STARTED - Monitoring Kafka topic 'transactions'...", flush=True)

query = predictions.writeStream \
    .foreachBatch(process_batch) \
    .trigger(processingTime='2 seconds') \
    .start()

query.awaitTermination()
