import json, re, os
OUT = os.path.dirname(os.path.abspath(__file__))
DAY = "25"
SLUG = "invest-in-yourself-3-jars"
URL = "https://diaryplanners.com/blog/" + SLUG

image_text = """1) ปก
ป้ายเล็กบน: เตรียมจด
บรรทัดใหญ่: 3 กระปุก ลงทุนกับตัวเอง
บรรทัดรอง: เวลา · สมาธิ · เงินออม
บรรทัดเล็ก: 11 ข้อ จดตามได้ในสมุดเล่มเดียว

2) กระปุกที่ 1: เวลา
หัวข้อ: กระปุกเวลา
บรรทัดเล็ก: หยอดวันละนิด ให้เรื่องที่อยากเก่ง
1. นัดกับตัวเองในปฏิทิน
   เขียนลงแพลนเนอร์เหมือนนัดสำคัญ เช่น อังคารกับพฤหัส 2 ทุ่ม 20 นาที
2. ฝึกทีละทักษะ มีสมุดบันทึกการฝึก
   เลือกเรื่องเดียวต่อ 3 เดือน จด: วันที่ / ฝึกอะไร / ติดตรงไหน
3. คอร์สฟรีออนไลน์ เรียนจบทีละคอร์ส
   หัวกระดาษ: ชื่อคอร์ส / จบภายในวันที่ / เอาไปใช้กับงานไหน
4. ซ้อมพูดก่อนเจอของจริง
   เขียน 3 หัวข้อ แล้วอัดเสียงเล่า 1 นาที ฟังย้อน 1 รอบ

3) กระปุกที่ 2: สมาธิ
หัวข้อ: กระปุกสมาธิ
บรรทัดเล็ก: ใจอยู่กับอะไร สิ่งนั้นก็โต
5. สมุดเก็บไอเดีย
   คิดออกตอนไหน จดตอนนั้น เบี้ยวก็ได้ คืนวันอาทิตย์วงไว้ 1 อันที่จะลอง
6. ถาม 2 ข้อ ก่อนเชื่อ
   เจอโพสต์ที่อยากกดแชร์ ถามตัวเองว่า ใครพูด / หลักฐานมาจากไหน
7. นับครั้งที่มือถือดึงเราไป
   ลอง 1 วัน ขีด 1 ขีดทุกครั้งที่เปิดแอปแบบไม่ได้ตั้งใจ
8. คนที่อยากเรียนรู้ด้วย
   เดือนละ 1 ชื่อ ส่งคำถามสั้นๆ 1 ข้อ หรือขอบคุณที่เขาแบ่งปัน

4) กระปุกที่ 3: เงินออม
หัวข้อ: กระปุกเงินออม
บรรทัดเล็ก: เงินเดือนเข้า หยอดก่อนใช้
9. ออมก่อน ใช้ทีหลัง
   วันเงินเดือนออก แยกเงินออมไว้อีกบัญชีก่อน แล้วติ๊ก "ออมแล้ว" ในแพลนเนอร์
   ตัวอย่าง: 10% ของ 18,000 = 1,800 บาท
10. ซองงบเรียนรู้
   กันก้อนเล็กไว้ค่าหนังสือหรือเวิร์กช็อป เช่น 300 บาท ใช้ไม่หมด ยกไปเดือนหน้า
11. เขียน 1 บรรทัด ก่อนจ่ายค่าเรียน
   "เรียนแล้วจะเอาไปใช้กับ ___" ถ้ายังเติมไม่ได้ ลองของฟรีก่อน

5) ปิด + หน้าจด (กรอกเองได้)
หัวข้อ: งบตัวเองเดือนนี้
เวลา: นัดกับตัวเอง วัน ____ เวลา ____ / ทักษะที่ฝึก ____
สมาธิ: ไอเดียที่จะลอง ____ / คนที่อยากถาม ____
เงินออม: ออมแล้ว ____ บาท ☐ / งบเรียนรู้ ____ บาท
บรรทัดล่าง: เลือกกระปุกละ 1 ข้อก็พอ
ชวนเซฟ: เซฟไว้ เปิดใหม่ทุกวันเงินเดือนออก"""

fb_caption = """ใครเงินเดือนออกแล้ว ก่อนแบ่งไปจ่ายบิล ลองแบ่งส่วนหนึ่งไว้ให้ตัวเองด้วย
เราหยอด 3 กระปุกทุกเดือน: เวลา สมาธิ และเงินออม
นัดกับตัวเองในปฏิทิน / สมุดเก็บไอเดีย / ออมก่อนใช้ อีก 8 ข้ออยู่ในอัลบั้ม
เซฟไว้ เปิดใหม่ทุกวันเงินเดือนออก 🫙
อ่านวิธีทำทุกข้อ พร้อมหน้าจดงบตัวเอง ได้ที่นี่
""" + URL

