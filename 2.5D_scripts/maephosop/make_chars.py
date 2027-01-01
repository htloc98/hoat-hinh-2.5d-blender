"""Draw all 22 hand-crafted 2D cut-out sprites (transparent PNGs) for Mae Phosop — Thai & Lao Rice Goddess.
Southeast Asian folklore storybook style: crisp dark ink outlines, radiant golden chada spire crown,
shimmering golden sabai silk shawl & emerald/crimson sinh skirt, lush rice sheaves, tamarind & citrus
offerings, vanity mirror/comb/perfume gifts, traditional Thai/Lao farmers in woven bamboo hats, and
heartfelt wai gratitude over steaming rice bowls.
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

INK       = (24, 18, 22, 255)
SKIN      = (238, 192, 156, 255)
SKIN_D    = (204, 152, 118, 255)
SKIN_F    = (224, 172, 134, 255)
HAIR      = (24, 20, 28, 255)
WHITE     = (252, 249, 242, 255)
CREAM     = (244, 232, 202, 255)
GOLD      = (250, 198, 62, 255)
GOLD_D    = (194, 136, 24, 255)
GOLD_L    = (255, 240, 158, 255)
EMERALD   = (48, 146, 98, 255)
EMER_D    = (28, 96, 64, 255)
PADDY_G   = (98, 176, 68, 255)
PADDY_D   = (60, 122, 42, 255)
CRIMSON   = (194, 42, 46, 255)
CRIM_D    = (130, 22, 28, 255)
INDIGO    = (46, 70, 116, 255)
INDIGO_D  = (26, 44, 78, 255)
MARIGOLD  = (255, 168, 36, 255)
ORANGE    = (255, 138, 32, 255)
TAMARIND  = (136, 78, 42, 255)
TAM_D     = (86, 46, 22, 255)
STRAW     = (232, 196, 112, 255)
STRAW_D   = (176, 140, 66, 255)
LOTUS_P   = (248, 168, 196, 255)
LOTUS_D   = (212, 108, 148, 255)
PURPLE    = (134, 76, 158, 255)
SKY_B     = (124, 204, 242, 255)
DRY_BR    = (156, 116, 74, 255)
SLATE     = (98, 102, 116, 255)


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
def draw_sparkle(p, cx, cy, r=28, col=GOLD_L):
    pts = [
        (cx, cy - r), (cx + r * 0.28, cy - r * 0.28),
        (cx + r, cy), (cx + r * 0.28, cy + r * 0.28),
        (cx, cy + r), (cx - r * 0.28, cy + r * 0.28),
        (cx - r, cy), (cx - r * 0.28, cy - r * 0.28),
    ]
    p.poly(pts, col, ol=4)


def draw_thai_halo(p, cx, cy, r=230, col=(255, 214, 92, 175)):
    """Radiant Southeast Asian lotus-petal golden halo."""
    p.glow_circle(cx, cy, r * 1.45, col, blur=56)
    for i in range(16):
        ang = i * 2 * math.pi / 16
        x0, y0 = cx + math.cos(ang) * r * 0.80, cy + math.sin(ang) * r * 0.80
        x1, y1 = cx + math.cos(ang) * r * 1.18, cy + math.sin(ang) * r * 1.18
        p.line([(x0, y0), (x1, y1)], 6, GOLD_L, ol=0)
    p.arc((cx - r, cy - r, cx + r, cy + r), 0, 360, w=12, fill=GOLD)
    p.arc((cx - r * 0.84, cy - r * 0.84, cx + r * 0.84, cy + r * 0.84), 0, 360, w=6, fill=GOLD_L)


def draw_rice_sheaf(p, cx, cy, scale=1.0, tilt=0.0):
    """Plump golden bundle of freshly harvested Thai jasmine rice stalks tied with crimson ribbon."""
    s = scale
    dx = math.sin(tilt) * 90 * s
    # Bottom stalks
    p.poly([
        (cx - 48 * s - dx * 0.3, cy + 125 * s),
        (cx + 48 * s - dx * 0.3, cy + 125 * s),
        (cx + 30 * s, cy + 10 * s),
        (cx - 30 * s, cy + 10 * s),
    ], STRAW, ol=8)
    # Fanning golden grain ears drooping gracefully at top
    for off in (-62, -32, 0, 32, 62):
        ex = cx + off * s + dx
        ey = cy - 115 * s + abs(off) * 0.35 * s
        p.line([(cx + off * 0.25 * s, cy + 12 * s), (ex, ey)], int(16 * s), GOLD, ol=5)
        p.ellipse((ex - 16 * s, ey - 32 * s, ex + 16 * s, ey + 18 * s), GOLD_L, ol=5)
    # Crimson silk waist tie
    p.line([(cx - 38 * s, cy + 14 * s), (cx + 38 * s, cy + 14 * s)], int(18 * s), CRIMSON, ol=5)


def draw_chada_crown(p, cx, head_y, sc=1.0):
    """Iconic tall Thai/Lao golden pointed spire headdress (Chada / Mongkut)."""
    p.poly([
        (cx - 72 * sc, head_y - 68 * sc),
        (cx - 48 * sc, head_y - 148 * sc),
        (cx - 22 * sc, head_y - 208 * sc),
        (cx,           head_y - 278 * sc),
        (cx + 22 * sc, head_y - 208 * sc),
        (cx + 48 * sc, head_y - 148 * sc),
        (cx + 72 * sc, head_y - 68 * sc),
    ], GOLD, ol=9)
    # Ornamental tiers & emerald jewel at brow
    p.line([(cx - 64 * sc, head_y - 84 * sc), (cx + 64 * sc, head_y - 84 * sc)], int(10 * sc), GOLD_D, ol=0)
    p.line([(cx - 44 * sc, head_y - 142 * sc), (cx + 44 * sc, head_y - 142 * sc)], int(8 * sc), GOLD_L, ol=0)
    p.circle(cx, head_y - 96 * sc, 16 * sc, EMERALD, ol=4)
    # Traditional Thai golden ear ornaments (kanchiak)
    p.poly([(cx - 88 * sc, head_y - 22 * sc), (cx - 118 * sc, head_y - 78 * sc), (cx - 74 * sc, head_y - 54 * sc)], GOLD, ol=6)
    p.poly([(cx + 88 * sc, head_y - 22 * sc), (cx + 118 * sc, head_y - 78 * sc), (cx + 74 * sc, head_y - 54 * sc)], GOLD, ol=6)


def draw_ngob_hat(p, cx, head_y, sc=1.0):
    """Traditional Thai/Lao woven bamboo farmer hat (ngob)."""
    p.poly([
        (cx - 165 * sc, head_y - 44 * sc),
        (cx - 68 * sc,  head_y - 118 * sc),
        (cx,            head_y - 138 * sc),
        (cx + 68 * sc,  head_y - 118 * sc),
        (cx + 165 * sc, head_y - 44 * sc),
    ], STRAW, ol=9)
    p.line([(cx - 138 * sc, head_y - 56 * sc), (cx + 138 * sc, head_y - 56 * sc)], int(7 * sc), STRAW_D, ol=0)


def draw_mae_phosop(p, cx, y_feet, scale=1.0, pose='sheaf', expr='serene', halo=True, pregnant=False, flip=1):
    """Mae Phosop — graceful Thai/Lao Rice Goddess in golden silk sabai & emerald-gold sinh."""
    sc = scale
    head_y = y_feet - 620 * sc
    if halo:
        draw_thai_halo(p, cx, head_y + 70 * sc, r=230 * sc, col=(255, 214, 92, 170))

    # Golden lotus feet / slippers
    p.ellipse((cx - 72 * sc, y_feet - 34 * sc, cx - 14 * sc, y_feet + 6 * sc), GOLD, ol=7)
    p.ellipse((cx + 14 * sc, y_feet - 34 * sc, cx + 72 * sc, y_feet + 6 * sc), GOLD, ol=7)

    # Traditional Thai/Lao silk tube skirt (Pha Sinh) with golden woven hem (tin chok)
    p.poly([
        (cx - 86 * sc, y_feet - 418 * sc),
        (cx + 86 * sc, y_feet - 418 * sc),
        (cx + 128 * sc, y_feet - 24 * sc),
        (cx - 128 * sc, y_feet - 24 * sc),
    ], EMERALD, ol=11)
    # Ornate gold brocade hem band
    p.poly([
        (cx - 120 * sc, y_feet - 128 * sc),
        (cx + 120 * sc, y_feet - 128 * sc),
        (cx + 128 * sc, y_feet - 24 * sc),
        (cx - 128 * sc, y_feet - 24 * sc),
    ], GOLD, ol=9)
    p.line([(cx - 118 * sc, y_feet - 78 * sc), (cx + 118 * sc, y_feet - 78 * sc)], int(8 * sc), CRIMSON, ol=0)

    # Golden silk diagonal Sabai wrap & jeweled belt
    p.poly([
        (cx - 96 * sc, y_feet - 525 * sc),
        (cx + 96 * sc, y_feet - 525 * sc),
        (cx + 104 * sc, y_feet - 388 * sc),
        (cx - 104 * sc, y_feet - 388 * sc),
    ], GOLD, ol=11)
    # Flowing diagonal golden silk sabai sash draping down left side
    p.poly([
        (cx - 92 * sc, y_feet - 525 * sc),
        (cx - 12 * sc, y_feet - 525 * sc),
        (cx + 92 * sc, y_feet - 388 * sc),
        (cx - 18 * sc, y_feet - 388 * sc),
    ], GOLD_L, ol=7)
    p.poly([
        (cx - 98 * sc, y_feet - 418 * sc),
        (cx + 98 * sc, y_feet - 418 * sc),
        (cx + 104 * sc, y_feet - 368 * sc),
        (cx - 104 * sc, y_feet - 368 * sc),
    ], CRIMSON, ol=8)
    p.circle(cx, y_feet - 392 * sc, 20 * sc, GOLD_L, ol=5)

    if pregnant:
        # Gentle radiant pregnant belly glow
        p.glow_circle(cx, y_feet - 330 * sc, 115 * sc, (255, 224, 116, 145), blur=34)
        p.ellipse((cx - 88 * sc, y_feet - 412 * sc, cx + 92 * sc, y_feet - 248 * sc), GOLD, ol=10)
        p.line([(cx - 80 * sc, y_feet - 360 * sc), (cx + 82 * sc, y_feet - 360 * sc)], int(16 * sc), GOLD_L, ol=0)

    # Arms & Poses
    sh_y = y_feet - 498 * sc
    if pose == 'sheaf':
        p.line([(cx - 88 * sc, sh_y), (cx - 155 * sc, sh_y + 68 * sc)], int(40 * sc), SKIN)
        p.line([(cx + 88 * sc, sh_y), (cx + 145 * sc, sh_y + 42 * sc)], int(40 * sc), SKIN)
        p.circle(cx - 162 * sc, sh_y + 74 * sc, 24 * sc, SKIN, ol=7)
        p.circle(cx + 150 * sc, sh_y + 46 * sc, 24 * sc, SKIN, ol=7)
        draw_rice_sheaf(p, cx + 178 * sc, sh_y - 25 * sc, scale=sc * 0.92, tilt=0.18)
    elif pose == 'cradle':
        p.line([(cx - 88 * sc, sh_y), (cx - 42 * sc, sh_y + 115 * sc)], int(40 * sc), SKIN)
        p.line([(cx + 88 * sc, sh_y), (cx + 42 * sc, sh_y + 115 * sc)], int(40 * sc), SKIN)
        p.circle(cx - 42 * sc, sh_y + 120 * sc, 24 * sc, SKIN, ol=7)
        p.circle(cx + 42 * sc, sh_y + 120 * sc, 24 * sc, SKIN, ol=7)
    elif pose == 'shy':
        p.line([(cx - 88 * sc, sh_y), (cx - 32 * sc, sh_y + 52 * sc)], int(40 * sc), SKIN)
        p.line([(cx + 88 * sc, sh_y), (cx + 32 * sc, sh_y + 52 * sc)], int(40 * sc), SKIN)
        p.circle(cx - 30 * sc, sh_y + 54 * sc, 24 * sc, SKIN, ol=7)
        p.circle(cx + 30 * sc, sh_y + 54 * sc, 24 * sc, SKIN, ol=7)
    elif pose == 'flee':
        p.line([(cx - 88 * sc, sh_y), (cx - 165 * sc, sh_y - 68 * sc)], int(40 * sc), SKIN)
        p.line([(cx + 88 * sc, sh_y), (cx + 165 * sc, sh_y - 45 * sc)], int(40 * sc), SKIN)
        p.circle(cx - 172 * sc, sh_y - 74 * sc, 24 * sc, SKIN, ol=7)
        p.circle(cx + 172 * sc, sh_y - 52 * sc, 24 * sc, SKIN, ol=7)
    elif pose == 'wai':
        p.line([(cx - 88 * sc, sh_y), (cx - 26 * sc, sh_y + 78 * sc)], int(40 * sc), SKIN)
        p.line([(cx + 88 * sc, sh_y), (cx + 26 * sc, sh_y + 78 * sc)], int(40 * sc), SKIN)
        p.ellipse((cx - 30 * sc, sh_y + 42 * sc, cx + 30 * sc, sh_y + 104 * sc), SKIN, ol=8)
    else:
        p.line([(cx - 88 * sc, sh_y), (cx - 135 * sc, sh_y + 82 * sc)], int(40 * sc), SKIN)
        p.line([(cx + 88 * sc, sh_y), (cx + 135 * sc, sh_y + 82 * sc)], int(40 * sc), SKIN)
        p.circle(cx - 140 * sc, sh_y + 88 * sc, 24 * sc, SKIN, ol=7)
        p.circle(cx + 140 * sc, sh_y + 88 * sc, 24 * sc, SKIN, ol=7)

    # Golden armlets
    p.circle(cx - 94 * sc, sh_y + 18 * sc, 16 * sc, GOLD, ol=4)
    p.circle(cx + 94 * sc, sh_y + 18 * sc, 16 * sc, GOLD, ol=4)

    # Head & Crown
    p.circle(cx, head_y, 90 * sc, SKIN, ol=11)
    p.poly([(cx - 88 * sc, head_y - 16 * sc), (cx - 72 * sc, head_y - 84 * sc),
            (cx + 72 * sc, head_y - 84 * sc), (cx + 88 * sc, head_y - 16 * sc),
            (cx, head_y - 44 * sc)], HAIR, ol=0)
    draw_chada_crown(p, cx, head_y, sc=sc)

    # Facial expressions
    exL, exR, ey = cx - 30 * sc, cx + 30 * sc, head_y - 2 * sc
    if expr in ('serene', 'happy'):
        p.arc((exL - 16 * sc, ey - 12 * sc, exL + 16 * sc, ey + 14 * sc), 190, 350, w=int(8 * sc), fill=INK)
        p.arc((exR - 16 * sc, ey - 12 * sc, exR + 16 * sc, ey + 14 * sc), 190, 350, w=int(8 * sc), fill=INK)
        p.arc((cx - 24 * sc, head_y + 18 * sc, cx + 24 * sc, head_y + 50 * sc), 15, 165, w=int(8 * sc), fill=INK)
        p.circle(exL - 14 * sc, ey + 24 * sc, 14 * sc, (248, 146, 156, 150), ol=0)
        p.circle(exR + 14 * sc, ey + 24 * sc, 14 * sc, (248, 146, 156, 150), ol=0)
    elif expr == 'shy':
        p.circle(exL, ey + 4 * sc, 10 * sc, INK, ol=0)
        p.circle(exR, ey + 4 * sc, 10 * sc, INK, ol=0)
        p.arc((cx - 16 * sc, head_y + 24 * sc, cx + 16 * sc, head_y + 44 * sc), 15, 165, w=int(7 * sc), fill=INK)
        p.circle(exL - 16 * sc, ey + 22 * sc, 18 * sc, (248, 134, 152, 180), ol=0)
        p.circle(exR + 16 * sc, ey + 22 * sc, 18 * sc, (248, 134, 152, 180), ol=0)
    elif expr == 'scared':
        p.circle(exL, ey, 19 * sc, WHITE, ol=6)
        p.circle(exR, ey, 19 * sc, WHITE, ol=6)
        p.circle(exL, ey, 7 * sc, INK, ol=0)
        p.circle(exR, ey, 7 * sc, INK, ol=0)
        p.ellipse((cx - 18 * sc, head_y + 24 * sc, cx + 18 * sc, head_y + 56 * sc), CRIM_D, ol=6)
    else:
        p.circle(exL, ey, 11 * sc, INK, ol=0)
        p.circle(exR, ey, 11 * sc, INK, ol=0)
        p.arc((cx - 18 * sc, head_y + 24 * sc, cx + 18 * sc, head_y + 46 * sc), 15, 165, w=int(7 * sc), fill=INK)


def draw_thai_person(p, cx, y_feet, scale=1.0, gender='m', top_col=INDIGO, top_d=INDIGO_D,
                     bot_col=CRIMSON, expr='smile', arms='wai', hat=False, child=False):
    """Expressive Thai/Lao farmer or modern family member."""
    sc = scale * (0.78 if child else 1.0)
    head_y = y_feet - 615 * sc

    # Sandals / bare feet on mat
    p.ellipse((cx - 76 * sc, y_feet - 34 * sc, cx - 16 * sc, y_feet + 6 * sc), TAM_D, ol=7)
    p.ellipse((cx + 16 * sc, y_feet - 34 * sc, cx + 76 * sc, y_feet + 6 * sc), TAM_D, ol=7)

    # Lower garment (sarong / sinh / farmer trousers)
    p.poly([
        (cx - 86 * sc, y_feet - 418 * sc),
        (cx + 86 * sc, y_feet - 418 * sc),
        (cx + 124 * sc, y_feet - 24 * sc),
        (cx - 124 * sc, y_feet - 24 * sc),
    ], bot_col, ol=11)
    p.line([(cx - 110 * sc, y_feet - 95 * sc), (cx + 110 * sc, y_feet - 95 * sc)], int(10 * sc), GOLD, ol=0)

    # Upper shirt (mor hom indigo farmer blouse or warm modern shirt)
    p.poly([
        (cx - 98 * sc, y_feet - 525 * sc),
        (cx + 98 * sc, y_feet - 525 * sc),
        (cx + 104 * sc, y_feet - 385 * sc),
        (cx - 104 * sc, y_feet - 385 * sc),
    ], top_col, ol=11)
    # Traditional plaid waist cloth (pha khao ma)
    p.line([(cx - 98 * sc, y_feet - 405 * sc), (cx + 98 * sc, y_feet - 405 * sc)], int(24 * sc), CRIMSON, ol=5)

    sh_y = y_feet - 498 * sc
    if arms == 'wai':
        p.line([(cx - 88 * sc, sh_y), (cx - 26 * sc, sh_y + 78 * sc)], int(42 * sc), top_col)
        p.line([(cx + 88 * sc, sh_y), (cx + 26 * sc, sh_y + 78 * sc)], int(42 * sc), top_col)
        p.ellipse((cx - 32 * sc, sh_y + 42 * sc, cx + 32 * sc, sh_y + 104 * sc), SKIN_F, ol=8)
    elif arms == 'gift':
        p.line([(cx - 88 * sc, sh_y), (cx - 58 * sc, sh_y + 92 * sc)], int(42 * sc), top_col)
        p.line([(cx + 88 * sc, sh_y), (cx + 58 * sc, sh_y + 92 * sc)], int(42 * sc), top_col)
        # Woven bamboo gift basket with oranges & tamarind
        by = sh_y + 108 * sc
        p.poly([(cx - 125 * sc, by - 16 * sc), (cx + 125 * sc, by - 16 * sc),
                (cx + 95 * sc, by + 48 * sc), (cx - 95 * sc, by + 48 * sc)], STRAW, ol=8)
        p.circle(cx - 48 * sc, by - 36 * sc, 30 * sc, ORANGE, ol=6)
        p.circle(cx + 12 * sc, by - 42 * sc, 32 * sc, ORANGE, ol=6)
        p.circle(cx + 64 * sc, by - 32 * sc, 28 * sc, MARIGOLD, ol=6)
    elif arms == 'sickle_apology':
        # Holding sickle lowered respectfully behind, other hand in polite wai apology
        p.line([(cx - 88 * sc, sh_y), (cx - 135 * sc, sh_y + 115 * sc)], int(42 * sc), top_col)
        p.arc((cx - 215 * sc, sh_y + 88 * sc, cx - 115 * sc, sh_y + 195 * sc), 40, 230, w=int(18 * sc), fill=SLATE)
        p.line([(cx + 88 * sc, sh_y), (cx + 18 * sc, sh_y + 72 * sc)], int(42 * sc), top_col)
        p.circle(cx + 12 * sc, sh_y + 76 * sc, 26 * sc, SKIN_F, ol=7)
    elif arms == 'yell':
        p.line([(cx - 88 * sc, sh_y), (cx - 165 * sc, sh_y - 72 * sc)], int(44 * sc), top_col)
        p.line([(cx + 88 * sc, sh_y), (cx + 165 * sc, sh_y - 72 * sc)], int(44 * sc), top_col)
        p.circle(cx - 172 * sc, sh_y - 82 * sc, 26 * sc, SKIN_F, ol=8)
        p.circle(cx + 172 * sc, sh_y - 82 * sc, 26 * sc, SKIN_F, ol=8)
    elif arms == 'bowl':
        p.line([(cx - 88 * sc, sh_y), (cx - 52 * sc, sh_y + 88 * sc)], int(42 * sc), top_col)
        p.line([(cx + 88 * sc, sh_y), (cx + 52 * sc, sh_y + 88 * sc)], int(42 * sc), top_col)
        # Steaming white rice bowl in hands
        by = sh_y + 98 * sc
        p.ellipse((cx - 72 * sc, by - 48 * sc, cx + 72 * sc, by + 18 * sc), WHITE, ol=7)
        p.poly([(cx - 82 * sc, by - 12 * sc), (cx + 82 * sc, by - 12 * sc),
                (cx + 56 * sc, by + 44 * sc), (cx - 56 * sc, by + 44 * sc)], INDIGO, ol=8)
    elif arms == 'point_down':
        p.line([(cx - 88 * sc, sh_y), (cx - 115 * sc, sh_y + 98 * sc)], int(42 * sc), top_col)
        p.line([(cx + 88 * sc, sh_y), (cx + 145 * sc, sh_y + 115 * sc)], int(42 * sc), top_col)
        p.circle(cx + 150 * sc, sh_y + 124 * sc, 24 * sc, SKIN_F, ol=7)
    else:
        p.line([(cx - 88 * sc, sh_y), (cx - 112 * sc, sh_y + 112 * sc)], int(42 * sc), top_col)
        p.line([(cx + 88 * sc, sh_y), (cx + 112 * sc, sh_y + 112 * sc)], int(42 * sc), top_col)
        p.circle(cx - 114 * sc, sh_y + 120 * sc, 24 * sc, SKIN_F, ol=7)
        p.circle(cx + 114 * sc, sh_y + 120 * sc, 24 * sc, SKIN_F, ol=7)

    # Head
    p.circle(cx, head_y, 90 * sc, SKIN_F, ol=11)
    if gender == 'f':
        p.circle(cx, head_y - 98 * sc, 36 * sc, HAIR, ol=8)
        p.poly([(cx - 88 * sc, head_y - 12 * sc), (cx - 72 * sc, head_y - 82 * sc),
                (cx + 72 * sc, head_y - 82 * sc), (cx + 88 * sc, head_y - 12 * sc),
                (cx, head_y - 44 * sc)], HAIR, ol=0)
    else:
        p.poly([(cx - 88 * sc, head_y - 16 * sc), (cx - 80 * sc, head_y - 88 * sc),
                (cx + 80 * sc, head_y - 88 * sc), (cx + 88 * sc, head_y - 16 * sc),
                (cx, head_y - 48 * sc)], HAIR, ol=0)
    if hat:
        draw_ngob_hat(p, cx, head_y, sc=sc)

    exL, exR, ey = cx - 30 * sc, cx + 30 * sc, head_y - 2 * sc
    if expr == 'smile':
        p.arc((exL - 16 * sc, ey - 12 * sc, exL + 16 * sc, ey + 14 * sc), 190, 350, w=int(8 * sc), fill=INK)
        p.arc((exR - 16 * sc, ey - 12 * sc, exR + 16 * sc, ey + 14 * sc), 190, 350, w=int(8 * sc), fill=INK)
        p.arc((cx - 22 * sc, head_y + 18 * sc, cx + 22 * sc, head_y + 50 * sc), 15, 165, w=int(8 * sc), fill=INK)
        p.circle(exL - 14 * sc, ey + 24 * sc, 13 * sc, (244, 146, 148, 145), ol=0)
        p.circle(exR + 14 * sc, ey + 24 * sc, 13 * sc, (244, 146, 148, 145), ol=0)
    elif expr == 'angry':
        p.line([(exL - 18 * sc, ey - 22 * sc), (exL + 16 * sc, ey - 8 * sc)], int(9 * sc), INK, ol=0)
        p.line([(exR + 18 * sc, ey - 22 * sc), (exR - 16 * sc, ey - 8 * sc)], int(9 * sc), INK, ol=0)
        p.circle(exL, ey + 4 * sc, 11 * sc, INK, ol=0)
        p.circle(exR, ey + 4 * sc, 11 * sc, INK, ol=0)
        p.ellipse((cx - 26 * sc, head_y + 22 * sc, cx + 26 * sc, head_y + 62 * sc), CRIM_D, ol=6)
    elif expr == 'sad':
        p.line([(exL - 16 * sc, ey - 6 * sc), (exL + 14 * sc, ey - 18 * sc)], int(8 * sc), INK, ol=0)
        p.line([(exR + 16 * sc, ey - 6 * sc), (exR - 14 * sc, ey - 18 * sc)], int(8 * sc), INK, ol=0)
        p.circle(exL, ey + 6 * sc, 10 * sc, INK, ol=0)
        p.circle(exR, ey + 6 * sc, 10 * sc, INK, ol=0)
        p.arc((cx - 20 * sc, head_y + 34 * sc, cx + 20 * sc, head_y + 60 * sc), 195, 345, w=int(8 * sc), fill=INK)
    else:
        p.circle(exL, ey, 11 * sc, INK, ol=0)
        p.circle(exR, ey, 11 * sc, INK, ol=0)
        p.arc((cx - 18 * sc, head_y + 24 * sc, cx + 18 * sc, head_y + 46 * sc), 15, 165, w=int(7 * sc), fill=INK)


# ==============================================================================
# BUILD ALL 22 SPRITES
# ==============================================================================
def make_sacred_rice_soul():
    """Glowing golden rice bowl radiating a serene luminous soul aura."""
    p = Pen()
    draw_thai_halo(p, 400, 560, r=240, col=(255, 224, 118, 175))
    # Steaming mound of luminous jasmine rice in ornate Thai golden footed tray (phan)
    p.poly([(240, 1045), (560, 1045), (475, 925), (325, 925)], GOLD_D, ol=10)
    p.poly([(175, 815), (625, 815), (545, 935), (255, 935)], GOLD, ol=11)
    p.ellipse((205, 675, 595, 865), WHITE, ol=11)
    # Glowing ethereal soul orb rising gently above the rice
    p.glow_circle(400, 515, 155, (255, 240, 168, 190), blur=45)
    p.circle(400, 515, 76, GOLD_L, ol=8)
    draw_sparkle(p, 400, 515, 42, WHITE)
    for sx, sy in [(180, 440), (620, 440), (225, 680), (575, 680)]:
        draw_sparkle(p, sx, sy, 26, GOLD_L)
    p.save('sacred_rice_soul')


def make_maephosop_reveal():
    p = Pen()
    draw_mae_phosop(p, 385, 1085, scale=1.06, pose='sheaf', expr='serene', halo=True)
    for sx, sy in [(155, 360), (645, 340), (145, 680), (655, 660)]:
        draw_sparkle(p, sx, sy, 30, GOLD_L)
    p.save('maephosop_reveal')


def make_maephosop_ancient():
    p = Pen()
    draw_thai_halo(p, 400, 490, r=250, col=(255, 198, 118, 165))
    # Floating pink lotus petals around ancient goddess
    for lx, ly in [(165, 380), (635, 380), (185, 700), (615, 700)]:
        p.ellipse((lx - 26, ly - 16, lx + 26, ly + 16), LOTUS_P, ol=5)
    draw_mae_phosop(p, 400, 1085, scale=1.06, pose='wai', expr='serene', halo=False)
    p.save('maephosop_ancient')


def make_maephosop_silk_grace():
    p = Pen()
    draw_mae_phosop(p, 390, 1085, scale=1.08, pose='sheaf', expr='happy', halo=True)
    p.save('maephosop_silk_grace')


def make_maephosop_pregnant():
    p = Pen()
    draw_mae_phosop(p, 400, 1085, scale=1.06, pose='cradle', expr='serene', halo=True, pregnant=True)
    for sx, sy in [(175, 480), (625, 480), (220, 740), (580, 740)]:
        draw_sparkle(p, sx, sy, 24, GOLD_L)
    p.save('maephosop_pregnant')


def make_maephosop_shy():
    p = Pen()
    p.glow_circle(400, 560, 260, (255, 214, 158, 130), blur=55)
    draw_mae_phosop(p, 400, 1085, scale=1.06, pose='shy', expr='shy', halo=False)
    p.save('maephosop_shy')


def make_maephosop_fleeing():
    p = Pen()
    p.glow_circle(400, 560, 240, (176, 188, 224, 105), blur=52)
    draw_mae_phosop(p, 400, 1085, scale=1.04, pose='flee', expr='scared', halo=False)
    p.save('maephosop_fleeing')


def make_maephosop_blessing_home():
    p = Pen()
    draw_mae_phosop(p, 390, 1085, scale=1.06, pose='wai', expr='happy', halo=True)
    for sx, sy in [(160, 410), (640, 410), (210, 680), (590, 680)]:
        draw_sparkle(p, sx, sy, 26, GOLD_L)
    p.save('maephosop_blessing_home')


def make_rice_bundle_hero():
    """Close-up gleaming golden rice sheaf wrapped in crimson silk & marigold garland."""
    p = Pen()
    draw_thai_halo(p, 400, 610, r=245, col=(255, 216, 86, 165))
    draw_rice_sheaf(p, 400, 740, scale=2.25, tilt=0.05)
    for sx, sy in [(165, 420), (635, 420), (205, 860), (595, 860)]:
        draw_sparkle(p, sx, sy, 30, GOLD_L)
    p.save('rice_bundle_hero')


def make_swollen_rice_stalks():
    """Lush emerald rice stalks swelling with radiant golden milk-grain."""
    p = Pen()
    p.glow_circle(400, 650, 280, (186, 240, 126, 145), blur=58)
    for x0, lean in [(225, -0.25), (340, -0.10), (460, 0.10), (575, 0.25)]:
        xt = x0 + lean * 240
        p.line([(x0, 1065), (x0 + lean * 90, 760), (xt, 465)], 26, PADDY_G)
        # Plump glowing swollen grain head
        p.ellipse((xt - 38, 395, xt + 38, 555), GOLD, ol=9)
        p.ellipse((xt - 20, 420, xt + 20, 520), GOLD_L, ol=0)
        # Arching green rice leaves
        p.line([(x0 + lean * 60, 820), (x0 - 95, 740)], 18, PADDY_D)
        p.line([(x0 + lean * 80, 760), (x0 + 95, 695)], 18, PADDY_G)
    for sx, sy in [(210, 340), (400, 290), (590, 340)]:
        draw_sparkle(p, sx, sy, 28, GOLD_L)
    p.save('swollen_rice_stalks')


def make_sour_fruits_offering():
    """Ornate Thai golden phan tray overflowing with sour tamarind pods & bright oranges."""
    p = Pen()
    p.glow_circle(400, 760, 290, (255, 206, 98, 145), blur=58)
    # Footed golden offering tray (phan)
    p.poly([(255, 1055), (545, 1055), (470, 930), (330, 930)], GOLD_D, ol=10)
    p.poly([(135, 815), (665, 815), (565, 940), (235, 940)], GOLD, ol=11)
    # Bright plump Thai tangerines/oranges with green leaves
    for ox, oy, r in [(275, 760, 68), (400, 720, 74), (525, 760, 68), (340, 645, 62), (465, 650, 60)]:
        p.circle(ox, oy, r, ORANGE, ol=9)
        p.circle(ox - r * 0.25, oy - r * 0.25, r * 0.22, GOLD_L, ol=0)
    p.ellipse((400, 565, 475, 605), PADDY_G, ol=6)
    # Iconic curved brown tamarind pods piled along front!
    for tx, ty in [(235, 825), (365, 835), (510, 825)]:
        p.circle(tx - 38, ty, 30, TAMARIND, ol=8)
        p.circle(tx, ty + 8, 32, TAMARIND, ol=8)
        p.circle(tx + 38, ty, 30, TAMARIND, ol=8)
    for sx, sy in [(185, 550), (615, 550), (400, 465)]:
        draw_sparkle(p, sx, sy, 28, GOLD_L)
    p.save('sour_fruits_offering')


def make_vanity_gifts_offering():
    """Golden hand mirror, carved ivory comb & crystalline perfume bottle offered to Mae Phosop."""
    p = Pen()
    p.glow_circle(400, 700, 290, (255, 198, 224, 150), blur=58)
    # Low lacquered crimson tray
    p.poly([(115, 935), (685, 935), (635, 1045), (165, 1045)], CRIMSON, ol=11)
    p.line([(145, 975), (655, 975)], 14, GOLD, ol=0)
    # Left: ornate golden hand mirror
    p.line([(255, 945), (255, 765)], 28, GOLD_D, ol=8)
    p.circle(255, 655, 105, GOLD, ol=10)
    p.circle(255, 655, 82, SKY_B, ol=6)
    draw_sparkle(p, 228, 625, 32, WHITE)
    # Center: delicate traditional carved comb
    p.poly([(360, 795), (505, 795), (495, 845), (370, 845)], GOLD, ol=8)
    for tx in range(375, 496, 18):
        p.line([(tx, 842), (tx, 932)], 8, CREAM, ol=3)
    # Right: crystal lotus perfume bottle with golden stopper
    p.circle(585, 835, 76, LOTUS_P, ol=10)
    p.circle(565, 810, 20, WHITE, ol=0)
    p.poly([(560, 715), (610, 715), (602, 765), (568, 765)], GOLD, ol=7)
    p.circle(585, 695, 28, GOLD_L, ol=7)
    for sx, sy in [(415, 550), (635, 595), (185, 490)]:
        draw_sparkle(p, sx, sy, 28, GOLD_L)
    p.save('vanity_gifts_offering')


def make_farmers_bringing_gifts():
    p = Pen()
    p.glow_circle(400, 740, 260, (255, 218, 128, 95), blur=54)
    draw_thai_person(p, 265, 1085, scale=0.90, gender='m', top_col=INDIGO, top_d=INDIGO_D,
                     bot_col=CRIMSON, expr='smile', arms='gift', hat=True)
    draw_thai_person(p, 535, 1085, scale=0.88, gender='f', top_col=EMERALD, top_d=EMER_D,
                     bot_col=GOLD_D, expr='smile', arms='wai', hat=True)
    p.save('farmers_bringing_gifts')


def make_angry_shouting_farmer():
    p = Pen()
    p.glow_circle(400, 560, 250, (255, 108, 72, 115), blur=54)
    draw_thai_person(p, 400, 1085, scale=1.06, gender='m', top_col=CRIM_D, top_d=INK,
                     bot_col=SLATE, expr='angry', arms='yell', hat=False)
    # Jagged shock/noise lines radiating around angry shouting face
    for ang_deg in (-35, 0, 35, 145, 180, 215):
        a = math.radians(ang_deg)
        p.line([(400 + math.cos(a) * 145, 465 + math.sin(a) * 145),
                (400 + math.cos(a) * 235, 465 + math.sin(a) * 235)], 14, ORANGE, ol=4)
    p.save('angry_shouting_farmer')


def make_withered_harvest_fail():
    """Dry slumped brown rice stalks & empty cracked basket symbolizing failed harvest."""
    p = Pen()
    p.glow_circle(400, 820, 260, (128, 92, 68, 95), blur=54)
    for x0, dx in [(215, -65), (320, -35), (465, 45), (565, 75)]:
        p.line([(x0, 1065), (x0 + dx * 0.4, 780), (x0 + dx, 845)], 20, DRY_BR)
        p.ellipse((x0 + dx - 28, 825, x0 + dx + 28, 900), TAM_D, ol=7)
    # Empty overturned woven basket
    p.poly([(245, 920), (545, 920), (505, 1065), (285, 1065)], STRAW_D, ol=10)
    p.ellipse((245, 895, 545, 955), INK, ol=7)
    p.save('withered_harvest_fail')


def make_farmer_apologize_harvest():
    p = Pen()
    p.glow_circle(400, 740, 240, (255, 224, 134, 95), blur=52)
    draw_thai_person(p, 400, 1085, scale=1.06, gender='m', top_col=INDIGO, top_d=INDIGO_D,
                     bot_col=EMERALD, expr='smile', arms='sickle_apology', hat=True)
    p.save('farmer_apologize_harvest')


def make_farmer_whisper_invite():
    p = Pen()
    p.glow_circle(400, 740, 260, (255, 218, 126, 105), blur=54)
    draw_thai_person(p, 275, 1085, scale=0.90, gender='f', top_col=LOTUS_D, top_d=CRIM_D,
                     bot_col=INDIGO, expr='smile', arms='wai', hat=True)
    draw_thai_person(p, 525, 1085, scale=0.90, gender='m', top_col=INDIGO, top_d=INDIGO_D,
                     bot_col=CRIMSON, expr='smile', arms='wai', hat=True)
    p.save('farmer_whisper_invite')


def make_abundant_rice_barn():
    """Overflowing golden sacks of rice & happy grateful family beside full barn."""
    p = Pen()
    p.glow_circle(400, 760, 290, (255, 216, 94, 135), blur=58)
    for sx, sy in [(255, 920), (545, 920), (400, 965)]:
        p.ellipse((sx - 125, sy - 145, sx + 125, sy + 125), STRAW, ol=11)
        p.line([(sx - 42, sy - 125), (sx + 42, sy - 125)], 14, CRIMSON, ol=5)
    draw_rice_sheaf(p, 400, 685, scale=1.25, tilt=0.0)
    for sx, sy in [(185, 520), (615, 520), (400, 400)]:
        draw_sparkle(p, sx, sy, 28, GOLD_L)
    p.save('abundant_rice_barn')


def make_child_respect_rice():
    p = Pen()
    p.glow_circle(400, 720, 250, (255, 224, 146, 100), blur=52)
    draw_thai_person(p, 265, 1085, scale=0.92, gender='f', top_col=EMERALD, top_d=EMER_D,
                     bot_col=CRIMSON, expr='smile', arms='bowl')
    draw_thai_person(p, 530, 1085, scale=0.96, gender='m', top_col=GOLD, top_d=GOLD_D,
                     bot_col=INDIGO, expr='smile', arms='wai', child=True)
    p.save('child_respect_rice')


def make_single_grain_warning():
    """A single luminous sacred rice grain on the floor with a halted sandal stepping back respectfully."""
    p = Pen()
    p.glow_circle(400, 860, 250, (255, 220, 108, 155), blur=56)
    # Huge crisp gleaming white-gold single rice grain centered below
    p.ellipse((325, 815, 475, 915), WHITE, ol=11)
    p.ellipse((355, 838, 440, 876), GOLD_L, ol=0)
    draw_sparkle(p, 400, 745, 36, GOLD_L)
    draw_sparkle(p, 285, 820, 24, WHITE)
    draw_sparkle(p, 515, 820, 24, WHITE)
    # Person pointing down respectfully from above
    draw_thai_person(p, 400, 760, scale=0.72, gender='f', top_col=INDIGO, top_d=INDIGO_D,
                     bot_col=CRIMSON, expr='sad', arms='point_down')
    p.save('single_grain_warning')


def make_family_wai_meal():
    """Modern Thai/Lao family pressing palms together in warm wai before steaming bowls of rice."""
    p = Pen()
    p.glow_circle(400, 700, 285, (255, 218, 124, 125), blur=56)
    draw_thai_person(p, 255, 1085, scale=0.90, gender='m', top_col=INDIGO, top_d=INDIGO_D,
                     bot_col=SLATE, expr='smile', arms='wai')
    draw_thai_person(p, 545, 1085, scale=0.88, gender='f', top_col=MARIGOLD, top_d=GOLD_D,
                     bot_col=CRIMSON, expr='smile', arms='wai')
    # Steaming rice bowl between them
    p.ellipse((330, 955, 470, 1020), WHITE, ol=8)
    p.poly([(320, 988), (480, 988), (455, 1055), (345, 1055)], GOLD, ol=9)
    p.save('family_wai_meal')


def make_gratitude_rice_bowl():
    """Warm glowing steaming bowl of jasmine rice cradled in gentle grateful hands."""
    p = Pen()
    draw_thai_halo(p, 400, 610, r=245, col=(255, 218, 102, 165))
    # Rising gentle steam curls
    for sx in (340, 400, 460):
        p.line([(sx, 625), (sx - 18, 530), (sx + 16, 445)], 14, WHITE, ol=0)
    # Plump heaped white rice & golden bowl
    p.ellipse((205, 650, 595, 845), WHITE, ol=11)
    p.poly([(180, 760), (620, 760), (545, 935), (255, 935)], GOLD, ol=11)
    p.line([(215, 825), (585, 825)], 14, CRIMSON, ol=0)
    # Gentle supportive hands underneath
    p.ellipse((155, 895, 385, 1015), SKIN, ol=10)
    p.ellipse((415, 895, 645, 1015), SKIN, ol=10)
    for sx, sy in [(175, 480), (625, 480), (400, 365)]:
        draw_sparkle(p, sx, sy, 30, GOLD_L)
    p.save('gratitude_rice_bowl')


if __name__ == '__main__':
    print('Drawing 22 Mae Phosop 2D cut-out sprites ->', OUT)
    make_sacred_rice_soul()
    make_maephosop_reveal()
    make_maephosop_ancient()
    make_maephosop_silk_grace()
    make_maephosop_pregnant()
    make_maephosop_shy()
    make_maephosop_fleeing()
    make_maephosop_blessing_home()
    make_rice_bundle_hero()
    make_swollen_rice_stalks()
    make_sour_fruits_offering()
    make_vanity_gifts_offering()
    make_farmers_bringing_gifts()
    make_angry_shouting_farmer()
    make_withered_harvest_fail()
    make_farmer_apologize_harvest()
    make_farmer_whisper_invite()
    make_abundant_rice_barn()
    make_child_respect_rice()
    make_single_grain_warning()
    make_family_wai_meal()
    make_gratitude_rice_bowl()
    print('DONE: 22 sprites saved in', OUT)
