import json
import logging
import threading
import time

import pika

from app.config import RABBITMQ_URL
from app.events import EXCHANGE
from app.processing import handle_water_level

log = logging.getLogger("uvicorn.error")

QUEUE = "river-service.waterlevel"
BINDING_KEY = "waterlevel.*"


def _on_message(channel, method, properties, body):
    try:
        event = json.loads(body)
        changes = handle_water_level(event)
        log.info("Processed gauge %s, %s status changes", event.get("gauge_id"), changes)
        channel.basic_ack(method.delivery_tag)
    except Exception:
        log.exception("Failed to process message, dropping it")
        channel.basic_nack(method.delivery_tag, requeue=False)


def consume_forever(stop: threading.Event) -> None:
    while not stop.is_set():
        try:
            connection = pika.BlockingConnection(pika.URLParameters(RABBITMQ_URL))
            channel = connection.channel()
            channel.exchange_declare(exchange=EXCHANGE, exchange_type="topic", durable=True)
            channel.queue_declare(queue=QUEUE, durable=True)
            channel.queue_bind(queue=QUEUE, exchange=EXCHANGE, routing_key=BINDING_KEY)
            channel.basic_qos(prefetch_count=10)
            channel.basic_consume(queue=QUEUE, on_message_callback=_on_message)
            log.info("Consumer started, waiting for events")
            while not stop.is_set():
                connection.process_data_events(time_limit=1)
            connection.close()
        except Exception:
            log.exception("RabbitMQ consumer error, retrying in 5 s")
            time.sleep(5)