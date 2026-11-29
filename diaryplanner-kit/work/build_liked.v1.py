import os
import json,glob,re
EX=json.load(open('extras.json'))
for f in sorted(glob.glob('extras-pending-*.json')):
  for k,v in json.load(open(f)).items(): EX.setdefault(k,[]).extend(v)
def clean(s): return re.sub(r'\s*\(?(โพสต์เสริม\s*)?ไม่นับในสัดส่วน\)?','',s).replace('()','').strip()
P=[]
for d in range(1,32):
  v=EX.get(str(d))
  if not v: P.append([d,"none","","","","","",0,[],""]); continue
  x=v[0]
  t="clip" if "วิดีโอ" in x["format"] else ("car" if "อัลบั้ม" in x["format"] else "img")
  slides=[s for s in x["image_text"].split("\n") if s.strip()]
  title=re.sub(r'^.*?บรรทัดใหญ่:\s*','',next((s for s in slides if 'บรรทัดใหญ่' in s or 'หัวใหญ่' in s),slides[0])).replace('หัวใหญ่:','').strip()
  title={"1": "ชาเลนจ์ชีวิตดีขึ้นใน 30 วัน", "2": "8 สิ่ง ที่จะเปลี่ยนชีวิตคุณ ภายใน 1 ปี", "3": "Just make it exist first / แค่ทำให้มันเกิดขึ้นก่อน แล้วค่อยทำให้ดีขึ้นทีหลัง", "4": "9 กฎในการพัฒนาตัวเอง / เปลี่ยนเป็นเวอร์ชันที่ดีกว่าเดิมในปีใหม่", "6": "HOW TO จดโน้ตแบบมี \"คุณภาพ\"", "10": "Reset life / พักยังไงให้ยิ่ง Productive", "12": "เลิกขี้เกียจ ด้วยกฎ 2-2-2", "13": "ความสำเร็จ ไม่ได้มาจากความพยายามครั้งเดียว / วันนี้ยังทำไม่ได้ พรุ่งนี้ค่อยลองใหม่", "14": "HOW TO 4 วิธี พัฒนาตัวเองด้านการเงิน", "15": "วิธีจดโน้ตแบบ \"คนเรียนรู้ไว\" ด้วยเทคนิค Cornell Method", "17": "16 แนวคิด \"พัฒนาตัวเองเงียบๆ\"", "20": "เป็นคนใจดี / ที่มีขอบเขต", "21": "การพัฒนาตัวเองวันละ 1%", "23": "5 เทคนิคจดโน้ต ที่ทำให้โน้ตสวยขึ้น", "24": "7 \"ประโยคเปลี่ยนชีวิต\"", "25": "11 วิธีลงทุนในตัวเอง", "27": "แจกสูตรเก็บเงิน 50-30-20", "29": "คบคนพลังดี / เลือกคน เลือกพลังงาน", "30": "จัดเงินตามช่วงอายุ", "31": "นาฬิกาชีวิต"}.get(str(d),title)
  WO=json.load(open('why-override.json'))
  VT=json.load(open('video-titles.json')) if os.path.exists('video-titles.json') else {}
  title=VT.get(str(d),title)
  angle="เหตุผลที่ลงวันนี้: "+WO.get(str(d),x['why'])
  P.append([d,t,clean(x["format"])+" เวลา "+x["time"],title,angle,"ที่มา: "+x["origin"],"",0,slides,x["prompt"]])
