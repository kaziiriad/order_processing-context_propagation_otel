from fastapi import APIRouter
from common.services.orders import OrderService
from common.schemas.orders import Order
from producer import publish_order  # noqa: F401
from opentelemetry import trace
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

def get_order_service():
    return OrderService()  # noqa: F821

@router.post("/orders")
async def create_order(order: Order):
    order_service = get_order_service()
    tracer = trace.get_tracer("order-create-endpoint")
    with tracer.start_as_current_span("create_order_endpoint") as req_span:
        span_ctx = req_span.get_span_context()
        try:
            req_span.add_event("order service called")
            order_service.create_order(order)
            req_span.add_event("order service called successfully")

            req_span.add_event("publishing order")
            publish_order(order)
            req_span.add_event("order published successfully")

            req_span.set_status(trace.Status(trace.StatusCode.OK))
            logger.info(
                "Order created successfully",
                extra={
                    "trace_id": format(span_ctx.trace_id, "032x"),
                    "span_id": format(span_ctx.span_id, "016x"),
                }
            )
            return {"message": "Order created successfully"}
        except Exception as e:
            req_span.add_event("failed to create order")
            req_span.set_status(trace.Status(trace.StatusCode.ERROR, str(e)))
            req_span.record_exception(e)
            raise e
    
    

@router.get("/orders/{order_id}")
async def get_order(order_id: str):
    order_service = get_order_service()
    tracer = trace.get_tracer("order-get-endpoint")
    with tracer.start_as_current_span("get_order_endpoint") as req_span:
        span_ctx = req_span.get_span_context()
        try:
            req_span.add_event("order service called")
            order = order_service.get_order(order_id)
            req_span.add_event("order service called successfully")
            req_span.set_status(trace.Status(trace.StatusCode.OK))
            logger.info(
                "Order fetched successfully",
                extra={
                    "trace_id": format(span_ctx.trace_id, "032x"),
                    "span_id": format(span_ctx.span_id, "016x"),
                    "order_id": order_id
                }
            )
            return order
        except Exception as e:
            req_span.add_event("failed to get order")
            req_span.set_status(trace.Status(trace.StatusCode.ERROR, str(e)))
            req_span.record_exception(e)
            raise e

