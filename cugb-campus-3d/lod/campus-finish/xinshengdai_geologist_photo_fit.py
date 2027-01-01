import sys,math,random
from northroad098_photo_check import solve,direction,plane,pct
# 99/l absolute bearing supported by B036 and B014 corners; 100/b path-mouth registration uses existing measured aerial centreline, avoiding old low-hall station offset.
C99=solve(((-51.343,221.964),(.710,226.507)),(209.19,119.19),(894,439))
def cross(c,d,h1,h2,u1,u2):
 r=direction(h1,u1/2.5);s=direction(h2,u2/2.5);t=((d[0]-c[0])*s[1]-(d[1]-c[1])*s[0])/(r[0]*s[1]-r[1]*s[0]);return c[0]+t*r[0],c[1]+t*r[1]
def station100(x,y,h=34.37,eye=1.55):
 p=plane((0,0),h,x/2.5,y/2.5,eye);return -53.905-p[0],242.721-p[1]
print('99 station',C99,'100 path mouth station',station100(1150,1490),'cross',cross(C99,station100(1150,1490),299.19,34.37,1043,1450))
r=random.Random(1501);ps=[]
for _ in range(4096):
 yaw=r.uniform(-1.5,1.5);q=solve(((-51.343+r.uniform(-.25,.25),221.964+r.uniform(-.25,.25)),(.710+r.uniform(-.25,.25),226.507+r.uniform(-.25,.25))),(209.19+yaw,119.19+yaw),(894+r.uniform(-5,5),439+r.uniform(-5,5)))
 h=34.37+r.uniform(-1.5,1.5);c=station100(r.uniform(1120,1180),r.uniform(1470,1505),h,r.uniform(1.45,1.70));p=cross(q,c,299.19+yaw,h,r.uniform(1037,1050),r.uniform(1442,1460));ps.append(p)
print('coordinates 5/50/95%',pct([p[0] for p in ps]),pct([p[1] for p in ps]))
