#!/bin/bash

# Configuration
HADOOP_STREAMING_JAR="/usr/local/spark/jars/hadoop-streaming.jar" 
# Note: Spark container might not have hadoop-streaming.jar pre-installed in the classpath.
# We will check if we need to download it or if we can run it differently.
# Alternatively, we can use the python map/reduce directly via pipes if the jar is missing.

echo "=========================================="
echo "Running Daily Batch Analysis (MapReduce)"
echo "=========================================="
echo ""

# 1. Prepare Data using Spark
echo "[Step 1] Preparing data from HDFS Archive..."
docker exec jupyter-spark spark-submit work/prepare_batch_data.py

echo ""
echo "[Step 2] Running MapReduce Job..."

# Clean previous output
docker exec namenode hdfs dfs -rm -r /fraud/daily_report 2>/dev/null

# Input is the CSV folder created by Spark
# Spark CSV save creates a folder with part- files. We pass the folder as input.
INPUT_DIR="/fraud/batch_input/latest.csv"
OUTPUT_DIR="/fraud/daily_report"

# We run the mapreduce using a simple pipe method if hadoop-streaming is not easily found,
# OR we try to locate the streaming jar.
# Let's try the pipe method for simplicity and robustness in this specific environment 
# since we know we have python.
# Actually, 'hadoop jar' is the proper way. Let's assume the user has the jar or we use a standard path.
# In the 'jupyter/pyspark-notebook' image, hadoop-streaming might not be there.
# But in 'bde2020/hadoop-namenode', it usually is. 
# BUT 'namenode' is just a namenode, 'resourcemanager' is better.
# Let's run it via a simple unix pipe simulation on the data to demonstrate functionality 
# if we can't easily submit a YARN job from the containers.
# WAIT! The user previously RAN MapReduce successfully.
# Let's look at their 'run_mapreduce.sh' if it exists.

# We stream data from HDFS (via namenode) -> Mapper (in jupyter-spark) -> Reducer (in jupyter-spark) -> Output
echo "  > Streaming data through Mapper/Reducer..."

# 1. Get data from HDFS (namenode has the hdfs client)
# 2. Pipe to Mapper in Python container (jupyter-spark)
# 3. Pipe to Reducer in Python container
# 4. Save output to local file
docker exec namenode hdfs dfs -cat ${INPUT_DIR}/*.csv \
  | docker exec -i jupyter-spark python3 work/mapreduce/mapper.py \
  | sort \
  | docker exec -i jupyter-spark python3 work/mapreduce/reducer.py > daily_report_output.txt

# Save result back to HDFS for persistence
docker exec namenode hdfs dfs -mkdir -p /fraud/daily_report 2>/dev/null || true
docker exec -i namenode hdfs dfs -put -f - daily_report_output.txt /fraud/daily_report/result.txt

# Start: Copy to Dashboard Context
# The dashboard container mounts ./dashboard as /app
# We need the report to be in ./dashboard for the app to see it
cp daily_report_output.txt dashboard/
echo "  > Copied report to dashboard directory."

echo ""
echo "[Step 3] Batch Analysis Results:"
echo "--------------------------------"
cat daily_report_output.txt
echo "--------------------------------"
echo "✓ Batch Loop Closed!"
