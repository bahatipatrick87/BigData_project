# Technical Architecture Diagram (Lambda Architecture)

This document contains the high-fidelity technical architecture diagram for the Credit Card Fraud Detection system.

## 🖼️ Architecture Image
![Technical Architecture Diagram](docs/technical_architecture.png)

## 📋 Mermaid Diagram Source
You can use this code in [Mermaid Live Editor](https://mermaid.live/) to edit the diagram further:

```mermaid
graph TD
    %% Dataset
    CSV["creditcard.csv (284k records)"]
    
    %% Hadoop/MapReduce Flow
    subgraph Hadoop_Flow ["Batch Layer (Hadoop / MapReduce)"]
        Mapper["python mapper.py"]
        Sort["sort"]
        Reducer["python reducer.py"]
    end
    
    %% Kafka Flow
    subgraph Kafka_Flow ["Ingestion (Apache Kafka)"]
        Producer["Python Producer"]
        Topic_Trans["Topic: 'transactions'"]
        Topic_Alerts["Topic: 'fraud-alerts'"]
    end
    
    %% Spark Flow
    subgraph Spark_Flow ["Speed & Processing (Apache Spark)"]
        Spark_Batch["Spark Batch (Training)"]
        Spark_Stream["Spark Streaming (Detection)"]
        Model_HDFS[("HDFS /fraud/models")]
    end
    
    %% Dashboard
    Dashboard["Streamlit Dashboard"]
    
    %% Connections
    CSV --> Producer
    CSV --> Mapper
    CSV --> Spark_Batch
    
    Mapper --> Sort --> Reducer
    
    Producer --> Topic_Trans
    
    Spark_Batch -->|1. Trains Model| Model_HDFS
    
    Topic_Trans -->|2. Ingests| Spark_Stream
    Model_HDFS -->|3. Loads Model| Spark_Stream
    
    Spark_Stream -->|4. Detects Fraud| Topic_Alerts
    
    Topic_Alerts --> Dashboard
```
