import json, re, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
DAY = "23"
SLUG = "neat-notes-look"
URL = "https://diaryplanners.com/blog/" + SLUG

image_text = """1) ปก
ป้ายเล็กบน: เตรียมจด
บรรทัดบน: จดไว้เยอะ แต่เปิดกลับมาหาไม่เจอ!
บรรทัดใหญ่: โน้ตเป็นระเบียบ เปิดทวนง่าย
บรรทัดเล็ก: 5 ทริค ใช้ได้ทั้งสมุดและแท็บเล็ต

2) ข้อ 1
หัวข้อ: ไล่ขนาดหัวข้อ 3 ระดับ
บรรทัดเล็ก: มองแวบเดียว รู้ว่าเรื่องไหนใหญ่ เรื่องไหนย่อย
เนื้อหา: หัวใหญ่ใช้เส้นหนาที่สุด หัวรองเส้นกลาง เนื้อหาเส้นเล็กที่ยังอ่านสบาย เว้น 1 บรรทัดก่อนขึ้นหัวใหม่ แล้วขีดเส้นใต้หัวใหญ่ด้วยสีอ่อนสีเดียวกันทุกหน้า
ตัวอย่าง: หัวบท ปากกาหัวตัด / หัวย่อย 0.7 มม. / เนื้อหา 0.4 มม.

3) ข้อ 2
หัวข้อ: 4 สี สีละ 1 หน้าที่
บรรทัดเล็ก: สีน้อยลง แต่อ่านง่ายขึ้น
เนื้อหา: เลือกสีเข้ม 1 สีไว้เขียนเนื้อหา แล้วเพิ่มสีอ่อนอีก 3 สี ให้แต่ละสีทำงานเดียว ใช้ชุดเดิมทุกวิชา เปิดหน้าไหนก็อ่านออก
พาเลตของเรา: น้ำเงินเข้ม = เนื้อหา / เหลืองมัสตาร์ด = คำสำคัญ นิยาม / ส้มอิฐ = ตัวเลข วันที่ สูตร / ฟ้าอ่อน = ตัวอย่าง

4) ข้อ 3
หัวข้อ: เว้นขอบซ้าย ไว้วาดไอคอน
บรรทัดเล็ก: ไอคอน 4 ตัว ใช้ซ้ำได้ทุกหน้า
เนื้อหา: ตีเส้นขอบซ้ายกว้างราว 2 ซม. เนื้อหาเขียนฝั่งขวา ขอบซ้ายเก็บไว้ให้ไอคอนเล็กๆ ที่วาดได้ในวินาทีเดียว ไล่ตาลงมาตามขอบ ก็เจอจุดที่ตามหา
ตัวอย่าง: ★ ครูเน้น / ? ยังไม่เข้าใจ / → ต่อที่หน้าอื่น / ✓ ทวนแล้ว

5) ข้อ 4
หัวข้อ: เลือกเส้นกระดาษให้เข้ากับวิชา
บรรทัดเล็ก: เส้นช่วยจัดหน้าให้ครึ่งทาง
เนื้อหา: แบบบรรทัด เหมาะกับวิชาที่จดเป็นประโยคยาว / แบบตาราง เหมาะกับตัวเลข สมการ กราฟ / แบบจุด ผสมตัวหนังสือกับกรอบได้ในหน้าเดียว
ตัวอย่าง: สมุดภาษาใช้บรรทัด สมุดเลขใช้ตาราง ส่วนสมุดรวมหลายวิชาใช้แบบจุด

6) ข้อ 5 (หน้ากรอกเอง)
หัวข้อ: หน้าคีย์ 1 หน้า ไว้ต้นเล่ม
บรรทัดเล็ก: จดกติกาไว้ที่เดียว ใช้ได้ทั้งเล่ม
ขนาดเส้น: หัวใหญ่ ____ / หัวรอง ____ / เนื้อหา ____
สี: ▢ ____ ▢ ____ ▢ ____ ▢ ____
ไอคอน: ★ ____ ? ____ → ____ ✓ ____
เส้นกระดาษ: ____

7) ปิด
บรรทัดใหญ่: โน้ตที่ดี คือโน้ตที่เปิดแล้วหาเจอ
บรรทัดเล็ก: วันนี้เริ่มจากหน้าคีย์ต้นเล่มหน้าเดียวก่อนก็พอ
ชวนเซฟ: เซฟไว้ก่อนเปิดสมุดเล่มใหม่ แล้วเล่าให้ฟังหน่อยว่าสีในสมุดเรามีความหมายอะไรบ้าง"""

caption = f"""จดไว้เยอะ พอเปิดกลับมาอ่าน หาไม่เจอว่าเขียนอะไรไว้ตรงไหน?
5 ทริคนี้ช่วยให้โน้ตเป็นระเบียบ ใช้ได้ทั้งสมุดกระดาษและแท็บเล็ต
หัวข้อ 3 ขนาด / 4 สี 4 หน้าที่ / ไอคอนริมหน้า / เส้นกระดาษตามวิชา / หน้าคีย์ต้นเล่ม ✏️
อ่านวิธีทำทุกข้อ พร้อมหน้าคีย์ให้คัดลอก ได้ที่นี่
{URL}"""

