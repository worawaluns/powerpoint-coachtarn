import json
image_text = """1) ปก
ป้ายเล็กบน: เรื่องเล็กที่เราลองมาแล้ว
บรรทัดใหญ่: ชีวิตดีขึ้นวันละ 1%
บรรทัดรอง: 5 อย่าง เริ่มได้คืนนี้ จดแค่บรรทัดเดียว

2) เลข 1
หัวข้อ: ชัดก่อน ค่อยลงมือ
บรรทัดเล็ก: ถามตัวเอง 1 ข้อก่อนเริ่มงาน
เนื้อหา: เมื่อก่อนเรารับทุกอย่างจนแรงหมดก่อนถึงงานสำคัญ ตอนนี้ก่อนเริ่มอะไร เราจดถามสั้นๆ ว่า "ทำแล้วได้อะไร" ถ้ายังตอบไม่ได้ ก็พักงานนั้นไว้ก่อน
ลองจด: หัวกระดาษ to-do > ทำแล้วได้อะไร?

3) เลข 2
หัวข้อ: ความรู้ทบขึ้นทุกวัน
บรรทัดเล็ก: ฟังหรืออ่าน 10 นาที แล้วจด 1 บรรทัด
เนื้อหา: เราฟังพอดแคสต์หรืออ่านบทความระหว่างเดินทางแค่ 10 นาที แล้วจดสิ่งเดียวที่ได้ลงสมุด ครบเดือนเปิดย้อนดู มีไอเดียเก็บไว้เกือบ 30 ข้อ
ลองจด: วันนี้ได้รู้ว่า...

4) เลข 3
หัวข้อ: ตื่นมารู้เลยว่าเริ่มตรงไหน
บรรทัดเล็ก: ก่อนนอน ตั้งเป้าพรุ่งนี้ 1 ข้อ
เนื้อหา: เช้าไหนไม่มีแผน เราไถมือถือจนสาย เลยเขียนเป้าของพรุ่งนี้ไว้ข้อเดียวก่อนนอน เช่น "ส่งสไลด์ให้หัวหน้าก่อนเที่ยง" เช้ามาเปิดสมุดก็เริ่มได้เลย
ลองจด: พรุ่งนี้ ข้อเดียวพอ: ...

5) เลข 4
หัวข้อ: ใจเย็นขึ้นทีละครั้ง
บรรทัดเล็ก: จดช่วงที่เกือบหลุด 1 บรรทัด
เนื้อหา: เราเป็นคนใจร้อน เลยตั้งไว้ว่าวันละครั้ง ตอนกำลังจะพูดแรง ขอหายใจลึกๆ ก่อน แล้วจดสั้นๆ ว่าเกิดอะไร คุมได้ครั้งเดียวก็นับเป็นแต้มของวันนั้น
ลองจด: เวลา / เรื่องอะไร / คุมได้ ✓

6) เลข 5
หัวข้อ: เป็นกำลังใจให้ตัวเองได้ทุกคืน
บรรทัดเล็ก: ขอบคุณตัวเอง 3 เรื่องเล็กก่อนนอน
เนื้อหา: บางวันไม่มีใครเห็นว่าเราพยายามแค่ไหน เราเลยไม่รอคำชม ก่อนนอนเขียนขอบคุณตัวเอง 3 เรื่องเล็กที่ทำได้ เช่น ตื่นทัน ส่งงานครบ ไม่ยอมแพ้ ปิดสมุดแบบยิ้มได้
ลองจด: ขอบคุณตัวเองที่... (1) (2) (3)

7) หน้าจด 1 วัน (กรอกเองได้)
หัวข้อ: 1% ของเราวันนี้
ช่อง 1: ทำแล้วได้อะไร? ______
ช่อง 2: วันนี้ได้รู้ว่า ______
ช่อง 3: พรุ่งนี้ ข้อเดียวพอ ______
ช่อง 4: คุมอารมณ์ได้ ☐
ช่อง 5: ขอบคุณตัวเองที่ ______

8) ปิด
บรรทัดใหญ่: วันนี้ลองแค่ข้อเดียวก็พอ
บรรทัดเล็ก: ทำซ้ำทุกวัน สิ้นเดือนเปิดสมุดดู จะเห็นว่าเราไปไกลกว่าที่คิด
ชวนเซฟ: เซฟไว้ คืนนี้เริ่มข้อแรกกัน"""

