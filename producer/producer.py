import pandas as pd
import json
import time
import os
import sys
from kafka import KafkaProducer
from datetime import datetime

# Configuration
KAFKA_BROKER = os.environ.get('KAFKA_BROKER', 'localhost:9092')
TOPIC = 'transactions'
DATA_FILE = '/data/creditcard.csv'
MAX_RETRIES = 10
RETRY_DELAY = 5

print("=" * 60)
print("Starting Credit Card Transaction Producer")
print("=" * 60)
print(f"Kafka Broker: {KAFKA_BROKER}")
print(f"Topic: {TOPIC}")
print(f"Data File: {DATA_FILE}")
print("=" * 60)

# Wait for Kafka with retry logic
producer = None
retry_count = 0

while producer is None and retry_count < MAX_RETRIES:
    try:
        producer = KafkaProducer(
            bootstrap_servers=[KAFKA_BROKER],
            value_serializer=lambda v: json.dumps(v).encode('utf-8'),
            retries=3,
            acks='all',
            compression_type='gzip',
            request_timeout_ms=30000
        )
        # Test connection
        producer.send(TOPIC, value={'test': 'connection'})
        producer.flush(timeout=10)
        print(f"✓ Successfully connected to Kafka after {retry_count} retries")
        break
    except Exception as e:
        retry_count += 1
        print(f"✗ Connection error (attempt {retry_count}/{MAX_RETRIES}): {e}")
        if retry_count < MAX_RETRIES:
            print(f"  Retrying in {RETRY_DELAY} seconds...")
            time.sleep(RETRY_DELAY)

if producer is None:
    print("❌ Failed to connect to Kafka after maximum retries. Exiting.")
    sys.exit(1)

# Load Data
if not os.path.exists(DATA_FILE):
    print(f"❌ Data file not found: {DATA_FILE}")
    sys.exit(1)

try:
    print(f"Loading data from {DATA_FILE}...")
    df = pd.read_csv(DATA_FILE)
    print(f"✓ Loaded {len(df):,} records")
except Exception as e:
    print(f"❌ Error loading data file: {e}")
    sys.exit(1)

# Verify topic exists or create it (Kafka will auto-create if auto.create.topics.enable=true)
print(f"✓ Ready to stream transactions to topic '{TOPIC}'")

# Stream transactions
sent_count = 0
failed_count = 0
start_time = time.time()

try:
    for idx, row in df.iterrows():
        try:
            # Construct transaction message
            transaction = {
                'transaction_id': f"TXN{idx:08d}",
                'time': float(row['Time']),
                'amount': float(row['Amount']),
                'features': [
                    float(row[f'V{i}']) for i in range(1, 29)
                ],
                'class': int(row['Class']),
                'timestamp': datetime.now().isoformat()
            }
            
            # Send to Kafka
            future = producer.send(TOPIC, value=transaction)
            
            # Check for errors (non-blocking)
            try:
                record_metadata = future.get(timeout=1)
                sent_count += 1
            except Exception as e:
                failed_count += 1
                print(f"⚠ Warning: Failed to send transaction {idx}: {e}")
            
            # Progress updates and rate limiting
            if idx % 100 == 0:
                elapsed = time.time() - start_time
                rate = sent_count / elapsed if elapsed > 0 else 0
                print(f"Progress: {idx:,}/{len(df):,} | Sent: {sent_count:,} | Failed: {failed_count:,} | Rate: {rate:.1f} msg/s")
                time.sleep(0.5)  # Brief pause every 100 transactions
            elif idx % 10 == 0:
                time.sleep(0.01)  # Minor delay for smooth streaming
            else:
                time.sleep(0.001)  # Minimal delay
            
        except Exception as e:
            failed_count += 1
            print(f"⚠ Error processing transaction {idx}: {e}")
            continue
    
    # Flush remaining messages
    print("\nFlushing remaining messages...")
    producer.flush(timeout=30)
    
    # Final summary
    elapsed = time.time() - start_time
    print("\n" + "=" * 60)
    print("STREAMING COMPLETE")
    print("=" * 60)
    print(f"Total transactions processed: {len(df):,}")
    print(f"Successfully sent: {sent_count:,}")
    print(f"Failed: {failed_count:,}")
    print(f"Total time: {elapsed:.2f} seconds")
    print(f"Average rate: {sent_count/elapsed:.2f} messages/second")
    print("=" * 60)
    
except KeyboardInterrupt:
    print("\n\n⚠ Interrupted by user. Flushing messages...")
    producer.flush(timeout=10)
    print(f"Sent {sent_count:,} transactions before interruption")
except Exception as e:
    print(f"\n❌ Unexpected error during streaming: {e}")
    producer.flush(timeout=10)
finally:
    producer.close()
    print("✓ Producer closed")
