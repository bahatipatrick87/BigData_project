#!/bin/bash

# Fraud Detection Model Training - Run Script
# This script runs the enhanced model training inside the Spark container

echo "=========================================="
echo "Starting Fraud Detection Training"
echo "=========================================="
echo ""

# 1. Ensure the Spark container is running
if ! docker ps | grep -q "jupyter-spark"; then
    echo "❌ Error: jupyter-spark container is not running."
    echo "Please start services first: ./scripts/run_project.sh"
    exit 1
fi

# 2. Run the specialized training script
# Note: Using spark-submit ensures it runs in the proper cluster environment
docker exec -it jupyter-spark spark-submit work/03_model_training.py

echo ""
echo "=========================================="
echo "Training job completed"
echo "Check training_results.json for details"
echo "=========================================="
