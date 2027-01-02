"""Name-only B030: official public-health annex double-located north of dining/west of clinic.
Do not change source OSM layer, archive code, geometry, map ID, or B031 institution name.
"""
import bpy,math
from mathutils import Vector
KEY='w436059504';CODE='B030'
RAW='中国地质大学校医院';OLD='未确认楼名';OLD_INDEX='未确认楼名（底图原标校医院）'
NAME='校医院公共卫生部';OLD_OBJECT=f'{CODE} · {OLD} · {KEY}';OBJECT=f'{CODE} · {NAME} · {KEY}'
INSTITUTION='中国地质大学（北京）社区卫生服务中心'
SOURCES=(
 'https://bm.cugb.edu.cn/info/c/2017-11-01/698906.shtml',
 'https://sai.cugb.edu.cn/c/2016-05-04/657016.shtml',
 'https://bm.cugb.edu.cn/xyynew/c/2025-03-04/827149.shtml',
 'https://bm.cugb.edu.cn/xyynew/c/2025-04-16/827188.shtml',
 'https://bm.cugb.edu.cn/xyynew/c/2025-08-26/848732.shtml',
 'https://bm.cugb.edu.cn/xyynew/c/2026-09-29/862221.shtml',
 'https://bm.cugb.edu.cn/xyynew/c/2026-12-07/863801.shtml')
FOOTPRINT=((-96.302,275.121),(-96.134,240.133),(-75.208,240.233),(-75.375,275.210))
OUTPATIENT=((-165.309,251.290),(-164.715,238.166),(-120.176,240.178),(-120.770,253.291))
DINING=((-100.601,221.474),(-100.054,166.227),(-77.094,166.445),(-74.644,169.890),(-63.192,169.117),(-54.125,174.922),(-50.944,182.501),(-51.343,221.964))
def exact(scene,code,key):
 o,=[x for x in scene.objects if x.get('档案编号')==code];assert o.get('地图ID')==key and o.type=='MESH';return o
def root_points(o):
 p=[o.matrix_world@v.co for v in o.data.vertices];m=min(x.z for x in p)
 return {(round(x.x,3),round(x.y,3)) for x in p if abs(x.z-m)<.001}
def verified(scene):
 b=exact(scene,CODE,KEY);clinic=exact(scene,'B031','w436059505');food=exact(scene,'B036','w627109330')
 assert root_points(b)==set(FOOTPRINT) and root_points(clinic)==set(OUTPATIENT) and root_points(food)==set(DINING)
 assert clinic['建筑名']==INSTITUTION
 # Geographic anchors are exact original footprints, not a guessed photo mapping.
 assert min(y for x,y in FOOTPRINT)>max(y for x,y in DINING)
 assert min(x for x,y in FOOTPRINT)>max(x for x,y in OUTPATIENT)
 assert max(min(x for x,y in FOOTPRINT),min(x for x,y in DINING))<min(max(x for x,y in FOOTPRINT),max(x for x,y in DINING))
 assert max(min(y for x,y in FOOTPRINT),min(y for x,y in OUTPATIENT))<min(max(y for x,y in FOOTPRINT),max(y for x,y in OUTPATIENT))
 return b,clinic,food
def apply(scene,data):
 o,clinic,food=verified(scene)
 r,=[r for r in data['buildings'] if r.get('archive_code')==CODE]
 assert r['key']==KEY and r['name']==OLD_INDEX
 assert o.name==OLD_OBJECT and o['地图名称']==OLD and o['原底图标签']==RAW and o['校方平面图建筑名']==OLD
 assert not o.get('B030楼名实证2027')
 o['历史展示名']=OLD_INDEX;o['历史展示对象名']=OLD_OBJECT;o['历史身份状态']=o['状态']
 o['地图名称']=NAME;o['正式展示名']=NAME;o['校方公开资料建筑名']=NAME;o['关联医疗机构']=INSTITUTION
 o['楼名来源']= '；'.join(SOURCES)
 o['楼名定位']='校方2016/17：公共卫生部北邻餐饮中心、门诊楼在其西；2025明确北面平房；2026继续在北面公卫部102室提供服务。B031独立门诊楼不变。'
 o['状态']='原B030档案、底图名称、足迹及几何保留；校方公开资料双锚核证为校医院公共卫生部。'
 o['B030楼名实证2027']=True # Internal object name remains the historic archive handle.
 # Only in-memory presentation index; raw source file and old OSM identity unchanged.
 r['name']=NAME
 return check(scene,data,expected_source_name=NAME)
def check(scene,data=None,expected_source_name=RAW):
 o,clinic,food=verified(scene)
 assert o.name==OLD_OBJECT and o['地图名称']==NAME and o['正式展示名']==NAME and o['校方公开资料建筑名']==NAME
 assert o['原底图标签']==RAW and o['校方平面图建筑名']==OLD
 assert o['历史展示名']==OLD_INDEX and o['历史展示对象名']==OLD_OBJECT and 'B031' in o['历史身份状态']
 assert o['关联医疗机构']==INSTITUTION and o['B030楼名实证2027'] and o['楼名来源']=='；'.join(SOURCES)
 if data is not None:
  r,=[r for r in data['buildings'] if r.get('archive_code')==CODE]
  assert expected_source_name in (RAW,NAME) and r['key']==KEY and r['name']==expected_source_name
 return {'archive_code':CODE,'map_id':KEY,'original_osm_label':RAW,'old_display':OLD_INDEX,'official_display':NAME,'outpatient_B031':clinic['建筑名'],'dining_B036_key':food['地图ID'],'exact_footprints':3,'official_sources':len(SOURCES)}
