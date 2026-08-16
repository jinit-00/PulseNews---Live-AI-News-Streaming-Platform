import logging
from typing import Dict, Any, List
from analytics.es_indexer import ElasticsearchIndexer, _FALLBACK_ES_DOCS
from config.settings import settings

logger = logging.getLogger(__name__)

class NewsAnalytics:
    """
    Computes real-time analytics aggregations across articles:
    - Article volume by category
    - Sentiment distribution (positive, neutral, negative)
    - Trending keywords
    - Article volume over time
    """
    def __init__(self, indexer: ElasticsearchIndexer):
        self.indexer = indexer

    def get_summary(self) -> Dict[str, Any]:
        """Returns comprehensive analytics metrics dashboard response."""
        cat_counts = {}
        sentiment_counts = {"positive": 0, "neutral": 0, "negative": 0}
        keyword_freq = {}
        sources = {}

        if self.indexer.use_es and self.indexer.es:
            try:
                body = {
                    "size": 0,
                    "aggs": {
                        "by_category": {"terms": {"field": "category", "size": 10}},
                        "by_sentiment": {"terms": {"field": "sentiment.label", "size": 5}},
                        "by_source": {"terms": {"field": "source", "size": 10}},
                        "top_keywords": {"terms": {"field": "keywords", "size": 15}}
                    }
                }
                res = self.indexer.es.search(index=self.indexer.index_name, body=body)
                aggs = res.get("aggregations", {})
                
                cat_counts = {b["key"]: b["doc_count"] for b in aggs.get("by_category", {}).get("buckets", [])}
                sent_buckets = aggs.get("by_sentiment", {}).get("buckets", [])
                for b in sent_buckets:
                    if b["key"] in sentiment_counts:
                        sentiment_counts[b["key"]] = b["doc_count"]
                
                sources = {b["key"]: b["doc_count"] for b in aggs.get("by_source", {}).get("buckets", [])}
                keyword_freq = {b["key"]: b["doc_count"] for b in aggs.get("top_keywords", {}).get("buckets", [])}
                
                total_articles = res["hits"]["total"]["value"]
                
                return {
                    "total_articles": total_articles,
                    "categories": cat_counts,
                    "sentiments": sentiment_counts,
                    "sources": sources,
                    "trending_keywords": keyword_freq
                }
            except Exception as e:
                logger.error(f"ES analytics aggregation failed: {e}")

        # Fallback in-memory analytics engine
        all_docs = list(_FALLBACK_ES_DOCS.values())
        for doc in all_docs:
            c = doc.get("category", "other")
            cat_counts[c] = cat_counts.get(c, 0) + 1
            
            s_label = doc.get("sentiment", {}).get("label", "neutral")
            if s_label in sentiment_counts:
                sentiment_counts[s_label] += 1
                
            src = doc.get("source", "Unknown")
            sources[src] = sources.get(src, 0) + 1
            
            for k in doc.get("keywords", []):
                keyword_freq[k] = keyword_freq.get(k, 0) + 1

        # Top 15 keywords
        top_kw = dict(sorted(keyword_freq.items(), key=lambda x: x[1], reverse=True)[:15])

        return {
            "total_articles": len(all_docs),
            "categories": cat_counts,
            "sentiments": sentiment_counts,
            "sources": sources,
            "trending_keywords": top_kw
        }
