"""Build the public posting feed one day at a time for Make (TikTok) and other automation.
usage: python3 make_feed.py 2026-12 2 [--site /home/user/diary-planner]
writes <site>/public/plan/feed/2026-12-02.json and <site>/public/plan/feed/2026-12-02/1.jpg ... (or clip.mp4)
Only run for a day that reviewer Kiev has passed (plan_reviews_m) - the feed file existing = approved."""
import json, glob, os, sys, re, shutil
from PIL import Image
month, day = sys.argv[1], int(sys.argv[2])
site = sys.argv[sys.argv.index('--site') + 1] if '--site' in sys.argv else '/home/user/diary-planner'
mm = {'2026-12': 'dec', '2027-01': 'jan'}[month]
here = os.path.dirname(os.path.abspath(__file__))
src = re.search(r'VIDEOS = (\{.*?\}) if JAN else (\{.*?\}) if MONTH', open(f'{here}/build_liked.py').read())
vids = json.loads(src.group(2)) if month == '2026-12' else json.loads(src.group(1))
cands = []
for f in sorted(glob.glob(f'{here}/{mm}/extras-pending-{mm}-*.json')):
    d = json.load(open(f)); v = d.get(str(day))
    if v: cands.append(v[0] if isinstance(v, list) else v)
if not cands: sys.exit(f'no post for {month} day {day}')
# same rule as build_liked.order_day: the primary post "<d>" is the one that owns the day's media
# (a clip if VIDEOS has the day, otherwise a non-clip post with dayNN-K images), then earliest time
is_clip = lambda x: 'วิดีโอ' in x.get('format', '')
cands.sort(key=lambda x: x.get('time', ''))
free = [x for x in cands if not x.get('slot')] or cands
entry = next((x for x in free if is_clip(x) == (str(day) in vids)), free[0])
date = f'{month}-{day:02d}'; t = entry.get('time', '20:00')
out_dir = f'{site}/public/plan/feed/{date}'; os.makedirs(out_dir, exist_ok=True)
base = f'https://diaryplanners.com/plan/feed/{date}'
media = []
if str(day) in vids:
    v = os.path.normpath(f'{site}/public/plan/{month}/' + vids[str(day)])
    shutil.copy(v, f'{out_dir}/clip.mp4'); kind = 'video'; media = [f'{base}/clip.mp4']
else:
    imgs = sorted(glob.glob(f'{site}/public/plan/{month}/post-images/{month}/day{day:02d}-*.png'), key=lambda p: int(re.findall(r'-(\d+)\.png$', p)[0]))
    for i, p in enumerate(imgs, 1):
        Image.open(p).convert('RGB').save(f'{out_dir}/{i}.jpg', quality=92); media.append(f'{base}/{i}.jpg')
    kind = 'photo'
cm = [c if isinstance(c, dict) else {'text': c, 'type': 'link' if 'http' in c else 'text'} for c in entry.get('comments', [])]
first = next((c['text'] for c in cm if c.get('type') != 'link'), '')
rest = [c['text'] for c in cm if c.get('type') != 'link' and c['text'] != first]
cap = entry.get('ig_caption') or entry.get('caption', '')
feed = {'date': date, 'time': t, 'timezone': 'Asia/Bangkok', 'publish_at': f'{date}T{t}:00+07:00', 'approved': True,
        'tiktok': {'type': kind, 'media_urls': media, 'cover_index': 0, 'caption': cap[:2100], 'first_comment': first,
                   'other_comments': rest, 'privacy': 'PUBLIC_TO_EVERYONE', 'auto_add_music': kind == 'photo'}}
json.dump(feed, open(f'{site}/public/plan/feed/{date}.json', 'w'), ensure_ascii=False, indent=1)
print(date, kind, len(media), 'media')
