import json,re
S=open('jan-calendar.html').read()
style=re.search(r'const STYLE=(".*?");',S).group(1)
D=json.load(open('compare/final-v2.json'))
K={"video":"clip","howto":"car","ref":"quiz","emo":"img"}
P=[]
EX=json.load(open('extras.json'))
import glob
for f in sorted(glob.glob('extras-pending-*.json')):
  for k,v in json.load(open(f)).items(): EX.setdefault(k,[]).extend(v)
for o in sorted(D,key=lambda x:x["day"]):
  parts=[]
  if o["tag"]: parts.append("ป้ายเล็ก: "+o["tag"])
  parts.append(o["angle"])
  if o["hooks"]: parts.append("hook ที่คิดไว้:\n- "+"\n- ".join(o["hooks"]))
  if o["blog_outline"]: parts.append("บทความบล็อก ("+o["blog_slug"]+"):\n- "+"\n- ".join(o["blog_outline"]))
  if o["verify"]: parts.append("ตรวจ: "+o["verify"])
  src=o["source"]+((" "+o["source_url"]) if o["source_url"] else "")
  P.append([o["day"],K[o["kind"]],o["format"]+" เวลา "+o["time"],o["cover"],"\n\n".join(parts),"แหล่ง: "+src+"  (มาจากแผน "+o["from"]+")",o["cta"],1 if o["kind"]=="video" or "PDF" in o["format"] else 0,o["slides"],o["image_subject"]])
assert len(P)==31 and [p[0] for p in P]==list(range(1,32))
W=[{"name":"เปิดปีด้วยเป้าที่ทำได้จริง","idea":"กำลังใจปีใหม่ เขียนเป้า แจกโจทย์เขียน 30 วัน","start":1,"end":3},
{"name":"จัดงานให้อยู่มือ","idea":"งานเสร็จทันเวลา งานสำคัญได้ทำ งานไม่หลุด","start":4,"end":10},
{"name":"เขียนให้ใจเบา หัวโล่ง","idea":"เขียนระบาย เขียนตอนเช้า สร้างนิสัย","start":11,"end":17},
{"name":"จำได้ ใช้เงินเป็น","idea":"เทคนิคจำ นิสัยใหม่ กฎ 24 ชั่วโมง เลือกงาน 80/20","start":18,"end":24},
{"name":"เงินเหลือเก็บ และปิดเดือน","idea":"เก็บเงิน แบ่งเงินเดือน รวมสูตรจัดการชีวิต","start":25,"end":31}]
data="const EXTRA="+json.dumps(EX,ensure_ascii=False)+";\nconst STYLE="+style+";\nconst WEEKS="+json.dumps(W,ensure_ascii=False)+";\nconst P="+json.dumps(P,ensure_ascii=False)+";"
T=open('cal-template.html').read()
R=[('"feedback/"','"feedback3/"'),('collection("feedback")','collection("feedback3")'),
('const FMTS={car:"อัลบั้ม",clip:"คลิป",img:"ภาพ",quiz:"ควิซ"}','const FMTS={car:"How-to",clip:"วิดีโอ",img:"อารมณ์",quiz:"อ้างอิง"}'),
('id="f-car">อัลบั้ม','id="f-car">How-to'),('id="f-clip">คลิป','id="f-clip">วิดีโอ'),('id="f-img">ภาพเดี่ยว','id="f-img">ภาพอารมณ์'),
('<i style="background:var(--d-car)"></i>อัลบั้ม','<i style="background:var(--d-car)"></i>How-to'),
('<i style="background:var(--d-clip)"></i>คลิป','<i style="background:var(--d-clip)"></i>วิดีโอ'),
('<i style="background:var(--d-img)"></i>ภาพเดี่ยว','<i style="background:var(--d-img)"></i>ภาพอารมณ์'),
('<i style="background:var(--d-quiz)"></i>ควิซ','<i style="background:var(--d-quiz)"></i>อ้างอิง'),
('<h2 id="m-title">${esc(p[3])}</h2><p>${esc(p[4])}</p>','<h2 id="m-title">${esc(p[3])}</h2><p style="white-space:pre-line">${esc(p[4])}</p>'),
('<h3>รูปในอัลบั้ม</h3>','<h3>ลำดับเนื้อหา</h3>'),
('${FMTS[p[1]]}${p[7]?" แอด":""}</span>','${FMTS[p[1]]}${p[7]?" แอด":""}${EXTRA[p[0]]?" +เสริม":""}</span>'),
('<div class="sec"><h3>แหล่งอ้างอิง / CTA</h3>','${(EXTRA[d]||[]).map((x,i)=>`<div class="sec" style="border:2px solid #111418;border-radius:12px;padding:12px"><h3>โพสต์เสริม ${esc(x.time)} ${esc(x.format)}</h3><p style="white-space:pre-line;font-size:14px"><b>ข้อความบนภาพ</b>\n${esc(x.image_text)}\n\n<b>แคปชัน</b>\n${esc(x.caption)}\n\n<b>เหตุผลที่ลงวันนี้</b> ${esc(x.why)}\n<b>ที่มา</b> ${esc(x.origin)}</p><div class="prompt">${esc(x.prompt)}</div><div class="row"><button class="btn ghost xcp" type="button" data-i="${i}">ก๊อป prompt ภาพเสริม</button><button class="btn ghost xcc" type="button" data-i="${i}">ก๊อปแคปชัน</button></div></div>`).join("")}<div class="sec"><h3>แหล่งอ้างอิง / CTA</h3>'),
('document.getElementById("st-ok").onclick=','document.querySelectorAll(".xcp").forEach(b=>b.onclick=e=>copyText(EXTRA[d][+b.dataset.i].prompt,e.currentTarget));document.querySelectorAll(".xcc").forEach(b=>b.onclick=e=>copyText(EXTRA[d][+b.dataset.i].caption,e.currentTarget));\n document.getElementById("st-ok").onclick=')]
for a,b in R:
  assert a in T,a; T=T.replace(a,b)
# add filter chip for ref
m=re.search(r'<button class="chip" type="button" data-f="img"[^>]*>[^<]*</button>',T)
T=T.replace(m.group(0),m.group(0)+m.group(0).replace('data-f="img"','data-f="quiz"').replace('id="f-img"','id="f-quiz"').replace('ภาพอารมณ์','อ้างอิง'))
open('jan-calendar.html','w').write(T.replace('__DATA__',data))
