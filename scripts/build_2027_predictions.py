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

# Aggregates from the two private Google Forms, counted on 11 Dec 2026. Only
# counts are published here; no names, contacts or free-text answers.
# Submit-your-music form (88 rows, Aug-Dec 2026):
PEOPLE = 97  # distinct emails across both forms (2 people filled in both)
SUB = {"n": 88, "first": "August", "aug": 9, "nov": 26, "hindi": 54, "english": 12, "punjabi": 11,
       "south": 3, "indiepop": 41, "hiphop": 14, "folk": 2, "spotify": 72, "bios": 78, "blend": 21,
       "songwriter": 26, "producer": 22}
# Programme intake form (17 rows; 14 answered the full deep-dive):
INTAKE = {"n": 17, "deep": 14, "heard": 13, "live": 8, "brand": 8, "money": 8, "consistent": 7, "next": 5,
          "fulltime_goal": 14, "earn_zero": 8, "earn_u10k": 4, "small_audience": 12, "paid_dist": 10,
          "paid_pr": 6, "paid_ads": 6, "paid_art": 7, "paid_video": 5, "budget_u15k": 8, "budget_unsure": 4,
          "google": 10, "right_now": 12, "age_18_34": 11, "women": 2, "selftaught": 7, "fulltime_now": 7}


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
    return {"sites": out, "priced": len(prices), "median": int(S.median(prices)),
            "u499": round(100 * sum(p <= 499 for p in prices) / len(prices)),
            "u999": round(100 * sum(p <= 999 for p in prices) / len(prices))}


def pl_growth():
    log = load("playlist_insights_log.json")
    a, b = log[0], log[-1]
    return {"days": len(log), "from": a["date"],
            "delta": {l: b["language_counts"].get(l, 0) - a["language_counts"].get(l, 0) for l in b["language_counts"]}}


def bars(rows, fmt, unit_label):
    top = max(v for _, v in rows)
    out = []
    for name, v in rows:
        w = max(2, round(100 * v / top))
        out.append(f'<div class="bx-row" title="{esc(name)}: {fmt(v)} {unit_label}"><span class="bx-name">{esc(name)}</span>'
                   f'<span class="bx-track"><span class="bx-bar" style="width:{w}%"></span></span><span class="bx-val">{fmt(v)}</span></div>')
    return '<div class="bx">' + "".join(out) + "</div>"


