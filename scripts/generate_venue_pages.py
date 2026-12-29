#!/usr/bin/env python3
"""Generate /venues/ (hub) + /venues/<city>/ pages from data/venues.json.

"Live music venues in <city>" — high-intent local SEO. Server-rendered, with
MusicVenue + ItemList JSON-LD per venue and Breadcrumb schema, and a two-way
internal-linking loop with /live/. Runs daily in the pipeline.
"""
import json, html, datetime, re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SRC = REPO / "data" / "venues.json"
VDIR = REPO / "venues"

def esc(s): return html.escape(str(s or ""), quote=True)

# Real, city-specific color (matched from each city's scene guide, not generic
# boilerplate) so the venue pages read as distinct pages, not a name-swapped
# template. Keeps the venues page and its scene guide saying the same true thing.
FLAVOR = {
    "mumbai": "Mumbai's live circuit runs from tiny bar stages to full festival grounds.",
    "delhi": "The NCR circuit spans Delhi proper and Gurugram, from club stages to bigger venues.",
    "bengaluru": "Bengaluru is known for intimate listening rooms as much as clubs, which suits songwriters and live bands.",
    "hyderabad": "Hyderabad's live rooms run from cafes and pubs to larger club stages, and the scene has expanded noticeably in the last few years.",
    "pune": "Pune's live scene is built on pubs, cafes and mid-size venues with a steady gig calendar, fed by a young, music-hungry student crowd.",
    "kolkata": "Kolkata's live circuit leans on a long band and rock tradition, with pubs, cafes and auditoriums alongside newer club nights.",
    "chennai": "Chennai's live scene runs across cafes, pubs and auditoriums, with independent bands playing next to Carnatic-rooted and film-music acts.",
    "jaipur": "Jaipur's gigs run from rooftop cafes and pubs to festivals staged at heritage properties.",
    "chandigarh": "The Tricity circuit covers Chandigarh, Mohali and Panchkula, where Punjabi pop and club nights share the calendar with indie gigs.",
    "goa": "Goa's live map is beach clubs, open-air and hilltop venues concentrated in the north, and it's strongly electronic.",
}

def fmt(iso):
    try: return datetime.date.fromisoformat(iso).strftime("%d %b")
    except Exception: return ""

SRC_LABEL = {"district": "District", "bookmyshow": "BookMyShow", "skillboxes": "Skillboxes",
             "paytm": "Paytm Insider", "thumpn": "thumpN", "highape": "HighApe"}

