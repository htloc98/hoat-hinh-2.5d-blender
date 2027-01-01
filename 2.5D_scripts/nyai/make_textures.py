"""Generate painted 2D backdrops, ocean wave crests, Room 308 emerald door plaque & Javanese signboard for Nyai Roro Kidul's 5 3D sets:
- sky_java_beach.png      (moody twilight-emerald sky over southern Java volcanic sea & horizon moon)
- sky_underwater.png      (luminous deep emerald-teal Indian Ocean depths with descending light shafts & bubbles)
- sky_storm_cliff.png     (ferocious indigo-emerald storm clouds & lightning bolts over raging ocean)
- sky_kraton_gold.png     (warm regal amber-gold dusk over ancient Javanese volcanic peaks)
- sky_hotel_green.png     (mysterious velvet emerald-green suite interior glow)
- plaque_nyai.png         (ornate emerald-and-gold Javanese royal crest: NYAI RORO KIDUL)
- plaque_room308.png      (luxury emerald-and-brass Indonesian hotel plaque: ROOM 308 · RESERVED)
- wave_emerald.png        (transparent stylized emerald-teal ocean wave crest with foaming white top)
- cloud_cutout.png        (transparent soft sea-mist cloud)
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


def draw_stars(d, w, h, seed, count=210, max_y=0.52):
    r = random.Random(seed)
    for _ in range(count):
        x, y = r.random() * w, r.random() * h * max_y
        s = r.choice([1, 2, 2, 3, 4])
        col = r.choice([(236, 255, 244), (255, 244, 206), (186, 248, 232)])
        d.ellipse([x, y, x + s, y + s], fill=col)


def draw_volcano_ridge(im, layers, seed=1):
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
                + math.sin(i * 0.44 + seed + li * 1.3) * amp
                + math.cos(i * 0.85 + li) * (amp * 0.40)
                + r.uniform(-amp * 0.14, amp * 0.14)
            )
            pts.append((x, y))
        pts.append((w, h))
        d.polygon(pts, fill=col)


def sky_java_beach():
    w, h = 1800, 1200
    im = grad(w, h, (10, 26, 44), (20, 66, 76), (52, 134, 118))
    d = ImageDraw.Draw(im)
    draw_stars(d, w, h, seed=11, count=220, max_y=0.48)
    mx, my = w // 2, 380
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([mx - 420, my - 420, mx + 420, my + 420], fill=(104, 238, 194, 96))
    gd.ellipse([mx - 230, my - 230, mx + 230, my + 230], fill=(224, 255, 236, 145))
    glow = glow.filter(ImageFilter.GaussianBlur(68))
    im.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(im)
    d.ellipse([mx - 125, my - 125, mx + 125, my + 125], fill=(240, 255, 244))
    # Shimmering emerald-moon ocean band
    d.rectangle([0, 830, w, h], fill=(10, 48, 56))
    r = random.Random(22)
    for row in range(845, h, 16):
        k = (row - 830) / max(1, h - 830)
        spread = int(120 + 480 * k)
        for _ in range(6):
            rx = mx + r.randint(-spread, spread)
            rw = r.randint(28, int(68 + 80 * k))
            d.line([(rx - rw // 2, row), (rx + rw // 2, row)], fill=(138, 246, 206), width=3)
    draw_volcano_ridge(im, [(820, 48, (14, 34, 40))], seed=4)
    im.save(os.path.join(OUT, 'sky_java_beach.png'))


def sky_underwater():
    w, h = 1800, 1200
    im = grad(w, h, (8, 86, 82), (6, 48, 56), (4, 24, 34))
    # Descending ethereal emerald god-rays from the ocean surface
    rays = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rays)
    for x0, x1, alpha in [(260, 560, 68), (680, 1120, 95), (1240, 1560, 64)]:
        rd.polygon([(x0, 0), (x1, 0), (x1 + 140, h), (x0 - 140, h)], fill=(116, 248, 206, alpha))
    rays = rays.filter(ImageFilter.GaussianBlur(52))
    im.paste(rays, (0, 0), rays)
    d = ImageDraw.Draw(im)
    r = random.Random(33)
    for _ in range(140):
        bx, by = r.randint(40, w - 40), r.randint(40, h - 40)
        br = r.choice([4, 6, 8, 12, 16])
        d.ellipse([bx - br, by - br, bx + br, by + br], outline=(186, 255, 236), width=2)
    im.save(os.path.join(OUT, 'sky_underwater.png'))


def sky_storm_cliff():
    w, h = 1800, 1200
    im = grad(w, h, (8, 18, 28), (16, 46, 54), (10, 32, 38))
    d = ImageDraw.Draw(im)
    r = random.Random(44)
    for _ in range(48):
        cx, cy = r.randint(-120, w + 120), r.randint(40, 680)
        rx, ry = r.randint(150, 340), r.randint(48, 120)
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=r.choice([(10, 26, 36), (18, 56, 62), (8, 20, 28)]))
    im = im.filter(ImageFilter.GaussianBlur(14))
    bolt = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bolt)
    pts1 = [(480, 10), (425, 210), (505, 330), (395, 560), (470, 670), (375, 900)]
    pts2 = [(1340, 10), (1405, 200), (1315, 355), (1390, 575), (1295, 780)]
    bd.line(pts1, fill=(116, 255, 214, 210), width=28)
    bd.line(pts2, fill=(116, 255, 214, 185), width=22)
    bolt = bolt.filter(ImageFilter.GaussianBlur(22))
    im.paste(bolt, (0, 0), bolt)
    d = ImageDraw.Draw(im)
    d.line(pts1, fill=(236, 255, 248), width=8)
    d.line(pts2, fill=(224, 255, 244), width=6)
    im.save(os.path.join(OUT, 'sky_storm_cliff.png'))


def sky_kraton_gold():
    w, h = 1800, 1200
    im = grad(w, h, (28, 22, 48), (112, 58, 52), (236, 168, 86))
    mx, my = w // 2, 540
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([mx - 500, my - 460, mx + 500, my + 460], fill=(255, 206, 104, 130))
    glow = glow.filter(ImageFilter.GaussianBlur(72))
    im.paste(glow, (0, 0), glow)
    draw_volcano_ridge(im, [(785, 86, (56, 36, 44)), (895, 48, (32, 20, 26))], seed=17)
    im.save(os.path.join(OUT, 'sky_kraton_gold.png'))


def sky_hotel_green():
    w, h = 1800, 1200
    im = grad(w, h, (8, 36, 28), (14, 68, 50), (10, 44, 34))
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([w // 2 - 480, 200, w // 2 + 480, 960], fill=(82, 224, 162, 85))
    glow = glow.filter(ImageFilter.GaussianBlur(78))
    im.paste(glow, (0, 0), glow)
    im.save(os.path.join(OUT, 'sky_hotel_green.png'))


def plaque_nyai():
    w, h = 1200, 420
    im = Image.new('RGB', (w, h), (10, 52, 42))
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, w - 14, h - 14], outline=(244, 198, 76), width=16)
    d.rectangle([38, 38, w - 38, h - 38], outline=(82, 214, 162), width=6)
    for cx in (58, w - 58):
        for cy in (58, h - 58):
            d.polygon([(cx, cy - 18), (cx + 18, cy), (cx, cy + 18), (cx - 18, cy)], fill=(244, 198, 76))
    f1 = load_font(92)
    f2 = load_font(42)
    t1 = "NYAI RORO KIDUL"
    t2 = "QUEEN OF THE SOUTHERN SEA"
    b1 = d.textbbox((0, 0), t1, font=f1)
    d.text(((w - (b1[2] - b1[0])) // 2 + 4, 98), t1, font=f1, fill=(6, 22, 18))
    d.text(((w - (b1[2] - b1[0])) // 2, 94), t1, font=f1, fill=(255, 226, 118))
    b2 = d.textbbox((0, 0), t2, font=f2)
    d.text(((w - (b2[2] - b2[0])) // 2, 266), t2, font=f2, fill=(166, 248, 216))
    im.save(os.path.join(OUT, 'plaque_nyai.png'))


def plaque_room308():
    w, h = 1200, 420
    im = Image.new('RGB', (w, h), (12, 62, 46))
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, w - 14, h - 14], outline=(244, 198, 76), width=16)
    d.rectangle([38, 38, w - 38, h - 38], outline=(204, 156, 46), width=5)
    f1 = load_font(124)
    f2 = load_font(44)
    t1 = "ROOM 308"
    t2 = "RESERVED FOR THE QUEEN"
    b1 = d.textbbox((0, 0), t1, font=f1)
    d.text(((w - (b1[2] - b1[0])) // 2 + 4, 82), t1, font=f1, fill=(6, 24, 18))
    d.text(((w - (b1[2] - b1[0])) // 2, 78), t1, font=f1, fill=(255, 226, 118))
    b2 = d.textbbox((0, 0), t2, font=f2)
    d.text(((w - (b2[2] - b2[0])) // 2, 268), t2, font=f2, fill=(176, 250, 220))
    im.save(os.path.join(OUT, 'plaque_room308.png'))


def wave_emerald():
    w, h = 1200, 360
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(0, h)]
    for i in range(41):
        x = int(w * i / 40)
        y = int(165 - 65 * math.sin(i * 0.62) - 24 * math.cos(i * 1.35))
        pts.append((x, y))
    pts.append((w, h))
    d.polygon(pts, fill=(16, 118, 102, 240))
    foam_pts = pts[1:-1]
    d.line(foam_pts, fill=(228, 255, 248, 248), width=26, joint='curve')
    d.line([(x, y + 18) for x, y in foam_pts], fill=(82, 228, 194, 195), width=16, joint='curve')
    im.save(os.path.join(OUT, 'wave_emerald.png'))


def cloud_cutout():
    w, h = 900, 360
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    blobs = [(210, 210, 155, 82), (390, 150, 200, 104), (585, 185, 180, 94), (710, 225, 125, 70)]
    for cx, cy, rx, ry in blobs:
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(224, 246, 238, 165))
    im = im.filter(ImageFilter.GaussianBlur(18))
    im.save(os.path.join(OUT, 'cloud_cutout.png'))


if __name__ == '__main__':
    print('Generating Nyai Roro Kidul textures ->', OUT)
    sky_java_beach()
    sky_underwater()
    sky_storm_cliff()
    sky_kraton_gold()
    sky_hotel_green()
    plaque_nyai()
    plaque_room308()
    wave_emerald()
    cloud_cutout()
    print('DONE: 9 textures created in', OUT)
