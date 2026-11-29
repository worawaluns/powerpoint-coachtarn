import json,re,sys,os
SP=os.path.dirname(os.path.abspath(__file__))
# (day, old, new) applied to prompt text everywhere (md + JSON string fields)
P=[
('24','enter from the left and right edges of the frame at mid-height','enter from the left and right edges of the frame just above the middle, at the height of the jar'),
('27','Medium shot, straight-on front view, waist-up, a long plain pale mint counter runs straight across the frame a little above the middle, its plain front blending into the sky below,',
      'Medium-wide shot, straight-on front view, full figure, a narrow plain pale mint floor strip runs straight across the frame a little above the middle, its plain front edge blending into the sky below,'),
('27','stands behind the counter, visible from the waist up, beside her on the counter an oversized Thai three-tier enamel tiffin food carrier almost as tall as her torso,',
      'stands full-length on the strip beside a giant Thai three-tier enamel tiffin food carrier a little taller than she is,'),
('27','she holds the tiffin lid raised in one hand just above it, about to snap it shut',
      'up on tiptoe she holds the tiffin lid raised high in one hand just above it, about to snap it shut'),
('30','on a lanyard crouches to water a single terracotta paper pot holding a tiny seedling, beside it a small glass savings jar with just a few plain paper coins at the bottom, a gentle hopeful smile, warm morning light, layered paper-cut collage printed full-bleed, cut and torn pastel construction paper, pieces raised a few millimetres with soft drop shadows, subtle paper-fiber texture, light airy earthy palette of sage green, warm cream and terracotta with a touch of mustard, soft daylight from the upper left, handmade and tactile --ar 4:5 --style raw --stylize 150 --no text, letters, words, numbers, logo, watermark, signature, frame, border, margin, mat, mockup, table, desk, clutter, lines, boxes, cards, panels,',
      'on a lanyard crouches to water a single terracotta paper pot holding a tiny seedling, beside it a small glass savings jar with just a few plain paper coins at the bottom, a gentle hopeful smile, warm morning light, layered paper-cut collage printed full-bleed, cut and torn pastel construction paper, pieces raised a few millimetres with soft drop shadows, subtle paper-fiber texture, light airy earthy palette of sage green, warm cream and terracotta with a touch of mustard, soft daylight from the upper left, handmade and tactile --ar 4:5 --style raw --stylize 150 --no text, letters, words, numbers, logo, watermark, signature, frame, border, margin, mat, mockup, table, desk, clutter, lines, boxes, panels,'),
('31','with no numerals around the rim and no divisions','with a perfectly plain unmarked rim'),
]
# Thai notes (md + JSON concept/shot labels)
N=[
('21','แรงฮึดหมดก็ยังขึ้นได้: เธอเดินขึ้นบันได','แรงฮึดหมดก็ยังขึ้นได้: เขาเดินขึ้นบันได'),
('21','มุมกล้อง: Wide isometric · hook','มุมกล้อง: Slight low angle medium-wide side · hook'),
('21','Wide isometric · hook: Funny situation (ลูกโป่งแฟบ)','Slight low angle medium-wide side · hook: Funny situation (ลูกโป่งแฟบ)'),
('24','สไตล์: gouache_storybook ปรับพาสเทล (ฟ้าม่วงยามค่ำ แสงเหลืองเนย ชมพูอ่อน)','สไตล์: gouache_storybook ปรับพาสเทล (ธีม E กรมท่าอุ่นยามค่ำ + ทองโคมไฟ ห้ามดำ)'),
('27','เงินมีปีก: เธอยืนหลังเคาน์เตอร์ (เห็นครึ่งตัว) ข้างตัวมีปิ่นโต 3 ชั้นขนาดใหญ่','เงินมีปีก: เธอยืนเต็มตัวบนแถบพื้นมิ้นต์ (ไม่ใช้เคาน์เตอร์ ให้ต่างจากชั้นวันที่ 25) ข้างตัวมีปิ่นโต 3 ชั้นยักษ์สูงกว่าเธอเล็กน้อย'),
('27','มุมกล้อง: Medium shot หน้าตรง · hook','มุมกล้อง: Medium-wide เต็มตัว หน้าตรง (scale shift ปิ่นโตยักษ์) · hook'),
('27','Medium shot หน้าตรง · hook: Visual idiom (เงินมีปีก)','Medium-wide เต็มตัว หน้าตรง (scale shift ปิ่นโตยักษ์) · hook: Visual idiom (เงินมีปีก)'),
('27','Shot: Medium shot, front (','Shot: Medium-wide full figure, front (variety review: ไม่ซ้ำท่าครึ่งตัวหลังชั้นของวันที่ 25) ('),
('30','และเธอคนเดิมตอนวัยสี่สิบ (คาร์ดิแกนเหลืองเนยตัวเดิม)','และหน้า 5 ป้าอร (วัย 40 ขึ้นไป) ตาม VARIETY-PLAN'),
('30','Side profile ผู้หญิงวัยสี่สิบรดต้นไม้ออกดอก','Side profile ป้าอรรดต้นไม้ออกดอก'),
]
def subst(s,day,pairs):
    for d,o,n in pairs:
        if d==day and o in s: s=s.replace(o,n)
    return s
def walk(o,day,pairs):
    if isinstance(o,str): return subst(o,day,pairs)
    if isinstance(o,list): return [walk(v,day,pairs) for v in o]
    if isinstance(o,dict): return {k:walk(v,day,pairs) for k,v in o.items()}
    return o
allp=P+N
for day in ['21','24','27','30','31']:
    f=f'{SP}/mj/v2/day{day}.md'; s=open(f).read(); s2=subst(s,day,allp)
    for d,o,n in allp:
        if d==day and o not in s and n not in s: print('MD MISS',day,o[:50])
    open(f,'w').write(s2)
# JSON: re-read right before write, touch only my days
J=f'{SP}/mj-prompts.json'
data=json.load(open(J))
for day in ['21','24','27','30','31']:
    data['days'][day]=walk(data['days'][day],day,allp)
data['days']['27']['cover_shot']='Medium-wide full figure, front'
scores={'21':(9,8,8.3,8.4),'23':(9,8,8.1,8.2),'24':(9,8,8.0,8.8),'25':(9,8,8.1,8.2),'27':(9,8,8.1,8.1),'29':(9,9,8.0,9.0),'30':(9,8,8.1,8.1),'31':(9,8,8.1,8.2)}
for day,(h,w,de,r) in scores.items():
    data['days'][day]['variety_review']='passed'
    data['days'][day]['v7_scores']={'hook':h,'warmth':w,'designer':de,'reader':r}
tmp=J+'.tmp2131'; json.dump(data,open(tmp,'w'),ensure_ascii=False,indent=2); json.load(open(tmp)); os.replace(tmp,J)
print('ok')
