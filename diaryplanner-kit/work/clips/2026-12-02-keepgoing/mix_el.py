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
for t in [4.98,7.60,11.19,14.56,17.82,19.22,23.92,29.13,34.42,37.57,40.96,46.23,49.24,53.75,57.06,59.46,61.24,64.98]: C.append((t,'whoosh',.18))
C+= [(11.3,'water',.32),(14.7,'roots',.25),(24.0,'paperstack',.42),(26.17,'pop',.38),(33.22,'flag',.3),(34.45,'bookopen',.35),(38.43,'paperslide',.35)]
C+= [(W(40.5+i*0.85),'pencil',.32) for i in range(4)]
C+= [(W(48.6),'pencil_long',.32),(W(51.2),'pencil_long',.32),(W(55.2),'pencil_long',.32),(W(59.0),'pencil',.34),(W(61.4),'pencil',.34),(W(62.9),'tick',.35)]
C+= [(W(64.4)+i*0.3,'tick',.25) for i in range(10)]
C+= [(57.1,'bubbles',.22),(59.5,'bubbles',.18),(61.26,'bookopen',.3),(W(73.85),'pencil_long',.3),(W(75.6),'pencil_long',.3),(W(79.05),'notedrop',.5)]
inp=['-i','voice_tight.wav','-i',E+'music02.mp3']
for _,k,_ in C: inp+=['-i',E+f'sfx_{k}.mp3']
f=['[0:a]aresample=48000,aformat=channel_layouts=stereo,apad=pad_dur=1.5,asplit=2[v][vsc]',
   "[1:a]aresample=48000,aformat=channel_layouts=stereo,atempo=0.945,loudnorm=I=-20:TP=-2,volume=eval=frame:volume='0.85-0.25*between(t\\,61.0\\,65.3)+0.25*gte(t\\,65.3)',afade=t=out:st=70.6:d=0.5[mraw]",
   '[mraw][vsc]sidechaincompress=threshold=0.03:ratio=4:attack=30:release=1100[m]']
labs=['[v]','[m]']
for i,(t,k,vol) in enumerate(C):
    d=int(t*1000); f.append(f'[{i+2}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol},adelay={d}|{d}[s{i}]'); labs.append(f'[s{i}]')
f.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=first,alimiter=limit=0.8:level=false,loudnorm=I=-14:TP=-1.5:LRA=11,atrim=0:71.1[out]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(f),'-map','[out]','-ar','48000','snd/mix_el.wav'],check=True)
r=subprocess.run(['ffmpeg','-hide_banner','-i','snd/mix_el.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
s=r[r.rfind('Summary'):]; print([l.strip() for l in s.splitlines() if 'I:' in l or 'Peak:' in l])
json.dump([{'t':t,'sfx':k,'gain':v} for t,k,v in C],open('qa/audio-cues-el.json','w'),indent=0)
