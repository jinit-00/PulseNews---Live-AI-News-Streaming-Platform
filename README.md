# ⚡ PulseNews AI / FlashFeed AI — Real-Time Distributed AI News Platform

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110.0-009688.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18-61DAFB.svg)](https://react.dev/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind-3.4-38B2AC.svg)](https://tailwindcss.com/)
[![Apache Kafka](https://img.shields.io/badge/Apache_Kafka-Event_Driven-231F20.svg)](https://kafka.apache.org/)
[![Qdrant](https://img.shields.io/badge/Qdrant-Vector_DB-dc2626.svg)](https://qdrant.tech/)
[![Elasticsearch](https://img.shields.io/badge/Elasticsearch-Analytics-005571.svg)](https://www.elastic.co/)
[![Gemini 2.0](https://img.shields.io/badge/Google_Gemini-2.0_Flash-4285F4.svg)](https://ai.google.dev/)

> **PulseNews AI (FlashFeed AI)** is a real-time, distributed AI news ingestion, retrieval-augmented generation (RAG), and stream analytics platform. It continuously processes live news dispatches from global RSS feeds, indexes articles into vector and full-text databases, streams updates instantly via WebSockets, and provides grounded AI conversational search powered by **RAG-powered conversational AI**.

---
# ⚙️ Tech Stack

## 🖥 Backend

- Python 3.11+
- FastAPI
- Uvicorn
- WebSocket
- Pydantic

## 🔄 Streaming & Messaging

- Apache Kafka
- Event-driven architecture
- In-memory Event Bus (fallback mode)

## 🤖 AI / ML Stack

- Google Gemini API
- Qdrant Vector Database
- RAG (Retrieval-Augmented Generation)

## 📊 Search & Analytics

- Elasticsearch 8.x
- Real-Time News Analytics

## 🌐 Frontend

- React
- Vite
- WebSocket Client

## 📰 News Processing

- Content Deduplication
- Sentiment Analysis
- Keyword Extraction

## 🐳 Infrastructure

- Docker (fully containerized deployment)

## 🏛️ System Architecture

<img width="672" height="567" alt="image" src="https://github.com/user-attachments/assets/a3ba606a-3f51-452e-a561-d968ebb6340b" />


---

## ✨ Key Features

- **⚡ Real-Time Live Push Feed**: Instant WebSocket dispatches without full page reload.
- **🧠 Grounded RAG Conversational AI**: Natural language news Q&A backed by Qdrant vector retrieval and Google Gemini API with inline citations `[Article Title](URL)`.
- **📊 Real-Time Stream Analytics**: Live charts for dispatch volume by section, sentiment distribution, and top trending keywords.
- **📰 Classic Editorial Newspaper Theme**: Elegant warm beige UI layout (`#f7f4eb`) with serif typography (`Newsreader` & `Playfair Display`).
- **🛡️ Dual-Mode Fault Tolerant Infrastructure**: Runs standalone (in-memory event bus + local vector index) AND full cluster mode (Kafka + Qdrant + Elasticsearch + Kibana).

---

---
## 📸 Analytics Example Screenshots

### 🟢 Dashboard Overview
<img width="1349" height="738" alt="image" src="https://github.com/user-attachments/assets/2bc4598b-0d91-4caf-a32b-f668b6e404ce" />

### 🟢 AI Search

<img width="520" height="752" alt="Pulse News AI Search" src="https://github.com/user-attachments/assets/91f210e6-f952-4964-9760-c99a5affb4ce" />

### 🟢 Kibana Analytics Dashboard

<img width="1263" height="466" alt="Pulse News Kibana Dashboard" src="https://github.com/user-attachments/assets/fa7fa74d-2ebd-4f92-ab9c-de0d7643b742" />


---

## 📜 License

Distributed under the MIT License. See `LICENSE` for more information.
