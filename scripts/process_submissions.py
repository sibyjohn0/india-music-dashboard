#!/usr/bin/env python3
"""process_submissions.py -- triage new "Submit Your Music" form rows unattended.

For each new row in data/submissions.json:
  - Skip (flag for manual review) if it's a duplicate of an already-featured
    artist, or if its Spotify link doesn't actually resolve (no verifiable
    released music -- the same bar used manually all along for holds like
    SKY-APE/Deepansh).
  - Otherwise: insert a new card into artists/index.html, add one of their
    tracks to the IIM Radio Spotify playlist (scripts/iim_radio.py), and send
    the artist the standard feature email immediately via Gmail SMTP.

Writes a digest (GITHUB_OUTPUT if present, else stdout) listing what was
auto-featured and what was skipped and why, for the "needs a human" email.

Known tradeoff, by design, to keep this reliably automatable without a human
in the loop: the auto-written card bio is a trimmed version of the artist's
own submitted bio text, not a hand-written summary. City is inferred from a
simple keyword scan over known city/state names already used as filter pills,
defaulting to "Across India" when nothing matches -- same fallback used
manually throughout this project. Geography (is this actually India-relevant)
and AI-disclosure framing are NOT auto-filtered; they are noted in the digest
as a "heads up" rather than blocking the feature, since those calls were
judgment-based rather than rule-based even when done by hand.
"""
import html as html_mod
import json
import os
import re
import smtplib
import sys
import time
import urllib.error
import urllib.request
from base64 import b64encode
from email.mime.text import MIMEText
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_feature_card
import render_feature_endcard
from iim_radio import PLAYLIST_URL, add_to_radio
from make_feature_reel import make_reel

SPOTIFY_CLIENT_ID = os.environ.get("SPOTIFY_CLIENT_ID", "")
SPOTIFY_CLIENT_SECRET = os.environ.get("SPOTIFY_CLIENT_SECRET", "")
_spotify_token, _spotify_token_expiry = None, 0

REPO = Path(__file__).resolve().parent.parent
SUBMISSIONS = REPO / "data" / "submissions.json"
PROCESSED = REPO / "data" / "submissions-processed.json"
ARTISTS_HTML = REPO / "artists" / "index.html"
# NOT under social/ -- that whole directory is gitignored ("Social posts are
# our IP -- nothing under social/ is committed or published"), which would
# make every reel link in a feature email 404 for the recipient. This path
# gets committed and deployed by GitHub Pages like any other site asset.
REELS_DIR = REPO / "features" / "auto"

GMAIL_USER = os.environ.get("GMAIL_USERNAME")
GMAIL_PASS = os.environ.get("GMAIL_APP_PASSWORD")

GENRE_MAP = {
    "indie pop": ("indie-pop", "Indie-pop"),
    "hip hop / rap": ("hip-hop", "Hip-hop"),
    "pop": ("pop", "Pop"),
    "classical / fusion": ("classical-fusion", "Classical/Fusion"),
    "electronic": ("electronic", "Electronic"),
    "r&b / soul": ("r-b-soul", "R&B / Soul"),
    "rock / alt": ("alt-rock", "Alt rock"),
    "indie rock": ("alt-rock", "Alt rock"),
    "folk / acoustic": ("folk", "Folk"),
}

# Known city/state pills already used on /artists/. First whole-word match in the
# bio wins; anything else defaults to "Across India", the same fallback used
# manually whenever the submission gave no clear location.
CITY_MAP = [
    ("mumbai", "mumbai", "Mumbai"), ("assam", "assam", "Assam"),
    ("tripura", "tripura", "Tripura"), ("bengaluru", "bengaluru", "Bengaluru"),
    ("bangalore", "bengaluru", "Bengaluru"), ("kolkata", "kolkata", "Kolkata"),
    ("rajasthan", "rajasthan", "Rajasthan"), ("chandigarh", "chandigarh", "Chandigarh"),
    ("gurgaon", "gurgaon", "Delhi NCR"), ("gurugram", "gurgaon", "Delhi NCR"),
    ("himachal", "himachal", "Himachal"), ("kerala", "kerala", "Kerala"),
    ("madhya pradesh", "madhya-pradesh", "Madhya Pradesh"),
    ("maharashtra", "maharashtra", "Maharashtra"), ("nashik", "maharashtra", "Maharashtra"),
    ("pune", "maharashtra", "Maharashtra"), ("delhi", "gurgaon", "Delhi NCR"),
]


