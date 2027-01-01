import math,numpy as np
A=np.array([62.938,264.197]);B=np.array([110.248,264.480]);L=np.linalg.norm(B-A);T=(B-A)/L;N=np.array([-T[1],T[0]])
# The south *upper roof-plane* edge, not ground/front wall foot, is the local anchor.
# Position scheme independent of global image drift due oblique viewing.
data={
34007:((111,598),(490,586),[(142,554,174,585),(181,553,211,584),(217,552,247,583),(251,551,278,581)],(204,450,341,516)),
41468:((332,617),(712,608),[(358,568,390,601),(398,567,428,599),(435,565,465,598),(472,563,497,595)],(414,468,542,530)),
49999:((325,438),(707,433),[(350,401,381,438),(391,400,420,437),(431,398,458,436),(464,397,491,434)],(411,301,561,377)),
12718:((293,555),(669,549),[(317,503,349,527),(355,503,386,525),(394,502,422,524),(429,500,454,522)],(368,401,505,477))
}
for d,(a,b,boxes,blue) in data.items():
 a,b=np.array(a),np.array(b);s=L/np.linalg.norm(b-a);t=(b-a)/np.linalg.norm(b-a);n=np.array([t[1],-t[0]])
 def inv(p):
  q=np.array(p)-a
  return np.array([q@t,q@n])*s
 print(d,'scale',round(s,4))
 for x0,y0,x1,y1 in boxes+[blue]:
  p=np.array([inv(q) for q in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]])
  c=p.mean(0);w=A+c[0]*T+c[1]*N
  print('uv',np.round(c,2),'world',np.round(w,2),'size',np.round([np.linalg.norm(p[1]-p[0]),np.linalg.norm(p[2]-p[1])],2),'uv bounds',np.round([p.min(0),p.max(0)],2))
