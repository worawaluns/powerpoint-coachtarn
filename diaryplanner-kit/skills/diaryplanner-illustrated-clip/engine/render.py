import math, json, os, sys
from PIL import Image, ImageDraw, ImageFilter
from fx import look
W,H=1080,1920; FPS=24
TL=json.load(open('tl.json')); DUR=TL['duration']; LN=TL['lines']
ST=lambda i:LN[i]['start']; EN=lambda i:LN[i]['end']
A={}
def asset(n):
    if n not in A:
        p=n+'.png' if '/' in n else f'a/{n}.png'
        im=Image.open(p).convert('RGBA')
        if p.startswith('a/'):
            al=im.getchannel('A').point(lambda v:255 if v>90 else 0).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1)); im.putalpha(al)
        A[n]=im
    return A[n]
SC={}
TINT=None
def scaled(n,sx,sy):
    k=(n,round(sx,3),round(sy,3),TINT)
    if k not in SC:
        im=asset(n)
        if TINT and n.startswith(('r_','c_','f_')):
            al=im.getchannel('A'); im=Image.blend(im.convert('RGB'),Image.new('RGB',im.size,TINT),.09).convert('RGBA'); im.putalpha(al)
        SC[k]=im.resize((max(1,round(im.width*sx)),max(1,round(im.height*sy))),Image.BILINEAR)
        if len(SC)>300: SC.pop(next(iter(SC)))
    return SC[k]
clamp=lambda x,a=0,b=1:max(a,min(b,x))
eoc=lambda u:1-(1-u)**3
def eio(u): return 4*u*u*u if u<.5 else 1-(-2*u+2)**3/2
def spring(t,t0,d=.45):
    """0->1 overshoot settle; returns (scale, squash) """
    u=(t-t0)/d
    if u<=0: return 0,0
    if u>=1: return 1,0
    s=1-math.exp(-6*u)*math.cos(10*u)
    sq=math.exp(-5*u)*math.sin(12*u)
    return s,sq
def bump(t,t0,d=.35):
    u=(t-t0)/d
    return 0 if u<0 or u>1 else math.sin(u*math.pi)*(1-u)
def hsh(n):
    n=(n*2654435761)&0xffffffff; return ((n^(n>>13))*1274126177&0xffffffff)/4294967296
def boil(fi,seed,amp=2.0):
    k=fi//2; return (hsh(k*31+seed)*2-1)*amp,(hsh(k*17+seed*7)*2-1)*amp
def paste_clip(cv,img,x,y):
    x0,y0=max(0,x),max(0,y); x1,y1=min(W,x+img.width),min(H,y+img.height)
    if x1<=x0 or y1<=y0: return
    cv.alpha_composite(img.crop((x0-x,y0-y,x1-x,y1-y)),(x0,y0))
def place(cv,n,cx,by,h,fi=0,seed=0,t=0,sx=1,sy=1,rot=0,alpha=1,anchor='bottom',flip=False,breath=.012,sway=0,shadow=False):
    """Characters: pivot at bottom centre. sway=deg amplitude idle rocking."""
    im=asset(n); s=h/im.height
    if s<=0.01 or alpha<=0: return
    b=1+breath*math.sin(t*2*math.pi/2.4+seed)
    rot=rot+sway*math.sin(t*1.6+seed*1.7)
    img=scaled(n,s*sx*(2-b)**.5,s*sy*b)
    if flip: img=img.transpose(Image.FLIP_LEFT_RIGHT)
    w0,h0=img.size
    if abs(rot)>0.05:
        # rotate around bottom-centre (or centre)
        pad=Image.new('RGBA',(w0,h0*2) if anchor=='bottom' else (w0,h0),(0,0,0,0)); pad.paste(img,(0,0))
        img=pad.rotate(rot,resample=Image.BICUBIC,expand=True)
    if alpha<1:
        a=img.getchannel('A').point(lambda v:int(v*alpha)); img=img.copy(); img.putalpha(a)
    dx,dy=boil(fi,seed)
    if shadow and anchor=='bottom' and by<H+20:
        sh=Image.new('RGBA',(int(w0*1.1),60),(0,0,0,0)); ImageDraw.Draw(sh).ellipse((0,10,sh.width,50),fill=(70,40,20,70)); sh=sh.filter(ImageFilter.GaussianBlur(10))
        paste_clip(cv,sh,round(cx-sh.width/2),round(by-34))
    x=round(cx-img.width/2+dx)
    y=round((by-img.height/2 if (anchor=='bottom' and abs(rot)>0.05) else (by-img.height if anchor=='bottom' else by-img.height/2))+dy)
    paste_clip(cv,img,x,y)
