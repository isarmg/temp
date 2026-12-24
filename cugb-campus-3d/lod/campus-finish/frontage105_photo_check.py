"""Hand-read curb feet from two actual official cube panoramas, local width."""
import math,random
from southspur104_photo_check import ground,pct
# 1000x1000 reduced coordinates; center headings from official index north.
# Width projection uses model plaza road normal rather than camera axis.
SLOPE=.01882
PICKS=(("105/f-b opposite faces",28.70,500,810,208.70,500,892),
       ("106/r medium left/right curb feet",117.51,60,650,117.51,480,650),
       ("106/r near left/right curb feet",117.51,8,700,117.51,604,700),
       ("106/r distant curb feet uncertain",117.51,111,600,117.51,360,600))
def width(a,u,v,b,u1,v1,h=1.55,offset=0):
    p=ground((0,0),a+offset,u,v,h);q=ground((0,0),b+offset,u1,v1,h)
    return abs((p[1]-q[1])-SLOPE*(p[0]-q[0]))/math.sqrt(1+SLOPE*SLOPE)
if __name__=="__main__":
    rng=random.Random(105106)
    for name,a,u,v,b,u1,v1 in PICKS:
        n=width(a,u,v,b,u1,v1);sim=[]
        for _ in range(4096):
            sim.append(width(a,u+rng.uniform(-8,8),v+rng.uniform(-6,6),
                             b,u1+rng.uniform(-8,8),v1+rng.uniform(-6,6),
                             rng.uniform(1.45,1.70),rng.uniform(-1.5,1.5)))
        print(name,"nominal",round(n,3),"sensitivity 5/50/95",pct(sim))
