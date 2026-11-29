DONE: 21,23,24,25,27,29,30,31
DONE: 12,13,14,15,16,17,20
DONE: 1,2,3,4,6,10

# Midjourney prompts มกราคม · Diary Planner

> ทุก prompt ผ่านการรีวิวแบบอ่านเป็นตัวหนังสือ (จำลองคณะนักออกแบบ 2 คน และคนอ่าน 3 คน) **ยังไม่ได้รันใน Midjourney จริง** คะแนนจึงเป็นการประเมินว่า prompt น่าจะออกมาดีและสื่อไอเดียได้ ไม่ใช่การตัดสินจากภาพจริง

## วิธีใช้ใน Midjourney (v7)

1. อัปโหลดภาพที่เจ้าของเพจชอบ (58.webp สำหรับ Riso, 59.webp สำหรับ Desk Cover, ภาพสีเทียนที่อนุมัติแล้วสำหรับ Crayon) ไปที่ Midjourney แล้วคัดลอก URL
2. วาง `mj_cover` ใน /imagine (หรือช่อง Imagine บนเว็บ) ถ้าต้องการล็อกสไตล์ ต่อท้ายด้วย `--sref <URL> --sw 150` (ค่า --sw สูง = ยึดสไตล์มากขึ้น ห้ามใส่รหัส sref ที่ไม่ได้มาจากภาพของเราเอง)
3. ทุก prompt มี `--ar 4:5` (ฟีด FB) แล้ว ภาพประกอบย่อย (spots) ใช้ `--ar 1:1` บนพื้นครีมเปล่า เพื่อลบพื้นหลังใน Canva ได้ง่าย
4. เลือก 1 ใน 4 ภาพ กด Upscale (Subtle) ถ้าอยากได้ทางเลือกเพิ่ม กด Vary (Subtle) หรือใส่ `--chaos 10-20`
5. ภาพที่ Midjourney ใส่ตัวหนังสือเพี้ยนมา ให้ใช้ Vary (Region) ลบตรงนั้น หรือกด Reroll (เรามี `--no text, letters, words, numbers...` อยู่แล้ว)
6. ดาวน์โหลด แล้ววางในเทมเพลต Canva **ตัวหนังสือไทยทั้งหมดใส่ใน Canva** ตามช่อง `text_zone`
7. อัลบั้ม: เจนปก 1 ภาพ + พื้นหลังหน้าใน (`mj_inner`) 1 ภาพ ใช้ซ้ำทุกหน้า แล้ววาง spot ประกอบเฉพาะหน้าที่ระบุ
8. RIKA: คู่มือแบรนด์ข้อ 1 บอกว่าคอนเทนต์เพจไม่มีตัวละครแบรนด์ จึงไม่ใส่ RIKA ในทุก prompt (Midjourney วาด RIKA ให้เหมือนเดิมทุกครั้งไม่ได้อยู่แล้ว) ถ้าเจ้าของเพจเปลี่ยนใจ วางสติกเกอร์ RIKA ใน Canva ได้ที่มุมล่างของ text_zone

## Style system

### Crayon Diary (`crayon_diary`)

- หน้าตา: The approved look: soft colored pencil + waxy crayon on warm cream paper, sketchy dark-brown line, sage/terracotta/mustard/blush.
- ใช้เมื่อ: Emotional share singles (21:00 comfort posts) and soft mind-set albums. Cream paper by default; navy-paper night variant for 21:00+ shares (fb-insights: dark images share well at night).
- sref: Owner's approved crayon image (any accepted cream-paper post image) --sw 150
- Suffix: `hand-drawn illustration in soft colored pencil and waxy crayon on warm cream paper (#F6EFE2), sketchy dark-brown outlines, visible directional crayon strokes with paper tooth showing through, warm palette of sage green, terracotta, mustard and blush pink, simple rounded shapes, cozy and calm --ar 4:5 --style raw --stylize 150`
- Night suffix: `hand-drawn illustration in soft colored pencil and pastel crayon on deep navy paper (#1F2A44), pale cream and sage outlines, warm glowing mustard and terracotta accents, visible crayon strokes, soft and quiet night mood`

### Riso Notebook (`riso_notebook`)

- หน้าตา: Like images/58.webp: bold flat risograph spot inks (sunflower yellow, sky blue, coral pink, grass green) on off-white stock, thin black line, isometric objects.
- ใช้เมื่อ: Named rules, challenges and 'hack' albums (2-2-2 rule, 1%, 30-day) and punchy singles where a bold idea must read at thumbnail size.
- sref: images/58.webp (upload to Discord/web first, use its URL) --sw 200
- Suffix: `flat risograph print illustration, spot inks of sunflower yellow, sky blue and coral pink with a grass-green accent on off-white uncoated stock, thin black ink linework, slight ink misregistration and fine riso grain, crayon texture inside the flat fills, isometric view, bold simple shapes, playful editorial --ar 4:5 --style raw --stylize 200`

### Cozy Desk Cover (`cozy_desk_cover`)

- หน้าตา: Like images/59.webp: a cream softcover booklet photographed on a cobalt-blue surface, its cover printed with a framed gouache/pencil desk scene and a big blank title panel on top.
- ใช้เมื่อ: Study and note-taking albums (6, 15, 23) as a recognisable 'notebook series'; the printed blank panel is the built-in headline zone.
- sref: images/59.webp --sw 200
- Suffix: `illustrated notebook-cover mockup: a cream softcover booklet lying flat on a cobalt-blue surface, its cover printed with a gouache and colored-pencil illustration inside a thin pale-sage frame, flat bright colors of leaf green, peach, coral red, butter yellow and sky blue, thin brown linework, a large blank cream title panel across the top 30% of the cover --ar 4:5 --style raw --stylize 150`

### Paper-Cut Collage (`paper_cut_collage`)

- หน้าตา: Layered cut and torn construction paper + kraft, soft real drop shadows, washi tape; tactile 'sorting things into piles' feeling.
- ใช้เมื่อ: Money posts (14, 25, 27, 30): jars, envelopes, tiers and pots read as physical 'portions' of money; feels concrete, not like a finance app.
- sref: none yet; after the first approved collage, reuse that image as --sref for the rest of the money series
- Suffix: `layered paper-cut collage, cut and torn construction paper and kraft paper, pieces raised a few millimetres with soft realistic drop shadows, subtle paper-fiber texture, warm palette of terracotta, mustard, sage green, cream and kraft brown, soft daylight from the upper left, handmade and tactile --ar 4:5 --style raw --stylize 200`

### Soft Gouache Storybook (`gouache_storybook`)

- หน้าตา: Matte gouache picture-book scenes with dry-brush texture and fine paper grain, low-contrast dusty indigo + butter yellow + cream + coral; dawn or lamp-lit night.
- ใช้เมื่อ: Story-like mind-set albums that need atmosphere (2, 16, 24): a single scene that carries a feeling.
- sref: optional; use the first approved gouache cover to lock the series
- Suffix: `soft gouache picture-book illustration, matte opaque color masses with gentle dry-brush texture, fine paper grain across the whole image including empty areas, no hard outlines, limited palette of dusty indigo, butter yellow, warm cream and soft coral, one warm light source, quiet and comforting --ar 4:5 --stylize 250`

### Minimal Line + One Accent (`line_one_accent`)

- หน้าตา: Fine-liner ink drawing on cream, one accent colour only on the focal point, huge negative space.
- ใช้เมื่อ: Text-heavy save singles and dense albums (4, 17) where the art supports, not competes with, many lines of Thai text.
- sref: optional; approved crayon image at low weight --sw 50 to keep the brand warmth
- Suffix: `minimal fine-liner ink drawing on cream paper (#F6EFE2), confident single-weight dark-brown line, loose sketchy hachure shading, only ONE accent color used on the focal object, everything else line only, generous negative space, calm editorial illustration --ar 4:5 --style raw --stylize 75`

## รายวัน

### 1 ม.ค. · ชาเลนจ์ชีวิตดีขึ้นใน 30 วัน

*อัลบั้ม 6 รูป* · สไตล์: **riso_notebook** · คะแนน designer 8.3 / reader 8.1

**คอนเซปต์:** เส้นทางกระดานเกม 30 ช่องวิ่งข้ามหน้าสมุด แบ่ง 3 แถบสีตามช่วงวัน (เช้าเหลือง ระหว่างวันฟ้า ก่อนนอนน้ำเงิน) ปลายทางคือพระอาทิตย์ขึ้น ช่องแรกๆ ถูกติ๊กแล้ว ทำให้ 'ติ๊กวันละช่อง' กลายเป็นเกมเดินหน้าที่เห็นปลายทาง ไม่ใช่ตารางเปล่า

**Cover prompt**

```
Isometric view of an open notebook lying on a sunflower-yellow table; across its two pages winds a board-game path of about thirty small square tiles in three color bands, butter-yellow tiles with a tiny sun, then sky-blue tiles with a tiny coffee cup, then deep-blue tiles with a tiny crescent moon; the first few tiles are ticked with coral crayon marks; the path ends at a small rising sun peeking over the page corner; a coral pencil rests beside the notebook; the notebook sits in the lower 55% of the frame, large empty off-white area across the top 40% for a headline, clean and uncluttered, flat risograph print illustration, spot inks of sunflower yellow, sky blue and coral pink with a grass-green accent on off-white uncoated stock, thin black ink linework, slight ink misregistration and fine riso grain, crayon texture inside the flat fills, isometric view, bold simple shapes, playful editorial --ar 4:5 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Inner page background (ใช้ซ้ำทุกหน้า)**

```
A flat off-white notebook page seen straight-on with a soft sky-blue riso border, a tiny row of yellow, sky-blue and deep-blue square tiles running along the bottom edge like a path, the rest of the page completely empty for body text, flat risograph print illustration, spot inks of sunflower yellow, sky blue and coral pink with a grass-green accent on off-white uncoated stock, thin black ink linework, slight ink misregistration and fine riso grain, crayon texture inside the flat fills, isometric view, bold simple shapes, playful editorial --ar 4:5 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: หมวด 1 ช่วงเช้า**

```
A window with curtains pulled open and morning sun pouring in, a smartphone lying face-down on the sill, a small notebook beside it, isolated on plain off-white background, small simple spot illustration, flat risograph print illustration, spot inks of sunflower yellow, sky blue and coral pink with a grass-green accent on off-white uncoated stock, thin black ink linework, slight ink misregistration and fine riso grain, crayon texture inside the flat fills, isometric view, bold simple shapes, playful editorial --ar 1:1 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: หมวด 2 ระหว่างวัน**

```
Headphones resting on an open paperback book with a coral bookmark, a tiny lightbulb doodle above it, isolated on plain off-white background, small simple spot illustration, flat risograph print illustration, spot inks of sunflower yellow, sky blue and coral pink with a grass-green accent on off-white uncoated stock, thin black ink linework, slight ink misregistration and fine riso grain, crayon texture inside the flat fills, isometric view, bold simple shapes, playful editorial --ar 1:1 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: หมวด 3 ก่อนนอน**

