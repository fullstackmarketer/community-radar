"""
Dev.to Article Collector: Agentic + Kubernetes
Pulls all articles matching agentic + kubernetes terms.
Output: JSON file with full metadata.

API: Dev.to / Forem (https://developers.forem.com/api/v1)
Endpoint: /api/articles

Usage:
  pip install requests
  python devto_agentic_k8s_collector.py
"""

import requests
import json
import time
import os
import logging
from datetime import datetime, timezone

# ──────────────────────────────────────────────────────────────
# LOGGING
# ──────────────────────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)

# ──────────────────────────────────────────────────────────────
# CONFIGURATION
# ──────────────────────────────────────────────────────────────

# Dev.to search works with tag-based browsing + keyword search
# We use both approaches for maximum coverage

SEARCH_TERMS = [
    "agentic kubernetes",
    "agentic k8s",
    "AI agents kubernetes",
    "agentic AI kubernetes",
    "agentic EKS",
    "agents kubernetes",
]

# Tags to browse (Dev.to is tag-centric)
TAGS = [
    "kubernetes", "eks", "aiagents", "agentic",
    "devops", "mlops", "llm", "ai",
]

# Date range for filtering (Dev.to doesn't have date params, we filter client-side)
AFTER = "2024-08-29"
BEFORE = "2026-08-29"
AFTER_DT = datetime.strptime(AFTER, "%Y-%m-%d").replace(tzinfo=timezone.utc)
BEFORE_DT = datetime.strptime(BEFORE, "%Y-%m-%d").replace(tzinfo=timezone.utc)

OUTPUT_FILE = "devto_agentic_kubernetes.json"
REQUEST_DELAY = 2
MAX_RETRIES = 3
RETRY_BACKOFF = 3
PER_PAGE = 30  # Dev.to max is 30

# ──────────────────────────────────────────────────────────────
# DEV.TO API CLIENT
# ──────────────────────────────────────────────────────────────

BASE_URL = "https://dev.to/api/articles"
SEARCH_URL = "https://dev.to/search/feed_content"
HEADERS = {
    "User-Agent": "ResearchCollector/1.0 (academic research)",
    "Accept": "application/json",
}


def search_articles(query):
    """
    Search Dev.to for articles matching a query using the search endpoint.
    """
    all_articles = []
    page = 0
    label = f"'{query}'"

    while True:
        params = {
            "per_page": 60,
            "page": page,
            "search_fields": query,
            "class_name": "Article",
        }

        result = _request_with_retry(SEARCH_URL, params, label)
        if result is None:
            break

        articles = result.get("result", result) if isinstance(result, dict) else result
        if isinstance(articles, dict):
            articles = articles.get("result", [])
        if not isinstance(articles, list):
            articles = []

        if not articles:
            break

        all_articles.extend(articles)
        log.info(f"    {len(all_articles)} articles | {label} (page {page})")

        if len(articles) < 60:
            break

        page += 1
        if page > 20:  # Safety cap
            break

        time.sleep(REQUEST_DELAY)

    return all_articles


def fetch_by_tag(tag):
    """
    Fetch articles by tag from Dev.to's articles endpoint.
    """
    all_articles = []
    page = 1
    label = f"tag:{tag}"

    while True:
        params = {
            "tag": tag,
            "per_page": PER_PAGE,
            "page": page,
        }

        result = _request_with_retry(BASE_URL, params, label)
        if result is None:
            break

        if not isinstance(result, list):
            break

        if not result:
            break

        all_articles.extend(result)
        log.info(f"    {len(all_articles)} articles | {label} (page {page})")

        if len(result) < PER_PAGE:
            break

        page += 1
        if page > 34:  # Cap at ~1000 articles per tag
            break

        time.sleep(REQUEST_DELAY)

    return all_articles


def _request_with_retry(url, params, label):
    """Make a request with retry logic."""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = requests.get(url, params=params, headers=HEADERS, timeout=60)

            if resp.status_code == 429:
                log.warning(f"    Rate limited. Waiting 30s...")
                time.sleep(30)
                continue

            if resp.status_code == 400:
                log.warning(f"    400 Bad Request for {label}. Skipping.")
                return None

            resp.raise_for_status()
            return resp.json()

        except requests.exceptions.HTTPError as e:
            log.error(f"    HTTP error for {label}: {e}")
            if attempt < MAX_RETRIES:
                wait = RETRY_BACKOFF * (2 ** (attempt - 1))
                time.sleep(wait)
            else:
                return None

        except requests.exceptions.RequestException as e:
            log.error(f"    Network error for {label}: {e}")
            if attempt < MAX_RETRIES:
                time.sleep(RETRY_BACKOFF)
            else:
                return None

        except json.JSONDecodeError:
            log.error(f"    JSON decode error for {label}.")
            if attempt < MAX_RETRIES:
                time.sleep(RETRY_BACKOFF)
            else:
                return None

    return None


# ──────────────────────────────────────────────────────────────
# ARTICLE NORMALIZATION
# ──────────────────────────────────────────────────────────────

