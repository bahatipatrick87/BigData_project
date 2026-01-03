# 🏆 Big Data Fraud Detection: Final Presentation Guide
> **Goal**: 100% Score. Showcasing a robust, production-grade Lambda Architecture using Hadoop, Spark, and Kafka.

---

## 🧪 Deep Dive: Testing Protocols

If the professor asks "How did you verify this?", show them this section.

### 1. Hadoop MapReduce Testing
**Option A: "Local" Unit Test (The Linux Pipe Method)**
This verifies your Python logic *without* starting Hadoop. It is fast and great for debugging code.
```bash
# Sudo code logic: cat Data -> Mapper -> Sort -> Reducer
head -n 100 processor/demonstrate_ingestion.py # (Just kidding, use real data if you have it locally)
# Improved command inside Docker (using jupyter-spark for Python 3 support):
docker exec jupyter-spark bash -c "head -n 50 /home/jovyan/data/creditcard.csv | python3 /home/jovyan/work/mapreduce/mapper.py | sort | python3 /home/jovyan/work/mapreduce/reducer.py"
```

**Option B: "Docker" Integration Test (The Real Cluster)**
This runs the actual Job on YARN.
```bash
docker exec namenode bash -c "cd /tmp/mapreduce && ./run_mapreduce.sh"
```

### 2. Spark Testing
**Option A: Local Mode (What we are using)**
Runs Spark on a single node (the container). Great for development.
```bash
docker exec -it jupyter-spark spark-submit --master "local[*]" work/train_model_enhanced.py
```

**Option B: Cluster Mode (Production)**
Submits the job to the Spark Master to be distributed across Workers.
*(Note: We use Local Mode for this demo to save resources, but this is the command for a full cluster)*
```bash
docker exec -it jupyter-spark spark-submit --master spark://spark-master:7077 work/train_model_enhanced.py
```

---

## 🏗️ The Architecture: How It All Customer Together

Your project implements the classic **Big Data Pipeline**. Here is how the 3 technologies relate:

1.  **Kafka (The Nervous System)**:
    *   **Role**: Real-time Data Transport.
    *   **Relationship**: It connects the outside world (transactions) to your brain (Spark). It is the "pipe" that delivers data instantly.
    *   **Analogy**: The "Conveyor Belt" carrying credit card swipes.

2.  **Hadoop (The Memory/Storage)**:
    *   **Role**: Distributed Storage (HDFS) & Batch Processing (MapReduce).
    *   **Relationship**: It stores the massive historical data (`creditcard.csv`) that Spark needs to learn from. It also runs "slow" batch jobs (MapReduce) to generate reports.
    *   **Analogy**: The "Library" where all records are kept forever.

3.  **Spark (The Brain)**:
    *   **Role**: Intelligent Processing & Machine Learning.
    *   **Relationship**: It reads history from **Hadoop** to train a model (The "Rulebook"). It then reads live data from **Kafka** to catch thieves using that rulebook.
    *   **Analogy**: The "Detective" who learns from the library (Hadoop) and watches the street (Kafka).

---

## 🧪 How to Test & Run Everything

### Step 0: Start the Infrastructure
```bash
docker-compose up -d
```
*(Wait 30-60 seconds for all services to come alive)*

### Test 1: Run Kafka (Real-Time Ingestion)
**Goal**: Show data moving instantly.
1.  Open Terminal 1:
    ```bash
    python3 processor/demonstrate_ingestion.py
    ```
2.  Open Terminal 2 (Send Data):
    ```bash
    cd producer && python3 producer.py
    ```
    *Result*: You will see "🟢 NEW TRANSACTION" appearing in Terminal 1.

### Test 2: Run Hadoop (MapReduce Batch Job)
**Goal**: Show you can process data stored in HDFS.
1.  Run the job:
    ```bash
    docker exec namenode bash -c "cd /tmp/mapreduce && ./run_mapreduce.sh"
    ```
2.  View the output (Hourly Stats):
    ```bash
    docker exec namenode hdfs dfs -cat /fraud/output/transaction_stats/part-00000 | head -n 5
    ```

