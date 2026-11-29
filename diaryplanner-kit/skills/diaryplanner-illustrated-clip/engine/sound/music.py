import numpy as np, subprocess, io, random
from scipy.io import wavfile
SR=48000; P='meta/systems/instruments/meta-piano/ogg/'
def load(path):
    out=subprocess.run(['ffmpeg','-loglevel','error','-i',path,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(out,np.float32).reshape(-1,2)
_c={}
def note(n,vel):
    k=(n,vel)
    if k not in _c: _c[k]=load(f'{P}INSPiano_Vel0{vel}_{n}_01.ogg')
    return _c[k]
DUR=73.5; mix=np.zeros((int(SR*DUR),2),np.float32)
def put(t,n,vel=1,g=1.0,length=4.0):
    s=note(n,vel)[:int(SR*length)].copy(); L=len(s)
    fade=min(L,int(SR*.6)); s[-fade:]*=np.linspace(1,0,fade)[:,None]
    i=int(t*SR); e=min(len(mix),i+L); mix[i:e]+=s[:e-i]*g
random.seed(4)
def arp(t0,t1,chords,step,vel,g,bass=True,top=None):
    t=t0; ci=0
    while t<t1:
        ch=chords[ci%len(chords)]
        if bass: put(t,ch[0],min(vel+1,4),g*0.9,6)
        for j,n in enumerate(ch[1:]):
            tt=t+step*(j+1)
            if tt<t1: put(tt+random.uniform(-.015,.015),n,vel,g*random.uniform(.85,1.0),4)
        if top and ci%2==1 and t+step*4<t1: put(t+step*3.5,top[ci//2%len(top)],vel,g*.8,4)
        t+=step*len(ch)+step; ci+=1
# A: melancholic loop 0-21.5 (Am F C G) slow
A=[['A2','E3','A3','C4','E4'],['F2','C3','F3','A3','C4'],['C3','G3','C4','E4','G4'],['G2','D3','G3','B3','D4']]
arp(0.3,21.4,A,0.42,1,0.55,top=['E5','C5','D5','B4'])
# B: tension 21.5-25, low pulse like heartbeat
t=21.6
while t<24.9:
    put(t,'A1',2,0.6,1.2); put(t+.22,'A1',1,0.35,1.0); t+=0.85
put(21.6,'E3',1,.3,4); put(21.6,'F3',1,.25,4)
# near silence during group 2 (25-29.8): single soft notes
for tt,n in ((25.2,'E4'),(26.7,'C4'),(28.2,'A3')): put(tt,n,1,.35,5)
# C: warm 29.9-72 (C G Am F), brighter, slightly faster
C=[['C3','G3','C4','E4','G4'],['G2','D3','G3','B3','D4'],['A2','E3','A3','C4','E4'],['F2','C3','F3','A3','C4']]
arp(29.9,63.8,C,0.36,1,0.6,top=['G5','E5','D5','C5'])
arp(64.0,69.5,[['F2','C3','F3','A3','C4'],['G2','D3','G3','B3','D4']],0.45,1,0.5)
put(69.6,'C3',2,.7,4); put(69.6,'G3',1,.5,4); put(69.75,'C4',1,.5,4); put(69.9,'E4',1,.5,4); put(70.05,'G4',1,.45,4); put(70.25,'C5',1,.45,4)
# master
mix/= max(1e-6,np.abs(mix).max())/0.8
fi=int(SR*1.0); mix[:fi]*=np.linspace(0,1,fi)[:,None]
fo=int(SR*2.0); mix[-fo:]*=np.linspace(1,0,fo)[:,None]
wavfile.write('music.wav',SR,mix)
print('ok')
