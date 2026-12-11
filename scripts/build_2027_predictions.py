#!/usr/bin/env python3
"""Build /indian-indie-music-2026/: what we learned in 2026, plus 2027 predictions.

Manual build. Every number is computed from data/ at build time, so the page
says only what the tracker saw. Run: python3 scripts/build_2027_predictions.py
"""
import json
import statistics as S
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_playlist_names import REPO, esc, head, FOOT, ld_block, faq_html  # noqa: E402

DATA = REPO / "data"
PATH = "/indian-indie-music-2026/"
METROS = ["Bangalore", "Delhi", "Mumbai", "Goa", "Kolkata", "Pune", "Hyderabad", "Chennai"]
SOUTH = {"Telugu", "Malayalam", "Kannada", "Tamil"}
CITY_ALIAS = {"Bengaluru": "Bangalore", "New Delhi": "Delhi", "Gurugram": "Delhi", "Gurgaon": "Delhi", "Noida": "Delhi"}
MONTHS = {"06": "June", "07": "July", "08": "August", "09": "September", "10": "October", "11": "November", "12": "December"}


def load(name):
    return json.loads((DATA / name).read_text())


def stats():
    dig = load("monthly-digest.json")
    full = [k for k, m in dig.items() if m.get("snapshots", 0) >= 25]  # complete months only
    first, last = full[0], full[-1]
    genre = Counter()
    for k in full:
        g = dict(dig[k]["genre_breakdown"])
        t = sum(g.values())
        for name, v in g.items():
            genre[name] += 100 * v / t / len(full)
    fast = [a for k in dig for a in dig[k]["fastest_growing"]]
    fast_lang = Counter(a["language"] for a in fast)
    # city leader per complete month
    leaders = []
    for k in full:
        cs = Counter()
        for c, v in dig[k]["city_shows"].items():
            key = c.split(",")[-1].strip()
            cs[CITY_ALIAS.get(key, key)] += v
        leaders.append(cs.most_common(1)[0][0])

    vi = load("venue-insights.json")
    cities = vi["cities"]
    total = sum(c["total_shows"] for c in cities.values())
    metro = sum(c["total_shows"] for k, c in cities.items() if k in METROS)
    prices = [v["price_min"] for c in cities.values() for v in c["venues"] if v.get("price_min")]
    city_rows = sorted(((k, c["total_shows"]) for k, c in cities.items() if k != "India"), key=lambda x: -x[1])[:8]

    pl = load("playlist_insights.json")["playlists"]
    big = Counter(l for p in pl if (p.get("followers") or 0) >= 1000 for l in p["languages"])
    allp = Counter(l for p in pl for l in p["languages"])

    art = (REPO / "artists" / "index.html").read_text()
    return {
        "first": MONTHS[first[-2:]], "last": MONTHS[last[-2:]],
        "new_artists": sum(m["new_artists_seen"] for m in dig.values()),
        "artists_first": dig[first]["total_artists"], "artists_peak": max(dig[k]["total_artists"] for k in full),
        "views_first": dig[first]["median_views"], "views_last": dig[last]["median_views"],
        "genre": sorted(genre.items(), key=lambda x: -x[1])[:7],
        "fast_n": len(fast), "fast_south": sum(v for l, v in fast_lang.items() if l in SOUTH),
        "fast_lang": fast_lang,
        "leaders": leaders, "blr_months": leaders.count("Bangalore"), "n_months": len(full),
        "shows": total, "n_cities": len([k for k in cities if k != "India"]),
        "outside_pct": round(100 * (total - metro) / total), "outside_cities": len([k for k in cities if k not in METROS and k != "India"]),
        "price_median": int(S.median(prices)), "cheap_pct": round(100 * sum(p <= 499 for p in prices) / len(prices)),
        "city_rows": city_rows, "snapshot": vi["snapshot_date"],
        "playlists": len(pl), "playlists_big": sum(1 for p in pl if (p.get("followers") or 0) >= 1000),
        "big": big, "allp": allp,
        "featured": art.count('class="city-card'),
        "festivals": len(load("festivals.json") if isinstance(load("festivals.json"), list) else load("festivals.json").get("festivals", [])),
    }


# Semrush, India database, checked 11 Dec 2026: monthly searches, and the
# latest month as a share of the 12-month peak (1.00 = at the peak).
SEARCH = {
    "telugu folk songs": (18100, 1.00), "kannada folk songs": (3600, 0.54), "tamil folk songs": (1900, 0.66),
    "malayalam folk songs": (480, 0.82), "kannada rap songs": (1000, 1.00), "telugu rap songs": (480, 0.82),
    "tamil rap songs": (1000, 0.77), "malayalam rap songs": (720, 0.67), "hindi rap songs": (1300, 0.62),
    "concerts in delhi": (8100, 0.30), "concerts in bangalore": (5400, 0.29), "ppl license": (3600, 1.00),
    "iprs license": (2400, 1.00), "free music distribution": (3600, 0.30), "tunecore india": (1300, 0.68),
    "distrokid india": (260, 0.53),
}
SEARCH_DATE = "11 December 2026"

# Shares (percent) from the two private Google Forms, as of 11 Dec 2026.
# Only percentages are kept and published, never counts.
# Submit-your-music form: share of submissions, rounded to the nearest 5% ("south" and "other"
# are only shown as "under 5%" and "under 10%").
SUB = {"first": "August", "hindi": 60, "english": 15, "punjabi": 15, "south": 3, "other": 7,
       "indiepop": 45, "blend": 25}
# Programme intake form: share of artists who completed the full form, rounded to the nearest 5%
# ("google" is of all entries).
INTAKE = {"heard": 90, "live": 55, "brand": 55, "money": 55, "consistent": 50, "next": 35,
          "earn_zero": 55, "earn_u10k": 30, "earn_other": 15, "small_audience": 85,
          "paid_dist": 70, "paid_art": 50, "paid_pr": 45, "paid_ads": 45, "paid_video": 35, "paid_manager": 15,
          "budget_u15k": 55, "google": 60}


def radar():
    """Every music upload the daily radar saw, deduped, at its highest view count."""
    best = {}
    for f in sorted((DATA / "history").glob("*.json")):
        for v in json.loads(f.read_text()).get("videos", []):
            if v.get("category_id") != "10":
                continue
            o = best.get(v["id"])
            if not o or v["views"] > o["views"]:
                best[v["id"]] = v
    vids = list(best.values())
    lang = {}
    for l in {v["language"] for v in vids}:
        vs = [v for v in vids if v["language"] == l]
        lang[l] = {"n": len(vs), "median": int(S.median(v["views"] for v in vs)),
                   "channels": len({v["channel_id"] for v in vs}),
                   "folk": round(100 * sum(v["genre"] == "Folk / Acoustic" for v in vs) / len(vs)),
                   "rap": round(100 * sum(v["genre"] == "Hip Hop / Rap" for v in vs) / len(vs))}
    grp = lambda ls: int(S.median(v["views"] for v in vids if v["language"] in ls))
    month = {}
    for m in sorted({v["published_at"][:7] for v in vids}):
        vs = [v for v in vids if v["published_at"][:7] == m]
        if m >= "2026-09" and len(vs) >= 1000:  # music-only filter began 11 Aug; first full month is September
            month[m] = {"velocity": round(S.median(v.get("velocity") or 0 for v in vs)),
                        "under1k": round(100 * sum(v["views"] < 1000 for v in vs) / len(vs)),
                        "channels": len({v["channel_id"] for v in vs})}
    return {"n_uploads": len(vids), "lang": lang, "south_median": grp(SOUTH),
            "hp_median": grp({"Hindi", "Punjabi"}), "month": month}


