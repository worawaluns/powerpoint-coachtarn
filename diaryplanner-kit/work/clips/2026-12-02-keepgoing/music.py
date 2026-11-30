import numpy as np, subprocess, os, math
SR=48000; P='../meta-open-sound/systems/instruments/meta-piano/ogg/'
_c={}
def load(path):
    if path not in _c:
        raw=subprocess.run(['ffmpeg','-loglevel','error','-i',path,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout
        _c[path]=np.frombuffer(raw,np.float32).reshape(-1,2).copy()
    return _c[path]
NAMES=['C','Cs','D','Ds','E','F','Fs','G','Gs','A','As','B']
def nn(n):  # 'C4' -> midi
    name,o=n[:-1],int(n[-1]); return 12*(o+1)+NAMES.index(name)
def sample(m,vel):
    name=NAMES[m%12]; o=m//12-1
    p=f'{P}INSPiano_Vel0{vel}_{name}{o}_01.ogg'
    return load(p)
DUR=71.2; out=np.zeros((int(SR*(DUR+4)),2),np.float32)
def note(t,m,vel,amp=1.0,length=3.0):
    s=sample(m,vel); n=min(len(s),int(SR*length)); seg=s[:n].copy()
    fade=int(SR*0.6); seg[-fade:]*=np.linspace(1,0,fade)[:,None]
    i=int(t*SR); n=min(n,len(out)-i)
    if n>0: out[i:i+n]+=seg[:n]*amp
BPM=70; B=60/BPM; BAR=4*B
CH={'C':['C3','G3','C4','E4','G4'],'Am':['A2','E3','A3','C4','E4'],'F':['F2','C3','F3','A3','C4'],'G':['G2','D3','G3','B3','D4'],
    'Em':['E2','B2','E3','G3','B3'],'Cadd9':['C3','G3','D4','E4','G4'],'Dm':['D3','A3','D4','F4','A4']}
def sec(t):
    for a,b,k in [(0,11.2,'A'),(11.2,23.9,'B'),(23.9,34.4,'C'),(34.4,53.75,'D'),(53.75,61.24,'E'),(61.24,64.98,'F'),(64.98,99,'G')]:
        if a<=t<b: return k
PROG={'A':['Am','F','C','G'],'B':['F','C','G','Am'],'C':['C','G','Am','F'],'D':['F','G','Em','Am'],'E':['F','G','C','C'],'F':['Am','F'],'G':['Cadd9','Cadd9']}
MEL={'E':[('E5',0),('G5',1),('A5',2),('G5',3)],'C':[('E5',0),('D5',2)]}
t=0.0; idx={}
while t<DUR-1.0:
    k=sec(t); i=idx.get(k,0); idx[k]=i+1; ch=CH[PROG[k][i%len(PROG[k])]]; ms=[nn(x) for x in ch]
    if k in ('A','F'):
        note(t,ms[0],1,0.55,BAR+1.5); note(t+B*0.02,ms[2],1,0.4,BAR+1); note(t+B*2,ms[4],1,0.35,2.5)
    elif k=='B':
        note(t,ms[0],2,0.5,BAR+1)
        for j,q in enumerate([1,2,3,4,3,2,3,4]): note(t+j*B/2,ms[q],1 if j%2 else 2,0.33,1.8)
    elif k=='C':
        note(t,ms[0],2,0.55,BAR+1)
        for j,q in enumerate([1,2,3,4,3,4,2,3]): note(t+j*B/2,ms[q],2,0.34,1.6)
    elif k=='D':
        note(t,ms[0],2,0.5,BAR+1)
        for j,q in enumerate([2,3,4,3]): note(t+j*B,ms[q],1,0.36,2.2)
    elif k=='E':
        note(t,ms[0],3,0.55,BAR+1)
        for j,q in enumerate([1,2,3,4,3,4,2,4]): note(t+j*B/2,ms[q],2,0.34,1.6)
        for n_,b_ in MEL['E']: note(t+b_*B,nn(n_),2,0.4,2.0)
    elif k=='G':
        note(t,ms[0],2,0.5,BAR+3)
        for j,q in enumerate([1,2,3,4]): note(t+j*B*0.75,ms[q],1,0.35,4.0)
        if t>DUR-5: note(t+3*B,nn('C5'),2,0.35,4.5)
    t+=BAR
# end: final sustained C chord
for x in ['C3','G3','C4','E4','G4']: note(DUR-4.2,nn(x),2,0.42,5.0)
for x in ['C3','G3','E4','G4','C5']: note(DUR-2.0,nn(x),2,0.5,2.2)
out=out[:int(SR*DUR)]
fade=int(SR*0.6); out[-fade:]*=np.linspace(1,0,fade)[:,None]
out/=np.abs(out).max()+1e-9; out*=0.9
out.astype(np.float32).tofile('snd/music.f32')
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(SR),'-ac','2','-i','snd/music.f32','-af','aecho=0.8:0.6:60|120:0.25|0.15,lowpass=f=9000','snd/music.wav'],check=True)
print('music ok', len(out)/SR)
