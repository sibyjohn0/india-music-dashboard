#!/usr/bin/env python3
"""Social pack for the 2026 Issue (/indian-indie-music-2026/).

Builds an Instagram carousel (1080x1440, 165px side margin, safe on every IG
crop) and Reel frames (1080x1920, text inside y 280-1560 and 130px from the
sides) in the report's look: white paper, ink, one pink accent, condensed
Bricolage, and a duotone cover collage of featured artists. Every figure comes
from the same data the report uses; only percentages and public numbers.

Run: python3 scripts/generate_2026_issue_social.py [out_dir]
"""
import io
import re
import sys
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_2027_predictions as B  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
FONTS = REPO / "assets" / "fonts"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Downloads" / "iim_2026_issue_social"
CACHE = OUT / ".art"

INK = (22, 17, 28); PINK = (255, 77, 141); PINKT = (216, 27, 96); WHITE = (255, 255, 255)
GREY = (110, 102, 118); HAIR = (217, 212, 222)
URL = "indiemusicindia.com/indian-indie-music-2026"


def font(name, size, wdth=None, wght=None):
    f = ImageFont.truetype(str(FONTS / name), size)
    if name.startswith("Bricolage"):
        f.set_variation_by_axes([min(96, max(12, size)), wght or 800, wdth or 100])
    return f


def cond(size, wght=800):
    return font("BricolageGrotesque.ttf", size, wdth=75, wght=wght)


def head(size, wght=700):
    return font("BricolageGrotesque.ttf", size, wght=wght)


def mono(size):
    return font("SpaceMono-Bold.ttf", size)


def body(size):
    return font("Inter.ttf", size)


def wrap(d, text, f, maxw):
    out, cur = [], ""
    for w in text.split():
        s = (cur + " " + w).strip()
        if d.textlength(s, font=f) <= maxw:
            cur = s
        else:
            if cur:
                out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    return out


def text_block(d, x, y, text, f, maxw, fill, lh):
    for line in wrap(d, text, f, maxw):
        d.text((x, y), line, font=f, fill=fill)
        y += lh
    return y


def data():
    s, r, ev, gg, fa = B.stats(), B.radar(), B.events(), B.gigs(), B.fastest()
    mk = list(r["month"])
    v0, v1 = r["month"][mk[0]]["velocity"], r["month"][mk[-1]]["velocity"]
    hr = B.SEARCH["hindi rap songs"]
    return [
        ("South Indian indie gets the Spotify curators it is missing",
         f"{fa['pct']}%", "of the year's biggest new uploads came from our South Indian searches. On Spotify, Telugu, Kannada and Malayalam are under 5% of big indie playlists.",
         "Those three languages reach 8% of big indie playlists."),
        ("Kannada rap keeps rising while Hindi rap cools",
         "Peak", f"Kannada rap searches hit a 12-month high in 2026. Hindi rap slipped to about {round(100 * hr[1])}% of its peak.",
         "Kannada rap tops 1,000 searches a month; Hindi rap stays at 1,300 or below."),
        ("Each release gets a smaller slice of attention",
         f"-{round(100 * (1 - v1 / v0))}%", f"views a day for the typical new upload, {B.MONTHS[mk[0][-2:]]} to {B.MONTHS[mk[-1][-2:]]}.",
         "The typical upload's monthly median falls under 3,000 views."),
        ("Bangalore keeps listing the most gigs, Delhi keeps searching for them",
         f"{s['blr_months']} of {s['n_months']}", "months, Bangalore listed the most gigs of any city.",
         "Bangalore leads in at least 10 of 12 months."),
        ("More gigs happen outside the big eight cities",
         f"{gg['outside_pct']}%", "of shows in our listings were outside the eight biggest gig cities.",
         "That share reaches 30%."),
        ("The sub-₹1,000 ticket stays the norm",
         f"₹{ev['median']:,}", f"was the median gig ticket. {ev['u999']}% of listings cost under ₹1,000.",
         "The median ticket stays at ₹999 or below."),
        ("Licensing shapes where festivals happen",
         "1 move", "DGTL India shifted its Mumbai date to Goa amid licensing uncertainty. PPL and IPRS licence searches hit a 12-month high.",
         "Another festival moves city, venue or dates and cites licensing."),
        ("Distribution gets less free and more rupee",
         "₹1,599", "a year: TuneCore now bills Indian artists in rupees. Amuse dropped its free plan.",
         "Another distributor adds rupee pricing or drops a free tier."),
    ]


