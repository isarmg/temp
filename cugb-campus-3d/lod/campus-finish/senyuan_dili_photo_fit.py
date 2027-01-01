"""Illustrative 011/r rectilinear cube face ground fit, not survey or confidence interval.
Input points were read in the 1300 px resample (ratio from original 2500 px).
"""
import random,math,statistics
R=random.Random(6664907)
results=[]
for _ in range(4096):
    H=R.uniform(1.45,1.70);c=650+R.uniform(-3,3);f=650
    # approximate curb tangent break and bottom centre of plinth
    ax=660+R.uniform(-10,10);ay=890+R.uniform(-10,10)
    bx=570+R.uniform(-12,12);by=774+R.uniform(-10,10)
    van=40+R.uniform(-65,65)
    def ray(u,v):return H*(u-c)/(v-c),H*f/(v-c)
    A=ray(ax,ay);B=ray(bx,by);sx=B[0]-A[0];fw=B[1]-A[1]
    q=(van-c)/f;norm=math.hypot(q,1.);N=(q/norm,1/norm);E=(N[1],-N[0])
    east=sx*E[0]+fw*E[1];north=sx*N[0]+fw*N[1]
    # Rounded curb is not exactly the original square grass vertex.
    east+=R.uniform(.15,.55);north+=R.uniform(.25,.80)
    r=(east,north)
    results.append(r)
for i,name in enumerate(('east','north')):
    arr=sorted(p[i]for p in results)
    print(name,*(round(arr[round((len(arr)-1)*p)],3)for p in (.05,.5,.95)))
