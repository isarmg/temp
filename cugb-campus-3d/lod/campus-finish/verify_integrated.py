"""Open a built .blend before running this Blender QA script."""
import argparse
from collections import Counter
import gzip
import json
import runpy
from pathlib import Path
import sys
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent.parent)]
from check_teaching import check as check_teaching, check_north_plaque as check_teach14_north_plaque
from qc_street import check as check_street
from qc_history_museum import check as check_museum
from qc_history_museum_east import check_museum_east
from qc_history_museum_north import check_museum_north
from check_dining_b036 import check as check_dining, check_north_west_ribs
from check_research import check_research
from check_research_east_upper import check_research_east_upper
from refine_research_north_street import check_research_north_street
from refine_research_west_street import check_research_west_street
from check_teaching_24 import check as check_teaching_24
from refine_teaching_24 import VIEWS as TEACHING_24_VIEWS
from check_teaching_1 import check as check_teaching_1
from check_teach1_west import check_teach1_west
from refine_teaching_1 import VIEWS as TEACHING_1_VIEWS
from check_yifu import check_yifu
from refine_yifu_north_ramp import check_yifu_north_ramp
from refine_dongxu_lamps import check_lamps
from check_teaching_lane import check_teaching_lane
from refine_lane_terminal import check_lane_terminal
from refine_miaoyuan_pergola import check_miaoyuan_pergola
from refine_miaoyuan_platform067 import check_miaoyuan_platform067
from refine_miaoyuan_platform068 import check_miaoyuan_platform068
from refine_miaoyuan_rock069 import check_miaoyuan_rock069
from refine_miaoyuan_west065 import check_miaoyuan_west065
from refine_miaoyuan_sign065 import check_miaoyuan_sign065
from refine_climbing_refurbishment import check_climbing_refurbishment
from refine_dorm15_north_court import check as check_dorm15_north_court
from refine_dorm9_north_corner import check as check_dorm9_north_corner
from refine_teach5_west_centre import check_teach5_west_centre
from refine_teach5_roof import check_teach5_roof
from refine_yifu_crest_current import check_yifu_current_crest
from check_teaching_5 import check_teaching_5
from refine_teaching_5 import VIEWS as TEACHING_5_VIEWS
from qc_yaolan_b029 import check as check_yaolan_b029
from check_teaching24_ends import check_teaching24_ends
from refine_teaching24_ends import VIEWS as TEACHING24_END_VIEWS
from check_teaching_corners import check_teaching_corners
from refine_teaching_corners import VIEWS as TEACHING_CORNER_VIEWS
from check_research_garden import check_research_garden
from refine_research_garden import VIEWS as RESEARCH_GARDEN_VIEWS
from check_priority_dorms import check_priority_dorms
from check_east1_rose import check_east1_rose
from check_teach12_sign import check_teach12_sign
from check_school_crest import check_school_crest
from refine_gym_crest_2026 import check_gym_crest
from check_teach13_north import check_teach13_north
from check_teach13_entry_steps import check_teach13_entry_steps
from check_teach13_north_glazing import check_teach13_north_glazing
from check_teach13_east_galleries import check_teach13_east_galleries
from check_teach13_east_soffit import check_teach13_east_soffit
from check_teach13_south import check_teach13_south
from check_teach13_west_upper import check_teach13_west_upper
from check_teach13_sw_openings import check_teach13_sw_openings
from refine_teach13_south import MARK as SOUTH_TEACH13_MARK
from refine_teach13_east_galleries import MARK as EAST_GALLERY_MARK
from refine_dorm17_north import check_dorm17_north
from check_dorm17_east import check_dorm17_east
from refine_teach13_north import MARK as NORTH_SIGN_MARK
from refine_research_east_sign import check_research_east_sign
from check_grandstand import check_grandstand
from check_grandstand_north_stair import check_grandstand_north_stair
from refine_grandstand_north_wall import check_grandstand_north_wall
from refine_grandstand_west_shell import check_grandstand_west_shell
from refine_grandstand_west_north_openings import check as check_grandstand_west_north_openings
from refine_grandstand_central_booth import check as check_grandstand_central_booth
from refine_dorm9_hip_roof import check as check_dorm9_hip_roof
from refine_b007_roof import check_b007_roof
from refine_b007_north_recess import check_b007_north_recess
from refine_b036_roof_cover import check as check_b036_roof_cover
from refine_teach5_roof_mast import check_teach5_roof_mast
from check_west_track import check_west_track
from refine_west_field_details import check as check_west_field_details
from refine_dorm15_16_rooftop_covers import check as check_dorm1516_rooftop_covers
from refine_east_courts import check_east_courts
from refine_east_volleyball_lines import check_east_volleyball_lines
from refine_east_tennis import check_east_tennis
from check_teach10 import check_teach10
from refine_teach10_planter import check_teach10_planter
from refine_teach10_blue_shapes import check_teach10_blue_shapes
from refine_east_field_floodlights import check_east_field_floodlights
from check_teach11_southeast import check_teach11_southeast
from refine_testing_roof_visible import check_testing_roof_visible
from check_east_pair import check_east_pair
from check_b059_north import check_b059_north
from refine_b059_west import check_b059_west
from refine_b059_east import check_b059_east
from refine_dorm14_north_forecourt import check as check_dorm14_north_forecourt
from refine_dorm10_north_annex105 import check as check_dorm10_north_annex105
from refine_teach3_north_lawn import check_teach3_north_lawn
from check_b064_corner import check_b064_corner
from check_chengfu_north_approach import check_chengfu_north_approach
from refine_b064_corner import VIEWS as EAST1_CORNER_VIEWS
from check_lecture_hall import check_lecture_hall
from check_lecture_north import check_lecture_north
from refine_lecture_north import VIEWS as LECTURE_NORTH_VIEWS
from check_dongxu_statue import check_dongxu_statue
from ground_rough_masses import check_rough_grounding
from check_b038_south import check_b038_south
from refine_b038_east import check_b038_east
from refine_b038_north_street import check_b038_north_street
from refine_b038_roof import check_b038_roof
from refine_dorm14_plaza2026 import check as check_dorm14_plaza2026
from refine_dorm10_hip_roofs import check as check_dorm10_hip_roofs
from refine_east_tennis_nets import check_east_tennis_nets
from refine_summer_stone_platform import check as check_summer_stone_platform
from refine_summer_stage_west_beds import check as check_summer_stage_west_beds
from refine_drilling_practice_low import check as check_drilling_practice_low
from refine_gym_west_roof import check as check_gym_west_roof
from refine_summer_name_sign import check as check_summer_name_sign
from refine_dorm15_east_visible import check as check_dorm15_east_visible
from refine_testing_nw_2027 import check_testing_nw_2027
from refine_admin_roof_core import check as check_admin_roof_core
from refine_miaoyuan_stepping070 import check_miaoyuan_stepping070
from refine_dorm9_15_display_cases import check as check_dorm9_15_display_cases
from refine_east_gate_south_hut_windows import check_east_gate_south_hut_windows
from refine_b036_glass_core2026 import check as check_b036_glass_core2026
from refine_b016_roof_fields import check as check_b016_roof_fields
from refine_dorm9_ne_lower084 import check as check_dorm9_ne_lower084
from refine_b038_west_corner import check_b038_west_corner
from refine_teach5_north_return_2027 import check_teach5_north_return_2027
from refine_b036_southeast_arc import check as check_b036_southeast_arc
from refine_teach13_roof_fields import check as check_teach13_roof_fields
from refine_dorm10_north_roof_block2025 import check as check_dorm10_north_roof_block2025
from refine_b038_northwest_belt import check_b038_northwest_belt
from refine_testing_north_end_2027 import check_testing_north_end_2027
from refine_summer_notice106 import check as check_summer_notice106
from refine_b065_roof_transition import check as check_b065_roof_transition
from refine_b007_north_top import check_b007_north_top
from refine_east_football_practice_wall import check_east_football_practice_wall
from refine_dorm14_rear_awnings104 import check as check_dorm14_rear_awnings104
from refine_summer_west_foliage_clear import check as check_summer_west_foliage_clear
from refine_b007_nw_wing import check_b007_nw_wing
from refine_yifu_roof_fields import check as check_yifu_roof_fields
from refine_dorm9_south_plaque113 import check as check_dorm9_south_plaque113
from refine_east_field_tree_row import check_east_field_tree_row
from refine_leiyuan_west_landing import check as check_leiyuan_west_landing
from refine_lecture_roof_pairs import check as check_lecture_roof_pairs
from refine_east_gate_north_rock import check_east_gate_north_rock
from refine_b032_roof_projection import check_b032_roof_projection
from refine_yaolan_stone_small_sign import check as check_yaolan_stone_small_sign
from refine_gym_ne_forecourt import check as check_gym_ne_forecourt
from refine_teach12_roof_fields import check as check_teach12_roof_fields
from refine_east_gate_lawn_overlap import check_east_gate_lawn_overlap
from refine_b064_east_low_trees import check_b064_east_low_trees
from refine_dorm9_se_lower2025 import check as check_dorm9_se_lower2025
from refine_xinshengdai_fossilwood import check as check_xinshengdai_fossilwood
from refine_teach3_roof_end_bars import check as check_teach3_roof_end_bars
from refine_east_pair_drying_racks import check_east_pair_drying_racks
from refine_b021_court_core import check_b021_court_core
from refine_xinshengdai_east_rock import check as check_xinshengdai_east_rock
from refine_teach2_roof_fields import check as check_teach2_roof_fields
from refine_b012_roof_boxes import check_b012_roof_boxes
from refine_testing_west_top_extension import check_testing_west_top_extension
from refine_dorm10_east_planters113 import check as check_dorm10_east_planters113
from refine_senyuan_dili import check as check_senyuan_dili
from refine_teach4_roof_forms import check as check_teach4_roof_forms
from refine_b038_northeast_red import check_b038_northeast_red
from refine_testing_west_return_runs import check_testing_west_return_runs
from refine_dorm15_east_more081 import check as check_dorm15_east_more081
from refine_library_east_planters import check as check_library_east_planters
from refine_research_east_northern import check_research_east_northern
from refine_east_small_field_registration import check_east_small_field_registration
from refine_library_east_paving import check as check_library_east_paving
from refine_grandstand_north_front_cages import check as check_grandstand_north_front_cages
from refine_grandstand_south_front_cages import check as check_grandstand_south_front_cages
from refine_dorm10_north_blank114 import check as check_dorm10_north_blank114
from refine_b032_street_two_storeys import check_b032_street_two_storeys
from refine_yifu_west_cap_2027 import check_yifu_west_cap_2027
from refine_lecture_east_return import check as check_lecture_east_return
from refine_dorm15_east_entry_walk083 import check as check_dorm15_east_entry_walk083
from refine_grandstand_center_entry import check as check_grandstand_center_entry
from refine_conference_roof_fields import check as check_conference_roof_fields
from refine_b007_ne_wing import check_b007_ne_wing
from refine_teach10_roof_edge_2027 import check_teach10_roof_edge_2027
from refine_xinshengdai_geologist import check as check_xinshengdai_geologist
from refine_dorm10_northwest_apron107 import check as check_dorm10_northwest_apron107
from refine_conference_south_roof_cover import check as check_conference_south_roof_cover
from refine_b021_north_roof import check_b021_north_roof
from refine_b100_gable_2027 import check_b100_gable_2027
from refine_dorm16_east_hedges2023 import check as check_dorm16_east_hedges2023
from refine_library_west_paving import check as check_library_west_paving
from refine_conference_atrium_grid import check as check_conference_atrium_grid
from refine_east_pair_hip_roofs import check_east_pair_hip_roofs
from refine_b099_roof_tone_2027 import check_b099_roof_tone_2027
from refine_dorm14_se_corner_paving114 import check as check_dorm14_se_corner_paving114
from refine_xinshengdai_west_spur import check as check_xinshengdai_west_spur
from refine_ne_west_roof_gable_2027 import check_ne_west_roof_gable_2027
from refine_dorm10_northeast_apron114 import check as check_dorm10_northeast_apron114
from refine_b064_south_middle import check_b064_south_middle
from refine_west_north_blue_courts import check as check_west_north_blue_courts
from refine_west_north_red_apron import check as check_west_north_red_apron
from refine_dorm10_se_lawn113 import check as check_dorm10_se_lawn113
from refine_teach10_west_apron_2027 import check_teach10_west_apron_2027
from refine_library_south_service import check as check_library_south_service
from refine_b021_east_lawn_borders import check_b021_east_lawn_borders
from refine_dorm9_south_blank113 import check as check_dorm9_south_blank113
from refine_east_basket_east_seats_2027 import check_east_basket_east_seats_2027
from refine_teach4_west_return_entry import check as check_teach4_west_return_entry
from refine_b022_west_eave import check as check_b022_west_eave
from refine_teach2_parking_edge_2027 import check_teach2_parking_edge_2027
from refine_dorm14_inner_march2026 import check as check_dorm14_inner_march2026
from refine_b031_hip_roof import check as check_b031_hip_roof
from refine_b030_southwest_lawn import check as check_b030_southwest_lawn
from refine_b013_west_roof_blocks import check as check_b013_west_roof_blocks, COL as B013_WEST_ROOF_SCOPE
from refine_dorm10_north_stonebelt2025 import check as check_dorm10_north_stonebelt2025
from refine_teach3_side_entry_relocate_2027 import check_teach3_side_entry_relocate_2027
from refine_teach4_north_road_surface import check as check_teach4_north_road_surface
from refine_b010_roof_forms import check as check_b010_roof_forms
from refine_dorm14_north_mid096 import check as check_dorm14_north_mid096
from refine_yifu_south_garden_path_2027 import check_yifu_south_garden_path_2027
from refine_teach13_north_forecourt import check as check_teach13_north_forecourt
from refine_miaoyuan_rill066_069 import check as check_miaoyuan_rill066_069
from refine_dorm16_northwest_lawn119 import check as check_dorm16_northwest_lawn119
from refine_teach10_west_rock_display_2027 import check_teach10_west_rock_display_2027
from refine_gym_north_link import check as check_gym_north_link
from refine_jingyuan_south_paths_2027 import check_jingyuan_south_paths_2027
from refine_dorm16_north_stair087 import check as check_dorm16_north_stair087
from refine_museum_east_forecourt import check as check_museum_east_forecourt
from refine_b012_south_court_paving import check_b012_south_court_paving
from refine_dorm9_west_mouth_stone_balls115 import check as check_dorm9_west_mouth_stone_balls115
from refine_yaolan_north_branch_widen_2027 import check_yaolan_north_branch_widen_2027
from refine_teach14_roof_projections import check as check_teach14_roof_projections
from refine_b038_north_rebuild import check_b038_north_rebuild
from refine_b038_south_registered import check as check_b038_south_registered
from refine_yaoyuan_name_sign_2027 import check_yaoyuan_name_sign_2027
from refine_dorm16_ne_planters087 import check as check_dorm16_ne_planters087
from refine_senyuan_sign_bench import check as check_senyuan_sign_bench
from refine_yifu_north_walk_2027 import check as check_yifu_north_walk_2027
from refine_dorm10_north_pipes2025 import check as check_dorm10_north_pipes2025
from refine_admin_west_court_link import check as check_admin_west_court_link
from refine_teach11_south_road_edges_2027 import check_teach11_south_road_edges_2027
from refine_dorm14_ne_apron096 import check as check_dorm14_ne_apron096
from refine_qiushi_south_island import check as check_qiushi_south_island
from refine_b098_gable_2027 import check_b098_gable_2027
from refine_teach2_south_forecourt_2027 import check_teach2_south_forecourt_2027
from refine_yaolan_corner_sidewalk import check as check_yaolan_corner_sidewalk
from refine_b096_gable_2027 import check_b096_gable_2027
from refine_dorm9_southwest_lawn113 import check as check_dorm9_southwest_lawn113
from refine_teach2_opposite_grove_2027 import check_teach2_opposite_grove_2027
from refine_teach4_east_walk import check as check_teach4_east_walk
from refine_b066_roof_forms import check as check_b066_roof_forms
from refine_dorm9_south_walk113 import check as check_dorm9_south_walk113
from refine_teach2_opposite_grove_trees_2027 import check_teach2_opposite_grove_trees_2027
from refine_teach4_southeast_lawn import check as check_teach4_southeast_lawn
from refine_dorm14_north_vents096 import check as check_dorm14_north_vents096
from refine_teach11_south_entry_walk_2027 import check_teach11_south_entry_walk_2027
from refine_teach3_west_walk import check as check_teach3_west_walk
from refine_b105_roof_fields_2027 import check as check_b105_roof_fields_2027
from refine_dorm14_rear_ac2025 import check as check_dorm14_rear_ac2025
from refine_teach2_parking_north_2027 import check_teach2_parking_north_2027
from refine_dorm10_se_south_foot113 import check as check_dorm10_se_south_foot113
from refine_teach3_south_lawn import check as check_teach3_south_lawn
from refine_yifu_flagstone_branch_2027 import check_yifu_flagstone_branch_2027
from refine_xinshengdai_east_stepping_2027 import check as check_xinshengdai_east_stepping_2027
from refine_b031_south_canopy import check as check_b031_south_canopy
from refine_dorm16_ne_walk087 import check as check_dorm16_ne_walk087
from refine_east_basket_north_seats_2027 import check_east_basket_north_seats_2027
from refine_jingyuan_north_entry_2027 import check_jingyuan_north_entry_2027
from refine_jingyuan_name_sign_2027 import check_jingyuan_name_sign_2027
from refine_dorm15_ne_lane082 import check as check_dorm15_ne_lane082
from b022_dorm17_connector import check as check_b022_dorm17_connector
from dorm17_nw_turn import check as check_dorm17_nw_turn
from refine_leiyuan_flowerbed_2026 import check as check_leiyuan_flowerbed_2026
from b065_b066_lane_shoulders import check as check_b065_b066_lane_shoulders
from refine_grandstand_west_walk import check as check_grandstand_west_walk
from refine_leiyuan_blue_pavilion_2023 import check as check_leiyuan_blue_pavilion_2023
from lecture_north_garden import check as check_lecture_north_garden
from refine_teach4_north_brick_walk_2027 import check_teach4_north_brick_walk_2027
from refine_dorm10_west_road_stone107 import check as check_dorm10_west_road_stone107
from teach14_north_stair_recess import check as check_teach14_north_stair_recess
from refine_yaolan_midline_2027 import check_yaolan_midline_2027
from refine_dorm14_northwing_inner_glazing104 import check as check_dorm14_northwing_inner_glazing104
from refine_teach12_west_alley074 import check as check_teach12_west_alley074
from teach12_north_reveals import check as check_teach12_north_reveals
from refine_drilling_east_courtyard_2027 import check_drilling_east_courtyard_2027
from refine_dorm16_east_parking2023 import check as check_dorm16_east_parking2023
from b065_south_ribbon import check as check_b065_south_ribbon
from refine_yifu_east_wall_2027 import check_yifu_east_wall_2027
from refine_b066_east_lane_brick059 import check as check_b066_east_lane_brick059
from b023_sw_slot_recess import check as check_b023_sw_slot_recess
from b023_se_east_slot_recess import check as check_b023_se_east_slot_recess
from refine_dorm10_ne_four_levels114 import check as check_dorm10_ne_four_levels114
from refine_teach10_east_upper_2027 import check_teach10_east_upper_2027
from refine_west_field_slots_2027 import check as check_west_field_slots_2027
from refine_dorm14_west_undercroft104 import check as check_dorm14_west_undercroft104
from teach14_north_display_shelters import check as check_teach14_north_display_shelters
from refine_teach3_east_upper_2027 import check_teach3_east_upper_2027
from refine_west_field_outer_apron import check as check_west_field_outer_apron
from admin_inner_fold_reveals import check as check_admin_inner_fold_reveals
from refine_teach10_south_tip_2027 import check_teach10_south_tip_2027
from refine_dorm9_east_south_beam2023 import check as check_dorm9_east_south_beam2023
from refine_b032_east_upper_2027 import check_b032_east_upper_2027
from refine_b032_south_upper_2027 import check as check_b032_south_upper_2027
from refine_leiyuan_west_curved_walk117 import check as check_leiyuan_west_curved_walk117
from refine_teach2_nw_upper_2027 import check_teach2_nw_upper_2027
from teach14_west_service_door import check as check_teach14_west_service_door
from refine_gym_north_grass_walk_2027 import check as check_gym_north_grass_walk_2027
from refine_dorm16_ne_glazed_return085 import check as check_dorm16_ne_glazed_return085
from refine_dorm16_north_canopy087 import check as check_dorm16_north_canopy087
from refine_dorm15_east_lamps083 import check as check_dorm15_east_lamps083
from refine_b014_roof_fields2027 import check as check_b014_roof_fields2027
from refine_b030_west_mid_2027 import check_b030_west_mid_2027
from refine_b027_north_groundcover_2027 import check as check_b027_north_groundcover_2027
from b065_north_cladding import check as check_b065_north_cladding
from refine_teach4_south_tip_2027 import check_teach4_south_tip_2027
from refine_teach1_south_lawn_2027 import check as check_teach1_south_lawn_2027
from refine_b022_east_north_eave095 import check as check_b022_east_north_eave095
from refine_teach13_east_parking_apron2027 import check as check_teach13_east_parking_apron2027
from refine_testing_south_upper_2027 import check_testing_south_upper_2027
from b064_east_lower_reveals import check as check_b064_east_lower_reveals
from teach12_east_reveals import check as check_teach12_east_reveals
from refine_admin_east_apron2027 import check as check_admin_east_apron2027
from refine_teach14_east_apron2027 import check as check_teach14_east_apron2027
from b105_east_south_lawn import check as check_b105_east_south_lawn
from refine_teach5_east_soffit_2027 import check_teach5_east_soffit_2027
from refine_gym_south_approach_maker import check as check_gym_south_approach_maker
from refine_staff_library_platform095 import check as check_staff_library_platform095
from refine_yifu_east_cap_2027 import check_yifu_east_cap_2027
from refine_teaching_lane_east_extension2027 import check as check_teaching_lane_east_extension2027
from b036_nw_corner_louvers import check as check_b036_nw_corner_louvers
from b031_south_upper_reveals import check as check_b031_south_upper_reveals
from refine_gym_southeast_stair_maker import check as check_gym_southeast_stair_maker
from refine_teach13_east_upper_2027 import check_teach13_east_upper_2027
from refine_teach5_south_lower_2027 import check_teach5_south_lower_2027
from refine_senyuan_entry import check as check_senyuan_entry
from refine_dorm15_north_outer081 import check as check_dorm15_north_outer081
from refine_dorm14_south_louver_boxes114 import check as check_dorm14_south_louver_boxes114
from refine_miaoyuan_rill067 import check_miaoyuan_rill067
from refine_dorm14_east_link import check as check_dorm14_east_link
from refine_dorm10_south_green111 import check as check_dorm10_south_green111
from refine_east_main_football import check_east_main_football
from refine_b022_west_return import check_b022_west_return
from refine_b022_west_middle import check as check_b022_west_middle
from refine_history_south_hut084 import check as check_history_south_hut084
from east_pair_side_courts import check_east_pair_side_courts
from refine_east_north_basketball import check_east_north_basketball
from refine_east_small_field import check_east_small_field
from dorm17_ne_forecourt import check_dorm17_ne_forecourt
from refine_dorm10_east113 import check as check_dorm10_east113
from refine_xinshengdai_paths import check as check_xinshengdai_paths
from check_b047_north import check_b047_north
from check_b066_west import check_b066_west
from refine_b066_south_return import check_b066_south_return
from refine_b066_north_door import check_b066_north_door
from check_b066_south_facade import check_b066_south_facade
from check_b066_east_facade import check_b066_east_facade
from check_b066_north_facade import check_b066_north_facade
from check_b066_steel_truss import check_b066_steel_truss
from check_qiuzhen_west_mouth import verify_qiuzhen_west_mouth
from check_qiuzhen_b066_frontage import verify_qiuzhen_b066_frontage
from check_dining_north_access import verify_dining_north_access
from refine_dining_west_bollards import check as check_dining_west_bollards
from refine_b030_low_hall import check as check_b030_low_hall
from refine_b030_identity_2027 import check as check_b030_identity_2027
from refine_dining_north_forecourt import check as check_dining_north_forecourt
from refine_dining_southeast_lamps import check as check_dining_southeast_lamps
from refine_dining_south_highface import check as check_dining_south_highface
from refine_dorm16_dual_globe118 import check as check_dorm16_dual_globe118
from refine_dorm16_north_lamp_markings import check as check_dorm16_north_lamp_markings
from refine_dorm16_east_south import check as check_dorm16_east_south
from check_gym_northeast_stair import check_gym_northeast_stair
from refine_dorm9_lawn_edge import check_dorm9_lawn_edge
from refine_dorm19_arcades import check_dorm19_arcades
from refine_dorm19_lintels import check_dorm19_lintels
from refine_dorm19_street import check_dorm19_street
from refine_dorm19_west import check_dorm19_west
from refine_dorm19_east_upper import check_dorm19_east_upper
from check_dorm19_east import check_dorm19_east
from check_dorm19_south_entry import check_dorm19_south_entry
from check_dorm19_south_east_return import check_dorm19_south_east_return
from check_dorm19_south_west_return import check_dorm19_south_west_return
from check_dorm19_southwest_lowwall import check_dorm19_southwest_lowwall
from check_dorm19_east_inner_upper import check_dorm19_east_inner_upper
from check_dorm19_b1_side_stairs import check_dorm19_b1_side_stairs
from check_dorm19_east_corner_cells import check_dorm19_east_corner_cells
from check_dorm19_west_corner_cells import check_dorm19_west_corner_cells
from check_dorm19_south_middle import check_dorm19_south_middle
from refine_b012_chimney_2026 import check as check_b012_chimney_2026
from check_dorm19_east_inner_ledge_correction import check_dorm19_east_inner_ledge_correction
from check_dorm17_west import check_dorm17_west
from check_dorm17_northeast import check_dorm17_northeast
from check_dorm17_south_upper import check_dorm17_south_upper
from check_dorm17_southwest import check_dorm17_southwest
from check_dorm17_south_lower import check_dorm17_south_lower
from check_dorm17_north_door import check_dorm17_north_door
from check_dorm17_ne_entry import check_dorm17_ne_entry
from refine_dorm18_east_crown import SCOPE as B013_EAST_CROWN_SCOPE
from check_dorm18_eave import check_dorm18_eave
from check_dorm18_east_crown import check_dorm18_east_crown
from check_dorm18_south_crown import check_dorm18_south_crown
from check_dorm18_east_returns import check_dorm18_east_returns
from check_dorm18_canopy_row import check_dorm18_canopy_row
from refine_dorm18_east_returns import SCOPE as B013_EAST_RETURNS_SCOPE
from refine_dorm18_south_crown import SCOPE as B013_SOUTH_CROWN_SCOPE
from refine_dorm18_eave import BANDS, HIDE, INFILL, SHAPE, SWITCH
from check_health_north import check_health_north
from check_library_west import check_library_west
from check_library_east import check_library_east
from check_library_east_entry import check_library_east_entry
from refine_zhongbei_south_markings import check_zhongbei_south_markings
from refine_yaolan_notice_shelter import check_yaolan_notice_shelter
from refine_yaolan_stone import check_yaolan_stone
from leiyuan_sign import check as check_leiyuan_sign
from leiyuan_north_walk import check as check_leiyuan_north_walk
from yaolan_map_sign import check as check_yaolan_map_sign
from yaolan_tree_pits import check as check_yaolan_tree_pits
from staff_library import check as check_staff_library
from dorm16_forecourt import check as check_dorm16_forecourt
from refine_jinshiping_east import check_jinshiping_east
from refine_teach2_south_lawn import check_teach2_south_lawn
from check_library_returns import check_library_returns
from check_library_terrace import check_library_terrace
from check_library_north import check_library_north
from check_library_ribs import check_library_ribs
from refine_teach2_parking import check_teach2_parking
from check_diagonal_grove import check_diagonal_grove
from check_jingyuan_sward import check_jingyuan_sward
from jingyuan_bamboo_walk import verify as verify_jingyuan_bamboo_walk
from southwing_north_garden import check as check_southwing_north_garden
from refine_east_gate_south_hut import check_east_gate_south_hut
from refine_teach10_north_upper import check_teach10_north_upper
from b101_open_strip import check as check_b101_open_strip
from refine_teach12_frontage import check as check_teach12_frontage
from refine_gym_east_paving import check as check_gym_east_paving
from refine_leiyuan_pavilion import check as check_leiyuan_pavilion
from refine_dorm_west_walk import check as check_dorm_west_walk
from refine_b022_court import check as check_b022_court
from refine_rose096 import check as check_rose096
from refine_northroad_link import check as check_northroad_link
from refine_northroad_surface import check as check_northroad_surface
from refine_southspur104 import check as check_southspur104
from refine_southspur_surface import check as check_southspur_surface
from refine_plants104 import check as check_plants104
from refine_court104 import check as check_court104
from refine_court104_fragments import check as check_court104_fragments
from refine_westplaza106 import check as check_westplaza106
from refine_summer_conifers import check as check_summer_conifers
from refine_conference_east_lawn107 import check as check_conference_east_lawn107
from refine_yaolan_sw_display import check as check_yaolan_sw_display
from refine_westfield_north_flower import check as check_westfield_north_flower
from refine_yaolan_stone_pavers import check as check_yaolan_stone_pavers
from refine_conference_road108_marking import check as check_conference_road108_marking
from refine_conference_south_walk108 import check as check_conference_south_walk108
from refine_dorm14_south_upper114 import check as check_dorm14_south_upper114
from refine_dorm14_south_paving114 import check as check_dorm14_south_paving114
from refine_gym_north_apron111 import check as check_gym_north_apron111
from refine_leiyuan_red_roof118 import check as check_leiyuan_red_roof118
from refine_leiyuan_northeast_edge119 import check as check_leiyuan_northeast_edge119
from refine_dorm10_south_visible import check as check_dorm10_south_visible
from refine_dorm10_south_recess import check as check_dorm10_south_recess
from refine_dorm10_south_lawn import check as check_dorm10_south_lawn
from refine_frontage105 import check as check_frontage105
from refine_frontage106_notice import check as check_frontage106_notice
from refine_southbeds105 import check as check_southbeds105
from refine_pergola105 import check as check_pergola105, MARK as PERGOLA105_MARK
from refine_summer_west_roof import check as check_summer_west_roof
from refine_northstairs098 import check as check_northstairs098
from refine_northbeds098 import check as check_northbeds098
from refine_plaza_surface import check as check_plaza_surface
from refine_b022_surface import check as check_b022_surface
from check_dorm9_west import check as check_dorm9_west
from dorm17_north_apron import check as check_dorm17_north_apron
from dorm17_north_lawn import check as check_dorm17_north_lawn
from dorm17_west_lawn import check as check_dorm17_west_lawn
from dorm17_west_path import check as check_dorm17_west_path
from dorm17_south_walk import check as check_dorm17_south_walk
from check_teach5_west_south import check_teach5_west_south
from refine_teach5_west_north import check_teach5_west_north
from refine_senyuan_ginkgos import check_senyuan_ginkgos
from refine_senyuan_canopy import check_senyuan_canopy
from check_east_gate_diagonal_road import check_east_gate_diagonal_road
from check_yaolan_east_road import check_yaolan_east_road
from check_teach2_north import check_teach2_north
from refine_teach2_nw_wing import check_teach2_nw_wing
from refine_teach2_ne_wing import check_teach2_ne_wing
from check_teach2_west import check_teach2_west
from check_conference_north import check_conference_north
from check_teach4_west import check_teach4_west
from check_teach4_north import check_teach4_north
from check_teach4_north_drain import check_teach4_north_drain
from refine_teach4_wing_entry import check as check_teach4_wing_entry
from refine_teach4_south_narrow import check_teach4_south_narrow
from check_teach3_west import check_teach3_west
from refine_teach3_west_wing_return import check_teach3_west_wing_return, MARK as TEACH3_WEST_RETURN_MARK
from refine_teach3_west import MARK as TEACH3_WEST_MARK
from refine_teach3_math_canopy import check_teach3_math_canopy, MARK as TEACH3_MATH_CANOPY_MARK
from check_zhongbei_approach_road import check_zhongbei_approach_road
from check_dorm19_vehicle_entry import check_dorm19_vehicle_entry
from refine_dorm19_north_returns import check_dorm19_north_returns
from refine_dorm14_east_ends import check as check_dorm14_east_ends
from refine_dorm9_east_upper085 import check as check_dorm9_east_upper085
from refine_outdoor_climbing_wall import check_outdoor_climbing_wall
from check_zhongbei_gate import check_zhongbei_gate
from zhongbei_gate_forecourt import check as check_zhongbei_gate_forecourt
from check_east_gate_fixed import check_east_gate_fixed
from refine_east_gate_fixed_north import check_east_gate_fixed_north
from refine_east_gate_garden_stones import check_east_gate_garden_stones
from refine_east_gate_info_cabinet import check_east_gate_info_cabinet
from check_ne_gate_low_rows import check_rendered_ne_rows
from check_ne_gate_parcel_strip import check_rendered_ne_parcel
from refine_museum_ginkgo_crowns import check_museum_ginkgo_crowns
from refine_scope_correction import verify_scope, MARK as SCOPE_CUT_MARK
from check_east_gate_letters import check_east_gate_letters
from check_zhongbei_ginkgos import check_zhongbei_ginkgos
from check_zhongbei_gate_hardware import check_zhongbei_gate_hardware
from refine_east_tree_crowns import check_east_tree_crowns
from refine_b015_ginkgo import check_b015_ginkgo
from check_dongxu_sward import check_dongxu_sward
from check_health_center import check_health_center
from check_dorm16_9 import check_dorm16_9
from check_dorm16_door import verify as check_dorm16_door
from build_integrated import SOUTH_DORM_VIEWS, HEALTH_VIEWS, LECTURE_VIEWS, DONGXU_VIEWS, EAST_PAIR_VIEWS, B025_VIEWS, B033_VIEW, STAND_VIEWS, WEST_TRACK_VIEWS, TEACH12_SIGN_VIEWS, EAST1_ROSE_VIEWS
from check_teach2_corner import study_teach2_corner
from refine_teach2_corner import VIEW as TEACH2_CORNER_VIEW
from refine_teach2_sw_stair import check_teach2_sw_stair
from check_teaching13_west import check_teaching13_west
from refine_teaching13_west import SCOPE as B011_WEST_SCOPE, VIEWS as TEACHING13_WEST_VIEWS
from check_canteens import check_canteens
from refine_canteens import VIEWS as CANTEEN_VIEWS
from check_dorm_east import check_dorm_east
from refine_dorm_east import VIEWS as DORM_VIEWS
from refine_yifu import YIFU_VIEWS
from qc_admin_building import check_admin
from refine_dining_b036 import VIEWS as DINING_VIEWS
from refine_research import RESEARCH_VIEWS

