# Build jan-calendar.html from cal-template.html + data files.
# Old version (string-replace on the v1 template) kept in build_liked.v1.py / cal-template.v1.html.
import os, json, glob, re, subprocess, shutil
os.chdir(os.path.dirname(os.path.abspath(__file__)))

import sys
MONTH = sys.argv[1] if len(sys.argv) > 1 else '2027-01'
JAN = MONTH == '2027-01'
import calendar
SRC = '.' if JAN else 'dec' if MONTH == '2026-12' else os.path.join('months', MONTH)
ALL_MONTHS = ['2026-12'] + ['2027-%02d' % m for m in range(1, 13)]
PAGES = {m: ('/plan/' if m == '2027-01' else '/plan/%s/' % m) for m in ALL_MONTHS}
def _has_posts(m):
    if m == '2027-01': return True
    d = 'dec' if m == '2026-12' else os.path.join('months', m)
    return bool(glob.glob(os.path.join(d, 'extras-pending-*.json')))
HASM = [m for m in ALL_MONTHS if _has_posts(m)]
THEMES = {'2027-01': 'ธีมเดือน: 30 วันรีเซ็ตชีวิต 2027', '2026-12': 'ธีมเดือน: ปิดปีอย่างใจดีกับตัวเอง'}
MSH_ = ["ม.ค.","ก.พ.","มี.ค.","เม.ย.","พ.ค.","มิ.ย.","ก.ค.","ส.ค.","ก.ย.","ต.ค.","พ.ย.","ธ.ค."]
MFULL_ = ["มกราคม","กุมภาพันธ์","มีนาคม","เมษายน","พฤษภาคม","มิถุนายน","กรกฎาคม","สิงหาคม","กันยายน","ตุลาคม","พฤศจิกายน","ธันวาคม"]
YEAR_, MIDX_ = int(MONTH[:4]), int(MONTH[5:]) - 1
NDAYS = calendar.monthrange(YEAR_, MIDX_ + 1)[1]
EX = json.load(open('extras.json')) if JAN else {}
def mj_blocks(path):
    # prompts from an mj-*.md file: inside ``` blocks, a line "[label]" starts a prompt; the lines under it are the prompt
    out = []
    if not os.path.exists(path): return out
    txt = open(path).read()
    for blk in re.findall(r'```(?:\w*)\n(.*?)```', txt, re.S):
        cur = None
        for line in blk.split('\n'):
            m = re.match(r'^\s*\[(.+)\]\s*$', line)
            if m:
                cur = {'label': m.group(1).strip(), 'text': '', 'note': False, 'style': False}; out.append(cur)
            elif line.strip() and cur is not None:
                cur['text'] = (cur['text'] + '\n' + line.strip()).strip()
        if cur is None:  # a block without [labels]: one prompt per paragraph
            for i, para in enumerate([x.strip() for x in re.split(r'\n\s*\n', blk) if x.strip()]):
                out.append({'label': 'รูป %d' % (len(out) + 1), 'text': para, 'note': False, 'style': False})
    return [x for x in out if x['text']]
MJB = {}  # extras file name -> MJ prompt blocks from its own mj-<name>.md
SRCOF = {}  # id(post) -> extras file name it came from
for f in sorted(glob.glob(os.path.join(SRC, 'extras-pending-*.json'))):
    name = os.path.basename(f)[len('extras-pending-'):-5]
    mjf = os.path.join(SRC, 'mj-' + name + '.md')
    blocks = mj_blocks(mjf) if (not JAN or os.path.exists(mjf)) else []
    if blocks: MJB[name] = blocks
    for k, v in json.load(open(f)).items():
        for x in v: SRCOF[id(x)] = name
        EX.setdefault(k, []).extend(v)
