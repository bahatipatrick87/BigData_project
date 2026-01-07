# Hadoop MapReduce for Fraud Analysis

This module performs a simple batch analysis of the dataset using result MapReduce paradigm.

## Files
*   `mapper.py`: Extracts `Class` and `Amount` from transactions.
*   `reducer.py`: Aggregates the total count and average amount per class.

## Usage
### Local Test
```bash
./run_mapreduce.sh
```

### Hadoop Cluster
Upload files and run via `hadoop-streaming.jar`.
