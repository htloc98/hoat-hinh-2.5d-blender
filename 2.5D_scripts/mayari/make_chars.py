"""Draw all 22 upgraded v2.0 Storybook 2D cut-out sprites (transparent PNGs) for Mayari & Apolaki — Philippine Tagalog Mythology.
Powered by ../tools/char_art.py (StoryPen):
- Directional cel-shading + silver/gold rim light inside every shape
- Natural tapered oval storybook faces, ears, neck cast shadows, golden Tagalog jewelry & pleated silk robes
- STRICT back-to-front anatomical layering (halos, back hair, capes ALWAYS drawn BEFORE torso & face!)
- Visual continuity: Mayari has TWO luminous silver eyes pre-war (s08..s18) and ONE radiant eye + gentle
  moonlit scar on the darkened eye post-war (s04..s07, s19..s28)!
- Subtle gouache/paper grain finish for seamless cohesion with PBR + Painterly 2.5D ANIME CEL sets.
Run: python3 make_chars.py
"""
import math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
from char_art import StoryPen, draw_pleated_robe, draw_sparkle, _shade_rgb, _blend_rgb

OUT = os.path.join(HERE, 'chars')
os.makedirs(OUT, exist_ok=True)

INK        = (22, 18, 34, 255)
SKIN       = (226, 172, 132, 255)
SKIN_D     = (186, 130, 94, 255)
HAIR       = (24, 22, 38, 255)
WHITE      = (250, 252, 255, 255)
SILVER     = (210, 228, 250, 255)
SILVER_D   = (142, 168, 212, 255)
MOON_B     = (124, 178, 246, 255)
MOON_D     = (54, 84, 152, 255)
INDIGO     = (34, 48, 98, 255)
INDIGO_D   = (18, 26, 62, 255)
GOLD       = (246, 194, 62, 255)
GOLD_D     = (188, 132, 24, 255)
GOLD_L     = (255, 242, 168, 255)
SUN_ORG    = (248, 122, 36, 255)
CRIMSON    = (194, 42, 46, 255)
CRIM_D     = (124, 22, 30, 255)
BAMBOO     = (196, 168, 86, 255)
BAMBOO_D   = (126, 102, 42, 255)
SCAR_COL   = (156, 94, 124, 255)

RIM_MOON = (210, 234, 255)
RIM_SUN  = (255, 234, 166)


def make_pen():
    return StoryPen(800, 1200, final_scale=2, ss=2, ink=INK)


def save_sprite(p, name):
    p.save(os.path.join(OUT, name + '.png'), paper_grain=True)


# ==============================================================================
# MOTIF HELPERS
# ==============================================================================
def draw_lunar_halo(p, cx, cy, r=230):
    p.glow_circle(cx, cy, r * 1.50, (156, 210, 255, 160), blur=58)
    for i in range(20):
        a = i * 2 * math.pi / 20
        r0 = r * (0.84 if i % 2 == 0 else 0.90)
        r1 = r * (1.16 if i % 2 == 0 else 1.05)
        p.line([(cx + math.cos(a) * r0, cy + math.sin(a) * r0),
                (cx + math.cos(a) * r1, cy + math.sin(a) * r1)], 4, (226, 242, 255, 215), ol=0)
    p.arc((cx - r, cy - r, cx + r, cy + r), 0, 360, w=11, fill=SILVER)
    p.arc((cx - r * 0.85, cy - r * 0.85, cx + r * 0.85, cy + r * 0.85), 0, 360, w=5, fill=WHITE)


def draw_solar_halo(p, cx, cy, r=230):
    p.glow_circle(cx, cy, r * 1.52, (255, 180, 56, 175), blur=58)
    for i in range(16):
        a = i * 2 * math.pi / 16
        r0 = r * 0.78
        r1 = r * (1.26 if i % 2 == 0 else 1.12)
        p.line([(cx + math.cos(a) * r0, cy + math.sin(a) * r0),
                (cx + math.cos(a) * r1, cy + math.sin(a) * r1)], 9 if i % 2 == 0 else 5, GOLD_L, ol=0)
    p.arc((cx - r, cy - r, cx + r, cy + r), 0, 360, w=13, fill=GOLD)
    p.arc((cx - r * 0.86, cy - r * 0.86, cx + r * 0.86, cy + r * 0.86), 0, 360, w=5, fill=GOLD_L)


def draw_bamboo_club(p, x0, y0, x1, y1, scale=1.0):
    """Pre-colonial Philippine shaded heavy bamboo war club (yantok / panghampas) with carved nodes."""
    dx, dy = x1 - x0, y1 - y0
    L = max(1.0, math.hypot(dx, dy))
    nx, ny = -dy / L, dx / L
    r_base = 12 * scale
    r_tip = 20 * scale
    pts = [
        (x0 - nx * r_base, y0 - ny * r_base),
        (x0 + nx * r_base, y0 + ny * r_base),
        (x1 + nx * r_tip,  y1 + ny * r_tip),
        (x1 - nx * r_tip,  y1 - ny * r_tip),
    ]
    p.shaded_poly(pts, BAMBOO, ol=9, shadow=0.28, rim=0.30, rim_col=RIM_SUN)
    for k in (0.26, 0.54, 0.80):
        mx, my = x0 + dx * k, y0 + dy * k
        rk = (r_base + (r_tip - r_base) * k) * 1.15
        p.line([(mx - nx * rk, my - ny * rk), (mx + nx * rk, my + ny * rk)], int(8 * scale), BAMBOO_D, ol=0)
        p.line([(mx - nx * rk * 0.8 + dx / L * 4 * scale, my - ny * rk * 0.8 + dy / L * 4 * scale),
                (mx + nx * rk * 0.8 + dx / L * 4 * scale, my + ny * rk * 0.8 + dy / L * 4 * scale)],
               int(3.5 * scale), GOLD_L, ol=0)


