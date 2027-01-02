import math,numpy as np
NE=np.array((96.28,317.651));NW=np.array((51.02,317.353));T=(NW-NE);L=np.linalg.norm(T)
def ray(h,pitch,fovy,pt):
 H=math.radians(h); P=math.radians(pitch); F=np.array((math.sin(H),math.cos(H))); R=np.array((F[1],-F[0]));f=384/math.tan(math.radians(fovy/2));x=(pt[0]-512)/f;y=(384-pt[1])/f;return F*(math.cos(P)-y*math.sin(P))+R*x, math.sin(P)+y*math.cos(P)
for i,h,pitch,east,west in [(0,180,20,(490,179),(887,198)),(1,180,20,(362,176),(750,199)),(5,160,5,(194,106),(535,29))]:
 de,ze=ray(h,pitch,75,east);dw,zw=ray(h,pitch,75,west);q=(dw/zw-de/ze)
 z=T@q/(q@q);cam=NE-z*de/ze;print(i,'top delta',z,'top absolute',z+2.32,'cam',cam,'closure',np.linalg.norm(T-z*q),'norm height',L/np.linalg.norm(q)+2.32)
