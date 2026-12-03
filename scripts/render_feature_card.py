#!/usr/bin/env python3
"""render_feature_card.py -- branded 9:16 "New Feature" card for an artist, reusing
the exact look established in social/features/jaybird-rehne-do/feature_post.py,
but generalized: artist name + a short bio line (not a song title) + their real
cover photo (from artists/index.html, see process_submissions.py's spotify_og_image).

Respects the Reels safe band from brand/reels/reel-recipes.md: nothing above
y=280 or below y=1560, side margins 130px -- Instagram's own UI (caption,
profile icon, like/comment buttons) overlays outside that band.

Usage: render_feature_card.py <cover_image_path> <artist_name> <bio_line> <out.png>
"""
import sys
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parent.parent
FONTS = REPO / "assets" / "fonts"
MARK = REPO / "assets" / "brand" / "mark.png"

CREAM = (255, 247, 238)
INK = (36, 27, 46)
PINK = (255, 77, 141)
MINT = (31, 207, 158)
YELLOW = (255, 210, 63)
MUT = (107, 96, 118)
PAPER = (255, 255, 255)

TOP_SAFE, BOTTOM_SAFE, SIDE_MARGIN = 280, 1560, 130


def F(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


HEAD, BODY, MONO = "BricolageGrotesque.ttf", "Inter.ttf", "SpaceMono-Bold.ttf"


def chip(d, im, x, y, text, fill, with_mark=None, fs=28):
    # Rounded rect, not a pill/oval -- matches the site's real button style
    # (e.g. "Submit your music ->" on /artists/): solid border, crisp hard
    # offset shadow, not the blurred oval this was copied from originally.
    f = F(MONO, fs)
    icon_w = 40 if with_mark else 0
    tw = d.textlength(text, font=f)
    h, pad_x, radius, off = 64, 30, 14, 6
    w = tw + pad_x * 2 + icon_w
    d.rounded_rectangle([x + off, y + off, x + w + off, y + h + off], radius=radius, fill=INK)
    d.rounded_rectangle([x, y, x + w, y + h], radius=radius, fill=fill, outline=INK, width=3)
    tx = x + pad_x
    if with_mark:
        m = with_mark.resize((icon_w, icon_w), Image.LANCZOS)
        im.paste(m, (int(tx), int(y + (h - icon_w) / 2)), m)
        tx += icon_w + 8
    d.text((tx, y + h / 2), text, font=f, fill=INK, anchor="lm")
    return w, h


def render(cover_path, artist, bio_line, out_path):
    W, H = 1080, 1920
    im = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 14], fill=PINK)

    art = 700
    X = (W - art) // 2
    assert X >= SIDE_MARGIN, "art too wide for the safe side margins"

    y = TOP_SAFE
    d.text((X, y), "FEATURED ON INDIE MUSIC INDIA", font=F(MONO, 28), fill=PINK)
    y += 60

    ax, ay, off = X, y, 12
    d.rounded_rectangle([ax + off, ay + off, ax + art + off, ay + art + off], radius=22, fill=INK)
    cover = Image.open(cover_path).convert("RGB").resize((art - 6, art - 6), Image.LANCZOS)
    mask = Image.new("L", cover.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, *cover.size], radius=19, fill=255)
    d.rounded_rectangle([ax, ay, ax + art, ay + art], radius=22, fill=PAPER, outline=INK, width=3)
    im.paste(cover, (ax + 3, ay + 3), mask)

    sx, sy = ax + art - 206, ay - 26
    d.rounded_rectangle([sx + 5, sy + 5, sx + 231, sy + 59], radius=999, fill=INK)
    d.rounded_rectangle([sx, sy, sx + 226, sy + 54], radius=999, fill=MINT, outline=INK, width=3)
    d.text((sx + 113, sy + 27), "NEW FEATURE", font=F(MONO, 22), fill=INK, anchor="mm")

    ty = ay + art + off + 40
    d.text((X, ty), artist, font=F(HEAD, 76), fill=INK)
    ty += 88

    wrapped = textwrap.wrap(bio_line, width=38)[:5]
    for line in wrapped:
        d.text((X, ty), line, font=F(BODY, 30), fill=MUT)
        ty += 40
    ty += 20
    _, chip_h = chip(d, im, X, ty, "See the feature →", YELLOW)
    ty += chip_h + 30

    mark = Image.open(MARK).convert("RGBA").resize((36, 36), Image.LANCZOS)
    im.paste(mark, (X, int(ty)), mark)
    d.text((X + 46, ty + 7), "@indiemusicindia.co", font=F(MONO, 24), fill=INK)
    d.text((W - X, ty + 9), "indiemusicindia.com", font=F(MONO, 22), fill=MUT, anchor="ra")
    ty += 36

    assert ty <= BOTTOM_SAFE, f"content bottom {ty} exceeds safe zone {BOTTOM_SAFE}"

    im.save(out_path)
    print(f"wrote {out_path} (content ends at y={int(ty)}, safe limit {BOTTOM_SAFE})")


if __name__ == "__main__":
    cover_path, artist, bio_line, out_path = sys.argv[1:5]
    render(cover_path, artist, bio_line, out_path)