# Shared <head> style + nav, mirrors /live/ and /news/.
STYLE = '''*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
:root{--bg:#0d0d0f;--surface:#141418;--border:#242430;--accent:#e94560;--text:#e8e8f0;--muted:#8a8aa0}
body{font-family:'Inter',-apple-system,sans-serif;background:var(--bg);color:var(--text);line-height:1.6;overflow-x:hidden}
a{color:inherit;text-decoration:none}
header{display:flex;align-items:center;padding:0 32px;height:52px;background:rgba(13,13,15,.96);border-bottom:1px solid var(--border);position:sticky;top:0;z-index:100}
.logo{font-size:15px;font-weight:700}
nav{display:flex;padding:0 24px;background:var(--surface);border-bottom:1px solid var(--border);overflow-x:auto;scrollbar-width:none}
nav::-webkit-scrollbar{display:none}
.tab{color:#999;font:13px/1 'Inter',sans-serif;padding:0 16px;height:44px;display:flex;align-items:center;white-space:nowrap;flex-shrink:0;font-weight:500}
.page{max-width:820px;margin:0 auto;padding:34px 32px 90px}
.crumb{font-size:12px;color:var(--muted);margin-bottom:16px}
.eyebrow{font-size:12px;font-weight:700;letter-spacing:1px;text-transform:uppercase;color:var(--pink-text)}
h1{font-size:clamp(26px,4.5vw,40px);font-weight:800;letter-spacing:-1px;line-height:1.12;margin:12px 0 0}
.lead{font-size:16px;color:#574C63;margin-top:14px;max-width:640px}
.stat{font-size:12px;color:var(--muted);margin-top:12px}
.cities{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px;margin-top:26px}
.citycard{border:1px solid var(--border);border-radius:14px;padding:20px;background:var(--surface)}
.citycard h3{font-size:20px;font-weight:800;letter-spacing:-.3px}
.citycard p{font-size:13px;color:var(--muted);margin-top:4px}
.citycard .go{font-size:13px;font-weight:700;color:var(--pink-text);margin-top:10px;display:inline-block}
.venue{border:1px solid var(--border);border-radius:14px;padding:18px 20px;background:var(--surface);margin-bottom:12px}
.vtop{display:flex;justify-content:space-between;align-items:flex-start;gap:12px}
.venue h3{font-size:19px;font-weight:800;letter-spacing:-.3px;line-height:1.25}
.varea{font-size:13px;color:var(--muted);font-weight:600;margin-top:2px}
.vcount{font-size:11px;font-weight:800;text-transform:uppercase;letter-spacing:.5px;color:var(--pink-text);background:rgba(233,69,96,.12);padding:5px 10px;border-radius:20px;white-space:nowrap;flex-shrink:0}
.grow{border-top:1px solid var(--border);padding:9px 0 2px;margin-top:9px;display:flex;gap:12px;align-items:baseline;flex-wrap:wrap}
.gwhen{font-size:13px;font-weight:800;font-variant-numeric:tabular-nums;min-width:52px}
.gname{font-size:14px;color:#574C63;flex:1;min-width:0}
.gtix{font-size:12px;font-weight:700;color:var(--pink-text);display:inline-flex;align-items:center;padding:5px 0}
.gprice{font-size:12px;color:var(--muted)}
.more{font-size:12px;color:var(--muted);margin-top:8px}
h2.sec{font-size:13px;font-weight:800;text-transform:uppercase;letter-spacing:1.2px;color:var(--pink-text);margin:34px 0 4px}
.cta{margin-top:40px;border:1px solid var(--border);border-radius:14px;padding:24px;background:var(--surface)}
.cta h3{font-size:18px;font-weight:800;margin-bottom:6px}.cta p{font-size:14px;color:var(--muted);margin-bottom:14px}
.btn{display:inline-block;background:var(--accent);color:#fff;font-weight:700;font-size:14px;padding:11px 22px;border-radius:8px}
.btn.ghost{background:transparent;border:1px solid var(--border);color:var(--text);margin-left:8px}
footer{display:flex;flex-direction:column;gap:12px;padding:26px 32px;border-top:1px solid var(--border);font-size:12px;color:var(--muted);margin-top:40px}
.footer-logo{font-weight:800;font-size:13px}.footer-links{display:flex;gap:16px;flex-wrap:wrap}
.mnav-burger{display:none;flex-direction:column;justify-content:center;gap:5px;width:44px;height:44px;background:rgba(19,19,26,.72);border:1px solid var(--border);border-radius:11px;cursor:pointer;padding:0 11px}
.mnav-burger span{display:block;height:2px;width:22px;background:var(--text);border-radius:2px}
@media(max-width:640px){.page{padding:24px 16px 64px}header,nav{padding-left:16px;padding-right:16px}
.grow{flex-direction:column;align-items:flex-start;gap:4px}
.mnav-burger{display:flex;position:fixed;top:9px;right:14px;z-index:300}
nav.js-primnav{position:fixed!important;inset:0!important;height:100dvh!important;width:100%!important;flex-direction:column!important;justify-content:center!important;align-items:center!important;gap:4px!important;background:rgba(10,10,15,.98)!important;transform:translateX(100%);transition:transform .34s;z-index:290!important;border:0!important}
body.mnav-open nav.js-primnav{transform:translateX(0)!important}
nav.js-primnav a{font-size:22px!important;font-weight:700!important;padding:14px 30px!important;height:auto!important}}'''

NAV = '''<nav class="js-primnav">
  <a class="tab" href="/">Home</a>
  <a class="tab" href="/programme/">Programme</a>
  <a class="tab" href="/about/">About</a>
  <a class="tab" href="/radar.html">Radar</a>
  <a class="tab" href="/artists/">Featured Artists</a>
  <a class="tab" href="/live/">Live</a>
  <a class="tab" href="/venues/">Venues</a>
  <a class="tab" href="/news/">News</a>
  <a class="tab" href="/reviewers/">Reviewers</a>
  <a class="tab" href="/industry/">Industry</a>
  <a class="tab" href="/resources/">Resources</a>
  <a class="tab" href="/tools/royalty-calculator/">Calculator</a>
</nav>'''

HEADER = '''<header><div class="logo"><a href="/">◉ Indie Music India</a><span style="display:block;font-weight:400;font-size:11px;letter-spacing:0;color:var(--muted);margin-top:2px;">Free tools &amp; data for India's independent music scene</span></div></header>'''

BURGER = '''<button class="mnav-burger" aria-label="Menu" aria-expanded="false" onclick="var o=document.body.classList.toggle('mnav-open');this.setAttribute('aria-expanded',o)"><span></span><span></span><span></span></button>'''

SCRIPTJS = '''<script>document.addEventListener('click',function(e){var a=e.target.closest('nav.js-primnav a');if(a)document.body.classList.remove('mnav-open');});document.addEventListener('keydown',function(e){if(e.key==='Escape')document.body.classList.remove('mnav-open');});</script>'''

