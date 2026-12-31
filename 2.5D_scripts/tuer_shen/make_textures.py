"""Generate painted 2D textures & backdrops for Tu'er Shen's 5 3D sets:
- sky_moon.png (celestial moonlit sky with golden-ink mountains & clouds)
- sky_storm.png (dramatic storm clouds & lightning)
- sky_fujian.png (Qing-dynasty Fujian misty mountains & twilight sky)
- sky_underworld.png (deep jade-indigo underworld mist & ghostly spires)
- sky_taiwan.png (warm starlit Taipei/Taiwan night hills & glowing lanterns)
- plaque_court.png (Qing court plaque)
- plaque_temple.png (Tu'er Shen temple plaque)
- edict_ban.png (Imperial ban scroll with red seal)
- cloud_cutout.png (transparent Chinese scroll cloud cutout)
Run: python make_textures.py
"""
import math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'tex')
os.makedirs(OUT, exist_ok=True)

def load_font(size, prefer_cjk=False):
    candidates = (
        ['C:/Windows/Fonts/msyhbd.ttc', 'C:/Windows/Fonts/simhei.ttf', 'C:/Windows/Fonts/mingliub.ttc', 'C:/Windows/Fonts/seguibl.ttf']
        if prefer_cjk else
        ['C:/Windows/Fonts/seguibl.ttf', 'C:/Windows/Fonts/segoeuib.ttf', 'C:/Windows/Fonts/arialbd.ttf']
    )
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                pass
    return ImageFont.load_default()

def grad(w, h, top, bot):
    im = Image.new('RGB', (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        k = y / max(1, h - 1)
        c = tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3))
        d.line([(0, y), (w, y)], fill=c)
    return im

def draw_stars(d, w, h, seed, count=240, max_y=0.65):
    r = random.Random(seed)
    for _ in range(count):
        x, y = r.random() * w, r.random() * h * max_y
        s = r.choice([1, 2, 2, 3, 4])
        col = r.choice([(255, 248, 224), (220, 232, 255), (255, 224, 178)])
        d.ellipse([x, y, x + s, y + s], fill=col)

def draw_mountains(im, layers, seed=1):
    r = random.Random(seed)
    w, h = im.size
    d = ImageDraw.Draw(im)
    for base_y, amp, col in layers:
        pts = [(0, h)]
        steps = 28
        for i in range(steps + 1):
            x = int(w * i / steps)
            y = int(base_y + math.sin(i * 0.65 + seed) * amp + r.uniform(-amp * 0.35, amp * 0.35))
            pts.append((x, y))
        pts.append((w, h))
        d.polygon(pts, fill=col)

def sky_moon():
    w, h = 1800, 1200
    im = grad(w, h, (16, 18, 48), (66, 38, 72))
    d = ImageDraw.Draw(im)
    draw_stars(d, w, h, seed=11, count=280)
    # Huge warm golden full moon
    mx, my = w // 2, 400
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([mx - 380, my - 380, mx + 380, my + 380], fill=(255, 212, 128, 105))
    gd.ellipse([mx - 250, my - 250, mx + 250, my + 250], fill=(255, 232, 168, 130))
    glow = glow.filter(ImageFilter.GaussianBlur(70))
    im.paste(glow, (0, 0), glow)
    d.ellipse([mx - 155, my - 155, mx + 155, my + 155], fill=(255, 246, 214))
    # Subtle jade rabbit silhouette hint inside moon
    d.ellipse([mx - 45, my - 25, mx + 25, my + 55], fill=(242, 228, 188))
    d.ellipse([mx - 18, my - 72, mx + 6, my - 15], fill=(242, 228, 188))
    d.ellipse([mx + 2, my - 68, mx + 24, my - 15], fill=(242, 228, 188))
    draw_mountains(im, [(860, 75, (38, 28, 58)), (960, 55, (24, 18, 38))], seed=3)
    im.save(os.path.join(OUT, 'sky_moon.png'))

def sky_storm():
    w, h = 1800, 1200
    im = grad(w, h, (10, 14, 28), (32, 38, 62))
    d = ImageDraw.Draw(im)
    r = random.Random(22)
    for _ in range(42):
        cx, cy = r.randint(-100, w + 100), r.randint(60, 620)
        rx, ry = r.randint(140, 320), r.randint(45, 110)
        c = r.choice([(22, 28, 48), (34, 42, 68), (16, 20, 36)])
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=c)
    im = im.filter(ImageFilter.GaussianBlur(14))
    # Crackling lightning bolt
    bolt = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bolt)
    pts = [(620, 40), (570, 220), (650, 330), (540, 560), (610, 650), (500, 920)]
    bd.line(pts, fill=(170, 215, 255, 190), width=26)
    bolt_glow = bolt.filter(ImageFilter.GaussianBlur(22))
    im.paste(bolt_glow, (0, 0), bolt_glow)
    d = ImageDraw.Draw(im)
    d.line(pts, fill=(240, 250, 255), width=8)
    pts2 = [(1260, 20), (1320, 190), (1240, 310), (1310, 500)]
    d.line(pts2, fill=(210, 235, 255), width=6)
    draw_mountains(im, [(880, 65, (14, 16, 28))], seed=7)
    im.save(os.path.join(OUT, 'sky_storm.png'))

