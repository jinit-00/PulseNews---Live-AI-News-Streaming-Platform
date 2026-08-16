import logging
from typing import Dict, Any
from rag.vector_db import QdrantVectorDB

logger = logging.getLogger(__name__)

class EmbeddingIndexerConsumer:
    """
    Kafka Consumer group 'embedding-indexer' that listens to news.raw,
    generates embeddings, and indexes vectors into Qdrant.
    """
    def __init__(self, vector_db: QdrantVectorDB):
        self.vector_db = vector_db

    def process_article(self, article: Dict[str, Any]) -> bool:
        """Processes single raw news article event."""
        try:
            success = self.vector_db.upsert_article(article)
            if success:
                logger.debug(f"Vector Indexer: Indexed article '{article.get('title')}' into Qdrant.")
            return success
        except Exception as e:
            logger.error(f"Error processing article in vector indexer: {e}")
            return False
