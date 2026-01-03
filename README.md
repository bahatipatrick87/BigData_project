# Real-Time Credit Card Fraud Detection System

**A Complete End-to-End Big Data Application**

## 📖 Project Explanation
This system detects credit card fraud in real-time. It uses a "Lambda Architecture" style pipeline:
1.  **Data Source**: `creditcard.csv` (284k transactions). A Python **Producer** simulates real-time transactions by sending them to **Kafka**.
2.  **Streaming & Storage**: **Kafka** acts as the high-speed buffer. **Hadoop (HDFS)** provides reliable long-term storage.
3.  **Machine Learning**:
    -   **Batch Training**: A Spark script (`train_model.py`) reads historical data, trains **Random Forest** vs **Logistic Regression**, compares them, and saves the best model to HDFS.
    -   **Real-Time Detection**: A Spark Streaming script (`fraud_detection_stream.py`) loads the saved model, predicts fraud on live transactions, and sends alerts back to Kafka.
4.  **Visualization**: A **Streamlit Dashboard** consumes alerts and shows a live graph of fraud activity.

---

## 🏗️ Orchestration vs. Execution

This project separates **Infrastructure** from **Analysis**:

1.  **Infrastructure Orchestration (`docker-compose`)**: 
    - Managed by `docker-compose.yml`.
    - These are the permanent services (Hadoop, Kafka, Spark Master) that run in the background.
    - They are like the "Factory Building" and "Machinery".

2.  **Job Execution (`spark-submit`)**: 
    - These are the specific scripts you run (`train_model.py`, `fraud_detection_stream.py`).
    - They run *on* the infrastructure to perform a specific task.
    - They are like the "Factory Workers" or "Specific Production Runs".
    - **Note**: `./run_streaming.sh` is a helper shortcut for the long `spark-submit` command.

---

---

## 🚀 Quick Start

### Automated Startup (Recommended)
```bash
./start_system.sh
```
This script will:
- Start all Docker containers
- Wait for services to initialize
- Create necessary Kafka topics and HDFS directories
- Verify all services are running

### Manual Startup

#### 1. Start All Services
```bash
docker-compose up -d --build
```
*Wait 30-60 seconds for everything to initialize.*

#### 2. Verify Services
Run the integration test:
```bash
./test_integration.sh
```

Or check individual services:
```bash
# Check Kafka
docker exec kafka-fraud kafka-broker-api-versions --bootstrap-server localhost:9092

# Check HDFS
docker exec namenode hdfs dfsadmin -report

# Check Producer
docker logs -f producer-fraud
```

#### 3. Train the Model (Required First Step)
Run this command to train the model:
```bash
docker exec -it jupyter-spark spark-submit work/train_model_enhanced.py
```
**What happens:** 
- Reads `creditcard.csv` (284k transactions)
- Trains Random Forest and Logistic Regression models
- Compares models and selects the best one
- Saves the best model to HDFS
- Generates training results and confusion matrix

#### 4. Start Real-Time Detection
Run the streaming job:
```bash
./run_streaming.sh
```
Or manually:
```bash
docker exec -it jupyter-spark spark-submit \
  --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0 \
  work/fraud_detection_stream.py
```
**What happens:**
- Loads the trained model from HDFS
- Consumes transactions from Kafka topic `transactions`
- Predicts fraud in real-time
- Sends fraud alerts to Kafka topic `fraud-alerts`
- Archives all transactions to HDFS

