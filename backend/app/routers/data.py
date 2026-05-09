from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.services.ingestion_service import ingest_csvs_to_db, ingest_pdfs_to_chroma

router = APIRouter(prefix="/api/data", tags=["data"])

@router.post("/ingest")
async def ingest_all(background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    background_tasks.add_task(ingest_csvs_to_db, db)
    background_tasks.add_task(ingest_pdfs_to_chroma)
    return {"message": "Ingestion started in background"}

@router.get("/health")
async def health():
    return {"status": "ok"}