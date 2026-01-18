# 🎓 Big Data Theory: Preparation Guide for Final Presentation
**Date of Presentation:** 28th January 2026

This guide covers the "Why" behind the "How". If the professor asks a theoretical question, use these structured answers.

---

## 🏗️ 1. Architecture: The Lambda Pattern
**Q: Why did you choose this architecture?**
**A:** This project uses a **Lambda Architecture**. 
- It combines a **Speed Layer** (Spark Streaming) for low-latency fraud detection (seconds) and a **Batch Layer** (MapReduce/HDFS) for comprehensive historical analysis (hours/days).
- **Benefit:** If the streaming layer misses something or needs recalibration, the batch layer provides the "source of truth" by processing the entire archive stored in HDFS.

---

## 📦 2. Storage: Apache Hadoop HDFS
**Q: Why HDFS instead of a traditional SQL database?**
**A:** HDFS is designed for **High Throughput** and **Horizontal Scalability** on commodity hardware.
- **Components:** 
  - **NameNode:** Manages metadata (where files are).
  - **DataNode:** Stores the actual data blocks (default 128MB).
- **Reliability:** Uses **Replication** (typically 3x). If one DataNode fails, the data is still safe on others.
- **Write Once, Read Many:** Perfect for immutable transaction logs and ML model storage.

---

## 🚀 3. Ingestion: Apache Kafka
**Q: What is the role of Kafka in your pipeline?**
**A:** Kafka is our **Distributed Message Broker**. It acts as a "buffer" between the producer (Bank) and the consumer (Spark).
- **Decoupling:** If Spark crashes, Kafka holds the data (Retention) until Spark comes back. No data is lost.
- **Scalability:** We use **Topics** and **Partitions**. Multiple Spark executors can read different partitions in parallel.
- **Offsets:** Kafka uses offsets to track exactly what data Spark has already "read," allowing for "At-least-once" or "Exactly-once" processing.

---

## 🧠 4. Processing: Spark vs. MapReduce
**Q: You use both Spark and MapReduce. Which is better?**
**A:** They serve different purposes:
- **Spark:** **In-Memory** processing. It is much faster (10-100x) because it minimizes Disk I/O. We use it for the "Speed Layer" because detection must be instant.
- **MapReduce:** **Disk-Based** processing. It is highly robust for massive batch jobs. We use it for the "Batch Layer" because it can handle data larger than the cluster's RAM without crashing.
- **Key Concept:** Spark uses a **DAG** (Directed Acyclic Graph) to optimize execution, whereas MapReduce is strictly `Map -> Shuffle -> Reduce`.

---

## 📊 5. Machine Learning Theory
**Q: Why is "Accuracy" a bad metric for Fraud Detection?**
**A:** Fraud is an **Imbalanced Class** problem. If 99.9% of transactions are legitimate, a model that says "everything is legitimate" is 99.9% accurate but **fails** to catch any fraud.
- **Better Metrics:** 
  - **Recall (Sensitivity):** "Of all the actual fraud, how many did we catch?" (Most importante for banks).
  - **Precision:** "Of all the alerts we raised, how many were actually fraud?"
  - **F1-Score:** The harmonic mean of both.
- **Model Choice:** 
  - **Logistic Regression:** Good baseline, interpretable.
  - **Random Forest:** Handles non-linear patterns and feature importance better.

---

## 🛠️ 6. Advanced Concepts (The "A+" Questions)
**Q: Why store data as Parquet instead of CSV in HDFS?**
**A:** **Parquet** is a **Columnar Storage** format. 
1. **Compression:** Saves ~75% disk space compared to CSV.
2. **Predicate Pushdown:** Only reads the columns needed (e.g., if you only need `Amount`, it skips `Timestamp`).
3. **Schema Evolution:** It stores the schema *inside* the file.

**Q: How do you handle "Data Skew"?**
**A:** Data skew happens when one partition gets much more data than others (e.g., one very busy merchant). We handle it by:
1. Increasing Kafka partitions.
2. Salting keys (adding a random suffix).
3. Using `repartition()` in Spark to balance the load.

---

## 💡 Presentation Strategy for Jan 28th
1. **Explain the Flow FIRST:** Use the Mermaid diagram from `docs/TECHNOLOGY_USAGE.md`.
2. **Defend the Tech:** For every tool, say "We used [Tool] because [Benefit]".
3. **Show, Don't Just Tell:** Keep the Dashboard running in the background.
4. **Be Honest about Trade-offs:** If asked about a weakness, mention "Latency in micro-batching" or "Resource overhead of Spark".


"Yes, we have significant outliers, particularly in the transaction amounts. We addressed this by using StandardScaler to normalize the range of our features and by training a Random Forest model, which is naturally resistant to the influence of extreme values.

Model Robustness
If the professor asks "How did you handle them?", you can say:

Random Forest: You trained a Random Forest model, which is naturally robust to outliers. Because it uses "decision trees" (which split data based on thresholds), a single extreme outlier doesn't ruin the whole tree's logic.
Logistic Regression: Your winning model (Logistic Regression) is more sensitive to outliers. You handled this by Standardizing your features (scaling them to have a mean of 0 and unit variance), which mathematically "tames" those extreme values.