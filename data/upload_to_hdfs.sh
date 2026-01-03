#!/bin/bash

HDFS_PATH="/data/creditcard.csv"
LOCAL_PATH="data/raw/creditcard.csv"

# Fallback to root data if raw empty
if [ ! -f "$LOCAL_PATH" ]; then
    LOCAL_PATH="data/creditcard.csv"
fi

if [ ! -f "$LOCAL_PATH" ]; then
    echo "❌ Error: Credit Card CSV not found in data/ or data/raw/"
    exit 1
fi

echo "🚀 Uploading $LOCAL_PATH to HDFS..."
docker exec namenode hdfs dfs -mkdir -p /data
docker exec namenode hdfs dfs -put -f /app/$LOCAL_PATH $HDFS_PATH
# Note: This assumes /app mount covers data/ or we stick to docker cp
# Safer method:
docker cp $LOCAL_PATH namenode:/tmp/creditcard.csv
docker exec namenode hdfs dfs -put -f /tmp/creditcard.csv $HDFS_PATH
echo "✅ Upload complete: $HDFS_PATH"