OFFICIAL_GYM={
    81848566,81848569,84372517,81848567,84372518,81848568,84372519,
    84372520,81848581,81848571,84372521,81848579,81848582,81848572,
    81848573,81848575,81848580,81848577,81848576,84372522,81848574,
}

def check_static_eave_controls(scene):
    """Permit only local, frame-independent couplings to the B013 revision switch."""
    (root,) = [o for o in scene.objects if o.get("档案编号") == "B013" and o.get("地图ID")]
    modifier_paths = {f'modifiers["{HIDE}"].show_{view}' for view in ("viewport", "render")}
    crown = bpy.data.collections[B013_EAST_CROWN_SCOPE]
    enabled_meshes = {bpy.data.objects[INFILL], bpy.data.objects[BANDS]} | set(crown.all_objects)
    enabled_meshes.update(bpy.data.collections[B013_SOUTH_CROWN_SCOPE].all_objects)
    enabled_meshes.update(bpy.data.collections[B013_EAST_RETURNS_SCOPE].all_objects)
    enabled_meshes.update(bpy.data.collections[B013_WEST_ROOF_SCOPE].all_objects)

    def expected(driver, expression):
        assert driver.is_simple_expression and driver.expression == expression
        (var,) = driver.variables
        assert var.name == "enabled" and var.type == "SINGLE_PROP"
        assert var.targets[0].id == root and var.targets[0].data_path == f'["{SWITCH}"]'

    for obj in bpy.data.objects:
        animation = obj.animation_data
        if animation:
            assert not animation.action and not animation.nla_tracks
            if animation.drivers:
                assert obj in enabled_meshes and obj.parent == root
                assert {f.data_path for f in animation.drivers} == modifier_paths
                for f in animation.drivers:
                    expected(f.driver, "1-enabled")
        keys = getattr(obj.data, "shape_keys", None)
        if keys and keys.animation_data:
            record = keys.animation_data
            assert not record.action and not record.nla_tracks
            if record.drivers:
                assert obj == root or obj.parent == root
                (f,) = record.drivers
                assert f.data_path == f'key_blocks["{SHAPE}"].value'
                expected(f.driver, "enabled")
    assert not bpy.data.actions


