#!/usr/bin/env python3
"""rebuild_submithub.py -- turn a SubmitHub curators dump into data/reviewers/submithub.json.

The dump comes from the browser (SubmitHub keeps every curator in a
client-side Minimongo store, not an API): on submithub.com/curators run
`Browser.find({name: 'all_blogs'}).fetch()[0].data` and save it as JSON.
See CLAUDE.md "SubmitHub" for the full steps.

Only curators with standing "active" are kept. A missing price means free.

Usage: python scripts/rebuild_submithub.py ~/Downloads/submithub_raw.json
       python scripts/merge_reviewers.py
"""
import datetime as dt
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "reviewers" / "submithub.json"


def convert(x, today):
    g = [s for s in (x.get("genres") or []) if isinstance(s, str)]
    south_asian = "south-asian" in g
    yt = x.get("youtube") or {}
    sp = x.get("spotify") or {}
    shub = f"https://www.submithub.com/blog/{x['slug']}"
    price = x.get("price")
    return {
        "id": x["slug"].replace("_", "-").lower(),
        "category": "submithub",
        "submithub_type": x.get("type") or "",
        "name": (x.get("name") or "").strip(),
        "url": x.get("url") or shub,
        "submithub_url": shub,
        "description": "",
        "indie_focus": "very_high" if south_asian else "medium",
        "languages": [],
        "genres": g,
        "genre_slugs": g,
        "has_south_asian": south_asian,
        "country": x.get("country") or "",
        "reach": {
            "reach_rank": (x.get("reach") or {}).get("rank"),
            "quality_rank": (x.get("quality") or {}).get("rank"),
            "youtube_avg": yt.get("avg"),
            "spotify_playlists": len(sp.get("common_notes") or []) or None,
        },
        "discovery_impact": None,
        "active": True,
        "last_verified": today,
        "socials": {k: x[k]["url"] for k in ("instagram", "tiktok", "twitter", "facebook")
                    if isinstance(x.get(k), dict) and x[k].get("url")},
        "youtube_url": yt.get("url"),
        "spotify_url": sp.get("url"),
        "pitch_to": [{"label": "SubmitHub", "contact": shub}],
        "content_types": ["feature", "playlist_feature"],
        "price_credits": price if isinstance(price, (int, float)) else 0,
        "notes": f"SubmitHub {x.get('type') or 'curator'}. Genres: {', '.join(g[:5])}. "
                 f"Country: {x.get('country') or 'n/a'}.",
    }


def main(raw_path):
    raw = json.loads(Path(raw_path).expanduser().read_text())
    today = dt.date.today().isoformat()
    out = [convert(x, today) for x in raw if x.get("standing") == "active" and not x.get("disabled")]
    out.sort(key=lambda r: (-(r["reach"]["reach_rank"] or 0), -(r["reach"]["quality_rank"] or 0)))
    for i, r in enumerate(out, 1):
        r["rank"] = i
    ids = [r["id"] for r in out]
    if len(ids) != len(set(ids)):
        sys.exit("duplicate curator ids in dump")
    OUT.write_text(json.dumps({"generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
                               "category": "submithub", "total": len(out), "reviewers": out},
                              indent=1, ensure_ascii=False))
    print(f"rebuild_submithub: {len(out)} active curators of {len(raw)} -> {OUT}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "~/Downloads/submithub_raw.json")