def esc(s):
    return html_mod.escape(str(s or ""), quote=True)


def spotify_ref(url):
    m = re.search(r"open\.spotify\.com/(?:intl-[a-z]+/)?(artist|track|album)/([A-Za-z0-9]+)", url or "")
    return (m.group(1), m.group(2)) if m else (None, None)


def _spotify_token_get():
    global _spotify_token, _spotify_token_expiry
    if _spotify_token and time.time() < _spotify_token_expiry - 30:
        return _spotify_token
    if not SPOTIFY_CLIENT_ID or not SPOTIFY_CLIENT_SECRET:
        return None
    creds = b64encode(f"{SPOTIFY_CLIENT_ID}:{SPOTIFY_CLIENT_SECRET}".encode()).decode()
    req = urllib.request.Request(
        "https://accounts.spotify.com/api/token",
        data=b"grant_type=client_credentials",
        headers={"Authorization": f"Basic {creds}", "Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            d = json.loads(r.read())
        _spotify_token = d["access_token"]
        _spotify_token_expiry = time.time() + d["expires_in"]
        return _spotify_token
    except Exception:
        return None


def spotify_resolves(kind, sid):
    """Confirm the submitted Spotify link is a real, existing artist/track/album
    via the actual Web API (not oEmbed, which 404s on bare artist URLs)."""
    token = _spotify_token_get()
    if not token:
        # No Spotify credentials available -- can't verify, so don't silently
        # pass everything through. Treat as unresolved and let a human decide.
        return False
    endpoint = {"artist": "artists", "track": "tracks", "album": "albums"}.get(kind)
    if not endpoint:
        return False
    req = urllib.request.Request(
        f"https://api.spotify.com/v1/{endpoint}/{sid}",
        headers={"Authorization": f"Bearer {token}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status == 200
    except Exception:
        return False


def queue_for_radio(url, name, email):
    from pathlib import Path as _P
    d = _P.home() / "iim_weekly"
    if not d.exists():
        return
    q = d / "radio_queue.txt"
    if url not in (q.read_text() if q.exists() else ""):
        with open(q, "a") as fh:
            fh.write(f"{url}    # {name}\n")
    p = d / "radio_pending.json"
    pend = json.loads(p.read_text()) if p.exists() else []
    if not any(x["url"] == url for x in pend):
        pend.append({"url": url, "name": name, "email": email or None})
        p.write_text(json.dumps(pend, indent=1))


def slugify(name):
    # Fold accents first (Sebastián -> sebastian) so they don't become hyphens.
    import unicodedata
    folded = unicodedata.normalize("NFKD", name or "artist").encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", folded.lower()).strip("-") or "artist"


def load_featured():
    html = ARTISTS_HTML.read_text(encoding="utf-8")
    m = re.search(
        r'"ItemList","name":"Featured independent Indian artists","numberOfItems":(\d+),'
        r'"itemListElement":(\[.*?\])\}</script>',
        html, re.S,
    )
    count = int(m.group(1))
    items = json.loads(m.group(2))
    spotify_ids, names = set(), set()
    for it in items:
        item = it["item"]
        names.add(item["name"].strip().lower())
        _, sid = spotify_ref(item.get("sameAs", ""))
        if sid:
            spotify_ids.add(sid)
    return html, count, items, spotify_ids, names


def pick_city(bio):
    low = (bio or "").lower()
    for kw, slug, label in CITY_MAP:
        if re.search(rf"\b{re.escape(kw)}\b", low):
            return slug, label
    return "across-india", "Across India"


def pick_genre(raw):
    return GENRE_MAP.get((raw or "").strip().lower(), ("", ""))


def trimmed_bio(bio):
    one_line = re.sub(r"\s+", " ", (bio or "")).strip()
    one_line = re.sub(r"https?://\S+", "", one_line).strip()
    if not one_line:
        return "Independent artist, newly featured."
    return (one_line[:157] + "...") if len(one_line) > 160 else one_line


def bump_pill(html, data_attr, value, new_count):
    pattern = rf'(data-{data_attr}="{re.escape(value)}">[^<]*<span class="pill-count">)(\d+)(</span>)'
    return re.sub(pattern, lambda m: f"{m.group(1)}{new_count}{m.group(3)}", html, count=1)


def pill_exists(html, data_attr, value):
    return re.search(rf'data-{data_attr}="{re.escape(value)}">[^<]*<span class="pill-count">', html) is not None


def add_new_pill(html, row_marker, button_html):
    """Insert a brand-new filter pill right before the closing </div></div> of that filter row."""
    idx = html.index(row_marker)
    end = html.index("</div></div>", idx)
    return html[:end] + button_html + html[end:]


def apply_pill_updates(html, attr, row_marker, deltas, label_for):
    """deltas: {slug: count_added_this_run}. Bumps existing pills, creates new ones."""
    for slug, added in deltas.items():
        if not slug or not added:
            continue
        if pill_exists(html, attr, slug):
            current = int(re.search(rf'data-{attr}="{re.escape(slug)}">[^<]*<span class="pill-count">(\d+)', html).group(1))
            html = bump_pill(html, attr, slug, current + added)
        else:
            label = label_for[slug]
            button = f'<button type="button" class="filter-pill" data-{attr}="{esc(slug)}">{esc(label)} <span class="pill-count">{added}</span></button>'
            html = add_new_pill(html, row_marker, button)
    return html


INTL_MARKER = '<div class="artist-flat-grid intl-grid">'


def insert_intl_card(html, card_html):
    """Artists based outside India go in /artists/#international, newest first."""
    idx = html.index(INTL_MARKER) + len(INTL_MARKER)
    return html[:idx] + card_html + html[idx:]


def where_based(sub):
    """'international', 'diaspora' or '' from the form's 'Where are you based?'."""
    based = (sub.get("based") or "").lower()
    if not based.startswith("outside india"):
        return ""
    return "diaspora" if "diaspora" in based else "international"


def insert_card(html, card_html):
    marker = '<div class="artist-flat-grid">\n'
    idx = html.index(marker) + len(marker)
    return html[:idx] + card_html + html[idx:]


SPOTLIGHT_SIZE = 10


def update_spotlight(html, new_spotlight_cards_newest_last):
    """Keep the 'Fresh 10' band at SPOTLIGHT_SIZE, newest first, by
    prepending this run's new cards and bumping the oldest ones out.

    A card lives in the spotlight-grid ONLY while it's one of the newest
    SPOTLIGHT_SIZE artists -- it is never also pasted into the main grid at
    the same time (that duplication, fixed 2026-12-04, is what made /artists/
    show the same artist twice). Bumped cards are returned so the caller can
    insert them into the permanent grid, losing the spotlight styling.
    """
    if not new_spotlight_cards_newest_last:
        return html, []
    # The grid may be followed by the mobile "Show all 10" button before the
    # section closes; allow it so the match never runs past the band.
    m = re.search(r'(<div class="spotlight-grid">\n)(.*?)(\n?    </div>\n(?:    <button[^\n]*\n)?  </div>)', html, re.S)
    if not m:
        return html, []
    existing = re.findall(r'<article class="[^"]*spotlight-card[^"]*".*?</article>', m.group(2), re.S)
    new_first = list(reversed(new_spotlight_cards_newest_last))
    combined = new_first + existing
    kept, bumped = combined[:SPOTLIGHT_SIZE], combined[SPOTLIGHT_SIZE:]
    new_inner = "\n".join(kept)
    new_html = html[: m.start()] + m.group(1) + new_inner + m.group(3) + html[m.end():]
    bumped_plain = [
        re.sub(r'class="[^"]*city-card[^"]*"', 'class="city-card"', c, count=1)
        for c in bumped
    ]
    return new_html, bumped_plain


TILE_PALETTE = ["#FF4D8D", "#7C3AED", "#fbbf24", "#34d399", "#60a5fa", "#f87171", "#a78bfa", "#fb923c"]


def tile_color(name):
    import hashlib
    h = int(hashlib.md5((name or "").encode()).hexdigest(), 16)
    return TILE_PALETTE[h % len(TILE_PALETTE)]


def clean_link(url):
    """Drop share-tracking query params (?si=, ?is=, utm_*, igsh, etc.) that
    YouTube and Instagram add to copied links; keep real ones like ?v=."""
    if "?" not in (url or ""):
        return url
    base, q = url.split("?", 1)
    keep = [kv for kv in q.split("&") if kv.split("=")[0] in ("v", "list", "t")]
    return base + ("?" + "&".join(keep) if keep else "")


def youtube_video_id(url):
    m = re.search(r"(?:youtube\.com/watch\?v=|youtu\.be/)([A-Za-z0-9_-]+)", url or "")
    return m.group(1) if m else None


def spotify_og_image(kind, sid):
    """Scrape the public Spotify page's og:image meta tag -- no auth needed, and
    unlike oEmbed (track/album only), this works for bare artist URLs too, which
    is most submissions. Confirmed during testing: gives a real artist/cover
    photo, not a generic fallback."""
    url = f"https://open.spotify.com/{kind}/{sid}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            body = r.read().decode("utf-8", errors="ignore")
        m = re.search(r'<meta property="og:image" content="([^"]+)"', body)
        return m.group(1) if m else None
    except Exception:
        return None


def build_card(sub, slug, city_slug, city_label, genre_slug, genre_label):
    kind, sid = spotify_ref(sub.get("spotify"))
    embed_src = f"https://open.spotify.com/embed/{kind}/{sid}?utm_source=generator"
    name = sub.get("name")
    tags = f'<span class="city-tag">{esc(city_label)}</span>'
    if genre_label:
        tags += f'<span class="artist-tag">{esc(genre_label)}</span>'
    links = [f'<a class="sp" href="https://open.spotify.com/{kind}/{sid}" target="_blank" rel="noopener">Spotify</a>']
    if sub.get("youtube"):
        links.append(f'<a href="{esc(clean_link(sub["youtube"]))}" target="_blank" rel="noopener">YouTube</a>')
    if sub.get("instagram"):
        links.append(f'<a href="{esc(clean_link(sub["instagram"]))}" target="_blank" rel="noopener">Instagram</a>')
    links_html = "\n          ".join(links)

    # Spotify's public og:image works for artist/track/album alike with no auth
    # (unlike oEmbed, which 404s on bare artist URLs) -- so it's the primary
    # source now, covering every submission that has any Spotify link at all.
    # YouTube thumbnail is just a fallback for the rare case that scrape fails.
    img_url = spotify_og_image(kind, sid)
    if not img_url:
        yt_id = youtube_video_id(sub.get("youtube"))
        if yt_id:
            img_url = f"https://img.youtube.com/vi/{yt_id}/hqdefault.jpg"

    if img_url:
        preview_inner = f'<img src="{esc(img_url)}" alt="" loading="lazy">'
    else:
        initial = (re.sub(r"[^A-Za-z0-9]", "", name or "")[:1] or "?").upper()
        preview_inner = f'<div class="tile-placeholder" style="background:{tile_color(name)}"><span class="tile-initial">{initial}</span></div>'

    card_html = f'''        <article class="city-card" id="{slug}" data-city="{city_slug}" data-genre="{genre_slug}">
            <h3 class="chart-name" title="{esc(name)}">{esc(name)}</h3>
            <div class="tag-row">{tags}</div>
            <p class="chart-note">{esc(trimmed_bio(sub.get("bio")))}</p>
            <div class="chart-preview" data-embed="{esc(embed_src)}" data-title="{esc(name)} on Spotify">{preview_inner}<button class="play-trigger" type="button" aria-label="Play preview">&#9654;</button></div>
            <div class="artist-links">{links_html}</div>
          </article>
'''
    return card_html, img_url


def build_reel(slug, name, bio_line, cover_url):
    """Generate the feature card + end card + silent reel for a newly featured
    artist, committed into the repo at features/auto/<slug>/ (NOT social/ --
    see the REELS_DIR comment above) and served directly from
    indiemusicindia.com -- no Drive/attachment credentials needed in CI, unlike
    the manual version (see memory: 2026-12-01 build notes on why inline email
    attachment and Drive upload were both ruled out here)."""
    out_dir = REELS_DIR / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    cover_path = out_dir / "cover.jpg"
    try:
        req = urllib.request.Request(cover_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            cover_path.write_bytes(r.read())
    except Exception as e:
        print(f"  reel skipped for {name}: couldn't download cover ({e})")
        return None

    try:
        feature_png = out_dir / "feature_card.png"
        end_png = out_dir / "end_card.png"
        reel_mp4 = out_dir / "reel.mp4"
        render_feature_card.render(str(cover_path), name, bio_line, str(feature_png))
        render_feature_endcard.render(str(end_png))
        make_reel(str(feature_png), str(end_png), str(reel_mp4))
    except Exception as e:
        print(f"  reel generation failed for {name}: {e}")
        return None

    return f"https://indiemusicindia.com/features/auto/{slug}/reel.mp4"


def send_feature_email(to_addr, name, highlight, reel_url=None, on_radio=False):
    if not GMAIL_USER or not GMAIL_PASS:
        print(f"  (would email {to_addr} but GMAIL creds not set, skipping send)")
        return
    reel_block = (
        f"\nWe also put together a short feature reel for you, ready to post if you'd like: {reel_url}\n"
        "\nWant your own version of this, made differently? Just let us know.\n"
        if reel_url else ""
    )
    radio_line = (
        f"You're also on IIM Radio, our running Spotify playlist of the artists we feature: {PLAYLIST_URL}\n"
        if on_radio else ""
    )
    body = f"""Hi,

{highlight}

You've been featured here: https://indiemusicindia.com/artists/

One small ask: add your "Featured on Indie Music India" badge to your website, EPK or Linktree. It takes 30 seconds and helps more people find you: https://indiemusicindia.com/featured/

{radio_line}Follow us on IG and collab with us at https://www.instagram.com/indiemusicindia.co/ (when you post your reel, add @indiemusicindia.co as a collaborator so it shows on both our profiles: tap Tag people, then Invite collaborator)
If you ever want more than a feature, here's what we do and what it costs: https://indiemusicindia.com/tiers/
{reel_block}
Siby"""
    msg = MIMEText(body)
    msg["Subject"] = "You're featured on Indie Music India"
    msg["From"] = GMAIL_USER
    msg["To"] = to_addr
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
        s.login(GMAIL_USER, GMAIL_PASS)
        s.sendmail(GMAIL_USER, [to_addr], msg.as_string())


def main():
    if not SUBMISSIONS.exists():
        print("No submissions.json, nothing to process.")
        return

    submissions = json.loads(SUBMISSIONS.read_text())
    processed = json.loads(PROCESSED.read_text()) if PROCESSED.exists() else []
    processed_set = set(processed)

    new_rows = [s for s in submissions if s["timestamp"] not in processed_set]
    if not new_rows:
        print("No new submissions.")
        return

    html, count, items, spotify_ids, names = load_featured()
    featured_count = count
    new_list_items = []
    featured_lines, skipped_lines = [], []
    city_deltas, city_labels = {}, {}
    genre_deltas, genre_labels = {}, {}
    new_spotlight_cards = []
    intl_cards = []

    for sub in new_rows:
        name = (sub.get("name") or "").strip()
        kind, sid = spotify_ref(sub.get("spotify"))
        name_dupe = name.lower() in names
        spotify_dupe = sid and sid in spotify_ids

        if name_dupe or spotify_dupe:
            skipped_lines.append(f"- {name}: looks like a duplicate of an already-featured artist")
            processed_set.add(sub["timestamp"])
            continue

        if not sid or not spotify_resolves(kind, sid):
            skipped_lines.append(f"- {name}: no working Spotify link, nothing verifiable to feature yet")
            processed_set.add(sub["timestamp"])
            continue

        city_slug, city_label = pick_city(sub.get("bio"))
        base = where_based(sub)
        if base == "diaspora":
            city_slug, city_label = "diaspora", "Diaspora"
        elif base == "international":
            city_slug, city_label = "international", "International"
        genre_slug, genre_label = pick_genre(sub.get("genre"))
        slug = slugify(name)

        card_html, cover_img_url = build_card(sub, slug, city_slug, city_label, genre_slug, genre_label)
        # A new artist's card lives ONLY in the spotlight strip at first (never
        # duplicated into the main grid too) -- it graduates into the permanent
        # grid later, when update_spotlight() bumps it out of the SPOTLIGHT_SIZE
        # window. See the 2026-12-04 fix: this used to paste a full second copy
        # into both places, which read as literal duplicate cards on the page.
        if base == "international":
            intl_cards.append(card_html)
        else:
            new_spotlight_cards.append(card_html.replace('class="city-card"', 'class="city-card spotlight-card"', 1))
        featured_count += 1
        new_list_items.append({
            "@type": "ListItem", "position": featured_count,
            "item": {"@type": "MusicGroup", "name": name,
                     "sameAs": f"https://open.spotify.com/{kind}/{sid}",
                     "url": f"https://indiemusicindia.com/artists/#{slug}",
                     **({"genre": genre_label} if genre_label else {})},
        })
        names.add(name.lower())
        spotify_ids.add(sid)
        city_deltas[city_slug] = city_deltas.get(city_slug, 0) + 1
        city_labels[city_slug] = city_label
        if genre_slug:
            genre_deltas[genre_slug] = genre_deltas.get(genre_slug, 0) + 1
            genre_labels[genre_slug] = genre_label

        geo_flag = " (International section)" if base == "international" else ""
        bio_low = (sub.get("bio") or "").lower()
        if not sub.get("based") and any(k in bio_low for k in ("bulgaria", "portugal", "lisbon", "korea", "seoul", "california", "sweden", "canada", "usa", "uk")):
            geo_flag = " (mentions a non-India location -- if not diaspora, move the card to the International section, artists/#international)"
        ai_flag = " (disclosed AI-assisted production)" if "ai" in bio_low and ("suno" in bio_low or "ai-generated" in bio_low or "ai tools" in bio_low) else ""
        # Every feature also goes on IIM Radio (standing rule, 2026-12-17).
        radio_status = add_to_radio(sub.get("spotify"), sub.get("bio") or "")
        on_radio = radio_status.startswith(("added", "already"))
        if not on_radio and sub.get("spotify") and not os.environ.get("GITHUB_ACTIONS"):
            # Local runs: queue it, and note who to tell once it lands
            # (~/iim_weekly/radio_flush.py emails them). Kept outside the repo: emails are private.
            queue_for_radio(sub.get("spotify"), name, (sub.get("email") or "").strip())
        where = ""
        if sub.get("based") or sub.get("audience"):
            where = f" -- based: {sub.get('based') or '?'}, listeners mostly: {sub.get('audience') or '?'}"
        featured_lines.append(f"- {name}{where}{geo_flag}{ai_flag} [{radio_status}]")

        reel_url = build_reel(slug, name, trimmed_bio(sub.get("bio")), cover_img_url) if cover_img_url else None

        email = (sub.get("email") or "").strip()
        if email and "@" in email:
            send_feature_email(email, name, trimmed_bio(sub.get("bio")), reel_url, on_radio)

        processed_set.add(sub["timestamp"])

    if intl_cards:
        html = insert_intl_card(html, "".join(reversed(intl_cards)))
    if new_spotlight_cards or intl_cards:
        if new_spotlight_cards:
            html, bumped_cards = update_spotlight(html, new_spotlight_cards)
            if bumped_cards:
                html = insert_card(html, "".join(bumped_cards))
        items_json = json.dumps(items + new_list_items, ensure_ascii=False)
        html = re.sub(
            r'("ItemList","name":"Featured independent Indian artists","numberOfItems":)\d+(,"itemListElement":)\[.*?\](\}</script>)',
            lambda m: f"{m.group(1)}{featured_count}{m.group(2)}{items_json}{m.group(3)}",
            html, count=1, flags=re.S,
        )
        html = apply_pill_updates(html, "city", '<div class="filter-row"><span class="filter-label">City</span>', city_deltas, city_labels)
        html = apply_pill_updates(html, "genre", '<div class="filter-row"><span class="filter-label">Genre</span>', genre_deltas, genre_labels)
        ARTISTS_HTML.write_text(html, encoding="utf-8")
        # One page per featured artist (/artists/<id>/), plus sitemap entries.
        import subprocess
        subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_artist_pages.py")], check=False)

    PROCESSED.write_text(json.dumps(sorted(processed_set), indent=2))

    subject = f"Indie Music India -- {len(featured_lines)} featured, {len(skipped_lines)} need a look"
    body_lines = []
    if featured_lines:
        body_lines.append("Auto-featured and emailed:")
        body_lines += featured_lines
        body_lines.append("")
    if skipped_lines:
        body_lines.append("Skipped, needs a decision:")
        body_lines += skipped_lines
    body = "\n".join(body_lines) if body_lines else "Nothing new to report."

    gh_output = os.environ.get("GITHUB_OUTPUT")
    has_activity = bool(featured_lines or skipped_lines)
    if gh_output:
        with open(gh_output, "a") as out:
            out.write(f"has_activity={'true' if has_activity else 'false'}\n")
            out.write(f"subject={subject}\n")
            out.write("body<<BODYEOF\n")
            out.write(body + "\n")
            out.write("BODYEOF\n")
    print(subject)
    print(body)


if __name__ == "__main__":
    main()
