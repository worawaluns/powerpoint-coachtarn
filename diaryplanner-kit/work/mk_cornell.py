import json, datetime, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
DAY = "15"
assert datetime.date(2027, 1, 15).weekday() == 4  # Friday

image_text = """1) ปก
ป้ายเล็กบน: เตรียมจด
บรรทัดบน: จดเต็มหน้า ถามทีไรตอบไม่ได้!
บรรทัดใหญ่: จดครั้งเดียว ทวนเองได้ทุกเมื่อ
บรรทัดเล็ก: แค่แบ่งหน้าสมุดเป็น 3 ช่อง

2) แบ่งหน้าแบบนี้ (วางบนภาพหน้าสมุดเปล่า ตัวหนังสือลายมือ)
หัวข้อ: แบ่งหน้าสมุดแบบนี้
บรรทัดเล็ก: เรียกว่า "จดโน้ตแบบ Cornell"
แถบบนสุด: หัวข้อ + วันที่
ช่องขวา (ช่องกว้าง): จดสิ่งที่ได้ยิน ระหว่างฟัง
ช่องซ้าย (ช่องแคบ ราว 1 ใน 3 ของหน้า): เว้นไว้ก่อน จบแล้วค่อยเติมคำถาม
แถบล่าง (เว้นไว้ 5-6 บรรทัด): สรุปด้วยคำของเรา

3) ตัวอย่างหน้าจริง (ภาพหน้าสมุดเปล่าใบเดิม เติมลายมือทุกช่อง)
แถบบนสุด: ประชุมเตรียมบูธงานแฟร์ | 11 ม.ค.
ซ้าย: งานวันไหน บูธใหญ่แค่ไหน? | ขวา: 20-22 มี.ค. บูธ 3x3 ม.
ซ้าย: งบแบ่งยังไง? | ขวา: รวม 50,000 ป้าย 15k ของแจก 10k
ซ้าย: ใครส่งอะไร เมื่อไร? | ขวา: พี่ฝน ส่งแบบบูธ 5 ก.พ.
ซ้าย: งานของเรา? | ขวา: ลิสต์ของแจก + ใบเสนอราคา 3 เจ้า ภายในพุธหน้า
แถบล่าง: บูธ 3x3 งบ 5 หมื่น ส่วนของเราคือของแจก หาราคา 3 เจ้าให้ทันพุธหน้า
บรรทัดเล็กใต้ภาพ: ใช้กับคลิปสอนใน YouTube ได้เหมือนกัน

4) ขั้นที่ 1-2 (วางบนภาพพื้นหลังขั้นตอน)
หัวข้อ: ระหว่างฟัง กับ เย็นวันนั้น
1 ระหว่างฟัง: จดลงช่องขวาอย่างเดียว ใช้คำย่อที่เราอ่านออก เปลี่ยนเรื่องเมื่อไร เว้น 1 บรรทัด
2 เย็นวันนั้น: อ่านช่องขวาอีกรอบ แล้วตั้งคำถามลงช่องซ้าย ให้อยู่บรรทัดเดียวกับคำตอบ
ตัวอย่าง: ซ้าย "ใครส่งอะไร เมื่อไร?" ตรงกับขวา "พี่ฝน ส่งแบบบูธ 5 ก.พ."

5) ขั้นที่ 3-4 (วางบนภาพพื้นหลังขั้นตอน)
หัวข้อ: สรุป แล้วลองถามตัวเอง
3 เขียนแถบล่าง: 2-3 บรรทัดด้วยคำของเรา ถ้ามีคนถามว่าหน้านี้เรื่องอะไร เราจะตอบว่าอะไร
4 ปิดช่องขวา ถามตัวเอง: เอากระดาษบังช่องขวา อ่านคำถามฝั่งซ้าย ตอบออกเสียง แล้วเปิดเช็ก ข้อไหนตอบไม่ได้ วงไว้
ตัวอย่าง: เย็นวันศุกร์ 10 นาที ไล่ตอบข้อที่วงไว้ก่อน

6) ปิด
บรรทัดใหญ่: เซฟไว้ ประชุมหรือคลาสครั้งหน้า ลองแบ่งหน้าก่อนเริ่ม
บรรทัดเล็ก: ทวนสัปดาห์ละครั้ง ปิดขวา ตอบจากซ้าย"""

caption = """ประชุมมาทั้งสัปดาห์ จดไว้เต็มหน้า แต่ถามทีไรนึกไม่ออก
ลองแบ่งหน้าสมุดเป็น 3 ช่อง แบบ Cornell
ขวาจดระหว่างฟัง / ซ้ายเติมคำถามทีหลัง / ล่างสรุปด้วยคำของเรา
เย็นนี้ลองปิดช่องขวา แล้วตอบจากคำถามฝั่งซ้ายดู ✏️
อ่านวิธีจดทีละขั้น พร้อมตัวอย่างหน้าจริง
https://diaryplanners.com/blog/cornell-note-taking"""

why = ("15 ม.ค. 2027 เป็นวันศุกร์ ผ่านสัปดาห์ทำงานเต็มสัปดาห์ที่ 2 ของปี คนทำงานมีโน้ตประชุมสะสมมาทั้งสัปดาห์ "
       "นักศึกษาก็เรียนมาได้หลายคาบแล้ว ความรู้สึก 'จดไว้แต่นึกไม่ออก' จึงมีอยู่จริงตอนนั้น ลง 12:00 ช่วงพักกลางวันที่คนไถฟีด "
       "แล้วชวนลองขั้นปิดช่องขวาเย็นวันเดียวกัน ซึ่งตรงกับขั้นทวนรายสัปดาห์ในโพสต์ "
       "เรื่องระยะห่าง: ห่างอัลบั้มจดให้จำได้นาน (6 ม.ค.) 9 วัน และห่างอัลบั้มจดให้เป็นระเบียบ (23 ม.ค.) 8 วัน ไม่ซ้ำมุม "
       "(อันนี้เป็นการแบ่งหน้าและการทวน ไม่พูดเรื่องปากกาหรือสี) วันที่ 15 ยังว่างทั้งใน extras.json และ extras-pending ทุกไฟล์ "
       "วันข้างเคียงคือ 14 (เรื่องเงิน 20:00) และ 17 (นิสัยเงียบๆ 09:00) คนละหมวด")