def bg(cv,n,t,t0,t1,pan=(0,1),zoom=(1.0,1.06)):
    im=asset('bg/'+n); u=eio(clamp((t-t0)/max(.01,t1-t0)))
    z=zoom[0]+(zoom[1]-zoom[0])*u; cw,ch=W/z,H/z
    oy=(im.height-ch)*(pan[0]+(pan[1]-pan[0])*u); ox=(im.width-cw)/2
    cv.paste(im.crop((round(ox),round(oy),round(ox+cw),round(oy+ch))).resize((W,H),Image.BILINEAR),(0,0))
def bgblur(cv,n,t,t0,t1,zoom=(1.5,1.6),cy=.5):
    key='bgb/'+n
    if key not in A:
        im=asset('bg/'+n); A[key]=im.resize((im.width//3,im.height//3)).filter(ImageFilter.GaussianBlur(4)).resize(im.size,Image.BILINEAR)
    im=A[key]; u=eio(clamp((t-t0)/max(.01,t1-t0))); z=zoom[0]+(zoom[1]-zoom[0])*u
    cw,ch=W/z,H/z; ox=(im.width-cw)/2; oy=(im.height-ch)*cy
    cv.paste(im.crop((round(ox),round(oy),round(ox+cw),round(oy+ch))).resize((W,H),Image.BILINEAR),(0,0))
def slide(t,t0,frm,to,d=.5):
    s,sq=spring(t,t0,d); return frm+(to-frm)*s, sq, s>0
def mkgrain():
    import random; random.seed(3)
    g=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(g)
    for _ in range(9000):
        x,y=random.randrange(W),random.randrange(H); r=random.choice([1,1,2])
        c=(255,255,255,random.randrange(40,110)) if random.random()<.6 else (160,90,40,random.randrange(20,60))
        d.ellipse((x,y,x+r,y+r),fill=c)
    return g
PAPER=mkgrain()
def paper(cv,t,col=(251,239,214),rays=True,rc=(255,226,156)):
    d=ImageDraw.Draw(cv); d.rectangle((0,0,W,H),fill=col)
    if rays:
        cx,cy=540,900
        for i in range(16):
            a0=i/16*2*math.pi+t*.18; a1=a0+math.pi/32
            d.polygon([(cx,cy),(cx+2600*math.cos(a0),cy+2600*math.sin(a0)),(cx+2600*math.cos(a1),cy+2600*math.sin(a1))],fill=rc)
    cv.alpha_composite(PAPER)
def dim(cv,a,hole=None):
    ov=Image.new('L',(W,H),int(255*a))
    if hole:
        cx,cy,r=hole; m=Image.new('L',(W,H),0); ImageDraw.Draw(m).ellipse((cx-r,cy-r,cx+r,cy+r),fill=255); m=m.filter(ImageFilter.GaussianBlur(50))
        ov=Image.composite(Image.new('L',(W,H),0),ov,m)
    layer=Image.new('RGBA',(W,H),(120,78,48,255)); layer.putalpha(ov); cv.alpha_composite(layer)
def glowspot(cv,x,y,r,a,col=(255,236,170)):
    if a<=0: return
    g=Image.new('L',(W,H),0); ImageDraw.Draw(g).ellipse((x-r,y-r,x+r,y+r),fill=int(255*a)); g=g.filter(ImageFilter.GaussianBlur(r*.45))
    layer=Image.new('RGBA',(W,H),col+(255,)); layer.putalpha(g); cv.alpha_composite(layer)
def steam(cv,x,y,t,a=1):
    d=ImageDraw.Draw(cv)
    for k in range(3):
        pts=[(x+(k-1)*34+10*math.sin(j*.7-t*7+k),y-j*12-(t*30%12)) for j in range(10)]
        d.line(pts,fill=(255,255,255,int(230*a)),width=7,joint='curve')
def squiggle(cv,x,y,w,u,col=(196,70,27)):
    if u<=0: return
    d=ImageDraw.Draw(cv); n=int(24*u)+1
    pts=[(x+w*u*j/n,y+8*math.sin(j*1.3)) for j in range(n+1)]
    d.line(pts,fill=col,width=8,joint='curve')
def floaters(cv,t,fi,items,t0=0):
    for k,(n,x,y,h,ph) in enumerate(items):
        s,sq=spring(t,t0+ph,.5)
        if s<=0: continue
        tw=1+.08*math.sin(t*5+k*1.7)
        yy=y-16*math.sin(t*2.1+k)-(t-t0-ph)*10
        place(cv,n,x+10*math.sin(t*1.3+k),yy,h=h*s*tw,fi=fi,seed=50+k,t=t,rot=10*math.sin(t*1.4+k),anchor='center',breath=0,sx=1+sq*.2,sy=1-sq*.2)
# ---------- captions (word-chunk states) ----------
CAP={}
def cap_state(i,t):
    L=LN[i]; m=json.load(open(f'cap3/l{i}.json')) if i not in CAP else CAP[i]; CAP[i]=m
    n=m['n']; lens=m['lens']; tot=sum(lens); span=(L['end']-L['start'])*.78
    el=t-L['start']-.08; acc=0; k=0; times=[]
    for j,l in enumerate(lens):
        times.append(L['start']+.08+span*acc/tot); acc+=l
    k=sum(1 for x in times if x<=t)
    return k,times
CAPTOP=[False]
CI={}
def capimg(i,k,kind='s'):
    if (i,k,kind) not in CI: CI[(i,k,kind)]=Image.open(f'cap3/l{i}_{kind}{k}.png').convert('RGBA')
    return CI[(i,k,kind)]
def sameshot(t1,t2):
    return not any(t1<bb<=t2 for bb in B)
CO={}
def cardonly(i,k,size):
    key=(i,k,size)
    if key not in CO:
        p=f'cap3/l{i}_c{k}.png'
        try: im=Image.open(p).convert('RGBA')
        except Exception: CO[key]=None; return None
        CO[key]=im.resize(size,Image.BILINEAR) if im.size!=size else im
    return CO[key]
def caption(cv,t,cy):
    for i,L in enumerate(LN):
        nxt=LN[i+1]['start'] if i+1<len(LN) else 99
        cont_next = i+1<len(LN) and nxt-L['end']<.35 and sameshot(L['end'],nxt)
        cont_prev = i>1 and not LN[i-1].get('hide') and L['start']-LN[i-1]['end']<.35 and sameshot(LN[i-1]['end'],L['start'])
        endt=min(L['end']+.15,nxt-.12) if nxt-L['end']>.3 else nxt-.02
        if cont_next: endt=nxt-.001
        for bb in B:
            if L['end']-.4<bb<=nxt+.01: endt=min(endt,bb-.1)
        st=L['start']-.02
        if False: pass
        if any(abs(L['start']-.07-b)<.01 for b in B): st=L['start']+.07
        if i==13: endt=min(endt,47.75)
        if L.get('hide') or not (st<=t<=endt): continue
        k,times=cap_state(i,t); k=max(1,k); n=CAP[i]['n']
        img=capimg(i,k); fin=capimg(i,n)
        if k>1:
            dt=t-times[k-1]
            if dt<.05:   # card grows (no new text yet)
                img=capimg(i,k,'g')
            elif dt<.13:  # new row text fades in on the solid card
                u=clamp((dt-.05)/.08); g=capimg(i,k,'g'); base=g.copy()
                cur=img.copy(); cur.putalpha(cur.getchannel('A').point(lambda v:int(v*u))); base.alpha_composite(cur); img=base
        s,sq=spring(t,st,.28)
        if cont_prev: s,sq=1,0
        if s<=0: return
        last=times[k-1] if k else L['start']
        pk=bump(t,last,.18)*.03
        sc=(.6+.4*s)*(1+pk)
        out=clamp((endt-t)/.1); tout=1
        if cont_next: out,tout=1,1
        if tout<1 and k>=1:
            g=capimg(i,1,'g') if False else None
        sc=(.9+.1*s)*(1+pk)*(.85+.15*out)
        img=img.resize((round(img.width*sc*(1+sq*.05)),round(img.height*sc*(1-sq*.05))),Image.BILINEAR)
        out=clamp((endt-t)/.1); tout=1
        if cont_next: out,tout=1,1
        if tout<1 and k>=1:
            g=capimg(i,1,'g') if False else None
        if tout<1:
            co=cardonly(i,k,img.size)
            if co is not None:
                tx=img.copy(); tx.putalpha(img.getchannel('A').point(lambda v:int(v*tout)))
                base=co.copy(); base.alpha_composite(tx); img=base
        oa=clamp((endt-t)/.035)
        if s<1 or oa<1:
            a=img.getchannel('A').point(lambda v:int(v*clamp(s*6)*oa)); img.putalpha(a)
        ytop=(cy-110) if cy<960 else (cy+110-round(fin.height*sc))
        CAPTOP[0]=cy<960
        paste_clip(cv,img,round(540-img.width/2),round(ytop+(1-s)*20))
        return
def keytime(i):
    k,times=cap_state(i,LN[i]['start'])
    m=CAP[i]
    # key chunk index: first chunk that renders highlighted -> approximate by key position: use last chunk containing key ~ take chunk with max len near end
    return times[max(0,len(times)-1)]
# ---------- shots ----------
DUR=50.7
B=[0]+[ST(i)-.07 for i in range(1,13)]+[DUR+1]
def shot_of(t):
    for j in range(len(B)-1):
        if B[j]<=t<B[j+1]: return j
    return len(B)-2
# camera per shot: (z0,z1,(cx0,cy0),(cx1,cy1),rot0,rot1)
CAM0={0:(1.14,1.0,(540,980),(540,940),-1.2,0),1:(1.0,1.07,(520,1000),(560,960),0,.4),2:(1.04,1.12,(520,980),(470,940),.3,-.3),
     3:(1.0,1.08,(540,1000),(600,960),0,-.4),4:(1.05,1.12,(540,900),(540,860),.4,0),5:(1.0,1.07,(560,1000),(520,960),0,.3),
     6:(1.05,1.13,(560,900),(560,860),0,0),7:(1.0,1.06,(560,1000),(520,980),-.3,.2),8:(1.06,1.0,(540,980),(540,960),.8,0),
     9:(1.02,1.09,(600,1000),(560,980),0,.5),10:(1.0,1.08,(540,1000),(620,1060),0,0),11:(1.10,1.0,(540,980),(540,960),0,0),
     12:(1.0,1.07,(540,940),(540,900),0,0)}
CAM={0:(1.06,1.0,(540,960),(540,940),-1.0,0),1:(1.0,1.1,(520,1000),(560,950),0,.5),2:(1.04,1.12,(540,1000),(520,940),.3,-.2),
     3:(1.0,1.1,(540,1000),(600,950),0,-.5),4:(1.02,1.2,(500,1000),(360,820),0,.3),5:(1.0,1.08,(560,1000),(570,960),0,.4),
     6:(1.1,1.0,(560,900),(560,900),0,0),7:(1.0,1.09,(560,1000),(520,970),-.3,.3),8:(1.1,1.0,(540,980),(540,960),.8,0),
     9:(1.0,1.1,(600,1000),(560,970),0,.5),10:(1.0,1.14,(540,1000),(540,1080),0,0),11:(1.12,1.0,(540,980),(540,960),0,0),
     12:(1.0,1.08,(540,940),(540,900),0,0)}
def camera(img,t,j):
    z0,z1,c0,c1,r0,r1=CAM.get(j,(1,1.04,(540,960),(540,960),0,0))
    u=eio(clamp((t-B[j])/max(.1,B[j+1]-B[j])))
    z=z0+(z1-z0)*u; cx=c0[0]+(c1[0]-c0[0])*u; cy=c0[1]+(c1[1]-c0[1])*u; r=r0+(r1-r0)*u
    # entry punch + handheld drift
    z*=1+.05*(1-eoc(clamp((t-B[j])/.35)))
    for i,L in enumerate(LN):
        if not L.get('hide'): z*=1+.03*bump(t,keyT[i],.4)
    cx+=6*math.sin(t*.9)+3*math.sin(t*2.3); cy+=5*math.sin(t*.7+1)+3*math.cos(t*2.1); r+=.25*math.sin(t*.8)
    z=max(z,1.0)*1.045+abs(math.sin(math.radians(r)))*1.9
    mx=540*(1-1/z)*.92; my=960*(1-1/z)*.92
    cx=min(max(cx,540-mx),540+mx); cy=min(max(cy,960-my),960+my)
    a=math.radians(r); ca,sa=math.cos(a)/z,math.sin(a)/z
    # output (x,y) -> input: centre maps to (cx,cy)
    A_=ca; B_=-sa; C_=cx-ca*540+sa*960
    D_=sa; E_=ca; F_=cy-sa*540-ca*960
    return img.transform((W,H),Image.AFFINE,(A_,B_,C_,D_,E_,F_),resample=Image.BILINEAR)
import numpy as np
def whip(img,t,j):
    d_in=t-B[j]; d_out=B[j+1]-t if j+1<len(B) else 9
    if j==0 or (d_in>.07 and d_out>.05): return img
    k=(1-d_in/.07) if d_in<=.07 else (1-d_out/.05)
    dirn=1 if j%2 else -1
    sh=int(dirn*k*30*(1 if d_in<=.07 else -1))
    a=np.asarray(img).astype(np.float32); acc=np.zeros_like(a); n=7
    for q in range(n): acc+=np.roll(a,int(sh*q/n)+sh//2,axis=1)
    out=acc/n
    out=np.clip(out*(1-.15*k)+np.array([255,244,216],np.float32)*.15*k,0,255)  # warm flash
    return Image.fromarray(out.astype(np.uint8))
keyT={}
def setup_keys():
    for i,L in enumerate(LN):
        if L.get('hide'): keyT[i]=-9;continue
        m=json.load(open(f'cap3/l{i}.json')); CAP[i]=m
        # highlighted chunk = find from png? use chunks.json
    C=json.load(open('chunks.json'))
    for i,rows in C.items():
        i=int(i); L=LN[i]; chunks=[c for r in rows for c in r.split('|')]
        key=L['key']; full=''.join(chunks); ks=full.find(key); off=0; idx=0
        for j,c in enumerate(chunks):
            if off<=ks<off+len(c): idx=j;break
            off+=len(c)
        k,times=cap_state(i,L['start']); keyT[i]=times[min(idx,len(times)-1)]
setup_keys()
def frame(fi):
    t=fi/FPS; cv=Image.new('RGBA',(W,H),(0,0,0,255)); j=shot_of(t); t0=B[j]
    capy=1460; night=False
    if j==0:   # hook
        global TINT; TINT=None
        paper(cv,t)
        floaters(cv,t,fi,[('p_heart1',330,1100,100,1.15),('p_star2',750,1080,90,1.2),('p_heart3',540,960,90,1.25),('p_star1',130,820,110,.3),('p_heart1',950,840,120,.4),('p_star2',130,1250,90,.5),('p_heart3',950,1260,110,.55),('p_star4',960,1020,80,.6),('p_heart2',110,1030,80,.65)])
        s1,q1=spring(t,-.3,.45); place(cv,'cap/t1',540,470,h=asset('cap/t1').height*(.8+.2*s1),anchor='center',alpha=clamp(s1*2),fi=fi,seed=3,t=t,breath=0,sx=1+q1*.15,sy=1-q1*.15)
        s2,q2=spring(t,-.2,.45); pk=1+.1*bump(t,1.25,.4)
        if s2>0: place(cv,'cap/t2',540,610,h=asset('cap/t2').height*(.6+.4*s2)*pk,anchor='center',fi=fi,seed=4,t=t,breath=0,sx=1+q2*.18,sy=1-q2*.18,rot=-2+1.5*math.sin(t*2))
        hop=abs(math.sin((t-.35)*math.pi*1.6)) if t>.35 else 0; land=max(0,1-hop*4)
        crouch=.06*bump(t,.15,.25)
        place(cv,'r_cheer',540,1990-hop*60,h=1000,fi=fi,seed=1,t=t,sx=1+.05*land*(t>.35)+crouch,sy=1-.05*land*(t>.35)-crouch,sway=1.2)
    elif j==1:  # interview wide
        TINT=(242,200,150); bg(cv,'interview',t,t0,B[j+1],pan=(.2,.35))
        si=spring(t,keyT[1],.35); place(cv,'c_interviewer_s' if t>=keyT[1] else 'c_interviewer',290,1900,h=1150,fi=fi,seed=11,t=t,sway=.8,shadow=True,sx=1+si[1]*.1,sy=1-si[1]*.1,rot=2*clamp((t-keyT[1])/.3))
        x,sq,v=slide(t,t0+.05,1300,790); place(cv,'r_stand',x,1910,h=1130,fi=fi,seed=12,t=t,sx=1+sq*.15,sy=1-sq*.15,sway=1.0,rot=-2*bump(t,keyT[1],.5))
        floaters(cv,t,fi,[('p_heart2',300,560,90,keyT[1]-t0),('p_star3',420,500,70,keyT[1]-t0+.2),('p_heart4',190,520,70,keyT[1]-t0+.4)],t0=t0)
    elif j==2:
        TINT=(242,200,150)
        bg(cv,'interview',t,t0,B[j+1],pan=(.35,.3),zoom=(1.04,1.12))
        place(cv,'c_interviewer_s',290,1900,h=1150,fi=fi,seed=11,t=t,sway=.8,shadow=True,sy=1+.03*bump(t,keyT[2],.4),rot=2)
        place(cv,'r_stand',790,1910,h=1130,fi=fi,seed=12,t=t,sway=1.0,shadow=True)
        floaters(cv,t,fi,[('p_heart2',300,640,90,.2),('p_heart4',380,580,70,.45),('p_heart1',220,560,80,keyT[2]-t0),('p_star1',460,700,70,keyT[2]-t0+.15)],t0=t0)
        capy=1460
    elif j==3:  # date wide
        TINT=(242,193,78); bg(cv,'cafe',t,t0,B[j+1],pan=(.5,.6)); glowspot(cv,540,250,380,.25+.08*math.sin(t*3))
        x,sq,v=slide(t,t0+.0,-300,310); place(cv,'c_date_s',x,1960,h=1330,fi=fi,seed=21,t=t,sx=1+sq*.1,sy=1-sq*.1,sway=.7,shadow=True)
        x2,sq2,v2=slide(t,t0+.25,1400,770); place(cv,'r_stand',x2,1960,h=1220,fi=fi,seed=22,t=t,sx=1+sq2*.1,sy=1-sq2*.1,sway=1.2,rot=-3*bump(t,keyT[3],.5))
        floaters(cv,t,fi,[('p_heart2',540,520,90,keyT[3]-t0-.3),('p_heart4',470,600,70,keyT[3]-t0),('p_heart1',610,450,80,keyT[3]-t0+.25)],t0=t0)
    elif j==4:
        TINT=(242,193,78)
        bg(cv,'cafe',t,t0,B[j+1],pan=(.6,.55),zoom=(1.03,1.1)); glowspot(cv,540,250,380,.25+.08*math.sin(t*3))
        place(cv,'c_date_s',310,1960,h=1330,fi=fi,seed=21,t=t,sway=.7,shadow=True,rot=2,sy=1+.03*bump(t,keyT[4],.4))
        place(cv,'r_stand',770,1960,h=1220,fi=fi,seed=22,t=t,sway=1.2,shadow=True)
        floaters(cv,t,fi,[('p_star1',150,620,90,keyT[4]-t0),('p_star2',440,560,70,keyT[4]-t0+.12),('p_heart1',600,480,90,1.6),('p_heart3',500,420,70,1.9)],t0=t0)
        capy=1460
    elif j==5:  # meeting wide
        TINT=(200,205,235); bg(cv,'meeting',t,t0,B[j+1],pan=(.3,.4))
        x,sq,v=slide(t,t0,-300,300); place(cv,'r_stand',x,1960,h=1250,fi=fi,seed=31,t=t,sx=1+sq*.12,sy=1-sq*.12,sway=1)
        s2,sq2=spring(t,t0+.3,.5); place(cv,'c_client',780,1960,h=1250*s2,fi=fi,seed=32,t=t,sx=1+sq2*.12,sy=1-sq2*.12,sway=.8,sy_=None) if False else place(cv,'c_client',slide(t,t0+.3,1400,780)[0],1960,h=1250,fi=fi,seed=32,t=t,sx=1+sq2*.12,sy=1-sq2*.12+.03*bump(t,keyT[5],.4),sway=.8)
        floaters(cv,t,fi,[('p_star1',780,560,90,keyT[5]-t0),('p_star4',890,640,70,keyT[5]-t0+.2)],t0=t0)
    elif j==6:  # client close
        TINT=(200,205,235); bg(cv,'meeting',t,t0,B[j+1],pan=(.3,.4),zoom=(1.08,1.12))
        capy=1460
        place(cv,'c_client',560,2350,h=2300,fi=fi,seed=32,t=t,sway=.6,sy=1+.025*bump(t,keyT[6],.45))
        floaters(cv,t,fi,[('p_star2',220,420,130,keyT[6]-t0),('p_star1',860,380,120,keyT[6]-t0+.15),('p_star3',800,760,90,keyT[6]-t0+.3)],t0=t0)
    elif j==7:  # class
        TINT=(232,149,90); bg(cv,'class',t,t0,B[j+1],pan=(.1,0))
        st_=spring(t,keyT[7]-.25,.35); place(cv,'c_teacher_s' if t>=keyT[7]-.25 else 'c_teacher',300,1980,h=1280,fi=fi,seed=41,t=t,sway=.7,shadow=True,sx=1+st_[1]*.1,sy=1-st_[1]*.1,rot=2*clamp((t-keyT[7]+.25)/.3))
        x,sq,v=slide(t,t0+.1,1400,790); place(cv,'r_stand',x,1980,h=1230,fi=fi,seed=42,t=t,sway=1,shadow=True,sx=1+sq*.1,sy=1-sq*.1)
        floaters(cv,t,fi,[('p_star1',330,560,90,keyT[7]-t0),('p_heart2',190,620,70,keyT[7]-t0+.15)],t0=t0)
        capy=420
    elif j==8:  # big grin
        TINT=(232,149,90); bgblur(cv,'class',t,t0,B[j+1],zoom=(1.4,1.5),cy=.3); dim(cv,.12)
        glowspot(cv,540,1300,560,.35*clamp((t-keyT[8]+.1)/.3))
        s,sq=spring(t,t0+.05,.55); place(cv,'f_grin',540,2130,h=1080*(.94+.06*s),fi=fi,seed=43,t=t,sx=1+sq*.14,sy=1-sq*.14,sway=2.2)
        floaters(cv,t,fi,[('p_heart3',170,700,140,.4),('p_heart1',910,680,140,keyT[8]-t0)],t0=t0); capy=410
    elif j==9:  # rider
        TINT=(250,210,150); bg(cv,'door',t,t0,B[j+1],pan=(.4,.5))
        u=eoc(clamp((t-t0)/.55)); x=820+(700-820)*u; walk=0; arr=spring(t,t0+.45,.35)[1]
        pump=bump(t,keyT[9]-.1,.5)
        place(cv,'c_rider',x,1840-30*pump,h=1160,fi=fi,seed=51,t=t,rot=3*math.sin(t*14)*pump,sx=1+arr*.06,sy=1-arr*.06,sway=.8,shadow=True)
        floaters(cv,t,fi,[('p_heart3',x+160,1210,55,keyT[9]-t0),('p_heart2',x+200,1150,45,keyT[9]-t0+.25)],t0=t0)
        capy=410
    elif j==10:
        TINT=None; tl=cap_state(10,t0+.2)[1]; split=tl[1]-.05; relief=tl[2]
        if t<split:
            paper(cv,t,rays=True,rc=(255,233,190))
            floaters(cv,t,fi,[('p_book',190,760,190,.2),('p_star1',890,700,100,.35),('p_pencil',900,1150,170,.5)],t0=t0)
            x,sq,v=slide(t,t0+.07,-300,540,.45); place(cv,'c_research',x,3120,h=2380,fi=fi,seed=61,t=t,sway=.6)
        else:
            bgblur(cv,'cafe',t,split,B[j+1],zoom=(1.5,1.6),cy=.4)
            face='f_worry' if t<relief else 'f_smile3q'
            s2,sq2=spring(t,relief+.17,.4) if t>=relief+.17 else (1,0)
            shake=(4*math.sin(t*38)) if keyT[10]<=t<relief else 0
            sp=clamp((t-split)/.3)*(1-eio(clamp((t-relief+.1)/1.0)))
            if t>relief+.17: glowspot(cv,540,900,520,.35*clamp((t-relief-.17)/.9))
            if relief<=t<relief+.09: glowspot(cv,540,1100,900,.3)
            if sp>0: dim(cv,.55*sp,hole=(540,1480,480-220*eio(clamp((t-keyT[10])/.35))))
            s0,sq0=spring(t,split,.45)
            place(cv,face,540+shake,2030,h=1180*(1+.06*bump(t,relief,.3)),fi=fi,seed=62,t=t,sway=1.4,sx=1+sq2*.12+sq0*.1,sy=1-sq2*.12-sq0*.1-.05*bump(t,relief-.04,.12))
            if False: place(cv,'f_smile3q',540,2030,h=1180,fi=fi,seed=62,t=t,sway=1.4,alpha=clamp((t-relief)/.13))
            if t>=relief: floaters(cv,t,fi,[('p_star3',180,900,90,.1),('p_heart4',900,880,80,.25)],t0=relief)
        capy=410
    elif j==11: # world not waiting
        paper(cv,t); mid=keyT[11]+.5
        face='f_calm' if t<mid else 'f_happyclosed'
        s,sq=spring(t,t0,.55); s2,sq2=spring(t,mid,.4) if t>=mid else (1,0)
        place(cv,face,540,2170,h=1300*(.94+.06*s),fi=fi,seed=71,t=t,sway=1.6,sx=1+sq*.12+sq2*.1,sy=1-sq*.12-sq2*.1)
        floaters(cv,t,fi,[('p_heart1',110,760,120,.3),('p_heart3',970,740,130,.6),('p_star1',130,1100,90,mid-t0),('p_star2',950,1080,100,mid-t0+.2)],t0=t0)
        capy=410
    else:       # night desk
        night=True
        TINT=(255,214,120); bg(cv,'desk',t,t0,DUR,pan=(.6,.7),zoom=(1.0,1.05))
        glowspot(cv,870,700,300,.45+.1*math.sin(t*2.2))
        s,sq=spring(t,t0,.5); place(cv,'r_sit',540,1960,h=900*(.9+.1*s),fi=fi,seed=81,t=t,sway=.8,sx=1+sq*.12,sy=1-sq*.12)
        sb,sqb=spring(t,t0-.3,.45)
        if sb>0:
            shd=Image.new('RGBA',(520,90),(0,0,0,0)); ImageDraw.Draw(shd).ellipse((0,10,520,80),fill=(90,40,0,80)); shd=shd.filter(ImageFilter.GaussianBlur(12)); paste_clip(cv,shd,280,1660)
            place(cv,'p_book',540,1630,h=330*sb,anchor='center',fi=fi,seed=82,t=t,breath=0,sx=1+sqb*.15,sy=1-sqb*.15)
            if sb>=.98:
                for k in range(3):
                    tk=keyT[12]-1.2+k*.55
                    u=clamp((t-tk)/.5); squiggle(cv,578,1564+k*48,125,u)
                    if t>tk: ImageDraw.Draw(cv).ellipse((558,1558+k*48,570,1570+k*48),fill=(196,70,27))
                    if 0<u<1: place(cv,'p_pencil',578+125*u+40,1564+k*48-40+6*math.sin(t*40),h=150,anchor='center',fi=fi,seed=83,t=t,breath=0,rot=-20)
        capy=410
        if t>ST(13): floaters(cv,t,fi,[('p_heart3',820,760,150,.1),('p_heart1',250,780,120,.3),('p_star1',870,1000,90,keyT[13]-ST(13)),('p_star2',210,1020,90,keyT[13]-ST(13)+.15)],t0=ST(13))
    img=camera(cv.convert('RGB'),t,j)
    img=whip(img,t,j).convert('RGBA')
    te=47.6
    if t>te:
        a=eio(clamp((t-te)/.45)); s,sq=spring(t,te+.35,.55)
        lay=Image.new('RGBA',(W,H),(251,243,228,int(255*a))); img.alpha_composite(lay)
        if a>.5:
            pg=PAPER.copy(); pg.putalpha(PAPER.getchannel('A').point(lambda v:int(v*a))); img.alpha_composite(pg)
        place(img,'p_heart1',540,800,h=195*spring(t,te+.7,.5)[0]*(1+.12*bump((t-te-.7)%0.8,0,.3)),anchor='center',fi=fi,seed=92,t=t,breath=0,rot=6*math.sin(t*2))
        place(img,'cap/logo',540,1000,h=asset('cap/logo').height*2.6*(.92+.08*s)*(1+.02*clamp((t-te-1)/1.7)),anchor='center',alpha=clamp((t-te-.3)/.3),fi=fi,seed=90,t=t,breath=0,sx=1+sq*.1,sy=1-sq*.1)
    img=img.convert('RGB')
    img=look(img,t,fi,night=night).convert('RGBA')
    WM=A.get('wm2')
    if WM is None:
        wm=asset('cap/wm'); WM=wm.resize((round(wm.width*.78),round(wm.height*.78)),Image.LANCZOS); al=WM.getchannel('A').point(lambda v:int(v*.58)); WM.putalpha(al); A['wm2']=WM
    topcap=False
    if capy<960:
        for i,L in enumerate(LN):
            if L.get('hide'): continue
            nxt=LN[i+1]['start'] if i+1<len(LN) else 99
            if L['start']-.25<=t<=min(L['end']+.15,nxt-.12)+.25: topcap=True
    wa=(1-clamp((t-47.6)/.45))
    if wa>0:
        W2=WM if wa>=1 else WM.copy()
        if wa<1: W2.putalpha(WM.getchannel('A').point(lambda v:int(v*wa)))
        img.alpha_composite(W2,(W-W2.width-40,196))
    caption(img,t,capy)
    return img.convert('RGB')
if __name__=='__main__':
    os.makedirs('f3',exist_ok=True)
    if sys.argv[1]=='s':
        for tt in sys.argv[2:]: frame(round(float(tt)*FPS)).save(f'f3/s_{tt}.jpg',quality=90)
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3])
        for fi in range(a,b): frame(fi).save(f'f3/{fi:05d}.jpg',quality=92)
