"""
Competitor Intelligence Pipeline — Orchestrator (Improved)

Runs the full monitoring pipeline:
1. Scrape all competitor pages (with retry + validation)
2. Detect changes via improved diff engine (noise-filtered)
3. Check RSS/blog feeds
4. Classify changes (DeepSeek AI + rule-based fallback)
5. Generate alerts
6. Output structured results

Usage:
    python pipeline.py                    # Full run
    python pipeline.py --dry-run          # Test without alerts
    python pipeline.py --competitor Otter.ai  # Single competitor
"""

import json
import logging
import os
import sys
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

# Load .env
env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    load_dotenv(env_path)

# Ensure modules are importable
sys.path.insert(0, str(Path(__file__).parent / "scrapers"))
sys.path.insert(0, str(Path(__file__).parent / "change-detection"))
sys.path.insert(0, str(Path(__file__).parent / "classification"))
sys.path.insert(0, str(Path(__file__).parent / "alerts"))

from competitors import COMPETITORS, COMPETITOR_NAMES
from scraper import scrape_competitor, scrape_all
from diff_engine import detect_changes
from feed_monitor import check_all_feeds
from classifier import classify_change
from alert_manager import send_alert
from data_export import export_to_dashboard

logger = logging.getLogger(__name__)

# Pricing extractor — optional, depends on openai + httpx compatibility
HAS_PRICING = False
try:
    # Delay import to after logger is ready
    from pricing_extractor import extract_all_pricing
    HAS_PRICING = True
except ImportError as e:
    extract_all_pricing = None
    HAS_PRICING = False
    logger.warning(f"Pricing extractor unavailable (openai/httpx): {e}")

