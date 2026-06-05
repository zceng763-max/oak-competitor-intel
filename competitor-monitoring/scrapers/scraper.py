"""
Competitor Web Scraper — Improved

Major improvements over original:
  1. Retry with exponential backoff (requests + Playwright)
  2. Content validation — ensures we actually got a real page
  3. Better content extraction — targets main content, strips noise
  4. User-agent rotation
  5. Playwright browser detection that actually works
  6. Smart fallback logic

Usage:
    python scraper.py --competitor Otter.ai --pages /pricing /features
    python scraper.py --all
"""

import json
import hashlib
import logging
import os
import random
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Optional

import requests
from bs4 import BeautifulSoup

# ── Playwright ──
HAS_PLAYWRIGHT = False
try:
    from playwright.sync_api import sync_playwright
    # Check if chromium is downloaded
    _pw_home = os.path.expanduser("~/Library/Caches/ms-playwright")
    if os.path.isdir(_pw_home) and any(d.startswith("chromium") for d in os.listdir(_pw_home)):
        HAS_PLAYWRIGHT = True
        # Verify by actually trying to launch (catches arm64/app bundle layout issues)
        try:
            with sync_playwright() as p:
                b = p.chromium.launch(headless=True)
                b.close()
        except Exception:
            HAS_PLAYWRIGHT = False
            print("ℹ️  Chromium installed but failed to launch—falling back to static fetch")
    if not HAS_PLAYWRIGHT:
        print("⚠️  Playwright unavailable. Dynamic JS pages will fall back to static fetch.")
except ImportError:
    print("ℹ️  Playwright not installed. JS-heavy pages will fall back to static fetch.")

# Add parent to path for competitor config
sys.path.insert(0, str(Path(__file__).parent))
from competitors import COMPETITORS, COMPETITOR_NAMES

# ── Setup ──
DATA_DIR = Path(__file__).parent.parent / "data"
STATE_DIR = DATA_DIR / "state"
DATA_DIR.mkdir(exist_ok=True)
STATE_DIR.mkdir(exist_ok=True, parents=True)
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# ── User-agent rotation ──
USER_AGENTS = [
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15",
]

# ── Known JS-heavy domains (always use Playwright) ──
DYNAMIC_DOMAINS = [
    "notion.so", "fathom.video", "fireflies.ai",
    "otter.ai", "tingwu.aliyun.com", "openai.com",
    "anthropic.com", "ai.google.dev", "perplexity.ai",
    "claude.ai", "chatgpt.com", "gemini.google.com",
    "tldv.io", "granola.ai", "manus.im",
]

# ── Content validation ──
MIN_CONTENT_LENGTH = 200  # Minimum meaningful content chars

def _needs_playwright(url: str) -> bool:
    """Determine if a URL likely needs Playwright for rendering."""
    return any(d in url for d in DYNAMIC_DOMAINS)

def _random_ua() -> str:
    return random.choice(USER_AGENTS)

def _default_headers() -> dict:
    return {
        "User-Agent": _random_ua(),
        "Accept-Language": "en-US,en;q=0.9,zh-CN;q=0.8,zh;q=0.7",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Encoding": "gzip, deflate",
        "DNT": "1",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    }

def _extract_main_content(soup: BeautifulSoup) -> str:
    """
    Extract meaningful content from a page, avoiding nav/footer/header noise.
    Targets: article, main, [role=main], .content, #content
    Falls back to body minus scripts/styles.
    """
    # Priority: find the main content area
    main_candidates = (
        soup.find("article") or
        soup.find("main") or
        soup.find("[role=main]") or
        soup.find(class_=lambda c: c and any(x in (c or "").lower() for x in ["content", "main", "page"])) or
        soup.find(id=lambda i: i and any(x in (i or "").lower() for x in ["content", "main", "page"]))
    )

    target = main_candidates or soup.body or soup

    # Remove non-content elements
    for tag in target(["script", "style", "nav", "footer", "header", "noscript", "iframe", "svg", "form"]):
        tag.decompose()

    text = target.get_text(separator="\n", strip=True)

    # If main content is too short, fall back to full body
    if len(text) < MIN_CONTENT_LENGTH and soup.body:
        for tag in soup.body(["script", "style", "nav", "footer", "header", "noscript", "iframe", "svg", "form"]):
            tag.decompose()
        text = soup.body.get_text(separator="\n", strip=True)

    return text


