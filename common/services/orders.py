from opentelemetry import trace
from common.db.connection import db
from common.schemas.orders import Order
from bson.objectid import ObjectId
import logging

logger = logging.getLogger(__name__)

class OrderService:
    
    def __init__(self):
        self.db = db
        self.tracer = trace.get_tracer("order_service")

    def create_order(self, order: Order):
        with self.tracer.start_as_current_span("create_order") as span:
            span_ctx = span.get_span_context()
            span.set_attribute("order_customer_email", order.customer_email)
            span.set_attribute("order_customer_id", order.customer_id)
            span.set_attribute("order_status", order.order_status)
            try:
                span.add_event("inserting order")
                self.db.orders.insert_one(order.model_dump())
                span.add_event("order inserted successfully")
                span.add_event("order created successfully")
                span.set_status(trace.Status(trace.StatusCode.OK))
                logger.info(
                    "Order created successfully",
                    extra={
                        "trace_id": format(span_ctx.trace_id, "032x"),
                        "span_id": format(span_ctx.span_id, "016x"),
                        "order_id": order.order_id
                    }
                )
                return {"message": "Order created successfully"}
            except Exception as e:
                span.add_event("failed to create order")
                span.record_exception(e)
                span.set_status(trace.Status(trace.StatusCode.ERROR, str(e)))
                logger.error(
                    "Failed to create order",
                    extra={
                        "trace_id": format(span_ctx.trace_id, "032x"),
                        "span_id": format(span_ctx.span_id, "016x"),
                        "order_id": order.order_id
                    }
                )
                raise e
    
    def get_order(self, order_id: str):
        with self.tracer.start_as_current_span("get_order") as span:
            span_ctx = span.get_span_context()
            span.set_attribute("order_id", order_id)
            try:
                span.add_event("fetching order")
                order = self.db.orders.find_one({"_id": ObjectId(order_id)})
                if order:
                    span.set_attribute("order.found", True)
                    span.set_attribute("order.id", str(order.get("_id")))
                    span.add_event("order fetched successfully")
                    span.set_status(trace.Status(trace.StatusCode.OK))
                    logger.info(
                        "Order fetched successfully",
                        extra={
                            "trace_id": format(span_ctx.trace_id, "032x"),
                            "span_id": format(span_ctx.span_id, "016x"),
                            "order_id": order.order_id
                        }
                    )
                    return order
                else:
                    span.set_attribute("order.found", False)
                    span.add_event("order not found")
                    span.set_status(trace.Status(trace.StatusCode.OK))
                    logger.info(
                        "Order not found",
                        extra={
                            "trace_id": format(span_ctx.trace_id, "032x"),
                            "span_id": format(span_ctx.span_id, "016x"),
                            "order_id": order.order_id
                        }
                    )
                    return None
            except Exception as e:
                span.add_event("failed to fetch order")
                span.record_exception(e)
                span.set_status(trace.Status(trace.StatusCode.ERROR, str(e)))
                logger.error(
                    "Failed to fetch order",
                    extra={
                        "trace_id": format(span_ctx.trace_id, "032x"),
                        "span_id": format(span_ctx.span_id, "016x"),
                        "order_id": order.order_id
                    }
                )
                raise e 
    
    def update_order(self, order_id: str, order: Order):
        with self.tracer.start_as_current_span("update_order") as span:
            span_ctx = span.get_span_context()
            span.set_attribute("order_id", order_id)
            span.set_attribute("order_status", order.order_status)
            try:
                span.add_event("updating order")
                self.db.orders.update_one({"_id": ObjectId(order_id)}, {"$set": order.dict()})
                span.add_event("order updated successfully")
                span.set_status(trace.Status(trace.StatusCode.OK))
                logger.info(
                    "Order updated successfully",
                    extra={
                        "trace_id": format(span_ctx.trace_id, "032x"),
                        "span_id": format(span_ctx.span_id, "016x"),
                        "order_id": order.order_id
                    }
                )
                return {"message": "Order updated successfully"}
            except Exception as e:
                span.add_event("failed to update order")
                span.record_exception(e)
                span.set_status(trace.Status(trace.StatusCode.ERROR, str(e)))
                logger.error(
                    "Failed to update order",
                    extra={
                        "trace_id": format(span_ctx.trace_id, "032x"),
                        "span_id": format(span_ctx.span_id, "016x"),
                        "order_id": order.order_id
                    }
                )
                raise e
    
    def delete_order(self, order_id: str):
        with self.tracer.start_as_current_span("delete_order") as span:
            span_ctx = span.get_span_context()
            span.set_attribute("order_id", order_id)
            try:
                span.add_event("deleting order")
                self.db.orders.delete_one({"_id": ObjectId(order_id)})
                span.add_event("order deleted successfully")
                span.set_status(trace.Status(trace.StatusCode.OK))
                logger.info(
                    "Order deleted successfully",
                    extra={
                        "trace_id": format(span_ctx.trace_id, "032x"),
                        "span_id": format(span_ctx.span_id, "016x"),
                        "order_id": order.order_id
                    }
                )
                return {"message": "Order deleted successfully"}
            except Exception as e:
                span.add_event("failed to delete order")
                span.record_exception(e)
                span.set_status(trace.Status(trace.StatusCode.ERROR, str(e)))
                logger.error(
                    "Failed to delete order",
                    extra={
                        "trace_id": format(span_ctx.trace_id, "032x"),
                        "span_id": format(span_ctx.span_id, "016x"),
                        "order_id": order.order_id
                    }
                )
                raise e