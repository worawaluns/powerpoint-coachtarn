import json, subprocess
E='../el/'
KEEP=json.load(open('tmap.json'))['keep']
def fwd(t):
    acc=0
    for a,b in KEEP:
        if t<a: return acc
        if t<=b: return acc+t-a
        acc+=b-a
    return acc
W=lambda o: round(fwd(o),2)
C=[]
# variety rule: no identical sound twice in a row, irregular spacing, small gain/pitch changes
for t,k in zip([11.19,23.92,34.42,53.75,61.24],['whoosh','whoosh_b','whoosh','whoosh_b','whoosh']): C.append((t,k,.12))
C+= [(11.3,'water',.32),(14.7,'roots',.25),(24.0,'paperstack',.42),(26.17,'pop',.38),(33.22,'flag',.3),(34.45,'bookopen',.35),(38.43,'paperslide',.35)]
C+= [(W(40.5),'pencil',.32),(W(41.35),'pencil_b',.28),(W(42.2),'pencil_c',.3)]
C+= [(W(48.6),'pencil_long',.32),(W(51.2),'pencil_long_b',.3),(W(55.2),'pencil_c',.3),(W(59.0),'pencil_b',.34),(W(61.4),'pencil',.3),(W(62.9),'tick_b',.33)]
C+= [(W(64.4)+dt,k,g) for dt,k,g in [(0.0,'tick',.25),(0.55,'tick_c',.2),(1.0,'tick_b',.24),(1.9,'tick',.18),(2.6,'tick_c',.22)]]
C+= [(57.1,'bubbles',.22),(61.26,'bookopen',.26),(W(73.85),'pencil_long_b',.3),(W(75.6),'pencil_long',.28),(W(79.05),'notedrop',.5)]
import random
random.seed(7)
PITCH=[round(random.uniform(0.97,1.03),3) for _ in C]
GAIN=[round(v*0.55*random.uniform(0.85,1.1),3) for _,_,v in C]
inp=['-i','voice_tight.wav','-i',E+'music02.mp3']
for _,k,_ in C: inp+=['-i',E+f'sfx_{k}.mp3']
import sys
MUS=float(sys.argv[1]) if len(sys.argv)>1 else 0
f=['[0:a]aresample=48000,aformat=channel_layouts=stereo,apad=pad_dur=1.5,asplit=2[v][vsc]',
   f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=start=1.2,asetpts=PTS-STARTPTS,afade=t=in:d=0.3,atempo=0.945,loudnorm=I=-20:TP=-2,aresample=48000,dynaudnorm=f=400:g=21:m=6:p=0.5,volume=eval=frame:volume='(1+0.6*max(0\\,1-t/7))*1.15-0.3*between(t\\,61.0\\,65.3)+0.2*gte(t\\,65.3)',acompressor=threshold=-28dB:ratio=6:attack=5:release=200:makeup=1,alimiter=limit=0.08:attack=5:release=100:level=false,volume={MUS}dB,afade=t=out:st=70.6:d=0.5[mraw]",
   '[mraw][vsc]sidechaincompress=threshold=0.05:ratio=2.5:attack=20:release=500[m]']
labs=['[v]','[m]']
for i,(t,k,vol) in enumerate(C):
    d=int(t*1000); f.append(f'[{i+2}:a]aresample=48000,asetrate={int(48000*PITCH[i])},aresample=48000,aformat=channel_layouts=stereo,volume={GAIN[i]},adelay={d}|{d}[s{i}]'); labs.append(f'[s{i}]')
f.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=first,alimiter=limit=0.8:level=false,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,atrim=0:71.1[out]')
if 'stems' in sys.argv:
    f[-1]=f[-1].split('amix')[0].replace('[v][m]','')+'amix=inputs=%d:normalize=0:duration=first[sx]'%(len(labs)-2)
    f[0]=f[0].replace('asplit=2[v][vsc]','asplit=2[vsc][vx]'); f[0]=f[0]
    f=[x.replace('[m]','[m0]') for x in f]
    subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(f),'-map','[vx]','-t','71.1','snd/st_v.wav','-map','[m0]','-t','71.1','snd/st_m.wav','-map','[sx]','-t','71.1','snd/st_s.wav'],check=True); sys.exit()
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(f),'-map','[out]','-ar','48000','snd/mix_el.wav'],check=True)
r=subprocess.run(['ffmpeg','-hide_banner','-i','snd/mix_el.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
s=r[r.rfind('Summary'):]; print([l.strip() for l in s.splitlines() if 'I:' in l or 'Peak:' in l])
json.dump([{'t':t,'sfx':k,'gain':GAIN[i],'pitch':PITCH[i]} for i,(t,k,v) in enumerate(C)],open('qa/audio-cues-el.json','w'),indent=0)
