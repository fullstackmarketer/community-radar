# 🚀 Getting Started (Complete Beginner Guide)

Never used a terminal before? No problem. This guide walks you through everything step by step — on **Mac** or **Windows**.

---

## Prerequisites

You need two things installed:
1. **Python 3.8+** (the programming language)
2. **requests** (a Python package for making web calls)

### Check if Python is installed

**Mac:** Open Terminal (`Cmd + Space`, type "Terminal", hit Enter)
```bash
python3 --version
```

**Windows:** Open Command Prompt (`Win + R`, type "cmd", hit Enter)
```bash
python --version
```

If you see `Python 3.x.x` — you're good! If not:

### Install Python

**Mac:**
```bash
# Option 1: Using Homebrew (recommended)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
brew install python3

# Option 2: Download from python.org
# Go to https://www.python.org/downloads/ and download the Mac installer
```

**Windows:**
1. Go to [python.org/downloads](https://www.python.org/downloads/)
2. Download the latest Python 3 installer
3. **⚠️ IMPORTANT:** Check the box that says **"Add Python to PATH"** during installation
4. Click "Install Now"

---

## Step 1: Download the Repo

### Option A: Download as ZIP (easiest — no Git needed)
1. Go to [github.com/fullstackmarketer/community-radar](https://github.com/fullstackmarketer/community-radar)
2. Click the green **"Code"** button
3. Click **"Download ZIP"**
4. Unzip the downloaded file

### Option B: Clone with Git
```bash
git clone https://github.com/fullstackmarketer/community-radar.git
```

---

## Step 2: Open Terminal and Navigate to the Folder

**Mac:**
```bash
cd ~/Downloads/community-radar
```

**Windows:**
```bash
cd %USERPROFILE%\Downloads\community-radar
```

If you unzipped somewhere else, replace the path with wherever the folder is.

---

## Step 3: Install the Dependency

**Mac:**
```bash
pip3 install requests
```

**Windows:**
```bash
pip install requests
```

You'll see some output ending in "Successfully installed requests-x.x.x" — that's it!

---

## Step 4: Configure Your Search

Open the collector script for your chosen platform in any text editor (TextEdit on Mac, Notepad on Windows).

**The file:** `collectors/reddit_collector.py` (or whichever platform you want)

Find the **CONFIGURATION** section near the top and edit these:

```python
# ── CONFIGURATION ──

SEARCH_TERMS = [
    "your topic here",           # ← Change these to YOUR keywords
    "another keyword",
    "a third variation",
]

SUBREDDITS = [
    "relevant_subreddit_1",      # ← Change to subreddits YOUR audience uses
    "relevant_subreddit_2",      #    Or leave as [] to search ALL of Reddit
]

AFTER = "2024-01-01"             # ← Start date (YYYY-MM-DD)
BEFORE = "2026-12-31"            # ← End date (YYYY-MM-DD)
OUTPUT_FILE = "my_topic.json"    # ← Name your output file
```

Save the file.

---

## Step 5: Run the Collector

**Mac:**
```bash
cd collectors
python3 reddit_collector.py
```

**Windows:**
```bash
cd collectors
python reddit_collector.py
```

### What You'll See

```
============================================================
Reddit Thread Collector
Topics: [Your Topic]
Date range: 2024-01-01 to 2026-12-31
============================================================

▶ Phase 1: Searching all of Reddit

  Searching: 'your topic here'
  → 127 total, 127 new unique

  Searching: 'another keyword'
  → 89 total, 45 new unique

...

COLLECTION COMPLETE
Total unique threads: 172
✓ Saved to: my_topic.json
```

The script runs for **5-30 minutes** depending on how popular your topic is. Let it run — don't close the terminal!

### If You Need to Stop Early
Press `Ctrl + C` — it will save whatever it collected so far.

---

## Step 6: Find Your Results

The output JSON file is saved in the `collectors/` folder. You can:

### View the raw data
Open the `.json` file in any text editor or at [jsonviewer.stack.hu](http://jsonviewer.stack.hu)

### Quick stats in Terminal

**Mac:**
```bash
python3 -c "
import json
with open('my_topic.json') as f:
    d = json.load(f)
m = d['metadata']
print(f'Total threads: {m[\"total_unique_threads\"]}')
print(f'Search terms: {m[\"search_terms\"]}')
print('By term:')
for t, c in m.get('breakdown_by_term', {}).items():
    print(f'  {t}: {c}')
"
```

**Windows:**
```bash
python -c "import json; d=json.load(open('my_topic.json')); print(f'{d[\"metadata\"][\"total_unique_threads\"]} threads collected')"
```

---

## Platform-by-Platform Quick Reference

### Reddit
```bash
python3 collectors/reddit_collector.py
```
- **API:** Arctic Shift (free, no account needed)
- **Best for:** Discussions, pain points, opinions
- **Needs auth?** No

### Hacker News
```bash
python3 collectors/hackernews_collector.py
```
- **API:** HN Algolia (free, no account needed)
- **Best for:** Builder tools, open-source launches
- **Needs auth?** No

### Dev.to
```bash
python3 collectors/devto_collector.py
```
- **API:** Forem (free, no account needed)
- **Best for:** Tutorials, technical how-tos
- **Needs auth?** No

### Bluesky
```bash
# Requires a free Bluesky account + App Password

# Mac:
export BSKY_HANDLE="your-handle.bsky.social"
export BSKY_APP_PASSWORD=[REDACTED_PASSWORD]

# Windows:
set BSKY_HANDLE=your-handle.bsky.social
set BSKY_APP_PASSWORD=[REDACTED_PASSWORD]

python3 collectors/bluesky_collector.py
```
- **API:** AT Protocol
- **Best for:** Real-time pulse, thought leaders
- **Needs auth?** Yes — free Bluesky account
- **How to get App Password:** bsky.app → Settings → App Passwords → "Add App Password"

---

## Troubleshooting

### "python3: command not found"
- **Mac:** Install Python via `brew install python3` or [python.org](https://www.python.org/downloads/)
- **Windows:** Try `python` instead of `python3`. If that fails, reinstall Python and make sure **"Add to PATH"** is checked.

### "ModuleNotFoundError: No module named 'requests'"
Run: `pip3 install requests` (Mac) or `pip install requests` (Windows)

### "400 Bad Request" errors
The search query may be too broad for the platform. Add targeted subreddits instead of searching all of Reddit. See the [METHODOLOGY.md](METHODOLOGY.md) for tips.

### "403 Forbidden" (Bluesky only)
You need to authenticate. Set the `BSKY_HANDLE` and `BSKY_APP_PASSWORD` environment variables before running.

### "Rate limited"
The script handles this automatically — it waits and retries. Just let it run.

### Script runs forever / too slow
Press `Ctrl + C` to stop and save what's been collected so far. Reduce the date range or use fewer search terms.

---

## What's Next?

After collecting your data:
1. Open the JSON file and explore the threads
2. Follow the [METHODOLOGY.md](METHODOLOGY.md) framework to analyze themes
3. Map findings to your content strategy (Tier 1: Education, Tier 2: Product)
4. Share your results with your team!

*Community Radar — by [Sabari Vasudeo Sawant](https://github.com/fullstackmarketer)*
