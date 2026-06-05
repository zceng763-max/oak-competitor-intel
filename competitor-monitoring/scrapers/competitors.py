"""
Competitor configuration for Oak Meeting AI competitive monitoring.

This module defines all tracked competitors, their URLs, and scraping targets.
Add new competitors here to extend monitoring.

Usage:
    from competitors import COMPETITORS, COMPETITOR_NAMES
"""

COMPETITORS = {
    # === Direct Competitors — Global Leaders ===
    "Otter.ai": {
        "category": "Direct — Global Leader",
        "url": "https://otter.ai",
        "pricing_url": "https://otter.ai/pricing",
        "changelog_url": "https://otter.ai/changelog",
        "blog_url": "https://otter.ai/blog",
        "monitor_pages": ["/pricing", "/features", "/blog"],
        "notes": "AI meeting assistant, real-time transcription",
    },
    "Fireflies.ai": {
        "category": "Direct — Global Leader",
        "url": "https://fireflies.ai",
        "pricing_url": "https://fireflies.ai/pricing",
        "changelog_url": "https://fireflies.ai/blog",
        "blog_url": "https://fireflies.ai/blog",
        "monitor_pages": ["/pricing", "/features", "/integrations"],
        "notes": "Auto-joins meetings, records + transcribes",
    },
    "Notta": {
        "category": "Direct — Global Leader",
        "url": "https://www.notta.ai",
        "pricing_url": "https://www.notta.ai/en/pricing",
        "changelog_url": None,
        "blog_url": "https://notta.ai/en/blog",
        "monitor_pages": ["/en/pricing", "/features"],
        "notes": "Real-time transcription, supports Japanese/Chinese",
    },
    "Fathom": {
        "category": "Direct — Global Leader",
        "url": "https://fathom.video",
        "pricing_url": "https://fathom.video/pricing",
        "changelog_url": "https://fathom.video/changelog",
        "blog_url": "https://fathom.video/blog",
        "monitor_pages": ["/pricing", "/features", "/changelog"],
        "notes": "Free-to-use meeting assistant with highlights",
    },
    "Granola": {
        "category": "Direct — Global Leader",
        "url": "https://granola.ai",
        "pricing_url": "https://granola.ai/pricing",
        "changelog_url": None,
        "blog_url": None,
        "monitor_pages": ["/", "/pricing"],
        "notes": "AI meeting notes that look like you typed them",
    },
    "tl;dv": {
        "category": "Direct — Global Leader",
        "url": "https://tldv.io",
        "pricing_url": "https://tldv.io/#pricing",
        "changelog_url": "https://tldv.io/blog",
        "blog_url": "https://tldv.io/blog",
        "monitor_pages": ["/", "/features", "/#pricing"],
        "notes": "Meeting recorder with AI timestamped notes",
    },

    # === Direct Competitors — Hong Kong / Regional Specialists ===
    "Subanana": {
        "category": "Direct — HK/Regional",
        "url": "https://subanana.com",
        "pricing_url": None,
        "changelog_url": None,
        "blog_url": None,
        "monitor_pages": ["/"],
        "notes": "HK-based Cantonese transcription tool",
    },
    "Karmet": {
        "category": "Direct — HK/Regional",
        "url": "https://www.karmet.ai",
        "pricing_url": None,
        "changelog_url": None,
        "blog_url": None,
        "monitor_pages": ["/"],
        "notes": "HK-based real-time meeting translation",
    },
    "VoiceAI": {
        "category": "Direct — HK/Regional",
        "url": "https://voiceai.hk",
        "pricing_url": None,
        "changelog_url": None,
        "blog_url": None,
        "monitor_pages": ["/"],
        "notes": "Cantonese voice AI platform",
    },
    "Tongyi Tingwu": {
        "category": "Direct — HK/Regional",
        "url": "https://tingwu.aliyun.com",
        "pricing_url": "https://tingwu.aliyun.com/pricing",
        "changelog_url": None,
        "blog_url": None,
        "monitor_pages": ["/", "/tingwu/pricing"],
        "notes": "Alibaba's meeting transcription (通义听悟)",
    },
    "CantoSub AI": {
        "category": "Direct — HK/Regional",
        "url": "https://cantosub.ai",
        "pricing_url": None,
        "changelog_url": None,
        "blog_url": None,
        "monitor_pages": ["/"],
        "notes": "Cantonese subtitling and transcription AI",
    },

    # === Indirect Competitors ===
    "ChatGPT": {
        "category": "Indirect — General AI",
        "url": "https://chatgpt.com",
        "pricing_url": "https://openai.com/pricing",
        "changelog_url": "https://openai.com/changelog",
        "blog_url": "https://openai.com/blog",
        "monitor_pages": ["/changelog"],
        "extra_scrape_urls": ["https://openai.com/pricing"],
        "notes": "General AI chatbot with meeting-related plugins",
    },
    "Gemini": {
        "category": "Indirect — General AI",
        "url": "https://gemini.google.com",
        "pricing_url": "https://ai.google.dev/pricing",
        "changelog_url": "https://ai.google.dev/release-notes",
        "blog_url": "https://ai.googleblog.com",
        "monitor_pages": ["/"],
        "extra_scrape_urls": ["https://ai.google.dev/pricing"],
        "notes": "Google's multimodal AI, competing on meeting features",
    },
    "Claude": {
        "category": "Indirect — General AI",
        "url": "https://claude.ai",
        "pricing_url": "https://anthropic.com/pricing",
        "changelog_url": "https://anthropic.com/release-notes",
        "blog_url": "https://anthropic.com/blog",
        "monitor_pages": ["/"],
        "extra_scrape_urls": ["https://anthropic.com/pricing", "https://docs.anthropic.com/en/pricing"],
        "notes": "Anthropic's AI assistant, functions for note-taking",
    },
    "Manus": {
        "category": "Indirect — General AI",
        "url": "https://manus.im",
        "pricing_url": None,
        "changelog_url": None,
        "blog_url": None,
        "monitor_pages": ["/"],
        "notes": "AI agent platform, potential meeting automation",
    },
    "Microsoft Teams (Copilot)": {
        "category": "Indirect — Native Platform",
        "url": "https://www.microsoft.com/en-us/microsoft-teams/",
        "pricing_url": "https://www.microsoft.com/en-us/microsoft-teams/microsoft-teams-pricing",
        "changelog_url": "https://learn.microsoft.com/en-us/microsoftteams/teams-whats-new",
        "blog_url": "https://techcommunity.microsoft.com/category/microsoft-teams",
        "monitor_pages": ["/", "/microsoft-teams-pricing"],
        "notes": "Teams Copilot offers meeting recaps and action items",
    },
    "Zoom AI Companion": {
        "category": "Indirect — Native Platform",
        "url": "https://zoom.us",
        "pricing_url": "https://zoom.us/pricing",
        "changelog_url": "https://support.zoom.us/hc/en-us/categories/200101697-Release-Notes",
        "blog_url": "https://blog.zoom.us",
        "monitor_pages": ["/ai-companion", "/pricing"],
        "notes": "Zoom's built-in meeting summary AI",
    },
    "Notion": {
        "category": "Indirect — Productivity",
        "url": "https://notion.so",
        "pricing_url": "https://notion.so/pricing",
        "changelog_url": "https://notion.so/changelog",
        "blog_url": "https://notion.so/blog",
        "monitor_pages": ["/changelog", "/pricing"],
        "notes": "Productivity workspace with AI note features",
    },
    "Perplexity AI": {
        "category": "Indirect — Research",
        "url": "https://perplexity.ai",
        "pricing_url": "https://perplexity.ai/pricing",
        "changelog_url": None,
        "blog_url": "https://perplexity.ai/blog",
        "monitor_pages": ["/", "/pricing"],
        "notes": "AI search engine with deep research capabilities",
    },
}

# Helper: ordered category groups for dashboards
CATEGORY_ORDER = [
    "Direct — Global Leader",
    "Direct — HK/Regional",
    "Indirect — General AI",
    "Indirect — Native Platform",
    "Indirect — Productivity",
    "Indirect — Research",
]

COMPETITOR_NAMES = list(COMPETITORS.keys())
