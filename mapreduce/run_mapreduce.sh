#!/bin/bash
# Local testing script for MapReduce
BASE_DIR="$(cd "$(dirname "$0")" && pwd)"
cat "$BASE_DIR/../data/creditcard.csv" | python3 "$BASE_DIR/mapper.py" | sort | python3 "$BASE_DIR/reducer.py"

cat data/creditcard.csv | python3 mapreduce/mapper.py | sort | python3 mapreduce/reducer.py
bash mapreduce/run_mapreduce.sh