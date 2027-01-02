"""Finish the editable east-campus master scene; no camera animation.
Outdoor coordinates follow the existing scope. Indoor scenes retain separate
local coordinates unless surveyed floor transforms become available.
"""
import argparse
import gzip
import json
import math
from pathlib import Path
import random
import sys

import bpy
from mathutils import Vector

LOD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(Path(__file__).resolve().parent),str(LOD),str(LOD.parent)]
from build_blender import collection,in_ring,surface
from build_east_gate import Batches,noise_mat,rgb,CFG
from refine_east_gate import refinate_gate
from refine_east_gate_fixed import apply_east_gate_fixed
from refine_east_gate_fixed_north import apply_east_gate_fixed_north
from refine_east_gate_garden_stones import apply_east_gate_garden_stones
from refine_east_gate_info_cabinet import apply_east_gate_info_cabinet
from refine_dongxu_lamps import add_lamps
from refine_teaching_lane import apply_teaching_lane
from refine_lane_terminal import apply_lane_terminal
from refine_miaoyuan_pergola import apply_miaoyuan_pergola, VIEW as MIAOYUAN_VIEW
from refine_miaoyuan_platform067 import apply_miaoyuan_platform067
from refine_miaoyuan_platform068 import apply_miaoyuan_platform068
from refine_miaoyuan_rock069 import apply_miaoyuan_rock069
from refine_miaoyuan_west065 import apply_miaoyuan_west065
from refine_miaoyuan_sign065 import apply_miaoyuan_sign065
from refine_climbing_refurbishment import apply_climbing_refurbishment
from refine_dorm15_north_court import apply as apply_dorm15_north_court
from refine_dorm9_north_corner import apply as apply_dorm9_north_corner
from refine_teach5_west_centre import apply_teach5_west_centre
from refine_teach5_roof import apply_teach5_roof
from refine_zhongbei import refine_zhongbei
from refine_zhongbei_walk import refine_zhongbei_walk, preview_filter as street_preview_filter
from facade_landmarks import apply_facades
from refine_library_east import apply_library_east
from refine_library_east_entry import apply_library_east_entry
from refine_library_west import apply_library_west
from refine_library_returns import apply_library_returns
from refine_library_terrace import apply_library_terrace
from refine_library_north import apply_library_north
from refine_library_ribs import apply_library_ribs
from refine_teach2_parking import apply_teach2_parking
from refine_generic_crowns import apply_generic_crowns, check_generic_crowns
from refine_research_roof import apply_research_roof
from refine_research_north_street import apply_research_north_street
from refine_research_west_street import apply_research_west_street
from refine_zhongbei_crossing import apply_zhongbei_crossing
from refine_zhongbei_north import apply_zhongbei_north
from refine_zhongbei_crossing_pair import apply_zhongbei_crossing_pair
from refine_jinshiping import apply_jinshiping
from refine_jinshiping_screen import apply_jinshiping_screen
from refine_yaolan_poplar_leaves import apply_yaolan_poplar_leaves
from refine_dorm16_north import apply_dorm16_north
from refine_dorm16_east_south import apply as apply_dorm16_east_south
from refine_yaolan_junction import apply_yaolan_junction
from refine_yaolan_four_crossings import apply_yaolan_four_crossings
from refine_zhongbei_south_markings import apply_zhongbei_south_markings
from refine_yaolan_notice_shelter import apply_yaolan_notice_shelter
from refine_yaolan_stone import apply_yaolan_stone
from leiyuan_sign import build as build_leiyuan_sign
from leiyuan_north_walk import build as build_leiyuan_north_walk
from yaolan_map_sign import build as build_yaolan_map_sign
from yaolan_tree_pits import build as build_yaolan_tree_pits
from staff_library import build as build_staff_library
from dorm16_forecourt import build as build_dorm16_forecourt
from refine_test11_east_upper import apply_test11_east
from refine_dorm9_west import apply_dorm9_west
from refine_dorm9_lawn_edge import apply_dorm9_lawn_edge
from refine_xue19_south_road import apply_xue19_south
from refine_dorm14_north import apply_dorm14_north
from refine_dorm14_south_upper114 import apply as apply_dorm14_south_upper114
from refine_dorm14_south_paving114 import apply as apply_dorm14_south_paving114
from refine_dorm14_north_forecourt import apply as apply_dorm14_north_forecourt
from refine_dorm14_east_ends import apply as apply_dorm14_east_ends
from refine_dorm9_east_upper085 import apply as apply_dorm9_east_upper085
from refine_outdoor_climbing_wall import apply_outdoor_climbing_wall
from refine_dorm10_north_annex105 import apply as apply_dorm10_north_annex105
from refine_teach3_north_lawn import apply_teach3_north_lawn
from refine_northeast_teach1_access import apply_northeast_teach1_access
from refine_teach10_southwest import apply_teach10_southwest
from refine_teach10_north_upper import apply_teach10_north_upper
from refine_teach10_planter import apply_teach10_planter
from refine_teach10_blue_shapes import apply_teach10_blue_shapes
from refine_east_field_floodlights import apply_east_field_floodlights
from refine_qiushi_forecourt import apply_qiushi_forecourt
from refine_miaoyuan_north_walk import apply_miaoyuan_north_walk
from refine_dorm10_west_entry import apply_dorm10_west_entry
from refine_dorm10_south_visible import apply as apply_dorm10_south_visible
from refine_dorm10_south_recess import apply as apply_dorm10_south_recess
from refine_dorm10_south_lawn import apply as apply_dorm10_south_lawn
from refine_zhongbei_middle_link import apply_zhongbei_middle_link
from refine_qiuzhen_west_mouth import apply_qiuzhen_west_mouth
from refine_qiuzhen_b066_frontage import apply_qiuzhen_b066_frontage
from refine_dining_north_access import apply_dining_north_access
from refine_dining_west_bollards import apply as apply_dining_west_bollards
from refine_b030_low_hall import apply as apply_b030_low_hall
from refine_dining_north_forecourt import apply as apply_dining_north_forecourt
from refine_dining_southeast_lamps import apply as apply_dining_southeast_lamps
from refine_dorm16_dual_globe118 import apply as apply_dorm16_dual_globe118
from refine_dorm16_north_lamp_markings import apply as apply_dorm16_north_lamp_markings
from refine_dining_south_highface import apply as apply_dining_south_highface
from refine_dongxu_understory import apply_dongxu_understory
from refine_b066_south_facade import apply_b066_south_facade
from refine_b066_east_facade import apply_b066_east_facade
from refine_b066_north_facade import apply_b066_north_facade
from refine_b066_steel_truss import apply_b066_steel_truss
from refine_yaolan_west_square_link import apply_yaolan_west_square_link
from refine_yaolan_gym_corridor import apply_yaolan_gym_corridor
from refine_gym_northeast_stair import apply_gym_northeast_stair
from refine_jinshiping_exhibits import apply_jinshiping_exhibits
from refine_jinshiping_east import apply_jinshiping_east
from refine_teach2_south_lawn import apply_teach2_south_lawn
from refine_jinshiping_sport_edge import apply_jinshiping_sport_edge
from refine_diagonal_grove import apply_diagonal_grove
from refine_jingyuan_sward import apply_jingyuan_sward
from jingyuan_bamboo_walk import build as build_jingyuan_bamboo_walk
from southwing_north_garden import apply as apply_southwing_north_garden
from refine_east_gate_south_hut import apply_east_gate_south_hut
from b101_open_strip import apply as apply_b101_open_strip
from refine_teach12_frontage import apply as apply_teach12_frontage
from refine_gym_east_paving import apply as apply_gym_east_paving
from refine_leiyuan_pavilion import apply as apply_leiyuan_pavilion
from refine_dorm_west_walk import apply as apply_dorm_west_walk
from refine_b022_court import apply as apply_b022_court
from refine_rose096 import apply as apply_rose096
from refine_northroad_link import apply as apply_northroad_link
from refine_northroad_surface import apply as apply_northroad_surface
from refine_southspur104 import apply as apply_southspur104
from refine_southspur_surface import apply as apply_southspur_surface
from refine_plants104 import apply as apply_plants104
from refine_court104 import apply as apply_court104
from refine_court104_fragments import apply as apply_court104_fragments
from refine_westplaza106 import apply as apply_westplaza106
from refine_summer_conifers import apply as apply_summer_conifers
from refine_conference_east_lawn107 import apply as apply_conference_east_lawn107
from refine_yaolan_sw_display import apply as apply_yaolan_sw_display
from refine_westfield_north_flower import apply as apply_westfield_north_flower
from refine_yaolan_stone_pavers import apply as apply_yaolan_stone_pavers
from refine_conference_road108_marking import apply as apply_conference_road108_marking
from refine_conference_south_walk108 import apply as apply_conference_south_walk108
from refine_gym_north_apron111 import apply as apply_gym_north_apron111
from refine_leiyuan_red_roof118 import apply as apply_leiyuan_red_roof118
from refine_leiyuan_northeast_edge119 import apply as apply_leiyuan_northeast_edge119
from refine_frontage105 import apply as apply_frontage105
from refine_frontage106_notice import apply as apply_frontage106_notice
from refine_southbeds105 import apply as apply_southbeds105
from refine_pergola105 import apply as apply_pergola105
from refine_summer_west_roof import apply as apply_summer_west_roof
from refine_northstairs098 import apply as apply_northstairs098
from refine_northbeds098 import apply as apply_northbeds098
from refine_plaza_surface import apply as apply_plaza_surface
from refine_b022_surface import apply as apply_b022_surface
from dorm17_north_apron import build as build_dorm17_north_apron
from dorm17_north_lawn import build as build_dorm17_north_lawn
from dorm17_west_lawn import apply as apply_dorm17_west_lawn
from dorm17_west_path import apply as apply_dorm17_west_path
from dorm17_south_walk import apply as apply_dorm17_south_walk
from refine_teach5_west_south import apply_teach5_west_south
from refine_teach5_west_north import apply_teach5_west_north
from refine_senyuan_ginkgos import apply_senyuan_ginkgos
from refine_senyuan_canopy import apply_senyuan_canopy
from refine_east_gate_diagonal_road import apply_east_gate_diagonal_road
from refine_yaolan_east_road import apply_yaolan_east_road
from refine_xueyuan_profile import apply_xueyuan_profile, verify_xueyuan_profile
from refine_conference import apply_conference
from refine_conference_north import apply_conference_north
from refine_summer_plaza import build as refine_summer_plaza
from refine_teaching_east import apply_east_teaching
from refine_teaching import apply_teaching
from refine_east_signs import apply_east_signs
from refine_east_gate_letters import apply_east_gate_letters
from refine_history_museum import refine_history_museum, VIEW_NAMES as MUSEUM_VIEWS
from refine_history_museum_east import refine_history_museum_east, VIEW_NAMES as MUSEUM_EAST_VIEWS
from refine_history_museum_north import refine_history_museum_north, VIEW_NAMES as MUSEUM_NORTH_VIEWS
from refine_dining_b036 import apply_dining_b036, VIEWS as DINING_VIEWS
from refine_teach2_corner import apply_teach2_corner, VIEW as TEACH2_CORNER_VIEW
from refine_teaching24_ends import apply_teaching24_ends, VIEWS as TEACHING24_END_VIEWS
from refine_teaching_corners import apply_teaching_corners, VIEWS as TEACHING_CORNER_VIEWS
from refine_research_garden import apply_research_garden, VIEWS as RESEARCH_GARDEN_VIEWS
from refine_research import apply_research, RESEARCH_VIEWS
from refine_teaching_24 import apply_teaching_24, VIEWS as TEACHING_24_VIEWS
from refine_teach4_west import apply_teach4_west
from refine_teach4_north import apply_teach4_north
from refine_teach4_north_drain import apply_teach4_north_drain
from refine_teach4_wing_entry import apply as apply_teach4_wing_entry
from refine_teach4_south_narrow import apply_teach4_south_narrow
from refine_teach3_west import apply_teach3_west
from refine_teach3_west_wing_return import apply_teach3_west_wing_return
from refine_teach3_math_canopy import apply_teach3_math_canopy
from refine_teaching_1 import apply_teaching_1, VIEWS as TEACHING_1_VIEWS
from refine_teach1_west import apply_teach1_west
from refine_yifu import apply_yifu, YIFU_VIEWS
from refine_yifu_north_ramp import apply_yifu_north_ramp
from refine_yifu_crest_current import apply_yifu_current_crest
from refine_teaching_5 import apply_teaching_5, VIEWS as TEACHING_5_VIEWS
from refine_priority_dorms import apply_priority_dorms, VIEWS as DORM17_VIEWS
from refine_dorm17_north import apply_dorm17_north
from refine_dorm17_east import apply_dorm17_east
from refine_dorm17_west import apply_dorm17_west
from refine_dorm17_northeast import apply_dorm17_northeast
from refine_dorm17_south_upper import apply_dorm17_south_upper
from refine_dorm17_southwest import apply_dorm17_southwest
from refine_dorm17_south_lower import apply_dorm17_south_lower
from refine_dorm17_north_door import apply_dorm17_north_door
from refine_dorm17_ne_entry import apply_dorm17_ne_entry
from refine_dorm16 import apply_dorm16, VIEWS as DORM16_VIEWS
from refine_dorm9 import apply_dorm9, VIEWS as DORM9_VIEWS
from refine_dorm15 import apply_dorm15, VIEWS as DORM15_VIEWS
from refine_east_pair import apply_east_pair, VIEWS as EAST_PAIR_VIEWS
from refine_b059_north import apply_b059_north
from refine_b059_west import apply_b059_west
from refine_b059_east import apply_b059_east
from refine_b064_corner import apply_b064_corner, VIEWS as EAST1_CORNER_VIEWS
from refine_east1_rose import apply_east1_rose, VIEW as EAST1_ROSE_VIEW
from refine_teach12_sign import apply_teach12_sign, VIEW as TEACH12_SIGN_VIEW
from refine_gym_crest_2026 import apply_gym_crest
from refine_teach13_north import apply_teach13_north
from refine_teach13_entry_steps import apply_teach13_entry_steps
from refine_teach13_north_glazing import apply_teach13_north_glazing
from refine_teach13_east_galleries import apply_teach13_east_galleries
from refine_teach13_east_soffit import apply_teach13_east_soffit
from refine_teach13_south import apply_teach13_south
from refine_teach13_west_upper import apply_teach13_west_upper
from refine_teach13_sw_openings import apply_teach13_sw_openings
from refine_research_east_sign import apply_research_east_sign
from refine_research_east_upper import apply_research_east_upper
from refine_grandstand import apply_grandstand, VIEWS as STAND_VIEWS
from refine_grandstand_north_stair import apply_grandstand_north_stair
from refine_grandstand_north_wall import apply_grandstand_north_wall
from refine_grandstand_west_shell import apply_grandstand_west_shell
from refine_grandstand_west_north_openings import apply as apply_grandstand_west_north_openings
from refine_grandstand_central_booth import apply as apply_grandstand_central_booth
from refine_dorm9_hip_roof import apply as apply_dorm9_hip_roof
from refine_b007_roof import apply_b007_roof
from refine_b007_north_recess import apply_b007_north_recess
from refine_b036_roof_cover import apply as apply_b036_roof_cover
from refine_teach5_roof_mast import apply_teach5_roof_mast
from refine_west_track import apply_west_track, VIEW as WEST_TRACK_VIEW
from refine_west_field_details import apply as apply_west_field_details
from refine_dorm15_16_rooftop_covers import apply as apply_dorm1516_rooftop_covers
from refine_east_courts import apply_east_courts
from refine_east_volleyball_lines import apply_east_volleyball_lines
from refine_east_tennis import apply_east_tennis
from refine_teach10 import apply_teach10, face as teaching10_face, U as TEACH10_U
from refine_testing_east import apply_testing_east, VIEW as TESTING_EAST_VIEW
from refine_testing_roof_visible import apply_testing_roof_visible
from refine_teach11_southeast import apply_teach11_southeast
from refine_lecture_hall import apply_lecture_hall, VIEWS as LECTURE_VIEWS
from refine_lecture_north import apply_lecture_north, VIEWS as LECTURE_NORTH_VIEWS
from refine_zhongbei_gate import apply_zhongbei_gate
from refine_zhongbei_ginkgos import apply_zhongbei_ginkgos
from refine_zhongbei_gate_hardware import apply_zhongbei_gate_hardware
from refine_east_tree_crowns import apply_east_tree_crowns
from refine_b015_ginkgo import apply_b015_ginkgo
from refine_museum_ginkgo_crowns import apply_museum_ginkgo_crowns
from refine_ne_gate_low_rows import apply_ne_gate_low_rows
from refine_ne_gate_parcel_strip import apply_ne_gate_parcel_strip
from refine_scope_correction import remove_exterior
from refine_chengfu_north_approach import apply_chengfu_north_approach
from zhongbei_gate_forecourt import apply as apply_zhongbei_gate_forecourt
from refine_dongxu_sward import apply_dongxu_sward
from refine_dongxu_statue import apply_dongxu_statue, VIEW as DONGXU_VIEW
from ground_rough_masses import apply_rough_grounding
from refine_b038_south import apply_b038_south
from refine_b038_east import apply_b038_east
from refine_b038_north_street import apply_b038_north_street
from refine_b038_roof import apply_b038_roof
from refine_dorm14_plaza2026 import apply as apply_dorm14_plaza2026
from refine_dorm10_hip_roofs import apply as apply_dorm10_hip_roofs
from refine_east_tennis_nets import apply_east_tennis_nets
from refine_summer_stone_platform import apply as apply_summer_stone_platform
from refine_summer_stage_west_beds import apply as apply_summer_stage_west_beds
from refine_drilling_practice_low import apply as apply_drilling_practice_low
from refine_gym_west_roof import apply as apply_gym_west_roof
from refine_summer_name_sign import apply as apply_summer_name_sign
from refine_dorm15_east_visible import apply as apply_dorm15_east_visible
from refine_testing_nw_2027 import apply_testing_nw_2027
from refine_admin_roof_core import apply as apply_admin_roof_core
from refine_miaoyuan_stepping070 import apply_miaoyuan_stepping070
from refine_dorm9_15_display_cases import apply as apply_dorm9_15_display_cases
from refine_east_gate_south_hut_windows import apply_east_gate_south_hut_windows
from refine_b036_glass_core2026 import apply as apply_b036_glass_core2026
from refine_b016_roof_fields import apply as apply_b016_roof_fields
from refine_dorm9_ne_lower084 import apply as apply_dorm9_ne_lower084
from refine_b038_west_corner import apply_b038_west_corner
from refine_teach5_north_return_2027 import apply_teach5_north_return_2027
from refine_b036_southeast_arc import apply as apply_b036_southeast_arc
from refine_teach13_roof_fields import apply as apply_teach13_roof_fields
from refine_dorm10_north_roof_block2025 import apply as apply_dorm10_north_roof_block2025
from refine_b038_northwest_belt import apply_b038_northwest_belt
from refine_testing_north_end_2027 import apply_testing_north_end_2027
from refine_summer_notice106 import apply as apply_summer_notice106
from refine_b065_roof_transition import apply as apply_b065_roof_transition
from refine_b007_north_top import apply_b007_north_top
from refine_east_football_practice_wall import apply_east_football_practice_wall
from refine_dorm14_rear_awnings104 import apply as apply_dorm14_rear_awnings104
from refine_summer_west_foliage_clear import apply as apply_summer_west_foliage_clear
from refine_b007_nw_wing import apply_b007_nw_wing
from refine_yifu_roof_fields import apply as apply_yifu_roof_fields
from refine_dorm9_south_plaque113 import apply as apply_dorm9_south_plaque113
from refine_east_field_tree_row import apply_east_field_tree_row
from refine_leiyuan_west_landing import apply as apply_leiyuan_west_landing
from refine_lecture_roof_pairs import apply as apply_lecture_roof_pairs
from refine_east_gate_north_rock import apply_east_gate_north_rock
from refine_b032_roof_projection import apply_b032_roof_projection
from refine_yaolan_stone_small_sign import apply as apply_yaolan_stone_small_sign
from refine_gym_ne_forecourt import apply as apply_gym_ne_forecourt
from refine_teach12_roof_fields import apply as apply_teach12_roof_fields
from refine_east_gate_lawn_overlap import apply_east_gate_lawn_overlap
from refine_b064_east_low_trees import apply_b064_east_low_trees
from refine_dorm9_se_lower2025 import apply as apply_dorm9_se_lower2025
from refine_xinshengdai_fossilwood import apply as apply_xinshengdai_fossilwood
from refine_teach3_roof_end_bars import apply as apply_teach3_roof_end_bars
from refine_east_pair_drying_racks import apply_east_pair_drying_racks
from refine_b021_court_core import apply_b021_court_core
from refine_xinshengdai_east_rock import apply as apply_xinshengdai_east_rock
from refine_teach2_roof_fields import apply as apply_teach2_roof_fields
from refine_b012_roof_boxes import apply_b012_roof_boxes
from refine_testing_west_top_extension import apply_testing_west_top_extension
from refine_dorm10_east_planters113 import apply as apply_dorm10_east_planters113
from refine_senyuan_dili import apply as apply_senyuan_dili
from refine_teach4_roof_forms import apply as apply_teach4_roof_forms
from refine_b038_northeast_red import apply_b038_northeast_red
from refine_testing_west_return_runs import apply_testing_west_return_runs
from refine_dorm15_east_more081 import apply as apply_dorm15_east_more081
from refine_library_east_planters import apply as apply_library_east_planters
from refine_research_east_northern import apply_research_east_northern
from refine_east_small_field_registration import apply_east_small_field_registration
from refine_library_east_paving import apply as apply_library_east_paving
from refine_grandstand_north_front_cages import apply as apply_grandstand_north_front_cages
from refine_dorm10_north_blank114 import apply as apply_dorm10_north_blank114
from refine_b032_street_two_storeys import apply_b032_street_two_storeys
from refine_yifu_west_cap_2027 import apply_yifu_west_cap_2027
from refine_lecture_east_return import apply as apply_lecture_east_return
from refine_dorm15_east_entry_walk083 import apply as apply_dorm15_east_entry_walk083
from refine_grandstand_center_entry import apply as apply_grandstand_center_entry
from refine_conference_roof_fields import apply as apply_conference_roof_fields
from refine_b007_ne_wing import apply_b007_ne_wing
from refine_teach10_roof_edge_2027 import apply_teach10_roof_edge_2027
from refine_xinshengdai_geologist import apply as apply_xinshengdai_geologist
from refine_dorm10_northwest_apron107 import apply as apply_dorm10_northwest_apron107
from refine_conference_south_roof_cover import apply as apply_conference_south_roof_cover
from refine_b021_south_roof_fields import apply_b021_south_roof_fields
from refine_b100_gable_2027 import apply_b100_gable_2027
from refine_dorm16_east_hedges2023 import apply as apply_dorm16_east_hedges2023
from refine_library_west_paving import apply as apply_library_west_paving
from refine_conference_atrium_grid import apply as apply_conference_atrium_grid
from refine_east_pair_hip_roofs import apply_east_pair_hip_roofs
from refine_b099_roof_tone_2027 import apply_b099_roof_tone_2027
from refine_dorm14_se_corner_paving114 import apply as apply_dorm14_se_corner_paving114
from refine_xinshengdai_west_spur import apply as apply_xinshengdai_west_spur
from refine_ne_west_roof_gable_2027 import apply_ne_west_roof_gable_2027
from refine_dorm10_northeast_apron114 import apply as apply_dorm10_northeast_apron114
from refine_b064_south_middle import apply_b064_south_middle
from refine_west_north_blue_courts import apply as apply_west_north_blue_courts
from refine_west_north_red_apron import apply as apply_west_north_red_apron
from refine_dorm10_se_lawn113 import apply as apply_dorm10_se_lawn113
from refine_teach10_west_apron_2027 import apply_teach10_west_apron_2027
from refine_library_south_service import apply as apply_library_south_service
from refine_b021_east_lawn_borders import apply_b021_east_lawn_borders
from refine_dorm9_south_blank113 import apply as apply_dorm9_south_blank113
from refine_east_basket_east_seats_2027 import apply_east_basket_east_seats_2027
from refine_teach4_west_return_entry import apply as apply_teach4_west_return_entry
from refine_b022_west_eave import apply as apply_b022_west_eave
from refine_teach2_parking_edge_2027 import apply_teach2_parking_edge_2027
from refine_dorm14_inner_march2026 import apply as apply_dorm14_inner_march2026
from refine_b031_hip_roof import apply as apply_b031_hip_roof
from refine_b030_southwest_lawn import apply as apply_b030_southwest_lawn
from refine_b013_west_roof_blocks import apply as apply_b013_west_roof_blocks
from refine_dorm10_north_stonebelt2025 import apply as apply_dorm10_north_stonebelt2025
from refine_teach3_side_entry_relocate_2027 import apply_teach3_side_entry_relocate_2027
from refine_teach4_north_road_surface import apply as apply_teach4_north_road_surface
from refine_b010_roof_forms import apply as apply_b010_roof_forms
from refine_dorm14_north_mid096 import apply as apply_dorm14_north_mid096
from refine_yifu_south_garden_path_2027 import apply_yifu_south_garden_path_2027
from refine_teach13_north_forecourt import apply as apply_teach13_north_forecourt
from refine_miaoyuan_rill066_069 import apply as apply_miaoyuan_rill066_069
from refine_dorm16_northwest_lawn119 import apply as apply_dorm16_northwest_lawn119
from refine_teach10_west_rock_display_2027 import apply_teach10_west_rock_display_2027
from refine_gym_north_link import apply as apply_gym_north_link
from refine_jingyuan_south_paths_2027 import apply_jingyuan_south_paths_2027
from refine_dorm16_north_stair087 import apply as apply_dorm16_north_stair087
from refine_museum_east_forecourt import apply as apply_museum_east_forecourt
from refine_b012_south_court_paving import apply_b012_south_court_paving
from refine_dorm9_west_mouth_stone_balls115 import apply as apply_dorm9_west_mouth_stone_balls115
from refine_yaolan_north_branch_widen_2027 import apply_yaolan_north_branch_widen_2027
from refine_teach14_roof_projections import apply as apply_teach14_roof_projections
from refine_b038_north_rebuild import apply_b038_north_rebuild
from refine_b038_height import apply as apply_b038_height
from refine_b038_south_registered import apply as apply_b038_south_registered
from refine_yaoyuan_name_sign_2027 import apply_yaoyuan_name_sign_2027
from refine_dorm16_ne_planters087 import apply as apply_dorm16_ne_planters087
from refine_senyuan_sign_bench import apply as apply_senyuan_sign_bench
from refine_senyuan_entry import apply as apply_senyuan_entry
from refine_yifu_north_walk_2027 import apply_yifu_north_walk_2027
from refine_dorm10_north_pipes2025 import apply as apply_dorm10_north_pipes2025
from refine_admin_west_court_link import apply as apply_admin_west_court_link
from refine_teach11_south_road_edges_2027 import apply_teach11_south_road_edges_2027
from refine_dorm14_ne_apron096 import apply as apply_dorm14_ne_apron096
from refine_qiushi_south_island import apply as apply_qiushi_south_island
from refine_b098_gable_2027 import apply_b098_gable_2027
from refine_teach2_south_forecourt_2027 import apply_teach2_south_forecourt_2027
from refine_yaolan_corner_sidewalk import apply as apply_yaolan_corner_sidewalk
from refine_b096_gable_2027 import apply_b096_gable_2027
from refine_dorm9_southwest_lawn113 import apply as apply_dorm9_southwest_lawn113
from refine_teach2_opposite_grove_2027 import apply_teach2_opposite_grove_2027
from refine_teach4_east_walk import apply as apply_teach4_east_walk
from refine_b066_roof_forms import apply as apply_b066_roof_forms
from refine_dorm9_south_walk113 import apply as apply_dorm9_south_walk113
from refine_teach2_opposite_grove_trees_2027 import apply_teach2_opposite_grove_trees_2027
from refine_teach4_southeast_lawn import apply as apply_teach4_southeast_lawn
from refine_dorm14_north_vents096 import apply as apply_dorm14_north_vents096
from refine_teach11_south_entry_walk_2027 import apply_teach11_south_entry_walk_2027
from refine_teach3_west_walk import apply as apply_teach3_west_walk
from refine_b105_roof_fields_2027 import apply as apply_b105_roof_fields_2027
from refine_dorm14_rear_ac2025 import apply as apply_dorm14_rear_ac2025
from refine_teach2_parking_north_2027 import apply_teach2_parking_north_2027
from refine_b021_north_roof import apply_b021_north_roof
from refine_dorm10_se_south_foot113 import apply as apply_dorm10_se_south_foot113
from refine_teach3_south_lawn import apply as apply_teach3_south_lawn
from refine_yifu_flagstone_branch_2027 import apply_yifu_flagstone_branch_2027
from refine_xinshengdai_east_stepping_2027 import apply as apply_xinshengdai_east_stepping_2027
from refine_b031_south_canopy import apply as apply_b031_south_canopy
from refine_dorm16_ne_walk087 import apply as apply_dorm16_ne_walk087
from refine_east_basket_north_seats_2027 import apply_east_basket_north_seats_2027
from refine_jingyuan_north_entry_2027 import apply_jingyuan_north_entry_2027
from refine_jingyuan_name_sign_2027 import apply_jingyuan_name_sign_2027
from refine_dorm15_ne_lane082 import apply as apply_dorm15_ne_lane082
from b022_dorm17_connector import apply as apply_b022_dorm17_connector
from dorm17_nw_turn import apply as apply_dorm17_nw_turn
from refine_leiyuan_flowerbed_2026 import apply as apply_leiyuan_flowerbed_2026
from b065_b066_lane_shoulders import apply as apply_b065_b066_lane_shoulders
from refine_grandstand_west_walk import apply as apply_grandstand_west_walk
from refine_leiyuan_blue_pavilion_2023 import apply as apply_leiyuan_blue_pavilion_2023
from lecture_north_garden import apply as apply_lecture_north_garden
from refine_teach4_north_brick_walk_2027 import apply_teach4_north_brick_walk_2027
from refine_dorm10_west_road_stone107 import apply as apply_dorm10_west_road_stone107
from teach14_north_stair_recess import apply as apply_teach14_north_stair_recess
from refine_yaolan_midline_2027 import apply_yaolan_midline_2027
from refine_dorm14_northwing_inner_glazing104 import apply as apply_dorm14_northwing_inner_glazing104
from refine_teach12_west_alley074 import apply as apply_teach12_west_alley074
from teach12_north_reveals import apply as apply_teach12_north_reveals
from refine_drilling_east_courtyard_2027 import apply_drilling_east_courtyard_2027
from refine_dorm16_east_parking2023 import apply as apply_dorm16_east_parking2023
from b065_south_ribbon import apply as apply_b065_south_ribbon
from refine_yifu_east_wall_2027 import apply_yifu_east_wall_2027
from refine_b066_east_lane_brick059 import apply as apply_b066_east_lane_brick059
from b023_sw_slot_recess import apply as apply_b023_sw_slot_recess
from refine_dorm10_ne_four_levels114 import apply as apply_dorm10_ne_four_levels114
from refine_teach10_east_upper_2027 import apply_teach10_east_upper_2027
from refine_west_field_slots_2027 import apply as apply_west_field_slots_2027
from refine_dorm14_west_undercroft104 import apply as apply_dorm14_west_undercroft104
from teach14_north_display_shelters import apply as apply_teach14_north_display_shelters
from refine_teach3_east_upper_2027 import apply_teach3_east_upper_2027
from refine_west_field_outer_apron import apply as apply_west_field_outer_apron
from admin_inner_fold_reveals import apply as apply_admin_inner_fold_reveals
from refine_teach10_south_tip_2027 import apply_teach10_south_tip_2027
from refine_dorm9_east_south_beam2023 import apply as apply_dorm9_east_south_beam2023
from refine_b032_east_upper_2027 import apply_b032_east_upper_2027
from refine_leiyuan_west_curved_walk117 import apply as apply_leiyuan_west_curved_walk117
from refine_teach2_nw_upper_2027 import apply_teach2_nw_upper_2027
from teach14_west_service_door import apply as apply_teach14_west_service_door
from refine_gym_north_grass_walk_2027 import apply as apply_gym_north_grass_walk_2027
from refine_dorm16_ne_glazed_return085 import apply as apply_dorm16_ne_glazed_return085
from b065_north_cladding import apply as apply_b065_north_cladding
from refine_teach4_south_tip_2027 import apply_teach4_south_tip_2027
from refine_teach1_south_lawn_2027 import apply as apply_teach1_south_lawn_2027
from refine_b022_east_north_eave095 import apply as apply_b022_east_north_eave095
from refine_teach13_east_parking_apron2027 import apply as apply_teach13_east_parking_apron2027
from refine_testing_south_upper_2027 import apply_testing_south_upper_2027
from b064_east_lower_reveals import apply as apply_b064_east_lower_reveals
from teach12_east_reveals import apply as apply_teach12_east_reveals
from refine_admin_east_apron2027 import apply as apply_admin_east_apron2027
from refine_staff_library_platform095 import apply as apply_staff_library_platform095
from refine_teach5_south_lower_2027 import apply_teach5_south_lower_2027
from refine_senyuan_south_curb import apply as apply_senyuan_south_curb
from refine_dorm15_north_outer081 import apply as apply_dorm15_north_outer081
from refine_dorm14_south_louver_boxes114 import apply as apply_dorm14_south_louver_boxes114
from refine_miaoyuan_rill067 import apply_miaoyuan_rill067
from refine_dorm14_east_link import apply as apply_dorm14_east_link
from refine_dorm10_south_green111 import apply as apply_dorm10_south_green111
from refine_east_main_football import apply_east_main_football
from refine_b022_west_return import apply_b022_west_return
from refine_b022_west_middle import apply as apply_b022_west_middle
from refine_history_south_hut084 import apply as apply_history_south_hut084
from east_pair_side_courts import apply_east_pair_side_courts
from refine_east_north_basketball import apply_east_north_basketball
from refine_east_small_field import apply_east_small_field
from dorm17_ne_forecourt import apply_dorm17_ne_forecourt
from refine_dorm10_east113 import apply as apply_dorm10_east113
from refine_xinshengdai_paths import apply as apply_xinshengdai_paths
from refine_b047_north import apply_b047_north
from refine_b066_west import apply_b066_west
from refine_b066_south_return import apply_b066_south_return
from refine_b066_north_door import apply_b066_north_door
from refine_health_center import apply_health_center, VIEW as HEALTH_VIEW
from refine_dorm18 import apply_dorm18, VIEWS as DORM18_VIEWS
from refine_dorm18_south import apply_dorm18_south
from refine_dorm18_upper import apply_dorm18_upper
from refine_dorm18_eave import apply_dorm18_eave
from refine_dorm18_east_crown import apply_dorm18_east_crown
from refine_dorm18_south_crown import apply_dorm18_south_crown
from refine_dorm18_east_returns import apply_dorm18_east_returns
from refine_dorm18_canopy_row import apply_dorm18_canopy_row
from refine_dorm18_support import apply_dorm18_support
from refine_health_north import apply_health_north
from refine_dorm19 import apply_dorm19, VIEWS as DORM19_VIEWS
from refine_dorm19_arcades import apply_dorm19_arcades, VIEWS as DORM19_ARCADE_VIEWS
from refine_dorm19_lintels import apply_dorm19_lintels
from refine_dorm19_street import apply_dorm19_street
from refine_dorm19_west import apply_dorm19_west
from refine_dorm19_east_upper import apply_dorm19_east_upper
from refine_dorm19_east import apply_dorm19_east
from refine_dorm19_south_entry import apply_dorm19_south_entry
from refine_dorm19_south_east_return import apply_dorm19_south_east_return
from refine_dorm19_south_west_return import apply_dorm19_south_west_return
from refine_dorm19_southwest_lowwall import apply_dorm19_southwest_lowwall
from refine_dorm19_east_inner_upper import apply_dorm19_east_inner_upper
from refine_dorm19_b1_side_stairs import apply_dorm19_b1_side_stairs
from refine_dorm19_east_corner_cells import apply_dorm19_east_corner_cells
from refine_dorm19_west_corner_cells import apply_dorm19_west_corner_cells
from refine_dorm19_south_middle import apply_dorm19_south_middle
from refine_dorm19_west_inner_upper import apply_dorm19_west_inner_upper
from refine_b012_chimney_2026 import apply as apply_b012_chimney_2026
from refine_dorm19_east_inner_ledge_correction import apply_dorm19_east_inner_ledge_correction
from refine_teach2_north import apply_teach2_north
from refine_teach2_nw_wing import apply_teach2_nw_wing
from refine_teach2_ne_wing import apply_teach2_ne_wing
from refine_teach2_sw_stair import apply_teach2_sw_stair
from refine_teach2_west import apply_teach2_west
from refine_zhongbei_approach_road import apply_zhongbei_approach_road
from refine_dorm19_vehicle_entry import apply_dorm19_vehicle_entry
from refine_dorm19_north_returns import apply_dorm19_north_returns
from refine_teaching13_west import apply_teaching13_west, VIEWS as TEACHING13_WEST_VIEWS
from refine_canteens import apply_canteens, VIEWS as CANTEEN_VIEWS
from refine_dorm_east import apply_dorm_east, VIEWS as DORM_VIEWS
from refine_yaolan_b029 import refine_yaolan_b029
from refine_admin_building import refine_admin_building, VIEW_NAMES as ADMIN_VIEWS

