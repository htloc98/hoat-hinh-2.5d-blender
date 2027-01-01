"""Generate two tailored 1080x1920 vertical cover images for Samsin Halmoni from the crisp Blender hero still:
1. cover_youtube_shorts.png  - High-CTR YouTube Shorts cover (huge top hook + ornate crimson-gold bottom ribbon)
2. cover_tiktok.png          - TikTok Safe-Zone cover (badge + bold title + character + ribbon framed inside 3:4 Profile Grid Safe Zone)
Run: python3 make_covers.py
"""
import glob, os, random
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_YT = os.path.join(HERE, 'cover_youtube_shorts.png')
OUT_TT = os.path.join(HERE, 'cover_tiktok.png')

W, H = 1080, 1920


def find_hero_still():
    cands = sorted(glob.glob(os.path.join(HERE, 'renders', 'stills', 's05_*.png')))
    if not cands:
        raise FileNotFoundError('Render s05 still first: PCT=100 SHOTS=s05 blender -b samsin.blend --python stills.py')
    return cands[-1]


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


def polish_backdrop(im, dark_top=0.52, dark_bot=0.45, glow_y=0.55):
    base = im.convert('RGB').resize((W, H), Image.LANCZOS)
    base = ImageEnhance.Contrast(base).enhance(1.12)
    base = ImageEnhance.Color(base).enhance(1.14)
    rgba = base.convert('RGBA')

    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for y in range(520):
        a = int(255 * dark_top * ((1.0 - y / 520.0) ** 1.45))
        od.line([(0, y), (W, y)], fill=(18, 12, 22, a))
    for y in range(H - 420, H):
        k = (y - (H - 420)) / 420.0
        a = int(255 * dark_bot * (k ** 1.35))
        od.line([(0, y), (W, y)], fill=(18, 12, 22, a))
    rgba = Image.alpha_composite(rgba, ov)

    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.polygon([(220, 0), (W - 220, 0), (W - 80, int(H * 0.72)), (80, int(H * 0.72))], fill=(255, 218, 134, 42))
    cy = int(H * glow_y)
    gd.ellipse([W // 2 - 360, cy - 360, W // 2 + 360, cy + 360], fill=(162, 214, 255, 44))
    glow = glow.filter(ImageFilter.GaussianBlur(55))
    rgba = Image.alpha_composite(rgba, glow)

    pt = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pt)
    r = random.Random(202704)
    for _ in range(44):
        x, y = r.randint(50, W - 50), r.randint(80, H - 140)
        sz = r.choice([4, 5, 6, 8, 10])
        col = r.choice([(255, 244, 182, 215), (168, 220, 255, 205), (255, 204, 216, 195)])
        pd.ellipse([x - sz, y - sz, x + sz, y + sz], fill=col)
    pt = pt.filter(ImageFilter.GaussianBlur(1.5))
    rgba = Image.alpha_composite(rgba, pt)
    return rgba


def draw_gradient_text(canvas, text, cx, y, font, top_col, bot_col, stroke_w=14, shadow_off=10):
    tmp = Image.new('RGBA', (W, 320), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    bbox = td.textbbox((0, 0), text, font=font, stroke_width=stroke_w)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (W - tw) // 2 - bbox[0]
    ty = 40 - bbox[1]

    sh = Image.new('RGBA', (W, 320), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((tx, ty + shadow_off), text, font=font, fill=(14, 8, 18, 235), stroke_width=stroke_w + 4, stroke_fill=(14, 8, 18, 235))
    sh = sh.filter(ImageFilter.GaussianBlur(7))

    out = Image.new('RGBA', (W, 320), (0, 0, 0, 0))
    ImageDraw.Draw(out).text((tx, ty), text, font=font, fill=(20, 14, 24, 255), stroke_width=stroke_w, stroke_fill=(20, 14, 24, 255))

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


def draw_mixed_line(canvas, segments, y, font, stroke_w=14, shadow_off=10):
    tmp = Image.new('RGBA', (W, 320), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    full = ''.join(s[0] for s in segments)
    bbox = td.textbbox((0, 0), full, font=font, stroke_width=stroke_w)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    start_x = (W - tw) // 2 - bbox[0]
    ty = 40 - bbox[1]

    sh = Image.new('RGBA', (W, 320), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((start_x, ty + shadow_off), full, font=font, fill=(14, 8, 18, 235), stroke_width=stroke_w + 4, stroke_fill=(14, 8, 18, 235))
    sh = sh.filter(ImageFilter.GaussianBlur(7))

    out = Image.new('RGBA', (W, 320), (0, 0, 0, 0))
    ImageDraw.Draw(out).text((start_x, ty), full, font=font, fill=(20, 14, 24, 255), stroke_width=stroke_w, stroke_fill=(20, 14, 24, 255))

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
        cur_x += td.textlength(seg_txt, font=font)

    canvas.alpha_composite(comp, (0, y - 40))
    return th


def draw_ribbon(canvas, text, cy, width=920, height=106, font_size=36):
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    x0, x1 = (W - width) // 2, (W + width) // 2
    y0, y1 = cy - height // 2, cy + height // 2

    tail_w = 56
    left_tail = [(x0 - tail_w, y0 + 18), (x0 + 14, y0 + 18), (x0 + 14, y1 + 14), (x0 - tail_w, y1 + 14), (x0 - tail_w + 26, cy + 16)]
    right_tail = [(x1 + tail_w, y0 + 18), (x1 - 14, y0 + 18), (x1 - 14, y1 + 14), (x1 + tail_w, y1 + 14), (x1 + tail_w - 26, cy + 16)]
    for tail in (left_tail, right_tail):
        d.polygon(tail, fill=(38, 66, 114, 255), outline=(244, 198, 82, 255))
        d.line(tail + [tail[0]], fill=(244, 198, 82, 255), width=5)

    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([x0 - 4, y0 + 8, x1 + 4, y1 + 14], fill=(10, 6, 16, 195))
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    canvas.alpha_composite(sh)

    # Royal Korean indigo-and-gold banner ribbon matching the blue birthmark theme!
    d.rectangle([x0, y0, x1, y1], fill=(52, 82, 136, 255), outline=(246, 202, 86, 255), width=7)
    d.rectangle([x0 + 14, y0 + 14, x1 - 14, y1 - 14], outline=(216, 168, 58, 235), width=3)
    for cx_ in (x0 + 28, x1 - 28):
        for cy_ in (y0 + 28, y1 - 28):
            d.rectangle([cx_ - 7, cy_ - 7, cx_ + 7, cy_ + 7], fill=(246, 202, 86, 255))

    font = load_sub_font(font_size)
    tb = d.textbbox((0, 0), text, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    tx = (W - tw) // 2 - tb[0]
    ty = cy - th // 2 - tb[1]
    d.text((tx + 2, ty + 3), text, font=font, fill=(14, 22, 44, 235))
    d.text((tx, ty), text, font=font, fill=(255, 246, 220, 255))
    canvas.alpha_composite(ov)


def draw_top_badge(canvas, text, cy, width=520, height=62, font_size=33):
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    x0, x1 = (W - width) // 2, (W + width) // 2
    y0, y1 = cy - height // 2, cy + height // 2
    cham = 22
    pts = [(x0 + cham, y0), (x1 - cham, y0), (x1, cy), (x1 - cham, y1), (x0 + cham, y1), (x0, cy)]
    d.polygon(pts, fill=(46, 74, 126, 245))
    d.line(pts + [pts[0]], fill=(246, 202, 86, 255), width=6)
    font = load_sub_font(font_size)
    tb = d.textbbox((0, 0), text, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    d.text(((W - tw) // 2 - tb[0], cy - th // 2 - tb[1]), text, font=font, fill=(255, 244, 214, 255))
    canvas.alpha_composite(ov)


def make_youtube_shorts_cover(src):
    im = polish_backdrop(src, dark_top=0.54, dark_bot=0.45, glow_y=0.55)
    f1 = load_bold_font(92)
    f2 = load_bold_font(70)
    draw_gradient_text(im, "WHY DO BABIES", W // 2, 54, f1, (255, 244, 168), (242, 168, 32), stroke_w=14)
    draw_mixed_line(
        im,
        [
            ("HAVE THIS ", (255, 255, 255), (224, 230, 242)),
            ("BLUE MARK?!", (132, 204, 255), (54, 126, 224)),
        ],
        166,
        f2,
        stroke_w=12,
    )
    draw_ribbon(im, "KOREAN CHILDBIRTH GODDESS: SAMSIN HALMONI", cy=1775, width=930, height=106, font_size=34)
    im.convert('RGB').save(OUT_YT, quality=95)
    print('Saved YouTube Shorts cover ->', OUT_YT)


def make_tiktok_cover(src):
    # Cleanly patch over the upper wall plaque so TikTok safe-zone text has clean cream Hanok plaster behind it
    clean_src = src.convert('RGB').resize((W, H), Image.LANCZOS)
    strip = clean_src.crop((235, 550, 845, 595)).resize((610, 320), Image.BILINEAR)
    clean_src.paste(strip, (235, 250))
    im = polish_backdrop(clean_src, dark_top=0.56, dark_bot=0.46, glow_y=0.55)

    draw_top_badge(im, "KOREAN MYTHOLOGY", cy=268, width=520, height=62, font_size=33)
    f1 = load_bold_font(84)
    f2 = load_bold_font(80)
    draw_gradient_text(im, "THE SECRET OF THE", W // 2, 330, f1, (255, 244, 168), (242, 168, 32), stroke_w=13)
    draw_gradient_text(im, "BLUE BIRTHMARK?!", W // 2, 430, f2, (132, 206, 255), (52, 124, 224), stroke_w=13)
    draw_ribbon(im, "SAMSIN HALMONI: CHILDBIRTH GODDESS", cy=1615, width=880, height=98, font_size=35)
    im.convert('RGB').save(OUT_TT, quality=95)
    print('Saved TikTok Safe-Zone cover ->', OUT_TT)


if __name__ == '__main__':
    src = Image.open(find_hero_still())
    make_youtube_shorts_cover(src)
    make_tiktok_cover(src)
