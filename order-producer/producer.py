from pika import BlockingConnection, BasicProperties, URLParameters
from common.core.config import settings
from opentelemetry import context
from opentelemetry.propagate import inject
from opentelemetry.semconv.trace import SpanAttributes
from opentelemetry import trace
import json
import logging
import time

logger = logging.getLogger(__name__)

MAX_RETRIES = 5
RETRY_DELAY = 3

def connect_to_rabbitmq():
    retries = 0
    while retries < MAX_RETRIES:
        try:
            # Use URLParameters to parse the connection string
            parameters = URLParameters(settings.RABBITMQ_URL)
            connection = BlockingConnection(parameters)
            logger.info("RabbitMQ connection established")
            channel = connection.channel()
            logger.info("RabbitMQ channel established")
            channel.queue_declare(queue=settings.RABBITMQ_QUEUE, durable=False)
            logger.info(f"RabbitMQ queue '{settings.RABBITMQ_QUEUE}' declared")
            return connection, channel
        except Exception as e:
            logger.error(f"Failed to connect to RabbitMQ (attempt {retries + 1}/{MAX_RETRIES}): {e}")
            retries += 1
            if retries < MAX_RETRIES:
                time.sleep(RETRY_DELAY)
    raise Exception(f"Failed to connect to RabbitMQ after {MAX_RETRIES} retries")

def publish_order(order):
    connection, channel = connect_to_rabbitmq()
    tracer = trace.get_tracer("order-producer")
    with tracer.start_as_current_span("publish_order", kind=trace.SpanKind.PRODUCER) as span:
        span.set_attribute(SpanAttributes.MESSAGING_SYSTEM, "RabbitMQ")   
        span.set_attribute(SpanAttributes.MESSAGING_URL, settings.RABBITMQ_URL)
        span.set_attribute(SpanAttributes.MESSAGING_DESTINATION, settings.RABBITMQ_QUEUE)
        span.set_attribute(SpanAttributes.MESSAGING_DESTINATION_KIND, "Queue")
        span.set_attribute(SpanAttributes.MESSAGING_PROTOCOL, "AMQP")
        span.set_attribute(SpanAttributes.MESSAGING_OPERATION, "publish")
        span.set_attribute("order_id", str(order.order_id))
        span.set_attribute("order_status", order.order_status)
        try:
            span.add_event("publishing order")
            headers = {}
            inject(headers)  # Fixed: removed context.active() parameter
            
            # Log headers for debugging
            logger.info(f"Injected trace headers: {headers}")
            
            properties = BasicProperties(headers=headers)
        
            # Serialize order to JSON if it's a Pydantic model or dict
            body = order.model_dump_json() if hasattr(order, 'model_dump_json') else json.dumps(order)
            
            channel.basic_publish(
                exchange="", 
                routing_key=settings.RABBITMQ_QUEUE, 
                body=body,
                properties=properties
            )
            
            span.add_event("message_published")
            span.set_status(trace.Status(trace.StatusCode.OK))
            logger.info(f"Order {order.order_id} published to RabbitMQ successfully")
        except Exception as e:
            span.record_exception(e)
            span.set_status(trace.Status(trace.StatusCode.ERROR, str(e)))
            logger.error(f"Failed to publish order to RabbitMQ: {e}")
            raise
        finally:
            connection.close()