import json, subprocess, sys, random
L='/home/user/powerpoint-coachtarn/diaryplanner-kit/sound-library/sfx/'
KEEP=json.load(open('tmap.json'))['keep']
def fwd(t):
    acc=0
    for a,b in KEEP:
        if t<a: return acc
        if t<=b: return acc+t-a
        acc+=b-a
    return acc+(t-KEEP[-1][1])
P=json.load(open('a2m.json'))
def A2M(x):
    for (a0,b0),(a1,b1) in zip(P,P[1:]):
        if x<=a1: return b0+(x-a0)*(b1-b0)/max(1e-6,a1-a0)
    return P[-1][1]+x-P[-1][0]
W=lambda o: round(A2M(o),2)
END=65.878
C=[]
for t,k in zip([9.3,29.16,46.705,75.86],['whoosh','whoosh_b','whoosh','whoosh_b']): C.append((W(t)-0.12,k,.12))
C+=[(W(0.35),'pop',.3),(W(4.9),'tick_b',.3),(W(7.4),'pop',.26)]
C+=[(W(10.6),'tick',.22),(W(11.4),'tick_c',.2),(W(12.4),'tick_b',.18)]
C+=[(W(13.7),'pop',.28),(W(14.48),'tick',.24),(W(18.3),'bubbles',.2),(W(21.0),'paperslide',.3),(W(22.48),'tick_c',.26)]
C+=[(W(29.3),'paperstack',.36),(W(33.09),'pop',.3),(W(34.9),'tick',.22),(W(36.16),'tick_b',.28),(W(41.0),'tick_c',.24)]
C+=[(W(44.02),'water',.2)]
C+=[(W(47.3),'pencil',.3),(W(51.32),'pencil_b',.28),(W(52.29),'pencil_c',.28),(W(54.0),'pencil_long',.28),(W(55.96),'pencil_b',.3),(W(60.88),'pencil_long_b',.3),(W(63.16),'pencil_c',.28),(W(66.88),'pencil',.34),(W(67.5),'pencil_b',.3)]
C+=[(W(69.0),'bubbles',.18),(W(72.5),'pop',.28),(W(72.8),'tick',.2),(W(75.95),'pencil_long_b',.3),(W(77.72),'pencil_long',.28),(W(80.12),'notedrop',.5)]
C=[(t-0.6 if k=='pencil' else (t-0.3 if k=='whoosh_b' else t),k,g) for t,k,g in C]
C.sort()
for a,b in zip(C,C[1:]): assert a[1]!=b[1],(a,b)
random.seed(11)
PITCH=[round(random.uniform(0.97,1.03),3) for _ in C]
GAIN=[round(v*0.55*random.uniform(0.85,1.1),3) for _,_,v in C]
MUS=float(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1]!='stems' else 9
inp=['-i','voice_tight.wav','-i','snd/music04.mp3']
for _,k,_ in C: inp+=['-i',L+f'sfx_{k}.mp3']
FO=65.878-1.5
f=['[0:a]aresample=48000,aformat=channel_layouts=stereo,apad=pad_dur=4,asplit=2[v][vsc]',
   f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=start=0.85,asetpts=PTS-STARTPTS,afade=t=in:d=0.3,loudnorm=I=-20:TP=-2,aresample=48000,dynaudnorm=f=400:g=21:m=6:p=0.5,volume=eval=frame:volume='(1+0.5*max(0\\,1-t/6))*(1+0.25*gte(t\\,63.25))',acompressor=threshold=-28dB:ratio=6:attack=5:release=200:makeup=1,alimiter=limit=0.08:attack=5:release=100:level=false,volume={MUS}dB,volume=eval=frame:volume='1-0.55*min(1\\,max(0\\,min((t-61.2)/0.3\\,(63.5-t)/0.3)))',afade=t=out:st={FO}:d=1.5[mraw]",
   '[mraw][vsc]sidechaincompress=threshold=0.05:ratio=2.5:attack=20:release=500[m]']
labs=['[v]','[m]']
for i,(t,k,vol) in enumerate(C):
    d=int(t*1000); f.append(f'[{i+2}:a]aresample=48000,asetrate={int(48000*PITCH[i])},aresample=48000,aformat=channel_layouts=stereo,volume={GAIN[i]},adelay={d}|{d}[s{i}]'); labs.append(f'[s{i}]')
f.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=first,alimiter=limit=0.8:level=false,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,apad=whole_dur=66.0,atrim=0:65.878[out]')
if 'stems' in sys.argv:
    f[-1]=f[-1].split('amix')[0].replace('[v][m]','')+'amix=inputs=%d:normalize=0:duration=longest[sx]'%(len(labs)-2)
    f[0]=f[0].replace('asplit=2[v][vsc]','asplit=2[vsc][vx]'); f=[x.replace('[m]','[m0]') for x in f]
    subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(f),'-map','[vx]','-t',str(END),'snd/st_v.wav','-map','[m0]','-t',str(END),'snd/st_m.wav','-map','[sx]','-t',str(END),'snd/st_s.wav'],check=True); sys.exit()
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(f),'-map','[out]','-ar','48000','snd/mix.wav'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i','snd/mix.wav','-af','apad=whole_dur=65.878','-t','65.878','snd/mix_pad.wav'],check=True)
r=subprocess.run(['ffmpeg','-hide_banner','-i','snd/mix_pad.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
s=r[r.rfind('Summary'):]; print(END,[l.strip() for l in s.splitlines() if 'I:' in l or 'Peak:' in l])
json.dump([{'t':t,'sfx':k,'gain':GAIN[i],'pitch':PITCH[i]} for i,(t,k,v) in enumerate(C)],open('qa/audio-cues.json','w'),indent=0)
