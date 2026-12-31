"""Generate painted 2D backdrops, temple plaques, clouds & wave crests for Doc Cuoc's 5 3D sets:
- sky_coast_dusk.png   (dramatic twilight Sam Son cliff & golden moon over sea)
- sky_village_warm.png (peaceful golden-afternoon ancient Vietnamese coast)
- sky_storm_sea.png    (ferocious dark-teal typhoon sky & lightning bolts)
- sky_battle_fire.png  (crimson-amber burning shore sky & smoke)
- sky_split_divine.png (storm indigo parted by blazing vertical golden rift)
- sky_sunrise_peace.png(glorious radiant sunrise over calm Sam Son beach)
- plaque_doccuoc.png   (traditional crimson-gold Vietnamese temple plaque: ĐỀN ĐỘC CƯỚC)
- cloud_cutout.png     (transparent swirling coastal mist cloud)
- wave_foam.png        (transparent stylized ocean wave crest)
Run: python make_textures.py
"""
import math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'tex')
os.makedirs(OUT, exist_ok=True)

def load_font(size):
    for p in ['C:/Windows/Fonts/seguibl.ttf', 'C:/Windows/Fonts/segoeuib.ttf', 'C:/Windows/Fonts/arialbd.ttf']:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                pass
    return ImageFont.load_default()

