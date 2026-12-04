# 8 Dec 2026 clip: tighten the ElevenLabs voice (same rule as 4 Dec: speed 1.12 at generation, then gaps cut, then atempo 1.07)
# inputs: voice_raw.mp3 (ElevenLabs with-timestamps, voice Thrisha), voice-script.txt, stt.json (ElevenLabs scribe_v1 word timings, used because
# the v3 TTS alignment runs ~0.3-0.5 s early at line starts)
# outputs: voice_tight.wav, align.json (character times in tight time, same format as 4 Dec mind_align.json), tmap.json
import json, subprocess, difflib, re
import numpy as np
TEMPO = 1.07
SR = 48000
txt = open('voice-script.txt').read()
LINES = txt.split('\n')
stt = json.load(open('stt.json'))
# 1) STT char timings
sc = []
for w in stt['words']:
    if w['type'] != 'word': continue
    t = w['text'].replace(' ', ''); n = len(t)
    for k, ch in enumerate(t):
        sc.append((ch, w['start'] + (w['end'] - w['start']) * k / n, w['start'] + (w['end'] - w['start']) * (k + 1) / n))
# 2) map script chars to STT chars
skip = set(' \n“”"')
idx = [i for i, ch in enumerate(txt) if ch not in skip]
a = ''.join(txt[i] for i in idx).lower(); b = ''.join(c[0] for c in sc).lower()
S = [None] * len(txt); E = [None] * len(txt)
for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
    for k in range(blk.size):
        S[idx[blk.a + k]] = sc[blk.b + k][1]; E[idx[blk.a + k]] = sc[blk.b + k][2]
known = [i for i in range(len(txt)) if S[i] is not None]
print('matched', len(known), 'of', len(idx))
for i in range(len(txt)):
    if S[i] is None:
        p = max([k for k in known if k < i], default=None); q = min([k for k in known if k > i], default=None)
        if p is None: S[i] = E[i] = S[q]
        elif q is None: S[i] = E[i] = E[p]
        else: S[i] = E[i] = E[p] + (S[q] - E[p]) * (i - p) / (q - p)
line_start = []; c = 0
for L in LINES:
    line_start.append(S[c]); c += len(L) + 1
# 3) silences on raw voice
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', 'voice_raw.mp3', '-af', 'silencedetect=n=-40dB:d=0.1', '-f', 'null', '-'], capture_output=True, text=True).stderr
ss = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', r)]; se = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', r)]
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'voice_raw.mp3'], capture_output=True, text=True).stdout)
sil = list(zip(ss, se + [dur] * (len(ss) - len(se))))
cuts = []
for s0, s1 in sil:
    if s0 < 0.05: cuts.append((0, max(0, s1 - 0.05))); continue
    if s1 >= dur - 0.01: cuts.append((s0 + 0.3, dur)); continue
    li = [j for j, t in enumerate(line_start) if j > 0 and s0 - 0.05 <= t <= s1 + 0.2]
    if li: tgt = 0.5 if li[0] in (16, 17) else 0.26
    else: tgt = 0.15
    if s1 - s0 > tgt + 0.02:
        m = s0 + tgt * 0.45  # keep a bit of tail, a bit of pre-roll
        cuts.append((m, m + (s1 - s0 - tgt)))
keep = []; t = 0
for c0, c1 in cuts:
    if c0 > t: keep.append([round(t, 4), round(c0, 4)])
    t = c1
if t < dur: keep.append([round(t, 4), round(dur, 4)])
def fwd(x):
    acc = 0
    for k0, k1 in keep:
        if x < k0: return acc
        if x <= k1: return acc + x - k0
        acc += k1 - k0
    return acc
# 4) cut audio with 6 ms crossfade-free fades, then atempo
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'voice_raw.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
y = np.frombuffer(raw, np.float32)
f = int(0.006 * SR); parts = []
for k0, k1 in keep:
    seg = y[int(k0 * SR):int(k1 * SR)].copy()
    if len(seg) > 2 * f:
        seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    parts.append(seg)
out = np.concatenate(parts)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={TEMPO}', '-ar', str(SR), '-c:a', 'pcm_s16le', 'voice_tight.wav'], input=out.tobytes(), check=True)
T = lambda x: round(fwd(x) / TEMPO, 4)
json.dump({'characters': list(txt), 'character_start_times_seconds': [T(x) for x in S], 'character_end_times_seconds': [T(x) for x in E]}, open('align.json', 'w'), ensure_ascii=False)
json.dump({'keep': keep, 'tempo': TEMPO, 'note': 'raw time to tight time: fwd(t)/tempo'}, open('tmap.json', 'w'))
d2 = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'voice_tight.wav'], capture_output=True, text=True).stdout)
print('raw', round(dur, 2), 'tight', round(d2, 2), 'cuts', len(cuts))
c = 0
for L in LINES:
    print(T(S[c]), T(E[c + len(L) - 1]), L); c += len(L) + 1