WO = json.load(open('why-override.json')) if JAN else {}
VT = json.load(open('video-titles.json')) if JAN and os.path.exists('video-titles.json') else {}
TITLES0 = {"1": "ชาเลนจ์ชีวิตดีขึ้นใน 30 วัน", "2": "8 สิ่ง ที่จะเปลี่ยนชีวิตคุณ ภายใน 1 ปี", "3": "Just make it exist first / แค่ทำให้มันเกิดขึ้นก่อน แล้วค่อยทำให้ดีขึ้นทีหลัง", "4": "9 กฎในการพัฒนาตัวเอง / เปลี่ยนเป็นเวอร์ชันที่ดีกว่าเดิมในปีใหม่", "6": "HOW TO จดโน้ตแบบมี \"คุณภาพ\"", "10": "Reset life / พักยังไงให้ยิ่ง Productive", "12": "เลิกขี้เกียจ ด้วยกฎ 2-2-2", "13": "ความสำเร็จ ไม่ได้มาจากความพยายามครั้งเดียว / วันนี้ยังทำไม่ได้ พรุ่งนี้ค่อยลองใหม่", "14": "HOW TO 4 วิธี พัฒนาตัวเองด้านการเงิน", "15": "วิธีจดโน้ตแบบ \"คนเรียนรู้ไว\" ด้วยเทคนิค Cornell Method", "17": "16 แนวคิด \"พัฒนาตัวเองเงียบๆ\"", "20": "เป็นคนใจดี / ที่มีขอบเขต", "21": "การพัฒนาตัวเองวันละ 1%", "23": "5 เทคนิคจดโน้ต ที่ทำให้โน้ตสวยขึ้น", "24": "7 \"ประโยคเปลี่ยนชีวิต\"", "25": "11 วิธีลงทุนในตัวเอง", "27": "แจกสูตรเก็บเงิน 50-30-20", "29": "คบคนพลังดี / เลือกคน เลือกพลังงาน", "30": "จัดเงินตามช่วงอายุ", "31": "นาฬิกาชีวิต"}

TITLES = TITLES0 if JAN else {}
def clean(s):
    return re.sub(r'\s*\(?(โพสต์เสริม\s*)?ไม่นับในสัดส่วน\)?', '', s).replace('()', '').strip()

# ---- slide text parsing (image_text) -------------------------------------
KEY_RE = re.compile(r'^([^\s:：]{1,16})\s*[:：]\s*(.+)$')
def size_of(key):
    if not key: return 'n'
    if 'ใหญ่' in key or key in ('หัวข้อ',): return 'b'
    if any(w in key for w in ('เล็ก', 'ที่มา', 'ป้าย', 'ตัวอย่าง', 'เนื้อหา')): return 's'
    return 'n'
def parse_line(l):
    l = l.strip()
    m = KEY_RE.match(l)
    if m and not re.search(r'https?$', m.group(1)):
        return [m.group(1), m.group(2).strip(), size_of(m.group(1))]
    return ['', l, 'n']
def parse_slides(text):
    """Each line 'N) label' starts a new image; lines before the first one are a production note."""
    slides, pre = [], []
    for l in text.split('\n'):
        if not l.strip(): continue
        m = re.match(r'^\s*(\d+)\)\s*(.*)$', l)
        if m:
            lb = re.sub(r'\s*\(.*\)\s*$', '', m.group(2).strip())
            slides.append({'label': '' if lb == 'ภาพเดียว' else lb, 'lines': []})
        elif slides:
            slides[-1]['lines'].append(parse_line(l))
        else:
            pre.append(l.strip())
    if not slides:
        return [{'label': '', 'lines': [parse_line(l) for l in pre]}], ''
    return slides, ' '.join(pre)

# ---- prompt splitting -----------------------------------------------------
LBL_RE = re.compile(r"^([A-Z0-9][A-Za-z0-9 ()/,\-'.]*?)\s*:\s*(.*)$", re.S)
def thai_label(lbl):
    u = lbl.upper()
    rng = re.search(r'(?:SLIDES?|IMAGES?)\s+([\d][\d,\- AND]*)', u)
    suf = (' (รูป ' + re.sub(r'\s+AND\s+', ', ', rng.group(1)).strip(' ,') + ')') if rng else ''
    m = re.match(r'^SLIDE\s+(\d+)\b(.*)$', u)
    if u.startswith('STYLE'): return 'สไตล์ (ใช้กับทุกภาพ)'
    if u.startswith('CANVA'): return 'โน้ตสำหรับ Canva'
    if 'DARK' in u: return 'เวอร์ชันพื้นเข้ม'
    if 'TRACKER' in u: return 'ตารางติ๊ก'
    if 'CLOSING' in u: return 'รูปปิดท้าย' + suf
    if 'COVER' in u: return 'ภาพปก'
    if 'MAIN' in u: return 'ภาพหลัก'
    if m: return 'รูป ' + m.group(1)
    if u.startswith('ALT'): return 'ฉากสำรอง'
    if 'SAMPLE' in u: return 'หน้าตัวอย่าง' + suf
    if 'WEEKLY' in u or 'DAILY' in u: return 'หน้าตารางวางแผน' + suf
    if any(w in u for w in ('ITEM', 'CATEGORY', 'BACKGROUND', 'LAYOUT', 'INNER', 'SECTION', 'TIP')): return 'พื้นหลังรูปด้านใน' + suf
    return lbl

