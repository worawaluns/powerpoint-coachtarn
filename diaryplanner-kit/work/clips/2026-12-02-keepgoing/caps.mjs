import fs from 'fs'; import { createRequire } from 'module';
const require=createRequire(import.meta.url); const {chromium}=require('playwright');
const D=process.cwd(); const FONT='/home/user/powerpoint-coachtarn/diaryplanner-kit/fonts/LINESeedSansTH_XBd.ttf';
const TL=JSON.parse(fs.readFileSync('tl.json','utf8'));
const css=`@font-face{font-family:B;src:url('file://${FONT}')}
*{margin:0;padding:0;box-sizing:border-box}body{background:transparent;width:1080px}
.wrap{padding:30px;display:inline-block}
.card{display:inline-block;position:relative;background:#FFF8EA;border:5px solid #C4622D;border-radius:26px;padding:24px 40px 28px;text-align:center;box-shadow:0 8px 0 rgba(120,60,20,.18);transform:rotate(-1deg)}
.tape{position:absolute;top:-20px;left:50%;width:150px;height:38px;margin-left:-75px;background:rgba(246,212,107,.85);transform:rotate(-3deg)}
.t{font-family:B;font-size:56px;line-height:1.42;color:#3A2418}.row{white-space:nowrap}
.s{visibility:hidden}.s.on{visibility:visible}.row.off{display:none}
.kk{background:linear-gradient(transparent 52%,rgba(245,197,66,.95) 52%,rgba(245,197,66,.95) 95%,transparent 95%);padding:0 4px;margin:0 -4px;border-radius:4px}`;
const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.setContent(`<!doctype html><html><head><meta charset="utf-8"><style>${css}</style></head><body><div class="wrap" id="w"><div class="card"><div class="tape"></div><div class="t" id="t"></div></div></div></body></html>`);
await p.evaluate(()=>document.fonts.ready);
for(const L of TL.lines){
  const n=await p.evaluate(([rows,key])=>{const t=document.getElementById('t');t.innerHTML='';t.style.fontSize='56px';let idx=0;
    for(const r of rows){const d=document.createElement('div');d.className='row';
      r.forEach((s,j)=>{const sp=document.createElement('span');sp.className='s';sp.dataset.i=idx++;
        const k=key?s.indexOf(key):-1; if(k>=0){sp.append(s.slice(0,k));const kk=document.createElement('span');kk.className='kk';kk.textContent=key;sp.append(kk);sp.append(s.slice(k+key.length));}else sp.textContent=s;
        d.appendChild(sp); if(j<r.length-1)d.appendChild(document.createTextNode(' '));});
      t.appendChild(d);}
    document.querySelectorAll('.s').forEach(s=>s.classList.add('on'));
    const cd=document.querySelector('.card');cd.style.width='';let fs=56;while(cd.getBoundingClientRect().width>990&&fs>36){fs--;t.style.fontSize=fs+'px'}
    return idx;},[L.rows,L.key]);
  const el=await p.$('#w');
  for(let k=1;k<=n;k++){
    await p.evaluate(k=>{document.querySelectorAll('.s').forEach(s=>s.classList.toggle('on',+s.dataset.i<k));document.querySelectorAll('.row').forEach(r=>r.classList.toggle('off',!r.querySelector('.s.on')));
      // hide key highlight until its segment is visible fully (only at last state of that seg) - kk inherits visibility
    },k);
    await el.screenshot({path:`cap/l${L.i}_s${k}.png`,omitBackground:true});
  }
}
await b.close(); console.log('ok');
