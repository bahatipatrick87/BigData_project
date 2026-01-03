#!/bin/bash
echo "🚀 Deploying Fraud Detection System..."
docker-compose down
docker-compose up -d --build
echo "✅ Deployment Complete. Use './scripts/start_services.sh' to initialize components."
