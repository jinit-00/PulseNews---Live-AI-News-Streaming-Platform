import logging
import json
from typing import Dict, Any, List, Optional
from config.settings import settings

logger = logging.getLogger(__name__)

# Fallback in-memory store for documents when ES is unreachable in local dev
_FALLBACK_ES_DOCS: Dict[str, Dict[str, Any]] = {}

class ElasticsearchIndexer:
    """
    Elasticsearch client and indexing consumer.
    Manages index lifecycle, document indexing, and full-text search.
    """
    def __init__(self):
        self.es = None
        self.use_es = False
        self.index_name = settings.ES_INDEX
        self._init_es()

    def _init_es(self):
        try:
            from elasticsearch import Elasticsearch
            self.es = Elasticsearch(settings.ELASTICSEARCH_URL, request_timeout=3)
            if self.es.ping():
                self.use_es = True
                logger.info(f"Connected to Elasticsearch at {settings.ELASTICSEARCH_URL}")
                self.ensure_index()
            else:
                self.use_es = False
                logger.warning(f"Elasticsearch ping failed. Operating in fallback search mode.")
        except Exception as e:
            self.use_es = False
            logger.warning(f"Elasticsearch unavailable ({e}). Operating in fallback search mode.")

    def ensure_index(self):
        """Creates news-articles index with optimal schema mapping."""
        if not self.use_es or not self.es:
            return
        
        mapping = {
            "mappings": {
                "properties": {
                    "id": {"type": "keyword"},
                    "title": {"type": "text", "analyzer": "standard"},
                    "summary": {"type": "text", "analyzer": "standard"},
                    "content": {"type": "text", "analyzer": "standard"},
                    "url": {"type": "keyword"},
                    "source": {"type": "keyword"},
                    "category": {"type": "keyword"},
                    "published_at": {"type": "date"},
                    "fetched_at": {"type": "date"},
                    "sentiment": {
                        "properties": {
                            "score": {"type": "float"},
                            "label": {"type": "keyword"}
                        }
                    },
                    "keywords": {"type": "keyword"}
                }
            }
        }
        try:
            if not self.es.indices.exists(index=self.index_name):
                self.es.indices.create(index=self.index_name, body=mapping)
                logger.info(f"Created Elasticsearch index '{self.index_name}' with custom mappings.")
        except Exception as e:
            logger.error(f"Error creating index: {e}")

    def index_article(self, article: Dict[str, Any]) -> bool:
        """Indexes an incoming article event."""
        art_id = article.get("id")
        if not art_id:
            return False

        if self.use_es and self.es:
            try:
                self.es.index(index=self.index_name, id=art_id, document=article)
                return True
            except Exception as e:
                logger.error(f"Error indexing article to Elasticsearch: {e}")

        # Fallback local store
        _FALLBACK_ES_DOCS[art_id] = article
        return True

    def get_article(self, article_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves single article by ID."""
        if self.use_es and self.es:
            try:
                res = self.es.get(index=self.index_name, id=article_id)
                return res["_source"]
            except Exception:
                pass
        return _FALLBACK_ES_DOCS.get(article_id)

    def search(self, query: str = "", category: Optional[str] = None, page: int = 1, limit: int = 20) -> Dict[str, Any]:
        """Full-text search with filtering and pagination."""
        from_idx = (page - 1) * limit

        if self.use_es and self.es:
            try:
                must_clauses = []
                if query.strip():
                    must_clauses.append({
                        "multi_match": {
                            "query": query,
                            "fields": ["title^3", "summary^2", "content"],
                            "fuzziness": "AUTO"
                        }
                    })
                else:
                    must_clauses.append({"match_all": {}})

                filter_clauses = []
                if category and category.lower() != "all":
                    filter_clauses.append({"term": {"category": category.lower()}})

                body = {
                    "query": {
                        "bool": {
                            "must": must_clauses,
                            "filter": filter_clauses
                        }
                    },
                    "sort": [{"published_at": {"order": "desc"}}],
                    "from": from_idx,
                    "size": limit
                }
                res = self.es.search(index=self.index_name, body=body)
                hits = [item["_source"] for item in res["hits"]["hits"]]
                total = res["hits"]["total"]["value"]
                return {"total": total, "page": page, "limit": limit, "articles": hits}
            except Exception as e:
                logger.error(f"Elasticsearch search query failed: {e}")

        # Fallback search engine
        all_docs = list(_FALLBACK_ES_DOCS.values())
        if category and category.lower() != "all":
            all_docs = [d for d in all_docs if d.get("category") == category.lower()]

        if query.strip():
            q_lower = query.lower()
            all_docs = [
                d for d in all_docs
                if q_lower in d.get("title", "").lower()
                or q_lower in d.get("summary", "").lower()
                or q_lower in d.get("category", "").lower()
                or q_lower in d.get("source", "").lower()
                or any(q_lower in k for k in d.get("keywords", []))
            ]

        # Sort by published_at descending
        all_docs.sort(key=lambda x: x.get("published_at", ""), reverse=True)
        total = len(all_docs)
        paged_docs = all_docs[from_idx:from_idx + limit]
        return {"total": total, "page": page, "limit": limit, "articles": paged_docs}
