from fastapi import HTTPException
from opentelemetry import trace
from db.connection import db


class OrderService:
    
    def __init__(self):
        self.db = db
        self.tracer = trace.get_tracer("order_service")

    async def create_order(self, order: Order):
        with self.tracer.start_as_current_span("create_order") as span:
            span.set_attribute("order_id", order.id)
            span.set_attribute("customer_id", order.customer_id)
            span.set_attribute("customer_email", order.customer_email)
            span.set_attribute("order_status", order.order_status)
            span.set_attribute("payment_status", order.payment_status)
            span.set_attribute("trace_id", order.trace_id)
            span.set_attribute("created_at", order.created_at)
            span.set_attribute("processed_at", order.processed_at)
            span.set_attribute("shipped_at", order.shipped_at)
            span.set_attribute("delivered_at", order.delivered_at)
            try:
                span.add_event("inserting order")
                self.db.orders.insert_one(order.dict())
                span.add_event("order inserted successfully")
                span.add_event("publishing order")
                await publish_order(order)
                span.add_event("order published successfully")
                span.add_event("order created successfully")
                span.set_attribute("create_order", True)
                return {"message": "Order created successfully"}
            except Exception as e:
                span.add_event("failed to create order")
                span.set_attribute("create_order", False)
                span.record_exception(e)
                raise e
    
    def get_order(self, order_id: str):
        with self.tracer.start_as_current_span("get_order") as span:
            span.set_attribute("order_id", order_id)
            try:
                span.add_event("fetching order")
                order = self.db.orders.find_one({"_id": ObjectId(order_id)})
                span.add_event("order fetched successfully")
                return order
            except Exception as e:
                span.add_event("failed to fetch order")
                span.record_exception(e)
                raise e
            