def _validate_content(content: str, url: str) -> bool:
    """
    Validate that scraped content looks like a real page.
    Returns False for captchas, login pages, error pages, empty pages.
    """
    if not content or len(content) < MIN_CONTENT_LENGTH:
        logger.warning(f"Content too short ({len(content)} chars) for {url}")
        return False

    # Check for common non-content indicators
    low = content.lower()
    bad_patterns = [
        "just a moment", "enable javascript", "enable cookies",
        "please verify you are human", "captcha", "cf-browser-verification",
        "access denied", "403 forbidden", "404 not found",
        "this site can't be reached", "page not found",
        "please enable javascript", "javascript is required",
    ]
    if any(p in low for p in bad_patterns):
        logger.warning(f"Blocked/captcha page for {url}: contains '{next(p for p in bad_patterns if p in low)}'")
        return False

    # Check for login/redirect
    if "sign in" in low and "password" in low and "email" in low and len(low) < 500:
        logger.warning(f"Login page detected for {url}")
        return False

    return True


# ═══════════════════════════════════════════════
#  FETCHERS
# ═══════════════════════════════════════════════

def fetch_static(url: str, retries: int = 2) -> Optional[str]:
    """Fetch page using requests + BeautifulSoup, with retries."""
    headers = _default_headers()
    last_err = None

    for attempt in range(retries + 1):
        try:
            resp = requests.get(url, headers=headers, timeout=20)
            resp.raise_for_status()

            # Detect encoding
            if resp.encoding and resp.encoding.lower() != "utf-8":
                resp.encoding = resp.apparent_encoding

            soup = BeautifulSoup(resp.content, "lxml")
            content = _extract_main_content(soup)

            if not _validate_content(content, url):
                if attempt < retries:
                    delay = (attempt + 1) * 2
                    logger.info(f"  Retry {attempt + 1}/{retries} for {url} in {delay}s...")
                    time.sleep(delay)
                    headers["User-Agent"] = _random_ua()  # rotate UA on retry
                    continue
                return None

            # Cap content size
            return content[:100000]

        except requests.exceptions.ConnectionError as e:
            last_err = f"Connection error: {e}"
            logger.warning(f"  Connection failed for {url} (attempt {attempt + 1}): {e}")
            if attempt < retries:
                time.sleep((attempt + 1) * 3)
                continue
        except requests.exceptions.Timeout as e:
            last_err = f"Timeout: {e}"
            logger.warning(f"  Timeout for {url} (attempt {attempt + 1})")
            if attempt < retries:
                time.sleep((attempt + 1) * 2)
                continue
        except requests.exceptions.HTTPError as e:
            last_err = f"HTTP {e}"
            logger.warning(f"  HTTP error for {url}: {e}")
            if attempt < retries and resp.status_code in (429, 503, 502, 500):
                time.sleep((attempt + 1) * 5)
                continue
            return None
        except Exception as e:
            last_err = str(e)
            logger.warning(f"  Static fetch failed for {url}: {e}")
            if attempt < retries:
                time.sleep(2)
                continue
            return None

    logger.warning(f"❌ Static fetch failed after {retries + 1} attempts for {url}: {last_err}")
    return None


def fetch_dynamic(url: str, retries: int = 2) -> Optional[str]:
    """Fetch using Playwright (full JS rendering), with retries."""
    if not HAS_PLAYWRIGHT:
        logger.warning("Playwright unavailable, falling back to static fetch.")
        return fetch_static(url, retries=retries)

    last_err = None
    for attempt in range(retries + 1):
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(
                    headless=True,
                    args=[
                        "--no-sandbox",
                        "--disable-setuid-sandbox",
                        "--disable-dev-shm-usage",
                        "--disable-gpu",
                    ]
                )
                context = browser.new_context(
                    user_agent=_random_ua(),
                    viewport={"width": random.choice([1280, 1440, 1920]), "height": 800},
                    locale="en-US",
                    timezone_id="America/New_York",
                )
                page = context.new_page()

                # Block resource-heavy but non-essential content
                page.route("**/*.{png,jpg,jpeg,gif,svg,ico,woff,woff2,ttf,eot}", lambda route: route.abort())
                page.route("**/analytics/**", lambda route: route.abort())
                page.route("**/tracking/**", lambda route: route.abort())

                page.goto(url, wait_until="domcontentloaded", timeout=35000)

                # Small random delay to let dynamic content settle
                time.sleep(random.uniform(0.5, 1.5))

                # Try to extract meaningful content
                content = page.evaluate("""
                    () => {
                        // Target main content containers
                        const main = document.querySelector('article, main, [role="main"], .content, #content');
                        const target = main || document.body;

                        // Clone to avoid modifying live DOM
                        const clone = target.cloneNode(true);
                        // Remove non-content
                        clone.querySelectorAll('script, style, nav, footer, header, noscript, iframe, svg, form, .cookie-banner, .cookie-consent, .announcement-bar').forEach(el => el.remove());

                        return clone.innerText || clone.textContent || '';
                    }
                """)

                browser.close()

                if not _validate_content(content, url):
                    if attempt < retries:
                        delay = (attempt + 1) * 3
                        logger.info(f"  Retry {attempt + 1}/{retries} for {url} in {delay}s...")
                        time.sleep(delay)
                        continue
                    return None

                return content[:100000]

        except Exception as e:
            last_err = str(e)
            logger.warning(f"  Dynamic fetch failed for {url} (attempt {attempt + 1}): {e}")
            if attempt < retries:
                time.sleep((attempt + 1) * 3)
                continue

    logger.warning(f"❌ Dynamic fetch failed after {retries + 1} attempts for {url}: {last_err}")
    return None


