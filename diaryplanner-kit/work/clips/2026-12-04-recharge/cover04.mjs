import fs from 'fs'; import { createRequire } from 'module'; const require = createRequire(import.meta.url); const { chromium } = require('playwright');
const D = '/tmp/claude-0/-home-user/dcde057d-ca8f-555a-95fd-de2e98fc471b/scratchpad/c4/cover/';
const LS = '/home/user/powerpoint-coachtarn/diaryplanner-kit/fonts/LINESeedSansTH_XBd.ttf';
const WM = '/root/.claude/skills/diaryplanner-illustrated-clip/engine/cover/logo_cream.png';
const V = [['A','bg_s4_sofa_sleep.jpg','ทำไมเราถึง','เหนื่อยทั้งที่ได้พัก'],['B','bg_s5_temples.jpg','ทำไมเราถึง','เหนื่อยทั้งที่ได้พัก']];
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
for (const [k,bg,t1,t2] of V) {
 const html=`<!doctype html><html><head><meta charset="utf-8"><style>@font-face{font-family:L;src:url('file://${LS}')}*{margin:0;padding:0;box-sizing:border-box}body{width:1080px;height:1920px;overflow:hidden;position:relative;font-family:L}
 .bg{position:absolute;inset:0;background:url(file://${D}${bg}) center/cover}.wm{position:absolute;right:44px;top:150px;width:330px;filter:brightness(0.18)}
 #b{display:inline-block;margin-top:22px;padding:6px 44px 24px;background:#2B2233;border-radius:22px;transform:rotate(-2deg)}#m{font-size:140px;color:#FFC94A;line-height:1.15;white-space:nowrap}</style></head><body>
 <div class="bg"></div><div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(25,28,40,0) 35%,rgba(25,28,40,.5) 60%,rgba(25,28,40,.85) 100%)"></div>
 <div style="position:absolute;left:0;right:0;top:1080px;text-align:center">
  <div id="t" style="display:inline-block;font-size:92px;color:#FFF6E6;line-height:1.2;text-shadow:0 4px 22px rgba(0,0,0,.45);white-space:nowrap">${t1}</div><br>
  <div id="b"><span id="m">${t2}</span></div>
 </div><img class="wm" src="file://${WM}"></body></html>`;
 fs.writeFileSync(D+`c_${k}.html`,html); await p.goto('file://'+D+`c_${k}.html`); await p.evaluate(()=>document.fonts.ready);
 const ok=await p.evaluate(async()=>{await document.fonts.load('92px L','ก');return document.fonts.check('92px L','ก')}); if(!ok) throw new Error('font');
 await p.evaluate(()=>{const m=document.getElementById('m'),b=document.getElementById('b'),t=document.getElementById('t');let s=140;while(b.getBoundingClientRect().width>960&&s>60){s-=2;m.style.fontSize=s+'px'}});
 await p.waitForTimeout(100); await p.screenshot({path:D+`cover-${k}.png`});
}
await b.close(); console.log('ok');
