import { createRequire } from 'module'; const require=createRequire(import.meta.url); const {chromium}=require('playwright');
const fs=require('fs');const OUT='/tmp/claude-0/-home-user/ccfaed29-368c-55e2-9b0b-9e0213274b93/scratchpad/jreview/v2/'; fs.mkdirSync(OUT,{recursive:true});
const b=await chromium.launch(); const e=[];
const p=await b.newPage({viewport:{width:390,height:844}}); p.on('pageerror',x=>e.push(x.message));
await p.route('http://dp.test/**',r=>{let u=new URL(r.request().url()).pathname; if(u.endsWith('/'))u+='index.html'; for(const root of ['/home/user/diary-planner/dist','/home/user/diary-planner/public']){const f=root+u; if(fs.existsSync(f)) return r.fulfill({path:f});} return r.fulfill({status:404,body:'nf'})});
await p.goto('http://dp.test/journal/30-day-new-year-habit-challenge/',{waitUntil:'networkidle'}); await p.waitForTimeout(600);
await p.screenshot({path:OUT+'first.png'});
const tk=p.locator('li.tk label').first(); if(await tk.count()){await tk.scrollIntoViewIfNeeded(); await tk.click(); await p.waitForTimeout(200); const ul=p.locator('li.tk').first().locator('xpath=..'); const bb=await ul.boundingBox(); await p.screenshot({path:OUT+'tick.png',clip:{x:0,y:bb.y-80,width:390,height:bb.height+140}}); console.log(await p.locator('.tk-st').first().textContent());}
const c=p.locator('.cta2').first(); await c.scrollIntoViewIfNeeded(); await c.screenshot({path:OUT+'cta.png'});
console.log(e); await b.close();
