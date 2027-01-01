"""Independent two-ray geometry; no camera position, heading or existing height prior."""
from itertools import product
from math import hypot

L=hypot(32.889+101.092,307.386-304.959)
# original native faces 2500x2500, picks normalized to 1000-square for audit.
# frame rotates in horizontal plane: f=(u,1), r=(1,-u), l=(-1,u), b=(-u,-1)
OBS={
 '098/63820817':(('f',571,370),('r',475,307)),
 '099/63820818':(('l',645,339),('f',576,336)),
 '100/63820819':(('f',921,236),('r',739,350)), # re-label r and b as local f,r
}
def ray(face,x,y):
 u=(x-500)/500;v=(500-y)/500
 a,b={'f':(u,1),'r':(1,-u),'l':(-1,u),'b':(-u,-1)}[face]
 return a/v,b/v

def height(w,e,eye=1.65):
 a,b=ray(*w);c,d=ray(*e)
 return eye+L/hypot(a-c,b-d)

def main():
 print('GIS south length',L)
 for k,(w,e) in OBS.items():
  vals=[]
  for dx,dy,ex,ey,eye in product((-2,2),(-2,2),(-2,2),(-2,2),(1.4,1.9)):
   vals.append(height((w[0],w[1]+dx,w[2]+dy),(e[0],e[1]+ex,e[2]+ey),eye))
  print(k, f'{height(w,e):.3f}',f'pick +/-2px eye range {min(vals):.3f}..{max(vals):.3f}')

if __name__=='__main__':main()
