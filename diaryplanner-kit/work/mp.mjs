import { createRequire } from 'module'; const require=createRequire(import.meta.url); const {chromium}=require('playwright');
const N='/tmp/claude-0/-home-user/ccfaed29-368c-55e2-9b0b-9e0213274b93/scratchpad/stats/';
const b=await chromium.launch(); const p=await b.newPage({viewport:{width:390,height:844}}); const errs=[]; p.on('pageerror',e=>errs.push(e.message));
await p.goto('file:///home/user/diary-planner/public/plan/index.html'); await p.waitForTimeout(700);
await p.click('#mm-btn'); await p.waitForTimeout(300); await p.screenshot({path:N+'mp_open.png',clip:{x:0,y:0,width:390,height:520}});
await p.click('#mm-prev'); await p.waitForTimeout(200); console.log('after prev',await p.textContent('#mm-lbl'), await p.evaluate(()=>document.body.classList.contains('empty-month')));
await p.click('#mm-next'); await p.waitForTimeout(200); console.log('after next',await p.textContent('#mm-lbl'), await p.evaluate(()=>document.documentElement.scrollWidth));
await p.locator('.fcard').nth(2).click(); await p.waitForTimeout(500);
const tabs=await p.locator('#sh-tabs button').allTextContents(); console.log(tabs);
for (let i=0;i<tabs.length;i++){ await p.locator('#sh-tabs button').nth(i).click(); await p.waitForTimeout(300);
 const h=await p.evaluate(()=>document.getElementById('sh-body').scrollHeight); console.log(tabs[i],'height',h);
 await p.screenshot({path:N+`tab${i}.png`}); }
console.log(errs); await b.close();
