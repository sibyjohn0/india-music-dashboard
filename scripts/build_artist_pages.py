#!/usr/bin/env python3
"""Build one page per featured artist at /artists/<id>/ from the cards in artists/index.html.

The cards stay the source of truth (process_submissions.py writes them). This
script reads every <article id="..."> card, writes artists/<id>/index.html with
MusicGroup structured data, links each card's name to its page, and adds the
pages to sitemap.xml. Safe to re-run; process_submissions.py calls it after
featuring new artists.

Run: python3 scripts/build_artist_pages.py
"""
import datetime as dt
import html as html_mod
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_playlist_names import REPO, esc, head, FOOT  # noqa: E402

INDEX = REPO / "artists" / "index.html"
SITEMAP = REPO / "sitemap.xml"
BASE = "https://indiemusicindia.com"


def U(x):
    return html_mod.unescape(html_mod.unescape(x))


def parse_cards(s):
    cards = []
    for m in re.finditer(r'<article class="city-card[^"]*" id="([a-z0-9-]+)"[^>]*>(.*?)</article>', s, re.S):
        cid, b = m.group(1), m.group(2)
        name = re.search(r'<h3 class="chart-name" title="([^"]*)"', b)
        if not name:
            continue
        tag = lambda c: (re.search(rf'class="{c}">([^<]*)<', b) or [None, ""])[1]
        note = re.search(r'<p class="chart-note">(.*?)</p>', b, re.S)
        embed = re.search(r'data-embed="([^"]+)"', b)
        img = re.search(r'<div class="chart-preview"[^>]*><img src="([^"]+)"', b)
        links = re.findall(r'<a(?: class="[^"]*")? href="(https?://[^"]+)"[^>]*>([^<]+)</a>', b)
        cards.append({
            "id": cid,
            "name": U(name.group(1)),
            "city": U(tag("city-tag")),
            "genre": U(tag("artist-tag")),
            "note": U(re.sub(r"<[^>]+>", "", note.group(1)).strip()) if note else "",
            "embed": U(embed.group(1)) if embed else "",
            "img": img.group(1) if img else "",
            "links": [(U(u), U(t.strip())) for u, t in links],
        })
    return cards


def where(city):
    if city.startswith("Diaspora") or "diaspora" in city:
        return "the Indian diaspora"
    if city in ("Across India", ""):
        return "India"
    if city == "International":
        return "outside India"
    return city


