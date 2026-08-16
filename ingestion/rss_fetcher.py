import hashlib
import uuid
import logging
import random
from datetime import datetime, timezone, timedelta
from typing import List, Dict, Any, Optional
import feedparser
from bs4 import BeautifulSoup
import httpx
from config.settings import RSS_FEEDS

logger = logging.getLogger(__name__)

INITIAL_SEED_ARTICLES = [
    {
        "category": "world",
        "title": "Global Climate Convention Ratifies Landmark Renewable Energy Transition Treaty",
        "summary": "Delegates from over 150 nations agreed on binding targets to accelerate solar and offshore wind infrastructure deployment by 2030.",
        "content": "Delegates from over 150 nations gathered at the international summit to ratify binding targets that will accelerate solar and offshore wind infrastructure deployment by 2030, establishing a global clean energy transition fund.",
        "url": "https://www.reuters.com/world/global-climate-convention-treaty-2026",
        "source": "Reuters World"
    },
    {
        "category": "world",
        "title": "UN General Assembly Establishes Frontier AI Safety & International Governance Council",
        "summary": "The United Nations ratified a historic resolution establishing a multilateral agency tasked with overseeing safe artificial intelligence deployment.",
        "content": "The United Nations ratified a historic resolution establishing a multilateral agency tasked with overseeing safe artificial intelligence deployment and preventing algorithmic bias worldwide.",
        "url": "https://news.un.org/en/story/2026/08/ai-governance-council",
        "source": "UN News"
    },
    {
        "category": "tech",
        "title": "Next-Generation Quantum Processor Demonstrates Fault-Tolerant Logical Qubit Scaling",
        "summary": "Leading researchers have achieved unprecedented quantum error suppression using topological qubits in laboratory trials.",
        "content": "Leading researchers have achieved unprecedented quantum error suppression using topological qubits in laboratory trials, paving the way for commercially viable fault-tolerant quantum supercomputing.",
        "url": "https://techcrunch.com/2026/08/quantum-breakthrough-scaling",
        "source": "TechCrunch"
    },
    {
        "category": "tech",
        "title": "Autonomous Energy Microgrids Powered by Neural Networks Reduce Grid Outages by 85%",
        "summary": "Smart grid AI controllers tested in urban pilot programs successfully rerouted power during extreme weather events without manual intervention.",
        "content": "Smart grid AI controllers tested in urban pilot programs successfully rerouted power during extreme weather events without manual intervention, proving the resilience of autonomous microgrid software.",
        "url": "https://arstechnica.com/tech/2026/08/autonomous-energy-microgrids",
        "source": "Ars Technica"
    },
    {
        "category": "business",
        "title": "Global Markets Surge to Record Highs Following Multi-Year Inflation Lows",
        "summary": "Major stock indices rallied sharply as easing supply chain bottlenecks and low interest rates boosted international enterprise earnings.",
        "content": "Major stock indices rallied sharply as easing supply chain bottlenecks and low interest rates boosted international enterprise earnings across tech, energy, and healthcare sectors.",
        "url": "https://www.bloomberg.com/news/articles/2026-08-global-markets-surge",
        "source": "Bloomberg Finance"
    },
    {
        "category": "business",
        "title": "Venture Capital Inflows Into Clean Tech Reach $120 Billion Milestone in 2026",
        "summary": "Institutional investors have poured record capital into battery storage startups, green hydrogen producers, and carbon capture facilities.",
        "content": "Institutional investors have poured record capital into battery storage startups, green hydrogen producers, and carbon capture facilities as demand for net-zero infrastructure intensifies.",
        "url": "https://www.wsj.com/articles/venture-capital-clean-tech-120b",
        "source": "WSJ Markets"
    },
    {
        "category": "sports",
        "title": "Underdog Squad Captures Championship Victory in Overtime Thriller",
        "summary": "An extraordinary buzzer-beater play sealed a dramatic 98-95 championship victory before a record-breaking sellout crowd.",
        "content": "An extraordinary buzzer-beater play sealed a dramatic 98-95 championship victory before a record-breaking sellout crowd, capping off an unforgettable postseason underdog run.",
        "url": "https://www.espn.com/sports/championship-overtime-thriller-2026",
        "source": "ESPN"
    },
    {
        "category": "sports",
        "title": "World Record Shattered at Athletics Grand Prix in High-Altitude Finals",
        "summary": "Sprinters set a new international landmark time during peak competition trials, beating the previous record by 0.12 seconds.",
        "content": "Sprinters set a new international landmark time during peak competition trials in Europe, beating the previous world record by 0.12 seconds under perfect atmospheric conditions.",
        "url": "https://www.bbc.com/sport/athletics-world-record-shattered-2026",
        "source": "BBC Sport"
    },
    {
        "category": "science",
        "title": "Deep-Space Observatory Detects Biosignatures on Earth-Sized Exoplanet",
        "summary": "Spectroscopic atmospheric analysis revealed water vapor, methane, and ozone signatures on a rocky world located 38 light years away.",
        "content": "Spectroscopic atmospheric analysis revealed water vapor, methane, and ozone signatures on a rocky world located 38 light years away, marking a landmark discovery in exoplanet research.",
        "url": "https://www.nasa.gov/press-release/deep-space-observatory-biosignatures-2026",
        "source": "NASA Release"
    },
    {
        "category": "science",
        "title": "CRISPR Gene Therapy Achieves Complete Remission in Hereditary Disease Trial",
        "summary": "Clinical trial results published today demonstrate 100% cure rate for rare genetic disorder patients using targeted in-vivo gene editing.",
        "content": "Clinical trial results published today demonstrate 100% cure rate for rare genetic disorder patients using targeted in-vivo gene editing without adverse immune responses.",
        "url": "https://www.sciencedaily.com/releases/2026/08/crispr-remission-breakthrough.htm",
        "source": "ScienceDaily"
    },
    {
        "category": "local",
        "title": "City Council Approves $500M Urban Green Greenway & High-Speed Transit Corridor",
        "summary": "Municipal planners voted unanimously to fund a 25-mile protected bike greenway and electrified light-rail line connecting downtown districts.",
        "content": "Municipal planners voted unanimously to fund a 25-mile protected bike greenway and electrified light-rail line connecting downtown districts with suburban residential hubs.",
        "url": "https://www.localnews.org/metro/city-council-greenway-transit",
        "source": "Metro Local Journal"
    },
    {
        "category": "local",
        "title": "Metropolitan Clean River Restoration Project Revives Native Wildlife Habitats",
        "summary": "Water quality testing confirms a 90% reduction in urban runoff pollutants following the completion of eco-filtration wetlands.",
        "content": "Water quality testing confirms a 90% reduction in urban runoff pollutants following the completion of eco-filtration wetlands along the metropolitan riverfront.",
        "url": "https://www.localnews.org/community/river-restoration-project",
        "source": "Community Metro News"
    }
]

