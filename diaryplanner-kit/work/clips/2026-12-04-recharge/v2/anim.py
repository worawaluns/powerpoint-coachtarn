# 2.5D still-image animation: depth parallax + breathing + head sway + hair + blink + ambient (water/leaves)
import numpy as np, cv2, math
def _cl(x): return max(0.0, min(1.0, x))
def ease(x): x = _cl(x); return x * x * (3 - 2 * x)
def s2(t, T, ph=0.0): return (math.sin(2 * math.pi * t / T + ph) + 0.4 * math.sin(2 * math.pi * t / (T * 0.63) + 1.3 + ph)) / 1.4
from PIL import Image
CROP = 0.93
CFG = {
 's1_socket':      dict(neck=(421, 457), breath=(3.4, 14), head=(4.2, 2.6), hair=4.5, eyes=[(352, 300, 17, 12), (445, 296, 17, 12)], par=14),
 's3_sofa_phone':  dict(neck=(407, 393), breath=(3.0, 12), head=(3.6, 2.2), hair=3.8, eyes=[(367, 277, 15, 11), (454, 280, 15, 11)], par=16),
 's4_sofa_sleep':  dict(neck=None, breath=(4.4, 14), head=None, hair=3.0, eyes=[], par=10, band=(520, 1060), amp=1.2),
 's5_temples':     dict(neck=(400, 468), breath=(2.6, 12), head=(3.6, 2.2), hair=4.5, eyes=[], par=14),
 's6_walk':        dict(neck=(379, 373), breath=None, head=(1.1, 1.6), hair=5.0, eyes=[], par=36, walk=(1.1, 4), legs=4, leaves=2.0),
 's8_sea':         dict(neck=(376, 621), breath=(3.8, 10), head=(5.0, 1.6), hair=3.0, eyes=[], par=20, water=(820, 1110), sky=575),
 's_bed_calm':     dict(neck=(400, 422), breath=(4.6, 16), head=(5.5, 2.1), hair=3.0, eyes=[], par=14),
 'min_stand_smile':dict(neck=(409, 465), breath=(3.2, 12), head=(2.8, 2.8), hair=4.5, eyes=[(340, 280, 19, 15), (448, 280, 19, 15)], par=10, amp=1.6),
 'min_full34':     dict(neck=(390, 369), breath=(3.2, 10), head=(3.6, 2.0), hair=3.8, eyes=[], par=10, amp=1.5),
 'face_tired':     dict(neck=(172, 262), breath=(4.0, 3.2), head=(4.8, 1.4), hair=1.6, eyes=[], par=3),
}
_C = {}
def _load(n, base=None):
    if n in _C: return _C[n]
    im = base.convert('RGB') if base is not None else Image.open(f'a/{n}.webp').convert('RGB'); W0, H0 = im.size; H = int(Image.open(f'a/{n}.webp').size[1] * CROP) if base is None else H0
    rgb = np.asarray(im)[:H].astype(np.float32)
    dep = np.asarray(Image.open(f'an/{n}_depth.png'))[:H].astype(np.float32) / 255
    msk = np.asarray(Image.open(f'an/{n}_mask.png'))[:H].astype(np.float32) / 255
    mb = cv2.GaussianBlur(msk, (0, 0), 6); ms2 = cv2.GaussianBlur(msk, (0, 0), 2)
    lum = rgb.mean(2)
    hair = ((lum < 95) & (msk > .5)).astype(np.float32)
    cfg = CFG[n]
    if cfg.get('neck'):
        hair *= (np.arange(H)[:, None] < cfg['neck'][1] + 60)
    hair = cv2.GaussianBlur(hair, (0, 0), 9)
    ys, xs = np.mgrid[0:H, 0:W0].astype(np.float32)
    rows = np.where(msk.max(1) > .5)[0]; top, bot = (rows[0], rows[-1]) if len(rows) else (0, H)
    green = (((rgb[..., 1] > rgb[..., 0] + 8) & (rgb[..., 1] > 60) & (rgb[..., 1].astype(np.int16) - rgb[..., 2] > 10)) & (msk < .3)).astype(np.float32) if cfg.get('leaves') else None
    if green is not None: green = cv2.GaussianBlur(green, (0, 0), 5)
    _C[n] = dict(ms2=ms2, rgb=rgb, dep=dep, msk=msk, mb=mb, hair=hair, xs=xs, ys=ys, top=top, bot=bot, W=W0, H=H, green=green)
    return _C[n]
