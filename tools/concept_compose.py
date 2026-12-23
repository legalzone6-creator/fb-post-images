#!/usr/bin/env python3
"""Brand concept post composer (v2) for Legal Zone BD, IEIC, Travel Counsellor Ltd, Medi Counsellor.
Usage: python3 concept_compose.py <bg_image> <out.png> <brand> <headline_bn> <subline_en> <tag_bn> [cta_bn] [focus_y 0..1]
brand: legalzone | ieic | travel | medi.  Output: 1080x1350 PNG (4:5) for Facebook, Instagram and LinkedIn.
"""
import os, sys, random, urllib.request
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

W, H, M = 1080, 1350, 72
FONT_DIR = os.environ.get("FONT_DIR", os.path.expanduser("~/.brand_fonts"))
GF = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
FONTS = {"bn_bold": "hindsiliguri/HindSiliguri-Bold.ttf", "bn_semi": "hindsiliguri/HindSiliguri-SemiBold.ttf",
         "en_semi": "poppins/Poppins-SemiBold.ttf", "en_med": "poppins/Poppins-Medium.ttf",
         "en_bold": "poppins/Poppins-Bold.ttf", "en_reg": "poppins/Poppins-Regular.ttf"}

BRANDS = {
 "legalzone": dict(name="LEGAL ZONE BD", mono="LZ", dark=(9, 24, 48), accent=(212, 165, 55), cta_bg=(212, 165, 55), cta_fg=(9, 24, 48),
                   tint=(232, 222, 196), contact="01611-150180", web="legalzonebd.org"),
 "ieic": dict(name="IEIC", mono="IE", dark=(0, 36, 74), accent=(212, 165, 55), cta_bg=(212, 165, 55), cta_fg=(0, 36, 74),
              tint=(190, 232, 248), contact="01886 533105", web="ieicbd.com"),
 "travel": dict(name="TRAVEL COUNSELLOR LTD", mono="TC", dark=(10, 30, 56), accent=(230, 176, 70), cta_bg=(230, 176, 70), cta_fg=(10, 30, 56),
                tint=(236, 226, 205), contact="01886 533101", web="travelcsbd.com"),
 "medi": dict(name="MEDI COUNSELLOR", mono="MC", dark=(8, 52, 56), accent=(15, 168, 154), cta_bg=(255, 122, 89), cta_fg=(255, 255, 255),
              tint=(227, 246, 243), contact="01886533102", web="fb.com/medicounsellor"),
}

def font(key, size):
    os.makedirs(FONT_DIR, exist_ok=True)
    p = os.path.join(FONT_DIR, os.path.basename(FONTS[key]))
    if not os.path.exists(p) or os.path.getsize(p) < 10000:
        urllib.request.urlretrieve(GF + FONTS[key], p)
    return ImageFont.truetype(p, size, layout_engine=ImageFont.Layout.RAQM)

def cover(img, focus_y):
    img = ImageOps.exif_transpose(img).convert("RGB")
    s = max(W / img.width, H / img.height)
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x = (img.width - W) // 2
    y = int((img.height - H) * focus_y)
    return img.crop((x, y, x + W, y + H))

def vgrad(h, top_a, bot_a, color, ease=1.6):
    g = Image.new("RGBA", (W, h), color + (0,))
    px = g.load()
    for y in range(h):
        t = y / max(1, h - 1)
        a = int(top_a + (bot_a - top_a) * (t ** ease if top_a > bot_a else 1 - (1 - t) ** ease))
        for x in range(W):
            px[x, y] = color + (a,)
    return g

