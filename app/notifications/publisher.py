import json
import uuid
import pika

from app.config import NOTIFICATION_QUEUE, RABBITMQ_URL

def publish_notification(payload: dict) -> str:
    """Publish a persistent message to a durable RabbitMQ queue."""
    message_id = str(uuid.uuid4())
    body = {**payload, "notification_id": message_id}
    connection = pika.BlockingConnection(pika.URLParameters(RABBITMQ_URL))
    try:
        channel = connection.channel()
        channel.queue_declare(queue=NOTIFICATION_QUEUE, durable=True)
        channel.confirm_delivery()
        channel.basic_publish(
            exchange="",
            routing_key=NOTIFICATION_QUEUE,
            body=json.dumps(body),
            properties=pika.BasicProperties(
                delivery_mode=2,
                content_type="application/json",
                message_id=message_id,
            ),
            mandatory=True,
        )
    finally:
        connection.close()
    return message_id
