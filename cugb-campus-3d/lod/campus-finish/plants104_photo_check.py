"""Model fit of visible flanking stone beds; camera from independent 104 road check."""
from southspur104_photo_check import solve,ground,pct,ANCHORS
import random
# hand read bottom edge of nearby panel/pier, not upper soil edge
PICKS=(("south east stone end",218.05,590,640),("south near pier",218.05,655,643),("south other pier",218.05,710,649),
       ("north front end",308.05,790,619),("north far wall bottom",308.05,535,568),("north near pier",308.05,830,600))
if __name__=="__main__":
 p,a,u=ANCHORS["104"];c=solve(p,a,u);print("104 camera nominal",c)
 for n,aa,uu,vv in PICKS:print(n,tuple(round(v,3)for v in ground(c,aa,uu,vv)))
 rng=random.Random(104338);out={n:[]for n,*_ in PICKS}
 for _ in range(4096):
  q=tuple(tuple(v+rng.uniform(-.25,.25)for v in p0)for p0 in p);offset=rng.uniform(-1.5,1.5);height=rng.uniform(1.45,1.70)
  cc=solve(q,[v+offset for v in a],[v+rng.uniform(-8,8)for v in u])
  for n,aa,uu,vv in PICKS:out[n].append(ground(cc,aa+offset,uu+rng.uniform(-7,7),vv+rng.uniform(-5,5),height))
 for n,vals in out.items():print(n,pct([v[0]for v in vals]),pct([v[1]for v in vals]))
