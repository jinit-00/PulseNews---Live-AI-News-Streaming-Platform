import React from 'react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { BarChart3, PieChart as PieIcon, Hash, ExternalLink } from 'lucide-react';

const SENTIMENT_COLORS = {
  positive: '#15803d',
  neutral: '#64748b',
  negative: '#b91c1c'
};

export default function AnalyticsDashboard({ summary, kibanaUrl }) {
  const categories = summary?.categories || {};
  const sentiments = summary?.sentiments || { positive: 0, neutral: 0, negative: 0 };
  const trending = summary?.trending_keywords || {};
  const totalArticles = summary?.total_articles || 0;

  const categoryData = Object.entries(categories).map(([key, value]) => ({
    name: key.toUpperCase(),
    count: value
  }));

  const sentimentData = Object.entries(sentiments).map(([key, value]) => ({
    name: key.toUpperCase(),
    value: value,
    color: SENTIMENT_COLORS[key.toLowerCase()] || '#64748b'
  }));

  const keywordsList = Object.entries(trending).slice(0, 15);

  return (
    <div className="space-y-6 font-serif">
      {/* Top Banner */}
      <div className="flex items-center justify-between p-4 rounded-lg bg-[#faf8f3] border-2 border-[#d6cbba] shadow-sm">
        <div>
          <h2 className="text-lg font-bold text-[#111827] flex items-center gap-2">
            <BarChart3 className="h-5 w-5 text-[#7c2d12]" />
            Real-Time Editorial Stream Intelligence
          </h2>
          <p className="text-xs text-[#675849] font-sans">
            Total Articles Processed & Indexed: <span className="font-mono text-[#7c2d12] font-bold">{totalArticles}</span>
          </p>
        </div>

        {kibanaUrl && (
          <a
            href={kibanaUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-center gap-1.5 px-3 py-1.5 rounded bg-[#efe9da] hover:bg-[#e4dcd0] text-[#7c2d12] text-xs font-sans font-semibold border border-[#d6cbba] transition-colors"
          >
            <span>Open Kibana Console</span>
            <ExternalLink className="h-3.5 w-3.5" />
          </a>
        )}
      </div>

      {/* Grid Charts */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Category Volume Bar Chart */}
        <div className="p-4 rounded-lg bg-[#faf8f3] border-2 border-[#d6cbba] space-y-3 shadow-sm">
          <div className="flex items-center gap-2 text-sm font-bold text-[#111827]">
            <BarChart3 className="h-4 w-4 text-[#7c2d12]" />
            <span>Dispatch Volume by Section</span>
          </div>
          <div className="h-56 font-sans">
            {categoryData.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={categoryData}>
                  <XAxis dataKey="name" stroke="#675849" fontSize={11} />
                  <YAxis stroke="#675849" fontSize={11} />
                  <Tooltip
                    contentStyle={{ backgroundColor: '#faf8f3', borderColor: '#d6cbba', borderRadius: '4px', fontSize: '12px', color: '#111827' }}
                  />
                  <Bar dataKey="count" fill="#7c2d12" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-full flex items-center justify-center text-xs text-[#675849] italic">
                No section data available yet. Click "Fetch News".
              </div>
            )}
          </div>
        </div>

        {/* Sentiment Analysis Donut Chart */}
        <div className="p-4 rounded-lg bg-[#faf8f3] border-2 border-[#d6cbba] space-y-3 shadow-sm">
          <div className="flex items-center gap-2 text-sm font-bold text-[#111827]">
            <PieIcon className="h-4 w-4 text-[#15803d]" />
            <span>Tone & Sentiment Breakdown</span>
          </div>
          <div className="h-56 flex items-center justify-center font-sans">
            {sentimentData.some(d => d.value > 0) ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={sentimentData}
                    cx="50%"
                    cy="50%"
                    innerRadius={45}
                    outerRadius={75}
                    paddingAngle={5}
                    dataKey="value"
                  >
                    {sentimentData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{ backgroundColor: '#faf8f3', borderColor: '#d6cbba', borderRadius: '4px', fontSize: '12px', color: '#111827' }}
                  />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-full flex items-center justify-center text-xs text-[#675849] italic">
                No sentiment data available.
              </div>
            )}
          </div>
          <div className="flex justify-center gap-4 text-xs font-sans font-medium text-[#675849]">
            <div className="flex items-center gap-1">
              <div className="h-2.5 w-2.5 rounded-full bg-[#15803d]" />
              <span>Positive</span>
            </div>
            <div className="flex items-center gap-1">
              <div className="h-2.5 w-2.5 rounded-full bg-[#64748b]" />
              <span>Neutral</span>
            </div>
            <div className="flex items-center gap-1">
              <div className="h-2.5 w-2.5 rounded-full bg-[#b91c1c]" />
              <span>Negative</span>
            </div>
          </div>
        </div>
      </div>

      {/* Trending Keywords */}
      <div className="p-4 rounded-lg bg-[#faf8f3] border-2 border-[#d6cbba] space-y-3 shadow-sm font-sans">
        <div className="flex items-center gap-2 text-sm font-bold text-[#111827]">
          <Hash className="h-4 w-4 text-[#7c2d12]" />
          <span>Top Editorial Topics & Keywords</span>
        </div>
        {keywordsList.length > 0 ? (
          <div className="flex flex-wrap gap-2">
            {keywordsList.map(([kw, count], idx) => (
              <div
                key={idx}
                className="flex items-center gap-1.5 px-3 py-1.5 rounded bg-[#efe9da] border border-[#d6cbba] text-xs font-medium text-[#42372d]"
              >
                <span className="text-[#7c2d12] font-semibold">#{kw}</span>
                <span className="px-1.5 py-0.2 rounded bg-[#e4dcd0] text-[#675849] font-mono text-[10px]">
                  {count}
                </span>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-xs text-[#675849] italic">No keywords extracted yet.</div>
        )}
      </div>
    </div>
  );
}
