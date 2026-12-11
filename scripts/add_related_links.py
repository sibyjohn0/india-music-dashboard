#!/usr/bin/env python3
"""add_related_links.py: add a "Related templates and guides" block to every
toolkit page and guide, so no page is an orphan.

Why: in Dec 2026 every toolkit page had exactly one internal link pointing at
it (from /resources/) and several guides had none, and 41 of 151 sitemap pages
got zero Google impressions. Internal links are how Google finds and weighs a
page, so each page now links to its topic neighbours and the matching guides.

Idempotent: the block sits between RELATED_START/RELATED_END markers and is
replaced on every run. build_guides.py and build_toolkit_pages.py call this at
the end, so a rebuild keeps the links.

Run:  python3 scripts/add_related_links.py
"""
import html, re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
START, END = "<!-- RELATED_START -->", "<!-- RELATED_END -->"

# Toolkit pages grouped by topic. A page links to the others in its group.
TOOLKIT_GROUPS = {
    "release": ["new-release-checklist", "single-release-plan", "release-plan-example", "album-release-plan-timeline",
                "label-copy-template", "song-master-metadata-sheet", "isrc-upc-code-guide", "distribution-guide-india",
                "streaming-playlist-target-sheet-india", "lyric-sheet-template"],
    "money": ["album-budget-template", "artist-finances-template", "cashflow-tracking-template", "daily-bookkeeping-template",
              "monthly-expenses-template", "monthly-revenue-template", "annual-profit-loss-template", "invoice-template-india",
              "startup-expenses-template", "new-business-opening-balance", "personal-budget-template",
              "personal-expenses-template", "personal-net-worth-sheet", "merch-sales-register",
              "merchandise-revenue-tracker", "shipping-cost-matrix-sheet", "revenue-streams-checklist", "india-music-grants-funding-guide"],
    "live": ["tour-budget-template", "tour-itinerary-template", "run-sheet-template", "tour-reference-notes",
             "booking-advance-sheet", "set-list-creating-guide", "stage-plots-input-list-guide", "show-booking-email-template",
             "tour-booking-guide-india", "diy-tour-management-guide-india", "tour-managers-101-guide-india",
             "talent-buyers-101-guide-india", "booking-agents-101-guide-india", "promoter-agreement-india"],
    "rights": ["co-writer-split-sheet", "artist-management-agreement", "producer-agreement-india", "publishing-admin-agreement-india",
               "sync-licensing-agreement-india", "royalties-101-guide-india", "iprs-ppl-registration-guide",
               "publishers-101-guide-india", "music-supervisors-101-guide-india"],
    "promo": ["album-marketing-plan-template", "marketing-forecast-template", "marketing-routine-checklist", "social-media-calendar",
              "one-sheet-example", "email-sign-up-sheet", "artist-audience-report-template", "streaming-promo-report",
              "chartmetric-spotify-for-artists-guide", "competition-analysis-template", "media-101-guide-india",
              "publicists-101-guide-india", "playlist-curators-101-guide-india", "radio-formats-101-guide-india",
              "radio-stations-programmers-101-guide-india", "diy-college-radio-promotion-guide-india",
              "diy-commercial-radio-promotion-guide-india"],
    "career": ["music-business-plan-template", "the-artist-cycle", "artist-on-boarding-checklist", "personnel-doc",
               "asset-inventory-template", "service-record-template", "genius-zone-task-audit", "industry-trends-questionnaire",
               "contact-directory-template", "record-labels-a-r-101-guide-india",
               "ultimate-guide-to-starting-an-artist-management-company-indi"],
}
# The guides each toolkit group should point at.
GROUP_GUIDES = {
    "release": ["how-to-release-a-song-in-india", "isrc-code-india", "best-music-distributor-india", "free-music-distribution-india"],
    "money": ["make-money-independent-artist-india", "how-much-indian-artists-earn-spotify", "caller-tune-hello-tune-india"],
    "live": ["book-live-gigs-independent-band-india", "independent-music-scene-mumbai", "independent-music-scene-delhi"],
    "rights": ["register-music-copyright-iprs-india", "sync-licensing-music-ads-film-india", "artist-management-india"],
    "promo": ["music-marketing-independent-artists-india", "how-to-promote-music-in-india", "pitch-music-blogs-press-india",
              "submit-music-spotify-playlists-india"],
    "career": ["artist-development-india", "artist-management-india", "how-record-labels-sign-artists-india",
               "artist-development-vs-artist-management-india"],
}
# Each guide: its toolkit group plus 3 related guides.
GUIDE_LINKS = {
    "12-week-release-plan-india": ("release", ["how-to-release-a-song-in-india", "music-marketing-independent-artists-india", "spotify-editorial-playlists-india"]),
    "artist-branding-and-positioning-india": ("promo", ["artist-development-india", "electronic-press-kit-epk-india", "build-fanbase-1000-true-fans-india"]),
    "artist-development-india": ("career", ["artist-development-vs-artist-management-india", "artist-branding-and-positioning-india", "how-to-become-an-independent-artist-india"]),
    "artist-development-vs-artist-management-india": ("career", ["artist-development-india", "artist-management-india", "how-record-labels-sign-artists-india"]),
    "artist-management-india": ("career", ["artist-development-vs-artist-management-india", "book-live-gigs-independent-band-india", "make-money-independent-artist-india"]),
    "best-music-distributor-india": ("release", ["free-music-distribution-india", "isrc-code-india", "music-platforms-independent-artists-india"]),
    "book-live-gigs-independent-band-india": ("live", ["independent-music-scene-mumbai", "independent-music-scene-bengaluru", "make-money-independent-artist-india"]),
    "build-fanbase-1000-true-fans-india": ("promo", ["how-to-get-more-listeners-india", "music-marketing-independent-artists-india", "make-money-independent-artist-india"]),
    "caller-tune-hello-tune-india": ("money", ["make-money-independent-artist-india", "best-music-distributor-india", "how-to-release-and-promote-punjabi-music-india"]),
    "electronic-press-kit-epk-india": ("promo", ["pitch-music-blogs-press-india", "artist-branding-and-positioning-india", "book-live-gigs-independent-band-india"]),
    "free-music-distribution-india": ("release", ["best-music-distributor-india", "how-to-release-a-song-in-india", "isrc-code-india"]),
    "how-much-indian-artists-earn-spotify": ("money", ["make-money-independent-artist-india", "spotify-editorial-playlists-india", "how-to-get-more-listeners-india"]),
    "how-record-labels-sign-artists-india": ("career", ["independent-record-labels-india", "artist-management-india", "artist-development-india"]),
    "how-to-become-an-independent-artist-india": ("career", ["how-to-release-a-song-in-india", "register-music-copyright-iprs-india", "build-fanbase-1000-true-fans-india"]),
    "how-to-get-more-listeners-india": ("promo", ["spotify-editorial-playlists-india", "submit-music-spotify-playlists-india", "build-fanbase-1000-true-fans-india"]),
    "how-to-promote-music-in-india": ("promo", ["music-marketing-independent-artists-india", "pitch-music-blogs-press-india", "how-to-get-more-listeners-india"]),
    "how-to-release-a-song-in-india": ("release", ["best-music-distributor-india", "free-music-distribution-india", "isrc-code-india"]),
    "how-to-release-and-promote-punjabi-music-india": ("release", ["how-to-release-a-song-in-india", "how-to-promote-music-in-india", "caller-tune-hello-tune-india"]),
    "independent-music-scene-bengaluru": ("live", ["independent-music-scene-mumbai", "independent-music-scene-pune", "book-live-gigs-independent-band-india"]),
    "independent-music-scene-delhi": ("live", ["independent-music-scene-mumbai", "independent-music-scene-bengaluru", "book-live-gigs-independent-band-india"]),
    "independent-music-scene-goa": ("live", ["independent-music-scene-mumbai", "independent-music-scene-pune", "book-live-gigs-independent-band-india"]),
    "independent-music-scene-hyderabad": ("live", ["independent-music-scene-bengaluru", "independent-music-scene-pune", "book-live-gigs-independent-band-india"]),
    "independent-music-scene-mumbai": ("live", ["independent-music-scene-pune", "independent-music-scene-goa", "book-live-gigs-independent-band-india"]),
    "independent-music-scene-pune": ("live", ["independent-music-scene-mumbai", "independent-music-scene-goa", "book-live-gigs-independent-band-india"]),
    "independent-record-labels-india": ("career", ["how-record-labels-sign-artists-india", "artist-management-india", "best-music-distributor-india"]),
    "isrc-code-india": ("release", ["register-music-copyright-iprs-india", "how-to-release-a-song-in-india", "best-music-distributor-india"]),
    "make-money-independent-artist-india": ("money", ["how-much-indian-artists-earn-spotify", "sync-licensing-music-ads-film-india", "caller-tune-hello-tune-india"]),
    "music-marketing-independent-artists-india": ("promo", ["how-to-promote-music-in-india", "build-fanbase-1000-true-fans-india", "12-week-release-plan-india"]),
    "music-platforms-independent-artists-india": ("release", ["best-music-distributor-india", "free-music-distribution-india", "caller-tune-hello-tune-india"]),
    "pitch-music-blogs-press-india": ("promo", ["electronic-press-kit-epk-india", "submit-music-spotify-playlists-india", "how-to-promote-music-in-india"]),
    "register-music-copyright-iprs-india": ("rights", ["isrc-code-india", "sync-licensing-music-ads-film-india", "make-money-independent-artist-india"]),
    "spotify-editorial-playlists-india": ("promo", ["submit-music-spotify-playlists-india", "how-to-get-more-listeners-india", "12-week-release-plan-india"]),
    "submit-music-spotify-playlists-india": ("promo", ["spotify-editorial-playlists-india", "pitch-music-blogs-press-india", "how-to-get-more-listeners-india"]),
    "sync-licensing-music-ads-film-india": ("rights", ["register-music-copyright-iprs-india", "make-money-independent-artist-india", "artist-management-india"]),
}


