from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
from scipy.optimize import least_squares
P=Path('campus-center0102a/ramp100')
# display pixel pairs on half-resolution crop; multiply by2
seeds={
'r':[
('roof-edge',(552,251),(710,30)),
('eave-top',(526,464),(712,338)),
('eave-bottom',(532,474),(712,345)),
('sign-top',(570,498),(724,446)),
('sign-bottom',(570,528),(724,477)),
],
'b':[
('eave-top',(684,0),(1124,264)),
('eave-bottom',(691,16),(1128,280)),
],
}
for face,rows in seeds.items():
 im=Image.open(P/f'63820820-{face}.jpg'); a=np.asarray(im.convert('L'),dtype=float); a=gaussian_filter(a,1.0)
 v=np.abs(np.gradient(a,axis=0)); d=ImageDraw.Draw(im)
 for label,p,q in rows:
  x0,y0=np.array(p)*2;x1,y1=np.array(q)*2
  X=np.arange(x0,x1,4); Y=y0+(X-x0)*(y1-y0)/(x1-x0)
  pts=[]
  for x,y in zip(X,Y):
   lo=max(1,int(y)-12);hi=min(int(y)+13,2499)
   if hi<=lo: continue
   j=lo+np.argmax(v[lo:hi,x])
   if v[j,x]>3: pts.append((x,j))
  XY=np.array(pts)
  if len(XY)<4: continue
  m,c=np.polyfit(XY[:,0],XY[:,1],1)
  for _ in range(4):
   rr=XY[:,1]-m*XY[:,0]-c; sel=np.abs(rr)<max(2,1.7*np.median(np.abs(rr)))
   m,c=np.polyfit(XY[sel,0],XY[sel,1],1)
  vp=(1250-c)/m
  # East along wall points to VP in L; West along wall points to VP in F
  yaw=(89.430+90-np.degrees(np.arctan((vp-1250)/1250))) if face=='r' else (269.430-np.degrees(np.arctan((vp-1250)/1250)))
  print(face,label, 'm,c',m,c,'N',len(XY),'vp',vp,'yaw',yaw, 'res',np.median(np.abs(rr)))
  d.line((x0,m*x0+c,x1,m*x1+c),fill=(0,255,0),width=7)
  d.text((x0,m*x0+c),label,fill=(255,0,0))
 im.resize((1000,1000)).save(f'b036-realign-new/vp101-{face}.jpg')
