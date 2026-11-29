import json, os, re
B='/tmp/claude-0/-home-user-powerpoint-coachtarn/ccfaed29-368c-55e2-9b0b-9e0213274b93/scratchpad/'
DAY='13'; slug='keep-trying-progress-log'
url=f'https://diaryplanners.com/blog/{slug}'
blog=open(B+'tryagain_blog.md').read()
image_text="ยังทำไม่ได้\nแค่ยังไม่ถึง\nรอบที่ทำได้"
cap_lines=[
"ลายมือหน้าแรกของสมุด เบี้ยวทุกเล่ม",
"ไข่ดาวฟองแรก ก็ไหม้ขอบ",
"พิมพ์ทีละนิ้ว กว่ามือจะจำแป้นได้",
"ที่ทำคล่องวันนี้ ก็เคยผ่านรอบที่ทำไม่ได้มาก่อน",
"คืนนี้จดไว้ว่า วันนี้ลองไปกี่ครั้งแล้ว",
"ขอให้รอบหน้าง่ายขึ้นอีกนิดนะ 🌱",
"",
"อ่านต่อ: หน้าจด \"ลองครั้งที่...\" ให้เห็นว่าเราค่อยๆ ดีขึ้น",
url]
caption="\n".join(cap_lines)
STYLE=("Cozy hand-drawn illustration in soft colored pencil and crayon on textured cream paper, sketchy dark-brown outlines, "
"warm palette with sage green as the main color plus small touches of terracotta, mustard and soft pink, visible pencil strokes, "
"calm and minimal, cute simple round-faced character with short hair in a loose sweater. Portrait 4:5. "
"No readable text, no letters, no numbers, no logos, no watermark; any writing on paper shows only scribbled wavy lines.")
prompt=(
"MAIN (cream paper): "+STYLE+" Scene in the upper 60% of the frame: the small round-faced character in a loose sage-green sweater sits at a small wooden desk under a warm desk lamp, "
"leaning in with a gentle, focused half-smile, slowly writing on one clean sheet whose scribbled lines are neat and even. Around the desk and on the floor lie five or six softly crumpled paper balls "
"with wobbly scribbles peeking out, plus a stubby pencil and a small eraser with crumbs. One earlier draft lies flat beside the neat sheet, its lines visibly messier, so the change is easy to see. "
"A mug of tea, a tiny potted plant. Quiet evening mood, no sports or exercise objects. Keep the bottom 40% of the frame plain, empty cream paper with nothing in it, for big Thai text added later in Canva.\n\n"
"ALT SCENE (same style, if the first feels busy): the same character climbing a short, gentle staircase made of four stacked notebooks of different colors, each step a little higher, "
"one foot on the third notebook, looking up calmly; a few crumpled paper balls at the foot of the stairs. Same empty bottom 40%.\n\n"
"DARK NIGHT-PAPER VARIANT: Same scene and character, but drawn on deep navy-blue textured paper as if at night, outlines in soft cream pencil, colors muted (sage, dusty terracotta, mustard), "
"the desk lamp giving a small warm yellow glow on the character and the neat sheet, a crescent moon visible through a small window. Visible crayon texture, calm and cozy, not gloomy. "
"Portrait 4:5, no text, no letters, no numbers. Keep the bottom 40% plain dark navy paper for cream-colored text.\n\n"
"CANVA: big bold text in 3 lines in the empty bottom area (dark brown on cream, or cream on navy for the dark variant), line 2-3 slightly smaller; no small label, no page name strip.")
why=("13 ม.ค. (วันพุธ) 21:00 อยู่ในสัปดาห์ที่ 3 ของเดือน (11-17) ราวสองสัปดาห์หลังปีใหม่ ช่วงที่แรงฮึดต้นปีเริ่มลด และกลางสัปดาห์ที่คนเหนื่อยงานแล้ว "
"ประโยค \"ยังทำไม่ได้\" ตรงกับความรู้สึกคนอ่านคืนนั้น (หลักหยุดนิ้วข้อ 3) แล้วต่อด้วยทางออก 21:00 เป็นช่วงปลอบใจตามข้อ 3 ของคู่มือ "
"วันนี้ยังไม่มีโพสต์เสริม ห่างภาพอารมณ์ \"ใจดีกับคนอื่น โดยไม่ลืมใจตัวเอง\" (20 ม.ค. 21:00) 7 วัน และเรื่องคนละมุม (ขีดเส้นกับคนอื่น / ลองซ้ำจนทำได้) "
"ห่างอัลบั้มดีขึ้นวันละ 1% (21 ม.ค.) 8 วัน และอัลบั้มโตเงียบๆ (17 ม.ค.) 4 วัน คนละฟอร์แมต (ภาพเดียวให้แชร์ vs อัลบั้มให้เซฟ) "
"วันข้างเคียงคือ 12 ม.ค. 09:00 (กฎ 2-2-2) 14 ม.ค. 20:00 (เงินพอใช้ถึงสิ้นเดือน) 15 ม.ค. 12:00 (Cornell) ไม่ชนเวลาและไม่ซ้ำเรื่อง "
"บล็อกลิงก์ภายในไปบทความวันที่ 3 (เริ่มจดบันทึก หน้าแรกยังไม่สวยก็ได้) ซึ่งลงก่อนแล้ว จึงไม่ลิงก์ไปโพสต์ที่ยังไม่ออก")
origin=("จากโพสต์เพจ FB \"บันทึกของคนเงียบ\" ที่เจ้าของเพจชอบ (ภาพนักมวยชกกระสอบ \"ความสำเร็จ ไม่ได้เกิดจาก ความพยายามครั้งเดียว\" / \"วันนี้ยังทำไม่ได้ พรุ่งนี้ลองใหม่ได้\") "
"เขียนใหม่ตามที่เจ้าของเพจขอให้ปรับเนื้อหา เก็บไว้แค่แก่น (ความคืบหน้ามาจากการลองหลายครั้ง) สิ่งที่เปลี่ยน: (1) คำบนภาพใหม่ทั้งหมด ไม่มีคำว่าความสำเร็จ ความพยายาม ครั้งเดียว พรุ่งนี้ ลองใหม่ "
"ใช้มุม \"รอบที่ทำได้\" แทน (2) ตัดป้าย \"บันทึกถึงตัวเอง\" และแถบชื่อเพจแบบต้นฉบับ (3) แคปชันใช้ตัวอย่างของเราเอง ลายมือหน้าแรก ไข่ดาว พิมพ์ทีละนิ้ว แทนปั่นจักรยานและว่ายน้ำ "
"ตัดประโยคไล่งาน/การเรียน/ใจ และ \"แข็งแรงขึ้นทั้งงาน ชีวิต ใจ\" (4) เพิ่มมุมการเขียน จดว่าวันนี้ลองไปกี่ครั้ง + บล็อกหน้า \"ลองครั้งที่...\" "
"(5) ภาพเปลี่ยนจากภาพถ่ายนักมวยโทนมืดเป็นภาพสีไม้ตัวละครฝึกเขียนกับกระดาษขยำ ไม่มีกีฬา (6) ไม่มีคำว่า ต้อง/ไม่ต้อง")
x={DAY:[{"time":"21:00","format":"ภาพเดียว (โพสต์เสริม ไม่นับในสัดส่วน) แนวอารมณ์ให้แชร์ + ลิงก์บล็อก",
 "image_text":image_text,"caption":caption,"why":why,"origin":origin,"prompt":prompt}]}
pc={DAY:{"slug":slug,"fb_caption":caption,
 "seo_title":"วิธีไม่ให้ท้อตอนยังทำไม่ได้ ด้วยหน้าจด ลองครั้งที่...",
 "meta_description":"วิธีไม่ให้ท้อตอนยังทำไม่ได้ ลองนับครั้งที่ลองแทนการนับว่าสำเร็จไหม พร้อมหน้าจด \"ลองครั้งที่...\" 4 บรรทัด ใช้ไม่ถึง 5 นาที เห็นว่าค่อยๆ ดีขึ้น",
 "main_keyword":"วิธีไม่ให้ท้อ",
 "keywords":["วิธีไม่ให้ท้อ","ยังทำไม่ได้ ท้อ","ฝึกซ้ำจนทำได้","พัฒนาตัวเองทีละนิด","จดบันทึกความคืบหน้า","สร้างนิสัยใหม่กี่วัน","บันทึกการฝึก"],
 "blog_md":blog}}
for name,obj in [('extras-pending-tryagain.json',x),('post-content-tryagain.json',pc)]:
    p=B+name; assert not os.path.exists(p) or 'tryagain' in name
    json.dump(obj,open(p,'w'),ensure_ascii=False,indent=2)
