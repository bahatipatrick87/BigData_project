# 📡 API Documentation

## 1. Producer API
The Producer is a standalone Python script, but conceptually it exposes an ingestion point.

*   **Input**: JSON Transaction Object
    ```json
    {
      "Time": 80422,
      "Amount": 19.99,
      "V1": -1.3,
      ...
      "V28": 0.02
    }
    ```
*   **Output**: Kafka Topic `transactions`

## 2. Spark Streaming Job
*   **Source**: Kafka `transactions`
*   **Sink 1**: Kafka `fraud-alerts` (JSON)
*   **Sink 2**: HDFS `/fraud/archive` (Parquet)

## 3. Dashboard Metrics
The Dashboard consumes `fraud-alerts` and calculates:
*   `Fraud Count`: Count of alerts in window.
*   `Total Amount`: Sum of `Amount` in window.
*   `Recent Alerts`: List of last 10 payloads.
