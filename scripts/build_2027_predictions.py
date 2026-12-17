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
SUB = {"first": "August", "hindi": 60, "english": 15, "punjabi": 15, "south": 5, "other": 5,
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


CSS = """<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wdth,wght@12..96,75..100,400..800&family=Newsreader:opsz,wght@6..72,400;6..72,500&display=swap" rel="stylesheet" />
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
/* ---- 2026 issue: editorial layout (white paper, ink, one pink accent) ---- */
.page{max-width:none!important;padding:0!important}
html,body{background:#fff!important}
.mag{--ink:#16111C;--pink:#FF4D8D;--pinkt:#D81B60;--rule:#16111C;--hair:#D9D4DE;--grey:#6E6676;--d:'Bricolage Grotesque',var(--font-d),sans-serif;--s:'Newsreader',Georgia,serif;--m:var(--font-m),ui-monospace,monospace;
  --cx:max(20px,calc((100vw - 1200px)/2));background:#fff;color:var(--ink)}
.mag h1,.mag h2,.mag h3{font-family:var(--d)!important;color:var(--ink)!important}
.mag p{color:var(--ink)!important}
.mag a:focus-visible,.mag summary:focus-visible{outline:3px solid var(--pink);outline-offset:3px}
html{scroll-padding-top:80px}
.wrap{padding-left:var(--cx);padding-right:var(--cx)}
.col{max-width:680px;margin-left:auto;margin-right:auto}
.kick{font-family:var(--m);font-size:12px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--pinkt);margin:0 0 12px}
.serif,.mag .body p{font-family:var(--s);font-size:20px!important;line-height:1.6!important;font-weight:400}
.mag .body p{margin:0 0 20px!important}
.mag .body a,.tail a,.dek a{color:var(--ink);text-decoration:underline;text-decoration-color:var(--pink);text-decoration-thickness:2px;text-underline-offset:3px}
.cap{font-family:var(--m);font-size:11.5px;letter-spacing:.04em;color:var(--grey)!important;margin-top:12px!important;line-height:1.5}

/* cover: duotone collage of featured artists */
.cv{position:relative;background:var(--ink);overflow:hidden;min-height:min(86vh,820px);display:flex;align-items:flex-end}
.cv-art{position:absolute;inset:0;display:grid;grid-template-columns:repeat(8,1fr);grid-auto-rows:1fr;background:var(--pink)}
.cv-art img{width:100%;height:100%;object-fit:cover;filter:grayscale(1) contrast(1.25);mix-blend-mode:multiply;display:block;max-width:none}
.cv::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(22,17,28,.8) 0,rgba(22,17,28,.55) 50%,rgba(22,17,28,0) 75%),linear-gradient(180deg,rgba(22,17,28,.1) 0%,rgba(22,17,28,.3) 40%,rgba(22,17,28,.94) 82%)}
.cv-in{position:relative;z-index:1;width:100%;padding-top:120px;padding-bottom:44px}
.cv .crumb{font-family:var(--m);font-size:11.5px;letter-spacing:.06em;text-transform:uppercase;margin:0 0 18px}
.cv .crumb,.cv .crumb a,.cv .crumb *{color:#fff!important;opacity:.9}
.mag .cv-h{color:#fff!important;font-weight:800!important;text-transform:uppercase;font-stretch:75%;font-variation-settings:"wdth" 75;font-size:clamp(52px,9.4vw,150px)!important;line-height:.86!important;letter-spacing:-.01em!important;margin:0!important;max-width:14ch}
.mag .cv-h span{color:var(--pink)!important}
.cv-tag{display:inline-block;background:var(--pink);color:var(--ink);font-family:var(--m);font-weight:700;font-size:12px;letter-spacing:.08em;text-transform:uppercase;padding:5px 9px;margin-bottom:18px}

/* dek + contents */
.dek{padding-top:34px;padding-bottom:30px;border-bottom:1px solid var(--hair);display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);gap:48px;align-items:end}
.mag .dek p.lede{font-family:var(--s);font-size:clamp(21px,2vw,26px)!important;line-height:1.4!important;margin:0!important}
.by{font-family:var(--m);font-size:12px;letter-spacing:.06em;text-transform:uppercase;margin:14px 0 0!important}
.by b{color:var(--pinkt)}
.toc ol{list-style:none;margin:0!important;padding:0!important;counter-reset:t}
.toc li{margin:0!important;border-top:1px solid var(--hair)}
.toc li:first-child{border-top:2px solid var(--ink)}
.toc a{display:flex;gap:12px;align-items:baseline;padding:9px 0;text-decoration:none;color:var(--ink);font-family:var(--d);font-weight:700;font-size:17px}
.toc a i{font-style:normal;font-family:var(--m);font-weight:700;font-size:11.5px;color:var(--pinkt);min-width:58px;letter-spacing:.06em;text-transform:uppercase}
.toc a:hover span{text-decoration:underline;text-decoration-color:var(--pink)}

/* letter */
.letter{padding-top:56px;padding-bottom:24px}
.letter .body p:first-child::first-letter{font-family:var(--d);font-weight:800;float:left;font-size:86px;line-height:.8;margin:6px 12px 0 0;color:var(--pink)}
.sig{font-family:var(--m)!important;font-size:12px!important;letter-spacing:.06em;text-transform:uppercase}

/* section heads, Verge style: thick rule, bold / light */
.sh{margin-top:72px;border-top:5px solid var(--pink);padding-top:14px;display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 14px}
.mag .sh h2{font-weight:800!important;font-size:clamp(30px,3.4vw,44px)!important;letter-spacing:-.025em!important;margin:0!important;line-height:1.05!important}
.sh span{font-family:var(--d);font-weight:400;font-size:clamp(22px,2.4vw,30px);color:var(--grey);letter-spacing:-.01em}
.sh span::before{content:"/ ";color:var(--pink)}

/* stories */
.st{padding-top:56px;padding-bottom:16px}
.st + .st{border-top:1px solid var(--hair);margin-top:40px}
.mag .st h3,.mag .bet h3{font-weight:700!important;font-size:clamp(32px,3.6vw,48px)!important;line-height:1.02!important;letter-spacing:-.03em!important;margin:0 0 22px!important}
.fig{margin-top:34px}
.mag .kick{color:var(--pinkt)!important}
.mag p.cap{font-family:var(--m)!important;font-size:11.5px!important;line-height:1.5!important;color:var(--grey)!important}
.mag .body p.sig{font-family:var(--m)!important;font-size:12px!important}
.mag .dark p.cap{color:#fff!important}
.wide{max-width:1000px;margin-left:auto;margin-right:auto}

/* A1 breakouts */
.brk{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:26px 22px;margin-top:8px}
.brk a{text-decoration:none;color:var(--ink);display:block}
.brk .th{aspect-ratio:16/9;overflow:hidden;background:#eee;position:relative}
.brk img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .3s}
.brk a:hover img{transform:scale(1.03)}
.brk b{display:block;font-family:var(--d);font-weight:700;font-size:20px;letter-spacing:-.02em;margin-top:10px;line-height:1.15}
.brk small{display:block;font-family:var(--m);font-size:11.5px;letter-spacing:.05em;text-transform:uppercase;color:var(--grey);margin-top:4px}
.brk small em{font-style:normal;color:var(--pinkt);font-weight:700}
.lolli{list-style:none;margin:0!important;padding:0!important;border-top:2px solid var(--ink)}
.lolli li{display:grid;grid-template-columns:110px 1fr 70px;align-items:center;gap:14px;margin:0!important;padding:8px 0;border-bottom:1px solid var(--hair);font-family:var(--d);font-weight:600;font-size:16px}
.lolli .ln{position:relative;height:18px}
.lolli .ln::before{content:"";position:absolute;left:0;width:var(--x);top:8px;height:2px;background:#BDB6C4}
.lolli .ln::after{content:"";position:absolute;left:calc(var(--x) - 7px);top:2px;width:14px;height:14px;border-radius:50%;background:#BDB6C4}
.lolli li.hi{color:var(--pinkt)}
.lolli li.hi .ln::before,.lolli li.hi .ln::after{background:var(--pink)}
.lolli b{text-align:right;font-variant-numeric:tabular-nums}
.ftitle{font-family:var(--d);font-weight:700;font-size:17px;margin:0 0 4px}
.flegend{font-family:var(--m);font-size:11.5px;letter-spacing:.04em;color:var(--grey);margin:0 0 10px;display:flex;gap:16px;flex-wrap:wrap}
.flegend i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:6px;vertical-align:-1px}
.pull{display:grid;grid-template-columns:auto 1fr;gap:22px;align-items:center;border-top:2px solid var(--ink);border-bottom:1px solid var(--hair);padding:18px 0;margin:30px 0 0}
.pull strong{font-family:var(--d);font-weight:800;font-stretch:75%;font-variation-settings:"wdth" 75;font-size:clamp(72px,8vw,112px);line-height:.85;letter-spacing:-.02em;color:var(--pink)}
.pull p{font-family:var(--s);font-size:19px!important;line-height:1.45!important;margin:0!important}

/* A2 waffles */
.waffles{display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:16px}
.waf{margin:0}
.waf-g{display:grid;grid-template-columns:repeat(10,1fr);gap:2px;aspect-ratio:1}
.waf-g i{background:#ECE8EF}
.waf-g i.on{background:var(--pink)}
.waf.hindi .waf-g i.on{background:var(--ink)}
.waf figcaption{margin-top:8px;font-family:var(--d);font-weight:700;font-size:14px;line-height:1.2}
.waf figcaption b{display:block;font-size:24px;letter-spacing:-.02em}

/* A3 dark spread, city names as type */
.dark{background:var(--ink);margin-top:56px;padding-top:64px;padding-bottom:64px}
.dark .kick{color:var(--pink)}
.mag .dark h3,.mag .dark p,.dark .cap{color:#fff!important}
.dark .cap{opacity:.7}
.dark .body a{color:#fff}
.dark-grid{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:56px;align-items:start}
.cities{list-style:none;margin:0!important;padding:0!important;border-top:2px solid #fff}
.cities li{display:flex;align-items:baseline;justify-content:space-between;gap:16px;margin:0!important;border-bottom:1px solid rgba(255,255,255,.25);padding:2px 0}
.cities li span{font-family:var(--d);font-weight:800;text-transform:uppercase;font-stretch:75%;font-variation-settings:"wdth" 75;letter-spacing:-.005em;line-height:.95;color:#fff;font-size:calc(18px + var(--w) * clamp(30px,8vw,120px))}
.cities li:first-child span{color:var(--pink)}
.cities li b{font-family:var(--m);font-size:14px;color:#fff;font-weight:700}
.months6{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));border-top:1px solid rgba(255,255,255,.3);margin-top:26px}
.months6 div{padding:10px 4px 0;font-family:var(--m);font-size:11px;letter-spacing:.03em;color:#fff;text-transform:uppercase;overflow-wrap:anywhere;line-height:1.35}
.months6 div b{display:block;color:rgba(255,255,255,.6);font-weight:400}
.months6 div.on{color:var(--pink);font-weight:700}

/* A4 price */
.price{display:grid;grid-template-columns:auto minmax(0,1fr);gap:36px;align-items:end;border-top:2px solid var(--ink);padding-top:18px}
.price strong{font-family:var(--d);font-weight:800;font-stretch:75%;font-variation-settings:"wdth" 75;font-size:clamp(110px,15vw,220px);line-height:.8;letter-spacing:-.02em}
.price strong small{display:block;font-family:var(--m);font-size:12px;letter-spacing:.06em;text-transform:uppercase;font-weight:700;color:var(--pinkt);margin-bottom:12px;font-stretch:100%}
.pbar{display:flex;height:46px;gap:2px}
.pbar span{display:flex;align-items:center;padding-left:8px;font-family:var(--m);font-weight:700;font-size:12px;color:#fff;overflow:hidden;white-space:nowrap}
.plegend{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-top:10px}
.plegend div{border-top:3px solid var(--c);padding-top:6px;font-family:var(--d);font-size:14px;font-weight:600;line-height:1.25}
.plegend b{display:block;font-size:24px;letter-spacing:-.02em}

/* A5 versus */
.vs2{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);border-top:2px solid var(--ink)}
.vs2 > div{padding:20px 0 6px}
.vs2 > div + div{border-left:1px solid var(--hair);padding-left:32px}
.vs2 > div:first-child{padding-right:32px}
.vs2 h4{font-family:var(--m);font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--pinkt);margin:0 0 14px}
.vs-big{display:flex;gap:30px;flex-wrap:wrap}
.vs-big div b{display:block;font-family:var(--d);font-weight:800;font-stretch:75%;font-variation-settings:"wdth" 75;font-size:clamp(56px,6vw,84px);line-height:.85}
.vs-big div:first-child b{color:var(--pink)}
.vs-big div span{font-family:var(--d);font-size:14px;font-weight:600}
.vs2 p{font-family:var(--s);font-size:17px!important;line-height:1.5!important;margin:16px 0 0!important}
.mag .bx-row{grid-template-columns:minmax(0,1.3fr) minmax(0,1fr) 72px;font-family:var(--d)}
.mag .bx-name{white-space:normal;line-height:1.2}
.mag .bx-val{white-space:nowrap}
.mag .bx-bar{border-radius:0!important}

/* side B: numbered survey rows */
.rows{border-top:2px solid var(--ink)}
.row{display:grid;grid-template-columns:200px minmax(0,1fr) minmax(0,1fr);gap:32px;padding:26px 0;border-bottom:1px solid var(--hair);align-items:start}
.row strong{font-family:var(--d);font-weight:800;font-stretch:75%;font-variation-settings:"wdth" 75;font-size:clamp(72px,7.4vw,104px);line-height:.82;letter-spacing:-.01em}
.row:first-child strong{color:var(--pink)}
.mag .row h3{font-family:var(--d)!important;font-weight:700!important;font-size:24px!important;line-height:1.15!important;letter-spacing:-.02em!important;margin:0 0 8px!important}
.row p{font-family:var(--s);font-size:17px!important;line-height:1.5!important;margin:0!important}
.row .stk{height:30px;border-radius:0}
.row .leg{font-family:var(--d);font-size:13px}
.dots20{display:grid;grid-template-columns:repeat(20,1fr);gap:3px}
.dots20 i{display:block;aspect-ratio:1;border-radius:50%;background:#ECE8EF}
.dots20 i.on{background:var(--pink)}

/* side C: Billboard-style numbered list */
.ledger{list-style:none;margin:0!important;padding:0!important}
.bet{margin:0!important;padding:0 0 34px!important}
.bet-hd{display:grid;grid-template-columns:auto 1px minmax(0,1fr);gap:24px;align-items:center;border-top:1px solid var(--ink);border-bottom:1px solid var(--ink);padding:20px 0;margin-bottom:22px}
.bet-hd i{background:var(--ink);align-self:stretch}
.bet-n{font-family:var(--d);font-weight:800;font-stretch:75%;font-variation-settings:"wdth" 75;font-size:64px;line-height:.8;min-width:40px}
.mag .bet h3{margin:0!important;font-size:clamp(24px,2.6vw,34px)!important}
.bet-b{display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);gap:40px}
.bet-b p{font-family:var(--s);font-size:18px!important;line-height:1.55!important;margin:0 0 10px!important}
.bet details{font-family:var(--s);font-size:17px;line-height:1.55}
.bet summary{cursor:pointer;font-family:var(--m);font-size:12px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--pinkt);min-height:40px;display:flex;align-items:center}
.bet ul{margin:4px 0 0 18px!important;padding:0}
.bet li{margin-bottom:8px}
.bet details a{color:var(--ink);text-decoration:underline;text-decoration-color:var(--pink)}
.slip{border-left:4px solid var(--pink);padding:2px 0 2px 18px;align-self:start}
.slip small{display:block;font-family:var(--m);font-size:11.5px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--pinkt);margin-bottom:6px}
.mag .slip p{font-family:var(--d);font-size:16px!important;line-height:1.45!important;margin:0!important;font-weight:600}
.slip .gauge{margin:14px 0 0}
.slip .g-track{border:0;background:#ECE8EF;height:8px;border-radius:0}
.slip .g-fill{background:var(--ink);border-radius:0}
.slip .g-target{background:var(--pink);width:4px}
.slip .g-dot{background:var(--ink);border-radius:0}
.slip .g-labels{font-family:var(--d)}

/* liner notes */
.dos5{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 48px;border-top:2px solid var(--ink)}
.dos5 div{border-bottom:1px solid var(--hair);padding:18px 0 20px}
.mag .dos5 h3{font-family:var(--d)!important;font-weight:700!important;font-size:22px!important;letter-spacing:-.02em!important;margin:0 0 6px!important;line-height:1.15!important}
.dos5 p{font-family:var(--s);font-size:17px!important;line-height:1.55!important;margin:0!important}
.dos5 a{color:var(--ink);text-decoration:underline;text-decoration-color:var(--pink);text-decoration-thickness:2px}
.tail{padding-top:72px;padding-bottom:48px}
.mag .tail h2{font-weight:800!important;font-size:28px!important;line-height:1.1!important;margin:34px 0 12px!important;letter-spacing:-.02em!important}
.tail ul{margin:0 0 14px 20px;font-family:var(--s);font-size:17px;line-height:1.6}
.tail h3{font-size:18px!important;margin:18px 0 6px!important}
.tail p{font-family:var(--s);font-size:17px!important;line-height:1.6!important}

@media(max-width:980px){
  .dek,.dark-grid{grid-template-columns:1fr;gap:26px}
  .waffles{grid-template-columns:repeat(4,minmax(0,1fr))}
  .cv-art{grid-template-columns:repeat(6,1fr)}
  .row{grid-template-columns:140px minmax(0,1fr);gap:20px}
  .row > :last-child{grid-column:2}
  .bet-b{grid-template-columns:1fr;gap:18px}
}
@media(max-width:640px){
  .cv{min-height:620px}
  .by{padding-right:64px}
  .cv-art{grid-template-columns:repeat(4,1fr)}
  .serif,.mag .body p{font-size:18px!important}
  .brk{grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 12px}
  .brk b{font-size:16px}
  .lolli li{grid-template-columns:84px 1fr 52px;gap:8px;font-size:14px}
  .pull{grid-template-columns:1fr;gap:6px}
  .price{grid-template-columns:1fr;gap:14px}
  .plegend{grid-template-columns:repeat(2,minmax(0,1fr))}
  .pbar span{font-size:0}
  .vs2{grid-template-columns:1fr}
  .vs2 > div + div{border-left:0;border-top:1px solid var(--hair);padding-left:0}
  .vs2 > div:first-child{padding-right:0}
  .months6{grid-template-columns:repeat(3,minmax(0,1fr))}
  .row{grid-template-columns:1fr;gap:10px}
  .row > :last-child{grid-column:auto}
  .bet-hd{gap:14px}.bet-n{font-size:48px}
  .dos5{grid-template-columns:1fr}
  .cities li span{font-size:calc(16px + var(--w) * 52px)}
}
@media(prefers-reduced-motion:reduce){.brk img{transition:none}}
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


BREAKOUT_ACTS = ["Krish Rao", "Rare.78", "Dabzee", "Aksomaniac", "Balu Belagundi", "Gaibu Gani"]


def breakouts():
    """Each named act's most-viewed upload on the radar (public view counts)."""
    best = {}
    for f in sorted((DATA / "history").glob("*.json")):
        for v in json.loads(f.read_text()).get("videos", []):
            ch = (v.get("channel") or "").lower()
            for n in BREAKOUT_ACTS:
                if ch.startswith(n.lower()) and (n not in best or v["views"] > best[n]["views"]):
                    best[n] = v
    return [(n, best[n]) for n in BREAKOUT_ACTS if n in best]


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

    legend_south = ('<div class="leg-hi"><span><i style="background:var(--pink,#FF4D8D)"></i>South Indian languages</span>'
                    '<span><i style="background:#D9D2E0"></i>Other languages</span></div>')
    views_rows = sorted(((l, L[l]["median"]) for l in L), key=lambda x: -x[1])
    folk_rows = sorted(((l, L[l]["folk"]) for l in L if l != "English"), key=lambda x: -x[1])
    pl_rows = [(l, share(sw.get(l, 0), len(big))) for l in ("Hindi", "Punjabi", "Tamil")] + [("Telugu, Kannada, Malayalam", max(5, tkm_share) if tkm_share < 5 else tkm_share)]
    city_rows = [(c, share(v, gg["total"])) for c, v in gg["rows"]]
    leader_months = list(zip([MONTHS[k][:3] for k in ("06", "07", "08", "09", "10", "11")], s["leaders"]))
    challenge_rows = [("Getting heard", INTAKE["heard"]), ("Live shows", INTAKE["live"]), ("Branding and identity", INTAKE["brand"]),
                      ("Money and royalties", INTAKE["money"]), ("Releasing consistently", INTAKE["consistent"]), ("Knowing what next", INTAKE["next"])]
    paid_rows = [("Distribution", INTAKE["paid_dist"]), ("Artwork or branding", INTAKE["paid_art"]), ("PR or playlist pitching", INTAKE["paid_pr"]),
                 ("Paid ads", INTAKE["paid_ads"]), ("A music video", INTAKE["paid_video"]), ("Manager or consultant", INTAKE["paid_manager"])]
    b = ev["bands"]; bt = sum(b)

    b = ev["bands"]; bt = sum(b)
    asof = pretty(gg["snapshot"])
    import re as _re
    art_imgs = [u.replace("ab6761610000e5eb", "ab67616100005174") for u in _re.findall(r'<img src="(https://i\.scdn\.co/image/ab6761610000e5eb[^"]+)"', (REPO / "artists" / "index.html").read_text())][:48]
    brk = breakouts()

    cover = f"""  <section class="cv">
    <div class="cv-art" aria-hidden="true">{"".join(f'<img src="{esc(u)}" alt="" loading="{"eager" if i < 12 else "lazy"}" decoding="async">' for i, u in enumerate(art_imgs))}</div>
    <div class="cv-in wrap">
      <div class="crumb"><a href="/">Home</a> / <a href="/answers/">Answers</a> / What we learned in 2026</div>
      <span class="cv-tag">The 2026 issue</span>
      <h1 class="cv-h">What we learned about Indian indie music in <span>2026</span></h1>
    </div>
  </section>"""

    dek = f"""  <div class="dek wrap">
    <div>
      <p class="lede">What our trackers saw in the second half of the year, what artists told us when they asked for help, and eight bets on 2027 that we will grade next December.</p>
      <p class="by">By <b><a href="/about/" style="color:inherit;text-decoration:none">Siby John</a></b>, ex-YouTube India music marketing / Data as of {asof}</p>
    </div>
    <div class="toc" role="navigation" aria-label="In this issue"><ol>
      <li><a href="#a"><i>Side A</i><span>What the data showed</span></a></li>
      <li><a href="#b"><i>Side B</i><span>What artists told us</span></a></li>
      <li><a href="#c"><i>Side C</i><span>Eight bets on 2027</span></a></li>
      <li><a href="#do"><i>Notes</i><span>What to do with all this</span></a></li>
    </ol></div>
  </div>"""

    letter = """  <section class="letter wrap"><div class="col body">
      <p>Every day this year, Indie Music India watched new music go up on YouTube in nine languages, logged Spotify playlists run by independent curators, and pulled gig listings from four ticketing sites. Artists also wrote in, through a form to get featured and a longer one asking for help with their careers. The faces on the cover are some of them.</p>
      <p>Put together, that is a picture of the scene from the ground. Not the charts, not the festivals everyone already talks about, but the uploads, rooms and problems most artists actually live with. Some of it rests on small samples, and we say so where it matters. Then come eight predictions for 2027, each with a number we can check. Next December we grade them in public.</p>
      <p class="sig">Siby John, Mumbai</p>
  </div></section>"""

    vmax = max(v for _, v in views_rows)
    lolli = "".join(f'<li class="{"hi" if l in SOUTH else ""}"><span>{esc(l)}</span><span class="ln" style="--x:{round(100 * v / vmax)}%"></span><b>{v:,}</b></li>' for l, v in views_rows)
    brk_html = "".join(
        f'<a href="https://www.youtube.com/watch?v={esc(v["id"])}" target="_blank" rel="noopener"><div class="th"><img src="https://i.ytimg.com/vi/{esc(v["id"])}/hqdefault.jpg" alt="{esc(n)} on YouTube" loading="lazy"></div>'
        f'<b>{esc(n)}</b><small><em>{esc(v["language"])}</em> / {v["views"]:,} views</small></a>' for n, v in brk)
    a1 = f"""  <section class="st wrap" id="a1">
    <div class="col"><p class="kick">Side A / 01 / Who broke through</p><h3>South Indian searches surfaced the big new uploads</h3></div>
    <div class="col body">
      <p>Channels from our Telugu, Malayalam, Kannada and Tamil searches took {fa['pct']}% of the top spots on our monthly lists of the biggest new uploads. Those are four of the nine languages we search, so an even split would be about 44%.</p>
      <p>The names included Malayalam artists Aksomaniac and Dabzee, Kannada folk singers like Balu Belagundi and Gaibu Gani, and Telugu folk channels like Radha Folks and Jaanu Folks. English-language rap broke through too: Rare.78 in August and November, Krish Rao in November.</p>
    </div>
    <div class="wide fig"><div class="brk">{brk_html}</div><p class="cap">Each act's most-viewed upload on our radar this year. Tap to watch on YouTube.</p></div>
    <div class="col">
      <div class="pull"><strong>{fa['pct']}%</strong><p>of the top new-upload spots went to South Indian searches. An even split would have been 44%.</p></div>
      <figure class="fig"><p class="ftitle">Typical views per upload, by language</p><p class="flegend"><span><i style="background:var(--pink)"></i>South Indian</span><span><i style="background:#BDB6C4"></i>Other</span></p><ul class="lolli">{lolli}</ul>
      <p class="cap">Median views per music upload on our radar since mid-August. Some top channels are labels or networks, so read this as a lean, not proof.</p></figure>
    </div>
  </section>"""

    def waffle(l, v):
        cells = "".join(f'<i class="{"on" if i < v else ""}"></i>' for i in range(100))
        return f'<figure class="waf{" hindi" if l == "Hindi" else ""}"><div class="waf-g" role="img" aria-label="{esc(l)}: {v}% folk or acoustic">{cells}</div><figcaption><b>{v}%</b>{esc(l)}</figcaption></figure>'
    a2 = f"""  <section class="st wrap" id="a2">
    <div class="col"><p class="kick">Side A / 02 / The sound of the regions</p><h3>Outside Hindi, folk is everywhere</h3></div>
    <div class="col body"><p>Of the uploads our radar picked, {L['Hindi']['folk']}% of Hindi ones were folk or acoustic. In every regional language it was {folk_lo} to {folk_hi}%. Some of that folk lands under hip hop in our tagging, which tells you how close the two have become.</p></div>
    <div class="wide fig"><div class="waffles">{"".join(waffle(l, v) for l, v in folk_rows)}</div>
    <p class="cap">Share of the radar's picks tagged folk or acoustic; each square is 1%. The radar caps each genre's share per language, so compare languages, not absolute shares.</p></div>
    <div class="col"><details class="more"><summary>See the genre mix across all languages</summary>{bars(genre_rows, lambda v: f"{v:.0f}%", "of uploads")}<p class="bx-note">"Untagged indie" is what the tagger uses when nothing else matches.</p></details></div>
  </section>"""

    cmax = max(v for _, v in city_rows)
    cities = "".join(f'<li><span style="--w:{v / cmax:.2f}">{esc(c)}</span><b>{v}%</b></li>' for c, v in city_rows)
    a3 = f"""  <section class="dark wrap" id="a3"><div class="dark-grid">
    <div>
      <p class="kick">Side A / 03 / Where the gigs are</p>
      <h3 style="font-weight:700;font-size:clamp(32px,3.6vw,48px);line-height:1.02;letter-spacing:-.03em;margin:0 0 22px">Bangalore listed the most gigs, again and again</h3>
      <div class="body"><p>Bangalore topped our gig listings in {s['blr_months']} of the {s['n_months']} full months we tracked, and holds {blr_share}% of the upcoming shows in our latest snapshot. The lead depends on the ticketing site, so read the order, not the exact shares. Browse <a href="/venues/">concerts by city</a>.</p></div>
      <div class="months6" role="img" aria-label="City with the most listings each month">{"".join(f'<div class="{"on" if c == "Bangalore" else ""}"><b>{m}</b>{esc(c)}</div>' for m, c in leader_months)}</div>
    </div>
    <figure style="margin:0"><ul class="cities" aria-label="Share of upcoming shows by city">{cities}</ul>
      <p class="cap">Share of upcoming shows in ticketing listings on {asof}, suburbs counted in their city. Type size follows the share.</p></figure>
  </div></section>"""

    bands = [("₹499 or less", share(b[0], bt), "#FF9EC0"), ("₹500 to ₹999", share(b[1], bt), "#FF4D8D"),
             ("₹1,000 to ₹1,999", share(b[2], bt), "#B0124E"), ("₹2,000+", share(b[3], bt), "#16111C")]
    a4 = f"""  <section class="st wrap" id="a4">
    <div class="col"><p class="kick">Side A / 04 / The price of a night out</p><h3>Most gigs cost less than ₹1,000</h3></div>
    <div class="col body"><p>Festivals are the premium layer. The scene runs on small rooms at small prices: {ev['u999']}% of priced listings cost under ₹1,000, and {ev['u499']}% start at ₹499 or less.</p></div>
    <div class="col fig">
      <div class="price"><strong><small>Median ticket, 2026</small>₹{ev['median']:,}</strong>
        <div><div class="pbar" role="img" aria-label="Ticket price bands">{"".join(f'<span style="width:{v}%;background:{c}" title="{esc(l)}: {v}%"></span>' for l, v, c in bands)}</div>
        <div class="plegend">{"".join(f'<div style="--c:{c}"><b>{v}%</b>{esc(l)}</div>' for l, v, c in bands)}</div></div>
      </div>
      <p class="cap">Cheapest ticket in each listing, from Skillbox, District and BookMyShow. thumpN does not list prices.</p>
    </div>
  </section>"""

    a5 = f"""  <section class="st wrap" id="a5">
    <div class="col"><p class="kick">Side A / 05 / The blind spot</p><h3>YouTube loves South Indian indie. Spotify curators barely know it</h3></div>
    <div class="col fig"><div class="vs2">
      <div><h4>On YouTube</h4><div class="vs-big"><div><b>{r['south_median']:,}</b><span>typical views, South Indian uploads</span></div><div><b>{r['hp_median']:,}</b><span>Hindi and Punjabi</span></div></div>
        <p>Telugu alone had {ch_more}% more different channels on our radar than Hindi.</p></div>
      <div><h4>On Spotify</h4>{hbars(pl_rows, fmt=lambda v: "under 5%" if v <= 5 else f"{v:.0f}%", hi={"Telugu, Kannada, Malayalam"}, hi_color=PINK, base_color=INK, top=100)}
        <p>Share of Indian indie playlists with 1,000+ followers we found, by language. Kannada has none. See the <a href="/playlists/" style="color:var(--ink);text-decoration:underline;text-decoration-color:var(--pink)">full playlist list</a>.</p></div>
    </div><p class="cap">A playlist can carry more than one language tag, so shares do not add to 100%.</p></div>
  </section>"""

    srows = [
        ("b1", f"{INTAKE['heard']}%", "say getting heard is their biggest problem", "From artists who asked us for help. Next came live shows, branding and money (" + f"{INTAKE['live']}% each), then releasing consistently ({INTAKE['consistent']}%).",
         hbars(challenge_rows[1:], fmt=pc, base_color=INK, top=100)),
        ("b2", f"{INTAKE['earn_zero']}%", "earn nothing from music yet", f"Every one of them wants a full-time career. {INTAKE['small_audience']}% are just starting out or under 1,000 monthly listeners.",
         stack([("Nothing yet", INTAKE["earn_zero"], "#16111C"), ("Under ₹10,000", INTAKE["earn_u10k"], "#FF4D8D"), ("More, or prefer not to say", INTAKE["earn_other"], "#C9C1D2")])),
        ("b3", f"{INTAKE['paid_pr']}%", "have paid for PR or playlist pitching", f"Mostly with small audiences. {INTAKE['budget_u15k']}% can put under ₹15,000 a month into their music, so pitching and ads are the spends to time carefully.",
         hbars(paid_rows, fmt=pc, hi={"PR or playlist pitching", "Paid ads"}, hi_color=PINK, base_color=INK, top=100)),
        ("b4", f"{SUB['indiepop']}%", "call themselves indie pop", f"{SUB['blend']}% of bios describe a blend or fusion. When many artists sound the same on paper, a clear one-line position is what stands out.",
         f'<div class="dots20" role="img" aria-label="{SUB["indiepop"]}% of submissions">' + "".join(f'<i class="{"on" if i < SUB["indiepop"] else ""}"></i>' for i in range(100)) + '</div><p class="cap">Each dot is 1% of submissions.</p>'),
        ("b5", f"{SUB['hindi']}%", "of submissions are in Hindi", f"None came in Kannada, even though Kannada uploads did well on our radar. {INTAKE['google']}% of intake artists found us through Google, so we reach people searching in English and Hindi.",
         stack([("Hindi", SUB["hindi"], "#FF4D8D"), ("English", SUB["english"], "#16111C"), ("Punjabi", SUB["punjabi"], "#6E6676"), ("Telugu, Tamil, Malayalam", SUB["south"], "#B0124E", "under 5%"), ("Other", SUB["other"], "#C9C1D2", "under 10%")])),
    ]
    side_b = f"""  <section class="wrap" id="b">
    <div class="sh"><h2>Side B</h2><span>What artists told us</span></div>
    <div class="col" style="max-width:none"><p class="cap" style="margin:10px 0 26px!important;max-width:680px">From our music submission form and our programme intake form. The samples are small, so read these as themes, not statistics.</p></div>
    <div class="rows">{"".join(f'<div class="row" id="{i}"><strong>{n}</strong><div><h3>{esc(h)}</h3><p>{esc(t)}</p></div><div>{viz_}</div></div>' for i, n, h, t, viz_ in srows)}</div>
  </section>"""

    def bet(i, h, lead, evid, chk, gz):
        g = gauge(*gz) if gz else ""
        return (f'<li class="bet" id="c{i}"><div class="bet-hd"><span class="bet-n">{i}</span><i></i><h3>{esc(h)}</h3></div>'
                f'<div class="bet-b"><div><p>{esc(lead)}</p><details><summary>The evidence</summary><ul>{"".join(f"<li>{x}</li>" for x in evid)}</ul></details></div>'
                f'<div class="slip"><small>How we will grade it, December 2027</small><p>{esc(chk)}</p>{g}</div></div></li>')
    side_c = f"""  <section class="wrap" id="c">
    <div class="sh"><h2>Side C</h2><span>Eight bets on 2027</span></div>
    <p class="cap" style="margin:10px 0 30px!important;max-width:680px">Each has a number we can check in December 2027. On the gauges, dark is today and the pink line is where we expect to be.</p>
    <ol class="ledger">{"".join(bet(i, *p) for i, p in enumerate(preds, 1))}</ol>
  </section>"""

    dos = [
        ("Singing in Telugu, Kannada or Malayalam?", 'Your language does well on YouTube and has little competition for Spotify playlist space. Pitch the few curators there are. <a href="/playlists/">Find curators by language</a>.'),
        ("Get your position clear before you pay for promotion", f'{INTAKE["paid_pr"]}% of intake artists had paid for PR or playlist pitching, mostly with small audiences. Our <a href="/guides/artist-branding-and-positioning-india/">branding and positioning guide</a> is free.'),
        ("Plan each release", 'With the typical upload getting fewer views, one well-planned release beats four rushed ones. Start with the <a href="/guides/12-week-release-plan-india/">12-week release plan</a>.'),
        ("Play Bangalore, and look at Delhi", 'Bangalore has the most listed gigs; Delhi has the most people searching for them. Browse <a href="/live/">upcoming concerts across India</a>.'),
        ("Price your own shows for the room", "Most shows cost under ₹1,000. A full small room beats an empty big one."),
        ("Get featured", 'Released music of your own? <a href="/submit/">Send it in</a>. Every featured artist is on <a href="/artists/">our artists page</a>.'),
    ]
    closing = f"""  <section class="wrap" id="do">
    <div class="sh"><h2>Liner notes</h2><span>What this means if you make music</span></div>
    <div class="dos5" style="margin-top:26px">{"".join(f"<div><h3>{esc(h)}</h3><p>{t}</p></div>" for h, t in dos)}</div>
  </section>"""

    side_a_open = """  <div class="wrap" id="a"><div class="sh"><h2>Side A</h2><span>What the data showed</span></div></div>"""

    body = f"""<div class="mag">
{cover}
{dek}
{letter}
{side_a_open}
{a1}
{a2}
{a3}
{a4}
{a5}
{side_b}
{side_c}
{closing}
  <div class="tail wrap"><div class="col">
<h2 id="method">How we got these numbers</h2>
<ul>
<li><b>Artists and genres:</b> a daily YouTube radar of new indie music uploads in nine languages (Hindi, English, Punjabi, Tamil, Telugu, Kannada, Malayalam, Marathi, Bengali), summarised monthly from {s['first']} 2026; music-only filtering and the language charts start in mid-August. The radar picks a fixed number of uploads per language a day with a cap per genre. The monthly lists rank the uploads with the most new views, so they favour the biggest new releases; we count each channel once.</li>
<li><b>Playlists:</b> independently run Indian indie playlists found through Spotify search since late October 2026; 1,000 followers is our bar for a real audience.</li>
<li><b>Search demand:</b> monthly Google searches in India from Semrush, checked on {SEARCH_DATE}. "At a 12-month high" means the latest month was the busiest of the past year.</li>
<li><b>Gigs:</b> upcoming shows from four Indian ticketing sites (Skillbox, District, BookMyShow and thumpN); prices use the cheapest ticket in each listing (thumpN does not list prices). Coverage of smaller towns improved during the year.</li>
<li><b>Artist forms:</b> shares from our "Submit your music" form and our programme intake form, {SUB['first']} to December 2026. Only percentages are shown; nothing identifies anyone.</li>
<li><b>Images:</b> the cover shows artwork from artists featured on Indie Music India; the breakout thumbnails link to each video on YouTube.</li>
<li><b>Industry events:</b> verified individually and linked where we wrote them up, like the <a href="/live/dgtl-india-2026/">DGTL India 2026 recap</a>.</li>
</ul>
<p>We will publish a scorecard in December 2027 grading each prediction against its number, right or wrong.</p>
<h2 id="faq">Questions people ask</h2>
{faq_html(faqs)}
  <div class="g-softcta">Want your own 2027 plan built on this kind of data? That is what <a href="/programme/">the programme</a> does: founder-led, one month to start, and it never takes a cut of your music.</div>
  <div class="g-updated">Data as of {asof}. Part of <a href="/answers/" style="color:var(--pink-text)">Answers</a> by Indie Music India.</div>
  </div></div>
</div>
"""
    ld = ld.replace('"dateModified": "2026-12-11"', f'"dateModified": "{gg["snapshot"]}"')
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
