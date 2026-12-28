#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_toolkit_pages.py — turn the pulled toolkit docs into branded on-site pages.

Reads ~/Downloads/iim_toolkit/manifest.json + <slug>.txt (from fetch_toolkit_docs.py),
parses each doc's plain text into structure (headings/paragraphs/lists), and writes a
branded /toolkit/<slug>/index.html (poppy design, nav.js, schema, responsive). Guides
and checklists get the article/checklist layout; templates/agreements get the content
plus a "Make your own copy" button to the source Doc.

Run: python3 scripts/build_toolkit_pages.py
"""
import json, re, html
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SRC = Path.home()/"Downloads"/"iim_toolkit"
OUT = REPO/"toolkit"

def esc(s):
    s=str(s).replace(' — ', ', ').replace('—', ', ').replace('–','-')
    return html.escape(s, quote=True)
def clean_head(v):
    v=re.sub(r'^[^0-9A-Za-z]+|[^0-9A-Za-z)\"\']+$','',v).strip()
    return v
def slugify(t): return re.sub(r"[^a-z0-9]+","-",t.lower()).strip("-")[:60]

SMALL = {"a","an","the","and","or","but","of","to","in","on","for","at","by","with","vs","via","from","your","you"}
ACR = {"IPRS","PPL","PRO","PROS","ISRC","UPC","EP","EPS","LP","EPK","EPKS","DSP","DSPS","DIY","UGC","PR",
       "NDA","GST","PAN","TDS","FAQ","FAQS","USP","USPS","CTA","CTAS","KPI","KPIS","ROI","DM","DMS","IG","YT",
       "US","UK","EU","AI","URL","URLS","API","APIS","RSS","CD","CDS","DJ","DJS","MC","TV","FM","AM","B2B",
       "A&R","NOC","TAN","ITR","MRP","OTT","SEO","QR","PDF","CSV","AR","VR","ID","IDS","UPI","NEFT","IMPS","HD","4K","CA","P&L"}

def cap(w):
    for j,ch in enumerate(w):
        if ch.isalpha(): return w[:j]+w[j].upper()+w[j+1:].lower()
    return w

def smart_title(s):
    words=s.split(); out=[]
    for i,w in enumerate(words):
        core=re.sub(r"[^A-Za-z&]","",w)
        if core.upper() in ACR: out.append(w.upper())
        elif core.lower() in SMALL and i!=0: out.append(w.lower())
        else: out.append(cap(w))
    return " ".join(out)

SHEET_KW = ("budget","profit","loss","p-l","cashflow","cash-flow","expense","revenue",
            "forecast","tracker","matrix","net-worth","finances","bookkeeping","inventory","cost-")
def is_sheet(slug): return any(k in slug for k in SHEET_KW)

# GSC showed these two ranking page-1 (pos 5-6) with ~500 combined impressions
# and literally zero clicks -- well below the typical CTR curve for that
# position, so the generic "<Topic> Guide" title wasn't pulling its weight.
# Hand-tuned, evidence-based overrides; everything else keeps the auto title.
TITLE_OVERRIDE = {
    "stage-plots-input-list-guide": "Stage Plot: What Venues Actually Want",
    "playlist-curators-101-guide-india": "How to Pitch Playlist Curators in India",
    # GSC showed "day sheet template tour manager" (19 impressions, position
    # 42.6) landing on this page, but the title never says "day sheet" --
    # only "run sheet", a near-synonym in touring. Added the alt term.
    "run-sheet-template": "Day Sheet / Run Sheet Template for Tour Managers (India)",
}
DESC_OVERRIDE = {
    # SEO pass 11 Dec 2026: the auto-extracted first line was too short or off-topic for these.
    "album-marketing-plan-template": "A free album marketing plan template for Indian artists: goals, audience, content, PR, playlist and ad plans week by week. Works for singles and EPs too.",
    "contact-directory-template": "A free contact directory template for musicians in India: keep promoters, venues, press, curators, brands and collaborators in one sheet you can actually use.",
    "genius-zone-task-audit": "A free task audit for artists: sort your weekly work into what only you can do and what to hand off, so more of your time goes into music.",
    "industry-trends-questionnaire": "A free questionnaire for tracking India's music industry trends: who broke through, what drove it, and what it means for your next release and strategy.",
    "isrc-upc-code-guide": "What ISRC and UPC codes are, how they differ, why they matter for getting paid, and how independent artists in India get both free through a distributor.",
    "publicists-101-guide-india": "What music publicists do in India, what PR costs, when you actually need one, and how to find and judge a publicist before you pay for a campaign.",
    "publishers-101-guide-india": "What music publishers do in India, how publishing royalties work, and when an independent songwriter needs a publisher versus registering with IPRS alone.",
    "radio-formats-101-guide-india": "The radio formats in India explained: FM, community, college and online radio, what each one plays, and which ones are realistic for an independent artist.",
    "talent-buyers-101-guide-india": "Who talent buyers are in India's live music scene, how they decide who to book, and how independent artists can build relationships that lead to paid slots.",
    "tour-booking-guide-india": "How to book a tour in India as an independent artist: routing cities, pitching venues and promoters, deals and fees, and the paperwork to confirm each show.",
    "tour-budget-template": "A free tour budget template for Indian musicians: travel, stay, crew, gear and per diems against fees and merch, so you know if a tour pays before you book it.",
    "tour-itinerary-template": "A free tour itinerary template for bands and artists in India: travel, call times, venues, stays and contacts for every day, ready to share with the whole crew.",
    "tour-managers-101-guide-india": "What a tour manager does, when an independent artist in India needs one, what they cost, and how to find and work with a good tour manager.",
    "stage-plots-input-list-guide": "What to put on a stage plot and input list for Indian venues, and why sending one in advance changes how a venue treats your band on load-in day.",
    "playlist-curators-101-guide-india": "How independent Indian playlist curators actually work, what makes them add a track, and how to pitch without sounding like a form email.",
    "run-sheet-template": "A free day sheet and run sheet template for touring in India: load-in, soundcheck, doors and set times in one sheet your tour manager and the venue can both follow.",
}

SEO_TITLE_OVERRIDE = {
    "tour-managers-101-guide-india": "Tour Manager: What They Do and How to Hire One (India)",
    "chartmetric-spotify-for-artists-guide": "Chartmetric & Spotify for Artists: How to Read Your Data",
    "radio-stations-programmers-101-guide-india": "FM Radio Stations in India: How to Get Your Song Played",
    "co-writer-split-sheet": "Split Sheet Template for Songwriters (Free)",
    "record-labels-a-r-101-guide-india": "A&R and Record Labels in India: How Artists Get Signed",
    "stage-plots-input-list-guide": "Stage Plot & Input List: What Venues Actually Want",
    "tour-itinerary-template": "Free Tour Itinerary Template for Musicians",
    "music-business-plan-template": "Free Music Business Plan Template for Artists",
    "invoice-template-india": "Free Musician Invoice Template (India)",
    "playlist-curators-101-guide-india": "How to Pitch Playlist Curators in India",
    "run-sheet-template": "Day Sheet / Run Sheet Template for Tour Managers (India)",
    "new-release-checklist": "New Release Checklist for Indian Artists (free, week by week)",
    "ultimate-guide-to-starting-an-artist-management-company-indi": "How to Start an Artist Management Company in India",
    "distribution-guide-india": "Music Distribution Guide for Indian Artists",
    "india-music-grants-funding-guide": "Music Grants & Funding in India: A Guide for Artists",
    "one-sheet-example": "Music One Sheet Example (Free Template)",
    "set-list-creating-guide": "How to Make a Set List: A Guide for Artists",
    "media-101-guide-india": "Music Media in India: A 101 Guide for Artists",
}
SHEETY = ("Template","Sheet","Checklist","Tracker","Register","Calendar","Example","Matrix","Report","Doc","Audit","Questionnaire","Balance","Timeline","Plan","Notes","Inventory")

def seo_title(slug, title):
    """Search-facing <title> for a toolkit page: say what it is and who it's for,
    instead of '<Name> · Indie Music India Toolkit'."""
    t = SEO_TITLE_OVERRIDE.get(slug)
    if not t:
        india = "(India)" in title
        base = title.replace(" (India)", "").strip()
        if base.endswith(" 101 Guide"):
            t = f"{base[:-len(' 101 Guide')]} in India: A 101 Guide for Artists"
        elif base.endswith(" Guide") or base.endswith(" Guide"):
            t = f"{base} for Indian Artists"
        elif "Agreement" in base:
            t = f"{base}: Free Template" + (" (India)" if india else "")
        elif any(k in base for k in SHEETY):
            t = f"Free {base} for Musicians" + (" (India)" if india else "")
        else:
            t = base + (" (India)" if india else "")
    return t + " | Indie Music India" if len(t) <= 45 else t


def kind(title):
    t = title.lower()
    if "checklist" in t: return "checklist"
    if any(w in t for w in ["template","agreement","sheet","directory","contract","rider",
                            "itinerary","invoice","one sheet","questionnaire","audit","planner","tracker"]):
        return "template"
    return "guide"

#   BUG FOUND BY HAND (2026-11-16): source docs list fields one per line with
#   no blank line between them -- "Website:" / "Pricing model:" / "Royalty
#   split:" under DISTROKID, for instance. Since fp() only flushed the
#   paragraph buffer on a blank line (or a heading/bullet), every consecutive
#   field line got glued into ONE run-on paragraph via " ".join(para) before
#   any per-line formatting ever ran -- that's the actual source of the
#   "dense wall of text" toolkit pages the cosmetic audit flagged, not a
#   missing bold rule. Detect a short "Label: ..." line and emit it as its
#   own block immediately, so it can never merge with its neighbors.
FIELD_RE = re.compile(r"^([A-Z][\w /&'()-]{1,45}):\s*(.*)$")

def parse(txt, title):
    lines = txt.replace("﻿","").split("\n")
    blocks=[]; para=[]; ul=[]
    def fp():
        if para: blocks.append(("p"," ".join(para))); para.clear()
    def fu():
        if ul: blocks.append(("ul", ul[:])); ul.clear()
    for raw in lines:
        ln = raw.strip()
        if not ln:
            fp(); fu(); continue
        if len(ln)>3 and set(ln) <= set("━—–-=_·. "):   # divider line
            fp(); fu(); continue
        # BUG FOUND BY HAND (2026-11-17): this only caught the pipe-separated
        # subtitle variant ("Toolkit | Recording Kit"). 14 "Money Kit" docs
        # use an em dash instead ("Toolkit — Money Kit"), which slipped past
        # this filter, got treated as real content, and became both the meta
        # description AND visible body text -- identically, on all 14 pages.
        if "Artist Management Toolkit" in ln and re.search(r"[|—–]", ln):
            continue
        # Field-detection runs BEFORE the heading check: an all-caps blank-fill
        # line like "SONG TITLE: ___" or "ISRC: ___" is >85% uppercase and
        # under 70 chars, so the heading heuristic below would otherwise
        # claim it first -- then the template-page path drops any heading
        # containing "_" as a misdetected table-footer row, taking the whole
        # field (not just its blank) down with it.
        # A real section heading can also end in a bare colon ("INSTRUMENTATION:")
        # with nothing else on that line -- the actual content follows on later
        # lines. Only treat a colon-match as a field when there's something
        # (even just a blank-fill run of underscores) after it on the SAME line;
        # an empty remainder means it's a heading, not a field.
        fm = FIELD_RE.match(ln)
        if fm and "." not in fm.group(1) and fm.group(2).strip():
            fp(); fu(); blocks.append(("field", (fm.group(1), fm.group(2)))); continue
        letters=[c for c in ln if c.isalpha()]
        is_head = letters and sum(c.isupper() for c in letters)/len(letters) > 0.85 and len(ln) < 70
        if is_head:
            h = ln.strip(":")
            if h.upper() == title.upper():   # doc's own title repeated inside body -> drop it
                fp(); fu(); continue
            fp(); fu(); blocks.append(("h2", smart_title(h) if h.isupper() else h)); continue
        if ln[0] in "•-*▪◦" or ln.startswith("☐") or ln[:3] in ("[ ]","[]"):
            fp(); ul.append(re.sub(r"^[•\-*▪◦☐\[\]\s]+","",ln)); continue
        fu(); para.append(ln)
    fp(); fu()
    # drop a leading heading that just repeats the title
    if blocks and blocks[0][0]=="h2" and blocks[0][1].lower().strip()==title.lower().strip():
        blocks=blocks[1:]
    return blocks

def _noise(x): return "|" in x or "___" in x  # table rows / fill-in blanks
def render_blocks(blocks, as_checklist):
    out=[]
    for typ, val in blocks:
        if typ=="h2":
            if _noise(val): continue
            val=clean_head(val)
            if len(re.sub(r'[^A-Za-z]','',val))<2: continue
            out.append(f'      <h2>{esc(val)}</h2>')
        elif typ=="p":
            if _noise(val): continue
            if len(val)<80 and val.endswith(":"):   # a field/label line
                out.append(f'      <p><b>{esc(val)}</b></p>')
            else:
                out.append(f'      <p>{esc(val)}</p>')
        elif typ=="field":
            label, rest = val
            rest = rest.strip().strip("_").strip()   # drop fill-in blanks, keep real values
            out.append(f'      <p><b>{esc(label)}:</b>{" " + esc(rest) if rest else ""}</p>')
        elif typ=="ul":
            val=[x for x in val if not _noise(x)]
            if not val: continue
            if as_checklist:
                items="".join(f'<li><span class="box">✓</span><span class="txt">{esc(x)}</span></li>' for x in val)
                out.append(f'      <ul class="ck">{items}</ul>')
            else:
                items="".join(f'<li>{esc(x)}</li>' for x in val)
                out.append(f'      <ul>{items}</ul>')
    return "\n".join(out)

HEAD_CSS = open(REPO/"toolkit"/"new-release-checklist"/"index.html").read()
# pull the two <style> blocks + poppy link from the proof page to stay identical
STYLE = re.search(r'(<style>.*?</style>\s*<style id="mnav-css">.*?</style>)', HEAD_CSS, re.S).group(1)
POPPY = '<link rel="stylesheet" href="/assets/poppy.css?v=20261001">'

def page(doc):
    title=html.unescape(doc["title"]); did=doc["id"]; k=kind(title)
    slug=slugify(title)                        # clean URL slug (from unescaped title)
    txt=(SRC/f"{doc['slug']}.txt").read_text(encoding="utf-8", errors="ignore")  # file uses original slug
    blocks=parse(txt, title)
    first_para=""
    if k=="template":
        # Unpack the doc's explanatory content (headings, real paragraphs, lists) for SEO and
        # for the reader, but skip the fill-in noise: pipe-table rows, "Label:" fields, blank-line
        # placeholders. The editable copy + branded download carry the actual fill-in form.
        parts=[]; field_labels=[]
        for typ,val in blocks:
            if typ=="h2":
                if "|" in val or "_" in val: continue  # table-footer rows misdetected as headings
                val=clean_head(val)
                if len(re.sub(r'[^A-Za-z]','',val))<2: continue  # divider junk
                parts.append(f'      <h2>{esc(val)}</h2>')
            elif typ=="p":
                if "|" in val or "_" in val or (val.endswith(":") and len(val)<48) or len(val)<25:
                    continue
                if not first_para: first_para=val
                parts.append(f'      <p>{esc(val)}</p>')
            elif typ=="field":
                # BUG FOUND BY HAND (2026-11-16): a bare "SONG TITLE: ______"
                # fill-in line used to be dropped entirely (its "_" blank
                # tripped the noise filter above) -- fine for the blank
                # itself (the download carries the real fill-in form), but
                # it silently took the LABEL down with it, so a template
                # page could render with headings that have nothing under
                # them. A field with a real value (rare for templates, but
                # happens) still renders inline; a pure blank keeps just
                # its label, collected into a "what's inside" list instead
                # of vanishing.
                label, rest = val
                rest = rest.strip().strip("_").strip()
                if rest and "|" not in rest:
                    parts.append(f'      <p><b>{esc(label)}:</b> {esc(rest)}</p>')
                else:
                    field_labels.append(label)
            elif typ=="ul":
                clean=[x for x in val if "|" not in x and "_" not in x and len(x.strip())>2]
                if clean:
                    items="".join(f'<li>{esc(x)}</li>' for x in clean)
                    parts.append(f'      <ul>{items}</ul>')
        if field_labels:
            items="".join(f'<li>{esc(l)}</li>' for l in field_labels)
            parts.append(f'      <h2>What\'s inside this template</h2>\n      <ul>{items}</ul>')
        body="\n".join(parts)
    else:
        for typ,val in blocks:
            if typ=="p" and len(val)>40: first_para=val; break
        body=render_blocks(blocks, as_checklist=(k=="checklist"))
    url=f"https://indiemusicindia.com/toolkit/{slug}/"
    lead=("A free, ready-to-use template for independent Indian artists. Read it here, or make your own copy to fill in."
          if k=="template" else
          "A free, practical guide for independent Indian artists. Part of the Indie Music India toolkit.")
    eyebrow={"checklist":"Toolkit · Checklist","template":"Toolkit · Template","guide":"Toolkit · Guide"}[k]
    if first_para:
        d=first_para.strip()
        desc=(d[:150].rsplit(" ",1)[0]+".") if len(d)>155 else d
    else:
        desc=f"{title}. A free {k} for independent Indian musicians, part of the Indie Music India toolkit."
    if slug in TITLE_OVERRIDE: title=TITLE_OVERRIDE[slug]
    if slug in DESC_OVERRIDE: desc=DESC_OVERRIDE[slug]
    _ext = "xlsx" if is_sheet(slug) else "pdf"
    _dtype = "spreadsheet" if is_sheet(slug) else "PDF"
    copybtn=(f'''    <div class="g-cta dl-gate" data-slug="{slug}" data-file="/toolkit/{slug}/{slug}.{_ext}" data-type="{_dtype}" data-copy="https://docs.google.com/document/d/{did}/copy" data-title="{esc(title)}">
      <h3>Download this template</h3>
      <p>Free, as a neat branded {_dtype}. <a class="g-btn" href="/toolkit/{slug}/{slug}.{_ext}" download>Download the {_dtype} →</a></p>
      <p style="font-size:13px;color:var(--muted);margin-top:8px">Prefer to fill it in online? <a href="https://docs.google.com/document/d/{did}/copy" target="_blank" rel="noopener" style="color:var(--pink-text);font-weight:700">Open an editable copy →</a></p></div>'''
      if k=="template" else
      '''    <div class="g-cta"><h3>Want a second pair of hands?</h3>
      <p>We work with a few independent Indian artists at a time, hands-on, one month to start, no cut of your music.</p>
      <a class="g-btn" href="/programme/">Get a real team behind your music →</a></div>''')
    ld1='{"@context":"https://schema.org","@type":"Article","headline":%s,"description":%s,"image":"https://indiemusicindia.com/og-image.png","datePublished":"2026-09-15","dateModified":"2026-09-15","author":{"@type":"Organization","name":"Indie Music India"},"publisher":{"@type":"Organization","name":"Indie Music India","logo":{"@type":"ImageObject","url":"https://indiemusicindia.com/logo.png","width":512,"height":512}},"mainEntityOfPage":%s}' % (json.dumps(title),json.dumps(desc),json.dumps(url))
    ld2='{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":"https://indiemusicindia.com/"},{"@type":"ListItem","position":2,"name":"Resources","item":"https://indiemusicindia.com/resources/"},{"@type":"ListItem","position":3,"name":%s,"item":%s}]}' % (json.dumps(title),json.dumps(url))
    return f'''<!DOCTYPE html>
<html lang="en-IN">
<head>
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-R7EYMGZEJZ"></script>
  <script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-R7EYMGZEJZ');</script>
  <meta charset="UTF-8" /><meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(seo_title(slug, title))}</title>
  <meta name="description" content="{esc(desc)}" />
  <link rel="canonical" href="{url}" />
  <meta property="og:title" content="{esc(seo_title(slug, title))}" />
  <meta property="og:description" content="{esc(desc)}" />
  <meta property="og:url" content="{url}" />
  <meta property="og:type" content="article" />
  <meta property="og:image" content="https://indiemusicindia.com/og-image.png" />
  <meta name="twitter:card" content="summary_large_image" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  {STYLE}
  {POPPY}
  <script type="application/ld+json">{ld1}</script>
  <script type="application/ld+json">{ld2}</script>
  <link rel="icon" href="/favicon.ico" sizes="any">
  <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
</head>
<body>
  <header><div class="logo"><a href="/" style="color:inherit;text-decoration:none">◉ Indie Music India</a><span style="display:block;font-weight:400;font-size:11px;letter-spacing:0;color:var(--muted);margin-top:2px;">Free tools &amp; data for India's independent music scene</span></div></header>
  <button type="button" class="mnav-burger" aria-label="Menu" aria-expanded="false"><span></span><span></span><span></span></button>
  <nav class="js-primnav"><a class="tab" href="/">Home</a></nav>
  <div class="page">
    <div class="crumb"><a href="/">Home</a> › <a href="/resources/">Resources</a> › <a href="/resources/#toolkit">Toolkit</a> › {esc(title)}</div>
    <div class="g-eyebrow">{eyebrow}</div>
    <h1>{esc(title)}</h1>
    <p class="g-lead">{lead}</p>
    <article>
{body}
      <p class="g-updated">Free to read · Part of the Indie Music India toolkit · Updated September 2026</p>
    </article>
{copybtn}
  </div>
  <footer>
    <div class="footer-logo">◉ Indie Music India</div>
    <div class="footer-links"><a href="/">Home</a><a href="/programme/">Programme</a><a href="/about/">About</a><a href="/radar.html">Radar</a><a href="/reviewers/">Reviewers</a><a href="/playlists/">Playlists</a><a href="/industry/">Industry</a><a href="/resources/">Resources</a><a href="/answers/">Answers</a><a href="/tools/royalty-calculator/">Royalty calculator</a><a href="https://instagram.com/indiemusicindia.co" target="_blank" rel="noopener">Instagram</a><a href="https://wa.me/919960025559" target="_blank" rel="noopener">WhatsApp</a></div>
  <div class="footer-copy" style="font-size:12px;opacity:.75;margin-top:6px">&copy; 2026 Indie Music India. All rights reserved. <a href="/terms/">Terms</a> &middot; <a href="/privacy/">Privacy</a></div>
</footer>
  <script>
  document.querySelectorAll('.ck li').forEach(function(li){{li.addEventListener('click',function(){{li.classList.toggle('done');}});}});
  var b=document.querySelector('.mnav-burger');
  if(b)b.addEventListener('click',function(){{document.body.classList.toggle('mnav-open');}});
  document.addEventListener('click',function(e){{var a=e.target.closest('nav.js-primnav a');if(a)document.body.classList.remove('mnav-open');}});
  </script>
  <script src="/assets/nav.js?v=20261030" defer></script>
  <script src="/assets/player.js?v=20261026" defer></script>
  <script src="/assets/gate.js" defer></script>
</body>
</html>
'''

def main():
    import shutil
    m=json.loads((SRC/"manifest.json").read_text())
    # clean previously-built pages (keep the hand-tuned proof)
    for d in OUT.iterdir():
        if d.is_dir() and d.name!="new-release-checklist": shutil.rmtree(d)
    built=[]
    for doc in m:
        title=html.unescape(doc["title"]); slug=slugify(title)
        if slug=="new-release-checklist": continue  # keep the hand-tuned proof
        d=OUT/slug; d.mkdir(parents=True, exist_ok=True)
        (d/"index.html").write_text(page(doc), encoding="utf-8")
        built.append((slug, kind(title), title))
    from collections import Counter
    print(f"Built {len(built)} toolkit pages -> {OUT}")
    for k,v in Counter(b[1] for b in built).items(): print(f"  {v} {k}")
    # write a slug list for sitemap wiring
    (SRC/"built_slugs.json").write_text(json.dumps([b[0] for b in built]+["new-release-checklist"]))

if __name__ == "__main__":
    main()
    # re-add the related-links blocks the rebuild just wiped
    import add_related_links; add_related_links.main()
