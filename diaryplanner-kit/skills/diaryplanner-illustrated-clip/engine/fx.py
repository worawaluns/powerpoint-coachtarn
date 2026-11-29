# post-processing look: grade, light leaks, glow, vignette, animated grain, dust, flicker
import numpy as np, math
from PIL import Image, ImageFilter
W,H=1080,1920
rng=np.random.default_rng(7)
# grain tiles (half res, upscaled -> 2px grain)
GR=[np.asarray(Image.fromarray((rng.normal(128,34,(H//2,W//2))).clip(0,255).astype('uint8')).resize((W,H),Image.BILINEAR)).astype(np.int16)-128 for _ in range(8)]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
d=np.sqrt(((xx-W/2)/(W*.62))**2+((yy-H/2)/(H*.62))**2)
VIG=(1-0.42*np.clip(d-0.35,0,1)**1.4)[...,None].astype(np.float32)
def blob(w,h,col,sig):
    g=np.exp(-(((np.mgrid[0:h,0:w][1]-w/2)/sig)**2+((np.mgrid[0:h,0:w][0]-h/2)/sig)**2)/2)
    return (g[...,None]*np.array(col,np.float32)).astype(np.float32)
LEAK1=blob(1400,1400,(255,150,70),330)   # warm orange
LEAK2=blob(1200,1200,(255,120,150),300)  # pink
_x=np.linspace(0,1,256);_s=_x*_x*(3-2*_x)
LUT=np.clip(255*(0.62*_x+0.38*_s),0,255).astype(np.float32)
def screen_add(f,leak,cx,cy,a):
    h,w=leak.shape[:2];x0=int(cx-w/2);y0=int(cy-h/2)
    xa,ya=max(0,x0),max(0,y0);xb,yb=min(W,x0+w),min(H,y0+h)
    if xb<=xa or yb<=ya:return
    L=leak[ya-y0:yb-y0,xa-x0:xb-x0]*a
    sub=f[ya:yb,xa:xb]; f[ya:yb,xa:xb]=255-(255-sub)*(255-L)/255
def look(img,t,fi,warm=1.0,leak=1.0,night=False):
    f=np.asarray(img).astype(np.float32)
    # glow: blurred highlights added softly
    small=img.resize((W//6,H//6),Image.BILINEAR).filter(ImageFilter.GaussianBlur(6)).resize((W,H),Image.BILINEAR)
    g=np.asarray(small).astype(np.float32); f=f+np.clip(g-185,0,None)*0.35
    f=LUT[np.clip(f,0,255).astype(np.uint8)]
    # warm grade
    m=f.mean(2,keepdims=True); f=m+(f-m)*1.12
    f=f*np.array([1.03,1.0,0.95 if not night else 1.0],np.float32)+np.array([3,1,-2],np.float32)*warm
    # light leaks drifting
    a1=leak*(0.32+0.12*math.sin(t*0.9)); a2=leak*(0.22+0.10*math.sin(t*0.6+1.3))
    screen_add(f,LEAK1,60+380*math.sin(t*0.45),300+420*math.sin(t*0.33),a1)
    screen_add(f,LEAK2,W-40-360*math.sin(t*0.4+2),H-420+380*math.sin(t*0.29),a2)
    f*=VIG
    # flicker on twos
    k=fi//2; f*=1+0.012*math.sin(k*12.9898)%1*0+0.010*((k*7919%13)/13-0.5)
    # grain on twos
    f+=GR[k%8][...,None]*0.2
    out=np.clip(f,0,255).astype(np.uint8)
    # dust specks
    r=np.random.default_rng(k)
    for _ in range(r.integers(0,4)):
        x,y=r.integers(0,W-4),r.integers(0,H-4);s=r.integers(1,4)
        out[y:y+s,x:x+s]=np.minimum(255,out[y:y+s,x:x+s].astype(int)+r.integers(40,110))
    return Image.fromarray(out)
