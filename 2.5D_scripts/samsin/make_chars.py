"""Draw all 22 hand-crafted 2D cut-out sprites (transparent PNGs) for Samsin Halmoni — Korean Goddess of Childbirth.
Warm Korean storybook folklore style: crisp dark ink outlines, silver-haired loving grandmothers
in luminous ivory, celadon-jade & pastel-lavender hanbok, adorable chubby newborns with the sweet
sky-blue Mongolian spot, glowing golden goddess handprint, cozy rosy cloud womb, Samsin-sang ritual
table with steaming miyeokguk seaweed soup, protective light barrier, and growing child to age seven.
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

INK        = (24, 18, 28, 255)
SKIN       = (248, 214, 188, 255)
SKIN_D     = (216, 174, 146, 255)
HAIR       = (28, 24, 36, 255)
SILVER     = (232, 234, 242, 255)
SILVER_D   = (176, 180, 194, 255)
WHITE      = (252, 250, 246, 255)
IVORY      = (246, 238, 218, 255)
CREAM      = (240, 226, 194, 255)
GOLD       = (250, 202, 74, 255)
GOLD_D     = (194, 142, 34, 255)
GOLD_L     = (255, 242, 176, 255)
BLUE_SPOT  = (104, 168, 232, 235)
BLUE_SOFT  = (156, 206, 248, 210)
JADE       = (98, 176, 152, 255)
JADE_D     = (56, 122, 102, 255)
LAVENDER   = (168, 142, 208, 255)
LAV_D      = (114, 88, 156, 255)
PEACH      = (248, 176, 162, 255)
PEACH_D    = (212, 118, 106, 255)
ROSE       = (244, 152, 176, 255)
ROSE_D     = (194, 88, 118, 255)
CRIMSON    = (198, 48, 56, 255)
INDIGO     = (54, 78, 126, 255)
INDIGO_D   = (32, 48, 86, 255)
SEAWEED    = (34, 92, 58, 255)
SOUP_BR    = (64, 104, 76, 255)
BROWN      = (128, 78, 46, 255)
BROWN_D    = (78, 46, 26, 255)
SHADOW_P   = (52, 42, 78, 255)
BLUSH      = (248, 154, 164, 160)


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
def draw_sparkle(p, cx, cy, r=26, col=GOLD_L):
    pts = [
        (cx, cy - r), (cx + r * 0.28, cy - r * 0.28),
        (cx + r, cy), (cx + r * 0.28, cy + r * 0.28),
        (cx, cy + r), (cx - r * 0.28, cy + r * 0.28),
        (cx - r, cy), (cx - r * 0.28, cy - r * 0.28),
    ]
    p.poly(pts, col, ol=4)


def draw_divine_halo(p, cx, cy, r=225, col=(255, 224, 146, 165)):
    p.glow_circle(cx, cy, r * 1.45, col, blur=56)
    for i in range(16):
        ang = i * 2 * math.pi / 16
        x0, y0 = cx + math.cos(ang) * r * 0.80, cy + math.sin(ang) * r * 0.80
        x1, y1 = cx + math.cos(ang) * r * 1.16, cy + math.sin(ang) * r * 1.16
        p.line([(x0, y0), (x1, y1)], 6, GOLD_L, ol=0)
    p.arc((cx - r, cy - r, cx + r, cy + r), 0, 360, w=11, fill=GOLD)
    p.arc((cx - r * 0.85, cy - r * 0.85, cx + r * 0.85, cy + r * 0.85), 0, 360, w=5, fill=WHITE)


def draw_cute_baby(p, cx, cy, sc=1.0, show_blue_spot=False, spot_faded=False, sleeping=False, swaddled=True, happy=True):
    """Adorable chubby Korean newborn baby (swaddled or showing cute blue Mongolian spot on lower back!)."""
    if show_blue_spot:
        # Baby lying cozily on tummy on a soft ivory silk quilt, showing sweet sky-blue Mongolian spot!
        p.ellipse((cx - 195 * sc, cy + 12 * sc, cx + 195 * sc, cy + 135 * sc), PEACH, ol=10)
        # Plump baby back & diaper
        p.ellipse((cx - 115 * sc, cy - 68 * sc, cx + 125 * sc, cy + 72 * sc), SKIN, ol=10)
        p.ellipse((cx - 125 * sc, cy - 20 * sc, cx - 20 * sc, cy + 68 * sc), WHITE, ol=8)  # cute white diaper
        # Famous blue Mongolian spot right above diaper on lower back!
        sp_col = BLUE_SOFT if spot_faded else BLUE_SPOT
        p.glow_circle(cx - 28 * sc, cy - 12 * sc, 54 * sc, (124, 186, 255, 130 if not spot_faded else 65), blur=22)
        p.ellipse((cx - 64 * sc, cy - 40 * sc, cx + 8 * sc, cy + 18 * sc), sp_col, ol=0)
        # Adorable turning baby head smiling warmly on right
        hx, hy = cx + 115 * sc, cy - 36 * sc
        p.circle(hx, hy, 78 * sc, SKIN, ol=10)
        p.arc((hx - 24 * sc, hy - 86 * sc, hx + 28 * sc, hy - 48 * sc), 190, 340, w=int(9 * sc), fill=HAIR)
        p.arc((hx - 36 * sc, hy - 14 * sc, hx - 12 * sc, hy + 8 * sc), 190, 350, w=int(7 * sc), fill=INK)
        p.arc((hx + 6 * sc, hy - 14 * sc, hx + 30 * sc, hy + 8 * sc), 190, 350, w=int(7 * sc), fill=INK)
        p.arc((hx - 16 * sc, hy + 10 * sc, hx + 16 * sc, hy + 34 * sc), 15, 165, w=int(7 * sc), fill=INK)
        p.circle(hx - 36 * sc, hy + 14 * sc, 13 * sc, BLUSH, ol=0)
        p.circle(hx + 30 * sc, hy + 14 * sc, 13 * sc, BLUSH, ol=0)
    else:
        # Cozy swaddled newborn bundle
        if swaddled:
            p.ellipse((cx - 102 * sc, cy - 22 * sc, cx + 102 * sc, cy + 132 * sc), PEACH, ol=10)
            p.line([(cx - 88 * sc, cy + 48 * sc), (cx + 88 * sc, cy + 28 * sc)], int(10 * sc), CREAM, ol=0)
        else:
            p.ellipse((cx - 82 * sc, cy - 10 * sc, cx + 82 * sc, cy + 118 * sc), SKIN, ol=10)
            p.ellipse((cx - 74 * sc, cy + 45 * sc, cx + 74 * sc, cy + 118 * sc), WHITE, ol=8)
        hx, hy = cx, cy - 52 * sc
        p.circle(hx, hy, 82 * sc, SKIN, ol=10)
        # Single tiny curly baby hair wisp on top
        p.arc((hx - 20 * sc, hy - 96 * sc, hx + 22 * sc, hy - 58 * sc), 180, 350, w=int(9 * sc), fill=HAIR)
        if sleeping:
            p.arc((hx - 42 * sc, hy - 8 * sc, hx - 14 * sc, hy + 14 * sc), 15, 165, w=int(7 * sc), fill=INK)
            p.arc((hx + 14 * sc, hy - 8 * sc, hx + 42 * sc, hy + 14 * sc), 15, 165, w=int(7 * sc), fill=INK)
            p.arc((hx - 12 * sc, hy + 18 * sc, hx + 12 * sc, hy + 34 * sc), 15, 165, w=int(6 * sc), fill=INK)
        elif happy:
            p.arc((hx - 42 * sc, hy - 14 * sc, hx - 14 * sc, hy + 10 * sc), 190, 350, w=int(7 * sc), fill=INK)
            p.arc((hx + 14 * sc, hy - 14 * sc, hx + 42 * sc, hy + 10 * sc), 190, 350, w=int(7 * sc), fill=INK)
            p.arc((hx - 18 * sc, hy + 12 * sc, hx + 18 * sc, hy + 38 * sc), 15, 165, w=int(7 * sc), fill=INK)
        else:
            # Cute shy/hesitant pouty face
            p.circle(hx - 26 * sc, hy - 4 * sc, 10 * sc, INK, ol=0)
            p.circle(hx + 26 * sc, hy - 4 * sc, 10 * sc, INK, ol=0)
            p.arc((hx - 14 * sc, hy + 20 * sc, hx + 14 * sc, hy + 38 * sc), 195, 345, w=int(7 * sc), fill=INK)
        p.circle(hx - 44 * sc, hy + 14 * sc, 14 * sc, BLUSH, ol=0)
        p.circle(hx + 44 * sc, hy + 14 * sc, 14 * sc, BLUSH, ol=0)


def draw_grandmother(p, cx, y_feet, scale=1.0, jeogori=IVORY, chima=JADE, chima_d=JADE_D,
                     ribbon=GOLD, expr='smile', arms='warm', halo=False):
    """Warm, wise Korean grandmother goddess (Samsin Halmoni) in luminous traditional hanbok."""
    sc = scale
    head_y = y_feet - 615 * sc
    if halo:
        draw_divine_halo(p, cx, head_y + 70 * sc, r=225 * sc, col=(255, 224, 146, 165))

    # Wide billowing Korean Chima skirt
    p.poly([
        (cx - 90 * sc, y_feet - 420 * sc),
        (cx + 90 * sc, y_feet - 420 * sc),
        (cx + 158 * sc, y_feet - 18 * sc),
        (cx - 158 * sc, y_feet - 18 * sc),
    ], chima, ol=11)
    p.line([(cx - 42 * sc, y_feet - 380 * sc), (cx - 64 * sc, y_feet - 36 * sc)], int(7 * sc), chima_d, ol=0)
    p.line([(cx + 38 * sc, y_feet - 380 * sc), (cx + 58 * sc, y_feet - 36 * sc)], int(7 * sc), chima_d, ol=0)
    # White Korean rubber shoes (gomusin)
    p.ellipse((cx - 80 * sc, y_feet - 34 * sc, cx - 18 * sc, y_feet + 6 * sc), WHITE, ol=7)
    p.ellipse((cx + 18 * sc, y_feet - 34 * sc, cx + 80 * sc, y_feet + 6 * sc), WHITE, ol=7)

    # Jeogori jacket & white V-collar + silk goreum tie
    p.poly([
        (cx - 98 * sc, y_feet - 525 * sc),
        (cx + 98 * sc, y_feet - 525 * sc),
        (cx + 108 * sc, y_feet - 392 * sc),
        (cx - 108 * sc, y_feet - 392 * sc),
    ], jeogori, ol=11)
    p.poly([(cx - 42 * sc, y_feet - 532 * sc), (cx + 42 * sc, y_feet - 532 * sc),
            (cx, y_feet - 455 * sc)], WHITE, ol=7)
    p.line([(cx + 14 * sc, y_feet - 456 * sc), (cx + 44 * sc, y_feet - 368 * sc)], int(16 * sc), ribbon, ol=5)

    # Arms according to gesture
    sh_y = y_feet - 498 * sc
    if arms == 'warm':
        p.line([(cx - 88 * sc, sh_y), (cx - 155 * sc, sh_y + 62 * sc)], int(44 * sc), jeogori)
        p.line([(cx + 88 * sc, sh_y), (cx + 155 * sc, sh_y + 62 * sc)], int(44 * sc), jeogori)
        p.circle(cx - 162 * sc, sh_y + 68 * sc, 25 * sc, SKIN, ol=7)
        p.circle(cx + 162 * sc, sh_y + 68 * sc, 25 * sc, SKIN, ol=7)
    elif arms == 'gentle_pat':
        # Playful loving raised hand glowing with golden-blue sparkle!
        p.line([(cx - 88 * sc, sh_y), (cx - 115 * sc, sh_y + 92 * sc)], int(44 * sc), jeogori)
        p.line([(cx + 88 * sc, sh_y), (cx + 188 * sc, sh_y - 25 * sc)], int(44 * sc), jeogori)
        hx_, hy_ = cx + 205 * sc, sh_y - 35 * sc
        p.glow_circle(hx_, hy_, 88 * sc, (142, 206, 255, 175), blur=26)
        p.circle(hx_, hy_, 36 * sc, SKIN, ol=8)
        draw_sparkle(p, hx_ + 28 * sc, hy_ - 28 * sc, 24 * sc, GOLD_L)
    elif arms == 'shield':
        # Both arms outstretched projecting a radiant golden protective shield!
        p.line([(cx - 88 * sc, sh_y), (cx - 185 * sc, sh_y - 10 * sc)], int(44 * sc), jeogori)
        p.line([(cx + 88 * sc, sh_y), (cx + 185 * sc, sh_y - 10 * sc)], int(44 * sc), jeogori)
        p.circle(cx - 195 * sc, sh_y - 12 * sc, 26 * sc, SKIN, ol=7)
        p.circle(cx + 195 * sc, sh_y - 12 * sc, 26 * sc, SKIN, ol=7)
    elif arms == 'wave':
        p.line([(cx - 88 * sc, sh_y), (cx - 108 * sc, sh_y + 95 * sc)], int(44 * sc), jeogori)
        p.line([(cx + 88 * sc, sh_y), (cx + 165 * sc, sh_y - 68 * sc)], int(44 * sc), jeogori)
        p.circle(cx + 175 * sc, sh_y - 80 * sc, 26 * sc, SKIN, ol=7)
    else:
        p.line([(cx - 88 * sc, sh_y), (cx - 28 * sc, sh_y + 82 * sc)], int(44 * sc), jeogori)
        p.line([(cx + 88 * sc, sh_y), (cx + 28 * sc, sh_y + 82 * sc)], int(44 * sc), jeogori)
        p.ellipse((cx - 34 * sc, sh_y + 48 * sc, cx + 34 * sc, sh_y + 108 * sc), SKIN, ol=8)

    # Wise grandmother head with tidy silver hair bun (jjokjinmeori) & gold binyeo hairpin tucked behind!
    p.circle(cx - 86 * sc, head_y + 20 * sc, 36 * sc, SILVER, ol=8)
    p.line([(cx - 128 * sc, head_y + 14 * sc), (cx - 46 * sc, head_y + 26 * sc)], int(11 * sc), GOLD, ol=4)
    p.circle(cx, head_y, 90 * sc, SKIN, ol=11)
    p.poly([(cx - 90 * sc, head_y - 12 * sc), (cx - 72 * sc, head_y - 86 * sc),
            (cx + 72 * sc, head_y - 86 * sc), (cx + 90 * sc, head_y - 12 * sc),
            (cx, head_y - 44 * sc)], SILVER, ol=0)
    p.arc((cx - 92 * sc, head_y - 96 * sc, cx + 92 * sc, head_y + 50 * sc), 180, 360, w=int(36 * sc), fill=SILVER)

    # Gentle grandmotherly eyes & warm smile
    exL, exR, ey = cx - 30 * sc, cx + 30 * sc, head_y - 2 * sc
    p.arc((exL - 16 * sc, ey - 10 * sc, exL + 16 * sc, ey + 14 * sc), 190, 350, w=int(8 * sc), fill=INK)
    p.arc((exR - 16 * sc, ey - 10 * sc, exR + 16 * sc, ey + 14 * sc), 190, 350, w=int(8 * sc), fill=INK)
    p.arc((cx - 24 * sc, head_y + 18 * sc, cx + 24 * sc, head_y + 52 * sc), 15, 165, w=int(8 * sc), fill=INK)
    p.circle(exL - 14 * sc, ey + 24 * sc, 15 * sc, BLUSH, ol=0)
    p.circle(exR + 14 * sc, ey + 24 * sc, 15 * sc, BLUSH, ol=0)


def draw_korean_person(p, cx, y_feet, scale=1.0, gender='f', coat=PEACH, coat_d=PEACH_D,
                       skirt=INDIGO, expr='smile', arms='prayer', child=False, doctor=False):
    sc = scale * (0.76 if child else 1.0)
    head_y = y_feet - 615 * sc

    if doctor:
        # Friendly modern pediatrician in crisp white coat & stethoscope
        p.ellipse((cx - 78 * sc, y_feet - 34 * sc, cx - 18 * sc, y_feet + 6 * sc), INDIGO_D, ol=7)
        p.ellipse((cx + 18 * sc, y_feet - 34 * sc, cx + 78 * sc, y_feet + 6 * sc), INDIGO_D, ol=7)
        p.poly([(cx - 88 * sc, y_feet - 420 * sc), (cx + 88 * sc, y_feet - 420 * sc),
                (cx + 104 * sc, y_feet - 30 * sc), (cx - 104 * sc, y_feet - 30 * sc)], WHITE, ol=11)
        p.poly([(cx - 98 * sc, y_feet - 525 * sc), (cx + 98 * sc, y_feet - 525 * sc),
                (cx + 98 * sc, y_feet - 360 * sc), (cx - 98 * sc, y_feet - 360 * sc)], WHITE, ol=11)
        p.poly([(cx - 38 * sc, y_feet - 528 * sc), (cx + 38 * sc, y_feet - 528 * sc),
                (cx, y_feet - 445 * sc)], BLUE_SOFT, ol=6)
        # Stethoscope loop
        p.arc((cx - 56 * sc, y_feet - 535 * sc, cx + 56 * sc, y_feet - 405 * sc), 15, 165, w=int(12 * sc), fill=INDIGO)
    else:
        p.ellipse((cx - 78 * sc, y_feet - 34 * sc, cx - 18 * sc, y_feet + 6 * sc), WHITE, ol=7)
        p.ellipse((cx + 18 * sc, y_feet - 34 * sc, cx + 78 * sc, y_feet + 6 * sc), WHITE, ol=7)
        skirt_w = 148 if gender == 'f' else 112
        p.poly([
            (cx - 86 * sc, y_feet - 420 * sc),
            (cx + 86 * sc, y_feet - 420 * sc),
            (cx + skirt_w * sc, y_feet - 20 * sc),
            (cx - skirt_w * sc, y_feet - 20 * sc),
        ], skirt, ol=11)
        p.poly([
            (cx - 96 * sc, y_feet - 525 * sc),
            (cx + 96 * sc, y_feet - 525 * sc),
            (cx + 104 * sc, y_feet - 392 * sc),
            (cx - 104 * sc, y_feet - 392 * sc),
        ], coat, ol=11)
        p.poly([(cx - 38 * sc, y_feet - 530 * sc), (cx + 38 * sc, y_feet - 530 * sc),
                (cx, y_feet - 455 * sc)], WHITE, ol=7)
        p.line([(cx + 12 * sc, y_feet - 456 * sc), (cx + 38 * sc, y_feet - 372 * sc)], int(14 * sc), CRIMSON, ol=4)

    sh_y = y_feet - 498 * sc
    arm_c = WHITE if doctor else coat
    if arms == 'prayer':
        p.line([(cx - 86 * sc, sh_y), (cx - 26 * sc, sh_y + 80 * sc)], int(42 * sc), arm_c)
        p.line([(cx + 86 * sc, sh_y), (cx + 26 * sc, sh_y + 80 * sc)], int(42 * sc), arm_c)
        p.ellipse((cx - 32 * sc, sh_y + 46 * sc, cx + 32 * sc, sh_y + 106 * sc), SKIN, ol=7)
    elif arms == 'wave':
        p.line([(cx - 86 * sc, sh_y), (cx - 115 * sc, sh_y + 95 * sc)], int(42 * sc), arm_c)
        p.line([(cx + 86 * sc, sh_y), (cx + 165 * sc, sh_y - 68 * sc)], int(42 * sc), arm_c)
        p.circle(cx + 175 * sc, sh_y - 78 * sc, 25 * sc, SKIN, ol=7)
    elif arms == 'soup_eat':
        p.line([(cx - 86 * sc, sh_y), (cx - 52 * sc, sh_y + 88 * sc)], int(42 * sc), arm_c)
        p.line([(cx + 86 * sc, sh_y), (cx + 52 * sc, sh_y + 88 * sc)], int(42 * sc), arm_c)
        # Steaming bowl of miyeokguk seaweed soup in hands!
        by = sh_y + 98 * sc
        p.ellipse((cx - 74 * sc, by - 28 * sc, cx + 74 * sc, by + 16 * sc), SEAWEED, ol=7)
        p.poly([(cx - 82 * sc, by - 10 * sc), (cx + 82 * sc, by - 10 * sc),
                (cx + 56 * sc, by + 46 * sc), (cx - 56 * sc, by + 46 * sc)], GOLD, ol=8)
    else:
        p.line([(cx - 86 * sc, sh_y), (cx - 125 * sc, sh_y + 72 * sc)], int(42 * sc), arm_c)
        p.line([(cx + 86 * sc, sh_y), (cx + 145 * sc, sh_y + 32 * sc)], int(42 * sc), arm_c)
        p.circle(cx + 155 * sc, sh_y + 32 * sc, 24 * sc, SKIN, ol=7)

    p.circle(cx, head_y, 88 * sc, SKIN, ol=11)
    if gender == 'f':
        p.circle(cx - 76 * sc, head_y + 22 * sc, 34 * sc, HAIR, ol=8)
        p.poly([(cx - 88 * sc, head_y - 12 * sc), (cx - 70 * sc, head_y - 84 * sc),
                (cx + 70 * sc, head_y - 84 * sc), (cx + 88 * sc, head_y - 12 * sc),
                (cx, head_y - 44 * sc)], HAIR, ol=0)
    else:
        p.poly([(cx - 88 * sc, head_y - 16 * sc), (cx - 80 * sc, head_y - 88 * sc),
                (cx + 80 * sc, head_y - 88 * sc), (cx + 88 * sc, head_y - 16 * sc),
                (cx, head_y - 48 * sc)], HAIR, ol=0)

    exL, exR, ey = cx - 30 * sc, cx + 30 * sc, head_y - 2 * sc
    p.arc((exL - 15 * sc, ey - 10 * sc, exL + 15 * sc, ey + 14 * sc), 190, 350, w=int(8 * sc), fill=INK)
    p.arc((exR - 15 * sc, ey - 10 * sc, exR + 15 * sc, ey + 14 * sc), 190, 350, w=int(8 * sc), fill=INK)
    p.arc((cx - 22 * sc, head_y + 18 * sc, cx + 22 * sc, head_y + 48 * sc), 15, 165, w=int(8 * sc), fill=INK)
    p.circle(exL - 13 * sc, ey + 24 * sc, 13 * sc, BLUSH, ol=0)
    p.circle(exR + 13 * sc, ey + 24 * sc, 13 * sc, BLUSH, ol=0)


# ==============================================================================
# BUILD ALL 22 SPRITES
# ==============================================================================
def make_baby_blue_mark():
    p = Pen()
    p.glow_circle(400, 790, 290, (148, 206, 255, 140), blur=58)
    draw_cute_baby(p, 385, 865, sc=1.45, show_blue_spot=True, spot_faded=False)
    for sx, sy in [(215, 595), (565, 580), (355, 505)]:
        draw_sparkle(p, sx, sy, 28, GOLD_L)
    p.save('baby_blue_mark')


def make_doctor_explaining():
    p = Pen()
    p.glow_circle(400, 720, 240, (176, 224, 255, 110), blur=52)
    draw_korean_person(p, 385, 1085, scale=1.06, gender='m', expr='smile', arms='point', doctor=True)
    p.save('doctor_explaining')


def make_goddess_handprint():
    """Luminous golden-blue divine grandmother handprint radiating gentle blessings!"""
    p = Pen()
    draw_divine_halo(p, 400, 620, r=250, col=(148, 208, 255, 175))
    p.glow_circle(400, 640, 220, (255, 222, 118, 155), blur=50)
    # Stylized warm glowing open palm & 5 soft fingers
    p.ellipse((285, 565, 515, 815), GOLD_L, ol=11)
    fingers = [
        (265, 540, 215, 455),
        (325, 520, 305, 365),
        (398, 505, 398, 335),
        (468, 520, 488, 375),
        (522, 565, 565, 445),
    ]
    for x0, y0, x1, y1 in fingers:
        p.line([(x0, y0), (x1, y1)], 46, GOLD_L, ol=10)
    # Glowing sky-blue heart/blessing aura in center of palm
    p.circle(400, 685, 62, BLUE_SPOT, ol=0)
    draw_sparkle(p, 400, 685, 36, WHITE)
    for sx, sy in [(175, 405), (625, 405), (210, 865), (590, 865)]:
        draw_sparkle(p, sx, sy, 28, GOLD_L)
    p.save('goddess_handprint')


def make_samsin_reveal():
    p = Pen()
    draw_grandmother(p, 400, 1085, scale=1.08, jeogori=IVORY, chima=JADE, chima_d=JADE_D,
                     ribbon=GOLD, expr='smile', arms='warm', halo=True)
    for sx, sy in [(155, 360), (645, 360), (150, 670), (650, 670)]:
        draw_sparkle(p, sx, sy, 28, GOLD_L)
    p.save('samsin_reveal')


def make_three_grandmothers():
    """The iconic Trio of Three Wise Grandmothers (Samsin = Three Spirits) in ivory, jade & lavender hanbok!"""
    p = Pen()
    p.glow_circle(400, 620, 320, (255, 224, 148, 150), blur=62)
    draw_grandmother(p, 200, 1070, scale=0.76, jeogori=PEACH, chima=LAVENDER, chima_d=LAV_D,
                     ribbon=GOLD, expr='smile', arms='prayer', halo=False)
    draw_grandmother(p, 600, 1070, scale=0.76, jeogori=IVORY, chima=ROSE, chima_d=ROSE_D,
                     ribbon=GOLD, expr='smile', arms='prayer', halo=False)
    draw_grandmother(p, 400, 1095, scale=0.88, jeogori=IVORY, chima=JADE, chima_d=JADE_D,
                     ribbon=GOLD, expr='smile', arms='warm', halo=True)
    p.save('three_grandmothers')


def make_baby_cozy_womb():
    """Dreamy rosy-gold glowing cloud cocoon cradling a sleeping peaceful baby."""
    p = Pen()
    p.glow_circle(400, 640, 310, (255, 198, 208, 165), blur=62)
    # Soft rosy cloud cocoon womb
    for cx, cy, r in [(240, 740, 125), (560, 740, 125), (400, 650, 215), (310, 560, 130), (490, 560, 130)]:
        p.circle(cx, cy, r, PEACH, ol=10)
    p.circle(400, 665, 185, (255, 226, 218, 255), ol=0)
    draw_cute_baby(p, 400, 685, sc=1.08, sleeping=True, swaddled=True)
    for sx, sy in [(185, 415), (615, 415), (400, 330)]:
        draw_sparkle(p, sx, sy, 26, GOLD_L)
    p.save('baby_cozy_womb')


def make_baby_hesitating():
    """Adorable stubborn baby clinging snugly inside the rosy cloud blanket, refusing to come out!"""
    p = Pen()
    p.glow_circle(400, 660, 290, (255, 204, 210, 150), blur=58)
    for cx, cy, r in [(250, 750, 120), (550, 750, 120), (400, 680, 200)]:
        p.circle(cx, cy, r, ROSE, ol=10)
    draw_cute_baby(p, 400, 695, sc=1.10, sleeping=False, happy=False, swaddled=True)
    p.save('baby_hesitating')


def make_samsin_gentle_spank():
    p = Pen()
    draw_grandmother(p, 380, 1085, scale=1.06, jeogori=IVORY, chima=JADE, chima_d=JADE_D,
                     ribbon=GOLD, expr='smile', arms='gentle_pat', halo=True)
    p.save('samsin_gentle_spank')


def make_baby_first_breath():
    """Radiant smiling newborn welcomed into golden starlight taking its very first joyful breath!"""
    p = Pen()
    draw_divine_halo(p, 400, 640, r=245, col=(255, 224, 134, 175))
    draw_cute_baby(p, 400, 745, sc=1.28, sleeping=False, happy=True, swaddled=True)
    for sx, sy in [(165, 435), (635, 435), (205, 865), (595, 865)]:
        draw_sparkle(p, sx, sy, 30, GOLD_L)
    p.save('baby_first_breath')


def make_samsin_guardian_cradle():
    p = Pen()
    draw_grandmother(p, 345, 1085, scale=1.02, jeogori=IVORY, chima=JADE, chima_d=JADE_D,
                     ribbon=GOLD, expr='smile', arms='warm', halo=True)
    draw_cute_baby(p, 560, 885, sc=0.82, sleeping=True, swaddled=True)
    p.save('samsin_guardian_cradle')


def make_samsin_protective_ward():
    """Samsin Halmoni projecting a bright golden protective barrier repelling dark night spirit wisps."""
    p = Pen()
    p.glow_circle(400, 620, 320, (255, 218, 108, 165), blur=62)
    # Protective golden dome arc
    p.arc((85, 240, 715, 1090), 180, 360, w=18, fill=GOLD_L)
    draw_grandmother(p, 400, 1085, scale=1.04, jeogori=IVORY, chima=JADE, chima_d=JADE_D,
                     ribbon=GOLD, expr='smile', arms='shield', halo=True)
    p.save('samsin_protective_ward')


def make_evil_spirit_shadows():
    """Looming spooky violet-slate shadow wisps shrinking back from Samsin's golden light."""
    p = Pen()
    p.glow_circle(400, 700, 270, (86, 62, 134, 135), blur=58)
    for cx, cy, rx, ry in [(255, 760, 118, 200), (545, 775, 118, 190), (400, 680, 155, 255)]:
        p.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), SHADOW_P, ol=10)
    for exL, exR, ey in [(355, 445, 585), (225, 285, 700), (515, 575, 710)]:
        p.ellipse((exL - 16, ey - 9, exL + 16, ey + 9), GOLD, ol=4)
        p.ellipse((exR - 16, ey - 9, exR + 16, ey + 9), GOLD, ol=4)
    p.save('evil_spirit_shadows')


