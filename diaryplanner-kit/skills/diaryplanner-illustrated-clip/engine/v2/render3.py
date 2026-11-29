# clip "คิดวน" v3: warm crayon cast, clip-04 style phrase captions, no music
import sys, os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
W, H, FPS = 1080, 1920, 24
INK = (58, 36, 24); BRN = (196, 98, 45); CRM = (255, 248, 234); MUS = (245, 197, 66); RED = (214, 72, 44)
TL = json.load(open('tl.json'))
LS = '/tmp/claude-0/-home-user-powerpoint-coachtarn/ccfaed29-368c-55e2-9b0b-9e0213274b93/scratchpad/fonts/lineseed-dl/package/'
FB = LS + 'LINESeedSansTH_XBd.ttf'
HAND = '/home/user/powerpoint-coachtarn/studio/fonts/g/Sriracha-Regular.ttf'
_F = {}
def font(p, s):
    if (p, s) not in _F: _F[(p, s)] = ImageFont.truetype(p, s, layout_engine=ImageFont.Layout.RAQM)
    return _F[(p, s)]
_A = {}
def A(n):
    if n not in _A:
        for d in ('cast3', 'bg3', 'cast'):
            p = f'{d}/{n}.png'
            if os.path.exists(p): _A[n] = Image.open(p).convert('RGBA'); break
    return _A[n]
_S = {}
def sc(n, h=None, w=None):
    k = (n, h, w)
    if k not in _S:
        im = A(n)
        if h: s = h / im.height
        else: s = w / im.width
        _S[k] = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    return _S[k]
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def spring(x):
    x = clamp(x, 0, 3); return 1 - math.exp(-6 * x) * math.cos(9 * x)
def paste(c, im, x, y, anchor='bc', alpha=1.0, rot=0, s=1.0, sy=None):
    sy = s if sy is None else sy
    if s != 1 or sy != 1: im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * sy))), Image.BILINEAR)
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
    w, h = im.size
    x0, y0 = {'bc': (x - w / 2, y - h), 'c': (x - w / 2, y - h / 2), 'tl': (x, y)}[anchor]
    l = Image.new('RGBA', c.size, (0, 0, 0, 0)); l.paste(im, (int(round(x0)), int(round(y0))), im); c.alpha_composite(l)
_B = {}
def bg(n, cx=.5, cy=.5, z=1.0):
    k = (n, z)
    if k not in _B:
        im = A(n).convert('RGB'); s = max(W / im.width, H / im.height) * z
        _B[k] = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    im = _B[k]
    x = int(clamp(cx * im.width - W / 2, 0, im.width - W)); y = int(clamp(cy * im.height - H / 2, 0, im.height - H))
    return im.crop((x, y, x + W, y + H)).convert('RGBA')
def tint(c, col, a): return Image.blend(c, Image.new('RGBA', c.size, col + (255,)), a)
def br(t, ph=0): return 1 + 0.01 * math.sin(t * 2.2 + ph)
def bob(t, ph=0, a=10): return a * math.sin(t * 2.0 + ph)
def shadow(c, x, y, w, a=60):
    d = ImageDraw.Draw(c, 'RGBA'); d.ellipse((x - w / 2, y - 16, x + w / 2, y + 16), fill=(120, 60, 20, a))
def paperbg(col=(253, 240, 214)):
    c = Image.new('RGBA', (W, H), col + (255,)); d = ImageDraw.Draw(c, 'RGBA')
    r = np.random.default_rng(3)
    for _ in range(60):
        x, y = r.integers(0, W), r.integers(0, H); d.ellipse((x - 90, y - 60, x + 90, y + 60), fill=(240, 200, 140, 18))
    return c
def ttext(c, xy, s, size, col, anchor='mm', stroke=0, sf=None, f=FB, rot=0):
    if rot == 0:
        ImageDraw.Draw(c).text(xy, s, font=font(f, size), fill=col, anchor=anchor, stroke_width=stroke, stroke_fill=sf); return
    tmp = Image.new('RGBA', (1000, int(size * 2.4))); ImageDraw.Draw(tmp).text((500, size * 1.2), s, font=font(f, size), fill=col, anchor='mm', stroke_width=stroke, stroke_fill=sf)
    tmp = tmp.crop(tmp.getbbox()); paste(c, tmp, xy[0], xy[1], 'c', rot=rot)

# ---------- meeting thumbnail + polaroid ----------
_MT = None
def meet_thumb():
    global _MT
    if _MT is None:
        c = bg('meeting'); paste(c, sc('c_man', 900), 240, 1520); paste(c, sc('c_woman', 880), 860, 1540)
        paste(c, sc('r_gesture', 1500), 470, 2000); _MT = c.convert('RGB')
    return _MT
