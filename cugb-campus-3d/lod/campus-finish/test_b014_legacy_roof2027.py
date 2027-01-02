import bpy,sys
from pathlib import Path
from mathutils import Vector
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p));sys.path.insert(0,str(Path.cwd()/'campus-recover-0102/stage94-96/cugb-campus-3d/lod/campus-finish'));import check_dorm14_north as old
f=old.Facade(bpy.context.scene);b=old.local_mesh(f)
for x,y in ((4.,223.),(19.5,220.1),(27.,224.3),(14.,214.1),(13.,177.8)):
    n,p,_=old.find(b,Vector((x,y,17)),Vector((0,0,-1)),3.6); assert n==f.root.name and abs(p.z-15.24)<.001,(x,y,n,p)
print('OLD ROOT ROOF PROBES 5/5 EXACT unchanged')