SEARCH_NAME = {"bengaluru": "Bangalore"}
# Cities added in Dec 2026 stay noindex until they have enough rooms to be a
# real page; the original six are already indexed and ranking, so never gated.
ORIGINAL = ("mumbai", "delhi", "bengaluru", "hyderabad", "pune", "goa")
INDEX_MIN_VENUES = 3

def head(title, desc, canonical, extra_ld="", noindex=False):
    return f'''<!DOCTYPE html>
<html lang="en-IN">
<head>
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-R7EYMGZEJZ"></script>
  <script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-R7EYMGZEJZ');</script>
  <meta charset="UTF-8" /><meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}" />
  <link rel="canonical" href="{esc(canonical)}" />{'<meta name="robots" content="noindex,follow" />' if noindex else ""}
  <meta property="og:title" content="{esc(title)}" />
  <meta property="og:description" content="{esc(desc)}" />
  <meta property="og:url" content="{esc(canonical)}" />
  <meta property="og:type" content="website" />
  <meta property="og:image" content="https://indiemusicindia.com/og-image.png" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <style>{STYLE}</style>
  <link rel="stylesheet" href="/assets/poppy.css?v=20261001">
  {extra_ld}
</head>
<body>
{BURGER}
{HEADER}
{NAV}'''

FOOT = f'''<footer>
  <div class="footer-logo">◉ Indie Music India</div>
  <div class="footer-links">
    <a href="/">Home</a><a href="/live/">Live</a><a href="/venues/">Venues</a><a href="/news/">News</a>
    <a href="/reviewers/">Reviewers</a><a href="/playlists/">Playlists</a><a href="/industry/">Industry</a>
    <a href="https://instagram.com/indiemusicindia.co" target="_blank" rel="noopener">Instagram</a>
  </div>
  <div>Venue and show data aggregated from public ticketing listings (District, BookMyShow, Skillboxes and more). Confirm on the official listing before booking. Built by Siby John and Karishma Changroth.</div>
<div class="footer-copy" style="font-size:12px;opacity:.75;margin-top:6px">&copy; 2026 Indie Music India. All rights reserved. <a href="/terms/">Terms</a> &middot; <a href="/privacy/">Privacy</a></div>
</footer>
{SCRIPTJS}
<script src="/assets/analytics.js" defer></script>
  <script src="/assets/nav.js?v=20261030" defer></script>\n  <script src="/assets/player.js?v=20261026" defer></script>\n</body>
</html>'''


def venue_card(v):
    area = f'<div class="varea">{esc(v["area"])}, {esc(v["city"])}</div>' if v.get("area") else f'<div class="varea">{esc(v["city"])}</div>'
    rows = []
    for g in v["gigs"][:5]:
        when = fmt(g["date"]) or "TBA"
        price = f'<span class="gprice">{esc(g["price"])}</span>' if g.get("price") else ""
        src = SRC_LABEL.get(g.get("source", ""), g.get("source", "").title())
        tix = f'<a class="gtix" href="{esc(g["url"])}" target="_blank" rel="noopener">Tickets · {esc(src)} ↗</a>' if g.get("url") else ""
        rows.append(f'<div class="grow"><span class="gwhen">{when}</span><span class="gname">{esc(g["name"])}</span>{price}{tix}</div>')
    more = f'<div class="more">+ {v["shows"] - 5} more upcoming</div>' if v["shows"] > 5 else ""
    return f'''  <div class="venue">
    <div class="vtop">
      <div><h3>{esc(v["name"])}</h3>{area}</div>
      <span class="vcount">{v["shows"]} upcoming</span>
    </div>
{chr(10).join(rows)}
    {more}
  </div>'''



def unplaced_shows(city_name, skip_urls, limit=30):
    """Dated, upcoming shows in this city whose feed row has no usable venue.
    build_venues drops them (no room to hang them on), but they're real
    concerts: Skillboxes alone lists 85 venue-less Bangalore shows, against
    ~23 shown on the page. Listed as plain rows, no Event schema (no venue
    means no valid location for Google's event markup)."""
    import sys, glob, os
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import build_venues as bv
    today = datetime.date.today().isoformat()
    seen, out = set(), []
    for f in sorted(glob.glob(str(REPO / "data" / "events-*.json"))):
        src = os.path.basename(f).replace("events-", "").replace(".json", "")
        try:
            d = json.load(open(f))
        except Exception:
            continue
        arr = d.get("events", []) if isinstance(d, dict) else (d if isinstance(d, list) else [])
        for e in arr:
            venue = (e.get("venue") or "").strip()
            if venue and not bv.JUNK_VENUE.search(venue) and not bv.is_place_only(venue):
                continue
            if bv.norm_city(e.get("city", ""), "") != city_name:
                continue
            name = (e.get("name") or "").strip()
            if not name or bv.NOT_GIG.search(name) or e.get("url") in skip_urls:
                continue
            iso = bv.parse_date(e.get("date"))
            if not iso or iso < today:
                continue
            key = (re.sub(r"\W+", " ", name.lower()).strip(), iso)
            if key in seen:
                continue
            seen.add(key)
            out.append({"name": name, "date": iso, "url": e.get("url"), "source": src,
                        "price": bv.price_str(e.get("price_min"), e.get("price_max"))})
    out.sort(key=lambda g: g["date"])
    return out[:limit]