# ═══════════════════════════════════════════════
#  SCRAPE
# ═══════════════════════════════════════════════

def scrape_page(
    competitor_name: str,
    page_url: str,
    use_dynamic: Optional[bool] = None,
) -> Optional[dict]:
    """
    Scrape a single competitor page, with retries and validation.

    Returns dict with {url, content, hash, timestamp} or None on failure.
    """
    if use_dynamic is None:
        use_dynamic = _needs_playwright(page_url)

    content = fetch_dynamic(page_url) if use_dynamic else fetch_static(page_url)
    if not content:
        return None

    record = {
        "url": page_url,
        "competitor": competitor_name,
        "content": content,
        "content_hash": hashlib.sha256(content.encode()).hexdigest(),
        "timestamp": datetime.utcnow().isoformat(),
        "scrape_mode": "dynamic" if use_dynamic else "static",
    }

    # Save to file
    safe_name = competitor_name.replace(" ", "_").replace("(", "").replace(")", "")
    competitor_dir = DATA_DIR / safe_name
    competitor_dir.mkdir(exist_ok=True)
    safe_url = page_url.replace("https://", "").replace("/", "_").replace("?", "_")[:60]
    filename = f"{safe_url}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
    filepath = competitor_dir / filename
    with open(filepath, "w") as f:
        json.dump(record, f, indent=2, ensure_ascii=False)

    logger.info(f"✅ Scraped {competitor_name}: {page_url} ({len(content)} chars, {record['scrape_mode']})")
    return record


def scrape_competitor(name: str) -> list:
    """Scrape all monitored pages for a single competitor, with smart fallback."""
    if name not in COMPETITORS:
        logger.error(f"❌ Unknown competitor: {name}")
        return []

    config = COMPETITORS[name]
    base_url = config["url"]

    # Pre-check: can we reach the domain at all?
    try:
        requests.head(base_url, timeout=8, headers=_default_headers())
    except Exception as e:
        logger.warning(f"⚠️  {name}: cannot reach {base_url} — {e}")
        logger.warning(f"   Skipping {name}. Marking as unreachable.")
        # Save a sentinel record so the system knows this competitor was checked
        sentinel = {
            "url": base_url,
            "competitor": name,
            "content": f"[UNREACHABLE] {base_url} could not be reached. Error: {e}",
            "content_hash": hashlib.sha256(f"[UNREACHABLE] {name}".encode()).hexdigest(),
            "timestamp": datetime.utcnow().isoformat(),
            "scrape_mode": "unreachable",
        }
        sentinel_path = DATA_DIR / name.replace(" ", "_").replace("(", "").replace(")", "") / "unreachable.json"
        sentinel_path.parent.mkdir(exist_ok=True)
        with open(sentinel_path, "w") as f:
            json.dump(sentinel, f, indent=2, ensure_ascii=False)
        return [sentinel]

    results = []
    pages = config.get("monitor_pages", ["/"])
    for page_path in pages:
        full_url = base_url + page_path
        result = scrape_page(name, full_url)
        if result:
            results.append(result)

    extra_urls = config.get("extra_scrape_urls", [])
    for extra_url in extra_urls:
        result = scrape_page(name, extra_url)
        if result:
            results.append(result)

    return results


def scrape_all() -> dict:
    """Scrape all competitors."""
    results = {}
    for name in COMPETITOR_NAMES:
        logger.info(f"\n{'='*50}")
        logger.info(f"🔄 Scraping {name}...")
        logger.info(f"{'='*50}")
        results[name] = scrape_competitor(name)
    return results


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Competitor Web Scraper")
    parser.add_argument("--competitor", "-c", help="Scrape a specific competitor by name")
    parser.add_argument("--all", "-a", action="store_true", help="Scrape all competitors")
    args = parser.parse_args()

    if args.competitor:
        scrape_competitor(args.competitor)
    elif args.all:
        scrape_all()
    else:
        parser.print_help()
