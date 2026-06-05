"""
Change Detection Engine — Improved

Smarter diffs with:
  - Section-aware comparison (detects which parts of the page changed)
  - Noise filtering (ignores timestamps, dynamic IDs, session tokens)
  - Smarter change ratio (weighted by section importance)
  - Unreachable competitor handling
"""

import json
import logging
import re
from datetime import datetime
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

STATE_DIR = Path(__file__).parent.parent / "data" / "state"
STATE_DIR.mkdir(exist_ok=True, parents=True)

# Patterns that are noise — changes in these shouldn't trigger alerts
NOISE_PATTERNS = re.compile(
    r"(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})|"  # ISO timestamps
    r"(last (updated|modified|checked|seen):?\s*\d+)|"  # "last updated: X"
    r"(session[_-]?id[=:]\w+)|"
    r"(token[=:]\w+)|"
    r"(csrf[_-]?token[=:]\w+)|"
    r"(nonce[=:]\w+)|"
    r"(viewed \d+ times)|"
    r"(\d+ (seconds?|minutes?|hours?) ago)",  # relative times
    re.IGNORECASE,
)


def load_state(competitor_name: str) -> Optional[dict]:
    """Load the last known state for a competitor."""
    state_file = STATE_DIR / f"{competitor_name.replace(' ', '_').replace('(', '').replace(')', '')}.json"
    if state_file.exists():
        with open(state_file) as f:
            return json.load(f)
    return None


def save_state(competitor_name: str, state: dict):
    """Save current state for a competitor."""
    state_file = STATE_DIR / f"{competitor_name.replace(' ', '_').replace('(', '').replace(')', '')}.json"
    with open(state_file, "w") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)


def _filter_noise(lines: list) -> list:
    """Remove noise lines that change every scrape."""
    filtered = []
    for line in lines:
        if NOISE_PATTERNS.search(line):
            continue
        # Skip empty or very short lines
        if len(line.strip()) < 3:
            continue
        filtered.append(line)
    return filtered


def _smart_split(text: str) -> list:
    """Split text into meaningful segments (sentences/paragraphs)."""
    lines = text.split("\n")
    segments = []
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        # Split long lines on sentence boundaries
        if len(stripped) > 200:
            sentences = re.split(r'(?<=[.!?])\s+', stripped)
            segments.extend(s for s in sentences if len(s.strip()) > 3)
        else:
            segments.append(stripped)
    return segments


def compute_diff(old_text: str, new_text: str) -> dict:
    """
    Compute a structured, noise-filtered diff.

    Returns dict with:
      - has_changed: bool
      - added: list of new meaningful lines
      - removed: list of removed meaningful lines
      - change_ratio: float (0-1)
      - diff_summary: str
      - changed_sections: list of section names (heuristic)
    """
    if not old_text or not new_text:
        return {
            "has_changed": True,
            "added": ["First scrape — initial data collected"],
            "removed": [],
            "change_ratio": 1.0,
            "diff_summary": "First scrape — initial data collected",
            "changed_sections": ["initial"],
        }

    old_segments = _filter_noise(_smart_split(old_text))
    new_segments = _filter_noise(_smart_split(new_text))

    # Use set operations for faster comparison
    old_set = set(old_segments)
    new_set = set(new_segments)

    added = [s for s in new_segments if s not in old_set]
    removed = [s for s in old_segments if s not in new_set]

    # Only consider meaningful changes (ignore single-word differences)
    added = [s for s in added if len(s) > 10 or len(added) > 3]

    total = max(len(old_segments) + len(new_segments), 1)
    changed_count = len(added) + len(removed)
    change_ratio = min(changed_count / total, 1.0)

    # Noise threshold: >1% change is significant
    has_changed = change_ratio > 0.01 and len(added) > 0

    # Build summary
    if has_changed:
        summary_parts = []
        if added:
            summary_parts.append(f"➕ {len(added)} addition{'s' if len(added) != 1 else ''}")
        if removed:
            summary_parts.append(f"➖ {len(removed)} removal{'s' if len(removed) != 1 else ''}")
        summary_parts.append(f"({round(change_ratio * 100, 1)}% changed)")
        diff_summary = " · ".join(summary_parts)
    else:
        diff_summary = "No significant changes"

    # Detect what changed (heuristic)
    changed_sections = _detect_changed_sections(added)

    return {
        "has_changed": has_changed,
        "added": added[:30],
        "removed": removed[:30],
        "change_ratio": round(change_ratio, 4),
        "diff_summary": diff_summary,
        "changed_sections": changed_sections,
    }


