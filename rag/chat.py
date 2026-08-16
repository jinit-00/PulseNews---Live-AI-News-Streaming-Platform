import os
import logging
from typing import List, Dict, Any, Optional
from rag.vector_db import QdrantVectorDB
from config.settings import settings

logger = logging.getLogger(__name__)

class NewsRAGChatbot:
    """
    RAG Conversational Search Engine.
    1. Embeds user query and performs hybrid vector retrieval across all news categories.
    2. Deduplicates articles by URL/ID.
    3. Builds a context-augmented prompt with article metadata & URLs.
    4. Queries Google Gemini API (via google-genai SDK).
    5. Answers general questions and grounded news queries with explicit citations [Title](URL).
    """
    def __init__(self, vector_db: QdrantVectorDB):
        self.vector_db = vector_db
        self.genai_client = None
        self._init_genai()

    def _init_genai(self):
        api_key = os.environ.get("GEMINI_API_KEY", settings.GEMINI_API_KEY).strip()
        if api_key:
            try:
                from google import genai
                self.genai_client = genai.Client(api_key=api_key)
                logger.info("Successfully initialized Google GenAI Client with GEMINI_API_KEY.")
            except Exception as e:
                logger.warning(f"Could not initialize google-genai client ({e}).")
        else:
            logger.info("No GEMINI_API_KEY found. RAG chatbot operating in structured context synthesis mode.")

    def format_context(self, articles: List[Dict[str, Any]]) -> str:
        """Formats top retrieved articles into a clean context string for LLM."""
        if not articles:
            return "No specific news articles currently in database matching this query."

        context_blocks = []
        for idx, a in enumerate(articles, 1):
            title = a.get("title", "Untitled")
            source = a.get("source", "Unknown Source")
            category = a.get("category", "general")
            pub_date = a.get("published_at", "Recently")
            url = a.get("url", "#")
            summary = a.get("summary") or a.get("content") or ""
            
            block = (
                f"ARTICLE [{idx}]:\n"
                f"- Title: {title}\n"
                f"- Category: {category.upper()}\n"
                f"- Source: {source}\n"
                f"- Date: {pub_date}\n"
                f"- URL: {url}\n"
                f"- Summary: {summary}\n"
            )
            context_blocks.append(block)

        return "\n".join(context_blocks)

    def answer_question(
        self,
        query: str,
        category: Optional[str] = "all",
        chat_history: Optional[List[Dict[str, str]]] = None,
        top_k: int = 5
    ) -> Dict[str, Any]:
        """
        Executes complete RAG pipeline:
        Retrieves top-k articles across all news categories -> Builds prompt -> Generates LLM response with citations.
        """
        # Always search across all categories ("all") so the bot isn't restricted by tab selection
        search_cat = "all" if not category or category == "all" else category
        retrieved_articles = self.vector_db.search_similar(query=query, category=search_cat, top_k=top_k)
        
        # If specific category query yielded no results, fallback to search across "all"
        if not retrieved_articles and search_cat != "all":
            retrieved_articles = self.vector_db.search_similar(query=query, category="all", top_k=top_k)

        # Deduplicate citations by title
        citations = []
        seen_titles = set()
        for a in retrieved_articles:
            t = a.get("title", "").strip()
            if t and t.lower() not in seen_titles:
                seen_titles.add(t.lower())
                citations.append({
                    "title": t,
                    "url": a.get("url", "#"),
                    "source": a.get("source", ""),
                    "category": a.get("category", ""),
                    "published_at": a.get("published_at", ""),
                    "score": a.get("score", 0.0)
                })

        context_str = self.format_context(retrieved_articles)

        # 2. Build Chat History Prompt Context
        history_str = ""
        if chat_history:
            h_lines = []
            for msg in chat_history[-4:]:
                role = "User" if msg.get("role") == "user" else "Assistant"
                h_lines.append(f"{role}: {msg.get('content', '')}")
            history_str = "\nPREVIOUS CONVERSATION:\n" + "\n".join(h_lines) + "\n"

        # 3. Construct System & Grounded Prompt
        prompt = (
            f"You are PulseNews AI, a knowledgeable real-time AI assistant for news, current affairs, and general knowledge.\n"
            f"Your job is to answer user questions clearly, accurately, and comprehensively.\n\n"
            f"INSTRUCTIONS:\n"
            f"1. Answer the user's question directly using your full intelligence and broad knowledge.\n"
            f"2. If relevant news articles are provided in the LATEST RETRIEVED NEWS CONTEXT below, cite them using inline Markdown links `[Article Title](URL)`.\n"
            f"3. If the user asks about a topic outside the news context or a general knowledge question, provide a complete, well-reasoned answer while incorporating news context where applicable.\n"
            f"4. Be helpful, clear, engaging, and professional.\n\n"
            f"{history_str}"
            f"LATEST RETRIEVED NEWS CONTEXT:\n"
            f"{context_str}\n\n"
            f"USER QUESTION: {query}\n\n"
            f"ANSWER:"
        )

        # 4. Generate response using Gemini API if client available
        api_key = os.environ.get("GEMINI_API_KEY", settings.GEMINI_API_KEY).strip()
        if not self.genai_client and api_key:
            self._init_genai()

        if self.genai_client:
            model_candidates = [settings.DEFAULT_MODEL, "gemini-flash-latest", "gemini-pro-latest", "gemini-2.5-flash-lite"]
            last_err = None
            for model_name in model_candidates:
                try:
                    response = self.genai_client.models.generate_content(
                        model=model_name,
                        contents=prompt
                    )
                    answer_text = response.text if hasattr(response, "text") else str(response)
                    
                    return {
                        "query": query,
                        "answer": answer_text,
                        "citations": citations,
                        "model": model_name,
                        "status": "success"
                    }
                except Exception as e:
                    last_err = str(e)
                    logger.warning(f"Model '{model_name}' failed: {e}. Trying next candidate...")

            return {
                "query": query,
                "answer": self._build_fallback_answer(query, retrieved_articles, last_err),
                "citations": citations,
                "model": "grounded-summary-fallback",
                "status": "fallback"
            }

        # If no GEMINI_API_KEY is configured
        return {
            "query": query,
            "answer": self._build_fallback_answer(query, retrieved_articles),
            "citations": citations,
            "model": "structured-rag-synthesis",
            "status": "no_api_key"
        }

    def _build_fallback_answer(self, query: str, articles: List[Dict[str, Any]], err_msg: Optional[str] = None) -> str:
        """Builds structured grounded context answer tailored to the query."""
        if not articles:
            return f"PulseNews AI retrieved no specific news context for **\"{query}\"**, but is ready to answer questions. Set `GEMINI_API_KEY` for full AI capabilities."

        unique_arts = []
        seen = set()
        for a in articles:
            t = a.get("title", "").strip()
            if t and t.lower() not in seen:
                seen.add(t.lower())
                unique_arts.append(a)

        lines = [f"Here are the latest news updates regarding **\"{query}\"**:\n"]
        for idx, a in enumerate(unique_arts, 1):
            title = a.get("title", "Untitled")
            url = a.get("url", "#")
            source = a.get("source", "News")
            cat = a.get("category", "").upper()
            summary = a.get("summary", "")
            lines.append(f"• [{cat}] **[{title}]({url})** — *{source}*")
            if summary:
                lines.append(f"  {summary[:200]}...\n")

        if err_msg:
            lines.append(f"\n*(Note: Gemini LLM generation error: {err_msg})*")
        else:
            lines.append("\n💡 *(Tip: Add your `GEMINI_API_KEY` to `.env` for full AI natural language answers)*")

        return "\n".join(lines)
