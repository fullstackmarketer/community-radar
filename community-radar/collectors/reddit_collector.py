"""
Reddit Thread Collector: Elastic Beanstalk, Heroku & PaaS
Pulls all threads from the last 3 years across key subreddits.
Output: JSON file with full metadata.

API: Arctic Shift (https://arctic-shift.photon-reddit.com)
Endpoint: /api/posts/search

Usage:
  pip install requests
  python reddit_collector.py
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
    "elastic beanstalk",
    "AWS Elastic Beanstalk",
    "elasticbeanstalk",
    "heroku",
    "PaaS",
    "platform as a service",
]

SUBREDDITS = [
    "aws", "devops", "webdev", "sysadmin", "programming",
    "serverless", "node", "django", "rails", "laravel",
    "dotnet", "java", "Python", "kubernetes", "docker",
    "startups", "SaaS", "learnprogramming",
]

# Date range: July 2023 – July 2026
AFTER = "2023-07-01"
BEFORE = "2026-07-29"

OUTPUT_FILE = "reddit_elastic_beanstalk_heroku_paas.json"
REQUEST_DELAY = 2        # seconds between requests (be polite)
BATCH_SIZE = 100         # max per Arctic Shift docs is 100
MAX_RETRIES = 3          # retries on transient failures
RETRY_BACKOFF = 5        # base seconds for exponential backoff

# ──────────────────────────────────────────────────────────────
# ARCTIC SHIFT API CLIENT
# ──────────────────────────────────────────────────────────────

BASE_URL = "https://arctic-shift.photon-reddit.com/api/posts/search"
HEADERS = {"User-Agent": "ResearchCollector/1.0 (academic research)"}


def fetch_posts(query, subreddit=None):
    """
    Fetch all posts from Arctic Shift /api/posts/search with backward pagination.

    Key API details (from docs):
      - Endpoint: /api/posts/search
      - Params: query, subreddit, after, before, limit, sort
      - sort: "asc" or "desc" (sorts by created_utc)
      - limit: 1-100 (or "auto" for up to 1000)
      - Keyword search: Word1 Word2 = AND; "Word1 Word2" = phrase;
        Word1 OR Word2; Word1 -Word2
    """
    all_posts = []
    current_before = BEFORE
    label = f"'{query}'" + (f" r/{subreddit}" if subreddit else "")

    while True:
        params = {
            "query": query,
            "after": AFTER,
            "before": current_before,
            "limit": BATCH_SIZE,
            "sort": "desc",
        }
        if subreddit:
            params["subreddit"] = subreddit

        posts = _request_with_retry(params, label)
        if posts is None:
            # Unrecoverable error — stop paginating this query
            break

        if not posts:
            break

        all_posts.extend(posts)
        log.info(f"    {len(all_posts)} posts | {label}")

        # Paginate backward: use the last post's created_utc as new 'before'
        last_utc = posts[-1].get("created_utc")
        if last_utc:
            new_before = datetime.fromtimestamp(
                last_utc, tz=timezone.utc
            ).strftime("%Y-%m-%dT%H:%M:%S")
            if new_before == current_before:
                # No progress — avoid infinite loop
                log.warning(
                    f"    Pagination stalled at {new_before} for {label}; "
                    f"last batch had {len(posts)} posts. Moving on."
                )
                break
            current_before = new_before
        else:
            break

        # If we got fewer than BATCH_SIZE, we've reached the end
        if len(posts) < BATCH_SIZE:
            break

        time.sleep(REQUEST_DELAY)

    return all_posts


def _request_with_retry(params, label):
    """
    Make a single Arctic Shift request with retry logic.

    Returns:
        list[dict] — posts on success
        None       — on unrecoverable failure (caller should stop paginating)
    """
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = requests.get(
                BASE_URL, params=params, headers=HEADERS, timeout=60
            )

            # Handle rate limiting
            if resp.status_code == 429:
                reset_secs = int(resp.headers.get("X-RateLimit-Reset", 30))
                log.warning(f"    Rate limited. Waiting {reset_secs}s...")
                time.sleep(reset_secs + 1)
                continue  # retry doesn't count against MAX_RETRIES

            resp.raise_for_status()
            data = resp.json()

            # Defensive response parsing with shape logging
            posts = _extract_posts(data, label)
            return posts

        except requests.exceptions.HTTPError as e:
            log.error(f"    HTTP error for {label}: {e}")
            if attempt < MAX_RETRIES:
                wait = RETRY_BACKOFF * (2 ** (attempt - 1))
                log.info(f"    Retrying in {wait}s (attempt {attempt}/{MAX_RETRIES})...")
                time.sleep(wait)
            else:
                log.error(f"    Max retries reached for {label}. Skipping.")
                return None

        except requests.exceptions.RequestException as e:
            log.error(f"    Network error for {label}: {e}")
            if attempt < MAX_RETRIES:
                wait = RETRY_BACKOFF * (2 ** (attempt - 1))
                log.info(f"    Retrying in {wait}s (attempt {attempt}/{MAX_RETRIES})...")
                time.sleep(wait)
            else:
                log.error(f"    Max retries reached for {label}. Skipping.")
                return None

        except json.JSONDecodeError:
            log.error(f"    JSON decode error for {label}.")
            if attempt < MAX_RETRIES:
                wait = RETRY_BACKOFF * (2 ** (attempt - 1))
                log.info(f"    Retrying in {wait}s (attempt {attempt}/{MAX_RETRIES})...")
                time.sleep(wait)
            else:
                return None

    return None


def _extract_posts(data, label):
    """
    Safely extract the posts list from the API response.
    Logs a warning if the response shape is unexpected.
    """
    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        if "data" in data and isinstance(data["data"], list):
            return data["data"]
        if "data" in data and isinstance(data["data"], dict):
            inner = data["data"].get("data", [])
            if isinstance(inner, list):
                return inner

        # Unexpected dict shape — log it so we can adapt
        keys = list(data.keys())[:10]
        log.warning(
            f"    Unexpected response shape for {label}. "
            f"Top-level keys: {keys}. Returning empty."
        )
        return []

    log.warning(f"    Response is neither list nor dict for {label}. Returning empty.")
    return []


# ──────────────────────────────────────────────────────────────
# POST NORMALIZATION
# ──────────────────────────────────────────────────────────────

def normalize_post(post, search_term):
    """Extract and normalize relevant fields from a post."""
    created_utc = int(post.get("created_utc", 0))
    permalink = post.get("permalink", "")
    if permalink and not permalink.startswith("http"):
        permalink = f"https://reddit.com{permalink}"

    return {
        "id": post.get("id"),
        "title": post.get("title"),
        "selftext": (post.get("selftext") or "")[:3000],
        "subreddit": post.get("subreddit"),
        "author": post.get("author"),
        "score": post.get("score", 0),
        "num_comments": post.get("num_comments", 0),
        "created_utc": created_utc,
        "created_date": (
            datetime.fromtimestamp(created_utc, tz=timezone.utc).isoformat()
            if created_utc
            else None
        ),
        "url": post.get("url"),
        "permalink": permalink,
        "upvote_ratio": post.get("upvote_ratio"),
        "link_flair_text": post.get("link_flair_text"),
        "search_term_matched": search_term,
    }


# ──────────────────────────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("Reddit Thread Collector")
    print("Topics: Elastic Beanstalk, Heroku, PaaS")
    print(f"Date range: {AFTER} to {BEFORE}")
    print(f"API: Arctic Shift /api/posts/search")
    print("=" * 60)

    all_results = []
    seen_ids = set()

    # ── Phase 1: Global search (no subreddit filter) ──
    print("\n▶ Phase 1: Searching all of Reddit")
    for term in SEARCH_TERMS:
        print(f"\n  Searching: '{term}'")
        posts = fetch_posts(term)
        new_count = 0
        for post in posts:
            normalized = normalize_post(post, term)
            if normalized["id"] and normalized["id"] not in seen_ids:
                all_results.append(normalized)
                seen_ids.add(normalized["id"])
                new_count += 1
        print(f"  → {len(posts)} total, {new_count} new unique")

    # ── Phase 2: Targeted subreddit searches ──
    print("\n▶ Phase 2: Searching targeted subreddits")
    for subreddit in SUBREDDITS:
        for term in SEARCH_TERMS[:4]:  # Primary terms only
            print(f"\n  r/{subreddit} → '{term}'")
            posts = fetch_posts(term, subreddit=subreddit)
            new_count = 0
            for post in posts:
                normalized = normalize_post(post, term)
                if normalized["id"] and normalized["id"] not in seen_ids:
                    all_results.append(normalized)
                    seen_ids.add(normalized["id"])
                    new_count += 1
            if posts:
                print(f"  → {len(posts)} total, {new_count} new unique")

    # ── Sort and summarize ──
    all_results.sort(key=lambda x: x.get("created_utc", 0), reverse=True)

    print("\n" + "=" * 60)
    print("COLLECTION COMPLETE")
    print(f"Total unique threads: {len(all_results)}")

    print("\nBy search term:")
    term_counts = {}
    for r in all_results:
        t = r["search_term_matched"]
        term_counts[t] = term_counts.get(t, 0) + 1
    for t, c in sorted(term_counts.items(), key=lambda x: -x[1]):
        print(f"  {t}: {c}")

    print("\nTop 20 subreddits:")
    sub_counts = {}
    for r in all_results:
        s = r.get("subreddit", "unknown")
        sub_counts[s] = sub_counts.get(s, 0) + 1
    for s, c in sorted(sub_counts.items(), key=lambda x: -x[1])[:20]:
        print(f"  r/{s}: {c}")

    print("\nBy year:")
    year_counts = {}
    for r in all_results:
        yr = (r.get("created_date") or "????")[:4]
        year_counts[yr] = year_counts.get(yr, 0) + 1
    for yr, c in sorted(year_counts.items()):
        print(f"  {yr}: {c}")

    # ── Save JSON ──
    output = {
        "metadata": {
            "collection_date": datetime.now(timezone.utc).isoformat(),
            "date_range": {"after": AFTER, "before": BEFORE},
            "search_terms": SEARCH_TERMS,
            "subreddits_targeted": SUBREDDITS,
            "total_unique_threads": len(all_results),
            "breakdown_by_term": term_counts,
            "breakdown_by_subreddit": dict(
                sorted(sub_counts.items(), key=lambda x: -x[1])
            ),
            "breakdown_by_year": year_counts,
        },
        "threads": all_results,
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    # Use os.path.getsize instead of re-serializing to save memory
    file_size_mb = os.path.getsize(OUTPUT_FILE) / 1024 / 1024
    print(f"\n✓ Saved to: {OUTPUT_FILE}")
    print(f"  File size: ~{file_size_mb:.1f} MB")
    print("=" * 60)


if __name__ == "__main__":
    main()
