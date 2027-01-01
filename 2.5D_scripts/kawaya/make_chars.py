"""Draw all 22 hand-crafted 2D cut-out sprites (transparent PNGs) for Kawaya-no-kami — Shinto Toilet God.
Japanese folklore ukiyo-e / storybook cut-out style: crisp dark ink outlines, radiant vermilion-gold
Shinto robes (kariginu), sakura petals, serene guardian spirits, Edo kimono villagers, glowing baby
blessing, festive kagami-mochi New Year's Eve ritual, and playful modern spotless restroom finale.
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

INK       = (22, 18, 28, 255)
SKIN      = (248, 214, 186, 255)
SKIN_D    = (216, 174, 144, 255)
HAIR      = (26, 24, 36, 255)
WHITE     = (252, 249, 244, 255)
CREAM     = (244, 232, 206, 255)
GOLD      = (250, 200, 68, 255)
GOLD_D    = (196, 140, 30, 255)
GOLD_L    = (255, 240, 168, 255)
VERMILION = (218, 54, 44, 255)
VERM_D    = (148, 28, 26, 255)
INDIGO    = (44, 66, 114, 255)
INDIGO_D  = (26, 40, 76, 255)
TEAL      = (58, 144, 134, 255)
TEAL_D    = (34, 96, 90, 255)
SAKURA    = (250, 178, 198, 255)
SAKURA_D  = (214, 118, 148, 255)
PURPLE    = (108, 72, 148, 255)
PURPLE_D  = (68, 42, 102, 255)
STRAW     = (228, 196, 124, 255)
BROWN     = (132, 82, 46, 255)
BROWN_D   = (82, 48, 26, 255)
SKY_B     = (118, 198, 238, 255)
SKY_D     = (64, 142, 192, 255)
SLATE     = (94, 98, 114, 255)
SLATE_D   = (52, 56, 70, 255)
MINT      = (162, 224, 202, 255)
FLAME     = (255, 144, 38, 255)
SHADOW_P  = (58, 44, 84, 255)
MUD       = (116, 86, 56, 255)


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


def draw_sakura(p, cx, cy, r=20):
    for i in range(5):
        a = i * 2 * math.pi / 5 - math.pi / 2
        p.circle(cx + math.cos(a) * r, cy + math.sin(a) * r, r * 0.72, SAKURA, ol=3)
    p.circle(cx, cy, r * 0.42, GOLD, ol=0)


def draw_shinto_halo(p, cx, cy, r=225, col=(255, 218, 118, 165)):
    p.glow_circle(cx, cy, r * 1.45, col, blur=56)
    for i in range(16):
        ang = i * 2 * math.pi / 16
        x0, y0 = cx + math.cos(ang) * r * 0.80, cy + math.sin(ang) * r * 0.80
        x1, y1 = cx + math.cos(ang) * r * 1.18, cy + math.sin(ang) * r * 1.18
        p.line([(x0, y0), (x1, y1)], 6, GOLD_L, ol=0)
    p.arc((cx - r, cy - r, cx + r, cy + r), 0, 360, w=12, fill=GOLD)
    p.arc((cx - r * 0.85, cy - r * 0.85, cx + r * 0.85, cy + r * 0.85), 0, 360, w=6, fill=WHITE)


def draw_gohei(p, x0, y0, x1, y1, scale=1.0):
    """Sacred Japanese Shinto purification wand (gohei) with zigzag white paper streamers."""
    p.line([(x0, y0), (x1, y1)], int(16 * scale), BROWN, ol=6)
    # Zigzag shide paper strips hanging from top (x1, y1)
    for side in (-1, 1):
        pts = [
            (x1, y1),
            (x1 + 38 * side * scale, y1 + 18 * scale),
            (x1 + 16 * side * scale, y1 + 48 * scale),
            (x1 + 52 * side * scale, y1 + 78 * scale),
            (x1 + 26 * side * scale, y1 + 116 * scale),
            (x1 + 56 * side * scale, y1 + 148 * scale),
            (x1 + 22 * side * scale, y1 + 158 * scale),
            (x1 + 2 * side * scale,  y1 + 114 * scale),
            (x1 + 22 * side * scale, y1 + 78 * scale),
            (x1 - 4 * side * scale,  y1 + 44 * scale),
        ]
        p.poly(pts, WHITE, ol=int(6 * scale))


def draw_kagami_mochi(p, cx, cy, scale=1.0):
    """Traditional Japanese New Year rice-cake stack (kagami-mochi) on wooden stand with orange."""
    s = scale
    # Wooden sanpo offering stand
    p.poly([(cx - 125 * s, cy + 45 * s), (cx + 125 * s, cy + 45 * s),
            (cx + 95 * s, cy + 120 * s), (cx - 95 * s, cy + 120 * s)], CREAM, ol=8)
    p.poly([(cx - 155 * s, cy + 20 * s), (cx + 155 * s, cy + 20 * s),
            (cx + 135 * s, cy + 52 * s), (cx - 135 * s, cy + 52 * s)], STRAW, ol=9)
    # Bottom & top plump white mochi cakes
    p.ellipse((cx - 115 * s, cy - 48 * s, cx + 115 * s, cy + 32 * s), WHITE, ol=9)
    p.ellipse((cx - 82 * s, cy - 102 * s, cx + 82 * s, cy - 32 * s), WHITE, ol=9)
    # Daidai tangerine on top + green leaf
    p.circle(cx, cy - 118 * s, 30 * s, FLAME, ol=7)
    p.ellipse((cx + 8 * s, cy - 160 * s, cx + 52 * s, cy - 136 * s), TEAL, ol=5)


def draw_japanese_person(p, cx, y_feet, scale=1.0, role='m', robe_col=INDIGO, robe_d=INDIGO_D,
                         obi_col=GOLD, expr='neutral', arms='down', hat=None, flip=1, modern=False):
    """Expressive Japanese character in kimono / Shinto robe / modern casual wear."""
    s = flip
    sc = scale
    head_y = y_feet - 620 * sc

    if modern:
        # Modern casual traveler/homeowner (jeans + sweater)
        p.ellipse((cx - 82 * sc, y_feet - 36 * sc, cx - 18 * sc, y_feet + 6 * sc), SLATE_D, ol=8)
        p.ellipse((cx + 18 * sc, y_feet - 36 * sc, cx + 82 * sc, y_feet + 6 * sc), SLATE_D, ol=8)
        p.poly([(cx - 72 * sc, y_feet - 340 * sc), (cx - 10 * sc, y_feet - 340 * sc),
                (cx - 22 * sc, y_feet - 28 * sc), (cx - 76 * sc, y_feet - 28 * sc)], INDIGO, ol=10)
        p.poly([(cx + 10 * sc, y_feet - 340 * sc), (cx + 72 * sc, y_feet - 340 * sc),
                (cx + 76 * sc, y_feet - 28 * sc), (cx + 22 * sc, y_feet - 28 * sc)], INDIGO, ol=10)
        p.poly([(cx - 96 * sc, y_feet - 525 * sc), (cx + 96 * sc, y_feet - 525 * sc),
                (cx + 88 * sc, y_feet - 315 * sc), (cx - 88 * sc, y_feet - 315 * sc)], robe_col, ol=11)
    else:
        # Sandals / tabi socks
        p.ellipse((cx - 82 * sc, y_feet - 36 * sc, cx - 18 * sc, y_feet + 6 * sc), WHITE, ol=8)
        p.ellipse((cx + 18 * sc, y_feet - 36 * sc, cx + 82 * sc, y_feet + 6 * sc), WHITE, ol=8)
        # Flowing Japanese kimono or Shinto hakama skirt
        skirt_w = 148 if role in ('deity', 'f', 'pregnant') else 118
        p.poly([
            (cx - 88 * sc, y_feet - 420 * sc),
            (cx + 88 * sc, y_feet - 420 * sc),
            (cx + skirt_w * sc, y_feet - 22 * sc),
            (cx - skirt_w * sc, y_feet - 22 * sc),
        ], robe_col if role != 'deity' else VERMILION, ol=11)
        p.line([(cx - 32 * sc, y_feet - 390 * sc), (cx - 48 * sc, y_feet - 38 * sc)], int(7 * sc), robe_d, ol=0)
        p.line([(cx + 32 * sc, y_feet - 390 * sc), (cx + 48 * sc, y_feet - 38 * sc)], int(7 * sc), robe_d, ol=0)

        # Upper kimono / Shinto kariginu robe
        p.poly([
            (cx - 102 * sc, y_feet - 530 * sc),
            (cx + 102 * sc, y_feet - 530 * sc),
            (cx + 110 * sc, y_feet - 375 * sc),
            (cx - 110 * sc, y_feet - 375 * sc),
        ], WHITE if role == 'deity' else robe_col, ol=11)

        # Iconic Y-shaped kimono collar (eri)
        p.poly([(cx - 46 * sc, y_feet - 534 * sc), (cx + 46 * sc, y_feet - 534 * sc),
                (cx, y_feet - 445 * sc)], GOLD if role == 'deity' else WHITE, ol=7)

        # Obi waist sash
        p.poly([(cx - 104 * sc, y_feet - 418 * sc), (cx + 104 * sc, y_feet - 418 * sc),
                (cx + 108 * sc, y_feet - 352 * sc), (cx - 108 * sc, y_feet - 352 * sc)], obi_col, ol=9)

        if role == 'pregnant':
            # Gentle rounded maternity bump wrapped in white maternity sash (iwata-obi)
            p.ellipse((cx - 88 * sc, y_feet - 420 * sc, cx + 96 * sc, y_feet - 255 * sc), robe_col, ol=10)
            p.line([(cx - 82 * sc, y_feet - 365 * sc), (cx + 88 * sc, y_feet - 365 * sc)], int(28 * sc), WHITE, ol=6)

    # Arms & Props
    sh_y = y_feet - 500 * sc
    sleeve_col = WHITE if role == 'deity' else robe_col
    if arms == 'gohei':
        p.line([(cx - 90 * sc, sh_y), (cx - 165 * sc, sh_y + 65 * sc)], int(54 * sc), sleeve_col)
        p.line([(cx + 90 * sc, sh_y), (cx + 165 * sc, sh_y - 35 * sc)], int(54 * sc), sleeve_col)
        p.circle(cx - 170 * sc, sh_y + 72 * sc, 26 * sc, SKIN, ol=8)
        p.circle(cx + 172 * sc, sh_y - 42 * sc, 26 * sc, SKIN, ol=8)
        draw_gohei(p, cx + 172 * sc, sh_y + 42 * sc, cx + 195 * sc, sh_y - 230 * sc, scale=sc)
    elif arms == 'mirror':
        p.line([(cx - 90 * sc, sh_y), (cx - 155 * sc, sh_y + 45 * sc)], int(52 * sc), sleeve_col)
        p.line([(cx + 90 * sc, sh_y), (cx + 165 * sc, sh_y - 30 * sc)], int(52 * sc), sleeve_col)
        p.circle(cx + 175 * sc, sh_y - 35 * sc, 26 * sc, SKIN, ol=8)
        # Sacred golden hand mirror (yata-no-kagami beauty emblem)
        mx, my = cx + 185 * sc, sh_y - 125 * sc
        p.glow_circle(mx, my, 95 * sc, (255, 212, 168, 155), blur=30)
        p.line([(cx + 175 * sc, sh_y - 35 * sc), (mx, my + 55 * sc)], int(18 * sc), GOLD_D, ol=6)
        p.circle(mx, my, 64 * sc, GOLD, ol=9)
        p.circle(mx, my, 48 * sc, SKY_B, ol=5)
        draw_sparkle(p, mx - 12 * sc, my - 12 * sc, 24 * sc, WHITE)
    elif arms == 'scrub':
        p.line([(cx - 88 * sc, sh_y), (cx - 45 * sc, sh_y + 92 * sc)], int(46 * sc), sleeve_col)
        p.line([(cx + 88 * sc, sh_y), (cx + 135 * sc, sh_y + 95 * sc)], int(46 * sc), sleeve_col)
        # Wooden scrub brush & foamy bubbles
        p.line([(cx - 35 * sc, sh_y + 102 * sc), (cx + 175 * sc, y_feet - 125 * sc)], int(16 * sc), BROWN, ol=6)
        p.ellipse((cx + 125 * sc, y_feet - 165 * sc, cx + 225 * sc, y_feet - 95 * sc), STRAW, ol=8)
        for bx, by, br in [(195, -185, 22), (242, -145, 18), (155, -210, 14)]:
            p.circle(cx + bx * sc, y_feet + by * sc, br * sc, WHITE, ol=4)
        p.circle(cx - 40 * sc, sh_y + 96 * sc, 24 * sc, SKIN, ol=7)
        p.circle(cx + 138 * sc, sh_y + 96 * sc, 24 * sc, SKIN, ol=7)
    elif arms == 'baby':
        p.line([(cx - 88 * sc, sh_y), (cx - 35 * sc, sh_y + 95 * sc)], int(48 * sc), sleeve_col)
        p.line([(cx + 88 * sc, sh_y), (cx + 35 * sc, sh_y + 95 * sc)], int(48 * sc), sleeve_col)
        # Glowing happy swaddled baby in sakura-gold kimono blanket!
        by = sh_y + 88 * sc
        p.glow_circle(cx, by, 118 * sc, (255, 222, 148, 155), blur=34)
        p.ellipse((cx - 95 * sc, by - 25 * sc, cx + 95 * sc, by + 72 * sc), SAKURA, ol=9)
        p.circle(cx - 42 * sc, by - 8 * sc, 44 * sc, SKIN, ol=8)
        p.arc((cx - 60 * sc, by - 20 * sc, cx - 42 * sc, by - 6 * sc), 190, 350, w=int(6 * sc), fill=INK)
        p.arc((cx - 38 * sc, by - 20 * sc, cx - 20 * sc, by - 6 * sc), 190, 350, w=int(6 * sc), fill=INK)
        p.arc((cx - 52 * sc, by + 2 * sc, cx - 28 * sc, by + 20 * sc), 15, 165, w=int(6 * sc), fill=INK)
        p.circle(cx - 62 * sc, by + 4 * sc, 9 * sc, (248, 142, 152, 175), ol=0)
        p.circle(cx - 18 * sc, by + 4 * sc, 9 * sc, (248, 142, 152, 175), ol=0)
    elif arms == 'prayer':
        p.line([(cx - 88 * sc, sh_y), (cx - 26 * sc, sh_y + 82 * sc)], int(46 * sc), sleeve_col)
        p.line([(cx + 88 * sc, sh_y), (cx + 26 * sc, sh_y + 82 * sc)], int(46 * sc), sleeve_col)
        p.ellipse((cx - 34 * sc, sh_y + 46 * sc, cx + 34 * sc, sh_y + 110 * sc), SKIN, ol=8)
    elif arms == 'laugh':
        p.line([(cx - 88 * sc, sh_y), (cx - 155 * sc, sh_y - 45 * sc)], int(44 * sc), sleeve_col)
        p.line([(cx + 88 * sc, sh_y), (cx + 155 * sc, sh_y - 60 * sc)], int(44 * sc), sleeve_col)
        p.circle(cx - 165 * sc, sh_y - 55 * sc, 25 * sc, SKIN, ol=8)
        p.circle(cx + 165 * sc, sh_y - 70 * sc, 25 * sc, SKIN, ol=8)
    elif arms == 'candle':
        p.line([(cx - 88 * sc, sh_y), (cx - 48 * sc, sh_y + 85 * sc)], int(46 * sc), sleeve_col)
        p.line([(cx + 88 * sc, sh_y), (cx + 125 * sc, sh_y + 20 * sc)], int(46 * sc), sleeve_col)
        # Tall glowing Japanese warosoku candle in hand
        kx, ky = cx + 135 * sc, sh_y + 12 * sc
        p.glow_circle(kx, ky - 82 * sc, 95 * sc, (255, 198, 72, 165), blur=30)
        p.poly([(kx - 14 * sc, ky + 12 * sc), (kx + 14 * sc, ky + 12 * sc),
                (kx + 18 * sc, ky - 65 * sc), (kx - 18 * sc, ky - 65 * sc)], WHITE, ol=6)
        p.poly([(kx, ky - 122 * sc), (kx + 22 * sc, ky - 78 * sc), (kx, ky - 62 * sc), (kx - 22 * sc, ky - 78 * sc)], FLAME, ol=5)
        p.circle(kx, ky + 14 * sc, 24 * sc, SKIN, ol=7)
    elif arms == 'mochi_eat':
        p.line([(cx - 88 * sc, sh_y), (cx - 65 * sc, sh_y + 88 * sc)], int(46 * sc), sleeve_col)
        p.line([(cx + 88 * sc, sh_y), (cx + 42 * sc, sh_y + 24 * sc)], int(46 * sc), sleeve_col)
        p.ellipse((cx + 8 * sc, sh_y - 12 * sc, cx + 68 * sc, sh_y + 32 * sc), WHITE, ol=7)
        p.circle(cx + 48 * sc, sh_y + 26 * sc, 24 * sc, SKIN, ol=7)
    elif arms == 'stern_mop':
        # Stern god crossing one arm and pointing with golden gohei / brush!
        p.line([(cx - 90 * sc, sh_y), (cx - 12 * sc, sh_y + 88 * sc)], int(54 * sc), sleeve_col)
        p.line([(cx + 90 * sc, sh_y), (cx + 185 * sc, sh_y + 20 * sc)], int(54 * sc), sleeve_col)
        p.circle(cx + 195 * sc, sh_y + 22 * sc, 28 * sc, SKIN, ol=8)
    elif arms == 'shrug':
        p.line([(cx - 88 * sc, sh_y), (cx - 155 * sc, sh_y + 35 * sc)], int(42 * sc), sleeve_col)
        p.line([(cx + 88 * sc, sh_y), (cx + 155 * sc, sh_y + 35 * sc)], int(42 * sc), sleeve_col)
        p.circle(cx - 165 * sc, sh_y + 38 * sc, 24 * sc, SKIN, ol=7)
        p.circle(cx + 165 * sc, sh_y + 38 * sc, 24 * sc, SKIN, ol=7)
    else:
        p.line([(cx - 88 * sc, sh_y), (cx - 108 * sc, sh_y + 115 * sc)], int(46 * sc), sleeve_col)
        p.line([(cx + 88 * sc, sh_y), (cx + 108 * sc, sh_y + 115 * sc)], int(46 * sc), sleeve_col)
        p.circle(cx - 110 * sc, sh_y + 125 * sc, 24 * sc, SKIN, ol=7)
        p.circle(cx + 110 * sc, sh_y + 125 * sc, 24 * sc, SKIN, ol=7)

    # Head
    p.circle(cx, head_y, 92 * sc, SKIN, ol=11)

    # Hair & Headdress
    if role == 'deity' or hat == 'eboshi':
        # Traditional Shinto tall black lacquered Eboshi cap with gold cord
        p.poly([(cx - 90 * sc, head_y - 22 * sc), (cx - 76 * sc, head_y - 88 * sc),
                (cx + 76 * sc, head_y - 88 * sc), (cx + 90 * sc, head_y - 22 * sc),
                (cx, head_y - 52 * sc)], HAIR, ol=0)
        p.poly([
            (cx - 66 * sc, head_y - 68 * sc),
            (cx - 52 * sc, head_y - 196 * sc),
            (cx + 38 * sc, head_y - 216 * sc),
            (cx + 66 * sc, head_y - 68 * sc),
        ], (28, 26, 38, 255), ol=10)
        p.line([(cx - 66 * sc, head_y - 72 * sc), (cx + 66 * sc, head_y - 72 * sc)], int(14 * sc), GOLD, ol=4)
        # Serene white Shinto spirit beard / flowing wisps if deity
        if role == 'deity':
            p.poly([(cx - 32 * sc, head_y + 68 * sc), (cx + 32 * sc, head_y + 68 * sc),
                    (cx + 14 * sc, head_y + 146 * sc), (cx - 14 * sc, head_y + 146 * sc)], WHITE, ol=7)
    elif role in ('f', 'pregnant'):
        # Traditional Japanese Shimada bun + sakura hairpin (kanzashi)
        p.circle(cx, head_y - 102 * sc, 42 * sc, HAIR, ol=9)
        p.circle(cx - 68 * sc, head_y - 36 * sc, 34 * sc, HAIR, ol=7)
        p.circle(cx + 68 * sc, head_y - 36 * sc, 34 * sc, HAIR, ol=7)
        p.poly([(cx - 92 * sc, head_y - 12 * sc), (cx - 72 * sc, head_y - 84 * sc),
                (cx + 72 * sc, head_y - 84 * sc), (cx + 92 * sc, head_y - 12 * sc),
                (cx, head_y - 44 * sc)], HAIR, ol=0)
        draw_sakura(p, cx + 44 * sc, head_y - 98 * sc, 16 * sc)
    else:
        # Japanese chonmage / modern short hair
        p.poly([(cx - 92 * sc, head_y - 18 * sc), (cx - 84 * sc, head_y - 92 * sc),
                (cx + 84 * sc, head_y - 92 * sc), (cx + 92 * sc, head_y - 18 * sc),
                (cx, head_y - 50 * sc)], HAIR, ol=0)
        if not modern:
            p.ellipse((cx - 24 * sc, head_y - 126 * sc, cx + 24 * sc, head_y - 78 * sc), HAIR, ol=8)

    # Facial expressions
    exL, exR, ey = cx - 32 * sc, cx + 32 * sc, head_y - 2 * sc
    if expr == 'smile' or expr == 'serene':
        p.arc((exL - 16 * sc, ey - 12 * sc, exL + 16 * sc, ey + 14 * sc), 190, 350, w=int(8 * sc), fill=INK)
        p.arc((exR - 16 * sc, ey - 12 * sc, exR + 16 * sc, ey + 14 * sc), 190, 350, w=int(8 * sc), fill=INK)
        p.arc((cx - 24 * sc, head_y + 18 * sc, cx + 24 * sc, head_y + 52 * sc), 15, 165, w=int(8 * sc), fill=INK)
        p.circle(exL - 14 * sc, ey + 24 * sc, 14 * sc, (248, 152, 162, 150), ol=0)
        p.circle(exR + 14 * sc, ey + 24 * sc, 14 * sc, (248, 152, 162, 150), ol=0)
    elif expr == 'laugh':
        p.arc((exL - 16 * sc, ey - 12 * sc, exL + 16 * sc, ey + 14 * sc), 190, 350, w=int(9 * sc), fill=INK)
        p.arc((exR - 16 * sc, ey - 12 * sc, exR + 16 * sc, ey + 14 * sc), 190, 350, w=int(9 * sc), fill=INK)
        p.ellipse((cx - 26 * sc, head_y + 18 * sc, cx + 26 * sc, head_y + 58 * sc), VERM_D, ol=6)
    elif expr == 'stern':
        p.line([(exL - 18 * sc, ey - 20 * sc), (exL + 16 * sc, ey - 8 * sc)], int(9 * sc), INK, ol=0)
        p.line([(exR + 18 * sc, ey - 20 * sc), (exR - 16 * sc, ey - 8 * sc)], int(9 * sc), INK, ol=0)
        p.circle(exL, ey + 4 * sc, 12 * sc, GOLD, ol=5)
        p.circle(exR, ey + 4 * sc, 12 * sc, GOLD, ol=5)
        p.circle(exL, ey + 4 * sc, 5 * sc, INK, ol=0)
        p.circle(exR, ey + 4 * sc, 5 * sc, INK, ol=0)
        p.line([(cx - 20 * sc, head_y + 40 * sc), (cx + 20 * sc, head_y + 40 * sc)], int(8 * sc), INK, ol=0)
    elif expr == 'worried' or expr == 'sad':
        p.line([(exL - 16 * sc, ey - 6 * sc), (exL + 14 * sc, ey - 18 * sc)], int(8 * sc), INK, ol=0)
        p.line([(exR + 16 * sc, ey - 6 * sc), (exR - 14 * sc, ey - 18 * sc)], int(8 * sc), INK, ol=0)
        p.circle(exL, ey + 6 * sc, 10 * sc, INK, ol=0)
        p.circle(exR, ey + 6 * sc, 10 * sc, INK, ol=0)
        p.arc((cx - 22 * sc, head_y + 34 * sc, cx + 22 * sc, head_y + 62 * sc), 195, 345, w=int(8 * sc), fill=INK)
    elif expr == 'shock':
        p.circle(exL, ey, 19 * sc, WHITE, ol=6)
        p.circle(exR, ey, 19 * sc, WHITE, ol=6)
        p.circle(exL, ey, 7 * sc, INK, ol=0)
        p.circle(exR, ey, 7 * sc, INK, ol=0)
        p.ellipse((cx - 18 * sc, head_y + 24 * sc, cx + 18 * sc, head_y + 56 * sc), VERM_D, ol=6)
    else:
        p.circle(exL, ey, 11 * sc, INK, ol=0)
        p.circle(exR, ey, 11 * sc, INK, ol=0)
        p.arc((cx - 18 * sc, head_y + 24 * sc, cx + 18 * sc, head_y + 46 * sc), 15, 165, w=int(7 * sc), fill=INK)


# ==============================================================================
# BUILD ALL 22 SPRITES
# ==============================================================================
def make_nature_kami_trio():
    """Three glowing Shinto nature spirits (Mountain, River, Tree kami) floating over Japan."""
    p = Pen()
    p.glow_circle(210, 660, 175, (148, 224, 178, 130), blur=46)
    p.glow_circle(400, 560, 195, (132, 208, 255, 140), blur=48)
    p.glow_circle(590, 660, 175, (255, 186, 208, 135), blur=46)
    # Mountain spirit (left, green)
    p.ellipse((115, 560, 305, 860), TEAL, ol=10)
    p.circle(210, 540, 74, WHITE, ol=9)
    p.arc((182, 526, 202, 544), 190, 350, w=7, fill=INK)
    p.arc((218, 526, 238, 544), 190, 350, w=7, fill=INK)
    # River spirit (center, sky blue)
    p.ellipse((295, 455, 505, 815), SKY_B, ol=10)
    p.circle(400, 435, 82, WHITE, ol=9)
    p.arc((368, 420, 390, 438), 190, 350, w=7, fill=INK)
    p.arc((410, 420, 432, 438), 190, 350, w=7, fill=INK)
    # Tree/Sakura spirit (right, blossom pink)
    p.ellipse((495, 560, 685, 860), SAKURA, ol=10)
    p.circle(590, 540, 74, WHITE, ol=9)
    p.arc((562, 526, 582, 544), 190, 350, w=7, fill=INK)
    p.arc((598, 526, 618, 544), 190, 350, w=7, fill=INK)
    for sx, sy in [(185, 420), (400, 290), (615, 420)]:
        draw_sakura(p, sx, sy, 22)
    p.save('nature_kami_trio')


def make_kawaya_deity_reveal():
    p = Pen()
    draw_shinto_halo(p, 400, 470, r=245, col=(255, 218, 108, 175))
    for sx, sy in [(150, 360), (650, 340), (140, 660), (660, 640)]:
        draw_sparkle(p, sx, sy, 32, GOLD_L)
    draw_japanese_person(p, 385, 1085, scale=1.06, role='deity', robe_col=WHITE, robe_d=VERM_D,
                         obi_col=GOLD, expr='serene', arms='gohei')
    p.save('kawaya_deity_reveal')


def make_kawaya_beauty_mirror():
    p = Pen()
    draw_shinto_halo(p, 400, 480, r=230, col=(255, 192, 214, 160))
    for sx, sy in [(150, 340), (630, 300), (175, 680), (645, 680), (240, 220)]:
        draw_sakura(p, sx, sy, 20)
    draw_japanese_person(p, 375, 1085, scale=1.06, role='deity', robe_col=WHITE, robe_d=VERM_D,
                         obi_col=GOLD, expr='smile', arms='mirror')
    p.save('kawaya_beauty_mirror')


def make_kawaya_protector_glow():
    p = Pen()
    draw_shinto_halo(p, 400, 500, r=240, col=(142, 214, 255, 160))
    p.glow_circle(400, 740, 280, (255, 224, 128, 115), blur=58)
    draw_japanese_person(p, 385, 1085, scale=1.08, role='deity', robe_col=WHITE, robe_d=VERM_D,
                         obi_col=GOLD, expr='serene', arms='gohei')
    p.save('kawaya_protector_glow')


def make_kawaya_blessing_aura():
    p = Pen()
    draw_shinto_halo(p, 400, 490, r=235, col=(255, 204, 220, 170))
    for sx, sy in [(165, 390), (635, 390), (210, 650), (590, 650)]:
        draw_sakura(p, sx, sy, 22)
        draw_sparkle(p, sx + 35, sy - 35, 20, GOLD_L)
    draw_japanese_person(p, 400, 1085, scale=1.06, role='deity', robe_col=WHITE, robe_d=VERM_D,
                         obi_col=GOLD, expr='smile', arms='prayer')
    p.save('kawaya_blessing_aura')


def make_kawaya_watching_stern():
    """Playful/stern Kawaya-no-kami watching closely with gleaming golden eyes over a messy bathroom!"""
    p = Pen()
    p.glow_circle(400, 540, 280, (255, 198, 72, 130), blur=58)
    draw_japanese_person(p, 385, 1085, scale=1.10, role='deity', robe_col=WHITE, robe_d=VERM_D,
                         obi_col=GOLD, expr='stern', arms='stern_mop')
    # Dramatic gold eye glints
    draw_sparkle(p, 345, 405, 26, GOLD_L)
    draw_sparkle(p, 425, 405, 26, GOLD_L)
    p.save('kawaya_watching_stern')


def make_kawaya_clean_grace():
    p = Pen()
    draw_shinto_halo(p, 400, 480, r=230, col=(162, 232, 214, 150))
    for sx, sy in [(155, 380), (645, 380), (210, 670), (590, 670), (400, 200)]:
        draw_sparkle(p, sx, sy, 28, WHITE)
    draw_japanese_person(p, 385, 1085, scale=1.06, role='deity', robe_col=WHITE, robe_d=VERM_D,
                         obi_col=GOLD, expr='serene', arms='gohei')
    p.save('kawaya_clean_grace')


def make_villager_laugh_joke():
    p = Pen()
    draw_japanese_person(p, 400, 1085, scale=1.06, role='m', robe_col=INDIGO, robe_d=INDIGO_D,
                         obi_col=STRAW, expr='laugh', arms='laugh')
    p.save('villager_laugh_joke')


def make_villager_respect_bow():
    p = Pen()
    p.glow_circle(400, 720, 240, (255, 218, 128, 85), blur=52)
    draw_japanese_person(p, 265, 1085, scale=0.88, role='m', robe_col=INDIGO, robe_d=INDIGO_D,
                         obi_col=GOLD, expr='serene', arms='prayer')
    draw_japanese_person(p, 535, 1085, scale=0.86, role='f', robe_col=SAKURA_D, robe_d=VERM_D,
                         obi_col=GOLD, expr='serene', arms='prayer')
    p.save('villager_respect_bow')


def make_dark_shadow_spirits():
    """Eerie dark mist yokai shadows lurking around an ancient dark unlit outhouse."""
    p = Pen()
    p.glow_circle(400, 700, 290, (92, 62, 138, 140), blur=62)
    for cx, cy, rx, ry in [(260, 760, 125, 220), (540, 780, 125, 200), (400, 680, 165, 275)]:
        p.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), SHADOW_P, ol=11)
    # Glowing eerie violet-amber eyes peering from the shadows
    for exL, exR, ey in [(355, 445, 575), (230, 290, 695), (510, 570, 710)]:
        p.glow_circle((exL + exR) / 2, ey, 65, (255, 166, 78, 115), blur=22)
        p.ellipse((exL - 18, ey - 10, exL + 18, ey + 10), GOLD, ol=4)
        p.ellipse((exR - 18, ey - 10, exR + 18, ey + 10), GOLD, ol=4)
    p.save('dark_shadow_spirits')


def make_mother_expectant():
    p = Pen()
    p.glow_circle(400, 700, 250, (255, 204, 218, 115), blur=56)
    draw_japanese_person(p, 400, 1085, scale=1.06, role='pregnant', robe_col=SAKURA, robe_d=SAKURA_D,
                         obi_col=GOLD, expr='smile', arms='prayer')
    p.save('mother_expectant')


def make_mother_scrubbing():
    p = Pen()
    p.glow_circle(400, 780, 260, (172, 234, 248, 115), blur=54)
    draw_japanese_person(p, 365, 1085, scale=1.04, role='pregnant', robe_col=TEAL, robe_d=TEAL_D,
                         obi_col=WHITE, expr='smile', arms='scrub')
    for sx, sy in [(585, 860), (640, 780), (545, 730)]:
        draw_sparkle(p, sx, sy, 22, GOLD_L)
    p.save('mother_scrubbing')


def make_mother_happy_baby():
    p = Pen()
    p.glow_circle(400, 680, 300, (255, 216, 152, 145), blur=60)
    for sx, sy in [(155, 420), (645, 410), (210, 280), (595, 290)]:
        draw_sakura(p, sx, sy, 20)
    draw_japanese_person(p, 400, 1085, scale=1.06, role='f', robe_col=SAKURA, robe_d=SAKURA_D,
                         obi_col=GOLD, expr='smile', arms='baby')
    p.save('mother_happy_baby')


def make_child_healthy_radiant():
    """Joyful radiant Japanese child in festive kimono surrounded by sakura blossoms & golden light."""
    p = Pen()
    p.glow_circle(400, 680, 295, (255, 224, 134, 150), blur=60)
    for sx, sy in [(155, 380), (645, 380), (225, 240), (585, 250)]:
        draw_sakura(p, sx, sy, 22)
        draw_sparkle(p, sx + 32, sy + 42, 18, GOLD_L)
    draw_japanese_person(p, 400, 1090, scale=0.92, role='f', robe_col=VERMILION, robe_d=VERM_D,
                         obi_col=GOLD, expr='smile', arms='laugh')
    p.save('child_healthy_radiant')


def make_dirty_curse_cloud():
    """Grimy neglected corner with broken wooden bucket & dark purple bad-luck curse fumes."""
    p = Pen()
    p.glow_circle(400, 740, 290, (108, 66, 136, 145), blur=60)
    # Dark grimy miasma swirls
    for cx, cy, r in [(270, 680, 95), (520, 660, 105), (400, 560, 125), (340, 780, 110), (475, 790, 110)]:
        p.circle(cx, cy, r, SHADOW_P, ol=9)
    # Overturned wooden bucket & mud splashes
    p.poly([(220, 920), (435, 870), (465, 1045), (255, 1075)], BROWN_D, ol=10)
    p.ellipse((425, 875, 485, 1045), INK, ol=7)
    p.ellipse((460, 985, 675, 1075), MUD, ol=8)
    # Gloomy lightning / curse symbol overhead
    p.line([(400, 340), (355, 455), (425, 455), (375, 575)], 18, PURPLE, ol=6)
    p.save('dirty_curse_cloud')


def make_family_bad_luck():
    p = Pen()
    p.glow_circle(400, 780, 250, (88, 76, 122, 105), blur=54)
    draw_japanese_person(p, 275, 1085, scale=0.90, role='m', robe_col=SLATE, robe_d=SLATE_D,
                         obi_col=BROWN_D, expr='worried', arms='down')
    draw_japanese_person(p, 525, 1085, scale=0.88, role='f', robe_col=SLATE, robe_d=SLATE_D,
                         obi_col=PURPLE_D, expr='sad', arms='down')
    p.save('family_bad_luck')


def make_newyear_candle_family():
    p = Pen()
    p.glow_circle(400, 680, 280, (255, 198, 86, 135), blur=58)
    draw_japanese_person(p, 275, 1085, scale=0.92, role='f', robe_col=VERMILION, robe_d=VERM_D,
                         obi_col=GOLD, expr='smile', arms='candle')
    draw_japanese_person(p, 535, 1085, scale=0.90, role='m', robe_col=INDIGO, robe_d=INDIGO_D,
                         obi_col=GOLD, expr='serene', arms='prayer')
    p.save('newyear_candle_family')


def make_mochi_offering_floor():
    """Glowing fresh New Year kagami-mochi rice cakes placed reverently on the clean floor."""
    p = Pen()
    p.glow_circle(400, 820, 290, (255, 214, 104, 145), blur=58)
    draw_kagami_mochi(p, 400, 910, scale=1.55)
    # Flanking warm glowing candles
    for cx in (155, 645):
        p.glow_circle(cx, 770, 90, (255, 196, 72, 155), blur=28)
        p.poly([(cx - 18, 1030), (cx + 18, 1030), (cx + 22, 835), (cx - 22, 835)], WHITE, ol=8)
        p.poly([(cx, 755), (cx + 28, 818), (cx, 838), (cx - 28, 818)], FLAME, ol=6)
    for sx, sy in [(255, 580), (545, 580), (400, 495)]:
        draw_sparkle(p, sx, sy, 26, GOLD_L)
    p.save('mochi_offering_floor')


def make_family_eating_mochi():
    p = Pen()
    p.glow_circle(400, 700, 280, (255, 216, 114, 125), blur=56)
    draw_japanese_person(p, 265, 1085, scale=0.90, role='m', robe_col=TEAL, robe_d=TEAL_D,
                         obi_col=GOLD, expr='smile', arms='mochi_eat')
    draw_japanese_person(p, 535, 1085, scale=0.88, role='f', robe_col=SAKURA_D, robe_d=VERM_D,
                         obi_col=GOLD, expr='smile', arms='mochi_eat')
    p.save('family_eating_mochi')


def make_modern_spotless_shine():
    """Sparkling clean modern Japanese washlet toilet shining with blue-white & gold stars!"""
    p = Pen()
    p.glow_circle(400, 760, 290, (176, 232, 255, 145), blur=60)
    # Sleek minimalist white Japanese tankless washlet toilet
    p.poly([(240, 1045), (560, 1045), (595, 760), (205, 760)], WHITE, ol=11)
    p.ellipse((195, 705, 605, 815), CREAM, ol=10)
    p.ellipse((215, 695, 585, 785), WHITE, ol=10)
    # Sleek backrest / control lid
    p.poly([(225, 725), (575, 725), (555, 515), (245, 515)], WHITE, ol=11)
    # Hi-tech bidet control panel on right side with blue LEDs
    p.poly([(575, 745), (675, 745), (675, 825), (575, 825)], CREAM, ol=8)
    p.circle(605, 785, 12, SKY_B, ol=3)
    p.circle(645, 785, 12, MINT, ol=3)
    # Huge gleaming cleanliness sparkles!
    for sx, sy, sr in [(165, 535, 42), (635, 485, 48), (400, 395, 36), (195, 895, 28), (645, 925, 30)]:
        draw_sparkle(p, sx, sy, sr, GOLD_L if sr > 40 else WHITE)
    p.save('modern_spotless_shine')


def make_modern_skip_cleaning():
    """Modern person shrugging casually beside a cluttered bathroom corner."""
    p = Pen()
    draw_japanese_person(p, 400, 1085, scale=1.05, role='m', robe_col=SKY_D, robe_d=INDIGO_D,
                         obi_col=GOLD, expr='neutral', arms='shrug', modern=True)
    p.save('modern_skip_cleaning')


def make_modern_mess_shock():
    """Modern person startled with a scrub brush as Kawaya-no-kami catches the messy room!"""
    p = Pen()
    draw_japanese_person(p, 385, 1085, scale=1.04, role='m', robe_col=SKY_D, robe_d=INDIGO_D,
                         obi_col=GOLD, expr='shock', arms='scrub', modern=True)
    p.save('modern_mess_shock')


if __name__ == '__main__':
    print('Drawing 22 Kawaya-no-kami 2D cut-out sprites ->', OUT)
    make_nature_kami_trio()
    make_kawaya_deity_reveal()
    make_kawaya_beauty_mirror()
    make_kawaya_protector_glow()
    make_kawaya_blessing_aura()
    make_kawaya_watching_stern()
    make_kawaya_clean_grace()
    make_villager_laugh_joke()
    make_villager_respect_bow()
    make_dark_shadow_spirits()
    make_mother_expectant()
    make_mother_scrubbing()
    make_mother_happy_baby()
    make_child_healthy_radiant()
    make_dirty_curse_cloud()
    make_family_bad_luck()
    make_newyear_candle_family()
    make_mochi_offering_floor()
    make_family_eating_mochi()
    make_modern_spotless_shine()
    make_modern_skip_cleaning()
    make_modern_mess_shock()
    print('DONE: 22 sprites saved in', OUT)