#### 5. View Dashboard
Open your browser to: **[http://localhost:8501](http://localhost:8501)**

The dashboard will:
- Display real-time fraud alerts
- Show fraud statistics and metrics
- Visualize transaction distribution
- Display model performance metrics

---

## 📂 Project Structure

```
big_data/
├── data/                          # Data files
│   └── creditcard.csv            # Credit card transaction data
├── producer/                      # Kafka Producer
│   ├── producer.py               # Transaction producer with error handling
│   ├── Dockerfile
│   └── requirements.txt
├── processor/                     # Spark Processing
│   ├── train_model_enhanced.py   # Model training (recommended)
│   ├── train_model.py            # Basic model training
│   ├── fraud_detection_stream.py # Real-time fraud detection
│   └── mapreduce/                # MapReduce examples
│       ├── mapper.py
│       └── reducer.py
├── dashboard/                     # Streamlit Dashboard
│   ├── app.py                    # Real-time visualization
│   ├── Dockerfile
│   └── requirements.txt
├── docker-compose.yml            # Container orchestration
├── config.py                     # Centralized configuration
├── start_system.sh               # Automated startup script
├── test_integration.sh           # Integration test script
├── run_streaming.sh              # Streaming job helper
└── README.md                     # This file
```

## 🛠️ Technologies Used

- **Apache Kafka**: Real-time message streaming
- **Apache Hadoop (HDFS)**: Distributed file storage
- **Apache Spark**: Batch processing and real-time streaming
- **Spark MLlib**: Machine learning (Random Forest, Logistic Regression)
- **Streamlit**: Real-time dashboard visualization
- **Docker & Docker Compose**: Containerization and orchestration

## 🔧 Configuration

The system uses centralized configuration in `config.py`. Key settings:
- Kafka broker addresses
- HDFS paths
- Spark versions and packages
- Model paths

You can override defaults using environment variables.

## ⚠️ Troubleshooting

### Common Issues

1. **"No Model Found" Error**
   - **Solution**: Train the model first: `docker exec -it jupyter-spark spark-submit work/train_model_enhanced.py`

2. **Kafka Connection Failed**
   - **Solution**: Wait for Kafka to be ready: `docker logs kafka-fraud`
   - Check health: `docker exec kafka-fraud kafka-broker-api-versions --bootstrap-server localhost:9092`

3. **HDFS Not Accessible**
   - **Solution**: Wait for HDFS: `docker exec namenode hdfs dfsadmin -report`
   - Create directories: `docker exec namenode hdfs dfs -mkdir -p /fraud/models /fraud/archive /fraud/checkpoints`

4. **Dashboard Not Loading**
   - **Solution**: Check if running: `docker ps | grep dashboard`
   - Check logs: `docker logs dashboard-fraud`
   - Restart: `docker-compose restart dashboard`

5. **Streaming Job Fails**
   - **Solution**: Clear checkpoints: `docker exec namenode hdfs dfs -rm -r /fraud/checkpoints`
   - Restart streaming job

### Debug Commands

```bash
# View all container logs
docker-compose logs -f

# Check Kafka topics
docker exec kafka-fraud kafka-topics --bootstrap-server localhost:9092 --list

# Check HDFS contents
docker exec namenode hdfs dfs -ls -R /fraud

# View Spark UI
# Open browser: http://localhost:8080 (Spark Master)
#              http://localhost:4040 (Spark Application)

# View HDFS UI
# Open browser: http://localhost:9870 (NameNode)
```

## 🧪 Testing

Run the integration test suite:
```bash
./test_integration.sh
```

This will verify:
- All Docker containers are running
- Kafka connectivity and topics
- HDFS connectivity
- Data files availability
- Model existence
- Service health

## 📊 Monitoring

### Service URLs
- **Dashboard**: http://localhost:8501
- **Spark Master UI**: http://localhost:8080
- **Spark Application UI**: http://localhost:4040 (when streaming job is running)
- **HDFS NameNode UI**: http://localhost:9870
- **YARN Resource Manager**: http://localhost:8088

### Logs
```bash
# Producer logs
docker logs -f producer-fraud

# Dashboard logs
docker logs -f dashboard-fraud

# Kafka logs
docker logs -f kafka-fraud

# Spark logs (from jupyter-spark container)
docker logs -f jupyter-spark
```

## 🚀 Performance Notes

- The producer sends transactions at a controlled rate for visualization
- Streaming job processes in micro-batches
- All transactions are archived to HDFS for batch analysis
- Model training typically takes 5-10 minutes on the dataset
