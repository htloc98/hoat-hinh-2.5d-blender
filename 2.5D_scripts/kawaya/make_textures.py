"""Generate painted 2D backdrops, Shinto plaques, shoji lattice & modern tile textures for Kawaya-no-kami's 5 3D sets:
- sky_shinto_dawn.png     (ethereal misty Japanese Mt. Fuji & sakura sunrise)
- sky_shinto_dusk.png     (mystical indigo twilight with golden moon over Japanese peaks)
- sky_dark_night.png      (eerie stormy indigo-violet night sky over dark cedar forest)
- sky_newyear_snow.png    (deep winter New Year's Eve sky with glowing moon & falling snow)
- sky_modern_bright.png   (clean serene warm-daylight minimalist Japanese sky)
- shoji_lattice.png       (warm backlit Japanese kumiko/shoji mulberry paper sliding screen)
- plaque_kawaya.png       (traditional Japanese wooden plaque: 厠神 · KAWAYA-NO-KAMI)
- cloud_cutout.png        (transparent soft atmospheric mist cloud)
- mirror_glow.png         (sleek glowing circular modern Japanese restroom mirror)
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


def load_jp_font(size):
    candidates = [
        '/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc',
        '/System/Library/Fonts/Hiragino Sans GB.ttc',
        '/System/Library/Fonts/AppleSDGothicNeo.ttc',
        '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
        'C:/Windows/Fonts/meiryob.ttc',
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


def draw_stars(d, w, h, seed, count=220, max_y=0.56):
    r = random.Random(seed)
    for _ in range(count):
        x, y = r.random() * w, r.random() * h * max_y
        s = r.choice([1, 2, 2, 3, 4])
        col = r.choice([(255, 248, 224), (214, 236, 255), (255, 220, 168)])
        d.ellipse([x, y, x + s, y + s], fill=col)


def draw_jp_mountains(im, layers, seed=1, fuji=False):
    w, h = im.size
    d = ImageDraw.Draw(im)
    if fuji:
        # Iconic Mt. Fuji silhouette centered softly in the distance
        fx = w // 2
        pts = [(fx - 520, h), (fx - 260, 690), (fx - 95, 495), (fx + 95, 495), (fx + 260, 690), (fx + 520, h)]
        d.polygon(pts, fill=(76, 68, 102))
        # Snow cap
        cap = [(fx - 145, 558), (fx - 95, 495), (fx + 95, 495), (fx + 145, 558),
               (fx + 75, 588), (fx + 18, 562), (fx - 30, 594), (fx - 90, 565)]
        d.polygon(cap, fill=(252, 246, 248))
    r = random.Random(seed)
    for li, (base_y, amp, col) in enumerate(layers):
        pts = [(0, h)]
        steps = 36
        for i in range(steps + 1):
            x = int(w * i / steps)
            y = int(
                base_y
                + math.sin(i * 0.44 + seed + li * 1.4) * amp
                + math.cos(i * 0.90 + li) * (amp * 0.40)
                + r.uniform(-amp * 0.16, amp * 0.16)
            )
            pts.append((x, y))
        pts.append((w, h))
        d.polygon(pts, fill=col)


def sky_shinto_dawn():
    w, h = 1800, 1200
    im = grad(w, h, (46, 74, 134), (218, 134, 148), (255, 218, 168))
    mx, my = w // 2, 540
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([mx - 520, my - 520, mx + 520, my + 520], fill=(255, 218, 152, 135))
    gd.ellipse([mx - 260, my - 260, mx + 260, my + 260], fill=(255, 244, 210, 175))
    glow = glow.filter(ImageFilter.GaussianBlur(70))
    im.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(im)
    d.ellipse([mx - 135, my - 135, mx + 135, my + 135], fill=(255, 250, 232))
    draw_jp_mountains(im, [
        (785, 58, (88, 66, 98)),
        (890, 40, (54, 46, 72)),
    ], seed=7, fuji=True)
    im.save(os.path.join(OUT, 'sky_shinto_dawn.png'))


def sky_shinto_dusk():
    w, h = 1800, 1200
    im = grad(w, h, (16, 22, 56), (52, 42, 88), (154, 88, 108))
    d = ImageDraw.Draw(im)
    draw_stars(d, w, h, seed=19, count=240, max_y=0.52)
    mx, my = w // 2, 390
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([mx - 420, my - 420, mx + 420, my + 420], fill=(255, 212, 146, 100))
    glow = glow.filter(ImageFilter.GaussianBlur(66))
    im.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(im)
    d.ellipse([mx - 130, my - 130, mx + 130, my + 130], fill=(255, 248, 222))
    draw_jp_mountains(im, [
        (770, 66, (44, 34, 68)),
        (880, 44, (24, 20, 42)),
    ], seed=13, fuji=True)
    im.save(os.path.join(OUT, 'sky_shinto_dusk.png'))


def sky_dark_night():
    w, h = 1800, 1200
    im = grad(w, h, (8, 10, 24), (22, 20, 44), (36, 28, 52))
    d = ImageDraw.Draw(im)
    draw_stars(d, w, h, seed=31, count=150, max_y=0.45)
    # Pale eerie crescent moon
    mx, my = int(w * 0.65), 310
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([mx - 260, my - 260, mx + 260, my + 260], fill=(156, 178, 232, 72))
    glow = glow.filter(ImageFilter.GaussianBlur(58))
    im.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(im)
    d.ellipse([mx - 88, my - 88, mx + 88, my + 88], fill=(224, 234, 255))
    d.ellipse([mx - 54, my - 102, mx + 114, my + 68], fill=(16, 16, 36))
    r = random.Random(44)
    for _ in range(36):
        cx, cy = r.randint(-120, w + 120), r.randint(140, 680)
        rx, ry = r.randint(150, 320), r.randint(48, 110)
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=r.choice([(18, 18, 36), (28, 24, 48)]))
    im = im.filter(ImageFilter.GaussianBlur(12))
    draw_jp_mountains(im, [(810, 56, (16, 14, 28)), (910, 38, (10, 10, 18))], seed=23)
    im.save(os.path.join(OUT, 'sky_dark_night.png'))


def sky_newyear_snow():
    w, h = 1800, 1200
    im = grad(w, h, (12, 18, 44), (32, 34, 72), (76, 48, 66))
    d = ImageDraw.Draw(im)
    draw_stars(d, w, h, seed=52, count=180, max_y=0.50)
    mx, my = w // 2, 380
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([mx - 360, my - 360, mx + 360, my + 360], fill=(255, 224, 152, 105))
    glow = glow.filter(ImageFilter.GaussianBlur(68))
    im.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(im)
    d.ellipse([mx - 125, my - 125, mx + 125, my + 125], fill=(255, 248, 226))
    draw_jp_mountains(im, [(785, 62, (34, 34, 58)), (895, 42, (22, 22, 38))], seed=29)
    # Soft winter snowflakes
    r = random.Random(66)
    for _ in range(190):
        sx, sy = r.randint(0, w), r.randint(0, h)
        sr = r.choice([2, 3, 4, 6])
        d.ellipse([sx, sy, sx + sr, sy + sr], fill=(248, 250, 255))
    im.save(os.path.join(OUT, 'sky_newyear_snow.png'))


def sky_modern_bright():
    w, h = 1800, 1200
    im = grad(w, h, (148, 198, 232), (218, 238, 248), (248, 246, 238))
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([w // 2 - 480, 180, w // 2 + 480, 920], fill=(255, 250, 232, 150))
    glow = glow.filter(ImageFilter.GaussianBlur(75))
    im.paste(glow, (0, 0), glow)
    im.save(os.path.join(OUT, 'sky_modern_bright.png'))


def shoji_lattice():
    """Backlit Japanese cedar-and-washi shoji screen."""
    w, h = 900, 1200
    im = grad(w, h, (254, 242, 206), (248, 226, 172), (236, 204, 144))
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([110, 150, w - 110, h - 150], fill=(255, 248, 224, 115))
    glow = glow.filter(ImageFilter.GaussianBlur(60))
    im.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(im)
    wood = (112, 68, 36)
    wood_d = (72, 42, 22)
    d.rectangle([0, 0, w - 1, h - 1], outline=wood_d, width=34)
    cols, rows = 5, 8
    for c in range(1, cols):
        x = int(w * c / cols)
        d.line([(x, 18), (x, h - 18)], fill=wood, width=12)
    for r in range(1, rows):
        y = int(h * r / rows)
        d.line([(18, y), (w - 18, y)], fill=wood, width=12)
    # Solid wooden kick-board at bottom of shoji
    d.rectangle([18, int(h * 0.80), w - 18, h - 18], fill=wood)
    d.line([(18, int(h * 0.80)), (w - 18, int(h * 0.80))], fill=wood_d, width=18)
    im.save(os.path.join(OUT, 'shoji_lattice.png'))


def plaque_kawaya():
    """Traditional vermilion-trimmed cedar Shinto signboard: 厠神 · KAWAYA-NO-KAMI."""
    w, h = 1200, 420
    im = Image.new('RGB', (w, h), (44, 24, 18))
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, w - 14, h - 14], outline=(218, 56, 46), width=16)
    d.rectangle([38, 38, w - 38, h - 38], outline=(244, 198, 78), width=6)
    for cx in (58, w - 58):
        for cy in (58, h - 58):
            d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=(244, 198, 78))
    fj = load_jp_font(118)
    fe = load_font(44)
    t1 = "厠神  ·  KAWAYA"
    t2 = "SHINTO DEITY OF CLEANLINESS"
    b1 = d.textbbox((0, 0), t1, font=fj)
    d.text(((w - (b1[2] - b1[0])) // 2 + 4, 86), t1, font=fj, fill=(18, 8, 8))
    d.text(((w - (b1[2] - b1[0])) // 2, 82), t1, font=fj, fill=(255, 226, 124))
    b2 = d.textbbox((0, 0), t2, font=fe)
    d.text(((w - (b2[2] - b2[0])) // 2, 268), t2, font=fe, fill=(246, 214, 144))
    im.save(os.path.join(OUT, 'plaque_kawaya.png'))


def cloud_cutout():
    w, h = 900, 360
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    blobs = [(210, 210, 155, 82), (390, 150, 200, 104), (585, 185, 180, 94), (710, 225, 125, 70)]
    for cx, cy, rx, ry in blobs:
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(246, 240, 236, 165))
    im = im.filter(ImageFilter.GaussianBlur(18))
    im.save(os.path.join(OUT, 'cloud_cutout.png'))


def mirror_glow():
    """Clean backlit round Japanese bathroom mirror texture."""
    w, h = 800, 800
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([40, 40, w - 40, h - 40], fill=(255, 244, 210, 195))
    glow = glow.filter(ImageFilter.GaussianBlur(28))
    im.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(im)
    d.ellipse([90, 90, w - 90, h - 90], fill=(214, 234, 244, 255), outline=(188, 158, 112, 255), width=22)
    # Crisp diagonal glass shine streaks
    d.line([(215, 520), (520, 215)], fill=(250, 253, 255, 220), width=42)
    d.line([(295, 585), (585, 295)], fill=(250, 253, 255, 180), width=20)
    im.save(os.path.join(OUT, 'mirror_glow.png'))


if __name__ == '__main__':
    print('Generating Kawaya-no-kami textures ->', OUT)
    sky_shinto_dawn()
    sky_shinto_dusk()
    sky_dark_night()
    sky_newyear_snow()
    sky_modern_bright()
    shoji_lattice()
    plaque_kawaya()
    cloud_cutout()
    mirror_glow()
    print('DONE: 9 textures created in', OUT)
