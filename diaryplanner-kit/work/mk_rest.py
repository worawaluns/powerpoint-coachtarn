import json
image_text = """1) ปก
บรรทัดเล็กบน: พักทีไร รู้สึกผิดทุกที!
บรรทัดใหญ่: พักเต็มที่ แบบไม่รู้สึกผิด
บรรทัดเล็กล่าง: 4 วิธีพัก จดบนกระดาษแผ่นเดียว
2) ขีดเวลาจบไว้ก่อนพัก
พักได้เต็มที่เลย แค่เขียนไว้มุมกระดาษว่าจะพักถึงกี่โมง
แล้วเลือกสิ่งที่อยากทำช่วงนั้น 1 ถึง 2 อย่าง
นอนเฉยๆ ก็อยู่ในลิสต์ได้ ถ้าตั้งใจเลือกเอง
ตัวอย่าง: พักถึงบ่าย 3 / อ่านนิยาย 1 บท + เดินไปร้านกาแฟปากซอย
3) เขียนเช็กใจ 3 บรรทัด
หามุมเงียบๆ 10 นาที ตอบ 3 ข้อสั้นๆ
ตอนนี้รู้สึกยังไง / สัปดาห์นี้อะไรกินแรงเรามากสุด / สัปดาห์หน้าอยากเป็นเราแบบไหน
ตัวอย่าง: เพลีย / ประชุมติดกัน 3 วัน / อยากเป็นคนที่กล้าบอกว่าขอเวลาก่อน
4) ทำเมนูพักนอกบ้าน
จดที่ใกล้บ้านที่ไปถึงได้ในครึ่งชั่วโมง กับสิ่งที่ชอบทำตรงนั้น
วันที่คิดไม่ออกว่าจะพักยังไง เปิดลิสต์แล้วจิ้มมา 1 อย่าง
ตัวอย่าง: สวนหลังหมู่บ้าน = เดินฟังพอดแคสต์ / ร้านหนังสือ = เปิดดูปกเล่มใหม่
5) จดสิ่งที่ทำให้ใจฟู
ดูหนัง ซีรีส์ คลิปที่ชอบ หรือนัดเจอเพื่อนที่คุยแล้วสบายใจ
จบแล้วจด 1 ประโยคที่ชอบ หรือ 1 ไอเดียที่อยากลอง
ตัวอย่าง: ซีรีส์เรื่องนี้ทำให้อยากกลับไปวาดรูปอีก
6) พักแบบมีแผน ≠ ขี้เกียจ
ทำงานมาทั้งสัปดาห์ แบตหมดเป็นเรื่องปกติของคนธรรมดา
ที่ทำให้พักแล้วยิ่งเนือย คือพักแบบไม่มีเวลาจบ เลื่อนมือถือไปเรื่อยๆ
มีเวลาจบ มีเมนู มีกระดาษ 1 แผ่น พักแค่ไหนก็กลับมาทำต่อได้
7) ปิด
เลือกมา 1 ข้อ ลองดูบ่ายวันนี้
เซฟไว้ เปิดดูวันหยุดหน้า 🌿"""
caption = """ทำงานมาทั้งสัปดาห์ พอได้พักกลับรู้สึกผิด
พักเสร็จแล้วก็ยังเนือยอยู่ดี
ลองพักแบบนี้ ใช้กระดาษแผ่นเดียว
1 ขีดเวลาจบไว้ก่อนพัก
2 เขียนเช็กใจ 3 บรรทัด
3 ทำเมนูพักใกล้บ้าน
4 จดสิ่งที่ทำให้ใจฟู
พักแบบมีแผน ก็คือการเติมแรงให้ตัวเองนะ
เซฟไว้ เปิดดูวันหยุดหน้า 🌿"""
style = ("STYLE (use for every image): Cozy hand-drawn illustration in soft colored pencil and crayon on textured cream paper, "
 "sketchy dark-brown outlines, warm palette with sage green as the main color plus small touches of terracotta, mustard and soft pink, "
 "visible pencil strokes, calm and minimal, cute simple round-faced character with short hair in a loose sweater. Portrait 4:5. "
 "Plain cream paper background with a large empty band (about 40%) for text added later in Canva. "
 "No readable text, no letters, no numbers, no logos, no watermark; any notes or paper in the scene show only scribbled lines.")
