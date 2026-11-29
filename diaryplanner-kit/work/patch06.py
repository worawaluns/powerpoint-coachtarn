import json,re
p='scene.html';s=open(p).read()
new=json.load(open('../vid05/timeline.json'))
# 1) keep old timeline as shot-time reference, new timeline for subtitles
m=re.search(r'const TL=(\{.*?\]\});',s,re.S);old=json.loads(m.group(1))
for o,n in zip(old['lines'],new['lines']):
    n['key']=o['key']
    if o.get('hide'):n['hide']=1
    assert n['line'].replace('คะ','').replace('นะ','')[:6]==o['line'][:6],(o['line'],n['line'])
oldl=old['lines'];newl=new['lines']
anch=[]
for o,n in zip(oldl,newl):anch+= [[o['start'],n['start']],[o['end'],n['end']]]
# intra-line anchors at matching phrase pauses (old voice dip centre -> new voice dip centre)
anch+=[[0.70,0.96],[1.37,1.82],[2.10,2.83],[7.22,8.64],[9.85,11.60],[10.75,12.60],[12.10,14.13],
 [13.45,15.80],[13.75,16.40],[14.56,17.42],[15.08,17.87],[17.34,20.50],[20.03,23.62],[23.93,28.32],[25.85,29.99],
 [27.95,31.91],[30.45,34.70],[31.34,35.41],[33.27,37.57],[35.84,40.39],[38.36,43.04],[39.60,44.37],[old['duration'],new['duration']]]
anch=sorted(anch)
for a,b in zip(anch,anch[1:]):assert b[0]>a[0] and b[1]>a[1],(a,b)
src='const TL0='+json.dumps(old,ensure_ascii=False)+';\nconst TL='+json.dumps(new,ensure_ascii=False)+';\n'
src+='// warp: new (female voice) time -> old shot time; piecewise linear through line starts/ends + phrase pauses\n'
src+='const WARP='+json.dumps(anch)+';\n'
src+='function warp(tn){const A=WARP;if(tn<=0)return tn;for(let i=1;i<A.length;i++){if(tn<=A[i][1]){const a=A[i-1],b=A[i];return a[0]+(b[0]-a[0])*(tn-a[1])/(b[1]-a[1]);}}return A[A.length-1][0]+(tn-A[A.length-1][1]);}\n'
src+='function unwarp(to){const A=WARP;for(let i=1;i<A.length;i++){if(to<=A[i][0]){const a=A[i-1],b=A[i];return a[1]+(b[1]-a[1])*(to-a[0])/(b[0]-a[0]);}}return A[A.length-1][1]+(to-A[A.length-1][0]);}\n'
s=s[:m.start()]+src+s[m.end():]
# 2) hook text
s=s.replace("['เคยไหมครับ',64,190,0]","['เคยไหมคะ',64,190,0]")
# 3) subtitles: end-card cutoff in new time
s=s.replace("TL.lines[idx].hide||t>=39.75)","TL.lines[idx].hide||t>=unwarp(39.75))")
# 4) renderFrame: input is new time; shots use warped time; boil & subtitles follow new time
old_rf="window.renderFrame=function(t){const fr=Math.round(t*FPS);SEED=Math.floor(t*(window.BOILFPS||10)+1e-6);PC=0;"
assert old_rf in s
s=s.replace(old_rf,"window.renderFrame=function(tn){const fr=Math.round(tn*FPS);SEED=Math.floor(tn*(window.BOILFPS||10)+1e-6);PC=0;const t=warp(tn);")
s=s.replace(" drawSub(t);\n"," drawSub(tn);\n")
assert 'drawSub(tn)' in s
# 5) female head
old_head=s[s.index('function drawHead(p,t){'):s.index(' if(p.blush||STY.alwaysBlush)')]
new_head='''function drawHead(p,t){
 const fx=p.look*26;
 // shoulder-length dark-brown bob (back layer, slight outward flip at the ends)
 const sw=Math.sin(t*2*Math.PI/2.4)*2;
 shape(C.hairF,()=>{M(-120,-30);B(-150,-150,-62,-182,0,-180);B(62,-182,150,-150,120,-30);Q(152,40,146,118);Q(150+sw,150,172+sw,166);Q(130,184,96,160);Q(84,120,72,84);L(-72,84);Q(-84,120,-96,160);Q(-130,184,-172-sw,166);Q(-150-sw,150,-146,118);Q(-152,40,-120,-30);Z();});
 line(()=>{M(-128,60);Q(-136,110,-128,146);M(128,60);Q(136,110,128,146);},5);
 shape(C.skin,()=>E(0,0,118,114));
 // side locks framing the face
 for(const sd of[-1,1])shape(C.hairF,()=>{M(sd*104,-62);Q(sd*132,10,sd*126,96);Q(sd*122,118,sd*106,112);Q(sd*104,40,sd*92,-30);Z();},8);
 // soft bangs with rounded tips
 shape(C.hairF,()=>{M(-118,-20);B(-128,-118,-50,-150,6,-148);B(70,-148,130,-112,118,-20);Q(110,-44,98,-50);Q(84,-36,66,-56);Q(48,-38,26,-60);Q(6,-42,-16,-60);Q(-36,-40,-58,-58);Q(-78,-40,-96,-50);Q(-110,-42,-118,-20);Z();});
 line(()=>{M(-60,-122);Q(-20,-136,30,-130);},5);
 // hair clip: little pastel bow
 ctx.save();ctx.translate(86,-104);ctx.rotate(-.55);
 shape(C.clip,()=>{M(0,0);Q(-20,-26,-34,-10);Q(-36,10,0,0);Z();},6);shape(C.clip,()=>{M(0,0);Q(20,-26,34,-10);Q(36,10,0,0);Z();},6);
 shape(C.clipD,()=>E(0,-2,8,8),5);ctx.restore();
'''
s=s.replace(old_head,new_head)
# lashes: add after eye drawing, inside eye loop (before bags)
s=s.replace("  if(p.bags>0)line(","  if(p.eyes==='dot'&&p.blink<.5)line(()=>{M(x+sd*10,ey-15);L(x+sd*21,ey-24);},5);\n  else if(p.eyes==='wide'&&p.blink<.6)line(()=>{M(x+sd*20,ey-24);L(x+sd*32,ey-34);M(x+sd*6,ey-32);L(x+sd*12,ey-44);},5);\n  else if(p.eyes==='closed'||p.eyes==='happy')line(()=>{M(x+sd*17,ey+(p.eyes==='closed'?2:4));L(x+sd*27,ey+(p.eyes==='closed'?10:-4));},5);\n  if(p.bags>0)line(",1)
# palette additions
s=s.replace("const C=Object.assign({},C0,STY.pal);","const C=Object.assign({},C0,STY.pal);C.hairF='#5B3E2E';C.clip='#9FCBE6';C.clipD='#F0A79E';")
open(p,'w').write(s);print('ok',len(anch))
