import json,sys,os
SP=sys.argv[1]; JP=SP+'/mj-prompts.json'
H="a young woman's hands with short natural nails, soft butter-yellow knit cardigan cuffs at the wrists"
E={
'15':[('I',"bottom-right corner tip, every edge","bottom-right corner tip, the rim of a steaming coffee cup peeking in at the very top-left corner tip, every edge"),
      ('I',"soft warm morning light grazing the paper, a gentle cozy mood","soft warm golden morning light grazing the paper, a gentle cozy mood"),
      ('S0',"cropped by the frame, every edge","cropped by the frame, the rim of a steaming cup of tea peeking in at the very top-left corner tip, every edge"),
      ('S0',"soft warm morning light grazing the paper, a gentle cozy mood","soft warm golden morning light grazing the paper, a gentle cozy mood")],
'17':[('I',"a tiny ladybug on a leaf, a tender hopeful mood","a tiny ladybug on a leaf, soft warm morning light on the sprout, a tender hopeful mood")],
'21':[('I',"press a coral pencil right into the centre of a small round target, relaxed fingers, a tiny potted plant beside the target, soft warm light,",
           "press a coral pencil right into the centre of a small round target doodled on her open notebook page, relaxed fingers, a small steaming cup of tea beside the notebook, warm golden morning light washing over her hands, a calm hopeful mood,"),
      ('S0',"a small stack of thin paper slips growing taller, a tiny glowing lightbulb on top, a warm golden glow from the lightbulb, a small steaming mug beside the stack,",
           H+" gently lay one more thin paper slip on a small stack of slips growing taller, a tiny glowing lightbulb beside the stack casting a warm golden glow on her fingers, a small steaming mug nearby,"),
      ('S4',"a tiny staircase of paper slips doodle in the top-right corner and a small coral pencil in the bottom-left corner, lots of negative space, soft warm morning light grazing the paper corner,",
           "a tiny staircase of paper slips doodle with a small smiling sun at its top in the top-right corner, a small coral pencil in the bottom-left corner and the rim of a steaming tea cup peeking in at the top-left corner tip, lots of negative space, soft warm golden morning light grazing the paper corners,")],
'23':[('I',"a tiny sprig of dried flowers beside the pens, soft warm morning light,",
           "a tiny heart doodled at the end of the finest stroke, a small steaming mug of tea beside the pens, warm golden morning light from the upper left, a cozy unhurried mood,"),
      ('S0',"with a marker, beside it","with a marker, finishing it with a tiny heart, beside it"),
      ('S0',"a steaming mug at the edge of the vignette, a warm lamp glow,","a steaming mug of tea at the edge of the vignette, a warm golden lamp glow pooling over her hands, a calm cozy mood,"),
      ('S2',"a tiny potted plant beside them, warm morning light,",
           H+" gently tilt the middle notebook forward as if choosing it, a tiny potted plant beside them, warm golden morning light from the upper left, a cozy hopeful mood,")],
'25':[('I',"a single paper-cut glass jar filled with","in paper-cut style, "+H+", gently cradle a single paper-cut glass jar filled with"),
      ('I',"a tiny paper-cut potted plant beside the jar, soft warm morning light,","a tiny paper-cut potted plant beside the jar, warm golden morning light from the upper left, a calm unhurried mood,"),
      ('S2',"a strip of peach washi tape at the top-left corner, soft warm light,",
            "a tiny coral paper heart on the middle jar's lid, the rim of a small steaming paper mug peeking in at the bottom-left corner tip, warm golden morning light from the upper left grazing the paper,")],
'27':[('I',"a tiny paper-cut sprig of flowers beside the tiffin, soft warm light,",
           "a tiny paper-cut sprig of flowers beside the tiffin, the rim of a small steaming paper mug peeking in at the bottom-left corner tip, warm golden morning light from the upper left grazing the paper,"),
      ('S0',"a small steaming paper mug beside the tiffin, soft warm light,","a small steaming paper mug beside the tiffin, warm golden morning light from the upper left on her fingertips, a calm hopeful mood,"),
      ('S1',"a strip of peach washi tape at the top-left corner, soft warm light,",
            "a tiny coral paper heart tucked beside the coins, the rim of a small steaming paper mug peeking in at the top-left corner tip, warm golden morning light from the upper left grazing the paper,")],
'30':[('S0',"a tiny paper-cut bird perched on the rim of the pot, soft warm light,","a tiny paper-cut bird perched on the rim of the pot, warm golden morning light glowing on the young leaves, a calm hopeful mood,"),
      ('S3',"soft warm light across the corner,","warm golden morning light glowing across the corner and the blossoms,")],
'31':[('C',"with a tiny crescent moon right at the top rim","with a tiny sleepy crescent moon with gently closed eyes right at the top rim"),
      ('C',"with a tiny sun right at the bottom rim","with a tiny smiling sun right at the bottom rim"),
      ('C',"a small closed coral notebook as the hub","a small closed coral notebook with a tiny blush-pink heart on its cover as the hub"),
      ('C',"soft warm morning light washing over the paper,","soft warm golden morning light washing over the paper, a cozy kind and hopeful mood,")],
}
SC={'15':(9,8,8.3,8.3),'16':(9,9,8.3,8.3),'17':(9,8,8.4,8.3),'20':(9,9,8.2,8.4),'21':(9,8,8.3,8.4),'23':(9,8,8.1,8.2),
    '24':(9,9,8.0,9.0),'25':(9,8,8.1,8.2),'27':(9,8,8.0,8.1),'29':(9,10,8.0,9.0),'30':(9,8,8.1,8.1),'31':(9,8,8.1,8.2)}
def get(x,s):
  if s=='C': return x['mj_cover']
  if s=='I': return x['mj_inner']
  return x['spots'][int(s[1:])]['prompt']
def put(x,s,v):
  if s=='C': x['mj_cover']=v
  elif s=='I': x['mj_inner']=v
  else: x['spots'][int(s[1:])]['prompt']=v
base=json.load(open(JP))['days']
new={}
for day,eds in E.items():
  x=json.loads(json.dumps(base[day]))
  md=SP+f'/mj/v2/day{int(day):02d}.md'; t=open(md).read()
  for s,o,n in eds:
    old=get(x,s); assert old.count(o)==1,(day,s,o); nv=old.replace(o,n); put(x,s,nv)
    assert t.count(old)==1,(day,s,'md'); t=t.replace(old,nv)
  open(md,'w').write(t)
  new[day]={s:get(x,s) for s in set(e[0] for e in eds)}
# re-read JSON right before write, touch only our days
D=json.load(open(JP))
for day,(h,w,dz,r) in SC.items():
  x=D['days'][day]
  for s,v in new.get(day,{}).items(): put(x,s,v)
  x['warmth_review']='passed'
  x['v5_scores']={'hook':h,'warmth':w,'designer':dz,'reader':r}
  x.setdefault('review_log',[]).append('warmth review (days 15-31 reviewer, 25 Nov 2026): '+('inner/cover warmth cues strengthened, hook unchanged' if day in E else 'no change needed')+f'; hook {h} / warmth {w} / designer {dz} / reader {r}')
tmp=JP+'.tmp'; json.dump(D,open(tmp,'w'),ensure_ascii=False,indent=2); json.load(open(tmp)); os.replace(tmp,JP)
print('ok')