# Non-guide pages a guide should also point at (shown first).
EXTRA_LINKS = {
    "how-to-release-and-promote-punjabi-music-india": ["/playlist-names/punjabi/"],
    "submit-music-spotify-playlists-india": ["/playlist-names/"],
    "spotify-editorial-playlists-india": ["/playlist-names/"],
    "best-music-distributor-india": ["/distributors/distrokid-india/", "/distributors/tunecore-india/"],
    "free-music-distribution-india": ["/distributors/routenote-review/", "/distributors/amuse-review/"],
    "how-to-release-a-song-in-india": ["/distributors/distrokid-india/", "/distributors/tunecore-india/"],
    "isrc-code-india": ["/distributors/tunecore-india/"],
}


def name_of(path):
    """Short link text: the page's H1 (falls back to the title)."""
    f = REPO / path.strip("/") / "index.html"
    if not f.exists():
        return None
    h = f.read_text(encoding="utf-8", errors="ignore")
    if "http-equiv=\"refresh\"" in h[:3000]:
        return None  # redirect stub, never link to it
    m = re.search(r"<h1[^>]*>(.*?)</h1>", h, re.S) or re.search(r"<title>(.*?)</title>", h, re.S)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html.unescape(m.group(1)))).strip() if m else None


def block(title, links):
    items = "".join(
        f'<li><a href="{p}" style="color:var(--pink-text,#C2185B);font-weight:600">{html.escape(n)}</a></li>'
        for p, n in links)
    return (f'{START}\n  <section class="related-links" style="margin-top:34px">'
            f'<h2 style="font-size:20px;font-weight:800;margin:0 0 10px">{title}</h2>'
            f'<ul style="margin:0;padding-left:20px;line-height:1.9">{items}</ul></section>\n  {END}')


