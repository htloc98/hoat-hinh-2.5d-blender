"""Draw all 22 hand-crafted 2D cut-out sprites (transparent PNGs) for Eopsin — Korean Deity of Wealth.
Korean folklore illustrated style: crisp dark ink outlines, glossy obsidian-black serpent scales
with emerald-gold highlights, vibrant traditional hanbok, brass yeopjeon coins, and warm divine aura.
Run: python3 make_chars.py
"""
import math, os
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chars')
os.makedirs(OUT, exist_ok=True)
W, H = 800, 1200
FINAL = 2       # 1600 x 2400 saved PNG
SS = 2          # supersampling for crisp ink outlines
K = FINAL * SS
OL = 12

INK       = (20, 16, 26, 255)
SNAKE_BK  = (28, 30, 42, 255)
SNAKE_HI  = (62, 68, 92, 255)
SNAKE_BL  = (46, 56, 68, 255)
BELLY     = (146, 138, 114, 255)
SKIN      = (242, 206, 178, 255)
SKIN_D    = (208, 164, 134, 255)
HAIR      = (24, 22, 32, 255)
WHITE     = (252, 248, 240, 255)
CREAM     = (240, 228, 198, 255)
GOLD      = (250, 198, 66, 255)
GOLD_D    = (194, 136, 28, 255)
GOLD_L    = (255, 238, 162, 255)
CRIMSON   = (196, 42, 48, 255)
CRIM_D    = (132, 22, 30, 255)
JADE      = (64, 148, 124, 255)
JADE_D    = (36, 98, 84, 255)
INDIGO    = (46, 68, 116, 255)
INDIGO_D  = (26, 42, 78, 255)
CORAL     = (224, 96, 86, 255)
CORAL_D   = (166, 56, 52, 255)
STRAW     = (224, 190, 116, 255)
STRAW_D   = (172, 138, 72, 255)
BROWN     = (124, 78, 46, 255)
BROWN_D   = (76, 46, 26, 255)
AMBER     = (196, 118, 46, 255)
AMBER_D   = (138, 74, 24, 255)
TOAD_G    = (88, 116, 66, 255)
TOAD_D    = (54, 76, 42, 255)
PINK      = (248, 176, 192, 255)
FLAME     = (255, 132, 36, 255)
SLATE     = (94, 102, 118, 255)


def P(x, y):
    return (x * K, y * K)


def bezier_pts(p0, p1, p2, p3, steps=24):
    """Smooth cubic Bezier curve points for sinuous organic serpent bodies."""
    pts = []
    for i in range(steps + 1):
        t = i / steps
        u = 1.0 - t
        x = u**3 * p0[0] + 3 * u**2 * t * p1[0] + 3 * u * t**2 * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u**2 * t * p1[1] + 3 * u * t**2 * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


