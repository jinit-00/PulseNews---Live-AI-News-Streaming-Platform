import React from 'react';
import { RefreshCw, Zap } from 'lucide-react';

export default function Header({ health, onTriggerFetch, isFetching }) {
  const currentDate = new Date().toLocaleDateString('en-US', {
    weekday: 'long',
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  });

  return (
    <header className="border-b-2 border-[#d6cbba] bg-[#faf8f3] text-[#111827] sticky top-0 z-50 px-4 lg:px-8 py-3.5 shadow-sm">
      <div className="max-w-7xl mx-auto flex flex-wrap items-center justify-between gap-4">
        {/* Newspaper Masthead */}
        <div className="flex items-center gap-3.5">
          <div className="h-11 w-11 rounded-lg bg-[#7c2d12] text-[#f7f4eb] flex items-center justify-center shadow-md border border-[#58200d]">
            <Zap className="h-6 w-6" />
          </div>
          <div>
            <div className="flex items-center gap-2.5">
              <h1 className="text-2xl lg:text-3xl font-serif font-bold tracking-tight text-[#111827]">
                FlashFeed AI
              </h1>
              <span className="text-[10px] font-sans font-semibold px-2 py-0.5 rounded bg-[#e4dcd0] text-[#42372d] border border-[#d6cbba] uppercase tracking-wider">
                Distributed Real-Time Edition
              </span>
            </div>
            <p className="text-xs font-serif italic text-[#675849] hidden sm:block">
              {currentDate} — Real-Time Kafka News Stream & RAG Conversational Analytics
            </p>
          </div>
        </div>

        {/* Action Controls */}
        <div className="flex items-center gap-3">
          <button
            onClick={onTriggerFetch}
            disabled={isFetching}
            className="flex items-center gap-1.5 px-4 py-2 rounded bg-[#7c2d12] hover:bg-[#64230e] text-[#faf8f3] font-sans font-medium text-xs transition-all shadow border border-[#58200d] active:scale-95 disabled:opacity-50"
            title="Trigger immediate RSS fetch cycle"
          >
            <RefreshCw className={`h-3.5 w-3.5 ${isFetching ? 'animate-spin' : ''}`} />
            <span>{isFetching ? 'Fetching...' : 'Fetch News'}</span>
          </button>
        </div>
      </div>
    </header>
  );
}