def split_prompts(p):
    out = []
    for para in re.split(r'\n\s*\n', (p or '').strip()):
        para = para.strip()
        if not para: continue
        m = LBL_RE.match(para)
        if m and len(m.group(1)) <= 48:
            lbl = m.group(1).strip()
            out.append({'label': thai_label(lbl), 'text': m.group(2).strip(),
                        'note': lbl.upper().startswith('CANVA'), 'style': lbl.upper().startswith('STYLE')})
        elif out and not out[-1]['note']:
            out[-1]['text'] += '\n\n' + para
        else:
            out.append({'label': 'Prompt', 'text': para, 'note': False, 'style': False})
    return out

def emo_prompt(p):
    # emotional single image: first line "Palette Mx | L2 | font" is a note, the rest is one Midjourney prompt
    lines = [l for l in (p or '').strip().split('\n')]
    if lines and lines[0].startswith('Palette '):
        body = '\n'.join(l for l in lines[1:] if l.strip())
        mj = body.split('\n')[0].strip()
        rest = '\n'.join(body.split('\n')[1:]).strip()
        out = [{'label': 'ภาพหลัก (' + lines[0].strip() + ')', 'text': mj, 'note': False, 'style': False}]
        if rest: out.append({'label': 'โน้ตวางคำ', 'text': rest, 'note': True, 'style': False})
        return out
    return split_prompts(p)
def mark_notes(ps):
    # text-placement notes are for Claude, not Midjourney: never show them as a copyable prompt
    for b in ps or []:
        if str(b.get('text', '')).lstrip().startswith('Text step'):
            b['note'] = True; b['style'] = False; b['label'] = 'โน้ตวางคำ'
    # notes are for Claude only: keep them in the source files, never on the page
    return [b for b in (ps or []) if not b.get('note')]

# ---- media published with the page ---------------------------------------
FILES = {}  # published path -> source path (relative to this folder)
VIDEOS = {"9": "v01.mp4", "18": "v02.mp4", "22": "v03.mp4", "28": "v05.mp4"} if JAN else {"7": "../v04.mp4", "2": "../v06.mp4", "4": "../v07.mp4"} if MONTH == "2026-12" else {}
POSTERS = {}
for d, name in VIDEOS.items():
    src = os.path.join('webvid', name)
    if os.path.exists(src): FILES[name] = src
    stem = os.path.splitext(os.path.basename(name))[0]
    if not JAN:
        POSTERS[d] = '../posters/' + stem + '.jpg'; continue
    poster = os.path.join('posters', stem + '.jpg')
    if not os.path.exists(poster) and os.path.exists(src) and shutil.which('ffmpeg'):
        os.makedirs('posters', exist_ok=True)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', '4', '-i', src, '-frames:v', '1',
                        '-vf', 'scale=540:-2', '-q:v', '4', poster], check=False)
    if os.path.exists(poster):
        POSTERS[d] = poster; FILES[poster] = poster

# clip cover for download: post-images/<month>/dayNN-cover.jpg (made from clips/<date>-*/cover-final.png)
CLIPCOVERS = {}
if not JAN:
    for d in VIDEOS:
        cf = os.path.join('post-images', MONTH, 'day%02d-cover.jpg' % int(d))
        src = glob.glob(os.path.join('clips', '%s-%02d-*' % (MONTH, int(d)), 'cover-final.png'))
        if src and (not os.path.exists(cf) or os.path.getmtime(src[0]) > os.path.getmtime(cf)):
            from PIL import Image as _PI
            _PI.open(src[0]).convert('RGB').save(cf, quality=92)
        if os.path.exists(cf):
            CLIPCOVERS[d] = cf; FILES[cf] = cf