def child_collections(root):
    yield root
    for col in root.children: yield from child_collections(col)

def is_replaced_b008_plate(o):
    return (o.type=="MESH" and o.parent and o.parent.get("档案编号")=="B008" and
            any(m and m.name.startswith("楼名磨砂灰牌") for m in o.data.materials))

def check_dining_views(scene):
    """Check actual north glyph faces and the three upper glazing bands facing the plaza."""
    bpy.context.window.scene=scene
    dg=bpy.context.evaluated_depsgraph_get()
    north=scene.objects[DINING_VIEWS["dining-north"][0]]
    plaza=scene.objects[DINING_VIEWS["dining-plaza"][0]]
    def visible(o,cam,point):
        projection=world_to_camera_view(scene,cam,point)
        if not (0<projection.x<1 and 0<projection.y<1 and projection.z>0):
            return False
        start=cam.matrix_world.translation
        ray=point-start
        hit,_,_,_,found,_=scene.ray_cast(dg,start,ray.normalized(),distance=ray.length+.003)
        return hit and found==o
    group,=[c for c in scene.collection.children_recursive if c.name.startswith("11 · B036 餐饮中心")]
    parts=list(group.all_objects)
    assert all(not o.hide_viewport and not o.hide_render for o in parts)
    for mesh in (o.data for o in parts if o.type=="MESH"):
        assert mesh.polygons and not mesh.validate(verbose=False),mesh.name
    signs=[o for o in parts if o.type=="FONT"]
    assert len(signs)==6 and len({o.data.font for o in signs})==1
    for o in signs:
        assert o.matrix_world.to_3x3().determinant()>.99 and o.data.extrude>0
        ev=o.evaluated_get(dg)
        glyph=ev.to_mesh()
        front=max((p for p in glyph.polygons if p.normal.z>.99),key=lambda p:p.area)
        point=o.matrix_world@front.center
        ev.to_mesh_clear()
        assert visible(o,north,point),o.name
    arc,=[o for o in parts if o.name.startswith("东弧段 · 可编辑玻璃窗分樘")]
    panes=[p for p in arc.data.polygons if p.normal.x>.65]
    assert len(panes)==3*15
    rows={round(p.center.z,2) for p in panes}
    assert len(rows)==3
    for z in rows:
        assert any(visible(arc,plaza,arc.matrix_world@p.center)
                   for p in panes if round(p.center.z,2)==z),z
    return {"north_visible_glyphs":len(signs),"arc_panes":len(panes),"plaza_visible_rows":len(rows)}

