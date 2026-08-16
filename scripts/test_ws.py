import sys
import os
import json
import asyncio

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from realtime.ws_server import WebSocketConnectionManager

async def test_websocket_broadcast():
    print("=" * 60)
    print("TEST 5: Testing WebSocket Broadcaster in isolation")
    print("=" * 60)

    manager = WebSocketConnectionManager()
    print("WebSocket Manager initialized successfully.")

    sample_article = {
        "id": "ws-test-uuid-12345",
        "title": "Breakthrough in Quantum Computing Announced",
        "summary": "Researchers achieve record qubit coherence times in revolutionary new experiment.",
        "url": "https://example.com/quantum-news",
        "source": "Tech Daily",
        "category": "tech",
        "published_at": "2026-08-16T10:00:00Z",
        "fetched_at": "2026-08-16T10:00:00Z",
        "sentiment": {"score": 0.8, "label": "positive"},
        "keywords": ["quantum", "computing", "qubits", "tech"]
    }

    # Simulate client subscription test
    print(f"Simulating broadcasting sample article for category: [{sample_article['category']}]")
    await manager.broadcast_article(sample_article)
    print("✅ WebSocket broadcast simulation completed cleanly.")

if __name__ == "__main__":
    asyncio.run(test_websocket_broadcast())
