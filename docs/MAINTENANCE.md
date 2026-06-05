# Maintenance Guide — Competitor Intelligence Pipeline

## How to Maintain & Extend

### 1. Adding Competitors

See RUNBOOK.md Section 5 for step-by-step instructions.

After adding, also update:
- `dashboard/src/pages/CompetitorList.jsx` — Add to the competitor list
- `dashboard/src/pages/Pricing.jsx` — Add pricing row (if direct competitor)
- `docs/README.md` — Update competitor count

### 2. Updating Scraping Targets

Each competitor has `monitor_pages` — the URL paths it scrapes:
```python
"Otter.ai": {
    "monitor_pages": ["/pricing", "/features", "/blog"],
}
```

Add/remove paths here to change what gets monitored.

### 3. Adjusting Change Sensitivity

In `diff_engine.py`, line:
```python
"has_changed": change_ratio > 0.01,  # >1% change = significant
```

Lower threshold (e.g., `0.005`) = more alerts, higher = fewer.
Increase to reduce noise, decrease to catch minor changes.

### 4. Modifying Classification Categories

Edit `CHANGE_CLASSIFICATION_PROMPT` in `classifier.py`:
- Add new `change_type` values
- Adjust relevance/urgency criteria
- Modify the `recommended_action` format

Update the rule-based fallback in `_rule_based_fallback()` to match.

### 5. Updating Competitor RSS Feeds

Edit the `COMPETITOR_FEEDS` dict in `feed_monitor.py`:
```python
COMPETITOR_FEEDS = {
    "Competitor": {
        "blog": "https://competitor.com/blog/feed",
        "changelog": "https://competitor.com/changelog/feed",
    },
}
```

### 6. Dashboard Maintenance

#### Adding a New Dashboard Page

1. Create `src/pages/NewPage.jsx`
2. Add to `PAGES` in `src/App.jsx`
3. Add route in `renderPage()`
4. Add sidebar entry

#### Updating Pricing Data

Edit `src/pages/Pricing.jsx` — the `pricingData` array.

### 7. Gemini API Management

- **Rate limits**: Gemini 2.0 Flash has 1500 RPM free tier
- **Cost monitoring**: Track via pipeline output (`classifications` count)
- **Fallback**: Runs rule-based automatically if Gemini fails
- **Rotating keys**: Update in `.env` only

### 8. Data Storage

#### What to keep

```
data/
├── pipeline_output/   → Keep ~30 days (1.5MB/month)
├── state/             → Current state only (auto-managed)
├── alerts/            → Keep indefinitely (text only)
└── <competitors>/     → Raw scrapes (auto-clean after 7 days)
```

#### Cleanup script

```bash
#!/bin/bash
# Clean data older than 30 days
find data/pipeline_output -name "*.json" -mtime +30 -delete
find data/alerts -name "*.json" -mtime +90 -delete
```

### 9. Upgrading Dependencies

```bash
# Python
pip3 install --upgrade -r requirements.txt

# Node (dashboard)
cd dashboard && npm update

# n8n
npm update -g n8n
```

### 10. Validation Checklist (Before Handover)

- [ ] `python3 pipeline.py --dry-run` runs without errors
- [ ] Dashboard shows sample data when no pipeline output exists
- [ ] All 19 competitors listed in dashboard
- [ ] `.env.example` has all config variables
- [ ] `requirements.txt` has pinned dependencies
- [ ] README is up to date
- [ ] ARCHITECTURE.md reflects actual data flow
- [ ] RUNBOOK.md step-by-step works on a fresh setup
- [ ] Git repo is clean with all files committed
- [ ] No credentials or API keys in code

### 11. Common Maintenance Tasks

| Task | Frequency | Approx Time |
|------|-----------|-------------|
| Review competitor list | Monthly | 15 min |
| Update pricing data | Weekly | 10 min |
| Check pipeline logs | Weekly | 5 min |
| Test Gemini classification | Bi-weekly | 20 min |
| Clean old data files | Monthly | 5 min |
| Update README/docs | Per change | 10 min |
