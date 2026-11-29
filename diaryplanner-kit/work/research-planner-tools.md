# งานวิจัย: เครื่องมือวางแผนคอนเทนต์ → แนวทางออกแบบแอป Diary Planner (RIKA)

## 1. ฟีเจอร์เด่นที่ควรลอก

| เครื่องมือ | ฟีเจอร์ / use case ที่ควรลอก |
|---|---|
| **Later** | ปฏิทินสลับได้ทั้งรายสัปดาห์/รายเดือน/เฉพาะดราฟต์ • ดราฟต์แสดงในปฏิทินด้วย**กรอบเส้นประ** • Saved Captions (คลังแคปชัน/แฮชแท็กที่ใช้ซ้ำ เรียงตามความถี่) • โน้ตบนปฏิทินแบบใส่สีได้ • AI Ideas สร้าง content pillar ให้ |
| **Planoly** | **Placeholder ซ้ำทุกสัปดาห์** เพื่อวาง pillar ทั้งเดือนก่อนมีชิ้นงานจริง แล้วค่อยแปลงเป็นดราฟต์ • Ideas Manager (โน้ต/รูป/ลิงก์ แยกโฟลเดอร์) • สลับมุมมอง List/Grid/Gallery • วันสำคัญ/เทศกาลบนปฏิทิน |
| **Buffer** | ช่อง Ideas ที่**ไม่ต้องเลือกช่องทางก่อน** • Kanban จาก Idea → Publish • **Tag ติดไปตลอดวงจรชีวิตโพสต์** และใช้เช็กสมดุลประเภทคอนเทนต์ • กด "แปลงไอเดียเป็นโพสต์" ได้ทันที |
| **Hootsuite** | Content library ของแอสเซต • แนะนำแฮชแท็กจากแคปชัน • แจ้งเตือนรออนุมัติบนมือถือ |
| **Metricool** | ปฏิทิน+คลังโพสต์ใช้ซ้ำ • Heatmap เวลาโพสต์ที่ดีที่สุด • ดึงไฟล์จาก Google Drive/Canva |
| **Meta Business Suite** | Planner ปฏิทินสัปดาห์/เดือน รวม Reels • แท็บ Content แยกตามสถานะ (Published/Scheduled/Drafts) • ตั้งเวลาล่วงหน้าได้ ~75 วัน (พอสำหรับวางทั้งเดือน) |
| **Loomly** | Workflow เลือกได้ 3 แบบ (Original 6 สถานะ / Lite / Zero ไม่มีอนุมัติ) • List View กรอง+bulk approve • Post Ideas ตามวันสำคัญ • Hashtag Collections • ตัวย่อลิงก์+นับคลิก |
| **CoSchedule** | **Color label ตามธีม/ประเภท** และสร้าง saved view ให้ทุก label อัตโนมัติ • Campaign รวมหลายชิ้นงานไว้ที่เดียว • Kanban ตามเฟส |
| **Notion template** | ฐานข้อมูลเดียว หลาย view (Board ตาม Status, Calendar, Table) • ลาก card เปลี่ยน status • Checkbox เป็น checklist |
| **Airtable / Trello** | Calendar สำหรับวันที่ + Kanban สำหรับ pipeline • แยกตาราง Articles / Ideas / Publication แล้วลิงก์กัน • Trello: Ideas → Writing → Editing → Ready → Published |

## 2. จัดกลุ่มฟีเจอร์

**Must-have (ทุกเครื่องมือมี)**
- ปฏิทินรายเดือน + รายการ (List) ของโพสต์เดียวกัน
- สถานะโพสต์ + มุมมอง Kanban ตามสถานะ
- คลังไอเดีย (backlog) ที่ยังไม่ต้องมีวันที่
- Label/Tag ใส่สี (ธีม, pillar, ฟอร์แมต) + ฟิลเตอร์
- ดราฟต์แยกให้เห็นชัดจากของที่พร้อมแล้ว
- ฟิลด์แคปชัน, ลิงก์แอสเซต, โน้ต

**Nice-to-have**
- คลังแคปชัน/แฮชแท็ก/CTA ที่ใช้ซ้ำ (Later, Loomly)
- Placeholder ซ้ำรายสัปดาห์ตาม pillar (Planoly)
- วันสำคัญ/เทศกาลไทยบนปฏิทิน
- Duplicate โพสต์ / คัดลอกโครงทั้งเดือน
- ตัวนับ "สมดุล pillar/ฟอร์แมต" ของเดือน (Buffer tags)
- Export (CSV/ข้อความพร้อมก๊อปไปวางใน Meta)

