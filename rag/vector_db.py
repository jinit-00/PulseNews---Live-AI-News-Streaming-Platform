import logging
import uuid
from typing import List, Dict, Any, Optional
import numpy as np
from config.settings import settings

logger = logging.getLogger(__name__)

# Fallback local in-memory vector storage keyed by article ID for strict deduplication
_FALLBACK_VECTOR_STORE: Dict[str, Dict[str, Any]] = {}

class EmbeddingModelWrapper:
    """Lazy loader for SentenceTransformers model to minimize startup latency."""
    def __init__(self, model_name: str = settings.EMBEDDING_MODEL):
        self.model_name = model_name
        self._model = None

    @property
    def model(self):
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
                logger.info(f"Loading SentenceTransformer model '{self.model_name}'...")
                self._model = SentenceTransformer(self.model_name)
            except Exception as e:
                logger.warning(f"Could not load SentenceTransformer ({e}). Using lightweight hash embedding fallback.")
                self._model = "HASH_FALLBACK"
        return self._model

    def encode(self, text: str) -> List[float]:
        m = self.model
        if m != "HASH_FALLBACK" and hasattr(m, "encode"):
            try:
                emb = m.encode(text, convert_to_numpy=True)
                return emb.tolist()
            except Exception as e:
                logger.error(f"Encoding failed: {e}")
        
        # Fallback pseudo-random deterministic embedding for testing
        np.random.seed(abs(hash(text)) % (2**32))
        v = np.random.randn(settings.EMBEDDING_DIM)
        v = v / np.linalg.norm(v)
        return v.tolist()

class QdrantVectorDB:
    """
    Qdrant Vector DB Manager with automatic collection creation,
    vector upsert, semantic search, and in-memory fallback.
    """
    def __init__(self):
        self.client = None
        self.use_qdrant = False
        self.collection_name = settings.QDRANT_COLLECTION
        self.embedder = EmbeddingModelWrapper()
        self._init_qdrant()

    def _init_qdrant(self):
        try:
            from qdrant_client import QdrantClient
            from qdrant_client.models import Distance, VectorParams
            
            self.client = QdrantClient(url=settings.QDRANT_URL, timeout=3.0)
            # Test connectivity
            self.client.get_collections()
            self.use_qdrant = True
            logger.info(f"Connected to Qdrant Vector DB at {settings.QDRANT_URL}")
            self.ensure_collection()
        except Exception as e:
            self.use_qdrant = False
            logger.warning(f"Qdrant unavailable ({e}). Operating in Standalone Vector Store mode.")

    def ensure_collection(self):
        """Creates Qdrant collection if not exists."""
        if not self.use_qdrant or not self.client:
            return
        try:
            from qdrant_client.models import Distance, VectorParams
            collections = [c.name for c in self.client.get_collections().collections]
            if self.collection_name not in collections:
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=settings.EMBEDDING_DIM,
                        distance=Distance.COSINE
                    )
                )
                logger.info(f"Created Qdrant collection '{self.collection_name}' ({settings.EMBEDDING_DIM} dim).")
        except Exception as e:
            logger.error(f"Error ensuring Qdrant collection: {e}")

    def upsert_article(self, article: Dict[str, Any]) -> bool:
        """Generates embedding for article text and stores in vector database."""
        art_id = article.get("id")
        if not art_id:
            return False

        text_to_embed = f"{article.get('title', '')}. {article.get('summary', '')} {article.get('content', '')}"
        vector = self.embedder.encode(text_to_embed)

        payload = {
            "id": art_id,
            "title": article.get("title", ""),
            "summary": article.get("summary", ""),
            "content": article.get("content", ""),
            "url": article.get("url", ""),
            "source": article.get("source", ""),
            "category": article.get("category", ""),
            "published_at": article.get("published_at", ""),
            "sentiment": article.get("sentiment", {}),
            "keywords": article.get("keywords", [])
        }

        if self.use_qdrant and self.client:
            try:
                from qdrant_client.models import PointStruct
                try:
                    point_id = str(uuid.UUID(art_id))
                except ValueError:
                    point_id = str(uuid.uuid5(uuid.NAMESPACE_URL, art_id))

                self.client.upsert(
                    collection_name=self.collection_name,
                    points=[
                        PointStruct(
                            id=point_id,
                            vector=vector,
                            payload=payload
                        )
                    ]
                )
                return True
            except Exception as e:
                logger.error(f"Qdrant vector upsert failed: {e}")

        # Fallback local in-memory storage (strictly key by article ID for deduplication)
        _FALLBACK_VECTOR_STORE[art_id] = {
            "id": art_id,
            "vector": vector,
            "payload": payload
        }
        return True

    def search_similar(self, query: str, category: Optional[str] = None, top_k: int = 5) -> List[Dict[str, Any]]:
        """Semantic vector search returning top-k unique matching articles with similarity scores."""
        query_vector = self.embedder.encode(query)
        q_words = [w.lower() for w in query.split() if len(w) > 2]

        if self.use_qdrant and self.client:
            try:
                from qdrant_client.models import Filter, FieldCondition, MatchValue
                query_filter = None
                if category and category.lower() != "all":
                    query_filter = Filter(
                        must=[FieldCondition(key="category", match=MatchValue(value=category.lower()))]
                    )

                results = self.client.search(
                    collection_name=self.collection_name,
                    query_vector=query_vector,
                    query_filter=query_filter,
                    limit=top_k * 2
                )
                
                output = []
                seen_titles = set()
                for res in results:
                    item = dict(res.payload)
                    t_norm = item.get("title", "").strip().lower()
                    if t_norm in seen_titles:
                        continue
                    seen_titles.add(t_norm)
                    item["score"] = round(float(res.score), 4)
                    output.append(item)
                    if len(output) >= top_k:
                        break
                return output
            except Exception as e:
                logger.error(f"Qdrant search failed: {e}")

        # Fallback vector + keyword search over in-memory store
        if not _FALLBACK_VECTOR_STORE:
            return []

        q_vec = np.array(query_vector)
        scored = []
        seen_titles = set()

        for item in _FALLBACK_VECTOR_STORE.values():
            p = item["payload"]
            if category and category.lower() != "all" and p.get("category") != category.lower():
                continue

            t_norm = p.get("title", "").strip().lower()
            if t_norm in seen_titles:
                continue

            i_vec = np.array(item["vector"])
            denom = (np.linalg.norm(q_vec) * np.linalg.norm(i_vec))
            sim = float(np.dot(q_vec, i_vec) / denom) if denom > 0 else 0.0

            # Text match boost for hybrid search
            text_corpus = f"{p.get('title', '')} {p.get('summary', '')} {' '.join(p.get('keywords', []))}".lower()
            keyword_matches = sum(1 for w in q_words if w in text_corpus)
            boost = min(0.35, keyword_matches * 0.1)

            final_score = sim + boost

            entry = dict(p)
            entry["score"] = round(final_score, 4)
            scored.append((final_score, entry, t_norm))

        # Sort by score descending and pick top_k unique
        scored.sort(key=lambda x: x[0], reverse=True)

        unique_output = []
        for _, entry, t_norm in scored:
            if t_norm not in seen_titles:
                seen_titles.add(t_norm)
                unique_output.append(entry)
                if len(unique_output) >= top_k:
                    break

        return unique_output
