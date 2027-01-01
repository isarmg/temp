import math
SW=(355.634,281.509);SE=(447.828,284.473);NW=(354.819,306.534)
L=math.dist(SW,SE);E=tuple((b-a)/L for a,b in zip(SW,SE))
W=.15*L;A=NW;B=tuple(a+W*b for a,b in zip(NW,E));N=(-E[1],E[0]);Z=13.25;H=2.32
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def scale(a,b):return tuple(x*b for x in a)
def ray(head,uv):
 f=384/math.tan(math.radians(35/2));h=math.radians(head);p=math.radians(7)
 F=(math.sin(h),math.cos(h));R=(math.cos(h),-math.sin(h));x=(uv[0]-512)/f;q=(384-uv[1])/f
 return add(scale(F,math.cos(p)-q*math.sin(p)),scale(R,x)),math.sin(p)+q*math.cos(p)
def camera(h,uv,a):
 d,z=ray(h,uv);return sub(a,scale(d,(Z-H)/z))
def inv(c,h,uv):
 d,z=ray(h,uv);s=dot(sub(A,c),N)/dot(d,N)
 return dot(sub(add(c,scale(d,s)),A),E),H+s*z
# E/W corners of same NW shoulder, not exterior west side.
for name,h,e,w,band,pts in (
 ('station8',182,(446,258),(704,257),((519,343),(622,340)),((535,317),(570,316),(607,315),(535,392),(572,392),(608,389))),
 ('station10',166,(320,267),(551,257),((362,334),(461,330)),((378,317),(411,315),(447,313),(379,393),(413,391),(447,389),(380,465),(414,463),(447,461))),
 ('station11',160,(321,268),(578,249),((402,330),(495,325)),((417,318),(449,316),(479,314),(419,386),(450,384),(480,383),(419,465),(450,462),(481,459))),
 ('station12',155,(253,291),(478,273),((330,344),(413,337)),((342,335),(373,333),(402,331),(340,398),(369,396),(400,395),(340,465),(368,461),(400,460)))):
 c1=camera(h,e,B);c2=camera(h,w,A);c=tuple((a+b)/2 for a,b in zip(c1,c2))
 ue,_=inv(c,h,e);uw,_=inv(c,h,w)
 def rr(p):
  u,z=inv(c,h,p);return (round(W*(u-uw)/(ue-uw),2),round(z,2))
 print(name,'camera disparity',round(math.dist(c1,c2),2),'band',list(map(rr,band)),'windows',list(map(rr,pts)))
print('width',W,'face',A,B)
