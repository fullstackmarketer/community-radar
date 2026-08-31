# 📡 Community Radar

**Turn community conversations into data-driven content strategy.**

Community Radar is an open-source toolkit that collects, analyzes, and maps developer community discussions into actionable content strategies. It scrapes real conversations from Reddit, Hacker News, Dev.to, and Bluesky — then surfaces the themes, pain points, and questions your audience is actually asking.

Built by [Sabari Vasudeo Sawant](https://github.com/sabsawan) • Apache 2.0 Licensed

---

## 🎯 What It Does

```
Scrape → Analyze → Map → Ground → Publish
```

1. **Scrape** — Collect threads from Reddit, HN, Dev.to, and Bluesky using free public APIs
2. **Analyze** — Visualize engagement, trends, themes via auto-generated dashboards
3. **Map** — Generate content strategy mapped to your campaign themes
4. **Ground** — Use actual user queries as evidence for content decisions
5. **Publish** — Data-backed content calendar with prioritization

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- `pip install requests`

### Collect Reddit Data
```bash
# Edit the config section with your keywords, then:
python collectors/reddit_collector.py
```

### Collect Hacker News Data
```bash
python collectors/hackernews_collector.py
```

### Collect Dev.to Data
```bash
python collectors/devto_collector.py
```

### Collect Bluesky Data
```bash
# Requires a free Bluesky account + App Password
export BSKY_HANDLE="your-handle.bsky.social"
export BSKY_APP_PASSWORD=[REDACTED_PASSWORD]
python collectors/bluesky_collector.py
```

## 📂 Repository Structure

```
community-radar/
├── collectors/
│   ├── reddit_collector.py      # Arctic Shift API (free, no auth)
│   ├── hackernews_collector.py  # HN Algolia API (free, no auth)
│   ├── devto_collector.py       # Forem API (free, no auth)
│   └── bluesky_collector.py     # AT Protocol (free account required)
├── examples/
│   └── agentic_kubernetes/      # Example: Agentic + Kubernetes campaign
│       └── README.md            # Results and methodology walkthrough
├── METHODOLOGY.md               # The 5-step content intelligence framework
├── LICENSE                      # Apache 2.0
└── README.md                    # You are here
```

## 🔧 How to Customize

Each collector has a **CONFIGURATION** section at the top of the file. Edit these to match your campaign:

```python
# ── CONFIGURATION ──
SEARCH_TERMS = [
    "your keyword here",
    "another keyword",
    "exact phrase search",
]

SUBREDDITS = [
    "relevantsubreddit1", "relevantsubreddit2",
]  # Leave empty [] to search all of Reddit

AFTER = "2024-01-01"   # Start date
BEFORE = "2026-12-31"  # End date
OUTPUT_FILE = "my_campaign_data.json"
```

## 📊 What You Get

Each collector outputs a JSON file with:

- **Metadata** — collection date, search config, breakdowns by term/source/year
- **Threads/stories/articles** — full titles, engagement metrics, URLs, author info
- **Deduplication** — posts found by multiple search terms are kept once

## 🧠 The Methodology

See [METHODOLOGY.md](METHODOLOGY.md) for the full 5-step framework:

1. **Define your campaign theme** — what content territory are you owning?
2. **Choose search terms** — 3-6 keyword variations covering your topic
3. **Collect multi-platform data** — Reddit (discussions), HN (builders), Dev.to (tutorials), Bluesky (real-time pulse)
4. **Analyze for themes** — engagement patterns, trending topics, pain points, questions
5. **Map to content tiers** — educational (category-defining) vs. product-focused pieces

## 🤝 Platform Comparison

| Platform | API | Auth | Best For | Volume |
|----------|-----|------|----------|--------|
| Reddit | Arctic Shift | None | Discussion, pain points, opinions | High |
| Hacker News | Algolia | None | Builder tools, open-source launches | Very High |
| Dev.to | Forem | None | Tutorials, technical how-tos | Medium |
| Bluesky | AT Protocol | Free account | Real-time pulse, thought leaders | Growing |

## ⚡ Features

- **Battle-tested pagination** — backward time-based (Reddit), page-based (HN, Dev.to), cursor-based (Bluesky)
- **Retry with exponential backoff** — handles rate limits, transient errors, 400s gracefully
- **Deduplication** — cross-term dedup by post ID
- **Ctrl+C safe** — interrupt anytime, data collected so far is saved
- **Structured logging** — timestamps and severity for debugging long runs
- **No deprecated APIs** — uses `datetime.fromtimestamp(ts, tz=timezone.utc)`, not deprecated `utcfromtimestamp`

## 📄 License

Apache 2.0 — use it, fork it, build on it. Attribution required.

## 🙏 Attribution

If you use Community Radar in your work, please credit:

```
Built with Community Radar (https://github.com/sabsawan/community-radar)
by Sabari Vasudeo Sawant
```

---

**Star ⭐ this repo if you find it useful!**
