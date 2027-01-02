"""117 same-camera two directions; old canopy anchor for approximate local pose.
Not independent camera calibration or survey. 116 is context, not pose fix.
"""
import math,random
R=random.Random(1170102)
def angle(head,u):return math.radians(head)+math.atan((u-1250)/1250)
def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def intersect(a,aa,b,bb):
 d=(math.sin(aa),math.cos(aa));e=(math.sin(bb),math.cos(bb));v=(b[0]-a[0],b[1]-a[1]);k=cross(v,e)/cross(d,e)
 return a[0]+d[0]*k,a[1]+d[1]*k
def station(n,s,head):
 return intersect((63.25,96.10),angle(head,n)+math.pi,(63.25,85.50),angle(head,s)+math.pi)
def ground(cam,head,u,v,h=1.55):
 b=math.radians(head);t=h*1250/(v-1250);q=t*(u-1250)/1250
 return cam[0]+t*math.sin(b)+q*math.cos(b),cam[1]+t*math.cos(b)-q*math.sin(b)
P={
 "south-left-near":("l",0,2050),"south-right-near":("l",2000,2400),
 "south-left-mid":("l",280,1580),"south-right-mid":("l",1300,1750),
 "south-turn":("l",700,1470),"north-left-near":("r",0,2050),
 "north-right-near":("r",1800,2450),"north-left-mid":("r",400,1700),
 "north-right-mid":("r",1280,1750)}
cam=station(525,1395,86.49);print("nominal_station",cam)
for key,(f,u,v)in P.items():
 heading=86.49+(90 if f=="l"else 270)
 print(key,"nominal",tuple(round(x,3)for x in ground(cam,heading,u,v)))
 x=[];y=[]
 for i in range(4096):
  head=86.49+R.uniform(-3,3);c=station(525+R.uniform(-30,30),1395+R.uniform(-30,30),head)
  a,b=ground(c,head+(90 if f=="l"else 270),u+R.uniform(-20,20),v+R.uniform(-20,20),R.uniform(1.45,1.70))
  x.append(a);y.append(b)
 def q(v):v=sorted(v);return [round(v[int((len(v)-1)*p)],3)for p in(.05,.5,.95)]
 print("sensitivity",q(x),q(y))
