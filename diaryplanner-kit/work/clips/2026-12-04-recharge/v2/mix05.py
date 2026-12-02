import json, subprocess, sys, random
L='sfxn/'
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
N=lambda x: x
# (clip time, sfx, gain, pitch) — tied to v17 visuals, varied on purpose
C=[(W(0.08),'plug',.30,1.0),(W(0.3),'drain',.20,1.05),(W(2.2),'tick_c',.14,0.9),
 (W(4.5)-0.12,'whoosh',.22,0.98),(W(4.9),'pop',.26,1.0),(W(5.8),'drain',.24,0.94),(W(7.4),'dotpop',.28,0.86),
 (W(9.3)-0.1,'whip_c',.32,1.0),(W(9.45),'phoneglow',.13,1.0),(W(10.6),'bubblepop',.2,1.0),(W(11.4),'tick_c',.2,1.1),(W(12.4),'pop',.20,1.2),
 (W(13.54),'pullback',.28,0.96),(W(13.62),'sighwind',.12,1.1),(W(13.7),'cardslide',.22,1.0),(W(14.48),'dotpop',.22,0.9),(W(16.0),'sighwind',.15,0.95),
 (W(17.8)-0.1,'whoosh_b',.22,1.02),(W(18.3),'dotpop',.20,1.0),(W(18.7),'tick_b',.16,0.95),(W(19.6),'pop',.18,1.1),(W(20.4),'bubblepop',.14,1.1),
 (W(21.0),'cardslide',.24,1.04),(W(21.3),'counter',.17,1.0),(W(22.48),'marker',.18,0.9),
 (W(24.74)-0.08,'whoosh',.18,1.06),(W(25.0),'leafrustle',.24,1.0),
 (W(29.16)-0.1,'whip_d',.32,1.0),(N(21.0),'paperslide',.26,1.0),(N(21.4),'cardslide',.2,0.94),(N(21.9),'tick_b',.18,1.0),(N(22.6),'dotpop',.22,0.95),
 (N(23.75),'rain',.2,1.0),(N(23.8),'whoosh_b',.16,0.9),(N(24.15),'drain',.24,0.9),(N(25.25),'puff',.30,1.0),
 (N(25.95),'whip_c',.24,1.08),(N(26.2),'charge',.2,1.0),(N(26.6),'flag',.2,1.0),
 (W(39.14),'sighwind',.16,0.92),(N(41.0),'whip_d',.14,0.9),(N(41.25),'paperslide',.24,1.06),(N(41.9),'puff',.26,0.92),(N(42.92),'whoosh',.18,1.0),
 (W(41.0),'plug',.26,1.0),
 (W(44.02),'water',.30,1.0),
 (W(46.705),'bookopen',.24,1.0),(W(46.75),'pencil_long_b',.18,1.0),(W(47.3),'pencil',.22,1.0),(W(51.32),'pencil_b',.2,1.03),(W(52.29),'pencil_c',.2,0.98),(W(54.0),'pencil_long',.2,1.0),
 (W(55.96),'pencil_b',.22,0.96),(W(60.88),'pencil_long_b',.2,1.02),(W(63.16),'pencil_c',.2,1.0),(W(66.88),'marker',.26,1.0),(W(67.5),'pencil_long',.24,1.05),
 (W(68.74),'pullback',.18,1.05),(W(69.0),'bubbles',.2,1.0),
 (W(72.36)-0.1,'whip_c',.30,0.96),(W(72.5),'pop',.24,1.0),(W(72.8),'charge',.14,1.06),(W(74.1),'confetti',.32,1.0),
 (W(75.86)-0.1,'whoosh_b',.2,1.0),(W(80.12),'notedrop',.38,1.0)]
C.sort()
PITCH=[c[3] for c in C]; BED={'rain','sighwind','leafrustle','twinkle','water','bubbles'}
GAIN=[round(c[2]*(1.25 if c[1] in BED else 1.05),3) for c in C]; C=[(c[0],c[1],c[2]) for c in C]
MUS=float(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1]!='stems' else 9
inp=['-i','voice_tight.wav','-i','snd/music04.mp3']
for _,k,_ in C: inp+=['-i',L+f'sfx_{k}.wav']
FO=65.878-1.5
f=['[0:a]aresample=48000,aformat=channel_layouts=stereo,apad=pad_dur=4,asplit=2[v][vsc]',
   f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=start=0.85,asetpts=PTS-STARTPTS,afade=t=in:d=0.3,loudnorm=I=-20:TP=-2,aresample=48000,dynaudnorm=f=400:g=21:m=6:p=0.5,volume=eval=frame:volume='(1+0.5*max(0\\,1-t/6))*(1+0.25*gte(t\\,63.25))',acompressor=threshold=-28dB:ratio=6:attack=5:release=200:makeup=1,alimiter=limit=0.08:attack=5:release=100:level=false,volume={MUS}dB,volume=eval=frame:volume='1-0.55*min(1\\,max(0\\,min((t-61.2)/0.3\\,(63.5-t)/0.3)))',afade=t=out:st={FO}:d=1.5[mraw]",
   '[mraw][vsc]sidechaincompress=threshold=0.05:ratio=2.5:attack=20:release=500[m]']
labs=['[v]','[m]']
for i,(t,k,vol) in enumerate(C):
    d=int(t*1000); f.append(f'[{i+2}:a]aresample=48000,asetrate={int(48000*PITCH[i])},aresample=48000,aformat=channel_layouts=stereo,treble=g=-4:f=5000,acompressor=threshold=0.12:ratio=3:attack=1:release=60{",atrim=0:2.3,afade=t=out:st=1.7:d=0.6" if k=="rain" else ""},volume={GAIN[i]},adelay={d}|{d}[s{i}]'); labs.append(f'[s{i}]')
f.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=first,alimiter=limit=0.8:level=false,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,apad=whole_dur=66.0,atrim=0:65.878[out]')
if 'stems' in sys.argv:
    f[-1]=f[-1].split('amix')[0].replace('[v][m]','')+'amix=inputs=%d:normalize=0:duration=longest[sx]'%(len(labs)-2)
    f[0]=f[0].replace('asplit=2[v][vsc]','asplit=2[vsc][vx]'); f=[x.replace('[m]','[m0]') for x in f]
    subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(f),'-map','[vx]','-t',str(END),'snd/st5_v.wav','-map','[m0]','-t',str(END),'snd/st5_m.wav','-map','[sx]','-t',str(END),'snd/st5_s.wav'],check=True); sys.exit()
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(f),'-map','[out]','-ar','48000','snd/mix5.wav'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i','snd/mix5.wav','-af','apad=whole_dur=65.878','-t','65.878','snd/mix5_pad.wav'],check=True)
r=subprocess.run(['ffmpeg','-hide_banner','-i','snd/mix5_pad.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
s=r[r.rfind('Summary'):]; print(END,[l.strip() for l in s.splitlines() if 'I:' in l or 'Peak:' in l])
json.dump([{'t':t,'sfx':k,'gain':GAIN[i],'pitch':PITCH[i]} for i,(t,k,v) in enumerate(C)],open('qa/audio-cues-v19.json','w'),indent=0)
