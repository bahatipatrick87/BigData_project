# 🎓 Professor Demo Guide: Real-Time Fraud Detection

Follow these commands in order during your presentation to demonstrate the full Lambda Architecture (Batch + Speed Layer).

### 1. Initialize Infrastructure
This command starts Docker, Kafka, Hadoop, Spark, and the Producer.
```bash
./scripts/start_services.sh
```
*Wait for the script to finish and show "Startup Complete!".*

### 2. Train the Model (Batch Layer)
Demonstrate how the system learns from historical data. This script compares models and saves the best one to HDFS.
```bash
docker exec -it jupyter-spark spark-submit work/03_model_training.py
```

### 3. Clear Previous Checkpoints (Clean Start)
**Run this before starting the stream** to prevent "Concurrent Update" errors. It ensures HDFS is clean for a perfect demo.
```bash
docker exec namenode hdfs dfs -rm -r /fraud/checkpoints /fraud/archive/_temporary
```

### 4. Start Real-Time Processing (Speed Layer)
Launch the Spark Streaming engine. It will load the model from HDFS and start detecting fraud live.
```bash
./scripts/run_streaming.sh
```

### 5. Open the Dashboard
Show the live results to your professor.
*   **Browser**: [http://localhost:8501](http://localhost:8501)

---

### 🌟 Bonus: Demonstrate MapReduce (Historical Analysis)
Show that you can also perform "Daily Batch" processing on the archived data.
```bash
./scripts/run_mapreduce.sh
```

### 🛠️ Monitoring (In case he asks questions)
- **View Live Transactions**: `docker logs -f producer-fraud`
- **Check HDFS Files**: `docker exec namenode hdfs dfs -ls -R /fraud`
- **Kafka Topics**: `docker exec kafka-fraud kafka-topics --bootstrap-server localhost:9092 --list`
