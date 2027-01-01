import math
SW=(355.634,281.509);SE=(447.828,284.473);NW=(354.819,306.534)
L=math.dist(SW,SE);E=tuple((b-a)/L for a,b in zip(SW,SE))
W=.15*L;A=tuple(a+.85*L*b for a,b in zip(NW,E));B=tuple(a+L*b for a,b in zip(NW,E));N=(-E[1],E[0]);Z=13.25;H=2.32
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def scale(a,b):return tuple(x*b for x in a)
def ray(head,uv):
 f=384/math.tan(math.radians(40/2));h=math.radians(head);p=math.radians(7)
 F=(math.sin(h),math.cos(h));R=(math.cos(h),-math.sin(h));x=(uv[0]-512)/f;q=(384-uv[1])/f
 return add(scale(F,math.cos(p)-q*math.sin(p)),scale(R,x)),math.sin(p)+q*math.cos(p)
def camera(h,uv,a):
 d,z=ray(h,uv);return sub(a,scale(d,(Z-H)/z))
def inv(c,h,uv):
 d,z=ray(h,uv);s=dot(sub(A,c),N)/dot(d,N)
 return dot(sub(add(c,scale(d,s)),A),E),H+s*z
# E/W corners of same NW shoulder, not exterior west side.
for name,h,e,w,band,pts in (
 ('station1',175,(449,280),(647,280),((485,348),(573,348)),((501,339),(529,339),(558,338),(501,385),(529,386),(558,385))),
 ('station2',164,(420,286),(648,279),((489,346),(567,344)),((503,334),(529,334),(554,333),(503,383),(529,381),(554,380))),
 ('station3',156,(425,304),(620,289),((488,349),(559,346)),((497,345),(521,344),(548,343),(497,394),(521,392),(548,390))),
 ('station4',148,(430,315),(595,296),((480,350),(548,347)),((492,353),(517,351),(540,350),(492,400),(517,397),(540,395)))):
 c1=camera(h,e,B);c2=camera(h,w,A);c=tuple((a+b)/2 for a,b in zip(c1,c2))
 ue,_=inv(c,h,e);uw,_=inv(c,h,w)
 def rr(p):
  u,z=inv(c,h,p);return (round(W*(u-uw)/(ue-uw),2),round(z,2))
 print(name,'camera disparity',round(math.dist(c1,c2),2),'band',list(map(rr,band)),'windows',list(map(rr,pts)))
print('width',W,'face',A,B)