p=argparse.ArgumentParser(description=__doc__)
p.add_argument("--rooms",default=21,type=int)
p.add_argument("--layers",type=Path,default=HERE.parent/"conference-east"/"scope-layers.json.gz")
a=p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
exterior=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
if exterior.get(SCOPE_CUT_MARK):
    with gzip.open(a.layers,"rt") as f: active_layers=json.load(f)
    readback=verify_scope(exterior)
    readback["zhongbei_south_markings"]=check_zhongbei_south_markings(exterior)
    readback["yaolan_notice_shelter"]=check_yaolan_notice_shelter(exterior)
    readback["yaolan_stone"]=check_yaolan_stone(exterior)
    readback["leiyuan_sign"]=check_leiyuan_sign(exterior)
    readback["leiyuan_north_walk"]=check_leiyuan_north_walk(exterior)
    readback["yaolan_map_sign"]=check_yaolan_map_sign(exterior)
    readback["yaolan_tree_pits"]=check_yaolan_tree_pits(exterior)
    readback["staff_library"]=check_staff_library(exterior,active_layers)
    readback["dorm16_forecourt"]=check_dorm16_forecourt(exterior,active_layers)
    readback["jinshiping_east"]=check_jinshiping_east(exterior)
    readback["B009_south_lawn"]=check_teach2_south_lawn(exterior)
    readback["B066_west"]=check_b066_west(exterior,active_layers)
    readback["B066_south_return"]=check_b066_south_return(exterior)
    readback["B066_north_door"]=check_b066_north_door(exterior)
    readback["B066_south_facade"]=check_b066_south_facade(exterior)
    readback["B066_east_facade"]=check_b066_east_facade(exterior)
    readback["B066_north_facade"]=check_b066_north_facade(exterior)
    readback["B066_steel_truss"]=check_b066_steel_truss(exterior)
    readback["qiuzhen_west_mouth"]=verify_qiuzhen_west_mouth(exterior)
    readback["qiuzhen_b066_frontage"]=verify_qiuzhen_b066_frontage(exterior)
    readback["dining_north_access"]=verify_dining_north_access(exterior)
    readback["dining_west_bollards"]=check_dining_west_bollards(exterior)
    readback["B030_low_hall"]=check_b030_low_hall(exterior)
    readback["B030_identity_2027"]=check_b030_identity_2027(exterior,active_layers)
    readback["dining_north_forecourt"]=check_dining_north_forecourt(exterior)
    readback["B036_north_west_ribs"]=check_north_west_ribs(exterior,active_layers)
    readback["gym_northeast_stair"]=check_gym_northeast_stair(exterior)
    readback["B028_west_door"]=check_dorm16_door(exterior,active_layers)
    # Validate the current 34m geometry first; old coordinate-specific gates are
    # invoked unchanged while the module temporarily restores the prior transform.
    readback["B038_south_registered"]=check_b038_south_registered(exterior,active_layers)
    readback["B038_height"]=readback["B038_south_registered"].pop("historical_height")
    b038_history=readback["B038_height"]["historical_rollback_checks"]
    readback["B038_south"]=b038_history["south"]
    readback["b038_east"]=b038_history["east"]
    readback["B038_north_rebuild"]=b038_history["north"]
    readback["B038_roof_2026"]=b038_history["roof"]
    readback["B022_west_return"]=check_b022_west_return(exterior,active_layers)
    readback["B022_west_middle"]=check_b022_west_middle(exterior)
    readback["teaching_lane_terminal"]=check_lane_terminal(exterior)
    readback["B024_south_lawn_edge"]=check_dorm9_lawn_edge(exterior)
    readback["B014_B015_dorms"]=check_dorm_east(exterior)
    assert exterior["宿舍新增外立面网格"] == sum(x["editable_meshes"] for x in readback["B014_B015_dorms"].values())
    readback["B105_north_plaque"]=check_teach14_north_plaque(exterior,active_layers)
    readback["north_east_rows"]=check_rendered_ne_rows(exterior)
    readback["parcel_station"]=check_rendered_ne_parcel(exterior,active_layers)
    readback["north_gate"]=check_zhongbei_gate(exterior)
    readback["north_gate_open"]=check_zhongbei_gate_hardware(exterior)
    readback["north_approach"]=check_zhongbei_approach_road(exterior,active_layers)
    readback["B012_vehicle_entry"]=check_dorm19_vehicle_entry(exterior,active_layers)
    readback["B009_north"]=check_teach2_north(exterior,active_layers)
    readback["B009_west"]=check_teach2_west(exterior,active_layers)
    readback["B009_nw_wing"]=check_teach2_nw_wing(exterior,active_layers)
    readback["B009_ne_wing"]=check_teach2_ne_wing(exterior,active_layers)
    readback["B009_sw_stair"]=check_teach2_sw_stair(exterior,active_layers)
    readback["B029_west"]=check_teach4_west(exterior,active_layers)
    readback["B029_north"]=check_teach4_north(exterior,active_layers)
    readback["B029_north_drain"]=check_teach4_north_drain(exterior,active_layers)
    readback["B029_wing_entry"]=check_teach4_wing_entry(exterior,active_layers)
    readback["B029_south_narrow"]=check_teach4_south_narrow(exterior,active_layers)
    readback["B023_north_stone"]=check_conference_north(exterior)
    readback["B008_west"]=check_teach3_west(exterior,active_layers)
    readback["B008_west_wing_return"]=check_teach3_west_wing_return(exterior,active_layers)
    readback["B008_math_canopy"]=check_teach3_math_canopy(exterior,active_layers)
    readback["B007_west"]=check_teach1_west(exterior,active_layers)
    readback["B010_east_northern"]=check_research_east_northern(exterior,active_layers,check_old=True)
    readback["B010_east_upper"]=readback["B010_east_northern"]["historical_rollback_checks"]["historical_south_east"]
    readback["B010_north_street"]=check_research_north_street(exterior,active_layers)
    readback["B010_west_street"]=readback["B010_east_northern"]["historical_rollback_checks"]["historical_west"]
    readback["B021_east"]=check_dorm17_east(exterior,active_layers)
    readback["B016_wings"]=check_library_west(exterior)
    readback["B016_east"]=check_library_east(exterior)
    readback["B016_east_entry"]=check_library_east_entry(exterior)
    readback["B016_returns"]=check_library_returns(exterior)
    readback["B016_terrace"]=check_library_terrace(exterior)
    readback["B016_north"]=check_library_north(exterior)
    readback["B016_ribs"]=check_library_ribs(exterior)
    readback["B011_west_upper"]=check_teach13_west_upper(exterior,active_layers)
    readback["B011_sw_openings"]=check_teach13_sw_openings(exterior,active_layers)
    readback["teach2_east_parking"]=check_teach2_parking(exterior)
    readback["jingyuan_trees"]=check_diagonal_grove(exterior,active_layers)
    readback["jingyuan_sward"]=check_jingyuan_sward(exterior,active_layers)
    readback["jingyuan_bamboo_walk"]=verify_jingyuan_bamboo_walk(exterior)
    readback["southwing_north_garden"]=check_southwing_north_garden(exterior,active_layers)
    readback["east_gate_south_hut"]=check_east_gate_south_hut(exterior)
    readback["B033_north_upper"]=check_teach10_north_upper(exterior)
    readback["b101_open_strip"]=check_b101_open_strip(exterior,active_layers)
    readback["teach12_frontage"]=check_teach12_frontage(exterior)
    readback["gym_east_paving"]=check_gym_east_paving(exterior)
    readback["leiyuan_pavilion"]=check_leiyuan_pavilion(exterior)
    readback["dorm_west_walk"]=check_dorm_west_walk(exterior)
    readback["B022_court"]=check_b022_court(exterior)
    readback["rose096_corner"]=check_rose096(exterior)
    readback["dorm14_east_link"]=check_dorm14_east_link(exterior)
    readback["northroad098_link"]=check_northroad_link(exterior)
    readback["southspur104"]=check_southspur104(exterior)
    readback["plants104"]=check_plants104(exterior)
    readback["court104"]=check_court104(exterior)
    readback["frontage105"]=check_frontage105(exterior)
    readback["southbeds105"]=check_southbeds105(exterior)
    readback["south_pergola105"]=check_pergola105(exterior)
    readback["summer_west_roof"]=check_summer_west_roof(exterior)
    readback["north_stairs098"]=check_northstairs098(exterior)
    readback["north_beds098"]=check_northbeds098(exterior)
    readback["summer_plaza_continuous_surface"]=check_plaza_surface(exterior)
    readback["B022_continuous_surface"]=check_b022_surface(exterior)
    readback["northroad098_continuous_surface"]=check_northroad_surface(exterior)
    readback["southspur104_continuous_surface"]=check_southspur_surface(exterior)
    readback["court104_same_brick_fragments"]=check_court104_fragments(exterior)
    readback["westplaza106_retaining_edge"]=check_westplaza106(exterior)
    readback["summer_conifers"]=check_summer_conifers(exterior)
    readback["summer_stone_platform"]=check_summer_stone_platform(exterior)
    readback["summer_stage_west_beds"]=check_summer_stage_west_beds(exterior)
    readback["drilling_practice_low"]=check_drilling_practice_low(exterior)
    readback["gym_west_roof"]=check_gym_west_roof(exterior)
    readback["miaoyuan_rill067"]=check_miaoyuan_rill067(exterior,active_layers)
    readback["summer_name_sign"]=check_summer_name_sign(exterior)
    readback["dorm15_east_visible"]=check_dorm15_east_visible(exterior)
    readback["testing_nw_2027"]=check_testing_nw_2027(exterior,active_layers)
    readback["admin_roof_core_2027"]=check_admin_roof_core(exterior)
    readback["miaoyuan_stepping070"]=check_miaoyuan_stepping070(exterior,active_layers)
    readback["dorm9_15_display_cases"]=check_dorm9_15_display_cases(exterior)
    readback["east_gate_south_hut_windows"]=check_east_gate_south_hut_windows(exterior)
    readback["b036_glass_core2026"]=check_b036_glass_core2026(exterior)
    readback["b016_roof_fields"]=check_b016_roof_fields(exterior)
    readback["dorm9_ne_lower084"]=check_dorm9_ne_lower084(exterior)
    readback["b038_west_corner"]=b038_history["west"]
    readback["teach5_north_return_2027"]=check_teach5_north_return_2027(exterior,active_layers)
    readback["b036_southeast_arc"]=check_b036_southeast_arc(exterior)
    readback["teach13_roof_fields"]=check_teach13_roof_fields(exterior)
    readback["dorm10_north_roof_block2025"]=check_dorm10_north_roof_block2025(exterior)
    readback["b038_northwest_belt_historical"]=readback["B038_north_rebuild"]["historical_rollback_checks"]["historical_west_belt"]
    readback["testing_north_end_2027"]=check_testing_north_end_2027(exterior,active_layers)
    readback["summer_notice106"]=check_summer_notice106(exterior)
    readback["B065_roof_transition"]=check_b065_roof_transition(exterior)
    readback["B007_north_top"]=check_b007_north_top(exterior,active_layers)
    readback["east_football_practice_wall"]=check_east_football_practice_wall(exterior,active_layers)
    readback["B014_rear_awnings104"]=check_dorm14_rear_awnings104(exterior)
    readback["summer_west_foliage_clear"]=check_summer_west_foliage_clear(exterior)
    readback["B007_nw_wing"]=check_b007_nw_wing(exterior,active_layers)
    readback["B017_roof_fields"]=check_yifu_roof_fields(exterior)
    readback["B024_south_plaque113"]=check_dorm9_south_plaque113(exterior)
    readback["east_field_tree_row"]=check_east_field_tree_row(exterior,active_layers)
    readback["leiyuan_west_landing"]=check_leiyuan_west_landing(exterior)
    readback["B020_roof_pairs"]=check_lecture_roof_pairs(exterior)
    readback["east_gate_north_rock"]=check_east_gate_north_rock(exterior)
    readback["B032_street_two_storeys"]=check_b032_street_two_storeys(exterior,active_layers,check_old=True)
    readback["B032_roof_projection"]=readback["B032_street_two_storeys"]["old_roof_check"]
    readback["yaolan_stone_small_sign"]=check_yaolan_stone_small_sign(exterior)
    readback["gym_ne_forecourt"]=check_gym_ne_forecourt(exterior)
    readback["B019_roof_fields"]=check_teach12_roof_fields(exterior)
    readback["east_gate_lawn_overlap"]=check_east_gate_lawn_overlap(exterior)
    readback["B064_east_low_trees"]=check_b064_east_low_trees(exterior,active_layers)
    readback["B024_east_se_lower2025"]=check_dorm9_se_lower2025(exterior)
    readback["xinshengdai_fossilwood"]=check_xinshengdai_fossilwood(exterior)
    readback["B008_roof_end_bars"]=check_teach3_roof_end_bars(exterior)
    readback["east_pair_drying_racks"]=check_east_pair_drying_racks(exterior)
    readback["B021_north_roof_fields"]=check_b021_north_roof(exterior,active_layers,check_old=True)
    readback["B021_south_roof_fields"]=readback["B021_north_roof_fields"]["old_south_and_court_check"]
    readback["B021_court_core"]=readback["B021_south_roof_fields"]["old_courtyard_check"]
    readback["B014_south_louver_boxes114"]=check_dorm14_south_louver_boxes114(exterior)
    readback["xinshengdai_east_rock"]=check_xinshengdai_east_rock(exterior)
    readback["B009_roof_fields"]=check_teach2_roof_fields(exterior)
    readback["B012_roof_boxes"]=check_b012_roof_boxes(exterior,active_layers)
    readback["B025_west_top_extension"]=check_testing_west_top_extension(exterior,active_layers)
    readback["B015_east_planters113"]=check_dorm10_east_planters113(exterior)
    readback["senyuan_dili"]=check_senyuan_dili(exterior)
    readback["B029_roof_forms"]=check_teach4_roof_forms(exterior)
    readback["B038_northeast_red_historical"]=readback["B038_north_rebuild"]["historical_rollback_checks"]["historical_east_red"]
    readback["B025_west_return_runs"]=check_testing_west_return_runs(exterior,active_layers)
    readback["B026_east_more081"]=check_dorm15_east_more081(exterior)
    readback["B016_east_planters"]=check_library_east_planters(exterior)
    readback["B016_east_paving"]=check_library_east_paving(exterior)
    readback["B105_roof_projections"]=check_teach14_roof_projections(exterior)
    readback["B006_south_lower_2027"]=check_teach5_south_lower_2027(exterior,active_layers)
    readback["B026_north_outer081"]=check_dorm15_north_outer081(exterior)
    readback["senyuan_entry"]=check_senyuan_entry(exterior)
    readback["senyuan_south_curb"]=readback["senyuan_entry"]["prior_curb_historical_probes"]
    readback["conference_east_lawn107"]=check_conference_east_lawn107(exterior)
    readback["yaolan_sw_display"]=check_yaolan_sw_display(exterior)
    readback["westfield_north_flower"]=check_westfield_north_flower(exterior)
    readback["yaolan_stone_pavers"]=check_yaolan_stone_pavers(exterior)
    readback["conference_road108_marking"]=check_conference_road108_marking(exterior)
    readback["frontage106_notice"]=check_frontage106_notice(exterior)
    readback["gym_north_apron111"]=check_gym_north_apron111(exterior)
    readback["zhongbei_gate_forecourt"]=check_zhongbei_gate_forecourt(exterior)
    readback["B021_west_lawn"]=check_dorm17_west_lawn(exterior)
    readback["dining_southeast_lamps"]=check_dining_southeast_lamps(exterior)
    readback["dining_south_highface"]=check_dining_south_highface(exterior)
    readback["dorm16_dual_globe118"]=check_dorm16_dual_globe118(exterior)
    readback["dorm16_north_lamp_markings"]=check_dorm16_north_lamp_markings(exterior)
    observed=check_dorm16_east_south(exterior)
    readback["dorm16_east_south"]={"collection":observed.name,"editable_meshes":len(observed.objects)}
    readback["dorm17_south_walk"]=check_dorm17_south_walk(exterior)
    readback["dorm14_south_upper114"]=check_dorm14_south_upper114(exterior)
    readback["conference_south_walk108"]=check_conference_south_walk108(exterior)
    readback["teach10_blue_shapes"]=check_teach10_blue_shapes(exterior,active_layers)
    readback["dorm17_west_path"]=check_dorm17_west_path(exterior,active_layers)
    readback["dorm10_south_lawn"]=check_dorm10_south_lawn(exterior)
    readback["dorm10_south_green111"]=check_dorm10_south_green111(exterior)
    readback["east_field_floodlights"]=check_east_field_floodlights(exterior,active_layers)
    readback["dorm14_south_paving114"]=check_dorm14_south_paving114(exterior)
    readback["dorm14_north_forecourt"]=check_dorm14_north_forecourt(exterior)
    readback["dorm10_north_annex105"]=check_dorm10_north_annex105(exterior)
    readback["dorm10_east113"]=check_dorm10_east113(exterior)
    readback["xinshengdai_paths"]=check_xinshengdai_paths(exterior)
    readback["teach3_north_lawn"]=check_teach3_north_lawn(exterior,active_layers)
    readback["dorm14_east_ends"]=check_dorm14_east_ends(exterior)
    readback["B014_plaza_2026"]=check_dorm14_plaza2026(exterior)
    readback["B015_hip_roofs"]=check_dorm10_hip_roofs(exterior)
    readback["B024_hip_roof"]=check_dorm9_hip_roof(exterior)
    readback["B007_roof_2026"]=check_b007_roof(exterior,active_layers)
    readback["B007_north_recess"]=check_b007_north_recess(exterior,active_layers)
    readback["B036_roof_cover"]=check_b036_roof_cover(exterior)
    readback["dorm9_east_upper085"]=check_dorm9_east_upper085(exterior)
    readback["outdoor_climbing_wall"]=check_outdoor_climbing_wall(exterior,active_layers)
    readback["climbing_refurbishment_2026"]=check_climbing_refurbishment(exterior,active_layers)
    readback["yifu_north_ramp"]=check_yifu_north_ramp(exterior,active_layers)
    readback["leiyuan_red_roof118"]=check_leiyuan_red_roof118(exterior)
    readback["leiyuan_northeast_edge119"]=check_leiyuan_northeast_edge119(exterior)
    check_dorm9_west(exterior)
    readback["B021_north_apron"]=check_dorm17_north_apron(exterior,active_layers)
    readback["dorm17_ne_forecourt"]=check_dorm17_ne_forecourt(exterior,active_layers)
    readback["B021_north_lawn"]=check_dorm17_north_lawn(exterior,active_layers)
    readback["B006_west_south_wing"]=check_teach5_west_south(exterior,active_layers)
    readback["B006_west_north_wing"]=check_teach5_west_north(exterior,active_layers)
    readback["B006_west_centre"]=check_teach5_west_centre(exterior,active_layers)
    readback["B006_roof"]=check_teach5_roof(exterior,active_layers)
    readback["B006_roof_mast"]=check_teach5_roof_mast(exterior,active_layers)
    readback["miaoyuan_platform067"]=check_miaoyuan_platform067(exterior,active_layers)
    readback["miaoyuan_platform068"]=check_miaoyuan_platform068(exterior,active_layers)
    readback["miaoyuan_rock069"]=check_miaoyuan_rock069(exterior,active_layers)
    readback["miaoyuan_west065"]=check_miaoyuan_west065(exterior,active_layers)
    readback["miaoyuan_sign065"]=check_miaoyuan_sign065(exterior,active_layers)
    readback["B026_north_court"]=check_dorm15_north_court(exterior)
    readback["B024_north_corner"]=check_dorm9_north_corner(exterior)
    readback["B015_south_visible"]=check_dorm10_south_visible(exterior)
    readback["B015_south_recess"]=check_dorm10_south_recess(exterior)
    readback["senyuan_ginkgos"]=check_senyuan_ginkgos(exterior,active_layers)
    readback["senyuan_canopy"]=check_senyuan_canopy(exterior,active_layers)
    readback["east_diagonal"]=check_east_gate_diagonal_road(exterior)
    readback["yaolan_east"]=check_yaolan_east_road(exterior,active_layers)
    readback["north_gate_ginkgos"]=check_zhongbei_ginkgos(exterior,active_layers)
    readback["B012_west"]=check_dorm19_west(exterior,active_layers)
    readback["B012_east_upper"]=check_dorm19_east_upper(exterior,active_layers)
    readback["B012_east"]=check_dorm19_east(exterior,active_layers)
    with gzip.open(HERE.parent.parent/"model"/"campus-layers.json.gz","rt") as f:
        full_layers=json.load(f)
    readback["B013_eave"]=check_dorm18_eave(exterior,full_layers)
    readback["B013_east_crown"]=check_dorm18_east_crown(exterior,full_layers)
    readback["B013_south_crown"]=check_dorm18_south_crown(exterior,full_layers)
    readback["B013_east_returns"]=check_dorm18_east_returns(exterior,full_layers)
    readback["B013_canopy_row"]=check_dorm18_canopy_row(exterior,full_layers)
    check_static_eave_controls(exterior)
    readback["B031_north"]=check_health_north(exterior,full_layers)
    readback["B025_southeast"]=check_teach11_southeast(exterior,full_layers,active_layers)
    readback["B025_roof_visible"]=check_testing_roof_visible(exterior,active_layers)
    readback["B012_arcades"]=check_dorm19_arcades(exterior,active_layers)
    readback["B012_lintels"]=check_dorm19_lintels(exterior,active_layers)
    readback["B012_north"]=check_dorm19_street(exterior,active_layers)
    readback["B012_north_returns"]=check_dorm19_north_returns(exterior,active_layers)
    readback["B012_south_entry"]=check_dorm19_south_entry(exterior,active_layers)
    readback["B012_south_east_return"]=check_dorm19_south_east_return(exterior,active_layers)
    readback["B012_south_west_return"]=check_dorm19_south_west_return(exterior,active_layers)
    readback["B012_southwest_wall"]=check_dorm19_southwest_lowwall(exterior,active_layers)
    readback["B012_east_inner_upper"]=check_dorm19_east_inner_upper(exterior,active_layers)
    readback["B012_b1_side_stairs"]=check_dorm19_b1_side_stairs(exterior,active_layers)
    readback["B012_east_corner_cells"]=check_dorm19_east_corner_cells(exterior,active_layers)
    readback["B012_west_corner_cells"]=check_dorm19_west_corner_cells(exterior,active_layers)
    readback["B012_south_middle"]=check_dorm19_south_middle(exterior,active_layers)
    readback["B012_chimney_2026"]=check_b012_chimney_2026(exterior,active_layers)
    readback["B012_west_inner_upper"]=readback["B012_chimney_2026"]["historical_west_inner_upper"]
    readback["B012_east_inner_ledge_correction"]=check_dorm19_east_inner_ledge_correction(exterior,active_layers)
    readback["B021_west"]=check_dorm17_west(exterior,active_layers)
    readback["B021_northeast"]=check_dorm17_northeast(exterior,active_layers)
    readback["B021_south_upper"]=check_dorm17_south_upper(exterior,active_layers)
    readback["B021_southwest"]=check_dorm17_southwest(exterior,active_layers)
    readback["B021_south_lower"]=check_dorm17_south_lower(exterior,active_layers)
    readback["B021_north_door"]=check_dorm17_north_door(exterior,active_layers)
    readback["B021_ne_entry"]=check_dorm17_ne_entry(exterior,active_layers)
    readback["B021_north"]=check_dorm17_north(exterior,active_layers)
    readback["east_gate_letters"]=check_east_gate_letters(exterior)
    readback["east_gate_fence"]=check_east_gate_fixed(exterior)
    readback["east_gate_north_fence"]=check_east_gate_fixed_north(exterior)
    readback["east_gate_garden_stones"]=check_east_gate_garden_stones(exterior)
    readback["east_gate_info_cabinet"]=check_east_gate_info_cabinet(exterior)
    readback["west_field_track"]=check_west_track(exterior,active_layers)
    readback["west_field_details"]=check_west_field_details(exterior,active_layers)
    readback["B026_B028_rooftops"]=check_dorm1516_rooftop_covers(exterior)
    readback["B095_north_stair"]=check_grandstand_north_stair(exterior,active_layers)
    readback["B095_grandstand"]=check_grandstand(exterior,active_layers,scoped=True)
    readback["B095_north_front_cages"]=check_grandstand_north_front_cages(exterior,active_layers)
    readback["B095_center_entry"]=check_grandstand_center_entry(exterior,active_layers)
    readback["B095_south_front_cages"]=check_grandstand_south_front_cages(exterior,active_layers)
    readback["B023_roof_fields"]=check_conference_roof_fields(exterior)
    readback["B023_south_roof_cover"]=check_conference_south_roof_cover(exterior)
    readback["B100_gable"]=check_b100_gable_2027(exterior,active_layers)
    readback["B028_east_hedges2023"]=check_dorm16_east_hedges2023(exterior)
    readback["B016_west_paving"]=check_library_west_paving(exterior)
    readback["B023_atrium_grid"]=check_conference_atrium_grid(exterior)
    readback["east_pair_hip_roofs"]=check_east_pair_hip_roofs(exterior,active_layers)
    readback["B099_roof_tone"]=check_b099_roof_tone_2027(exterior,active_layers)
    readback["B014_se_corner_paving114"]=check_dorm14_se_corner_paving114(exterior)
    readback["xinshengdai_west_spur"]=check_xinshengdai_west_spur(exterior)
    readback["NE_west_roof_gable"]=check_ne_west_roof_gable_2027(exterior,active_layers)
    readback["B015_northeast_apron114"]=check_dorm10_northeast_apron114(exterior)
    readback["B064_south_middle"]=check_b064_south_middle(exterior,active_layers)
    readback["west_north_blue_courts"]=check_west_north_blue_courts(exterior)
    readback["B012_south_court_paving"]=check_b012_south_court_paving(exterior,active_layers)
    readback["dorm9_west_mouth_stones"]=check_dorm9_west_mouth_stone_balls115(exterior)
    readback["yaolan_north_branch_widen"]=check_yaolan_north_branch_widen_2027(exterior,active_layers)
    readback["west_north_red_apron"]=check_west_north_red_apron(exterior)
    readback["B015_se_lawn113"]=check_dorm10_se_lawn113(exterior)
    readback["B033_west_apron_2027"]=check_teach10_west_apron_2027(exterior,active_layers)
    readback["B016_south_service"]=check_library_south_service(exterior)
    readback["B021_east_lawn_borders"]=check_b021_east_lawn_borders(exterior,active_layers)
    readback["B024_south_blank113"]=check_dorm9_south_blank113(exterior)
    readback["east_basket_east_seats_2027"]=check_east_basket_east_seats_2027(exterior,active_layers)
    readback["B029_west_return_entry"]=check_teach4_west_return_entry(exterior)
    readback["B022_west_eave"]=check_b022_west_eave(exterior)
    readback["teach2_parking_edge_2027"]=check_teach2_parking_edge_2027(exterior,active_layers)
    readback["B014_inner_march2026"]=check_dorm14_inner_march2026(exterior)
    readback["B031_hip_roof"]=check_b031_hip_roof(exterior)
    readback["B030_southwest_lawn"]=check_b030_southwest_lawn(exterior)
    readback["B008_entry_relocation"]=check_teach3_side_entry_relocate_2027(exterior,active_layers)
    readback["B015_north_stonebelt2025"]=check_dorm10_north_stonebelt2025(exterior)
    readback["B013_west_roof_blocks"]=check_b013_west_roof_blocks(exterior)
    readback["teach4_north_road_surface"]=check_teach4_north_road_surface(exterior)
    readback["B010_roof_forms"]=check_b010_roof_forms(exterior)
    readback["B014_north_mid096"]=check_dorm14_north_mid096(exterior)
    readback["yifu_south_garden_path_2027"]=check_yifu_south_garden_path_2027(exterior,active_layers)
    readback["B011_north_forecourt"]=check_teach13_north_forecourt(exterior)
    readback["miaoyuan_rill066_069"]=check_miaoyuan_rill066_069(exterior)
    readback["B028_northwest_lawn119"]=check_dorm16_northwest_lawn119(exterior)
    readback["B033_west_rock_display_2027"]=check_teach10_west_rock_display_2027(exterior)
    readback["gym_north_link"]=check_gym_north_link(exterior)
    readback["jingyuan_south_paths_2027"]=check_jingyuan_south_paths_2027(exterior)
    readback["B028_north_stair087"]=check_dorm16_north_stair087(exterior)
    readback["B065_east_forecourt"]=check_museum_east_forecourt(exterior)
    readback["yaoyuan_name_sign_2027"]=check_yaoyuan_name_sign_2027(exterior)
    readback["B028_ne_planters087"]=check_dorm16_ne_planters087(exterior)
    readback["senyuan_sign_bench"]=check_senyuan_sign_bench(exterior)
    readback["yifu_north_walk_2027"]=check_yifu_north_walk_2027(exterior,active_layers)
    readback["B015_north_pipes2025"]=check_dorm10_north_pipes2025(exterior)
    readback["B018_west_court"]=check_admin_west_court_link(exterior)
    readback["teach11_south_road_edges_2027"]=check_teach11_south_road_edges_2027(exterior,active_layers)
    readback["B014_ne_apron096"]=check_dorm14_ne_apron096(exterior)
    readback["qiushi_south_island"]=check_qiushi_south_island(exterior)
    readback["B098_gable_2027"]=check_b098_gable_2027(exterior,active_layers)
    readback["teach2_south_forecourt_2027"]=check_teach2_south_forecourt_2027(exterior,active_layers)
    readback["yaolan_corner_sidewalk"]=check_yaolan_corner_sidewalk(exterior)
    readback["B096_gable_2027"]=check_b096_gable_2027(exterior,active_layers)
    readback["B024_southwest_lawn113"]=check_dorm9_southwest_lawn113(exterior)
    readback["teach2_opposite_grove_2027"]=check_teach2_opposite_grove_2027(exterior,active_layers)
    readback["teach4_east_walk"]=check_teach4_east_walk(exterior)
    readback["B066_roof_forms"]=check_b066_roof_forms(exterior,active_layers,check_old=False)
    readback["B024_south_walk113"]=check_dorm9_south_walk113(exterior)
    readback["teach2_opposite_grove_trees_2027"]=check_teach2_opposite_grove_trees_2027(exterior,active_layers)
    readback["teach4_southeast_lawn"]=check_teach4_southeast_lawn(exterior)
    readback["B014_north_vents096"]=check_dorm14_north_vents096(exterior)
    readback["teach11_south_entry_walk_2027"]=check_teach11_south_entry_walk_2027(exterior,active_layers)
    readback["teach3_west_walk"]=check_teach3_west_walk(exterior)
    readback["B105_roof_fields_2027"]=check_b105_roof_fields_2027(exterior)
    readback["B014_rear_ac2025"]=check_dorm14_rear_ac2025(exterior)
    readback["teach2_parking_north_2027"]=check_teach2_parking_north_2027(exterior,active_layers)
    readback["B015_se_south_foot113"]=check_dorm10_se_south_foot113(exterior)
    readback["teach3_south_lawn"]=check_teach3_south_lawn(exterior)
    readback["yifu_flagstone_branch_2027"]=check_yifu_flagstone_branch_2027(exterior,active_layers)
    readback["xinshengdai_east_stepping_2027"]=check_xinshengdai_east_stepping_2027(exterior)
    readback["B031_south_canopy"]=check_b031_south_canopy(exterior)
    readback["B028_ne_walk087"]=check_dorm16_ne_walk087(exterior)
    readback["east_basket_north_seats_2027"]=check_east_basket_north_seats_2027(exterior,active_layers)
    readback["jingyuan_north_entry_2027"]=check_jingyuan_north_entry_2027(exterior,active_layers)
    readback["jingyuan_name_sign_2027"]=check_jingyuan_name_sign_2027(exterior)
    readback["B026_ne_lane082"]=check_dorm15_ne_lane082(exterior)
    readback["B022_dorm17_connector"]=check_b022_dorm17_connector(exterior,active_layers)
    readback["B021_nw_turn"]=check_dorm17_nw_turn(exterior,active_layers)
    readback["leiyuan_flowerbed_2026"]=check_leiyuan_flowerbed_2026(exterior)
    readback["B065_B066_lane_shoulders"]=check_b065_b066_lane_shoulders(exterior,active_layers)
    readback["B095_west_approach"]=check_grandstand_west_walk(exterior)
    readback["leiyuan_blue_pavilion_2023"]=check_leiyuan_blue_pavilion_2023(exterior)
    readback["lecture_north_garden"]=check_lecture_north_garden(exterior,active_layers)
    readback["teach4_north_brick_walk_2027"]=check_teach4_north_brick_walk_2027(exterior,active_layers)
    readback["B015_west_road_stone107"]=check_dorm10_west_road_stone107(exterior)
    readback["teach14_north_stair_recess"]=check_teach14_north_stair_recess(exterior,active_layers)
    readback["yaolan_midline_2027"]=check_yaolan_midline_2027(exterior,active_layers)
    readback["B014_northwing_inner_glazing104"]=check_dorm14_northwing_inner_glazing104(exterior)
    readback["B019_west_alley074"]=check_teach12_west_alley074(exterior)
    readback["teach12_north_reveals"]=check_teach12_north_reveals(exterior,active_layers)
    readback["drilling_east_courtyard_2027"]=check_drilling_east_courtyard_2027(exterior,active_layers)
    readback["B028_east_parking2023"]=check_dorm16_east_parking2023(exterior)
    readback["b065_south_ribbon"]=check_b065_south_ribbon(exterior,active_layers)
    readback["yifu_east_wall_2027"]=check_yifu_east_wall_2027(exterior,active_layers)
    readback["B066_east_lane_brick059"]=check_b066_east_lane_brick059(exterior)
    readback["b023_sw_slot_recess"]=check_b023_sw_slot_recess(exterior,active_layers)
    readback["b023_se_east_slot_recess"]=check_b023_se_east_slot_recess(exterior,active_layers)
    readback["B015_ne_four_levels114"]=check_dorm10_ne_four_levels114(exterior)
    readback["teach10_east_upper_2027"]=check_teach10_east_upper_2027(exterior)
    readback["west_field_slots_2027"]=check_west_field_slots_2027(exterior,active_layers)
    readback["B014_west_undercroft104"]=check_dorm14_west_undercroft104(exterior)
    readback["teach14_north_display_shelters"]=check_teach14_north_display_shelters(exterior,active_layers)
    readback["teach3_east_upper_2027"]=check_teach3_east_upper_2027(exterior,active_layers)
    readback["west_field_outer_apron"]=check_west_field_outer_apron(exterior,active_layers)
    readback["admin_inner_fold_reveals"]=check_admin_inner_fold_reveals(exterior,active_layers)
    readback["teach10_south_tip_2027"]=check_teach10_south_tip_2027(exterior)
    readback["B024_east_south_beam2023"]=check_dorm9_east_south_beam2023(exterior)
    readback["B032_east_upper_2027"]=check_b032_east_upper_2027(exterior)
    readback["B032_south_upper_2027"]=check_b032_south_upper_2027(exterior)
    readback["leiyuan_west_curved_walk117"]=check_leiyuan_west_curved_walk117(exterior)
    readback["teach2_nw_upper_2027"]=check_teach2_nw_upper_2027(exterior,active_layers)
    readback["teach14_west_service_door"]=check_teach14_west_service_door(exterior,active_layers)
    readback["gym_north_grass_walk_2027"]=check_gym_north_grass_walk_2027(exterior)
    readback["B028_ne_glazed_return085"]=check_dorm16_ne_glazed_return085(exterior)
    readback["b065_north_cladding"]=check_b065_north_cladding(exterior,active_layers)
    readback["teach4_south_tip_2027"]=check_teach4_south_tip_2027(exterior,active_layers)
    readback["teach1_south_lawn_2027"]=check_teach1_south_lawn_2027(exterior)
    readback["B022_east_north_eave095"]=check_b022_east_north_eave095(exterior)
    readback["teach13_east_parking_apron2027"]=check_teach13_east_parking_apron2027(exterior)
    readback["testing_south_upper_2027"]=check_testing_south_upper_2027(exterior,active_layers)
    readback["b064_east_lower_reveals"]=check_b064_east_lower_reveals(exterior,active_layers)
    readback["teach12_east_reveals"]=check_teach12_east_reveals(exterior,active_layers)
    readback["admin_east_apron2027"]=check_admin_east_apron2027(exterior)
    readback["teach14_east_apron2027"]=check_teach14_east_apron2027(exterior)
    readback["b105_east_south_lawn"]=check_b105_east_south_lawn(exterior,active_layers)
    readback["staff_library_platform095"]=check_staff_library_platform095(exterior,active_layers)
    readback["yifu_east_cap_2027"]=check_yifu_east_cap_2027(exterior,active_layers)
    readback["teaching_lane_east_extension2027"]=check_teaching_lane_east_extension2027(exterior)
    readback["b036_nw_corner_louvers"]=check_b036_nw_corner_louvers(exterior,active_layers)
    readback["b031_south_upper_reveals"]=check_b031_south_upper_reveals(exterior,full_layers)
    readback["gym_southeast_stair_maker"]=check_gym_southeast_stair_maker(exterior)
    readback["teach13_east_upper_2027"]=check_teach13_east_upper_2027(exterior,active_layers)
    readback["teach5_east_soffit_2027"]=check_teach5_east_soffit_2027(exterior,active_layers)
    readback["gym_south_approach_maker"]=check_gym_south_approach_maker(exterior)
    readback["B028_north_canopy087"]=check_dorm16_north_canopy087(exterior)
    readback["B026_east_lamps083"]=check_dorm15_east_lamps083(exterior)
    readback["B014_roof_fields2027"]=check_b014_roof_fields2027(exterior)
    readback["B030_west_mid_2027"]=check_b030_west_mid_2027(exterior)
    readback["B027_north_groundcover_2027"]=check_b027_north_groundcover_2027(exterior)
    readback["B007_ne_wing"]=check_b007_ne_wing(exterior,active_layers)
    readback["B033_roof_edge_2027"]=check_teach10_roof_edge_2027(exterior,active_layers)
    readback["xinshengdai_geologist"]=check_xinshengdai_geologist(exterior)
    readback["B015_northwest_apron107"]=check_dorm10_northwest_apron107(exterior)
    readback["B015_north_blank114"]=check_dorm10_north_blank114(exterior)
    readback["B017_west_cap_2027"]=check_yifu_west_cap_2027(exterior,active_layers)
    readback["B020_east_return"]=check_lecture_east_return(exterior)
    readback["B026_east_entry_walk083"]=check_dorm15_east_entry_walk083(exterior)
    readback["B095_central_booth"]=check_grandstand_central_booth(exterior,active_layers)
    readback["B095_north_wall"]=check_grandstand_north_wall(exterior,active_layers)
    readback["B095_west_shell"]=check_grandstand_west_shell(exterior,active_layers)
    observed=check_grandstand_west_north_openings(exterior)
    readback["B095_west_north_openings"]={"collection":observed.name,"editable_meshes":len(observed.objects)}
    readback["B033_west_planter"]=check_teach10_planter(exterior,active_layers)
    readback["east_courts"]=check_east_courts(exterior)
    readback["east_volleyball_lines"]=check_east_volleyball_lines(exterior)
    readback["east_north_basketball"]=check_east_north_basketball(exterior,active_layers)
    readback["east_small_field"]=check_east_small_field(exterior,active_layers)
    readback["east_main_football"]=check_east_main_football(exterior,active_layers)
    readback["east_pair_side_courts"]=check_east_pair_side_courts(exterior,active_layers)
    readback["history_south_hut084"]=check_history_south_hut084(exterior)
    readback["east_tennis"]=check_east_tennis(exterior)
    readback["east_tennis_nets"]=check_east_tennis_nets(exterior)
    readback["B059_north"]=check_b059_north(exterior)
    readback["B059_west_end"]=check_b059_west(exterior,active_layers)
    readback["B059_east_end"]=check_b059_east(exterior,active_layers)
    readback["B064_corner"]=check_b064_corner(exterior)
    readback["chengfu_north_approach"]=check_chengfu_north_approach(exterior)
    readback["B020_north"]=check_lecture_north(exterior,active_layers)
    for title,eye,*_ in (EAST1_CORNER_VIEWS | LECTURE_NORTH_VIEWS).values():
        camera=exterior.objects[title]
        assert camera.type=="CAMERA" and (camera.location-Vector(eye)).length<.001
    print(json.dumps(readback,ensure_ascii=False),flush=True)
    raise SystemExit(0)
