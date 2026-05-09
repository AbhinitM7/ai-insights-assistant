import os
import logging
import pandas as pd
from pypdf import PdfReader
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.tools.document_tool import DocumentTool
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

async def ingest_csvs_to_db(db: AsyncSession):
    csv_dir = settings.csv_data_dir
    table_map = {
        "movies": "movies",
        "viewers": "viewers",
        "watch_activity": "watch_activity",
        "reviews": "reviews",
        "marketing_spend": "marketing_spend",
        "regional_performance": "regional_performance"
    }
    for fname, table in table_map.items():
        fpath = os.path.join(csv_dir, f"{fname}.csv")
        if not os.path.exists(fpath):
            logger.warning(f"CSV not found: {fpath}")
            continue
        try:
            df = pd.read_csv(fpath)
            for _, row in df.iterrows():
                row_dict = row.to_dict()
                cols = ", ".join(row_dict.keys())
                vals = ", ".join([f":{c}" for c in row_dict.keys()])
                q = text(f"INSERT OR IGNORE INTO {table} ({cols}) VALUES ({vals})")
                await db.execute(q, row_dict)
            await db.commit()
            logger.info(f"Ingested {len(df)} rows into {table}")
        except Exception as e:
            logger.error(f"Ingestion error for {table}: {e}")
            await db.rollback()

async def ingest_pdfs_to_chroma():
    doc_tool = DocumentTool()
    pdf_dir = settings.pdf_data_dir
    if not os.path.exists(pdf_dir):
        logger.warning(f"PDF dir not found: {pdf_dir}")
        return
    for fname in os.listdir(pdf_dir):
        if not fname.endswith(".pdf"):
            continue
        fpath = os.path.join(pdf_dir, fname)
        try:
            reader = PdfReader(fpath)
            texts, metas, ids = [], [], []
            for i, page in enumerate(reader.pages):
                content = page.extract_text()
                if content and content.strip():
                    texts.append(content[:2000])
                    metas.append({"source": fname, "page": i + 1})
                    ids.append(f"{fname}_page_{i+1}")
            if texts:
                doc_tool.add_documents(texts, metas, ids)
                logger.info(f"Indexed PDF: {fname} ({len(texts)} pages)")
        except Exception as e:
            logger.error(f"PDF ingestion error [{fname}]: {e}")