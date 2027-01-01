"""Photo-plane estimates for B038 north-west white window-belt gap only.
Screenspace picks at publicly accessible 1024x768 image. No model edits."""
import math
NW=(-101.435,319.780);NE=(33.689,321.976)
L=math.dist(NW,NE);T=tuple((b-a)/L for a,b in zip(NE,NW));N=(T[1],-T[0])
ZROOF=27.8;H=2.32
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def scale(a,b):return tuple(x*b for x in a)
def ray(head,fovy,pitch,uv):
    f=384/math.tan(math.radians(fovy/2));h=math.radians(head);p=math.radians(pitch)
    F=(math.sin(h),math.cos(h));R=(math.cos(h),-math.sin(h))
    x=(uv[0]-512)/f;q=(384-uv[1])/f
    return add(scale(F,math.cos(p)-q*math.sin(p)),scale(R,x)),math.sin(p)+q*math.cos(p)
def camera(head,fovy,pitch,nw):
    d,z=ray(head,fovy,pitch,nw)
    return sub(NW,scale(d,(ZROOF-H)/z))
def inv(cam,head,fovy,pitch,uv):
    d,z=ray(head,fovy,pitch,uv);s=dot(sub(NE,cam),N)/dot(d,N)
    hit=add(cam,scale(d,s))
    return dot(sub(hit,NE),T),H+s*z
C13=camera(175,75,13,(738,85))
C14=camera(150,75,13,(634,67))
def show(title,camera,head,fovy,pitch,picks):
    out=[inv(camera,head,fovy,pitch,uv) for uv in picks]
    print(title,[tuple(round(t,3) for t in q) for q in out])
    return out
show("station13 east/west white band bounds near two rows",
     C13,175,55,8,[(132,240),(775,251),(110,433),(774,447)])
show("station14 independent east/west bounds near two rows",
     C14,155,55,8,[(88,301),(513,248),(74,442),(510,437)])
for name,xs,y0 in (("station13 clear left panes",[155,179,205,231,257,283,307],242),
                    ("station13 clear middle panes",[378,404,430,456,483,509,535,559,585,610,636,661,688],246)):
    res=show(name,C13,175,55,8,[(x,y0) for x in xs])
    print("mean pane interval",(res[-1][0]-res[0][0])/(len(res)-1))
# enlarged inspection crop 165,270 at 3x scale, hand-traced actual distinct
# metal mullion line positions in one visible clear window row; irregular spacing.
xs=[265,305,359,404,452,514,563,610,666,721,742,793,835,883,934,982]
res=show("station14 clear side panes",C14,155,55,8,[(165+x/3,270+(233-.1*x)/3) for x in xs])
print("mean pane interval",(res[-1][0]-res[0][0])/(len(res)-1))
rows13=show("station13 ten complete upper strip centres (top down)",
 C13,175,75,13,[(570,z) for z in (123,155,189,224,258,294,333,375,419,463)])
show("possible extra uppermost strip (above nominal base roof)",C13,175,75,13,[(570,92)])
show("station14 eight complete visible lower strip centres (top down)",
 C14,155,55,8,[(440,z) for z in (45,100,156,211,267,319,375,434)])
old=[2.63+2.44*i+(1.025+2.13)/2 for i in range(10)]
print("legacy north glass centres bottom up", [round(x,3) for x in old])
print("photo13 minus legacy z",[round(a[1]-b,3) for a,b in zip(reversed(rows13),old)])
print("existing gap [u105, uL-6.90]",105,L-6.90,"length",L-6.90-105)
print("nominal 26 window panes pitch",(L-6.90-105)/26)