def events():
    """Event-level listings per ticketing site, for prices and the per-site city mix."""
    import re
    out, prices = {}, []
    for src, label in (("skillboxes", "Skillbox"), ("district", "District"), ("bookmyshow", "BookMyShow"), ("thumpn", "thumpN")):
        ev = load(f"events-{src}.json").get("events", [])
        clean = lambda c: {**PLACE, "Delhi NCR": "Delhi", "Thane": "Mumbai"}.get(c, c)
        cs = Counter(clean((e.get("city") or "").split(",")[-1].strip()) for e in ev)
        cs.pop("", None)
        out[label] = {"n": len(ev), "top": cs.most_common(3),
                      "outside": round(100 * sum(v for c, v in cs.items() if c not in METROS) / max(sum(cs.values()), 1))}
        for e in ev:
            p = e.get("price_min")
            if isinstance(p, str):
                m = re.search(r"\d[\d,]*", p)
                p = int(m.group(0).replace(",", "")) if m else None
            if isinstance(p, (int, float)) and p > 0:
                prices.append(p)
    bands = [sum(p <= 499 for p in prices), sum(499 < p <= 999 for p in prices),
             sum(999 < p <= 1999 for p in prices), sum(p > 1999 for p in prices)]
    return {"sites": out, "priced": len(prices), "median": int(S.median(prices)), "bands": bands,
            "u499": round(100 * sum(p <= 499 for p in prices) / len(prices)),
            "u999": round(100 * sum(p <= 999 for p in prices) / len(prices))}


def pl_growth():
    log = load("playlist_insights_log.json")
    a, b = log[0], log[-1]
    return {"days": len(log), "from": a["date"],
            "start": dict(a["language_counts"]),
            "delta": {l: b["language_counts"].get(l, 0) - a["language_counts"].get(l, 0) for l in b["language_counts"]}}


def bars(rows, fmt, unit_label):
    top = max(v for _, v in rows)
    out = []
    for name, v in rows:
        w = max(2, round(100 * v / top))
        out.append(f'<div class="bx-row" title="{esc(name)}: {fmt(v)} {unit_label}"><span class="bx-name">{esc(name)}</span>'
                   f'<span class="bx-track"><span class="bx-bar" style="width:{w}%"></span></span><span class="bx-val">{fmt(v)}</span></div>')
    return '<div class="bx">' + "".join(out) + "</div>"


PINK, INK, VIOLET, SOFT = "var(--pink,#FF4D8D)", "var(--ink,#241B2E)", "var(--violet,#8B5CF6)", "#D9D2E0"


def hbars(rows, fmt=lambda v: f"{v:,}", hi=(), hi_color=PINK, base_color=SOFT, top=None, title=""):
    """Horizontal bars; rows in `hi` get the highlight colour (legend shown by the caller)."""
    top = top or max(v for _, v in rows)
    out = []
    for name, v in rows:
        c = hi_color if name in hi else base_color
        out.append(f'<div class="bx-row" title="{esc(name)}: {fmt(v)}"><span class="bx-name">{esc(name)}</span>'
                   f'<span class="bx-track"><span class="bx-bar" style="width:{(max(2, round(100 * v / top)) if v else 0)}%;background:{c}"></span></span>'
                   f'<span class="bx-val">{fmt(v)}</span></div>')
    return '<div class="bx">' + "".join(out) + "</div>"


def stack(segs, unit=""):
    """100% bar with a legend; segs = [(label, value, colour[, shown])]."""
    segs = [(x[0], x[1], x[2], x[3] if len(x) > 3 else None) for x in segs]
    tot = sum(x[1] for x in segs) or 1
    light = {"#FFB3CF", "#C9C1D2", "#FF9130", "#1FCF9E", "#FF4D8D"}
    bar = "".join(f'<span title="{esc(l)}: {shown or str(round(100 * v / tot)) + "%"}" style="width:{100 * v / tot:.0f}%;background:{c};color:{"#241B2E" if c in light else "#fff"}">'
                  f'{round(100 * v / tot) if 100 * v / tot >= 6 and not shown else ""}{"%" if 100 * v / tot >= 6 and not shown else ""}</span>' if v else "" for l, v, c, shown in segs)
    leg = "".join(f'<span><i style="background:{c}"></i>{esc(l)} <b>{shown or str(round(100 * v / tot)) + "%"}</b></span>' for l, v, c, shown in segs if v)
    return f'<div class="stk">{bar}</div><div class="leg">{leg}</div>'


def dots(n, of, label):
    d = "".join(f'<i class="{"on" if i < n else ""}"></i>' for i in range(of))
    return f'<div class="dots" role="img" aria-label="{n}% of {esc(label)}">{d}</div><p class="dots-cap"><b>{n}%</b> of {esc(label)}, each dot is 1%</p>'


def viz(title, inner, note=""):
    n = f'<p class="viz-note">{note}</p>' if note else ""
    return f'<figure class="viz"><figcaption>{title}</figcaption>{inner}{n}</figure>'


def gauge(today, target, lo, hi, fmt, label_today="Today", label_target="2027 target"):
    pos = lambda v: max(0, min(100, 100 * (v - lo) / (hi - lo)))
    return (f'<div class="gauge"><div class="g-track"><span class="g-fill" style="width:{pos(today):.0f}%"></span>'
            f'<span class="g-target" style="left:{pos(target):.0f}%"></span></div>'
            f'<div class="g-labels"><span><i class="g-dot"></i>{label_today}: <b>{fmt(today)}</b></span>'
            f'<span><i class="g-line"></i>{label_target}: <b>{fmt(target)}</b></span></div></div>')