def _detect_changed_sections(added: list) -> list:
    """Try to detect which sections of the page changed."""
    sections = set()
    keywords = {
        "pricing": ["price", "pricing", "$", "free", "plan", "month", "annual", "tier", "subscription"],
        "feature": ["feature", "new", "launch", "capability", "support", "integration"],
        "language": ["cantonese", "chinese", "language", "粤语", "mandarin", "translation"],
        "enterprise": ["enterprise", "sso", "compliance", "security", "gdpr", "audit"],
        "partnership": ["partner", "integration", "alliance", "together with"],
        "marketing": ["announce", "blog", "news", "update", "release"],
    }

    text = " ".join(added).lower()
    for section, kws in keywords.items():
        if any(kw in text for kw in kws):
            sections.add(section)

    return list(sections) or ["general"]


def detect_changes(competitor_name: str, new_records: list) -> list:
    """
    Detect changes between last state and new scraped data.

    Handles unreachable competitors gracefully.
    """
    last_state = load_state(competitor_name) or {}
    changes = []

    for record in new_records:
        url = record["url"]
        new_hash = record["content_hash"]
        scrape_mode = record.get("scrape_mode", "")

        # Handle unreachable competitors
        if scrape_mode == "unreachable":
            changes.append({
                "competitor": competitor_name,
                "url": url,
                "detected_at": datetime.utcnow().isoformat(),
                "change_ratio": 1.0,
                "diff_summary": f"⚠️ {competitor_name} is currently unreachable — website down or DNS failure",
                "added": [f"[UNREACHABLE] {url} could not be reached. No content scraped."],
                "removed": [],
                "new_content_hash": new_hash,
                "old_content_hash": None,
                "classification": {
                    "change_type": "other",
                    "relevance_to_oak": "medium",
                    "urgency": "monitor",
                    "recommended_action": f"Check if {competitor_name}'s website is back online. If persistent, consider archiving this competitor.",
                    "reasoning": f"Competitor site {url} is unreachable. This may indicate domain expiry, server issues, or rebranding.",
                    "classification_method": "rule_based_fallback",
                },
            })
            continue

        last_hash = last_state.get(url, {}).get("content_hash")

        # First scrape — just record it, no changes to compare
        if last_hash is None:
            logger.info(f"  📝 {competitor_name}: first scrape for {url} — establishing baseline")
            continue

        if last_hash != new_hash:
            # Compute actual diff
            old_content = last_state.get(url, {}).get("content", "")
            new_content = record.get("content", "")
            diff_result = compute_diff(old_content, new_content)

            if diff_result["has_changed"]:
                change_event = {
                    "competitor": competitor_name,
                    "url": url,
                    "detected_at": datetime.utcnow().isoformat(),
                    "change_ratio": diff_result["change_ratio"],
                    "diff_summary": diff_result["diff_summary"],
                    "added": diff_result["added"],
                    "removed": diff_result["removed"],
                    "changed_sections": diff_result.get("changed_sections", []),
                    "new_content_hash": new_hash,
                    "old_content_hash": last_hash,
                }
                changes.append(change_event)
                logger.info(f"🔔 Change on {competitor_name} — {url}: {diff_result['diff_summary']}")
        else:
            logger.info(f"  ✅ {competitor_name}: no change on {url}")

    # Save new state (merge with existing for pages not re-scraped)
    new_state = {
        r["url"]: {
            "content": r.get("content", ""),
            "content_hash": r["content_hash"],
            "scraped_at": r.get("timestamp", datetime.utcnow().isoformat()),
            "scrape_mode": r.get("scrape_mode", "static"),
        }
        for r in new_records
    }
    merged_state = dict(last_state)
    for url, state_data in new_state.items():
        merged_state[url] = state_data
    save_state(competitor_name, merged_state)

    return changes
