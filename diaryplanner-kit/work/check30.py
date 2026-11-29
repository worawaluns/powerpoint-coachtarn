import json,re
from pythainlp.tokenize import word_tokenize
e=json.load(open('extras-pending-30days.json')); p=json.load(open('post-content-30days.json'))
ref=json.load(open('extras-pending-8things.json'))['2'][0]; refp=json.load(open('post-content-8things.json'))['2']
assert set(e['1'][0])==set(ref), set(ref)^set(e['1'][0]); assert set(p['1'])==set(refp)
allt=json.dumps(e,ensure_ascii=False)+json.dumps(p,ensure_ascii=False)
print('ต้อง count', allt.count('ต้อง'))
for w in ['ผิว','หุ่น','น้ำหนัก','ลดความอ้วน','สวย','อาหารเสริม','สุขภาพ','แชร์','วิตามิน']:
    for m in re.finditer(w,allt): print('HIT',w,allt[max(0,m.start()-40):m.end()+40])
v=p['1']; b=v['blog_md']
body=b.split('## แหล่งอ้างอิง')[0]
words=[t for t in word_tokenize(re.sub(r'[#*>\[\]\(\)\-]|https?://\S+',' ',body),engine='newmm') if t.strip()]
print('words',len(words),'seo',len(v['seo_title']),'meta',len(v['meta_description']))
c=v['fb_caption'].split('\n'); print('caption lines',len(c), c[-1])
print('H2s',re.findall(r'^## .*',b,re.M)); print('H1',re.findall(r'^# .*',b,re.M))
print('internal',re.findall(r'diaryplanners.com/blog/[\w-]+',b))
