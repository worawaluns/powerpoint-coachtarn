# clip 2 Dec 2026 "ทำต่อไปเถอะ" renderer. usage: python3 render.py <f0> <f1>  (frames -> fr/%05d.jpg)
import sys, os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
sys.path.insert(0, os.path.expanduser('~/.claude/skills/diaryplanner-illustrated-clip/engine/v2'))
import fx
W, H, FPS = 1080, 1920, 24
TL = json.load(open('tl.json'))
A2M_P = json.load(open('a2m.json'))
def _pl(x, P, i, j):
    for (a0, b0), (a1, b1) in zip(P, P[1:]):
        if x <= a1 if i == 0 else x <= b1:
            u0, u1, v0, v1 = (a0, a1, b0, b1) if i == 0 else (b0, b1, a0, a1)
            return v0 + (x - u0) * (v1 - v0) / max(1e-6, u1 - u0)
    a1, b1 = P[-1]; return (b1 + x - a1) if i == 0 else (a1 + x - b1)
def A2M(x): return _pl(x, A2M_P, 0, 1)
def M2A(x): return _pl(x, A2M_P, 1, 0)
VOICE_END = 65.55; END = 83.61 + 2.0   # old-domain end of logo shot; clip ends at A2M(END)
CLIP_END = 67.2
T138 = M2A([w for w, x in zip(TL['lines'][7]['wt'], json.load(open('words.json'))[7]['words']) if x.strip() == '138'][0])
FS = '/home/user/powerpoint-coachtarn/diaryplanner-kit/fonts/SoiBold.otf'
FK = '/home/user/powerpoint-coachtarn/diaryplanner-kit/fonts/'
FB = FK + 'LINESeedSansTH_XBd.ttf'; FBD = FK + 'LINESeedSansTH_Bd.ttf'
HAND = '/home/user/powerpoint-coachtarn/studio/fonts/g/Sriracha-Regular.ttf'
INK = (58, 36, 24); BRN = (196, 98, 45); CRM = (255, 248, 234); MUS = (245, 197, 66)
_F = {}
def zoomc(c, z, ox=0.0, oy=0.0):
    cw, ch = W / z, H / z; x0 = clamp((W - cw) / 2 + ox, 0, W - cw); y0 = clamp((H - ch) / 2 + oy, 0, H - ch)
    return c.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.BILINEAR)
import cv2
TN = [0.0]
NFR = int(round(CLIP_END * FPS))
exec(open(os.path.join(HERE, 'j9style.py')).read())
sys.path.insert(0, HERE); import anim
anim.CFG['bg_bedback']['acts'] = [(0.75, 0.5, 'look', -2.5), (2.8, 1.2, 'look', -2.5)]
anim.CFG['bg_laptop']['acts'] = [(5.9, 1.5, 'look', -3.0), (7.0, 1.0, 'sigh', 1.0)]
anim.CFG['bg_tired']['acts'] = [(8.0, 2.6, 'droop', 0.8), (9.7, 1.2, 'sigh', 0.9)]
anim.CFG['bg_couch']['acts'] = [(36.6, 1.3, 'sigh', 1.0), (37.7, 1.6, 'look', 3.0)]
def AN(n):
    if n in anim.CFG: return anim.frame(n, TN[0], base=A(n).convert('RGB'))
    return A(n)
FB = FK + 'LINESeedSansTH_XBd.ttf'; FBD = FK + 'LINESeedSansTH_Bd.ttf'   # headings = LINE Seed (Ice 2 Dec); subtitles = Soi 4 via caps3
_otext = ImageDraw.ImageDraw.text
def _stext(self, xy, text, fill=None, font=None, *a, **k):
    if font is not None and 'Soi' in getattr(font, 'path', '') and 'stroke_width' not in k:
        k['stroke_width'] = max(1, round(font.size / 30)); k['stroke_fill'] = fill
    return _otext(self, xy, text, fill, font, *a, **k)
ImageDraw.ImageDraw.text = _stext
def font(p, s):
    if (p, s) not in _F: _F[(p, s)] = ImageFont.truetype(p, s, layout_engine=ImageFont.Layout.RAQM)
    return _F[(p, s)]
_A = {}
def A(n):
    if n not in _A:
        p = 'a/' + n + '.png'
        if n == 'logo': p = os.path.expanduser('~/.claude/skills/diaryplanner-illustrated-clip/engine/cover/logo_cream.png')
        _A[n] = Image.open(p).convert('RGBA')
    return _A[n]
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def spring(x): x = clamp(x, 0, 3); return 1 - math.exp(-6 * x) * math.cos(9 * x)
def lerp(a, b, k): return a + (b - a) * k

def paste(c, im, x, y, anchor='c', alpha=1.0, rot=0, s=1.0):
    if s != 1: im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.BILINEAR)
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
    w, h = im.size
    x0, y0 = {'bc': (x - w / 2, y - h), 'c': (x - w / 2, y - h / 2), 'tl': (x, y)}[anchor]
    c.alpha_composite(im, (int(round(x0)), int(round(y0)))) if 0 <= x0 and 0 <= y0 and x0 + w <= c.width and y0 + h <= c.height else _paste_clip(c, im, int(round(x0)), int(round(y0)))
