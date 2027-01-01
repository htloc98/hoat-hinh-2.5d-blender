"""Draw all 22 hand-crafted 2D cut-out sprites (transparent PNGs) for Mayari & Apolaki — Philippine Tagalog Mythology.
Pre-colonial Philippine celestial storybook style with STRICT back-to-front anatomical layering:
all back hair, crescent halos, flowing capes & solar crowns are drawn BEFORE torso and face circle
so nothing EVER overlaps cheeks or facial features.
Visual continuity: Mayari has TWO luminous eyes pre-war (s08..s18) and ONE radiant silver eye +
gentle moonlit scar on the darkened eye post-war (s04..s07, s19..s28)!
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

INK        = (18, 16, 28, 255)
SKIN       = (228, 174, 134, 255)
SKIN_D     = (186, 130, 94, 255)
HAIR       = (20, 18, 30, 255)
WHITE      = (250, 252, 255, 255)
SILVER     = (210, 228, 250, 255)
SILVER_D   = (142, 168, 212, 255)
MOON_B     = (124, 178, 246, 255)
MOON_D     = (56, 86, 152, 255)
INDIGO     = (34, 48, 98, 255)
INDIGO_D   = (18, 26, 62, 255)
GOLD       = (252, 198, 62, 255)
GOLD_D     = (194, 136, 24, 255)
GOLD_L     = (255, 242, 168, 255)
SUN_ORG    = (252, 126, 36, 255)
CRIMSON    = (202, 42, 42, 255)
CRIM_D     = (136, 22, 24, 255)
BAMBOO     = (196, 168, 86, 255)
BAMBOO_D   = (132, 108, 46, 255)
PURPLE     = (118, 88, 168, 255)
SCAR_COL   = (156, 98, 124, 255)


def P(x, y):
    return (x * K, y * K)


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

    def save(self, name):
        out = self.im.resize((self.w * FINAL, self.h * FINAL), Image.LANCZOS)
        out.save(os.path.join(OUT, name + '.png'))


# ==============================================================================
# MOTIF HELPERS
# ==============================================================================
def draw_sparkle(p, cx, cy, r=28, col=WHITE):
    pts = [
        (cx, cy - r), (cx + r * 0.28, cy - r * 0.28),
        (cx + r, cy), (cx + r * 0.28, cy + r * 0.28),
        (cx, cy + r), (cx - r * 0.28, cy + r * 0.28),
        (cx - r, cy), (cx - r * 0.28, cy - r * 0.28),
    ]
    p.poly(pts, col, ol=4)


def draw_lunar_halo(p, cx, cy, r=230):
    p.glow_circle(cx, cy, r * 1.45, (162, 212, 255, 165), blur=56)
    p.arc((cx - r, cy - r, cx + r, cy + r), 0, 360, w=12, fill=SILVER)
    p.arc((cx - r * 0.85, cy - r * 0.85, cx + r * 0.85, cy + r * 0.85), 0, 360, w=6, fill=WHITE)


def draw_solar_halo(p, cx, cy, r=230):
    p.glow_circle(cx, cy, r * 1.48, (255, 186, 62, 175), blur=56)
    for i in range(16):
        a = i * 2 * math.pi / 16
        p.line([(cx + math.cos(a) * r * 0.78, cy + math.sin(a) * r * 0.78),
                (cx + math.cos(a) * r * 1.24, cy + math.sin(a) * r * 1.24)], 10, GOLD_L, ol=0)
    p.arc((cx - r, cy - r, cx + r, cy + r), 0, 360, w=14, fill=GOLD)


def draw_bamboo_club(p, x0, y0, x1, y1, scale=1.0):
    """Pre-colonial Philippine heavy bamboo war club (yantok / panghampas) with carved bamboo nodes."""
    p.line([(x0, y0), (x1, y1)], int(30 * scale), BAMBOO, ol=9)
    for k in (0.30, 0.58, 0.82):
        mx, my = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
        dx, dy = x1 - x0, y1 - y0
        L = max(1.0, math.hypot(dx, dy))
        nx, ny = -dy / L * 18 * scale, dx / L * 18 * scale
        p.line([(mx - nx, my - ny), (mx + nx, my + ny)], int(8 * scale), BAMBOO_D, ol=0)


def draw_mayari(p, cx, y_feet, scale=1.0, one_eye=True, pose='serene', expr='serene', halo=True, club=False):
    """Mayari — Tagalog Goddess of the Moon in luminous silver-indigo pre-colonial silk & crescent crown.
    STRICT BACK-TO-FRONT LAYERING: halo, back hair, silver cape, body, arms, head/face, crescent crown!
    """
    sc = scale
    head_y = y_feet - 620 * sc
    if halo:
        draw_lunar_halo(p, cx, head_y + 70 * sc, r=230 * sc)

    # --- LAYER 1 (BACK): Flowing dark midnight hair & luminous silver moon-cloak behind body ---
    p.poly([
        (cx - 115 * sc, head_y - 25 * sc),
        (cx + 115 * sc, head_y - 25 * sc),
        (cx + 150 * sc, y_feet - 260 * sc),
        (cx - 150 * sc, y_feet - 260 * sc),
    ], HAIR, ol=10)
    p.poly([
        (cx - 100 * sc, y_feet - 510 * sc),
        (cx - 230 * sc, y_feet - 360 * sc),
        (cx - 195 * sc, y_feet - 85 * sc),
        (cx - 90 * sc,  y_feet - 180 * sc),
    ], SILVER, ol=9)
    p.poly([
        (cx + 100 * sc, y_feet - 510 * sc),
        (cx + 230 * sc, y_feet - 360 * sc),
        (cx + 195 * sc, y_feet - 85 * sc),
        (cx + 90 * sc,  y_feet - 180 * sc),
    ], SILVER, ol=9)

    # --- LAYER 2 (MID): Woven indigo-silver Tagalog skirt, golden sash & bodice ---
    p.poly([
        (cx - 88 * sc, y_feet - 418 * sc),
        (cx + 88 * sc, y_feet - 418 * sc),
        (cx + 145 * sc, y_feet - 18 * sc),
        (cx - 145 * sc, y_feet - 18 * sc),
    ], INDIGO, ol=11)
    p.poly([(cx - 134 * sc, y_feet - 112 * sc), (cx + 134 * sc, y_feet - 112 * sc),
            (cx + 145 * sc, y_feet - 18 * sc), (cx - 145 * sc, y_feet - 18 * sc)], SILVER, ol=9)
    p.line([(cx - 132 * sc, y_feet - 65 * sc), (cx + 132 * sc, y_feet - 65 * sc)], int(10 * sc), GOLD, ol=0)

    p.poly([
        (cx - 96 * sc, y_feet - 525 * sc),
        (cx + 96 * sc, y_feet - 525 * sc),
        (cx + 102 * sc, y_feet - 388 * sc),
        (cx - 102 * sc, y_feet - 388 * sc),
    ], MOON_D, ol=11)
    # Pre-colonial Philippine golden collar & waist belt
    p.arc((cx - 64 * sc, y_feet - 555 * sc, cx + 64 * sc, y_feet - 462 * sc), 15, 165, w=int(18 * sc), fill=GOLD)
    p.poly([(cx - 98 * sc, y_feet - 418 * sc), (cx + 98 * sc, y_feet - 418 * sc),
            (cx + 102 * sc, y_feet - 372 * sc), (cx - 102 * sc, y_feet - 372 * sc)], GOLD, ol=8)
    p.circle(cx, y_feet - 395 * sc, 20 * sc, SILVER, ol=5)

    # Arms & optional bamboo war club
    sh_y = y_feet - 498 * sc
    if pose == 'fight':
        p.line([(cx - 88 * sc, sh_y), (cx - 155 * sc, sh_y + 42 * sc)], int(42 * sc), SKIN)
        p.line([(cx + 88 * sc, sh_y), (cx + 175 * sc, sh_y - 65 * sc)], int(42 * sc), SKIN)
        p.circle(cx - 162 * sc, sh_y + 46 * sc, 24 * sc, SKIN, ol=7)
        p.circle(cx + 182 * sc, sh_y - 72 * sc, 24 * sc, SKIN, ol=7)
        if club:
            draw_bamboo_club(p, cx + 150 * sc, sh_y - 10 * sc, cx + 295 * sc, sh_y - 265 * sc, scale=sc)
    elif pose == 'hurt':
        # Hand gently shielding her injured eye!
        p.line([(cx - 88 * sc, sh_y), (cx - 125 * sc, sh_y + 92 * sc)], int(42 * sc), SKIN)
        p.line([(cx + 88 * sc, sh_y), (cx + 58 * sc, head_y + 38 * sc)], int(42 * sc), SKIN)
        p.circle(cx - 130 * sc, sh_y + 98 * sc, 24 * sc, SKIN, ol=7)
    elif pose == 'defiant':
        p.line([(cx - 88 * sc, sh_y), (cx - 155 * sc, sh_y + 45 * sc)], int(42 * sc), SKIN)
        p.line([(cx + 88 * sc, sh_y), (cx + 175 * sc, sh_y - 15 * sc)], int(42 * sc), SKIN)
        p.circle(cx - 162 * sc, sh_y + 50 * sc, 24 * sc, SKIN, ol=7)
        p.circle(cx + 185 * sc, sh_y - 18 * sc, 26 * sc, SKIN, ol=7)
    else:
        p.line([(cx - 88 * sc, sh_y), (cx - 150 * sc, sh_y + 62 * sc)], int(42 * sc), SKIN)
        p.line([(cx + 88 * sc, sh_y), (cx + 150 * sc, sh_y + 62 * sc)], int(42 * sc), SKIN)
        p.circle(cx - 156 * sc, sh_y + 68 * sc, 24 * sc, SKIN, ol=7)
        p.circle(cx + 156 * sc, sh_y + 68 * sc, 24 * sc, SKIN, ol=7)

    # --- LAYER 3 (FRONT): Clean Face Circle, Top Hairline & Silver Crescent Diadem ---
    p.circle(cx, head_y, 88 * sc, SKIN, ol=11)
    p.poly([(cx - 84 * sc, head_y - 26 * sc), (cx - 70 * sc, head_y - 84 * sc),
            (cx + 70 * sc, head_y - 84 * sc), (cx + 84 * sc, head_y - 26 * sc),
            (cx, head_y - 54 * sc)], HAIR, ol=0)
    # Iconic glowing silver crescent moon crown perched cleanly on forehead!
    p.circle(cx, head_y - 118 * sc, 54 * sc, SILVER, ol=8)
    p.circle(cx, head_y - 138 * sc, 42 * sc, INDIGO_D, ol=0)
    p.line([(cx - 78 * sc, head_y - 72 * sc), (cx + 78 * sc, head_y - 72 * sc)], int(12 * sc), GOLD, ol=4)

    # Eyes (VISUAL CONTINUITY: two glowing eyes pre-war vs ONE luminous eye + crescent scar post-war!)
    exL, exR, ey = cx - 30 * sc, cx + 30 * sc, head_y - 2 * sc
    if expr == 'fierce':
        p.line([(exL - 18 * sc, ey - 20 * sc), (exL + 16 * sc, ey - 8 * sc)], int(8 * sc), INK, ol=0)
        p.line([(exR + 18 * sc, ey - 20 * sc), (exR - 16 * sc, ey - 8 * sc)], int(8 * sc), INK, ol=0)
    # Left eye (always luminous silver-blue!)
    p.glow_circle(exL, ey + 2 * sc, 28 * sc, (162, 220, 255, 175), blur=14)
    p.circle(exL, ey + 2 * sc, 13 * sc, WHITE, ol=4)
    p.circle(exL, ey + 2 * sc, 6 * sc, MOON_D, ol=0)

    if one_eye:
        # Right eye permanently closed & dimmed with gentle diagonal crescent scar!
        p.line([(exR - 16 * sc, ey - 18 * sc), (exR + 18 * sc, ey + 24 * sc)], int(7 * sc), SCAR_COL, ol=0)
        p.arc((exR - 16 * sc, ey - 6 * sc, exR + 16 * sc, ey + 14 * sc), 15, 165, w=int(8 * sc), fill=INK)
    else:
        p.glow_circle(exR, ey + 2 * sc, 28 * sc, (162, 220, 255, 175), blur=14)
        p.circle(exR, ey + 2 * sc, 13 * sc, WHITE, ol=4)
        p.circle(exR, ey + 2 * sc, 6 * sc, MOON_D, ol=0)

    if expr == 'pain':
        p.arc((cx - 18 * sc, head_y + 34 * sc, cx + 18 * sc, head_y + 56 * sc), 195, 345, w=int(8 * sc), fill=INK)
    elif expr == 'fierce':
        p.line([(cx - 18 * sc, head_y + 38 * sc), (cx + 18 * sc, head_y + 38 * sc)], int(8 * sc), INK, ol=0)
    else:
        p.arc((cx - 20 * sc, head_y + 20 * sc, cx + 20 * sc, head_y + 46 * sc), 15, 165, w=int(8 * sc), fill=INK)


def draw_apolaki(p, cx, y_feet, scale=1.0, pose='regal', expr='proud', halo=True, club=False):
    """Apolaki — Tagalog God of the Sun & War in crimson-gold warrior attire & spiked solar crown.
    STRICT BACK-TO-FRONT LAYERING: halo, crimson war cape, body, arms, head/face, solar crown!
    """
    sc = scale
    head_y = y_feet - 620 * sc
    if halo:
        draw_solar_halo(p, cx, head_y + 70 * sc, r=230 * sc)

    # --- LAYER 1 (BACK): Flowing crimson-gold warrior cape behind shoulders ---
    p.poly([
        (cx - 108 * sc, y_feet - 515 * sc),
        (cx + 108 * sc, y_feet - 515 * sc),
        (cx + 215 * sc, y_feet - 80 * sc),
        (cx - 215 * sc, y_feet - 80 * sc),
    ], CRIM_D, ol=10)

    # --- LAYER 2 (MID): Warrior legs, golden-trimmed crimson bahag/tunic & solar chestplate ---
    p.poly([(cx - 72 * sc, y_feet - 360 * sc), (cx - 14 * sc, y_feet - 360 * sc),
            (cx - 24 * sc, y_feet - 20 * sc), (cx - 76 * sc, y_feet - 20 * sc)], SKIN_D, ol=10)
    p.poly([(cx + 14 * sc, y_feet - 360 * sc), (cx + 72 * sc, y_feet - 360 * sc),
            (cx + 76 * sc, y_feet - 20 * sc), (cx + 24 * sc, y_feet - 20 * sc)], SKIN_D, ol=10)
    # Crimson warrior wrap & golden sun loincloth panel
    p.poly([(cx - 98 * sc, y_feet - 418 * sc), (cx + 98 * sc, y_feet - 418 * sc),
            (cx + 112 * sc, y_feet - 220 * sc), (cx - 112 * sc, y_feet - 220 * sc)], CRIMSON, ol=11)
    p.poly([(cx - 44 * sc, y_feet - 395 * sc), (cx + 44 * sc, y_feet - 395 * sc),
            (cx + 34 * sc, y_feet - 140 * sc), (cx - 34 * sc, y_feet - 140 * sc)], GOLD, ol=9)

    # Broad muscular chest & golden solar breastplate
    p.poly([
        (cx - 108 * sc, y_feet - 532 * sc),
        (cx + 108 * sc, y_feet - 532 * sc),
        (cx + 98 * sc,  y_feet - 392 * sc),
        (cx - 98 * sc,  y_feet - 392 * sc),
    ], SKIN, ol=11)
    p.circle(cx, y_feet - 468 * sc, 48 * sc, GOLD, ol=8)
    p.circle(cx, y_feet - 468 * sc, 24 * sc, SUN_ORG, ol=4)

    sh_y = y_feet - 500 * sc
    if pose == 'swing':
        # Fierce overhead swing with heavy bamboo club!
        p.line([(cx - 96 * sc, sh_y), (cx - 165 * sc, sh_y - 95 * sc)], int(46 * sc), SKIN)
        p.line([(cx + 96 * sc, sh_y), (cx + 155 * sc, sh_y - 95 * sc)], int(46 * sc), SKIN)
        if club:
            draw_bamboo_club(p, cx - 185 * sc, sh_y - 115 * sc, cx + 265 * sc, sh_y - 185 * sc, scale=sc * 1.1)
        p.circle(cx - 170 * sc, sh_y - 102 * sc, 26 * sc, SKIN, ol=7)
        p.circle(cx + 162 * sc, sh_y - 102 * sc, 26 * sc, SKIN, ol=7)
    elif pose == 'horror':
        # Frozen in horror, hands pulling back in shock!
        p.line([(cx - 96 * sc, sh_y), (cx - 172 * sc, sh_y - 25 * sc)], int(46 * sc), SKIN)
        p.line([(cx + 96 * sc, sh_y), (cx + 172 * sc, sh_y - 25 * sc)], int(46 * sc), SKIN)
        p.circle(cx - 182 * sc, sh_y - 30 * sc, 26 * sc, SKIN, ol=7)
        p.circle(cx + 182 * sc, sh_y - 30 * sc, 26 * sc, SKIN, ol=7)
    elif pose == 'ashamed':
        p.line([(cx - 96 * sc, sh_y), (cx - 32 * sc, sh_y + 88 * sc)], int(46 * sc), SKIN)
        p.line([(cx + 96 * sc, sh_y), (cx + 32 * sc, sh_y + 88 * sc)], int(46 * sc), SKIN)
        p.ellipse((cx - 36 * sc, sh_y + 52 * sc, cx + 36 * sc, sh_y + 112 * sc), SKIN, ol=8)
    else:
        p.line([(cx - 96 * sc, sh_y), (cx - 158 * sc, sh_y + 55 * sc)], int(46 * sc), SKIN)
        p.line([(cx + 96 * sc, sh_y), (cx + 158 * sc, sh_y + 32 * sc)], int(46 * sc), SKIN)
        p.circle(cx - 165 * sc, sh_y + 62 * sc, 26 * sc, SKIN, ol=7)
        p.circle(cx + 165 * sc, sh_y + 36 * sc, 26 * sc, SKIN, ol=7)
        if club:
            draw_bamboo_club(p, cx + 165 * sc, sh_y + 135 * sc, cx + 195 * sc, sh_y - 195 * sc, scale=sc)

    # --- LAYER 3 (FRONT): Clean Face Circle, Top Hairline & Spiked Solar Crown ---
    p.circle(cx, head_y, 88 * sc, SKIN, ol=11)
    p.poly([(cx - 84 * sc, head_y - 26 * sc), (cx - 72 * sc, head_y - 84 * sc),
            (cx + 72 * sc, head_y - 84 * sc), (cx + 84 * sc, head_y - 26 * sc),
            (cx, head_y - 52 * sc)], HAIR, ol=0)
    # Blazing spiked golden sun-ray crown sitting cleanly atop forehead!
    p.poly([
        (cx - 82 * sc, head_y - 68 * sc),
        (cx - 102 * sc, head_y - 148 * sc),
        (cx - 48 * sc, head_y - 108 * sc),
        (cx - 28 * sc, head_y - 196 * sc),
        (cx,           head_y - 238 * sc),
        (cx + 28 * sc, head_y - 196 * sc),
        (cx + 48 * sc, head_y - 108 * sc),
        (cx + 102 * sc, head_y - 148 * sc),
        (cx + 82 * sc, head_y - 68 * sc),
    ], GOLD, ol=9)
    p.circle(cx, head_y - 104 * sc, 18 * sc, CRIMSON, ol=4)

    exL, exR, ey = cx - 30 * sc, cx + 30 * sc, head_y - 2 * sc
    if expr == 'fierce':
        p.line([(exL - 18 * sc, ey - 22 * sc), (exL + 16 * sc, ey - 8 * sc)], int(9 * sc), INK, ol=0)
        p.line([(exR + 18 * sc, ey - 22 * sc), (exR - 16 * sc, ey - 8 * sc)], int(9 * sc), INK, ol=0)
        p.circle(exL, ey + 4 * sc, 13 * sc, GOLD_L, ol=4)
        p.circle(exR, ey + 4 * sc, 13 * sc, GOLD_L, ol=4)
        p.circle(exL, ey + 4 * sc, 5 * sc, INK, ol=0)
        p.circle(exR, ey + 4 * sc, 5 * sc, INK, ol=0)
        p.line([(cx - 20 * sc, head_y + 38 * sc), (cx + 20 * sc, head_y + 38 * sc)], int(8 * sc), INK, ol=0)
    elif expr == 'horror':
        p.circle(exL, ey, 20 * sc, WHITE, ol=6)
        p.circle(exR, ey, 20 * sc, WHITE, ol=6)
        p.circle(exL, ey, 7 * sc, INK, ol=0)
        p.circle(exR, ey, 7 * sc, INK, ol=0)
        p.ellipse((cx - 22 * sc, head_y + 24 * sc, cx + 22 * sc, head_y + 58 * sc), CRIM_D, ol=6)
    elif expr == 'ashamed':
        p.line([(exL - 16 * sc, ey - 6 * sc), (exL + 14 * sc, ey - 18 * sc)], int(8 * sc), INK, ol=0)
        p.line([(exR + 16 * sc, ey - 6 * sc), (exR - 14 * sc, ey - 18 * sc)], int(8 * sc), INK, ol=0)
        p.circle(exL, ey + 6 * sc, 10 * sc, INK, ol=0)
        p.circle(exR, ey + 6 * sc, 10 * sc, INK, ol=0)
        p.arc((cx - 18 * sc, head_y + 34 * sc, cx + 18 * sc, head_y + 56 * sc), 195, 345, w=int(8 * sc), fill=INK)
    else:
        p.circle(exL, ey + 2 * sc, 12 * sc, GOLD_L, ol=4)
        p.circle(exR, ey + 2 * sc, 12 * sc, GOLD_L, ol=4)
        p.circle(exL, ey + 2 * sc, 5 * sc, INK, ol=0)
        p.circle(exR, ey + 2 * sc, 5 * sc, INK, ol=0)
        p.arc((cx - 20 * sc, head_y + 20 * sc, cx + 20 * sc, head_y + 46 * sc), 15, 165, w=int(8 * sc), fill=INK)


# ==============================================================================
# BUILD ALL 22 SPRITES
# ==============================================================================
def make_soft_moon_orb():
    p = Pen()
    draw_lunar_halo(p, 400, 620, r=250)
    p.circle(400, 620, 175, WHITE, ol=11)
    p.circle(345, 575, 36, SILVER, ol=0)
    p.circle(455, 665, 28, SILVER, ol=0)
    for sx, sy in [(155, 380), (645, 380), (195, 865), (605, 865)]:
        draw_sparkle(p, sx, sy, 30, WHITE)
    p.save('soft_moon_orb')


def make_blazing_sun_orb():
    p = Pen()
    draw_solar_halo(p, 400, 620, r=255)
    p.circle(400, 620, 180, GOLD_L, ol=11)
    p.circle(400, 620, 140, WHITE, ol=0)
    p.save('blazing_sun_orb')


def make_mayari_one_eye_closeup():
    """Dramatic close-up portrait of Mayari's face: one luminous silver eye & one scarred darkened eye."""
    p = Pen()
    draw_lunar_halo(p, 400, 560, r=265)
    # Flowing midnight hair behind head
    p.poly([(175, 420), (625, 420), (685, 1085), (115, 1085)], HAIR, ol=12)
    p.circle(400, 595, 195, SKIN, ol=13)
    p.poly([(215, 530), (245, 405), (555, 405), (585, 530), (400, 465)], HAIR, ol=0)
    # Crescent silver diadem atop forehead
    p.circle(400, 345, 95, SILVER, ol=10)
    p.circle(400, 310, 74, INDIGO_D, ol=0)
    # Left glowing luminous silver moon eye!
    p.glow_circle(325, 595, 78, (162, 224, 255, 190), blur=26)
    p.circle(325, 595, 36, WHITE, ol=8)
    p.circle(325, 595, 18, MOON_D, ol=0)
    draw_sparkle(p, 310, 578, 16, WHITE)
    # Right closed/dimmed eye with gentle crescent battle scar!
    p.line([(442, 548), (512, 650)], 14, SCAR_COL, ol=0)
    p.arc((436, 582, 514, 625), 15, 165, w=14, fill=INK)
    # Gentle dignified mouth
    p.arc((355, 675, 445, 725), 15, 165, w=12, fill=INK)
    p.save('mayari_one_eye_closeup')


