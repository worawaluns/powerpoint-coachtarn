import json,re
S=open('jan-calendar.html').read()
style=re.search(r'const STYLE=(".*?");',S).group(1)
IMG={
1:"a cheerful young person in pajamas holding a warm mug by a sunny window on New Year morning, a small calendar showing a fresh page, a sleeping cat on a cushion",
2:"a relaxed person lying on a sofa under a blanket reading a book, the phone placed face down far away on a shelf, evening lamp light",
3:"an open notebook with a simple 30-box grid and a pencil, a few boxes ticked, a cup of cocoa and a small potted plant on a wooden desk",
4:"a person walking to work on a bright Monday morning with a tote bag, smiling at a friendly coworker waving, soft sunrise",
5:"a tall wobbly stack of papers and notebooks like a little mountain on a desk, a small person happily removing the top sheet",
6:"a glass jar slowly filling with coins on a windowsill, a tiny notebook beside it with tick marks, warm afternoon light",
7:"a tired but smiling person sitting on the bed edge at night, a small star sticker on their hand, a lamp glowing softly",
8:"a person at a desk on Friday evening writing three short lines in a weekly planner, sunset outside the window, a cup of tea",
9:"a hand sealing an envelope with a small heart sticker, a letter and pen on the desk, a calendar in the background",
10:"an open blank diary with a pencil resting on it and small doodled question marks floating above, cozy desk lamp",
11:"an office worker packing up the bag happily as the wall clock shows almost six, a finished checklist on the desk",
12:"a student at a library table writing neat notes in a notebook divided into three sections, a closed book beside it",
13:"a little clock character being pulled in different directions by a phone, a snack and a messy desk, a person reaching to hold the clock",
14:"a person tying shoelaces at a doorway ready to start a walk, a mid-month calendar on the wall, morning light",
15:"a single-page habit tracker grid on a clipboard with colorful ticks, a hand holding a pencil about to tick today",
16:"a kind teacher and a young student sitting together over a notebook, the teacher pointing encouragingly, a small chalkboard behind",
17:"a person in bed at night writing three lines in a small notebook by lamp light, the phone charging far away on a shelf",
18:"two coworkers at a coffee corner, one handing the other a small sticky note with a heart, warm morning light",
19:"a desk with one big note, three medium notes and five small notes neatly arranged, a person calmly choosing one",
20:"a notebook page with small colored mood circles for each day, colored pencils scattered around, a person thinking gently",
21:"a phone glowing softly like a tiny lantern in someone's hands on a dark street at night, a small house with a lit window ahead",
22:"a person at a desk politely holding up a hand while smiling, a pile of extra files being kindly pushed back, a notebook with short written lines",
23:"a person sleeping peacefully under a thick blanket, moonlight through the window, a small cat curled at the feet",
24:"an almost empty wallet next to a small notebook with one line per day, coins rolling away, evening desk lamp",
25:"a happy person holding a little envelope with a coin icon, a piggy bank smiling on the desk, morning light",
26:"three glass jars of different sizes labeled only with colored ribbons, coins being divided into them on a table",
27:"a tomato-shaped kitchen timer next to a single sheet of paper and a pencil, a focused person working calmly",
28:"a person alone at a desk late at night with a small lamp, a finished page in front of them, a soft smile, dark blue background",
29:"a person sitting cross-legged on the floor reviewing a calendar page with a pencil, a small cup of tea, late afternoon",
30:"a notebook with a grid where some boxes are ticked and some are empty, a small sprout growing from the page",
31:"a person waving goodbye to a January calendar page floating away, a February page arriving with small hearts, gentle sky"}
CTA={"img":"ให้คนแชร์ (ไม่ขอแชร์ในโพสต์)","car":"เซฟไว้ / ส่งให้เพื่อน","clip":"ดูจนจบ เก็บกลุ่มคนดูไว้ยิงแอด"}
P=[];
for l in open('compare/final-31.md'):
  c=[x.strip() for x in l.strip().strip('|').split('|')]
  if len(c)<9 or not c[0].isdigit(): continue
  d=int(c[0]);fmt=c[3]
  t="clip" if "คลิป" in fmt else ("car" if "อัลบั้ม" in fmt else "img")
  inner=c[6]
  if t=="car": slides=[s.strip() for s in re.split(r'\s*\d+\)\s*',inner) if s.strip()]
  elif t=="clip": slides=[s.strip() for s in re.split(r'\s*·\s*',inner) if s.strip()]
  else: slides=[]
  angle=(("ป้ายเล็ก: "+c[5]+"\n") if c[5] else "")+(inner if t=="img" else "")+("\n" if t=="img" else "")+"เหตุผล: "+c[8]
  ad=1 if (t=="clip" or "PDF" in fmt) else 0
  P.append([d,t,fmt+" เวลา "+c[2],c[4],angle.replace("·",","),"มาจากแผน "+c[7],CTA[t]+(" + โหลด PDF" if "PDF" in fmt else ""),ad,[s.replace("·",",") for s in slides],IMG[d]])
assert len(P)==31,len(P)
W=[{"name":"เปิดปีแบบใจฟู","idea":"อวยพรรับปี แล้วแจก challenge 30 วัน","start":1,"end":3},
{"name":"เริ่มเล็กๆ เลิกดองงาน","idea":"กฎ 2 นาที ออมวันละนิด วางแผนศุกร์เย็น","start":4,"end":10},
{"name":"จดให้เป็นนิสัย","idea":"จดสรุป เก็บเวลาคืน แจก habit tracker","start":11,"end":17},
{"name":"จัดงานและดูแลใจ","idea":"กฎ 1-3-5 mood tracker ปฏิเสธแบบสุภาพ","start":18,"end":24},
{"name":"เงินเดือนออกและปิดเดือน","idea":"แบ่งเงิน โฟกัส ทบทวนเดือนแรก","start":25,"end":31}]
data="const STYLE="+style+";\nconst WEEKS="+json.dumps(W,ensure_ascii=False)+";\n// [day, type, formatLabel, title, angle, source, cta, ad, slides[], imageSubject]\nconst P="+json.dumps(P,ensure_ascii=False)+";"
T=open('cal-template.html').read().replace('"feedback/"','"feedback2/"').replace('collection("feedback")','collection("feedback2")')
assert '__DATA__' in T
open('jan-calendar.html','w').write(T.replace('__DATA__',data))
for p in P[:3]+P[8:9]: print(p[:4],p[8][:3])