def make_family_ritual_bow():
    p = Pen()
    p.glow_circle(400, 720, 250, (255, 220, 134, 95), blur=54)
    draw_korean_person(p, 265, 1085, scale=0.88, gender='m', coat=INDIGO, coat_d=INDIGO_D,
                       skirt=CREAM, expr='smile', arms='prayer')
    draw_korean_person(p, 535, 1085, scale=0.86, gender='f', coat=PEACH, coat_d=PEACH_D,
                       skirt=JADE, expr='smile', arms='prayer')
    p.save('family_ritual_bow')


def make_samsin_rice_water_table():
    """Sacred Samsin-sang Korean wooden low table with bowls of pure white rice & crystal spring water!"""
    p = Pen()
    p.glow_circle(400, 760, 285, (255, 224, 146, 135), blur=56)
    # Traditional dark wooden Korean soban table
    p.poly([(115, 865), (685, 865), (655, 920), (145, 920)], BROWN, ol=11)
    p.poly([(165, 918), (215, 918), (205, 1055), (155, 1055)], BROWN_D, ol=9)
    p.poly([(585, 918), (635, 918), (645, 1055), (595, 1055)], BROWN_D, ol=9)
    # Left: gleaming brass bowl heaped with pure white rice
    p.ellipse((195, 710, 385, 825), WHITE, ol=9)
    p.poly([(180, 775), (400, 775), (368, 868), (212, 868)], GOLD, ol=10)
    # Right: clean white porcelain bowl filled with shimmering clear spring water
    p.ellipse((425, 755, 610, 815), BLUE_SOFT, ol=8)
    p.poly([(415, 785), (620, 785), (588, 868), (448, 868)], WHITE, ol=10)
    for sx, sy in [(290, 625), (515, 665), (400, 560)]:
        draw_sparkle(p, sx, sy, 26, GOLD_L)
    p.save('samsin_rice_water_table')


