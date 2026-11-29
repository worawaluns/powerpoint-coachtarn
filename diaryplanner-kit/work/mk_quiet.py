import json
style = ("Cozy hand-drawn illustration in soft colored pencil and crayon on textured cream paper, sketchy dark-brown outlines, "
 "warm palette with sage green as the main color plus small touches of terracotta, mustard and soft pink, visible pencil strokes, "
 "calm, quiet and minimal mood like a slow Sunday morning. Portrait 4:5.")
cover_prompt = style + ("\nCOVER: soft dappled leaf-shadow doodles drawn in pale sage and light grey crayon falling across the cream paper from the top corner, "
 "as if morning sun shines through a tree. Near the bottom, small and off to one side, a cute simple round-faced character with short hair in a loose sweater "
 "sits quietly on the grass leaning against a small tree trunk, writing in a little notebook, a closed book and a cup of tea beside them. "
 "In the middle of the page, a large empty rounded rectangle panel in very light translucent white with a thin soft pencil edge, about 60% of the width and 40% of the height, "
 "left completely blank for the headline to be added later in Canva. Lots of breathing space.\n"
 "No readable text, no letters, no numbers, no logos, no watermark; the notebook shows only scribbled lines.")
bg_prompt = style + ("\nREUSABLE LIST BACKGROUND (same for images 2 to 4): soft dappled leaf-shadow doodles in pale sage and light grey crayon drifting across the cream paper "
 "from one corner, a few tiny falling leaves, no character. A large empty rounded rectangle panel in very light translucent white with a thin soft pencil edge "
 "fills the center, about 80% of the width and 70% of the height, completely blank so a numbered list of 5 to 6 short lines can be added later in Canva. "
 "Keep the panel area plain and evenly lit so dark text stays easy to read. Calm, uncluttered, gentle.\n"
 "No readable text, no letters, no numbers, no logos, no watermark.")
image_text = """1) ปก
บรรทัดใหญ่: เก่งขึ้นเงียบๆ ทุกวัน
บรรทัดเล็ก: 16 แนวคิด โตทีละนิด ไม่บอกใคร
ป้ายเล็ก: เซฟไว้อ่านเช้าวันอาทิตย์

2) ข้อ 1-6
1. ทำเรื่องดีต่อไป แม้ไม่มีใครกดไลก์
2. ตื่นก่อนเดิม 10 นาที เก็บไว้เป็นเวลาของตัวเอง
3. ฟังให้จบ ก่อนคิดคำตอบ
4. เขียนเป้าหมาย 1 บรรทัด ไว้หน้าแรกของสมุด
5. เวลาว่าง 15 นาที ลองหยิบเรื่องใหม่มาเรียน
6. เก็บแรงไว้ลงมือ มากกว่าไว้อธิบาย

3) ข้อ 7-11
7. อยู่ใกล้คนที่ทำให้เราอยากเก่งขึ้น
8. ทำตามที่ตั้งใจไว้ แม้วันนั้นไม่มีใครรู้
9. โกรธได้ แต่ขอเขียนลงกระดาษก่อนพูด
10. ดีกว่าเมื่อวานนิดเดียว ก็นับว่าชนะแล้ว
11. วันที่พลาด จด 1 บรรทัดว่าได้เรียนอะไร

4) ข้อ 12-16
12. เรียงเรื่องสำคัญของชีวิตไว้ในหน้าเดียว แล้วเปิดดูบ่อยๆ
13. ให้เวลาอยู่คนเดียวบ้าง ไว้ฟังใจตัวเอง
14. แข่งกับตัวเองเมื่อวาน ก็พอแล้ว
15. คำติที่มีประโยชน์ เก็บไว้ คำแรงๆ ปล่อยผ่าน
16. ปล่อยให้งานที่เสร็จ เล่าแทนเรา

5) ปิด
โตช้าก็ยังนับว่าโต
ลองเลือก 1 ข้อ เขียนไว้มุมสมุดสัปดาห์นี้"""
caption = """คนที่โตขึ้นทุกปี หลายคนไม่เคยประกาศเลยสักครั้ง
เขาแค่ทำเรื่องเล็กๆ ซ้ำไปเรื่อยๆ
รวมมาให้ 16 ข้อ อ่านสบายๆ เช้าวันอาทิตย์
ลองเลือก 1 ข้อ เขียนไว้มุมสมุดสัปดาห์นี้
เซฟไว้ เปิดอ่านวันที่ใจว่อกแว่กก็ได้นะ 🌿"""
why = ("17 ม.ค. 2027 เป็นวันอาทิตย์ ลง 09:00 ให้เป็นของอ่านช้าๆ เช้าวันหยุด เข้ากับภาพเงาไม้สงบๆ "
 "โพสต์หลักวันนั้นคือคลิป 'หายโกรธได้ ด้วยกระดาษแผ่นเดียว' ตอน 20:00 คนละเรื่องคนละเวลา (ข้อ 9 'เขียนลงกระดาษก่อนพูด' เป็นสะพานเบาๆ ไปถึงคลิปตอนค่ำ) "
 "วันที่ 3, 4 มีโพสต์เสริมแล้ว และวันที่ 10 เป็นอัลบั้มพักของอีกคน จึงไม่ชน "
 "ห่างวันที่ 6 (12 นิสัยเล็กๆ) 11 วัน และแยกมุมชัด: วันที่ 6 เป็นวิธีทำข้อละ 5 นาที ส่วนอันนี้เป็นตัวตน 'โตเงียบๆ' แบบคำสั้น 1 บรรทัด "
 "ตัดข้ออ่านหนังสือออกเพราะซ้ำกับวันที่ 6 ไม่มีตาราง tracker หรือตัวเลขงานวิจัย จึงไม่ทับวันที่ 15 (Habit Tracker) และ 19 (66 วัน) "
 "ข้อที่ผูกกับการเขียน/วางแผน: 4, 9, 11, 12")
