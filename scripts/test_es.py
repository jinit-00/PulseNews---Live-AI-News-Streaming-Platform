import sys
import os
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from ingestion.rss_fetcher import NewsFetcher
from analytics.es_indexer import ElasticsearchIndexer
from analytics.stats import NewsAnalytics

def test_elasticsearch_indexing():
    print("=" * 60)
    print("TEST 3: Testing Elasticsearch Indexing & Full-Text Search")
    print("=" * 60)
    
    indexer = ElasticsearchIndexer()
    fetcher = NewsFetcher()
    
    articles = fetcher.fetch_all()
    print(f"Fetched {len(articles)} fresh articles to index.")
    
    indexed_count = 0
    for art in articles:
        if indexer.index_article(art):
            indexed_count += 1
            
    print(f"✅ Successfully indexed {indexed_count} articles into search engine.")
    
    # Test search query
    search_res = indexer.search(query="tech", category="all", page=1, limit=5)
    print(f"\nSearch Results for query='tech' (Total matching: {search_res['total']}):")
    for a in search_res["articles"]:
        print(f"  • [{a['category']}] {a['title']} - {a['source']}")

    # Test analytics aggregations
    analytics = NewsAnalytics(indexer)
    summary = analytics.get_summary()
    print("\nAnalytics Summary:")
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    test_elasticsearch_indexing()
