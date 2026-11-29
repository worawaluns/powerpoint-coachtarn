import wave,numpy as np,sys,json
def env(fn):
    w=wave.open(fn);sr=w.getframerate();a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float)/32768
    h=int(sr*0.01);n=len(a)//h;r=np.sqrt((a[:n*h].reshape(n,h)**2).mean(1)+1e-12);return 20*np.log10(r/r.max())
for fn,th in [(sys.argv[1],float(sys.argv[3])),(sys.argv[2],float(sys.argv[3]))]:
    e=env(fn);tl=json.load(open(fn.replace('voice.wav','timeline.json')))
    print('==',fn)
    for i,L in enumerate(tl['lines']):
        a,b=int(L['start']*100),int(L['end']*100);low=e[a:b]<th;out=[];k=0
        while k<len(low):
            if low[k]:
                j=k
                while j<len(low) and low[j]:j+=1
                if j-k>=4 and k>3 and j<len(low)-3: out.append(f"{(a+k)/100:.2f}-{(a+j)/100:.2f}")
                k=j
            else:k+=1
        print(i,L['start'],L['end'],' '.join(out),L['line'])
