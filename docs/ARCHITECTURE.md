# Architecture Guide — Competitor Intelligence Pipeline

## System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           n8n Workflow Scheduler                        │
│                    (cron: every 12 hours, configurable)                  │
└───────────────────────────────┬─────────────────────────────────────────┘
                                │ triggers
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                           pipeline.py                                   │
│                                                                         │
│  ┌─────────────┐   ┌──────────────┐   ┌──────────────┐                │
│  │ 1. Scraper  │──▶│ 2. Diff      │──▶│ 3. Feeds     │                │
│  │ (requests   │   │ Engine       │   │ (RSS/Atom)   │                │
│  │  + Play.)   │   └──────┬───────┘   └──────┬───────┘                │
│  └─────────────┘          │                   │                        │
│                           ▼                   ▼                        │
│                    ┌──────────────────────────────┐                    │
│                    │    4. Classifier              │                    │
│                    │   (Gemini API / Rule-based)   │                    │
│                    └──────────────┬───────────────┘                    │
│                                   │                                    │
│                                   ▼                                    │
│                    ┌──────────────────────────────┐                    │
│                    │    5. Alert Manager            │                    │
│                    │   (Slack → Email → File)      │                    │
│                    └──────────────┬───────────────┘                    │
└───────────────────────────────────┼─────────────────────────────────────┘
                                    │ output
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                     data/pipeline_output/                               │
│                    JSON results for dashboard ingestion                │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                     React Dashboard (Vite + Tailwind)                  │
│                                                                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐│
│  │Dashboard │  │Competitor│  │ Changes  │  │ Pricing  │  │ Alerts   ││
│  │  Page    │  │  List    │  │  Feed    │  │  Matrix  │  │  Config  ││
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘  └──────────┘│
└─────────────────────────────────────────────────────────────────────────┘
```

### Data Flow

#### 1. Scraping Layer (`scrapers/`)

```
competitors.py  ──▶  COMPETITORS dict (19 competitors, 40+ URLs)
                         │
                         ▼
scraper.py      ──▶  fetch_static()     → requests + BeautifulSoup
                    fetch_dynamic()     → Playwright (headless Chromium)
                         │
                         ▼
                    data/<competitor>/  → JSON files with content + hash
```

**Fallback Strategy**:
- Primary: Playwright for JS-heavy SPAs (Notion, Fathom, ChatGPT)
- Fallback: requests + BeautifulSoup for static pages
- Granular: each URL auto-detects scraping mode

#### 2. Change Detection (`change-detection/`)

```
scraper output ──▶  diff_engine.detect_changes()
                         │
                    compute diff: old_hash vs new_hash
                         │
                    if changed: line-by-line differ
                         │
                    save new state & return change events

Feed monitor ──▶  feed_monitor.check_all_feeds()
                         │
                    RSS 2.0 + Atom parsing
                         │
                    deduplication via seen_entries.json
```

**State Storage**: `data/state/{competitor}.json`
- Per-URL content hash + content (for diffing)
- Persisted between pipeline runs

#### 3. Classification (`classification/`)

```
change events ──▶  classifier.classify_change()
                         │
                    Gemini API available? ──▶ Yes → Gemini 2.0 Flash
                         │                         │
                         No                          │
                         │                           │
                         ▼                           ▼
                    Rule-based fallback       Structured JSON output:
                         │                   {change_type, relevance,
                         │                    urgency, recommended_action}
                         │
                         ▼
                    Stored in change event + pipeline output
```

**Prompt Template**: `classifier.py` → `CHANGE_CLASSIFICATION_PROMPT`

#### 4. Alerting (`alerts/`)

```
classified changes ──▶  alert_manager.send_alert()
                              │
                    urgency in (immediate, short_term)?
                         │
                    Yes ──▶ Slack webhook (primary)
                         │       │
                         │  No webhook? ──▶ Email (SMTP)
                         │                       │
                         │                  No email? ──▶ File
                         │
                    No  ──▶ Logged only
```

### Data Storage

```
data/
├── <competitor>/           # Raw scraped pages (JSON)
├── state/                   # Last-known state (for diffing)
├── feeds/                   # RSS seen entries (dedup)
│   └── seen_entries.json
├── alerts/                  # Alert log files
└── pipeline_output/         # Full run results (for dashboard)
```

### Gemini Usage & Cost

Each pipeline run calls Gemini for each detected change:
- **Prompt**: ~500-800 tokens (change event + instructions)
- **Response**: ~150-300 tokens (JSON classification)
- **Cost**: ~$0.0002-0.0005 per classification (Gemini 2.0 Flash)
- **Typical run**: 2-10 changes → $0.001-0.005 per run

Add `GEMINI_API_KEY` to `.env` to enable. Without it, rule-based fallback runs silently.

### Performance

- **Full pipeline (19 competitors, 40+ URLs)**: ~3-8 minutes
  - Playwright pages: ~10-30s each
  - Static pages: ~2-5s each
  - Classification: ~1-2s per change
- **Single competitor**: ~30s-2min

### Failover & Error Handling

| Component | Failure Mode | Impact | Recovery |
|-----------|-------------|--------|----------|
| Scraper | URL timeout/error | Single page missed | Logged, continues to next |
| Playwright | Browser crash | Dynamic pages use static fallback | Auto fallback |
| Gemini API | Rate limit/timeout | Classification uses rule-based | Auto fallback |
| Slack webhook | Network error | Alert written to file | Manual review |
| Full pipeline | Critical error | Run halted, error logged | Try single competitor |

### Security

- No credentials stored in code
- All secrets in `.env` (gitignored)
- Pipeline never accesses production data directly
- Model: ThinkCol runs on real data, shares anonymised results
