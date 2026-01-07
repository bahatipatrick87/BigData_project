#!/bin/bash

# Integration Test Script for Fraud Detection System
# This script tests all components of the big data pipeline

set -e  # Exit on error

echo "=========================================="
echo "Fraud Detection System - Integration Test"
echo "=========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test counters
TESTS_PASSED=0
TESTS_FAILED=0

# Function to print test result
print_result() {
    if [ $1 -eq 0 ]; then
        echo -e "${GREEN}✓ PASS${NC}: $2"
        ((++TESTS_PASSED))
    else
        echo -e "${RED}✗ FAIL${NC}: $2"
        ((++TESTS_FAILED))
    fi
}

# Test 1: Check if Docker containers are running
echo "1. Checking Docker containers..."
CONTAINERS=("zookeeper-fraud" "kafka-fraud" "namenode" "datanode" "spark-master" "spark-worker-1" "jupyter-spark" "producer-fraud" "dashboard-fraud")

for container in "${CONTAINERS[@]}"; do
    if docker ps --format "{{.Names}}" | grep -q "^${container}$"; then
        print_result 0 "Container $container is running"
    else
        print_result 1 "Container $container is not running"
    fi
done

# Test 2: Check Kafka connectivity
echo ""
echo "2. Testing Kafka connectivity..."
if docker exec kafka-fraud kafka-broker-api-versions --bootstrap-server localhost:9092 > /dev/null 2>&1; then
    print_result 0 "Kafka broker is accessible"
else
    print_result 1 "Kafka broker is not accessible"
fi

# Test 3: Check if Kafka topics exist
echo ""
echo "3. Checking Kafka topics..."
if docker exec kafka-fraud kafka-topics --bootstrap-server localhost:9092 --list | grep -q "transactions"; then
    print_result 0 "Topic 'transactions' exists"
else
    print_result 1 "Topic 'transactions' does not exist"
fi

if docker exec kafka-fraud kafka-topics --bootstrap-server localhost:9092 --list | grep -q "fraud-alerts"; then
    print_result 0 "Topic 'fraud-alerts' exists"
else
    echo -e "${YELLOW}⚠ WARN${NC}: Topic 'fraud-alerts' does not exist (will be auto-created)"
fi

# Test 4: Check HDFS connectivity
echo ""
echo "4. Testing HDFS connectivity..."
if docker exec namenode hdfs dfsadmin -report > /dev/null 2>&1; then
    print_result 0 "HDFS namenode is accessible"
else
    print_result 1 "HDFS namenode is not accessible"
fi

# Test 5: Check if data file exists
echo ""
echo "5. Checking data file..."
if docker exec producer-fraud test -f /data/creditcard.csv; then
    print_result 0 "Credit card data file exists"
else
    print_result 1 "Credit card data file not found"
fi

# Test 6: Check if model exists in HDFS
echo ""
echo "6. Checking trained model in HDFS..."
if docker exec namenode hdfs dfs -test -d /fraud/models/logistic_regression_model 2>/dev/null || \
   docker exec namenode hdfs dfs -test -d /fraud/models/random_forest_model 2>/dev/null; then
    print_result 0 "Trained model exists in HDFS"
else
    print_result 1 "No trained model found in HDFS (run training first)"
fi

# Test 7: Check Spark master
echo ""
echo "7. Testing Spark connectivity..."
if curl -s http://localhost:8080 > /dev/null 2>&1; then
    print_result 0 "Spark master web UI is accessible"
else
    print_result 1 "Spark master web UI is not accessible"
fi

# Test 8: Check dashboard
echo ""
echo "8. Testing dashboard..."
if curl -s http://localhost:8501 > /dev/null 2>&1; then
    print_result 0 "Dashboard is accessible"
else
    print_result 1 "Dashboard is not accessible"
fi

# Test 9: Check producer logs for errors
echo ""
echo "9. Checking producer status..."
if docker logs producer-fraud 2>&1 | tail -20 | grep -q "Successfully connected\|Ready to stream\|Progress:"; then
    print_result 0 "Producer appears to be working"
elif docker logs producer-fraud 2>&1 | tail -20 | grep -q "Failed\|Error"; then
    print_result 1 "Producer has errors (check logs)"
else
    echo -e "${YELLOW}⚠ WARN${NC}: Could not determine producer status"
fi

# Test 10: Check message count in Kafka
echo ""
echo "10. Checking Kafka message counts..."
TRANSACTION_COUNT=$(docker exec kafka-fraud kafka-get-offsets \
    --bootstrap-server localhost:9092 \
    --topic transactions --time -1 2>/dev/null | awk -F: '{sum += $3} END {print sum}' || echo "0")

if [ "$TRANSACTION_COUNT" -gt 0 ]; then
    print_result 0 "Transactions topic has $TRANSACTION_COUNT messages"
else
    print_result 1 "Transactions topic is empty"
fi

ALERT_COUNT=$(docker exec kafka-fraud kafka-get-offsets \
    --bootstrap-server localhost:9092 \
    --topic fraud-alerts --time -1 2>/dev/null | awk -F: '{sum += $3} END {print sum}' || echo "0")

if [ "$ALERT_COUNT" -gt 0 ]; then
    print_result 0 "Fraud alerts topic has $ALERT_COUNT messages"
else
    echo -e "${YELLOW}⚠ WARN${NC}: Fraud alerts topic is empty (streaming may not be running)"
fi

# Summary
echo ""
echo "=========================================="
echo "Test Summary"
echo "=========================================="
echo -e "${GREEN}Passed: $TESTS_PASSED${NC}"
echo -e "${RED}Failed: $TESTS_FAILED${NC}"
echo ""

if [ $TESTS_FAILED -eq 0 ]; then
    echo -e "${GREEN}✓ All critical tests passed!${NC}"
    exit 0
else
    echo -e "${YELLOW}⚠ Some tests failed. Please review the output above.${NC}"
    exit 1
fi