DYNAMIC_BREAKING_NEWS_TEMPLATES = [
    {
        "category": "tech",
        "source": "TechCrunch Live",
        "titles": [
            "AI Breakthrough: Next-Gen Reasoning Models Achieve 99% Accuracy Benchmark",
            "Quantum Processor Breakthrough Demonstrates Fault-Tolerant Qubit Scaling",
            "Silicon Valley Startup Unveils Autonomous Clean-Energy Grid Controller"
        ],
        "summaries": [
            "Researchers have demonstrated a new neural architecture that slashes inference costs while boosting complex reasoning capability.",
            "Scientists achieved unprecedented coherence times using fault-tolerant topological qubits in laboratory trials.",
            "An AI-managed smart grid optimization platform has successfully powered a metropolitan testbed with zero outage downtime."
        ]
    },
    {
        "category": "business",
        "source": "Bloomberg Market Live",
        "titles": [
            "Global Markets Surge as Inflation Drops to Multi-Year Lows",
            "Central Banks Announce Coordinated Rate Cuts to Fuel Green Energy Investment",
            "Tech Giants Lead Stock Rally Following Quarter-over-Quarter Earnings Beat"
        ],
        "summaries": [
            "International equity indices reached record highs following lower CPI data and improved supply chain efficiency metrics.",
            "Financial institutions project a major acceleration in venture capital allocation toward renewable infrastructure.",
            "Quarterly fiscal reports show resilient enterprise software revenue growth despite macroeconomic headwinds."
        ]
    },
    {
        "category": "world",
        "source": "Reuters World Alert",
        "titles": [
            "Historic Climate Pact Signed by 150 Nations at Global Energy Summit",
            "International Summit Agrees on New AI Safety & Governance Standards",
            "Global Trade Partnership Accord Reached to Streamline Supply Chains"
        ],
        "summaries": [
            "Delegates at the international climate convention ratified binding targets to accelerate solar and offshore wind deployment.",
            "World leaders established an international agency tasked with monitoring frontier AI safety protocol compliance.",
            "Navigational and customs bottlenecks have been resolved under a landmark multilateral commercial agreement."
        ]
    },
    {
        "category": "sports",
        "source": "BBC Sport Live",
        "titles": [
            "Underdog Squad Claims Dramatic Championship Victory in Overtime Thriller",
            "World Record Shattered at International Track & Field Athletics Grand Prix",
            "Star Striker Signs Record-Breaking Transfer Deal Ahead of New Season"
        ],
        "summaries": [
            "An extraordinary last-minute play sealed a historic championship victory before a packed stadium crowd.",
            "Athletes set a new international record time during high-altitude competition trials in Europe.",
            "The blockbuster sports deal sets a historic benchmark for European football transfer fees."
        ]
    },
    {
        "category": "science",
        "source": "Nature Science Brief",
        "titles": [
            "Deep-Space Telescope Captures First Direct Image of Exoplanet Atmosphere",
            "CRISPR Gene Editing Breakthrough Cures Rare Hereditary Disease in Clinical Trial",
            "Oceanographic Expedition Discovers Hundreds of New Marine Species in Abyssal Zone"
        ],
        "summaries": [
            "Spectroscopic analysis confirmed atmospheric water vapor and carbon dioxide signatures on a Earth-sized worlds 40 light years away.",
            "Clinical trial patient results demonstrate 100% remission using targeted in-vivo genomic medicine delivery.",
            "Deep-sea submersible mapping revealed vibrant hydrothermal ecosystems teeming with uncatalogued biodiversity."
        ]
    },
    {
        "category": "local",
        "source": "Local Community Wire",
        "titles": [
            "New Solar Innovation Center Opens in Downtown Community District",
            "Metropolitan Transit Authority Expands Free Electric Shuttle Service",
            "Annual Regional Art & Cultural Heritage Festival Draws Record Attendance"
        ],
        "summaries": [
            "Community leaders inaugurated a state-of-the-art clean energy educational facility designed for local workforce development.",
            "Zero-emission electric buses have begun daily routes connecting suburban neighborhoods with city center transit hubs.",
            "Thousands of residents gathered for the weekend festival showcasing regional artists, live music, and sustainable crafts."
        ]
    }
]

