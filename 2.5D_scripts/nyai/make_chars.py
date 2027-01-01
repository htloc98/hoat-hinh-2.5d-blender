"""Draw all 22 hand-crafted 2D cut-out sprites (transparent PNGs) for Nyai Roro Kidul — Queen of the Southern Sea.
Indonesian / Javanese folklore illustrated style with STRICT back-to-front anatomical layering:
all hair buns (konde), flowing back hair, silk selendang capes & back crown wings are drawn BEFORE
the torso & head/face circle so nothing EVER overlaps cheeks or facial features.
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

INK        = (18, 16, 26, 255)
SKIN       = (236, 190, 152, 255)
SKIN_D     = (196, 146, 112, 255)
SKIN_PALE  = (244, 212, 192, 255)
HAIR       = (22, 18, 28, 255)
WHITE      = (250, 252, 250, 255)
CREAM      = (240, 232, 206, 255)
GOLD       = (250, 200, 64, 255)
GOLD_D     = (192, 138, 26, 255)
GOLD_L     = (255, 240, 162, 255)
EMERALD    = (24, 158, 114, 255)
EMER_D     = (12, 102, 74, 255)
EMER_L     = (98, 234, 182, 255)
JADE_GLOW  = (62, 214, 166, 255)
SEA_DARK   = (14, 72, 78, 255)
FOAM       = (232, 254, 250, 245)
CRIMSON    = (204, 42, 48, 255)
CRIM_D     = (136, 22, 28, 255)
BATIK_BR   = (118, 68, 36, 255)
BATIK_D    = (68, 38, 18, 255)
INDIGO     = (44, 68, 118, 255)
INDIGO_D   = (24, 40, 78, 255)
SLATE      = (88, 96, 112, 255)
BRIGHT_G   = (42, 196, 98, 255)
PURPLE     = (112, 68, 146, 255)
BLUSH      = (242, 142, 146, 145)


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
def draw_sparkle(p, cx, cy, r=28, col=EMER_L):
    pts = [
        (cx, cy - r), (cx + r * 0.28, cy - r * 0.28),
        (cx + r, cy), (cx + r * 0.28, cy + r * 0.28),
        (cx, cy + r), (cx - r * 0.28, cy + r * 0.28),
        (cx - r, cy), (cx - r * 0.28, cy - r * 0.28),
    ]
    p.poly(pts, col, ol=4)


def draw_emerald_halo(p, cx, cy, r=235, col=(72, 232, 176, 170)):
    p.glow_circle(cx, cy, r * 1.45, col, blur=56)
    for i in range(16):
        ang = i * 2 * math.pi / 16
        x0, y0 = cx + math.cos(ang) * r * 0.80, cy + math.sin(ang) * r * 0.80
        x1, y1 = cx + math.cos(ang) * r * 1.18, cy + math.sin(ang) * r * 1.18
        p.line([(x0, y0), (x1, y1)], 6, GOLD_L, ol=0)
    p.arc((cx - r, cy - r, cx + r, cy + r), 0, 360, w=12, fill=GOLD)
    p.arc((cx - r * 0.84, cy - r * 0.84, cx + r * 0.84, cy + r * 0.84), 0, 360, w=6, fill=EMER_L)


def draw_nyai_queen(p, cx, y_feet, scale=1.0, pose='regal', expr='regal', halo=True, cursed=False):
    """Nyai Roro Kidul — Queen of the Southern Sea in flowing emerald green Javanese silk & golden siger crown.
    STRICT BACK-TO-FRONT LAYERING: back hair, silk selendang cape, torso, head/face, then top crown!
    """
    sc = scale
    head_y = y_feet - 620 * sc
    if halo and not cursed:
        draw_emerald_halo(p, cx, head_y + 70 * sc, r=235 * sc, col=(72, 232, 176, 165))

    # --- LAYER 1 (BACK): Flowing dark hair & billowing emerald silk selendang shawl behind body ---
    p.poly([
        (cx - 115 * sc, head_y - 25 * sc),
        (cx + 115 * sc, head_y - 25 * sc),
        (cx + 148 * sc, y_feet - 280 * sc),
        (cx - 148 * sc, y_feet - 280 * sc),
    ], HAIR, ol=10)
    if not cursed:
        # Billowing emerald silk selendang ribbons floating gracefully behind her!
        p.poly([
            (cx - 105 * sc, y_feet - 510 * sc),
            (cx - 265 * sc, y_feet - 420 * sc),
            (cx - 235 * sc, y_feet - 140 * sc),
            (cx - 95 * sc,  y_feet - 260 * sc),
        ], EMER_L, ol=9)
        p.poly([
            (cx + 105 * sc, y_feet - 510 * sc),
            (cx + 265 * sc, y_feet - 420 * sc),
            (cx + 235 * sc, y_feet - 140 * sc),
            (cx + 95 * sc,  y_feet - 260 * sc),
        ], EMER_L, ol=9)

    # --- LAYER 2 (MID): Flowing emerald Javanese skirt & kebaya bodice ---
    gown_c = SLATE if cursed else EMERALD
    gown_d = INDIGO_D if cursed else EMER_D
    p.poly([
        (cx - 88 * sc, y_feet - 418 * sc),
        (cx + 88 * sc, y_feet - 418 * sc),
        (cx + 145 * sc, y_feet - 18 * sc),
        (cx - 145 * sc, y_feet - 18 * sc),
    ], gown_c, ol=11)
    # Ornate gold Javanese batik hem & vertical fold
    if not cursed:
        p.poly([(cx - 134 * sc, y_feet - 118 * sc), (cx + 134 * sc, y_feet - 118 * sc),
                (cx + 145 * sc, y_feet - 18 * sc), (cx - 145 * sc, y_feet - 18 * sc)], GOLD, ol=9)
        p.line([(cx, y_feet - 410 * sc), (cx, y_feet - 120 * sc)], int(16 * sc), GOLD, ol=4)

    # Upper kebaya bodice & golden sash belt
    p.poly([
        (cx - 96 * sc, y_feet - 525 * sc),
        (cx + 96 * sc, y_feet - 525 * sc),
        (cx + 102 * sc, y_feet - 388 * sc),
        (cx - 102 * sc, y_feet - 388 * sc),
    ], gown_d if cursed else EMERALD, ol=11)
    if not cursed:
        p.poly([(cx - 98 * sc, y_feet - 418 * sc), (cx + 98 * sc, y_feet - 418 * sc),
                (cx + 102 * sc, y_feet - 372 * sc), (cx - 102 * sc, y_feet - 372 * sc)], GOLD, ol=8)
        p.circle(cx, y_feet - 395 * sc, 20 * sc, EMER_L, ol=5)
        # Golden Javanese collar necklace (kalung)
        p.arc((cx - 64 * sc, y_feet - 555 * sc, cx + 64 * sc, y_feet - 462 * sc), 15, 165, w=int(18 * sc), fill=GOLD)

    # Arms & Poses
    sh_y = y_feet - 498 * sc
    if pose == 'command':
        # Both arms raised commanding emerald waves & lightning!
        p.line([(cx - 88 * sc, sh_y), (cx - 195 * sc, sh_y - 95 * sc)], int(42 * sc), gown_c)
        p.line([(cx + 88 * sc, sh_y), (cx + 195 * sc, sh_y - 95 * sc)], int(42 * sc), gown_c)
        p.glow_circle(cx - 205 * sc, sh_y - 108 * sc, 72 * sc, (88, 246, 198, 175), blur=24)
        p.glow_circle(cx + 205 * sc, sh_y - 108 * sc, 72 * sc, (88, 246, 198, 175), blur=24)
        p.circle(cx - 205 * sc, sh_y - 108 * sc, 26 * sc, SKIN_PALE, ol=7)
        p.circle(cx + 205 * sc, sh_y - 108 * sc, 26 * sc, SKIN_PALE, ol=7)
    elif pose == 'beckon':
        p.line([(cx - 88 * sc, sh_y), (cx - 125 * sc, sh_y + 82 * sc)], int(42 * sc), gown_c)
        p.line([(cx + 88 * sc, sh_y), (cx + 195 * sc, sh_y - 25 * sc)], int(42 * sc), gown_c)
        p.glow_circle(cx + 208 * sc, sh_y - 30 * sc, 65 * sc, (88, 246, 198, 155), blur=22)
        p.circle(cx + 208 * sc, sh_y - 30 * sc, 26 * sc, SKIN_PALE, ol=7)
    elif pose == 'leap':
        p.line([(cx - 88 * sc, sh_y), (cx - 165 * sc, sh_y - 68 * sc)], int(42 * sc), gown_c)
        p.line([(cx + 88 * sc, sh_y), (cx + 165 * sc, sh_y - 68 * sc)], int(42 * sc), gown_c)
        p.circle(cx - 172 * sc, sh_y - 76 * sc, 24 * sc, SKIN_PALE, ol=7)
        p.circle(cx + 172 * sc, sh_y - 76 * sc, 24 * sc, SKIN_PALE, ol=7)
    elif pose == 'sad':
        p.line([(cx - 88 * sc, sh_y), (cx - 42 * sc, sh_y + 88 * sc)], int(42 * sc), gown_c)
        p.line([(cx + 88 * sc, sh_y), (cx + 42 * sc, sh_y + 88 * sc)], int(42 * sc), gown_c)
        p.circle(cx - 40 * sc, sh_y + 92 * sc, 24 * sc, SKIN_PALE, ol=7)
        p.circle(cx + 40 * sc, sh_y + 92 * sc, 24 * sc, SKIN_PALE, ol=7)
    else:
        p.line([(cx - 88 * sc, sh_y), (cx - 155 * sc, sh_y + 52 * sc)], int(42 * sc), gown_c)
        p.line([(cx + 88 * sc, sh_y), (cx + 155 * sc, sh_y + 52 * sc)], int(42 * sc), gown_c)
        p.circle(cx - 162 * sc, sh_y + 58 * sc, 25 * sc, SKIN_PALE, ol=7)
        p.circle(cx + 162 * sc, sh_y + 58 * sc, 25 * sc, SKIN_PALE, ol=7)

    # --- LAYER 3 (FRONT): Clean Face Circle, Top Hairline & Golden Javanese Crown ---
    p.circle(cx, head_y, 88 * sc, SKIN_PALE, ol=11)
    # Clean top hairline ONLY (strictly above eyebrows, never touching cheeks!)
    p.poly([(cx - 84 * sc, head_y - 26 * sc), (cx - 70 * sc, head_y - 84 * sc),
            (cx + 70 * sc, head_y - 84 * sc), (cx + 84 * sc, head_y - 26 * sc),
            (cx, head_y - 54 * sc)], HAIR, ol=0)

    if not cursed:
        # Iconic ornate golden Javanese Siger / Makuta ocean queen crown sitting cleanly atop forehead!
        p.poly([
            (cx - 86 * sc, head_y - 68 * sc),
            (cx - 108 * sc, head_y - 128 * sc),
            (cx - 52 * sc, head_y - 110 * sc),
            (cx - 32 * sc, head_y - 188 * sc),
            (cx,           head_y - 242 * sc),
            (cx + 32 * sc, head_y - 188 * sc),
            (cx + 52 * sc, head_y - 110 * sc),
            (cx + 108 * sc, head_y - 128 * sc),
            (cx + 86 * sc, head_y - 68 * sc),
        ], GOLD, ol=9)
        p.circle(cx, head_y - 112 * sc, 20 * sc, EMER_L, ol=5)

    exL, exR, ey = cx - 30 * sc, cx + 30 * sc, head_y - 2 * sc
    if expr == 'fierce':
        p.line([(exL - 18 * sc, ey - 20 * sc), (exL + 16 * sc, ey - 8 * sc)], int(8 * sc), INK, ol=0)
        p.line([(exR + 18 * sc, ey - 20 * sc), (exR - 16 * sc, ey - 8 * sc)], int(8 * sc), INK, ol=0)
        p.glow_circle(exL, ey + 4 * sc, 24 * sc, (88, 255, 198, 175), blur=12)
        p.glow_circle(exR, ey + 4 * sc, 24 * sc, (88, 255, 198, 175), blur=12)
        p.circle(exL, ey + 4 * sc, 13 * sc, EMER_L, ol=4)
        p.circle(exR, ey + 4 * sc, 13 * sc, EMER_L, ol=4)
        p.circle(exL, ey + 4 * sc, 5 * sc, INK, ol=0)
        p.circle(exR, ey + 4 * sc, 5 * sc, INK, ol=0)
        p.line([(cx - 18 * sc, head_y + 38 * sc), (cx + 18 * sc, head_y + 38 * sc)], int(8 * sc), CRIM_D, ol=0)
    elif expr == 'sad':
        p.line([(exL - 16 * sc, ey - 6 * sc), (exL + 14 * sc, ey - 18 * sc)], int(7 * sc), INK, ol=0)
        p.line([(exR + 16 * sc, ey - 6 * sc), (exR - 14 * sc, ey - 18 * sc)], int(7 * sc), INK, ol=0)
        p.circle(exL, ey + 6 * sc, 10 * sc, INK, ol=0)
        p.circle(exR, ey + 6 * sc, 10 * sc, INK, ol=0)
        p.arc((cx - 18 * sc, head_y + 34 * sc, cx + 18 * sc, head_y + 56 * sc), 195, 345, w=int(7 * sc), fill=INK)
    else:
        # Serene mysterious glowing emerald eyes & confident subtle smile
        p.circle(exL, ey + 2 * sc, 12 * sc, EMERALD, ol=4)
        p.circle(exR, ey + 2 * sc, 12 * sc, EMERALD, ol=4)
        p.circle(exL, ey + 2 * sc, 5 * sc, INK, ol=0)
        p.circle(exR, ey + 2 * sc, 5 * sc, INK, ol=0)
        p.arc((cx - 20 * sc, head_y + 20 * sc, cx + 20 * sc, head_y + 46 * sc), 15, 165, w=int(8 * sc), fill=CRIM_D)


def draw_person(p, cx, y_feet, scale=1.0, gender='m', top_col=INDIGO, bot_col=BATIK_BR,
                expr='neutral', arms='down', hat=None, modern=False):
    """Indonesian local, Javanese king, or beach tourist with STRICT back-to-front anatomical layering!"""
    sc = scale
    head_y = y_feet - 615 * sc

    # --- LAYER 1 (BACK): Back hair / Javanese konde hair bun strictly BEHIND head circle! ---
    if gender == 'f':
        p.circle(cx - 86 * sc, head_y + 18 * sc, 34 * sc, HAIR, ol=8)  # konde bun tucked cleanly behind head!
        p.line([(cx - 122 * sc, head_y + 14 * sc), (cx - 50 * sc, head_y + 22 * sc)], int(9 * sc), GOLD, ol=3)

    # --- LAYER 2 (MID): Feet, trousers/batik sarong, shirt/beskap, arms ---
    p.ellipse((cx - 78 * sc, y_feet - 34 * sc, cx - 18 * sc, y_feet + 6 * sc), BATIK_D, ol=7)
    p.ellipse((cx + 18 * sc, y_feet - 34 * sc, cx + 78 * sc, y_feet + 6 * sc), BATIK_D, ol=7)

    if modern:
        p.poly([(cx - 72 * sc, y_feet - 340 * sc), (cx - 10 * sc, y_feet - 340 * sc),
                (cx - 20 * sc, y_feet - 28 * sc), (cx - 74 * sc, y_feet - 28 * sc)], CREAM, ol=10)
        p.poly([(cx + 10 * sc, y_feet - 340 * sc), (cx + 72 * sc, y_feet - 340 * sc),
                (cx + 74 * sc, y_feet - 28 * sc), (cx + 20 * sc, y_feet - 28 * sc)], CREAM, ol=10)
        p.poly([(cx - 96 * sc, y_feet - 525 * sc), (cx + 96 * sc, y_feet - 525 * sc),
                (cx + 90 * sc, y_feet - 315 * sc), (cx - 90 * sc, y_feet - 315 * sc)], top_col, ol=11)
    else:
        p.poly([
            (cx - 86 * sc, y_feet - 418 * sc),
            (cx + 86 * sc, y_feet - 418 * sc),
            (cx + 124 * sc, y_feet - 22 * sc),
            (cx - 124 * sc, y_feet - 22 * sc),
        ], bot_col, ol=11)
        # Batik gold horizontal trim
        p.line([(cx - 110 * sc, y_feet - 95 * sc), (cx + 110 * sc, y_feet - 95 * sc)], int(12 * sc), GOLD, ol=0)
        p.poly([
            (cx - 96 * sc, y_feet - 525 * sc),
            (cx + 96 * sc, y_feet - 525 * sc),
            (cx + 102 * sc, y_feet - 388 * sc),
            (cx - 102 * sc, y_feet - 388 * sc),
        ], top_col, ol=11)

    sh_y = y_feet - 498 * sc
    if arms == 'warn':
        p.line([(cx - 86 * sc, sh_y), (cx - 112 * sc, sh_y + 98 * sc)], int(42 * sc), top_col)
        p.line([(cx + 86 * sc, sh_y), (cx + 195 * sc, sh_y - 32 * sc)], int(42 * sc), top_col)
        p.circle(cx + 208 * sc, sh_y - 38 * sc, 30 * sc, SKIN, ol=8)
    elif arms == 'panic':
        p.line([(cx - 86 * sc, sh_y), (cx - 175 * sc, sh_y - 95 * sc)], int(42 * sc), top_col)
        p.line([(cx + 86 * sc, sh_y), (cx + 175 * sc, sh_y - 95 * sc)], int(42 * sc), top_col)
        p.circle(cx - 185 * sc, sh_y - 108 * sc, 26 * sc, SKIN, ol=8)
        p.circle(cx + 185 * sc, sh_y - 108 * sc, 26 * sc, SKIN, ol=8)
    elif arms == 'prayer':
        p.line([(cx - 86 * sc, sh_y), (cx - 26 * sc, sh_y + 80 * sc)], int(42 * sc), top_col)
        p.line([(cx + 86 * sc, sh_y), (cx + 26 * sc, sh_y + 80 * sc)], int(42 * sc), top_col)
        p.ellipse((cx - 32 * sc, sh_y + 44 * sc, cx + 32 * sc, sh_y + 104 * sc), SKIN, ol=7)
    elif arms == 'hold_shirt':
        # Holding green t-shirt aside / leaving it behind!
        p.line([(cx - 86 * sc, sh_y), (cx - 115 * sc, sh_y + 92 * sc)], int(42 * sc), top_col)
        p.line([(cx + 86 * sc, sh_y), (cx + 175 * sc, sh_y + 20 * sc)], int(42 * sc), top_col)
        p.circle(cx + 185 * sc, sh_y + 24 * sc, 25 * sc, SKIN, ol=7)
        # Dangling green t-shirt held in hand with red X!
        tx, ty = cx + 195 * sc, sh_y + 125 * sc
        p.poly([(tx - 65 * sc, ty - 75 * sc), (tx + 65 * sc, ty - 75 * sc),
                (tx + 95 * sc, ty - 25 * sc), (tx + 55 * sc, ty - 10 * sc),
                (tx + 55 * sc, ty + 85 * sc), (tx - 55 * sc, ty + 85 * sc),
                (tx - 55 * sc, ty - 10 * sc), (tx - 95 * sc, ty - 25 * sc)], BRIGHT_G, ol=8)
        p.line([(tx - 55 * sc, ty - 55 * sc), (tx + 55 * sc, ty + 65 * sc)], int(16 * sc), CRIMSON, ol=4)
        p.line([(tx + 55 * sc, ty - 55 * sc), (tx - 55 * sc, ty + 65 * sc)], int(16 * sc), CRIMSON, ol=4)
    else:
        p.line([(cx - 86 * sc, sh_y), (cx - 110 * sc, sh_y + 110 * sc)], int(42 * sc), top_col)
        p.line([(cx + 86 * sc, sh_y), (cx + 110 * sc, sh_y + 110 * sc)], int(42 * sc), top_col)
        p.circle(cx - 112 * sc, sh_y + 118 * sc, 24 * sc, SKIN, ol=7)
        p.circle(cx + 112 * sc, sh_y + 118 * sc, 24 * sc, SKIN, ol=7)

    # --- LAYER 3 (FRONT): Clean Head Circle, Top Hairline & Optional Javanese Hat ---
    p.circle(cx, head_y, 88 * sc, SKIN, ol=11)
    p.poly([(cx - 84 * sc, head_y - 24 * sc), (cx - 72 * sc, head_y - 84 * sc),
            (cx + 72 * sc, head_y - 84 * sc), (cx + 84 * sc, head_y - 24 * sc),
            (cx, head_y - 50 * sc)], HAIR, ol=0)

    if hat == 'blangkon':
        # Traditional Javanese batik blangkon headdress
        p.poly([(cx - 90 * sc, head_y - 46 * sc), (cx - 78 * sc, head_y - 108 * sc),
                (cx + 78 * sc, head_y - 108 * sc), (cx + 90 * sc, head_y - 46 * sc)], BATIK_BR, ol=9)
        p.line([(cx - 84 * sc, head_y - 62 * sc), (cx + 84 * sc, head_y - 62 * sc)], int(10 * sc), GOLD, ol=0)
    elif hat == 'king_crown':
        # Ancient Javanese king kuluk / golden crown
        p.poly([(cx - 62 * sc, head_y - 68 * sc), (cx - 48 * sc, head_y - 185 * sc),
                (cx + 48 * sc, head_y - 185 * sc), (cx + 62 * sc, head_y - 68 * sc)], GOLD, ol=9)
        p.line([(cx - 58 * sc, head_y - 84 * sc), (cx + 58 * sc, head_y - 84 * sc)], int(12 * sc), CRIMSON, ol=0)

    exL, exR, ey = cx - 30 * sc, cx + 30 * sc, head_y - 2 * sc
    if expr == 'panic':
        p.circle(exL, ey, 19 * sc, WHITE, ol=6)
        p.circle(exR, ey, 19 * sc, WHITE, ol=6)
        p.circle(exL, ey, 7 * sc, INK, ol=0)
        p.circle(exR, ey, 7 * sc, INK, ol=0)
        p.ellipse((cx - 20 * sc, head_y + 24 * sc, cx + 20 * sc, head_y + 58 * sc), CRIM_D, ol=6)
    elif expr == 'smile':
        p.arc((exL - 15 * sc, ey - 10 * sc, exL + 15 * sc, ey + 14 * sc), 190, 350, w=int(8 * sc), fill=INK)
        p.arc((exR - 15 * sc, ey - 10 * sc, exR + 15 * sc, ey + 14 * sc), 190, 350, w=int(8 * sc), fill=INK)
        p.arc((cx - 20 * sc, head_y + 18 * sc, cx + 20 * sc, head_y + 48 * sc), 15, 165, w=int(8 * sc), fill=INK)
        p.circle(exL - 13 * sc, ey + 24 * sc, 13 * sc, BLUSH, ol=0)
        p.circle(exR + 13 * sc, ey + 24 * sc, 13 * sc, BLUSH, ol=0)
    elif expr == 'serious':
        p.line([(exL - 16 * sc, ey - 16 * sc), (exL + 14 * sc, ey - 10 * sc)], int(7 * sc), INK, ol=0)
        p.line([(exR + 16 * sc, ey - 16 * sc), (exR - 14 * sc, ey - 10 * sc)], int(7 * sc), INK, ol=0)
        p.circle(exL, ey + 4 * sc, 10 * sc, INK, ol=0)
        p.circle(exR, ey + 4 * sc, 10 * sc, INK, ol=0)
        p.line([(cx - 18 * sc, head_y + 38 * sc), (cx + 18 * sc, head_y + 38 * sc)], int(7 * sc), INK, ol=0)
    else:
        p.circle(exL, ey, 11 * sc, INK, ol=0)
        p.circle(exR, ey, 11 * sc, INK, ol=0)
        p.arc((cx - 16 * sc, head_y + 24 * sc, cx + 16 * sc, head_y + 46 * sc), 15, 165, w=int(7 * sc), fill=INK)


# ==============================================================================
# BUILD ALL 22 SPRITES
# ==============================================================================
def make_local_warning():
    p = Pen()
    draw_person(p, 385, 1085, scale=1.06, gender='m', top_col=BATIK_BR, bot_col=BATIK_D,
                expr='serious', arms='warn', hat='blangkon')
    p.save('local_warning')


def make_forbidden_green_shirt():
    """Bright green beach shirt inside a bold crimson prohibition sign!"""
    p = Pen()
    p.glow_circle(400, 660, 290, (255, 78, 72, 130), blur=58)
    # Green t-shirt centered
    p.poly([
        (250, 480), (550, 480), (655, 595), (565, 675),
        (535, 635), (535, 925), (265, 925), (265, 635),
        (235, 675), (145, 595),
    ], BRIGHT_G, ol=11)
    # Bold red prohibition circle & diagonal slash
    p.arc((135, 405, 665, 935), 0, 360, w=34, fill=CRIMSON)
    p.line([(215, 485), (585, 855)], 34, CRIMSON, ol=6)
    p.save('forbidden_green_shirt')


def make_nyai_reveal():
    p = Pen()
    draw_nyai_queen(p, 400, 1085, scale=1.06, pose='regal', expr='regal', halo=True)
    for sx, sy in [(145, 360), (655, 360), (140, 680), (660, 680)]:
        draw_sparkle(p, sx, sy, 30, EMER_L)
    p.save('nyai_reveal')


def make_nyai_jealous_glare():
    p = Pen()
    draw_nyai_queen(p, 400, 1085, scale=1.08, pose='beckon', expr='fierce', halo=True)
    p.save('nyai_jealous_glare')


def make_cursed_princess():
    p = Pen()
    p.glow_circle(400, 660, 260, (124, 88, 162, 115), blur=56)
    draw_nyai_queen(p, 400, 1085, scale=1.04, pose='sad', expr='sad', halo=False, cursed=True)
    p.save('cursed_princess')


def make_princess_ocean_leap():
    p = Pen()
    p.glow_circle(400, 640, 280, (72, 224, 186, 140), blur=58)
    draw_nyai_queen(p, 400, 1030, scale=1.02, pose='leap', expr='sad', halo=False, cursed=True)
    # Splashing emerald foam wave below
    p.ellipse((120, 915, 680, 1095), EMERALD, ol=10)
    p.arc((145, 895, 655, 1035), 185, 355, w=20, fill=FOAM)
    p.save('princess_ocean_leap')


def make_nyai_crowned_sea():
    p = Pen()
    draw_nyai_queen(p, 400, 1085, scale=1.08, pose='command', expr='regal', halo=True)
    for sx, sy in [(185, 290), (615, 290), (400, 180)]:
        draw_sparkle(p, sx, sy, 32, GOLD_L)
    p.save('nyai_crowned_sea')


def make_nyai_emerald_silk():
    p = Pen()
    draw_nyai_queen(p, 400, 1085, scale=1.10, pose='regal', expr='regal', halo=True)
    p.save('nyai_emerald_silk')


def make_nyai_command_storms():
    p = Pen()
    p.glow_circle(400, 560, 320, (62, 236, 186, 165), blur=62)
    draw_nyai_queen(p, 400, 1085, scale=1.08, pose='command', expr='fierce', halo=True)
    # Glowing jagged sea lightning bolts from raised hands!
    p.line([(175, 455), (115, 315), (185, 245), (125, 115)], 14, EMER_L, ol=4)
    p.line([(625, 455), (685, 315), (615, 245), (675, 115)], 14, EMER_L, ol=4)
    p.save('nyai_command_storms')


def make_javanese_king_bow():
    p = Pen()
    p.glow_circle(400, 720, 260, (255, 212, 104, 110), blur=54)
    draw_person(p, 400, 1085, scale=1.08, gender='m', top_col=CRIM_D, bot_col=BATIK_BR,
                expr='neutral', arms='prayer', hat='king_crown')
    p.save('javanese_king_bow')


def make_tourist_green_shirt():
    p = Pen()
    draw_person(p, 400, 1085, scale=1.06, gender='m', top_col=BRIGHT_G, bot_col=CREAM,
                expr='smile', arms='down', modern=True)
    p.save('tourist_green_shirt')


def make_tourist_panic_wave():
    p = Pen()
    draw_person(p, 400, 1085, scale=1.04, gender='m', top_col=BRIGHT_G, bot_col=CREAM,
                expr='panic', arms='panic', modern=True)
    p.save('tourist_panic_wave')


def make_giant_rogue_wave():
    """Massive curling emerald-teal rogue wave with foaming white claws crashing downward!"""
    p = Pen()
    p.glow_circle(400, 680, 310, (54, 214, 178, 145), blur=60)
    p.poly([
        (65, 1075), (735, 1075), (735, 685),
        (625, 455), (445, 325), (245, 365),
        (135, 505), (255, 545), (345, 475),
        (465, 535), (445, 745), (65, 865),
    ], SEA_DARK, ol=12)
    p.poly([
        (105, 1045), (705, 1045), (695, 715),
        (585, 505), (425, 385), (255, 415),
        (185, 495), (355, 445), (505, 535), (475, 785), (105, 895),
    ], EMERALD, ol=0)
    # Frothing white foam crest
    for fx, fy, fr in [(235, 390, 48), (165, 465, 44), (315, 360, 46), (415, 345, 42), (125, 535, 36)]:
        p.circle(fx, fy, fr, FOAM, ol=6)
    p.save('giant_rogue_wave')


def make_underwater_drag():
    """Tourist in green shirt pulled down through glowing emerald currents & rising bubbles."""
    p = Pen()
    p.glow_circle(400, 680, 290, (42, 204, 168, 145), blur=58)
    draw_person(p, 400, 1015, scale=0.98, gender='m', top_col=BRIGHT_G, bot_col=CREAM,
                expr='panic', arms='panic', modern=True)
    for bx, by, br in [(185, 360, 26), (620, 420, 32), (245, 560, 20), (580, 680, 24), (330, 280, 18)]:
        p.circle(bx, by, br, FOAM, ol=5)
    p.save('underwater_drag')


def make_eternal_servant():
    p = Pen()
    p.glow_circle(400, 740, 250, (54, 198, 158, 115), blur=54)
    draw_person(p, 400, 1085, scale=1.04, gender='m', top_col=EMERALD, bot_col=EMER_D,
                expr='neutral', arms='prayer', hat='blangkon')
    p.save('eternal_servant')


def make_captive_consort():
    """Regal emerald-and-gold captive prince kneeling beside Nyai Roro Kidul's mystical throne aura."""
    p = Pen()
    p.glow_circle(400, 680, 280, (72, 224, 174, 130), blur=56)
    draw_person(p, 265, 1085, scale=0.88, gender='m', top_col=EMERALD, bot_col=GOLD_D,
                expr='serious', arms='prayer', hat='king_crown')
    draw_nyai_queen(p, 535, 1085, scale=0.92, pose='beckon', expr='regal', halo=False)
    p.save('captive_consort')