why = ("23 ม.ค. 2027 เป็นวันเสาร์ (1 ม.ค. เป็นวันศุกร์ เสาร์คือ 2, 9, 16, 23) อยู่สัปดาห์ที่ 4 ตามที่ขอ "
"วันที่ 23 ยังว่างใน extras.json และ extras-pending-*.json ทุกไฟล์ (วันที่ใช้แล้ว: 1, 2, 3, 4, 6, 10, 12, 14, 17, 21, 24, 25, 27, 30, 31) "
"เสาร์เที่ยงคนมีเวลาว่าง นั่งจัดสมุด ตีเส้นขอบ และทำหน้าคีย์ต้นเล่มได้ทันทีหลังเซฟ ซึ่งเป็นสิ่งที่อัลบั้มนี้ชวนทำ "
"ลง 12:00 เพราะโพสต์หลักของวันนั้นเป็นภาพเดียว 21:00 (ขอให้คนที่กำลังเหนื่อยได้นอนเต็มอิ่ม) จึงห่างกันพอ และ 12:00 อยู่ในช่วงเซฟอัลบั้มตามคู่มือ "
"ห่างโพสต์จดโน้ตเรื่องความจำ (extras-pending-notes.json \"จดแล้วจำได้นานขึ้น\") ซึ่งลงวันที่ 6 ม.ค. 20:00 ห่าง 17 วัน และโพสต์หลักวันที่ 12 (5 วิธีจดสรุป) ห่าง 11 วัน "
"สองโพสต์จดโน้ตคนละมุม: โพสต์วันที่ 6 เป็นเรื่องจำและเข้าใจ (คำถามบนหัวกระดาษ เขียนเป็นคำตัวเอง ทวนใน 24 ชม. สารบัญหน้าแรก) โพสต์นี้เป็นเรื่องหน้าตาและการจัดหน้า (ขนาดเส้น สี ไอคอน เส้นกระดาษ หน้าคีย์) "
"จุดที่แตะกัน 2 จุดทำให้ไปทางเดียวกัน ไม่ขัดกัน: ไอคอน ? ใช้ความหมายเดียวกับโพสต์วันที่ 6 (ยังไม่เข้าใจ) และหน้าคีย์วางไว้ถัดจากหน้าสารบัญของโพสต์นั้น บล็อกลิงก์ไปบทความ note-taking-remember-longer ตรงจุดนี้ (โพสต์นั้นลิงก์กลับมาที่ neat-notes-look แล้ว) "
"ไม่ชนโพสต์ใกล้เคียง: วันที่ 20 เป็น Mood Tracker วงกลมสี ห่าง 3 วันและคนละเรื่อง (สีที่นี่ใช้แยกประเภทเนื้อหา ไม่ใช่อารมณ์) วันที่ 24 ถึง 27 เป็นเรื่องเงินและโฟกัส "
"ดีไซน์: 7 รูป ปก > ข้อละรูป 5 รูป (รูปที่ 6 เป็นหน้าคีย์ให้กรอกเอง) > ปิด ใช้พื้นเดียวกันทุกหน้าข้อ รูปที่ 2, 3 และ 6 ใช้ภาพตัวอย่างหน้าสมุด (เส้น 3 ขนาด + ช่องสีเปล่า) ให้คนเห็นของจริง")

origin = ("จากโพสต์ที่เจ้าของเพจชอบ เรื่องเทคนิคจดโน้ตในแอปบนแท็บเล็ต (Lemon8 @imnotkwang) ตัดชื่อแอป ชื่อแท็บเล็ต และชื่อปากกาสไตลัสออกตามกฎแบรนด์ "
"เขียนให้ใช้ได้ทั้งสมุดกระดาษและแท็บเล็ต และตัดคำสัญญาเกินจริงเรื่องโน้ตสวยขึ้นหลายเท่าออก ปกเปลี่ยนเป็นความรู้สึกจริง (จดเยอะแต่หาไม่เจอ) + ผลที่ได้ \"โน้ตเป็นระเบียบ เปิดทวนง่าย\" "
"จัดกลุ่มใหม่: ข้อขนาดปากกากับข้อทำหัวข้อให้เด่น รวมเป็นข้อเดียว \"ไล่ขนาดหัวข้อ 3 ระดับ\" ขึ้นเป็นข้อแรก ใช้ตัวเลขขนาดเส้นชุดของเราเอง, "
"ระบบสีใช้พาเลตของเราเอง 4 สี (น้ำเงินเข้ม เหลืองมัสตาร์ด ส้มอิฐ ฟ้าอ่อน) ความหมายใหม่ทั้งหมด, ข้อเลือกกระดาษย้ายไปข้อ 4 จับคู่กับประเภทวิชาแทนประเภทงาน (บรรทัด = วิชาที่จดเป็นประโยคยาว, ตาราง = ตัวเลขและสมการ, จุด = สมุดรวมหลายวิชา) และตัดคำแนะนำเดิมว่าไม่แน่ใจให้เริ่มจากแบบไหน "
"เพิ่มข้อของเราเอง 2 ข้อ: เว้นขอบซ้ายไว้วาดไอคอน 4 ตัว และหน้าคีย์ 1 หน้าไว้ต้นเล่ม (มุมการเขียน มีช่องให้กรอก) เขียนคำใหม่ทุกบรรทัด")

