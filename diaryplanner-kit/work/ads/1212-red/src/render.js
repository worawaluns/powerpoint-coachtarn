const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const D=__dirname;
const logo=fs.readFileSync(D+'/logo.svg','utf8').replace(/fill="[^"]*"/g,'fill="#ffffff"').replace('<svg','<svg style="height:46px;width:auto;display:block"');
const ST={pink:['pack-style-pink.webp','Strawberry Milk',22],brown:['pack-cozy-mocha.webp','Cozy Mocha',20],matcha:['pack-style-matcha.webp','Matcha Latte',18],classic:['sticker-set-pack-01.webp','Supply Pack',16],rika:['pack-rika.webp','RIKA Edition',47]};
const gold=`color:#EDCE6A;background:linear-gradient(180deg,#fff3b8 0%,#EDCE6A 38%,#d9b24a 100%);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;filter:drop-shadow(0 1.8px 19.8px rgba(0,0,0,.25)) drop-shadow(0 2px 0 rgba(90,20,10,.35));`;
function html(k){const [p2,n2,c2]=ST[k];
const cards=[['holly.png','Holly Jolly',16],[p2,n2,c2],['pack-essentials.webp','Essentials',6],['pack-month-by-month.webp','Month by Month',24]];
return `<!doctype html><html><head><meta charset=utf-8><style>
@font-face{font-family:Cin;src:url(cinzel-latin-600-normal.woff2)}@font-face{font-family:Pin;src:url(pinyon-script-latin-400-normal.woff2)}
@font-face{font-family:LS;src:url(LINESeedSansTH_Bd.ttf);font-weight:700}@font-face{font-family:LS;src:url(LINESeedSansTH_Rg.ttf);font-weight:400}@font-face{font-family:LS;src:url(LINESeedSansTH_XBd.ttf);font-weight:800}
body{margin:0;width:1600px;height:2000px;position:relative;overflow:hidden;font-family:LS}
.a{position:absolute}
.collab{top:38px;right:44px;display:flex;align-items:center;gap:18px;color:#fff;font:700 38px LS;filter:drop-shadow(0 2px 8px rgba(0,0,0,.35))}
.ttl{left:770px;top:150px;width:560px;text-align:center;line-height:.86}
.ttl div{white-space:nowrap;${gold}}
.cap{font-family:Pin;font-size:150px;vertical-align:-14px;margin-right:6px}
.sm{font-family:Cin;font-size:84px;letter-spacing:-2px}
.dl{top:606px;left:0;width:1600px;text-align:center;color:#fff;font:800 58px LS;letter-spacing:.5px;filter:drop-shadow(0 3px 10px rgba(0,0,0,.45))}
.dl b{color:#FFE08A}
.hero{left:290px;top:705px;width:1020px;border-radius:52px;filter:drop-shadow(0 24px 40px rgba(40,0,0,.55))}
.gl{filter:drop-shadow(0 0 10px rgba(255,226,140,.95)) drop-shadow(0 0 28px rgba(255,205,90,.75))}
.card{width:290px;filter:drop-shadow(0 14px 22px rgba(0,0,0,.45))}
.lb{width:350px;margin-left:-30px;white-space:nowrap;text-align:center;color:#fff;filter:drop-shadow(0 2px 6px rgba(0,0,0,.55))}
.lb .n{font:700 39px LS}.lb .c{font:400 37px LS;margin-top:2px}
</style></head><body>
<img class=a src=bg.webp style="left:0;top:0;width:1600px">
<div class="a collab">${logo}<svg width="40" height="40" viewBox="0 0 512 512"><path fill="#fff" d="M102 0 256 154 410 0 512 102 358 256 512 410 410 512 256 358 102 512 0 410 154 256 0 102z"/></svg><img src=avatar.webp style="width:74px;height:74px;border-radius:50%">Pinpin Crayon</div>
<div class="a ttl"><div><span class=cap>M</span><span class=sm>ERRY</span></div><div style="margin-top:-22px"><span class=cap>P</span><span class=sm>LANNING</span></div></div>
<div class="a dl">ราคานี้ <b>จำกัด 100 สิทธิ์แรก</b> เท่านั้น</div>
<img class="a hero" src=hero-${k}.webp>
<img class="a gl" src=hj07.webp style="left:20px;top:1010px;width:350px">
<img class="a gl" src=hj02.webp style="left:1262px;top:790px;width:300px">
<img class=a src=l99.png style="left:62px;top:1318px;width:460px">
${cards.map((c,i)=>`<img class="a card" src=${c[0]} style="left:${95+i*355}px;top:1560px"><div class="a lb" style="left:${95+i*355}px;top:1858px"><div class=n>${c[1]}</div><div class=c>${c[2]} ชิ้น</div></div>`).join('')}
<img class="a gl" src=hj15.webp style="left:1330px;top:1640px;width:250px">
</body></html>`}
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1600,height:2000},deviceScaleFactor:1});
for(const k of (process.argv[2]||'pink,brown,matcha,classic,rika').split(',')){fs.writeFileSync(D+'/t.html',html(k));await p.goto('file://'+D+'/t.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);await p.screenshot({path:D+'/bg2-'+k+'.png'});}
await b.close();})();
