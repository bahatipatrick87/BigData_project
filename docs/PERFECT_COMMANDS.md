# Perfect Commands to Run the Fraud Detection Project

This document provides the **exact commands** to run the entire project perfectly from start to finish.

## 🚀 Method 1: One-Command Startup (RECOMMENDED)

Run this single command to start everything:

```bash
./run_project.sh
```

This script will:
- ✅ Start all Docker containers
- ✅ Configure HDFS (exit safe mode)
- ✅ Create all necessary directories
- ✅ Set up Kafka topics
- ✅ Train the model (if needed)
- ✅ Show system status
- ✅ Provide next steps

## 📋 Method 2: Step-by-Step Commands

If you prefer to run commands manually:

### Step 1: Start All Services
```bash
docker-compose up -d --build
```

### Step 2: Wait and Configure HDFS
```bash
# Wait for services to start (45 seconds)
sleep 45

# Exit HDFS safe mode
docker exec namenode hdfs dfsadmin -safemode leave

# Create directories
docker exec namenode hdfs dfs -mkdir -p /fraud/models
docker exec namenode hdfs dfs -mkdir -p /fraud/archive
docker exec namenode hdfs dfs -mkdir -p /fraud/checkpoints
```

### Step 3: Set Up Kafka Topics
```bash
docker exec kafka-fraud kafka-topics --create --if-not-exists \
  --bootstrap-server localhost:9092 \
  --partitions 1 \
  --replication-factor 1 \
  --topic transactions

docker exec kafka-fraud kafka-topics --create --if-not-exists \
  --bootstrap-server localhost:9092 \
  --partitions 1 \
  --replication-factor 1 \
  --topic fraud-alerts
```

### Step 4: Train the Model (if not already trained)
```bash
docker exec -it jupyter-spark spark-submit work/train_model_enhanced.py
```

### Step 5: Start Streaming
```bash
./run_streaming.sh
```

### Step 6: View Dashboard
Open in browser: http://localhost:8501

## 🔧 Quick Commands Reference

### Check System Status
```bash
./quick_status.sh
```

### Fix HDFS Safe Mode (if needed)
```bash
./fix_hdfs_now.sh
```

### Restart Services
```bash
docker-compose restart
```

### Stop Everything
```bash
docker-compose down
```

### View Logs
```bash
# Producer logs
docker logs -f producer-fraud

# Dashboard logs
docker logs -f dashboard-fraud

# Kafka logs
docker logs -f kafka-fraud

# HDFS logs
docker logs namenode | tail -50
```

## 🎯 Complete Workflow (Copy & Paste)

Here's the complete workflow as a single script you can copy:

```bash
#!/bin/bash
# Complete Fraud Detection System Startup

# 1. Start services
docker-compose up -d --build
sleep 45

# 2. Configure HDFS
docker exec namenode hdfs dfsadmin -safemode leave 2>/dev/null || true
sleep 3
docker exec namenode hdfs dfs -mkdir -p /fraud/models /fraud/archive /fraud/checkpoints 2>/dev/null || true

# 3. Create Kafka topics
docker exec kafka-fraud kafka-topics --create --if-not-exists \
  --bootstrap-server localhost:9092 --partitions 1 --replication-factor 1 --topic transactions 2>/dev/null || true
docker exec kafka-fraud kafka-topics --create --if-not-exists \
  --bootstrap-server localhost:9092 --partitions 1 --replication-factor 1 --topic fraud-alerts 2>/dev/null || true

# 4. Check status
./quick_status.sh

# 5. Train model (if needed)
if ! docker exec namenode hdfs dfs -test -d /fraud/models/logistic_regression_model 2>/dev/null; then
    echo "Training model..."
    docker exec -it jupyter-spark spark-submit work/train_model_enhanced.py
fi

echo "✓ Setup complete! Run './run_streaming.sh' to start fraud detection"
```

## 📊 Verification Commands

After running the setup, verify everything is working:

```bash
# Check all containers are running
docker ps

# Check HDFS
docker exec namenode hdfs dfsadmin -safemode get
docker exec namenode hdfs dfs -ls /fraud

# Check Kafka
docker exec kafka-fraud kafka-topics --bootstrap-server localhost:9092 --list

# Check if model exists
docker exec namenode hdfs dfs -ls -R /fraud/models

# Test Kafka connectivity
docker exec kafka-fraud kafka-broker-api-versions --bootstrap-server localhost:9092
```

## 🆘 Troubleshooting Quick Fixes

### HDFS Safe Mode Issue
```bash
docker exec namenode hdfs dfsadmin -safemode leave
```

### Kafka Not Ready
```bash
docker-compose restart kafka
sleep 30
```

### Producer Not Working
```bash
docker-compose restart producer
docker logs producer-fraud
```

### Model Training Failed
```bash
# Exit safe mode first
docker exec namenode hdfs dfsadmin -safemode leave
# Then retry
docker exec -it jupyter-spark spark-submit work/train_model_enhanced.py
```

### Streaming Job Failed
```bash
# Clear checkpoints
docker exec namenode hdfs dfs -rm -r /fraud/checkpoints 2>/dev/null || true
# Exit safe mode
docker exec namenode hdfs dfsadmin -safemode leave
# Retry
./run_streaming.sh
```

## ✅ Success Indicators

You'll know everything is working when:

1. ✅ All containers show "Up" status: `docker ps`
2. ✅ HDFS safe mode is OFF: `docker exec namenode hdfs dfsadmin -safemode get`
3. ✅ Model exists in HDFS: `docker exec namenode hdfs dfs -ls /fraud/models`
4. ✅ Kafka topics exist: `docker exec kafka-fraud kafka-topics --bootstrap-server localhost:9092 --list`
5. ✅ Dashboard accessible: http://localhost:8501
6. ✅ Streaming job running without errors

## 🎓 For Presentations/Demos

**Single Command to Start Everything:**
```bash
./run_project.sh && ./run_streaming.sh
```

Then open: http://localhost:8501

The dashboard will show real-time fraud detection!