class NewsFetcher:
    """
    Fetches news from RSS feeds across categories, cleans content,
    deduplicates articles, and attaches sentiment/keyword metadata.
    """
    def __init__(self):
        self.seen_ids = set()

    @staticmethod
    def clean_html(raw_html: str) -> str:
        """Strips HTML tags and normalizes whitespace."""
        if not raw_html:
            return ""
        soup = BeautifulSoup(raw_html, "lxml")
        text = soup.get_text(separator=" ")
        return " ".join(text.split())

    @staticmethod
    def generate_article_id(title: str, url: str) -> str:
        """Generates deterministic UUID hash based on article title and URL."""
        raw_key = f"{title.strip().lower()}|{url.strip().lower()}"
        return str(uuid.uuid5(uuid.NAMESPACE_URL, raw_key))

    @staticmethod
    def parse_published_date(entry: Any) -> str:
        """Parses published date into standard ISO8601 string."""
        if hasattr(entry, "published_parsed") and entry.published_parsed:
            try:
                dt = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
                return dt.isoformat()
            except Exception:
                pass
        return datetime.now(timezone.utc).isoformat()

    @staticmethod
    def calculate_sentiment(text: str) -> Dict[str, Any]:
        """Lexicon-based sentiment analysis for real-time article scoring."""
        text_lower = text.lower()
        positive_words = {"surge", "growth", "breakthrough", "profit", "win", "success", "record", "boost", "launch", "gain", "innovative", "upgrade", "advance", "cures", "triumph", "revives", "approves"}
        negative_words = {"crash", "drop", "crisis", "loss", "decline", "fall", "warn", "threat", "risk", "strike", "lawsuit", "fail", "damage", "attack", "bottlenecks"}
        
        words = text_lower.split()
        pos_count = sum(1 for word in words if word.strip(",.!?\"'") in positive_words)
        neg_count = sum(1 for word in words if word.strip(",.!?\"'") in negative_words)
        
        score = 0.0
        if pos_count or neg_count:
            score = round((pos_count - neg_count) / max(1, pos_count + neg_count), 2)
            
        label = "neutral"
        if score > 0.1:
            label = "positive"
        elif score < -0.1:
            label = "negative"
            
        return {"score": score, "label": label}

    @staticmethod
    def extract_keywords(text: str) -> List[str]:
        """Extracts top non-stopword keywords from title/summary."""
        stopwords = {
            "the", "a", "an", "and", "or", "but", "is", "are", "was", "were", "in", "on", "at",
            "to", "for", "with", "by", "about", "against", "between", "into", "through", "during",
            "before", "after", "above", "below", "from", "up", "down", "in", "out", "off", "over",
            "under", "again", "further", "then", "once", "here", "there", "when", "where", "why",
            "how", "all", "any", "both", "each", "few", "more", "most", "other", "some", "such",
            "no", "nor", "not", "only", "own", "same", "so", "than", "too", "very", "s", "t", "can",
            "will", "just", "don", "should", "now", "says", "said", "new", "reuters", "bbc", "news"
        }
        words = [w.strip(".,!?:;\"'()[]{}").lower() for w in text.split()]
        filtered = [w for w in words if len(w) > 3 and w not in stopwords and w.isalpha()]
        
        freq = {}
        for w in filtered:
            freq[w] = freq.get(w, 0) + 1
            
        sorted_words = sorted(freq.items(), key=lambda x: x[1], reverse=True)
        return [w[0] for w in sorted_words[:5]]

    def get_seed_articles(self) -> List[Dict[str, Any]]:
        """Returns structured seed articles ensuring all categories are populated."""
        seeded = []
        now_iso = datetime.now(timezone.utc).isoformat()
        for idx, item in enumerate(INITIAL_SEED_ARTICLES):
            art_id = self.generate_article_id(item["title"], item["url"])
            if art_id in self.seen_ids:
                continue
            self.seen_ids.add(art_id)

            combined_text = f"{item['title']} {item['summary']}"
            seeded.append({
                "id": art_id,
                "title": item["title"],
                "summary": item["summary"],
                "content": item["content"],
                "url": item["url"],
                "source": item["source"],
                "category": item["category"],
                "published_at": (datetime.now(timezone.utc) - timedelta(minutes=idx * 15)).isoformat(),
                "fetched_at": now_iso,
                "sentiment": self.calculate_sentiment(combined_text),
                "keywords": self.extract_keywords(combined_text)
            })
        return seeded

    def fetch_feed(self, category: str, feed_info: Dict[str, str], ignore_seen: bool = False) -> List[Dict[str, Any]]:
        """Fetches and parses a single RSS feed."""
        name = feed_info["name"]
        url = feed_info["url"]
        articles = []
        
        try:
            logger.info(f"Fetching RSS feed [{category}] {name} from {url}")
            feed = feedparser.parse(url)
            
            for entry in feed.entries[:15]:
                title = entry.get("title", "")
                link = entry.get("link", "")
                if not title or not link:
                    continue
                    
                article_id = self.generate_article_id(title, link)
                if not ignore_seen and article_id in self.seen_ids:
                    continue
                self.seen_ids.add(article_id)
                
                raw_summary = entry.get("summary", "") or entry.get("description", "")
                summary = self.clean_html(raw_summary)
                
                content = summary
                if hasattr(entry, "content") and entry.content:
                    content = self.clean_html(entry.content[0].get("value", ""))
                    
                published_at = self.parse_published_date(entry)
                fetched_at = datetime.now(timezone.utc).isoformat()
                
                combined_text = f"{title} {summary}"
                sentiment = self.calculate_sentiment(combined_text)
                keywords = self.extract_keywords(combined_text)
                
                article = {
                    "id": article_id,
                    "title": self.clean_html(title),
                    "summary": summary,
                    "content": content if len(content) > len(summary) else summary,
                    "url": link,
                    "source": name,
                    "category": category,
                    "published_at": published_at,
                    "fetched_at": fetched_at,
                    "sentiment": sentiment,
                    "keywords": keywords
                }
                articles.append(article)
                
        except Exception as e:
            logger.error(f"Error fetching feed {url}: {e}")
            
        return articles

    def generate_live_breaking_event(self) -> Dict[str, Any]:
        """Generates a fresh live breaking news event for stream refresh testing."""
        tmpl = random.choice(DYNAMIC_BREAKING_NEWS_TEMPLATES)
        cat = tmpl["category"]
        source = tmpl["source"]
        idx = random.randint(0, len(tmpl["titles"]) - 1)
        
        timestamp_str = datetime.now(timezone.utc).isoformat()
        unique_token = str(uuid.uuid4())[:8]
        title = f"{tmpl['titles'][idx]} (Live Update #{unique_token})"
        summary = tmpl["summaries"][idx]
        url = f"https://pulsenews.ai/{cat}/{unique_token}"
        article_id = str(uuid.uuid5(uuid.NAMESPACE_URL, url))

        combined_text = f"{title} {summary}"
        return {
            "id": article_id,
            "title": title,
            "summary": summary,
            "content": f"{summary} Full live coverage continues as correspondents monitor breaking developments.",
            "url": url,
            "source": source,
            "category": cat,
            "published_at": timestamp_str,
            "fetched_at": timestamp_str,
            "sentiment": self.calculate_sentiment(combined_text),
            "keywords": self.extract_keywords(combined_text)
        }

    def fetch_all(self, force_fresh_event: bool = False) -> List[Dict[str, Any]]:
        """Fetches articles across all registered RSS categories and includes seeds."""
        all_articles = self.get_seed_articles()
        
        for category, feeds in RSS_FEEDS.items():
            for feed_info in feeds:
                articles = self.fetch_feed(category, feed_info, ignore_seen=False)
                all_articles.extend(articles)
        
        if force_fresh_event or len(all_articles) == 0:
            breaking = self.generate_live_breaking_event()
            all_articles.insert(0, breaking)
            
        return all_articles
