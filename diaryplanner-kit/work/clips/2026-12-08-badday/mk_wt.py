import json
a=json.load(open('align.json')); S=a['character_start_times_seconds']
TL=json.load(open('tl.json')); WD=json.load(open('words.json'))
ns=lambda x:x.replace(' ','').replace('9ใน10','เก้าในสิบ').replace('9','เก้า').replace('10','สิบ')
for L,w in zip(TL['lines'],WD):
    txt=L['text']; pos=[k for k,ch in enumerate(txt) if ch!=' ']
    p=0; wt=[]
    for word in w['words']:
        n=len(ns(word)); assert ns(txt)[p:p+n]==ns(word),(L['i'],word)
        wt.append(round(S[L['cs']+pos[p]],3)); p+=n
    L['wt']=wt; L['nw']=len(wt)
json.dump(TL,open('tl.json','w'),ensure_ascii=False,indent=0); print('ok', sum(L['nw'] for L in TL['lines']))
