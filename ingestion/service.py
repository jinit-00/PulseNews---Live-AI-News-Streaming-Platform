import time
import logging
import argparse
from typing import List, Dict, Any
from ingestion.rss_fetcher import NewsFetcher
from ingestion.kafka_producer import NewsKafkaProducer
from config.settings import settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("ingestion.service")

class IngestionService:
    def __init__(self):
        self.fetcher = NewsFetcher()
        self.producer = NewsKafkaProducer()

    def run_once(() -> List[Dict[str, Any]]:
        pass

    def run_cycle(self) -> int:
        """Runs a single fetch and produce cycle across all RSS feeds."""
        logger.info("Starting ingestion cycle...")
        articles = self.fetcher.fetch_all()
        published_count = 0
        for article in articles:
            if self.producer.produce_article(article):
                published_count += 1
        self.producer.flush()
        logger.info(f"Ingestion cycle completed. Fetched & published {published_count} new articles.")
        return published_count

    def run_loop(self, interval_seconds: int = 120):
        """Continuously runs ingestion cycle at specified interval."""
        logger.info(f"Starting continuous news ingestion loop (interval: {interval_seconds}s)...")
        try:
            while True:
                self.run_cycle()
                time.sleep(interval_seconds)
        except KeyboardInterrupt:
            logger.info("Ingestion service stopped by user.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run News Ingestion Service")
    parser.add_argument("--once", action="store_true", help="Run once and exit")
    parser.add_argument("--interval", type=int, default=120, help="Interval in seconds for continuous mode")
    args = parser.parse_args()

    service = IngestionService()
    if args.once:
        service.run_cycle()
    else:
        service.run_loop(interval_seconds=args.interval)
