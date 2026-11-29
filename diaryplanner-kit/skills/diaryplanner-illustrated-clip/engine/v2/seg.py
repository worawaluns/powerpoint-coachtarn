import sys; from PIL import Image; import numpy as np
from scipy import ndimage as nd
src,out,minA=sys.argv[1],sys.argv[2],int(sys.argv[3])
import os; os.makedirs(out,exist_ok=True)
im=Image.open(src).convert('RGB'); a=np.asarray(im).astype(int)
ref=np.median(np.concatenate([a[:20].reshape(-1,3),a[-20:].reshape(-1,3)]),0)
d=np.abs(a-ref).sum(2)
fg=d>42; fg=nd.binary_closing(fg,iterations=3); fg=nd.binary_fill_holes(fg); fg=nd.binary_opening(fg,iterations=1)
lab,n=nd.label(fg); objs=nd.find_objects(lab); k=0
for i,s in enumerate(objs):
  h=s[0].stop-s[0].start; w=s[1].stop-s[1].start
  if h*w<minA: continue
  m=(lab[s]==i+1).astype(float)
  m=nd.gaussian_filter(m,0.8)
  # pad
  rgba=np.dstack([a[s],np.clip(m*255,0,255)]).astype('uint8')
  k+=1; Image.fromarray(rgba).save(f'{out}/o{k:02d}_x{s[1].start}_y{s[0].start}_w{w}_h{h}.png')
print(k)