def make_mayari_reveal():
    p = Pen()
    draw_mayari(p, 400, 1085, scale=1.08, one_eye=True, pose='serene', expr='serene', halo=True)
    for sx, sy in [(150, 360), (650, 360), (145, 690), (655, 690)]:
        draw_sparkle(p, sx, sy, 30, WHITE)
    p.save('mayari_reveal')


def make_mayari_equality_scales():
    p = Pen()
    draw_mayari(p, 400, 1085, scale=1.06, one_eye=True, pose='serene', expr='serene', halo=True)
    # Golden balance beam of equality floating softly behind crown
    p.line([(165, 290), (635, 290)], 12, GOLD, ol=4)
    p.circle(165, 355, 42, GOLD_L, ol=6)
    p.circle(635, 355, 42, SILVER, ol=6)
    p.save('mayari_equality_scales')


def make_mayari_two_eyes_young():
    """Pre-war Mayari with BOTH glowing silver eyes intact!"""
    p = Pen()
    draw_mayari(p, 400, 1085, scale=1.06, one_eye=False, pose='serene', expr='serene', halo=True)
    p.save('mayari_two_eyes_young')


def make_apolaki_sun_reveal():
    p = Pen()
    draw_apolaki(p, 400, 1085, scale=1.08, pose='regal', expr='proud', halo=True, club=False)
    p.save('apolaki_sun_reveal')


