from pymongo import MongoClient
from common.core.config import settings
import logging

# Instrument MongoDB BEFORE creating the client
from opentelemetry.instrumentation.pymongo import PymongoInstrumentor
PymongoInstrumentor().instrument()

logger = logging.getLogger(__name__)

# Now create client - will be automatically instrumented
mongo_client = MongoClient(settings.MONGO_URI)

try:
    mongo_client.admin.command('ping')
    logger.info("MongoDB connection established")
except Exception as e:
    logger.error(f"MongoDB connection failed: {e}")
    raise e

db = mongo_client[settings.MONGO_DB]
logger.info(f"MongoDB database selected: {settings.MONGO_DB}")

