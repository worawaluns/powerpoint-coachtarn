import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'render_base.py')).read())
WARM = 0.2
exec(open(os.path.join(HERE, 'j9style.py')).read())
# Soi 4 "semibold" everywhere (Ice 2 Dec): Soi Regular + 2px self-stroke (no SemiBold file in kit)
FB = FK + 'LINESeedSansTH_XBd.ttf'; FBD = FK + 'LINESeedSansTH_Bd.ttf'   # headings = LINE Seed (Ice 2 Dec); subtitles = Soi 4 via caps3
_otext = ImageDraw.ImageDraw.text
def _stext(self, xy, text, fill=None, font=None, *a, **k):
    if font is not None and 'Soi' in getattr(font, 'path', '') and 'stroke_width' not in k:
        k['stroke_width'] = max(1, round(font.size / 30)); k['stroke_fill'] = fill
    return _otext(self, xy, text, fill, font, *a, **k)
ImageDraw.ImageDraw.text = _stext
import cv2
# acting beats in clip time (seconds of final clip)
_ACTS = {'s1_socket': [(0.6, 0.4, 'look', 2.5), (1.5, 0.5, 'turn', 4.0)], 'min_full34': [(5.3, 0.6, 'turn', -5.0)],
         's3_sofa_phone': [(6.45, 1.7, 'look', -3.0), (8.35, 1.2, 'sigh', 1.0), (22.3, 1.3, 'look', -4.0), (23.85, 1.2, 'sigh', 2.0)], 's_bed_calm': [(22.5, 1.3, 'look', 4.0), (26.1, 1.4, 'relax', 1.8), (51.1, 1.4, 'relax', 1.0)],
         's4_sofa_sleep': [(10.55, 1.4, 'sigh', 0.8)], 's5_temples': [(15.75, 1.1, 'shake', 2.5)],
         'face_tired': [(28.4, 3.0, 'droop', 1.6), (30.55, 1.4, 'sigh', 0.3)],
         's8_sea': [(32.2, 1.4, 'sigh', 0.8)],
         'min_stand_smile': [(54.85, 0.6, 'hop', 1.5)]}
for _k, _v in _ACTS.items(): anim.CFG[_k]['acts'] = _v
SHAKE = [(16.12, 0.45, 7.0)]  # clip time, dur, px
def zoomc(c, z, ox=0.0, oy=0.0):
    cw, ch = W / z, H / z; x0 = clamp((W - cw) / 2 + ox, 0, W - cw); y0 = clamp((H - ch) / 2 + oy, 0, H - ch)
    return c.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.BILINEAR)
