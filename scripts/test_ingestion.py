import sys
import os
import json

# Add project root to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from ingestion.rss_fetcher import NewsFetcher
from ingestion.kafka_producer import NewsKafkaProducer, register_in_memory_listener

def test_rss_fetcher():
    print("=" * 60)
    print("TEST 1: Testing RSS Fetcher & Article Parsing")
    print("=" * 60)
    fetcher = NewsFetcher()
    articles = fetcher.fetch_all()
    print(f"Total articles fetched across all categories: {len(articles)}")
    
    if articles:
        sample = articles[0]
        print("\nSample Ingested Article Event Schema:")
        print(json.dumps(sample, indent=2))
        
        # Validate schema fields required by prompt
        required_fields = ["id", "title", "summary", "content", "url", "source", "category", "published_at", "fetched_at", "sentiment", "keywords"]
        missing = [f for f in required_fields if f not in sample]
        if missing:
            print(f"❌ Schema validation failed. Missing fields: {missing}")
        else:
            print("✅ Schema validation passed! All required fields present.")

def test_producer_with_consumer():
    print("\n" + "=" * 60)
    print("TEST 2: Testing Kafka / Event Bus Publisher")
    print("=" * 60)
    
    received_articles = []
    
    def mock_consumer(article):
        received_articles.append(article)
        print(f"  📥 Received Event: [{article['category'].upper()}] {article['title']} ({article['source']})")

    # Register mock consumer on 'news.raw'
    register_in_memory_listener("news.raw", mock_consumer)
    
    fetcher = NewsFetcher()
    producer = NewsKafkaProducer()
    
    articles = fetcher.fetch_all()[:5]
    for art in articles:
        producer.produce_article(art)
    producer.flush()
    
    print(f"\n✅ Total articles successfully dispatched & received: {len(received_articles)}")

if __name__ == "__main__":
    test_rss_fetcher()
    test_producer_with_consumer()
