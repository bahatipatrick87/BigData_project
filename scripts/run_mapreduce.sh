#!/bin/bash
# Local testing script for MapReduce
BASE_DIR="$(cd "$(dirname "$0")/.." && pwd)"
echo "🚀 Running MapReduce Analysis..."
cat "$BASE_DIR/data/creditcard.csv" | python3 "$BASE_DIR/processor/mapreduce/mapper.py" | sort | python3 "$BASE_DIR/processor/mapreduce/reducer.py" > daily_report_output.txt

echo "💾 Saving to HDFS..."
docker exec -i namenode hdfs dfs -mkdir -p /fraud/daily_report 2>/dev/null || true
# Pipe the local file into the docker command so HDFS can read it from stdin
cat daily_report_output.txt | docker exec -i namenode hdfs dfs -put -f - /fraud/daily_report/result.txt


echo "📊 Updating Dashboard..."
cp daily_report_output.txt dashboard/

echo "✅ Results persistent in Containers and Dashboard!"
cat daily_report_output.txt