import json
import os
import time
from kafka import KafkaConsumer
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - [NOTIFICATION] - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

KAFKA_BROKER = os.environ.get('KAFKA_BROKER', 'kafka:29092')
TOPIC = 'fraud-alerts'
THRESHOLD_AMOUNT = 1000.0

def start_notification_service():
    logger.info(f"Starting Notification Service...")
    logger.info(f"Listening to topic: {TOPIC}")
    logger.info(f"Alert Threshold: ${THRESHOLD_AMOUNT}")

    consumer = None
    while not consumer:
        try:
            consumer = KafkaConsumer(
                TOPIC,
                bootstrap_servers=[KAFKA_BROKER],
                value_deserializer=lambda m: json.loads(m.decode('utf-8')),
                auto_offset_reset='latest',
                group_id='notification-service'
            )
            logger.info("Successfully connected to Kafka!")
        except Exception as e:
            logger.error(f"Failed to connect to Kafka ({e}). Retrying in 5s...")
            time.sleep(5)

    try:
        for message in consumer:
            alert = message.value
            transaction_id = alert.get('transaction_id', 'Unknown')
            amount = float(alert.get('amount', 0))
            fraud_prob = alert.get('fraud_probability', 0)

            # Check logic
            if amount > THRESHOLD_AMOUNT:
                # Simulate sending an alert
                send_alert(transaction_id, amount, fraud_prob)
            
            # Log all frauds anyway
            logger.info(f"Processed alert for Txn {transaction_id}: ${amount:.2f}")

    except KeyboardInterrupt:
        logger.info("Stopping Notification Service...")
    except Exception as e:
        logger.error(f"Error in main loop: {e}")
    finally:
        if consumer:
            consumer.close()

def send_alert(txn_id, amount, prob):
    """
    Simulate sending an alerting (SMS/Email)
    """
    msg = (
        f"🚨 HIGH VALUE FRAUD DETECTED! 🚨\n"
        f"--------------------------------\n"
        f"Transaction ID: {txn_id}\n"
        f"Amount: ${amount:,.2f}\n"
        f"Probability: {prob:.2%}\n"
        f"Action: IMMEDIATE REVIEW REQUIRED\n"
        f"Notification sent to: admin@bank.com\n"
        f"--------------------------------"
    )
    # Highlight in logs
    print("\n" + msg + "\n")
    logger.warning(f"SENT NOTIFICATION for Txn {txn_id}")

if __name__ == "__main__":
    start_notification_service()
