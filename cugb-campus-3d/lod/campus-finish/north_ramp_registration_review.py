"""B036 north re-registration research, NOT an as-built survey.
The portal and ramp are real, but multiple absolute anchors disagree.
Do not feed these candidate poses directly to a modeling script.
"""
import math,random
from northroad098_photo_check import direction,solve,pct,plane
from northbeds098_photo_check import local,B036
# Re-pick close-up 1100² resample points, converted to 1000².
B030_SW=(-96.134,240.133);B030_SE=(-75.208,240.233)
def intersection(c,heading,x,d):
 r=direction(heading,x/1.1);u0,d0=local(c);u1,d1=local((c[0]+r[0],c[1]+r[1]));t=(d-d0)/(d1-d0);return u0+t*(u1-u0)
# Vanishing points from wall horizontal top/bottom support actual heading
# around 122 degrees; not exact pitch or camera survey.
def station100(h=122.10,pts=(382,886)):return solve((B030_SW,B030_SE),(h+180,h+180),pts)
def station101(h=121.69,pts=(600/1.1,833/1.1)):return solve((B030_SW,B030_SE),(h+180,h-90),pts)
def station99(h=209.19,pts=(894,439)):return solve((B036,(.710,226.507)),(h,h-90),pts)
def estimates(i,h,c):
 if i==100:a=[('ramp lower',h,768,1.25),('ramp upper',h,1062,1.25),('east jamb',h,1083,.25),('west jamb',h+90,555,.25)]
 elif i==101:a=[('ramp lower',h,471,1.25),('ramp upper',h,510,1.25),('east jamb',h,511,.25),('west jamb',h,639,.25)]
 else:a=[('ramp lower',h,1063,1.25),('west jamb',h+90,55,.25)]
 return {n:intersection(c,head,x,d)for n,head,x,d in a}
if __name__=='__main__':
 for i,h,fn in ((100,122.10,station100),(101,121.69,station101),(99,209.19,station99)):
  print(i,'station',fn(h),'local u targets',estimates(i,h,fn(h)))
 print('AS-BUILT UNKNOWN: 100 and 101 approximate western jamb positions differ by >4m, despite near agreement in width; prior 100/l single near-pier anchor was not proven outer NE corner.')