W=[{"name":"สัปดาห์แรกของปี","idea":"หัวข้อที่ไอซ์เลือก","start":1,"end":3},{"name":"สัปดาห์ 2","idea":"หัวข้อที่ไอซ์เลือก","start":4,"end":10},{"name":"สัปดาห์ 3","idea":"หัวข้อที่ไอซ์เลือก","start":11,"end":17},{"name":"สัปดาห์ 4","idea":"หัวข้อที่ไอซ์เลือก","start":18,"end":24},{"name":"สัปดาห์ 5","idea":"หัวข้อที่ไอซ์เลือก","start":25,"end":31}]
import os
C=json.load(open('post-content.json')) if os.path.exists('post-content.json') else {}
for f in sorted(glob.glob('post-content-*.json')): C.update(json.load(open(f)))
data='const VIDEOS={"7":"v02.mp4","9":"v01.mp4","22":"v03.mp4"};\nconst CONTENT='+json.dumps(C,ensure_ascii=False)+';\nconst EXTRA={};\nconst STYLE="";\nconst WEEKS='+json.dumps(W,ensure_ascii=False)+';\nconst P='+json.dumps(P,ensure_ascii=False)+';'
T=open('cal-template.html').read()
R=[('"feedback/"','"feedback4/"'),('collection("feedback")','collection("feedback4")'),
('const FMTS={car:"อัลบั้ม",clip:"คลิป",img:"ภาพ",quiz:"ควิซ"}','const FMTS={car:"อัลบั้ม",clip:"วิดีโอ",img:"ภาพเดียว",quiz:"อ้างอิง"}'),
('function postBtn(p){return','function postBtn(p){if(p[1]==="none")return `<span class="empty" style="color:#9aa0a6;font-size:12px">ว่าง</span>`;return'),
('<h2 id="m-title">${esc(p[3])}</h2><p>${esc(p[4])}</p>','<h2 id="m-title">${esc(p[3])}</h2><p style="white-space:pre-line">${esc(p[4])}</p>'),
('<h3>รูปในอัลบั้ม</h3>','<h3>ข้อความบนภาพ / ทีละรูป</h3>'),
('<div class="row"><span class="pill">${esc(p[2])}</span>','${VIDEOS[d]?`<div class="sec"><h3>ดูคลิป</h3><video src="${VIDEOS[d]}" controls playsinline preload="metadata" style="width:100%;max-width:360px;border-radius:12px;background:#000;display:block"></video></div>`:""}<div class="row"><span class="pill">${esc(p[2])}</span>'),
('<div class="sec"><h3>แหล่งอ้างอิง / CTA</h3>','${CONTENT[d]?`<div class="sec"><h3>แคปชัน Facebook</h3><div class="prompt" style="white-space:pre-line">${esc(CONTENT[d].fb_caption)}</div><div class="row"><button class="btn ghost" type="button" id="cp-fb">ก๊อปแคปชัน</button></div></div><div class="sec"><h3>บทความบล็อก (diaryplanners.com/blog/${esc(CONTENT[d].slug)})</h3><p style="font-size:13px">SEO title: ${esc(CONTENT[d].seo_title)}<br>Meta: ${esc(CONTENT[d].meta_description)}<br>คำค้นหลัก: ${esc(CONTENT[d].main_keyword)}</p><details open><summary style="cursor:pointer;font-weight:600">เปิดอ่านบทความเต็ม</summary><div class="prompt" style="white-space:pre-wrap;max-height:60vh;overflow:auto">${esc(CONTENT[d].blog_md)}</div></details><div class="row"><button class="btn ghost" type="button" id="cp-blog">ก๊อปบทความ (Markdown)</button></div></div>`:""}'),
('document.getElementById("st-ok").onclick=','if(CONTENT[d]){document.getElementById("cp-fb").onclick=e=>copyText(CONTENT[d].fb_caption,e.currentTarget);document.getElementById("cp-blog").onclick=e=>copyText(CONTENT[d].blog_md,e.currentTarget);}\n document.getElementById("st-ok").onclick='),
('const items=P.filter(p=>p[9]);','const items=P.filter(p=>p[9]&&p[1]!=="none");'),
('if(open>1){open--;renderModal(false)}','{let n=open-1;while(n>=1&&P[n-1][1]==="none")n--;if(n>=1){open=n;renderModal(false)}}'),
('if(open<31){open++;renderModal(false)}','{let n=open+1;while(n<=31&&P[n-1][1]==="none")n++;if(n<=31){open=n;renderModal(false)}}'),
('<b>${31-ok-chg-rev}</b>','<b>${P.filter(p=>p[1]!=="none").length-ok-chg-rev}</b>')]
for a,b in R:
  assert a in T,a; T=T.replace(a,b)
T=T.replace('<p style="font-size:14px">${esc(p[5])}<br>${esc(p[6])}</p></div>','',1)
T=T.replace('<p style="white-space:pre-line">${esc(p[4])}</p>','',1)
T=T.replace('<h3>Prompt เจนภาพ</h3>','<h3>Prompt เจนภาพ (ก๊อปไปวางได้เลย)</h3>')
open('jan-calendar.html','w').write(T.replace('__DATA__',data))
print([ (p[0],p[3]) for p in P if p[1]!="none"])
