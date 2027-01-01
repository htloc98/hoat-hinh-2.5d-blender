"""Generate painted 2D backdrops, Tagalog celestial plaques & clouds for Mayari's 5 3D sets:
- sky_moon_night.png      (luminous soft silver full moon over deep indigo Philippine archipelago & calm sea)
- sky_sun_blaze.png       (blinding blazing golden-orange solar corona & radiant sky)
- sky_heaven_throne.png   (majestic twilight-gold cloud realm of Bathala with glowing celestial stars)
- sky_heaven_war.png      (violent clash of fiery solar gold & lunar indigo lightning bolts!)
- sky_eclipse_dusk.png    (quiet poetic half-gold / half-silver twilight eclipse over cloud sea)
- plaque_mayari.png       (ornate silver-indigo & gold Philippine celestial plaque: MAYARI · GODDESS OF THE MOON)
- cloud_cutout.png        (transparent soft celestial cloud bank)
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


def draw_stars(d, w, h, seed, count=260, max_y=0.62):
    r = random.Random(seed)
    for _ in range(count):
        x, y = r.random() * w, r.random() * h * max_y
        s = r.choice([1, 2, 2, 3, 4])
        col = r.choice([(236, 246, 255), (255, 248, 224), (192, 224, 255)])
        d.ellipse([x, y, x + s, y + s], fill=col)


def draw_islands(im, layers, seed=1):
    r = random.Random(seed)
    w, h = im.size
    d = ImageDraw.Draw(im)
    for li, (base_y, amp, col) in enumerate(layers):
        pts = [(0, h)]
        steps = 38
        for i in range(steps + 1):
            x = int(w * i / steps)
            y = int(
                base_y
                + math.sin(i * 0.42 + seed + li * 1.4) * amp
                + math.cos(i * 0.88 + li) * (amp * 0.40)
                + r.uniform(-amp * 0.14, amp * 0.14)
            )
            pts.append((x, y))
        pts.append((w, h))
        d.polygon(pts, fill=col)


def sky_moon_night():
    w, h = 1800, 1200
    im = grad(w, h, (10, 16, 44), (24, 38, 82), (48, 66, 114))
    d = ImageDraw.Draw(im)
    draw_stars(d, w, h, seed=13, count=290, max_y=0.62)
    mx, my = w // 2, 380
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([mx - 480, my - 480, mx + 480, my + 480], fill=(168, 214, 255, 110))
    gd.ellipse([mx - 280, my - 280, mx + 280, my + 280], fill=(224, 240, 255, 165))
    glow = glow.filter(ImageFilter.GaussianBlur(68))
    im.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(im)
    d.ellipse([mx - 165, my - 165, mx + 165, my + 165], fill=(242, 248, 255))
    # Shimmering silver moonlit sea below
    d.rectangle([0, 840, w, h], fill=(14, 26, 56))
    r = random.Random(21)
    for row in range(855, h, 16):
        k = (row - 840) / max(1, h - 840)
        spread = int(130 + 480 * k)
        for _ in range(6):
            rx = mx + r.randint(-spread, spread)
            rw = r.randint(28, int(68 + 80 * k))
            d.line([(rx - rw // 2, row), (rx + rw // 2, row)], fill=(208, 232, 255), width=3)
    draw_islands(im, [(830, 56, (18, 24, 48))], seed=5)
    im.save(os.path.join(OUT, 'sky_moon_night.png'))


def sky_sun_blaze():
    w, h = 1800, 1200
    im = grad(w, h, (118, 34, 18), (226, 112, 32), (255, 224, 118))
    mx, my = w // 2, 430
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([mx - 620, my - 620, mx + 620, my + 620], fill=(255, 206, 86, 155))
    gd.ellipse([mx - 360, my - 360, mx + 360, my + 360], fill=(255, 246, 182, 210))
    glow = glow.filter(ImageFilter.GaussianBlur(72))
    im.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(im)
    # Radiating solar rays
    for i in range(20):
        a = i * 2 * math.pi / 20
        d.line([(mx + math.cos(a) * 195, my + math.sin(a) * 195),
                (mx + math.cos(a) * 440, my + math.sin(a) * 440)], fill=(255, 242, 168), width=14)
    d.ellipse([mx - 175, my - 175, mx + 175, my + 175], fill=(255, 252, 232))
    draw_islands(im, [(865, 58, (114, 44, 24)), (950, 38, (76, 26, 16))], seed=8)
    im.save(os.path.join(OUT, 'sky_sun_blaze.png'))


def sky_heaven_throne():
    w, h = 1800, 1200
    im = grad(w, h, (26, 24, 68), (82, 56, 108), (224, 156, 114))
    d = ImageDraw.Draw(im)
    draw_stars(d, w, h, seed=31, count=240, max_y=0.58)
    mx, my = w // 2, 460
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([mx - 480, my - 460, mx + 480, my + 460], fill=(255, 216, 134, 130))
    glow = glow.filter(ImageFilter.GaussianBlur(74))
    im.paste(glow, (0, 0), glow)
    # Glowing heavenly cloud horizon
    r = random.Random(37)
    cl = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cl)
    for _ in range(28):
        cx, cy = r.randint(-80, w + 80), r.randint(760, 1160)
        rx, ry = r.randint(155, 320), r.randint(60, 130)
        cd.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(255, 232, 210, 135))
    cl = cl.filter(ImageFilter.GaussianBlur(24))
    im.paste(cl, (0, 0), cl)
    im.save(os.path.join(OUT, 'sky_heaven_throne.png'))


def sky_heaven_war():
    """Dramatic clash of fiery solar crimson-gold on left vs lunar indigo-silver on right with lightning!"""
    w, h = 1800, 1200
    im = Image.new('RGB', (w, h))
    d = ImageDraw.Draw(im)
    for x in range(w):
        k = x / max(1, w - 1)
        c_top = (int(96 * (1 - k) + 14 * k), int(24 * (1 - k) + 20 * k), int(18 * (1 - k) + 64 * k))
        c_bot = (int(204 * (1 - k) + 42 * k), int(84 * (1 - k) + 58 * k), int(28 * (1 - k) + 124 * k))
        for y in range(0, h, 4):
            ky = y / max(1, h - 1)
            c = tuple(int(c_top[i] + (c_bot[i] - c_top[i]) * ky) for i in range(3))
            d.line([(x, y), (x, y + 3)], fill=c)
    im = im.filter(ImageFilter.GaussianBlur(6))
    # Jagged shockwave lightning splitting the center!
    bolt = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bolt)
    pts = [(900, 0), (845, 210), (965, 360), (825, 580), (945, 750), (860, 1020), (915, 1200)]
    bd.line(pts, fill=(255, 224, 134, 215), width=32)
    bolt = bolt.filter(ImageFilter.GaussianBlur(24))
    im.paste(bolt, (0, 0), bolt)
    d = ImageDraw.Draw(im)
    d.line(pts, fill=(255, 252, 242), width=9)
    im.save(os.path.join(OUT, 'sky_heaven_war.png'))


def sky_eclipse_dusk():
    """Poetic twilight eclipse: half warm solar amber, half serene lunar silver-blue."""
    w, h = 1800, 1200
    im = grad(w, h, (16, 22, 54), (72, 54, 96), (192, 118, 96))
    d = ImageDraw.Draw(im)
    draw_stars(d, w, h, seed=55, count=210, max_y=0.55)
    mx, my = w // 2, 410
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([mx - 420, my - 420, mx + 420, my + 420], fill=(255, 198, 118, 125))
    glow = glow.filter(ImageFilter.GaussianBlur(62))
    im.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(im)
    # Glowing solar eclipse corona ring
    d.ellipse([mx - 155, my - 155, mx + 155, my + 155], fill=(255, 232, 152))
    d.ellipse([mx - 135, my - 135, mx + 135, my + 135], fill=(24, 28, 62))
    im.save(os.path.join(OUT, 'sky_eclipse_dusk.png'))


def plaque_mayari():
    w, h = 1200, 420
    im = Image.new('RGB', (w, h), (18, 28, 64))
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, w - 14, h - 14], outline=(218, 234, 255), width=16)
    d.rectangle([38, 38, w - 38, h - 38], outline=(244, 198, 86), width=5)
    for cx in (58, w - 58):
        for cy in (58, h - 58):
            d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=(244, 198, 86))
    f1 = load_font(124)
    f2 = load_font(42)
    t1 = "MAYARI"
    t2 = "TAGALOG GODDESS OF THE MOON"
    b1 = d.textbbox((0, 0), t1, font=f1)
    d.text(((w - (b1[2] - b1[0])) // 2 + 4, 80), t1, font=f1, fill=(8, 12, 30))
    d.text(((w - (b1[2] - b1[0])) // 2, 76), t1, font=f1, fill=(238, 246, 255))
    b2 = d.textbbox((0, 0), t2, font=f2)
    d.text(((w - (b2[2] - b2[0])) // 2, 268), t2, font=f2, fill=(250, 218, 126))
    im.save(os.path.join(OUT, 'plaque_mayari.png'))


def cloud_cutout():
    w, h = 900, 360
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    blobs = [(210, 210, 155, 82), (390, 150, 200, 104), (585, 185, 180, 94), (710, 225, 125, 70)]
    for cx, cy, rx, ry in blobs:
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(236, 242, 255, 165))
    im = im.filter(ImageFilter.GaussianBlur(18))
    im.save(os.path.join(OUT, 'cloud_cutout.png'))


if __name__ == '__main__':
    print('Generating Mayari textures ->', OUT)
    sky_moon_night()
    sky_sun_blaze()
    sky_heaven_throne()
    sky_heaven_war()
    sky_eclipse_dusk()
    plaque_mayari()
    cloud_cutout()
    print('DONE: 7 textures created in', OUT)
