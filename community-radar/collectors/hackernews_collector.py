"""
Hacker News Thread Collector: Agentic + Kubernetes
Pulls all stories and comments matching agentic + kubernetes terms.
Output: JSON file with full metadata.

API: HN Algolia (https://hn.algolia.com/api)
Endpoint: /api/v1/search_by_date

Usage:
  pip install requests
  python hackernews_agentic_k8s_collector.py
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

SEARCH_TERMS = [
    "agentic kubernetes",
    "agentic k8s",
    "AI agents kubernetes",
    "agentic AI kubernetes",
    "agentic EKS",
    "agents on kubernetes",
]

# Date range: August 2024 – August 2026 (last 2 years)
# HN Algolia uses Unix timestamps for date filtering
AFTER = "2024-08-29"
BEFORE = "2026-08-29"
AFTER_TS = int(datetime.strptime(AFTER, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())
BEFORE_TS = int(datetime.strptime(BEFORE, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())

OUTPUT_FILE = "hackernews_agentic_kubernetes.json"
REQUEST_DELAY = 1        # HN Algolia is generous — 10K req/hour
HITS_PER_PAGE = 200      # Max is 1000, but 200 is safer
MAX_RETRIES = 3
RETRY_BACKOFF = 3

# ──────────────────────────────────────────────────────────────
# HN ALGOLIA API CLIENT
# ──────────────────────────────────────────────────────────────

BASE_URL = "https://hn.algolia.com/api/v1/search_by_date"
HEADERS = {"User-Agent": "ResearchCollector/1.0 (academic research)"}


def fetch_stories(query):
    """
    Fetch all stories matching a query from HN Algolia with page-based pagination.
    """
    all_hits = []
    page = 0
    label = f"'{query}'"

    while True:
        params = {
            "query": query,
            "tags": "story",
            "numericFilters": f"created_at_i>{AFTER_TS},created_at_i<{BEFORE_TS}",
            "hitsPerPage": HITS_PER_PAGE,
            "page": page,
        }

        result = _request_with_retry(params, label)
        if result is None:
            break

        hits = result.get("hits", [])
        if not hits:
            break

        all_hits.extend(hits)
        log.info(f"    {len(all_hits)} stories | {label} (page {page})")

        # Check if more pages
        nb_pages = result.get("nbPages", 0)
        if page + 1 >= nb_pages:
            break

        page += 1
        time.sleep(REQUEST_DELAY)

    return all_hits


def _request_with_retry(params, label):
    """Make a request with retry logic."""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = requests.get(BASE_URL, params=params, headers=HEADERS, timeout=60)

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
                log.info(f"    Retrying in {wait}s (attempt {attempt}/{MAX_RETRIES})...")
                time.sleep(wait)
            else:
                return None

        except requests.exceptions.RequestException as e:
            log.error(f"    Network error for {label}: {e}")
            if attempt < MAX_RETRIES:
                wait = RETRY_BACKOFF * (2 ** (attempt - 1))
                time.sleep(wait)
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
# POST NORMALIZATION
# ──────────────────────────────────────────────────────────────

def normalize_story(hit, search_term):
    """Extract and normalize relevant fields from an HN story."""
    created_at = hit.get("created_at", "")
    created_utc = hit.get("created_at_i", 0)

    return {
        "id": hit.get("objectID"),
        "title": hit.get("title"),
        "url": hit.get("url"),
        "author": hit.get("author"),
        "points": hit.get("points", 0),
        "num_comments": hit.get("num_comments", 0),
        "created_utc": created_utc,
        "created_date": created_at,
        "story_text": (hit.get("story_text") or "")[:3000],
        "hn_url": f"https://news.ycombinator.com/item?id={hit.get('objectID', '')}",
        "search_term_matched": search_term,
    }


# ──────────────────────────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("Hacker News Thread Collector")
    print("Topics: Agentic + Kubernetes")
    print(f"Date range: {AFTER} to {BEFORE}")
    print(f"API: HN Algolia /api/v1/search_by_date")
    print("=" * 60)

    all_results = []
    seen_ids = set()
    skipped_queries = []

    try:
        for i, term in enumerate(SEARCH_TERMS, 1):
            print(f"\n  [{i}/{len(SEARCH_TERMS)}] Searching: '{term}'")
            hits = fetch_stories(term)

            if hits is None:
                skipped_queries.append(term)
                continue

            new_count = 0
            for hit in hits:
                normalized = normalize_story(hit, term)
                if normalized["id"] and normalized["id"] not in seen_ids:
                    all_results.append(normalized)
                    seen_ids.add(normalized["id"])
                    new_count += 1
            print(f"  → {len(hits)} total, {new_count} new unique")

    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted! Saving what we have so far...")

    # ── Sort and summarize ──
    all_results.sort(key=lambda x: x.get("created_utc", 0), reverse=True)

    print("\n" + "=" * 60)
    print("COLLECTION COMPLETE")
    print(f"Total unique stories: {len(all_results)}")

    if skipped_queries:
        print(f"\nSkipped queries: {len(skipped_queries)}")

    print("\nBy search term:")
    term_counts = {}
    for r in all_results:
        t = r["search_term_matched"]
        term_counts[t] = term_counts.get(t, 0) + 1
    for t, c in sorted(term_counts.items(), key=lambda x: -x[1]):
        print(f"  {t}: {c}")

    print("\nTop 10 by points:")
    for r in sorted(all_results, key=lambda x: -(x.get("points") or 0))[:10]:
        print(f"  [{r.get('points',0)}⬆ {r.get('num_comments',0)}💬] {r.get('title','')[:80]}")

    # ── Save JSON ──
    output = {
        "metadata": {
            "source": "Hacker News (Algolia API)",
            "collection_date": datetime.now(timezone.utc).isoformat(),
            "date_range": {"after": AFTER, "before": BEFORE},
            "search_terms": SEARCH_TERMS,
            "total_unique_stories": len(all_results),
            "breakdown_by_term": term_counts,
        },
        "stories": all_results,
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    file_size_mb = os.path.getsize(OUTPUT_FILE) / 1024 / 1024
    print(f"\n✓ Saved to: {OUTPUT_FILE}")
    print(f"  File size: ~{file_size_mb:.1f} MB")
    print("=" * 60)


if __name__ == "__main__":
    main()
