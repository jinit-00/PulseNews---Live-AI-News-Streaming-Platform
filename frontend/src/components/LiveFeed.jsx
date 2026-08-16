import React from 'react';
import { ExternalLink, Clock, Tag, RefreshCw, Zap, TrendingUp, TrendingDown, Minus } from 'lucide-react';

export default function LiveFeed({ articles, onRefresh, newArticleCount, onClearNewCount, activeCategory }) {
  const getSentimentBadge = (sentiment) => {
    if (!sentiment) return null;
    const { label, score } = sentiment;
    if (label === 'positive') {
      return (
        <span className="flex items-center gap-1 text-[11px] font-sans font-semibold px-2 py-0.5 rounded bg-[#e6f4ea] text-[#137333] border border-[#ceead6]">
          <TrendingUp className="h-3 w-3" />
          <span>+{score}</span>
        </span>
      );
    }
    if (label === 'negative') {
      return (
        <span className="flex items-center gap-1 text-[11px] font-sans font-semibold px-2 py-0.5 rounded bg-[#fce8e6] text-[#c5221f] border border-[#fad2cf]">
          <TrendingDown className="h-3 w-3" />
          <span>{score}</span>
        </span>
      );
    }
    return (
      <span className="flex items-center gap-1 text-[11px] font-sans font-semibold px-2 py-0.5 rounded bg-[#f1f3f4] text-[#5f6368] border border-[#dadce0]">
        <Minus className="h-3 w-3" />
        <span>Neutral</span>
      </span>
    );
  };

  const formatDate = (isoStr) => {
    if (!isoStr) return 'Recently';
    try {
      const d = new Date(isoStr);
      return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    } catch {
      return 'Recently';
    }
  };

  return (
    <div className="flex flex-col h-full bg-[#faf8f3] rounded-lg border-2 border-[#d6cbba] p-4 space-y-4 shadow-sm font-serif">
      {/* Feed Top Header */}
      <div className="flex items-center justify-between pb-3 border-b-2 border-[#e4dcd0]">
        <div className="flex items-center gap-2">
          <div className="h-2.5 w-2.5 rounded-full bg-[#7c2d12] animate-ping" />
          <h2 className="text-lg font-bold text-[#111827]">Live Newspaper Feed</h2>
          <span className="text-xs text-[#675849] font-sans">({articles.length} stories)</span>
        </div>

        <button
          onClick={onRefresh}
          className="flex items-center gap-1.5 text-xs text-[#42372d] hover:text-[#7c2d12] bg-[#efe9da] hover:bg-[#e4dcd0] px-3 py-1.5 rounded transition-colors border border-[#d6cbba] font-sans font-medium"
        >
          <RefreshCw className="h-3.5 w-3.5" />
          <span>Refresh</span>
        </button>
      </div>

      {/* New Live Article Alert Banner */}
      {newArticleCount > 0 && (
        <button
          onClick={onClearNewCount}
          className="w-full flex items-center justify-center gap-2 py-2 px-3 rounded bg-[#7c2d12] text-[#faf8f3] text-xs font-sans font-semibold shadow border border-[#58200d] animate-pulse"
        >
          <Zap className="h-4 w-4 text-[#fcfbfa]" />
          <span>{newArticleCount} new dispatch{newArticleCount > 1 ? 'es' : ''} received in real-time!</span>
        </button>
      )}

      {/* Articles List */}
      <div className="flex-1 overflow-y-auto space-y-4 pr-1 max-h-[750px]">
        {articles.length === 0 ? (
          <div className="text-center py-12 text-[#675849] text-sm italic">
            No news dispatches currently available for "{activeCategory}".
          </div>
        ) : (
          articles.map((art) => (
            <article
              key={art.id}
              className="p-4 rounded-md bg-[#fcfbfa] hover:bg-[#faf6ed] border border-[#e4dcd0] hover:border-[#7c2d12]/50 transition-all group space-y-2.5 shadow-sm"
            >
              {/* Category, Source, Sentiment */}
              <div className="flex items-center justify-between gap-2 flex-wrap text-xs font-sans">
                <div className="flex items-center gap-2">
                  <span className="px-2 py-0.5 rounded bg-[#efe9da] text-[#7c2d12] border border-[#d6cbba] font-semibold uppercase tracking-wider text-[10px]">
                    {art.category}
                  </span>
                  <span className="text-[#52525b] font-medium">{art.source}</span>
                </div>
                <div className="flex items-center gap-2">
                  {getSentimentBadge(art.sentiment)}
                  <span className="flex items-center gap-1 text-[#71717a] text-[11px]">
                    <Clock className="h-3 w-3" />
                    {formatDate(art.published_at)}
                  </span>
                </div>
              </div>

              {/* Headline & Link */}
              <a
                href={art.url}
                target="_blank"
                rel="noopener noreferrer"
                className="block text-base font-bold text-[#111827] group-hover:text-[#7c2d12] transition-colors leading-snug font-serif"
              >
                {art.title}
                <ExternalLink className="inline ml-1.5 h-3.5 w-3.5 opacity-0 group-hover:opacity-100 transition-opacity text-[#7c2d12]" />
              </a>

              {/* Article Summary */}
              <p className="text-xs text-[#3f3f46] line-clamp-3 leading-relaxed font-serif">
                {art.summary}
              </p>

              {/* Keywords */}
              {art.keywords && art.keywords.length > 0 && (
                <div className="flex items-center gap-1.5 flex-wrap pt-1 font-sans">
                  <Tag className="h-3 w-3 text-[#a1a1aa]" />
                  {art.keywords.slice(0, 4).map((kw, i) => (
                    <span key={i} className="text-[10px] text-[#52525b] bg-[#efe9da] px-2 py-0.5 rounded border border-[#e4dcd0]">
                      #{kw}
                    </span>
                  ))}
                </div>
              )}
            </article>
          ))
        )}
      </div>
    </div>
  );
}