caption = """ช่วงนี้แรงฮึดต้นปีเริ่มน้อยลงไหม
เราเลยลดเป้าเหลือแค่ ดีขึ้นวันละ 1%
1 ถามก่อนทำ: ทำแล้วได้อะไร
2 ฟังหรืออ่าน 10 นาที จด 1 บรรทัด
3 ก่อนนอน ตั้งเป้าพรุ่งนี้ 1 ข้อ
4 เกือบหลุดอารมณ์ จดไว้ 1 บรรทัด
5 ขอบคุณตัวเอง 3 เรื่องก่อนนอน
เซฟไว้ คืนนี้ลองข้อเดียวก็พอ 📌"""

why = ("21 ม.ค. (วันพฤหัส) อยู่ปลายสัปดาห์ที่ 3 ช่วงที่แรงฮึดต้นปีเริ่มลด คำว่า \"วันละ 1%\" ลดเป้าให้เล็กลงพอดีกับอารมณ์นั้น "
       "และต่อจากโพสต์หลักวันที่ 19 (นิสัยใหม่ใช้ราว 66 วัน นับต่อได้) ได้ลื่น ลงเที่ยง 12:00 ช่วงพักกลางวันที่คนเปิดอัลบั้มแล้วเซฟไว้ใช้คืนนั้น "
       "โพสต์หลักวันนี้ 20:00 คือกฎ 24 ชั่วโมงก่อนซื้อของ เป็นเรื่องเงิน ไม่ชนกัน วันนี้ยังไม่มีโพสต์เสริม และห่างโพสต์เสริมวันที่ 4 (9 กฎสั้นๆ ที่มีช่อง 1%) ถึง 17 วัน "
       "อัลบั้มนี้เป็นเรื่องเล่าแบบ \"เรา\" ไม่ใช่ลิสต์กฎ จึงไม่ซ้ำกัน และห่างวันที่ 17 (โพสต์เสริม + วิดีโอเขียนระบายความโกรธ) 4 วัน ข้อ 4 ใช้จดสั้น 1 บรรทัด ไม่ใช่เขียนแล้วฉีก "
       "ข้อ 5 เป็นลิสต์ขอบคุณ 3 เรื่อง ต่างจากวันที่ 28 (เขียนถึงตัวเองแบบเพื่อน) ข้อ 3 ไม่ใช้ตัวอย่าง \"ไม่จับมือถือหลังตื่น\" เพราะชนวันที่ 12 "
       "เรื่องดีไซน์: เจ้าของเพจชอบตัวหนังสือใหญ่ หนา มินิมอลของต้นฉบับ ใน Canva ให้เลขข้อใหญ่มาก หัวข้อหนาตัวใหญ่ เนื้อหาไม่เกิน 4 บรรทัด วางบนพื้นภาพสีครีมที่เว้นว่างไว้ ใช้พื้นเดียวกันทุกหน้าข้อ (สลับรูปมุมได้) ให้อ่านง่ายเหมือนต้นฉบับ")

