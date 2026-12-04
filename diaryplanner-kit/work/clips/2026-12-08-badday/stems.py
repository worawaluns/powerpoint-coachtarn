# level check per skill: integrated LUFS per stem, music per second >= -36 dB from 1st second, music >= 4 dB under voice in clear speech, each SFX peak >= 13 dB under voice peak around it and not lower than ~ -28 dB relative... 
import subprocess, numpy as np, json
def load(f):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(r,np.float32)
def lufs(f):
    r=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return [l.strip() for l in r[r.rfind('Summary'):].splitlines() if ' I:' in l][0]
for s in 'vms': print(s, lufs(f'snd/st_{s}.wav'))
v,m,sx=load('snd/st_v.wav'),load('snd/st_m.wav'),load('snd/st_s.wav')
db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
n=int(min(len(v),len(m))/48000)
mv=[db(m[i*48000:(i+1)*48000]) for i in range(n)]; vv=[db(v[i*48000:(i+1)*48000]) for i in range(n)]
print('music per sec min', round(min(mv),1), 'first 3 s', [round(x,1) for x in mv[:3]])
sp=[(a,b) for a,b in zip(vv,mv) if a>-22]; gap=[a-b for a,b in sp]
print('speech secs',len(sp),'music gap min',round(min(gap),1),'median',round(float(np.median(gap)),1),'share>=4dB',round(sum(g>=4 for g in gap)/len(gap),2))
C=json.load(open('audio-cues.json'))['cues']
pk=lambda x:20*np.log10(np.abs(x).max()+1e-9)
rows=[]
for c in C:
    a=int(c['t']*48000); seg=sx[a:a+int(0.6*48000)]; vs=v[max(0,a-24000):a+48000]
    rows.append((c['t'],c['sfx'],round(pk(seg),1),round(pk(vs)-pk(seg),1)))
print('sfx: t name peak dB_under_voice_peak'); 
for r in rows: print(*r)
print('min under', min(r[3] for r in rows), 'quietest peak', min(r[2] for r in rows))