def _draw_oval_head_base(p, cx, head_y, sc, rim_col, earrings=False):
    """Shared tapered oval storybook head base: shaded neck, ears, optional gold jewelry, tapered jaw, blush & nose."""
    # Shaded neck under chin
    p.shaded_poly([
        (cx - 26 * sc, head_y + 62 * sc), (cx + 26 * sc, head_y + 62 * sc),
        (cx + 32 * sc, head_y + 126 * sc), (cx - 32 * sc, head_y + 126 * sc),
    ], _shade_rgb(SKIN, 0.78), ol=8, shadow=0.20, rim=0.14, rim_col=rim_col)

    # Ears behind jaw
    p.shaded_ellipse((cx - 102 * sc, head_y - 16 * sc, cx - 72 * sc, head_y + 28 * sc), SKIN, ol=8, shadow=0.24, rim=0.22, rim_col=rim_col)
    p.shaded_ellipse((cx + 72 * sc, head_y - 16 * sc, cx + 102 * sc, head_y + 28 * sc), SKIN, ol=8, shadow=0.26, rim=0.12, rim_col=rim_col)
    if earrings:
        # Pre-colonial Philippine golden ear ornaments (panika / lingling-o)
        p.shaded_circle(cx - 88 * sc, head_y + 30 * sc, 13 * sc, GOLD, ol=4, shadow=0.20, rim=0.38)
        p.shaded_circle(cx + 88 * sc, head_y + 30 * sc, 13 * sc, GOLD, ol=4, shadow=0.20, rim=0.30)

    # Tapered oval storybook face
    pts_head = []
    for i in range(36):
        t = 2 * math.pi * i / 36
        rx = 88 * sc * (1.0 - 0.13 * max(0.0, math.sin(t)))
        ry = 95 * sc * (1.0 + 0.05 * max(0.0, math.sin(t)))
        pts_head.append((cx + math.cos(t) * rx, head_y + math.sin(t) * ry))
    p.shaded_poly(pts_head, SKIN, ol=10, shadow=0.20, rim=0.30, rim_col=rim_col)

    # Warm soft cheek blush & subtle nose bridge shadow
    p.glow_circle(cx - 48 * sc, head_y + 26 * sc, 21 * sc, (238, 136, 142, 110), blur=10)
    p.glow_circle(cx + 48 * sc, head_y + 26 * sc, 21 * sc, (238, 136, 142, 110), blur=10)
    p.arc((cx - 5 * sc, head_y + 4 * sc, cx + 7 * sc, head_y + 22 * sc), 300, 90, w=int(4.5 * sc), fill=_shade_rgb(SKIN, 0.72))


def draw_crescent_crown(p, cx, cy, r_outer, sc=1.0):
    """True hollow glowing silver crescent moon polygon (no opaque dark circle cutout!)."""
    pts = []
    # Outer arc from -20 deg to 200 deg (bottom U crescent)
    for i in range(25):
        a = math.radians(-18 + 216 * i / 24)
        pts.append((cx + math.cos(a) * r_outer, cy + math.sin(a) * r_outer))
    # Inner concave arc returning from 200 deg back to -20 deg, shifted upward
    r_in = r_outer * 0.78
    cy_in = cy - r_outer * 0.34
    for i in range(24, -1, -1):
        a = math.radians(-12 + 204 * i / 24)
        pts.append((cx + math.cos(a) * r_in, cy_in + math.sin(a) * r_in))
    p.glow_circle(cx, cy + r_outer * 0.12, r_outer * 1.15, (186, 224, 255, 140), blur=16)
    p.shaded_poly(pts, SILVER, ol=max(6, int(7 * sc)), shadow=0.18, rim=0.42, rim_col=WHITE[:3])


def _draw_hair_bangs(p, cx, head_y, sc, rim_col):
    """Glossy parted dark bangs strictly ABOVE eyebrows so cheeks stay 100% clear."""
    p.shaded_poly([
        (cx - 88 * sc, head_y - 24 * sc),
        (cx - 82 * sc, head_y - 78 * sc),
        (cx - 40 * sc, head_y - 98 * sc),
        (cx + 40 * sc, head_y - 98 * sc),
        (cx + 82 * sc, head_y - 78 * sc),
        (cx + 88 * sc, head_y - 24 * sc),
        (cx + 48 * sc, head_y - 52 * sc),
        (cx + 10 * sc, head_y - 36 * sc),
        (cx - 16 * sc, head_y - 54 * sc),
        (cx - 52 * sc, head_y - 38 * sc),
    ], HAIR, ol=8, shadow=0.22, rim=0.34, rim_col=rim_col)
    p.arc((cx - 64 * sc, head_y - 84 * sc, cx + 44 * sc, head_y - 38 * sc), 205, 315, w=int(6.5 * sc), fill=_blend_rgb(HAIR, rim_col, 0.36))


