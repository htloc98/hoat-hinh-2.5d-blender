"""Draw all 20 hand-crafted 2D cut-out sprites (transparent PNGs) for Doc Cuoc — The One-Legged God.
Vietnamese coastal folklore illustrated style: crisp dark ink outlines, bronze-terracotta skin,
crimson-gold warrior sashes, nón lá villagers, Thuồng Luồng sea monster, and divine golden aura.
Run: python make_chars.py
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

INK      = (22, 16, 24, 255)
SKIN     = (216, 152, 108, 255)
SKIN_D   = (176, 114, 76, 255)
SKIN_V   = (236, 194, 160, 255)
HAIR     = (24, 20, 30, 255)
WHITE    = (252, 248, 240, 255)
CREAM    = (240, 226, 194, 255)
GOLD     = (248, 196, 68, 255)
GOLD_D   = (194, 138, 32, 255)
GOLD_L   = (255, 236, 158, 255)
CRIMSON  = (198, 36, 38, 255)
CRIM_D   = (132, 20, 24, 255)
BRONZE   = (156, 128, 76, 255)
BRONZE_D = (96, 76, 44, 255)
STEEL    = (182, 196, 210, 255)
STEEL_D  = (106, 120, 136, 255)
BROWN    = (124, 78, 46, 255)
BROWN_D  = (78, 48, 28, 255)
INDIGO   = (52, 74, 112, 255)
INDIGO_D = (32, 46, 74, 255)
STRAW    = (228, 196, 124, 255)
STRAW_D  = (178, 144, 78, 255)
SEA_G    = (34, 124, 116, 255)
SEA_D    = (18, 68, 74, 255)
SEA_L    = (98, 204, 186, 255)
FOAM     = (228, 248, 252, 235)
RAIDER   = (52, 44, 58, 255)
RAIDER_D = (30, 24, 36, 255)
FIRE     = (255, 134, 36, 255)
HEART_R  = (244, 62, 68, 255)

def P(x, y): return (x * K, y * K)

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
# HELPER MOTIFS
# ==============================================================================
def draw_axe(p, x0, y0, x1, y1, blade_side=1, scale=1.0, glow=False):
    """Massive Vietnamese Dong-Son inspired bronze battle axe."""
    dx, dy = x1 - x0, y1 - y0
    L = max(1.0, math.hypot(dx, dy))
    ux, uy = dx / L, dy / L
    nx, ny = -uy * blade_side, ux * blade_side  # perpendicular outward

    # Wooden/bronze-bound shaft
    p.line([(x0, y0), (x1, y1)], int(28 * scale), BROWN)
    p.circle(x0, y0, int(18 * scale), GOLD)
    p.circle(x1, y1, int(20 * scale), GOLD)

    # Massive curved bronze crescent blade near (x1, y1)
    bx, by = x1 - ux * 55 * scale, y1 - uy * 55 * scale
    tip1 = (bx + ux * 105 * scale + nx * 135 * scale, by + uy * 105 * scale + ny * 135 * scale)
    mid1 = (bx + ux * 45 * scale + nx * 170 * scale,  by + uy * 45 * scale + ny * 170 * scale)
    mid2 = (bx - ux * 45 * scale + nx * 170 * scale,  by - uy * 45 * scale + ny * 170 * scale)
    tip2 = (bx - ux * 105 * scale + nx * 130 * scale, by - uy * 105 * scale + ny * 130 * scale)
    neck1 = (bx + ux * 42 * scale + nx * 18 * scale,  by + uy * 42 * scale + ny * 18 * scale)
    neck2 = (bx - ux * 42 * scale + nx * 18 * scale,  by - uy * 42 * scale + ny * 18 * scale)
    # Small counter-spike
    sp1 = (bx + ux * 24 * scale - nx * 14 * scale, by + uy * 24 * scale - ny * 14 * scale)
    sp2 = (bx - nx * 62 * scale, by - ny * 62 * scale)
    sp3 = (bx - ux * 24 * scale - nx * 14 * scale, by - uy * 24 * scale - ny * 14 * scale)

    if glow:
        p.glow_poly([neck1, tip1, mid1, mid2, tip2, neck2], (255, 212, 92, 165), blur=36)
    p.poly([sp1, sp2, sp3], GOLD_D, ol=10)
    p.poly([neck1, tip1, mid1, mid2, tip2, neck2], BRONZE, ol=11)
    # Gleaming sharpened edge
    edge1 = (bx + ux * 92 * scale + nx * 116 * scale, by + uy * 92 * scale + ny * 116 * scale)
    edge2 = (bx - ux * 92 * scale + nx * 112 * scale, by - uy * 92 * scale + ny * 112 * scale)
    p.poly([edge1, tip1, mid1, mid2, tip2, edge2], GOLD_L, ol=0)
    # Dong Son sun ornament on blade
    cx_b, cy_b = bx + nx * 72 * scale, by + ny * 72 * scale
    p.circle(cx_b, cy_b, int(20 * scale), GOLD, ol=5)


def draw_non_la(p, cx, cy, w=185, h=86, tilt=0.0):
    """Iconic Vietnamese conical hat (nón lá)."""
    dx = math.sin(tilt) * h
    p.poly([(cx - w / 2, cy + 12), (cx + dx, cy - h), (cx + w / 2, cy + 12)], STRAW, ol=10)
    p.line([(cx - w * 0.44, cy + 4), (cx + w * 0.44, cy + 4)], 6, STRAW_D, ol=0)
    p.line([(cx - w * 0.28, cy - h * 0.36), (cx + w * 0.28, cy - h * 0.36)], 5, STRAW_D, ol=0)


def draw_heart(p, cx, cy, r=78, col=HEART_R, glow=True):
    if glow:
        p.glow_circle(cx, cy, r * 2.1, (255, 198, 72, 165), blur=55)
        p.glow_circle(cx, cy, r * 1.4, (255, 86, 86, 175), blur=36)
    pts = []
    for i in range(48):
        t = 2 * math.pi * i / 48
        hx = 16 * (math.sin(t) ** 3)
        hy = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + hx * (r / 17.5), cy + hy * (r / 17.5)))
    p.poly(pts, col, ol=10)
    p.circle(cx - r * 0.32, cy - r * 0.22, r * 0.16, GOLD_L, ol=0)


def draw_half_deity(side='right', pose='deity', skin=SKIN, gold_statue=False):
    """Draw Doc Cuoc's iconic HALF-BODIED giant silhouette.
    side='right' keeps the right half of the body (viewer's right, x >= cx);
    side='left'  keeps the left half (viewer's left, x <= cx).
    Clean golden energy aura illuminates the sacred split seam (heroic, non-gory).
    """
    p = Pen()
    s = 1 if side == 'right' else -1
    cx = 360 if side == 'right' else 440

    body_col = GOLD if gold_statue else skin
    body_shd = GOLD_D if gold_statue else SKIN_D
    cloth_col = CRIMSON if not gold_statue else (188, 42, 34, 255)

    # Divine golden aura along the vertical split line
    aura_col = (255, 212, 92, 170) if pose != 'heart' else (255, 196, 86, 200)
    p.glow_poly([(cx - 18 * s, 190), (cx + 42 * s, 190), (cx + 35 * s, 1080), (cx - 18 * s, 1080)], aura_col, blur=42)
    p.glow_circle(cx + 15 * s, 480, 210, (255, 206, 88, 90), blur=60)

    # Flowing scarlet warrior sash behind
    if pose in ('leap', 'sea_battle'):
        p.poly([(cx, 560), (cx + 210 * s, 510), (cx + 275 * s, 635), (cx + 170 * s, 720), (cx, 660)], CRIM_D, ol=9)
    else:
        p.poly([(cx, 575), (cx + 155 * s, 620), (cx + 195 * s, 855), (cx + 95 * s, 880), (cx, 720)], CRIM_D, ol=9)

    # SINGLE MUSCULAR LEG (planted or leaping)
    if pose == 'leap':
        p.poly([(cx, 690), (cx + 112 * s, 690), (cx + 150 * s, 875), (cx + 88 * s, 1030), (cx + 24 * s, 1020), (cx + 48 * s, 860), (cx, 790)], body_col)
        p.ellipse((min(cx + 12 * s, cx + 118 * s), 995, max(cx + 12 * s, cx + 118 * s), 1065), body_shd)
    elif pose == 'smash':
        p.poly([(cx, 685), (cx + 118 * s, 685), (cx + 152 * s, 910), (cx + 135 * s, 1105), (cx + 36 * s, 1105), (cx + 48 * s, 895), (cx, 790)], body_col)
        p.ellipse((min(cx + 26 * s, cx + 158 * s), 1075, max(cx + 26 * s, cx + 158 * s), 1142), body_shd)
    else:
        p.poly([(cx, 690), (cx + 112 * s, 695), (cx + 124 * s, 910), (cx + 112 * s, 1110), (cx + 24 * s, 1110), (cx + 34 * s, 900), (cx, 790)], body_col)
        p.ellipse((min(cx + 16 * s, cx + 148 * s), 1082, max(cx + 16 * s, cx + 148 * s), 1146), body_shd)

    # HALF TORSO (broad, heroic muscular shoulder & chest)
    p.poly([
        (cx, 355), (cx + 152 * s, 368), (cx + 178 * s, 455),
        (cx + 136 * s, 605), (cx + 118 * s, 700), (cx, 700)
    ], body_col)
    # Pectoral & abs shading detail
    p.arc((min(cx + 12 * s, cx + 136 * s), 430, max(cx + 12 * s, cx + 136 * s), 510), 15, 165, w=8, fill=body_shd)

    # Crimson & Gold Vietnamese warrior loincloth (khố) + waist belt
    p.poly([
        (cx, 620), (cx + 136 * s, 620), (cx + 148 * s, 748),
        (cx + 88 * s, 792), (cx, 780)
    ], cloth_col)
    p.poly([(cx, 610), (cx + 142 * s, 610), (cx + 142 * s, 652), (cx, 652)], GOLD, ol=9)
    # Gold shoulder strap / pectoral band
    p.poly([(cx, 445), (cx + 136 * s, 370), (cx + 156 * s, 404), (cx, 488)], GOLD, ol=8)

    # HALF HEAD & NECK (clean vertical split on x = cx)
    p.poly([(cx, 305), (cx + 58 * s, 305), (cx + 66 * s, 370), (cx, 370)], body_col, ol=9)
    head_pts = [
        (cx, 156), (cx + 56 * s, 160), (cx + 104 * s, 198),
        (cx + 114 * s, 265), (cx + 92 * s, 330), (cx + 42 * s, 356), (cx, 358)
    ]
    p.poly(head_pts, body_col)
    # Ear
    p.circle(cx + 112 * s, 268, 22, body_shd, ol=9)
    # Swept dark hair + crimson headband (khăn đỏ)
    hair_pts = [
        (cx, 140), (cx + 86 * s, 146), (cx + 142 * s, 192),
        (cx + 168 * s, 268), (cx + 124 * s, 255), (cx + 102 * s, 204), (cx, 186)
    ]
    p.poly(hair_pts, HAIR if not gold_statue else GOLD_D)
    p.poly([(cx, 188), (cx + 118 * s, 194), (cx + 124 * s, 226), (cx, 220)], cloth_col, ol=8)
    # Trailing headband ribbon
    p.poly([(cx + 116 * s, 202), (cx + 215 * s, 185), (cx + 240 * s, 222), (cx + 122 * s, 224)], cloth_col, ol=8)

    # ONE FIERCE GLOWING EYE, BROW, HALF NOSE & RESOLUTE MOUTH
    ex = cx + 52 * s
    if pose in ('statue', 'heart'):
        p.arc((ex - 26, 244, ex + 26, 276), 195, 345, w=9, fill=INK)
        p.line([(cx + 18 * s, 232), (cx + 82 * s, 238)], 9, HAIR, ol=0)
        p.line([(cx + 4 * s, 314), (cx + 44 * s, 308)], 9, INK, ol=0)
    else:
        p.ellipse((ex - 24, 246, ex + 24, 276), WHITE, ol=7)
        p.circle(ex + 2 * s, 261, 12, GOLD if pose != 'half_detail' else CRIMSON, ol=4)
        p.circle(ex + 2 * s, 261, 5, INK, ol=0)
        # Fierce angled eyebrow
        p.line([(cx + 14 * s, 238), (cx + 84 * s, 220)], 11, HAIR, ol=0)
        # Half mustache / determined mouth
        p.line([(cx + 4 * s, 312), (cx + 48 * s, 322)], 9, INK, ol=0)

    # SINGLE POWERFUL ARM + GIANT BRONZE AXE
    if pose == 'deity':
        p.line([(cx + 148 * s, 415), (cx + 230 * s, 505), (cx + 215 * s, 605)], 48, body_col)
        p.circle(cx + 215 * s, 605, 32, GOLD, ol=9)
        draw_axe(p, cx + 195 * s, 1080, cx + 235 * s, 200, blade_side=s, scale=1.08, glow=True)
        p.circle(cx + 215 * s, 605, 30, body_col, ol=10)
    elif pose == 'half_detail':
        p.line([(cx + 148 * s, 415), (cx + 240 * s, 480), (cx + 255 * s, 370)], 50, body_col)
        p.circle(cx + 255 * s, 365, 32, body_col, ol=10)
        draw_axe(p, cx + 225 * s, 820, cx + 275 * s, 175, blade_side=s, scale=0.95, glow=True)
        p.circle(cx + 255 * s, 365, 28, body_col, ol=9)
    elif pose == 'smash':
        # Downward crushing axe swing with fiery shockwave arc
        p.glow_poly([(cx + 120 * s, 260), (cx + 390 * s, 420), (cx + 360 * s, 820), (cx + 160 * s, 740)], (255, 162, 54, 155), blur=30)
        p.line([(cx + 148 * s, 415), (cx + 245 * s, 455), (cx + 275 * s, 565)], 50, body_col)
        draw_axe(p, cx + 120 * s, 420, cx + 380 * s, 760, blade_side=-s, scale=1.15, glow=True)
        p.circle(cx + 275 * s, 565, 30, body_col, ol=10)
    elif pose == 'leap':
        # Leaping into ocean waves, axe raised high overhead
        p.line([(cx + 142 * s, 415), (cx + 215 * s, 315), (cx + 175 * s, 215)], 48, body_col)
        draw_axe(p, cx + 340 * s, 390, cx + 60 * s, 125, blade_side=s, scale=1.02, glow=True)
        p.circle(cx + 175 * s, 215, 28, body_col, ol=10)
        # Ocean splash around leaping foot
        p.poly([(cx - 50, 1020), (cx + 60, 960), (cx + 180, 1030), (cx + 220, 1110), (cx - 80, 1110)], FOAM, ol=8)
    elif pose == 'sea_battle':
        # Horizontal sweeping axe slash in churning ocean spray
        p.glow_poly([(cx + 40 * s, 520), (cx + 380 * s, 460), (cx + 370 * s, 690), (cx + 70 * s, 650)], (98, 224, 214, 165), blur=28)
        p.line([(cx + 142 * s, 415), (cx + 240 * s, 475), (cx + 285 * s, 530)], 48, body_col)
        draw_axe(p, cx + 115 * s, 565, cx + 375 * s, 480, blade_side=s, scale=1.10, glow=True)
        p.circle(cx + 285 * s, 530, 29, body_col, ol=10)
        p.poly([(cx - 120, 980), (cx + 20, 910), (cx + 150, 975), (cx + 240, 1090), (cx - 160, 1090)], SEA_L, ol=8)
    elif pose == 'statue':
        p.line([(cx + 148 * s, 415), (cx + 215 * s, 515), (cx + 195 * s, 600)], 46, body_col)
        draw_axe(p, cx + 188 * s, 1020, cx + 212 * s, 215, blade_side=s, scale=0.98, glow=True)
        p.circle(cx + 195 * s, 600, 28, body_col, ol=10)
        # Ornate gilded lotus pedestal under statue
        p.poly([(cx - 125, 1080), (cx + 185, 1080), (cx + 225, 1175), (cx - 165, 1175)], GOLD_D, ol=10)
        p.poly([(cx - 95, 1045), (cx + 155, 1045), (cx + 175, 1085), (cx - 115, 1085)], CRIMSON, ol=9)
    elif pose == 'heart':
        # Hand gently over chest as a radiant WHOLE heart shines across the split line
        p.line([(cx + 148 * s, 415), (cx + 212 * s, 510), (cx + 108 * s, 520)], 46, body_col)
        p.circle(cx + 104 * s, 520, 28, body_col, ol=10)

    # Luminous sacred golden vertical seam edge (clearly shows the half-body cut cleanly!)
    p.line([(cx, 152), (cx, 780)], 11, GOLD_L, ol=4)
    for gy in (230, 360, 500, 640, 745):
        p.circle(cx, gy, 10, WHITE, ol=0)

    if pose == 'heart':
        draw_heart(p, cx, 495, r=86, col=HEART_R, glow=True)

    return p


def draw_whole_giant(pose='friendly'):
    """Draw the WHOLE benevolent Vietnamese giant BEFORE his legendary sacrifice."""
    p = Pen()
    cx = 400

    if pose == 'split':
        # Blinding divine golden light column cleaving the giant cleanly into two halves
        p.glow_poly([(cx - 48, 80), (cx + 48, 80), (cx + 72, 1140), (cx - 72, 1140)], (255, 224, 112, 230), blur=46)
        # Draw left & right halves separated by 44px with blazing crack between them
        for s in (-1, 1):
            ox = cx + s * 32
            # Leg + foot
            p.poly([(ox, 685), (ox + 102 * s, 685), (ox + 114 * s, 1085), (ox + 26 * s, 1085), (ox, 790)], SKIN)
            p.ellipse((min(ox + 16 * s, ox + 132 * s), 1062, max(ox + 16 * s, ox + 132 * s), 1126), SKIN_D)
            # Torso
            p.poly([(ox, 360), (ox + 142 * s, 372), (ox + 160 * s, 465), (ox + 116 * s, 695), (ox, 695)], SKIN)
            p.poly([(ox, 615), (ox + 128 * s, 615), (ox + 136 * s, 760), (ox, 765)], CRIMSON)
            p.poly([(ox, 608), (ox + 132 * s, 608), (ox + 132 * s, 646), (ox, 646)], GOLD, ol=8)
            # Half head
            p.poly([(ox, 162), (ox + 96 * s, 198), (ox + 104 * s, 275), (ox + 58 * s, 352), (ox, 355)], SKIN)
            p.poly([(ox, 146), (ox + 118 * s, 185), (ox + 104 * s, 222), (ox, 196)], HAIR)
            p.poly([(ox, 192), (ox + 112 * s, 198), (ox + 112 * s, 224), (ox, 218)], CRIMSON, ol=7)
            p.circle(ox + 48 * s, 264, 14, GOLD_L, ol=4)
            # Outstretched arm
            p.line([(ox + 136 * s, 420), (ox + 225 * s, 495), (ox + 265 * s, 560)], 44, SKIN)
            p.line([(ox, 160), (ox, 768)], 12, GOLD_L, ol=4)
        # Blazing central lightning bolt & downward-cleaving axe flash
        p.poly([(cx - 18, 60), (cx + 18, 60), (cx + 9, 1140), (cx - 9, 1140)], WHITE, ol=0)
        draw_axe(p, cx - 220, 120, cx + 10, 130, blade_side=-1, scale=1.02, glow=True)
        return p

    # Soft warm heroic rim aura
    if pose == 'axe_raise':
        p.glow_circle(cx, 380, 270, (255, 200, 82, 130), blur=60)

    # Flowing scarlet sash behind
    p.poly([(cx - 115, 600), (cx - 185, 860), (cx - 75, 880), (cx + 75, 880), (cx + 185, 860), (cx + 115, 600)], CRIM_D, ol=9)

    # BOTH MUSCULAR LEGS
    for s in (-1, 1):
        p.poly([
            (cx + 12 * s, 680), (cx + 118 * s, 685), (cx + 136 * s, 910),
            (cx + 128 * s, 1110), (cx + 38 * s, 1110), (cx + 42 * s, 895), (cx + 12 * s, 770)
        ], SKIN)
        p.ellipse((min(cx + 30 * s, cx + 152 * s), 1080, max(cx + 30 * s, cx + 152 * s), 1145), SKIN_D)

    # BROAD WHOLE TORSO
    p.poly([
        (cx - 155, 368), (cx + 155, 368), (cx + 182, 465),
        (cx + 128, 695), (cx - 128, 695), (cx - 182, 465)
    ], SKIN)
    p.arc((cx - 125, 430, cx - 10, 505), 15, 165, w=8, fill=SKIN_D)
    p.arc((cx + 10, 430, cx + 125, 505), 15, 165, w=8, fill=SKIN_D)

    # Crimson & gold loincloth (khố) + crossed golden baldric
    p.poly([(cx - 134, 618), (cx + 134, 618), (cx + 148, 765), (cx, 815), (cx - 148, 765)], CRIMSON)
    p.poly([(cx - 140, 608), (cx + 140, 608), (cx + 140, 650), (cx - 140, 650)], GOLD, ol=9)
    p.poly([(cx - 138, 372), (cx - 110, 368), (cx + 122, 608), (cx + 88, 608)], GOLD, ol=8)

    # WHOLE HEAD & NECK
    p.poly([(cx - 56, 305), (cx + 56, 305), (cx + 66, 372), (cx - 66, 372)], SKIN, ol=9)
    p.ellipse((cx - 108, 158, cx + 108, 358), SKIN)
    p.circle(cx - 110, 266, 20, SKIN_D, ol=9)
    p.circle(cx + 110, 266, 20, SKIN_D, ol=9)
    # Hair & crimson headband
    p.poly([
        (cx - 112, 232), (cx - 126, 178), (cx - 52, 134), (cx, 128),
        (cx + 52, 134), (cx + 126, 178), (cx + 112, 232), (cx + 92, 192), (cx - 92, 192)
    ], HAIR)
    p.poly([(cx - 112, 190), (cx + 112, 190), (cx + 116, 222), (cx - 116, 222)], CRIMSON, ol=8)
    p.poly([(cx + 108, 198), (cx + 205, 178), (cx + 228, 215), (cx + 112, 220)], CRIMSON, ol=8)

    # FACIAL EXPRESSIONS
    if pose == 'friendly':
        p.arc((cx - 72, 242, cx - 22, 276), 195, 345, w=9, fill=INK)
        p.arc((cx + 22, 242, cx + 72, 276), 195, 345, w=9, fill=INK)
        p.line([(cx - 78, 226), (cx - 22, 224)], 9, HAIR, ol=0)
        p.line([(cx + 22, 224), (cx + 78, 226)], 9, HAIR, ol=0)
        p.arc((cx - 42, 294, cx + 42, 336), 12, 168, w=9, fill=INK)
    elif pose == 'protector':
        for s in (-1, 1):
            p.circle(cx + 46 * s, 258, 14, INK, ol=0)
            p.circle(cx + 42 * s, 253, 5, WHITE, ol=0)
        p.line([(cx - 78, 226), (cx - 18, 236)], 10, HAIR, ol=0)
        p.line([(cx + 18, 236), (cx + 78, 226)], 10, HAIR, ol=0)
        p.arc((cx - 38, 298, cx + 38, 334), 15, 165, w=9, fill=INK)
    elif pose == 'dilemma':
        for s in (-1, 1):
            p.ellipse((cx + 46 * s - 22, 244, cx + 46 * s + 22, 276), WHITE, ol=6)
            p.circle(cx + 48 * s, 260, 10, INK, ol=0)
        p.line([(cx - 78, 236), (cx - 18, 218)], 10, HAIR, ol=0)
        p.line([(cx + 18, 218), (cx + 78, 236)], 10, HAIR, ol=0)
        p.arc((cx - 34, 306, cx + 34, 344), 200, 340, w=9, fill=INK)
    elif pose == 'axe_raise':
        for s in (-1, 1):
            p.ellipse((cx + 46 * s - 22, 246, cx + 46 * s + 22, 274), WHITE, ol=6)
            p.circle(cx + 46 * s, 260, 11, GOLD, ol=3)
            p.circle(cx + 46 * s, 260, 5, INK, ol=0)
        p.line([(cx - 80, 222), (cx - 16, 240)], 11, HAIR, ol=0)
        p.line([(cx + 16, 240), (cx + 80, 222)], 11, HAIR, ol=0)
        p.line([(cx - 34, 316), (cx + 34, 316)], 10, INK, ol=0)

    # ARMS
    if pose == 'friendly':
        p.line([(cx - 150, 415), (cx - 215, 515), (cx - 185, 605)], 46, SKIN)
        p.line([(cx + 150, 415), (cx + 245, 360), (cx + 275, 255)], 46, SKIN)
        p.circle(cx + 275, 250, 30, SKIN, ol=10)
    elif pose == 'protector':
        p.line([(cx - 150, 415), (cx - 235, 515), (cx - 155, 615)], 46, SKIN)
        p.line([(cx + 150, 415), (cx + 240, 475), (cx + 225, 365)], 46, SKIN)
        draw_axe(p, cx + 195, 760, cx + 255, 165, blade_side=1, scale=0.95, glow=False)
        p.circle(cx + 225, 365, 30, SKIN, ol=10)
    elif pose == 'dilemma':
        # Both arms torn wide between left (sea) and right (land)
        p.line([(cx - 150, 415), (cx - 265, 435), (cx - 335, 385)], 46, SKIN)
        p.line([(cx + 150, 415), (cx + 265, 435), (cx + 335, 385)], 46, SKIN)
        p.circle(cx - 335, 385, 28, SKIN, ol=10)
        p.circle(cx + 335, 385, 28, SKIN, ol=10)
    elif pose == 'axe_raise':
        # Both hands gripping massive glowing axe raised high overhead!
        p.line([(cx - 150, 415), (cx - 200, 275), (cx - 95, 175)], 46, SKIN)
        p.line([(cx + 150, 415), (cx + 200, 275), (cx + 95, 175)], 46, SKIN)
        draw_axe(p, cx - 220, 185, cx + 245, 145, blade_side=-1, scale=1.12, glow=True)
        p.circle(cx - 95, 175, 28, SKIN, ol=10)
        p.circle(cx + 95, 175, 28, SKIN, ol=10)

    return p


# ==============================================================================
# SUPPORTING CAST: VIETNAMESE VILLAGERS, FISHERMEN, SEA MONSTER, INVADERS
# ==============================================================================
def draw_villager_pair(mode='happy'):
    p = Pen(920, 1100)
    specs = [
        (290, 285, INDIGO, INDIGO_D, -0.06),
        (630, 315, BROWN,  BROWN_D,   0.06),
    ]
    for cx, cy, col, col_d, tilt in specs:
        # Legs
        p.line([(cx - 34, cy + 430), (cx - 42, cy + 700)], 32, col_d)
        p.line([(cx + 34, cy + 430), (cx + 42, cy + 700)], 32, col_d)
        # Traditional áo bà ba tunic
        p.poly([(cx - 88, cy + 125), (cx + 88, cy + 125), (cx + 115, cy + 475), (cx - 115, cy + 475)], col)
        p.poly([(cx - 92, cy + 320), (cx + 92, cy + 320), (cx + 96, cy + 356), (cx - 96, cy + 356)], CREAM, ol=7)
        # Head
        p.circle(cx, cy + 48, 72, SKIN_V)
        if mode == 'pray':
            p.arc((cx - 44, cy + 36, cx - 12, cy + 58), 195, 345, w=7, fill=INK)
            p.arc((cx + 12, cy + 36, cx + 44, cy + 58), 195, 345, w=7, fill=INK)
            p.arc((cx - 18, cy + 72, cx + 18, cy + 92), 15, 165, w=6, fill=INK)
            # Clasped hands holding lit incense sticks
            p.line([(cx - 84, cy + 175), (cx - 28, cy + 265)], 28, col)
            p.line([(cx + 84, cy + 175), (cx + 28, cy + 265)], 28, col)
            p.circle(cx, cy + 262, 24, SKIN_V, ol=8)
            for dx in (-12, 0, 12):
                p.line([(cx + dx * 0.4, cy + 255), (cx + dx, cy + 150)], 5, CRIMSON, ol=0)
                p.circle(cx + dx, cy + 148, 8, FIRE, ol=0)
        elif mode == 'build':
            p.circle(cx - 26, cy + 44, 9, INK, ol=0)
            p.circle(cx + 26, cy + 44, 9, INK, ol=0)
            p.arc((cx - 20, cy + 70, cx + 20, cy + 92), 12, 168, w=7, fill=INK)
            p.line([(cx - 86, cy + 175), (cx - 108, cy + 120)], 28, col)
            p.line([(cx + 86, cy + 175), (cx + 108, cy + 120)], 28, col)
        else:  # happy
            p.arc((cx - 44, cy + 34, cx - 12, cy + 58), 195, 345, w=7, fill=INK)
            p.arc((cx + 12, cy + 34, cx + 44, cy + 58), 195, 345, w=7, fill=INK)
            p.arc((cx - 24, cy + 68, cx + 24, cy + 96), 12, 168, w=7, fill=INK)
            p.line([(cx - 86, cy + 175), (cx - 135, cy + 280)], 28, col)
            p.line([(cx + 86, cy + 175), (cx + 145, cy + 225)], 28, col)
        draw_non_la(p, cx, cy - 10, w=205, h=92, tilt=tilt)

    if mode == 'build':
        # Shared timber roof beam being carried by both villagers!
        p.poly([(145, 385), (785, 415), (780, 472), (140, 442)], CRIMSON, ol=10)
        p.poly([(165, 398), (765, 426), (762, 442), (162, 414)], GOLD, ol=0)
    elif mode == 'happy':
        # Woven fish basket between them
        p.poly([(390, 620), (530, 620), (508, 745), (412, 745)], STRAW_D, ol=9)
        p.ellipse((410, 588, 510, 642), SEA_L, ol=7)
    return p


def draw_fishermen_boat(mode='panic'):
    p = Pen(1040, 960)
    # Two fishermen inside traditional curved wooden boat
    for cx, cy, col, tilt in [(365, 320, INDIGO, -0.10 if mode == 'panic' else -0.04),
                               (655, 340, BROWN,   0.10 if mode == 'panic' else  0.04)]:
        p.poly([(cx - 72, cy + 98), (cx + 72, cy + 98), (cx + 90, cy + 345), (cx - 90, cy + 345)], col)
        p.circle(cx, cy + 36, 62, SKIN_V)
        if mode == 'panic':
            p.ellipse((cx - 38, cy + 22, cx - 10, cy + 48), WHITE, ol=5)
            p.ellipse((cx + 10, cy + 22, cx + 38, cy + 48), WHITE, ol=5)
            p.circle(cx - 24, cy + 35, 6, INK, ol=0)
            p.circle(cx + 24, cy + 35, 6, INK, ol=0)
            p.circle(cx, cy + 72, 16, INK, ol=0)
            p.line([(cx - 70, cy + 145), (cx - 140, cy + 68)], 24, col)
            p.line([(cx + 70, cy + 145), (cx + 140, cy + 68)], 24, col)
        else:
            p.arc((cx - 38, cy + 28, cx - 10, cy + 48), 195, 345, w=6, fill=INK)
            p.arc((cx + 10, cy + 28, cx + 38, cy + 48), 195, 345, w=6, fill=INK)
            p.arc((cx - 16, cy + 62, cx + 16, cy + 78), 15, 165, w=6, fill=INK)
            p.line([(cx - 68, cy + 148), (cx - 20, cy + 218)], 24, col)
            p.line([(cx + 68, cy + 148), (cx + 20, cy + 218)], 24, col)
            p.circle(cx, cy + 215, 20, SKIN_V, ol=7)
            for dx in (-8, 0, 8):
                p.line([(cx, cy + 210), (cx + dx, cy + 128)], 4, CRIMSON, ol=0)
                p.circle(cx + dx, cy + 125, 7, FIRE, ol=0)
        draw_non_la(p, cx, cy - 12, w=175, h=80, tilt=tilt)

    # Curved Vietnamese wooden boat hull (thuyền mộc) with painted eye on prow
    p.poly([(65, 585), (220, 625), (820, 625), (975, 585), (865, 785), (175, 785)], BROWN, ol=11)
    p.poly([(135, 650), (905, 650), (885, 695), (155, 695)], BROWN_D, ol=0)
    # Traditional Vietnamese protective boat eye (mắt thuyền)
    p.ellipse((150, 650, 215, 695), WHITE, ol=6)
    p.circle(182, 672, 13, CRIMSON, ol=4)
    # Waves splashing around hull
    p.poly([(30, 765), (180, 725), (340, 775), (520, 720), (700, 775), (880, 730), (1010, 775), (990, 865), (50, 865)],
           FOAM if mode == 'panic' else SEA_L, ol=9)
    return p


def draw_sea_monster(struck=False):
    """Fearsome Vietnamese sea monster (Thuồng Luồng / ocean dragon-serpent)."""
    p = Pen(960, 1120)
    # Glowing eerie teal aura
    p.glow_circle(480, 520, 320, (46, 198, 178, 120) if not struck else (255, 192, 72, 160), blur=60)

    # Smooth S-curved serpentine coils rising from ocean waves
    coil_back = [(140 + i * 38, 945 - int(265 * math.sin(i * math.pi / 17))) for i in range(18)]
    p.line(coil_back, 112, SEA_D)
    neck_pts = [(195 + int(i * 22), 925 - int(i * 42) - int(35 * math.sin(i * 0.45))) for i in range(16)]
    p.line(neck_pts, 124, SEA_G)

    # Jagged crimson-gold dorsal spines along neck/back
    for idx in (4, 7, 10, 13):
        sx, sy = neck_pts[idx]
        p.poly([(sx - 44, sy + 18), (sx - 108, sy - 38), (sx - 12, sy - 28)], CRIMSON, ol=9)

    # Massive horned sea-dragon head & roaring fanged jaws
    hx, hy = 545, 305
    if struck:
        hx += 38; hy -= 22
    # Horns
    p.poly([(hx - 75, hy - 70), (hx - 165, hy - 210), (hx - 35, hy - 95)], GOLD_D, ol=9)
    p.poly([(hx + 10, hy - 85), (hx - 35, hy - 220), (hx + 52, hy - 95)], GOLD_D, ol=9)
    # Upper snout
    p.poly([(hx - 110, hy - 75), (hx + 135, hy - 95), (hx + 235, hy - 18), (hx + 160, hy + 28), (hx - 95, hy + 22)], SEA_G)
    # Lower jaw roaring wide
    p.poly([(hx - 85, hy + 32), (hx + 165, hy + 42), (hx + 215, hy + 118), (hx + 85, hy + 136), (hx - 95, hy + 96)], SEA_D)
    # Crimson inner mouth & sharp white fangs
    p.poly([(hx - 35, hy + 18), (hx + 175, hy + 18), (hx + 155, hy + 92), (hx - 35, hy + 82)], CRIM_D, ol=0)
    for fx in (hx + 30, hx + 82, hx + 132, hx + 178):
        p.poly([(fx - 14, hy + 16), (fx, hy + 56), (fx + 14, hy + 16)], WHITE, ol=6)
    for fx in (hx + 45, hx + 105, hx + 156):
        p.poly([(fx - 12, hy + 96), (fx, hy + 58), (fx + 12, hy + 96)], WHITE, ol=6)
    # Fierce glowing amber eye
    p.ellipse((hx - 24, hy - 64, hx + 44, hy - 16), GOLD_L if not struck else WHITE, ol=8)
    p.circle(hx + 14, hy - 40, 12, CRIMSON, ol=0)

    # Churning foam at base
    p.poly([(45, 925), (210, 860), (410, 935), (610, 855), (840, 920), (920, 1045), (30, 1045)], FOAM, ol=10)

    if struck:
        # Blazing golden axe-slash impact across monster!
        p.glow_poly([(240, 220), (790, 560), (745, 625), (195, 285)], (255, 212, 86, 220), blur=26)
        p.line([(215, 245), (765, 590)], 22, GOLD_L, ol=6)
        for sx, sy in [(450, 395), (560, 465), (340, 325)]:
            p.circle(sx, sy, 22, WHITE, ol=0)
    return p


def draw_invaders(crushed=False):
    """Ruthless dark-armored coastal invaders with spears, shields, and banners."""
    p = Pen(980, 1100)
    if not crushed:
        # Menacing dark-red battle aura
        p.glow_circle(490, 540, 310, (220, 48, 32, 115), blur=55)
        positions = [(235, 340, 0.90), (495, 290, 1.02), (755, 355, 0.90)]
        for cx, cy, sc in positions:
            # Dark jagged banner / spear behind
            p.line([(cx - 55 * sc, cy + 520 * sc), (cx - 115 * sc, cy - 165 * sc)], int(16 * sc), BROWN_D)
            p.poly([(cx - 115 * sc, cy - 165 * sc), (cx - 145 * sc, cy - 240 * sc), (cx - 82 * sc, cy - 175 * sc)], STEEL, ol=7)
            # Legs
            p.line([(cx - 38 * sc, cy + 430 * sc), (cx - 58 * sc, cy + 695 * sc)], int(36 * sc), RAIDER_D)
            p.line([(cx + 38 * sc, cy + 430 * sc), (cx + 62 * sc, cy + 695 * sc)], int(36 * sc), RAIDER_D)
            # Spiked dark armor torso
            p.poly([
                (cx - 108 * sc, cy + 140 * sc), (cx + 108 * sc, cy + 140 * sc),
                (cx + 95 * sc, cy + 460 * sc), (cx - 95 * sc, cy + 460 * sc)
            ], RAIDER)
            p.poly([(cx - 135 * sc, cy + 125 * sc), (cx - 70 * sc, cy + 135 * sc), (cx - 82 * sc, cy + 205 * sc)], CRIM_D, ol=8)
            p.poly([(cx + 135 * sc, cy + 125 * sc), (cx + 70 * sc, cy + 135 * sc), (cx + 82 * sc, cy + 205 * sc)], CRIM_D, ol=8)
            # Helmeted head with menacing glowing red eyes
            p.circle(cx, cy + 58 * sc, int(68 * sc), RAIDER_D)
            p.poly([
                (cx - 82 * sc, cy + 38 * sc), (cx, cy - 42 * sc), (cx + 82 * sc, cy + 38 * sc)
            ], STEEL_D, ol=9)
            p.circle(cx - 24 * sc, cy + 58 * sc, int(11 * sc), FIRE, ol=0)
            p.circle(cx + 24 * sc, cy + 58 * sc, int(11 * sc), FIRE, ol=0)
            # Raised curved sword
            p.line([(cx + 90 * sc, cy + 190 * sc), (cx + 165 * sc, cy + 95 * sc)], int(30 * sc), RAIDER)
            p.poly([
                (cx + 155 * sc, cy + 95 * sc), (cx + 215 * sc, cy - 75 * sc),
                (cx + 178 * sc, cy - 60 * sc), (cx + 132 * sc, cy + 92 * sc)
            ], STEEL, ol=8)
    else:
        # Invaders blasted backward in golden shockwave dust!
        p.glow_circle(490, 580, 320, (255, 198, 78, 165), blur=55)
        for (cx, cy, ang) in [(260, 520, -0.55), (540, 440, 0.45), (760, 620, 0.72)]:
            dx, dy = math.sin(ang) * 140, math.cos(ang) * 140
            p.line([(cx - dx, cy - dy), (cx + dx, cy + dy)], 62, RAIDER)
            p.circle(cx - dx * 0.9, cy - dy * 0.9, 52, RAIDER_D)
            p.line([(cx - 90, cy - 160), (cx + 120, cy + 140)], 14, BROWN_D)
        # Impact shockwave rings & sparks
        p.arc((120, 260, 860, 920), 200, 340, w=18, fill=GOLD_L)
        for sx, sy in [(210, 360), (490, 290), (740, 410), (390, 690)]:
            p.circle(sx, sy, 20, WHITE, ol=0)
    return p


if __name__ == '__main__':
    print('Generating 20 Doc Cuoc 2D character sprites ->', OUT)
    draw_half_deity('right', 'deity').save('doccuoc_deity')
    draw_half_deity('right', 'half_detail').save('doccuoc_half_detail')
    draw_half_deity('right', 'heart').save('doccuoc_heart_glow')
    draw_half_deity('right', 'smash').save('doccuoc_land_smash')
    draw_half_deity('left',  'leap').save('doccuoc_sea_leap')
    draw_half_deity('left',  'sea_battle').save('doccuoc_sea_battle')
    draw_half_deity('right', 'statue', gold_statue=True).save('doccuoc_temple_statue')

    draw_whole_giant('friendly').save('giant_friendly')
    draw_whole_giant('protector').save('giant_protector')
    draw_whole_giant('dilemma').save('giant_dilemma')
    draw_whole_giant('axe_raise').save('giant_axe_raise')
    draw_whole_giant('split').save('giant_split_climax')

    draw_villager_pair('happy').save('villagers_happy')
    draw_villager_pair('build').save('villagers_build')
    draw_villager_pair('pray').save('villagers_pray')

    draw_fishermen_boat('panic').save('fishermen_panic')
    draw_fishermen_boat('pray').save('fishermen_pray_boat')

    draw_sea_monster(struck=False).save('sea_monster_roar')
    draw_sea_monster(struck=True).save('sea_monster_struck')

    draw_invaders(crushed=False).save('invaders_attack')
    draw_invaders(crushed=True).save('invaders_crushed')
    print('DONE: 21 sprites created in', OUT)
