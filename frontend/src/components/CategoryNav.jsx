import React from 'react';
import { Globe, Cpu, TrendingUp, Trophy, Atom, Newspaper, MapPin } from 'lucide-react';

const CATEGORIES = [
  { id: 'all', label: 'All News', icon: Newspaper },
  { id: 'world', label: 'World Affairs', icon: Globe },
  { id: 'tech', label: 'Technology', icon: Cpu },
  { id: 'business', label: 'Business & Markets', icon: TrendingUp },
  { id: 'sports', label: 'Sports', icon: Trophy },
  { id: 'science', label: 'Science & Space', icon: Atom },
  { id: 'local', label: 'Local Metro', icon: MapPin }
];

export default function CategoryNav({ activeCategory, onSelectCategory, articleCounts }) {
  return (
    <div className="flex items-center gap-2 overflow-x-auto pb-1 scrollbar-none font-serif">
      {CATEGORIES.map((cat) => {
        const Icon = cat.icon;
        const isActive = activeCategory === cat.id;
        const count = articleCounts?.[cat.id] || null;

        return (
          <button
            key={cat.id}
            onClick={() => onSelectCategory(cat.id)}
            className={`flex items-center gap-2 px-3.5 py-2 rounded text-xs font-semibold transition-all whitespace-nowrap border ${
              isActive
                ? 'bg-[#7c2d12] text-[#faf8f3] border-[#58200d] shadow-sm'
                : 'bg-[#faf8f3] text-[#42372d] border-[#d6cbba] hover:bg-[#efe9da] hover:text-[#111827]'
            }`}
          >
            <Icon className={`h-3.5 w-3.5 ${isActive ? 'text-[#f7f4eb]' : 'text-[#877561]'}`} />
            <span>{cat.label}</span>
            {count !== null && (
              <span className={`px-1.5 py-0.2 text-[10px] rounded font-sans font-medium ${
                isActive ? 'bg-[#58200d] text-[#f7f4eb]' : 'bg-[#e4dcd0] text-[#675849]'
              }`}>
                {count}
              </span>
            )}
          </button>
        );
      })}
    </div>
  );
}