def draw_mayari(p, cx, y_feet, scale=1.0, one_eye=True, pose='serene', expr='serene', halo=True, club=False):
    """Mayari — Tagalog Goddess of the Moon in shaded silver-indigo pre-colonial silk & glowing crescent crown.
    STRICT BACK-TO-FRONT LAYERING: halo, back hair, draped silver cloak, pleated skirt, bodice, arms, head/face, crescent crown!
    """
    sc = scale
    head_y = y_feet - 620 * sc
    if halo:
        draw_lunar_halo(p, cx, head_y + 70 * sc, r=230 * sc)

    # --- LAYER 1 (BACK): Softly rounded flowing midnight hair & draped luminous silver moon-cloak ---
    hair_pts = []
    # Graceful rounded crown top arc behind head
    for i in range(15):
        a = math.radians(180 + 180 * i / 14)
        hair_pts.append((cx + math.cos(a) * 108 * sc, head_y - 16 * sc + math.sin(a) * 92 * sc))
    # Flowing tapered lower hair waves
    hair_pts += [
        (cx + 126 * sc, head_y + 95 * sc),
        (cx + 148 * sc, y_feet - 235 * sc),
        (cx + 88 * sc,  y_feet - 206 * sc),
        (cx,            y_feet - 248 * sc),
        (cx - 88 * sc,  y_feet - 206 * sc),
        (cx - 148 * sc, y_feet - 235 * sc),
        (cx - 126 * sc, head_y + 95 * sc),
    ]
    p.shaded_poly(hair_pts, HAIR, ol=10, shadow=0.25, rim=0.32, rim_col=RIM_MOON)
    p.shaded_poly([
        (cx - 102 * sc, y_feet - 510 * sc),
        (cx - 236 * sc, y_feet - 355 * sc),
        (cx - 202 * sc, y_feet - 82 * sc),
        (cx - 92 * sc,  y_feet - 178 * sc),
    ], SILVER, ol=9, shadow=0.26, rim=0.34, rim_col=WHITE[:3])
    p.shaded_poly([
        (cx + 102 * sc, y_feet - 510 * sc),
        (cx + 236 * sc, y_feet - 355 * sc),
        (cx + 202 * sc, y_feet - 82 * sc),
        (cx + 92 * sc,  y_feet - 178 * sc),
    ], SILVER, ol=9, shadow=0.28, rim=0.24, rim_col=WHITE[:3])

    # --- LAYER 2 (MID): Pleated royal indigo Tagalog saya skirt, gold embroidered hem & shaded bodice ---
    p.shaded_ellipse((cx - 72 * sc, y_feet - 36 * sc, cx - 18 * sc, y_feet - 4 * sc), GOLD_D, ol=6, shadow=0.25, rim=0.25)
    p.shaded_ellipse((cx + 18 * sc, y_feet - 36 * sc, cx + 72 * sc, y_feet - 4 * sc), GOLD_D, ol=6, shadow=0.25, rim=0.25)
    draw_pleated_robe(p, cx, y_feet - 418 * sc, y_feet - 16 * sc, 178 * sc, 296 * sc, INDIGO, ol=10, pleats=6, rim_col=RIM_MOON)
    # Embroidered silver-moon hem band with golden diamond accent line
    p.shaded_poly([
        (cx - 135 * sc, y_feet - 110 * sc), (cx + 135 * sc, y_feet - 110 * sc),
        (cx + 148 * sc, y_feet - 16 * sc),  (cx - 148 * sc, y_feet - 16 * sc),
    ], SILVER, ol=8, shadow=0.24, rim=0.32, rim_col=WHITE[:3])
    p.line([(cx - 134 * sc, y_feet - 64 * sc), (cx + 134 * sc, y_feet - 64 * sc)], int(9 * sc), GOLD, ol=0)
    for dx in (-90, -45, 0, 45, 90):
        draw_sparkle(p, cx + dx * sc, y_feet - 64 * sc, r=12 * sc, col=GOLD_L)

    # Shaded cerulean-moon bodice
    draw_pleated_robe(p, cx, y_feet - 526 * sc, y_feet - 386 * sc, 194 * sc, 206 * sc, MOON_D, ol=10, pleats=3, rim_col=RIM_MOON)
    # Pre-colonial Philippine golden collar necklace & jeweled waist belt
    p.arc((cx - 66 * sc, y_feet - 556 * sc, cx + 66 * sc, y_feet - 460 * sc), 14, 166, w=int(18 * sc), fill=GOLD)
    p.arc((cx - 52 * sc, y_feet - 546 * sc, cx + 52 * sc, y_feet - 472 * sc), 18, 162, w=int(7 * sc), fill=GOLD_L)
    p.shaded_poly([
        (cx - 99 * sc, y_feet - 418 * sc), (cx + 99 * sc, y_feet - 418 * sc),
        (cx + 104 * sc, y_feet - 370 * sc), (cx - 104 * sc, y_feet - 370 * sc),
    ], GOLD, ol=8, shadow=0.24, rim=0.36, rim_col=RIM_SUN)
    p.shaded_circle(cx, y_feet - 394 * sc, 22 * sc, SILVER, ol=5, shadow=0.18, rim=0.45, rim_col=WHITE[:3])

    # Arms with golden kalumbiga bracelets & optional bamboo war club
    sh_y = y_feet - 498 * sc
    if pose == 'fight':
        p.line([(cx - 88 * sc, sh_y), (cx - 155 * sc, sh_y + 42 * sc)], int(40 * sc), SKIN, ol=9)
        p.line([(cx + 88 * sc, sh_y), (cx + 175 * sc, sh_y - 65 * sc)], int(40 * sc), SKIN, ol=9)
        p.shaded_circle(cx - 162 * sc, sh_y + 46 * sc, 25 * sc, SKIN, ol=7, shadow=0.22, rim=0.28, rim_col=RIM_MOON)
        p.shaded_circle(cx + 182 * sc, sh_y - 72 * sc, 25 * sc, SKIN, ol=7, shadow=0.22, rim=0.28, rim_col=RIM_MOON)
        if club:
            draw_bamboo_club(p, cx + 150 * sc, sh_y - 10 * sc, cx + 298 * sc, sh_y - 268 * sc, scale=sc)
    elif pose == 'hurt':
        p.line([(cx - 88 * sc, sh_y), (cx - 125 * sc, sh_y + 92 * sc)], int(40 * sc), SKIN, ol=9)
        p.line([(cx + 88 * sc, sh_y), (cx + 58 * sc, head_y + 40 * sc)], int(40 * sc), SKIN, ol=9)
        p.shaded_circle(cx - 130 * sc, sh_y + 98 * sc, 25 * sc, SKIN, ol=7, shadow=0.22, rim=0.28, rim_col=RIM_MOON)
        p.shaded_circle(cx + 56 * sc, head_y + 38 * sc, 24 * sc, SKIN, ol=7, shadow=0.22, rim=0.25, rim_col=RIM_MOON)
    elif pose == 'defiant':
        p.line([(cx - 88 * sc, sh_y), (cx - 155 * sc, sh_y + 45 * sc)], int(40 * sc), SKIN, ol=9)
        p.line([(cx + 88 * sc, sh_y), (cx + 175 * sc, sh_y - 15 * sc)], int(40 * sc), SKIN, ol=9)
        p.shaded_circle(cx - 162 * sc, sh_y + 50 * sc, 25 * sc, SKIN, ol=7, shadow=0.22, rim=0.28, rim_col=RIM_MOON)
        p.shaded_circle(cx + 185 * sc, sh_y - 18 * sc, 26 * sc, SKIN, ol=7, shadow=0.22, rim=0.28, rim_col=RIM_MOON)
    else:
        p.line([(cx - 88 * sc, sh_y), (cx - 150 * sc, sh_y + 62 * sc)], int(40 * sc), SKIN, ol=9)
        p.line([(cx + 88 * sc, sh_y), (cx + 150 * sc, sh_y + 62 * sc)], int(40 * sc), SKIN, ol=9)
        p.shaded_circle(cx - 156 * sc, sh_y + 68 * sc, 25 * sc, SKIN, ol=7, shadow=0.22, rim=0.28, rim_col=RIM_MOON)
        p.shaded_circle(cx + 156 * sc, sh_y + 68 * sc, 25 * sc, SKIN, ol=7, shadow=0.22, rim=0.28, rim_col=RIM_MOON)
    # Golden Tagalog upper-arm bands
    p.circle(cx - 112 * sc, sh_y + 22 * sc, 16 * sc, GOLD, ol=4)
    p.circle(cx + 112 * sc, sh_y + 12 * sc, 16 * sc, GOLD, ol=4)

    # --- LAYER 3 (FRONT): Illustrated Storybook Face, Bangs & Sculpted Silver Crescent Diadem ---
    _draw_oval_head_base(p, cx, head_y, sc, RIM_MOON, earrings=True)

    # Eyes (VISUAL CONTINUITY: TWO glowing eyes pre-war vs ONE luminous eye + crescent scar post-war!)
    exL, exR, ey = cx - 32 * sc, cx + 32 * sc, head_y - 2 * sc
    if expr == 'fierce':
        p.line([(exL - 20 * sc, ey - 24 * sc), (exL + 16 * sc, ey - 10 * sc)], int(7 * sc), HAIR, ol=0)
        p.line([(exR + 20 * sc, ey - 24 * sc), (exR - 16 * sc, ey - 10 * sc)], int(7 * sc), HAIR, ol=0)
    else:
        p.arc((exL - 22 * sc, ey - 34 * sc, exL + 18 * sc, ey - 10 * sc), 198, 342, w=int(5.5 * sc), fill=HAIR)
        p.arc((exR - 18 * sc, ey - 34 * sc, exR + 22 * sc, ey - 10 * sc), 198, 342, w=int(5.5 * sc), fill=HAIR)

    # Left eye (always radiant silver-blue moon eye!)
    p.glow_circle(exL, ey + 2 * sc, 30 * sc, (162, 222, 255, 175), blur=14)
    p.ellipse((exL - 18 * sc, ey - 14 * sc, exL + 18 * sc, ey + 15 * sc), WHITE, ol=5)
    p.circle(exL, ey + 1 * sc, 11.5 * sc, MOON_B, ol=0)
    p.circle(exL, ey + 1 * sc, 6.0 * sc, MOON_D, ol=0)
    p.circle(exL - 4.5 * sc, ey - 4.5 * sc, 4.2 * sc, WHITE, ol=0)
    p.circle(exL + 4.0 * sc, ey + 4.2 * sc, 2.2 * sc, WHITE, ol=0)
    p.arc((exL - 20 * sc, ey - 16 * sc, exL + 20 * sc, ey + 13 * sc), 190, 350, w=int(6 * sc), fill=INK)

    if one_eye:
        # Right eye permanently dimmed & closed with gentle crescent battle scar
        p.line([(exR - 16 * sc, ey - 20 * sc), (exR + 18 * sc, ey + 25 * sc)], int(6.5 * sc), SCAR_COL, ol=0)
        p.arc((exR - 18 * sc, ey - 6 * sc, exR + 18 * sc, ey + 14 * sc), 15, 165, w=int(7.5 * sc), fill=INK)
    else:
        p.glow_circle(exR, ey + 2 * sc, 30 * sc, (162, 222, 255, 175), blur=14)
        p.ellipse((exR - 18 * sc, ey - 14 * sc, exR + 18 * sc, ey + 15 * sc), WHITE, ol=5)
        p.circle(exR, ey + 1 * sc, 11.5 * sc, MOON_B, ol=0)
        p.circle(exR, ey + 1 * sc, 6.0 * sc, MOON_D, ol=0)
        p.circle(exR - 4.5 * sc, ey - 4.5 * sc, 4.2 * sc, WHITE, ol=0)
        p.circle(exR + 4.0 * sc, ey + 4.2 * sc, 2.2 * sc, WHITE, ol=0)
        p.arc((exR - 20 * sc, ey - 16 * sc, exR + 20 * sc, ey + 13 * sc), 190, 350, w=int(6 * sc), fill=INK)

    # Expressive mouth
    if expr == 'pain':
        p.arc((cx - 18 * sc, head_y + 36 * sc, cx + 18 * sc, head_y + 58 * sc), 198, 342, w=int(7 * sc), fill=(116, 44, 52, 255))
    elif expr == 'fierce':
        p.line([(cx - 18 * sc, head_y + 40 * sc), (cx + 18 * sc, head_y + 40 * sc)], int(7 * sc), (116, 44, 52, 255), ol=0)
    else:
        p.arc((cx - 20 * sc, head_y + 22 * sc, cx + 20 * sc, head_y + 48 * sc), 18, 162, w=int(6.5 * sc), fill=(122, 48, 56, 255))

    _draw_hair_bangs(p, cx, head_y, sc, RIM_MOON)

    # Iconic glowing hollow silver crescent moon crown perched cleanly atop hairline
    draw_crescent_crown(p, cx, head_y - 128 * sc, 54 * sc, sc=sc)
    p.shaded_poly([
        (cx - 78 * sc, head_y - 82 * sc), (cx + 78 * sc, head_y - 82 * sc),
        (cx + 80 * sc, head_y - 64 * sc), (cx - 80 * sc, head_y - 64 * sc),
    ], GOLD, ol=5, shadow=0.20, rim=0.38, rim_col=RIM_SUN)
    p.shaded_circle(cx, head_y - 73 * sc, 12 * sc, WHITE, ol=3, shadow=0.12, rim=0.45)


