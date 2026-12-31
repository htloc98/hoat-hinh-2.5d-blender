"""Draw all 2D cut-out characters (transparent PNGs) for the Tu'er Shen 2.5D episode.
Warm Chinese-folklore illustrated style: crisp dark ink outlines, expressive faces, Qing-era & celestial garments.
Run: python make_chars.py
"""
import math, os
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chars')
os.makedirs(OUT, exist_ok=True)
W, H = 800, 1200
FINAL = 2       # 1600 x 2400 saved PNG
SS = 2          # supersampling for crisp ink lines
K = FINAL * SS
OL = 12

INK    = (24, 18, 28, 255)
SKIN   = (250, 236, 222, 255)
BLUSH  = (245, 145, 155, 150)
HAIR   = (28, 24, 34, 255)
WHITE  = (250, 248, 244, 255)
CREAM  = (244, 236, 218, 255)
GOLD   = (244, 194, 72, 255)
GOLD_D = (196, 142, 36, 255)
RED    = (208, 48, 48, 255)
RED_D  = (146, 26, 30, 255)
PINK   = (248, 168, 186, 255)
JADE   = (88, 198, 166, 255)
INDIGO = (62, 84, 126, 255)
IND_D  = (38, 52, 84, 255)
NAVY   = (34, 42, 74, 255)
NAVY_D = (20, 25, 48, 255)
GUARD  = (92, 54, 46, 255)
G_DARK = (56, 32, 28, 255)
SOUL   = (196, 244, 232, 225)
SOUL_R = (128, 214, 196, 215)
TEAL   = (48, 96, 104, 255)
YAMA_R = (158, 22, 28, 255)
YAMA_D = (88, 14, 20, 255)
VIL_C  = (136, 112, 88, 255)
VIL_D  = (92, 74, 56, 255)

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

    def glow_circle(self, x, y, r, color, blur=45):
        g = Image.new('RGBA', self.im.size, (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        gd.ellipse([P(x - r, y - r), P(x + r, y + r)], fill=color)
        g = g.filter(ImageFilter.GaussianBlur(blur * FINAL))
        self.im = Image.alpha_composite(g, self.im)
        self.d = ImageDraw.Draw(self.im)

    def save(self, name):
        out = self.im.resize((self.w * FINAL, self.h * FINAL), Image.LANCZOS)
        out.save(os.path.join(OUT, name + '.png'))

def draw_face(p, cx, cy, expr='serene', skin=SKIN, eye_col=INK, blush=False, beard=False):
    p.ellipse((cx - 108, cy - 115, cx + 108, cy + 105), skin)
    if blush:
        p.ellipse((cx - 82, cy + 12, cx - 38, cy + 40), BLUSH, ol=0)
        p.ellipse((cx + 38, cy + 12, cx + 82, cy + 40), BLUSH, ol=0)
    if expr in ('serene', 'bless', 'dream'):
        p.arc((cx - 66, cy - 18, cx - 20, cy + 12), 195, 345, w=9, fill=eye_col)
        p.arc((cx + 20, cy - 18, cx + 66, cy + 12), 195, 345, w=9, fill=eye_col)
        p.arc((cx - 72, cy - 46, cx - 18, cy - 22), 200, 340, w=7, fill=HAIR)
        p.arc((cx + 18, cy - 46, cx + 72, cy - 22), 200, 340, w=7, fill=HAIR)
        p.arc((cx - 28, cy + 32, cx + 28, cy + 62), 15, 165, w=8, fill=INK)
    elif expr in ('yearning', 'afar', 'brave'):
        p.circle(cx - 42, cy - 4, 15, eye_col, ol=0); p.circle(cx - 47, cy - 9, 5, WHITE, ol=0)
        p.circle(cx + 42, cy - 4, 15, eye_col, ol=0); p.circle(cx + 37, cy - 9, 5, WHITE, ol=0)
        if expr == 'brave':
            p.line([(cx - 66, cy - 34), (cx - 22, cy - 28)], 7, HAIR, ol=0)
            p.line([(cx + 66, cy - 34), (cx + 22, cy - 28)], 7, HAIR, ol=0)
            p.line([(cx - 22, cy + 48), (cx + 22, cy + 46)], 7, INK, ol=0)
        else:
            p.line([(cx - 66, cy - 24), (cx - 22, cy - 38)], 7, HAIR, ol=0)
            p.line([(cx + 66, cy - 24), (cx + 22, cy - 38)], 7, HAIR, ol=0)
            p.arc((cx - 20, cy + 38, cx + 20, cy + 58), 15, 165, w=7, fill=INK)
    elif expr in ('sneak', 'peek'):
        dx = 12 if expr == 'peek' else 8
        p.circle(cx - 42 + dx, cy - 4, 16, WHITE, ol=6); p.circle(cx - 38 + dx, cy - 4, 9, eye_col, ol=0)
        p.circle(cx + 42 + dx, cy - 4, 16, WHITE, ol=6); p.circle(cx + 46 + dx, cy - 4, 9, eye_col, ol=0)
        p.line([(cx - 64, cy - 36), (cx - 22, cy - 30)], 7, HAIR, ol=0)
        p.line([(cx + 22, cy - 30), (cx + 64, cy - 36)], 7, HAIR, ol=0)
        p.ellipse((cx - 10, cy + 40, cx + 10, cy + 56), INK, ol=0)
    elif expr == 'caught':
        p.circle(cx - 42, cy - 6, 20, WHITE, ol=7); p.circle(cx - 42, cy - 6, 8, eye_col, ol=0)
        p.circle(cx + 42, cy - 6, 20, WHITE, ol=7); p.circle(cx + 42, cy - 6, 8, eye_col, ol=0)
        p.arc((cx - 66, cy - 52, cx - 18, cy - 28), 200, 340, w=7, fill=HAIR)
        p.arc((cx + 18, cy - 52, cx + 66, cy - 28), 200, 340, w=7, fill=HAIR)
        p.ellipse((cx - 18, cy + 34, cx + 18, cy + 68), RED_D, ol=7)
    elif expr in ('poised', 'wise'):
        p.line([(cx - 64, cy - 6), (cx - 24, cy - 4)], 9, eye_col, ol=0)
        p.line([(cx + 24, cy - 4), (cx + 64, cy - 6)], 9, eye_col, ol=0)
        p.circle(cx - 42, cy, 8, eye_col, ol=0); p.circle(cx + 42, cy, 8, eye_col, ol=0)
        p.line([(cx - 70, cy - 34), (cx - 20, cy - 30)], 8, HAIR, ol=0)
        p.line([(cx + 20, cy - 30), (cx + 70, cy - 34)], 8, HAIR, ol=0)
        p.line([(cx - 22, cy + 46), (cx + 22, cy + 46)], 7, INK, ol=0)
    elif expr in ('furious', 'stern'):
        p.circle(cx - 42, cy - 2, 14, WHITE, ol=6); p.circle(cx - 40, cy - 2, 7, eye_col, ol=0)
        p.circle(cx + 42, cy - 2, 14, WHITE, ol=6); p.circle(cx + 40, cy - 2, 7, eye_col, ol=0)
        p.line([(cx - 72, cy - 38), (cx - 16, cy - 18)], 11, HAIR, ol=0)
        p.line([(cx + 72, cy - 38), (cx + 16, cy - 18)], 11, HAIR, ol=0)
        if expr == 'furious':
            p.ellipse((cx - 26, cy + 34, cx + 26, cy + 66), RED_D, ol=7)
        else:
            p.arc((cx - 26, cy + 42, cx + 26, cy + 68), 200, 340, w=8, fill=INK)
    elif expr == 'mock':
        p.arc((cx - 66, cy - 14, cx - 20, cy + 10), 190, 350, w=8, fill=eye_col)
        p.arc((cx + 20, cy - 14, cx + 66, cy + 10), 190, 350, w=8, fill=eye_col)
        p.line([(cx - 68, cy - 36), (cx - 20, cy - 22)], 8, HAIR, ol=0)
        p.line([(cx + 68, cy - 36), (cx + 20, cy - 22)], 8, HAIR, ol=0)
        p.arc((cx - 34, cy + 28, cx + 34, cy + 66), 10, 170, w=9, fill=INK)
    elif expr == 'ascend':
        p.arc((cx - 62, cy - 8, cx - 20, cy + 14), 10, 170, w=8, fill=eye_col)
        p.arc((cx + 20, cy - 8, cx + 62, cy + 14), 10, 170, w=8, fill=eye_col)
        p.arc((cx - 24, cy + 36, cx + 24, cy + 58), 15, 165, w=7, fill=INK)
    elif expr == 'awe':
        p.circle(cx - 42, cy - 4, 17, eye_col, ol=0); p.circle(cx - 47, cy - 10, 6, WHITE, ol=0)
        p.circle(cx + 42, cy - 4, 17, eye_col, ol=0); p.circle(cx + 37, cy - 10, 6, WHITE, ol=0)
        p.arc((cx - 66, cy - 46, cx - 20, cy - 24), 200, 340, w=7, fill=HAIR)
        p.arc((cx + 20, cy - 46, cx + 66, cy - 24), 200, 340, w=7, fill=HAIR)
        p.ellipse((cx - 14, cy + 38, cx + 14, cy + 60), RED_D, ol=6)
    if beard:
        p.poly([(cx - 56, cy + 72), (cx + 56, cy + 72), (cx + 30, cy + 185), (cx, cy + 210), (cx - 30, cy + 185)], HAIR, ol=8)
        p.line([(cx - 46, cy + 52), (cx - 10, cy + 44)], 9, HAIR, ol=0)
        p.line([(cx + 46, cy + 52), (cx + 10, cy + 44)], 9, HAIR, ol=0)

def draw_robe(p, cx, top_y, bot_y, main_c, trim_c, sash_c, wide=145):
    p.poly([(cx - wide * 0.72, top_y), (cx + wide * 0.72, top_y), (cx + wide * 1.15, bot_y), (cx - wide * 1.15, bot_y)], main_c)
    p.poly([(cx - 52, top_y), (cx + 52, top_y), (cx + 16, top_y + 130), (cx - 38, top_y + 92)], trim_c, ol=8)
    sy = top_y + 190
    p.poly([(cx - wide * 0.88, sy), (cx + wide * 0.88, sy), (cx + wide * 0.92, sy + 44), (cx - wide * 0.92, sy + 44)], sash_c, ol=8)
    p.poly([(cx - 18, sy + 44), (cx + 18, sy + 44), (cx + 26, sy + 210), (cx - 26, sy + 210)], sash_c, ol=7)
    p.poly([(cx - wide * 1.15, bot_y - 36), (cx + wide * 1.15, bot_y - 36), (cx + wide * 1.18, bot_y), (cx - wide * 1.18, bot_y)], trim_c, ol=8)
    p.ellipse((cx - 95, bot_y - 12, cx - 20, bot_y + 30), INK, ol=6)
    p.ellipse((cx + 20, bot_y - 12, cx + 95, bot_y + 30), INK, ol=6)

def make_tuershen(name, mode='serene'):
    p = Pen()
    cx, hy = 400, 345
    p.glow_circle(cx, hy - 10, 210, (255, 214, 110, 145 if mode != 'dream' else 190), blur=40)
    p.circle(cx, hy - 10, 165, (255, 224, 128, 70), ol=0)
    p.arc((cx - 165, hy - 175, cx + 165, hy + 155), 0, 360, w=6, fill=GOLD)
    p.line([(130, 560), (240, 460), (400, 520), (560, 450), (675, 580)], 22, RED, ol=6)
    if mode == 'bless':
        p.line([(110, 440), (220, 360), (580, 360), (690, 440)], 18, PINK, ol=5)
    draw_robe(p, cx, 465, 1125, WHITE, GOLD, RED, wide=165)
    if mode == 'bless':
        p.poly([(cx - 115, 485), (cx - 255, 405), (cx - 235, 565), (cx - 105, 610)], WHITE)
        p.poly([(cx + 115, 485), (cx + 255, 405), (cx + 235, 565), (cx + 105, 610)], WHITE)
        p.circle(cx - 250, 425, 28, SKIN); p.circle(cx + 250, 425, 28, SKIN)
        for px, py in [(170, 290), (630, 280), (140, 680), (660, 660), (250, 210), (550, 220)]:
            p.ellipse((px - 16, py - 9, px + 16, py + 9), PINK, ol=4)
    else:
        p.poly([(cx - 115, 485), (cx - 210, 625), (cx - 155, 760), (cx - 85, 650)], WHITE)
        p.poly([(cx + 115, 485), (cx + 210, 625), (cx + 155, 760), (cx + 85, 650)], WHITE)
        p.circle(cx - 52, 625, 26, SKIN); p.circle(cx + 52, 625, 26, SKIN)
        p.circle(cx, 625, 22, RED, ol=6); p.line([(cx, 645), (cx, 735)], 10, GOLD, ol=3)
    p.poly([(cx - 52, hy - 100), (cx - 98, hy - 285), (cx - 48, hy - 295), (cx - 18, hy - 105)], WHITE)
    p.poly([(cx - 52, hy - 125), (cx - 80, hy - 255), (cx - 52, hy - 260), (cx - 32, hy - 130)], PINK, ol=0)
    p.poly([(cx + 52, hy - 100), (cx + 98, hy - 285), (cx + 48, hy - 295), (cx + 18, hy - 105)], WHITE)
    p.poly([(cx + 52, hy - 125), (cx + 80, hy - 255), (cx + 52, hy - 260), (cx + 32, hy - 130)], PINK, ol=0)
    p.ellipse((cx - 118, hy - 125, cx + 118, hy + 45), HAIR)
    p.ellipse((cx - 58, hy - 165, cx + 58, hy - 95), HAIR)
    p.poly([(cx - 46, hy - 120), (cx - 26, hy - 175), (cx, hy - 150), (cx + 26, hy - 175), (cx + 46, hy - 120)], GOLD, ol=7)
    p.line([(cx - 125, hy - 132), (cx + 125, hy - 132)], 10, GOLD, ol=4)
    draw_face(p, cx, hy, expr=mode, blush=True)
    p.circle(cx, 678, 22, JADE, ol=6)
    p.save(name)

def make_tianbao(name, mode='yearning'):
    p = Pen()
    cx, hy = 400, 330
    is_soul = mode in ('soul', 'ascend')
    skin_c = SOUL if mode == 'soul' else SKIN
    robe_c = SOUL_R if is_soul else INDIGO
    trim_c = WHITE if is_soul else CREAM
    sash_c = JADE if is_soul else IND_D
    if mode == 'ascend':
        p.glow_circle(cx, 540, 290, (255, 220, 115, 195), blur=50)
    elif mode == 'soul':
        p.glow_circle(cx, 520, 250, (100, 235, 200, 115), blur=45)

    if mode == 'brave':
        hy = 480
        p.poly([(cx - 120, 610), (cx + 120, 610), (cx + 185, 1105), (cx - 185, 1105)], robe_c)
        p.poly([(cx - 48, 610), (cx + 48, 610), (cx + 14, 720), (cx - 32, 690)], trim_c, ol=8)
        p.poly([(cx - 135, 790), (cx + 135, 790), (cx + 145, 832), (cx - 145, 832)], sash_c, ol=8)
        p.poly([(cx - 110, 635), (cx - 155, 780), (cx - 60, 815), (cx - 45, 720)], robe_c)
        p.poly([(cx + 110, 635), (cx + 155, 780), (cx + 60, 815), (cx + 45, 720)], robe_c)
        p.circle(cx - 28, 790, 24, skin_c); p.circle(cx + 28, 790, 24, skin_c)
    else:
        if mode in ('sneak', 'peek'):
            cx = 430; hy = 370
        draw_robe(p, cx, hy + 125, 1125, robe_c, trim_c, sash_c, wide=138)
        if mode == 'caught':
            p.line([(cx - 95, hy + 180), (cx - 210, hy + 70)], 46, robe_c)
            p.line([(cx + 95, hy + 180), (cx + 210, hy + 70)], 46, robe_c)
            p.circle(cx - 215, hy + 55, 28, skin_c); p.circle(cx + 215, hy + 55, 28, skin_c)
        elif mode == 'sneak':
            p.line([(cx - 90, hy + 185), (cx - 165, hy + 290)], 42, robe_c)
            p.line([(cx + 90, hy + 185), (cx + 180, hy + 250)], 42, robe_c)
            p.circle(cx + 188, hy + 252, 24, skin_c)
        elif mode == 'peek':
            p.line([(cx + 80, hy + 185), (cx + 185, hy + 130)], 42, robe_c)
            p.line([(cx - 85, hy + 185), (cx - 140, hy + 300)], 42, robe_c)
            p.circle(cx + 195, hy + 120, 24, skin_c)
        elif mode == 'ascend':
            p.line([(cx - 95, hy + 180), (cx - 205, hy + 105)], 48, robe_c)
            p.line([(cx + 95, hy + 180), (cx + 205, hy + 105)], 48, robe_c)
            p.circle(cx - 212, hy + 98, 26, skin_c); p.circle(cx + 212, hy + 98, 26, skin_c)
        else:
            p.poly([(cx - 102, hy + 150), (cx - 168, hy + 305), (cx - 72, hy + 335), (cx - 58, hy + 240)], robe_c)
            p.poly([(cx + 102, hy + 150), (cx + 168, hy + 305), (cx + 72, hy + 335), (cx + 58, hy + 240)], robe_c)
            p.circle(cx - 24, hy + 312, 24, skin_c); p.circle(cx + 24, hy + 312, 24, skin_c)

    p.ellipse((cx - 114, hy - 122, cx + 114, hy + 22), HAIR)
    p.ellipse((cx - 42, hy - 154, cx + 42, hy - 96), HAIR)
    p.line([(cx - 32, hy - 122), (cx + 32, hy - 122)], 10, INDIGO if not is_soul else JADE, ol=4)
    p.line([(cx + 70, hy + 15), (cx + 108, hy + 210)], 20, HAIR, ol=5)
    draw_face(p, cx, hy, expr=mode if mode != 'soul' else 'yearning', skin=skin_c, blush=(mode in ('yearning', 'afar')))
    p.save(name)

def make_inspector(name, mode='poised'):
    p = Pen()
    cx, hy = 400, 320
    draw_robe(p, cx, 445, 1125, NAVY, GOLD, RED, wide=162)
    p.poly([(cx - 58, 520), (cx + 58, 520), (cx + 58, 622), (cx - 58, 622)], GOLD, ol=7)
    p.circle(cx, 571, 24, RED, ol=5)
    p.arc((cx - 72, 430, cx + 72, 575), 15, 165, w=12, fill=GOLD)
    if mode == 'furious':
        p.glow_circle(cx, 400, 230, (240, 60, 45, 110), blur=40)
        p.line([(cx - 115, 495), (cx - 255, 620)], 56, NAVY)
        p.circle(cx - 265, 632, 30, SKIN)
        p.poly([(cx + 110, 495), (cx + 185, 650), (cx + 125, 740), (cx + 80, 625)], NAVY)
    else:
        p.poly([(cx - 112, 480), (cx - 185, 645), (cx - 100, 710), (cx - 75, 600)], NAVY)
        p.poly([(cx + 112, 480), (cx + 185, 645), (cx + 100, 710), (cx + 75, 600)], NAVY)
        p.line([(cx + 72, 625), (cx + 185, 555)], 18, CREAM, ol=5)
        p.circle(cx + 68, 630, 26, SKIN)
    p.ellipse((cx - 114, hy - 116, cx + 114, hy + 20), HAIR)
    draw_face(p, cx, hy, expr=mode, blush=(mode == 'furious'))
    p.poly([(cx - 148, hy - 72), (cx + 148, hy - 72), (cx + 115, hy - 120), (cx - 115, hy - 120)], NAVY_D)
    p.poly([(cx - 95, hy - 115), (cx + 95, hy - 115), (cx + 32, hy - 205), (cx - 32, hy - 205)], RED)
    p.circle(cx, hy - 216, 18, GOLD, ol=6)
    p.save(name)

def make_guard(name):
    p = Pen()
    cx, hy = 400, 330
    p.line([(625, 110), (625, 1140)], 16, VIL_D, ol=5)
    p.poly([(625, 45), (650, 140), (600, 140)], CREAM, ol=6)
    p.ellipse((602, 132, 648, 175), RED, ol=5)
    draw_robe(p, cx, 455, 1125, GUARD, GOLD_D, G_DARK, wide=152)
    p.poly([(cx - 72, 515), (cx + 72, 515), (cx + 64, 650), (cx - 64, 650)], G_DARK, ol=7)
    p.circle(cx, 582, 34, CREAM, ol=6)
    p.line([(cx - 105, 505), (cx - 175, 650)], 46, GUARD)
    p.line([(cx + 105, 505), (cx + 215, 560)], 46, GUARD)
    p.circle(cx + 222, 565, 28, SKIN)
    p.ellipse((cx - 110, hy - 110, cx + 110, hy + 20), HAIR)
    draw_face(p, cx, hy, expr='stern')
    p.poly([(cx - 165, hy - 72), (cx + 165, hy - 72), (cx, hy - 195)], G_DARK)
    p.circle(cx, hy - 202, 14, RED, ol=5)
    p.save(name)

def make_judge(name):
    p = Pen()
    cx, hy = 400, 340
    p.glow_circle(cx, 500, 230, (60, 210, 170, 95), blur=45)
    draw_robe(p, cx, 460, 1125, TEAL, GOLD_D, INK, wide=155)
    p.poly([(cx - 110, 505), (cx - 210, 625), (cx - 140, 710), (cx - 80, 600)], TEAL)
    p.poly([(cx + 110, 505), (cx + 210, 625), (cx + 140, 710), (cx + 80, 600)], TEAL)
    p.poly([(cx - 220, 560), (cx - 135, 560), (cx - 135, 725), (cx - 220, 725)], CREAM, ol=6)
    p.ellipse((cx - 112, hy - 114, cx + 112, hy + 24), HAIR)
    draw_face(p, cx, hy, expr='mock', skin=(212, 232, 224, 255), beard=True)
    p.poly([(cx - 86, hy - 85), (cx + 86, hy - 85), (cx + 76, hy - 205), (cx - 76, hy - 205)], INK)
    p.ellipse((cx - 230, hy - 145, cx - 76, hy - 105), INK, ol=6)
    p.ellipse((cx + 76, hy - 145, cx + 230, hy - 105), INK, ol=6)
    p.save(name)

def make_yama(name, mode='wise'):
    p = Pen()
    cx, hy = 400, 320
    p.glow_circle(cx, 440, 290, (255, 165, 60, 115) if mode == 'decree' else (210, 55, 55, 100), blur=50)
    draw_robe(p, cx, 450, 1135, YAMA_R, GOLD, GOLD_D, wide=195)
    p.circle(cx, 575, 56, GOLD, ol=8); p.circle(cx, 575, 32, YAMA_D, ol=6)
    if mode == 'decree':
        p.line([(cx - 135, 500), (cx - 245, 370)], 62, YAMA_R)
        p.line([(cx + 135, 500), (cx + 245, 370)], 62, YAMA_R)
        p.poly([(cx + 215, 250), (cx + 285, 250), (cx + 275, 420), (cx + 225, 420)], GOLD, ol=8)
        p.circle(cx - 252, 360, 30, SKIN); p.circle(cx + 250, 365, 30, SKIN)
    else:
        p.poly([(cx - 135, 490), (cx - 225, 665), (cx - 125, 735), (cx - 95, 610)], YAMA_R)
        p.poly([(cx + 135, 490), (cx + 225, 665), (cx + 125, 735), (cx + 95, 610)], YAMA_R)
        p.poly([(cx - 32, 540), (cx + 32, 540), (cx + 24, 710), (cx - 24, 710)], GOLD, ol=7)
    p.ellipse((cx - 118, hy - 115, cx + 118, hy + 25), HAIR)
    draw_face(p, cx, hy, expr='wise', skin=(242, 214, 194, 255), beard=True)
    p.poly([(cx - 95, hy - 86), (cx + 95, hy - 86), (cx + 85, hy - 155), (cx - 85, hy - 155)], GOLD_D)
    p.poly([(cx - 185, hy - 150), (cx + 185, hy - 150), (cx + 195, hy - 184), (cx - 195, hy - 184)], INK)
    p.line([(cx - 185, hy - 167), (cx + 185, hy - 167)], 8, GOLD, ol=0)
    for bx in range(-140, 145, 40):
        p.line([(cx + bx, hy - 150), (cx + bx, hy - 95)], 5, GOLD, ol=0)
        p.circle(cx + bx, hy - 92, 7, JADE, ol=2)
    p.save(name)

def make_villager(name, mode='awe'):
    p = Pen()
    cx, hy = 400, 355
    draw_robe(p, cx, 480, 1125, VIL_C, CREAM, VIL_D, wide=142)
    if mode == 'awe':
        p.poly([(cx - 95, 515), (cx - 155, 650), (cx - 50, 670), (cx - 42, 585)], VIL_C)
        p.poly([(cx + 95, 515), (cx + 155, 650), (cx + 50, 670), (cx + 42, 585)], VIL_C)
        p.circle(cx - 22, 650, 24, SKIN); p.circle(cx + 22, 650, 24, SKIN)
    else:
        p.poly([(cx - 98, 520), (cx - 140, 720), (cx - 75, 730), (cx - 60, 595)], VIL_C)
        p.poly([(cx + 98, 520), (cx + 140, 720), (cx + 75, 730), (cx + 60, 595)], VIL_C)
    p.ellipse((cx - 110, hy - 116, cx + 110, hy + 20), HAIR)
    p.ellipse((cx - 38, hy - 148, cx + 38, hy - 98), HAIR)
    draw_face(p, cx, hy, expr='awe' if mode == 'awe' else 'ascend')
    p.save(name)

def make_couple(name):
    p = Pen(w=1100, h=1200)
    p.glow_circle(550, 560, 340, (255, 195, 145, 120), blur=45)
    c1, hy = 355, 360
    draw_robe(p, c1, 485, 1125, (164, 54, 62, 255), CREAM, GOLD, wide=132)
    p.ellipse((c1 - 108, hy - 115, c1 + 108, hy + 18), HAIR)
    draw_face(p, c1, hy, expr='serene', blush=True)
    c2 = 745
    draw_robe(p, c2, 485, 1125, (56, 108, 128, 255), CREAM, GOLD, wide=132)
    p.ellipse((c2 - 108, hy - 115, c2 + 108, hy + 18), HAIR)
    draw_face(p, c2, hy, expr='serene', blush=True)
    p.line([(c1 + 92, 540), (550, 665)], 44, (164, 54, 62, 255))
    p.line([(c2 - 92, 540), (550, 665)], 44, (56, 108, 128, 255))
    p.circle(550, 668, 30, SKIN)
    p.line([(c1 + 20, 670), (550, 668), (c2 - 20, 670)], 10, RED, ol=3)
    p.circle(534, 535, 22, PINK, ol=5); p.circle(566, 535, 22, PINK, ol=5)
    p.poly([(514, 544), (586, 544), (550, 594)], PINK, ol=5)
    p.save(name)

def make_rabbit(name):
    p = Pen(w=800, h=800)
    cx, cy = 400, 490
    p.glow_circle(cx, cy - 40, 260, (255, 225, 145, 145), blur=45)
    p.poly([(cx - 60, cy - 110), (cx - 125, cy - 335), (cx - 58, cy - 345), (cx - 18, cy - 120)], WHITE)
    p.poly([(cx - 58, cy - 140), (cx - 98, cy - 300), (cx - 62, cy - 305), (cx - 32, cy - 145)], PINK, ol=0)
    p.poly([(cx + 60, cy - 110), (cx + 125, cy - 335), (cx + 58, cy - 345), (cx + 18, cy - 120)], WHITE)
    p.poly([(cx + 58, cy - 140), (cx + 98, cy - 300), (cx + 62, cy - 305), (cx + 32, cy - 145)], PINK, ol=0)
    p.circle(cx + 135, cy + 120, 42, WHITE)
    p.ellipse((cx - 150, cy - 10, cx + 150, cy + 210), WHITE)
    p.ellipse((cx - 135, cy - 155, cx + 135, cy + 65), WHITE)
    p.circle(cx - 52, cy - 52, 16, INK, ol=0); p.circle(cx - 57, cy - 57, 6, WHITE, ol=0)
    p.circle(cx + 52, cy - 52, 16, INK, ol=0); p.circle(cx + 47, cy - 57, 6, WHITE, ol=0)
    p.ellipse((cx - 88, cy - 26, cx - 44, cy), BLUSH, ol=0)
    p.ellipse((cx + 44, cy - 26, cx + 88, cy), BLUSH, ol=0)
    p.circle(cx, cy - 22, 11, PINK, ol=4)
    p.arc((cx - 26, cy - 16, cx, cy + 12), 10, 170, w=7, fill=INK)
    p.arc((cx, cy - 16, cx + 26, cy + 12), 10, 170, w=7, fill=INK)
    p.line([(cx - 115, cy + 58), (cx + 115, cy + 58)], 22, RED, ol=6)
    p.circle(cx, cy + 62, 22, GOLD, ol=6)
    p.save(name)

if __name__ == '__main__':
    make_tuershen('tuer_serene', 'serene')
    make_tuershen('tuer_bless',  'bless')
    make_tuershen('tuer_dream',  'dream')
    make_tianbao('tianbao_yearning', 'yearning')
    make_tianbao('tianbao_afar',     'afar')
    make_tianbao('tianbao_sneak',    'sneak')
    make_tianbao('tianbao_peek',     'peek')
    make_tianbao('tianbao_caught',   'caught')
    make_tianbao('tianbao_brave',    'brave')
    make_tianbao('tianbao_soul',     'soul')
    make_tianbao('tianbao_ascend',   'ascend')
    make_inspector('inspector_poised',  'poised')
    make_inspector('inspector_furious', 'furious')
    make_guard('guard_alert')
    make_judge('judge_mock')
    make_yama('yama_wise',   'wise')
    make_yama('yama_decree', 'decree')
    make_villager('villager_sleep', 'sleep')
    make_villager('villager_awe',   'awe')
    make_couple('couple_blessed')
    make_rabbit('rabbit_spirit')
    print('OK generated', len(os.listdir(OUT)), 'character PNGs')