def insert(path, html_block):
    f = REPO / path.strip("/") / "index.html"
    h = f.read_text(encoding="utf-8")
    # strip any previous block plus the indentation before it, so re-runs change nothing
    h = re.sub(r"[ \t]*" + re.escape(START) + r".*?" + re.escape(END) + r"\n?", "", h, flags=re.S)
    i = h.find("<footer")
    j = h.rfind("</div>", 0, i)  # the page wrapper closes just before the footer
    if i < 0 or j < 0:
        return False
    h = h[:j] + "  " + html_block + "\n" + h[j:]
    f.write_text(h, encoding="utf-8")
    return True


def links_for(paths, limit):
    out = []
    for p in paths:
        n = name_of(p)
        if n and p not in [x[0] for x in out]:
            out.append((p, n))
        if len(out) == limit:
            break
    return out


def main():
    done = 0
    slug_group = {s: g for g, ss in TOOLKIT_GROUPS.items() for s in ss}
    for slug, group in slug_group.items():
        mates = [s for s in TOOLKIT_GROUPS[group] if s != slug]
        # rotate so neighbours differ page to page instead of everyone linking the first five
        k = TOOLKIT_GROUPS[group].index(slug)
        mates = mates[k % max(len(mates), 1):] + mates[:k % max(len(mates), 1)]
        links = links_for([f"/toolkit/{s}/" for s in mates], 5) + links_for([f"/guides/{g}/" for g in GROUP_GUIDES[group]], 3)
        if links and insert(f"/toolkit/{slug}/", block("Related templates and guides", links)):
            done += 1
    for slug, (group, guides) in GUIDE_LINKS.items():
        links = links_for(EXTRA_LINKS.get(slug, []), 2) + links_for([f"/guides/{g}/" for g in guides], 3) + links_for([f"/toolkit/{s}/" for s in TOOLKIT_GROUPS[group]], 4)
        if links and insert(f"/guides/{slug}/", block("Keep going: related guides and free templates", links)):
            done += 1
    print(f"add_related_links: updated {done} pages")


if __name__ == "__main__":
    main()
