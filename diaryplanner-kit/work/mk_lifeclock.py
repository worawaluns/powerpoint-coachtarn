import json, re, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

DAY = "31"
SLUG = "life-clock-24-hour-day-plan"
blog = open("lifeclock_blog.md", encoding="utf-8").read().replace("\r", "").strip() + "\n"

slots = [
    ("23-01", "นอนพัก"),
    ("01-03", "นอนให้พอ"),
    ("03-05", "นอนพัก"),
    ("05-07", "ตื่น ค่อยๆ เริ่มวัน"),
    ("07-09", "กินข้าวเช้า จด 3 งาน"),
    ("09-11", "ตั้งใจทำงานยาก"),
    ("11-13", "พักเที่ยง เช็กใจ 1 นาที"),
    ("13-15", "ประชุม งานเบา"),
    ("15-17", "เคลียร์งาน ปิดลิสต์"),
    ("17-19", "ออกไปเดิน ขยับตัว"),
    ("19-21", "ข้าวเย็น เวลาของเรา"),
    ("21-23", "ปิดจอ จด 3 บรรทัด"),
]

image_text = (
    "ภาพเดียว วงกลม 12 ช่อง (ใส่ตัวหนังสือใน Canva)\n"
    "หัวใหญ่ด้านบน: นาฬิกาชีวิต\n"
    "บรรทัดเล็กใต้หัว: ปรับตามเวลาชีวิตเรา\n"
    "ป้ายในแต่ละช่อง (เวลา / สิ่งที่ลองทำ) เรียงตามเข็มนาฬิกา ช่อง 23-01 อยู่บนสุด (ตรงกับลำดับไอคอนใน prompt):\n"
    + "\n".join(f"{t} | {a}" for t, a in slots)
    + "\nกลางวง: นาฬิกาทราย (ไม่มีตัวหนังสือ)\n"
    "ช่องที่มีการเขียน 3 ช่อง (07-09, 11-13, 21-23) ใส่ไอคอนดินสอเล็กๆ ข้างป้าย ให้เห็นว่าเป็นจุดจด\n"
    "ป้ายเล็กมุมล่างขวา: เซฟไว้ แล้ววาดวงของเราในสมุด"
)

caption = (
    "วันนึงมี 24 ชม. เท่ากัน แต่ทำไมบางวันหมดไวจัง\n"
    "ลองแบ่งวันเป็น 12 ช่อง ช่องละ 2 ชั่วโมง แล้วใส่ว่าแต่ละช่องจะทำอะไร\n"
    "เช้าจด 3 งาน / เที่ยงเช็กใจ 1 นาที / ก่อนนอนจด 3 บรรทัด ✏️\n"
    "เวลาในวงปรับได้ตามชีวิตแต่ละคน คืนนี้ลองวาดวงของเราไว้ใช้ทั้งสัปดาห์\n"
    "อ่านวิธีวางทีละช่วง และแบบสำหรับคนทำกะดึกกับนักศึกษา ได้ที่นี่\n"
    f"https://diaryplanners.com/blog/{SLUG}"
)

why = (
    "31 ม.ค. 2027 เป็นวันอาทิตย์ ลง 20:00 คืนก่อนเริ่มสัปดาห์ใหม่ และเป็นคืนสุดท้ายก่อนขึ้นเดือนกุมภาพันธ์ "
    "ช่วงนี้หลายคนนั่งดูตารางสัปดาห์หน้าอยู่แล้ว ภาพวงกลม 24 ชั่วโมงจึงหยิบไปวางวันจันทร์ได้ทันที "
    "ภาพนี้เป็นภาพสรุปหลายช่องที่คนเก็บไว้เปิดดู ทำหน้าที่แบบโพสต์ให้เซฟ จึงใช้เวลา 20:00 ซึ่งเป็นช่วงที่คนว่างนั่งอ่านและกดเซฟ "
    "ปลายเดือนแรกของปีเป็นช่วงที่ความตั้งใจต้นปีเริ่มจาง ความรู้สึก 'วันหมดไวจัง' จึงตรงกับคนอ่านตอนนั้น "
    "แคปชันชวนวาดวงของตัวเองคืนนี้แล้วใช้ทั้งสัปดาห์ เรื่องระยะห่าง: ห่างอัลบั้มประโยคให้กำลังใจคืนวันที่ 24 หนึ่งสัปดาห์ และคนละแบบ "
    "อันนั้นเป็นประโยคปลอบใจ อันนี้เป็นตารางวางเวลา ส่วนเรื่องเริ่มงานตอนเช้าที่มีในวันที่ 4 และ 12 อยู่ห่างกันเกิน 2 สัปดาห์ "
    "และในวงนี้เป็นแค่ 1 ช่องจาก 12 ช่อง"
)