R=random.Random(20261214)
SOURCE="https://www.cugb.edu.cn/pano/qjxy/b/"
SIGN_VIEWS=("gate-signs","b008-signs","b008-info-signs")
TEACH2_CORNER_VIEWS={"teaching2-corner":TEACH2_CORNER_VIEW}
SOUTH_DORM_VIEWS=DORM16_VIEWS | DORM9_VIEWS | DORM15_VIEWS
HEALTH_VIEWS={"health-center":HEALTH_VIEW}
DONGXU_VIEWS={"dongxu-statue":DONGXU_VIEW}
B025_VIEWS={"testing-east":TESTING_EAST_VIEW}
WEST_TRACK_VIEWS={"west-field-track":WEST_TRACK_VIEW}
MIAOYUAN_VIEWS={"miaoyuan-pergola":MIAOYUAN_VIEW}
TEACH12_SIGN_VIEWS={"teach12-sign":TEACH12_SIGN_VIEW}
EAST1_ROSE_VIEWS={"east1-rose":EAST1_ROSE_VIEW}
B033_VIEW="教10楼 · 马克思主义学院西门"
TEACHING_VIEWS={
    "teaching-14-entrance":("教14楼 · 东门雨篷",(210,245.5,1.91),(202.9,244.45,3.19),15),
    "teaching-14-passage":("教14楼 · 南端通道",(215.1,206.93,2.13),(204.4,210.4,3.03),20),
    "teaching-12-north":("教12楼 · 北面入口",(241.3,270.8,2.26),(250.2,260.3,4.18),23),
    "teaching-12-angle":("教12楼 · 东北转角",(294.8,272.6,3.45),(273,254,10.85),23),
}

