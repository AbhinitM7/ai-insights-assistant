import logging
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

ALLOWED_QUERIES = {
    "top_movies_by_views": """
        SELECT m.title, m.genre, COUNT(w.id) as total_views,
               AVG(w.completion_rate) as avg_completion,
               SUM(w.watch_duration_mins) as total_watch_mins
        FROM movies m
        LEFT JOIN watch_activity w ON m.id = w.movie_id
        WHERE strftime('%Y', w.watch_date) = :year
        GROUP BY m.id, m.title, m.genre
        ORDER BY total_views DESC
        LIMIT :limit
    """,
    "genre_performance": """
        SELECT m.genre, COUNT(w.id) as total_views,
               AVG(w.completion_rate) as avg_completion,
               AVG(r.rating) as avg_rating
        FROM movies m
        LEFT JOIN watch_activity w ON m.id = w.movie_id
        LEFT JOIN reviews r ON m.id = r.movie_id
        GROUP BY m.genre
        ORDER BY total_views DESC
    """,
    "movie_detail": """
        SELECT m.title, m.genre, m.release_year, m.director, m.rating,
               COUNT(DISTINCT w.id) as total_views,
               AVG(w.completion_rate) as avg_completion,
               SUM(ms.spend_usd) as total_marketing_spend,
               AVG(r.rating) as avg_review_rating
        FROM movies m
        LEFT JOIN watch_activity w ON m.id = w.movie_id
        LEFT JOIN marketing_spend ms ON m.id = ms.movie_id
        LEFT JOIN reviews r ON m.id = r.movie_id
        WHERE LOWER(m.title) LIKE LOWER(:title)
        GROUP BY m.id
    """,
    "regional_engagement": """
        SELECT rp.city, rp.region, SUM(rp.views) as total_views,
               AVG(rp.engagement_score) as avg_engagement,
               SUM(rp.revenue_usd) as total_revenue
        FROM regional_performance rp
        WHERE rp.month LIKE :month_pattern
        GROUP BY rp.city, rp.region
        ORDER BY avg_engagement DESC
        LIMIT :limit
    """,
    "compare_movies": """
        SELECT m.title, m.genre, m.release_year,
               COUNT(DISTINCT w.id) as total_views,
               AVG(w.completion_rate) as avg_completion,
               AVG(r.rating) as avg_rating,
               SUM(ms.spend_usd) as marketing_spend,
               SUM(rp.revenue_usd) as total_revenue
        FROM movies m
        LEFT JOIN watch_activity w ON m.id = w.movie_id
        LEFT JOIN reviews r ON m.id = r.movie_id
        LEFT JOIN marketing_spend ms ON m.id = ms.movie_id
        LEFT JOIN regional_performance rp ON m.id = rp.movie_id
        WHERE LOWER(m.title) IN :titles
        GROUP BY m.id, m.title
    """,
    "marketing_effectiveness": """
        SELECT m.title, ms.channel,
               SUM(ms.spend_usd) as total_spend,
               SUM(ms.impressions) as total_impressions,
               SUM(ms.clicks) as total_clicks,
               COUNT(DISTINCT w.id) as views_after_campaign
        FROM marketing_spend ms
        JOIN movies m ON ms.movie_id = m.id
        LEFT JOIN watch_activity w ON m.id = w.movie_id
        GROUP BY m.title, ms.channel
        ORDER BY total_spend DESC
    """
}


class SQLTool:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def execute_query(self, query_name: str, params: dict = None) -> dict:
        if query_name not in ALLOWED_QUERIES:
            logger.warning(f"Blocked unauthorized query: {query_name}")
            return {"error": f"Query '{query_name}' is not permitted", "rows": []}
        try:
            params = params or {}
            result = await self.db.execute(
                text(ALLOWED_QUERIES[query_name]), params
            )
            rows = result.fetchall()
            columns = result.keys()
            data = [dict(zip(columns, row)) for row in rows]
            logger.info(f"SQL tool: {query_name} returned {len(data)} rows")
            return {"query": query_name, "rows": data, "count": len(data)}
        except Exception as e:
            logger.error(f"SQL error [{query_name}]: {e}")
            return {"error": str(e), "rows": []}