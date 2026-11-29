import numpy as np, subprocess, json, glob
from scipy.io import wavfile
SR=48000; D='meta/corpora/oculus-audio-pack/ogg/'
def load(path):
    out=subprocess.run(['ffmpeg','-loglevel','error','-i',path,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(out,np.float32).reshape(-1,2)
def S(name,k=1): 
    f=sorted(glob.glob(D+name+'_*.ogg')); return load(f[min(k,len(f))-1])
TL=json.load(open('../clipR1/tl.json')); st=lambda i:TL[i]['t0']-0.06
DUR=73.5; out=np.zeros((int(SR*DUR),2),np.float32)
def put(t,a,g,maxlen=None,fade=.3):
    a=a.copy()
    if maxlen: a=a[:int(SR*maxlen)]; f=min(len(a),int(SR*fade)); a[-f:]*=np.linspace(1,0,f)[:,None]
    a/=max(1e-6,np.abs(a).max())
    i=int(t*SR); e=min(len(out),i+len(a)); out[i:e]+=a[:e-i]*g
put(0.85,S('TOONBoing_BounceCartoony',2),.25)
put(st(2),S('WATRPlmb_FaucetWaterRun_LOOP'),.14,TL[2]['t1']-st(2)+.2,.6)
put(st(4)+.4,S('SWSH_Swoosh',2),.3)
put(st(5)+.1,S('PAPRHndl_BookPageTurns'),.22,1.2)
put(st(7)-.15,S('WHSH_WhooshMedium'),.35)
put(st(7)+.2,S('CLOCKTick_ClockCreepy'),.16,3.2,.5)
put(st(8)-.15,S('WHSH_WhooshSmall'),.32)
put(st(9)-.1,S('SWSH_Swoosh',3),.3)
for k in range(4): put(st(11)+.6+k*.3,S('PAPRImpt_PaperBallDrop',k%3+1),.14)
put(TL[11]['t1']-.3,S('OBJBook_BookClose'),.25)
put(st(12)-.1,S('WHSH_WhooshSmall',2),.25)
put(st(12)+.2,S('PAPRHndl_BookPageTurns',2),.18,1.0)
put(st(14)+.05,S('PAPRHndl_BookPageTurns',3),.18,1.0)
put(TL[17]['t1']-.3,S('SWSH_Swoosh',4),.18)
put(st(18)+.1,S('PAPRHndl_PaperCrumple'),.12,.9)
put(st(18)+2.25,S('OBJBook_BookClose',2),.28)
put(st(18)+2.75,S('MECHSwtch_SwitchSmallOff'),.22)
# rain ambience for night part
rain=S('RAINInt_ForestCabinRain_LOOP'); rain=np.tile(rain,(int(40*SR/len(rain))+2,1))[:int((72.5-st(10))*SR)]
f=int(SR*2); rain[:f]*=np.linspace(0,1,f)[:,None]; rain[-f:]*=np.linspace(1,0,f)[:,None]
rain/=np.abs(rain).max(); i=int(st(10)*SR); out[i:i+len(rain)]+=rain*.07
wavfile.write('sfx2.wav',SR,out); print('ok')