def _paste_clip(c, im, x0, y0):
    l = Image.new('RGBA', c.size, (0, 0, 0, 0)); l.paste(im, (x0, y0), im); c.alpha_composite(l)

def cover(n, z=1.0, cx=.5, cy=.5):
    im = AN(n); s = max(W / im.width, H / im.height) * z
    nw, nh = im.width * s, im.height * s
    x0 = clamp(cx * nw - W / 2, 0, nw - W); y0 = clamp(cy * nh - H / 2, 0, nh - H)
    box = (x0 / s, y0 / s, (x0 + W) / s, (y0 + H) / s)
    out = im.transform((W, H), Image.EXTENT, box, Image.BICUBIC)
    return out, (s, x0, y0)
def to_screen(T, x, y): s, x0, y0 = T; return x * s - x0, y * s - y0

_PB = {}
def paperbg(col=(253, 240, 214), seed=3):
    k = (col, seed)
    if k not in _PB:
        c = Image.new('RGBA', (W, H), col + (255,)); d = ImageDraw.Draw(c, 'RGBA'); r = np.random.default_rng(seed)
        for _ in range(900):
            x, y = r.integers(0, W), r.integers(0, H); d.point((x, y), fill=(190, 140, 90, 40))
        _PB[k] = c.filter(ImageFilter.GaussianBlur(2))
    return _PB[k].copy()