why = ("25 ม.ค. 2027 (วันจันทร์) เป็นวันเงินเดือนออกของคนทำงานจำนวนมาก และเป็นเงินเดือนก้อนแรกของปีสำหรับคนที่รับวันที่ 25 "
       "คนกำลังนั่งแบ่งเงินอยู่แล้ว กรอบ \"หยอด 3 กระปุก\" จึงเข้ากับอารมณ์ของวันพอดี และกระปุกเงินออมพูดแค่การออมกับการจัดงบ "
       "ลง 20:00 เพราะเงินเข้าตั้งแต่เช้า พอตกค่ำคนกลับถึงบ้าน มีเวลาเปิดสมุดกรอกหน้างบตัวเองและโอนเงินออมได้ทันที (ช่วงเซฟอัลบั้มตามคู่มือคือ 12:00 หรือ 20:00) "
       "วันที่ 25 ยังว่าง และโพสต์เสริมก่อนหน้าเคยเลี่ยงวันนี้ไว้ เพราะคนสนใจเรื่องเงินมากกว่า โพสต์นี้มีเรื่องเงินอยู่ด้วยจึงลงวันนี้ได้พอดี "
       "ระยะห่าง: ห่างวันที่ 2 (8 สิ่งเปลี่ยนชีวิต) 23 วัน ห่างวันที่ 17 (เก่งขึ้นเงียบๆ) 8 วัน และห่างวันที่ 21 (วันละ 1%) 4 วัน "
       "สามโพสต์นั้นเป็นลิสต์นิสัยหรือแนวคิดรายข้อ ส่วนโพสต์นี้เป็นกรอบแบ่งงบ 3 ก้อน (เวลา สมาธิ เงินออม) พร้อมหน้ากรอกรายเดือน ใช้ซ้ำได้ทุกวันเงินเดือนออก "
       "ข้อที่ซ้ำกับวันที่ 2, 17 และ 21 ถูกตัดหรือเปลี่ยนมุมไว้แล้ว เช่น ไม่มีข้อเขียนเป้า 1 บรรทัด ไม่มีข้ออ่านหรือฟังแล้วจด 1 บรรทัด ไม่มีข้อเขียนก่อนโกรธ และไม่มีข้ออยู่ใกล้คนคิดบวก "
       "วันที่ 24 (20:00) เป็นประโยคปลอบใจ อารมณ์คนละแบบกับโพสต์นี้ "
       "เรื่องดีไซน์: 5 รูป ปก > กระปุกละ 1 รูป (หัวกระปุกตัวใหญ่ ข้อละ 2 บรรทัด) > รูปปิดเป็นหน้ากรอก \"งบตัวเองเดือนนี้\" ใช้พื้นเดียวกันทุกหน้าข้อ แล้วเปลี่ยนสีป้ายหัวตามกระปุก (เวลา=เขียวเสจ สมาธิ=มัสตาร์ด เงินออม=เทอร์ราคอตตา)")

origin = ("จากโพสต์ Lemon8 ที่เจ้าของเพจชอบ \"21 วิธีลงทุนในตัวเอง\" (@purelymeq / tallmeo.o) เก็บไว้แค่แก่นความคิดเรื่องลงทุนกับตัวเอง แล้วทำโครงใหม่ทั้งหมด "
          "(1) ปกเปลี่ยนจากลิสต์ 21 ข้อ เป็น \"3 กระปุก ลงทุนกับตัวเอง\" แบ่งเป็น 3 กลุ่ม เวลา / สมาธิ / เงินออม รวม 11 ข้อ "
          "(2) เขียนทุกบรรทัดใหม่ เปลี่ยนลำดับ ใส่ตัวอย่างของเราเอง (นัดอังคาร-พฤหัส 2 ทุ่ม, 10% ของ 18,000, ซองงบ 300 บาท, ฝึกทำสไลด์และภาษาญี่ปุ่น) และทุกข้อมีจุดให้จด: นัดในแพลนเนอร์ สมุดบันทึกการฝึก หัวกระดาษคอร์ส สมุดเก็บไอเดีย ขีดนับมือถือ หน้างบตัวเอง "
          "(3) เพิ่มข้อของเราที่ต้นฉบับไม่มี: นัดกับตัวเองในปฏิทิน, ถาม 2 ข้อก่อนเชื่อ, ซองงบเรียนรู้, เขียน 1 บรรทัดก่อนจ่ายค่าเรียน และหน้ากรอกรายเดือน "
          "(4) ตัดชื่อแพลตฟอร์มคอร์สและชื่อทักษะเฉพาะ (Coding/AI) ใช้คำกลาง \"คอร์สฟรีออนไลน์\" แทน "
          "ข้อที่ตัดและเหตุผล: ศึกษาการลงทุน หุ้น กองทุน คริปโต อสังหา (กฎแบรนด์ไม่แนะนำการลงทุน) / สร้างรายได้หลายทาง และทักษะการขาย (ห้ามเรื่องรายได้เสริมและธุรกิจ) / "
          "ออกกำลังกาย กินอาหารดี และนอนให้พอ (ไม่พูดเรื่องร่างกาย อาหาร และคำอ้างสุขภาพ) / ลงทุนกับบุคลิก แต่งตัว ภาษากาย (เรื่องรูปลักษณ์ ไม่ใช่แนวเพจ) / "
          "ฝึกสมาธิและสติ กับฝึกบริหารอารมณ์ (เลี่ยงคำอ้างผลต่อใจ และซ้ำกับวันที่ 17 และ 21 ที่มีข้อจดอารมณ์แล้ว) / อยู่กับคนคิดบวก (ซ้ำวันที่ 2 และ 17 จึงเปลี่ยนเป็นข้อ \"คนที่อยากเรียนรู้ด้วย\") / "
          "อ่านหนังสือวันละ 10-20 หน้า (ซ้ำวันที่ 2 และ 21 จึงรวมไว้ในข้อคอร์สและซองงบค่าหนังสือ) / ตั้งเป้าหมายชีวิต (ซ้ำวันที่ 17 จึงย้ายไปเป็นหน้ากรอกงบตัวเองรายเดือน) / ลงมือทำ (กลายเป็นรูปปิด \"เลือกกระปุกละ 1 ข้อ\") "
          "(5) เปลี่ยนภาพจากภาพถ่ายห้องนอนโทนชมพูเทากับกล่องข้อความขาว เป็นภาพสีไม้บนกระดาษครีม ขวดโหล 3 ใบ")

