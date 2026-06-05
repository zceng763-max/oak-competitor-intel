"""
Alert Manager — Notification Handler

Sends alerts for high-relevance competitor changes.
Supports Slack webhook and email (SMTP) as alert channels.

Configure via environment variables:
    ALERT_SLACK_WEBHOOK_URL=https://hooks.slack.com/services/xxx/yyy/zzz
    ALERT_EMAIL_TO=team@thinkcol.co
    ALERT_EMAIL_FROM=pipeline@thinkcol.co
    SMTP_HOST=smtp.sendgrid.net
    SMTP_PORT=587
    SMTP_USER=apikey
    SMTP_PASS=SG.xxxxx

If no alert channel is configured, alerts are logged and written to file.
"""

import json
import logging
import os
import smtplib
from datetime import datetime
from email.mime.text import MIMEText
from pathlib import Path
from typing import Optional

import requests

logger = logging.getLogger(__name__)

ALERTS_DIR = Path(__file__).parent.parent / "data" / "alerts"
ALERTS_DIR.mkdir(parents=True, exist_ok=True)


def send_slack_alert(webhook_url: str, change: dict, classification: dict) -> bool:
    """Send alert via Slack webhook."""
    urgency_emoji = {
        "immediate": "🔴",
        "short_term": "🟡",
        "monitor": "🟢",
    }
    emoji = urgency_emoji.get(classification.get("urgency", "monitor"), "⚪")

    message = {
        "blocks": [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": f"{emoji} Competitor Change Alert: {change.get('competitor', 'Unknown')}",
                },
            },
            {
                "type": "section",
                "fields": [
                    {"type": "mrkdwn", "text": f"*Type:* {classification.get('change_type', 'unknown')}"},
                    {"type": "mrkdwn", "text": f"*Urgency:* {classification.get('urgency', 'unknown')}"},
                    {"type": "mrkdwn", "text": f"*Relevance:* {classification.get('relevance_to_oak', 'unknown')}"},
                    {"type": "mrkdwn", "text": f"*URL:* <{change.get('url', '')}|View Page>"},
                ],
            },
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": f"*Summary:* {change.get('diff_summary', 'No summary')}"},
            },
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": f"*Recommended Action:*\n{classification.get('recommended_action', 'Review change.')}"},
            },
        ]
    }

    try:
        resp = requests.post(webhook_url, json=message, timeout=10)
        resp.raise_for_status()
        return True
    except Exception as e:
        logger.error(f"Slack alert failed: {e}")
        return False


def send_email_alert(
    to_addr: str,
    from_addr: str,
    change: dict,
    classification: dict,
) -> bool:
    """Send alert via SMTP email."""
    subject = f"[Oak Competitor Monitor] {classification.get('urgency', '').upper()} — {change.get('competitor', 'Unknown')}: {classification.get('change_type', 'change detected')}"

    body = f"""
Competitor Change Detected
==========================
Competitor:    {change.get('competitor', 'Unknown')}
URL:           {change.get('url', '')}
Detected At:   {change.get('detected_at', 'unknown')}

Classification:
  Type:        {classification.get('change_type', 'unknown')}
  Relevance:   {classification.get('relevance_to_oak', 'unknown')}
  Urgency:     {classification.get('urgency', 'unknown')}

Summary:
{change.get('diff_summary', 'No summary')}

Recommended Action:
{classification.get('recommended_action', 'Review change.')}

---

Added content:
{chr(10).join(change.get('added', [])[:15]) if change.get('added') else 'None'}

Removed content:
{chr(10).join(change.get('removed', [])[:15]) if change.get('removed') else 'None'}
""".strip()

    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = from_addr
    msg["To"] = to_addr

    try:
        smtp_host = os.getenv("SMTP_HOST", "smtp.sendgrid.net")
        smtp_port = int(os.getenv("SMTP_PORT", "587"))
        smtp_user = os.getenv("SMTP_USER", "")
        smtp_pass = os.getenv("SMTP_PASS", "")

        # Use SSL for port 465, STARTTLS for other ports
        if smtp_port == 465:
            import ssl
            context = ssl.create_default_context()
            with smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=15, context=context) as server:
                if smtp_user and smtp_pass:
                    server.login(smtp_user, smtp_pass)
                server.send_message(msg)
        else:
            with smtplib.SMTP(smtp_host, smtp_port, timeout=15) as server:
                server.starttls()
                if smtp_user and smtp_pass:
                    server.login(smtp_user, smtp_pass)
                server.send_message(msg)
        return True
    except Exception as e:
        logger.error(f"Email alert failed: {e}")
        return False


def send_alert(change: dict, classification: dict) -> bool:
    """
    Send alert for a classified change.
    Tries Slack first, then email, then writes to file.

    Returns True if any alert was successfully sent.
    """
    sent = False

    # Try Slack
    slack_url = os.getenv("ALERT_SLACK_WEBHOOK_URL")
    if slack_url:
        if send_slack_alert(slack_url, change, classification):
            sent = True
            logger.info(f"  ✅ Slack alert sent for {change.get('competitor')}")

    # Try Email
    email_to = os.getenv("ALERT_EMAIL_TO")
    email_from = os.getenv("ALERT_EMAIL_FROM", "pipeline@thinkcol.co")
    if email_to and not sent:
        if send_email_alert(email_to, email_from, change, classification):
            sent = True
            logger.info(f"  ✅ Email alert sent for {change.get('competitor')}")

    # Fallback: write to file
    if not sent:
        alert_file = ALERTS_DIR / f"alert_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{change.get('competitor', 'unknown').replace(' ', '_')}.json"
        alert_data = {**change, "classification": classification}
        with open(alert_file, "w") as f:
            json.dump(alert_data, f, indent=2, ensure_ascii=False, default=str)
        logger.info(f"  📁 Alert saved to {alert_file}")

    return sent
