"""
Configuration file for Fraud Detection System
Centralized configuration for all components
"""

import os

# Kafka Configuration
KAFKA_BROKER = os.environ.get('KAFKA_BROKER', 'localhost:9092')
KAFKA_BROKER_INTERNAL = os.environ.get('KAFKA_BROKER_INTERNAL', 'kafka:29092')
KAFKA_TOPIC_TRANSACTIONS = os.environ.get('KAFKA_TOPIC_TRANSACTIONS', 'transactions')
KAFKA_TOPIC_ALERTS = os.environ.get('KAFKA_TOPIC_ALERTS', 'fraud-alerts')

# HDFS Configuration
HDFS_NAMENODE = os.environ.get('HDFS_NAMENODE', 'hdfs://namenode:9000')
HDFS_MODELS_PATH = f"{HDFS_NAMENODE}/fraud/models"
HDFS_ARCHIVE_PATH = f"{HDFS_NAMENODE}/fraud/archive"
HDFS_CHECKPOINT_PATH = f"{HDFS_NAMENODE}/fraud/checkpoints"

# Spark Configuration
SPARK_VERSION = "3.3.0"
SPARK_SCALA_VERSION = "2.12"
SPARK_KAFKA_PACKAGE = f"org.apache.spark:spark-sql-kafka-0-10_{SPARK_SCALA_VERSION}:{SPARK_VERSION}"

# Model Configuration
MODEL_PATHS = [
    f"{HDFS_MODELS_PATH}/logistic_regression_model",
    f"{HDFS_MODELS_PATH}/random_forest_model",
    f"{HDFS_MODELS_PATH}/lr_model",  # Legacy
    f"{HDFS_MODELS_PATH}/rf_model"   # Legacy
]

# Data Configuration
DATA_FILE = os.environ.get('DATA_FILE', '/data/creditcard.csv')
DATA_FILE_LOCAL = os.environ.get('DATA_FILE_LOCAL', '../data/creditcard.csv')

# Producer Configuration
PRODUCER_RETRY_MAX = int(os.environ.get('PRODUCER_RETRY_MAX', '10'))
PRODUCER_RETRY_DELAY = int(os.environ.get('PRODUCER_RETRY_DELAY', '5'))
PRODUCER_BATCH_SIZE = int(os.environ.get('PRODUCER_BATCH_SIZE', '100'))

# Dashboard Configuration
DASHBOARD_PORT = int(os.environ.get('DASHBOARD_PORT', '8501'))
DASHBOARD_REFRESH_INTERVAL = int(os.environ.get('DASHBOARD_REFRESH_INTERVAL', '2'))

# Streaming Configuration
STREAM_CHECKPOINT_LOCATION = f"{HDFS_CHECKPOINT_PATH}/streaming_job"
STREAM_PROCESSING_INTERVAL = os.environ.get('STREAM_PROCESSING_INTERVAL', '5 seconds')

# Logging Configuration
LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')

# Print configuration (for debugging)
def print_config():
    """Print current configuration"""
    print("=" * 60)
    print("Fraud Detection System Configuration")
    print("=" * 60)
    print(f"Kafka Broker: {KAFKA_BROKER}")
    print(f"Kafka Broker (Internal): {KAFKA_BROKER_INTERNAL}")
    print(f"Kafka Topic (Transactions): {KAFKA_TOPIC_TRANSACTIONS}")
    print(f"Kafka Topic (Alerts): {KAFKA_TOPIC_ALERTS}")
    print(f"HDFS Namenode: {HDFS_NAMENODE}")
    print(f"HDFS Models Path: {HDFS_MODELS_PATH}")
    print(f"Spark Version: {SPARK_VERSION}")
    print(f"Spark Kafka Package: {SPARK_KAFKA_PACKAGE}")
    print("=" * 60)

if __name__ == "__main__":
    print_config()