ids={o.get("档案编号") for o in exterior.objects
     if o.get("档案编号") and (o.get("校区边界内") or o.get("档案编号")=="B023")}
assert len(ids)==57
extra=[o for o in exterior.objects if o.get("东区单栋例外")]
assert len(extra)==2 and {o["档案编号"]:o["地图ID"] for o in extra}=={"B013":"w244249223","B031":"w436059505"}
assert len([o for o in exterior.objects
            if o.get("档案编号") in ids and o.get("地图ID")])==57
check_static_eave_controls(exterior)
assert len(bpy.data.actions)==0
assert len(bpy.data.libraries)==0
assert all(i.packed_file for i in bpy.data.images if i.source=="FILE")
assert bpy.data.texts.get("北地东段 · 场景和楼栋索引")
assert exterior["体育馆室内场景数"]==a.rooms
indoor=[s for s in bpy.data.scenes if s!=exterior]
assert len(indoor)==a.rooms
source_ids=set()
for room in indoor:
    assert room.get("室外对应楼栋","").startswith("B005")
    assert room.camera and sum(o.type=="MESH" for o in room.objects)>=5
    candidates={int(x) for x in [room.get("官方场景 ID")]+[
        col.get(k) for col in child_collections(room.collection)
        for k in ["全景场景 ID","场景 ID"]
    ] if x is not None}
    assert len(candidates)==1,(room.name,candidates)
    source_ids.update(candidates)