**ข้าม (ทีม 1-3 คน)**
- Auto-publish ผ่าน API (ใช้ Meta Business Suite ตั้งเวลาแทน)
- Multi-step approval / custom workflow / role permissions
- Social inbox, saved replies, social listening
- Analytics เต็มรูปแบบ, best-time heatmap, competitor tracking
- Feed grid preview แบบ Instagram (เน้น Facebook อยู่แล้ว)

## 3. MVP

**ฟีเจอร์**
1. หน้า "ธีมประจำเดือน" (ตั้งธีม + pillar + เป้าจำนวนโพสต์)
2. ปฏิทินเดือน + List + Kanban (ข้อมูลชุดเดียว)
3. Idea backlog → ลากลงวันที่
4. ฟอร์มโพสต์หน้าเดียว (ปุ่ม "ก๊อปแคปชัน" / "ก๊อปลิงก์")
5. ทะเบียนบทความ ผูกกับโพสต์ (1 บทความ : หลายโพสต์)
6. ช่อง "AI draft" ที่ Claude scheduled task เขียนลง + ตัวบ่งชี้ว่า AI เขียน/คนแก้แล้ว
7. คลัง CTA/แฮชแท็กสั้น ๆ

**Post**
`id, publish_date, publish_time, channel (FB Page/Website), format (Reel/Carousel/Image/Text), month_theme_id, pillar, title (ชื่อเรียกภายใน), hook, script (สำหรับ Reel), caption, cta, hashtags, article_id/article_url, link_placement (caption/คอมเมนต์แรก), status, asset_link (Drive/Canva), thumbnail, owner, ai_draft, ai_generated_at, notes, posted_url, updated_at`

**Month Theme**
`id, month (2027-01), theme_name, description/key message, pillars[], target_counts (เช่น Reel 8 / Carousel 8 / บทความ 4), color, RIKA tone notes, AI prompt brief, key dates`

**Article**
`id, title, slug/url, month_theme_id, pillar, status (Outline/Draft/Review/Published), target_publish_date, summary (ใช้ป้อน AI), keywords, related_posts (นับอัตโนมัติ), owner, notes`

## 4. View และ Layout

| View | มือถือ 375px | เดสก์ท็อป |
|---|---|---|
| ปฏิทินเดือน | ตารางเดือนย่อ: แสดงแค่**จุดสี**ตามฟอร์แมต/สถานะ แตะวัน → แสดงรายการวันนั้นด้านล่าง (agenda) | ตาราง 7 คอลัมน์ การ์ดย่อ (ไอคอนฟอร์แมต + ชื่อ + สีสถานะ) ลากย้ายวันได้ |
| List (agenda) | **มุมมองหลักบนมือถือ** เรียงตามวัน กรองด้วย chip (สถานะ/pillar) | ตาราง sort/filter + แก้ status แบบ inline |
| Kanban | แท็บสถานะเลื่อนแนวนอน ทีละคอลัมน์ | คอลัมน์ครบ ลากการ์ด |
| รายละเอียดโพสต์ | หน้าเต็มจอ ฟิลด์เรียงลงล่าง ปุ่มก๊อปใหญ่ แถบสถานะติดล่าง | Side panel ข้างปฏิทิน |
| สรุปเดือน | การ์ดตัวเลข: วางแล้ว/เป้า, พร้อมโพสต์, ขาดลิงก์บทความ | เหมือนกัน + แถบสมดุล pillar |

แนวทาง: bottom nav 4 ปุ่ม (เดือน / รายการ / ไอเดีย / ธีม), ปุ่ม + ลอย, ปุ่มแตะ ≥44px, ไม่พึ่ง drag บนมือถือ (ใช้ปุ่ม "ย้ายวัน"/dropdown สถานะแทน). หมายเหตุ: Later แสดง Visual Planner เฉพาะเดสก์ท็อป และ Buffer Ideas board เป็นเดสก์ท็อปเท่านั้น — เราควรทำให้ทุกฟังก์ชันใช้ได้บนมือถือ

## 5. Workflow สถานะ

**Idea → AI Draft → Review → Ready → Scheduled → Posted** (+ Skip/Archived)