def page(c, cards):
    url = f"/artists/{c['id']}/"
    loc = where(c["city"])
    genre = c["genre"] or "Independent"
    place = re.sub(r"^Diaspora", "Indian diaspora", c["city"] or "India").replace("Across India", "India").replace(" · ", ", ")
    title = f"{c['name']}, {genre.title()} Artist ({place})"
    if len(title) <= 50:
        title += " | Indie Music India"
    base = f"{c['name']} is an independent {genre.lower()} artist from {loc}, featured on Indie Music India."
    note = c["note"] or base
    desc = note if len(note) >= 70 else f"{base} {note}".strip()
    desc = desc if len(note) <= 155 else note[:152].rsplit(" ", 1)[0] + "..."
    cover = REPO / "features" / "auto" / c["id"] / "cover.jpg"
    reel = REPO / "features" / "auto" / c["id"] / "reel.mp4"
    image = f"{BASE}/features/auto/{c['id']}/cover.jpg" if cover.exists() else c["img"]
    same_as = [u for u, _ in c["links"]]
    ld = [
        {"@context": "https://schema.org", "@type": "MusicGroup", "name": c["name"], "genre": genre,
         "description": note, "url": BASE + url, "sameAs": same_as, **({"image": image} if image else {})},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Featured artists", "item": BASE + "/artists/"},
            {"@type": "ListItem", "position": 3, "name": c["name"], "item": BASE + url}]},
    ]
    dump = lambda o: json.dumps(o, ensure_ascii=False).replace("</", "<\\/")
    ld_html = "\n".join(f'  <script type="application/ld+json">{dump(o)}</script>' for o in ld)
    html = head(title, desc, url, f"{c['name']} on Indie Music India", ld_html)
    if image:
        html = html.replace('content="https://indiemusicindia.com/og-image.png"', f'content="{esc(image)}"')

    embed = ""
    if c["embed"]:
        embed = (f'<iframe src="{esc(c["embed"])}" title="{esc(c["name"])} on Spotify" width="100%" height="152" '
                 'style="border:0;border-radius:12px;margin:18px 0" loading="lazy" '
                 'allow="autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture"></iframe>')
    links = " · ".join(f'<a href="{esc(u)}" target="_blank" rel="noopener" style="color:var(--pink-text);font-weight:600">{esc(t)}</a>'
                       for u, t in c["links"])
    reel_html = (f'<p>Watch the <a href="/features/auto/{c["id"]}/reel.mp4" style="color:var(--pink-text);font-weight:600">'
                 f'{esc(c["name"])} feature reel</a>.</p>') if reel.exists() else ""

    same_genre = [x for x in cards if x["id"] != c["id"] and x["genre"] == c["genre"]][:6]
    same_city = [x for x in cards if x["id"] != c["id"] and x["city"] == c["city"] and x not in same_genre][:6]

    def more(label, xs):
        if not xs:
            return ""
        items = "".join(f'<li><a href="/artists/{x["id"]}/" style="color:var(--pink-text);font-weight:600">{esc(x["name"])}</a>'
                        f' <span style="color:var(--muted)">({esc(", ".join(filter(None, [x["genre"], x["city"]])))})</span></li>' for x in xs)
        return f'<h2>{esc(label)}</h2>\n<ul style="padding-left:20px;line-height:1.9">{items}</ul>'

    body = f"""  <div class="crumb"><a href="/">Home</a> › <a href="/artists/">Featured artists</a> › {esc(c["name"])}</div>
  <div class="g-eyebrow">Featured artist · {esc(genre)} · {esc(c["city"] or "India")}</div>
  <h1>{esc(c["name"])}</h1>
  <p class="g-lead">{esc(note)}</p>
  {embed}
  <article>
<p>Listen and follow: {links}</p>
{reel_html}
<p>{esc(c["name"])} is one of the independent artists featured on Indie Music India. Every feature is picked on merit, with no pay-for-play, and featured tracks go on <a href="https://open.spotify.com/playlist/6O93d2mQY8MpPOK6hJlMru" style="color:var(--pink-text);font-weight:600">IIM Radio</a>, our Spotify playlist.</p>
{more(f"More {genre.lower()} artists", same_genre)}
{more(f"More artists from {c['city']}", same_city) if c["city"] else ""}
  </article>
  <div class="g-softcta">See all <a href="/artists/">featured Indian indie artists</a>, or <a href="/submit/">submit your own music</a> for free.</div>
"""
    return html + body + FOOT


def link_cards(s):
    """Wrap each card's name in a link to its page (once)."""
    def fix(m):
        cid, inner = m.group(1), m.group(2)
        if f'href="/artists/{cid}/"' in inner:
            return m.group(0)
        inner = re.sub(r'(<h3 class="chart-name" title="[^"]*">)(.*?)(</h3>)',
                       lambda h: f'{h.group(1)}<a href="/artists/{cid}/" style="color:inherit;text-decoration:none">{h.group(2)}</a>{h.group(3)}',
                       inner, count=1, flags=re.S)
        return m.group(0).replace(m.group(2), inner, 1)
    return re.sub(r'<article class="city-card[^"]*" id="([a-z0-9-]+)"[^>]*>(.*?)</article>', fix, s, flags=re.S)


def sync_sitemap(ids):
    sm = SITEMAP.read_text()
    today = dt.date.today().isoformat()
    add = "".join(f"  <url><loc>{BASE}/artists/{i}/</loc><lastmod>{today}</lastmod>"
                  "<changefreq>monthly</changefreq><priority>0.5</priority></url>\n"
                  for i in ids if f"<loc>{BASE}/artists/{i}/</loc>" not in sm)
    if add:
        SITEMAP.write_text(sm.replace("</urlset>", add + "</urlset>"))
    return add.count("<url>")


def main():
    s = INDEX.read_text()
    cards = parse_cards(s)
    for c in cards:
        out = REPO / "artists" / c["id"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page(c, cards).replace("—", ", "))
    INDEX.write_text(link_cards(s))
    added = sync_sitemap([c["id"] for c in cards])
    print(f"build_artist_pages: {len(cards)} artist pages, {added} new sitemap URLs")


if __name__ == "__main__":
    main()