CSS = """<style>
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,160px),1fr));gap:10px;margin:22px 0}
.tile{border:1px solid var(--border);border-radius:14px;padding:14px 16px;background:var(--surface)}
.tile b{display:block;font-size:28px;font-weight:800;letter-spacing:-.5px;line-height:1.1;color:var(--text)}
.tile span{font-size:13px;color:var(--muted);line-height:1.4;display:block;margin-top:4px}
.bx{margin:10px 0 6px;display:grid;gap:6px}
.bx-row{display:grid;grid-template-columns:minmax(110px,150px) 1fr 52px;align-items:center;gap:10px;font-size:14px;min-height:28px}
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
.pred .ev-h{font-size:12px!important;font-weight:800;letter-spacing:.6px;text-transform:uppercase;color:var(--muted)!important;margin:4px 0 6px!important}
.pred ul.ev{margin:0 0 12px 18px!important;font-size:15px!important}
.pred ul.ev li{margin-bottom:6px}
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
    n_ch = channels_since()
    aug_med = load("monthly-digest.json")["2026-08"]["median_views"]
    pretty = lambda d: f"{int(d[8:])} {MONTHS[d[5:7]]} {d[:4]}"
    num = lambda v: f"{v:,}"
    pct = lambda v: f"{v:.0f}%"
    L = r["lang"]
    q = lambda k: f"{SEARCH[k][0]:,}"
    pl = load("playlist_insights.json")["playlists"]
    big = [p for p in pl if (p.get("followers") or 0) >= 1000]
    sw = Counter(l for p in big for l in p["languages"])
    tkm = {"Telugu", "Kannada", "Malayalam"}
    tkm_all = sum(1 for p in pl if tkm & set(p["languages"]))
    tkm_big = sum(1 for p in big if tkm & set(p["languages"]))
    tkm_share = round(100 * tkm_big / len(big), 1)
    untagged = sum(1 for p in big if not p["languages"])
    mk = list(r["month"]); mf, ml = r["month"][mk[0]], r["month"][mk[-1]]
    mname = lambda k: MONTHS[k[-2:]]
    regional = ("Bengali", "Tamil", "Punjabi", "Telugu", "Kannada", "Malayalam", "Marathi")
    folk_lo, folk_hi = min(L[l]["folk"] for l in regional), max(L[l]["folk"] for l in regional)
    south_folk = sum(SEARCH[k][0] for k in SEARCH if k.endswith("folk songs"))
    south_rap = sum(SEARCH[k][0] for k in ("kannada rap songs", "telugu rap songs", "tamil rap songs", "malayalam rap songs"))
    sk, di, bms, th = (ev["sites"][x] for x in ("Skillbox", "District", "BookMyShow", "thumpN"))
    period = f"{s['first']} to December 2026"

    title = "Indian Indie Music 2026: What We Learned, and What Is Next"
    desc = ("What we learned in 2026 from tracking Indian indie music and hearing from 97 artists, "
            "and 8 predictions for 2027 we will grade next December.")
    faqs = [
        ("What do independent artists in India struggle with most?",
         f"In our intake form, {INTAKE['heard']} of {INTAKE['deep']} artists named getting heard, followed by live shows, branding and identity, and money and royalties. "
         f"All of them want a full-time career, but {INTAKE['earn_zero']} earn nothing from music yet."),
        ("What were the biggest trends in Indian indie music in 2026?",
         f"In our tracking: channels from our South Indian language searches were over-represented among the biggest new uploads ({fa['south']} of {fa['n']} channels, against a 44% baseline), "
         f"regional folk was a bigger share of uploads than in Hindi, Bangalore listed the most gigs in {s['blr_months']} of {s['n_months']} full months, "
         f"and the median gig ticket was ₹{ev['median']:,}."),
        ("What will happen in Indian indie music in 2027?",
         "Our eight predictions: South Indian indie gains Spotify curators, regional rap keeps rising, attention per release keeps thinning, "
         "Bangalore keeps listing the most gigs, more gigs happen outside the big eight cities, the sub-₹1,000 ticket stays the norm, "
         "licensing keeps moving festivals, and distribution gets less free and more rupee-priced."),
        ("Where does this data come from?",
         "From Indie Music India's own trackers (a daily YouTube radar in nine languages, a Spotify playlist tracker, gig listings from four Indian ticketing sites), "
         "Semrush search data, and totals from our artist submission and programme intake forms. The method notes above the questions explain each one."),
    ]
    ld = ld_block(title, desc, PATH, [("Home", "/"), ("Answers", "/answers/"), ("What we learned in 2026", PATH)], faqs)

    genre_rows = [("Untagged indie" if n == "Indie" else n, v) for n, v in s["genre"]]

    preds = [
        ("South Indian indie gets the Spotify curators it is missing",
         "On YouTube, our South Indian language searches surface a lot of what does well. On Spotify, there are almost no big curators for them.",
         [f"{fa['south']} of the {fa['n']} channels that topped our monthly biggest-new-uploads lists came from our Telugu, Malayalam, Kannada or Tamil searches. "
          f"Those are 4 of the 9 languages we search, so you would expect about 44%; they took {fa['pct']}%. Some are labels or networks rather than single artists, so treat this as a lean, not proof.",
          f"Across {r['n_uploads']:,} music uploads, a typical South Indian upload got {r['south_median']:,} views against {r['hp_median']:,} for Hindi and Punjabi.",
          f"Telugu had more different channels on our radar than any other language ({L['Telugu']['channels']}, against {L['Hindi']['channels']} for Hindi).",
          f"“Telugu folk songs” alone is searched {q('telugu folk songs')} times a month in India.",
          f"Yet of {tkm_all} Telugu, Kannada and Malayalam indie playlists we found, only {tkm_big} have 1,000+ followers, and Kannada has none. "
          f"Forty more days of searching turned up {g['delta'].get('Telugu', 0)} more Telugu and {g['delta'].get('Kannada', 0)} more Kannada playlists, against {g['delta'].get('Tamil', 0)} more Tamil."],
         f"Running the same Spotify searches as today, Telugu, Kannada and Malayalam playlists make up at least 8% of the indie playlists with 1,000+ followers we find (today: {tkm_share}%), and Kannada has at least one."),
        ("Kannada rap keeps rising while Hindi rap cools",
         "Folk is the bigger regional audience. Kannada rap is the one search we track still climbing to new highs.",
         [f"Of the uploads our radar picks, folk and acoustic is {folk_lo} to {folk_hi}% in every regional language, against {L['Hindi']['folk']}% in Hindi. The radar caps each genre at 6 of 25 picks a language a day, so read that as a relative signal.",
          f"South Indian folk songs are searched about {south_folk:,} times a month in India; South Indian rap about {south_rap:,}.",
          f"Searches for Kannada rap songs ({q('kannada rap songs')} a month on average) are at a 12-month high. Hindi rap ({q('hindi rap songs')} a month) has slipped to about 60% of its peak; Tamil and Malayalam rap sit in between.",
          "Telugu folk channels like Radha Folks and Jaanu Folks made our lists while our genre tagger filed most of their uploads under hip hop. The line between the two is already thin."],
         "On Semrush, average monthly searches for \u201ckannada rap songs\u201d are above 1,000 in December 2027, and \u201chindi rap songs\u201d are at or below 1,300."),
        ("Each release gets a smaller slice of attention",
         "In our sample, the typical new upload is getting fewer views.",
         [f"The typical new music upload on our radar earned {mf['velocity']:,} views a day in {mname(mk[0])} and {ml['velocity']:,} in {mname(mk[-1])}.",
          f"The monthly median for uploads on the radar fell from {num(aug_med)} views in August to {num(s['views_last'])} in {s['last']}.",
          "We read that as more music competing for the same listening time. It is why we tell artists to plan each release rather than drop more of them."],
         "The radar's monthly median for November 2027 is under 3,000 views."),
        ("Bangalore keeps listing the most gigs, Delhi keeps searching for them",
         "Bangalore leads on listings. Delhi leads on searches.",
         [f"Bangalore listed the most gigs in {s['blr_months']} of the {s['n_months']} full months we tracked, and leads our latest snapshot with {gg['rows'][0][1]} shows.",
          f"The lead depends on the ticketing site: Skillbox lists {sk['top'][0][1]} Bangalore shows out of {sk['n']}, District has Mumbai and Bangalore level at {di['top'][0][1]} each, and BookMyShow's listings lean to {bms['top'][0][0]} and {bms['top'][1][0]}.",
          f"“Concerts in Delhi” is searched {q('concerts in delhi')} times a month, against {q('concerts in bangalore')} for Bangalore. Delhi NCR is a far bigger market, so the gap is no surprise, but it means more people are looking than Delhi's listings serve."],
         "Bangalore has the most gigs in our combined listings in at least 10 of 12 months of 2027."),
        ("More gigs happen outside the big eight cities",
         "Today it is a small share. We expect it to grow.",
         [f"{gg['outside_pct']}% of shows in our latest snapshot were outside Bangalore, Delhi, Mumbai, Goa, Kolkata, Pune, Hyderabad and Chennai, across {gg['outside_places']} other towns, from Jaipur and Kochi to Kasol, Bir and Mandawa.",
          f"On thumpN, which lists smaller independent nights, {th['outside']}% of shows are outside the big eight.",
          "This is one snapshot, and our listings got better at small towns during the year, so treat it as a baseline, not a trend."],
         f"Shows outside the big eight reach at least 30% of our listings (today: {gg['outside_pct']}%), on the same ticketing sites."),
        ("The sub-₹1,000 ticket stays the norm",
         "Festivals are the premium layer. Most shows are small rooms at small prices.",
         [f"Across {ev['priced']} priced listings, the median entry ticket is ₹{ev['median']:,}.",
          f"{ev['u999']}% of priced listings cost ₹999 or less, and {ev['u499']}% cost ₹499 or less. Prices come from Skillbox, District and BookMyShow; thumpN does not list prices."],
         "The median entry price across our listings stays at ₹999 or below."),
        ("Licensing shapes where festivals happen",
         "One big move in 2026, and licensing questions at a yearly high. Expect more promoters to plan around permissions.",
         ["DGTL India moved its planned Mumbai date to Goa amid licensing uncertainty in Maharashtra.",
          "The rules are in flux: PPL re-registered as a copyright society in June 2026.",
          f"Searches for “PPL license” ({q('ppl license')} a month) and “IPRS license” ({q('iprs license')}) both hit their 12-month high in the latest month."],
         "At least one more festival on our /live/ tracker publicly changes city, venue or dates in 2027 and cites licensing or permissions."),
        ("Distribution gets less free and more rupee",
         "Two of the big distributors already point this way.",
         ["Amuse no longer has a free plan. TuneCore bills Indian artists in rupees, from ₹1,599 a year plus GST.",
          f"Indian searchers look for “TuneCore India” five times as often as “DistroKid India” ({q('tunecore india')} against {q('distrokid india')} a month).",
          'Compare the options in our <a href="/guides/best-music-distributor-india/">distributor guide</a>.'],
         "At least one more distributor we review launches rupee pricing for India or removes a free tier in 2027."),
    ]
    pred_html = "".join(
        f'<div class="pred"><div class="num">Prediction {i}</div><h3>{esc(h)}</h3><p>{esc(lead)}</p>'
        f'<p class="ev-h">The evidence</p><ul class="ev">{"".join(f"<li>{x}</li>" for x in evid)}</ul>'
        f'<p class="check"><b>How we will check in December 2027:</b> {esc(chk)}</p></div>'
        for i, (h, lead, evid, chk) in enumerate(preds, 1))
    tagged = {l for p in pl for l in p["languages"]}
    lang_rows = "".join(
        f"<tr><td><b>{l}</b></td><td>{L[l]['median']:,}</td><td>{L[l]['channels']}</td><td>{L[l]['folk']}%</td><td>{L[l]['rap']}%</td><td>{sw.get(l, 0) if l in tagged else 'n/a'}</td></tr>"
        for l in sorted(L, key=lambda l: -L[l]["median"]))
    lang_table = ('<div style="overflow-x:auto"><table class="pn-table"><thead><tr><th>Language</th><th>Typical views</th><th>Channels</th>'
                  '<th>Folk</th><th>Rap</th><th>1k+ playlists</th></tr></thead><tbody>' + lang_rows + '</tbody></table></div>')

    body = f"""  <div class="crumb"><a href="/">Home</a> › <a href="/answers/">Answers</a> › What we learned in 2026</div>
  <div class="g-eyebrow">Year in review · {period}</div>
  <h1>What we learned about Indian indie music in 2026</h1>
  <p class="g-lead">Two sources: what our trackers saw in the second half of 2026, and what {PEOPLE} artists told us when they sent us their music or asked for help. Then 8 predictions for 2027, each with the number we will grade it against next December.</p>
  <div style="font-size:13px;color:var(--muted);margin-top:14px">By <a href="/about/" style="color:var(--pink-text);font-weight:600">Siby John</a>, ex-YouTube India music marketing. Data as of {pretty(gg['snapshot'])}.</div>
  <div class="tiles">
    <div class="tile"><b>{num(n_ch)}</b><span>music channels on our YouTube radar, mid-August to December</span></div>
    <div class="tile"><b>{num(len(pl))}</b><span>Indian indie Spotify playlists tracked, {len(big)} with 1,000+ followers</span></div>
    <div class="tile"><b>{num(gg['total'])}</b><span>upcoming shows listed across {gg['places']} towns and cities</span></div>
    <div class="tile"><b>₹{ev['median']:,}</b><span>median gig entry price; {ev['u999']}% of shows cost ₹999 or less</span></div>
    <div class="tile"><b>{PEOPLE}</b><span>artists who sent us music or asked to work with us</span></div>
  </div>
  <article>
