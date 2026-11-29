import json,re,sys
d=json.load(open(sys.argv[1]))['days']
THEMES={'A':'soft sky blue and butter yellow with coral-pink accents on warm cream','B':'sage green, warm cream and terracotta with a touch of mustard','C':'soft lavender and peach with blush-pink accents on warm cream','D':'mint green and coral pink on cream with a touch of butter yellow','E':'soft faded navy and glowing lamp gold with cream highlights, never black'}
for k in sys.argv[2:]:
  x=d[k]; th=x['color_theme']['id']; ch=x['character']
  ps=[('cover',x['mj_cover']),('inner',x['mj_inner'])]+[(s['for'][:25],s['prompt']) for s in x['spots']]
  print('== day',k,'theme',th,x['color_theme'].get('mj_phrase')==THEMES[th])
  for name,p in ps:
    prose,_,params=p.partition('--')
    issues=[]
    if re.search(r'[฀-๿]',p): issues.append('THAI')
    if re.search(r'\btable\b',prose,re.I): issues.append('table-in-prose')
    if THEMES[th] not in p: issues.append('THEME-MISSING')
    for t,ph in THEMES.items():
      if t!=th and ph in p: issues.append('OTHERTHEME '+t)
    ar=re.search(r'--ar (\S+)',p); ar=ar and ar.group(1)
    want='7:10' if name=='cover' else '4:5'
    if ar!=want: issues.append('ar '+str(ar))
    st=re.search(r'--stylize (\d+)',p)
    if not st or not 100<=int(st.group(1))<=150: issues.append('stylize '+str(st and st.group(1)))
    no=re.search(r'--no (.*?)(?= --|$)',p)
    if no:
      for w in no.group(1).split(','):
        if len(w.strip().split())>1: issues.append('multiword-no:'+w.strip())
    for kw in ['invest','stock','coin','candlestick','chart','graph','arrow','money','cash','banknote','dollar','gold bar','piggy']:
      if re.search(kw,prose,re.I): issues.append('kw:'+kw)
    hasfull=ch['full'] in p; hashand=ch['hands'] in p
    others=[v for c,v in (ch.get('also') or {}).items()]
    oth=[c for c,v in (ch.get('also') or {}).items() if v.get('full','@@') in p or v.get('hands','@@') in p]
    if re.search(r'\b(woman|man|girl|person|hands?)\b',prose) and not(hasfull or hashand or oth): issues.append('PERSON-NO-CAST?')
    print(f' {name:26} full={hasfull} hand={hashand} also={oth} first={prose[:45]!r}', issues)
