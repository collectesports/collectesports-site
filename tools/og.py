"""Share images (1200x630) for link previews on X, Discord, etc."""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

F = os.path.join(os.path.dirname(__file__), 'fonts')
GOLD, INK, MUTE = (245, 178, 26), (244, 241, 234), (170, 162, 150)
W, H = 1200, 630

def font(name, size):
    return ImageFont.truetype(os.path.join(F, name), size)

def _bg():
    im = Image.new('RGB', (W, H), (10, 9, 8))
    d = ImageDraw.Draw(im, 'RGBA')
    for x in range(-400, W + 400, 26):
        d.line([(x, H), (x + 260, 0)], fill=(255, 255, 255, 6), width=1)
    for x, w in ((760, 90), (900, 26)):
        d.polygon([(x, H), (x + w, H), (x + w + 300, 0), (x + 300, 0)], fill=(245, 178, 26, 22))
    glow = Image.new('L', (W, H), 0)
    ImageDraw.Draw(glow).ellipse((620, 40, 1260, 640), fill=60)
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    im.paste(Image.new('RGB', (W, H), (90, 64, 10)), (0, 0), glow)
    return im

def _wrap(d, text, f, maxw, maxlines):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines if len(lines) <= maxlines else None

def make(path, title, sub, logo_path, art_path=None, plate=None):
    im = _bg(); d = ImageDraw.Draw(im)
    lg = Image.open(logo_path).convert('RGBA'); lg.thumbnail((96, 80), Image.LANCZOS)
    im.paste(lg, (56, 48), lg)
    x = 56 + lg.width + 16
    d.text((x, 44), 'COLLECT', font=font('Anton.woff', 46), fill=INK)
    d.text((x + 2, 104), 'E S P O R T S', font=font('Inter-Bold.otf', 15), fill=GOLD)
    # right side picture
    right = 0
    if isinstance(art_path, list):
        arts = [Image.open(a).convert('RGBA') for a in art_path if os.path.exists(a)][:3]
        spots = [(800, 250, -9, 300), (1050, 260, 8, 300), (925, 330, 0, 340)]
        for a, (cx, cy, ang, sz) in zip(arts, spots):
            a.thumbnail((sz, sz), Image.LANCZOS); a = a.rotate(ang, resample=Image.BICUBIC, expand=True)
            sh = Image.new('RGBA', (a.width + 60, a.height + 60), (0, 0, 0, 0)); sh.paste((0, 0, 0, 180), (30, 40), a.getchannel('A'))
            sh = sh.filter(ImageFilter.GaussianBlur(14))
            im.paste(sh, (cx - sh.width // 2, cy - sh.height // 2), sh); im.paste(a, (cx - a.width // 2, cy - a.height // 2), a)
        right = 1 if arts else 0
    elif art_path and os.path.exists(art_path):
        a = Image.open(art_path).convert('RGBA'); a.thumbnail((470, 470), Image.LANCZOS)
        sh = Image.new('RGBA', (a.width + 80, a.height + 80), (0, 0, 0, 0))
        sh.paste((0, 0, 0, 170), (40, 52), a.getchannel('A'))
        sh = sh.filter(ImageFilter.GaussianBlur(18))
        cx, cy = 925, 300
        im.paste(sh, (cx - sh.width // 2, cy - sh.height // 2), sh)
        im.paste(a, (cx - a.width // 2, cy - a.height // 2), a)
        right = 1
    elif plate:
        lp, bgc = plate
        box = Image.new('RGB', (400, 400), bgc)
        l = Image.open(lp).convert('RGBA'); l.thumbnail((320, 320), Image.LANCZOS)
        box.paste(l, ((400 - l.width) // 2, (400 - l.height) // 2), l)
        bx, by = 740, 105
        d.rectangle((bx - 2, by - 2, bx + 401, by + 401), outline=(245, 178, 26))
        im.paste(box, (bx, by)); right = 1
    maxw = 600 if right else 1080
    for size in (84, 74, 64, 56, 48, 42):
        f = font('Anton.woff', size)
        lines = _wrap(d, title.upper(), f, maxw, 3)
        if lines: break
    lines = lines or [title.upper()[:40]]
    lh = int(size * 1.12)
    y = 330 - (len(lines) * lh) // 2 + 10
    for ln in lines:
        d.text((56, y), ln, font=f, fill=INK); y += lh
    d.rectangle((56, y + 14, 56 + 70, y + 19), fill=GOLD)
    if sub:
        d.text((56, y + 34), sub, font=font('Inter-SemiBold.otf', 26), fill=MUTE)
    d.rectangle((0, H - 58, W, H), fill=GOLD)
    fb = font('Anton.woff', 28)
    d.text((56, H - 50), 'COLLECTESPORTS.COM', font=fb, fill=(10, 9, 8))
    t = 'LEGENDS COMPETE. LEGENDS COLLECT.'
    d.text((W - 56 - d.textlength(t, font=fb), H - 50), t, font=fb, fill=(10, 9, 8))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, quality=86, optimize=False, progressive=True)
