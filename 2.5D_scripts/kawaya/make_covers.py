"""Generate two tailored 1080x1920 vertical cover images for Kawaya-no-kami from the crisp Blender hero still:
1. cover_youtube_shorts.png  - High-CTR YouTube Shorts cover (huge top hook + ornate crimson-gold bottom ribbon)
2. cover_tiktok.png          - TikTok Safe-Zone cover (badge + bold title + character + ribbon framed inside 3:4 Profile Grid Safe Zone)
Run: python3 make_covers.py
"""
import math, os, random
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_STILL = os.path.join(HERE, 'renders', 'stills', 's03_0313.png')
OUT_YT = os.path.join(HERE, 'cover_youtube_shorts.png')
OUT_TT = os.path.join(HERE, 'cover_tiktok.png')

W, H = 1080, 1920


def load_bold_font(size):
    candidates = [
        '/System/Library/Fonts/Supplemental/Arial Black.ttf',
        '/System/Library/Fonts/Supplemental/Impact.ttf',
        '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
        'C:/Windows/Fonts/ariblk.ttf',
        'C:/Windows/Fonts/seguibl.ttf',
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                pass
    return ImageFont.load_default()


def load_sub_font(size):
    candidates = [
        '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
        '/System/Library/Fonts/HelveticaNeue.ttc',
        'C:/Windows/Fonts/segoeuib.ttf',
        'C:/Windows/Fonts/arialbd.ttf',
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                pass
    return ImageFont.load_default()


def polish_backdrop(im, dark_top=0.45, dark_bot=0.42, glow_y=0.52):
    """Add rich cinematic poster contrast, warm golden top god-ray, subtle vignette, and glowing sakura/gold particles."""
    base = im.convert('RGB').resize((W, H), Image.LANCZOS)
    base = ImageEnhance.Contrast(base).enhance(1.12)
    base = ImageEnhance.Color(base).enhance(1.14)
    rgba = base.convert('RGBA')

    # Cinematic top & bottom dark gradients so poster typography pops effortlessly
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for y in range(520):
        a = int(255 * dark_top * ((1.0 - y / 520.0) ** 1.45))
        od.line([(0, y), (W, y)], fill=(18, 10, 12, a))
    for y in range(H - 420, H):
        k = (y - (H - 420)) / 420.0
        a = int(255 * dark_bot * (k ** 1.35))
        od.line([(0, y), (W, y)], fill=(18, 10, 12, a))
    rgba = Image.alpha_composite(rgba, ov)

    # Warm golden volumetric top light & center aura enhancement
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.polygon([(220, 0), (W - 220, 0), (W - 80, int(H * 0.72)), (80, int(H * 0.72))], fill=(255, 206, 98, 42))
    cy = int(H * glow_y)
    gd.ellipse([W // 2 - 360, cy - 360, W // 2 + 360, cy + 360], fill=(255, 214, 110, 48))
    glow = glow.filter(ImageFilter.GaussianBlur(55))
    rgba = Image.alpha_composite(rgba, glow)

    # Subtle glowing gold dust & floating pink sakura petals
    pt = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pt)
    r = random.Random(2027)
    for _ in range(42):
        x, y = r.randint(50, W - 50), r.randint(80, H - 140)
        sz = r.choice([4, 5, 6, 8, 10])
        col = r.choice([(255, 240, 178, 210), (255, 214, 112, 185), (255, 188, 206, 205)])
        pd.ellipse([x - sz, y - sz, x + sz, y + sz], fill=col)
    pt = pt.filter(ImageFilter.GaussianBlur(1.5))
    rgba = Image.alpha_composite(rgba, pt)
    return rgba


def draw_gradient_text(canvas, text, cx, y, font, top_col, bot_col, stroke_w=16, shadow_off=10):
    """Render bold poster headline with 3D drop shadow, thick ink outline, and crisp vertical metallic gradient."""
    tmp = Image.new('RGBA', (W, 320), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    bbox = td.textbbox((0, 0), text, font=font, stroke_width=stroke_w)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (W - tw) // 2 - bbox[0]
    ty = 40 - bbox[1]

    # Soft dark drop shadow
    sh = Image.new('RGBA', (W, 320), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.text((tx, ty + shadow_off), text, font=font, fill=(14, 6, 8, 235), stroke_width=stroke_w + 4, stroke_fill=(14, 6, 8, 235))
    sh = sh.filter(ImageFilter.GaussianBlur(7))

    # Crisp dark ink outline layer
    out = Image.new('RGBA', (W, 320), (0, 0, 0, 0))
    od = ImageDraw.Draw(out)
    od.text((tx, ty), text, font=font, fill=(20, 12, 16, 255), stroke_width=stroke_w, stroke_fill=(20, 12, 16, 255))

    # Interior vertical gradient fill masked to letter shapes
    mask = Image.new('L', (W, 320), 0)
    ImageDraw.Draw(mask).text((tx, ty), text, font=font, fill=255)
    grad_img = Image.new('RGBA', (W, 320), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad_img)
    y0, y1 = 40, 40 + max(1, th)
    for row in range(y0, min(320, y1 + 4)):
        k = max(0.0, min(1.0, (row - y0) / max(1, y1 - y0)))
        c = tuple(int(top_col[i] + (bot_col[i] - top_col[i]) * k) for i in range(3)) + (255,)
        gd.line([(0, row), (W, row)], fill=c)
    fill_layer = Image.new('RGBA', (W, 320), (0, 0, 0, 0))
    fill_layer.paste(grad_img, (0, 0), mask)

    comp = Image.alpha_composite(sh, out)
    comp = Image.alpha_composite(comp, fill_layer)
    canvas.alpha_composite(comp, (0, y - 40))
    return th


def draw_mixed_line(canvas, segments, y, font, stroke_w=16, shadow_off=10):
    """Render a centered single line with mixed colored segments: [(text, top_col, bot_col), ...]."""
    tmp = Image.new('RGBA', (W, 320), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    full = ''.join(s[0] for s in segments)
    bbox = td.textbbox((0, 0), full, font=font, stroke_width=stroke_w)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    start_x = (W - tw) // 2 - bbox[0]
    ty = 40 - bbox[1]

    # Shadow & outline for full line
    sh = Image.new('RGBA', (W, 320), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((start_x, ty + shadow_off), full, font=font, fill=(14, 6, 8, 235), stroke_width=stroke_w + 4, stroke_fill=(14, 6, 8, 235))
    sh = sh.filter(ImageFilter.GaussianBlur(7))

    out = Image.new('RGBA', (W, 320), (0, 0, 0, 0))
    ImageDraw.Draw(out).text((start_x, ty), full, font=font, fill=(20, 12, 16, 255), stroke_width=stroke_w, stroke_fill=(20, 12, 16, 255))

    comp = Image.alpha_composite(sh, out)
    cur_x = start_x
    for seg_txt, top_c, bot_c in segments:
        mask = Image.new('L', (W, 320), 0)
        ImageDraw.Draw(mask).text((cur_x, ty), seg_txt, font=font, fill=255)
        grad_img = Image.new('RGBA', (W, 320), (0, 0, 0, 0))
        gd = ImageDraw.Draw(grad_img)
        y0, y1 = 40, 40 + max(1, th)
        for row in range(y0, min(320, y1 + 4)):
            k = max(0.0, min(1.0, (row - y0) / max(1, y1 - y0)))
            c = tuple(int(top_c[i] + (bot_c[i] - top_c[i]) * k) for i in range(3)) + (255,)
            gd.line([(0, row), (W, row)], fill=c)
        fl = Image.new('RGBA', (W, 320), (0, 0, 0, 0))
        fl.paste(grad_img, (0, 0), mask)
        comp = Image.alpha_composite(comp, fl)
        adv = td.textlength(seg_txt, font=font)
        cur_x += adv

    canvas.alpha_composite(comp, (0, y - 40))
    return th


def draw_ribbon(canvas, text, cy, width=920, height=110, font_size=40):
    """Ornate traditional Japanese crimson-and-gold scroll ribbon banner."""
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    x0, x1 = (W - width) // 2, (W + width) // 2
    y0, y1 = cy - height // 2, cy + height // 2

    # Ribbon side tails
    tail_w = 56
    left_tail = [(x0 - tail_w, y0 + 18), (x0 + 14, y0 + 18), (x0 + 14, y1 + 14), (x0 - tail_w, y1 + 14), (x0 - tail_w + 26, cy + 16)]
    right_tail = [(x1 + tail_w, y0 + 18), (x1 - 14, y0 + 18), (x1 - 14, y1 + 14), (x1 + tail_w, y1 + 14), (x1 + tail_w - 26, cy + 16)]
    for tail in (left_tail, right_tail):
        d.polygon(tail, fill=(110, 18, 22, 255), outline=(238, 192, 82, 255))
        d.line(tail + [tail[0]], fill=(238, 192, 82, 255), width=5)

    # Drop shadow behind main banner
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([x0 - 4, y0 + 8, x1 + 4, y1 + 14], fill=(10, 4, 6, 195))
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    canvas.alpha_composite(sh)

    # Main crimson banner with double gold border
    d.rectangle([x0, y0, x1, y1], fill=(144, 22, 28, 255), outline=(244, 198, 86, 255), width=7)
    d.rectangle([x0 + 14, y0 + 14, x1 - 14, y1 - 14], outline=(214, 162, 58, 235), width=3)
    # Corner squares
    for cx_ in (x0 + 28, x1 - 28):
        for cy_ in (y0 + 28, y1 - 28):
            d.rectangle([cx_ - 7, cy_ - 7, cx_ + 7, cy_ + 7], fill=(244, 198, 86, 255))

    font = load_sub_font(font_size)
    tb = d.textbbox((0, 0), text, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    tx = (W - tw) // 2 - tb[0]
    ty = cy - th // 2 - tb[1]
    d.text((tx + 2, ty + 3), text, font=font, fill=(38, 6, 10, 230))
    d.text((tx, ty), text, font=font, fill=(255, 244, 212, 255))
    canvas.alpha_composite(ov)


def draw_top_badge(canvas, text, cy, width=540, height=64, font_size=34):
    """Sleek hexagonal dark-crimson & gold category pill badge."""
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    x0, x1 = (W - width) // 2, (W + width) // 2
    y0, y1 = cy - height // 2, cy + height // 2
    cham = 22
    pts = [(x0 + cham, y0), (x1 - cham, y0), (x1, cy), (x1 - cham, y1), (x0 + cham, y1), (x0, cy)]
    d.polygon(pts, fill=(116, 18, 24, 245))
    d.line(pts + [pts[0]], fill=(244, 198, 86, 255), width=6)
    font = load_sub_font(font_size)
    tb = d.textbbox((0, 0), text, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    d.text(((W - tw) // 2 - tb[0], cy - th // 2 - tb[1]), text, font=font, fill=(255, 242, 206, 255))
    canvas.alpha_composite(ov)


def make_youtube_shorts_cover(src):
    im = polish_backdrop(src, dark_top=0.52, dark_bot=0.45, glow_y=0.56)
    f1 = load_bold_font(112)
    f2 = load_bold_font(108)
    draw_gradient_text(im, "JAPAN HAS A", W // 2, 56, f1, (255, 244, 168), (242, 168, 32), stroke_w=15)
    draw_mixed_line(
        im,
        [
            ("TOILET ", (255, 118, 76), (206, 26, 26)),
            ("GOD?!", (255, 255, 255), (222, 226, 236)),
        ],
        178,
        f2,
        stroke_w=15,
    )
    draw_ribbon(im, "SHINTO DEITY OF BEAUTY: KAWAYA-NO-KAMI", cy=1775, width=920, height=106, font_size=37)
    im.convert('RGB').save(OUT_YT, quality=95)
    print('Saved YouTube Shorts cover ->', OUT_YT)


def make_tiktok_cover(src):
    # Cleanly patch over the upper wooden plaque area with matching timber tone before polishing so text is 100% crisp
    clean_src = src.convert('RGB').resize((W, H), Image.LANCZOS)
    strip = clean_src.crop((245, 510, 835, 560)).resize((590, 230), Image.BILINEAR)
    clean_src.paste(strip, (245, 285))
    im = polish_backdrop(clean_src, dark_top=0.56, dark_bot=0.46, glow_y=0.56)

    draw_top_badge(im, "JAPANESE MYTHOLOGY", cy=268, width=520, height=62, font_size=33)
    f1 = load_bold_font(84)
    f2 = load_bold_font(80)
    draw_gradient_text(im, "KEEP YOUR TOILET", W // 2, 330, f1, (255, 244, 168), (242, 168, 32), stroke_w=13)
    draw_gradient_text(im, "SPOTLESS OR ELSE?!", W // 2, 430, f2, (255, 118, 80), (204, 24, 28), stroke_w=13)
    draw_ribbon(im, "KAWAYA-NO-KAMI: THE TOILET GOD", cy=1615, width=860, height=98, font_size=38)
    im.convert('RGB').save(OUT_TT, quality=95)
    print('Saved TikTok Safe-Zone cover ->', OUT_TT)


if __name__ == '__main__':
    src = Image.open(SRC_STILL)
    make_youtube_shorts_cover(src)
    make_tiktok_cover(src)
