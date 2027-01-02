import math,numpy as np
from scipy.optimize import least_squares
X=[287.35,307.15,324.5,342.45,359.8];A=.028
pts=[(x-math.sin(A)*14.25,93.35+A*(x-X[0])+math.cos(A)*14.25,.15)for x in X]
obs=[(1390,1444,0),(2370,1349,0),(1326,1394,-90),(889,1315,-90)]
def pred(q,p,off):
 x,y,h,yaw=q;a=math.radians(yaw+off);dx,dy,dz=p[0]-x,p[1]-y,p[2]-h;z=dx*math.sin(a)+dy*math.cos(a);side=dx*math.cos(a)-dy*math.sin(a)
 return np.array((1250+1250*side/z,1250-1250*dz/z))
for i in (2,3):
 idx=[i,i+1,i-1,i-2];pp=[pts[j]for j in idx]
 f=lambda q:np.concatenate([pred(q,p,o[2])-o[:2]for p,o in zip(pp,obs)])
 r=least_squares(f,[X[i]-.5,95,1.8,15],bounds=([275,50,.8,-80],[370,107,4,80]),loss='soft_l1',f_scale=10)
 print(i,r.x, r.fun, 'norm',np.linalg.norm(r.fun))
 print('pred',[(o,pred(r.x,p,o[2]))for o,p in zip(obs,pp)])
 # project north wall y=108.84+ (x-274.22)*.02949; solve using direction
 for off,xx in [(0,350),(0,1013),(0,1130),(0,1650),(0,2200),(-90,1000),(-90,1650),(-90,2200),(-90,2500)]:
  x,y,h,yaw=r.x;a=math.radians(yaw+off+math.degrees(math.atan((xx-1250)/1250)))
  dx,dy=math.sin(a),math.cos(a);t=(108.841+(x-274.22)*.02949-y)/(dy-dx*.02949)
  print(off,xx,'edge',round(x+t*dx,2),round(y+t*dy,2))
