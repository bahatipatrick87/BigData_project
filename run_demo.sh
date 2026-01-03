#!/bin/bash

# Define colors for output
GREEN='\033[0;32m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

echo -e "${CYAN}🚀 Starting the Big Data Fraud Detection Project...${NC}"

# 1. Reset Environment (Clear checkpoints to avoid errors)
echo -e "${GREEN}[1/4] Cleaning up old data...${NC}"
docker exec namenode hdfs dfs -rm -r -f /fraud/checkpoints/streaming_job
docker cp /Users/bahatipatrick/big_data/producer/demo_producer.py producer-fraud:/app/demo_producer.py
# Fix MapReduce files just in case
docker cp /Users/bahatipatrick/big_data/processor/mapreduce/mapper.py namenode:/tmp/mapreduce/mapper.py
docker cp /Users/bahatipatrick/big_data/processor/mapreduce/reducer.py namenode:/tmp/mapreduce/reducer.py

# 2. Open Spark Streaming in new tab
echo -e "${GREEN}[2/4] Launching Spark Streaming Detector...${NC}"
osascript -e 'tell application "Terminal" to do script "cd /Users/bahatipatrick/big_data && docker exec -it jupyter-spark spark-submit --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0 --master \"local[*]\" work/fraud_detection_stream.py"'

# 3. Open Demo Producer in new tab
echo -e "${GREEN}[3/4] Launching Transaction Generator (Demo Mode)...${NC}"
osascript -e 'tell application "Terminal" to do script "cd /Users/bahatipatrick/big_data && docker exec -it producer-fraud python3 /app/demo_producer.py"'

# 4. Open Dashboard
echo -e "${GREEN}[4/4] Opening Dashboard...${NC}"
open http://localhost:8501

echo -e "${CYAN}✅ All systems go! Check the new Terminal windows for logs.${NC}"
echo -e "${CYAN}ℹ️  MapReduce Note: To test Hadoop MapReduce, use this verification command:${NC}"
echo "docker exec jupyter-spark bash -c \"head -n 50 /home/jovyan/data/creditcard.csv | python3 /home/jovyan/work/mapreduce/mapper.py | sort | python3 /home/jovyan/work/mapreduce/reducer.py\""
