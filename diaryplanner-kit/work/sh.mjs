import { createRequire } from 'module'; const require=createRequire(import.meta.url); const {chromium}=require('playwright');
const b=await chromium.launch(); const p=await b.newPage({viewport:{width:390,height:844}}); const errs=[]; p.on('pageerror',e=>errs.push(e.message));
await p.goto('file:///home/user/diary-planner/public/plan/index.html'); await p.waitForTimeout(700);
await p.locator('.fcard').first().click(); await p.waitForTimeout(600);
await p.screenshot({path:'/tmp/claude-0/-home-user/ccfaed29-368c-55e2-9b0b-9e0213274b93/scratchpad/stats/f_sheet.png'}); console.log(errs);
await b.close();
