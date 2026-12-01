import numpy as np, wave, sys
class sf:
    @staticmethod
    def read(p):
        w=wave.open(p); d=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16 if w.getsampwidth()==2 else np.int32).astype(float); d=d.reshape(-1,w.getnchannels())/ (32768 if w.getsampwidth()==2 else 2**31); return d,w.getframerate()
v,_=sf.read('snd/st_v.wav'); m,_=sf.read('snd/st_m.wav')
v=v.mean(1); m=m.mean(1); n=4800
db=lambda x: 20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
gaps=[];rows=[]
for i in range(0,min(len(v),len(m))-n,n):
    a,b=db(v[i:i+n]),db(m[i:i+n]); rows.append((i/48000,a,b))
sp=[a-b for t,a,b in rows if a>-35]
print('speech-music gap median %.1f  p10 %.1f  p90 %.1f'%(np.median(sp),np.percentile(sp,10),np.percentile(sp,90)))
print('music <-40 blocks:',sum(1 for t,a,b in rows if b<-40 and t<70.5))
print('first 5s music dB:',' '.join('%.0f'%b for t,a,b in rows[:50:5]))
print('voice level median %.1f'%np.median([a for t,a,b in rows if a>-35]))
k=10
sm=[(rows[i][0],np.mean([10**(r[1]/10) for r in rows[max(0,i-k):i+k]]),rows[i][2]) for i in range(len(rows))]
g=[10*np.log10(a)-b for t,a,b in sm if 10*np.log10(a)>-30]
print('1s-smoothed gap median %.1f p10 %.1f min %.1f'%(np.median(g),np.percentile(g,10),min(g)))
print('music 1s dB by sec:',' '.join('%.0f'%(10*np.log10(np.mean([10**(r[2]/10) for r in rows[i:i+10]]))) for i in range(0,len(rows),10)))
print('music max dB (0.1s) in:',{p:'%.0f'%max(r[2] for r in rows if p<=r[0]<=p+0.8) for p in (6.0,21.9,60.5,67.7)})
print('music max overall %.1f, p95 %.1f'%(max(r[2] for r in rows if r[0]<70.4),np.percentile([r[2] for r in rows],95)))
bad=[r for r in rows if r[1]>-30 and r[1]-r[2]<4]; print('speech blocks gap<4:',len(bad),'of',sum(1 for r in rows if r[1]>-30))
