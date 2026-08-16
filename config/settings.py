import os
from typing import Dict, List
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    GEMINI_API_KEY: str = ""
    KAFKA_BOOTSTRAP_SERVERS: str = "localhost:9092"
    QDRANT_URL: str = "http://localhost:6333"
    ELASTICSEARCH_URL: str = "http://localhost:9200"
    KIBANA_URL: str = "http://localhost:5601"
    
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    FETCH_INTERVAL_MINUTES: int = 2
    DEFAULT_MODEL: str = "gemini-flash-latest"
    
    # Kafka Topics
    KAFKA_TOPIC_RAW: str = "news.raw"
    KAFKA_TOPIC_PREFIX: str = "news."
    
    # Vector Search
    QDRANT_COLLECTION: str = "news_articles"
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    EMBEDDING_DIM: int = 384
    
    # Elasticsearch Index
    ES_INDEX: str = "news-articles"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()

# RSS Feeds categorized by area (world, tech, business, sports, science, local)
RSS_FEEDS: Dict[str, List[Dict[str, str]]] = {
    "world": [
        {"name": "BBC News - World", "url": "http://feeds.bbci.co.uk/news/world/rss.xml"},
        {"name": "Reuters - World", "url": "https://www.reutersagency.com/feed/?best-topics=world-news&post_type=best"},
        {"name": "NPR News", "url": "https://feeds.npr.org/1001/rss.xml"},
        {"name": "Al Jazeera World", "url": "https://www.aljazeera.com/xml/rss/all.xml"}
    ],
    "tech": [
        {"name": "TechCrunch", "url": "https://techcrunch.com/feed/"},
        {"name": "Wired", "url": "https://www.wired.com/feed/rss"},
        {"name": "Ars Technica", "url": "http://feeds.arstechnica.com/arstechnica/index"},
        {"name": "The Verge", "url": "https://www.theverge.com/rss/index.xml"}
    ],
    "business": [
        {"name": "CNBC Finance", "url": "https://search.cnbc.com/rs/search/combinedrender.view?partnerId=2000&keywords=finance&target=all"},
        {"name": "BBC News - Business", "url": "http://feeds.bbci.co.uk/news/business/rss.xml"},
        {"name": "WSJ Markets", "url": "https://feeds.a.dj.com/rss/RSSMarketsMain.xml"},
        {"name": "MarketWatch", "url": "http://feeds.marketwatch.com/marketwatch/topstories"}
    ],
    "sports": [
        {"name": "ESPN", "url": "https://www.espn.com/espn/rss/news"},
        {"name": "BBC News - Sport", "url": "http://feeds.bbci.co.uk/sport/rss.xml"},
        {"name": "CBS Sports", "url": "https://www.cbssports.com/rss/headlines"}
    ],
    "science": [
        {"name": "ScienceDaily", "url": "https://www.sciencedaily.com/rss/all.xml"},
        {"name": "NASA Breaking News", "url": "https://www.nasa.gov/news-release/feed/"},
        {"name": "Live Science", "url": "https://www.livescience.com/feeds/all"}
    ],
    "local": [
        {"name": "BBC UK Local News", "url": "http://feeds.bbci.co.uk/news/england/rss.xml"},
        {"name": "NPR Cities & Metro", "url": "https://feeds.npr.org/1003/rss.xml"},
        {"name": "Local Community Metro Wire", "url": "https://feeds.npr.org/1004/rss.xml"}
    ]
}