def within(x,y,rings):
    return in_ring(x,y,rings[0]) and not any(in_ring(x,y,r) for r in rings[1:])

def inset_distance(x,y,ring):
    best=math.inf
    for (ax,ay),(bx,by) in zip(ring,ring[1:]+ring[:1]):
        dx=bx-ax;dy=by-ay
        t=max(0.,min(1.,((x-ax)*dx+(y-ay)*dy)/max(dx*dx+dy*dy,1e-9)))
        best=min(best,math.hypot(x-ax-t*dx,y-ay-t*dy))
    return best

def edges(points,loop=False):
    return zip(points, points[1:]+(points[:1] if loop else []))

def landscape(parent,data):
    col=collection("06 · 东段绿化与路边设施（理想化）",parent)
    col["设计边界"]="保留地图绿地、主街和广场边界；树种表现、位置、密度与小品不是现场逐个测量。"
    col["参照全景"]=SOURCE
    m={}
    for k,n,a,b,rough,scale in [
        ("bark","浅沟棕灰树皮","44413a","746455",.90,8),
        ("leaf0","背光处深叶","233928","577348",.87,3),
        ("leaf1","中层阔叶","34502e","718e4c",.88,4),
        ("leaf2","日照叶层","466331","7a9a55",.86,4),
        ("leaf3","暖绿叶层","5b6532","9b9d52",.87,4),
        ("shrub","绿篱叶簇","29402c","587849",.89,8),
        ("ground","草地色差","536744","879769",.91,1.5),
        ("slate","广场深灰石质","606464","a2a49c",.82,7),
        ("warm","木坐板","57453a","8e6d50",.78,17),
        ("metal","深灰户外金属","2e3838","4c554e",.49,8),
        ("medal","东门蓝灰嵌石","4c686c","7e9491",.72,7)]:
        m[k]=noise_mat(n,a,b,rough,scale,110,.008 if k in ["bark","slate"] else .003)
    canopy=Batches(col)
    ground=collection("现有绿地边界内的草皮与小品",col)
    bldgs=[b["polygon"] for b in data["buildings"]]
    roads=[road["polygon"] for road in data["road_surfaces"]]
    def available(x,y,margin,local):
        scope=data["scope"]; line=scope["boundary_x_at_y_zero_m"]+scope["x_per_y_slope"]*y
        if x<line+margin or not within(x,y,local):return False
        if inset_distance(x,y,local[0])<margin:return False
        if any(within(x,y,p) or inset_distance(x,y,p[0])<margin for p in bldgs):
            return False
        return not any(within(x,y,p) or inset_distance(x,y,p[0])<margin*.45 for p in roads)
    seen=[]
    for spot in data["area_surfaces"]:
        if spot["kind"] not in {"park","garden","grass"}:continue
        if spot.get("name")=="夏日广场":continue
        rings=spot["polygon"]; ring=rings[0]
        title=spot.get("name") or spot["key"]
        surface(title+" · 原边界草皮",rings,.024,ground,m["ground"])
        x0=min(p[0] for p in ring);x1=max(p[0] for p in ring)
        y0=min(p[1] for p in ring);y1=max(p[1] for p in ring)
        area=.5*abs(sum(ax*by-ay*bx for (ax,ay),(bx,by) in edges(ring,True)))
        target=min(25,max(3,round(area/115))); put=0
        for _ in range(target*22):
            x=R.uniform(x0,x1);y=R.uniform(y0,y1)
            height=R.uniform(5.4,10.8);rad=R.uniform(1.5,3.25)
            if not available(x,y,rad+1.2,rings):continue
            if any(math.hypot(x-xx,y-yy)<r+rad+1.2 for xx,yy,r in seen):continue
            seen.append((x,y,rad));put+=1
            trunk=(x+R.uniform(-.24,.24),y+R.uniform(-.24,.24),height*.78)
            canopy.tube("自然分枝树干",m["bark"],(x,y,.16),trunk,.038*height,.011*height,8)
            for k in range(8):
                t=math.tau*(k+.35*R.random())/8
                vx=math.cos(t);vy=math.sin(t)
                z=height*(.65+.17*R.random())
                p=(x+vx*rad*.86,y+vy*rad*.86,z+R.uniform(.30,1.1))
                canopy.tube("多方向的主枝",m["bark"],(x,y,z*.81),p,.01*height,.002*height,6)
                for _ in range(11):
                    d=R.uniform(.24,1.03)*rad
                    u=t+R.uniform(-.63,.63)
                    rx=R.uniform(.21,.51)*rad
                    canopy.leaf("不规则分层阔叶",m[f"leaf{R.randrange(4)}"],
                        x+math.cos(u)*d,y+math.sin(u)*d,z+R.uniform(-.36,1.25),rx,rx*R.uniform(.69,1.03),rx*R.uniform(.46,.78))
            for _ in range(10):
                dx=R.gauss(0,rad*.26);dy=R.gauss(0,rad*.26)
                a=R.uniform(.38,.69)*rad
                canopy.leaf("亮色树冠顶部",m[f"leaf{R.choice((1,2,3))}"],x+dx,y+dy,height*.90+R.uniform(-.4,.6),a,a*.7,a*.56)
            if put>=target:break
        for (ax,ay),(bx,by) in edges(ring,True):
            d=math.hypot(bx-ax,by-ay);n=int(d/1.4)
            if n<3: continue
            dx=(bx-ax)/d;dy=(by-ay)/d
            for j in range(1,n):
                x=ax+(bx-ax)*j/n;y=ay+(by-ay)*j/n
                for sign in (1,-1):
                    xx=x+sign*.98*dy;yy=y-sign*.98*dx
                    if not available(xx,yy,.55,rings):continue
                    if R.random()<.58:
                        canopy.leaf("分段绿篱（非逐株定位）",m["shrub"],xx,yy,.48,R.uniform(.50,.67),.50,R.uniform(.33,.52))
                    break
    # Small public-space details stay inside the plaza, never in circulation lanes.
    props=Batches(ground)
    y=CFG["gate_centre_y_local_m"]
    x=512.8
    for ri,ro,w in [(.91,1.07,"medal"),(.69,.731,"medal"),(.30,.35,"slate")]:
        for i in range(96):
            a=math.tau*i/96;b=math.tau*(i+1)/96
            vs=[(x+r*math.cos(t),y+r*math.sin(t),.341) for r,t in [(ri,a),(ro,a),(ro,b),(ri,b)]]
            props.surf("校门铺地圆形嵌石（比例估计）",m[w],vs,[(0,1,2,3)])
    for x,y in [(302.9,185.4),(337.2,204.0),(362.0,243.0),(442.7,244.0),(405.0,68.7),(-58.5,260.1)]:
        if any(within(x,y,p) for p in bldgs+roads):continue
        props.box("校园长椅 · 暖木座板",m["warm"],x,y,.51,1.65,.42,.059)
        props.box("校园长椅 · 木靠背",m["warm"],x,y+.19,.84,1.65,.063,.24)
        for a in (-.62,.62):
            props.box("校园长椅 · 铸铁脚",m["metal"],x+a,y,.26,.074,.38,.48)
    canopy.flush();props.flush()
    col["补充理想化树木数量"]=len(seen)
    return len(seen)

