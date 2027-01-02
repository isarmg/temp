import sys,math,json,gzip
from pathlib import Path
from urllib.request import urlopen,Request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
p=Path(__file__).parent;sys.path.insert(0,str(p.parent/'central-west-evidence'));from xymerc import tile
vers=(34007,41468,49999,12718);xs=(431577,); ys=(198502,198503)
def get(q):
 v,x,y=q;f=p/f'{v}-{x}-{y}.jpg';
 if not f.exists():
  t=Path(f'south0102/eleventh/{v}-{x}-{y}.jpg')
  if t.exists():f.write_bytes(t.read_bytes());return
  u=f'https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/{v}/19/{y}/{x}'
  f.write_bytes(urlopen(Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read())
with ThreadPoolExecutor(max_workers=8) as e:list(e.map(get,[(v,x,y) for v in vers for x in xs for y in ys]))
D=json.load(gzip.open('campus-recover-0102/stage94-96/cugb-campus-3d/lod/conference-east/scope-layers.json.gz'))['buildings'];poly=next(r for r in D if r['archive_code']=='B014')['polygon'][0]
scale=3
out=Image.new('RGB',(256*scale*len(vers),512*scale),'white')
for i,v in enumerate(vers):
 im=Image.new('RGB',(256,512));
 for x in xs:
  for y in ys:im.paste(Image.open(p/f'{v}-{x}-{y}.jpg'),((x-xs[0])*256,(y-ys[0])*256))
 im=im.resize((256*scale,512*scale));im.save(p/f'{v}-raw.png')
 d=ImageDraw.Draw(im);points=[((tile(x,y,19)[0]-xs[0])*256*scale,(tile(x,y,19)[1]-ys[0])*256*scale) for x,y in poly];d.line(points+[points[0]],fill='#ff00ff',width=2);d.text((8,10),str(v),fill='white',stroke_width=2,stroke_fill='black');out.paste(im,(256*scale*i,0))
out.save(p/'contact-roof.jpg')
