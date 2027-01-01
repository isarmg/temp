import math
SW=(355.634,281.509);SE=(447.828,284.473);NW=(354.819,306.534)
L=math.dist(SW,SE);E=tuple((b-a)/L for a,b in zip(SW,SE));N=tuple((b-a) for a,b in zip(SW,NW))
TOP=13.25;H=2.32
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def scale(a,b):return tuple(x*b for x in a)
A=add(add(SW,scale(E,L*.15)),scale(N,.82));B=add(add(SW,scale(E,L*.85)),scale(N,.82))
normal=(-E[1],E[0])
def ray(head,fovy,pitch,uv):
 f=384/math.tan(math.radians(fovy/2));h=math.radians(head);p=math.radians(pitch)
 F=(math.sin(h),math.cos(h));R=(math.cos(h),-math.sin(h));x=(uv[0]-512)/f;q=(384-uv[1])/f
 return add(scale(F,math.cos(p)-q*math.sin(p)),scale(R,x)),math.sin(p)+q*math.cos(p)
def camera(head,fovy,pitch,uv,anchor):
 d,z=ray(head,fovy,pitch,uv)
 return sub(anchor,scale(d,(TOP-H)/z))
def inv(cam,head,fovy,pitch,uv):
 d,z=ray(head,fovy,pitch,uv); s=dot(sub(A,cam),normal)/dot(d,normal)
 p=add(cam,scale(d,s))
 return dot(sub(p,SW),E),H+s*z
# visible recess inner shoulders roof line, model 15% and 85% bounds
for name,h,f,p,e,w in (('4wide',170,85,6,(422,348),(839,343)),('8zoom',155,48,8,(154,371),(849,295)),('4zoom-east',155,48,8,(545,341),None),('6zoom-west',185,48,8,None,(665,337))):
 ca=[] 
 if e:ca.append(camera(h,f,p,e,B))
 if w:ca.append(camera(h,f,p,w,A))
 print(name,'camera anchors',[(round(x,2),round(y,2)) for x,y in ca])
 if len(ca)==2: print('difference',math.dist(*ca))
 cam=tuple(sum(v)/len(ca) for v in zip(*ca))
 print('model edges u and z',[inv(cam,h,f,p,pt) for pt in (e,w) if pt])
 if name=='8zoom':
  print('nominal panes top centres',[tuple(round(x,2) for x in inv(cam,h,f,p,(x,385-(x-300)*.085))) for x in (190,220,254,289,315,360,390,425,459,493,522,568,594,668,702,732,761)])
 if name=='4zoom-east':
  print('east top panes',[(x,tuple(round(v,2) for v in inv(cam,h,f,p,(x,370-(x-600)*.085)))) for x in [580,626,660,702,745,782,825,859,939,981]])
 if name=='6zoom-west':
  print('west top panes',[(x,tuple(round(v,2) for v in inv(cam,h,f,p,(x,350+x*.026)))) for x in [44,82,120,158,200,274,310,347,382,474,506,545,581,623]])
print('SW to E length',L,'recess',A,B,'u range',L*.15,L*.85)
# The two-view discrepancy makes absolute pixel->metre estimates too precise.
# Instead independently scale each view's projected horizontal axis to the
# known model recess length. These are nominal visual correspondence axes.
for label,h,f,p,e,w,piers,cy in [
 ('4zoom-complete',185,48,8,(74,326),(922,360),[137,220,306,394,477,557,640,713,787,867], lambda x:361+(x-137)*.042),
 ('8zoom-complete',155,48,8,(154,371),(849,295),[185,234,290,340,405,470,546,618,700,789], lambda x:389-(x-185)*.105)]:
 c1=camera(h,f,p,e,B);c2=camera(h,f,p,w,A);cam=tuple((a+b)/2 for a,b in zip(c1,c2))
 Ue,Ze=inv(cam,h,f,p,e);Uw,Zw=inv(cam,h,f,p,w)
 up=[]
 for x in piers:
  u,z=inv(cam,h,f,p,(x,cy(x)))
  un=L*.15+(u-Uw)/(Ue-Uw)*L*.70;up.append(round(un,2))
 print(label,'camera disparity',round(math.dist(c1,c2),2),'nominal red pier boundaries east to west',up,'intervals',[round(a-b,2) for a,b in zip(up,up[1:])])
