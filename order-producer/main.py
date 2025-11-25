from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from utils.logger import setup_logger
from endpoints.orders import router
from core.tracing import setup_tracing
from db.connection import db
from core.config import settings

@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_tracing(app)
    db.connect()
    logger.info("Database connection established")  
    yield
    db.close()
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