def draw_apolaki(p, cx, y_feet, scale=1.0, pose='regal', expr='proud', halo=True, club=False):
    """Apolaki — Tagalog God of the Sun & War in shaded crimson-gold warrior attire & spiked solar crown.
    STRICT BACK-TO-FRONT LAYERING: halo, crimson war cape, body, arms, head/face, solar crown!
    """
    sc = scale
    head_y = y_feet - 620 * sc
    if halo:
        draw_solar_halo(p, cx, head_y + 70 * sc, r=230 * sc)

    # --- LAYER 1 (BACK): Sweeping crimson-gold warrior cape ---
    p.shaded_poly([
        (cx - 110 * sc, y_feet - 515 * sc),
        (cx + 110 * sc, y_feet - 515 * sc),
        (cx + 225 * sc, y_feet - 78 * sc),
        (cx - 225 * sc, y_feet - 78 * sc),
    ], CRIM_D, ol=10, shadow=0.28, rim=0.26, rim_col=RIM_SUN)
    p.line([(cx - 216 * sc, y_feet - 94 * sc), (cx + 216 * sc, y_feet - 94 * sc)], int(10 * sc), GOLD, ol=0)

    # --- LAYER 2 (MID): Warrior legs, crimson pleated bahag & embossed golden solar breastplate ---
    p.shaded_poly([(cx - 72 * sc, y_feet - 360 * sc), (cx - 14 * sc, y_feet - 360 * sc),
                   (cx - 24 * sc, y_feet - 18 * sc), (cx - 76 * sc, y_feet - 18 * sc)], SKIN_D, ol=9, shadow=0.24, rim=0.24, rim_col=RIM_SUN)
    p.shaded_poly([(cx + 14 * sc, y_feet - 360 * sc), (cx + 72 * sc, y_feet - 360 * sc),
                   (cx + 76 * sc, y_feet - 18 * sc), (cx + 24 * sc, y_feet - 18 * sc)], SKIN_D, ol=9, shadow=0.26, rim=0.18, rim_col=RIM_SUN)
    # Golden warrior anklets
    p.shaded_poly([(cx - 78 * sc, y_feet - 56 * sc), (cx - 22 * sc, y_feet - 56 * sc),
                   (cx - 24 * sc, y_feet - 34 * sc), (cx - 76 * sc, y_feet - 34 * sc)], GOLD, ol=5, shadow=0.20, rim=0.35)
    p.shaded_poly([(cx + 22 * sc, y_feet - 56 * sc), (cx + 78 * sc, y_feet - 56 * sc),
                   (cx + 76 * sc, y_feet - 34 * sc), (cx + 24 * sc, y_feet - 34 * sc)], GOLD, ol=5, shadow=0.20, rim=0.30)

    draw_pleated_robe(p, cx, y_feet - 418 * sc, y_feet - 216 * sc, 196 * sc, 232 * sc, CRIMSON, ol=10, pleats=4, rim_col=RIM_SUN)
    p.shaded_poly([(cx - 46 * sc, y_feet - 398 * sc), (cx + 46 * sc, y_feet - 398 * sc),
                   (cx + 34 * sc, y_feet - 138 * sc), (cx - 34 * sc, y_feet - 138 * sc)], GOLD, ol=8, shadow=0.24, rim=0.36, rim_col=RIM_SUN)
    p.line([(cx, y_feet - 380 * sc), (cx, y_feet - 155 * sc)], int(7 * sc), CRIMSON, ol=0)

    # Broad muscular shaded chest + embossed golden solar chestplate
    p.shaded_poly([
        (cx - 110 * sc, y_feet - 532 * sc),
        (cx + 110 * sc, y_feet - 532 * sc),
        (cx + 98 * sc,  y_feet - 390 * sc),
        (cx - 98 * sc,  y_feet - 390 * sc),
    ], SKIN, ol=10, shadow=0.22, rim=0.28, rim_col=RIM_SUN)
    # Cross-shoulder crimson warrior straps
    p.line([(cx - 92 * sc, y_feet - 526 * sc), (cx + 88 * sc, y_feet - 404 * sc)], int(16 * sc), GOLD_D, ol=3)
    p.line([(cx + 92 * sc, y_feet - 526 * sc), (cx - 88 * sc, y_feet - 404 * sc)], int(16 * sc), GOLD_D, ol=3)
    p.shaded_circle(cx, y_feet - 468 * sc, 50 * sc, GOLD, ol=8, shadow=0.22, rim=0.40, rim_col=RIM_SUN)
    p.shaded_circle(cx, y_feet - 468 * sc, 25 * sc, SUN_ORG, ol=4, shadow=0.18, rim=0.42, rim_col=GOLD_L[:3])

    sh_y = y_feet - 500 * sc
    if pose == 'swing':
        p.line([(cx - 96 * sc, sh_y), (cx - 165 * sc, sh_y - 95 * sc)], int(44 * sc), SKIN, ol=9)
        p.line([(cx + 96 * sc, sh_y), (cx + 155 * sc, sh_y - 95 * sc)], int(44 * sc), SKIN, ol=9)
        if club:
            draw_bamboo_club(p, cx - 188 * sc, sh_y - 115 * sc, cx + 268 * sc, sh_y - 188 * sc, scale=sc * 1.1)
        p.shaded_circle(cx - 170 * sc, sh_y - 102 * sc, 26 * sc, SKIN, ol=7, shadow=0.22, rim=0.28, rim_col=RIM_SUN)
        p.shaded_circle(cx + 162 * sc, sh_y - 102 * sc, 26 * sc, SKIN, ol=7, shadow=0.22, rim=0.28, rim_col=RIM_SUN)
    elif pose == 'horror':
        p.line([(cx - 96 * sc, sh_y), (cx - 172 * sc, sh_y - 25 * sc)], int(44 * sc), SKIN, ol=9)
        p.line([(cx + 96 * sc, sh_y), (cx + 172 * sc, sh_y - 25 * sc)], int(44 * sc), SKIN, ol=9)
        p.shaded_circle(cx - 182 * sc, sh_y - 30 * sc, 26 * sc, SKIN, ol=7, shadow=0.22, rim=0.28, rim_col=RIM_SUN)
        p.shaded_circle(cx + 182 * sc, sh_y - 30 * sc, 26 * sc, SKIN, ol=7, shadow=0.22, rim=0.28, rim_col=RIM_SUN)
    elif pose == 'ashamed':
        p.line([(cx - 96 * sc, sh_y), (cx - 32 * sc, sh_y + 88 * sc)], int(44 * sc), SKIN, ol=9)
        p.line([(cx + 96 * sc, sh_y), (cx + 32 * sc, sh_y + 88 * sc)], int(44 * sc), SKIN, ol=9)
        p.shaded_ellipse((cx - 38 * sc, sh_y + 52 * sc, cx + 38 * sc, sh_y + 112 * sc), SKIN, ol=8, shadow=0.22, rim=0.26, rim_col=RIM_SUN)
    else:
        p.line([(cx - 96 * sc, sh_y), (cx - 158 * sc, sh_y + 55 * sc)], int(44 * sc), SKIN, ol=9)
        p.line([(cx + 96 * sc, sh_y), (cx + 158 * sc, sh_y + 32 * sc)], int(44 * sc), SKIN, ol=9)
        p.shaded_circle(cx - 165 * sc, sh_y + 62 * sc, 26 * sc, SKIN, ol=7, shadow=0.22, rim=0.28, rim_col=RIM_SUN)
        p.shaded_circle(cx + 165 * sc, sh_y + 36 * sc, 26 * sc, SKIN, ol=7, shadow=0.22, rim=0.28, rim_col=RIM_SUN)
        if club:
            draw_bamboo_club(p, cx + 165 * sc, sh_y + 135 * sc, cx + 195 * sc, sh_y - 195 * sc, scale=sc)

    # --- LAYER 3 (FRONT): Illustrated Warrior Face, Bangs & Sculpted Spiked Solar Crown ---
    _draw_oval_head_base(p, cx, head_y, sc, RIM_SUN, earrings=True)

    exL, exR, ey = cx - 32 * sc, cx + 32 * sc, head_y - 2 * sc
    if expr == 'fierce':
        for ex, side in ((exL, -1), (exR, 1)):
            p.ellipse((ex - 18 * sc, ey - 13 * sc, ex + 18 * sc, ey + 14 * sc), WHITE, ol=5)
            p.circle(ex, ey + 2 * sc, 11 * sc, SUN_ORG, ol=0)
            p.circle(ex, ey + 2 * sc, 5.5 * sc, INK, ol=0)
            p.circle(ex - 4 * sc, ey - 3.5 * sc, 3.8 * sc, GOLD_L, ol=0)
            p.line([(ex + 18 * side * sc, ey - 24 * sc), (ex - 16 * side * sc, ey - 10 * sc)], int(8 * sc), HAIR, ol=0)
        p.line([(cx - 20 * sc, head_y + 40 * sc), (cx + 20 * sc, head_y + 40 * sc)], int(7.5 * sc), (112, 36, 40, 255), ol=0)
    elif expr == 'horror':
        for ex in (exL, exR):
            p.circle(ex, ey, 20 * sc, WHITE, ol=5)
            p.circle(ex, ey, 8 * sc, SUN_ORG, ol=0)
            p.circle(ex, ey, 4.5 * sc, INK, ol=0)
            p.circle(ex - 5 * sc, ey - 5 * sc, 3.5 * sc, WHITE, ol=0)
        p.arc((exL - 22 * sc, ey - 38 * sc, exL + 18 * sc, ey - 14 * sc), 195, 345, w=int(6 * sc), fill=HAIR)
        p.arc((exR - 18 * sc, ey - 38 * sc, exR + 22 * sc, ey - 14 * sc), 195, 345, w=int(6 * sc), fill=HAIR)
        p.shaded_ellipse((cx - 22 * sc, head_y + 24 * sc, cx + 22 * sc, head_y + 58 * sc), CRIM_D, ol=6, shadow=0.25, rim=0.10)
    elif expr == 'ashamed':
        p.line([(exL - 18 * sc, ey - 8 * sc), (exL + 16 * sc, ey - 22 * sc)], int(7 * sc), HAIR, ol=0)
        p.line([(exR + 18 * sc, ey - 8 * sc), (exR - 16 * sc, ey - 22 * sc)], int(7 * sc), HAIR, ol=0)
        for ex in (exL, exR):
            p.ellipse((ex - 16 * sc, ey - 8 * sc, ex + 16 * sc, ey + 14 * sc), WHITE, ol=5)
            p.circle(ex, ey + 4 * sc, 9 * sc, (98, 62, 34, 255), ol=0)
            p.circle(ex, ey + 4 * sc, 4.5 * sc, INK, ol=0)
        p.arc((cx - 18 * sc, head_y + 36 * sc, cx + 18 * sc, head_y + 58 * sc), 198, 342, w=int(7 * sc), fill=(112, 38, 42, 255))
    else:
        for ex in (exL, exR):
            p.ellipse((ex - 18 * sc, ey - 14 * sc, ex + 18 * sc, ey + 14 * sc), WHITE, ol=5)
            p.circle(ex, ey + 1 * sc, 11 * sc, SUN_ORG, ol=0)
            p.circle(ex, ey + 1 * sc, 5.5 * sc, INK, ol=0)
            p.circle(ex - 4 * sc, ey - 4 * sc, 4.0 * sc, GOLD_L, ol=0)
            p.arc((ex - 20 * sc, ey - 16 * sc, ex + 20 * sc, ey + 12 * sc), 190, 350, w=int(6 * sc), fill=INK)
        p.arc((exL - 22 * sc, ey - 34 * sc, exL + 18 * sc, ey - 10 * sc), 198, 342, w=int(6 * sc), fill=HAIR)
        p.arc((exR - 18 * sc, ey - 34 * sc, exR + 22 * sc, ey - 10 * sc), 198, 342, w=int(6 * sc), fill=HAIR)
        p.arc((cx - 20 * sc, head_y + 22 * sc, cx + 20 * sc, head_y + 48 * sc), 18, 162, w=int(6.5 * sc), fill=(122, 46, 50, 255))

    _draw_hair_bangs(p, cx, head_y, sc, RIM_SUN)

    # Sculpted blazing spiked golden sun-ray crown perched cleanly atop forehead
    p.shaded_poly([
        (cx - 82 * sc, head_y - 68 * sc),
        (cx - 106 * sc, head_y - 150 * sc),
        (cx - 48 * sc, head_y - 108 * sc),
        (cx - 28 * sc, head_y - 198 * sc),
        (cx,           head_y - 242 * sc),
        (cx + 28 * sc, head_y - 198 * sc),
        (cx + 48 * sc, head_y - 108 * sc),
        (cx + 106 * sc, head_y - 150 * sc),
        (cx + 82 * sc, head_y - 68 * sc),
    ], GOLD, ol=9, shadow=0.22, rim=0.40, rim_col=RIM_SUN)
    p.shaded_circle(cx, head_y - 104 * sc, 19 * sc, CRIMSON, ol=4, shadow=0.20, rim=0.45, rim_col=GOLD_L[:3])


