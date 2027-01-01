"""Photo-based scale estimates, not surveying. No Blender changes."""
import math
NE=(33.689,321.976); NW=(-101.435,319.780); SW=(-101.092,304.959)
ZROOF=27.8; CAMERA_H=2.32
# Requested heading, vertical FOV, pitch=13deg. Pixel observations at 1024x768.
# nw is roof corner at north/west wall junction; red_n is visible north
# glazing-to-red brick transition near upper course; far is end of exposed
# brick plane, not presumed SW whole-footprint corner.
VIEWS=[
 ("new13-175",175,75,(738,85),(648,83),None,None,None),
 ("new14-150",150,75,(634,67),(555,91),None,None,None),
 ("west145",145,75,(515,129),(438,155),(570,176),(532,203),(552,218)),
 ("zoom16-130",130,48,(459,98),(395,135),(568,147),(496,186),(530,196)),
 ("zoom17-115",115,48,(553,178),(512,204),(654,192),(588,247),(621,254)),
]
ROWS17=[(587,217),(587,248),(589,279),(590,309),(591,342),(593,376),
 (594,411),(595,445),(597,480),(598,514),(599,550)]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def unit(a):return tuple(x/math.hypot(*a) for x in a)
def scale(a,b):return tuple(x*b for x in a)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def compute(view):
 name,heading,fovy,nw,red_n,far,w1,w2=view
 F=(math.sin(math.radians(heading)),math.cos(math.radians(heading)))
 R=(F[1],-F[0]);P=math.radians(13)
 frac=384/math.tan(math.radians(fovy/2))
 def ray(uv):
  x=(uv[0]-512)/frac;q=(384-uv[1])/frac
  return add(scale(F,math.cos(P)-q*math.sin(P)),scale(R,x)),math.sin(P)+q*math.cos(P)
 d,up=ray(nw); cam=sub(NW,scale(d,(ZROOF-CAMERA_H)/up))
 def axis(point,target):
  t=unit(sub(target,NW)); n=(-t[1],t[0]);d,up=ray(point)
  q=dot(sub(NW,cam),n)/dot(d,n)
  hit=add(cam,scale(d,q))
  return dot(sub(hit,NW),t),CAMERA_H+q*up
 print(name,'camera approx',tuple(round(x,2) for x in cam),'north red width',round(axis(red_n,NE)[0],2))
 if far:
  depth,h=axis(far,SW);print('  exposed west brick depth',round(depth,2),'estimated edge z',round(h,2),
                               'axis positions',tuple(round(axis(w,SW)[0],2) for w in (w1,w2)))
 if name=='zoom17-115':
  print('  eleven visible nominal window centres (u,z)',[tuple(round(v,2) for v in axis(row,SW)) for row in ROWS17])
for v in VIEWS:compute(v)
print('Full model west footprint edge m',math.dist(NW,SW))