IMAGES = {}
# dayNN-K.png belongs to the day's primary post, dayNNb-K.png to its extra post "<d>b"
IMG_RE = re.compile(r'^day(\d{2})([b-z]?)-(\d+)\.(png|jpe?g|webp)$', re.I)
for path in glob.glob('post-images/final/*' if JAN else os.path.join('post-images', MONTH, '*')):
    m = IMG_RE.match(os.path.basename(path))
    if not m: continue
    IMAGES.setdefault(str(int(m.group(1))) + m.group(2).lower(), []).append((int(m.group(3)), path))
for k in IMAGES:
    IMAGES[k] = [p for _, p in sorted(IMAGES[k])]
    for p in IMAGES[k]: FILES[p] = p

def ptype(x):
    return "clip" if "วิดีโอ" in x["format"] else ("car" if "อัลบั้ม" in x["format"] else "img")
def order_day(d, v):
    """Give every post of a day a stable key. The primary post keeps "<d>" so all per-day data
    (feedback doc ids, dayNN-K images, links, post-status fb/ig, VIDEOS) stays valid;
    other posts get "<d>b", "<d>c" in time order. "slot": "b" in a post forces it to be an extra."""
    if len(v) == 1: return [(str(d), v[0])]
    byt = sorted(v, key=lambda x: x.get('time', ''))
    cand = [x for x in byt if not x.get('slot')] or byt
    def owns_media(x):
        return (ptype(x) == 'clip' and str(d) in VIDEOS) or (ptype(x) != 'clip' and str(d) in IMAGES)
    prim = next((x for x in cand if owns_media(x)), cand[0])
    rest = [x for x in byt if x is not prim]
    rest.sort(key=lambda x: (x.get('slot') or 'zz', x.get('time', '')))
    return [(str(d), prim)] + [(str(d) + chr(ord('b') + i), x) for i, x in enumerate(rest)]

P, PX, META = [], [], {}
KEYOF = {}  # (extras file name, day) -> post key
KEY_BY_ID = {}  # id(post) -> post key
for d in range(1, NDAYS + 1):
    v = EX.get(str(d))
    if not v:
        P.append([d, "none", "", "", "", "", "", 0, [], ""]); continue
    for key, x in order_day(d, v):
        prim = key == str(d)
        KEY_BY_ID[id(x)] = key
        if id(x) in SRCOF: KEYOF[(SRCOF[id(x)], str(d))] = key
        t = ptype(x)
        slides = [s for s in x["image_text"].split("\n") if s.strip()]
        title = re.sub(r'^.*?บรรทัดใหญ่:\s*', '', next((s for s in slides if 'บรรทัดใหญ่' in s or 'หัวใหญ่' in s), slides[0])).replace('หัวใหญ่:', '').strip()
        title = x.get('title') or title
        if prim:
            title = TITLES.get(str(d), title)
            title = VT.get(str(d), title)
        why = WO.get(str(d), x.get('why', '')) if prim else x.get('why', '')
        angle = "เหตุผลที่ลงวันนี้: " + why
        row = [d if prim else key, t, clean(x["format"]) + " เวลา " + x["time"], title, angle, "ที่มา: " + x.get("origin", ""), "", 0, slides, x.get("prompt", "")]
        (P if prim else PX).append(row)
        m = re.search(r'อัลบั้ม\s*(\d+)\s*รูป', x['format'])
        sl, pnote = parse_slides(x['image_text']) if t != 'clip' else ([], '')
        script = [l.strip() for l in x['image_text'].split('\n') if l.strip() and not re.match(r'^บทพูด', l.strip())] if t == 'clip' else []
        n = int(m.group(1)) if m else (len(sl) if t == 'car' else 1)
        short = {"car": f"อัลบั้ม {n} รูป", "img": "ภาพเดียว", "clip": "วิดีโอ"}[t]
        if t == 'clip' and '9:16' in x['format']: short = "วิดีโอ 9:16"
        META[key] = {'n': n, 'time': x['time'], 'fmt': short, 'slides': sl, 'script': script,
                     'cap': x.get('caption', ''), 'pnote': pnote, 'why': why,
                     'prompts': mark_notes(MJB.get(SRCOF.get(id(x))) or emo_prompt(x.get('prompt', '')))}

