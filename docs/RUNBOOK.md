# RUNBOOK — Competitor Intelligence Pipeline Operations

## Overview

This runbook covers how to run, monitor, and troubleshoot the competitor intelligence pipeline.

## Prerequisites

```bash
# Verify Python 3.9+
python3 --version

# Verify Node 18+ (for dashboard)
node --version

# Verify n8n is installed (optional, for scheduling)
n8n --version
```

## 1. Running the Python Pipeline

### One-time Run

```bash
cd ~/Desktop/streamB/competitor-monitoring

# Dry run (no alerts sent)
python3 pipeline.py --dry-run

# Full run
python3 pipeline.py

# Run for a single competitor
python3 pipeline.py --competitor "Fathom"
```

### Expected Output

```
09:00:01 [INFO] ============================================================
09:00:01 [INFO] 🔍 Step 1: Scraping competitor pages
09:00:01 [INFO] ============================================================
09:00:02 [INFO] ✅ Scraped Otter.ai: https://otter.ai/pricing
09:00:05 [INFO] ✅ Scraped Otter.ai: https://otter.ai/features
...
09:05:30 [INFO] 📁 Pipeline results saved to data/pipeline_output/pipeline_20260506_090000.json

📊 PIPELINE COMPLETE — SUMMARY
  Competitors scraped:  19
  Changes detected:     3
  Feed entries found:   2
  Classifications:      3
  Alerts sent:          1
  Errors:               0
```

### Output Files

- **Pipeline results**: `data/pipeline_output/pipeline_<run_id>.json`
- **Raw scraped pages**: `data/<competitor>/<page>_<timestamp>.json`
- **Alerts**: `data/alerts/alert_<timestamp>_<competitor>.json`
- **State files**: `data/state/<competitor>.json` (for change detection)

## 2. Running the React Dashboard

### Development Mode

```bash
cd ~/Desktop/streamB/dashboard
npm install    # first time only
npm run dev    # starts on http://localhost:3000
```

### Production Build

```bash
cd ~/Desktop/streamB/dashboard
npm run build
npm run preview  # preview production build
```

The production build goes to `dashboard/dist/`. Deploy this folder to any static hosting.

### How the Dashboard Gets Data

The dashboard currently loads sample data from `public/sample-data/pipeline_output.json`. In production:

**Option A: Static file** — Copy the latest pipeline output into the dashboard's `public/` folder:
```bash
cp competitor-monitoring/data/pipeline_output/latest.json dashboard/public/data/
```

**Option B: Webhook** — Configure n8n to serve pipeline output via an API endpoint.

**Option C: Auto-ingest** — Run a script that watches for new pipeline output and updates the dashboard.

## 3. Setting Up n8n (Scheduled Runs)

### Installation

```bash
npm install -g n8n
```

### Start n8n

```bash
n8n start
```

This starts the n8n editor at `http://localhost:5678`.

### Import the Workflow

1. Open `http://localhost:5678` in browser
2. Go to **Workflows** → **Import from File**
3. Select `workflows/competitor_pipeline_n8n.json`
4. Activate the workflow

The workflow:
- Runs the pipeline every 12 hours
- Sends Slack notification on completion
- Sends Slack alert on failure

### Configuring n8n Credentials

In n8n, add these credentials:
- **Slack**: Create a webhook in your Slack workspace
- **Environment variables**: Copy `.env` content to n8n's environment

### Alternative: Cron Job

If n8n isn't available, use cron:

```bash
# Edit crontab
crontab -e

# Add: Run pipeline every 12 hours
0 */12 * * * cd ~/Desktop/streamB/competitor-monitoring && python3 pipeline.py >> logs/pipeline.log 2>&1
```

## 4. Configuring Alerts

### Slack Webhook

1. Go to `https://api.slack.com/apps`
2. Create an app or use existing
3. Enable **Incoming Webhooks**
4. Create a webhook for channel `#oak-competitor-alerts`
5. Copy webhook URL to `.env`:
   ```
   ALERT_SLACK_WEBHOOK_URL=https://hooks.slack.com/services/T00/B00/xxxxx
   ALERT_SLACK_CHANNEL=#oak-competitor-alerts
   ```

### Email (SMTP)

```env
ALERT_EMAIL_TO=team@thinkcol.co
ALERT_EMAIL_FROM=pipeline@thinkcol.co
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USER=apikey
SMTP_PASS=SG.xxxxx
```

### Without Alert Channel

If no alert channel is configured, alerts are written to `data/alerts/` as JSON files.

## 5. Adding a New Competitor

1. Open `competitor-monitoring/scrapers/competitors.py`
2. Add an entry to the `COMPETITORS` dict:
   ```python
   "CompetitorName": {
       "category": "Direct — Global Leader",
       "url": "https://competitor.com",
       "pricing_url": "https://competitor.com/pricing",
       "blog_url": "https://competitor.com/blog",
       "changelog_url": None,
       "monitor_pages": ["/", "/pricing"],
       "notes": "Description of competitor",
   },
   ```
3. Run pipeline to verify: `python3 pipeline.py --competitor "CompetitorName"`

## 6. Troubleshooting

### Pipeline fails with "Playwright not installed"

```bash
pip3 install playwright
playwright install chromium
```

### "No module named 'google.generativeai'"

```bash
pip3 install -r requirements.txt
```

### Single competitor scraping fails

The scraper logs individual failures and continues. Check the error log:
```
2026-05-06 [WARNING] ❌ Static fetch failed for https://subanana.com: Connection timeout
```

Some smaller HK competitors may not have functioning websites. The scraper handles this gracefully.

### Dashboard shows no data

The dashboard expects pipeline output at `public/sample-data/pipeline_output.json`. Run the pipeline first, or copy the latest output:
```bash
cp competitor-monitoring/data/pipeline_output/pipeline_*.json dashboard/public/sample-data/pipeline_output.json
```

### "No change" when there should be

Check state files in `data/state/`. Delete them to force a re-scan:
```bash
rm -rf data/state/*
```

This treats the next run as "first scrape" for all competitors.
