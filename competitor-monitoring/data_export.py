"""
Data Export — Copies pipeline results to the Dashboard's public/data directory

Always merges with pricing_baseline to ensure all 19 competitors have data.
"""

import json
import shutil
from datetime import datetime
from pathlib import Path

PIPELINE_OUTPUT_DIR = Path(__file__).parent.parent / "data" / "pipeline_output"
PRICING_DIR = Path(__file__).parent.parent / "data" / "pricing"
DASHBOARD_DATA_DIR = Path(__file__).parent.parent / "dashboard" / "public" / "data"

DASHBOARD_DATA_DIR.mkdir(parents=True, exist_ok=True)


def merge_pricing_with_baseline(baseline, auto_pricing_path):
    """Merge baseline pricing with DeepSeek auto-extracted data.
    Baseline always wins for completeness."""
    # Load baseline
    from pricing_baseline import ALL_PRICING as baseline_data

    # Load auto-extracted
    auto_data = {}
    if auto_pricing_path and auto_pricing_path.exists():
        try:
            with open(auto_pricing_path) as f:
                auto = json.load(f)
            for c in auto.get("competitors", []):
                auto_data[c["competitor"]] = c
        except Exception:
            pass

    # Merge: use baseline as base, override plans from auto if available
    merged = []
    for comp_name, base in baseline_data.items():
        entry = {
            "competitor": comp_name,
            "category": base.get("category", ""),
            "currency": base.get("currency"),
            "plans": base.get("plans", []),
            "free_tier_notes": base.get("free_tier_notes", ""),
            "pricing_notes": base.get("pricing_notes", ""),
        }

        # If DeepSeek extracted plans for this competitor and has actual plans, prefer auto
        if comp_name in auto_data and auto_data[comp_name].get("plans"):
            auto_plans = auto_data[comp_name]["plans"]
            if auto_plans and len(auto_plans) > 0:
                entry["plans"] = auto_plans
                entry["pricing_notes"] = auto_data[comp_name].get(
                    "pricing_notes", entry["pricing_notes"]
                )
                entry["source"] = "DeepSeek auto-extracted"
            else:
                entry["source"] = "Baseline (manual)"
        else:
            entry["source"] = "Baseline (manual)"

        merged.append(entry)

    return {
        "last_updated": datetime.utcnow().isoformat(),
        "competitors": merged,
        "note": "All prices include currency labels. Auto-extracted + Baseline merge.",
    }


def export_to_dashboard():
    """Copy the latest data from every source into the dashboard data dir."""
    exports = {}

    # 1. Latest pipeline run
    pipeline_files = sorted(PIPELINE_OUTPUT_DIR.glob("pipeline_*.json"))
    if pipeline_files:
        latest = pipeline_files[-1]
        shutil.copy(latest, DASHBOARD_DATA_DIR / "latest_pipeline.json")
        exports["pipeline"] = {
            "file": str(latest.name),
            "time": datetime.fromtimestamp(latest.stat().st_mtime).isoformat(),
            "source": "pipeline_output",
        }
        print(f"  Pipeline: {latest.name}")

    # 2. Pricing data (merge baseline + auto-extracted)
    auto_pricing_path = None
    pricing_files = sorted(PRICING_DIR.glob("pricing_*.json"))
    if pricing_files:
        auto_pricing_path = pricing_files[-1]
        exports["pricing"] = {
            "file": str(pricing_files[-1].name),
            "time": datetime.fromtimestamp(pricing_files[-1].stat().st_mtime).isoformat(),
            "source": "pricing_extractor + baseline merge",
        }

    pricing_data = merge_pricing_with_baseline(baseline=None, auto_pricing_path=auto_pricing_path)

    with open(DASHBOARD_DATA_DIR / "pricing_data.json", "w") as f:
        json.dump(pricing_data, f, indent=2, ensure_ascii=False)

    auto_count = sum(1 for c in pricing_data["competitors"] if c.get("source") == "DeepSeek auto-extracted")
    manual_count = sum(1 for c in pricing_data["competitors"] if c.get("source") != "DeepSeek auto-extracted")
    print(f"  Pricing: {len(pricing_data['competitors'])} competitors ({auto_count} auto, {manual_count} baseline)")

    # 3. Competitor list
    import sys
    sys.path.insert(0, str(Path(__file__).parent / "scrapers"))
    from competitors import COMPETITORS, CATEGORY_ORDER

    competitors_by_category = {}
    for name, config in COMPETITORS.items():
        cat = config.get("category", "Other")
        if cat not in competitors_by_category:
            competitors_by_category[cat] = []
        competitors_by_category[cat].append({
            "name": name,
            "url": config["url"],
            "notes": config.get("notes", ""),
        })

    competitor_list = {
        "last_updated": datetime.utcnow().isoformat(),
        "total": len(COMPETITORS),
        "categories": [],
    }
    for cat in CATEGORY_ORDER:
        if cat in competitors_by_category:
            competitor_list["categories"].append({
                "name": cat,
                "competitors": competitors_by_category[cat],
            })
    for cat, comps in competitors_by_category.items():
        if cat not in CATEGORY_ORDER:
            competitor_list["categories"].append({"name": cat, "competitors": comps})

    with open(DASHBOARD_DATA_DIR / "competitors.json", "w") as f:
        json.dump(competitor_list, f, indent=2, ensure_ascii=False)
    print(f"  Competitors: {len(COMPETITORS)} entries")

    # 4. Recent alerts
    alerts_dir = Path(__file__).parent / "data" / "alerts"
    recent_alerts = {"last_updated": datetime.utcnow().isoformat(), "alerts": []}
    if alerts_dir.exists():
        alert_files = sorted(alerts_dir.glob("alert_*.json"), reverse=True)[:20]
        for af in alert_files:
            try:
                with open(af) as f:
                    alert_data = json.load(f)
                    recent_alerts["alerts"].append(alert_data)
            except Exception:
                pass
    with open(DASHBOARD_DATA_DIR / "alerts.json", "w") as f:
        json.dump(recent_alerts, f, indent=2, ensure_ascii=False)
    print(f"  Alerts: {len(recent_alerts['alerts'])} entries")

    # 5. Manifest
    manifest = {
        "last_export": datetime.utcnow().isoformat(),
        "sources": exports,
    }
    with open(DASHBOARD_DATA_DIR / "manifest.json", "w") as f:
        json.dump(manifest, f, indent=2)
    print(f"\nAll data exported to {DASHBOARD_DATA_DIR}")


if __name__ == "__main__":
    export_to_dashboard()
