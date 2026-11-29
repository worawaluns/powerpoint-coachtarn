import fs from 'fs'; import { createRequire } from 'module'; const require = createRequire(import.meta.url); const { chromium } = require('playwright');
const D = '/tmp/claude-0/-home-user/ccfaed29-368c-55e2-9b0b-9e0213274b93/scratchpad/clipR1/cover/';
const LS = '/tmp/claude-0/-home-user-powerpoint-coachtarn/ccfaed29-368c-55e2-9b0b-9e0213274b93/scratchpad/fonts/lineseed-dl/package/LINESeedSansTH_XBd.ttf';
const WM = '/tmp/claude-0/-home-user/ccfaed29-368c-55e2-9b0b-9e0213274b93/scratchpad/clipR1/cover/logo_cream.png';
const V = [['N','ทำไมเราถึง','คิดวนเรื่องเดิม']];
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
for (const [k,t1,t2] of V) {
 const html=`<!doctype html><html><head><meta charset="utf-8"><style>@font-face{font-family:L;src:url('file://${LS}')}*{margin:0;padding:0;box-sizing:border-box}body{width:1080px;height:1920px;overflow:hidden;position:relative;font-family:L}
 .bg{position:absolute;inset:0;background:url(file://${D}bgN.jpg) center/cover}.wm{position:absolute;right:44px;top:150px;width:330px;filter:drop-shadow(0 0 18px rgba(0,0,0,.14))}
 #b{display:inline-block;margin-top:22px;padding:6px 44px 24px;background:#16121A;border-radius:22px;transform:rotate(-2deg)}#m{font-size:150px;color:#FFC94A;line-height:1.15;white-space:nowrap}</style></head><body>
 <div class="bg"></div><div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(30,18,20,0) 30%,rgba(30,18,20,.55) 60%,rgba(30,18,20,.88) 100%)"></div>
 <div style="position:absolute;left:0;right:0;top:1080px;text-align:center">
  <div id="t" style="display:inline-block;font-size:92px;color:#FFF6E6;line-height:1.2;text-shadow:0 4px 22px rgba(0,0,0,.45);white-space:nowrap">${t1}</div>
  <div id="b"><span id="m">${t2}</span></div>
 </div><img class="wm" src="file://${WM}"></body></html>`;
 fs.writeFileSync(D+`a2_${k}.html`,html); await p.goto('file://'+D+`a2_${k}.html`); await p.evaluate(()=>document.fonts.ready);
 await p.evaluate(()=>{const m=document.getElementById('m'),b=document.getElementById('b'),t=document.getElementById('t');let s=150;while(b.getBoundingClientRect().width>1000&&s>60){s-=2;m.style.fontSize=s+'px'}let u=92;while(t.getBoundingClientRect().width>1000&&u>50){u-=2;t.style.fontSize=u+'px'}});
 await p.waitForTimeout(100); await p.screenshot({path:D+`A2_${k}.png`});
}
await b.close();
