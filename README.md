# ⚡ PulseNews AI / FlashFeed AI — Real-Time Distributed AI News Platform

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110.0-009688.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18-61DAFB.svg)](https://react.dev/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind-3.4-38B2AC.svg)](https://tailwindcss.com/)
[![Apache Kafka](https://img.shields.io/badge/Apache_Kafka-Event_Driven-231F20.svg)](https://kafka.apache.org/)
[![Qdrant](https://img.shields.io/badge/Qdrant-Vector_DB-dc2626.svg)](https://qdrant.tech/)
[![Elasticsearch](https://img.shields.io/badge/Elasticsearch-Analytics-005571.svg)](https://www.elastic.co/)
[![Gemini 2.0](https://img.shields.io/badge/Google_Gemini-2.0_Flash-4285F4.svg)](https://ai.google.dev/)

> **PulseNews AI (FlashFeed AI)** is a real-time, distributed AI news ingestion, retrieval-augmented generation (RAG), and stream analytics platform. It continuously processes live news dispatches from global RSS feeds, indexes articles into vector and full-text databases, streams updates instantly via WebSockets, and provides grounded AI conversational search powered by **Google Gemini 2.0**.

---

## 🏛️ System Architecture

```
[News RSS Feeds] (World, Tech, Business, Sports, Science, Local)
       │
       ▼
[NewsFetcher & Sentiment Pipeline] ──(Deduplication + Lexicon Sentiment)
       │
       ├─────────────────────────────────────────┐
       ▼                                         ▼
[Kafka Topic / Event Bus: news.raw]     [FastAPI WebSocket Manager]
       │                                         │
       ├─────────────────────────┐               ▼
       ▼                         ▼        [React UI Live Feed]
[Qdrant Vector DB]    [Elasticsearch Indexer]   (Instant Push Update)
 (384d Embeddings)     (Full-Text & Analytics)
       │                         │
       └───────────┬─────────────┘
                   ▼
         [RAG Chat Engine]
                   │
                   ▼
      [Google Gemini API] ──► [Grounded AI Answer + Citations]
```

---

## ✨ Key Features

- **⚡ Real-Time Live Push Feed**: Instant WebSocket dispatches without full page reload.
- **🧠 Grounded RAG Conversational AI**: Natural language news Q&A backed by Qdrant vector retrieval and Google Gemini API with inline citations `[Article Title](URL)`.
- **📊 Real-Time Stream Analytics**: Live charts for dispatch volume by section, sentiment distribution, and top trending keywords.
- **📰 Classic Editorial Newspaper Theme**: Elegant warm beige UI layout (`#f7f4eb`) with serif typography (`Newsreader` & `Playfair Display`).
- **🛡️ Dual-Mode Fault Tolerant Infrastructure**: Runs standalone (in-memory event bus + local vector index) AND full cluster mode (Kafka + Qdrant + Elasticsearch + Kibana).

---

## 🛠️ Tech Stack

- **Backend**: Python 3.11, FastAPI, Uvicorn, Pydantic
- **Event Streaming**: Apache Kafka, Confluent Kafka Python
- **Vector DB & Embeddings**: Qdrant, `sentence-transformers/all-MiniLM-L6-v2`
- **Analytics & Search**: Elasticsearch 8.x, Kibana
- **LLM Engine**: Google Gemini API (`google-genai` SDK, `gemini-flash-latest`)
- **Frontend**: React, Vite, Tailwind CSS, Recharts, Lucide Icons

---

## 🚀 Quick Start Guide

### 1. Clone & Set Up Environment

```bash
git clone https://github.com/jinit-00/PulseNews---Live-AI-News-Streaming-Platform.git
cd PulseNews---Live-AI-News-Streaming-Platform

# Create Python Virtual Environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Copy `.env.example` to `.env` and set your `GEMINI_API_KEY`:

```bash
cp .env.example .env
```

Edit `.env`:
```env
GEMINI_API_KEY=your_actual_gemini_api_key
```

### 3. Run Backend FastAPI Server

```bash
source venv/bin/activate
uvicorn api.main:app --host 0.0.0.0 --port 8000
```

### 4. Run Frontend React App

```bash
cd frontend
npm install
npm run dev
```

Open **`http://localhost:3000`** in your browser!

---

## 🐳 Running with Docker Compose (Full Stack)

To launch the full distributed cluster with Kafka, Zookeeper, Qdrant, Elasticsearch, Kibana, FastAPI, and React:

```bash
docker-compose up --build -d
```

- **React Live UI**: `http://localhost:3000`
- **FastAPI Documentation**: `http://localhost:8000/docs`
- **Kibana Analytics Dashboard**: `http://localhost:5601`
- **Qdrant Vector Console**: `http://localhost:6333/dashboard`

---

## 📡 REST & WebSocket API Documentation

- `GET /health`: Cluster health status and connectivity metrics.
- `GET /news?category={all|world|tech|business|sports|science|local}`: Paginated news feed.
- `POST /news/trigger-fetch`: Triggers an immediate manual RSS fetch cycle.
- `POST /chat`: Grounded RAG conversational endpoint powered by Gemini AI.
- `GET /analytics/summary`: Aggregate analytics metrics for volume, sentiment, and trending keywords.
- `WS /ws/news`: Real-time WebSocket push stream.
- `WS /ws/chat`: Streaming WebSocket chat endpoint.

---

## 📜 License

Distributed under the MIT License. See `LICENSE` for more information.
