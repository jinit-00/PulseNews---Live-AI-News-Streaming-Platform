import os
import asyncio
import json
import logging
from typing import Optional, List, Dict, Any
from contextlib import asynccontextmanager

from fastapi import FastAPI, Query, WebSocket, WebSocketDisconnect, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from config.settings import settings
from ingestion.rss_fetcher import NewsFetcher
from ingestion.kafka_producer import NewsKafkaProducer, register_in_memory_listener
from analytics.es_indexer import ElasticsearchIndexer
from analytics.stats import NewsAnalytics
from rag.vector_db import QdrantVectorDB
from rag.chat import NewsRAGChatbot
from realtime.ws_server import manager

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("api.main")

# Initialize Shared Service Instances
es_indexer = ElasticsearchIndexer()
analytics = NewsAnalytics(es_indexer)
vector_db = QdrantVectorDB()
rag_chatbot = NewsRAGChatbot(vector_db)
fetcher = NewsFetcher()
kafka_producer = NewsKafkaProducer()

# In-memory store for instant API access
_ARTICLE_CACHE: List[Dict[str, Any]] = []

def on_new_article_event(article: Dict[str, Any]):
    """Event handler executed whenever a new article arrives via Kafka or Event Bus."""
    # Index to ES & Qdrant
    es_indexer.index_article(article)
    vector_db.upsert_article(article)
    
    # Update cache
    _ARTICLE_CACHE.insert(0, article)
    if len(_ARTICLE_CACHE) > 200:
        _ARTICLE_CACHE.pop()
        
    # Broadcast via WebSockets in event loop
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            asyncio.run_coroutine_threadsafe(manager.broadcast_article(article), loop)
    except Exception as e:
        logger.debug(f"Event broadcast loop update: {e}")

# Register event listener for both news.raw and in-memory fallback
register_in_memory_listener("news.raw", on_new_article_event)

async def background_ingestion_loop():
    """Periodic background task fetching live news across all RSS feeds."""
    logger.info("Starting background RSS news ingestion task...")
    while True:
        try:
            articles = fetcher.fetch_all(force_fresh_event=True)
            for art in articles:
                kafka_producer.produce_article(art)
                on_new_article_event(art)
            kafka_producer.flush()
            logger.info(f"Background ingestion completed. Processed {len(articles)} articles.")
        except Exception as e:
            logger.error(f"Error in background ingestion loop: {e}")
        await asyncio.sleep(settings.FETCH_INTERVAL_MINUTES * 60)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: trigger initial ingestion run
    initial_articles = fetcher.fetch_all()
    for art in initial_articles:
        kafka_producer.produce_article(art)
        on_new_article_event(art)
    
    # Start background task
    bg_task = asyncio.create_task(background_ingestion_loop())
    yield
    # Shutdown
    bg_task.cancel()