origin = ("จากโพสต์ Lemon8 ที่เจ้าของเพจชอบ (อัลบั้มสรุปวิธีจดโน้ตแบบ Cornell ของแพลตฟอร์มคอร์สออนไลน์) "
          "ตัดรูปโฆษณาแพลตฟอร์มและชื่อแบรนด์ออกทั้งหมด ไม่ลิงก์ ไม่เอ่ยชื่อ "
          "สิ่งที่เปลี่ยน: ปกใหม่เป็นปัญหา > ผล ไม่มีชื่อวิธีภาษาอังกฤษบนปก, ตัดรูปปัญหากับรูปประวัติออก ย้ายเครดิต Walter Pauk "
          "ไปไว้ในบล็อกพร้อมชื่อหนังสือ, เปลี่ยนป้าย 30%/70% และป้ายภาษาอังกฤษเป็นคำไทยบอกหน้าที่แต่ละช่อง, "
          "เพิ่มรูปตัวอย่างหน้าที่จดจากการประชุมจริง, เขียนขั้นตอนใหม่เป็น 4 ขั้นแบ่ง 2 รูปตามเวลา (ระหว่างฟัง/เย็นวันนั้น) "
          "และเพิ่มขั้นปิดช่องขวาแล้วถามตัวเอง (recite ในหนังสือของ Pauk), รูปปิดชวนเซฟ ภาพเป็นสไตล์สีไม้ของเรา")

STYLE = ("Cozy hand-drawn illustration in soft colored pencil and crayon on textured cream paper, sketchy dark-brown outlines, "
         "warm palette with sage green as the main color plus small touches of terracotta, mustard and soft pink, "
         "visible pencil strokes, calm and minimal, cute simple shapes. Portrait 4:5. "
         "Absolutely no text, no letters, no numbers, no handwriting marks that look like words anywhere in the image.")

prompt = f"""COVER PROMPT:
{STYLE}
COVER: A cute simple round-faced character with short hair and a loose knit sweater sits at a small wooden desk, holding a pencil and looking puzzled at an open notebook whose pages are covered edge to edge with tiny wavy scribble lines (abstract squiggles, not letters). Beside it lies a second open notebook page neatly divided by hand-drawn lines into a narrow left column, a wide right column and a strip along the bottom, glowing softly as the calm solution. A mug of tea and a few colored pencils nearby. Keep the subject in the top 60%; leave the bottom 40% as plain cream paper with empty space for text added later in Canva.

GRID PROMPT (ใช้กับรูป 2 และ 3):
{STYLE}
An open spiral notebook page seen straight from above, filling most of the frame, hand-drawn as one empty note-taking layout: a thin band across the top of the page, then one vertical sage-green pencil line about one third in from the left edge creating a narrow left column and a wide right column, and one horizontal sage-green line near the bottom leaving a strip about one fifth of the page tall. All areas completely empty with faint ruled lines only. Small doodles only in the outer margins: a pencil, a tiny sprig of leaves, a paper clip. Flat, even lighting, no shadows over the page so text can be placed on top.

STEP BACKGROUND PROMPT (ใช้กับรูป 4 และ 5):
{STYLE}
A calm desk scene from above with lots of empty cream paper space in the middle for text: in the bottom-left corner a hand holding a plain sheet of paper that covers the right half of a notebook page, showing only a narrow left column with abstract small squiggles; in the top-right corner a cup of tea, a small round alarm clock and two colored pencils. Soft, airy composition, the center 60% left almost blank."""

blog_md = open("cornell_blog.md", encoding="utf-8").read()

post = {
    "slug": "cornell-note-taking",
    "fb_caption": caption,
    "seo_title": "จดโน้ตแบบ Cornell แบ่งหน้า 3 ช่อง พร้อมตัวอย่างและวิธีทวน",
    "meta_description": "วิธีจดโน้ตแบบ Cornell ของ Walter Pauk แบ่งหน้าสมุด 3 ช่อง จดระหว่างฟัง เติมคำถาม เขียนสรุป แล้วปิดช่องขวาถามตัวเอง มีตัวอย่างจดประชุมและเช็กลิสต์ลองทำ",
    "main_keyword": "จดโน้ตแบบ Cornell",
    "keywords": ["จดโน้ตแบบ Cornell", "Cornell Note", "วิธีจดโน้ต", "จดโน้ตประชุม", "จดเลคเชอร์", "วิธีทวนบทเรียน", "Walter Pauk"],
    "blog_md": blog_md,
}
extra = {
    "time": "12:00",
    "format": "อัลบั้ม 6 รูป (ปก + หน้าแบ่ง 3 ช่อง + ตัวอย่างหน้าจริง + ขั้นตอน 2 รูป + ปิด) โพสต์เสริม ไม่นับในสัดส่วน",
    "image_text": image_text,
    "caption": caption,
    "why": why,
    "origin": origin,
    "prompt": prompt,
}
for name, obj in (("extras-pending-cornell.json", {DAY: [extra]}), ("post-content-cornell.json", {DAY: post})):
    assert not os.path.exists(name) or os.environ.get("OVERWRITE"), name
    with open(name, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
print("ok")
