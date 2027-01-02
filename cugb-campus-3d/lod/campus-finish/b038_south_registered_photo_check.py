import numpy as np
from PIL import Image
from pathlib import Path
import sys
P=Path(sys.argv[1]) if len(sys.argv)>1 else Path(".")
OUT=Path(sys.argv[2]) if len(sys.argv)>2 else Path(".");OUT.mkdir(parents=True,exist_ok=True)
TOP=34.;eye=1.65;W=134.003
# Prior independent two-ray roof endpoints. Use each normalized wall projection.
obs={98:(('f',571,370),('r',475,307),'f','r'),99:(('l',645,339),('f',576,336),'l','f'),100:(('f',921,236),('r',739,350),'r','b')}
def ray(face,x,y):
 u=(x-500)/500;v=(500-y)/500
 a,b={'f':(u,1),'r':(1,-u),'l':(-1,u),'b':(-u,-1)}[face]
 return np.array((a/v,b/v))
for k,(w,e,f1,f2) in obs.items():
 A=ray(*w)*(TOP-eye);B=ray(*e)*(TOP-eye)
 u=np.linspace(0,1,2681);z=np.linspace(TOP,0,681);X=A[0]+u*(B[0]-A[0]);Y=A[1]+u*(B[1]-A[1]);V=z[:,None]-eye
 out=np.zeros((len(z),len(u),3),np.uint8)
 for face,actual in ((w[0],f1),(e[0],f2)):
  mask={'f':Y>=abs(X),'r':X>=abs(Y),'l':-X>=abs(Y),'b':-Y>=abs(X)}[face]
  h,t={'f':(Y,X),'r':(X,-Y),'l':(-X,Y),'b':(-Y,-X)}[face]
  im=np.asarray(Image.open(P/f'{k}-{actual}.jpg').convert('RGB'))
  px=np.round(1250*(1+t[mask]/h[mask])).astype(int);py=np.round(1250*(1-V/h[mask])).astype(int)
  out[:,mask]=im[np.clip(py,0,2499),np.clip(px,0,2499)[None,:]]
 Image.fromarray(out).save(OUT/f'{k}-south.png')

# Independent sample on clear field(s), in 20px/m normalized display.
ROWS={98:(36,92,149,203,257,311,365,420),99:(36,92,150,202,255,310,367,419),100:(37,90,143,196,249,304,356,409)}
for sta,ys in ROWS.items():print(sta,'observed apparent row centres',[round(TOP-y/20,2) for y in ys])
