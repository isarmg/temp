import math
NE=(33.689,321.976);NW=(-101.435,319.780);ZROOF=27.5;H=2.32
views=[('4-210',210,(488,112),(568,144),[(507,146),(542,163),(570,176)],(826,413)),('5-190',190,(489,67),(603,87),[(515,101),(558,110),(596,120)],(1000,359)),('5-210',210,(307,39),(425,84),[(333,79),(378,101),(414,119)],(720,400)),('7-175',175,(151,58),(270,57),[(165,84),(207,84),(246,84)],(708,296))]
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def scale(a,b):return tuple(x*b for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def unit(a):return scale(a,1/math.hypot(*a))
t=unit(sub(NW,NE));n=(t[1],-t[0])
for name,head,anchor,wall,cols,first in views:
 F=(math.sin(math.radians(head)),math.cos(math.radians(head)));R=(F[1],-F[0]);P=math.radians(13);f=384/math.tan(math.radians(65/2))
 def ray(p):
  x=(p[0]-512)/f;q=(384-p[1])/f;return add(scale(F,math.cos(P)-q*math.sin(P)),scale(R,x)),math.sin(P)+q*math.cos(P)
 d,z=ray(anchor);cam=sub(NE,scale(d,(ZROOF-H)/z))
 def hit(p):
  d,z=ray(p);k=dot(sub(NE,cam),n)/dot(d,n);return dot(sub(add(cam,scale(d,k)),NE),t),H+k*z
 print(name,'cam',tuple(round(x,2) for x in cam),'red width',tuple(round(x,2) for x in hit(wall)),'cols',[tuple(round(x,2) for x in hit(c)) for c in cols],'first brick outer',tuple(round(x,2) for x in hit(first)))
 if name=='7-175':
  print('red centers', [tuple(round(x,2) for x in hit(p)) for p in [(161,84),(153,119),(147,156),(141,193),(136,231),(131,265),(124,304),(116,345),(110,386),(103,432),(96,477)]])
  print('grey centers', [tuple(round(x,2) for x in hit(p)) for p in [(500,64),(500,101),(500,139),(500,174),(500,211),(500,251),(500,293),(500,336),(500,381),(500,426),(500,479)]])
