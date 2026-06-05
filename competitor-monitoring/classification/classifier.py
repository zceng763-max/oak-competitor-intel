"""
Gemini Prompt Templates — Competitor Change Classification

Templates for categorising competitor changes by:
- Type: new feature, pricing change, product launch, partnership, etc.
- Relevance to Oak: high / medium / low
- Urgency for response: immediate / short-term / monitor

ThinkCol provides Gemini API access. Configure via .env file.

Usage:
    from classifier import classify_change
    result = classify_change(change_event)
"""

import json
import os
import logging
from typing import Optional
from pathlib import Path

from dotenv import load_dotenv

# Load .env from project root
env_path = Path(__file__).parent.parent.parent / ".env"
if env_path.exists():
    load_dotenv(env_path)

logger = logging.getLogger(__name__)

# Gemini Prompt — Change Classification
CHANGE_CLASSIFICATION_PROMPT = """You are a competitive intelligence analyst for Oak Meeting AI, an AI meeting assistant focused on the Hong Kong market. Analyse the following competitor change and classify it.

## Competitor Change Data
Competitor: {competitor}
URL: {url}
Change Summary: {diff_summary}
Detected At: {detected_at}

### Added Content (new text on the page):
{added_text}

### Removed Content (text no longer on the page):
{removed_text}

## Classification Rules
Analyse the change and return a JSON object with these fields:

1. **change_type**: One of:
   - "new_feature" — new product capability or feature launch
   - "pricing_change" — price increase, decrease, new tier, free tier changes
   - "product_launch" — new product, major version, or rebranding
   - "partnership" — new integration, partnership, or platform expansion
   - "language_support" — new language support (especially Cantonese/Chinese)
   - "marketing_update" — positioning, messaging, or homepage copy change
   - "enterprise_update" — enterprise plan, SSO, compliance, security update
   - "bug_fix" — minor fixes, maintenance updates
   - "other" — doesn't fit above categories

2. **relevance_to_oak**: One of:
   - "high" — directly competitive: new feature Oak doesn't have, price change undercutting Oak, new Cantonese/Chinese support
   - "medium" — somewhat related: general AI capability that could affect user expectations
   - "low" — not directly relevant: internal updates, unrelated announcements

3. **urgency**: One of:
   - "immediate" — requires response within 1 week (pricing undercut, critical feature gap)
   - "short_term" — requires response within 1 month (new feature to evaluate, marketing shift)
   - "monitor" — observe for now, no immediate action needed

4. **recommended_action**: A short, actionable recommendation for ThinkCol/Oak (1-2 sentences).

5. **reasoning**: Brief justification for the classification (1-2 sentences).

## Output Format
Respond ONLY with a valid JSON object. No markdown, no explanation, no code fences.

```json
{{
  "change_type": "new_feature",
  "relevance_to_oak": "high",
  "urgency": "immediate",
  "recommended_action": "Evaluate adding this feature to Oak's roadmap within the next sprint.",
  "reasoning": "This feature directly competes with Oak's core offering in the HK market."
}}
```
"""


def build_classification_prompt(change_event: dict) -> str:
    """Build the Gemini prompt for a change event."""
    added_text = "\n".join(change_event.get("added", [])[:20])
    removed_text = "\n".join(change_event.get("removed", [])[:20])

    prompt = CHANGE_CLASSIFICATION_PROMPT.format(
        competitor=change_event.get("competitor", "Unknown"),
        url=change_event.get("url", ""),
        diff_summary=change_event.get("diff_summary", "No summary"),
        detected_at=change_event.get("detected_at", ""),
        added_text=added_text or "None",
        removed_text=removed_text or "None",
    )
    return prompt


def parse_classification_response(response_text: str) -> Optional[dict]:
    """Parse Gemini's JSON response into a structured classification."""
    # Strip any code fences
    text = response_text.strip()
    if text.startswith("```json"):
        text = text[7:]
    if text.endswith("```"):
        text = text[:-3]
    text = text.strip()

    # Also handle ``` without json
    if text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    text = text.strip()

    try:
        result = json.loads(text)
        # Validate required fields
        required = ["change_type", "relevance_to_oak", "urgency", "recommended_action", "reasoning"]
        for field in required:
            if field not in result:
                logger.warning(f"Missing field '{field}' in classification response")
                return None
        return result
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse classification JSON: {e}")
        logger.debug(f"Raw response: {response_text[:500]}")
        return None


