# 🎓 Presentation Demo Checklist

Use this guide to run each part of your project smoothly during your presentation.

## 1️⃣ Monitoring the Raw Data (Kafka)
*Run this first to show the data stream.*
```bash
./scripts/run_ingestion_demo.sh
```

## 2️⃣ Model Training (Batch Layer)
*Run this to show how the models are trained and compared.*
```bash
./scripts/run_training.sh
```

## 3️⃣ Real-Time Dashboard (Speed Layer)
*This starts the Spark Streaming job and opens the Streamlit Dashboard.*
```bash
./scripts/run_streaming.sh
```

## 4️⃣ Historical Analysis (Hadoop MapReduce)
*Run this to show the daily fraud totals using classical Big Data tools.*
```bash
./scripts/run_mapreduce.sh
```

---
### 💡 Presentation Tips:
- **Terminal Setup**: Keep 2-3 terminal tabs open. One for Kafka monitoring, one for Spark logs.
- **Explain the "Why"**: For each step, explain why it's needed (e.g., *"We use Kafka for low-latency ingest, and Spark for high-throughput processing"*).
- **The Recovery**: If a service stops, use `./scripts/start_services.sh` to quickly reset everything.