origin = ("จากโพสต์ Lemon8 ที่เจ้าของเพจชอบ '18 แนวคิด \"พัฒนาตัวเองเงียบๆ\"' (@prowww21) เขียนใหม่ทุกข้อด้วยคำของเรา เก็บไอเดีย 'เงียบๆ' + ภาพเงาไม้มินิมอล + ลิสต์บรรทัดเดียว "
 "ตัด: ข้อออกกำลังกายเพื่อสุขภาพไม่ใช่โชว์หุ่น (กฎเรื่องหุ่น), คำสัญญา 'รับรองว่าคุณจะเป็น the best ที่สุด', ข้ออ่านหนังสือวันละบท (ซ้ำโพสต์วันที่ 6), ข้อไถมือถือ (รวมเป็นข้อ 5 เรียนเรื่องใหม่), ข้อ 'จัดลำดับความสำคัญให้ถูก' แบบลอยๆ "
 "เปลี่ยน: 'ไม่ต้องแข่งขันกับใคร' > 'แข่งกับตัวเองเมื่อวาน ก็พอแล้ว', 'ควบคุมอารมณ์ได้คือความเหนือระดับ' > 'โกรธได้ แต่ขอเขียนลงกระดาษก่อนพูด', "
 "'ใช้ความล้มเหลวเป็นครู' > 'วันที่พลาด จด 1 บรรทัดว่าได้เรียนอะไร', 'เขียนเป้าหมายทุกวัน' > 'เขียนเป้าหมาย 1 บรรทัดไว้หน้าแรกของสมุด', 'จัดลำดับความสำคัญ' > 'เรียงเรื่องสำคัญไว้ในหน้าเดียว' "
 "18 ข้อ > 16 ข้อ เพิ่มรูปปิดชวนเลือก 1 ข้อไปเขียน")
data = {"17": [{"time": "09:00", "format": "อัลบั้ม 5 รูป (ปก + ลิสต์ 3 รูป + ปิด) ไม่นับในสัดส่วน",
  "image_text": image_text, "caption": caption, "why": why, "origin": origin,
  "prompt": "COVER PROMPT:\n" + cover_prompt + "\n\nLIST BACKGROUND PROMPT (images 2-5, reuse; closing image uses the same background with the panel text centered):\n" + bg_prompt}]}
txt = image_text + caption
for bad in ["ต้อง", "หุ่น", "the best"]:
    assert bad not in txt, bad
json.dump(data, open("extras-pending-quiet.json", "w"), ensure_ascii=False, indent=1)
