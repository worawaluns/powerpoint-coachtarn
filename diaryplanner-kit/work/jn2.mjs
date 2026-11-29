import { createRequire } from 'module'; const require=createRequire(import.meta.url); const {chromium}=require('playwright');
const b=await chromium.launch(); const p=await b.newPage({viewport:{width:390,height:844}}); const e=[]; p.on('pageerror',x=>e.push(x.message));
await p.goto('file:///home/user/diary-planner/public/journal/30-day-new-year-habit-challenge/index.html'); await p.waitForTimeout(800);
console.log(await p.evaluate(()=>[document.documentElement.scrollWidth,document.body.scrollHeight,[...document.querySelectorAll('img')].map(i=>i.naturalWidth+'x'+i.naturalHeight+' '+i.getBoundingClientRect().width)]), e);
await p.screenshot({path:'/tmp/claude-0/-home-user/ccfaed29-368c-55e2-9b0b-9e0213274b93/scratchpad/stats/jfull.png',fullPage:true}); await b.close();
