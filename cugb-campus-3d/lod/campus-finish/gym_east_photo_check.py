"""Manual two-line camera sensitivity for source 112/l, no survey claim."""
import numpy as np
A=np.array([(12,1802),(50,1750),(88,1700),(120,1650),(157,1600),
            (195,1550),(233,1500),(265,1450)],float)
B=np.array([(2490,2101),(2350,2051),(2210,2001),(2080,1951),(1940,1900)],float)
def width(a,b,h):
    def ground(p):return np.c_[(p[:,0]-1250)/(p[:,1]-h),1250/(p[:,1]-h)]
    a,b=ground(a),ground(b);c=a.mean(0);_,_,v=np.linalg.svd(a-c);p=v[1]*np.sign(v[1,0])
    return np.median(b@p)-np.median(a@p)
if __name__=='__main__':
    for h in (1242,1250,1258):
        w=width(A,B,h);print(h,round(w,5),round(w*1.43,3),round(w*1.7,3))
    rng=np.random.default_rng(20261224);a=[]
    for _ in range(4096):
        a.append(width(A+rng.uniform(-4,4,A.shape),B+rng.uniform(-4,4,B.shape),1250+rng.uniform(-8,8))*rng.uniform(1.43,1.70))
    print('assumption sensitivity 5/50/95%',np.round(np.quantile(a,[.05,.5,.95]),3))
