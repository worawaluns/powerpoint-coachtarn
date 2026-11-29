// word-by-word caption states: cap3/l{i}_s{k}.png (k = number of visible segments), plus l{i}.json with segment char counts
import fs from 'fs'; import path from 'path'; import { createRequire } from 'module';
const require=createRequire(import.meta.url); const {chromium}=require('playwright');
const HERE=path.dirname(new URL(import.meta.url).pathname);
const LS='/tmp/claude-0/-home-user-powerpoint-coachtarn/ccfaed29-368c-55e2-9b0b-9e0213274b93/scratchpad/fonts/lineseed-dl/package/';
const TL=JSON.parse(fs.readFileSync(HERE+'/tl.json','utf8'));
const CH=JSON.parse(fs.readFileSync(HERE+'/chunks.json','utf8'));
const MAN={9:['ขนาดไรเดอร์ ยังลุ้นให้เรา','ได้กินข้าวตอนยังร้อนๆ เลยค่ะ'],11:['โลกไม่ได้รอให้เราพลาด','อย่างที่ใจเราชอบคิดไปเองหรอกนะคะ'],13:['แล้วเปิดอ่าน','ก่อนวันที่ใจเต้นแรงนะคะ']};
const css=`@font-face{font-family:B;src:url('file://${LS}LINESeedSansTH_XBd.ttf')}
*{margin:0;padding:0;box-sizing:border-box}body{background:transparent;width:1080px}
.wrap{padding:30px;display:inline-block}
.card{display:inline-block;position:relative;background:#FFF8EA;border:5px solid #C4622D;border-radius:26px;padding:26px 40px 30px;text-align:center;box-shadow:0 8px 0 rgba(120,60,20,.18);transform:rotate(-1deg)}
.tape{position:absolute;top:-20px;left:50%;width:150px;height:38px;margin-left:-75px;background:rgba(246,212,107,.85);transform:rotate(-3deg)}
.t{font-family:B;font-size:58px;line-height:1.4;color:#3A2418}.row{white-space:nowrap}
.s{display:none}.s.on{display:inline;color:#3A2418}.row.off{display:none}.s.ghost{display:inline;visibility:hidden}
.kk{color:#3B2416;background:linear-gradient(transparent 50%,rgba(245,197,66,.9) 50%,rgba(245,197,66,.9) 96%,transparent 96%);padding:0 4px;margin:0 -4px;border-radius:4px}`;
const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1080,height:1920}});
fs.writeFileSync(HERE+'/cap3/base.html',`<!doctype html><html><head><meta charset="utf-8"><style>${css}</style></head><body><div class="wrap" id="w"><div class="card"><div class="tape"></div><div class="t" id="t"></div></div></div></body></html>`);
await p.goto('file://'+HERE+'/cap3/base.html'); await p.evaluate(()=>document.fonts.ready);
for(let i=0;i<TL.lines.length;i++){const L=TL.lines[i]; if(L.hide)continue;
 let rows=[],cur='';for(const w of L.line.split(' ')){if((cur+' '+w).trim().length>24&&cur){rows.push(cur);cur=w}else cur=(cur+' '+w).trim()}rows.push(cur);if(MAN[i])rows=MAN[i];if(CH[i])rows=CH[i];
 const n=await p.evaluate(([rows,key])=>{
  const seg=new Intl.Segmenter('th',{granularity:'word'});const t=document.getElementById('t');t.style.fontSize='58px';t.innerHTML='';
  const full=rows.map(r=>r.split('|').join('')).join('\n');const ks=key?full.indexOf(key):-1,ke=ks+(key||'').length;let off=0,idx=0;
  for(const r of rows){const d=document.createElement('div');d.className='row';
   // merge segments: attach spaces/mai-yamok to previous, keep key as one unit
   let parts=[];for(const c of r.split('|')){parts.push({txt:c});}
   for(const q of parts){const sp=document.createElement('span');sp.className='s';sp.dataset.i=idx++;
     const p=key?q.txt.indexOf(key):-1;
     if(p>=0){sp.append(q.txt.slice(0,p));const kk=document.createElement('span');kk.className='kk';kk.textContent=key;sp.append(kk);sp.append(q.txt.slice(p+key.length));}
     else sp.textContent=q.txt;
     d.appendChild(sp)}
   off+=1;t.appendChild(d);}
  document.querySelectorAll('.s').forEach(s=>s.classList.add('on'));
  let s=58,g=0;const cd=document.querySelector('.card');cd.style.width='';while(cd.getBoundingClientRect().width>990&&g++<40){s--;t.style.fontSize=s+'px'}
  cd.style.width=cd.getBoundingClientRect().width+'px';
  return idx;},[rows,L.key||'']);
 const lens=await p.evaluate(()=>[...document.querySelectorAll('.s')].map(s=>s.textContent.trim().length||1));
 const el=await p.$('#w');
 for(let k=1;k<=n;k++){await p.evaluate(k=>{document.querySelectorAll('.s').forEach(s=>s.classList.toggle('on',+s.dataset.i<k));document.querySelectorAll('.row').forEach(r=>r.classList.toggle('off',!r.querySelector('.s.on')))},k);
  await el.screenshot({path:HERE+`/cap3/l${i}_s${k}.png`,omitBackground:true});}
 for(let k=2;k<=n;k++){await p.evaluate(k=>{document.querySelectorAll('.s').forEach(s=>{s.classList.toggle('on',+s.dataset.i<k-1);s.classList.toggle('ghost',+s.dataset.i===k-1)});document.querySelectorAll('.row').forEach(r=>r.classList.toggle('off',!r.querySelector('.s.on,.s.ghost')))},k);
  await el.screenshot({path:HERE+`/cap3/l${i}_g${k}.png`,omitBackground:true});}
 for(let k=1;k<=n;k++){await p.evaluate(k=>{document.querySelectorAll('.s').forEach(s=>{s.classList.toggle('on',false);s.classList.toggle('ghost',+s.dataset.i<k)});document.querySelectorAll('.row').forEach(r=>r.classList.toggle('off',!r.querySelector('.s.ghost')))},k);
  await el.screenshot({path:HERE+`/cap3/l${i}_c${k}.png`,omitBackground:true});}
 await p.evaluate(()=>document.querySelectorAll('.s').forEach(s=>s.classList.remove('ghost')));
 fs.writeFileSync(HERE+`/cap3/l${i}.json`,JSON.stringify({n,lens}));}
await b.close();
