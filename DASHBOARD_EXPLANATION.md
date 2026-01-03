# 📊 Dashboard & Live Fraud Alerts: Presentation Guide

This document provides a detailed explanation of the Fraud Detection Dashboard elements to help you explain the system's impact and technical logic to your professor.

---

## 🔝 1. Core Financial & Operational Metrics
These metrics provide an immediate executive summary of the project's performance.

*   **Total Frauds**: The count of transactions identified as fraudulent by the Spark Streaming engine and sent to the `fraud-alerts` Kafka topic.
*   **Fraud Amount**: The total "Value at Risk"—the cumulative sum of transaction amounts for every alert. This represents the direct financial savings of the system.
*   **Avg Fraud Amount**: (Total Amount ÷ Number of Frauds). This identifies the *attack profile* (e.g., many small "card testing" hits vs. a few large thefts).
*   **Detection Rate**: The ratio of fraud alerts to the total volume of processed transactions. 

---

## 🧠 2. Model Performance (Confusion Matrix)
This heatmap visualizes the **correctness** of the machine learning model (Logistic Regression).

*   **True Positives (TP)**: Bottom-Right. Correctly identified fraud.
*   **True Negatives (TN)**: Top-Left. Correctly identified normal transactions.
*   **False Positives (FP)**: Top-Right. Normal transactions wrongly flagged as fraud (impacts user experience).
*   **False Negatives (FN)**: Bottom-Left. Fraud missed by the model (direct loss).
*   **Key Insight**: We optimized for **AUC-ROC (0.9695)** to ensure the model balances catching fraud while minimizing "customer friction" from False Positives.

---

## 📈 3. Distribution Chart
This bar chart visualizes the **class imbalance** problem common in Big Data.

*   In credit card data, "Normal" transactions vastly outnumber "Fraud."
*   **Technical Defense**: Explain that because of this imbalance (only ~0.17% fraud), we cannot rely on simple Accuracy. Instead, we used **Precision-Recall metrics** to ensure the model is genuinely learning fraud patterns rather than just guessing "Normal" for everything.

---

## 🚨 4. Live Fraud Alerts Table
This is the **operational interface** for a "Fraud Analyst."

*   **Source**: Data is streamed from Kafka to Spark, scored by the model, and pushed back to a dedicated "Alerts" Kafka topic in milliseconds.
*   **Probability Score**: Each alert includes a confidence level (e.g., 99.85%). This allows the system to automate blocking for high-confidence scores while flagging lower-confidence scores for human review.

---

## 🧬 5. System Infrastructure (Sidebar)
*   Shows the "Health" of the **Lambda Architecture**.
*   **Speed Layer**: Kafka (Streaming)
*   **Batch Layer**: Hadoop/HDFS (Model Storage & Historical Data)
*   **Processing Layer**: Spark (Real-time scoring)

---
*Created for Professor Presentation - Fraud Detection Project*
