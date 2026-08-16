import React, { useState, useRef, useEffect } from 'react';
import { Send, Bot, User, Sparkles, BookOpen, RefreshCw } from 'lucide-react';

const SUGGESTED_PROMPTS = [
  "What are the top technology breakthroughs reported today?",
  "Summarize key business and financial news updates.",
  "What is happening in world news right now?",
  "Give me a quick digest of recent sports events."
];

export default function RagChat({ onSendQuery, activeCategory }) {
  const [messages, setMessages] = useState([
    {
      id: 'welcome',
      role: 'assistant',
      content: 'Greetings. I am your AI News Assistant. Ask me any question across world affairs, tech, business, sports, science, or general knowledge, and I will search our news vector store and generate grounded answers.',
      citations: []
    }
  ]);
  const [inputQuery, setInputQuery] = useState('');
  const [isGenerating, setIsGenerating] = useState(false);
  const chatBottomRef = useRef(null);

  useEffect(() => {
    chatBottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isGenerating]);

  const handleSend = async (queryText) => {
    const text = queryText || inputQuery;
    if (!text.trim() || isGenerating) return;

    const userMsg = {
      id: Date.now().toString(),
      role: 'user',
      content: text
    };

    setMessages((prev) => [...prev, userMsg]);
    setInputQuery('');
    setIsGenerating(true);

    try {
      const history = messages
        .filter((m) => m.id !== 'welcome')
        .map((m) => ({ role: m.role, content: m.content }));

      const res = await onSendQuery(text, activeCategory, history);

      const botMsg = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: res.answer,
        citations: res.citations || [],
        model: res.model
      };

      setMessages((prev) => [...prev, botMsg]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          id: Date.now().toString(),
          role: 'assistant',
          content: 'Sorry, an error occurred while connecting to the RAG Chatbot backend.',
          citations: []
        }
      ]);
    } finally {
      setIsGenerating(false);
    }
  };

  return (
    <div className="flex flex-col h-full bg-[#faf8f3] rounded-lg border-2 border-[#d6cbba] p-4 space-y-4 shadow-sm font-serif">
      {/* Header */}
      <div className="flex items-center justify-between pb-3 border-b-2 border-[#e4dcd0]">
        <div className="flex items-center gap-2.5">
          <div className="h-8 w-8 rounded bg-[#efe9da] border border-[#d6cbba] flex items-center justify-center text-[#7c2d12]">
            <Sparkles className="h-4 w-4" />
          </div>
          <div>
            <h2 className="text-base font-bold text-[#111827]">Ask the AI Newsroom</h2>
            <p className="text-[11px] font-sans text-[#675849]">Vector Search & Gemini AI Grounded Answers</p>
          </div>
        </div>

        <button
          onClick={() => setMessages([messages[0]])}
          className="text-xs text-[#675849] hover:text-[#7c2d12] transition-colors p-1"
          title="Clear Chat History"
        >
          <RefreshCw className="h-3.5 w-3.5" />
        </button>
      </div>

      {/* Suggested Quick Prompts */}
      <div className="flex items-center gap-1.5 overflow-x-auto pb-1 scrollbar-none font-sans">
        {SUGGESTED_PROMPTS.map((prompt, idx) => (
          <button
            key={idx}
            onClick={() => handleSend(prompt)}
            disabled={isGenerating}
            className="text-[11px] bg-[#efe9da] hover:bg-[#e4dcd0] text-[#42372d] px-2.5 py-1 rounded border border-[#d6cbba] whitespace-nowrap transition-colors disabled:opacity-50 font-medium"
          >
            {prompt}
          </button>
        ))}
      </div>

      {/* Chat Messages Log */}
      <div className="flex-1 overflow-y-auto space-y-4 pr-1 max-h-[550px]">
        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`flex gap-3 ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            {msg.role === 'assistant' && (
              <div className="h-7 w-7 rounded bg-[#efe9da] border border-[#d6cbba] flex items-center justify-center text-[#7c2d12] shrink-0 font-sans">
                <Bot className="h-4 w-4" />
              </div>
            )}

            <div className={`max-w-[85%] rounded-md p-3.5 text-xs leading-relaxed space-y-2 font-serif ${
              msg.role === 'user'
                ? 'bg-[#7c2d12] text-[#faf8f3] border border-[#58200d] shadow-sm font-sans'
                : 'bg-[#fcfbfa] text-[#111827] border border-[#e4dcd0] shadow-sm'
            }`}>
              <div className="whitespace-pre-wrap">{msg.content}</div>

              {/* Citations block */}
              {msg.citations && msg.citations.length > 0 && (
                <div className="pt-2.5 border-t border-[#e4dcd0] space-y-1.5 font-sans">
                  <div className="flex items-center gap-1 text-[11px] font-bold text-[#7c2d12]">
                    <BookOpen className="h-3 w-3" />
                    <span>Cited Dispatches ({msg.citations.length}):</span>
                  </div>
                  <div className="grid grid-cols-1 gap-1">
                    {msg.citations.map((cite, cIdx) => (
                      <a
                        key={cIdx}
                        href={cite.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="flex items-center justify-between p-1.5 rounded bg-[#efe9da] hover:bg-[#e4dcd0] border border-[#d6cbba] text-[#7c2d12] hover:text-[#58200d] transition-colors text-[11px]"
                      >
                        <span className="truncate max-w-[85%] font-medium">{cite.title}</span>
                        <span className="text-[10px] text-[#675849] font-mono">[{cite.source}]</span>
                      </a>
                    ))}
                  </div>
                </div>
              )}
            </div>

            {msg.role === 'user' && (
              <div className="h-7 w-7 rounded bg-[#7c2d12] text-[#faf8f3] flex items-center justify-center shrink-0 font-sans">
                <User className="h-4 w-4" />
              </div>
            )}
          </div>
        ))}

        {isGenerating && (
          <div className="flex gap-3 items-center text-[#675849] text-xs font-sans">
            <div className="h-7 w-7 rounded bg-[#efe9da] border border-[#d6cbba] flex items-center justify-center text-[#7c2d12] animate-spin">
              <Bot className="h-4 w-4" />
            </div>
            <span>Consulting vector database & synthesizing grounded analysis...</span>
          </div>
        )}
        <div ref={chatBottomRef} />
      </div>

      {/* Input Form */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          handleSend();
        }}
        className="flex items-center gap-2 pt-2 border-t-2 border-[#e4dcd0] font-sans"
      >
        <input
          type="text"
          value={inputQuery}
          onChange={(e) => setInputQuery(e.target.value)}
          placeholder="Inquire about news, markets, world affairs, or general knowledge..."
          className="flex-1 bg-[#fcfbfa] border border-[#d6cbba] focus:border-[#7c2d12] rounded px-3.5 py-2 text-xs text-[#111827] placeholder-[#877561] outline-none transition-colors"
        />
        <button
          type="submit"
          disabled={!inputQuery.trim() || isGenerating}
          className="bg-[#7c2d12] hover:bg-[#64230e] text-[#faf8f3] font-medium p-2.5 rounded transition-all shadow border border-[#58200d] disabled:opacity-50"
        >
          <Send className="h-4 w-4" />
        </button>
      </form>
    </div>
  );
}