def make_seaweed_soup_hero():
    """Steaming brass bowl of rich nutritious Korean Miyeokguk (seaweed soup) — classic Samsin offering!"""
    p = Pen()
    draw_divine_halo(p, 400, 670, r=245, col=(255, 224, 128, 160))
    # Gentle fragrant rising steam wisps
    for sx in (325, 400, 475):
        p.line([(sx, 665), (sx - 18, 565), (sx + 18, 465)], 14, WHITE, ol=0)
    # Bowl of dark green emerald seaweed soup
    p.ellipse((180, 705, 620, 845), SOUP_BR, ol=10)
    # Tender curled dark-green miyeok seaweed leaves floating in broth
    for mx, my, rx in [(295, 765, 58), (405, 745, 68), (505, 775, 54), (365, 795, 52)]:
        p.ellipse((mx - rx, my - 22, mx + rx, my + 22), SEAWEED, ol=5)
    # Warm gleaming Korean brass soup bowl (bangjja yugi)
    p.poly([(175, 785), (625, 785), (545, 965), (255, 965)], GOLD, ol=11)
    p.line([(235, 965), (565, 965)], 18, GOLD_D, ol=6)
    for sx, sy in [(185, 535), (615, 535), (400, 405)]:
        draw_sparkle(p, sx, sy, 28, GOLD_L)
    p.save('seaweed_soup_hero')