assert len(source_ids)==a.rooms and source_ids<=OFFICIAL_GYM
if a.rooms==21: assert source_ids==OFFICIAL_GYM
# Test the current visible facade, not the older hidden mesh with a similar name.
for name,eye,_,lens in [*DINING_VIEWS.values(),*RESEARCH_VIEWS.values(),*TEACHING_24_VIEWS.values(),
                        *TEACHING_1_VIEWS.values(),*YIFU_VIEWS.values(),*TEACHING_5_VIEWS.values(),*DORM_VIEWS.values(),*CANTEEN_VIEWS.values()]:
    cam=exterior.objects[name]
    assert cam.type=="CAMERA" and (cam.matrix_world.translation-Vector(eye)).length<.0001
    assert abs(cam.data.lens-lens)<.001
for name,eye,aim,_ in TEACHING_5_VIEWS.values():
    camera=exterior.objects[name]
    forward=camera.matrix_world.to_quaternion()@Vector((0,0,-1))
    assert forward.dot((Vector(aim)-Vector(eye)).normalized())>.99999,name
assert not exterior.render.use_stamp_filename
dining=check_dining(exterior)
assert dining["new_meshes"]==70 and dining["hidden_legacy_meshes"]==10
dining.update(check_dining_views(exterior))
n={o.get("档案编号"):o for o in exterior.objects if o.get("校方平面图建筑名")}
if exterior.get("东门外场版本"):
    assert n["B019"]["校方平面图建筑名"]=="探工楼（教12楼）"
    assert n["B105"]["校方平面图建筑名"]=="地调楼（教14楼）"
    assert n["B019"]["地图ID"]!=n["B105"]["地图ID"]
    assert not any(ob.name.startswith("学院路 · 干燥沥青") and not ob.hide_render for ob in exterior.objects)
    m=[q for q in exterior.objects if q.name.startswith("中心圆形地嵌")]
    assert m and all(not r.hide_render for r in m)
if exterior.get("全景立面更新"):
    assert {"B005","B016"}==set(exterior["全景立面更新"].split(" / "))
    assert exterior.get("中北路参考源")
    assert any(o.name.startswith("中北路斑马线") for o in exterior.objects)
# The older property-only gate missed this collection in integrated scope.
plazas=[c for c in child_collections(exterior.collection) if c.name=="夏日广场精化 · 铺装、廊架、植物"]
if plazas or exterior.get("夏日广场参考源"):
    assert len(plazas)==1 and len(plazas[0].children)==5
    if plazas[0].get(PERGOLA105_MARK):
        print("Summer Plaza southern pergola audit:",check_pergola105(exterior),flush=True)
    else:
        assert sum(o.type=="MESH" for o in plazas[0].all_objects)==37
    from refine_summer_plaza import check_bands
    from summer_plaza_steps import check as check_plaza_steps
    print("Summer Plaza stone-band audit:", check_bands(plazas[0]), flush=True)
    print("Summer Plaza stairs audit:", check_plaza_steps(plazas[0]), flush=True)
    assert all(c.hide_render for c in child_collections(exterior.collection)
               if c.name=="夏日广场 · 花岗岩板、树池和紫藤廊架")
if exterior.get("国际会议中心外立面网格"):
    assert exterior["国际会议中心外立面网格"]==193
    assert exterior["国际会议中心旧件隐藏"]==34
    assert len([o for o in exterior.objects if o.get("档案编号")=="B023"])==1
teaching_ids={"B008":"w171762555","B011":"w244249221"}
teaching_counts={"B008":42,"B011":54}
assert exterior["教3楼和综合教学楼立面索引"]=="B008 / B011"
assert exterior["教3楼和综合教学楼新增网格"]==sum(teaching_counts.values())
groups=[c for c in child_collections(exterior.collection)
        if c.name=="09 · 教3楼与综合教学楼 · 核对立面及入口"]
assert len(groups)==1 and len(groups[0].children)==2
parts=list(groups[0].all_objects)
west_objs=set(bpy.data.collections[B011_WEST_SCOPE].objects)
assert len(west_objs)==exterior["综合教学楼西面新增网格"]
for code,map_id in teaching_ids.items():
    roots=[o for o in exterior.objects if o.get("档案编号")==code]
    assert len(roots)==1 and roots[0]["地图ID"]==map_id
    root=roots[0]
    detail=[o for o in parts if o.parent==root]
    assert len(detail)==teaching_counts[code]
    assert root.get("高等级视觉参照") and root.get("几何精度")
    assert all(o.type=="MESH" and len(o.data.polygons)>0 and not o.get("档案编号")
               and not o.get("地图ID") and o.hide_render==bool(is_replaced_b008_plate(o))
               for o in detail)
    # Four independently verified B011 additive collections use exact owner,
    # member counts and per-value marker histograms from their native meshes.
    # None belongs to the original 54/42 bucket or historical hidden facade.
    # Marker-bearing outsiders, wrong values and excess members still fail.
    east_upper=set()
    if code=="B011":
        from refine_teach13_east_upper_2027 import COL as EAST_UPPER_COL, MARK as EAST_UPPER_MARK
        from refine_teach13_east_soffit import COL as SOFFIT_COL, MARK as SOFFIT_MARK
        from refine_teach13_sw_openings import COL as SW_COL, MARK as SW_MARK
        from refine_teach13_west_upper import SCOPE as WEST_UPPER_COL, MARK as WEST_UPPER_MARK
        for name,marker,counts,affiliation in (
            (EAST_UPPER_COL,EAST_UPPER_MARK,{True:80},None),
            (SOFFIT_COL,SOFFIT_MARK,{True:4},None),
            (SW_COL,SW_MARK,{"西":13,"南":4},"档案归属"),
            (WEST_UPPER_COL,WEST_UPPER_MARK,{4:2,5:4,6:4,7:4,8:4},"立面归属"),
        ):
            col=bpy.data.collections.get(name)
            if col is None:continue  # independent entrypoints require present groups in current releases
            assert col in exterior.collection.children_recursive and not list(col.children),name
            members=set(col.objects)
            assert len(members)==sum(counts.values()) and members.isdisjoint(detail) and members.isdisjoint(west_objs) and members.isdisjoint(east_upper),name
            assert {k:sum(o.get(marker)==k for o in members) for k in counts}==counts,name
            assert all(o.parent==root and o.type=="MESH" and (affiliation is None or o.get(affiliation)==code)
                       and exterior.objects.get(o.name)==o and set(o.users_collection)=={col}
                       and not o.hide_render and not o.hide_viewport and not o.hide_get()
                       and not o.get("档案编号") and not o.get("地图ID") and not o.library
                       and not o.data.library and not o.animation_data
                       and len(o.data.vertices)>0 and len(o.data.polygons)>0 for o in members),name
            east_upper.update(members)
    assert all(o.hide_render and o.hide_viewport for o in root.children
               if o.type=="MESH" and o not in detail and o not in west_objs and o not in east_upper
               and not (code=="B008" and o.name in bpy.data.collections["B008 · 教3楼东翼与北端转角"].all_objects)
               and not (code=="B008" and (o.get(TEACH3_WEST_MARK) or o.get(TEACH3_WEST_RETURN_MARK) or o.get(TEACH3_MATH_CANOPY_MARK)))
               and not (code=="B011" and (o.get(NORTH_SIGN_MARK) or o.get(EAST_GALLERY_MARK) or o.get(SOUTH_TEACH13_MARK))))