- **Idea**: มีแค่หัวข้อ/hook อาจยังไม่มีวันที่
- **AI Draft**: Claude เขียน script/caption ลงช่อง ai_draft (task ดึงเฉพาะโพสต์สถานะนี้หรือ Idea ที่มีวันที่)
- **Review**: คนแก้ไข (ไม่มีอนุมัติหลายขั้น — คล้าย Loomly "Lite")
- **Ready**: ต้องผ่าน checklist อัตโนมัติ: มี caption, CTA, ลิงก์บทความ, asset
- **Scheduled**: ตั้งเวลาใน Meta Business Suite แล้ว
- **Posted**: ใส่ posted_url (ตัวเลือก: ยอดวิว/คลิกแบบกรอกมือ)

บทความใช้ workflow แยกที่สั้นกว่า; ถ้าโพสต์ Ready แต่บทความยังไม่ Published ให้ขึ้นเตือน

## 6. Pitfall 5 ข้อที่ควรเลี่ยง

1. **มือถือด้อยกว่าเดสก์ท็อป** — รีวิว Hootsuite บน G2 บอกแอป "limited/clunky" ต้องกลับไปใช้แล็ปท็อป; Loomly มือถือเข้าถึง hashtag group ไม่ได้
2. **ซับซ้อน/แพงเกินทีมเล็ก** — Hootsuite ถูกบ่นเรื่องราคาและ "cumbersome"; ทำให้เรียบง่าย ฟิลด์ไม่บังคับเกินจำเป็น
3. **ฟีเจอร์ถูกล็อกตามแพลน/เครดิต** (Later free tier, AI credits, Buffer จำกัดจำนวน idea/group) — แอปเราใช้ AI ฟรีของตัวเอง จึงไม่ควรมีลิมิตเทียม
4. **ไอเดียกับปฏิทินแยกกันคนละที่** — Buffer: Ideas อยู่ใน Create แต่ปฏิทินอยู่ใน Publish → ทำให้ไอเดียลากลงปฏิทินได้ในหน้าเดียว
5. **ลิงก์พรีวิวหาย/โพสต์ตั้งเวลาเพี้ยนใน Meta Business Suite** — รายงานว่ารูปพรีวิวลิงก์หายตอนโพสต์ตั้งเวลาเผยแพร่ ดังนั้นแอปควรมีฟิลด์ link_placement (ใส่ลิงก์ในคอมเมนต์แรก) และสถานะ Posted ที่ต้องกรอก URL จริงเพื่อเช็กซ้ำ

## แหล่งอ้างอิง
- Later: https://help.later.com/hc/articles/8843980454295 , https://help.later.com/hc/articles/360043245093 , https://later.com/visual-planner/
- Planoly: https://planoly.com/social-planner , https://planoly.com/blog/five-planoly-features-you-should-know-about
- Buffer: https://buffer.com/create , https://buffer.com/resources/introducing-tags-organize-content/ , https://support.buffer.com/hc/en-us/articles/10167855525523
- Loomly: https://blog.loomly.com/loomly-new-workflow/ , https://www.loomly.com/blog/new-list-and-calendar-views , https://blog.loomly.com/hashtag-collections/
- CoSchedule: https://coschedule.com/guide/power-tips/calendar/color-labels , https://coschedule.com/content-calendar
- Meta Business Suite: https://www.lilachbullock.com/meta-business-suite-planner/ , https://buffer.com/resources/how-to-use-meta-business-suite/ , https://developers.facebook.com/community/threads/2615949408864549/
- Metricool: https://metricool.com/planner/ , https://help.metricool.com/en/article/best-time-to-post-on-social-media-in-metricool-hj3rgj/
- Hootsuite: https://www.g2.com/products/hootsuite/reviews , https://www.hootsuite.com/whats-new/accelerate-your-strategy-with-hootsuites-latest-mobile-updates
- Notion: https://www.notion.com/help/guides/this-content-calendar-drives-high-performance-marketing-teamwork
- Airtable / Trello: https://www.airtable.com/articles/best-editorial-calendar-for-your-content , https://zapier.com/blog/kanban-editorial-calendar/ , https://trello.com/use-cases/editorial-calendar
- รีวิว Later: https://g2.com/products/later-social/reviews , https://capterra.com/p/152254/Later/reviews/

หมายเหตุ: ข้อมูลฟีเจอร์ส่วนใหญ่มาจากหน้าการตลาด/help center ของผู้ผลิต และรายละเอียดแพลนอาจเปลี่ยนแปลง
