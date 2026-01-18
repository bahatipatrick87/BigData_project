#!/bin/bash

# Fraud Detection Streaming - STABLE MASTER SINK VERSION

echo "=========================================="
echo "Starting Fraud Detection Streaming"
echo "=========================================="

# Cleanup
echo "🧹 Cleaning up background sessions..."
docker exec jupyter-spark pkill -f 05_streaming_prediction.py >/dev/null 2>&1
# Clear the specific checkpoint to avoid "Concurrent update" errors
docker exec namenode hdfs dfs -rm -r /fraud/checkpoints/master >/dev/null 2>&1
echo "✅ Cleanup complete."

# Run the job
# Note: we use -it to see the live print statements
docker exec -it jupyter-spark spark-submit \
  --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0 \
  work/05_streaming_prediction.py
