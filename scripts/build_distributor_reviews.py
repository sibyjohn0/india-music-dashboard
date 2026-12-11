#!/usr/bin/env python3
"""Build /distributors/<slug>/ review pages for Indian independent artists.

Manual build. Prices were checked on each distributor's own pricing page on
CHECKED; re-check them before changing CHECKED. Shell (header, nav, footer, CSS)
comes from build_playlist_names so every hand-built page looks the same.
Run: python3 scripts/build_distributor_reviews.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_playlist_names import REPO, esc, head, FOOT, ld_block, faq_html  # noqa: E402

CHECKED = "2026-12-11"
CHECKED_TEXT = "11 December 2026"
USD_INR = 88  # rough conversion shown next to dollar prices
GUIDE = "/guides/best-music-distributor-india/"


def inr(usd):
    return f"about ₹{round(usd * USD_INR, -1):,.0f}"


# Year-one cost for N singles, used by the comparison widget on every page.
# kind: "flat" yearly fee, "per" fee per release, "free" nothing upfront.
CALC = {
    "distrokid": {"name": "DistroKid", "kind": "flat", "usd": 24.99, "cut": "0% of streams"},
    "tunecore": {"name": "TuneCore India", "kind": "flat", "inr": 1599, "gst": True, "cut": "0% of streams, 20% of social and YouTube"},
    "ditto": {"name": "Ditto Music", "kind": "flat", "usd": 19, "cut": "0% of streams"},
    "amuse": {"name": "Amuse", "kind": "flat", "usd": 23.99, "cut": "0% of streams, 15% of Content ID"},
    "cdbaby": {"name": "CD Baby", "kind": "per", "usd": 9.99, "cut": "9% of earnings"},
    "routenote": {"name": "RouteNote Free", "kind": "free", "cut": "15% of earnings"},
}

D = [
    {
        "slug": "distrokid-india", "key": "distrokid", "name": "DistroKid",
        "title": "DistroKid in India (2026): Plans, Pricing and Honest Review",
        "h1": "DistroKid in India: plans, pricing and who it suits",
        "desc": "DistroKid plans for Indian artists in 2026: Musician $24.99, Musician Plus $44.99, Ultimate $89.99 a year. What you keep, India stores, who it suits.",
        "lead": "One flat yearly fee for unlimited releases, paid in dollars. Simple, but no longer the cheapest.",
        "verdict": "Pick DistroKid if you release often and want one flat yearly fee while keeping 100% of your streaming money. Skip it if you release once a year, want to pay in rupees, or need someone in India to talk to.",
        "plans": [
            ("Musician", "$24.99 a year", "1 artist, unlimited songs, keep 100% of earnings"),
            ("Musician Plus", "$44.99 a year", "2 artists, plus synced lyrics on Apple Music, daily stats, your own label name, custom release dates"),
            ("Ultimate", "$89.99 a year", "Up to 100 artists, plus advanced stats and replacing song audio after release"),
        ],
        "plans_note": f"Prices from distrokid.com, billed in US dollars. Musician works out to {inr(24.99)} a year before your bank's conversion fee.",
        "keep": "You keep 100% of streaming and download earnings on every plan. The yearly fee is the whole cost for the core service. Some extras are sold separately, so read the checkout page before you tick boxes.",
        "india": [
            "<b>Billing:</b> in US dollars on an international card. Many Indian debit cards need international payments switched on first.",
            "<b>Indian stores:</b> DistroKid does not publish a store list we could check for JioSaavn and Gaana. If those matter to you, ask DistroKid support before you upload.",
            "<b>If you stop paying:</b> your music can be taken down when the yearly plan lapses. Budget for the fee as long as you want the songs live.",
            "<b>Support:</b> through its help centre and tickets; we found no India-specific support.",
        ],
        "pros": ["Unlimited uploads for one low fee", "Keep 100% of streaming earnings", "Simple upload flow and mobile app", "Royalty splits with collaborators on every plan"],
        "cons": ["Dollar billing, plus card conversion fees", "Yearly fee even in years you release nothing", "No published India store list", "No India-specific support"],
        "faqs": [
            ("Is DistroKid available in India?", "Yes. Indian artists can sign up and pay with an international-enabled card. Plans are priced in US dollars."),
            ("How much does DistroKid cost in India?", f"The Musician plan is $24.99 a year ({inr(24.99)} before card fees). Musician Plus is $44.99 and Ultimate is $89.99 a year."),
            ("Does DistroKid take a cut of royalties?", "No. On all three plans you keep 100% of streaming and download earnings. You pay the yearly fee instead."),
            ("DistroKid or TuneCore for an Indian artist?", 'Both charge a yearly fee for unlimited releases. TuneCore CORE is slightly cheaper (₹1,599 plus GST against about ₹2,200), bills in rupees and lists JioSaavn and Gaana. See our <a href="/distributors/tunecore-india/">TuneCore India review</a>.'),
        ],
    },
    {
        "slug": "tunecore-india", "key": "tunecore", "name": "TuneCore India",
        "title": "TuneCore India (2026): Plans in Rupees, Pricing and Review",
        "h1": "TuneCore India: plans in rupees, pricing and review",
        "desc": "TuneCore India plans for 2026: CORE ₹1,599, PRO ₹3,999, PRO+ ₹6,999 a year plus GST, or pay per release. What you keep, JioSaavn and Gaana, and who it suits.",
        "lead": "The big international distributor that bills Indian artists in rupees and names the Indian stores on its own site.",
        "verdict": "Pick TuneCore India if you want to pay in rupees, care about JioSaavn and Gaana, and release a few songs a year or more. Look elsewhere if most of your income will come from Instagram, TikTok or YouTube, where TuneCore keeps 20%.",
        "plans": [
            ("CORE", "₹1,599 a year + GST", "Unlimited releases to 150+ stores, YouTube Content ID, release scheduling, revenue splits"),
            ("PRO", "₹3,999 a year + GST", "Everything in CORE, plus your own label name, faster support, and advances for eligible artists"),
            ("PRO+", "₹6,999 a year + GST", "Everything in PRO, for 5 artists"),
            ("Pay per release", "₹1,599 a single, ₹2,799 an album + GST", "No yearly plan, pay for each release"),
        ],
        "plans_note": "Prices from tunecore.com/en-in, billed in rupees. GST is added at checkout. Extra artist profiles on PRO cost ₹999 each.",
        "keep": "You keep 100% of streaming and download earnings. Earnings from TikTok, Facebook, Instagram and YouTube carry a 20% fee, so you keep 80% of those.",
        "india": [
            "<b>Billing:</b> in rupees, so no dollar conversion fees.",
            "<b>Indian stores:</b> TuneCore's India site names JioSaavn and Gaana among its stores.",
            "<b>Ownership:</b> TuneCore is part of Believe, which also runs label services in India.",
            "<b>Support:</b> response times depend on the plan (about 72 hours on CORE, faster on PRO).",
        ],
        "pros": ["Pay in rupees", "JioSaavn and Gaana named on its own India site", "Content ID included on CORE", "Pay-per-release option if you rarely release"],
        "cons": ["20% fee on social and YouTube earnings", "GST on top of the listed price", "Advances and faster support only on higher plans", "Pay-per-release gets expensive if you release often"],
        "faqs": [
            ("How much does TuneCore cost in India?", "The CORE plan is ₹1,599 a year plus GST for unlimited releases. PRO is ₹3,999 and PRO+ is ₹6,999 a year. You can also pay ₹1,599 per single or ₹2,799 per album."),
            ("Does TuneCore take a cut of royalties?", "Not on streaming and download earnings, which you keep in full. It keeps 20% of earnings from TikTok, Facebook, Instagram and YouTube."),
            ("Does TuneCore distribute to JioSaavn and Gaana?", "Yes. TuneCore's India site lists both."),
            ("Is TuneCore India the same company as TuneCore?", "Yes. It is TuneCore's India storefront, with rupee pricing. TuneCore is owned by Believe."),
        ],
    },
    {
        "slug": "ditto-music-review", "key": "ditto", "name": "Ditto Music",
        "title": "Ditto Music Review for Indian Artists (2026): Plans and Pricing",
        "h1": "Ditto Music review: plans and pricing for Indian artists",
        "desc": "Ditto Music for Indian artists in 2026: Starter $19, Pro $59, Labels $109 a year. What you keep, JioSaavn and Gaana delivery, Content ID, and who it suits.",
        "lead": "The cheapest yearly plan of the big names, with an India page that names JioSaavn and Gaana.",
        "verdict": "Pick Ditto Starter if you want the lowest yearly fee and keep 100% of streams. Pick Pro only if you need YouTube Content ID, Official Artist Channel setup or sync pitching, because Starter does not include them.",
        "plans": [
            ("Starter", "$19 a year", "1 artist, unlimited releases to 150+ platforms, keep 100% of streaming income"),
            ("Pro", "$59 a year", "2 artists, plus YouTube Content ID and Official Artist Channel setup, sync pitching, publishing collection"),
            ("Labels", "$109 a year", "Up to 5 artists, everything in Pro"),
        ],
        "plans_note": f"Prices from dittomusic.com, billed yearly in dollars. Starter works out to {inr(19)} a year before card fees.",
        "keep": "You keep 100% of streaming income on every plan. On Pro and Labels, publishing and sync income carries a small commission.",
        "india": [
            "<b>Billing:</b> in dollars on an international card.",
            "<b>Indian stores:</b> Ditto's India page names JioSaavn and Gaana. Its JioSaavn guide says releases usually go live there within 14 days.",
            "<b>YouTube:</b> Content ID and Official Artist Channel setup are Pro features, not Starter.",
            "<b>Support:</b> priority support is a Pro feature.",
        ],
        "pros": ["Lowest yearly fee of the big names", "Keep 100% of streaming income", "JioSaavn and Gaana named on its India page", "Pro adds sync pitching and publishing collection"],
        "cons": ["Content ID only on the $59 Pro plan", "Dollar billing", "Yearly fee even in years you release nothing", "Commission on publishing and sync income"],
        "faqs": [
            ("How much does Ditto Music cost?", f"Starter is $19 a year ({inr(19)}), Pro is $59 and Labels is $109 a year. All plans are billed yearly."),
            ("Is Ditto Music available in India?", "Yes. Ditto has an India page and delivers to JioSaavn, Gaana, Spotify, YouTube Music and Amazon among 150+ platforms."),
            ("Does Ditto take a cut?", "Not of streaming income, which you keep in full. Pro and Labels take a small commission on publishing and sync income."),
            ("Ditto or DistroKid?", 'Ditto Starter is cheaper ($19 against $24.99) and names JioSaavn and Gaana on its India page. Both let you keep 100% of streaming income. See our <a href="/distributors/distrokid-india/">DistroKid review</a>.'),
        ],
    },
    {
        "slug": "routenote-review", "key": "routenote", "name": "RouteNote",
        "title": "RouteNote Review (2026): Free vs Premium for Indian Artists",
        "h1": "RouteNote review: free vs premium for Indian artists",
        "desc": "RouteNote in 2026: free distribution where you keep 85%, or Premium from $10 a single to keep 100%. How it works, JioSaavn, Content ID, and who it suits.",
        "lead": "Free to release, then pay only for the songs that start earning.",
        "verdict": "Pick RouteNote Free for your first releases when you have no budget: nothing upfront, you keep 85%. Move a song to Premium once it earns enough that 15% costs more than the Premium fee.",
        "plans": [
            ("Free", "₹0", "Release for free, RouteNote keeps 15%, you keep 85%"),
            ("Premium single", "$10 once, then $9.99 a year", "Keep 100%; the yearly fee starts one year after release"),
            ("Premium EP / album", "$20 / $30 once, then $9.99 a year", "EP is 2 to 6 tracks, album 7 to 18; 19+ tracks is $45"),
        ],
        "plans_note": "Prices from RouteNote's own 2026 pricing guide, in dollars. You can choose Free or Premium for each release and switch later.",
        "keep": "On Free you keep 85% of earnings. On Premium you keep 100% for as long as you pay the yearly renewal. Reviews say a release moves back to Free if you stop paying, rather than coming down; confirm with RouteNote before you rely on it.",
        "india": [
            "<b>Cost to start:</b> nothing, which makes it the easiest first step for a new Indian artist.",
            "<b>Indian stores:</b> RouteNote lists JioSaavn as a partner store. We could not confirm Gaana.",
            "<b>YouTube:</b> RouteNote says Content ID is available without an extra fee.",
            "<b>Approval:</b> releases go through a review before delivery, and some reviews mention slow approvals, so leave extra time before your release date.",
        ],
        "pros": ["Free to release", "Mix Free and Premium release by release", "Content ID without an extra fee"],
        "cons": ["15% of earnings on Free", "Premium renewals add up across a big catalogue", "Gaana not confirmed", "Approvals can be slow"],
        "faqs": [
            ("Is RouteNote really free?", "Yes. You can release for free and RouteNote keeps 15% of what your music earns. Premium removes the cut for a per-release fee."),
            ("How much does RouteNote Premium cost?", "$10 for a single, $20 for an EP, $30 for an album and $45 for 19 or more tracks, then $9.99 a year per release from the second year."),
            ("Is RouteNote legit?", "Yes. It is a long-running UK distributor that delivers to Spotify, Apple Music, JioSaavn, YouTube Music and others."),
            ("Does RouteNote deliver to JioSaavn?", "Yes, JioSaavn is one of RouteNote's partner stores. Select it, or all stores, when you create the release."),
        ],
    },
    {
        "slug": "cd-baby-india", "key": "cdbaby", "name": "CD Baby",
        "title": "CD Baby India Review (2026): Pricing, the 9% Cut and Who It Suits",
        "h1": "CD Baby review for Indian artists: pricing and the 9% cut",
        "desc": "CD Baby for Indian artists in 2026: $9.99 a single, $14.99 an album, no yearly fee, and a 9% commission. When that beats a yearly plan, and when it does not.",
        "lead": "Pay once per release, never again, and give up 9% of earnings in return.",
        "verdict": "Pick CD Baby if you release once or twice a year and never want a renewal bill. If you release often or expect real streaming income, a yearly plan where you keep 100% will cost less over time.",
        "plans": [
            ("Single", "$9.99 per release", "One-time fee, no yearly renewal; CD Baby keeps 9%"),
            ("Album", "$14.99 per release", "One-time fee, no yearly renewal; CD Baby keeps 9%"),
        ],
        "plans_note": f"Prices from cdbaby.com, in dollars. A single works out to {inr(9.99)} before card fees.",
        "keep": "You keep 91% of earnings. CD Baby keeps 9% on both plans. YouTube Content ID monetisation is included, and ISRC and UPC codes are free.",
        "india": [
            "<b>Billing:</b> in dollars, per release.",
            "<b>Indian stores:</b> CD Baby's public partner pages did not list JioSaavn or Gaana when we checked. Ask CD Baby before you upload if they matter to you.",
            "<b>No renewals:</b> your release stays up without a yearly fee, which suits occasional releases.",
            "<b>Publishing:</b> its mechanical royalty collection is US-only; register your songs with <a href=\"/guides/register-music-copyright-iprs-india/\">IPRS</a> yourself.",
        ],
        "pros": ["No yearly fee, ever", "Content ID included", "Free ISRC and UPC codes", "Good for one or two releases a year"],
        "cons": ["9% of earnings, forever", "Pay again for every release", "Indian stores not confirmed", "Publishing add-on is US-only"],
        "faqs": [
            ("How much does CD Baby cost?", f"$9.99 per single ({inr(9.99)}) and $14.99 per album, paid once. There is no yearly renewal."),
            ("How much does CD Baby take?", "CD Baby keeps 9% of your earnings, so you keep 91%."),
            ("Is CD Baby good for Indian artists?", "It suits artists who release rarely and never want a renewal bill. If you release often, a yearly plan is usually cheaper."),
            ("CD Baby or DistroKid?", 'DistroKid costs $24.99 a year for unlimited releases and takes no cut. CD Baby costs $9.99 per single and keeps 9%. At three or more singles a year, DistroKid works out cheaper. See our <a href="/distributors/distrokid-india/">DistroKid review</a>.'),
        ],
    },
    {
        "slug": "amuse-review", "key": "amuse", "name": "Amuse",
        "title": "Amuse Music Distribution Review (2026): Plans, No Free Tier",
        "h1": "Amuse review: plans and pricing, now with no free tier",
        "desc": "Amuse has no free plan in 2026. Artist $23.99, Artist Plus $39.99, Artist Pro $59.99 a year. What you keep, JioSaavn, the 15% Content ID fee.",
        "lead": "Once the go-to free distributor. Today every Amuse plan is paid.",
        "verdict": "Amuse is a fair yearly-plan option if you like its app. But it is no longer free, takes 15% of Content ID income, and did not list Gaana when we checked. If you came for the free tier, look at RouteNote Free instead.",
        "plans": [
            ("Artist", "$23.99 a year", "1 artist, unlimited releases, release 14 days ahead"),
            ("Artist Plus", "$39.99 a year", "2 artists, release 10 days ahead, Store Sync included"),
            ("Artist Pro", "$59.99 a year", "3 or more artists, release 7 days ahead"),
        ],
        "plans_note": f"Prices from amuse.io, billed yearly in dollars. Artist works out to {inr(23.99)} a year before card fees.",
        "keep": "Amuse says you keep all your streaming earnings, after currency conversion and its service fees. YouTube Content ID carries a 15% fee, and splits with collaborators who are not on Amuse carry a 15% fee. If your plan ends, your music stays up but you receive 75% of earnings until you subscribe again.",
        "india": [
            "<b>No free plan:</b> older guides still call Amuse free. Since its current pricing, you need a paid plan to distribute.",
            "<b>Indian stores:</b> Amuse's store list includes JioSaavn but not Gaana.",
            "<b>Billing:</b> in dollars on an international card.",
            "<b>Add-ons:</b> music video distribution, cover song licensing and mastering are sold separately.",
        ],
        "pros": ["Simple app-first upload", "Music stays live if your plan lapses", "Unlimited releases on every plan", "Higher plans let you schedule releases closer to the date"],
        "cons": ["No free plan any more", "15% fee on Content ID", "Gaana not on its store list", "Earnings drop to 75% if you stop paying"],
        "faqs": [
            ("Is Amuse still free?", "No. Amuse no longer has a free distribution plan. Plans start at $23.99 a year."),
            ("How much does Amuse cost?", f"Artist is $23.99 a year ({inr(23.99)}), Artist Plus is $39.99 and Artist Pro is $59.99 a year."),
            ("Does Amuse distribute to JioSaavn and Gaana?", "Its store list includes JioSaavn. Gaana was not on the list when we checked."),
            ("What is a free alternative to Amuse?", 'RouteNote Free lets you release for nothing upfront and keeps 15%. See our <a href="/distributors/routenote-review/">RouteNote review</a> and the guide to <a href="/guides/free-music-distribution-india/">free music distribution in India</a>.'),
        ],
    },
]

EXTRA_CSS = """<style>
.dv-verdict{border:2px solid var(--accent);border-radius:14px;padding:18px 20px;margin:24px 0;background:var(--surface)}
.dv-verdict b{display:block;font-size:13px;letter-spacing:.6px;text-transform:uppercase;color:var(--pink-text);margin-bottom:4px}
.dv-verdict p{font-size:16px;margin:0;color:var(--text)}
.dv-two{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:8px 0 16px}
.dv-two div{border:1px solid var(--border);border-radius:12px;padding:14px 16px;background:var(--surface)}
.dv-two h3{margin:0 0 6px!important;font-size:15px!important}
.dv-two ul{margin:0 0 0 18px!important;font-size:15px!important}
.dv-calc{border:1px solid var(--border);border-radius:14px;padding:18px 20px;margin:12px 0 18px;background:var(--surface)}
.dv-calc label{font-weight:700;font-size:15px;display:block;margin-bottom:8px}
.dv-steps{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px}
.dv-steps button{min-width:44px;min-height:44px;border-radius:10px;border:1px solid var(--border);background:var(--bg);font:700 15px 'Inter',sans-serif;color:var(--text);cursor:pointer}
.dv-steps button[aria-pressed="true"]{background:var(--accent);border-color:var(--accent);color:#fff}
.dv-calc table{width:100%;border-collapse:collapse;font-size:14px}
.dv-calc td{padding:8px 6px;border-top:1px solid rgba(36,27,46,.12);color:#574C63;vertical-align:top}
.dv-calc tr.me td{font-weight:800;color:var(--text)}
.dv-calc td:nth-child(2){white-space:nowrap;font-weight:700;color:var(--text)}
.dv-small{font-size:13px!important;color:var(--muted)!important}
@media(max-width:640px){.dv-two{grid-template-columns:1fr}}
</style>"""


def calc_block(me):
    rows = json.dumps(CALC, ensure_ascii=False)
    steps = "".join(f'<button type="button" data-n="{n}" aria-pressed="{"true" if n == 2 else "false"}">{n}</button>' for n in (1, 2, 4, 6, 12))
    return f"""<div class="dv-calc">
<label>How many singles will you release this year?</label>
<div class="dv-steps" role="group" aria-label="Singles per year">{steps}</div>
<div style="overflow-x:auto"><table id="dv-t"></table></div>
<p class="dv-small" style="margin:10px 0 0">Upfront cost in your first year, before any cut of earnings. Dollar prices shown at about ₹{USD_INR} to the dollar; your card adds its own rate and fees. TuneCore includes 18% GST. RouteNote Premium would be $10 a single instead of the 15% cut.</p>
</div>
<script>
(function(){{
  var C={rows}, me="{me}", t=document.getElementById('dv-t');
  function cost(c,n){{
    if(c.kind==='free') return 0;
    if(c.kind==='flat') return c.inr ? Math.round(c.inr*1.18/10)*10 : Math.round(c.usd*{USD_INR}/10)*10;
    return Math.round(c.usd*n*{USD_INR}/10)*10;
  }}
  function draw(n){{
    var ks=Object.keys(C).sort(function(a,b){{return cost(C[a],n)-cost(C[b],n)}});
    t.innerHTML='<tr><td><b>Distributor</b></td><td><b>Year one</b></td><td><b>What it keeps</b></td></tr>'+ks.map(function(k){{var c=C[k],v=cost(c,n);
      return '<tr class="'+(k===me?'me':'')+'"><td>'+c.name+'</td><td>'+(v?'₹'+v.toLocaleString('en-IN')+(c.gst?' incl. GST':''):'₹0')+'</td><td>'+c.cut+'</td></tr>'}}).join('');
  }}
  document.querySelectorAll('.dv-steps button').forEach(function(b){{b.addEventListener('click',function(){{
    document.querySelectorAll('.dv-steps button').forEach(function(x){{x.setAttribute('aria-pressed','false')}});
    b.setAttribute('aria-pressed','true'); draw(+b.getAttribute('data-n'));
  }})}});
  draw(2);
}})();
</script>"""


def build(d):
    path = f"/distributors/{d['slug']}/"
    crumbs = [("Home", "/"), ("Answers", "/answers/"), ("Best music distributor", GUIDE), (d["name"], path)]
    ld = ld_block(d["h1"], d["desc"], path, crumbs, d["faqs"]).replace('"datePublished": "2026-12-11"', f'"datePublished": "{CHECKED}"')
    plans = "".join(f"<tr><td><b>{esc(p)}</b></td><td>{esc(c)}</td><td>{esc(w)}</td></tr>" for p, c, w in d["plans"])
    others = "".join(f'<li><a href="/distributors/{o["slug"]}/">{esc(o["name"])} review</a></li>' for o in D if o is not d)
    page = head(d["title"], d["desc"], path, d["h1"], ld).replace("</head>", EXTRA_CSS + "\n</head>", 1)
    page += f"""  <div class="crumb"><a href="/">Home</a> › <a href="/answers/">Answers</a> › <a href="{GUIDE}">Best music distributor</a> › {esc(d['name'])}</div>
  <div class="g-eyebrow">Review · Distribution</div>
  <h1>{esc(d['h1'])}</h1>
  <p class="g-lead">{esc(d['lead'])}</p>
  <div style="font-size:13px;color:var(--muted);margin-top:14px">By <a href="/about/" style="color:var(--pink-text);font-weight:600">Siby John</a>, ex-YouTube India music marketing. Prices checked on {esc(d['name'])}'s own site on {CHECKED_TEXT}. Not sponsored, no affiliate links.</div>
  <div class="dv-verdict"><b>Verdict</b><p>{esc(d['verdict'])}</p></div>
  <article>
<h2 id="pricing">{esc(d['name'])} plans and pricing</h2>
<div style="overflow-x:auto"><table class="pn-table"><thead><tr><th>Plan</th><th>Price</th><th>What you get</th></tr></thead><tbody>{plans}</tbody></table></div>
<p class="dv-small">{esc(d['plans_note'])}</p>
<h2 id="keep">How much you keep</h2>
<p>{esc(d['keep'])}</p>
<h2 id="cost">What it costs you this year, against the others</h2>
{calc_block(d['key'])}
<h2 id="india">What Indian artists should know</h2>
<ul>{''.join(f'<li>{x}</li>' for x in d['india'])}</ul>
<p>Caller tunes on Jio, Airtel and Vi are a separate deal that not every distributor offers. Ask before you upload if they matter to you; our <a href="/guides/caller-tune-hello-tune-india/">caller tune guide</a> explains how they work.</p>
<div class="dv-two"><div><h3>Good</h3><ul>{''.join(f'<li>{esc(x)}</li>' for x in d['pros'])}</ul></div><div><h3>Watch out for</h3><ul>{''.join(f'<li>{esc(x)}</li>' for x in d['cons'])}</ul></div></div>
<h2 id="rights">The one rule with any distributor</h2>
<p>A distributor should take a fee or a share of earnings, never ownership of your master or your songs. Read the terms for any rights-transfer language before you sign, and register your compositions with <a href="/guides/register-music-copyright-iprs-india/">IPRS</a> yourself, because distributors handle the recording, not your publishing.</p>
<h2 id="faq">Questions people ask</h2>
{faq_html(d['faqs'])}
<h2 id="compare">Compare other distributors</h2>
<ul>{others}<li><a href="{GUIDE}">How to choose a distributor in India</a></li><li><a href="/guides/free-music-distribution-india/">Free music distribution in India</a></li></ul>
  </article>
  <div class="g-softcta">Not sure which one fits how you release? That is one of the first calls in <a href="/programme/">the programme</a>: founder-led, one month to start, and it never takes a cut of your music.</div>
  <div class="g-updated">Prices last checked {CHECKED}. They change often, so confirm on the distributor's site before you pay. Part of <a href="/answers/" style="color:var(--pink-text)">Answers</a> by Indie Music India.</div>
"""
    return page + FOOT


def main():
    for d in D:
        out = REPO / "distributors" / d["slug"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(build(d))
        print("wrote", out.relative_to(REPO), len(d["title"]), len(d["desc"]))


if __name__ == "__main__":
    main()