def unplaced_block(gigs, city_disp):
    if not gigs:
        return ""
    rows = []
    for g in gigs:
        price = f'<span class="gprice">{esc(g["price"])}</span>' if g.get("price") else ""
        src = SRC_LABEL.get(g.get("source", ""), g.get("source", "").title())
        tix = f'<a class="gtix" href="{esc(g["url"])}" target="_blank" rel="noopener">Tickets · {esc(src)} ↗</a>' if g.get("url") else ""
        rows.append(f'<div class="grow"><span class="gwhen">{fmt(g["date"])}</span><span class="gname">{esc(g["name"])}</span>{price}{tix}</div>')
    return f'''
  <h2 class="sec">More upcoming concerts and nights in {esc(city_disp)}</h2>
  <p style="font-size:14px;color:var(--muted);margin:-4px 0 12px">Shows listed by ticketing platforms without a fixed venue yet, soonest first. Check the ticket page for the location.</p>
  <div class="venue unplaced">
{chr(10).join(rows)}
  </div>
  <style>.venue.unplaced>.grow:first-child{{border-top:0;margin-top:0}}</style>'''

def venue_schema(v, city_name):
    addr = ", ".join([x for x in [v.get("area"), city_name] if x])
    return ('{"@type":"MusicVenue","name":%s,"address":{"@type":"PostalAddress","addressLocality":%s,"addressRegion":%s,"addressCountry":"IN"}}'
            % (json.dumps(v["name"]), json.dumps(v.get("area") or city_name), json.dumps(city_name)))

def parse_price(s):
    """'from ₹6,999' -> '6999', or None. Same convention as /live/'s schema:
    Google's Event rich-result guidance wants a plain number, not a
    formatted string with the currency symbol baked in."""
    if not s:
        return None
    m = re.search(r"[\d,]+", s)
    if not m:
        return None
    try:
        return str(int(m.group(0).replace(",", "")))
    except ValueError:
        return None

def gig_event_schema(g, venue_name, city_name):
    """MusicEvent per upcoming show, mirroring /live/'s schema -- this page's
    GSC data shows 'venue'-framed queries ranking fine but 'concerts in
    <city>'-framed queries ranking 40-70 places worse on the same page,
    even though the content already answers that intent. Real Event
    schema is the structured-data signal that was missing."""
    price = parse_price(g.get("price"))
    price_fields = (',"price":%s,"priceCurrency":"INR"' % json.dumps(price)) if price else ""
    offers = ""
    if g.get("url"):
        offers = (',"offers":{"@type":"Offer","url":%s,"availability":"https://schema.org/InStock"%s}'
                  % (json.dumps(g["url"]), price_fields))
    return ('{"@type":"MusicEvent","name":%s,"startDate":%s,'
            '"eventAttendanceMode":"https://schema.org/OfflineEventAttendanceMode",'
            '"eventStatus":"https://schema.org/EventScheduled",'
            '"image":"https://indiemusicindia.com/og-image.png",'
            '"location":{"@type":"Place","name":%s,"address":{"@type":"PostalAddress","addressLocality":%s,"addressCountry":"IN"}}%s}'
            % (json.dumps(g["name"]), json.dumps(g["date"]), json.dumps(venue_name),
               json.dumps(city_name), offers))


