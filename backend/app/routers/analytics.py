from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.tools.sql_tool import SQLTool
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/analytics", tags=["analytics"])

@router.get("/top-movies")
async def top_movies(year: str = "2025", limit: int = 10, db: AsyncSession = Depends(get_db)):
    tool = SQLTool(db)
    return await tool.execute_query("top_movies_by_views", {"year": year, "limit": limit})

@router.get("/genre-performance")
async def genre_performance(db: AsyncSession = Depends(get_db)):
    tool = SQLTool(db)
    return await tool.execute_query("genre_performance")

@router.get("/regional-engagement")
async def regional_engagement(month_pattern: str = "2025%", limit: int = 10, db: AsyncSession = Depends(get_db)):
    tool = SQLTool(db)
    return await tool.execute_query("regional_engagement", {"month_pattern": month_pattern, "limit": limit})

@router.get("/marketing")
async def marketing(db: AsyncSession = Depends(get_db)):
    tool = SQLTool(db)
    return await tool.execute_query("marketing_effectiveness")