#!/bin/bash

# =============================================================================
# COMPREHENSIVE PROJECT HEALTH CHECK
# =============================================================================
# This script validates all components of the Big Data Fraud Detection System
# Run before presentations to ensure everything is operational
# =============================================================================

set -e  # Exit on error

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Counters
PASSED=0
FAILED=0
WARNINGS=0

echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}   FRAUD DETECTION SYSTEM - COMPREHENSIVE HEALTH CHECK${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
echo ""

# =============================================================================
# 1. DOCKER INFRASTRUCTURE
# =============================================================================
echo -e "${YELLOW}[1/8] Checking Docker Infrastructure...${NC}"

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}✗ Docker is not running${NC}"
    FAILED=$((FAILED + 1))
    exit 1
else
    echo -e "${GREEN}✓ Docker daemon is running${NC}"
    PASSED=$((PASSED + 1))
fi

# Check container count
CONTAINERS=$(docker ps --format '{{.Names}}' | wc -l)
if [ $CONTAINERS -lt 10 ]; then
    echo -e "${YELLOW}⚠ Warning: Only $CONTAINERS containers running (expected 14)${NC}"
    WARNINGS=$((WARNINGS + 1))
else
    echo -e "${GREEN}✓ $CONTAINERS containers running${NC}"
    PASSED=$((PASSED + 1))
fi

# Check critical containers
CRITICAL_CONTAINERS=("kafka-fraud" "zookeeper-fraud" "namenode" "spark-master" "dashboard-fraud" "producer-fraud")
for container in "${CRITICAL_CONTAINERS[@]}"; do
    if docker ps --format '{{.Names}}' | grep -q "^${container}$"; then
        echo -e "${GREEN}  ✓ ${container} is running${NC}"
        PASSED=$((PASSED + 1))
    else
        echo -e "${RED}  ✗ ${container} is NOT running${NC}"
        FAILED=$((FAILED + 1))
    fi
done

echo ""

# =============================================================================
# 2. KAFKA
# =============================================================================
echo -e "${YELLOW}[2/8] Checking Kafka...${NC}"

# Check Kafka connectivity (internal)
if docker exec kafka-fraud kafka-broker-api-versions --bootstrap-server kafka:29092 > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Kafka broker is accessible (internal)${NC}"
    PASSED=$((PASSED + 1))
else
    echo -e "${RED}✗ Kafka broker is NOT accessible${NC}"
    FAILED=$((FAILED + 1))
fi

# Check Kafka topics
TOPICS=$(docker exec kafka-fraud kafka-topics --bootstrap-server kafka:29092 --list 2>/dev/null | grep -v "^__")
if echo "$TOPICS" | grep -q "transactions"; then
    echo -e "${GREEN}✓ Topic 'transactions' exists${NC}"
    PASSED=$((PASSED + 1))
else
    echo -e "${RED}✗ Topic 'transactions' missing${NC}"
    FAILED=$((FAILED + 1))
fi

if echo "$TOPICS" | grep -q "fraud-alerts"; then
    echo -e "${GREEN}✓ Topic 'fraud-alerts' exists${NC}"
    PASSED=$((PASSED + 1))
else
    echo -e "${RED}✗ Topic 'fraud-alerts' missing${NC}"
    FAILED=$((FAILED + 1))
fi

# Check external Kafka port
if nc -z localhost 9093 2>/dev/null; then
    echo -e "${GREEN}✓ Kafka port 9093 is accessible from host${NC}"
    PASSED=$((PASSED + 1))
else
    echo -e "${RED}✗ Kafka port 9093 is NOT accessible${NC}"
    FAILED=$((FAILED + 1))
fi

echo ""

# =============================================================================
# 3. HDFS
# =============================================================================
echo -e "${YELLOW}[3/8] Checking HDFS...${NC}"

