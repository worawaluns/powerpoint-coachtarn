# coming-soon clip mix: voice ~-15 LUFS, music ~8 LU under (ducked), SFX stem ~17 LU under voice, total ~-16 LUFS
import subprocess, sys, re
END = 13.25
V = [(1, 2.00), (2, 3.75), (3, 8.55)]
SFX = [(0.12, 'whoosh_b', 1.0, 1.0), (1.95, 'pop', 1.0, 1.0), (3.70, 'pop', 1.0, 1.06), (5.05, 'bubbles', 1.2, 1.0), (8.50, 'pop', 1.0, 0.94)]
MUSIC = '/home/user/powerpoint-coachtarn/diaryplanner-kit/sound-library/music/warm-piano-hopeful-72s.mp3'
VG = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0   # dB
MG = float(sys.argv[2]) if len(sys.argv) > 2 else -10.0
SG = float(sys.argv[3]) if len(sys.argv) > 3 else -14.0
inp = []
for k, _ in V: inp += ['-i', f'snd/v{k}.wav']
inp += ['-ss', '44', '-t', str(END + 0.5), '-i', MUSIC]
for _, k, _, _ in SFX: inp += ['-i', f'snd/sfx_{k}.wav']
f = []
for i, (k, t) in enumerate(V):
    d = int(t * 1000); f.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={d}|{d}[v{i}]')
f.append(f"[v0][v1][v2]amix=inputs=3:normalize=0:duration=longest,apad=whole_dur={END},volume={VG}dB,asplit=3[vo][vsc][vst]")
mi = len(V)
f.append(f"[{mi}:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.5,volume={MG}dB,afade=t=out:st={END-2.2}:d=2.2[mraw]")
f.append('[mraw][vsc]sidechaincompress=threshold=0.04:ratio=3:attack=25:release=450,asplit=2[m][mst]')
sl = []
for j, (t, k, g, pch) in enumerate(SFX):
    d = int(t * 1000)
    f.append(f'[{mi+1+j}:a]aresample=48000,asetrate={int(48000*pch)},aresample=48000,aformat=channel_layouts=stereo,treble=g=-4:f=5000,acompressor=threshold=0.12:ratio=3:attack=1:release=60,volume={SG}dB,volume={g},adelay={d}|{d}[s{j}]')
    sl.append(f'[s{j}]')
f.append(''.join(sl) + f'amix=inputs={len(sl)}:normalize=0:duration=longest,apad=whole_dur={END},asplit=2[sx][sst]')
f.append(f'[vo][m][sx]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.84:level=false,atrim=0:{END}[out]')
cmd = ['ffmpeg', '-y', '-loglevel', 'error'] + inp + ['-filter_complex', ';'.join(f),
       '-map', '[out]', 'snd/mix.wav', '-map', '[vst]', '-t', str(END), 'snd/st_v.wav', '-map', '[mst]', '-t', str(END), 'snd/st_m.wav', '-map', '[sst]', '-t', str(END), 'snd/st_s.wav']
subprocess.run(cmd, check=True)
def lufs(p):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    s = r[r.rfind('Summary'):]
    return re.search(r'I:\s+(-?[\d.]+)', s).group(1), re.search(r'Peak:\s+(-?[\d.]+)', s).group(1)
for p in ['snd/st_v.wav', 'snd/st_m.wav', 'snd/st_s.wav', 'snd/mix.wav']: print(p, 'I/peak', lufs(p))
