import json, subprocess
E='sfx2/'
KEEP=json.load(open('tmap.json'))['keep']
P=json.load(open('a2m.json'))
def A2M(x):
    for (a0,b0),(a1,b1) in zip(P,P[1:]):
        if x<=a1: return b0+(x-a0)*(b1-b0)/max(1e-6,a1-a0)
    return P[-1][1]+x-P[-1][0]
def inv_old(tn):
    acc=0
    for a,b in KEEP:
        if tn<=acc+(b-a): return a+(tn-acc)
        acc+=b-a
    return KEEP[-1][1]+(tn-acc)
NEW=lambda L: round(A2M(inv_old(L)),2)
CLIP_END=67.2
def fwd(t):
    acc=0
    for a,b in KEEP:
        if t<a: return acc
        if t<=b: return acc+t-a
        acc+=b-a
    return acc
W=lambda o: round(A2M(o),2)
# cues in CLIP time (Dec 2 v18 visuals). (t, sfx, gain, pitch) varied on purpose: no sound twice in a row, irregular spacing
C=[(0.05,'pullback',.34,1.0),(0.35,'phoneglow',.20,1.0),(4.45,'typing',.24,1.0),(6.95,'sighwind',.22,1.0),(7.84,'whoosh',.18,0.97),
 (10.70,'whoosh_b',.20,1.04),(10.95,'water',.30,1.0),(14.0,'soil',.30,1.0),(15.3,'roots',.18,1.02),(17.63,'whip_c',.34,1.0),(17.82,'sparkle',.24,1.0),
 (18.78,'leafrustle',.24,1.0),(23.84,'whip_d',.32,1.0),(23.97,'paperflutter',.30,1.0),(25.55,'counter',.32,1.0),(26.18,'pop',.24,0.96),
 (27.62,'cardslide',.22,1.0),(27.95,'dotpop',.24,0.98),(28.99,'pop',.20,1.06),(29.52,'dotpop',.22,1.12),(30.42,'pop',.20,1.15),(30.88,'dotpop',.24,1.22),
 (31.32,'flag',.30,1.0),(32.46,'whoosh',.24,1.08),(32.6,'bookopen',.20,1.0),(32.58,'pencil',.20,1.0),(33.22,'pencil_b',.17,1.03),(34.06,'pencil_c',.18,0.98),(34.92,'pencil_long_b',.18,1.0),
 (36.6,'sighwind',.18,0.94),(37.21,'paperslide',.28,1.0),(39.87,'pencil_long',.19,1.0),(41.48,'pencil_long_b',.19,0.97),(43.72,'cardslide',.14,1.08),(43.84,'pencil_c',.19,1.0),(46.99,'pencil_b',.19,1.02),
 (49.25,'pencil',.20,1.0),(50.67,'marker',.22,0.95),(51.33,'whoosh_b',.18,0.95),(51.62,'marker',.20,1.0),(51.97,'tick_c',.16,1.0),(52.46,'marker',.18,1.06),(52.83,'tick',.15,1.02),(53.31,'tick_b',.16,1.0),(53.74,'marker',.20,1.1),
 (54.05,'chime',.32,1.0),(54.2,'bubbles',.14,1.0),(56.98,'cardslide',.22,0.94),(58.22,'bookopen',.20,1.04),(58.30,'pencil_long_b',.19,1.0),(60.21,'pencil_long',.19,1.0),
 (62.45,'notedrop',.38,1.0),(62.95,'sparkle',.18,1.1)]
PITCH=[c[3] for c in C]; GAIN=[c[2] for c in C]; C=[(c[0],c[1],c[2]) for c in C]
for (a,ka,_),(b,kb,_) in zip(C,C[1:]): pass
inp=['-i','voice_tight.wav','-i','../el/music02.mp3']
for _,k,_ in C: inp+=['-i',E+f'sfx_{k}.mp3']
import sys
MUS=float(sys.argv[1]) if len(sys.argv)>1 else 0
f=['[0:a]aresample=48000,aformat=channel_layouts=stereo,apad=pad_dur=1.5,asplit=2[v][vsc]',
   f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=start=1.2,asetpts=PTS-STARTPTS,afade=t=in:d=0.3,atempo=0.945,loudnorm=I=-20:TP=-2,aresample=48000,dynaudnorm=f=400:g=21:m=6:p=0.5,volume=eval=frame:volume='(1+0.6*max(0\\,1-t/7))*1.15-0.3*between(t\\,{NEW(61.0)}\\,{NEW(65.3)})+0.2*gte(t\\,{NEW(65.3)})',acompressor=threshold=-28dB:ratio=6:attack=5:release=200:makeup=1,alimiter=limit=0.08:attack=5:release=100:level=false,volume={MUS}dB,afade=t=out:st={CLIP_END-0.6}:d=0.5[mraw]",
   '[mraw][vsc]sidechaincompress=threshold=0.05:ratio=2.5:attack=20:release=500[m]']
labs=['[v]','[m]']
for i,(t,k,vol) in enumerate(C):
    d=int(t*1000); f.append(f'[{i+2}:a]aresample=48000,asetrate={int(48000*PITCH[i])},aresample=48000,aformat=channel_layouts=stereo,volume={GAIN[i]},adelay={d}|{d}[s{i}]'); labs.append(f'[s{i}]')
f.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=first,alimiter=limit=0.8:level=false,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,atrim=0:{CLIP_END}[out]')
if 'stems' in sys.argv:
    f[-1]=f[-1].split('amix')[0].replace('[v][m]','')+'amix=inputs=%d:normalize=0:duration=longest[sx]'%(len(labs)-2)
    f[0]=f[0].replace('asplit=2[v][vsc]','asplit=2[vsc][vx]'); f[0]=f[0]
    f=[x.replace('[m]','[m0]') for x in f]
    subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(f),'-map','[vx]','-t',str(CLIP_END),'snd/st_v.wav','-map','[m0]','-t',str(CLIP_END),'snd/st_m.wav','-map','[sx]','-t',str(CLIP_END),'snd/st_s.wav'],check=True); sys.exit()
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(f),'-map','[out]','-ar','48000','snd/mix_el.wav'],check=True)
r=subprocess.run(['ffmpeg','-hide_banner','-i','snd/mix_el.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
s=r[r.rfind('Summary'):]; print([l.strip() for l in s.splitlines() if 'I:' in l or 'Peak:' in l])
json.dump([{'t':t,'sfx':k,'gain':GAIN[i],'pitch':PITCH[i]} for i,(t,k,v) in enumerate(C)],open('audio-cues.json','w'),indent=0)