prompt = style + """

COVER: The cute character sitting cross-legged on a cozy rug on a sunny weekend afternoon, leaning back against a sofa with a relaxed smile, a mug of warm drink and an open notebook with a pencil beside them, a small potted plant and soft sunlight from a window. Drawing sits in the lower half; keep the top 40% empty cream paper for the headline.

SLIDE 2 (ขีดเวลาจบไว้ก่อนพัก): The character writing on the corner of a notebook page, a round wall clock with plain hands (no numbers) beside them, a novel and a pair of sneakers waiting nearby. Drawing in the lower half, top empty for text.

SLIDE 3 (เขียนเช็กใจ 3 บรรทัด): The character sitting quietly by a window seat with a blanket over their legs, writing three short scribbled lines in a small journal, a cup of tea on the sill, calm mood. Drawing in the lower half, top empty for text.

SLIDE 4 (ทำเมนูพักนอกบ้าน): The character walking on a small leafy neighborhood path with earphones and a tote bag, holding a little folded paper list, a small corner cafe and a tree in the background. Drawing in the lower half, top empty for text.

SLIDE 5 (จดสิ่งที่ทำให้ใจฟู): The character on a sofa watching a small TV screen showing only soft abstract shapes, a notebook on their lap with a tiny doodled star and heart, popcorn bowl beside them. Drawing in the lower half, top empty for text.

SLIDE 6 (พักแบบมีแผน ≠ ขี้เกียจ): A cute simple phone-battery-shaped character recharging, plugged into a cozy cushion, beside the main character stretching happily with a notebook and pencil next to them. Drawing in the lower half, top empty for text.

SLIDE 7 (ปิด): Close-up of an open notebook on a wooden table with a pencil, a small sprig of leaves and a bookmark ribbon, soft afternoon light, very minimal. Drawing in the lower third, upper area empty for text."""
data = {"10": [{
 "time": "12:00",
 "format": "อัลบั้ม 7 รูป (โพสต์เสริม ไม่นับในสัดส่วน)",
 "image_text": image_text,
 "caption": caption,
 "why": "10 ม.ค. เป็นวันอาทิตย์หลังสัปดาห์ทำงานเต็มสัปดาห์แรกของปี (4-8 ม.ค.) คนกำลังเหนื่อยและรู้สึกผิดเวลาพักจริง ลงเที่ยงให้คนเซฟไปใช้ช่วงบ่ายวันหยุด แล้วต่อด้วยภาพอารมณ์หลัก 21:00 \"เหนื่อยก็พัก ไม่ได้แปลว่ายอมแพ้\" ที่อนุญาตให้พัก อัลบั้มเที่ยงให้วิธี ภาพค่ำให้กำลังใจ คนละหน้าที่ไม่ซ้ำกัน ไม่ชนวันที่ 7 (Pomodoro พักสั้นระหว่างงาน) และวันที่ 9 (เขียนระบาย 15 นาที) เพราะอันนี้เป็นการพักวันหยุดแบบมีแผน",
 "origin": "จากอัลบั้ม Lemon8 ที่เจ้าของเพจชอบ \"Reset life พักยังไงให้ยิ่ง Productive\" (@thatmygirl29) เก็บโครง 4 ข้อ + ข้อคิดพักไม่ใช่ขี้เกียจ เขียนคำใหม่ทั้งหมดและผูกทุกข้อกับการจด ตัดเรื่องดูแลผิว/ความสวยออก",
 "prompt": prompt}]}
for s in (image_text, caption):
    assert "ต้อง" not in s, s
p = "extras-pending-rest.json"
json.dump(data, open(p, "w"), ensure_ascii=False, indent=2)
json.load(open(p)); print("valid", len(caption.splitlines()), "caption lines")