def build():
    data = json.load(open(SRC))
    cities = data["cities"]
    updated = fmt(data.get("generated_at", "")[:10]) or datetime.date.today().strftime("%d %b")

    # ---- city hub /venues/ ----
    order = sorted(cities.items(), key=lambda kv: -kv[1]["venue_count"])
    # A city with 0 venues currently booked shouldn't promise "See venues ->"
    # -- that reads as a broken link even though the destination page itself
    # has an honest empty-state. Say so plainly on the card instead.
    cards = "\n".join(
        (f'''  <a class="citycard" href="/venues/{esc(slug)}/">
    <h3>{esc(c["name"])}</h3>
    <p>{c["venue_count"]} live music venues · {c["show_count"]} upcoming shows</p>
    <span class="go">See venues →</span>
  </a>''' if c["venue_count"] else f'''  <a class="citycard" href="/venues/{esc(slug)}/">
    <h3>{esc(c["name"])}</h3>
    <p>No venues with shows booked right now</p>
    <span class="go">Check back soon</span>
  </a>''') for slug, c in order)
    tot_v = sum(c["venue_count"] for c in cities.values())
    top3 = [c["name"] for _, c in order[:3]]
    busiest_txt = (f"Based on what's on the calendar right now, {top3[0]} has the most active rooms, "
                   f"followed by {top3[1]} and {top3[2]}.")
    tot_s = sum(c["show_count"] for c in cities.values())
    hub_ld = f'''<script type="application/ld+json">{{"@context":"https://schema.org","@type":"CollectionPage","name":"Live music venues in India","url":"https://indiemusicindia.com/venues/","isPartOf":{{"@type":"WebSite","name":"Indie Music India","url":"https://indiemusicindia.com/"}}}}</script>
  <script type="application/ld+json">{{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{{"@type":"ListItem","position":1,"name":"Home","item":"https://indiemusicindia.com/"}},{{"@type":"ListItem","position":2,"name":"Venues","item":"https://indiemusicindia.com/venues/"}}]}}</script>
  <script type="application/ld+json">{{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{{"@type":"Question","name":"What counts as a live music venue here?","acceptedAnswer":{{"@type":"Answer","text":"A room, bar, club or outdoor space with an actual independent or live show booked on its calendar right now. Venues with no upcoming date are not listed."}}}},{{"@type":"Question","name":"Which Indian cities have the most live music venues?","acceptedAnswer":{{"@type":"Answer","text":"{busiest_txt} This shifts week to week as tours route differently."}}}},{{"@type":"Question","name":"How do I book a live music venue for my own show?","acceptedAnswer":{{"@type":"Answer","text":"Most venues on this list book directly, not through a platform, so the ticketing page's organiser contact is the fastest route in."}}}}]}}</script>'''
    hub = head("Live Music Venues in India: Gig Venues by City, Shows & Tickets",
               "Live music venues across India by city: gigs, shows and tickets in Mumbai, Delhi, Bangalore, Kolkata, Chennai, Goa and more.",
               "https://indiemusicindia.com/venues/", hub_ld)
    hub += f'''
<div class="page">
  <div class="crumb"><a href="/">Home</a> / Venues</div>
  <div class="eyebrow">Live music venues</div>
  <h1>Live Music Venues in India</h1>
  <p class="lead">Every upcoming concert, gig and live show across India, city by city: the rooms hosting live music in each city, ranked by what's on, with ticket links. Built from the ticketing feeds and updated daily.</p>
  <p style="font-size:14px;color:var(--muted);max-width:640px;margin:14px 0 24px;line-height:1.7">A live music venue here means a real room with a show actually on its calendar right now, not a listing that might book music someday. We pull from public ticketing platforms daily and group by city, so you can see what's actually playing in Delhi, Mumbai, Bengaluru, Kolkata, Chennai, Goa, Pune, Hyderabad, Jaipur and Chandigarh without digging through a stack of ticketing apps.</p>
  <div class="stat">{tot_v} venues · {tot_s} upcoming shows · updated {updated}</div>

  <div class="cta" style="margin-top:24px">
    <h3>Run one of these venues?</h3>
    <p>If you book live shows, you're probably already here, pulled automatically from public ticketing listings. Want to stand out instead? A featured placement puts your venue in its own spot at the top of its city page.</p>
    <a class="btn" href="mailto:sibyjohn0@gmail.com?subject=Venue%20listing%20for%20indiemusicindia.com">Check your listing &rarr;</a>
    <a style="display:inline-block;margin-left:14px;font-size:13px;font-weight:700;color:var(--pink-text)" href="mailto:sibyjohn0@gmail.com?subject=Featured%20venue%20placement%20on%20indiemusicindia.com">Ask about featured placement &rarr;</a>
  </div>

  <div class="cities">
{cards}
  </div>
  <section id="venues-faq" style="margin:36px 0">
    <h2 style="font-size:18px;font-weight:800;margin-bottom:14px">About live music venues in India</h2>
    <h3 style="font-size:15px;font-weight:800;margin:16px 0 4px">What counts as a live music venue here?</h3>
    <p style="font-size:14px;color:var(--muted);line-height:1.7">A room, bar, club or outdoor space with an actual independent or live show booked on its calendar right now. We don't list venues with no upcoming date, since a venue that isn't currently booking a show isn't useful to an artist or a fan searching today.</p>
    <h3 style="font-size:15px;font-weight:800;margin:16px 0 4px">Which Indian cities have the most live music venues?</h3>
    <p style="font-size:14px;color:var(--muted);line-height:1.7">{busiest_txt} That shifts week to week as tours route differently, so the numbers above are live, not fixed.</p>
    <h3 style="font-size:15px;font-weight:800;margin:16px 0 4px">How do I book a live music venue for my own show?</h3>
    <p style="font-size:14px;color:var(--muted);line-height:1.7">Most venues on this list book directly, not through a platform, so the ticketing page's organiser contact is your fastest route in. See which rooms keep showing up on <a href="/venues/bengaluru/">Bengaluru</a>, <a href="/venues/mumbai/">Mumbai</a> or <a href="/venues/delhi/">Delhi</a>'s pages, those are the ones actively booking live acts.</p>
  </section>
  <div class="cta">
    <h3>Looking for what's on, not where?</h3>
    <p>The Live page has every festival and tour across India, by date.</p>
    <a class="btn" href="/live/">See festivals &amp; tours →</a>
  </div>
  <div class="cta" style="margin-top:20px">
    <h3>Want help landing a slot in one of these rooms?</h3>
    <p>For a few artists at a time: work directly with Siby and Karishma, plus a network of specialists for release strategy, PR, social, video, design, legal and IPRS. One month to start, no commitment beyond that, and no cut of your music.</p>
    <a class="btn" href="/programme/">Get a real team behind your music &rarr;</a>
  </div>
</div>
{FOOT}'''
    (VDIR).mkdir(parents=True, exist_ok=True)
    (VDIR / "index.html").write_text(hub.replace(" — ", ", ").replace("—", ", ").replace(" – ", ", ").replace("–", "-"))

    # ---- per-city pages ----
    for slug, c in cities.items():
        venues = c["venues"]
        cards = "\n".join(venue_card(v) for v in venues) or '<p style="color:var(--muted)">Venue listings for this city land here as shows are announced.</p>'
        items = ",".join('{"@type":"ListItem","position":%d,"item":%s}' % (i + 1, venue_schema(v, c["name"]))
                         for i, v in enumerate(venues))
        event_items, epos = [], 0
        for v in venues:
            for g in v["gigs"]:
                if not g.get("date"):
                    continue
                epos += 1
                event_items.append('{"@type":"ListItem","position":%d,"item":%s}' % (epos, gig_event_schema(g, v["name"], c["name"])))
        events_ld = (('\n  <script type="application/ld+json">{"@context":"https://schema.org","@type":"ItemList",'
                      '"name":"Upcoming concerts in %s","numberOfItems":%d,"itemListElement":[%s]}</script>')
                     % (esc(c["name"]), epos, ",".join(event_items))) if epos else ""
        city_ld = f'''<script type="application/ld+json">{{"@context":"https://schema.org","@type":"CollectionPage","name":"Concerts and live music in {esc(c["name"])}","url":"https://indiemusicindia.com/venues/{esc(slug)}/"}}</script>
  <script type="application/ld+json">{{"@context":"https://schema.org","@type":"ItemList","name":"Live music venues in {esc(c["name"])}","numberOfItems":{len(venues)},"itemListElement":[{items}]}}</script>{events_ld}
  <script type="application/ld+json">{{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{{"@type":"ListItem","position":1,"name":"Home","item":"https://indiemusicindia.com/"}},{{"@type":"ListItem","position":2,"name":"Venues","item":"https://indiemusicindia.com/venues/"}},{{"@type":"ListItem","position":3,"name":"{esc(c["name"])}","item":"https://indiemusicindia.com/venues/{esc(slug)}/"}}]}}</script>'''
        _pl = lambda n, w: f"{n} {w}" + ("" if n == 1 else "s")
        count_line = (f"{_pl(c['show_count'], 'show')} across {_pl(c['venue_count'], 'venue')}, updated daily."
                      if c["show_count"] else "Updated daily as new dates are announced.")
        # Searchers use the old city names ("concerts in bangalore" is 5x "bengaluru"),
        # and "concerts in <city>" out-searches "live music venues" by far.
        disp = SEARCH_NAME.get(slug, c["name"])
        # "next/upcoming concert in <city>" is how people search: lead with the
        # soonest dated shows and stamp the month so the result reads as fresh.
        dated = sorted(((g["date"], g, v["name"]) for v in venues for g in v["gigs"] if g.get("date")),
                       key=lambda t: t[0])
        today_iso = datetime.date.today().isoformat()
        dated = [t for t in dated if t[0][:10] >= today_iso]
        month = datetime.date.today().strftime("%B %Y")
        def _clean(name):
            name = name.split(" | ")[0].strip()
            name = re.sub(r"\s*[-,]\s*(%s|%s)\b.*$" % (re.escape(c["name"]), re.escape(disp)), "", name, flags=re.I)
            name = re.sub(r"\s*\b\d{1,2}(st|nd|rd|th)?\s+(January|February|March|April|May|June|July|August|September|October|November|December)\b.*$", "", name, flags=re.I)
            return name.strip(" -,") or "Live show"
        def _show(t):
            try:
                day = datetime.date.fromisoformat(t[0][:10]).strftime("%-d %b")
            except ValueError:
                day = t[0][:10]
            name = _clean(t[1].get("name") or "Live show")
            venue = re.split(r"\s*,\s*", t[2].strip())[0]
            venue = re.sub(r"\s*-\s*(%s|%s)$" % (re.escape(c["name"]), re.escape(disp)), "", venue, flags=re.I)
            where = "" if venue.lower() in name.lower() else f" at {venue}"
            return f"{name}{where} ({day})"
        picks, seen = [], set()
        for t in dated:
            key = _clean(t[1].get("name") or "").lower()
            if key in seen:
                continue
            seen.add(key)
            picks.append(_show(t))
            if len(picks) == 2:
                break
        nxt = "; ".join(picks)
        if len(nxt) > 95:
            nxt = picks[0] if len(picks[0]) <= 95 else picks[0][:92].rsplit(" ", 1)[0] + "..."
        page = head(f"Concerts in {disp} ({month}): Upcoming Shows, Gigs & Tickets",
                    (f"Next concerts in {disp}: {nxt}. " if nxt else f"Upcoming concerts and live music in {disp}. ")
                    + ("Tickets and venues, updated daily." if nxt else f"Who's playing, where, and how to get tickets. {count_line}"),
                    f"https://indiemusicindia.com/venues/{slug}/", city_ld,
                    noindex=not indexable(slug, c))
        # The original six cities have a scene guide to link back to.
        scene_link = (f' New here? Read the <a href="/guides/independent-music-scene-{slug}/" '
                      f'style="color:var(--pink-text);font-weight:700">{esc(c["name"])} scene guide</a>.'
                      if slug in ("mumbai", "bengaluru", "delhi", "hyderabad", "pune", "goa") else "")
        more_block = unplaced_block(unplaced_shows(c["name"], {g.get("url") for v in venues for g in v["gigs"]}), disp)
        q_next = f"What are the next concerts in {disp}?"
        a_next = (f"The next concerts in {disp} are {nxt}. The full list on this page updates daily from public ticketing listings."
                  if nxt else f"New concerts in {disp} appear here as soon as they're announced on public ticketing platforms. The list updates daily.")
        busiest = [v["name"].split(",")[0].strip() for v in sorted(venues, key=lambda v: -v["shows"])[:3]]
        q_where = f"Where can I see live music in {disp}?"
        a_where = ((f"The venues with the most upcoming shows in {disp} right now are " +
                    (", ".join(busiest[:-1]) + " and " + busiest[-1] if len(busiest) > 1 else busiest[0]) +
                    ". Every venue on this page is ranked by what's on, with ticket links.")
                   if busiest else f"Live music venues in {disp} appear here as soon as they have a show on sale.")
        faqs = [(q_next, a_next), (q_where, a_where)]
        next_faq_html = "".join(f'<h3 style="font-size:15px;font-weight:800;margin:16px 0 4px">{esc(q)}</h3>'
                                f'<p style="font-size:14px;color:var(--muted);line-height:1.7">{esc(a)}</p>' for q, a in faqs)
        faq_ld = ('<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "FAQPage",
                  "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]})
                  + '</script>')
        page = page.replace("</head>", "  " + faq_ld + "\n</head>", 1)
        page += f'''
<div class="page">
  <div class="crumb"><a href="/">Home</a> / <a href="/venues/">Venues</a> / {esc(c["name"])}</div>
  <div class="eyebrow">{esc(c["name"])} live venues · gigs &amp; concerts</div>
  <h1>Upcoming concerts in {esc(disp)}</h1>
  <p class="lead">{FLAVOR.get(slug, "The rooms hosting live music in " + esc(c["name"]) + ".")} Every upcoming concert in {esc(c["name"])} right now, ranked by what's on, not a stale list from last month. Tap a show for tickets, or see the full <a href="/live/" style="color:var(--pink-text);font-weight:700">festivals &amp; tours calendar</a>.{scene_link}</p>
  <div class="stat">{c["venue_count"]} venues · {c["show_count"]} upcoming shows · updated {updated}</div>

  <div class="next-step" style="margin:24px 0 0;border:2px solid #241B2E;border-radius:14px;background:#D2F6EC;box-shadow:3px 3px 0 #241B2E;padding:18px 20px;color:#241B2E">
    <p style="font-size:17px;font-weight:800;margin:0 0 6px;color:#241B2E">Want to play these rooms?</p>
    <p style="font-size:15px;line-height:1.6;margin:0 0 12px;color:#241B2E">Bookers look for artists with a following. Get featured on Indie Music India and added to IIM Radio, our Spotify playlist. Free, no pay-for-play.</p>
    <a href="/submit/" style="display:inline-block;background:#FF4D8D;color:#241B2E;font-weight:800;font-size:15px;padding:11px 22px;border:2px solid #241B2E;border-radius:999px;text-decoration:none">Submit your music, free &rarr;</a>
  </div>

  <div class="cta" style="margin-top:24px">
    <h3>Run one of these venues?</h3>
    <p>If you book live shows, you're probably already listed below, pulled automatically from public ticketing listings. Want to stand out instead? A featured placement puts you in your own spot at the top of this page.</p>
    <a class="btn" href="mailto:sibyjohn0@gmail.com?subject=Venue%20listing%20for%20indiemusicindia.com">Check your listing &rarr;</a>
    <a style="display:inline-block;margin-left:14px;font-size:13px;font-weight:700;color:var(--pink-text)" href="mailto:sibyjohn0@gmail.com?subject=Featured%20venue%20placement%20on%20indiemusicindia.com">Ask about featured placement &rarr;</a>
  </div>

  <h2 class="sec">Live music venues in {esc(c["name"])}, by what's on</h2>
{cards}
{more_block}
  <section style="margin:36px 0">
    <h2 style="font-size:18px;font-weight:800;margin-bottom:14px">About live music in {esc(c["name"])}</h2>
    {next_faq_html}
    <h3 style="font-size:15px;font-weight:800;margin:16px 0 4px">What counts as a venue on this list?</h3>
    <p style="font-size:14px;color:var(--muted);line-height:1.7">A room, bar, club or outdoor space in {esc(c["name"])} with an actual show booked on its calendar right now, pulled from public ticketing platforms daily. We don't list venues with no upcoming date.</p>
    <h3 style="font-size:15px;font-weight:800;margin:16px 0 4px">How do I book one of these venues?</h3>
    <p style="font-size:14px;color:var(--muted);line-height:1.7">Most venues here book directly rather than through a platform, so the ticketing page's organiser contact is usually the fastest route in.</p>
    {f'<h3 style="font-size:15px;font-weight:800;margin:16px 0 4px">New to the {esc(c["name"])} scene?</h3><p style="font-size:14px;color:var(--muted);line-height:1.7">Our <a href="/guides/independent-music-scene-{slug}/" style="color:var(--pink-text);font-weight:700">{esc(c["name"])} scene guide</a> covers how the circuit works here, from first gigs to the rooms worth chasing.</p>' if slug in ("mumbai","bengaluru","delhi","hyderabad","pune","goa") else ''}
  </section>
  <div class="cta">
    <h3>Play one of these rooms?</h3>
    <p>We help independent Indian artists get heard, get paid and get on stage.</p>
    <a class="btn" href="/programme/">The programme →</a>
    <a class="btn ghost" href="/live/">Festivals &amp; tours →</a>
  </div>
</div>
{FOOT}'''
        d = VDIR / slug
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(page.replace(" — ", ", ").replace("—", ", ").replace(" – ", ", ").replace("–", "-"))

    n_pages = 1 + len(cities)
    print(f"generate_venue_pages: wrote {n_pages} pages ({tot_v} venues) to {VDIR}")
    sync_sitemap([slug for slug, c in cities.items() if indexable(slug, c)])