def make_baby_fading_mark():
    """Happy chubby toddler smiling with the blue Mongolian spot softly faded away."""
    p = Pen()
    p.glow_circle(400, 790, 270, (198, 228, 255, 115), blur=56)
    draw_cute_baby(p, 385, 865, sc=1.45, show_blue_spot=True, spot_faded=True)
    for sx, sy in [(255, 620), (525, 610)]:
        draw_sparkle(p, sx, sy, 24, WHITE)
    p.save('baby_fading_mark')


def make_child_growing_seven():
    """Healthy joyful 7-year-old Korean child in colorful saekdong hanbok waving happily!"""
    p = Pen()
    p.glow_circle(400, 700, 280, (255, 228, 138, 135), blur=58)
    draw_korean_person(p, 400, 1085, scale=1.08, gender='m', coat=GOLD, coat_d=GOLD_D,
                       skirt=INDIGO, expr='smile', arms='wave', child=True)
    for sx, sy in [(195, 515), (605, 485), (400, 395)]:
        draw_sparkle(p, sx, sy, 26, GOLD_L)
    p.save('child_growing_seven')


def make_samsin_farewell_wave():
    p = Pen()
    draw_grandmother(p, 390, 1085, scale=1.06, jeogori=IVORY, chima=LAVENDER, chima_d=LAV_D,
                     ribbon=GOLD, expr='smile', arms='wave', halo=True)
    p.save('samsin_farewell_wave')