```
A smartphone charging on a shelf far from a cozy bed, a crescent moon in the window, a closed notebook on the bedside table, isolated on plain off-white background, small simple spot illustration, flat risograph print illustration, spot inks of sunflower yellow, sky blue and coral pink with a grass-green accent on off-white uncoated stock, thin black ink linework, slight ink misregistration and fine riso grain, crayon texture inside the flat fills, isometric view, bold simple shapes, playful editorial --ar 1:1 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Text zone:** ปก: บน 40% (บรรทัดเล็กบน > หัวใหญ่ > เลข 'ใน 30 วัน' ตัวใหญ่สุด) บรรทัดเล็กและ *หมายเหตุ ไว้แถบล่างสุดใต้สมุด / หน้าใน: กลางหน้าทั้งหมด หลบแถบช่องสีด้านล่าง / หน้าตาราง 30 ช่อง: วาดตารางใน Canva บนพื้นหลังหน้าใน

**Variation tip:** Midjourney นับ 30 ช่องไม่ตรง ไม่เป็นไร เส้นทางอ่านออกเป็นเกมอยู่แล้ว ถ้าทางรก ลด --stylize เป็น 100 หรือเติม 'fewer, larger tiles'

**Review log:**

- R1: designer 8.3 / reader 8.1 ผ่านรอบแรก ข้อสังเกต: ระวังช่องเยอะจนรก เลยกำหนดให้สมุดอยู่แค่ล่าง 55%

<sub>Designer: AD 8.2 · Social 8.4 | Reader: 24y first jobber 8.0 · 20y student 8.5 · 30y office 7.8</sub>

### 2 ม.ค. · 8 สิ่งที่จะเปลี่ยนชีวิตคุณภายใน 1 ปี

*อัลบั้ม 10 รูป* · สไตล์: **gouache_storybook** · คะแนน designer 8.1 / reader 8.0

**คอนเซปต์:** หินข้ามลำธาร 8 ก้อนพาจากฝั่งหน้าหนาวสีฟ้าซีดไปฝั่งดอกไม้บาน หิน 1 ก้อน = 1 ข้อ = ก้าวเล็กๆ ตลอดปี สมุดที่วางบนหินก้อนแรกบอกว่าเริ่มจากการเขียน ภาพเดียวเล่าทั้ง 'เปลี่ยนชีวิต' และ 'ภายใน 1 ปี'

**Cover prompt**

```
A calm stream at early morning seen from a slightly high angle; eight round flat stepping stones cross the water in a gentle S-curve from a frosty pale-blue winter bank in the lower left to a blooming spring bank with tiny flowers in the middle right; a small open notebook rests on the first stone like a map; warm sunrise light glinting on the water; the stream and stones fill the lower 60% of the frame, the top third is soft empty cream sky for a big number and headline, soft gouache picture-book illustration, matte opaque color masses with gentle dry-brush texture, fine paper grain across the whole image including empty areas, no hard outlines, limited palette of dusty indigo, butter yellow, warm cream and soft coral, one warm light source, quiet and comforting --ar 4:5 --stylize 250 --no text, letters, words, numbers, logo, watermark, signature
```

**Inner page background (ใช้ซ้ำทุกหน้า)**

```
Plain warm cream paper with fine gouache grain, a single small round stepping stone with a soft ripple of water in the bottom-left corner, the rest of the page empty for two lines of large text, soft gouache picture-book illustration, matte opaque color masses with gentle dry-brush texture, fine paper grain across the whole image including empty areas, no hard outlines, limited palette of dusty indigo, butter yellow, warm cream and soft coral, one warm light source, quiet and comforting --ar 4:5 --stylize 250 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: ข้อ 1 จดเรื่องโชคดี 3 เรื่อง**

```
A small open notebook by a bedside lamp with three tiny drawn hearts on the page, isolated on plain cream background, small spot illustration, soft gouache picture-book illustration, matte opaque color masses with gentle dry-brush texture, fine paper grain across the whole image including empty areas, no hard outlines, limited palette of dusty indigo, butter yellow, warm cream and soft coral, one warm light source, quiet and comforting --ar 1:1 --stylize 250 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: ข้อ 2 คืนที่เหงา**

```
A single warm mug of cocoa and a knitted blanket by a night window with one star, isolated on plain cream background, small spot illustration, soft gouache picture-book illustration, matte opaque color masses with gentle dry-brush texture, fine paper grain across the whole image including empty areas, no hard outlines, limited palette of dusty indigo, butter yellow, warm cream and soft coral, one warm light source, quiet and comforting --ar 1:1 --stylize 250 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: ข้อ 7 ขยับตัวทุกวัน**

```
A pair of worn sneakers and a jump rope beside a small towel, isolated on plain cream background, small spot illustration, soft gouache picture-book illustration, matte opaque color masses with gentle dry-brush texture, fine paper grain across the whole image including empty areas, no hard outlines, limited palette of dusty indigo, butter yellow, warm cream and soft coral, one warm light source, quiet and comforting --ar 1:1 --stylize 250 --no text, letters, words, numbers, logo, watermark, signature
```

**Text zone:** ปก: บน 35% เลข '8 สิ่ง' ใหญ่มาก ซ้ายบน หัวใหญ่ใต้เลข บรรทัด 'ภายใน 1 ปี' ต่อท้าย ที่มาไว้มุมล่างขวาบนพื้นน้ำ (ตัวเล็ก สีครีม) / หน้าใน: ตรงกลาง-บน หินอยู่มุมล่างซ้าย ใส่เลขข้อบนหินได้ใน Canva

**Variation tip:** ถ้าหินไม่ครบ 8 ก้อนหรือเรียงไม่เป็นทาง ใช้ Vary (Region) ที่ลำธาร หรือเพิ่ม --chaos 10 ลองหลายชุด

**Review log:**

- R1 (ภาพวางของ 8 ชิ้นบนโต๊ะ flat lay): designer 6.9 / reader 6.8 ตก: ดูเป็นโพสต์ขายของ ไม่สื่อ 'เปลี่ยนชีวิตใน 1 ปี'
- R2 (หินข้ามลำธารจากหนาวไปฤดูใบไม้ผลิ): designer 8.1 / reader 8.0 ผ่าน

<sub>Designer: AD 8.3 · Social 7.9 | Reader: 24y first jobber 8.0 · 20y student 7.8 · 30y office 8.2</sub>

### 3 ม.ค. · Just make it exist first

*ภาพเดียว* · สไตล์: **riso_notebook** · คะแนน designer 8.5 / reader 8.6

**คอนเซปต์:** ต่อยอดภาพ 58 ที่เจ้าของเพจชอบ: ช่องบน หน้าสมุดที่ขีดเขียนสีเขียวเลอะเทอะ (ทำให้เกิดขึ้นก่อน) ช่องล่าง รอยเลอะเดิมกลายเป็นวงกลมเรียบร้อยและมีต้นอ่อนงอกออกมาจากหน้ากระดาษ (ค่อยทำให้ดีทีหลัง) ความเละคือดินที่ทำให้มีอะไรงอกได้

**Cover prompt**

