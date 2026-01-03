# Common Configuration for Spark Jobs

APP_NAME = "FraudDetection"
MASTER = "local[*]" # or spark://...

# Paths
DATA_PATH = "data/raw/creditcard.csv"
HDFS_BASE = "hdfs://namenode:9000"
HDFS_MODEL_PATH = f"{HDFS_BASE}/fraud/models"
HDFS_CHECKPOINT = f"{HDFS_BASE}/fraud/checkpoints"

# Kafka
KAFKA_BOOTSTRAP = "kafka:29092"
TOPIC_INPUT = "transactions"
TOPIC_OUTPUT = "fraud-alerts"

# Model Params
TEST_SIZE = 0.2
SEED = 42
