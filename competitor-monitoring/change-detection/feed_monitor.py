"""
RSS / Blog Feed Monitor

For competitors with blogs/changelogs, monitors RSS/Atom feeds
as a complementary data source alongside page scraping.

Usage:
    python feed_monitor.py
"""

import json
import logging
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Optional

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

FEEDS_DIR = Path(__file__).parent.parent / "data" / "feeds"
FEEDS_DIR.mkdir(parents=True, exist_ok=True)

# Competitor RSS feeds (manually curated)
COMPETITOR_FEEDS = {
    "Otter.ai": {
        "blog": "https://otter.ai/blog/feed",  # May not exist
        "changelog": None,
    },
    "Fireflies.ai": {
        "blog": "https://fireflies.ai/blog/feed",
        "changelog": None,
    },
    "Notta": {
        "blog": "https://notta.ai/en/blog/feed",
        "changelog": None,
    },
    "Fathom": {
        "blog": "https://fathom.video/blog/feed",
        "changelog": "https://fathom.video/changelog/feed",
    },
    "Granola": {
        "blog": None,
        "changelog": None,
    },
    "tl;dv": {
        "blog": "https://tldv.io/blog/feed",
        "changelog": None,
    },
    "OpenAI ChatGPT": {
        "blog": "https://openai.com/blog/feed",
        "changelog": "https://openai.com/changelog/feed",
    },
    "Gemini": {
        "blog": "https://ai.googleblog.com/feeds/posts/default",
        "changelog": "https://ai.google.dev/release-notes/rss",
    },
    "Claude": {
        "blog": "https://anthropic.com/blog/feed",
        "changelog": None,
    },
    "Microsoft Teams": {
        "blog": "https://techcommunity.microsoft.com/plugins/custom/microsoft/o365/custom-blog-rss?tid=5eac2e28-1a1f-4f7b-bf4d-2e3e3c3c3c3c",
        "changelog": "https://learn.microsoft.com/en-us/microsoftteams/teams-whats-new",
    },
    "Zoom": {
        "blog": "https://blog.zoom.us/feed",
        "changelog": "https://support.zoom.us/hc/en-us/categories/200101697-Release-Notes",
    },
    "Notion": {
        "blog": None,
        "changelog": "https://notion.so/changelog/feed",
    },
    "Perplexity": {
        "blog": "https://perplexity.ai/blog/feed",
        "changelog": None,
    },
}


def fetch_rss(feed_url: str) -> list:
    """Fetch and parse an RSS/Atom feed, returning list of entries."""
    if not feed_url:
        return []

    try:
        resp = requests.get(feed_url, timeout=8, headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        })
        resp.raise_for_status()
        soup = BeautifulSoup(resp.content, "xml")
    except Exception as e:
        logger.warning(f"❌ RSS fetch failed for {feed_url}: {e}")
        return []

    entries = []
    # Try RSS 2.0 format
    for item in soup.find_all("item"):
        title = item.find("title")
        link = item.find("link")
        pub_date = item.find("pubDate")
        description = item.find("description")
        entries.append({
            "title": title.text.strip() if title else "",
            "url": link.text.strip() if link and link.text else (link.get("href", "") if link else ""),
            "published": pub_date.text.strip() if pub_date else "",
            "content": description.text.strip()[:1000] if description else "",
            "source": "rss",
        })

    # Try Atom format
    for entry in soup.find_all("entry"):
        title = entry.find("title")
        link = entry.find("link")
        published = entry.find("published") or entry.find("updated")
        content = entry.find("content") or entry.find("summary")
        href = link.get("href", "") if link else ""
        entries.append({
            "title": title.text.strip() if title else "",
            "url": href,
            "published": published.text.strip() if published else "",
            "content": content.text.strip()[:1000] if content else "",
            "source": "atom",
        })

    return entries


def check_all_feeds() -> dict:
    """Check all competitor feeds for new entries."""
    all_entries = {}
    seen_file = FEEDS_DIR / "seen_entries.json"
    seen = set()
    if seen_file.exists():
        with open(seen_file) as f:
            seen = set(json.load(f))

    for competitor, feeds in COMPETITOR_FEEDS.items():
        competitor_entries = []
        for feed_type, feed_url in feeds.items():
            entries = fetch_rss(feed_url)
            for entry in entries:
                entry_id = hashlib.md5(f"{competitor}{entry['url']}{entry['title']}".encode()).hexdigest()
                if entry_id not in seen:
                    entry["competitor"] = competitor
                    entry["feed_type"] = feed_type
                    entry_id = entry_id
                    competitor_entries.append(entry)
                    seen.add(entry_id)

        if competitor_entries:
            all_entries[competitor] = competitor_entries
            logger.info(f"📰 {len(competitor_entries)} new entries from {competitor}")

    # Update seen entries
    with open(seen_file, "w") as f:
        json.dump(list(seen), f)

    return all_entries


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    entries = check_all_feeds()
    print(f"\n📊 Found {sum(len(v) for v in entries.values())} new entries across all feeds")
    for comp, comp_entries in entries.items():
        for e in comp_entries:
            print(f"  [{comp}] {e['title']} — {e['url']}")