def make_bathala_empty_throne():
    """Majestic heavenly golden throne left empty as Bathala's starlight ascends."""
    p = Pen()
    p.glow_circle(400, 560, 310, (255, 218, 124, 155), blur=62)
    p.poly([(195, 360), (605, 360), (575, 865), (225, 865)], GOLD, ol=11)
    p.poly([(245, 415), (555, 415), (535, 825), (265, 825)], INDIGO, ol=8)
    p.poly([(165, 815), (635, 815), (655, 925), (145, 925)], GOLD_D, ol=10)
    p.poly([(190, 925), (250, 925), (240, 1075), (180, 1075)], GOLD_D, ol=9)
    p.poly([(550, 925), (610, 925), (620, 1075), (560, 1075)], GOLD_D, ol=9)
    # Floating fading spirit crown above empty throne
    p.poly([(315, 295), (345, 195), (400, 255), (455, 195), (485, 295)], GOLD_L, ol=8)
    for sx, sy in [(185, 310), (615, 310), (400, 145)]:
        draw_sparkle(p, sx, sy, 28, GOLD_L)
    p.save('bathala_empty_throne')


def make_apolaki_demand():
    p = Pen()
    draw_apolaki(p, 400, 1085, scale=1.08, pose='regal', expr='fierce', halo=True, club=True)
    p.save('apolaki_demand')


