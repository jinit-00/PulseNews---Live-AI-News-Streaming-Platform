import asyncio
import json
import logging
from typing import Dict, List, Set, Any
from fastapi import WebSocket, WebSocketDisconnect

logger = logging.getLogger(__name__)

class WebSocketConnectionManager:
    """
    Manages active WebSocket connections with category-based routing
    and live article broadcasting.
    """
    def __init__(self):
        # Maps category -> Set of WebSocket instances
        self.active_connections: Dict[str, Set[WebSocket]] = {
            "all": set()
        }

    async def connect(self, websocket: WebSocket, category: str = "all"):
        await websocket.accept()
        cat_key = category.lower().strip() if category else "all"
        if cat_key not in self.active_connections:
            self.active_connections[cat_key] = set()
        self.active_connections[cat_key].add(websocket)
        logger.info(f"WebSocket client connected. Category subscription: '{cat_key}'. Total clients: {self.total_clients()}")

    def disconnect(self, websocket: WebSocket):
        for cat, sockets in self.active_connections.items():
            if websocket in sockets:
                sockets.remove(websocket)
        logger.info(f"WebSocket client disconnected. Remaining clients: {self.total_clients()}")

    def total_clients(self) -> int:
        unique_sockets = set()
        for sockets in self.active_connections.values():
            unique_sockets.update(sockets)
        return len(unique_sockets)

    async def broadcast_article(self, article: Dict[str, Any]):
        """Pushes new article payload to matching subscribed WebSocket clients."""
        cat = article.get("category", "general").lower()
        
        target_sockets = set()
        # "all" category subscribers
        target_sockets.update(self.active_connections.get("all", set()))
        # Category specific subscribers
        target_sockets.update(self.active_connections.get(cat, set()))

        if not target_sockets:
            return

        payload = {
            "type": "NEW_ARTICLE",
            "article": article,
            "timestamp": article.get("fetched_at")
        }
        json_msg = json.dumps(payload)

        disconnected = []
        for ws in target_sockets:
            try:
                await ws.send_text(json_msg)
            except Exception as e:
                logger.warning(f"Error sending to WebSocket client ({e}). Marking for disconnect.")
                disconnected.append(ws)

        for ws in disconnected:
            self.disconnect(ws)

manager = WebSocketConnectionManager()