assert len(parts)==sum(teaching_counts.values())
with gzip.open(a.layers,"rt") as f:
    layers=json.load(f)
    dining["north_west_ribs"]=check_north_west_ribs(exterior,layers)
    studies=check_teaching(exterior,layers,expected_rooms=a.rooms)
    museum=check_museum(exterior,layers,expected_rooms=a.rooms)
    museum["east_facade"]=check_museum_east(exterior)
    museum["north_ribbon"]=check_museum_north(exterior)
    research=check_research(exterior,layers)
    research_east_sign=check_research_east_sign(exterior,layers)
    teach13_north=check_teach13_north(exterior,layers)
    teach13_steps=check_teach13_entry_steps(exterior,layers)
    teach13_glazing=check_teach13_north_glazing(exterior,layers)
    teach13_east=check_teach13_east_galleries(exterior,layers)
    teach13_east['entry_soffit']=check_teach13_east_soffit(exterior,layers)
    teach13_south=check_teach13_south(exterior,layers)
    dorm17_north=check_dorm17_north(exterior,layers)
    research_garden=check_research_garden(exterior,layers)
    teaching_corners=check_teaching_corners(exterior,layers)
    teaching24_ends=check_teaching24_ends(exterior,layers)
    teach2_ne_wing=check_teach2_ne_wing(exterior,layers)
    grounded_rough=check_rough_grounding(exterior,layers)
    b038_south_registered=check_b038_south_registered(exterior,layers)
    b038_height=b038_south_registered.pop("historical_height")
    b038_south=b038_height["historical_rollback_checks"]["south"]
    b047_north=check_b047_north(exterior,layers)
    b066_west=check_b066_west(exterior,layers)
    b066_south_return=check_b066_south_return(exterior)
    b066_north=check_b066_north_door(exterior)
    print("B066_SOUTH_QA",json.dumps(check_b066_south_facade(exterior),ensure_ascii=False))
    print("B066_EAST_QA",json.dumps(check_b066_east_facade(exterior),ensure_ascii=False))
    print("B066_NORTH_QA",json.dumps(check_b066_north_facade(exterior),ensure_ascii=False))
    print("B066_TRUSS_QA",json.dumps(check_b066_steel_truss(exterior),ensure_ascii=False))
    print("QIU ZHEN WEST QA",json.dumps(verify_qiuzhen_west_mouth(exterior),ensure_ascii=False))
    print("QIU ZHEN B066 FRONTAGE QA",json.dumps(verify_qiuzhen_b066_frontage(exterior),ensure_ascii=False))
    print("DINING NORTH ACCESS QA",json.dumps(verify_dining_north_access(exterior),ensure_ascii=False))
    print("GYM NORTHEAST STAIR QA",json.dumps(check_gym_northeast_stair(exterior),ensure_ascii=False))
    dorm19_arcades=check_dorm19_arcades(exterior,layers)
    dorm19_lintels=check_dorm19_lintels(exterior,layers)
    dorm19_street=check_dorm19_street(exterior,layers)
    print("DORM19_EAST_CORNER_QA",json.dumps(check_dorm19_east_corner_cells(exterior,layers),ensure_ascii=False))
    print("DORM19_WEST_CORNER_QA",json.dumps(check_dorm19_west_corner_cells(exterior,layers),ensure_ascii=False))
    print("DORM19_SOUTH_MIDDLE_QA",json.dumps(check_dorm19_south_middle(exterior,layers),ensure_ascii=False))
    chimney_qa=check_b012_chimney_2026(exterior,layers)
    print("DORM19_WEST_INNER_UPPER_QA",json.dumps(chimney_qa["historical_west_inner_upper"],ensure_ascii=False))
    print("DORM19_CHIMNEY_2026_QA",json.dumps(chimney_qa,ensure_ascii=False))
    print("DORM19_EAST_INNER_LEDGE_QA",json.dumps(check_dorm19_east_inner_ledge_correction(exterior,layers),ensure_ascii=False))
    print("DORM17_WEST_QA",json.dumps(check_dorm17_west(exterior,layers),ensure_ascii=False))
    print("DORM17_NORTHEAST_QA",json.dumps(check_dorm17_northeast(exterior,layers),ensure_ascii=False))
    print("DORM17_SOUTH_UPPER_QA",json.dumps(check_dorm17_south_upper(exterior,layers),ensure_ascii=False))
    print("DORM17_SOUTHWEST_QA",json.dumps(check_dorm17_southwest(exterior,layers),ensure_ascii=False))
    print("DORM17_SOUTH_LOWER_QA",json.dumps(check_dorm17_south_lower(exterior,layers),ensure_ascii=False))
    print("DORM17_NORTH_DOOR_QA",json.dumps(check_dorm17_north_door(exterior,layers),ensure_ascii=False))
    print("DORM17_NE_ENTRY_QA",json.dumps(check_dorm17_ne_entry(exterior,layers),ensure_ascii=False))
    print("DORM19_VEHICLE_QA",json.dumps(check_dorm19_vehicle_entry(exterior,layers),ensure_ascii=False))
    print("DORM19_B1_AND_UPPER_QA",json.dumps({"B012_b1_side_stairs":check_dorm19_b1_side_stairs(exterior,layers),"B012_east_inner_upper":check_dorm19_east_inner_upper(exterior,layers)},ensure_ascii=False))
    print("DORM19_SOUTH_QA",json.dumps({"entry":check_dorm19_south_entry(exterior,layers),"east_return":check_dorm19_south_east_return(exterior,layers),"west_return":check_dorm19_south_west_return(exterior,layers),"southwest":check_dorm19_southwest_lowwall(exterior,layers)},ensure_ascii=False))
    print("V38_QA",json.dumps({"B012_west":check_dorm19_west(exterior,layers),"B009_north":check_teach2_north(exterior,layers),"north_approach":check_zhongbei_approach_road(exterior,layers)},ensure_ascii=False))
    zhongbei_gate=check_zhongbei_gate(exterior)
    zhongbei_ginkgos=check_zhongbei_ginkgos(exterior,layers)
    zhongbei_hardware=check_zhongbei_gate_hardware(exterior)
    east_tree_crowns=check_east_tree_crowns(exterior,layers)
    b015_ginkgo=check_b015_ginkgo(exterior,layers)
    museum_ginkgo=check_museum_ginkgo_crowns(exterior,layers)
    ne_rows=check_rendered_ne_rows(exterior)
    ne_parcel=check_rendered_ne_parcel(exterior,layers)
    dongxu_sward=check_dongxu_sward(exterior)
    east_gate_fixed=check_east_gate_fixed(exterior)
    east_gate_fixed_north=check_east_gate_fixed_north(exterior)
    east_gate_letters=check_east_gate_letters(exterior)
    lane=check_teaching_lane(exterior,layers)
    miaoyuan=check_miaoyuan_pergola(exterior,layers)
    dongxu_lamps=check_lamps(exterior)
    east1_rose=check_east1_rose(exterior,layers)
    teach12_sign=check_teach12_sign(exterior,layers)
    exterior_crest=check_school_crest(exterior)
    west_stand=check_grandstand(exterior,layers)
    west_stand["north_stair"]=check_grandstand_north_stair(exterior,layers)
    west_stand["north_wall"]=check_grandstand_north_wall(exterior,layers)
    west_stand["west_shell"]=check_grandstand_west_shell(exterior,layers)
    west_stand["central_booth"]=check_grandstand_central_booth(exterior,layers)
    check_b007_north_recess(exterior,layers)
    check_summer_stage_west_beds(exterior)
    check_drilling_practice_low(exterior)
    check_gym_west_roof(exterior)
    check_miaoyuan_rill067(exterior,layers)
    check_summer_name_sign(exterior)
    check_dorm15_east_visible(exterior)
    check_testing_nw_2027(exterior,layers)
    check_admin_roof_core(exterior)
    check_miaoyuan_stepping070(exterior,layers)
    check_dorm9_15_display_cases(exterior)
    check_east_gate_south_hut_windows(exterior)
    check_b036_glass_core2026(exterior)
    check_b016_roof_fields(exterior)
    check_dorm9_ne_lower084(exterior)
    check_teach5_north_return_2027(exterior,layers)
    check_b036_southeast_arc(exterior)
    check_teach13_roof_fields(exterior)
    check_dorm10_north_roof_block2025(exterior)
    check_testing_north_end_2027(exterior,layers)
    check_summer_notice106(exterior)
    check_b065_roof_transition(exterior)
    check_b007_north_top(exterior,layers)
    check_east_football_practice_wall(exterior,layers)
    check_dorm14_rear_awnings104(exterior)
    check_summer_west_foliage_clear(exterior)
    check_b007_nw_wing(exterior,layers)
    check_yifu_roof_fields(exterior)
    check_dorm9_south_plaque113(exterior)
    check_east_field_tree_row(exterior,layers)
    check_leiyuan_west_landing(exterior)
    check_lecture_roof_pairs(exterior)
    check_east_gate_north_rock(exterior)
    check_b032_street_two_storeys(exterior,layers,check_old=True)
    check_yaolan_stone_small_sign(exterior)
    check_gym_ne_forecourt(exterior)
    check_teach12_roof_fields(exterior)
    check_east_gate_lawn_overlap(exterior)
    check_b064_east_low_trees(exterior,layers)
    check_dorm9_se_lower2025(exterior)
    check_xinshengdai_fossilwood(exterior)
    check_teach3_roof_end_bars(exterior)
    check_east_pair_drying_racks(exterior)
    check_b021_north_roof(exterior,layers,check_old=True)
    check_dorm14_south_louver_boxes114(exterior)
    check_xinshengdai_east_rock(exterior)
    check_teach2_roof_fields(exterior)
    check_b012_roof_boxes(exterior,layers)
    check_testing_west_top_extension(exterior,layers)
    check_dorm10_east_planters113(exterior)
    check_senyuan_dili(exterior)
    check_teach4_roof_forms(exterior)
    check_testing_west_return_runs(exterior,layers)
    check_dorm15_east_more081(exterior)
    check_library_east_planters(exterior)
    check_teach14_roof_projections(exterior)
    check_teach5_south_lower_2027(exterior,layers)
    check_dorm15_north_outer081(exterior)
    check_senyuan_entry(exterior)
    check_research_east_northern(exterior,layers,check_old=True)
    check_east_small_field(exterior,layers)
    check_library_east_paving(exterior)
    check_grandstand_north_front_cages(exterior,layers)
    check_dorm10_north_blank114(exterior)
    check_yifu_west_cap_2027(exterior,layers)
    check_lecture_east_return(exterior)
    check_dorm15_east_entry_walk083(exterior)
    check_grandstand_center_entry(exterior,layers)
    check_grandstand_south_front_cages(exterior,layers)
    check_conference_roof_fields(exterior)
    check_b007_ne_wing(exterior,layers)
    check_teach10_roof_edge_2027(exterior,layers)
    check_xinshengdai_geologist(exterior)
    check_dorm10_northwest_apron107(exterior)
    check_conference_south_roof_cover(exterior)
    check_b100_gable_2027(exterior,layers)
    check_dorm16_east_hedges2023(exterior)
    check_library_west_paving(exterior)
    check_conference_atrium_grid(exterior)
    check_east_pair_hip_roofs(exterior,layers)
    check_b099_roof_tone_2027(exterior,layers)
    check_dorm14_se_corner_paving114(exterior)
    check_xinshengdai_west_spur(exterior)
    check_ne_west_roof_gable_2027(exterior,layers)
    check_dorm10_northeast_apron114(exterior)
    check_b064_south_middle(exterior,layers)
    check_west_north_blue_courts(exterior)
    check_b012_south_court_paving(exterior,layers)
    check_dorm9_west_mouth_stone_balls115(exterior)
    check_yaolan_north_branch_widen_2027(exterior,layers)
    check_west_north_red_apron(exterior)
    check_dorm10_se_lawn113(exterior)
    check_teach10_west_apron_2027(exterior,layers)
    check_library_south_service(exterior)
    check_b021_east_lawn_borders(exterior,layers)
    check_dorm9_south_blank113(exterior)
    check_east_basket_east_seats_2027(exterior,layers)
    check_teach4_west_return_entry(exterior)
    check_b022_west_eave(exterior)
    check_teach2_parking_edge_2027(exterior,layers)
    check_dorm14_inner_march2026(exterior)
    check_b031_hip_roof(exterior)
    check_b030_southwest_lawn(exterior)
    check_teach3_side_entry_relocate_2027(exterior,layers)
    check_dorm10_north_stonebelt2025(exterior)
    check_b013_west_roof_blocks(exterior)
    check_teach4_north_road_surface(exterior)
    check_b010_roof_forms(exterior)
    check_dorm14_north_mid096(exterior)
    check_yifu_south_garden_path_2027(exterior,layers)
    check_teach13_north_forecourt(exterior)
    check_miaoyuan_rill066_069(exterior)
    check_dorm16_northwest_lawn119(exterior)
    check_teach10_west_rock_display_2027(exterior)
    check_gym_north_link(exterior)
    check_jingyuan_south_paths_2027(exterior)
    check_dorm16_north_stair087(exterior)
    check_museum_east_forecourt(exterior)
    check_yaoyuan_name_sign_2027(exterior)
    check_dorm16_ne_planters087(exterior)
    check_senyuan_sign_bench(exterior)
    check_yifu_north_walk_2027(exterior,layers)
    check_dorm10_north_pipes2025(exterior)
    check_admin_west_court_link(exterior)
    check_teach11_south_road_edges_2027(exterior,layers)
    check_dorm14_ne_apron096(exterior)
    check_qiushi_south_island(exterior)
    check_b098_gable_2027(exterior,layers)
    check_teach2_south_forecourt_2027(exterior,layers)
    check_yaolan_corner_sidewalk(exterior)
    check_b096_gable_2027(exterior,layers)
    check_dorm9_southwest_lawn113(exterior)
    check_teach2_opposite_grove_2027(exterior,layers)
    check_teach4_east_walk(exterior)
    check_b066_roof_forms(exterior,layers,check_old=False)
    check_dorm9_south_walk113(exterior)
    check_teach2_opposite_grove_trees_2027(exterior,layers)
    check_teach4_southeast_lawn(exterior)
    check_dorm14_north_vents096(exterior)
    check_teach11_south_entry_walk_2027(exterior,layers)
    check_teach3_west_walk(exterior)
    check_b105_roof_fields_2027(exterior)
    check_dorm14_rear_ac2025(exterior)
    check_teach2_parking_north_2027(exterior,layers)
    check_dorm10_se_south_foot113(exterior)
    check_teach3_south_lawn(exterior)
    check_yifu_flagstone_branch_2027(exterior,layers)
    check_xinshengdai_east_stepping_2027(exterior)
    check_b031_south_canopy(exterior)
    check_dorm16_ne_walk087(exterior)
    check_east_basket_north_seats_2027(exterior,layers)
    check_jingyuan_north_entry_2027(exterior,layers)
    check_jingyuan_name_sign_2027(exterior)
    check_dorm15_ne_lane082(exterior)
    check_b022_dorm17_connector(exterior,layers)
    check_dorm17_nw_turn(exterior,layers)
    check_leiyuan_flowerbed_2026(exterior)
    check_b065_b066_lane_shoulders(exterior,layers)
    check_grandstand_west_walk(exterior)
    check_leiyuan_blue_pavilion_2023(exterior)
    check_lecture_north_garden(exterior,layers)
    check_teach4_north_brick_walk_2027(exterior,layers)
    check_dorm10_west_road_stone107(exterior)
    check_teach14_north_stair_recess(exterior,layers)
    check_yaolan_midline_2027(exterior,layers)
    check_dorm14_northwing_inner_glazing104(exterior)
    check_teach12_west_alley074(exterior)
    check_teach12_north_reveals(exterior,layers)
    check_drilling_east_courtyard_2027(exterior,layers)
    check_dorm16_east_parking2023(exterior)
    check_b065_south_ribbon(exterior,layers)
    check_yifu_east_wall_2027(exterior,layers)
    check_b066_east_lane_brick059(exterior)
    check_b023_sw_slot_recess(exterior,layers)
    check_b023_se_east_slot_recess(exterior,layers)
    check_dorm10_ne_four_levels114(exterior)
    check_teach10_east_upper_2027(exterior)
    check_west_field_slots_2027(exterior,layers)
    check_dorm14_west_undercroft104(exterior)
    check_teach14_north_display_shelters(exterior,layers)
    check_teach3_east_upper_2027(exterior,layers)
    check_west_field_outer_apron(exterior,layers)
    check_admin_inner_fold_reveals(exterior,layers)
    check_teach10_south_tip_2027(exterior)
    check_dorm9_east_south_beam2023(exterior)
    check_b032_east_upper_2027(exterior)
    check_b032_south_upper_2027(exterior)
    check_leiyuan_west_curved_walk117(exterior)
    check_teach2_nw_upper_2027(exterior,layers)
    check_teach14_west_service_door(exterior,layers)
    check_gym_north_grass_walk_2027(exterior)
    check_dorm16_ne_glazed_return085(exterior)
    check_b065_north_cladding(exterior,layers)
    check_teach4_south_tip_2027(exterior,layers)
    check_teach1_south_lawn_2027(exterior)
    check_b022_east_north_eave095(exterior)
    check_teach13_east_parking_apron2027(exterior)
    check_testing_south_upper_2027(exterior,layers)
    check_b064_east_lower_reveals(exterior,layers)
    check_teach12_east_reveals(exterior,layers)
    check_admin_east_apron2027(exterior)
    check_teach14_east_apron2027(exterior)
    check_b105_east_south_lawn(exterior,layers)
    check_staff_library_platform095(exterior,layers)
    check_yifu_east_cap_2027(exterior,layers)
    check_teaching_lane_east_extension2027(exterior)
    check_b036_nw_corner_louvers(exterior,layers)
    check_gym_southeast_stair_maker(exterior)
    check_teach13_east_upper_2027(exterior,layers)
    check_teach5_east_soffit_2027(exterior,layers)
    check_gym_south_approach_maker(exterior)
    check_dorm16_north_canopy087(exterior)
    check_dorm15_east_lamps083(exterior)
    check_b014_roof_fields2027(exterior)
    check_b030_west_mid_2027(exterior)
    check_b027_north_groundcover_2027(exterior)
    west_track=check_west_track(exterior,layers)
    west_track["field_details"]=check_west_field_details(exterior,layers)
    check_dorm1516_rooftop_covers(exterior)
    check_east_courts(exterior)
    check_east_volleyball_lines(exterior)
    check_east_tennis(exterior)
    check_east_tennis_nets(exterior)
    lecture=check_lecture_hall(exterior,layers)
    lecture_north=check_lecture_north(exterior,layers)
    east_pair=check_east_pair(exterior,layers)
    b059_north=check_b059_north(exterior)
    b064_corner=check_b064_corner(exterior)
    chengfu_north=check_chengfu_north_approach(exterior)
    teach10=check_teach10(exterior,layers)
    assert exterior.objects[B033_VIEW].type=="CAMERA"
    dongxu=check_dongxu_statue(exterior)
    south_dorms=check_dorm16_9(exterior,layers)
    assert set(south_dorms)=={"B028","B024","B026"}
    for title,eye,*_ in (*SOUTH_DORM_VIEWS.values(),*HEALTH_VIEWS.values(),*LECTURE_VIEWS.values(),*DONGXU_VIEWS.values(),*EAST_PAIR_VIEWS.values(),*EAST1_CORNER_VIEWS.values(),*B025_VIEWS.values(),*STAND_VIEWS.values(),*WEST_TRACK_VIEWS.values(),*TEACH12_SIGN_VIEWS.values(),*EAST1_ROSE_VIEWS.values()):
        camera=exterior.objects[title]
        assert camera.type=="CAMERA" and (camera.location-Vector(eye)).length<.001
    teach2_corner=study_teach2_corner(exterior,layers)
    title,eye,*_=TEACH2_CORNER_VIEW
    assert (exterior.objects[title].location-Vector(eye)).length<.001
    monument=bpy.data.collections["冬旭广场毛泽东像（剪影示意）"]
    assert len(monument.objects)==10 and monument["校方地名来源"]=="https://www.cugb.edu.cn/xynews/43236.jhtml"
    for title,eye,*_ in (*RESEARCH_GARDEN_VIEWS.values(),*TEACHING_CORNER_VIEWS.values(),*TEACHING24_END_VIEWS.values()):
        camera=exterior.objects[title]
        assert camera.type=="CAMERA" and (camera.location-Vector(eye)).length<.001
    admin=check_admin(exterior,layers,expected_rooms=a.rooms)
    yifu=check_yifu(exterior,layers)
    yifu_crest=check_yifu_current_crest(exterior,layers)
    teaching13_west=check_teaching13_west(exterior,layers)
    with gzip.open(HERE.parents[1]/"model/campus-layers.json.gz","rt") as full_src:
        full_data=json.load(full_src)
        testing_east=check_teach11_southeast(exterior,full_data,layers)
        priority_dorms=check_priority_dorms(exterior,layers,full_data)
        health=check_health_center(exterior,layers,full_data)
        check_b031_south_upper_reveals(exterior,full_data)
    check_b030_identity_2027(exterior,layers)
    for title,eye,*_ in TEACHING13_WEST_VIEWS.values():
        camera=exterior.objects[title]
        assert camera.type=="CAMERA" and (camera.location-Vector(eye)).length<.001
    fifth=check_teaching_5(exterior,layers)
    poplars=check_yaolan_b029(exterior,layers,expected_rooms=a.rooms)