def sky_fujian():
    w, h = 1800, 1200
    im = grad(w, h, (26, 36, 68), (186, 114, 116))
    d = ImageDraw.Draw(im)
    draw_stars(d, w, h, seed=33, count=140, max_y=0.45)
    # Soft dusk glow near horizon
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([200, 580, 1600, 1250], fill=(255, 184, 130, 120))
    glow = glow.filter(ImageFilter.GaussianBlur(90))
    im.paste(glow, (0, 0), glow)
    draw_mountains(im, [(760, 95, (76, 62, 88)), (860, 75, (52, 42, 68)), (970, 55, (32, 26, 46))], seed=9)
    im.save(os.path.join(OUT, 'sky_fujian.png'))

def sky_underworld():
    w, h = 1800, 1200
    im = grad(w, h, (6, 14, 20), (16, 52, 54))
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([480, 320, 1320, 1120], fill=(42, 188, 152, 95))
    gd.ellipse([720, 180, 1080, 540], fill=(160, 255, 220, 70))
    glow = glow.filter(ImageFilter.GaussianBlur(85))
    im.paste(glow, (0, 0), glow)
    draw_mountains(im, [(820, 115, (10, 30, 34)), (950, 80, (6, 18, 22))], seed=17)
    im.save(os.path.join(OUT, 'sky_underworld.png'))

def sky_taiwan():
    w, h = 1800, 1200
    im = grad(w, h, (16, 22, 52), (88, 42, 64))
    d = ImageDraw.Draw(im)
    draw_stars(d, w, h, seed=55, count=300, max_y=0.65)
    # Warm moon + Taipei hill silhouette with warm city lights
    mx, my = 1320, 260
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([mx - 220, my - 220, mx + 220, my + 220], fill=(255, 222, 150, 100))
    glow = glow.filter(ImageFilter.GaussianBlur(55))
    im.paste(glow, (0, 0), glow)
    d.ellipse([mx - 90, my - 90, mx + 90, my + 90], fill=(255, 246, 218))
    draw_mountains(im, [(830, 70, (34, 24, 48)), (930, 50, (22, 16, 32))], seed=21)
    r = random.Random(99)
    for _ in range(180):
        x = r.randint(40, w - 40); y = r.randint(930, 1160)
        d.ellipse([x, y, x + 6, y + 6], fill=r.choice([(255, 200, 105), (255, 140, 110), (255, 232, 168)]))
    im.save(os.path.join(OUT, 'sky_taiwan.png'))

def make_plaque(filename, main_text, sub_text, bg=(128, 22, 26), border=(240, 192, 74)):
    w, h = 1200, 420
    im = Image.new('RGB', (w, h), bg)
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, w - 16, h - 16], outline=border, width=14)
    d.rectangle([40, 40, w - 40, h - 40], outline=border, width=5)
    f1 = load_font(150, prefer_cjk=True)
    f2 = load_font(44, prefer_cjk=False)
    tw1 = d.textlength(main_text, font=f1)
    d.text(((w - tw1) / 2, 76), main_text, font=f1, fill=border)
    tw2 = d.textlength(sub_text, font=f2)
    d.text(((w - tw2) / 2, 290), sub_text, font=f2, fill=(255, 236, 190))
    im.save(os.path.join(OUT, filename))

def make_edict():
    w, h = 900, 1200
    im = Image.new('RGB', (w, h), (236, 206, 124))
    d = ImageDraw.Draw(im)
    d.rectangle([28, 28, w - 28, h - 28], outline=(168, 42, 34), width=14)
    d.rectangle([52, 52, w - 52, h - 52], outline=(168, 42, 34), width=5)
    f_big = load_font(110, prefer_cjk=False)
    f_mid = load_font(62, prefer_cjk=False)
    f_cjk = load_font(140, prefer_cjk=True)
    for txt, f, y, col in [
        ('IMPERIAL', f_big, 120, (148, 24, 24)),
        ('DECREE', f_big, 250, (148, 24, 24)),
        ('禁', f_cjk, 430, (186, 28, 28)),
        ('WORSHIP', f_mid, 650, (42, 28, 24)),
        ('FORBIDDEN', f_mid, 740, (42, 28, 24)),
    ]:
        tw = d.textlength(txt, font=f)
        d.text(((w - tw) / 2, y), txt, font=f, fill=col)
    # Red imperial seal stamp
    d.rectangle([330, 880, 570, 1080], outline=(198, 28, 28), width=12)
    f_seal = load_font(78, prefer_cjk=True)
    tw = d.textlength('勅令', font=f_seal)
    d.text(((w - tw) / 2, 930), '勅令', font=f_seal, fill=(198, 28, 28))
    im.save(os.path.join(OUT, 'edict_ban.png'))

def make_cloud():
    w, h = 900, 360
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    col = (252, 244, 232, 215)
    for bx in [(140, 150, 420, 300), (300, 70, 620, 290), (500, 130, 780, 300), (60, 190, 280, 310), (640, 185, 840, 305)]:
        d.ellipse(bx, fill=col)
    d.rectangle([140, 235, 760, 308], fill=col)
    im = im.filter(ImageFilter.GaussianBlur(4))
    im.save(os.path.join(OUT, 'cloud_cutout.png'))

if __name__ == '__main__':
    sky_moon()
    sky_storm()
    sky_fujian()
    sky_underworld()
    sky_taiwan()
    make_plaque('plaque_court.png', '明 鏡 高 懸', 'IMPERIAL COURT', bg=(26, 20, 28), border=(246, 202, 86))
    make_plaque('plaque_temple.png', '兔 兒 神 廟', "TU'ER SHEN TEMPLE", bg=(146, 24, 26), border=(250, 206, 86))
    make_edict()
    make_cloud()
    print('OK generated', len(os.listdir(OUT)), 'textures')
