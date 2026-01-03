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
# Pre-flight check: Ensure Kafka DNS is resolvable inside the container
echo "🔍 Checking Kafka DNS resolution..."
docker exec jupyter-spark python3 -c "import socket; 
try:
    socket.gethostbyname('kafka')
    print('✅ Kafka DNS: OK')
except Exception as e:
    print(f'❌ Kafka DNS: FAIL ({e})')
    exit(1)
" || { echo "❌ Aborting: Kafka is not resolvable. Please check if kafka-fraud is running."; exit 1; }

echo ""

# Run the streaming job
docker exec -it jupyter-spark spark-submit \
  --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0 \
  work/05_streaming_prediction.py

echo ""
echo "=========================================="
echo "Streaming job terminated"
echo "=========================================="
