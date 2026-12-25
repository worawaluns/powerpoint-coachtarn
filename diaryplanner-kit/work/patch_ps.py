"""Update only `const PS=` (post status) in the live planner page; everything else stays as on origin/main.
Use instead of copying the whole rebuilt page when another chat may have edited the live page
(e.g. 24b-24d added on 24 Dec 2026 that the kit does not have).
Steps: run build_liked.py <month> first (restore planner-files.json after), `git pull --rebase origin main` in the site,
then: python3 patch_ps.py 2026-12 [--site /home/user/diary-planner]
Takes PS from the freshly built <month>-calendar.html and merges it over the live PS (live-only keys are kept)."""
import json, os, re, sys
month = sys.argv[1]
site = sys.argv[sys.argv.index('--site') + 1] if '--site' in sys.argv else '/home/user/diary-planner'
here = os.path.dirname(os.path.abspath(__file__))
rx = re.compile(r'^const PS=(\{.*\});\s*$', re.M)
built = json.loads(rx.search(open(f'{here}/{month}-calendar.html').read()).group(1).replace('<\\/', '</'))
page = f'{site}/public/plan/{month}/index.html'
s = open(page).read(); m = rx.search(s)
live = json.loads(m.group(1).replace('<\\/', '</'))
changed = [k for k in built if live.get(k) != built[k]]
live.update(built)
out = 'const PS=' + json.dumps(live, ensure_ascii=False).replace('</', '<\\/') + ';'
open(page, 'w').write(s[:m.start()] + out + s[m.end():])
print('PS keys updated:', changed, '| live-only kept:', sorted(set(live) - set(built)))
