import json,sys
d=json.load(open(sys.argv[1]))['days']
for k in sys.argv[2:]:
  x=d[k]
  print('=========== DAY',k,x.get('title'),'| shot:',x.get('cover_shot'),'| hook:',x.get('cover_hook'),'| v4:',x.get('v4_scores'),'| style',x.get('style'))
  print('[C]',x['mj_cover'])
  if x.get('mj_inner'): print('[I]',x['mj_inner'])
  for i,s in enumerate(x.get('spots',[]) or []): print(f'[S{i}] ({s.get("for")})',s['prompt'])
  print('textzone:',x.get('text_zone'))
