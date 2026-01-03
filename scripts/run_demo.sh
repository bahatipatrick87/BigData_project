#!/bin/bash

# Perfect Command Script for Fraud Detection System
# This script runs the entire project from start to finish

set -e

echo "=========================================="
echo "Fraud Detection System - Complete Run"
echo "=========================================="
echo ""

# Step 1: Start all services
echo "Step 1: Starting all services..."
docker-compose up -d --build

echo ""
echo "⏳ Waiting for services to initialize (45 seconds)..."
sleep 45

# Step 2: Exit HDFS safe mode immediately
echo ""
echo "Step 2: Configuring HDFS..."
docker exec namenode hdfs dfsadmin -safemode leave 2>/dev/null || true
sleep 3

# Step 3: Create HDFS directories
echo ""
echo "Step 3: Creating HDFS directories..."
docker exec namenode hdfs dfs -mkdir -p /fraud/models 2>/dev/null || true
docker exec namenode hdfs dfs -mkdir -p /fraud/archive 2>/dev/null || true
docker exec namenode hdfs dfs -mkdir -p /fraud/checkpoints 2>/dev/null || true

# Step 4: Ensure Kafka topics exist
echo ""
echo "Step 4: Ensuring Kafka topics exist..."
docker exec kafka-fraud kafka-topics --create --if-not-exists \
    --bootstrap-server localhost:9092 \
    --partitions 1 \
    --replication-factor 1 \
    --topic transactions 2>/dev/null || true

docker exec kafka-fraud kafka-topics --create --if-not-exists \
    --bootstrap-server localhost:9092 \
    --partitions 1 \
    --replication-factor 1 \
    --topic fraud-alerts 2>/dev/null || true

# Step 5: Wait for HDFS to be ready
echo ""
echo "Step 5: Verifying HDFS is ready..."
MAX_ATTEMPTS=10
ATTEMPT=0
while [ $ATTEMPT -lt $MAX_ATTEMPTS ]; do
    if docker exec namenode hdfs dfsadmin -safemode get 2>&1 | grep -q "Safe mode is OFF"; then
        echo "✓ HDFS is ready"
        break
    fi
    docker exec namenode hdfs dfsadmin -safemode leave 2>/dev/null || true
    ATTEMPT=$((ATTEMPT + 1))
    sleep 2
done

# Step 6: Check if model needs training
echo ""
echo "Step 6: Checking for trained model..."
if docker exec namenode hdfs dfs -test -d /fraud/models/logistic_regression_model 2>/dev/null || \
   docker exec namenode hdfs dfs -test -d /fraud/models/random_forest_model 2>/dev/null; then
    echo "✓ Trained model found in HDFS"
    SKIP_TRAINING=true
else
    echo "⚠ No trained model found - will need to train"
    SKIP_TRAINING=false
fi

# Step 7: Train model if needed
if [ "$SKIP_TRAINING" = "false" ]; then
    echo ""
    echo "Step 7: Training ML model (this takes 5-10 minutes)..."
    echo "=========================================="
    docker exec -it jupyter-spark spark-submit work/train_model_enhanced.py
    echo ""
    echo "✓ Model training completed"
else
    echo ""
    echo "Step 7: Skipping training (model already exists)"
fi

# Final status
echo ""
echo "=========================================="
echo "System Status"
echo "=========================================="
./quick_status.sh

echo ""
echo "=========================================="
echo "Next Steps"
echo "=========================================="
echo ""
echo "1. Start real-time fraud detection streaming:"
echo "   ./run_streaming.sh"
echo ""
echo "2. View dashboard (open in browser):"
echo "   http://localhost:8501"
echo ""
echo "3. Monitor producer logs:"
echo "   docker logs -f producer-fraud"
echo ""
echo "=========================================="
echo "All services are ready!"
echo "=========================================="



