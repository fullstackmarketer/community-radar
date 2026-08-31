"""
Bluesky Post Collector: Agentic + Kubernetes
Pulls all posts matching agentic + kubernetes terms from Bluesky.
Output: JSON file with full metadata.

API: AT Protocol (https://docs.bsky.app)
Endpoint: app.bsky.feed.searchPosts

SETUP:
  1. Create or log in to your Bluesky account at https://bsky.app
  2. Go to Settings → App Passwords → "Add App Password"
  3. Copy the generated password
  4. Set environment variables:
       export BSKY_HANDLE="your-handle.bsky.social"
       export BSKY_APP_PASSWORD="your-app-password"

Usage:
  pip install requests
  export BSKY_HANDLE="yourhandle.bsky.social"
  export BSKY_APP_PASSWORD="xxxx-xxxx-xxxx-xxxx"
  python bluesky_agentic_k8s_collector.py
"""

import requests
import json
import time
import os
import sys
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

# Date range
AFTER = "2024-08-29T00:00:00Z"
BEFORE = "2026-08-29T00:00:00Z"

OUTPUT_FILE = "bluesky_agentic_kubernetes.json"
REQUEST_DELAY = 1
MAX_RETRIES = 3
RETRY_BACKOFF = 3
LIMIT = 25  # Bluesky max per request

# ──────────────────────────────────────────────────────────────
# BLUESKY AUTH
# ──────────────────────────────────────────────────────────────

AUTH_URL = "https://bsky.social/xrpc/com.atproto.server.createSession"
SEARCH_URL = "https://bsky.social/xrpc/app.bsky.feed.searchPosts"


