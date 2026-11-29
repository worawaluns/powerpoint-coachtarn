import { createRequire } from 'module'; const require=createRequire(import.meta.url); const {chromium}=require('playwright');
const b=await chromium.launch(); const p=await b.newPage({viewport:{width:390,height:844}}); const e=[]; p.on('pageerror',x=>e.push(x.message)); const posts=[];const gets=[];
await p.route('http://plan.test/**',async r=>{const u=new URL(r.request().url());
 if(u.pathname==='/plan/2026-12/') return r.fulfill({path:'/home/user/diary-planner/public/plan/2026-12/index.html',contentType:'text/html; charset=utf-8'});
 if(u.pathname==='/plan/api/review'){ if(r.request().method()==='POST'){const j=JSON.parse(r.request().postData());posts.push(j);return r.fulfill({json:{id:'x',...j,created_at:new Date().toISOString()}})} gets.push(u.search); return r.fulfill({json:[]})}
 if(u.pathname.startsWith('/plan/api/')) return r.fulfill({json:[]});
 return r.fulfill({path:'/home/user/diary-planner/public'+u.pathname}).catch(()=>r.abort());});
await p.addInitScript(()=>{localStorage.setItem('plan_reviewer','ทดสอบ');localStorage.setItem('plan_month','2026-12')});
await p.goto('http://plan.test/plan/2026-12/'); await p.waitForTimeout(1000);
await p.locator('.fcard').first().click(); await p.waitForTimeout(400);
await p.click('#st-ok'); await p.waitForTimeout(500);
console.log(gets, JSON.stringify(posts), e); await b.close();
