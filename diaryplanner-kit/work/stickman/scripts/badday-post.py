# Diary Planner post step for the BadDay stickman clip (8 Dec 2026).
# Burns in the Dec 8 subtitle cards (cap2 PNGs: torn paper box that grows row by row + one PNG per word, timed to
# tl.json word times, same logic as the Dec 8 animatic) and swaps in the final mix. Output 1080x1920 H.264 + AAC, faststart.
# usage: python3 scripts/badday-post.py <render.mp4> <mix.wav> <out.mp4>
import json, subprocess, sys
from PIL import Image

SRC = '/home/user/powerpoint-coachtarn/diaryplanner-kit/work/clips/2026-12-08-badday/'
VID, MIX, OUT = sys.argv[1:4]
W, H, FPS = 1080, 1920, 30
TL = json.load(open(SRC + 'tl.json'))['lines']
WD = {w['i']: w for w in json.load(open(SRC + 'words.json'))}
Y0 = 1180  # top of the subtitle box in the desk / room shots (below the face, above the platform UI band)
# lines whose shot frames a face low: street-window and neighbour shots go on top, the bed shots go under the chin
Y_LINE = {0: 260, 15: 260, 4: 260, 5: 260, 2: 1510, 3: 1510}

cache = {}
def img(name):
    if name not in cache:
        cache[name] = Image.open(SRC + 'cap2/' + name).convert('RGBA')
    return cache[name]

def caption(t):
    """(box, [word pngs]) for time t, or None."""
    for L in TL:
        nxt = TL[L['i'] + 1]['start'] if L['i'] + 1 < len(TL) else L['end'] + 0.6
        if L['wt'][0] - 0.08 <= t < min(nxt - 0.1, L['end'] + 0.9):
            ws = WD[L['i']]
            on = [j for j, x in enumerate(L['wt']) if x <= t + 0.02] or [0]
            r = ws['rowOf'][on[-1]] + 1
            return f"l{L['i']}_box{r}.png", [f"l{L['i']}_w{j}.png" for j in on], f"l{L['i']}_box.png", Y_LINE.get(L['i'], Y0)
    return None

n = int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', VID], capture_output=True, text=True).stdout.strip().strip(','))
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', VID, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', MIX,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
                        '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for f in range(n):
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3:
        break
    fr = Image.frombytes('RGB', (W, H), buf)
    c = caption(f / FPS)
    if c:
        box, words, full, y0 = c
        x0 = (W - img(full).width) // 2
        fr = fr.convert('RGBA')
        fr.alpha_composite(img(box), (x0, y0))
        for w in words:
            fr.alpha_composite(img(w), (x0, y0))
        fr = fr.convert('RGB')
    enc.stdin.write(fr.tobytes())
enc.stdin.close()
enc.wait()
dec.wait()
print('ok', n, 'frames ->', OUT)