assert poplars["target_trees"]==4 and poplars["unmodified_trees"]==77
assert poplars["retained_old_instances"]==21560 and poplars["attached_sprays"]==1120
assert poplars["lateral_leaders"]==186 and poplars["attached_blades"]==47040
assert yifu["meshes"]==242 and yifu["silver_letters"]==5 and yifu["path_samples"]==4044
assert fifth["meshes"]==392 and fifth["path_samples"]==3556
assert fifth["visible_title_letters"]==11 and fifth["old_gate_letters"]==12
teaching_counts["B006"]=fifth["meshes"]
first=check_teaching_1(exterior)
assert first["new_meshes"]==64 and first["hidden_legacy"]==4 and first["invented_signs"]==0
teaching_counts["B007"]=first["new_meshes"]
# Count real south-facing glazed units, not rows inferred from a metadata label.
group=next(c for c in exterior.collection.children_recursive if c.name.startswith("13 · B007"))
glazing=Counter()
for ob in group.all_objects:
    assert len(ob.data.polygons)>0 and len(ob.data.vertices)>0
    if ob.name.startswith(("首层","楼上")) and "窗面玻璃" in ob.name:
        glazing.update(round((ob.matrix_world@p.center).z,3) for p in ob.data.polygons if p.normal.z>.999)
assert glazing=={3.09:24,5.775:24,8.865:24,11.915:24},glazing
panels=[ob for ob in group.all_objects if ob.name.startswith("独立圆角浅色嵌板")]
assert sum(len(ob.data.vertices) for ob in panels)==48*40
first.update(south_glazing_units=sum(glazing.values()),rounded_panels=48)
canteens=check_canteens(exterior,layers)
assert sum(x["editable_meshes"] for x in canteens.values())==exterior["双餐厅新增网格"]
dormitories=check_dorm_east(exterior)
assert exterior["宿舍新增外立面网格"]==94
assert sum(v["editable_meshes"] for v in dormitories.values())==94
# The saved static cameras must actually see each real door, not a hidden coarse mesh.
bpy.context.window.scene=exterior
depsgraph=bpy.context.evaluated_depsgraph_get()
for (name,eye,aim,_),code,portal in zip(DORM_VIEWS.values(),("B014","B015"),
                     ("凹庭已见玻璃入口 · 玻璃","北面已见门口 · 暖金属多格门 · 玻璃")):
    camera=exterior.objects[name]
    forward=camera.matrix_world.to_quaternion()@Vector((0,0,-1))
    assert forward.dot((Vector(aim)-Vector(eye)).normalized())>.999999
    parts=bpy.data.collections[code+" · 宿舍公开外立面"].all_objects
    glass=next(o for o in parts if o.name.startswith(portal))
    point=glass.matrix_world@(sum((v.co for v in glass.data.vertices),Vector())/len(glass.data.vertices))
    q=world_to_camera_view(exterior,camera,point)
    assert .03<q.x<.97 and .03<q.y<.97 and q.z>0,(code,q)
    # A midpoint may coincide with the mullion. Both belong to the genuine modelled door.
    delta=point-camera.location
    hit,_,_,_,obj,_=exterior.ray_cast(depsgraph,camera.location,delta.normalized(),
                                       distance=delta.length+.02)
    assert hit and obj in parts[:] and ("入口" in obj.name or "门口" in obj.name),(code,obj)
    dormitories[code]["visible_entry_ray"]=True
assert admin["visible_sign_glyphs"]==5 and admin["ramp_and_step_samples"]==928
pair=check_teaching_24(exterior)
for code,meshes,titles in (("B009",63,4),("B029",82,3)):
    assert pair[code]["mesh"]==meshes and pair[code]["editable_lettered_sign_faces"]==titles
    teaching_counts[code]=meshes
assert research["meshes"]==139 and research["road_and_path_samples"]==1782
assert set(exterior["教学楼外立面校对"].split(" / "))=={"B105","B019"}
assert exterior["教12楼和教14楼新增网格"]==182+121
for code,expected in (("B105",182),("B019",121)):
    assert studies[code]["meshes"]==expected
    teaching_counts[code]=expected
for name in ("教14楼 · 东门雨篷","教14楼 · 南端通道","教12楼 · 北面入口","教12楼 · 东北转角"):
    assert exterior.objects[name].type=="CAMERA"
street=check_street(expected_rooms=a.rooms)
assert street["ground_samples"]==1670
assert all(exterior.objects["中北路 · "+label].type=="CAMERA"
           for label in ("林荫步道","西侧树荫","支路转角","礼让行人"))
sign_roots=[c for c in child_collections(exterior.collection)
            if c.name=="10 · 东区校名与楼牌参考重构"]
assert len(sign_roots)==1
signs=list(sign_roots[0].all_objects)
sign_counts=Counter(o.type for o in signs)
assert sign_counts=={"CURVE":12,"FONT":5,"MESH":14}
assert exterior["字牌细化对象数"]==len(signs) and len(signs)==31
assert all(not o.hide_render and not o.get("档案编号") and not o.get("地图ID")
           for o in signs)
for side in ("南翼","北翼"):
    glyphs=sorted((o for o in signs if o.type=="CURVE" and o.name.startswith(side+" · ")),
                  key=lambda o:abs(o.matrix_world.translation.y-11.87), reverse=True)
    assert "".join(o.name.split(" · ")[1] for o in glyphs)=="中国地质大学"
    assert all(o.data.splines and o.matrix_world.to_3x3().determinant()>0 for o in glyphs)
fonts=[o.data.font for o in signs if o.type=="FONT"]
assert len(set(fonts))==2 and all(f.packed_file for f in fonts)
assert all(f.packed_file for f in bpy.data.fonts if f.filepath!="<builtin>")
packed_fonts=[f for f in bpy.data.fonts if f.packed_file]
expected_fonts={"EastCampusPlacardsSans.otf","EastCampusPlacardsSerif.otf",
                "B036DiningPlaqueSerif.otf","Teaching24SignSans.otf","Teaching24SignSerif.otf","HealthSignDisplay.otf","B033PortalSans.otf","B033PortalSerif.otf","Teach12PlacardSans.otf","B010ResearchPlacardSans.otf","ZhongbeiGoldSerif.otf"}
assert len(packed_fonts)==len(expected_fonts)
assert {f.filepath for f in packed_fonts}=={"//"+name for name in expected_fonts}
assert all(f.packed_file.data==(HERE/Path(f.filepath).name).read_bytes() for f in packed_fonts)
assert all(name in bpy.data.texts for name in ("标牌字体 · SIL OFL 1.1 与来源",
           "B036 字牌替代字形 · SIL OFL","教2教4牌 · 替代字体及 SIL OFL"))
assert {o.data.body for o in signs if o.type=="FONT"}=={
    "教3楼","3","NO.3 TEACHING BUILDING","信息工程学院","School of Information Engineering",
}
superseded=[o for o in exterior.objects if o.name.startswith("石牌文字 · ") or
            is_replaced_b008_plate(o)]
assert len(superseded)==14 and all(o.hide_viewport and o.hide_render for o in superseded)
assert all(exterior.objects["字牌 · "+name].type=="CAMERA"
           for name in ("东门两翼校名","教3楼蓝白号牌","信息工程学院入口"))
gym_crest=check_gym_crest()
bpy.context.window.scene=exterior
runpy.run_path(str(HERE/"check_conference_west_high_sign.py"))
print(json.dumps({"gym_crest":gym_crest,"campus_buildings":len(ids),"gyms":len(indoor),
  "gym_panorama_ids":sorted(source_ids),"animation_actions":0,"external_libraries":0,
  "external_image_files":0,"teaching_detail_meshes":teaching_counts,
  "B105_passage":studies["B105_passage"],"zhongbei":street,"B065":museum,
  "B006":fifth,"B007":first,"B017":yifu,"B017_current_crest":yifu_crest,"yaolan_B029":poplars,
  "school_crests":exterior_crest,"B010_east_entry_sign":research_east_sign,"B011_north_entry_sign":teach13_north,"B011_entry_steps":teach13_steps,"B011_north_glazing":teach13_glazing,"B011_east_galleries":teach13_east,"B011_south_west":teach13_south,"B021_north":dorm17_north,"rough_grounding":grounded_rough,"B038_height":b038_height,"B038_south":b038_south,"B038_south_registered":b038_south_registered,"B047_north":b047_north,"B066_west":b066_west,"B066_north_door":b066_north,"B012_arcades":dorm19_arcades,"B012_lintels":dorm19_lintels,"B012_north_street":dorm19_street,"zhongbei_gate":zhongbei_gate,"zhongbei_ginkgos":zhongbei_ginkgos,"zhongbei_hardware":zhongbei_hardware,"east_tree_crowns":east_tree_crowns,"B015_ginkgo":b015_ginkgo,"museum_ginkgo":museum_ginkgo,"north_east_rows":ne_rows,"parcel_station":ne_parcel,"dongxu_sward":dongxu_sward,"east_gate_fixed_fence":east_gate_fixed,"east_gate_fixed_north_fence":east_gate_fixed_north,"east_gate_letters":east_gate_letters,"teaching_gray_lane":lane,"miaoyuan_pergola":miaoyuan,"dongxu_lamps":dongxu_lamps,"teach12_sign":teach12_sign,"east1_rose_bed":east1_rose,"west_field_stand":west_stand,"west_field_track":west_track,"old_lecture_hall":lecture,"B020_north":lecture_north,"east_pair_2026":east_pair,"B059_north":b059_north,"B064_corner":b064_corner,"chengfu_north_approach":chengfu_north,"testing_east":testing_east,"teach10_west":teach10,"dongxu_statue":dongxu,"health_center":health,"south_dorms":south_dorms,"teach2_corner":teach2_corner,"B009_ne_wing":teach2_ne_wing,"teaching24_ends":teaching24_ends,"teaching_corners":teaching_corners,"east_gate_statue":monument.name,"research_garden":research_garden,"priority_dorms":priority_dorms,"teaching13_west":teaching13_west,"canteens":canteens,"dormitories":dormitories,"B036":dining,"B010":research,"B018":admin,"B009":pair["B009"],"B029":pair["B029"],
  "packed_fonts_total":len(packed_fonts),
  "editable_signs":dict(sign_counts),"packed_sign_fonts":len(set(fonts))},
  ensure_ascii=False))