W = [{"name": "สัปดาห์แรกของปี", "idea": "หัวข้อที่ไอซ์เลือก", "start": 1, "end": 3}, {"name": "สัปดาห์ 2", "idea": "หัวข้อที่ไอซ์เลือก", "start": 4, "end": 10}, {"name": "สัปดาห์ 3", "idea": "หัวข้อที่ไอซ์เลือก", "start": 11, "end": 17}, {"name": "สัปดาห์ 4", "idea": "หัวข้อที่ไอซ์เลือก", "start": 18, "end": 24}, {"name": "สัปดาห์ 5", "idea": "หัวข้อที่ไอซ์เลือก", "start": 25, "end": 31}]
C = json.load(open('post-content.json')) if JAN and os.path.exists('post-content.json') else {}
for f in sorted(glob.glob(os.path.join(SRC, 'post-content-*.json'))):
    # an article file named like an extras file (post-content-X / extras-pending-X) belongs to that post
    name = os.path.basename(f)[len('post-content-'):-5]
    for k, art in json.load(open(f)).items():
        key = KEYOF.get((name, str(int(k)))) if k.isdigit() else None
        C[key if key and key != str(int(k)) else k] = art

# Midjourney prompts (written by another agent); optional. Shape: {"days": {"<day>": {...}}}
# page comments (written by another agent); optional. Shape: {"<day>": [{"type": "...", "text": "..."}]}
PCOM = {}
if JAN and os.path.exists('page-comments.json'):
    try:
        raw = json.load(open('page-comments.json'))
        for k, v in (raw.items() if isinstance(raw, dict) else []):
            if isinstance(v, list):
                PCOM[str(int(k))] = [{'type': str(c.get('type', '')), 'text': str(c.get('text', ''))} for c in v if isinstance(c, dict) and c.get('text')]
    except Exception as e:
        print('page-comments.json unreadable, skipping:', e)

MJ = {}
if JAN and os.path.exists('mj-prompts.json'):
    try:
        MJ = {str(int(k)): v for k, v in (json.load(open('mj-prompts.json')).get('days') or {}).items() if isinstance(v, dict)}
    except Exception as e:
        print('mj-prompts.json unreadable, using old prompts:', e)

# posting status (written by the posting agent); optional.
# Shape: {"<day>": {"fb": {"state","at","post_id","url"}, "ig": {"state","at","media_id","url"}, "updated": "ISO"}}
PS = {}
PSF = 'post-status.json' if JAN else 'post-status-%s.json' % MONTH
if os.path.exists(PSF):
    try:
        raw = json.load(open(PSF))
        try:
            _ovf = f'dec/site-overlay-{MONTH}.json'
            _OVL_KEYS = list((json.load(open(_ovf)).get('META') or {}).keys()) if os.path.exists(_ovf) else []
        except Exception:
            _OVL_KEYS = []
        STATES = {'fb': ('scheduled', 'pending', 'posted', 'failed', 'none'), 'ig': ('scheduled', 'pending', 'posted', 'failed', 'none')}
        for k, v in (raw.items() if isinstance(raw, dict) else []):
            if not isinstance(v, dict) or not str(k).isdigit() or not 1 <= int(k) <= 31: continue
            # the day's primary post reads fb/ig; its extra post "<d>b" reads fb_extra/ig_extra (or fb_b/ig_b)
            for key in [str(int(k))] + sorted({x for x in list(META) + _OVL_KEYS if re.fullmatch(str(int(k)) + '[b-z]', x)}):
                sfx = key[len(str(int(k))):]
                day = {}
                for ch, idk in (('fb', 'post_id'), ('ig', 'media_id')):
                    c = v.get(ch) if not sfx else (v.get(ch + '_' + sfx) or (v.get(ch + '_extra') if sfx == 'b' else None))
                    st = c.get('state') if isinstance(c, dict) else None
                    if isinstance(st, str) and st.startswith('failed_'): st = 'failed'
                    if st in STATES[ch]:
                        url = c.get('url') if isinstance(c.get('url'), str) and c['url'].startswith('https://') else ''
                        day[ch] = {'state': st, 'at': str(c.get('at') or ''), idk: str(c.get(idk) or ''), 'url': url}
                if (day or not sfx) and isinstance(v.get('updated'), str): day['updated'] = v['updated']
                if day: PS[key] = day
    except Exception as e:
        print(PSF + ' unreadable, skipping:', e)

