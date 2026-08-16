import React, { useState, useEffect, useRef } from 'react';
import Header from './components/Header';
import CategoryNav from './components/CategoryNav';
import LiveFeed from './components/LiveFeed';
import RagChat from './components/RagChat';
import AnalyticsDashboard from './components/AnalyticsDashboard';
import { Radio, BarChart3 } from 'lucide-react';

const API_BASE = 'http://localhost:8000';
const WS_BASE = 'ws://localhost:8000';

export default function App() {
  const [activeTab, setActiveTab] = useState('stream'); // 'stream' or 'analytics'
  const [activeCategory, setActiveCategory] = useState('all');
  const [articles, setArticles] = useState([]);
  const [newArticleCount, setNewArticleCount] = useState(0);
  const [health, setHealth] = useState(null);
  const [analyticsSummary, setAnalyticsSummary] = useState(null);
  const [isFetching, setIsFetching] = useState(false);
  const wsRef = useRef(null);

  // Fetch Service Health
  const fetchHealth = async () => {
    try {
      const res = await fetch(`${API_BASE}/health`);
      const data = await res.json();
      setHealth(data);
    } catch (e) {
      console.error('Health fetch error:', e);
    }
  };

  // Fetch Latest News Feed
  const fetchNews = async (category = activeCategory) => {
    try {
      const res = await fetch(`${API_BASE}/news?category=${category}&limit=30`);
      const data = await res.json();
      setArticles(data.articles || []);
    } catch (e) {
      console.error('News fetch error:', e);
    }
  };

  // Fetch Analytics Summary
  const fetchAnalytics = async () => {
    try {
      const res = await fetch(`${API_BASE}/analytics/summary`);
      const data = await res.json();
      setAnalyticsSummary(data);
    } catch (e) {
      console.error('Analytics fetch error:', e);
    }
  };

  // Trigger Manual Ingestion
  const handleTriggerFetch = async () => {
    setIsFetching(true);
    try {
      await fetch(`${API_BASE}/news/trigger-fetch`, { method: 'POST' });
      setTimeout(() => {
        fetchNews(activeCategory);
        fetchAnalytics();
        fetchHealth();
        setIsFetching(false);
      }, 2000);
    } catch (e) {
      setIsFetching(false);
    }
  };

  // RAG Chatbot Request Handler
  const handleSendRagQuery = async (query, category, history) => {
    const res = await fetch(`${API_BASE}/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        query,
        category: category || activeCategory,
        chat_history: history
      })
    });
    return await res.json();
  };

  // Setup WebSocket Connection
  useEffect(() => {
    fetchHealth();
    fetchNews(activeCategory);
    fetchAnalytics();

    // Connect WebSocket
    const wsUrl = `${WS_BASE}/ws/news?category=${activeCategory}`;
    const ws = new WebSocket(wsUrl);
    wsRef.current = ws;

    ws.onopen = () => {
      console.log(`Connected to Live News WebSocket [category=${activeCategory}]`);
    };

    ws.onmessage = (event) => {
      try {
        const payload = JSON.parse(event.data);
        if (payload.type === 'NEW_ARTICLE' && payload.article) {
          const newArt = payload.article;
          setArticles((prev) => {
            if (prev.some((a) => a.id === newArt.id)) return prev;
            return [newArt, ...prev];
          });
          setNewArticleCount((c) => c + 1);
        } else if (payload.type === 'INITIAL_FEED' && payload.articles) {
          setArticles(payload.articles);
        }
      } catch (err) {
        console.error('WebSocket payload error:', err);
      }
    };

    ws.onclose = () => {
      console.log('WebSocket connection closed.');
    };

    return () => {
      ws.close();
    };
  }, [activeCategory]);

  return (
    <div className="min-h-screen flex flex-col bg-[#f7f4eb] text-[#111827] font-serif">
      {/* Newspaper Header Bar */}
      <Header
        health={health}
        onTriggerFetch={handleTriggerFetch}
        isFetching={isFetching}
      />

      {/* Main Layout Container */}
      <main className="flex-1 max-w-7xl w-full mx-auto p-4 lg:p-6 space-y-4">
        {/* Navigation & Section Tab Selector */}
        <div className="flex flex-wrap items-center justify-between gap-4 bg-[#faf8f3] p-3 rounded-lg border-2 border-[#d6cbba] shadow-sm">
          <CategoryNav
            activeCategory={activeCategory}
            onSelectCategory={(cat) => {
              setActiveCategory(cat);
              setNewArticleCount(0);
            }}
            articleCounts={analyticsSummary?.categories}
          />

          {/* View Switcher */}
          <div className="flex items-center p-1 rounded bg-[#efe9da] border border-[#d6cbba] text-xs font-sans font-medium">
            <button
              onClick={() => setActiveTab('stream')}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded transition-all ${
                activeTab === 'stream'
                  ? 'bg-[#7c2d12] text-[#faf8f3] font-semibold shadow-sm'
                  : 'text-[#42372d] hover:text-[#111827]'
              }`}
            >
              <Radio className="h-3.5 w-3.5" />
              <span>Live Stream & AI Newsroom</span>
            </button>

            <button
              onClick={() => setActiveTab('analytics')}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded transition-all ${
                activeTab === 'analytics'
                  ? 'bg-[#7c2d12] text-[#faf8f3] font-semibold shadow-sm'
                  : 'text-[#42372d] hover:text-[#111827]'
              }`}
            >
              <BarChart3 className="h-3.5 w-3.5" />
              <span>Editorial Analytics</span>
            </button>
          </div>
        </div>

        {/* Tab 1: Live Stream & AI RAG Chat */}
        {activeTab === 'stream' && (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
            {/* Left Panel: Live Stream Feed */}
            <div className="lg:col-span-7 h-[750px]">
              <LiveFeed
                articles={articles}
                onRefresh={() => {
                  fetchNews(activeCategory);
                  setNewArticleCount(0);
                }}
                newArticleCount={newArticleCount}
                onClearNewCount={() => setNewArticleCount(0)}
                activeCategory={activeCategory}
              />
            </div>

            {/* Right Panel: RAG AI Chatbot */}
            <div className="lg:col-span-5 h-[750px]">
              <RagChat
                onSendQuery={handleSendRagQuery}
                activeCategory={activeCategory}
              />
            </div>
          </div>
        )}

        {/* Tab 2: Analytics Dashboard */}
        {activeTab === 'analytics' && (
          <AnalyticsDashboard
            summary={analyticsSummary}
            kibanaUrl={health?.elasticsearch_connected ? 'http://localhost:5601' : null}
          />
        )}
      </main>

      {/* Footer */}
      <footer className="border-t-2 border-[#d6cbba] bg-[#faf8f3] py-4 px-6 text-center text-xs font-serif text-[#675849]">
        The Pulse Herald — Real-Time Event-Driven Newspaper Engine powered by Apache Kafka, Qdrant Vector Search, Elasticsearch, WebSockets, and Gemini RAG.
      </footer>
    </div>
  );
}