def make_mayari_refuse_equal():
    """Pre-war Mayari (two glowing eyes) standing fiercely for equal power!"""
    p = Pen()
    draw_mayari(p, 400, 1085, scale=1.08, one_eye=False, pose='defiant', expr='fierce', halo=True)
    p.save('mayari_refuse_equal')


def make_mayari_bamboo_fight():
    p = Pen()
    draw_mayari(p, 355, 1085, scale=1.06, one_eye=False, pose='fight', expr='fierce', halo=True, club=True)
    p.save('mayari_bamboo_fight')


def make_apolaki_bamboo_swing():
    p = Pen()
    draw_apolaki(p, 400, 1085, scale=1.08, pose='swing', expr='fierce', halo=True, club=True)
    p.save('apolaki_bamboo_swing')


def make_heaven_clash_sparks():
    """Explosive golden-solar vs silver-lunar shockwave clash between crossed bamboo clubs!"""
    p = Pen()
    p.glow_circle(400, 620, 320, (255, 210, 104, 175), blur=62)
    draw_bamboo_club(p, 145, 920, 655, 330, scale=1.45)
    draw_bamboo_club(p, 655, 920, 145, 330, scale=1.45)
    p.glow_circle(400, 625, 165, (255, 250, 224, 210), blur=36)
    draw_sparkle(p, 400, 625, 125, WHITE)
    for sx, sy in [(210, 420), (590, 420), (210, 820), (590, 820)]:
        draw_sparkle(p, sx, sy, 36, GOLD_L)
    p.save('heaven_clash_sparks')


