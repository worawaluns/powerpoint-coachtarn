import json, os, re, sys, glob

DIR = os.path.dirname(os.path.abspath(__file__))
DAY = "29"
SLUG = "positive-people-protect-your-energy"
URL = "https://diaryplanners.com/blog/" + SLUG

# re-check taken days right before writing
taken = {}
for f in [os.path.join(DIR, "extras.json")] + glob.glob(os.path.join(DIR, "extras-pending-*.json")):
    if f.endswith("extras-pending-goodenergy.json"):
        continue
    for k in json.load(open(f, encoding="utf-8")):
        taken.setdefault(k, []).append(os.path.basename(f))
print("taken:", sorted(taken, key=int))
if DAY in taken:
    sys.exit("day %s already taken by %s" % (DAY, taken[DAY]))

image_text = "ขอให้ปีนี้\nได้อยู่ใกล้คน\nที่เจอแล้วใจเบา"

caption = (
    "หลังเจอใครสักคน ลองสังเกตใจตัวเองดู\n"
    "บางคนเจอแล้วใจเบา บางคนเจอแล้วกลับมาเหนื่อยกว่าเดิม\n"
    "คืนนี้ลองจดชื่อคนที่เจอแล้วใจเบาไว้สัก 3 ชื่อ\n"
    "เสาร์อาทิตย์นี้ทักไปหาเขาสักคน\n"
    "ขอให้รอบตัวเรามีคนแบบนี้เยอะๆ นะ 🤍\n"
    "อ่านวิธีวาดวงคนรอบตัวในสมุดต่อได้ที่นี่\n"
    + URL
)

why = (
    "29 ม.ค. 2027 เป็นวันศุกร์ (1 ม.ค. เป็นวันศุกร์) ยังว่างใน extras.json และ extras-pending-*.json ทุกไฟล์ (เช็กซ้ำก่อนเขียนไฟล์) "
    "ลง 21:00 ตามช่วงภาพเดียวปลอบใจและอวยพร (21:00 ถึง 00:00) คืนวันศุกร์เป็นวันทำงานวันสุดท้ายของเดือนแรก คนเพิ่งเลิกงาน "
    "กำลังคิดว่าเสาร์อาทิตย์จะเจอใคร คำบนภาพ 'ขอให้ปีนี้ได้อยู่ใกล้คนที่เจอแล้วใจเบา' และแคปชันที่ชวนทักหาใครสักคนช่วงเสาร์อาทิตย์จึงเข้ากับจังหวะนี้พอดี "
    "ปลายเดือนยังเหมาะกับแบบฝึกในบล็อก (วาดวงคนรอบตัวจากเดือนที่ผ่านมา) เพราะเห็นภาพทั้งเดือนแล้ว "
    "ระยะห่าง: ห่างภาพเดียวแนวอารมณ์เรื่องขอบเขต (วันที่ 20 พุธ 21:00) 9 วัน และลงหลังโพสต์นั้น บล็อกขอบเขตจึงขึ้นแล้วตอนลิงก์ภายในชี้ไปหา "
    "และห่างภาพเดียวแนวอารมณ์เรื่องลองใหม่ (วันที่ 13 พุธ 21:00) 16 วัน ภาพอารมณ์ 21:00 ทั้งสามชิ้นจึงกระจายเป็น 13 / 20 / 29 ไม่กองกัน "
    "วันข้างเคียงเป็นอัลบั้มเงินวันที่ 30 (12:00) และวงกลม 24 ชม. วันที่ 31 (20:00) คนละแบบและคนละอารมณ์ ไม่ชนกัน "
    "ไม่ลงวันที่ 25 ถึง 27 ที่คนสนใจเรื่องเงินเดือนออก"
)

origin = (
    "จากโพสต์ FB ที่เจ้าของเพจชอบ (เพจ Better me) ภาพพื้นเทาเข้ม ตัวหนังสือขาว 3 บรรทัด ไม่มีแคปชัน "
    "ปรับเนื้อหาใหม่ตามที่เจ้าของเพจขอ (กฎข้อ 12 ห้ามดูออกว่าก๊อป): เปลี่ยนคำสั่งในเครื่องหมายคำพูดเป็นคำอวยพร 'ขอให้...' ตามสูตรภาพเดียวข้อ 1 "
    "ไม่ใช้คำว่า คบ / พลังดี / เลือกคน / เลือกพลังงาน ไม่มีเครื่องหมายคำพูด และไม่ใช้โครงคำซ้ำแบบ 'เลือก... เลือก...' "
    "เปลี่ยนภาพจากพื้นเรียบสีเทาเป็นภาพวาดดินสอสีสไตล์เรา (ตัวละครนั่งกับเพื่อน 2 คนรอบตะเกียง) "
    "เพิ่มแคปชันของเราเองที่ชวนสังเกตใจหลังเจอคน + จดชื่อคนที่เจอแล้วใจเบา และบล็อกเรื่องเลือกคนรอบตัวพร้อมแบบฝึกวาดวงคนรอบตัว "
    "ตรวจเอง 4 บทบาท: บรรณาธิการภาษาไทยกลิ่น AI 2/10 (แก้คำว่า 'เห็นใจตัวเอง' ที่กำกวม, ตัดประโยคปิดย่อหน้าแบบคำคม, เปลี่ยนประโยคปฏิเสธไม่ให้ซ้ำบล็อกขอบเขต) "
    "/ คนอ่านจับก๊อป 2/10 (หัวข้อเดียวกัน แต่ไม่มีคำหรือโครงบรรทัดร่วมกับต้นฉบับ) "
    "/ SEO: คำหลัก 'คนพลังบวก' อยู่ใน H1 seo_title meta และย่อหน้าหัวข้อ มีลิงก์ภายในไป set-boundaries-kindly "
    "/ ข้อเท็จจริง: emotional contagion อ้าง Hatfield และคณะ 1993 แบบกว้างๆ งาน Facebook ของ Kramer และคณะ 2014 (PNAS, N ราว 689,000) "
    "เขียนชัดว่าผลเล็กมาก วัดจากคำที่โพสต์ไม่ใช่ความรู้สึก และโดนวิจารณ์เรื่องจริยธรรม สายด่วน 1323 ตลอด 24 ชั่วโมง"
)

