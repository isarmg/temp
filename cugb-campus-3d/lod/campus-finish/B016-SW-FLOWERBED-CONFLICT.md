{'area_m2': 80.14989552088932, 'old_support': 2784, 'new_surface': 2784, 'seam_rays': 232, 'old_signatures': 678, 'nearby_bvh_or_instance': 2}
B018 APPLY UNCHANGED SOURCE {'area_m2': 80.14989552088932, 'old_support': 2784, 'new_surface': 2784, 'seam_rays': 232, 'old_signatures': 678, 'nearby_bvh_or_instance': 2}
{'area_m2': 80.14989552088932, 'old_support': 2784, 'new_surface': 2784, 'seam_rays': 232, 'old_signatures': 678, 'nearby_bvh_or_instance': 2}
OLD {'check_library_east.check_library_east': {'objects': 51, 'faces': 4856, 'closed_meshes': 51, 'east_mask_W_unaffected_E_kept_E_replaced': [56, 28, 28], 'window_rays': 19, 'hood_rays': 4, 'door_and_hood_rays': 5, 'stone_rays': 2, 'glass_corner_rays': 2, 'landing_and_tread_rays': 12, 'ground_rays': 3}, 'check_library_west.check_library_west': {'objects': 49, 'faces': 4941, 'closed_meshes': 49, 'retained_NE_NW': 56, 'window_rays': 19, 'hood_rays': 4, 'screen_rays': 43, 'portal_rays': 2, 'glass_corner_rays': 2, 'stair_rays': 12, 'ground_rays': 3}, 'check_library_returns.check_library_returns': {'objects': 20, 'closed_meshes': 20, 'faces': 960, 'rays': 112}, 'check_library_terrace.check_library_terrace': {'objects': 62, 'closed_meshes': 62, 'faces': 2276, 'original_objects_with_reversible_keys': 2, 'rays': 180}, 'check_library_north.check_library_north': {'objects': 26, 'faces': 3072, 'windows': 21, 'plain_corner': 1, 'masked': 11, 'kept': 69, 'detail_rays': 147, 'seam_rays': 5, 'original_rays': 69, 'total_rays': 221}, 'check_library_ribs.check_library_ribs': {'objects': 19, 'faces': 6990, 'folds': 5, 'lights': 12, 'shadow_only': 1, 'details': {'west_faces': 60, 'valleys': 15, 'returns': 5, 'slots': 65, 'retained': 16, 'covered': 12}, 'total_rays': 173}, 'refine_admin_east_apron2027.check': {'area_m2': 80.14989552088932, 'old_support': 2784, 'new_surface': 2784, 'seam_rays': 232, 'old_signatures': 678, 'nearby_bvh_or_instance': 2}}
Blender 4.3.2 (hash 32f5fdce0a0a built 2024-12-17 01:31:14)
Read blend: "/workspace/scratch/43774610e530/b016-sw-recover/fixture-joint.blend"
Traceback (most recent call last):
  File "/workspace/scratch/43774610e530/b016-sw-recover/test-joint.py", line 25, in <module>
    else:print('B018 INTERMEDIATE PRECHECK',a18.check(s),flush=True)
           ^^^^^^^^^^
  File "/workspace/scratch/43774610e530/b016-sw-recover/refine_b016_sw_flowerbed_2027.py", line 75, in apply
    for x,y in grid():
                       
AssertionError: (220.41000000000003, 165.0546875, '政楼东院 · 原灰石院坪向东续面', 0.06699997186660767)

Error: script failed, file: 'b016-sw-recover/test-joint.py', exiting.

Blender quit