# ==============================================================================
# BUILD ALL 22 UPGRADED v2.0 SPRITES
# ==============================================================================
def make_soft_moon_orb():
    p = make_pen()
    draw_lunar_halo(p, 400, 620, r=250)
    p.shaded_circle(400, 620, 178, WHITE, ol=10, shadow=0.16, rim=0.35, rim_col=RIM_MOON)
    p.shaded_circle(340, 568, 38, SILVER, ol=0, shadow=0.18, rim=0.15)
    p.shaded_circle(460, 672, 30, SILVER, ol=0, shadow=0.18, rim=0.15)
    p.shaded_circle(385, 700, 20, SILVER, ol=0, shadow=0.15, rim=0.10)
    for sx, sy in [(155, 380), (645, 380), (195, 865), (605, 865)]:
        draw_sparkle(p, sx, sy, 32, WHITE)
    save_sprite(p, 'soft_moon_orb')


def make_blazing_sun_orb():
    p = make_pen()
    draw_solar_halo(p, 400, 620, r=255)
    p.shaded_circle(400, 620, 182, GOLD, ol=10, shadow=0.18, rim=0.45, rim_col=WHITE[:3])
    p.shaded_circle(400, 620, 134, GOLD_L, ol=0, shadow=0.10, rim=0.40, rim_col=WHITE[:3])
    p.glow_circle(400, 620, 100, (255, 255, 245, 210), blur=26)
    save_sprite(p, 'blazing_sun_orb')


