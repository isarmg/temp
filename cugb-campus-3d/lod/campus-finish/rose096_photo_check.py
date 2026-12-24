"""Reproducible bearing intersection and pixel-ground sensitivity, not survey."""
import math,random,statistics
C=500.
P=(32.093,245.822);Q=(31.291,227.424)
def unit(a):return math.sin(math.radians(a)),math.cos(math.radians(a))
def intersect(p,q,a,b):
    u,v=unit(a),unit(b);dx,dy=p[0]-q[0],p[1]-q[1]
    det=u[0]*(-v[1])-u[1]*(-v[0]);t=(dx*(-v[1])-dy*(-v[0]))/det
    return p[0]-t*u[0],p[1]-t*u[1]
def angle(face,x):return face+math.degrees(math.atan((x-C)/C))
def ground(c,face,px,py,h):
    u,v=unit(face),unit(face+90);k=h/(py-C)
    return tuple(c[i]+k*(C*u[i]+(px-C)*v[i]) for i in (0,1))
def quant(v,p):
    z=sorted(v);return round(z[round((len(z)-1)*p)],3)
def main():
    c=intersect(P,Q,angle(298.01,770),angle(208.01,455))
    print('096 bearing intersection nominal',c)
    # grid in scaled 1000x1000 cube image, manual lower stone contact pixels
    marks={'box1 r visible corner':(28.01,827,760),'box1 b other corner':(118.01,90,823),
           'box2 r front corner':(28.01,846,658),'box3 r front corner':(28.01,771,598),
           'curve b east visible end':(118.01,575,550),'curve b near center':(118.01,870,598),
           'curve b south visible arc':(118.01,985,582)}
    for k,(a,x,y) in marks.items():print(k,tuple(round(v,2) for v in ground(c,a,x,y,1.55)))
    rng=random.Random(9664822);cs=[];g={k:[] for k in marks}
    for _ in range(4096):
        north=rng.uniform(-1.5,1.5);p=tuple(t+rng.uniform(-.25,.25) for t in P);q=tuple(t+rng.uniform(-.25,.25) for t in Q)
        c=intersect(p,q,angle(298.01+north,770+rng.uniform(-8,8)),angle(208.01+north,455+rng.uniform(-8,8)));cs.append(c)
        h=rng.uniform(1.45,1.70)
        for k,(a,x,y) in marks.items():g[k].append(ground(c,a+north,x+rng.uniform(-7,7),y+rng.uniform(-4,4),h))
    for k,p in [('camera',cs),*g.items()]:print(k,'x5/50/95',*[quant([v[0] for v in p],t) for t in(.05,.5,.95)],'y5/50/95',*[quant([v[1] for v in p],t) for t in(.05,.5,.95)])
    # Near flowerbox wall face top y698, bottom y760, same physical edge.
    print('box height nominal',round(1.55*(760-698)/(760-500),3))
if __name__=='__main__':main()