def indexable(slug, c):
    """A city is indexable once it has cleared the venue bar, and it stays that
    way: once its URL is in sitemap.xml, a quiet week (fewer venues with dates)
    must not noindex a page Google already ranks. Kolkata dropped to 2 venues
    on 2026-12-24 while ranking ~10 for "concerts in kolkata" and got noindexed."""
    if slug in ORIGINAL or c["venue_count"] >= INDEX_MIN_VENUES:
        return True
    sm = (Path(__file__).resolve().parent.parent / "sitemap.xml").read_text()
    return f"<loc>https://indiemusicindia.com/venues/{slug}/</loc>" in sm


def sync_sitemap(indexable_slugs):
    """A city that graduates past INDEX_MIN_VENUES becomes indexable; add it to
    sitemap.xml so Google can find it (nothing else adds city URLs). Never
    removes entries: a city that dips below the bar keeps its sitemap URL and
    stays indexable (see indexable())."""
    sm_path = Path(__file__).resolve().parent.parent / "sitemap.xml"
    sm = sm_path.read_text()
    added = []
    for slug in sorted(indexable_slugs):
        loc = f"https://indiemusicindia.com/venues/{slug}/"
        if f"<loc>{loc}</loc>" in sm:
            continue
        entry = (f"  <url><loc>{loc}</loc><lastmod>{datetime.date.today().isoformat()}</lastmod>"
                 "<changefreq>daily</changefreq><priority>0.7</priority></url>\n")
        sm = sm.replace("</urlset>", entry + "</urlset>")
        added.append(slug)
    if added:
        sm_path.write_text(sm)
        print(f"generate_venue_pages: added {', '.join(added)} to sitemap.xml")


if __name__ == "__main__":
    build()
