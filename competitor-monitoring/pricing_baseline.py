"""
Pricing Baseline — authoritative pricing data for all 19 competitors

This file is the SOURCE OF TRUTH for pricing data.
It merges:
  1. DeepSeek auto-extracted data (when available)
  2. Manually curated data (for JS-heavy / blocked sites)
  3. Manual always wins: run data_export.py to merge with latest auto-extraction

Run:  python3 pricing_baseline.py
"""

# All 19 competitors with known pricing
# Currency labels: USD$, CNY¥, HKD$
ALL_PRICING = {
    "Otter.ai": {
        "category": "Direct — Global Leader",
        "currency": "USD",
        "plans": [
            {"plan_name": "Basic", "price_monthly": "USD$0 (Free)"},
            {"plan_name": "Pro", "price_monthly": "USD$8.33/mo (billed annually)"},
            {"plan_name": "Business", "price_monthly": "USD$19.99/mo (billed annually)"},
            {"plan_name": "Enterprise", "price_monthly": "Custom"},
        ],
        "free_tier_notes": "Free: 300 transcription min/mo, 30 min max per conversation",
        "pricing_notes": "Auto-extracted from otter.ai/pricing. USD pricing.",
    },
    "Fireflies.ai": {
        "category": "Direct — Global Leader",
        "currency": "USD",
        "plans": [
            {"plan_name": "Pro", "price_monthly": "USD$18/mo"},
            {"plan_name": "Business", "price_monthly": "USD$29/mo"},
            {"plan_name": "Enterprise", "price_monthly": "USD$39/mo"},
        ],
        "free_tier_notes": "Limited free tier available",
        "pricing_notes": "Auto-extracted from fireflies.ai/pricing. USD pricing.",
    },
    "Notta": {
        "category": "Direct — Global Leader",
        "currency": "USD",
        "plans": [
            {"plan_name": "Free", "price_monthly": "USD$0"},
            {"plan_name": "Pro", "price_monthly": "USD$8.17/mo (annual: USD$97.99/yr)"},
            {"plan_name": "Business", "price_monthly": "USD$16.67/mo (annual: USD$199.99/yr)"},
            {"plan_name": "Enterprise", "price_monthly": "Custom"},
        ],
        "free_tier_notes": "Free: 120 transcription min/mo, 3 min per recording, 50 file uploads/mo",
        "pricing_notes": "From notta.ai/en/pricing (global EN page). USD pricing.",
    },
    "Fathom": {
        "category": "Direct — Global Leader",
        "currency": "USD",
        "plans": [
            {"plan_name": "Free", "price_monthly": "USD$0"},
            {"plan_name": "Premium", "price_monthly": "USD$20/mo"},
            {"plan_name": "Team", "price_monthly": "USD$19/mo"},
            {"plan_name": "Business", "price_monthly": "USD$34/mo"},
        ],
        "free_tier_notes": "Free: unlimited meetings with AI summaries",
        "pricing_notes": "Auto-extracted from fathom.video/pricing. USD pricing.",
    },
    "Granola": {
        "category": "Direct — Global Leader",
        "currency": "USD",
        "plans": [
            {"plan_name": "Basic", "price_monthly": "USD$0"},
            {"plan_name": "Business", "price_monthly": "USD$14/mo"},
            {"plan_name": "Enterprise", "price_monthly": "USD$35/mo"},
        ],
        "free_tier_notes": "Free: AI meeting notes, limited meeting history",
        "pricing_notes": "Auto-extracted from granola.ai/pricing. USD pricing.",
    },
    "tl;dv": {
        "category": "Direct — Global Leader",
        "currency": "USD",
        "plans": [
            {"plan_name": "Free", "price_monthly": "Free (USD)"},
            {"plan_name": "Pro", "price_monthly": "USD$18/mo"},
            {"plan_name": "Business", "price_monthly": "USD$30/mo"},
            {"plan_name": "Enterprise", "price_monthly": "Custom"},
        ],
        "free_tier_notes": "Free: 40 min per meeting limit with AI notes",
        "pricing_notes": "Manual from public website. JS-rendered pricing (# hash route).",
    },
    "Subanana": {
        "category": "Direct — HK/Regional",
        "currency": "USD",
        "plans": [
            {"plan_name": "Free", "price_monthly": "USD$0"},
            {"plan_name": "Subscription", "price_monthly": "From USD$9/mo"},
        ],
        "free_tier_notes": "Free tier with limited features",
        "pricing_notes": "Auto-extracted from subanana.com homepage. USD pricing.",
    },
    "Tongyi Tingwu": {
        "category": "Direct — HK/Regional",
        "currency": "CNY",
        "plans": [
            {"plan_name": "Free", "price_monthly": "CNY¥0"},
            {"plan_name": "Pro", "price_monthly": "CNY¥1,185/mo"},
            {"plan_name": "Business", "price_monthly": "CNY¥2,508/mo"},
            {"plan_name": "Enterprise", "price_monthly": "Custom"},
        ],
        "free_tier_notes": "Free trial with limited transcription hours",
        "pricing_notes": "Alibaba Tongyi Tingwu. 100% JS-rendered page. Pricing from public info.",
    },
    "Karmet": {
        "category": "Direct — HK/Regional",
        "currency": None,
        "plans": [],
        "pricing_notes": "Website unreachable (DNS does not resolve). No pricing data.",
    },
    "VoiceAI": {
        "category": "Direct — HK/Regional",
        "currency": None,
        "plans": [],
        "pricing_notes": "Website unreachable (voiceai.hk DNS does not resolve).",
    },
    "CantoSub AI": {
        "category": "Direct — HK/Regional",
        "currency": None,
        "plans": [],
        "pricing_notes": "Website unreachable (cantosub.ai DNS does not resolve).",
    },
    "ChatGPT": {
        "category": "Indirect — General AI",
        "currency": "USD",
        "plans": [
            {"plan_name": "Free", "price_monthly": "Free"},
            {"plan_name": "Plus", "price_monthly": "USD$20/mo"},
            {"plan_name": "Pro", "price_monthly": "USD$200/mo"},
            {"plan_name": "Team", "price_monthly": "USD$25/user/mo"},
        ],
        "free_tier_notes": "Free: GPT-4o mini with limited messages",
        "pricing_notes": "From openai.com/pricing. ChatGPT Plus/Pro/Team tiers.",
    },
    "Gemini": {
        "category": "Indirect — General AI",
        "currency": "USD",
        "plans": [
            {"plan_name": "Free", "price_monthly": "Free (USD)"},
            {"plan_name": "Gemini Advanced", "price_monthly": "USD$19.99/mo (via Google One)"},
        ],
        "free_tier_notes": "Gemini 2.0 Flash free tier. API: pay-per-token.",
        "pricing_notes": "Manual from Google One pricing. API at ai.google.dev/pricing.",
    },
    "Claude": {
        "category": "Indirect — General AI",
        "currency": "USD",
        "plans": [
            {"plan_name": "Pro", "price_monthly": "USD$20/mo"},
            {"plan_name": "Team", "price_monthly": "USD$25/user/mo"},
            {"plan_name": "Enterprise", "price_monthly": "Custom"},
        ],
        "free_tier_notes": "Free tier via claude.ai with limited conversations",
        "pricing_notes": "Manual. API: Sonnet $3/$15 per 1M tokens.",
    },
    "Manus": {
        "category": "Indirect — General AI",
        "currency": None,
        "plans": [],
        "pricing_notes": "No public pricing available. Early-stage AI agent platform (manus.im).",
    },
    "Microsoft Teams (Copilot)": {
        "category": "Indirect — Native Platform",
        "currency": "USD",
        "plans": [
            {"plan_name": "Teams Essentials", "price_monthly": "USD$4/user/mo"},
            {"plan_name": "M365 Business Basic", "price_monthly": "USD$6/user/mo"},
            {"plan_name": "M365 Business Standard", "price_monthly": "USD$12.50/user/mo"},
            {"plan_name": "Copilot for M365", "price_monthly": "USD$30/user/mo"},
        ],
        "free_tier_notes": "Teams free tier available with limited features",
        "pricing_notes": "Manual from microsoft.com. Copilot add-on on top of M365 subscription.",
    },
    "Zoom AI Companion": {
        "category": "Indirect — Native Platform",
        "currency": "USD",
        "plans": [
            {"plan_name": "Pro", "price_monthly": "USD$14.99/mo"},
            {"plan_name": "Business", "price_monthly": "USD$19.99/mo"},
            {"plan_name": "Enterprise", "price_monthly": "Custom"},
        ],
        "free_tier_notes": "Free: 40 min meeting limit. AI Companion included with paid plans.",
        "pricing_notes": "From zoom.us/pricing. AI Companion included with paid Zoom plans.",
    },
    "Notion": {
        "category": "Indirect — Productivity",
        "currency": "USD",
        "plans": [
            {"plan_name": "Free", "price_monthly": "USD$0"},
            {"plan_name": "Plus", "price_monthly": "USD$10/mo"},
            {"plan_name": "Business", "price_monthly": "USD$20/mo"},
            {"plan_name": "Enterprise", "price_monthly": "Custom"},
        ],
        "free_tier_notes": "Free with limited blocks and pages",
        "pricing_notes": "Auto-extracted from notion.so/pricing. USD global pricing.",
    },
    "Perplexity AI": {
        "category": "Indirect — Research",
        "currency": "USD",
        "plans": [
            {"plan_name": "Free", "price_monthly": "Free (USD)"},
            {"plan_name": "Pro", "price_monthly": "USD$20/mo"},
            {"plan_name": "Enterprise", "price_monthly": "Custom"},
        ],
        "free_tier_notes": "Free with limited daily queries",
        "pricing_notes": "Manual from public info (perplexity.ai blocked by Cloudflare).",
    },
}
