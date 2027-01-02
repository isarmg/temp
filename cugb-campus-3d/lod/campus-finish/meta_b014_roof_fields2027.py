import sys,math,json,urllib.parse
from pathlib import Path
from urllib.request import urlopen,Request
from concurrent.futures import ThreadPoolExecutor
p=Path(__file__).parent;sys.path.insert(0,str(p.parent/'central-west-evidence'));from xymerc import ll
lat,lon=ll(25,196.75);x=6378137*lon;y=6378137*math.asinh(math.tan(lat));print(x,y,flush=True)
def get(v):
 q=dict(f='json',geometry=f'{x},{y}',geometryType='esriGeometryPoint',sr=3857,mapExtent=f'{x-80},{y-80},{x+80},{y+80}',imageDisplay='1024,1024,96',tolerance=1,layers='all',returnGeometry='false')
 u=f'https://metadata.maptiles.arcgis.com/arcgis/rest/services/World_Imagery_Metadata_{v}/MapServer/identify?'+urllib.parse.urlencode(q)
 try:
  r=urlopen(Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=35).read();(p/f'meta-{v}.json').write_bytes(r);print(v,[(d.get('layerName'),d.get('attributes')) for d in json.loads(r).get('results',[])],flush=True)
 except Exception as e:print(v,e,flush=True)
with ThreadPoolExecutor(max_workers=2) as e:list(e.map(get,['2025_r07','2026_r12']))
