# 8 Dec 2026 mix. Same chain as 4 Dec v2/mix05.py (v19 levels): voice + music (loudnorm, dyn, comp, limiter, +9 dB, sidechain duck) + SFX (treble -4 dB @5k, comp 0.12 r3)
# usage: python3 mix08.py            -> snd/mix08.wav (+ ebur128 summary)
#        python3 mix08.py stems      -> snd/st_v.wav snd/st_m.wav snd/st_s.wav for level checks (stems.py)
import json, subprocess, sys
L = 'sfxn/'
A = json.load(open('audio-cues.json')); END = A['end']
C = [(c['t'], c['sfx'], c['gain'], c['pitch']) for c in A['cues']]
BED = {'rain', 'rainwindow', 'sighwind', 'leafrustle', 'water', 'bubbles'}
SFXG = 1.4  # +2.9 dB: this voice is ~2 dB hotter than 4 Dec (Mind), keep SFX stem ~17 LU under voice
GAIN = [round(SFXG * g * (1.25 if k in BED else 1.05), 3) for _, k, g, _ in C]
MUS = float(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] != 'stems' else 12.5
inp = ['-i', 'voice_tight.wav', '-i', 'snd/music08.mp3']
for _, k, _, _ in C: inp += ['-i', L + f'sfx_{k}.wav']
FO = END - 1.6
f = ['[0:a]aresample=48000,aformat=channel_layouts=stereo,apad=pad_dur=4,asplit=2[v][vsc]',
     # music08 has 2.0 s of silence at the head; slowed 5.5% (pitch kept) so its own ending lands on the logo card
     f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=start=1.95,asetpts=PTS-STARTPTS,atempo=0.945,afade=t=in:d=0.3,loudnorm=I=-20:TP=-2,aresample=48000,dynaudnorm=f=400:g=21:m=6:p=0.5,volume=eval=frame:volume='(1+0.5*max(0\\,1-t/6))*(1+0.25*gte(t\\,57.4))',acompressor=threshold=-28dB:ratio=6:attack=5:release=200:makeup=1,alimiter=limit=0.08:attack=5:release=100:level=false,volume={MUS}dB,afade=t=out:st={FO}:d=1.6[mraw]",
     '[mraw][vsc]sidechaincompress=threshold=0.05:ratio=2.5:attack=20:release=500[m]']
labs = ['[v]', '[m]']
for i, (t, k, _, p) in enumerate(C):
    d = int(t * 1000)
    extra = ''
    if k == 'rain': extra = ',atrim=0:2.3,afade=t=out:st=1.7:d=0.6'
    if k == 'rainwindow': extra = ',atrim=0:10.2,afade=t=in:d=0.4,afade=t=out:st=8.6:d=1.6'
    f.append(f'[{i+2}:a]aresample=48000,asetrate={int(48000*p)},aresample=48000,aformat=channel_layouts=stereo,treble=g=-4:f=5000,acompressor=threshold=0.12:ratio=3:attack=1:release=60{extra},volume={GAIN[i]},adelay={d}|{d}[s{i}]')
    labs.append(f'[s{i}]')
f.append(''.join(labs) + f'amix=inputs={len(labs)}:normalize=0:duration=first,alimiter=limit=0.8:level=false,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,apad=whole_dur={END+0.5},atrim=0:{END}[out]')
if 'stems' in sys.argv:
    f[-1] = ''.join(labs[2:]) + 'amix=inputs=%d:normalize=0:duration=longest[sx]' % (len(labs) - 2)
    f[0] = f[0].replace('asplit=2[v][vsc]', 'asplit=2[vsc][vx]'); f = [x.replace('[m]', '[m0]') for x in f]
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + inp + ['-filter_complex', ';'.join(f), '-map', '[vx]', '-t', str(END), 'snd/st_v.wav', '-map', '[m0]', '-t', str(END), 'snd/st_m.wav', '-map', '[sx]', '-t', str(END), 'snd/st_s.wav'], check=True); sys.exit()
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + inp + ['-filter_complex', ';'.join(f), '-map', '[out]', '-ar', '48000', 'snd/mix08.wav'], check=True)
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', 'snd/mix08.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
s = r[r.rfind('Summary'):]; print(END, [l.strip() for l in s.splitlines() if 'I:' in l or 'Peak:' in l])
