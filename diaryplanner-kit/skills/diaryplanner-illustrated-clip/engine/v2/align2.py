import numpy as np, re, json, itertools
src=open('render3.py').read(); CH=eval(src[src.index('CH = {')+5:src.index('\nKEY =')])
LB=json.load(open('line_bounds.json'))
g=list(map(float,open('audio/gaps_fine.txt').read().split())); gaps=[(g[i],g[i+1]) for i in range(0,len(g)-1,2)]
db=np.load('audio/env.npy'); sm=np.convolve(db,np.ones(7)/7,'same')
n=lambda s:max(1,len(re.sub(r'[^฀-๿0-9]','',s)))
out={}
for li in range(19):
    a,b=LB[li]; ph=[p.rstrip('|') for p in CH[li]]; m=len(ph)
    cand=[((x+y)/2,x,y,y-x) for x,y in gaps if a+.1<x and y<b-.1]
    for i in range(int(a*100)+15,int(b*100)-15):
        if sm[i]==sm[i-12:i+13].min() and sm[i]<-22 and not any(x-.05<=i*.01<=y+.05 for _,x,y,_ in cand):
            cand.append((i*.01,i*.01,i*.01,0.02))
    cand.sort()
    best=None
    w=[n(p) for p in ph]; tot=sum(w)
    for comb in itertools.combinations(range(len(cand)),m-1):
        bounds=[a]+[cand[j][0] for j in comb]+[b]
        speak=b-a-sum(cand[j][3] for j in comb)
        cost=0
        for k in range(m):
            d=bounds[k+1]-bounds[k]; e=speak*w[k]/tot
            cost+=((d-e)/e)**2
        cost-=sum(min(cand[j][3],.4) for j in comb)*3
        if best is None or cost<best[0]: best=(cost,comb)
    comb=best[1]
    ts=[a]+[cand[j][2] for j in comb]
    out[li]=[round(t,2) for t in ts]
    print(li,[(p,round(t,2)) for p,t in zip(ph,ts)],round(b,2))
json.dump({'lines':LB,'phr':out},open('align.json','w'),ensure_ascii=False)