CSS = """<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@800&display=swap" rel="stylesheet" />
<style>
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,128px),1fr));gap:10px;margin:22px 0}
.tile{border:1px solid var(--border);border-radius:14px;padding:14px 16px;background:var(--surface)}
.tile b{display:block;font-size:26px;font-weight:800;letter-spacing:-.5px;line-height:1.1;color:var(--text)}
.tile span{font-size:13px;color:var(--muted);line-height:1.4;display:block;margin-top:4px}
.bx{margin:10px 0 6px;display:grid;gap:6px}
.bx-row{display:grid;grid-template-columns:minmax(120px,180px) 1fr 64px;align-items:center;gap:10px;font-size:14px;min-height:28px}
.bx-name{color:var(--text);font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.bx-track{display:block;height:14px}
.bx-bar{display:block;height:14px;background:var(--accent);border-radius:0 4px 4px 0}
.bx-val{text-align:right;font-weight:700;color:var(--text);font-variant-numeric:tabular-nums}
.bx-note{font-size:13px!important;color:var(--muted)!important}
.pred{border:1px solid var(--border);border-radius:16px;padding:18px 20px;margin:14px 0;background:var(--surface)}
.pred .num{font-size:12px;font-weight:800;letter-spacing:.8px;text-transform:uppercase;color:var(--pink-text)}
.pred h3{font-size:19px!important;margin:4px 0 8px!important;line-height:1.3}
.pred p{font-size:15.5px!important;margin-bottom:10px!important}
.pred .check{font-size:14px!important;margin:0!important;padding-top:10px;border-top:1px dashed var(--border);color:var(--text)!important}
.pred .check b{color:var(--pink-text)}
.viz{margin:16px 0 22px;border:2px solid var(--ink,#241B2E);border-radius:16px;padding:16px 18px;background:#fff;box-shadow:4px 4px 0 var(--ink,#241B2E)}
.viz figcaption{font-weight:800;font-size:15px;margin-bottom:10px;color:var(--text)}
.viz-note{font-size:12.5px!important;color:var(--muted)!important;margin:10px 0 0!important}
.viz .leg-hi{display:flex;flex-wrap:wrap;gap:14px;font-size:12.5px;color:var(--muted);margin:-2px 0 10px}
.viz .leg-hi i,.leg i{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:6px;vertical-align:-1px}
.stk{display:flex;height:34px;border-radius:8px;overflow:hidden;gap:2px;background:#fff}
.stk span{display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:800;color:#fff;min-width:0;overflow:hidden;white-space:nowrap}
.leg{display:flex;flex-wrap:wrap;gap:8px 16px;margin-top:10px;font-size:13px;color:var(--text)}
.leg b{font-weight:800}
.vs{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.vs div{border-radius:12px;padding:14px;text-align:center}
.vs b{display:block;font-size:34px;font-weight:800;line-height:1;letter-spacing:-1px}
.vs span{font-size:13px;display:block;margin-top:6px}
.months{display:grid;grid-template-columns:repeat(6,1fr);gap:6px}
.months div{border:2px solid var(--ink,#241B2E);border-radius:10px;padding:8px 4px;text-align:center;font-size:12px;line-height:1.3}
.months b{display:block;font-size:13px}
.dots{display:grid;grid-template-columns:repeat(20,1fr);gap:4px;max-width:420px}
.dots i{display:block;aspect-ratio:1;border-radius:50%;background:#E6E0EC}
.dots i.on{background:var(--pink,#FF4D8D)}
.dots-cap{font-size:14px!important;margin:8px 0 0!important}
.gauge{margin:8px 0 12px}
.g-track{position:relative;height:12px;border-radius:6px;background:#EEE8F2;border:1.5px solid var(--ink,#241B2E)}
.g-fill{position:absolute;left:0;top:0;bottom:0;border-radius:5px;background:var(--violet,#8B5CF6)}
.g-target{position:absolute;top:-6px;bottom:-6px;width:3px;margin-left:-1.5px;background:var(--pink,#FF4D8D);border-radius:2px}
.g-labels{display:flex;justify-content:space-between;flex-wrap:wrap;gap:6px;font-size:13px;margin-top:8px;color:var(--text)}
.g-dot{display:inline-block;width:10px;height:10px;border-radius:3px;background:var(--violet,#8B5CF6);margin-right:6px}
.g-line{display:inline-block;width:3px;height:12px;background:var(--pink,#FF4D8D);margin-right:6px;vertical-align:-2px}
details.more{margin:6px 0 14px;font-size:14px}
details.more summary{cursor:pointer;font-weight:700;color:var(--pink-text);min-height:40px;display:flex;align-items:center}
.tile{border:2px solid var(--ink,#241B2E)!important;box-shadow:3px 3px 0 var(--ink,#241B2E)}
.tile:nth-child(5n+1){background:var(--pink-s,#FFE1EC)!important}.tile:nth-child(5n+2){background:var(--violet-s,#EDE4FF)!important}
.tile:nth-child(5n+3){background:var(--mint-s,#D2F6EC)!important}.tile:nth-child(5n+4){background:var(--yellow-s,#FFF3CE)!important}.tile:nth-child(5n+5){background:var(--orange-s,#FFE7D0)!important}
@media(max-width:640px){.months{grid-template-columns:repeat(3,1fr)}.dots{grid-template-columns:repeat(10,1fr);max-width:240px}.vs b{font-size:28px}}
.pred .ev-h{font-size:12px!important;font-weight:800;letter-spacing:.6px;text-transform:uppercase;color:var(--muted)!important;margin:4px 0 6px!important}
.pred ul.ev{margin:0 0 12px 18px!important;font-size:15px!important}
.pred ul.ev li{margin-bottom:6px}
/* ---- year-in-review editorial layout ---- */
.page{max-width:none!important;padding:0!important}
.yr-hero{background:var(--pink,#FF4D8D);border-bottom:3px solid var(--ink,#241B2E);display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:48px;padding:40px max(24px,calc((100vw - 1120px)/2)) 48px;align-items:center}
.yr-hero .crumb,.yr-hero .crumb a{color:var(--ink,#241B2E)!important;opacity:.85}
.yr-year{font-family:'Bricolage Grotesque',var(--font-d),sans-serif;font-weight:800;font-size:clamp(96px,22vw,260px);line-height:.8;letter-spacing:-.06em;margin:18px 0 8px!important;color:var(--ink,#241B2E)!important;-webkit-text-stroke:0}
.yr-hero h1{font-family:'Bricolage Grotesque',var(--font-d),sans-serif;font-weight:800;font-size:clamp(30px,4.6vw,54px)!important;line-height:1.02!important;letter-spacing:-.03em!important;max-width:16ch;margin:0!important}
.yr-dek{font-size:clamp(17px,1.6vw,20px);line-height:1.5;max-width:46ch;margin:18px 0 0!important;color:var(--ink,#241B2E)!important}
.yr-by{font-size:13px;margin-top:16px!important;color:var(--ink,#241B2E)!important}
.yr-by a{color:var(--ink,#241B2E);font-weight:700;text-decoration:underline;text-underline-offset:3px}
.yr-tracks{background:var(--cream,#FFF7EE);border:3px solid var(--ink,#241B2E);border-radius:6px;box-shadow:8px 8px 0 var(--ink,#241B2E);padding:18px 20px;align-self:center}
.yr-side{font-family:'Bricolage Grotesque',var(--font-d),sans-serif;font-weight:800;font-size:15px;margin:12px 0 6px!important;padding-top:10px;border-top:2px solid var(--ink,#241B2E)}
.yr-side:first-child{margin-top:0!important;padding-top:0;border-top:0}
.yr-tracks ol{list-style:none;margin:0;padding:0}
.yr-tracks li a{display:grid;grid-template-columns:34px 1fr;gap:8px;padding:5px 0;font-size:13.5px;line-height:1.35;color:var(--ink,#241B2E);text-decoration:none;min-height:32px;align-items:center}
.yr-tracks li a span{font-family:var(--font-m),monospace;font-weight:700;font-size:12px;color:var(--pink-text,#C2185B)}
.yr-tracks li a:hover{text-decoration:underline}
.yr{display:block}
.band{border-bottom:3px solid var(--ink,#241B2E)}
.band-in{max-width:1120px;margin:0 auto;padding:56px 24px}
.band-in.narrow{max-width:1120px}
.band-in.narrow > *{max-width:760px}
.band-a{background:var(--cream,#FFF7EE)}
.band-b{background:var(--violet-s,#EDE4FF)}
.band-c{background:var(--ink,#241B2E)}
.band-d{background:var(--yellow,#FFD23F)}
.side-h{font-family:'Bricolage Grotesque',var(--font-d),sans-serif!important;font-weight:800;font-size:clamp(38px,6.4vw,78px)!important;line-height:.95!important;letter-spacing:-.04em!important;margin:0 0 10px!important}
.side-h span{display:block;font-size:.3em;letter-spacing:0;margin-bottom:10px;color:var(--pink-text,#C2185B)}
.side-dek{font-size:17px;max-width:60ch;margin:0 0 8px!important}
.fd{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:40px;padding:44px 0;border-top:2px solid var(--ink,#241B2E)}
.side-h + .fd,.side-dek + .fd{margin-top:26px}
.fd-head{position:sticky;top:76px;align-self:start}
.fd-code{font-family:var(--font-m),monospace;font-weight:700;font-size:13px;display:inline-block;border:2px solid var(--ink,#241B2E);border-radius:4px;padding:2px 8px;background:#fff}
.fd-stat{font-family:'Bricolage Grotesque',var(--font-d),sans-serif;font-weight:800;font-size:clamp(64px,10vw,128px);line-height:.88;letter-spacing:-.05em;margin:16px 0 10px!important;color:var(--ink,#241B2E)!important}
.band-a .fd:nth-of-type(odd) .fd-stat{color:var(--pink-text,#C2185B)!important}
.band-b .fd:nth-of-type(even) .fd-stat{color:var(--violet,#8B5CF6)!important}
.fd-statnote{font-size:16px;line-height:1.4;max-width:30ch;margin:0!important;font-weight:600}
.fd-body h3{font-family:'Bricolage Grotesque',var(--font-d),sans-serif!important;font-weight:800;font-size:clamp(22px,2.4vw,28px)!important;line-height:1.15!important;letter-spacing:-.02em!important;margin:0 0 12px!important}
.fd-body p{font-size:16.5px;line-height:1.65;max-width:62ch}
.fd-body a,.dos a,.tail a{color:var(--pink-text,#C2185B);font-weight:700}
.fd-body .viz{margin:20px 0 0}
.band-c .side-h{color:var(--cream,#FFF7EE)!important}
.band-c .side-h span{color:var(--yellow,#FFD23F)}
.band-c .side-dek{color:#E9E2F2!important}
.preds{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;margin-top:28px;align-items:start}
.band-c .pred{background:var(--cream,#FFF7EE);border:3px solid var(--cream,#FFF7EE);border-radius:6px;padding:20px 22px;margin:0;box-shadow:6px 6px 0 var(--pink,#FF4D8D)}
.band-c .pred:nth-child(4n+2){box-shadow:6px 6px 0 var(--yellow,#FFD23F)}
.band-c .pred:nth-child(4n+3){box-shadow:6px 6px 0 var(--mint,#1FCF9E)}
.band-c .pred:nth-child(4n+4){box-shadow:6px 6px 0 var(--violet,#8B5CF6)}
.pred .num{font-family:var(--font-m),monospace;font-size:13px!important;letter-spacing:0!important;text-transform:none!important}
.pred h3{font-family:'Bricolage Grotesque',var(--font-d),sans-serif!important;font-weight:800;font-size:22px!important;letter-spacing:-.02em!important}
.band-d h2{font-family:'Bricolage Grotesque',var(--font-d),sans-serif!important;font-weight:800;font-size:clamp(30px,4.4vw,48px)!important;letter-spacing:-.03em!important;line-height:1!important;margin:0 0 20px!important}
.dos{list-style:none;margin:0!important;padding:0!important}
.dos li{font-size:17px;line-height:1.55;padding:14px 0;border-top:2px solid var(--ink,#241B2E);margin:0!important}
.dos a{color:var(--ink,#241B2E)!important;text-decoration:underline}
.tail{padding-top:48px!important}
.tail h2{font-family:'Bricolage Grotesque',var(--font-d),sans-serif!important;font-weight:800;font-size:28px!important;margin:30px 0 10px!important}
.tail ul{margin:0 0 14px 20px;font-size:15px;line-height:1.6}
.tail h3{font-size:17px;margin:18px 0 6px}
.tail p{font-size:15.5px;line-height:1.6}
a:focus-visible,summary:focus-visible{outline:3px solid var(--violet,#8B5CF6);outline-offset:2px}
html{scroll-padding-top:80px}
@media(max-width:900px){
  .yr-hero{grid-template-columns:1fr;gap:28px;padding:28px 18px 36px}
  .yr-tracks{box-shadow:5px 5px 0 var(--ink,#241B2E)}
  .fd{grid-template-columns:1fr;gap:14px;padding:34px 0}
  .fd-head{position:static}
  .fd-body{margin-top:12px}
  .bx-row{grid-template-columns:minmax(78px,96px) 1fr 58px;gap:8px;font-size:13px}
  .preds{grid-template-columns:1fr}
  .band-in{padding:40px 18px}
}
@media(max-width:640px){.yr-year{font-size:clamp(96px,34vw,150px)}}
</style>"""


