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


CSS = """<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wdth,wght@12..96,75..100,600..800&display=swap" rel="stylesheet" />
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
/* ---- 2026 issue: magazine layout ---- */
.page{max-width:none!important;padding:0!important}
.mag{--cx:max(20px,calc((100vw - 1180px)/2));--ink:#241B2E;--cream:#FFF7EE;--pink:#FF4D8D;--violet:#8B5CF6;--mint:#1FCF9E;--yellow:#FFD23F;--orange:#FF9130;--d:'Bricolage Grotesque',var(--font-d),sans-serif}
.mag h1,.mag h2,.mag h3{font-family:var(--d)!important;letter-spacing:-.02em}
.mag a:focus-visible,.mag summary:focus-visible{outline:3px solid var(--violet);outline-offset:3px}
html{scroll-padding-top:80px}
.wrap{padding-left:var(--cx);padding-right:var(--cx)}
.cond{font-stretch:75%;font-variation-settings:"wdth" 75}

/* cover */
.cv{background:var(--pink);border-bottom:4px solid var(--ink);position:relative;overflow:hidden}
.cv-mast{display:grid;grid-template-columns:1fr auto 1fr;align-items:end;gap:16px;padding-top:22px;padding-bottom:12px;border-bottom:3px solid var(--ink)}
.cv-mast b{font-family:var(--d);font-weight:800;font-size:clamp(22px,3vw,34px);letter-spacing:-.03em;line-height:1;text-align:center}
.cv-mast span{font-size:13px;font-weight:600}
.cv-mast span:last-child{text-align:right}
.cv .crumb{margin:14px 0 0;font-size:13px;color:var(--ink)!important}.cv .crumb *{color:var(--ink)!important}.cv .crumb a{color:var(--ink)!important}
.cv-h{font-weight:800!important;font-size:clamp(58px,11.6vw,190px)!important;line-height:.84!important;letter-spacing:-.018em!important;margin:18px 0 0!important;max-width:12.5ch}
.cv-h em{font-style:normal;color:#fff!important;-webkit-text-stroke:0}
.cv-row{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:40px;align-items:end;margin-top:26px}
.cv-dek{font-size:clamp(18px,1.7vw,22px)!important;line-height:1.45!important;max-width:40ch;margin:0!important;font-weight:500}
.cv-by{font-size:13.5px!important;margin:12px 0 0!important}.cv-by a{font-weight:700;text-decoration:underline;text-underline-offset:3px}
.cv-sticker{justify-self:end;align-self:start;width:190px;aspect-ratio:1;border-radius:50%;background:var(--yellow);border:3px solid var(--ink);display:grid;place-content:center;text-align:center;transform:rotate(-9deg);box-shadow:6px 6px 0 var(--ink);text-decoration:none;color:var(--ink)}
.cv-sticker b{font-family:var(--d);font-weight:800;font-size:56px;line-height:.9;letter-spacing:-.04em;display:block}
.cv-sticker span{font-size:14px;font-weight:700;line-height:1.2;padding:0 26px}
.cv > .wrap{position:relative}
@media(min-width:981px){.cv-sticker{position:absolute;right:var(--cx);top:300px;width:250px!important}.cv-sticker b{font-size:74px!important}.cv-sticker span{font-size:16px!important}}
@media(min-width:981px) and (max-width:1220px){.cv-sticker{right:calc(var(--cx) + 14px)!important}}
.cv-lines{list-style:none;margin:34px 0 0!important;padding:0!important;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));border-top:3px solid var(--ink)}
.cv-lines li{margin:0!important;border-right:2px solid var(--ink)}
.cv-lines li:last-child{border-right:0}
.cv-lines a{display:block;padding:16px 18px 24px;text-decoration:none;color:var(--ink);height:100%}
.cv-lines li:first-child a{padding-left:0}
.cv-lines a:hover{background:rgba(255,255,255,.18)}
.cv-lines b{display:block;font-family:var(--d);font-weight:800;font-size:clamp(40px,4.6vw,66px);line-height:.9;letter-spacing:-.05em}
.cv-lines span{display:block;font-size:14.5px;line-height:1.35;margin-top:8px;font-weight:600;max-width:24ch}

/* contents + letter */
.toc{background:var(--ink);color:var(--cream)}
.toc ol{list-style:none;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));margin:0!important;padding:0!important}
.toc li{margin:0!important;border-left:1px solid rgba(255,247,238,.25)}
.toc li:first-child{border-left:0}
.toc a{display:block;padding:16px 18px;color:var(--cream)!important;text-decoration:none;font-size:14px;line-height:1.35}
.toc li:first-child a{padding-left:0}
.toc a span{color:#E9E2F2}
.toc a b{display:block;font-family:var(--d);font-weight:800;font-size:19px;color:var(--yellow);letter-spacing:-.01em}
.toc a:hover span{text-decoration:underline}
.letter{background:var(--cream);padding-top:64px;padding-bottom:64px;display:grid;grid-template-columns:minmax(0,4fr) minmax(0,8fr);gap:48px;border-bottom:3px solid var(--ink)}
.letter h2{font-weight:800!important;font-size:clamp(30px,3.4vw,44px)!important;line-height:1!important;margin:0!important}
.letter-body{columns:2 300px;column-gap:40px}
.letter-body p{font-size:17px!important;line-height:1.65!important;margin:0 0 14px!important;break-inside:avoid-column}
.letter-body p:first-child::first-letter{font-family:var(--d);font-weight:800;float:left;font-size:84px;line-height:.78;margin:6px 10px 0 0;color:var(--pink)}
.letter-sig{font-family:var(--d);font-weight:800;font-size:20px!important}

/* side openers */
.opener{padding-top:72px;padding-bottom:28px;display:grid;grid-template-columns:auto minmax(0,1fr);gap:28px;align-items:end;border-bottom:3px solid var(--ink)}
.op-side{font-family:var(--d);font-weight:800;font-size:clamp(110px,17vw,230px);line-height:.72;letter-spacing:-.06em;color:var(--pink)}
.opener h2{font-weight:800!important;font-size:clamp(36px,5.6vw,76px)!important;line-height:.92!important;letter-spacing:-.04em!important;margin:0 0 8px!important}
.opener p{font-size:17px!important;max-width:56ch;margin:0!important}
.opener small{display:block;font-weight:700;font-size:14px;margin-bottom:10px}

/* stories */
.st{padding-top:64px;padding-bottom:72px;border-bottom:3px solid var(--ink)}
.st-k{font-weight:700;font-size:14px;margin:0 0 12px!important;display:flex;gap:10px;align-items:center}
.st-k i{font-style:normal;display:inline-block;background:var(--ink);color:var(--cream);border-radius:4px;padding:2px 8px;font-size:12.5px}
.st h3{font-weight:800!important;font-size:clamp(34px,4.6vw,62px)!important;line-height:.95!important;letter-spacing:-.04em!important;margin:0 0 18px!important;max-width:16ch}
.st p{font-size:17px!important;line-height:1.62!important;max-width:58ch;margin:0 0 14px!important}
.mag > .opener{background:var(--cream)}
.st a{color:var(--pink-text,#C2185B);font-weight:700}
.st .note{font-size:13px!important;color:#5d5268!important;margin-top:14px!important}
.two{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:56px;align-items:start}

/* A1 dark: lollipops */
.st-dark{background:var(--ink)}
.st-dark h3,.st-dark p,.st-dark .st-k{color:var(--cream)!important}
.st-dark .st-k i{background:var(--yellow);color:var(--ink)}
.st-dark .note{color:#bdb3c9!important}
.st-dark a{color:var(--yellow)}
.split{margin:26px 0 0;max-width:460px}
.split-row{display:grid;grid-template-columns:110px 1fr 52px;gap:12px;align-items:center;margin:8px 0;color:var(--cream);font-size:14px;font-weight:600}
.split-row s{display:block;height:22px;border-radius:0 4px 4px 0;text-decoration:none}
.split-row b{font-family:var(--d);font-size:22px;text-align:right}
.lolli{list-style:none;margin:6px 0 0!important;padding:0!important}
.lolli li{display:grid;grid-template-columns:92px 1fr 62px;align-items:center;gap:12px;margin:0!important;padding:9px 0;border-bottom:1px solid rgba(255,247,238,.14);color:var(--cream);font-size:15px;font-weight:600}
.lolli .ln{position:relative;height:22px}
.lolli .ln::before{content:"";position:absolute;left:0;right:calc(100% - var(--x));top:10px;height:2px;background:#6f6480}
.lolli .ln::after{content:"";position:absolute;left:calc(var(--x) - 9px);top:2px;width:18px;height:18px;border-radius:50%;background:#9b90a8;border:2px solid var(--ink)}
.lolli li.hi{color:var(--pink)}
.lolli li.hi .ln::before{background:var(--pink)}
.lolli li.hi .ln::after{background:var(--pink)}
.lolli b{text-align:right;font-variant-numeric:tabular-nums}
.lolli-cap{display:flex;gap:18px;flex-wrap:wrap;font-size:13px;color:#d9d0e4;margin-bottom:6px}
.lolli-cap i{display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:6px;vertical-align:-1px}

/* A2 waffles */
.st-folk{background:var(--cream)}
.waffles{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:28px 24px;margin-top:34px}
.waf{margin:0}
.waf-g{display:grid;grid-template-columns:repeat(10,1fr);gap:3px;aspect-ratio:1;max-width:220px}
.waf-g i{border-radius:2px;background:#E8E1EE}
.waf-g i.on{background:var(--mint)}
.waf.hindi .waf-g i.on{background:var(--ink)}
.waf figcaption{display:flex;justify-content:space-between;align-items:baseline;max-width:220px;margin-top:10px;font-weight:700;font-size:15px}
.waf figcaption b{font-family:var(--d);font-size:30px;letter-spacing:-.03em}
.waf.hindi figcaption b{color:var(--pink-text,#C2185B)}

/* A3 cities as type */
.st-gigs{background:var(--yellow)}
.st-gigs a{color:var(--ink)!important;text-decoration:underline}
.cities{list-style:none;margin:0!important;padding:0!important}
.cities li{display:flex;align-items:baseline;justify-content:space-between;gap:16px;margin:0!important;border-bottom:2px solid var(--ink);padding:4px 0 2px}
.cities li span{font-family:var(--d);font-weight:800;letter-spacing:-.045em;line-height:.95;font-size:calc(20px + var(--w) * clamp(26px,7.4vw,98px))}
.cities li b{font-family:var(--d);font-size:clamp(18px,2vw,26px);font-weight:800;font-variant-numeric:tabular-nums}
.months6{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:6px;margin-top:22px;max-width:520px}
.months6 div{border:2px solid var(--ink);border-radius:6px;padding:8px 2px;text-align:center;font-size:11.5px;overflow-wrap:anywhere;line-height:1.25;background:#fff;font-weight:600}
.months6 div.on{background:var(--ink);color:var(--yellow)}
.months6 b{display:block;font-size:13px}

/* A4 ticket */
.st-ticket{background:#FFE1EC}
.ticket{display:grid;grid-template-columns:minmax(0,1fr) 170px;margin-top:30px;max-width:860px;filter:drop-shadow(8px 8px 0 var(--ink))}
.tk-main,.tk-stub{background:var(--cream);border:3px solid var(--ink)}
.tk-main{border-right:3px dashed var(--ink);border-radius:18px 0 0 18px;padding:26px 30px;position:relative}
.tk-stub{border-left:0;border-radius:0 18px 18px 0;display:grid;place-content:center;text-align:center;padding:16px;font-weight:700;font-size:14px}
.tk-stub b{display:block;font-family:var(--d);font-size:44px;line-height:1;letter-spacing:-.04em;color:var(--pink-text,#C2185B)}
.tk-main small{font-weight:700;font-size:13px;display:block}
.tk-main strong{display:block;font-family:var(--d);font-weight:800;font-size:clamp(76px,12vw,150px);line-height:.85;letter-spacing:-.06em;margin:8px 0 6px}
.tk-main p{margin:0!important;font-size:16px!important;font-weight:600}
.bands{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-top:34px;max-width:860px}
.band4{border:2px solid var(--ink);border-radius:10px;padding:14px;background:#fff;position:relative;overflow:hidden}
.band4 s{position:absolute;left:0;right:0;bottom:0;height:var(--h);background:var(--c);text-decoration:none}
.band4 b,.band4 span{position:relative;display:block}
.band4 b{font-family:var(--d);font-size:34px;line-height:1;letter-spacing:-.03em}
.band4 span{font-size:13.5px;font-weight:700;margin-top:4px}
.band4{min-height:150px}

/* A5 versus */
.st-vs{background:#fff}
.vs2{display:grid;grid-template-columns:minmax(0,1fr) 64px minmax(0,1fr);margin-top:30px;border:3px solid var(--ink);border-radius:14px;overflow:hidden}
.vs2 > div{padding:26px 28px}
.vs-yt{background:#D2F6EC}.vs-sp{background:#EDE4FF}
.vs-mid{background:var(--ink);color:var(--yellow);display:grid;place-content:center;font-family:var(--d);font-weight:800;font-size:22px}
.vs2 h4{font-family:var(--d);font-weight:800;font-size:22px;margin:0 0 14px;letter-spacing:-.02em}
.vs-big{display:flex;gap:28px;flex-wrap:wrap}
.vs-big div b{display:block;font-family:var(--d);font-weight:800;font-size:clamp(44px,5vw,64px);line-height:.9;letter-spacing:-.05em}
.vs-big div span{font-size:13.5px;font-weight:600}
.vs-sp .bx-row{grid-template-columns:minmax(0,1.2fr) minmax(0,1fr) 70px}
.vs-sp .bx-name{white-space:normal;line-height:1.2}
.vs-sp .bx-val{white-space:nowrap}
.vs2 p{font-size:15px!important;margin:16px 0 0!important}

/* side B bento */
.st-b{background:#EDE4FF}
.bento{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:16px;margin-top:8px}
.tl{border:3px solid var(--ink);border-radius:14px;padding:22px 22px 20px;background:#fff;box-shadow:5px 5px 0 var(--ink)}
.tl h3{font-size:clamp(20px,1.9vw,24px)!important;line-height:1.12!important;margin:0 0 10px!important;max-width:none!important;letter-spacing:-.02em!important}
.tl .n{font-family:var(--d);font-weight:800;font-size:clamp(64px,7vw,104px);line-height:.85;letter-spacing:-.06em;display:block;margin-bottom:10px}
.tl p{font-size:15px!important;line-height:1.5!important}
.tl-1{grid-column:span 4;grid-row:span 2;background:var(--pink)}
.tl-1 .n{font-size:clamp(110px,15vw,210px)}
.tl-2{grid-column:span 2;background:var(--ink)}.tl-2 h3,.tl-2 p,.tl-2 .n{color:var(--cream)!important}
.tl-3{grid-column:span 2;background:var(--yellow)}
.tl-4{grid-column:span 3}
.tl-5{grid-column:span 3;background:#D2F6EC}
.tl-6{grid-column:span 6;background:var(--cream);display:grid;grid-template-columns:minmax(0,4fr) minmax(0,8fr);gap:28px;align-items:center}
.rank{list-style:none;margin:16px 0 0!important;padding:0!important;counter-reset:r}
.rank li{display:grid;grid-template-columns:1fr auto;gap:12px;padding:9px 0;border-top:2px solid var(--ink);font-size:17px;font-weight:700;margin:0!important}
.rank li b{font-family:var(--d);font-size:22px}
.tl .bx-name{color:var(--ink)}
.tl-2 .stk{margin-top:6px}
.tl-2 .leg{color:var(--cream)}
.dots20{display:grid;grid-template-columns:repeat(20,1fr);gap:3px;margin-top:6px}
.dots20 i{display:block;aspect-ratio:1;border-radius:50%;background:#E6E0EC}
.dots20 i.on{background:var(--violet)}

/* side C ledger */
.st-c{background:var(--ink);padding-bottom:40px}
.st-c .opener{border-color:var(--cream)}
.st-c .opener h2,.st-c .opener p,.st-c .opener small{color:var(--cream)!important}
.st-c .op-side{color:var(--yellow)}
.ledger{list-style:none;margin:0!important;padding:0!important}
.bet{display:grid;grid-template-columns:120px minmax(0,6fr) minmax(0,5fr);gap:32px;padding:34px 0;border-bottom:1px solid rgba(255,247,238,.25);margin:0!important;color:var(--cream)}
.bet-n{font-family:var(--d);font-weight:800;font-size:96px;line-height:.8;letter-spacing:-.06em;color:transparent;-webkit-text-stroke:2px var(--cream)}
.bet:nth-child(4n+1) .bet-n{-webkit-text-stroke-color:var(--pink)}
.bet:nth-child(4n+2) .bet-n{-webkit-text-stroke-color:var(--yellow)}
.bet:nth-child(4n+3) .bet-n{-webkit-text-stroke-color:var(--mint)}
.bet:nth-child(4n+4) .bet-n{-webkit-text-stroke-color:#B79CFF}
.bet h3{color:var(--cream)!important;font-weight:800!important;font-size:clamp(24px,2.6vw,34px)!important;line-height:1.05!important;margin:0 0 10px!important;letter-spacing:-.03em!important}
.bet p{color:#E9E2F2!important;font-size:16px!important;line-height:1.55!important;margin:0 0 6px!important}
.bet details{margin-top:8px;font-size:15px;color:#E9E2F2}
.bet summary{cursor:pointer;font-weight:700;color:var(--yellow);min-height:40px;display:flex;align-items:center}
.bet ul{margin:4px 0 0 18px!important;padding:0}
.bet li{margin-bottom:8px;line-height:1.5}
.bet a{color:var(--yellow)}
.slip{background:var(--cream);color:var(--ink);border-radius:10px;padding:18px 20px;align-self:start;position:relative}
.slip::before{content:"";position:absolute;left:12px;right:12px;top:-6px;height:12px;background:radial-gradient(circle at 6px 0,transparent 6px,var(--cream) 6.5px) 0 0/14px 12px repeat-x}
.slip small{display:block;font-weight:800;font-size:13px;color:var(--pink-text,#C2185B);margin-bottom:6px}
.slip p{color:var(--ink)!important;font-size:15px!important;margin:0!important;line-height:1.5!important}
.slip .gauge{margin:14px 0 0}
.slip .g-labels{color:var(--ink)}

/* closing */
.st-do{background:var(--yellow)}
.dos5{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:0 40px;margin-top:10px}
.dos5 div{border-top:3px solid var(--ink);padding:16px 0 22px}
.do-h{font-weight:800!important;font-size:clamp(34px,4.6vw,62px)!important;line-height:.95!important;letter-spacing:-.04em!important;margin:0 0 18px!important;max-width:16ch}
.dos5 h3{font-family:var(--d);font-weight:800;font-size:22px;letter-spacing:-.02em;margin:0 0 6px;line-height:1.1}
.dos5 p{font-size:16px!important;line-height:1.55!important;margin:0!important}
.dos5 a{color:var(--ink)!important;text-decoration:underline;font-weight:700}
.tail{padding-top:56px;padding-bottom:40px;max-width:820px;margin:0 auto}
.tail h2{line-height:1.1!important;font-weight:800!important;font-size:28px!important;margin:30px 0 10px!important}
.tail ul{margin:0 0 14px 20px;font-size:15px;line-height:1.6}
.tail h3{font-size:17px;margin:18px 0 6px}
.tail p{font-size:15.5px;line-height:1.6}
.tail a{color:var(--pink-text,#C2185B);font-weight:700}

@media(max-width:980px){
  .two,.letter{grid-template-columns:1fr;gap:26px}
  .cv-lines{grid-template-columns:repeat(2,minmax(0,1fr))}
  .cv-lines li:nth-child(2){border-right:0}
  .cv-lines li:nth-child(-n+2){border-bottom:2px solid var(--ink)}
  .cv-lines li:nth-child(3) a{padding-left:0}
  .toc ol{grid-template-columns:repeat(2,minmax(0,1fr))}
  .toc li:nth-child(3){border-left:0}.toc li:nth-child(3) a{padding-left:0}
  .waffles{grid-template-columns:repeat(4,minmax(0,1fr));gap:20px 14px}
  .bento{grid-template-columns:repeat(2,minmax(0,1fr))}
  .tl-1,.tl-6{grid-column:span 2;grid-row:auto}
  .tl-2,.tl-3,.tl-4,.tl-5{grid-column:span 1}
  .tl-6{grid-template-columns:1fr;gap:10px}
  .bet{grid-template-columns:72px minmax(0,1fr);gap:18px}
  .bet-n{font-size:64px}
  .slip{grid-column:2}
}
@media(max-width:640px){
  .cv-mast{grid-template-columns:1fr;gap:4px;text-align:left}
  .cv-mast b,.cv-mast span:last-child{text-align:left}
  .cv-row{grid-template-columns:1fr;gap:20px}
  .cv-sticker{justify-self:start;width:150px;transform:rotate(-6deg)}
  .cv-sticker b{font-size:44px}.cv-sticker span{font-size:12.5px;padding:0 18px}
  .cv-lines a{padding:14px 12px 18px}
  .opener{grid-template-columns:1fr;gap:6px;padding-top:52px}
  .op-side{font-size:96px}
  .st{padding-top:48px;padding-bottom:52px}
  .waffles{grid-template-columns:repeat(2,minmax(0,1fr))}
  .ticket{grid-template-columns:1fr;filter:drop-shadow(5px 5px 0 var(--ink))}
  .tk-main{border-right:3px solid var(--ink);border-bottom:3px dashed var(--ink);border-radius:18px 18px 0 0}
  .tk-stub{border-left:3px solid var(--ink);border-top:0;border-radius:0 0 18px 18px}
  .bands{grid-template-columns:repeat(2,minmax(0,1fr))}
  .vs2{grid-template-columns:1fr}
  .vs-mid{padding:8px!important}
  .bento{grid-template-columns:1fr}
  .tl-1,.tl-2,.tl-3,.tl-4,.tl-5,.tl-6{grid-column:auto}
  .bet{grid-template-columns:1fr;gap:10px}
  .slip{grid-column:auto}
  .lolli li{grid-template-columns:80px 1fr 52px;gap:8px}
  .months6{grid-template-columns:repeat(3,minmax(0,1fr))}
  .cities li span{font-size:calc(18px + var(--w) * 46px)}
}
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

    # ---- cover ----
    cover_lines = [
        ("#a1", f"{fa['pct']}%", "of the year's biggest new uploads came from South Indian searches"),
        ("#a4", f"₹{ev['median']:,}", "the median price of a gig ticket"),
        ("#b", f"{INTAKE['heard']}%", "of artists say getting heard is the hard part"),
        ("#a3", f"{s['blr_months']} of {s['n_months']}", "months, Bangalore listed the most gigs"),
    ]
    cover = f"""  <section class="cv">
    <div class="wrap">
      <div class="cv-mast"><span>Indie Music India</span><b>The 2026 Issue</b><span>Data as of {asof}</span></div>
      <div class="crumb"><a href="/">Home</a> › <a href="/answers/">Answers</a> › What we learned in 2026</div>
      <h1 class="cv-h cond">What we learned about Indian indie music in <em>2026</em></h1>
      <div class="cv-row">
        <div>
          <p class="cv-dek">What our trackers saw in the second half of the year, what artists told us when they asked for help, and eight bets on 2027 that we will grade next December.</p>
          <p class="cv-by">By <a href="/about/">Siby John</a>, ex-YouTube India music marketing.</p>
        </div>
        <a class="cv-sticker" href="#c"><b>8 bets</b><span>on 2027, graded next December</span></a>
      </div>
      <ol class="cv-lines">{"".join(f'<li><a href="{h}"><b>{n}</b><span>{esc(t)}</span></a></li>' for h, n, t in cover_lines)}</ol>
    </div>
  </section>"""

    toc = """  <div class="toc wrap" role="navigation" aria-label="In this issue"><ol>
    <li><a href="#a"><b>Side A</b><span>What the data showed: five stories</span></a></li>
    <li><a href="#b"><b>Side B</b><span>What artists told us</span></a></li>
    <li><a href="#c"><b>Side C</b><span>Eight bets on 2027</span></a></li>
    <li><a href="#do"><b>Liner notes</b><span>What to do with all this</span></a></li>
  </ol></div>"""

    letter = f"""  <section class="letter wrap">
    <h2>Why we wrote this down</h2>
    <div class="letter-body">
      <p>Every day this year, Indie Music India watched new music go up on YouTube in nine languages, logged Spotify playlists run by independent curators, and pulled gig listings from four ticketing sites. Artists also wrote in, through a form to get featured and a longer one asking for help with their careers.</p>
      <p>Put together, that is a useful picture of the scene from the ground. Not the charts, not the festivals everyone already talks about, but the uploads, rooms and problems most artists actually live with.</p>
      <p>So here is what it showed us. Some of it is small samples, and we say so where it matters. Then come eight predictions for 2027, each with a number we can check. Next December we grade them in public.</p>
      <p class="letter-sig">Siby John</p>
    </div>
  </section>"""

    # ---- A1: lollipops ----
    vmax = max(v for _, v in views_rows)
    lolli = "".join(f'<li class="{"hi" if l in SOUTH else ""}"><span>{esc(l)}</span><span class="ln" style="--x:{round(100 * v / vmax)}%"></span><b>{v:,}</b></li>' for l, v in views_rows)
    a1 = f"""  <section class="st st-dark wrap" id="a1"><div class="two">
    <div>
      <p class="st-k"><i>A1</i>Who broke through</p>
      <h3>South Indian searches surfaced the big new uploads</h3>
      <p>Channels from our Telugu, Malayalam, Kannada and Tamil searches took {fa['pct']}% of the top spots on our monthly lists of the biggest new uploads. Those are four of the nine languages we search, so an even split would be about 44%.</p>
      <p>The names included Malayalam artists Aksomaniac and Dabzee, Telugu folk channels like Radha Folks and Jaanu Folks, and Kannada folk singers like Balu Belagundi and Gaibu Gani. English-language rap showed up too: Rare.78 in August and November, Krish Rao in November.</p>
      <div class="split" role="img" aria-label="South Indian searches: {fa['pct']}% of top spots against 44% expected">
        <div class="split-row"><span>Expected</span><s style="width:{44}%;background:#6f6480"></s><b>44%</b></div>
        <div class="split-row"><span>Actual</span><s style="width:{fa['pct']}%;background:var(--pink)"></s><b>{fa['pct']}%</b></div>
      </div>
    </div>
    <figure style="margin:0">
      <figcaption class="lolli-cap"><span style="color:#fff;font-weight:700;width:100%">Typical views per upload, by language</span><span><i style="background:var(--pink)"></i>South Indian languages</span><span><i style="background:#9b90a8"></i>Other languages</span></figcaption>
      <ul class="lolli">{lolli}</ul>
      <p class="note">Median views per music upload on our radar since mid-August. Some top channels are labels or networks rather than single artists, so read this as a lean, not proof.</p>
    </figure>
  </div></section>"""

    # ---- A2: waffles ----
    def waffle(l, v):
        cells = "".join(f'<i class="{"on" if i < v else ""}"></i>' for i in range(100))
        return f'<figure class="waf{" hindi" if l == "Hindi" else ""}"><div class="waf-g" role="img" aria-label="{esc(l)}: {v}% folk or acoustic">{cells}</div><figcaption><span>{esc(l)}</span><b>{v}%</b></figcaption></figure>'
    a2 = f"""  <section class="st st-folk wrap" id="a2">
    <p class="st-k"><i>A2</i>The sound of the regions</p>
    <div class="two">
      <h3>Outside Hindi, folk is everywhere</h3>
      <div>
        <p>Of the uploads our radar picked, {L['Hindi']['folk']}% of Hindi ones were folk or acoustic. In every regional language it was {folk_lo} to {folk_hi}%. Some of that folk lands under hip hop in our tagging, which tells you how close the two have become.</p>
        <p class="note">The radar caps each genre's share of picks per language, so compare languages, not absolute shares. Each square is 1%.</p>
      </div>
    </div>
    <div class="waffles">{"".join(waffle(l, v) for l, v in folk_rows)}</div>
    <details class="more"><summary>See the genre mix across all languages</summary>{bars(genre_rows, lambda v: f"{v:.0f}%", "of uploads")}<p class="bx-note">"Untagged indie" is what the tagger uses when nothing else matches.</p></details>
  </section>"""

    # ---- A3: cities as type ----
    cmax = max(v for _, v in city_rows)
    cities = "".join(f'<li><span style="--w:{v / cmax:.2f}">{esc(c)}</span><b>{v}%</b></li>' for c, v in city_rows)
    a3 = f"""  <section class="st st-gigs wrap" id="a3"><div class="two">
    <div>
      <p class="st-k"><i>A3</i>Where the gigs are</p>
      <h3>Bangalore listed the most gigs, again and again</h3>
      <p>Bangalore topped our gig listings in {s['blr_months']} of the {s['n_months']} full months we tracked and holds {blr_share}% of the upcoming shows in our latest snapshot. The lead depends on the ticketing site, so read the order, not the exact shares.</p>
      <div class="months6" role="img" aria-label="City with the most listings each month">{"".join(f'<div class="{"on" if c == "Bangalore" else ""}"><b>{m}</b>{esc(c)}</div>' for m, c in leader_months)}</div>
      <p class="note">Top city per month, June to November. Browse <a href="/venues/">concerts by city</a>.</p>
    </div>
    <figure style="margin:0" aria-label="Share of upcoming shows by city">
      <ul class="cities">{cities}</ul>
      <p class="note">Share of upcoming shows, ticketing listings on {asof}, suburbs counted in their city. Type size follows the share.</p>
    </figure>
  </div></section>"""

    # ---- A4: ticket ----
    bands = [("₹499 or less", share(b[0], bt), "#FFB3CF"), ("₹500 to ₹999", share(b[1], bt), "#FF4D8D"),
             ("₹1,000 to ₹1,999", share(b[2], bt), "#C2185B"), ("₹2,000+", share(b[3], bt), "#6E0F37")]
    bmax = max(v for _, v, _ in bands)
    a4 = f"""  <section class="st st-ticket wrap" id="a4">
    <p class="st-k"><i>A4</i>The price of a night out</p>
    <h3>Most gigs cost less than ₹1,000</h3>
    <p>Festivals are the premium layer. The scene runs on small rooms at small prices: {ev['u499']}% of listings start at ₹499 or less.</p>
    <div class="ticket" role="img" aria-label="Median ticket ₹{ev['median']:,}; {ev['u999']}% of gigs under ₹1,000">
      <div class="tk-main"><small>Admit one: the median gig in India, 2026</small><strong>₹{ev['median']:,}</strong><p>Cheapest ticket in each listing, across Skillbox, District and BookMyShow.</p></div>
      <div class="tk-stub"><b>{ev['u999']}%</b>under ₹1,000</div>
    </div>
    <div class="bands">{"".join(f'<div class="band4" style="--h:{round(55 * v / bmax)}%;--c:{c}"><s></s><b>{v}%</b><span>{esc(l)}</span></div>' for l, v, c in bands)}</div>
    <p class="note">Share of priced listings in each band. thumpN does not list prices.</p>
  </section>"""

    # ---- A5: versus ----
    a5 = f"""  <section class="st st-vs wrap" id="a5">
    <p class="st-k"><i>A5</i>The blind spot</p>
    <h3>YouTube loves South Indian indie. Spotify curators barely know it</h3>
    <div class="vs2">
      <div class="vs-yt"><h4>On YouTube</h4>
        <div class="vs-big"><div><b>{r['south_median']:,}</b><span>typical views, South Indian uploads</span></div><div><b>{r['hp_median']:,}</b><span>typical views, Hindi and Punjabi</span></div></div>
        <p>Telugu alone had {ch_more}% more different channels on our radar than Hindi.</p></div>
      <div class="vs-mid" aria-hidden="true">vs</div>
      <div class="vs-sp"><h4>On Spotify</h4>
        {hbars(pl_rows, fmt=lambda v: "under 5%" if v < 5 else f"{v:.0f}%", hi={"Telugu, Kannada, Malayalam"}, base_color=VIOLET, top=100)}
        <p>Share of the Indian indie playlists with 1,000+ followers we found, by language. Kannada has none.</p></div>
    </div>
    <p class="note">A playlist can carry more than one language tag, so shares do not add to 100%. See the <a href="/playlists/">full playlist list</a>.</p>
  </section>"""

    # ---- Side B: bento ----
    rank = "".join(f'<li><span>{esc(n)}</span><b>{v}%</b></li>' for n, v in challenge_rows[1:])
    dots20 = "".join(f'<i class="{"on" if i < SUB["indiepop"] else ""}"></i>' for i in range(100))
    side_b = f"""  <section class="st st-b wrap" id="b">
    <div class="opener" style="padding-top:0;margin-bottom:28px"><span class="op-side" aria-hidden="true">B</span><div><small>Side B</small><h2>What artists told us</h2><p>From our music submission form and our programme intake form. The samples are small, so read these as themes, not statistics.</p></div></div>
    <div class="bento">
      <div class="tl tl-1" id="b1"><span class="n">{INTAKE['heard']}%</span><h3>say getting heard is their biggest problem</h3><p>Next on the list, from artists who asked us for help:</p><ol class="rank">{rank}</ol></div>
      <div class="tl tl-2" id="b2"><span class="n">{INTAKE['earn_zero']}%</span><h3>earn nothing from music yet</h3><p>Every one of them wants a full-time career. Another {INTAKE['earn_u10k']}% earn under ₹10,000 a month; {INTAKE['earn_other']}% earn more or prefer not to say.</p></div>
      <div class="tl tl-3"><span class="n">{INTAKE['small_audience']}%</span><h3>are starting out or under 1,000 monthly listeners</h3></div>
      <div class="tl tl-4" id="b3"><h3>{INTAKE['paid_pr']}% have paid for PR or playlist pitching, mostly with small audiences</h3>{hbars(paid_rows, fmt=pc, hi={"PR or playlist pitching", "Paid ads"}, base_color=VIOLET, top=100)}<p class="note">Pink: promotion spend. {INTAKE['budget_u15k']}% can put under ₹15,000 a month into their music.</p></div>
      <div class="tl tl-5" id="b4"><h3>{SUB['indiepop']}% call themselves indie pop</h3><div class="dots20" role="img" aria-label="{SUB['indiepop']}% of submissions">{dots20}</div><p class="note" style="margin-top:8px!important">Each dot is 1% of submissions.</p><p>{SUB['blend']}% of bios describe a blend or fusion. When many artists sound the same on paper, a clear one-line position stands out.</p></div>
      <div class="tl tl-6" id="b5"><div><span class="n" style="font-size:clamp(56px,6vw,88px)">{SUB['hindi']}%</span><h3>of submissions are in Hindi</h3></div><div>{stack([("Hindi", SUB["hindi"], "#FF4D8D"), ("English", SUB["english"], "#7C3AED"), ("Punjabi", SUB["punjabi"], "#FF9130"), ("Telugu, Tamil, Malayalam", SUB["south"], "#1FCF9E", "under 5%"), ("Other", SUB["other"], "#C9C1D2", "under 10%")])}<p style="margin-top:12px!important">None came in Kannada, even though Kannada uploads did well on our radar. {INTAKE['google']}% of intake artists found us through Google, so we reach people searching in English and Hindi, and need to do better for everyone else.</p></div></div>
    </div>
  </section>"""

    # ---- Side C: ledger ----
    def bet(i, h, lead, evid, chk, gz):
        g = gauge(*gz) if gz else ""
        return (f'<li class="bet" id="c{i}"><span class="bet-n" aria-hidden="true">{i}</span>'
                f'<div><h3>{esc(h)}</h3><p>{esc(lead)}</p><details><summary>The evidence</summary><ul>{"".join(f"<li>{x}</li>" for x in evid)}</ul></details></div>'
                f'<div class="slip"><small>How we will grade it, December 2027</small><p>{esc(chk)}</p>{g}</div></li>')
    side_c = f"""  <section class="st st-c wrap" id="c">
    <div class="opener" style="padding-top:0;margin-bottom:8px"><span class="op-side" aria-hidden="true">C</span><div><small>Side C</small><h2>Eight bets on 2027</h2><p>Each one has a number we can check. Where there is a gauge, purple is today and the pink line is where we expect to be.</p></div></div>
    <ol class="ledger">{"".join(bet(i, *p) for i, p in enumerate(preds, 1))}</ol>
  </section>"""

    dos = [
        ("Singing in Telugu, Kannada or Malayalam?", 'Your language does well on YouTube and has little competition for Spotify playlist space. Pitch the few curators there are. <a href="/playlists/">Find curators by language</a>.'),
        ("Get your position clear before you pay for promotion", f'{INTAKE["paid_pr"]}% of intake artists had paid for PR or playlist pitching, mostly with small audiences. Our <a href="/guides/artist-branding-and-positioning-india/">branding and positioning guide</a> is free.'),
        ("Plan each release", 'With the typical upload getting fewer views, one well-planned release beats four rushed ones. Start with the <a href="/guides/12-week-release-plan-india/">12-week release plan</a>.'),
        ("Play Bangalore, and look at Delhi", 'Bangalore has the most listed gigs; Delhi has the most people searching for them. Browse <a href="/live/">upcoming concerts across India</a>.'),
        ("Price your own shows for the room", "Most shows cost under ₹1,000. A full small room beats an empty big one."),
    ]
    closing = f"""  <section class="st st-do wrap" id="do">
    <p class="st-k"><i>Liner notes</i></p>
    <h2 class="do-h">What this means if you make music</h2>
    <div class="dos5">{"".join(f"<div><h3>{esc(h)}</h3><p>{t}</p></div>" for h, t in dos)}</div>
  </section>"""

    side_a_open = """  <div class="opener wrap" id="a"><span class="op-side" aria-hidden="true">A</span><div><small>Side A</small><h2>What the data showed</h2><p>Five stories from our trackers: a daily YouTube radar in nine languages, a Spotify playlist tracker, and gig listings from four ticketing sites.</p></div></div>"""

    body = f"""<div class="mag">
{cover}
{toc}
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
  <div class="tail wrap">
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
  <div class="g-updated">Data as of {asof}. Part of <a href="/answers/" style="color:var(--pink-text)">Answers</a> by Indie Music India.</div>
  </div>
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