OUTPUT_DIR = Path(__file__).parent.parent / "data" / "pipeline_output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def run_pipeline(competitor: str = None, dry_run: bool = False) -> dict:
    """
    Run the full competitor monitoring pipeline.
    """
    pipeline_result = {
        "run_id": datetime.utcnow().strftime("%Y%m%d_%H%M%S"),
        "started_at": datetime.utcnow().isoformat(),
        "competitors_scraped": 0,
        "competitors_unreachable": 0,
        "changes_detected": [],
        "feed_entries": [],
        "classifications": [],
        "alerts_sent": 0,
        "errors": [],
    }

    # ── Step 1: Scrape ──
    logger.info("=" * 60)
    logger.info("🔍 Step 1: Scraping competitor pages")
    logger.info("=" * 60)

    targets = [competitor] if competitor else COMPETITOR_NAMES
    all_scraped = {}

    for name in targets:
        try:
            scraped = scrape_competitor(name)
            unreachable = any(r.get("scrape_mode") == "unreachable" for r in scraped)
            if unreachable:
                pipeline_result["competitors_unreachable"] += 1
                logger.warning(f"  ⚠️  {name}: site unreachable — flagged")
                # Still add it so diff engine can record the state
                all_scraped[name] = scraped
                continue
            if scraped:
                # Filter out unreachable sentinel records from actual scraped
                real = [r for r in scraped if r.get("scrape_mode") != "unreachable"]
                if real:
                    all_scraped[name] = real
                    pipeline_result["competitors_scraped"] += 1
                    logger.info(f"  ✅ {name}: {len(real)} pages scraped")
                else:
                    logger.warning(f"  ⚠️  {name}: no pages successfully scraped")
                    pipeline_result["errors"].append(f"{name}: no pages scraped")
        except Exception as e:
            logger.error(f"  ❌ {name}: scrape failed — {e}")
            pipeline_result["errors"].append(f"{name} scrape: {e}")

    # ── Step 2: Change detection ──
    logger.info("\n" + "=" * 60)
    logger.info("🔎 Step 2: Detecting changes")
    logger.info("=" * 60)

    for name, records in all_scraped.items():
        try:
            changes = detect_changes(name, records)
            if changes:
                pipeline_result["changes_detected"].extend(changes)
                for c in changes:
                    if "UNREACHABLE" in c.get("diff_summary", ""):
                        logger.warning(f"  ⚠️  {name}: {c['diff_summary']}")
                    else:
                        logger.info(f"  🔔 {name}: {c['diff_summary']}")
            else:
                logger.info(f"  ✅ {name}: No changes detected")
        except Exception as e:
            logger.error(f"  ❌ {name}: change detection failed — {e}")
            pipeline_result["errors"].append(f"{name} diff: {e}")

    # ── Step 3: Feed monitoring ──
    logger.info("\n" + "=" * 60)
    logger.info("📰 Step 3: Checking RSS/blog feeds")
    logger.info("=" * 60)

    try:
        feed_entries = check_all_feeds()
        pipeline_result["feed_entries"] = feed_entries
        total_feed = sum(len(v) for v in feed_entries.values())
        logger.info(f"  📰 {total_feed} new feed entries found")
    except Exception as e:
        logger.error(f"  ❌ Feed monitoring failed — {e}")
        pipeline_result["errors"].append(f"feeds: {e}")
        feed_entries = {}

    # ── Step 4: Classify changes ──
    logger.info("\n" + "=" * 60)
    logger.info("🧠 Step 4: Classifying changes")
    logger.info("=" * 60)

    for change in pipeline_result["changes_detected"]:
        # Skip if already classified (e.g., unreachable already has classification)
        if "classification" in change and change["classification"].get("classification_method") == "rule_based_fallback":
            pipeline_result["classifications"].append(change["classification"])
            logger.info(f"  🏷️  {change['competitor']}: {change['classification']['change_type']} (auto-flagged)")
            continue

        try:
            classification = classify_change(change)
            if classification:
                change["classification"] = classification
                pipeline_result["classifications"].append(classification)
                logger.info(f"  🏷️  {change['competitor']}: {classification['change_type']} "
                           f"(relevance: {classification['relevance_to_oak']}, "
                           f"urgency: {classification['urgency']})")
        except Exception as e:
            logger.error(f"  ❌ Classification failed for {change['competitor']}: {e}")
            pipeline_result["errors"].append(f"classification {change['competitor']}: {e}")

    # ── Step 5: Pricing extraction (optional) ──
    logger.info("\n" + "=" * 60)
    logger.info("💰 Step 5: Extracting pricing data")
    logger.info("=" * 60)

    if HAS_PRICING and extract_all_pricing:
        try:
            pricing_data = extract_all_pricing()
            pipeline_result["pricing_extracted"] = len(pricing_data.get("competitors", []))
            logger.info(f"  ✅ {pipeline_result['pricing_extracted']} competitors' pricing extracted")
        except Exception as e:
            logger.error(f"  ❌ Pricing extraction failed: {e}")
            pipeline_result["errors"].append(f"pricing: {e}")
    else:
        logger.info("  ⏭️  Skipped (openai/httpx not available)")
        pipeline_result["errors"].append("pricing: skipped (openai/httpx conflict on Python 3.9)")

    # ── Step 6: Alerts ──
    logger.info("\n" + "=" * 60)
    logger.info("🔔 Step 6: Sending alerts")
    logger.info("=" * 60)

    if not dry_run:
        for change in pipeline_result["changes_detected"]:
            try:
                classification = change.get("classification", {})
                if classification.get("urgency") in ("immediate", "short_term"):
                    sent = send_alert(change, classification)
                    if sent:
                        pipeline_result["alerts_sent"] += 1
                        logger.info(f"  📬 Alert sent for {change['competitor']}")
            except Exception as e:
                logger.error(f"  ❌ Alert failed for {change['competitor']}: {e}")
                pipeline_result["errors"].append(f"alert {change['competitor']}: {e}")
    else:
        logger.info("  🏁 Dry run — no alerts sent")

    # ── Step 7: Export to dashboard ──
    try:
        export_to_dashboard()
        logger.info("  📦 Dashboard data updated")
    except Exception as e:
        logger.warning(f"  ⚠️  Dashboard data export failed: {e}")
        pipeline_result["errors"].append(f"export: {e}")

    # ── Save pipeline result ──
    pipeline_result["completed_at"] = datetime.utcnow().isoformat()
    output_file = OUTPUT_DIR / f"pipeline_{pipeline_result['run_id']}.json"
    with open(output_file, "w") as f:
        json.dump(pipeline_result, f, indent=2, ensure_ascii=False, default=str)
    logger.info(f"\n📁 Pipeline results saved to {output_file}")

    return pipeline_result


if __name__ == "__main__":
    import argparse
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
    )

    parser = argparse.ArgumentParser(description="Competitor Intelligence Pipeline")
    parser.add_argument("--competitor", "-c", help="Run for a single competitor")
    parser.add_argument("--dry-run", "-n", action="store_true", help="Test without alerts")
    args = parser.parse_args()

    result = run_pipeline(competitor=args.competitor, dry_run=args.dry_run)

    # Summary
    print("\n" + "=" * 60)
    print("📊 PIPELINE COMPLETE — SUMMARY")
    print("=" * 60)
    print(f"  Competitors scraped:    {result['competitors_scraped']}")
    print(f"  Unreachable:            {result['competitors_unreachable']}")
    print(f"  Changes detected:       {len(result['changes_detected'])}")
    print(f"  Feed entries found:     {sum(len(v) for v in result.get('feed_entries', {}).values())}")
    print(f"  Classifications:        {len(result['classifications'])}")
    print(f"  Pricing extracted:      {result.get('pricing_extracted', 0)}")
    print(f"  Alerts sent:            {result['alerts_sent']}")
    print(f"  Errors:                 {len(result['errors'])}")
    for e in result["errors"]:
        print(f"    ⚠️  {e}")
    run_id_val = result['run_id']
    out_path = OUTPUT_DIR / f'pipeline_{run_id_val}.json'
    print(f"\n  📁 Output: {out_path}")