def card(c, n, w, cx, cy, rot, s=1.0):
    im = A(n); k = w / im.width * s
    im2 = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    sh = Image.new('RGBA', (im2.width + 60, im2.height + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((30, 30, 30 + im2.width, 30 + im2.height), fill=(110, 60, 20, 70))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    paste(c, sh, cx + 10, cy + 16, 'c', rot=rot)
    fr = Image.new('RGBA', (im2.width + 36, im2.height + 36), (255, 250, 240, 255)); fr.paste(im2, (18, 18))
    paste(c, fr, cx, cy, 'c', rot=rot)
    # tape
    tp = Image.new('RGBA', (190, 52), (246, 212, 107, 205))
    paste(c, tp, cx, cy - fr.height / 2 + 6, 'c', rot=rot - 4)

def hand_img(text, size, col=(40, 38, 70), fp=None):
    f = font(fp or HAND, size); b = f.getbbox(text)
    im = Image.new('RGBA', (b[2] - b[0] + 20, int(size * 1.7)), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - b[0], int(size * .25)), text, font=f, fill=col + (255,))
    return im
_HI = {}
def write(c, text, size, x, y, k, col=(40, 38, 70), anchor='l', rot=0, fp=None):
    if k <= 0: return
    key = (text, size, col, fp)
    if key not in _HI: _HI[key] = hand_img(text, size, col, fp)
    im = _HI[key]
    if k < 1:
        wv = int(im.width * k); m = Image.new('L', im.size, 0)
        g = np.zeros(im.size[::-1], np.float32); xs = np.arange(im.width)
        ramp = np.clip((wv - xs) / 18.0, 0, 1); g[:] = ramp; m = Image.fromarray((g * 255).astype('uint8'))
        a = Image.fromarray((np.asarray(im.getchannel('A')).astype(np.float32) * g).astype('uint8'))
        im = im.copy(); im.putalpha(a)
    if anchor == 'c': paste(c, im, x, y, 'c', rot=rot)
    else: paste(c, im, x, y - im.height / 2, 'tl', rot=rot)

def drop(d, x, y, r=11, col=(140, 190, 225, 235)):
    d.ellipse((x - r, y - r, x + r, y + r), fill=col); d.polygon([(x - r * .8, y - r * .4), (x + r * .8, y - r * .4), (x, y - r * 2.4)], fill=col)

def bubbles(c, t, t0, seed=1, n=7, area=(80, 1000, 300, 1500), alpha=1.0):
    r = np.random.default_rng(seed); names = ['p_bub1', 'p_bub2', 'p_bub3', 'p_bub4', 'p_bub5']
    for i in range(n):
        nm = names[i % 5]; sz = r.uniform(.18, .45) * (0.6 if nm == 'p_bub1' else 1)
        x = r.uniform(area[0], area[1]); y0 = r.uniform(area[2] + 400, area[3] + 300); sp = r.uniform(60, 130); ph = r.uniform(0, 6)
        dt = t - t0 - i * 0.15
        if dt < 0: continue
        y = y0 - sp * dt; xx = x + 18 * math.sin(dt * 1.6 + ph)
        a = alpha * ease(dt / 0.5)
        paste(c, A(nm), xx, y, 'c', alpha=a, s=sz * (0.9 + 0.1 * spring(dt)))

def notebook(t, seed=5):
    # code-drawn top-down lined notebook on a desk
    if 'nb' not in _PB:
        c = Image.new('RGBA', (W, H), (214, 150, 86, 255)); d = ImageDraw.Draw(c, 'RGBA'); r = np.random.default_rng(seed)
        for y in range(0, H, 9):
            d.line((0, y + r.integers(-2, 3), W, y + r.integers(-2, 3)), fill=(180, 110, 55, int(r.integers(10, 40))), width=int(r.integers(1, 4)))
        d.rounded_rectangle((104, 214, 1004, 1514), 8, fill=(120, 70, 30, 70))
        d.rounded_rectangle((90, 200, 990, 1500), 8, fill=(255, 249, 232, 255))
        for y in range(330, 1480, 82): d.line((130, y, 960, y), fill=(150, 185, 215, 255), width=3)
        d.line((215, 214, 215, 1490), fill=(225, 120, 110, 230), width=3)
        for y in range(250, 1480, 64):
            d.ellipse((76, y, 112, y + 22), outline=(70, 60, 60, 255), width=5)
        for _ in range(1500):
            x, y = r.integers(90, 990), r.integers(200, 1500); d.point((x, y), fill=(200, 170, 120, 50))
        _PB['nb'] = c
    return _PB['nb'].copy()
NB_LINE = lambda i: 330 + 82 * i - 38   # baseline-ish centre of writing row i

def flag(d, x, y, k):
    if k <= 0: return
    h = 120 * eout(k); d.line((x, y, x, y - h), fill=INK + (255,), width=6)
    if k > .5: d.polygon([(x, y - h), (x + 70 * eout((k - .5) * 2), y - h + 25), (x, y - h + 50)], fill=(214, 72, 44, 255))

def calendar(c, t, t0, t1):
    d = ImageDraw.Draw(c, 'RGBA')
    x0, y0, cw, ch = 110, 330, 123, 140
    d.rounded_rectangle((x0 - 30, y0 - 150, x0 + 7 * cw + 30, y0 + 5 * ch + 30), 24, fill=(255, 250, 238, 255), outline=BRN + (255,), width=5)
    d.text((540, y0 - 80), 'หนึ่งเดือน', font=font(FB, 64), fill=INK, anchor='mm')
    for i in range(30):
        cx, cy = x0 + (i % 7) * cw, y0 + (i // 7) * ch
        d.rounded_rectangle((cx + 8, cy + 8, cx + cw - 8, cy + ch - 8), 14, outline=(200, 150, 100, 255), width=3)
        d.text((cx + 22, cy + 18), str(i + 1), font=font(FBD, 28), fill=(150, 100, 60), anchor='la')
        k = (t - t0) / (t1 - t0) * 30 - i
        if k > 0:
            q = eout(k * 2)
            a = (cx + 34, cy + 88); b = (cx + 56, cy + 112); e = (cx + 98, cy + 52)
            if q < .4: d.line((a, (lerp(a[0], b[0], q / .4), lerp(a[1], b[1], q / .4))), fill=(214, 72, 44, 255), width=9)
            else:
                d.line((a, b), fill=(214, 72, 44, 255), width=9)
                kk = (q - .4) / .6; d.line((b, (lerp(b[0], e[0], kk), lerp(b[1], e[1], kk))), fill=(214, 72, 44, 255), width=9)

def papers(c, t, t0):
    d = ImageDraw.Draw(c, 'RGBA'); r = np.random.default_rng(11)
    for i in range(14):
        dt = t - t0 - i * 0.12
        if dt < 0: break
        k = spring(dt * 1.4); x = 540 + r.uniform(-260, 260); y = 1040 - i * 16 + r.uniform(-10, 10); rot = r.uniform(-14, 14) + 3 * math.sin(t * 4 + i)
        sh = Image.new('RGBA', (300, 210), (255, 250, 238, 255)); sd = ImageDraw.Draw(sh)
        sd.rectangle((0, 0, 299, 209), outline=(196, 98, 45), width=4)
        for yy in range(40, 200, 32): sd.line((26, yy, 270 - r.integers(0, 80), yy), fill=(170, 140, 110), width=5)
        paste(c, sh, x, y - 60 * (1 - k), 'c', rot=rot, s=0.85 + 0.15 * k)

def chart(c, t, t0, t1):
    d = ImageDraw.Draw(c, 'RGBA')
    pts = [(460, 1040), (530, 990), (580, 920), (640, 880), (680, 770), (730, 700), (760, 580), (780, 480)]
    k = clamp((t - t0) / (t1 - t0)) * (len(pts) - 1)
    for i in range(len(pts) - 1):
        if k <= i: break
        q = clamp(k - i); a, b = pts[i], pts[i + 1]; e = (lerp(a[0], b[0], q), lerp(a[1], b[1], q))
        n = int(12 * q) + 1
        for j in range(n):
            u = j / 12; v = min(1, u + 1 / 24)
            if u > q: break
            d.line((lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[0], b[0], min(v, q)), lerp(a[1], b[1], min(v, q))), fill=BRN + (255,), width=9)
    for i, p in enumerate(pts):
        if k >= i:
            rr = 22 * spring((k - i) * .8); d.ellipse((p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr), fill=MUS + (255,), outline=INK + (255,), width=4)
    flag(d, pts[-1][0], pts[-1][1] - 18, (k - (len(pts) - 1)) + clamp((t - t1) * 2))

_CI = {}
def capimg(p):
    if p not in _CI: _CI[p] = Image.open(p).convert('RGBA')
    return _CI[p]
WORDS = json.load(open('words.json'))
LT = []
def buildLT():
    for j, L in enumerate(TL['lines']):
        a = L['wt'][0] - 0.02
        cuts_ = [A2M(t0) for t0, _, _, _ in SH if a - 0.01 < A2M(t0) <= a + 0.35]
        if cuts_: a = max(cuts_) + 0.01
        nxt = TL['lines'][j + 1]['wt'][0] if j + 1 < len(TL['lines']) else 1e9
        cut = min([A2M(t0) for t0, _, _, _ in SH if A2M(t0) > a + 0.1] + [1e9])
        b = min(L['end'] + 0.18, nxt - 0.06, cut - (0.0 if j in (5, 18) else 0.14))
        LT.append((a, b, list(L['wt'])))

def caption(c, tn, cy):
    if not LT: buildLT()
    for L, (a, b, wts) in zip(TL['lines'], LT):
        if not (a <= tn <= b): continue
        full = capimg(f"cap2/l{L['i']}_box.png")
        din = clamp((tn - a) / (4 / FPS)); dout = clamp((b - tn) / (2 / FPS))
        ro = WORDS[L['i']]['rowOf']; nv = sum(1 for x in wts if tn >= x - 0.03)
        nr = (max(ro[:max(1, nv)]) + 1) if ro else 1
        lay = Image.new('RGBA', full.size, (0, 0, 0, 0)); bx = capimg(f"cap2/l{L['i']}_box{nr}.png"); lay.alpha_composite(bx, (0, 0))
        for k, wt0 in enumerate(wts):
            q = (tn - wt0 + 0.03) / (3 / FPS)
            if q <= 0: break
            wi = capimg(f"cap2/l{L['i']}_w{k}.png")
            if q >= 1: lay.alpha_composite(wi); continue
            wq = wi.copy(); wq.putalpha(wq.getchannel('A').point(lambda v, q=q: int(v * eout(q))))
            lay.alpha_composite(wq, (0, int(10 * (1 - eout(q)))))
        s_ = (0.9 + 0.1 * eout(din)) * (0.88 + 0.12 * eout(dout)); al = min(din, dout)
        if al <= 0: return
        paste(c, lay, 480, cy, 'c', alpha=al, s=s_)
        return

# ---------------- shots ----------------
SH = []  # (t0, t1, fn, opts)
def shot(t0, t1, **o):
    def deco(fn): SH.append((t0, t1, fn, o)); return fn
    return deco
def CAPY(t):
    for t0, t1, fn, o in SH:
        if t0 <= t < t1: return o.get('cy', 1315)
    return 1315

@shot(0, 5.65)
def s_bed(t, u):
    im, T = cover('bg_bedback', 1.18 - 0.14 * eout(t / 0.45) + 0.06 * ease(u), .55, .40)
    px, py = to_screen(T, 925, 1010); g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    a = int(90 + 80 * math.sin(t * 4.2)); rr = 150 * T[0]
    gd.ellipse((px - rr * 1.2, py - rr * 1.6, px + rr * 1.2, py + rr * 1.6), fill=(235, 245, 255, a))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(40))); return im