def make_mayari_one_eye_closeup():
    """Dramatic volume-shaded close-up portrait of Mayari's face: one luminous silver eye & one scarred eye."""
    p = make_pen()
    draw_lunar_halo(p, 400, 560, r=265)
    # Softly rounded flowing midnight hair silhouette (no boxy corners!) + indigo moon-silk shoulders
    hair_pts = []
    for i in range(19):
        a = math.radians(180 + 180 * i / 18)
        hair_pts.append((400 + math.cos(a) * 238, 565 + math.sin(a) * 215))
    hair_pts += [(665, 860), (692, 1085), (108, 1085), (135, 860)]
    p.shaded_poly(hair_pts, HAIR, ol=12, shadow=0.26, rim=0.34, rim_col=RIM_MOON)
    # Graceful Tagalog indigo-gold shoulders below neck
    p.shaded_poly([(180, 1085), (245, 858), (555, 858), (620, 1085)], MOON_D, ol=11, shadow=0.24, rim=0.28, rim_col=RIM_MOON)
    p.arc((270, 795, 530, 965), 14, 166, w=28, fill=GOLD)
    p.arc((292, 812, 508, 945), 18, 162, w=10, fill=GOLD_L)
    _draw_oval_head_base(p, 400, 595, sc=2.12, rim_col=RIM_MOON, earrings=True)
    # Left glowing luminous silver moon eye!
    p.glow_circle(322, 592, 82, (162, 224, 255, 195), blur=28)
    p.ellipse((280, 558, 364, 626), WHITE, ol=8)
    p.circle(322, 592, 26, MOON_B, ol=0)
    p.circle(322, 592, 14, MOON_D, ol=0)
    p.circle(312, 580, 10, WHITE, ol=0)
    p.circle(334, 604, 5, WHITE, ol=0)
    p.arc((276, 552, 368, 622), 190, 350, w=12, fill=INK)
    p.arc((276, 514, 366, 560), 198, 342, w=11, fill=HAIR)
    # Right closed/dimmed eye with gentle crescent battle scar
    p.line([(442, 542), (518, 654)], 13, SCAR_COL, ol=0)
    p.arc((436, 582, 520, 628), 15, 165, w=14, fill=INK)
    p.arc((436, 514, 526, 560), 198, 342, w=11, fill=HAIR)
    # Gentle dignified mouth
    p.arc((355, 678, 445, 730), 18, 162, w=12, fill=(122, 48, 56, 255))
    _draw_hair_bangs(p, 400, 595, sc=2.12, rim_col=RIM_MOON)
    # True hollow glowing silver crescent diadem atop forehead
    draw_crescent_crown(p, 400, 336, 98, sc=1.4)
    p.shaded_poly([(236, 424), (564, 424), (568, 456), (232, 456)], GOLD, ol=7, shadow=0.20, rim=0.38, rim_col=RIM_SUN)
    p.shaded_circle(400, 440, 22, WHITE, ol=5, shadow=0.12, rim=0.45)
    save_sprite(p, 'mayari_one_eye_closeup')


