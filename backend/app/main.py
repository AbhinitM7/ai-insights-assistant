import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.database import init_db, AsyncSessionLocal
from app.routers import chat, analytics, data
from app.services.ingestion_service import ingest_csvs_to_db, ingest_pdfs_to_chroma

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing database...")
    await init_db()
    async with AsyncSessionLocal() as db:
        await ingest_csvs_to_db(db)
    await ingest_pdfs_to_chroma()
    logger.info("Startup complete.")
    yield
    logger.info("Shutting down.")

app = FastAPI(title="AI Insights Assistant", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router)
app.include_router(analytics.router)
app.include_router(data.router)

@app.get("/")
async def root():
    return {"message": "AI Insights Assistant API running"}