PLACE = {"Bengaluru": "Bangalore", "Tharahunise": "Bangalore", "Madanayakanahalli": "Bangalore",
         "Bardez": "Goa", "Bir Khas": "Bir", "Meghalaya": "Shillong", "Sahibzada Ajit Singh Nagar": "Mohali",
         "New Delhi": "Delhi", "Gurugram": "Delhi", "Noida": "Delhi"}


def gigs():
    """Latest snapshot with place names cleaned (suburbs folded in, 'India' dropped)."""
    vi = load("venue-insights.json")
    cs = Counter()
    for k, c in vi["cities"].items():
        if k == "India":
            continue
        cs[PLACE.get(k, k)] += c["total_shows"]
    total = sum(cs.values())
    outside = {k: v for k, v in cs.items() if k not in METROS}
    return {"total": total, "places": len(cs), "rows": cs.most_common(8),
            "outside_pct": round(100 * sum(outside.values()) / total), "outside_places": len(outside),
            "snapshot": vi["snapshot_date"]}


def fastest():
    """Distinct acts that made a monthly fastest-growing list, complete months only."""
    dig = load("monthly-digest.json")
    acts = {}
    for k, m in dig.items():
        if m.get("snapshots", 0) < 25:
            continue
        for a in m["fastest_growing"]:
            acts.setdefault(a["name"].strip(), a["language"])
    south = sum(1 for l in acts.values() if l in SOUTH)
    return {"n": len(acts), "south": south, "pct": round(100 * south / len(acts))}


