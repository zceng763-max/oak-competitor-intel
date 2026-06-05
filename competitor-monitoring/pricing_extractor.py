"""
Pricing Extractor — Structured pricing data from scraped competitor pages

Uses DeepSeek to parse pricing info from raw scraped page content.
Outputs structured JSON for the Dashboard and pricing simulation model.

Usage:
    python pricing_extractor.py                         # Extract from latest scrapes
    python pricing_extractor.py --competitor Otter.ai   # Single competitor
"""

import json
import logging
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

# Ensure modules are importable
sys.path.insert(0, str(Path(__file__).parent / "scrapers"))
sys.path.insert(0, str(Path(__file__).parent / "classification"))

from dotenv import load_dotenv
from openai import OpenAI

# Load env
env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    load_dotenv(env_path)

logger = logging.getLogger(__name__)

# Data paths
DATA_DIR = Path(__file__).parent / "data"
OUTPUT_DIR = Path(__file__).parent.parent / "data" / "pricing"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
DASHBOARD_DATA_DIR = Path(__file__).parent.parent / "dashboard" / "public" / "data"
DASHBOARD_DATA_DIR.mkdir(parents=True, exist_ok=True)

# Known competitor info from competitors.py
from scrapers.competitors import COMPETITORS, CATEGORY_ORDER


PRICING_EXTRACTION_PROMPT = """You are a competitive intelligence analyst. Extract structured pricing information from the following competitor webpage content.

## Competitor: {competitor}
## Source URL: {url}

## Page Content:
{content}

## Extraction Rules
Analyse the text above and return a JSON object with these fields:

1. **competitor**: Exact competitor name
2. **category**: Competitor category
3. **currency**: String — the currency used on the page (e.g. "USD", "JPY", "HKD", "CNY")
4. **has_free**: Boolean — whether a free plan exists
5. **free_tier_notes**: String — details about the free tier (limits, minutes, etc.)
5. **plans**: Array of objects, each with:
   - `plan_name`: String (e.g. "Pro", "Business", "Enterprise")
   - `price_monthly`: String (e.g. "$14", "$19/mo", "Custom")
   - `price_yearly`: String or null if not mentioned
   - `key_features`: Array of 2-5 strings of the most important features
6. **enterprise_notes**: String or null
7. **pricing_notes**: String — any other relevant pricing observations
8. **pricing_page_url**: String — the URL

If no pricing info is found in the content, return an object with only:
{{"competitor": "{competitor}", "has_free": null, "plans": [], "pricing_notes": "Pricing info not found in scraped content"}}

## Output Format
Respond ONLY with a valid JSON object. No markdown, no explanation.
"""


def extract_pricing_from_page(
    competitor_name: str,
    page_content: str,
    page_url: str,
    category: str,
) -> Optional[dict]:
    """Use DeepSeek to extract structured pricing from a scraped page."""
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        logger.warning("No DeepSeek API key. Cannot extract pricing.")
        return None

    # Truncate content if too long
    content = page_content[:8000]

    prompt = PRICING_EXTRACTION_PROMPT.format(
        competitor=competitor_name,
        url=page_url,
        content=content,
        category=category,
    )

    try:
        client = OpenAI(
            api_key=api_key,
            base_url="https://api.deepseek.com",
        )
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=1000,
        )

        if not response or not response.choices:
            logger.warning(f"Empty response from DeepSeek for {competitor_name}")
            return None

        result_text = response.choices[0].message.content
        # Parse JSON from response
        text = result_text.strip()
        if text.startswith("```json"):
            text = text[7:]
        if text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()

        result = json.loads(text)
        result["competitor"] = competitor_name
        result["category"] = category
        return result

    except Exception as e:
        logger.warning(f"DeepSeek pricing extraction failed for {competitor_name}: {e}")
        return None


def load_latest_scrape(competitor_name: str, page_type: str = "pricing") -> Optional[dict]:
    """Load the most recent scrape for a competitor's pricing page."""
    dir_name = competitor_name.replace(" ", "_").replace("(", "").replace(")", "")
    comp_dir = DATA_DIR / dir_name
    if not comp_dir.exists():
        return None

    # Find pricing-related files (sort by timestamp in filename)
    glob_a = list(comp_dir.glob(f"*{page_type}*.json"))
    glob_b = list(comp_dir.glob("*.json"))
    files = sorted(glob_a + glob_b)
    if not files:
        # Try the homepage
        files = sorted(comp_dir.glob("*.json"))

    if not files:
        return None

    latest = files[-1]
    with open(latest) as f:
        return json.load(f)


def extract_all_pricing() -> dict:
    """Extract pricing for all competitors from their latest scrapes."""
    all_pricing = {
        "last_updated": datetime.utcnow().isoformat(),
        "competitors": [],
        "errors": [],
    }

    for name, config in COMPETITORS.items():
        logger.info(f"💰 Extracting pricing for {name}...")

        # Try pricing page first, then homepage
        scrape = load_latest_scrape(name, "pricing")
        if not scrape:
            scrape = load_latest_scrape(name, "")
        if not scrape:
            logger.warning(f"No scraped data for {name}, skipping")
            all_pricing["errors"].append(f"{name}: no scraped data")
            continue

        result = extract_pricing_from_page(
            name,
            scrape.get("content", ""),
            scrape.get("url", config.get("pricing_url") or config["url"]),
            config.get("category", "Unknown"),
        )

        if result:
            all_pricing["competitors"].append(result)
            logger.info(f"  ✅ {name}: {len(result.get('plans', []))} plans extracted")
        else:
            all_pricing["errors"].append(f"{name}: extraction failed")

    # Save to both locations
    output_file = OUTPUT_DIR / f"pricing_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
    with open(output_file, "w") as f:
        json.dump(all_pricing, f, indent=2, ensure_ascii=False)

    # Also save latest to dashboard data dir
    dashboard_file = DASHBOARD_DATA_DIR / "pricing_data.json"
    with open(dashboard_file, "w") as f:
        json.dump(all_pricing, f, indent=2, ensure_ascii=False)

    logger.info(f"\n📁 Pricing data saved to:\n  {output_file}\n  {dashboard_file}")
    return all_pricing


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    extract_all_pricing()
