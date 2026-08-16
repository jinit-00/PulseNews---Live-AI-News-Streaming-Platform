import sys
import os
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from ingestion.rss_fetcher import NewsFetcher
from rag.vector_db import QdrantVectorDB
from rag.chat import NewsRAGChatbot

def test_rag_pipeline():
    print("=" * 60)
    print("TEST 4: Testing Qdrant Vector Indexing & Gemini RAG Engine")
    print("=" * 60)

    vector_db = QdrantVectorDB()
    fetcher = NewsFetcher()
    
    articles = fetcher.fetch_all()
    print(f"Fetched {len(articles)} articles to index into Qdrant vector store.")
    
    indexed_count = 0
    for art in articles:
        if vector_db.upsert_article(art):
            indexed_count += 1
            
    print(f"✅ Successfully upserted {indexed_count} article vector embeddings.")

    # Test semantic vector search
    query = "artificial intelligence and technology innovations"
    print(f"\nPerforming Semantic Vector Search for query: '{query}'")
    matches = vector_db.search_similar(query=query, top_k=3)
    for m in matches:
        print(f"  • Score: {m['score']} | [{m['category']}] {m['title']} ({m['source']})")

    # Test RAG chatbot engine
    print("\n" + "-" * 40)
    print("Executing RAG Chatbot grounded query...")
    chatbot = NewsRAGChatbot(vector_db)
    
    test_question = "What are the key technology and science stories right now?"
    response = chatbot.answer_question(query=test_question)
    
    print(f"\nQuestion: {response['query']}")
    print(f"Model Engine: {response['model']} (Status: {response['status']})")
    print("\nAI RAG Answer:")
    print(response["answer"])
    
    print("\nCited Sources:")
    for c in response["citations"]:
        print(f"  • {c['title']} -> {c['url']} [{c['source']}]")

if __name__ == "__main__":
    test_rag_pipeline()