def grad(w, h, top, mid, bot):
    im = Image.new('RGB', (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        k = y / max(1, h - 1)
        if k < 0.55:
            t = k / 0.55
            c = tuple(int(top[i] + (mid[i] - top[i]) * t) for i in range(3))
        else:
            t = (k - 0.55) / 0.45
            c = tuple(int(mid[i] + (bot[i] - mid[i]) * t) for i in range(3))
        d.line([(0, y), (w, y)], fill=c)
    return im

def draw_stars(d, w, h, seed, count=220, max_y=0.55):
    r = random.Random(seed)
    for _ in range(count):
        x, y = r.random() * w, r.random() * h * max_y
        s = r.choice([1, 2, 2, 3, 4])
        col = r.choice([(255, 246, 214), (210, 232, 255), (255, 214, 158)])
        d.ellipse([x, y, x + s, y + s], fill=col)

def draw_hills(im, layers, seed=1):
    r = random.Random(seed)
    w, h = im.size
    d = ImageDraw.Draw(im)
    for base_y, amp, col in layers:
        pts = [(0, h)]
        steps = 30
        for i in range(steps + 1):
            x = int(w * i / steps)
            y = int(base_y + math.sin(i * 0.55 + seed) * amp + r.uniform(-amp * 0.3, amp * 0.3))
            pts.append((x, y))
        pts.append((w, h))
        d.polygon(pts, fill=col)

def draw_sea_shimmer(im, y0, col_sea, col_glint, cx=None, seed=9):
    w, h = im.size
    cx = cx if cx is not None else w // 2
    d = ImageDraw.Draw(im)
    d.rectangle([0, y0, w, h], fill=col_sea)
    r = random.Random(seed)
    for row in range(y0 + 10, h, 14):
        k = (row - y0) / max(1, h - y0)
        spread = int(120 + 480 * k)
        for _ in range(6):
            rx = cx + r.randint(-spread, spread)
            rw = r.randint(25, int(65 + 90 * k))
            d.line([(rx - rw // 2, row), (rx + rw // 2, row)], fill=col_glint, width=3)

def sky_coast_dusk():
    w, h = 1800, 1200
    im = grad(w, h, (14, 20, 48), (46, 38, 76), (168, 86, 68))
    d = ImageDraw.Draw(im)
    draw_stars(d, w, h, seed=101, count=240, max_y=0.50)
    mx, my = w // 2, 390
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([mx - 390, my - 390, mx + 390, my + 390], fill=(255, 198, 108, 95))
    gd.ellipse([mx - 230, my - 230, mx + 230, my + 230], fill=(255, 224, 152, 130))
    glow = glow.filter(ImageFilter.GaussianBlur(68))
    im.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(im)
    d.ellipse([mx - 140, my - 140, mx + 140, my + 140], fill=(255, 244, 208))
    draw_sea_shimmer(im, 855, (18, 32, 54), (242, 196, 120), cx=mx, seed=11)
    draw_hills(im, [(830, 52, (28, 26, 46))], seed=4)
    im.save(os.path.join(OUT, 'sky_coast_dusk.png'))

def sky_village_warm():
    w, h = 1800, 1200
    im = grad(w, h, (46, 102, 154), (138, 186, 206), (252, 204, 138))
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([w // 2 - 420, 260, w // 2 + 420, 920], fill=(255, 232, 168, 135))
    glow = glow.filter(ImageFilter.GaussianBlur(80))
    im.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(im)
    r = random.Random(202)
    for _ in range(18):
        cx, cy = r.randint(60, w - 60), r.randint(120, 520)
        rx, ry = r.randint(120, 250), r.randint(36, 72)
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(255, 242, 218))
    im = im.filter(ImageFilter.GaussianBlur(8))
    draw_sea_shimmer(im, 825, (32, 114, 134), (252, 234, 182), seed=21)
    draw_hills(im, [(790, 58, (54, 96, 86)), (845, 36, (36, 72, 66))], seed=8)
    im.save(os.path.join(OUT, 'sky_village_warm.png'))

def sky_storm_sea():
    w, h = 1800, 1200
    im = grad(w, h, (8, 16, 26), (18, 42, 56), (12, 28, 42))
    d = ImageDraw.Draw(im)
    r = random.Random(303)
    for _ in range(48):
        cx, cy = r.randint(-120, w + 120), r.randint(40, 680)
        rx, ry = r.randint(150, 340), r.randint(48, 120)
        c = r.choice([(14, 28, 42), (24, 52, 68), (10, 20, 32)])
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=c)
    im = im.filter(ImageFilter.GaussianBlur(14))
    bolt = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bolt)
    pts1 = [(520, 20), (465, 210), (545, 330), (435, 560), (510, 660), (410, 910)]
    pts2 = [(1310, 10), (1375, 200), (1285, 355), (1360, 575), (1270, 770)]
    bd.line(pts1, fill=(140, 232, 255, 210), width=28)
    bd.line(pts2, fill=(140, 232, 255, 185), width=22)
    bolt_g = bolt.filter(ImageFilter.GaussianBlur(22))
    im.paste(bolt_g, (0, 0), bolt_g)
    d = ImageDraw.Draw(im)
    d.line(pts1, fill=(242, 252, 255), width=8)
    d.line(pts2, fill=(228, 248, 255), width=6)
    draw_sea_shimmer(im, 860, (10, 32, 46), (126, 204, 218), seed=31)
    im.save(os.path.join(OUT, 'sky_storm_sea.png'))

def sky_battle_fire():
    w, h = 1800, 1200
    im = grad(w, h, (26, 12, 18), (118, 34, 24), (228, 104, 34))
    d = ImageDraw.Draw(im)
    r = random.Random(404)
    for _ in range(38):
        cx, cy = r.randint(-80, w + 80), r.randint(120, 780)
        rx, ry = r.randint(130, 310), r.randint(55, 130)
        c = r.choice([(46, 18, 20), (84, 28, 24), (146, 52, 24)])
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=c)
    im = im.filter(ImageFilter.GaussianBlur(18))
    d = ImageDraw.Draw(im)
    # Glowing flying embers
    for _ in range(180):
        ex, ey = r.randint(0, w), r.randint(120, h)
        es = r.choice([2, 3, 4, 6])
        d.ellipse([ex, ey, ex + es, ey + es], fill=r.choice([(255, 224, 118), (255, 146, 48), (255, 86, 38)]))
    draw_hills(im, [(865, 58, (32, 14, 16)), (945, 42, (18, 8, 10))], seed=15)
    im.save(os.path.join(OUT, 'sky_battle_fire.png'))

def sky_split_divine():
    w, h = 1800, 1200
    im = grad(w, h, (12, 14, 34), (36, 26, 58), (82, 38, 44))
    # Blazing vertical golden rift cleaving the sky cleanly in half
    rift = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rift)
    mx = w // 2
    rd.polygon([(mx - 240, 0), (mx + 240, 0), (mx + 180, h), (mx - 180, h)], fill=(255, 184, 68, 130))
    rd.polygon([(mx - 110, 0), (mx + 110, 0), (mx + 80, h), (mx - 80, h)], fill=(255, 234, 146, 190))
    rift = rift.filter(ImageFilter.GaussianBlur(58))
    im.paste(rift, (0, 0), rift)
    d = ImageDraw.Draw(im)
    d.polygon([(mx - 24, 0), (mx + 24, 0), (mx + 14, h), (mx - 14, h)], fill=(255, 252, 232))
    draw_stars(d, w, h, seed=505, count=180, max_y=0.65)
    im.save(os.path.join(OUT, 'sky_split_divine.png'))

def sky_sunrise_peace():
    w, h = 1800, 1200
    im = grad(w, h, (28, 54, 106), (196, 118, 112), (255, 210, 128))
    mx, my = w // 2, 710
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([mx - 540, my - 540, mx + 540, my + 540], fill=(255, 212, 118, 145))
    gd.ellipse([mx - 280, my - 280, mx + 280, my + 280], fill=(255, 242, 188, 190))
    glow = glow.filter(ImageFilter.GaussianBlur(72))
    im.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(im)
    d.ellipse([mx - 155, my - 155, mx + 155, my + 155], fill=(255, 250, 224))
    draw_sea_shimmer(im, 820, (28, 94, 118), (255, 226, 148), cx=mx, seed=61)
    draw_hills(im, [(805, 42, (56, 62, 86))], seed=19)
    im.save(os.path.join(OUT, 'sky_sunrise_peace.png'))

def plaque_doccuoc():
    w, h = 1200, 420
    im = Image.new('RGB', (w, h), (138, 20, 22))
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, w - 14, h - 14], outline=(244, 194, 68), width=14)
    d.rectangle([38, 38, w - 38, h - 38], outline=(214, 156, 42), width=5)
    # Corner ornamental gold squares
    for cx in (56, w - 56):
        for cy in (56, h - 56):
            d.rectangle([cx - 18, cy - 18, cx + 18, cy + 18], fill=(244, 194, 68))
    f1 = load_font(112)
    f2 = load_font(44)
    t1 = "ĐỀN ĐỘC CƯỚC"
    t2 = "SAM SON · THANH HOA"
    b1 = d.textbbox((0, 0), t1, font=f1)
    d.text(((w - (b1[2] - b1[0])) // 2 + 4, 86), t1, font=f1, fill=(58, 10, 12))
    d.text(((w - (b1[2] - b1[0])) // 2, 82), t1, font=f1, fill=(255, 220, 104))
    b2 = d.textbbox((0, 0), t2, font=f2)
    d.text(((w - (b2[2] - b2[0])) // 2, 266), t2, font=f2, fill=(248, 212, 134))
    im.save(os.path.join(OUT, 'plaque_doccuoc.png'))

def cloud_cutout():
    w, h = 900, 360
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    blobs = [(220, 210, 155, 86), (390, 155, 195, 108), (585, 185, 175, 96), (710, 225, 120, 72)]
    for cx, cy, rx, ry in blobs:
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(246, 236, 220, 175))
    im = im.filter(ImageFilter.GaussianBlur(18))
    im.save(os.path.join(OUT, 'cloud_cutout.png'))

def wave_foam():
    w, h = 1200, 360
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Stylized ocean wave ridge
    pts = [(0, h)]
    for i in range(41):
        x = int(w * i / 40)
        y = int(165 - 65 * math.sin(i * 0.62) - 24 * math.cos(i * 1.35))
        pts.append((x, y))
    pts.append((w, h))
    d.polygon(pts, fill=(24, 98, 118, 235))
    # Bright white-jade foam crest along top edge
    foam_pts = pts[1:-1]
    d.line(foam_pts, fill=(228, 248, 255, 245), width=26, joint='curve')
    d.line([(x, y + 18) for x, y in foam_pts], fill=(96, 206, 212, 195), width=16, joint='curve')
    im.save(os.path.join(OUT, 'wave_foam.png'))

if __name__ == '__main__':
    print('Generating Doc Cuoc textures ->', OUT)
    sky_coast_dusk()
    sky_village_warm()
    sky_storm_sea()
    sky_battle_fire()
    sky_split_divine()
    sky_sunrise_peace()
    plaque_doccuoc()
    cloud_cutout()
    wave_foam()
    print('DONE: 9 textures created in', OUT)
