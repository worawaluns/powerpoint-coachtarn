# Jan-9-standard scene helpers for c6/render.py (exec'd after render.py definitions)
_SB = {}
def sunburst(col_a, col_b, t, n=18, cx=540, cy=760, spin=4.0):
    """full-bleed flat colour with hand-drawn style rays, rotating slowly (stepped on twos by frame())."""
    key = (col_a, col_b, n)
    if key not in _SB:
        big = Image.new('RGBA', (3400, 3400), col_a + (255,)); d = ImageDraw.Draw(big); R = 2600
        for i in range(n):
            a0 = 2 * math.pi * i / n; a1 = a0 + math.pi / n
            d.polygon([(1700, 1700), (1700 + R * math.cos(a0), 1700 + R * math.sin(a0)), (1700 + R * math.cos(a1), 1700 + R * math.sin(a1))], fill=col_b + (255,))
        _SB[key] = big
    big = _SB[key].rotate(spin * t, Image.BICUBIC)
    c = big.crop((1700 - cx, 1700 - cy, 1700 - cx + W, 1700 - cy + H))
    return grain(c)
_GR = {}
def grain(c, k=1.0):
    if 'g' not in _GR:
        r = np.random.default_rng(7); g = r.normal(0, 9, (H, W)).astype(np.float32)
        g = cv2.GaussianBlur(g, (0, 0), 0.8); blot = cv2.GaussianBlur(r.normal(0, 14, (H // 8, W // 8)).astype(np.float32), (0, 0), 3)
        _GR['g'] = g + cv2.resize(blot, (W, H))
    a = np.asarray(c.convert('RGB')).astype(np.float32) + _GR['g'][..., None] * k
    return Image.fromarray(np.clip(a, 0, 255).astype('uint8')).convert('RGBA')
def flat(col):
    return grain(Image.new('RGBA', (W, H), col + (255,)))
def cut(n, h=None, w=None):
    """animated character cut-out (RGBA) using the remapped mask."""
    im = anim.frame(n, TN[0], base=A(n), alpha=True) if n in anim.CFG else A(n)
    al = cv2.erode(np.asarray(im.getchannel('A')), np.ones((3, 3), np.uint8)).astype(np.float32); al = np.clip((al - 70) * 1.5, 0, 255).astype('uint8'); im.putalpha(Image.fromarray(al))
    if w: k = w / im.width
    else: k = h / im.height
    return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
def shadow_paste(c, im, x, y, anchor='c', off=(14, 18), a=70, blur=14, rot=0, s=1.0):
    sh = Image.new('RGBA', im.size, (60, 35, 20, 0)); sh.putalpha(im.getchannel('A').point(lambda v: v * a // 255))
    sh = sh.filter(ImageFilter.GaussianBlur(blur)); paste(c, sh, x + off[0], y + off[1], anchor, rot=rot, s=s); paste(c, im, x, y, anchor, rot=rot, s=s)
def pop(t, t0, d=0.35):
    return spring((t - t0) / d) if t > t0 else 0.0

def cut_pad(n, w, pad=140):
    im = anim.frame(n, TN[0], base=A(n), alpha=True)
    a = np.asarray(im).copy(); a[-60:, :, 3] = np.maximum(a[-60:, :, 3], (a[-60:, :, 3] > 20) * 255); a = np.concatenate([a, np.repeat(a[-1:], pad, 0)], 0)
    im = Image.fromarray(a); k = w / im.width
    return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
def drift(c, t, n=18, seed=3, col=(255, 250, 235), amin=90, amax=170, rmin=6, rmax=16, vy=(-60, -20), area=(0, 0, W, H)):
    """hand-drawn floating dots/circles that drift and wobble (bg motion)."""
    L = Image.new('RGBA', c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); r = np.random.default_rng(seed)
    x0_, y0_, x1_, y1_ = area
    for i in range(n):
        x = r.uniform(x0_, x1_); y = r.uniform(y0_, y1_); v = r.uniform(*vy); rr = r.uniform(rmin, rmax); ph = r.uniform(0, 6.3)
        yy = y0_ + (y - y0_ + v * t) % (y1_ - y0_); xx = x + 22 * math.sin(t * 0.8 + ph)
        a = int(r.uniform(amin, amax)); ring = i % 3 == 0
        if ring: d.ellipse((xx - rr, yy - rr, xx + rr, yy + rr), outline=col + (a,), width=4)
        else: d.ellipse((xx - rr, yy - rr, xx + rr, yy + rr), fill=col + (a,))
    c.alpha_composite(L)
def clouds(c, t, y, col=(255, 252, 245), a=150, sp=18, seed=1, n=3):
    L = Image.new('RGBA', c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); r = np.random.default_rng(seed)
    for i in range(n):
        w = r.uniform(220, 360); x = (r.uniform(0, W) + sp * t * (1 + i * .3)) % (W + 400) - 200; yy = y + r.uniform(-120, 120)
        for k in range(4):
            cx = x + (k - 1.5) * w * .28; cr = w * (.2 + .08 * (k % 2))
            d.ellipse((cx - cr, yy - cr * .8, cx + cr, yy + cr * .8), fill=col + (a,))
    c.alpha_composite(L.filter(ImageFilter.GaussianBlur(1.5)))
def confetti(c, t, t0, n=40, seed=9):
    if t < t0: return
    L = Image.new('RGBA', c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); r = np.random.default_rng(seed); dt = t - t0
    cols = [(214, 72, 44), (98, 160, 92), (60, 84, 130), (255, 250, 240), (236, 170, 60)]
    for i in range(n):
        x = r.uniform(60, 1020) + 40 * math.sin(dt * 2 + i); y = -40 + r.uniform(0, 300) + dt * r.uniform(220, 380); s = r.uniform(8, 16); ang = dt * r.uniform(2, 6)
        if y > H: continue
        if 720 < x < 1080 and 140 < y < 260: continue
        pts = [(x + s * math.cos(ang + q), y + s * .5 * math.sin(ang + q)) for q in (0, 1.6, 3.14, 4.7)]
        d.polygon(pts, fill=cols[i % 5] + (230,))
    c.alpha_composite(L)
def waves(col_a, col_b, t, n=9, amp=26, sp=60):
    """flowing horizontal hand-drawn wave bands (body scene)."""
    c = Image.new('RGBA', (W, H), col_a + (255,)); d = ImageDraw.Draw(c); bh = H / n
    for i in range(n):
        if i % 2: continue
        y0 = i * bh; ph = t * 1.4 + i * 0.9; pts = []
        for x in range(-20, W + 40, 20): pts.append((x, y0 + amp * math.sin(x / 140 + ph) ))
        for x in range(W + 40, -40, -20): pts.append((x, y0 + bh + amp * math.sin(x / 140 + ph + 0.6)))
        d.polygon(pts, fill=col_b + (255,))
    return grain(c)
def gridpaper(col_a, col_line, t, step=72, sp=(18, 12)):
    """graph paper that slides diagonally (research scene)."""
    c = Image.new('RGBA', (W, H), col_a + (255,)); d = ImageDraw.Draw(c); ox = (t * sp[0]) % step; oy = (t * sp[1]) % step
    for x in np.arange(-step + ox, W + step, step): d.line((x, 0, x, H), fill=col_line + (255,), width=3)
    for y in np.arange(-step + oy, H + step, step): d.line((0, y, W, y), fill=col_line + (255,), width=3)
    return grain(c)
_PT = []
def paper_tex():
    """3 paper-texture frames (fibres + speckles) cycled on twos = 'boiling' paper like the Jan 9 clip."""
    if not _PT:
        for s in range(3):
            r = np.random.default_rng(100 + s)
            fine = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.7) * 7
            mid = cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (H // 4, W // 4)).astype(np.float32), (0, 0), 1.2), (W, H)) * 6
            fib = np.zeros((H, W), np.float32)
            for _ in range(900):
                x, y = r.integers(0, W), r.integers(0, H); ang = r.uniform(0, math.pi); ln = r.integers(6, 22)
                cv2.line(fib, (int(x), int(y)), (int(x + ln * math.cos(ang)), int(y + ln * math.sin(ang))), float(r.choice([-1, 1]) * r.uniform(6, 14)), 1, cv2.LINE_AA)
            sp = np.zeros((H, W), np.float32); n = 5000
            ys, xs = r.integers(0, H, n), r.integers(0, W, n); sp[ys, xs] = r.choice([-1, 1], n) * r.uniform(10, 26, n)
            sp = cv2.GaussianBlur(sp, (0, 0), 0.6)
            _PT.append(fine + mid + fib + sp)
    return _PT
JIT = [(0, 0), (2, -1), (-1, 2)]
def paper_boil(img, fi):
    k = (fi // 2) % 3; dx, dy = JIT[k]
    M = np.float32([[1.006, 0, dx - W * 0.003], [0, 1.006, dy - H * 0.003]])
    a = cv2.warpAffine(np.asarray(img.convert('RGB')), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    a += paper_tex()[k][..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype('uint8'))
def rain(col_a, col_b, t, n=70, seed=12, sp=520):
    """slanted rain streaks sliding down (tired mood)."""
    c = Image.new('RGBA', (W, H), col_a + (255,)); d = ImageDraw.Draw(c); r = np.random.default_rng(seed)
    for i in range(n):
        x = r.uniform(-200, W + 200); y = (r.uniform(0, H) + sp * t * r.uniform(0.8, 1.2)) % (H + 200) - 100; L = r.uniform(60, 140)
        d.line((x + y * 0.25, y, x + (y + L) * 0.25, y + L), fill=col_b + (255,), width=int(r.uniform(3, 6)))
    return grain(c)
