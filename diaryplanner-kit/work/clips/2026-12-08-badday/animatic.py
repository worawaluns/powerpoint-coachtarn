# ROUGH timing animatic only (placeholder colour frames + real subtitle cards + final mix). Not the clip.
# out: animatic-ROUGH.mp4 (540x960, 12 fps)
import json, subprocess, os
from PIL import Image, ImageDraw, ImageFont
W, H, FPS, SC = 540, 960, 12, 0.5
SH = json.load(open('shot-list.json')); END = SH['end']
TL = json.load(open('tl.json'))['lines']; WD = {w['i']: w for w in json.load(open('words.json'))}
F = ImageFont.truetype('/home/user/powerpoint-coachtarn/diaryplanner-kit/fonts/LINESeedSansTH_Bd.ttf', 22)
COL = ['#2c3e5a', '#3b4a63', '#26324a', '#7d9cb8', '#1f2b44', '#4a5670', '#3c5a78', '#e9dcc0', '#c8754a', '#8a9a84', '#5a4a3a', '#d9a066', '#2a3550', '#f3d38a', '#f6eedd', '#f2d77a']
cache = {}
def img(p):
    if p not in cache:
        im = Image.open(p).convert('RGBA'); cache[p] = im.resize((int(im.width * SC), int(im.height * SC)))
    return cache[p]
os.makedirs('anim_fr', exist_ok=True)
n = int(END * FPS)
for f in range(n):
    t = f / FPS
    sc = [s for s in SH['scenes'] if s['t0'] <= t < s['t1']] or [SH['scenes'][-1]]
    s = sc[0]; k = SH['scenes'].index(s)
    fr = Image.new('RGBA', (W, H), COL[k % len(COL)]); d = ImageDraw.Draw(fr)
    d.text((20, 60), f"{s['id']}  {s['t0']:.1f}-{s['t1']:.1f}s  [{s['src']}]", font=F, fill='white', stroke_width=2, stroke_fill='black')
    y = 100; line = ''
    for wd in s['shot'].split(' '):
        if d.textlength(line + wd, font=F) > W - 40: d.text((20, y), line, font=F, fill='white', stroke_width=2, stroke_fill='black'); y += 30; line = ''
        line += wd + ' '
    d.text((20, y), line, font=F, fill='white', stroke_width=2, stroke_fill='black')
    d.text((20, H - 40), 'ROUGH ANIMATIC: placeholder frames, timing check only', font=F, fill='#ffd36a', stroke_width=2, stroke_fill='black')
    for L in TL:
        nxt = TL[L['i'] + 1]['start'] if L['i'] + 1 < len(TL) else L['end'] + 0.6
        if L['wt'][0] - 0.08 <= t < min(nxt - 0.1, L['end'] + 0.9):
            ws = WD[L['i']]; on = [j for j, x in enumerate(L['wt']) if x <= t + 0.02] or [0]
            r = ws['rowOf'][on[-1]] + 1
            box = img(f"cap2/l{L['i']}_box{r}.png"); x0 = (W - img(f"cap2/l{L['i']}_box.png").width) // 2; y0 = 590
            fr.alpha_composite(box, (x0, y0))
            for j in on: fr.alpha_composite(img(f"cap2/l{L['i']}_w{j}.png"), (x0, y0))
    fr.convert('RGB').save(f'anim_fr/{f:05d}.jpg', quality=80)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', 'anim_fr/%05d.jpg', '-i', 'snd/mix08.wav', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '26', '-c:a', 'aac', '-b:a', '160k', '-t', str(END), 'animatic-ROUGH.mp4'], check=True)
print('ok', n, 'frames')
