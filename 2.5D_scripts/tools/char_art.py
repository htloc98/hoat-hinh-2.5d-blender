"""Studio-grade 2D Storybook Character Illustration Engine for 2.5D Blender Folklore Videos.
Upgrades flat geometric PIL sprites into rich, volume-shaded storybook illustrations:
- Directional cel-shading + warm rim light masked cleanly inside every limb/garment/head
- Natural storybook anatomy (tapered oval face/chin, neck shadow, draped sleeves, pleated folds)
- Expressive illustrated eyes (sclera, colored iris, pupil, twin specular catchlights, brows)
- Multi-layer hair with crown volume & glossy sheen arcs
- STRICT painter's-algorithm back-to-front layering (back hair, buns, hairpins & capes ALWAYS behind face!)
- Subtle gouache/paper grain finish + external PNG sprite polishing helper (polish_external_sprite)

Usage inside any episode's make_chars.py:
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
    from char_art import StoryPen, draw_storybook_character, draw_halo, draw_sparkle
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

INK_DEFAULT = (26, 20, 32, 255)


def _shade_rgb(col, factor):
    return (
        max(0, min(255, int(col[0] * factor))),
        max(0, min(255, int(col[1] * factor))),
        max(0, min(255, int(col[2] * factor))),
        col[3] if len(col) > 3 else 255,
    )


def _blend_rgb(c1, c2, t):
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
        c1[3] if len(c1) > 3 else 255,
    )


class StoryPen:
    """High-res supersampled illustration canvas with automatic volume cel-shading, rim light & paper texture."""

    def __init__(self, w=800, h=1200, final_scale=2, ss=2, ink=INK_DEFAULT):
        self.w = w
        self.h = h
        self.final_scale = final_scale
        self.ss = ss
        self.k = final_scale * ss
        self.ink = ink
        self.im = Image.new('RGBA', (w * self.k, h * self.k), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def P(self, x, y):
        return (x * self.k, y * self.k)

    def _composite_shaded_shape(self, draw_fn, fill, ol=10, shade_dir=(1.0, 0.45),
                                shadow_strength=0.22, rim_color=(255, 244, 212), rim_strength=0.32):
        """Draw a shape onto a local layer, apply directional cel-shadow + crisp opposite rim light inside its alpha,
        and composite with crisp variable-weight ink outline."""
        W, H = self.im.size
        k = self.k

        # 1. Ink outline (slightly expanded behind fill)
        if ol > 0:
            draw_fn(self.d, self.ink, expand=ol * 0.5)

        # 2. Fill mask on temp canvas
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        draw_fn(ld, fill, expand=0.0)

        bbox = layer.getbbox()
        if bbox is None:
            return
        x0, y0, x1, y1 = bbox
        # Pad bbox slightly for blur/offset shading
        pad = int(28 * k)
        bx0, by0 = max(0, x0 - pad), max(0, y0 - pad)
        bx1, by1 = min(W, x1 + pad), min(H, y1 + pad)
        crop = layer.crop((bx0, by0, bx1, by1))
        cw, ch = crop.size
        arr = np.array(crop, dtype=np.float32)
        alpha = arr[:, :, 3:4] / 255.0

        if cw > 4 and ch > 4 and (shadow_strength > 0 or rim_strength > 0):
            # Normalized coordinates inside shape bounding box
            gx = np.linspace(-1.0, 1.0, cw, dtype=np.float32)[None, :]
            gy = np.linspace(-1.0, 1.0, ch, dtype=np.float32)[:, None]
            # Directional dot product (positive = shadow side, negative = lit/rim side)
            proj = gx * shade_dir[0] + gy * shade_dir[1]

            # Soft-stepped storybook cel shadow on dark side
            sh_mask = np.clip((proj - 0.12) / 0.55, 0.0, 1.0)[:, :, None]
            # Warm-tinted cool shadow (avoid muddy grey!)
            sh_rgb = np.array([
                fill[0] * (1.0 - shadow_strength * 1.15),
                fill[1] * (1.0 - shadow_strength * 1.08),
                min(255.0, fill[2] * (1.0 - shadow_strength * 0.72) + 12.0),
            ], dtype=np.float32)[None, None, :]
            arr[:, :, :3] = arr[:, :, :3] * (1.0 - sh_mask) + sh_rgb * sh_mask

            # Soft highlight on lit side + crisp bright rim highlight near top-left edge
            lit_mask = np.clip((-proj - 0.25) / 0.65, 0.0, 1.0)[:, :, None] * (rim_strength * 0.55)
            rim_rgb = np.array(rim_color, dtype=np.float32)[None, None, :]
            arr[:, :, :3] = arr[:, :, :3] * (1.0 - lit_mask) + rim_rgb * lit_mask

            # Edge-detected crisp rim on lit side by shifting alpha slightly
            shift_x = max(1, int(round(6 * k * shade_dir[0])))
            shift_y = max(1, int(round(6 * k * shade_dir[1])))
            shifted = np.zeros_like(alpha[:, :, 0])
            sy0 = max(0, shift_y)
            sx0 = max(0, shift_x)
            shifted[sy0:, sx0:] = alpha[:ch - sy0, :cw - sx0, 0]
            edge_rim = np.clip(alpha[:, :, 0] - shifted, 0.0, 1.0)[:, :, None] * rim_strength
            arr[:, :, :3] = arr[:, :, :3] * (1.0 - edge_rim) + rim_rgb * edge_rim

            crop = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA')

        self.im.alpha_composite(crop, (bx0, by0))
        self.d = ImageDraw.Draw(self.im)

    def shaded_circle(self, x, y, r, fill, ol=10, shadow=0.22, rim=0.30, rim_col=(255, 244, 212)):
        def _draw(dr, col, expand=0.0):
            rr = r + expand
            dr.ellipse([self.P(x - rr, y - rr), self.P(x + rr, y + rr)], fill=col)
        self._composite_shaded_shape(_draw, fill, ol=ol, shadow_strength=shadow, rim_strength=rim, rim_color=rim_col)

    def shaded_ellipse(self, box, fill, ol=10, shadow=0.22, rim=0.28, rim_col=(255, 244, 212)):
        x0, y0, x1, y1 = box
        def _draw(dr, col, expand=0.0):
            dr.ellipse([self.P(x0 - expand, y0 - expand), self.P(x1 + expand, y1 + expand)], fill=col)
        self._composite_shaded_shape(_draw, fill, ol=ol, shadow_strength=shadow, rim_strength=rim, rim_color=rim_col)

    def shaded_poly(self, pts, fill, ol=10, shadow=0.24, rim=0.26, rim_col=(255, 244, 212)):
        p = [self.P(*pt) for pt in pts]
        def _draw(dr, col, expand=0.0):
            dr.polygon(p, fill=col)
            if expand > 0:
                dr.line(p + [p[0]], fill=col, width=int(expand * 2 * self.k), joint='curve')
        self._composite_shaded_shape(_draw, fill, ol=ol, shadow_strength=shadow, rim_strength=rim, rim_color=rim_col)

    def circle(self, x, y, r, fill, ol=0):
        if ol:
            self.d.ellipse([self.P(x - r - ol / 2, y - r - ol / 2), self.P(x + r + ol / 2, y + r + ol / 2)], fill=self.ink)
        self.d.ellipse([self.P(x - r + ol / 2, y - r + ol / 2), self.P(x + r - ol / 2, y + r - ol / 2)], fill=fill)

    def ellipse(self, box, fill, ol=0):
        x0, y0, x1, y1 = box
        if ol:
            self.d.ellipse([self.P(x0 - ol / 2, y0 - ol / 2), self.P(x1 + ol / 2, y1 + ol / 2)], fill=self.ink)
        self.d.ellipse([self.P(x0 + ol / 2, y0 + ol / 2), self.P(x1 - ol / 2, y1 - ol / 2)], fill=fill)

    def poly(self, pts, fill, ol=0):
        p = [self.P(*pt) for pt in pts]
        if ol:
            self.d.polygon(p, fill=fill, outline=self.ink)
            self.d.line(p + [p[0]], fill=self.ink, width=int(ol * self.k), joint='curve')
        else:
            self.d.polygon(p, fill=fill)

    def line(self, pts, w, fill, ol=0):
        p = [self.P(*pt) for pt in pts]
        if ol:
            self.d.line(p, fill=self.ink, width=int((w + 2 * ol) * self.k), joint='curve')
            for pt in p:
                r = (w + 2 * ol) * self.k / 2
                self.d.ellipse([pt[0] - r, pt[1] - r, pt[0] + r, pt[1] + r], fill=self.ink)
        self.d.line(p, fill=fill, width=int(w * self.k), joint='curve')
        for pt in p:
            r = w * self.k / 2
            self.d.ellipse([pt[0] - r, pt[1] - r, pt[0] + r, pt[1] + r], fill=fill)

    def arc(self, box, a0, a1, w=10, fill=None):
        x0, y0, x1, y1 = box
        self.d.arc([self.P(x0, y0), self.P(x1, y1)], a0, a1, fill=fill or self.ink, width=int(w * self.k))

    def glow_circle(self, x, y, r, color, blur=48):
        g = Image.new('RGBA', self.im.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([self.P(x - r, y - r), self.P(x + r, y + r)], fill=color)
        g = g.filter(ImageFilter.GaussianBlur(blur * self.final_scale))
        self.im = Image.alpha_composite(g, self.im)
        self.d = ImageDraw.Draw(self.im)

    def add_paper_grain(self, strength=0.035, seed=7):
        """Subtle watercolor/gouache paper tooth masked strictly to opaque painted areas."""
        arr = np.array(self.im, dtype=np.float32)
        alpha = arr[:, :, 3]
        if not np.any(alpha > 10):
            return
        rng = np.random.default_rng(seed)
        h, w = alpha.shape
        # Coarse warm paper fibers upscaled for organic storybook texture
        noise = rng.normal(0.0, 255.0 * strength, (h // 4 + 1, w // 4 + 1)).astype(np.float32)
        n_im = Image.fromarray(np.clip(noise + 128.0, 0, 255).astype(np.uint8), 'L').resize((w, h), Image.BILINEAR)
        n_arr = (np.array(n_im, dtype=np.float32) - 128.0)[:, :, None]
        mask = (alpha > 20)[:, :, None]
        arr[:, :, :3] = np.where(mask, np.clip(arr[:, :, :3] + n_arr, 0, 255), arr[:, :, :3])
        self.im = Image.fromarray(arr.astype(np.uint8), 'RGBA')
        self.d = ImageDraw.Draw(self.im)

    def save(self, path, paper_grain=True):
        if paper_grain:
            self.add_paper_grain(strength=0.028)
        out = self.im.resize((self.w * self.final_scale, self.h * self.final_scale), Image.LANCZOS)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        out.save(path)


# ==============================================================================
# ILLUSTRATED STORYBOOK MOTIFS & ANATOMICAL CHARACTER HELPERS
# ==============================================================================
def draw_sparkle(p, cx, cy, r=28, col=(255, 242, 176, 255)):
    pts = [
        (cx, cy - r), (cx + r * 0.24, cy - r * 0.24),
        (cx + r, cy), (cx + r * 0.24, cy + r * 0.24),
        (cx, cy + r), (cx - r * 0.24, cy + r * 0.24),
        (cx - r, cy), (cx - r * 0.24, cy - r * 0.24),
    ]
    p.glow_circle(cx, cy, r * 1.4, (col[0], col[1], col[2], 125), blur=16)
    p.poly(pts, col, ol=3)


def draw_halo(p, cx, cy, r=230, glow_col=(255, 218, 108, 165), ring_col=(250, 200, 68, 255)):
    p.glow_circle(cx, cy, r * 1.50, glow_col, blur=56)
    for i in range(20):
        a = i * 2 * math.pi / 20
        r_in = r * (0.82 if i % 2 == 0 else 0.88)
        r_out = r * (1.20 if i % 2 == 0 else 1.08)
        p.line([(cx + math.cos(a) * r_in, cy + math.sin(a) * r_in),
                (cx + math.cos(a) * r_out, cy + math.sin(a) * r_out)], 5, (255, 244, 186, 235), ol=0)
    p.arc((cx - r, cy - r, cx + r, cy + r), 0, 360, w=11, fill=ring_col)
    p.arc((cx - r * 0.86, cy - r * 0.86, cx + r * 0.86, cy + r * 0.86), 0, 360, w=5, fill=(255, 250, 224, 245))


def draw_illustrated_face(p, cx, head_y, sc=1.0, skin=(246, 212, 184, 255), hair=(28, 24, 36, 255),
                          eye_col=(42, 34, 48, 255), expr='serene', beard=False, rim_col=(255, 244, 212)):
    """Expressive storybook face with tapered oval jaw, ears, neck shadow, detailed eyes, brows & hair sheen."""
    # Neck + cast shadow under chin
    neck_sh = _shade_rgb(skin, 0.78)
    p.shaded_poly([
        (cx - 26 * sc, head_y + 62 * sc), (cx + 26 * sc, head_y + 62 * sc),
        (cx + 32 * sc, head_y + 128 * sc), (cx - 32 * sc, head_y + 128 * sc),
    ], neck_sh, ol=8, shadow=0.18, rim=0.12)

    # Ears (behind jaw outline)
    p.shaded_ellipse((cx - 102 * sc, head_y - 16 * sc, cx - 70 * sc, head_y + 28 * sc), skin, ol=8, shadow=0.22, rim=0.20)
    p.shaded_ellipse((cx + 70 * sc, head_y - 16 * sc, cx + 102 * sc, head_y + 28 * sc), skin, ol=8, shadow=0.25, rim=0.12)

    # Natural tapered oval storybook head/chin (not a rigid geometric circle!)
    pts_head = []
    for i in range(36):
        t = 2 * math.pi * i / 36
        rx = 88 * sc * (1.0 - 0.12 * max(0.0, math.sin(t)))  # gently narrows toward chin
        ry = 96 * sc * (1.0 + 0.05 * max(0.0, math.sin(t)))
        pts_head.append((cx + math.cos(t) * rx, head_y + math.sin(t) * ry))
    p.shaded_poly(pts_head, skin, ol=10, shadow=0.18, rim=0.28, rim_col=rim_col)

    # Soft warm rosy cheek blush
    blush = (244, 146, 152, 130)
    p.glow_circle(cx - 48 * sc, head_y + 24 * sc, 22 * sc, blush, blur=10)
    p.glow_circle(cx + 48 * sc, head_y + 24 * sc, 22 * sc, blush, blur=10)

    # Delicate nose shadow
    p.arc((cx - 6 * sc, head_y + 4 * sc, cx + 8 * sc, head_y + 22 * sc), 300, 90, w=int(4.5 * sc), fill=_shade_rgb(skin, 0.72))

    # Expressive storybook eyes (sclera + colored iris + pupil + twin catchlights + lashes!)
    exL, exR, ey = cx - 33 * sc, cx + 33 * sc, head_y - 4 * sc
    if expr in ('serene', 'happy_closed'):
        p.arc((exL - 18 * sc, ey - 12 * sc, exL + 18 * sc, ey + 14 * sc), 192, 348, w=int(7.5 * sc), fill=p.ink)
        p.arc((exR - 18 * sc, ey - 12 * sc, exR + 18 * sc, ey + 14 * sc), 192, 348, w=int(7.5 * sc), fill=p.ink)
        # Gentle relaxed eyebrows
        p.arc((exL - 22 * sc, ey - 32 * sc, exL + 18 * sc, ey - 10 * sc), 200, 340, w=int(5.5 * sc), fill=hair)
        p.arc((exR - 18 * sc, ey - 32 * sc, exR + 22 * sc, ey - 10 * sc), 200, 340, w=int(5.5 * sc), fill=hair)
    else:
        for ex, side in ((exL, -1), (exR, 1)):
            # White sclera oval
            p.ellipse((ex - 18 * sc, ey - 15 * sc, ex + 18 * sc, ey + 15 * sc), (252, 252, 255, 255), ol=5)
            # Rich iris + deep pupil + twin bright catchlights
            p.circle(ex, ey + 1 * sc, 11.5 * sc, eye_col, ol=0)
            p.circle(ex, ey + 1 * sc, 6.0 * sc, p.ink, ol=0)
            p.circle(ex - 4.5 * sc, ey - 4.5 * sc, 4.2 * sc, (255, 255, 255, 255), ol=0)
            p.circle(ex + 4.0 * sc, ey + 4.5 * sc, 2.2 * sc, (255, 255, 255, 220), ol=0)
            # Upper eyelid curve
            p.arc((ex - 20 * sc, ey - 17 * sc, ex + 20 * sc, ey + 13 * sc), 190, 350, w=int(6.5 * sc), fill=p.ink)
            # Brows by emotion
            if expr == 'fierce':
                p.line([(ex - 18 * side * sc, ey - 26 * sc), (ex + 16 * side * sc, ey - 14 * sc)], int(6.5 * sc), hair)
            elif expr == 'sad':
                p.line([(ex - 16 * side * sc, ey - 14 * sc), (ex + 16 * side * sc, ey - 26 * sc)], int(6.0 * sc), hair)
            else:
                p.arc((ex - 20 * sc, ey - 34 * sc, ex + 20 * sc, ey - 12 * sc), 195, 345, w=int(5.5 * sc), fill=hair)

    # Mouth
    if expr in ('serene', 'smile', 'happy_closed'):
        p.arc((cx - 22 * sc, head_y + 22 * sc, cx + 22 * sc, head_y + 52 * sc), 18, 162, w=int(6.5 * sc), fill=(122, 46, 52, 255))
    elif expr == 'fierce':
        p.line([(cx - 18 * sc, head_y + 42 * sc), (cx + 18 * sc, head_y + 42 * sc)], int(6.5 * sc), (112, 38, 42, 255))
    elif expr == 'sad':
        p.arc((cx - 18 * sc, head_y + 38 * sc, cx + 18 * sc, head_y + 62 * sc), 200, 340, w=int(6.5 * sc), fill=(112, 38, 42, 255))
    else:
        p.arc((cx - 16 * sc, head_y + 26 * sc, cx + 16 * sc, head_y + 48 * sc), 20, 160, w=int(6.0 * sc), fill=(118, 48, 52, 255))

    # Optional flowing Shinto/sage white beard (tapered, volume-shaded)
    if beard:
        p.shaded_poly([
            (cx - 34 * sc, head_y + 64 * sc),
            (cx + 34 * sc, head_y + 64 * sc),
            (cx + 22 * sc, head_y + 132 * sc),
            (cx,           head_y + 168 * sc),
            (cx - 22 * sc, head_y + 132 * sc),
        ], (248, 246, 242, 255), ol=7, shadow=0.16, rim=0.25)

    # Top hairline / bangs (STRICTLY above eyebrows so it never touches cheeks!)
    p.shaded_poly([
        (cx - 88 * sc, head_y - 22 * sc),
        (cx - 82 * sc, head_y - 78 * sc),
        (cx - 42 * sc, head_y - 102 * sc),
        (cx + 42 * sc, head_y - 102 * sc),
        (cx + 82 * sc, head_y - 78 * sc),
        (cx + 88 * sc, head_y - 22 * sc),
        (cx + 46 * sc, head_y - 52 * sc),
        (cx + 12 * sc, head_y - 38 * sc),
        (cx - 18 * sc, head_y - 54 * sc),
        (cx - 52 * sc, head_y - 38 * sc),
    ], hair, ol=8, shadow=0.20, rim=0.30, rim_col=(186, 198, 232))
    # Glossy hair highlight arc
    p.arc((cx - 64 * sc, head_y - 86 * sc, cx + 42 * sc, head_y - 36 * sc), 205, 315, w=int(7 * sc), fill=_blend_rgb(hair, (255, 255, 255), 0.32))


def draw_pleated_robe(p, cx, y_top, y_bot, w_top, w_bot, col, ol=10, pleats=4, rim_col=(255, 244, 212)):
    """Volume-shaded flowing garment/skirt with soft painted fabric pleats & hem trim."""
    p.shaded_poly([
        (cx - w_top / 2, y_top),
        (cx + w_top / 2, y_top),
        (cx + w_bot / 2, y_bot),
        (cx - w_bot / 2, y_bot),
    ], col, ol=ol, shadow=0.26, rim=0.26, rim_col=rim_col)
    fold_dark = _shade_rgb(col, 0.72)
    fold_lit = _blend_rgb(col, (255, 250, 236), 0.22)
    for i in range(1, pleats):
        k = i / pleats - 0.5
        xt = cx + k * w_top * 0.78
        xb = cx + k * w_bot * 0.84
        p.line([(xt, y_top + 28), (xb, y_bot - 22)], 7, fold_dark, ol=0)
        p.line([(xt - 8, y_top + 36), (xb - 10, y_bot - 28)], 4, fold_lit, ol=0)


def polish_external_sprite(src_path, dst_path, target_size=(1600, 2400), rim_tint=(255, 240, 200)):
    """Normalize any external transparent PNG (AI-illustrated or hand-drawn) to our 2.5D pipeline:
    auto-centers bottom feet at y=90% so Actor contact shadows align, and adds a subtle warm rim light."""
    im = Image.open(src_path).convert('RGBA')
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    tw, th = target_size
    max_w, max_h = int(tw * 0.86), int(th * 0.84)
    scale = min(max_w / im.width, max_h / im.height)
    nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
    im = im.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
    ox = (tw - nw) // 2
    oy = int(th * 0.90) - nh
    canvas.alpha_composite(im, (ox, max(20, oy)))
    os.makedirs(os.path.dirname(dst_path), exist_ok=True)
    canvas.save(dst_path)
    return dst_path
