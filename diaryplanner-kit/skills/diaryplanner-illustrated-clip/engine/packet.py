import sys,os,json
from PIL import Image, ImageDraw
out=sys.argv[1]; os.makedirs(out,exist_ok=True); FPS=24
def fr(t): return Image.open('f3/%05d.jpg'%min(1216,round(t*FPS)))
# contact sheets: 1 per second, 25 per image
for part in range(2):
    c=Image.new('RGB',(5*324,5*576+0),'white'); d=ImageDraw.Draw(c)
    for k in range(25):
        t=part*25+k+.5
        if t>49.7: break
        c.paste(fr(t).resize((324,576)),((k%5)*324,(k//5)*576)); d.text(((k%5)*324+6,(k//5)*576+6),f't={t:.1f}s',fill='red')
    c.save(f'{out}/contact_{part+1}.jpg',quality=85)
strips={'hook_jump':(0.0,2.4,8),'date_entry':(9.85,11.0,8),'rider_walk':(28.8,31.0,8),'expr_swap_spotlight':(34.0,37.9,8),'expr_swap_calm':(38.0,41.8,8),'ending_notebook':(42.0,49.6,8),'cut_interview_to_close':(6.2,7.2,8)}
for name,(a,b,n) in strips.items():
    c=Image.new('RGB',(n*270,480+24),'white'); d=ImageDraw.Draw(c)
    for k in range(n):
        t=a+(b-a)*k/(n-1); c.paste(fr(t).resize((270,480)),(k*270,24)); d.text((k*270+4,4),f'{t:.2f}s',fill='black')
    c.save(f'{out}/strip_{name}.jpg',quality=85)
# caption crops through two lines
for i,(a,b,y) in {'cap_line10':(32.6,37.9,330),'cap_line9':(28.8,32.5,330),'cap_line3':(9.85,13.2,1430)}.items():
    n=8; c=Image.new('RGB',(1080,n*300),'white')
    for k in range(n):
        t=a+(b-a)*k/(n-1); im=fr(t); c.paste(im.crop((0,y-150,1080,y+150)),(0,k*300))
    c.resize((540,n*150)).save(f'{out}/{i}.jpg',quality=85)
# full-res frames for detail
for t in (1.2,12,24.5,33.5,46.5): fr(t).save(f'{out}/full_{t}.jpg',quality=88)
print(sorted(os.listdir(out)))
