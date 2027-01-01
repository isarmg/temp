import sys, random, math
from northroad098_photo_check import plane,pct
CORNER=(-42.96464157104492,163.9832763671875)
f=lambda q: (q[0]/1.1,q[1]/1.1)
def predict(h=1.55,heading=27.51,c=(695,749),b=(721,754),top=378,bottom=480,left=681,right=758):
 x,y=plane((0,0),heading,*f(c),h);station=(CORNER[0]-x,CORNER[1]-y)
 px,py=plane(station,heading,*f(b),h)
 scale=h/(b[1]-550)
 return px,py,(b[1]-top)*scale,(bottom-top)*scale,(right-left)*scale
print('nominal sign world x y / height / plate height / apparent plate width',predict())
a=[];rnd=random.Random(106105)
for _ in range(4096):
 a.append(predict(rnd.uniform(1.45,1.7),27.51+rnd.uniform(-1.5,1.5),tuple(v+rnd.uniform(-5,5)for v in (695,749)),tuple(v+rnd.uniform(-4,4)for v in (721,754)),378+rnd.uniform(-3,3),480+rnd.uniform(-3,3),681+rnd.uniform(-3,3),758+rnd.uniform(-3,3)))
for label,vals in zip(('x','y','top above ground','plate height','apparent width'),zip(*a)):print(label,pct(vals))
