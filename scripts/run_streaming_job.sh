#!/bin/bash

# Fraud Detection Streaming - Run Script
# This script runs the fraud detection streaming job with the correct Kafka connector version

echo "=========================================="
echo "Starting Fraud Detection Streaming"
echo "=========================================="
echo ""
echo "⚙️  Spark Version: 3.5.0"
echo "📦 Kafka Connector: 3.5.0"
echo "🔗 Kafka Broker: kafka:29092"
echo "📊 Input Topic: transactions"
echo "🚨 Output Topic: fraud-alerts"
# 🛠️ PERMANENT FIX: Auto-Cleanup Phase
echo "🧹 Cleaning up stale sessions to ensure a perfect start..."

# 1. Kill any existing streaming processes inside the container
docker exec jupyter-spark pkill -f 05_streaming_prediction.py >/dev/null 2>&1

# 2. Clear HDFS checkpoints (The root cause of Concurrent Update error)
docker exec namenode hdfs dfs -rm -r /fraud/checkpoints/streaming_job >/dev/null 2>&1

echo "✅ Cleanup complete. Environment is fresh."

# 3. Network Check
echo "🔍 Checking Kafka DNS resolution..."
docker exec jupyter-spark python3 -c "import socket; 
try:
    socket.gethostbyname('kafka')
    print('✅ Kafka DNS: OK')
except:
    import sys
    print('❌ Kafka DNS: FAIL')
    sys.exit(1)
" || { echo "❌ Aborting: Network issue."; exit 1; }
echo ""

# Run the streaming job
docker exec -it jupyter-spark spark-submit \
  --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0 \
  work/05_streaming_prediction.py

echo ""
echo "=========================================="
echo "Streaming job terminated"
echo "=========================================="
