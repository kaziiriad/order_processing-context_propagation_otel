from pydantic import BaseModel, Field
from pydantic.networks import EmailStr
from enum import StrEnum
from datetime import datetime

class OrderStatus(StrEnum):
    CREATED = "created"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class PaymentStatus(StrEnum):
    PENDING = "pending"
    PAID = "paid"
    FAILED = "failed"
    REFUNDED = "refunded"

class OrderItem(BaseModel):
    
    product_id: str = Field(..., description="Product ID")
    name: str = Field(..., description="Product Name")
    quantity: int = Field(..., description="Product Quantity")
    price: float = Field(..., description="Product Price")

class ShippingAddress(BaseModel):
    
    street: str = Field(..., description="Street")
    city: str = Field(..., description="City")
    state: str = Field(..., description="State")
    zip_code: str = Field(..., description="Zip Code")
    country: str = Field(..., description="Country")

class Order(BaseModel):
    
    order_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Order ID")
    customer_id: str = Field(..., description="Customer ID")
    customer_email: EmailStr = Field(..., description="Customer Email")
    order_items: list[OrderItem] = Field(..., description="Order Items")
    total_price: float = Field(..., description="Total Price")
    shipping_address: ShippingAddress = Field(..., description="Shipping Address")
    order_status: OrderStatus = Field(default=OrderStatus.CREATED, description="Order Status")
    payment_status: PaymentStatus = Field(default=PaymentStatus.PENDING, description="Payment Status")
    trace_id: str = Field(..., description="Trace ID")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Order Created At")
    processed_at: datetime = Field(None, description="Order Processed At")
    shipped_at: datetime = Field(None, description="Order Shipped At")
    delivered_at: datetime = Field(None, description="Order Delivered At")

