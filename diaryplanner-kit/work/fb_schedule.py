"""ตั้งโพสต์ล่วงหน้าบน Facebook Page (กฎ: ตั้งเฉพาะโพสต์ที่ผู้ตรวจผ่านแล้ว)
ใช้: python3 fb_schedule.py <day> [<day> ...]   (เดือน 2026-12)
token ใส่โดย proxy ของ graph.facebook.com อัตโนมัติ เขียนผลลง post-status-2026-12.json"""
import json, glob, os, sys, re, datetime, subprocess
G = 'https://graph.facebook.com/v21.0'
PAGE = '197337890133099'
IMG = 'post-images/2026-12'
STATUS = 'post-status-2026-12.json'
TZ = datetime.timezone(datetime.timedelta(hours=7))

def curl(args):
    out = subprocess.run(['curl', '-s', '-m', '180'] + args, capture_output=True, text=True).stdout
    try: return json.loads(out)
    except Exception: return {'raw': out}

def post_for(day):
    for f in glob.glob('dec/extras-pending-dec-*.json'):
        d = json.load(open(f))
        if str(day) in d: return d[str(day)][0]
    raise SystemExit(f'no post for day {day}')

st = json.load(open(STATUS)) if os.path.exists(STATUS) else {}
for day in map(int, sys.argv[1:]):
    it = post_for(day)
    hh, mm = map(int, it['time'].split(':'))
    when = int(datetime.datetime(2026, 12, day, hh, mm, tzinfo=TZ).timestamp())
    files = sorted(glob.glob(f'{IMG}/day{day:02d}-[0-9]*.png'), key=lambda p: int(re.search(r'-(\d+)\.png$', p).group(1)))
    cap = it['caption']
    if len(files) == 1:
        r = curl(['-F', f'source=@{files[0]}', '--form-string', f'caption={cap}', '-F', 'published=false',
                  '-F', f'scheduled_publish_time={when}', f'{G}/{PAGE}/photos'])
        pid = r.get('post_id') or r.get('id')
    else:
        ids = []
        for p in files:
            r = curl(['-F', f'source=@{p}', '-F', 'published=false', '-F', 'temporary=true', f'{G}/{PAGE}/photos'])
            if 'id' not in r: raise SystemExit(f'upload failed {p}: {r}')
            ids.append(r['id'])
        args = ['--form-string', f'message={cap}', '-F', 'published=false', '-F', f'scheduled_publish_time={when}']
        for i, x in enumerate(ids):
            args += ['--form-string', f'attached_media[{i}]={json.dumps({"media_fbid": x})}']
        r = curl(args + [f'{G}/{PAGE}/feed'])
        pid = r.get('id')
    if not pid: raise SystemExit(f'schedule failed day {day}: {r}')
    st[str(day)] = {'fb': {'state': 'scheduled', 'at': datetime.datetime.fromtimestamp(when, TZ).isoformat(), 'post_id': pid,
                           'url': f'https://www.facebook.com/{pid}'}, 'updated': datetime.datetime.now(TZ).isoformat()}
    json.dump(st, open(STATUS, 'w'), ensure_ascii=False, indent=1)
    print(day, pid, len(files), 'images', datetime.datetime.fromtimestamp(when, TZ))
