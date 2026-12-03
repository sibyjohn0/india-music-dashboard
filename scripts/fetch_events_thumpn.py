#!/usr/bin/env python3
"""
fetch_events_thumpn.py — Pull live events from thumpN (thumpn.com).

thumpN is a new (2026, beta) AI-native discovery/ticketing platform. Its
homepage widget API (/api/config/web/home/widgets) looked promising but turns
out to serve fixed demo/sample cards that are never refreshed -- confirmed by
checking the rendered homepage, which never shows any of those titles at all.
The real, live data lives behind the SSR'd tour/event detail pages instead:

  /api/tours            -> list of tours, each with event_ids[]
  /api/events/<id>       -> full event record: venue (name/city/address/
                            lat-lng), l1_category, status ("live" or "fin"),
                            and shows[] (only populated for live/upcoming
                            events) with start_time/end_time in UTC.

Both are robots.txt-allowlisted (meant to be crawled/indexed) and return real,
current Indian indie/mainstream gig listings -- e.g. Easy Wanderlings, Arijit
Singh India Tour -- with genuinely clean structured city/venue/date fields,
no text-parsing needed.

All of /api/* sits behind a Cloudflare JS challenge, so we still drive a real
browser with Playwright to clear it, then fetch the API from inside the page.

Output: data/events-thumpn.json
GitHub Actions note: requires `playwright install chromium` (already in workflow).
"""
import json, sys
from datetime import datetime, timezone, date
from pathlib import Path

REPO = Path(__file__).parent.parent
OUT = REPO / "data" / "events-thumpn.json"
TODAY = date.today()
BASE = "https://thumpn.com/"

# Any real tour/event detail page works as the Cloudflare-clearing entry point;
# the API calls below are then made from inside that page's origin.
ENTRY_PAGE = "https://thumpn.com/events"

FETCH_JS = """
async (path) => {
  try {
    const r = await fetch(path, {headers: {'Accept': 'application/json'}});
    if (!r.ok) return {__status__: r.status};
    return await r.json();
  } catch (e) {
    return {__error__: String(e)};
  }
}
"""

def to_ist(iso_utc):
    """'2027-01-09T12:30:00Z' -> (date_str '2027-01-09', time_str '18:00')."""
    if not iso_utc:
        return None, ""
    try:
        s = iso_utc.replace("Z", "+00:00")
        dt = datetime.fromisoformat(s)
    except ValueError:
        return None, ""
    from datetime import timedelta
    ist = dt.astimezone(timezone(timedelta(hours=5, minutes=30)))
    return ist.date().isoformat(), ist.strftime("%H:%M")


def load_last():
    if OUT.exists():
        try:
            return json.load(open(OUT))
        except Exception:
            pass
    return None


def scrape():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        # Headed (not headless): thumpN's Cloudflare blocks the API XHR in headless
        # mode. In CI this runs under xvfb (see pipeline.yml) so a display exists.
        browser = pw.chromium.launch(headless=False, args=["--disable-blink-features=AutomationControlled"])
        ctx = browser.new_context(
            user_agent=("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"),
            viewport={"width": 1280, "height": 900}, locale="en-US")
        page = ctx.new_page()
        try:
            page.goto(ENTRY_PAGE, wait_until="domcontentloaded", timeout=45_000)
        except Exception as e:
            print(f"  goto failed: {e}", file=sys.stderr)
            browser.close(); return None
        # Wait for the Cloudflare "Just a moment..." challenge to clear.
        for _ in range(20):
            title = (page.title() or "").lower()
            if "just a moment" not in title and "attention required" not in title:
                break
            page.wait_for_timeout(1500)
        else:
            print("  Cloudflare challenge did not clear (headless likely blocked).", file=sys.stderr)
            browser.close(); return None
        page.wait_for_timeout(1500)

        try:
            tours = page.evaluate(FETCH_JS, "/api/tours?limit=100")
        except Exception as e:
            print(f"  /api/tours fetch failed: {e}", file=sys.stderr)
            browser.close(); return None

        event_ids = []
        for t in (tours or {}).get("items", []):
            event_ids.extend(t.get("event_ids", []))
        event_ids = list(dict.fromkeys(event_ids))  # de-dup, keep order

        events = []
        for eid in event_ids:
            try:
                rec = page.evaluate(FETCH_JS, f"/api/events/{eid}")
            except Exception:
                continue
            if not rec or "event" not in rec:
                continue
            ev = rec["event"]
            venue = ev.get("venue") or {}
            for show in rec.get("shows", []):
                d, t_ = to_ist(show.get("start_time"))
                if not d:
                    continue
                events.append({
                    "name": ev.get("name", "").strip(),
                    "venue": venue.get("name", ""),
                    "city": venue.get("city", ""),
                    "date": d,
                    "time": t_,
                    "price_min": None,
                    "price_max": None,
                    "url": f"https://thumpn.com/event/{ev['external_id'].split('-', 1)[-1]}/{ev.get('slug', '')}"
                           if ev.get("external_id") else "",
                    "source": "thumpn",
                    "ticket_partner": "thumpn",
                    "category": ev.get("l1_category", ""),
                })
        browser.close()
        return events


def main():
    try:
        events = scrape()
    except ImportError:
        print("ERROR: playwright not installed. Run: pip install playwright && playwright install chromium",
              file=sys.stderr)
        sys.exit(1)

    fetched_at = datetime.now(timezone.utc).isoformat()
    if not events:
        last = load_last()
        if last and last.get("events"):
            print(f"  thumpN returned nothing — preserving last known ({len(last['events'])} events).")
            sys.exit(0)
        json.dump({"events": [], "fetched_at": fetched_at, "total": 0,
                   "note": "thumpN returned no events (Cloudflare block or empty feed)."},
                  open(OUT, "w"), indent=2, ensure_ascii=False)
        print("  Wrote empty placeholder.")
        return

    # keep only dated future events (drop clearly-past tour legs, dedupe)
    seen = set()
    kept = []
    for e in events:
        key = (e["name"], e["venue"], e["date"])
        if key in seen or e["date"] < TODAY.isoformat():
            continue
        seen.add(key)
        kept.append(e)
    kept.sort(key=lambda e: e["date"])

    out = {"events": kept, "fetched_at": fetched_at, "total": len(kept),
           "source": "thumpN", "note": "Live tour/event API (not the stale homepage widget feed); no ticket price exposed."}
    json.dump(out, open(OUT, "w"), indent=2, ensure_ascii=False)
    print(f"OK: events-thumpn.json — {len(kept)} events ({len(events)} raw) at {fetched_at}")
    for e in kept[:8]:
        print(f"  {e['date'] or 'TBA':10} {e['city'][:12]:12} {e['name'][:40]:40} @ {e['venue'][:24]}")


if __name__ == "__main__":
    main()
