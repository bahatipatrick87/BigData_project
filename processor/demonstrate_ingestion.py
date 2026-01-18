import json
from kafka import KafkaConsumer
import datetime

# Configuration
KAFKA_TOPIC = "transactions"
KAFKA_BROKER = "localhost:9093"  # External port mapped in docker-compose

print("="*60)
print("       KAFKA DATA INGESTION DEMO")
print("============================================================")
print(f"Connecting to Kafka at {KAFKA_BROKER}...")
print(f"Listening to topic: '{KAFKA_TOPIC}'")
print("\nWaiting for transactions (Run the producer to see data!)...")
print("-" * 60)

try:
    consumer = KafkaConsumer(
        KAFKA_TOPIC,
        bootstrap_servers=KAFKA_BROKER,
        value_deserializer=lambda m: json.loads(m.decode('utf-8')),
        auto_offset_reset='latest'  # Start from new messages
    )

    for message in consumer:
        data = message.value
        # Vivid Output
        time_str = datetime.datetime.fromtimestamp(data['time']).strftime('%H:%M:%S')
        amount = data['amount']
        
        # Color coding (simulation)
        prefix = "🟢 NEW TRANSACTION"
        if amount > 1000:
            prefix = "🟡 LARGE TRANSACTION"
            
        print(f"[{time_str}] {prefix}: ID={data['transaction_id'][:8]}... | Amount=${amount:.2f}")

except KeyboardInterrupt:
    print("\n\nStopped.")
except Exception as e:
    print(f"\nError: {e}")
    print("Ensure you are running this from outside Docker (host machine) and Kafka is exposed on port 9093.")