def frame(n, t, cam=(0.0, 0.0), base=None, alpha=False):
    """t seconds since shot start (any float). cam = extra camera parallax offset (-1..1)."""
    L = _load(n, base); cfg = CFG[n]; xs, ys = L['xs'], L['ys']; dx = np.zeros_like(xs); dy = np.zeros_like(ys)
    mb, dep = L['mb'], L['dep']
    # camera parallax: near pixels (high depth value) move more
    ox = cfg['par'] * (0.6 * math.sin(t * 0.45) + cam[0]); oy = cfg['par'] * 0.35 * (math.sin(t * 0.33 + 1) + cam[1])
    dx += ox * (dep - 0.5); dy += oy * (dep - 0.5)
    top, bot = L['top'], L['bot']; AM = cfg.get('amp', 1.0)
    ny = cfg['neck'][1] if cfg.get('neck') else (cfg['band'][0] if cfg.get('band') else top)
    # ---- acting beats (clip time): head angle (deg), upper-body drop (px, + = down), whole-body lift (px), head nod (px)
    hang, drop, lift, nod, sq = 0.0, 0.0, 0.0, 0.0, 0.0
    for (t0, d, kind, amt) in cfg.get('acts', []):
        k = (t - t0) / d
        if k < 0: continue
        if kind == 'sigh':
            if k > 1.6: continue
            up = math.sin(math.pi * min(k / .4, 1.0)) if k < .4 else 0.0
            dn = ease((k - .35) / .65) * (1 - ease((k - 1.0) / .6))
            drop += amt * (-9 * up + 16 * dn); hang += amt * -2.5 * dn; nod += amt * 6 * dn
        elif kind == 'droop':
            e = ease(k); drop += amt * 4 * e; hang += -amt * e; nod += amt * 3 * e
        elif kind == 'turn':
            e = ease(k / .35) * (1 - 0.4 * ease((k - 1.2) / 1.0)); hang += amt * e; drop += -8 * math.sin(math.pi * _cl(k / .7)) * (k < .7)
        elif kind == 'relax':
            e = ease(k) * (1 - ease((k - 2.5) / 0.6)); drop += 12 * amt * e; hang += 2 * amt * e
        elif kind == 'look':
            e = ease(k / .5) * (1 - ease((k - 1.0) / .3)); hang += amt * e; nod += 4 * e
        elif kind == 'shake':
            if k > 1: continue
            env = math.sin(math.pi * k); hang += amt * env * math.sin(2 * math.pi * 3 * t)
        elif kind == 'hop':
            if k > 1.6: continue
            if k < 1: lift += amt * 14 * math.sin(math.pi * k); sq += amt * 0.02 * math.sin(2 * math.pi * k)
            else: lift += -amt * 3 * math.sin(math.pi * (k - 1) / .6)
    if cfg.get('breath'):
        T, A = cfg['breath']; A *= AM; ph = 0.5 - 0.5 * (s2(t, T) * 0.85 + 0.15 * math.cos(2 * math.pi * t / T))
        if cfg.get('band'): y0, y1 = cfg['band']
        else: y0, y1 = cfg['neck'][1], cfg['neck'][1] + 0.45 * (bot - cfg['neck'][1])
        w = np.clip((y1 + 140 - ys) / 140, 0, 1) * np.clip((ys - (y0 - 260)) / 200, 0, 1) * mb
        dy += -A * ph * w
        if cfg.get('neck'):
            cx = cfg['neck'][0]; dx += (xs - cx) * 0.012 * ph * w * -1
    if drop or nod:
        mid = ny + 0.5 * (bot - ny)
        wu = np.clip((mid - ys) / max(1.0, mid - ny), 0, 1) * mb
        dy += -drop * AM * wu
        if nod: dy += -nod * AM * np.clip((ny + 30 - ys) / 90, 0, 1) * mb
    if lift or sq:
        dy += lift * AM * mb + sq * (ys - bot) * mb
    if cfg.get('head') and cfg.get('neck'):
        T, deg = cfg['head']; a = math.radians(deg * s2(t, T) + hang)
        nx, ny_ = cfg['neck']; w = np.clip((ny_ + 30 - ys) / 90, 0, 1) * mb
        rx, ry = xs - nx, ys - ny_
        dx += w * (rx * (math.cos(a) - 1) - ry * math.sin(a)); dy += w * (rx * math.sin(a) + ry * (math.cos(a) - 1))
    if cfg.get('walk'):
        T, A = cfg['walk']; b = abs(math.sin(math.pi * t / (T / 2)))
        fw = np.clip((bot - 40 - ys) / 300, 0, 1) * mb
        dy += -A * b * fw; dx += 3 * math.sin(2 * math.pi * t / T) * fw
        if cfg.get('legs'):
            hip = ny + 0.5 * (bot - ny); nx = cfg['neck'][0]
            wl = np.clip((ys - hip) / max(1.0, bot - hip), 0, 1) * L['ms2'] * (xs < nx + 150)
            side = np.tanh((xs - nx) / 12.0)
            dx += cfg['legs'] * math.sin(2 * math.pi * t / T) * side * wl
    if cfg.get('hair'):
        A = cfg['hair'] * AM; dx += A * np.sin(ys * 0.035 + t * 2.3) * L['hair']; dy += 0.5 * A * np.sin(xs * 0.03 + t * 1.7) * L['hair']
    if cfg.get('leaves') is not None and L['green'] is not None:
        A = cfg['leaves']; dx += A * np.sin(ys * 0.03 + t * 3.1 + xs * 0.01) * L['green']; dy += 0.6 * A * np.sin(xs * 0.05 + t * 2.4) * L['green']
    if cfg.get('water'):
        y0, y1 = cfg['water']; w = np.clip((ys - y0) / 40, 0, 1) * np.clip((y1 - ys) / 20, 0, 1) * (1 - mb)
        dx += 5 * np.sin(ys * 0.12 - t * 2.6) * w; dy += 2.5 * np.sin(xs * 0.05 + t * 1.9) * w
        sw = np.clip((cfg['sky'] - ys) / 60, 0, 1) * (1 - mb); dx += 8 * math.sin(t * 0.25) * sw * (1 - ys / cfg['sky'])
    lash = []
    for bt in cfg.get('blinks', []):
        k = ((t - bt) % 4.3) / 0.24
        if 0 <= k <= 1:
            c = math.sin(math.pi * k) ** 0.7
            for (ex, ey, ew, eh) in cfg['eyes']:
                top, bottom = ey - eh * 1.25, ey + eh * 0.75
                wx = np.clip(1 - np.abs(xs - ex) / (ew * 1.35), 0, 1) ** 0.6
                wy = np.clip((ys - (top - 6)) / 6, 0, 1) * np.clip((bottom + 2 - ys) / 4, 0, 1)
                dy -= c * (bottom - top) * 0.92 * wx * wy
                lash.append((ex, top + c * (bottom - top) * 0.92, ew, c))
    out = cv2.remap(L['rgb'], xs + dx, ys + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    for (ex, ly, ew, c) in lash:
        if c > 0.55: cv2.ellipse(out, (int(ex), int(ly - 3)), (int(ew * 0.95), 5), 0, 15, 165, (50, 34, 34), 2, cv2.LINE_AA)
    img = Image.fromarray(np.clip(out, 0, 255).astype('uint8')).convert('RGBA')
    if alpha:
        al = cv2.remap(L['msk'], xs + dx, ys + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        img.putalpha(Image.fromarray(np.clip(al * 255, 0, 255).astype('uint8')))
    return img
