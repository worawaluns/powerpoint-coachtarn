import fs from 'fs'; import { createRequire } from 'module';
const require=createRequire(import.meta.url); const {chromium}=require('playwright');
const FK='/home/user/powerpoint-coachtarn/diaryplanner-kit/fonts/';
const TL=JSON.parse(fs.readFileSync('tl.json','utf8'));
const css=`@font-face{font-family:S;src:url('file://${FK}SoiReg.otf')}
*{margin:0;padding:0;box-sizing:border-box}body{background:transparent;width:1080px}
.wrap{padding:40px;display:inline-block;filter:drop-shadow(0 6px 5px rgba(90,50,20,.28))}
.card{display:inline-block;position:relative;padding:26px 44px 30px;text-align:left}
.paper{position:absolute;inset:0;background:#FBF2DF;background-image:radial-gradient(rgba(150,110,70,.10) 1px,transparent 1.4px),radial-gradient(rgba(255,255,255,.5) 1px,transparent 1.6px);background-size:7px 7px,11px 11px;background-position:0 0,3px 5px}
.tape{position:absolute;top:-14px;left:-30px;width:130px;height:40px;background:rgba(150,196,226,.78);transform:rotate(-32deg);z-index:2}
.t{position:relative;font-family:S;font-size:58px;line-height:1.38;color:#3A2418;max-width:760px;-webkit-text-stroke:2px #3A2418}.row{white-space:nowrap}.w{white-space:nowrap}
.w{visibility:hidden}.w.on{visibility:visible}.hide .card .paper,.hide .card .tape{visibility:hidden}.hide .card .w.on{visibility:visible}
.kk{background:linear-gradient(transparent 50%,rgba(245,205,90,.9) 50%,rgba(245,205,90,.9) 92%,transparent 92%)}`;
const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1080,height:1920}});
fs.writeFileSync('cap2page.html',`<!doctype html><html><head><meta charset="utf-8"><style>${css}</style></head><body><div class="wrap" id="w"><div class="card"><div class="paper" id="pp"></div><div class="tape"></div><div class="t" id="t"></div></div></div></body></html>`);
await p.goto('file://'+process.cwd()+'/cap2page.html');
await p.evaluate(()=>document.fonts.ready);
const fst=await p.evaluate(async()=>{await document.fonts.load('62px S','ก');return [...document.fonts].map(f=>f.family+':'+f.status).join(',')}); console.log('fonts',fst); if(!/S:loaded/.test(fst)) throw new Error('Soi not loaded');
const TORN=async(seed)=>p.evaluate((seed)=>{const pp=document.getElementById('pp');const r=pp.getBoundingClientRect();const w=r.width,h=r.height;
  const R=(k)=>{const x=Math.sin(seed*91.7+k*12.9898)*43758.5453;return x-Math.floor(x)};const pts=[];const st=18;
  for(let x=0;x<=w;x+=st)pts.push(`${x}px ${R(x)*7}px`);for(let y=0;y<=h;y+=st)pts.push(`${w-R(1000+y)*6}px ${y}px`);
  for(let x=w;x>=0;x-=st)pts.push(`${x}px ${h-R(2000+x)*8}px`);for(let y=h;y>=0;y-=st)pts.push(`${R(3000+y)*6}px ${y}px`);
  pp.style.clipPath=`polygon(${pts.join(',')})`},seed);
const out=[];
for(const L of TL.lines){
  const fam='S';
  const words=await p.evaluate(([rows,key,fam])=>{const seg=new Intl.Segmenter('th',{granularity:'word'});
    const t=document.getElementById('t');t.innerHTML='';t.style.fontFamily=fam;t.style.fontSize='58px';const W=[];
    for(const r of rows){const d=document.createElement('div');d.className='row';const txt=r.join(' ');
      // key range
      const ks=key?txt.indexOf(key):-1, ke=ks+(key||'').length; let off=0;
      // merge segmenter pieces: attach whitespace/punct to previous, glue short pieces (<2 chars) to neighbors
      let parts=[...seg.segment(txt)].map(s=>s.segment); let m=[];
      const GLUE=['เปอร์','เซ็นต์','พรุ่ง','เป้า','แนว','ความ','ตัว','ข้าง','ที่','คืบ','หนังสือ'];
      for(const s of parts){ const prev=m.length?m[m.length-1]:''; if(m.length && (/^\s+$/.test(s)||s.length<2||/^[ๆ]/.test(s)||(GLUE.includes(prev.trim())&&!/\s$/.test(prev)&&['นี้','หมาย','โน้ม','เอง','ใต้','สุด','หน้า'].includes(s.trim())))) m[m.length-1]+=s; else m.push(s);}
      const OVR={'แบตกายกับแบตใจ':['แบต','กาย','กับ','แบต','ใจ'],'แบตก็เลยไม่ขึ้น':['แบต','ก็','เลย','ไม่','ขึ้น']}; if(OVR[txt]) m=OVR[txt];
      for(const s of m){const sp=document.createElement('span');sp.className='w';sp.dataset.i=W.length;
        const a=off,bb=off+s.length; off=bb;
        if(ks>=0&&a<ke&&bb>ks){const x=Math.max(ks,a)-a,y=Math.min(ke,bb)-a;sp.append(s.slice(0,x));const k=document.createElement('span');k.className='kk';k.textContent=s.slice(x,y);sp.append(k);sp.append(s.slice(y));}
        else sp.textContent=s;
        d.appendChild(sp);W.push(s);}
      t.appendChild(d);}
    const cd=document.querySelector('.card');let fs=58;while(cd.getBoundingClientRect().width>820&&fs>40){fs--;t.style.fontSize=fs+'px'}
    return W;},[L.rows,L.key,fam]);
  const el=await p.$('#w');
  await p.evaluate(()=>{const cd=document.querySelector('.card');cd.style.width=cd.getBoundingClientRect().width+'px'});
  const nrows=await p.evaluate(()=>document.querySelectorAll('.row').length);
  for(let r=1;r<=nrows;r++){
    await p.evaluate(r=>{document.querySelectorAll('.w').forEach(s=>s.classList.remove('on'));document.querySelectorAll('.row').forEach((x,j)=>x.style.display=j<r?'':'none')},r);
    await TORN(L.i+1); await el.screenshot({path:`cap2/l${L.i}_box${r}.png`,omitBackground:true});
  }
  await p.evaluate(()=>document.querySelectorAll('.row').forEach(x=>x.style.display=''));
  const rowOf=await p.evaluate(()=>[...document.querySelectorAll('.w')].map(w=>[...document.querySelectorAll('.row')].indexOf(w.parentElement)));
  // box only
  await p.evaluate(()=>{document.querySelectorAll('.w').forEach(s=>s.classList.remove('on'));document.getElementById('w').classList.remove('hide')});
  await TORN(L.i+1); await el.screenshot({path:`cap2/l${L.i}_box.png`,omitBackground:true});
  for(let k=0;k<words.length;k++){
    await p.evaluate(k=>{document.getElementById('w').classList.add('hide');document.querySelectorAll('.w').forEach(s=>s.classList.toggle('on',+s.dataset.i===k))},k);
    await el.screenshot({path:`cap2/l${L.i}_w${k}.png`,omitBackground:true});
  }
  await p.evaluate(()=>document.getElementById('w').classList.remove('hide'));
  await p.evaluate(()=>{document.querySelector('.card').style.width=''});
  out.push({i:L.i,words,rowOf});
}
fs.writeFileSync('words.json',JSON.stringify(out,null,1)); await b.close(); console.log('ok');
