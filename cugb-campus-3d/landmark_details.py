"""Editable landmark detail: official-photo visual cues, never surveyed dimensions."""
import math

def oriented_box(out,base,tangent,normal,s,z,d,w,h,th):
    x,y=base; u,v=tangent; a,b=normal
    cx=x+u*s+a*d;cy=y+v*s+b*d
    verts=[(cx+u*i*w/2+a*j*th/2,cy+v*i*w/2+b*j*th/2,z+k*h/2)
           for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    out.add(verts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])

class Batch:
    def __init__(self,mesh,root,group,mat):
        self.mesh=mesh;self.root=root;self.group=group;self.mat=mat;self.layers={}
    def part(self,key):
        if key not in self.layers:
            self.layers[key]=[[],[]]
        v,f=self.layers[key]
        class Part:
            def add(self,new,faces):
                base=len(v);v.extend(new);f.extend(tuple(base+i for i in face) for face in faces)
        return Part()
    def end(self,source):
        for key,(v,f) in self.layers.items():
            ob=self.mesh(self.root.name+" · "+key,v,f,self.group,[self.mat[key]])
            if ob:
                ob.parent=self.root
                ob["几何说明"]=source

def choose_face(ring,axis):
    found=[]
    for a,b in zip(ring,ring[1:]+ring[:1]):
        dx,dy=b[0]-a[0],b[1]-a[1]
        l=math.hypot(dx,dy)
        if l<3:continue
        u,v=dx/l,dy/l; n=(v,-u)
        found.append((l*max(.05,n[0]*axis[0]+n[1]*axis[1]),l,
            ((a[0]+b[0])/2,(a[1]+b[1])/2),(u,v),n))
    _,l,mid,u,n=max(found)
    return l,mid,u,n

def design(parent,b,ring,col,mat,mesh):
    r=b.get("landmarks",{}); mode=r.get("profile")
    if not mode:return
    B=Batch(mesh,parent,col,mat)
    base=b["base"]+.04
    h=b["height"]-b["base"]
    axis=(1,0) if mode in {"teaching_east","conference_portal"} else (0,-1)
    span,mid,u,n=choose_face(ring,axis)
    def stripe(k,s,z,w,h,dep=.28,d=.15):
        if w>.05 and h>.05:
            oriented_box(B.part(k),mid,u,n,s,base+z,d,w,h,dep)
    def wrapped(k,z,wheight,gap=.12):
        for p,q in zip(ring,ring[1:]+ring[:1]):
            dx,dy=q[0]-p[0],q[1]-p[1];l=math.hypot(dx,dy)
            if l<=.4:continue
            a=(dx/l,dy/l); b=(a[1],-a[0]);m=((p[0]+q[0])*.5,(p[1]+q[1])*.5)
            oriented_box(B.part(k),m,a,b,0,base+z,gap,l,wheight,.19+gap)
    def stairs(k,width,steps=5):
        for i in range(steps):
            dz=(steps-i)*.17
            stripe(k,0,dz/2,width,dz,dep=.37,d=.28+i*.36)
    def portal(width,scale=1):
        stripe("charcoal",0,1.9*scale,width,3.8*scale,.36,.17)
        stripe("trim",0,3.9*scale,width+1.55,.45,.36+1.95,1.25)
        for q in (-1,1):
            stripe("trim",q*width*.45,1.7*scale,.48,3.4*scale,.46,2.09)
        stairs("trim",width+.5)
    if mode=="gym_vault":
        _,A,C=max((math.hypot(q[0]-p[0],q[1]-p[1]),p,q)
                  for p,q in zip(ring,ring[1:]+ring[:1]))
        l=math.hypot(C[0]-A[0],C[1]-A[1]); U=((C[0]-A[0])/l,(C[1]-A[1])/l);V=(-U[1],U[0])
        ux=[p[0]*U[0]+p[1]*U[1] for p in ring]
        vy=[p[0]*V[0]+p[1]*V[1] for p in ring]
        a,c=min(ux),max(ux); d,e=min(vy),max(vy)
        rise=min(h*.34,5.4); roof=base+h-rise
        def tx(s,t,z):return (U[0]*s+V[0]*t,U[1]*s+V[1]*t,z)
        def arch(x,k=0):
            return roof+rise*math.sqrt(max(0,1-x*x))+k
        m=22
        ts=[(-1+2*i/m) for i in range(m+1)]
        coords=[(d+(e-d)*(f+1)/2,arch(f)) for f in ts]
        verts=[tx(s,t,z) for s in (a,c) for t,z in coords]
        B.part("gym_silver").add(verts,[(i,i+m+1,i+m+2,i+1) for i in range(m)])
        for s in (a,c):
            for j in range(m):
                p0,p1=coords[j],coords[j+1]
                B.part("gym_silver").add([tx(s,p0[0],roof),tx(s,p1[0],roof),tx(s,p1[0],p1[1]),tx(s,p0[0],p0[1])],[(0,1,2,3)])
        for i in range(1,11):
            s=a+(c-a)*i/11
            vs=[tx(s+delta,t,z+.05) for delta in (-.17,.17) for t,z in coords]
            B.part("trim").add(vs,[(j,j+1,j+1+m+1,j+m+1) for j in range(m)])
        wrapped("glass",h-rise-2.9,3.8,.18)
        for j in range(-4,5):
            stripe("trim",j*span/10,3.9,.36,7.8,.43,.38)
    elif mode=="curtain_bow":
        width=span*.63;rise=min(h*.32,4.9);top=base+h*.76
        def p(s,d,z):
            return(mid[0]+u[0]*s+n[0]*d,mid[1]+u[1]*s+n[1]*d,z)
        for i in range(17):
            f,g=i/17,(i+1)/17
            l,q=(f-.5)*width,(g-.5)*width
            d0=2.7+2.2*math.sin(math.pi*f);d1=2.7+2.2*math.sin(math.pi*g)
            vs=[p(l,d0,top-rise),p(q,d1,top-rise),p(q,d1,top),p(l,d0,top)]
            B.part("glass").add(vs,[(0,1,2,3)])
            B.part("research").add([p(l,0,top),p(q,0,top),vs[2],vs[3]],[(0,1,2,3)])
            B.part("trim").add([p(l,d0+.12,top-rise-.31),p(q,d1+.12,top-rise-.31),vs[1],vs[0]],[(0,1,2,3)])
            if i%2==0:stripe("trim",l,top-base-rise*.5,.11,rise,.18,d0+.05)
        for j in range(-3,4):
            stripe("warm",j*width/7,2.2,.38,4.4,.42,3.03)
        stairs("trim",width*.78,6)
    elif mode=="teaching_east":
        wrapped("trim",h-.42,.65)
        for j in range(-4,5):
            stripe("brick",j*span*.103,h*.51,.59,h*.89,.36,.23)
        portal(span*.26,1.0)
        stripe("trim",0,h*.95,span*.67,1.25,.37,.5)
    elif mode=="teaching_brick":
        wrapped("trim",h-.47,.63)
        for j in range(-5,6):
            stripe("brick",j*span*.083,h*.49,.56,h*.85,.34,.23)
        portal(min(12.5,span*.27),.78)
    elif mode=="research_pier":
        wrapped("chalk",min(h*.095,4.4),min(h*.165,8),.19)
        stripe("glass",span*.24,h*.57,span*.11,h*.77,.32,.27)
        for j in range(4):
            stripe("trim",span*(j-1.5)*.035+span*.24,h*.57,.085,h*.75,.34,.47)
        portal(min(12,span*.28),1.08)
    elif mode=="teaching_gray":
        wrapped("brick",1.24,2.48,.25)
        for j in (-1,1):
            stripe("chalk",j*span*.438,h*.50,span*.075,h*.86,.42,.28)
        portal(min(14,span*.52),.87)
    elif mode=="stepped_gray":
        wrapped("research",h*.75,h*.42,.28)
        wrapped("trim",h*.52,.67,.34)
        # Upper glass strip stays separate and editable.
        for i in range(-5,6):
            stripe("glass",i*span*.075,h*.76,span*.046,h*.32,.22,.36)
        portal(min(10,span*.36),.8)
    elif mode=="conference_portal":
        width=span*.59; depth=max(5,min(h*.42,24));midz=depth*.69
        stripe("glass",0,midz,width,depth,.17,.19)
        stripe("cream",0,midz+depth*.55,width+2.2,.81,.49,.52)
        for q in (-1,1):
            stripe("cream",q*(width/2+.48),midz,1.02,depth+1.05,.5,.49)
        portal(width*.64,1.12)
    elif mode=="admin_grid":
        wrapped("charcoal",1.5,3,.27)
        for j in (-1,1):
            stripe("trim",j*span*.21,h*.43,.39,h*.62,.35,.24)
        portal(min(11,span*.37),.75)
    elif mode=="dorm_warm":
        wrapped("trim",h-.51,.62,.16)
        for i in (-1,1):
            stripe("trim",i*span*.23,h*.52,span*.06,h*.88,.26,.29)
        for k in (h*.22,h*.47,h*.72):
            stripe("trim",0,k,span*.83,.33,.29,.29)
    elif mode=="dining":
        stripe("brick",span*.39,h*.52,span*.12,h*.83,.52,.33)
        stripe("glass",0,h*.54,span*.64,h*.57,.18,.16)
        for i in range(-3,4):
            stripe("trim",i*span*.083,h*.55,.37,h*.61,.24,.31)
        portal(min(12,span*.30),.82)
    B.end(r["note"])

