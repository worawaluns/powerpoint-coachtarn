import { createRequire } from 'module'; const require=createRequire(import.meta.url); const {chromium}=require('playwright');
const b=await chromium.launch(); const p=await b.newPage({viewport:{width:390,height:844}}); const e=[]; p.on('pageerror',x=>e.push(x.message));
const posted=[];
await p.route('http://plan.test/**',async r=>{const u=new URL(r.request().url());
 if(u.pathname==='/plan/') return r.fulfill({path:'/home/user/diary-planner/public/plan/index.html',contentType:'text/html; charset=utf-8'});
 if(u.pathname==='/plan/api/review') return r.fulfill({json:[]});
 if(u.pathname==='/plan/api/links'){ if(r.request().method()==='POST'){const j=JSON.parse(r.request().postData());posted.push(j);return r.fulfill({json:{...j,updated_at:'x'}})} return r.fulfill({json:[{day:14,channel:'ig',url:'https://www.instagram.com/p/abc/'}]})}
 return r.fulfill({path:'/home/user/diary-planner/public'+u.pathname}).catch(()=>r.abort());});
await p.addInitScript(()=>localStorage.setItem('plan_reviewer','ทดสอบ'));
await p.goto('http://plan.test/plan/'); await p.waitForTimeout(1000);
await p.locator('.fcard').nth(13).click(); await p.waitForTimeout(400);
await p.locator('.refl summary').click(); await p.waitForTimeout(150);
console.log('ig val', await p.inputValue('#lin-ig'));
await p.fill('#lin-fb','https://www.facebook.com/diaryplanner/posts/123'); await p.click('[data-lsave=fb]'); await p.waitForTimeout(300);
await p.fill('#lin-ig','https://www.facebook.com/x/posts/1'); await p.click('[data-lsave=ig]'); await p.waitForTimeout(200);
console.log('toast', await p.textContent('#toast')); console.log(JSON.stringify(posted), e);
await p.locator('.refl').scrollIntoViewIfNeeded(); await p.locator('.refl').screenshot({path:'/tmp/claude-0/-home-user/ccfaed29-368c-55e2-9b0b-9e0213274b93/scratchpad/stats/links.png'}); await b.close();
