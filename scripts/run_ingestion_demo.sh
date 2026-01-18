#!/bin/bash

# Configuration
PROJECT_ROOT="/Users/bahatipatrick/big_data"
VENV_PATH="$PROJECT_ROOT/.venv"
DEMO_SCRIPT="processor/demonstrate_ingestion.py"

# Colors for presentation-ready output
CYAN='\033[0;36m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${CYAN}============================================================${NC}"
echo -e "${CYAN}       KAFKA INGESTION LIVE MONITORING${NC}"
echo -e "${CYAN}============================================================${NC}"

# 1. Check if virtual environment exists
if [ ! -d "$VENV_PATH" ]; then
    echo -e "${YELLOW}⚠️  Virtual environment not found at $VENV_PATH.${NC}"
    echo "Attempting to run with system python3..."
    python3 "$PROJECT_ROOT/$DEMO_SCRIPT"
else
    # 2. Activate and Run
    echo -e "${GREEN}✓ Activating virtual environment...${NC}"
    source "$VENV_PATH/bin/activate"
    
    echo -e "${GREEN}✓ Launching Ingestion Demo...${NC}"
    echo -e "${YELLOW}Tip: Press Ctrl+C to stop the monitoring.${NC}"
    echo "------------------------------------------------------------"
    
    python3 "$PROJECT_ROOT/$DEMO_SCRIPT"
fi