origin = (
    "จากโพสต์ที่เจ้าของเพจชอบ 'นาฬิกาชีวิต' (Lemon8 @howdeep_arewe เซฟ 10.3K) ต้นฉบับเป็นภาพเดียว วงกลมพาสเทล 12 ช่อง "
    "ช่องละ 2 ชั่วโมง แต่ละช่องมีชื่ออวัยวะตามนาฬิกาอวัยวะแบบแพทย์แผนจีนกับกิจกรรมแนะนำ "
    "ตามการตัดสินใจของเจ้าของเพจ: ตัดชื่ออวัยวะและคำอ้างเรื่องร่างกายหรือสุขภาพออกทั้งหมด เพราะนาฬิกาอวัยวะยังไม่มีหลักฐานทางวิทยาศาสตร์รองรับ "
    "แล้วเปลี่ยนเป็นวงวางแผนเวลา 24 ชั่วโมง สิ่งที่เก็บไว้: ชื่อ 'นาฬิกาชีวิต' หน้าตาวงกลมพาสเทล 12 ช่อง และกิจกรรมช่องละ 1 อย่าง "
    "คำในช่องใกล้ต้นฉบับ เช่น 'กินข้าวเช้า' 'ตั้งใจทำงาน' 'พักเที่ยง' 'ขยับตัว' 'เตรียมตัวนอน' สิ่งที่แก้: "
    "(1) เปลี่ยน 'บอกเวลาของร่างกาย' เป็น 'ปรับตามเวลาชีวิตเรา' (2) ช่องนอนเขียนแค่ 'นอนพัก' / 'นอนให้พอ' ตัดช่องดื่มน้ำก่อนนอนและคำอ้างว่าร่างกายทำอะไรตอนหลับ "
    "(3) 'ออกกำลังกาย' เป็น 'ออกไปเดิน ขยับตัว' หลังเลิกงาน ไม่อ้างผลต่อร่างกาย (4) 'ทำสมาธิ' เป็นเวลาส่วนตัว และ 'เตรียมตัวเข้านอน' เป็น 'ปิดจอ จด 3 บรรทัด' "
    "(5) เพิ่มจุดเขียน 3 จุด: จด 3 งานตอนเช้า เช็กใจ 1 นาทีตอนเที่ยง จด 3 บรรทัดก่อนนอน (6) ตัดช่องขับถ่ายออก แทนด้วย 'ตื่น ค่อยๆ เริ่มวัน' "
    "(7) บทความมีหมายเหตุสั้นๆ ว่านาฬิกาอวัยวะยังไม่มีงานวิจัยยืนยัน (อ้าง Healthline) และอ้างชั่วโมงนอนของ CDC เท่านั้น"
)

prompt = (
    "Cozy hand-drawn illustration in soft colored pencil and crayon on textured cream paper, sketchy dark-brown outlines, "
    "warm palette with sage green as the main color plus small touches of terracotta, mustard and soft pink, visible pencil strokes, "
    "calm and minimal, cute simple shapes. Portrait 4:5.\n"
    "A large round pastel wheel centered in the lower 75% of the frame, divided into 12 equal pie slices like a clock face, "
    "each slice a different soft pastel crayon color (sage, peach, butter yellow, blush pink, pale blue, lilac) with slightly wobbly hand-drawn edges; "
    "the three slices at the top are a slightly deeper dusky lavender and blue for night. "
    "Near the outer edge of each slice sits one tiny doodle icon. Starting from the top slice and going clockwise: a small pillow, "
    "a sleeping cloud with tiny stars, a crescent moon, a small sun peeking over a hill, a coffee cup with a little steam curl, "
    "an open laptop, a rice bowl with chopsticks, a stack of papers with a paperclip, a checklist clipboard with ticks, a pair of walking shoes, "
    "a small dinner plate with a leaf, an open notebook with a pencil. "
    "Inside each slice, between the icon and the center, leave a clear empty pastel band for a short label to be added later. "
    "In the very center, a small round cream circle with a tiny hand-drawn hourglass. "
    "The upper 20% of the frame is plain empty cream paper for a big title and a small subtitle to be added later in Canva, "
    "plus a small empty area in the lower right corner for a short note. A few tiny scattered stars and dots around the wheel, nothing else.\n"
    "NO text anywhere: no letters, no numbers, no clock numerals, no logos, no watermark; the notebook and papers show only faint scribbled lines."
)

extras = {DAY: [{
    "time": "20:00",
    "format": "ภาพเดียว วงกลม 12 ช่อง (ภาพสรุปให้เซฟ) โพสต์เสริม ไม่นับในสัดส่วน",
    "image_text": image_text,
    "caption": caption,
    "why": why,
    "origin": origin,
    "prompt": prompt,
}]}

post = {DAY: {
    "slug": SLUG,
    "fb_caption": caption,
    "seo_title": "นาฬิกาชีวิต 24 ชั่วโมง วางตารางเวลาชีวิตแต่ละวันไม่ให้หมดไว",
    "meta_description": "นาฬิกาชีวิต 12 ช่อง ช่องละ 2 ชั่วโมง วางตารางเวลาแต่ละวันตั้งแต่ตื่นจนนอน พร้อมจุดจด 3 จุด และวิธีปรับสำหรับคนทำงานกะดึกกับนักศึกษา",
    "main_keyword": "นาฬิกาชีวิต",
    "keywords": ["ตารางเวลาชีวิต", "ตารางชีวิตประจำวัน", "วางแผนชีวิตประจำวัน", "จัดตารางเวลา 24 ชั่วโมง",
                 "นาฬิกาชีวิต 24 ชั่วโมง", "วางแผนวันในสมุด", "ตารางเวลาสำหรับนักศึกษา", "ตารางเวลาคนทำงานกะดึก"],
    "blog_md": blog,
}}

for fn, obj in [("extras-pending-lifeclock.json", extras), ("post-content-lifeclock.json", post)]:
    with open(fn, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
print("written")