def normalize_article(article, search_term):
    """Extract and normalize relevant fields from a Dev.to article."""
    # Handle both search results and API results (different shapes)
    published = article.get("published_at") or article.get("readable_publish_date") or ""
    
    return {
        "id": str(article.get("id", "")),
        "title": article.get("title", ""),
        "description": article.get("description", ""),
        "url": article.get("url") or article.get("path", ""),
        "author": article.get("user", {}).get("username", "") if isinstance(article.get("user"), dict) else str(article.get("user_id", "")),
        "reactions": article.get("public_reactions_count") or article.get("positive_reactions_count", 0),
        "comments_count": article.get("comments_count", 0),
        "reading_time_minutes": article.get("reading_time_minutes", 0),
        "published_at": published,
        "tag_list": article.get("tag_list", []),
        "search_term_matched": search_term,
    }


def is_in_date_range(article):
    """Check if article is within the target date range."""
    published = article.get("published_at", "")
    if not published:
        return True  # Include if no date
    try:
        # Handle various date formats
        for fmt in ["%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S.%fZ", "%Y-%m-%d"]:
            try:
                dt = datetime.strptime(published[:26], fmt).replace(tzinfo=timezone.utc)
                return AFTER_DT <= dt <= BEFORE_DT
            except ValueError:
                continue
        return True  # Include if can't parse
    except Exception:
        return True


def is_relevant(article, query_terms):
    """Check if article content is relevant to agentic + kubernetes."""
    text = f"{article.get('title','')} {article.get('description','')}".lower()
    tags = [t.lower() if isinstance(t, str) else "" for t in (article.get("tag_list") or [])]
    combined = text + " " + " ".join(tags)

    # Must have at least one agentic signal AND one kubernetes signal
    agentic = any(w in combined for w in ["agentic", "ai agent", "agent", "llm", "mcp"])
    k8s = any(w in combined for w in ["kubernetes", "k8s", "eks", "container", "cluster", "pod", "helm"])

    return agentic and k8s


# ──────────────────────────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("Dev.to Article Collector")
    print("Topics: Agentic + Kubernetes")
    print(f"Date range: {AFTER} to {BEFORE}")
    print(f"API: Dev.to / Forem")
    print("=" * 60)

    all_results = []
    seen_ids = set()
    skipped_queries = []

    try:
        # Phase 1: Keyword search
        print("\n▶ Phase 1: Keyword search")
        for i, term in enumerate(SEARCH_TERMS, 1):
            print(f"\n  [{i}/{len(SEARCH_TERMS)}] Searching: '{term}'")
            articles = search_articles(term)

            if articles is None:
                skipped_queries.append(term)
                continue

            new_count = 0
            for article in articles:
                normalized = normalize_article(article, term)
                if normalized["id"] and normalized["id"] not in seen_ids:
                    if is_in_date_range(normalized):
                        all_results.append(normalized)
                        seen_ids.add(normalized["id"])
                        new_count += 1
            print(f"  → {len(articles)} total, {new_count} new unique (in date range)")

        # Phase 2: Tag browsing + relevance filter
        print("\n▶ Phase 2: Tag browsing (with relevance filter)")
        for i, tag in enumerate(TAGS, 1):
            print(f"\n  [{i}/{len(TAGS)}] Browsing tag: #{tag}")
            articles = fetch_by_tag(tag)

            if articles is None:
                continue

            new_count = 0
            for article in articles:
                normalized = normalize_article(article, f"tag:{tag}")
                if normalized["id"] and normalized["id"] not in seen_ids:
                    if is_in_date_range(normalized) and is_relevant(article, SEARCH_TERMS):
                        all_results.append(normalized)
                        seen_ids.add(normalized["id"])
                        new_count += 1
            print(f"  → {len(articles)} total, {new_count} relevant & new")

    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted! Saving what we have so far...")

    # ── Sort and summarize ──
    all_results.sort(key=lambda x: x.get("reactions", 0), reverse=True)

    print("\n" + "=" * 60)
    print("COLLECTION COMPLETE")
    print(f"Total unique articles: {len(all_results)}")

    print("\nBy search term:")
    term_counts = {}
    for r in all_results:
        t = r["search_term_matched"]
        term_counts[t] = term_counts.get(t, 0) + 1
    for t, c in sorted(term_counts.items(), key=lambda x: -x[1]):
        print(f"  {t}: {c}")

    print("\nTop 10 by reactions:")
    for r in sorted(all_results, key=lambda x: -(x.get("reactions") or 0))[:10]:
        print(f"  [{r.get('reactions',0)}❤️ {r.get('comments_count',0)}💬] {r.get('title','')[:80]}")

    # ── Save JSON ──
    output = {
        "metadata": {
            "source": "Dev.to (Forem API)",
            "collection_date": datetime.now(timezone.utc).isoformat(),
            "date_range": {"after": AFTER, "before": BEFORE},
            "search_terms": SEARCH_TERMS,
            "tags_browsed": TAGS,
            "total_unique_articles": len(all_results),
            "breakdown_by_term": term_counts,
        },
        "articles": all_results,
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    file_size_mb = os.path.getsize(OUTPUT_FILE) / 1024 / 1024
    print(f"\n✓ Saved to: {OUTPUT_FILE}")
    print(f"  File size: ~{file_size_mb:.1f} MB")
    print("=" * 60)


if __name__ == "__main__":
    main()