_P = {}
def pol(w, rot=0, which='p_pol1'):
    k = (w, rot, which)
    if k not in _P:
        fr = sc(which, w=w).copy(); mt = meet_thumb()
        # inner window of polaroid approx 17%..86% x, 12%..77% y
        ix0, iy0, ix1, iy1 = int(fr.width * .17), int(fr.height * .14), int(fr.width * .84), int(fr.height * .78)
        th = mt.resize((ix1 - ix0, int((ix1 - ix0) * 16 / 9)), Image.LANCZOS)
        th = th.crop((0, int(th.height * .2), th.width, int(th.height * .2) + iy1 - iy0))
        fr.paste(th, (ix0, iy0)); dd = ImageDraw.Draw(fr); dd.rectangle((ix0, iy0, ix1, iy1), outline=(40, 40, 50), width=3)
        _P[k] = fr.rotate(rot, Image.BICUBIC, expand=True) if rot else fr
    return _P[k]
def bubble(c, x, y, w, h, right, p):
    if p <= 0: return
    im = Image.new('RGBA', (w + 20, h + 20)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, w + 8, h + 8), 30, fill=CRM if not right else (255, 222, 150), outline=BRN, width=5)
    for i in range(2): d.line((34, 30 + i * 28 + 8, w - 40 - i * 60, 30 + i * 28 + 8), fill=(200, 150, 110), width=8)
    s = .6 + .4 * spring(p); paste(c, im, x, y, 'c', s=s, alpha=clamp(p * 3))

# ---------- captions (clip-04 style: phrase reveal in a growing card) ----------
CH = {0: ['เรื่องแย่ๆ', 'เกิดแค่ครั้งเดียว'], 1: ['แต่เราเอามา', 'คิดซ้ำอีกเป็นสิบรอบ'], 2: ['อาบน้ำอยู่', 'ก็นึกถึงประโยค|', 'ที่พูดพลาดในห้องประชุม'],
      3: ['จะนอนแล้ว', 'ก็เปิดแชตเก่า|', 'ขึ้นมาอ่านอีก'], 4: ['อาการแบบนี้', 'เรียกว่า "คิดวน"'], 5: ['งานวิจัยหลายชิ้นพบว่า|', 'ยิ่งคิดวน', 'ความรู้สึกแย่|', 'ยิ่งอยู่นานขึ้น'],
      6: ['มีนักวิจัยลองให้คน|', 'นึกถึงเรื่อง', 'ที่ทำให้เสียใจ'], 7: ['กลุ่มแรก', 'ให้นึกเหมือน|', 'กลับไปอยู่ในเหตุการณ์นั้น', 'อีกครั้ง'],
      8: ['กลุ่มที่สอง', 'ให้ถอยออกมา|', 'มองตัวเองในเรื่องนั้น', 'เหมือนคนนอก'], 9: ['ผลคือ', 'กลุ่มที่ถอยออกมามอง|', 'รู้สึกแย่น้อยกว่า'],
      10: ['เสียใจได้นะ|', 'เพราะเรื่องนั้น', 'สำคัญกับเรา'], 11: ['แค่อย่าปล่อยให้มัน|', 'เล่นซ้ำในหัว', 'ทั้งคืน'], 12: ['คืนนี้ลองหยิบ', 'กระดาษมาสักแผ่น'],
      13: ['เขียนเล่าเรื่องนั้น|', 'เหมือนเป็นเรื่องของคนอื่น|', 'โดยใช้ชื่อตัวเอง'], 14: ['สมมติเราชื่อมิ้น|', 'แทนที่จะเขียนว่า|', '"ฉันพูดพลาด', 'ในห้องประชุม"'],
      15: ['ลองเขียนว่า|', '"วันนี้มิ้นพูดพลาด', 'ในห้องประชุม|', 'มิ้นเลยเสียใจทั้งวัน"'], 16: ['บรรทัดสุดท้าย|', 'เขียนประโยคเดียว', 'ที่อยากบอกมิ้น'],
      17: ['เช่น', '"พลาดครั้งเดียว|', 'ไม่ได้แปลว่า', 'มิ้นทำงานไม่เก่งนะ"'], 18: ['เขียนจบแล้วพับเก็บ|', 'ให้คืนนี้เรื่องนี้', 'จบอยู่บนกระดาษ|', 'ก่อนนะคะ']}
KEY = {0: 'ครั้งเดียว', 1: 'สิบรอบ', 4: 'คิดวน', 5: 'อยู่นานขึ้น', 7: 'กลุ่มแรก', 8: 'กลุ่มที่สอง', 9: 'แย่น้อยกว่า', 10: 'สำคัญกับเรา', 12: 'กระดาษ', 13: 'ชื่อตัวเอง', 14: 'มิ้น', 16: 'ประโยคเดียว', 18: 'จบอยู่บนกระดาษ'}
CF = 56; LH = 82
def cap_layout(i):
    rows = [[]];
    for ph in CH[i]:
        br_ = ph.endswith('|'); rows[-1].append(ph.rstrip('|'))
        if br_: rows.append([])
    rows = [r for r in rows if r]
    d = ImageDraw.Draw(Image.new('RGBA', (4, 4))); f = font(FB, CF)
    rowtxt = [' '.join(r) for r in rows]
    rw = [d.textlength(t, font=f) for t in rowtxt]
    seq = []  # (row, phrase index in row, prefix text through this phrase)
    for ri, r in enumerate(rows):
        for pi in range(len(r)): seq.append((ri, ' '.join(r[:pi + 1])))
    return rows, rowtxt, rw, seq