def classify_change(change_event: dict) -> Optional[dict]:
    """
    Classify a competitor change event using AI API (DeepSeek or Gemini).

    Priority:
    1. DeepSeek API (if DEEPSEEK_API_KEY is set)
    2. Gemini API (if GEMINI_API_KEY is set)
    3. Rule-based fallback

    Returns:
        Classification dict with change_type, relevance, urgency, action, reasoning
    """
    deepseek_key = os.getenv("DEEPSEEK_API_KEY")
    gemini_key = os.getenv("GEMINI_API_KEY")

    # Try DeepSeek first (OpenAI-compatible API)
    if deepseek_key:
        try:
            return _classify_with_deepseek(change_event, deepseek_key)
        except Exception as e:
            logger.warning(f"DeepSeek classification failed: {e}")

    # Try Gemini second
    if gemini_key:
        try:
            return _classify_with_gemini(change_event, gemini_key)
        except Exception as e:
            logger.warning(f"Gemini classification failed: {e}")

    logger.info("No AI API key configured. Using rule-based classification.")
    return _rule_based_fallback(change_event)


def _classify_with_deepseek(change_event: dict, api_key: str) -> Optional[dict]:
    """Call DeepSeek API for classification (OpenAI-compatible)."""
    from openai import OpenAI

    client = OpenAI(
        api_key=api_key,
        base_url="https://api.deepseek.com",
    )
    prompt = build_classification_prompt(change_event)

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1,
        max_tokens=500,
    )

    if not response or not response.choices:
        logger.warning("Empty response from DeepSeek")
        return None

    return parse_classification_response(response.choices[0].message.content)





def _rule_based_fallback(change_event: dict) -> dict:
    """Rule-based classification when Gemini is unavailable."""
    competitor = change_event.get("competitor", "").lower()
    summary = change_event.get("diff_summary", "").lower()
    added = " ".join(change_event.get("added", [])).lower()
    all_text = summary + " " + added

    # Determine change type (check language_support before pricing for Chinese content)
    if any(w in all_text for w in ["cantonese", "chinese", "language", "mandarin", "粤语", "粤", "cantones", "中文"]):
        change_type = "language_support"
    elif any(w in all_text for w in ["price", "pricing", "free", "plan", "tier", "subscription", "per month", "per year"]):
        change_type = "pricing_change"
    elif any(w in all_text for w in ["feature", "launch", "new", "announce", "release", "update", "新增"]):
        change_type = "new_feature"
    elif any(w in all_text for w in ["partner", "integration", "connect", "sync", "集成", "对接"]):
        change_type = "partnership"
    elif any(w in all_text for w in ["enterprise", "sso", "compliance", "security", "gdpr", "合规", "安全"]):
        change_type = "enterprise_update"
    else:
        change_type = "other"

    # Relevance to Oak
    hk_keywords = ["cantonese", "hong kong", "chinese", "asia", "hkg", "粤语", "广东话"]
    if any(w in all_text for w in hk_keywords):
        relevance = "high"
    elif change_type in ("pricing_change", "new_feature"):
        relevance = "medium"
    else:
        relevance = "low"

    # Urgency
    if relevance == "high" and change_type in ("pricing_change", "new_feature", "language_support"):
        urgency = "immediate"
    elif relevance == "high":
        urgency = "short_term"
    else:
        urgency = "monitor"

    return {
        "change_type": change_type,
        "relevance_to_oak": relevance,
        "urgency": urgency,
        "recommended_action": f"Review {competitor}'s changes and assess impact on Oak's market position.",
        "reasoning": f"Rule-based: detected '{change_type}' with relevance '{relevance}' from {competitor}.",
        "classification_method": "rule_based_fallback",
    }
