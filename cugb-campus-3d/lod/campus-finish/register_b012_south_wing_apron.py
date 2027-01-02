"""Check B012 south outer-wing correction from the two adjacent 075 cube faces."""
import math as m
H=1.62;f=1250;cx=cy=1250
A=(206.849,281.572);B=(227.915,282.005)
vanish=3363
theta=m.atan2(B[1]-A[1],B[0]-A[0])+m.atan2(vanish-cx,f)
def rel(t,x,y):
 F=(m.cos(t),m.sin(t));R=(F[1],-F[0])
 depth=H*f/(y-cy);right=depth*(x-cx)/f
 return tuple(depth*F[i]+right*R[i] for i in (0,1))
p=rel(theta,1760,1640);cam=(A[0]-p[0],A[1]-p[1])
print("estimated_station",cam)
for x,y in [(1980,1723),(2000,1725),(2500,1568),(2400,1596),(2200,1654),(2100,1693),(2500,1460),(2380,1487)]:
 q=rel(theta,x,y);print("075b",x,y,tuple(cam[i]+q[i] for i in (0,1)))
q=rel(theta-m.pi/2,264,1356);p=tuple(cam[i]+q[i] for i in (0,1));print("075l visible far corner",p,"old outer",B,"residual",m.dist(p,B))