def avenue(parent,data):
    col=collection("07 · 摇篮路的杨树、林下草带与步道",parent)
    col["设计说明"]="沿实际摇篮路轮廓两侧理想化生成；非逐树定位。保留车道与开放步道。"
    b=Batches(col)
    road=next(r["polygon"][0] for r in data["road_surfaces"] if r["name"]=="摇篮路")
    campus=data["campus"]
    obstacle=[v["polygon"] for v in data["buildings"]]+[
        v["polygon"] for v in data["road_surfaces"] if v["name"]!="摇篮路"]
    bark=noise_mat("杨树 · 老皮裂纹","493f34","8b7c62",.89,7,130,.018)
    leaf=[noise_mat("杨树 · 碎叶"+str(i),a,c,.80,7,140,.001)
          for i,(a,c) in enumerate([("3e5728","66894a"),("304b2d","577740"),
                                    ("506535","91a65e"),("63723d","b4b77b")])]
    grass=noise_mat("主路树带短草","455632","778769",.92,2,100,.011)
    paver=noise_mat("林荫路暖灰人行道","8d8c7d","bab7a5",.87,1.8,106,.007)
    root=noise_mat("树池透水铺地","676458","938b75",.84,11,130,.009)
    def yedges(x):
        ys=[b+(e-b)*(x-a)/(c-a) for (a,b),(c,e) in edges(road,True)
            if (a<=x<c) or (c<=x<a)]
        return (min(ys),max(ys)) if len(ys)>=2 else None
    scope=data["scope"]
    def valid(x,y):
        return (x>=scope["boundary_x_at_y_zero_m"]+scope["x_per_y_slope"]*y+.09
                and within(x,y,campus) and not any(within(x,y,p) for p in obstacle))
    for ob in bpy.context.scene.objects:
        if ob.name.startswith(("摇篮路高杨","高杨 ·")):
            ob.hide_render=True;ob.hide_set(True)
    for x in range(-90,501,4):
        e,f=yedges(x),yedges(x+4)
        if not e or not f: continue
        for j,sign in enumerate((-1,1)):
            for lo,hi,material,label in ((.33,1.72,paver,"连续浅暖人行道"),(1.78,3.37,grass,"路旁间断草带")):
                pts=[(x,e[j]+sign*lo,.004),(x+4,f[j]+sign*lo,.004),
                     (x+4,f[j]+sign*hi,.004),(x,e[j]+sign*hi,.004)]
                if all(valid(px,py) for px,py,_ in pts):
                    b.surf(label,material,pts,[(0,1,2,3)] if sign==1 else [(3,2,1,0)])
    count=0
    for nominal in range(-93,503,14):
        for j,sign in enumerate((-1,1)):
            x=nominal+R.uniform(-1.4,1.4)
            e=yedges(x)
            if not e:continue
            y=e[j]+sign*R.uniform(2.38,2.78)
            if not valid(x,y):continue
            height=R.uniform(10.8,15.4);rad=R.uniform(1.63,2.69)
            sway=R.uniform(-.42,.46)
            b.tube("高大杨树 · 微弯树干",bark,(x,y,.005),(x+sway,y+.15,height*.91),.018*height,.004*height,10)
            b.box("树池地块",root,x,y,.012,.91,.91,.027,.05)
            for k in range(11):
                t=math.tau*R.random()
                fr=.40+.045*k; z=height*fr
                rr=rad*(.69+.30*math.sin(math.pi*k/11))
                a=(x+math.cos(t)*rr,y+math.sin(t)*rr,z+R.uniform(.82,2.7))
                origin=(x+sway*fr,y,z-.52)
                b.tube("杨树外伸分枝",bark,origin,a,.069*(1-.045*k),.015,7)
                for n in range(23):
                    mix=R.uniform(.51,1.22)
                    u=origin[0]+(a[0]-origin[0])*mix+R.gauss(0,.40)
                    v=origin[1]+(a[1]-origin[1])*mix+R.gauss(0,.38)
                    w=origin[2]+(a[2]-origin[2])*mix+R.gauss(.16,.46)
                    zrad=R.uniform(.145,.350)
                    b.leaf("杨树微簇叶片",leaf[R.randrange(4)],u,v,w,zrad*R.uniform(.75,1.35),zrad,zrad*.48)
            for _ in range(27):
                u=x+sway+R.gauss(0,.48);v=y+R.gauss(0,.48)
                w=height*.93+R.gauss(0,.39);r=R.uniform(.16,.32)
                b.leaf("杨树顶冠新叶",leaf[R.randrange(4)],u,v,w,r,r*.80,r*.80)
            count+=1
    for o in b.flush():
        if not o or o.type!="MESH":continue
        for mod in o.modifiers:
            if mod.type!="NODES":continue
            g=mod.node_group
            try:
                smooth=g.nodes.new("GeometryNodeSetShadeSmooth")
                mat=next(n for n in g.nodes if n.bl_idname=="GeometryNodeSetMaterial")
                inst=next(n for n in g.nodes if n.bl_idname=="GeometryNodeInstanceOnPoints")
                g.links.new(mat.outputs["Geometry"],smooth.inputs["Geometry"])
                g.links.new(smooth.outputs["Geometry"],inst.inputs["Instance"])
            except RuntimeError:pass
    col["杨树模型数量"]=count

