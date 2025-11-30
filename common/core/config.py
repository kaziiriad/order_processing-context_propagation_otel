from pydantic_settings import BaseSettings
import os
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    
    MONGO_URI: str = os.getenv("MONGO_URI", "mongodb://localhost:27017/orders_db?replicaSet=rs0")
    MONGO_DB: str = os.getenv("MONGO_DB", "orders_db")
    RABBITMQ_URL: str = os.getenv("RABBITMQ_URL", "amqp://localhost:5672")
    RABBITMQ_QUEUE: str = os.getenv("RABBITMQ_QUEUE", "order_queue")
    OTEL_EXPORTER_OTLP_ENDPOINT: str = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4317")
    OTEL_SERVICE_NAME: str = os.getenv("OTEL_SERVICE_NAME", "order-producer")
    OTEL_SERVICE_VERSION: str = os.getenv("OTEL_SERVICE_VERSION", "1.0.0")
    PORT: int = os.getenv("PORT", 8000)
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")

    class Config:
        case_sensitive = True
        env_file = ".env"

settings = Settings()