@shot(5.65, 8.87)
def s_laptop(t, u):
    im, _ = cover('bg_laptop', 1.12 - 0.08 * ease(u), .5, .45); return im
@shot(8.87, 13.17)
def s_tired(t, u):
    im, _ = cover('bg_tired', 1.0 + 0.1 * ease(u), .5, .4); return im
_WX = {}
def window_full(z):
    im = A('bg_window'); sc = 1080 / im.width * z
    key = round(z, 3)
    if key not in _WX:
        w, h = round(im.width * sc), round(im.height * sc)
        big = im.resize((w, h), Image.LANCZOS)
        off = int(1130 - 1215 * sc)          # pot bottom (y 1215) lands at y 1130
        c = Image.new('RGBA', (W, H)); x0 = (W - w) // 2
        c.alpha_composite(big, (x0, 0), (0, max(0, -off)))
        top = h - max(0, -off)
        col = tuple(int(v) for v in np.asarray(big.convert('RGB').crop((w // 3, h - 230, 2 * w // 3, h - 170))).reshape(-1, 3).mean(0))
        fill = Image.new('RGBA', (W, H - top + 80), col + (255,)); fd = ImageDraw.Draw(fill, 'RGBA'); r = np.random.default_rng(9)
        for yy in range(0, fill.height, 7):
            fd.line((0, yy + r.integers(-2, 3), W, yy + r.integers(-2, 3)), fill=(200, 120, 40, int(r.integers(10, 45))), width=int(r.integers(2, 5)))
        fd.line((0, 30, W, 18), fill=(60, 40, 30, 200), width=5)
        c.alpha_composite(fill.filter(ImageFilter.GaussianBlur(1)), (0, top - 80))
        _WX[key] = (c, (sc, -x0, -off))
    return _WX[key]
@shot(13.17, 17.2, zp=-0.06)
def s_window(t, u):
    im, T = cover('bg_window', 1.0 + 0.10 * ease(u), lerp(.5, 405 / 816, ease(u)), lerp(.5, .62, ease(u)))
    d = ImageDraw.Draw(im, 'RGBA'); sx, sy = to_screen(T, 405, 985 - 30); s_ = T[0]
    for i in range(7):
        ph = (t * 1.6 + i * 0.143) % 1.0; x = sx + (((i * 23) % 70) - 35) * s_ / 1.3
        y = sy - 200 + ph * 200
        if ph < .93: drop(d, x, y, 14)
    for i in range(3):
        ph = (t * 1.1 + i * .33) % 1; rr = 16 + 46 * ph
        d.ellipse((sx - rr * 1.6, sy - rr * .35, sx + rr * 1.6, sy + rr * .35), outline=(170, 210, 235, int(200 * (1 - ph))), width=4)
    return im
@shot(17.2, 21.18)
def s_roots(t, u):
    im, T = cover('bg_window', 2.3 + 0.25 * ease(u), 405 / 816, 1180 / 1456)
    d = ImageDraw.Draw(im, 'RGBA')
    cx, top = to_screen(T, 405, 1000); s = T[0]
    k = ease((t - 17.5) / 3.0)
    r = np.random.default_rng(4)
    for b in range(7):
        x = cx + r.uniform(-40, 40) * s / 2; y = top; ang = math.pi / 2 + r.uniform(-.7, .7); L = r.uniform(260, 420)
        steps = int(18 * k)
        for j in range(steps):
            ang += r.uniform(-.35, .35); nx = x + math.cos(ang) * L / 18; ny = y + math.sin(ang) * L / 18
            d.line((x, y, nx, ny), fill=(255, 240, 205, 235), width=max(5, int(16 - j * .6))); x, y = nx, ny
            if j % 4 == 3 and r.random() < .7:
                a2 = ang + r.choice([-1, 1]) * .9; d.line((x, y, x + math.cos(a2) * 80, y + math.sin(a2) * 80), fill=(255, 240, 205, 210), width=6)
    if k > .4:
        rr = 300; q = eout((k - .4) / .6)
        d.arc((cx - rr * 1.3, top - 20, cx + rr * 1.3, top + rr * 1.9), 200, 200 + 330 * q, fill=(214, 72, 44, 230), width=7)
    return im
@shot(21.18, 23.03, tr='whip')
def s_paper1(t, u):
    c = sunburst((245, 196, 92), (248, 212, 128), t, cy=700, spin=9); drift(c, t, 14, 21, (255, 248, 225)); paste(c, A('r_paper'), 640, H + 30 + 60 * (1 - eout((t - 21.18) / 0.35)) - 10 * abs(math.sin(t * 3.1)), 'bc', rot=2.5 * math.sin(t * 5.2), s=1.55 + 0.05 * ease(u)); bubbles(c, t, 21.3, 2, 5, (880, 1030, -150, 250)); return c
@shot(23.03, 28.43, zp=0)
def s_grow(t, u):
    im, _ = cover('bg_grow', 1.0, lerp(0.0, 1.0, ease(u)), .5); return im
@shot(28.43, 34.38, tr='whip', zp=0)
def s_research(t, u):
    c = gridpaper((250, 214, 188), (240, 190, 158), t); drift(c, t, 12, 31); papers(c, t, 28.6)
    d = ImageDraw.Draw(c, 'RGBA'); t2 = T138
    if t >= t2:
        n = int(round(138 * eout((t - t2) / 0.6))); s = 0.6 + 0.4 * spring((t - t2) * 1.6)
        ft = font(FB, int(300 * s))
        d.text((540, 450), str(n), font=ft, fill=(214, 72, 44), anchor='mm', stroke_width=14, stroke_fill=(255, 248, 234))
        d.text((540, 680), 'งานวิจัย', font=font(FB, 82), fill=INK, anchor='mm')
    return c
@shot(34.38, 40.28)
def s_chart(t, u):
    c = waves((196, 226, 214), (214, 238, 228), t); drift(c, t, 14, 41); d = ImageDraw.Draw(c, 'RGBA')
    chart(c, t, 34.9, 38.6)
    d.ellipse((20, 1630, 520, 1690), fill=(90, 120, 100, 70))
    paste(c, A('r_reach'), 260, 1680 - 10 * abs(math.sin(t * 3.1)), 'bc', rot=2.5 * math.sin(t * 5.2) - 5 * eout((t - 38.4) / 0.4), s=1.4 * (1 + 0.06 * (1 - spring((t - 34.38) / 0.35))))
    if t > 38.4: d.text((660, 410), 'เป้าหมาย', font=font(FB, 42), fill=INK + (int(255 * clamp((t - 38.4) * 3)),), anchor='mm')
    return c
LN = [671, 713, 761, 806, 847, 893, 944, 991, 1050, 1110, 1164, 1220, 1277, 1330]
_NB = {}
def nbimg():
    if 'nb' not in _NB: _NB['nb'] = Image.open('a/nb.webp').convert('RGBA')
    return _NB['nb'].copy()
def wline(c, text, size, x, base, k, col=(40, 38, 70), right=848):
    if k <= 0: return
    key = ('L', text, size, col, x)
    if key not in _HI:
        sz = size
        while font(HAND, sz).getlength(text) > right - x and sz > 24: sz -= 1
        f = font(HAND, sz); wd = int(f.getlength(text)) + 16
        im = Image.new('RGBA', (wd, int(sz * 2.2)), (0, 0, 0, 0)); by = int(sz * 1.5)
        ImageDraw.Draw(im).text((6, by), text, font=f, fill=col + (255,), anchor='ls')
        _HI[key] = (im, by)
    im, by = _HI[key]
    if k < 1:
        xs = np.arange(im.width); g = np.clip((im.width * k - xs) / 14.0, 0, 1)[None, :]
        a = (np.asarray(im.getchannel('A')).astype(np.float32) * g).astype('uint8'); im = im.copy(); im.putalpha(Image.fromarray(a))
    c.alpha_composite(im, (int(x), int(base - 5 - by)))
def nbtop(c, z, yimg, yscr, xc=.5):
    s_ = max(W / c.width, H / c.height) * z; nw, nh = c.width * s_, c.height * s_
    x0 = clamp(xc * nw - W / 2, 0, nw - W); y0 = clamp(yimg * s_ - yscr, 0, nh - H)
    return c.transform((W, H), Image.EXTENT, (x0 / s_, y0 / s_, (x0 + W) / s_, (y0 + H) / s_), Image.BICUBIC)
def nbcover(c, z, cy=.55):
    s_ = max(W / c.width, H / c.height) * z; nw, nh = c.width * s_, c.height * s_
    x0 = clamp(.5 * nw - W / 2, 0, nw - W); y0 = clamp(cy * nh - H / 2, 0, nh - H)
    return c.transform((W, H), Image.EXTENT, (x0 / s_, y0 / s_, (x0 + W) / s_, (y0 + H) / s_), Image.BICUBIC)
@shot(40.28, 44.12, tr='whip')
def s_log(t, u):
    c = nbimg()
    rows = ['1 ธ.ค.   อ่าน 2 หน้า', '2 ธ.ค.   อ่าน 3 หน้า', '3 ธ.ค.   อ่าน 2 หน้า', '4 ธ.ค.   อ่าน 4 หน้า']
    for i, r in enumerate(rows): wline(c, r, 56, 232, LN[1 + 2 * i], (t - 40.45 - i * 0.68) / 0.6)
    return nbtop(c, 1.24 + 0.05 * ease(u), 640, 380)
@shot(44.12, 48.16)
def s_couch(t, u):
    c, _ = cover('bg_couch', 1.0 + 0.08 * ease(u), .5, .45)
    k = spring((t - 45.2) * 1.2) if t > 45.2 else 0
    if k > 0:
        sh = Image.new('RGBA', (420, 300), (255, 250, 236, 255)); sd = ImageDraw.Draw(sh)
        sd.rectangle((0, 0, 419, 299), outline=BRN, width=5)
        for yy in range(60, 290, 60): sd.line((30, yy, 390, yy), fill=(150, 185, 215), width=4)
        paste(c, sh, lerp(1250, 675, k), lerp(1400, 1060, k), 'c', rot=8)
    return c
def nbdraw(t):
    c = nbimg(); g = (70, 52, 40)
    wline(c, '1. วันนี้ทำอะไรไปแล้วบ้าง', 54, 228, LN[1], (t - 48.6) / 1.4, g)
    wline(c, '2. ตอนเริ่ม เราอยากเห็นอะไร', 54, 228, LN[5], (t - 51.2) / 2.0, g)
    wline(c, '3. พรุ่งนี้ ก้าวเล็กที่สุดคืออะไร', 54, 228, LN[8], (t - 55.2) / 2.4, g)
    wline(c, 'อ่านหนังสือได้สองหน้า', 58, 262, LN[3], (t - 59.0) / 1.6)
    wline(c, 'ขออีกแค่หน้าเดียว', 58, 262, LN[10], (t - 61.4) / 1.4)
    d = ImageDraw.Draw(c, 'RGBA')
    if t > 62.9:
        q = eout((t - 62.9) / .7); d.arc((240, LN[10] - 66, 640, LN[10] + 16), -90, -90 + 360 * q, fill=(214, 72, 44, 230), width=5)
    return c
@shot(48.16, 55.0)
def s_write1(t, u):
    return nbtop(nbdraw(t), 1.22 + 0.06 * ease(u), 640, 380)
@shot(55.0, 58.6)
def s_write2(t, u):
    return nbtop(nbdraw(t), 1.42 + 0.06 * ease(u), LN[1] - 40, 330 - 40 * ease(u), .48)
@shot(58.6, 63.91)
def s_write3(t, u):
    return nbtop(nbdraw(t), 1.34 + 0.05 * ease(u), LN[1] - 40, 380, .48)
@shot(63.91, 68.05)
def s_month(t, u):
    c = flat((233, 150, 112)); drift(c, t, 20, 51, (255, 236, 214)); clouds(c, t, 1500, (242, 176, 142), 200, 20, 3)
    L_ = Image.new('RGBA', (W, H), (0, 0, 0, 0)); calendar(L_, t, 64.4, 67.6); paste(c, L_, 480, 1030 - 8 * abs(math.sin((t - 64.4) * 9.4)) * (64.4 < t < 67.6), 'c', s=0.86, rot=0.8 * math.sin(t * 2.3)); return c
@shot(68.05, 71.12, flash=True, zp=-0.06)
def s_bloom(t, u):
    c, _ = cover('bg_grow', 1.08 + 0.1 * ease(u), .92, .45)
    bubbles(c, t, 68.3, 5, 8, (120, 980, 300, 900)); return c
@shot(71.12, 73.63)
def s_paper2(t, u):
    c = flat((176, 206, 230)); clouds(c, t, 420, (236, 244, 250), 220, 26, 5); clouds(c, t, 900, (222, 236, 246), 200, 16, 6); paste(c, A('r_paper'), 760, H + 250 + 40 * (1 - eout((t - 71.12) / 0.3)) - 10 * abs(math.sin(t * 3.1)), 'bc', rot=2.5 * math.sin(t * 5.2), s=1.7 + 0.06 * ease(u)); bubbles(c, t, 71.2, 8, 5, (900, 1040, -250, 150)); return c
@shot(73.63, 77.9, flash=True)
def s_close(t, u):
    im, _ = cover('end1', 1.0 + 0.04 * ease(u))
    write(im, 'ยังไม่เห็นผล', 96, 560, 760, (t - 73.85) / 0.9, (35, 40, 80), 'c', rot=0, fp=FBD)
    write(im, 'ไม่ได้แปลว่าไม่มีผล', 88, 545, 930, (t - 75.6) / 1.4, (35, 40, 80), 'c', rot=0, fp=FBD)
    return im
def dust(c, t, seed=21, n=46):
    d = ImageDraw.Draw(c, 'RGBA'); r = np.random.default_rng(seed)
    for i in range(n):
        x0, y0 = r.uniform(0, W), r.uniform(0, H); sp = r.uniform(12, 40); ph = r.uniform(0, 6.3); sz = r.uniform(2, 6)
        y = (y0 - sp * t) % H; x = x0 + 14 * math.sin(t * 0.7 + ph)
        a = int(150 + 100 * math.sin(t * 3 + ph)); col = (255, 196, 120, max(0, a)) if i % 3 else (255, 244, 220, max(0, a))
        d.ellipse((x - sz, y - sz, x + sz, y + sz), fill=col)
def star(d, x, y, r, col):
    d.polygon([(x, y - r), (x + r * .28, y - r * .28), (x + r, y), (x + r * .28, y + r * .28), (x, y + r), (x - r * .28, y + r * .28), (x - r, y), (x - r * .28, y - r * .28)], fill=col)
@shot(77.9, END + 30)
def s_logo(t, u):
    T0 = 78.6; dt = t - T0
    im, _ = cover('end4bg', 1.02 + 0.06 * ease(u)); dust(im, t)
    lay = A('note_c').copy(); ld = ImageDraw.Draw(lay, 'RGBA')
    if t > 79.0:
        if 'lgd' not in _A:
            lg = A('logo'); k = 540 / lg.width; l2 = lg.resize((540, round(lg.height * k)), Image.LANCZOS)
            dk = Image.new('RGBA', l2.size, (27, 22, 48, 255)); dk.putalpha(l2.getchannel('A')); _A['lgd'] = dk
        q = t - 79.0
        paste(lay, _A['lgd'], 412, 192, 'c', rot=5, alpha=clamp(q * 4), s=0.6 + 0.4 * spring(q * 1.4))
        if q < 1.1:
            for i in range(12):
                ang = i * math.pi / 6 + .3; rr = 170 + 210 * eout(q / 0.8)
                star(ld, 412 + math.cos(ang) * rr * 1.2, 192 + math.sin(ang) * rr * .6, 30 * (1 - q / 1.1), (232, 104, 28, int(255 * (1 - q / 1.1))))
    if t > 80.1:
        for i, (sx_, sy_) in enumerate([(120, 150), (700, 140), (90, 300), (730, 300)]):
            tw = 0.5 + 0.5 * math.sin(t * 4 + i * 1.7); star(ld, sx_, sy_, 10 + 10 * tw, (232, 104, 28, int(140 + 110 * tw)))
    write(lay, 'ทุกความตั้งใจ', 80, 399, 405, (t - 79.9) / 1.3, (47, 35, 123), 'c', rot=5, fp=FBD)
    write(lay, 'คือเส้นทางของคุณ', 80, 406, 530, (t - 81.9) / 1.4, (47, 35, 123), 'c', rot=5, fp=FBD)
    if t > 83.5:
        q = eout((t - 83.5) / 0.6); pts = []
        for j in range(int(40 * q) + 2):
            xx = 150 + j * 11; pts.append((xx, 612 - (xx - 150) * 0.088 + 5 * math.sin(j * .7)))
        if len(pts) > 1: ld.line(pts, fill=(245, 175, 50, 235), width=11, joint='curve')
    # light sweep
    if 83.9 < t < 85.2:
        q = (t - 83.9) / 1.3; sw = Image.new('RGBA', lay.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sw)
        x = -300 + q * (lay.width + 600); sd.polygon([(x, 0), (x + 120, 0), (x - 160, lay.height), (x - 280, lay.height)], fill=(255, 255, 240, 70))
        sw = sw.filter(ImageFilter.GaussianBlur(18)); sw.putalpha(Image.fromarray(np.minimum(np.asarray(sw.getchannel('A')), np.asarray(lay.getchannel('A')))))
        lay.alpha_composite(sw)
    # drop-in with damped settle, then gentle sway
    land = eout(dt / 0.45); yoff = -1150 * (1 - land) + (24 * math.sin((dt - .45) * 14) * math.exp(-(dt - .45) * 5) if dt > .45 else 0)
    rot = (-16 * (1 - land) + (3 * math.sin((dt - .45) * 11) * math.exp(-(dt - .45) * 4) if dt > .45 else 0)) + 0.7 * math.sin(t * 1.3)
    sc = 1.0 + 0.015 * math.sin(t * 1.1)
    sh = Image.new('RGBA', (lay.width + 120, lay.height + 120), (0, 0, 0, 0)); sh.paste((10, 15, 40, 150), (60, 60), lay)
    sh = sh.filter(ImageFilter.GaussianBlur(22)); sh.putalpha(sh.getchannel('A').point(lambda v: int(v * (0.3 + 0.5 * land))))
    paste(im, sh, 541 + 28, 960 + yoff + 34 + 40 * (1 - land), 'c', rot=rot, s=sc)
    paste(im, lay, 541, 960 + yoff, 'c', rot=rot, s=sc)
    return im

def frame(fi):
    fi = fi - (fi % 2); tn = fi / FPS; t = M2A(tn); TN[0] = tn
    for i, (t0, t1, fn, o) in enumerate(SH):
        if t0 <= t < t1: break
    u = (t - t0) / (t1 - t0)
    c = fn(t, u).convert('RGBA')
    o = SH[i][3]; zpv = o.get('zp', 0.035)
    zf = 1 + zpv * ease(u) if zpv >= 0 else 1 - zpv * (1 - ease(u))
    if zf != 1: c = zoomc(c, zf)
    dt = t - t0
    if i > 0 and o.get('tr') == 'whip' and tn - A2M(t0) < 0.2:
        k = 1 - eout((tn - A2M(t0)) / 0.2); sh_ = int(220 * k)
        c = zoomc(c, 1.0 + 0.45 * k); arr = np.roll(np.asarray(c), -sh_, axis=1); n = int(3 + 70 * k) | 1
        c = Image.fromarray(cv2.blur(arr, (n, 1)))
    elif i + 1 < len(SH) and SH[i + 1][3].get('tr') == 'whip' and A2M(SH[i][1]) - tn < 0.1:
        k = 1 - (A2M(SH[i][1]) - tn) / 0.1; arr = np.roll(np.asarray(c), int(120 * k), axis=1); n = int(3 + 50 * k) | 1
        c = Image.fromarray(cv2.blur(arr, (n, 1)))
    if i > 0 and dt < 0.3 and o.get('tr') != 'whip':
        z = 1 + 0.06 * (1 - eout(dt / 0.22)); cw, ch = W / z, H / z
        c = c.crop(((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2)).resize((W, H), Image.BILINEAR)
    if t < 73.63:
        lg = A('logo'); s = 300 / lg.width
        if 'lgs' not in _A:
            l2 = lg.resize((round(lg.width * s), round(lg.height * s)), Image.LANCZOS)
            sh = Image.new('RGBA', (l2.width + 60, l2.height + 60), (0, 0, 0, 0)); sh.paste((60, 30, 10, 255), (30, 30), l2)
            sh = sh.filter(ImageFilter.GaussianBlur(6)); sh.putalpha(sh.getchannel('A').point(lambda v: min(255, int(v * 1.6))))
            out = Image.new('RGBA', sh.size, (0, 0, 0, 0)); out.alpha_composite(sh, (2, 4)); out.alpha_composite(l2, (30, 30)); _A['lgs'] = out
        paste(c, _A['lgs'], W - 44 - 150, 196, 'c', alpha=0.95)
    caption(c, tn, CAPY(t))
    c = paper_boil(c, fi).convert('RGBA')
    out = fx.look(c.convert('RGB'), tn, fi, warm=1.0 if t < 73.63 else 0.3, leak=1.0 if t < 73.63 else 0.35)
    if i > 0 and dt < 2 / FPS and SH[i][3].get('flash'):
        out = Image.blend(out, Image.new('RGB', (W, H), (255, 246, 228)), 0.25 * (1 - dt * FPS / 2))
    return out

if __name__ == '__main__':
    os.makedirs('fr', exist_ok=True)
    f0, f1 = int(sys.argv[1]), int(sys.argv[2])
    import shutil
    for fi in range(f0 - f0 % 2, f1, 2):
        frame(fi).save(f'fr/{fi:05d}.jpg', quality=92)
        if fi + 1 < NFR: shutil.copyfile(f'fr/{fi:05d}.jpg', f'fr/{fi + 1:05d}.jpg')
