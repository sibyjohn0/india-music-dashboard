#!/usr/bin/env python3
"""Build /privacy/: a plain privacy notice for indiemusicindia.com. Run manually."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_playlist_names import REPO, head, FOOT, ld_block  # noqa: E402

PATH = "/privacy/"
UPDATED = "17 December 2026"
title = "Privacy Policy | Indie Music India"
desc = "How Indie Music India handles your data: what we collect through our forms and analytics, why, and how to ask us to change or remove it."

body = f"""<div class="g-wrap" style="max-width:760px;margin:0 auto;padding:32px 20px 48px">
<div class="crumb"><a href="/">Home</a> › Privacy</div>
<h1>Privacy policy</h1>
<p><b>Last updated:</b> {UPDATED}</p>
<p>Indie Music India (indiemusicindia.com) is run by Siby John in Mumbai, India. This page explains what information we collect, why, and what you can ask us to do with it. If anything here is unclear, email <b>sibyjohn0@gmail.com</b>.</p>

<h2>What we collect</h2>
<ul>
<li><b>Forms you fill in.</b> When you submit your music or apply to the programme, you send us what you type into a Google Form: usually your name or artist name, email, links to your music and social profiles, and what you tell us about your music and goals. This is stored in our Google account.</li>
<li><b>Emails you send us.</b> We keep messages you send so we can reply.</li>
<li><b>Website analytics.</b> We use Google Analytics to see how people use the site, such as which pages are visited and roughly where visitors come from. Google Analytics uses cookies and similar technology. It does not tell us who you are.</li>
<li><b>The Roadmap workbook.</b> Your answers in the Roadmap are saved in your own browser (local storage). They are not sent to us.</li>
</ul>

<h2>How we use it</h2>
<ul>
<li>To review your music, and if it fits, feature you on our <a href="/artists/">artists page</a> with the links and short description you gave us.</li>
<li>To reply to you, including telling you when you are featured.</li>
<li>To understand which pages help artists, so we can improve the site.</li>
<li>To publish anonymous totals and percentages about the scene. We never publish anything that identifies an individual from our forms.</li>
</ul>
<p>We do not sell your information, and we do not share it with anyone except the services we use to run the site (listed below).</p>

<h2>Services we use</h2>
<ul>
<li><b>Google</b> (Forms, Sheets, Gmail, Analytics, Search Console) to collect form entries, handle email and understand site traffic.</li>
<li><b>GitHub Pages</b> to host the website.</li>
<li><b>Spotify and YouTube</b> players embedded on some pages. When you play one, that service may set its own cookies.</li>
</ul>

<h2>Your choices</h2>
<ul>
<li><b>Change or remove your feature.</b> Email us and we will update or take down your profile on the artists page.</li>
<li><b>Delete your form data.</b> Email us and we will delete your form entries and related emails.</li>
<li><b>Analytics.</b> You can block cookies in your browser or use Google's opt-out tools; the site still works.</li>
<li><b>Roadmap answers.</b> Clearing your browser's site data removes them.</li>
</ul>

<h2>Keeping it safe</h2>
<p>Form entries and emails stay in a password-protected Google account that only our team can access. We keep them for as long as they are useful for featuring you or working with you, or until you ask us to delete them.</p>

<h2>Children</h2>
<p>The site is meant for artists aged 13 and over. If you are under 18, please involve a parent or guardian before sending us your details.</p>

<h2>Changes</h2>
<p>If we change how we handle data, we will update this page and the date at the top.</p>
</div>
"""

import re
ld = re.sub(r'\s*<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "FAQPage".*?</script>', "", ld_block(title, desc, PATH, [("Home", "/"), ("Privacy", PATH)], []), flags=re.S)
page = head(title, desc, PATH, "Privacy policy", ld) + body + FOOT
out = REPO / "privacy" / "index.html"
out.parent.mkdir(exist_ok=True)
out.write_text(page)
print("wrote", out.relative_to(REPO))