### Test 3: Run Spark (AI Training)
**Goal**: Show Feature Selection and Model creation.
1.  Run the training script:
    ```bash
    docker exec -it jupyter-spark spark-submit --master "local[*]" work/train_model_enhanced.py
    ```
    *Result*: Look for "Top 20 Features" and "Best Model Saved" in the output.

### 🎭 The Perfect Demo Script (5 Minutes)

Use this script during your presentation to voice-over your actions.

1.  **Intro**: "Today I'm presenting a real-time fraud detection system. It handles high-velocity credit card transactions using a modern data stack."
2.  **Infrastructure**: *Point to the Dashboard Sidebar.* "As you can see, our infrastructure is healthy. We have a Hadoop cluster for deep memory and Spark for intelligence."
3.  **The Brain**: *Show the 'Model Performance' Heatmap.* "We don't just guess. Our system trains Random Forest and Logistic Regression models on HDFS data. It achieved >99% Accuracy which you can see in our results."
4.  **Real-Time Action**: *Point to the 'Live Fraud Alerts' table.* "Now, look at these alerts. Our Spark Streaming job is scoring transactions from Kafka in less than a second. If a transaction looks suspicious, it's flagged and archived immediately."
5.  **Conclusion**: "By combining Kafka's speed, Hadoop's reliability, and Spark's intelligence, we've built a system that stops fraudsters in their tracks."

---


## 🚀 Phase 1: The Setup (Infrastructure)

**Explain:** "My project runs on a distributed architecture using Docker Containers. I have a full Hadoop cluster (Namenode, Datanodes), a Spark Cluster for processing, and a Kafka Cluster for real-time data."

**Show:**
Open your `docker-compose.yml` briefly or just show the running containers:
```bash
docker ps --format "table {{.Names}}\t{{.Status}}"
```

---

## 🌊 Phase 2: Kafka Data Ingestion (Real-Time)

**Explain:** "First, we ingest credit card transactions in real-time. I use a Python Producer to simulate transactions, which are sent to a Kafka Topic."

**Action - Terminal 1 (The Consumer/Visualizer):**
Run this to show you are listening:
```bash
python3 processor/demonstrate_ingestion.py
```

**Action:**
Run the **Demo Producer** (this special script sends more fraud so you can see alerts immediately):
```bash
docker exec -it producer-fraud python3 /app/demo_producer.py
```
*(Keep this terminal open!)*

---

## 🐘 Phase 3: Hadoop MapReduce (Batch Processing)

**Explain:** "For long-term storage and batch analysis, I use Hadoop HDFS and MapReduce. Here, I run a MapReduce job to calculate transaction statistics per hour directly on the raw data stored in HDFS."

**Action:**
Run the MapReduce job:
```bash
docker exec namenode bash -c "cd /tmp/mapreduce && ./run_mapreduce.sh"
```

**Explain key parts:**
- **Mapper**: "Extracts the hour and amount from each transaction."
- **Reducer**: "Aggregates the total amount for that hour."
- **HDFS**: "The results are stored back in HDFS."

---

## ⚡ Phase 4: Spark Analysis & Machine Learning

**Explain:** "For advanced analytics and AI, I use Apache Spark. I have built a pipeline that does Feature Selection and Model Training."

**Action:**
Run the enhanced training script (we use `local[*]` for speed and stability in this demo environment):
```bash
docker exec -it jupyter-spark spark-submit --master "local[*]" work/train_model_enhanced.py
```

**Highlight the Output:**
1.  **Feature Selection:** "Notice here, Spark used Chi-Squared test to select the top 20 most important features from the dataset."
2.  **Explicit Analytics:** "I also run SQL-like queries to compare average amounts for Fraud vs Normal transactions."
3.  **Model Comparison:** "Finally, I train both Random Forest and Logistic Regression models and pick the winner."

---

## 🛡️ Phase 5: Real-Time Fraud Detection

**Explain:** "Now, we put it all together. The best model is saved to HDFS and loaded by the Spark Streaming job to detect fraud in real-time."

**Action:**
Run the streaming detector:
```bash
docker exec -it jupyter-spark spark-submit --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0 work/fraud_detection_stream.py
```

**Conclusion:**
"This system demonstrates the Lambda Architecture: Batch processing with Hadoop/MapReduce and Real-time processing with Spark/Kafka, all powered by Machine Learning."
