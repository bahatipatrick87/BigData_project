# Project Architecture & Data Flow

![Architecture Diagram](docs/architecture_diagram.png)

## The "Fraud Police" System Concept


Imagine you are running a **Credit Card Bank**. You want to catch thieves **instantly** when they swipe a card.

This project builds that system. Here is the role of each piece:

## 1. The "Card Reader" (Producer)
**File**: `producer/producer.py`
- **Analogy**: This is the credit card machine at a shop.
- **What it does**: It reads your list of transactions (`creditcard.csv`) and "swipes" them one by one.
- **Visual**: It sends data into the system. You can see it in `docker logs -f producer-fraud`.

## 2. The "Conveyor Belt" (Kafka)
**Service**: Keep-Alive System
- **Analogy**: A high-speed conveyor belt.
- **What it does**: It takes the "swipes" from the Card Reader and holds them so the police can look at them. It ensures no data is lost even if the police are slow.

## 3. The "Brain" (Spark Train)
**File**: `processor/train_model.py`
- **Analogy**: The Police Academy.
- **What it does**: It looks at *old* crimes (historical data) and learns patterns (e.g., "Thieves usually spend $10,000 at 3 AM"). It writes a "Rulebook" (the Model) and saves it to the Library (Hadoop).

## 4. The "Patrol Officer" (Spark Streaming)
**File**: `processor/fraud_detection_stream.py`
- **Analogy**: A cop standing by the conveyor belt.
- **What it does**: It reads the "Rulebook" (Model) from the Library. It looks at every *new* transaction on the conveyor belt. If it matches a crime pattern, it blows a whistle (sends an ALERT).

## 5. The "TV News" (Dashboard)
**File**: `dashboard/app.py`
- **Analogy**: The news channel or security screen.
- **What it does**: It listens for the whistles (Alerts) and shows a red bar on the screen immediately.

---

# How to "Play" with it

You are the **Chief of Police**. Here are your 3 buttons:

### Button 1: Start the City (Infrastructure)
```bash
docker-compose up -d --build
```
*(This builds the bank, the roads, the library... takes a minute)*

### Button 2: Send the Recruits to Academy (Train the Model)
**You must do this once** so the cops know what to look for.
```bash
docker exec -it jupyter-spark spark-submit work/train_model.py
```
*(Watch the output. It will say "Best Model Saved" at the end)*

### Button 3: Start the Patrol (Detect Fraud)
**This runs forever**, watching for crimes.
```bash
docker exec -it jupyter-spark spark-submit --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.3.0 work/fraud_detection_stream.py
```
*(Leave this terminal open. It is working)*

### Finally: Watch the News
Open **[http://localhost:8501](http://localhost:8501)**.
You will see the red bars go up as the Patrol Officer finds crimes.

---

# 🎓 Professor's Technical Summary

This project implements a **Lambda Architecture** for high-volume, real-time data processing.

### 1. Data Ingestion (Apache Kafka)
Kafka serves as a distributed messaging queue. It decouples the data source (Producer) from the processing engine (Spark), ensuring high throughput and fault tolerance.

### 2. Stream Processing (Apache Spark Streaming)
Spark Streaming ingests transactions in micro-batches. It performs real-time inference using a pre-trained machine learning model, achieving low-latency fraud detection.

### 3. Batch Layer & Storage (Apache Hadoop HDFS)
HDFS provides a reliable, distributed file system. 
- **Model Storage**: Trained models are persisted in HDFS for versioning and scale.
- **Data Archive**: All streaming records are archived to HDFS, enabling future batch analysis and model re-training.

### 4. Distributed Computation (MapReduce)
For heavy historical analysis (e.g., calculating annual fraud trends across millions of records), the system supports traditional MapReduce jobs that run directly on the HDFS data nodes.

