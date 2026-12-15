from pathlib import Path
import argparse,gzip,json,math
P=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('--pano-html',type=Path,help='optional locally saved official public tour index')
parser.add_argument('--layers',type=Path,default=P.parent/'conference-east/scope-layers.json.gz')
a=parser.parse_args()
d=json.load(gzip.open(a.layers))
lookup={r['archive_code']:r for r in d['buildings']}
def distance(p,a,b):
 u,v=b[0]-a[0],b[1]-a[1]; z=u*u+v*v
 t=min(1,max(0,((p[0]-a[0])*u+(p[1]-a[1])*v)/z)) if z else 0
 return math.hypot(p[0]-a[0]-u*t,p[1]-a[1]-v*t)
G=[(a,b) for r in d['campus'] for a,b in zip(r,r[1:]+r[:1])]
def min_distance(poly):return min(distance(q,a,b) for q in poly for a,b in G)
group=(set('B025 B033'.split()),set('B020 B059 B064'.split()),set('B035 B038 B046 B047 B052 B053 B054 B066 B095 B096 B097 B098 B102'.split()),set('B030 B032 B034 B045 B049 B050 B051 B099 B100 B101 B103 B104'.split()))
assert len(set().union(*group))==sum(map(len,group))==30
assert len((P/'rough-evidence-v21.tsv').read_text().splitlines())==30
print('楼ID\t名称档案值\tOSM\t证据级\t中心x/y（m）\t足迹顶点距编制边缘（m）')
for line in (P/'rough-evidence-v21.tsv').read_text().splitlines():
 code,name,key=line.split('\t'); r=lookup[code]
 assert r['campus'] and r['key']==key
 q=r['polygon'][0]
 ctr=[round(sum(a[i] for a in q)/len(q),2) for i in range(2)]
 print(code,name,key,'E'+str(next(j for j,g in enumerate(group,1) if code in g)),ctr,round(min_distance(q),2),sep='\t')
if a.pano_html is None: raise SystemExit(0)
text=a.pano_html.read_text()
scenes=json.JSONDecoder().raw_decode(text.split("var jsonData=",1)[1].lstrip())[0]["scenes"]
for sc in scenes:
 if sc['name'] not in '016 035 037 064 065 066 067 068 069 070 077 079 080 081 083 091 092 093 094 095 096 097 098 099 101 102 103 107 111 113 115 116 118'.split():continue
 items=[(h['title'],round((h['icon']['ath']-sc['north']+180)%360-180,1)) for h in sc['hotspot']]
 print(sc['name'],sc['id'],sc['north'],items,sep='\t')
