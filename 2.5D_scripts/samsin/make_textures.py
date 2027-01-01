"""Generate painted 2D backdrops, Korean Hanok plaques & hanji screens for Samsin Halmoni's 5 3D sets:
- sky_nursery_warm.png    (soft warm apricot-rose Korean dawn sky outside Hanok nursery)
- sky_celestial_womb.png  (dreamy starlit twilight indigo-lavender sky with golden crescent moon & rosy clouds)
- sky_night_ward.png      (deep moody midnight blue sky with crisp silver moon for spirit protection scene)
- sky_ritual_dawn.png     (serene misty warm amber-gold morning Korean mountain sky)
- sky_spring_bright.png   (radiant cheerful spring Korean morning sky with soft clouds & green peaks)
- hanji_warm.png          (warm backlit peach-ivory Korean changhoji mulberry paper lattice screen)
- plaque_samsin.png       (traditional dark-wood & gold Korean plaque: 삼신할머니 · SAMSIN HALMONI)
- cloud_cutout.png        (transparent soft rosy-cream celestial cloud puff)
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
        '/System/Library/Fonts/HelveticaNeue.ttc',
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


def draw_stars(d, w, h, seed, count=240, max_y=0.62):
    r = random.Random(seed)
    for _ in range(count):
        x, y = r.random() * w, r.random() * h * max_y
        s = r.choice([1, 2, 2, 3, 4])
        col = r.choice([(255, 248, 224), (214, 236, 255), (255, 218, 198)])
        d.ellipse([x, y, x + s, y + s], fill=col)


def draw_korean_peaks(im, layers, seed=1):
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
                + math.cos(i * 0.88 + li) * (amp * 0.42)
                + r.uniform(-amp * 0.16, amp * 0.16)
            )
            pts.append((x, y))
        pts.append((w, h))
        d.polygon(pts, fill=col)


def sky_nursery_warm():
    w, h = 1800, 1200
    im = grad(w, h, (56, 64, 114), (208, 142, 146), (255, 222, 178))
    mx, my = w // 2, 520
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([mx - 500, my - 460, mx + 500, my + 460], fill=(255, 230, 182, 145))
    glow = glow.filter(ImageFilter.GaussianBlur(72))
    im.paste(glow, (0, 0), glow)
    draw_korean_peaks(im, [(800, 62, (98, 76, 102)), (900, 42, (62, 52, 74))], seed=4)
    im.save(os.path.join(OUT, 'sky_nursery_warm.png'))


def sky_celestial_womb():
    w, h = 1800, 1200
    im = grad(w, h, (20, 24, 66), (78, 54, 108), (222, 146, 152))
    d = ImageDraw.Draw(im)
    draw_stars(d, w, h, seed=27, count=280, max_y=0.65)
    mx, my = w // 2, 410
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([mx - 460, my - 460, mx + 460, my + 460], fill=(255, 212, 172, 110))
    gd.ellipse([mx - 260, my - 260, mx + 260, my + 260], fill=(255, 238, 206, 155))
    glow = glow.filter(ImageFilter.GaussianBlur(68))
    im.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(im)
    d.ellipse([mx - 145, my - 145, mx + 145, my + 145], fill=(255, 248, 226))
    # Soft rosy celestial cloud banks at bottom
    r = random.Random(39)
    cl = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cl)
    for _ in range(28):
        cx, cy = r.randint(-80, w + 80), r.randint(760, 1160)
        rx, ry = r.randint(150, 320), r.randint(60, 130)
        cd.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(255, 220, 216, 130))
    cl = cl.filter(ImageFilter.GaussianBlur(24))
    im.paste(cl, (0, 0), cl)
    im.save(os.path.join(OUT, 'sky_celestial_womb.png'))


def sky_night_ward():
    w, h = 1800, 1200
    im = grad(w, h, (10, 14, 34), (24, 28, 58), (44, 42, 72))
    d = ImageDraw.Draw(im)
    draw_stars(d, w, h, seed=53, count=200, max_y=0.52)
    mx, my = int(w * 0.62), 340
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([mx - 300, my - 300, mx + 300, my + 300], fill=(182, 206, 255, 90))
    glow = glow.filter(ImageFilter.GaussianBlur(60))
    im.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(im)
    d.ellipse([mx - 102, my - 102, mx + 102, my + 102], fill=(238, 244, 255))
    draw_korean_peaks(im, [(785, 62, (22, 24, 46)), (895, 42, (14, 16, 30))], seed=15)
    im.save(os.path.join(OUT, 'sky_night_ward.png'))


def sky_ritual_dawn():
    w, h = 1800, 1200
    im = grad(w, h, (44, 72, 118), (192, 144, 116), (255, 224, 152))
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([w // 2 - 480, 220, w // 2 + 480, 960], fill=(255, 232, 168, 145))
    glow = glow.filter(ImageFilter.GaussianBlur(72))
    im.paste(glow, (0, 0), glow)
    draw_korean_peaks(im, [(790, 66, (88, 76, 86)), (895, 44, (54, 54, 64))], seed=18)
    im.save(os.path.join(OUT, 'sky_ritual_dawn.png'))


def sky_spring_bright():
    w, h = 1800, 1200
    im = grad(w, h, (72, 146, 214), (168, 214, 242), (252, 236, 196))
    d = ImageDraw.Draw(im)
    r = random.Random(71)
    for _ in range(16):
        cx, cy = r.randint(60, w - 60), r.randint(120, 460)
        rx, ry = r.randint(125, 255), r.randint(36, 72)
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(255, 252, 248))
    im = im.filter(ImageFilter.GaussianBlur(7))
    draw_korean_peaks(im, [(785, 68, (88, 134, 116)), (885, 46, (60, 108, 86))], seed=25)
    im.save(os.path.join(OUT, 'sky_spring_bright.png'))


def hanji_warm():
    w, h = 900, 1200
    im = grad(w, h, (254, 240, 206), (248, 224, 178), (236, 202, 148))
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([110, 150, w - 110, h - 150], fill=(255, 248, 224, 115))
    glow = glow.filter(ImageFilter.GaussianBlur(60))
    im.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(im)
    wood = (88, 52, 28)
    wood_d = (56, 32, 16)
    d.rectangle([0, 0, w - 1, h - 1], outline=wood_d, width=36)
    cols, rows = 6, 9
    for c in range(1, cols):
        x = int(w * c / cols)
        d.line([(x, 18), (x, h - 18)], fill=wood, width=14)
    for r in range(1, rows):
        y = int(h * r / rows)
        d.line([(18, y), (w - 18, y)], fill=wood, width=14)
    for y in (int(h * 0.22), int(h * 0.78)):
        d.line([(18, y), (w - 18, y)], fill=wood_d, width=22)
    im.save(os.path.join(OUT, 'hanji_warm.png'))


def plaque_samsin():
    """Traditional Korean dark-timber & gold plaque: 삼신할머니 · SAMSIN (sized cleanly with generous padding)."""
    w, h = 1200, 420
    im = Image.new('RGB', (w, h), (48, 28, 24))
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, w - 14, h - 14], outline=(244, 198, 82), width=16)
    d.rectangle([38, 38, w - 38, h - 38], outline=(202, 152, 52), width=5)
    for cx in (58, w - 58):
        for cy in (58, h - 58):
            d.rectangle([cx - 14, cy - 14, cx + 14, cy + 14], fill=(244, 198, 82))
    fk = load_korean_font(86)
    fe = load_font(42)
    t1 = "삼신할머니 · SAMSIN"
    t2 = "GODDESS OF CHILDBIRTH"
    b1 = d.textbbox((0, 0), t1, font=fk)
    d.text(((w - (b1[2] - b1[0])) // 2 + 4, 102), t1, font=fk, fill=(18, 10, 8))
    d.text(((w - (b1[2] - b1[0])) // 2, 98), t1, font=fk, fill=(255, 230, 134))
    b2 = d.textbbox((0, 0), t2, font=fe)
    d.text(((w - (b2[2] - b2[0])) // 2, 268), t2, font=fe, fill=(246, 218, 156))
    im.save(os.path.join(OUT, 'plaque_samsin.png'))


def cloud_cutout():
    w, h = 900, 360
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    blobs = [(210, 210, 155, 82), (390, 150, 200, 104), (585, 185, 180, 94), (710, 225, 125, 70)]
    for cx, cy, rx, ry in blobs:
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(252, 238, 232, 185))
    im = im.filter(ImageFilter.GaussianBlur(18))
    im.save(os.path.join(OUT, 'cloud_cutout.png'))


if __name__ == '__main__':
    print('Generating Samsin Halmoni textures ->', OUT)
    sky_nursery_warm()
    sky_celestial_womb()
    sky_night_ward()
    sky_ritual_dawn()
    sky_spring_bright()
    hanji_warm()
    plaque_samsin()
    cloud_cutout()
    print('DONE: 8 textures created in', OUT)
