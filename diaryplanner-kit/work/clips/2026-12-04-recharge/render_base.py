# clip 4 Dec 2026 "แบตใจ" renderer. usage: python3 render.py <f0> <f1>
import sys, os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
sys.path.insert(0, os.path.expanduser('~/.claude/skills/diaryplanner-illustrated-clip/engine/v2'))
import fx
sys.path.insert(0, HERE)
import anim
W, H, FPS = 1080, 1920, 24
TL = json.load(open('tl.json'))
TM = json.load(open('tmap.json')); KEEP = TM['keep']
NEWDUR = sum(b - a for a, b in KEEP); END = NEWDUR + 2.4
A2M_P = json.load(open('a2m.json'))
def _pl(x, P, i, j):
    for (a0, b0), (a1, b1) in zip(P, P[1:]):
        if x <= a1 if i == 0 else x <= b1:
            u0, u1, v0, v1 = (a0, a1, b0, b1) if i == 0 else (b0, b1, a0, a1)
            return v0 + (x - u0) * (v1 - v0) / max(1e-6, u1 - u0)
    a1, b1 = P[-1]; return (b1 + x - a1) if i == 0 else (a1 + x - b1)
def A2M(x): return _pl(x, A2M_P, 0, 1)
def M2A(x): return _pl(x, A2M_P, 1, 0)
def fwd(t):
    acc = 0
    for a, b in KEEP:
        if t < a: return acc
        if t <= b: return acc + t - a
        acc += b - a
    return acc + (t - KEEP[-1][1])
def inv(tn):
    acc = 0
    for a, b in KEEP:
        if tn <= acc + (b - a): return a + (tn - acc)
        acc += b - a
    return KEEP[-1][1] + (tn - acc)
FS = '/home/user/powerpoint-coachtarn/diaryplanner-kit/fonts/SoiBold.otf'
FK = '/home/user/powerpoint-coachtarn/diaryplanner-kit/fonts/'
FB = FK + 'LINESeedSansTH_XBd.ttf'; FBD = FK + 'LINESeedSansTH_Bd.ttf'
HAND = '/home/user/powerpoint-coachtarn/studio/fonts/g/Sriracha-Regular.ttf'
INK = (58, 36, 24); BRN = (196, 98, 45); CRM = (255, 248, 234); MUS = (245, 197, 66)
_F = {}
def font(p, s):
    if (p, s) not in _F: _F[(p, s)] = ImageFont.truetype(p, s, layout_engine=ImageFont.Layout.RAQM)
    return _F[(p, s)]
_A = {}
PATCH = {'s4_sofa_sleep': [(160, 1188, 330, 1268, 1, 0)], 'min_full34': [(200, 1268, 335, 1330, 0, 0)]}
def A(n):
    if n not in _A:
        p = 'a/' + n + ('.webp' if os.path.exists('a/' + n + '.webp') else '.png')
        if n == 'logo': p = os.path.expanduser('~/.claude/skills/diaryplanner-illustrated-clip/engine/cover/logo_cream.png')
        im_ = Image.open(p).convert('RGBA')
        if p.endswith('.webp') and im_.width < 1000: im_ = im_.crop((0, 0, im_.width, int(im_.height * 0.93)))
        for (x0_, y0_, x1_, y1_, sx_, sy_) in PATCH.get(n, []):
            reg = np.asarray(im_.crop((x0_, y0_, x1_, y1_)).convert('RGB')).astype(np.float32)
            lum = reg.mean(2); paper = np.median(reg[lum > np.percentile(lum, 60)], 0)
            ink = (reg[..., 0] - reg[..., 2] > 35) if sx_ == 1 else ((lum < paper.mean() - 18) & (reg[..., 2] - reg[..., 0] < 8))
            shd = Image.fromarray((((reg[..., 2] - reg[..., 0] > 5) & (lum < paper.mean() - 15)) * 255).astype('uint8')).filter(ImageFilter.MaxFilter(11))
            m = Image.fromarray((ink * 255).astype('uint8')).filter(ImageFilter.MaxFilter(7))
            m = Image.fromarray((np.asarray(m) * (np.asarray(shd) == 0)).astype('uint8')).filter(ImageFilter.GaussianBlur(2))
            fill = Image.new('RGBA', m.size, tuple(int(v) for v in paper) + (255,))
            sub = im_.crop((x0_, y0_, x1_, y1_)); sub.paste(fill, (0, 0), m); im_.paste(sub, (x0_, y0_))
            im_ = im_.filter(ImageFilter.SMOOTH) if False else im_
        _A[n] = im_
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

def AN(n):
    if n in anim.CFG: return anim.frame(n, TN[0], base=A(n))
    return A(n)
TN = [0.0]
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
    im = AN(n); k = w / im.width * s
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
_CI = {}
def capimg(p):
    if p not in _CI: _CI[p] = Image.open(p).convert('RGBA')
    return _CI[p]
WORDS = json.load(open('words.json'))
LT = []
def buildLT():
    for j, L in enumerate(TL['lines']):
        a = fwd(L['wt'][0]) - 0.02
        cuts_ = [A2M(t0) for t0, _, _, _ in SH if a - 0.01 < A2M(t0) <= a + 0.35]
        if cuts_: a = max(cuts_) + 0.01
        nxt = fwd(TL['lines'][j + 1]['wt'][0]) if j + 1 < len(TL['lines']) else 1e9
        cut = min([A2M(t0) for t0, _, _, _ in SH if A2M(t0) > a + 0.1] + [1e9])
        b = min(fwd(L['end']) + 0.18, nxt - (0.06 if j == 10 else 0.1), cut - 0.14)
        LT.append((a, b, [fwd(x) for x in L['wt']]))

def caption(c, tn, cy):
    if not LT: buildLT()
    for L, (a, b, wts) in zip(TL['lines'], LT):
        if not (a <= tn <= b): continue
        full = capimg(f"cap2/l{L['i']}_box.png")
        din = clamp((tn - a) / (4 / FPS)); dout = clamp((b - tn) / (4 / FPS))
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
        if len(L['rows']) >= 3: cy -= 45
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
