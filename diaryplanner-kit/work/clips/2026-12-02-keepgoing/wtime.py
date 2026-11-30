import json,re,wave,subprocess,numpy as np
w=wave.open('voice.wav'); sr=w.getframerate(); n=w.getnframes(); ch=w.getnchannels(); sw=w.getsampwidth()
x=np.frombuffer(w.readframes(n),dtype={2:np.int16,4:np.int32}[sw]).astype(np.float32)
if ch>1: x=x.reshape(-1,ch).mean(1)
hop=int(sr*0.01); fr=len(x)//hop
rms=np.sqrt((x[:fr*hop].reshape(fr,hop)**2).mean(1)); db=20*np.log10(rms/(np.abs(x).max()+1e-9)+1e-9); voiced=db>-32
out=subprocess.run(['ffmpeg','-hide_banner','-i','voice.wav','-af','silencedetect=noise=-35dB:d=0.15','-f','null','-'],capture_output=True,text=True).stderr
S=list(zip([float(v) for v in re.findall(r'silence_start: ([\d.]+)',out)],[float(v) for v in re.findall(r'silence_end: ([\d.]+)',out)]))
tl=json.load(open('tl.json')); W=json.load(open('words.json'))
def wt(s):
    s=s.strip(); return 14 if s=='138' else max(1,len(re.sub(r'[\s่้๊๋ัิีึืุู็์ํๆ]','',s)))
def dist(a,b,ws):
    i0,i1=int(a*100),max(int(a*100)+1,int(b*100))
    v=voiced[i0:i1].astype(float); cv=np.concatenate([[0],np.cumsum(v)]); tot=max(cv[-1],1); T=sum(ws); c=0; out=[]
    for k in ws:
        j=int(np.searchsorted(cv,tot*c/T+0.5)); j=max(0,j-1)
        while j<len(v)-1 and v[j]==0: j+=1
        out.append(round(a+j*0.01,2)); c+=k
    return out
for L,ww in zip(tl['lines'],W):
    a,b=L['start'],L['end']; words=ww['words']; ws=[wt(s) for s in words]
    rowlens=[len(r[0].replace(' ','')) for r in L['rows']]
    # candidate breaks: index k means break before word k
    cand=set(); acc=0; ends=set(); c=0
    for rl in rowlens[:-1]: c+=rl; ends.add(c)
    cc=0
    for k,s in enumerate(words[:-1]):
        cc+=len(s.replace(' ',''))
        if s.endswith(' ') or cc in ends: cand.add(k+1)
    cum=np.cumsum([0]+ws); T=cum[-1]
    inner=[g for g in S if a+0.05<g[0]<b-0.05]
    brk={}
    for g in inner:
        best=None
        for k in cand:
            if k in brk: continue
            e=a+(b-a)*cum[k]/T; d=abs(e-(g[0]+g[1])/2)
            if best is None or d<best[0]: best=(d,k)
        if best and best[0]<1.2: brk[best[1]]=g
    ks=sorted(brk); starts=[0]+ks; stops=ks+[len(words)]
    bt=[a]+[brk[k][1] for k in ks]; et=[brk[k][0] for k in ks]+[b]
    times=[]
    for s0,s1,t0,t1 in zip(starts,stops,bt,et): times+=dist(t0,t1,ws[s0:s1])
    L['wt']=times; L['nw']=len(words)
json.dump(tl,open('tl.json','w'),ensure_ascii=False,indent=1)
for L in tl['lines']: print(L['i'],L['wt'])
