import json
import logging
from typing import Dict, Any, Optional, Callable, List
from config.settings import settings

logger = logging.getLogger(__name__)

# Global in-memory event bus for fallback mode when Kafka is unavailable
_IN_MEMORY_EVENT_BUS: Dict[str, List[Callable[[Dict[str, Any]], None]]] = {}

def register_in_memory_listener(topic: str, callback: Callable[[Dict[str, Any]], None]):
    """Registers an in-memory fallback listener for standalone development/testing."""
    if topic not in _IN_MEMORY_EVENT_BUS:
        _IN_MEMORY_EVENT_BUS[topic] = []
    _IN_MEMORY_EVENT_BUS[topic].append(callback)

class NewsKafkaProducer:
    """
    Kafka Producer wrapper with fallback to in-memory event dispatch
    when Kafka cluster is not immediately reachable.
    """
    def __init__(self):
        self.producer = None
        self.use_kafka = False
        self._init_kafka()

    def _init_kafka(self):
        try:
            from confluent_kafka import Producer
            conf = {
                'bootstrap.servers': settings.KAFKA_BOOTSTRAP_SERVERS,
                'client.id': 'news-ingestion-producer',
                'socket.timeout.ms': 3000,
                'message.timeout.ms': 3000
            }
            self.producer = Producer(conf)
            # Ping test metadata
            self.producer.list_topics(timeout=2.0)
            self.use_kafka = True
            logger.info(f"Connected to Kafka broker at {settings.KAFKA_BOOTSTRAP_SERVERS}")
        except Exception as e:
            self.use_kafka = False
            logger.warning(f"Kafka unavailable ({e}). Operating in Standalone/In-Memory Event Bus mode.")

    @staticmethod
    def _delivery_report(err, msg):
        if err is not None:
            logger.error(f"Kafka message delivery failed: {err}")
        else:
            logger.debug(f"Kafka message delivered to {msg.topic()} [{msg.partition()}]")

    def produce_article(self, article: Dict[str, Any]) -> bool:
        """
        Publishes article JSON payload to 'news.raw' and 'news.<category>'.
        """
        category = article.get("category", "general")
        raw_topic = settings.KAFKA_TOPIC_RAW
        cat_topic = f"{settings.KAFKA_TOPIC_PREFIX}{category}"

        payload = json.dumps(article).encode('utf-8')
        key = article.get("id", "").encode('utf-8')

        if self.use_kafka and self.producer:
            try:
                # Produce to raw topic
                self.producer.produce(raw_topic, key=key, value=payload, callback=self._delivery_report)
                # Produce to category topic
                self.producer.produce(cat_topic, key=key, value=payload, callback=self._delivery_report)
                self.producer.poll(0)
                return True
            except Exception as e:
                logger.error(f"Error producing to Kafka: {e}")
                
        # Fallback to in-memory event bus
        for t in [raw_topic, cat_topic]:
            if t in _IN_MEMORY_EVENT_BUS:
                for callback in _IN_MEMORY_EVENT_BUS[t]:
                    try:
                        callback(article)
                    except Exception as cb_err:
                        logger.error(f"In-memory callback error: {cb_err}")
        return True

    def flush(self):
        if self.use_kafka and self.producer:
            self.producer.flush()