def studio(scene,parent,data):
    # A coherent, softly directional afternoon rather than an unlit GIS browse.
    old=next((o for o in scene.objects if o.type=="LIGHT" and o.name.startswith("三月东门")),None)
    if old:
        target=Vector((.51,-.57,.64))
        old.rotation_euler=(-target).to_track_quat("-Z","Y").to_euler()
        old.data.energy=2.52;old.data.angle=math.radians(1.12)
        old.data.color=(1,.88,.74)
    scene.view_settings.view_transform="AgX"
    scene.view_settings.look="AgX - Medium High Contrast"
    scene.view_settings.exposure=.05
    col=collection("91 · 全局静态审阅视角（无动画）",parent)
    def still(title,eye,at,lens,ortho=None):
        camera=bpy.data.cameras.new(title);camera.lens=lens;camera.clip_end=3500
        if ortho:
            camera.type="ORTHO";camera.ortho_scale=ortho
        o=bpy.data.objects.new(title,camera);col.objects.link(o)
        o.location=eye;o.rotation_euler=(Vector(at)-o.location).to_track_quat("-Z","Y").to_euler()
        return o
    views={
       "overview":still("东段俯瞰", (684,-472,620),(210,105,1),45,1030),
       "walk":still("摇篮路 · 人行视角",(405,128.65,1.74),(290,125.35,3.0),28),
       "library":still("图书馆 · 南向阶梯",(263,131,4.05),(256,163,6.4),18),
       "sports":still("体育馆 · 东北外立面",(41,113,2.75),(16,92,6.65),24),
       "junction":still("中北路 · 静态过街",(136,166,1.73),(133,205,2.98),23),
       "conference":still("国际会议中心 · 完整外形",(-212,114,1.65),(-140,179,30.8),33),
       "conference-east":still("国际会议中心 · 东侧外立面",(-102.7,220,2),(-114.3,202,7.35),21),
       "gate":still("东校门 · 入口广场",(528.8,11.65,1.71),(496.0,11.88,3.35),14.5),
       "gate-signs":still("字牌 · 东门两翼校名",(535.0,10.65,1.85),(510,11.9,1.1),19),
       "b008-signs":still("字牌 · 教3楼蓝白号牌",(444.2,141.4,7.4),(441.08,151,8.19),65),
       "b008-info-signs":still("字牌 · 信息工程学院入口",(493.2,143.3,1.77),(496.2,151.13,2.14),65)
    }
    for group in (TEACHING_VIEWS,DINING_VIEWS,RESEARCH_VIEWS,
                  TEACHING_24_VIEWS,TEACHING_1_VIEWS,YIFU_VIEWS,TEACHING_5_VIEWS,DORM_VIEWS,CANTEEN_VIEWS,TEACHING13_WEST_VIEWS,DORM17_VIEWS,DORM18_VIEWS,DORM19_VIEWS,RESEARCH_GARDEN_VIEWS,TEACHING_CORNER_VIEWS,TEACHING24_END_VIEWS,TEACH2_CORNER_VIEWS,SOUTH_DORM_VIEWS,HEALTH_VIEWS,LECTURE_VIEWS,LECTURE_NORTH_VIEWS,DONGXU_VIEWS,EAST_PAIR_VIEWS,EAST1_CORNER_VIEWS,B025_VIEWS,STAND_VIEWS,WEST_TRACK_VIEWS,TEACH12_SIGN_VIEWS,EAST1_ROSE_VIEWS,MIAOYUAN_VIEWS):
        views.update({key:still(*pose) for key,pose in group.items()})
    face10=teaching10_face(data)
    views["teach10-west"]=still(B033_VIEW,face10.p(TEACH10_U+4.2,9.9,2.33),face10.p(TEACH10_U+1.70,.25,4.02),25)
    scene.camera=views["overview"]
    return views

def indoor(scene,paths):
    rooms=[]
    for path in paths:
        if not path.is_file():raise FileNotFoundError(path)
        with bpy.data.libraries.load(str(path),link=False) as (src,dst):
            dst.scenes=sorted(src.scenes)
        for s in dst.scenes:
            s.name="室内 · "+s.name.replace("中国地质大学（北京） · 体育馆","")
            s["室外对应楼栋"]="B005 · 地大体育馆"
            s["拼接说明"]="独立局部坐标。未将推定的室内平面/层高冒充测绘后整体坐标。"
            rooms.append(s.name)
    gym=next(o for o in scene.objects if o.get("档案编号")=="B005")
    gym["打开室内"]="在 Blender 顶部的场景列表选择「室内 · …」"
    gym["可打开的室内"]= " | ".join(rooms)
    scene["体育馆室内场景数"]=len(rooms)
    return rooms