<h2 id="data">What the data showed</h2>
<h3>1. South Indian searches surfaced more of the big new uploads</h3>
<p>{fa['south']} of the {fa['n']} channels that topped our monthly lists of biggest new uploads came from our Telugu, Malayalam, Kannada or Tamil searches, against the 44% you would expect from the languages we track. Names on the lists included Malayalam artists Aksomaniac and Dabzee, Telugu folk channels like Radha Folks and Jaanu Folks, and Kannada folk singers like Balu Belagundi and Gaibu Gani. English-language rap showed up too: Rare.78 in August and November, Krish Rao in November.</p>
<p>How each language did across {r['n_uploads']:,} music uploads on our radar since mid-August (typical views per upload, different channels, share tagged folk or rap, and Spotify playlists with 1,000+ followers):</p>
{lang_table}
<p class="bx-note">The radar picks the top 25 uploads per language a day, at most 6 per genre, so compare views and mix, not upload counts. Swipe the table sideways on a phone. The playlist tracker does not tag English, so it shows n/a.</p>
<h3>2. Outside Hindi, folk is a big part of what our radar picks</h3>
<p>Average share of the radar's picks by genre tag, {s['first']} to {s['last']}:</p>
{bars(genre_rows, pct, "of uploads")}
<p class="bx-note">Genres are tagged automatically from titles and channel tags. "Untagged indie" is what the tagger uses when nothing else matches, and some regional folk lands under hip hop.</p>
<h3>3. Bangalore listed the most gigs</h3>
<p>Bangalore listed the most gigs in {s['blr_months']} of {s['n_months']} full months. Upcoming shows by city in our latest snapshot:</p>
{bars(gg['rows'], num, "shows")}
<p class="bx-note">From Indian ticketing listings on {pretty(gg['snapshot'])}, with suburbs counted in their city. Counts swing with what each site lists, so read the order, not the exact numbers.</p>
<h3>4. Most gigs cost less than ₹1,000</h3>
<p>Across {ev['priced']} priced listings, the median entry ticket is ₹{ev['median']:,}: {ev['u999']}% cost ₹999 or less and {ev['u499']}% cost ₹499 or less.</p>
<h3>5. Spotify curation is heavily Hindi, Punjabi and Tamil</h3>
<p>Of the {len(big)} Indian indie playlists with 1,000+ followers we found, {sw.get('Hindi', 0)} are tagged Hindi, {sw.get('Punjabi', 0)} Punjabi and {sw.get('Tamil', 0)} Tamil. Malayalam has {sw.get('Malayalam', 0)}, Telugu {sw.get('Telugu', 0)}, Kannada {sw.get('Kannada', 0)}; {untagged} have no clear language. Telugu, Kannada and Malayalam have far fewer big playlists than their YouTube numbers would suggest. See the <a href="/playlists/">full playlist list</a>.</p>
<h2 id="artists-told-us">What artists told us</h2>
<p>{SUB['n']} artists sent music through our submission form from {SUB['first']} to December, and {INTAKE['n']} filled in our longer intake form asking for help, {INTAKE['deep']} of them in full. Small numbers, so read these as themes, not statistics.</p>
<h3>6. Getting heard is the most common problem</h3>
<p>{INTAKE['heard']} of {INTAKE['deep']} artists who filled in the intake form picked "getting heard" as a challenge. Next came live shows, branding and identity, and money and royalties ({INTAKE['live']} each), then releasing consistently ({INTAKE['consistent']}).</p>
<h3>7. Everyone wants a career; few earn much from music yet</h3>
<p>All {INTAKE['fulltime_goal']} want music to be a full-time career. Of those {INTAKE['deep']}, {INTAKE['earn_zero']} earn nothing from it yet, {INTAKE['earn_u10k']} earn under ₹10,000 a month, and {INTAKE['small_audience']} are just starting out or have under 1,000 monthly listeners.</p>
<h3>8. Many pay for promotion while their audience is still small</h3>
<p>{INTAKE['paid_dist']} of {INTAKE['deep']} have paid for distribution, {INTAKE['paid_art']} for artwork or branding, {INTAKE['paid_pr']} for PR or playlist pitching and {INTAKE['paid_ads']} for ads. Distribution is a normal cost of releasing; pitching and ads are the ones to time carefully, because most can put under ₹15,000 a month into their music ({INTAKE['budget_u15k']} of {INTAKE['deep']}).</p>
<h3>9. Most call themselves indie pop; many describe a blend</h3>
<p>{SUB['indiepop']} of {SUB['n']} submissions called themselves indie pop. {SUB['blend']} of the {SUB['bios']} bios describe a blend, fusion or mix of styles.  Branding and identity was a top challenge for {INTAKE['brand']} of {INTAKE['deep']} intake artists. When everyone describes themselves the same way, a clear one-line position is what stands out.</p>
<h3>10. The artists who find us are mostly Hindi, English and Punjabi</h3>
<p>{SUB['hindi']} of {SUB['n']} submissions were in Hindi, {SUB['english']} in English and {SUB['punjabi']} in Punjabi. Only {SUB['south']} came in Telugu, Tamil or Malayalam, and none in Kannada, even though Telugu and Kannada uploads did well on our YouTube radar. Only {SUB['folk']} called their music folk, against about a fifth of our radar's picks. Most found us through Google ({INTAKE['google']} of {INTAKE['n']} intake forms), so we reach the artists searching in English and Hindi, and need to do better for everyone else.</p>
<p>{INTAKE['women']} of the {INTAKE['deep']} artists who completed the intake identified as women.</p>
<h2 id="predictions">8 predictions for 2027</h2>
{pred_html}
<h2 id="artists">What this means if you make music</h2>
<ul>
<li><b>Singing in Telugu, Kannada or Malayalam?</b> Your language does well on YouTube and has little competition for Spotify playlist space. Pitch the few curators there are. <a href="/playlists/">Find curators by language</a>.</li>
<li><b>Get your position clear before you pay for promotion.</b> {INTAKE['paid_pr']} of the {INTAKE['deep']} intake artists had paid for PR or playlist pitching and {INTAKE['paid_ads']} for ads, mostly with small audiences. Our <a href="/guides/artist-branding-and-positioning-india/">branding and positioning guide</a> is free.</li>
<li><b>Plan each release.</b> With the typical upload getting fewer views, one well-planned release beats four rushed ones. Our <a href="/guides/12-week-release-plan-india/">12-week release plan</a> is a free starting point.</li>
<li><b>Play Bangalore, and look at Delhi.</b> Bangalore has the most listed gigs; Delhi has the most people searching for them. Browse <a href="/live/">upcoming concerts across India</a>.</li>
<li><b>Price your own shows for the room.</b> Most shows cost under ₹1,000. A full small room beats an empty big one.</li>
</ul>
<h2 id="method">How we got these numbers</h2>
<ul>
<li><b>Artists and genres:</b> a daily YouTube radar of new indie music uploads in nine languages (Hindi, English, Punjabi, Tamil, Telugu, Kannada, Malayalam, Marathi, Bengali), summarised monthly from {s['first']} 2026; music-only filtering and the per-language table start in mid-August. The monthly lists rank the uploads with the most new views, so they favour the biggest new releases; we count each channel once.</li>
<li><b>Playlists:</b> {num(len(pl))} independently run Indian indie playlists found through Spotify search since late October 2026; 1,000 followers is our bar for a real audience.</li>
<li><b>Search demand:</b> monthly Google searches in India from Semrush, checked on {SEARCH_DATE}. "At a 12-month high" means the latest month was the busiest of the past year.</li>
<li><b>Gigs:</b> upcoming shows from four Indian ticketing sites (Skillbox, District, BookMyShow and thumpN); prices use the cheapest ticket in each listing (thumpN does not list prices). Coverage of smaller towns improved during the year.</li>
<li><b>Artist forms:</b> counts from our "Submit your music" form ({SUB['n']} entries) and our programme intake form ({INTAKE['n']} entries, {INTAKE['deep']} complete), {SUB['first']} to December 2026. Only totals are shown; nothing identifies anyone.</li>
<li><b>Industry events:</b> verified individually and linked where we wrote them up, like the <a href="/live/dgtl-india-2026/">DGTL India 2026 recap</a>.</li>
</ul>
<p>We will publish a scorecard in December 2027 grading each prediction against its number, right or wrong.</p>
<h2 id="faq">Questions people ask</h2>
{faq_html(faqs)}
  </article>
  <div class="g-softcta">Want your own 2027 plan built on this kind of data? That is what <a href="/programme/">the programme</a> does: founder-led, one month to start, and it never takes a cut of your music.</div>
  <div class="g-updated">Data as of {pretty(gg['snapshot'])}. Part of <a href="/answers/" style="color:var(--pink-text)">Answers</a> by Indie Music India.</div>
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
