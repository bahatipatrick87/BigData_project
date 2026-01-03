import pandas as pd
import json
import time
import os
import random
from kafka import KafkaProducer
from datetime import datetime

# Configuration
KAFKA_BROKER = os.environ.get('KAFKA_BROKER', 'localhost:9092')
TOPIC = 'transactions'
DATA_FILE = '/data/creditcard.csv'

print("🚀 Starting DEMO Producer (Classy Mode)...")
print("   > This script prioritizes FRAUD to show off the dashboard.")

# Wait for Kafka
producer = None
while producer is None:
    try:
        producer = KafkaProducer(
            bootstrap_servers=[KAFKA_BROKER],
            value_serializer=lambda v: json.dumps(v).encode('utf-8')
        )
        print("   ✅ Connected to Kafka.")
    except Exception as e:
        print("   ⏳ Waiting for Kafka...")
        time.sleep(2)

# Load Data
if not os.path.exists(DATA_FILE):
    print("   ❌ Data file not found!")
    exit(1)

df = pd.read_csv(DATA_FILE)
# Separate Fraud and Normal
df_fraud = df[df['Class'] == 1]
df_normal = df[df['Class'] == 0]

print(f"   📊 Loaded {len(df_fraud)} fraud records and {len(df_normal)} normal records.")
print("   🔥 Sending data now! Watch your dashboard.")

while True:
    # DEMO LOGIC: Send 1 Fraud for every 5 Normal to make it frequent but realistic
    
    # 1. Send Normal Batch
    for _ in range(5):
        row = df_normal.sample(1).iloc[0]
        transaction = {
            'transaction_id': f"TXN-NORM-{random.randint(10000,99999)}",
            'time': float(row['Time']),
            'amount': float(row['Amount']),
            'features': row.iloc[1:29].tolist(), # V1 to V28
            'class': 0,
            'timestamp': datetime.now().isoformat()
        }
        producer.send(TOPIC, value=transaction)
        print(f"   🟢 Sent Normal: ${transaction['amount']:.2f}")
        time.sleep(0.2)

    # 2. Send FRAUD
    row = df_fraud.sample(1).iloc[0]
    transaction = {
        'transaction_id': f"TXN-FRAUD-{random.randint(10000,99999)}",
        'time': float(row['Time']),
        'amount': float(row['Amount']),
        'features': row.iloc[1:29].tolist(),
        'class': 1,
        'timestamp': datetime.now().isoformat()
    }
    producer.send(TOPIC, value=transaction)
    print(f"   🔥 Sent FRAUD: ${transaction['amount']:.2f}")
    time.sleep(1) # Pause to let them see it on dashboard

    producer.flush()