def main(a):
    with gzip.open(a.layers,"rt") as f:data=json.load(f)
    bpy.ops.wm.open_mainfile(filepath=str(a.base.resolve()))
    scene=bpy.context.scene;scene.name="主场景 · 国际会议中心及以东"
    parent=next(c for c in scene.collection.children if c.name.startswith("LOD ·"))
    # The first high-detail dining overlay was authored in site coordinates;
    # cancel the B036 parent's transform so it is not translated a second time.
    corrected=[]
    for ob in scene.objects:
        if ob.name.startswith("餐饮楼") and ob.parent and ob.parent.get("地图ID")=="w627109330":
            ob.matrix_parent_inverse=ob.parent.matrix_world.inverted()
            corrected.append(ob.name)
    scene["餐饮楼立面校正"]="；".join(corrected)
    confirmed_names=json.loads((Path(__file__).with_name("verified-building-names.json")).read_text(encoding="utf8"))
    by_id={r["id"]:r for r in confirmed_names["corrections"]}
    for obj in scene.objects:
        row=by_id.get(obj.get("档案编号"))
        if not row:continue
        assert obj.get("地图ID")==row["osm"], f"Building identity changed: {row['id']}"
        obj["校方平面图建筑名"]=row["name"]
        obj["原底图标签"]=row["prior"]
        obj["来源 · 原校方平面"]=confirmed_names["official_tour"]
        if "alias" in row:
            obj["楼栋别称"]=row["alias"]
            obj["平面图标识"]=row["plan_label"]
            obj["别称出处"]=row["alias_source"]
            obj["楼名交叉校核"]=row["crosscheck_plan"]
        obj.name=f"{row['id']} · {row['name']} · {row['osm']}"
    for row in data["buildings"]:
        if row["archive_code"] in by_id:
            row["name"]=by_id[row["archive_code"]]["name"]
    plaza=refine_summer_plaza(data,parent)
    scene["夏日广场参考源"]=plaza["参考照片"]
    n=landscape(parent,data)
    avenue(parent,data)
    refinate_gate(scene,parent,data)
    apply_east_gate_fixed(scene,parent)
    apply_east_gate_fixed_north(scene,parent)
    apply_east_gate_garden_stones(scene,parent)
    apply_east_gate_info_cabinet(scene,parent)
    refine_zhongbei(scene,parent,data)
    street_views=refine_zhongbei_walk(scene,parent,data)
    facades=apply_facades(scene,data)
    bpy.context.view_layer.update()
    apply_library_east(scene)
    apply_library_west(scene)
    apply_library_east_entry(scene)
    apply_library_returns(scene)
    apply_library_terrace(scene)
    apply_library_north(scene)
    apply_library_ribs(scene)
    scene["全景立面更新"]= " / ".join(facades)
    conference=apply_conference(scene,data)
    bpy.context.view_layer.update()
    apply_conference_north(scene,parent,data)
    scene["国际会议中心外立面网格"]=conference["objects"]
    scene["国际会议中心旧件隐藏"]=conference["superseded"]
    teaching=apply_east_teaching(parent,data)
    bpy.context.view_layer.update()
    apply_teach3_west(scene,parent,data)
    apply_teach3_west_wing_return(scene,parent,data)
    studies=apply_teaching(scene,data)
    scene["教3楼和综合教学楼立面索引"]="B008 / B011"
    scene["教3楼和综合教学楼新增网格"]=len(teaching.all_objects)
    scene["教12楼和教14楼新增网格"]=sum(r["objects"] for r in studies.values())
    scene["教12楼与教14楼门牌"]="按全景判读楼号，用简化笔画表现；不代表实景字体。"
    signs=apply_east_signs(parent,data)
    apply_teach3_math_canopy(scene,parent,data)
    apply_east_gate_letters(scene)
    scene["字牌细化索引"]="东门校名两翼 / B008 教3楼入口"
    scene["字牌细化对象数"]=len(signs.all_objects)
    views=studio(scene,parent,data)
    views.update(street_views)
    museum_views=refine_history_museum(scene,parent,data)
    museum_views.update(refine_history_museum_east(scene,parent,data))
    museum_views.update(refine_history_museum_north(scene,parent,data))
    views.update(museum_views)
    # Add surface details to existing archive roots; do not count them twice.
    apply_dining_b036(scene,parent,data)
    apply_research(scene,data)
    apply_research_garden(scene,parent,data)
    bpy.context.view_layer.update()
    apply_teaching_24(scene,parent,data)
    apply_teach4_west(scene,parent,data)
    views.update(refine_admin_building(scene,parent,data))
    bpy.context.view_layer.update()
    apply_teaching_1(scene,parent,data)
    apply_yifu(scene,data)
    apply_yifu_north_ramp(scene,data)
    apply_yifu_current_crest(scene,parent,data)
    bpy.context.view_layer.update()
    refine_yaolan_b029(scene,parent,data)
    apply_teach4_north(scene,parent,data)
    apply_teach4_north_drain(scene,parent,data)
    apply_teach4_wing_entry(scene,parent,data)
    apply_teach4_south_narrow(scene,parent,data)
    # The east doorway planting references Yifu’s existing folded leaves.
    apply_teaching_5(scene,data)
    dormitories=apply_dorm_east(scene,parent,data)
    scene["宿舍新增外立面网格"]=len(dormitories.all_objects)
    canteens=apply_canteens(scene,parent,data)
    apply_b022_west_return(scene,parent,data)
    apply_b022_west_middle(scene)
    scene["双餐厅新增网格"]=sum(v["objects"] for v in canteens.values())
    west=apply_teaching13_west(scene,parent,data)
    scene["综合教学楼西面新增网格"]=len(west.objects)
    with gzip.open(LOD.parent/"model/campus-layers.json.gz","rt") as f: full=json.load(f)
    apply_priority_dorms(scene,parent,data)
    apply_dorm17_north(scene,parent,data)
    apply_dorm17_east(scene,parent,data)
    apply_dorm17_west(scene,parent,data)
    apply_dorm17_northeast(scene,parent,data)
    apply_dorm17_south_upper(scene,parent,data)
    apply_dorm17_southwest(scene,parent,data)
    apply_dorm17_south_lower(scene,parent,data)
    apply_dorm17_north_door(scene,parent,data)
    apply_dorm17_ne_entry(scene,parent,data)
    apply_dorm18(scene,parent,data,full)
    apply_dorm18_south(scene,parent,full)
    apply_dorm18_upper(scene,parent,full)
    apply_dorm18_eave(scene,parent,full)
    apply_dorm18_east_crown(scene,parent,full)
    apply_dorm18_south_crown(scene,parent,full)
    apply_dorm18_east_returns(scene,parent,full)
    apply_dorm18_canopy_row(scene,parent,full)
    apply_dorm18_support(scene,parent,data,full)
    apply_health_center(scene,parent,data,full)
    apply_health_north(scene,parent,full)
    apply_lecture_hall(scene,parent,data)
    apply_lecture_north(scene,parent,data)
    apply_east_pair(scene,parent,data)
    apply_east_pair_side_courts(scene,data)
    apply_b059_north(scene,parent,data)
    apply_b059_west(scene,parent,data)
    apply_b059_east(scene,parent,data)
    apply_b064_corner(scene,parent,data)
    apply_east1_rose(scene,parent,data)
    apply_teach10(scene,parent,data)
    apply_teach13_north(scene,parent,data)
    apply_teach13_entry_steps(scene,parent,data)
    apply_teach13_north_glazing(scene,parent,data)
    apply_teach13_east_galleries(scene,parent,data)
    apply_teach13_east_soffit(scene,parent,data)
    apply_teach13_south(scene,parent,data)
    apply_teach13_west_upper(scene,parent,data)
    apply_teach13_sw_openings(scene,parent,data)
    apply_research_east_sign(scene,data)
    apply_research_east_upper(scene,parent,data)
    apply_testing_east(scene,parent,data)
    apply_teach11_southeast(scene,parent,full)
    apply_testing_roof_visible(scene,data)
    apply_rough_grounding(scene)
    apply_b038_south(scene,parent,data)
    apply_b038_east(scene,parent,data)
    apply_b038_north_street(scene,parent,data)
    apply_b038_roof(scene,parent,data)
    apply_b047_north(scene,parent,data)
    apply_b066_west(scene,parent,data)
    apply_b066_south_return(scene,parent)
    apply_b066_north_door(scene,parent)
    apply_grandstand(scene,parent,data)
    apply_grandstand_north_stair(scene,parent,data)
    apply_grandstand_north_wall(scene,parent,data)
    apply_grandstand_west_shell(scene,parent,data)
    apply_grandstand_west_north_openings(scene)
    apply_grandstand_central_booth(scene,parent,data)
    apply_west_track(scene,parent,data)
    apply_west_field_details(scene,parent,data)
    apply_east_courts(scene)
    apply_east_volleyball_lines(scene)
    apply_east_north_basketball(scene,parent,data)
    apply_east_small_field(scene,parent,data)
    apply_east_main_football(scene,parent,data)
    apply_east_tennis(scene)
    apply_east_tennis_nets(scene)
    uncertain,=[o for o in scene.objects if o.get("档案编号")=="B030" and o.get("地图ID")=="w436059504"]
    uncertain["原底图标签"]="中国地质大学校医院"
    uncertain["地图名称"]="未确认楼名"
    uncertain["校方平面图建筑名"]="未确认楼名"
    uncertain["状态"]="保留底图粗体量，同名不能证实院舍；公开青玻璃门厅为 B031。"
    uncertain.name="B030 · 未确认楼名 · w436059504"
    # Keep the original source label in the archaeology above; reflect the
    # verification result in the reader-facing scene index only.
    next(q for q in data["buildings"] if q["archive_code"]=="B030")["name"]="未确认楼名（底图原标校医院）"
    apply_dorm19(scene,parent,data)
    apply_dorm19_arcades(scene,parent,data)
    apply_dorm19_lintels(scene,parent,data)
    apply_dorm19_street(scene,parent,data)
    apply_dorm19_west(scene,parent,data)
    apply_dorm19_east(scene,parent,data)
    apply_dorm19_east_upper(scene,parent,data)
    apply_dorm19_south_entry(scene,parent,data)
    apply_dorm19_south_east_return(scene,parent,data)
    apply_dorm19_south_west_return(scene,parent,data)
    apply_dorm19_southwest_lowwall(scene,parent,data)
    apply_dorm19_east_inner_upper(scene,parent,data)
    apply_dorm19_b1_side_stairs(scene,parent,data)
    apply_dorm19_east_corner_cells(scene,parent,data)
    apply_dorm19_west_corner_cells(scene,parent,data)
    apply_dorm19_south_middle(scene,parent,data)
    apply_dorm19_west_inner_upper(scene,parent,data)
    apply_dorm19_east_inner_ledge_correction(scene,parent,data)
    apply_teaching_corners(scene,parent,data)
    apply_teach1_west(scene,parent,data)
    apply_teaching24_ends(scene,parent,data)
    bpy.context.view_layer.update()
    apply_teach12_sign(scene,parent,data)
    apply_teach2_corner(scene,parent,data)
    apply_teach2_north(scene,parent,data)
    bpy.context.view_layer.update()
    apply_teach2_west(scene,parent,data)
    apply_teach2_nw_wing(scene,parent,data)
    apply_teach2_ne_wing(scene,parent,data)
    apply_teach2_sw_stair(scene,parent,data)
    apply_dorm16(scene,parent,data)
    apply_dorm9(scene,parent,data)
    apply_dorm15(scene,parent,data)
    gate=bpy.data.collections["04 · 东门双弧石门、雕像、护栏"]
    statue_parts=[o for o in gate.objects
                  if o.name.startswith(("中轴雕像 · ","雕像剪影 · ")) or o.name=="雕像石台"]
    assert len(statue_parts)==10
    monument=collection("冬旭广场毛泽东像（剪影示意）",gate)
    for part in statue_parts:
        monument.objects.link(part)
        gate.objects.unlink(part)
    monument["校方地名来源"]="https://www.cugb.edu.cn/xynews/43236.jhtml"
    monument["说明"]="位于冬旭广场西侧，面向东；保留原示意几何供复核，新外观与台基见子集合。"
    apply_dongxu_statue(scene)
    apply_zhongbei_gate(scene,parent,data)
    apply_zhongbei_ginkgos(scene,parent,data)
    apply_zhongbei_gate_hardware(scene,parent,data)
    apply_zhongbei_approach_road(scene,parent,data)
    apply_dorm19_vehicle_entry(scene,parent,data)
    apply_dorm19_north_returns(scene,parent,data)
    apply_east_tree_crowns(scene,parent,data)
    apply_b015_ginkgo(scene,parent,data)
    apply_museum_ginkgo_crowns(scene,parent,data)
    apply_ne_gate_low_rows(scene,parent,data)
    apply_ne_gate_parcel_strip(scene,parent,data)
    add_lamps(scene,parent)
    apply_dongxu_sward(scene,parent)
    apply_diagonal_grove(scene,parent,data)
    apply_jingyuan_sward(scene,parent,data)
    build_jingyuan_bamboo_walk(scene,parent)
    apply_senyuan_ginkgos(scene,parent,data)
    apply_senyuan_canopy(scene,parent,data)
    apply_teaching_lane(scene,parent,data)
    apply_lane_terminal(scene,parent,data)
    apply_miaoyuan_pergola(scene,parent,data)
    apply_miaoyuan_platform067(scene,data)
    apply_miaoyuan_platform068(scene,data)
    apply_miaoyuan_rock069(scene,data)
    apply_miaoyuan_west065(scene,data)
    apply_miaoyuan_sign065(scene,data)
    apply_east_gate_diagonal_road(scene,parent,data)
    apply_yaolan_east_road(scene,parent,data)
    apply_xueyuan_profile(scene,parent)
    verify_xueyuan_profile(scene)
    apply_teach2_parking(scene,parent)
    bpy.context.view_layer.update()
    apply_research_roof(scene)
    apply_research_north_street(scene,parent,data)
    apply_research_west_street(scene,parent,data)
    apply_generic_crowns(scene,parent)
    print('CUGB crowns',check_generic_crowns(scene),flush=True)
    apply_zhongbei_crossing(scene)
    apply_zhongbei_north(scene)
    apply_zhongbei_crossing_pair(scene)
    apply_jinshiping(scene,parent)
    apply_jinshiping_screen(scene,parent)
    apply_yaolan_poplar_leaves(scene)
    apply_dorm16_north(scene)
    apply_dorm16_east_south(scene)
    apply_yaolan_junction(scene)
    apply_yaolan_four_crossings(scene)
    bpy.context.view_layer.update()
    apply_zhongbei_south_markings(scene)
    apply_yaolan_notice_shelter(scene)
    apply_yaolan_stone(scene)
    bpy.context.view_layer.update()
    apply_test11_east(scene)
    bpy.context.view_layer.update()
    apply_dorm9_west(scene)
    apply_xue19_south(scene)
    apply_dorm14_north(scene)
    apply_northeast_teach1_access(scene)
    apply_teach10_southwest(scene)
    apply_teach10_north_upper(scene)
    apply_teach10_planter(scene,data)
    apply_qiushi_forecourt(scene, scene.collection)
    apply_miaoyuan_north_walk(scene)
    apply_dorm10_west_entry(scene)
    apply_dorm10_south_visible(scene)
    apply_dorm10_south_recess(scene)
    apply_zhongbei_middle_link(scene)
    apply_qiuzhen_west_mouth(scene)
    apply_dining_north_access(scene)
    apply_xinshengdai_paths(scene)
    apply_dining_north_forecourt(scene)
    apply_dongxu_understory(scene, scene.collection)
    apply_b066_south_facade(scene, scene.collection)
    apply_b066_east_facade(scene, scene.collection)
    apply_b066_north_facade(scene, scene.collection)
    apply_b066_steel_truss(scene, scene.collection)
    apply_qiuzhen_b066_frontage(scene)
    apply_yaolan_west_square_link(scene)
    apply_yaolan_gym_corridor(scene)
    apply_dorm9_lawn_edge(scene)
    apply_gym_northeast_stair(scene)
    apply_jinshiping_exhibits(scene, scene.collection)
    apply_jinshiping_east(scene)
    apply_jinshiping_sport_edge(scene, scene.collection)
    apply_teach2_south_lawn(scene)
    build_leiyuan_sign(scene)
    build_leiyuan_north_walk(scene)
    build_yaolan_map_sign(scene,data)
    build_yaolan_tree_pits(scene)
    build_staff_library(scene,data)
    build_dorm16_forecourt(scene,data)
    bpy.context.view_layer.update()
    views["plaza"]=next(o for o in scene.objects if o.type=="CAMERA" and "夏日广场" in o.name)
    names=indoor(scene,a.interior)
    apply_gym_crest()
    scene["成景说明"]="东段建筑、主路与广场按底图；景观小品、树木和铺装作理想化。"
    scene["拍摄配置"]="仅静态视角，无关键帧、无视频。"
    index=bpy.data.texts.new("北地东段 · 场景和楼栋索引")
    index.write("在 Blender 的场景列表切换室外主场景与体育馆室内。\n"
                "室内保留房间局部坐标，不把推定方位当真实测绘。篮球馆 2026 版中场盾徽参照官方实照；旧全景圆徽不混入。\n"
                "主路、广场与建筑轮廓来自开放底图；树木小品按理想化生成。\n"
                "东门冬旭广场西侧：毛泽东像面东，依校方全景重建手臂姿势、衣摆、台基和四级前阶；非扫描肖像。像旁成对卷臂球灯按后勤近照和雪景原片复原。教2与教3之间按后勤报道补局部贴地灰石板，两端渐合原地面，无新增门或围挡。淼园按官方全景复原中西段一组黑钢暖木折廊、灰石和坐凳，其他未证平台不追加。\n"
                "B059 东2楼与 B064 东1楼：以校方2026年9月照片为准，精修新通道与相对立面，另补东2楼北长墙、两处石门套。\n"
                "B033 教10楼（南翼楼）西门：保留原两块活字和西南返墙，角外草池按两机位复原。B025 测试楼（教11楼）：以两处学校全景校对东墙南段材院门及能源学院牌；东侧北部低窗保留。\n"
                "B020 老阶梯教室：按全景建南面玻璃带和西面方砖、角门；未补不可辨的北东侧。\n"
                "21栋尚未精修的粗模仅修与原地表接触，原屋顶、原足迹和楼名不变。B095转入独立看台组件；B038为家属区29号楼（高三楼），南北及部分东西立面有照片实证，名义屋顶34.0m非实测；B047是历史记录，不在现行范围。B012学19楼东西翼下部局部架空按校方全景开洞留柱，门厅和两端围合不改；净高按图估算。B066复原西立面、南折角及北墙西端单门，不改档案名称、屋顶或邻近连廊。\n"
                "B095 西运动场看台：波浪棚、分色座席与原足球场方向一致；环道由模板重建，非测绘。\n"
                "教2楼朝淼园北凹段依据两站全景复原；两侧短翼未改。学19楼中北路侧外西墙中高段按全景复原，西北端车库未测。\n"
                "东门斜路接冬旭广场内侧，不穿门柱；摇篮路东段沿原路轴拟合宽度并开放五个支口，非实测。\n"
                "中北路：门内北段保留原路轴，按实景拟合慢行带与人行铺面，宽度非实测。过街路漆、馆前步道与树冠母版可分别编辑，静态观察点仅用于核验。\n"
                "B065 校史馆：西立面、入口、坡道和逐字手绘的「校史館」在同一馆体下。其他面未核实。\n"
                "B036 餐饮中心：北门四级台阶、六枚替代活字与夏日广场一侧东立面。背面未测绘。\n"
                "B010 科研楼（综合科研楼）：南面折窗、三段雨篷、东侧近段三组低窗、高位五窄窗与立肋、东草地与北鸢尾；北墙和东侧北段仍为示意。窗排不是楼层数。\n"
                "B006 教5楼：东侧四柱门廊与北面次门，门楣按全景手绘。屋面依较新实景只留立杆，西、南立面和屋顶均未测绘。\n"
                "B016 图书馆：东南、西南两翼窗罩、侧门、南侧石基和平台东西两侧双跑楼梯均按校方全景复原。保留原南门与中央主阶。北面西段实景可见窗和西北转角五道石肋已补；其余北面与屋顶未核。\n"
                "晶园：沿用现有树位，精修树冠、短草、竹篱和根部；森园银杏为既有两处代表性树位，不是实测树数。\n"
                "B007 教1楼：南侧暖砖高框、圆角窗裙和首层菱格。院系经核，未知门牌不推断。\n"
                "B017 逸夫楼：西端「逸夫实验楼」五字和东端玻璃雨篷是同一栋楼的两处南门。东短翼南面高墙按更新的现场状况使用新版盾徽；安装尺寸、东墙与屋面未测绘。\n"
                "B018 综合办公楼（行政楼）：图书馆侧东门、南面、西翼与内院，蓝底楼牌按字分曲线。北端与屋顶简化。\n"
                "B009 教2楼：南院宽檐与地球科学与资源学院门牌；B029 教4楼：临路窄窗、玻璃门罩与经济管理学院门牌。\n"
                "教2楼东短面、东南转角开启窗扇及教4楼东南角有校方全景参考。教2步道落地、教13扶手落到对应踏面；未补不明的门。\n"
                "教2楼、教4楼牌为替代活字。教4楼小门位置为视觉估设。\n"
                "教4楼前摇篮路北侧四株杨树：枝梢、叶柄和折叶母版可编辑，形态为理想化示意。\n"
                "B022 教工餐厅：南山墙出口、东面入口及夹道。B027 清真餐厅：东面偏门和低砖附翼。未复原内部、背面或小牌字。\n"
                "B028 学16楼、B024 学9楼、B026 学15楼：按校方全景精修局部外立面，楼高和未见侧面未逐面测量。\n"
                "B014 学14楼：夏日广场东侧五层凹庭；B015 学10楼：北面灰框红砖、已见外门及西短面三处挑阳台。只补可核立面，未认定正门。\n"
                "B008 教3楼：南面参照及西端六轴三排；B011 综合教学楼：北面、东面入口与西门、下三道和新增五道西侧悬挑廊；西侧尺寸估设。北主雨棚西端方柱按校方全景复原教13楼牌；北主门和东侧门按校方全景各恢复八级，平台、玻璃门槛和扶手同步校正。B010 科研楼南墙东牌原位精修，西牌及朝东返墙保持原状。\n"
                "B019 探工楼（教12楼）：北门及转角窗。B105 地调楼（教14楼）：东门及南端穿行通道。\n"
                "教12楼西北侧门牌按实景做活字；另一侧及教14楼门牌保留旧示意。各栋沿用原档案编号，新增立面网格不单独计作建筑。\n"
                "东门校名是校方中文标准字墨稿转制的独立封闭曲线，厚度和落位按实景估设；教3楼门牌字体替代和缺证处见资料集合。\n\n"
                +"\n".join(f'{r["archive_code"]}  {r["name"] or "未标名"}  {r["key"]}'
                           for r in sorted(data["buildings"],key=lambda q:q["archive_code"]) if r["campus"])
                +"\nB013  学18楼  w244249223 · 西界外指定单栋，檐高按档案55.70m。\nB031  中国地质大学社区卫生服务中心  w436059505 · 西界外指定单栋，东玻璃门厅、南红砖翼和已核北立面。\n"
                +"\n体育馆室内：\n"+"\n".join(names)+"\n")
    a.out.mkdir(parents=True,exist_ok=True)
    bpy.context.window.scene=scene
    bpy.context.preferences.filepaths.save_version=0
    scene.render.resolution_x=1440;scene.render.resolution_y=960
    # Keep the packed fonts portable and avoid disclosing host paths in stills.
    for font in bpy.data.fonts:
        if font.packed_file:
            font.filepath="//"+Path(font.filepath).name
    scene.render.use_stamp_filename=False
    scene.render.use_stamp=False
    scene.render.filepath="//"
    if not a.keep_survey_context:
        remove_exterior(scene)
    apply_chengfu_north_approach(scene)
    apply_southwing_north_garden(scene,layers=data)
    apply_east_gate_south_hut(scene,scene.collection)
    build_dorm17_north_apron(scene,data)
    apply_dorm17_ne_forecourt(scene,data)
    build_dorm17_north_lawn(scene,data)
    apply_teach5_west_south(scene,data)
    apply_teach5_west_north(scene,data)
    apply_teach5_west_centre(scene,data)
    apply_teach5_roof(scene,data)
    apply_teach5_roof_mast(scene,data)
    apply_b101_open_strip(scene,data)
    apply_teach12_frontage(scene)
    apply_gym_east_paving(scene)
    apply_leiyuan_pavilion(scene)
    apply_dorm_west_walk(scene)
    apply_b022_court(scene)
    apply_rose096(scene)
    apply_dorm14_east_link(scene)
    apply_northroad_link(scene)
    apply_southspur104(scene)
    apply_plants104(scene)
    apply_court104(scene)
    apply_frontage105(scene)
    apply_southbeds105(scene)
    apply_pergola105(scene)
    apply_summer_west_roof(scene)
    apply_northstairs098(scene)
    apply_northbeds098(scene)
    apply_plaza_surface(scene)
    apply_b022_surface(scene)
    apply_northroad_surface(scene)
    apply_dorm14_north_forecourt(scene)
    apply_southspur_surface(scene)
    apply_court104_fragments(scene)
    apply_westplaza106(scene)
    apply_summer_conifers(scene)
    apply_summer_stone_platform(scene)
    apply_conference_east_lawn107(scene)
    apply_yaolan_sw_display(scene)
    apply_westfield_north_flower(scene)
    apply_yaolan_stone_pavers(scene)
    apply_conference_road108_marking(scene)
    apply_frontage106_notice(scene)
    apply_gym_north_apron111(scene)
    apply_zhongbei_gate_forecourt(scene)
    apply_dorm17_west_lawn(scene)
    apply_dining_southeast_lamps(scene)
    apply_dining_south_highface(scene)
    apply_dorm16_dual_globe118(scene)
    apply_dorm16_north_lamp_markings(scene)
    apply_dorm17_south_walk(scene,data)
    apply_dorm14_south_upper114(scene)
    apply_conference_south_walk108(scene)
    apply_teach10_blue_shapes(scene,parent,data)
    apply_dorm17_west_path(scene,data)
    apply_dorm10_south_lawn(scene)
    apply_dorm10_south_green111(scene)
    apply_east_field_floodlights(scene,parent,data)
    apply_dorm14_south_paving114(scene)
    apply_dorm10_north_annex105(scene)
    apply_dorm10_east113(scene)
    apply_teach3_north_lawn(scene,parent,data)
    apply_dorm14_east_ends(scene)
    apply_dorm14_plaza2026(scene)
    apply_dorm9_east_upper085(scene)
    apply_outdoor_climbing_wall(scene,parent,data)
    apply_climbing_refurbishment(scene,parent,data)
    apply_history_south_hut084(scene)
    apply_leiyuan_red_roof118(scene)
    apply_leiyuan_northeast_edge119(scene)
    index.write("\nB104：底图误标建筑保留档案但隐藏原楼体，按校方2024记录及多期正射重建南翼楼北侧开放绿地。\n"
                "B021：学17北长墙前灰色错缝铺面连续接通北门阶与原道路；宽度为模型估配。\n"
                "B006：教5楼西面南端翼上两排四轴实窗，遮挡余段不外推。\n"
                "B101：学院路西侧开放浅色条带，原错误概念楼和档案保留，隐藏楼体并修正地表。\n")
    apply_dorm15_north_court(scene)
    apply_dorm9_north_corner(scene)
    apply_dining_west_bollards(scene)
    apply_b030_low_hall(scene)
    apply_dorm10_hip_roofs(scene)
    apply_dorm9_hip_roof(scene)
    apply_dorm1516_rooftop_covers(scene)
    apply_b007_roof(scene,parent,data)
    apply_b007_north_recess(scene,parent,data)
    apply_b036_roof_cover(scene)
    apply_summer_stage_west_beds(scene)
    apply_drilling_practice_low(scene)
    apply_gym_west_roof(scene)
    apply_miaoyuan_rill067(scene,data)
    apply_summer_name_sign(scene)
    apply_dorm15_east_visible(scene)
    apply_testing_nw_2027(scene,data)
    apply_admin_roof_core(scene)
    apply_miaoyuan_stepping070(scene,data)
    apply_dorm9_15_display_cases(scene)
    apply_east_gate_south_hut_windows(scene,parent)
    apply_b036_glass_core2026(scene)
    apply_b016_roof_fields(scene)
    apply_dorm9_ne_lower084(scene)
    apply_b038_west_corner(scene,parent,data)
    apply_teach5_north_return_2027(scene,data)
    apply_b036_southeast_arc(scene)
    apply_teach13_roof_fields(scene)
    apply_dorm10_north_roof_block2025(scene)
    apply_b038_northwest_belt(scene,parent,data)
    apply_testing_north_end_2027(scene,data)
    apply_summer_notice106(scene)
    apply_b065_roof_transition(scene)
    apply_b007_north_top(scene,parent,data)
    apply_east_football_practice_wall(scene,parent,data)
    apply_dorm14_rear_awnings104(scene)
    apply_summer_west_foliage_clear(scene)
    apply_b007_nw_wing(scene,parent,data)
    apply_yifu_roof_fields(scene)
    apply_dorm9_south_plaque113(scene)
    apply_east_field_tree_row(scene,parent,data)
    apply_leiyuan_west_landing(scene)
    apply_lecture_roof_pairs(scene)
    apply_east_gate_north_rock(scene,parent)
    apply_b032_roof_projection(scene,parent,data)
    apply_yaolan_stone_small_sign(scene)
    apply_gym_ne_forecourt(scene)
    apply_teach12_roof_fields(scene)
    apply_east_gate_lawn_overlap(scene,parent)
    apply_b064_east_low_trees(scene,parent,data)
    apply_dorm9_se_lower2025(scene)
    apply_xinshengdai_fossilwood(scene)
    apply_teach3_roof_end_bars(scene)
    apply_east_pair_drying_racks(scene,parent)
    apply_b021_court_core(scene,parent,data)
    apply_dorm14_south_louver_boxes114(scene)
    apply_xinshengdai_east_rock(scene)
    apply_teach2_roof_fields(scene)
    apply_b012_roof_boxes(scene,parent,data)
    apply_testing_west_top_extension(scene,data)
    apply_dorm10_east_planters113(scene)
    apply_senyuan_dili(scene)
    apply_teach4_roof_forms(scene)
    apply_b038_northeast_red(scene,parent,data)
    apply_testing_west_return_runs(scene,data)
    apply_dorm15_east_more081(scene)
    apply_library_east_planters(scene)
    apply_teach14_roof_projections(scene)
    apply_b038_north_rebuild(scene,parent,data)
    apply_teach5_south_lower_2027(scene,data)
    apply_dorm15_north_outer081(scene)
    apply_senyuan_south_curb(scene)
    apply_research_east_northern(scene,parent,data)
    apply_east_small_field_registration(scene,parent,data)
    apply_library_east_paving(scene)
    apply_grandstand_north_front_cages(scene,parent,data)
    apply_dorm10_north_blank114(scene)
    apply_b032_street_two_storeys(scene,parent,data)
    apply_yifu_west_cap_2027(scene,data)
    apply_lecture_east_return(scene)
    apply_dorm15_east_entry_walk083(scene)
    apply_grandstand_center_entry(scene,parent,data)
    apply_conference_roof_fields(scene)
    apply_b007_ne_wing(scene,parent,data)
    apply_teach10_roof_edge_2027(scene,data)
    apply_xinshengdai_geologist(scene)
    apply_dorm10_northwest_apron107(scene)
    apply_conference_south_roof_cover(scene)
    apply_b021_south_roof_fields(scene,parent,data)
    apply_b100_gable_2027(scene,data)
    apply_dorm16_east_hedges2023(scene)
    apply_library_west_paving(scene)
    apply_conference_atrium_grid(scene)
    apply_east_pair_hip_roofs(scene,parent,data)
    apply_b099_roof_tone_2027(scene,data)
    apply_dorm14_se_corner_paving114(scene)
    apply_xinshengdai_west_spur(scene)
    apply_ne_west_roof_gable_2027(scene,data)
    apply_dorm10_northeast_apron114(scene)
    apply_b064_south_middle(scene,parent,data)
    apply_west_north_blue_courts(scene)
    apply_b012_south_court_paving(scene,parent,data)
    apply_dorm9_west_mouth_stone_balls115(scene)
    apply_yaolan_north_branch_widen_2027(scene,data)
    apply_west_north_red_apron(scene)
    apply_dorm10_se_lawn113(scene)
    apply_teach10_west_apron_2027(scene,data)
    apply_library_south_service(scene)
    apply_b021_east_lawn_borders(scene,parent,data)
    apply_dorm9_south_blank113(scene)
    apply_east_basket_east_seats_2027(scene,data)
    apply_teach4_west_return_entry(scene)
    apply_b022_west_eave(scene)
    apply_teach2_parking_edge_2027(scene,data)
    apply_dorm14_inner_march2026(scene)
    apply_b031_hip_roof(scene)
    apply_b030_southwest_lawn(scene)
    apply_teach3_side_entry_relocate_2027(scene,data)
    apply_dorm10_north_stonebelt2025(scene)
    apply_b013_west_roof_blocks(scene)
    apply_teach4_north_road_surface(scene)
    apply_b010_roof_forms(scene)
    apply_dorm14_north_mid096(scene)
    apply_yifu_south_garden_path_2027(scene,data)
    apply_teach13_north_forecourt(scene)
    apply_miaoyuan_rill066_069(scene)
    apply_dorm16_northwest_lawn119(scene)
    apply_teach10_west_rock_display_2027(scene)
    apply_gym_north_link(scene)
    apply_jingyuan_south_paths_2027(scene)
    apply_dorm16_north_stair087(scene)
    apply_museum_east_forecourt(scene)
    apply_b038_height(scene)
    apply_b038_south_registered(scene,data)
    apply_yaoyuan_name_sign_2027(scene)
    apply_dorm16_ne_planters087(scene)
    apply_senyuan_sign_bench(scene)
    apply_senyuan_entry(scene)
    apply_yifu_north_walk_2027(scene,data)
    apply_dorm10_north_pipes2025(scene)
    apply_admin_west_court_link(scene)
    apply_teach11_south_road_edges_2027(scene,data)
    apply_dorm14_ne_apron096(scene)
    apply_qiushi_south_island(scene)
    apply_b098_gable_2027(scene,data)
    apply_teach2_south_forecourt_2027(scene,data)
    apply_yaolan_corner_sidewalk(scene)
    apply_b096_gable_2027(scene,data)
    apply_dorm9_southwest_lawn113(scene)
    apply_teach2_opposite_grove_2027(scene,data)
    apply_teach4_east_walk(scene)
    apply_b066_roof_forms(scene,data,check_old=False)
    apply_b012_chimney_2026(scene,parent,data)
    apply_dorm9_south_walk113(scene)
    apply_teach2_opposite_grove_trees_2027(scene,data)
    apply_teach4_southeast_lawn(scene)
    apply_dorm14_north_vents096(scene)
    apply_teach11_south_entry_walk_2027(scene,data)
    apply_teach3_west_walk(scene)
    apply_b105_roof_fields_2027(scene)
    apply_dorm14_rear_ac2025(scene)
    apply_teach2_parking_north_2027(scene,data)
    apply_b021_north_roof(scene,parent,data)
    apply_dorm10_se_south_foot113(scene)
    apply_teach3_south_lawn(scene)
    apply_yifu_flagstone_branch_2027(scene,data)
    apply_xinshengdai_east_stepping_2027(scene)
    apply_b031_south_canopy(scene)
    apply_dorm16_ne_walk087(scene)
    apply_east_basket_north_seats_2027(scene,data)
    apply_jingyuan_north_entry_2027(scene,data)
    apply_jingyuan_name_sign_2027(scene)
    apply_dorm15_ne_lane082(scene)
    apply_b022_dorm17_connector(scene,data)
    apply_dorm17_nw_turn(scene,data)
    apply_leiyuan_flowerbed_2026(scene)
    apply_b065_b066_lane_shoulders(scene,data)
    apply_grandstand_west_walk(scene)
    apply_leiyuan_blue_pavilion_2023(scene)
    apply_lecture_north_garden(scene,data)
    apply_teach4_north_brick_walk_2027(scene,data)
    apply_dorm10_west_road_stone107(scene)
    apply_teach14_north_stair_recess(scene,data)
    apply_yaolan_midline_2027(scene,data)
    apply_dorm14_northwing_inner_glazing104(scene)
    apply_teach12_west_alley074(scene)
    apply_teach12_north_reveals(scene,data)
    apply_drilling_east_courtyard_2027(scene,data)
    apply_dorm16_east_parking2023(scene)
    apply_b065_south_ribbon(scene,data)
    apply_yifu_east_wall_2027(scene,data)
    apply_b066_east_lane_brick059(scene)
    apply_b023_sw_slot_recess(scene,data)
    apply_dorm10_ne_four_levels114(scene)
    apply_teach10_east_upper_2027(scene)
    apply_west_field_slots_2027(scene,data)
    apply_dorm14_west_undercroft104(scene)
    apply_teach14_north_display_shelters(scene,data)
    apply_teach3_east_upper_2027(scene,data)
    apply_west_field_outer_apron(scene,data)
    apply_admin_inner_fold_reveals(scene,data)
    apply_teach10_south_tip_2027(scene)
    apply_dorm9_east_south_beam2023(scene)
    apply_b032_east_upper_2027(scene)
    apply_leiyuan_west_curved_walk117(scene)
    apply_teach2_nw_upper_2027(scene,data)
    apply_teach14_west_service_door(scene,data)
    apply_gym_north_grass_walk_2027(scene)
    apply_dorm16_ne_glazed_return085(scene)
    apply_b065_north_cladding(scene,data)
    apply_teach4_south_tip_2027(scene,data)
    apply_teach1_south_lawn_2027(scene)
    apply_b022_east_north_eave095(scene)
    apply_teach13_east_parking_apron2027(scene)
    apply_testing_south_upper_2027(scene,data)
    apply_b064_east_lower_reveals(scene,data)
    apply_teach12_east_reveals(scene,data)
    apply_admin_east_apron2027(scene)
    apply_staff_library_platform095(scene,data)
    bpy.ops.wm.save_as_mainfile(filepath=str((a.out/"cugb-campus-integrated.blend").resolve()),
                               compress=True,relative_remap=False)
    for k in a.views:
        scene.camera=views[k]
        # Neutral background for the cut-out overview only. Ground-level
        # views retain physical atmosphere and a blue sky.
        scene.render.film_transparent=k=="overview"
        scene.use_nodes=k=="overview"
        if scene.use_nodes:
            node=scene.node_tree.nodes
            node.clear()
            layer=node.new("CompositorNodeRLayers")
            over=node.new("CompositorNodeAlphaOver")
            over.inputs[1].default_value=(.44,.46,.49,1)
            result=node.new("CompositorNodeComposite")
            scene.node_tree.links.new(layer.outputs["Image"],over.inputs[2])
            scene.node_tree.links.new(over.outputs["Image"],result.inputs["Image"])
        scene.render.resolution_x=a.width;scene.render.resolution_y=round(a.width/1.5)
        scene.cycles.samples=a.samples
        if (k in street_views or k in museum_views or k in RESEARCH_VIEWS or k in DINING_VIEWS
                or k in ADMIN_VIEWS or k in TEACHING_1_VIEWS or k in YIFU_VIEWS
                or k in TEACHING_5_VIEWS or k in DORM_VIEWS or k in CANTEEN_VIEWS):
            # Apply the preview filter only after saving the editable scene.
            street_preview_filter(scene)
            scene.render.image_settings.quality=96
            scene.cycles.use_denoising=False
        elif k in TEACHING13_WEST_VIEWS or k in DORM17_VIEWS or k in DORM18_VIEWS or k in DORM19_VIEWS or k in RESEARCH_GARDEN_VIEWS or k in TEACHING_CORNER_VIEWS or k in TEACHING24_END_VIEWS or k in TEACH2_CORNER_VIEWS or k in SOUTH_DORM_VIEWS or k in HEALTH_VIEWS or k in LECTURE_VIEWS or k in LECTURE_NORTH_VIEWS or k in DONGXU_VIEWS or k in EAST_PAIR_VIEWS or k in EAST1_CORNER_VIEWS or k in B025_VIEWS or k=="teach10-west" or k in STAND_VIEWS or k in WEST_TRACK_VIEWS or k in TEACH12_SIGN_VIEWS or k in EAST1_ROSE_VIEWS or k in MIAOYUAN_VIEWS:
            scene.cycles.use_denoising=False
            scene.render.image_settings.quality=95
        elif k in {"plaza","conference","conference-east"} or k in TEACHING_VIEWS or k in TEACHING_24_VIEWS or k in SIGN_VIEWS:
            scene.cycles.use_denoising=False
        scene.render.filepath=str(a.out/(k+".jpg"))
        bpy.ops.render.render(write_still=True,scene=scene.name)
    print("Integrated:",n,"idealized trees",len(names),"editable interior scenes")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base",type=Path,default=LOD/"conference-east"/"cugb-conference-east.blend")
    p.add_argument("--layers",type=Path,default=LOD/"conference-east"/"scope-layers.json.gz")
    p.add_argument("--interior",type=Path,nargs="+",default=[
        LOD/"panorama"/"gym"/"gym-basketball.blend", LOD/"panorama"/"gym"/"gym-other-rooms.blend",
        *([LOD/"panorama"/"gym"/"gym-annex.blend"] if (LOD/"panorama"/"gym"/"gym-annex.blend").is_file() else [])])
    p.add_argument("--out",type=Path,default=LOD/"campus-finish")
    p.add_argument("--views",nargs="*",choices=["overview","walk","gate","junction","library","sports","plaza","conference","conference-east",*TEACHING_VIEWS,*SIGN_VIEWS,*MUSEUM_VIEWS,*MUSEUM_EAST_VIEWS,*MUSEUM_NORTH_VIEWS,*DINING_VIEWS,*RESEARCH_VIEWS,*TEACHING_24_VIEWS,*TEACHING_1_VIEWS,*YIFU_VIEWS,*TEACHING_5_VIEWS,*DORM_VIEWS,*CANTEEN_VIEWS,*TEACHING13_WEST_VIEWS,*DORM17_VIEWS,*DORM18_VIEWS,*DORM19_VIEWS,*RESEARCH_GARDEN_VIEWS,*TEACHING_CORNER_VIEWS,*TEACHING24_END_VIEWS,*TEACH2_CORNER_VIEWS,*SOUTH_DORM_VIEWS,*HEALTH_VIEWS,*LECTURE_VIEWS,*LECTURE_NORTH_VIEWS,*DONGXU_VIEWS,*EAST_PAIR_VIEWS,*EAST1_CORNER_VIEWS,*B025_VIEWS,"teach10-west",*STAND_VIEWS,*WEST_TRACK_VIEWS,*TEACH12_SIGN_VIEWS,*EAST1_ROSE_VIEWS,*MIAOYUAN_VIEWS,*ADMIN_VIEWS,"street","front","branch","marking"],default=[])
    p.add_argument("--keep-survey-context",action="store_true",help="temporary input for full legacy verification, not the delivered campus scene")
    p.add_argument("--width",type=int,default=1140)
    p.add_argument("--samples",type=int,default=40)
    main(p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []))
