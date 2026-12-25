"""Reproducible NOT-survey perspective bounds for 098 stone beds and failed B036 ramp registration."""
from northroad098_photo_check import plane,solve,CORNERS,ANGLES,PIX,pct
import math,random
C98=solve(CORNERS,ANGLES,PIX)
B036=(-51.343,221.964)
B014=(.710,226.507)
L=math.hypot(49.258,.490);V=(-49.258/L,-.490/L);N=(V[1],-V[0])
def local(p):return tuple(sum((p[i]-B036[i])*k[i]for i in (0,1))for k in (V,N))
def ramp(corner,pix,h,heading=124.37):
    off=plane((0,0),heading,*corner,h)
    c=tuple(B036[i]-off[i]for i in (0,1))
    return local(plane(c,heading,*pix,h))
def wall_height(vbase,vtop,h):return h*(1-(vtop-500)/(vbase-500))
def main():
    print("098 nominal",C98)
    print("east front outer foot",plane(C98,211.34,460,564,1.55),plane(C98,211.34,624,553,1.55))
    print("east front near wall top rise relative local ground",wall_height(564,527,1.55),wall_height(553,523,1.55))
    print("099 nominal B036 NE/B014 NW corner bearings",solve((B036,B014),(209.19,119.19),(894,439)))
    print("100 ramp nominal lower",ramp((1565/2.5,1373/2.5),(1747/2.5,1431/2.5),1.55))
    print("100 ramp nominal upper foot (partly obscured)",ramp((1565/2.5,1373/2.5),(2415/2.5,1535/2.5),1.55))
    rng=random.Random(980319);hgt=[];lower=[];upper=[];east_width=[]
    for q in range(4096):
        h=rng.uniform(1.45,1.70)
        hgt.extend(wall_height(b+rng.uniform(-3,3),t+rng.uniform(-3,3),h)for b,t in ((564,527),(553,523)))
        pp=[plane(C98,211.34+rng.uniform(-1.5,1.5),u+rng.uniform(-7,7),v+rng.uniform(-4,4),h)for u,v in ((460,564),(624,553))]
        east_width.append(abs(pp[0][0]-pp[1][0]))
        c=(rng.uniform(1550,1585)/2.5,rng.uniform(1368,1377)/2.5);heading=124.37+rng.uniform(-1.5,1.5)
        lower.append(ramp(c,((1747+rng.uniform(-10,10))/2.5,(1431+rng.uniform(-8,8))/2.5),h,heading)[0])
        upper.append(ramp(c,((2415+rng.uniform(-12,12))/2.5,rng.uniform(1510,1550)/2.5),h,heading)[0])
    for n,v in (("east visible front width m",east_width),("wall rise m",hgt),("ramp lower local u m",lower),("ramp obscured upper-foot local u m",upper)):
        print(n,pct(v))
    print("Original north steps actual u [3.755,16.245]; east-side fit not resolved. Do not model ramp until entrance registration corrected.")
if __name__=="__main__":main()