def make_blinding_blow_impact():
    """Dramatic tragic flash where the bamboo blow strikes — pure stylized golden-silver impact burst (non-gory)."""
    p = Pen()
    p.glow_circle(400, 560, 330, (255, 198, 92, 185), blur=64)
    for i in range(12):
        a = i * 2 * math.pi / 12
        p.line([(400 + math.cos(a) * 65, 560 + math.sin(a) * 65),
                (400 + math.cos(a) * 290, 560 + math.sin(a) * 290)], 16, GOLD_L if i % 2 == 0 else SILVER, ol=4)
    draw_sparkle(p, 400, 560, 145, WHITE)
    p.save('blinding_blow_impact')


def make_mayari_eye_darkened():
    p = Pen()
    draw_mayari(p, 400, 1085, scale=1.08, one_eye=True, pose='hurt', expr='pain', halo=False)
    p.save('mayari_eye_darkened')


def make_apolaki_horror_freeze():
    p = Pen()
    draw_apolaki(p, 400, 1085, scale=1.08, pose='horror', expr='horror', halo=False, club=False)
    p.save('apolaki_horror_freeze')


def make_apolaki_ashamed_regret():
    p = Pen()
    draw_apolaki(p, 400, 1085, scale=1.08, pose='ashamed', expr='ashamed', halo=False, club=False)
    p.save('apolaki_ashamed_regret')