def art_tiles(n=48):
    CACHE.mkdir(parents=True, exist_ok=True)
    urls = re.findall(r'<img src="(https://i\.scdn\.co/image/ab6761610000e5eb[^"]+)"', (REPO / "artists" / "index.html").read_text())[:n]
    tiles = []
    for u in urls:
        u = u.replace("ab6761610000e5eb", "ab67616100005174")
        p = CACHE / (u.rsplit("/", 1)[-1] + ".jpg")
        if not p.exists():
            try:
                p.write_bytes(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20).read())
            except Exception:
                continue
        im = Image.open(io.BytesIO(p.read_bytes())).convert("L")
        tiles.append(ImageOps.colorize(ImageOps.autocontrast(im), black=INK, white=PINK))
    return tiles


def collage(w, h, tiles, cols):
    size = w // cols
    rows = -(-h // size)
    im = Image.new("RGB", (w, h), INK)
    for i in range(rows * cols):
        if not tiles:
            break
        t = tiles[i % len(tiles)].resize((size, size))
        im.paste(t, ((i % cols) * size, (i // cols) * size))
    # darken toward the bottom for legible type
    grad = Image.new("L", (1, h))
    for y in range(h):
        grad.putpixel((0, y), int(255 * min(1, max(0.25, (y / h - 0.2) / 0.55))))
    shade = Image.new("RGB", (w, h), INK)
    return Image.composite(shade, im, grad.resize((w, h)))


def cover(w, h, tiles, m, top, bottom, cols):
    im = collage(w, h, tiles, cols)
    d = ImageDraw.Draw(im)
    tag = "THE 2026 ISSUE / LOOKING AHEAD"
    f = mono(28)
    hf = cond(150 if h > 1500 else 132)
    lines = wrap(d, "WHAT'S NEXT FOR INDIAN INDIE MUSIC", hf, w - 2 * m)
    y = bottom - len(lines) * int(hf.size * 0.9) - 250
    tw = d.textlength(tag, font=f)
    d.rectangle([m, y - 70, m + tw + 28, y - 18], fill=PINK)
    d.text((m + 14, y - 62), tag, font=f, fill=INK)
    for line in lines:
        d.text((m, y), line, font=hf, fill=WHITE)
        y += int(hf.size * 0.9)
    y += 24
    d.text((m, y), "8 BETS ON", font=cond(96), fill=WHITE)
    x2 = m + d.textlength("8 BETS ON ", font=cond(96))
    d.text((x2, y), "2027", font=cond(96), fill=PINK)
    y += 120
    d.text((m, y), "Backed by what we saw in 2026", font=body(34), fill=WHITE)
    return im


def bet(i, total, h_txt, stat, stat_txt, grade, w, h, m, top, bottom):
    im = Image.new("RGB", (w, h), WHITE)
    d = ImageDraw.Draw(im)
    maxw = w - 2 * m
    y = top
    d.text((m, y), f"BET {i} OF {total} / 2027", font=mono(28), fill=PINKT)
    y += 70
    nf = cond(230)
    d.text((m, y - 30), str(i), font=nf, fill=INK)
    nx = m + d.textlength(str(i), font=nf) + 34
    d.line([nx, y, nx, y + 190], fill=INK, width=3)
    hf = head(56)
    hy = y + 4
    for line in wrap(d, h_txt, hf, w - m - nx - 30)[:4]:
        d.text((nx + 30, hy), line, font=hf, fill=INK)
        hy += 64
    y = max(y + 230, hy + 30)
    d.line([m, y, w - m, y], fill=INK, width=3)
    y += 40
    d.text((m, y), "WHAT 2026 SHOWED", font=mono(26), fill=PINKT)
    y += 56
    sf = cond(190)
    d.text((m, y - 24), stat, font=sf, fill=PINK)
    y += 190
    y = text_block(d, m, y, stat_txt, body(36), maxw, INK, 50) + 36
    gy = y
    d.text((m + 30, y), "HOW WE'LL GRADE IT, DEC 2027", font=mono(24), fill=PINKT)
    y = text_block(d, m + 30, y + 44, grade, head(38, 600), maxw - 30, INK, 48)
    d.rectangle([m, gy, m + 8, y], fill=PINK)
    return im, y


def cta(w, h, m, top, bottom):
    im = Image.new("RGB", (w, h), INK)
    d = ImageDraw.Draw(im)
    maxw = w - 2 * m
    y = top + 40
    d.text((m, y), "THE 2026 ISSUE", font=mono(28), fill=PINK)
    y += 80
    for line in wrap(d, "READ ALL 8 BETS AND THE DATA BEHIND THEM", cond(120), maxw):
        d.text((m, y), line, font=cond(120), fill=WHITE)
        y += 110
    y += 40
    y = text_block(d, m, y, "We grade every bet in public next December, right or wrong.", body(38), maxw, WHITE, 54) + 50
    d.rectangle([m, y, w - m, y + 4], fill=PINK)
    y += 40
    d.text((m, y), "Link in bio", font=head(52), fill=WHITE)
    y += 76
    y = text_block(d, m, y, URL, mono(30), maxw, PINK, 44) + 40
    d.text((m, y), "Released music of your own? Get featured:", font=body(32), fill=WHITE)
    d.text((m, y + 46), "indiemusicindia.com/submit", font=mono(30), fill=PINK)
    d.text((m, bottom - 60), "@indiemusicindia.co", font=head(40), fill=WHITE)
    return im


def build(kind):
    if kind == "post":
        w, h, m, top, bottom, cols = 1080, 1440, 165, 150, 1300, 6
    else:  # reel: text inside y 280-1560, 130px sides
        w, h, m, top, bottom, cols = 1080, 1920, 130, 300, 1560, 6
    folder = OUT / ("carousel_1080x1440" if kind == "post" else "reel_frames_1080x1920")
    folder.mkdir(parents=True, exist_ok=True)
    bets = data()
    frames = [cover(w, h, TILES, m, top, bottom, cols)]
    for i, b in enumerate(bets, 1):
        im, end = bet(i, len(bets), *b, w, h, m, top, bottom)
        assert end <= bottom, f"{kind} bet {i} text runs to {end}, past {bottom}"
        frames.append(im)
    frames.append(cta(w, h, m, top, bottom))
    for n, im in enumerate(frames, 1):
        im.save(folder / f"slide_{n:02d}.png", optimize=True)
    return folder, len(frames)


CAPTION = """What's next for Indian indie music in 2027? Eight bets, each backed by what we saw in 2026 across YouTube uploads, Spotify playlists, gig listings and what artists told us.

1. South Indian indie gets the Spotify curators it is missing
2. Kannada rap keeps rising while Hindi rap cools
3. Each release gets a smaller slice of attention
4. Bangalore keeps listing the most gigs
5. More gigs happen outside the big eight cities
6. The sub-₹1,000 ticket stays the norm
7. Licensing shapes where festivals happen
8. Distribution gets less free and more rupee

We will grade every bet next December, in public. Which one do you think we got wrong? Tell us below.

Full issue: link in bio (indiemusicindia.com/indian-indie-music-2026)

#indianindie #indiemusicindia #independentmusic #indianmusic #musicindustry #2027predictions
"""

ALT = "What's next for Indian indie music: 8 bets on 2027 from Indie Music India's 2026 data."

if __name__ == "__main__":
    TILES = art_tiles()
    for kind in ("post", "reel"):
        folder, n = build(kind)
        print("wrote", n, "frames to", folder)
    (OUT / "caption.txt").write_text(CAPTION + "\nAlt text: " + ALT + "\n")
    print("caption at", OUT / "caption.txt")
