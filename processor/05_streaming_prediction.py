from pyspark.sql import SparkSession
from pyspark.sql.functions import from_json, col, struct, to_json
from pyspark.sql.types import StructType, StringType, DoubleType, IntegerType, ArrayType
from pyspark.ml import PipelineModel

# Simplified Streaming Logic

spark = SparkSession.builder \
    .appName("FraudDetection-Streaming") \
    .config("spark.hadoop.fs.defaultFS", "hdfs://namenode:9000") \
    .config("spark.jars.packages", "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0") \
    .config("spark.network.timeout", "600s") \
    .config("spark.executor.heartbeatInterval", "100s") \
    .getOrCreate()

spark.sparkContext.setLogLevel("WARN")

# 1. Load Model (Assuming LR model was saved as best)
# Note: For streaming, we load the PipelineModel.
print("Loading Model from HDFS...")
try:
    # Try Logistic Regression first (usually the best model)
    model = PipelineModel.load("hdfs://namenode:9000/fraud/models/logistic_regression_model")
    print("✓ Loaded Logistic Regression model")
except:
    try:
        # Fallback to Random Forest
        model = PipelineModel.load("hdfs://namenode:9000/fraud/models/random_forest_model")
        print("✓ Loaded Random Forest model")
    except:
        # Try old model names for backward compatibility
        try:
            model = PipelineModel.load("hdfs://namenode:9000/fraud/models/lr_model")
            print("✓ Loaded lr_model (legacy)")
        except:
            try:
                model = PipelineModel.load("hdfs://namenode:9000/fraud/models/rf_model")
                print("✓ Loaded rf_model (legacy)")
            except:
                print("❌ No model found in HDFS. Please run ./run_training.sh first.")
                import sys
                sys.exit(1)

# 2. Read Stream
# Note: Intermittent DNS issues in Docker (especially on Mac) can cause 'kafka' resolution to fail.
# We add a small verification here to ensure the host is reachable.
import socket
import time

def wait_for_host(host, port, timeout=30):
    start_time = time.time()
    print(f"⌛ Waiting for {host}:{port} to be resolvable...")
    while time.time() - start_time < timeout:
        try:
            socket.gethostbyname(host)
            print(f"✓ {host} is resolvable")
            return True
        except socket.gaierror:
            time.sleep(2)
    print(f"❌ Timed out waiting for {host}")
    return False

# Ensure Kafka is resolvable before starting the stream
wait_for_host("kafka", 29092)

df_kafka = spark.readStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", "kafka:29092") \
    .option("subscribe", "transactions") \
    .option("failOnDataLoss", "false") \
    .option("kafka.request.timeout.ms", "120000") \
    .option("kafka.session.timeout.ms", "60000") \
    .load()

# 3. Parse Data
# JSON Schema: transaction_id, time, amount, features (array), class, timestamp
# features array needs to be exploded into V1..V28 for the VectorAssembler in the model pipeline?
# Actually the model pipeline expects 'Time', 'Amount', 'V1'...'V28'.
# So we need to map the array back to columns or adjust the producer schema.
# The previous producer sends 'features': [v1, v2...]. 
# It is easier if the producer sends individual fields or we map them here.
# Let's map them here.

schema = StructType() \
    .add("transaction_id", StringType()) \
    .add("time", DoubleType()) \
    .add("amount", DoubleType()) \
    .add("features", ArrayType(DoubleType())) \
    .add("class", IntegerType()) \
    .add("timestamp", StringType())

df_parsed = df_kafka.select(from_json(col("value").cast("string"), schema).alias("data")).select("data.*")

# Expand 'features' array to V1...V28 columns
# Because our Training data had V1...V28 columns.
exprs = [col("features")[i].alias(f"V{i+1}") for i in range(28)]
df_ready = df_parsed.select("transaction_id", "time", "amount", "timestamp", *exprs)

# Rename 'time' to 'Time' and 'amount' to 'Amount' to match training schema
df_ready = df_ready.withColumnRenamed("time", "Time").withColumnRenamed("amount", "Amount")

# Drop any rows with null values to avoid VectorAssembler crash
df_ready = df_ready.dropna()

# 4. Predict
predictions = model.transform(df_ready)

# 5. Define Sinks using foreachBatch to avoid multiple stream conflicts
def process_batch(batch_df, batch_id):
    if batch_df.count() > 0:
        # Cache for multiple sinks
        batch_df.cache()
        
        # Sink 1: Kafka Alerts (only for frauds)
        alerts_batch = batch_df.filter("prediction == 1.0")
        if alerts_batch.count() > 0:
            print(f"🔥 Batch {batch_id}: Found {alerts_batch.count()} fraud cases!")
            
            # Extract probability if it exists in expected vector format, otherwise use default
            # We use a UDF to extract the probability of class 1 (fraud)
            from pyspark.sql.functions import udf
            from pyspark.sql.types import DoubleType
            from pyspark.ml.linalg import Vector, Vectors
            
            # Safe extraction UDF
            def get_probability(v):
                try:
                    return float(v[1])
                except:
                    return 1.0 # Default to 1.0 if we can't extract (shouldn't happen with correct model)
            
            extract_prob_udf = udf(get_probability, DoubleType())
            
            alerts_batch_clean = alerts_batch.withColumn("fraud_probability", extract_prob_udf(col("probability")))
            
            alerts_batch_clean.select(
                col("transaction_id"),
                col("Amount").alias("amount"),
                col("fraud_probability"),
                col("timestamp")
            ).select(to_json(struct("*")).alias("value")) \
                .write \
                .format("kafka") \
                .option("kafka.bootstrap.servers", "kafka:29092") \
                .option("topic", "fraud-alerts") \
                .option("kafka.request.timeout.ms", "120000") \
                .save()
        
        # Sink 2: HDFS Archive (all transactions)
        batch_df.select("transaction_id", "Time", "Amount", "prediction", "timestamp") \
            .write \
            .format("parquet") \
            .mode("append") \
            .save("hdfs://namenode:9000/fraud/archive")
            
        batch_df.unpersist()

# 6. Start the Combined Stream
query = predictions.writeStream \
    .foreachBatch(process_batch) \
    .option("checkpointLocation", "hdfs://namenode:9000/fraud/checkpoints/streaming_job") \
    .start()

print("🚀 Streaming active. Listening for transactions...")
query.awaitTermination()