STYLE = ("Cozy hand-drawn illustration in soft colored pencil and crayon on textured cream paper, sketchy dark-brown outlines, "
         "warm palette with sage green as the main color plus small touches of terracotta, mustard and soft pink, visible pencil strokes, "
         "calm and minimal, gentle evening mood. Portrait 4:5.")
prompt = ("COVER PROMPT:\n" + STYLE + "\n"
          "COVER: In the lower 40% of the page, three small round glass jars stand in a row on a simple wooden desk edge, each with a cork lid. "
          "Jar 1 holds a few tiny doodled clocks and a small sand hourglass. Jar 2 holds a glowing little desk-lamp light and a few folded paper notes with scribbled lines. "
          "Jar 3 holds a handful of plain round coins with no markings. A cute simple round-faced character with short hair in a loose sweater sits beside the jars, "
          "gently dropping one coin into the third jar, an open notebook with scribbled lines lying next to them. A few soft pencil sparkle marks around the jars. "
          "The upper 55% of the page is plain cream paper with very light texture, completely empty, for a big headline and two small lines added later in Canva. "
          "No readable text, no letters, no numbers, no labels on the jars, no logos, no watermark; the notebook and notes show only scribbled lines.\n\n"
          "ITEM BACKGROUND PROMPT (reuse for images 2-5; change only the color of the header tag in Canva per jar):\n" + STYLE + "\n"
          "ITEM BACKGROUND: Plain textured cream paper. A large empty rounded rectangle panel in very light translucent white with a thin soft pencil edge fills the center, "
          "about 82% of the width and 72% of the height, left completely blank for a header and four short items to be added later in Canva. "
          "Above the panel, a small empty pill-shaped tag outline for the jar name. Only tiny doodles in the bottom corners, outside the panel: "
          "on the left a small round glass jar with a cork lid, on the right a pencil resting on a small closed notebook, and a few small sage leaves. "
          "Keep the panel area flat and evenly lit so dark text reads clearly. No text, no letters, no numbers, no logos, no watermark anywhere in the image.")

seo_title = "ลงทุนกับตัวเอง 3 กระปุก เวลา สมาธิ เงินออม 11 ข้อ"
meta_description = "ลงทุนกับตัวเองแบบเริ่มได้เดือนนี้ แบ่งเป็น 3 กระปุก เวลา สมาธิ และเงินออม รวม 11 ข้อพร้อมตัวอย่าง และหน้าจดงบตัวเองให้กรอกทุกวันเงินเดือนออก"
main_keyword = "ลงทุนกับตัวเอง"
keywords = ["ลงทุนในตัวเอง", "พัฒนาตัวเอง", "วางแผนพัฒนาตัวเอง", "สมุดจดไอเดีย", "งบเรียนรู้", "ออมก่อนใช้", "เงินเดือนออกทำอะไรดี", "คอร์สฟรีออนไลน์"]

blog_md = open(os.path.join(OUT, "investself_blog.md"), encoding="utf8").read()

extras = {DAY: [{"time": "20:00",
                 "format": "อัลบั้ม 5 รูป (ปก + 3 กระปุก กระปุกละรูป + ปิดแบบหน้ากรอก) โพสต์เสริม ไม่นับในสัดส่วน",
                 "image_text": image_text, "caption": fb_caption, "why": why, "origin": origin, "prompt": prompt}]}
content = {DAY: {"slug": SLUG, "fb_caption": fb_caption, "seo_title": seo_title, "meta_description": meta_description,
                 "main_keyword": main_keyword, "keywords": keywords, "blog_md": blog_md}}

json.dump(extras, open(os.path.join(OUT, "extras-pending-investself.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
json.dump(content, open(os.path.join(OUT, "post-content-investself.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