# Check HDFS directories
HDFS_DIRS=("/fraud" "/fraud/models" "/fraud/archive" "/fraud/checkpoints")
for dir in "${HDFS_DIRS[@]}"; do
    if docker exec namenode hdfs dfs -test -d "$dir" 2>/dev/null; then
        echo -e "${GREEN}✓ HDFS directory $dir exists${NC}"
        PASSED=$((PASSED + 1))
    else
        echo -e "${YELLOW}⚠ HDFS directory $dir missing${NC}"
        WARNINGS=$((WARNINGS + 1))
    fi
done

# Check if model exists
if docker exec namenode hdfs dfs -test -d /fraud/models/logistic_regression_model 2>/dev/null || \
   docker exec namenode hdfs dfs -test -d /fraud/models/random_forest_model 2>/dev/null; then
    echo -e "${GREEN}✓ Trained model found in HDFS${NC}"
    PASSED=$((PASSED + 1))
else
    echo -e "${RED}✗ No trained model found in HDFS${NC}"
    echo -e "${YELLOW}  → Run: docker exec -it jupyter-spark spark-submit work/03_model_training.py${NC}"
    FAILED=$((FAILED + 1))
fi

echo ""

# =============================================================================
# 4. SPARK
# =============================================================================
echo -e "${YELLOW}[4/8] Checking Spark...${NC}"

# Check Spark Master UI
if curl -s -o /dev/null -w "%{http_code}" http://localhost:8080 | grep -q "200"; then
    echo -e "${GREEN}✓ Spark Master UI is accessible (port 8080)${NC}"
    PASSED=$((PASSED + 1))
else
    echo -e "${YELLOW}⚠ Spark Master UI not accessible${NC}"
    WARNINGS=$((WARNINGS + 1))
fi

# Check if training results exist
if [ -f "processor/training_results.json" ]; then
    echo -e "${GREEN}✓ Training results file exists${NC}"
    PASSED=$((PASSED + 1))
    
    # Check model metrics
    AUC=$(grep -oP '"auc_roc":\s*\K[0-9.]+' processor/training_results.json | head -1)
    if [ ! -z "$AUC" ]; then
        echo -e "${GREEN}  → Model AUC-ROC: $AUC${NC}"
    fi
else
    echo -e "${YELLOW}⚠ Training results file missing${NC}"
    echo -e "${YELLOW}  → Model may not be trained yet${NC}"
    WARNINGS=$((WARNINGS + 1))
fi

echo ""

# =============================================================================
# 5. DASHBOARD
# =============================================================================
echo -e "${YELLOW}[5/8] Checking Dashboard...${NC}"

# Check Dashboard accessibility
if curl -s -o /dev/null -w "%{http_code}" http://localhost:8501 | grep -q "200"; then
    echo -e "${GREEN}✓ Dashboard is accessible (port 8501)${NC}"
    PASSED=$((PASSED + 1))
else
    echo -e "${RED}✗ Dashboard is NOT accessible${NC}"
    FAILED=$((FAILED + 1))
fi

# Check Dashboard logs for errors
DASHBOARD_ERRORS=$(docker logs dashboard-fraud 2>&1 | grep -i "error" | wc -l)
if [ $DASHBOARD_ERRORS -eq 0 ]; then
    echo -e "${GREEN}✓ No errors in dashboard logs${NC}"
    PASSED=$((PASSED + 1))
else
    echo -e "${YELLOW}⚠ $DASHBOARD_ERRORS error(s) in dashboard logs${NC}"
    WARNINGS=$((WARNINGS + 1))
fi

echo ""

# =============================================================================
# 6. PRODUCER
# =============================================================================
echo -e "${YELLOW}[6/8] Checking Producer...${NC}"

# Check if producer is sending data
PRODUCER_LOGS=$(docker logs --tail 20 producer-fraud 2>&1)
if echo "$PRODUCER_LOGS" | grep -q "Sent"; then
    echo -e "${GREEN}✓ Producer is sending transactions${NC}"
    PASSED=$((PASSED + 1))