def make_apolaki_day_reign():
    p = Pen()
    draw_apolaki(p, 400, 1085, scale=1.08, pose='regal', expr='proud', halo=True, club=False)
    for sx, sy in [(155, 360), (645, 360), (400, 185)]:
        draw_sparkle(p, sx, sy, 30, GOLD_L)
    p.save('apolaki_day_reign')


def make_mayari_night_reign():
    p = Pen()
    draw_mayari(p, 400, 1085, scale=1.08, one_eye=True, pose='serene', expr='serene', halo=True)
    for sx, sy in [(155, 340), (645, 340), (195, 680), (605, 680)]:
        draw_sparkle(p, sx, sy, 30, WHITE)
    p.save('mayari_night_reign')


def make_sun_moon_harmony():
    """Side-by-side balanced blazing golden sun & gentle silver crescent moon in cosmic harmony."""
    p = Pen()
    p.glow_circle(245, 610, 200, (255, 198, 72, 165), blur=52)
    p.glow_circle(555, 610, 200, (162, 212, 255, 165), blur=52)
    # Left blazing sun
    p.circle(245, 610, 130, GOLD, ol=10)
    p.circle(245, 610, 92, GOLD_L, ol=0)
    # Right gentle silver crescent moon
    p.circle(555, 610, 128, SILVER, ol=10)
    p.circle(598, 580, 96, INDIGO_D, ol=0)
    for sx, sy in [(400, 395), (400, 825), (165, 420), (635, 795)]:
        draw_sparkle(p, sx, sy, 28, WHITE)
    p.save('sun_moon_harmony')