def make_modern_mom_seaweed_soup():
    """Modern Korean new mother smiling warmly while eating nutritious miyeokguk seaweed soup."""
    p = Pen()
    p.glow_circle(400, 700, 265, (255, 220, 146, 125), blur=56)
    draw_korean_person(p, 400, 1085, scale=1.06, gender='f', coat=PEACH, coat_d=PEACH_D,
                       skirt=ROSE, expr='smile', arms='soup_eat')
    p.save('modern_mom_seaweed_soup')


def make_baby_welcome_finale():
    """Heartwarming finale: glowing baby with tiny blue blessing star held warmly in golden light."""
    p = Pen()
    draw_divine_halo(p, 400, 620, r=260, col=(255, 224, 146, 170))
    draw_cute_baby(p, 400, 735, sc=1.30, sleeping=False, happy=True, swaddled=True)
    p.glow_circle(400, 885, 95, (124, 186, 255, 165), blur=28)
    draw_sparkle(p, 400, 885, 38, BLUE_SOFT)
    for sx, sy in [(155, 420), (645, 420), (210, 845), (590, 845)]:
        draw_sparkle(p, sx, sy, 28, GOLD_L)
    p.save('baby_welcome_finale')


def make_samsin_blessing_hands():
    p = Pen()
    draw_grandmother(p, 400, 1085, scale=1.08, jeogori=IVORY, chima=PEACH, chima_d=PEACH_D,
                     ribbon=GOLD, expr='smile', arms='prayer', halo=True)
    p.save('samsin_blessing_hands')