_CL = {i: cap_layout(i) for i in CH}
def cap_times(i):
    L = TL[i]; a = L['t0']; b = L['t1']; rows, rowtxt, rw, seq = _CL[i]
    lens = [len(p.rstrip('|')) for p in CH[i]]; tot = sum(lens); ts = []; acc = 0
    for n in lens: ts.append(a + (b - a) * acc / tot * 0.92); acc += n
    return ts
_AL = json.load(open('align.json'))['phr']
_CT = {i: _AL[str(i)] for i in CH}
def draw_caption(c, T, pos):
    for i in CH:
        a = TL[i]['t0'] - 0.04; b = TL[i]['t1'] + 0.15
        if i + 1 < len(TL): b = min(b, TL[i + 1]['t0'] - 0.1)
        if not (a <= T < b): continue
        rows, rowtxt, rw, seq = _CL[i]; ts = _CT[i]
        k = max(j for j in range(len(ts)) if ts[j] <= max(T, ts[0]))  # last revealed phrase index
        vis_rows = seq[k][0] + 1
        f = font(FB, CF)
        # card grows per row: row appears 2 frames before its first phrase text
        tw = max(rw[:vis_rows]); cw = int(tw + 84); chh = int(LH * vis_rows + 46)
        # grow anim for newest row
        first_of_row = [j for j, (ri, _) in enumerate(seq) if ri == vis_rows - 1][0]
        g = clamp((T - ts[first_of_row]) * FPS / 2)
        if vis_rows > 1: chh = int(LH * (vis_rows - 1 + ease(g)) + 46)
        pin = clamp((T - a) / .12); pout = clamp((b - T) / .12)
        im = Image.new('RGBA', (cw + 30, chh + 40)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((12, 22, cw + 12, chh + 22), 26, fill=(120, 60, 20, 45))
        d.rounded_rectangle((8, 14, cw + 8, chh + 14), 26, fill=CRM, outline=BRN, width=5)
        d.polygon([(cw / 2 - 70, 4), (cw / 2 + 70, 10), (cw / 2 + 66, 40), (cw / 2 - 74, 34)], fill=(246, 212, 107, 220))
        key = KEY.get(i)
        for ri in range(vis_rows):
            idxs = [j for j, (r_, _) in enumerate(seq) if r_ == ri and j <= k]
            if not idxs: continue
            pre = seq[idxs[-1]][1]
            x0 = 8 + (cw - rw[ri]) / 2; y = 14 + 23 + LH * ri + LH / 2
            # fade newest phrase
            jn = idxs[-1]; fa = clamp((T - ts[jn]) * FPS / 3) if ri == vis_rows - 1 and jn == k else 1.0
            if ri == vis_rows - 1 and vis_rows > 1 and jn == first_of_row: fa = clamp((T - ts[jn] - 2 / FPS) * FPS / 2)
            prev = seq[idxs[-2]][1] if len(idxs) > 1 else ''
            full_done = (k == len(seq) - 1) or (seq[k][0] > ri)
            if key and key in rowtxt[ri] and key in pre:
                p = pre.index(key); kx = x0 + d.textlength(pre[:p], font=f); kw = d.textlength(key, font=f)
                hl = clamp((T - ts[jn] - .2) / .25)
                d.rounded_rectangle((kx - 6, y + 6, kx - 6 + (kw + 12) * ease(hl), y + 34), 8, fill=(245, 197, 66, 230))
            if prev: d.text((x0, y), prev, font=f, fill=INK, anchor='lm')
            if fa > 0:
                lay = Image.new('RGBA', im.size); ImageDraw.Draw(lay).text((x0, y), pre, font=f, fill=INK + (int(255 * fa),), anchor='lm')
                if prev:  # avoid double-drawing prev part
                    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rectangle((x0 + d.textlength(prev, font=f) + 2, 0, im.width, im.height), fill=255)
                    lay.putalpha(Image.composite(lay.getchannel('A'), Image.new('L', im.size, 0), m))
                im.alpha_composite(lay)
        s = (0.9 + 0.1 * eout(pin)) * (0.85 + 0.15 * pout)
        y0 = 330 if pos == 'top' else 1390
        paste(c, im, W / 2, y0 + im.height / 2, 'c', alpha=min(pin, pout), s=s, rot=-0.6)

# ---------- title / watermark ----------
def title(c, T):
    if T >= 69.3: return
    if T < 2.0:
        p = spring(T / .45); out = clamp((2.0 - T) / .25)
        tmp = Image.new('RGBA', (W, 420)); d = ImageDraw.Draw(tmp)
        d.text((W / 2, 110), 'ทำไมเราถึง', font=font(FB, 92), fill=(255, 246, 230), anchor='mm', stroke_width=10, stroke_fill=(30, 18, 20))
        f2 = font(FB, 132); tw = d.textlength('คิดวนเรื่องเดิม', font=f2)
        band = Image.new('RGBA', (int(tw + 90), 190)); ImageDraw.Draw(band).rounded_rectangle((0, 0, tw + 90, 188), 22, fill=(22, 18, 26))
        ImageDraw.Draw(band).text(((tw + 90) / 2, 88), 'คิดวนเรื่องเดิม', font=f2, fill=(255, 201, 74), anchor='mm')
        band = band.rotate(2, Image.BICUBIC, expand=True); tmp.alpha_composite(band, (int((W - band.width) / 2), 190))
        paste(c, tmp, W / 2, 520, 'c', s=p, alpha=out)
    else:
        p = ease((T - 2.0) / .35)
        f = font(FB, 38); d0 = ImageDraw.Draw(Image.new('RGBA', (4, 4)))
        w1 = d0.textlength('ทำไมเราถึง ', font=f); w2 = d0.textlength('คิดวนเรื่องเดิม', font=f)
        tmp = Image.new('RGBA', (int(w1 + w2 + 70), 96)); d = ImageDraw.Draw(tmp)
        d.rounded_rectangle((2, 6, w1 + w2 + 60, 86), 18, fill=(22, 18, 26, 235))
        d.text((26, 46), 'ทำไมเราถึง ', font=f, fill=(255, 246, 230), anchor='lm'); d.text((26 + w1, 46), 'คิดวนเรื่องเดิม', font=f, fill=(255, 201, 74), anchor='lm')
        paste(c, tmp, 36, 150, 'tl', alpha=p)
WM = None
def watermark(c, T):
    global WM
    if WM is None:
        wm = A('wm'); WM = wm.resize((round(wm.width * .7), round(wm.height * .7)), Image.LANCZOS)
        WM.putalpha(WM.getchannel('A').point(lambda v: int(v * .6)))
    if T < 69.3: c.alpha_composite(WM, (W - WM.width - 36, 172))

# ---------- shots ----------
def st(i): return TL[i]['t0'] - 0.06
def S_meet(t, T):   # L0
    c = bg('meeting', .5, .5, 1.05)
    m = sc('c_man', 880).filter(ImageFilter.GaussianBlur(2)); paste(c, m, 210, 1430 + bob(t, 1, 4))
    w = sc('c_woman', 860).filter(ImageFilter.GaussianBlur(2)); paste(c, w, 880, 1450 + bob(t, 2, 4))
    if t > .85:
        k = spring((t - .85) / .35); paste(c, sc('x_burst', 900), 470, 980, 'c', s=.4 + .6 * k, alpha=clamp((t - .85) * 6))
    paste(c, sc('r_gesture', 1520), 470, 2250, sy=br(t))
    if t > 1.0:
        p = clamp((t - 1.0) / .3); paste(c, sc('e_drops', 170), 700, 760 + 30 * (t - 1), 'c', alpha=p, s=.6 + .4 * spring(p))
    return c, 1.0 + 0.04 * t, 'bottom'
def S_replay(t, T):  # L1
    c = bg('meeting', .5, .45, 1.25).filter(ImageFilter.GaussianBlur(10)); c = tint(c, (120, 70, 40), .25)
    paste(c, sc('f_glance', 1500), 540, 2180, sy=br(t))
    dur = TL[1]['t1'] - st(1); n = 1 + int(9 * clamp(t / (dur * .8)))
    for k in range(n):
        a = k / 10 * 2 * math.pi + t * 1.1; p = clamp((t - k * dur * .08) / .18)
        x = 540 + 400 * math.cos(a); y = 520 + 150 * math.sin(a) - 60 * (math.sin(a) > .3)
        paste(c, pol(210, int((k * 37) % 30 - 15)), x, y, 'c', alpha=p, s=.6 + .4 * spring(p))
    ttext(c, (880, 330), f'x{n}', 120, RED, stroke=10, sf=CRM, rot=-8)
    return c, 1.0 + 0.03 * t, 'bottom'
def S_bath(t, T):  # L2
    c = bg('bath', .5, .5, 1.0)
    paste(c, sc('r_towel', 1450), 400, 2000, sy=br(t))
    for k, (nm, x0, w0, sp, ph0) in enumerate((('s_steam', 160, 520, .10, 0), ('s_steam2', 930, 330, .13, .4), ('s_steam', 900, 420, .09, .7))):
        ph = (t * sp + ph0) % 1; y = 1750 - ph * 1100
        paste(c, sc(nm, w=w0), x0 + 40 * math.sin(t * .8 + k), y, 'c', alpha=.75 * math.sin(ph * math.pi))
    for k, (nm, x0, w0, sp) in enumerate((('s_bub_mid', 860, 150, .16), ('s_bub_s1', 140, 90, .21), ('s_bub_s2', 980, 70, .19), ('s_bub_big', 200, 170, .12), ('s_bub_s3', 760, 80, .23))):
        ph = (t * sp + k * .21) % 1
        paste(c, sc(nm, w=w0), x0 + 30 * math.sin(t * 1.3 + k), 1800 - ph * 1500, 'c', alpha=min(1, 3 * math.sin(ph * math.pi)))
    d = ImageDraw.Draw(c, 'RGBA')
    for k in range(0):
        ph = (t * .22 + k / 8) % 1; x = (60 + (k * 97) % 220) if k % 2 else (820 + (k * 61) % 220); y = 1700 - ph * 1400; r = 80 + 70 * ph
        d.ellipse((x - r, y - r * .7, x + r, y + r * .7), fill=(255, 250, 240, int(40 * math.sin(ph * math.pi))))
    p = spring(clamp((t - .3) / .45))
    for j, (xx, yy, ww) in enumerate(((640, 790, 50), (690, 715, 72))):
        if p > .1: paste(c, sc('s_bub_s4', w=ww), xx, yy, 'c', s=p)
    paste(c, sc('l_cloud1', w=560), 800, 520 + bob(t, 0, 8), 'c', s=p)
    if p > .3: paste(c, pol(190, 6), 800, 520 + bob(t, 0, 8), 'c', s=p)
    return c, 1.02 + 0.03 * t, 'bottom'
def S_bed(t, T):  # L3
    c = bg('bed', .5, .45, 1.06)
    glow = Image.new('RGBA', (W, H)); gd = ImageDraw.Draw(glow)
    for r in range(6): gd.ellipse((620 - 260 + r * 30, 760 - 260 + r * 30, 620 + 260 - r * 30, 760 + 260 - r * 30), fill=(255, 240, 200, 12))
    c.alpha_composite(glow)
    for j in range(4):
        p = clamp((t - .25 - j * .4) / .3); bubble(c, 820 if j % 2 == 0 else 860, 1100 - j * 130 + 30 * t, 280, 90, j % 2 == 1, p)
    paste(c, sc('e_moon', 200), 880, 360 + bob(t, 1, 6), 'c', alpha=.95)
    return c, 1.0 + 0.04 * t, 'bottom'
def S_tag(t, T):  # L4
    c = paperbg((252, 232, 196))
    paste(c, sc('f_glance', 1550), 540, 2220, sy=br(t))
    p = spring(clamp(t / .4)); paste(c, sc('e_tangle', 300), 470 + bob(t, 0, 6), 500, 'c', s=p, rot=int(-t * 40) % 360)
    sw = clamp((t - .45) / .5)
    if sw > 0:
        tag = sc('l_tag', 330).copy(); ttext(tag, (tag.width / 2 + 6, tag.height * .6), 'คิดวน', 92, RED, rot=0)
        ang = 18 * math.exp(-3 * (t - .45)) * math.cos(8 * (t - .45))
        paste(c, tag, 860, -300 + 560 * eout(sw), 'tl' if False else 'c', rot=ang)
    return c, 1.0 + 0.03 * t, 'bottom'
def S_graph(t, T):  # L5
    c = paperbg((250, 236, 208)); paste(c, sc('l_note', 1500), 540, 1760, rot=-2)
    d = ImageDraw.Draw(c); dur = TL[5]['t1'] - st(5)
    x0, y0, x1, y1 = 250, 1300, 860, 560
    d.line((x0, y1 - 30, x0, y0, x1 + 20, y0), fill=INK, width=7)
    ttext(c, (x0 + 10, y1 - 70), 'ความรู้สึกแย่', 40, INK, 'lm'); ttext(c, (x1 + 10, y0 + 46), 'เวลา', 40, INK, 'rm')
    def curve(loops, prog, col):
        pts = []
        for i in range(int(200 * prog)):
            u = i / 200; v = math.exp(-u * (6 if not loops else 1.4))
            if loops: v = min(1, v + 0.12 * sum(math.exp(-((u - q) / .03) ** 2) for q in (.2, .4, .6, .8)))
            pts.append((x0 + u * (x1 - x0), y0 - 50 - v * (y0 - y1 - 100)))
        if len(pts) > 1: d.line(pts, fill=col, width=12, joint='curve')
        return pts
    curve(False, clamp(t / 1.0), (120, 140, 90))
    pts = curve(True, clamp((t - 1.0) / (dur - 1.6)), RED)
    if t > .3: ttext(c, (x0 + 130, y0 - 160), 'ไม่คิดวน', 38, (100, 120, 70), rot=0)
    if len(pts) > 20:
        x, y = pts[-1]; paste(c, sc('e_rain', 160), x, y - 130 + bob(t, 0, 5), 'c')
        ttext(c, (min(x, 760), y - 230), 'คิดวน', 42, RED)
    return c, 1.0 + 0.02 * t, 'bottom'
def S_res(t, T):  # L6
    c = paperbg((253, 236, 200)); d = ImageDraw.Draw(c, 'RGBA'); d.ellipse((380, 500, 1280, 1500), fill=(255, 205, 110, 90))
    shadow(c, 720, 1560, 520)
    paste(c, sc('c_res', 1250), 720, 1570, sy=br(t))
    p = spring(clamp((t - .5) / .45)); paste(c, pol(330, -8), 280, 760 + bob(t, 0, 8), 'c', s=p)
    paste(c, sc('e_star1', 120), 120, 520, 'c', s=p); paste(c, sc('e_star2', 90), 420, 470, 'c', s=p)
    return c, 1.0 + 0.03 * t, 'bottom'
def S_g1(t, T):  # L7 group 1, POV
    c = bg('meeting', .5, .5, 1.2)
    paste(c, sc('c_man', 1350), 300, 1930 + bob(t, 0, 4), sy=br(t)); paste(c, sc('c_woman', 1300), 820, 1960 + bob(t, 1, 4), sy=br(t, 1))
    hb = abs(math.sin(t * 6.5)) ** 8
    c = tint(c, (230, 60, 30), .18 + .06 * hb)
    d = ImageDraw.Draw(c, 'RGBA'); d.rectangle((0, 0, W, H), outline=(150, 20, 10, int(90 + 80 * hb)), width=int(50 + 50 * hb))
    tag = sc('l_tag', 230).copy(); ttext(tag, (tag.width / 2 + 4, tag.height * .6), 'กลุ่ม 1', 54, INK)
    p = spring(clamp((t - .2) / .4)); paste(c, tag, 210, 470, 'c', s=p, rot=-8)
    return c, 1.04 + 0.05 * t + .004 * math.sin(t * 40) * (t < 2), 'bottom'
def S_g2(t, T):  # L8 group 2, shrink into stage
    c = bg('theater', .5, .5, 1.0); s0 = W / A('theater').width  # bg scale
    sc_ = max(W / A('theater').width, H / A('theater').height); offx = (A('theater').width * sc_ - W) / 2; offy = (A('theater').height * sc_ - H) / 2
    sx0, sy0, sx1, sy1 = 136 * sc_ - offx, 353 * sc_ - offy, 501 * sc_ - offx, 563 * sc_ - offy
    p = ease(t / 1.2)
    x0 = 0 + (sx0 - 0) * p; y0 = 0 + (sy0 - 0) * p; x1 = W + (sx1 - W) * p; y1 = H + (sy1 - H) * p
    mt = meet_thumb(); bw, bh = int(x1 - x0), int(y1 - y0)
    s = max(bw / W, bh / H); th = mt.resize((max(1, int(W * s)), max(1, int(H * s))), Image.BILINEAR)
    th = th.crop(((th.width - bw) // 2, (th.height - bh) // 2, (th.width - bw) // 2 + bw, (th.height - bh) // 2 + bh))
    c.paste(th, (int(x0), int(y0)))
    c = tint(c, (210, 220, 230), .12 * p)
    a = clamp((t - .8) / .5); paste(c, sc('r_back', 1150), 300 - 120 * (1 - eout(a)), 2010, alpha=a, sy=br(t))
    tag = sc('l_tag', 230).copy(); ttext(tag, (tag.width / 2 + 4, tag.height * .6), 'กลุ่ม 2', 54, INK)
    q = spring(clamp((t - .3) / .4)); paste(c, tag, 870, 470, 'c', s=q, rot=8)
    return c, 1.0 + 0.02 * t, 'bottom'
def meter(c, x, y, lvl, col):
    d = ImageDraw.Draw(c); hh = 440
    d.rounded_rectangle((x - 46, y - hh, x + 46, y), 26, fill=CRM, outline=BRN, width=6)
    lv = int(hh * lvl)
    if lv > 30: d.rounded_rectangle((x - 36, y - lv + 8, x + 36, y - 8), 20, fill=col)
    ttext(c, (x, y + 48), 'แย่', 40, INK)
def S_split(t, T):  # L9
    c = Image.new('RGBA', (W, H), (250, 200, 170, 255)); d = ImageDraw.Draw(c)
    d.rectangle((W // 2, 0, W, H), fill=(246, 236, 214))
    L = Image.new('RGBA', (W // 2, H)); paste(L, sc('f_alarm', 1150), W // 4, 1520, sy=br(t)); c.alpha_composite(L)
    R = Image.new('RGBA', (W // 2, H)); paste(R, sc('calm' if os.path.exists('cast3/calm.png') else 'f_glance', 1150), W // 4, 1520, sy=br(t, 1)); c.alpha_composite(R, (W // 2, 0))
    d = ImageDraw.Draw(c); d.line((W // 2, 0, W // 2, H), fill=BRN, width=8)
    for lab, x, rot in (('กลุ่ม 1', 270, -6), ('กลุ่ม 2', 810, 6)):
        tag = sc('l_tag', 200).copy(); ttext(tag, (tag.width / 2 + 4, tag.height * .6), lab, 46, INK); paste(c, tag, x, 300, 'c', rot=rot)
    drop = ease((t - .8) / 1.2)
    meter(c, 80, 1330, .85, RED); meter(c, W - 80, 1330, .85 - .5 * drop, (140, 170, 110))
    return c, 1.0 + 0.015 * t, 'bottom'
def sofa_scene(t):
    c = bg('sofa', .62, .5, 1.0)
    d = ImageDraw.Draw(c, 'RGBA'); d.ellipse((-300, 200, 600, 1100), fill=(255, 230, 170, 40))
    shadow(c, 560, 1930, 560, 70); paste(c, sc('r_pillow', 1300), 560, 1960, sy=br(t))
    return c
def S_sofa1(t, T):  # L10
    c = sofa_scene(t); p = spring(clamp((t - .4) / .5))
    paste(c, sc('e_heart', 200), 560 + bob(t, 0, 8), 560 - 25 * t, 'c', s=p)
    paste(c, sc('e_star3', 90), 380, 640, 'c', s=p); paste(c, sc('e_star2', 70), 750, 560, 'c', s=p)
    return c, 1.04 + 0.03 * t, 'bottom'
def S_sofa2(t, T):  # L11
    c = sofa_scene(t); dur = TL[11]['t1'] - st(11)
    box_open = t < dur - .25
    paste(c, sc('p_boxopen' if box_open else 'p_boxclosed', w=420), 860, 1880)
    for k in range(6):
        spd = 1.2 * (1 - ease(t / dur)); a = k / 6 * 2 * math.pi + t * (spd + .3)
        fall = ease((t - .5 - k * .18) / .45)
        x = 560 + 330 * math.cos(a); y = 640 + 200 * math.sin(a)
        x += (860 - x) * fall; y += (1700 - y) * fall
        if fall < 1: paste(c, pol(160, (k * 23) % 30 - 15), x, y, 'c', s=1 - .45 * fall)
    return c, 1.04 + 0.02 * t, 'bottom'
def S_desk(t, T):  # L12
    c = bg('desk', .32, .55, 1.0)
    p = eout(t / .9); paste(c, sc('l_note', 900), 700, 2400 - 780 * p, rot=-6)
    for k in range(3):
        ph = (t * .5 + k / 3) % 1; paste(c, sc('x_puff', w=260), 330 + 30 * math.sin(t + k), 980 - ph * 300, 'c', alpha=.5 * math.sin(ph * math.pi))
    return c, 1.0 + 0.03 * t, 'bottom'
def S_hand(t, T):  # L13
    c = bg('hand_pencil', .55, .5, 1.0)
    return c, 1.04 + 0.03 * t + .004 * math.sin(t * 9), 'bottom'
def pencil(c, x, y):
    im = Image.new('RGBA', (60, 420)); d = ImageDraw.Draw(im)
    d.rectangle((14, 60, 46, 340), fill=(250, 190, 50), outline=INK, width=4); d.rectangle((14, 30, 46, 64), fill=(240, 150, 140), outline=INK, width=4)
    d.polygon([(14, 340), (46, 340), (30, 410)], fill=(240, 210, 160), outline=INK); d.polygon([(25, 388), (35, 388), (30, 410)], fill=INK)
    paste(c, im, x + 70, y - 10, 'bc', rot=-28)
NX0, NX1 = 165, 945
def NY(y): return y * 1.248 - 475
def note_bg(): return bg('note_top', .482, .575, 1.3)
def page(c, T):
    pen = None
    def wr(s, y, prog, size=76, col=INK, x=NX0):
        nonlocal pen
        f = font(HAND, size); d0 = ImageDraw.Draw(Image.new('RGBA', (4, 4)))
        while d0.textlength(s, font=f) > NX1 - x and size > 30: size -= 2; f = font(HAND, size)
        tmp = Image.new('RGBA', (1000, int(size * 2.2))); ImageDraw.Draw(tmp).text((4, size * 1.5), s, font=f, fill=col, anchor='ls')
        bb = tmp.getbbox() or (0, 0, 1, 1); wv = int(bb[2] * clamp(prog))
        if wv > 2: c.alpha_composite(tmp.crop((0, 0, wv, tmp.height)), (int(x), int(y - size * 1.5)))
        if 0 < prog < 1: pen = (x + wv, y)
    d = ImageDraw.Draw(c)
    yI, yA, yB, yL, yC, yD = NY(761), NY(847), NY(946), NY(1050), NY(1164), NY(1277)
    a0 = st(14) + .45; s0 = TL[14]['t1'] - .35
    wr('ฉันพูดพลาดในห้องประชุม', yA - 6, (T - a0) / 2.4)
    if T > s0: d.line((NX0 + 2, yA - 34, NX0 + 2 + 120 * clamp((T - s0) / .35), yA - 40), fill=RED, width=9)
    pm = (T - s0 - .4) / .9; wr('วันนี้มิ้น', yI - 6, pm, 62, RED)
    if pm > 0: d.line((NX0 + 40, yA - 70, NX0 + 58, yA - 98, NX0 + 76, yA - 70), fill=RED, width=6)
    wr('มิ้นเลยเสียใจทั้งวัน', yB - 6, (T - _CT[15][3]) / 1.3)
    if T > st(16):
        pl = clamp((T - st(16) - .2) / .5); d.line((NX0, NY(990), NX0 + (NX1 - NX0) * pl, NY(990)), fill=BRN, width=5)
        if pl > .6: wr('บรรทัดสุดท้าย', yL - 6, 1, 46, (170, 120, 90))
    hl = clamp((T - TL[17]['t1'] + .3) / .5)
    if hl > 0:
        d.rounded_rectangle((NX0 - 6, yC - 34, NX0 - 6 + 540 * ease(hl), yC + 4), 10, fill=MUS + (255,))
        d.rounded_rectangle((NX0 - 6, yD - 34, NX0 - 6 + 790 * ease(hl), yD + 4), 10, fill=MUS + (255,))
    wr('พลาดครั้งเดียว', yC - 6, (T - _CT[17][1]) / 1.2, 84)
    wr('ไม่ได้แปลว่ามิ้นทำงานไม่เก่งนะ', yD - 6, (T - _CT[17][2]) / 1.6)
    return pen
def S_page(t, T):  # L14-17 top-down notebook
    c = note_bg(); pen = page(c, T)
    if pen: pencil(c, pen[0], pen[1])
    if T > TL[17]['t1'] - .2:
        p = spring(clamp((T - TL[17]['t1'] + .2) / .4)); paste(c, sc('e_star1', 100), 900, NY(950), 'c', s=p); paste(c, sc('e_heart', 110), 880, NY(1140), 'c', s=p)
    return c, 1.0 + .006 * math.sin(t * .6), 'bottom'
def S_fold(t, T):  # L18
    c = bg('desk', .5, .55, 1.0)
    f = ease(t / .9); m = ease((t - 1.1) / .9)
    pg = note_bg(); page(pg, T); pg = pg.crop((40, 250, 1040, 1750))
    pw = int(pg.width * .6 * (1 - .45 * m)); ph = int(pg.height * .6 * (1 - .5 * f) * (1 - .45 * m))
    closed = t > 2.3
    paste(c, sc('p_boxclosed' if closed else 'p_boxopen', w=600), 560, 1330)
    if ph > 2 and not closed:
        pg2 = pg.resize((pw, ph)).convert('RGBA')
        if f > .3: ImageDraw.Draw(pg2).line((0, ph - 3, pw, ph - 3), fill=BRN, width=5)
        paste(c, pg2, 560, 640 + 460 * m, 'c', alpha=1 - clamp((t - 2.0) / .2))
    dim = clamp((t - 2.7) / 1.0)
    if dim > 0:
        c = tint(c, (60, 35, 40), .35 * dim); paste(c, sc('e_moon', 220), 880, 520 - 120 * dim, 'c', alpha=dim)
    return c, 1.0 + 0.02 * t, 'bottom'
def S_end(t, T):
    c = Image.blend(bg('endbg', .5, .5, 1.0 + .01 * t), Image.new('RGBA', (W, H), (255, 252, 245, 255)), .62)
    if T < 71.2:
        p = spring(clamp(t / .5))
        tmp = Image.new('RGBA', (W, 520)); d = ImageDraw.Draw(tmp)
        d.text((W / 2, 170), 'เรื่องเกิดครั้งเดียว', font=font(FB, 84), fill=INK, anchor='mm')
        d.text((W / 2, 320), 'ให้มันเจ็บครั้งเดียวพอ', font=font(FB, 90), fill=RED, anchor='mm')
        paste(c, tmp, W / 2, 900, 'c', s=p); paste(c, sc('e_heart', 150), 540, 1250, 'c', s=p)
    else:
        p = spring(clamp((T - 71.2) / .5)); lg = A('logo')
        paste(c, lg.resize((int(lg.width * 2.6), int(lg.height * 2.6)), Image.LANCZOS), W / 2, 960, 'c', s=p, alpha=clamp((T - 71.2) / .3))
    return c, 1.0, None
SHOTS = [(0, S_meet), (st(1), S_replay), (st(2), S_bath), (st(3), S_bed), (st(4), S_tag), (st(5), S_graph), (st(6), S_res), (st(7), S_g1), (st(8), S_g2),
         (st(9), S_split), (st(10), S_sofa1), (st(11), S_sofa2), (st(12), S_desk), (st(13), S_hand), (st(14), S_page), (st(18), S_fold), (69.3, S_end)]
WIPES = [(st(7), 'x_cloudO'), (st(8), 'x_cloudY'), (st(12), 'x_puff')]
BARS = [st(9), st(14)]
def frame(fi):
    T = fi / FPS
    k = max(i for i, (a, _) in enumerate(SHOTS) if a <= T); a, fn = SHOTS[k]; t = T - a
    c, z, cpos = fn(t, T)
    if k > 0: z *= 1 + 0.05 * (1 - eout(t / .25))
    if z > 1.0001:
        cw, ch = W / z, H / z
        c = c.crop((int((W - cw) / 2), int((H - ch) / 2), int((W + cw) / 2), int((H + ch) / 2))).resize((W, H), Image.BILINEAR)
    for tc, nm in WIPES:
        u = (T - tc) / .3
        if -1 < u < 1:
            cov = 1 - abs(u)
            for j, (px, py) in enumerate(((180, 300), (900, 560), (260, 980), (860, 1320), (240, 1660), (820, 1900), (540, 900))):
                s_ = 2.2 * eout(cov * 1.5)
                if s_ > .05: paste(c, sc(nm, w=700), px + (1 - cov) * (320 if j % 2 else -320), py, 'c', s=s_)
    for tc in BARS:
        u = (T - tc) / .4
        if 0 < u < 1: paste(c, sc('x_bar', w=1400), -800 + 2700 * ease(u), 1000, 'c', s=1.6, rot=6)
    title(c, T); watermark(c, T)
    if cpos and T < 69.3: draw_caption(c, T, cpos)
    img = c.convert('RGB')
    if t < 2 / FPS and k > 0: img = Image.blend(img, Image.new('RGB', (W, H), (255, 246, 228)), .2)
    from fx import look
    return look(img, T, fi, warm=.4, leak=.4)
if __name__ == '__main__':
    a, b = int(sys.argv[1]), int(sys.argv[2]); os.makedirs('frames3', exist_ok=True)
    for fi in range(a, b): frame(fi).save(f'frames3/{fi:05d}.jpg', quality=90)
