"""Reproduce the actual repaired west roof visible-ray audit.
Usage: blender -b <selective final.blend> --python verify_summer_west_foliage_view.py
Does not save a file or alter the released camera.
"""
import bpy,collections
from mathutils import Vector
def check(scene):
    cam=bpy.data.objects.new('临时验收相机 · 西檐',bpy.data.cameras.new('临时验收相机 · 西檐'))
    scene.collection.objects.link(cam);cam.location=(-46.,160.3,1.66)
    cam.rotation_euler=(Vector((-42.862,163.811,1.57))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=38
    oldcam=scene.camera;oldres=(scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage)
    scene.render.resolution_x=850;scene.render.resolution_y=700;scene.render.resolution_percentage=100;scene.camera=cam
    bpy.context.view_layer.update();corners=cam.data.view_frame(scene=scene)
    xmin=min(v.x for v in corners);xmax=max(v.x for v in corners);ymin=min(v.y for v in corners);ymax=max(v.y for v in corners);z=corners[0].z
    dg=bpy.context.evaluated_depsgraph_get();hits=collections.Counter();n=0
    try:
        for x in range(140,433,2):
            for y in range(30,169,2):
                d=(cam.matrix_world.to_3x3()@Vector((xmin+(xmax-xmin)*(x+.5)/850,ymax-(ymax-ymin)*(y+.5)/700,z))).normalized()
                ok,h,nn,_,o,_=scene.ray_cast(dg,cam.location,d,distance=50)
                n+=1
                if ok:hits[o.name]+=1
        branch=hits['夏广南廊105 · 西段 · 连接季生枝与叶轴']
        assert branch==0,('visible artificial spike pixels',branch)
        assert hits['夏广西亭 · 暗红波纹瓦闭合四坡屋面']>200 and hits['西南禁犬牌106 · 圆角一体暖白正面']>500,'view obstructed'
        return dict(pixel_rays=n,visible_artificial_spikes=branch,visible_red_roof=hits['夏广西亭 · 暗红波纹瓦闭合四坡屋面'],visible_red_roof_ridge=hits['夏广西亭 · 红瓦斜脊及中心屋脊'],visible_wood_eaves=hits['夏广西亭 · 木质连续檐板'],visible_white_notice=hits['西南禁犬牌106 · 圆角一体暖白正面'])
    finally:
        scene.camera=oldcam;scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage=oldres
        data=cam.data;bpy.data.objects.remove(cam,do_unlink=True);bpy.data.cameras.remove(data)
if __name__=='__main__':print('WEST ROOF PIXEL AUDIT',check(bpy.context.scene))
