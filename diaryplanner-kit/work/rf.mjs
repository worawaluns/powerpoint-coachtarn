import { createRequire } from 'module'; const require=createRequire(import.meta.url); const {chromium}=require('playwright');
const b=await chromium.launch(); const c=await b.newContext({viewport:{width:390,height:844}}); const p=await c.newPage(); const e=[]; p.on('pageerror',x=>e.push(x.message));
await p.goto('file:///home/user/diary-planner/public/plan/index.html'); await p.waitForTimeout(600);
await p.locator('.fcard').nth(13).click(); await p.waitForTimeout(500);
await p.locator('.refl summary').click(); await p.locator('.refl').scrollIntoViewIfNeeded(); await p.waitForTimeout(200);
console.log(await p.locator('.refl code').allTextContents(), e);
await p.locator('.refl').screenshot({path:'/tmp/claude-0/-home-user/ccfaed29-368c-55e2-9b0b-9e0213274b93/scratchpad/stats/ref.png'}); await b.close();
