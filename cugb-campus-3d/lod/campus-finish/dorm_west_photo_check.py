"""Nominal widths from two independent official cube faces, sensitivity not a field survey."""
import math,random
# 2500px -> 1000px thumbnails, horizon ~500. Locally level pavement
# and same horizontal pixel row; use x displacement along world cross-lane
# given known panorama north and face direction.
OBS=(('114/b',28.65,550,132,345),('114/b',28.65,560,104,370),
     ('096/l',208.01,550,77,270),('096/l',208.01,560,35,282))
def sample(h,beta,y,x0,x1,horizon):return h*(x1-x0)/(y-horizon)*abs(math.cos(math.radians(beta)))
def main():
    r=random.Random(915)
    for name,beta,y,x0,x1 in OBS:
        sims=sorted(sample(r.uniform(1.45,1.70),beta+r.uniform(-3,3),y+r.uniform(-3,3),x0+r.uniform(-8,8),x1+r.uniform(-8,8),500+r.uniform(-2,2)) for _ in range(4096))
        print(name,y,'nominal',round(sample(1.55,beta,y,x0,x1,500),3),'5/50/95',*[round(sims[int((len(sims)-1)*q)],3) for q in (.05,.5,.95)])
if __name__=='__main__':main()
