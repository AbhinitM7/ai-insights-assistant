import logging
import chromadb
from chromadb.utils import embedding_functions
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class DocumentTool:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=settings.chroma_persist_dir)
        self.ef = embedding_functions.DefaultEmbeddingFunction()
        self.collection = self.client.get_or_create_collection(
            name="internal_docs",
            embedding_function=self.ef
        )

    def search(self, query: str, n_results: int = 4) -> dict:
        try:
            count = self.collection.count()
            if count == 0:
                return {"results": [], "message": "No documents indexed yet"}
            results = self.collection.query(
                query_texts=[query],
                n_results=min(n_results, count)
            )
            docs = []
            for i, doc in enumerate(results["documents"][0]):
                docs.append({
                    "content": doc,
                    "source": results["metadatas"][0][i].get("source", "unknown"),
                    "page": results["metadatas"][0][i].get("page", 0),
                })
            logger.info(f"Document search: '{query}' returned {len(docs)} results")
            return {"results": docs, "query": query}
        except Exception as e:
            logger.error(f"Document search error: {e}")
            return {"results": [], "error": str(e)}

    def add_documents(self, texts: list, metadatas: list, ids: list):
        try:
            existing = self.collection.get(ids=ids)
            existing_ids = existing["ids"]
            new_ids = [i for i in ids if i not in existing_ids]
            if not new_ids:
                return
            new_texts = [texts[ids.index(i)] for i in new_ids]
            new_metas = [metadatas[ids.index(i)] for i in new_ids]
            self.collection.add(
                documents=new_texts,
                metadatas=new_metas,
                ids=new_ids
            )
            logger.info(f"Added {len(new_ids)} new document chunks")
        except Exception as e:
            logger.error(f"Error adding documents: {e}")