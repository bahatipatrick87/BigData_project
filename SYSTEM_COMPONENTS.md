# 🏗️ Fraud Detection System: Component Summary

This document provides a breakdown of the infrastructure components and their roles within the real-time fraud detection pipeline.

## 📡 Kafka Infrastructure
| Component | Type | Count | Container Name | Role |
| :--- | :--- | :--- | :--- | :--- |
| **Kafka Broker** | Infrastructure | **1** | `kafka-fraud` | The central hub (Post Office) that stores and moves all messages. |
| **Zookeeper** | Infrastructure | **1** | `zookeeper-fraud` | Manages the Kafka cluster state and synchronization. |

## 🔄 Data Movement (Producers & Consumers)
| Component | Type | Count | Connection | Role |
| :--- | :--- | :--- | :--- | :--- |
| **Transaction App** | **Producer** | **1** | `transactions` topic | Simulates real-world credit card swipes from the CSV dataset. |
| **Spark Streaming** | **Consumer** | **1** | `transactions` topic | Reads raw data, performs AI inference, and detects fraud. |
| **Spark Streaming** | **Producer** | **1** | `fraud-alerts` topic | Sends detected fraud alerts back to Kafka for the dashboard. |
| **Dashboard** | **Consumer** | **1** | `fraud-alerts` topic | Listens for alerts and visualizes them on the live web UI. |

## 📊 Topic Inventory
1.  **`transactions`**: The input stream of all processed card swipes.
2.  **`fraud-alerts`**: The output stream of flagged suspicious activities.
3.  **`__consumer_offsets`**: A hidden Kafka internal topic that acts as a "bookmark" for all consumers.

## 🎓 Scalability Notes for Presentation
*   **Horizontal Scaling**: We can add more Kafka Brokers to the cluster to handle petabytes of data throughput.
*   **Partitioning**: Topics can be split into multiple partitions to allow multiple Spark Workers to process data in parallel.
*   **Fault Tolerance**: If a consumer crashes, it uses the `__consumer_offsets` topic to resume from exactly where it left off, ensuring "at-least-once" delivery semantics.
