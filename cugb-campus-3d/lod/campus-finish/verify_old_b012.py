import bpy,sys
from pathlib import Path
S=Path('/workspace/scratch/43774610e530/campus-root-0101c/seventh-source/cugb-campus-3d')
sys.path[:0]=[str(S/'lod/campus-finish'),str(S/'lod')]
from check_dorm19_south_middle import check_dorm19_south_middle
print('existing B012 south middle',check_dorm19_south_middle(bpy.context.scene),flush=True)