```
Risograph comic page with two stacked rectangular panels inside a wide off-white margin. Top panel: an isometric open notebook on a sunflower-yellow table against sky-blue wall corners, the page covered by a messy green crayon scribble that spills past the edges, a coral pencil and a small eraser beside it. Bottom panel: the very same notebook and angle, the scribble has become a neat round green shape and a small real sprout with two leaves grows up out of the page. A wide empty off-white band in the top 20% of the frame above the first panel and a second empty off-white band between the two panels for captions, flat risograph print illustration, spot inks of sunflower yellow, sky blue and coral pink with a grass-green accent on off-white uncoated stock, thin black ink linework, slight ink misregistration and fine riso grain, crayon texture inside the flat fills, isometric view, bold simple shapes, playful editorial --ar 4:5 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Text zone:** แถบครีมบนสุด (20%): 'Just make it exist first' + 'แค่ทำให้มันเกิดขึ้นก่อน' / แถบครีมระหว่างช่อง: 'You can make it good later' + 'แล้วค่อยทำให้ดีขึ้นทีหลัง' (ข้อความคู่กับภาพช่องล่าง)

**Variation tip:** ใช้ 58.webp เป็น --sref --sw 250 จะได้ลายเส้นเดียวกับที่เจ้าของเพจชอบ ถ้าช่องว่างระหว่างภาพแคบไป เติม 'generous gutter between panels'

**Review log:**

- R1 (เหมือน 58.webp ทุกอย่าง ไม่มีที่ว่างสำหรับข้อความ): designer 7.0 / reader 8.2 ตก designer: ภาพสวยแต่ใส่ 4 บรรทัดไม่ได้
- R2 (เพิ่มแถบครีมบนและระหว่างช่อง ให้ต้นอ่อนงอกจากหน้ากระดาษชัดขึ้น): designer 8.5 / reader 8.6 ผ่าน

<sub>Designer: AD 8.4 · Social 8.6 | Reader: 24y first jobber 8.8 · 20y student 8.5 · 30y office 8.6</sub>

### 4 ม.ค. · 9 กฎในการพัฒนาตัวเอง

*ภาพเดียว ตาราง 9 ช่อง* · สไตล์: **line_one_accent** · คะแนน designer 7.7 / reader 7.7

**คอนเซปต์:** กบเหลาดินสอ: ดินสอทู่เข้าไป ออกมาแหลมคม ขี้ดินสอสีส้มอิฐม้วนเป็นลูกศรชี้ขึ้น = 'เปลี่ยนเป็นเวอร์ชันที่ดีกว่าเดิม' วางเป็นภาพหัวเล็กๆ ด้านบน แล้วปล่อยพื้นที่ 9 ช่องให้ตัวหนังสือเป็นพระเอก

**Cover prompt**

```
A small vignette in the top-right corner: a pencil being sharpened in a little hand-crank sharpener, one long curly terracotta pencil shaving spiralling out and up like an upward arrow, the pencil tip freshly sharp; below it, a 3 by 3 grid of nine rounded empty cards drawn with fine brown line, each card mostly blank with a tiny terracotta dot in its top-left corner; the top-left 25% of the frame left empty for a headline, the accent color is terracotta only, minimal fine-liner ink drawing on cream paper (#F6EFE2), confident single-weight dark-brown line, loose sketchy hachure shading, only ONE accent color used on the focal object, everything else line only, generous negative space, calm editorial illustration --ar 4:5 --style raw --stylize 75 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: ไอคอน 9 กฎ (วางมุมบนซ้ายของแต่ละช่องใน Canva)**

```
A sheet of nine small separate line icons in a loose 3 by 3 layout on plain cream: a hand counting down with five fingers, a small sand timer, a short checklist with three ticks, a sun rising behind a clock, five dots circled among many dots, two linked chain rings, a calendar page with a falling leaf, a tiny step stair, a winding path with a little flag, consistent line weight, minimal fine-liner ink drawing on cream paper (#F6EFE2), confident single-weight dark-brown line, loose sketchy hachure shading, only ONE accent color used on the focal object, everything else line only, generous negative space, calm editorial illustration --ar 1:1 --style raw --stylize 75 --no text, letters, words, numbers, logo, watermark, signature
```

**Text zone:** ซ้ายบน 25%: หัวใหญ่ + บรรทัดเล็ก / 9 การ์ด: ชื่อกฎตัวหนาบรรทัดแรก คำอธิบาย 2 บรรทัดใต้ (ถ้าตารางที่ได้เบี้ยว ใช้ภาพแค่ส่วนกบเหลาและวาดการ์ด 9 ช่องใน Canva)

**Variation tip:** Midjourney วาดตาราง 3x3 เป๊ะไม่เสมอ ทางที่ชัวร์: เจนแค่ภาพกบเหลาด้วย --ar 1:1 แล้วทำตารางใน Canva ไอคอนตัดจาก spot sheet ทีละตัว

**Review log:**

- R1 (ตาราง 9 ช่องสีพาสเทลพร้อมไอคอนเรียงตามลำดับ): designer 6.6 / reader 6.3 ตก: ไม่มีไอเดียภาพ และ MJ เรียงไอคอนตามลำดับไม่ได้
- R2 (เพิ่มกบเหลาดินสอเป็นตัวสื่อ 'เวอร์ชันดีกว่าเดิม' + แยกไอคอนเป็น spot sheet): designer 7.7 / reader 7.7 ผ่าน

<sub>Designer: AD 7.8 · Social 7.6 | Reader: 24y first jobber 7.5 · 20y student 7.9 · 30y office 7.6</sub>

### 6 ม.ค. · HOW TO จดโน้ตแบบมี 'คุณภาพ'

*อัลบั้ม 8 รูป* · สไตล์: **cozy_desk_cover** · คะแนน designer 7.9 / reader 7.9

**คอนเซปต์:** กระชอนร่อนเหนือสมุด: เศษคำขีดเขียนสีเทาร่วงผ่านรูไป เหลือก้อนทองเล็กๆ 3 ก้อนในกระชอน = จดแบบมีคุณภาพคือเก็บแต่ใจความ ไม่ใช่จดทุกคำ เปิดซีรีส์จดโน้ต (6/15/23) ด้วยกรอบปกสมุดแบบ 59.webp ให้จำได้ว่าเป็นชุดเดียวกัน

**Cover prompt**

```
Framed illustration on the cover: a cozy study desk by a window at dusk, an open notebook on the desk, and held above it a simple kitchen sieve; a flurry of tiny grey scribble scraps and pencil shavings falls through the mesh onto the desk, while three small shining mustard-gold nuggets stay in the sieve catching the warm desk-lamp light; a mug and a pencil nearby, illustrated notebook-cover mockup: a cream softcover booklet lying flat on a cobalt-blue surface, its cover printed with a gouache and colored-pencil illustration inside a thin pale-sage frame, flat bright colors of leaf green, peach, coral red, butter yellow and sky blue, thin brown linework, a large blank cream title panel across the top 30% of the cover --ar 4:5 --style raw --stylize 150 --no text, letters, words, numbers, logo, watermark, signature
```

**Inner page background (ใช้ซ้ำทุกหน้า)**

```
A flat cream page with the same thin pale-sage frame as the cover, a tiny vignette of a kitchen sieve holding three gold nuggets in the bottom-right corner, the rest of the page blank for a heading and four lines of text, illustrated notebook-cover mockup: a cream softcover booklet lying flat on a cobalt-blue surface, its cover printed with a gouache and colored-pencil illustration inside a thin pale-sage frame, flat bright colors of leaf green, peach, coral red, butter yellow and sky blue, thin brown linework, a large blank cream title panel across the top 30% of the cover --ar 4:5 --style raw --stylize 150 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: ข้อ 1 เขียนคำถามบนหัวกระดาษ**

```
An open notebook with a large hand-drawn question-mark-shaped bookmark ribbon at the top of the page, isolated on plain cream background, small spot illustration, illustrated notebook-cover mockup: a cream softcover booklet lying flat on a cobalt-blue surface, its cover printed with a gouache and colored-pencil illustration inside a thin pale-sage frame, flat bright colors of leaf green, peach, coral red, butter yellow and sky blue, thin brown linework, a large blank cream title panel across the top 30% of the cover --ar 1:1 --style raw --stylize 150 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: ข้อ 3 โยงด้วยลูกศร**

```
Three small paper cards connected by curved hand-drawn arrows in a chain, isolated on plain cream background, small spot illustration, illustrated notebook-cover mockup: a cream softcover booklet lying flat on a cobalt-blue surface, its cover printed with a gouache and colored-pencil illustration inside a thin pale-sage frame, flat bright colors of leaf green, peach, coral red, butter yellow and sky blue, thin brown linework, a large blank cream title panel across the top 30% of the cover --ar 1:1 --style raw --stylize 150 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: ข้อ 5 ทวนภายใน 24 ชม.**

```
A hand covering half of an open notebook page, a small clock beside it, isolated on plain cream background, small spot illustration, illustrated notebook-cover mockup: a cream softcover booklet lying flat on a cobalt-blue surface, its cover printed with a gouache and colored-pencil illustration inside a thin pale-sage frame, flat bright colors of leaf green, peach, coral red, butter yellow and sky blue, thin brown linework, a large blank cream title panel across the top 30% of the cover --ar 1:1 --style raw --stylize 150 --no text, letters, words, numbers, logo, watermark, signature
```

**Text zone:** ปก: ช่องครีมว่างที่พิมพ์ไว้บนปก (บน 30%) ใส่ 'เตรียมจด' ป้ายเล็ก > HOW TO > หัวใหญ่ บรรทัดเล็กไว้แถบฟ้าใต้ตัวเล่มหรือในช่องเดียวกัน / หน้าใน: ในกรอบทั้งหน้า เว้นมุมล่างขวา

**Variation tip:** ใช้ 59.webp เป็น --sref --sw 200 ถ้ากระชอนกลายเป็นตะแกรงอย่างอื่น เพิ่ม 'round metal mesh kitchen strainer with a handle'

**Review log:**

- R1 (ถาดร่อนทองแบบนักขุดทอง): designer 7.6 / reader 6.7 ตก reader: 'ร่อนทองไกลตัว ต้องคิดนาน'
- R2 (เปลี่ยนเป็นกระชอนในครัวที่ทุกคนรู้จัก ตั้งเหนือสมุดบนโต๊ะเรียน): designer 7.9 / reader 7.9 ผ่าน

<sub>Designer: AD 8.0 · Social 7.8 | Reader: 24y first jobber 7.9 · 20y student 8.2 · 30y office 7.6</sub>

### 10 ม.ค. · พักยังไงให้ยิ่ง Productive

*อัลบั้ม 7 รูป* · สไตล์: **crayon_diary** · คะแนน designer 8.1 / reader 8.2

**คอนเซปต์:** หน้ากระดาษสมุดพับเป็นเปลญวนเล็กๆ ผูกระหว่างดินสอ 2 แท่ง ในเปลมีแก้วชาอุ่นกับผ้าห่ม นาฬิกาปลุกข้างๆ ผูกริบบิ้นไว้ = พักบนกระดาษแผ่นเดียว มีเวลาจบ พักแบบมีแผนไม่ใช่ขี้เกียจ

**Cover prompt**

```
A notebook page folded into a tiny paper hammock strung between two upright pencils standing in a pink eraser base; inside the hammock a small steaming cup of tea and a folded knitted blanket rest; a little alarm clock beside it has a crayon ribbon tied around its bell; a few drifting leaves and lazy afternoon light; the scene sits in the lower 55% of the frame, the top 40% is empty cream paper for a headline, hand-drawn illustration in soft colored pencil and waxy crayon on warm cream paper (#F6EFE2), sketchy dark-brown outlines, visible directional crayon strokes with paper tooth showing through, warm palette of sage green, terracotta, mustard and blush pink, simple rounded shapes, cozy and calm --ar 4:5 --style raw --stylize 150 --no text, letters, words, numbers, logo, watermark, signature
```

**Inner page background (ใช้ซ้ำทุกหน้า)**

```
Plain warm cream paper with a tiny folded-paper hammock doodle in the bottom-right corner, everything else empty for a heading and three lines of body text, hand-drawn illustration in soft colored pencil and waxy crayon on warm cream paper (#F6EFE2), sketchy dark-brown outlines, visible directional crayon strokes with paper tooth showing through, warm palette of sage green, terracotta, mustard and blush pink, simple rounded shapes, cozy and calm --ar 4:5 --style raw --stylize 150 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: วิธี 1 ขีดเวลาจบ**

```
A small round wall clock with a crayon line drawn across it marking a stopping point, isolated on plain cream background, small spot illustration, hand-drawn illustration in soft colored pencil and waxy crayon on warm cream paper (#F6EFE2), sketchy dark-brown outlines, visible directional crayon strokes with paper tooth showing through, warm palette of sage green, terracotta, mustard and blush pink, simple rounded shapes, cozy and calm --ar 1:1 --style raw --stylize 150 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: วิธี 2 เช็กแบต 3 บรรทัด**

```
A hand-drawn battery with four of ten bars filled in sage green, isolated on plain cream background, small spot illustration, hand-drawn illustration in soft colored pencil and waxy crayon on warm cream paper (#F6EFE2), sketchy dark-brown outlines, visible directional crayon strokes with paper tooth showing through, warm palette of sage green, terracotta, mustard and blush pink, simple rounded shapes, cozy and calm --ar 1:1 --style raw --stylize 150 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: วิธี 3 เมนูพักนอกบ้าน**

```
A little hand-drawn neighborhood map with three tiny pins at a bookshop, a market stall and a cafe, isolated on plain cream background, small spot illustration, hand-drawn illustration in soft colored pencil and waxy crayon on warm cream paper (#F6EFE2), sketchy dark-brown outlines, visible directional crayon strokes with paper tooth showing through, warm palette of sage green, terracotta, mustard and blush pink, simple rounded shapes, cozy and calm --ar 1:1 --style raw --stylize 150 --no text, letters, words, numbers, logo, watermark, signature
```

**Text zone:** ปก: บน 40% ('Reset life' ป้ายเล็ก > หัวใหญ่ 2 บรรทัด) บรรทัดเล็กล่างไว้ใต้เปลเหนือขอบล่าง / หน้าใน: บนลงกลาง หลบมุมล่างขวา

**Variation tip:** ถ้าเปลห้อยไม่สมจริง เติม 'the paper hammock sags gently under the weight' หรือ --chaos 15

**Review log:**

- R1: designer 8.1 / reader 8.2 ผ่านรอบแรก ข้อเสนอ: ใส่นาฬิกาปลุกให้เห็นว่า 'มีเวลาจบ' (ใส่แล้ว)

<sub>Designer: AD 8.1 · Social 8.0 | Reader: 24y first jobber 8.3 · 20y student 7.9 · 30y office 8.4</sub>

### 12 ม.ค. · เลิกขี้เกียจด้วยกฎ 2-2-2

*อัลบั้ม 5 รูป* · สไตล์: **riso_notebook** · คะแนน designer 8.2 / reader 8.2

**คอนเซปต์:** โดมิโนตัวจิ๋วเท่ายางลบถูกดินสอเขี่ยล้ม แล้วล้มต่อเป็นโดมิโนที่ใหญ่ขึ้นเรื่อยๆ จนเป็นสมุด หนังสือหนา และแล็ปท็อป = 'ขยับส่วนที่เล็กที่สุดก่อน' แล้วงานใหญ่จะตามมาเอง ตรงกับข้อ 'นับ 1 2 แล้วขยับ'

**Cover prompt**

```
Isometric domino chain on a sky-blue desk: a tiny domino no bigger than a pencil eraser is just tipping over, nudged by the tip of a coral pencil, starting a row of dominoes that grow bigger and bigger, the later ones are a notebook, a thick book and finally an open laptop, small motion lines show the fall beginning; the chain runs diagonally across the lower half of the frame from lower-left to middle-right, the top 40% is empty off-white space for a headline, flat risograph print illustration, spot inks of sunflower yellow, sky blue and coral pink with a grass-green accent on off-white uncoated stock, thin black ink linework, slight ink misregistration and fine riso grain, crayon texture inside the flat fills, isometric view, bold simple shapes, playful editorial --ar 4:5 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Inner page background (ใช้ซ้ำทุกหน้า)**

```
A flat off-white notebook page with a thin sunflower-yellow riso border and a tiny row of three dominoes of increasing size in the bottom-right corner, the rest empty for a heading and body text, flat risograph print illustration, spot inks of sunflower yellow, sky blue and coral pink with a grass-green accent on off-white uncoated stock, thin black ink linework, slight ink misregistration and fine riso grain, crayon texture inside the flat fills, isometric view, bold simple shapes, playful editorial --ar 4:5 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: กฎ 1 นับ 1 2 แล้วขยับ**

```
A smartphone flipped face-down next to an open laptop with a slide on screen, isolated on plain off-white background, small spot illustration, flat risograph print illustration, spot inks of sunflower yellow, sky blue and coral pink with a grass-green accent on off-white uncoated stock, thin black ink linework, slight ink misregistration and fine riso grain, crayon texture inside the flat fills, isometric view, bold simple shapes, playful editorial --ar 1:1 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: กฎ 2 งาน 2 นาที**

```
A small two-minute sand timer next to a checked tick box, isolated on plain off-white background, small spot illustration, flat risograph print illustration, spot inks of sunflower yellow, sky blue and coral pink with a grass-green accent on off-white uncoated stock, thin black ink linework, slight ink misregistration and fine riso grain, crayon texture inside the flat fills, isometric view, bold simple shapes, playful editorial --ar 1:1 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: กฎ 3 2 งานที่ไม่อยากทำ ตอนเช้า**

```
A sunrise over two heavy stones placed at the top of an open notebook page, isolated on plain off-white background, small spot illustration, flat risograph print illustration, spot inks of sunflower yellow, sky blue and coral pink with a grass-green accent on off-white uncoated stock, thin black ink linework, slight ink misregistration and fine riso grain, crayon texture inside the flat fills, isometric view, bold simple shapes, playful editorial --ar 1:1 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Text zone:** ปก: บน 40% หัวใหญ่ 'เลิกขี้เกียจ' > 'ด้วยกฎ 2-2-2' (ทำเลข 2-2-2 ให้ใหญ่และเป็นสีชมพูปะการัง) บรรทัดเล็กไว้มุมขวาล่าง / หน้าใน: บนลงกลาง

**Variation tip:** ใช้ 58.webp เป็น --sref ถ้าโดมิโนไม่ขยายขนาด เติม 'each domino clearly twice the size of the previous one'

**Review log:**

- R1 (นาฬิกาปลุกกระดิ่ง 2 ใบบนเตียง): designer 6.5 / reader 6.9 ตก: ซ้ำกับภาพตื่นนอนทั่วไป ไม่เห็นเลข 2-2-2 หรือการเริ่มขยับ
- R2 (โดมิโนจิ๋วล้มต่อเป็นของใหญ่): designer 8.3 / reader 8.2 ผ่าน

<sub>Designer: AD 8.2 · Social 8.3 | Reader: 24y first jobber 8.4 · 20y student 8.1 · 30y office 8.2</sub>

### 13 ม.ค. · ความสำเร็จไม่ได้มาจากครั้งเดียว

*ภาพเดียว ภาพแชร์ 21:00* · สไตล์: **crayon_diary (night variant)** · คะแนน designer 8.6 / reader 8.6

**คอนเซปต์:** กลางคืน เครื่องบินกระดาษลำใหม่ร่อนออกนอกหน้าต่างไปหาพระจันทร์ ขณะที่ลำก่อนๆ กับกระดาษขยำอยู่บนพื้น เส้นประบอกว่าลำนี้ไปได้ไกลกว่าเดิม = วันนี้ยังไม่ได้ พรุ่งนี้ลองใหม่ ทุกครั้งที่ลองคือก้าวไปข้างหน้า (ภาพเดียวมี 'ก่อน → หลัง' อยู่ในตัว)

**Cover prompt**

```
A small desk by an open window at night; on the floor lie a few crumpled paper balls and two paper planes that nosedived; the newest paper plane glides out through the window toward a crescent moon, a faint dotted crayon trail behind it showing it flew farther than the others; a desk lamp gives a warm pool of light; the scene occupies the top 55% of the frame, the lower 40% is empty navy paper for four short lines of text, hand-drawn illustration in soft colored pencil and pastel crayon on deep navy paper (#1F2A44), pale cream and sage outlines, warm glowing mustard and terracotta accents, visible crayon strokes, soft and quiet night mood --ar 4:5 --style raw --stylize 150 --no text, letters, words, numbers, logo, watermark, signature
```

**Text zone:** ล่าง 40% บนพื้นกรมท่า ตัวหนังสือสีครีม 4 บรรทัด: 'ความสำเร็จ' / 'ไม่ได้มาจากความพยายามครั้งเดียว' / 'วันนี้ยังทำไม่ได้' / 'พรุ่งนี้ค่อยลองใหม่'

**Variation tip:** อยากได้แบบพื้นครีมสำหรับลงเช้า เปลี่ยน suffix เป็น Crayon Diary ปกติ แล้วเปลี่ยนพระจันทร์เป็นพระอาทิตย์ยามเช้า

**Review log:**

- R1: designer 8.6 / reader 8.6 ผ่านรอบแรก reader ทั้ง 3 บอกว่า 'เห็นตัวเองตอนลองแล้วพลาด' อยากแชร์

<sub>Designer: AD 8.5 · Social 8.6 | Reader: 24y first jobber 8.7 · 20y student 8.8 · 30y office 8.4</sub>

### 14 ม.ค. · HOW TO 4 วิธีพัฒนาตัวเองด้านการเงิน

*อัลบั้ม 7 รูป* · สไตล์: **paper_cut_collage** · คะแนน designer 7.9 / reader 7.8

**คอนเซปต์:** เรือกระดาษสีเขียวแบงก์ (ไม่มีลาย) ล่องผ่านคลื่นที่ทำจากแถบกระดาษปฏิทินฉีก ไปถึงเกาะเล็กๆ ปลายเดือนได้โดยไม่จม = 'เงินพอใช้ถึงสิ้นเดือน' เงินเดือนคือเรือ ระบบในสมุดคือสิ่งที่ทำให้ลอยอยู่

**Cover prompt**

```
Top-down paper-cut collage: a small folded paper boat made of plain mint-green paper sails steadily across waves built from torn strips of blank calendar-grid paper, a few round mustard paper coins ride inside the boat, ahead at the right edge a tiny kraft-paper island with one paper palm tree marks the end of the month; layered torn edges cast soft shadows; the sea and boat fill the lower 60% of the frame, the top third is plain cream paper for a headline, layered paper-cut collage, cut and torn construction paper and kraft paper, pieces raised a few millimetres with soft realistic drop shadows, subtle paper-fiber texture, warm palette of terracotta, mustard, sage green, cream and kraft brown, soft daylight from the upper left, handmade and tactile --ar 4:5 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Inner page background (ใช้ซ้ำทุกหน้า)**

```
Top-down cream paper sheet with a thin strip of torn blank calendar-grid paper along the bottom edge and a tiny mint-green paper boat at the bottom-right corner, the rest empty for a heading and body text, layered paper-cut collage, cut and torn construction paper and kraft paper, pieces raised a few millimetres with soft realistic drop shadows, subtle paper-fiber texture, warm palette of terracotta, mustard, sage green, cream and kraft brown, soft daylight from the upper left, handmade and tactile --ar 4:5 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: ข้อ 1 แยก 2 บัญชี**

```
Two paper envelopes, one sealed with washi tape and one open with a few paper coins, isolated on plain cream background, small spot illustration, layered paper-cut collage, cut and torn construction paper and kraft paper, pieces raised a few millimetres with soft realistic drop shadows, subtle paper-fiber texture, warm palette of terracotta, mustard, sage green, cream and kraft brown, soft daylight from the upper left, handmade and tactile --ar 1:1 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: ข้อ 2 ถาม 2 ข้อก่อนจ่าย**

```
A small paper-cut balance scale with a pair of headphones on one side and a tiny paper airplane ticket shape on the other, isolated on plain cream background, small spot illustration, layered paper-cut collage, cut and torn construction paper and kraft paper, pieces raised a few millimetres with soft realistic drop shadows, subtle paper-fiber texture, warm palette of terracotta, mustard, sage green, cream and kraft brown, soft daylight from the upper left, handmade and tactile --ar 1:1 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: ข้อ 4 หลอดเงินฉุกเฉิน**

```
A tall paper tube divided into six segments, the bottom two filled with sage green, isolated on plain cream background, small spot illustration, layered paper-cut collage, cut and torn construction paper and kraft paper, pieces raised a few millimetres with soft realistic drop shadows, subtle paper-fiber texture, warm palette of terracotta, mustard, sage green, cream and kraft brown, soft daylight from the upper left, handmade and tactile --ar 1:1 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Text zone:** ปก: บน 35% ('เตรียมจด' > HOW TO > หัวใหญ่) บรรทัดเล็กไว้บนพื้นครีมเหนือคลื่น / หน้าใน: บนลงกลาง หน้าจด (กรอกเองได้) วาดช่องกรอกใน Canva บนพื้นหลังหน้าใน

**Variation tip:** ถ้า MJ ใส่ลายธนบัตรหรือตัวเลขบนเรือ ใส่ 'plain paper with no print' และคง --no numbers ไว้

**Review log:**

- R1 (กระปุกหมูบนโต๊ะ): designer 6.4 / reader 6.9 ตก: ภาพกระปุกหมูเก่าและซ้ำกับวัน 25
- R2 (เรือกระดาษข้ามคลื่นปฏิทินถึงเกาะปลายเดือน): designer 7.9 / reader 7.8 ผ่าน

<sub>Designer: AD 8.0 · Social 7.8 | Reader: 24y first jobber 7.8 · 20y student 7.6 · 30y office 8.1</sub>

### 15 ม.ค. · จดโน้ตแบบคนเรียนรู้ไว ด้วย Cornell Method

*อัลบั้ม 6 รูป* · สไตล์: **cozy_desk_cover** · คะแนน designer 8.1 / reader 8.1

**คอนเซปต์:** หน้าสมุดกลายเป็นกล่องข้าวเบนโตไม้ 3 ช่อง แบ่งตรงตาม Cornell: ช่องขวากว้างใส่ใบไม้เต็ม (สิ่งที่จด) ช่องซ้ายแคบมีธงกระดาษ 3 อัน (คำถาม) แถบล่างมีข้าวปั้นก้อนเดียว (สรุป) คนเห็นแวบเดียวก็รู้ว่า 'แบ่งหน้าเป็น 3 ช่อง' ต่อซีรีส์ปกสมุดจากวัน 6

**Cover prompt**

```
Framed illustration on the cover: a study desk seen from slightly above, an open notebook whose right-hand page is a wooden bento lunchbox divided exactly like a Cornell page, a narrow left compartment about one third wide holding three small folded paper flags, a wide right compartment heaped with many small green leaves, and a full-width shallow strip compartment along the bottom holding one neat rice ball; chopsticks, a pencil and a cup of tea beside it, morning window light, illustrated notebook-cover mockup: a cream softcover booklet lying flat on a cobalt-blue surface, its cover printed with a gouache and colored-pencil illustration inside a thin pale-sage frame, flat bright colors of leaf green, peach, coral red, butter yellow and sky blue, thin brown linework, a large blank cream title panel across the top 30% of the cover --ar 4:5 --style raw --stylize 150 --no text, letters, words, numbers, logo, watermark, signature
```

**Inner page background (ใช้ซ้ำทุกหน้า)**

```
A straight-on blank notebook page in the same flat colors, faintly divided by thin brown lines into a top title strip, a narrow left column about one third wide, a wide right column and a bottom summary strip, all areas empty and lined lightly for handwriting, thin pale-sage outer frame, illustrated notebook-cover mockup: a cream softcover booklet lying flat on a cobalt-blue surface, its cover printed with a gouache and colored-pencil illustration inside a thin pale-sage frame, flat bright colors of leaf green, peach, coral red, butter yellow and sky blue, thin brown linework, a large blank cream title panel across the top 30% of the cover --ar 4:5 --style raw --stylize 150 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: ขั้นตอน 1-2 / 3-4**

```
A small wooden bento box with three compartments seen from above, isolated on plain cream background, small spot illustration, illustrated notebook-cover mockup: a cream softcover booklet lying flat on a cobalt-blue surface, its cover printed with a gouache and colored-pencil illustration inside a thin pale-sage frame, flat bright colors of leaf green, peach, coral red, butter yellow and sky blue, thin brown linework, a large blank cream title panel across the top 30% of the cover --ar 1:1 --style raw --stylize 150 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: ขั้น 4 ปิดช่องขวาถามตัวเอง**

```
A hand holding a sheet of paper covering the right side of an open notebook, isolated on plain cream background, small spot illustration, illustrated notebook-cover mockup: a cream softcover booklet lying flat on a cobalt-blue surface, its cover printed with a gouache and colored-pencil illustration inside a thin pale-sage frame, flat bright colors of leaf green, peach, coral red, butter yellow and sky blue, thin brown linework, a large blank cream title panel across the top 30% of the cover --ar 1:1 --style raw --stylize 150 --no text, letters, words, numbers, logo, watermark, signature
```

**Text zone:** ปก: ช่องครีมว่างบนปก ('เตรียมจด' > หัวใหญ่ > 'ด้วยเทคนิค Cornell Method') บรรทัดเล็กใต้กรอบ / หน้า 2-3: ใช้ภาพหน้าสมุดแบ่ง 3 ช่อง (mj_inner) ใส่ลายมือตามช่องใน Canva / หน้าขั้นตอน: ภาพเดียวกัน ลดความทึบ 40% แล้ววางข้อความทับ

**Variation tip:** สัดส่วน 30/70 อาจคลาด ถ้าช่องซ้ายกว้างไป เติม 'left compartment much narrower than the right'

**Review log:**

- R1 (หน้าสมุดแบ่ง 3 ช่องเปล่าๆ แบบไดอะแกรม): designer 7.0 / reader 7.3 ตก designer: ถูกต้องแต่ไม่มีเสน่ห์ หยุดนิ้วไม่ได้
- R2 (หน้าสมุดเป็นเบนโต 3 ช่องตามสัดส่วน Cornell): designer 8.1 / reader 8.1 ผ่าน

<sub>Designer: AD 8.2 · Social 8.0 | Reader: 24y first jobber 8.1 · 20y student 8.5 · 30y office 7.8</sub>

### 16 ม.ค. · จริงๆ แล้วทั้งโลกกำลังเชียร์เราอยู่นะ

*อัลบั้ม 6 รูป* · สไตล์: **gouache_storybook** · คะแนน designer 8.3 / reader 8.3

**คอนเซปต์:** เวทีเล็กๆ ตอนกลางคืน สปอตไลต์ส่องเก้าอี้กับสมุดบนเวที ใจเราคิดว่าทุกคนจ้องจับผิด แต่ในที่นั่งมืดคือคนเงาดำที่ชูโคมกระดาษเรืองแสงกับหัวใจกระดาษเปล่าเชียร์อยู่ = Spotlight Effect กลับด้าน: แสงไม่ได้จับผิด แต่มีคนลุ้นให้

**Cover prompt**

```
A small theatre stage at night seen from the back of the audience; a single warm golden spotlight falls on a lone wooden chair with an open notebook on it; in the dark rows of seats, small silhouetted figures seen from behind hold up glowing paper lanterns and blank paper hearts toward the stage, cheering softly; warm gold against dusky indigo; the stage and audience fill the lower 60% of the frame, the top third is calm empty dark indigo for a headline, soft gouache picture-book illustration, matte opaque color masses with gentle dry-brush texture, fine paper grain across the whole image including empty areas, no hard outlines, limited palette of dusty indigo, butter yellow, warm cream and soft coral, one warm light source, quiet and comforting --ar 4:5 --stylize 250 --no text, letters, words, numbers, logo, watermark, signature
```

**Inner page background (ใช้ซ้ำทุกหน้า)**

```
Plain warm cream paper with fine gouache grain, a small glowing paper lantern in the bottom-right corner casting a soft golden halo, the rest empty for a heading and body text, soft gouache picture-book illustration, matte opaque color masses with gentle dry-brush texture, fine paper grain across the whole image including empty areas, no hard outlines, limited palette of dusty indigo, butter yellow, warm cream and soft coral, one warm light source, quiet and comforting --ar 4:5 --stylize 250 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: คนสัมภาษณ์งาน**

```
Two chairs facing each other across a small table with two cups of tea, one interviewer's notebook open with a drawn smiley, isolated on plain cream background, small spot illustration, soft gouache picture-book illustration, matte opaque color masses with gentle dry-brush texture, fine paper grain across the whole image including empty areas, no hard outlines, limited palette of dusty indigo, butter yellow, warm cream and soft coral, one warm light source, quiet and comforting --ar 1:1 --stylize 250 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: ครูตรวจข้อสอบ**

```
A stack of exam papers with a red pen that has drawn a small heart in the margin, isolated on plain cream background, small spot illustration, soft gouache picture-book illustration, matte opaque color masses with gentle dry-brush texture, fine paper grain across the whole image including empty areas, no hard outlines, limited palette of dusty indigo, butter yellow, warm cream and soft coral, one warm light source, quiet and comforting --ar 1:1 --stylize 250 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: ปิดอัลบั้ม ไรเดอร์**

```
A delivery motorbike box with gentle steam rising from a hot meal inside, isolated on plain cream background, small spot illustration, soft gouache picture-book illustration, matte opaque color masses with gentle dry-brush texture, fine paper grain across the whole image including empty areas, no hard outlines, limited palette of dusty indigo, butter yellow, warm cream and soft coral, one warm light source, quiet and comforting --ar 1:1 --stylize 250 --no text, letters, words, numbers, logo, watermark, signature
```

**Text zone:** ปก: บน 35% บนพื้นครามเข้ม ตัวหนังสือครีม/เหลืองเนย ('Mindset ดีๆ ก่อนวันสำคัญ' ป้ายเล็ก > หัวใหญ่ 2 บรรทัด) บรรทัดเล็กล่างไว้บนพื้นเวทีด้านล่างสุด / หน้าใน: บนลงกลาง หลบโคมมุมขวาล่าง

**Variation tip:** ถ้าคนดูดูน่ากลัว เติม 'cute small rounded silhouettes, friendly' หรือ --stylize 350

**Review log:**

- R1 (สปอตไลต์ส่องคนบนเวที ไม่มีใครดู): designer 7.8 / reader 6.6 ตก reader: 'สื่อว่าไม่มีใครสนใจ เศร้า ไม่ใช่เชียร์'
- R2 (ที่นั่งมืดเต็มไปด้วยคนชูโคมเชียร์): designer 8.3 / reader 8.3 ผ่าน

<sub>Designer: AD 8.4 · Social 8.2 | Reader: 24y first jobber 8.5 · 20y student 8.3 · 30y office 8.0</sub>

### 17 ม.ค. · 16 แนวคิดพัฒนาตัวเองเงียบๆ

*อัลบั้ม 6 รูป* · สไตล์: **line_one_accent** · คะแนน designer 8.4 / reader 8.2

**คอนเซปต์:** ภาพตัดขวางดิน: เหนือดินมีต้นอ่อนสีเขียวเสจแค่ 2 ใบ ใต้ดินคือรากที่แผ่กว้างและลึกสวยงาม มีสมุดเล่มเล็กฝังอยู่ในราก = 'โตทีละนิด ไม่บอกใคร' สิ่งที่คนอื่นเห็นน้อย สิ่งที่เราสร้างไว้เยอะ

**Cover prompt**

```
Cross-section of the ground drawn in fine ink: above a gentle ground line at about one third from the top, only one tiny sprout with two leaves, the only colored element, in sage green; below the ground, a huge, beautiful branching root system spreading wide and deep across the lower 65% of the frame, drawn with fine brown line and light hachure, a few pebbles and a small closed notebook nestled among the roots like treasure; the area above the ground line is empty cream for a headline, the accent color is sage green only, minimal fine-liner ink drawing on cream paper (#F6EFE2), confident single-weight dark-brown line, loose sketchy hachure shading, only ONE accent color used on the focal object, everything else line only, generous negative space, calm editorial illustration --ar 4:5 --style raw --stylize 75 --no text, letters, words, numbers, logo, watermark, signature
```

**Inner page background (ใช้ซ้ำทุกหน้า)**

```
Fine-liner cream page with a faint soil line near the bottom and delicate roots fading into the bottom edge, one tiny sage sprout at the bottom-left, the rest empty for a heading and four numbered lines, minimal fine-liner ink drawing on cream paper (#F6EFE2), confident single-weight dark-brown line, loose sketchy hachure shading, only ONE accent color used on the focal object, everything else line only, generous negative space, calm editorial illustration --ar 4:5 --style raw --stylize 75 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: ปิด: โตช้าก็ยังนับว่าโต**

```
A small sage-green sprout in a tiny pot with a pencil mark measuring its height on a wall, isolated on plain cream background, small spot illustration, minimal fine-liner ink drawing on cream paper (#F6EFE2), confident single-weight dark-brown line, loose sketchy hachure shading, only ONE accent color used on the focal object, everything else line only, generous negative space, calm editorial illustration --ar 1:1 --style raw --stylize 75 --no text, letters, words, numbers, logo, watermark, signature
```

**Text zone:** ปก: เหนือเส้นดิน (บน 30%) เลข '16' ใหญ่ซ้าย หัวใหญ่ขวาของเลข บรรทัดเล็ก 'โตทีละนิด ไม่บอกใคร' ป้าย 'เซฟไว้อ่านเช้าวันอาทิตย์' มุมล่างขวาบนดิน / หน้าใน: บน 80%

**Variation tip:** ถ้ารากหนาแน่นจนทับพื้นที่ป้าย เติม 'roots airy with lots of space between branches'

**Review log:**

- R1: designer 8.4 / reader 8.2 ผ่านรอบแรก office 30y: 'เห็นแล้วเข้าใจทันทีว่าโตเงียบๆ'

<sub>Designer: AD 8.6 · Social 8.2 | Reader: 24y first jobber 8.0 · 20y student 8.2 · 30y office 8.5</sub>

### 20 ม.ค. · เป็นคนใจดีที่มีขอบเขต

*ภาพเดียว ภาพแชร์ 21:00* · สไตล์: **crayon_diary** · คะแนน designer 8.1 / reader 8.3

**คอนเซปต์:** สวนเล็กที่มีรั้วไม้เตี้ยกับประตูเปิดอยู่ ข้างในรดน้ำต้นไม้ของตัวเองจนบาน แล้วยื่นดอกไม้ข้ามรั้วให้มือที่เอื้อมเข้ามา = ใจดีได้ แต่มีเส้น 'เข้ามาได้ถึงตรงนี้' รั้วไม่ใช่กำแพง (ตรงกับข้อ 'ขีดเส้นไม่ได้แปลว่าปิดประตู')

**Cover prompt**

```
A tiny flower garden enclosed by a low hand-drawn wooden picket fence with a small gate standing open; inside the fence a watering can is tilted over healthy blooming flowers; one pink flower is being handed over the top of the fence toward an open hand reaching in from the edge of the frame; a little welcome mat in front of the gate; the garden sits in the top 55% of the frame, the lower 40% is empty cream paper for two lines of text, hand-drawn illustration in soft colored pencil and waxy crayon on warm cream paper (#F6EFE2), sketchy dark-brown outlines, visible directional crayon strokes with paper tooth showing through, warm palette of sage green, terracotta, mustard and blush pink, simple rounded shapes, cozy and calm --ar 4:5 --style raw --stylize 150 --no text, letters, words, numbers, logo, watermark, signature
```

**Text zone:** ล่าง 40% กลาง: 'เป็นคนใจดี' / 'ที่มีขอบเขต' ตัวใหญ่ 2 บรรทัด

**Variation tip:** เวอร์ชันกลางคืนสำหรับแชร์ 21:00: ใช้ night suffix (กระดาษกรมท่า) และเติม 'a crescent moon above the garden'

**Review log:**

- R1 (ตัวละครรดน้ำต้นไม้ตัวเองและยื่นดอกไม้ ตาม prompt เดิม): designer 7.0 / reader 7.6 ตก designer: ไม่มีสัญลักษณ์ 'ขอบเขต' ตัวละครแย่งพื้นที่
- R2 (ตัดตัวละครออก ใช้รั้วกับประตูที่เปิดอยู่เป็นตัวเล่า): designer 8.1 / reader 8.3 ผ่าน

<sub>Designer: AD 8.2 · Social 8.0 | Reader: 24y first jobber 8.4 · 20y student 7.9 · 30y office 8.6</sub>

### 21 ม.ค. · การพัฒนาตัวเองวันละ 1%

*อัลบั้ม 8 รูป* · สไตล์: **riso_notebook** · คะแนน designer 8.1 / reader 8.0

**คอนเซปต์:** บันไดที่ทำจากแผ่นกระดาษโน้ตบางๆ แต่ละขั้นสูงกว่าขั้นก่อนนิดเดียว แต่เรียงต่อกันเป็นโค้งพุ่งขึ้นไปหาพระอาทิตย์ ดินสอสีชมพูกำลังปีนขั้นแรก = จดวันละบรรทัด ดีขึ้นวันละ 1% ตอนแรงฮึดหมด ไม่ต้องกระโดด แค่ก้าวขั้นเล็กๆ

**Cover prompt**

```
Isometric staircase built from thin stacked paper slips on a sky-blue surface, each step only a tiny bit higher than the one before, the steps curving gently upward in a rising curve from a single slip in the lower left to a tall tower of slips on the right, a small coral pencil climbing onto the first step, a sunflower-yellow sun rising behind the top step; the stairs fill the lower-right 60% of the frame, the top-left 40% is empty off-white space for a headline, flat risograph print illustration, spot inks of sunflower yellow, sky blue and coral pink with a grass-green accent on off-white uncoated stock, thin black ink linework, slight ink misregistration and fine riso grain, crayon texture inside the flat fills, isometric view, bold simple shapes, playful editorial --ar 4:5 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Inner page background (ใช้ซ้ำทุกหน้า)**

```
A flat off-white notebook page with a thin sky-blue riso border and a tiny rising staircase of paper slips in the bottom-right corner, the rest empty for a heading and body text, flat risograph print illustration, spot inks of sunflower yellow, sky blue and coral pink with a grass-green accent on off-white uncoated stock, thin black ink linework, slight ink misregistration and fine riso grain, crayon texture inside the flat fills, isometric view, bold simple shapes, playful editorial --ar 4:5 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: หน้าจด 1% ของเราวันนี้**

```
A single paper slip with five empty checkbox lines and a small coral pencil, isolated on plain off-white background, small spot illustration, flat risograph print illustration, spot inks of sunflower yellow, sky blue and coral pink with a grass-green accent on off-white uncoated stock, thin black ink linework, slight ink misregistration and fine riso grain, crayon texture inside the flat fills, isometric view, bold simple shapes, playful editorial --ar 1:1 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Text zone:** ปก: ซ้ายบน 40% ('แรงฮึดต้นปีเริ่มหมด!' ป้ายเล็ก > หัวใหญ่ โดยทำ '1%' ใหญ่สีชมพูปะการัง > บรรทัดรอง) / หน้าใน: บนลงกลาง หลบบันไดมุมขวาล่าง

**Variation tip:** ถ้าบันไดไม่โค้งขึ้น เติม 'the steps grow slowly at first, then rise steeply, like a compounding curve'

**Review log:**

- R1 (ก้อนหิมะเล็กกลิ้งลงเขาโตขึ้น): designer 7.4 / reader 7.0 ตก reader: 'หิมะไกลตัวคนไทย และไหลลงเขาดูเหมือนแย่ลง'
- R2 (บันไดกระดาษขั้นละนิดไต่ขึ้นหาพระอาทิตย์): designer 8.1 / reader 8.0 ผ่าน

<sub>Designer: AD 8.0 · Social 8.1 | Reader: 24y first jobber 8.2 · 20y student 8.0 · 30y office 7.9</sub>

### 23 ม.ค. · 5 เทคนิคจดโน้ตที่ทำให้โน้ตสวยขึ้น

*อัลบั้ม 7 รูป* · สไตล์: **cozy_desk_cover** · คะแนน designer 8.0 / reader 7.9

**คอนเซปต์:** สมุดกางมองจากด้านบน หน้าซ้ายขีดเขียนพันกันยุ่งสีเทา หน้าขวาเรื่องเดียวกันแต่เป็นระเบียบ มีแถบหัวข้อ 3 ขนาด ขอบซ้ายมีไอคอน และไฮไลต์ 4 สี ปากกา 4 แท่ง (น้ำเงินเข้ม มัสตาร์ด ส้มอิฐ ฟ้าอ่อน) วางเรียง = before/after ในภาพเดียว ปิดซีรีส์ปกสมุด

**Cover prompt**

```
Framed illustration on the cover: a top-down flat lay of an open notebook on a peach desk; the left page is a tangle of messy grey scribbled lines; the right page shows the same notes made neat, wavy line blocks with no letters, bold heading bars in three sizes, a narrow left margin with tiny doodles of a star, an arrow and a tick, and soft highlights in four colors; four marker pens lined up beside the notebook in navy, mustard, brick orange and light blue; a small plant in the corner, illustrated notebook-cover mockup: a cream softcover booklet lying flat on a cobalt-blue surface, its cover printed with a gouache and colored-pencil illustration inside a thin pale-sage frame, flat bright colors of leaf green, peach, coral red, butter yellow and sky blue, thin brown linework, a large blank cream title panel across the top 30% of the cover --ar 4:5 --style raw --stylize 150 --no text, letters, words, numbers, logo, watermark, signature
```

**Inner page background (ใช้ซ้ำทุกหน้า)**

```
A straight-on blank dot-grid notebook page with a thin pale-sage frame, a narrow left margin line about 2 cm wide, four small color swatches of navy, mustard, brick orange and light blue in the bottom-right corner, the rest empty, illustrated notebook-cover mockup: a cream softcover booklet lying flat on a cobalt-blue surface, its cover printed with a gouache and colored-pencil illustration inside a thin pale-sage frame, flat bright colors of leaf green, peach, coral red, butter yellow and sky blue, thin brown linework, a large blank cream title panel across the top 30% of the cover --ar 4:5 --style raw --stylize 150 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: ข้อ 1 ไล่ขนาดหัวข้อ 3 ระดับ**

```
Three pens lying side by side from a broad chisel marker to a fine pen, isolated on plain cream background, small spot illustration, illustrated notebook-cover mockup: a cream softcover booklet lying flat on a cobalt-blue surface, its cover printed with a gouache and colored-pencil illustration inside a thin pale-sage frame, flat bright colors of leaf green, peach, coral red, butter yellow and sky blue, thin brown linework, a large blank cream title panel across the top 30% of the cover --ar 1:1 --style raw --stylize 150 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: ข้อ 4 เส้นกระดาษ**

```
Three small paper squares showing lined, grid and dot-grid patterns, isolated on plain cream background, small spot illustration, illustrated notebook-cover mockup: a cream softcover booklet lying flat on a cobalt-blue surface, its cover printed with a gouache and colored-pencil illustration inside a thin pale-sage frame, flat bright colors of leaf green, peach, coral red, butter yellow and sky blue, thin brown linework, a large blank cream title panel across the top 30% of the cover --ar 1:1 --style raw --stylize 150 --no text, letters, words, numbers, logo, watermark, signature
```

**Text zone:** ปก: ช่องครีมว่างบนปก ('เตรียมจด' > หัวใหญ่ 2 บรรทัด) บรรทัดเล็กใต้กรอบ / หน้าใน: เนื้อหาฝั่งขวาของเส้นขอบ ไอคอนวางในขอบซ้าย / หน้าคีย์: ทำช่องกรอกใน Canva บนพื้นหลังเดียวกัน

**Variation tip:** ถ้า MJ เขียนตัวหนังสือมั่วบนหน้าสมุด เติม 'abstract wavy lines instead of writing' แล้วใช้ Vary (Region) เก็บจุดที่เหลือ

**Review log:**

- R1: designer 8.0 / reader 7.9 ผ่านรอบแรก student 20y: 'อยากเซฟเพราะเห็นหน้าขวาแล้วอยากได้โน้ตแบบนั้น'

<sub>Designer: AD 7.9 · Social 8.1 | Reader: 24y first jobber 7.7 · 20y student 8.4 · 30y office 7.6</sub>

### 24 ม.ค. · 7 ประโยคเปลี่ยนชีวิต

*อัลบั้ม 5 รูป* · สไตล์: **gouache_storybook** · คะแนน designer 8.4 / reader 8.3

**คอนเซปต์:** โหลแก้วข้างเตียงตอนกลางคืนเต็มไปด้วยกระดาษพับที่เรืองแสงเหมือนหิ่งห้อย 1 แผ่นลอยออกมาคลี่อยู่บนสมุดข้างแก้วนมอุ่น = ประโยคดีๆ ที่เก็บไว้ หยิบมาใช้วันที่ใจล้า ตรงกับ 'เซฟไว้อ่านวันที่ใจล้า' และ 'คัดประโยคลงสมุด'

**Cover prompt**

```
A bedside table at night beside a rainy window; a glass mason jar filled with small folded paper slips that glow softly like fireflies; one slip has floated out and lies unfolded on top of an open notebook next to a warm mug, under a low lamp with a soft golden glow; raindrops on the dark indigo window; the table and jar sit in the lower 60% of the frame, the top third is calm empty dusky indigo for a big number and headline, soft gouache picture-book illustration, matte opaque color masses with gentle dry-brush texture, fine paper grain across the whole image including empty areas, no hard outlines, limited palette of dusty indigo, butter yellow, warm cream and soft coral, one warm light source, quiet and comforting --ar 4:5 --stylize 250 --no text, letters, words, numbers, logo, watermark, signature
```

**Inner page background (ใช้ซ้ำทุกหน้า)**

```
Plain warm cream paper with fine gouache grain, a single small glowing folded paper slip in the bottom-left corner, the rest empty for three numbered sentences in large text, soft gouache picture-book illustration, matte opaque color masses with gentle dry-brush texture, fine paper grain across the whole image including empty areas, no hard outlines, limited palette of dusty indigo, butter yellow, warm cream and soft coral, one warm light source, quiet and comforting --ar 4:5 --stylize 250 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: ปิด: คัดประโยคลงสมุด**

```
An open notebook with a small unfolded glowing paper slip tucked into the page and a pencil, isolated on plain cream background, small spot illustration, soft gouache picture-book illustration, matte opaque color masses with gentle dry-brush texture, fine paper grain across the whole image including empty areas, no hard outlines, limited palette of dusty indigo, butter yellow, warm cream and soft coral, one warm light source, quiet and comforting --ar 1:1 --stylize 250 --no text, letters, words, numbers, logo, watermark, signature
```

**Text zone:** ปก: บน 35% บนพื้นคราม เลข '7' ใหญ่มาก สีเหลืองเนย ตามด้วย '"ประโยคเปลี่ยนชีวิต"' และ 'เซฟไว้อ่านวันที่ใจล้า' / หน้าใน 2-4: ประโยคตัวใหญ่กลางหน้า

**Variation tip:** อยากได้แสงอุ่นขึ้น เติม 'warm amber glow inside the jar' หรือลอง --stylize 400

**Review log:**

- R1: designer 8.3 / reader 8.3 ผ่านรอบแรก social designer: 'ปกกลางคืนสีครามเด่นในฟีดที่เต็มไปด้วยภาพสว่าง'

<sub>Designer: AD 8.3 · Social 8.4 | Reader: 24y first jobber 8.2 · 20y student 8.6 · 30y office 8.1</sub>

### 25 ม.ค. · 11 วิธีลงทุนในตัวเอง (3 กระปุก)

*อัลบั้ม 5 รูป* · สไตล์: **paper_cut_collage** · คะแนน designer 8.2 / reader 8.2

**คอนเซปต์:** กระปุกแก้ว 3 ใบที่ตัดจากกระดาษ: ใบแรกใส่นาฬิกาจิ๋วกับทรายนาฬิกาทราย (เวลา) ใบกลางมีเปลวเทียนนิ่งๆ ดวงเดียว (สมาธิ) ใบขวาใส่เหรียญมีต้นอ่อนงอกออกมา (เงินออม) = 'ลงทุนในตัวเอง' คือการหยอดลง 3 กระปุก ไม่ใช่ซื้อหุ้น (ตรงกฎแบรนด์ ไม่แตะการลงทุนรายตัว)

**Cover prompt**

```
Three glass jars made of layered cut paper standing side by side on a kraft-paper shelf: the left jar filled with tiny paper clocks and flowing sand like an hourglass, the middle jar holding a single calm candle flame with soft concentric circles around it, the right jar filled with round mustard paper coins with a small sage-green sprout growing out of the top; each jar has a blank cream paper label; the jars sit in the lower 55% of the frame, the top 40% is plain cream paper for a headline, layered paper-cut collage, cut and torn construction paper and kraft paper, pieces raised a few millimetres with soft realistic drop shadows, subtle paper-fiber texture, warm palette of terracotta, mustard, sage green, cream and kraft brown, soft daylight from the upper left, handmade and tactile --ar 4:5 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Inner page background (ใช้ซ้ำทุกหน้า)**

```
Top-down cream paper sheet with a single small paper-cut glass jar in the bottom-right corner, the rest empty for a heading and four numbered items, layered paper-cut collage, cut and torn construction paper and kraft paper, pieces raised a few millimetres with soft realistic drop shadows, subtle paper-fiber texture, warm palette of terracotta, mustard, sage green, cream and kraft brown, soft daylight from the upper left, handmade and tactile --ar 4:5 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: กระปุกที่ 1 เวลา**

```
A paper-cut glass jar filled with tiny paper clocks and flowing sand, isolated on plain cream background, small spot illustration, layered paper-cut collage, cut and torn construction paper and kraft paper, pieces raised a few millimetres with soft realistic drop shadows, subtle paper-fiber texture, warm palette of terracotta, mustard, sage green, cream and kraft brown, soft daylight from the upper left, handmade and tactile --ar 1:1 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: กระปุกที่ 2 สมาธิ**

```
A paper-cut glass jar holding one calm candle flame with soft concentric circles, isolated on plain cream background, small spot illustration, layered paper-cut collage, cut and torn construction paper and kraft paper, pieces raised a few millimetres with soft realistic drop shadows, subtle paper-fiber texture, warm palette of terracotta, mustard, sage green, cream and kraft brown, soft daylight from the upper left, handmade and tactile --ar 1:1 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: กระปุกที่ 3 เงินออม**

```
A paper-cut glass jar of mustard paper coins with a sage sprout growing from the top, isolated on plain cream background, small spot illustration, layered paper-cut collage, cut and torn construction paper and kraft paper, pieces raised a few millimetres with soft realistic drop shadows, subtle paper-fiber texture, warm palette of terracotta, mustard, sage green, cream and kraft brown, soft daylight from the upper left, handmade and tactile --ar 1:1 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Text zone:** ปก: บน 40% ('เตรียมจด' > หัวใหญ่ > 'แบ่ง 3 กระปุก เวลา · สมาธิ · เงินออม') ใส่คำว่า เวลา / สมาธิ / เงินออม บนป้ายครีมเปล่าของแต่ละกระปุกใน Canva / หน้าใน: วาง spot กระปุกของหน้านั้นที่มุมขวาบน ข้อความซ้าย

**Variation tip:** ใช้ภาพปกที่ผ่านแล้วเป็น --sref ตอนเจน spot ทั้ง 3 ใบ กระปุกจะได้หน้าตาเดียวกัน

**Review log:**

- R1: designer 8.2 / reader 8.2 ผ่านรอบแรก ปรับเล็กน้อย: เปลี่ยนหลอดไฟเป็นเปลวเทียน เพราะหลอดไฟสื่อ 'ไอเดีย' มากกว่า 'สมาธิ'

<sub>Designer: AD 8.1 · Social 8.3 | Reader: 24y first jobber 8.3 · 20y student 7.9 · 30y office 8.4</sub>

### 27 ม.ค. · แจกสูตรเก็บเงิน 50-30-20

*อัลบั้ม 4 รูป* · สไตล์: **paper_cut_collage** · คะแนน designer 8.6 / reader 8.7

**คอนเซปต์:** ปิ่นโต 3 ชั้นที่ทำจากกระดาษ ชั้นล่างสูงสุดสีส้มอิฐ (ของจำเป็น 50%) ชั้นกลางสีมัสตาร์ด (ใช้ตามใจ 30%) ชั้นบนเตี้ยสุดสีเสจ ฝาเปิดเห็นเหรียญ (เก็บออม 20%) = เงินเดือนก้อนเดียวแบ่งใส่ 3 ชั้น คนไทยเห็นแล้วเข้าใจทันที

**Cover prompt**

```
A Thai three-tier tiffin food carrier built from layered paper-cut collage, the three tiers clearly different in height: a tall terracotta bottom tier, a medium mustard middle tier and a short sage-green top tier whose lid is lifted slightly to reveal round paper coins inside; a paper handle arching over the top; soft drop shadows on a cream background; the carrier stands in the lower-right 60% of the frame, the top-left 45% is plain empty cream paper for a headline, layered paper-cut collage, cut and torn construction paper and kraft paper, pieces raised a few millimetres with soft realistic drop shadows, subtle paper-fiber texture, warm palette of terracotta, mustard, sage green, cream and kraft brown, soft daylight from the upper left, handmade and tactile --ar 4:5 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Inner page background (ใช้ซ้ำทุกหน้า)**

```
Top-down cream paper sheet with a tiny paper-cut three-tier tiffin carrier in the bottom-right corner and a thin torn kraft strip along the top edge, the rest empty for a table, layered paper-cut collage, cut and torn construction paper and kraft paper, pieces raised a few millimetres with soft realistic drop shadows, subtle paper-fiber texture, warm palette of terracotta, mustard, sage green, cream and kraft brown, soft daylight from the upper left, handmade and tactile --ar 4:5 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: หน้ารายสัปดาห์/รายวัน**

```
Two small paper-cut tiffin carriers, one regular and one tiny, side by side, isolated on plain cream background, small spot illustration, layered paper-cut collage, cut and torn construction paper and kraft paper, pieces raised a few millimetres with soft realistic drop shadows, subtle paper-fiber texture, warm palette of terracotta, mustard, sage green, cream and kraft brown, soft daylight from the upper left, handmade and tactile --ar 1:1 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Text zone:** ปก: ซ้ายบน 45% ('เงินเดือนออก แป๊บเดียวหมด!' ป้ายเล็ก > หัวใหญ่ โดยทำ '50-30-20' ใหญ่สุด > บรรทัดรอง) ป้าย 'มีตาราง + ช่องกรอก' ซ้ายล่าง ใส่ 50% / 30% / 20% ข้างชั้นปิ่นโตใน Canva / หน้าตาราง: วาดตารางใน Canva บนพื้นหลังหน้าใน

**Variation tip:** ถ้าชั้นปิ่นโตสูงเท่ากัน เติม 'bottom tier twice as tall as the top tier'

**Review log:**

- R1 (ธนบัตรถูกกรรไกรตัดเป็น 3 แถบ): designer 7.6 / reader 7.0 ตก reader: 'ตัดเงินดูเหมือนเงินหาย' และ MJ มักวาดลายธนบัตรจริง
- R2 (ปิ่นโต 3 ชั้นสูงต่างกันตามสัดส่วน): designer 8.6 / reader 8.7 ผ่าน

<sub>Designer: AD 8.6 · Social 8.5 | Reader: 24y first jobber 8.8 · 20y student 8.6 · 30y office 8.7</sub>

### 29 ม.ค. · คบคนพลังดี

*ภาพเดียว ภาพแชร์ 21:00* · สไตล์: **crayon_diary (night variant)** · คะแนน designer 8.3 / reader 8.3

**คอนเซปต์:** เทียนหลายเล่มตั้งกันอบอุ่นบนถาด เทียนเล่มเล็กตรงกลางเอนเข้าหา แล้วติดไฟจากเปลวของเพื่อนข้างๆ ส่วนเทียน 2 เล่มที่มุมไกลดับควันลอยอยู่ห่างออกไป = เลือกคนที่จุดไฟให้เรา คนพลังดีทำให้เราสว่างขึ้นโดยไม่ต้องพูด

**Cover prompt**

```
A cozy cluster of small candles of different shapes on a round wooden tray; in the middle a short candle leans in as the flames of two neighbouring candles touch its wick and it catches light, a warm glowing halo around the group; at a distance in the far corner two candles are snuffed out with thin wisps of smoke, set apart; the candles occupy the top 55% of the frame, the lower 40% is empty navy paper for three short lines of text, hand-drawn illustration in soft colored pencil and pastel crayon on deep navy paper (#1F2A44), pale cream and sage outlines, warm glowing mustard and terracotta accents, visible crayon strokes, soft and quiet night mood --ar 4:5 --style raw --stylize 150 --no text, letters, words, numbers, logo, watermark, signature
```

**Text zone:** ล่าง 40% บนพื้นกรมท่า ตัวหนังสือครีม: 'คบคนพลังดี' ใหญ่ / 'เลือกคน' / 'เลือกพลังงาน'

**Variation tip:** ถ้าเทียนดับดูหม่นเกินไปสำหรับภาพแชร์ ตัดท่อนหลัง ('at a distance...') ออก ภาพยังสื่อได้ด้วยการจุดไฟต่อกัน

**Review log:**

- R1 (ต้นไม้ 2 กระถาง หันหาแดดกับอยู่ในเงา): designer 7.5 / reader 6.8 ตก reader: 'ดูเป็นโพสต์ปลูกต้นไม้ ไม่เกี่ยวกับคน'
- R2 (เทียนจุดไฟต่อกัน): designer 8.3 / reader 8.3 ผ่าน

<sub>Designer: AD 8.2 · Social 8.4 | Reader: 24y first jobber 8.3 · 20y student 8.0 · 30y office 8.5</sub>

### 30 ม.ค. · จัดเงินตามช่วงอายุ

*อัลบั้ม 6 รูป* · สไตล์: **paper_cut_collage** · คะแนน designer 8.0 / reader 8.0

**คอนเซปต์:** กระถางดินเผา 4 ใบเรียงไต่ระดับจากซ้ายไปขวา ต้นกล้า > ต้นอ่อน > ต้นไม้เล็ก > ต้นไม้ออกผลเป็นเหรียญทอง ดินในกระถางทำจากเหรียญกระดาษ = 4 ช่วงชีวิต เงินโตไปพร้อมเรา เริ่มช่วงไหนก็ได้ ไม่มีภาพหุ้นหรือกราฟลงทุน

**Cover prompt**

```
Four terracotta paper-cut flower pots in a rising row from left to right on a cream paper shelf, each plant bigger than the last: a tiny seedling, a young sapling, a leafy little tree, and a small tree bearing round golden coin-shaped fruit; the soil in each pot is made of small paper coins; soft drop shadows, layered leaves; the pots fill the lower 50% of the frame, the top 40% is plain cream paper for a headline, layered paper-cut collage, cut and torn construction paper and kraft paper, pieces raised a few millimetres with soft realistic drop shadows, subtle paper-fiber texture, warm palette of terracotta, mustard, sage green, cream and kraft brown, soft daylight from the upper left, handmade and tactile --ar 4:5 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Inner page background (ใช้ซ้ำทุกหน้า)**

```
Top-down cream paper sheet with a large flat paper-cut circle divided into three equal wedges in cream, sage and mustard, centered in the upper half, the wedges blank, the lower half of the page empty for text, layered paper-cut collage, cut and torn construction paper and kraft paper, pieces raised a few millimetres with soft realistic drop shadows, subtle paper-fiber texture, warm palette of terracotta, mustard, sage green, cream and kraft brown, soft daylight from the upper left, handmade and tactile --ar 4:5 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: ช่วงที่ 1-4 (กระถางของแต่ละช่วง)**

```
A single terracotta paper-cut pot with a plant at one growth stage, from seedling to small coin-fruit tree, isolated on plain cream background, small spot illustration, layered paper-cut collage, cut and torn construction paper and kraft paper, pieces raised a few millimetres with soft realistic drop shadows, subtle paper-fiber texture, warm palette of terracotta, mustard, sage green, cream and kraft brown, soft daylight from the upper left, handmade and tactile --ar 1:1 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Spot: ปิด: วาดวงของเราเอง**

```
A pencil drawing a circle divided into three parts on cream paper, one part shaded with sage crayon and a small star beside it, isolated on plain cream background, small spot illustration, layered paper-cut collage, cut and torn construction paper and kraft paper, pieces raised a few millimetres with soft realistic drop shadows, subtle paper-fiber texture, warm palette of terracotta, mustard, sage green, cream and kraft brown, soft daylight from the upper left, handmade and tactile --ar 1:1 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Text zone:** ปก: บน 40% ('เตรียมจด' > หัวใหญ่ > บรรทัดรอง) หมายเหตุตัวเล็กไว้มุมล่างบนชั้นวาง / หน้าใน: วงกลมบน ใส่ข้อความในแต่ละช่องและดาวใน Canva หัวข้อกับคำอธิบายครึ่งล่าง วาง spot กระถางของช่วงนั้นมุมขวาล่าง

**Variation tip:** เจน spot ทีละช่วงโดยเปลี่ยนคำ 'seedling / young sapling / leafy little tree / small tree with coin fruit' ใช้ภาพปกเป็น --sref ให้กระถางเหมือนกัน

**Review log:**

- R1 (วงปีต้นไม้ตัดขวาง 4 วง): designer 7.9 / reader 6.9 ตก student 20y: 'วงปีไม้ดูออกยาก'
- R2 (กระถาง 4 ใบไต่ระดับ ดินเป็นเหรียญ): designer 8.0 / reader 8.0 ผ่าน

<sub>Designer: AD 8.1 · Social 7.9 | Reader: 24y first jobber 8.0 · 20y student 7.6 · 30y office 8.3</sub>

### 31 ม.ค. · นาฬิกาชีวิต

*ภาพเดียว วงกลม 12 ช่อง (ภาพให้เซฟ)* · สไตล์: **riso_notebook** · คะแนน designer 8.0 / reader 8.0

**คอนเซปต์:** หน้าปัดนาฬิกากลมทำจากหน้าสมุด ครึ่งบนเป็นกลางคืนสีน้ำเงินมีพระจันทร์ (ช่อง 19-05) ครึ่งล่างเป็นกลางวันสีเหลืองมีพระอาทิตย์ ฝั่งขวาแสงเช้า ฝั่งซ้ายแสงเย็น ดินสอสีชมพูเป็นเข็ม = วันหนึ่งคือวงกลมที่เราวางเองได้ ตรงกับลำดับช่องที่ 23-01 อยู่บนสุด

**Cover prompt**

```
A big round clock dial made from a notebook page seen flat from above, centered; the dial has no numerals and is divided into twelve equal wedges by thin black lines, each wedge empty; the upper part of the dial is washed in deep night blue with a small crescent moon and a few tiny stars near the rim, the lower part is sunflower yellow with a small sun near the bottom rim, a soft coral sunrise glow on the right edge and a sky-blue sunset glow on the left; a single coral pencil lies across the center as the clock hand pointing up, a small closed notebook drawn in the center; the dial fills the lower 75% of the frame, the top 20% is empty off-white for a title, flat risograph print illustration, spot inks of sunflower yellow, sky blue and coral pink with a grass-green accent on off-white uncoated stock, thin black ink linework, slight ink misregistration and fine riso grain, crayon texture inside the flat fills, isometric view, bold simple shapes, playful editorial --ar 4:5 --style raw --stylize 200 --no text, letters, words, numbers, logo, watermark, signature
```

**Text zone:** บน 20%: 'นาฬิกาชีวิต' + บรรทัดเล็ก / ใน 12 ช่อง: เวลา + สิ่งที่ทำ เรียงตามเข็มนาฬิกาเริ่ม 23-01 บนสุด ไอคอนดินสอเล็กข้าง 07-09, 11-13, 21-23 / มุมล่างขวา: 'เซฟไว้ แล้ววาดวงของเราในสมุด'

**Variation tip:** ถ้าเส้นแบ่งไม่ครบ 12 ช่องเท่ากัน ใช้ภาพแค่หน้าปัดสีกลางวัน/กลางคืน แล้ววาดเส้นแบ่ง 12 ช่องใน Canva ทับ (หมุน 30 องศาต่อเส้น)

**Review log:**

- R1 (วงล้อพาสเทล 12 สี ไอคอน 12 อันเรียงตามลำดับ ตาม prompt เดิม): designer 6.9 / reader 7.4 ตก designer: MJ เรียงไอคอนตามลำดับไม่ได้ และภาพรกจนใส่ป้ายไม่ได้
- R2 (หน้าปัดแบ่งกลางวัน/กลางคืนด้วยสี 2 สีแบบ 58.webp ช่องว่างเปล่า): designer 8.0 / reader 8.0 ผ่าน

<sub>Designer: AD 8.0 · Social 7.9 | Reader: 24y first jobber 7.8 · 20y student 8.1 · 30y office 8.2</sub>

## Credits

- threerocks/hand-drawn-styles (MIT): style 'identity locks' written explicitly into prompts, naming failure modes with NOT, putting a hex value on paper colour so the model doesn't darken it (#14), limited palettes, paper grain across empty areas, the paper-folk (#13) depth recipe (raised layers + soft drop shadows + upper-left light) adapted for Paper-Cut Collage, and their note that MJ-v7 paper texture comes from describing the medium, not a filter.
- alchaincyf/huashu-design (MIT): 'cover = one hook + one main visual', change composition between neighbouring slides, check the cover at 1/3 feed width (our thumbnail test in the reader panel).
- mromidev/claude-animated-shorts: 'props carry the idea', illustrate the sentence literally with one object.
- EGSECDA/vocaloid-style-mv-pipeline: 'find the turn', so emotional singles show a before → after state inside one image (13, 20, 29).
- eccentricnode/rough-remotion: rough.js 'hachure' vocabulary for the Minimal Line style.
- anthropics/skills canvas-design: name each look as a small movement with its own philosophy (the style system).
