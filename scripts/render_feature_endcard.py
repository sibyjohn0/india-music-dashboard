#!/usr/bin/env python3
"""render_feature_endcard.py -- the generic "get featured" end card for feature
reels. Fully artist-agnostic (same card every time).

Respects the Reels safe band from brand/reels/reel-recipes.md: nothing above
y=280 or below y=1560, side margins 130px. The original version (copied from
social/features/jaybird-rehne-do/end_card.py) pinned its last line to H-120=1800,
240px past the safe limit -- Instagram's own UI overlays that area on a real Reel.

Usage: render_feature_endcard.py <out.png>
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parent.parent
FONTS = REPO / "assets" / "fonts"
LOCKUP = REPO / "assets" / "brand" / "lockup-vertical.png"
MARK = REPO / "assets" / "brand" / "mark.png"

CREAM, INK, PINK, YELLOW, MUT = (255, 247, 238), (36, 27, 46), (255, 77, 141), (255, 210, 63), (107, 96, 118)
TOP_SAFE, BOTTOM_SAFE = 280, 1560


def F(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def render(out_path):
    W, H = 1080, 1920
    im = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 14], fill=PINK)

    lock = Image.open(LOCKUP).convert("RGB")
    lw = 560
    lock = lock.resize((lw, int(lock.height * lw / lock.width)), Image.LANCZOS)
    y = TOP_SAFE + 40
    im.paste(lock, ((W - lw) // 2, y))
    y += lock.height + 20

    for line, font, col in [
        ("Independent Indian artists,", F("BricolageGrotesque.ttf", 50), INK),
        ("found and featured.", F("BricolageGrotesque.ttf", 50), PINK),
    ]:
        d.text((W // 2, y), line, font=font, fill=col, anchor="ma")
        y += 64
    y += 40

    mark = Image.open(MARK).convert("RGBA")

    def chip(text, y, fill, with_mark=False):
        # Rounded rect, not a pill/oval -- matches the site's real button
        # style, not the blurred-shadow oval this was originally copied from.
        f = F("SpaceMono-Bold.ttf", 28)
        icon_w = 40 if with_mark else 0
        tw = d.textlength(text, font=f)
        h, pad_x, radius, off = 64, 32, 14, 6
        w = tw + pad_x * 2 + icon_w
        x = (W - w) // 2
        d.rounded_rectangle([x + off, y + off, x + w + off, y + h + off], radius=radius, fill=INK)
        d.rounded_rectangle([x, y, x + w, y + h], radius=radius, fill=fill, outline=INK, width=3)
        tx = x + pad_x
        if with_mark:
            m = mark.resize((icon_w, icon_w), Image.LANCZOS)
            im.paste(m, (int(tx), int(y + (h - icon_w) / 2)), m)
            tx += icon_w + 8
        d.text((tx, y + h / 2), text, font=f, fill=INK, anchor="lm")
        return h

    h1 = chip("Follow @indiemusicindia.co", y, YELLOW, with_mark=True)
    y += h1 + 26
    h2 = chip("Get featured: indiemusicindia.com", y, (255, 225, 236))
    y += h2 + 34

    d.text((W // 2, y), "No fee. Independent Indian artists only.", font=F("Inter.ttf", 28), fill=MUT, anchor="ma")
    y += 36

    assert y <= BOTTOM_SAFE, f"content bottom {y} exceeds safe zone {BOTTOM_SAFE}"

    im.save(out_path)
    print(f"wrote {out_path} (content ends at y={int(y)}, safe limit {BOTTOM_SAFE})")


if __name__ == "__main__":
    render(sys.argv[1])
