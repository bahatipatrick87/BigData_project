#!/bin/bash
echo "🩺 Checking System Health..."
docker ps --format "table {{.Names}}\t{{.Status}}"
echo "--------------------------------"
echo "Checking Ports..."
nc -z localhost 8080 && echo "Spark Master: OK" || echo "Spark Master: DOWN"
nc -z localhost 8501 && echo "Dashboard: OK" || echo "Dashboard: DOWN"