STYLE = ("STYLE (use for every image): Cozy hand-drawn illustration in soft colored pencil and crayon on textured cream paper, sketchy dark-brown outlines, "
"warm palette with sage green as the main color plus small touches of terracotta, mustard and soft pink, visible pencil strokes, calm and minimal, "
"cute simple round-faced character with short hair in a loose sweater. Portrait 4:5. No readable text, no letters, no numbers, no symbols, no logos, no brand marks, "
"no watermark; any writing on paper or screens shows only soft scribbled lines. Any tablet in the scene is a plain generic rounded rectangle with no camera, buttons or logo.")

prompt = STYLE + "\n\n" + (
"COVER: Weekend midday light from a window. The cute character sits at a small wooden desk, happily flipping back through an open notebook whose pages look tidy: "
"a thick scribbled heading line at the top, thinner scribbled lines below, a narrow left margin with tiny doodled stars and arrows, and a few soft pastel highlight bands. "
"Next to it lie a plain generic tablet showing a similar tidy page (scribbles only), a stylus, a cup with four colored pencils (navy blue, mustard yellow, terracotta, light sky blue) "
"and a small sticky-note pad. Calm, satisfied mood. Drawing sits in the lower half; keep the top 40% empty plain cream paper for a big bold headline added in Canva."
"\n\nTIP BACKGROUND (reuse for slides 4, 5 and 7): Plain textured cream paper filling almost the whole frame, very large empty area (about 80%) for big bold text added later in Canva. "
"One small doodle in the bottom-right corner only: a tiny open notebook with a faint vertical margin line on the left page and a pencil lying across it, plus three small colored dots "
"(navy blue, mustard yellow, terracotta). Optional faint sage-green pencil border along the edges. Keep everything else blank and clean."
"\n\nCORNER DOODLE VARIATIONS (optional, same background, swap only the corner doodle): slide 4 a small star, a small arrow and a small tick mark drawn in pencil inside a narrow margin strip "
"(pure shapes, not letters); slide 5 three tiny paper swatches side by side, one with ruled lines, one with a square grid, one with a dot grid; "
"slide 7 the character from the cover closing the notebook with a soft smile and a small sprout growing from a pencil cup."
"\n\nSAMPLE PAGE (slides 2, 3 and 6): Top-down view of one open notebook page on cream paper, page fills about 85% of the frame, centered, slightly tilted. "
"Upper part of the page: three horizontal pencil-drawn sample strokes stacked with space between them, the first very thick and bold, the second medium, the third thin, "
"each followed by a short blank underline where a label will be added later in Canva. The thick stroke has a soft sage-green highlight band under it. "
"Lower part of the page: a neat legend box with four rounded rectangular color swatches in a vertical column, filled with crayon in navy blue, mustard yellow, terracotta and light sky blue, "
"each swatch followed by an empty blank line; below them a row of four tiny pencil icons in small boxes (a star, a curved hook shape, a right arrow, a tick mark; shapes only, no letters) "
"each with an empty blank line. A narrow left margin line runs down the page. Leave all label lines empty. Soft shadow under the notebook, a pencil resting at the edge.")

kw_main = "จดโน้ตให้สวย"
keywords = ["จดโน้ตให้เป็นระเบียบ", "วิธีจดโน้ต", "จดโน้ตด้วยปากกาหลายสี", "ระบบสีจดโน้ต", "จดโน้ตในแท็บเล็ต", "หน้าคีย์สมุด", "จดเลคเชอร์"]
seo_title = "จดโน้ตให้สวย เป็นระเบียบ 5 ทริค ใช้ได้ทั้งสมุดและแท็บเล็ต"
meta = "จดโน้ตให้สวยและเปิดทวนแล้วหาเจอ ด้วย 5 ทริค ไล่ขนาดหัวข้อ ใช้ 4 สีมีหน้าที่ เว้นขอบวาดไอคอน เลือกเส้นกระดาษ และทำหน้าคีย์ต้นเล่ม"

blog_md = open("neatnotes_blog.md", encoding="utf-8").read().strip() + "\n"

extras = {DAY: [{"time": "12:00", "format": "อัลบั้ม 7 รูป (ปก + 5 ข้อ ข้อละรูป โดยข้อ 5 เป็นหน้าคีย์ให้กรอกเอง + ปิด) โพสต์เสริม ไม่นับในสัดส่วน",
                 "image_text": image_text, "caption": caption, "why": why, "origin": origin, "prompt": prompt}]}
post = {DAY: {"slug": SLUG, "fb_caption": caption, "seo_title": seo_title, "meta_description": meta,
              "main_keyword": kw_main, "keywords": keywords, "blog_md": blog_md}}
for fn, obj in [("extras-pending-neatnotes.json", extras), ("post-content-neatnotes.json", post)]:
    with open(fn, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
print("written")
