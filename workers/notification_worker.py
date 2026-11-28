import json
import logging
import time
import pika

from app.config import NOTIFICATION_QUEUE, RABBITMQ_URL

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("notification-worker")

def deliver_notification(payload: dict):
    """Demo provider adapter. Replace with a real email/SMS/push integration."""
    logger.info(
        "Simulated delivery id=%s channel=%s recipient=%s subject=%s",
        payload.get("notification_id"),
        payload.get("channel"),
        payload.get("recipient"),
        payload.get("subject", ""),
    )

def main():
    connection = pika.BlockingConnection(pika.URLParameters(RABBITMQ_URL))
    channel = connection.channel()
    channel.queue_declare(queue=NOTIFICATION_QUEUE, durable=True)
    channel.basic_qos(prefetch_count=10)

    def on_message(ch, method, properties, body):
        try:
            payload = json.loads(body.decode("utf-8"))
            deliver_notification(payload)
            ch.basic_ack(delivery_tag=method.delivery_tag)
        except Exception:
            logger.exception("Notification processing failed")
            # Learning version: requeue. Production needs bounded retries + DLQ.
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)
            time.sleep(1)

    channel.basic_consume(queue=NOTIFICATION_QUEUE, on_message_callback=on_message, auto_ack=False)
    logger.info("Waiting for notifications on queue '%s'...", NOTIFICATION_QUEUE)
    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        channel.stop_consuming()
    finally:
        connection.close()

if __name__ == "__main__":
    main()
