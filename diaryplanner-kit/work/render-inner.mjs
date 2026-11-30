import { createRequire } from 'module'; const require=createRequire(import.meta.url); const {chromium}=require('playwright'); import fs from 'fs';
const K='/home/user/powerpoint-coachtarn/diaryplanner-kit', F=K+'/fonts/';
const [,, cfgPath, outPath]=process.argv; const c=JSON.parse(fs.readFileSync(cfgPath,'utf8'));
const P=c.mode==='paper'; const logo=fs.readFileSync(K+'/work/brand/logo-grey.svg','utf8').replaceAll('#474747', c.logoColor||(c.mode==='grid'?'#5A4A3C':'#FBEFDF'));
const ink=(c.mode==='grid'||P)?(c.ink||'#3B2F27'):'#FBEFDF', acc=c.accent||'#F2B97A';
const grid=c.mode==='grid'?`#paper{position:absolute;left:90px;right:90px;top:150px;bottom:150px;background-color:#F7F1E3;background-image:linear-gradient(#d9cfbd 1px,transparent 1px),linear-gradient(90deg,#d9cfbd 1px,transparent 1px);background-size:34px 34px;border-radius:6px;box-shadow:0 22px 60px rgba(0,0,0,.45);transform:rotate(${c.rot||-1.2}deg)}
#holes{position:absolute;top:-18px;left:40px;right:40px;display:flex;justify-content:space-between}#holes i{width:12px;height:34px;border-radius:7px;background:#2b2b2b;box-shadow:inset 0 0 0 3px #888}`:'';
const html=`<!doctype html><html><head><meta charset="utf-8"><style>@font-face{font-family:X;src:url('file://${F}LINESeedSansTH_XBd.ttf')}@font-face{font-family:B;src:url('file://${F}SoiReg.otf')}
*{margin:0;padding:0}body{width:1080px;height:1350px;background:url('file://${c.bg}') center/cover;position:relative;color:${ink};text-align:center}
${grid}
#c{position:absolute;${P?c.box:`left:${c.mode==='grid'?150:80}px;right:${c.mode==='grid'?150:80}px;top:0;bottom:0`};display:flex;flex-direction:column;justify-content:center}
.lab{font-family:X;font-size:28px;letter-spacing:2px;opacity:.8;color:${(c.mode==='grid'||P)?acc:ink}}
h1{font-family:X;font-size:72px;line-height:1.2;margin-top:14px}
.bar{width:64px;height:5px;background:${acc};border-radius:4px;margin:30px auto}
p{font-family:B;font-size:42px;line-height:1.45;margin:0 auto 26px;display:table;white-space:nowrap}
p small{display:block;font-size:32px;opacity:.75}
.sm{font-family:B;font-size:30px;opacity:.8;margin-top:10px}
${c.rot?`#c{transform:rotate(${c.rot}deg)}`:''}${c.wrap?'p{white-space:normal;display:block;max-width:'+(c.max||700)+'px}':''}${c.css||''}
${c.shadow?'#c{text-shadow:0 2px 14px rgba(0,0,0,.55)}':''}
#lg{position:absolute;${c.logo||'bottom:48px;right:56px'};width:170px;opacity:.7}#lg svg{width:100%;height:auto;display:block}</style></head><body>
${c.mode==='grid'?'<div id="paper"><div id="holes">'+'<i></i>'.repeat(14)+'</div></div>':''}
${c.extra||""}<div id="c">${c.html?c.html:`${c.label?`<div class="lab">${c.label}</div>`:''}<h1>${c.h}</h1><div class="bar"></div>${c.items.map(x=>`<p>${x}</p>`).join('')}${c.sm?`<div class="sm">${c.sm}</div>`:''}`}</div><div id="lg">${logo}</div></body></html>`;
fs.writeFileSync(outPath+'.html',html);
const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1080,height:1350}});
await p.goto('file://'+outPath+'.html'); await p.evaluate(()=>document.fonts.ready); await p.waitForTimeout(200);
await p.evaluate((max)=>{for(const e of document.querySelectorAll('p:not(.nw)')){let f=42;while(e.getBoundingClientRect().width>max&&f>26){f--;e.style.fontSize=f+'px'}}}, c.max||(c.mode==='grid'?760:900));
await p.screenshot({path:outPath}); await b.close();