def make_family_happy_baby():
    p = Pen()
    p.glow_circle(400, 720, 270, (255, 222, 148, 120), blur=56)
    draw_korean_person(p, 265, 1085, scale=0.88, gender='m', coat=JADE, coat_d=JADE_D,
                       skirt=CREAM, expr='smile', arms='prayer')
    draw_korean_person(p, 535, 1085, scale=0.86, gender='f', coat=PEACH, coat_d=PEACH_D,
                       skirt=LAVENDER, expr='smile', arms='prayer')
    draw_cute_baby(p, 400, 910, sc=0.68, happy=True, swaddled=True)
    p.save('family_happy_baby')


if __name__ == '__main__':
    print('Drawing 22 Samsin Halmoni 2D cut-out sprites ->', OUT)
    make_baby_blue_mark()
    make_doctor_explaining()
    make_goddess_handprint()
    make_samsin_reveal()
    make_three_grandmothers()
    make_baby_cozy_womb()
    make_baby_hesitating()
    make_samsin_gentle_spank()
    make_baby_first_breath()
    make_samsin_guardian_cradle()
    make_samsin_protective_ward()
    make_evil_spirit_shadows()
    make_family_ritual_bow()
    make_samsin_rice_water_table()
    make_seaweed_soup_hero()
    make_baby_fading_mark()
    make_child_growing_seven()
    make_samsin_farewell_wave()
    make_modern_mom_seaweed_soup()
    make_baby_welcome_finale()
    make_samsin_blessing_hands()
    make_family_happy_baby()
    print('DONE: 22 sprites saved in', OUT)
