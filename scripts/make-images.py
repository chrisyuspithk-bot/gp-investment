#!/usr/bin/env python3
"""Generate OG images (1200x630, per locale) and PNG favicons for the GP Investment site.
Fonts: SIL OFL variable fonts downloaded into scripts/fonts/ (see README).
"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'assets', 'img')
FONTS = os.path.join(HERE, 'fonts')

INK_950 = (5, 6, 11)
INK_900 = (10, 12, 22)
INK_800 = (16, 19, 42)
VIOLET = (139, 92, 246)
BLUE = (59, 130, 246)
CYAN = (34, 211, 238)
MINT = (52, 245, 164)
GOLD = (251, 191, 36)
WHITE = (255, 255, 255)
TEXT = (11, 11, 26)
MUTED = (91, 96, 120)
BG_0 = (255, 255, 255)
BG_1 = (247, 247, 251)
BG_2 = (236, 233, 252)


def load(name, size, weight='Bold'):
    f = ImageFont.truetype(os.path.join(FONTS, name + '.ttf'), size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def diagonal_gradient(w, h, tl, tr, bl, br):
    small = Image.new('RGB', (2, 2))
    small.putpixel((0, 0), tl)
    small.putpixel((1, 0), tr)
    small.putpixel((0, 1), bl)
    small.putpixel((1, 1), br)
    return small.resize((w, h), Image.BICUBIC)


def radial_glow(w, h, cx, cy, radius, color, max_alpha=36):
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(glow)
    steps = 40
    for i in range(steps, 0, -1):
        r = radius * i / steps
        a = int(max_alpha * (1 - i / steps) ** 1.5)
        d.ellipse([cx - r, cy - r * 0.68, cx + r, cy + r * 0.68], fill=color + (a,))
    return glow.filter(ImageFilter.GaussianBlur(40))


def grid_overlay(w, h, step=56, alpha=14, color=(76, 29, 149)):
    layer = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for x in range(0, w + 1, step):
        d.line([(x, 0), (x, h)], fill=color + (alpha,))
    for y in range(0, h + 1, step):
        d.line([(0, y), (w, y)], fill=color + (alpha,))
    return layer


def hexagon(size, inset):
    """Points of a pointy-top hexagon (matches favicon.svg: 44-unit viewBox)."""
    k = size / 44.0
    if inset:
        pts = [(22, 6.8), (35.3, 14.4), (35.3, 29.6), (22, 37.2), (8.7, 29.6), (8.7, 14.4)]
    else:
        pts = [(22, 2.5), (39, 12.25), (39, 31.75), (22, 41.5), (5, 31.75), (5, 12.25)]
    return [(x * k, y * k) for x, y in pts]


def monogram(size, text_ratio=0.3, bg=None):
    """Neon hexagon token mark (violet -> blue -> cyan ring, black core, white GP)."""
    ss = 4  # supersample for smooth edges
    S = size * ss
    tile = diagonal_gradient(S, S, VIOLET, BLUE, BLUE, CYAN).convert('RGBA')
    outer = Image.new('L', (S, S), 0)
    ImageDraw.Draw(outer).polygon(hexagon(S, False), fill=255)
    out = Image.new('RGBA', (S, S), bg + (255,) if bg else (0, 0, 0, 0))
    out.paste(tile, (0, 0), outer)
    ImageDraw.Draw(out).polygon(hexagon(S, True), fill=INK_950 + (255,))
    out = out.resize((size, size), Image.LANCZOS)
    d = ImageDraw.Draw(out)
    f = load('SpaceGrotesk', max(8, int(size * text_ratio)), 'Bold')
    bbox = d.textbbox((0, 0), 'GP', font=f)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((size - tw) / 2 - bbox[0], (size - th) / 2 - bbox[1]), 'GP', font=f, fill=WHITE)
    return out


def chip(draw, xy, text, font, fg, border, bg):
    x, y = xy
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    px, py = 18, 9
    draw.rounded_rectangle([x, y, x + tw + px * 2, y + th + py * 2], radius=(th + py * 2) // 2, fill=bg, outline=border, width=1)
    draw.text((x + px - bbox[0], y + py - bbox[1]), text, font=font, fill=fg)
    return tw + px * 2


def make_og(locale, cjk_font, tagline, locale_label, patent_label, filename):
    w, h = 1200, 630
    img = diagonal_gradient(w, h, BG_0, BG_1, BG_1, BG_2).convert('RGBA')
    img.alpha_composite(radial_glow(w, h, int(w * 0.84), int(h * 0.22), 440, VIOLET, max_alpha=40))
    img.alpha_composite(radial_glow(w, h, int(w * 0.95), int(h * 0.85), 360, CYAN, max_alpha=34))
    img.alpha_composite(radial_glow(w, h, int(w * 0.08), int(h * 0.95), 380, BLUE, max_alpha=28))
    img.alpha_composite(grid_overlay(w, h))
    img = img.convert('RGB')  # RGBA-mode drawing only alpha-blends onto RGB images
    d = ImageDraw.Draw(img, 'RGBA')

    # brand row
    m = monogram(92)
    img.paste(m, (72, 64), m)
    f_brand = load('SpaceGrotesk', 34, 'Bold')
    f_sub = load('Inter', 17, 'SemiBold')
    d.text((186, 76), 'GP INVESTMENT', font=f_brand, fill=TEXT)
    d.text((188, 122), 'G R O U P   L I M I T E D', font=f_sub, fill=MUTED)

    # tagline
    f_tag = load(cjk_font, 64 if cjk_font != 'SpaceGrotesk' else 56, 'Bold')
    # wrap tagline to max 2 lines
    words = tagline.split(' · ')
    line1, line2 = (words[0] + ' · ' + words[1], words[2]) if len(words) == 3 else (tagline, '')
    y = 268
    d.text((72, y), line1, font=f_tag, fill=TEXT)
    if line2:
        bb = d.textbbox((72, y), line1, font=f_tag)
        d.text((72, bb[3] + 18), line2, font=f_tag, fill=(109, 40, 217))
    # big neon token on the right
    tok = monogram(190)
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([930, 40, 1150, 260], fill=VIOLET + (80,))
    img = Image.alpha_composite(img.convert('RGBA'), glow.filter(ImageFilter.GaussianBlur(50))).convert('RGB')
    img.paste(tok, (945, 52), tok)
    d = ImageDraw.Draw(img, 'RGBA')

    # chips
    f_chip = load('JetBrainsMono', 21, 'Bold')
    f_chip_cjk = load(cjk_font, 21, 'Bold')
    chip_font = f_chip if locale == 'en' else f_chip_cjk
    x = chip(d, (72, 500), patent_label, chip_font, (109, 40, 217), VIOLET + (150,), (VIOLET[0], VIOLET[1], VIOLET[2], 20))
    chip(d, (72 + x + 16, 500), locale_label, chip_font, (14, 116, 144), (14, 116, 144, 130), (CYAN[0], CYAN[1], CYAN[2], 26))

    # bottom hairline + domain
    d.line([(72, 578), (1128, 578)], fill=(11, 11, 26, 30), width=1)
    f_dom = load('JetBrainsMono', 18, 'Medium')
    d.text((72, 592), 'gpinvestment.com', font=f_dom, fill=MUTED)

    img.convert('RGB').save(os.path.join(OUT, filename), 'PNG', optimize=True)
    print('wrote', filename)


def main():
    os.makedirs(OUT, exist_ok=True)
    make_og('zh-Hant', 'NotoSansTC', 'AI研發驅動 · 教育及中小企業 · 數碼化賦能', '繁體中文', '12項核心技術專利', 'og-zh-hant.png')
    make_og('zh-Hans', 'NotoSansSC', 'AI研发驱动 · 教育及中小企业 · 数字化赋能', '简体中文', '12项核心技术专利', 'og-zh-hans.png')
    make_og('en', 'SpaceGrotesk', 'AI-Driven R&D · Digital Empowerment · for Education & SMEs', 'English', '12 Core Technology Patents', 'og-en.png')

    for size, name in [(32, 'favicon-32x32.png'), (180, 'apple-touch-icon.png')]:
        monogram(size, bg=WHITE if size >= 180 else None).save(os.path.join(OUT, name), 'PNG', optimize=True)
        print('wrote', name)


if __name__ == '__main__':
    main()
