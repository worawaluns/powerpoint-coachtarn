import { createRequire } from 'module'; const require=createRequire(import.meta.url); const {chromium}=require('playwright');
const fs=require('fs');const OUT='/tmp/claude-0/-home-user/ccfaed29-368c-55e2-9b0b-9e0213274b93/scratchpad/jreview/'; fs.mkdirSync(OUT,{recursive:true});
const b=await chromium.launch(); const e=[];
async function shot(url,name,vp){const p=await b.newPage({viewport:vp}); p.on('pageerror',x=>e.push(name+': '+x.message));
 await p.route('http://dp.test/**',r=>{let u=new URL(r.request().url()).pathname; if(u.endsWith('/'))u+='index.html'; for(const root of ['/home/user/diary-planner/dist','/home/user/diary-planner/public']){const f=root+u; if(fs.existsSync(f)) return r.fulfill({path:f});} return r.fulfill({status:404,body:'nf'})});
 await p.goto('http://dp.test'+url,{waitUntil:'networkidle'}).catch(()=>{}); await p.waitForTimeout(800);
 await p.evaluate(async()=>{for(let y=0;y<document.body.scrollHeight;y+=600){window.scrollTo(0,y);await new Promise(r=>setTimeout(r,60))}window.scrollTo(0,0)});
 await p.waitForTimeout(400); await p.screenshot({path:OUT+name+'.png',fullPage:true}); await p.close();}
await shot('/journal/','hub_m',{width:390,height:844});
await shot('/journal/','hub_d',{width:1280,height:900});
await shot('/journal/30-day-new-year-habit-challenge/','article_m',{width:390,height:844});
await shot('/journal/30-day-new-year-habit-challenge/','article_d',{width:1280,height:900});
await shot('/journal/articles/','list_m',{width:390,height:844});
console.log(e); await b.close();
