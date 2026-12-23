"""Reproducible manual-pixel sensitivity, original 074/b 2500px cubemap.

This is not camera calibration or photogrammetric ground truth. Source
photos are not distributed. The far north curb is short/partly shadowed;
both the horizon and camera height are explicitly assumptions.
"""
import numpy as np
S=np.array([(2450,2100),(2200,1992),(2000,1905),(1700,1780),
            (1500,1690),(1200,1565),(1000,1482),(800,1395)],float)
N=np.array([(0,1365),(60,1350),(130,1328),(190,1310)],float)

def width(s,n,horizon):
    def ground(p):
        return np.c_[(p[:,0]-1250)/(p[:,1]-horizon),1250/(p[:,1]-horizon)]
    x,y=ground(s),ground(n);c=x.mean(0)
    _,_,v=np.linalg.svd(x-c)
    normal=v[1]*np.sign(v[1,0])
    return np.median(x@normal)-np.median(y@normal)

if __name__=='__main__':
    for h in (1242,1250,1258):
        w=width(S,N,h);print(h,round(w,5),round(1.43*w,3),round(1.70*w,3))
    rng=np.random.default_rng(20261224);out=[]
    for _ in range(4096):
        h=1250+rng.uniform(-8,8);z=rng.uniform(1.43,1.70)
        out.append(width(S+rng.uniform(-4,4,S.shape),N+rng.uniform(-4,4,N.shape),h)*z)
    print('assumption_sensitivity_m',np.round(np.quantile(out,[0,.05,.5,.95,1]),3))