origin = ("จากอัลบั้ม Lemon8 ที่เจ้าของเพจชอบ \"การพัฒนาตัวเองวันละ 1%\" (@frontier_office) เก็บโครง ปก > 5 เทคนิค เล่าแบบคนแรก + ตัวหนังสือใหญ่ เขียนคำใหม่ทั้งหมด สิ่งที่เปลี่ยน: "
          "(1) ปกเปลี่ยนเป็นบอกผล \"ชีวิตดีขึ้นวันละ 1%\" (เลี่ยงคำ \"เก่งขึ้น\" ที่ซ้ำปกโพสต์เสริมวันที่ 17) + บรรทัดรองบอกวิธี (เริ่มคืนนี้ จดบรรทัดเดียว) "
          "(2) ทุกข้อผูกกับการจด 1 บรรทัด และมีบรรทัด \"ลองจด\" "
          "(3) หัวข้อเป็นผลที่ได้ ไม่ใช่คำคม เช่น \"ทุกการเรียนรู้คือการต่ออายุเป้าหมาย\" เป็น \"ความรู้ทบขึ้นทุกวัน\" "
          "(4) ตัดหัวข้อ \"จบปริญญาหรือ ป.6 ก็ไม่ต่างกัน\" ออกทั้งหมด เพราะอ่านแล้วเหมือนดูถูกระดับการศึกษา ใช้ \"ใจเย็นขึ้นทีละครั้ง\" แทน "
          "(5) ตัดคำสั่งแบบบังคับในต้นฉบับทุกจุด เปลี่ยนเป็นเล่าว่าเราทำอะไร "
          "(6) เปลี่ยนตัวอย่างเป็นของเรา (ฝึกภาษาอังกฤษ/ไม่จับมือถือ 1 ชม. เป็น ส่งสไลด์ก่อนเที่ยง) "
          "(7) ข้อ 5 จากขอบคุณตัวเองที่ไม่ยอมแพ้ เป็นลิสต์ขอบคุณ 3 เรื่องเล็ก "
          "(8) เพิ่มหน้าจด 1 วันให้กรอก และรูปปิดชวนเซฟ "
          "(9) เปลี่ยนพื้นกรมท่าลายผ้าเป็นภาพสีไม้บนกระดาษครีมสไตล์เพจ")

prompt = """STYLE (use for every image): Cozy hand-drawn illustration in soft colored pencil and crayon on textured cream paper, sketchy dark-brown outlines, warm palette with sage green as the main color plus small touches of terracotta, mustard and soft pink, visible pencil strokes, calm and minimal, cute simple round-faced character with short hair in a loose sweater. Portrait 4:5. No readable text, no letters, no numbers, no logos, no watermark; any notes or paper in the scene show only scribbled lines.

COVER: The cute character sitting at a small wooden desk, writing in an open notebook with a pencil, a warm desk lamp glowing beside them. Next to the notebook, a tiny upward path of small round stepping stones climbs gently like a little staircase toward a small sprout with a mustard-yellow flag at the top, as if the notebook page grows into the path. Calm evening mood. Drawing sits in the lower half; keep the top 40% empty plain cream paper for a big bold headline.

TIP-PAGE BACKGROUND (reuse for slides 2-8): Plain textured cream paper filling almost the whole frame, very large empty area (about 80%) for big bold text added later in Canva. One small doodle in the bottom-right corner only: a tiny open notebook with a pencil and two small stepping stones leading up to a little sprout. Optional faint sage-green pencil border along the edges. Keep everything else blank and clean.

VARIATIONS (optional, same background, swap only the corner doodle): slide 2 a small question-mark-shaped paper clip next to a notebook (no letters, just a curved clip shape); slide 3 tiny earphones resting on an open notebook; slide 4 a crescent moon over a notebook on a pillow; slide 5 a small steaming mug and a notebook with one short scribbled line; slide 6 a tiny glowing star over a closed notebook; slide 7 (fill-in page) leave the corner doodle tiny so the whole page fits a 5-row template; slide 8 the character from the cover waving softly beside the stepping-stone path."""

d = {"21": [{"time": "12:00", "format": "อัลบั้ม 8 รูป (ปก + 5 ข้อ + หน้าจด + ปิด) โพสต์เสริม ไม่นับในสัดส่วน",
             "image_text": image_text, "caption": caption, "why": why, "origin": origin, "prompt": prompt}]}
json.dump(d, open("extras-pending-onepct.json", "w"), ensure_ascii=False, indent=2)
