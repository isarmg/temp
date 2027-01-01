"""Independent registration of the conservative central north-inner B021 roof relief.
Coordinate picks use visually identifiable outer northern roof edge, not ground.
2x display only. Relative height / perspective cause registration uncertainty.
"""
import math
CASES={
49999:((686,244),(1066,231),((799,310),(987,305),(987,360),(799,365))),
41468:((690,380),(1069,366),((854,465),(987,460),(987,528),(854,531))),
34007:((511,369),(895,350),((638,452),(815,446),(815,513),(638,517))),
12718:((612,321),(999,311),((814,407),(951,402),(964,459),(817,464)))}
a,b=(51.020,317.353),(96.280,317.651)
L=math.dist(a,b)
boxes=[]
for ver,(p,q,ps) in CASES.items():
 dx,dy=q[0]-p[0],q[1]-p[1];l=math.hypot(dx,dy)
 u,v=zip(*[((dx*(x-p[0])+dy*(y-p[1]))*L/l**2,(-dy*(x-p[0])+dx*(y-p[1]))*L/l**2) for x,y in ps])
 box=min(u),max(u),min(v),max(v);boxes.append(box)
 print(ver,tuple(round(t,3) for t in box))
overlap=max(x[0] for x in boxes),min(x[1] for x in boxes),max(x[2] for x in boxes),min(x[3] for x in boxes)
print('bounding-range overlap',tuple(round(x,3) for x in overlap))
print('conservative body',23.8,34.2,11.3,14.5)
assert overlap[0]<23.8<34.2<overlap[1] and overlap[2]<11.3<14.5<overlap[3]