def make_mayari_reveal():
    p = make_pen()
    draw_mayari(p, 400, 1085, scale=1.08, one_eye=True, pose='serene', expr='serene', halo=True)
    for sx, sy in [(150, 360), (650, 360), (145, 690), (655, 690)]:
        draw_sparkle(p, sx, sy, 30, WHITE)
    save_sprite(p, 'mayari_reveal')


def make_mayari_equality_scales():
    p = make_pen()
    draw_mayari(p, 400, 1085, scale=1.06, one_eye=True, pose='serene', expr='serene', halo=True)
    p.line([(165, 290), (635, 290)], 12, GOLD, ol=4)
    p.shaded_circle(165, 355, 44, GOLD_L, ol=6, shadow=0.18, rim=0.40, rim_col=WHITE[:3])
    p.shaded_circle(635, 355, 44, SILVER, ol=6, shadow=0.18, rim=0.40, rim_col=WHITE[:3])
    save_sprite(p, 'mayari_equality_scales')


def make_mayari_two_eyes_young():
    p = make_pen()
    draw_mayari(p, 400, 1085, scale=1.06, one_eye=False, pose='serene', expr='serene', halo=True)
    save_sprite(p, 'mayari_two_eyes_young')


def make_apolaki_sun_reveal():
    p = make_pen()
    draw_apolaki(p, 400, 1085, scale=1.08, pose='regal', expr='proud', halo=True, club=False)
    save_sprite(p, 'apolaki_sun_reveal')


def make_bathala_empty_throne():
    p = make_pen()
    p.glow_circle(400, 560, 310, (255, 218, 124, 155), blur=62)
    p.shaded_poly([(195, 360), (605, 360), (575, 865), (225, 865)], GOLD, ol=11, shadow=0.24, rim=0.38, rim_col=RIM_SUN)
    p.shaded_poly([(245, 415), (555, 415), (535, 825), (265, 825)], INDIGO, ol=8, shadow=0.26, rim=0.24, rim_col=RIM_MOON)
    p.shaded_poly([(165, 815), (635, 815), (655, 925), (145, 925)], GOLD_D, ol=10, shadow=0.24, rim=0.34, rim_col=RIM_SUN)
    p.shaded_poly([(190, 925), (250, 925), (240, 1075), (180, 1075)], GOLD_D, ol=9, shadow=0.26, rim=0.25)
    p.shaded_poly([(550, 925), (610, 925), (620, 1075), (560, 1075)], GOLD_D, ol=9, shadow=0.26, rim=0.25)
    p.shaded_poly([(315, 295), (345, 195), (400, 255), (455, 195), (485, 295)], GOLD_L, ol=8, shadow=0.18, rim=0.45)
    for sx, sy in [(185, 310), (615, 310), (400, 145)]:
        draw_sparkle(p, sx, sy, 28, GOLD_L)
    save_sprite(p, 'bathala_empty_throne')


