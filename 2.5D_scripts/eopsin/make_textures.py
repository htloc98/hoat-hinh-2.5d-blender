"""Generate painted 2D backdrops, Korean Hanok plaques, hanji lattice & mist cutouts for Eopsin's 5 3D sets:
- sky_hanok_dusk.png      (moody indigo twilight & glowing crescent/full moon over Korean mountains)
- sky_granary_warm.png    (deep warm timber-amber glow & sacred golden aura for the granary)
- sky_courtyard_gold.png  (radiant prosperous golden-hour Korean mountain sky)
- sky_courtyard_dusk.png  (mystical deep twilight with spirit stars over Hanok village)
- sky_barren_storm.png    (bleak cold slate-blue storm clouds & withered twilight)
- sky_moon_sanctuary.png  (luminous full harvest moon over misty ink-wash Korean peaks)
- hanji_lattice.png       (warm backlit Korean changhoji sliding-door paper lattice)
- plaque_eopsin.png       (traditional Korean wooden signboard: 업신 · EOPSIN)
- cloud_cutout.png        (transparent soft mist cloud)
- petal_cutout.png        (transparent drifting plum blossom / gold wisp)
Run: python3 make_textures.py
"""
import math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'tex')
os.makedirs(OUT, exist_ok=True)


def load_font(size):
    candidates = [
        '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
        '/System/Library/Fonts/AppleSDGothicNeo.ttc',
        '/System/Library/Fonts/HelveticaNeue.ttc',
        '/Library/Fonts/Arial Bold.ttf',
        'C:/Windows/Fonts/seguibl.ttf',
        'C:/Windows/Fonts/arialbd.ttf',
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                pass
    return ImageFont.load_default()


def load_korean_font(size):
    candidates = [
        '/System/Library/Fonts/AppleSDGothicNeo.ttc',
        '/System/Library/Fonts/Supplemental/AppleGothic.ttf',
        '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
        'C:/Windows/Fonts/malgunbd.ttf',
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                pass
    return load_font(size)


def grad(w, h, top, mid, bot, split=0.55):
    im = Image.new('RGB', (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        k = y / max(1, h - 1)
        if k < split:
            t = k / split
            c = tuple(int(top[i] + (mid[i] - top[i]) * t) for i in range(3))
        else:
            t = (k - split) / (1.0 - split)
            c = tuple(int(mid[i] + (bot[i] - mid[i]) * t) for i in range(3))
        d.line([(0, y), (w, y)], fill=c)
    return im


def draw_stars(d, w, h, seed, count=220, max_y=0.58):
    r = random.Random(seed)
    for _ in range(count):
        x, y = r.random() * w, r.random() * h * max_y
        s = r.choice([1, 2, 2, 3, 4])
        col = r.choice([(255, 246, 214), (210, 232, 255), (255, 220, 152)])
        d.ellipse([x, y, x + s, y + s], fill=col)


def draw_korean_peaks(im, layers, seed=1):
    """Layered Korean ink-wash (sumukhwa) mountain ridges."""
    r = random.Random(seed)
    w, h = im.size
    d = ImageDraw.Draw(im)
    for li, (base_y, amp, col) in enumerate(layers):
        pts = [(0, h)]
        steps = 36
        for i in range(steps + 1):
            x = int(w * i / steps)
            y = int(
                base_y
                + math.sin(i * 0.42 + seed + li * 1.3) * amp
                + math.cos(i * 0.88 + li) * (amp * 0.45)
                + r.uniform(-amp * 0.18, amp * 0.18)
            )
            pts.append((x, y))
        pts.append((w, h))
        d.polygon(pts, fill=col)


def sky_hanok_dusk():
    w, h = 1800, 1200
    im = grad(w, h, (12, 18, 42), (32, 36, 70), (74, 52, 76))
    d = ImageDraw.Draw(im)
    draw_stars(d, w, h, seed=11, count=240, max_y=0.52)
    mx, my = int(w * 0.56), 340
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([mx - 360, my - 360, mx + 360, my + 360], fill=(224, 234, 255, 78))
    gd.ellipse([mx - 200, my - 200, mx + 200, my + 200], fill=(255, 242, 206, 120))
    glow = glow.filter(ImageFilter.GaussianBlur(62))
    im.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(im)
    d.ellipse([mx - 115, my - 115, mx + 115, my + 115], fill=(255, 248, 224))
    draw_korean_peaks(im, [
        (740, 74, (28, 32, 58)),
        (850, 52, (18, 22, 42)),
        (955, 34, (12, 14, 28)),
    ], seed=3)
    im.save(os.path.join(OUT, 'sky_hanok_dusk.png'))


def sky_granary_warm():
    w, h = 1800, 1200
    im = grad(w, h, (24, 15, 11), (56, 34, 18), (92, 58, 24))
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    mx, my = w // 2, 560
    gd.ellipse([mx - 540, my - 460, mx + 540, my + 460], fill=(255, 194, 72, 105))
    gd.ellipse([mx - 290, my - 260, mx + 290, my + 260], fill=(255, 226, 128, 130))
    glow = glow.filter(ImageFilter.GaussianBlur(85))
    im.paste(glow, (0, 0), glow)
    # Subtle timber slats texture in background
    d = ImageDraw.Draw(im)
    for x in range(0, w, 120):
        d.line([(x, 0), (x, h)], fill=(22, 12, 8), width=4)
    im.save(os.path.join(OUT, 'sky_granary_warm.png'))


def sky_courtyard_dusk():
    w, h = 1800, 1200
    im = grad(w, h, (14, 22, 52), (52, 44, 86), (176, 98, 72))
    d = ImageDraw.Draw(im)
    draw_stars(d, w, h, seed=29, count=260, max_y=0.52)
    mx, my = w // 2, 360
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([mx - 420, my - 420, mx + 420, my + 420], fill=(255, 206, 122, 92))
    glow = glow.filter(ImageFilter.GaussianBlur(70))
    im.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(im)
    d.ellipse([mx - 125, my - 125, mx + 125, my + 125], fill=(255, 244, 212))
    draw_korean_peaks(im, [
        (760, 72, (48, 38, 66)),
        (865, 50, (30, 26, 48)),
    ], seed=7)
    im.save(os.path.join(OUT, 'sky_courtyard_dusk.png'))


def sky_courtyard_gold():
    w, h = 1800, 1200
    im = grad(w, h, (38, 76, 128), (196, 138, 108), (255, 216, 128))
    mx, my = w // 2, 620
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([mx - 580, my - 520, mx + 580, my + 520], fill=(255, 220, 118, 145))
    gd.ellipse([mx - 300, my - 280, mx + 300, my + 280], fill=(255, 246, 186, 185))
    glow = glow.filter(ImageFilter.GaussianBlur(74))
    im.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(im)
    d.ellipse([mx - 150, my - 150, mx + 150, my + 150], fill=(255, 252, 226))
    r = random.Random(42)
    for _ in range(14):
        cx, cy = r.randint(80, w - 80), r.randint(140, 480)
        rx, ry = r.randint(130, 260), r.randint(36, 70)
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(255, 242, 212))
    im = im.filter(ImageFilter.GaussianBlur(6))
    draw_korean_peaks(im, [
        (770, 68, (86, 72, 84)),
        (880, 46, (52, 54, 62)),
    ], seed=12)
    im.save(os.path.join(OUT, 'sky_courtyard_gold.png'))


def sky_barren_storm():
    w, h = 1800, 1200
    im = grad(w, h, (12, 16, 26), (30, 38, 52), (48, 52, 62))
    d = ImageDraw.Draw(im)
    r = random.Random(55)
    for _ in range(44):
        cx, cy = r.randint(-120, w + 120), r.randint(60, 720)
        rx, ry = r.randint(160, 360), r.randint(52, 125)
        c = r.choice([(20, 26, 38), (36, 44, 58), (16, 20, 30)])
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=c)
    im = im.filter(ImageFilter.GaussianBlur(16))
    draw_korean_peaks(im, [
        (790, 64, (24, 28, 36)),
        (900, 42, (16, 18, 24)),
    ], seed=19)
    im.save(os.path.join(OUT, 'sky_barren_storm.png'))


def sky_moon_sanctuary():
    w, h = 1800, 1200
    im = grad(w, h, (10, 16, 38), (24, 34, 68), (52, 62, 92))
    d = ImageDraw.Draw(im)
    draw_stars(d, w, h, seed=77, count=280, max_y=0.58)
    mx, my = w // 2, 430
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([mx - 480, my - 480, mx + 480, my + 480], fill=(255, 224, 146, 105))
    gd.ellipse([mx - 280, my - 280, mx + 280, my + 280], fill=(255, 244, 198, 155))
    glow = glow.filter(ImageFilter.GaussianBlur(72))
    im.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(im)
    d.ellipse([mx - 190, my - 190, mx + 190, my + 190], fill=(255, 249, 224))
    draw_korean_peaks(im, [
        (775, 76, (34, 42, 68)),
        (875, 50, (20, 26, 46)),
        (975, 34, (12, 16, 30)),
    ], seed=21)
    im.save(os.path.join(OUT, 'sky_moon_sanctuary.png'))


def hanji_lattice():
    """Backlit Korean traditional changhoji (mulberry paper + dark pine wood lattice) door."""
    w, h = 900, 1200
    im = grad(w, h, (252, 232, 186), (244, 212, 148), (224, 184, 118))
    # Soft warm inner glow
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([120, 160, w - 120, h - 160], fill=(255, 244, 206, 110))
    glow = glow.filter(ImageFilter.GaussianBlur(65))
    im.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(im)
    wood = (62, 36, 20)
    wood_d = (40, 22, 12)
    # Outer frame
    d.rectangle([0, 0, w - 1, h - 1], outline=wood_d, width=36)
    # Traditional Korean grid (wanja-sal / tti-sal pattern)
    cols, rows = 6, 9
    for c in range(1, cols):
        x = int(w * c / cols)
        d.line([(x, 18), (x, h - 18)], fill=wood, width=14)
    for r in range(1, rows):
        y = int(h * r / rows)
        d.line([(18, y), (w - 18, y)], fill=wood, width=14)
    # Decorative double bands at top and bottom thirds
    for y in (int(h * 0.22), int(h * 0.78)):
        d.line([(18, y), (w - 18, y)], fill=wood_d, width=22)
    im.save(os.path.join(OUT, 'hanji_lattice.png'))


def plaque_eopsin():
    """Traditional Korean dark-timber & gold signboard for the family granary / shrine."""
    w, h = 1200, 420
    im = Image.new('RGB', (w, h), (46, 26, 18))
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, w - 14, h - 14], outline=(238, 192, 74), width=14)
    d.rectangle([38, 38, w - 38, h - 38], outline=(186, 138, 42), width=5)
    for cx in (58, w - 58):
        for cy in (58, h - 58):
            d.rectangle([cx - 16, cy - 16, cx + 16, cy + 16], fill=(238, 192, 74))
    fk = load_korean_font(124)
    fe = load_font(46)
    t1 = "업신  ·  EOPSIN"
    t2 = "GUARDIAN OF THE GRANARY"
    b1 = d.textbbox((0, 0), t1, font=fk)
    d.text(((w - (b1[2] - b1[0])) // 2 + 4, 84), t1, font=fk, fill=(18, 10, 8))
    d.text(((w - (b1[2] - b1[0])) // 2, 80), t1, font=fk, fill=(255, 224, 118))
    b2 = d.textbbox((0, 0), t2, font=fe)
    d.text(((w - (b2[2] - b2[0])) // 2, 268), t2, font=fe, fill=(242, 208, 132))
    im.save(os.path.join(OUT, 'plaque_eopsin.png'))


def cloud_cutout():
    w, h = 900, 360
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    blobs = [(210, 210, 155, 82), (390, 150, 200, 104), (585, 185, 180, 94), (710, 225, 125, 70)]
    for cx, cy, rx, ry in blobs:
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(240, 234, 224, 165))
    im = im.filter(ImageFilter.GaussianBlur(18))
    im.save(os.path.join(OUT, 'cloud_cutout.png'))


if __name__ == '__main__':
    print('Generating Eopsin textures ->', OUT)
    sky_hanok_dusk()
    sky_granary_warm()
    sky_courtyard_dusk()
    sky_courtyard_gold()
    sky_barren_storm()
    sky_moon_sanctuary()
    hanji_lattice()
    plaque_eopsin()
    cloud_cutout()
    print('DONE: 9 textures created in', OUT)