def authenticate():
    """
    Authenticate with Bluesky using handle + app password.
    Returns the access JWT token.
    """
    handle = os.environ.get("BSKY_HANDLE", "").strip()
    password = os.environ.get("BSKY_APP_PASSWORD", "").strip()

    if not handle or not password:
        print("=" * 60)
        print("ERROR: Bluesky authentication required!")
        print()
        print("Bluesky's search API requires authentication. To set up:")
        print()
        print("  1. Go to https://bsky.app → Settings → App Passwords")
        print("  2. Click 'Add App Password' and copy it")
        print("  3. Run these commands before the script:")
        print()
        print('     export BSKY_HANDLE="your-handle.bsky.social"')
        print('     export BSKY_APP_PASSWORD="xxxx-xxxx-xxxx-xxxx"')
        print()
        print("  Then re-run: python3 bluesky_agentic_k8s_collector.py")
        print("=" * 60)
        sys.exit(1)

    log.info(f"Authenticating as {handle}...")
    try:
        resp = requests.post(AUTH_URL, json={
            "identifier": handle,
            "password": password,
        }, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        token = data.get("accessJwt")
        if not token:
            log.error("Auth response missing accessJwt. Check credentials.")
            sys.exit(1)
        log.info("Authenticated successfully.")
        return token
    except requests.exceptions.HTTPError as e:
        log.error(f"Authentication failed: {e}")
        if resp.status_code == 401:
            print("\nInvalid credentials. Check your BSKY_HANDLE and BSKY_APP_PASSWORD.")
        sys.exit(1)
    except Exception as e:
        log.error(f"Authentication error: {e}")
        sys.exit(1)


# ──────────────────────────────────────────────────────────────
# BLUESKY SEARCH CLIENT
# ──────────────────────────────────────────────────────────────

def search_posts(query, token):
    """
    Search Bluesky for posts matching a query with cursor-based pagination.
    Uses authenticated endpoint to avoid 403 errors.
    """
    all_posts = []
    cursor = None
    label = f"'{query}'"
    page = 0

    headers = {
        "Authorization": f"Bearer {token}",
        "User-Agent": "ResearchCollector/1.0 (academic research)",
        "Accept": "application/json",
    }

    while True:
        params = {
            "q": query,
            "limit": LIMIT,
            "since": AFTER,
            "until": BEFORE,
            "sort": "latest",
        }
        if cursor:
            params["cursor"] = cursor

        result = _request_with_retry(params, label, headers)
        if result is None:
            break

        posts = result.get("posts", [])
        if not posts:
            break

        all_posts.extend(posts)
        page += 1
        log.info(f"    {len(all_posts)} posts | {label} (page {page})")

        cursor = result.get("cursor")
        if not cursor:
            break

        # Safety cap
        if page >= 50:
            log.warning(f"    Hit page cap for {label}. Moving on.")
            break

        time.sleep(REQUEST_DELAY)

    return all_posts


def _request_with_retry(params, label, headers):
    """Make a request with retry logic."""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = requests.get(SEARCH_URL, params=params, headers=headers, timeout=60)

            if resp.status_code == 429:
                log.warning(f"    Rate limited. Waiting 30s...")
                time.sleep(30)
                continue

            if resp.status_code == 400:
                log.warning(f"    400 Bad Request for {label}. Skipping.")
                return None

            if resp.status_code == 403:
                log.warning(f"    403 Forbidden for {label}. Token may have expired.")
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
# POST NORMALIZATION
# ──────────────────────────────────────────────────────────────

def normalize_post(post, search_term):
    """Extract and normalize relevant fields from a Bluesky post."""
    record = post.get("record", {})
    author = post.get("author", {})
    uri = post.get("uri", "")

    # Build web URL from AT URI
    web_url = ""
    handle = author.get("handle", "")
    if uri and handle:
        parts = uri.split("/")
        if len(parts) >= 5:
            post_id = parts[-1]
            web_url = f"https://bsky.app/profile/{handle}/post/{post_id}"

    return {
        "id": uri,
        "text": record.get("text", ""),
        "author_handle": handle,
        "author_display_name": author.get("displayName", ""),
        "created_at": record.get("createdAt", ""),
        "like_count": post.get("likeCount", 0),
        "reply_count": post.get("replyCount", 0),
        "repost_count": post.get("repostCount", 0),
        "quote_count": post.get("quoteCount", 0),
        "web_url": web_url,
        "has_embed": post.get("embed") is not None,
        "search_term_matched": search_term,
    }


# ──────────────────────────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("Bluesky Post Collector")
    print("Topics: Agentic + Kubernetes")
    print(f"Date range: {AFTER[:10]} to {BEFORE[:10]}")
    print(f"API: AT Protocol (authenticated)")
    print("=" * 60)

    # Authenticate first
    token = authenticate()

    all_results = []
    seen_ids = set()
    skipped_queries = []

    try:
        for i, term in enumerate(SEARCH_TERMS, 1):
            print(f"\n  [{i}/{len(SEARCH_TERMS)}] Searching: '{term}'")
            posts = search_posts(term, token)

            if posts is None:
                skipped_queries.append(term)
                continue

            new_count = 0
            for post in posts:
                normalized = normalize_post(post, term)
                if normalized["id"] and normalized["id"] not in seen_ids:
                    all_results.append(normalized)
                    seen_ids.add(normalized["id"])
                    new_count += 1
            print(f"  → {len(posts)} total, {new_count} new unique")

    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted! Saving what we have so far...")

    # ── Sort and summarize ──
    all_results.sort(key=lambda x: x.get("like_count", 0), reverse=True)

    print("\n" + "=" * 60)
    print("COLLECTION COMPLETE")
    print(f"Total unique posts: {len(all_results)}")

    if skipped_queries:
        print(f"\nSkipped queries: {len(skipped_queries)}")

    print("\nBy search term:")
    term_counts = {}
    for r in all_results:
        t = r["search_term_matched"]
        term_counts[t] = term_counts.get(t, 0) + 1
    for t, c in sorted(term_counts.items(), key=lambda x: -x[1]):
        print(f"  {t}: {c}")

    print("\nTop 10 by likes:")
    for r in sorted(all_results, key=lambda x: -(x.get("like_count") or 0))[:10]:
        text_preview = r.get("text", "")[:80].replace("\n", " ")
        print(f"  [{r.get('like_count',0)}❤️ {r.get('reply_count',0)}💬] @{r.get('author_handle','')}: {text_preview}")

    print("\nTop authors:")
    author_counts = {}
    for r in all_results:
        a = r.get("author_handle", "unknown")
        author_counts[a] = author_counts.get(a, 0) + 1
    for a, c in sorted(author_counts.items(), key=lambda x: -x[1])[:10]:
        print(f"  @{a}: {c} posts")

    # ── Save JSON ──
    output = {
        "metadata": {
            "source": "Bluesky (AT Protocol, authenticated)",
            "collection_date": datetime.now(timezone.utc).isoformat(),
            "date_range": {"after": AFTER, "before": BEFORE},
            "search_terms": SEARCH_TERMS,
            "total_unique_posts": len(all_results),
            "breakdown_by_term": term_counts,
            "top_authors": dict(sorted(author_counts.items(), key=lambda x: -x[1])[:20]),
        },
        "posts": all_results,
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    file_size_mb = os.path.getsize(OUTPUT_FILE) / 1024 / 1024
    print(f"\n✓ Saved to: {OUTPUT_FILE}")
    print(f"  File size: ~{file_size_mb:.1f} MB")
    print("=" * 60)


if __name__ == "__main__":
    main()
