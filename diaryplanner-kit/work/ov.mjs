import { createRequire } from 'module'; const require=createRequire(import.meta.url); const {chromium}=require('playwright');
const b=await chromium.launch(); const p=await b.newPage({viewport:{width:390,height:844}});
await p.goto('file:///home/user/diary-planner/public/plan/index.html'); await p.waitForTimeout(700);
console.log(await p.evaluate(()=>[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();return r.right>391&&r.width>0}).slice(0,8).map(e=>e.tagName+'.'+e.className+'#'+e.id+' '+Math.round(e.getBoundingClientRect().right))));
await b.close();