def channels_since(month="2026-08-11"):
    ids = set()
    for f in sorted((DATA / "history").glob("*.json")):
        if f.stem < month:
            continue
        for v in json.loads(f.read_text()).get("videos", []):
            if v.get("category_id") == "10":
                ids.add(v["channel_id"])
    return len(ids)


def build():
    s, r, ev, g, gg, fa = stats(), radar(), events(), pl_growth(), gigs(), fastest()
    pc = lambda v: f"{v}%"
    share = lambda a, b: round(100 * a / b) if b else 0
    L = r["lang"]
    q = lambda k: f"{SEARCH[k][0]:,}"
    pl = load("playlist_insights.json")["playlists"]
    big = [p for p in pl if (p.get("followers") or 0) >= 1000]
    sw = Counter(l for p in big for l in p["languages"])
    tkm = {"Telugu", "Kannada", "Malayalam"}
    tkm_all = sum(1 for p in pl if tkm & set(p["languages"]))
    tkm_big = sum(1 for p in big if tkm & set(p["languages"]))
    tkm_share = round(100 * tkm_big / len(big), 1)
    mk = list(r["month"]); mf, ml = r["month"][mk[0]], r["month"][mk[-1]]
    aug_med = load("monthly-digest.json")["2026-08"]["median_views"]
    pretty = lambda d: f"{int(d[8:])} {MONTHS[d[5:7]]} {d[:4]}"
    mname = lambda k: MONTHS[k[-2:]]
    regional = ("Bengali", "Tamil", "Punjabi", "Telugu", "Kannada", "Malayalam", "Marathi")
    folk_lo, folk_hi = min(L[l]["folk"] for l in regional), max(L[l]["folk"] for l in regional)
    south_folk = sum(SEARCH[k][0] for k in SEARCH if k.endswith("folk songs"))
    south_rap = sum(SEARCH[k][0] for k in ("kannada rap songs", "telugu rap songs", "tamil rap songs", "malayalam rap songs"))
    sk, di, bms, th = (ev["sites"][x] for x in ("Skillbox", "District", "BookMyShow", "thumpN"))
    sk_blr = share(sk["top"][0][1], sk["n"])
    ch_more = round(100 * (L["Telugu"]["channels"] / L["Hindi"]["channels"] - 1))
    grow = lambda l: round(100 * g["delta"].get(l, 0) / max(g["start"].get(l, 1), 1))
    blr_share = share(gg["rows"][0][1], gg["total"])
    period = f"{s['first']} to December 2026"

    title = "Indian Indie Music 2026: What We Learned, and What Is Next"
    desc = ("What we learned in 2026 from tracking Indian indie music and hearing from artists, "
            "and 8 predictions for 2027 we will grade next December.")
    faqs = [
        ("What do independent artists in India struggle with most?",
         f"In our intake form, {INTAKE['heard']}% of artists named getting heard, followed by live shows, branding and identity, and money and royalties. "
         f"All of them want a full-time career, but {INTAKE['earn_zero']}% earn nothing from music yet."),
        ("What were the biggest trends in Indian indie music in 2026?",
         f"In our tracking: channels from our South Indian language searches took {fa['pct']}% of the top spots for big new uploads, against a 44% baseline; "
         f"regional folk was a bigger share of the radar's picks than in Hindi; Bangalore listed the most gigs in {s['blr_months']} of {s['n_months']} full months; "
         f"and the median gig ticket was ₹{ev['median']:,}."),
        ("What will happen in Indian indie music in 2027?",
         "Our eight predictions: South Indian indie gains Spotify curators, Kannada rap keeps rising, attention per release keeps thinning, "
         "Bangalore keeps listing the most gigs, more gigs happen outside the big eight cities, the sub-₹1,000 ticket stays the norm, "
         "licensing keeps shaping where festivals happen, and distribution gets less free and more rupee-priced."),
        ("Where does this data come from?",
         "From Indie Music India's own trackers (a daily YouTube radar in nine languages, a Spotify playlist tracker, gig listings from four Indian ticketing sites), "
         "Semrush search data, and our artist submission and programme intake forms. The method notes above the questions explain each one."),
    ]
    ld = ld_block(title, desc, PATH, [("Home", "/"), ("Answers", "/answers/"), ("What we learned in 2026", PATH)], faqs)
    genre_rows = [("Untagged indie" if n == "Indie" else n, v) for n, v in s["genre"]]

    preds = [
        ("South Indian indie gets the Spotify curators it is missing",
         "On YouTube, our South Indian language searches surface a lot of what does well. On Spotify, there are almost no big curators for them.",
         [f"Channels from our Telugu, Malayalam, Kannada and Tamil searches took {fa['pct']}% of the top spots on our monthly biggest-new-uploads lists. "
          "Those are 4 of the 9 languages we search, so you would expect about 44%. Some are labels or networks rather than single artists, so treat this as a lean, not proof.",
          f"A typical South Indian upload on our radar got {r['south_median']:,} views, against {r['hp_median']:,} for Hindi and Punjabi.",
          f"Telugu had {ch_more}% more different channels on our radar than Hindi.",
          f"“Telugu folk songs” alone is searched {q('telugu folk songs')} times a month in India.",
          "Yet Kannada has no indie playlist with 1,000+ followers in our tracker, and Telugu and Malayalam have only a handful."],
         f"Running the same Spotify searches as today, Telugu, Kannada and Malayalam playlists make up at least 8% of the indie playlists with 1,000+ followers we find (today: under 5%), and Kannada has at least one.",
         (5 if tkm_share < 5 else tkm_share, 8, 0, 12, lambda v: "under 5%" if v <= 5 else f"{v:g}%")),
        ("Kannada rap keeps rising while Hindi rap cools",
         "Folk is the bigger regional audience. Kannada rap is the one search we track still climbing to new highs.",
         [f"Of the uploads our radar picks, folk and acoustic is {folk_lo} to {folk_hi}% in every regional language, against {L['Hindi']['folk']}% in Hindi. The radar caps each genre's share of picks, so read that as a relative signal.",
          f"South Indian folk songs are searched about {south_folk:,} times a month in India; South Indian rap about {south_rap:,}.",
          f"Searches for Kannada rap songs ({q('kannada rap songs')} a month on average) are at a 12-month high. Hindi rap ({q('hindi rap songs')} a month) has slipped to about 60% of its peak; Tamil and Malayalam rap sit in between.",
          "Telugu folk channels like Radha Folks and Jaanu Folks made our lists while our genre tagger filed most of their uploads under hip hop. The line between the two is already thin."],
         "On Semrush, average monthly searches for “kannada rap songs” are above 1,000 in December 2027, and “hindi rap songs” are at or below 1,300.",
         None),
        ("Each release gets a smaller slice of attention",
         "In our sample, the typical new upload is getting fewer views.",
         [f"The typical new music upload on our radar earned {mf['velocity']:,} views a day in {mname(mk[0])} and {ml['velocity']:,} in {mname(mk[-1])}, a {round(100 * (1 - ml['velocity'] / mf['velocity']))}% drop.",
          f"The monthly median for uploads on the radar fell {round(100 * (1 - s['views_last'] / aug_med))}% between August and {s['last']}, from {aug_med:,} to {s['views_last']:,} views.",
          "We read that as more music competing for the same listening time. It is why we tell artists to plan each release rather than drop more of them."],
         "The radar's monthly median for November 2027 is under 3,000 views.",
         (s["views_last"], 3000, 0, 6000, lambda v: f"{v:,} views", "Today", "2027 target, lower is the goal")),
        ("Bangalore keeps listing the most gigs, Delhi keeps searching for them",
         "Bangalore leads on listings. Delhi leads on searches.",
         [f"Bangalore listed the most gigs in {s['blr_months']} of the {s['n_months']} full months we tracked, and has {blr_share}% of the shows in our latest snapshot.",
          f"The lead depends on the ticketing site: {sk_blr}% of Skillbox's listings are in Bangalore, District has Mumbai and Bangalore level, and BookMyShow's listings lean to {bms['top'][0][0]} and {bms['top'][1][0]}.",
          f"“Concerts in Delhi” is searched {q('concerts in delhi')} times a month, against {q('concerts in bangalore')} for Bangalore. Delhi NCR is a far bigger market, so the gap is no surprise, but it means more people are looking than Delhi's listings serve."],
         "Bangalore has the most gigs in our combined listings in at least 10 of 12 months of 2027.",
         None),
        ("More gigs happen outside the big eight cities",
         "Today it is a small share. We expect it to grow.",
         [f"{gg['outside_pct']}% of shows in our latest snapshot were outside Bangalore, Delhi, Mumbai, Goa, Kolkata, Pune, Hyderabad and Chennai, spread across smaller cities and towns from Jaipur and Kochi to Kasol, Bir and Mandawa.",
          f"On thumpN, which lists smaller independent nights, {th['outside']}% of shows are outside the big eight.",
          "This is one snapshot, and our listings got better at small towns during the year, so treat it as a baseline, not a trend."],
         f"Shows outside the big eight reach at least 30% of our listings (today: {gg['outside_pct']}%), on the same ticketing sites.",
         (gg["outside_pct"], 30, 0, 50, pc)),
        ("The sub-₹1,000 ticket stays the norm",
         "Festivals are the premium layer. Most shows are small rooms at small prices.",
         [f"The median entry ticket in our listings is ₹{ev['median']:,}.",
          f"{ev['u999']}% of priced listings cost ₹999 or less, and {ev['u499']}% cost ₹499 or less. Prices come from Skillbox, District and BookMyShow; thumpN does not list prices."],
         "The median entry price across our listings stays at ₹999 or below.",
         None),
        ("Licensing shapes where festivals happen",
         "One big move in 2026, and licensing questions at a yearly high. Expect more promoters to plan around permissions.",
         ["DGTL India moved its planned Mumbai date to Goa amid licensing uncertainty in Maharashtra.",
          "The rules are in flux: PPL re-registered as a copyright society in June 2026.",
          f"Searches for “PPL license” ({q('ppl license')} a month) and “IPRS license” ({q('iprs license')}) both hit their 12-month high in the latest month."],
         "At least one more festival on our /live/ tracker publicly changes city, venue or dates in 2027 and cites licensing or permissions.",
         None),
        ("Distribution gets less free and more rupee",
         "Two of the big distributors already point this way.",
         ["Amuse no longer has a free plan. TuneCore bills Indian artists in rupees, from ₹1,599 a year plus GST.",
          f"Indian searchers look for “TuneCore India” five times as often as “DistroKid India” ({q('tunecore india')} against {q('distrokid india')} a month).",
          'Compare the options in our <a href="/guides/best-music-distributor-india/">distributor guide</a>.'],
         "At least one more distributor we review launches rupee pricing for India or removes a free tier in 2027.",
         None),
    ]

    def pred_card(i, h, lead, evid, chk, gz):
        gz_html = gauge(*gz) if gz else ""
        return (f'<div class="pred" id="c{i}"><div class="num">C{i}</div><h3>{esc(h)}</h3><p>{esc(lead)}</p>{gz_html}'
                f'<details class="more"><summary>The evidence</summary><ul class="ev">{"".join(f"<li>{x}</li>" for x in evid)}</ul></details>'
                f'<p class="check"><b>How we will check in December 2027:</b> {esc(chk)}</p></div>')
    pred_html = "".join(pred_card(i, *p) for i, p in enumerate(preds, 1))

    legend_south = ('<div class="leg-hi"><span><i style="background:var(--pink,#FF4D8D)"></i>South Indian languages</span>'
                    '<span><i style="background:#D9D2E0"></i>Other languages</span></div>')
    views_rows = sorted(((l, L[l]["median"]) for l in L), key=lambda x: -x[1])
    folk_rows = sorted(((l, L[l]["folk"]) for l in L if l != "English"), key=lambda x: -x[1])
    pl_rows = [(l, share(sw.get(l, 0), len(big))) for l in ("Hindi", "Punjabi", "Tamil")] + [("Telugu, Kannada, Malayalam", tkm_share)]
    city_rows = [(c, share(v, gg["total"])) for c, v in gg["rows"]]
    leader_months = list(zip([MONTHS[k][:3] for k in ("06", "07", "08", "09", "10", "11")], s["leaders"]))
    challenge_rows = [("Getting heard", INTAKE["heard"]), ("Live shows", INTAKE["live"]), ("Branding and identity", INTAKE["brand"]),
                      ("Money and royalties", INTAKE["money"]), ("Releasing consistently", INTAKE["consistent"]), ("Knowing what next", INTAKE["next"])]
    paid_rows = [("Distribution", INTAKE["paid_dist"]), ("Artwork or branding", INTAKE["paid_art"]), ("PR or playlist pitching", INTAKE["paid_pr"]),
                 ("Paid ads", INTAKE["paid_ads"]), ("A music video", INTAKE["paid_video"]), ("Manager or consultant", INTAKE["paid_manager"])]
    b = ev["bands"]; bt = sum(b)

    def finding(code, stat, stat_note, title, text, chart):
        return (f'<section class="fd" id="{code.lower()}"><div class="fd-head"><span class="fd-code">{code}</span>'
                f'<p class="fd-stat">{stat}</p><p class="fd-statnote">{stat_note}</p></div>'
                f'<div class="fd-body"><h3>{title}</h3><p>{text}</p>{chart}</div></section>')

    side_a = [
        ("A1", f"{fa['pct']}%", "of the top new-upload spots went to South Indian searches, against 44% expected",
         "South Indian searches surfaced more of the big new uploads",
         "Names on our monthly lists included Malayalam artists Aksomaniac and Dabzee, Telugu folk channels like Radha Folks and Jaanu Folks, and Kannada folk singers like Balu Belagundi and Gaibu Gani. English-language rap showed up too: Rare.78 in August and November, Krish Rao in November.",
         viz("Typical views per upload, by language", legend_south + hbars(views_rows, hi=SOUTH), "Median views per music upload on our radar since mid-August.")),
        ("A2", f"{L['Hindi']['folk']}%", f"of Hindi picks are folk, against {folk_lo} to {folk_hi}% in every regional language",
         "Outside Hindi, folk is a big part of what our radar picks",
         "Regional languages lean on folk and acoustic sounds far more than Hindi does. Some of that folk lands under hip hop in our tagging, which tells you how close the two have become.",
         viz("Share of the radar's picks tagged folk or acoustic", '<div class="leg-hi"><span><i style="background:var(--ink,#241B2E)"></i>Hindi</span><span><i style="background:var(--pink,#FF4D8D)"></i>Regional languages</span></div>' + hbars(folk_rows, fmt=pc, hi={"Hindi"}, hi_color=INK, base_color=PINK, top=40), "The radar caps each genre's share of picks per language, so compare languages, not absolute shares.")
         + f'<details class="more"><summary>See the genre mix across all languages</summary>{bars(genre_rows, lambda v: f"{v:.0f}%", "of uploads")}<p class="bx-note">"Untagged indie" is what the tagger uses when nothing else matches.</p></details>'),
        ("A3", f"{s['blr_months']} of {s['n_months']}", "months, Bangalore listed the most gigs",
         "Bangalore listed the most gigs",
         f"It also holds {blr_share}% of the upcoming shows in our latest snapshot. The lead depends on the ticketing site, so read the order, not the exact shares.",
         viz("City with the most gig listings, month by month", '<div class="months">' + "".join(f'<div style="background:{"var(--pink-s,#FFE1EC)" if c == "Bangalore" else "#fff"}"><b>{m}</b>{c}</div>' for m, c in leader_months) + '</div>')
         + viz("Share of upcoming shows by city", hbars(city_rows, fmt=pc, hi={"Bangalore"}, base_color=VIOLET), f"Ticketing listings on {pretty(gg['snapshot'])}, suburbs counted in their city.")),
        ("A4", f"{ev['u999']}%", f"of gigs cost under ₹1,000; the median ticket is ₹{ev['median']:,}",
         "Most gigs cost less than ₹1,000",
         f"{ev['u499']}% cost ₹499 or less. Festivals are the premium layer; the scene runs on small rooms at small prices.",
         viz("Cheapest ticket per listing", stack([("₹499 or less", share(b[0], bt), "#FFB3CF"), ("₹500 to ₹999", share(b[1], bt), "#FF4D8D"), ("₹1,000 to ₹1,999", share(b[2], bt), "#C2185B"), ("₹2,000+", share(b[3], bt), "#6E0F37")]), "Priced listings from Skillbox, District and BookMyShow.")),
        ("A5", "Under 5%", "of big indie playlists are Telugu, Kannada or Malayalam",
         "Spotify curation is heavily Hindi, Punjabi and Tamil",
         f"Among the Indian indie playlists with 1,000+ followers we found, {share(sw.get('Hindi', 0), len(big))}% are tagged Hindi, {share(sw.get('Punjabi', 0), len(big))}% Punjabi and {share(sw.get('Tamil', 0), len(big))}% Tamil. The languages that do well on YouTube have almost no big curators. See the <a href=\"/playlists/\">full playlist list</a>.",
         viz("Share of indie playlists with 1,000+ followers, by language", legend_south + hbars(pl_rows, fmt=lambda v: "under 5%" if v < 5 else f"{v:.0f}%", hi=SOUTH | {"Telugu, Kannada, Malayalam"}, top=100), "A playlist can carry more than one language tag; some have none, so shares do not add to 100%.")),
    ]
    side_b = [
        ("B1", f"{INTAKE['heard']}%", "of artists asking us for help say getting heard is a problem",
         "Getting heard is the most common problem",
         f"Next came live shows, branding and identity, and money and royalties ({INTAKE['live']}% each), then releasing consistently ({INTAKE['consistent']}%).",
         viz("Biggest challenges (pick all that apply)", hbars(challenge_rows, fmt=pc, hi={"Getting heard"}, base_color=VIOLET, top=100))),
        ("B2", f"{INTAKE['earn_zero']}%", "earn nothing from music yet, though every one of them wants a full-time career",
         "Everyone wants a career; few earn much from music yet",
         f"Another {INTAKE['earn_u10k']}% earn under ₹10,000 a month, and {INTAKE['small_audience']}% are just starting out or have under 1,000 monthly listeners.",
         viz("What they earn from music each month", stack([("Nothing yet", INTAKE["earn_zero"], "#241B2E"), ("Under ₹10,000", INTAKE["earn_u10k"], "#8B5CF6"), ("More, or prefer not to say", INTAKE["earn_other"], "#C9C1D2")]))),
        ("B3", f"{INTAKE['paid_pr']}%", "have paid for PR or playlist pitching, most with small audiences",
         "Many pay for promotion while their audience is still small",
         f"{INTAKE['paid_dist']}% have paid for distribution, a normal cost of releasing. Pitching and ads are the ones to time carefully: {INTAKE['budget_u15k']}% can put under ₹15,000 a month into their music.",
         viz("What they have already paid for", hbars(paid_rows, fmt=pc, hi={"PR or playlist pitching", "Paid ads"}, base_color=VIOLET, top=100), "Pink: promotion spend. Purple: everything else.")),
        ("B4", f"{SUB['indiepop']}%", "of submissions call themselves indie pop",
         "Most call themselves indie pop; many describe a blend",
         f"{SUB['blend']}% of artist bios describe a blend, fusion or mix of styles, and branding and identity was a top challenge for {INTAKE['brand']}% of intake artists. When many artists sound the same on paper, a clear one-line position is what stands out.",
         viz("Submissions that called themselves indie pop", dots(SUB["indiepop"], 100, "submissions"))),
        ("B5", f"{SUB['hindi']}%", "of submissions are in Hindi; under 5% in Telugu, Tamil or Malayalam",
         "The artists who find us are mostly Hindi, English and Punjabi",
         f"None came in Kannada, even though Telugu and Kannada uploads did well on our radar. {INTAKE['google']}% of intake artists found us through Google, so we reach artists searching in English and Hindi, and need to do better for everyone else.",
         viz("Submissions by language", stack([("Hindi", SUB["hindi"], "#FF4D8D"), ("English", SUB["english"], "#8B5CF6"), ("Punjabi", SUB["punjabi"], "#FF9130"), ("Telugu, Tamil, Malayalam", SUB["south"], "#1FCF9E", "under 5%"), ("Other", SUB["other"], "#C9C1D2", "under 10%")]))),
    ]
    track = lambda items: "".join(f'<li><a href="#{c.lower()}"><span>{c}</span>{esc(t)}</a></li>' for c, _, _, t, _, _ in items)
    pred_track = "".join(f'<li><a href="#c{i}"><span>C{i}</span>{esc(p[0])}</a></li>' for i, p in enumerate(preds, 1))

    body = f"""  <section class="yr-hero">
    <div class="yr-hero-in">
      <div class="crumb"><a href="/">Home</a> › <a href="/answers/">Answers</a> › What we learned in 2026</div>
      <p class="yr-year" aria-hidden="true">2026</p>
      <h1>What we learned about Indian indie music in 2026</h1>
      <p class="yr-dek">What our trackers saw in the second half of the year, what artists told us when they asked for help, and eight bets on 2027 that we will grade next December.</p>
      <p class="yr-by">By <a href="/about/">Siby John</a>, ex-YouTube India music marketing. Data as of {pretty(gg['snapshot'])}.</p>
    </div>
    <div class="yr-tracks" role="navigation" aria-label="Tracklist">
      <p class="yr-side">Side A: the data</p><ol>{track(side_a)}</ol>
      <p class="yr-side">Side B: the artists</p><ol>{track(side_b)}</ol>
      <p class="yr-side">Side C: 2027</p><ol>{pred_track}</ol>
    </div>
  </section>
  <article class="yr">
  <div class="band band-a"><div class="band-in">
    <h2 class="side-h" id="data"><span>Side A</span>What the data showed</h2>
    {"".join(finding(*f) for f in side_a)}
  </div></div>
  <div class="band band-b"><div class="band-in">
    <h2 class="side-h" id="artists-told-us"><span>Side B</span>What artists told us</h2>
    <p class="side-dek">From our music submission form and our programme intake form. The samples are small, so read these as themes, not statistics.</p>
    {"".join(finding(*f) for f in side_b)}
  </div></div>
  <div class="band band-c"><div class="band-in">
    <h2 class="side-h" id="predictions"><span>Side C</span>Eight predictions for 2027</h2>
    <p class="side-dek">Purple shows where we are today, the pink line where we expect to be. Open the evidence for the data behind each one.</p>
    <div class="preds">{pred_html}</div>
  </div></div>
  <div class="band band-d"><div class="band-in narrow">
    <h2 id="artists">What this means if you make music</h2>
    <ul class="dos">
<li><b>Singing in Telugu, Kannada or Malayalam?</b> Your language does well on YouTube and has little competition for Spotify playlist space. Pitch the few curators there are. <a href="/playlists/">Find curators by language</a>.</li>
<li><b>Get your position clear before you pay for promotion.</b> {INTAKE['paid_pr']}% of intake artists had paid for PR or playlist pitching and {INTAKE['paid_ads']}% for ads, mostly with small audiences. Our <a href="/guides/artist-branding-and-positioning-india/">branding and positioning guide</a> is free.</li>
<li><b>Plan each release.</b> With the typical upload getting fewer views, one well-planned release beats four rushed ones. Start with our <a href="/guides/12-week-release-plan-india/">12-week release plan</a>.</li>
<li><b>Play Bangalore, and look at Delhi.</b> Bangalore has the most listed gigs; Delhi has the most people searching for them. Browse <a href="/live/">upcoming concerts across India</a>.</li>
<li><b>Price your own shows for the room.</b> Most shows cost under ₹1,000. A full small room beats an empty big one.</li>
    </ul>
  </div></div>
  <div class="band-in narrow tail">
<h2 id="method">How we got these numbers</h2>
<ul>
<li><b>Artists and genres:</b> a daily YouTube radar of new indie music uploads in nine languages (Hindi, English, Punjabi, Tamil, Telugu, Kannada, Malayalam, Marathi, Bengali), summarised monthly from {s['first']} 2026; music-only filtering and the language charts start in mid-August. The radar picks a fixed number of uploads per language a day with a cap per genre. The monthly lists rank the uploads with the most new views, so they favour the biggest new releases; we count each channel once.</li>
<li><b>Playlists:</b> independently run Indian indie playlists found through Spotify search since late October 2026; 1,000 followers is our bar for a real audience.</li>
<li><b>Search demand:</b> monthly Google searches in India from Semrush, checked on {SEARCH_DATE}. "At a 12-month high" means the latest month was the busiest of the past year.</li>
<li><b>Gigs:</b> upcoming shows from four Indian ticketing sites (Skillbox, District, BookMyShow and thumpN); prices use the cheapest ticket in each listing (thumpN does not list prices). Coverage of smaller towns improved during the year.</li>
<li><b>Artist forms:</b> shares from our "Submit your music" form and our programme intake form, {SUB['first']} to December 2026. Only percentages are shown; nothing identifies anyone.</li>
<li><b>Industry events:</b> verified individually and linked where we wrote them up, like the <a href="/live/dgtl-india-2026/">DGTL India 2026 recap</a>.</li>
</ul>
<p>We will publish a scorecard in December 2027 grading each prediction against its number, right or wrong.</p>
<h2 id="faq">Questions people ask</h2>
{faq_html(faqs)}
  <div class="g-softcta">Want your own 2027 plan built on this kind of data? That is what <a href="/programme/">the programme</a> does: founder-led, one month to start, and it never takes a cut of your music.</div>
  <div class="g-updated">Data as of {pretty(gg['snapshot'])}. Part of <a href="/answers/" style="color:var(--pink-text)">Answers</a> by Indie Music India.</div>
  </div>
  </article>
"""
    page = head(title, desc, PATH, "What we learned about Indian indie music in 2026", ld).replace("</head>", CSS + "\n</head>", 1)
    return page + body + FOOT, s


def main():
    page, s = build()
    out = REPO / PATH.strip("/") / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page)
    print("wrote", out.relative_to(REPO))
    print({k: v for k, v in s.items() if k not in ("big", "allp", "fast_lang", "genre", "city_rows")})


if __name__ == "__main__":
    main()