if not JAN:
    for d, v in EX.items():
        for x in v:
            cm, key = x.get('comments'), KEY_BY_ID.get(id(x))
            if key and isinstance(cm, list):
                PCOM[key] = [{'type': str(c.get('type', '')), 'text': str(c.get('text', ''))} for c in cm if isinstance(c, dict) and c.get('text')]
    # weeks run Sunday to Saturday, like the calendar grid
    W, start = [], 1
    for d in range(1, NDAYS + 1):
        if calendar.weekday(YEAR_, MIDX_ + 1, d) == 5 or d == NDAYS:
            W.append({"name": "สัปดาห์ %d" % (len(W) + 1), "idea": "หัวข้อที่ไอซ์เลือก", "start": start, "end": d}); start = d + 1
logo = open('brand/logo-grey.svg').read()
logo_paths = ''.join(re.findall(r'<path\b[^>]*/>', logo, re.S)).replace('fill="#474747"', 'fill="currentColor"')

J = lambda o: json.dumps(o, ensure_ascii=False)
data = ('const DATA_MONTH=' + J(MONTH) + ';const YEAR=' + J(YEAR_) + ';const MIDX=' + J(MIDX_) + ';const MSH=' + J(MSH_[MIDX_]) + ';const MFULL=' + J(MFULL_[MIDX_]) + ';const PAGES=' + J(PAGES) + ';const HASM=' + J(HASM) + ';const THEME=' + J(THEMES.get(MONTH, '')) + ';\n' + 'const VIDEOS=' + J(VIDEOS) + ';\nconst POSTERS=' + J(POSTERS) + ';\nconst CLIPCOVERS=' + J(CLIPCOVERS) + ';\nconst IMAGES=' + J(IMAGES) +
        ';\nconst CONTENT=' + J(C) + ';\nconst META=' + J(META) + ';\nconst WEEKS=' + J(W) +
        ';\nconst MJ=' + J(MJ) + ';\nconst PCOM=' + J(PCOM) + ';\nconst PS=' + J(PS).replace('</', '<\\/') + ';\nconst P=' + J(P) + ';\nconst PX=' + J(PX) + ';\nconst LOGO_PATHS=' + J(logo_paths) + ';')
T = open('cal-template.html').read()
assert '__DATA__' in T
open('jan-calendar.html' if JAN else MONTH + '-calendar.html', 'w').write(T.replace('__DATA__', data))
json.dump(FILES, open('planner-files.json', 'w'), indent=1, ensure_ascii=False)
print('posts:', [(p[0], p[3]) for p in P if p[1] != "none"] + [(p[0], p[3]) for p in PX])
print('IMAGES:', IMAGES)
print('post status days:', sorted(PS, key=lambda k: (int(re.match(r'\d+', k).group()), k)) or 'none')
print('page comment days:', sorted(PCOM, key=lambda k: (int(re.match(r'\d+', k).group()), k)) or 'none')
print('MJ prompt days:', sorted(MJ, key=int) or 'none (fallback to old prompts)')
print('FILES to publish with the page (published path -> source):')
print(json.dumps(FILES, indent=1, ensure_ascii=False))

# Site overlay: posts added straight to the live page by other chats (campaign posts such as Pinpin / Holly Jolly).
# Kept in dec/site-overlay-<month>.json so rebuilding never drops them again (lost once on 4 Dec 2026).
def _apply_overlay():
    import os, re as _re
    out = 'jan-calendar.html' if JAN else MONTH + '-calendar.html'
    ovp = f'dec/site-overlay-{MONTH}.json'
    if not os.path.exists(ovp):
        return
    ov = json.load(open(ovp))
    html = open(out).read()
    for name, add in ov.items():
        m = _re.search(r'const ' + name + r'=', html)
        if not m:
            continue
        obj, end = json.JSONDecoder().raw_decode(html, m.end())
        if isinstance(obj, dict):
            obj.update(add)
        else:
            keys = {x[0] for x in add}
            obj = [x for x in obj if not (isinstance(x, list) and x and x[0] in keys)] + add
        html = html[:m.end()] + json.dumps(obj, ensure_ascii=False) + html[end:]
    open(out, 'w').write(html)
_apply_overlay()