def make_room308_door():
    """Ornate dark-emerald & gold hotel suite door bearing brass Room 308 plate and glowing aura."""
    p = Pen()
    p.glow_circle(400, 660, 310, (58, 224, 162, 135), blur=60)
    # Grand emerald wooden hotel door
    p.poly([(165, 220), (635, 220), (635, 1085), (165, 1085)], EMER_D, ol=12)
    p.poly([(205, 265), (595, 265), (595, 625), (205, 625)], EMERALD, ol=8)
    p.poly([(205, 665), (595, 665), (595, 1035), (205, 1035)], EMERALD, ol=8)
    # Brass door plaque & handle
    p.poly([(285, 365), (515, 365), (515, 485), (285, 485)], GOLD, ol=9)
    p.circle(555, 695, 24, GOLD_L, ol=6)
    for sx, sy in [(215, 295), (585, 295), (400, 175)]:
        draw_sparkle(p, sx, sy, 28, GOLD_L)
    p.save('room308_door')


def make_room308_throne():
    """Mysterious empty emerald-velvet & gold canopy seat reserved exclusively for Nyai Roro Kidul."""
    p = Pen()
    p.glow_circle(400, 680, 300, (68, 228, 168, 145), blur=60)
    # Ornate emerald & gold Javanese chair / throne
    p.poly([(205, 420), (595, 420), (565, 865), (235, 865)], GOLD, ol=11)
    p.poly([(245, 465), (555, 465), (535, 825), (265, 825)], EMERALD, ol=8)
    p.poly([(175, 815), (625, 815), (645, 925), (155, 925)], EMER_D, ol=10)
    p.poly([(195, 925), (255, 925), (245, 1075), (185, 1075)], GOLD_D, ol=9)
    p.poly([(545, 925), (605, 925), (615, 1075), (555, 1075)], GOLD_D, ol=9)
    # Floating golden crown hovering subtly above the empty reserved seat
    p.poly([(315, 365), (345, 265), (400, 325), (455, 265), (485, 365)], GOLD_L, ol=8)
    for sx, sy in [(185, 360), (615, 360), (400, 210)]:
        draw_sparkle(p, sx, sy, 28, EMER_L)
    p.save('room308_throne')