else
    echo -e "${YELLOW}⚠ Producer may not be active${NC}"
    WARNINGS=$((WARNINGS + 1))
fi

echo ""

# =============================================================================
# 7. DATA FILES
# =============================================================================
echo -e "${YELLOW}[7/8] Checking Data Files...${NC}"

# Check if dataset exists
if [ -f "data/creditcard.csv" ]; then
    FILE_SIZE=$(wc -l < data/creditcard.csv)
    echo -e "${GREEN}✓ Dataset found ($FILE_SIZE lines)${NC}"
    PASSED=$((PASSED + 1))
else
    echo -e "${RED}✗ Dataset not found at data/creditcard.csv${NC}"
    FAILED=$((FAILED + 1))
fi

# Check processor scripts
SCRIPTS=("01_data_exploration.py" "02_feature_engineering.py" "03_model_training.py" "04_model_comparison.py" "05_streaming_prediction.py")
for script in "${SCRIPTS[@]}"; do
    if [ -f "processor/$script" ]; then
        echo -e "${GREEN}✓ processor/$script exists${NC}"
        PASSED=$((PASSED + 1))
    else
        echo -e "${RED}✗ processor/$script missing${NC}"
        FAILED=$((FAILED + 1))
    fi
done

echo ""

# =============================================================================
# 8. PRESENTATION READINESS
# =============================================================================
echo -e "${YELLOW}[8/8] Checking Presentation Readiness...${NC}"

# Check demo scripts
DEMO_SCRIPTS=("run_ingestion_demo.sh" "start_services.sh" "run_streaming.sh")
for script in "${DEMO_SCRIPTS[@]}"; do
    if [ -f "scripts/$script" ] && [ -x "scripts/$script" ]; then
        echo -e "${GREEN}✓ scripts/$script is executable${NC}"
        PASSED=$((PASSED + 1))
    else
        echo -e "${YELLOW}⚠ scripts/$script may not be executable${NC}"
        WARNINGS=$((WARNINGS + 1))
    fi
done

# Check documentation
DOCS=("README.md" "DEMO_COMMANDS.md" "FINAL_CHECKLIST.md")
for doc in "${DOCS[@]}"; do
    if [ -f "$doc" ]; then
        echo -e "${GREEN}✓ $doc exists${NC}"
        PASSED=$((PASSED + 1))
    else
        echo -e "${YELLOW}⚠ $doc missing${NC}"
        WARNINGS=$((WARNINGS + 1))
    fi
done

echo ""
echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}   FINAL REPORT${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
echo ""
echo -e "${GREEN}✓ Passed: $PASSED${NC}"
echo -e "${YELLOW}⚠ Warnings: $WARNINGS${NC}"
echo -e "${RED}✗ Failed: $FAILED${NC}"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}═══════════════════════════════════════════════════════════════${NC}"
    echo -e "${GREEN}   ✓ SYSTEM IS READY FOR PRESENTATION${NC}"
    echo -e "${GREEN}═══════════════════════════════════════════════════════════════${NC}"
    echo ""
    echo -e "${BLUE}Quick Demo Commands:${NC}"
    echo -e "  1. Live Ingestion: ${YELLOW}./scripts/run_ingestion_demo.sh${NC}"
    echo -e "  2. Dashboard: ${YELLOW}http://localhost:8501${NC}"
    echo -e "  3. Kafka UI: ${YELLOW}http://localhost:8090${NC}"
    echo ""
    exit 0
else
    echo -e "${RED}═══════════════════════════════════════════════════════════════${NC}"
    echo -e "${RED}   ✗ SYSTEM HAS CRITICAL ISSUES - FIX BEFORE PRESENTING${NC}"
    echo -e "${RED}═══════════════════════════════════════════════════════════════${NC}"
    echo ""
    exit 1
fi