def make_apolaki_demand():
    p = make_pen()
    draw_apolaki(p, 400, 1085, scale=1.08, pose='regal', expr='fierce', halo=True, club=True)
    save_sprite(p, 'apolaki_demand')


def make_mayari_refuse_equal():
    p = make_pen()
    draw_mayari(p, 400, 1085, scale=1.08, one_eye=False, pose='defiant', expr='fierce', halo=True)
    save_sprite(p, 'mayari_refuse_equal')


def make_mayari_bamboo_fight():
    p = make_pen()
    draw_mayari(p, 355, 1085, scale=1.06, one_eye=False, pose='fight', expr='fierce', halo=True, club=True)
    save_sprite(p, 'mayari_bamboo_fight')


def make_apolaki_bamboo_swing():
    p = make_pen()
    draw_apolaki(p, 400, 1085, scale=1.08, pose='swing', expr='fierce', halo=True, club=True)
    save_sprite(p, 'apolaki_bamboo_swing')


def make_heaven_clash_sparks():
    p = make_pen()
    p.glow_circle(400, 620, 320, (255, 210, 104, 175), blur=62)
    draw_bamboo_club(p, 145, 920, 655, 330, scale=1.45)
    draw_bamboo_club(p, 655, 920, 145, 330, scale=1.45)
    p.glow_circle(400, 625, 165, (255, 250, 224, 210), blur=36)
    draw_sparkle(p, 400, 625, 125, WHITE)
    for sx, sy in [(210, 420), (590, 420), (210, 820), (590, 820)]:
        draw_sparkle(p, sx, sy, 36, GOLD_L)
    save_sprite(p, 'heaven_clash_sparks')


def make_blinding_blow_impact():
    p = make_pen()
    p.glow_circle(400, 560, 330, (255, 198, 92, 185), blur=64)
    for i in range(12):
        a = i * 2 * math.pi / 12
        p.line([(400 + math.cos(a) * 65, 560 + math.sin(a) * 65),
                (400 + math.cos(a) * 290, 560 + math.sin(a) * 290)], 16, GOLD_L if i % 2 == 0 else SILVER, ol=4)
    draw_sparkle(p, 400, 560, 145, WHITE)
    save_sprite(p, 'blinding_blow_impact')


def make_mayari_eye_darkened():
    p = make_pen()
    draw_mayari(p, 400, 1085, scale=1.08, one_eye=True, pose='hurt', expr='pain', halo=False)
    save_sprite(p, 'mayari_eye_darkened')


def make_apolaki_horror_freeze():
    p = make_pen()
    draw_apolaki(p, 400, 1085, scale=1.08, pose='horror', expr='horror', halo=False, club=False)
    save_sprite(p, 'apolaki_horror_freeze')


def make_apolaki_ashamed_regret():
    p = make_pen()
    draw_apolaki(p, 400, 1085, scale=1.08, pose='ashamed', expr='ashamed', halo=False, club=False)
    save_sprite(p, 'apolaki_ashamed_regret')


def make_apolaki_day_reign():
    p = make_pen()
    draw_apolaki(p, 400, 1085, scale=1.08, pose='regal', expr='proud', halo=True, club=False)
    for sx, sy in [(155, 360), (645, 360), (400, 185)]:
        draw_sparkle(p, sx, sy, 30, GOLD_L)
    save_sprite(p, 'apolaki_day_reign')


def make_mayari_night_reign():
    p = make_pen()
    draw_mayari(p, 400, 1085, scale=1.08, one_eye=True, pose='serene', expr='serene', halo=True)
    for sx, sy in [(155, 340), (645, 340), (195, 680), (605, 680)]:
        draw_sparkle(p, sx, sy, 30, WHITE)
    save_sprite(p, 'mayari_night_reign')


def make_sun_moon_harmony():
    p = make_pen()
    p.glow_circle(245, 610, 200, (255, 198, 72, 165), blur=52)
    p.glow_circle(555, 610, 200, (162, 212, 255, 165), blur=52)
    p.shaded_circle(245, 610, 130, GOLD, ol=10, shadow=0.18, rim=0.42, rim_col=WHITE[:3])
    p.shaded_circle(245, 610, 92, GOLD_L, ol=0, shadow=0.10, rim=0.35, rim_col=WHITE[:3])
    p.shaded_circle(555, 610, 128, SILVER, ol=10, shadow=0.18, rim=0.40, rim_col=WHITE[:3])
    p.circle(598, 580, 96, INDIGO_D, ol=0)
    for sx, sy in [(400, 395), (400, 825), (165, 420), (635, 795)]:
        draw_sparkle(p, sx, sy, 28, WHITE)
    save_sprite(p, 'sun_moon_harmony')


def make_dropped_bamboo_clubs():
    p = make_pen()
    p.glow_circle(400, 880, 260, (186, 174, 218, 120), blur=54)
    draw_bamboo_club(p, 155, 960, 645, 790, scale=1.25)
    draw_bamboo_club(p, 175, 790, 635, 970, scale=1.25)
    save_sprite(p, 'dropped_bamboo_clubs')


def make_mayari_scar_light_finale():
    p = make_pen()
    draw_mayari(p, 400, 1085, scale=1.08, one_eye=True, pose='serene', expr='serene', halo=True)
    p.glow_circle(400, 740, 145, (214, 238, 255, 175), blur=40)
    draw_sparkle(p, 400, 740, 56, WHITE)
    for sx, sy in [(155, 360), (645, 360), (205, 845), (595, 845)]:
        draw_sparkle(p, sx, sy, 28, GOLD_L)
    save_sprite(p, 'mayari_scar_light_finale')


if __name__ == '__main__':
    print('Drawing 22 upgraded v2.0 Mayari & Apolaki storybook sprites ->', OUT)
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
    print('DONE: 22 v2.0 sprites saved in', OUT)
