# 🔗 Technical Integration: Kafka, Spark, & Hadoop

This project demonstrates a production-grade **Lambda Architecture** pipeline. Here is exactly how the three "Big Data Giants" talk to each other in your code.

## 1. The Real-Time Data Flow

```mermaid
graph LR
    P[Producer] -->|Swipes Card| K[Kafka]
    K -->|Stream 10k/sec| S[Spark Streaming]
    H[(Hadoop HDFS)] -->|Load Model| S
    S -->|Write Archive| H
    S -->|Alert Fraud| D[Dashboard]
```

---

## 2. Deep Dive: The Connections

### Connection A: Kafka ➡ Spark (Ingestion)
**Role**: Kafka acts as the high-speed buffer. Spark acts as the consumer.
*   **Code Reference**: `processor/fraud_detection_stream.py`
*   **The Glue**: Data is essentially "pulled" by Spark from the Kafka topic.

```python
# Spark "subscribes" to the Kafka topic just like a YouTube channel
df_kafka = spark.readStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", "kafka:29092") \
    .option("subscribe", "transactions") \  # <--- The Connection Point
    .load()
```

### Connection B: Spark ➡ Hadoop HDFS (Intelligence & Memory)
**Role**: Hadoop is the "Library" and "Vault". Spark needs it to be smart (read model) and to remember history (write archive).
*   **Code Reference**: `processor/fraud_detection_stream.py`

**1. Reading the Brain (Model Loading):**
```python
# Spark asks NameNode (Hadoop Master) for the saved AI brain
model = PipelineModel.load("hdfs://namenode:9000/fraud/models/logistic_regression_model")
```

**2. Writing the Memory (Archiving):**
```python
# Spark saves every processed batch back to Hadoop for long-term storage
batch_df.write \
    .format("parquet") \
    .save("hdfs://namenode:9000/fraud/archive")
```

### Connection C: Spark ➡ Kafka (The Feedback Loop)
**Role**: After detecting fraud, Spark sends the specific alert *back* to a different Kafka topic so the Dashboard can pick it up instantly.
*   **Code Reference**: `processor/fraud_detection_stream.py`

```python
alerts_batch.select(to_json(struct("*")).alias("value")) \
    .write \
    .format("kafka") \ # <--- Sending BACK to Kafka
    .option("topic", "fraud-alerts") \
    .save()
```

---

## 3. Why This Architecture?

| Technology | Role | Why we use it here |
| :--- | :--- | :--- |
| **Apache Kafka** | **The Nervous System** | It handles the massive flood of transactions without crashing, even if Spark is temporarily busy. |
| **Apache Spark** | **The Brain** | It is the only tool fast enough to process streams *and* run complex ML models at the same time. |
| **Hadoop HDFS** | **The Long-Term Memory** | It is cheap, massive storage. Models and historical transaction logs live here safely forever. |
