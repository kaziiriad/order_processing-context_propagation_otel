from fastapi import APIRouter
from schemas.orders import Order
from services.producer import publish_order
from utils.logger import setup_logger
from opentelemetry import trace

logger = setup_logger()

router = APIRouter()

def get_order_service():
    return OrderService()

@router.post("/orders")
async def create_order(order: Order):
    order_service = get_order_service()
    tracer = trace.get_tracer("order-create-endpoint")
    with tracer.start_as_current_span("create_order_endpoint") as req_span:
        try:
            req_span.add_event("order service called")
            await order_service.create_order(order)
            req_span.add_event("order service called successfully")
            req_span.set_attribute("create_order_endpoint", True)
            return {"message": "Order created successfully"}
        except Exception as e:
            req_span.add_event("failed to create order")
            req_span.set_attribute("create_order_endpoint", False)
            req_span.record_exception(e)
            raise e

@router.get("/orders/{order_id}")
async def get_order(order_id: str):
    order_service = get_order_service()
    tracer = trace.get_tracer("order-get-endpoint")
    with tracer.start_as_current_span("get_order_endpoint") as req_span:
        try:
            req_span.add_event("order service called")
            order = await order_service.get_order(order_id)
            req_span.add_event("order service called successfully")
            req_span.set_attribute("get_order_endpoint", True)
            return order
        except Exception as e:
            req_span.add_event("failed to get order")
            req_span.set_attribute("get_order_endpoint", False)
            req_span.record_exception(e)
            raise e

