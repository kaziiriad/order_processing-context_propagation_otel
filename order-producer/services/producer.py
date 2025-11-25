from pika import BlockingConnection, BasicProperties
from utils.logger import setup_logger
from core.config import settings
from opentelemetry import context
from opentelemetry.propagate import inject
import json


import time
logger = setup_logger()

MAX_RETRIES = 5
RETRY_DELAY = 3

async def connect_to_rabbitmq():

    retries = 0
    while retries < MAX_RETRIES:
        try:
            connection = BlockingConnection(settings.RABBITMQ_URL)
            logger.info("RabbitMQ connection established")
            channel = connection.channel()
            logger.info("RabbitMQ channel established")
            channel.queue_declare(queue=settings.RABBITMQ_QUEUE)
            logger.info("RabbitMQ queue declared")
            return connection, channel
        except Exception as e:
            logger.error(f"Failed to connect to RabbitMQ: {e}")
            retries += 1
            time.sleep(RETRY_DELAY)
    raise Exception("Failed to connect to RabbitMQ after multiple retries")

async def publish_order(order):
    connection, channel = await connect_to_rabbitmq()
    try:
        headers = {}
        inject(headers)
        
        properties = BasicProperties(headers=headers)
        
        # Serialize order to JSON if it's a Pydantic model or dict
        body = order.model_dump_json() if hasattr(order, 'model_dump_json') else json.dumps(order)
        
        channel.basic_publish(
            exchange="", 
            routing_key=settings.RABBITMQ_QUEUE, 
            body=body,
            properties=properties
        )
        logger.info("Order published to RabbitMQ")
    except Exception as e:
        logger.error(f"Failed to publish order to RabbitMQ: {e}")
    finally:
        connection.close()