def make_rip_current_diagram():
    """Stylized swirling ocean rip-current arrows pulling forcefully out to sea."""
    p = Pen()
    p.glow_circle(400, 720, 290, (56, 198, 224, 130), blur=58)
    p.ellipse((115, 515, 685, 1045), SEA_DARK, ol=11)
    p.ellipse((175, 575, 625, 985), EMERALD, ol=8)
    # Bold white-foam swirling rip current arrows pulling straight out
    p.line([(400, 995), (400, 445)], 48, FOAM, ol=8)
    p.poly([(400, 325), (515, 485), (285, 485)], FOAM, ol=9)
    p.arc((185, 645, 385, 895), 90, 270, w=22, fill=EMER_L)
    p.arc((415, 645, 615, 895), 270, 90, w=22, fill=EMER_L)
    p.save('rip_current_diagram')


def make_locals_respect_sea():
    p = Pen()
    draw_person(p, 265, 1085, scale=0.88, gender='m', top_col=BATIK_BR, bot_col=BATIK_D,
                expr='serious', arms='prayer', hat='blangkon')
    draw_person(p, 535, 1085, scale=0.86, gender='f', top_col=CREAM, bot_col=BATIK_BR,
                expr='serious', arms='prayer')
    p.save('locals_respect_sea')


