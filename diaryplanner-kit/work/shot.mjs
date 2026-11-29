import { createRequire } from 'module'; const require=createRequire(import.meta.url); const {chromium}=require('playwright');
const b=await chromium.launch(); const N='/tmp/claude-0/-home-user/ccfaed29-368c-55e2-9b0b-9e0213274b93/scratchpad/stats/';
for (const [f,out] of [['/home/user/diary-planner/public/plan/index.html','f_plan_m.png'],['/home/user/diary-planner/public/plan/stats/index.html','f_stats_m.png']]){
 const p=await b.newPage({viewport:{width:390,height:844}}); const errs=[]; p.on('pageerror',e=>errs.push(e.message));
 await p.route('**/plan/api/**',r=>r.fulfill({json:[]}));
 await p.goto('file://'+f); await p.waitForTimeout(900); await p.screenshot({path:N+out});
 const w=await p.evaluate(()=>document.documentElement.scrollWidth); console.log(out,'scrollW',w,'errs',errs);
}
await b.close();