STYLE = ("Cozy hand-drawn illustration in soft colored pencil and crayon on textured cream paper, sketchy dark-brown outlines, "
         "warm palette with sage green as the main color plus small touches of terracotta, mustard and soft pink, "
         "visible pencil strokes, gentle and warm mood. Portrait 4:5.")
SCENE = ("A small round-faced character sitting on a picnic blanket with two friends at dusk, all three relaxed and smiling softly, "
         "one friend laughing with eyes closed, another pouring tea from a small thermos. A little lantern glows in the middle of the "
         "group, with soft hand-drawn glow lines and tiny dots radiating out and gently touching all three of them, showing warmth "
         "shared between friends. A few simple snacks, a teapot and two mugs on the blanket. The group sits in the upper 55% of the "
         "frame; leave the lower 40% as plain empty paper (only a faint blanket edge and a few grass strokes at the very top of that "
         "area) for a short headline to be added later in Canva.")
NOTEXT = "No readable text, no letters, no numbers, no logos, no brand names, no watermark."
prompt = (
    "MAIN PROMPT (cream paper):\n" + STYLE + "\n" + SCENE + "\n" + NOTEXT + "\n\n"
    "DARK VARIANT (night paper):\n"
    "Cozy hand-drawn illustration in soft colored pencil and chalky crayon on textured deep navy-charcoal paper, light cream and "
    "sage-green pencil outlines, warm palette of glowing mustard and soft terracotta for the light, small touches of soft pink, "
    "visible grainy crayon strokes, quiet night mood. Portrait 4:5.\n"
    "Same scene at night: the three friends on a picnic blanket under a few tiny stars and a thin crescent moon, the small lantern "
    "in the middle giving the only warm light, its soft glow lines spreading over their faces and hands. Keep the lower 40% as plain "
    "dark paper with no objects, so white headline text added later in Canva stays easy to read.\n" + NOTEXT
)

extras = {DAY: [{
    "time": "21:00",
    "format": "ภาพเดียว (ภาพอารมณ์ให้แชร์) โพสต์เสริม ไม่นับในสัดส่วน",
    "image_text": image_text,
    "caption": caption,
    "why": why,
    "origin": origin,
    "prompt": prompt,
}]}

blog_md = open(os.path.join(DIR, "goodenergy_blog.md"), encoding="utf-8").read()
post = {DAY: {
    "slug": SLUG,
    "fb_caption": caption,
    "seo_title": "อยู่ใกล้คนพลังบวก เลือกคนรอบตัวยังไงให้ใจเบาขึ้น",
    "meta_description": "เจอบางคนแล้วใจเบา บางคนแล้วเหนื่อย ลองสังเกตสัญญาณ หาเวลาอยู่กับคนพลังบวกให้บ่อยขึ้น ถอยห่างอย่างสุภาพ และวาดวงคนรอบตัวในสมุด",
    "main_keyword": "คนพลังบวก",
    "keywords": ["เลือกคบคน", "คนรอบตัว", "รักษาพลังงานตัวเอง", "อยู่ใกล้คนที่ทำให้สบายใจ", "ถอยห่างอย่างสุภาพ", "เขียนบันทึกสำรวจความสัมพันธ์"],
    "blog_md": blog_md,
}}

# checks
alltext = json.dumps(extras, ensure_ascii=False) + json.dumps(post, ensure_ascii=False)
assert "ต้อง" not in alltext, "found ต้อง"
assert "จง" not in image_text and "จง" not in caption
assert len(post[DAY]["seo_title"]) <= 60, len(post[DAY]["seo_title"])
assert len(post[DAY]["meta_description"]) <= 155, len(post[DAY]["meta_description"])
assert URL in caption and caption.strip().endswith(URL)
assert "set-boundaries-kindly" in blog_md
assert blog_md.startswith("# ") and post[DAY]["main_keyword"] in blog_md.split("\n")[0]

for name, obj in [("extras-pending-goodenergy.json", extras), ("post-content-goodenergy.json", post)]:
    path = os.path.join(DIR, name)
    assert not os.path.exists(path) or "--force" in sys.argv, path + " exists"
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=1)
    json.load(open(path, encoding="utf-8"))
    print("wrote", path)
print("seo_title", len(post[DAY]["seo_title"]), "meta", len(post[DAY]["meta_description"]))
print("caption lines", len(caption.split("\n")), "chars w/o link", len(caption.replace(URL, "")))