def make_tourist_leave_green():
    """Smart tourist smiling & leaving the crossed-out green shirt behind while wearing safe blue/white!"""
    p = Pen()
    p.glow_circle(400, 720, 250, (124, 212, 248, 110), blur=54)
    draw_person(p, 355, 1085, scale=1.06, gender='m', top_col=INDIGO, bot_col=CREAM,
                expr='smile', arms='hold_shirt', modern=True)
    p.save('tourist_leave_green')


def make_ocean_spirits_trio():
    """Glowing emerald ocean spirit wisps emerging from sea mist under Nyai Roro Kidul's command."""
    p = Pen()
    p.glow_circle(400, 660, 300, (54, 232, 184, 150), blur=60)
    for cx, cy, rx, ry in [(235, 760, 115, 195), (565, 760, 115, 195), (400, 650, 150, 255)]:
        p.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), SEA_DARK, ol=10)
        p.ellipse((cx - rx * 0.72, cy - ry * 0.72, cx + rx * 0.72, cy + ry * 0.72), EMERALD, ol=0)
    for exL, exR, ey in [(358, 442, 565), (205, 265, 695), (535, 595, 695)]:
        p.circle(exL, ey, 14, EMER_L, ol=4)
        p.circle(exR, ey, 14, EMER_L, ol=4)
    p.save('ocean_spirits_trio')


if __name__ == '__main__':
    print('Drawing 22 Nyai Roro Kidul 2D cut-out sprites ->', OUT)
    make_local_warning()
    make_forbidden_green_shirt()
    make_nyai_reveal()
    make_nyai_jealous_glare()
    make_cursed_princess()
    make_princess_ocean_leap()
    make_nyai_crowned_sea()
    make_nyai_emerald_silk()
    make_nyai_command_storms()
    make_javanese_king_bow()
    make_tourist_green_shirt()
    make_tourist_panic_wave()
    make_giant_rogue_wave()
    make_underwater_drag()
    make_eternal_servant()
    make_captive_consort()
    make_room308_door()
    make_room308_throne()
    make_rip_current_diagram()
    make_locals_respect_sea()
    make_tourist_leave_green()
    make_ocean_spirits_trio()
    print('DONE: 22 sprites saved in', OUT)
