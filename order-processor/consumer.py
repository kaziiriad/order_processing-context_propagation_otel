import pika
import json
from pika import URLParameters
from common.schemas.orders import Order
from common.db.connection import db
from common.core.config import settings
from common.services.orders import OrderService
from opentelemetry.propagate import extract
from opentelemetry import trace, context
import time
import logging

logger = logging.getLogger(__name__)

def get_order_service():
    return OrderService()

def get_connection():
    params = URLParameters(settings.RABBITMQ_URL)
    return pika.BlockingConnection(params)

def process_order(order: Order, ctx: context.Context):
    tracer = trace.get_tracer("order-processor")
    # Use the extracted context as the parent for the new span
    with tracer.start_as_current_span("process_order", context=ctx, kind=trace.SpanKind.CONSUMER) as span:
        span.set_attribute("order_id", str(order.id))
        span.set_attribute("order_status", order.order_status)
        span_ctx = span.get_span_context()
        logger.info(
            f"Processing order: {order.id}",
            extra={
                "trace_id": format(span_ctx.trace_id, "032x"),
                "span_id": format(span_ctx.span_id, "016x"),
                "order_id": order.id
            }
        )
        try:
            
            order_service = get_order_service()
            order_service.update_order(order.id, order)
            span.add_event("order status updated to processing")
            span.set_attribute("order_status", "PROCESSING")
            logger.info(f"Order {order.id} status updated to PROCESSING")
            span.set_status(trace.Status(trace.StatusCode.OK))
            logger.info(
                f"Order processed successfully: {order.id}",
                extra={
                    "trace_id": format(span_ctx.trace_id, "032x"),
                    "span_id": format(span_ctx.span_id, "016x"),
                    "order_id": order.id
                }
            )
            
        except Exception as e:
            logger.error(f"Failed to process order {order.id}: {e}")
            span.record_exception(e)
            span.set_status(trace.Status(trace.StatusCode.ERROR))
            raise e

def callback(ch, method, properties, body):
    try:
        # Extract context from headers
        headers = properties.headers or {}
        logger.info(f"Received message headers: {headers}")
        
        # Extract the propagated context
        ctx = extract(headers)
        logger.info(f"Extracted context: {ctx}")
        
        body = body.decode("utf-8")
        data = json.loads(body)
        # Ensure we handle the case where data might be the dict representation
        order = Order(**data)
        
        # Process order with extracted context
        process_order(order, ctx)
        
        ch.basic_ack(delivery_tag=method.delivery_tag)
    except Exception as e:
        logger.error(f"Error in message callback: {e}", exc_info=True)
        # Optionally nack or reject, but for now just log
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

def start_consumer():
    logger.info("Consumer starting...")
    while True:
        try:
            logger.info(f"Connecting to RabbitMQ at {settings.RABBITMQ_URL}")
            connection = get_connection()
            channel = connection.channel()
            channel.queue_declare(queue=settings.RABBITMQ_QUEUE, durable=False)
            channel.basic_qos(prefetch_count=1)
            
            channel.basic_consume(
                queue=settings.RABBITMQ_QUEUE, 
                on_message_callback=callback
            )
            
            logger.info(f"✅ Consumer started. Waiting for messages from queue '{settings.RABBITMQ_QUEUE}'...")
            channel.start_consuming()
        except KeyboardInterrupt:
            logger.info("Consumer stopped by user")
            break
        except Exception as e:
            logger.error(f"Consumer connection lost: {e}")
            logger.info("Reconnecting in 5 seconds...")
            time.sleep(5)
            
        