import io,contextlib,runpy,math,json
import numpy as np
from pathlib import Path
s=Path('../campus-recover-0102/stage109-111/cugb-campus-3d/lod/campus-finish/b038_global_north_photo_check.py')
with contextlib.redirect_stdout(io.StringIO()): q=runpy.run_path(str(s))
sol,_=q['fit'](q['V']); M=np.array(((sol[2],-sol[3]),(sol[3],sol[2])))
P=json.load(open('street.json'))['content'][0]['Roads'][0]['Panos'];NE=np.array((96.28,317.651));NW=np.array((51.02,317.353));v=(NW-NE)/np.linalg.norm(NW-NE);n=np.array((v[1],-v[0]));print('sol',sol,'n',n)
# top glass centers, bottom glass centers; approximate manual readings
for i,h,pitch,obs in [
(0,180,20,[(520,191),(585,194),(654,199),(714,203),(780,205),(855,210),(520,535),(605,540),(688,542),(770,548),(855,550),(940,553)]),
(1,180,20,[(391,190),(466,192),(533,195),(601,198),(676,200),(730,209)]),
(5,160,5,[(209,130),(257,113),(310,96),(365,83),(439,69),(502,52),(184,398),(253,396),(313,392),(382,390),(447,387),(503,384)])]:
 cam=sol[:2]+M@(np.array((P[i]['X'],P[i]['Y']))-q['Map'][4])/100
 print('station',i,'cam',cam)
 for a in obs:
  d,z=q['ray'](h,75,a,pitch); k=(NE-cam)@n/(d@n); p=cam+k*d;u=(p-NE)@v;print(a,round(u,2),round(2.32+k*z,2))
