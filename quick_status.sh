#!/bin/bash

# Quick Status Check Script
# Shows current status of all components

echo "=========================================="
echo "Fraud Detection System - Quick Status"
echo "=========================================="
echo ""

# Check containers
echo "📦 Docker Containers:"
if docker ps --format "{{.Names}}\t{{.Status}}" | grep -E "(zookeeper|kafka|namenode|datanode|spark|producer|dashboard)" > /dev/null 2>&1; then
    docker ps --format "table {{.Names}}\t{{.Status}}" | grep -E "(NAMES|zookeeper|kafka|namenode|datanode|spark|producer|dashboard)"
else
    echo "⚠ No containers running"
fi
echo ""

# Check HDFS
echo "📁 HDFS Status:"
SAFE_MODE=$(docker exec namenode hdfs dfsadmin -safemode get 2>&1 | head -1)
echo "   Safe Mode: $SAFE_MODE"

if echo "$SAFE_MODE" | grep -q "OFF"; then
    echo "   ✓ HDFS is ready for writes"
    
    # Check if model exists
    if docker exec namenode hdfs dfs -test -d /fraud/models/logistic_regression_model 2>/dev/null; then
        echo "   ✓ Model exists in HDFS"
    elif docker exec namenode hdfs dfs -test -d /fraud/models/random_forest_model 2>/dev/null; then
        echo "   ✓ Model exists in HDFS (Random Forest)"
    else
        echo "   ⚠ No trained model found"
    fi
else
    echo "   ⚠ HDFS is in safe mode (run: ./fix_hdfs_now.sh)"
fi
echo ""

# Check Kafka
echo "📨 Kafka Status:"
if docker exec kafka-fraud kafka-broker-api-versions --bootstrap-server localhost:9092 > /dev/null 2>&1; then
    echo "   ✓ Kafka is accessible"
    
    TOPICS=$(docker exec kafka-fraud kafka-topics --bootstrap-server localhost:9092 --list 2>/dev/null)
    if echo "$TOPICS" | grep -q "transactions"; then
        echo "   ✓ Transactions topic exists"
    else
        echo "   ⚠ Transactions topic missing"
    fi
    
    if echo "$TOPICS" | grep -q "fraud-alerts"; then
        echo "   ✓ Fraud-alerts topic exists"
    else
        echo "   ⚠ Fraud-alerts topic missing (will be auto-created)"
    fi
else
    echo "   ⚠ Kafka is not accessible"
fi
echo ""

# Check Producer
echo "📤 Producer Status:"
if docker ps --format "{{.Names}}" | grep -q "producer-fraud"; then
    if docker logs producer-fraud 2>&1 | tail -5 | grep -q -E "(Successfully connected|Ready to stream|Sent.*transactions|Progress:.*Sent:|Rate:.*msg/s)"; then
        echo "   ✓ Producer appears to be working"
    else
        echo "   ⚠ Producer may have issues (check logs: docker logs producer-fraud)"
    fi
else
    echo "   ⚠ Producer container not running"
fi
echo ""

# Check Dashboard
echo "🖥️  Dashboard Status:"
if docker ps --format "{{.Names}}" | grep -q "dashboard-fraud"; then
    if curl -s http://localhost:8501 > /dev/null 2>&1; then
        echo "   ✓ Dashboard is accessible at http://localhost:8501"
    else
        echo "   ⚠ Dashboard container running but not accessible"
    fi
else
    echo "   ⚠ Dashboard container not running"
fi
echo ""

# Summary
echo "=========================================="
echo "Quick Actions:"
echo "=========================================="
echo ""
echo "If HDFS is in safe mode: ./fix_hdfs_now.sh"
echo "If Kafka issues: docker-compose restart kafka"
echo "If need fresh start: docker-compose restart"
echo "Full status check: ./test_integration.sh"
echo ""






