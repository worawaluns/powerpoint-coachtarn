import wave,numpy as np,sys,json
def runs(fn):
    w=wave.open(fn);sr=w.getframerate();a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16)
    z=(a==0).astype(np.int8);d=np.diff(np.concatenate([[0],z,[0]]))
    s=np.where(d==1)[0];e=np.where(d==-1)[0]
    return [(round(x/sr,3),round(y/sr,3)) for x,y in zip(s,e) if (y-x)/sr>0.1],len(a)/sr
for fn in sys.argv[1:]:
    r,d=runs(fn);print(fn,d);tl=json.load(open(fn.replace('voice.wav','timeline.json')))
    for i,L in enumerate(tl['lines']):
        segs=[];cur=L['start']
        for s,e in r:
            if s>=L['start']-0.01 and e<=L['end']+0.2:
                if e-s<0.2 and s<L['end']-0.05: segs.append((cur,s));cur=e
        segs.append((cur,L['end']))
        print(i,len(segs),[(a,b) for a,b in segs],L['line'])