def make_dropped_bamboo_clubs():
    """Two abandoned bamboo clubs lying peacefully crossed on the ground as battle ends."""
    p = Pen()
    p.glow_circle(400, 880, 260, (186, 174, 218, 120), blur=54)
    draw_bamboo_club(p, 155, 960, 645, 790, scale=1.25)
    draw_bamboo_club(p, 175, 790, 635, 970, scale=1.25)
    p.save('dropped_bamboo_clubs')


def make_mayari_scar_light_finale():
    """Heartwarming finale: serene one-eyed Mayari cradling a radiant silver-gold crescent orb lighting the dark!"""
    p = Pen()
    draw_mayari(p, 400, 1085, scale=1.08, one_eye=True, pose='serene', expr='serene', halo=True)
    p.glow_circle(400, 740, 145, (214, 238, 255, 175), blur=40)
    draw_sparkle(p, 400, 740, 56, WHITE)
    for sx, sy in [(155, 360), (645, 360), (205, 845), (595, 845)]:
        draw_sparkle(p, sx, sy, 28, GOLD_L)
    p.save('mayari_scar_light_finale')


if __name__ == '__main__':
    print('Drawing 22 Mayari & Apolaki 2D cut-out sprites ->', OUT)
    make_soft_moon_orb()
    make_blazing_sun_orb()
    make_mayari_one_eye_closeup()
    make_mayari_reveal()
    make_mayari_equality_scales()
    make_mayari_two_eyes_young()
    make_apolaki_sun_reveal()
    make_bathala_empty_throne()
    make_apolaki_demand()
    make_mayari_refuse_equal()
    make_mayari_bamboo_fight()
    make_apolaki_bamboo_swing()
    make_heaven_clash_sparks()
    make_blinding_blow_impact()
    make_mayari_eye_darkened()
    make_apolaki_horror_freeze()
    make_apolaki_ashamed_regret()
    make_apolaki_day_reign()
    make_mayari_night_reign()
    make_sun_moon_harmony()
    make_dropped_bamboo_clubs()
    make_mayari_scar_light_finale()
    print('DONE: 22 sprites saved in', OUT)
