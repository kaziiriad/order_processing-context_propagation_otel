from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import sys
from pathlib import Path
import threading

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from common.utils.logger import setup_logger
from common.core.tracing import setup_tracing
from common.db.connection import db
from common.core.config import settings
from consumer import start_consumer

logger = setup_logger()

# Consumer thread reference
consumer_thread = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global consumer_thread
    
    setup_tracing(app)
    logger.info("Database connection established")
    
    # Start consumer in background thread
    logger.info("Starting RabbitMQ consumer in background thread...")
    consumer_thread = threading.Thread(target=start_consumer, daemon=True)
    consumer_thread.start()
    logger.info("Consumer thread started")
    
    yield
    
    logger.info("Shutting down...")

app = FastAPI(
    title="Order Processor",
    description="Order Processor",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok"}
