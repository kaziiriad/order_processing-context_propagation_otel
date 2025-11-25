from pymongo import MongoClient
from core.config import settings
from utils.logger import setup_logger

logger = setup_logger()


mongo_client = MongoClient(settings.MONGO_URI)

try:
    mongo_client.admin.command('ping')
    logger.info("MongoDB connection established")
except Exception as e:
    logger.error(f"MongoDB connection failed: {e}")
    raise e

db = mongo_client[settings.MONGO_DB]
logger.info(f"MongoDB database selected: {settings.MONGO_DB}")