class Pen:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.im = Image.new('RGBA', (w * K, h * K), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def circle(self, x, y, r, fill, ol=OL):
        if ol:
            self.d.ellipse([P(x - r - ol / 2, y - r - ol / 2), P(x + r + ol / 2, y + r + ol / 2)], fill=INK)
        self.d.ellipse([P(x - r + ol / 2, y - r + ol / 2), P(x + r - ol / 2, y + r - ol / 2)], fill=fill)

    def ellipse(self, box, fill, ol=OL):
        x0, y0, x1, y1 = box
        if ol:
            self.d.ellipse([P(x0 - ol / 2, y0 - ol / 2), P(x1 + ol / 2, y1 + ol / 2)], fill=INK)
        self.d.ellipse([P(x0 + ol / 2, y0 + ol / 2), P(x1 - ol / 2, y1 - ol / 2)], fill=fill)

    def poly(self, pts, fill, ol=OL):
        p = [P(*pt) for pt in pts]
        if ol:
            self.d.polygon(p, fill=fill, outline=INK)
            self.d.line(p + [p[0]], fill=INK, width=int(ol * K), joint='curve')
        else:
            self.d.polygon(p, fill=fill)

    def line(self, pts, w, fill, ol=OL):
        p = [P(*pt) for pt in pts]
        if ol:
            self.d.line(p, fill=INK, width=int((w + 2 * ol) * K), joint='curve')
            for pt in p:
                r = (w + 2 * ol) * K / 2
                self.d.ellipse([pt[0] - r, pt[1] - r, pt[0] + r, pt[1] + r], fill=INK)
        self.d.line(p, fill=fill, width=int(w * K), joint='curve')
        for pt in p:
            r = w * K / 2
            self.d.ellipse([pt[0] - r, pt[1] - r, pt[0] + r, pt[1] + r], fill=fill)

    def arc(self, box, a0, a1, w=10, fill=INK):
        x0, y0, x1, y1 = box
        self.d.arc([P(x0, y0), P(x1, y1)], a0, a1, fill=fill, width=int(w * K))

    def glow_circle(self, x, y, r, color, blur=48):
        g = Image.new('RGBA', self.im.size, (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        gd.ellipse([P(x - r, y - r), P(x + r, y + r)], fill=color)
        g = g.filter(ImageFilter.GaussianBlur(blur * FINAL))
        self.im = Image.alpha_composite(g, self.im)
        self.d = ImageDraw.Draw(self.im)

    def glow_poly(self, pts, color, blur=36):
        g = Image.new('RGBA', self.im.size, (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        gd.polygon([P(*pt) for pt in pts], fill=color)
        g = g.filter(ImageFilter.GaussianBlur(blur * FINAL))
        self.im = Image.alpha_composite(g, self.im)
        self.d = ImageDraw.Draw(self.im)

    def save(self, name):
        out = self.im.resize((self.w * FINAL, self.h * FINAL), Image.LANCZOS)
        out.save(os.path.join(OUT, name + '.png'))


# ==============================================================================
# MOTIF HELPERS
# ==============================================================================
def draw_yeopjeon(p, cx, cy, r=32, glow=False):
    """Traditional Korean brass coin (yeopjeon) with square center hole."""
    if glow:
        p.glow_circle(cx, cy, r * 2.0, (255, 212, 82, 130), blur=24)
    p.circle(cx, cy, r, GOLD, ol=6)
    p.circle(cx, cy, r * 0.74, GOLD_D, ol=0)
    p.circle(cx, cy, r * 0.64, GOLD, ol=0)
    s = r * 0.28
    p.poly([(cx - s, cy - s), (cx + s, cy - s), (cx + s, cy + s), (cx - s, cy + s)], (44, 30, 14, 255), ol=3)


def draw_rice_sack(p, cx, cy, w=230, h=270, tilt=0.0):
    """Plump woven Korean straw rice sack (gamani) tied at top."""
    dx = math.sin(tilt) * 40
    # Sack body
    p.ellipse((cx - w / 2, cy - h * 0.42, cx + w / 2, cy + h * 0.52), STRAW, ol=11)
    # Woven horizontal straw texture stripes
    for dy in (-h * 0.16, 0, h * 0.16, h * 0.30):
        hw = w * 0.40 * (1.0 - abs(dy) / (h * 0.85))
        p.line([(cx - hw, cy + dy), (cx + hw, cy + dy)], 6, STRAW_D, ol=0)
    # Tied neck & ruffled top ears
    p.poly([
        (cx - 56 + dx, cy - h * 0.56), (cx - 18 + dx, cy - h * 0.40),
        (cx + 18 + dx, cy - h * 0.40), (cx + 56 + dx, cy - h * 0.56),
        (cx + 32 + dx, cy - h * 0.34), (cx - 32 + dx, cy - h * 0.34),
    ], STRAW, ol=9)
    # Red rope tie around neck
    p.line([(cx - 38 + dx * 0.5, cy - h * 0.38), (cx + 38 + dx * 0.5, cy - h * 0.38)], 14, CRIMSON, ol=5)


def draw_divine_halo(p, cx, cy, r=210, col=(255, 214, 92, 165)):
    """Korean Buddhist/folklore circular golden halo with subtle rays."""
    p.glow_circle(cx, cy, r * 1.45, col, blur=56)
    for i in range(16):
        ang = i * (2 * math.pi / 16)
        x0, y0 = cx + math.cos(ang) * (r * 0.82), cy + math.sin(ang) * (r * 0.82)
        x1, y1 = cx + math.cos(ang) * (r * 1.18), cy + math.sin(ang) * (r * 1.18)
        p.line([(x0, y0), (x1, y1)], 6, GOLD_L, ol=0)
    p.arc((cx - r, cy - r, cx + r, cy + r), 0, 360, w=12, fill=GOLD)
    p.arc((cx - r * 0.84, cy - r * 0.84, cx + r * 0.84, cy + r * 0.84), 0, 360, w=6, fill=GOLD_L)


def draw_snake_head(p, cx, cy, scale=1.0, facing=1, eye_glow=True, crown=False, tongue=True, calm=False):
    """Expressive obsidian-black serpent head with golden slit eyes & optional Korean gold crest."""
    s = facing
    r = scale
    # Tongue
    if tongue:
        tx0, ty0 = cx + 68 * s * r, cy + 12 * r
        tx1, ty1 = cx + 118 * s * r, cy + 18 * r
        p.line([(tx0, ty0), (tx1, ty1)], int(7 * r), CRIMSON, ol=3)
        p.line([(tx1, ty1), (tx1 + 24 * s * r, ty1 - 14 * r)], int(5 * r), CRIMSON, ol=2)
        p.line([(tx1, ty1), (tx1 + 24 * s * r, ty1 + 14 * r)], int(5 * r), CRIMSON, ol=2)

    # Head silhouette (diamond-oval noble serpent shape)
    pts = [
        (cx - 56 * s * r, cy - 34 * r),
        (cx + 10 * s * r, cy - 48 * r),
        (cx + 82 * s * r, cy - 8 * r),
        (cx + 76 * s * r, cy + 24 * r),
        (cx + 6 * s * r,  cy + 42 * r),
        (cx - 58 * s * r, cy + 26 * r),
    ]
    p.poly(pts, SNAKE_BK, ol=int(11 * r))
    # Glossy highlight ridge along snout
    p.line([(cx - 32 * s * r, cy - 26 * r), (cx + 46 * s * r, cy - 12 * r)], int(11 * r), SNAKE_HI, ol=0)
    # Subtle lower jaw accent
    p.line([(cx - 20 * s * r, cy + 28 * r), (cx + 52 * s * r, cy + 18 * r)], int(7 * r), BELLY, ol=0)

    # Luminous golden serpent eye
    ex, ey = cx + 22 * s * r, cy - 10 * r
    if eye_glow:
        p.glow_circle(ex, ey, 34 * r, (255, 210, 72, 160), blur=18)
    if calm:
        # Serene happy curved eye
        p.arc((ex - 18 * r, ey - 14 * r, ex + 18 * r, ey + 14 * r), 195, 345, w=int(9 * r), fill=GOLD_L)
    else:
        p.ellipse((ex - 19 * r, ey - 13 * r, ex + 19 * r, ey + 13 * r), GOLD, ol=int(5 * r))
        # Vertical slit pupil
        p.ellipse((ex - 5 * r, ey - 11 * r, ex + 5 * r, ey + 11 * r), INK, ol=0)
        p.circle(ex - 5 * s * r, ey - 4 * r, 4 * r, WHITE, ol=0)

    # Optional Korean divine gold crest/crown on Eopsin's head
    if crown:
        kx, ky = cx - 8 * s * r, cy - 48 * r
        p.glow_circle(kx, ky - 22 * r, 60 * r, (255, 216, 86, 150), blur=26)
        p.poly([
            (kx - 36 * r, ky + 4 * r),
            (kx - 42 * r, ky - 38 * r),
            (kx - 16 * r, ky - 18 * r),
            (kx,          ky - 58 * r),
            (kx + 16 * r, ky - 18 * r),
            (kx + 42 * r, ky - 38 * r),
            (kx + 36 * r, ky + 4 * r),
        ], GOLD, ol=int(7 * r))
        p.circle(kx, ky - 18 * r, 10 * r, CRIMSON, ol=int(4 * r))


def draw_snake_coils(p, cx, base_y, width=320, layers=3, thickness=64, glow_scales=False):
    """Draw stacked glossy obsidian-black serpent coils with subtle belly & scale highlights."""
    for i in range(layers):
        ly = base_y - i * (thickness * 0.78)
        lw = width * (1.0 - i * 0.14)
        p.ellipse((cx - lw / 2, ly - thickness / 2, cx + lw / 2, ly + thickness / 2), SNAKE_BK, ol=11)
        # Belly underside stripe
        p.arc((cx - lw * 0.44, ly - thickness * 0.25, cx + lw * 0.44, ly + thickness * 0.42), 20, 160, w=10, fill=BELLY)
        # Glossy blue-slate scale highlight on top arc
        hi_col = GOLD_D if glow_scales else SNAKE_HI
        p.arc((cx - lw * 0.42, ly - thickness * 0.40, cx + lw * 0.42, ly + thickness * 0.15), 205, 335, w=9, fill=hi_col)


def draw_hanbok_person(p, cx, y_feet, scale=1.0, gender='m', coat_col=INDIGO, coat_d=INDIGO_D,
                       skirt_col=CREAM, expr='neutral', arms='down', hat=None, prop=None, flip=1):
    """Expressive Korean character in traditional Hanbok (jeogori + chima / baji + durumagi)."""
    s = flip
    sc = scale
    head_y = y_feet - 620 * sc

    # Lower garment (Chima wide skirt or Baji + Durumagi robe)
    if gender == 'f':
        # Wide billowing Korean Chima skirt
        p.poly([
            (cx - 88 * sc, y_feet - 420 * sc),
            (cx + 88 * sc, y_feet - 420 * sc),
            (cx + 158 * sc, y_feet - 18 * sc),
            (cx - 158 * sc, y_feet - 18 * sc),
        ], skirt_col, ol=11)
        # Vertical hanbok folds
        p.line([(cx - 42 * sc, y_feet - 380 * sc), (cx - 64 * sc, y_feet - 36 * sc)], int(7 * sc), coat_d, ol=0)
        p.line([(cx + 38 * sc, y_feet - 380 * sc), (cx + 58 * sc, y_feet - 36 * sc)], int(7 * sc), coat_d, ol=0)
        # Rubber shoes (gomusin) peeking out
        p.ellipse((cx - 82 * sc, y_feet - 34 * sc, cx - 18 * sc, y_feet + 6 * sc), WHITE, ol=7)
        p.ellipse((cx + 18 * sc, y_feet - 34 * sc, cx + 82 * sc, y_feet + 6 * sc), WHITE, ol=7)
    else:
        # Boots/shoes
        p.ellipse((cx - 95 * sc, y_feet - 42 * sc, cx - 16 * sc, y_feet + 6 * sc), BROWN_D, ol=8)
        p.ellipse((cx + 16 * sc, y_feet - 42 * sc, cx + 95 * sc, y_feet + 6 * sc), BROWN_D, ol=8)
        # Wide Korean baji trousers / durumagi robe
        p.poly([
            (cx - 84 * sc, y_feet - 430 * sc),
            (cx + 84 * sc, y_feet - 430 * sc),
            (cx + 124 * sc, y_feet - 40 * sc),
            (cx - 124 * sc, y_feet - 40 * sc),
        ], skirt_col, ol=11)
        p.line([(cx, y_feet - 410 * sc), (cx + 12 * s * sc, y_feet - 52 * sc)], int(8 * sc), coat_d, ol=0)

    # Upper Jeogori jacket
    p.poly([
        (cx - 98 * sc, y_feet - 525 * sc),
        (cx + 98 * sc, y_feet - 525 * sc),
        (cx + 108 * sc, y_feet - 395 * sc),
        (cx - 108 * sc, y_feet - 395 * sc),
    ], coat_col, ol=11)
    # White Korean V-collar (dongjeong) + ribbon tie (goreum)
    p.poly([
        (cx - 40 * sc, y_feet - 532 * sc),
        (cx + 40 * sc, y_feet - 532 * sc),
        (cx + 8 * s * sc, y_feet - 455 * sc),
    ], WHITE, ol=7)
    p.line([(cx + 14 * s * sc, y_feet - 458 * sc), (cx + 42 * s * sc, y_feet - 372 * sc)], int(16 * sc), CRIMSON, ol=5)

    # Arms according to pose
    sh_y = y_feet - 500 * sc
    if arms == 'panic':
        p.line([(cx - 85 * sc, sh_y), (cx - 175 * sc, sh_y - 95 * sc)], int(42 * sc), coat_col)
        p.line([(cx + 85 * sc, sh_y), (cx + 175 * sc, sh_y - 95 * sc)], int(42 * sc), coat_col)
        p.circle(cx - 185 * sc, sh_y - 110 * sc, 28 * sc, SKIN, ol=8)
        p.circle(cx + 185 * sc, sh_y - 110 * sc, 28 * sc, SKIN, ol=8)
    elif arms == 'broom':
        p.line([(cx - 85 * sc, sh_y), (cx - 120 * sc, sh_y - 80 * sc)], int(42 * sc), coat_col)
        p.line([(cx + 85 * sc, sh_y), (cx + 110 * sc, sh_y - 95 * sc)], int(42 * sc), coat_col)
        # Traditional straw broom swung overhead
        bx0, by0 = cx - 175 * s * sc, sh_y - 150 * sc
        bx1, by1 = cx + 195 * s * sc, sh_y - 28 * sc
        p.line([(bx0, by0), (bx1, by1)], int(20 * sc), BROWN, ol=7)
        # Straw bristles at far end
        p.poly([
            (bx1 - 12 * s * sc, by1 - 24 * sc),
            (bx1 + 115 * s * sc, by1 - 52 * sc),
            (bx1 + 125 * s * sc, by1 + 65 * sc),
            (bx1 - 14 * s * sc, by1 + 26 * sc),
        ], STRAW, ol=9)
        p.line([(bx1 + 10 * s * sc, by1 - 20 * sc), (bx1 + 8 * s * sc, by1 + 24 * sc)], int(12 * sc), CRIMSON, ol=4)
        p.circle(cx - 120 * sc, sh_y - 85 * sc, 26 * sc, SKIN, ol=8)
        p.circle(cx + 110 * sc, sh_y - 95 * sc, 26 * sc, SKIN, ol=8)
    elif arms == 'stop':
        p.line([(cx - 85 * sc, sh_y), (cx - 108 * sc, sh_y + 92 * sc)], int(42 * sc), coat_col)
        p.line([(cx + 85 * s * sc, sh_y), (cx + 195 * s * sc, sh_y - 25 * sc)], int(44 * sc), coat_col)
        p.circle(cx + 215 * s * sc, sh_y - 32 * sc, 34 * sc, SKIN, ol=8)
    elif arms == 'prayer':
        p.line([(cx - 88 * sc, sh_y), (cx - 28 * sc, sh_y + 82 * sc)], int(42 * sc), coat_col)
        p.line([(cx + 88 * sc, sh_y), (cx + 28 * sc, sh_y + 82 * sc)], int(42 * sc), coat_col)
        p.ellipse((cx - 34 * sc, sh_y + 46 * sc, cx + 34 * sc, sh_y + 110 * sc), SKIN, ol=8)
    elif arms == 'tray':
        p.line([(cx - 88 * sc, sh_y), (cx - 65 * sc, sh_y + 95 * sc)], int(40 * sc), coat_col)
        p.line([(cx + 88 * sc, sh_y), (cx + 65 * sc, sh_y + 95 * sc)], int(40 * sc), coat_col)
        # Wooden offering tray (soban) with steaming rice bowl & rice cakes
        ty = sh_y + 102 * sc
        p.poly([(cx - 145 * sc, ty - 14 * sc), (cx + 145 * sc, ty - 14 * sc),
                (cx + 125 * sc, ty + 18 * sc), (cx - 125 * sc, ty + 18 * sc)], BROWN, ol=8)
        # Brass rice bowl + heaped white rice
        p.ellipse((cx - 68 * sc, ty - 76 * sc, cx + 22 * sc, ty - 10 * sc), WHITE, ol=7)
        p.poly([(cx - 72 * sc, ty - 42 * sc), (cx + 26 * sc, ty - 42 * sc),
                (cx + 12 * sc, ty - 10 * sc), (cx - 58 * sc, ty - 10 * sc)], GOLD, ol=7)
        # Colorful tteok rice cakes
        p.circle(cx + 68 * sc, ty - 34 * sc, 24 * sc, PINK, ol=6)
        p.circle(cx + 96 * sc, ty - 28 * sc, 22 * sc, JADE, ol=6)
        p.circle(cx + 78 * sc, ty - 56 * sc, 20 * sc, CREAM, ol=6)
    elif arms == 'sweep_gentle':
        p.line([(cx - 85 * sc, sh_y), (cx - 40 * sc, sh_y + 95 * sc)], int(40 * sc), coat_col)
        p.line([(cx + 85 * sc, sh_y), (cx + 42 * sc, sh_y + 115 * sc)], int(40 * sc), coat_col)
        # Gentle broom sweeping floor dust cleanly
        p.line([(cx - 55 * sc, sh_y + 35 * sc), (cx + 125 * sc, y_feet - 55 * sc)], int(16 * sc), BROWN, ol=6)
        p.poly([(cx + 98 * sc, y_feet - 82 * sc), (cx + 160 * sc, y_feet - 65 * sc),
                (cx + 182 * sc, y_feet - 8 * sc), (cx + 86 * sc, y_feet - 12 * sc)], STRAW, ol=8)
        p.circle(cx - 35 * sc, sh_y + 95 * sc, 24 * sc, SKIN, ol=7)
        p.circle(cx + 42 * sc, sh_y + 115 * sc, 24 * sc, SKIN, ol=7)
    elif arms == 'joy':
        p.line([(cx - 85 * sc, sh_y), (cx - 145 * sc, sh_y - 55 * sc)], int(42 * sc), coat_col)
        p.line([(cx + 85 * sc, sh_y), (cx + 145 * sc, sh_y - 55 * sc)], int(42 * sc), coat_col)
        p.circle(cx - 155 * sc, sh_y - 68 * sc, 26 * sc, SKIN, ol=8)
        p.circle(cx + 155 * sc, sh_y - 68 * sc, 26 * sc, SKIN, ol=8)
        # Golden fortune pouch (bokjumeoni) in hand
        p.circle(cx + 155 * sc, sh_y - 24 * sc, 42 * sc, CRIMSON, ol=8)
        p.circle(cx + 155 * sc, sh_y - 24 * sc, 18 * sc, GOLD, ol=4)
    else:
        p.line([(cx - 85 * sc, sh_y), (cx - 108 * sc, sh_y + 115 * sc)], int(42 * sc), coat_col)
        p.line([(cx + 85 * sc, sh_y), (cx + 108 * sc, sh_y + 115 * sc)], int(42 * sc), coat_col)
        p.circle(cx - 110 * sc, sh_y + 125 * sc, 24 * sc, SKIN, ol=7)
        p.circle(cx + 110 * sc, sh_y + 125 * sc, 24 * sc, SKIN, ol=7)

    # Neck & Head
    p.circle(cx, head_y, 92 * sc, SKIN, ol=11)
    # Hair
    if gender == 'f':
        # Traditional Korean low bun (jjokjinmeori) with jade binyeo hairpin
        p.circle(cx - 82 * s * sc, head_y + 28 * sc, 36 * sc, HAIR, ol=8)
        p.line([(cx - 122 * s * sc, head_y + 22 * sc), (cx - 42 * s * sc, head_y + 34 * sc)], int(11 * sc), JADE, ol=4)
        p.arc((cx - 94 * sc, head_y - 98 * sc, cx + 94 * sc, head_y + 52 * sc), 180, 360, w=int(42 * sc), fill=HAIR)
        p.poly([(cx - 92 * sc, head_y - 12 * sc), (cx - 72 * sc, head_y - 84 * sc),
                (cx + 72 * sc, head_y - 84 * sc), (cx + 92 * sc, head_y - 12 * sc),
                (cx, head_y - 42 * sc)], HAIR, ol=0)
    else:
        p.poly([(cx - 92 * sc, head_y - 18 * sc), (cx - 84 * sc, head_y - 92 * sc),
                (cx + 84 * sc, head_y - 92 * sc), (cx + 92 * sc, head_y - 18 * sc),
                (cx, head_y - 50 * sc)], HAIR, ol=0)
        if hat != 'gat':
            # Topknot (sangtu)
            p.circle(cx, head_y - 102 * sc, 26 * sc, HAIR, ol=8)

    # Traditional Korean Gat hat (elder)
    if hat == 'gat':
        p.ellipse((cx - 165 * sc, head_y - 95 * sc, cx + 165 * sc, head_y - 58 * sc), (34, 32, 42, 255), ol=9)
        p.poly([(cx - 64 * sc, head_y - 78 * sc), (cx - 52 * sc, head_y - 165 * sc),
                (cx + 52 * sc, head_y - 165 * sc), (cx + 64 * sc, head_y - 78 * sc)], (26, 24, 34, 255), ol=9)
        # Elder white beard
        p.poly([(cx - 32 * sc, head_y + 62 * sc), (cx + 32 * sc, head_y + 62 * sc),
                (cx + 12 * sc, head_y + 152 * sc), (cx - 12 * sc, head_y + 152 * sc)], WHITE, ol=7)

    # Facial expressions
    exL, exR, ey = cx - 32 * sc, cx + 32 * sc, head_y - 2 * sc
    if expr == 'panic':
        p.circle(exL, ey, 20 * sc, WHITE, ol=6)
        p.circle(exR, ey, 20 * sc, WHITE, ol=6)
        p.circle(exL, ey, 7 * sc, INK, ol=0)
        p.circle(exR, ey, 7 * sc, INK, ol=0)
        p.ellipse((cx - 24 * sc, head_y + 24 * sc, cx + 24 * sc, head_y + 66 * sc), CRIM_D, ol=6)
        # Sweat drops
        p.ellipse((cx + 98 * sc, head_y - 52 * sc, cx + 122 * sc, head_y - 16 * sc), (146, 216, 255, 255), ol=4)
    elif expr == 'angry':
        p.line([(exL - 18 * sc, ey - 22 * sc), (exL + 16 * sc, ey - 8 * sc)], int(9 * sc), INK, ol=0)
        p.line([(exR + 18 * sc, ey - 22 * sc), (exR - 16 * sc, ey - 8 * sc)], int(9 * sc), INK, ol=0)
        p.circle(exL, ey + 4 * sc, 11 * sc, INK, ol=0)
        p.circle(exR, ey + 4 * sc, 11 * sc, INK, ol=0)
        p.ellipse((cx - 22 * sc, head_y + 28 * sc, cx + 22 * sc, head_y + 56 * sc), CRIM_D, ol=6)
    elif expr == 'smile' or expr == 'grateful':
        p.arc((exL - 16 * sc, ey - 12 * sc, exL + 16 * sc, ey + 14 * sc), 190, 350, w=int(8 * sc), fill=INK)
        p.arc((exR - 16 * sc, ey - 12 * sc, exR + 16 * sc, ey + 14 * sc), 190, 350, w=int(8 * sc), fill=INK)
        p.arc((cx - 24 * sc, head_y + 18 * sc, cx + 24 * sc, head_y + 54 * sc), 15, 165, w=int(8 * sc), fill=INK)
        # Warm rosy cheeks
        p.circle(exL - 14 * sc, ey + 24 * sc, 14 * sc, (242, 148, 142, 145), ol=0)
        p.circle(exR + 14 * sc, ey + 24 * sc, 14 * sc, (242, 148, 142, 145), ol=0)
    elif expr == 'sad':
        p.line([(exL - 16 * sc, ey - 8 * sc), (exL + 14 * sc, ey - 20 * sc)], int(8 * sc), INK, ol=0)
        p.line([(exR + 16 * sc, ey - 8 * sc), (exR - 14 * sc, ey - 20 * sc)], int(8 * sc), INK, ol=0)
        p.circle(exL, ey + 6 * sc, 9 * sc, INK, ol=0)
        p.circle(exR, ey + 6 * sc, 9 * sc, INK, ol=0)
        p.arc((cx - 22 * sc, head_y + 34 * sc, cx + 22 * sc, head_y + 62 * sc), 195, 345, w=int(8 * sc), fill=INK)
    else:
        p.circle(exL, ey, 11 * sc, INK, ol=0)
        p.circle(exR, ey, 11 * sc, INK, ol=0)
        p.arc((cx - 18 * sc, head_y + 24 * sc, cx + 18 * sc, head_y + 48 * sc), 15, 165, w=int(7 * sc), fill=INK)


# ==============================================================================
# BUILD ALL 22 SPRITES
# ==============================================================================
def make_snake_visitor():
    p = Pen()
    p.glow_circle(400, 820, 260, (110, 170, 150, 55), blur=55)
    draw_snake_coils(p, 400, 1020, width=420, layers=3, thickness=74)
    # Smooth S-curved neck rising from coils
    neck = bezier_pts((445, 875), (535, 765), (320, 685), (365, 585), steps=24)
    p.line(neck, 58, SNAKE_BK)
    p.line(neck[:-3], 12, SNAKE_HI, ol=0)
    draw_snake_head(p, 362, 572, scale=1.18, facing=1, eye_glow=True, crown=False, tongue=True)
    p.save('snake_visitor')


def make_snake_alert():
    p = Pen()
    p.glow_circle(400, 720, 240, (255, 120, 70, 65), blur=50)
    draw_snake_coils(p, 420, 1020, width=380, layers=3, thickness=70)
    neck = bezier_pts((455, 875), (575, 710), (310, 595), (350, 492), steps=24)
    p.line(neck, 58, SNAKE_BK)
    p.line(neck[:-3], 12, SNAKE_HI, ol=0)
    draw_snake_head(p, 342, 482, scale=1.22, facing=-1, eye_glow=True, crown=False, tongue=True)
    p.save('snake_alert')


def make_eopsin_deity_reveal():
    p = Pen()
    draw_divine_halo(p, 400, 430, r=245, col=(255, 214, 86, 175))
    p.glow_circle(400, 880, 300, (255, 198, 66, 115), blur=60)
    # Floating golden brass coins (yeopjeon) orbiting Eopsin
    for cx, cy, cr in [(155, 360, 34), (645, 330, 36), (130, 620, 30), (675, 590, 32), (210, 210, 26), (595, 200, 28)]:
        draw_yeopjeon(p, cx, cy, cr, glow=True)
    draw_snake_coils(p, 400, 1040, width=460, layers=4, thickness=76, glow_scales=True)
    # Tall regal sinuous S-body
    neck = bezier_pts((445, 830), (620, 675), (235, 545), (408, 402), steps=28)
    p.line(neck, 68, SNAKE_BK)
    p.line(neck[:-3], 14, GOLD_D, ol=0)
    draw_snake_head(p, 415, 385, scale=1.35, facing=1, eye_glow=True, crown=True, tongue=False)
    p.save('eopsin_deity_reveal')


def make_eopsin_granary_peek():
    p = Pen()
    p.glow_circle(400, 760, 280, (255, 202, 92, 95), blur=56)
    # Two plump rice sacks in foreground/midground
    draw_rice_sack(p, 265, 915, w=250, h=290, tilt=-0.08)
    draw_rice_sack(p, 545, 925, w=250, h=280, tilt=0.08)
    # Eopsin winding gracefully between the sacks
    neck = bezier_pts((405, 960), (495, 815), (305, 695), (418, 568), steps=24)
    p.line(neck, 62, SNAKE_BK)
    p.line(neck[:-3], 12, SNAKE_HI, ol=0)
    draw_snake_head(p, 425, 555, scale=1.22, facing=1, eye_glow=True, crown=False, tongue=True)
    draw_rice_sack(p, 395, 1020, w=265, h=235, tilt=0.02)
    p.save('eopsin_granary_peek')


def make_eopsin_fortune_coil():
    p = Pen()
    p.glow_circle(400, 760, 320, (255, 204, 72, 135), blur=62)
    # Mound of gleaming golden rice & coins underneath
    p.ellipse((110, 860, 690, 1110), GOLD_D, ol=11)
    p.ellipse((145, 875, 655, 1085), GOLD, ol=0)
    for cx, cy, cr in [(200, 990, 32), (295, 1025, 34), (410, 1035, 36), (515, 1015, 34),
                       (600, 975, 30), (175, 540, 30), (635, 500, 32), (240, 370, 26), (575, 365, 26)]:
        draw_yeopjeon(p, cx, cy, cr, glow=(cy < 700))
    draw_snake_coils(p, 400, 935, width=410, layers=3, thickness=74, glow_scales=True)
    neck = bezier_pts((445, 780), (585, 635), (265, 525), (406, 418), steps=28)
    p.line(neck, 64, SNAKE_BK)
    p.line(neck[:-3], 13, GOLD_D, ol=0)
    draw_snake_head(p, 412, 405, scale=1.30, facing=1, eye_glow=True, crown=True, tongue=False)
    p.save('eopsin_fortune_coil')


def make_eopsin_rice_rest():
    p = Pen()
    p.glow_circle(400, 820, 280, (255, 212, 110, 105), blur=55)
    draw_rice_sack(p, 250, 920, w=255, h=285, tilt=-0.10)
    draw_rice_sack(p, 555, 925, w=255, h=285, tilt=0.10)
    draw_rice_sack(p, 400, 970, w=280, h=255, tilt=0.0)
    # Content sleeping/coiled black snake resting warmly on top of the center rice sack
    draw_snake_coils(p, 400, 845, width=320, layers=2, thickness=62, glow_scales=True)
    neck = bezier_pts((440, 775), (495, 715), (455, 670), (408, 672), steps=20)
    p.line(neck, 52, SNAKE_BK)
    draw_snake_head(p, 398, 672, scale=1.08, facing=-1, eye_glow=True, crown=False, tongue=False, calm=True)
    p.save('eopsin_rice_rest')


def make_eopsin_royal_cushion():
    p = Pen()
    draw_divine_halo(p, 400, 480, r=210, col=(255, 206, 86, 130))
    # Ornate crimson & gold royal Korean floor cushion (bangseok)
    p.poly([(110, 950), (690, 950), (735, 1075), (65, 1075)], CRIM_D, ol=11)
    p.poly([(135, 920), (665, 920), (695, 1020), (105, 1020)], CRIMSON, ol=10)
    p.line([(135, 965), (665, 965)], 14, GOLD, ol=0)
    # Gold tassels at corners
    p.circle(95, 1045, 22, GOLD, ol=6)
    p.circle(705, 1045, 22, GOLD, ol=6)
    draw_snake_coils(p, 400, 935, width=395, layers=3, thickness=72, glow_scales=True)
    neck = bezier_pts((440, 780), (575, 640), (275, 540), (405, 448), steps=26)
    p.line(neck, 62, SNAKE_BK)
    p.line(neck[:-3], 12, GOLD_D, ol=0)
    draw_snake_head(p, 412, 435, scale=1.28, facing=1, eye_glow=True, crown=True, tongue=False, calm=True)
    p.save('eopsin_royal_cushion')


def make_eopsin_leaving():
    p = Pen()
    # Fading cold-gold mist & drifting coins left behind
    p.glow_circle(540, 820, 220, (140, 165, 205, 85), blur=55)
    for cx, cy, cr in [(560, 770, 26), (645, 690, 22), (690, 845, 20)]:
        draw_yeopjeon(p, cx, cy, cr, glow=False)
    # Long undulating smooth black snake slithering away to the left
    pts = []
    for i in range(32):
        t = i / 31
        x = 690 - 545 * t
        y = 1020 - 190 * (t ** 1.3) + 46 * math.sin(t * 3.2 * math.pi)
        pts.append((x, y))
    p.line(pts, 64, SNAKE_BK)
    p.line(pts[:-4], 12, SNAKE_HI, ol=0)
    draw_snake_head(p, 138, 815, scale=1.12, facing=-1, eye_glow=True, crown=False, tongue=False)
    p.save('eopsin_leaving')


def make_eopsin_eyes_dramatic():
    p = Pen()
    # Deep dramatic shadow hood + huge close-up obsidian snake head with piercing gold eyes
    p.glow_circle(400, 560, 310, (255, 186, 54, 105), blur=68)
    # Smooth sinuous coiled neck looming out of darkness
    neck = bezier_pts((395, 1120), (665, 955), (155, 815), (400, 625), steps=30)
    p.line(neck, 108, SNAKE_BK)
    p.line(neck[:-4], 16, SNAKE_HI, ol=0)
    # Front-facing intimidating yet noble serpent head
    p.ellipse((212, 375, 588, 725), SNAKE_BK, ol=14)
    # Subtle golden scale diamond on brow & nostril accents
    p.poly([(400, 412), (430, 462), (400, 500), (370, 462)], GOLD, ol=4)
    p.circle(362, 650, 9, SNAKE_HI, ol=0)
    p.circle(438, 650, 9, SNAKE_HI, ol=0)
    # Piercing glowing golden slit eyes
    for ex, s in [(312, -1), (488, 1)]:
        p.glow_circle(ex, 550, 75, (255, 210, 64, 180), blur=28)
        p.poly([(ex - 54, 540 - 12 * s), (ex, 520), (ex + 54, 540 + 12 * s), (ex, 578)], GOLD, ol=7)
        p.ellipse((ex - 9, 523, ex + 9, 575), INK, ol=0)
        p.circle(ex - 8, 541, 7, WHITE, ol=0)
    # Forked crimson tongue below snout
    p.line([(400, 738), (400, 822)], 12, CRIMSON, ol=4)
    p.line([(400, 822), (366, 872)], 9, CRIMSON, ol=3)
    p.line([(400, 822), (434, 872)], 9, CRIMSON, ol=3)
    p.save('eopsin_eyes_dramatic')


def make_eopsin_moon_spirit():
    p = Pen()
    draw_divine_halo(p, 400, 510, r=260, col=(255, 224, 128, 145))
    # Drifting pink plum blossoms around the spirit
    for px, py in [(165, 340), (635, 320), (150, 660), (650, 640), (260, 215), (565, 225)]:
        for i in range(5):
            a = i * 2 * math.pi / 5
            p.circle(px + math.cos(a) * 16, py + math.sin(a) * 16, 12, PINK, ol=3)
        p.circle(px, py, 8, GOLD, ol=0)
    draw_snake_coils(p, 400, 990, width=420, layers=3, thickness=70, glow_scales=True)
    neck = bezier_pts((445, 835), (595, 680), (255, 560), (408, 435), steps=26)
    p.line(neck, 62, SNAKE_BK)
    p.line(neck[:-3], 12, GOLD_L, ol=0)
    draw_snake_head(p, 415, 420, scale=1.28, facing=1, eye_glow=True, crown=True, tongue=False, calm=True)
    p.save('eopsin_moon_spirit')


def make_weasel_spirit():
    """Korean golden-amber weasel (jokjebi) — one of Eopsin's shapeshifter forms."""
    p = Pen()
    p.glow_circle(400, 740, 250, (255, 210, 96, 130), blur=55)
    # Fluffy curved tail
    p.line([(495, 935), (615, 835), (640, 665), (585, 540)], 74, AMBER)
    p.circle(585, 540, 42, AMBER_D, ol=8)
    # Lithe upright weasel body
    p.ellipse((285, 650, 515, 1025), AMBER, ol=11)
    p.ellipse((325, 705, 475, 1005), CREAM, ol=0)
    # Paws
    p.ellipse((295, 975, 385, 1035), AMBER_D, ol=8)
    p.ellipse((415, 975, 505, 1035), AMBER_D, ol=8)
    p.ellipse((310, 775, 385, 825), AMBER_D, ol=7)
    p.ellipse((415, 775, 490, 825), AMBER_D, ol=7)
    # Alert cute weasel head + round ears
    p.circle(330, 545, 36, AMBER, ol=9)
    p.circle(470, 545, 36, AMBER, ol=9)
    p.circle(330, 545, 18, PINK, ol=0)
    p.circle(470, 545, 18, PINK, ol=0)
    p.ellipse((305, 545, 495, 695), AMBER, ol=11)
    p.ellipse((345, 615, 455, 688), CREAM, ol=0)
    # Glowing eyes & tiny nose
    p.circle(362, 608, 16, GOLD, ol=5)
    p.circle(438, 608, 16, GOLD, ol=5)
    p.circle(362, 608, 8, INK, ol=0)
    p.circle(438, 608, 8, INK, ol=0)
    p.circle(400, 646, 12, INK, ol=0)
    draw_yeopjeon(p, 210, 585, 30, glow=True)
    p.save('weasel_spirit')


def make_toad_spirit():
    """Mystical Korean fortune toad (dukkeobi) holding a gleaming brass yeopjeon coin."""
    p = Pen()
    p.glow_circle(400, 800, 260, (255, 216, 86, 135), blur=55)
    # Chubby wide toad body
    p.ellipse((195, 690, 605, 1025), TOAD_G, ol=12)
    p.ellipse((255, 790, 545, 1005), CREAM, ol=0)
    # Golden fortune spots on back
    for sx, sy, sr in [(285, 755, 22), (515, 755, 22), (400, 725, 26), (255, 835, 18), (545, 835, 18)]:
        p.circle(sx, sy, sr, GOLD, ol=5)
    # Sturdy legs
    p.ellipse((150, 915, 295, 1035), TOAD_D, ol=10)
    p.ellipse((505, 915, 650, 1035), TOAD_D, ol=10)
    # Wide toad head + protruding golden eyes
    p.circle(305, 670, 52, TOAD_G, ol=10)
    p.circle(495, 670, 52, TOAD_G, ol=10)
    p.circle(305, 670, 28, GOLD, ol=5)
    p.circle(495, 670, 28, GOLD, ol=5)
    p.circle(305, 670, 12, INK, ol=0)
    p.circle(495, 670, 12, INK, ol=0)
    # Smiling mouth holding a gleaming brass coin
    p.arc((275, 735, 525, 835), 12, 168, w=12, fill=INK)
    draw_yeopjeon(p, 400, 815, 42, glow=True)
    p.save('toad_spirit')


def make_homeowner_panic():
    p = Pen()
    draw_hanbok_person(p, 400, 1090, scale=1.08, gender='m', coat_col=INDIGO, coat_d=INDIGO_D,
                       skirt_col=CREAM, expr='panic', arms='panic')
    p.save('homeowner_panic')


def make_homeowner_broom():
    p = Pen()
    draw_hanbok_person(p, 385, 1090, scale=1.08, gender='m', coat_col=INDIGO, coat_d=INDIGO_D,
                       skirt_col=CREAM, expr='angry', arms='broom', flip=1)
    p.save('homeowner_broom')


def make_elder_stop_rule():
    p = Pen()
    p.glow_circle(400, 580, 250, (255, 214, 126, 85), blur=55)
    draw_hanbok_person(p, 380, 1090, scale=1.08, gender='m', coat_col=CREAM, coat_d=STRAW_D,
                       skirt_col=WHITE, expr='neutral', arms='stop', hat='gat', flip=1)
    p.save('elder_stop_rule')


def make_family_bow_royal():
    p = Pen()
    p.glow_circle(400, 740, 270, (255, 212, 118, 80), blur=56)
    draw_hanbok_person(p, 265, 1085, scale=0.88, gender='m', coat_col=JADE, coat_d=JADE_D,
                       skirt_col=CREAM, expr='grateful', arms='prayer')
    draw_hanbok_person(p, 535, 1085, scale=0.86, gender='f', coat_col=CORAL, coat_d=CORAL_D,
                       skirt_col=INDIGO, expr='grateful', arms='prayer', flip=-1)
    p.save('family_bow_royal')


def make_family_offering():
    p = Pen()
    p.glow_circle(400, 760, 260, (255, 218, 124, 105), blur=55)
    draw_hanbok_person(p, 400, 1090, scale=1.06, gender='f', coat_col=JADE, coat_d=JADE_D,
                       skirt_col=CORAL, expr='smile', arms='tray')
    p.save('family_offering')


def make_family_clean_care():
    p = Pen()
    p.glow_circle(400, 760, 240, (255, 224, 148, 95), blur=52)
    draw_hanbok_person(p, 385, 1090, scale=1.04, gender='f', coat_col=CORAL, coat_d=CORAL_D,
                       skirt_col=CREAM, expr='smile', arms='sweep_gentle')
    # Soft sparkle stars showing clean granary
    for sx, sy in [(590, 955), (645, 910), (540, 885)]:
        p.circle(sx, sy, 12, GOLD_L, ol=3)
    p.save('family_clean_care')


def make_family_prosperous():
    p = Pen()
    p.glow_circle(400, 680, 310, (255, 216, 88, 130), blur=62)
    draw_hanbok_person(p, 260, 1085, scale=0.88, gender='m', coat_col=INDIGO, coat_d=INDIGO_D,
                       skirt_col=CREAM, expr='smile', arms='joy')
    draw_hanbok_person(p, 535, 1085, scale=0.86, gender='f', coat_col=GOLD, coat_d=GOLD_D,
                       skirt_col=CRIMSON, expr='smile', arms='joy', flip=-1)
    for cx, cy in [(140, 420), (400, 310), (665, 425)]:
        draw_yeopjeon(p, cx, cy, 28, glow=True)
    p.save('family_prosperous')


def make_family_despair():
    p = Pen()
    # Slumped villager beside broken overturned empty jar & wilted stalks
    p.glow_circle(400, 860, 230, (90, 108, 142, 75), blur=50)
    # Overturned empty clay jar (onggi)
    p.ellipse((460, 895, 705, 1075), BROWN_D, ol=11)
    p.ellipse((455, 920, 540, 1055), INK, ol=7)
    # Wilted brown rice stalks
    for wx in (140, 185, 230):
        p.line([(wx, 1075), (wx - 22, 910), (wx - 68, 865)], 11, STRAW_D, ol=4)
    draw_hanbok_person(p, 325, 1085, scale=0.95, gender='m', coat_col=SLATE, coat_d=(58, 64, 78, 255),
                       skirt_col=(148, 142, 134, 255), expr='sad', arms='down')
    p.save('family_despair')


def make_gashin_kitchen_gate():
    """Pair of Korean household spirits (Gashin): Jowangsin (Kitchen God) & Munsin (Gate Guardian)."""
    p = Pen()
    p.glow_circle(245, 580, 195, (255, 142, 62, 135), blur=50)
    p.glow_circle(555, 580, 195, (118, 198, 255, 125), blur=50)
    # Left: Jowangsin (Kitchen God in crimson-gold robe holding glowing hearth flame)
    draw_hanbok_person(p, 245, 1075, scale=0.84, gender='f', coat_col=CRIMSON, coat_d=CRIM_D,
                       skirt_col=GOLD, expr='smile', arms='prayer')
    p.glow_circle(245, 700, 62, (255, 146, 36, 175), blur=26)
    p.poly([(245, 620), (282, 692), (245, 730), (208, 692)], FLAME, ol=7)
    p.poly([(245, 652), (264, 694), (245, 718), (226, 694)], GOLD_L, ol=0)
    # Right: Munsin (Gate Guardian in royal indigo armor-robe & golden talisman badge)
    draw_hanbok_person(p, 555, 1075, scale=0.86, gender='m', coat_col=INDIGO, coat_d=INDIGO_D,
                       skirt_col=JADE, expr='neutral', arms='stop', flip=-1)
    p.poly([(520, 690), (590, 690), (590, 770), (520, 770)], GOLD, ol=6)
    p.circle(555, 730, 16, CRIMSON, ol=3)
    p.save('gashin_kitchen_gate')


def make_homeowner_thankyou():
    p = Pen()
    p.glow_circle(400, 680, 260, (255, 218, 104, 125), blur=56)
    draw_hanbok_person(p, 400, 1090, scale=1.08, gender='m', coat_col=JADE, coat_d=JADE_D,
                       skirt_col=CREAM, expr='grateful', arms='prayer')
    # Subtle golden gratitude sparkles around folded hands
    for sx, sy in [(255, 640), (545, 640), (300, 520), (500, 520)]:
        p.circle(sx, sy, 14, GOLD_L, ol=4)
    p.save('homeowner_thankyou')


if __name__ == '__main__':
    print('Drawing 22 Eopsin 2D cut-out sprites ->', OUT)
    make_snake_visitor()
    make_snake_alert()
    make_eopsin_deity_reveal()
    make_eopsin_granary_peek()
    make_eopsin_fortune_coil()
    make_eopsin_rice_rest()
    make_eopsin_royal_cushion()
    make_eopsin_leaving()
    make_eopsin_eyes_dramatic()
    make_eopsin_moon_spirit()
    make_weasel_spirit()
    make_toad_spirit()
    make_homeowner_panic()
    make_homeowner_broom()
    make_elder_stop_rule()
    make_family_bow_royal()
    make_family_offering()
    make_family_clean_care()
    make_family_prosperous()
    make_family_despair()
    make_gashin_kitchen_gate()
    make_homeowner_thankyou()
    print('DONE: 22 sprites saved in', OUT)
