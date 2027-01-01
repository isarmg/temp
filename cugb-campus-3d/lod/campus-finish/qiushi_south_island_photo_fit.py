"""Model-only projection of 2023 cube-face 010 using adjacent real SE wall corner.
The sensitivity spread is not field accuracy nor a confidence interval.
"""
import math,random
rng=random.Random(2901)
def dir(heading):
 a=math.radians(heading);return math.sin(a),math.cos(a)
def point(p,h,heading):
 a,b=dir(heading);c,d=dir(heading+90)
 u,v=p;f=600.;fwd=f*h/(v-600.);right=(u-600.)/f*fwd
 return a*fwd+c*right,b*fwd+d*right
series={'corner_ne':[],'corner_nw':[],'lamp':[],'far_east':[]}
for i in range(4096):
 eye=rng.uniform(1.45,1.75);north=rng.uniform(-125.4,-123.4)
 # Existing base fascia top ~3.50–3.65m, same visible SE corner, viewed on b.
 u=rng.uniform(594,605);v=rng.uniform(420,437);belt=rng.uniform(3.50,3.65)
 dx,dy=point((u,v),eye-belt,180-north)
 cx=rng.uniform(287.45,287.87)-dx;cy=rng.uniform(162.86,163.30)-dy
 for k,(px,py,tol) in {'corner_ne':(58,908,5),'corner_nw':(795,751,6),'lamp':(250,748,8),'far_east':(156,651,8)}.items():
  x,y=point((px+rng.uniform(-tol,tol),py+rng.uniform(-tol,tol)),eye,90-north)
  series[k].append((x+cx,y+cy))
for k in series:
 print(k,[[round(sorted(p[j]for p in series[k])[int(q*(len(series[k])-1))],2)for q in (.05,.5,.95)]for j in (0,1)])