def east_gate(p,col,mat,mesh):
    x,y=(p["x"],p["y"])
    parent=mesh("东门 · 弧形石柱列（校方照片示意）",[(x,y,0),(x+.001,y,0),(x,y+.001,0)],[(0,1,2)],col,[mat["trim"]])
    parent["来源"]="https://www.cugb.edu.cn/xyfg2/ · 东门地理点位来自 OSM；柱数、弧度、间距和高度未实测。"
    B=Batch(mesh,parent,col,mat)
    for side in (-1,1):
        last=None
        for i in range(7):
            t=i/6
            yy=y+side*(6.55+2.65*i)
            xx=x-.85-4.8*t*t
            h=7.6-1.8*t
            oriented_box(B.part("cream"),(xx,yy),(0,1),(1,0),0,h/2,0,1.24,h,1.05)
            oriented_box(B.part("trim"),(xx,yy),(0,1),(1,0),0,.18,0,1.74,.36,1.52)
            oriented_box(B.part("charcoal"),(xx,yy),(0,1),(1,0),0,h*.69,.57,.49,h*.19,.10)
            if last:
                dx,dy=xx-last[0],yy-last[1]; l=math.hypot(dx,dy)
                tangent=(dx/l,dy/l);normal=(tangent[1],-tangent[0])
                mid=((xx+last[0])/2,(yy+last[1])/2)
                for z in (.56,1.65):
                    oriented_box(B.part("charcoal"),mid,tangent,normal,0,z,-.19,l,.09,.13)
                for q in (-1,0,1):
                    oriented_box(B.part("charcoal"),mid,tangent,normal,q*l*.23,1.08,-.19,.06,1.15,.06)
            last=(xx,yy)
    B.end("照片佐证为开放式弧形柱列。精确几何未测，中央没有横跨的门楣。")
    return parent