app = FastAPI(
    title="Real-Time AI-Powered News Platform API",
    description="Real-time news ingestion, vector search, Gemini RAG conversational chatbot, and analytics.",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Pydantic Data Models ---
class ChatRequest(BaseModel):
    query: str
    category: Optional[str] = "all"
    chat_history: Optional[List[Dict[str, str]]] = []

# --- REST ENDPOINTS ---

@app.get("/health")
def get_health():
    """Health check endpoint for service connectivity."""
    gemini_key_set = bool(os.environ.get("GEMINI_API_KEY", settings.GEMINI_API_KEY).strip())
    return {
        "status": "healthy",
        "kafka_connected": kafka_producer.use_kafka,
        "elasticsearch_connected": es_indexer.use_es,
        "qdrant_connected": vector_db.use_qdrant,
        "gemini_api_key_set": gemini_key_set,
        "cached_articles_count": len(_ARTICLE_CACHE),
        "connected_ws_clients": manager.total_clients()
    }

@app.get("/news")
def get_news(
    category: Optional[str] = Query("all", description="News area category (tech, world, business, sports, science)"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100)
):
    """Paginated latest news feed endpoint (retrieved from Elasticsearch or index cache)."""
    return es_indexer.search(query="", category=category, page=page, limit=limit)

@app.get("/news/search")
def search_news(
    q: str = Query(..., min_length=1, description="Search query string"),
    category: Optional[str] = Query("all"),
    mode: str = Query("hybrid", description="Search mode: hybrid, semantic, or fulltext"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100)
):
    """Hybrid semantic vector + keyword full-text search endpoint."""
    if mode == "semantic":
        results = vector_db.search_similar(query=q, category=category, top_k=limit)
        return {"total": len(results), "articles": results, "mode": "semantic"}
    
    # Default hybrid or fulltext
    return es_indexer.search(query=q, category=category, page=page, limit=limit)

@app.get("/analytics/summary")
def get_analytics_summary():
    """Returns real-time analytics summary metrics for news volume, sentiment, and trending topics."""
    return analytics.get_summary()

@app.post("/chat")
def chat_with_news(request: ChatRequest):
    """
    RAG Conversational Chatbot Endpoint.
    Answers user questions grounded in latest news articles across all categories & general knowledge.
    """
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query string cannot be empty.")

    # Search across all categories ("all") so chat isn't restricted by active tab selection
    res = rag_chatbot.answer_question(
        query=request.query,
        category="all",
        chat_history=request.chat_history
    )
    return res

@app.post("/news/trigger-fetch")
def trigger_fetch_now(background_tasks: BackgroundTasks):
    """Triggers an immediate manual RSS fetch cycle with live event dispatches."""
    def run_fetch():
        arts = fetcher.fetch_all(force_fresh_event=True)
        for a in arts:
            kafka_producer.produce_article(a)
            on_new_article_event(a)

    background_tasks.add_task(run_fetch)
    return {"message": "Manual ingestion cycle triggered in background."}

# --- WEBSOCKET ENDPOINTS ---

@app.websocket("/ws/news")
async def websocket_news_feed(websocket: WebSocket, category: str = "all"):
    """
    WebSocket endpoint for real-time live news push.
    Connected clients receive instant JSON article events without page reload.
    """
    await manager.connect(websocket, category)
    try:
        # On connection, send initial latest N articles
        latest = es_indexer.search(query="", category=category, page=1, limit=15)
        init_payload = {
            "type": "INITIAL_FEED",
            "articles": latest.get("articles", []),
            "total": latest.get("total", 0)
        }
        await websocket.send_text(json.dumps(init_payload))

        while True:
            data_text = await websocket.receive_text()
            try:
                msg = json.loads(data_text)
                msg_type = msg.get("type", "").upper()
                if msg_type == "REFRESH":
                    fresh = es_indexer.search(query="", category=category, page=1, limit=20)
                    await websocket.send_text(json.dumps({
                        "type": "REFRESH_FEED",
                        "articles": fresh.get("articles", [])
                    }))
                elif msg_type == "PING":
                    await websocket.send_text(json.dumps({"type": "PONG"}))
            except Exception:
                pass
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.warning(f"WebSocket error: {e}")
        manager.disconnect(websocket)

@app.websocket("/ws/chat")
async def websocket_chat_stream(websocket: WebSocket):
    """
    Streaming WebSocket endpoint for RAG Chatbot.
    """
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            payload = json.loads(data)
            query = payload.get("query", "")
            history = payload.get("history", [])

            if query:
                res = rag_chatbot.answer_question(query=query, category="all", chat_history=history)
                await websocket.send_text(json.dumps({
                    "type": "CITATIONS",
                    "citations": res.get("citations", [])
                }))
                
                full_text = res.get("answer", "")
                words = full_text.split(" ")
                for i in range(0, len(words), 3):
                    chunk = " ".join(words[i:i+3]) + " "
                    await websocket.send_text(json.dumps({
                        "type": "TOKEN_CHUNK",
                        "text": chunk
                    }))
                    await asyncio.sleep(0.04)

                await websocket.send_text(json.dumps({
                    "type": "DONE",
                    "model": res.get("model")
                }))
    except WebSocketDisconnect:
        pass
    except Exception as e:
        logger.warning(f"WebSocket chat stream error: {e}")
