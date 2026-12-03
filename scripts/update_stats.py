"""Reads downloads, rating and review count for every app from Google Play
and writes them to stats.json. The websites load stats.json, so their numbers
stay current without redeploying. Run daily by .github/workflows/stats.yml.
"""
import json
from pathlib import Path

from google_play_scraper import app as play_app

ROOT = Path(__file__).resolve().parent.parent


def short_installs(n):
    """150000 -> '100K+' style, matching how Play shows install buckets."""
    if n is None:
        return None
    for size, suffix in ((1_000_000_000, "B"), (1_000_000, "M"), (1_000, "K")):
        if n >= size:
            value = n / size
            text = f"{value:.0f}" if value >= 10 or value == int(value) else f"{value:.1f}".rstrip("0").rstrip(".")
            return f"{text}{suffix}+"
    return f"{n}+"


def bucket(installs_text, real):
    """Play's own bucket ('100,000+') -> '100K+'. Falls back to the real count."""
    if installs_text:
        digits = installs_text.replace(",", "").replace("+", "").strip()
        if digits.isdigit():
            return short_installs(int(digits))
    return short_installs(real)


def main():
    apps = json.loads((ROOT / "apps.json").read_text(encoding="utf-8"))
    out_file = ROOT / "stats.json"
    old = json.loads(out_file.read_text(encoding="utf-8")) if out_file.exists() else {}
    stats = {}
    for key, a in apps.items():
        try:
            d = play_app(a["package"], lang="en", country="us")
            stats[key] = {
                "downloads": bucket(d.get("installs"), d.get("realInstalls")),
                "rating": f"{d['score']:.1f}" if d.get("score") else None,
                "reviews": f"{d['ratings']:,}" if d.get("ratings") else None,
            }
            print(key, stats[key])
        except Exception as e:  # keep the last good numbers if Play can't be read
            print(key, "failed:", e)
            if key in old:
                stats[key] = old[key]
    out_file.write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