def wrap(draw, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def compose(bg, out, brand, headline, subline, tag, cta="আজই কথা বলুন", focus_y=0.55):
    b = BRANDS[brand]
    img = cover(Image.open(bg), focus_y)
    # subtle unified grade: lift contrast slightly, cool shadows toward brand dark
    shade = Image.new("RGB", (W, H), b["dark"])
    img = Image.blend(img, shade, 0.05)
    base = img.convert("RGBA")
    probe = ImageDraw.Draw(base)
    size = 84
    while size > 64 and probe.textlength(headline, font=font("bn_bold", size)) > W - 2 * M:
        size -= 2
    fh = font("bn_bold", size)
    lines = [headline] if probe.textlength(headline, font=fh) <= W - 2 * M else wrap(probe, headline, font("bn_bold", 74), W - 2 * M)[:2]
    if len(lines) > 1: size = 74; fh = font("bn_bold", size)
    text_bottom = 168 + len(lines) * int(size * 1.32) + 120
    base.alpha_composite(vgrad(min(H - 460, text_bottom + 300), 242, 0, b["dark"], 1.7), (0, 0))
    base.alpha_composite(vgrad(420, 0, 245, b["dark"], 1.4), (0, H - 420))
    # vignette
    vig = Image.new("L", (W, H), 0); ImageDraw.Draw(vig).ellipse((-260, -200, W + 260, H + 200), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(160))
    dark = Image.new("RGBA", (W, H), (0, 0, 0, 120)); dark.putalpha(ImageOps.invert(vig).point(lambda v: int(v * 0.55)))
    base.alpha_composite(dark)
    d = ImageDraw.Draw(base)
    # brand row: monogram tile + name
    tile = 58
    d.rounded_rectangle((M, 64, M + tile, 64 + tile), 12, fill=b["accent"])
    fm = font("en_bold", 24)
    tw = d.textlength(b["mono"], font=fm)
    d.text((M + (tile - tw) / 2, 64 + tile / 2), b["mono"], font=fm, fill=b["dark"], anchor="lm")
    fn = font("en_semi", 24)
    name_x = M + tile + 18
    for i, ch in enumerate(b["name"]):
        d.text((name_x, 64 + tile / 2), ch, font=fn, fill=(255, 255, 255), anchor="lm")
        name_x += d.textlength(ch, font=fn) + 2.2
    # topic tag pill (top right)
    ft = font("bn_semi", 24)
    tagw = d.textlength(tag, font=ft) + 40
    pill = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(pill).rounded_rectangle((W - M - tagw, 70, W - M, 116), 23, fill=b["dark"] + (150,))
    base.alpha_composite(pill); d = ImageDraw.Draw(base)
    d.rounded_rectangle((W - M - tagw, 70, W - M, 116), 23, outline=b["accent"], width=2)
    d.text((W - M - tagw / 2, 94), tag, font=ft, fill=(255, 255, 255), anchor="mm")
    # headline
    y = 168
    lh = int(size * 1.32)
    for ln in lines:
        d.text((M + 2, y + 3), ln, font=fh, fill=(0, 0, 0, 90))
        d.text((M, y), ln, font=fh, fill=(255, 255, 255))
        y += lh
    y += 14
    d.rounded_rectangle((M, y, M + 84, y + 6), 3, fill=b["accent"])
    y += 26
    fs = font("en_med", 30)
    for ln in wrap(d, subline, fs, W - 2 * M)[:2]:
        d.text((M, y), ln, font=fs, fill=b["tint"]); y += 42
    # footer: CTA pill + contact
    fc = font("bn_bold", 32)
    cw = d.textlength(cta, font=fc) + 64
    cy = H - 150
    d.rounded_rectangle((M, cy, M + cw, cy + 70), 35, fill=b["cta_bg"])
    d.text((M + cw / 2, cy + 37), cta, font=fc, fill=b["cta_fg"], anchor="mm")
    fp = font("en_semi", 30); fw = font("en_reg", 22)
    d.text((W - M, cy + 20), b["contact"], font=fp, fill=(255, 255, 255), anchor="rm")
    d.text((W - M, cy + 56), b["web"], font=fw, fill=b["tint"], anchor="rm")
    d.line((M, H - 50, W - M, H - 50), fill=b["accent"] + (110,), width=1)
    # fine film grain
    rnd = random.Random(7)
    noise = Image.effect_noise((W, H), 22).convert("L")
    grain = Image.merge("RGBA", (noise, noise, noise, Image.new("L", (W, H), 14)))
    base.alpha_composite(grain)
    base.convert("RGB").save(out, "PNG", optimize=True)
    return out

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 6: print(__doc__); sys.exit(1)
    compose(a[0], a[1], a[2], a[3], a[4], a[5], a[6] if len(a) > 6 and a[6] else "আজই কথা বলুন", float(a[7]) if len(a) > 7 else 0.55)
    print("saved", a[1])
