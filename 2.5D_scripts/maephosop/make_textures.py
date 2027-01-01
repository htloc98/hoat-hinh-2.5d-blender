"""Generate painted 2D backdrops, Thai-Lao wooden signboard & cutouts for Mae Phosop's 5 3D sets:
- sky_paddy_gold.png      (luminous golden sunrise over misty Southeast Asian rice valleys & karst peaks)
- sky_temple_dawn.png     (mystical lavender-gold pre-Buddhist twilight with glowing sun & distant spires)
- sky_field_emerald.png   (bright warm tropical daylight over emerald rice hills & fluffy clouds)
- sky_drought_storm.png   (bleak dark amber-slate storm sky over parched barren hills)
- sky_home_warm.png       (serene sunset amber glow through tropical bamboo outside Thai teak home)
- plaque_maephosop.png    (ornate Thai gold-trimmed dark teak signboard: แม่โพสพ · MAE PHOSOP)
- cloud_cutout.png        (transparent soft atmospheric mist cloud)
- lattice_thai.png        (warm backlit Southeast Asian carved wooden window lattice)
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


def load_thai_font(size):
    candidates = [
        '/System/Library/Fonts/Thonburi.ttc',
        '/System/Library/Fonts/Supplemental/Ayuthaya.ttf',
        '/System/Library/Fonts/Supplemental/Sathu.ttf',
        '/System/Library/Fonts/Supplemental/SukhumvitSet.ttc',
        '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
        'C:/Windows/Fonts/tahoma.ttf',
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


def draw_stars(d, w, h, seed, count=190, max_y=0.52):
    r = random.Random(seed)
    for _ in range(count):
        x, y = r.random() * w, r.random() * h * max_y
        s = r.choice([1, 2, 2, 3, 4])
        col = r.choice([(255, 248, 220), (255, 224, 152), (222, 236, 255)])
        d.ellipse([x, y, x + s, y + s], fill=col)


def draw_karst_hills(im, layers, seed=1):
    """Layered rounded Southeast Asian karst hills & distant valleys."""
    r = random.Random(seed)
    w, h = im.size
    d = ImageDraw.Draw(im)
    for li, (base_y, amp, col) in enumerate(layers):
        pts = [(0, h)]
        steps = 40
        for i in range(steps + 1):
            x = int(w * i / steps)
            y = int(
                base_y
                - abs(math.sin(i * 0.34 + seed + li * 1.2)) * amp
                + math.cos(i * 0.72 + li) * (amp * 0.35)
                + r.uniform(-amp * 0.12, amp * 0.12)
            )
            pts.append((x, y))
        pts.append((w, h))
        d.polygon(pts, fill=col)


def sky_paddy_gold():
    w, h = 1800, 1200
    im = grad(w, h, (44, 92, 138), (218, 156, 98), (255, 224, 138))
    mx, my = w // 2, 560
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([mx - 580, my - 520, mx + 580, my + 520], fill=(255, 224, 118, 145))
    gd.ellipse([mx - 300, my - 280, mx + 300, my + 280], fill=(255, 246, 186, 190))
    glow = glow.filter(ImageFilter.GaussianBlur(72))
    im.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(im)
    d.ellipse([mx - 148, my - 148, mx + 148, my + 148], fill=(255, 252, 228))
    draw_karst_hills(im, [
        (790, 105, (86, 98, 76)),
        (885, 68, (56, 86, 52)),
        (975, 42, (42, 72, 38)),
    ], seed=5)
    im.save(os.path.join(OUT, 'sky_paddy_gold.png'))


def sky_temple_dawn():
    w, h = 1800, 1200
    im = grad(w, h, (26, 22, 64), (88, 52, 102), (218, 128, 92))
    d = ImageDraw.Draw(im)
    draw_stars(d, w, h, seed=17, count=210, max_y=0.48)
    mx, my = w // 2, 430
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([mx - 440, my - 440, mx + 440, my + 440], fill=(255, 212, 126, 115))
    glow = glow.filter(ImageFilter.GaussianBlur(68))
    im.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(im)
    d.ellipse([mx - 135, my - 135, mx + 135, my + 135], fill=(255, 246, 212))
    draw_karst_hills(im, [
        (795, 95, (56, 38, 68)),
        (895, 55, (34, 24, 46)),
    ], seed=11)
    im.save(os.path.join(OUT, 'sky_temple_dawn.png'))


def sky_field_emerald():
    w, h = 1800, 1200
    im = grad(w, h, (54, 134, 198), (156, 210, 232), (252, 234, 178))
    d = ImageDraw.Draw(im)
    r = random.Random(28)
    for _ in range(18):
        cx, cy = r.randint(60, w - 60), r.randint(120, 480)
        rx, ry = r.randint(125, 260), r.randint(36, 72)
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(255, 252, 242))
    im = im.filter(ImageFilter.GaussianBlur(7))
    draw_karst_hills(im, [
        (775, 115, (68, 132, 92)),
        (870, 70, (48, 112, 62)),
        (965, 44, (64, 128, 48)),
    ], seed=14)
    im.save(os.path.join(OUT, 'sky_field_emerald.png'))


def sky_drought_storm():
    w, h = 1800, 1200
    im = grad(w, h, (20, 16, 28), (58, 36, 38), (92, 58, 38))
    d = ImageDraw.Draw(im)
    r = random.Random(49)
    for _ in range(44):
        cx, cy = r.randint(-120, w + 120), r.randint(80, 700)
        rx, ry = r.randint(160, 350), r.randint(52, 120)
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=r.choice([(32, 24, 34), (54, 34, 34), (24, 18, 28)]))
    im = im.filter(ImageFilter.GaussianBlur(16))
    draw_karst_hills(im, [
        (805, 85, (48, 34, 28)),
        (905, 52, (32, 22, 18)),
    ], seed=21)
    im.save(os.path.join(OUT, 'sky_drought_storm.png'))


def sky_home_warm():
    w, h = 1800, 1200
    im = grad(w, h, (48, 72, 118), (192, 132, 96), (255, 212, 132))
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([w // 2 - 480, 260, w // 2 + 480, 960], fill=(255, 224, 138, 145))
    glow = glow.filter(ImageFilter.GaussianBlur(72))
    im.paste(glow, (0, 0), glow)
    draw_karst_hills(im, [(820, 78, (64, 72, 56)), (910, 48, (42, 54, 38))], seed=31)
    im.save(os.path.join(OUT, 'sky_home_warm.png'))


def lattice_thai():
    """Backlit warm carved Thai wooden window lattice (lai Thai geometric fretwork)."""
    w, h = 900, 1200
    im = grad(w, h, (254, 236, 178), (246, 208, 128), (226, 176, 96))
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([120, 160, w - 120, h - 160], fill=(255, 246, 204, 120))
    glow = glow.filter(ImageFilter.GaussianBlur(60))
    im.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(im)
    wood = (88, 46, 22)
    gold = (206, 152, 46)
    d.rectangle([0, 0, w - 1, h - 1], outline=wood, width=38)
    d.rectangle([28, 28, w - 29, h - 29], outline=gold, width=8)
    # Diamond lattice pattern
    step = 150
    for x in range(-h, w + h, step):
        d.line([(x, 30), (x + h, h - 30)], fill=wood, width=12)
        d.line([(x, h - 30), (x + h, 30)], fill=wood, width=12)
    im.save(os.path.join(OUT, 'lattice_thai.png'))


def plaque_maephosop():
    """Ornate Thai teak-and-gold signboard: แม่โพสพ · MAE PHOSOP."""
    w, h = 1200, 420
    im = Image.new('RGB', (w, h), (52, 24, 16))
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, w - 14, h - 14], outline=(244, 196, 68), width=16)
    d.rectangle([38, 38, w - 38, h - 38], outline=(204, 148, 38), width=6)
    for cx in (58, w - 58):
        for cy in (58, h - 58):
            d.polygon([(cx, cy - 20), (cx + 18, cy), (cx, cy + 20), (cx - 18, cy)], fill=(244, 196, 68))
    ft = load_thai_font(82)
    fe = load_font(42)
    t1 = "แม่โพสพ · MAE PHOSOP"
    t2 = "ANCIENT RICE GODDESS"
    b1 = d.textbbox((0, 0), t1, font=ft)
    d.text(((w - (b1[2] - b1[0])) // 2 + 4, 102), t1, font=ft, fill=(18, 8, 6))
    d.text(((w - (b1[2] - b1[0])) // 2, 98), t1, font=ft, fill=(255, 224, 108))
    b2 = d.textbbox((0, 0), t2, font=fe)
    d.text(((w - (b2[2] - b2[0])) // 2, 268), t2, font=fe, fill=(248, 214, 136))
    im.save(os.path.join(OUT, 'plaque_maephosop.png'))


def cloud_cutout():
    w, h = 900, 360
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    blobs = [(210, 210, 155, 82), (390, 150, 200, 104), (585, 185, 180, 94), (710, 225, 125, 70)]
    for cx, cy, rx, ry in blobs:
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(246, 236, 220, 165))
    im = im.filter(ImageFilter.GaussianBlur(18))
    im.save(os.path.join(OUT, 'cloud_cutout.png'))


if __name__ == '__main__':
    print('Generating Mae Phosop textures ->', OUT)
    sky_paddy_gold()
    sky_temple_dawn()
    sky_field_emerald()
    sky_drought_storm()
    sky_home_warm()
    lattice_thai()
    plaque_maephosop()
    cloud_cutout()
    print('DONE: 8 textures created in', OUT)
