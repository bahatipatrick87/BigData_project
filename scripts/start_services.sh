#!/bin/bash

# Startup script for Fraud Detection System
# This script starts all services and verifies they're running

set -e

echo "=========================================="
echo "Fraud Detection System - Startup"
echo "=========================================="
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Error: Docker is not running. Please start Docker first."
    exit 1
fi

echo "✓ Docker is running"
echo ""

# Step 1: Build and start all services
echo "Step 1: Starting all services with docker-compose..."
docker-compose up -d --build

echo ""
echo "⏳ Waiting for services to initialize (30 seconds)..."
sleep 30

# Step 2: Wait for Kafka to be ready
echo ""
echo "Step 2: Waiting for Kafka to be ready..."
KAFKA_READY=0
for i in {1..30}; do
    if docker exec kafka-fraud kafka-broker-api-versions --bootstrap-server localhost:9092 > /dev/null 2>&1; then
        echo "✓ Kafka is ready"
        KAFKA_READY=1
        break
    fi
    echo "  Waiting for Kafka... (attempt $i/30)"
    sleep 2
done

if [ $KAFKA_READY -eq 0 ]; then
    echo "⚠ Warning: Kafka may not be fully ready. Continuing anyway..."
fi

# Step 3: Create Kafka topics if they don't exist
echo ""
echo "Step 3: Ensuring Kafka topics exist..."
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

echo "✓ Kafka topics ready"

# Step 4: Wait for HDFS to be ready
echo ""
echo "Step 4: Waiting for HDFS to be ready..."
HDFS_READY=0
for i in {1..30}; do
    if docker exec namenode hdfs dfsadmin -report > /dev/null 2>&1; then
        echo "✓ HDFS is ready"
        HDFS_READY=1
        break
    fi
    echo "  Waiting for HDFS... (attempt $i/30)"
    sleep 2
done

if [ $HDFS_READY -eq 0 ]; then
    echo "⚠ Warning: HDFS may not be fully ready. Continuing anyway..."
fi

# Step 5: Wait for HDFS safe mode to exit
echo ""
echo "Step 5: Waiting for HDFS safe mode to exit..."
if [ -f "./wait_for_hdfs.sh" ]; then
    ./wait_for_hdfs.sh
else
    echo "  Waiting for safe mode (manual check)..."
    sleep 10
    docker exec namenode hdfs dfsadmin -safemode leave 2>/dev/null || true
    sleep 5
fi

# Step 6: Create HDFS directories
echo ""
echo "Step 6: Creating HDFS directories..."
docker exec namenode hdfs dfs -mkdir -p /fraud/models 2>/dev/null || true
docker exec namenode hdfs dfs -mkdir -p /fraud/archive 2>/dev/null || true
docker exec namenode hdfs dfs -mkdir -p /fraud/checkpoints 2>/dev/null || true
echo "✓ HDFS directories ready"

# Step 7: Check services status
echo ""
echo "Step 7: Service Status Check"
echo "=========================================="

SERVICES=("zookeeper-fraud" "kafka-fraud" "namenode" "datanode" "spark-master" "spark-worker-1" "jupyter-spark" "producer-fraud" "dashboard-fraud")

for service in "${SERVICES[@]}"; do
    if docker ps --format "{{.Names}}" | grep -q "^${service}$"; then
        echo "✓ $service: Running"
    else
        echo "✗ $service: Not running"
    fi
done

echo ""
echo "=========================================="
echo "Startup Complete!"
echo "=========================================="
echo ""
echo "Next Steps:"
echo "1. Train the model:"
echo "   docker exec -it jupyter-spark spark-submit work/03_model_training.py"
echo ""
echo "2. Start streaming (in a new terminal):"
echo "   ./scripts/run_streaming_job.sh"
echo ""
echo "3. View dashboard:"
echo "   http://localhost:8501"
echo ""
echo "4. Monitor producer:"
echo "   docker logs -f producer-fraud"
echo ""
echo "5. Run integration tests:"
echo "   ./scripts/check_health.sh"
echo ""