RED = (214, 72, 44); GRN = (98, 160, 92); BLU = (60, 84, 130); CRM2 = (255, 250, 240)
def ov():
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); return L, ImageDraw.Draw(L)
def battery(c, x, y, w, h, lvl, label=None, alpha=1.0, pct=True, fill_a=1.0, cable=False):
    lay = Image.new('RGBA', (int(w + 260), int(h + 130)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = 130, 10
    d.rounded_rectangle((ox, oy, ox + w, oy + h), int(h * .18), fill=(255, 252, 245, 245), outline=INK + (255,), width=8)
    d.rounded_rectangle((ox + w, oy + h * .3, ox + w + 22, oy + h * .7), 6, fill=INK + (255,))
    col = RED if lvl < .3 else ((236, 170, 60) if lvl < .6 else GRN)
    if lvl > 0.005:
        fl = Image.new('RGBA', lay.size, (0, 0, 0, 0)); ImageDraw.Draw(fl).rounded_rectangle((ox + 16, oy + 16, ox + 16 + (w - 32) * clamp(lvl), oy + h - 16), int(h * .1), fill=col + (int(255 * fill_a),)); lay.alpha_composite(fl)
    if pct: d.text((ox + w / 2, oy + h / 2), f'{int(round(lvl * 100))}%', font=font(FB, int(h * .42)), fill=INK, anchor='mm', stroke_width=4, stroke_fill=(255, 252, 245))
    if label: d.text((ox + w / 2, oy + h + 52), label, font=font(FB, 50), fill=INK, anchor='mm')
    if cable:  # unplugged cable hanging off the left
        cy_ = oy + h / 2; d.line((0, cy_ + 40, 60, cy_ + 10, 90, cy_), fill=INK + (255,), width=8, joint='curve')
        d.rounded_rectangle((84, cy_ - 16, 112, cy_ + 16), 5, fill=INK + (255,))
    paste(c, lay, x - 60, y, 'c', alpha=alpha)
def popin(t, t0, d=0.5): return spring((t - t0) / d) if t > t0 else 0

@shot(0, 4.5)
def s_socket(t, u):
    im, T = cover('s1_socket', 1.18 - 0.14 * eout(t / 0.5) + 0.05 * ease(u), .5, .42)
    blink = 1.0 if t < 0.3 else (0.35 + 0.65 * (math.sin(t * 7) > 0))
    k = popin(t, 0.08, .3)
    if k > 0: battery(im, 560, 1010, 280, 125, 0.05, alpha=clamp(k), fill_a=blink)
    return im
@shot(4.5, 9.3, panx=(40, -30))
def s_body(t, u):
    c = waves((190, 211, 230), (206, 224, 240), t); drift(c, t, 16, 4)
    ch = cut('min_full34', h=1780); shadow_paste(c, ch, 330, 1990 - ch.height / 2 + 40 * (1 - eout((t - 4.5) / 0.4)), 'c')
    k = popin(t, 4.9)
    lvl = lerp(0.62, 0.12, ease((t - 5.76) / 1.6))
    if k > 0:
        gk = 0.6 + 0.4 * k; battery(c, 700, 860, 470 * gk, 210 * gk, lvl, 'แบตในตัวเรา', alpha=clamp(k), pct=False)
        if t > 7.4:
            L, d = ov(); d.text((640, 600), '?', font=font(FB, max(8, int(230 * spring((t - 7.4) * 1.5)))), fill=RED + (255,), anchor='mm'); c.alpha_composite(L)
    return c
@shot(9.3, 13.54, tr='whip')
def s_sofa(t, u):
    im, T = cover('s3_sofa_phone', 1.04 + 0.06 * ease(u), .5, .6)
    L, d = ov(); px, py = 540, 860
    for i, t0 in enumerate([10.6, 11.4, 12.4]):
        k = popin(t, t0, .45)
        if k <= 0: continue
        x = px + (-170 if i % 2 else 150); y = py - 180 - i * 120 - (t - t0) * 40
        a = int(240 * clamp(k) * clamp(1 - (t - t0 - 0.8) / 0.6))
        if a <= 0: continue
        w = 190 * k; d.rounded_rectangle((x - w / 2, y - 42 * k, x + w / 2, y + 42 * k), 30, fill=CRM2 + (a,), outline=INK + (a,), width=4)
        for j in range(3): d.ellipse((x - 40 + j * 40 - 9, y - 9, x - 40 + j * 40 + 9, y + 9), fill=INK + (a,))
    im.alpha_composite(L); return im
@shot(13.54, 17.8, zp=-0.07, cy=380)
def s_sleep(t, u):
    c = flat((201, 195, 222)); clouds(c, t, 620, (226, 222, 240), 170, 14); L_, d_ = ov()
    for i_ in range(26):
        rr_ = np.random.default_rng(i_ + 5); x_, y_ = rr_.uniform(40, 1040), rr_.uniform(80, 760); s_ = rr_.uniform(5, 11) * (0.7 + 0.3 * (int(t * 3 + i_) % 2))
        star(d_, x_, y_, s_, (255, 250, 235, 200))
    mb_ = 12 * math.sin(t * 1.6); d_.ellipse((800, 560 + mb_, 960, 720 + mb_), fill=(255, 244, 214, 255)); d_.ellipse((760, 530 + mb_, 920, 690 + mb_), fill=(201, 195, 222, 255)); c.alpha_composite(L_)
    ch = cut('s4_sofa_sleep', w=1250); shadow_paste(c, ch, 520, 2080 - ch.height / 2 + 30 * (1 - eout((t - 13.54) / 0.4)), 'c')
    for i, (lab, lv, t0, x) in enumerate([('กาย', .22, 13.7, 330), ('ใจ', .1, 14.48, 730)]):
        k = popin(t, t0)
        if k > 0:
            gk = 0.6 + 0.4 * k; battery(c, x, 1240, 333 * gk, 150 * gk, lv * (1 - 0.3 * ease((t - 16) / 1.5)), None, alpha=clamp(k), pct=False)
            L_, d_ = ov(); a_ = int(255 * clamp(k)); d_.rounded_rectangle((x - 60 - 70, 1025, x - 60 + 70, 1095), 30, fill=(255, 248, 234, a_)); d_.text((x - 60, 1060), lab, font=font(FB, 52), fill=INK + (a_,), anchor='mm'); c.alpha_composite(L_)
    return c
def thought(c, t, t0, x, y, r, col):
    k = popin(t, t0, .4)
    if k <= 0: return
    L, d = ov(); rr = r * k; yy = y - 10 * math.sin(t * 2 + x)
    d.ellipse((x - rr, yy - rr, x + rr, yy + rr), fill=(255, 255, 255, 235), outline=col + (255,), width=6)
    cx_, cy_, a_ = x, yy, rr * 0.45
    d.line((cx_ - a_, cy_, cx_ + a_, cy_), fill=col + (255,), width=8)
    if col == GRN: d.line((cx_, cy_ - a_, cx_, cy_ + a_), fill=col + (255,), width=8)
    c.alpha_composite(L)
@shot(17.8, 24.74)
def s_head(t, u):
    im, T = cover('s5_temples', 1.02 + 0.06 * ease(u), .5, .45)
    for (x, y, r, col, t0) in [(120, 330, 52, GRN, 18.3), (960, 360, 44, RED, 18.7), (150, 560, 34, GRN, 19.2), (950, 580, 52, RED, 19.6), (110, 780, 30, GRN, 20.0), (975, 800, 36, RED, 20.4)]:
        thought(im, t, t0, x, y, r, col)
    k = popin(t, 21.0, .6)
    if k > 0:
        L, d = ov(); x0, y0, w, h = 110, 1000, 720, 74
        a = int(255 * clamp(k))
        d.rounded_rectangle((x0 - 20, y0 - 80, x0 + w + 20, y0 + h + 30), 28, fill=(255, 252, 245, int(a * .95)), outline=INK + (a,), width=6)
        d.text((x0, y0 - 40), 'พื้นที่ในหัว', font=font(FB, 44), fill=INK + (a,), anchor='lm')
        lv = lerp(0.55, 1.0, ease((t - 21.3) / 1.4)); col = RED if lv > .9 else (236, 170, 60)
        d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 20, fill=(230, 226, 218, a))
        d.rounded_rectangle((x0, y0, x0 + w * lv, y0 + h), 20, fill=col + (a,))
        if t > 22.48:
            q = spring((t - 22.48) * 1.5); d.text((x0 + w, y0 - 40), 'เต็ม', font=font(FB, max(8, int(48 * q))), fill=RED + (a,), anchor='rm')
        im.alpha_composite(L)
    return im
@shot(24.74, 29.16)
def s_walk(t, u):
    im, _ = cover('s6_walk', 1.04 + 0.08 * ease(u), lerp(.45, .55, ease(u)), .5); return im
_RB = {}
def research_bg():
    if 'r' not in _RB:
        c = paperbg((238, 236, 232), 23); b_, _ = cover('s6_walk', 1.0); b_ = b_.filter(ImageFilter.GaussianBlur(30)); b_.putalpha(30); c.alpha_composite(b_); _RB['r'] = c
    return _RB['r'].copy()
_AV = {}
def avatar(c, n, box, x, y, a, D=170):
    im = AN(n).crop(box).resize((D, D), Image.LANCZOS)
    if 'm' not in _AV:
        m = Image.new('L', (D * 4, D * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, D * 4 - 1, D * 4 - 1), fill=255); _AV['m'] = m.resize((D, D), Image.LANCZOS)
    im.putalpha(_AV['m']); ring = Image.new('RGBA', (D + 16, D + 16), (0, 0, 0, 0)); ImageDraw.Draw(ring).ellipse((0, 0, D + 15, D + 15), fill=(255, 252, 245, 255), outline=INK + (255,), width=5)
    ring.alpha_composite(im, (8, 8)); paste(c, ring, x, y, 'c', alpha=a, s=0.5 + 0.5 * a if a < 1 else 1.0)
RA, RB = M2A(23.8), M2A(26.0)
@shot(29.16, RA, tr='whip', zp=0.05)
def s_resA(t, u):
    tc = TN[0]; c = gridpaper((246, 205, 178), (238, 184, 152), t); drift(c, t, 14, 6); L, d = ov()
    for j, (txt, sz, y, t0) in enumerate([('งานวิจัย', 170, 640, 21.0), ('ด้านการทำงาน', 96, 830, 21.9), ('พบว่า', 120, 1010, 22.6)]):
        k = pop(tc, t0, .35)
        if k > 0: d.text((540, y + 40 * (1 - k)), txt, font=font(FB, max(8, int(sz * (0.7 + 0.3 * k)))), fill=INK + (int(255 * clamp(k * 2)),), anchor='mm')
    k = pop(tc, 21.4, .4)
    if k > 0:
        w_ = 560 * k; d.rounded_rectangle((540 - w_ / 2, 400, 540 + w_ / 2, 480), 22, fill=(196, 98, 45, 255))
        if k > .6: d.text((540, 440), 'Sonnentag & Fritz, 2007', font=font(FB, 42), fill=(255, 248, 234, 255), anchor='mm')
    c.alpha_composite(L); return c
def cloud(d, cx, cy, w, h, col):
    for (ox, oy, rr) in [(-.32, .1, .34), (-.1, -.18, .4), (.18, -.12, .36), (.34, .12, .3), (0, .18, .42)]:
        d.ellipse((cx + ox * w - rr * w, cy + oy * h - rr * h * 1.2, cx + ox * w + rr * w, cy + oy * h + rr * h * 1.2), fill=col)
@shot(RA, RB, zp=0.04)
def s_resB(t, u):
    tc = TN[0]; c = rain((186, 198, 212), (204, 214, 226), t)
    ch = cut('s3_sofa_phone', h=1950); shadow_paste(c, ch, 400, 420 + ch.height / 2 + 40 * (1 - eout((tc - 23.8) / 0.3)), 'c')
    lv = lerp(0.6, 0.15, ease((tc - 24.1) / 1.2)); battery(c, 740, 1080, 380, 170, lv, None, pct=False)
    k = pop(tc, 25.25, .35)
    if k > 0:
        L, d = ov(); cloud(d, 500, 370, 520 * k, 200 * k, (120, 118, 124, 240))
        if k > .5: d.text((500, 370), 'เหนื่อยกว่า', font=font(FB, int(96 * k)), fill=(255, 250, 240, 255), anchor='mm')
        c.alpha_composite(L)
    return c
@shot(RB, 39.14, tr='whip', zp=0.04)
def s_resC(t, u):
    tc = TN[0]; c = flat((236, 214, 160)); clouds(c, t, 380, (246, 232, 196), 200, 22, 8); drift(c, t, 14, 71, (255, 250, 235))
    ch = cut('s_bed_calm', h=1950); shadow_paste(c, ch, 400, 420 + ch.height / 2 + 40 * (1 - eout((tc - 26.0) / 0.3)), 'c')
    lv = lerp(0.3, 0.9, ease((tc - 26.2) / 1.3)); battery(c, 740, 1080, 380, 170, lv, None, pct=False)
    k = pop(tc, 26.6, .35)
    if k > 0:
        L, d = ov(); w_ = 640 * k; w_ = 600 * k; d.rounded_rectangle((480 - w_ / 2, 300, 480 + w_ / 2, 430), 40, fill=(98, 160, 92, 245))
        if k > .5: d.text((480, 365), 'เหนื่อยน้อยกว่า', font=font(FB, int(86 * k)), fill=(255, 250, 240, 255), anchor='mm')
        c.alpha_composite(L)
    return c
@shot(39.14, 44.02, zp=0.06, cy=390)
def s_tired(t, u):
    c = flat((175, 192, 207)); drift(c, t, 22, 8, (235, 240, 246), 60, 130, 4, 10, (25, 60)); L_, d_ = ov(); R_ = 470 + 26 * math.sin(t * 1.4)
    d_.ellipse((540 - R_, 820 - R_, 540 + R_, 820 + R_), fill=(236, 230, 218, 255)); c.alpha_composite(L_)
    ch = cut('face_tired', w=1600); shadow_paste(c, ch, 540, 1950 - ch.height / 2 + 25 * (1 - eout((t - 39.14) / 0.4)), 'c', a=50)
    k = popin(t, 41.0)
    if k > 0: gk = 0.6 + 0.4 * k; battery(c, 600, 1400, 470 * gk, 210 * gk, 0.12, alpha=clamp(k), cable=True, pct=False)
    return c
@shot(44.02, 46.705, flash=True, zp=0)
def s_sea(t, u):
    im, _ = cover('s8_sea', 1.12 - 0.08 * ease(u), .5, lerp(.6, .5, ease(u))); return im
F_ = 1121 / 816
NBR = [round((406 + 20.6 * k) * F_) for k in (3, 6, 9, 12)]
def nbimg_mj():
    if 'mj' not in _NB: _NB['mj'] = Image.open('a/nb_mj_clean.png').convert('RGBA').resize((1121, 2000), Image.LANCZOS)
    return _NB['mj'].copy()
TIP = []
def wl2(c, text, size, x, base, k, col, right):
    wline(c, text, size, x, base, k, col, right)
    if 0 < k < 1.25:
        im, by = _HI[('L', text, size, col, x)]; TIP.append((x + 6 + (im.width - 16) * clamp(k), base - 10, k))
def pencil(c, x, y, a):
    L = Image.new('RGBA', c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    ang = math.radians(-58); ux, uy = math.cos(ang), math.sin(ang); px, py = -uy, ux
    def P(s, o): return (x + ux * s + px * o, y + uy * s + py * o)
    A_ = int(255 * a)
    d.polygon([P(4, 0), P(40, -13), P(40, 13)], fill=(240, 215, 180, A_)); d.polygon([P(0, 0), P(14, -5), P(14, 5)], fill=(50, 44, 44, A_))
    d.polygon([P(40, -13), P(300, -13), P(300, 13), P(40, 13)], fill=(205, 110, 60, A_)); d.line([P(40, 0), P(300, 0)], fill=(185, 92, 48, A_), width=4)
    d.polygon([P(300, -13), P(336, -13), P(336, 13), P(300, 13)], fill=(225, 150, 160, A_))
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); sh.paste((60, 40, 30, 70), (14, 18), L.getchannel('A').point(lambda v: v // 3)); c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6))); c.alpha_composite(L)
def nbdraw(t):
    c = nbimg_mj(); g = (58, 44, 40); L_, R = 300, 596; TIP.clear()
    wl2(c, 'เติมแบต', 56, L_, NBR[0], (t - 47.3) / 0.7, (60, 120, 70), 570)
    wl2(c, 'ค้างในหัว', 56, R, NBR[0], (t - 55.96) / 0.7, (180, 70, 50), 860)
    for i, (s_, t0) in enumerate([('นอนเต็มอิ่ม', 51.32), ('เดินเล่นตอนเย็น', 52.29), ('คุยกับเพื่อนสนิท', 54.0)]):
        wl2(c, s_, 38, L_, NBR[1 + i] + 5, (t - t0) / 0.9, g, 570)
    for i, (s_, t0) in enumerate([('คำพูดเมื่อเช้า', 60.88), ('ที่ยังวนในหัว', 63.16)]):
        wl2(c, s_, 38, R, NBR[1 + i] + 5, (t - t0) / 0.9, g, 860)
    d = ImageDraw.Draw(c)
    top = NBR[0] - 70; bot = NBR[3] + 20
    d.line((582, top, 582, top + (bot - top) * eout((t - 46.7) / 0.8)), fill=(120, 100, 90, 255), width=3)
    for i, t0 in enumerate([66.88, 67.5]):
        if t > t0:
            q = eout((t - t0) / .45); y = NBR[1 + i] - 20
            d.line((R - 6, y, R - 6 + 250 * q, y - 4), fill=(214, 72, 44, 255), width=8)
            if t - t0 < 0.6: TIP.append((R - 6 + 250 * q, y - 4, (t - t0) / 0.45))
    if TIP:
        x_, y_, k_ = TIP[-1]; pencil(c, x_, y_, clamp(min(k_ * 6, (1.25 - k_) * 4)))
    return c
NBK = [(33.9, 1.26, .50), (36.9, 1.36, .47), (37.7, 1.50, .40), (41.0, 1.52, .40), (41.28, 1.36, .55), (48.2, 1.44, .56), (49.0, 1.24, .53), (50.9, 1.27, .53)]
def nbcam(tc):
    for (a0, z0, x0), (a1, z1, x1) in zip(NBK, NBK[1:]):
        if tc <= a1:
            k = ease((tc - a0) / (a1 - a0)); return lerp(z0, z1, k), lerp(x0, x1, k)
    return NBK[-1][1], NBK[-1][2]
@shot(46.705, 68.74, nopunch=True)
def s_nb(t, u):
    tc = TN[0]; z, xc = nbcam(tc)
    if 41.2 <= tc < 42.95:
        c = flat((206, 104, 70)); drift(c, t, 16, 81, (250, 200, 170)); L, d = ov()
        k1 = pop(tc, 41.25, .3); k2 = pop(tc, 41.9, .35)
        if k1 > 0: d.text((480, 640 + 30 * (1 - k1)), 'อีกฝั่ง', font=font(FB, max(8, int(150 * (0.7 + 0.3 * k1)))), fill=(255, 246, 232, int(255 * clamp(k1 * 2))), anchor='mm')
        if k2 > 0:
            cloud(d, 480, 900, 600 * k2, 260 * k2, (120, 118, 124, 245))
            if k2 > .5: d.text((480, 900), 'ค้างในหัว', font=font(FB, int(108 * k2)), fill=(255, 250, 240, 255), anchor='mm')
        c.alpha_composite(L); return c
    out = nbtop(nbdraw(t), z, NBR[0] - 80, 480, xc)
    if 41.0 < tc < 41.28:
        k = math.sin(math.pi * (tc - 41.0) / 0.28); n = int(2 + 60 * k) | 1
        out = Image.fromarray(cv2.blur(np.asarray(out), (n, 1)))
    return out
def bubbles_soft(c, t, t0):
    L, d = ov(); r = np.random.default_rng(3)
    for i in range(10):
        dt = t - t0 - i * .2
        if dt < 0: continue
        x = r.uniform(120, 960); x = x if not 380 < x < 700 else (x - 260 if x < 540 else x + 260); y = 900 - dt * r.uniform(60, 120); rr = r.uniform(14, 26)
        a = int(120 * clamp(dt * 2) * clamp(3 - dt))
        if a > 0: d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 250, 235, a))
    c.alpha_composite(L)
@shot(68.74, 72.36, flash=True, zp=0)
def s_calm(t, u):
    im, _ = cover('s_bed_calm', 1.10 - 0.08 * ease(u), .5, .45)
    bubbles_soft(im, t, 69.0); return im
@shot(72.36, 75.86)
def s_full(t, u):
    c = sunburst((242, 201, 76), (246, 215, 118), t, cy=520, spin=10 + 40 * ease((TN[0] - 54.9) / 1.0)); drift(c, t, 16, 11, (255, 248, 225))
    ch = cut('min_stand_smile', h=1720); shadow_paste(c, ch, 430, 2010 - ch.height / 2 + 30 * (1 - eout((t - 72.36) / 0.4)), 'c')
    k = popin(t, 72.5)
    if k > 0:
        lv_ = lerp(0.15, 1.0, ease((t - 72.8) / 1.3)); pp = t - 74.1; sc_ = 1 + (0.14 * math.sin(math.pi * clamp(pp / 0.45)) if pp > 0 else 0)
        battery(c, 590, 1080 - 100 * (sc_ - 1), 520 * sc_, 230 * sc_, lv_, alpha=clamp(k), pct=lv_ >= 0.995)
    q = TN[0] - 54.94
    if 0 < q < 0.8:
        L, d = ov()
        for j in range(8):
            ang = j * math.pi / 4 + .2; rr = 120 + 170 * eout(q / 0.6)
            star(d, 530 + math.cos(ang) * rr * 1.5, 1060 + math.sin(ang) * rr * .8, 26 * (1 - q / 0.8), (245, 175, 50, int(255 * (1 - q / 0.8))))
        c.alpha_composite(L)
    confetti(c, TN[0], 54.94)
    e_ = ease((TN[0] - 54.5) / 0.6)
    return zoomc(c, 1 + 0.05 * e_, 20 * e_, 40 * e_)
@shot(75.86, 80.04, flash=True, zp=0)
def s_close(t, u):
    im, _ = cover('end2', 1.0 + 0.05 * ease(u)); dt_ = t - 75.86
    rot = -5 * math.exp(-dt_ * 4.5) * math.cos(dt_ * 10); yo = -140 * (1 - eout(dt_ / 0.4)) + 18 * math.exp(-dt_ * 6) * math.sin(dt_ * 16) * (dt_ > .4)
    M = cv2.getRotationMatrix2D((540, 960), rot, 1.0); M[1, 2] += yo
    im = Image.fromarray(cv2.warpAffine(np.asarray(im), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101))
    im = zoomc(im, 1.0 + 0.12 * math.exp(-dt_ * 3)); dust(im, t, 7, 24)
    write(im, 'แบตใจเหลือน้อยเมื่อไร', 76, 530, 820, (t - 75.95) / 1.5, (35, 40, 80), 'c', fp=FBD)
    write(im, 'พักชาร์จได้เสมอ', 96, 545, 990, (t - 77.72) / 1.2, (35, 40, 80), 'c', fp=FBD)
    if t > 79.0:
        L, d = ov(); q = eout((t - 79.0) / 0.6); pts = []
        for j in range(int(40 * q) + 2):
            xx = 330 + j * 11; pts.append((xx, 1068 + 4 * math.sin(j * .7)))
        if len(pts) > 1: d.line(pts, fill=(245, 175, 50, 235), width=11, joint='curve')
        im.alpha_composite(L)
    return im
def nbimg():
    if 'nb2' not in _NB:
        w, h = 1121, 2000; c = Image.new('RGBA', (w, h), (196, 205, 218, 255)); d = ImageDraw.Draw(c, 'RGBA'); r = np.random.default_rng(31)
        for y in range(0, h, 6): d.line((0, y, w, y + r.integers(-3, 4)), fill=(150, 165, 185, int(r.integers(8, 30))), width=int(r.integers(1, 4)))
        d.rounded_rectangle((128, 236, 1018, 1836), 14, fill=(90, 100, 120, 60))
        d.rounded_rectangle((110, 214, 1000, 1810), 14, fill=(251, 248, 240, 255))
        ys = sorted(set([y for y in range(LN[0] - 52 * 8, LN[0], 52)] + LN + [y for y in range(LN[-1] + 53, 1780, 53)]))
        for y in ys:
            if 300 < y < 1790: d.line((150, y, 975, y), fill=(160, 182, 205, 255), width=3)
        d.line((215, 230, 215, 1795), fill=(205, 110, 85, 200), width=3)
        for y in range(260, 1790, 62): d.ellipse((92, y, 128, y + 22), outline=(80, 80, 95, 255), width=5)
        for _ in range(2500):
            x, y = r.integers(110, 1000), r.integers(214, 1810); d.point((x, y), fill=(190, 175, 150, 45))
        # pencil
        d.polygon([(1040, 700), (1070, 700), (1070, 1300), (1055, 1350), (1040, 1300)], fill=(205, 110, 60, 255))
        d.polygon([(1040, 1300), (1070, 1300), (1055, 1350)], fill=(240, 215, 180, 255)); d.polygon([(1050, 1335), (1060, 1335), (1055, 1350)], fill=(60, 50, 50, 255))
        _NB['nb2'] = c.filter(ImageFilter.GaussianBlur(0.6))
    return _NB['nb2'].copy()
LOGO0 = 80.04
def dust(c, t, seed=21, n=46):
    d = ImageDraw.Draw(c, 'RGBA'); r = np.random.default_rng(seed)
    for i in range(n):
        x0, y0 = r.uniform(0, W), r.uniform(0, H); sp = r.uniform(12, 40); ph = r.uniform(0, 6.3); sz = r.uniform(2, 6)
        y = (y0 - sp * t) % H; x = x0 + 14 * math.sin(t * 0.7 + ph)
        a = int(150 + 100 * math.sin(t * 3 + ph)); col = (255, 196, 120, max(0, a)) if i % 3 else (255, 244, 220, max(0, a))
        d.ellipse((x - sz, y - sz, x + sz, y + sz), fill=col)
def star(d, x, y, r, col):
    d.polygon([(x, y - r), (x + r * .28, y - r * .28), (x + r, y), (x + r * .28, y + r * .28), (x, y + r), (x - r * .28, y + r * .28), (x - r, y), (x - r * .28, y - r * .28)], fill=col)
@shot(80.04, END + 30)
def s_logo(t, u):
    T0 = 80.10; dt = t - T0
    im, _ = cover('end4bg', 1.02 + 0.06 * ease(u)); dust(im, t)
    lay = A('note_c').copy(); ld = ImageDraw.Draw(lay, 'RGBA')
    if t > 80.5:
        if 'lgd' not in _A:
            lg = A('logo'); k = 540 / lg.width; l2 = lg.resize((540, round(lg.height * k)), Image.LANCZOS)
            dk = Image.new('RGBA', l2.size, (27, 22, 48, 255)); dk.putalpha(l2.getchannel('A')); _A['lgd'] = dk
        q = t - 80.5
        paste(lay, _A['lgd'], 412, 192, 'c', rot=5, alpha=clamp(q * 4), s=0.6 + 0.4 * spring(q * 1.4))
        if q < 1.1:
            for i in range(12):
                ang = i * math.pi / 6 + .3; rr = 170 + 210 * eout(q / 0.8)
                star(ld, 412 + math.cos(ang) * rr * 1.2, 192 + math.sin(ang) * rr * .6, 30 * (1 - q / 1.1), (232, 104, 28, int(255 * (1 - q / 1.1))))
    if t > 81.6:
        for i, (sx_, sy_) in enumerate([(120, 150), (700, 140), (90, 300), (730, 300)]):
            tw = 0.5 + 0.5 * math.sin(t * 4 + i * 1.7); star(ld, sx_, sy_, 10 + 10 * tw, (232, 104, 28, int(140 + 110 * tw)))
    write(lay, 'ทุกความตั้งใจ', 80, 399, 405, (t - 81.4) / 1.3, (47, 35, 123), 'c', rot=5, fp=FBD)
    write(lay, 'คือเส้นทางของคุณ', 80, 410, 530, (t - 82.88) / 1.4, (47, 35, 123), 'c', rot=5, fp=FBD)
    if t > 84.35:
        q = eout((t - 84.35) / 0.6); pts = []
        for j in range(int(40 * q) + 2):
            xx = 150 + j * 11; pts.append((xx, 612 - (xx - 150) * 0.088 + 5 * math.sin(j * .7)))
        if len(pts) > 1: ld.line(pts, fill=(245, 175, 50, 235), width=11, joint='curve')
    # light sweep
    if 84.6 < t < 85.9:
        q = (t - 84.6) / 1.3; sw = Image.new('RGBA', lay.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sw)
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
    fi = fi - (fi % 2); tn = fi / FPS; t = M2A(inv(tn)); TN[0] = tn
    for i, (t0, t1, fn, o) in enumerate(SH):
        if t0 <= t < t1: break
    u = (t - t0) / (t1 - t0)
    c = fn(t, u).convert('RGBA'); c.putalpha(255)
    o = SH[i][3]; zpv = o.get('zp', 0.035)
    zf = 1 + zpv * ease(u) if zpv >= 0 else 1 - zpv * (1 - ease(u))
    ox = lerp(*o['panx'], ease(u)) if 'panx' in o else 0.0
    for (s0, sd, sa) in SHAKE:
        if 0 <= tn - s0 < sd:
            e = math.exp(-(tn - s0) * 7); ox += sa * e * math.sin((tn - s0) * 70); zf = max(zf, 1.02)
    oy = 0.0
    for (s0, sd, sa) in SHAKE:
        if 0 <= tn - s0 < sd: oy += sa * math.exp(-(tn - s0) * 7) * math.cos((tn - s0) * 55)
    if zf != 1 or ox or oy: c = zoomc(c, max(zf, 1.0 + abs(ox) * 2 / W + 0.001), ox, oy)
    # transition on cut
    dt = t - t0
    if i > 0 and o.get('tr') == 'whip' and tn - A2M(t0) < 0.2:
        k = 1 - eout((tn - A2M(t0)) / 0.2); sh_ = int(220 * k)
        c = zoomc(c, 1.0 + 0.45 * k, 0, 0); arr = np.roll(np.asarray(c), -sh_, axis=1); n = int(3 + 70 * k) | 1
        c = Image.fromarray(cv2.blur(arr, (n, 1)))
    elif i + 1 < len(SH) and SH[i + 1][3].get('tr') == 'whip' and A2M(SH[i][1]) - tn < 0.1:
        k = 1 - (A2M(SH[i][1]) - tn) / 0.1; arr = np.roll(np.asarray(c), int(120 * k), axis=1); n = int(3 + 50 * k) | 1
        c = Image.fromarray(cv2.blur(arr, (n, 1)))
    if i > 0 and dt < 0.3 and not o.get('nopunch') and o.get('tr') != 'whip':
        z = 1 + 0.06 * (1 - eout(dt / 0.22)); cw, ch = W / z, H / z
        c = c.crop(((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2)).resize((W, H), Image.BILINEAR)
    if t < 75.86:
        if 'lgs' not in _A:
            lg = A('logo'); s = 300 / lg.width
            l2 = lg.resize((round(lg.width * s), round(lg.height * s)), Image.LANCZOS)
            def mk(fg, glow, k):
                f_ = Image.new('RGBA', l2.size, fg + (255,)); f_.putalpha(l2.getchannel('A'))
                sh = Image.new('RGBA', (l2.width + 60, l2.height + 60), (0, 0, 0, 0)); sh.paste(glow + (255,), (30, 30), f_)
                sh = sh.filter(ImageFilter.GaussianBlur(7)); sh.putalpha(sh.getchannel('A').point(lambda v: min(255, int(v * k))))
                out = Image.new('RGBA', sh.size, (0, 0, 0, 0)); out.alpha_composite(sh); out.alpha_composite(sh); out.alpha_composite(f_, (30, 30)); return out
            _A['lgs'] = mk((40, 32, 58), (255, 250, 240), 1.3); _A['lgl'] = mk((255, 248, 234), (30, 22, 30), 1.1)
        lx, ly = W - 44 - 150, 196
        reg = np.asarray(c.crop((lx - 150, ly - 30, lx + 150, ly + 30)).convert('L')).mean()
        paste(c, _A['lgs'] if reg > 125 else _A['lgl'], lx, ly, 'c', alpha=0.95)
    caption(c, tn, CAPY(t))
    c = paper_boil(c, fi).convert('RGBA')
    out = fx.look(c.convert('RGB'), tn, fi, warm=WARM if t < 75.86 else 0.3, leak=1.0 if t < 75.86 else 0.35)
    if i > 0 and o.get('flash') and tn - A2M(t0) < 2 / FPS:
        out = Image.blend(out, Image.new('RGB', (W, H), (255, 246, 228)), 0.25 * (1 - (tn - A2M(t0)) * FPS / 2))
    return out

if __name__ == '__main__':
    os.makedirs('fr', exist_ok=True)
    f0, f1 = int(sys.argv[1]), int(sys.argv[2])
    import shutil
    for fi in range(f0 - f0 % 2, f1, 2):
        frame(fi).save(f'fr/{fi:05d}.jpg', quality=92)
        if fi + 1 < 1582: shutil.copyfile(f'fr/{fi:05d}.jpg', f'fr/{fi + 1:05d}.jpg')

