from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from common.utils.logger import setup_logger
from endpoints.orders import router
from common.core.tracing import setup_tracing
from common.db.connection import db

@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_tracing(app)
    # db connection is handled in common.db.connection
    logger.info("Database connection established")  
    yield
    # db.close() is not needed/available on Database object
    logger.info("Database connection closed")


logger = setup_logger()

app = FastAPI(
    title="Order Producer",
    description="Order Producer",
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

app.include_router(router)

@app.get("/health")
def health():
    return {"status": "ok"}