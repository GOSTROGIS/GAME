"""Reimport the published actor GLB, then sample each action in Blender 4.3."""

import bpy
import numpy as np
from pathlib import Path
import sys
from math import isfinite

asset = Path(sys.argv[-1]).resolve()
expected = {
    "bran_lowrush": (131, 39, 87, 28, 181, 103),
    "suvi_brant": (120, 46, 88, 28, 112, 96),
    "dovet_clove": (116, 48, 94, 26, 112, 76),
    "elspie_mull": (124, 61, 113, 34, 139, 103),
    "merek_tin": (132, 54, 97, 28, 114, 91),
    "unna_rend": (114, 46, 100, 30, 116, 84),
    "paul_dornay": (184, 59, 118, 43, 216, 128),
    "yvette_knot": (120, 46, 88, 28, 112, 96),
    "porla_jenk": (116, 48, 94, 26, 112, 76),
    "corin_wyre": (137, 51, 96, 28, 126, 102),
    "brammel_bow": (132, 54, 97, 28, 114, 91),
    "aster_coldbed": (114, 46, 100, 30, 116, 84),
    "bree_aspen": (193, 62, 122, 39, 223, 142),
    "keir_tingle": (120, 46, 88, 28, 112, 96),
    "tris_cleary": (116, 48, 94, 26, 112, 76),
    "odo_thresher": (146, 69, 112, 36, 132, 103),
    "derrick_bale": (132, 54, 97, 28, 114, 91),
    "ferris_noon": (114, 46, 100, 30, 116, 84),
    "ilva_garth": (176, 57, 116, 33, 204, 115),
    "marn_bodkin": (120, 46, 88, 28, 112, 96),
    "ross_farthing": (116, 48, 94, 26, 112, 76),
    "gailen_fitz": (131, 63, 104, 29, 127, 94),
    "coryn_flint": (132, 54, 97, 28, 114, 91),
    "skalt_bolt": (114, 46, 100, 30, 116, 84),
    "junie_hasp": (166, 49, 106, 38, 194, 119),
    "jackel_vint": (120, 46, 88, 28, 112, 96),
    "trema_vail": (116, 48, 94, 26, 112, 76),
    "emmie_hobnail": (129, 57, 106, 30, 124, 98),
    "hester_morrel": (132, 54, 97, 28, 114, 91),
    "burt_flet": (114, 46, 100, 30, 116, 84),
    "elsin_cresset": (191, 65, 137, 46, 246, 142),
    "balin_fluke": (120, 46, 88, 28, 112, 96),
    "dessa_cawl": (116, 48, 94, 26, 112, 76),
    "cormac_muirfin": (135, 61, 102, 31, 127, 96),
    "ruth_sandlace": (132, 54, 97, 28, 114, 91),
    "nim_tremain": (114, 46, 100, 30, 116, 84),
    "enid_cosh": (156, 52, 98, 34, 177, 116),
    "cale_pinner": (120, 46, 88, 28, 112, 96),
    "lys_buckle": (116, 48, 94, 26, 112, 76),
    "cantor_spite": (152, 68, 112, 39, 126, 109),
    "malda_knock": (132, 54, 97, 28, 114, 91),
    "verret_the_slim": (114, 46, 100, 30, 116, 84),
    "harra_twelve": (181, 54, 113, 42, 218, 127),
    "lysanne_chip": (120, 46, 88, 28, 112, 96),
    "ansel_pry": (116, 48, 94, 26, 112, 76),
    "rowan_glass": (139, 61, 104, 32, 130, 96),
    "mateo_spelt": (132, 54, 97, 28, 114, 91),
    "alma_grieve": (114, 46, 100, 30, 116, 84),
    "osa_kemp": (189, 57, 128, 36, 223, 125),
    "merrick_gull": (120, 46, 88, 28, 112, 96),
    "lewin_spall": (116, 48, 94, 26, 112, 76),
    "janna_gooden": (132, 54, 102, 28, 119, 108),
    "tolla_rusk": (132, 54, 97, 28, 114, 91),
    "numa_stile": (114, 46, 100, 30, 116, 84),
    "pella_lusk": (162, 62, 132, 38, 195, 122),
    "yorn_brisk": (120, 46, 88, 28, 112, 96),
    "adra_pinch": (116, 48, 94, 26, 112, 76),
    "odinel_vossik": (144, 60, 120, 36, 144, 116),
    "yevra_glass": (132, 54, 97, 28, 114, 91),
    "asta_splice": (114, 46, 100, 30, 116, 84),
    "taro_glen": (152, 41, 101, 33, 183, 107),
    "tella_pave": (120, 46, 88, 28, 112, 96),
    "githa_sway": (116, 48, 94, 26, 112, 76),
    "wilma_gale": (126, 64, 98, 34, 117, 109),
    "ewan_prell": (132, 54, 97, 28, 114, 91),
    "cissy_creel": (114, 46, 100, 30, 116, 84),
    "ulan_wroth": (174, 48, 122, 38, 209, 117),
    "innis_dove": (120, 46, 88, 28, 112, 96),
    "tammie_bolt": (116, 48, 94, 26, 112, 76),
    "kilda_merren": (139, 57, 108, 27, 136, 98),
    "sivert_coil": (132, 54, 97, 28, 114, 91),
    "ida_swanne": (114, 46, 100, 30, 116, 84),
    "horace_gild": (181, 54, 113, 42, 218, 127),
    "davy_ettle": (120, 46, 88, 28, 112, 96),
    "elske_fray": (116, 48, 94, 26, 112, 76),
    "vassu_pearl": (148, 68, 114, 37, 127, 104),
    "aurelian_ness": (132, 54, 97, 28, 114, 91),
    "vesta_shore": (114, 46, 100, 30, 116, 84),
    "tallis_grebe": (177, 46, 126, 37, 221, 119),
    "rinna_cowl": (120, 46, 88, 28, 112, 96),
    "theron_clout": (116, 48, 94, 26, 112, 76),
    "hilde_briar": (119, 53, 96, 28, 111, 91),
    "jora_linnet": (132, 54, 97, 28, 114, 91),
    "marda_fennel": (114, 46, 100, 30, 116, 84),
    "jannic_bore": (187, 60, 152, 44, 197, 131),
    "gannet_olvey": (120, 46, 88, 28, 112, 96),
    "pippa_valeglass": (116, 48, 94, 26, 112, 76),
    "bera_driftwick": (141, 57, 107, 33, 128, 99),
    "orren_rooke": (132, 54, 97, 28, 114, 91),
    "hira_talc": (114, 46, 100, 30, 116, 84),
    "brig_malvern": (169, 52, 142, 39, 213, 112),
    "talla_skep": (120, 46, 88, 28, 112, 96),
    "hewin_cot": (116, 48, 94, 26, 112, 76),
    "garn_of_the_quench": (131, 61, 116, 37, 135, 103),
    "pith_adder": (132, 54, 97, 28, 114, 91),
    "missus_dread": (114, 46, 100, 30, 116, 84),
    "kessa_dulm": (172, 56, 132, 36, 206, 107),
    "dissy_elder": (120, 46, 88, 28, 112, 96),
    "gill_yander": (116, 48, 94, 26, 112, 76),
    "merrin_dale": (124, 56, 94, 27, 127, 98),
    "orin_wakefield": (132, 54, 97, 28, 114, 91),
    "mott_sumner": (114, 46, 100, 30, 116, 84),
    "gann_orlop": (164, 64, 126, 37, 181, 108),
    "rozel_hook": (120, 46, 88, 28, 112, 96),
    "clem_arbour": (116, 48, 94, 26, 112, 76),
    "loxley_nix": (131, 56, 101, 35, 124, 95),
    "drex_vanta": (132, 54, 97, 28, 114, 91),
    "zella_krait": (114, 46, 100, 30, 116, 84),
    "orvis_cole": (156, 53, 138, 38, 197, 115),
    "olo_bestwick": (120, 46, 88, 28, 112, 96),
    "iva_suttle": (116, 48, 94, 26, 112, 76),
    "wendell_vick": (128, 53, 105, 28, 114, 91),
    "idra_keat": (132, 54, 97, 28, 114, 91),
    "saela_ryne": (114, 46, 100, 30, 116, 84),
    "renna_vale": (168, 48, 124, 33, 181, 106),
    "alwynn_rusk": (120, 46, 88, 28, 112, 96),
    "nel_hartwood": (116, 48, 94, 26, 112, 76),
    "roderick_guile": (133, 56, 98, 33, 128, 97),
    "mort_tagley": (132, 54, 97, 28, 114, 91),
    "prent_lowes": (114, 46, 100, 30, 116, 84),
    "venna_sallow": (178, 52, 144, 37, 203, 111),
    "polly_chimewell": (120, 46, 88, 28, 112, 96),
    "eckel_tyne": (116, 48, 94, 26, 112, 76),
    "sylva_churn": (127, 54, 92, 31, 118, 94),
    "dorn_crofter": (132, 54, 97, 28, 114, 91),
    "tavia_rindle": (114, 46, 100, 30, 116, 84),
    "old_varkel": (161, 49, 128, 39, 187, 109),
    "hobbis_wax": (120, 46, 88, 28, 112, 96),
    "sut_the_underclerk": (116, 48, 94, 26, 112, 76),
    "avice_carrow": (119, 53, 96, 28, 111, 91),
    "fenn_docket": (132, 54, 97, 28, 114, 91),
    "maisy_kepp": (114, 46, 100, 30, 116, 84),
    "brenz_gloam": (186, 47, 154, 35, 216, 107),
    "orxa_null": (120, 46, 88, 28, 112, 96),
    "sable_trine": (116, 48, 94, 26, 112, 76),
    "una_tillot": (141, 54, 107, 31, 117, 93),
    "iskar_fettle": (132, 54, 97, 28, 114, 91),
    "tove_brail": (114, 46, 100, 30, 116, 84),
    "damra_kite": (156, 46, 121, 32, 183, 98),
    "linnet_gowe": (120, 46, 88, 28, 112, 96),
    "kiva_meade": (116, 48, 94, 26, 112, 76),
    "lysa_odd": (127, 52, 93, 29, 109, 92),
    "neris_cade": (132, 54, 97, 28, 114, 91),
    "sidra_weft": (114, 46, 100, 30, 116, 84),
    "petra_doff": (163, 53, 131, 32, 182, 96),
    "pavel_keat": (120, 46, 88, 28, 112, 96),
    "yule_appen": (116, 48, 94, 26, 112, 76),
    "osse_bellam": (118, 53, 98, 27, 123, 92),
    "ronnet_try": (132, 54, 97, 28, 114, 91),
    "petrel_wick": (114, 46, 100, 30, 116, 84),
    "gwen_skerry": (158, 44, 126, 36, 174, 108),
    "selda_ditch": (120, 46, 88, 28, 112, 96),
    "jonquil_berrin": (116, 48, 94, 26, 112, 76),
    "altan_beech": (132, 51, 88, 28, 116, 91),
    "amon_pleat": (132, 54, 97, 28, 114, 91),
    "burnie_vell": (114, 46, 100, 30, 116, 84),
    "bel_crowfoot": (147, 46, 116, 31, 152, 92),
    "len_hodges": (120, 46, 88, 28, 112, 96),
    "pello_march": (116, 48, 94, 26, 112, 76),
    "bolette_venn": (112, 49, 94, 29, 108, 87),
    "orlo_fenwick": (132, 54, 97, 28, 114, 91),
    "matty_wickes": (114, 46, 100, 30, 116, 84),
    "elsa_mink": (131, 42, 109, 33, 172, 92),
    "polly_ven": (120, 46, 88, 28, 112, 96),
    "willow_quay": (116, 48, 94, 26, 112, 76),
    "berm_collet": (118, 51, 86, 26, 101, 89),
    "minda_lap": (132, 54, 97, 28, 114, 91),
    "arthur_pennel": (114, 46, 100, 30, 116, 84),
    "iven_coil": (143, 48, 114, 29, 163, 99),
    "vira_axil": (120, 46, 88, 28, 112, 96),
    "cyr_malvek": (116, 48, 94, 26, 112, 76),
    "marrit_anvil": (125, 48, 94, 28, 104, 84),
    "bardel_pith": (132, 54, 97, 28, 114, 91),
    "linny_ternock": (114, 46, 100, 30, 116, 84),
    "crucible_pear": (120, 46, 88, 28, 112, 96),
    "pollen_skater": (116, 48, 94, 26, 112, 76),
    "clasp_burr": (105, 41, 82, 25, 96, 77),
    "notchbill": (132, 54, 97, 28, 114, 91),
    "spoutback": (114, 46, 100, 30, 116, 84),
    "gutter_shuttle": (120, 46, 88, 28, 112, 96),
    "buoy_corpse": (116, 48, 94, 26, 112, 76),
    "meridian_widow": (136, 62, 98, 31, 122, 97),
    "horizon_kneeler": (132, 54, 97, 28, 114, 91),
    "salt_compass": (114, 46, 100, 30, 116, 84),
    "exhale_rag": (147, 48, 109, 35, 156, 111),
    "wheel_porter": (120, 46, 88, 28, 112, 96),
    "curtain_listener": (116, 48, 94, 26, 112, 76),
    "cracked_acolyte": (119, 54, 94, 29, 111, 85),
    "reflection_finch": (132, 54, 97, 28, 114, 91),
    "splinter_doe": (114, 46, 100, 30, 116, 84),
    "crucible_centurion": (148, 54, 126, 39, 128, 106),
    "draft_taster": (120, 46, 88, 28, 112, 96),
    "charm_mite": (116, 48, 94, 26, 112, 76),
    "command_leech": (107, 44, 88, 27, 94, 76),
    "barrow_listener": (132, 54, 97, 28, 114, 91),
    "flint_pelt": (114, 46, 100, 30, 116, 84),
    "coral_knuckle": (121, 42, 111, 33, 137, 92),
    "bell_without_tower": (120, 46, 88, 28, 112, 96),
    "clapper_squire": (116, 48, 94, 26, 112, 76),
    "ropewalker": (118, 48, 86, 26, 96, 78),
    "reliquary_millipede": (132, 54, 97, 28, 114, 91),
    "borrowed_spine": (114, 46, 100, 30, 116, 84),
    "ribcage_screecher": (132, 38, 103, 29, 124, 88),
    "prior_cord": (120, 46, 88, 28, 112, 96),
    "widow_in_the_glass": (116, 48, 94, 26, 112, 76),
    "antlered_cairn": (129, 56, 104, 36, 118, 91),
    "graveheat_matron": (132, 54, 97, 28, 114, 91),
    "lichen_back": (114, 46, 100, 30, 116, 84),
    "jorem_mortality_bearer": (126, 44, 106, 29, 159, 89),
    "mara_quoin_counter_deed": (120, 46, 88, 28, 112, 96),
    "davren_holt_widower_of_unrecorded_wife": (116, 48, 94, 26, 112, 76),
    "ilar_rook_unhoused_shadow": (121, 49, 92, 33, 112, 97),
    "wound_scribe_keth": (132, 54, 97, 28, 114, 91),
    "mott_vane": (114, 46, 100, 30, 116, 84),
    "lintel_sow": (114, 46, 100, 30, 116, 84),
    "marrow_mouse": (113, 30, 98, 27, 118, 87),
    "counterpoise_frog": (120, 46, 88, 28, 112, 96),
    "graft_fox": (116, 48, 94, 26, 112, 76),
    "capstan_octopus": (118, 61, 104, 31, 116, 91),
    "plummet_ray": (132, 54, 97, 28, 114, 91),
    "keelseed": (114, 46, 100, 30, 116, 84),
    "warp_shrew": (99, 26, 87, 24, 109, 84),
    "halo_mole": (120, 46, 88, 28, 112, 96),
    "gloam_cricket": (116, 48, 94, 26, 112, 76),
    "candlewake_crane": (126, 52, 96, 32, 117, 91),
    "escapement_nautilus": (132, 54, 97, 28, 114, 91),
    "pew_auger": (114, 46, 100, 30, 116, 84),
    "vitrifier": (128, 42, 117, 34, 129, 106),
    "quench_dancer": (120, 46, 88, 28, 112, 96),
    "chimney_ram": (116, 48, 94, 26, 112, 76),
    "mortar_lung": (114, 54, 96, 32, 106, 92),
    "ladle_bough": (132, 54, 97, 28, 114, 91),
    "vowel_eel": (114, 46, 100, 30, 116, 84),
    "anther_barge": (139, 48, 112, 33, 129, 103),
    "weir_mother": (120, 46, 88, 28, 112, 96),
    "castfin": (116, 48, 94, 26, 112, 76),
    "bootlace_leveret": (96, 38, 82, 29, 98, 79),
    "folio_heron": (132, 54, 97, 28, 114, 91),
    "lanternhind": (114, 46, 100, 30, 116, 84),
    "hinge_widow": (137, 38, 106, 31, 138, 109),
    "hawser_hand": (120, 46, 88, 28, 112, 96),
    "orchard_below": (116, 48, 94, 26, 112, 76),
    "communion_walker": (134, 62, 98, 33, 127, 96),
    "nerve_gardener": (132, 54, 97, 28, 114, 91),
    "grave_cap": (114, 46, 100, 30, 116, 84),
    "eastmost_penitent": (146, 48, 112, 38, 127, 119),
    "lung_tax_office": (120, 46, 88, 28, 112, 96),
    "ninth_breath_collector": (116, 48, 94, 26, 112, 76),
    "hollow_smelter": (122, 48, 92, 32, 114, 88),
    "sleeve_crawler": (132, 54, 97, 28, 114, 91),
    "destination_erased": (114, 46, 100, 30, 116, 84),
    "empty_caravan": (154, 52, 128, 43, 143, 122),
    "river_remembers_backward": (120, 46, 88, 28, 112, 96),
    "puddle_face": (116, 48, 94, 26, 112, 76),
    "master_cubit": (116, 56, 106, 37, 115, 93),
    "folded_registrar": (114, 46, 100, 30, 116, 84),
    "drawerling": (132, 54, 97, 28, 114, 91),
    "house_that_cares": (162, 56, 144, 39, 141, 117),
    "matron_empty_beds": (114, 46, 100, 30, 116, 84),
    "wax_nurse": (116, 48, 94, 26, 112, 76),
    "sheet_orderly": (102, 48, 94, 31, 98, 83),
    "keel_crawler": (120, 46, 88, 28, 112, 96),
    "compass_slug": (132, 54, 97, 28, 114, 91),
    "needle_pilgrim": (116, 48, 94, 26, 112, 76),
    "vesper_engine": (152, 54, 138, 41, 149, 113),
    "echo_sutler": (114, 46, 100, 30, 116, 84),
    "rope_larva": (132, 54, 97, 28, 114, 91),
    "pelvis_paladin": (128, 58, 96, 36, 112, 92),
    "marrow_factor": (120, 46, 88, 28, 112, 96),
    "tooth_rook": (132, 54, 97, 28, 114, 91),
    "interval_thief": (120, 46, 88, 28, 112, 96),
    "breathless_note": (132, 44, 114, 28, 117, 104),
    "pause_inquisitor": (114, 46, 100, 30, 116, 84),
    "mute_porter": (116, 48, 94, 26, 112, 76),
    "clinker_page": (116, 42, 96, 32, 102, 91),
    "furnace_louse": (132, 54, 97, 28, 114, 91),
    "knot_leg_magus": (120, 46, 88, 28, 112, 96),
    "wicker_child": (119, 36, 116, 32, 127, 98),
    "tide_sacristan": (116, 48, 94, 26, 112, 76),
    "trench_waif": (108, 42, 88, 34, 112, 94),
    "smoke_notary": (114, 46, 100, 30, 116, 84),
    "wicket_eater": (131, 42, 97, 34, 128, 103),
    "admiral_of_the_inland_tide": (120, 46, 88, 28, 112, 96),
    "dusk_toll_collector": (116, 48, 94, 32, 112, 97),
    "memory_carillonneur": (114, 46, 100, 30, 116, 84),
    "verdigris_ringer": (116, 48, 94, 26, 112, 76),
    "finger_mice": (132, 54, 97, 28, 114, 91),
    "cantor_oss": (120, 46, 88, 28, 112, 96),
    "stone_soprano": (126, 48, 94, 32, 122, 96),
    "resonance_beadle": (116, 48, 94, 26, 112, 76),
    "wall_canticle": (144, 52, 117, 36, 122, 104),
    "urn_whisper": (132, 54, 97, 28, 114, 91),
    "vow_sweeper": (114, 46, 100, 30, 116, 84),
    "glasswood_hart": (132, 54, 97, 28, 114, 91),
    "shard_tick": (120, 46, 88, 28, 112, 96),
    "kiln_knight_rusk": (132, 54, 126, 34, 126, 92),
    "quenchless_smith": (116, 48, 94, 26, 112, 76),
    "parish_that_walks": (142, 48, 126, 37, 147, 113),
    "sexton_below": (114, 46, 100, 30, 116, 84),
    "vestry_drifter": (114, 46, 100, 30, 116, 84),
    "mirebound": (120, 46, 88, 28, 112, 96),
    "cairn_hound": (132, 54, 97, 28, 114, 91),
    "tagless_stalker": (126, 48, 96, 26, 118, 88),
    "cinder_mourner": (116, 48, 94, 26, 112, 76),
    "ledger_crawler": (127, 36, 84, 26, 109, 83),
    "orris_pale": (114, 46, 100, 30, 116, 84),
    "garran_low": (120, 46, 88, 28, 112, 96),
    "ilse_crow": (112, 42, 84, 26, 102, 78),
    "elo_veer": (116, 48, 94, 26, 112, 76),
    "rin_waymark": (132, 54, 97, 28, 114, 91),
    "brin_oss_return_water_carrier": (114, 46, 100, 30, 116, 84),
    "mora_quay_dry_berth_steward": (120, 46, 88, 28, 112, 96),
    "iress_pike_thaw_witness": (114, 44, 92, 28, 108, 84),
    "pel_reed_safe_cell_keeper": (116, 48, 94, 26, 112, 76),
    "orra_dell_night_invitations": (132, 54, 97, 28, 114, 91),
    "senn_avir_residue_orderly": (114, 46, 100, 30, 116, 84),
    "vara_oss_stiller_last_returns": (118, 46, 94, 30, 112, 86),
    "vela_shale_surveyor_owns_no_ground": (132, 54, 97, 28, 114, 91),
    "nerin_quay_diver_missing_toll": (120, 46, 88, 28, 112, 96),
    "pera_knell_architect_word_before": (116, 48, 94, 26, 112, 76),
    "mera_wold_keeper_borrowed_sight": (125, 44, 108, 33, 126, 96),
    "sorel_vane_pilot_dry_anchors": (114, 46, 100, 30, 116, 84),
    "drom_hesh_boundary_host": (116, 48, 106, 30, 114, 81),
    "leto_fain_custodian_unclaimed_symptoms": (132, 54, 97, 28, 114, 91),
    "latch_vey_counterfactual_lamplighter": (116, 44, 86, 26, 122, 96),
    "elian_brine_mirror_husband": (116, 48, 94, 26, 112, 76),
    "ader_coil_deaf_bellwright": (117, 40, 102, 28, 143, 83),
    "mercy_heron": (128, 58, 96, 32, 130, 94),
    "cradle_spider": (116, 48, 114, 28, 118, 88),
    "chalice_adder": (132, 54, 97, 28, 114, 91),
    "basin_skate": (116, 48, 94, 26, 112, 76),
    "linen_moth": (117, 38, 88, 29, 131, 86),
    "mayor_sile_rusk_chimney_elected": (114, 46, 100, 30, 116, 84),
    "moth_winn_surname_ferryman": (116, 42, 86, 28, 104, 84),
    "dara_kest_heat_mourner": (132, 54, 97, 28, 114, 91),
    "iro_pennant_without_wind": (124, 47, 98, 29, 119, 97),
    "cera_invi_probate_advocate": (116, 48, 94, 26, 112, 76),
    "vekh_tallowmouth_appetite_assessor": (113, 42, 96, 27, 139, 93),
    "nell_orrery_minute_widow": (114, 46, 100, 30, 116, 84),
    "bessa_vein_weather_bailiff": (116, 42, 86, 28, 104, 84),
    "meret_spall_night_engineer": (132, 54, 97, 28, 114, 91),
    "parn_exit_law": (112, 43, 92, 27, 118, 98),
    "tima_vale_twice_born": (116, 48, 94, 26, 112, 76),
    "roen_fitch_dusk_gardener": (104, 48, 94, 31, 136, 91),
    "gannet_triune_veto_clerk": (117, 41, 85, 25, 124, 94),
    "pell_nacreyear_road_witness": (132, 54, 97, 28, 114, 91),
    "bek_tallow_patient_zero_of_policy": (126, 46, 91, 29, 118, 84),
    "roa_nullstreet_seventh_tenant": (114, 46, 100, 30, 116, 84),
    "solenne_marrow_child_of_both_skies": (116, 48, 94, 26, 112, 76),
    "pella_vein_keeper_of_last_failure": (116, 42, 86, 28, 104, 84),
    "fenn_vargo_counter_of_teeth": (116, 42, 86, 28, 104, 84),
    "mira_drel_bearer_of_margin_four": (114, 46, 100, 30, 116, 84),
    "oren_lusk_last_calendarer": (121, 50, 96, 24, 110, 93),
    "nima_sorn_keeper_of_one_shadow": (116, 48, 94, 26, 112, 76),
    "tor_vannic_defector_of_dawn": (132, 54, 97, 28, 114, 91),
    "sister_calve_unlit_hospice": (117, 41, 87, 26, 107, 91),
    "shrine_bison": (126, 56, 102, 36, 128, 98),
    "suture_scorpion": (108, 46, 89, 23, 101, 85),
    "wick_fox": (116, 48, 94, 26, 112, 76),
    "testament_crane": (128, 58, 96, 32, 130, 94),
    "processional_ram": (138, 44, 102, 34, 123, 96),
    "votive_hound": (132, 54, 97, 28, 114, 91),
    "vigil_stag": (116, 48, 114, 28, 118, 88),
    "reliquary_beetle": (116, 48, 114, 28, 118, 88),
    "snuffcap": (132, 54, 97, 28, 114, 91),
    "cantor_in_oak": (113, 42, 91, 25, 118, 92),
    "ridgecock": (112, 48, 92, 34, 116, 88),
    "rain_gable": (116, 48, 94, 26, 112, 76),
    "tallow_kid": (132, 32, 86, 27, 103, 83),
    "recess_hound": (132, 54, 97, 28, 114, 91),
    "knotjaw": (119, 44, 94, 28, 106, 87),
    "satchel_jack": (116, 48, 94, 26, 112, 76),
    "pikeflower": (108, 54, 92, 32, 114, 86),
    "yardling": (116, 48, 114, 28, 118, 88),
    "sleet_tusker": (124, 36, 97, 31, 112, 79),
    "shuttleback": (132, 54, 97, 28, 114, 91),
    "silhouette_press": (123, 52, 97, 28, 115, 93),
    "gantry_elk": (116, 48, 114, 28, 118, 88),
    "fleet_one_shadow": (134, 62, 104, 38, 126, 94),
    "captain_under_keel": (116, 48, 94, 26, 112, 76),
    "quarantine_bosun": (111, 58, 96, 28, 107, 83),
    "signal_mate": (132, 54, 97, 28, 114, 91),
    "destination_without_land": (122, 56, 108, 34, 128, 98),
    "direction_eater": (109, 38, 88, 26, 99, 89),
    "keeper_beneath_grate": (124, 52, 98, 33, 108, 92),
    "culvert_bishop": (116, 48, 94, 26, 112, 76),
    "upstream_widow": (116, 48, 114, 28, 118, 88),
    "warehouse_one_body": (144, 64, 112, 42, 132, 106),
    "gutter_double": (116, 48, 94, 26, 112, 76),
    "root_fingerling": (121, 53, 89, 27, 111, 91),
    "pallid_sexton": (132, 54, 97, 28, 114, 91),
    "plumb_line_butcher": (116, 48, 100, 28, 118, 88),
    "tally_corpse": (125, 68, 109, 32, 117, 91),
    "nave_resonator": (118, 50, 100, 32, 118, 94),
    "voice_assessor": (118, 42, 96, 29, 107, 92),
    "last_outrider": (116, 48, 94, 26, 112, 76),
    "route_surgeon": (132, 54, 97, 28, 114, 91),
    "wax_driver": (132, 44, 91, 31, 119, 92),
    "night_physician": (116, 48, 100, 28, 118, 88),
    "urn_moth": (106, 38, 100, 26, 112, 80),
    "comma_blade": (111, 41, 83, 23, 106, 84),
    "dust_novice": (116, 48, 100, 28, 118, 88),
    "fog_loaner": (132, 54, 97, 28, 114, 91),
    "receipt_soldier": (116, 48, 94, 26, 112, 76),
    "redaction_warden": (118, 42, 96, 31, 105, 99),
    "coral_reeve": (118, 52, 116, 34, 124, 96),
    "reefwife_karra": (112, 52, 100, 30, 118, 88),
    "undertow_harpooner": (116, 48, 94, 26, 112, 76),
    "lantern_gilled_raider": (96, 34, 78, 25, 97, 81),
    "moonless_netling": (132, 54, 97, 28, 114, 91),
    "latitude_abductor": (129, 48, 103, 36, 118, 112),
    "saint_of_closed_mirrors": (126, 68, 100, 32, 124, 96),
    "eastward_witness": (116, 48, 100, 28, 118, 88),
    "caravan_of_one": (132, 54, 97, 28, 114, 91),
    "brine_oracle": (142, 43, 107, 33, 121, 106),
    "sealed_mirror_bearer": (104, 38, 84, 26, 94, 85),
    "salt_veil_strider": (116, 48, 94, 26, 112, 76),
    "the_borrowed_saint": (118, 54, 100, 32, 120, 96),
    "crypt_assembler": (118, 52, 116, 34, 124, 96),
    "choirmaster_without_lungs": (132, 54, 97, 28, 114, 91),
    "inkless_lector": (109, 44, 92, 27, 109, 88),
    "exact_word_adept": (132, 46, 93, 31, 116, 94),
    "hush_monk": (116, 48, 94, 26, 112, 76),
    "slag_foreman": (128, 58, 100, 32, 122, 94),
    "furnace_shield_guard": (118, 52, 116, 34, 124, 96),
    "chain_stoker": (132, 54, 97, 28, 114, 91),
    "pale_salt_diviner": (124, 50, 98, 29, 110, 91),
    "bog_charm_tender": (116, 48, 94, 26, 112, 76),
    "reed_witch": (116, 44, 96, 32, 119, 93),
    "marshal_vesk_unreported": (114, 46, 100, 30, 116, 84),
    "captain_ninth_blank": (112, 48, 94, 28, 104, 86),
    "sealed_sapper": (132, 54, 97, 28, 114, 91),
    "bannerless_scout": (121, 39, 82, 27, 104, 89),
    "wax_seal_archer": (122, 46, 104, 32, 112, 94),
    "pyre_bailiff": (116, 48, 94, 26, 112, 76),
    "sethra_flux": (132, 54, 97, 28, 114, 91),
    "vexen_orris": (126, 44, 92, 30, 122, 94),
    "hesk_runnel": (116, 48, 94, 26, 112, 76),
    "avice_quoin": (114, 44, 94, 27, 109, 83),
    "sister_sile": (114, 46, 100, 30, 116, 84),
    "ansa_fan": (114, 46, 100, 30, 116, 84),
    "orel_thorn": (132, 54, 97, 28, 114, 91),
    "linn_spoke": (128, 48, 92, 32, 120, 92),
    "cyr_dial": (124, 48, 108, 28, 122, 82),
    "pella_salt": (114, 44, 94, 27, 109, 83),
    "aurel_seam": (119, 52, 95, 26, 123, 87),
    "edda_key": (124, 44, 88, 28, 108, 86),
    "dane_crook": (134, 48, 104, 26, 118, 78),
    "iria_lens": (114, 44, 94, 27, 109, 83),
    "tomas_vane": (114, 46, 100, 30, 116, 84),
    "cera_loom": (124, 51, 93, 23, 115, 83),
    "mother_tallow": (132, 46, 96, 30, 114, 90),
    "elian_toll": (126, 48, 102, 28, 116, 84),
    "ada_quill": (114, 44, 94, 27, 109, 83),
    "orrin_wake": (143, 52, 109, 27, 129, 95),
    "tesk_marrow_ebb_counter": (116, 42, 86, 28, 104, 84),
    "tava_orr_weight_clerk": (128, 48, 98, 28, 114, 78),
    "kell_argo_steward_shared_exhale": (114, 44, 94, 27, 109, 83),
    "lida_parry": (137, 46, 97, 25, 123, 87),
    "belda_strake": (116, 48, 92, 28, 112, 90),
    "anka_mire": (118, 48, 102, 26, 122, 88),
    "dorcas_wrenlow": (116, 48, 94, 26, 112, 76),
    "istel_hake": (128, 54, 88, 28, 117, 89),
    "calder_vestry": (118, 46, 96, 27, 108, 84),
    "vesta_sill": (126, 44, 88, 26, 108, 86),
    "garth_mora": (112, 44, 92, 24, 98, 82),
    "ursella_finch": (114, 48, 98, 26, 109, 86),
    "luthra_sift": (132, 46, 96, 30, 114, 90),
    "stellan_kay": (114, 46, 100, 30, 116, 84),
    "mirla_seton": (118, 46, 90, 26, 108, 76),
    "sera_dusk": (112, 40, 84, 24, 102, 78),
    "cail_orren_executor_face_without_body": (121, 50, 91, 26, 116, 86),
    "arden_pike_orchard_sexton": (124, 48, 98, 29, 119, 96),
    "tesse_amble_shadow_midwife": (124, 44, 92, 28, 112, 88),
    "subcanon_liora_seventh_apology": (122, 48, 96, 28, 112, 80),
    "della_quorum_unseated_cost": (104, 44, 92, 31, 102, 83),
    "orra_rain_in_ribs": (104, 46, 96, 23, 110, 83),
    "eri_cinderglass_descendant_in_dispute": (108, 46, 92, 26, 92, 79),
    "ilyen_doorborn_outer_age": (114, 40, 78, 24, 106, 74),
    "sava_quiet_thirteenth_auditor": (108, 46, 90, 26, 100, 78),
    "king_ash_without_country": (112, 48, 106, 34, 118, 88),
    "nyx_vey": (96, 40, 82, 28, 92, 76),
    "dravik_soot": (122, 52, 106, 29, 102, 92),
    "prince_thirteen_throats": (120, 56, 104, 29, 108, 94),
    "pellin_tin": (118, 48, 90, 26, 102, 84),
    "ruun_mallow": (122, 42, 88, 26, 112, 86),
    "elva_lehr": (108, 46, 90, 26, 100, 78),
    "osric_pair": (117, 48, 88, 25, 106, 86),
    "tavi_spool": (96, 40, 82, 28, 92, 76),
    "ren_venn": (114, 44, 86, 24, 100, 82),
    "bram_kettle": (112, 48, 82, 23, 102, 79),
    "sella_fen": (116, 48, 88, 24, 102, 76),
    "iven_slack": (116, 46, 76, 21, 98, 79),
    "edris_fold": (114, 44, 80, 24, 104, 84),
    "maw_behind_mercy": (128, 54, 98, 27, 112, 84),
    "warm_cairn_ram": (106, 38, 88, 24, 91, 68),
    "ironroot_auroch": (120, 36, 90, 26, 104, 74),
    "sapmirror_lynx": (118, 34, 76, 24, 104, 80),
    "kessa_pale_absence_clerk": (112, 46, 78, 23, 98, 80),
    "prism_larva": (96, 42, 84, 24, 84, 72),
    "rime_ferret": (102, 30, 72, 19, 83, 54),
    "stonejaw_vixen": (114, 38, 78, 22, 92, 76),
    "hymn_eel": (116, 44, 84, 24, 96, 78),
    "heel_crab": (112, 44, 88, 24, 86, 68),
    "enoch_last_lamplighter": (114, 44, 80, 24, 104, 84),
    "liria_whelp": (107, 44, 80, 21, 97, 76),
    "harlowe_nitt": (116, 46, 80, 24, 96, 82),
    "bessie_surl": (118, 48, 82, 25, 102, 84),
    "ulla_spadeley": (112, 44, 74, 24, 90, 78),
    "dolly_warmwell": (114, 48, 82, 23, 106, 78),
    "reva_sinter": (118, 48, 86, 26, 96, 74),
    "sime_brockden": (112, 44, 76, 22, 88, 80),
    "merrit_knoxall": (120, 42, 82, 22, 94, 76),
    "gorse_waylan": (114, 46, 74, 24, 90, 78),
    "brackish_mimic": (118, 44, 88, 24, 96, 74),
    "ash_tenant": (114, 46, 84, 24, 92, 72),
    "iri_north": (118, 44, 86, 24, 102, 78),
    "netta_aster": (113, 44, 92, 26, 106, 79),
    "censer_bat": (116, 44, 94, 26, 92, 78),
    "cairn_maggot": (108, 40, 86, 24, 88, 70),
    "brant_glasswick": (108, 40, 74, 24, 90, 78),
    "kaia_whet": (127, 56, 96, 28, 111, 86),
    "etty_glasswick": (114, 42, 82, 22, 94, 73),
    "perris_hake": (124, 46, 94, 24, 93, 83),
    "marn_upland": (132, 46, 88, 26, 104, 84),
    "kora_path": (108, 38, 76, 22, 92, 72),
    "isca_peat": (116, 48, 89, 24, 101, 84),
    "hobb_yarroway": (108, 40, 86, 24, 94, 74),
    "sarette_plash": (107, 51, 93, 26, 104, 81),
    "noll_ducket": (97, 44, 90, 24, 99, 73),
    "arda_ducket": (102, 54, 87, 25, 101, 79),
    "griff_thatcham": (108, 36, 82, 24, 87, 71),
    "alma_fenning": (107, 51, 93, 26, 104, 81),
    "joric_loam": (112, 38, 92, 23, 95, 78),
    "batty_latchford": (108, 53, 94, 24, 109, 83),
    "winna_chett": (110, 40, 88, 24, 93, 79),
    "aven_tongueless": (113, 38, 76, 22, 86, 72),
    "brother_iven": (121, 46, 88, 26, 104, 81),
    "nelle_latchford": (113, 56, 92, 26, 101, 78),
    "ferran_wheal": (106, 36, 84, 26, 90, 77),
    "esh_of_the_last_amen": (103, 52, 86, 23, 105, 82),
    "vellum_wolf": (104, 38, 90, 26, 85, 75),
    "seln_clause": (101, 40, 78, 23, 92, 74),
    "moira_quiet": (117, 42, 84, 25, 102, 81),
    "zaroth_the_gardener": (112, 57, 96, 27, 107, 79),
    "briar_ibex": (108, 40, 88, 26, 82, 73),
    "gatewarden_nhal": (128, 47, 94, 27, 109, 85),
    "dain_coal": (115, 41, 80, 24, 91, 75),
    "kethran": (109, 55, 91, 25, 102, 80),
    "rut_hyena": (96, 28, 108, 26, 79, 68),
    "mera_bolt": (96, 36, 68, 21, 78, 63),
    "tarn_widow": (122, 42, 90, 26, 93, 81),
    "the_lord_of_the_minute": (111, 60, 98, 24, 103, 78),
    "noon_shrike": (100, 32, 80, 24, 90, 74),
    "sava_quench": (102, 43, 84, 25, 96, 79),
    "orik_senn": (109, 40, 72, 24, 86, 72),
    "mardek_twice_paid": (114, 54, 96, 26, 101, 79),
    "brine_camel": (110, 40, 90, 26, 88, 74),
    "roan_drel": (114, 46, 88, 27, 96, 78),
    "tess_fen": (95, 38, 76, 22, 88, 66),
    "vesca_shortcloth": (108, 58, 99, 26, 103, 79),
    "pall_mole": (96, 38, 84, 24, 78, 68),
    "the_lodger_in_brass": (104, 50, 92, 24, 102, 76),
    "jamb_lizard": (99, 32, 76, 19, 81, 69),
    "iva_pell": (121, 48, 90, 28, 97, 81),
    "cal_harrow": (104, 42, 72, 23, 84, 71),
    "orrabas": (98, 56, 95, 25, 106, 81),
    "snow_bellwether": (108, 42, 92, 26, 90, 81),
    "nima_reed": (91, 34, 66, 21, 79, 60),
    "ysra_pell": (106, 40, 78, 24, 84, 70),
    "dol_veyra": (112, 44, 92, 22, 96, 80),
    "gallows_peacock": (120, 38, 90, 24, 100, 76),
    "neris_thorn": (110, 44, 82, 26, 88, 78),
    "kett_sable": (102, 36, 74, 22, 85, 66),
    "avar_smoke": (112, 52, 89, 23, 102, 74),
    "flue_lynx": (100, 32, 84, 22, 96, 74),
    "fenn_joryn": (112, 46, 78, 26, 88, 76),
    "thorn_poacher": (98, 34, 80, 20, 89, 64),
    "heth_ninefingers": (116, 48, 84, 22, 93, 72),
    "seam_eel": (88, 38, 78, 22, 94, 66),
    "pearl_nautilus": (102, 44, 88, 24, 96, 80),
    "pearl_lamprey": (98, 38, 63, 17, 82, 58),
    "cinder_mason": (106, 42, 72, 24, 90, 74),
    "grave_tithe_runner": (84, 32, 66, 19, 80, 61),
    "mire_physicker": (108, 44, 78, 24, 86, 72),
    "gloamfarer": (95, 36, 76, 20, 86, 62),
    "bera_claymother": (114, 46, 84, 26, 94, 76),
    "avren_doss": (96, 38, 78, 22, 88, 63),
    "grandmother_grell": (117, 52, 86, 23, 101, 74),
    "tithe_sow": (92, 28, 80, 24, 96, 76),
    "pall_courser": (108, 32, 90, 23, 96, 82),
    "pail_newt": (102, 42, 69, 18, 77, 57),
    "olan_vey": (106, 50, 82, 26, 92, 74),
    "bram_caul": (92, 36, 74, 21, 86, 62),
    "gorath_of_the_glove": (109, 46, 93, 22, 88, 74),
    "knell_crab": (90, 32, 86, 21, 88, 69),
    "oris_clegg": (90, 34, 76, 19, 84, 64),
    "dilla_crimp": (108, 40, 76, 22, 88, 68),
    "pace_ox": (116, 48, 96, 25, 104, 76),
    "oathstone_boar": (94, 32, 84, 22, 84, 64),
    "alda_rime": (98, 38, 72, 22, 88, 68),
    "edda_quill": (116, 46, 80, 26, 86, 74),
    "sister_orra": (112, 50, 98, 22, 94, 76),
    "choir_cicada": (108, 40, 86, 22, 90, 66),
    "maela_voss": (94, 36, 68, 20, 96, 62),
    "dessa_mirel": (112, 42, 76, 24, 86, 72),
    "font_bearer": (106, 42, 82, 20, 84, 63),
    "drowned_nave": (116, 52, 94, 24, 96, 76),
    "sahr_the_red": (96, 48, 88, 24, 90, 74),
    "rasp_snail": (112, 44, 84, 26, 88, 62),
    "nerin_veil": (104, 48, 82, 24, 108, 78),
    "saint_vespera_second_shadow": (114, 48, 86, 24, 92, 76),
    "arch_lumen_seraphel_orr": (116, 42, 86, 22, 104, 74),
    "torren_vale": (104, 32, 76, 22, 74, 58),
    "mara_wick": (112, 54, 88, 26, 96, 82),
    "iolan_reed": (118, 44, 84, 23, 99, 82),
    "nabroth": (128, 46, 92, 24, 108, 76),
    "ferry_pike": (104, 36, 88, 21, 76, 58),
    "hobb_marr_shade_driver": (116, 40, 70, 22, 94, 78),
    "minn_ash_public_route_witness": (104, 40, 76, 22, 78, 68),
    "bel_surn": (96, 40, 84, 22, 88, 68),
    "dripping_marten": (96, 28, 62, 18, 72, 56),
    "pritch_glass": (104, 32, 76, 22, 74, 58),
    "vellin_the_unwritten": (112, 38, 72, 22, 96, 64),
    "oathless_scion": (114, 38, 66, 20, 92, 74),
    "starved_seer": (108, 40, 78, 24, 82, 70),
    "abbot_of_exact_words": (90, 36, 88, 22, 80, 60),
    "vessa_spurway": (112, 44, 84, 24, 90, 78),
    "halon_breck": (92, 30, 50, 17, 76, 62),
    "grainshell": (108, 42, 66, 20, 80, 68),
    "drowned_deacon": (108, 44, 92, 24, 86, 68),
    "falsewater_camel": (116, 48, 90, 24, 92, 78),
    "gilt_lamprey": (96, 42, 82, 22, 76, 64),
    "hush_ape": (132, 44, 102, 24, 110, 80),
    "the_long_father": (136, 52, 92, 23, 108, 86),
    "veksa_nine_masks": (112, 46, 84, 22, 92, 78),
    "writ_stag": (110, 44, 88, 24, 86, 76),
    "shade_kite": (96, 34, 90, 23, 78, 62),
    "mother_of_reeds": (116, 44, 86, 22, 88, 74),
    "paten_tortoise": (108, 44, 92, 22, 82, 66),
    "vellum_tortoise": (124, 60, 81, 28, 104, 74),
    "mother_ossua": (124, 44, 82, 20, 98, 78),
    "mist_hare": (96, 28, 82, 18, 70, 56),
    "winding_hare": (96, 36, 65, 21, 89, 62),
    "sump_ox": (108, 40, 84, 24, 82, 70),
    "tick_wren": (84, 28, 51, 18, 77, 54),
    "vathriel": (128, 48, 88, 21, 104, 84),
    "plaster_finch": (92, 30, 84, 18, 66, 56),
    "kiln_thrall": (102, 42, 78, 22, 80, 70),
    "hearthworm": (108, 40, 84, 20, 82, 68),
    "maud_trefoil": (96, 32, 82, 20, 72, 60),
    "mirror_beetle": (96, 30, 76, 20, 72, 54),
    "lacquer_centipede": (96, 36, 68, 22, 80, 62),
    "romi_hay": (102, 38, 64, 19, 78, 58),
    "galen_sedge": (144, 42, 69, 20, 117, 66),
    "yetta_crowl": (108, 38, 64, 20, 80, 62),
    "soren_rooke": (115, 40, 73, 22, 93, 64),
    "cartshade_harrier": (94, 40, 82, 18, 84, 58),
    "saddleburr_clinger": (86, 24, 56, 16, 58, 48),
    "gravel_fan_moth": (88, 32, 74, 17, 76, 54),
    "wayside_shoveller": (92, 30, 66, 18, 70, 54),
    "dilan_mire": (108, 42, 70, 22, 82, 62),
    "mera_glade": (132, 46, 78, 21, 101, 70),
    "tollin_fern": (106, 34, 58, 19, 74, 60),
    "milepost_mimic": (108, 38, 74, 20, 72, 64),
    "thistle_charger": (104, 28, 78, 20, 80, 58),
    "road_ribbon_serpent": (102, 40, 72, 19, 80, 60),
    "borin_dace": (129, 42, 76, 21, 98, 67),
    "clara_tuff": (102, 36, 54, 18, 76, 58),
    "asha_burr": (92, 36, 56, 18, 76, 56),
    "rut_antler": (118, 38, 76, 21, 90, 66),
    "wheelcap_weevil": (94, 28, 72, 20, 68, 58),
    "axle_crook": (96, 30, 80, 20, 76, 56),
    "rolm_thaw": (119, 48, 84, 24, 103, 65),
    "lissi_dell": (96, 34, 60, 18, 72, 54),
    "evan_truss": (98, 34, 56, 18, 74, 54),
    "neve_wren": (120, 36, 66, 19, 93, 72),
    "slate_vein_skitter": (90, 32, 72, 18, 70, 50),
    "understep_flitter": (80, 24, 58, 16, 62, 50),
    "brick_dust_borer": (116, 36, 78, 20, 86, 64),
    "floodchain_haunt": (102, 38, 76, 20, 74, 60),
    "mildew_lantern": (112, 48, 92, 22, 84, 62),
    "juna_hem": (106, 38, 68, 19, 80, 60),
    "fira_clove": (137, 48, 80, 21, 105, 72),
    "otto_lint": (112, 42, 66, 20, 82, 62),
    "sump_jaw": (94, 32, 70, 19, 72, 54),
    "threadbare_mouser": (104, 34, 72, 19, 80, 60),
    "elior_thimble": (104, 36, 52, 17, 74, 55),
    "damar_root": (98, 40, 64, 20, 78, 58),
    "pia_loam": (124, 46, 74, 22, 96, 68),
    "grate_shadow": (92, 30, 68, 18, 70, 54),
    "copper_pipe_crawler": (96, 30, 66, 18, 68, 56),
    "mortar_slug": (104, 46, 86, 24, 82, 58),
    "foghorn_wailer": (120, 44, 84, 22, 88, 68),
    "bell_warden": (48, 18, 24, 11, 36, 30),
    "iris_jut": (98, 36, 60, 18, 72, 54),
    "viko_plank": (116, 42, 76, 21, 94, 64),
    "enna_hake": (102, 38, 56, 17, 76, 60),
    "solvi_reel": (134, 44, 72, 23, 89, 67),
    "slipway_gull": (94, 38, 76, 18, 74, 54),
    "pulley_widow": (98, 34, 72, 17, 70, 54),
    "hull_rasp": (88, 28, 60, 18, 64, 50),
    "gerrit_pool": (108, 36, 62, 19, 74, 57),
    "faron_lusk": (110, 38, 70, 20, 84, 62),
    "wenna_slip": (126, 42, 70, 20, 86, 65),
    "chainclaw_lobster": (96, 30, 66, 18, 68, 56),
    "coil_sail_adder": (106, 44, 82, 20, 84, 58),
    "bilge_glutton": (114, 44, 82, 21, 82, 66),
    "sana_blot": (106, 36, 64, 17, 78, 58),
    "ludo_quay": (96, 40, 64, 19, 76, 58),
    "tess_drail": (114, 40, 64, 18, 82, 58),
    "ballast_brawler": (102, 40, 78, 21, 74, 64),
    "docklamp_mosquito": (88, 32, 74, 18, 72, 52),
    "rope_rat_kinglet": (96, 30, 68, 18, 76, 58),
    "aden_gull": (94, 36, 62, 18, 74, 56),
    "marnie_bale": (128, 44, 78, 22, 91, 69),
    "kito_varn": (102, 32, 50, 16, 70, 54),
    "vaila_dray": (108, 40, 60, 19, 76, 64),
    "rip_current_eel": (108, 40, 78, 22, 80, 58),
    "surf_scraper": (100, 38, 82, 20, 78, 54),
    "shingle_snatcher": (94, 32, 64, 18, 66, 54),
    "brineglass_limpet": (110, 50, 86, 22, 82, 62),
    "orrel_lash": (102, 40, 66, 20, 76, 60),
    "hetty_greyfin": (110, 38, 54, 18, 72, 59),
    "faye_lorn": (118, 38, 72, 21, 87, 67),
    "shoreline_auger": (98, 38, 76, 22, 82, 58),
    "paddlejaw_diver": (90, 30, 74, 17, 68, 52),
    "kelp_cloak_crane": (104, 42, 76, 20, 80, 58),
    "brina_shoal": (104, 36, 60, 17, 74, 56),
    "tomis_reef": (96, 38, 64, 18, 76, 56),
    "sae_dune": (123, 42, 74, 19, 83, 61),
    "spur_shell_hound": (92, 32, 66, 20, 74, 60),
    "tide_tassel": (112, 42, 88, 20, 84, 64),
    "keel_cat": (118, 32, 74, 20, 84, 57),
    "pavo_silt": (106, 38, 62, 18, 72, 57),
    "yara_speargrass": (121, 40, 70, 19, 86, 64),
    "dov_hearn": (98, 42, 68, 20, 78, 60),
    "uma_serr": (108, 38, 66, 18, 76, 58),
    "thirst_wicker": (116, 44, 76, 22, 84, 62),
    "gnomon_stalker": (100, 36, 80, 20, 78, 56),
    "salt_lather_jackal": (98, 34, 70, 18, 72, 58),
    "oasis_blister": (92, 32, 78, 18, 76, 54),
    "esme_clast": (110, 40, 66, 19, 80, 56),
    "rik_vial": (114, 42, 68, 20, 81, 63),
    "nara_shale": (104, 36, 62, 19, 78, 56),
    "sunsplit_glider": (110, 38, 66, 18, 76, 62),
    "drywell_skink": (88, 28, 76, 20, 72, 52),
    "rattle_husk": (90, 32, 78, 20, 74, 60),
    "tarin_foss": (100, 34, 58, 17, 72, 54),
    "ola_kern": (103, 34, 62, 20, 77, 55),
    "brami_dove": (104, 36, 60, 18, 74, 58),
    "whitepan_viper": (88, 32, 80, 20, 74, 54),
    "crust_stepper": (100, 36, 78, 20, 76, 60),
    "dune_flask_beetle": (92, 28, 84, 18, 72, 58),
    "ysol_knot": (109, 38, 66, 19, 72, 57),
    "dara_quin": (102, 40, 62, 19, 76, 55),
    "bell_dust_bat": (84, 24, 72, 18, 72, 52),
    "folio_stalker": (104, 32, 70, 18, 68, 58),
    "taney_bell": (100, 38, 64, 18, 70, 56),
    "rem_vell": (108, 32, 64, 18, 76, 59),
    "chantry_threadworm": (102, 40, 78, 22, 80, 60),
    "pew_rail_ram": (90, 28, 78, 22, 72, 56),
    "pal_aster": (116, 40, 60, 18, 79, 61),
    "vellum_spinner": (96, 32, 72, 20, 78, 54),
    "gwena_moss": (116, 37, 58, 21, 84, 63),
    "sel_ard": (96, 36, 60, 18, 72, 54),
    "vault_waxwing": (96, 36, 80, 20, 74, 65),
    "cloister_burrower": (94, 30, 74, 19, 76, 52),
    "runa_folden": (106, 40, 66, 20, 78, 58),
    "dell_oriel": (106, 34, 62, 20, 82, 66),
    "margin_nibbler": (86, 28, 66, 17, 68, 49),
    "ivo_nesset": (108, 38, 70, 20, 92, 55),
    "organ_pipe_viper": (104, 40, 76, 21, 82, 58),
    "chapel_echo": (112, 42, 72, 20, 78, 64),
    "nima_cinder": (104, 36, 56, 18, 74, 54),
    "zera_wicklow": (112, 40, 64, 21, 88, 63),
    "keir_cobb": (126, 38, 50, 22, 86, 61),
    "ash_ladle_golem": (100, 38, 76, 21, 74, 58),
    "crucible_scuttler": (96, 32, 72, 19, 68, 54),
    "hett_sorn": (102, 38, 60, 19, 72, 56),
    "ventwing_rook": (82, 22, 78, 18, 68, 49),
    "cinder_sieve_worm": (108, 44, 86, 22, 84, 64),
    "inder_clay": (110, 36, 54, 19, 74, 54),
    "anis_bask": (98, 36, 72, 22, 84, 58),
    "odo_spur": (98, 38, 62, 18, 70, 56),
    "kilnwhistle_runner": (96, 24, 88, 19, 90, 64),
    "glaze_needle": (78, 28, 58, 17, 62, 48),
    "frit_skimmer": (96, 28, 76, 19, 74, 56),
    "eska_rill": (96, 34, 58, 18, 66, 52),
    "tova_lye": (106, 34, 50, 20, 68, 54),
    "cor_rindle": (104, 38, 68, 19, 78, 54),
    "scoria_mauler": (88, 30, 82, 23, 84, 62),
    "flue_siphon": (84, 28, 68, 20, 72, 54),
    "slag_tapper": (96, 26, 84, 20, 76, 58),
    "sedge_hook_heron": (96, 40, 64, 18, 68, 54),
    "peatback_groundling": (108, 46, 96, 22, 76, 58),
    "drownlight_drifter": (104, 38, 76, 20, 88, 66),
    "blackwater_slink": (88, 30, 66, 19, 64, 52),
    "pol_dew": (100, 38, 60, 19, 70, 54),
    "iona_ness": (92, 36, 64, 18, 68, 54),
    "jori_wale": (96, 34, 58, 18, 74, 50),
    "maud_weir": (108, 44, 64, 21, 78, 62),
    "eelgrass_strangler": (106, 42, 68, 18, 70, 55),
    "mudbell_toad": (96, 32, 74, 18, 72, 54),
    "rush_loom_spider": (96, 28, 68, 18, 70, 56),
    "deni_hush": (94, 34, 62, 18, 76, 52),
    "las_marr": (94, 42, 66, 19, 80, 54),
    "vera_hull": (96, 34, 58, 18, 68, 54),
    "reedjaw_skulker": (104, 34, 62, 18, 68, 49),
    "bog_lantern_fly": (84, 30, 72, 18, 66, 54),
    "mire_bucket_crab": (96, 26, 56, 18, 63, 52),
    "etta_gorse": (88, 36, 56, 18, 69, 50),
    "lev_mote": (100, 40, 62, 20, 78, 56),
    "orsa_glint": (100, 32, 52, 19, 70, 56),
    "armistice_giant": (106, 42, 84, 24, 86, 68),
    "marshlight_midwife": (96, 36, 72, 19, 72, 54),
    "ash_husk": (96, 38, 70, 22, 72, 58),
    "razorwing_moth": (72, 24, 64, 18, 60, 48),
    "the_unentered": (112, 40, 76, 22, 90, 66),
    "teth_varo": (104, 38, 68, 18, 84, 56),
    "jana_vetch": (90, 32, 54, 17, 66, 48),
    "amos_bracken": (92, 30, 52, 16, 74, 50),
    "tilla_dane": (96, 34, 58, 18, 74, 54),
    "kell_oren": (102, 36, 64, 18, 76, 52),
    "coffin_clicker": (90, 24, 84, 18, 60, 48),
    "ditchfold_creeper": (90, 30, 70, 21, 68, 55),
    "standing_stone_walker": (120, 48, 80, 24, 96, 72),
    "iben_rusk": (104, 36, 64, 19, 72, 52),
    "rhea_oat": (90, 34, 46, 20, 72, 54),
    "noll_brace": (108, 32, 60, 18, 78, 54),
    "wreath_sifter": (86, 30, 68, 17, 62, 44),
    "shale_pincer": (86, 28, 58, 17, 62, 48),
    "fence_runner": (78, 22, 52, 16, 62, 48),
    "eris_holt": (96, 34, 56, 18, 72, 50),
    "perrin_lark": (90, 30, 50, 18, 64, 48),
    "siv_harrow": (88, 30, 42, 17, 65, 51),
    "mound_knocker": (84, 24, 72, 16, 64, 46),
    "barrow_breaker": (88, 30, 60, 18, 65, 50),
    "rutted_ripper": (84, 26, 58, 16, 58, 46),
    "cathedral_stag": (108, 32, 56, 19, 70, 56),
    "deacon_halix_bell_of_noon": (96, 34, 64, 20, 72, 56),
    "canoness_vael_kindly_knife": (116, 40, 72, 20, 82, 58),
    "mother_nacre_open_rib": (94, 36, 64, 18, 68, 52),
    "orderless_pikeman": (92, 38, 54, 18, 66, 48),
    "aisle_floater": (100, 36, 64, 18, 72, 56),
    "hesta_moor": (104, 42, 50, 22, 73, 54),
    "davo_keel": (94, 36, 58, 17, 60, 50),
    "fara_winn": (92, 34, 60, 18, 68, 50),
    "irin_baleen": (104, 36, 64, 18, 72, 52),
    "cella_under": (88, 32, 54, 19, 63, 48),
    "sera_tillow": (92, 38, 56, 18, 66, 52),
    "mila_thrum": (90, 30, 60, 17, 64, 46),
    "uma_sallow": (104, 36, 56, 18, 74, 54),
    "jeth_bow": (100, 34, 62, 18, 68, 50),
    "darr_woad": (88, 36, 44, 18, 64, 46),
    "orven_tack": (100, 34, 66, 18, 68, 48),
    "illa_rung": (94, 36, 58, 18, 70, 46),
    "carris_vane": (96, 32, 48, 16, 64, 48),
    "owey_rasp": (92, 32, 56, 18, 64, 46),
    "dorra_clack": (84, 32, 54, 16, 62, 46),
    "nett_ower": (112, 36, 64, 19, 72, 54),
    "ebin_yoke": (96, 38, 46, 20, 68, 54),
    "noam_flint": (92, 34, 48, 19, 64, 48),
    "tinder_prowler": (78, 24, 64, 15, 48, 44),
    "sootpot_brute": (84, 34, 70, 19, 60, 52),
    "harl_tench": (98, 34, 60, 18, 62, 48),
    "cato_cress": (82, 28, 48, 17, 56, 44),
    "leda_pike": (84, 28, 52, 16, 56, 42),
    "pump_leech": (86, 36, 58, 16, 54, 44),
    "bess_arn": (80, 26, 42, 15, 46, 36),
    "mira_croft": (86, 28, 54, 16, 52, 42),
    "fenn_kiver": (72, 24, 40, 14, 48, 38),
    "cinder_snout": (74, 20, 64, 15, 50, 38),
    "bodil_knell": (96, 38, 56, 20, 72, 52),
    "hearth_draft": (84, 32, 52, 16, 48, 40),
    "tallow_flutter": (72, 21, 54, 14, 46, 36),
    "alma_tern": (78, 26, 38, 15, 46, 38),
    "joss_ell": (70, 24, 32, 14, 50, 34),
    "mavis_latch": (88, 32, 44, 17, 60, 42),
    "chimney_kite": (84, 22, 46, 16, 48, 40),
    "rooftile_lurker": (72, 18, 38, 13, 36, 30),
    "una_dorr": (84, 28, 34, 16, 42, 36),
    "halric_penn": (84, 24, 30, 16, 42, 36),
    "shutter_gnawer": (60, 16, 26, 12, 36, 30),
    "cairn_rack": (72, 24, 42, 15, 36, 30),
    "bread_mite_swarm": (72, 18, 30, 14, 36, 30),
}
actor = asset.parent.name if asset.name == "model.glb" else asset.stem.replace("-", "_")
timings = dict(
    zip(["Idle", "Move", "Attack", "Hit", "Victory", "Yield"], expected[actor])
)
if actor == "bell_warden":
    timings["Dodge"] = 6
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24
bpy.ops.import_scene.gltf(filepath=str(asset))
(rig,) = [obj for obj in scene.objects if obj.type == "ARMATURE"]
clips = {a.name.split("_")[0]: a for a in bpy.data.actions}
assert len(bpy.data.actions) == len(timings) and clips.keys() == timings.keys(), clips
# Mute stashed takes to isolate each decoded clip.
for track in rig.animation_data.nla_tracks:
    track.mute = True


grounded = actor in {
    "bran_lowrush",
    "suvi_brant",
    "dovet_clove",
    "elspie_mull",
    "merek_tin",
    "unna_rend",
    "paul_dornay",
    "yvette_knot",
    "porla_jenk",
    "corin_wyre",
    "brammel_bow",
    "aster_coldbed",
    "bree_aspen",
    "keir_tingle",
    "tris_cleary",
    "odo_thresher",
    "derrick_bale",
    "ferris_noon",
    "ilva_garth",
    "marn_bodkin",
    "ross_farthing",
    "gailen_fitz",
    "coryn_flint",
    "skalt_bolt",
    "junie_hasp",
    "jackel_vint",
    "trema_vail",
    "emmie_hobnail",
    "hester_morrel",
    "burt_flet",
    "elsin_cresset",
    "balin_fluke",
    "dessa_cawl",
    "cormac_muirfin",
    "ruth_sandlace",
    "nim_tremain",
    "enid_cosh",
    "cale_pinner",
    "lys_buckle",
    "cantor_spite",
    "malda_knock",
    "verret_the_slim",
    "harra_twelve",
    "lysanne_chip",
    "ansel_pry",
    "rowan_glass",
    "mateo_spelt",
    "alma_grieve",
    "osa_kemp",
    "merrick_gull",
    "lewin_spall",
    "janna_gooden",
    "tolla_rusk",
    "numa_stile",
    "pella_lusk",
    "yorn_brisk",
    "adra_pinch",
    "odinel_vossik",
    "yevra_glass",
    "asta_splice",
    "taro_glen",
    "tella_pave",
    "githa_sway",
    "wilma_gale",
    "ewan_prell",
    "cissy_creel",
    "ulan_wroth",
    "innis_dove",
    "tammie_bolt",
    "kilda_merren",
    "sivert_coil",
    "ida_swanne",
    "horace_gild",
    "davy_ettle",
    "elske_fray",
    "vassu_pearl",
    "aurelian_ness",
    "vesta_shore",
    "tallis_grebe",
    "rinna_cowl",
    "theron_clout",
    "hilde_briar",
    "jora_linnet",
    "marda_fennel",
    "jannic_bore",
    "gannet_olvey",
    "pippa_valeglass",
    "bera_driftwick",
    "orren_rooke",
    "hira_talc",
    "brig_malvern",
    "talla_skep",
    "hewin_cot",
    "garn_of_the_quench",
    "pith_adder",
    "missus_dread",
    "kessa_dulm",
    "dissy_elder",
    "gill_yander",
    "merrin_dale",
    "orin_wakefield",
    "mott_sumner",
    "gann_orlop",
    "rozel_hook",
    "clem_arbour",
    "loxley_nix",
    "drex_vanta",
    "zella_krait",
    "orvis_cole",
    "olo_bestwick",
    "iva_suttle",
    "wendell_vick",
    "idra_keat",
    "saela_ryne",
    "renna_vale",
    "alwynn_rusk",
    "nel_hartwood",
    "roderick_guile",
    "mort_tagley",
    "prent_lowes",
    "venna_sallow",
    "polly_chimewell",
    "eckel_tyne",
    "sylva_churn",
    "dorn_crofter",
    "tavia_rindle",
    "old_varkel",
    "hobbis_wax",
    "sut_the_underclerk",
    "avice_carrow",
    "fenn_docket",
    "maisy_kepp",
    "brenz_gloam",
    "orxa_null",
    "sable_trine",
    "una_tillot",
    "iskar_fettle",
    "tove_brail",
    "damra_kite",
    "linnet_gowe",
    "kiva_meade",
    "lysa_odd",
    "neris_cade",
    "sidra_weft",
    "petra_doff",
    "pavel_keat",
    "yule_appen",
    "osse_bellam",
    "ronnet_try",
    "petrel_wick",
    "gwen_skerry",
    "selda_ditch",
    "jonquil_berrin",
    "altan_beech",
    "amon_pleat",
    "burnie_vell",
    "bel_crowfoot",
    "len_hodges",
    "pello_march",
    "bolette_venn",
    "orlo_fenwick",
    "matty_wickes",
    "elsa_mink",
    "polly_ven",
    "willow_quay",
    "berm_collet",
    "minda_lap",
    "arthur_pennel",
    "iven_coil",
    "vira_axil",
    "cyr_malvek",
    "marrit_anvil",
    "bardel_pith",
    "linny_ternock",
    "crucible_pear",
    "pollen_skater",
    "clasp_burr",
    "notchbill",
    "spoutback",
    "gutter_shuttle",
    "horizon_kneeler",
    "salt_compass",
    "exhale_rag",
    "wheel_porter",
    "curtain_listener",
    "cracked_acolyte",
    "reflection_finch",
    "splinter_doe",
    "crucible_centurion",
    "draft_taster",
    "charm_mite",
    "command_leech",
    "barrow_listener",
    "flint_pelt",
    "coral_knuckle",
    "bell_without_tower",
    "clapper_squire",
    "reliquary_millipede",
    "borrowed_spine",
    "ribcage_screecher",
    "prior_cord",
    "antlered_cairn",
    "graveheat_matron",
    "lichen_back",
    "jorem_mortality_bearer",
    "mara_quoin_counter_deed",
    "davren_holt_widower_of_unrecorded_wife",
    "ilar_rook_unhoused_shadow",
    "wound_scribe_keth",
    "mott_vane",
    "lintel_sow",
    "marrow_mouse",
    "counterpoise_frog",
    "graft_fox",
    "capstan_octopus",
    "plummet_ray",
    "keelseed",
    "warp_shrew",
    "halo_mole",
    "gloam_cricket",
    "candlewake_crane",
    "escapement_nautilus",
    "pew_auger",
    "vitrifier",
    "chimney_ram",
    "mortar_lung",
    "ladle_bough",
    "vowel_eel",
    "anther_barge",
    "weir_mother",
    "castfin",
    "bootlace_leveret",
    "folio_heron",
    "lanternhind",
    "hinge_widow",
    "hawser_hand",
    "communion_walker",
    "nerve_gardener",
    "grave_cap",
    "eastmost_penitent",
    "lung_tax_office",
    "hollow_smelter",
    "sleeve_crawler",
    "destination_erased",
    "empty_caravan",
    "puddle_face",
    "master_cubit",
    "folded_registrar",
    "drawerling",
    "house_that_cares",
    "matron_empty_beds",
    "wax_nurse",
    "sheet_orderly",
    "keel_crawler",
    "compass_slug",
    "vesper_engine",
    "echo_sutler",
    "rope_larva",
    "pelvis_paladin",
    "tooth_rook",
    "breathless_note",
    "pause_inquisitor",
    "mute_porter",
    "clinker_page",
    "furnace_louse",
    "knot_leg_magus",
    "wicker_child",
    "tide_sacristan",
    "trench_waif",
    "smoke_notary",
    "wicket_eater",
    "dusk_toll_collector",
    "memory_carillonneur",
    "verdigris_ringer",
    "finger_mice",
    "wall_canticle",
    "urn_whisper",
    "vow_sweeper",
    "glasswood_hart",
    "shard_tick",
    "kiln_knight_rusk",
    "quenchless_smith",
    "parish_that_walks",
    "sexton_below",
    "vestry_drifter",
    "mirebound",
    "cairn_hound",
    "tagless_stalker",
    "cinder_mourner",
    "ledger_crawler",
    "orris_pale",
    "garran_low",
    "ilse_crow",
    "elo_veer",
    "rin_waymark",
    "brin_oss_return_water_carrier",
    "mora_quay_dry_berth_steward",
    "iress_pike_thaw_witness",
    "pel_reed_safe_cell_keeper",
    "orra_dell_night_invitations",
    "senn_avir_residue_orderly",
    "vara_oss_stiller_last_returns",
    "vela_shale_surveyor_owns_no_ground",
    "nerin_quay_diver_missing_toll",
    "pera_knell_architect_word_before",
    "mera_wold_keeper_borrowed_sight",
    "sorel_vane_pilot_dry_anchors",
    "drom_hesh_boundary_host",
    "leto_fain_custodian_unclaimed_symptoms",
    "latch_vey_counterfactual_lamplighter",
    "elian_brine_mirror_husband",
    "ader_coil_deaf_bellwright",
    "mercy_heron",
    "cradle_spider",
    "chalice_adder",
    "linen_moth",
    "mayor_sile_rusk_chimney_elected",
    "moth_winn_surname_ferryman",
    "dara_kest_heat_mourner",
    "iro_pennant_without_wind",
    "cera_invi_probate_advocate",
    "vekh_tallowmouth_appetite_assessor",
    "nell_orrery_minute_widow",
    "bessa_vein_weather_bailiff",
    "meret_spall_night_engineer",
    "parn_exit_law",
    "tima_vale_twice_born",
    "roen_fitch_dusk_gardener",
    "gannet_triune_veto_clerk",
    "pell_nacreyear_road_witness",
    "bek_tallow_patient_zero_of_policy",
    "roa_nullstreet_seventh_tenant",
    "solenne_marrow_child_of_both_skies",
    "pella_vein_keeper_of_last_failure",
    "fenn_vargo_counter_of_teeth",
    "mira_drel_bearer_of_margin_four",
    "oren_lusk_last_calendarer",
    "nima_sorn_keeper_of_one_shadow",
    "tor_vannic_defector_of_dawn",
    "sister_calve_unlit_hospice",
    "shrine_bison",
    "suture_scorpion",
    "wick_fox",
    "testament_crane",
    "processional_ram",
    "votive_hound",
    "vigil_stag",
    "reliquary_beetle",
    "snuffcap",
    "cantor_in_oak",
    "ridgecock",
    "rain_gable",
    "tallow_kid",
    "recess_hound",
    "knotjaw",
    "satchel_jack",
    "pikeflower",
    "yardling",
    "sleet_tusker",
    "shuttleback",
    "silhouette_press",
    "gantry_elk",
    "quarantine_bosun",
    "signal_mate",
    "destination_without_land",
    "direction_eater",
    "keeper_beneath_grate",
    "culvert_bishop",
    "upstream_widow",
    "warehouse_one_body",
    "pallid_sexton",
    "tally_corpse",
    "voice_assessor",
    "last_outrider",
    "route_surgeon",
    "wax_driver",
    "night_physician",
    "comma_blade",
    "dust_novice",
    "fog_loaner",
    "receipt_soldier",
    "redaction_warden",
    "coral_reeve",
    "reefwife_karra",
    "lantern_gilled_raider",
    "moonless_netling",
    "latitude_abductor",
    "saint_of_closed_mirrors",
    "eastward_witness",
    "caravan_of_one",
    "brine_oracle",
    "sealed_mirror_bearer",
    "salt_veil_strider",
    "crypt_assembler",
    "choirmaster_without_lungs",
    "inkless_lector",
    "exact_word_adept",
    "hush_monk",
    "slag_foreman",
    "furnace_shield_guard",
    "chain_stoker",
    "pale_salt_diviner",
    "reed_witch",
    "marshal_vesk_unreported",
    "captain_ninth_blank",
    "sealed_sapper",
    "bannerless_scout",
    "wax_seal_archer",
    "pyre_bailiff",
    "sethra_flux",
    "vexen_orris",
    "hesk_runnel",
    "avice_quoin",
    "sister_sile",
    "ansa_fan",
    "orel_thorn",
    "linn_spoke",
    "cyr_dial",
    "pella_salt",
    "aurel_seam",
    "edda_key",
    "dane_crook",
    "iria_lens",
    "tomas_vane",
    "cera_loom",
    "mother_tallow",
    "elian_toll",
    "ada_quill",
    "orrin_wake",
    "tesk_marrow_ebb_counter",
    "tava_orr_weight_clerk",
    "kell_argo_steward_shared_exhale",
    "lida_parry",
    "belda_strake",
    "anka_mire",
    "dorcas_wrenlow",
    "istel_hake",
    "calder_vestry",
    "vesta_sill",
    "garth_mora",
    "ursella_finch",
    "luthra_sift",
    "stellan_kay",
    "mirla_seton",
    "sera_dusk",
    "cail_orren_executor_face_without_body",
    "arden_pike_orchard_sexton",
    "tesse_amble_shadow_midwife",
    "subcanon_liora_seventh_apology",
    "della_quorum_unseated_cost",
    "orra_rain_in_ribs",
    "eri_cinderglass_descendant_in_dispute",
    "ilyen_doorborn_outer_age",
    "sava_quiet_thirteenth_auditor",
    "king_ash_without_country",
    "nyx_vey",
    "dravik_soot",
    "prince_thirteen_throats",
    "pellin_tin",
    "ruun_mallow",
    "elva_lehr",
    "osric_pair",
    "tavi_spool",
    "ren_venn",
    "bram_kettle",
    "sella_fen",
    "iven_slack",
    "edris_fold",
    "warm_cairn_ram",
    "ironroot_auroch",
    "sapmirror_lynx",
    "kessa_pale_absence_clerk",
    "prism_larva",
    "rime_ferret",
    "stonejaw_vixen",
    "heel_crab",
    "enoch_last_lamplighter",
    "liria_whelp",
    "harlowe_nitt",
    "bessie_surl",
    "ulla_spadeley",
    "dolly_warmwell",
    "reva_sinter",
    "sime_brockden",
    "merrit_knoxall",
    "gorse_waylan",
    "brackish_mimic",
    "ash_tenant",
    "iri_north",
    "netta_aster",
    "cairn_maggot",
    "brant_glasswick",
    "kaia_whet",
    "etty_glasswick",
    "perris_hake",
    "marn_upland",
    "kora_path",
    "isca_peat",
    "hobb_yarroway",
    "sarette_plash",
    "noll_ducket",
    "arda_ducket",
    "griff_thatcham",
    "alma_fenning",
    "joric_loam",
    "batty_latchford",
    "winna_chett",
    "aven_tongueless",
    "brother_iven",
    "nelle_latchford",
    "ferran_wheal",
    "esh_of_the_last_amen",
    "vellum_wolf",
    "seln_clause",
    "moira_quiet",
    "zaroth_the_gardener",
    "briar_ibex",
    "gatewarden_nhal",
    "dain_coal",
    "kethran",
    "rut_hyena",
    "mera_bolt",
    "tarn_widow",
    "sava_quench",
    "orik_senn",
    "mardek_twice_paid",
    "brine_camel",
    "roan_drel",
    "tess_fen",
    "vesca_shortcloth",
    "pall_mole",
    "the_lodger_in_brass",
    "jamb_lizard",
    "iva_pell",
    "cal_harrow",
    "orrabas",
    "snow_bellwether",
    "nima_reed",
    "ysra_pell",
    "dol_veyra",
    "gallows_peacock",
    "neris_thorn",
    "kett_sable",
    "avar_smoke",
    "flue_lynx",
    "fenn_joryn",
    "thorn_poacher",
    "heth_ninefingers",
    "seam_eel",
    "pearl_nautilus",
    "pearl_lamprey",
    "cinder_mason",
    "grave_tithe_runner",
    "mire_physicker",
    "gloamfarer",
    "bera_claymother",
    "avren_doss",
    "grandmother_grell",
    "tithe_sow",
    "pall_courser",
    "pail_newt",
    "olan_vey",
    "bram_caul",
    "gorath_of_the_glove",
    "knell_crab",
    "oris_clegg",
    "dilla_crimp",
    "pace_ox",
    "oathstone_boar",
    "alda_rime",
    "edda_quill",
    "sister_orra",
    "choir_cicada",
    "maela_voss",
    "dessa_mirel",
    "font_bearer",
    "drowned_nave",
    "sahr_the_red",
    "rasp_snail",
    "nerin_veil",
    "saint_vespera_second_shadow",
    "arch_lumen_seraphel_orr",
    "torren_vale",
    "mara_wick",
    "iolan_reed",
    "nabroth",
    "ferry_pike",
    "hobb_marr_shade_driver",
    "minn_ash_public_route_witness",
    "bel_surn",
    "dripping_marten",
    "vellin_the_unwritten",
    "pritch_glass",
    "oathless_scion",
    "starved_seer",
    "abbot_of_exact_words",
    "vessa_spurway",
    "halon_breck",
    "grainshell",
    "falsewater_camel",
    "gilt_lamprey",
    "hush_ape",
    "the_long_father",
    "veksa_nine_masks",
    "writ_stag",
    "shade_kite",
    "mother_of_reeds",
    "paten_tortoise",
    "vellum_tortoise",
    "mother_ossua",
    "sump_ox",
    "vathriel",
    "plaster_finch",
    "kiln_thrall",
    "hearthworm",
    "maud_trefoil",
    "mirror_beetle",
    "lacquer_centipede",
    "romi_hay",
    "galen_sedge",
    "yetta_crowl",
    "soren_rooke",
    "cartshade_harrier",
    "saddleburr_clinger",
    "gravel_fan_moth",
    "wayside_shoveller",
    "dilan_mire",
    "mera_glade",
    "tollin_fern",
    "milepost_mimic",
    "thistle_charger",
    "road_ribbon_serpent",
    "borin_dace",
    "clara_tuff",
    "asha_burr",
    "rut_antler",
    "wheelcap_weevil",
    "axle_crook",
    "rolm_thaw",
    "lissi_dell",
    "evan_truss",
    "neve_wren",
    "slate_vein_skitter",
    "understep_flitter",
    "brick_dust_borer",
    "floodchain_haunt",
    "juna_hem",
    "fira_clove",
    "otto_lint",
    "sump_jaw",
    "threadbare_mouser",
    "elior_thimble",
    "damar_root",
    "pia_loam",
    "grate_shadow",
    "copper_pipe_crawler",
    "mortar_slug",
    "bell_warden",
    "iris_jut",
    "viko_plank",
    "enna_hake",
    "solvi_reel",
    "slipway_gull",
    "pulley_widow",
    "hull_rasp",
    "gerrit_pool",
    "faron_lusk",
    "wenna_slip",
    "chainclaw_lobster",
    "coil_sail_adder",
    "bilge_glutton",
    "sana_blot",
    "ludo_quay",
    "tess_drail",
    "ballast_brawler",
    "docklamp_mosquito",
    "rope_rat_kinglet",
    "aden_gull",
    "marnie_bale",
    "kito_varn",
    "vaila_dray",
    "rip_current_eel",
    "surf_scraper",
    "shingle_snatcher",
    "brineglass_limpet",
    "orrel_lash",
    "hetty_greyfin",
    "faye_lorn",
    "shoreline_auger",
    "paddlejaw_diver",
    "kelp_cloak_crane",
    "brina_shoal",
    "tomis_reef",
    "sae_dune",
    "spur_shell_hound",
    "keel_cat",
    "pavo_silt",
    "yara_speargrass",
    "dov_hearn",
    "uma_serr",
    "thirst_wicker",
    "gnomon_stalker",
    "salt_lather_jackal",
    "oasis_blister",
    "esme_clast",
    "rik_vial",
    "nara_shale",
    "drywell_skink",
    "rattle_husk",
    "tarin_foss",
    "ola_kern",
    "brami_dove",
    "whitepan_viper",
    "crust_stepper",
    "dune_flask_beetle",
    "ysol_knot",
    "dara_quin",
    "pew_rail_ram",
    "folio_stalker",
    "taney_bell",
    "rem_vell",
    "chantry_threadworm",
    "pal_aster",
    "vellum_spinner",
    "gwena_moss",
    "sel_ard",
    "cloister_burrower",
    "runa_folden",
    "dell_oriel",
    "margin_nibbler",
    "organ_pipe_viper",
    "ivo_nesset",
    "nima_cinder",
    "zera_wicklow",
    "keir_cobb",
    "ash_ladle_golem",
    "crucible_scuttler",
    "hett_sorn",
    "ventwing_rook",
    "cinder_sieve_worm",
    "inder_clay",
    "anis_bask",
    "odo_spur",
    "kilnwhistle_runner",
    "glaze_needle",
    "frit_skimmer",
    "eska_rill",
    "cor_rindle",
    "tova_lye",
    "scoria_mauler",
    "slag_tapper",
    "blackwater_slink",
    "sedge_hook_heron",
    "peatback_groundling",
    "pol_dew",
    "iona_ness",
    "jori_wale",
    "maud_weir",
    "eelgrass_strangler",
    "rush_loom_spider",
    "mudbell_toad",
    "deni_hush",
    "las_marr",
    "vera_hull",
    "reedjaw_skulker",
    "mire_bucket_crab",
    "etta_gorse",
    "lev_mote",
    "orsa_glint",
    "armistice_giant",
    "marshlight_midwife",
    "ash_husk",
    "teth_varo",
    "the_unentered",
    "jana_vetch",
    "amos_bracken",
    "tilla_dane",
    "kell_oren",
    "coffin_clicker",
    "ditchfold_creeper",
    "standing_stone_walker",
    "iben_rusk",
    "rhea_oat",
    "noll_brace",
    "wreath_sifter",
    "shale_pincer",
    "fence_runner",
    "eris_holt",
    "perrin_lark",
    "siv_harrow",
    "mound_knocker",
    "barrow_breaker",
    "rutted_ripper",
    "cathedral_stag",
    "canoness_vael_kindly_knife",
    "orderless_pikeman",
    "hesta_moor",
    "davo_keel",
    "fara_winn",
    "irin_baleen",
    "cella_under",
    "sera_tillow",
    "mila_thrum",
    "uma_sallow",
    "jeth_bow",
    "darr_woad",
    "orven_tack",
    "illa_rung",
    "carris_vane",
    "owey_rasp",
    "dorra_clack",
    "nett_ower",
    "ebin_yoke",
    "noam_flint",
    "tinder_prowler",
    "sootpot_brute",
    "harl_tench",
    "cato_cress",
    "leda_pike",
    "pump_leech",
    "bess_arn",
    "mira_croft",
    "fenn_kiver",
    "cinder_snout",
    "bodil_knell",
    "alma_tern",
    "joss_ell",
    "una_dorr",
    "halric_penn",
    "mavis_latch",
}
if grounded or actor in {
    "buoy_corpse",
    "meridian_widow",
    "ropewalker",
    "widow_in_the_glass",
    "quench_dancer",
    "orchard_below",
    "ninth_breath_collector",
    "river_remembers_backward",
    "needle_pilgrim",
    "marrow_factor",
    "interval_thief",
    "admiral_of_the_inland_tide",
    "cantor_oss",
    "stone_soprano",
    "resonance_beadle",
    "basin_skate",
    "fleet_one_shadow",
    "captain_under_keel",
    "gutter_double",
    "root_fingerling",
    "nave_resonator",
    "urn_moth",
    "undertow_harpooner",
    "the_borrowed_saint",
    "bog_charm_tender",
    "maw_behind_mercy",
    "hymn_eel",
    "the_lord_of_the_minute",
    "drowned_deacon",
    "mist_hare",
    "winding_hare",
    "tick_wren",
    "sunsplit_glider",
    "vault_waxwing",
    "flue_siphon",
    "drownlight_drifter",
    "bog_lantern_fly",
    "tide_tassel",
    "bell_dust_bat",
    "noon_shrike",
    "censer_bat",
    "razorwing_moth",
    "deacon_halix_bell_of_noon",
    "mother_nacre_open_rib",
    "aisle_floater",
    "hearth_draft",
    "chimney_kite",
    "rooftile_lurker",
    "tallow_flutter",
}:
    bodies = [
        (o, np.empty(len(o.data.vertices) * 3, dtype=np.float32))
        for o in scene.objects
        if o.type == "MESH"
        and (
            o.find_armature() == rig
            or (actor == "bell_warden" and o.parent == rig and o.parent_bone)
        )
    ]
    assert bodies
    if actor == "bell_warden":
        assert any(body.name == "Mace cap" for body, _ in bodies)
else:
    bodies = []


grips = {
    "unna_rend": [("Hand.-1", "Loop")],
    "aster_coldbed": [("Hand.-1", "Ring.-1"), ("Hand.1", "Ring.1")],
    "ferris_noon": [("Hand.-1", "Cord"), ("Hand.1", "Tongs")],
    "skalt_bolt": [("Hand.-1", "Shell"), ("Hand.1", "Plane")],
    "burt_flet": [("Hand.-1", "Ring"), ("Hand.1", "China")],
    "nim_tremain": [("Hand.-1", "Ring"), ("Hand.1", "Board")],
    "verret_the_slim": [("Hand.-1", "Trowel"), ("Hand.1", "Keystone")],
    "alma_grieve": [("Hand.-1", "Mallet"), ("Hand.1", "Home")],
    "numa_stile": [("Hand.-1", "Tags"), ("Hand.1", "Line")],
    "asta_splice": [("Hand.-1", "Moon"), ("Hand.1", "Roses")],
    "cissy_creel": [("Hand.-1", "Wick.-1"), ("Hand.1", "Wick.1")],
    "vesta_shore": [("Hand.-1", "Mail"), ("Hand.1", "Linen")],
    "marda_fennel": [("Hand.-1", "Hoop"), ("Hand.1", "Ledger")],
    "hira_talc": [("Hand.-1", "Silk"), ("Hand.1", "Penny")],
    "missus_dread": [("Hand.-1", "Silk.0"), ("Hand.1", "Silk.12")],
    "mott_sumner": [("Hand.-1", "Shaft.-1"), ("Hand.1", "Shaft.1")],
    "zella_krait": [("Hand.-1", "Moon.-1"), ("Hand.1", "Moon.1")],
    "saela_ryne": [("Hand.-1", "Loop"), ("Hand.1", "Rim")],
    "prent_lowes": [("Hand.-1", "Pear")],
    "tavia_rindle": [("Hand.-1", "Basin"), ("Hand.1", "Basin")],
    "maisy_kepp": [("Hand.-1", "Linen"), ("Hand.1", "Linen")],
    "tove_brail": [("Hand.-1", "Saucer")],
    "sidra_weft": [("Hand.-1", "Bail"), ("Hand.1", "Chair")],
    "petrel_wick": [("Hand.-1", "Line"), ("Hand.1", "Lyre")],
    "burnie_vell": [("Hand.-1", "Ladle"), ("Hand.1", "Stockpot")],
    "matty_wickes": [("Hand.-1", "Funnel")],
    "arthur_pennel": [("Hand.-1", "Horn")],
    "linny_ternock": [("Hand.-1", "Handle")],
    "mott_vane": [("Hand.-1", "Handle")],
    "iri_north": [("Hand.-1", "Mirror")],
    "netta_aster": [("Hand.-1", "Case")],
    "etty_glasswick": [("Hand.-1", "Pipe"), ("Hand.1", "Flask")],
    "perris_hake": [("Hand.-1", "Book")],
    "kora_path": [("Hand.-1", "Staff")],
    "marn_upland": [("Hand.-1", "Stone")],
    "brother_iven": [("Hand.1", "Coffer")],
    "aven_tongueless": [("Hand.1", "Coffer")],
    "moira_quiet": [("Hand.1", "Dividers"), ("Hand.-1", "Ledger")],
    "seln_clause": [("Hand.1", "Bracket"), ("Hand.-1", "Case")],
    "dain_coal": [("Hand.1", "Filter"), ("Hand.-1", "Rod")],
    "gatewarden_nhal": [("Hand.-1", "Key")],
    "tarn_widow": [("Hand.1", "Lever"), ("Hand.-1", "Wheel")],
    "mera_bolt": [("Hand.1", "Spanner"), ("Hand.-1", "Jack")],
    "orik_senn": [("Hand.1", "Caliper"), ("Hand.-1", "Planisher")],
    "sava_quench": [("Hand.1", "Basket"), ("Hand.-1", "Flask")],
    "tess_fen": [("Hand.1", "Casket"), ("Hand.-1", "Spade")],
    "roan_drel": [("Hand.1", "Basin"), ("Hand.-1", "Conch")],
    "cal_harrow": [("Hand.1", "Sieve"), ("Hand.-1", "Rake")],
    "iva_pell": [("Hand.1", "Knot")],
    "ysra_pell": [("Hand.-1", "Poultice")],
    "nima_reed": [("Hand.1", "Loom")],
    "kett_sable": [("Hand.-1", "Bail")],
    "neris_thorn": [("Hand.1", "Bail"), ("Hand.-1", "Crook")],
    "thorn_poacher": [("Hand.1", "Briar")],
    "grave_tithe_runner": [("Hand.-1", "Hook")],
    "gloamfarer": [("Hand.-1", "Hilt")],
    "avren_doss": [("Hand.-1", "Hook")],
    "bram_caul": [("Hand.1", "Writs"), ("Hand.-1", "Staff")],
    "oris_clegg": [("Hand.1", "Grip.1"), ("Hand.-1", "Grip.-1")],
    "alda_rime": [("Spine", "Hand.1"), ("Hand.-1", "Mallet")],
    "maela_voss": [("Hand.1", "Ledger"), ("Hand.-1", "Stylus")],
    "sahr_the_red": [("Hand.-1", "Quill"), ("Hand.1", "Paper")],
    "nerin_veil": [("Hand.1", "Mask"), ("Hand.-1", "Needle")],
    "iolan_reed": [("Hand.-1", "Acorn"), ("Hand.1", "Oar")],
    "nabroth": [("Hand.-1", "Pole")],
    "hobb_marr_shade_driver": [("Hand.-1", "Wheel"), ("Hand.1", "Wheel")],
    "bel_surn": [("Hand.-1", "Taper"), ("Hand.1", "Pan")],
    "vellin_the_unwritten": [("Hand.-1", "Chalk"), ("Hand.1", "Compass")],
    "pritch_glass": [("Hand.-1", "Implement"), ("Hand.1", "Strap"), ("Chest", "Pack")],
    "oathless_scion": [("Hand.-1", "Insignia"), ("Hand.1", "Dispatches")],
    "vessa_spurway": [("Hand.-1", "Nail"), ("Hand.1", "Horn")],
    "halon_breck": [("Hand.-1", "Wax"), ("Hand.1", "Roll")],
    "the_long_father": [("Hand.-1", "Bobbin.-1"), ("Hand.1", "Bobbin.1")],
    "veksa_nine_masks": [("Hand.-1", "Sceptre"), ("Hand.1", "Censer")],
    "mother_ossua": [("Hand.-1", "Pinch"), ("Hand.1", "Font")],
    "vathriel": [("Hand.1", "Register")],
    "maud_trefoil": [("Hand.1", "Bail"), ("Hand.-1", "Writs")],
    "romi_hay": [("Hand.-1", "Bail"), ("Hand.1", "Rack")],
    "galen_sedge": [("Hand.1", "Implement"), ("Hand.-1", "Low grip")],
    "yetta_crowl": [("Hand.1", "Implement"), ("Hand.-1", "Implement")],
    "soren_rooke": [("Hand.-1", "Implement")],
    "dilan_mire": [("Hand.-1", "Pair"), ("Hand.1", "Lead")],
    "mera_glade": [("Hand.1", "Implement"), ("Hand.-1", "Left grip")],
    "tollin_fern": [("Hand.1", "Implement"), ("Hand.-1", "Pull")],
    "borin_dace": [("Hand.1", "Implement"), ("Hand.-1", "Pull")],
    "clara_tuff": [("Hand.-1", "Implement"), ("Hand.1", "Wring")],
    "asha_burr": [("Hand.-1", "Last")],
    "rolm_thaw": [("Hand.1", "Implement"), ("Hand.-1", "Port")],
    "lissi_dell": [("Hand.-1", "Brush"), ("Hand.1", "Pane")],
    "evan_truss": [("Hand.-1", "Implement")],
    "neve_wren": [("Hand.1", "Implement")],
    "fira_clove": [("Hand.1", "Implement")],
    "juna_hem": [("Hand.-1", "Chalk"), ("Hand.1", "Level")],
    "otto_lint": [("Hand.-1", "Implement"), ("Hand.1", "Corks")],
    "elior_thimble": [("Hand.1", "Implement")],
    "damar_root": [("Hand.-1", "Fork"), ("Hand.1", "Fork")],
    "pia_loam": [("Hand.-1", "Implement"), ("Hand.1", "Support")],
    "solvi_reel": [("Hand.-1", "Implement")],
    "iris_jut": [("Hand.1", "Folio")],
    "viko_plank": [("Hand.-1", "Implement")],
    "enna_hake": [("Hand.-1", "Implement")],
    "gerrit_pool": [("Hand.1", "Implement"), ("Hand.-1", "Press")],
    "faron_lusk": [("Hand.-1", "Book")],
    "wenna_slip": [("Hand.1", "Implement"), ("Hand.-1", "Shears")],
    "sana_blot": [("Hand.-1", "Implement"), ("Hand.1", "Implement")],
    "tess_drail": [("Hand.-1", "Implement"), ("Hand.1", "Sounder")],
    "ludo_quay": [("Hand.-1", "Ring")],
    "aden_gull": [("Hand.1", "Block")],
    "kito_varn": [("Hand.-1", "Chamois"), ("Hand.1", "Implement")],
    "vaila_dray": [("Hand.-1", "Implement"), ("Hand.1", "Implement")],
    "marnie_bale": [("Hand.-1", "Implement")],
    "orrel_lash": [("Hand.1", "Seam.1"), ("Hand.-1", "Seam.-1")],
    "hetty_greyfin": [("Hand.-1", "Implement")],
    "faye_lorn": [("Hand.1", "Implement"), ("Hand.-1", "Implement")],
    "brina_shoal": [("Hand.-1", "Implement"), ("Hand.1", "Tray")],
    "tomis_reef": [("Hand.1", "Screen")],
    "sae_dune": [("Hand.1", "Implement")],
    "pavo_silt": [("Hand.1", "Fork")],
    "dov_hearn": [("Hand.1", "Dial"), ("Hand.-1", "Dial")],
    "uma_serr": [("Hand.-1", "Implement")],
    "yara_speargrass": [("Hand.1", "Implement"), ("Hand.-1", "Implement")],
    "esme_clast": [("Hand.1", "Journal"), ("Hand.-1", "Pencil")],
    "rik_vial": [("Hand.-1", "Implement"), ("Forearm.1", "Condenser")],
    "nara_shale": [("Hand.-1", "Implement"), ("Hand.1", "Fragment")],
    "tarin_foss": [("Hand.-1", "Implement"), ("Hand.1", "Sample")],
    "ola_kern": [("Hand.-1", "Implement"), ("Hand.1", "New sole")],
    "brami_dove": [("Hand.1", "Flask")],
    "ysol_knot": [("Hand.-1", "Implement")],
    "dara_quin": [("Hand.1", "Rubbing"), ("Hand.-1", "Rubbing")],
    "taney_bell": [("Hand.1", "Hoop"), ("Hand.-1", "Thimble")],
    "rem_vell": [("Hand.-1", "Book"), ("Hand.1", "Implement")],
    "pal_aster": [("Hand.-1", "Implement")],
    "gwena_moss": [("Hand.-1", "Implement"), ("Hand.1", "Basket")],
    "sel_ard": [("Hand.1", "Stack"), ("Hand.-1", "Stack")],
    "ivo_nesset": [("Hand.1", "Implement")],
    "runa_folden": [("Hand.1", "Tray"), ("Hand.-1", "Tray")],
    "dell_oriel": [("Hand." + s, "Implement") for s in ("-1", "1")],
    "nima_cinder": [("Hand.1", "Book"), ("Case", "Bulb")],
    "zera_wicklow": [("Hand.-1", "Implement")],
    "keir_cobb": [("Spine", "Pack")],
    "hett_sorn": [("Hand.1", "Wedge"), ("Forearm.1", "Wedge"), ("Wedge", "Toe")],
    "anis_bask": [("Hand.1", "Implement"), ("Hand.-1", "Brush")],
    "odo_spur": [("Hand.-1", "Grip.-1"), ("Hand.1", "Grip.1"), ("Horn", "Cap")],
    "inder_clay": [("Hand.1", "Implement")],
    "eska_rill": [("Hand.-1", "Bowl")],
    "tova_lye": [("Hand.1", "Implement"), ("Hand.-1", "Implement")],
    "cor_rindle": [("Hand.1", "Implement"), ("Hand.-1", "Implement")],
    "maud_weir": [("Hand.1", "Strap.1"), ("Hand.-1", "Strap.-1")],
    "pol_dew": [("Hand.-1", "Implement"), ("Hand.1", "Bail")],
    "jori_wale": [("Hand.1", "Implement")],
    "iona_ness": [("Hand.1", "Implement"), ("Hand.-1", "Implement")],
    "las_marr": [("Hand.1", "Implement"), ("Hand.-1", "Bridle")],
    "deni_hush": [("Hand.1", "Rack"), ("Hand.-1", "Implement")],
    "vera_hull": [("Hand.-1", "Implement")],
    "etta_gorse": [("Hand.1", "Implement")],
    "orsa_glint": [("Hand.1", "Implement"), ("Hand.-1", "Shuttle")],
    "teth_varo": [("R.glove", "staff"), ("L.glove", "case")],
    "jana_vetch": [("Hand.-1", "Implement"), ("Hand.1", "Leads")],
    "amos_bracken": [("Hand.-1", "Implement")],
    "tilla_dane": [("Hand.1", "Implement")],
    "kell_oren": [("Hand.1", "Implement")],
    "iben_rusk": [("Hand.1", "Implement")],
    "rhea_oat": [("Hand.1", "Implement"), ("Hand.-1", "Second comb")],
    "noll_brace": [("Hand.1", "Implement"), ("Hand.-1", "Implement")],
    "eris_holt": [("Hand.1", "Implement")],
    "perrin_lark": [("Hand.-1", "Mallet"), ("Hand.1", "Implement")],
    "siv_harrow": [("Hand.-1", "Implement")],
    "davo_keel": [("Salt hand-1.distal", "Tide crook")],
    "sera_tillow": [("Shepherd sleeve1.Foot", "Crook")],
    "jeth_bow": [("Kettle hand-1.distal", "Ladle")],
    "owey_rasp": [("Hand.-1", "Marshal lantern")],
    "ebin_yoke": [("Hand." + s, "Porter staff") for s in ("1", "-1")],
    "noam_flint": [("Hand.1", "Implement")],
    "bess_arn": [("Hand.1", "Implement")],
    "fenn_kiver": [("Hand.-1", "Sweep brush")],
    "alma_tern": [("Hand.-1", "Bread peel")],
    "joss_ell": [("Hand.1", "Glazier sash")],
    "mavis_latch": [("Hand." + s, "Shutter." + s) for s in ("1", "-1")],
}.get(actor, [])


if actor == "sera_tillow":
    body = bodies[0][0]
    tips = [
        [
            v.index
            for v in body.data.vertices
            if v.co.z < 0.001
            and any(body.vertex_groups[g.group].name == bone for g in v.groups)
        ]
        for bone in (f"Root finger{i}.{j}" for i in range(2) for j in range(8))
    ]
    assert all(tips)


if actor == "standing_stone_walker":
    body = bodies[0][0]
    finger_groups = [
        [
            v.index
            for v in body.data.vertices
            if body.vertex_groups[v.groups[0].group].name == n
        ]
        for n in ["Digits.-1", "Digits.1"]
    ]


if actor == "blackwater_slink":
    fin = []
    body = bodies[0][0]
    tips = [
        v.index
        for v in body.data.vertices
        if any(
            body.vertex_groups[g.group].name.startswith("Fin.") and g.weight > 0.999
            for g in v.groups
        )
    ]


if actor == "ash_ladle_golem":
    body = bodies[0][0]
    ladle = [
        v.index
        for v in body.data.vertices
        if any(body.vertex_groups[g.group].name == "Ladle" for g in v.groups)
    ]


if actor == "bread_mite_swarm":
    brood = next(
        o for o in scene.objects if o.type == "MESH" and o.find_armature() == rig
    )
    pads = {f"Tripod_{i}.{side}": [] for i in range(11) for side in (0, 1)}
    for vertex in brood.data.vertices:
        if abs(vertex.co.z) < 1e-5:
            for group in vertex.groups:
                joint = brood.vertex_groups[group.group].name
                if joint in pads and group.weight > 0.999:
                    pads[joint].append(vertex.index)
    assert all(len(v) >= 3 for v in pads.values())
    tripod_z = np.empty(len(brood.data.vertices) * 3, dtype=np.float32)


if actor == "canoness_vael_kindly_knife":
    # Find the weighted lower edge of the ivory stole and both moving
    # hip plates. Separation on just one axis proves no pair can touch.
    vael_body = bodies[0][0]

    def vael_group(names):
        ids = {vael_body.vertex_groups[n].index for n in names}
        return [
            v.index
            for v in vael_body.data.vertices
            if any(g.group in ids and g.weight > 0.999 for g in v.groups)
        ]

    vael_stole = vael_group(["Orphrey"])
    vael_hips = vael_group(["Tasset.L", "Tasset.R"])
    vael_veil = vael_group(["Veil"])
    assert min(vael_body.data.vertices[i].co.z for i in vael_stole) < 0.23
    assert min(vael_body.data.vertices[i].co.z for i in vael_veil) < 1.72
    assert vael_hips


def sample(frame):
    scene.frame_set(frame)
    graph = bpy.context.evaluated_depsgraph_get()
    evaluated = rig.evaluated_get(graph)
    if actor == "bread_mite_swarm":
        brood.evaluated_get(graph).data.vertices.foreach_get("co", tripod_z)
        z = tripod_z[2::3]
        assert z.min() > -1e-5, (name, frame, z.min())
        for i in range(11):
            # All three feet of at least one tripod hold each juvenile up.
            clearance = min(z[pads[f"Tripod_{i}.{s}"]].max() for s in (0, 1))
            assert clearance < 1e-5, (name, frame, i, clearance)

    # Independently keyed hands and hinged props must share a rigid transform.
    for hand, prop in grips:
        a, b = evaluated.pose.bones[hand], evaluated.pose.bones[prop]
        rest = a.bone.matrix_local.inverted() @ b.bone.matrix_local
        delta = a.matrix.inverted() @ b.matrix - rest
        assert max(abs(x) for row in delta for x in row) < 1e-4, (
            name,
            frame,
            hand,
            prop,
        )
    if bodies:
        low = float("inf")
        for body, coords in bodies:
            deformed = body.evaluated_get(graph)
            deformed.data.vertices.foreach_get("co", coords)
            if actor == "canoness_vael_kindly_knife" and body == vael_body:
                xyz = coords.reshape(-1, 3)
                hip_gap = xyz[vael_hips, 1].min() - xyz[vael_stole, 1].max()
                assert hip_gap > 0.015, (name, frame, hip_gap)
            if actor == "bell_warden":
                # Preserve the body placement for existing gear. Check the
                # skinned body and every rigid hand attachment in world space.
                row = np.array(deformed.matrix_world[2], dtype=np.float32)
                heights = np.einsum("ij,j->i", coords.reshape(-1, 3), row[:3]) + row[3]
                assert np.isfinite(heights).all(), (name, frame, body.name)
                low = min(low, float(heights.min()))
                if body.name == "Mace cap" and name == "Attack" and frame == 13:
                    x, y, z = deformed.matrix_world.translation
                    assert abs(x) < 0.04 and -0.95 < y < -0.92 and 0.59 < z < 0.62
            else:
                low = min(low, float(coords[2::3].min()))
            if actor == "cairn_maggot" and name == "Attack" and frame == 44:
                tip = coords.reshape(-1, 3)[coords[1::3].argmin()]
                assert (
                    abs(tip[0]) < 0.035
                    and abs(tip[1] + 2.162) < 0.002
                    and abs(tip[2] - 0.674) < 0.002
                )

            if actor == "thirst_wicker" and name == "Attack" and frame in (37, 39, 41):
                points = coords.reshape(-1, 3)
                x, y, z = points[points[:, 1].argmin()]
                assert y < -2.17 and 1.3 < z < 1.65, (frame, x, y, z)
                assert (
                    x > 0.18
                    if frame == 37
                    else abs(x) < 0.035 if frame == 39 else x < -0.14
                ), (frame, x)
            if actor == "ash_ladle_golem" and body == bodies[0][0]:
                pts = coords.reshape(-1, 3)[ladle] @ np.array(
                    [[0.94733, 0.32025, 0], [0.32025, -0.94733, 0], [0, 0, 1]]
                )
                edge.append(
                    [pts[:, 2].min(), *pts[pts[:, 1].argmax()], coords[2::3].max()]
                )
            if (
                actor == "blackwater_slink"
                and name == "Attack"
                and body == bodies[0][0]
            ):
                pts = coords.reshape(-1, 3)[tips] @ np.array(
                    [[0.68443, 0.72915, 0], [0.72915, -0.68443, 0], [0, 0, 1]]
                )
                fin.append(
                    [pts[:, 2].min(), pts[:, 1].max(), pts[pts[:, 1].argmax(), 0]]
                )
            if (
                actor == "standing_stone_walker"
                and name == "Attack"
                and 38 <= frame <= 51
            ):
                for indices in finger_groups:
                    assert 0 <= coords[2::3][indices].min() < 0.001, (frame, indices[0])
            if actor == "sera_tillow" and body == bodies[0][0]:
                grounded_tips = sum(
                    abs(coords[2::3][subset].min()) < 0.001 for subset in tips
                )
                assert grounded_tips >= (
                    16 if name == "Attack" and frame == 34 else 8
                ), (name, frame, grounded_tips)
        if actor == "stone_soprano":
            assert low > 0.01, (name, frame, low)
        assert low >= -0.001, (name, frame, low)
        if actor in (
            "root_fingerling",
            "hymn_eel",
            "maw_behind_mercy",
            "fleet_one_shadow",
            "nave_resonator",
            "urn_moth",
            "the_borrowed_saint",
            "bog_charm_tender",
            "undertow_harpooner",
            "captain_under_keel",
            "gutter_double",
            "basin_skate",
            "needle_pilgrim",
            "resonance_beadle",
            "buoy_corpse",
            "widow_in_the_glass",
            "orchard_below",
            "ninth_breath_collector",
            "foghorn_wailer",
            "mildew_lantern",
            "bell_dust_bat",
            "noon_shrike",
            "censer_bat",
            "razorwing_moth",
            "bog_lantern_fly",
            "tide_tassel",
            "drownlight_drifter",
        ):
            assert low > 0.01, (name, frame, low)
        if actor == "cinder_snout" and name == "Attack" and 32 <= frame <= 35:
            assert 0.001 < low < 0.04, (name, frame, low)
        elif actor == "wreath_sifter" and name == "Attack" and 18 <= frame <= 47:
            assert low > 0.001, (name, frame, low)
        elif actor == "mound_knocker" and (
            (name == "Move" and 8 <= frame <= 16)
            or (name == "Attack" and 27 <= frame <= 42)
        ):
            assert low > 0.001, (name, frame, low)
        elif actor == "flue_siphon":
            pts = coords.reshape(-1, 3) @ np.array(
                [[0.897821, 0.44036, 0], [0.44036, -0.897821, 0], [0, 0, 1]]
            )
            bounds.append((np.ptp(pts[:, 0]), pts[:, 1].max(), low, pts[:, 2].max()))
            if (
                name == "Move"
                or name == "Attack"
                and (18 <= frame < 40 or 49 <= frame < 62)
            ):
                assert low > 0.001
            else:
                assert low < 0.001
        elif (
            actor == "margin_nibbler"
            and name == "Attack"
            and (26 <= frame <= 41 or 46 <= frame <= 56)
        ):
            assert low > 0.001, (name, frame, low)
        elif actor == "cloister_burrower" and name == "Attack" and 32 <= frame < 38:
            assert low > 0.001
        elif actor == "gloam_cricket" and name == "Attack" and 25 <= frame < 50:
            assert low > 0.001, (name, frame, low)
        elif actor == "ventwing_rook" and name == "Attack" and 19 <= frame <= 53:
            assert low > 0.001
        elif actor == "glaze_needle" and (
            name == "Move" or name == "Attack" and 8 <= frame <= 50
        ):
            assert low > 0.001
        elif actor == "vault_waxwing":
            assert low > 0.096
            if name == "Attack" and frame == 48:
                x, y, z = coords.reshape(-1, 3).T
                f = x * np.sin(1.035) - y * np.cos(1.035)
                r = x * np.cos(1.035) + y * np.sin(1.035)
                toes = np.array(
                    [
                        v.index
                        for v in body.data.vertices
                        if any(
                            "Foot." in body.vertex_groups[g.group].name
                            for g in v.groups
                        )
                    ]
                )
                print(
                    "Contacts",
                    frame,
                    low,
                    f.max(),
                    f[toes].max(),
                    z[toes].min(),
                    r[toes][f[toes].argmax()],
                )
                assert abs(f[toes].max() - 1.54521) < 0.001
        elif actor == "oasis_blister" and name == "Attack" and 26 <= frame <= 34:
            assert 0.02 < low < 0.3, (name, frame, low)
        elif actor == "rope_rat_kinglet" and name == "Attack" and 29 <= frame <= 42:
            assert low > 0.01, (name, frame, low)
        elif actor == "docklamp_mosquito" and name == "Attack" and 25 <= frame <= 42:
            assert low > 0.01, (name, frame, low)
        elif actor == "bilge_glutton" and name == "Attack" and 30 <= frame <= 43:
            assert low > 0.01, (name, frame, low)
        elif actor == "grate_shadow" and name == "Attack" and 28 <= frame <= 40:
            assert 0.005 < low < 0.007, (name, frame, low)
        elif actor == "threadbare_mouser" and name == "Attack" and 31 <= frame <= 45:
            assert low > 0.01, (name, frame, low)
        elif actor == "gravel_fan_moth" and (
            name == "Move"
            or name == "Attack"
            and 21 <= frame <= 67
            or name == "Victory"
            and 5 <= frame <= 70
        ):
            assert low > 0.001, (name, frame, low)
        elif actor == "mist_hare":
            # Only the silvered second impression remains on the ground.
            if not hasattr(sample, "outline"):
                sample.outline = np.array(
                    [
                        any(
                            body.vertex_groups[g.group].name == "Outline"
                            and g.weight > 0.99
                            for g in v.groups
                        )
                        for v in body.data.vertices
                    ]
                )
            outline = coords[2::3][sample.outline]
            assert 0.038 < outline.min() <= outline.max() < 0.057
            live = coords[2::3][~sample.outline].min()
            airborne = (name == "Move" and 6 <= frame <= 17) or (
                name == "Attack" and 21 <= frame <= 42
            )
            assert (live > 0.001) == airborne, (name, frame, live)
            if name == "Attack" and frame == 31:
                assert live > 0.54
                points = coords.reshape(-1, 3)[sample.outline]
                x, y, z = points[points[:, 1].argmin()]
                assert abs(x) < 0.012 and y < -2.08 and z > 0.04

        elif actor == "shade_kite" and name == "Attack" and 23 <= frame <= 68:
            assert low > 0.001, (name, frame, low)
        elif actor == "hush_ape" and name == "Attack" and 50 <= frame <= 65:
            assert low > 0.001, (name, frame, low)
        elif actor == "drowned_deacon":
            assert low > 0.01, (name, frame, low)
        elif actor == "drowned_nave" and name == "Attack" and 34 <= frame <= 44:
            assert low > 0.01, (name, frame, low)
        elif actor == "flue_lynx" and name == "Attack" and 25 <= frame <= 38:
            assert low > 0.001, (name, frame, low)
        elif actor == "unna_rend":
            assert -0.001 <= low < 0.008, (name, frame, low)
        elif actor == "aster_coldbed":
            assert -0.001 <= low < 0.008, (name, frame, low)
        elif actor == "ferris_noon":
            assert -0.001 <= low < 0.008, (name, frame, low)
        elif actor == "skalt_bolt":
            assert -0.001 <= low < 0.008, (name, frame, low)
        elif actor == "burt_flet":
            assert -0.001 <= low < 0.008, (name, frame, low)
        elif actor == "nim_tremain":
            assert -0.001 <= low < 0.008, (name, frame, low)
        elif actor == "verret_the_slim":
            assert -0.001 <= low < 0.008, (name, frame, low)
        elif actor == "alma_grieve":
            assert -0.001 <= low < 0.008, (name, frame, low)
        elif actor == "numa_stile":
            assert -0.001 <= low < 0.008, (name, frame, low)
        elif actor == "asta_splice":
            assert -0.001 <= low < 0.008, (name, frame, low)
        elif actor == "cissy_creel":
            assert -0.001 <= low < 0.008, (name, frame, low)
        elif actor == "ida_swanne":
            assert -0.001 <= low < 0.008, (name, frame, low)
        elif actor == "vesta_shore":
            assert -0.001 <= low < 0.008, (name, frame, low)
        elif actor == "marda_fennel":
            assert -0.001 <= low < 0.008, (name, frame, low)
        elif actor == "hira_talc":
            assert -0.001 <= low < 0.008, (name, frame, low)
        elif actor == "missus_dread":
            assert -0.001 <= low < 0.008, (name, frame, low)
        elif actor == "mott_sumner":
            assert -0.001 <= low < 0.008, (name, frame, low)
        elif actor == "zella_krait":
            assert -0.001 <= low < 0.008, (name, frame, low)
        elif actor == "saela_ryne":
            assert -0.001 <= low < 0.008, (name, frame, low)
        elif actor == "prent_lowes":
            assert -0.001 <= low < 0.008, (name, frame, low)
        elif actor == "tavia_rindle":
            assert -0.001 <= low < 0.008, (name, frame, low)
        elif actor == "maisy_kepp":
            assert -0.001 <= low < 0.008, (name, frame, low)
        elif actor == "tove_brail":
            assert -0.001 <= low < 0.008, (name, frame, low)
        elif actor == "sidra_weft":
            assert -0.001 <= low < 0.008, (name, frame, low)
        elif actor == "petrel_wick":
            assert -0.001 <= low < 0.008, (name, frame, low)
        elif actor == "burnie_vell":
            assert low > -0.008, (name, frame, low)
        elif actor == "matty_wickes":
            assert low > -0.008, (name, frame, low)
        elif actor == "arthur_pennel":
            assert low > -0.008, (name, frame, low)
        elif actor == "linny_ternock":
            assert low > -0.008, (name, frame, low)
        elif actor == "spoutback":
            assert low > -0.008, (name, frame, low)
        elif actor == "salt_compass":
            assert low > -0.008, (name, frame, low)
        elif actor == "reflection_finch":
            assert low > 0.01, (name, frame, low)
        elif actor == "splinter_doe":
            assert low > -0.008, (name, frame, low)
        elif actor == "flint_pelt":
            assert low > -0.008, (name, frame, low)
        elif actor == "borrowed_spine":
            assert low > -0.008, (name, frame, low)
        elif actor == "lichen_back":
            assert low > -0.008, (name, frame, low)
        elif actor == "mott_vane":
            assert low > -0.008, (name, frame, low)
        elif actor == "lintel_sow":
            assert low > -0.008, (name, frame, low)
        elif actor == "plummet_ray":
            assert low > 0.01, (name, frame, low)
        elif actor == "keelseed":
            assert low > -0.008, (name, frame, low)
        elif actor == "escapement_nautilus":
            assert low > 0.01, (name, frame, low)
        elif actor == "pew_auger":
            assert low > -0.008, (name, frame, low)
        elif actor == "vowel_eel":
            assert low > -0.008, (name, frame, low)
        elif actor == "lanternhind":
            assert low > -0.008, (name, frame, low)
        elif actor == "grave_cap":
            assert low > -0.008, (name, frame, low)
        elif actor == "destination_erased":
            assert low > -0.008, (name, frame, low)
        elif actor == "folded_registrar":
            assert low > 0.01, (name, frame, low)
        elif actor == "rope_larva":
            assert low > 0.01, (name, frame, low)
        elif actor == "finger_mice":
            assert low > 0.01, (name, frame, low)
        elif actor == "urn_whisper":
            assert low > 0.01, (name, frame, low)
        elif actor == "choirmaster_without_lungs":
            assert low > 0.01, (name, frame, low)
        elif actor == "exhale_rag":
            # Suspended cloth. The brass weight never touches the floor.
            assert 0.015 < low < 0.99, (name, frame, low)
        elif actor == "river_remembers_backward":
            assert low > 0.01, (name, frame, low)
        elif actor == "marrow_factor":
            assert low > 0.01, (name, frame, low)
        elif actor == "interval_thief":
            assert low > 0.01, (name, frame, low)
        elif actor == "breathless_note":
            # This unvoiced musical mark hangs in the air.
            assert 0.01 < low < 0.82, (name, frame, low)
        elif actor == "wicker_child":
            # This empty reed puppet skips above the mud, even at rest.
            assert 0.01 < low < 0.65, (name, frame, low)
        elif actor == "admiral_of_the_inland_tide":
            assert low > 0.01, (name, frame, low)
        elif actor == "cantor_oss":
            assert low > 0.01, (name, frame, low)
        elif actor == "clasp_burr" and name == "Attack" and 28 <= frame <= 39:
            assert low > 0.023, (name, frame, low)
        elif actor == "meridian_widow":
            assert low > 0.01, (name, frame, low)
        elif actor == "ropewalker":
            assert low > 0.01, (name, frame, low)
        elif actor == "quench_dancer":
            assert low > 0.01, (name, frame, low)
        elif actor == "bootlace_leveret" and name == "Attack" and 29 <= frame <= 39:
            assert low > 0.066, (name, frame, low)
        elif grounded:
            assert low < 0.001, (name, frame, low)
    return {
        b.name: tuple(x for row in b.matrix for x in row) for b in evaluated.pose.bones
    }


def distance(a, b):
    return max(abs(x - y) for x, y in zip(a, b))


for name, count in timings.items():
    edge = []
    clip = clips[name]
    assert abs(clip.frame_range.x) < 1e-4 and abs(clip.frame_range.y - count) < 1e-4, (
        name,
        clip.frame_range[:],
    )
    rig.animation_data.action = clip
    bounds = []
    frames = [sample(i) for i in range(count + 1)]
    assert all(isfinite(x) for f in frames for row in f.values() for x in row), name
    first, last = frames[0], frames[-1]
    if actor == "dune_flask_beetle" and name == "Attack":
        torso = np.array([f["Root"] for f in frames]).reshape(-1, 4, 4)
        assert np.argmin(torso[:, 1, 3]) == 42
        assert torso[42, 1, 3] < -1.06
        assert torso[32, :3, 1] @ torso[0, :3, 1] < -0.91
        assert abs(frames[20]["Tide.-1"][11] - frames[20]["Tide.1"][11]) > 0.08
    if actor == "pew_rail_ram":

        def posed(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        pair = ("Fore.1.Foot", "Hind.-1.Foot", "Fore.-1.Foot", "Hind.1.Foot")
        if name == "Attack":
            draw = posed(pair[0])[:, :3, 3]
            assert draw[14, 1] - draw[0, 1] > 0.238
            assert draw[14, 2] - draw[0, 2] > 0.15
            for n in pair[1:]:
                assert all(distance(f[n], first[n]) < 1e-4 for f in frames[:17])
            assert posed("Root")[:, 1, 3].argmin() == 34
            assert posed("Head")[34, 1, 3] < -1.8
        if name == "Move":
            for n in pair:
                assert np.ptp(posed(n)[:, 2, 3]) > 0.12
    if actor == "bell_dust_bat":

        def wingpath(b):
            return np.array([f[b] for f in frames]).reshape(-1, 4, 4)

        if name in ("Idle", "Move"):
            for s in (-1, 1):
                tip = wingpath(f"Point.0.{s}")
                assert np.ptp(tip[:, 2, 3]) > 0.76
        if name == "Attack":
            root = wingpath("Root")[:, :3, 3]
            assert abs(root[34, 0]) < 0.001 and root[34, 1] < -1.43
            assert root[17, 2] - root[34, 2] > 0.85
            assert wingpath("Jaw")[34, 1, 3] < -1.82
            for s in (-1, 1):
                dust = np.linalg.norm(wingpath(f"Drift.2.{s}")[:, :3, 0], axis=1)
                assert dust[0] < 0.1 and dust[16] > 4.0 and dust[52] < 0.1
        if name == "Yield":
            assert wingpath("Root")[-1, 2, 3] < 0.58

    if actor == "folio_stalker":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for side in [-1, 1]:
            for j in range(2):
                foot = track(f"Leg.{side}.{j}.Foot")
                if name != "Move":
                    assert np.abs(foot - foot[0]).max() < 1e-4
                else:
                    assert np.ptp(foot[:, 2, 3]) > 0.103
            if name == "Attack":
                root = track("Root")
                for i in range(6):
                    page = track(f"Folio.{side}.{i}")
                    hinge = np.linalg.inv(root) @ page
                    assert np.abs(hinge[:, :3, 3] - hinge[0, :3, 3]).max() < 1e-4
                    assert np.abs(hinge[27, :3, :3] - hinge[0, :3, :3]).max() > 0.16
                hook = track(f"Hook.{side}")
                point = np.linalg.inv(hook[0]) @ np.array(
                    [
                        0.995 * np.sin(1.071) + 0.19 * side * np.cos(1.071),
                        -0.995 * np.cos(1.071) + 0.19 * side * np.sin(1.071),
                        0.788,
                        1,
                    ]
                )
                tips = hook @ point
                fwd = tips[:, 0] * np.sin(1.071) - tips[:, 1] * np.cos(1.071)
                x = tips[:, 0] * np.cos(1.071) + tips[:, 1] * np.sin(1.071)
                print("Hook", side, fwd.argmax(), x[42], fwd[42], tips[42, 2])
                assert fwd.argmax() == 42 and abs(fwd[42] - 2.03074) < 0.001
                assert (
                    abs(x[42] - 0.08702 * side) < 0.001 and 0.428 < tips[42, 2] < 0.439
                )

    if actor == "taney_bell":
        silk = np.array(
            [[f[f"Thread.{i}"] for i in range(20)] for f in frames]
        ).reshape(-1, 20, 4, 4)
        axes = np.array(
            [
                np.array(rig.data.bones[f"Thread.{i}"].matrix_local)[:3, :3].T
                @ [0, 0, 0.1]
                for i in range(19)
            ]
        )
        ends = silk[:, :-1, :3, 3] + np.einsum(
            "fijk,ik->fij", silk[:, :-1, :3, :3], axes
        )
        assert np.max(abs(ends - silk[:, 1:, :3, 3])) < 0.0001, np.max(
            abs(ends - silk[:, 1:, :3, 3])
        )
        if name == "Attack":
            assert np.max(abs(silk[36, 10, :3, 3] - [0, -1.62, 1.16])) < 0.002

    if actor == "vellum_spinner":

        def stations(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            # Tarsus local Y points to nib. Planted quills should not skate.
            tarsi = stations(f"Leg.2.{s}.Tarsus")
            feet = (
                tarsi[:, :3, 3]
                + np.linalg.norm([0.423, 0.21, 0.93054]) * tarsi[:, :3, 1]
            )
            if name == "Move":
                assert feet[:, 2].max() > 0.155
                assert np.sum(feet[:, 2] < 0.001) >= 16
            elif name != "Yield":
                assert np.max(np.abs(feet - feet[0])) < 0.0001
        if name == "Attack":
            cord = stations("Snare.8")
            assert abs(cord[33, 0, 3]) < 0.0001 and abs(cord[33, 1, 3] + 2.321) < 0.0001
            assert np.linalg.norm(cord[18, :3, 0]) > 1
            assert np.linalg.norm(cord[53, :3, 0]) < 0.1
            assert stations("Snare.0")[20, 2, 3] > 0.68
            assert stations("Snare.16")[20, 2, 3] > 0.68
    if actor == "ash_ladle_golem":

        def matrices(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        grip = np.linalg.inv(matrices("Scoop.Foot")) @ matrices("Ladle")
        assert abs(grip - grip[0]).max() < 0.0001
        if name == "Attack":
            for s in ("-1", "1"):
                feet = matrices("Leg." + s + ".Foot")
                assert abs(feet - feet[0]).max() < 0.0001
            anchor = matrices("Scoop")[:, :3, 3]
            assert abs(anchor - anchor[0]).max() < 0.0001
            floor, x, depth, height, top = np.array(edge).T
            print("Sweep", np.array(edge)[[23, 38, 45, 52]])
            assert (
                abs(floor[23:32]).max() < 0.001
                and floor[22] > 0.001
                and floor[32] > 0.001
            )
            assert x[38] > 1.03 and abs(x[45]) < 0.19 and x[52] < -0.72
            assert depth[45] > 1.9 and floor[45] > 0.61

    if actor == "ventwing_rook" and name == "Attack":

        def reach(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)[:, :3, 3]

        hood, open_side = reach("Wrist.1"), reach("Wrist.-1")
        head, breast = reach("Head"), reach("Root")
        assert hood[11, 1] < head[11, 1] - 0.2
        assert hood[11, 2] > open_side[11, 2] + 0.25
        assert hood[25, 0] - open_side[25, 0] > 1.3
        assert breast[25, 2] - breast[39, 2] > 0.39
        assert head[:, 1].argmin() == 39 and head[39, 0] < -0.15
        for side in ("1", "-1"):
            foot = "Foot." + side
            assert all(
                distance(f[foot], first[foot]) < 0.0001
                for f in frames[:19] + frames[54:]
            )
    if actor == "flue_siphon" and name == "Attack":
        width, depth, low, high = np.array(bounds).T
        assert width[22] > width[0] * 2.9 and min(low[17:41]) > -0.001
        assert low[28] > 1 and high[28] > 2.58 and depth[40] > 1.89
        for s in ("1", "-1"):
            n = "Leg." + s + ".Foot"
            assert all(distance(frame[n], first[n]) < 0.0001 for frame in frames[:18])
            assert all(
                distance(frame[n], frames[40][n]) < 0.0001 for frame in frames[40:49]
            )

        def lips(s):
            return np.array([x["Lip." + s] for x in frames]).reshape(-1, 4, 4)[:, :3, 3]

        opening = np.linalg.norm(lips("1") - lips("-1"), axis=1)
        assert opening[13] > opening[0] + 0.103
        print(
            "Pipe breadth",
            opening[[0, 13]],
            "Apex",
            high.max(),
            "Touch",
            depth[40],
            width[40],
        )
    if actor == "slag_tapper" and name == "Attack":
        for side, f in [(-1, 18), (1, 35)]:
            hammer = np.array([row[f"Mallet.{side}"] for row in frames]).reshape(
                -1, 4, 4
            )
            assert abs(hammer[f, 0, 3] - side * 0.525) < 0.001
            assert abs(hammer[55, 0, 3] - side * 0.169) < 0.001
            assert (
                abs(hammer[f, 1, 3] + 1.419) < 0.001
                and abs(hammer[55, 1, 3] + 1.5356) < 0.001
            )
            assert max(abs(hammer[[f, 55], 2, 3] - 0.0801)) < 0.001
            assert hammer[46, 2, 3] > 1.3
    moving = {
        bone
        for bone in first
        if max(distance(f[bone], first[bone]) for f in frames) > 0.001
    }
    if actor == "bell_warden":
        assert {"head", "Bell", "Clapper", "hand.L", "hand.R"} <= moving, (name, moving)
        if name in ("Attack", "Victory"):

            def path(label):
                return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

            for parent, child in (("hand.R", "Bell"), ("Bell", "Clapper")):
                rel = np.linalg.inv(path(parent)) @ path(child)
                assert np.ptp(rel[:, :3, :3], axis=0).max() > 0.2
                assert np.ptp(rel[:, :3, 3], axis=0).max() < 1e-4
    else:
        assert "Head" in moving, (name, moving)
    if actor == "bran_lowrush":

        def signed(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            b = signed(f"Forearm.{s}")
            a = signed(f"Cuff.{s}")
            assert np.ptp(np.linalg.inv(b) @ a, axis=0).max() < 0.0001
        if name == "Move":
            feet = [signed(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.358
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(signed(f"Foot.{s}"), axis=0).max() < 0.0001
        for child, parent in [("Order", "Hand.1"), ("Hazel", "Hand.-1")]:
            assert (
                np.ptp(np.linalg.inv(signed(parent)) @ signed(child), axis=0).max()
                < 0.0001
            )
        if name == "Attack":
            tip = (
                signed("Hazel")
                @ np.linalg.inv(np.array(rig.data.bones["Hazel"].matrix_local))
                @ np.array([-0.527, -0.36, 0.210, 1])
            )
            assert np.allclose(tip[48, :3], [0.304, -2.685, 1.739], atol=0.001)
        if name == "Victory":
            assert np.ptp(signed("Order")[:, 2, 3]) > 0.276
            assert (
                np.ptp(np.linalg.inv(signed("Order")) @ signed("Seal"), axis=0).max()
                > 0.461
            )

    if actor == "suvi_brant":

        def witnesses(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Train", "Hand.1", "Hand.-1"} | {
            f"{part}.{i}" for part in ("Tassel", "Band", "Eye") for i in range(4)
        } <= moving
        for s in (-1, 1):
            foot = witnesses(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.141
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
            for part in ("Veil", "Fringe", "Sleeve"):
                assert f"{part}.{s}" in moving
        for i in range(4):
            iris = np.linalg.inv(witnesses("Hand.-1")) @ witnesses(f"Eye.{i}")
            assert 0.009 < np.ptp(iris[:, :3, 3], axis=0).max() < 0.019
            ring = witnesses(f"Band.{i}")
            if name == "Attack":
                mark = ring[:, :3, 3]
                x, z = 2 * (i % 2) - 1, 2 * (i // 2) - 1
                assert mark[:, 1].argmin() == 48
                assert (
                    np.linalg.norm(mark[48] - [0.161 * x, -2.204, 1.177 + 0.113 * z])
                    < 0.001
                )
            else:
                assert (
                    np.ptp(
                        (np.linalg.inv(witnesses("Hand.1")) @ ring)[:, :3, 3], axis=0
                    ).max()
                    < 0.0001
                )
    if actor == "dovet_clove":

        def dovetclove_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Staff", "Fan", "Lens.1", "Lens.6", "Mantle", "Wrap"} <= moving

        def pinned(parent, child):
            local = np.linalg.inv(dovetclove_track(parent)) @ dovetclove_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = dovetclove_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.-1", "Fan")
        pinned("Hand.1", "Staff")
        for i in range(7):
            pinned("Fan", f"Lens.{i}")
        if name == "Attack":
            line = dovetclove_track("Staff")[:, :3, 3]
            assert np.ptp(line[:, 1]) > 0.636
            glass = np.linalg.inv(dovetclove_track("Fan")) @ dovetclove_track("Lens.6")
            assert np.ptp(glass[:, :3, :3], axis=0).max() > 0.41

    if actor == "elspie_mull":

        def elspie_pose(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            grip_length = np.linalg.norm(
                elspie_pose(f"Forearm.{s}")[:, :3, 3]
                - elspie_pose(f"Hand.{s}")[:, :3, 3],
                axis=1,
            )
            assert np.ptp(grip_length) < 0.001
            if name == "Move":
                assert np.ptp(elspie_pose(f"Foot.{s}")[:, 2, 3]) > 0.137
            if name == "Attack":
                assert np.ptp(elspie_pose(f"Foot.{s}"), axis=0).max() < 0.001
        elspieGrip = np.linalg.inv(elspie_pose("Hand.-1")) @ elspie_pose("Conch")
        assert np.ptp(elspieGrip, axis=0)[:3, 3].max() < 0.001
        assert np.ptp(elspieGrip, axis=0)[:3, :3].max() > 0.036
        elspieAir = elspie_pose("Air")
        elspieWave = elspie_pose("Wake")
        elspieMark = np.linalg.norm(elspieWave[:, :3, 0], axis=1)
        if name == "Attack":
            assert np.linalg.norm(elspieAir[63, :3, 3] - [0, -2.113, 0.602]) < 0.001
            assert np.linalg.norm(elspieWave[63, :3, 3] - [0, -2.113, 0.039]) < 0.001
            assert (
                elspieMark[58] < 0.002
                and elspieMark[63] > 0.999
                and elspieMark[81] < 0.002
            )
        else:
            assert elspieMark.max() < 0.002
            assert np.min(elspieAir[:, 2, 3] - elspie_pose("Hand.1")[:, 2, 3]) > 0.068

    if actor == "merek_tin":

        def tin_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(tin_track(f"Forearm.{s}")) @ tin_track(f"Hand.{s}")
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = tin_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Thumb.{s}", f"Apron.{s}"} <= moving
        for parent, child in [("Hand.-1", "Hammer"), ("Hand.1", "Tankard")]:
            grip = np.linalg.inv(tin_track(parent)) @ tin_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        pivot = tin_track("Hammer")
        jaw = (pivot @ np.array([0, 0.336, 0, 1]))[:, :3]
        if name == "Attack":
            assert np.ptp(jaw[:, 1]) > 0.687
            assert 46 <= jaw[:, 1].argmin() <= 53
        assert {
            "Tassel",
            "Pouch",
            "Ration.0",
            "Ration.1",
            "Ration.2",
            "Ration.3",
            "Pleat.1",
            "Pleat.-1",
            "Tankard",
            "Hammer",
        } <= moving

    if actor == "unna_rend":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in [
            "Loop",
            "Plait.1",
            "Tail.1",
            "Lantern",
            "Bundle",
            "Jaw",
            "Eye.1",
            "Ladder",
            "Star",
        ]:
            assert n in moving, n
        if name == "Attack":
            for i in range(6):
                a = track(f"Ice.{i}")
                ix = a[:, 1, 3].argmin()
                print("Rung", ix, a[ix, :3, 3])
                assert (
                    ix == [45, 49, 52, 56, 59, 63][i]
                    and a[ix, 1, 3] < -2.43
                    and abs(a[ix, 0, 3]) < 0.15
                )
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "paul_dornay":

        def signed(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            b = signed(f"Forearm.{s}")
            a = signed(f"Cuff.{s}")
            assert np.ptp(np.linalg.inv(b) @ a, axis=0).max() < 0.0001
        if name == "Move":
            feet = [signed(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.358
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(signed(f"Foot.{s}"), axis=0).max() < 0.0001
        for child, parent in [("Bell", "Hand.1"), ("Clapper", "Hand.-1")]:
            local = np.linalg.inv(signed(parent)) @ signed(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
            if child == "Clapper":
                assert np.ptp(local, axis=0).max() < 0.0001
        if name == "Attack":
            tip = (
                signed("Clapper")
                @ np.linalg.inv(np.array(rig.data.bones["Clapper"].matrix_local))
                @ np.array([-0.506, -0.421, 0.571, 1])
            )
            assert np.allclose(tip[70, :3], [0.184, -2.559, 1.935], atol=0.001)
        if name == "Victory":
            assert np.ptp(signed("Bell")[:, 2, 3]) > 0.341
            assert (
                np.ptp(np.linalg.inv(signed("Bell")) @ signed("Tongue"), axis=0).max()
                > 0.494
            )

            def at(n, x, y, z):
                return (
                    signed(n)
                    @ np.linalg.inv(np.array(rig.data.bones[n].matrix_local))
                    @ np.array([x, y, z, 1])
                )[:, :3]

            hammer = at("Clapper", -0.451, -0.421, 0.586)
            lip = at("Bell", 0.301, -0.299, 0.565)
            assert np.linalg.norm(hammer[118] - lip[118]) < 0.002
            assert min(np.linalg.norm(hammer[i] - lip[i]) for i in (88, 151)) > 0.167

    if actor == "yvette_knot":

        def cords(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Skirt",
            "Shawl",
            "Scissors",
            "Loop",
            "Tail",
            "Call",
            "Hand.1",
            "Hand.-1",
            "Charm.-1",
            "Charm.1",
        } | {f"Thread.{i}" for i in range(11)} <= moving
        for s in (-1, 1):
            foot = cords(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.137
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
            grip = np.linalg.inv(cords(f"Hand.{s}")) @ cords(
                "Thread.0" if s < 0 else "Thread.10"
            )
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        line = np.array([cords(f"Thread.{i}")[:, :3, 3] for i in range(11)])
        assert np.max(np.linalg.norm(np.diff(line, axis=0), axis=2)) < 0.211
        assert (line[5, :, 2] < (line[0, :, 2] + line[-1, :, 2]) * 0.5 - 0.131).all()
        if name == "Attack":
            mark = cords("Call")[:, :3, 3]
            assert mark[:, 1].argmin() == 48
            assert np.linalg.norm(mark[48] - [0, -2.123, 0.981]) < 0.001
    if actor == "porla_jenk":

        def porlajenk_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Answer",
            "Question",
            "Whisper.1",
            "Whisper.-1",
            "Braid.1",
            "Wrap",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(porlajenk_track(parent)) @ porlajenk_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = porlajenk_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.-1", "Answer")
        pinned("Hand.1", "Question")
        if name == "Attack":
            line = porlajenk_track("Answer")[:, :3, 3]
            assert np.ptp(line[:, 1]) > 0.619
            steam = np.linalg.inv(porlajenk_track("Answer")) @ porlajenk_track(
                "Whisper.-1"
            )
            assert (
                np.linalg.norm(steam[:, :3, 3] - steam[0, :3, 3], axis=1).max() > 0.149
            )

    if actor == "corin_wyre":

        def corin_pose(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            grip_length = np.linalg.norm(
                corin_pose(f"Forearm.{s}")[:, :3, 3]
                - corin_pose(f"Hand.{s}")[:, :3, 3],
                axis=1,
            )
            assert np.ptp(grip_length) < 0.001
            if name == "Move":
                assert np.ptp(corin_pose(f"Foot.{s}")[:, 2, 3]) > 0.133
            if name == "Attack":
                assert np.ptp(corin_pose(f"Foot.{s}"), axis=0).max() < 0.001
        corinHand = np.linalg.inv(corin_pose("Hand.-1")) @ corin_pose("Gnomon")
        assert np.ptp(corinHand, axis=0)[:3, 3].max() < 0.001
        assert np.ptp(corinHand, axis=0)[:3, :3].max() > 0.033
        corinWedge = corin_pose("Gnomon") @ np.linalg.inv(
            np.array(rig.data.bones["Gnomon"].matrix_local)
        )
        corinCorner = corinWedge @ [-0.525, -0.294, 0.351, 1]
        assert corinCorner[:, 2].min() > 0.16
        corinSun = corin_pose("Sun")
        beam = np.linalg.norm(corinSun[:, :3, 0], axis=1)
        if name == "Attack":
            assert np.linalg.norm(corinSun[52, :3, 3] - [0, -2.13, 0.056]) < 0.001
            assert beam[45] < 0.002 and beam[52] > 0.999 and beam[69] < 0.002
            assert np.linalg.norm(corinCorner[52, :3] - [-0.239, -1.544, 0.889]) < 0.023
        else:
            assert beam.max() < 0.002

    if actor == "brammel_bow":

        def bow_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(bow_track(f"Forearm.{s}")) @ bow_track(f"Hand.{s}")
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = bow_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Thumb.{s}", f"Apron.{s}"} <= moving
        for parent, child in [("Hand.-1", "Tags"), ("Hand.1", "Blanket")]:
            grip = np.linalg.inv(bow_track(parent)) @ bow_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        pivot = bow_track("Tags")
        jaw = (pivot @ np.array([0, 0.553, 0, 1]))[:, :3]
        if name == "Attack":
            assert np.ptp(jaw[:, 1]) > 0.687
            assert 46 <= jaw[:, 1].argmin() <= 53
        assert {
            "Drape",
            "Garland.0",
            "Garland.1",
            "Garland.2",
            "Cord.1",
            "Cord.-1",
            "Blanket",
            "Tags",
        } <= moving

    if actor == "aster_coldbed":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in [
            "Fob.-1.1",
            "Lavender",
            "Ring.1",
            "Ring.-1",
            "Veil.1",
            "Train.-1",
            "Jaw",
            "Eye.1",
        ]:
            assert n in moving, n
        if name == "Attack":
            for i in range(3):
                a = track(f"House.{i}")
                ix = a[:, 1, 3].argmin()
                print("House", ix, a[ix, :3, 3])
                assert (
                    ix == 48 + i * 6 and abs(a[ix, 0, 3]) < 0.01 and a[ix, 1, 3] < -2.36
                )
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "bree_aspen":

        def signed(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            b = signed(f"Forearm.{s}")
            a = signed(f"Cuff.{s}")
            assert np.ptp(np.linalg.inv(b) @ a, axis=0).max() < 0.0001
        if name == "Move":
            feet = [signed(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.358
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(signed(f"Foot.{s}"), axis=0).max() < 0.0001
        for child, parent in [("Linen", "Hand.1"), ("Shade", "Hand.-1")]:
            assert (
                np.ptp(np.linalg.inv(signed(parent)) @ signed(child), axis=0).max()
                < 0.0001
            )
        if name == "Attack":
            tip = (
                signed("Shade")
                @ np.linalg.inv(np.array(rig.data.bones["Shade"].matrix_local))
                @ np.array([-0.411, -0.427, 2.843, 1])
            )
            assert np.allclose(tip[68, :3], [-0.038, -2.709, 1.548], atol=0.001)
            assert all(
                np.ptp(
                    np.linalg.inv(signed("Vanes")) @ signed(f"Rib.{i}"), axis=0
                ).max()
                > 0.654
                for i in range(12)
            )
        if name == "Victory":
            assert np.ptp(signed("Linen")[:, 0, 3]) > 0.159

    if actor == "keir_tingle":

        def vows(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Coat",
            "Beard",
            "Correction",
            "Quilt.1",
            "Quilt.-1",
            "Hand.1",
            "Hand.-1",
            "Border.1",
            "Border.-1",
        } <= moving
        for s in (-1, 1):
            foot = vows(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.151
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
            edge = np.linalg.inv(vows(f"Quilt.{s}")) @ vows(f"Border.{s}")
            assert np.ptp(edge[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(edge[:, :3, :3], axis=0).max() > 0.089
        if name == "Attack":
            mark = vows("Correction")[:, :3, 3]
            assert mark[:, 1].argmin() == 48
            assert np.linalg.norm(mark[48] - [0, -2.419, 1.31]) < 0.001
            # The mouthpiece travels with the lips from inhale to contact.
            hand = vows("Hand.-1")
            skull = vows("Head")
            length = np.linalg.norm(hand[:, :3, 3] - skull[:, :3, 3], axis=1)
            assert length[34:49].max() < 0.513
        else:
            assert (
                np.ptp(
                    (np.linalg.inv(vows("Hand.-1")) @ vows("Correction"))[:, :3, 3],
                    axis=0,
                ).max()
                < 0.0001
            )
    if actor == "tris_cleary":

        def triscleary_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Kettle",
            "Oar",
            "Bail",
            "Apparition",
            "Bread",
            "Wrap",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(triscleary_track(parent)) @ triscleary_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = triscleary_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.-1", "Oar")
        pinned("Hand.1", "Bail")
        pinned("Bail", "Kettle")
        if name == "Attack":
            line = triscleary_track("Oar")[:, :3, 3]
            assert np.ptp(line[:, 1]) > 0.641
            steam = np.linalg.inv(triscleary_track("Kettle")) @ triscleary_track(
                "Apparition"
            )
            assert (
                np.linalg.norm(steam[:, :3, 3] - steam[0, :3, 3], axis=1).max() > 0.117
            )

    if actor == "odo_thresher":

        def odo_pose(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            grip_length = np.linalg.norm(
                odo_pose(f"Forearm.{s}")[:, :3, 3] - odo_pose(f"Hand.{s}")[:, :3, 3],
                axis=1,
            )
            assert np.ptp(grip_length) < 0.001
            if name == "Move":
                assert np.ptp(odo_pose(f"Foot.{s}")[:, 2, 3]) > 0.133
            if name == "Attack":
                assert np.ptp(odo_pose(f"Foot.{s}"), axis=0).max() < 0.001
            handle = np.linalg.inv(odo_pose(f"Hand.{s}")) @ odo_pose(
                "Teapot" if s > 0 else "Scoop"
            )
            assert np.ptp(handle, axis=0)[:3, 3].max() < 0.001
            assert np.ptp(handle, axis=0)[:3, :3].max() > 0.041
            odoBrew = odo_pose(f"Brew.{s}")
            beam = np.linalg.norm(odoBrew[:, :3, 0], axis=1)
            if name == "Attack":
                j = 41 if s < 0 else 66
                assert (
                    np.linalg.norm(odoBrew[j, :3, 3] - [s * 0.397, -2.149, 0.041])
                    < 0.001
                )
                assert beam[j - 7] < 0.002 and beam[j] > 0.999 and beam[j + 15] < 0.002
                assert odo_pose(f"Hand.{s}")[j, 1, 3] < -0.79
                odoUtensil = "Scoop" if s < 0 else "Teapot"
                odoCast = odo_pose(odoUtensil)[j] @ np.linalg.inv(
                    np.array(rig.data.bones[odoUtensil].matrix_local)
                )
                odoSource = odoCast @ (
                    [-0.455, -0.584, 1.742, 1] if s < 0 else [0.923, -0.476, 1.051, 1]
                )
                assert (
                    np.linalg.norm(
                        odoSource[:3]
                        - ([-0.392, -1.247, 1.24] if s < 0 else [0.573, -1.061, 1.076])
                    )
                    < 0.024
                )
            else:
                assert beam.max() < 0.002
        odoKettle = odo_pose("Teapot") @ np.linalg.inv(
            np.array(rig.data.bones["Teapot"].matrix_local)
        )
        assert (
            odoKettle[:, 2, 3]
            + 0.62 * odoKettle[:, 2, 0]
            - 0.48 * odoKettle[:, 2, 1]
            + 0.713 * odoKettle[:, 2, 2]
        ).min() > 0.103

    if actor == "derrick_bale":

        def bale_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(bale_track(f"Forearm.{s}")) @ bale_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = bale_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Thumb.{s}", f"Apron.{s}"} <= moving
        for parent, child in [("Hand.-1", "Latch"), ("Hand.1", "Skiff")]:
            grip = np.linalg.inv(bale_track(parent)) @ bale_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        pivot = bale_track("Latch")
        jaw = (pivot @ np.array([0, 0.501, 0, 1]))[:, :3]
        if name == "Attack":
            assert np.ptp(jaw[:, 1]) > 0.687
            assert 46 <= jaw[:, 1].argmin() <= 53
        assert {
            "Key.0",
            "Key.1",
            "Key.2",
            "Key.3",
            "Lock.1",
            "Lock.-1",
            "Cap",
            "Skiff",
            "Latch",
        } <= moving

    if actor == "ferris_noon":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in [
            "Cord",
            "Marigold",
            "Tongs",
            "Curl.1",
            "End.-1",
            "Creel",
            "Jaw",
            "Eye.1",
            "Cape.1",
            "Edge.1",
            "Card.6",
        ]:
            assert n in moving, n
        if name == "Attack":
            for i in (0, 6, 12):
                a = track(f"Ember.{i}")
                ix = a[:, 1, 3].argmin()
                print("Spark", ix, a[ix, :3, 3])
                assert ix == 50 + i * 5 // 6 and a[ix, 1, 3] < (
                    -2.80 if i == 6 else -2.57
                )
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "ilva_garth":

        def signed(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            b = signed(f"Forearm.{s}")
            a = signed(f"Cuff.{s}")
            assert np.ptp(np.linalg.inv(b) @ a, axis=0).max() < 0.0001
        if name == "Move":
            feet = [signed(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.358
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(signed(f"Foot.{s}"), axis=0).max() < 0.0001
        for child, parent in [("Gauge", "Hand.1"), ("Hook", "Hand.-1")]:
            assert (
                np.ptp(np.linalg.inv(signed(parent)) @ signed(child), axis=0).max()
                < 0.0001
            )
        if name == "Attack":
            tip = (
                signed("Hook")
                @ np.linalg.inv(np.array(rig.data.bones["Hook"].matrix_local))
                @ np.array([-0.451, -0.387, 0.242, 1])
            )
            assert np.allclose(tip[66, :3], [0.193, -2.713, 1.805], atol=0.001)
        if name == "Victory":
            assert (
                np.ptp(np.linalg.inv(signed("Gauge")) @ signed("Spokes"), axis=0).max()
                > 1.781
            )
            assert np.ptp(signed("Gauge")[:, 0, 3]) > 0.159

    if actor == "marn_bodkin":

        def wake(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Coat",
            "Tuft.1",
            "Tuft.-1",
            "Stool",
            "Penny",
            "Hand.1",
            "Hand.-1",
            "Lace",
            "Corner",
        } <= moving
        for s in (-1, 1):
            foot = wake(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.151
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
        for base, part in (("Hand.1", "Stool"), ("Lace", "Corner")):
            grip = np.linalg.inv(wake(base)) @ wake(part)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(grip[:, :3, :3], axis=0).max() > 0.071
        if name == "Attack":
            mark = wake("Penny")[:, :3, 3]
            assert mark[:, 1].argmin() == 48
            assert np.linalg.norm(mark[48] - [0, -2.144, 1.339]) < 0.001
        else:
            assert (
                np.ptp(
                    (np.linalg.inv(wake("Hand.-1")) @ wake("Penny"))[:, :3, 3], axis=0
                ).max()
                < 0.0001
            )
    if actor == "ross_farthing":

        def rossfarthing_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Siphon", "Drain", "Flask", "Home", "Wick", "Wrap"} <= moving

        def pinned(parent, child):
            local = np.linalg.inv(rossfarthing_track(parent)) @ rossfarthing_track(
                child
            )
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = rossfarthing_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.-1", "Flask")
        pinned("Hand.1", "Siphon")
        pinned("Flask", "Home")
        if name == "Attack":
            line = rossfarthing_track("Siphon")[:, :3, 3]
            assert np.ptp(line[:, 1]) > 0.661
            drop = np.linalg.inv(rossfarthing_track("Siphon")) @ rossfarthing_track(
                "Drain"
            )
            assert np.linalg.norm(drop[:, :3, 3] - drop[0, :3, 3], axis=1).max() > 0.281

    if actor == "gailen_fitz":

        def gailen_pose(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            grip_length = np.linalg.norm(
                gailen_pose(f"Forearm.{s}")[:, :3, 3]
                - gailen_pose(f"Hand.{s}")[:, :3, 3],
                axis=1,
            )
            assert np.ptp(grip_length) < 0.001
            if name == "Move":
                assert np.ptp(gailen_pose(f"Foot.{s}")[:, 2, 3]) > 0.133
            if name == "Attack":
                assert np.ptp(gailen_pose(f"Foot.{s}"), axis=0).max() < 0.001
            handle = np.linalg.inv(gailen_pose(f"Hand.{s}")) @ gailen_pose(f"Chain.{s}")
            assert np.ptp(handle, axis=0)[:3, 3].max() < 0.001
            assert np.ptp(handle, axis=0)[:3, :3].max() > 0.041
        gailenLight = gailen_pose("East")
        beam = np.linalg.norm(gailenLight[:, :3, 0], axis=1)
        if name == "Attack":
            assert np.linalg.norm(gailenLight[54, :3, 3] - [0, -2.116, 0.044]) < 0.001
            assert beam[46] < 0.002 and beam[54] > 0.999 and beam[73] < 0.002
            assert np.ptp(gailen_pose("Pane")[:, 1, 3]) > 0.19
            assert np.ptp(gailen_pose("Hand.1")[:, 2, 3]) > 0.336
        else:
            assert beam.max() < 0.002

    if actor == "coryn_flint":

        def flint_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(flint_track(f"Forearm.{s}")) @ flint_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = flint_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Thumb.{s}", f"Apron.{s}"} <= moving
        for parent, child in [("Hand.-1", "Pitcher"), ("Hand.1", "Porcelain")]:
            grip = np.linalg.inv(flint_track(parent)) @ flint_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        pivot = flint_track("Pitcher")
        jaw = (pivot @ np.array([0, 0.592, 0, 1]))[:, :3]
        if name == "Attack":
            assert np.ptp(jaw[:, 1]) > 0.687
            assert 46 <= jaw[:, 1].argmin() <= 53
        assert {
            "Rain",
            "Vessel.0",
            "Vessel.1",
            "Vessel.2",
            "Vessel.3",
            "Flask.1",
            "Flask.-1",
            "Fringe.1",
            "Fringe.-1",
            "Porcelain",
            "Pitcher",
        } <= moving

    if actor == "skalt_bolt":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in [
            "Shell",
            "Plane",
            "Knot.1",
            "Lock.1",
            "End.-1",
            "Upper",
            "Jaw",
            "Eye.1",
            "Cape.1",
            "Hem.1",
            "Sheet",
            "Seventh",
        ]:
            assert n in moving, n
        if name == "Attack":
            a = track("Seventh")
            ix = a[:, 1, 3].argmin()
            print("Berth", ix, a[ix, :3, 3])
            assert 52 <= ix <= 55 and abs(a[ix, 0, 3]) < 0.08 and a[ix, 1, 3] < -1.93
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "junie_hasp":

        def signed(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            b = signed(f"Forearm.{s}")
            a = signed(f"Cuff.{s}")
            assert np.ptp(np.linalg.inv(b) @ a, axis=0).max() < 0.0001
        if name == "Move":
            feet = [signed(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.358
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(signed(f"Foot.{s}"), axis=0).max() < 0.0001
        for child, parent in [("Cistern", "Hand.1"), ("Graft", "Hand.-1")]:
            assert (
                np.ptp(np.linalg.inv(signed(parent)) @ signed(child), axis=0).max()
                < 0.0001
            )
        if name == "Attack":
            tip = (
                signed("Graft")
                @ np.linalg.inv(np.array(rig.data.bones["Graft"].matrix_local))
                @ np.array([-0.558, -0.366, 0.236, 1])
            )
            assert np.allclose(tip[58, :3], [0.229, -2.767, 1.959], atol=0.001)
        if name == "Victory":
            assert all(
                np.ptp(
                    np.linalg.inv(signed("Cistern")) @ signed(f"Sapling.{i}"), axis=0
                ).max()
                > 0.191
                for i in range(6)
            )
            assert np.ptp(signed("Cistern")[:, 0, 3]) > 0.159

    if actor == "jackel_vint":

        def bench(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Robe",
            "Office",
            "Sail",
            "Lamp",
            "Whale oil",
            "Hand.1",
            "Hand.-1",
        } | {f"Hull.{j}" for j in range(3)} <= moving
        for s in (-1, 1):
            foot = bench(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.143
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
            assert f"Beard.{s}" in moving
        for base, part in (
            ("Hull.1", "Sail"),
            ("Hand.-1", "Lamp"),
            ("Lamp", "Whale oil"),
        ):
            joint = np.linalg.inv(bench(base)) @ bench(part)
            assert np.ptp(joint[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(joint[:, :3, :3], axis=0).max() > 0.074
        for j in (-1, 0, 1):
            hull = bench(f"Hull.{j+1}")
            if name == "Attack":
                end = hull[:, :3, 3]
                assert end[:, 1].argmin() == 48
                assert (
                    np.linalg.norm(
                        end[48]
                        - [j * 0.259, -2.217 + 0.071 * abs(j), 1.017 + 0.061 * abs(j)]
                    )
                    < 0.001
                )
            else:
                assert (
                    np.ptp(
                        (np.linalg.inv(bench("Hand.1")) @ hull)[:, :3, 3], axis=0
                    ).max()
                    < 0.0001
                )
    if actor == "trema_vail":

        def tremavail_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Ship", "Pole", "Grip", "Lantern", "Veil.1", "Wrap"} <= moving

        def pinned(parent, child):
            local = np.linalg.inv(tremavail_track(parent)) @ tremavail_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = tremavail_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.-1", "Pole")
        pinned("Hand.1", "Grip")
        pinned("Grip", "Lantern")
        pinned("Lantern", "Ship")
        if name == "Attack":
            line = tremavail_track("Pole")[:, :3, 3]
            assert np.ptp(line[:, 1]) > 0.612

    if actor == "emmie_hobnail":

        def emmie_pose(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            grip_length = np.linalg.norm(
                emmie_pose(f"Forearm.{s}")[:, :3, 3]
                - emmie_pose(f"Hand.{s}")[:, :3, 3],
                axis=1,
            )
            assert np.ptp(grip_length) < 0.001
            if name == "Move":
                assert np.ptp(emmie_pose(f"Foot.{s}")[:, 2, 3]) > 0.136
            if name == "Attack":
                assert np.ptp(emmie_pose(f"Foot.{s}"), axis=0).max() < 0.001
            handle = np.linalg.inv(emmie_pose(f"Hand.{s}")) @ emmie_pose(
                "Forks" if s > 0 else "Spoon"
            )
            assert np.ptp(handle, axis=0)[:3, 3].max() < 0.001
            assert np.ptp(handle, axis=0)[:3, :3].max() > 0.041
        for j, f in enumerate(range(44, 69, 12)):
            tine = np.linalg.inv(emmie_pose("Forks")) @ emmie_pose(f"Tine.{j}")
            assert np.ptp(tine[:, :3, 3], axis=0).max() < 0.001
            glow = emmie_pose(f"Chime.{j}")
            spark = np.linalg.norm(glow[:, :3, 0], axis=1)
            if name == "Attack":
                assert np.linalg.norm(glow[f, :3, 3] - [0, -2.153, 0.039]) < 0.001
                assert (
                    spark[f - 5] < 0.002 and spark[f] > 0.999 and spark[f + 11] < 0.002
                )
                assert np.trace((np.linalg.inv(tine[0]) @ tine[f])[:3, :3]) < 2.489
            else:
                assert spark.max() < 0.002

    if actor == "hester_morrel":

        def morrel_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(morrel_track(f"Forearm.{s}")) @ morrel_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = morrel_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Thumb.{s}", f"Apron.{s}"} <= moving
        for parent, child in [("Hand.-1", "Saw"), ("Hand.1", "Fruit")]:
            grip = np.linalg.inv(morrel_track(parent)) @ morrel_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        pivot = morrel_track("Saw")
        jaw = (pivot @ np.array([0, 0.237, 0, 1]))[:, :3]
        if name == "Attack":
            assert np.ptp(jaw[:, 1]) > 0.687
            assert 46 <= jaw[:, 1].argmin() <= 53
        assert {
            "Sap",
            "Key",
            "Taster.0",
            "Taster.1",
            "Taster.2",
            "Taster.3",
            "Rootlet.1",
            "Rootlet.-1",
            "Petal.1",
            "Petal.-1",
            "Fruit",
            "Saw",
        } <= moving

    if actor == "burt_flet":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in [
            "Ring",
            "Knock.1.2",
            "Spare",
            "Whisker.1",
            "Fob.1",
            "Jaw",
            "Eye.1",
            "Lion",
            "Growl",
        ]:
            assert n in moving, n
        if name == "Attack":
            a = track("Lion")
            for f in (0, 45):
                ix = f + a[f : f + 41, 1, 3].argmin()
                print("Knock", ix, a[ix, :3, 3])
                assert (
                    ix == (36 if f == 0 else 62)
                    and abs(a[ix, 0, 3]) < 0.115
                    and a[ix, 1, 3] < (-1.07 if not f else -1.24)
                )
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "elsin_cresset":

        def signed(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            b = signed(f"Forearm.{s}")
            a = signed(f"Cuff.{s}")
            assert np.ptp(np.linalg.inv(b) @ a, axis=0).max() < 0.0001
        if name == "Move":
            feet = [signed(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.358
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(signed(f"Foot.{s}"), axis=0).max() < 0.0001
        for child, parent in [("Lantern", "Hand.1"), ("Rake", "Hand.-1")]:
            local = np.linalg.inv(signed(parent)) @ signed(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
            if child == "Rake":
                assert np.ptp(local, axis=0).max() < 0.0001
        if name == "Attack":
            tip = (
                signed("Rake")
                @ np.linalg.inv(np.array(rig.data.bones["Rake"].matrix_local))
                @ np.array([-0.614, -0.414, 0.231, 1])
            )
            assert np.allclose(tip[78, :3], [0.073, -2.96, 1.996], atol=0.001)
        if name == "Victory":
            assert np.ptp(signed("Lantern")[:, 2, 3]) > 0.291

    if actor == "balin_fluke":

        def haul(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Coat", "Scarf", "Padlock", "Hand.1", "Hand.-1"} | {
            f"Chain.{i}" for i in range(12)
        } <= moving
        for s in (-1, 1):
            foot = haul(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.141
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
            for part in ("Whisker", "Lapels"):
                assert f"{part}.{s}" in moving
        grip = np.linalg.inv(haul("Hand.1")) @ haul("Chain.0")
        assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        for j in range(11):
            dist = haul(f"Chain.{j}")[:, :3, 3] - haul(f"Chain.{j+1}")[:, :3, 3]
            assert np.max(np.abs(np.linalg.norm(dist, axis=1) - 0.091)) < 0.0001
        end = haul("Chain.11")[:, :3, 3]
        assert end[:, 2].min() > 0.063
        if name == "Attack":
            assert end[:, 1].argmin() == 48
            assert np.linalg.norm(end[48] - [0, -2.036, 0.927]) < 0.001
    if actor == "dessa_cawl":

        def dessacawl_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Bill",
            "Folio",
            "Copy",
            "Ghost",
            "Quill",
            "Wing.1",
            "Wing.-1",
            "Strap",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(dessacawl_track(parent)) @ dessacawl_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = dessacawl_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.-1", "Folio")
        pinned("Hand.1", "Strap")
        pinned("Strap", "Copy")
        pinned("Ghost", "Quill")
        if name == "Attack":
            ink = np.linalg.inv(dessacawl_track("Folio")) @ dessacawl_track("Ghost")
            assert np.linalg.norm(ink[:, :3, 3] - ink[0, :3, 3], axis=1).max() > 0.109

    if actor == "cormac_muirfin":

        def cormac_pose(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            grip_length = np.linalg.norm(
                cormac_pose(f"Forearm.{s}")[:, :3, 3]
                - cormac_pose(f"Hand.{s}")[:, :3, 3],
                axis=1,
            )
            assert np.ptp(grip_length) < 0.001
            if name == "Move":
                assert np.ptp(cormac_pose(f"Foot.{s}")[:, 2, 3]) > 0.137
            if name == "Attack":
                assert np.ptp(cormac_pose(f"Foot.{s}"), axis=0).max() < 0.001
            handle = np.linalg.inv(cormac_pose(f"Hand.{s}")) @ cormac_pose(
                "Band" if s > 0 else "Line"
            )
            assert np.ptp(handle, axis=0)[:3, 3].max() < 0.001
            assert np.ptp(handle, axis=0)[:3, :3].max() > 0.041
        tide = cormac_pose("Tide")
        foam = np.linalg.norm(tide[:, :3, 0], axis=1)
        if name == "Attack":
            assert np.linalg.norm(tide[56, :3, 3] - [0, -2.072, 0.046]) < 0.001
            assert foam[48] < 0.002 and foam[56] > 0.999 and foam[74] < 0.002
            assert cormac_pose("Band")[56, 1, 3] < -0.976
            assert abs(cormac_pose("Band")[56, 0, 3]) < 0.036
            bill = np.linalg.inv(cormac_pose("Head")) @ cormac_pose("Mandible")
            assert np.ptp(bill[:, :3, :3], axis=0).max() > 0.239
        else:
            assert foam.max() < 0.002

    if actor == "ruth_sandlace":

        def sandlace_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(sandlace_track(f"Forearm.{s}")) @ sandlace_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = sandlace_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Thumb.{s}", f"Apron.{s}"} <= moving
        for parent, child in [("Hand.-1", "Driftwood"), ("Hand.1", "Mobile")]:
            grip = np.linalg.inv(sandlace_track(parent)) @ sandlace_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        pivot = sandlace_track("Driftwood")
        jaw = (pivot @ np.array([0, 0.563, 0, 1]))[:, :3]
        if name == "Attack":
            assert np.ptp(jaw[:, 1]) > 0.687
            assert 46 <= jaw[:, 1].argmin() <= 53
        assert {
            "Sling",
            "Chin",
            "Tail.0",
            "Tail.1",
            "Tail.2",
            "Tail.3",
            "Shell.0",
            "Shell.1",
            "Shell.2",
            "Shell.3",
            "Shell.4",
            "Ear.1",
            "Ear.-1",
            "Mobile",
            "Driftwood",
        } <= moving

    if actor == "nim_tremain":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in [
            "Ring",
            "Knot",
            "Tail",
            "Twin",
            "Rope",
            "Jaw",
            "Eye.1",
            "Plume.1",
            "Buoy",
            "Clapper",
            "Flame",
        ]:
            assert n in moving, n
        if name == "Attack":
            for i in range(2):
                a = track(f"Echo.{i}")
                print(
                    "Pulse",
                    i,
                    a[:, 1, 3].min(),
                    a[:, 1, 3].argmin(),
                    a[a[:, 1, 3].argmin(), :3, 3],
                )
                assert (
                    a[:, 1, 3].argmin() == [52, 64][i]
                    and a[:, 1, 3].min() < -2.65
                    and abs(a[a[:, 1, 3].argmin(), 0, 3]) < 0.02
                )
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "enid_cosh":

        def signed(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            b = signed(f"Forearm.{s}")
            a = signed(f"Cuff.{s}")
            assert np.ptp(np.linalg.inv(b) @ a, axis=0).max() < 0.0001
        if name == "Move":
            feet = [signed(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.358
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(signed(f"Foot.{s}"), axis=0).max() < 0.0001
        for child, parent in [("Spool", "Hand.1"), ("Parcel", "Hand.-1")]:
            assert (
                np.ptp(np.linalg.inv(signed(parent)) @ signed(child), axis=0).max()
                < 0.0001
            )
        if name == "Attack":
            tip = (
                signed("Spool")
                @ np.linalg.inv(np.array(rig.data.bones["Spool"].matrix_local))
                @ np.array([0.477, -0.326, 1.014, 1])
            )
            assert np.allclose(tip[52, :3], [0.129, -1.9, 1.703], atol=0.001)
        if name == "Victory":
            assert (
                np.ptp(
                    np.linalg.norm(
                        signed("Spool")[:, :3, 3] - signed("Parcel")[:, :3, 3], axis=1
                    )
                )
                > 0.271
            )
            assert np.ptp(signed("Spool")[:, 0, 3]) > 0.159

    if actor == "cale_pinner":

        def steps(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Chest",
            "Tunic",
            "Bonnet",
            "Thread",
            "Plan",
            "Reel",
            "Hand.1",
            "Hand.-1",
        } | {f"Last.{i}" for i in range(4)} <= moving
        for s in (-1, 1):
            foot = steps(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.138
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
        spool = np.linalg.inv(steps("Hand.1")) @ steps("Reel")
        assert np.ptp(spool[:, :3, 3], axis=0).max() < 0.0001
        assert np.ptp(spool[:, :3, :3], axis=0).max() > 1.17
        if name == "Attack":
            mark = steps("Plan")[:, :3, 3]
            assert mark[:, 1].argmin() == 48
            assert np.linalg.norm(mark[48] - [0, -2.231, 1.124]) < 0.001
        else:
            assert (
                np.ptp(
                    (np.linalg.inv(steps("Hand.-1")) @ steps("Plan"))[:, :3, 3], axis=0
                ).max()
                < 0.0001
            )
    if actor == "lys_buckle":

        def lysbuckle_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Hanger",
            "Gown",
            "Slipper",
            "Mantle",
            "Pins",
            "Sleeve.1",
            "Sleeve.-1",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(lysbuckle_track(parent)) @ lysbuckle_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = lysbuckle_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.-1", "Hanger")
        pinned("Hand.1", "Slipper")
        pinned("Hanger", "Gown")
        pinned("Head", "Pins")
        if name == "Attack":
            show = np.linalg.inv(lysbuckle_track("Sleeve.1")) @ lysbuckle_track(
                "Sleeve.-1"
            )
            assert np.ptp(show[:, 0, 0]) > 0.43

    if actor == "cantor_spite":

        def cantor_pose(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            grip_length = np.linalg.norm(
                cantor_pose(f"Forearm.{s}")[:, :3, 3]
                - cantor_pose(f"Hand.{s}")[:, :3, 3],
                axis=1,
            )
            assert np.ptp(grip_length) < 0.001
            if name == "Move":
                assert np.ptp(cantor_pose(f"Foot.{s}")[:, 2, 3]) > 0.107
            if name == "Attack":
                assert np.ptp(cantor_pose(f"Foot.{s}"), axis=0).max() < 0.001
            handle = np.linalg.inv(cantor_pose(f"Hand.{s}")) @ cantor_pose(
                "Baton" if s > 0 else "Glass"
            )
            assert np.ptp(handle, axis=0)[:3, 3].max() < 0.001
            assert np.ptp(handle, axis=0)[:3, :3].max() > 0.041
        throat = np.linalg.inv(cantor_pose("Head")) @ cantor_pose("Chins")
        for j, f in enumerate(range(40, 71, 15)):
            vow = cantor_pose(f"Vow.{j}")
            fire = np.linalg.norm(vow[:, :3, 0], axis=1)
            if name == "Attack":
                assert (
                    np.linalg.norm(
                        vow[f, :3, 3] - [[-0.416, 0.416, 0][j], -2.173, 0.046]
                    )
                    < 0.001
                )
                assert fire[f - 6] < 0.002 and fire[f] > 0.999 and fire[f + 14] < 0.002
                assert np.linalg.norm(throat[f, :3, 3] - throat[0, :3, 3]) > 0.012
            else:
                assert fire.max() < 0.002

    if actor == "malda_knock":

        def knock_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(knock_track(f"Forearm.{s}")) @ knock_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = knock_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Thumb.{s}", f"Apron.{s}"} <= moving
        for parent, child in [("Hand.-1", "Arch"), ("Hand.1", "Bouquet")]:
            grip = np.linalg.inv(knock_track(parent)) @ knock_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        pivot = knock_track("Arch")
        jaw = (pivot @ np.array([0, 0.667, 0, 1]))[:, :3]
        if name == "Attack":
            assert np.ptp(jaw[:, 1]) > 0.687
            assert 46 <= jaw[:, 1].argmin() <= 53
        assert {
            "Keystone",
            "Ninth",
            "Ribbon",
            "Veil.1",
            "Veil.-1",
            "Train.1",
            "Train.-1",
            "Bouquet",
            "Arch",
        } <= moving

    if actor == "verret_the_slim":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in [
            "Beard",
            "Watch.2",
            "Keep",
            "Belfry",
            "Mouth",
            "Trowel",
            "Jaw",
            "Eye.1",
            "Rule",
        ]:
            assert n in moving, n
        if name == "Attack":
            for i in range(3):
                a = track(f"Stone.{i}")
                print(
                    "Fall",
                    i,
                    a[:, 1, 3].min(),
                    a[:, 1, 3].argmin(),
                    a[a[:, 1, 3].argmin(), :3, 3],
                )
                assert (
                    a[:, 1, 3].argmin() == [47, 55, 64][i]
                    and a[:, 1, 3].min() < -2.37
                    and abs(a[a[:, 1, 3].argmin(), 0, 3]) < 0.04
                )
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "harra_twelve":

        def signed(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            b = signed(f"Forearm.{s}")
            a = signed(f"Cuff.{s}")
            assert np.ptp(np.linalg.inv(b) @ a, axis=0).max() < 0.0001
        if name == "Move":
            feet = [signed(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.358
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(signed(f"Foot.{s}"), axis=0).max() < 0.0001
        for child, parent in [("Casket", "Hand.1"), ("Signer", "Hand.-1")]:
            assert (
                np.ptp(np.linalg.inv(signed(parent)) @ signed(child), axis=0).max()
                < 0.0001
            )
        if name == "Attack":
            tip = (
                signed("Signer")
                @ np.linalg.inv(np.array(rig.data.bones["Signer"].matrix_local))
                @ np.array([-0.559, -0.384, 0.229, 1])
            )
            assert np.allclose(tip[64, :3], [0.158, -2.506, 1.866], atol=0.001)
        if name == "Victory":
            assert np.ptp(signed("Casket")[:, 0, 3]) > 0.159

    if actor == "lysanne_chip":

        def ray(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Chest", "Gown", "Dawn", "Hand.1", "Hand.-1"} | {
            f"Count.{i}" for i in range(11)
        } <= moving
        for s in (-1, 1):
            foot = ray(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.132
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
            for part in ("Cape", "Cuff", "Sun"):
                assert f"{part}.{s}" in moving
        for i in range(3):
            orbit = np.linalg.inv(ray("Hand.1")) @ ray(f"Orbit.{i}")
            assert np.ptp(orbit[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(orbit[:, :3, :3], axis=0).max() > 0.65
        assert (
            np.ptp(
                (np.linalg.inv(ray("Hand.-1")) @ ray("Count.3"))[:, :3, 3], axis=0
            ).max()
            > 0.017
        )
        if name == "Attack":
            mark = ray("Dawn")[:, :3, 3]
            assert mark[:, 1].argmin() == 48
            assert np.linalg.norm(mark[48] - [0, -2.191, 1.182]) < 0.001
    if actor == "ansel_pry":

        def anselpry_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Pole",
            "Chestbox",
            "Letter",
            "Tie",
            "Slipper",
            "Clog",
            "Satchel",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(anselpry_track(parent)) @ anselpry_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = anselpry_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.-1", "Pole")
        pinned("Hand.1", "Tie")
        pinned("Tie", "Slipper")
        pinned("Tie", "Clog")
        pinned("Chest", "Chestbox")
        if name == "Attack":
            step = np.linalg.inv(anselpry_track("Slipper")) @ anselpry_track("Clog")
            assert np.ptp(step[:, 0, 0]) > 0.129

    if actor == "rowan_glass":

        def rowan_pose(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            grip_length = np.linalg.norm(
                rowan_pose(f"Forearm.{s}")[:, :3, 3]
                - rowan_pose(f"Hand.{s}")[:, :3, 3],
                axis=1,
            )
            assert np.ptp(grip_length) < 0.001
            if name == "Move":
                assert np.ptp(rowan_pose(f"Foot.{s}")[:, 2, 3]) > 0.133
            if name == "Attack":
                assert np.ptp(rowan_pose(f"Foot.{s}"), axis=0).max() < 0.001
            handle = np.linalg.inv(rowan_pose(f"Hand.{s}")) @ rowan_pose(
                "Rod" if s > 0 else "Strap"
            )
            assert np.ptp(handle, axis=0)[:3, 3].max() < 0.001
            assert np.ptp(handle, axis=0)[:3, :3].max() > 0.041
        rowanStaff = rowan_pose("Rod")
        rowanTurn = rowanStaff @ np.linalg.inv(
            np.array(rig.data.bones["Rod"].matrix_local)
        )
        rowanTip = rowanStaff[:, :3, 3] - 1.355 * rowanTurn[:, :3, 2]
        assert rowanTip[:, 2].min() > 0.005
        north = rowan_pose("North")
        beam = np.linalg.norm(north[:, :3, 0], axis=1)
        if name == "Attack":
            assert np.linalg.norm(north[54, :3, 3] - [0, -2.116, 0.044]) < 0.001
            assert beam[46] < 0.002 and beam[54] > 0.999 and beam[73] < 0.002
            needle = rowan_pose("Needle") @ np.linalg.inv(
                np.array(rig.data.bones["Needle"].matrix_local)
            )
            assert np.linalg.norm(needle[54, :3, 2] - [0, 0, 1]) < 0.001
            assert rowan_pose("Needle")[54, 1, 3] < -0.994
        else:
            assert beam.max() < 0.002

    if actor == "mateo_spelt":

        def spelt_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(spelt_track(f"Forearm.{s}")) @ spelt_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = spelt_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Thumb.{s}", f"Apron.{s}"} <= moving
        for parent, child in [("Hand.-1", "Mallet"), ("Hand.1", "Spout")]:
            grip = np.linalg.inv(spelt_track(parent)) @ spelt_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        pivot = spelt_track("Mallet")
        jaw = (pivot @ np.array([0, 0.442, 0, 1]))[:, :3]
        if name == "Attack":
            assert np.ptp(jaw[:, 1]) > 0.687
            assert 46 <= jaw[:, 1].argmin() <= 53
        assert {
            "Water",
            "Plait.-1",
            "Plait.0",
            "Plait.1",
            "Chisel.1",
            "Chisel.-1",
            "Bob",
            "Spout",
            "Mallet",
        } <= moving

    if actor == "alma_grieve":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in ["Samples", "Knot", "Tail", "Mallet", "Jaw", "Eye.1", "Door"]:
            assert n in moving, n
        if name == "Attack":
            for i in range(6):
                a = track(f"Latch.{i}")
                print(
                    "Latch",
                    i,
                    a[:, 1, 3].min(),
                    a[:, 1, 3].argmin(),
                    a[a[:, 1, 3].argmin(), :3, 3],
                )
                assert a[:, 1, 3].argmin() == [52, 53, 55, 56, 57, 58][i] and a[
                    :, 1, 3
                ].min() < (-2.23 if i == 2 else -2.04)
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "osa_kemp":

        def signed(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            b = signed(f"Forearm.{s}")
            a = signed(f"Cuff.{s}")
            assert np.ptp(np.linalg.inv(b) @ a, axis=0).max() < 0.0001
        if name == "Move":
            feet = [signed(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.358
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(signed(f"Foot.{s}"), axis=0).max() < 0.0001
        for child, parent in [("Leech", "Hand.1"), ("Willow", "Hand.-1")]:
            local = np.linalg.inv(signed(parent)) @ signed(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
            if child == "Willow":
                assert np.ptp(local, axis=0).max() < 0.0001
        if name == "Attack":
            tip = (
                signed("Willow")
                @ np.linalg.inv(np.array(rig.data.bones["Willow"].matrix_local))
                @ np.array([-0.476118, -0.413799, 0.193, 1])
            )
            assert np.allclose(tip[72, :3], [0.362, -2.676, 1.442], atol=0.001)
        if name == "Victory":
            assert (
                np.ptp(np.linalg.inv(signed("Leech")) @ signed("Tooth"), axis=0).max()
                > 0.451
            )

    if actor == "merrick_gull":

        def dusk(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Note",
            "Rook",
            "Peck",
            "Fan",
            "Purse",
            "Coat",
            "Hand.1",
            "Hand.-1",
        } | {f"Bell.{j}" for j in range(5)} <= moving
        for s in (-1, 1):
            foot = dusk(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.16
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
            for part in ("Lock", "Scarf", "Tail", "Wing", "Flight"):
                assert f"{part}.{s}" in moving
            primary = np.linalg.inv(dusk(f"Wing.{s}")) @ dusk(f"Flight.{s}")
            assert np.ptp(primary[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(primary[:, :3, :3], axis=0).max() > 0.183
        perch = np.linalg.inv(dusk("Hand.1")) @ dusk("Rook")
        assert np.ptp(perch[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            mark = dusk("Note")[:, :3, 3]
            assert mark[:, 1].argmin() == 48
            assert np.linalg.norm(mark[48] - [0, -2.209, 1.451]) < 0.001
    if actor == "lewin_spall":

        def lewinspall_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Wheel",
            "Rasp",
            "Axle",
            "Cap",
            "Hopper",
            "Flour",
            "Loaf",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(lewinspall_track(parent)) @ lewinspall_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = lewinspall_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.-1", "Rasp")
        pinned("Hand.1", "Axle")
        pinned("Axle", "Wheel")
        pinned("Chest", "Hopper")
        if name == "Attack":
            wheel = np.linalg.inv(lewinspall_track("Axle")) @ lewinspall_track("Wheel")
            assert np.ptp(wheel[:, 0, 0]) > 1.7

    if actor == "janna_gooden":

        def janna_pose(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            grip_length = np.linalg.norm(
                janna_pose(f"Forearm.{s}")[:, :3, 3]
                - janna_pose(f"Hand.{s}")[:, :3, 3],
                axis=1,
            )
            assert np.ptp(grip_length) < 0.001
            if name == "Move":
                assert np.ptp(janna_pose(f"Foot.{s}")[:, 2, 3]) > 0.153
            if name == "Attack":
                assert np.ptp(janna_pose(f"Foot.{s}"), axis=0).max() < 0.001
        brush = janna_pose("Brush")
        handle = np.linalg.inv(janna_pose("Hand.-1")) @ brush
        assert (
            np.ptp(handle, axis=0)[:3, 3].max() < 0.001
            and np.ptp(handle, axis=0)[:3, :3].max() > 0.064
        )
        rotation = brush @ np.linalg.inv(np.array(rig.data.bones["Brush"].matrix_local))
        tip = brush[:, :3, 3] - 0.423 * rotation[:, :3, 2] + 0.021 * rotation[:, :3, 0]
        assert tip[:, 2].min() > 0.421
        for side, f in [(-1, 39), (1, 61)]:
            pathMarker = janna_pose(f"Path.{side}")
            flash = np.linalg.norm(pathMarker[:, :3, 0], axis=1)
            if name == "Attack":
                assert (
                    np.linalg.norm(pathMarker[f, :3, 3] - [0.327 * side, -2.133, 0.042])
                    < 0.001
                )
                assert (
                    flash[f - 6] < 0.002 and flash[f] > 0.999 and flash[f + 16] < 0.002
                )
                assert tip[f, 1] < -1.24 and abs(tip[f, 0] - 0.327 * side) < 0.117
            else:
                assert flash.max() < 0.002

    if actor == "tolla_rusk":

        def rusk_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(rusk_track(f"Forearm.{s}")) @ rusk_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = rusk_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Thumb.{s}", f"Apron.{s}"} <= moving
        for parent, child in [("Hand.-1", "Crook"), ("Hand.1", "Parsley")]:
            grip = np.linalg.inv(rusk_track(parent)) @ rusk_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        pivot = rusk_track("Crook")
        jaw = (pivot @ np.array([0, 0.634, 0, 1]))[:, :3]
        if name == "Attack":
            assert np.ptp(jaw[:, 1]) > 0.687
            assert 46 <= jaw[:, 1].argmin() <= 53
        assert {
            "Chime",
            "Flock.0",
            "Flock.1",
            "Flock.2",
            "Veil.1",
            "Veil.-1",
            "Cuff.1",
            "Cuff.-1",
            "Parsley",
            "Crook",
        } <= moving

    if actor == "numa_stile":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in ["Chain.8", "Guest.1", "Lens", "Jaw", "Eye.1", "Keys"]:
            assert n in moving, n
        if name == "Attack":
            a = track("Chain.8")
            point = a @ [0, 0.339, 0, 1]
            print(
                "Tip",
                point[:, 1].min(),
                point[:, 1].argmin(),
                point[point[:, 1].argmin()],
            )
            assert (
                point[:, 1].argmin() == 48
                and abs(point[48, 0]) < 0.1
                and point[48, 1] < -2.00
            )
            assert np.min(a[:, 1, 3]) < -1.66
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "pella_lusk":

        def signed(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            b = signed(f"Forearm.{s}")
            a = signed(f"Cuff.{s}")
            assert np.ptp(np.linalg.inv(b) @ a, axis=0).max() < 0.0001
        if name == "Move":
            feet = [signed(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.358
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(signed(f"Foot.{s}"), axis=0).max() < 0.0001
        for child, parent in [("Sieve", "Hand.-1")]:
            assert (
                np.ptp(np.linalg.inv(signed(parent)) @ signed(child), axis=0).max()
                < 0.0001
            )
        if name == "Attack":
            tip = (
                signed("Sieve")
                @ np.linalg.inv(np.array(rig.data.bones["Sieve"].matrix_local))
                @ np.array([-0.441, -0.38, 0.218, 1])
            )
            assert np.allclose(tip[76, :3], [0.511, -2.721, 1.506], atol=0.001)
        if name == "Victory":
            assert (
                np.ptp(np.linalg.inv(signed("Head")) @ signed("Jaw"), axis=0).max()
                > 0.112
            )

    if actor == "yorn_brisk":

        def post(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Cog",
            "Seal",
            "Burn",
            "Pouch",
            "Apron",
            "Hand.1",
            "Hand.-1",
        } | {f"Coal.{j}" for j in range(6)} | {f"Post.{j}" for j in range(4)} <= moving
        for s in (-1, 1):
            foot = post(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.103
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
            for part in ("Brow", "Whisker"):
                assert f"{part}.{s}" in moving
        axis = np.linalg.inv(post("Shin.1")) @ post("Cog")
        assert np.ptp(axis[:, :3, 3], axis=0).max() < 0.0001
        assert np.ptp(axis[:, :3, :3], axis=0).max() > 0.071
        if name == "Attack":
            mark = post("Burn")[:, :3, 3]
            assert mark[:, 1].argmin() == 48
            assert np.linalg.norm(mark[48] - [0, -2.317, 0.907]) < 0.001
            for i in range(6):
                hot = np.linalg.inv(post("Hand.1")) @ post(f"Coal.{i}")
                assert np.ptp(hot[:, :3, 3], axis=0).max() > 0.046
    if actor == "adra_pinch":

        def adrapinch_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Gauge",
            "Needle",
            "Brush",
            "Paint",
            "Bristle",
            "Lens.1",
            "Lens.-1",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(adrapinch_track(parent)) @ adrapinch_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = adrapinch_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.-1", "Brush")
        pinned("Hand.1", "Gauge")
        pinned("Gauge", "Needle")
        pinned("Brush", "Bristle")
        if name == "Attack":
            dial = np.linalg.inv(adrapinch_track("Gauge")) @ adrapinch_track("Needle")
            assert np.ptp(dial[:, :3, :3], axis=0).max() > 1.51

    if actor == "odinel_vossik":

        def odinel_pose(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            grip_length = np.linalg.norm(
                odinel_pose(f"Forearm.{s}")[:, :3, 3]
                - odinel_pose(f"Hand.{s}")[:, :3, 3],
                axis=1,
            )
            assert np.ptp(grip_length) < 0.001
            if name == "Move":
                assert np.ptp(odinel_pose(f"Foot.{s}")[:, 2, 3]) > 0.153
            if name == "Attack":
                assert np.ptp(odinel_pose(f"Foot.{s}"), axis=0).max() < 0.001
        chain = np.linalg.inv(odinel_pose("Hand.-1")) @ odinel_pose("Pendulum")
        assert np.ptp(chain, axis=0)[:3, 3].max() < 0.001
        assert np.ptp(chain, axis=0)[:3, :3].max() > 0.067
        clocks = np.linalg.inv(odinel_pose("Chest")) @ odinel_pose("Hour")
        for j, f in enumerate(range(42, 79, 12)):
            echo = odinel_pose(f"Beat.{j}")
            flash = np.linalg.norm(echo[:, :3, 0], axis=1)
            if name == "Attack":
                assert (
                    np.linalg.norm(
                        echo[f, :3, 3] - [[0.39, 0, -0.39, 0][j], -2.258, 0.046]
                    )
                    < 0.001
                )
                assert (
                    flash[f - 5] < 0.002 and flash[f] > 0.999 and flash[f + 11] < 0.002
                )
                quarter = np.linalg.inv(clocks[f - 7]) @ clocks[f]
                assert abs(np.trace(quarter[:3, :3]) - 1) < 0.002
            else:
                assert flash.max() < 0.002

    if actor == "yevra_glass":

        def glass_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(glass_track(f"Forearm.{s}")) @ glass_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = glass_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Thumb.{s}", f"Apron.{s}"} <= moving
        for parent, child in [("Hand.-1", "Pulse"), ("Hand.1", "Crescent")]:
            grip = np.linalg.inv(glass_track(parent)) @ glass_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        pivot = glass_track("Crescent")
        jaw = (pivot @ np.array([0, 0.671, 0, 1]))[:, :3]
        if name == "Attack":
            assert np.ptp(jaw[:, 1]) > 0.687
            assert 46 <= jaw[:, 1].argmin() <= 53
        assert {
            "Seam.1",
            "Seam.-1",
            "Prism.1",
            "Prism.-1",
            "Crown",
            "Talon.0",
            "Talon.1",
            "Talon.2",
            "Talon.3",
            "Crescent",
            "Pulse",
        } <= moving

    if actor == "asta_splice":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in ["Veil.1.4", "Veil.-1.4", "Jaw", "Eye.1", "Heart.1", "Moon", "Roses"]:
            assert n in moving, n
        if name == "Attack":
            for i in range(3):
                a = track(f"Echo.{i}")
                assert (
                    a[:, 1, 3].min() < [-2.24, -2.39, -2.53][i]
                    and a[:, 1, 3].argmin() == [41, 50, 59][i]
                )
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "taro_glen":

        def signed(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            b = signed(f"Forearm.{s}")
            a = signed(f"Cuff.{s}")
            assert np.ptp(np.linalg.inv(b) @ a, axis=0).max() < 0.0001
        if name == "Move":
            feet = [signed(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.358
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(signed(f"Foot.{s}"), axis=0).max() < 0.0001
        for child, parent in [("Mouse", "Hand.1"), ("Staff", "Hand.-1")]:
            local = np.linalg.inv(signed(parent)) @ signed(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
            if child == "Staff":
                assert np.ptp(local, axis=0).max() < 0.0001
        if name == "Attack":
            tip = (
                signed("Staff")
                @ np.linalg.inv(np.array(rig.data.bones["Staff"].matrix_local))
                @ np.array([-0.246, -0.275, 0.159, 1])
            )
            assert np.allclose(tip[54, :3], [0.308, -2.317, 1.25], atol=0.001)
        if name == "Victory":
            assert (
                np.ptp(np.linalg.inv(signed("Mouse")) @ signed("Nose"), axis=0).max()
                > 0.437
            )
            gold = (
                signed("Staff")
                @ np.linalg.inv(np.array(rig.data.bones["Staff"].matrix_local))
                @ np.array([-0.246, -0.275, 1.479, 1])
            )
            nose = (
                signed("Nose")
                @ np.linalg.inv(np.array(rig.data.bones["Nose"].matrix_local))
                @ np.array([0.194, -0.355, 1.459, 1])
            )
            assert (
                0.069 < np.linalg.norm(nose[:, :3] - gold[:, :3], axis=1).min() < 0.111
            )

    if actor == "tella_pave":

        def tide(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Ribbon",
            "Lantern",
            "Skirt",
            "Clock",
            "Level",
            "Dial",
            "Drip",
            "Tally",
            "Hand.1",
            "Hand.-1",
        } | {f"Chime.{j}" for j in range(3)} <= moving
        base = np.linalg.inv(tide("Clock"))
        for s in (-1, 1):
            foot = tide(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.132
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
            for part in ("Bangle", "Oilskin", "Cord", "Pearl"):
                assert f"{part}.{s}" in moving
            grip = base @ tide(f"Hand.{s}")
            assert np.ptp(grip, axis=0).max() < 0.0001
        dial = base @ tide("Dial")
        assert np.ptp(dial[:, :3, 3], axis=0).max() < 0.0001
        assert np.ptp(dial[:, :3, :3], axis=0).max() > 0.373
        assert np.ptp((base @ tide("Level"))[:, :3, 3], axis=0).max() > 0.009
        if name == "Attack":
            mark = tide("Tally")[:, :3, 3]
            assert mark[:, 1].argmin() == 48
            assert np.linalg.norm(mark[48] - [0, -2.128, 1.164]) < 0.001
    if actor == "githa_sway":

        def githasway_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Crook",
            "Pot",
            "Rack",
            "Cutting",
            "Leaf.1",
            "Leaf.-1",
            "Cloak",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(githasway_track(parent)) @ githasway_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = githasway_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.-1", "Crook")
        pinned("Hand.1", "Pot")
        pinned("Chest", "Rack")
        for i in range(7):
            pinned("Rack", f"Stick.{i}")
            assert f"Stick.{i}" in moving
        if name == "Victory":
            stem = np.linalg.inv(githasway_track("Pot")) @ githasway_track("Cutting")
            assert np.linalg.norm(stem[:, :3, 3] - stem[0, :3, 3], axis=1).max() > 0.063

    if actor == "wilma_gale":

        def wilma_pose(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            grip_length = np.linalg.norm(
                wilma_pose(f"Forearm.{s}")[:, :3, 3]
                - wilma_pose(f"Hand.{s}")[:, :3, 3],
                axis=1,
            )
            assert np.ptp(grip_length) < 0.001
            if name == "Move":
                assert np.ptp(wilma_pose(f"Foot.{s}")[:, 2, 3]) > 0.113
            if name == "Attack":
                assert np.ptp(wilma_pose(f"Foot.{s}"), axis=0).max() < 0.001
            handle = np.linalg.inv(wilma_pose(f"Hand.{s}")) @ wilma_pose(
                "Tray" if s > 0 else "Ladle"
            )
            assert np.ptp(handle, axis=0)[:3, 3].max() < 0.001
            assert np.ptp(handle, axis=0)[:3, :3].max() > 0.041
        platter = wilma_pose("Tray") @ np.linalg.inv(
            np.array(rig.data.bones["Tray"].matrix_local)
        )
        assert platter[:, 2, 2].min() > 0.984
        soup = wilma_pose("Boil")
        foam = np.linalg.norm(soup[:, :3, 0], axis=1)
        if name == "Attack":
            assert np.linalg.norm(soup[48, :3, 3] - [0, -2.088, 0.041]) < 0.001
            assert foam[42] < 0.002 and foam[48] > 0.999 and foam[67] < 0.002
            ladle = wilma_pose("Ladle")
            metal = ladle @ np.linalg.inv(
                np.array(rig.data.bones["Ladle"].matrix_local)
            )
            bowl = ladle[:, :3, 3] + 0.321 * metal[:, :3, 2]
            assert bowl[48, 1] < -1.25 and abs(bowl[48, 0]) < 0.221
        else:
            assert foam.max() < 0.002

    if actor == "ewan_prell":

        def prell_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(prell_track(f"Forearm.{s}")) @ prell_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = prell_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Thumb.{s}", f"Apron.{s}"} <= moving
        for parent, child in [("Hand.-1", "Frame"), ("Hand.1", "Penny")]:
            grip = np.linalg.inv(prell_track(parent)) @ prell_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        pivot = prell_track("Frame")
        jaw = (pivot @ np.array([0, 0.762, 0, 1]))[:, :3]
        if name == "Attack":
            assert np.ptp(jaw[:, 1]) > 0.687
            assert 46 <= jaw[:, 1].argmin() <= 53
        assert {"Mantle.1", "Mantle.-1", "Plume", "Purse", "Penny", "Frame"} <= moving
        for i in range(7):
            bead = np.linalg.inv(pivot) @ prell_track(f"Count.{i}")
            assert np.ptp(bead[:, 0, 3]) > 0.009
            assert np.ptp(bead[:, 1:3, 3], axis=0).max() < 0.0001

    if actor == "cissy_creel":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in [
            "Bundle",
            "Tuft",
            "Pennant.1",
            "Jaw",
            "Eye.1",
            "Voice.1",
            "Lip.-1",
            "Flame.-1",
        ]:
            assert n in moving, n
        if name == "Attack":
            for s in (-1, 1):
                a = track(f"Voice.{s}")
                assert a[:, 1, 3].min() < (-2.19 if s < 0 else -2.49) and a[
                    :, 1, 3
                ].argmin() == (44 if s < 0 else 56)
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "ulan_wroth":

        def signed(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            b = signed(f"Forearm.{s}")
            a = signed(f"Cuff.{s}")
            assert np.ptp(np.linalg.inv(b) @ a, axis=0).max() < 0.0001
        if name == "Move":
            feet = [signed(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.358
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(signed(f"Foot.{s}"), axis=0).max() < 0.0001
        for child, parent in [("Pane", "Hand.1"), ("Scraper", "Hand.-1")]:
            assert (
                np.ptp(np.linalg.inv(signed(parent)) @ signed(child), axis=0).max()
                < 0.0001
            )
        if name == "Attack":
            tip = (
                signed("Scraper")
                @ np.linalg.inv(np.array(rig.data.bones["Scraper"].matrix_local))
                @ np.array([-0.414, -0.225, 0.388, 1])
            )
            assert np.allclose(tip[70, :3], [0.106, -1.838, 1.453], atol=0.001)
        if name == "Victory":
            assert np.ptp(signed("Pane")[:, 0, 3]) > 0.159

    if actor == "innis_dove":

        def spring(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Stopper",
            "Wrap",
            "Heel",
            "Wheel",
            "Mirage",
            "Hand.1",
            "Hand.-1",
        } | {f"Gourd.{j}" for j in range(3)} <= moving
        for s in (-1, 1):
            foot = spring(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.135
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
            for part in ("Whisker", "Mantle", "Sash"):
                assert f"{part}.{s}" in moving
        shaft = spring("Heel")[:, :3, 3]
        assert shaft[:, 2].min() > 0.029
        if name == "Idle":
            assert np.ptp(shaft, axis=0).max() < 0.0001
        if name == "Move":
            assert np.ptp(shaft[:, 2]) > 0.151
        for j in range(3):
            knot = np.linalg.inv(spring("Hand.1")) @ spring(f"Gourd.{j}")
            assert np.ptp(knot[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            mark = spring("Mirage")[:, :3, 3]
            assert mark[:, 1].argmin() == 48
            assert np.linalg.norm(mark[48] - [0, -2.176, 1.029]) < 0.001
    if actor == "tammie_bolt":

        def tammiebolt_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Iron", "Linen", "Stack", "Vessel", "Veil"} <= moving

        def pinned(parent, child):
            local = np.linalg.inv(tammiebolt_track(parent)) @ tammiebolt_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = tammiebolt_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.-1", "Iron")
        pinned("Hand.1", "Linen")
        pinned("Linen", "Stack")
        pinned("Head", "Vessel")
        for i in range(6):
            assert f"Drowned.{i}" in moving
        if name == "Attack":
            shadow = np.linalg.inv(tammiebolt_track("Stack")) @ tammiebolt_track(
                "Drowned.0"
            )
            assert (
                np.linalg.norm(shadow[:, :3, 3] - shadow[0, :3, 3], axis=1).max()
                > 0.043
            )

    if actor == "kilda_merren":

        def kilda_pose(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            grip_length = np.linalg.norm(
                kilda_pose(f"Forearm.{s}")[:, :3, 3]
                - kilda_pose(f"Hand.{s}")[:, :3, 3],
                axis=1,
            )
            assert np.ptp(grip_length) < 0.001
            if name == "Move":
                assert np.ptp(kilda_pose(f"Foot.{s}")[:, 2, 3]) > 0.153
            if name == "Attack":
                assert np.ptp(kilda_pose(f"Foot.{s}"), axis=0).max() < 0.001
            handle = np.linalg.inv(kilda_pose(f"Hand.{s}")) @ kilda_pose(
                "Rod" if s > 0 else "Chalk"
            )
            assert np.ptp(handle, axis=0)[:3, 3].max() < 0.001
            assert np.ptp(handle, axis=0)[:3, :3].max() > 0.041
        for j, f in enumerate(range(35, 72, 9)):
            echo = kilda_pose(f"Line.{j}")
            flash = np.linalg.norm(echo[:, :3, 0], axis=1)
            if name == "Attack":
                assert np.linalg.norm(echo[f, :3, 3] - [0, -2.042, 0.041]) < 0.001
                assert (
                    flash[f - 4] < 0.002 and flash[f] > 0.999 and flash[f + 8] < 0.002
                )
            else:
                assert flash.max() < 0.002
        if name == "Attack":
            chalk = kilda_pose("Chalk")[35:72:9, :3, 3]
            assert np.all(np.diff(chalk[:, 2]) < -0.021)
            assert np.all(abs(np.diff(chalk[:, 0])) > 0.139)
        kildaRod = kilda_pose("Rod")
        kildaTurn = kildaRod @ np.linalg.inv(
            np.array(rig.data.bones["Rod"].matrix_local)
        )
        kildaTip = kildaRod[:, :3, 3] - 1.446 * kildaTurn[:, :3, 2]
        assert kildaTip[:, 2].min() > 0.005

    if actor == "sivert_coil":

        def coil_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(coil_track(f"Forearm.{s}")) @ coil_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = coil_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Thumb.{s}", f"Apron.{s}"} <= moving
        for parent, child in [("Hand.-1", "Lantern"), ("Hand.1", "Oar")]:
            grip = np.linalg.inv(coil_track(parent)) @ coil_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        pivot = coil_track("Oar")
        jaw = (pivot @ np.array([0, 0.895, 0, 1]))[:, :3]
        if name == "Attack":
            assert np.ptp(jaw[:, 1]) > 0.687
            assert 46 <= jaw[:, 1].argmin() <= 53
        assert {"Streamer", "Coil", "Cap", "Ice", "Oar", "Lantern"} <= moving

    if actor == "ida_swanne":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            relative = np.linalg.inv(track(f"Hand.{s}")) @ track(f"Fingers.{s}")
            assert np.ptp(relative[:, :3, 3], axis=0).max() < 0.0003
        for n in [
            "Net",
            "Case",
            "Wrack.1",
            "Jaw",
            "Eye.1",
            "Wing.1",
            "Tip.-1",
            "Bill",
            "Gull",
        ]:
            assert n in moving, n
        if name == "Attack":
            a = track("Gull")
            assert a[:, 1, 3].min() < -2.37 and a[:, 1, 3].argmin() == 51
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "horace_gild":

        def signed(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            b = signed(f"Forearm.{s}")
            a = signed(f"Cuff.{s}")
            assert np.ptp(np.linalg.inv(b) @ a, axis=0).max() < 0.0001
        if name == "Move":
            feet = [signed(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.358
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(signed(f"Foot.{s}"), axis=0).max() < 0.0001
        for child, parent in [("Bowl", "Hand.1"), ("Cane", "Hand.-1")]:
            assert (
                np.ptp(np.linalg.inv(signed(parent)) @ signed(child), axis=0).max()
                < 0.0001
            )
        if name == "Attack":
            tip = (
                signed("Cane")
                @ np.linalg.inv(np.array(rig.data.bones["Cane"].matrix_local))
                @ np.array([-0.394, -0.284, 0.137, 1])
            )
            assert np.allclose(tip[64, :3], [0.277, -2.249, 1.589], atol=0.001)
        up = (
            signed("Bowl")
            @ np.linalg.inv(np.array(rig.data.bones["Bowl"].matrix_local))
            @ np.array([0, 0, 1, 0])
        )
        assert np.abs(up[:, :3] - [0, 0, 1]).max() < 0.0001
        if name == "Victory":
            assert np.ptp(signed("Bowl")[:, 0, 3]) > 0.159

    if actor == "davy_ettle":

        def song(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Hush",
            "Bite",
            "Leaf",
            "Retort",
            "Cap",
            "Net",
            "Hem",
            "Hand.1",
            "Hand.-1",
        } <= moving
        for s in (-1, 1):
            foot = song(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.183
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
            for part in ("Garter", "Ivy"):
                assert f"{part}.{s}" in moving
        jaw = np.linalg.inv(song("Hand.-1")) @ song("Bite")
        assert np.ptp(jaw[:, :3, 3], axis=0).max() < 0.0001
        assert np.ptp(jaw[:, :3, :3], axis=0).max() > 0.063
        if name == "Idle":
            palm = np.linalg.inv(song("Head")) @ song("Hand.1")
            assert np.ptp(palm[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            mark = song("Retort")[:, :3, 3]
            assert mark[:, 1].argmin() == 48
            assert np.linalg.norm(mark[48] - [0, -2.239, 1.137]) < 0.001
    if actor == "elske_fray":

        def elskefray_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Paddle",
            "Knock",
            "Mantle.1",
            "Mantle.-1",
            "Pleat.1",
            "Pleat.-1",
            "Braid",
            "Keys",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(elskefray_track(parent)) @ elskefray_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = elskefray_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.-1", "Paddle")
        pinned("Mantle.1", "Pleat.1")
        pinned("Mantle.-1", "Pleat.-1")
        pinned("Root", "Keys")
        if name == "Attack":
            knock = np.linalg.inv(elskefray_track("Pleat.1")) @ elskefray_track("Knock")
            peaks = np.linalg.norm(knock[:, :3, 3] - knock[0, :3, 3], axis=1) > 0.038
            assert np.sum(peaks[1:] & ~peaks[:-1]) == 2

    if actor == "vassu_pearl":

        def vassu_pose(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            grip_length = np.linalg.norm(
                vassu_pose(f"Forearm.{s}")[:, :3, 3]
                - vassu_pose(f"Hand.{s}")[:, :3, 3],
                axis=1,
            )
            assert np.ptp(grip_length) < 0.001
            if name == "Move":
                assert np.ptp(vassu_pose(f"Foot.{s}")[:, 2, 3]) > 0.163
            if name == "Attack":
                assert np.ptp(vassu_pose(f"Foot.{s}"), axis=0).max() < 0.001
        handle = np.linalg.inv(vassu_pose("Hand.-1")) @ vassu_pose("Trowel")
        assert np.ptp(handle, axis=0)[:3, 3].max() < 0.001
        assert np.ptp(handle, axis=0)[:3, :3].max() > 0.041
        gap = np.linalg.norm(
            vassu_pose("Lintel")[:, :3, 3] - vassu_pose("Sill")[:, :3, 3], axis=1
        )
        for side, f in [(-1, 37), (1, 53), (0, 69)]:
            echo = vassu_pose(f"Chime.{side}")
            flash = np.linalg.norm(echo[:, :3, 0], axis=1)
            if name == "Attack":
                assert (
                    np.linalg.norm(echo[f, :3, 3] - [0.348 * side, -2.27, 0.049])
                    < 0.001
                )
                assert (
                    flash[f - 6] < 0.002 and flash[f] > 0.999 and flash[f + 13] < 0.002
                )
                assert gap[f] > 0.029
            else:
                assert flash.max() < 0.002

    if actor == "aurelian_ness":

        def ness_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(ness_track(f"Forearm.{s}")) @ ness_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = ness_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Thumb.{s}", f"Apron.{s}"} <= moving
        for parent, child in [("Hand.-1", "Fork"), ("Sun", "Flare")]:
            grip = np.linalg.inv(ness_track(parent)) @ ness_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        pivot = ness_track("Sun")
        jaw = (pivot @ np.array([0, 0, 0, 1]))[:, :3]
        if name == "Attack":
            assert np.ptp(jaw[:, 1]) > 0.687
            assert 46 <= jaw[:, 1].argmin() <= 53
        assert {
            "Fork",
            "Sun",
            "Flare",
            "Tongs",
            "Scuttle",
            "Beard.1",
            "Beard.-1",
        } <= moving

    if actor == "vesta_shore":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in [
            "Train.1",
            "Mantle.1",
            "Tally.3",
            "Sheet.10",
            "Jaw",
            "Eye.1",
            "Seal.2",
        ]:
            assert n in moving, n
        if name == "Attack":
            for i in range(7):
                a = track(f"Seal.{i}")
                assert (
                    a[:, 1, 3].min() < (-2.48 if i == 3 else -2.28)
                    and a[:, 1, 3].argmin() == [44, 46, 48, 50, 52, 54, 55][i]
                )
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "tallis_grebe":

        def signed(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            b = signed(f"Forearm.{s}")
            a = signed(f"Cuff.{s}")
            assert np.ptp(np.linalg.inv(b) @ a, axis=0).max() < 0.0001
        if name == "Move":
            feet = [signed(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.358
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(signed(f"Foot.{s}"), axis=0).max() < 0.0001
        for child, parent in [("House", "Hand.1"), ("Ruler", "Hand.-1")]:
            assert (
                np.ptp(np.linalg.inv(signed(parent)) @ signed(child), axis=0).max()
                < 0.0001
            )
        if name == "Attack":
            tip = (
                signed("Ruler")
                @ np.linalg.inv(np.array(rig.data.bones["Ruler"].matrix_local))
                @ np.array([-0.481, -0.370, 0.162, 1])
            )
            assert np.allclose(tip[74, :3], [0.116, -2.887, 1.449], atol=0.001)
        if name == "Victory":
            assert np.ptp(signed("House")[:, 0, 3]) > 0.159

    if actor == "rinna_cowl":

        def toll(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Strap", "Marker", "Skirt", "Voice", "Hand.1", "Hand.-1"} | {
            f"Finger.{j}" for j in range(4)
        } <= moving
        for s in (-1, 1):
            foot = toll(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.146
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
            for part in ("Shawl", "Record", "Train", "Vial"):
                assert f"{part}.{s}" in moving
            vial = np.linalg.inv(toll("Head")) @ toll(f"Vial.{s}")
            assert np.ptp(vial[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(vial[:, :3, :3], axis=0).max() > 0.064
        if name == "Attack":
            mark = toll("Voice")[:, :3, 3]
            assert mark[:, 1].argmin() == 48
            assert np.linalg.norm(mark[48] - [0, -2.174, 1.227]) < 0.001
    if actor == "theron_clout":

        def theronclout_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Cupboard",
            "Latch",
            "Receipt",
            "Order",
            "Quill",
            "Curl.1",
            "Curl.-1",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(theronclout_track(parent)) @ theronclout_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = theronclout_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.1", "Quill")
        pinned("Hand.-1", "Cupboard")
        pinned("Cupboard", "Latch")
        pinned("Quill", "Order")
        if name == "Attack":
            door = np.linalg.inv(theronclout_track("Cupboard")) @ theronclout_track(
                "Latch"
            )
            assert np.ptp(door[:, 0, 0]) > 0.96

    if actor == "hilde_briar":

        def hilde_pose(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            grip_length = np.linalg.norm(
                hilde_pose(f"Forearm.{s}")[:, :3, 3]
                - hilde_pose(f"Hand.{s}")[:, :3, 3],
                axis=1,
            )
            assert np.ptp(grip_length) < 0.001
            if name == "Move":
                assert np.ptp(hilde_pose(f"Foot.{s}")[:, 2, 3]) > 0.144
            if name == "Attack":
                assert np.ptp(hilde_pose(f"Foot.{s}"), axis=0).max() < 0.001
            handle = np.linalg.inv(hilde_pose(f"Hand.{s}")) @ hilde_pose(
                "Bowl" if s > 0 else "Reed"
            )
            assert np.ptp(handle, axis=0)[:3, 3].max() < 0.001
            assert np.ptp(handle, axis=0)[:3, :3].max() > 0.041
            vigil = hilde_pose(f"Memory.{s}")
            flash = np.linalg.norm(vigil[:, :3, 0], axis=1)
            if name == "Attack":
                contact = 56 if s > 0 else 34
                assert (
                    np.linalg.norm(vigil[contact, :3, 3] - [0, -2.046, 0.046]) < 0.001
                )
                assert (
                    flash[contact - 7] < 0.002
                    and flash[contact] > 0.999
                    and flash[contact + 17] < 0.002
                )
                assert hilde_pose("Bowl" if s > 0 else "Reed")[contact, 1, 3] < -0.789
                assert (
                    abs(hilde_pose("Bowl" if s > 0 else "Reed")[contact, 0, 3]) < 0.156
                )
            else:
                assert flash.max() < 0.002
        assert (
            np.linalg.norm(
                hilde_pose("Bowl")[:, :3, 3] - hilde_pose("Reed")[:, :3, 3], axis=1
            ).min()
            > 0.348
        )

    if actor == "jora_linnet":

        def linnet_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(linnet_track(f"Forearm.{s}")) @ linnet_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = linnet_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Thumb.{s}", f"Apron.{s}"} <= moving
        for parent, child in [("Hand.-1", "Hammer"), ("Hand.1", "Rook")]:
            grip = np.linalg.inv(linnet_track(parent)) @ linnet_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        pivot = linnet_track("Hammer")
        jaw = (pivot @ np.array([0, 0.56, 0, 1]))[:, :3]
        if name == "Attack":
            assert np.ptp(jaw[:, 1]) > 0.687
            assert 46 <= jaw[:, 1].argmin() <= 53
        assert {
            "Pinion.1",
            "Pinion.-1",
            "Dial",
            "Line",
            "Beak",
            "Cloak",
            "Rook",
            "Hammer",
        } <= moving

    if actor == "marda_fennel":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in [
            "Balance",
            "Scarf",
            "End",
            "Pan.1",
            "Jaw",
            "Eye.1",
            "Leaf",
            "Scoop",
            "Plait",
        ]:
            assert n in moving, n
        if name == "Attack":
            for i in range(9):
                a = track(f"Dust.{i}")
                assert (
                    a[:, 1, 3].min() < (-2.44 if i == 4 else -2.21)
                    and a[:, 1, 3].argmin() == [48, 49, 50, 51, 51, 52, 53, 54, 55][i]
                )
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "jannic_bore":

        def signed(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            b = signed(f"Forearm.{s}")
            a = signed(f"Cuff.{s}")
            assert np.ptp(np.linalg.inv(b) @ a, axis=0).max() < 0.0001
        if name == "Move":
            feet = [signed(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.358
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(signed(f"Foot.{s}"), axis=0).max() < 0.0001
        for child, parent in [("Token", "Hand.1"), ("Well", "Hand.-1")]:
            assert (
                np.ptp(np.linalg.inv(signed(parent)) @ signed(child), axis=0).max()
                < 0.0001
            )
        if name == "Attack":
            tip = (
                signed("Well")
                @ np.linalg.inv(np.array(rig.data.bones["Well"].matrix_local))
                @ np.array([-0.552, -0.418, 0.202, 1])
            )
            assert np.allclose(tip[84, :3], [0.117, -2.815, 1.399], atol=0.001)
        if name == "Victory":
            assert (
                np.ptp(np.linalg.inv(signed("Head")) @ signed("Jaw"), axis=0).max()
                > 0.16
            )

    if actor == "gannet_olvey":

        def fitting(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Tongue", "Bag", "Coat", "Seal", "Hand.1", "Hand.-1"} | {
            f"Trace.{j}" for j in range(7)
        } <= moving
        for s in (-1, 1):
            foot = fitting(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.149
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
            for part in ("Ear", "Scarf", "Tassel"):
                assert f"{part}.{s}" in moving
        flap = np.linalg.inv(fitting("Hand.1")) @ fitting("Tongue")
        assert np.ptp(flap[:, :3, 3], axis=0).max() < 0.0001
        assert np.ptp(flap[:, :3, :3], axis=0).max() > 0.083
        if name == "Attack":
            mark = fitting("Seal")[:, :3, 3]
            assert mark[:, 1].argmin() == 48
            assert np.linalg.norm(mark[48] - [0, -2.226, 1.156]) < 0.001
    if actor == "pippa_valeglass":

        def pippavaleglass_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Parasol",
            "Canopy",
            "Bobbin",
            "Thread",
            "Ear.1",
            "Ear.-1",
            "Brush",
            "Tip",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(pippavaleglass_track(parent)) @ pippavaleglass_track(
                child
            )
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = pippavaleglass_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.1", "Bobbin")
        pinned("Hand.-1", "Parasol")
        pinned("Parasol", "Canopy")
        pinned("Brush", "Tip")
        if name == "Attack":
            star = pippavaleglass_track("Canopy")[:, :3, 3]
            assert np.ptp(star[:, 1]) > 1.18

    if actor == "bera_driftwick":

        def bera_pose(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            grip_length = np.linalg.norm(
                bera_pose(f"Forearm.{s}")[:, :3, 3] - bera_pose(f"Hand.{s}")[:, :3, 3],
                axis=1,
            )
            assert np.ptp(grip_length) < 0.001
            if name == "Move":
                assert np.ptp(bera_pose(f"Foot.{s}")[:, 2, 3]) > 0.141
            if name == "Attack":
                assert np.ptp(bera_pose(f"Foot.{s}"), axis=0).max() < 0.001
            handle = np.linalg.inv(bera_pose(f"Hand.{s}")) @ bera_pose(
                "Cord" if s < 0 else "Vows"
            )
            assert np.ptp(handle, axis=0)[:3, 3].max() < 0.001
            if s > 0:
                assert np.ptp(handle, axis=0).max() < 0.001
            rings = bera_pose("Bride" if s < 0 else "Return")
            pulse = np.linalg.norm(rings[:, :3, 0], axis=1)
            if name == "Attack":
                hit = 41 if s < 0 else 61
                assert np.linalg.norm(rings[hit, :3, 3] - [0, -2.164, 0.046]) < 0.001
                assert (
                    pulse[hit - 9] < 0.002
                    and pulse[hit] > 0.999
                    and pulse[hit + 16] < 0.002
                )
                assert bera_pose(f"Hand.{s}")[hit, 1, 3] < -0.846
            else:
                assert pulse.max() < 0.002

    if actor == "orren_rooke":

        def rooke_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(rooke_track(f"Forearm.{s}")) @ rooke_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = rooke_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Thumb.{s}", f"Apron.{s}"} <= moving
        for parent, child in [("Hand.-1", "Baton"), ("Hand.1", "Vow")]:
            grip = np.linalg.inv(rooke_track(parent)) @ rooke_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        pivot = rooke_track("Baton")
        jaw = (pivot @ np.array([0, 0.461, 0, 1]))[:, :3]
        if name == "Attack":
            assert np.ptp(jaw[:, 1]) > 0.687
            assert 46 <= jaw[:, 1].argmin() <= 53
        assert {"Tail.0", "Tail.1", "Tail.2", "Seal", "Bill", "Vow", "Baton"} <= moving

    if actor == "hira_talc":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in ["Ear.1", "Tail.5", "Jaw", "Eye.1", "Locket", "Fall.6"]:
            assert n in moving, n
        if name == "Attack":
            for s in [-1, 1]:
                a = track(f"Trace.{s}")
                assert a[:, 1, 3].min() < (-2.23 if s < 0 else -2.55) and a[
                    :, 1, 3
                ].argmin() == (44 if s < 0 else 56)
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "brig_malvern":

        def signed(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            b = signed(f"Forearm.{s}")
            a = signed(f"Cuff.{s}")
            assert np.ptp(np.linalg.inv(b) @ a, axis=0).max() < 0.0001
        if name == "Move":
            feet = [signed(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.358
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(signed(f"Foot.{s}"), axis=0).max() < 0.0001
        for child, parent in [("Notices", "Hand.1"), ("Paddle", "Hand.-1")]:
            assert (
                np.ptp(np.linalg.inv(signed(parent)) @ signed(child), axis=0).max()
                < 0.0001
            )
        paper = np.linalg.inv(signed("Notices")) @ signed("Notice.2")
        assert np.ptp(paper[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            tip = (
                signed("Paddle")
                @ np.linalg.inv(np.array(rig.data.bones["Paddle"].matrix_local))
                @ np.array([-0.479, -0.374, 0.176, 1])
            )
            assert np.allclose(tip[84, :3], [0.211, -2.973, 1.276], atol=0.001)
        if name == "Victory":
            assert np.ptp(paper, axis=0).max() > 0.397

    if actor == "talla_skep":

        def pan(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Pan",
            "Clasp",
            "Apron",
            "Skirt",
            "Alms",
            "Hand.1",
            "Hand.-1",
        } | {f"Key.{j}" for j in range(5)} <= moving
        for s in (-1, 1):
            foot = pan(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.19
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
            for part in ("Lock", "Stole", "Fringe"):
                assert f"{part}.{s}" in moving
        clasp = np.linalg.inv(pan("Pan")) @ pan("Clasp")
        assert np.ptp(clasp[:, :3, 3], axis=0).max() < 0.0001
        assert np.ptp(clasp[:, :3, :3], axis=0).max() > 0.083
        if name == "Attack":
            mark = pan("Alms")[:, :3, 3]
            assert mark[:, 1].argmin() == 48
            assert np.linalg.norm(mark[48] - [0, -2.164, 1.195]) < 0.001
    if actor == "hewin_cot":

        def hewincot_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Mallet",
            "Bed",
            "Trundle",
            "Beard",
            "Sprig.1",
            "Sprig.-1",
            "Halo",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(hewincot_track(parent)) @ hewincot_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = hewincot_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.1", "Bed")
        pinned("Hand.-1", "Mallet")
        pinned("Head", "Beard")
        if name == "Victory":
            slide = np.linalg.inv(hewincot_track("Bed")) @ hewincot_track("Trundle")
            assert (
                np.linalg.norm(slide[:, :3, 3] - slide[0, :3, 3], axis=1).max() > 0.15
            )

    if actor == "garn_of_the_quench":

        def garn_pose(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            grip_length = np.linalg.norm(
                garn_pose(f"Forearm.{s}")[:, :3, 3] - garn_pose(f"Hand.{s}")[:, :3, 3],
                axis=1,
            )
            assert np.ptp(grip_length) < 0.001
            if name == "Move":
                assert np.ptp(garn_pose(f"Foot.{s}")[:, 2, 3]) > 0.183
            if name == "Attack":
                assert np.ptp(garn_pose(f"Foot.{s}"), axis=0).max() < 0.001
        handle = np.linalg.inv(garn_pose("Hand.-1")) @ garn_pose("Bucket")
        assert np.ptp(handle, axis=0)[:3, 3].max() < 0.001
        quench = garn_pose("Quench")
        boil = np.linalg.norm(quench[:, :3, 0], axis=1)
        if name == "Attack":
            assert np.linalg.norm(quench[67, :3, 3] - [0, -2.264, 0.047]) < 0.001
            assert boil[56] < 0.002 and boil[67] > 0.999 and boil[93] < 0.002
            water = garn_pose("Steam")
            assert water[67, 1, 3] < -1.37
            assert water[67, 2, 3] > garn_pose("Bucket")[67, 2, 3] + 0.113
            for j in range(6):
                pour = garn_pose(f"Pour.{j}")
                assert (
                    np.linalg.norm(pour[61 + j, :3, 3] - water[61 + j, :3, 3]) < 0.002
                )
                assert abs(pour[67 + j, 1, 3] + 2.264) < 0.002
        else:
            assert boil.max() < 0.002

    if actor == "pith_adder":

        def adder_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(adder_track(f"Forearm.{s}")) @ adder_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = adder_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Thumb.{s}", f"Apron.{s}"} <= moving
        for parent, child in [("Hand.-1", "Lantern"), ("Hand.1", "Fork")]:
            grip = np.linalg.inv(adder_track(parent)) @ adder_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        pivot = adder_track("Fork")
        jaw = (pivot @ np.array([0, 0.418, 0, 1]))[:, :3]
        if name == "Attack":
            assert np.ptp(jaw[:, 1]) > 0.687
            assert 46 <= jaw[:, 1].argmin() <= 53
        assert {
            "Tail.5",
            "Whisper",
            "Halo",
            "Ear.1",
            "Ear.-1",
            "Fork",
            "Lantern",
        } <= moving

    if actor == "missus_dread":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in ["Silk.6", "End.-1", "Jaw", "Third", "Cage.2", "Hang.-1", "Voice.5"]:
            assert n in moving, n
        if name == "Attack":
            for i in range(3):
                a = track(f"Wail.{i}")
                j = a[:, 1, 3].argmin()
                assert (
                    j == (44, 50, 57)[i]
                    and a[j, 1, 3] < -2.38
                    and abs(a[j, 0, 3]) < 0.25
                )
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "kessa_dulm":

        def signed(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            b = signed(f"Forearm.{s}")
            a = signed(f"Cuff.{s}")
            assert np.ptp(np.linalg.inv(b) @ a, axis=0).max() < 0.0001
        if name == "Move":
            feet = [signed(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.358
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(signed(f"Foot.{s}"), axis=0).max() < 0.0001
            tip = (
                signed("Lantern")
                @ np.linalg.inv(np.array(rig.data.bones["Lantern"].matrix_local))
                @ np.array([-0.564, -0.346, 1.064, 1])
            )
            assert np.allclose(tip[82, :3], [0.03, -1.812, 1.275], atol=0.001)
        assert (
            np.ptp(
                (np.linalg.inv(signed("Hand.-1")) @ signed("Lantern"))[:, :3, 3], axis=0
            ).max()
            < 0.0001
        )
        if name == "Victory":
            assert (
                np.ptp(
                    (np.linalg.inv(signed("Lantern")) @ signed("Verse")), axis=0
                ).max()
                > 0.619
            )

    if actor == "dissy_elder":

        def vigil(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Tie", "Shears", "Reject", "Hand.1", "Hand.-1"} | {
            f"Tag.{j}" for j in range(3)
        } | {f"Spool.{j}" for j in range(3)} <= moving
        for s in (-1, 1):
            foot = vigil(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.138
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
        for j in range(3):
            tag = np.linalg.inv(vigil("Hand.1")) @ vigil(f"Tag.{j}")
            assert np.ptp(tag[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(tag[:, :3, :3], axis=0).max() > 0.081
        if name == "Attack":
            mark = vigil("Reject")[:, :3, 3]
            assert mark[:, 1].argmin() == 48
            assert np.linalg.norm(mark[48] - [0, -1.986, 1.224]) < 0.001
    if actor == "gill_yander":

        def gillyander_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Fallow", "Anchor", "Hawse", "Pennant", "Sail"} <= moving

        def pinned(parent, child):
            local = np.linalg.inv(gillyander_track(parent)) @ gillyander_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = gillyander_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.1", "Fallow")
        pinned("Hand.-1", "Hawse")
        pinned("Hawse", "Anchor")
        pinned("Fallow", "Sail")
        if name == "Attack":
            line = gillyander_track("Anchor")[:, :3, 3]
            assert np.ptp(line[:, 1]) > 0.68

    if actor == "merrin_dale":

        def merrin_pose(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            grip_length = np.linalg.norm(
                merrin_pose(f"Forearm.{s}")[:, :3, 3]
                - merrin_pose(f"Hand.{s}")[:, :3, 3],
                axis=1,
            )
            assert np.ptp(grip_length) < 0.001
            if name == "Move":
                assert np.ptp(merrin_pose(f"Foot.{s}")[:, 2, 3]) > 0.158
            if name == "Attack":
                assert np.ptp(merrin_pose(f"Foot.{s}"), axis=0).max() < 0.001
            prop = merrin_pose("Ounce" if s < 0 else "Mould")
            assert (
                np.ptp(np.linalg.inv(merrin_pose(f"Hand.{s}")) @ prop, axis=0).max()
                < 0.001
            )
        flower = merrin_pose("Press")
        burst = np.linalg.norm(flower[:, :3, 0], axis=1)
        if name == "Attack":
            assert np.linalg.norm(flower[54, :3, 3] - [0, -2.125, 0.046]) < 0.001
            assert burst[42] < 0.002 and burst[54] > 0.999 and burst[76] < 0.002
            plate = merrin_pose("Mould")
            assert (
                plate[54, 1, 3] < -0.901 and plate[37, 2, 3] - plate[54, 2, 3] > 0.669
            )
            offering = np.linalg.inv(plate) @ merrin_pose("Ounce")
            assert np.linalg.norm(offering[24, :3, 3]) < 0.128
            in_mould_frame = offering[22:27, :3, 3] @ plate[0, :3, :3].T
            assert in_mould_frame[:, 1].max() < -0.081, in_mould_frame
        else:
            assert burst.max() < 0.002

    if actor == "orin_wakefield":

        def alto_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(alto_track(f"Forearm.{s}")) @ alto_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = alto_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Thumb.{s}", f"Apron.{s}", f"Cope.{s}", f"Gate.{s}"} <= moving
        for parent, child in [("Hand.-1", "Pipe"), ("Hand.1", "Lace")]:
            grip = np.linalg.inv(alto_track(parent)) @ alto_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        stone = (np.linalg.inv(alto_track("Pipe")) @ alto_track("Note.2"))[:, :3, 3]
        flight = np.linalg.norm(stone - stone[0], axis=1)
        if name == "Attack":
            assert flight.argmax() == 49 and flight.max() > 0.879
            assert np.max(flight[:40]) < 0.0001 and np.max(flight[68:]) < 0.0001
        else:
            assert flight.max() < 0.0001

    if actor == "mott_sumner":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in ["Wheel", "Loop.1", "Jaw", "Cloth", "Kit.-1", "Plait.1", "Wrap.-1"]:
            assert n in moving, n
        if name == "Attack":
            for i in range(9):
                assert f"Ray.{i}" in moving
            a = track("Noon")
            j = a[:, 1, 3].argmin()
            assert j == 55 and a[j, 1, 3] < -2.33 and abs(a[j, 0, 3]) < 0.01
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "gann_orlop":

        def runner(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        carriage = runner("Chair")
        for side in (-1, 1):
            palm = runner(f"Hand.{side}")
            assert np.ptp(np.linalg.inv(carriage) @ palm, axis=0).max() < 0.0001
            arm = f"Forearm.{side}"
            m = runner(arm) @ np.linalg.inv(np.array(rig.data.bones[arm].matrix_local))
            grip = m @ np.array([0.279 * side, -0.487, 1.384, 1])
            assert abs(grip[:, :3] - palm[:, :3, 3]).max() < 0.002
            for n, r in [("Wheel", 0.45), ("Caster", 0.09)]:
                bone = f"{n}.{side}"
                roll = runner(bone)
                assert np.abs(roll[:, 2, 3] - r).max() < 0.0001
                axes = roll @ np.linalg.inv(np.array(rig.data.bones[bone].matrix_local))
                angle = np.unwrap(np.arctan2(axes[:, 2, 1], axes[:, 1, 1]))
                run = roll[0, 1, 3] - roll[:, 1, 3]
                if name == "Move":
                    run += np.linspace(0, 2 * np.pi * 0.45, len(roll))
                assert np.abs((angle - angle[0]) * r - run).max() < 0.0002
        if name == "Move":
            feet = [runner(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.428
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(runner(f"Foot.{s}"), axis=0).max() < 0.0001
            tip = (
                carriage
                @ np.linalg.inv(np.array(rig.data.bones["Chair"].matrix_local))
                @ np.array([0, -1.469, 0.237, 1])
            )
            assert np.allclose(tip[74, :3], [0.0, -2.182, 0.237], atol=0.001)

    if actor == "rozel_hook":

        def foundry(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Whistle",
            "Elbow",
            "Blanket",
            "Keys",
            "Veil",
            "Cry",
            "Iris.1",
            "Iris.-1",
            "Hand.1",
            "Hand.-1",
        } | {f"Digit.{j}" for j in range(5)} <= moving
        for s in (-1, 1):
            foot = foundry(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.121
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
            teeth = np.stack(
                [foundry(f"Chain.{s}.{j}")[:, :3, 3] for j in range(11)], axis=1
            )
            lengths = np.linalg.norm(np.diff(teeth, axis=1), axis=2)
            assert lengths.max() < 0.051 and lengths.min() > 0.034, (
                name,
                lengths.min(),
                lengths.max(),
            )
        if name == "Attack":
            cry = foundry("Cry")[:, :3, 3]
            assert cry[:, 1].argmin() == 48
            assert np.linalg.norm(cry[48] - [0, -2.217, 1.279]) < 0.001
    if actor == "clem_arbour":

        def clemarbour_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Post", "Lens.1", "Lens.-1", "Door", "Curl", "Flask"} <= moving

        def pinned(parent, child):
            local = np.linalg.inv(clemarbour_track(parent)) @ clemarbour_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = clemarbour_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.1", "Post")
        pinned("Post", "Door")
        for i in range(5):
            pinned("Hand.-1", f"Claw.{i}")
        if name == "Attack":
            door = np.linalg.inv(clemarbour_track("Post")) @ clemarbour_track("Door")
            assert np.ptp(door[:, :3, :3], axis=0).max() > 1

    if actor == "loxley_nix":

        def loxley_pose(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            grip_length = np.linalg.norm(
                loxley_pose(f"Forearm.{s}")[:, :3, 3]
                - loxley_pose(f"Hand.{s}")[:, :3, 3],
                axis=1,
            )
            assert np.ptp(grip_length) < 0.001
            if name == "Move":
                assert np.ptp(loxley_pose(f"Foot.{s}")[:, 2, 3]) > 0.164
            if name == "Attack":
                assert np.ptp(loxley_pose(f"Foot.{s}"), axis=0).max() < 0.001
            echo = loxley_pose(f"Echo.{s}")
            flare = np.linalg.norm(echo[:, :3, 0], axis=1)
            if name == "Attack":
                hit = 39 if s < 0 else 59
                assert (
                    np.linalg.norm(echo[hit, :3, 3] - [s * 0.331, -2.282, 0.043])
                    < 0.001
                )
                assert (
                    flare[hit] > 0.999
                    and flare[hit - 9] < 0.002
                    and flare[hit + 17] < 0.002
                )
                assert loxley_pose(f"Hand.{s}")[hit, 1, 3] < -0.8
            else:
                assert flare.max() < 0.002
        assert (
            np.ptp(
                np.linalg.inv(loxley_pose("Hand.-1")) @ loxley_pose("Fork"), axis=0
            ).max()
            < 0.001
        )
        assert np.ptp(np.linalg.det(loxley_pose("Throat")[:, :3, :3])) > 0.111

    if actor == "drex_vanta":

        def vanta_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(vanta_track(f"Forearm.{s}")) @ vanta_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = vanta_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Thumb.{s}", f"Apron.{s}"} <= moving
        for parent, child in [("Hand.-1", "Crescent"), ("Hand.1", "Step.0")]:
            grip = np.linalg.inv(vanta_track(parent)) @ vanta_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        pivot = vanta_track("Crescent")
        jaw = (pivot @ np.array([0, 0.816, 0, 1]))[:, :3]
        if name == "Attack":
            assert np.ptp(jaw[:, 1]) > 1.26
            assert 46 <= jaw[:, 1].argmin() <= 53
        assert {"Fuchsia", "Cyan", "Step.4", "Laughter", "Step.0", "Crescent"} <= moving

    if actor == "zella_krait":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in [
            "Skirt",
            "Harp.1.2",
            "Jaw",
            "Wire.1",
            "Eye.1",
            "Pendant.-1",
            "Shard.7",
        ]:
            assert n in moving, n
        if name == "Attack":
            for s in (-1, 1):
                a = track(f"Return.{s}")
                j = a[:, 1, 3].argmin()
                assert (
                    j == (54 if s < 0 else 59)
                    and a[j, 1, 3] < -2.46
                    and abs(a[j, 0, 3]) < 0.15
                )
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "orvis_cole":

        def signed(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            b = signed(f"Forearm.{s}")
            a = signed(f"Cuff.{s}")
            assert np.ptp(np.linalg.inv(b) @ a, axis=0).max() < 0.0001
        if name == "Move":
            feet = [signed(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.358
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(signed(f"Foot.{s}"), axis=0).max() < 0.0001
        for child, parent in [("Folio", "Hand.1"), ("Quill", "Hand.-1")]:
            assert (
                np.ptp(np.linalg.inv(signed(parent)) @ signed(child), axis=0).max()
                < 0.0001
            )
        paper = np.linalg.inv(signed("Folio")) @ signed("Leaf")
        assert np.ptp(paper[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            tip = (
                signed("Folio")
                @ np.linalg.inv(np.array(rig.data.bones["Folio"].matrix_local))
                @ np.array([0.428, -0.536, 1.249, 1])
            )
            assert np.allclose(tip[80, :3], [-0.221, -1.679, 1.253], atol=0.001)
        if name == "Victory":
            assert np.ptp(paper, axis=0).max() > 1.816

    if actor == "olo_bestwick":

        def court(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Sack",
            "Beard",
            "Petition",
            "Ribbon",
            "Sash",
            "Hand.1",
            "Hand.-1",
            "Bell",
        } | {f"Appeal.{j}" for j in range(13)} <= moving
        for s in (-1, 1):
            foot = court(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.146
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
        grip = (np.linalg.inv(court("Chest")) @ court("Hand.-1"))[:, :3, 3]
        assert np.ptp(grip, axis=0).max() < 0.0001
        if name == "Attack":
            seal = court("Petition")[:, :3, 3]
            assert seal[:, 1].argmin() == 48
            assert np.linalg.norm(seal[48] - [0, -2.174, 1.208]) < 0.001
            bell = np.linalg.inv(court("Root")) @ court("Bell")
            assert np.ptp(bell[:, :3, :3], axis=0).max() > 0.45
    if actor == "iva_suttle":

        def ivasuttle_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Kettle", "Tray", "Steam", "Sixth", "Shawl", "Cord.1"} <= moving

        def pinned(parent, child):
            local = np.linalg.inv(ivasuttle_track(parent)) @ ivasuttle_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = ivasuttle_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.1", "Tray")
        pinned("Hand.-1", "Kettle")
        pinned("Tray", "Sixth")
        for i in range(5):
            pinned("Root", f"Cup.{i}")
        if name == "Attack":
            ice = np.linalg.inv(ivasuttle_track("Sixth")) @ ivasuttle_track("Crystal")
            assert np.ptp(ice[:, :3, 3], axis=0).max() > 0.114

    if actor == "wendell_vick":

        def vick_pose(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            grip_length = np.linalg.norm(
                vick_pose(f"Forearm.{s}")[:, :3, 3] - vick_pose(f"Hand.{s}")[:, :3, 3],
                axis=1,
            )
            assert np.ptp(grip_length) < 0.001
            if name == "Move":
                assert np.ptp(vick_pose(f"Foot.{s}")[:, 2, 3]) > 0.119
            if name == "Attack":
                assert np.ptp(vick_pose(f"Foot.{s}"), axis=0).max() < 0.001
        tremor = np.linalg.inv(vick_pose("Head")) @ vick_pose("Lip")
        assert np.ptp(tremor, axis=0)[:3, 3].max() > 0.0024
        grip = np.linalg.inv(vick_pose("Hand.1")) @ vick_pose("Letters")
        assert np.ptp(grip, axis=0)[:3, 3].max() < 0.001
        for j, x in enumerate([-0.29, 0.29, -0.18, 0.18, -0.08, 0.08]):
            seal_matrix = vick_pose(f"Mark.{j}")
            impression = np.linalg.norm(seal_matrix[:, :3, 0], axis=1)
            if name == "Attack":
                hit = 31 + 7 * j
                assert (
                    np.linalg.norm(seal_matrix[hit, :3, 3] - [x, -2.041, 0.043]) < 0.001
                )
                assert (
                    impression[hit] > 0.999
                    and impression[hit - 5] < 0.002
                    and impression[hit + 7] < 0.002
                )
                tip = vick_pose("Hand.-1")
                assert tip[hit, 2, 3] < tip[hit - 3, 2, 3] - 0.063
            else:
                assert impression.max() < 0.002

    if actor == "idra_keat":

        def keat_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(keat_track(f"Forearm.{s}")) @ keat_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = keat_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Thumb.{s}", f"Apron.{s}", f"Train.{s}", f"Drop.{s}"} <= moving
        for parent, child in [("Hand.-1", "Mirror"), ("Hand.1", "Recipe")]:
            grip = np.linalg.inv(keat_track(parent)) @ keat_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        stone = (np.linalg.inv(keat_track("Mirror")) @ keat_track("Reflection"))[
            :, :3, 3
        ]
        flight = np.linalg.norm(stone - stone[0], axis=1)
        if name == "Attack":
            assert flight.argmax() == 49 and flight.max() > 1.47
            assert np.max(flight[:35]) < 0.0001 and np.max(flight[62:]) < 0.0001
        else:
            assert flight.max() < 0.0001

    if actor == "saela_ryne":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in ["Rim", "Salt", "Jaw", "Knot", "Gear.-1", "Silk", "Lock.1.2"]:
            assert n in moving, n
        if name == "Attack":
            for i in range(6):
                assert all(f"{s}.{i}" in moving for s in ("Line", "Bell", "Tongue"))
            a = track("Echo")
            j = a[:, 1, 3].argmin()
            assert j == 56 and a[j, 1, 3] < -2.4 and abs(a[j, 0, 3]) < 0.12
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "renna_vale":

        def signed(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            b = signed(f"Forearm.{s}")
            a = signed(f"Cuff.{s}")
            assert np.ptp(np.linalg.inv(b) @ a, axis=0).max() < 0.0001
        if name == "Move":
            feet = [signed(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.358
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(signed(f"Foot.{s}"), axis=0).max() < 0.0001
            tip = (
                signed("Tally.3")
                @ np.linalg.inv(np.array(rig.data.bones["Tally.3"].matrix_local))
                @ np.array([-0.391, -0.102, 0.788, 1])
            )
            assert np.allclose(tip[74, :3], [0.184, -1.484, 1.345], atol=0.001)
        for i in range(6):
            child = np.linalg.inv(signed("Ring")) @ signed(f"Tally.{i}")
            assert np.ptp(child[:, :3, 3], axis=0).max() < 0.0001
            if name == "Victory":
                j = 24 + i * 13
                assert np.ptp(child[j : j + 12], axis=0).max() > 0.491
        assert (
            np.ptp(
                (np.linalg.inv(signed("Hand.-1")) @ signed("Ring"))[:, :3, 3], axis=0
            ).max()
            < 0.0001
        )

    if actor == "alwynn_rusk":

        def orchard(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Sap",
            "Seed",
            "Braid",
            "Purse",
            "Hand.1",
            "Hand.-1",
            "Curl.1",
            "Curl.-1",
        } | {f"Pit.{j}" for j in range(5)} <= moving
        for s in (-1, 1):
            foot = orchard(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.14
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
        if name == "Attack":
            fig = orchard("Seed")[:, :3, 3]
            assert fig[:, 1].argmin() == 48
            assert np.linalg.norm(fig[48] - [0, -1.947, 1.119]) < 0.001
            pit = (np.linalg.inv(orchard("Seed")) @ orchard("Pit.1"))[:, :3, 3]
            assert np.linalg.norm(pit[48] - pit[0]) > 0.098
    if actor == "nel_hartwood":

        def nelhartwood_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Riser", "Cage", "Burner", "Flame", "Wrap", "Flag"} <= moving

        def pinned(parent, child):
            local = np.linalg.inv(nelhartwood_track(parent)) @ nelhartwood_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = nelhartwood_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.1", "Riser")
        pinned("Hand.-1", "Cage")
        pinned("Riser", "Burner")
        for s in [-1, 1]:
            pinned("Head", f"Braid.{s}")
        if name == "Attack":
            fire = np.linalg.inv(nelhartwood_track("Burner")) @ nelhartwood_track(
                "Flame"
            )
            assert np.ptp(fire[:, :3, 3], axis=0).max() > 0.121

    if actor == "roderick_guile":

        def guile_pose(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            grip_length = np.linalg.norm(
                guile_pose(f"Forearm.{s}")[:, :3, 3]
                - guile_pose(f"Hand.{s}")[:, :3, 3],
                axis=1,
            )
            assert np.ptp(grip_length) < 0.001
            if name == "Move":
                assert np.ptp(guile_pose(f"Foot.{s}")[:, 2, 3]) > 0.18
            if name == "Attack":
                assert np.ptp(guile_pose(f"Foot.{s}"), axis=0).max() < 0.001
            prop = guile_pose("Skillet" if s < 0 else "Pinch")
            handle = np.linalg.inv(guile_pose(f"Hand.{s}")) @ prop
            assert np.ptp(handle, axis=0)[:3, 3].max() < 0.001
            if s < 0:
                assert np.ptp(handle, axis=0).max() < 0.001
        for joint_name, tip, hit, beg, end in [
            ("Salt", "Pinch", 37, 28, 54),
            ("Heat", "Sand", 57, 49, 78),
        ]:
            splash = guile_pose(joint_name)
            pulse = np.linalg.norm(splash[:, :3, 0], axis=1)
            if name == "Attack":
                assert np.linalg.norm(splash[hit, :3, 3] - [0, -2.151, 0.043]) < 0.001
                assert pulse[hit] > 0.999 and pulse[beg] < 0.002 and pulse[end] < 0.002
                assert guile_pose(tip)[hit, 1, 3] < -0.87
            else:
                assert pulse.max() < 0.002
            for j in range(3):
                cloud = guile_pose(f"{joint_name}.{j}")
                release = hit - 6 + j
                if name == "Attack":
                    assert (
                        np.linalg.norm(
                            cloud[release, :3, 3] - guile_pose(tip)[release, :3, 3]
                        )
                        < 0.002
                    )
                    assert (
                        np.linalg.norm(
                            cloud[hit + j, :3, 3] - [(j - 1) * 0.136, -2.151, 0.107]
                        )
                        < 0.002
                    )
                else:
                    assert np.linalg.norm(cloud[:, :3, 0], axis=1).max() < 0.002

    if actor == "mort_tagley":

        def tagley_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(tagley_track(f"Forearm.{s}")) @ tagley_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = tagley_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Thumb.{s}", f"Apron.{s}"} <= moving
        for parent, child in [("Hand.-1", "Fork"), ("Hand.1", "Board")]:
            grip = np.linalg.inv(tagley_track(parent)) @ tagley_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        pivot = tagley_track("Fork")
        jaw = (pivot @ np.array([0, 0.373, 0, 1]))[:, :3]
        if name == "Attack":
            assert np.ptp(jaw[:, 1]) > 0.687
            assert 46 <= jaw[:, 1].argmin() <= 53
        assert {
            "Cloak",
            "Whisker.1",
            "Whisker.-1",
            "Tag.0",
            "Tag.5",
            "Board",
            "Fork",
        } <= moving

    if actor == "prent_lowes":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in [
            "Balance",
            "Cuff.1",
            "Pan.1",
            "Jaw",
            "Horn",
            "Beard",
            "Purse",
            "Flame",
            "Tie",
        ]:
            assert n in moving, n
        if name == "Attack":
            for i in range(3):
                a = track(f"Call.{i}")
                j = a[:, 1, 3].argmin()
                assert (
                    44 + i * 5 <= j <= 49 + i * 5
                    and a[j, 1, 3] < -2.18 - i * 0.168
                    and abs(a[j, 0, 3]) < 0.49
                ), (i, j, a[j, :3, 3])
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "venna_sallow":

        def signed(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            b = signed(f"Forearm.{s}")
            a = signed(f"Cuff.{s}")
            assert np.ptp(np.linalg.inv(b) @ a, axis=0).max() < 0.0001
        if name == "Move":
            feet = [signed(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.358
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(signed(f"Foot.{s}"), axis=0).max() < 0.0001
        for child, parent in [
            ("Scale", "Hand.1"),
            ("Boot.-1", "Hand.-1"),
            ("Boot.1", "Hand.-1"),
            ("Pan", "Scale"),
        ]:
            loc = np.linalg.inv(signed(parent)) @ signed(child)
            assert np.ptp(loc[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            tip = (
                signed("Pan")
                @ np.linalg.inv(np.array(rig.data.bones["Pan"].matrix_local))
                @ np.array([0.945, -0.454, 1.99, 1])
            )
            assert np.allclose(tip[84, :3], [-0.097, -1.933, 1.129], atol=0.001)
            assert (
                np.ptp((np.linalg.inv(signed("Scale")) @ signed("Pan")), axis=0).max()
                > 0.243
            )
        if name == "Victory":
            assert (
                np.ptp((np.linalg.inv(signed("Head")) @ signed("Lip")), axis=0).max()
                > 0.167
            )

    if actor == "polly_chimewell":

        def hymn(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Crest",
            "Bill",
            "Verse",
            "Tail",
            "Hand.1",
            "Hand.-1",
            "Leaf",
        } | {f"Primary.{j}" for j in range(4)} | {
            f"Link.{j}" for j in range(22)
        } <= moving
        for s in (-1, 1):
            foot = hymn(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.14
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
        chain = np.stack(
            [hymn(f"Link.{j}")[:, :3, 3] for j in range(22)] + [hymn("Leaf")[:, :3, 3]],
            axis=1,
        )
        lengths = np.linalg.norm(np.diff(chain, axis=1), axis=2)
        assert lengths.max() < 0.046 and lengths.min() > 0.032, (
            name,
            lengths.min(),
            lengths.max(),
        )
        if name == "Attack":
            note = hymn("Verse")[:, :3, 3]
            assert note[:, 1].argmin() == 48
            assert np.linalg.norm(note[48] - [0, -2.064, 1.39]) < 0.001
            assert (
                np.ptp(
                    (np.linalg.inv(hymn("Head")) @ hymn("Bill"))[:, :3, :3], axis=0
                ).max()
                > 0.31
            )
    if actor == "eckel_tyne":

        def tyne_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Wing.1",
            "Wing.-1",
            "Ear.1",
            "Ear.-1",
            "Spoon",
            "Moth",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(tyne_track(parent)) @ tyne_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = tyne_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
            pinned("Head", f"Ear.{s}")
            pinned(f"Wing.{s}", f"Fold.{s}")
            pinned("Beam", f"Pan.{s}")
        pinned("Hand.1", "Steelyard")
        pinned("Hand.-1", "Spoon")
        pinned("Steelyard", "Beam")
        if name == "Attack":
            flight = np.linalg.inv(tyne_track("Pan.1")) @ tyne_track("Moth")
            assert np.ptp(flight[:, :3, 3], axis=0).max() > 0.081

    if actor == "sylva_churn":

        def sylva_pose(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            grip_length = np.linalg.norm(
                sylva_pose(f"Forearm.{s}")[:, :3, 3]
                - sylva_pose(f"Hand.{s}")[:, :3, 3],
                axis=1,
            )
            assert np.ptp(grip_length) < 0.001
            if name == "Move":
                assert np.ptp(sylva_pose(f"Foot.{s}")[:, 2, 3]) > 0.16
            if name == "Attack":
                assert np.ptp(sylva_pose(f"Foot.{s}"), axis=0).max() < 0.001
            prop = sylva_pose("Mallet" if s < 0 else "Nail")
            assert (
                np.ptp(np.linalg.inv(sylva_pose(f"Hand.{s}")) @ prop, axis=0).max()
                < 0.001
            )
        joint_flash = sylva_pose("Mortise")
        pulse = np.linalg.norm(joint_flash[:, :3, 0], axis=1)
        if name == "Attack":
            for hit, level in [(31, 0.677), (42, 0.831), (53, 1)]:
                assert (
                    np.linalg.norm(joint_flash[hit, :3, 3] - [0, -2.019, 0.045]) < 0.001
                )
                assert abs(pulse[hit] - level) < 0.001 and pulse[hit - 5] < 0.002
                assert sylva_pose("Mallet")[hit, 1, 3] < -0.879
                assert (
                    sylva_pose("Mallet")[hit, 2, 3]
                    < sylva_pose("Mallet")[hit - 5, 2, 3] - 0.22
                )
        else:
            assert pulse.max() < 0.002

    if actor == "dorn_crofter":

        def crofter_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(crofter_track(f"Forearm.{s}")) @ crofter_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = crofter_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Thumb.{s}", f"Apron.{s}"} <= moving
        for parent, child in [("Hand.-1", "Ladle"), ("Hand.1", "Bowl")]:
            grip = np.linalg.inv(crofter_track(parent)) @ crofter_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        pivot = crofter_track("Ladle")
        jaw = (pivot @ np.array([0, 0.373, 0, 1]))[:, :3]
        if name == "Attack":
            assert np.ptp(jaw[:, 1]) > 0.687
            assert 46 <= jaw[:, 1].argmin() <= 53
        assert {"Pantry.1", "Pantry.-1", "Ear.1", "Ear.-1", "Bowl", "Ladle"} <= moving

    if actor == "tavia_rindle":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in [
            "Basin",
            "Ear.1",
            "Tail.5",
            "Jaw",
            "Eye.1",
            "Doll",
            "Brush",
            "Shoe.2",
            "Tear",
        ]:
            assert n in moving, n
        if name == "Attack":
            for i in range(6):
                a = track(f"Spill.{i}")
                assert (
                    a[:, 1, 3].min() < (-2.42 if i == 4 else -2.1)
                    and a[:, 1, 3].argmin() == [46, 48, 49, 50, 52, 53][i]
                )
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "old_varkel":

        def signed(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            b = signed(f"Forearm.{s}")
            a = signed(f"Cuff.{s}")
            assert np.ptp(np.linalg.inv(b) @ a, axis=0).max() < 0.0001
        if name == "Move":
            feet = [signed(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.358
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(signed(f"Foot.{s}"), axis=0).max() < 0.0001
        for child, parent in [
            ("Rack", "Hand.1"),
            ("Pair.0", "Hand.-1"),
            ("Pair.1", "Hand.-1"),
            ("Light", "Rack"),
        ]:
            loc = np.linalg.inv(signed(parent)) @ signed(child)
            assert np.ptp(loc[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            tip = (
                signed("Pair.1")
                @ np.linalg.inv(np.array(rig.data.bones["Pair.1"].matrix_local))
                @ np.array([-0.447, -0.632, 1.18, 1])
            )
            assert np.allclose(tip[73, :3], [0.119, -1.997, 1.358], atol=0.001)
            assert (
                np.ptp(
                    (np.linalg.inv(signed("Pair.0")) @ signed("Pair.1")), axis=0
                ).max()
                > 0.243
            )
        if name == "Victory":
            assert (
                np.ptp((np.linalg.inv(signed("Head")) @ signed("Tongue")), axis=0).max()
                > 0.227
            )

    if actor == "hobbis_wax":

        def kiln(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Halo",
            "Medal",
            "Eye.1",
            "Eye.-1",
            "Print",
            "Hand.1",
            "Hand.-1",
            "Script.1",
            "Script.-1",
            "Roll.1",
            "Roll.-1",
        } | {f"Digit.{j}" for j in range(5)} | {f"Drip.{j}" for j in range(5)} <= moving
        for s in (-1, 1):
            foot = kiln(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.14
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
            eye = np.linalg.inv(kiln("Hand.1")) @ kiln(f"Eye.{s}")
            assert np.ptp(eye[:, :3, :3], axis=0).max() > 0.138
        for j in range(5):
            finger = np.linalg.inv(kiln("Hand.1")) @ kiln(f"Digit.{j}")
            assert np.ptp(finger[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(finger[:, :3, :3], axis=0).max() > 0.084
        if name == "Attack":
            mark = kiln("Print")[:, :3, 3]
            assert mark[:, 1].argmin() == 48
            assert np.linalg.norm(mark[48] - [0, -2.112, 1.176]) < 0.001
    if actor == "sut_the_underclerk":

        def kiln_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Scroll",
            "Quill",
            "Drip",
            "Stole.1",
            "Bell.1",
            "List",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(kiln_track(parent)) @ kiln_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = kiln_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.1", "Scroll")
        pinned("Hand.-1", "Seal")
        pinned("Head", "Quill")
        pinned("Scroll", "List")
        if name == "Attack":
            ink = np.linalg.inv(kiln_track("Quill")) @ kiln_track("Drip")
            assert np.ptp(ink[:, :3, 3], axis=0).max() > 0.161

    if actor == "avice_carrow":

        def avice_pose(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            grip_length = np.linalg.norm(
                avice_pose(f"Forearm.{s}")[:, :3, 3]
                - avice_pose(f"Hand.{s}")[:, :3, 3],
                axis=1,
            )
            assert np.ptp(grip_length) < 0.001
            if name == "Move":
                assert np.ptp(avice_pose(f"Foot.{s}")[:, 2, 3]) > 0.144
            if name == "Attack":
                assert np.ptp(avice_pose(f"Foot.{s}"), axis=0).max() < 0.001
            handle = np.linalg.inv(avice_pose(f"Hand.{s}")) @ avice_pose(f"Lamp.{s}")
            assert np.ptp(handle, axis=0)[:3, 3].max() < 0.001
            assert np.ptp(handle, axis=0)[:3, :3].max() > 0.041
            vigil = avice_pose(f"Vigil.{s}")
            flash = np.linalg.norm(vigil[:, :3, 0], axis=1)
            if name == "Attack":
                contact = 52 if s > 0 else 39
                assert (
                    np.linalg.norm(vigil[contact, :3, 3] - [s * 0.325, -2.046, 0.046])
                    < 0.001
                )
                assert (
                    flash[contact - 7] < 0.002
                    and flash[contact] > 0.999
                    and flash[contact + 17] < 0.002
                )
                assert avice_pose(f"Lamp.{s}")[contact, 1, 3] < -0.789
                assert abs(avice_pose(f"Lamp.{s}")[contact, 0, 3] - s * 0.325) < 0.012
            else:
                assert flash.max() < 0.002
        wicks = [avice_pose(f"Wick.{s}")[:, :3, 3] for s in [-1, 1]]
        assert np.linalg.norm(wicks[0] - wicks[1], axis=1).min() > 0.45
        assert min(w[:, 2].min() for w in wicks) > 0.389

    if actor == "fenn_docket":

        def docket_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(docket_track(f"Forearm.{s}")) @ docket_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = docket_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {
                f"Thumb.{s}",
                f"Apron.{s}",
                f"Wing.{s}",
                f"Fan.{s}",
                f"Key.{s}",
            } <= moving
        for parent, child in [
            ("Hand.-1", "Quill"),
            ("Quill", "Plume"),
            ("Hand.1", "Ledger"),
            ("Ledger", "Key.1"),
            ("Ledger", "Key.-1"),
        ]:
            grip = np.linalg.inv(docket_track(parent)) @ docket_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        stone = (np.linalg.inv(docket_track("Quill")) @ docket_track("Ink"))[:, :3, 3]
        flight = np.linalg.norm(stone - stone[0], axis=1)
        if name == "Attack":
            assert flight.argmax() == 49 and flight.max() > 0.971
            assert np.max(flight[:40]) < 0.0001 and np.max(flight[63:]) < 0.0001
        else:
            assert flight.max() < 0.0001

    if actor == "maisy_kepp":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in [
            "Linen",
            "Scarf",
            "End",
            "Halo",
            "Jaw",
            "Eye.1",
            "Key",
            "Rosary",
            "Plait.1",
        ]:
            assert n in moving, n
        if name == "Attack":
            for i in range(11):
                assert f"Fold.{i}" in moving
            a = track("Warmth")
            assert a[:, 1, 3].min() < -2.09 and a[:, 1, 3].argmin() == 52
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "brenz_gloam":

        def ninth(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert (
            np.ptp(np.linalg.inv(ninth("Hand.1")) @ ninth("Tines"), axis=0).max()
            < 0.0001
        )
        for a, b in [("Hand.-1", "Ninth"), ("Ninth", "Hammer"), ("Ninth", "Delay")]:
            assert (
                np.ptp((np.linalg.inv(ninth(a)) @ ninth(b))[:, :3, 3], axis=0).max()
                < 0.0001
            )
        if name == "Move":
            feet = [ninth(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.419
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(ninth(f"Foot.{s}"), axis=0).max() < 0.0001
            for i in range(8):
                a = 3 + 8 * i
                toll = np.linalg.inv(ninth("Root")) @ ninth(f"Bell.{i}")
                assert np.ptp(toll[a : a + 8], axis=0).max() > 0.383
            locked = np.linalg.inv(ninth("Ninth")) @ ninth("Hammer")
            assert np.ptp(locked[64:77], axis=0).max() < 0.049
            assert np.ptp(locked[80:95], axis=0).max() > 0.397
            tip = (
                ninth("Hammer")
                @ np.linalg.inv(np.array(rig.data.bones["Hammer"].matrix_local))
                @ np.array([-0.638, -0.300, 0.951, 1])
            )
            assert np.allclose(tip[92, :3], [0.183, -1.923, 1.272], atol=0.001)

    if actor == "orxa_null":

        def echo(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Crown",
            "Jaw",
            "Note",
            "Hand.1",
            "Hand.-1",
            "Bell.1",
            "Bell.-1",
        } | {f"Digit.{j}" for j in range(5)} <= moving
        for s in (-1, 1):
            foot = echo(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.14
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
        for j in range(5):
            finger = np.linalg.inv(echo("Hand.1")) @ echo(f"Digit.{j}")
            assert np.ptp(finger[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(finger[:, :3, :3], axis=0).max() > 0.084
        if name == "Attack":
            bead = echo("Note")[:, :3, 3]
            assert bead[:, 1].argmin() == 48
            assert np.linalg.norm(bead[48] - [0, -2.269, 1.281]) < 0.001
            jaw = np.linalg.inv(echo("Head")) @ echo("Jaw")
            assert np.ptp(jaw[:, :3, :3], axis=0).max() > 0.137
    if actor == "sable_trine":

        def trine_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Lens", "Arc.0", "Arc.1", "Arc.2", "Rain", "Shard"} <= moving

        def pinned(parent, child):
            local = np.linalg.inv(trine_track(parent)) @ trine_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = trine_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.1", "Scepter")
        pinned("Head", "Lens")
        for j in range(5):
            pinned("Hand.-1", f"Talon.{j}")
        if name == "Attack":
            drop = np.linalg.inv(trine_track("Hand.-1")) @ trine_track("Rain")
            assert np.linalg.norm(drop[50, :3, 3] - drop[0, :3, 3]) > 0.279
            for j in range(3):
                crown = np.linalg.inv(trine_track("Head")) @ trine_track(f"Arc.{j}")
                assert np.ptp(crown[:, :3, :3], axis=0).max() > 0.19

    if actor == "una_tillot":

        def beaker(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            ward_grip = np.linalg.norm(
                beaker(f"Forearm.{s}")[:, :3, 3] - beaker(f"Hand.{s}")[:, :3, 3], axis=1
            )
            assert np.ptp(ward_grip) < 0.001
            if name == "Move":
                assert np.ptp(beaker(f"Foot.{s}")[:, 2, 3]) > 0.141
            if name == "Attack":
                assert np.ptp(beaker(f"Foot.{s}"), axis=0).max() < 0.001
        assert (
            np.ptp(np.linalg.inv(beaker("Hand.1")) @ beaker("Seventh"), axis=0).max()
            < 0.001
        )
        for j in range(5):
            assert (
                np.ptp(
                    np.linalg.inv(beaker("Hand.-1")) @ beaker(f"Tine.{j}"), axis=0
                ).max()
                > 0.083
            )
        for j in range(6):
            assert (
                np.ptp(
                    np.linalg.inv(beaker("Root")) @ beaker(f"Cold.{j}"), axis=0
                ).max()
                > 0.061
            )
        for j, x in enumerate([-0.39, -0.26, -0.13, 0.13, 0.26, 0.39, 0.0]):
            steam = beaker(f"Pulse.{j}")
            boil = np.linalg.norm(steam[:, :3, 0], axis=1)
            if name == "Attack":
                rise = 31 + 7 * j
                assert np.linalg.norm(steam[rise, :3, 3] - [x, -2.093, 0.049]) < 0.001
                assert (
                    boil[rise - 5] < 0.002
                    and boil[rise] > 0.999
                    and boil[rise + 13] < 0.002
                )
            else:
                assert boil.max() < 0.002

    if actor == "iskar_fettle":

        def fettle_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(fettle_track(f"Forearm.{s}")) @ fettle_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = fettle_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Thumb.{s}", f"Apron.{s}"} <= moving
        for parent, child in [("Hand.-1", "Wrench"), ("Wrench", "Cradle")]:
            grip = np.linalg.inv(fettle_track(parent)) @ fettle_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        pivot = fettle_track("Wrench")
        jaw = (pivot @ np.array([0, 1.325, 0, 1]))[:, :3]
        if name == "Attack":
            assert np.ptp(jaw[:, 1]) > 1.4
            assert 46 <= jaw[:, 1].argmin() <= 53
        assert {"Sling", "Cradle", "Wrench"} <= moving

    if actor == "tove_brail":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in [
            "Saucer",
            "Bellows",
            "Chimney",
            "Jaw",
            "Lens.-1",
            "Hose.1",
            "Spring",
            "Chime.5",
            "Claw.4",
            "Tine.0",
        ]:
            assert n in moving, n
        if name == "Attack":
            for i in range(3):
                a = track(f"Note.{i}")
                assert a[:, 1, 3].argmin() == 47 + i * 5 and a[:, 1, 3].min() < -2.31
                assert np.linalg.norm(a[47 + i * 5, :3, 0]) > 1.12
            for i in range(5):
                assert f"Claw.{i}" in moving and f"Tine.{i}" in moving
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "damra_kite":

        def dive(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert (
            np.ptp(np.linalg.inv(dive("Hand.1")) @ dive("Bread"), axis=0).max() < 0.0001
        )
        links = ["Hand.-1"] + [f"Link.{i}" for i in range(6)] + ["Ring"]
        for a, b in zip(links, links[1:]):
            assert (
                np.ptp((np.linalg.inv(dive(a)) @ dive(b))[:, :3, 3], axis=0).max()
                < 0.0001
            )
        if name == "Move":
            feet = [dive(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.407
        if name == "Victory":
            assert (
                np.ptp((np.linalg.inv(dive("Chest")) @ dive("Tether")), axis=0).max()
                > 0.411
            )
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(dive(f"Foot.{s}"), axis=0).max() < 0.0001
            tip = (
                dive("Ring")
                @ np.linalg.inv(np.array(rig.data.bones["Ring"].matrix_local))
                @ np.array([-0.424, -0.067, 0.121, 1])
            )
            assert np.allclose(tip[67, :3], [0.224, -1.843, 1.479], atol=0.001)

    if actor == "linnet_gowe":

        def bailiff(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Brush", "Crumbs", "Cape", "Hand.1", "Hand.-1"} | {
            f"Mouse.{j}" for j in range(3)
        } | {f"Tail.{j}" for j in range(3)} <= moving
        for s in (-1, 1):
            foot = bailiff(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.137
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
        for j in range(3):
            anchor = bailiff("Hand.1" if j < 2 else "Chest")
            mouse = np.linalg.inv(anchor) @ bailiff(f"Mouse.{j}")
            assert np.ptp(mouse[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(mouse[:, :3, :3], axis=0).max() > 0.085
        if name == "Attack":
            flour = bailiff("Crumbs")[:, :3, 3]
            assert flour[:, 1].argmin() == 48
            assert np.linalg.norm(flour[48] - [0, -2.133, 1.132]) < 0.001
    if actor == "kiva_meade":

        def meade_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Pipe",
            "Finger.0",
            "Finger.4",
            "Gate",
            "Veil",
            "Keys",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(meade_track(parent)) @ meade_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = meade_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.-1", "Pipe")
        pinned("Pipe", "Keys")
        pinned("Head", "Gate")
        for i in range(5):
            pinned("Hand.1", f"Finger.{i}")
            pinned(f"Finger.{i}", f"Curl.{i}")
            if name == "Attack":
                bends = np.linalg.inv(meade_track(f"Finger.{i}")) @ meade_track(
                    f"Curl.{i}"
                )
                assert np.ptp(bends[:, :3, :3], axis=0).max() > 0.41

    if actor == "lysa_odd":

        def lysa_pose(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            grip_length = np.linalg.norm(
                lysa_pose(f"Forearm.{s}")[:, :3, 3] - lysa_pose(f"Hand.{s}")[:, :3, 3],
                axis=1,
            )
            assert np.ptp(grip_length) < 0.001
            if name == "Move":
                assert np.ptp(lysa_pose(f"Foot.{s}")[:, 2, 3]) > 0.144
            if name == "Attack":
                assert np.ptp(lysa_pose(f"Foot.{s}"), axis=0).max() < 0.001
        assert (
            np.ptp(
                np.linalg.inv(lysa_pose("Hand.1")) @ lysa_pose("Ashwood"), axis=0
            ).max()
            < 0.001
        )
        assert (
            np.ptp(np.linalg.inv(lysa_pose("Hand.-1")) @ lysa_pose("Wool"), axis=0)[
                :3, 3
            ].max()
            < 0.001
        )
        lysa_gate = lysa_pose("Gate")
        scale = np.linalg.norm(lysa_gate[:, :3, 0], axis=1)
        if name == "Attack":
            assert np.linalg.norm(lysa_gate[46, :3, 3] - [0, -2.117, 0.043]) < 0.001
            assert scale[23] < 0.002 and scale[46] > 0.999 and scale[69] < 0.002
            for s in [-1, 1]:
                swings = np.linalg.inv(lysa_gate) @ lysa_pose(f"Door.{s}")
                assert np.linalg.norm(swings[46, :3, :3] - swings[35, :3, :3]) > 1.47
        else:
            assert scale.max() < 0.002

    if actor == "neris_cade":

        def boiler_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(boiler_track(f"Forearm.{s}")) @ boiler_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = boiler_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Thumb.{s}", f"Apron.{s}"} <= moving
        for parent, child in [("Hand.-1", "Skimmer"), ("Hand.1", "Pot")]:
            grip = np.linalg.inv(boiler_track(parent)) @ boiler_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        glow = np.linalg.norm(boiler_track("Steam")[:, :3, 0], axis=1)
        if name == "Attack":
            assert glow.argmax() == 49 and glow.max() > 0.999
            assert boiler_track("Skimmer")[49, 1, 3] < -0.679
        else:
            assert glow.max() < 0.001
        for j in range(4):
            assert f"Braid.{j}" in moving
        for j in range(5):
            assert f"Spoon.{j}" in moving

    if actor == "sidra_weft":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in [
            "Bail",
            "Chair",
            "Lantern",
            "Jaw",
            "Eye.1",
            "Penny.1",
            "Purse.-1",
            "Cane",
            "Flame",
        ]:
            assert n in moving, n
        for s, b in [(-1, "Bail"), (1, "Chair")]:
            mount = np.linalg.inv(track(b)) @ track(f"Hand.{s}")
            assert np.ptp(mount[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            a = track("Confession")
            assert a[:, 1, 3].argmin() == 55 and a[55, 1, 3] < -2.34
            scales = np.linalg.norm(a[:, :3, 0], axis=1)
            assert scales[0] < 0.001 and scales[55] > 1.62 and scales[-1] < 0.001
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "petra_doff":

        def wick(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert (
            np.ptp(np.linalg.inv(wick("Hand.-1")) @ wick("Sieve"), axis=0).max()
            < 0.0001
        )
        assert (
            np.ptp(
                (np.linalg.inv(wick("Sieve")) @ wick("Pour"))[:, :3, 3], axis=0
            ).max()
            < 0.0001
        )
        if name == "Move":
            feet = [wick(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.331
        if name == "Victory":
            hold = np.linalg.inv(wick("Chest")) @ wick("Hand.1")
            assert np.linalg.norm(np.ptp(hold[:, :3, 3], axis=0)) > 0.091
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(wick(f"Foot.{s}"), axis=0).max() < 0.0001
            tip = (
                wick("Drop")
                @ np.linalg.inv(np.array(rig.data.bones["Drop"].matrix_local))
                @ np.array([-0.456, -0.318 - 0.484, 0.403, 1])
            )
            assert np.allclose(tip[72, :3], [0.042, -2.052, 1.147], atol=0.001)

    if actor == "pavel_keat":

        def witness(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Monocle", "Quill", "Mark", "Page", "Hand.1", "Hand.-1"} | {
            f"Digit.{j}" for j in range(5)
        } <= moving
        for s in (-1, 1):
            foot = witness(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.112
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
        for j in range(5):
            knuckle = np.linalg.inv(witness("Hand.-1")) @ witness(f"Digit.{j}")
            assert np.ptp(knuckle[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            mark = witness("Mark")[:, :3, 3]
            assert mark[:, 1].argmin() == 48
            assert np.linalg.norm(mark[48] - [0, -2.053, 1.116]) < 0.001
    if actor == "yule_appen":

        def appen_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Tabor", "Beater.1", "Beater.-1", "Gourds", "Shroud"} <= moving

        def pinned(parent, child):
            local = np.linalg.inv(appen_track(parent)) @ appen_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = appen_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
            pinned(f"Hand.{s}", f"Beater.{s}")
            pinned(f"Beater.{s}", f"Knock.{s}")
            if name in ("Idle", "Attack"):
                delta = (
                    appen_track(f"Knock.{s}")[:, :3, 3] - appen_track("Tabor")[:, :3, 3]
                )
                impact = delta[
                    (0 if s < 0 else 58) if name == "Idle" else (31 if s < 0 else 19)
                ]
                assert (
                    abs(impact[2] - 0.046) < 0.001 and np.linalg.norm(impact[:2]) < 0.18
                ), impact
        if name == "Attack":
            assert appen_track("Knock.-1")[50, 1, 3] < -1.0

    if actor == "osse_bellam":

        def returning(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s, frame in [(-1, 41), (1, 53)]:
            d = np.linalg.norm(
                returning(f"Forearm.{s}")[:, :3, 3] - returning(f"Hand.{s}")[:, :3, 3],
                axis=1,
            )
            assert np.ptp(d) < 0.001
            if name == "Move":
                assert np.ptp(returning(f"Foot.{s}")[:, 2, 3]) > 0.149
            if name == "Attack":
                assert np.ptp(returning(f"Foot.{s}"), axis=0).max() < 0.001
            hand = returning(f"Caller.{s}")
            scale = np.linalg.norm(hand[:, :3, 0], axis=1)
            if name == "Attack":
                assert (
                    scale[frame - 8] < 0.002
                    and scale[frame] > 0.999
                    and scale[frame + 16] < 0.002
                )
                assert (
                    np.linalg.norm(hand[frame, :3, 3] - [s * 0.302, -1.948, 0.058])
                    < 0.001
                )
                for j in range(5):
                    assert (
                        np.ptp(
                            returning(f"Wave.{s}.{j}")[frame : frame + 6, :3, :3],
                            axis=0,
                        ).max()
                        > 0.411
                    )
            else:
                assert scale.max() < 0.002
        assert (
            np.ptp(np.linalg.inv(returning("Hand.1")) @ returning("List"), axis=0).max()
            < 0.001
        )
        for j in range(5):
            assert (
                np.ptp(
                    np.linalg.inv(returning("Hand.-1")) @ returning(f"Palm.{j}"), axis=0
                ).max()
                > 0.041
            )
        if name == "Attack":
            assert (
                np.ptp(
                    np.linalg.inv(returning("List")) @ returning("Name.2"), axis=0
                ).max()
                > 0.761
            )

    if actor == "ronnet_try":

        def carter_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(carter_track(f"Forearm.{s}")) @ carter_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = carter_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Thumb.{s}", f"Apron.{s}"} <= moving
        for parent, child in [("Hand.-1", "Crook"), ("Crook", "Bucket")]:
            grip = np.linalg.inv(carter_track(parent)) @ carter_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        stone = (np.linalg.inv(carter_track("Hand.1")) @ carter_track("Stone"))[
            :, :3, 3
        ]
        flight = np.linalg.norm(stone - stone[0], axis=1)
        if name == "Attack":
            assert flight.argmax() == 49 and flight.max() > 0.971
            assert np.max(flight[:38]) < 0.0001 and np.max(flight[70:]) < 0.0001
        else:
            assert flight.max() < 0.0001

    if actor == "petrel_wick":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in ["Line", "Lyre", "Knot.5", "Jaw", "Eye.1", "Plait.1", "Fringe.-1"]:
            assert n in moving, n
        for s, b in [(-1, "Line"), (1, "Lyre")]:
            mount = np.linalg.inv(track(b)) @ track(f"Hand.{s}")
            assert np.ptp(mount[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            for i in range(3):
                a = track(f"Echo.{i}")
                assert (
                    a[:, 1, 3].argmin() == [46, 52, 57][i] and a[:, 1, 3].min() < -2.28
                )
                assert np.linalg.norm(a[:, :3, 0], axis=1).max() > 0.985
            assert track("Knot.5")[:, 1, 3].min() < -1.60
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "gwen_skerry":

        def quay(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert (
            np.ptp(np.linalg.inv(quay("Hand.1")) @ quay("Rigging"), axis=0).max()
            < 0.0001
        )
        pearl = np.linalg.inv(quay("Hand.-1")) @ quay("Pearl")
        assert (
            np.ptp(pearl[: 100 if name == "Victory" else None, :3, 3], axis=0).max()
            < 0.0001
        )
        if name == "Victory":
            assert np.linalg.norm(pearl[-1, :3, 3]) > 0.739
            assert abs(quay("Pearl")[-1, 2, 3] - 0.034) < 0.001
        if name in ("Attack", "Victory"):
            for i in range(4):
                rows = np.linalg.inv(quay("Frame")) @ quay(f"Row.{i}")
                assert np.linalg.norm(np.ptp(rows[:, :3, 3], axis=0)) > 0.15
        if name == "Move":
            feet = [quay(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.417
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(quay(f"Foot.{s}"), axis=0).max() < 0.0001
            tip = quay("Tackle")[:, :, 3]
            assert np.allclose(tip[69, :3], [-0.346, -1.763, 1.168], atol=0.001)

    if actor == "selda_ditch":

        def inn(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Jaw",
            "Answer",
            "Steam.0",
            "Steam.1",
            "Hand.1",
            "Hand.-1",
        } <= moving
        for s in (-1, 1):
            foot = inn(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.137
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
        jaw = np.linalg.inv(inn("Head")) @ inn("Jaw")
        assert np.ptp(jaw[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            answer = inn("Answer")[:, :3, 3]
            assert answer[:, 1].argmin() == 48
            assert np.linalg.norm(answer[48] - [0, -2.056, 1.227]) < 0.001
            assert np.ptp(jaw[:, :3, :3], axis=0).max() > 0.105
    if actor == "jonquil_berrin":

        def choir_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Tree", "Kit", "Apron", "Pear", "Satchel.-1", "Tie.1"} <= moving

        def pinned(parent, child):
            local = np.linalg.inv(choir_track(parent)) @ choir_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = choir_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        for s in [-1, 1]:
            pinned("Tree", f"Hand.{s}")
        for i in range(6):
            parent = "Pear" if i == 2 else f"Pear.{i}"
            assert parent in moving and f"Jaw.{i}" in moving
            pinned(parent, f"Jaw.{i}")
            if name == "Attack":
                local = np.linalg.inv(choir_track(parent)) @ choir_track(f"Jaw.{i}")
                note = np.linalg.norm(local[:, :3, :3] - np.eye(3), axis=(1, 2))
                assert note[8 + 6 * i] > 0.341

    if actor == "altan_beech":

        def dial(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            d = np.linalg.norm(
                dial(f"Forearm.{s}")[:, :3, 3] - dial(f"Hand.{s}")[:, :3, 3], axis=1
            )
            assert np.ptp(d) < 0.001
            assert (
                np.ptp(
                    np.linalg.inv(dial(f"Hand.{s}")) @ dial(f"Index.{s}"), axis=0
                ).max()
                > 0.047
            )
            if name == "Move":
                assert np.ptp(dial(f"Foot.{s}")[:, 2, 3]) > 0.148
            if name == "Attack":
                assert np.ptp(dial(f"Foot.{s}"), axis=0).max() < 0.001
        for j, (joint, depth, frame) in enumerate(
            [("Rootlet", 1.493, 31), ("Sapling", 1.878, 39), ("Noon", 2.263, 47)]
        ):
            scale = np.linalg.norm(dial(joint)[:, :3, 0], axis=1)
            if name == "Attack":
                assert (
                    np.linalg.norm(dial(joint)[frame, :3, 3] - [0, -depth, 0.037])
                    < 0.001
                )
                assert (
                    scale[frame - 6] < 0.002
                    and scale[frame] > 0.999
                    and scale[frame + 15] < 0.002
                )
                for s in [-1, 1]:
                    assert (
                        np.ptp(
                            dial(f"Limb.{j}.{s}")[frame - 6 : frame + 14], axis=0
                        ).max()
                        > 0.81
                    )
            else:
                assert scale.max() < 0.002
        assert (
            np.ptp(np.linalg.inv(dial("Hand.-1")) @ dial("Toll"), axis=0).max() < 0.001
        )
        assert (
            np.ptp(np.linalg.inv(dial("Toll")) @ dial("Gnomon"), axis=0).max() > 0.093
        )
        # Sum of brim and plate radii is 0.598m.
        assert (
            np.linalg.norm(
                dial("Gnomon")[:, :3, 3] - dial("Head")[:, :3, 3], axis=1
            ).min()
            > 0.61
        )
        # Every free end clears the eye sockets, even at full recoil.
        for j in range(6):
            assert (
                np.linalg.norm(
                    dial(f"Ribbon.{j}")[:, :3, 3] - dial("Head")[:, :3, 3], axis=1
                ).min()
                > 0.181
            )

    if actor == "amon_pleat":

        def card_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(card_track(f"Forearm.{s}")) @ card_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = card_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Digit.{s}.1.1", f"Apron.{s}"} <= moving
            for digit in range(5):
                for joint in range(3):
                    assert f"Digit.{s}.{digit}.{joint}" in moving
        for parent, child in [("Hand.1", "Comb"), ("Hand.-1", "Roving")]:
            grip = np.linalg.inv(card_track(parent)) @ card_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        wool = np.linalg.norm(card_track("Roving")[:, :3, 0], axis=1)
        if name == "Attack":
            assert wool.argmax() == 49 and wool.max() > 0.999
            assert card_track("Hand.-1")[49, 1, 3] < -0.691
        else:
            assert wool.max() < 0.001

    if actor == "burnie_vell":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in ["Ladle", "Stockpot", "Vapour", "Jaw", "Eye.1", "Chain", "Bail.-1"]:
            assert n in moving, n
        for s, b in [(-1, "Ladle"), (1, "Stockpot")]:
            mount = np.linalg.inv(track(b)) @ track(f"Hand.{s}")
            assert np.ptp(mount[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            for i in range(5):
                a = track(f"Broth.{i}")
                assert a[:, 1, 3].argmin() == 48 + 2 * i and a[48 + 2 * i, 1, 3] < -2.32
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "bel_crowfoot":

        def sign(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            b = sign(f"Forearm.{s}")
            a = sign(f"Cuff.{s}")
            assert np.ptp(np.linalg.inv(b) @ a, axis=0).max() < 0.0001
        if name == "Victory":
            keeper = np.linalg.inv(sign("Cuff.-1")) @ sign("Crumbs")
            assert np.linalg.norm(keeper[80:, :3, 3], axis=1).max() < 0.07
        else:
            place = np.linalg.inv(sign("Hand.1")) @ sign("Crumbs")
            assert np.ptp(place[:, :3, 3], axis=0).max() < 0.0001
        assert (
            np.ptp(np.linalg.inv(sign("Hand.-1")) @ sign("Peel"), axis=0).max() < 0.0001
        )
        if name == "Move":
            feet = [sign(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.405
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(sign(f"Foot.{s}"), axis=0).max() < 0.0001
            tip = (
                sign("Peel")
                @ np.linalg.inv(np.array(rig.data.bones["Peel"].matrix_local))
                @ np.array([-0.473, -0.692, 1.657, 1])
            )
            assert np.allclose(tip[67, :3], [-0.073, -1.716, 1.158], atol=0.001)

    if actor == "len_hodges":

        def grease(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Whiskers.-1",
            "Whiskers.1",
            "Hinge",
            "Note",
            "Hand.1",
            "Hand.-1",
        } <= moving
        for s in (-1, 1):
            foot = grease(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.137
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
            hair = np.linalg.inv(grease("Head")) @ grease(f"Whiskers.{s}")
            assert np.ptp(hair[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            note = grease("Note")[:, :3, 3]
            assert note[:, 1].argmin() == 48
            assert np.linalg.norm(note[48] - [0, -2.167, 1.153]) < 0.001
    if actor == "pello_march":

        def pello_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Basket",
            "Smoke",
            "Mail.1",
            "Handle",
            "Postcard",
            "Flap.-1",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(pello_track(parent)) @ pello_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = pello_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Chest", "Basket")
        pinned("Basket", "Mail.1")
        pinned("Basket", "Mail.-1")
        pinned("Hand.-1", "Postcard")
        pinned("Hand.1", "Handle")
        if name == "Attack":
            smoke = np.linalg.inv(pello_track("Basket")) @ pello_track("Smoke")
            assert np.ptp(smoke[:, :3, 3], axis=0).max() > 0.129

    if actor == "bolette_venn":

        def clove(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s, n in [(-1, "Sample"), (1, "Clove")]:
            grip = np.linalg.norm(
                clove(f"Forearm.{s}")[:, :3, 3] - clove(f"Hand.{s}")[:, :3, 3], axis=1
            )
            assert np.ptp(grip) < 0.001
            if name == "Move":
                assert np.ptp(clove(f"Foot.{s}")[:, 2, 3]) > 0.139
            if name == "Attack":
                assert np.ptp(clove(f"Foot.{s}"), axis=0).max() < 0.001
            same = np.linalg.inv(clove(f"Hand.{s}")) @ clove(n)
            other = np.linalg.inv(clove(f"Hand.{-s}")) @ clove(n)
            if name == "Attack":
                assert np.ptp(same[:19], axis=0).max() < 0.001
                assert np.ptp(other[34:41], axis=0).max() < 0.001
            else:
                assert np.ptp(same, axis=0).max() < 0.001
        size = np.linalg.norm(clove("Tears")[:, :3, 0], axis=1)
        if name == "Attack":
            assert (
                np.linalg.norm(clove("Sample")[54, :3, 3] - [0, -2.194, 0.116]) < 0.001
            )
            assert (
                np.linalg.norm(clove("Tears")[54, :3, 3] - [0, -2.194, 0.116]) < 0.001
            )
            assert (
                np.linalg.norm(clove("Clove")[26, :3, 3] - clove("Sample")[26, :3, 3])
                > 0.247
            )
            assert size[54] > 0.999 and size[71] < 0.004
        else:
            assert size.max() < 0.004

    if actor == "orlo_fenwick":

        def usher_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(usher_track(f"Forearm.{s}")) @ usher_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = usher_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Thumb.{s}", f"Apron.{s}"} <= moving
        for parent, child in [("Hand.1", "Stool"), ("Hand.-1", "Taper")]:
            grip = np.linalg.inv(usher_track(parent)) @ usher_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        paw = np.linalg.norm(usher_track("Paw")[:, :3, 0], axis=1)
        if name == "Attack":
            assert paw.argmax() == 49 and paw.max() > 0.999
            assert usher_track("Stool")[49, 1, 3] < -0.617
        else:
            assert paw.max() < 0.001

    if actor == "matty_wickes":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in ["Funnel", "Cup", "Basket", "Jaw", "Eye.1", "Mail.1.0", "Flame.-1.0"]:
            assert n in moving, n
        for s, b in [(-1, "Funnel"), (1, "Cup")]:
            mount = np.linalg.inv(track(b)) @ track(f"Hand.{s}")
            assert np.ptp(mount[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            for i in range(3):
                a = track(f"Drop.{i}")
                assert a[47 + 3 * i, 1, 3] < -2.22
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "elsa_mink":

        def signed(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            b = signed(f"Forearm.{s}")
            a = signed(f"Cuff.{s}")
            assert np.ptp(np.linalg.inv(b) @ a, axis=0).max() < 0.0001
            if name == "Victory":
                for i in range(4):
                    curl = np.linalg.inv(signed(f"Sign.{s}.{i}")) @ signed(
                        f"Tip.{s}.{i}"
                    )
                    assert np.ptp(curl, axis=0).max() > 0.689
        if name == "Move":
            feet = [signed(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.358
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(signed(f"Foot.{s}"), axis=0).max() < 0.0001
            tip = signed("Sign.1.1")[:, :, 3]
            assert np.allclose(tip[63, :3], [-0.189, -1.191, 1.15], atol=0.001)

    if actor == "polly_ven":

        def singer(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Jaw", "North", "Sash", "Hand.1", "Hand.-1"} <= moving
        for s in (-1, 1):
            foot = singer(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.137
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
        opening = np.linalg.inv(singer("Head")) @ singer("Jaw")
        assert np.ptp(opening[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            note = singer("North")[:, :3, 3]
            assert note[:, 1].argmin() == 48
            assert np.linalg.norm(note[48] - [0, -2.218, 1.38]) < 0.001
            assert np.ptp(opening[:, :3, :3], axis=0).max() > 0.139
    if actor == "willow_quay":

        def quay_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Ladder",
            "Kelp.1",
            "Comb",
            "Wake",
            "Eelgrass",
            "Cape",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(quay_track(parent)) @ quay_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = quay_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Head", "Ladder")
        pinned("Ladder", "Kelp.1")
        pinned("Ladder", "Kelp.-1")
        pinned("Hand.-1", "Comb")
        pinned("Hand.1", "Eelgrass")
        if name == "Attack":
            wake = np.linalg.inv(quay_track("Comb")) @ quay_track("Wake")
            assert abs(np.linalg.norm(wake[50, :3, 3] - wake[0, :3, 3]) - 0.217) < 0.001

    if actor == "berm_collet":

        def rule(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            grip = np.linalg.norm(
                rule(f"Forearm.{s}")[:, :3, 3] - rule(f"Hand.{s}")[:, :3, 3], axis=1
            )
            assert np.ptp(grip) < 0.001
            if name == "Move":
                assert np.ptp(rule(f"Foot.{s}")[:, 2, 3]) > 0.136
            if name == "Attack":
                assert np.ptp(rule(f"Foot.{s}"), axis=0).max() < 0.001
        assert (
            np.ptp(np.linalg.inv(rule("Rod")) @ rule("RuleTip"), axis=0).max() < 0.001
        )
        if name == "Attack":
            assert (
                np.linalg.norm(rule("RuleTip")[45, :3, 3] - [0, -2.097, 1.52]) < 0.001
            )
            assert np.ptp(rule("RuleTip")[:, 1, 3]) > 1.372
        assert (
            np.linalg.norm(
                (np.linalg.inv(rule("Hand.1")) @ rule("Rod"))[:, 0, 3], ord=np.inf
            )
            < 0.001
        )
        for j in range(4):
            assert (
                np.ptp(
                    np.linalg.inv(rule("Hand.-1")) @ rule(f"Finger.{j}"), axis=0
                ).max()
                > 0.133
            )

    if actor == "minda_lap":

        def widow_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(widow_track(f"Forearm.{s}")) @ widow_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = widow_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Boot.{s}", f"Apron.{s}"} <= moving
        for parent, child in [
            ("Hand.-1", "Lantern"),
            ("Hand.1", "Shoes"),
            ("Shoes", "Boot.1"),
            ("Shoes", "Boot.-1"),
        ]:
            grip = np.linalg.inv(widow_track(parent)) @ widow_track(child)
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        glow = np.linalg.norm(widow_track("Light")[:, :3, 0], axis=1)
        if name == "Attack":
            assert glow.argmax() == 49 and glow.max() > 0.999
            assert widow_track("Lantern")[49, 1, 3] < -0.679
        else:
            assert glow.max() < 0.001

    if actor == "arthur_pennel":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in ["Horn", "Bell", "Cord", "Jaw", "Eye.1"]:
            assert n in moving, n
        for s in (-1, 1):
            mount = np.linalg.inv(track("Horn")) @ track(f"Hand.{s}")
            assert np.ptp(mount[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            for i in range(7):
                a = track(f"Note.{i}")
                assert np.linalg.norm(a[:, :3, 0], axis=1).max() > 1.54
            assert track("Note.0")[49, 1, 3] < -1.5
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "iven_coil":

        def confessor(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for a, b in [("Hand.-1", "Seal"), ("Hand.1", "Crozier")]:
            assert (
                np.ptp(np.linalg.inv(confessor(a)) @ confessor(b), axis=0).max()
                < 0.0001
            )
        for a, b in [("Seal", "Chain"), ("Chain", "Censer"), ("Crozier", "Bell")]:
            assert (
                np.ptp(
                    (np.linalg.inv(confessor(a)) @ confessor(b))[:, :3, 3], axis=0
                ).max()
                < 0.0001
            )
        if name == "Move":
            feet = [confessor(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(feet[0][:, 2, 3], feet[1][:, 2, 3])) < 0.112
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.388
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(confessor(f"Foot.{s}"), axis=0).max() < 0.0001
            tip = confessor("Censer")[:, :, :][:, :, 3]
            assert np.allclose(tip[63, :3], [0.014, -1.757, 1.459], atol=0.001)
        if name == "Victory":
            assert (
                np.ptp(
                    np.linalg.inv(confessor("Head")) @ confessor("Choir"), axis=0
                ).max()
                > 0.177
            )

    if actor == "vira_axil":

        def conduct(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Chord.0", "Chord.1", "Chord.2", "Chord.3"} | {
            f"Digit.{s}.{j}" for s in (-1, 1) for j in range(6)
        } <= moving
        for s in (-1, 1):
            foot = conduct(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.137
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
            for j in range(6):
                root = np.linalg.inv(conduct(f"Hand.{s}")) @ conduct(f"Digit.{s}.{j}")
                assert np.ptp(root[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            for j in range(4):
                chord = conduct(f"Chord.{j}")[:, :3, 3]
                assert chord[:, 1].argmin() == 45 + 3 * j
            assert (
                np.linalg.norm(conduct("Chord.1")[48, :3, 3] - [0, -2.173, 1.223])
                < 0.001
            )
    if actor == "cyr_malvek":

        def malvek_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Pane",
            "Witness",
            "Flash",
            "Fracture",
            "Train",
            "Grille.1",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(malvek_track(parent)) @ malvek_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = malvek_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.1", "Pane")
        pinned("Hand.-1", "Fracture")
        pinned("Hem", "Vial")
        if name == "Attack":
            flash = np.linalg.inv(malvek_track("Fracture")) @ malvek_track("Flash")
            assert np.linalg.norm(flash[50, :3, 3] - flash[0, :3, 3]) > 0.179

    if actor == "marrit_anvil":

        def socket(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s, n in [(-1, "Mould"), (1, "Plug")]:
            delta = np.linalg.norm(
                socket(f"Forearm.{s}")[:, :3, 3] - socket(f"Hand.{s}")[:, :3, 3], axis=1
            )
            assert np.ptp(delta) < 0.001 and 0.419 < delta[0] < 0.429
            assert (
                np.ptp(np.linalg.inv(socket(f"Hand.{s}")) @ socket(n), axis=0).max()
                < 0.001
            )
            if name == "Move":
                assert np.ptp(socket(f"Foot.{s}")[:, 2, 3]) > 0.153
            if name == "Attack":
                assert np.ptp(socket(f"Foot.{s}"), axis=0).max() < 0.001
        opening = np.linalg.inv(socket("Mould")) @ socket("Lid")
        assert np.ptp(opening, axis=0).max() > 0.079
        scale = np.linalg.norm(socket("Cast")[:, :3, 0], axis=1)
        if name == "Attack":
            assert (
                np.linalg.norm(socket("Cast")[49, :3, 3] - [0, -2.068, 0.054]) < 0.001
            )
            assert scale[49] > 0.999 and scale[32] < 0.004
            for j in range(5):
                assert (
                    np.ptp(socket(f"CastFinger.{j}")[48:61, :3, :3], axis=0).max()
                    > 0.57
                )
        else:
            assert scale.max() < 0.004

    if actor == "bardel_pith":

        def porter_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(porter_track(f"Forearm.{s}")) @ porter_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = porter_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            assert {f"Socket.{s}", f"Piston.{s}"} <= moving
        for parent, child in [
            ("Yoke", "Hand.1"),
            ("Hand.-1", "Maul"),
            ("Yoke", "Bell"),
            ("Yoke", "Hook"),
        ]:
            lever = np.linalg.inv(porter_track(parent)) @ porter_track(child)
            assert np.ptp(lever[:, :3, 3], axis=0).max() < 0.0001
            if child == "Hand.1":
                assert abs(lever - lever[0]).max() < 0.0001
        if name == "Attack":
            assert porter_track("Maul")[49, 1, 3] < -1
            assert np.ptp(porter_track("Hook")[:, :3, :3], axis=0).max() > 0.417

    if actor == "linny_ternock":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in [
            "Bobbin",
            "Jaw",
            "Handle",
            "Sleeve.4",
            "Lens.1",
            *(f"Chalk.{i}" for i in range(7)),
        ]:
            assert n in moving, n
        if name == "Attack":
            assert track("Handle")[49, 1, 3] < -0.84, track("Handle")[49, 1, 3]
            assert track("Handle")[49, 1, 3] < track("Handle")[25, 1, 3] - 0.61
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.103
    if actor == "crucible_pear":

        def windfall(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Leaf", "Stalk", "Seed", "Valve.-1", "Valve.1"} <= moving
        for j in range(4):
            foot = windfall(f"Toe.{j}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.14
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
        if name == "Attack":
            kernel = windfall("Seed")[:, :3, 3]
            assert (
                kernel[:, 1].argmin() == 48
                and np.linalg.norm(kernel[48] - [0, -2.146, 0.886]) < 0.001
            )
    if actor == "pollen_skater":

        def punt_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Wing.1", "Wing.-1", "Sack", "Pole.1", "Pole.-1"} <= moving
        for s in [-1, 1]:
            grip = np.linalg.inv(punt_track(f"Arm.{s}.Elbow")) @ punt_track(f"Pole.{s}")
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
            for i in range(2):
                foot = punt_track(f"Leg.{s}.{i}.Foot")[:, :3, 3]
                if name == "Move":
                    assert abs(np.ptp(foot[:, 2]) - 0.119) < 0.0001
                    assert (foot[:, 2] < 0.03101).sum() >= 23
                else:
                    assert np.ptp(foot, axis=0).max() < 0.0001
        if name == "Attack":
            assert np.argmin(punt_track("Pole.1")[:, 1, 3]) == 50
            assert np.ptp(punt_track("Sack")[:, :3, :3], axis=0).max() > 0.91

    if actor == "clasp_burr":

        def snag(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for i in range(6):
            z = snag(f"Foot.{i}")[:, 2, 3]
            if name == "Move":
                assert np.ptp(z) > 0.131
            if name == "Attack":
                assert z[33] > 0.611 and z[42] < 0.087
                lock = np.linalg.inv(snag(f"Shin.{i}")) @ snag(f"Latch.{i}")
                assert np.linalg.norm(lock[23, :3, :3] - lock[42, :3, :3]) > 1.291
        if name == "Attack":
            assert np.linalg.norm(snag("Clasp")[42, :3, 3] - [0, -1.928, 0.033]) < 0.001
            assert np.linalg.norm(snag("Clasp")[42, :3, 0]) > 0.999

    if actor == "notchbill":

        def bill_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            heel = bill_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(heel[:, 2, 3]) > 0.27 and np.ptp(heel[:, 1, 3]) > 0.379
        for i in range(3):
            pulse = np.linalg.norm(bill_track(f"Print.{i}")[:, :3, 0], axis=1)
            if name == "Attack":
                assert pulse.argmax() == 11 + i * 19 and pulse.max() > 0.999
                assert bill_track("Foot.-1")[11 + i * 19, 2, 3] < 0.077
            else:
                assert pulse.max() < 0.001

    if actor == "spoutback":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for i in range(8):
            assert f"leg.{i}.3" in moving
            if name == "Attack":
                assert track(f"Rain.{i}")[:, 1, 3].min() < -1.96
        if name == "Attack":
            assert np.ptp(track("Drop")[:, 2, 3]) > 0.06
    if actor == "gutter_shuttle":

        def eaves(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Sheet", "Drop", "Bobbin", "Fall"} <= moving
        for j in (0, 1):
            relative = np.linalg.inv(eaves("Sheet")) @ eaves(f"leg.{j}.3")
            assert np.ptp(relative, axis=0).max() < 0.0001
        for j in (2, 4, 5, 6, 7):
            foot = eaves(f"leg.{j}.3")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.109
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
        if name == "Attack":
            rain = eaves("Fall")[:, :3, 3]
            assert (
                rain[:, 1].argmin() == 48
                and np.linalg.norm(rain[48] - [0, -2.117, 0.682]) < 0.001
            )
    if actor == "buoy_corpse":

        def tide_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Bell", "Chain.1", "Chain.-1", "Waterline"} <= moving
        for s in [-1, 1]:
            item = np.linalg.inv(tide_track(f"Chain.{s}")) @ tide_track(f"Ballast.{s}")
            assert np.ptp(item[:, :3, 3], axis=0).max() < 0.0001
        for i in range(3):
            joint = f"Spike.{i}"
            assert joint in moving
            item = np.linalg.inv(tide_track(f"Strut.{i}")) @ tide_track(joint)
            assert np.ptp(item[:, :3, 3], axis=0).max() < 0.0001
            if name == "Attack":
                knock = np.linalg.inv(tide_track("Head")) @ tide_track(f"Knock.{i}")
                assert np.argmax(
                    np.linalg.norm(knock[: 14 + 11 * i, :3, 3], axis=1)
                ) in (6 + 11 * i, 7 + 11 * i)
        if name == "Attack":
            water = np.linalg.inv(tide_track("Root")) @ tide_track("Waterline")
            assert np.ptp(water[:, :3, 3], axis=0).max() > 0.437

    if actor == "meridian_widow":

        def noon(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            assert (
                np.ptp(np.linalg.inv(noon("Root")) @ noon(f"Arc.{s}"), axis=0).max()
                > 0.11
            )
        size = np.linalg.norm(noon("Noon")[:, :3, 0], axis=1)
        if name == "Attack":
            assert np.linalg.norm(noon("Noon")[52, :3, 3] - [0, -1.986, 0.083]) < 0.001
            assert size[52] > 0.999
            width = np.linalg.norm(
                noon("Face.1")[:, :3, 3] - noon("Face.-1")[:, :3, 3], axis=1
            )
            assert width[31] > 0.541 and width[52] < 0.193
        else:
            assert size.max() < 0.004

    if actor == "horizon_kneeler":

        def arc_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            wrist = np.linalg.inv(arc_track(f"Forearm.{s}")) @ arc_track(f"Hand.{s}")
            assert np.ptp(wrist[:, :3, 3], axis=0).max() < 0.0001
            palm = arc_track(f"Hand.{s}")
            if name == "Move":
                assert np.ptp(palm[:, 2, 3]) > 0.173 and np.ptp(palm[:, 1, 3]) > 0.481
            if name == "Attack":
                assert abs(palm - palm[0]).max() < 0.0001
        pulse = np.linalg.norm(arc_track("Level")[:, :3, 0], axis=1)
        if name == "Attack":
            assert pulse.argmax() == 49 and pulse.max() > 0.999
        else:
            assert pulse.max() < 0.001

    if actor == "salt_compass":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for i in range(4):
            assert f"Palm.{i}" in moving
            if name == "Attack":
                a = track(f"Star.{i}")
                assert a[49, 1, 3] < -1.92
        if name == "Attack":
            assert np.ptp(track("Palm.0")[:, 0, 3]) > 1.2
    if actor == "exhale_rag":

        def gale(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        link = np.linalg.inv(gale("Chain")) @ gale("Weight")
        assert np.ptp(link[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            assert np.ptp(gale("Weight")[:, 1, 3]) > 1.073
            tip = (
                gale("Vapor")
                @ np.linalg.inv(np.array(rig.data.bones["Vapor"].matrix_local))
                @ np.array([0, -0.585, 0.655, 1])
            )
            assert np.allclose(tip[57, :3], [0.151, -1.907, 1.256], atol=0.001)

    if actor == "wheel_porter":

        def fare(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Wheel",
            "Toll",
            "Camber",
            "Wake",
            "Buckle.0",
            "Buckle.1",
            "Buckle.2",
        } <= moving
        assert (
            np.linalg.norm(
                fare("Wheel")[:, :3, 3] - fare("Camber")[:, :3, 3], axis=1
            ).max()
            < 0.0001
        )
        if name == "Attack":
            wake = fare("Wake")[:, :3, 3]
            assert (
                wake[:, 1].argmin() == 48
                and np.linalg.norm(wake[48] - [0, -2.061, 0.591]) < 0.001
            )
    if actor == "curtain_listener":

        def recital_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Ear.1",
            "Ear.-1",
            "Fold.0",
            "Fold.1",
            "Fold.2",
            "Fold.3",
        } <= moving
        root = np.linalg.inv(recital_track("Root"))
        for s in [-1, 1]:
            item = root @ recital_track(f"Ear.{s}")
            assert np.ptp(item[:, :3, 3], axis=0).max() < 0.0001
            for i in range(2):
                n = f"Wheel.{s}.{i}"
                assert n in moving
                wheel = root @ recital_track(n)
                assert np.ptp(wheel[:, :3, 3], axis=0).max() < 0.0001
                if name == "Move":
                    assert np.ptp(wheel[:, :3, :3], axis=0).max() > 1.95
        if name == "Attack":
            assert np.argmin(recital_track("Root")[:, 1, 3]) == 50
            assert (
                np.ptp((root @ recital_track("Fold.3"))[:, :3, 3], axis=0).max() > 0.36
            )

    if actor == "cracked_acolyte":

        def splitcast(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        def space(i):
            return np.linalg.norm(
                splitcast(i + ".1")[:, :3, 3] - splitcast(i + ".-1")[:, :3, 3], axis=1
            )

        for s in [-1, 1]:
            assert (
                np.ptp(
                    np.linalg.inv(splitcast(f"Hand.{s}")) @ splitcast(f"Clapper.{s}"),
                    axis=0,
                ).max()
                > 0.161
            )
            if name == "Move":
                assert np.ptp(splitcast(f"Foot.{s}")[:, 2, 3]) > 0.141
        if name == "Attack":
            for i in ["Hood", "Half"]:
                assert space(i)[32] > 0.71 and space(i)[51] < 0.193
            assert (
                np.linalg.norm(splitcast("Reunion")[51, :3, 3] - [0, -1.911, 0.051])
                < 0.001
            )
            assert np.linalg.norm(splitcast("Reunion")[51, :3, 0]) > 0.999
        else:
            assert (
                np.max(np.linalg.norm(splitcast("Reunion")[:, :3, 0], axis=1)) < 0.004
            )

    if actor == "reflection_finch":

        def glass_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Tail",
            "Head",
            "Vane.1",
            "Vane.-1",
            "Shaft.1",
            "Shaft.2",
            "Shaft.4",
        } <= moving
        for i in range(9):
            pulse = np.linalg.norm(glass_track(f"Shine.{i}")[:, :3, 0], axis=1)
            if name == "Attack":
                assert pulse.argmax() == 9 + 5 * i and pulse.max() > 0.999
            else:
                assert pulse.max() < 0.001

    if actor == "splinter_doe":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for i in range(12):
            assert f"Shard.{i}" in moving
        assert {"Ear.1", "Ear.-1", "shadow.arc", "Head"} <= moving
        if name == "Attack":
            assert track("Root")[22, 2, 3] - track("Root")[0, 2, 3] > 0.221
            assert track("Root")[50, 1, 3] < track("Root")[0, 1, 3] - 0.513
        if name == "Move":
            for j in ("near", "far"):
                assert np.ptp(track(f"fore.{j}.hoof")[:, 2, 3]) > 0.133
    if actor == "crucible_centurion":

        def foundry(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        feet = [foundry(f"Column.{i}.Foot") for i in range(4)]
        assert (
            np.array([abs(foot[:, 2, 3] - 0.194) < 0.0001 for foot in feet])
            .sum(axis=0)
            .min()
            >= 2
        )
        if name == "Move":
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.419
        if name == "Attack":
            assert np.ptp(feet[1][:, 2, 3]) > 0.676
            assert abs(feet[1][66, 2, 3] - 0.194) < 0.0001
            tip = (
                foundry("Column.1.Foot")
                @ np.linalg.inv(np.array(rig.data.bones["Column.1.Foot"].matrix_local))
                @ np.array([-1.176, -1.249, 0.071, 1])
            )
            assert np.allclose(tip[66, :3], [-0.187, -2.002, 0.071], atol=0.001)

    if actor == "draft_taster":

        def taster(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Valve", "Ignition", "Gape"} | {
            f"tongue.{j}" for j in range(9)
        } <= moving
        for joint in [f"arm.{i}.2" for i in range(2)] + [
            f"walk.{j}.{i}.2" for j in range(3) for i in range(2)
        ]:
            foot = taster(joint)[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.10
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
        if name == "Attack":
            ember = taster("Ignition")[:, :3, 3]
            assert (
                ember[:, 1].argmin() == 48
                and np.linalg.norm(ember[48] - [0, -2.164, 0.824]) < 0.001
            )
    if actor == "charm_mite":

        def mite_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Seed", "Yoke.1", "Yoke.-1"} <= moving
        for i in range(3):
            foot = mite_track(f"Leg.{i}.Foot")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 2]) - 0.116) < 0.0001
                assert (foot[:, 2] < 0.03301).sum() >= 32
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
            for s in [-1, 1]:
                joint = f"Charm.{s}.{i}"
                assert joint in moving
                local = np.linalg.inv(mite_track(f"Yoke.{s}")) @ mite_track(joint)
                assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
                if name == "Attack":
                    assert np.ptp(local[:, :3, :3], axis=0).max() > 1

    if actor == "command_leech":

        def writ(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for i in range(6):
            tips = writ(f"Tip.{i}")[:, 2, 3]
            if name == "Move":
                assert np.ptp(tips) > 0.136
            if name == "Attack":
                assert np.ptp(tips) < 0.001
        size = np.linalg.norm(writ("Stamp")[:, :3, 0], axis=1)
        if name == "Attack":
            assert np.linalg.norm(writ("Stamp")[43, :3, 3] - [0, -2.212, 0.541]) < 0.001
            assert size[43] > 0.999 and size[31] < 0.004
            assert (
                np.linalg.norm(
                    writ("Helm")[:, :3, 3] - writ("Thread")[:, :3, 3], axis=1
                ).max()
                < 0.001
            )
        else:
            assert size.max() < 0.004

    if actor == "barrow_listener":

        def echo_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for e in (-1, 1):
            for s in (-1, 1):
                paw = echo_track(f"Paw.{e}.{s}")
                if name == "Move":
                    assert np.ptp(paw[:, 2, 3]) > 0.116 and np.ptp(paw[:, 1, 3]) > 0.4
                if name == "Attack":
                    assert abs(paw - paw[0]).max() < 0.0001
        ear = np.linalg.inv(echo_track("Head")) @ echo_track("Pinna")
        assert np.ptp(ear[:, :3, 3], axis=0).max() < 0.0001
        for i in range(4):
            echo = np.linalg.norm(echo_track(f"Echo.{i}")[:, :3, 0], axis=1)
            if name == "Attack":
                assert echo[22 + i * 9] > 0.999 and echo[49] > 0.999
            else:
                assert echo.max() < 0.001

    if actor == "flint_pelt":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Jaw", "Lid.-1", "Lid.1", "Flint.6"} <= moving
        for n in ("fore.L", "fore.R", "hind.L", "hind.R"):
            h = track(n + ".foot")[:, 2, 3]
            assert abs(h.min() - 0.153) < 0.003
            if name == "Move":
                assert h.max() > 0.298
            if name == "Attack":
                assert h[34] > 0.524 and h[49] < 0.155
        if name == "Attack":
            for s in (-1, 1):
                assert (
                    np.linalg.norm(track(f"Spark.{s}")[:, :3, 0], axis=1).argmax() == 49
                )
    if actor == "coral_knuckle":

        def reef(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        feet = [reef(f"Foot.{s}") for s in (-1, 1)]
        assert (
            np.min(
                np.array([abs(foot[:, 2, 3] - 0.147) < 0.0001 for foot in feet]).sum(
                    axis=0
                )
            )
            >= 1
        )
        if name == "Move":
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.521
        for s in (-1, 1):
            wrist = np.linalg.inv(reef(f"Forearm.{s}")) @ reef(f"Hand.{s}")
            assert np.ptp(wrist[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            tip = (
                reef("Hand.1")
                @ np.linalg.inv(np.array(rig.data.bones["Hand.1"].matrix_local))
                @ np.array([0.779, -0.282, 0.977, 1])
            )
            assert np.allclose(tip[59, :3], [-0.16, -1.912, 1.586], atol=0.001)

    if actor == "bell_without_tower":

        def peal(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Crown", "Dawn"} | {f"ringer.{j}" for j in range(8)} <= moving
        hands = []
        for row in ("front", "mid", "far", "inner"):
            for s in ("L", "R"):
                tip = peal(f"{row}.{s}.3")[:, :3, 3]
                if name == "Move":
                    assert np.ptp(tip[:, 2]) > 0.123
                else:
                    assert np.ptp(tip, axis=0).max() < 0.0001
                for other in hands:
                    assert np.min(np.linalg.norm(other - tip, axis=1)) > 0.089
                hands.append(tip)
        if name == "Attack":
            arch = peal("Dawn")[:, :3, 3]
            assert (
                arch[:, 1].argmin() == 48
                and np.linalg.norm(arch[48] - [0, -2.082, 0.832]) < 0.001
            )
    if actor == "clapper_squire":

        def squire_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Bell", "Clapper", "Tab.1", "Tab.-1", "Echo"} <= moving

        def pinned(parent, child):
            local = np.linalg.inv(squire_track(parent)) @ squire_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = squire_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.452) < 0.001
                assert 0.118 < np.ptp(foot[:, 2]) < 0.12
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Chest", "Bell")
        pinned("Bell", "Clapper")
        for s in [-1, 1]:
            local = np.linalg.inv(squire_track("Bell")) @ squire_track(f"Hand.{s}")
            assert np.ptp(local, axis=0).max() < 0.0001
        if name == "Attack":
            assert np.argmin(squire_track("Clapper")[46:55, 1, 3]) == 4
            assert (
                np.argmax(np.linalg.norm(squire_track("Echo")[:, :3, 0], axis=1)) == 66
            )

    if actor == "ropewalker":

        def cord(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert np.ptp(cord("Root")[:, :3, 3], axis=0).max() < 0.001
        assert np.allclose(
            np.linalg.norm(cord("Head")[:, :3, 3] - cord("Root")[:, :3, 3], axis=1),
            1.52,
            atol=0.001,
        )
        if name == "Attack":
            assert np.linalg.norm(cord("Peal")[46, :2, 3] - [0, -2.076]) < 0.001
            assert np.ptp(cord("Peal")[:, 1, 3]) > 2.92
        for j in range(3):
            assert (
                np.ptp(
                    np.linalg.inv(cord("Turn.2")) @ cord(f"Weight.{j}"), axis=0
                ).max()
                > 0.127
            )

    if actor == "reliquary_millipede":

        def march_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for i in range(24):
            for s in (-1, 1):
                assert {f"Thigh.{s}.{i}", f"Toe.{s}.{i}"} <= moving
                distal = march_track(f"Toe.{s}.{i}")
                if name == "Move":
                    assert np.ptp(distal[:, 2, 3]) > 0.057
        if name == "Attack":
            high = march_track("Arch.12")[:, 2, 3]
            low = march_track("Head")[:, 2, 3]
            assert min(high - low) > 0.391 and np.ptp(high) > 0.131
        for i in range(24):
            for s in (-1, 1):
                back = march_track(
                    "Head" if i == 0 else ("Tail" if i == 23 else f"Arch.{i}")
                )
                hip = np.linalg.inv(back) @ march_track(f"Thigh.{s}.{i}")
                drift = np.linalg.norm(hip[:, :3, 3] - hip[0, :3, 3], axis=1).max()
                assert drift < 0.152, (name, i, s, drift)

    if actor == "borrowed_spine":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for i in range(22):
            assert f"Palate.{i}" in moving
            if i:
                assert f"Vertebra.{i}" in moving
        if name == "Attack":
            tail = track("Vertebra.21")
            assert tail[53, 1, 3] < -1.732
            assert tail[53, 1, 3] < tail[18, 1, 3] - 1.34
    if actor == "ribcage_screecher":

        def aviary(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        feet = [aviary(f"Hook.{i}.{s}.Toe") for i in range(3) for s in (-1, 1)]
        assert (
            np.array([abs(foot[:, 2, 3] - 0.144) < 0.0001 for foot in feet])
            .sum(axis=0)
            .min()
            >= 3
        )
        if name == "Move":
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.355
        if name == "Attack":
            assert (
                np.ptp(np.linalg.inv(aviary("Head")) @ aviary("Beak"), axis=0).max()
                > 0.444
            )
            tip = (
                aviary("Resonance")
                @ np.linalg.inv(np.array(rig.data.bones["Resonance"].matrix_local))
                @ np.array([0, -1.342, 1.162, 1])
            )
            assert np.allclose(tip[53, :3], [0.051, -2.143, 0.948], atol=0.001)

    if actor == "prior_cord":

        def vow(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Keystone",
            "Echo",
            "Vow.0",
            "Vow.1",
            "Vow.2",
            "Hand.1",
            "Hand.-1",
        } <= moving
        for s in (-1, 1):
            foot = vow(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.122
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
        if name == "Attack":
            echo = vow("Echo")[:, :3, 3]
            assert (
                echo[:, 1].argmin() == 48
                and np.linalg.norm(echo[48] - [0, -2.091, 1.297]) < 0.001
            )
    if actor == "widow_in_the_glass":

        def widow_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Tail", "Mirror.1", "Mirror.-1", "Jaw.1", "Jaw.-1"} <= moving
        for s in [-1, 1]:
            for i in range(4):
                n = f"Leg.{s}.{i}"
                assert n in moving and n + ".Knee" in moving
                local = np.linalg.inv(widow_track(n)) @ widow_track(n + ".Knee")
                assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
            for i in range(3):
                n = f"Mirror.{s}" if i == 1 else f"Pane.{s}.{i}"
                local = np.linalg.inv(widow_track(n)) @ widow_track(n + ".Spider")
                assert np.ptp(local[:, :3, 3], axis=0).max() > 0.026
                if name == "Attack":
                    assert (widow_track("Root")[50, 1, 3] + 0.719) < widow_track(n)[
                        50, 1, 3
                    ] or i == 1
        if name == "Attack":
            assert np.argmin(widow_track("Root")[:, 1, 3]) == 50

    if actor == "antlered_cairn":

        def cairn(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            assert (
                np.ptp(
                    np.linalg.inv(cairn("Head")) @ cairn(f"Antler.{s}"), axis=0
                ).max()
                > 0.035
            )
            for f in [-1, 1]:
                z = cairn(f"Foot.{s}.{f}")[:, 2, 3]
                if name == "Move":
                    assert np.ptp(z) > 0.204
                if name == "Attack":
                    assert np.ptp(z) < 0.001
        if name == "Attack":
            for i in range(6):
                xyz = cairn(f"Scree.{i}")[:, :3, 3]
                assert (
                    np.linalg.norm(
                        xyz[58]
                        - [(-1) ** i * 0.149, -2.383 + 0.294 * (i // 2 - 1), 0.223]
                    )
                    < 0.001
                )
                assert xyz[:50, 2].max() > 2.12
            plates = np.linalg.norm(
                cairn("Plate.1")[:, :3, 3] - cairn("Plate.-1")[:, :3, 3], axis=1
            )
            assert plates[70] - plates[27] > 0.272

    if actor == "graveheat_matron":

        def nursery_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for e in (-1, 1):
            for s in (-1, 1):
                paw = nursery_track(f"Paw.{e}.{s}")
                if name == "Move":
                    assert np.ptp(paw[:, 2, 3]) > 0.116 and np.ptp(paw[:, 1, 3]) > 0.4
                if name == "Attack":
                    assert abs(paw - paw[0]).max() < 0.0001
        for i in range(5):
            assert {f"Lid.{i}", f"Pup.{i}"} <= moving
            if name == "Attack":
                lid = np.linalg.inv(nursery_track("Chest")) @ nursery_track(f"Lid.{i}")
                assert np.ptp(lid[:, :3, 3], axis=0).max() > 0.106

    if actor == "lichen_back":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert "Jaw" in moving
        for i in range(7):
            assert f"Cap.{i}" in moving
            if name == "Attack":
                a = track(f"Spore.{i}")
                assert np.linalg.norm(a[:, :3, 0], axis=1).argmax() == 52
                assert a[52, 1, 3] < -1.95
        for foot in ("fore.L", "fore.R", "hind.L", "hind.R"):
            h = track(foot + ".foot")[:, 2, 3]
            assert abs(h.min() - 0.153) < 0.002
            if name == "Move":
                assert h.max() > 0.301
    if actor == "jorem_mortality_bearer":

        def bearer(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        pivot = np.linalg.inv(bearer("Hand.1")) @ bearer("Shackle")
        assert np.ptp(pivot, axis=0).max() < 0.0001
        if name == "Move":
            left, right = [bearer(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.112
            assert min(np.ptp(foot[:, 1, 3]) for foot in [left, right]) > 0.398
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(bearer(f"Foot.{s}"), axis=0).max() < 0.0001
            tip = (
                bearer("Shackle")
                @ np.linalg.inv(np.array(rig.data.bones["Shackle"].matrix_local))
                @ np.array([0.562, -0.498, 1.166, 1])
            )
            assert np.allclose(tip[60, :3], [-0.196, -1.344, 1.118], atol=0.001)
            joint = np.linalg.inv(bearer("Shackle")) @ bearer("Jaw")
            assert np.ptp(joint, axis=0).max() > 0.331
        if name == "Victory":
            for i in range(4):
                sign = np.linalg.inv(bearer("Hand.-1")) @ bearer(f"Sign.{i}")
                assert np.ptp(sign, axis=0).max() > 0.72

    if actor == "mara_quoin_counter_deed":

        def quoin(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Stamp", "Latch", "Thumb.-1", "Thumb.1"} | {
            f"Hinge.{s}.{j}" for s in (-1, 1) for j in range(4)
        } <= moving
        for s in (-1, 1):
            foot = quoin(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.131
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
            hand = quoin(f"Hand.{s}")
            thumb = np.linalg.inv(hand) @ quoin(f"Thumb.{s}")
            assert np.ptp(thumb[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            stamp = quoin("Stamp")[:, :3, 3]
            assert (
                stamp[:, 1].argmin() == 48
                and np.linalg.norm(stamp[48] - [0, -1.983, 1.292]) < 0.001
            )
    if actor == "davren_holt_widower_of_unrecorded_wife":

        def holt_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Sash",
            "Vow",
            "Ring",
            "Finger.1.2",
            "Finger.-1.2",
            "Strap",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(holt_track(parent)) @ holt_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = holt_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        for s in [-1, 1]:
            for j in range(4):
                pinned(f"Hand.{s}", f"Finger.{s}.{j}")
        pinned("Finger.1.2", "Ring")
        pinned("Chest", "Sash")
        if name == "Attack":
            vow = np.linalg.inv(holt_track("Ring")) @ holt_track("Vow")
            assert abs(np.linalg.norm(vow[50, :3, 3] - vow[0, :3, 3]) - 0.314) < 0.001

    if actor == "ilar_rook_unhoused_shadow":

        def lease(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert (
            np.ptp(np.linalg.inv(lease("Threshold")) @ lease("Eviction"), axis=0).max()
            < 0.0001
        )
        for s in [-1, 1]:
            for j in range(4):
                assert (
                    np.ptp(
                        np.linalg.inv(lease(f"Hand.{s}")) @ lease(f"Digit.{s}.{j}"),
                        axis=0,
                    ).max()
                    > 0.073
                )
            if name == "Move":
                assert np.ptp(lease(f"Foot.{s}")[:, 2, 3]) > 0.141
            if name == "Attack":
                assert np.ptp(lease(f"Foot.{s}"), axis=0).max() < 0.0001
        if name == "Attack":
            assert (
                np.linalg.norm(lease("Eviction")[51, :3, 3] - [0, -2.192, 0.019])
                < 0.001
            )
            assert np.ptp(lease("Threshold")[:, 1, 3]) > 2.18

    if actor == "wound_scribe_keth":

        def leaf_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(leaf_track(f"Forearm.{s}")) @ leaf_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            for i in (0, 1):
                foot = leaf_track(f"Foot.{s}.{i}")
                if name == "Move":
                    assert (
                        np.ptp(foot[:, 2, 3]) > 0.151 and np.ptp(foot[:, 1, 3]) > 0.397
                    )
                if name == "Attack":
                    assert abs(foot - foot[0]).max() < 0.0001
        for j in range(4):
            hinge = np.linalg.inv(leaf_track("Chest")) @ leaf_track(f"Page.{j}")
            assert np.ptp(hinge[:, :3, 3], axis=0).max() < 0.0001
            assert {f"Page.{j}", f"Scar.{j}"} <= moving
            if name == "Attack":
                assert np.ptp(hinge[:, :3, :3], axis=0).max() > 0.211

    if actor == "mott_vane":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in ("Head", "Case", "Clasp", "Vent", "Knuckle.0", "Knuckle.3"):
            assert n in moving, n
        mount = np.linalg.inv(track("Handle")) @ track("Case")
        assert np.ptp(mount[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            assert track("Case")[50, 1, 3] < -0.72, track("Case")[50, 1, 3]
            assert track("Case")[50, 1, 3] < track("Case")[23, 1, 3] - 0.58
        if name == "Move":
            for n in ("Foot.-1", "Foot.1"):
                assert np.ptp(track(n)[:, 2, 3]) > 0.101
    if actor == "lintel_sow":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            for limb in ("Hind", "Fore"):
                h = track(f"{limb}.{s}.Toe")[:, 2, 3]
                assert abs(h.min() - 0.096) < 0.002
                if name == "Move":
                    assert h.max() > 0.225
            assert f"Hinge.{s}" in moving and f"Ear.{s}" in moving
            if name == "Attack":
                assert track(f"Hinge.{s}")[22, 2, 3] > 1.09
                for i in range(3):
                    assert track(f"Piglet.{i}")[50, 1, 3] < -1.366
    if actor == "marrow_mouse":

        def marrow(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        feet = [marrow(f"Leg.{s}.{j}.Foot") for s in (-1, 1) for j in (-1, 1)]
        assert (
            np.array([abs(foot[:, 2, 3] - 0.071) < 0.0001 for foot in feet])
            .sum(axis=0)
            .min()
            >= 2
        )
        if name == "Move":
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.311
        if name == "Attack":
            for a in feet:
                assert np.ptp(a[55:59, :3, 3], axis=0).max() < 0.0001
            turn = np.linalg.inv(marrow("Key")) @ marrow("Bow")
            assert np.ptp(turn[:, :3, :3], axis=0).max() > 1.1
            tip = (
                marrow("Snout")
                @ np.linalg.inv(np.array(rig.data.bones["Snout"].matrix_local))
                @ np.array([0, -0.814, 0.527, 1])
            )
            assert np.allclose(tip[55, :3], [-0.116, -1.382, 0.578], atol=0.001)

    if actor == "counterpoise_frog":

        def well(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Stone",
            "Jaw",
            "Throat",
            "Eye.1",
            "Eye.-1",
            "Lid.1",
            "Lid.-1",
        } <= moving
        for j in range(4):
            foot = well(f"Palm.{j}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.112
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
        if name == "Attack":
            stone = well("Stone")[:, :3, 3]
            assert (
                stone[:, 1].argmin() == 48
                and np.linalg.norm(stone[48] - [0, -2.161, 0.363]) < 0.001
            )
            assert stone[30:42, 2].max() > 1.82
    if actor == "graft_fox":

        def fox_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Scion",
            "Pear",
            "Brush",
            "Tail",
            "Ear.1",
            "Ear.-1",
            "Neck",
            "Head",
            "Jaw",
        } <= moving
        for s in [-1, 1]:
            for part in ["Fore", "Hind"]:
                pads = fox_track(f"{part}.{s}.Foot")[:, :3, 3]
                assert abs(pads[:, 2].min() - 0.058) < 0.0001
                if name == "Move":
                    assert 0.121 < np.ptp(pads[:, 2]) < 0.126
                    assert (pads[:, 2] < 0.05801).sum() >= 23
                elif part == "Hind":
                    assert np.ptp(pads, axis=0).max() < 0.0001
        for a, b in [("Jaw", "Scion"), ("Scion", "Pear"), ("Tail", "Brush")]:
            rest = np.linalg.inv(fox_track(a)) @ fox_track(b)
            assert np.ptp(rest[:, :3, 3], axis=0).max() < 1e-4
        if name == "Attack":
            patch = fox_track("Scar")
            assert np.linalg.norm(patch[23, :3, 1]) > 1.21

    if actor == "capstan_octopus":

        def winch(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for j in range(8):
            assert (
                np.ptp(np.linalg.inv(winch("Root")) @ winch(f"Arm.{j}"), axis=0).max()
                > 0.083
            )
        end = winch("Hawse")[:, :3, 3] + winch("Hawse")[:, :3, 1] * 0.729
        assert np.linalg.norm(end - winch("Bell")[:, :3, 3], axis=1).max() < 0.001
        if name == "Attack":
            assert np.linalg.norm(winch("Bell")[54, :3, 3] - [0, -2.422, 0.496]) < 0.001

    if actor == "plummet_ray":

        def tide_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        hinge = np.linalg.inv(tide_track("Jaw")) @ tide_track("Lead")
        assert np.ptp(hinge[:, :3, 3], axis=0).max() < 0.0001
        for i in range(1, 10):
            parent = "Tail" if i == 1 else f"Joint.{i-1}"
            rel = np.linalg.inv(tide_track(parent)) @ tide_track(f"Joint.{i}")
            assert np.ptp(rel[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(rel[:, :3, :3], axis=0).max() > 0.047
        if name == "Attack":
            assert np.ptp(hinge[:, :3, :3], axis=0).max() > 0.619
            assert np.ptp(tide_track("Joint.9")[:, 1, 3]) > 1.419

    if actor == "keelseed":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            assert f"Leaf.{s}" in moving and f"Valve.{s}" in moving
            for i in range(3):
                h = track(f"Rootlet.{s}.{i}.Fan")[:, 2, 3]
                assert abs(h.min() - 0.116) < 0.002
                if name == "Move":
                    assert h.max() > 0.235
        if name == "Attack":
            assert track("Head")[50, 1, 3] < -0.671
            assert track("Head")[50, 2, 3] < 0.81
    if actor == "warp_shrew":

        def loom(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        feet = [loom(f"Leg.{s}.{j}.Foot") for s in (-1, 1) for j in (-1, 1)]
        assert (
            np.array([abs(foot[:, 2, 3] - 0.071) < 0.0001 for foot in feet])
            .sum(axis=0)
            .min()
            >= 2
        )
        if name == "Move":
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.311
        if name == "Attack":
            for a in feet:
                assert np.ptp(a[46:50, :3, 3], axis=0).max() < 0.0001
            for s in [-1, 1]:
                spindle = np.linalg.inv(loom("Chest")) @ loom(f"Spindle.{s}")
                assert np.ptp(spindle[:, :3, 3], axis=0).max() < 0.0001
            tip = (
                loom("Snout")
                @ np.linalg.inv(np.array(rig.data.bones["Snout"].matrix_local))
                @ np.array([0, -0.943, 0.451, 1])
            )
            assert np.allclose(tip[46, :3], [-0.104, -1.481, 0.519], atol=0.001)

    if actor == "halo_mole":

        def burrow(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Nose",
            "Halo",
            "Tail",
            "Light",
            "Feeler.-1",
            "Feeler.1",
        } <= moving
        for j in range(4):
            foot = burrow(f"Palm.{j}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.079
            elif j % 2:
                assert np.ptp(foot, axis=0).max() < 0.0001
        if name == "Attack":
            assert (
                burrow("Palm.0")[:, 2, 3].argmax() < burrow("Palm.2")[:, 2, 3].argmax()
            )
            star = burrow("Light")[:, :3, 3]
            assert (
                star[:, 1].argmin() == 48
                and np.linalg.norm(star[48] - [0, -2.071, 0.697]) < 0.001
            )
    if actor == "gloam_cricket":

        def dusk_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Tail", "Seed", "Wing.1", "Wing.-1", "Feeler.1"} <= moving
        for s in [-1, 1]:
            for i in range(3):
                point = dusk_track(f"Leg.{s}.{i}.Foot")[:, :3, 3]
                if name == "Move":
                    assert np.ptp(point[:, 2]) > 0.116
                    assert (point[:, 2] < 0.0471).sum() >= 24
                elif name == "Attack":
                    assert (point[25:50, 2] > 0.048).all()
                    assert abs(point[50, 2] - 0.047) < 0.0001
                else:
                    assert np.ptp(point, axis=0).max() < 0.0001
        if name == "Attack":
            seed = np.linalg.inv(dusk_track("Root")) @ dusk_track("Seed")
            assert np.ptp(seed[:, :3, 3], axis=0).max() > 0.114

    if actor == "candlewake_crane":

        def votive(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert (
            np.ptp(np.linalg.inv(votive("Root")) @ votive("Wax"), axis=0).max() < 0.0001
        )
        assert (
            np.ptp(np.linalg.inv(votive("Head")) @ votive("Taper"), axis=0).max()
            < 0.0001
        )
        for s in [-1, 1]:
            if name == "Move":
                assert np.ptp(votive(f"Foot.{s}")[:, 2, 3]) > 0.21
            if name == "Attack":
                assert np.ptp(votive(f"Foot.{s}"), axis=0).max() < 0.0001
        size = np.linalg.norm(votive("Cinder")[:, :3, 0], axis=1)
        if name == "Attack":
            assert (
                np.linalg.norm(votive("Taper")[24, :3, 3] - votive("Wax")[24, :3, 3])
                < 0.001
            )
            assert (
                np.linalg.norm(votive("Cinder")[53, :3, 3] - [0, -2.492, 1.411]) < 0.001
            )
            assert size[53] > 0.999 and size[66] < 0.004
        else:
            assert size.max() < 0.004

    if actor == "escapement_nautilus":

        def clockwork(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        hinge = np.linalg.inv(clockwork("Root")) @ clockwork("Pendulum")
        assert np.ptp(hinge[:, :3, 3], axis=0).max() < 0.0001
        assert np.ptp(hinge[:, :3, :3], axis=0).max() > 0.44
        for s in (-1, 1):
            for i in range(5):
                rel = np.linalg.inv(clockwork(f"Arm.{s}.{i}")) @ clockwork(
                    f"Curl.{s}.{i}"
                )
                assert np.ptp(rel[:, :3, 3], axis=0).max() < 0.0001
                assert np.ptp(rel[:, :3, :3], axis=0).max() > 0.107
        for i in range(7):
            if name == "Attack":
                scale = np.linalg.norm(clockwork(f"Hour.{i}")[:, :3, 1], axis=1)
                assert scale[16 + i * 5] > 0.985 and scale[0] < 0.573

    if actor == "pew_auger":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            assert f"Antenna.{s}" in moving and f"Cover.{s}" in moving
            for i in range(3):
                h = track(f"Coxa.{s}.{i}.Hook")[:, 2, 3]
                assert abs(h.min() - 0.064) < 0.002
                if name == "Move":
                    assert h.max() > 0.197
        if name == "Attack":
            assert track("Spindle")[50, 1, 3] < -1.37
            assert track("Spindle")[50, 1, 3] < track("Spindle")[22, 1, 3] - 0.59
    if actor == "vitrifier":

        def kiln(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        feet = [kiln(f"Leg.{s}.{j}.Foot") for s in (-1, 1) for j in (-1, 1)]
        assert (
            np.array([abs(foot[:, 2, 3] - 0.113) < 0.0001 for foot in feet])
            .sum(axis=0)
            .min()
            >= 2
        )
        if name == "Move":
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.399
        if name == "Attack":
            for a in feet:
                assert np.ptp(a[64:68, :3, 3], axis=0).max() < 0.0001
            times = []
            for i in range(4):
                latch = np.linalg.inv(kiln("Root")) @ kiln(
                    f"Latch.{1 if i%2 else -1}.{i//2}"
                )
                times.append(
                    np.flatnonzero(
                        np.abs(latch[:, :3, :3] - latch[0, :3, :3]).max(axis=(1, 2))
                        > 0.37
                    )[0]
                )
            assert min(np.diff(times)) >= 8
            tip = (
                kiln("Cradle")
                @ np.linalg.inv(np.array(rig.data.bones["Cradle"].matrix_local))
                @ np.array([0, -0.083, 0.643, 1])
            )
            assert np.allclose(tip[64, :3], [-0.052, -1.347, 0.555], atol=0.001)

    if actor == "quench_dancer":

        def glass(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Beak", "Wing.1", "Wing.-1", "Silk.1", "Silk.-1"} | {
            f"Chitin.{j}" for j in range(8)
        } | {f"Claw.{j}" for j in range(6)} <= moving
        if name == "Attack":
            beak = glass("Beak")[:, :3, 3]
            assert (
                beak[:, 1].argmin() == 48
                and np.linalg.norm(beak[48] - [0, -2.147, 1.179]) < 0.001
            )
    if actor == "chimney_ram":

        def ram_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Stack.1",
            "Stack.-1",
            "Ear.1",
            "Ear.-1",
            "Neck",
            "Head",
            "Jaw",
        } <= moving
        for s in [-1, 1]:
            for part in ["Fore", "Hind"]:
                pads = ram_track(f"{part}.{s}.Foot")[:, :3, 3]
                assert abs(pads[:, 2].min() - 0.099) < 0.0001
                if name == "Move":
                    assert 0.121 < np.ptp(pads[:, 2]) < 0.126
                    assert (pads[:, 2] < 0.09901).sum() >= 23
                elif part == "Hind":
                    assert np.ptp(pads, axis=0).max() < 0.0001
        for s in [-1, 1]:
            stack = ram_track(f"Stack.{s}")
            assert (
                np.ptp(
                    (np.linalg.inv(ram_track("Root")) @ stack)[:, :3, 3], axis=0
                ).max()
                < 0.0001
            )
            if name == "Attack":
                large = 18 if s == 1 else 42
                small = 42 if s == 1 else 18
                cloud = ram_track(f"Cloud.{s}.2")
                scale = np.linalg.norm(cloud[:, :3, 0], axis=1)
                assert scale[large] > scale[small] + 0.39

    if actor == "mortar_lung":

        def lungs(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for j in range(3):
            rib = np.linalg.norm(lungs(f"Seam.{j}")[:, :3, 0], axis=1)
            assert rib.max() - rib.min() > 0.041
            if name == "Attack":
                assert rib[32] > 1.137 and rib[57] < 1.041
        for i in range(4):
            if name == "Move":
                assert np.ptp(lungs(f"Paw.{i}")[:, 2, 3]) > 0.107
            if name == "Attack":
                assert np.ptp(lungs(f"Paw.{i}"), axis=0).max() < 0.0001
        size = np.linalg.norm(lungs("Breath")[:, :3, 0], axis=1)
        if name == "Attack":
            assert (
                np.linalg.norm(lungs("Breath")[48, :3, 3] - [0, -2.496, 0.652]) < 0.001
            )
            assert size[48] > 0.999 and size[68] < 0.004
        else:
            assert size.max() < 0.004

    if actor == "ladle_bough":

        def ladle_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            for e in (-1, 1):
                foot = ladle_track(f"Foot.{s}.{e}")
                if name == "Move":
                    assert (
                        np.ptp(foot[:, 2, 3]) > 0.171 and np.ptp(foot[:, 1, 3]) > 0.381
                    )
                if name == "Attack":
                    assert abs(foot - foot[0]).max() < 0.0001
        for i in range(8):
            tilt = np.linalg.inv(ladle_track(f"Stem.{i}")) @ ladle_track(f"Cup.{i}")
            assert np.ptp(tilt[:, :3, 3], axis=0).max() < 0.0001
            if name == "Attack":
                pulse = np.linalg.norm(ladle_track(f"Spill.{i}")[:, :3, 0], axis=1)
                assert pulse.argmax() == 49 - i * 5 and pulse.max() > 1.71
                assert np.ptp(tilt[:, :3, :3], axis=0).max() > 0.261

    if actor == "vowel_eel":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for i in range(15):
            assert f"Ray.{i}" in moving
        assert "Jaw" in moving
        if name == "Attack":
            for i in range(19):
                a = track(f"Pearl.{i}")
                size = np.linalg.norm(a[:, :3, 0], axis=1)
                assert size.argmax() == 49 and size.min() < 0.23
                assert a[49, 1, 3] < -1.99
    if actor == "anther_barge":

        def barge(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        feet = [barge(f"Haunch.{s}.{j}.Foot") for s in (-1, 1) for j in (-1, 1)]
        assert (
            np.array([abs(foot[:, 2, 3] - 0.101) < 0.0001 for foot in feet])
            .sum(axis=0)
            .min()
            >= 2
        )
        if name == "Move":
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.311
        if name == "Attack":
            for a in feet:
                assert np.ptp(a[61:66, :3, 3], axis=0).max() < 0.0001
            for s in (-1, 1):
                for i in range(6):
                    sweep = np.linalg.inv(barge("Hull")) @ barge(f"Oar.{s}.{i}")
                    assert np.ptp(sweep[:, :3, :3], axis=0).max() > 1.2
            tip = (
                barge("Head")
                @ np.linalg.inv(np.array(rig.data.bones["Head"].matrix_local))
                @ np.array([0, -1.457, 0.711, 1])
            )
            assert np.allclose(tip[61, :3], [-0.057, -1.989, 0.648], atol=0.001)

    if actor == "weir_mother":

        def weir(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Jaw", "Tail", "Basket", "Barbel.1", "Barbel.-1"} | {
            f"Glimmer.{j}" for j in range(9)
        } <= moving
        for j in range(4):
            foot = weir(f"Foot.{j}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.114
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
        if name == "Attack":
            for j in range(9):
                light = weir(f"Glimmer.{j}")[:, :3, 3]
                assert light[:, 1].argmin() == 48 + j
            assert (
                np.linalg.norm(weir("Glimmer.0")[48, :3, 3] - [0, -2.273, 0.982])
                < 0.001
            )
    if actor == "castfin":

        def net_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Wing.1",
            "Wing.-1",
            "Head",
            "Back",
            "Barb.1",
            "Lip",
            "Curl.1",
            "Net",
        } <= moving
        assert np.ptp(net_track("Net")[:, 2, 3]) < 0.0001
        for i in range(18):
            tracks = net_track(f"Knot.{i}")
            if name == "Attack":
                assert np.flatnonzero(tracks[:, 2, 3] < 0.0391)[0] == 16 + 2 * i
            else:
                assert tracks[:, 2, 3].min() > 0.061

    if actor == "bootlace_leveret":

        def knot(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            assert (
                np.ptp(np.linalg.inv(knot("Head")) @ knot(f"Ear.{s}"), axis=0).max()
                > 0.074
            )
        palms = np.array([knot(f"Paw.{i}")[:, 2, 3] for i in range(4)])
        if name == "Move":
            for foot in palms:
                assert np.ptp(foot) > 0.102
        if name == "Attack":
            assert np.min(palms[:, 29:40]) > 0.127
            assert np.max(palms[:, 42]) < 0.048
            assert (
                np.linalg.norm(knot("Landing")[42, :3, 3] - [0.314, -1.934, 0.027])
                < 0.001
            )
            assert (
                np.ptp(np.linalg.inv(knot("Ear.1")) @ knot("Lace.1"), axis=0).max()
                > 0.301
            )

    if actor == "folio_heron":

        def beak_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Throat",
            "Head",
            "Jaw",
            "Neck",
            "Chest",
            "Wing.1",
            "Wing.-1",
            "Tail",
        } <= moving
        for s in (-1, 1):
            heel = beak_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(heel[:, 2, 3]) > 0.13 and np.ptp(heel[:, 1, 3]) > 0.39
            if name == "Attack":
                assert abs(heel - heel[0]).max() < 0.0001
                quill = np.linalg.inv(beak_track(f"Wing.{s}")) @ beak_track(
                    f"Quill.{s}"
                )
                assert np.ptp(quill[:, :3, 3], axis=0).max() < 0.0001
                assert np.ptp(quill[:, :3, :3], axis=0).max() > 0.35
        if name == "Attack":
            for s in (-1, 1):
                leaf = np.linalg.inv(beak_track(f"Quill.{s}")) @ beak_track(f"Leaf.{s}")
                assert np.ptp(leaf[:, :3, 3], axis=0).max() < 0.0001
                assert np.ptp(leaf[:, :3, :3], axis=0).max() > 0.317

    if actor == "lanternhind":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            for limb in ("Hind", "Fore"):
                h = track(f"{limb}.{s}.Hoof")[:, 2, 3]
                assert h.min() > 0.107 and h.min() < 0.111
                if name == "Move":
                    assert h.max() > 0.259
            assert f"Ear.{s}" in moving
            for i in range(3):
                n = f"Lamp.{s}.{i}"
                assert n in moving
                if name == "Attack":
                    glow = np.linalg.norm(track(n + ".Light")[:, :3, 0], axis=1)
                    assert glow[51] > 2.12 and glow[0] < 1.13
    if actor == "hinge_widow":

        def wardkey(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        feet = [wardkey(f"Stilt.{i}.Foot") for i in range(8)]
        assert (
            np.array([abs(foot[:, 2, 3] - 0.041) < 0.0001 for foot in feet])
            .sum(axis=0)
            .min()
            >= 4
        )
        if name == "Move":
            assert min(np.ptp(a[:, 1, 3]) for a in feet) > 0.448
        if name == "Attack":
            for i in range(7):
                h = (np.linalg.inv(wardkey("Shell")) @ wardkey(f"Key.{i}"))[:, :3, 3]
                assert np.ptp(h, axis=0).max() > 0.266
            tip = (
                wardkey("Gate")
                @ np.linalg.inv(np.array(rig.data.bones["Gate"].matrix_local))
                @ np.array([0, -0.49, 2.519, 1])
            )
            assert np.allclose(tip[57, :3], [0.14, -1.98, 1.623], atol=0.001)

    if actor == "hawser_hand":

        def tow(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Hub", "Tow"} | {f"Twist.{j}" for j in range(16)} <= moving
        for j in range(5):
            foot = tow(f"Pad.{j}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.126
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
        if name == "Attack":
            ring = tow("Tow")[:, :3, 3]
            assert (
                ring[:, 1].argmin() == 48
                and np.linalg.norm(ring[48] - [0, -2.112, 0.863]) < 0.001
            )
            points = []
            for j in range(3, 16):
                points.append(int(np.argmax(tow(f"Twist.{j}")[:37, 2, 3])))
            assert points[-1] - points[0] >= 8
    if actor == "orchard_below":

        def grove_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Arbor.1",
            "Arbor.-1",
            "Bundle.1",
            "Graft.0",
            "Plot.1",
        } <= moving
        root = np.linalg.inv(grove_track("Root"))
        for i in range(3):
            track = grove_track(f"Graft.{i}")
            assert np.ptp((root @ track)[:, :3, 3], axis=0).max() < 0.0001
            if name == "Attack":
                assert np.argmax(np.linalg.norm(track[:, :3, 1], axis=1)) == 50
        for i in range(4):
            track = np.linalg.inv(grove_track(f"Branch.{i}")) @ grove_track(f"Plot.{i}")
            if name == "Attack":
                assert np.ptp(track[:, :3, 3], axis=0).max() > 0.312

    if actor == "communion_walker":

        def gaze(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for j in range(8):
            assert np.ptp(gaze(f"Singer.{j}")[:, :3, :3], axis=0).max() > 0.083
        for s in [-1, 1]:
            if name == "Move":
                assert np.ptp(gaze(f"Foot.{s}")[:, 2, 3]) > 0.206
            if name == "Attack":
                assert np.ptp(gaze(f"Foot.{s}"), axis=0).max() < 0.0001
        size = np.linalg.norm(gaze("Twig")[:, :3, 0], axis=1)
        if name == "Attack":
            assert np.linalg.norm(gaze("Twig")[49, :3, 3] - [0, -2.198, 0.023]) < 0.001
            assert size[49] > 0.999 and size[40] < 0.004
            assert (
                np.linalg.norm(
                    gaze("Shoot")[:, :3, 3] - gaze("Head")[:, :3, 3], axis=1
                ).max()
                < 0.001
            )
        else:
            assert size.max() < 0.004

    if actor == "nerve_gardener":

        def vine_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(vine_track(f"Forearm.{s}")) @ vine_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = vine_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.14 and np.ptp(foot[:, 1, 3]) > 0.43
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            for i in range(5):
                rel = np.linalg.inv(vine_track(f"Hand.{s}")) @ vine_track(
                    f"Twig.{s}.{i}"
                )
                assert np.ptp(rel[:, :3, 3], axis=0).max() < 0.0001
                assert {f"Twig.{s}.{i}", f"Wire.{s}.{i}"} <= moving
            pulse = np.linalg.norm(vine_track(f"Graft.{s}")[:, :3, 0], axis=1)
            if name == "Attack":
                assert pulse.argmax() == 49 and pulse.max() > 0.999
            else:
                assert pulse.max() < 0.001

    if actor == "grave_cap":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in [
            *(f"Stilt.{i}" for i in range(3)),
            *(f"Heel.{i}" for i in range(3)),
            "Lid.1",
            "Lid.-1",
        ]:
            assert n in moving, n
        if name == "Attack":
            assert track("Root")[37, 2, 3] - track("Root")[0, 2, 3] > 0.18
            for i in range(9):
                a = track(f"Spore.{i}")
                assert np.linalg.norm(a[:, :3, 0], axis=1).argmax() == 52
                assert a[52, 1, 3] < -1.5
    if actor == "eastmost_penitent":

        def pilgrim(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            assert np.ptp(pilgrim(f"Shin.{s}"), axis=0).max() < 0.0001
            assert np.ptp(pilgrim(f"Foot.{s}"), axis=0).max() < 0.0001
        if name == "Move":
            assert np.ptp(pilgrim("Root")[:, 1, 3]) > 0.251
        if name == "Attack":
            tip = (
                pilgrim("Last")
                @ np.linalg.inv(np.array(rig.data.bones["Last"].matrix_local))
                @ np.array([0, -2.72, 1.078, 1])
            )
            assert np.allclose(tip[58, :3], [0.033, -3.008, 0.691], atol=0.001)

    if actor == "lung_tax_office":

        def tax(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Crown", "Refund"} | {f"Stack.{j}" for j in range(4)} | {
            f"Rack.{j}" for j in range(4)
        } <= moving
        for j in range(6):
            foot = tax(f"Foot.{j}")[:, :3, 3]
            if name == "Move":
                assert np.ptp(foot[:, 2]) > 0.184
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
        if name == "Attack":
            stream = tax("Refund")[:, :3, 3]
            assert (
                stream[:, 1].argmin() == 48
                and np.linalg.norm(stream[48] - [0, -2.26, 1.314]) < 0.001
            )
    if actor == "ninth_breath_collector":

        def tithe_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Bowl", "Base", "Lung", "Ghost", "Mask.1", "Mask.-1"} <= moving
        for i in range(9):
            n = (
                "Head"
                if i == 0
                else "Mask.1" if i == 1 else "Mask.-1" if i == 8 else f"Mask.{i}"
            )
            local = np.linalg.inv(tithe_track(n)) @ tithe_track(f"Line.{i}")
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4
            if name == "Attack":
                scale = np.linalg.norm(tithe_track(f"Glow.{i}")[:, :3, 0], axis=1)
                assert np.flatnonzero(scale > 0.92)[0] == 5 + 4 * ((i - 1) % 9)
        if name == "Attack":
            assert (
                np.linalg.norm(tithe_track("Ghost")[50, :3, 3] - [0, -1.884, 1.177])
                < 0.0001
            )

    if actor == "hollow_smelter":

        def pressure(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for j in range(14):
            assert np.ptp(pressure(f"Tail.{j}")[:, :3, :3], axis=0).max() > 0.081
        for s in [-1, 1]:
            if name == "Move":
                assert np.ptp(pressure(f"Foot.{s}")[:, 2, 3]) > 0.127
            if name == "Attack":
                assert np.ptp(pressure(f"Foot.{s}"), axis=0).max() < 0.0001
        size = np.linalg.norm(pressure("Jet")[:, :3, 0], axis=1)
        if name == "Attack":
            assert (
                np.linalg.norm(pressure("Flare")[46, :3, 3] - [0, -0.926, 1.124])
                < 0.001
            )
            assert (
                np.linalg.norm(pressure("Jet")[46, :3, 3] - [0, -2.374, 1.124]) < 0.001
            )
            assert size[46] > 0.999 and size[66] < 0.004
        else:
            assert size.max() < 0.004

    if actor == "sleeve_crawler":

        def sleeve_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            for j in (0, 1):
                foot = sleeve_track(f"Lip.{s}.{j}")
                if name == "Move":
                    assert (
                        np.ptp(foot[:, 2, 3]) > 0.141 and np.ptp(foot[:, 1, 3]) > 0.341
                    )
                if name == "Attack":
                    assert abs(foot - foot[0]).max() < 0.0001
        for i in range(3):
            smoke = sleeve_track(f"Breath.{i}")
            assert f"Breath.{i}" in moving
            anchor = np.linalg.inv(sleeve_track("Head")) @ smoke
            assert np.ptp(anchor[:, :3, 3], axis=0).max() < 0.0001
            if name == "Attack":
                assert np.linalg.norm(smoke[49, :3, 0]) > 1.101

    if actor == "destination_erased":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            for k in ("Knell", "Road", "Axle"):
                for i in range(6 if k == "Axle" else 3):
                    n = f"{k}.{s}.{i}"
                    assert n in moving, n
                    if k == "Axle":
                        assert np.ptp(track(n)[:, 2, 3]) < 0.001
                    if k == "Road" and name == "Attack":
                        size = np.linalg.norm(track(n)[:, :3, 2], axis=1)
                        assert size.argmax() == 54 and size[54] > 4.37
    if actor == "empty_caravan":

        def convoy(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for i in range(6):
            hub = convoy(f"Hub.{i}")
            assert np.max(abs(hub[:, 2, 3] - 0.279)) < 0.0001
            assert np.max(abs(hub[:, :3, 3] - convoy(f"Cart.{i}")[:, :3, 3])) < 0.0001
        assert (
            np.ptp(
                (np.linalg.inv(convoy("Head")) @ convoy("Guide"))[:, :3, 3], axis=0
            ).max()
            < 0.0001
        )
        if name == "Attack":
            assert np.ptp(convoy("Bow.3")[:, 2, 3]) > 0.219
            assert np.ptp(convoy("Manifest")[:, 2, 3]) > 0.201
            tip = (
                convoy("Guide")
                @ np.linalg.inv(np.array(rig.data.bones["Guide"].matrix_local))
                @ np.array([0, -1.674, 0.279, 1])
            )
            assert np.allclose(tip[69, :3], [0.267, -2.526, 0.279], atol=0.001)

    if actor == "river_remembers_backward":

        def river(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Spate", "Iris", "Ebb.1", "Ebb.-1"} | {
            f"Curl.{s}.{j}" for s in (-1, 1) for j in range(1, 6)
        } <= moving
        if name == "Attack":
            spate = river("Spate")[:, :3, 3]
            assert (
                spate[:, 1].argmin() == 48
                and np.linalg.norm(spate[48] - [0, -2.317, 1.221]) < 0.001
            )
            pulses = []
            for j in range(5, 0, -1):
                rel = (np.linalg.inv(river("Root")) @ river(f"Echo.{j}"))[:, :3, 3]
                pulses.append(
                    int(
                        np.where(np.linalg.norm(rel[:41] - rel[0], axis=1) > 0.185)[0][
                            0
                        ]
                    )
                )
            assert np.all(np.diff(pulses) > 0)
    if actor == "puddle_face":

        def drain_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Mouth", "Eye.1", "Eye.-1", "Lip", "Wave.4"} <= moving
        for i in range(9):
            track = drain_track(f"Sight.{i}")
            assert np.ptp(track[:, 2, 3]) < 0.0001
            if name == "Attack":
                scale = np.linalg.norm(track[31, :3, 0])
                if i == 5:
                    assert scale > 0.999
                else:
                    assert scale < 0.003
        if name == "Attack":
            assert (
                np.linalg.norm(drain_track("Head")[50, :3, 3] - [0, -1.179, 0.042])
                < 0.0001
            )

    if actor == "master_cubit":

        def measure(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert (
            np.linalg.norm(
                measure("Plumb")[:, :3, 3] - measure("Hand.1")[:, :3, 3], axis=1
            ).max()
            < 0.0001
        )
        assert (
            np.ptp(np.linalg.inv(measure("Hand.1")) @ measure("Plumb"), axis=0).max()
            > 0.1
        )
        for s in [-1, 1]:
            if name == "Move":
                assert np.ptp(measure(f"Foot.{s}")[:, 2, 3]) > 0.161
            if name == "Attack":
                assert np.ptp(measure(f"Foot.{s}"), axis=0).max() < 0.0001
        size = np.linalg.norm(measure("Unit")[:, :3, 0], axis=1)
        if name == "Attack":
            assert abs(measure("End")[55, 1, 3] + 2.413) < 0.001
            assert (
                np.linalg.norm(measure("Unit")[55, :3, 3] - [0, -2.413, 0.014]) < 0.001
            )
            assert size[55] > 0.999 and size[85] < 0.004
        else:
            assert size.max() < 0.004

    if actor == "folded_registrar":

        def margin(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in (
            "Head",
            *[f"Leaf.{i}" for i in range(1, 6)],
            *[f"Voice.{i}" for i in range(6)],
        ):
            assert n in moving, n
        for i in range(6):
            size = np.linalg.norm(margin(f"Rule.{i}")[:, :3, 0], axis=1)
            if name == "Attack":
                assert size.argmax() == 51 and size[51] > 0.999
                assert margin(f"Rule.{i}")[51, 1, 3] < -1.74
            else:
                assert size.max() < 0.001
    if actor == "drawerling":

        def drawer_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Pull", "Chest", *(f"Label.{i}" for i in range(5))} <= moving
        pull = np.linalg.inv(drawer_track("Head")) @ drawer_track("Pull")
        assert np.ptp(pull[:, :3, 3], axis=0).max() < 0.0001
        for s in [-1, 1]:
            for e in [-1, 1]:
                wheel = drawer_track(f"Wheel.{s}.{e}")
                assert np.ptp(wheel[:, 2, 3]) < 0.0001
                if name == "Move":
                    assert np.ptp(wheel[:, :3, :3], axis=0).max() > 1.96
                assert {f"Finger.{s}.{e}.{j}" for j in range(5)} <= moving
                line = np.linalg.norm(drawer_track(f"Grid.{s}.{e}")[:, :3, 0], axis=1)
                if name == "Attack":
                    assert line[22] > 0.999 and line[49] > 0.999 and line[-1] < 0.001
                else:
                    assert line.max() < 0.001

    if actor == "house_that_cares":

        def ward(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        tips = np.array([ward(f"Hands.{i}")[:, 2, 3] for i in range(16)])
        assert (np.abs(tips - 0.584) < 0.0001).sum(axis=0).min() >= 8
        if name == "Move":
            assert np.min(np.ptp(tips, axis=1)) > 0.1
        if name == "Attack":
            door = np.linalg.inv(ward("Ward")) @ ward("Porch")
            assert np.ptp(door[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(door[:, :3, :3], axis=0).max() > 1.12
            lip = (
                ward("Ramp")
                @ np.linalg.inv(np.array(rig.data.bones["Ramp"].matrix_local))
                @ np.array([-0.58, -1.32, 0.735, 1])
            )
            tip = lip
            assert np.allclose(tip[78, :3], [-0.388, -2.832, 0.532], atol=0.001)

    if actor == "matron_empty_beds":

        def margin(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in (
            "Head",
            "Cowl",
            "Thread",
            "Hand.1",
            "Hand.-1",
            *[f"Cot.{s}.{j}" for s in (-1, 1) for j in range(6)],
            *[f"Linen.{s}.{j}" for s in (-1, 1) for j in range(6)],
        ):
            assert n in moving, n
        for s in (-1, 1):
            foot = margin(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.089
            else:
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Attack":
            for sign in (-1, 1):
                local = np.linalg.inv(margin(f"Cot.{sign}.2")) @ margin(
                    f"Linen.{sign}.2"
                )
                assert np.linalg.norm(local[41, :3, 3] - local[0, :3, 3]) > 0.014
            touch = margin("Thread")[:, 1, 3]
            print("Mutual Pillows", touch.argmin(), touch.min())
            assert touch.argmin() == 51 and touch[51] < -1.62
    if actor == "wax_nurse":

        def ward_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Lantern", "Wax", "Spark", "Skirt", "Tab.1"} <= moving

        def pinned(parent, child):
            local = np.linalg.inv(ward_track(parent)) @ ward_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = ward_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.246) < 0.001
                assert 0.060 < np.ptp(foot[:, 2]) < 0.062
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Chest", "Lantern")
        pinned("Lantern", "Wax")
        if name == "Attack":
            assert (
                np.linalg.norm(ward_track("Spark")[50, :3, 3] - [0, -1.656, 1.172])
                < 0.0001
            )
        assert np.ptp(ward_track("Skirt")[:, 2, 3]) < 0.0001

    if actor == "sheet_orderly":

        def infirmary(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        palms = []
        for j in range(4):
            hand = infirmary(f"Hand.{j}")
            palms.append(hand[:, 2, 3])
            assert np.ptp(hand[:, :3, :3], axis=0).max() < 0.0001
            assert np.ptp(infirmary(f"Lamp.{j}")[:, :3, :3], axis=0).max() > 0.051
            if name == "Move":
                assert np.ptp(hand[:, 2, 3]) > 0.15
            if name == "Attack" and j < 2:
                assert abs(hand[48, 1, 3] + 2.024) < 0.001
                assert abs(hand[48, 2, 3] - 0.151) < 0.001
        assert np.min((np.abs(np.array(palms) - 0.151) < 0.001).sum(axis=0)) >= 2
        size = np.linalg.norm(infirmary("Line")[:, :3, 0], axis=1)
        if name == "Attack":
            assert size[29] > 0.999 and size[72] < 0.004
            assert abs(infirmary("Line")[48, 1, 3] + 2.316) < 0.001
        else:
            assert size.max() < 0.004

    if actor == "keel_crawler":

        def swell(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Mandible.1", "Mandible.-1", "Hull.-1", "Hull.1", "Ridge"} | {
            f"Feeler.{s}.{j}" for s in (-1, 1) for j in range(7)
        } <= moving
        for i in range(6):
            foot = swell(f"Foot.{i}")[:, :3, 3]
            if name != "Move":
                assert np.ptp(foot, axis=0).max() < 0.0001
            else:
                assert np.ptp(foot[:, 2]) > 0.144
        if name == "Attack":
            ridge = swell("Ridge")[:, :3, 3]
            assert (
                ridge[:, 1].argmin() == 48
                and np.linalg.norm(ridge[48] - [0, -2.114, 0.273]) < 0.001
            )
    if actor == "compass_slug":

        def compass_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Tail",
            "Head",
            "Mantle",
            *(f"Dial.{i}" for i in range(4)),
            *(f"Wave.{i}" for i in range(6)),
        } <= moving
        for j in range(4):
            rel = np.linalg.inv(compass_track(f"Eye.{j}")) @ compass_track(f"Dial.{j}")
            assert np.ptp(rel[:, :3, 3], axis=0).max() < 0.0001
            if name == "Attack":
                assert np.ptp(rel[:, :3, :3], axis=0).max() > 0.23
        for i in range(6):
            sole = compass_track(f"Wave.{i}")
            assert np.ptp(sole[:, 2, 3]) < 0.0001
            if name == "Move":
                assert (
                    np.ptp((np.linalg.inv(compass_track("Root")) @ sole)[:, 1, 3])
                    > 0.116
                )

    if actor == "needle_pilgrim":

        def compass_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Needle", "Head", "Vane.1", "Vane.-1", "Fringe.1", "Drift.1"} <= moving
        for i in range(12):
            n = "Vane.1" if i == 0 else "Vane.-1" if i == 1 else f"Vellum.{i}"
            local = np.linalg.inv(compass_track(n)) @ compass_track(f"Fringe.{i}")
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4
            assert np.ptp(local[:, :3, :3], axis=0).max() > 0.021
        point = compass_track("Needle")
        tip = point[:, :3, 3] + point[:, :3, 1] * 1.698
        assert min(tip[:, 2]) > 0.011
        if name == "Attack":
            assert abs(tip[50, 1] + 1.604) < 0.001, tip[50]
            assert np.argmin(tip[:, 1]) in range(48, 53)

    if actor == "vesper_engine":

        def evensong(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        wheel = evensong("Wheel")
        for n in ["Wheel.2", "Wheel.3"]:
            assert np.max(abs(evensong(n)[:, :3, 3] - wheel[:, :3, 3])) < 0.0001
        if name == "Move":
            l, r = evensong("Foot.-1"), evensong("Foot.1")
            assert np.max(np.minimum(l[:, 2, 3], r[:, 2, 3])) < 0.185
            assert min(np.ptp(foot[:, 1, 3]) for foot in [l, r]) > 0.511
        if name == "Attack":
            for s in [-1, 1]:
                assert np.ptp(evensong(f"Foot.{s}")[83:91], axis=0).max() < 0.0001
            for i in range(3):
                peaks = np.flatnonzero(
                    evensong(f"Tower.{i}")[:60, 2, 3]
                    > evensong(f"Tower.{i}")[0, 2, 3] + 0.207
                )
                assert abs(peaks[0] - (12 + i * 18)) < 5
            tip = (
                evensong("Handbell")
                @ np.linalg.inv(np.array(rig.data.bones["Handbell"].matrix_local))
                @ np.array([0.876, -0.279, 0.766, 1])
            )
            assert np.allclose(tip[86, :3], [-0.067, -2.114, 0.867], atol=0.001)

    if actor == "echo_sutler":

        def margin(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in (
            "Head",
            "Oracle",
            "Exchange",
            "Leaf.1",
            "Leaf.-1",
            "Hand.1",
            "Hand.-1",
            *[f"Peal.{i}" for i in range(8)],
            *[f"Tongue.{i}" for i in range(8)],
        ):
            assert n in moving, n
        for s in (-1, 1):
            foot = margin(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.089
            else:
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Attack":
            for i in range(8):
                local = np.linalg.inv(margin("Chest")) @ margin(f"Peal.{i}")
                assert abs(local[:, :3, 3] - local[0, :3, 3]).max() < 0.0001
                assert abs(local[:, :3, :3] - local[0, :3, :3]).max() > 0.36
                k = 9 + 6 * i
                assert abs(local[k, :3, :3] - local[0, :3, :3]).max() > 0.345
            touch = margin("Exchange")[:, 1, 3]
            print("Memory Price", touch.argmin(), touch.min())
            assert touch.argmin() == 51 and touch[51] < -1.32
    if actor == "rope_larva":

        def toll_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Tail",
            "Head",
            "Clapper",
            "Cage.1",
            "Cage.-1",
            *(f"Tail.{i}" for i in range(1, 7)),
            *(f"Fray.{i}" for i in range(3)),
        } <= moving
        hinge = np.linalg.inv(toll_track("Head")) @ toll_track("Clapper")
        assert np.ptp(hinge[:, :3, 3], axis=0).max() < 0.0001
        if name == "Move":
            assert np.ptp(toll_track("Root")[:, 2, 3]) > 0.23
        for i in range(5):
            pulse = np.linalg.norm(toll_track(f"Toll.{i}")[:, :3, 0], axis=1)
            if name == "Attack":
                assert pulse.argmax() == 21 + i * 7 and pulse.max() > 0.999
            else:
                assert pulse.max() < 0.001

    if actor == "pelvis_paladin":

        def hoops(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for j in range(4):
            q = hoops(f"Girdle.{j}")
            assert np.ptp(q, axis=0).max() > 0.081
            if name == "Move":
                assert np.ptp(q[:, 0, 0]) > 1.91
        for j in range(11):
            a = hoops(f"Spine.{j}")
            b = hoops(f"Spine.{j+1}" if j < 10 else "Needle")
            assert (
                abs(np.linalg.norm(b[:, :3, 3] - a[:, :3, 3], axis=1) - 0.118).max()
                < 0.001
            )
        if name == "Attack":
            needle = hoops("Needle")[47, :3, 3]
            assert abs(needle[1] + 2.196) < 0.001 and abs(needle[0]) < 0.001
            assert needle[2] > 1.41

    if actor == "marrow_factor":

        def marrow(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Jaw.1", "Jaw.-1", "Spur.1", "Spur.-1"} | {
            f"Pearl.{j}.{k}" for j in range(5) for k in range(3)
        } <= moving
        for j in range(5):
            row = []
            for k in range(3):
                pos = (np.linalg.inv(marrow("Head")) @ marrow(f"Pearl.{j}.{k}"))[
                    :, :3, 3
                ]
                assert np.ptp(pos[:, [0, 2]], axis=0).max() < 0.0001
                row.append(pos[:, 1])
            assert np.min(np.diff(row, axis=0)) > 0.134
        if name == "Attack":
            skull = marrow("Skull.1")[:, :3, 3]
            assert np.linalg.norm(skull[48] - [0, -1.963, 1.21]) < 0.001
    if actor == "tooth_rook":

        def beak_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Bite",
            "Head",
            "Jaw",
            "Neck",
            "Chest",
            "Wing.1",
            "Wing.-1",
            "Tail",
        } <= moving
        for s in (-1, 1):
            heel = beak_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(heel[:, 2, 3]) > 0.13 and np.ptp(heel[:, 1, 3]) > 0.39
            if name == "Attack":
                assert abs(heel - heel[0]).max() < 0.0001
                quill = np.linalg.inv(beak_track(f"Wing.{s}")) @ beak_track(
                    f"Quill.{s}"
                )
                assert np.ptp(quill[:, :3, 3], axis=0).max() < 0.0001
                assert np.ptp(quill[:, :3, :3], axis=0).max() > 0.35
        if name == "Attack":
            bite = np.linalg.inv(beak_track("Chest")) @ beak_track("Bite")
            assert np.linalg.norm(bite[29, :3, 3] - bite[49, :3, 3]) > 0.071

    if actor == "interval_thief":

        def thief(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Iris.1", "Iris.-1", "Bridge", "Rest"} | {
            f"Arc.{s}.{h}" for s in (-1, 1) for h in (-1, 1)
        } <= moving
        separation = thief("Orbit.1")[:, :3, 3] - thief("Orbit.-1")[:, :3, 3]
        assert np.max(abs(np.linalg.norm(separation, axis=1) - 1.374)) < 0.0001
        if name == "Attack":
            rest = thief("Rest")[:, :3, 3]
            assert (
                rest[:, 1].argmin() == 48
                and np.linalg.norm(rest[48] - [0, -2.197, 1.046]) < 0.001
            )
    if actor == "breathless_note":

        def decay(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert (
            np.ptp(
                (np.linalg.inv(decay("Curl")) @ decay("Tip"))[:, :3, 3], axis=0
            ).max()
            < 0.0001
        )
        if name == "Attack":
            tip = decay("Echo.0")
            assert np.ptp(tip[:, 1, 3]) > 1.51
            arrival = []
            for i in range(9):
                y = decay(f"Echo.{i}")[:, 1, 3] - decay("Root")[:, 1, 3]
                arrival.append(np.flatnonzero(y < -0.39)[0])
            assert arrival[-1] - arrival[0] >= 7
            assert np.allclose(tip[49, :3, 3], [0.095, -1.703, 0.957], atol=0.001)

    if actor == "pause_inquisitor":

        def margin(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in (
            "Head",
            "Pause",
            "Half.1",
            "Half.-1",
            "Digits.1",
            "Digits.-1",
            "Cord",
            "Hand.1",
            "Hand.-1",
        ):
            assert n in moving, n
        for s in (-1, 1):
            foot = margin(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.089
            else:
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Attack":
            for sign in (-1, 1):
                local = np.linalg.inv(margin("Pause")) @ margin(f"Half.{sign}")
                assert abs(local[51, :3, :3] - local[0, :3, :3]).max() > 0.65
            touch = margin("Pause")[:, 1, 3]
            print("Intervening Mark", touch.argmin(), touch.min())
            assert touch.argmin() == 51 and touch[51] < -1.47
    if actor == "mute_porter":

        def porter_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Veil", "Door", "Corridor.0", "Husk.1", "Rag.1"} <= moving

        def pinned(parent, child):
            local = np.linalg.inv(porter_track(parent)) @ porter_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = porter_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 0]) - 0.192) < 0.001
                assert 0.093 < np.ptp(foot[:, 2]) < 0.095
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Head", "Veil")
        pinned("Chest", "Door")
        for s in [-1, 1]:
            for i in range(5):
                pinned(f"Hand.{s}", f"Finger.{s}.{i}")
        if name == "Attack":
            for i in range(4):
                track = porter_track(f"Corridor.{i}")
                assert (
                    np.linalg.norm(
                        track[50, :3, 3] - [0, -1.463 + i * 0.213, 0.908 + 0.047 * i]
                    )
                    < 0.0001
                )
                assert np.linalg.norm(track[7 + 5 * i, :3, 0]) < 0.01
                assert np.linalg.norm(track[14 + 5 * i, :3, 0]) > 0.99

    if actor == "clinker_page":

        def absent(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            for a, b in [("Hand", "Shaft"), ("Shaft", "Grip")]:
                assert (
                    np.ptp(
                        np.linalg.inv(absent(f"{a}.{s}")) @ absent(f"{b}.{s}"), axis=0
                    ).max()
                    < 0.0001
                )
            assert absent(f"Grip.{s}")[:, 2, 3].min() > 0.022
            if name == "Move":
                assert np.ptp(absent(f"Foot.{s}")[:, 2, 3]) > 0.127
            if name == "Attack":
                assert np.ptp(absent(f"Foot.{s}"), axis=0).max() < 0.0001
        size = np.linalg.norm(absent("Shadow")[:, :3, 0], axis=1)
        if name == "Attack":
            assert (
                np.linalg.norm(absent("Grip.1")[52, :3, 3] - [0, -2.091, 1.286]) < 0.001
            )
            assert size[16] > 1.21 and size[47] < 0.004
            assert absent("Spur")[16, 2, 3] > absent("Head")[16, 2, 3] + 0.44
            assert absent("Grip.1")[16, 2, 3] < 0.59
        else:
            assert size.max() < 0.004

    if actor == "furnace_louse":

        def heat_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            assert f"Mandible.{s}" in moving and f"Feeler.{s}" in moving
            for i in range(5):
                leg = heat_track(f"Link.{s}.{i}")
                port = np.linalg.inv(heat_track("Root")) @ leg
                assert np.ptp(port[:, :3, 3], axis=0).max() < 0.114
                heel = heat_track(f"Foot.{s}.{i}")
                if name == "Move":
                    assert (
                        np.ptp(heel[:, 2, 3]) > 0.106 and np.ptp(heel[:, 1, 3]) > 0.28
                    )
                if name == "Attack":
                    assert abs(heel - heel[0]).max() < 0.0001
            for i in range(10):
                pulse = np.linalg.norm(heat_track(f"Heat.{s}.{i}")[:, :3, 0], axis=1)
                if name == "Attack":
                    assert pulse.argmax() == 13 + i * 4 and pulse.max() > 0.999
                else:
                    assert pulse.max() < 0.001

    if actor == "knot_leg_magus":

        def pool(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Pan.-1", "Pan.1", "Mark", "Seal"} | {
            f"Rush.{s}.{j}" for s in (-1, 1) for j in range(5)
        } <= moving
        for s in (-1, 1):
            foot = pool(f"Foot.{s}")[:, :3, 3]
            if name != "Move":
                assert np.ptp(foot, axis=0).max() < 0.0001
            else:
                assert np.ptp(foot[:, 2]) > 0.24
            rel = np.linalg.inv(pool(f"Hand.{s}")) @ pool(f"Pan.{s}")
            assert np.ptp(rel[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            seal = pool("Seal")[:, :3, 3]
            assert (
                seal[:, 1].argmin() == 48
                and np.linalg.norm(seal[48] - [0, -2.087, 0.924]) < 0.001
            )
    if actor == "wicker_child":

        def reed(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for child, parent in [
            ("Head", "Basket"),
            ("Plumb", "Head"),
            ("Hand.1", "Forearm.1"),
            ("Foot.-1", "Shin.-1"),
        ]:
            assert (
                np.ptp(
                    (np.linalg.inv(reed(parent)) @ reed(child))[:, :3, 3], axis=0
                ).max()
                < 0.0001
            )
        if name == "Move":
            assert np.ptp((reed("Foot.1") - reed("Foot.-1"))[:, 1, 3]) > 0.298
        if name == "Attack":
            assert np.ptp(reed("Seed")[:, 1, 3]) > 1.391
            pulses = np.linalg.inv(reed("Basket")) @ reed("Head")
            for i in range(8):
                assert np.ptp(pulses[6 * i : 6 * i + 7, :3, :3], axis=0).max() > 0.047
            tip = reed("Seed")
            assert np.allclose(tip[69, :3, 3], [-0.097, -1.677, 0.912], atol=0.001)

    if actor == "tide_sacristan":

        def vigil_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Halo", "Vigil", "Spill", "Train", "Shawl.1"} <= moving

        def pinned(parent, child):
            local = np.linalg.inv(vigil_track(parent)) @ vigil_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = vigil_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.342) < 0.001
                assert 0.103 < np.ptp(foot[:, 2]) < 0.105
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Head", "Halo")
        pinned("Chest", "Vigil")
        for s in [-1, 1]:
            for i in range(5):
                pinned(f"Hand.{s}", f"Finger.{s}.{i}")
                pinned(f"Finger.{s}.{i}", f"Wick.{s}.{i}")
                if name == "Attack":
                    w = vigil_track(f"Wick.{s}.{i}")
                    scale = np.linalg.norm(w[:, :3, 0], axis=1)
                    assert scale[7 + (4 - i) * 4] > 1.29
                    if i != 4:
                        assert scale[7 + (3 - i) * 4] < 0.01
        if name == "Attack":
            assert (
                np.linalg.norm(vigil_track("Spill")[50, :3, 3] - [0, -1.583, 1.133])
                < 0.0001
            )

    if actor == "trench_waif":

        def camp(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for a, b in [("Hand.-1", "Shovel"), ("Shovel", "Toe")]:
            assert np.ptp(np.linalg.inv(camp(a)) @ camp(b), axis=0).max() < 0.0001
        for j in range(5):
            small = np.linalg.inv(camp("Chest")) @ camp(f"Recruit.{j}")
            assert np.ptp(small[:, 2, 3]) > 0.019
        for s in [-1, 1]:
            if name == "Move":
                assert np.ptp(camp(f"Foot.{s}")[:, 2, 3]) > 0.127
            if name == "Attack":
                assert np.ptp(camp(f"Foot.{s}"), axis=0).max() < 0.0001
        assert camp("Toe")[:, 2, 3].min() > 0.014
        size = np.linalg.norm(camp("Havoc")[:, :3, 0], axis=1)
        if name == "Attack":
            assert (
                np.linalg.norm(camp("Toe")[36, :3, 3] - [-0.314, -1.146, 0.016]) < 0.001
            )
            assert np.linalg.norm(camp("Havoc")[51, :3, 3] - [0, -2.132, 0.007]) < 0.001
            assert size[51] > 0.999 and size[30] < 0.004 and size[66] < 0.004
        else:
            assert size.max() < 0.004

    if actor == "smoke_notary":

        def margin(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in (
            "Head",
            "Flue",
            "Verdict",
            "Die.1",
            "Die.-1",
            "Lapels.1",
            "Lapels.-1",
            "Hand.1",
            "Hand.-1",
        ):
            assert n in moving, n
        for s in (-1, 1):
            foot = margin(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.089
            else:
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Attack":
            for sign in (-1, 1):
                local = np.linalg.inv(margin(f"Hand.{sign}")) @ margin(f"Die.{sign}")
                assert abs(local[:, :3, 3] - local[0, :3, 3]).max() < 0.0001
                assert abs(local[:, :3, :3] - local[0, :3, :3]).max() > 0.32
            touch = margin("Verdict")[:, 1, 3]
            print("Verdict", touch.argmin(), touch.min())
            assert touch.argmin() == 51 and touch[51] < -1.42
    if actor == "wicket_eater":

        def clerk(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert (
            np.ptp(np.linalg.inv(clerk("Cuff.-1")) @ clerk("Book"), axis=0).max()
            < 0.0001
        )
        if name == "Move":
            l, r = clerk("Foot.-1"), clerk("Foot.1")
            assert np.max(np.minimum(l[:, 2, 3], r[:, 2, 3])) < 0.129
            assert min(np.ptp(foot[:, 0, 3]) for foot in [l, r]) > 0.142
        if name == "Attack":
            for s in [-1, 1]:
                assert np.ptp(clerk(f"Foot.{s}"), axis=0).max() < 0.0001
            ticket = np.linalg.inv(clerk("Head")) @ clerk("Number")
            assert np.ptp(ticket[:, :3, 3], axis=0).max() > 0.171
            tip = (
                clerk("Cuff.1")
                @ np.linalg.inv(np.array(rig.data.bones["Cuff.1"].matrix_local))
                @ np.array([0.431, -0.117, 0.812, 1])
            )
            assert np.allclose(tip[54, :3], [-0.068, -1.581, 1.348], atol=0.001)

    if actor == "admiral_of_the_inland_tide":

        def tide(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Prow",
            "Keel",
            "Port",
            "Starboard",
            "Stern",
            "Cape.-1",
            "Bells.1",
        } | {f"Foam.{s}.{j}" for s in (-1, 1) for j in range(4)} <= moving
        for a, b in (
            ("Root", "Stern"),
            ("Root", "Port"),
            ("Root", "Starboard"),
            ("Chest", "Head"),
        ):
            local = np.linalg.inv(tide(a)) @ tide(b)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            tip = tide("Prow")[:, :3, 3]
            assert (
                tip[:, 1].argmin() == 48
                and abs(tip[48, 0]) < 0.001
                and abs(tip[48, 1] + 2.519) < 0.003
                and abs(tip[48, 2] - 2.042) < 0.003
            )
    if actor == "dusk_toll_collector":

        def dues(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert (
            np.ptp(np.linalg.inv(dues("Hand.1")) @ dues("Handle"), axis=0).max()
            < 0.0001
        )
        for a, b in [("Handle", "Clapper"), ("Head", "Pendulum")]:
            assert np.ptp(np.linalg.inv(dues(a)) @ dues(b), axis=0).max() > 0.111
        assert (
            np.linalg.norm(
                dues("Head")[:, :3, 3] - dues("Clapper")[:, :3, 3], axis=1
            ).min()
            > 0.371
        )
        for s in [-1, 1]:
            if name == "Move":
                assert np.ptp(dues(f"Foot.{s}")[:, 2, 3]) > 0.181
            if name == "Attack":
                assert np.ptp(dues(f"Foot.{s}"), axis=0).max() < 0.0001
        if name == "Attack":
            assert np.linalg.norm(dues("Toll")[47, :3, 3] - [0, -2.118, 1.967]) < 0.001
            glimpse = np.linalg.norm(dues("Memory")[:, :3, 0], axis=1)
            assert glimpse[23] > 0.79 and glimpse[1] < 0.01 and glimpse[51] < 0.01

    if actor == "memory_carillonneur":

        def margin(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in (
            "Head",
            "Oracle",
            "Shade",
            "Tine.1",
            "Tine.-1",
            "Hand.1",
            "Hand.-1",
            *[f"Peal.{i}" for i in range(6)],
            *[f"Tongue.{i}" for i in range(6)],
        ):
            assert n in moving, n
        for s in (-1, 1):
            foot = margin(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.089
            else:
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Attack":
            for i in range(6):
                local = np.linalg.inv(margin("Chest")) @ margin(f"Peal.{i}")
                assert abs(local[:, :3, 3] - local[0, :3, 3]).max() < 0.0001
                assert abs(local[:, :3, :3] - local[0, :3, :3]).max() > 0.36
                k = 11 + 8 * i
                assert abs(local[k, :3, :3] - local[0, :3, :3]).max() > 0.345
            touch = margin("Shade")[:, 1, 3]
            print("Sixth", touch.argmin(), touch.min())
            assert touch.argmin() == 51 and touch[51] < -1.32
    if actor == "verdigris_ringer":

        def ringer_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Bell", "Clapper", "Link.1", "Drop.-1", "Finger.1.3"} <= moving

        def pinned(parent, child):
            local = np.linalg.inv(ringer_track(parent)) @ ringer_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = ringer_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.452) < 0.001
                assert 0.118 < np.ptp(foot[:, 2]) < 0.12
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Chest", "Bell")
        pinned("Bell", "Clapper")
        for s in [-1, 1]:
            pinned(f"Hand.{s}", f"Chain.{s}")
            for i in range(5):
                pinned(f"Hand.{s}", f"Finger.{s}.{i}")
        if name == "Attack":
            assert (
                np.linalg.norm(ringer_track("Flake.0")[50, :3, 3] - [0, -1.531, 1.387])
                < 0.0001
            )

    if actor == "finger_mice":

        def mice_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        pack = []
        for i in range(5):
            key = f"Mouse.{i}" if i else "Head"
            assert {
                key,
                f"Tail.{i}" if i else "Tail",
                *(f"Bone.{i}.{j}" for j in range(1, 5)),
                *(f"Claw.{i}.{j}" for j in range(3)),
            } <= moving
            orbit = mice_track(key)
            hinge = np.linalg.inv(orbit) @ mice_track(f"Bone.{i}.1")
            assert np.ptp(hinge[:, :3, 3], axis=0).max() < 0.0001
            if name == "Move":
                assert np.ptp(orbit[:, 1, 3]) > 0.12
            if name == "Attack":
                pack.append(orbit[49, :3, 3])
                assert orbit[49, 1, 3] < -1.74
        if name == "Attack":
            distances = [
                np.linalg.norm(a - b) for i, a in enumerate(pack) for b in pack[i + 1 :]
            ]
            assert 0.174 < min(distances) and max(distances) < 0.5

    if actor == "cantor_oss":

        def litany(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Maw",
            "Eye",
            "Gaze",
            "Chalice",
            "Fang.1",
            "Fang.-1",
            "Ring",
        } | {f"Urn.{j}" for j in range(11)} | {f"Name.{j}" for j in range(11)} <= moving
        if name == "Attack":
            pulses = []
            for j in range(11):
                track = litany(f"Name.{j}")
                answer = np.linalg.inv(litany(f"Urn.{j}")) @ track
                pulses.append(
                    int(
                        np.where(np.linalg.norm(answer[:37, :3, 3], axis=1) > 0.21)[0][
                            0
                        ]
                    )
                )
                target = [
                    (j - 5) * 0.19,
                    -2.223 + 0.022 * (j - 5) ** 2,
                    1.167 + 0.141 * np.sin(j * 1.671),
                ]
                assert np.linalg.norm(track[48, :3, 3] - target) < 0.001
            assert np.all(np.diff(pulses) > 0)
    if actor == "stone_soprano":

        def sing(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        rel = np.linalg.inv(sing("Pin")) @ sing("Needle")
        assert np.ptp(rel, axis=0).max() < 0.0001
        for s in [-1, 1]:
            hinge = np.linalg.inv(sing("Root")) @ sing(f"Hinge.{s}")
            assert np.ptp(hinge, axis=0).max() > 0.041
        if name == "Attack":
            assert (
                np.linalg.norm(sing("Needle")[45, :3, 3] - [0, -2.26278, 1.35681])
                < 0.001
            )

    if actor == "resonance_beadle":

        def choir_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Halo",
            "Key.0",
            "Crescent.1",
            "Crescent.-1",
            "Bore.2",
        } <= moving
        for i in range(7):
            local = np.linalg.inv(choir_track("Root")) @ choir_track(f"Key.{i}")
            assert np.ptp(local[:, :3, :3], axis=0).max() > 0.131
        for i in range(4):
            bore = np.linalg.inv(choir_track("Halo")) @ choir_track(f"Bore.{i}")
            assert np.ptp(bore[:, 1, 3]) > 0.068
        note = choir_track("Note")
        if name == "Attack":
            assert np.linalg.norm(note[50, :3, 3] - [0, -1.541, 1.182]) < 0.0001
        else:
            assert (
                np.ptp(
                    (np.linalg.inv(choir_track("Head")) @ note)[:, :3, 3], axis=0
                ).max()
                < 0.0001
            )

    if actor == "wall_canticle":

        def masonry(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        upper = masonry("Stone.1")
        lower = masonry("Stone.-1")
        assert np.max(abs(upper[:, :3, 3] - lower[:, :3, 3])) < 0.0001
        if name == "Move":
            assert np.ptp(masonry("Head")[:, 0, 3]) > 0.34
        if name == "Attack":
            for i in range(12):
                lips = np.linalg.norm(
                    (masonry(f"Lip.{i}.1") - masonry(f"Lip.{i}.-1"))[:, :3, 3], axis=1
                )
                assert lips.max() > 0.031
            assert (
                np.ptp((np.linalg.inv(upper) @ lower)[:, :3, :3], axis=0).max() > 0.283
            )
            tip = (
                masonry("Mouth.3")
                @ np.linalg.inv(np.array(rig.data.bones["Mouth.3"].matrix_local))
                @ np.array([0.207, -0.266, 1.899, 1])
            )
            assert np.allclose(tip[61, :3], [-0.367, -1.142, 1.7], atol=0.001)

    if actor == "urn_whisper":
        assert {
            "Head",
            "Lips",
            "Jaw",
            "Lid",
            *(f"Orbit.{j}" for j in range(4)),
        } <= moving

        def urn_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for i, toll in enumerate([13, 22, 31, 49]):
            orbit = urn_track(f"Orbit.{i}") - urn_track("Root")
            assert np.ptp(orbit[:, 1, 3]) > 0.037
            pulse = np.linalg.norm(urn_track(f"Note.{i}")[:, :3, 0], axis=1)
            if name == "Attack":
                assert pulse.argmax() == toll and pulse[toll] > 0.999
            else:
                assert pulse.max() < 0.001

    if actor == "vow_sweeper":

        def margin(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in ("Head", "Broom", "Dust", "Bristle", "Cord", "Hand.1", "Hand.-1"):
            assert n in moving, n
        for s in (-1, 1):
            foot = margin(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.089
            else:
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Attack":
            for sign in (-1, 1):
                local = np.linalg.inv(margin("Broom")) @ margin(f"Hand.{sign}")
                assert abs(local - local[0]).max() < 0.0001
            touch = margin("Dust")[:, 1, 3]
            print("Dust", touch.argmin(), touch.min())
            assert touch.argmin() == 51 and touch[51] < -0.70
    if actor == "glasswood_hart":
        assert {
            "Neck",
            "Crown.1",
            "Crown.-1",
            "Stern.1",
            "Stern.-1",
            *(f"Lance.{s}.{i}" for s in [-1, 1] for i in range(3)),
        } <= moving

        def lance_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for e in (-1, 1):
            for s in (-1, 1):
                foot = lance_track(f"Paw.{e}.{s}")
                if name == "Move":
                    assert (
                        np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.399
                    )
                if name == "Attack":
                    assert abs(foot - foot[0]).max() < 0.0001
        for s in (-1, 1):
            for child, parent in [
                (f"Crown.{s}", "Head"),
                (f"Stern.{s}", "Chest"),
                *((f"Lance.{s}.{j}", f"Crown.{s}") for j in range(3)),
            ]:
                clasp = np.linalg.inv(lance_track(parent)) @ lance_track(child)
                assert np.ptp(clasp[:, :3, 3], axis=0).max() < 0.0001
                if name == "Attack" and child.startswith("Crown"):
                    assert np.ptp(clasp[:, :3, :3], axis=0).max() > 0.245

    if actor == "shard_tick":

        def resin(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Hinges.-1", "Hinges.1", "Sac"} | {
            f"Seed.{j}" for j in range(14)
        } | {f"Plate.{s}.{j}" for s in (-1, 1) for j in range(5)} <= moving
        for i in range(8):
            foot = resin(f"Foot.{i}")[:, :3, 3]
            if name != "Move":
                assert np.ptp(foot, axis=0).max() < 0.0001
            else:
                assert np.ptp(foot[:, 2]) > 0.129
        if name == "Attack":
            for j in range(14):
                shards = resin(f"Burst.{j}")[:, :3, 3]
                theta = j * np.pi / 7
                target = [
                    0.657 * np.sin(theta),
                    -1.893 - 0.168 * np.cos(theta),
                    0.577 + 0.327 * np.sin(theta * 3),
                ]
                assert (
                    shards[:, 1].argmin() == 48
                    and np.linalg.norm(shards[48] - target) < 0.001
                )
    if actor == "kiln_knight_rusk":

        def foundry(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for a, b in [("Hand.-1", "Hammer"), ("Hammer", "Face"), ("Face", "Brand")]:
            assert np.ptp(np.linalg.inv(foundry(a)) @ foundry(b), axis=0).max() < 0.0001
        assert (
            np.ptp(np.linalg.inv(foundry("Chest")) @ foundry("Wheel"), axis=0).max()
            > 0.071
        )
        assert (
            np.linalg.norm(
                foundry("Chain")[:, :3, 3] - foundry("Hammer")[:, :3, 3], axis=1
            ).max()
            < 0.0001
        )
        assert (
            np.linalg.norm(
                foundry("Head")[:, :3, 3] - foundry("Face")[:, :3, 3], axis=1
            ).min()
            > 0.852
        )
        for s in [-1, 1]:
            if name == "Move":
                assert np.ptp(foundry(f"Foot.{s}")[:, 2, 3]) > 0.181
            if name == "Attack":
                assert np.ptp(foundry(f"Foot.{s}"), axis=0).max() < 0.0001
        size = np.linalg.norm(foundry("Burst")[:, :3, 0], axis=1)
        if name == "Attack":
            assert (
                np.linalg.norm(foundry("Burst")[61, :3, 3] - [0, -2.181, 0.054]) < 0.001
            )
            assert (
                np.linalg.norm(foundry("Brand")[61, :3, 3] - [0, -2.181, 0.054]) < 0.001
            )
            assert size[61] > 0.999 and size[57] < 0.004 and size[82] < 0.004
        else:
            assert size.max() < 0.004

    if actor == "quenchless_smith":

        def smith_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Core", "Blue", "Claw.1", "Chain.1", "Mantle.-1"} <= moving

        def pinned(parent, child):
            local = np.linalg.inv(smith_track(parent)) @ smith_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = smith_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.382) < 0.001
                assert 0.111 < np.ptp(foot[:, 2]) < 0.113
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.1", "Blue")
        for i in range(3):
            pinned("Hand.-1", f"Claw.{i}")
        for s in [-1, 1]:
            pinned("Root", f"Chain.{s}")
            pinned(f"Arm.{s}", f"Mantle.{s}")
        if name == "Attack":
            assert smith_track("Blue")[:, 1, 3].argmin() == 50

    if actor == "parish_that_walks":

        def choir(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        feet = [choir(f"Choir.{i}.Foot") for i in range(14)]
        assert (
            np.array([abs(foot[:, 2, 3] - 0.129) < 0.0001 for foot in feet])
            .sum(axis=0)
            .min()
            >= 7
        )
        for child, parent in [
            ("Bell", "Nave"),
            ("Tongue", "Bell"),
            ("Handbell.1", "Forearm.1"),
            ("Handbell.-1", "Forearm.-1"),
        ]:
            pivot = np.linalg.inv(choir(parent)) @ choir(child)
            assert np.ptp(pivot[:, :3, 3], axis=0).max() < 0.0001
        if name == "Move":
            for foot in feet:
                assert np.ptp(foot[:, 1, 3]) > 0.511 and np.ptp(foot[:, 2, 3]) > 0.164
        if name == "Attack":
            for foot in feet:
                assert np.ptp(foot[68:73, :3, 3], axis=0).max() < 0.0001
            lip = (
                choir("Bell")
                @ np.linalg.inv(np.array(rig.data.bones["Bell"].matrix_local))
                @ np.array([0, -0.472, 1.811, 1])
            )
            assert np.allclose(lip[68, :3], [-0.047, -1.915, 1.656], atol=0.001)

    if actor == "sexton_below":

        def margin(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in (
            "Head",
            "Veil",
            "Nimbus",
            "Train.1",
            "Train.-1",
            "Grave",
            "Rake.1",
            "Rake.-1",
            "Hand.1",
            "Hand.-1",
        ):
            assert n in moving, n
        for s in (-1, 1):
            foot = margin(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.089
            else:
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Attack":
            for sign in (-1, 1):
                local = np.linalg.inv(margin("Grave")) @ margin(f"Rake.{sign}")
                assert abs(local[:, :3, 3] - local[0, :3, 3]).max() < 0.0001
                assert abs(local[:, :3, :3] - local[0, :3, :3]).max() > 0.32
            touch = margin("Grave")[:, 1, 3]
            print("Grave", touch.argmin(), touch.min())
            assert touch.argmin() == 51 and touch[51] < -1.46
    if actor == "vestry_drifter":

        def margin(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in (
            "Head",
            "Jaw",
            "Nimbus",
            "Train.1",
            "Train.-1",
            "Wake",
            "Surge.1",
            "Surge.-1",
            "Hand.1",
            "Hand.-1",
        ):
            assert n in moving, n
        for s in (-1, 1):
            foot = margin(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.089
            else:
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Attack":
            for sign in (-1, 1):
                local = np.linalg.inv(margin("Wake")) @ margin(f"Surge.{sign}")
                assert abs(local[:, :3, 3] - local[0, :3, 3]).max() < 0.0001
                assert abs(local[:, :3, :3] - local[0, :3, :3]).max() > 0.32
            touch = margin("Wake")[:, 1, 3]
            print("Wake", touch.argmin(), touch.min())
            assert touch.argmin() == 51 and touch[51] < -1.37
    if actor == "mirebound":

        def mire(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Halo", "Wreath", "Rib.1", "Rib.-1", "Hood.-1", "Vow"} | {
            f"Veil.{s}.{j}.{i}" for s in (-1, 1) for j in range(6) for i in range(2)
        } <= moving
        for s in (-1, 1):
            foot = mire(f"Foot.{s}")[:, :3, 3]
            if name != "Move":
                assert np.ptp(foot, axis=0).max() < 0.0001
            else:
                assert np.ptp(foot[:, 2]) > 0.18
        for a, b in (
            ("Hand.1", "Wreath"),
            ("Head", "Halo"),
            ("Chest", "Rib.1"),
            ("Chest", "Rib.-1"),
        ):
            local = np.linalg.inv(mire(a)) @ mire(b)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            vow = mire("Vow")[:, :3, 3]
            assert (
                vow[:, 1].argmin() == 48
                and np.linalg.norm(vow[48] - [0, -2.327, 1.613]) < 0.001
            )
            for j in range(3):
                ripple = mire(f"Ripple.{j}")[48, :3, 3]
                assert (
                    np.linalg.norm(ripple - [0, -2.327 - 0.042 * (1 - j), 1.613])
                    < 0.001
                )
    if actor == "cairn_hound":
        assert {
            "Jaw",
            "Neck",
            "Tail",
            "Ear.1",
            "Ear.-1",
            "Shoulder.1",
            "Shoulder.-1",
            *(f"Tail.{i}" for i in range(1, 5)),
        } <= moving

        def ridge_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for e in (-1, 1):
            for s in (-1, 1):
                foot = ridge_track(f"Paw.{e}.{s}")
                if name == "Move":
                    assert (
                        np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.399
                    )
                if name == "Attack":
                    assert abs(foot - foot[0]).max() < 0.0001
        for child, parent in [
            ("Jaw", "Head"),
            ("Shoulder.1", "Chest"),
            ("Shoulder.-1", "Chest"),
        ]:
            clasp = np.linalg.inv(ridge_track(parent)) @ ridge_track(child)
            assert np.ptp(clasp[:, :3, 3], axis=0).max() < 0.0001
            if name == "Attack" and child == "Jaw":
                assert np.ptp(clasp[:, :3, :3], axis=0).max() > 0.46

    if actor == "tagless_stalker":

        def plume(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for a, b in [("Root", "Wake"), ("Wake", "Billow"), ("Billow", "Tip")]:
            rel = np.linalg.inv(plume(a)) @ plume(b)
            assert np.ptp(rel[:, :3, 3], axis=0).max() < 0.0001
        for s in [-1, 1]:
            if name == "Move":
                assert np.ptp(plume(f"Foot.{s}")[:, 2, 3]) > 0.138
            if name == "Attack":
                assert np.ptp(plume(f"Foot.{s}"), axis=0).max() < 0.0001
        if name == "Attack":
            assert (
                np.linalg.norm(plume("Tip")[46, :3, 3] - [0.00388, -1.81978, 0.92496])
                < 0.001
            )

    if actor == "cinder_mourner":

        def mourner_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Veil",
            "Tag",
            "Farewell.1",
            "Farewell.-1",
            "Ruffle.1",
            "Train",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(mourner_track(parent)) @ mourner_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = mourner_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.292) < 0.001
                assert 0.07 < np.ptp(foot[:, 2]) < 0.072
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Chest", "Tag")
        pinned("Head", "Veil")
        for s in [-1, 1]:
            if name == "Attack":
                voice = mourner_track(f"Farewell.{s}")[50 if s < 0 else 54, :3, 3]
                assert (
                    np.linalg.norm(voice - [s * 0.128, -1.516, 1.296 + 0.087 * s])
                    < 0.0001
                )
            else:
                pinned("Tag", f"Farewell.{s}")

    if actor == "ledger_crawler":

        def entry(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        steps = [entry(f"Cuff.{i}.Foot") for i in range(8)]
        assert (
            np.array([abs(foot[:, 2, 3] - 0.128) < 0.0001 for foot in steps])
            .sum(axis=0)
            .min()
            >= 4
        )
        hinge = np.linalg.inv(entry("Ledger")) @ entry("Head")
        assert np.ptp(hinge[:, :3, 3], axis=0).max() < 0.0001
        if name == "Move":
            for foot in steps:
                assert np.ptp(foot[:, 1, 3]) > 0.377 and np.ptp(foot[:, 2, 3]) > 0.156
        if name == "Attack":
            for foot in steps:
                assert np.ptp(foot[43:52, :3, 3], axis=0).max() < 0.0001
            pages = np.linalg.inv(entry("Ledger")) @ entry("Index")
            assert np.ptp(pages[:, :3, 3], axis=0).max() > 0.18
            tip = (
                entry("Head")
                @ np.linalg.inv(np.array(rig.data.bones["Head"].matrix_local))
                @ np.array([0, -0.734, 1.38, 1])
            )
            assert np.allclose(tip[43, :3], [-0.187, -1.506, 1.058], atol=0.001)

    if actor == "orris_pale":

        def margin(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in ("Head", "Apron", "Vial", "Dish", "Ash", "Hand.1", "Hand.-1"):
            assert n in moving, n
        for s in (-1, 1):
            foot = margin(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.089
            else:
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Attack":
            touch = margin("Vial")[:, 1, 3]
            print("Measure", touch.argmin(), touch.min())
            assert touch.argmin() == 50 and touch[50] < -0.70
    if actor == "garran_low":

        def chart(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Compass",
            "Lid",
            "Needle",
            "Tube",
            "Pack",
            "Rope",
            "Ends",
            "Lock.1",
            "Lapels.-1",
        } <= moving
        for s in (-1, 1):
            foot = chart(f"Foot.{s}")[:, :3, 3]
            if name != "Move":
                assert np.ptp(foot, axis=0).max() < 0.0001
            else:
                assert np.ptp(foot[:, 2]) > 0.11
        for a, b in (
            ("Hand.1", "Compass"),
            ("Compass", "Lid"),
            ("Compass", "Needle"),
            ("Hand.-1", "Rope"),
        ):
            local = np.linalg.inv(chart(a)) @ chart(b)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            echo = chart("Beam")[:, :3, 3]
            assert (
                echo[:, 1].argmin() == 48
                and np.linalg.norm(echo[48] - [0, -2.294, 1.481]) < 0.001
            )
            for j in range(8):
                fragment = chart(f"Point.{j}")[:, :3, 3]
                assert np.linalg.norm(fragment[48] - echo[48]) > 0.23
    if actor == "ilse_crow":

        def post(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for a, b in [("Hand.-1", "Parcel"), ("Hand.1", "Satchel"), ("Satchel", "Seal")]:
            assert np.ptp(np.linalg.inv(post(a)) @ post(b), axis=0).max() < 0.0001
        assert (
            np.linalg.norm(
                post("Parcel")[:, :3, 3] - post("Satchel")[:, :3, 3], axis=1
            ).min()
            > 0.487
        )
        for s in [-1, 1]:
            if name == "Move":
                assert np.ptp(post(f"Foot.{s}")[:, 2, 3]) > 0.124
            if name == "Attack":
                assert np.ptp(post(f"Foot.{s}"), axis=0).max() < 0.0001
        size = np.linalg.norm(post("Crow")[:, :3, 0], axis=1)
        if name == "Attack":
            assert np.linalg.norm(post("Crow")[44, :3, 3] - [0, -2.232, 1.042]) < 0.001
            assert (
                np.linalg.norm(post("Crow")[30, :3, 3] - post("Seal")[30, :3, 3])
                < 0.001
            )
            assert size[44] > 0.999 and size[28] < 0.004 and size[65] < 0.004
        else:
            assert size.max() < 0.004

    if actor == "elo_veer":

        def veer_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Pinch.1",
            "Pinch.-1",
            "Plumb",
            "Drop",
            "Lantern",
            "Case",
            "Train",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(veer_track(parent)) @ veer_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = veer_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.364) < 0.001
                assert 0.088 < np.ptp(foot[:, 2]) < 0.09
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        for a, b in [
            ("Root", "Keys"),
            ("Root", "Lantern"),
            ("Chest", "Case"),
            ("Pinch.-1", "Plumb"),
            ("Plumb", "Drop"),
        ]:
            pinned(a, b)
        for s in [-1, 1]:
            pinned(f"Hand.{s}", f"Pinch.{s}")
            assert np.ptp(veer_track(f"Pinch.{s}")[:, :3, :3], axis=0).max() < 0.0001
        if name == "Attack":
            assert veer_track("Drop")[:, 1, 3].argmin() == 50

    if actor == "rin_waymark":
        assert {
            "Lamp",
            "Rack",
            "Lock.1",
            "Lock.-1",
            "Hemfold.1",
            "Hemfold.-1",
        } <= moving

        def marker_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            wrist = np.linalg.inv(marker_track(f"Forearm.{s}")) @ marker_track(
                f"Hand.{s}"
            )
            assert np.ptp(wrist[:, :3, 3], axis=0).max() < 0.0001
            foot = marker_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.124 and np.ptp(foot[:, 1, 3]) > 0.411
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            grip = np.linalg.inv(marker_track(f"Hand.{s}")) @ marker_track(
                f"Marker.{s}"
            )
            assert np.ptp(grip, axis=0).max() < 0.0001
        if name == "Attack":
            assert np.ptp(marker_track("Marker.-1")[:, :3, :3], axis=0).max() > 0.9
            assert marker_track("Marker.-1")[49, 1, 3] < -0.672

    if actor == "brin_oss_return_water_carrier":

        def margin(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in (
            "Head",
            "Crook",
            "Fringe",
            "Drop.1",
            "Drop.-1",
            "Flask.0",
            "Flask.1",
            "Flask.2",
            "Hand.1",
            "Hand.-1",
        ):
            assert n in moving, n
        for s in (-1, 1):
            foot = margin(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.089
            else:
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Attack":
            for sign in (-1, 1):
                local = np.linalg.inv(margin("Crook")) @ margin(f"Drop.{sign}")
                assert abs(local[:, :3, 3] - local[0, :3, 3]).max() < 0.0001
                assert abs(local[:, :3, :3] - local[0, :3, :3]).max() > 0.46
            touch = margin("Crook")[:, 1, 3]
            print("Estuary", touch.argmin(), touch.min())
            assert touch.argmin() == 52 and touch[52] < -0.865
    if actor == "mora_quay_dry_berth_steward":

        def steward(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Crook",
            "Bell",
            "Bead",
            "Token",
            "Book",
            "Coil",
            "Curl.1",
            "Fingers",
        } | {f"Berth.{j}" for j in range(4)} <= moving
        for s in (-1, 1):
            foot = steward(f"Foot.{s}")[:, :3, 3]
            if name != "Move":
                assert np.ptp(foot, axis=0).max() < 0.0001
            else:
                assert np.ptp(foot[:, 2]) > 0.13
        for a, b in (("Hand.-1", "Crook"), ("Crook", "Bell"), ("Bell", "Bead")):
            local = np.linalg.inv(steward(a)) @ steward(b)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            staff = steward("Crook")
            contact = staff[:, :3, 3] - 0.984 * staff[:, :3, 1]
            assert (
                contact[:, 1].argmin() == 48
                and np.linalg.norm(contact[48] - [0, -1.706, 1.14]) < 0.003
            )
    if actor == "iress_pike_thaw_witness":

        def thaw(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for a, b in [("Bell", "Clapper"), ("Pack", "Bell"), ("Head", "Veil")]:
            rel = np.linalg.inv(thaw(a)) @ thaw(b)
            assert np.ptp(rel[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(rel, axis=0).max() > 0.041
        for s in [-1, 1]:
            if name == "Move":
                assert np.ptp(thaw(f"Foot.{s}")[:, 2, 3]) > 0.138
            if name == "Attack":
                assert np.ptp(thaw(f"Foot.{s}"), axis=0).max() < 0.0001
        size = np.linalg.norm(thaw("Flower")[:, :3, 0], axis=1)
        if name == "Attack":
            assert (
                np.linalg.norm(thaw("Flower")[49, :3, 3] - [0, -2.213, 0.061]) < 0.001
            )
            assert size[49] > 0.999 and size[32] < 0.004 and size[69] < 0.004
        else:
            assert size.max() < 0.004

    if actor == "pel_reed_safe_cell_keeper":

        def reed_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Hood", "Tassel.1", "Cell.0", "Purse", "Epaulet.1", "Train"} <= moving

        def pinned(parent, child):
            local = np.linalg.inv(reed_track(parent)) @ reed_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = reed_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.402) < 0.001
                assert 0.083 < np.ptp(foot[:, 2]) < 0.085
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Root", "Hood")
        for i in range(4):
            pinned("Root", f"Cell.{i}")
        for s in [-1, 1]:
            pinned("Hood", f"Tassel.{s}")
        if name == "Attack":
            assert reed_track("Hand.-1")[:, 1, 3].argmin() == 50

    if actor == "orra_dell_night_invitations":
        assert {
            "Rolls",
            "Token",
            "Bowls",
            "Lock.1",
            "Lock.-1",
            "Grip.1",
            "Grip.-1",
            "Thumb.1",
            "Thumb.-1",
        } <= moving

        def bowl_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            wrist = np.linalg.inv(bowl_track(f"Forearm.{s}")) @ bowl_track(f"Hand.{s}")
            assert np.ptp(wrist[:, :3, 3], axis=0).max() < 0.0001
            foot = bowl_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.124 and np.ptp(foot[:, 1, 3]) > 0.411
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
        for tag in ["Token", "Rolls", "Bowls"]:
            u = np.linalg.inv(bowl_track("Root")) @ bowl_track(tag)
            assert np.ptp(u[:, :3, 3], axis=0).max() < 0.0001
            if name == "Attack":
                assert np.ptp(u[:, :3, :3], axis=0).max() > 0.113
        for i in range(4):
            pulse = np.linalg.norm(bowl_track(f"Hearth.{i}")[:, :3, 0], axis=1)
            if name == "Attack":
                assert pulse.argmax() == 22 + 9 * i and pulse.max() > 0.999
            else:
                assert pulse.max() < 0.001

    if actor == "senn_avir_residue_orderly":

        def margin(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in (
            "Head",
            "Apron",
            "Vial",
            "Digits.-1",
            "Digits.1",
            "Hand.1",
            "Hand.-1",
        ):
            assert n in moving, n
        for s in (-1, 1):
            foot = margin(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.089
            else:
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Attack":
            for sign in (-1, 1):
                local = np.linalg.inv(margin(f"Hand.{sign}")) @ margin(f"Digits.{sign}")
                assert abs(local[:, :3, 3] - local[0, :3, 3]).max() < 0.0001
                assert abs(local[:, :3, :3] - local[0, :3, :3]).max() > 0.46
            touch = margin("Hand.-1")[:, 1, 3]
            print("Vial", touch.argmin(), touch.min())
            assert touch.argmin() == 51 and touch[51] < -0.636
    if actor == "vara_oss_stiller_last_returns":

        def still(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for a, b in [("Hand.-1", "Cup"), ("Cup", "Rim"), ("Still", "Tap")]:
            assert np.ptp(np.linalg.inv(still(a)) @ still(b), axis=0).max() < 0.0001
        assert (
            np.ptp(np.linalg.inv(still("Coil")) @ still("Tassel"), axis=0).max() > 0.069
        )
        for s in [-1, 1]:
            if name == "Move":
                assert np.ptp(still(f"Foot.{s}")[:, 2, 3]) > 0.138
            if name == "Attack":
                assert np.ptp(still(f"Foot.{s}"), axis=0).max() < 0.0001
        size = np.linalg.norm(still("Salt")[:, :3, 0], axis=1)
        if name == "Attack":
            assert np.linalg.norm(still("Salt")[53, :3, 3] - [0, -2.312, 0.034]) < 0.001
            assert (
                np.linalg.norm(still("Salt")[35, :3, 3] - still("Rim")[35, :3, 3])
                < 0.001
            )
            assert size[53] > 0.999 and size[32] < 0.004 and size[67] < 0.004
        else:
            assert size.max() < 0.004

    if actor == "vela_shale_surveyor_owns_no_ground":
        assert {
            "Case.1",
            "Case.-1",
            "Lock.1",
            "Lock.-1",
            "Thumb.1",
            "Thumb.-1",
            "Seed.1",
            "Seed.-1",
            *(f"Plait.{i}" for i in range(5)),
            *(f"Plumb.{i}" for i in range(7)),
        } <= moving

        def boundary_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            wrist = np.linalg.inv(boundary_track(f"Forearm.{s}")) @ boundary_track(
                f"Hand.{s}"
            )
            assert np.ptp(wrist[:, :3, 3], axis=0).max() < 0.0001
            foot = boundary_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.124 and np.ptp(foot[:, 1, 3]) > 0.411
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
        for tag in ["Case.1", "Case.-1", *(f"Plumb.{i}" for i in range(7))]:
            u = np.linalg.inv(boundary_track("Root")) @ boundary_track(tag)
            assert np.ptp(u[:, :3, 3], axis=0).max() < 0.0001
            if name == "Attack":
                assert np.ptp(u[:, :3, :3], axis=0).max() > 0.113
        for i in range(4):
            pulse = np.linalg.norm(boundary_track(f"Stake.{i}")[:, :3, 0], axis=1)
            if name == "Attack":
                assert pulse.argmax() == 22 + 9 * i and pulse.max() > 0.999
            else:
                assert pulse.max() < 0.001

    if actor == "nerin_quay_diver_missing_toll":

        def tide(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Bell",
            "Case",
            "Net.-1",
            "Net.1",
            "Stream",
            "Wet hair.1",
            "Grip.-1",
        } | {f"Slate.{j}" for j in range(7)} <= moving
        for s in (-1, 1):
            foot = tide(f"Foot.{s}")[:, :3, 3]
            if name != "Move":
                assert np.ptp(foot, axis=0).max() < 0.0001
            else:
                assert np.ptp(foot[:, 2]) > 0.11
        for a, b in (
            ("Chest", "Bell"),
            ("Arm.1", "Net.1"),
            ("Arm.-1", "Net.-1"),
            ("Case", "Stream"),
        ):
            local = np.linalg.inv(tide(a)) @ tide(b)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            echo = tide("Echo")[:, :3, 3]
            assert (
                echo[:, 1].argmin() == 48
                and np.linalg.norm(echo[48] - [0, -2.179, 1.367]) < 0.001
            )
            for j in range(9):
                fragment = tide(f"Foam.{j}")[:, :3, 3]
                assert np.linalg.norm(fragment[48] - echo[48]) > 0.24
    if actor == "pera_knell_architect_word_before":

        def knell_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Vessel",
            "Handle.1",
            "Handle.-1",
            "Veil.1",
            "Purse",
            "Bell",
            "Ruffle.1",
            "Train",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(knell_track(parent)) @ knell_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = knell_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.338) < 0.001
                assert 0.082 < np.ptp(foot[:, 2]) < 0.084
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        for parent, child in [
            ("Hand.1", "Vessel"),
            ("Vessel", "Handle.1"),
            ("Vessel", "Handle.-1"),
            ("Root", "Purse"),
            ("Root", "Bell"),
            ("Head", "Veil.1"),
        ]:
            pinned(parent, child)
        if name == "Attack":
            for i in range(3):
                wave = knell_track(f"Voice.{i}")[50 + 3 * i, :3, 3]
                assert (
                    np.linalg.norm(
                        wave - [0.038 * i, -1.589 + 0.064 * i, 1.421 + 0.094 * i]
                    )
                    < 0.0001
                )
        for i in range(4):
            pinned("Root", f"Stone.{i}")

    if actor == "mera_wold_keeper_borrowed_sight":

        def broker(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        pivot = np.linalg.inv(broker("Root")) @ broker("Lens")
        assert np.ptp(pivot[:, :3, 3], axis=0).max() < 0.0001
        if name == "Move":
            left, right = [broker(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.112
            assert min(np.ptp(foot[:, 1, 3]) for foot in [left, right]) > 0.398
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(broker(f"Foot.{s}"), axis=0).max() < 0.0001
            fan = np.linalg.inv(broker("Screen")) @ broker("Reed.3")
            assert np.ptp(fan[:, :3, :3], axis=0).max() > 0.287
            assert (
                np.max(
                    np.abs(
                        broker("Borrower")[8:, :3, :3] - broker("Chest")[:-8, :3, :3]
                    )
                )
                < 0.0002
            )
            tip = (
                broker("Lens")
                @ np.linalg.inv(np.array(rig.data.bones["Lens"].matrix_local))
                @ np.array([0.207, -0.429, 0.919, 1])
            )
            assert np.allclose(tip[61, :3], [0.182, -1.118, 1.44], atol=0.001)

    if actor == "sorel_vane_pilot_dry_anchors":

        def margin(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in (
            "Head",
            "Roll",
            "Chart",
            "Pennant",
            "Chain.0",
            "Chain.1",
            "Hand.1",
            "Hand.-1",
        ):
            assert n in moving, n
        for s in (-1, 1):
            foot = margin(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.089
            else:
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Attack":
            local = np.linalg.inv(margin("Roll")) @ margin("Chart")
            assert abs(local[:, :3, 3] - local[0, :3, 3]).max() < 0.0001
            assert abs(local[:, :3, :3] - local[0, :3, :3]).max() > 0.29
            touch = margin("Hand.-1")[:, 1, 3]
            print("Sounding", touch.argmin(), touch.min())
            assert touch.argmin() == 50 and touch[50] < -0.64
    if actor == "drom_hesh_boundary_host":

        def station(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        rel = np.linalg.inv(station("Pack")) @ station("Roll")
        assert np.ptp(rel, axis=0).max() < 0.0001
        assert (
            np.linalg.norm(
                station("Head")[:, :3, 3] - station("Roll")[:, :3, 3], axis=1
            ).min()
            > 0.316
        )
        for s in [-1, 1]:
            assert (
                np.ptp(
                    np.linalg.inv(station("Pack")) @ station(f"Cup.{s}"), axis=0
                ).max()
                > 0.036
            )
            if name == "Move":
                assert np.ptp(station(f"Foot.{s}")[:, 2, 3]) > 0.151
            if name == "Attack":
                assert np.ptp(station(f"Foot.{s}"), axis=0).max() < 0.0001
        for i, (x, y) in enumerate(
            [(-0.29, -1.872), (0.29, -1.872), (0.29, -2.291), (-0.29, -2.291)]
        ):
            point = station(f"Point.{i}")
            size = np.linalg.norm(point[:, :3, 0], axis=1)
            if name == "Attack":
                f = 39 + 8 * i
                assert np.linalg.norm(point[f, :3, 3] - [x, y, 0.03]) < 0.001
                assert size[f] > 0.999 and size[f - 5] < 0.004 and size[f + 10] < 0.004
            else:
                assert size.max() < 0.004

    if actor == "leto_fain_custodian_unclaimed_symptoms":
        assert {
            "Bag",
            "Censer",
            "Binding",
            "Vial",
            "Cloth",
            "Thumb.1",
            "Thumb.-1",
            "Palm.1",
            "Palm.-1",
            "Locks.1",
            "Locks.-1",
            "Hood.1",
            "Hood.-1",
        } <= moving

        def seal_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            wrist = np.linalg.inv(seal_track(f"Forearm.{s}")) @ seal_track(f"Hand.{s}")
            assert np.ptp(wrist[:, :3, 3], axis=0).max() < 0.0001
            foot = seal_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.117 and np.ptp(foot[:, 1, 3]) > 0.405
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
        for n in ("Bag", "Censer", "Binding", "Vial", "Cloth"):
            case = np.linalg.inv(seal_track("Root")) @ seal_track(n)
            assert np.ptp(case[:, :3, 3], axis=0).max() < 0.0001
        for i in range(6):
            pulse = np.linalg.norm(seal_track(f"Seal.{i}")[:, :3, 0], axis=1)
            if name == "Attack":
                assert (
                    pulse[29 + 4 * i] > 0.999
                    and pulse[19 + 4 * i] < 0.001
                    and pulse[49] > 0.999
                )
            else:
                assert pulse.max() < 0.001

    if actor == "latch_vey_counterfactual_lamplighter":

        def lamps(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Lantern.-1",
            "Tally",
            "Red sash",
            "Refuge",
            "Atlas",
            "Post",
            "Chime",
        } | {f"Key.{j}" for j in range(7)} <= moving
        for s in (-1, 1):
            foot = lamps(f"Foot.{s}")[:, :3, 3]
            if name != "Move":
                assert np.ptp(foot, axis=0).max() < 0.0001
            else:
                assert np.ptp(foot[:, 2]) > 0.10
        for a, b in (
            ("Hand.-1", "Lantern.-1"),
            ("Chest", "Atlas"),
            ("Atlas", "Post"),
            ("Post", "Chime"),
        ):
            local = np.linalg.inv(lamps(a)) @ lamps(b)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            lamp = lamps("Refuge")[:, :3, 3]
            assert (
                lamp[:, 1].argmin() == 46
                and np.linalg.norm(lamp[46] - [0, -2.119, 1.116]) < 0.001
            )
    if actor == "elian_brine_mirror_husband":

        def brine_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Staff",
            "Tie.1",
            "Wreath",
            "Plait",
            "Purse",
            "Thurible",
            "Ruffle.1",
            "Train",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(brine_track(parent)) @ brine_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = brine_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.416) < 0.001
                assert 0.085 < np.ptp(foot[:, 2]) < 0.087
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        for parent, child in [
            ("Hand.1", "Staff"),
            ("Wreath", "Tie.1"),
            ("Staff", "Wreath"),
            ("Root", "Purse"),
            ("Root", "Thurible"),
            ("Head", "Plait"),
        ]:
            pinned(parent, child)
        if name == "Attack":
            case = brine_track("Staff")
            assert case[:, 1, 3].argmin() == 50
            for s in [-1, 1]:
                local = np.linalg.inv(brine_track("Wreath")) @ brine_track(f"Tie.{s}")
                assert np.ptp(local[:, :3, :3], axis=0).max() > 0.201
                pinned("Staff", f"Bow.{s}")
                pinned("Wreath", f"Tie.{s}")

    if actor == "ader_coil_deaf_bellwright":

        def smith(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        pivot = np.linalg.inv(smith("Hand.1")) @ smith("Mallet")
        assert np.ptp(pivot, axis=0).max() < 0.0001
        if name == "Move":
            left, right = [smith(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.112
            assert min(np.ptp(foot[:, 1, 3]) for foot in [left, right]) > 0.398
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(smith(f"Foot.{s}"), axis=0).max() < 0.0001
            tip = (
                smith("Mallet")
                @ np.linalg.inv(np.array(rig.data.bones["Mallet"].matrix_local))
                @ np.array([0.492, -0.635, 1, 1])
            )
            assert np.allclose(tip[55, :3], [-0.192, -1.535, 1.068], atol=0.001)
        if name == "Victory":
            for i in range(4):
                sign = np.linalg.inv(smith("Hand.-1")) @ smith(f"Sign.{i}")
                assert np.ptp(sign, axis=0).max() > 0.72

    if actor == "mercy_heron":

        def crane(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in ("Head", "Jaw", "Rain", "Neck", "Tail", "Wing.1", "Wing.-1"):
            assert n in moving, n
            local = np.linalg.inv(crane(rig.data.bones[n].parent.name)) @ crane(n)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
        foot = crane("Leg.1.Foot")
        if name == "Move":
            assert np.ptp(foot[:, 2, 3]) > 0.145
            assert np.ptp(crane("Leg.-1.Foot")[:, 2, 3]) > 0.145
        else:
            assert abs(foot - foot[0]).max() < 0.0001
        if name == "Attack":
            point = crane("Jaw")[:, 1, 3]
            print("Basin", point.argmin(), point.min())
            assert point.argmin() == 48 and point[48] < -1.24
    if actor == "cradle_spider":

        def cr(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            rel = np.linalg.inv(cr("Loom")) @ cr(f"Hand.0.{s}")
            assert np.ptp(rel, axis=0).max() < 0.0001
            assert np.ptp(cr(f"Claw.{s}"), axis=0).max() > 0.031
            for i in [1, 2, 3]:
                foot = cr(f"Foot.{i}.{s}")
                if name == "Move":
                    assert np.ptp(foot[:, 2, 3]) > 0.183
                else:
                    assert np.ptp(foot, axis=0).max() < 0.0001
        if name == "Attack":
            assert np.linalg.norm(cr("Loom")[51, :2, 3] - [0.01266, -2.46007]) < 0.001

    if actor == "chalice_adder":
        assert {
            "Head",
            "Jaw",
            "Tongue",
            "Tine",
            "Cup",
            "Dew",
            "Fan.-1",
            "Fan.1",
            "Rain.-1",
            "Rain.1",
            "Tail",
            *(f"Lift.{j}" for j in range(5)),
            *(f"Coil.{j}" for j in range(1, 14)),
        } <= moving

        def chalice_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in ["Tail", *(f"Coil.{j}" for j in range(1, 14))]:
            u = chalice_track(n)
            assert np.ptp(u[:, 2, 3]) < 0.0001
        for child, parent in [
            ("Cup", "Lift.4"),
            ("Jaw", "Head"),
            ("Fan.1", "Cup"),
            ("Fan.-1", "Cup"),
        ]:
            h = np.linalg.inv(chalice_track(parent)) @ chalice_track(child)
            assert np.ptp(h[:, :3, 3], axis=0).max() < 0.0001
        if name == "Move":
            assert np.ptp(chalice_track("Tail")[:, 1, 3]) > 0.167
        if name == "Attack":
            assert chalice_track("Head")[49, 1, 3] < -1.05
            assert np.ptp(chalice_track("Head")[:, 1, 3]) > 1.01

    if actor == "basin_skate":

        def skate_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Wing.1", "Wing.-1", "Jaw", "Tail", "Head", "Wake.7"} <= moving
        for s in [-1, 1]:
            wing = skate_track(f"Wing.{s}")
            tip = skate_track(f"Tip.{s}")
            local = np.linalg.inv(wing) @ tip
            assert np.ptp(local[:, :3, :3], axis=0).max() > 0.15
            assert f"Lid.{s}" in moving
        assert (
            np.ptp(
                (np.linalg.inv(skate_track("Tail")) @ skate_track("Wake.7"))[:, :3, 3],
                axis=0,
            ).max()
            > 0.083
        )
        drop = skate_track("Spill")
        if name == "Attack":
            assert np.linalg.norm(drop[50, :3, 3] - [0, -1.607, 0.663]) < 0.0001
        else:
            assert (
                np.ptp(
                    (np.linalg.inv(skate_track("Head")) @ drop)[:, :3, 3], axis=0
                ).max()
                < 0.0001
            )

    if actor == "linen_moth":

        def moth(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        steps = [
            moth(f"{end}.{s}.Foot")
            for s in (-1, 1)
            for end in ("Fore", "Middle", "Hind")
        ]
        assert (
            np.array([abs(foot[:, 2, 3] - 0.074) < 0.0001 for foot in steps])
            .sum(axis=0)
            .min()
            >= 3
        )
        pivot = np.linalg.inv(moth("Chest")) @ moth("Censer")
        assert np.ptp(pivot[:, :3, 3], axis=0).max() < 0.0001
        if name == "Move":
            for foot in steps:
                assert np.ptp(foot[:, 1, 3]) > 0.416 and np.ptp(foot[:, 2, 3]) > 0.142
        if name == "Attack":
            for foot in steps:
                assert np.ptp(foot[46:57, :3, 3], axis=0).max() < 0.0001
            for s in (-1, 1):
                mantle = np.linalg.inv(moth("Chest")) @ moth(f"Wing.{s}")
                assert np.ptp(mantle, axis=0).max() > 1.06
            tip = (
                moth("Censer")
                @ np.linalg.inv(np.array(rig.data.bones["Censer"].matrix_local))
                @ np.array([0, -0.523, 0.495, 1])
            )
            assert np.allclose(tip[47, :3], [0.147, -1.595, 1.062], atol=0.001)

    if actor == "mayor_sile_rusk_chimney_elected":

        def margin(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in (
            "Head",
            "Seal",
            "Latch",
            *[f"Vote.{i}" for i in range(5)],
            "Hand.1",
            "Hand.-1",
        ):
            assert n in moving, n
        for s in (-1, 1):
            foot = margin(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.089
            else:
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Attack":
            local = np.linalg.inv(margin("Seal")) @ margin("Latch")
            assert abs(local[:, :3, 3] - local[0, :3, 3]).max() < 0.0001
            assert abs(local[:, :3, :3] - local[0, :3, :3]).max() > 0.29
            touch = margin("Hand.1")[:, 1, 3]
            print("Stamp", touch.argmin(), touch.min())
            assert touch.argmin() == 51 and touch[51] < -0.78
    if actor == "moth_winn_surname_ferryman":

        def ferry(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        grip = np.linalg.inv(ferry("Hand.1")) @ ferry("Pole")
        assert np.ptp(grip, axis=0).max() < 0.0001
        end = np.linalg.inv(ferry("Pole")) @ ferry("Ferrule")
        assert np.ptp(end, axis=0).max() < 0.0001
        tip = ferry("Ferrule")[:, :3, 3]
        assert np.min(tip[:, 2]) >= 0.0309
        pole = ferry("Pole")[:, :3, 3]
        head = ferry("Head")[:, :3, 3]
        v = tip - pole
        d = np.linalg.norm(np.cross(head - pole, v), axis=1) / np.linalg.norm(v, axis=1)
        assert d.min() > 0.499
        for s in [-1, 1]:
            if name == "Move":
                assert np.ptp(ferry(f"Foot.{s}")[:, 2, 3]) > 0.122
            if name == "Attack":
                assert np.ptp(ferry(f"Foot.{s}"), axis=0).max() < 0.0001
        if name == "Attack":
            assert np.linalg.norm(tip[44] - [-0.00308, -2.27058, 0.71563]) < 0.001

    if actor == "dara_kest_heat_mourner":
        assert {
            "Survey.1",
            "Survey.-1",
            "Lock.1",
            "Lock.-1",
            "Thumb.1",
            "Thumb.-1",
            "Chalk.1",
            "Chalk.-1",
            *(f"Plait.{i}" for i in range(5)),
            *(f"Vane.{i}" for i in range(7)),
        } <= moving

        def pine_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            wrist = np.linalg.inv(pine_track(f"Forearm.{s}")) @ pine_track(f"Hand.{s}")
            assert np.ptp(wrist[:, :3, 3], axis=0).max() < 0.0001
            foot = pine_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.124 and np.ptp(foot[:, 1, 3]) > 0.411
            if name == "Attack":
                if s < 0:
                    assert abs(foot - foot[0]).max() < 0.0001
                else:
                    assert min(foot[26:55, 2, 3]) > 0.28
        for i in range(7):
            u = np.linalg.inv(pine_track("Chest")) @ pine_track(f"Vane.{i}")
            assert np.ptp(u[:, :3, 3], axis=0).max() < 0.0001
            if name == "Attack":
                assert np.ptp(u[:, :3, :3], axis=0).max() > 0.19
        for i in range(6):
            pulse = np.linalg.norm(pine_track(f"Pine.{i}")[:, :3, 0], axis=1)
            if name == "Attack":
                assert pulse.argmax() == 24 + 5 * i and pulse.max() > 0.999
            else:
                assert pulse.max() < 0.001

    if actor == "iro_pennant_without_wind":

        def envoy_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Staff", "Lappet", "Satchel", "Scroll", "Crest", "Fingers"} | {
            f"Bell.{j}" for j in range(13)
        } | {f"Silk.{j}" for j in range(6)} <= moving
        for s in (-1, 1):
            foot = envoy_track(f"Foot.{s}")[:, :3, 3]
            if name != "Move":
                assert np.ptp(foot, axis=0).max() < 0.0001
            else:
                assert np.ptp(foot[:, 2]) > 0.15
        staff = envoy_track("Staff")
        local = np.linalg.inv(envoy_track("Hand.-1")) @ staff
        assert np.ptp(local, axis=0).max() < 0.0001
        for j in range(13):
            rel = np.linalg.inv(
                envoy_track("Arm.1" if j < 7 else "Forearm.1")
            ) @ envoy_track(f"Bell.{j}")
            assert np.ptp(rel[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            heel = staff[:, :3, 3] - 1.468 * staff[:, :3, 1]
            assert (
                heel[:, 1].argmin() == 52
                and np.linalg.norm(heel[52] - [0, -2.01, 1.117]) < 0.001
            )
    if actor == "cera_invi_probate_advocate":

        def invi_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Screen",
            "Office",
            "Continuance",
            "Stock",
            "Purse",
            "Seal",
            "Ruffle.1",
            "Train",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(invi_track(parent)) @ invi_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = invi_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.384) < 0.001
                assert 0.078 < np.ptp(foot[:, 2]) < 0.08
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        for parent, child in [
            ("Hand.1", "Screen"),
            ("Screen", "Office"),
            ("Screen", "Continuance"),
            ("Root", "Purse"),
            ("Purse", "Seal"),
            ("Chest", "Stock"),
        ]:
            pinned(parent, child)
        if name == "Attack":
            case = invi_track("Screen")
            assert case[:, 1, 3].argmin() == 50
            # Each case opens under a distinct legal test.
            a = np.linalg.inv(case) @ invi_track("Office")
            b = np.linalg.inv(case) @ invi_track("Continuance")
            assert np.linalg.norm(a[26, :3, :3] - b[26, :3, :3]) > 0.151

    if actor == "vekh_tallowmouth_appetite_assessor":

        def assessor(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        pivot = np.linalg.inv(assessor("Head")) @ assessor("Mouth")
        assert np.ptp(pivot[:, :3, 3], axis=0).max() < 0.0001
        if name == "Move":
            left, right = [assessor(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.112
            assert min(np.ptp(foot[:, 1, 3]) for foot in [left, right]) > 0.398
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(assessor(f"Foot.{s}"), axis=0).max() < 0.0001
                rowshift = np.linalg.inv(assessor("Chest")) @ assessor(f"Beads.{s}")
                assert np.ptp(rowshift[:, :3, 3], axis=0).max() > 0.021
                tip = (
                    assessor(f"Fingers.{s}")[54]
                    @ np.linalg.inv(
                        np.array(rig.data.bones[f"Fingers.{s}"].matrix_local)
                    )
                    @ np.array([s * 0.657, -0.151, 0.951, 1])
                )
                assert np.allclose(
                    tip[:3],
                    [-0.09, -1.212, 1.408] if s < 0 else [-0.032, -1.203, 1.455],
                    atol=0.001,
                )

    if actor == "nell_orrery_minute_widow":

        def margin(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in (
            "Head",
            "Lamp",
            "Lock",
            *[f"Orbit.{i}" for i in range(3)],
            "Hand.1",
            "Hand.-1",
        ):
            assert n in moving, n
        for s in (-1, 1):
            foot = margin(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.089
            else:
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Attack":
            for i in range(3):
                local = np.linalg.inv(margin("Forearm.1")) @ margin(f"Orbit.{i}")
                assert abs(local[:, :3, 3] - local[0, :3, 3]).max() < 0.0001
                assert abs(local[:, :3, :3] - local[0, :3, :3]).max() > 1.1
            touch = margin("Hand.1")[:, 1, 3]
            print("Clock", touch.argmin(), touch.min())
            assert touch.argmin() == 51 and touch[51] < -0.79
    if actor == "bessa_vein_weather_bailiff":

        def weather(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        grip = np.linalg.inv(weather("Hand.1")) @ weather("Vane")
        assert np.ptp(grip, axis=0).max() < 0.0001
        for j in range(7):
            hold = np.linalg.inv(weather("Vane")) @ weather(f"Rib.{j}")
            assert np.ptp(hold[:, :3, 3], axis=0).max() < 0.0001
        for s in [-1, 1]:
            if name == "Move":
                assert np.ptp(weather(f"Foot.{s}")[:, 2, 3]) > 0.111
            if name == "Attack":
                assert np.ptp(weather(f"Foot.{s}"), axis=0).max() < 0.0001
        if name == "Attack":
            arc = np.linalg.inv(weather("Rib.0")) @ weather("Rib.6")
            assert np.ptp(arc[:, :3, :3], axis=0).max() > 0.641
            for j in range(3):
                wave = weather(f"Rain.{j}")
                f = 39 + 9 * j
                assert np.argmax(np.linalg.norm(wave[:, :3, 0], axis=1) > 0.9999) == f
                assert (
                    np.linalg.norm(wave[f, :2, 3] - [0.377 * (1 - j), -2.172]) < 0.0001
                )
        assert weather("Point")[:, 2, 3].max() < 1.18

    if actor == "meret_spall_night_engineer":
        assert {
            "Braid.-1",
            "Braid.1",
            "Ring.-1",
            "Ring.1",
            "Pouch.-1",
            "Pouch.1",
            "Apron.-1",
            "Apron.1",
            *(f"Lamp.{i}" for i in range(7)),
            "Thumb.1",
            "Thumb.-1",
        } <= moving

        def dawn_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(dawn_track(f"Forearm.{s}")) @ dawn_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = dawn_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
        for j in range(7):
            base = dawn_track("Chest" if j in (0, 1, 4) else "Root")
            hinge = np.linalg.inv(base) @ dawn_track(f"Lamp.{j}")
            assert np.ptp(hinge[:, :3, 3], axis=0).max() < 0.0001
            lamp = np.linalg.norm(dawn_track(f"Corona.{j}")[:, :3, 0], axis=1)
            pulse = np.linalg.norm(dawn_track(f"Tick.{j}")[:, :3, 0], axis=1)
            if name == "Attack":
                assert lamp[18 + 4 * j] > 0.999 and lamp[12 + 4 * j] < 0.001
                assert pulse.argmax() == 49 and pulse.max() > 0.999
                assert abs(hinge[0] - hinge[46]).max() > 1.41
            else:
                assert pulse.max() < 0.001 and lamp.max() < 0.001

    if actor == "parn_exit_law":

        def court_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Portal",
            "Bolt",
            "Finger.1",
            "Finger.-1",
            "Hem.1",
            "Hem.-1",
            "Curl.1",
            "Curl.-1",
        } <= moving
        for s in (-1, 1):
            foot = court_track(f"Foot.{s}")[:, :3, 3]
            if name != "Move":
                assert np.ptp(foot, axis=0).max() < 0.0001
            else:
                assert np.ptp(foot[:, 2]) > 0.11
        for a, b in (("Chest", "Portal"), ("Portal", "Bolt")):
            local = np.linalg.inv(court_track(a)) @ court_track(b)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            echo = court_track("Echo")[:, :3, 3]
            assert (
                echo[:, 1].argmin() == 49
                and np.linalg.norm(echo[49] - [0, -2.053, 1.373]) < 0.0001
            )
            for j in range(6):
                fragment = court_track(f"Boundary.{j}")[:, :3, 3]
                assert np.linalg.norm(fragment[49] - echo[49]) > 0.20
    if actor == "tima_vale_twice_born":

        def vale_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Ribbon",
            "Loop",
            "Cape",
            "Lace.1",
            "Wing.-1",
            "Edge.1",
            "Fold.-1",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(vale_track(parent)) @ vale_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = vale_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.384) < 0.001
                assert 0.078 < np.ptp(foot[:, 2]) < 0.08
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Root", "Loop")
        pinned("Loop", "Ribbon")
        pinned("Chest", "Cape")
        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Lace.{s}")
            hem = vale_track(f"Edge.{s}")[:, :3, 3]
            assert hem[:, 2].min() > 0.218
        if name == "Attack":
            hand = vale_track("Hand.1")[:, :3, 3]
            assert hand[:, 1].argmin() == 50
            assert np.linalg.norm(hand[26] - vale_track("Hand.-1")[26, :3, 3]) < 0.124

    if actor == "roen_fitch_dusk_gardener":

        def gardener(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        pivot = np.linalg.inv(gardener("Chest")) @ gardener("Basket")
        assert np.ptp(pivot[:, :3, 3], axis=0).max() < 0.0001
        if name == "Move":
            left, right = [gardener(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.112
            assert min(np.ptp(foot[:, 1, 3]) for foot in [left, right]) > 0.398
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(gardener(f"Foot.{s}"), axis=0).max() < 0.0001
            for j in range(5):
                shift = np.linalg.inv(gardener("Basket")) @ gardener(f"Sprig.{j}")
                assert np.ptp(shift[:, :3, :3], axis=0).max() > 0.161
            tip = gardener("Bloom") @ np.array([0, 0.026, 0.113, 1])
            assert np.allclose(tip[53, :3], [-0.273, -2.473, 1.608], atol=0.001)
            for i in range(7):
                spray = np.linalg.inv(gardener("Bloom")) @ gardener(f"Pollen.{i}")
                assert np.linalg.norm(spray[53, :3, 3]) > 0.098

    if actor == "gannet_triune_veto_clerk":

        def council_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Gauntlet",
            "Vote",
            "Fingers.1",
            "Fingers.-1",
            "Coat.1",
            "Coat.-1",
            "Rust",
        } <= moving
        for s in (-1, 1):
            foot = council_track(f"Foot.{s}")[:, :3, 3]
            if name != "Move":
                assert np.ptp(foot, axis=0).max() < 0.0001
            else:
                assert np.ptp(foot[:, 2]) > 0.12
            local = np.linalg.inv(council_track(f"Hand.{s}")) @ council_track(
                f"Fingers.{s}"
            )
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
        local = np.linalg.inv(council_track("Gauntlet")) @ council_track("Vote")
        assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            point = council_track("Vote")[:, :3, 3]
            assert (
                point[:, 1].argmin() == 45
                and np.linalg.norm(point[45] - [0, -1.826, 1.137]) < 0.0001
            )
    if actor == "pell_nacreyear_road_witness":
        assert {
            "Thumb.1",
            "Thumb.-1",
            "Lap.1",
            "Lap.-1",
            "Hood.1",
            "Hood.-1",
            *(f"Finger.{s}.{j}" for s in (-1, 1) for j in range(4)),
        } <= moving

        def road_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            hand = road_track(f"Hand.{s}")
            wrist = np.linalg.inv(road_track(f"Forearm.{s}")) @ hand
            assert np.ptp(wrist[:, :3, 3], axis=0).max() < 0.0001
            foot = road_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.095 and np.ptp(foot[:, 1, 3]) > 0.307
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            for j in range(4):
                finger = np.linalg.inv(hand) @ road_track(f"Finger.{s}.{j}")
                assert np.ptp(finger[:, :3, 3], axis=0).max() < 0.0001
        for j in range(10):
            pulse = np.linalg.norm(road_track(f"Turn.{j}")[:, :3, 0], axis=1)
            if name == "Attack":
                assert pulse.argmax() == 22 + j * 3 and pulse.max() > 0.999
            else:
                assert pulse.max() < 0.001

    if actor == "bek_tallow_patient_zero_of_policy":

        def clerk(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        pivot = np.linalg.inv(clerk("Forearm.1")) @ clerk("Tray")
        assert np.ptp(pivot[:, :3, 3], axis=0).max() < 0.0001
        wrist = (np.linalg.inv(clerk("Tray")) @ clerk("Hand.1"))[:, :3, 3]
        assert np.min(np.linalg.norm(wrist, axis=1)) > 0.241
        if name == "Move":
            left, right = [clerk(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.112
            assert min(np.ptp(foot[:, 1, 3]) for foot in [left, right]) > 0.398
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(clerk(f"Foot.{s}"), axis=0).max() < 0.0001
            for j in range(5):
                shift = np.linalg.inv(clerk("Tray")) @ clerk(f"Row.{j}")
                assert np.ptp(shift[:, :3, 3], axis=0).max() > 0.029
            assert np.allclose(
                clerk("Tray")[49, :3, 3], [0.086, -1.032, 1.497], atol=0.001
            )
            assert np.allclose(
                clerk("Hand.-1")[31, :3, 3], [-0.487, -0.373, 1.596], atol=0.001
            )

    if actor == "roa_nullstreet_seventh_tenant":

        def margin(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in (
            "Head",
            "Braid",
            "Flap",
            "Satchel",
            *[f"Key.{i}" for i in range(7)],
            "Hand.1",
            "Hand.-1",
        ):
            assert n in moving, n
        for s in (-1, 1):
            foot = margin(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.089
            else:
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Attack":
            for i in range(7):
                local = np.linalg.inv(margin("Root")) @ margin(f"Key.{i}")
                assert abs(local[:, :3, 3] - local[0, :3, 3]).max() < 0.0001
                assert abs(local[51, :3, :3] - local[0, :3, :3]).max() > 0.61
            touch = margin("Hand.-1")[:, 1, 3]
            print("Seventh", touch.argmin(), touch.min())
            assert touch.argmin() == 50 and touch[50] < -0.64
    if actor == "solenne_marrow_child_of_both_skies":

        def sky_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Scarf", "Tassel", "Knot", "Hand.-1", "Hand.1", "N1", "D1"} <= moving

        def pinned(parent, child):
            local = np.linalg.inv(sky_track(parent)) @ sky_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            foot = sky_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.384) < 0.001
                assert 0.078 < np.ptp(foot[:, 2]) < 0.08
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Chest", "Scarf")
        pinned("Scarf", "Tassel")
        pinned("Root", "Knot")
        root = sky_track("Root")[:, :3, 3]
        for sign, prefix in [(-1, "D"), (1, "N")]:
            for i in range(15):
                ray = sky_track(prefix + str(i))
                assert (
                    np.max(
                        np.abs(ray[:, 2, 3] - (0.004 + sign * 0.00067 + 0.000127 * i))
                    )
                    < 0.0001
                )
                assert np.max(np.abs(ray[:, 2, 1])) < 0.0001
            base = sky_track(prefix + "0")[:, :3, 3]
            assert (
                np.max(np.abs(base[:, 0] - root[:, 0] - sign * 0.514 * root[:, 2]))
                < 0.0001
            )
        if name == "Attack":
            hand = sky_track("Hand.1")[:, :3, 3]
            assert hand[:, 1].argmin() == 50

    if actor == "pella_vein_keeper_of_last_failure":

        def veto(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for j in range(5):
            rel = np.linalg.inv(veto("Hand.1")) @ veto(f"Ceramic.{j}")
            assert np.ptp(rel[:, :3, 3], axis=0).max() < 0.0001
            joint = np.linalg.inv(veto(f"Ceramic.{j}")) @ veto(f"Core.{j}")
            assert np.ptp(joint[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(joint[:, :3, :3], axis=0).max() > 0.071
            if name == "Attack":
                arc = veto(f"Arc.{j}")
                frame = 36 + 7 * j
                assert (
                    np.argmax(np.linalg.norm(arc[:, :3, 0], axis=1) > 1.0779) == frame
                )
                assert (
                    np.linalg.norm(arc[frame, :2, 3] - [0.22 * (j - 2), -1.995])
                    < 0.0001
                )
        for s in [-1, 1]:
            if name == "Move":
                assert np.ptp(veto(f"Foot.{s}")[:, 2, 3]) > 0.142
            if name == "Attack":
                assert np.ptp(veto(f"Foot.{s}"), axis=0).max() < 0.0001

    if actor == "fenn_vargo_counter_of_teeth":

        def ration(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            for i in range(4):
                rel = np.linalg.inv(ration(f"Hand.{s}")) @ ration(f"Finger.{s}.{i}")
                assert np.ptp(rel[:, :3, 3], axis=0).max() < 0.0001
                assert np.ptp(rel[:, :3, :3], axis=0).max() > 0.067
            if name == "Move":
                assert np.ptp(ration(f"Foot.{s}")[:, 2, 3]) > 0.13
            if name == "Attack":
                assert np.ptp(ration(f"Foot.{s}"), axis=0).max() < 0.0001
        for i in range(11):
            rel = np.linalg.inv(ration("Count")) @ ration(f"Tag.{i}")
            assert np.ptp(rel[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            echoes = np.array([ration(f"Echo.{i}") for i in range(11)])
            marks = echoes[:, 47, :2, 3]
            assert np.linalg.norm(marks.mean(axis=0) - [0, -2.091]) < 0.0001
            assert (
                abs(np.linalg.norm(marks - [0, -2.091], axis=1) - 0.559).max() < 0.0001
            )
            assert np.all(
                np.argmax(np.linalg.norm(echoes[:, :, :3, 0], axis=2) > 0.999, axis=1)
                == 47
            )

    if actor == "mira_drel_bearer_of_margin_four":

        def margin(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in ("Head", "Flap", "Satchel", "Hand.1", "Hand.-1"):
            assert n in moving, n
        for s in (-1, 1):
            foot = margin(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.089
            else:
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Attack":
            touch = margin("Hand.1")[:, 1, 3]
            print("Fourth", touch.argmin(), touch.min())
            assert touch.argmin() == 54 and touch[54] < -0.64
    if actor == "oren_lusk_last_calendarer":

        def year_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Pouch",
            "Calendar.0",
            "Calendar.1",
            "Calendar.2",
            "Shawl.1",
            "Shawl.-1",
        } <= moving
        for s in (-1, 1):
            foot = year_track(f"Foot.{s}")[:, :3, 3]
            if name != "Move":
                assert np.ptp(foot, axis=0).max() < 0.0001
            else:
                assert np.ptp(foot[:, 2]) > 0.12
        for j in range(3):
            dial = year_track(f"Calendar.{j}")
            leaf = year_track(f"Month.{j}")
            local = np.linalg.inv(dial) @ leaf
            if name != "Attack":
                assert np.ptp(local, axis=0).max() < 0.0001
            elif j == 1:
                assert (
                    leaf[:, 1, 3].argmin() == 51
                    and np.linalg.norm(leaf[51, :3, 3] - [0, -2.127, 1.169]) < 0.0001
                )
    if actor == "nima_sorn_keeper_of_one_shadow":

        def sorn_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Gauge", "Handwheel", "Screen", "Pack", "Shadow", "Roof"} <= moving

        def pinned(parent, child):
            local = np.linalg.inv(sorn_track(parent)) @ sorn_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = sorn_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.384) < 0.001
                assert 0.078 < np.ptp(foot[:, 2]) < 0.08
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        for parent, child in [
            ("Hand.-1", "Gauge"),
            ("Gauge", "Handwheel"),
            ("Chest", "Pack"),
            ("Pack", "Screen"),
            ("Screen", "Shadow"),
            ("Pack", "Roof"),
        ]:
            pinned(parent, child)
        # Measure headroom to the roof's underside in local canopy space.
        roof_space = np.linalg.inv(sorn_track("Roof")) @ sorn_track("Head")
        assert roof_space[:, 2, 3].max() < -0.216
        if name == "Attack":
            tip = sorn_track("Handwheel")[:, :3, 3]
            assert tip[:, 1].argmin() == 50

    if actor == "tor_vannic_defector_of_dawn":
        assert {
            "Spanner",
            "Apron.-1",
            "Apron.1",
            "Shutter.1",
            "Shutter.-1",
            "Thumb.1",
            "Thumb.-1",
        } <= moving

        def dawn_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(dawn_track(f"Forearm.{s}")) @ dawn_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = dawn_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            rel = np.linalg.inv(dawn_track("Chest")) @ dawn_track(f"Shutter.{s}")
            assert np.ptp(rel[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(rel[:, :3, :3], axis=0).max() > 0.046
            if name == "Attack":
                assert abs(rel[49] - rel[22 + s * 6]).max() > 0.651
        grip = np.linalg.inv(dawn_track("Hand.-1")) @ dawn_track("Spanner")
        assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        pulse = np.linalg.norm(dawn_track("Beam")[:, :3, 0], axis=1)
        if name == "Attack":
            assert pulse.argmax() == 49 and pulse.max() > 0.999
            assert abs(dawn_track("Beam")[49, 1, 3] + 0.512) < 0.005
        else:
            assert pulse.max() < 0.001

    if actor == "sister_calve_unlit_hospice":

        def pans(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s, prop in [(-1, "Case"), (1, "Pans")]:
            grip = np.linalg.inv(pans(f"Hand.{s}")) @ pans(prop)
            assert np.ptp(grip, axis=0).max() < 0.0001
        if name == "Move":
            left, right = [pans(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.112
            assert np.ptp(left[:, 1, 3]) > 0.344 and np.ptp(right[:, 1, 3]) > 0.344
        if name == "Attack":
            assert np.ptp(pans("Foot.1"), axis=0).max() < 0.0001
            assert np.ptp(pans("Foot.-1"), axis=0).max() < 0.0001
            assert pans("Pans")[27, 2, 3] - pans("Pans")[0, 2, 3] > 0.227
            tip = (
                pans("Case")
                @ np.linalg.inv(np.array(rig.data.bones["Case"].matrix_local))
                @ np.array([-0.473, -0.215, 0.627, 1])
            )
            assert np.allclose(tip[45, :3], [-0.139, -1.535, 1.524], atol=0.001)

    if actor == "shrine_bison":

        def herd(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in ("Head", "Jaw", "Hump", "Tail", "Note.-1", "Note.1"):
            assert n in moving, n
            local = np.linalg.inv(herd(rig.data.bones[n].parent.name)) @ herd(n)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
        for side in (-1, 1):
            for part in ("Fore", "Hind"):
                foot = herd(f"{part}.{side}.Foot")
                if name == "Move":
                    assert np.ptp(foot[:, 2, 3]) > 0.12
                else:
                    assert abs(foot - foot[0]).max() < 0.0001
        if name == "Attack":
            nose = herd("Jaw")[:, 1, 3]
            print("Bellow", nose.argmin(), nose.min())
            assert nose.argmin() == 51 and nose[51] < -1.916
    if actor == "suture_scorpion":

        def stitch_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Pincer.1", "Pincer.-1", "Silk.1", "Silk.-1"} | {
            f"Tail.{j}" for j in range(7)
        } <= moving
        for i in range(8):
            foot = stitch_track(f"Foot.{i}")[:, :3, 3]
            if name != "Move":
                assert np.ptp(foot, axis=0).max() < 0.0001
            else:
                assert np.ptp(foot[:, 2]) > 0.12
        for s in (-1, 1):
            pin = stitch_track(f"Needle.{s}")
            local = np.linalg.inv(pin) @ stitch_track(f"Silk.{s}")
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
            if name == "Attack":
                tip = pin[:, :3, 3] + 0.442 * pin[:, :3, 1]
                assert (
                    tip[:, 1].argmin() == 47
                    and abs(tip[47, 0]) < 0.044
                    and tip[47, 1] < -1.933
                    and abs(tip[47, 2] - 0.74) < 0.006
                )
    if actor == "wick_fox":

        def fox_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Wick", "Lantern", "Ear.1", "Ear.-1", "Neck", "Head", "Jaw"} <= moving
        for s in [-1, 1]:
            for part in ["Fore", "Hind"]:
                pads = fox_track(f"{part}.{s}.Foot")[:, :3, 3]
                assert abs(pads[:, 2].min() - 0.058) < 0.0001
                if name == "Move":
                    assert 0.121 < np.ptp(pads[:, 2]) < 0.126
                    assert (pads[:, 2] < 0.05801).sum() >= 23
                elif part == "Hind":
                    assert np.ptp(pads, axis=0).max() < 0.0001
        for j in [-1, 0, 1]:
            flame = fox_track(f"Fire.{j}")
            tip = np.linalg.inv(fox_track(f"Brush.{j}")) @ flame
            assert np.ptp(tip[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(np.linalg.norm(flame[:, :3, 1], axis=1)) > 0.223
        wick = np.linalg.inv(fox_track("Jaw")) @ fox_track("Wick")
        assert np.ptp(wick[:, :3, 3], axis=0).max() < 0.0001

    if actor == "testament_crane":

        def crane(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in ("Head", "Jaw", "Script", "Tail", "Wing.1", "Wing.-1"):
            assert n in moving, n
            local = np.linalg.inv(crane(rig.data.bones[n].parent.name)) @ crane(n)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
        foot = crane("Leg.1.Foot")
        if name == "Move":
            assert np.ptp(foot[:, 2, 3]) > 0.145
            assert np.ptp(crane("Leg.-1.Foot")[:, 2, 3]) > 0.145
        else:
            assert abs(foot - foot[0]).max() < 0.0001
        if name == "Attack":
            point = crane("Jaw")[:, 1, 3]
            print("Quill", point.argmin(), point.min())
            assert point.argmin() == 48 and point[48] < -1.371
    if actor == "processional_ram":

        def nightbell(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        steps = [
            nightbell(f"{end}.{s}.Hoof") for s in (-1, 1) for end in ("Fore", "Hind")
        ]
        assert (
            np.array([abs(foot[:, 2, 3] - 0.148) < 0.0001 for foot in steps])
            .sum(axis=0)
            .min()
            >= 2
        )
        clapper = np.linalg.inv(nightbell("Bell")) @ nightbell("Clapper")
        assert np.ptp(clapper[:, :3, 3], axis=0).max() < 0.0001
        assert np.ptp(clapper[:, :3, :3], axis=0).max() > 0.21
        if name == "Move":
            for foot in steps:
                assert np.ptp(foot[:, 1, 3]) > 0.48 and np.ptp(foot[:, 2, 3]) > 0.152
        if name == "Attack":
            for foot in steps:
                assert np.ptp(foot[53:68, :3, 3], axis=0).max() < 0.0001
            skull = nightbell("Head")
            for s in (-1, 1):
                mantle = np.linalg.inv(nightbell("Chest")) @ nightbell(f"Mantle.{s}")
                assert np.ptp(mantle, axis=0).max() > 0.251
                tip = (
                    skull
                    @ np.linalg.inv(np.array(rig.data.bones["Head"].matrix_local))
                    @ np.array([0.293 * s, -0.96, 2.37, 1])
                )
                assert np.allclose(
                    tip[54, :3],
                    [-0.386, -1.905, 1.760] if s < 0 else [0.194, -1.992, 1.772],
                    atol=0.001,
                )

    if actor == "votive_hound":
        assert {
            "Jaw",
            "Neck",
            "Locket",
            "Drop",
            "Tail",
            "Ear.1",
            "Ear.-1",
            "Fringe.1",
            "Fringe.-1",
            *(f"Tail.{i}" for i in range(1, 5)),
        } <= moving

        def wick_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for e in (-1, 1):
            for s in (-1, 1):
                foot = wick_track(f"Paw.{e}.{s}")
                if name == "Move":
                    assert (
                        np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.399
                    )
                if name == "Attack":
                    assert abs(foot - foot[0]).max() < 0.0001
        for child, parent in [("Locket", "Neck"), ("Drop", "Locket")]:
            clasp = np.linalg.inv(wick_track(parent)) @ wick_track(child)
            assert np.ptp(clasp[:, :3, 3], axis=0).max() < 0.0001
        for i in range(9):
            pulse = np.linalg.norm(wick_track(f"Trail.{i}")[:, :3, 0], axis=1)
            fire = np.linalg.norm(wick_track(f"Flame.{i}")[:, :3, 0], axis=1)
            if name == "Attack":
                assert pulse.argmax() == 17 + 4 * i and pulse.max() > 0.999
                assert fire[pulse.argmax()] < 0.002
            else:
                assert pulse.max() < 0.001 and fire.min() > 0.8

    if actor == "vigil_stag":

        def litany(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for i in range(16):
            tag = np.linalg.inv(litany("Head")) @ litany(f"Tag.{i}")
            assert np.ptp(tag[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(tag[:, :3, :3], axis=0).max() > 0.052
        for s in [-1, 1]:
            for side in ["fore", "hind"]:
                hoof = litany(f"Hoof.{side}.{s}")
                if name == "Move":
                    assert np.ptp(hoof[:, 2, 3]) > 0.18
                elif side == "hind" or name != "Yield":
                    assert np.ptp(hoof, axis=0).max() < 0.0001
        if name == "Attack":
            marks = np.array([litany(f"Chime.{i}")[64, :2, 3] for i in range(16)])
            assert np.linalg.norm(marks.mean(axis=0) - [0, -2.381]) < 0.0001
            assert (
                abs(np.linalg.norm(marks - [0, -2.381], axis=1) - 0.673).max() < 0.0001
            )
        if name == "Yield":
            assert litany("Head")[-1, 2, 3] < 1.61

    if actor == "reliquary_beetle":

        def nacre(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            rel = np.linalg.inv(nacre(f"Mandible.{s}")) @ nacre(f"Hook.{s}")
            assert np.ptp(rel, axis=0).max() < 0.0001
            assert np.ptp(nacre(f"Wing.{s}"), axis=0).max() > 0.033
            for i in range(3):
                foot = nacre(f"Claw.{i}.{s}")
                if name == "Move":
                    assert np.ptp(foot[:, 2, 3]) > 0.154
                else:
                    assert np.ptp(foot, axis=0).max() < 0.0001
        if name == "Attack":
            hooks = nacre("Hook.1")[:, :3, 3] - nacre("Hook.-1")[:, :3, 3]
            assert hooks[:, 0].min() > 0.009
            assert hooks[36, 0] > 0.596 and 0.012 < hooks[51, 0] < 0.058
            assert (
                np.linalg.norm(nacre("Hook.1")[51, :3, 3] - [0.035, -1.952, 0.294])
                < 0.001
            )

    if actor == "snuffcap":
        assert {
            "Jaw",
            "Nose",
            "Bell",
            "Ribbon",
            "Fringe",
            "Tail",
            "Tail.1",
            "Tail.2",
            "Tail.3",
            *(f"Claw.{s}.{i}" for s in (-1, 1) for i in range(4)),
        } <= moving

        def snuff_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for e in (-1, 1):
            for s in (-1, 1):
                foot = snuff_track(f"Paw.{e}.{s}")
                if name == "Move":
                    assert (
                        np.ptp(foot[:, 2, 3]) > 0.072 and np.ptp(foot[:, 1, 3]) > 0.18
                    )
                if name == "Attack":
                    assert (
                        np.ptp(foot[:, 2, 3]) > 0.069 and np.ptp(foot[:, 1, 3]) > 1.16
                    )
        for base, child in [("Bell", "Ribbon"), ("Ribbon", "Fringe"), ("Head", "Bell")]:
            knot = np.linalg.inv(snuff_track(base)) @ snuff_track(child)
            assert np.ptp(knot[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            assert snuff_track("Root")[:, 1, 3].argmin() == 49
            assert abs(knot[21] - knot[0]).max() > 0.31

    if actor == "cantor_in_oak":

        def choir_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Wing.1",
            "Wing.-1",
            "Antenna.-1",
            "Antenna.1",
            "Abdomen",
            "Head",
        } <= moving
        for s in (-1, 1):
            for parent, child in [
                (f"Forearm.{s}", f"Hook.{s}"),
                (f"Wing.{s}", f"Choir.{s}"),
                ("Head", f"Antenna.{s}"),
            ]:
                local = np.linalg.inv(choir_track(parent)) @ choir_track(child)
                assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
        for i in range(4):
            if name != "Move":
                assert np.ptp(choir_track(f"Foot.{i}")[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            hook = choir_track("Hook.1")
            reach = hook[:, :3, 3] + hook[:, :3, 1] * 1.255
            assert (
                reach[:, 1].argmin() == 48
                and reach[48, 1] < -2.597
                and abs(reach[48, 0]) < 0.07
            )
    if actor == "ridgecock":

        def rooster(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in ("Head", "Jaw", "Comb", "Tail", "Vane", "Wing.1", "Wing.-1"):
            assert n in moving, n
            local = np.linalg.inv(rooster(rig.data.bones[n].parent.name)) @ rooster(n)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
        for s in (-1, 1):
            foot = rooster(f"Leg.{s}.Foot")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.091
            else:
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Attack":
            thrust = rooster("Jaw")[:, 1, 3]
            print("Beak", thrust.argmin(), thrust.min())
            assert thrust.argmin() == 46 and thrust[46] < -0.932
            for side in (-1, 1):
                arc = np.linalg.inv(rooster("Comb")) @ rooster(f"Arc.{side}")
                assert abs(arc[34, 0, 3] - arc[24, 0, 3]) > 0.009
            vane = np.linalg.inv(rooster("Tail")) @ rooster("Vane")
            assert abs(vane[24:47] - vane[24]).max() < 0.06
    if actor == "rain_gable":

        def rain_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Wing.1", "Hand.-1", "Jaw", "Neck", "Head", "Ridge", "Tail"} <= moving
        for s in [-1, 1]:
            claw = rain_track(f"Foot.{s}")[:, :3, 3]
            assert abs(claw[:, 2].min() - 0.078) < 0.0001
            if name == "Move":
                assert abs(np.ptp(claw[:, 1]) - 0.308) < 0.001
                assert abs(np.ptp(claw[:, 2]) - 0.119) < 0.001
            else:
                assert np.ptp(claw, axis=0).max() < 0.0001
            for j in range(9):
                drop = rain_track(f"Rain.{s}.{j}")
                local = np.linalg.inv(rain_track("Ridge")) @ drop
                if s < 0 or name != "Attack":
                    assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
                elif j == 0:
                    assert np.linalg.norm(drop[50, :3, 3] - [0, -1.407, 0.311]) < 0.0001
                else:
                    assert np.ptp(local[:, :3, 3], axis=0).max() > 0.391

    if actor == "tallow_kid":

        def wick(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        steps = [wick(f"{end}.{s}.Hoof") for s in (-1, 1) for end in ("Fore", "Hind")]
        assert (
            np.array([abs(foot[:, 2, 3] - 0.114) < 0.0001 for foot in steps])
            .sum(axis=0)
            .min()
            >= 2
        )
        if name == "Move":
            for foot in steps:
                assert np.ptp(foot[:, 1, 3]) > 0.395 and np.ptp(foot[:, 2, 3]) > 0.106
        if name == "Attack":
            for foot in steps:
                assert np.ptp(foot[47:58, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(wick("Hind.1.Hoof")[:29, 2, 3]) > 0.109
            fork = np.linalg.inv(wick("Fork"))
            for s in [-1, 1]:
                flame = fork @ wick(f"Flare.{s}")
                smoke = fork @ wick(f"Smoke.{s}")
                assert np.ptp(flame[:, :3, 3], axis=0).max() > 0.047
                assert np.ptp(smoke[:, :3, 3], axis=0).max() > 0.135
                assert np.allclose(
                    wick(f"Flare.{s}")[48, :3, 3],
                    [-0.176, -1.704, 1.099] if s < 0 else [0.118, -1.79, 1.18],
                    atol=0.001,
                )

    if actor == "recess_hound":
        assert {
            "Jaw",
            "Neck",
            "Whistle",
            "Ribbon",
            "Tail",
            "Ear.1",
            "Ear.-1",
            "Dial.1",
            "Dial.-1",
            *(f"Tail.{i}" for i in range(1, 5)),
        } <= moving

        def clock_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for e in (-1, 1):
            for s in (-1, 1):
                foot = clock_track(f"Paw.{e}.{s}")
                if name == "Move":
                    assert (
                        np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.399
                    )
                if name == "Attack":
                    assert abs(foot - foot[0]).max() < 0.0001
            rel = np.linalg.inv(clock_track("Chest")) @ clock_track(f"Dial.{e}")
            assert np.ptp(rel[:, :3, 3], axis=0).max() < 0.0001
            if name == "Attack":
                assert abs(rel[38] - rel[49]).max() > 0.547
        for n in ("Ribbon", "Whistle"):
            buckle = np.linalg.inv(clock_track("Neck")) @ clock_track(n)
            assert np.ptp(buckle[:, :3, 3], axis=0).max() < 0.0001
        pulse = np.linalg.norm(clock_track("Chime")[:, :3, 0], axis=1)
        if name == "Attack":
            assert pulse.argmax() == 49 and pulse.max() > 0.999
        else:
            assert pulse.max() < 0.001

    if actor == "knotjaw":

        def knot_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Head.-1", "Head.1", "Tail.5", "Fin.1", "Fin.-1"} <= moving
        for i in range(4):
            local = np.linalg.inv(knot_track(f"Shank.{i}")) @ knot_track(f"Foot.{i}")
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
            if name != "Move":
                assert np.ptp(knot_track(f"Foot.{i}")[:, :3, 3], axis=0).max() < 0.0001
        for i in (-1, 0, 1):
            head_name = "Head" if not i else f"Head.{i}"
            assert {f"Jaw.{i}", f"Neck.{i}.0", f"Neck.{i}.1", f"Neck.{i}.2"} <= moving
            local = np.linalg.inv(knot_track(head_name)) @ knot_track(f"Jaw.{i}")
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(local[:, :3, :3], axis=0).max() > 0.021
        if name == "Attack":
            middle = knot_track("Head")[:, :3, 3]
            assert (
                middle[:, 1].argmin() == 47
                and abs(middle[47, 0]) < 0.056
                and middle[47, 1] < -1.496
            )
            assert all(f"Petal.{j}" in moving for j in range(12))
    if actor == "satchel_jack":

        def jack_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Cord", "Satchel.1", "Satchel.-1", "Neck", "Tail", "Jaw"} <= moving
        for s in [-1, 1]:
            for group in ["Fore", "Hind"]:
                pad = jack_track(f"{group}.{s}.Foot")[:, :3, 3]
                assert abs(pad[:, 2].min() - 0.067) < 0.0001
                if name == "Move":
                    assert 0.135 < np.ptp(pad[:, 2]) < 0.138
                    assert (pad[:, 2] < 0.06701).sum() >= 19
                elif group == "Hind":
                    assert np.ptp(pad, axis=0).max() < 0.0001
            satchel = np.linalg.inv(jack_track("Root")) @ jack_track(f"Satchel.{s}")
            assert np.ptp(satchel[:, :3, 3], axis=0).max() < 0.0001
        knot = np.linalg.inv(jack_track("Head")) @ jack_track("Cord")
        assert np.ptp(knot[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            lead = jack_track("Fore.-1.Foot")[:, :3, 3]
            assert (
                lead[:, 1].argmin() == 50 and lead[50, 1] < -1.1 and lead[50, 2] > 0.47
            )

    if actor == "pikeflower":

        def briar(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in (
            "Head",
            *[f"Bloom.{i}" for i in range(5)],
            *[f"Petal.{i}.{j}" for i in range(5) for j in range(8)],
        ):
            assert n in moving, n
        for j in range(3):
            foot = briar(f"Leg.{j}.Foot")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.111
            else:
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Attack":
            thrust = briar("Bloom.0")[:, 1, 3]
            print("Pollen contact", thrust.argmin(), thrust.min())
            assert thrust.argmin() == 46 and thrust[46] < -1.09
            front = np.linalg.inv(briar("Bloom.0"))
            for j in range(8):
                m = front @ briar(f"Petal.0.{j}")
                change = np.max(abs(m[17] - m[0]))
                assert change > 0.5 if j == 0 else change < 0.19, (j, change)
    if actor == "yardling":

        def mile(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        rel = np.linalg.inv(mile("Pin")) @ mile("Boss")
        assert np.ptp(rel, axis=0).max() < 0.0001
        assert np.ptp(mile("Knot"), axis=0).max() > 0.1
        for i in range(7):
            assert np.ptp(mile(f"Shell.{i}"), axis=0).max() > 0.024
        if name == "Attack":
            assert (
                np.max(
                    np.abs(
                        mile("Boss")[[44, 52, 60], :2, 3]
                        - [[-0.415, -2.089], [-0.004, -2.11], [0.414, -2.11]]
                    )
                )
                < 0.001
            )
            assert mile("Head")[52, 2, 3] < mile("Root")[52, 2, 3]
        if name == "Move":
            for i in range(5):
                k = f"Shin.{i}.1"
                assert np.ptp(mile(k), axis=0).max() > 0.18

    if actor == "sleet_tusker":

        def tusker(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        steps = [tusker(f"{end}.{s}.Hoof") for s in (-1, 1) for end in ("Fore", "Hind")]
        assert (
            np.array([abs(foot[:, 2, 3] - 0.147) < 0.0001 for foot in steps])
            .sum(axis=0)
            .min()
            >= 2
        )
        if name == "Move":
            for foot in steps:
                assert np.ptp(foot[:, 1, 3]) > 0.53 and np.ptp(foot[:, 2, 3]) > 0.132
        if name == "Attack":
            skull = tusker("Head")
            for s, start, end in [(-1, 12, 32), (1, 42, 57)]:
                still = np.linalg.inv(skull) @ tusker(f"Brine.{s}")
                flow = np.linalg.inv(skull) @ tusker(f"Brine.{-s}")
                assert np.ptp(still[start : end + 1], axis=0).max() < 0.0001
                assert np.ptp(flow[start : end + 1], axis=0).max() > 0.072
                tip = (
                    skull
                    @ np.linalg.inv(np.array(rig.data.bones["Head"].matrix_local))
                    @ np.array([0.779 * s, -1.663, 1.812, 1])
                )
                assert np.allclose(
                    tip[end, :3],
                    [-0.042, -2.228, 1.335] if s < 0 else [0.185, -2.238, 1.953],
                    atol=0.001,
                )
            for foot in steps:
                assert np.ptp(foot[32:66, :3, 3], axis=0).max() < 0.0001

    if actor == "shuttleback":
        assert {
            "Jaw",
            "Neck",
            "Shuttle",
            "Tassel.1",
            "Tassel.-1",
            "Tail",
            *(f"Tail.{i}" for i in range(1, 5)),
            *(f"Yarn.{i}" for i in range(9)),
        } <= moving

        def warp_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for e in (-1, 1):
            for s in (-1, 1):
                foot = warp_track(f"Paw.{e}.{s}")
                if name == "Move":
                    assert np.ptp(foot[:, 2, 3]) > 0.13 and np.ptp(foot[:, 1, 3]) > 0.38
                if name == "Attack":
                    assert abs(foot - foot[0]).max() < 0.0001
        grip = np.linalg.inv(warp_track("Head")) @ warp_track("Shuttle")
        assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
        assert (
            abs(warp_track("Yarn.0")[:, :3, 3] - warp_track("Shuttle")[:, :3, 3]).max()
            < 0.0001
        )
        thread = np.linalg.inv(warp_track("Loom")) @ warp_track("Yarn.8")
        assert np.ptp(thread[:, :3, 3], axis=0).max() < 0.0001
        pulse = np.linalg.norm(warp_track("Weave")[:, :3, 0], axis=1)
        if name == "Attack":
            assert pulse.argmax() == 49 and pulse.max() > 0.999
        else:
            assert pulse.max() < 0.001

    if actor == "silhouette_press":

        def press_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Chest",
            "Feeler.-1",
            "Feeler.1",
            "Fin.1",
            "Fin.-1",
            "Mist.0",
            "Mist.6",
        } <= moving
        for i in range(8):
            assert {f"Tentacle.{i}", f"Curl.{i}"} <= moving
            grip = press_track(f"Grip.{i}")
            if i < 4:
                if name != "Move":
                    assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
            else:
                plate = press_track("Lower" if i < 6 else "Upper")
                local = np.linalg.inv(plate) @ grip
                assert np.ptp(local, axis=0).max() < 0.0001
        upper_plate = press_track("Upper")
        lower_plate = press_track("Lower")
        clearance = np.linalg.norm(
            upper_plate[:, :3, 3] - lower_plate[:, :3, 3], axis=1
        )
        assert clearance.min() > 0.103
        if name == "Attack":
            assert clearance[35] > 0.712 and clearance[51] < 0.105
            assert upper_plate[51, 1, 3] < -1.72 and abs(upper_plate[51, 0, 3]) < 0.098
            vapor = press_track("Mist.0")[:, :3, 3] - press_track("Mist.6")[:, :3, 3]
            assert np.linalg.norm(vapor[51]) < 0.094 < np.linalg.norm(vapor[35])
    if actor == "gantry_elk":

        def elk(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            rel = np.linalg.inv(elk("Head")) @ elk(f"Antler.{s}")
            assert np.ptp(rel[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(rel[:, :3, :3], axis=0).max() > 0.045
            for side in ["fore", "hind"]:
                hoof = elk(f"Hoof.{side}.{s}")
                if name == "Move":
                    assert np.ptp(hoof[:, 2, 3]) > 0.155
                    assert np.ptp(hoof[:, 1, 3]) > 0.511
                else:
                    assert np.ptp(hoof, axis=0).max() < 0.0001
        if name == "Attack":
            high = elk("Antler.-1")[59, :3, 3]
            low = elk("Antler.1")[59, :3, 3]
            assert high[2] - low[2] > 0.811
            assert (
                np.linalg.norm(elk("Rake")[59, :3, 3] - [0.110, -2.210, 1.011]) < 0.001
            )
            hold = np.linalg.inv(elk("Head")) @ elk("Rake")
            assert np.ptp(hold, axis=0).max() < 0.0001

    if actor == "fleet_one_shadow":

        def fleet(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in (
            "Head",
            "Bell",
            *[f"{b}.{s}" for s in (-1, 1) for b in ("Arm", "Fluke")],
            *[f"Sound.{s}.{j}" for s in (-1, 1) for j in range(3)],
        ):
            assert n in moving, n
            local = np.linalg.inv(fleet(rig.data.bones[n].parent.name)) @ fleet(n)
            assert (
                np.ptp(local[:, [0, 2] if n == "Bell" else [0, 1, 2], 3], axis=0).max()
                < 0.0001
            ), n
        if name == "Attack":
            for s in (-1, 1):
                tip = fleet(f"Fluke.{s}")[:, :3, 3]
                print("Anchor strike", tip[:, 1].argmin(), tip[52])
                assert (
                    tip[:, 1].argmin() == 52
                    and tip[52, 1] < -2.19
                    and s * tip[52, 0] > 0.134
                )
    if actor == "captain_under_keel":

        def keel_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Jaw",
            "Neck",
            "Arm.1",
            "Elbow.-1",
            "Tendril.1",
            "Veil.-1",
            "Hand.1",
        } <= moving
        for s in (-1, 1):
            track = keel_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(track[:, 2]) - 0.112) < 0.0001
                assert (track[:, 2] > 2.9789).sum() >= 24
            else:
                assert np.ptp(track[:, 2]) < 0.0001
            for child, parent in [
                ("Arm", "Chest"),
                ("Hand", "Elbow"),
                ("Tendril", "Head"),
                ("Veil", "Chest"),
            ]:
                a = keel_track(
                    parent if parent in ["Chest", "Head"] else f"{parent}.{s}"
                )
                b = keel_track(f"{child}.{s}")
                assert np.ptp((np.linalg.inv(a) @ b)[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            port = keel_track("Veil.1")[:, :3, 3]
            assert port[:, 1].argmin() == 50 and abs(port[50, 0]) < 0.067

    if actor == "quarantine_bosun":

        def deck(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        seat = np.linalg.inv(deck("Hand.-1")) @ deck("Fluke")
        assert np.ptp(seat, axis=0).max() < 0.0001
        spindle = np.linalg.inv(deck("Chest")) @ deck("Capstan")
        assert np.ptp(spindle[:, :3, 3], axis=0).max() < 0.0001
        if name == "Move":
            left, right = [deck(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.177
            assert min(np.ptp(foot[:, 1, 3]) for foot in [left, right]) > 0.421
            assert min(np.ptp(foot[:, 0, 3]) for foot in [left, right]) > 0.197
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(deck(f"Foot.{s}"), axis=0).max() < 0.0001
            assert np.ptp(spindle[:, :3, :3], axis=0).max() > 1.94
            for i in range(5):
                palm = np.linalg.inv(deck("Capstan")) @ deck(f"Bar.{i}")
                assert np.ptp(palm[:, :3, 3], axis=0).max() < 0.0001
                assert np.ptp(palm[:, :3, :3], axis=0).max() > 0.29
            top = (
                deck("Fluke")
                @ np.linalg.inv(np.array(rig.data.bones["Fluke"].matrix_local))
                @ np.r_[
                    np.array([-0.673, -0.499, 1.846])
                    + 0.762
                    * np.array([-0.241, -0.072, 1])
                    / np.linalg.norm([-0.241, -0.072, 1]),
                    1,
                ]
            )
            assert np.allclose(top[59, :3], [-0.165, -2.032, 1.507], atol=0.001)

    if actor == "signal_mate":
        assert {
            "Jaw",
            "Semaphore.1",
            "Semaphore.-1",
            "Thumb.1",
            "Thumb.-1",
            *(f"Chain.{i}" for i in range(7)),
        } <= moving

        def flag_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(flag_track(f"Forearm.{s}")) @ flag_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = flag_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            rel = np.linalg.inv(flag_track("Chest")) @ flag_track(f"Semaphore.{s}")
            assert np.ptp(rel[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(rel[:, :3, :3], axis=0).max() > 0.09
            if name == "Attack":
                assert abs(rel[49] - rel[22 + s * 6]).max() > 0.651
        for i in range(7):
            rel = np.linalg.inv(flag_track("Root")) @ flag_track(f"Chain.{i}")
            assert np.ptp(rel[:, :3, 3], axis=0).max() < 0.0001
        pulse = np.linalg.norm(flag_track("Shadow")[:, :3, 0], axis=1)
        if name == "Attack":
            assert pulse.argmax() == 49 and pulse.max() > 0.999
        else:
            assert pulse.max() < 0.001

    if actor == "destination_without_land":

        def salt_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in ("Head", *[f"{b}.{i}" for i in range(4) for b in ("Token", "Toll")]):
            assert n in moving, n
            local = np.linalg.inv(
                salt_track(rig.data.bones[n].parent.name)
            ) @ salt_track(n)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
        for s in (-1, 1):
            foot = salt_track(f"Leg.{s}.Foot")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.134
            else:
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Attack":
            thrust = salt_track("Toll.0")[:, 1, 3]
            print("Peak toll:", thrust.argmin(), thrust.min())
            assert thrust.argmin() == 54 and thrust[54] < -1.3, (
                thrust.argmin(),
                thrust[54],
            )
    if actor == "direction_eater":

        def meridian(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Compass",
            "Head",
            "Blade.1",
            "Blade.-1",
            "Digit.1.0",
            "Digit.-1.2",
        } <= moving
        for s in (-1, 1):
            for parent, child in [
                (f"Forearm.{s}", f"Hand.{s}"),
                (f"Hand.{s}", f"Digit.{s}.1"),
                (f"Hock.{s}", f"Foot.{s}"),
            ]:
                local = np.linalg.inv(meridian(parent)) @ meridian(child)
                assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
            if name != "Move":
                assert np.ptp(meridian(f"Foot.{s}")[:, :3, 3], axis=0).max() < 0.0001
        for i in range(24):
            jaw = np.linalg.inv(meridian("Chest")) @ meridian(f"Jaw.{i}")
            assert np.ptp(jaw[:, :3, :3], axis=0).max() > 0.09
        if name == "Attack":
            tip = meridian("Compass")[:, :3, 3]
            assert (
                tip[:, 1].argmin() == 44
                and tip[44, 1] < -2.04
                and abs(tip[44, 0]) < 0.05
            )
    if actor == "keeper_beneath_grate":

        def sluice(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        inv = np.array(rig.data.bones["Gate"].matrix_local) @ np.linalg.inv(
            sluice("Gate")
        )
        token = inv @ sluice("Key")
        streams = [
            (inv @ sluice(f"Cell.{i}.{j}"))[:, 1, 3] for i in range(4) for j in range(4)
        ]
        assert min(np.ptp(row) for row in streams) > 0.048
        for s in (-1, 1):
            trail = np.linalg.inv(sluice("Chest")) @ sluice(f"Tendril.{s}")
            assert np.ptp(trail, axis=0).max() > 0.127
        if name == "Move":
            left, right = [sluice(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.178
            assert min(np.ptp(foot[:, 1, 3]) for foot in [left, right]) > 0.54
        if name == "Attack":
            assert np.allclose(
                token[60, [0, 2], 3] - token[0, [0, 2], 3], [0.278, -0.278], atol=0.001
            )
            assert (
                streams[6][22]
                < min(row[22] for j, row in enumerate(streams) if j != 6) - 0.053
            )
            assert np.ptp(sluice("Foot.1"), axis=0).max() < 0.0001
            assert np.ptp(sluice("Foot.-1"), axis=0).max() < 0.0001
            tip = (
                sluice("Hand.-1")
                @ np.linalg.inv(np.array(rig.data.bones["Hand.-1"].matrix_local))
                @ np.array([-0.870, -0.543, 0.154, 1])
            )
            assert (
                np.allclose(tip[60, :3], [0.318, -2.575, 1.557], atol=0.001)
                and tip[:, 2].min() > 0.39
            )

    if actor == "culvert_bishop":

        def bishop_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Neck",
            "Arm.1",
            "Hand.-1",
            "Halo",
            "Pipe.1",
            "Pipe.-1",
            "Tendril.1",
            "Tendril.-1",
        } <= moving
        for s in (-1, 1):
            hoof = bishop_track(f"Foot.{s}")[:, :3, 3]
            assert abs(hoof[:, 2].min() - 0.161) < 0.0001
            if name == "Move":
                assert abs(np.ptp(hoof[:, 1]) - 0.462) < 0.0001
                assert abs(np.ptp(hoof[:, 2]) - 0.123) < 0.0001
                assert (hoof[:, 2] < 0.1611).sum() >= 24
            else:
                assert np.ptp(hoof, axis=0).max() < 0.0001
            for child, parent in [("Arm", "Chest"), ("Hand", "Elbow")]:
                a = bishop_track(parent if parent == "Chest" else f"{parent}.{s}")
                b = bishop_track(f"{child}.{s}")
                assert np.ptp((np.linalg.inv(a) @ b)[:, :3, 3], axis=0).max() < 0.0001
        # Build centre lines in the rest space of each pipe (both face -Y).
        # Their projected X must remain two distinct currents in three dimensions.
        if name == "Attack":
            waves = []
            for side in [-1, 1]:
                pipe = bishop_track(f"Pipe.{side}")
                assert pipe[:, 1, 3].argmin() == 50
                rest = np.array(rig.data.bones[f"Pipe.{side}"].matrix_local)
                q = np.linspace(0, 1, 61)
                points = np.stack(
                    (
                        side * 0.233 * (1 - 2 * q),
                        side * 0.132 + 0.037 * np.sin(q * 2 * np.pi),
                        2.145
                        - 0.573 * q
                        + 0.041 * np.sin(q * 2 * np.pi * 1.73 + side * 0.71),
                        np.ones_like(q),
                    )
                )
                waves.append((pipe @ np.linalg.inv(rest) @ points)[:, :3, :])
            separation = np.linalg.norm(
                waves[0][:, :, :, None] - waves[1][:, :, None, :], axis=1
            )
            assert separation.min() > 0.083

    if actor == "upstream_widow":

        def ebb(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for parent, child in [
            ("Head", "Veil"),
            ("Veil", "Wake"),
            ("Head", "Tendril.-1"),
            ("Head", "Tendril.1"),
        ]:
            rel = np.linalg.inv(ebb(parent)) @ ebb(child)
            assert np.ptp(rel[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(rel[:, :3, :3], axis=0).max() > 0.07
        if name == "Move":
            for s in [-1, 1]:
                assert np.ptp(ebb(f"Foot.{s}")[:, 2, 3]) > 0.098
        if name == "Attack":
            for s in [-1, 1]:
                feet = ebb(f"Foot.{s}")
                assert np.ptp(feet, axis=0).max() < 0.0001
            bubble = np.array([ebb(f"Word.{i}") for i in range(13)])
            size = np.linalg.norm(bubble[:, :, :3, 0], axis=2)
            assert np.all(np.argmax(size > 0.0692, axis=1) == 34 - 2 * np.arange(13))
            assert np.all(np.argmax(size, axis=1) == 63)
            circle = bubble[:, 63, :2, 3]
            assert np.linalg.norm(circle.mean(axis=0) - [0, -2.211]) < 0.0001
            assert (
                abs(np.linalg.norm(circle - [0, -2.211], axis=1) - 0.689).max() < 0.0001
            )

    if actor == "warehouse_one_body":

        def warehouse(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in ("Head", "Spine", "Lamp", "Prism", "Grip.-1", "Grip.1"):
            assert n in moving, n
            local = np.linalg.inv(warehouse(rig.data.bones[n].parent.name)) @ warehouse(
                n
            )
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
        for s in (-1, 1):
            foot = warehouse(f"Leg.{s}.Foot")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.134
            else:
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Attack":
            thrust = warehouse("Prism")[:, 1, 3]
            print("Peak lamp:", thrust.min())
            assert thrust.argmin() == 56 and thrust[56] < -2, (
                thrust.argmin(),
                thrust[56],
            )
    if actor == "gutter_double":

        def gutter_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Halo",
            "Neck",
            "Arm.1",
            "Elbow.-1",
            "Current.1",
            "Hand.-1",
        } <= moving
        for s in (-1, 1):
            assert np.ptp(gutter_track(f"Foot.{s}")[:, :3, 3], axis=0).max() < 0.0001
            for child, parent in [("Arm", "Chest"), ("Hand", "Elbow")]:
                a = gutter_track(parent if parent == "Chest" else f"{parent}.{s}")
                b = gutter_track(f"{child}.{s}")
                assert np.ptp((np.linalg.inv(a) @ b)[:, :3, 3], axis=0).max() < 0.0001
        for j in range(7):
            z = gutter_track(f"Drop.{j}")[:, 2, 3]
            assert np.ptp(z) > 1.31
        if name == "Attack":
            lead = gutter_track("Hand.-1")[:, :3, 3]
            assert lead[:, 1].argmin() == 50
            assert -1.35 < lead[50, 1] < -1.33 and abs(lead[50, 0]) < 0.13

    if actor == "root_fingerling":

        def root_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Root", "Pod", "Chest", "Head"} <= moving
        for i in range(5):
            chain = ["Chest", f"Finger.{i}", f"Middle.{i}", f"End.{i}", f"Rootlet.{i}"]
            assert set(chain + [f"Scale.{i}"]) <= moving
            for parent, child in zip(chain, chain[1:]):
                local = np.linalg.inv(root_track(parent)) @ root_track(child)
                assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            pod = root_track("Pod")[:, :3, 3]
            assert (
                pod[:, 1].argmin() == 46
                and pod[46, 1] < -1.8
                and abs(pod[46, 0]) < 0.035
            )
            for i in range(5):
                pod_clearance = np.linalg.norm(
                    root_track(f"Scale.{i}")[:, :3, 3] - pod, axis=1
                )
                assert pod_clearance[35] > pod_clearance[46] + 0.02
    if actor == "pallid_sexton":
        assert {
            "Canopy",
            *(f"Coffin.{s}.{i}" for s in (-1, 1) for i in range(2)),
            *(f"Twig.{s}.{i}" for s in (-1, 1) for i in range(4)),
        } <= moving

        def bark_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(bark_track(f"Forearm.{s}")) @ bark_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = bark_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            for i in range(4):
                rel = np.linalg.inv(bark_track(f"Hand.{s}")) @ bark_track(
                    f"Twig.{s}.{i}"
                )
                assert np.ptp(rel[:, :3, 3], axis=0).max() < 0.0001
                assert np.ptp(rel[:, :3, :3], axis=0).max() > (
                    0.04 if name == "Move" else 0.2
                )
        for j in range(4):
            pulse = np.linalg.norm(bark_track(f"Grave.{j}")[:, :3, 0], axis=1)
            if name == "Attack":
                assert pulse.argmax() == 19 + j * 10 and pulse.max() > 0.999
            else:
                assert pulse.max() < 0.001

    if actor == "plumb_line_butcher":

        def plumb(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        cord = plumb("Cord")
        bob = plumb("Bob")
        assert (
            np.max(
                np.abs(
                    cord[:, :3, 3]
                    + cord[:, :3, 1] * (0.994**2 + 0.056**2) ** 0.5
                    - bob[:, :3, 3]
                )
            )
            < 0.0001
        )
        floor = bob[:, :3, 3] + bob[:, :3, 1] * 0.324
        if name == "Attack":
            assert np.argmin(floor[:, 2]) == 58
            assert np.linalg.norm(floor[58] - [0.181, -2.235, 0.001]) < 0.0001
            assert max(floor[:, 0]) > 0.83 and np.max(floor[:, 2]) > 1.0
            for s in [-1, 1]:
                door = np.linalg.inv(plumb("Chest")) @ plumb(f"Meter.{s}")
                assert np.ptp(door[:, :3, :3], axis=0).max() > 0.49
                assert np.ptp(door[:, :3, 3], axis=0).max() < 0.0001
        else:
            assert np.min(floor[:, 2]) > 0.05

    if actor == "tally_corpse":

        def tally(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            grip = np.linalg.inv(tally(f"Hand.{s}")) @ tally(f"Marker.{s}")
            assert np.ptp(grip, axis=0).max() < 0.0001
        suspended = np.linalg.norm(
            tally("Arm.1")[:, :3, 3] - tally("Block")[:, :3, 3], axis=1
        )
        assert suspended.min() > 0.305 and suspended.max() < 0.419
        if name == "Move":
            left, right = [tally(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.132
            assert np.ptp(left[:, 1, 3]) > 0.399 and np.ptp(right[:, 1, 3]) > 0.399
            assert (
                min(np.ptp(foot[:, 1, 3]) for foot in [left[:42], right[:42]]) < 0.351
            )
        if name == "Attack":
            for i, f in enumerate([17, 28, 39, 50, 76]):
                local = np.linalg.inv(tally("Chest")) @ tally(f"Hash.{i}")
                assert np.linalg.norm(local[f, :3, 3] - local[0, :3, 3]) > 0.041
            for s in (-1, 1):
                assert np.ptp(tally(f"Foot.{s}"), axis=0).max() < 0.0001
                tip = (
                    tally(f"Marker.{s}")
                    @ np.linalg.inv(
                        np.array(rig.data.bones[f"Marker.{s}"].matrix_local)
                    )
                    @ np.array(
                        [-0.437, -0.355, 0.531, 1]
                        if s < 0
                        else [0.692, -0.225, 0.606, 1]
                    )
                )
                assert np.allclose(
                    tip[76, :3],
                    [-0.245, -1.554, 1.485] if s < 0 else [-0.120, -2.092, 1.317],
                    atol=0.001,
                )

    if actor == "nave_resonator":

        def chime(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in ("Head", "Bell", "Arm.-1", "Arm.1"):
            assert n in moving
            local = np.linalg.inv(chime(rig.data.bones[n].parent.name)) @ chime(n)
            if n == "Bell":
                assert np.ptp(local[:, [0, 1], 3], axis=0).max() < 0.0001
            else:
                assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            thrust = chime("Bell")[:, 1, 3]
            assert thrust.argmin() == 52 and thrust[52] < -1.78, (
                thrust.argmin(),
                thrust[52],
            )
    if actor == "voice_assessor":

        def resonator(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Blue", "Fringe.-1", "Fringe.1", "Toll.1", "Panel.1"} <= moving
        for s in (-1, 1):
            for parent, child in [
                (f"Forearm.{s}", f"Hand.{s}"),
                (f"Hand.{s}", f"Fringe.{s}"),
            ]:
                local = np.linalg.inv(resonator(parent)) @ resonator(child)
                assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
            if name != "Move":
                assert np.ptp(resonator(f"Foot.{s}")[:, :3, 3], axis=0).max() < 0.0001
        for i in range(6):
            for j in range(4):
                assert f"Pipe.{i}.{j}" in moving
                parent = "Head" if not j else f"Pipe.{i}.{j-1}"
                local = np.linalg.inv(resonator(parent)) @ resonator(f"Pipe.{i}.{j}")
                assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            pulse = resonator("Blue")[:, :3, 3]
            assert (
                pulse[:, 1].argmin() == 48
                and pulse[48, 1] < -2.08
                and abs(pulse[48, 0]) < 0.105
            )
    if actor == "last_outrider":

        def outrider_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Bell",
            "Saddle",
            "Head",
            "Tail",
            "Veil.1",
            "Veil.-1",
            "Stirrup.1",
            "Stirrup.-1",
        } <= moving
        for j in range(4):
            disk = outrider_track(f"Clock.{j}")
            assert abs(disk[:, :2, 1]).max() < 0.0001
            assert np.ptp(disk[:, 2, 3]) < 0.0001
            if name == "Attack":
                r = np.linalg.norm(disk[:, :3, 0], axis=-1)
                assert r[50] < 0.7 and r[0] > 0.97
        for part in ("Fore", "Hind"):
            for s in (-1, 1):
                hoof = outrider_track(f"{part}.{s}.Foot")[:, :3, 3]
                assert abs(hoof[:, 2].min() - 0.146) < 0.0001
                if name == "Move":
                    contact = hoof[:, 2] < 0.14601
                    assert 23 <= contact.sum() <= 28
                    travel = np.diff(hoof[:, 1])[contact[1:] & contact[:-1]]
                    assert abs(travel - 0.556 / (0.52 * 48)).max() < 0.001
                elif part == "Hind":
                    assert np.ptp(hoof, axis=0).max() < 0.0001
        if name == "Attack":
            lead = outrider_track("Fore.-1.Foot")[:, :3, 3]
            assert (
                lead[:, 1].argmin() == 50
                and abs(lead[50, 0]) < 0.06
                and lead[50, 1] < -2.15
            )

    if actor == "route_surgeon":
        assert {
            "Index",
            "Shank",
            "Lantern",
            "Skirt.1",
            "Skirt.-1",
            "Spur.1",
            "Spur.-1",
            *(f"Thread.{i}" for i in range(11)),
        } <= moving

        def route_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(route_track(f"Forearm.{s}")) @ route_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = route_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
        handle = np.linalg.inv(route_track("Hand.-1")) @ route_track("Shears")
        assert abs(handle - handle[0]).max() < 0.0001
        hinge = np.linalg.inv(route_track("Shears")) @ route_track("Shank")
        assert np.ptp(hinge[:, :3, 3], axis=0).max() < 0.0001
        assert np.ptp(hinge[:, :3, :3], axis=0).max() > 0.042
        if name == "Attack":
            path = np.stack([route_track(f"Thread.{j}")[:, :3, 3] for j in range(11)])
            assert path[0, :, 1].argmin() == 49
            assert path[10, :, 1].argmin() == 49
            assert abs(hinge[38] - hinge[49]).max() > 0.313
            pivot = route_track("Shears")[49, :3, 3]
            assert abs(np.linalg.norm(path[5, 49] - pivot) - 0.278) < 0.0001

    if actor == "wax_driver":

        def road(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        joint = np.linalg.inv(road("Yoke")) @ road("Board")
        assert np.ptp(joint[:, :3, 3], axis=0).max() < 0.0001
        assert np.ptp(joint[:, :3, :3], axis=0).max() > 0.11
        if name == "Move":
            left, right = [road(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.129
            assert np.ptp(left[:, 1, 3]) > 0.392 and np.ptp(right[:, 1, 3]) > 0.392
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(road(f"Foot.{s}"), axis=0).max() < 0.0001
            assert np.allclose(
                road("Board")[[32, 51], :3, 3],
                [[0.391, -1.513, 0.703], [-0.16, -2.347, 0.425]],
                atol=0.001,
            )

    if actor == "night_physician":

        def clinic(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            grip = clinic(f"Hand.{s}")[:, :3, 3]
            rope = clinic(f"Cord.{0 if s<0 else 32}")[:, :3, 3]
            assert abs(rope - grip).max() < 0.0001
            if name == "Move":
                assert np.ptp(clinic(f"Foot.{s}")[:, 2, 3]) > 0.07
            if name == "Attack":
                foot = clinic(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Attack":
            ring = np.array([clinic(f"Cord.{j}")[:, :3, 3] for j in range(4, 29)])
            assert abs(ring[0, 57] - ring[-1, 57]).max() < 0.0001
            assert np.argmin(np.linalg.norm(ring[0] - ring[-1], axis=1)) == 57
            assert abs(ring[:, 57, 2] - 0.052).max() < 0.0001
            assert (
                abs(np.linalg.norm(ring[:, 57, :2] - [0, -2.047], axis=1) - 0.742).max()
                < 0.0001
            )
            assert abs(ring[:-1, 57, :2].mean(axis=0) - [0, -2.047]).max() < 0.0001

    if actor == "urn_moth":

        def urn_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in (
            "Head",
            "Jaw",
            *[f"Trail.{j}" for j in range(8)],
            *[f"{part}.{s}" for part in ("Wing", "Wake", "Whisker") for s in (-1, 1)],
        ):
            assert n in moving
            local = np.linalg.inv(urn_track(rig.data.bones[n].parent.name)) @ urn_track(
                n
            )
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            for s in (-1, 1):
                arc = urn_track(f"Wake.{s}")[:, :3, 3]
                assert (
                    arc[:, 1].argmin() == 53
                    and arc[53, 1] < -1.77
                    and 0.56 < s * arc[53, 0] < 0.72
                )
    if actor == "comma_blade":

        def clause_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Wake", "Pennon.1", "Pennon.-1", "Ray.1.2", "Tip.-1.3"} <= moving
        for s in (-1, 1):
            for parent, child in [
                (f"Forearm.{s}", f"Hand.{s}"),
                (f"Shin.{s}", f"Pennon.{s}"),
                (f"Ray.{s}.2", f"Tip.{s}.2"),
            ]:
                local = np.linalg.inv(clause_track(parent)) @ clause_track(child)
                assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
            if name != "Move":
                assert (
                    np.ptp(clause_track(f"Foot.{s}")[:, :3, 3], axis=0).max() < 0.0001
                )
        elbow = clause_track("Forearm.-1")
        arc = clause_track("Wake")
        assert np.linalg.norm(elbow[:, :3, 3] - arc[:, :3, 3], axis=1).max() < 0.0001
        if name == "Attack":
            assert np.ptp(arc[:, :3, :3], axis=0).max() > 1.28
    if actor == "dust_novice":

        def ash(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            assert (
                abs(ash(f"Hand.{s}")[:, :3, 3] - ash(f"Sleeve.{s}")[:, :3, 3]).max()
                < 0.0001
            )
            if name == "Attack":
                for n in ["Collar", "Elbow", "Cuff", "Belt", "Knee", "Heel"]:
                    r = np.linalg.norm(ash(f"{n}.{s}")[:, :3, 0], axis=1)
                    assert np.max(r[32:56]) < 0.743 and r[0] > 0.99
                foot = ash(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
            if name == "Move":
                assert np.ptp(ash(f"Foot.{s}")[:, 2, 3]) > 0.119
        if name == "Attack":
            mark = ash("Print")[:, :3, 3]
            assert (
                np.argmin(mark[:, 1]) == 56
                and np.linalg.norm(mark[56] - [-0.231, -2.213, 1.147]) < 0.001
            )

    if actor == "fog_loaner":
        assert {
            "Debtor",
            "Skirt.-1",
            "Skirt.1",
            *(f"Cord.{s}.{i}" for s in [-1, 1] for i in range(3)),
        } <= moving

        def loan_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(loan_track(f"Forearm.{s}")) @ loan_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = loan_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            for i in range(3):
                rel = np.linalg.inv(loan_track(f"Hand.{s}")) @ loan_track(
                    f"Cord.{s}.{i}"
                )
                assert np.ptp(rel[:, :3, 3], axis=0).max() < 0.0001
                assert np.ptp(rel[:, :3, :3], axis=0).max() > 0.046
        pulse = np.linalg.norm(loan_track("Reclaim")[:, :3, 0], axis=1)
        if name == "Attack":
            assert pulse.argmax() == 49 and pulse[49] > 0.999
        else:
            assert pulse.max() < 0.001
        debtor = np.linalg.inv(loan_track("Chest")) @ loan_track("Debtor")
        assert np.ptp(debtor[:, :3, 3], axis=0).max() > 0.028
        if name == "Attack":
            assert np.linalg.norm(debtor[49, :3, 3] - debtor[0, :3, 3]) > 0.135

    if actor == "receipt_soldier":

        def receipt_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Staff",
            "Crown",
            "Stub",
            "Counter",
            "Two",
            "Three",
            "Case",
            "Back",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(receipt_track(parent)) @ receipt_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = receipt_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.384) < 0.001
                assert 0.078 < np.ptp(foot[:, 2]) < 0.08
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.-1", "Staff")
        pinned("Staff", "Crown")
        pinned("Hand.1", "Case")
        for j in ["Counter", "Two", "Three"]:
            pinned("Case", j)
        if name == "Attack":
            nose = receipt_track("Crown")[:, :3, 3]
            assert nose[:, 1].argmin() == 50 and abs(nose[50, 0]) < 0.006
            assert -1.84 < nose[50, 1] < -1.83 and 1.30 < nose[50, 2] < 1.31
            # Measure each exposed numeral relative to the swinging case.
            for leaf, frames_up in [
                ("Three", [False, True, True, False]),
                ("Two", [False, False, True, False]),
                ("Counter", [False] * 4),
            ]:
                relative = np.linalg.inv(receipt_track("Case")) @ receipt_track(leaf)
                assert list(relative[[0, 25, 50, 80], 1, 1] < 0) == frames_up

    if actor == "redaction_warden":

        def hush(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert (
            np.ptp(np.linalg.inv(hush("Hand.-1")) @ hush("Seal"), axis=0).max() < 0.0001
        )
        if name == "Move":
            left, right = [hush(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.13
            assert np.ptp(left[:, 1, 3]) > 0.397 and np.ptp(right[:, 1, 3]) > 0.397
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(hush(f"Foot.{s}"), axis=0).max() < 0.0001
            assert np.allclose(
                hush("Seal")[36, :3, 3], [-0.596, -0.567, 1.780], atol=0.001
            )
            assert np.allclose(
                hush("Hand.1")[54, :3, 3], [-0.035, -1.106, 1.419], atol=0.001
            )
            gap = np.linalg.norm(
                hush("Head")[:, :3, 3] - hush("Jaw.-1")[:, :3, 3], axis=1
            )
            assert gap[36] - gap[54] > 0.131

    if actor == "coral_reeve":

        def vote(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert "Valve.7.0" not in first
        for j in range(7):
            base = np.linalg.inv(vote(f"Polyp.{j}"))
            for i in range(4):
                petal = base @ vote(f"Valve.{j}.{i}")
                assert np.ptp(petal[:, :3, 3], axis=0).max() < 0.0001
                if name == "Attack":
                    diff = np.linalg.norm(
                        petal[:, :3, :3] - petal[0, :3, :3], axis=(1, 2)
                    )
                    assert np.max(diff) > 1.046
                    assert 7 + 5 * j <= np.flatnonzero(diff > 0.634)[0] <= 10 + 5 * j
        feet = np.array([vote(f"Foot.{i}") for i in range(8)])
        if name == "Move":
            assert np.min(np.ptp(feet[:, :, 2, 3], axis=1)) > 0.092
            assert np.min((feet[:, :, 2, 3] < 0.061).sum(axis=0)) >= 4
        if name == "Attack":
            assert abs(feet - feet[:, 0:1]).max() < 0.0001
            bolt = vote("Verdict")[:, :3, 3]
            assert np.argmin(bolt[:, 1]) == 68
            assert np.linalg.norm(bolt[68] - [0, -2.376, 1.091]) < 0.001

    if actor == "reefwife_karra":
        assert {"Heart", "Head", "Jaw"} <= moving

        def reef_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            for n in [
                f"Reef.{s}",
                f"Fin.{s}",
                f"Train.{s}",
                f"Palm.{s}",
                *[f"Finger.{s}.{j}" for j in range(5)],
            ]:
                assert n in moving
                local = np.linalg.inv(
                    reef_track(rig.data.bones[n].parent.name)
                ) @ reef_track(n)
                assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
            fore = reef_track(f"Forearm.{s}")
            hand = reef_track(f"Hand.{s}")
            grip = (np.linalg.inv(fore) @ hand)[:, :3, 3]
            assert abs(grip - grip[0]).max() < 0.0001
            if name == "Attack":
                foot = reef_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
                tip = (reef_track(f"Finger.{s}.2") @ np.array([0, 0.266, 0, 1]))[:, :3]
                assert (
                    tip[:, 1].argmin() == 54
                    and tip[54, 1] < -1.22
                    and 0.17 < s * tip[54, 0] < 0.31
                )
    if actor == "undertow_harpooner":

        def tide_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Bar",
            "Lure",
            "Shell",
            "Keel",
            "Knot.1",
            "Knot.-1",
            "Reef.1",
            "Reef.-1",
        } <= moving

        def tide_lock(parent, child):
            local = np.linalg.inv(tide_track(parent)) @ tide_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4, (name, parent, child)

        for s in [-1, 1]:
            tide_lock(f"Forearm.{s}", f"Hand.{s}")
            tide_lock("Bar", f"Hand.{s}")
            tide_lock("Bar", f"Knot.{s}")
            tide_lock("Head", f"Reef.{s}")
            tide_lock("Chest", f"Fin.{s}")
            tide_lock(f"Shin.{s}", f"Foot.{s}")
        for j in range(5):
            tide_lock("Bar" if j == 0 else f"Current.{j-1}", f"Current.{j}")
        tide_lock("Current.3", "Lure")
        if name == "Attack":
            tongue = tide_track("Current.3")[:, :3, 3]
            assert tongue[:, 1].argmin() == 50 and abs(tongue[50, 0]) < 0.018
            assert tongue[50, 1] < -2.162 and 1.66 < tongue[50, 2] < 1.689
            assert tongue[31, 2] > 2.223

    if actor == "lantern_gilled_raider":

        def reef_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Jaw", "Sail", "Mantle.1", "Hand.1", "Ray.1.2", "Tip.-1.3"} <= moving
        for s in (-1, 1):
            for parent, child in [
                (f"Forearm.{s}", f"Hand.{s}"),
                ("Head", "Jaw"),
                (f"Ray.{s}.2", f"Tip.{s}.2"),
            ]:
                local = np.linalg.inv(reef_track(parent)) @ reef_track(child)
                assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
            if name != "Move":
                assert np.ptp(reef_track(f"Foot.{s}")[:, :3, 3], axis=0).max() < 0.0001
            for i in range(5):
                rib = np.linalg.inv(reef_track("Chest")) @ reef_track(f"Gill.{s}.{i}")
                assert np.ptp(rib[:, :3, :3], axis=0).max() > 0.11
        if name == "Attack":
            foam = (np.linalg.inv(reef_track("Hand.1")) @ reef_track("Tide.1"))[
                :, :3, 3
            ]
            assert np.linalg.norm(foam[39] - foam[0]) > 0.053
            palm = reef_track("Hand.1")[39, :3, 3]
            assert abs(palm[0]) < 0.04 and palm[1] < -1.24 and 1.04 < palm[2] < 1.1
    if actor == "moonless_netling":
        assert {
            "Chest",
            "Jaw",
            "Tail",
            "Lantern",
            "Gill.1",
            "Gill.-1",
            "Kelp.1",
            "Kelp.-1",
            *(f"Net.{j}" for j in range(28)),
        } <= moving

        def tide_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            knot = tide_track("Net.0" if s < 0 else "Net.6")
            grip = np.linalg.inv(tide_track(f"Hand.{s}")) @ knot
            assert np.ptp(grip[:, :3, 3], axis=0).max() < 0.0001
            forearm = np.linalg.inv(tide_track(f"Forearm.{s}")) @ tide_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = tide_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.144 and np.ptp(foot[:, 1, 3]) > 0.369
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
        web = np.stack([tide_track(f"Net.{j}")[:, :3, 3] for j in range(28)]).reshape(
            4, 7, -1, 3
        )
        assert np.diff(web[:, :, :, 0], axis=1).min() > 0.021
        if name == "Attack":
            tip = web[-1, :, :, 1].min(axis=0)
            assert tip.argmin() == 49 and 3.244 < -tip[49] < 3.246

    if actor == "latitude_abductor":

        def latitude(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            grip = np.linalg.inv(latitude("Mirror")) @ latitude(f"Hand.{s}")
            assert np.ptp(grip, axis=0).max() < 0.0001
        if name == "Move":
            left, right = [latitude(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.128
            assert np.ptp(left[:, 1, 3]) > 0.362 and np.ptp(right[:, 1, 3]) > 0.362
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(latitude(f"Foot.{s}"), axis=0).max() < 0.0001
            for band in ("Head", "Cape", "Chest", "Pleats"):
                assert np.ptp(latitude(band)[:, 0, 3]) > 0.41
            for band, frame, x in [
                ("Head", 29, -0.408),
                ("Cape", 48, 0.402),
                ("Mirror", 67, -0.035),
            ]:
                assert abs(latitude(band)[frame, 0, 3] - x) < 0.001

    if actor == "saint_of_closed_mirrors":
        assert {
            "Head",
            "Halo",
            "Jaw",
            "Mirror.-1",
            "Mirror.1",
            "Ray.1",
            "Ray.-1",
        } <= moving

        def glass_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for n in ("Halo", "Jaw", "Mirror.-1", "Mirror.1", "Ray.1", "Ray.-1"):
            local = np.linalg.inv(glass_track("Head")) @ glass_track(n)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
            if name == "Attack" and (n.startswith("Mirror") or n == "Jaw"):
                turn = np.trace(local[0, :3, :3].T @ local[54, :3, :3])
                assert turn < -0.1, (n, turn)
        if name == "Attack":
            for side in (-1, 1):
                foot = glass_track(f"Foot.{side}")
                assert abs(foot - foot[0]).max() < 0.0001
    if actor == "eastward_witness":

        def salt(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        hinge = np.linalg.inv(salt("Head")) @ salt("Mirror")
        assert np.ptp(hinge[:, :3, 3], axis=0).max() < 0.0001
        assert np.ptp(hinge[:, :3, :3], axis=0).max() > 0.13
        iris = salt("Witness")
        if name == "Attack":
            assert np.argmin(iris[:, 1, 3]) == 54
            assert np.linalg.norm(iris[54, :3, 3] - [0.42, -2.152, 1.174]) < 0.0001
            assert np.linalg.norm(iris[54, :3, :3] - iris[0, :3, :3]) > 1
        else:
            assert np.max(np.abs(iris[:, :3, 3] - salt("Mirror")[:, :3, 3])) < 0.0001
        if name == "Move":
            for s in [-1, 1]:
                assert np.ptp(salt(f"Foot.{s}")[:, 2, 3]) > 0.114

    if actor == "caravan_of_one":
        assert {
            "Cowl",
            "Staff",
            "Yoke",
            "Cape.1",
            "Cape.-1",
            "Skirt.-1",
            "Skirt.1",
            "Chain.1",
            "Chain.-1",
            *(f"Pack.{j}" for j in range(7)),
        } <= moving

        def waste_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        grip = np.linalg.inv(waste_track("Hand.-1")) @ waste_track("Staff")
        assert abs(grip - grip[0]).max() < 0.0001
        for s in (-1, 1):
            forearm = np.linalg.inv(waste_track(f"Forearm.{s}")) @ waste_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = waste_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
        for i in range(7):
            rel = np.linalg.inv(waste_track("Yoke")) @ waste_track(f"Pack.{i}")
            assert np.ptp(rel[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(rel[:, :3, :3], axis=0).max() > 0.063
        pulse = np.linalg.norm(waste_track("Manifest")[:, :3, 0], axis=1)
        if name == "Attack":
            assert pulse.argmax() == 49 and pulse[49] > 0.999
        else:
            assert pulse.max() < 0.001

    if actor == "brine_oracle":

        def oracle_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for i in range(3):
            track = np.linalg.inv(oracle_track(f"Ghost.{i}")) @ oracle_track(
                f"Vision.{i}"
            )
            assert np.ptp(track[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(track[:, :3, :3], axis=0).max() > 0.21
        if name == "Move":
            left, right = [oracle_track(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.129
            assert np.ptp(left[:, 1, 3]) > 0.362 and np.ptp(right[:, 1, 3]) > 0.362
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(oracle_track(f"Foot.{s}"), axis=0).max() < 0.0001
            for i, f in enumerate([34, 53, 72]):
                assert np.allclose(
                    oracle_track(f"Ghost.{i}")[f, :3, 3],
                    [[-0.529, 0.529, 0][i], -1.762, 1.216],
                    atol=0.001,
                )

    if actor == "sealed_mirror_bearer":

        def mirror_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Mirror",
            "Train.-1",
            "Train.1",
            "Hand.1",
            "Ray.1.2",
            "Tip.-1.3",
        } <= moving
        for s in (-1, 1):
            for parent, child in [
                (f"Forearm.{s}", f"Hand.{s}"),
                (f"Forearm.{s}", f"Train.{s}"),
                (f"Ray.{s}.2", f"Tip.{s}.2"),
            ]:
                local = np.linalg.inv(mirror_track(parent)) @ mirror_track(child)
                assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
            if name != "Move":
                assert (
                    np.ptp(mirror_track(f"Foot.{s}")[:, :3, 3], axis=0).max() < 0.0001
                )
        if name == "Attack":
            mirror = mirror_track("Mirror")
            for j in (-1, 1):
                for s in (-1, 1):
                    seal = (np.linalg.inv(mirror) @ mirror_track(f"Seal.{s}.{j}"))[
                        :, :3, 3
                    ]
                    assert np.linalg.norm(seal[33] - seal[0]) > 0.054
                    assert np.linalg.norm(seal[67] - seal[0]) < 0.001
            palm = mirror_track("Reflection")[:, :3, 3]
            assert (
                palm[:, 1].argmin() == 43
                and abs(palm[43, 0]) < 0.081
                and palm[43, 1] < -2.25
            )
    if actor == "salt_veil_strider":

        def salt_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Tip.-1",
            "Tip.1",
            "Salt.1",
            "Salt.-1",
            "Head",
            "Scarf",
            "Chain",
            "Clasp.1",
            "Clasp.-1",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(salt_track(parent)) @ salt_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = salt_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.384) < 0.001
                assert 0.078 < np.ptp(foot[:, 2]) < 0.08
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
            pinned(f"Hand.{s}", f"Tip.{s}")
            pinned("Chest", f"Clasp.{s}")
            pinned("Chest", f"Salt.{s}")
            for j in range(4):
                pinned(f"Train{j}.{s}", f"Torn{j}.{s}")
        if name == "Attack":
            left, right = (salt_track(f"Tip.{s}")[:, :3, 3] for s in [-1, 1])
            assert left[:, 1].argmin() == right[:, 1].argmin() == 50
            assert (
                abs(left[50, 2] - right[50, 2]) < 0.0001
                and abs(left[50, 0] + right[50, 0]) < 0.0001
            )
            assert (
                left[50, 1] < -1.193 and left[50, 0] < -0.802 and right[50, 0] > 0.802
            )

    if actor == "the_borrowed_saint":

        def saint_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Spine", "Head", "Jaw"} <= moving
        for k in range(1, 5):
            for s in (-k, k):
                for prefix in ("Arm", "Mandible", "Tablet"):
                    joint = f"{prefix}.{s}"
                    assert joint in moving
                    parent = rig.data.bones[joint].parent.name
                    local = np.linalg.inv(saint_track(parent)) @ saint_track(joint)
                    assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
                if name == "Attack":
                    tablet = saint_track(f"Tablet.{s}")
                    assert (
                        52 <= tablet[:, 1, 3].argmin() <= 55
                        and tablet[53, 1, 3] < -1.501
                        and np.trace(tablet[0, :3, :3].T @ tablet[53, :3, :3]) < 0
                    )
    if actor == "crypt_assembler":

        def scale(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            balance = np.linalg.inv(scale(f"Boom.{s}")) @ scale(f"Tray.{s}")
            assert np.ptp(balance[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(balance[:, :3, :3], axis=0).max() > 0.1
        piles = np.linalg.inv(scale("Scoop")) @ scale("Sieve")
        assert np.ptp(piles[:, :3, 3], axis=0).max() < 0.0001
        feet = np.array([scale(f"Foot.{i}") for i in range(6)])
        if name == "Move":
            assert np.min(np.ptp(feet[:, :, 2, 3], axis=1)) > 0.11
            assert np.min((feet[:, :, 2, 3] < 0.052).sum(axis=0)) >= 3
        if name == "Attack":
            assert abs(feet - feet[:, 0:1]).max() < 0.0001
            for j in range(7):
                chunk = scale(f"Lot.{j}")[:, :3, 3]
                assert (
                    np.argmin(chunk[:, 1]) == 59 and abs(chunk[59, 1] + 2.411) < 0.0002
                )

        # Sweep the two leg segments against each basket's local envelope.
        joints = np.array(
            [
                [scale(f"{k}.{j}")[:, :3, 3] for k in ("Leg", "Shin", "Foot")]
                for j in range(6)
            ]
        )
        for s in (-1, 1):
            tray = np.linalg.inv(scale(f"Tray.{s}"))
            for t in np.linspace(0, 1, 13):
                points = (1 - t) * joints[:, :-1] + t * joints[:, 1:]
                local = (
                    np.einsum("fij,abfj->abfi", tray[:, :3, :3], points)
                    + tray[:, :3, 3]
                )
                radial = np.linalg.norm(local[:, :, :, [0, 2]], axis=-1) - 0.356
                height = 0.362 - local[:, :, :, 1]
                assert (
                    np.maximum(radial, np.maximum(-height, height - 0.241)).min() > 0.07
                ), (name, s)

    if actor == "choirmaster_without_lungs":
        assert {
            "Chest",
            "Jaw",
            "Tail",
            "Baton",
            "Arm.1",
            "Forearm.1",
            *(f"Choir.{j}" for j in range(4)),
            *(f"Song.{j}" for j in range(4)),
            *(f"Pennant.{j}" for j in range(1, 7)),
        } <= moving

        def song_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        grip = np.linalg.inv(song_track("Hand.1")) @ song_track("Baton")
        assert abs(grip - grip[0]).max() < 0.0001
        elbow = np.linalg.inv(song_track("Forearm.1")) @ song_track("Hand.1")
        assert np.ptp(elbow[:, :3, 3], axis=0).max() < 0.0001
        for i in range(4):
            orbit = song_track(f"Choir.{i}") - song_track("Root")
            assert np.ptp(orbit[:, 1, 3]) > 0.125
        pulse = np.linalg.norm(song_track("Notes")[:, :3, 0], axis=1)
        if name == "Attack":
            assert pulse.argmax() == 49 and pulse[49] > 0.999
        else:
            assert pulse.max() < 0.001

    if actor == "inkless_lector":

        def lector_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Leaf.1", "Leaf.-1", "Hand.1", "Ray.1.2", "Tip.-1.3"} <= moving
        for s in (-1, 1):
            for parent, child in [
                (f"Forearm.{s}", f"Hand.{s}"),
                (f"Forearm.{s}", f"Leaf.{s}"),
                (f"Ray.{s}.2", f"Tip.{s}.2"),
            ]:
                local = np.linalg.inv(lector_track(parent)) @ lector_track(child)
                assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
            if name != "Move":
                assert (
                    np.ptp(lector_track(f"Foot.{s}")[:, :3, 3], axis=0).max() < 0.0001
                )
        if name == "Attack":
            palm = lector_track("Hand.1")
            raised = [
                (np.linalg.inv(palm) @ lector_track(f"Verse.{i}"))[:, :3, 3]
                for i in range(7)
            ]
            assert np.linalg.norm(raised[0][46] - raised[0][0]) > 0.045
            assert np.linalg.norm(raised[6][17] - raised[6][0]) < 0.001
            tip = lector_track("Tip.1.2")
            far = tip[:, :3, 3] + tip[:, :3, 1] * 0.068
            assert (
                far[:, 1].argmin() == 46
                and abs(far[46, 0]) < 0.13
                and far[46, 1] < -1.23
            )
    if actor == "exact_word_adept":

        def vow(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for i in (-1, 0, 1):
            track = np.linalg.inv(vow("Root")) @ vow(f"Tablet.{i}")
            assert np.ptp(track[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(track[:, :3, :3], axis=0).max() > 0.101
        if name == "Move":
            left, right = [vow(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.129
            assert np.ptp(left[:, 1, 3]) > 0.379 and np.ptp(right[:, 1, 3]) > 0.379
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(vow(f"Foot.{s}"), axis=0).max() < 0.0001
                assert (
                    np.ptp(np.linalg.inv(vow("Head")) @ vow(f"Veil.{s}"), axis=0).max()
                    > 0.382
                )
            assert (
                np.ptp(np.linalg.inv(vow("Head")) @ vow("Word"), axis=0).max() > 0.811
            )
            assert np.allclose(
                vow("Hand.1")[46, :3, 3], [0.373, -1.048, 1.676], atol=0.001
            )
            assert np.allclose(
                vow("Hand.-1")[46, :3, 3], [-0.304, -0.84, 1.676], atol=0.001
            )
            assert np.allclose(
                vow("Word")[46, :3, 3], [0.002, -0.568, 2.097], atol=0.001
            )

    if actor == "hush_monk":

        def echo_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Loop",
            "Rib0",
            "Rib1",
            "Rib2",
            "Stole.-1",
            "Stole.1",
            "Bow.-1",
            "Bow.1",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(echo_track(parent)) @ echo_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = echo_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.384) < 0.001
                assert 0.078 < np.ptp(foot[:, 2]) < 0.08
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
            pinned(f"Hand.{s}", f"Thumb.{s}")
            pinned(f"Arm.{s}", f"End.{s}")
            for j in range(4):
                pinned(f"Hand.{s}", f"Digit{j}.{s}")
        for j in range(3):
            # Each floating rib pulses independently along the local forward axis.
            local = np.linalg.inv(echo_track("Chest")) @ echo_track(f"Rib{j}")
            span = np.ptp(local[:, :3, 3], axis=0)
            assert 0.026 < np.linalg.norm(span) < 0.209
            assert np.ptp(local[:, 0, 3]) < 0.001
        if name == "Attack":
            palm = echo_track("Hand.-1")[:, :3, 3]
            other = echo_track("Hand.1")[:, :3, 3]
            assert palm[:, 1].argmin() == 50 and abs(palm[50, 0]) < 0.048
            assert palm[50, 1] < -1.27 and 1.397 < palm[50, 2] < 1.433
            assert 25 <= other[:, 1].argmin() <= 34

    if actor == "slag_foreman":
        assert {
            "Dial",
            "Clamp.-1",
            "Clamp.1",
            "Tongs.-1",
            "Tongs.1",
            *[f"Tile.{i}" for i in range(12)],
        } <= moving

        def slag_track(b):
            return np.array([f[b] for f in frames]).reshape(-1, 4, 4)

        for parent, child in [
            ("Hand.1", "Clamp.1"),
            ("Hand.-1", "Clamp.-1"),
            ("Clamp.-1", "Tongs.-1"),
            ("Clamp.-1", "Tongs.1"),
        ] + [("Dial", f"Tile.{j}") for j in range(12)]:
            pin = np.linalg.inv(slag_track(parent)) @ slag_track(child)
            assert abs(pin[:, :3, 3] - pin[0, :3, 3]).max() < 0.0001
        for s in (-1, 1):
            fore = slag_track(f"Forearm.{s}")
            hand = slag_track(f"Hand.{s}")
            hold = (np.linalg.inv(fore) @ hand)[:, :3, 3]
            assert abs(hold - hold[0]).max() < 0.0001
        if name == "Attack":
            for s in (-1, 1):
                foot = slag_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
                tip = (slag_track(f"Clamp.{s}") @ np.array([0, 0.55, 0, 1]))[:, :3]
                assert (
                    tip[:, 1].argmin() == 54
                    and tip[54, 1] < -1.31
                    and 0.50 < s * tip[54, 0] < 0.63
                )
            dial = slag_track("Dial")[54, :3, 3]
            cool = slag_track("Tile.2")[54, :3, 3]
            assert abs(cool[0] - dial[0]) < 0.001 and cool[2] - dial[2] > 0.78
    if actor == "furnace_shield_guard":

        def foundry(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        brace = np.linalg.inv(foundry("Hand.1")) @ foundry("Bastion")
        assert abs(brace - brace[0]).max() < 0.0001
        for j in range(3):
            for item in ["Gate", "Latch"]:
                hinge = np.linalg.inv(foundry("Bastion")) @ foundry(f"{item}.{j}")
                assert abs(hinge[:, :3, 3] - hinge[0, :3, 3]).max() < 0.0001
                if name == "Attack":
                    shift = np.linalg.norm(
                        hinge[:, :3, :3] - hinge[0, :3, :3], axis=(1, 2)
                    )
                    start = np.flatnonzero(shift > 0.87)[0]
                    if item == "Latch":
                        assert 7 + 7 * j <= start <= 11 + 7 * j and shift.max() > 1.66
                    else:
                        assert 19 + 7 * j <= start <= 24 + 7 * j and shift.max() > 2
            if name == "Attack":
                flame = foundry(f"Flame.{j}")[:, :3, 3]
                assert np.argmin(flame[:, 1]) == 47 + 11 * j
                assert (
                    np.linalg.norm(
                        flame[47 + 11 * j]
                        - [(j - 1) * 0.392, -2.171, 1.977 - 0.541 * j]
                    )
                    < 0.001
                )
        if name == "Move":
            l, r = [foundry(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(l[:, 2, 3] - r[:, 2, 3]) > 0.15
            assert np.min(l[:, 2, 3] - r[:, 2, 3]) < -0.15
        if name == "Attack":
            for s in [-1, 1]:
                foot = foundry(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001

    if actor == "chain_stoker":
        assert {
            "Cowl",
            "Hook",
            "Rake",
            "Ash",
            "Jaw",
            "Flame",
            *(f"Link.{i}" for i in range(45)),
        } <= moving

        def kiln_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            forearm = np.linalg.inv(kiln_track(f"Forearm.{s}")) @ kiln_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = kiln_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
            grip = np.linalg.inv(kiln_track(f"Hand.{s}")) @ kiln_track(
                "Hook" if s < 0 else "Rake"
            )
            assert abs(grip - grip[0]).max() < 0.0001
        mount = np.linalg.inv(kiln_track("Chest")) @ kiln_track("Link.0")
        assert np.ptp(mount[:, :3, 3], axis=0).max() < 0.0001
        hinges = np.stack([kiln_track(f"Link.{j}") for j in range(45)])
        assert (
            abs(
                hinges[:-1, :, :3, 3]
                + 0.073 * hinges[:-1, :, :3, 1]
                - hinges[1:, :, :3, 3]
            ).max()
            < 0.0001
        )
        tip = hinges[-1, :, :3, 3] + 0.277 * hinges[-1, :, :3, 1]
        if name == "Attack":
            assert tip[:, 1].argmin() == 49 and 2.566 < -tip[49, 1] < 2.568
        assert np.linalg.norm(np.diff(tip, axis=0), axis=1).max() < 0.404
        assert (
            np.linalg.norm(
                hinges[4:, :, :3, 3] - kiln_track("Head")[None, :, :3, 3], axis=2
            ).min()
            > 0.322
        )

    if actor == "pale_salt_diviner":

        def salt_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Double", "Hush", "Cord.1", "Rush.6", "Cage.-1"} <= moving
        for s in (-1, 1):
            for parent, child in [
                (f"Forearm.{s}", f"Hand.{s}"),
                (f"EchoArm.{s}", f"EchoHand.{s}"),
                ("Double", f"EchoKnee.{s}"),
                (f"EchoKnee.{s}", f"EchoFoot.{s}"),
            ]:
                local = np.linalg.inv(salt_track(parent)) @ salt_track(child)
                assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
            if name != "Move":
                assert np.ptp(salt_track(f"Foot.{s}")[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            prediction = salt_track("Double")[:, :3, 3]
            assert prediction[:, 1].argmin() == 52
            assert abs(prediction[52] - [0, -2.116, 0.926]).max() < 0.0001
    if actor == "bog_charm_tender":

        def yoke_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Head",
            "Veil.1",
            "Veil.2",
            "Chimes",
            "Arm.1",
            "Arm.-1",
            "Tassel.1",
            "Tassel.-1",
        } <= moving
        shards = [n for n in moving if n.startswith("Pendant.")]
        assert len(shards) == 44, shards
        for joint in shards + [
            "Rail.1",
            "Rail.-1",
            "Veil.1",
            "Veil.2",
            "Head",
            "Tassel.1",
            "Tassel.-1",
        ]:
            parent = rig.data.bones[joint].parent.name
            local = np.linalg.inv(yoke_track(parent)) @ yoke_track(joint)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
        if name == "Attack":
            focus = yoke_track("Chimes")[:, :3, 3]
            tip = yoke_track("Veil.2")[:, :3, 3]
            assert focus[:, 1].argmin() == 50 and tip[:, 1].argmin() == 50
            assert (
                abs(focus[50, 0]) < 0.051
                and focus[50, 1] < -0.51
                and tip[50, 1] < -1.17
            )
            rotations = [
                np.trace(yoke_track(n)[0, :3, :3].T @ yoke_track(n)[50, :3, :3])
                for n in shards
            ]
            # trace = 1 + 2 cos(theta). Every pendant turns more than 155 degrees.
            assert max(rotations) < -0.82

    if actor == "reed_witch":

        def mire_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert (
            np.ptp(
                np.linalg.inv(mire_track("Hand.1")) @ mire_track("Choir"), axis=0
            ).max()
            < 0.0001
        )
        for part in ("Nave", "Loft"):
            assert (
                np.max(
                    np.linalg.norm(
                        mire_track(part)[:, :3, 3] - mire_track("Choir")[:, :3, 3],
                        axis=1,
                    )
                )
                < 0.0001
            )
        if name == "Move":
            left, right = [mire_track(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.217
            assert np.ptp(left[:, 1, 3]) > 0.415 and np.ptp(right[:, 1, 3]) > 0.415
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(mire_track(f"Foot.{s}"), axis=0).max() < 0.0001
            for a, b in [("Choir", "Nave"), ("Nave", "Loft")]:
                assert (
                    np.ptp(np.linalg.inv(mire_track(a)) @ mire_track(b), axis=0).max()
                    > 1.94
                )
            assert np.allclose(
                mire_track("Choir")[[28, 43, 61], :3, 3],
                [
                    [0.398, -1.114, 1.787],
                    [0.314, -1.318, 1.707],
                    [0.277, -1.396, 1.588],
                ],
                atol=0.001,
            )

    if actor == "marshal_vesk_unreported":
        assert {
            "Writ",
            "Seal",
            "Chain",
            "Banner.-1",
            "Banner.1",
            "Rags.1",
            "Rags.-1",
            "Wake.1",
            "Wake.-1",
        } <= moving

        def vesk_track(b):
            return np.array([f[b] for f in frames]).reshape(-1, 4, 4)

        for parent, child in [
            ("Hand.1", "Seal"),
            ("Hand.-1", "Writ"),
            ("Banner.-1", "Rags.-1"),
            ("Banner.1", "Rags.1"),
        ]:
            pin = np.linalg.inv(vesk_track(parent)) @ vesk_track(child)
            assert abs(pin[:, :3, 3] - pin[0, :3, 3]).max() < 0.0001
        for s in (-1, 1):
            fore = vesk_track(f"Forearm.{s}")
            hand = vesk_track(f"Hand.{s}")
            hold = (np.linalg.inv(fore) @ hand)[:, :3, 3]
            assert abs(hold - hold[0]).max() < 0.0001, (
                s,
                name,
                abs(hold - hold[0]).max(),
            )
        if name == "Attack":
            for s in (-1, 1):
                foot = vesk_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
            tip = (vesk_track("Writ") @ np.array([0, 0.489, 0, 1]))[:, :3]
            assert (
                tip[:, 1].argmin() == 52
                and tip[52, 1] < -1.36
                and abs(tip[52, 0]) < 0.024
            )
    if actor == "captain_ninth_blank":

        def ninth_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Muster", "Cloth.3", "Hand.-1", "Hand.1"} <= moving
        for i in range(4):
            local = np.linalg.inv(
                ninth_track(f"Cloth.{i-1}" if i else "Muster")
            ) @ ninth_track(f"Cloth.{i}")
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(local[:, :3, :3], axis=0).max() > 0.015
        for side in (-1, 1):
            wrist = np.linalg.inv(ninth_track(f"Forearm.{side}")) @ ninth_track(
                f"Hand.{side}"
            )
            assert np.ptp(wrist[:, :3, 3], axis=0).max() < 0.0001
            if name != "Move":
                assert (
                    np.ptp(ninth_track(f"Foot.{side}")[:, :3, 3], axis=0).max() < 0.0001
                )
        if name == "Attack":
            written = np.stack(
                [ninth_track(f"Writ.{i}")[:, :3, 3] for i in range(9)], axis=1
            )
            tip = written[:, 4]
            assert tip[:, 1].argmin() == 48
            assert abs(tip[48] - [0, -1.932, 1.064]).max() < 0.001, tip[48]
            assert np.ptp(written[48, :, 0]) > 0.83
            assert np.diff(written[48, :, 0]).min() > 0.10
    if actor == "sealed_sapper":
        assert {
            "Standard",
            "Visor",
            "Tail",
            "Shield",
            "Hip.1",
            "Hip.-1",
            "Order",
        } <= moving

        def sap_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        rel = np.linalg.inv(sap_track("Hand.1")) @ sap_track("Shield")
        assert abs(rel - rel[0]).max() < 0.0001
        for s in (-1, 1):
            forearm = np.linalg.inv(sap_track(f"Forearm.{s}")) @ sap_track(f"Hand.{s}")
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = sap_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
        ring = np.linalg.norm(sap_track("Seal")[:, :3, 0], axis=1)
        orders = sap_track("Order")
        grip = np.linalg.inv(sap_track("Hand.-1")) @ orders
        assert abs(grip[:50] - grip[0]).max() < 0.0001
        if name == "Attack":
            assert ring.argmax() == 49 and ring[49] > 0.999
            assert abs(orders[41:64, 2, 3] - 0.016).max() < 0.0001
            assert np.ptp(orders[41:65, :3, 3], axis=0).max() < 0.0001
            assert np.linalg.norm(orders[65, :3, 0]) < 0.001
        else:
            assert ring.max() < 0.001
            assert abs(grip - grip[0]).max() < 0.0001

    if actor == "bannerless_scout":

        def void_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for hand, prop in [("Hand.-1", "Pin"), ("Hand.1", "Kite")]:
            assert (
                np.ptp(np.linalg.inv(void_track(hand)) @ void_track(prop), axis=0).max()
                < 0.0001
            )
        assert (
            np.ptp(
                np.linalg.inv(void_track("Standard")) @ void_track("Streamer"), axis=0
            ).max()
            > 0.198
        )
        assert (
            np.ptp(
                np.linalg.inv(void_track("Streamer")) @ void_track("Wake"), axis=0
            ).max()
            > 0.251
        )
        if name == "Move":
            left, right = [void_track(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.137
            assert np.ptp(left[:, 1, 3]) > 0.399 and np.ptp(right[:, 1, 3]) > 0.399
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(void_track(f"Foot.{s}"), axis=0).max() < 0.0001
            point = (
                void_track("Pin")
                @ np.linalg.inv(np.array(rig.data.bones["Pin"].matrix_local))
                @ np.array(
                    [
                        -0.521 - 0.319 * 0.528,
                        -0.359 + 0.037 * 0.528,
                        1.356 + 0.9469 * 0.528,
                        1,
                    ]
                )
            )
            assert np.linalg.norm(point[42, :3] - [-0.502, -1.849, 1.854]) < 0.002
            assert point[42, 1] - point[:, 1].min() < 0.004

    if actor == "wax_seal_archer":

        def edict(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Kite", "Crescent", "Decrees", "Fray"} <= moving
        for s, prop in [(-1, "Crescent"), (1, "Decrees")]:
            hold = np.linalg.inv(edict(f"Hand.{s}")) @ edict(prop)
            assert abs(hold - hold[0]).max() < 0.0001
            if name == "Attack":
                foot = edict(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Move":
            l, r = [edict(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(l[:, 2, 3] - r[:, 2, 3]) > 0.122
            assert np.min(l[:, 2, 3] - r[:, 2, 3]) < -0.122
        for j in range(3):
            pin = np.linalg.inv(edict("Decrees")) @ edict(f"Order.{j}")
            assert abs(pin[:, :3, 3] - pin[0, :3, 3]).max() < 0.0001
            if name == "Attack":
                seal = edict(f"Seal.{j}")[:, :3, 3]
                assert np.argmin(seal[:, 1]) == 37 + 13 * j
                assert (
                    np.linalg.norm(
                        seal[37 + 13 * j] - [(j - 1) * 0.375, -2.137, 1.873 - 0.531 * j]
                    )
                    < 0.001
                )
        if name == "Idle":
            heels = [edict(f"Foot.{s}")[:, 1, 3] for s in [-1, 1]]
            hands = [edict(f"Hand.{s}")[:, 1, 3] for s in [-1, 1]]
            assert np.min(abs(heels[0] - heels[1])) > 0.47
            assert np.min(abs(hands[0] - hands[1])) > 0.26

    if actor == "pyre_bailiff":

        def levy_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Staff",
            "Seal",
            "Heat",
            "Lapels.1",
            "Lapels.-1",
            "Dies",
            "Hook",
            "Back",
            "Finger0",
            "Finger1",
            "Finger2",
            "Finger3",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(levy_track(parent)) @ levy_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            foot = levy_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.384) < 0.001
                assert 0.078 < np.ptp(foot[:, 2]) < 0.08
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Hand.-1", "Staff")
        pinned("Staff", "Seal")
        pinned("Seal", "Heat")
        for j in range(4):
            pinned("Hand.1", f"Finger{j}")
        if name == "Attack":
            center = levy_track("Seal")[:, :3, 3]
            assert center[:, 2].argmin() == 50 and abs(center[50, 0]) < 0.015
            assert -1.112 < center[50, 1] < -1.085 and 0.04 < center[50, 2] < 0.045
            assert levy_track("Seal")[50, 2, 1] < -0.999

    if actor == "sethra_flux":
        assert {
            "Systole",
            "Diastole",
            "Jaw",
            "Vial",
            "Heart",
            "Cable.1",
            "Cable.-1",
            "Epaulette.1",
            "Epaulette.-1",
        } <= moving

        def flux_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for parent, child in (("Hand.-1", "Vial"),):
            rel = np.linalg.inv(flux_track(parent)) @ flux_track(child)
            assert abs(rel - rel[0]).max() < 0.0001
        for s in (-1, 1):
            forearm = np.linalg.inv(flux_track(f"Forearm.{s}")) @ flux_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = flux_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
        ring = np.linalg.norm(flux_track("Ripple")[:, :3, 0], axis=1)
        if name == "Attack":
            assert ring.argmax() == 49 and ring[49] > 0.999
        else:
            assert ring.max() < 0.001
        pulse = np.linalg.norm(flux_track("Heart")[:, :3, 0], axis=1)
        assert pulse.max() - pulse.min() > 0.393
        for band in ("Systole", "Diastole"):
            rel = np.linalg.inv(flux_track("Chest")) @ flux_track(band)
            assert np.ptp(rel[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(rel[:, 0, 0]) > 1.92

    if actor == "vexen_orris":

        def orris(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        hold = np.linalg.inv(orris("Hand.1")) @ orris("Resonator")
        assert abs(hold - hold[0]).max() < 0.0001
        for s in [-1, 1]:
            assert f"Wire.{s}" in moving
            if name == "Attack":
                foot = orris(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Move":
            l, r = [orris(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(l[:, 2, 3] - r[:, 2, 3]) > 0.075
            assert np.min(l[:, 2, 3] - r[:, 2, 3]) < -0.075
        for j in range(4):
            digit = np.linalg.inv(orris("Hand.-1")) @ orris(f"Finger.{j}")
            assert abs(digit[:, :3, 3] - digit[0, :3, 3]).max() < 0.0001
        for j in range(7):
            assert {f"Lip.{j}", f"Jaw.{j}", f"Tine.{j}"} <= moving
            hinge = orris(f"Lip.{j}")[:, :3, 3] - orris(f"Jaw.{j}")[:, :3, 3]
            gap = np.linalg.norm(hinge, axis=1)
            assert np.ptp(gap) > 0.003 and gap.max() < 0.016
            if name == "Attack":
                # Each jaw opens on a distinct beat, 3 frames apart.
                assert np.argmax(gap > 0.009) == 10 + 3 * j
        if name == "Attack":
            tine = rig.data.bones["Tine.3"]
            end = np.array([0.447, -0.346, 1.789, 1])
            tip = orris("Tine.3") @ np.linalg.inv(np.array(tine.matrix_local)) @ end
            assert (
                np.argmin(tip[:, 1]) == 42
                and tip[42, 1] < -1.77
                and abs(tip[42, 0]) < 0.09
            )

    if actor == "hesk_runnel":

        def hospice_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Piston",
            "Carriage",
            "Gauge",
            "Needle",
            "Stethoscope",
            "Hammock",
            "Apron",
            "Respirator",
            "Tube",
            "Tag",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(hospice_track(parent)) @ hospice_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            pinned(f"Hand.{s}", "Gauge" if s < 0 else "Piston")
            foot = hospice_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.384) < 0.001
                assert 0.078 < np.ptp(foot[:, 2]) < 0.08
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        for s in [-1, 1]:
            pinned("Chest", f"Pump.{s}")
            pinned(f"Pump.{s}", f"Vane.{s}")
            pinned("Carriage", f"Grasper.{s}")
        pinned("Gauge", "Needle")
        pinned("Gauge", "Stethoscope")
        pinned("Head", "Respirator")
        if name == "Attack":
            tip = hospice_track("Carriage")[:, :3, 3]
            assert tip[:, 1].argmin() == 50 and abs(tip[50, 0]) < 0.025
            assert tip[50, 1] < -1.385 and 1.39 < tip[50, 2] < 1.42

    if actor == "avice_quoin":

        def avice_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        jaw = np.linalg.inv(avice_track("Head")) @ avice_track("Jaw")
        assert np.ptp(jaw[:, :3, 3], axis=0).max() < 0.0001
        assert np.ptp(jaw[:, :3, :3], axis=0).max() > 0.143
        assert (
            np.ptp(
                np.linalg.inv(avice_track("Hand.-1")) @ avice_track("Ledger"), axis=0
            ).max()
            < 0.0001
        )
        for s in [-1, 0, 1]:
            local = np.linalg.inv(avice_track(f"Extension.{s}")) @ avice_track(
                f"Signature.{s}"
            )
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
        if name == "Move":
            left, right = [avice_track(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.112
            assert np.ptp(left[:, 1, 3]) > 0.34 and np.ptp(right[:, 1, 3]) > 0.34
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(avice_track(f"Foot.{s}"), axis=0).max() < 0.0001
            for s in (-1, 0, 1):
                assert (
                    np.linalg.norm(
                        avice_track(f"Signature.{s}")[50 + 8 * s, :3, 3]
                        - [s * 0.396, -1.689, 1.182 + 0.179 * (s == 0)]
                    )
                    < 0.001
                )
        h = avice_track("Head")[:, :3, 3]
        for s in (-1, 0, 1):
            a, k, b = [
                avice_track(f"{part}.{s}")[:, :3, 3]
                for part in ("Intake", "Extension", "Signature")
            ]
            for start, end in [(a, k), (k, b)]:
                d = end - start
                frac = np.clip(
                    np.sum((h - start) * d, axis=1) / np.sum(d * d, axis=1), 0, 1
                )
                v = np.linalg.norm(h - start - d * frac[:, None], axis=1)
                assert v.min() > 0.308, (name, s, v.min(), v.argmin())

    if actor == "sister_sile":
        assert {
            "Basin",
            "Lace",
            "Wing.-1",
            "Wing.1",
            *[f"Mist.{i}" for i in range(5)],
        } <= moving

        def basin_track(b):
            return np.array([f[b] for f in frames]).reshape(-1, 4, 4)

        vessel = np.linalg.inv(basin_track("Basin"))
        for side in (-1, 1):
            grip = vessel @ basin_track(f"Hand.{side}")
            assert abs(grip - grip[0]).max() < 0.0001
        lace = vessel @ basin_track("Lace")
        assert abs(lace[:, :3, 3] - lace[0, :3, 3]).max() < 0.0001
        if name == "Attack":
            mist = basin_track("Mist.2")[:, :3, 3]
            assert (
                mist[:, 1].argmin() == 56
                and mist[56, 1] < -1.95
                and abs(mist[56, 0]) < 0.02
            )
    if actor == "ansa_fan":
        assert {
            "Plait",
            "Drape.-1",
            "Drape.1",
            "Wing.-1",
            "Wing.1",
            *[f"Fan.{i}" for i in range(17)],
        } <= moving

        def fan_track(b):
            return np.array([f[b] for f in frames]).reshape(-1, 4, 4)

        grip = np.linalg.inv(fan_track("Hand.1"))
        ribs = [grip @ fan_track(f"Fan.{i}") for i in range(17)]
        for rib in ribs:
            assert abs(rib[:, :3, 3] - ribs[0][0, :3, 3]).max() < 0.0001
        for s in (-1, 1):
            pin = np.linalg.inv(fan_track(f"Forearm.{s}")) @ fan_track(f"Drape.{s}")
            assert abs(pin[:, :3, 3] - pin[0, :3, 3]).max() < 0.0001
        if name == "Attack":
            spread = np.linalg.norm(ribs[-1][:, :3, 1] - ribs[0][:, :3, 1], axis=1)
            assert spread.max() - spread.min() > 0.8
            tip = fan_track("Fan.8")
            edge = tip[:, :3, 3] + 0.472 * tip[:, :3, 1]
            assert (
                edge[:, 1].argmin() == 47
                and edge[47, 1] < -0.99
                and abs(edge[47, 0]) < 0.14
            )
    if actor == "orel_thorn":
        assert {
            "Halo",
            "Branch",
            "Watch",
            "Collar",
            "Wing.1",
            "Wing.-1",
            "Vane.1",
            "Vane.-1",
            "Stole.1",
            "Stole.-1",
        } <= moving

        def thorn_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for parent, child in (("Hand.-1", "Branch"), ("Head", "Halo")):
            rel = np.linalg.inv(thorn_track(parent)) @ thorn_track(child)
            assert abs(rel - rel[0]).max() < 0.0001
        for s in (-1, 1):
            forearm = np.linalg.inv(thorn_track(f"Forearm.{s}")) @ thorn_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = thorn_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.118 and np.ptp(foot[:, 1, 3]) > 0.406
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
        ring = np.linalg.norm(thorn_track("Briar")[:, :3, 0], axis=1)
        if name == "Attack":
            assert ring.argmax() == 49 and ring[49] > 0.999
        else:
            assert ring.max() < 0.001

    if actor == "linn_spoke":

        def spoke(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        for s, item in [(-1, "Crook"), (1, "Handle")]:
            assert {item, f"Veil.{s}", f"Wing.{s}", f"Drape.{s}"} <= moving
            hold = np.linalg.inv(spoke(f"Hand.{s}")) @ spoke(item)
            assert abs(hold - hold[0]).max() < 0.0001
            if name == "Attack":
                foot = spoke(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Move":
            l, r = [spoke(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(l[:, 2, 3] - r[:, 2, 3]) > 0.075
            assert np.min(l[:, 2, 3] - r[:, 2, 3]) < -0.075
        # Every cot must remain centred on its spoke, and counter-rotate
        # around that spoke to hold its bed level within the crook.
        handle = np.linalg.inv(spoke("Crook"))
        hub = spoke("Wheel")
        axle = handle @ hub
        assert abs(axle[:, :3, 3] - axle[0, :3, 3]).max() < 0.0001
        assert "Lamp" in moving and "Wheel" in moving
        for i in range(8):
            cot = spoke(f"Cot.{i}")
            orbit = np.linalg.inv(hub) @ cot
            level = handle @ cot
            assert abs(orbit[:, :3, 3] - orbit[0, :3, 3]).max() < 0.0001
            assert abs(level[:, :3, :3] - level[0, :3, :3]).max() < 0.0001
        hook = np.linalg.inv(spoke("Handle")) @ spoke("Lamp")
        assert abs(hook[:, :3, 3] - hook[0, :3, 3]).max() < 0.0001
        assert abs(hook[:, :3, :3] - hook[0, :3, :3]).max() > 0.019
        if name == "Attack":
            assert abs(axle[:, :3, :3] - axle[0, :3, :3]).max() > 1.97
            rod = rig.data.bones["Crook"]
            placement = spoke("Crook") @ np.linalg.inv(np.array(rod.matrix_local))
            rim = placement @ np.array([-0.422, -0.294, 1.877, 1])
            assert (
                rim[:, 1].argmin() == 45
                and rim[45, 1] < -1.57
                and abs(rim[45, 0]) < 0.11
            )
            # While the wheel drives forward the lower stave must pass
            # outside Linn's torso, clear of the skirt and planted leg.
            heel = placement @ np.array([-0.422, -0.294, -0.074, 1])
            assert heel[:, 2].min() > 0.2
            assert heel[45, 0] < -1.13

    if actor == "cyr_dial":

        def dial_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Dial",
            "Hour",
            "Minute",
            "Pendulum",
            "Fly",
            "Train",
            "Tear",
            "Apron",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(dial_track(parent)) @ dial_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            for section in ["Wing", "Fan", "Tine", "Sleeve", "Glass"]:
                assert f"{section}.{s}" in moving
            pinned(f"Wing.{s}", f"Fan.{s}")
            pinned(f"Fan.{s}", f"Tine.{s}")
            foot = dial_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.384) < 0.001
                assert 0.078 < np.ptp(foot[:, 2]) < 0.08
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        for parent, child in [
            ("Hand.1", "Dial"),
            ("Dial", "Hour"),
            ("Dial", "Minute"),
            ("Dial", "Fly"),
            ("Dial", "Pendulum"),
            ("Dial", "Train"),
            ("Hand.-1", "Tear"),
        ]:
            pinned(parent, child)
        for j in range(5):
            assert f"Finger{j}" in moving
            pinned("Hand.-1", f"Finger{j}")
        if name == "Attack":
            tip = dial_track("Minute")[:, :3, 3]
            assert tip[:, 1].argmin() == 54 and abs(tip[54, 0]) < 0.119
            assert tip[54, 1] < -1.34 and 1.35 < tip[54, 2] < 1.38

    if actor == "pella_salt":

        def salt_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for hand, prop in [
            ("Hand.-1", "Wand"),
            ("Hand.1", "Ring"),
            ("Ring", "Beam"),
            ("Beam", "Pan.1"),
            ("Beam", "Pan.-1"),
        ]:
            local = np.linalg.inv(salt_track(hand)) @ salt_track(prop)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
        left, right = [salt_track(f"Pan.{s}") for s in (-1, 1)]
        assert np.ptp(left[:, 2, 3] - right[:, 2, 3]) > 0.1
        for s in (-1, 1):
            local = np.linalg.inv(np.array(rig.data.bones[f"Pan.{s}"].matrix_local))
            vertical = salt_track(f"Pan.{s}") @ local @ np.array([0, 0, -1, 0])
            assert vertical[:, 2].max() < -0.944
        if name == "Move":
            left, right = [salt_track(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.112
            assert np.ptp(left[:, 1, 3]) > 0.34 and np.ptp(right[:, 1, 3]) > 0.34
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(salt_track(f"Foot.{s}"), axis=0).max() < 0.0001
            assert (
                np.linalg.norm(salt_track("Salt")[54, :3, 3] - [0.098, -2.133, 1.123])
                < 0.001
            )

    if actor == "aurel_seam":
        assert {
            "Halo",
            "Shears",
            "Pinch",
            "Girdle",
            "Wing.1",
            "Wing.-1",
            "Vane.1",
            "Vane.-1",
            "Stole.1",
            "Stole.-1",
        } <= moving

        def seam_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for parent, child in (
            ("Hand.1", "Pinch"),
            ("Hand.-1", "Shears"),
            ("Head", "Halo"),
        ):
            rel = np.linalg.inv(seam_track(parent)) @ seam_track(child)
            assert abs(rel - rel[0]).max() < 0.0001
        for s in (-1, 1):
            forearm = np.linalg.inv(seam_track(f"Forearm.{s}")) @ seam_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = seam_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.107 and np.ptp(foot[:, 1, 3]) > 0.391
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
        folds = np.stack([seam_track(f"Fold.{n}")[:, :3, 3] for n in range(17)])
        assert abs(folds[0] - seam_track("Girdle")[:, :3, 3]).max() < 0.0001
        assert abs(folds[16] - seam_track("Pinch")[:, :3, 3]).max() < 0.0001
        assert np.linalg.norm(np.diff(folds, axis=0), axis=2).max() < 0.145
        pall = np.linalg.norm(seam_track("Pall")[:, :3, 0], axis=1)
        if name == "Attack":
            assert pall.argmax() == 47 and pall[47] > 0.999
        else:
            assert pall.max() < 0.001

    if actor == "edda_key":

        def lock(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        for s, item in [(-1, "Master"), (1, "Ring")]:
            assert {item, f"Veil.{s}", f"Wing.{s}", f"Drape.{s}"} <= moving
            hold = np.linalg.inv(lock(f"Hand.{s}")) @ lock(item)
            assert abs(hold - hold[0]).max() < 0.0001
            if name == "Attack":
                foot = lock(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Move":
            l, r = [lock(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(l[:, 2, 3] - r[:, 2, 3]) > 0.075
            assert np.min(l[:, 2, 3] - r[:, 2, 3]) < -0.075
        if name == "Attack":
            assert "Keys" in moving
            master = rig.data.bones["Master"]
            bit = np.array([-0.422, -0.294, 0.723, 1])
            reach = (
                lock("Master") @ np.linalg.inv(np.array(master.matrix_local)) @ bit
            )[:, 1]
            assert reach.argmin() == 37 and reach[37] < -1.394
        pivot = np.linalg.inv(lock("Ring")) @ lock("Keys")
        assert abs(pivot[:, :3, 3] - pivot[0, :3, 3]).max() < 0.0001
        assert abs(pivot[:, :3, :3] - pivot[0, :3, :3]).max() > 0.01

    if actor == "dane_crook":

        def crook_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Crook", "Chime", "Tongue", "Stream", "Heart", "Bag", "Apron"} <= moving

        def pinned(parent, child):
            local = np.linalg.inv(crook_track(parent)) @ crook_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            for section in ["Wing", "Fan", "Tine", "Sleeve", "Lock"]:
                assert f"{section}.{s}" in moving
            pinned(f"Wing.{s}", f"Fan.{s}")
            pinned(f"Fan.{s}", f"Tine.{s}")
            foot = crook_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.384) < 0.001
                assert 0.078 < np.ptp(foot[:, 2]) < 0.08
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        for parent, child in [
            ("Hand.-1", "Crook"),
            ("Crook", "Chime"),
            ("Chime", "Tongue"),
            ("Chime", "Stream"),
            ("Chest", "Heart"),
        ]:
            pinned(parent, child)
        for j in range(5):
            assert f"Finger{j}" in moving
            pinned("Hand.1", f"Finger{j}")
        if name == "Attack":
            tip = crook_track("Chime")[:, :3, 3]
            assert tip[:, 1].argmin() == 52 and abs(tip[52, 0]) < 0.024
            assert tip[52, 1] < -1.42 and 1.39 < tip[52, 2] < 1.42

    if actor == "iria_lens":

        def iria_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for hand, prop in [("Hand.1", "Lens")]:
            local = np.linalg.inv(iria_track(hand)) @ iria_track(prop)
            assert np.ptp(local, axis=0).max() < 0.0001
        assert (
            np.ptp(
                np.linalg.inv(iria_track("Chain")) @ iria_track("Pendants"), axis=0
            ).max()
            > 0.131
        )
        if name == "Move":
            left, right = [iria_track(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.112
            assert np.ptp(left[:, 1, 3]) > 0.34 and np.ptp(right[:, 1, 3]) > 0.34
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(iria_track(f"Foot.{s}"), axis=0).max() < 0.0001
                assert (
                    np.ptp(
                        (
                            np.linalg.inv(iria_track(f"Pinion.{s}"))
                            @ iria_track(f"Flight.{s}")
                        )[:, :3, :3],
                        axis=0,
                    ).max()
                    > 0.279
                )
            assert (
                np.linalg.norm(iria_track("Ray")[54, :3, 3] - [0, -2.604, 1.492])
                < 0.001
            )
        if name == "Idle":
            # Reconstruct the head's forward ray and the centre of the raised glass.
            head = iria_track("Head")
            local = np.linalg.inv(np.array(rig.data.bones["Head"].matrix_local))
            ray = (head @ local @ np.array([0, -1, 0, 0]))[:, :3]
            lens = iria_track("Lens") @ np.linalg.inv(
                np.array(rig.data.bones["Lens"].matrix_local)
            )
            direction = (lens @ np.array([0.362, -0.401, 1.965, 1]))[:, :3] - head[
                :, :3, 3
            ]
            dot = np.sum(ray * direction, axis=1) / np.linalg.norm(direction, axis=1)
            assert dot.min() > 0.955, (name, dot.min())

    if actor == "tomas_vane":
        assert {
            "Map",
            "Wing.-1",
            "Wing.1",
            "Pinion.-1",
            "Pinion.1",
            *[f"Silk.{i}" for i in range(7)],
        } <= moving

        def vane_track(b):
            return np.array([f[b] for f in frames]).reshape(-1, 4, 4)

        for parent, child in [
            ("Hand.1", "Map"),
            ("Hand.-1", "Silk.0"),
            ("Wing.-1", "Pinion.-1"),
            ("Wing.1", "Pinion.1"),
        ] + [(f"Silk.{j}", f"Silk.{j+1}") for j in range(6)]:
            pin = np.linalg.inv(vane_track(parent)) @ vane_track(child)
            assert abs(pin[:, :3, 3] - pin[0, :3, 3]).max() < 0.0001
        if name == "Attack":
            for s in (-1, 1):
                foot = vane_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
            tip = vane_track("Silk.0")[:, :3, 3]
            assert (
                tip[:, 1].argmin() == 52
                and tip[52, 1] < -1.56
                and abs(tip[52, 0]) < 0.05
            ), (tip[:, 1].argmin(), tip[52])
    if actor == "cera_loom":
        assert {
            "Halo",
            "Braid",
            "Spindle",
            "Silk",
            "Lip",
            "Throat",
            "Pinch",
            "Thread",
            "Suture",
            "Wing.1",
            "Wing.-1",
            "Vane.1",
            "Vane.-1",
            "Stole.1",
            "Stole.-1",
        } <= moving

        def loom_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for parent, child in (
            ("Hand.1", "Pinch"),
            ("Hand.-1", "Spindle"),
            ("Head", "Halo"),
            ("Head", "Lip"),
            ("Chest", "Throat"),
        ):
            rel = np.linalg.inv(loom_track(parent)) @ loom_track(child)
            assert abs(rel - rel[0]).max() < 0.0001
        for s in (-1, 1):
            forearm = np.linalg.inv(loom_track(f"Forearm.{s}")) @ loom_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = loom_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.113 and np.ptp(foot[:, 1, 3]) > 0.352
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
        fingers = loom_track("Pinch")[:, :, 3]
        for line, anchor in (("Thread", "Lip"), ("Suture", "Throat")):
            cord = loom_track(line)
            needle = cord @ np.linalg.inv(cord[0]) @ fingers[0]
            assert abs(needle - fingers).max() < 0.0001
            assert abs(cord[:, :, 3] - loom_track(anchor)[:, :, 3]).max() < 0.0001
        seam = np.linalg.norm(loom_track("Seam")[:, :3, 0], axis=1)
        if name == "Attack":
            assert seam.argmax() == 45 and seam[45] > 0.999
        else:
            assert seam.max() < 0.001

    if actor == "mother_tallow":

        def tallow(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        for s, item in [(-1, "Basin"), (1, "Spoon")]:
            assert {item, f"Veil.{s}", f"Wing.{s}", f"Drape.{s}"} <= moving
            hold = np.linalg.inv(tallow(f"Hand.{s}")) @ tallow(item)
            assert abs(hold - hold[0]).max() < 0.0001
            if name == "Attack":
                foot = tallow(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Move":
            l, r = [tallow(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(l[:, 2, 3] - r[:, 2, 3]) > 0.075
            assert np.min(l[:, 2, 3] - r[:, 2, 3]) < -0.075
        if name == "Attack":
            spoon = rig.data.bones["Spoon"]
            cup = np.array([0.173, -0.294, 0.954, 1])
            reach = (
                tallow("Spoon") @ np.linalg.inv(np.array(spoon.matrix_local)) @ cup
            )[:, 1]
            assert reach.argmin() == 43 and reach[43] < -1.26
            assert tallow("Basin")[43, 1, 3] > -0.62

    if actor == "elian_toll":

        def toll_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Bell",
            "Tongue",
            "Staff",
            "Chime",
            "Pennant",
            "Lace",
            "Sleeve",
            "Flasks",
            "Apron",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(toll_track(parent)) @ toll_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            for section in ["Wing", "Fan", "Tine"]:
                assert f"{section}.{s}" in moving
            pinned(f"Wing.{s}", f"Fan.{s}")
            pinned(f"Fan.{s}", f"Tine.{s}")
            foot = toll_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.384) < 0.001
                assert 0.078 < np.ptp(foot[:, 2]) < 0.08
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        for parent, child in [
            ("Hand.1", "Staff"),
            ("Staff", "Pennant"),
            ("Staff", "Chime"),
            ("Pennant", "Lace"),
            ("Chest", "Bell"),
            ("Bell", "Tongue"),
        ]:
            pinned(parent, child)
        if name in ["Idle", "Move"]:
            pinned("Chest", "Hand.-1")
        if name == "Attack":
            tip = toll_track("Chime")[:, :3, 3]
            assert tip[:, 1].argmin() == 50 and abs(tip[50, 0]) < 0.074
            assert tip[50, 1] < -1.15 and 1.38 < tip[50, 2] < 1.41

    if actor == "ada_quill":

        def ada_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for hand, prop in [("Hand.-1", "Quill"), ("Hand.1", "Book")]:
            local = np.linalg.inv(ada_track(hand)) @ ada_track(prop)
            assert np.ptp(local, axis=0).max() < 0.0001
        assert (
            np.ptp(np.linalg.inv(ada_track("Book")) @ ada_track("Leaf"), axis=0).max()
            > 0.131
        )
        if name == "Move":
            left, right = [ada_track(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.112
            assert np.ptp(left[:, 1, 3]) > 0.34 and np.ptp(right[:, 1, 3]) > 0.34
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(ada_track(f"Foot.{s}"), axis=0).max() < 0.0001
                assert (
                    np.ptp(
                        (
                            np.linalg.inv(ada_track(f"Pinion.{s}"))
                            @ ada_track(f"Flight.{s}")
                        )[:, :3, :3],
                        axis=0,
                    ).max()
                    > 0.49
                )
            assert (
                np.linalg.norm(ada_track("Ink")[54, :3, 3] - [0, -2.401, 1.357]) < 0.001
            )

    if actor == "orrin_wake":
        assert {
            "Crest",
            "Cradle",
            "Cloth",
            "Cover.-1",
            "Cover.1",
            "Wing.1",
            "Wing.-1",
            "Vane.1",
            "Vane.-1",
            "Stole.1",
            "Stole.-1",
        } <= moving

        def wake_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for parent, child in (
            ("Hand.1", "Cradle"),
            ("Hand.-1", "Cradle"),
            ("Head", "Crest"),
        ):
            rel = np.linalg.inv(wake_track(parent)) @ wake_track(child)
            assert abs(rel - rel[0]).max() < 0.0001
        for s in (-1, 1):
            forearm = np.linalg.inv(wake_track(f"Forearm.{s}")) @ wake_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = wake_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.116 and np.ptp(foot[:, 1, 3]) > 0.382
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
                guard = np.linalg.inv(wake_track("Cradle")) @ wake_track(f"Cover.{s}")
                assert np.ptp(guard[:, :3, :3], axis=0).max() > 0.572
        hush = np.linalg.norm(wake_track("Hush")[:, :3, 0], axis=1)
        if name == "Attack":
            assert hush.argmax() == 53 and hush[53] > 0.999
        else:
            assert hush.max() < 0.001

    if actor == "tesk_marrow_ebb_counter":

        def ebb(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        for hand, prop in [
            ("Hand.1", "Handle"),
            ("Slings.1", "Pan.1"),
            ("Slings.-1", "Pan.-1"),
        ]:
            relative = np.linalg.inv(ebb(hand)) @ ebb(prop)
            assert abs(relative - relative[0]).max() < 0.0001
        for s in [-1, 1]:
            sling = f"Slings.{s}"
            assert {sling, f"Pan.{s}", f"Braid.{s}"} <= moving
            pivot = np.linalg.inv(ebb("Beam")) @ ebb(sling)
            assert abs(pivot[:, :3, 3] - pivot[0, :3, 3]).max() < 0.0001
            if name == "Attack":
                foot = ebb(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Move":
            l, r = [ebb(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(l[:, 2, 3] - r[:, 2, 3]) > 0.075
            assert np.min(l[:, 2, 3] - r[:, 2, 3]) < -0.075
        # Both chain groups meet the ends of the entire 328 mm beam.
        ends = [ebb(f"Slings.{s}")[:, :3, 3] for s in [-1, 1]]
        pans = [ebb(f"Pan.{s}")[:, :3, 3] for s in [-1, 1]]
        assert abs(np.linalg.norm(ends[0] - ends[1], axis=1) - 0.328).max() < 0.0001
        assert np.linalg.norm(pans[0] - pans[1], axis=1).min() > 0.28
        for a, b in zip(ends, pans):
            assert abs(np.linalg.norm(a - b, axis=1) - 0.207).max() < 0.0001
        for j in range(4):
            finger = np.linalg.inv(ebb("Hand.-1")) @ ebb(f"Finger.{j}")
            assert abs(finger[:, :3, 3] - finger[0, :3, 3]).max() < 0.0001
        if name == "Attack":
            assert np.argmin(pans[0][:, 1]) == 40 and pans[0][40, 1] < -1.53
            assert np.argmin(pans[1][:, 1]) == 42 and pans[1][42, 1] < -1.44

    if actor == "tava_orr_weight_clerk":

        def balance_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Outer",
            "Middle",
            "Heart",
            "Drop",
            "Weight",
            "Glass",
            "Tip",
            "Bag",
            "Invoice",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(balance_track(parent)) @ balance_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            pinned(f"Hand.{s}", "Outer" if s < 0 else "Weight")
            foot = balance_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.384) < 0.001
                assert 0.078 < np.ptp(foot[:, 2]) < 0.08
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        for parent, child in [
            ("Outer", "Middle"),
            ("Middle", "Heart"),
            ("Outer", "Drop"),
            ("Weight", "Glass"),
            ("Weight", "Tip"),
        ]:
            pinned(parent, child)
        if name == "Attack":
            tip = balance_track("Tip")[:, :3, 3]
            assert tip[:, 1].argmin() == 50 and abs(tip[50, 0]) < 0.032
            assert tip[50, 1] < -1.36 and 1.42 < tip[50, 2] < 1.45

    if actor == "kell_argo_steward_shared_exhale":

        def kell_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            arm = kell_track(f"Forearm.{s}")
            dial = kell_track(f"Dial.{s}")
            assert np.ptp((np.linalg.inv(arm) @ dial)[:, :3, 3], axis=0).max() < 0.0001
            sleeve = kell_track(f"Empty.{s}")
            assert (
                np.ptp(
                    (np.linalg.inv(kell_track("Spare")) @ sleeve)[:, :3, :3], axis=0
                ).max()
                > 0.04
            )
        assert (
            np.ptp(
                (np.linalg.inv(kell_track("Hanger")) @ kell_track("Spare"))[:, :3, :3],
                axis=0,
            ).max()
            > 0.15
        )
        if name == "Move":
            left, right = [kell_track(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.112
            assert np.ptp(left[:, 1, 3]) > 0.34 and np.ptp(right[:, 1, 3]) > 0.34
        if name == "Attack":
            for s in (-1, 1):
                assert np.ptp(kell_track(f"Foot.{s}"), axis=0).max() < 0.0001
                assert (
                    np.linalg.norm(
                        kell_track(f"Breath.{s}")[54, :3, 3]
                        - [0.146 * s, -2.246, 1.189]
                    )
                    < 0.001
                )
        # Working wrist stays clear of the inner cuff of the spare coat.
        local = np.linalg.inv(np.array(rig.data.bones["Empty.1"].matrix_local))
        cuff = kell_track("Empty.1") @ local @ np.array([-0.5045, 0.3565, 0.898, 1])
        hand = kell_track("Hand.-1")[:, :3, 3]
        assert np.linalg.norm(cuff[:, :3] - hand, axis=1).min() > 0.159

    if actor == "lida_parry":
        assert {
            "Dial",
            "Braid",
            "Lamp",
            "Shadow",
            "Ring",
            "Gnomon",
            "Temple.1",
            "Temple.-1",
            "Fan.1",
            "Fan.-1",
            "Wind.1",
            "Wind.-1",
        } <= moving

        def lida_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for parent, child in (
            ("Hand.1", "Gnomon"),
            ("Hand.-1", "Ring"),
            ("Head", "Dial"),
        ):
            rel = np.linalg.inv(lida_track(parent)) @ lida_track(child)
            assert abs(rel - rel[0]).max() < 0.0001
        for s in (-1, 1):
            forearm = np.linalg.inv(lida_track(f"Forearm.{s}")) @ lida_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = lida_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.12 and np.ptp(foot[:, 1, 3]) > 0.349
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
        hinge = np.linalg.inv(lida_track("Ring")) @ lida_track("Lamp")
        assert np.ptp(hinge[:, :3, 3], axis=0).max() < 0.0001
        road = np.linalg.norm(lida_track("Road")[:, :3, 0], axis=1)
        if name == "Attack":
            assert road.argmax() == 47 and road[47] > 0.999
        else:
            assert road.max() < 0.001

    if actor == "belda_strake":

        def belda_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        for hand, prop in [("Hand.-1", "Knell"), ("Hand.1", "Abacus")]:
            hold = np.linalg.inv(belda_track(hand)) @ belda_track(prop)
            assert abs(hold - hold[0]).max() < 0.0001
        if name == "Attack":
            for s in (-1, 1):
                foot = belda_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Move":
            left, right = [belda_track(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.112
            for ankle in [left, right]:
                assert np.ptp(ankle[:, 1, 3]) > 0.338
                assert np.ptp(ankle[:, 2, 3]) > 0.089
        if name == "Attack":
            for i in range(6):
                track = belda_track(f"Penny.{i}")[46 + i, :3, 3]
                assert abs(track[1] + 2.202) < 0.001
                assert abs(np.linalg.norm(track[[0, 2]] - [0, 1.19]) - 0.267) < 0.001
                bead = np.linalg.inv(belda_track("Abacus")) @ belda_track(f"Pearl.{i}")
                assert np.ptp(bead[:, :3, 3], axis=0).max() > 0.113

    if actor == "anka_mire":

        def choir(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        for s, item in [(-1, "Spine"), (1, "Cantor")]:
            assert {item, f"Stole.{s}", f"Pipe.{s}"} <= moving
            hold = np.linalg.inv(choir(f"Hand.{s}")) @ choir(item)
            assert abs(hold - hold[0]).max() < 0.0001
            if name == "Attack":
                foot = choir(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Move":
            l, r = [choir(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(l[:, 2, 3] - r[:, 2, 3]) > 0.075
            assert np.min(l[:, 2, 3] - r[:, 2, 3]) < -0.075
        if name == "Attack":
            for i in range(7):
                joint = f"Leaf.{i}"
                relation = np.linalg.inv(choir("Spine")) @ choir(joint)
                assert abs(relation[:, :3, 3] - relation[0, :3, 3]).max() < 0.0001
            tips = []
            for s in (-1, 1):
                fork = f"Fork.{s}"
                local = rig.data.bones[fork].matrix_local
                pos = np.array([*rig.data.bones[fork].head_local, 1]) + [
                    0.013 * s,
                    0,
                    0.311,
                    0,
                ]
                tips.append((choir(fork) @ np.linalg.inv(np.array(local)) @ pos)[:, :3])
            assert np.argmin(tips[1][:, 1]) == 49 and tips[1][49, 1] < -1.52
            assert np.linalg.norm(tips[1] - tips[0], axis=1).min() > 0.04

    if actor == "dorcas_wrenlow":

        def post_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Flame",
            "Rushlight",
            "Ember",
            "Writ",
            "Seal",
            "Bag",
            "Tippet",
        } <= moving

        def pinned(parent, child):
            local = np.linalg.inv(post_track(parent)) @ post_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            pinned(f"Hand.{s}", "Writ" if s < 0 else "Rushlight")
            foot = post_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.384) < 0.001
                assert 0.078 < np.ptp(foot[:, 2]) < 0.08
                stance = foot[:25] if s < 0 else foot[24:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Rushlight", "Flame")
        pinned("Writ", "Seal")
        for i in range(4):
            label = f"Fingers{i}"
            assert label in moving
            pinned("Hand.-1", label)
        if name == "Attack":
            tip = post_track("Flame")[:, :3, 3]
            assert tip[:, 1].argmin() == 50 and abs(tip[50, 0]) < 0.042
            assert tip[50, 1] < -1.33 and 1.40 < tip[50, 2] < 1.42

    if actor == "istel_hake":
        assert {
            "Hood",
            "Rag",
            "Bail",
            "Tongue",
            "Salt",
            "Temple.1",
            "Temple.-1",
            "Pad.1",
            "Pad.-1",
            "Air.1",
            "Air.-1",
        } <= moving

        def istel_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for parent, child in (
            ("Hand.1", "Salt"),
            ("Hand.-1", "Bail"),
            ("Head", "Hood"),
        ):
            rel = np.linalg.inv(istel_track(parent)) @ istel_track(child)
            assert abs(rel - rel[0]).max() < 0.0001
        for s in (-1, 1):
            forearm = np.linalg.inv(istel_track(f"Forearm.{s}")) @ istel_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = istel_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.111 and np.ptp(foot[:, 1, 3]) > 0.407
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
        before = "Bail"
        for link in [*(f"Cable.{i}" for i in range(7)), "Tongue"]:
            pivot = np.linalg.inv(istel_track(before)) @ istel_track(link)
            assert np.ptp(pivot[:, :3, 3], axis=0).max() < 0.0001
            before = link
        wave = np.linalg.norm(istel_track("Toll")[:, :3, 0], axis=1)
        if name == "Attack":
            assert wave.argmax() == 42 and wave[42] > 0.999
            assert np.ptp(istel_track("Tongue")[:, 1, 3]) > 1.16
        else:
            assert wave.max() < 0.001

    if actor == "calder_vestry":

        def calder_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        for hand, prop in [("Hand.-1", "Assay"), ("Hand.1", "Cellar")]:
            hold = np.linalg.inv(calder_track(hand)) @ calder_track(prop)
            assert abs(hold - hold[0]).max() < 0.0001
        if name == "Attack":
            for s in (-1, 1):
                foot = calder_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
            assert (
                np.linalg.norm(
                    calder_track("Salt.2")[55, :3, 3]
                    - [0, -2.345, 1.164 + 0.176 * np.sin(4.2)]
                )
                < 0.001
            )
        if name == "Move":
            left, right = [calder_track(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.112
            for ankle in [left, right]:
                assert np.ptp(ankle[:, 1, 3]) > 0.338
                assert np.ptp(ankle[:, 2, 3]) > 0.089

    if actor == "vesta_sill":

        def wells(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        for s, item in [(-1, "Handle"), (1, "Measure")]:
            assert {item, f"Veil.{s}", f"Drop.{s}"} <= moving
            hold = np.linalg.inv(wells(f"Hand.{s}")) @ wells(item)
            assert abs(hold - hold[0]).max() < 0.0001
            if name == "Attack":
                foot = wells(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Move":
            l, r = [wells(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(l[:, 2, 3] - r[:, 2, 3]) > 0.075
            assert np.min(l[:, 2, 3] - r[:, 2, 3]) < -0.075
        if name == "Attack":
            assert "Bucket" in moving and "Water" in moving
            for parent, child in [("Handle", "Bucket"), ("Bucket", "Water")]:
                relation = np.linalg.inv(wells(parent)) @ wells(child)
                assert abs(relation[:, :3, 3] - relation[0, :3, 3]).max() < 0.0001
            # Measure from the crown of the turquoise ring, in rig space.
            local = rig.data.bones["Measure"].matrix_local
            pos = np.array([0.418, -0.464, 2.275, 1])
            tip = (wells("Measure") @ np.linalg.inv(np.array(local)) @ pos)[:, :3]
            assert np.argmin(tip[:, 1]) == 39 and tip[39, 1] < -1.79
            assert tip[39, 2] > 1 and tip[45, 2] < 0.72

    if actor == "garth_mora":

        def guide_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Crook", "Compass", "Beard", "Veil", "Cloth", "Lead"} <= moving

        def pinned(parent, child):
            local = np.linalg.inv(guide_track(parent)) @ guide_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            pinned(f"Hand.{s}", "Crook" if s < 0 else "Compass")
            foot = guide_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.384) < 0.001
                assert 0.078 < np.ptp(foot[:, 2]) < 0.08
                stance = foot[:23] if s < 0 else foot[22:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Crook", "Lead")
        for i in range(6):
            label = f"Gourd{i}"
            assert label in moving
            pinned("Root", label)
        if name == "Attack":
            hook = guide_track("Lead")[:, :3, 3]
            assert hook[:, 1].argmin() == 47 and abs(hook[47, 0]) < 0.046
            assert hook[47, 1] < -1.51 and 1.41 < hook[47, 2] < 1.44

    if actor == "ursella_finch":
        assert {
            "Beam",
            "Bib",
            "Witness",
            "Oath",
            "Handle",
            "Temple.1",
            "Temple.-1",
            "Pan.1",
            "Pan.-1",
            "Mantle.1",
            "Mantle.-1",
        } <= moving

        def ursella_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for parent, child in (("Hand.1", "Oath"), ("Hand.-1", "Handle")):
            rel = np.linalg.inv(ursella_track(parent)) @ ursella_track(child)
            assert abs(rel - rel[0]).max() < 0.0001
        for s in (-1, 1):
            forearm = np.linalg.inv(ursella_track(f"Forearm.{s}")) @ ursella_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = ursella_track(f"Foot.{s}")
            hinge = np.linalg.inv(ursella_track("Beam")) @ ursella_track(f"Pan.{s}")
            assert np.ptp(hinge[:, :3, 3], axis=0).max() < 0.0001
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.099 and np.ptp(foot[:, 1, 3]) > 0.37
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
                assert np.ptp(hinge[:, :3, :3], axis=0).max() > 0.43
        seal = np.linalg.norm(ursella_track("Writ")[:, :3, 0], axis=1)
        if name == "Attack":
            assert seal.argmax() == 49 and seal[49] > 0.999
        else:
            assert seal.max() < 0.001

    if actor == "luthra_sift":

        def sift(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        for s, item in [(-1, "Hoop"), (1, "Bobbin")]:
            assert {item, f"Veil.{s}", "Vow"} <= moving
            hold = np.linalg.inv(sift(f"Hand.{s}")) @ sift(item)
            assert abs(hold - hold[0]).max() < 0.0001
            if name == "Attack":
                foot = sift(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Move":
            l, r = [sift(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(l[:, 2, 3] - r[:, 2, 3]) > 0.075
            assert np.min(l[:, 2, 3] - r[:, 2, 3]) < -0.075
        if name == "Attack":
            # The midpoint of the red thread should travel further than
            # either implement and crest just after the wrists extend.
            local = rig.data.bones["Vow"].matrix_local
            pos = np.array([-0.0085, -0.5505, 1.2145, 1])
            reach = (sift("Vow") @ np.linalg.inv(np.array(local)) @ pos)[:, 1]
            assert np.argmin(reach) == 49 and reach[49] < -1.79
            for item in ["Hoop", "Bobbin"]:
                assert reach[49] + 0.52 < sift(item)[49, 1, 3]

    if actor == "stellan_kay":
        assert {
            "Mirror",
            "Beard",
            "Pane.-1",
            "Pane.1",
            *[f"Shard.{i}" for i in range(7)],
        } <= moving

        def pane_track(b):
            return np.array([f[b] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            hinge = np.linalg.inv(pane_track("Mirror")) @ pane_track(f"Pane.{s}")
            assert abs(hinge[:, :3, 3] - hinge[0, :3, 3]).max() < 0.0001
        if name == "Attack":
            for s in (-1, 1):
                foot = pane_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
            tip = pane_track("Shard.3")[:, :3, 3]
            assert (
                tip[:, 1].argmin() == 55
                and abs(tip[55, 0]) < 0.035
                and tip[55, 1] < -1.81
            )

    if actor == "mirla_seton":

        def porter_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Pad", "Basket", "Quilt", "Bell", "Apron"} <= moving

        def pinned(parent, child):
            local = np.linalg.inv(porter_track(parent)) @ porter_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4

        for s in [-1, 1]:
            pinned(f"Forearm.{s}", f"Hand.{s}")
            pinned(f"Hand.{s}", f"Handle.{s}")
            foot = porter_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.384) < 0.001
                assert 0.078 < np.ptp(foot[:, 2]) < 0.08
                stance = foot[:24] if s < 0 else foot[23:]
                assert np.ptp(stance[:, 2]) < 1e-4
            else:
                assert np.ptp(foot, axis=0).max() < 1e-4
        pinned("Chest", "Pad")
        pinned("Chest", "Basket")
        pinned("Basket", "Quilt")
        pinned("Basket", "Bell")
        if name == "Attack":
            pad = porter_track("Pad")[:, :3, 3]
            assert pad[:, 1].argmin() == 48 and abs(pad[48, 0]) < 0.015
            assert pad[48, 1] < -0.59 and 1.59 < pad[48, 2] < 1.63

    if actor == "sera_dusk":

        def sera_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            hand = sera_track(f"Hand.{s}")
            for j in range(5):
                knuckle = np.linalg.inv(hand) @ sera_track(f"Finger.{s}.{j}")
                assert np.ptp(knuckle[:, :3, 3], axis=0).max() < 0.0001
                assert np.ptp(knuckle[:, :3, :3], axis=0).max() > 0.025
        if name == "Move":
            left, right = [sera_track(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.112
            assert np.ptp(left[:, 1, 3]) > 0.34 and np.ptp(right[:, 1, 3]) > 0.34
            assert (
                np.ptp(
                    (np.linalg.inv(sera_track("Back.-1")) @ sera_track("Back.1"))[
                        :, :3, :3
                    ],
                    axis=0,
                ).max()
                > 0.21
            )
        if name == "Attack":
            for side in (-1, 1):
                assert np.ptp(sera_track(f"Foot.{side}"), axis=0).max() < 0.0001
            assert (
                np.linalg.norm(sera_track("Writ.1")[44, :3, 3] - [0, -2.292, 1.213])
                < 0.001
            )

    if actor == "cail_orren_executor_face_without_body":
        assert {
            "Queue",
            "Seal",
            "Cravat",
            "Mirror",
            "Divider",
            "Valise",
            "Roll",
            "Legate.1",
            "Legate.-1",
            "Temple.1",
            "Temple.-1",
        } <= moving

        def cail_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for parent, child in (("Head", "Mirror"), ("Hand.-1", "Divider")):
            rel = np.linalg.inv(cail_track(parent)) @ cail_track(child)
            assert abs(rel - rel[0]).max() < 0.0001
        for s in (-1, 1):
            forearm = np.linalg.inv(cail_track(f"Forearm.{s}")) @ cail_track(
                f"Hand.{s}"
            )
            assert np.ptp(forearm[:, :3, 3], axis=0).max() < 0.0001
            foot = cail_track(f"Foot.{s}")
            if name == "Move":
                assert np.ptp(foot[:, 2, 3]) > 0.10 and np.ptp(foot[:, 1, 3]) > 0.38
            if name == "Attack":
                assert abs(foot - foot[0]).max() < 0.0001
                hinge = np.linalg.inv(cail_track("Divider")) @ cail_track(f"Legate.{s}")
                assert np.ptp(hinge[:, :3, 3], axis=0).max() < 0.0001
                assert np.ptp(hinge[:, :3, :3], axis=0).max() > 0.51
        sweep = np.linalg.norm(cail_track("Rule")[:, :3, 0], axis=1)
        if name == "Attack":
            assert sweep.argmax() == 43 and sweep[43] > 0.999
        else:
            assert sweep.max() < 0.001

    if actor == "arden_pike_orchard_sexton":

        def arden_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        for hand, prop in [("Hand.-1", "Spade")]:
            hold = np.linalg.inv(arden_track(hand)) @ arden_track(prop)
            assert abs(hold - hold[0]).max() < 0.0001
        if name == "Attack":
            for s in (-1, 1):
                foot = arden_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Move":
            left, right = [arden_track(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.112
            for ankle in [left, right]:
                assert np.ptp(ankle[:, 1, 3]) > 0.338
                assert np.ptp(ankle[:, 2, 3]) > 0.089
        tip = arden_track("Spade") @ np.array([0, -1.205, 0, 1])
        assert tip[:, 2].min() > -0.0003
        if name in ("Idle", "Yield"):
            assert np.max(np.abs(tip[:, :3] - [-0.447, -0.394, 0])) < 0.001
        if name == "Move":
            assert tip[:, 2].min() > 0.05
        if name == "Attack":
            assert tip[34, 2] > 2.8
            assert np.linalg.norm(tip[50, :3] - [-0.341, -1.659, 0.146]) < 0.003
            rootlets = np.linalg.inv(arden_track("Spade")) @ arden_track("Rootlets")
            assert np.ptp(rootlets[:, :3, :3], axis=0).max() > 0.68

    if actor == "tesse_amble_shadow_midwife":

        def twin_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            for i in range(4):
                finger = f"Finger.{s}.{i}"
                assert finger in moving
                hold = np.linalg.inv(twin_track(f"Hand.{s}")) @ twin_track(finger)
                assert abs(hold[:, :3, 3] - hold[0, :3, 3]).max() < 0.0001
            if name == "Attack":
                foot = twin_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Move":
            l, r = [twin_track(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(l[:, 2, 3] - r[:, 2, 3]) > 0.075
            assert np.min(l[:, 2, 3] - r[:, 2, 3]) < -0.075
        for s in (-1, 1):
            assert {f"Spirit.{s}", f"Echo.{s}", f"Palm.{s}", f"Profile.{s}"} <= moving
            for tip, forearm in [
                (f"Hand.{s}", f"Forearm.{s}"),
                (f"Palm.{s}", f"Echo.{s}"),
            ]:
                anchor = (
                    rig.data.bones[forearm].matrix_local.inverted()
                    @ rig.data.bones[tip].head_local
                )
                end = twin_track(forearm) @ np.array([*anchor, 1])
                assert abs(end[:, :3] - twin_track(tip)[:, :3, 3]).max() < 0.0003
        for i in range(5):
            hinge = np.linalg.inv(twin_track("Chest")) @ twin_track(f"Glass.{i}")
            assert abs(hinge[:, :3, 3] - hinge[0, :3, 3]).max() < 0.0001
            if name == "Attack":
                assert np.dot(hinge[0, :3, 0], hinge[30, :3, 0]) < 0.26
        if name == "Attack":
            for s in (-1, 1):
                bone = f"Finger.{s}.2"
                frame = rig.data.bones[bone].matrix_local
                point = np.array([*rig.data.bones[bone].head_local, 1]) + [
                    -0.021 * s,
                    -0.094,
                    0.002,
                    0,
                ]
                reach = (twin_track(bone) @ np.linalg.inv(np.array(frame)) @ point)[
                    :, 1
                ]
                assert np.argmin(reach) == 46 and reach[46] < -0.94
                assert twin_track(f"Palm.{s}")[44, 1, 3] < -0.49

    if actor == "subcanon_liora_seventh_apology":

        def liora_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {
            "Censer",
            "Reliquary",
            "Lace",
            "Mantle",
            "Stole",
            "Hand.-1",
            "Hand.1",
        } <= moving
        for s in [-1, 1]:
            hand = liora_track(f"Hand.{s}")
            wrist = np.linalg.inv(liora_track(f"Forearm.{s}")) @ hand
            assert np.ptp(wrist[:, :3, 3], axis=0).max() < 1e-4
            for i in range(5):
                finger = liora_track(f"Digit{s}_{i}")
                rel = np.linalg.inv(hand) @ finger
                assert np.ptp(rel[:, :3, 3], axis=0).max() < 1e-4
                assert np.ptp(rel[:, :3, :3], axis=0).max() > 0.015
            foot = liora_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.370) < 0.001
                assert 0.082 < np.ptp(foot[:, 2]) < 0.084
                assert np.ptp(foot[:, 0]) < 0.0001
                assert (
                    (abs(foot[:25, 2] - foot[0, 2]) < 0.0001).all()
                    if s < 0
                    else (abs(foot[24:, 2] - foot[0, 2]) < 0.0001).all()
                )
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
            for i in range(3):
                label = f"Horizon.{s}.{i}"
                assert label in moving
                mount = np.linalg.inv(liora_track("Chest")) @ liora_track(label)
                assert np.ptp(mount[:, :3, 3], axis=0).max() < 1e-4
                if name == "Attack":
                    assert np.ptp(mount[:, :3, :3], axis=0).max() > 0.8
        if name == "Attack":
            palm = liora_track("Digit1_1")[:, :3, 3]
            assert palm[:, 1].argmin() == 50 and abs(palm[50, 0]) < 0.027, palm[50]
            assert palm[50, 1] < -0.89 and 1.45 < palm[50, 2] < 1.52

    if actor == "della_quorum_unseated_cost":
        assert {
            "Brooch",
            *[f"Fall.{i}" for i in range(4)],
            *[f"Bond.{i}" for i in range(10)],
        } <= moving

        def bond_track(b):
            return np.array([f[b] for f in frames]).reshape(-1, 4, 4)

        seal = (np.linalg.inv(bond_track("Forearm.-1")) @ bond_track("Bond.0"))[
            :, :3, 3
        ]
        assert abs(seal - seal[0]).max() < 0.001
        if name == "Attack":
            for s in (-1, 1):
                foot = bond_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
            tip = bond_track("Bond.9")[:, :3, 3]
            assert (
                tip[:, 1].argmin() == 49
                and abs(tip[49, 0]) < 0.025
                and tip[49, 1] < -2.05
            )

    if actor == "orra_rain_in_ribs":
        assert {"Nape", "Laces", "Temple.1", "Temple.-1", "Tail.1", "Tail.-1"} <= moving

        def orra_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):

            def arm(part):
                return orra_track(f"{part}.{s}")

            assert {
                f"{part}.{s}"
                for part in ["Socket", "Lung", "Eave", "Pin", "Hand", "Talon"]
            } <= moving
            for a, b in [
                ("Socket", "Eave"),
                ("Eave", "Pin"),
                ("Hand", "Talon"),
                ("Forearm", "Hand"),
            ]:
                rel = np.linalg.inv(arm(a)) @ arm(b)
                assert np.ptp(rel[:, :3, 3], axis=0).max() < 0.0001
            if name == "Move":
                foot = arm("Foot")
                assert np.ptp(foot[:, 2, 3]) > 0.10 and np.ptp(foot[:, 1, 3]) > 0.39
            pulse = np.linalg.norm(arm("Shower")[:, :3, 0], axis=1)
            if name == "Attack":
                foot = arm("Foot")
                assert abs(foot - foot[0]).max() < 0.0001
                assert arm("Talon")[:, 1, 3].argmin() == 47
                assert pulse.argmax() == 47 and pulse[47] > 0.999
                assert (
                    np.ptp(
                        (np.linalg.inv(arm("Socket")) @ arm("Eave"))[:, :3, :3], axis=0
                    ).max()
                    > 0.65
                )
            else:
                assert pulse.max() < 0.001

    if actor == "eri_cinderglass_descendant_in_dispute":

        def eri_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        for hand, prop in [("Hand.-1", "Seal"), ("Hand.1", "Keyring")]:
            hold = np.linalg.inv(eri_track(hand)) @ eri_track(prop)
            assert abs(hold - hold[0]).max() < 0.0001
        if name == "Attack":
            for s in (-1, 1):
                foot = eri_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
            assert (
                np.linalg.norm(eri_track("Oak")[53, :3, 3] - [0, -2.317, 1.155]) < 0.001
            )
        if name == "Move":
            left, right = [eri_track(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(np.minimum(left[:, 2, 3], right[:, 2, 3])) < 0.112
            for ankle in [left, right]:
                assert np.ptp(ankle[:, 1, 3]) > 0.338
                assert np.ptp(ankle[:, 2, 3]) > 0.089

    if actor == "ilyen_doorborn_outer_age":

        def door_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            for i in range(4):
                finger = f"Finger.{s}.{i}"
                assert finger in moving
                hold = np.linalg.inv(door_track(f"Hand.{s}")) @ door_track(finger)
                assert abs(hold[:, :3, 3] - hold[0, :3, 3]).max() < 0.0001
            if name == "Attack":
                foot = door_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Move":
            l, r = [door_track(f"Foot.{s}") for s in (-1, 1)]
            assert np.max(l[:, 2, 3] - r[:, 2, 3]) > 0.075
            assert np.min(l[:, 2, 3] - r[:, 2, 3]) < -0.075
        # The door hinge is embedded in the chest. Check that the strike
        # arrives only after the door has opened past a right angle.
        hinge = np.linalg.inv(door_track("Chest")) @ door_track("Lintel")
        assert abs(hinge[:, :3, 3] - hinge[0, :3, 3]).max() < 0.0001
        for s in (-1, 1):
            wrist = f"Hand.{s}"
            forearm = f"Forearm.{s}"
            anchor = (
                rig.data.bones[forearm].matrix_local.inverted()
                @ rig.data.bones[wrist].head_local
            )
            end = door_track(forearm) @ np.array([*anchor, 1])
            assert abs(end[:, :3] - door_track(wrist)[:, :3, 3]).max() < 0.0003
        if name == "Attack":
            assert np.dot(hinge[0, :3, 0], hinge[24, :3, 0]) < 0
            reach = door_track("Finger.1.2")[:, 1, 3]
            assert reach[34] < -1.04 and reach[34] < reach.min() + 0.001

    if actor == "sava_quiet_thirteenth_auditor":

        def quiet_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Dissent", "Hand.-1", "Hand.1"} <= moving
        for s in [-1, 1]:
            hand = quiet_track(f"Hand.{s}")
            wrist = np.linalg.inv(quiet_track(f"Forearm.{s}")) @ hand
            assert np.ptp(wrist[:, :3, 3], axis=0).max() < 1e-4
            for i in range(5):
                finger = quiet_track(f"Sign{s}_{i}")
                rel = np.linalg.inv(hand) @ finger
                assert np.ptp(rel[:, :3, 3], axis=0).max() < 1e-4
                assert np.ptp(rel[:, :3, :3], axis=0).max() > 0.015
            foot = quiet_track(f"Foot.{s}")[:, :3, 3]
            if name == "Move":
                assert abs(np.ptp(foot[:, 1]) - 0.370) < 0.001
                assert 0.082 < np.ptp(foot[:, 2]) < 0.084
                assert np.ptp(foot[:, 0]) < 0.0001
                assert (
                    (abs(foot[:24, 2] - foot[0, 2]) < 0.0001).all()
                    if s < 0
                    else (abs(foot[23:, 2] - foot[0, 2]) < 0.0001).all()
                )
            else:
                assert np.ptp(foot, axis=0).max() < 0.0001
        for i in range(13):
            label = f"Ballot{i}"
            assert label in moving
            parent = "Arm.1" if i < 7 else "Forearm.1"
            rel = np.linalg.inv(quiet_track(parent)) @ quiet_track(label)
            assert np.ptp(rel[:, :3, 3], axis=0).max() < 1e-4
            if name == "Attack":
                assert np.ptp(rel[:, :3, :3], axis=0).max() > 0.081
        tip = quiet_track("Sign1_1")[:, :3, 3]
        if name == "Attack":
            assert tip[:, 1].argmin() == 48 and abs(tip[48, 0]) < 0.025
            assert tip[48, 1] < -1.05 and 1.56 < tip[48, 2] < 1.61

    if actor == "king_ash_without_country":
        assert {"Crown", *[f"Chair.{i}" for i in range(9)]} <= moving
        if name == "Attack":

            def court_track(b):
                return np.array([f[b] for f in frames]).reshape(-1, 4, 4)

            for s in (-1, 1):
                foot = court_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
            for i, k in enumerate((53, 57)):
                tip = court_track(f"Chair.{i}")[:, :3, 3]
                assert (
                    tip[:, 1].argmin() == k
                    and abs(tip[k, 0]) < 0.066
                    and tip[k, 1] < (-1.76 if i == 0 else -2.07)
                )

    if actor == "nyx_vey":
        assert {
            "Mandible",
            "Edict",
            "Fang",
            *[f"Ray.{i}" for i in range(13)],
            *[f"Nerve.{s}.{j}" for s in (-1, 1) for j in range(5)],
        } <= moving

        def signal_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        hold = np.linalg.inv(signal_track("Hand.-1")) @ signal_track("Edict")
        assert abs(hold[:, :3, 3] - hold[0, :3, 3]).max() < 0.0001
        if name == "Attack":
            for s in (-1, 1):
                foot = signal_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
            tip = signal_track("Fang")[:, :3, 3]
            assert (
                tip[:, 1].argmin() == 43
                and abs(tip[43, 0]) < 0.06
                and tip[43, 1] < -1.76
            )

    if actor == "dravik_soot":

        def dravik_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        hold = np.linalg.inv(dravik_track("Hand.-1")) @ dravik_track("Wrench")
        assert np.ptp(hold, axis=0).max() < 0.0001
        if name == "Attack":
            for s in (-1, 1):
                foot = dravik_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
            press = np.linalg.inv(dravik_track("Hand.1")) @ dravik_track("Ram")
            assert np.linalg.norm(press[28, :3, 3] - press[0, :3, 3]) > 0.19
            fist = dravik_track("Ram")[28] @ np.array([0, 0.2, 0, 1])
            tip = dravik_track("Wrench")[57] @ np.array([0.178, 1.114, 0, 1])
            assert abs(fist[0] - 0.452) < 0.579 and 1.56 < -fist[1] < 2.166, fist
            assert (
                abs(tip[0] + 0.245) < 0.579
                and 2.0 < -tip[1] < 2.166
                and 0.1 < tip[2] < 0.24
            ), tip
            assert (
                dravik_track("Wrench")[43, 2, 3] - dravik_track("Wrench")[57, 2, 3] > 1
            )

    if actor == "prince_thirteen_throats":
        assert {
            f"{part}.{i}" for i in range(13) for part in ("Neck", "Vote", "Jaw")
        } <= moving
        if name == "Attack":

            def vote_track(b):
                return np.array([f[b] for f in frames]).reshape(-1, 4, 4)

            for side in (-1, 1):
                foot = vote_track(f"Foot.{side}")
                assert abs(foot - foot[0]).max() < 0.0001
            assert vote_track("Jaw.12")[55, 1, 3] < -1.31
            assert (
                vote_track("Jaw.12")[:, 1, 3].argmin() == 55
                and abs(vote_track("Jaw.12")[55, 0, 3]) < 0.10
            )

    if actor == "pellin_tin":

        def tin_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for hand, prop in [("Hand.-1", "Cup"), ("Hand.1", "Pipette")]:
            hold = np.linalg.inv(tin_track(hand)) @ tin_track(prop)
            assert np.ptp(hold, axis=0).max() < 0.0001
        if name == "Attack":
            for s in (-1, 1):
                foot = tin_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
            for i in range(9):
                j = i - 4
                water = tin_track(f"Water.{i}")
                assert abs(water[48 + abs(j), 1, 3] + 2.177 - abs(j) * 0.047) < 0.0001
                assert abs(water[48 + abs(j), 0, 3] - 0.143 * j) < 0.0001
            assert (
                np.linalg.norm(tin_track("Water.4")[48, :3, 3] - [0, -2.177, 0.043])
                < 0.001
            )
            ripple = tin_track("Ripple")
            assert np.linalg.norm(ripple[51, :3, 3] - [0, -2.177, 0.007]) < 0.001
            assert np.linalg.norm(ripple[51, :3, 0]) > 0.99
            mug = np.linalg.inv(tin_track("Cup")) @ tin_track("Reservoir")
            assert np.linalg.norm(mug[48, :3, 3] - mug[0, :3, 3]) > 0.13

    if actor == "ruun_mallow":

        def ruun_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            prop = f"Fan.{s}"
            assert {
                prop,
                f"Ribbon.{s}",
                f"Braid.{s}",
                *[f"Quill.{s}.{i}" for i in range(7)],
            } <= moving
            hold = np.linalg.inv(ruun_track(f"Hand.{s}")) @ ruun_track(prop)
            assert abs(hold[:, :3, 3] - hold[0, :3, 3]).max() < 0.0001
            if name == "Attack":
                foot = ruun_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
                left, right = [ruun_track(f"Quill.{s}.{i}")[44, :3, 1] for i in [0, 6]]
                assert np.dot(left, right) < 0.11
        if name == "Attack":
            assert ruun_track("Fan.1")[44, 1, 3] < -0.646
            middle = ruun_track("Quill.1.3")
            reach = middle[:, 1, 3] + 0.394 * middle[:, 1, 1]
            assert int(np.argmin(reach)) in range(40, 45)
            assert reach[42] < -1.39
        if name == "Victory":
            # Keep both sets of feather vanes clear when the arms rise.
            tips = []
            for s in (-1, 1):
                tracks = [ruun_track(f"Quill.{s}.{i}") for i in range(7)]
                tips.append(
                    np.stack(
                        [
                            m[:, :3, 3] + (0.394 - 0.021 * abs(3 - i)) * m[:, :3, 1]
                            for i, m in enumerate(tracks)
                        ],
                        axis=1,
                    )
                )
            gap = np.linalg.norm(
                tips[0][:, :, None, :] - tips[1][:, None, :, :], axis=3
            )
            assert gap.min() > 0.123

    if actor == "elva_lehr":

        def lehr_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Lens", "Sample", "Bubble", "Star.1", "Braid.-1", "Apron"} <= moving
        for s, label in [(-1, "Sample"), (1, "Lens")]:
            hand = lehr_track(f"Hand.{s}")
            rel = np.linalg.inv(hand) @ lehr_track(label)
            assert abs(rel[:, :3, 3] - rel[0, :3, 3]).max() < 0.0001
            if name == "Attack":
                foot = lehr_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
        rim = lehr_track("Bubble")[:, :3, 3]
        refract = np.linalg.norm(lehr_track("Prism")[:, :3, 0], axis=1)
        if name == "Attack":
            assert rim[:, 1].argmin() == 48 and abs(rim[48, 0]) < 0.025
            assert rim[48, 1] < -1.386 and 1.598 < rim[48, 2] < 1.662
            assert refract.argmax() == 48 and 15.99 < refract.max() < 16.01
        else:
            assert refract.max() < (9.01 if name == "Victory" else 1.01)
        # The glass stays away from her face when she checks the flaw.
        assert np.linalg.norm(lehr_track("Head")[:, :3, 3] - rim, axis=1).min() > 0.57

    if actor == "osric_pair":
        assert {
            "Elm",
            "Ash",
            "Skirt.1",
            "Queue",
            "Tippet",
            "Fringe.-1",
            "Sprig.-1",
            "Sprig.1",
        } <= moving

        def osric_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        for s, prop in [(-1, "Ash"), (1, "Elm")]:
            hold = np.linalg.inv(osric_track(f"Hand.{s}")) @ osric_track(prop)
            assert abs(hold[:, :3, :] - hold[0, :3, :]).max() < 0.0001
            if name == "Attack":
                foot = osric_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
                sprig = osric_track(f"Sprig.{s}")
                assert (
                    np.linalg.norm(sprig[43, :3, 0]) > 0.99
                    and np.linalg.norm(sprig[0, :3, 0]) < 0.001
                )
                assert osric_track(prop)[:, 1, 3].argmin() == 45

    if actor == "tavi_spool":
        assert {
            "Winder",
            "Maps",
            "Satchel",
            "Tail.1",
            *[f"Road.{i}" for i in range(12)],
        } <= moving

        def tavi_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        for hand, prop in [("Hand.-1", "Winder"), ("Hand.1", "Maps")]:
            hold = np.linalg.inv(tavi_track(hand)) @ tavi_track(prop)
            assert abs(hold[:, :3, 3] - hold[0, :3, 3]).max() < 0.0001
        if name == "Attack":
            for s in (-1, 1):
                foot = tavi_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
            assert (
                tavi_track("Road.11")[41, 1, 3] < tavi_track("Road.11")[0, 1, 3] - 0.66
            )
            tip = tavi_track("Road.11")[:, :3, 3]
            assert (
                tip[:, 1].argmin() == 43
                and abs(tip[43, 0]) < 0.06
                and tip[43, 1] < -1.78
            )

    if actor == "ren_venn":

        def ren_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        for hand, prop in [("Hand.-1", "Stylus"), ("Hand.1", "Tablet")]:
            hold = np.linalg.inv(ren_track(hand)) @ ren_track(prop)
            assert abs(hold - hold[0]).max() < 0.0001
        if name == "Attack":
            for s in (-1, 1):
                foot = ren_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
            assert (
                np.linalg.norm(ren_track("Script.1")[43, :3, 3] - [0, -2.168, 1.283])
                < 0.001
            )

    if actor == "bram_kettle":
        assert {"Kettle", "Ladle", "Tie.1", "Lid"} <= moving

        def bram_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        for hand, prop in [("Hand.-1", "Kettle"), ("Hand.1", "Ladle")]:
            hold = np.linalg.inv(bram_track(hand)) @ bram_track(prop)
            assert abs(hold[:, :3, 3] - hold[0, :3, 3]).max() < 0.0001
        if name == "Attack":
            for s in (-1, 1):
                foot = bram_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
            assert bram_track("Ladle")[42, 1, 3] < -0.622
            assert "Steam.3" in moving

    if actor == "sella_fen":
        assert {"Cradle", "Rush.1", "Rush.-1", "Cowl.1", "Knot"} <= moving

        def fen_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        for s in [-1, 1]:
            hold = np.linalg.inv(fen_track(f"Hand.{s}")) @ fen_track("Cradle")
            assert abs(hold - hold[0]).max() < 0.0001
            if name == "Attack":
                sole = fen_track(f"Foot.{s}")
                assert abs(sole - sole[0]).max() < 0.0001
        if name == "Attack":
            basket = fen_track("Cradle")[:, :3, 3]
            assert (
                basket[:, 1].argmin() == 46
                and basket[46, 1] < -0.852
                and 1.33 < basket[46, 2] < 1.36
            )

    if actor == "iven_slack":
        assert {
            "Earring",
            "Loop",
            "Apron.1",
            *[f"Rope.{j:02}" for j in range(24)],
            *[f"Signal.{j}" for j in range(4)],
        } <= moving

        def iven_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        for hand, prop in [("Hand.-1", "Rope.00"), ("Hand.1", "Loop")]:
            hold = np.linalg.inv(iven_track(hand)) @ iven_track(prop)
            assert abs(hold[:, :3, 3] - hold[0, :3, 3]).max() < 0.0001
        if name == "Attack":
            for s in (-1, 1):
                foot = iven_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
            assert iven_track("Loop")[:, 1, 3].argmin() == 36

    if actor == "edris_fold":
        assert {
            "Ledger",
            "Pen",
            "Satchel",
            "Tail.1",
            *[f"Leaf.{i}" for i in range(11)],
        } <= moving

        def edris_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        for hand, prop in [("Hand.-1", "Ledger"), ("Hand.1", "Pen")]:
            hold = np.linalg.inv(edris_track(hand)) @ edris_track(prop)
            assert abs(hold[:, :3, 3] - hold[0, :3, 3]).max() < 0.0001
        if name == "Attack":
            for s in (-1, 1):
                foot = edris_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
            assert edris_track("Leaf.10")[40, 0, 0] < -0.45

    if actor == "maw_behind_mercy":

        def grasp(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Jaw", "Eclipse", "Tendril.1", "Fold.1", "Fray.-1"} <= moving
        for i, side in [(1, -1), (1, 1), (2, -1), (2, 1), (3, -1), (3, 1), (4, 1)]:
            stem = f"{i}.{side}"
            palm = grasp(f"Palm.{stem}")
            for j in range(5):
                nameplate = f"Clasp.{stem}.{j}"
                assert nameplate in moving
                local = np.linalg.inv(palm) @ grasp(nameplate)
                assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
                assert np.ptp(local[:, :3, :3], axis=0).max() > 0.05
        if name == "Attack":
            for side in [-1, 1]:
                tip = grasp(f"Clasp.1.{side}.2")[:, :3, 3]
                print("Tip", side, tip[:, 1].argmin(), tip[:, 1].min(), tip[51])
                assert tip[:, 1].argmin() == 51
                assert tip[51, 1] < -1.8 and 1.8 < tip[51, 2] < 2.15
                assert 0.16 < side * tip[51, 0] < 0.38
            reveal = np.linalg.inv(grasp("Head")) @ grasp("Eclipse")
            assert np.linalg.norm(reveal[51, :3, 3] - reveal[0, :3, 3]) > 0.21

    if actor == "warm_cairn_ram":

        def ram(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for index, f in enumerate(frames):
            assert (
                min(
                    abs(f[a + "." + str(s) + ".Hoof"][11] - 0.149)
                    for a in ("Fore", "Rear")
                    for s in (-1, 1)
                )
                < 0.0001
            ), (name, index)
        if name == "Attack":
            skull = ram("Head")
            assert skull[46, 1, 3] < -2.57
            assert abs(skull[46, 0, 3]) < 0.01
            for side, beat in ((-1, 12), (1, 20)):
                raised = ram(f"Fore.{side}.Hoof")[:, 2, 3]
                other = ram(f"Fore.{-side}.Hoof")[:, 2, 3]
                assert raised[beat] > 0.25 and other[beat] < 0.15
                assert raised[20 if side < 0 else 30] < 0.15
            for s in (-1, 1):
                for i in range(5):
                    fault = np.linalg.inv(skull) @ ram(f"Fault.{s}.{i}")
                    glow = np.linalg.norm(fault[:, :3, 3] - fault[0, :3, 3], axis=1)
                    assert (
                        glow[6 + 3 * i] < 0.0001
                        and glow[11 + 3 * i] > 0.018
                        and glow[46] > 0.018
                        and glow[57 + i] < 0.0001
                    )

    if actor == "ironroot_auroch":

        def auroch_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        steps = [
            auroch_track(f"{end}.{s}.Hoof") for s in (-1, 1) for end in ("Fore", "Hind")
        ]
        assert (
            np.array([abs(foot[:, 2, 3] - 0.183) < 0.0001 for foot in steps])
            .sum(axis=0)
            .min()
            >= 2
        )
        if name == "Attack":
            assert auroch_track("Root")[:, 1, 3].argmin() == 46
            for foot in steps:
                assert np.ptp(foot[42:56, :3, 3], axis=0).max() < 0.0001
                assert abs(foot[46, 1, 3] - foot[0, 1, 3] + 0.666) < 0.0001
            assert (
                auroch_track("Head")[54, 2, 3] - auroch_track("Head")[40, 2, 3] > 0.26
            )
            # Check both horn tips in the world-space contact lanes.
            skull = auroch_track("Head")
            for frame, s, offset in [(35, -1, -0.78), (46, 1, 0.46)]:
                tip = (
                    skull[frame]
                    @ np.linalg.inv(skull[0])
                    @ np.array([1.514 * s, -1.557, 2.282, 1])
                )
                assert abs(tip[0] - offset) < 0.85 and 2.25 < -tip[1] < 3.071, (
                    frame,
                    tip,
                )

    if actor == "sapmirror_lynx":
        assert {"Sail.2", "Mirror.-1", "Plume.1"} <= moving
        if name == "Attack":
            assert "Fore.1.Paw" in moving

            def lynx_track(n):
                return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

            wave = np.linalg.inv(lynx_track("Root")) @ lynx_track("Undertow")
            assert wave[26, 1, 3] - wave[0, 1, 3] < -0.116
            swipe = lynx_track("Fore.1.Paw")
            assert swipe[26, 2, 3] > 0.57 and swipe[38, 1, 3] < -1.248
            assert swipe[26, 0, 3] - swipe[41, 0, 3] > 0.54
            assert lynx_track("Fore.-1.Paw")[38, 2, 3] < 0.10

    if actor == "kessa_pale_absence_clerk":
        assert {
            "Index",
            "Page.0",
            "Page.16",
            "Pen case",
            "Tail.1",
            *[f"Exclusion.{i}" for i in range(4)],
        } <= moving

        def kessa_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        for hand, prop in [("Hand.-1", "Index"), ("Hand.1", "Page.0")]:
            hold = np.linalg.inv(kessa_track(hand)) @ kessa_track(prop)
            assert abs(hold[:, :3, :] - hold[0, :3, :]).max() < 0.0001
        if name == "Attack":
            for s in (-1, 1):
                foot = kessa_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
            point = kessa_track("Index")
            blank = kessa_track("Exclusion.2")
            dx, dy, dz = point[0, :3, 3] - blank[0, :3, 3]
            assert abs(dx) < 0.115 and dy < -0.008 and abs(dz) < 0.066
            assert point[:, 1, 3].argmin() == 37
            for j in range(4):
                mark = kessa_track(f"Exclusion.{j}")
                scale = np.linalg.norm(mark[:, :3, 0], axis=1)
                assert scale[0] < 0.04 and scale[38] > 0.95
        for j in range(16):
            a = kessa_track(f"Page.{j}")[:, :3, 3]
            b = kessa_track(f"Page.{j+1}")[:, :3, 3]
            assert abs(np.linalg.norm(a - b, axis=1) - 0.759 / 16).max() < 0.001

    if actor == "prism_larva":
        assert {f"Shadow.{i}" for i in range(7)} <= moving
        if name == "Attack":

            def depth_prism(frame):
                return np.array(frame["Head"]).reshape(4, 4)[1, 3]

            assert depth_prism(frames[42]) < depth_prism(frames[0]) - 0.45

    if actor == "rime_ferret":

        def ferret(joint):
            return np.array([f[joint] for f in frames]).reshape(-1, 4, 4)

        # The meltwater bead hangs from the jaw through the charge and recoil.
        pin = np.linalg.inv(ferret("Jaw")) @ ferret("Melt")
        assert np.max(np.ptp(pin[:, :3, 3], axis=0)) < 0.0001
        assert "Melt" in moving
        brush = [ferret(f"Brush.{j}")[:, :3, 3] for j in range(7)]
        for a, b in zip(brush, brush[1:]):
            assert np.ptp(np.linalg.norm(a - b, axis=1)) < 0.0001
        if name == "Attack":
            tip = ferret("Melt")[:, :3, 3]
            print("Rime contact", tip[40], flush=True)
            assert tip[16, 1] > tip[0, 1] + 0.2
            assert tip[40, 1] < -2.24 and abs(tip[40, 0]) < 0.04
            for s in (-1, 1):
                for axis in ("Rear", "Fore"):
                    assert np.ptp(ferret(f"{axis}.{s}.Paw")[23:41, 2, 3]) > 0.078

    if actor == "stonejaw_vixen":

        def vixen_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Brush.6", "Ear.1", "Jaw"} <= moving
        if name == "Attack":
            a = vixen_track("Head")
            b = vixen_track("Jaw")
            gape = np.linalg.inv(a) @ b
            assert np.linalg.norm(gape[32, :3, :3] - gape[41, :3, :3]) > 0.71
            assert np.linalg.norm(vixen_track("Echo.1")[39, :3, 1]) > 0.4
            assert vixen_track("Fore.-1.Paw")[41, 1, 3] < -1.14

    if actor == "hymn_eel":

        def eel_track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert {"Head", "Halo", "Song.5", "Tail.12", "Hand.-1", "Veil.1"} <= moving
        for parent, child in [
            ("Head", "Halo"),
            ("Forearm.1", "Veil.1"),
            ("Tail.11", "Tail.12"),
            ("Song.4", "Song.5"),
        ]:
            local = np.linalg.inv(eel_track(parent)) @ eel_track(child)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 0.0001
            assert np.ptp(local[:, :3, :3], axis=0).max() > 0.01
        if name == "Attack":
            tip = eel_track("Song.5")[:, :3, 3]
            assert tip[:, 1].argmin() == 43
            assert (
                abs(tip[43, 0]) < 0.08 and tip[43, 1] < -2.2 and 1.2 < tip[43, 2] < 1.25
            )
            assert tip[26, 2] > 2.3
            for side in [-1, 1]:
                hand = eel_track(f"Hand.{side}")[:, 1, 3]
                assert hand[43] < -1.10

    if actor == "heel_crab":

        def heel_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        toes = [heel_track(f"Toe.{i}.{s}.Tip") for i in range(12) for s in (-1, 1)]
        ground = np.array([abs(toe[:, 2, 3] - 0.147) < 0.0001 for toe in toes])
        assert ground.sum(axis=0).min() >= 8
        if name == "Attack":
            for toe in toes:
                assert np.ptp(toe[42:53, :3, 3], axis=0).max() < 0.0001
            for s in (-1, 1):
                claw = heel_track(f"Pincer.{s}")
                assert np.max(abs(claw[46, :3, 3] - [s * 0.225, -1.77, 0.166])) < 0.001
            dust = heel_track("Dust")
            assert np.max(abs(dust[46, :3, 3] - [0, -2.11, 0.014])) < 0.001
            assert np.linalg.norm(dust[46, :3, 0]) > 0.99
            assert np.linalg.norm(dust[42, :3, 0]) < 0.001

    if actor == "enoch_last_lamplighter":
        assert {
            "Ladder",
            "Lantern",
            "Satchel",
            "Tail.1",
            *[f"Oracle.{i}" for i in range(6)],
            *[f"Shutter.{i}" for i in range(6)],
        } <= moving

        def enoch_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        for hand, prop in [("Hand.-1", "Ladder"), ("Hand.1", "Lantern")]:
            hold = np.linalg.inv(enoch_track(hand)) @ enoch_track(prop)
            assert abs(hold[:, :3, 3] - hold[0, :3, 3]).max() < 0.0001
        if name == "Attack":
            for s in (-1, 1):
                foot = enoch_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
            assert enoch_track("Shutter.3")[:, 1, 3].argmin() == 39

    if actor == "liria_whelp":
        assert {"Cord.8", "Tin", "Shawl", "Charm.1"} <= moving

        def liria_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            hold = (
                liria_track(f"Cord.{8+s*8}")[:, :3, 3]
                - liria_track(f"Hand.{s}")[:, :3, 3]
            )
            assert abs(hold - hold[0]).max() < 0.0001
            wrist = (
                np.linalg.inv(liria_track(f"Forearm.{s}")) @ liria_track(f"Hand.{s}")
            )[:, :3, 3]
            assert abs(wrist - wrist[0]).max() < 0.0001
            if name == "Attack":
                foot = liria_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
                assert liria_track("Cord.8")[:, 1, 3].argmin() == 43

    if actor == "harlowe_nitt":
        assert {"Wick", "Lantern", "Flask", "Beard", "Cord"} <= moving

        def harlowe_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        hold = np.linalg.inv(harlowe_track("Hand.1")) @ harlowe_track("Lantern")
        assert abs(hold[:, :3, 3] - hold[0, :3, 3]).max() < 0.0001
        if name == "Attack":
            for s in (-1, 1):
                foot = harlowe_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
            lamp = harlowe_track("Wick")[:, 1, 3]
            assert lamp.argmin() == 42 and lamp[42] < -1.1

    if actor == "bessie_surl":
        assert {
            "Clapper",
            "Winch",
            "Lead.06",
            "Drift",
            "Braid",
            "Compass",
            "Glass",
            "Oilskin.1",
        } <= moving

        def bessie_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        for hand, prop in [
            ("Hand.-1", "Winch"),
            ("Hand.1", "Bell"),
            ("Bell", "Clapper"),
        ]:
            hold = np.linalg.inv(bessie_track(hand)) @ bessie_track(prop)
            assert abs(hold[:, :3, 3] - hold[0, :3, 3]).max() < 0.0001
        if name == "Attack":
            for s in (-1, 1):
                foot = bessie_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
            assert bessie_track("Clapper")[:, 1, 3].argmin() == 42

    if actor == "ulla_spadeley":
        assert {"Leaf", "Braid.1", "Hamper.-1"} <= moving

        def ulla_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        for s, prop in [(-1, "Spade"), (1, "Pear")]:
            hold = np.linalg.inv(ulla_track(f"Hand.{s}")) @ ulla_track(prop)
            assert abs(hold - hold[0]).max() < 0.0001
            if name == "Attack":
                foot = ulla_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Attack":
            assert ulla_track("Spade")[:, 1, 3].argmin() == 38

    if actor == "dolly_warmwell":
        assert {"Bowl", "Keys", "Ticket", "Broth"} <= moving

        def dolly_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        bowl = dolly_track("Bowl")
        for s in (-1, 1):
            hold = np.linalg.inv(bowl) @ dolly_track(f"Hand.{s}")
            assert abs(hold - hold[0]).max() < 0.0001
            if name == "Attack":
                foot = dolly_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
                assert bowl[:, 1, 3].argmin() == 45

    if actor == "ash_husk" and name == "Attack":
        # The two grazes alternate. Both hands lead together on the third beat.
        def husk_track(part):
            return np.array([f[part] for f in frames]).reshape(-1, 4, 4)

        for side, graze in ((-1, 25), (1, 32)):
            hand = husk_track(f"Hand.{side}")
            other = husk_track(f"Hand.{-side}")
            assert hand[graze, 1, 3] < other[graze, 1, 3] - 0.3
            assert hand[41, 1, 3] < -0.8 and abs(hand[41, 0, 3]) < 0.3
            for parent, child in (("Forearm", "Drape"), ("Hand", "Fingers")):
                joint = np.linalg.inv(husk_track(f"{parent}.{side}")) @ husk_track(
                    f"{child}.{side}"
                )
                assert np.ptp(joint[:, :3, 3], axis=0).max() < 0.0001
                assert np.ptp(joint[:, :3, :3], axis=0).max() > 0.4
    if actor == "reva_sinter":

        def reva_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        cup = reva_track("Cup")
        for s in (-1, 1):
            grip = np.linalg.inv(cup) @ reva_track(f"Hand.{s}")
            assert abs(grip - grip[0]).max() < 0.0001
            if name == "Attack":
                foot = reva_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
        if name == "Attack":
            spray = reva_track("Cinder")
            assert abs(spray[42, :3, 3] - [0, -2.18, 0.109]).max() < 0.001
            assert np.linalg.norm(spray[42, :3, 0]) > 0.99
            assert np.linalg.norm(spray[46, :3, 0]) < 0.001

    if actor == "sime_brockden":
        assert {"Brick", "Nose", "Whisker.1", "Paper"} <= moving

        def sime_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        parcel = sime_track("Brick")
        for s in (-1, 1):
            hold = np.linalg.inv(parcel) @ sime_track(f"Hand.{s}")
            assert abs(hold - hold[0]).max() < 0.0001
            if name == "Attack":
                foot = sime_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
                assert parcel[:, 1, 3].argmin() == 38

    if actor == "merrit_knoxall":

        def kiln_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Bellows", "Board", "Sack", "Belt jar"} <= moving
        if name == "Attack":
            for s in (-1, 1):
                foot = kiln_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
                a = kiln_track("Board" if s < 0 else "Bellows")
                hand = np.linalg.inv(a) @ kiln_track(f"Hand.{s}")
                assert abs(hand - hand[0]).max() < 0.0001
            assert np.linalg.norm(kiln_track("Sack")[22, :3, 1]) > 1.2
            plume = kiln_track("Exhale")
            assert np.linalg.norm(plume[41, :3, 1]) > 0.99

    if actor == "gorse_waylan":
        assert {"Station.7", "Ribbon.1", "Ear.-1", "Whisker.1"} <= moving

        def gorse_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        if name == "Attack":
            assert gorse_track("Station.7")[:, 1, 3].argmin() == 37
            for s in (-1, 1):
                foot = gorse_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
                a = gorse_track(f"Hand.{s}")[:, :3, 3]
                b = gorse_track(f"Station.{7+s*7}")[:, :3, 3]
                assert np.ptp(b - a, axis=0).max() < 0.0001

    if actor == "brackish_mimic":

        def brackish_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        if name == "Attack":
            tip = brackish_track("Breaker")[:, :3, 3]
            assert (
                tip[:, 1].argmin() == 42
                and abs(tip[42, 1] + 2.38) < 0.001
                and abs(tip[42, 0]) < 0.001
            )
            assert brackish_track("Back")[42, 1, 3] > 0.22
            for s in (-1, 1):
                foot = brackish_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
            crest = np.linalg.norm(brackish_track("Surf")[:, :3, 1], axis=1)
            assert crest[42] > 0.99 and crest[23] < 0.01 and crest[54] < 0.01

    if actor == "ash_tenant":

        def tenant_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        assert {"Door", "Grip.-1", "Grip.1"} <= moving
        if name == "Attack":
            hatch = np.linalg.inv(tenant_track("Kiln")) @ tenant_track("Door")
            assert np.ptp(hatch[:, :3, 3], axis=0).max() < 0.0001
            assert np.linalg.norm(hatch[31, :3, :3] - hatch[60, :3, :3]) > 2.1
            for s in (-1, 1):
                foot = tenant_track(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
                hand = tenant_track(f"Grip.{s}")[:, :3, 3]
                assert s * hand[21, 0] > 1.15 and hand[:, 1].argmin() == 42
                assert 0.12 < s * hand[42, 0] < 0.14 and hand[42, 1] < -1.54
                assert 1.62 < hand[42, 2] < 1.66

    if actor == "mire_bucket_crab":
        # Check both pins in bind space. Re-import can reorient bone axes.
        bucket = np.array([f["Bucket"] for f in frames]).reshape(-1, 4, 4)
        handle = np.array([f["Handle"] for f in frames]).reshape(-1, 4, 4)
        # Blender local Y joins the two rivets.
        pins = np.linalg.inv(bucket) @ handle
        assert np.max(abs(pins[:, :, [1, 3]] - pins[0][:, [1, 3]])) < 0.0001, name

    if actor == "cairn_rack" and name == "Attack":
        # Track the leading tine in rig space (+X forward), before Yard scaling.
        head = np.array([f["Head"] for f in frames]).reshape(-1, 4, 4)
        tine = (head @ np.linalg.inv(head[0]) @ [-0.368, -0.67, 2.545, 1])[:, :3]
        assert tine[:, 0].argmax() == 28, tine[26:31]
        assert np.allclose(tine[28], [1.906, 0, 1.251], atol=0.01), tine[28]

    if actor == "iri_north":

        def glasswood(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        assert "neutral_bone" not in rig.pose.bones
        for parent, child in [
            ("Hand.-1", "Mirror"),
            ("Mirror", "Horizon"),
            ("Body", "Case"),
            ("Body", "Watch"),
            ("Head", "Lock"),
        ]:
            local = np.linalg.inv(glasswood(parent)) @ glasswood(child)
            assert abs(local[:, :3, 3] - local[0, :3, 3]).max() < 0.0001
            if child == "Mirror":
                assert abs(local - local[0]).max() < 0.0001
        if name == "Attack":
            for side in (-1, 1):
                foot = glasswood(f"Foot.{side}")
                assert abs(foot - foot[0]).max() < 0.0001
            assert np.ptp(glasswood("Horizon")[:, 2, 3]) > 0.41
        for i in range(7):
            road = glasswood(f"Road.{i}")
            size = np.linalg.norm(road[:, :3, 0], axis=1) / 10.24
            if name == "Attack":
                assert np.flatnonzero(size > 0.999)[0] == 35 + 2 * i
                assert size[49 + 2 * i] < 0.001
                assert (
                    abs(
                        road[35 + 2 * i, :3, 3]
                        - [0, -1.13 - i * 0.175, 0.98 - 0.023 * (6 - i)]
                    ).max()
                    < 0.0001
                )
            else:
                assert size.max() < 0.001

    if actor == "netta_aster":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [("Spine", "Head"), ("Body", "Spine")] + [
            (f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)
        ]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.max(np.abs(local[:, :3, 3] - local[0, :3, 3])) < 1e-4
        case = M["Case"]
        grip = np.linalg.inv(case) @ M["Hand.-1"]
        assert np.abs(grip - grip[0]).max() < 1e-5
        if name == "Attack":
            corner = (
                case @ np.linalg.inv(case[0]) @ np.array([-0.325, -0.342, 0.514, 1])
            )
            print("Case", corner[47], corner[:, 1].argmin())
            assert np.linalg.norm(corner[47, :3] - [0, -1.69, 0.99]) < 0.002
            assert corner[:, 1].argmin() == 47
            assert np.ptp(M["Bell.2"][:, 2, 3]) > 0.171

    if actor == "censer_bat":

        def airborne_joint(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        pivot = airborne_joint("Root")[:, :3, 3]
        bell = airborne_joint("Censer")[:, :3, 3]
        assert abs(np.linalg.norm(pivot - bell, axis=1) - 1.08).max() < 0.0001
        for side in (-1, 1):
            wrist = airborne_joint(f"Wrist.{side}")
            elbow = wrist[:, :3, 3]
            for i in range(5):
                ray = airborne_joint(f"Ray.{side}.{i}")[:, :3, 3]
                assert np.ptp(np.linalg.norm(ray - elbow, axis=1)) < 0.0001
            assert np.ptp(ray[:, 2]) > 0.24
        if name == "Attack":
            assert abs(bell[50] - [0, -2.38, 1.00]).max() < 0.001
            assert bell[22, 1] > 0.95 and bell[70, 1] > -0.065

    if actor == "cairn_maggot":

        def cairn_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        if name == "Attack":
            jaw = cairn_track("Head")[:, :3, 3]
            assert np.linalg.norm(jaw[44] - [0, -1.847, 0.685]) < 0.015
            assert jaw[25, 1] > -0.4 and jaw[44, 1] < -1.84
            for i in range(4):
                for side in (-1, 1):
                    foot = cairn_track(f"Crag.{i}.{side}.Foot")
                    assert abs(foot - foot[0]).max() < 0.0001

    if actor == "brant_glasswick":

        def posed_cut(k):
            return np.array([f[k] for f in frames]).reshape(-1, 4, 4)

        tray = posed_cut("Box")
        for s in (-1, 1):
            wrist = posed_cut(f"Hand.{s}")
            local = np.linalg.inv(tray) @ wrist
            assert abs(local - local[0]).max() < 1e-4
            lengths = np.stack(
                [posed_cut(f"{n}.{s}")[:, :3, 3] for n in ("Arm", "Forearm", "Hand")]
            )
            assert (
                np.ptp(np.linalg.norm(np.diff(lengths, axis=0), axis=2), axis=1).max()
                < 1e-4
            )
            if name != "Move":
                foot = posed_cut(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 1e-4
        glint = posed_cut("Glint")
        size = np.linalg.norm(glint[:, :3, 0], axis=1)
        if name == "Attack":
            beam = posed_cut("Reflection")
            assert abs(glint[39, :3, 3] - [0, -2.48, 1.83]).max() < 0.0005
            assert (
                abs(beam[39, :3, 3] + beam[39, :3, 1] - glint[39, :3, 3]).max() < 0.0005
            )
            assert size[27] < 0.001 and size[39] > 0.99 and size[47] < 0.001
            lid = np.linalg.inv(tray) @ posed_cut("Lid")
            assert (lid[0, :3, 1] @ lid[22, :3, 1]) < -0.1
            wheel = np.linalg.inv(posed_cut("Axle")) @ posed_cut("Wheel")
            assert (wheel[25, :3, 1] @ wheel[34, :3, 1]) < -0.999
            assert (wheel[25, :3, 1] @ wheel[43, :3, 1]) > 0.999
        else:
            assert size.max() < 0.001

    if actor == "kaia_whet":

        def mitt_track(joint):
            return np.array([frame[joint] for frame in frames]).reshape(-1, 4, 4)

        for side in ("1", "-1"):
            grip = np.linalg.inv(mitt_track("Hand." + side)) @ mitt_track(
                "Mitt." + side
            )
            assert np.abs(grip - grip[0]).max() < 0.00001
        if name == "Attack":
            mitt = mitt_track("Mitt.-1")
            toe = (
                mitt
                @ np.linalg.inv(mitt[0])
                @ np.array([-16.886 / 543, -314 / 543, 617 / 543, 1])
            )
            assert np.linalg.norm(toe[49, :3] - [0, -1.38, 0.81]) < 0.002
            assert toe[:, 1].argmin() == 49

    if actor == "etty_glasswick":
        assert "neutral_bone" not in rig.pose.bones

        def glass(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for parent, child in [
            ("Hand.-1", "Pipe"),
            ("Pipe", "Bell mouth"),
            ("Hand.1", "Flask"),
        ]:
            local = np.linalg.inv(glass(parent)) @ glass(child)
            assert abs(local - local[0]).max() < 0.0001
        start = glass("Pipe")[:, :3, 3]
        axis = glass("Bell mouth")[:, :3, 3] - start
        rel = glass("Flask")[:, :3, 3] - start
        t = np.clip(np.sum(rel * axis, axis=1) / (1.322**2), -0.294, 1)
        gap = np.linalg.norm(rel - t[:, None] * axis, axis=1)
        assert gap.min() > 0.104, (name, gap.min(), gap.argmin())
        shoulder = np.linalg.inv(glass("Chest")) @ glass("Arm.-1")
        reach = np.linalg.norm(shoulder[:, :3, 3] - shoulder[0, :3, 3], axis=1)
        assert reach.max() < 0.0001
        if name == "Attack":
            for side in (-1, 1):
                foot = glass(f"Boot.{side}")
                assert abs(foot - foot[0]).max() < 0.0001
            bell = glass("Bell mouth")[:, :3, 3]
            assert abs(bell[43] - [0, -2.14, 1.21]).max() < 0.0001, bell[43]
            assert bell[:, 1].argmin() == 43
            assert bell[27, 1] > -1.82 and bell[59, 1] > -1.82

    if actor == "perris_hake":

        def registry(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for parent, child in (
            [("Hand.-1", "Book"), ("Chest", "Keys")]
            + [("Keys", f"Key.{i}") for i in range(3)]
            + [("Book", f"Page.{i}") for i in range(6)]
        ):
            local = np.linalg.inv(registry(parent)) @ registry(child)
            assert abs(local[:, :3, 3] - local[0, :3, 3]).max() < 0.0001
            if child == "Book":
                assert abs(local - local[0]).max() < 0.0001
        if name == "Attack":
            for side in (-1, 1):
                foot = registry(f"Boot.{side}")
                assert abs(foot - foot[0]).max() < 0.0001
            spread = np.linalg.inv(registry("Page.0")) @ registry("Page.5")
            assert (
                spread[0, 1, 1] > 0.99
                and spread[51, 1, 1] < -0.77
                and spread[-1, 1, 1] > 0.99
            )
        for i in range(11):
            jet = registry(f"Surge.{i}")
            scale = np.linalg.norm(jet[:, :3, 0], axis=1)
            if name == "Attack":
                delay = abs(i - 5)
                assert (
                    scale[34 + delay] < 0.001
                    and scale[51 + delay] > 0.999
                    and scale[63 + delay] < 0.001
                )
                assert (
                    abs(
                        jet[51 + delay, :3, 3]
                        - [(i - 5) * 0.119, -2.23 + 0.041 * delay, 0.69]
                    ).max()
                    < 0.0001
                )
            else:
                assert scale.max() < 0.001

    if actor == "marn_upland":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [("Spine", "Head"), ("Body", "Spine")] + [
            (f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)
        ]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.max(np.abs(local[:, :3, 3] - local[0, :3, 3])) < 1e-4
        tip = M["Heat.6"]
        size = np.linalg.norm(tip[:, :3, 0], axis=1)
        if name == "Attack":
            print("Contact", tip[52, :3, 3], size.argmax())
            assert np.flatnonzero(size > 0.999)[0] == 52
            assert np.max(abs(tip[52, :3, 3] - [0, -1.83, 0.94])) < 0.001
            for i in range(7):
                marker = M["Heat." + str(i)]
                assert (
                    np.flatnonzero(np.linalg.norm(marker[:, :3, 0], axis=1) > 0.999)[0]
                    == 40 + 2 * i
                )
            assert np.ptp(M["Stone"][:, 2, 3]) > 0.11
            assert abs(M["Foot.1"] - M["Foot.1"][0]).max() < 1e-4
        else:
            assert size.max() < 0.001

    if actor == "kora_path":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [("Spine", "Head"), ("Body", "Spine")] + [
            (f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)
        ]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.max(np.abs(local[:, :3, 3] - local[0, :3, 3])) < 1e-4
        tip = M["Route.7"]
        size = np.linalg.norm(tip[:, :3, 0], axis=1)
        if name == "Attack":
            print("Contact", tip[44, :3, 3], size.argmax())
            assert np.flatnonzero(size > 0.999)[0] == 44
            assert np.max(abs(tip[44, :3, 3] - [0, -1.92, 0.19])) < 0.001
            for i in range(8):
                marker = M["Route." + str(i)]
                assert (
                    np.flatnonzero(np.linalg.norm(marker[:, :3, 0], axis=1) > 0.999)[0]
                    == 30 + 2 * i
                )
            assert np.ptp(M["Staff"][:, 2, 3]) > 0.11
            assert abs(M["Foot.1"] - M["Foot.1"][0]).max() < 1e-4
        else:
            assert size.max() < 0.001

    if actor == "isca_peat":

        def rush_track(joint):
            return np.array([frame[joint] for frame in frames]).reshape(-1, 4, 4)

        for joint in ("Hand.-1", "Hand.1", "Rush.0"):
            contact = np.linalg.inv(rush_track("Cord")) @ rush_track(joint)
            assert np.abs(contact[:, :3, 3] - contact[0, :3, 3]).max() < 0.00001
        if name == "Attack":
            tip = rush_track("Rush.6")
            knot = (
                tip
                @ np.linalg.inv(tip[0])
                @ np.array([214 / 550, -288 / 550, 428 / 550, 1])
            )
            assert np.linalg.norm(knot[46, :3] - [0, -1.77, 1.19]) < 0.002
            assert knot[:, 1].argmin() == 46

    if actor == "hobb_yarroway":

        def diver_track(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        nozzle = np.linalg.inv(diver_track("Hand.1")) @ diver_track("Hose")
        assert np.max(abs(nozzle - nozzle[0])) < 0.0001
        plume = diver_track("Foam.9")
        pressure = np.linalg.norm(plume[:, :3, 0], axis=1)
        if name == "Attack":
            assert np.flatnonzero(pressure > 2.629)[0] == 46
            assert np.linalg.norm(plume[46, :3, 3] - [0, -2.497, 1.092]) < 0.001, plume[
                46, :3, 3
            ]
            assert np.max(pressure[65:]) < 0.001
            for side in (-1, 1):
                foot = diver_track(f"Foot.{side}")
                assert np.max(abs(foot - foot[0])) < 0.0001
        else:
            assert pressure.max() < 0.001

    if actor == "sarette_plash":

        def deed_track(joint):
            return np.array([frame[joint] for frame in frames]).reshape(-1, 4, 4)

        tablet = deed_track("Tablet")
        for joint in ("Hand.-1", "Hand.1", "Flap"):
            contact = np.linalg.inv(tablet) @ deed_track(joint)
            assert np.abs(contact[:, :3, 3] - contact[0, :3, 3]).max() < 0.00001
        if name == "Attack":
            endpoint = (
                tablet
                @ np.linalg.inv(tablet[0])
                @ np.array([134 / 512, -303 / 512, 875 / 512, 1])
            )
            assert np.linalg.norm(endpoint[42, :3] - [0, -1.55, 1.32]) < 0.002
            assert endpoint[:, 1].argmin() == 42

    if actor == "noll_ducket":

        def wheel_track(joint):
            return np.array([frame[joint] for frame in frames]).reshape(-1, 4, 4)

        beam = wheel_track("Beam")
        for joint in ("Hand.-1", "Hand.1"):
            contact = np.linalg.inv(beam) @ wheel_track(joint)
            assert np.abs(contact[:, :3, 3] - contact[0, :3, 3]).max() < 0.00001
        for i in range(19):
            chip = wheel_track(f"Shaving.{i}")
            size = np.linalg.norm(chip[:, :3, 0], axis=1)
            if name == "Attack":
                assert size[29] < 0.001 and size[42] > 0.999 and size[56] < 0.001
                if not i:
                    assert np.linalg.norm(chip[42, :3, 3] - [0, -1.78, 0.61]) < 0.002
            else:
                assert size.max() < 0.001
        for side in (-1, 1):
            arm = wheel_track(f"Forearm.{side}")
            palm = wheel_track(f"Hand.{side}")
            wrist = np.linalg.inv(arm[0]) @ palm[0, :, 3]
            assert np.max(np.abs(arm @ wrist - palm[:, :, 3])) < 0.0001

    if actor == "arda_ducket":

        def sluice_track(joint):
            return np.array([frame[joint] for frame in frames]).reshape(-1, 4, 4)

        rule = sluice_track("Rule")
        for joint in ("Hand.-1", "Hand.1", "Cord"):
            contact = np.linalg.inv(rule) @ sluice_track(joint)
            assert np.abs(contact[:, :3, 3] - contact[0, :3, 3]).max() < 0.00001
        if name == "Attack":
            endpoint = (
                rule
                @ np.linalg.inv(rule[0])
                @ np.array([199 / 533, -317 / 533, 926 / 533, 1])
            )
            assert np.linalg.norm(endpoint[44, :3] - [0, -1.51, 1.16]) < 0.002
            assert endpoint[:, 1].argmin() == 44

    if actor == "griff_thatcham":

        def guild(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        beam = np.linalg.inv(guild("Grip.-1")) @ guild("Handle")
        assert abs(beam[:, :3, 3]).max() < 0.0001
        for s in (-1, 1):
            for parent, child in (
                ("Chest", f"Arm.{s}"),
                (f"Arm.{s}", f"Forearm.{s}"),
                (f"Forearm.{s}", f"Hand.{s}"),
                ("Yoke", f"Pan.{s}"),
                (f"Cuff.{s}", f"Weight.{s}.-1"),
                (f"Cuff.{s}", f"Weight.{s}.1"),
            ):
                local = np.linalg.inv(guild(parent)) @ guild(child)
                assert abs(local[:, :3, 3] - local[0, :3, 3]).max() < 0.0001
            assert guild(f"Pan.{s}")[:, 2, 1].max() < -0.89
            measure = guild(f"Measure.{s}")
            scale = np.linalg.norm(measure[:, :3, 0], axis=1)
            if name == "Attack":
                foot = guild(f"Boot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
                assert scale[25] < 0.001 and scale[43] > 3.999 and scale[57] < 0.001
                assert abs(measure[43, :3, 3] - [s * 0.011, -2.02, 1.04]).max() < 0.0001
                assert s * measure[37, 0, 3] > 0.56
            else:
                assert scale.max() < 0.001
            for i in range(6):
                size = np.linalg.norm(guild(f"Crumb.{s}.{i}")[:, :3, 0], axis=1)
                if name == "Attack":
                    assert size[42] < 0.001 and size[46] > 0.999 and size[63] < 0.001
                else:
                    assert size.max() < 0.001

    if actor == "alma_fenning":

        def ledger_track(joint):
            return np.array([frame[joint] for frame in frames]).reshape(-1, 4, 4)

        bag = ledger_track("Purse")
        for joint in ("Hand.-1", "Hand.1", "Spoons"):
            contact = np.linalg.inv(bag) @ ledger_track(joint)
            assert np.abs(contact[:, :3, 3] - contact[0, :3, 3]).max() < 0.00001
        if name == "Attack":
            edge = (
                bag
                @ np.linalg.inv(bag[0])
                @ np.array([84 / 552, -397 / 552, 515 / 552, 1])
            )
            assert np.linalg.norm(edge[49, :3] - [0, -1.37, 0.94]) < 0.002
            assert edge[:, 1].argmin() == 49

    if actor == "joric_loam":

        def sweep(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            for parent, child in (
                ("Chest", f"Arm.{s}"),
                (f"Arm.{s}", f"Forearm.{s}"),
                (f"Forearm.{s}", f"Hand.{s}"),
                (f"Hand.{s}", f"Grip.{s}"),
            ):
                local = np.linalg.inv(sweep(parent)) @ sweep(child)
                assert abs(local[:, :3, 3] - local[0, :3, 3]).max() < 0.0001
            if name == "Attack":
                foot = sweep(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
        rods = np.stack(
            [
                sweep(n)[:, :3, 3]
                for n in ("Grip.1", "Brush.0", "Brush.1", "Brush.2", "Soot")
            ]
        )
        assert (
            np.ptp(np.linalg.norm(np.diff(rods, axis=0), axis=2), axis=1).max() < 0.0001
        )
        span = np.linalg.norm(rods[1] - rods[-1], axis=1)
        if name == "Attack":
            assert abs(rods[-1, 49] - [0, -2.17, 1.16]).max() < 0.0001
            assert rods[-1, 42, 0] > 0.55 and rods[-1, 56, 0] < -0.32
            assert span[49] > 1.49 and span[15] < 0.53 and span[75] < 0.53
        else:
            assert span.max() < 0.53
        for i in range(9):
            ash = sweep(f"Cinder.{i}")
            size = np.linalg.norm(ash[:, :3, 0], axis=1)
            if name == "Attack":
                assert size[45] < 0.001 and size[51] > 0.999 and size[66] < 0.001
            else:
                assert size.max() < 0.001

    if actor == "batty_latchford":

        def baker_track(joint):
            return np.array([frame[joint] for frame in frames]).reshape(-1, 4, 4)

        for joint, side in (("Peel", "-1"), ("Crust", "1")):
            contact = np.linalg.inv(baker_track(joint)) @ baker_track("Hand." + side)
            assert np.abs(contact - contact[0]).max() < 0.00001
        if name == "Attack":
            peel = baker_track("Peel")
            blade = (
                peel
                @ np.linalg.inv(peel[0])
                @ np.array([-204 / 537, -241 / 537, 1163 / 537, 1])
            )
            assert np.linalg.norm(blade[50, :3] - [0, -1.62, 1.13]) < 0.002
            assert blade[:, 1].argmin() == 50

    if actor == "winna_chett":

        def bridal(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            for parent, child in (
                ("Chest", f"Arm.{s}"),
                (f"Arm.{s}", f"Forearm.{s}"),
                (f"Forearm.{s}", f"Hand.{s}"),
                ("Linen", f"Hand.{s}"),
            ):
                local = np.linalg.inv(bridal(parent)) @ bridal(child)
                assert abs(local[:, :3, 3] - local[0, :3, 3]).max() < 0.0001
                if parent == "Linen":
                    assert abs(local - local[0]).max() < 0.0001
            if name == "Attack":
                foot = bridal(f"Foot.{s}")
                assert abs(foot - foot[0]).max() < 0.0001
        for i in range(29):
            strand = bridal(f"Thread.{i}")
            size = np.linalg.norm(strand[:, :3, 0], axis=1)
            if name == "Attack":
                assert size[23] < 0.001 and size[47] > 0.999 and size[72] < 0.001
                tip = strand[24:72, :3, 3] + 0.186 * strand[24:72, :3, 1]
                assert (
                    abs(
                        tip - bridal(f"Thread.{i+1 if i<28 else 9}")[24:72, :3, 3]
                    ).max()
                    < 0.0001
                )
                if i >= 9:
                    x, y, z = strand[47, :3, 3]
                    assert (
                        abs(y + 2.47) < 0.0001
                        and abs(np.hypot(x, z - 1.08) - 0.471) < 0.0001
                    )
            else:
                assert size.max() < 0.001
        if name == "Attack":
            seam = np.linalg.inv(bridal("Linen")[24:72]) @ bridal("Thread.0")[24:72]
            assert abs(seam[:, :3, 3] - seam[0, :3, 3]).max() < 0.0001

    if actor == "aven_tongueless":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [("Spine", "Head"), ("Body", "Spine")] + [
            (f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)
        ]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.max(np.abs(local[:, :3, 3] - local[0, :3, 3])) < 1e-4
        tip = M["Echo.4"]
        size = np.linalg.norm(tip[:, :3, 0], axis=1)
        if name == "Attack":
            print("Charm", tip[44, :3, 3], size.argmax())
            assert np.flatnonzero(size > 0.999)[0] == 44 and size[44] > 0.95
            assert abs(tip[44, 0, 3]) < 0.001 and abs(tip[44, 1, 3] + 2.389) < 0.001
            for i in range(5):
                wave = M["Echo." + str(i)]
                assert (
                    np.flatnonzero(np.linalg.norm(wave[:, :3, 0], axis=1) > 0.999)[0]
                    == 36 + 2 * i
                )
            assert np.ptp(M["Hand.-1"][:, 1, 3]) > 0.25
            assert abs(M["Foot.1"] - M["Foot.1"][0]).max() < 1e-4
        else:
            assert size.max() < 0.001

    if actor == "brother_iven":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [("Spine", "Head"), ("Body", "Spine")] + [
            (f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)
        ]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.max(np.abs(local[:, :3, 3] - local[0, :3, 3])) < 1e-4
        tip = M["Gauze.6"]
        size = np.linalg.norm(tip[:, :3, 0], axis=1)
        if name == "Attack":
            print("Charm", tip[52, :3, 3], size.argmax())
            assert np.flatnonzero(size > 0.999)[0] == 52 and size[52] > 0.95
            assert abs(tip[52, 0, 3]) < 0.001 and abs(tip[52, 1, 3] + 2.079) < 0.001
            for i in range(7):
                marker = M["Gauze." + str(i)]
                assert (
                    np.flatnonzero(np.linalg.norm(marker[:, :3, 0], axis=1) > 0.999)[0]
                    == 40 + 2 * i
                )
            assert np.ptp(M["Hand.-1"][:, 2, 3]) > 0.134
            assert abs(M["Foot.1"] - M["Foot.1"][0]).max() < 1e-4
        else:
            assert size.max() < 0.001

    if actor == "nelle_latchford":

        def hearth_track(joint):
            return np.array([frame[joint] for frame in frames]).reshape(-1, 4, 4)

        handle = hearth_track("Handle")
        for child in ("Hand.-1", "Hand.1", "Kettle"):
            local = np.linalg.inv(handle) @ hearth_track(child)
            assert np.abs(local[:, :3, 3] - local[0, :3, 3]).max() < 0.00001
        if name == "Attack":
            kettle = hearth_track("Kettle")
            hit = (
                kettle
                @ np.linalg.inv(kettle[0])
                @ np.array([36 / 548, -366 / 548, 428 / 548, 1])
            )
            assert np.linalg.norm(hit[47, :3] - [0.02, -1.42, 0.81]) < 0.002
            assert hit[:, 1].argmin() == 47
            lid = np.linalg.inv(kettle) @ hearth_track("Lid")
            assert np.linalg.norm(lid[53, :3, 3] - lid[0, :3, 3]) > 0.04

    if actor == "ferran_wheal":

        def axle(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            for parent, child in (
                ("Chest", f"Arm.{s}"),
                (f"Arm.{s}", f"Forearm.{s}"),
                (f"Forearm.{s}", f"Hand.{s}"),
                (f"Hand.{s}", f"Grip.{s}"),
            ):
                local = np.linalg.inv(axle(parent)) @ axle(child)
                assert abs(local[:, :3, 3] - local[0, :3, 3]).max() < 0.0001
                if child.startswith("Grip."):
                    assert abs(local - local[0]).max() < 0.0001
            if name == "Attack":
                boot = axle(f"Boot.{s}")
                assert abs(boot - boot[0]).max() < 0.0001
        for i in range(15):
            leaf = axle(f"Leaf.{i}")
            size = np.linalg.norm(leaf[:, :3, 0], axis=1)
            if name == "Attack":
                assert (
                    size[31 + i % 7] < 0.001 and size[44] > 0.999 and size[59] < 0.001
                )
                x, y, z = leaf[44, :3, 3]
                assert (
                    abs(y + 2.13) < 0.0001
                    and abs(np.hypot(x, z - 0.91) - (0.53 if i else 0)) < 0.0001
                )
            else:
                assert size.max() < 0.001
        if name == "Attack":
            cork = np.linalg.inv(axle("Grip.-1")) @ axle("Bung")
            assert (
                abs(cork[31] - cork[0]).max() > 1.5
                and abs(cork[78] - cork[0]).max() < 0.0001
            )

    if actor == "esh_of_the_last_amen":

        def plea_track(joint):
            return np.array([frame[joint] for frame in frames]).reshape(-1, 4, 4)

        for parent, child in (("Head", "Hand.-1"), ("Scroll", "Hand.1")):
            wrist = np.linalg.inv(plea_track(parent)) @ plea_track(child)
            assert np.abs(wrist - wrist[0]).max() < 0.00001
        if name == "Attack":
            roll = plea_track("Scroll")
            tip = (
                roll
                @ np.linalg.inv(roll[0])
                @ np.array([170 / 556, -269 / 556, 837 / 556, 1])
            )
            assert np.linalg.norm(tip[43, :3] - [0, -1.42, 1.23]) < 0.002
            assert tip[:, 1].argmin() == 43
            for side in ("-1", "1"):
                fan = np.linalg.inv(plea_track("Spine")) @ plea_track("Fan." + side)
                assert np.abs(fan[:, :3, :3] - fan[0, :3, :3]).max() > 0.24

    if actor == "vellum_wolf":

        def reed(k):
            return np.array([f[k] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            for side in ("Fore", "Hind"):
                n = f"{side}.{s}"
                chain = np.stack(
                    [reed(k)[:, :3, 3] for k in ("Root", n, n + ".Lower", n + ".Foot")]
                )
                assert (
                    np.ptp(np.linalg.norm(np.diff(chain, axis=0), axis=2), axis=1).max()
                    < 1e-4
                )
        for j in range(6):
            wax = reed(f"Wax.{j}")
            assert np.ptp(wax[:, :3, 3], axis=0).max() < 1e-4
            size = np.linalg.norm(wax[:, :3, 0], axis=1)
            if name == "Attack":
                assert np.flatnonzero(size > 0.999)[0] == 11 + 5 * j
                assert size[72] > 0.99 and size[-1] < 0.04
        for j in range(12):
            gust = reed(f"Air.{j}")
            size = np.linalg.norm(gust[:, :3, 0], axis=1)
            if name == "Attack":
                assert size[30] < 0.001 and size[45] > 0.99 and size[56] < 0.001
                if j == 0:
                    assert np.abs(gust[45, :3, 3] - [0, -2.27, 0.83]).max() < 0.002
            else:
                assert size.max() < 0.001
        if name == "Attack":
            pleat = np.linalg.norm(reed("Bellows")[:, :3, 0], axis=1)
            assert pleat[29] > 1.31 and pleat[45] < 0.741 and pleat[66] < 0.71
            assert np.abs(reed("Silk.8")[45, :3, 3] - [0, -2.251, 0.829]).max() < 0.001

    if actor == "seln_clause":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [("Spine", "Head"), ("Body", "Spine")] + [
            (f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)
        ]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.max(np.abs(local[:, :3, 3] - local[0, :3, 3])) < 1e-4
        tip = M["Law.6"]
        size = np.linalg.norm(tip[:, :3, 0], axis=1)
        if name == "Attack":
            print("Charm", tip[48, :3, 3], size.argmax())
            assert np.flatnonzero(size > 0.999)[0] == 48 and size[48] > 0.95
            assert abs(tip[48, 0, 3]) < 0.001 and abs(tip[48, 1, 3] + 2.349) < 0.001
            for i in range(7):
                wave = M["Law." + str(i)]
                assert (
                    np.flatnonzero(np.linalg.norm(wave[:, :3, 0], axis=1) > 0.999)[0]
                    == 36 + 2 * i
                )
            assert np.ptp(M["Case"][:, 2, 3]) > 0.15
            assert abs(M["Foot.1"] - M["Foot.1"][0]).max() < 1e-4
        else:
            assert size.max() < 0.001

    if actor == "moira_quiet":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [("Spine", "Head"), ("Body", "Spine")] + [
            (f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)
        ]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.max(np.abs(local[:, :3, 3] - local[0, :3, 3])) < 1e-4
        tip = M["Seal.6"]
        size = np.linalg.norm(tip[:, :3, 0], axis=1)
        if name == "Attack":
            print("Charm", tip[50, :3, 3], size.argmax())
            assert np.flatnonzero(size > 0.999)[0] == 50 and size[50] > 0.95
            assert abs(tip[50, 0, 3]) < 0.001 and abs(tip[50, 1, 3] + 2.161) < 0.001
            for i in range(7):
                marker = M["Seal." + str(i)]
                assert (
                    np.flatnonzero(np.linalg.norm(marker[:, :3, 0], axis=1) > 0.999)[0]
                    == 38 + 2 * i
                )
            assert np.ptp(M["Dividers"][:, 2, 3]) > 0.171
            assert abs(M["Foot.1"] - M["Foot.1"][0]).max() < 1e-4
        else:
            assert size.max() < 0.001

    if actor == "zaroth_the_gardener":

        def grove_track(joint):
            return np.array([frame[joint] for frame in frames]).reshape(-1, 4, 4)

        core = grove_track("HaloSeed")
        for side in ("-1", "1"):
            wrist = np.linalg.inv(core) @ grove_track("Hand." + side)
            assert np.abs(wrist[:, :3, 3] - wrist[0, :3, 3]).max() < 0.00001
        ring = grove_track("Ring")
        if name == "Attack":
            spike = (
                ring
                @ np.linalg.inv(ring[0])
                @ np.array([8 / 546, -499 / 546, 675 / 546, 1])
            )
            assert np.linalg.norm(spike[52, :3] - [0, -1.5, 1.02]) < 0.002
            assert spike[:, 1].argmin() == 52
            for j in range(5):
                petal = np.linalg.inv(grove_track("Head")) @ grove_track(
                    "Petal." + str(j)
                )
                assert np.abs(petal[:, :3, :3] - petal[0, :3, :3]).max() > 0.21

    if actor == "briar_ibex":

        def orchard(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            for side in ("Fore", "Hind"):
                n = f"{side}.{s}"
                chain = np.stack(
                    [
                        orchard(k)[:, :3, 3]
                        for k in ("Root", n, n + ".Shin", n + ".Hoof")
                    ]
                )
                assert (
                    np.ptp(np.linalg.norm(np.diff(chain, axis=0), axis=2), axis=1).max()
                    < 1e-4
                )
            for j in range(4):
                n = f"Bell.{s}.{j}"
                clapper = np.linalg.inv(orchard(n)) @ orchard(n + ".Tongue")
                assert np.ptp(clapper[:, :3, 3], axis=0).max() < 1e-4
                if name == "Attack":
                    assert np.ptp(clapper[:, :3, :3], axis=0).max() > 0.15
            for j in range(11):
                vine = orchard(f"Shoot.{s}.{j}")
                size = np.linalg.norm(vine[:, :3, 0], axis=1) / 16
                if name == "Attack":
                    assert np.flatnonzero(size > 0.999)[0] == 16 + 2 * j
                    assert size[42] > 0.999 and size[76] < 0.001
                    if j == 10:
                        assert (
                            np.abs(vine[42, :3, 3] - [s * 0.78, -1.92, 0.034]).max()
                            < 1e-4
                        )
                        crown = orchard(f"Crown.{s}")[42, :3, 3]
                        assert np.abs(crown - [s * 0.78, -1.92, 1.27]).max() < 0.015
                else:
                    assert size.max() < 0.001

    if actor == "gatewarden_nhal":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [("Spine", "Head"), ("Body", "Spine")] + [
            (f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)
        ]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.max(np.abs(local[:, :3, 3] - local[0, :3, 3])) < 1e-4
        # Both palms close around the same key. Check the entire performance.
        local = np.linalg.inv(M["Key"]) @ M["Hand.1"]
        assert np.max(abs(local - local[0])) < 1e-4
        for s in ("-1", "1"):
            upper = np.linalg.inv(M["Spine"]) @ M["Sleeve." + s]
            assert np.max(abs(upper[:, :3, 3] - upper[0, :3, 3])) < 1e-4
        tip = M["Rain.8"]
        size = np.linalg.norm(tip[:, :3, 0], axis=1)
        if name == "Attack":
            print("Charm", tip[56, :3, 3], size.argmax())
            assert np.flatnonzero(size > 0.999)[0] == 56 and size[56] > 0.95
            assert abs(tip[56, 0, 3]) < 0.001 and abs(tip[56, 1, 3] + 2.478) < 0.001
            for i in range(9):
                wave = M["Rain." + str(i)]
                assert (
                    np.flatnonzero(np.linalg.norm(wave[:, :3, 0], axis=1) > 0.999)[0]
                    == 48 + i
                )
            assert abs(M["Foot.1"] - M["Foot.1"][0]).max() < 1e-4
        else:
            assert size.max() < 0.001

    if actor == "dain_coal":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [("Spine", "Head"), ("Body", "Spine")] + [
            (f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)
        ]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.max(np.abs(local[:, :3, 3] - local[0, :3, 3])) < 1e-4
        tip = M["Cinder.6"]
        size = np.linalg.norm(tip[:, :3, 0], axis=1)
        if name == "Attack":
            print("Charm", tip[46, :3, 3], size.argmax())
            assert np.flatnonzero(size > 0.999)[0] == 46 and size[46] > 0.95
            assert abs(tip[46, 0, 3]) < 0.001 and abs(tip[46, 1, 3] + 2.061) < 0.001
            for i in range(7):
                marker = M["Cinder." + str(i)]
                assert (
                    np.flatnonzero(np.linalg.norm(marker[:, :3, 0], axis=1) > 0.999)[0]
                    == 34 + 2 * i
                )
            assert np.ptp(M["Filter"][:, 2, 3]) > 0.24
            assert abs(M["Foot.1"] - M["Foot.1"][0]).max() < 1e-4
        else:
            assert size.max() < 0.001

    if actor == "kethran":

        def yoke_track(joint):
            return np.array([frame[joint] for frame in frames]).reshape(-1, 4, 4)

        for i in range(4):
            local = np.linalg.inv(yoke_track("Rider." + str(i))) @ yoke_track(
                "RiderHead." + str(i)
            )
            assert np.abs(local[:, :3, :3] - local[0, :3, :3]).max() > 0.02
            assert np.abs(local[:, :3, 3] - local[0, :3, 3]).max() < 0.00001
        wheel = yoke_track("Wheel")
        spikes = []
        for j in range(12):
            a = 2 * np.pi * j / 12
            x = 132 + np.sin(0.266) * 267 * np.sin(a) - 34 * np.cos(0.266)
            y = 887 + 267 * np.cos(a)
            d = 103 + np.cos(0.266) * 267 * np.sin(a) + 34 * np.sin(0.266)
            point = np.array([(x - 400) / 535, -d / 535, (1154 - y) / 535, 1])
            spikes.append(wheel @ np.linalg.inv(wheel[0]) @ point)
        assert np.abs(np.min(np.array(spikes)[:, :, 2], axis=0)).max() < 0.0001
        if name == "Attack":
            assert np.linalg.norm(spikes[7][48, :3] - [0, -1.560, 0.499]) < 0.002
            assert wheel[:, 1, 3].argmin() == 48

    if actor == "rut_hyena":

        def rut(k):
            return np.array([f[k] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            for label in ("Fore", "Hind"):
                n = label + f".{s}"
                chain = np.stack(
                    [rut(k)[:, :3, 3] for k in ("Root", n, n + ".Lower", n + ".Foot")]
                )
                assert (
                    np.ptp(np.linalg.norm(np.diff(chain, axis=0), axis=2), axis=1).max()
                    < 1e-4
                )
                if name == "Attack":
                    for i in range(2 if (s > 0) != (label == "Fore") else 6, 104, 8):
                        assert np.ptp(chain[-1, i : i + 5], axis=0).max() < 1e-4
            if name == "Attack":
                rim = np.linalg.inv(rut(f"Ear.{s}")) @ rut(f"Wheel.{s}")
                assert np.ptp(rim[:, :3, 3], axis=0).max() < 1e-4
                assert np.ptp(rim[3:20, :3, :3], axis=0).max() > 1.85
        if name == "Attack":
            muzzle = rut("Muzzle")[:, :3, 3]
            for f in (34, 71):
                assert abs(muzzle[f, 0]) < 0.005 and abs(muzzle[f, 1] + 1.865) < 0.005
                assert 0.89 < muzzle[f, 2] < 0.96

    if actor == "mera_bolt":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [("Spine", "Head"), ("Body", "Spine")] + [
            (f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)
        ]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.max(np.abs(local[:, :3, 3] - local[0, :3, 3])) < 1e-4
        tip = M["Chip.6"]
        size = np.linalg.norm(tip[:, :3, 0], axis=1)
        if name == "Attack":
            print("Charm", tip[38, :3, 3], size.argmax())
            assert np.flatnonzero(size > 0.999)[0] == 38 and size[38] > 0.95
            assert abs(tip[38, 0, 3]) < 0.001 and abs(tip[38, 1, 3] + 1.891) < 0.001
            for i in range(7):
                wave = M["Chip." + str(i)]
                assert (
                    np.flatnonzero(np.linalg.norm(wave[:, :3, 0], axis=1) > 0.999)[0]
                    == 32 + i
                )
            assert np.ptp(M["Spanner"][:, 2, 3]) > 0.15
            assert abs(M["Foot.1"] - M["Foot.1"][0]).max() < 1e-4
        else:
            assert size.max() < 0.001

    if actor == "tarn_widow":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [("Spine", "Head"), ("Body", "Spine")] + [
            (f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)
        ]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.max(np.abs(local[:, :3, 3] - local[0, :3, 3])) < 1e-4
        tip = M["Gate.6"]
        size = np.linalg.norm(tip[:, :3, 0], axis=1)
        if name == "Attack":
            print("Charm", tip[54, :3, 3], size.argmax())
            assert np.flatnonzero(size > 0.999)[0] == 54 and size[54] > 0.95
            assert abs(tip[54, 0, 3]) < 0.001 and abs(tip[54, 1, 3] + 2.421) < 0.001
            for i in range(7):
                marker = M["Gate." + str(i)]
                assert (
                    np.flatnonzero(np.linalg.norm(marker[:, :3, 0], axis=1) > 0.999)[0]
                    == 42 + 2 * i
                )
            assert np.ptp(M["Wheel"][:, 2, 3]) > 0.24
            assert abs(M["Foot.1"] - M["Foot.1"][0]).max() < 1e-4
        else:
            assert size.max() < 0.001

    if actor == "the_lord_of_the_minute":

        def noon_track(joint):
            return np.array([frame[joint] for frame in frames]).reshape(-1, 4, 4)

        root = noon_track("Tongue.0")
        at_lip = np.linalg.inv(noon_track("Head")) @ root
        assert np.abs(at_lip[:, :3, 3] - at_lip[0, :3, 3]).max() < 0.00001
        fork = noon_track("Fork.1")
        assert np.abs(fork[:, :3, 3] - noon_track("Fork.-1")[:, :3, 3]).max() < 0.00001
        if name == "Attack":
            assert np.linalg.norm(fork[57, :3, 3] - [0, -1.47, 1.07]) < 0.002
            assert fork[:, 1, 3].argmin() == 57
        for joint in ("Hour", "Minute"):
            hand = np.linalg.inv(noon_track("Dial")) @ noon_track(joint)
            assert np.abs(hand[:, :3, 3] - hand[0, :3, 3]).max() < 0.00001
            assert np.abs(hand[:, :3, :3] - hand[0, :3, :3]).max() > 0.03

    if actor == "noon_shrike":

        def shrike(k):
            return np.array([f[k] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            side = f".{s}"
            chain = np.stack(
                [
                    shrike(k)[:, :3, 3]
                    for k in [
                        "Root",
                        "Wing" + side,
                        "Elbow" + side,
                        "Wrist" + side,
                        f"Primary.{s}.8",
                    ]
                ]
            )
            assert (
                np.ptp(np.linalg.norm(np.diff(chain, axis=0), axis=2), axis=1).max()
                < 1e-4
            )
        mark = shrike("Shadow")
        assert np.abs(mark[:, 2, 3] - 0.021).max() < 1e-4
        radius = np.linalg.norm(mark[:, :3, 0], axis=1)
        if name == "Attack":
            tip = shrike("Point")[:, :3, 3]
            assert np.abs(mark[14:49, :3, 3] - [0, -1.87, 0.021]).max() < 1e-4
            assert radius[14] > 0.999 and radius[24:44].max() < 0.08
            assert np.abs(tip[39] - [0, -1.87, 0.84]).max() < 1e-4
            assert np.abs(tip[43] - [0, -1.87, 0.058]).max() < 1e-4
            fan = np.linalg.inv(shrike("Tail")) @ shrike("Fan.5")
            assert np.abs(fan[34, :3, :3] - fan[0, :3, :3]).max() > 0.31
        else:
            assert np.ptp(mark, axis=0).max() < 1e-4

    if actor == "sava_quench":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [("Spine", "Head"), ("Body", "Spine")] + [
            (f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)
        ]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.max(np.abs(local[:, :3, 3] - local[0, :3, 3])) < 1e-4
        tip = M["Steam.8"]
        size = np.linalg.norm(tip[:, :3, 0], axis=1)
        if name == "Attack":
            print("Charm", tip[50, :3, 3], size.argmax())
            assert np.flatnonzero(size > 0.999)[0] == 50 and size[50] > 0.95
            assert abs(tip[50, 0, 3]) < 0.001 and abs(tip[50, 1, 3] + 2.327) < 0.001
            for i in range(9):
                wave = M["Steam." + str(i)]
                assert (
                    np.flatnonzero(np.linalg.norm(wave[:, :3, 0], axis=1) > 0.999)[0]
                    == 42 + i
                )
            assert np.ptp(M["Basket"][:, 2, 3]) > 0.15
            assert abs(M["Foot.1"] - M["Foot.1"][0]).max() < 1e-4
        else:
            assert size.max() < 0.001

    if actor == "orik_senn":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [("Spine", "Head"), ("Body", "Spine")] + [
            (f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)
        ]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.max(np.abs(local[:, :3, 3] - local[0, :3, 3])) < 1e-4
        tip = M["Scale.3"]
        size = np.linalg.norm(tip[:, :3, 0], axis=1)
        if name == "Attack":
            print("Charm", tip[42, :3, 3], size.argmax())
            assert np.flatnonzero(size > 0.999)[0] == 42 and size[42] > 0.95
            assert abs(tip[42, 0, 3]) < 0.001 and abs(tip[42, 1, 3] + 2.086) < 0.001
            for i in range(7):
                marker = M["Scale." + str(i)]
                assert (
                    np.flatnonzero(np.linalg.norm(marker[:, :3, 0], axis=1) > 0.999)[0]
                    == 42
                )
            assert np.ptp(M["Planisher"][:, 2, 3]) > 0.51
            assert abs(M["Foot.1"] - M["Foot.1"][0]).max() < 1e-4
        else:
            assert size.max() < 0.001

    if actor == "mardek_twice_paid":

        def tax_track(joint):
            return np.array([frame[joint] for frame in frames]).reshape(-1, 4, 4)

        for suffix in (".-1", ".1"):
            hanger = np.linalg.inv(tax_track("Halo")) @ tax_track("Scale" + suffix)
            assert np.abs(hanger[:, :3, 3] - hanger[0, :3, 3]).max() < 0.00001
            if name == "Move":
                foot = tax_track("Foot" + suffix)
                assert np.ptp(foot[:, 0, 3]) > 0.21 and np.ptp(foot[:, 2, 3]) > 0.1
        tooth = tax_track("Tooth")
        width = np.linalg.norm(tooth[:, :3, 0], axis=1)
        if name == "Attack":
            assert np.linalg.norm(tooth[53, :3, 3] - [0, -1.5, 0.87]) < 0.002
            assert width[53] > 0.99 and width[40] < 0.001 and width[61] < 0.001
        else:
            assert width.max() < 0.001

    if actor == "brine_camel":

        def camel(k):
            return np.array([f[k] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            for label in ("Fore", "Hind"):
                n = label + f".{s}"
                chain = np.stack(
                    [camel(k)[:, :3, 3] for k in ("Root", n, n + ".Shin", n + ".Pad")]
                )
                assert (
                    np.ptp(np.linalg.norm(np.diff(chain, axis=0), axis=2), axis=1).max()
                    < 1e-4
                )
        for a, b in [("Neck", "Medicine"), ("Jaw", "Pouch")] + [
            ("Pouch", f"Tithe.{i}") for i in range(11)
        ]:
            joint = np.linalg.inv(camel(a)) @ camel(b)
            assert np.ptp(joint[:, :3, 3], axis=0).max() < 1e-4
            if name == "Attack":
                assert np.ptp(joint[:, :3, :3], axis=0).max() > 0.15
        for i in range(19):
            crust = (
                camel("Root")[0] @ np.linalg.inv(camel("Root")) @ camel(f"Flake.{i}")
            )
            size = np.linalg.norm(crust[:, :3, 0], axis=1)
            if name == "Attack":
                assert np.flatnonzero(size < 0.001)[0] == 24 + i % 7
                assert crust[20 + i % 7, 2, 3] < crust[0, 2, 3] - 0.71
                assert crust[20 + i % 7, 0, 3] > crust[0, 0, 3] + 0.26
                assert size[46] < 0.001 and size[-1] > 0.999
            else:
                assert np.ptp(size) < 1e-4
        if name == "Attack":
            shoulder = camel("Fore.1")[:, :3, 3]
            assert shoulder[26, 2] > 1.1 and shoulder[46, 2] < 0.99
            assert shoulder[46, 0] > 0.38 and shoulder[46, 1] < -1.42
            assert camel("Fore.-1")[46, 2, 3] > shoulder[46, 2] + 0.1

    if actor == "roan_drel":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [("Spine", "Head"), ("Body", "Spine")] + [
            (f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)
        ]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.max(np.abs(local[:, :3, 3] - local[0, :3, 3])) < 1e-4
        tip = M["Current.8"]
        size = np.linalg.norm(tip[:, :3, 0], axis=1)
        if name == "Attack":
            print("Charm", tip[52, :3, 3], size.argmax())
            assert np.flatnonzero(size > 0.999)[0] == 52 and size[52] > 0.95
            assert abs(tip[52, 0, 3]) < 0.001 and abs(tip[52, 1, 3] + 2.194) < 0.001
            for i in range(9):
                wave = M["Current." + str(i)]
                assert (
                    np.flatnonzero(np.linalg.norm(wave[:, :3, 0], axis=1) > 0.999)[0]
                    == 44 + i
                )
            assert np.ptp(M["Basin"][:, 2, 3]) > 0.15
            assert abs(M["Foot.1"] - M["Foot.1"][0]).max() < 1e-4
        else:
            assert size.max() < 0.001

    if actor == "tess_fen":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [("Spine", "Head"), ("Body", "Spine")] + [
            (f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)
        ]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.max(np.abs(local[:, :3, 3] - local[0, :3, 3])) < 1e-4
        tip = M["Cairn.6"]
        size = np.linalg.norm(tip[:, :3, 0], axis=1)
        if name == "Attack":
            print("Charm", tip[44, :3, 3], size.argmax())
            assert np.flatnonzero(size > 0.999)[0] == 44 and size[44] > 0.95
            assert abs(tip[44, 0, 3]) < 0.001 and abs(tip[44, 1, 3] + 1.896) < 0.001
            for i in range(7):
                marker = M["Cairn." + str(i)]
                assert (
                    np.flatnonzero(np.linalg.norm(marker[:, :3, 0], axis=1) > 0.999)[0]
                    == 32 + i * 2
                )
            assert np.max(abs(M["Spade"][31:47] - M["Spade"][31])) < 1e-4
            assert abs(M["Foot.1"] - M["Foot.1"][0]).max() < 1e-4
        else:
            assert size.max() < 0.001

    if actor == "vesca_shortcloth":

        def pall_track(joint):
            return np.array([frame[joint] for frame in frames]).reshape(-1, 4, 4)

        for suffix in (".-1", ".1"):
            grip = np.linalg.inv(pall_track("Kerchief")) @ pall_track("Hand" + suffix)
            assert np.abs(grip - grip[0]).max() < 0.00001
            raised = pall_track("Knee" + suffix)[:, 2, 3]
            assert (raised > pall_track("Head")[:, 2, 3]).all()
            chain = pall_track("Chain" + suffix)
            hoop = pall_track("Halo")
            s = int(suffix[1:])
            contact = np.array([126 * s / 540, 71 / 540, 1088 / 540, 1])
            bead = chain @ np.linalg.inv(chain[0]) @ contact
            ring = hoop @ np.linalg.inv(hoop[0]) @ contact
            assert np.abs(bead - ring).max() < 0.00001
        if name == "Attack":
            tip = pall_track("Tip")
            edge = (
                tip
                @ np.linalg.inv(tip[0])
                @ np.array([-33 / 540, -404 / 540, 59 / 540, 1])
            )
            assert np.argmin(edge[:, 1]) == 54
            assert np.linalg.norm(edge[54, :3] - [-0.00955, -1.44039, 0.53775]) < 0.002

    if actor == "pall_mole":

        def mole(k):
            return np.array([f[k] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            for fore in (True, False):
                n = ("Arm" if fore else "Leg") + f".{s}"
                chain = np.stack(
                    [
                        mole(k)[:, :3, 3]
                        for k in (
                            "Chest" if fore else "Root",
                            n,
                            n + ".Lower",
                            n + ".Foot",
                        )
                    ]
                )
                assert (
                    np.ptp(np.linalg.norm(np.diff(chain, axis=0), axis=2), axis=1).max()
                    < 1e-4
                )
                if name == "Attack" and not fore:
                    assert np.ptp(chain[-1], axis=0).max() < 1e-4
            if name == "Attack":
                cloth = mole(f"Selvedge.{s}.5")[:, :3, 3]
                assert np.ptp(cloth[30:37], axis=0).max() < 1e-4
                assert cloth[30, 2] > 0.63 and cloth[30, 1] < -1.93
                assert cloth[45, 0] * s > 0.37 and cloth[45, 2] < 0.42
        if name == "Attack":
            nose = mole("Snout")[:, :3, 3]
            assert nose[30, 2] < 0.24 and nose[30, 1] > -1.31
            assert (
                abs(nose[44, 0]) < 0.001 and nose[44, 1] < -2.17 and nose[44, 2] > 0.92
            )

    if actor == "the_lodger_in_brass":

        def door_track(joint):
            return np.array([frame[joint] for frame in frames]).reshape(-1, 4, 4)

        # Both wrists hold the same spot on each post throughout the swing.
        for suffix, x in ((".-1", 220), (".1", 571)):
            post = door_track("Post" + suffix)
            wrist = np.linalg.inv(post) @ door_track("Hand" + suffix)
            assert np.abs(wrist - wrist[0]).max() < 0.00001
            if name == "Attack":
                toe = (
                    post
                    @ np.linalg.inv(post[0])
                    @ np.array([(x - 400) / 545, -164 / 545, 96 / 545, 1])
                )
                assert np.argmin(toe[:, 1]) == 51
                assert (
                    abs(toe[51, 1] + 1.3225) < 0.002
                    and abs(abs(toe[51, 0]) - 0.236) < 0.002
                )
                assert abs(toe[51, 2] - 0.799) < 0.002
        keyring = door_track("Keyring")
        loose = np.linalg.inv(keyring) @ door_track("Key.4")
        assert np.abs(loose - loose[0]).max() > 0.04

    if actor == "jamb_lizard":

        def trail(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        for i in range(1, 22):
            delta = np.linalg.inv(trail(f"Tail.{i-1}")) @ trail(f"Tail.{i}")
            assert np.max(abs(delta[:, :3, 3] - delta[0, :3, 3])) < 0.0001
        if name == "Attack":
            center = trail("Tail.21")[41, :3, 3]
            print("Tip base", center)
            assert abs(center[0]) < 0.09 and center[1] < -1.72 and center[2] > 0.35
            palm = trail("Front.1.Palm")
            for i in range(4):
                turn = np.linalg.inv(palm) @ trail(f"Front.1.Toe.{i}")
                assert np.max(abs(turn[: 5 + i * 4] - turn[0])) < 0.0001
                assert np.max(abs(turn[12 + i * 4] - turn[0])) > 0.15

    if actor == "iva_pell":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [("Spine", "Head"), ("Body", "Spine")] + [
            (f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)
        ]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.max(np.abs(local[:, :3, 3] - local[0, :3, 3])) < 1e-4
        tip = M["Name.5"]
        size = np.linalg.norm(tip[:, :3, 0], axis=1)
        if name == "Attack":
            print("Charm", tip[56, :3, 3], size.argmax())
            assert np.flatnonzero(size > 0.999)[0] == 56 and size[56] > 0.95
            assert abs(tip[56, 0, 3]) < 0.001 and abs(tip[56, 1, 3] + 2.289) < 0.001
            for i in range(6):
                leaf = M["Name." + str(i)]
                assert (
                    np.flatnonzero(np.linalg.norm(leaf[:, :3, 0], axis=1) > 0.999)[0]
                    == 51 + i
                )
            assert np.max(abs(M["Knot"][38:62] - M["Knot"][38])) < 1e-4
            assert abs(M["Foot.1"] - M["Foot.1"][0]).max() < 1e-4
        else:
            assert size.max() < 0.001

    if actor == "cal_harrow":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [("Spine", "Head"), ("Body", "Spine")] + [
            (f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)
        ]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.max(np.abs(local[:, :3, 3] - local[0, :3, 3])) < 1e-4
        tip = M["Crystal.6"]
        size = np.linalg.norm(tip[:, :3, 0], axis=1)
        if name == "Attack":
            print("Charm", tip[42, :3, 3], size.argmax())
            assert np.flatnonzero(size > 0.999)[0] == 42 and size[42] > 0.95
            assert abs(tip[42, 0, 3]) < 0.001 and abs(tip[42, 1, 3] + 1.881) < 0.001
            for i in range(13):
                flare = M["Crystal." + str(i)]
                assert np.argmax(np.linalg.norm(flare[:, :3, 0], axis=1)) == 42
                assert abs(flare[42, 0, 3] - 0.063 * (i - 6)) < 0.001
            assert abs(M["Foot.1"] - M["Foot.1"][0]).max() < 1e-4
        else:
            assert size.max() < 0.001

    if actor == "orrabas":

        def fold_track(joint):
            return np.array([frame[joint] for frame in frames]).reshape(-1, 4, 4)

        # The septum pivot follows the head even when the halo flings out.
        halo = fold_track("Halo")
        joint = np.linalg.inv(fold_track("Head")) @ halo
        assert np.abs(joint[:, :3, 3] - joint[0, :3, 3]).max() < 0.00001
        for suffix in (".-1", ".1"):
            hand = fold_track("Hand" + suffix)
            foot = fold_track("Foot" + suffix)
            assert hand[:, 2, 3].min() >= hand[0, 2, 3] - 0.00001
            assert foot[:, 2, 3].min() >= foot[0, 2, 3] - 0.00001
            if name == "Move":
                assert hand[:, 2, 3].max() > hand[0, 2, 3] + 0.1
                assert foot[:, 2, 3].max() > foot[0, 2, 3] + 0.07
            if name == "Attack":
                assert hand[41, 2, 3] > hand[0, 2, 3] + 0.18
                assert abs(hand[57, 2, 3] - hand[0, 2, 3]) < 0.00001
        if name == "Attack":
            fang = halo @ np.linalg.inv(halo[0]) @ np.array([0.092, -0.87136, 1.082, 1])
            assert np.argmin(fang[:, 1]) == 57
            assert np.linalg.norm(fang[57, :3] - [0.043, -1.507, 1.152]) < 0.004

    if actor == "snow_bellwether":

        def flock(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            for label in ("Fore", "Middle", "Hind"):
                n = f"{label}.{s}"
                chain = np.stack(
                    [flock(k)[:, :3, 3] for k in ("Root", n, n + ".Lower", n + ".Foot")]
                )
                assert (
                    np.ptp(np.linalg.norm(np.diff(chain, axis=0), axis=2), axis=1).max()
                    < 1e-4
                )
                if name == "Attack":
                    if label == "Middle":
                        assert chain[2, 23:32, 2].max() < 0.15
                    else:
                        assert np.ptp(chain[3], axis=0).max() < 1e-4
                    voice = np.linalg.inv(flock("Witness." + n)) @ flock("Voice." + n)
                    assert np.ptp(voice[:, :3, :3], axis=0).max() > 0.2
        bell = flock("Bell")
        clapper = np.linalg.inv(bell) @ flock("Clapper")
        assert np.ptp(clapper[:, :3, 3], axis=0).max() < 1e-4
        for j in range(15):
            flake = flock(f"Floe.{j}")
            size = np.linalg.norm(flake[:, :3, 0], axis=1)
            if name == "Attack":
                assert (
                    size[:38].max() < 0.001
                    and size[49] > 0.999
                    and size[58:].max() < 0.001
                )
                if j == 7:
                    assert abs(flake[49, 1, 3] + 2.48) < 0.001
            else:
                assert size.max() < 0.001
        if name == "Attack":
            rim = (bell @ np.linalg.inv(bell[0]) @ [0, -1.128, 0.778, 1])[:, 1]
            assert rim[23] > -1.13 and rim[44] < -1.66

    if actor == "nima_reed":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [("Spine", "Head"), ("Body", "Spine")] + [
            (f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)
        ]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.max(np.abs(local[:, :3, 3] - local[0, :3, 3])) < 1e-4
        tip = M["Wren"]
        size = np.linalg.norm(tip[:, :3, 0], axis=1)
        if name == "Attack":
            print("Charm", tip[38, :3, 3], size.argmax())
            assert size.argmax() == 38 and size[38] > 0.95
            assert abs(tip[38, 0, 3]) < 0.001 and abs(tip[38, 1, 3] + 2.219) < 0.001
            for sign in ("1", "-1"):
                wing = M["Wing." + sign]
                assert np.max(np.abs(wing[27:38, :3, :3] - tip[27:38, :3, :3])) > 0.39
            assert tip[38, 2, 3] < 1.15 and tip[26, 2, 3] > 1.4
            assert abs(M["Foot.1"] - M["Foot.1"][0]).max() < 1e-4
        else:
            assert size.max() < 0.001

    if actor == "ysra_pell":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [("Spine", "Head"), ("Body", "Spine")] + [
            (f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)
        ]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.max(np.abs(local[:, :3, 3] - local[0, :3, 3])) < 1e-4
        tip = M["Sedge.5"]
        size = np.linalg.norm(tip[:, :3, 0], axis=1)
        if name == "Attack":
            print("Charm", tip[46, :3, 3], size.argmax())
            assert np.flatnonzero(size > 0.999)[0] == 46 and size[46] > 0.95
            assert abs(tip[46, 0, 3]) < 0.001 and abs(tip[46, 1, 3] + 1.81) < 0.001
            for i in range(6):
                shoot = M["Sedge." + str(i)]
                assert (
                    np.flatnonzero(np.linalg.norm(shoot[:, :3, 0], axis=1) > 0.999)[0]
                    == 31 + i * 3
                )
                assert np.min(shoot[:, 2, 3]) > 0.02
            assert abs(M["Foot.1"] - M["Foot.1"][0]).max() < 1e-4
        else:
            assert size.max() < 0.001

    if actor == "dol_veyra":

        def matrix(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            hand = np.linalg.inv(matrix(f"Forearm.{s}")) @ matrix(f"Hand.{s}")
            assert abs(hand[:, :3, 3] - hand[0, :3, 3]).max() < 0.0001
        tear = matrix("Tear")
        if name == "Attack":
            print("Tear", tear[52, :3, 3])
            assert np.linalg.norm(tear[52, :3, 3] - [0, -1.013, 0.701]) < 0.002
            for i in range(6):
                lid = np.linalg.inv(matrix("Head")) @ matrix(f"Lid.{i}")
                assert (
                    np.flatnonzero(np.linalg.norm(lid[:, :3, 1], axis=1) > 5.42)[0]
                    == 11 + 5 * i
                )
        else:
            assert np.max(abs(tear[:, :3, :3])) < 0.001

    if actor == "gallows_peacock":

        def bird(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            n = f"Shin.{s}"
            chain = np.stack(
                [bird(k)[:, :3, 3] for k in ("Root", n, n + ".Lower", n + ".Foot")]
            )
            assert (
                np.ptp(np.linalg.norm(np.diff(chain, axis=0), axis=2), axis=1).max()
                < 1e-4
            )
            for j in range(12):
                k = f".{s}.{j}"
                if k == ".-1.10":
                    continue
                displacement = np.linalg.inv(bird("Iris" + k)) @ bird("Vision" + k)
                travel = np.linalg.norm(
                    displacement[:, :3, 3] - displacement[0, :3, 3], axis=1
                )
                if name == "Attack":
                    assert np.max(travel[30:32]) > 0.058 and np.max(travel[39:]) < 1e-4
                else:
                    assert np.max(travel) < 1e-4
        if name == "Attack":
            beak = bird("Beak")[:, :3, 3]
            assert (
                beak[:, 1].argmin() == 46
                and np.max(abs(beak[46] - [0, -2.1949, 0.508])) < 0.002
            )

    if actor == "neris_thorn":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [("Spine", "Head"), ("Bail", "Lantern")] + [
            (f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)
        ]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.max(np.abs(local[:, :3, 3] - local[0, :3, 3])) < 1e-4
        tip = M["Wave.3"]
        size = np.linalg.norm(tip[:, :3, 0], axis=1)
        if name == "Attack":
            assert np.max(abs(M["Crook"][34:55] - M["Crook"][34])) < 1e-4
            print("Lantern", tip[51, :3, 3], size.argmax())
            assert size.argmax() == 51 and size[51] > 0.95
            assert abs(tip[51, 0, 3]) < 0.001 and abs(tip[51, 1, 3] + 1.947) < 0.001
            assert np.ptp(M["Lantern"][:, 2, 3]) > 0.263
            assert abs(M["Foot.1"] - M["Foot.1"][0]).max() < 1e-4
        else:
            assert size.max() < 0.001

    if actor == "kett_sable":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [("Spine", "Head"), ("Bail", "Lantern")] + [
            (f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)
        ]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.max(np.abs(local[:, :3, 3] - local[0, :3, 3])) < 1e-4
        tip = M["Spark"]
        size = np.linalg.norm(tip[:, :3, 0], axis=1)
        if name == "Attack":
            print("Lantern", tip[43, :3, 3], size.argmax())
            assert size.argmax() == 43 and size[43] > 0.95
            assert abs(tip[43, 0, 3]) < 0.001 and abs(tip[43, 1, 3] + 2.087) < 0.001
            assert np.ptp(M["Lantern"][:, 2, 3]) > 0.263
            assert abs(M["Foot.1"] - M["Foot.1"][0]).max() < 1e-4
        else:
            assert size.max() < 0.001

    if actor == "avar_smoke":

        def soot_track(joint):
            return np.array([frame[joint] for frame in frames]).reshape(-1, 4, 4)

        bob = np.linalg.inv(soot_track("Hand.1")) @ soot_track("Bob")
        assert np.abs(bob[:, :3, 3] - bob[0, :3, 3]).max() < 0.00001
        beam = soot_track("Square")
        width = np.linalg.norm(beam[:, :3, 0], axis=1)
        if name == "Attack":
            assert (
                np.linalg.norm(beam[49, :3, 3] - [0, -1.45, 0.783]) < 0.002
                and width[49] > 0.99
            )
            assert soot_track("Bob")[34, 2, 3] > soot_track("Bob")[0, 2, 3] + 0.163
        else:
            assert width.max() < 0.001

    if actor == "flue_lynx":

        def lynx(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            for leg in ("Fore", "Hind"):
                n = f"{leg}.{s}"
                chain = np.stack(
                    [lynx(k)[:, :3, 3] for k in ("Root", n, n + ".Lower", n + ".Foot")]
                )
                assert (
                    np.ptp(np.linalg.norm(np.diff(chain, axis=0), axis=2), axis=1).max()
                    < 1e-4
                )
        if name == "Attack":
            bib = lynx("Bib")
            assert bib[17, 0, 3] < -0.16
            lead = lynx("Fore.1.Foot")
            assert np.abs(lead[39:47, :3, 3] - [0.317, -2.255, 0.108]).max() < 1e-4
            assert lynx("Root")[31, 2, 3] > 1.28

    if actor == "fenn_joryn":

        def track(n):
            return np.array([frame[n] for frame in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            joint = np.linalg.inv(track("Chest")) @ track(f"Arm.{s}")
            assert np.max(abs(joint[:, :3, 3] - joint[0, :3, 3])) < 0.0001
            wrist = np.linalg.inv(track(f"Forearm.{s}")) @ track(f"Hand.{s}")
            assert np.max(abs(wrist[:, :3, 3] - wrist[0, :3, 3])) < 0.0001
        grip = np.linalg.inv(track("Hand.-1")) @ track("Key")
        assert np.max(abs(grip[:, :3, 3] - grip[0, :3, 3])) < 0.0001
        if name == "Attack":
            step = track("Boot.1")
            brace = track("Boot.-1")
            assert (
                np.max(abs(brace - brace[0])) < 0.0001
                and np.max(abs(step[44:60] - step[49])) < 0.0001
            )
            assert step[36, 2, 3] - step[49, 2, 3] > 0.09
            grip = track("Key")
            assert np.max(abs(grip[39, :3, :3] - grip[49, :3, :3])) > 0.68
            lateral, depth = grip[49, :2, 3] @ np.array(
                [[0.965925826, 0.258819045], [0.258819045, -0.965925826]]
            )
            assert abs(lateral) < 0.041 and 1.231 < depth < 1.31
        if name == "Victory":
            assert np.max(track("Hand.-1")[:, 2, 3]) - track("Hand.-1")[0, 2, 3] > 0.38

    if actor == "thorn_poacher":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [
            ("Spine", "Head"),
            ("Head", "Curl.1"),
            ("Head", "Curl.-1"),
        ] + [(f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.abs(local[:, :3, 3] - local[0, :3, 3]).max() < 1e-4
        if name == "Attack":
            tip = M["Seed"][:, :3, 3]
            print("Seed", tip[42], tip[:, 1].argmin())
            assert (
                tip[:, 1].argmin() == 42
                and abs(tip[42, 0]) < 0.01
                and tip[42, 1] < -2.17
            )
            for j in range(18):
                stem = M[f"Sprig.{j}"]
                following = M[f"Sprig.{j+1}" if j < 17 else "Seed"]
                assert (
                    np.linalg.norm(
                        stem[:, :3, 3] + 0.1 * stem[:, :3, 1] - following[:, :3, 3],
                        axis=1,
                    ).max()
                    < 0.00012
                )
            assert abs(M["Foot.1"] - M["Foot.1"][0]).max() < 1e-4

    if actor == "heth_ninefingers":

        def joint_pose(joint):
            return np.array([frame[joint] for frame in frames]).reshape(-1, 4, 4)

        for socket, hand in [("Frame", "Hand.-1"), ("Handle", "Hand.1")]:
            held = np.linalg.inv(joint_pose(socket)) @ joint_pose(hand)
            assert np.max(np.abs(held - held[0])) < 0.00001
        if name == "Attack":
            assert (
                np.linalg.norm(joint_pose("Thread")[46, :3, 3] - [0, -1.385, 0.759])
                < 0.003
            )
        for side in ("1", "-1"):
            for parent, child in [
                ("Spine", "Arm." + side),
                ("Forearm." + side, "Hand." + side),
            ]:
                reach = np.linalg.inv(joint_pose(parent)) @ joint_pose(child)
                assert np.abs(reach[:, :3, 3] - reach[0, :3, 3]).max() < 1.0e-5

    if actor == "seam_eel":

        def eel(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        nodes = [f"Seam.{i:02}" for i in range(31)] + ["Head", "Needle"]
        chain = np.array([eel(k)[:, :3, 3] for k in nodes])
        assert (
            np.ptp(np.linalg.norm(np.diff(chain, axis=0), axis=2), axis=1).max() < 1e-4
        )
        if name == "Attack":
            for i in range(16):
                height = np.linalg.norm(eel(f"Eye.{i:02d}")[:, :3, 1], axis=1)
                assert np.flatnonzero(height < 0.05)[0] == 8 + 3 * (i // 2)
            loop = eel("Loop")
            assert np.abs(loop[22:44, :3, 3] - [0, -2.16, 0.066]).max() < 1e-4
            radius = 0.016 * np.linalg.norm(loop[:, :3, 0], axis=1)
            assert radius[29] > 0.757 and radius[40] > 0.05 and radius[41] < 0.045

    if actor == "pearl_nautilus":

        def nacre(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            if name == "Attack":
                light = nacre(f"Light.{s}")
                peaks = np.linalg.norm(light[:, :3, 0], axis=1)
                assert np.flatnonzero(peaks > 1.43).tolist() == [9, 19, 29]
                tip = nacre(f"Arm.2.{s}.3")
                assert tip[44, 1, 3] < -1.8

    if actor == "pearl_lamprey" and name == "Attack":
        ring = np.array([f["Mouth"] for f in frames]).reshape(-1, 4, 4)
        core = np.array([f["Pearl"] for f in frames]).reshape(-1, 4, 4)
        assert np.linalg.norm(ring[34, :3, 3] - [0, -1.852, 0.513]) < 0.003
        assert ring[18, 1, 3] - ring[34, 1, 3] > 1
        assert np.linalg.norm(core[34, :3, 3] - ring[34, :3, 3]) < 0.03

    if actor == "cinder_mason":

        def track(n):
            return np.array([frame[n] for frame in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            joint = np.linalg.inv(track("Chest")) @ track(f"Arm.{s}")
            assert np.max(abs(joint[:, :3, 3] - joint[0, :3, 3])) < 0.0001
            wrist = np.linalg.inv(track(f"Forearm.{s}")) @ track(f"Hand.{s}")
            assert np.max(abs(wrist[:, :3, 3] - wrist[0, :3, 3])) < 0.0001
        grip = np.linalg.inv(track("Hand.-1")) @ track("Mallet")
        assert np.max(abs(grip[:, :3, 3] - grip[0, :3, 3])) < 0.0001
        if name == "Attack":
            step = track("Boot.1")
            brace = track("Boot.-1")
            assert (
                np.max(abs(brace - brace[0])) < 0.0001
                and np.max(abs(step[38:55] - step[43])) < 0.0001
            )
            assert step[31, 2, 3] - step[43, 2, 3] > 0.09
            grip = track("Mallet")
            assert grip[29, 2, 3] - grip[43, 2, 3] > 0.824
            lateral, depth = grip[43, :2, 3] @ np.array(
                [[0.970295726, -0.241921896], [-0.241921896, -0.970295726]]
            )
            assert abs(lateral) < 0.035 and 1.158 < depth < 1.212
        if name == "Victory":
            assert np.max(track("Hand.1")[:, 2, 3]) - track("Hand.1")[0, 2, 3] > 0.38

    if actor == "grave_tithe_runner":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [
            ("Spine", "Head"),
            ("Hook", "Loop"),
            ("Loop", "Seal"),
            ("Spine", "Credential"),
        ] + [(f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.abs(local[:, :3, 3] - local[0, :3, 3]).max() < 1e-4
        if name == "Attack":
            tip = M["Seal"][:, :3, 3]
            print("Seal", tip[33], tip[:, 1].argmin())
            assert (
                tip[:, 1].argmin() == 33
                and abs(tip[33, 0]) < 0.02
                and tip[33, 1] < -1.523
            )
            assert np.ptp(M["Seal"][:, 2, 3]) > 0.433
            assert abs(M["Foot.1"] - M["Foot.1"][0]).max() < 1e-4

    if actor == "mire_physicker":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            joint = np.linalg.inv(track("Chest")) @ track(f"Arm.{s}")
            assert np.max(abs(joint[:, :3, 3] - joint[0, :3, 3])) < 0.0001
            grip = np.linalg.inv(track(f"Hand.{s}")) @ track(
                "Reed" if s < 0 else "Carrier"
            )
            assert np.max(abs(grip[:, :3, 3] - grip[0, :3, 3])) < 0.0001
            if name == "Attack":
                boots = track(f"Boot.{s}")
                assert np.max(abs(boots - boots[0])) < 0.0001
        case = track("Carrier")
        orb = track("Orb")
        fluid = np.linalg.norm(orb[:, :3, 0], axis=1)
        if name == "Attack":
            assert np.max(abs(case[37, :3, :3] - case[0, :3, :3])) > 0.83
            assert fluid[36] > 15 and fluid[46] < 0.002 and orb[36, 2, 3] > 1.11
            assert abs(orb[46, 2, 3] - 0.046) < 0.001
        else:
            assert np.max(fluid) < 0.002
        for i in range(9):
            reeds = track(f"Bud.{i}")
            heights = np.linalg.norm(reeds[:, :3, 0], axis=1)
            if name == "Attack":
                k = i % 4 if i < 8 else -1
                assert np.argmax(heights > 0.002) == 43 + k
                assert abs(heights[48] - 31.001) < 0.001 and heights[59 + k] < 0.002
                lateral, depth = reeds[48, :2, 3] @ np.array(
                    [[0.970295726, 0.241921896], [0.241921896, -0.970295726]]
                )
                assert (
                    abs(np.hypot(lateral, depth - 2.078) - (0.414 if i < 8 else 0))
                    < 0.001
                )
                assert np.max(abs(reeds[42 + k : 60 + k, 2, 3] - 0.005)) < 0.001
            else:
                assert np.max(heights) < 0.002
        if name == "Victory":
            assert np.max(case[:, 2, 3]) - case[0, 2, 3] > 0.34

    if actor == "gloamfarer":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [
            ("Spine", "Head"),
            ("Hilt", "Glint"),
            ("Spine", "Bell"),
            ("Spine", "Vow"),
        ] + [(f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.abs(local[:, :3, 3] - local[0, :3, 3]).max() < 1e-4
        if name == "Attack":
            tip = M["Glint"][:, :3, 3]
            print("Glint", tip[39], tip[:, 1].argmin())
            assert (
                tip[:, 1].argmin() == 39
                and abs(tip[39, 0]) < 0.02
                and tip[39, 1] < -2.1
            )
            assert np.ptp(M["Hand.1"][:, 2, 3]) > 0.58
            assert abs(M["Foot.1"] - M["Foot.1"][0]).max() < 1e-4

    if actor == "bera_claymother":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        slab = track("Slab")
        for s in (-1, 1):
            joint = np.linalg.inv(track("Chest")) @ track(f"Arm.{s}")
            assert np.max(abs(joint[:, :3, 3] - joint[0, :3, 3])) < 0.0001
            grip = np.linalg.inv(slab) @ track(f"Hand.{s}")
            assert np.max(abs(grip - grip[0])) < 0.0001
            if name == "Attack":
                boots = track(f"Boot.{s}")
                assert np.max(abs(boots - boots[0])) < 0.0001
        if name == "Attack":
            assert slab[35, 2, 3] - slab[50, 2, 3] > 0.54
            assert (
                np.max(abs(track("Tools")[:, :3, :3] - track("Tools")[0, :3, :3]))
                > 0.16
            )
        for i in range(12):
            plate = track(f"Tile.{i}")
            sizes = np.linalg.norm(plate[:, :3, 0], axis=1)
            if name == "Attack":
                k = 0 if i >= 9 else 2 + i % 3
                assert np.argmax(sizes > 0.002) == 44 + k
                assert abs(sizes[54] - (0.001 + 1 / 0.021)) < 0.001
                assert sizes[66 + k] < 0.002
                lateral, depth = plate[54, :2, 3] @ np.array(
                    [[0.956304756, -0.292371705], [-0.292371705, -0.956304756]]
                )
                assert (
                    abs(np.hypot(lateral, depth - 2.183) - (0.129 if i >= 9 else 0.452))
                    < 0.001
                )
                assert np.max(abs(plate[43 + k : 67 + k, 2, 3] - 0.003)) < 0.001
            else:
                assert np.max(sizes) < 0.002
        if name == "Victory":
            assert np.max(slab[:, 2, 3]) - slab[0, 2, 3] > 0.28

    if actor == "avren_doss":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [
            ("Spine", "Head"),
            ("Hook", "Beam"),
            ("Beam", "Tray"),
            ("Beam", "Chain"),
            ("Chain", "Weight"),
        ] + [(f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.abs(local[:, :3, 3] - local[0, :3, 3]).max() < 1e-4
        if name == "Attack":
            tip = M["Weight"][:, :3, 3]
            print("Counterweight", tip[40], tip[:, 1].argmin())
            assert (
                tip[:, 1].argmin() == 40
                and abs(tip[40, 0]) < 0.01
                and tip[40, 1] < -1.64
            )
            assert np.ptp(M["Tray"][:, 2, 3] - M["Chain"][:, 2, 3]) > 0.23
            assert abs(M["Foot.1"] - M["Foot.1"][0]).max() < 1e-4

    if actor == "grandmother_grell":
        bowl = np.array([f["Bowl"] for f in frames]).reshape(-1, 4, 4)
        for side in (-1, 1):
            hand = np.array([f[f"Hand.{side}"] for f in frames]).reshape(-1, 4, 4)
            grip = np.linalg.inv(bowl) @ hand
            assert np.max(np.abs(grip - grip[0])) < 1e-5
        if name == "Attack":
            assert np.linalg.norm(bowl[51, :3, 3] - [0, -1.145, 0.8]) < 0.004

    if actor == "tithe_sow":

        def sow(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            for leg in ("Fore", "Hind"):
                n = f"{leg}.{s}"
                chain = np.stack(
                    [sow(k)[:, :3, 3] for k in ("Root", n, n + ".Lower", n + ".Foot")]
                )
                assert (
                    np.ptp(np.linalg.norm(np.diff(chain, axis=0), axis=2), axis=1).max()
                    < 1e-4
                )
            if name == "Attack":
                for i in range(6):
                    n = f"Gueule.{i}.{s}"
                    gap = np.linalg.norm(
                        sow(n + ".1")[:, :3, 3] - sow(n + ".-1")[:, :3, 3], axis=1
                    )
                    assert np.flatnonzero(gap < 0.021)[0] == 8 + 3 * i
                    assert gap[39] < 0.021 and gap[76] > 0.15
        if name == "Attack":
            bowl = sow("Tray")
            assert bowl[39, 1, 3] < -1.9 and abs(bowl[39, 0, 3]) < 0.05
            assert bowl[42, 2, 3] - bowl[32, 2, 3] > 0.18

    if actor == "pall_courser":

        def horse(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            for leg in ("Fore", "Hind"):
                n = f"{leg}.{s}"
                chain = np.stack(
                    [horse(k)[:, :3, 3] for k in ("Root", n, n + ".Lower", n + ".Foot")]
                )
                assert (
                    np.ptp(np.linalg.norm(np.diff(chain, axis=0), axis=2), axis=1).max()
                    < 1e-4
                )
        if name == "Attack":
            foot = horse("Fore.-1.Foot")
            assert foot[21, 2, 3] > 0.92
            assert np.abs(foot[42:46, :3, 3] - [0, -2.062, 0.166]).max() < 1e-4
            mark = horse("Print")
            assert (
                np.linalg.norm(mark[40, :3, 0]) < 0.03
                and np.linalg.norm(mark[42, :3, 0]) > 19.99
            )
            assert np.abs(mark[42:66, :3, 3] - [0, -2.14, 0.061]).max() < 1e-4

    if actor == "pail_newt" and name == "Attack":
        tooth = np.array([f["Bit"] for f in frames]).reshape(-1, 4, 4)
        handle = np.array([f["Handle"] for f in frames]).reshape(-1, 4, 4)
        relative = np.linalg.inv(handle) @ tooth
        assert np.max(np.abs(relative - relative[0])) < 1e-5
        assert 1.41 < -tooth[38, 1, 3] < 1.62
        assert 0.59 < tooth[38, 2, 3] < 0.897
        assert tooth[17, 2, 3] - tooth[38, 2, 3] > 0.626

    if actor == "olan_vey":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for prop, hand, children in (
            ("Staff", "Hand.1", ["Plumb"]),
            ("Frame", "Hand.-1", [f"Weight.{i}" for i in range(3)]),
        ):
            grip = np.linalg.inv(track(hand)) @ track(prop)
            assert np.max(abs(grip - grip[0])) < 0.0001
            for child in children:
                hinge = np.linalg.inv(track(prop)) @ track(child)
                assert np.max(abs(hinge[:, :3, 3] - hinge[0, :3, 3])) < 0.0001
                assert np.max(abs(hinge[:, :3, :3] - hinge[0, :3, :3])) > 0.01
        for s in (-1, 1):
            socket = np.linalg.inv(track("Chest")) @ track(f"Arm.{s}")
            assert np.max(abs(socket[:, :3, 3] - socket[0, :3, 3])) < 0.0001
            if name == "Attack":
                boots = track(f"Boot.{s}")
                assert np.max(abs(boots - boots[0])) < 0.0001
        if name == "Attack":
            staff = track("Staff")
            point = (
                staff @ np.linalg.inv(staff[0]) @ np.array([0.349, -0.359, 0.004, 1])
            )
            assert np.max(abs(point[50, :3] - [0, -1.758, 0.553])) < 0.0001
            assert np.max(abs(point[1:13, 2] - 0.004)) < 0.0001
            assert np.min(point[:, 2]) > 0.0039

    if actor == "bram_caul":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [
            ("Spine", "Head"),
            ("Staff", "Crest"),
            ("Writs", "Linen"),
        ] + [(f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.abs(local[:, :3, 3] - local[0, :3, 3]).max() < 1e-4
        if name == "Attack":
            tip = M["Crest"][:, :3, 3]
            print("Watch", tip[36], tip[:, 1].argmin())
            assert (
                tip[:, 1].argmin() == 36
                and abs(tip[36, 0]) < 0.01
                and tip[36, 1] < -1.85
            )
            assert np.ptp(M["Writs"][:, 2, 3]) > 0.31
            assert abs(M["Foot.1"] - M["Foot.1"][0]).max() < 1e-4

    if actor == "gorath_of_the_glove" and name == "Attack":
        for i, frame in enumerate((41, 54)):
            pulse = np.array([f[f"Echo.{i}"] for f in frames]).reshape(-1, 4, 4)
            assert np.linalg.norm(pulse[frame, :3, 3] - [0, -1.315, 0.651]) < 0.0001
            assert np.linalg.norm(pulse[frame, :3, 0]) > 0.925
            for off in (frame - 13, frame + 8):
                assert np.linalg.norm(pulse[off, :3, 0]) < 0.001
        glove = np.array([f["Glove"] for f in frames]).reshape(-1, 4, 4)
        head = np.array([f["Head"] for f in frames]).reshape(-1, 4, 4)
        halo = np.array([f["Halo"] for f in frames]).reshape(-1, 4, 4)
        for hinge in (head, halo):
            mount = np.linalg.inv(glove) @ hinge
            assert np.max(np.abs(mount[:, :3, 3] - mount[0, :3, 3])) < 1e-5
        assert head[30, 1, 3] < head[0, 1, 3] - 0.22

    if actor == "knell_crab":

        def claw(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            for i in range(4):
                n = f"Stride.{i}.{s}"
                l = claw(n)[:, :3, 3] - claw(n + ".Toe")[:, :3, 3]
                assert np.ptp(np.linalg.norm(l, axis=1)) < 1e-4
        if name == "Attack":
            bell = claw("Bell")
            for f, x, d in ((34, -0.25, 2.19), (52, 0.37, 2.10)):
                assert abs(bell[f, :3, 3] - [x, -d, 0.812]).max() < 1e-4
                assert bell[f, 2, 1] < -0.999
            assert bell[26, 2, 3] > 1.18 and bell[43, 2, 3] > 1
            assert abs(claw("Velvet")[13, :3, 3] - [0.896, -0.539, 0.5928]).max() < 1e-4

    if actor == "oris_clegg":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [("Spine", "Head"), ("Spine", "Coil")] + [
            (f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)
        ]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.abs(local[:, :3, 3] - local[0, :3, 3]).max() < 1e-4
        for side, line in [(-1, "Line.0"), (1, "Line.48")]:
            assert (
                np.linalg.norm(
                    M[f"Grip.{side}"][:, :3, 3] - M[line][:, :3, 3], axis=1
                ).max()
                < 1e-4
            )
        if name == "Attack":
            tip = M["Bight"][:, :3, 3]
            assert (
                tip[:, 1].argmin() == 37
                and abs(tip[37, 0]) < 0.01
                and tip[37, 1] < -1.9
            )
            # Count both coils and the entire standing span, including the
            # center joint. The rest and strike lengths must agree.
            line = [M["Bight" if j == 24 else f"Line.{j}"][:, :3, 3] for j in range(49)]
            paths = [line] + [
                [M[f"Feed.{s}.{j%12}"][:, :3, 3] for j in range(13)] for s in range(2)
            ]
            rope = sum(
                np.linalg.norm(np.diff(path, axis=0), axis=2).sum(axis=0)
                for path in paths
            )
            assert np.ptp(rope) < 1e-4, np.ptp(rope)
            print("Paid rope", rope[37], np.ptp(rope))
            print("Bight", tip[37])

    if actor == "dilla_crimp":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for prop, hand in (("Tin", "Hand.1"), ("Wax", "Hand.-1")):
            grip = np.linalg.inv(track(hand)) @ track(prop)
            assert np.max(abs(grip - grip[0])) < 0.0001
        for s in (-1, 1):
            joint = np.linalg.inv(track("Chest")) @ track(f"Arm.{s}")
            assert np.max(abs(joint[:, :3, 3] - joint[0, :3, 3])) < 0.0001
            if name == "Attack":
                boots = track(f"Boot.{s}")
                assert np.max(abs(boots - boots[0])) < 0.0001
        tail = np.linalg.inv(track("Pelvis")) @ track("Brush.8")
        assert np.max(abs(tail - tail[0])) > 0.02
        for i in range(9):
            coal = track(f"Coals.{i}")
            sizes = np.linalg.norm(coal[:, :3, 0], axis=1)
            if name == "Attack":
                assert (
                    sizes[29 + i % 3] < 0.002
                    and sizes[47] > 1.73
                    and sizes[53 + i % 3] < 0.002
                )
                x, d = coal[47, :2, 3] @ np.array(
                    [[0.951056516, 0.309016994], [0.309016994, -0.951056516]]
                )
                radius = np.hypot(x, d - 2.866)
                assert 0.693 < radius < 0.714 if i < 8 else radius < 0.001
                assert (
                    abs(coal[47, 2, 3] - 0.076) < 0.001
                    and coal[49 + i % 3, 2, 3] > 0.215
                )
            else:
                assert np.max(sizes) < 0.002
        if name == "Yield":
            lid = np.linalg.inv(track("Tin")) @ track("Hinge")
            assert np.max(abs(lid[-1, :3, :3] - lid[0, :3, :3])) > 1

    if actor == "pace_ox":

        def pace(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for side in (-1, 1):
            for leg in ("Fore", "Hind"):
                base = f"{leg}.{side}"
                chain = np.array(
                    [pace(base + j)[:, :3, 3] for j in ("", ".Lower", ".Foot")]
                )
                assert (
                    np.ptp(np.linalg.norm(np.diff(chain, axis=0), axis=2), axis=1).max()
                    < 1e-4
                )
        if name == "Attack":
            stones = np.stack([pace(f"Mile.{i+1}")[:, :3, 3] for i in range(4)])
            d = np.linalg.norm(np.diff(stones, axis=0), axis=2)
            assert d[:, 18].max() < 0.227 and d[:, 0].min() > 0.286
            for i, f in enumerate([21, 26, 31, 36]):
                printbone = pace(f"Print.{i+1}")
                assert np.linalg.norm(printbone[f, :3, 0]) > 19.99
                assert np.linalg.norm(printbone[f - 3, :3, 0]) < 0.03
                assert (
                    abs(
                        printbone[f, :3, 3]
                        - [-0.14 if i % 2 == 0 else 0.14, -1.28 - 0.41 * i, 0.055]
                    ).max()
                    < 1e-4
                )

    if actor == "oathstone_boar":

        def oath(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for side in (-1, 1):
            for leg in ("Fore", "Hind"):
                base = f"{leg}.{side}"
                chain = np.array(
                    [oath(base + j)[:, :3, 3] for j in ("", ".Lower", ".Foot")]
                )
                assert (
                    np.ptp(np.linalg.norm(np.diff(chain, axis=0), axis=2), axis=1).max()
                    < 1e-4
                )
            if name == "Attack":
                hinge = oath(f"Jaw.{side}")
                tip = (
                    hinge @ np.linalg.inv(hinge[0]) @ [0.287 * side, -1.806, 0.549, 1]
                )[:, :3]
                assert tip[39, 1] < -2.55 and abs(tip[39, 0] - 0.347 * side) < 0.024
                assert tip[18, 0] * side > 0.44 and tip[47, 0] * side > 0.49
        if name == "Attack":
            line = oath("Vow.12")
            assert (
                np.linalg.norm(line[10, :3, 0]) < 0.09
                and np.linalg.norm(line[27, :3, 0]) > 52
            )
            assert abs(line[27, :3, 3] - [0, -2.502, 0.056]).max() < 1e-4

    if actor == "alda_rime":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [("Spine", "Head"), ("Rack", "Bell.2")] + [
            (f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)
        ]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.abs(local[:, :3, 3] - local[0, :3, 3]).max() < 1e-4
        hand = np.linalg.inv(M["Spine"]) @ M["Hand.1"]
        assert abs(hand - hand[0]).max() < 1e-4
        if name == "Attack":
            tip = M["Peal"][:, :3, 3]
            assert (
                tip[:, 1].argmin() == 38
                and abs(tip[38, 0]) < 0.01
                and tip[38, 1] < -1.67
            )
            bells = np.linalg.inv(M["Rack"]) @ M["Bell.2"]
            assert np.linalg.norm(bells[0] - bells[34]) > 0.41
            mallet = (M["Mallet"] @ np.array([-0.073, -0.226, 0.084, 1]))[:, :3]
            bar = (M["Bell.2"] @ np.array([0, -0.145, 0, 1]))[:, :3]
            print("Mallet center distance", np.linalg.norm(mallet[28] - bar[28]))
            assert abs(np.linalg.norm(mallet[28] - bar[28]) - 0.051) < 1e-4
            print("Ring", tip[38])

    if actor == "edda_quill":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        shell = track("Shell")
        for s in (-1, 1):
            joint = np.linalg.inv(track("Chest")) @ track(f"Arm.{s}")
            assert np.max(abs(joint[:, :3, 3] - joint[0, :3, 3])) < 0.0001
            grip = np.linalg.inv(shell) @ track(f"Hand.{s}")
            assert np.max(abs(grip - grip[0])) < 0.0001
            if name == "Attack":
                boots = track(f"Boot.{s}")
                assert np.max(abs(boots - boots[0])) < 0.0001
        if name == "Attack":
            assert np.max(abs(shell[45, :3, :3] - shell[0, :3, :3])) > 0.78
        for i in range(4):
            wave = track(f"Note.{i}")
            sizes = np.linalg.norm(wave[:, :3, 0], axis=1)
            if name == "Attack":
                assert np.argmax(sizes > 0.002) == 34 + i * 3
                assert abs(sizes[52] - 40.401 + i * 8.83) < 0.001
                assert sizes[59 + i] < 0.002
                lateral, depth = wave[52, :2, 3] @ np.array(
                    [[0.874619707, -0.48480962], [-0.48480962, -0.874619707]]
                )
                assert abs(lateral) < 0.001 and abs(depth - 2.174 + i * 0.374) < 0.001
            else:
                assert np.max(sizes) < 0.002
        if name == "Victory":
            assert np.max(shell[:, 2, 3]) - shell[0, 2, 3] > 0.45

    if actor == "sister_orra" and name == "Attack":
        for i, frame in enumerate((39, 59)):
            pulse = np.array([f[f"Pulse.{i}"] for f in frames]).reshape(-1, 4, 4)
            assert np.linalg.norm(pulse[frame, :3, 3] - [0, -1.37, 0.744]) < 0.0001
            assert np.linalg.norm(pulse[frame, :3, 0]) > 0.925
            for off in (frame - 13, frame + 7):
                assert np.linalg.norm(pulse[off, :3, 0]) < 0.001

    if actor == "choir_cicada":

        def choir(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        def size(n):
            return np.linalg.norm(choir(n)[:, :3, 0], axis=1)

        for s in (-1, 1):
            for i in range(3):
                chain = np.array(
                    [
                        choir(f"{part}.{i}.{s}")[:, :3, 3]
                        for part in ("Femur", "Tibia", "Tarsus")
                    ]
                )
                assert (
                    np.ptp(np.linalg.norm(np.diff(chain, axis=0), axis=2), axis=1).max()
                    < 1e-4
                )
        if name == "Attack":
            left, right = size("Sac.-1"), size("Sac.1")
            assert left[17] > 1.30 and right[17] < 1.01
            assert left[33] < 0.57 and right[33] > 1.29
            assert size("Choir.10")[33] < 0.011 and size("Choir.10")[43] > 79.9
            assert abs(choir("Choir.10")[43, :3, 3] - [0, -2.30, 0.48]).max() < 0.09
            assert np.max(np.abs(choir("Choir.0")[43, :2, 3] - [0, -0.93])) < 1e-4
        else:
            assert size("Choir.10").max() < 0.011

    if actor == "maela_voss":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [
            ("Spine", "Cape.1"),
            ("Spine", "Head"),
            ("Ledger", "Cover"),
        ] + [(f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.abs(local[:, :3, 3] - local[0, :3, 3]).max() < 1e-4
        if name == "Attack":
            tip = M["Entry"][:, :3, 3]
            assert (
                tip[:, 1].argmin() == 34
                and abs(tip[34, 0]) < 0.01
                and tip[34, 1] < -1.79
            )
            lid = np.linalg.inv(M["Ledger"]) @ M["Cover"]
            assert np.linalg.norm(lid[0] - lid[22]) > 1.5
            print("Signature", tip[34])

    if actor == "dessa_mirel":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        grip = np.linalg.inv(track("Hand.-1")) @ track("Measure")
        assert np.max(abs(grip - grip[0])) < 0.0001
        for s in (-1, 1):
            joint = np.linalg.inv(track("Chest")) @ track(f"Arm.{s}")
            assert np.max(abs(joint[:, :3, 3] - joint[0, :3, 3])) < 0.0001
            if name == "Attack":
                paw = track(f"Boot.{s}")
                assert np.max(abs(paw - paw[0])) < 0.0001
        stamp = track("Imprint")
        sizes = np.linalg.norm(stamp[:, :3, 0], axis=1)
        if name == "Attack":
            assert sizes[31] < 0.002 and sizes[61] < 0.002
            assert np.argmax(sizes > 36.99) == 48
            offset, depth = stamp[48, :2, 3] @ np.array(
                [[0.945518576, -0.325568154], [-0.325568154, -0.945518576]]
            )
            assert abs(offset) < 0.001 and abs(depth - 1.9376) < 0.001
            assert abs(stamp[48, 2, 3] - 0.045) < 0.001
            assert track("Measure")[32, 2, 3] > track("Measure")[48, 2, 3] + 0.392
        else:
            assert np.max(sizes) < 0.002
        if name == "Move":
            keys = np.linalg.inv(track("Pelvis")) @ track("Keys")
            assert np.max(abs(keys - keys[0])) > 0.21

    if actor == "font_bearer" and name == "Attack":
        pool = np.array([f["Pool.0"] for f in frames]).reshape(-1, 4, 4)
        lip = np.array([f["Stream.0"] for f in frames]).reshape(-1, 4, 4)
        tip = np.array([f["Stream.13"] for f in frames]).reshape(-1, 4, 4)
        assert np.linalg.norm(pool[49, :3, 3] - [0, -1.8, 0.021]) < 0.0001
        assert np.linalg.norm(pool[49, :3, 0]) > 0.99
        assert np.linalg.norm(tip[49, :3, 3] - pool[49, :3, 3]) < 0.058
        assert lip[49, 2, 3] > 1.11 and tip[38, 2, 3] > 0.61
        assert np.linalg.norm(pool[61, :3, 0]) < 0.001

    if actor == "drowned_nave":

        def bay(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        for side in (-1, 1):
            chain = np.array(
                [bay(f"{j}.{side}")[:, :3, 3] for j in ("Thigh", "Shin", "Foot")]
            )
            assert (
                np.ptp(np.linalg.norm(np.diff(chain, axis=0), axis=2), axis=1).max()
                < 1e-4
            )
        if name == "Attack":
            left, right = bay("Foot.-1"), bay("Foot.1")
            shadow = bay("Bay")
            assert np.ptp(left[:34], axis=0).max() < 1e-4
            assert np.ptp(right[45:61], axis=0).max() < 1e-4
            assert np.max(abs(shadow[:, 2, 3] - 0.054)) < 1e-4
            assert np.max(abs(shadow[34:55, :2, 3] - [0, -2.04])) < 1e-4
            assert np.max(abs(right[45, :3, 3] - [0, -2.04, 0.2294])) < 1e-4
            assert min(right[39, 2, 3], left[39, 2, 3]) > 0.51
        if name == "Move":
            for side in (-1, 1):
                foot = bay(f"Foot.{side}")[:, :3, 3]
                stance = np.flatnonzero(foot[:-1, 2] < 0.23)
                assert np.ptp(foot[stance, 1]) > 0.55
                assert np.min(np.diff(foot[:, 1])[stance]) > 0.011

    if actor == "sahr_the_red" and name == "Attack":

        def sahr_tip(bone, xyz):
            matrices = np.array([f[bone] for f in frames]).reshape(-1, 4, 4)
            return (matrices @ np.linalg.inv(matrices[0]) @ [*xyz, 1])[:, :3]

        nib = sahr_tip("Quill", (-325 / 775, -230 / 775, 1091 / 775))
        seal = sahr_tip("Paper", (479 / 775, -147 / 775, 1033 / 775))
        assert np.max(np.linalg.norm(nib[28:35] - seal[28:35], axis=1)) < 0.0001
        writ = np.array([f["Writ"] for f in frames]).reshape(-1, 4, 4)
        assert np.linalg.norm(writ[53, :3, 3] - [0, -1.515, 0.922]) < 1e-5
        assert np.linalg.norm(writ[53, :3, 0]) > 0.99
        assert np.linalg.norm(writ[67, :3, 0]) < 0.001
        assert all(f"Tear.{s}.8" in moving for s in (-1, 1))

    if actor == "rasp_snail":

        def rasp(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        seam = np.linalg.norm((rasp("Leaf.4") - rasp("Leaf.5"))[:, :3, 3], axis=1)
        if name == "Attack":
            rim = rasp("Spindle")[:, :3, 0]
            assert rim[0] @ rim[29] < -0.94
            tip = rasp("Rasp.18")[:, :3, 3]
            assert tip[29, 1] > -1.43 and tip[41, 1] < -2.31 and tip[59, 1] > -1.55
            assert abs(tip[41, 0]) < 0.01 and 0.21 < tip[41, 2] < 0.26
            assert seam[29] < 1e-4 and seam[34] > 0.30 and seam[-1] < 1e-4
        else:
            assert seam.max() < 1e-4
        if name == "Move":
            p = np.array([rasp(f"Sole.{i}")[:, :3, 3] for i in range(1, 7)])
            assert np.ptp(p[:, :, 2], axis=1).min() > 0.012
            assert np.ptp(p[:, :, 1], axis=1).min() > 0.083

    if actor == "nerin_veil":
        M = {n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first}
        for parent, child in [("Spine", "Halo"), ("Spine", "Head"), ("Mask", "Jaw")] + [
            (f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)
        ]:
            local = np.linalg.inv(M[parent]) @ M[child]
            assert np.abs(local[:, :3, 3] - local[0, :3, 3]).max() < 1e-4
        thread = M["Thread"][:, :3, 3]
        endpoint = thread + 0.1 * M["Thread"][:, :3, 1]
        assert (
            np.linalg.norm(
                thread - (M["Mask"] @ np.array([-0.041, 0.139, 0.064, 1]))[:, :3],
                axis=1,
            ).max()
            < 1e-4
        )
        assert (
            np.linalg.norm(
                endpoint
                - (M["Needle"] @ np.array([-0.019448, 0.0429, -0.010868, 1]))[:, :3],
                axis=1,
            ).max()
            < 1e-4
        )
        if name == "Attack":
            tip = M["Knot"][:, :3, 3]
            assert (
                tip[:, 1].argmin() == 41
                and abs(tip[41, 0]) < 0.01
                and tip[41, 1] < -2.18
            )
            assert np.linalg.norm(M["Wing.1"][0] - M["Wing.1"][35]) > 0.55
            print("Suture", tip[41])

    if actor == "saint_vespera_second_shadow":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            joint = np.linalg.inv(track("Chest")) @ track(f"Arm.{s}")
            assert np.max(abs(joint[:, :3, 3] - joint[0, :3, 3])) < 0.0001
            if name == "Attack":
                paw = track(f"Boot.{s}")
                assert np.max(abs(paw - paw[0])) < 0.0001
        for n, impact in (("First", 38), ("Second", 51)):
            arch = track(n)
            sizes = np.linalg.norm(arch[:, :3, 0], axis=1)
            if name != "Attack":
                assert np.max(sizes) < 0.002
                continue
            assert sizes[impact - 14] < 0.002 and sizes[impact + 9] < 0.002
            assert np.argmax(sizes > 20.79) == impact - 2
            offset, depth = arch[impact, :2, 3] @ np.array(
                [[0.93358043, -0.35836795], [-0.35836795, -0.93358043]]
            )
            assert (
                abs(offset) < 0.001
                and abs(depth - 1.8215) < 0.001
                and abs(arch[impact, 2, 3] - 1.146) < 0.001
            )
        if name == "Attack":
            hatch = np.linalg.inv(track("Shadow")) @ track("Threshold")
            assert np.max(abs(hatch[38, :3, :3] - hatch[0, :3, :3])) > 0.8
            assert (
                np.max(
                    abs(track("Echo.Hand")[38, :3, 3] - track("Echo.Hand")[0, :3, 3])
                )
                > 0.36
            )
            assert (
                np.max(abs(track("Hand.-1")[51, :3, 3] - track("Hand.-1")[0, :3, 3]))
                > 0.32
            )

    if actor == "arch_lumen_seraphel_orr":
        matrices = {
            n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first
        }
        for parent, child in [
            ("Spine", "Rose"),
            ("Spine", "Head"),
            ("Head", "Mantle"),
        ] + [(f"Hand.{s}", f"Finger.{s}.{i}") for s in (-1, 1) for i in range(5)]:
            local = np.linalg.inv(matrices[parent]) @ matrices[child]
            assert np.abs(local[:, :3, 3] - local[0, :3, 3]).max() < 1e-4
        if name == "Attack":
            sun = matrices["Sun"][:, :3, 3]
            assert (
                sun[:, 1].argmin() == 44
                and abs(sun[44, 0]) < 0.01
                and sun[44, 1] < -1.9
            )
            assert np.linalg.norm(matrices["Rose"][0] - matrices["Rose"][35]) > 0.55
            print("Noon", sun[44])

    if actor == "torren_vale":

        def posed(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        for a, b in [("Hand.-1", "Implement")]:
            assert np.ptp(np.linalg.inv(posed(a)) @ posed(b), axis=0).max() < 1e-4
        for s in (-1, 1):
            for chain in [("Arm", "Forearm", "Hand"), ("Thigh", "Shin", "Foot")]:
                joints = np.array([posed(f"{j}.{s}")[:, :3, 3] for j in chain])
                assert (
                    np.ptp(
                        np.linalg.norm(np.diff(joints, axis=0), axis=2), axis=1
                    ).max()
                    < 1e-4
                )
            if name == "Attack":
                assert np.ptp(posed(f"Foot.{s}")[38:46], axis=0).max() < 1e-4
        if name == "Attack":
            palm = posed("Hand.-1")
            sole = (palm @ np.linalg.inv(palm[0]) @ [-0.327, -0.226, 0.0342, 1])[:, :3]
            assert abs(sole[[6, 13], 2]).max() < 0.001 and sole[[3, 10], 2].min() > 0.11
            assert (
                abs(sole[39, 0]) < 0.02
                and sole[39, 1] < -2.06
                and 0.68 < sole[39, 2] < 0.74
            )

    if actor == "mara_wick":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        grip = np.linalg.inv(track("Candle")) @ track("Hand.-1")
        assert np.max(abs(grip - grip[0])) < 0.0001
        for s in (-1, 1):
            joint = np.linalg.inv(track("Chest")) @ track(f"Arm.{s}")
            assert np.max(abs(joint[:, :3, 3] - joint[0, :3, 3])) < 0.0001
            if name == "Attack":
                paw = track(f"Boot.{s}")
                assert np.max(abs(paw - paw[0])) < 0.0001
                wing = track(f"Flight.{s}")
                assert np.max(abs(wing[54, :3, :3] - wing[0, :3, :3])) > 0.51
                p = track(f"Votive.{s}")
                assert (
                    np.linalg.norm(p[31, :3, 0]) < 0.01
                    and np.linalg.norm(p[54, :3, 0]) > 63.9
                )
                offset, depth = p[54, :2, 3] @ np.array(
                    [[0.945518576, 0.325568154], [0.325568154, -0.945518576]]
                )
                assert abs(offset - 0.797 * s) < 0.001 and abs(depth - 1.859) < 0.001
        if name == "Attack":
            marks = np.stack([track(f"Beacon.{i}") for i in range(9)])
            firsts = np.argmax(
                np.linalg.norm(marks[:, :, :3, 0], axis=2) > 63.9, axis=1
            )
            assert firsts.tolist() == list(range(21, 38, 2))
            assert np.max(abs(marks[:, 54, 2, 3] - 0.021)) < 0.0001
            assert (
                np.max(abs(marks[:, 54, :2, 3] @ np.array([0.945518576, 0.325568154])))
                < 0.0001
            )
        if name == "Victory":
            wick = track("Wick")
            assert np.linalg.norm(wick[50, :3, 0]) < 0.45

    if actor == "iolan_reed":
        for f in frames:
            assert min(abs(f[f"Foot.{side}"][11] - 0.091) for side in (-1, 1)) < 1e-4
        shoot = np.array([f["Sprout"] for f in frames]).reshape(-1, 4, 4)
        seed = np.array([f["Acorn"] for f in frames]).reshape(-1, 4, 4)
        for side in (-1, 1):
            assert {f"Wing.{side}", f"Elbow.{side}", f"Fan.{side}"} <= moving
        if name == "Attack":
            assert np.argmin(shoot[:, 1, 3]) == 44
            assert abs(shoot[44, 0, 3]) < 0.01 and shoot[44, 1, 3] < -2.03
            assert all(f"Leaf.{i}" in moving for i in range(8))
        else:
            assert np.max(np.abs(seed[:, :3, 3] - shoot[:, :3, 3])) < 1e-4

    if actor == "ivo_nesset":
        if name != "Move":
            assert all(distance(f["Foot.1"], first["Foot.1"]) < 0.0001 for f in frames)
        if name in ("Idle", "Victory", "Attack"):

            def path(bone):
                return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

            def point(bone, xyz):
                mat = path(bone)
                return (mat @ np.linalg.inv(mat[0]) @ [*xyz, 1])[:, :3]

            # The carrying arm keeps the sling pivot against the shoulder.
            pivot = (0.146, -0.083, 1.556)
            assert (
                np.abs(point("Implement", pivot) - point("Spine", pivot)).max() < 0.0001
            )
            pad = point("Index.-1", (0.1084384, -0.27092991, 1.35331665))
            rim = point("Implement", (0.119, -0.247, 1.435))
            taps = {"Attack": [12, 22], "Idle": [29, 46], "Victory": [20]}[name]
            assert np.abs(pad[taps] - rim[taps]).max() < 0.0001
            if name == "Attack":
                first_ring = path("Chime.0")
                assert (
                    np.linalg.norm(first_ring[37, :3, 3] - [0, -1.49, 1.256]) < 0.0001
                )
                assert np.linalg.norm(first_ring[37, :3, 0]) > 0.99
                for i in range(3):
                    echo = path("Chime." + str(i))
                    assert (
                        np.linalg.norm(echo[37 + 3 * i, :3, 3] - [0, -1.49, 1.256])
                        < 0.0001
                    )
            else:
                mouse = path("Mouse")
                assert (
                    np.max(mouse[:, 2, 3]) > 0.11
                    and max(np.linalg.norm(mouse[:, :3, 0], axis=1)) > 0.999
                )

    if actor == "organ_pipe_viper" and name == "Attack":

        def joints(b):
            return np.array([f[b] for f in frames]).reshape(-1, 4, 4)

        head = joints("Head")[:, :3, 3]
        assert head[:, 1].argmin() == 34
        assert abs(head[34, 0]) < 0.001 and head[34, 1] < -1.84
        assert 0.74 < head[34, 2] < 0.78 and head[20, 2] > 1.33
        for n, onset, release in (("Bass bell", 7, 14), ("Treble bell", 20, 25)):
            width = np.linalg.norm(joints(n)[:, :3, 0], axis=1)
            assert np.array_equal(
                np.flatnonzero(width > 1.66), np.arange(onset, release + 1)
            )
        base = joints("Segment.36")[:, :3, 3]
        assert np.max(np.abs(base - base[0])) < 0.0001
        fork = np.linalg.norm(joints("Tongue")[:, :3, 0], axis=1)
        assert fork[7] > 0.62 and fork[34] < 0.24

    if actor == "chapel_echo" and name == "Attack":
        from math import sin, cos

        for i, impact, side in [(3, 26, -1), (2, 45, 1)]:
            motion = np.array([f["Rib.%d" % i] for f in frames]).reshape(-1, 4, 4)
            centers = motion[:, :3, 3]
            x, y, z = centers[impact]
            fwd = x * sin(0.737) - y * cos(0.737)
            lateral = x * cos(0.737) + y * sin(0.737)
            print("Chapel pulse", i, centers[:, 2].argmin(), lateral, fwd, z)
            assert centers[:, 2].argmin() == impact and abs(fwd - 1.607) < 0.001
            assert abs(lateral - 0.17 * side) < 0.001 and abs(z - 0.149) < 0.001
            widths = np.linalg.norm(motion[:, :3, 0], axis=1)
            assert widths[impact] > widths[impact - 10] + 0.074
    if actor == "runa_folden":
        flame = np.array([f["Taper"] for f in frames]).reshape(-1, 4, 4)
        visible = np.linalg.norm(flame[:, :3, 0], axis=1)
        assert visible[0] < 0.001
        if name == "Victory":
            assert visible[37] > 0.95 and visible[-1] > 0.95
        else:
            assert visible.max() < 0.001
        if name == "Attack":
            assert all(f"Wax.{i}" in moving for i in range(14))
            assert (
                np.max(
                    abs(
                        np.array(frames[39]["Wax.0"]).reshape(4, 4)[:3, 3]
                        - [0, -1.7, 1.07]
                    )
                )
                < 0.002
            )
    if actor == "nima_cinder":

        def poses(key):
            return np.array([frame[key] for frame in frames]).reshape(-1, 4, 4)

        cord = poses("Cord")
        hook = poses("Case")
        radius = np.linalg.norm(hook[:, :3, 3] - cord[:, :3, 3], axis=1)
        assert np.max(np.abs(radius - np.hypot(0.12, 0.309))) < 1e-4
        pivot = np.linalg.inv(poses("Spine")) @ hook
        if name == "Attack":
            assert np.ptp(pivot[:, 2, 3]) > 0.075
            assert np.max(abs(poses("Frost.0")[33, :3, 3] - [0, -1.74, 1.14])) < 0.002
            assert all(f"Frost.{i}" in moving for i in range(17))
    if actor == "crucible_scuttler" and name == "Attack":

        def transforms(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        def endpoint(n):
            rest = rig.data.bones[n]
            if n.endswith(".Foot"):
                from math import sin, cos

                theta = -0.266
                point = [
                    s * 0.584 * cos(theta) + 0.867 * sin(theta),
                    s * 0.584 * sin(theta) - 0.867 * cos(theta),
                    0,
                ]
            else:
                point = rest.tail_local
            return (
                transforms(n)
                @ np.linalg.inv(np.array(rest.matrix_local))
                @ np.array([*point, 1])
            )

        for s in (-1, 1):
            tip = endpoint("Knocker." + str(s))
            local = (np.linalg.inv(transforms("Bowl")) @ tip[..., None])[:, :3, 0]
            hits = np.flatnonzero(np.linalg.norm(local - local[36], axis=1) < 0.0001)
            print("rap", s, hits, "mark", local[36])
            assert hits.tolist() == [14 if s < 0 else 25, 36]
            foot = "Leg0." + str(s) + ".Foot"
            lifted = endpoint(foot)[:, 2]
            print("claw", s, lifted[[0, 14, 25, 36, 42, 47]])
            assert 0 < lifted[14] < lifted[25] < lifted[36] and lifted[36] > 0.89
            assert np.abs(lifted[42:48]).max() < 0.001
            for j in (1, 2):
                support = transforms("Leg%d." % j + str(s) + ".Foot")
                print("stance", s, j, abs(support - support[0]).max())
                assert abs(support - support[0]).max() < 0.001
    if actor == "hett_sorn" and name == "Attack":
        toe = np.array([f["Toe"] for f in frames]).reshape(-1, 4, 4)[:, :3, 3]
        assert toe[22, 0] > 1.4 and toe[22, 1] > 0
        assert abs(toe[34, 0]) < 0.03 and toe[34, 1] < -1.61
        assert 0.59 < toe[34, 2] < 0.68 and toe[42, 0] < -0.56
        assert all(f"Chip.{i}" in moving for i in range(12))
    if actor == "cinder_sieve_worm" and name == "Attack":
        head = np.array([f["Head"] for f in frames]).reshape(-1, 4, 4)
        assert head[21, 2, 3] > 2.3 and 0.72 < head[42, 2, 3] < 0.88
        assert abs(head[42, 0, 3]) < 0.03 and head[42, 1, 3] < -1.18
        assert all(f"Fang.{i}" in moving for i in range(22))
    if actor == "kilnwhistle_runner" and name == "Attack":
        for side in (-1, 1):
            for i, cue in enumerate([7, 13, 18, 22]):
                tag = f"Pipe.{side}.{i}"
                pipe, reed = [
                    np.array([f[n] for f in frames]).reshape(-1, 4, 4)
                    for n in (tag, "Reed." + tag)
                ]
                local = (np.linalg.inv(pipe) @ reed)[:, :3, 3]
                travel = np.linalg.norm(local - local[0], axis=1)
                assert travel[cue] > 0.005 and travel[cue] > travel.max() - 0.0001
                assert max(travel[: cue - 1]) < 0.0001
    if actor == "zera_wicklow":
        if name != "Move":
            assert all(
                distance(f["Foot.-1"], first["Foot.-1"]) < 0.0001 for f in frames
            )
        if name == "Attack":

            def path(bone):
                return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

            seal = path("Seal")
            assert np.linalg.norm(seal[35, :3, 3] - [0, -1.53, 1.089]) < 0.0001
            assert np.linalg.norm(seal[35, :3, 0]) > 0.99
            for j in range(15):
                ink = path("Script." + str(j))
                framespan = slice(24, 40) if j < 14 else slice(35, 40)
                tip = ink[framespan] @ [0, 0.1, 0, 1]
                nextbone = "Script." + str(j + 1) if j < 14 else "Seal"
                assert (
                    np.linalg.norm(tip[:, :3] - path(nextbone)[framespan, :3, 3])
                    < 0.0001
                )
                assert (
                    np.linalg.norm(ink[0, :3, 0]) < 0.001
                    and np.linalg.norm(ink[-1, :3, 0]) < 0.001
                )
            middle = path("Write.2")
            fingertip = (middle @ np.linalg.inv(middle[0])) @ [0.286, -0.252, 0.726, 1]
            assert (
                np.abs(fingertip[24:40, :3] - path("Script.0")[24:40, :3, 3]).max()
                < 0.0001
            )

    if actor == "anis_bask":
        if name != "Move":
            assert all(distance(f["Foot.1"], first["Foot.1"]) < 0.0001 for f in frames)
        if name == "Attack":

            def path(bone):
                return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

            bird = path("Swallow")
            brush = path("Brush")
            tip = brush @ [0, 0.252, 0, 1]
            print(tip[[22, 28, 31, 35, 39]])
            assert np.linalg.norm(tip[31, :3] - bird[31, :3, 3]) < 0.0001
            assert np.linalg.norm(bird[39, :3, 3] - [0, -1.48, 1.158]) < 0.0001
            assert np.linalg.norm(bird[39, :3, 0]) > 0.99
            for s in ("-1", "1"):
                q = np.linalg.inv(bird[32:41]) @ path("Pinion." + s)[32:41]
                assert np.max(abs(q - q[0])) > 0.8
            for i in range(9):
                size = np.linalg.norm(path("Daub." + str(i))[:, :3, 0], axis=1)
                assert size[0] < 0.001 and size[-1] < 0.001 and max(size) > 0.9

    if actor == "odo_spur" and name == "Attack":
        horn = np.array([f["Horn"] for f in frames]).reshape(-1, 4, 4)
        root = np.array([f["Root"] for f in frames]).reshape(-1, 4, 4)
        assert (
            np.max(
                abs(
                    (horn[:, :3, 3] - root[:, :3, 3])
                    - (horn[0, :3, 3] - root[0, :3, 3])
                )
            )
            < 1e-4
        )
        assert abs(np.array(frames[37]["Oil.0"])[7] + 1.72) < 1e-4
    if actor == "frit_skimmer" and name == "Attack":
        flare = np.array([f["Flare.2"] for f in frames]).reshape(-1, 4, 4)
        assert (
            np.linalg.norm(flare[20, :3, 0]) > 0.99
            and np.linalg.norm(flare[40, :3, 0]) < 0.001
        )
        assert frames[40]["Root"][7] < -0.94
    if actor == "glaze_needle" and name == "Attack":

        def motion(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        inverse = np.linalg.inv(motion("Root"))
        for s in ("1", "-1"):
            for j in range(3):
                n = "Leg%d." % j + s + ".Foot"
                feet = motion(n)
                assert abs(feet[:8] - feet[0]).max() < 0.0002, n
                assert abs(feet[51:] - feet[0]).max() < 0.0002, n
                radii = np.linalg.norm((inverse @ feet)[:, :3, 3], axis=1)
                print(n, "tuck", radii[[0, 19, 24, 34]].round(4))
                assert radii[19:35].max() < 0.68 * radii[0], n
        from math import sin, cos

        theta = -0.831
        f = np.array([sin(theta), -cos(theta), 0])
        r = np.array([cos(theta), sin(theta), 0])
        end = rig.data.bones["Sting"].tail_local
        rest = rig.data.bones["Sting"].matrix_local
        tip = (motion("Sting") @ np.linalg.inv(np.array(rest)) @ np.array([*end, 1]))[
            :, :3
        ]
        depth = tip @ f
        print("Strike", depth[[0, 19, 34, 58]], (tip @ r)[34], tip[34, 2])
        assert depth.argmax() == 34 and depth[34] > 2.3 and depth[19] < -0.7
        assert abs((tip @ r)[34]) < 0.001 and tip[34, 2] > 0.77
    if actor == "cor_rindle":
        if name != "Move":
            assert all(distance(f["Foot.1"], first["Foot.1"]) < 0.0001 for f in frames)
        if name == "Attack":
            assert {"Implement", "Glass.0", "Glass.12", "Saffron"} <= moving
            grip = np.array([f["Implement"] for f in frames]).reshape(-1, 4, 4)
            refs = grip @ np.linalg.inv(grip[0])
            for tooth in range(8):
                # Tip centers sit 6.5 mm above zero, leaving 0.5 mm below the tip.
                a = 0.184
                y = 0.083 * np.cos(a) - 0.117 * np.sin(a)
                tip = refs @ [-0.423 + (tooth - 3.5) * 0.073, -0.486 + y, 0.0065, 1]
                assert abs(tip[36, 2] - 0.0065) < 0.0001 and tip[36, 1] < -1.34
                if tooth == 4:
                    print("Rake tip", tip[36, :3])
            for i in range(13):
                slivers = np.array([f["Glass." + str(i)] for f in frames]).reshape(
                    -1, 4, 4
                )
                size = np.linalg.norm(slivers[:, :3, 0], axis=1)
                assert size[0] < 0.001 and size[-1] < 0.001 and max(size) > 0.9
    if actor == "scoria_mauler" and name == "Attack":
        steam = np.array([f["Breath.0"] for f in frames]).reshape(-1, 4, 4)
        assert np.linalg.norm(steam[0, :3, 0]) < 0.00101
        assert np.linalg.norm(steam[4:22, :3, 0], axis=1).max() > 0.25
        assert np.linalg.norm(steam[34, :3, 0]) < 0.00101
        assert {"Jaw", "Neck", "Ear.1", "Breath.0"} <= moving
    if actor == "cor_rindle" and name == "Attack":
        assert {"Hand.-1", "Hand.1", "Implement", "Glass.0", "Glass.12"} <= moving
        shard = np.array([f["Glass.0"] for f in frames]).reshape(-1, 4, 4)
        assert shard[38, 2, 3] > shard[33, 2, 3] + 0.05
    if actor == "eska_rill" and name == "Attack":
        for fr in [*range(7, 16), *range(44, 52)]:
            latch, tip = [
                np.array(frames[fr][bone]).reshape(4, 4)[:3, 3]
                for bone in ("Latch", "Finger tip")
            ]
            assert np.linalg.norm(latch - tip) < 1.0e-4, (fr, latch, tip)
        assert {"Glaze.0", "Visor", "Bowl"} <= moving
    if actor == "tova_lye" and name == "Attack":
        mould = np.array([f["Implement"] for f in frames]).reshape(-1, 4, 4)
        assert mould[26, 1, 3] < mould[0, 1, 3] - 0.134
    if name == "Attack":
        assert all(prop in moving for hand, prop in grips), (name, moving)
    if actor in ("mira_croft", "fenn_kiver"):
        # Support foot matrix constant during the forward plant.
        if name != "Move":
            for frame in frames:
                assert distance(frame["Foot.1"], first["Foot.1"]) < 1e-4
        if name == "Attack" and actor == "mira_croft":
            impacts = []
            for i in range(17):
                coords = np.array([f[f"Seed.{i}"] for f in frames]).reshape(-1, 4, 4)
                heights = coords[:, 2, 3]
                widths = np.linalg.norm(coords[:, :3, 0], axis=1)
                hits = np.flatnonzero((heights < 0.014) & (widths > 0.36))
                assert (
                    len(hits) > 0
                    and max(heights) > 1.23
                    and min(coords[:, 1, 3]) < -1.1
                ), (i, heights)
                impacts.append(hits[0])
            assert max(impacts) - min(impacts) >= 4
            print("Mira impacts", impacts)
        if name == "Attack" and actor == "fenn_kiver":
            for i in range(3):
                assert f"Sling.{i}" in moving
                for frame in frames:
                    a, b = [
                        np.array(frame[bone]).reshape(4, 4)
                        for bone in [f"Sling.{i}", "Sweep brush"]
                    ]
                    assert np.linalg.norm(a[:3, 3] - b[:3, 3]) < 1e-4
    if actor == "pump_leech" and name == "Attack":
        collar = np.array([f["Collar"] for f in frames]).reshape(-1, 4, 4)
        mouth = np.array([f["Head"] for f in frames]).reshape(-1, 4, 4)
        assert np.abs(collar[:, :3, 3] - collar[0, :3, 3]).max() < 1e-5
        reach = np.linalg.norm(mouth[:, :3, 3] - mouth[0, :3, 3], axis=1)
        assert reach[33] > 0.34 and reach[:20].max() < 0.15
        # The swelling should pass the first loop before the upper arch.
        peaks = []
        for i in (7, 15, 22):
            coil = np.array([f[f"Segment.{i}"] for f in frames]).reshape(-1, 4, 4)
            widths = np.linalg.norm(coil[:, :3, 0], axis=1)
            assert widths.max() > 1.20
            peaks.append(widths.argmax())
        assert peaks[0] < peaks[1] < peaks[2] < 33
    if actor == "bodil_knell" and name == "Attack":
        assert "Clapper" in moving
        for side in (-1, 1):
            assert all(f"Bell.{side}.{i}" in moving for i in range(3))
            assert f"Forearm.{side}" in moving
    if actor == "hearth_draft" and name == "Attack":
        assert "Grate" in moving
        for i in range(16):
            matrices = np.array([f[f"Ash.{i}"] for f in frames]).reshape(-1, 4, 4)
            visible = matrices[np.linalg.norm(matrices[:, :3, 0], axis=1) > 0.35, :3, 3]
            reach = visible @ np.array([0.8, -0.6, 0])
            apex = visible[:, 2].argmax()
            assert visible[0, 2] < 0.6 and visible[apex, 2] > 1.45, i
            assert reach[0] > 0.69 and reach.min() < 0.51 and reach[-1] > 1.32, i
    if actor == "tallow_flutter" and name == "Attack":
        # Every bead must grow at the rim, fall and spread at floor height.
        impacts = []
        for i in range(8):
            bead = "Wax." + str(i)
            matrices = np.array([f[bead] for f in frames]).reshape(-1, 4, 4)
            heights = matrices[:, 2, 3]
            widths = np.linalg.norm(matrices[:, :3, 0], axis=1)
            assert max(heights[widths > 0.9]) > 0.1, bead
            contact = np.flatnonzero((heights < 0.004) & (widths > 2))
            assert len(contact) >= 3, bead
            impacts.append(contact[0])
        assert max(impacts) - min(impacts) >= 5, impacts
    if actor == "bread_mite_swarm":
        assert all("Nymph_" + str(i) in moving for i in range(11)), (name, moving)
    if name in ("Idle", "Move", "Attack", "Hit", "Dodge"):
        error = max(distance(first[b], last[b]) for b in first)
        assert error < 1e-4, (name, error)
    print(actor, name, count, "frames,", len(moving), "moving bones")
    if actor == "cato_cress":
        for frame in frames:
            a, b, c, d = [
                np.array(frame[bone]).reshape(4, 4)
                for bone in ["Hand.-1", "Wicker", "Scale", "Pan"]
            ]
            assert np.linalg.norm(a[:3, 3] - b[:3, 3]) < 1e-4
            assert abs(np.linalg.norm(c[:3, 3] - d[:3, 3]) - 0.177) < 1e-4
            if name != "Move":
                assert distance(first["Foot.1"], frame["Foot.1"]) < 1e-4
        if name == "Attack":
            assert all(j in moving for j in ["Wicker", "Pan", "Scale"])
            pans = np.array([f["Pan"] for f in frames]).reshape(-1, 4, 4)
            print("Vertical range", pans[:, 2, 3].min(), pans[:, 2, 3].max())
            print("Swing", pans[:, 1, 3].min(), pans[:, 1, 3].max())
    if actor == "tinder_prowler" and name == "Attack":
        # One complete wheel, fired from the mane in staggered waves.
        pivots = np.array([f["Root"] for f in frames]).reshape(-1, 4, 4)
        delta = pivots @ np.linalg.inv(pivots[0])
        angle = np.unwrap(np.arctan2(delta[:, 1, 0], delta[:, 0, 0]))
        assert abs(angle[-1] - 2 * np.pi) < 1e-4
        launches = []
        for i in range(17):
            cloud = np.array([f[f"Spark.{i}"] for f in frames]).reshape(-1, 4, 4)
            visible = np.flatnonzero(np.linalg.norm(cloud[:, :3, 0], axis=1) > 0.5)
            assert len(visible) >= 5 and visible[0] > 0 and visible[-1] < count
            assert cloud[visible[0], 2, 3] > 0.45
            launches.append(visible[0])
        assert max(launches) - min(launches) >= 16
    if actor == "harl_tench" and name == "Attack":
        for joint in (
            "Sweeping eel neck",
            "Throat",
            "Ear fin.1",
            "Ear fin.-1",
            "Gill.1",
            "Gill.-1",
        ):
            assert joint in moving
        heads = np.array([f["Head"] for f in frames]).reshape(-1, 4, 4)
        # Measure travel from the raised windup, then check the low contact.
        assert heads[20, 1, 3] - heads[34, 1, 3] > 0.54
        assert heads[34, 1, 3] < -0.59
        assert heads[34, 2, 3] < 1.4
    if actor == "sootpot_brute" and name == "Attack":
        # Compare the door to its moving housing before counting the rattles.
        def transforms(bone):
            return np.array([f[bone] for f in frames]).reshape(-1, 4, 4)

        hinge = np.linalg.inv(transforms("Boiler")) @ transforms("Grate")
        opened = np.linalg.norm(hinge - hinge[0], axis=(1, 2))
        assert opened[15] > 0.32 and opened[28] > 0.32 and opened[21] < 0.2, opened
        for side in ["1", "-1"]:
            wrist = transforms("Hand." + side)
            assert np.max(wrist[:36, 2, 3]) - wrist[39, 2, 3] > 0.32
    if actor == "leda_pike" and name == "Attack":
        flight = np.array([f["Chickadee"] for f in frames]).reshape(-1, 4, 4)
        assert flight[28, 1, 3] < -1.6 and 0.8 < flight[28, 2, 3] < 1.1
        for side in ("1", "-1"):
            wing = np.array([f["Wing." + side] for f in frames]).reshape(-1, 4, 4)
            local = np.linalg.inv(flight) @ wing
            assert np.max(abs(local - local[0])) > 0.5
    if actor == "nett_ower":
        assert "Lamp hoop" in moving
        for frame in frames:
            handle, lamp = (
                np.array(frame[k]).reshape(4, 4) for k in ("Hand.-1", "Lamp hoop")
            )
            distance_to_hand = np.linalg.norm(lamp[:3, 3] - handle[:3, 3])
            assert abs(distance_to_hand - 0.2692) < 0.001, distance_to_hand
            if name != "Move":
                assert distance(frame["Foot.1"], first["Foot.1"]) < 1e-4
        if name == "Idle":
            order = []
            for j in range(3):
                for s in (-1, 1):
                    parent = f"Elevated shoulder.{s}"
                    angles = []
                    for face in ("Closing eyelid", "Rear eyelid"):
                        bone = f"{face}.{s}.{j}"
                        assert bone in moving
                        local = [
                            np.linalg.inv(np.array(f[parent]).reshape(4, 4))
                            @ np.array(f[bone]).reshape(4, 4)
                            for f in frames
                        ]
                        turn = [
                            np.arccos(
                                np.clip(
                                    (
                                        np.trace((m @ np.linalg.inv(local[0]))[:3, :3])
                                        - 1
                                    )
                                    / 2,
                                    -1,
                                    1,
                                )
                            )
                            for m in local
                        ]
                        assert max(turn) > 0.318
                        angles.append(turn)
                    assert np.allclose(angles[0], angles[1], atol=0.001)
                    order.append(np.flatnonzero(np.array(angles[0]) > 0.315)[0])
            print("Blinks", order)
            assert min(np.diff(order)) > 8
    if actor == "owey_rasp" and name == "Attack":
        jaw_base = np.array([f["Nested jaws"] for f in frames]).reshape(-1, 4, 4)
        opens = []
        for i in range(4):
            jaw = np.array([f[f"Vertical jaw {i}"] for f in frames]).reshape(-1, 4, 4)
            local = np.linalg.inv(jaw_base) @ jaw
            opens.append(
                np.flatnonzero(np.linalg.norm(local - local[0], axis=(1, 2)) > 0.2)[0]
            )
        assert opens == [9, 12, 15, 18], opens
    if actor == "illa_rung" and name == "Attack":
        rail = np.array([f["Rail neck"] for f in frames]).reshape(-1, 4, 4)
        peaks = []
        for i in range(7):
            rungs = np.array([f[f"Finger rung {i}"] for f in frames]).reshape(-1, 4, 4)
            local = np.linalg.inv(rail) @ rungs
            peaks.append(np.argmax(np.linalg.norm(local - local[0], axis=(1, 2))))
        assert (
            peaks == sorted(peaks, reverse=True) and peaks[0] - peaks[-1] >= 10
        ), peaks
    if actor == "mila_thrum" and name == "Attack":
        hub = np.array([f["Central spindle"] for f in frames]).reshape(-1, 4, 4)
        spin = hub @ np.linalg.inv(hub[0])
        angle = np.unwrap(np.arctan2(spin[:, 1, 0], spin[:, 0, 0]))
        assert np.ptp(angle) > 5
        wrists = [
            np.array([f["Silk" + s] for f in frames]).reshape(-1, 4, 4)
            for s in ("-1", "1")
        ]
        assert all(w[32, 1, 3] < -0.5 for w in wrists)
        assert abs(wrists[0][32, 0, 3] - wrists[1][32, 0, 3]) < 0.23
    if actor == "orven_tack":
        for side in (-1, 1):
            drum = f"Rib drum{side}"
            skin = f"Sounding skin.{side}"
            wrist = f"Beating arm{side}.distal"
            assert {drum, skin, wrist} <= moving
            if name == "Attack":

                def matrices(key):
                    return np.array([f[key] for f in frames]).reshape(-1, 4, 4)

                wrists, pads = (matrices(x)[:, :3, 3] for x in (wrist, skin))
                gaps = np.linalg.norm(wrists - pads, axis=1) - 0.039
                assert np.min(gaps) > -0.00005
                assert np.flatnonzero(gaps < 0.00005).tolist() == [
                    13 if side < 0 else 23,
                    38,
                ]
                assert gaps[33] > 0.22 and gaps[42] > 0.16
                response = (np.linalg.inv(matrices(drum)) @ matrices(skin))[:, :3, 3]
                assert 0.025 < np.linalg.norm(response[38] - response[0]) < 0.027
                assert (
                    max(distance(frame["Foot.1"], first["Foot.1"]) for frame in frames)
                    < 1e-4
                )
    if actor == "darr_woad":
        for side in ("1", "-1"):
            pouch = "Sealed purse." + side
            inverse = np.linalg.inv(
                np.array([f[pouch] for f in frames]).reshape(-1, 4, 4)
            )
            for i in range(19):
                coin = "Impression." + side + "." + str(i)
                neutral = (
                    rig.data.bones[pouch].matrix_local.inverted()
                    @ rig.data.bones[coin].matrix_local
                ).translation
                position = (
                    inverse @ np.array([f[coin] for f in frames]).reshape(-1, 4, 4)
                )[:, :3, 3]
                assert (
                    np.max(np.linalg.norm(position - np.array(neutral), axis=1)) > 0.008
                ), (name, coin)

    if actor == "uma_sallow" and name == "Attack":
        spine = np.linalg.inv(np.array([f["Spine"] for f in frames]).reshape(-1, 4, 4))
        for joint, peak in zip(
            ["Veiled presence " + str(i) for i in range(4)] + ["Press 0", "Press 1"],
            [22, 25, 27, 28, 29, 33],
        ):
            relative = spine @ np.array([f[joint] for f in frames]).reshape(-1, 4, 4)
            travel = np.linalg.norm(relative[:, :3, 3] - relative[0, :3, 3], axis=1)
            assert travel.max() > (0.275 if joint.startswith("Press") else 0.13)
            assert travel[peak] >= travel.max() - 0.001, (joint, travel.argmax())
    if actor == "irin_baleen":
        for s in (-1, 1):
            wrist = f"Bucket wrist{s}.distal"
            pail = f"Pail.{s}"
            assert {wrist, pail, "Chest trough", "Water can"} <= moving
            for f in frames:
                hand, vessel = (np.array(f[k]).reshape(4, 4) for k in (wrist, pail))
                delta = (np.linalg.inv(hand) @ vessel)[:3, 3]
                bind_pose = (
                    np.linalg.inv(np.array(first[wrist]).reshape(4, 4))
                    @ np.array(first[pail]).reshape(4, 4)
                )[:3, 3]
                assert np.linalg.norm(delta - bind_pose) < 0.0001
                assert abs(np.linalg.norm(delta) - 0.0702) < 0.001
        if name == "Attack":
            reach = np.array([f["Surge.5"] for f in frames]).reshape(-1, 4, 4)
            assert -1.44 < reach[37, 1, 3] < -1.38 and 0.93 < reach[37, 2, 3] < 1
            assert np.linalg.norm(reach[37, :3, 2]) > 1
            for frame in frames:
                assert distance(frame["Foot.1"], first["Foot.1"]) < 0.0001
    if actor == "canoness_vael_kindly_knife":
        assert {"Veil", "Fingers.L", "Orphrey"} <= moving
        for s in ("L", "R"):
            for i in (1, 2, 3):
                assert f"wing.{s}.{i}.leaf" in moving
                assert f"wing.{s}.{i}.hinge" in moving
        if name == "Attack":
            for f in frames:
                assert distance(f["foot.R"], first["foot.R"]) < 0.0001
            for i in range(6):
                motes = np.array([f[f"Memory.{i}"] for f in frames]).reshape(-1, 4, 4)
                assert (
                    motes[41, 1, 3] < -1.49 and np.linalg.norm(motes[41, :3, 0]) > 0.74
                )
                palm = np.array(frames[59]["Fingers.L"]).reshape(4, 4)
                assert np.linalg.norm(motes[59, :3, 3] - palm[:3, 3]) < 0.01
    if actor == "cathedral_stag":
        if name == "Attack":
            for i in (2, 3):
                joint = "hoof." + str(i)
                assert max(distance(f[joint], first[joint]) for f in frames) < 1e-4
        if name == "Move":
            for i, k in enumerate((8, 24, 24, 8)):
                joint = "hoof." + str(i)
                assert frames[k][joint][11] - first[joint][11] > 0.09
    if actor == "deacon_halix_bell_of_noon" and name == "Attack":
        pulse = frames[36]["Noon.0"]
        assert pulse[7] < -1.70 and 1.34 < pulse[11] < 1.40

    if actor == "tilla_dane" and name == "Attack":
        mats = lambda b: np.array([f[b] for f in frames]).reshape(-1, 4, 4)

        palm, bulb = mats("Hand.-1"), mats("Turnip")
        local = np.linalg.inv(palm) @ bulb
        assert np.max(np.abs(local[9:27] - local[10])) < 0.0001
        assert -1.59 < bulb[34, 1, 3] < -1.49 and 0.84 < bulb[34, 2, 3] < 1.1
        assert bulb[40, 2, 3] < 0.16 and bulb[45, 2, 3] > 0.24
        scene.frame_set(40)
        graph = bpy.context.evaluated_depsgraph_get()
        obj = next(
            obj
            for obj, c in bodies
            if obj.vertex_groups.get("Turnip") and len(obj.data.vertices) > 5000
        )
        group = obj.vertex_groups["Turnip"].index
        deformed = obj.evaluated_get(graph)
        low = min(
            deformed.data.vertices[v.index].co.z
            for v in obj.data.vertices
            if any(g.group == group for g in v.groups)
        )

        assert abs(low) < 0.001

    if actor == "armistice_giant" and name == "Attack":
        mast = np.array([f["Truce"] for f in frames]).reshape(-1, 4, 4)
        assert 1.49 < 1.61 * np.linalg.norm(mast[46, :3, 1]) < 1.51
        for i in (24, 46):
            assert frames[i]["envoy.0"][7] * frames[i]["envoy.1"][7] < -0.03
    if actor == "jana_vetch" and name in ("Attack", "Victory"):

        lips = np.array([0.01643357, -0.16253494, 1.570173]) - np.array(
            [0, -0.021, 1.489]
        )
        tip = np.array([0.10401052, -0.02919492, 0.17776847])

        def points(b, off):
            return (
                np.array([f[b] for f in frames]).reshape(-1, 4, 4)
                @ np.linalg.inv(np.array(rig.data.bones[b].matrix_local))
                @ np.r_[off + np.array(rig.data.bones[b].head_local), 1]
            )[:, :3]

        error = np.linalg.norm(points("Head", lips) - points("Implement", tip), axis=1)
        a, b = (18, 37) if name == "Attack" else (19, 29)
        print(name, "whistle contact", error[a:b].max())
        assert error[a:b].max() < 0.0001
        if name == "Attack":
            ring = points("Call.0", np.zeros(3))
            assert -1.61 < ring[32, 1] < -1.56
            assert ring[22, 1] > -0.5

    if actor == "kell_oren":
        if name == "Attack":
            handle = np.array([f["Implement"] for f in frames]).reshape(-1, 4, 4)
            rest = np.linalg.inv(np.array(rig.data.bones["Implement"].matrix_local))
            tip = handle @ rest @ np.array([0.364, -0.29, 1.501, 1])
            heel = handle @ rest @ np.array([0.364, -0.29, 0, 1])
            assert tip[19, 1] < -0.91 and tip[27, 1] > -0.59
            assert tip[37, 1] < -1.15 and abs(tip[37, 0]) < 0.06
            assert np.min(heel[30:42, 0]) > 0.5
        if name != "Move":
            assert all(distance(f["Foot.1"], first["Foot.1"]) < 1e-4 for f in frames)

    if actor == "amos_bracken":
        if name == "Attack":
            assert "Square hinge" in moving
            hinge = np.array([f["Square hinge"] for f in frames]).reshape(-1, 4, 4)
            # The hinge is modelled down the 234 mm leaf. Blender's local Y
            # follows the leaf. Measure the actual endpoint from the bind pose.
            c, s = np.cos(0.341), np.sin(0.341)
            tip = np.linalg.inv(
                np.array(rig.data.bones["Square hinge"].matrix_local)
            ) @ np.array(
                [
                    -0.042 + 0.156 * s + 0.177 * c,
                    -0.309,
                    1.246 - 0.156 * c + 0.177 * s,
                    1,
                ]
            )
            edge = hinge @ tip
            assert edge[19, 1] > -0.26 and edge[27, 1] > -1.18
            assert np.max(np.abs(edge[28:32, :3] - [-0.006, -1.202, 1.2])) < 0.002
        if name != "Move":
            assert all(distance(f["Foot.-1"], first["Foot.-1"]) < 1e-4 for f in frames)

    if actor == "iben_rusk" and name == "Attack":

        def transforms(b):
            return np.array([f[b] for f in frames]).reshape(-1, 4, 4)

        for i in range(16):
            tr = transforms(f"Bean.{i}")
            points = tr[:, :3, 3]
            scales = np.linalg.norm(tr[:, :3, 0], axis=1)
            assert -1.96 < points[39, 1] < -1.24
            assert points[29, 2] > 1 and points[44 + i % 5, 2] < 0.018
            assert scales[39] > 0.999
        for i in range(6):
            tr = transforms(f"Shoot.{i}")
            sizes = np.linalg.norm(tr[:, :3, 0], axis=1)
            assert sizes[0] < 0.001 and sizes[-1] < 0.001 and max(sizes) > 0.999
            bloomed = tr[sizes > 0.1, :3, 3]
            assert np.allclose(bloomed[:, 2], 0.016, atol=0.0001)
            assert (
                np.linalg.norm(bloomed[0] - transforms(f"Bean.{i}")[44 + i % 5, :3, 3])
                < 0.001
            )

    if actor == "fence_runner" and name == "Attack":
        for j in range(5):
            thorn = np.array([f["Briar." + str(j)] for f in frames]).reshape(-1, 4, 4)
            assert abs(thorn[30, 0, 3] - (1.60 - 0.059 * j)) < 0.012
            assert abs(thorn[30, 1, 3] - 0.09 * (j - 2)) < 0.018
            assert np.linalg.norm(thorn[40, :3, 0]) < 0.001
    if actor == "noll_brace":
        if name == "Attack":
            mallet = np.array([f["Implement"] for f in frames]).reshape(-1, 4, 4)
            points = (
                np.linalg.inv(np.array(rig.data.bones["Implement"].matrix_local))
                @ np.array(
                    [
                        [
                            0.027 + x,
                            -0.412 + 0.076 * np.sin(a),
                            0.071 + 0.076 * np.cos(a),
                            1,
                        ]
                        for a in np.arange(8) * np.pi / 4 + np.pi / 8
                        for x in (-0.104, 0.108)
                    ]
                ).T
            )
            rim = mallet @ points
            low = np.min(rim[:, 2], axis=1)
            assert low[24] > 0.96 and low[33] > 0.04
            assert abs(low[34] - 0.001) < 1e-4 and 0.001 < low[35] < 0.002
            assert np.mean(rim[34, 1]) < -1.13
        if name != "Move":
            assert all(distance(f["Foot.1"], first["Foot.1"]) < 1e-4 for f in frames)
        if name == "Move":
            mallet = np.array([f["Implement"] for f in frames]).reshape(-1, 4, 4)
            assert np.max(mallet[:, 1, 3]) < -0.311

    if actor == "eris_holt":
        if name == "Attack":
            grip = np.array([f["Implement"] for f in frames]).reshape(-1, 4, 4)
            rest = (
                np.linalg.inv(grip[0])
                @ np.array([[0.424, -0.281, 0.001, 1], [0.565, -0.281, 0.055, 1]]).T
            )
            toes = grip @ rest
            print("contact", toes[31:34, :, :].round(4))
            assert toes[22, 2, 0] > 0.321 and toes[30, 2, 0] > 0.013
            assert abs(toes[31, 2, 0] - 0.001) < 1e-4 and toes[31, 2, 1] > 0.005
            assert abs(toes[33, 2, 1] - 0.001) < 0.0005
            assert np.max(np.abs(toes[31:34, :3, 0] - toes[31, :3, 0])) < 1e-4
            assert toes[31, 1, 0] < -1.22
        if name != "Move":
            assert all(distance(f["Foot.1"], first["Foot.1"]) < 1e-4 for f in frames)

    if actor == "perrin_lark" and name == "Attack":
        from mathutils import Matrix, Vector

        def mark(b, p):
            local = rig.data.bones[b].matrix_local.inverted() @ Vector(p)
            return Matrix(np.array(frames[30][b]).reshape(4, 4)) @ local

        hammer = mark("Mallet", (-0.387, -0.148, 0.629))
        slate = mark(
            "Implement",
            Vector((0.281, -0.294, 1.294))
            + Matrix.Rotation(0.427, 3, "X") @ Vector((-0.097, 0.028, 0.031)),
        )
        assert (hammer - slate).length < 0.0001
    if actor == "the_unentered" and name == "Attack":
        t = frames[31]
        for i, angle in enumerate([-0.119, 0.979, 0.478, -0.119, -0.478, -0.97, 0.219]):
            bone = "tablet." + str(i)
            a = np.array(t[bone]).reshape((4, 4))
            M = np.array(rig.data.bones[bone].matrix_local)
            rot = (a @ np.linalg.inv(M))[:3, :3]
            width = rot @ np.array([np.cos(angle), np.sin(angle), 0])
            print(bone, "edge-on", width.round(3))
            assert abs(width[0]) < 0.01
        for j in range(2):
            ash = np.array(frames[44]["ash." + str(j)]).reshape((4, 4))
            assert abs(ash[0, 3]) < 0.085 and ash[1, 3] < -2.64
    if actor == "teth_varo":
        if name == "Attack":
            assert {"case", "lid", "staff", "Prohibition"} <= moving
            stamp = np.array([f["Prohibition"] for f in frames]).reshape(-1, 4, 4)
            assert np.max(np.abs(stamp[36, :3, 3] - [0, -1.471, 1.29])) < 0.001
            assert np.linalg.norm(stamp[36, :3, 0]) > 0.995
            assert np.linalg.norm(stamp[56, :3, 0]) < 0.001
        if name != "Move":
            assert all(distance(f["R.foot"], first["R.foot"]) < 1e-4 for f in frames)
    if actor == "etta_gorse":

        def matrices(b):
            return np.array([f[b] for f in frames]).reshape(-1, 4, 4)

        heel = matrices("Heel")
        assert heel[:, 2, 3].min() > -0.001
        if name == "Idle":
            print("Fixed heel", np.max(abs(heel[:, :3, 3] - heel[0, :3, 3])))
            assert np.max(abs(heel[:, :3, 3] - heel[0, :3, 3])) < 0.0001
        if name == "Attack":
            assert abs(heel[33, 0, 3]) < 0.075
            assert heel[33, 1, 3] < -1.77 and 0.9 < heel[33, 2, 3] < 1.19
            for i in range(11):
                ember = matrices(f"Cinder.{i}")
                assert np.linalg.norm(ember[35 + i % 6, :3, 0]) > 0.999
                assert np.linalg.norm(ember[0, :3, 0]) < 0.001
    if actor == "lev_mote":
        if name != "Move":
            assert all(distance(f["Foot.1"], first["Foot.1"]) < 0.0001 for f in frames)
        if name == "Attack":
            assert {"Hand.1", "Implement", "Water.0", "Water.14"} <= moving
            palm = np.array([f["Hand.1"] for f in frames]).reshape(-1, 4, 4)
            assert abs(palm[34, 0, 3]) < 0.16 and palm[34, 1, 3] < -1.18
            for i in range(3, 15):
                drops = np.array([f["Water." + str(i)] for f in frames]).reshape(
                    -1, 4, 4
                )
                widths = np.linalg.norm(drops[:, :3, 0], axis=1)
                assert widths[0] < 0.001 and widths[-1] < 0.001 and max(widths) > 0.58
    if actor == "rush_loom_spider" and name == "Attack":
        sail = np.array([f["Loom"] for f in frames]).reshape(-1, 4, 4)
        assert (
            np.linalg.norm(sail[23, :3, 0]) < 0.54
            and np.linalg.norm(sail[35, :3, 0]) > 1.2
        )
        for j in range(3):
            reed = np.array([f[f"Reed.{j}"] for f in frames]).reshape(-1, 4, 4)
            assert reed[39, 1, 3] < -1.1 and abs(reed[39, 0, 3]) < 0.17
    if actor == "eelgrass_strangler" and name == "Attack":
        loop = np.array([f["Lariat"] for f in frames]).reshape(-1, 4, 4)
        assert abs(np.linalg.norm(loop[23, :3, 0]) - 0.459) < 0.003
    if actor == "deni_hush" and name == "Attack":
        chain = np.array(
            [[f[f"Leech.{i}"] for i in range(19)] for f in frames]
        ).reshape(-1, 19, 4, 4)
        assert np.linalg.norm(chain[36, -1, :3, 3] - [-0.04, -1.683, 1.061]) < 0.0001
        assert (
            np.max(np.linalg.norm(np.diff(chain[36, :, :3, 3], axis=0), axis=1)) < 0.083
        )
        lid = np.array([f["Lid"] for f in frames]).reshape(-1, 4, 4)
        jar = np.array([f["Implement"] for f in frames]).reshape(-1, 4, 4)
        local = np.linalg.inv(jar) @ lid
        assert np.linalg.norm(local[0] - local[31]) > 1
    if actor == "deni_hush" and name == "Victory":
        tr = np.array([f["Leech.18"] for f in frames]).reshape(-1, 4, 4)
        assert tr[58, 2, 3] < 0.081
    if actor == "las_marr":
        if name != "Move":
            assert all(
                distance(f["Foot.-1"], first["Foot.-1"]) < 0.0001 for f in frames
            )
        if name == "Attack":
            assert {"Implement", "Peal.0", "Lamp", "Flask"} <= moving
            cane = np.array([f["Implement"] for f in frames]).reshape(-1, 4, 4)
            bells = cane[:, :3, 3] + 0.994 * cane[:, :3, 1]
            print("Bell lip", bells[19], bells[38])
            assert (
                abs(bells[38, 0]) < 0.01
                and bells[38, 1] < -1.44
                and bells[38, 2] < 0.049
            )
            for i in (19, 38):
                assert (
                    0.003 < bells[i, 2] - 0.055 * np.linalg.norm(cane[i, :2, 1]) < 0.006
                )
            for i in range(3):
                pulse = np.array([f["Peal." + str(i)] for f in frames]).reshape(
                    -1, 4, 4
                )
                radius = np.linalg.norm(pulse[:, :3, 0], axis=1)
                assert radius[0] < 0.001 and radius[-1] < 0.001 and max(radius) > 0.72
    if actor == "jori_wale":
        if name != "Move":
            assert all(distance(f["Foot.1"], first["Foot.1"]) < 0.0001 for f in frames)
        if name == "Attack":
            assert {"Implement", "Comb.0", "Comb.5", "Hoop.1"} <= moving
            fan = np.array([f["Implement"] for f in frames]).reshape(-1, 4, 4)
            assert abs(fan[32, 0, 3]) < 0.09 and fan[32, 1, 3] < -1.0
            comb = np.array([f["Comb.5"] for f in frames]).reshape(-1, 4, 4)
            leaf = np.linalg.inv(fan) @ comb
            assert np.linalg.norm(leaf[21] - leaf[32]) > 1.0
    if actor == "pol_dew":

        def mats(b):
            return np.array([f[b] for f in frames]).reshape(-1, 4, 4)

        if name == "Idle":
            print(
                "Ferrule drift",
                np.max(abs(mats("Ferrule")[:, :3, 3] - mats("Ferrule")[0, :3, 3])),
            )
        if name == "Attack":
            for i in range(7):
                w = mats(f"Wisp.{i}")
                assert w[36, 1, 3] < -1.51
                assert np.linalg.norm(w[36, :3, 0]) > 0.999
        if name == "Victory":
            for key in ["Glow", "Flame"]:
                assert np.linalg.norm(mats(key)[-1, :3, 0]) < 0.001
    if actor == "maud_weir":
        if name != "Move":
            assert all(
                distance(f["Foot.-1"], first["Foot.-1"]) < 0.0001 for f in frames
            )
        if name == "Attack":
            assert {"Implement", "Yarn", "Shears", "Skirt.1", "Wake"} <= moving
            foot = np.array([f["Foot.1"] for f in frames]).reshape(-1, 4, 4)
            assert foot[27, 2, 3] > 0.44 and abs(foot[36, 2, 3] - 0.125) < 0.001
            assert foot[36, 1, 3] < -0.729 and abs(foot[36, 0, 3]) < 0.063
            pulse = np.array([f["Wake"] for f in frames]).reshape(-1, 4, 4)
            radius = np.linalg.norm(pulse[:, :3, 0], axis=1)
            assert (
                radius[35] < 0.001
                and radius[36] > 0.46
                and radius[43] > 1.4
                and radius[-1] < 0.001
            )
    if actor == "drownlight_drifter" and name == "Attack":
        lamp = np.array([f["Wick.1"] for f in frames]).reshape(-1, 4, 4)
        wave = np.array([f["Wave.0"] for f in frames]).reshape(-1, 4, 4)
        assert np.linalg.norm(lamp[21, :3, 0]) < 0.015
        assert lamp[44, 2, 3] + 0.14 < lamp[21, 2, 3]
        assert abs(np.linalg.norm(wave[44, :3, 0]) - 1.358) < 0.008
    if actor == "blackwater_slink" and name == "Attack":
        poses = np.stack([np.array(f["Root"]).reshape(4, 4) for f in frames])
        rel = poses @ np.linalg.inv(poses[0])
        angles = np.unwrap(np.arctan2(rel[:, 1, 0], rel[:, 0, 0]))
        print("Spin", angles[[0, 13, 38, 66]])
        assert angles[13] < -0.19 and abs(angles[-1] - 2 * np.pi) < 0.001
        assert (
            min(
                sum(distance(a[n], b[n]) < 0.0001 for n in first if n.endswith(".Foot"))
                for a, b in zip(frames, frames[1:])
            )
            >= 1
        )
        assert fin[15][0] < fin[0][0] - 0.03 and fin[38][0] > 0.125 and fin[38][1] > 1.2
    if actor == "cloister_burrower" and name == "Attack":

        def trace(j):
            return np.array([f[j] for f in frames]).reshape(-1, 4, 4)

        tile = trace("Tile")
        assert distance(frames[17]["Tile"], frames[0]["Tile"]) > 0.6
        assert abs(trace("Root")[38, 1, 3] + 0.618) < 0.001
        chips = trace("Grout.6")
        assert np.linalg.norm(chips[0, :3, 0]) < 0.001 and chips[38, 1, 3] < -1.5
        assert np.linalg.norm(chips[-1, :3, 0]) < 0.001
    if actor == "vault_waxwing" and name == "Attack":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        root = track("Root")
        assert root[:40, 2, 3].max() > 1.63 and root[48, 2, 3] < 0.721
        for side in [-1, 1]:
            foot = track("Foot.%d" % side)
            wing = track("Wing.%d" % side)
            depth = foot[:, 0, 3] * np.sin(1.035) - foot[:, 1, 3] * np.cos(1.035)
            print(side, depth.argmax(), depth.max(), foot[48, 2, 3])
            assert (
                depth.argmax() == 48
                and abs(depth[48] - 1.38551) < 0.001
                and 0.314 < foot[48, 2, 3] < 0.332
            )
            for i in range(5):
                cord = track("Cord.%d.%d" % (side, i))
                carrier = wing if i < 3 else track("Fan.%d" % side)
                hinge = np.linalg.inv(carrier) @ cord
                assert np.abs(hinge[:, :3, 3] - hinge[0, :3, 3]).max() < 1e-4
                assert np.abs(hinge[:, :3, :3] - hinge[0, :3, :3]).max() > 0.12
    if actor == "sel_ard" and name == "Attack":
        for i in range(3):
            rings = np.array([f[f"Chime.{i}"] for f in frames]).reshape(-1, 4, 4)
            assert np.max(abs(rings[34 + 3 * i, :3, 3] - [0, -1.73, 1.1])) < 0.002
            visible = np.linalg.norm(rings[:, :3, 0], axis=1)
            assert visible[34 + 3 * i] > 0.95 and visible[-1] < 0.001
        assert all(f"Fleck.{i}" in moving for i in range(8))
    if actor == "pal_aster":
        if name != "Move":
            assert all(
                distance(f["Foot.-1"], first["Foot.-1"]) < 0.0001 for f in frames
            )
        if name == "Attack":

            def point(bone, xyz):
                mat = np.array([f[bone] for f in frames]).reshape(-1, 4, 4)
                return (mat @ np.linalg.inv(mat[0]) @ [*xyz, 1])[:, :3]

            heel = point("Implement", (-0.608, -0.141, 0.005))
            assert np.abs(heel - heel[0]).max() < 0.005
            contact = point("Hand.1", (0.263, -0.192, 1.137))
            print("Pal contact", contact[32])
            assert (
                abs(contact[32, 0]) < 0.061
                and contact[32, 1] < -1.074
                and 1.15 < contact[32, 2] < 1.38
            )
    if actor == "dara_quin" and name == "Attack":
        for i in range(7):
            marks = np.array([f[f"Mark.{i}"] for f in frames]).reshape(-1, 4, 4)
            visible = np.linalg.norm(marks[:, :3, 0], axis=1)
            assert (
                visible[37 + i % 4] > 1 and visible[0] < 0.001 and visible[-1] < 0.001
            )
            if not i:
                assert np.max(abs(marks[37, :3, 3] - [0, -1.68, 1.13])) < 0.002
        assert all(f"Dust.{i}" in moving for i in range(12))
    if actor == "ysol_knot":
        if name != "Move":
            assert all(distance(f["Foot.1"], first["Foot.1"]) < 0.0001 for f in frames)
        links = np.array(
            [
                [np.array(f[f"Fall.{i}"]).reshape(4, 4)[:3, 3] for i in range(7)]
                for f in frames
            ]
        )
        assert (
            np.max(np.abs(np.linalg.norm(np.diff(links, axis=1), axis=2) - 0.12))
            < 0.0001
        )
        if name == "Attack":
            mat = np.array([f["Fall.6"] for f in frames]).reshape(-1, 4, 4)
            tip = (mat @ np.linalg.inv(mat[0]) @ [-0.383, -0.298, 0.696, 1])[:, :3]
            assert tip[:, 1].argmin() == 36
            assert (
                abs(tip[36, 0]) < 0.025
                and tip[36, 1] < -1.66
                and 1.05 < tip[36, 2] < 1.2
            )
    if actor == "chantry_threadworm" and name == "Attack":

        def thread(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        line = thread("Silk.12")[:, 0, 3] - thread("Silk.0")[:, 0, 3]
        knot = thread("Silk.6")
        print("Silk spans", line[[0, 29, -1]], "Knot", knot[41, :3, 3])
        assert (
            abs(line[29] - 1.548) < 0.002
            and abs(line[0] - (0.732 + 0.023 * np.sin(2))) < 0.002
            and abs(line[0] - line[-1]) < 0.001
        )
        assert knot[41, 1, 3] < -1.857 and abs(knot[41, 0, 3]) < 0.001
        assert knot[41, 2, 3] > knot[29, 2, 3] + 0.05
        assert thread("Head")[41, 1, 3] < -1.48
    if actor == "rem_vell" and name == "Attack":
        case = np.array([f["Implement"] for f in frames]).reshape(-1, 4, 4)
        tip = case[:, :3, 3] + 0.194 * case[:, :3, 1]
        print("Rem star", tip[33])
        assert abs(tip[33, 0]) < 0.07 and tip[33, 1] < -1.19
    if actor == "brami_dove" and name == "Attack":
        shade = np.array([f["Shade.0"] for f in frames]).reshape(-1, 4, 4)
        assert np.max(abs(shade[35, :3, 3] - [0, -1.55, 1.1])) < 0.002
        visible = np.linalg.norm(shade[:, :3, 0], axis=1)
        assert visible[35] > 1 and visible[0] < 0.001 and visible[-1] < 0.001
        assert all(f"Shade.{i}" in moving for i in range(15))
        assert all(f"Offer.{i}" in moving for i in range(5))
    if actor == "whitepan_viper" and name == "Attack":

        def joints(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        head = joints("Head")[:, :3, 3]
        assert head[12, 2] < 0.58 and head[24, 2] > 1.54
        assert head[38, 1] < -1.83 and abs(head[38, 0]) < 0.01
        assert abs(head[:, 1].min() - head[38, 1]) < 0.001
        assert (
            np.max(
                np.abs(joints("Segment.36")[:, :3, 3] - joints("Segment.36")[0, :3, 3])
            )
            < 0.0001
        )
        for i in range(14):
            salt = joints(f"Crust.{i}")
            assert np.linalg.norm(salt[12, :3, 0]) > 1.2
            assert np.linalg.norm(salt[48, :3, 0]) < 0.02
            assert np.max(salt[19:32, 2, 3]) > 1.05
    if actor == "crust_stepper" and name == "Attack":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        foot = track("Fore.-1.Foot")
        assert foot[28, 2, 3] - foot[0, 2, 3] > 0.58
        assert foot[41, 2, 3] > 0.17 and abs(foot[42, 2, 3] - 0.157) < 0.001
        assert np.abs(foot[42:49] - foot[42]).max() < 1e-4
        for fixed in ("Fore.1.Foot", "Hind.-1.Foot", "Hind.1.Foot"):
            planted = track(fixed)
            assert np.abs(planted - planted[0]).max() < 1e-4
        for i in range(6):
            crust = track(f"Crust.{i}")
            visible = np.linalg.norm(crust[:, :3, 0], axis=1) > 1
            assert np.flatnonzero(visible)[0] == 42 + i
            assert np.abs(crust[visible, :3, 3] - crust[47, :3, 3]).max() < 1e-4
    if actor == "ola_kern":
        if name != "Move":
            assert all(
                distance(f["Foot.-1"], first["Foot.-1"]) < 0.0001 for f in frames
            )
        if name == "Attack":
            mat = np.array([f["Foot.1"] for f in frames]).reshape(-1, 4, 4)
            tip = (mat @ np.linalg.inv(mat[0]) @ [0.222, -0.133, 0.001, 1])[:, :3]
            assert tip[:, 1].argmin() == 34
            assert (
                abs(tip[34, 0]) < 0.024
                and tip[34, 1] < -1.201
                and 0.94 < tip[34, 2] < 1.126
            )

    if actor == "rattle_husk" and name == "Attack":
        seeds = np.array([f["Seeds"] for f in frames]).reshape(-1, 4, 4)
        assert seeds[43, 1, 3] < -1.61
        assert np.ptp(seeds[10:25, 2, 3]) > 0.06
        for joint in ("Palm.1", "Palm.-1", "Nip.1", "Nip.-1"):
            assert all(
                distance(f[joint], frames[10][joint]) < 0.0001 for f in frames[10:24]
            )
    if actor == "sunsplit_glider" and name == "Attack":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        head = track("Head")
        forward = head[:, 0, 3] * np.sin(0.742) - head[:, 1, 3] * np.cos(0.742)
        assert forward.argmax() == 39 and forward[39] - forward[0] > 0.96
        for side in [-1, 1]:
            peaks = []
            for i in range(8):
                mica = track(f"Flash.{side}.{i}")
                scales = np.linalg.norm(mica[:, :3, 0], axis=1)
                assert scales.max() > 2.7 and scales[0] < 0.3
                peaks.append(scales.argmax())
            assert peaks == [10 + 2 * i + side for i in range(8)]
        tail = track("Tail.3")
        assert np.ptp(tail[:, 2, 3]) > 0.18
    if actor == "drywell_skink":

        def posed(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        if name == "Attack":
            tips = []
            for s in (-1, 1):
                rib = posed(f"Frill.4.{s}")
                tips.append(rib[:, :3, 3] + 0.62 * rib[:, :3, 1])
                foot = f"Hind.{s}.Foot"
                assert all(distance(f[foot], first[foot]) < 1e-4 for f in frames[:17])
            span = np.linalg.norm(tips[0] - tips[1], axis=1)
            assert np.ptp(span[8:20]) > 0.14
            assert span[26] > 1.33 and span[26] > span[0] + 0.23
            head = posed("Head")[:, :3, 3]
            assert head[35, 1] < -1.60 and abs(head[35, 0]) < 0.002
            assert head[15, 2] - head[35, 2] > 0.26
        if name == "Move":
            arc = np.ptp(posed("Tail.17")[:, :3, 3], axis=0)
            assert arc[0] > 0.09 and arc[1] > 0.35 and arc[2] < 0.001
            for leg in ("Fore", "Hind"):
                for s in (-1, 1):
                    foot = posed(f"{leg}.{s}.Foot")
                    assert np.ptp(foot[:, 2, 3]) > 0.1
    if actor == "esme_clast" and name == "Attack":
        images = np.array(
            [[f[f"Mirage.{i}"] for i in range(2)] for f in frames]
        ).reshape(-1, 2, 4, 4)
        assert np.max(abs(images[39, 0, :3, 3] - [0, -1.71, 1.14])) < 0.002
        normals = [
            images[39 + i, i, :3, :3]
            @ np.array(rig.data.bones[f"Mirage.{i}"].matrix_local)[:3, :3].T
            @ [0, 0, 1]
            for i in range(2)
        ]
        assert np.dot(*normals) < -0.95
        assert all(f"Ray.{i}" in moving for i in range(8))
        from mathutils import Vector, Quaternion

        angle = Quaternion((0, 1, 0), -0.131) @ Quaternion((1, 0, 0), 0.746)

        def leaf(u, v):
            x = -0.007 - 0.174 * u
            return angle @ Vector(
                (
                    x,
                    0.027 - 0.011 * np.sin(u * np.pi) + 0.51 * abs(x),
                    0.254 * (v - 0.5),
                )
            )

        rest = rig.data.bones
        tip = rest["Journal"].head_local + leaf(0.535, 0.712)
        for f in (6, 7, 8, 9, 21, 22):

            def transformed(name, x):
                return (
                    np.array(frames[f][name]).reshape((4, 4))
                    @ np.linalg.inv(np.array(rest[name].matrix_local))
                    @ np.append(np.array(x), 1)
                )

            a = f * 8 * np.pi / 66
            page = rest["Journal"].head_local + leaf(
                0.535 + 0.249 * np.sin(a), 0.599 + 0.081 * np.cos(a)
            )
            error = np.linalg.norm(
                transformed("Pencil", tip) - transformed("Journal", page)
            )
            assert error < 1e-4
    if actor == "rik_vial":
        if name != "Move":
            assert all(
                distance(f["Foot.-1"], first["Foot.-1"]) < 0.0001 for f in frames
            )
            staff = np.array([f["Implement"] for f in frames]).reshape(-1, 4, 4)
            tip = (staff @ np.linalg.inv(staff[0]) @ [-0.425, -0.282, 0.006, 1])[:, :3]
            assert np.abs(tip - tip[0]).max() < 0.0001
        if name == "Attack":
            mat = np.array([f["Dew.5"] for f in frames]).reshape(-1, 4, 4)
            assert mat[:, 1, 3].argmin() == 38
            assert (
                abs(mat[38, 0, 3]) < 0.018
                and mat[38, 1, 3] < -1.53
                and 1.14 < mat[38, 2, 3] < 1.31
            )
    if actor == "nara_shale" and name == "Attack":
        for j in range(4):
            assert f"Chime.{j}" in moving and f"Clapper.{j}" in moving
        board = np.array([f["Implement"] for f in frames]).reshape(-1, 4, 4)
        assert board[32, 1, 3] < board[0, 1, 3] - 0.29
    if actor == "oasis_blister":

        def posed(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        if name == "Attack":
            for s in (-1, 1):
                for leg in ("Fore", "Hind"):
                    foot = f"{leg}.{s}.Foot"
                    assert all(
                        distance(f[foot], first[foot]) < 1e-4 for f in frames[:26]
                    )
                    assert posed(foot)[30, 2, 3] > 0.29
            small, large = [
                np.linalg.norm(posed(f"Cistern.{s}")[:, :3, 1], axis=1) for s in (-1, 1)
            ]
            assert small[21] < 0.34 and large[21] > 1.33
            assert large[30] > 1.43
            pelvis = posed("Root")[:, :3, 3]
            assert pelvis[30, 2] - pelvis[35, 2] > 0.27
            assert pelvis[35, 0] > 0.36 and pelvis[35, 1] < -0.91
        if name == "Victory":
            assert np.ptp(np.linalg.norm(posed("Throat")[:, :3, 1], axis=1)) > 0.22
    if actor == "salt_lather_jackal" and name == "Attack":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        root = track("Root")
        head = track("Head")
        point = np.array([1.266 * np.sin(0.894), -1.266 * np.cos(0.894), 1.063, 1])
        tip = head @ np.linalg.inv(head[0]) @ point
        x = tip[:, 0] * np.cos(0.894) + tip[:, 1] * np.sin(0.894)
        d = tip[:, 0] * np.sin(0.894) - tip[:, 1] * np.cos(0.894)
        print("Cutback", x[17], x[31], d.argmax(), d[44], x[44])
        assert (
            x[17] > 0.28 and x[31] < -0.27 and d.argmax() == 44 and abs(x[44]) < 0.011
        )
        rises = []
        for i in range(5):
            crest = root[0] @ np.linalg.inv(root) @ track("Ridge.%d" % i)
            rises.append(np.flatnonzero(crest[:, 2, 3] - crest[0, 2, 3] > 0.15)[0])
        assert np.all(np.diff(rises) < 0) and max(rises) < 29
        for s in [-1, 1]:
            paw = track(f"Fore.{s}.Foot")
            assert np.abs(paw[43:49] - paw[44]).max() < 1e-4
        jaw = np.linalg.inv(head) @ track("Jaw")
        assert np.linalg.norm(jaw[38] - jaw[44]) > 0.28
    if actor == "pavo_silt":
        for start in (0, 9):
            silk = np.array(
                [[f[f"Twine.{i}"] for i in range(start, start + 9)] for f in frames]
            ).reshape(-1, 9, 4, 4)
            axes = np.array(
                [
                    np.array(rig.data.bones[f"Twine.{i}"].matrix_local)[:3, :3].T
                    @ [0, 0, 0.1]
                    for i in range(start, start + 8)
                ]
            )
            ends = silk[:, :-1, :3, 3] + np.einsum(
                "fijk,ik->fij", silk[:, :-1, :3, :3], axes
            )
            assert np.max(abs(ends - silk[:, 1:, :3, 3])) < 0.0001
        if name == "Attack":
            weight = np.array([f["Plumb"] for f in frames]).reshape(-1, 4, 4)
            assert np.max(abs(weight[35, :3, 3] - [0, -1.53, 1.09])) < 0.002
    if actor == "gnomon_stalker":

        def posed(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        if name == "Attack":
            spine = posed("Gnomon")
            assert spine[21, 0, 1] - spine[0, 0, 1] > 0.33
            for s in (-1, 1):
                foot = f"Hind.{s}.Foot"
                assert all(distance(f[foot], first[foot]) < 1e-4 for f in frames)
                hook = posed(f"Hook.{s}")
                tip = hook[:, :3, 3] + 0.808 * hook[:, :3, 1]
                assert tip[:, 1].argmin() == 38
                assert tip[38, 1] < -2.41 and abs(tip[38, 0]) < 0.114
                wing = posed(f"Wing.{s}")
                assert abs(wing[29, 0, 1] - wing[0, 0, 1]) > 0.31
        if name == "Move":
            for s in (-1, 1):
                for leg in ("Fore", "Hind"):
                    assert np.ptp(posed(f"{leg}.{s}.Foot")[:, 2, 3]) > 0.131
    if actor == "yara_speargrass":
        if name != "Move":
            assert all(distance(f["Foot.1"], first["Foot.1"]) < 0.0001 for f in frames)
        if name == "Attack":
            mat = np.array([f["Seed.0"] for f in frames]).reshape(-1, 4, 4)
            assert mat[:, 1, 3].argmin() == 37
            assert (
                abs(mat[37, 0, 3]) < 0.018
                and mat[37, 1, 3] < -1.52
                and 1.14 < mat[37, 2, 3] < 1.31
            )
    if actor == "dov_hearn" and name == "Attack":
        ray = np.array([f["Ray.0"] for f in frames]).reshape(-1, 4, 4)
        assert np.max(abs(ray[41, :3, 3] - [0, -1.71, 1.17])) < 0.002
        visible = np.linalg.norm(ray[:, :3, 0], axis=1)
        assert visible[41] > 1 and visible[-1] < 0.001
        assert "Noon" in moving and all(f"Ray.{i}" in moving for i in range(12))

    if actor == "tide_tassel":

        def posed(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        for i in range(18):
            chain = np.array(
                [posed(f"Tassel.{i}.{z}")[:, :3, 3] for z in range(7 if i < 8 else 5)]
            )
            length = np.linalg.norm(np.diff(chain, axis=0), axis=2)
            assert np.ptp(length) < 1e-4
        if name == "Attack":
            tips = []
            for i in range(8):
                last_segment = posed(f"Tassel.{i}.6")
                previous = posed(f"Tassel.{i}.5")
                extent = np.linalg.norm(last_segment[0, :3, 3] - previous[0, :3, 3])
                tips.append(last_segment[:, :3, 3] + last_segment[:, :3, 1] * extent)
            span = np.ptp(np.array(tips)[:, :, 0], axis=0)
            assert span[25] < 0.31 and span[40] > 2.27
            tip = posed("Tassel.0.6")
            forward = tip[:, :3, 3] + (1.602 / 7) * tip[:, :3, 1]
            assert forward[:, 1].argmin() == 40 and forward[40, 1] < -2.2
            assert np.ptp(posed("Skirt")[:, :3, 0], axis=0)[0] > 0.31

    if actor == "tomis_reef" and name == "Attack":
        receipt = np.array([f["Slip.0"] for f in frames]).reshape(-1, 4, 4)
        assert np.max(abs(receipt[37, :3, 3] - [0, -1.62, 1.12])) < 0.002
        screen = np.array([f["Screen"] for f in frames]).reshape(-1, 4, 4)
        assert screen[21, 2, 3] - screen[9, 2, 3] > 0.49
        for i in range(6):
            leaf = np.array([f[f"Slip.{i}"] for f in frames]).reshape(-1, 4, 4)
            visible = np.linalg.norm(leaf[:, :3, 0], axis=1)
            assert visible[37] > 0.99 and visible[-1] < 0.001
            assert (
                np.linalg.norm(leaf[29 + i % 3, :3, 3] - screen[29 + i % 3, :3, 3])
                < 0.1
            )

    if actor == "spur_shell_hound" and name == "Attack":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        paw = track("Fore.1.Foot")
        x = paw[:, 0, 3] * np.cos(0.855211333) + paw[:, 1, 3] * np.sin(0.855211333)
        d = paw[:, 0, 3] * np.sin(0.855211333) - paw[:, 1, 3] * np.cos(0.855211333)
        print("Spur rake", x[32], x[43], x[49], d.argmax(), d[43], paw[43, 2, 3])
        assert x[32] < -0.10 and abs(x[43]) < 0.08 and x[49] > 0.55
        assert d.argmax() == 43 and d[43] > 1.6 and paw[43, 2, 3] > 0.54
        brace = track("Fore.-1.Foot")
        assert np.abs(brace[21:47] - brace[21]).max() < 1e-4
        assert np.abs(track("Fore.1.Lower")[32] - track("Fore.1.Lower")[43]).max() > 0.4

    if actor == "sae_dune":
        if name != "Move":
            assert all(distance(f["Foot.1"], first["Foot.1"]) < 0.0001 for f in frames)
        if name == "Attack":
            mat = np.array([f["Shingle.0"] for f in frames]).reshape(-1, 4, 4)
            assert mat[:, 1, 3].argmin() == 40
            assert (
                abs(mat[40, 0, 3]) < 0.018
                and mat[40, 1, 3] < -1.52
                and 0.56 < mat[40, 2, 3] < 0.66
            )
            horn = np.array([f["Implement"] for f in frames]).reshape(-1, 4, 4)
            local = np.linalg.inv(horn[0]) @ np.array([0.418, -0.163, 1.687, 1])
            assert np.linalg.norm((horn[31] @ local)[:3] - mat[31, :3, 3]) < 0.021

    if actor == "shoreline_auger":
        foam = np.array([[f[f"Foam.{i}"] for i in range(24)] for f in frames]).reshape(
            -1, 24, 4, 4
        )
        visible = np.linalg.norm(foam[:, :, :3, 0], axis=2) > 0.01
        if name == "Attack":
            assert visible.any(axis=0).all()
            assert np.array_equal(np.where(visible.any(axis=1))[0], np.arange(4, 34))
            head = np.array([f["Head"] for f in frames]).reshape(-1, 4, 4)
            assert head[36, 1, 3] < head[0, 1, 3] - 0.54
            assert head[36, 2, 3] > head[0, 2, 3] + 0.22
        else:
            assert not visible.any()

    if actor == "kelp_cloak_crane":

        def posed(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        if name == "Attack":
            foot = "Leg.1.Foot"
            assert all(distance(f[foot], first[foot]) < 1e-4 for f in frames)
            assert posed("Leg.-1.Foot")[27, 2, 3] > 0.21
            assert posed("Leg.-1.Foot")[36, 1, 3] < -0.5
            neck = np.array([posed(f"Neck.{i}")[:, :3, 3] for i in range(8)])
            length = np.linalg.norm(np.diff(neck, axis=0), axis=2)
            assert np.ptp(length, axis=1).max() < 1e-4
            bill = posed("Jaw")
            end = bill[:, :3, 3] + 0.562 * bill[:, :3, 1]
            assert end[:, 1].argmin() == 36 and end[36, 1] < -2.12
            assert end[24, 2] > end[36, 2] + 0.62
            assert posed("Kelp.0.1")[24, 2, 3] > posed("Kelp.0.1")[0, 2, 3] + 0.09
        if name == "Move":
            for s in (-1, 1):
                assert np.ptp(posed(f"Leg.{s}.Foot")[:, 2, 3]) > 0.19

    if actor == "paddlejaw_diver" and name == "Attack":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        tail = track("Brush.3")
        h = track("Head")
        b = 0.942477796
        tip = (
            h
            @ np.linalg.inv(h[0])
            @ np.array([np.sin(b) * 1.395, -np.cos(b) * 1.395, 0.498, 1])
        )
        x = tip[:, 0] * np.cos(b) + tip[:, 1] * np.sin(b)
        d = tip[:, 0] * np.sin(b) - tip[:, 1] * np.cos(b)
        print(
            "Paddle",
            x[14],
            x[36],
            d.argmax(),
            x[49],
            d[49],
            tail[25, 2, 3],
            tail[30, 2, 3],
        )
        assert x[14] < -0.35 and x[36] > 0.51 and d.argmax() == 49
        assert abs(x[49]) < 0.04 and 1.81 < d[49] < 1.85
        assert tail[25, 2, 3] > 1.0 and tail[30, 2, 3] < 0.24
        jaw = np.linalg.inv(h) @ track("Jaw")
        assert np.linalg.norm(jaw[45] - jaw[49]) > 0.38
        for s in (-1, 1):
            paw = track(f"Fore.{s}.Foot")
            assert np.abs(paw[47:51] - paw[49]).max() < 1e-4

    if actor == "orrel_lash":
        for s, i in ((-1, 0), (1, 4)):
            knot = np.array([f[f"Net.{i}.0"] for f in frames]).reshape(-1, 4, 4)
            hand = np.array([f[f"Seam.{s}"] for f in frames]).reshape(-1, 4, 4)
            assert np.max(abs(knot[:, :3, 3] - hand[:, :3, 3])) < 0.001
        if name == "Attack":
            center = np.array([f["Net.2.2"] for f in frames]).reshape(-1, 4, 4)
            assert np.max(abs(center[38, :3, 3] - [0, -1.63, 1.08])) < 0.002
            assert all(j in moving for j in ["Creel", "Hoop.0", "Hoop.1"])
    if actor == "faye_lorn":
        if name != "Move":
            assert all(distance(f["Foot.1"], first["Foot.1"]) < 0.0001 for f in frames)
        if name == "Attack":
            mat = np.array([f["Rose.0"] for f in frames]).reshape(-1, 4, 4)
            assert mat[:, 1, 3].argmin() == 38
            assert (
                abs(mat[38, 0, 3]) < 0.018
                and mat[38, 1, 3] < -1.601
                and 1.151 < mat[38, 2, 3] < 1.233
            )

    if actor == "aden_gull" and name == "Attack":
        wax = np.array([f["Wax.0"] for f in frames]).reshape(-1, 4, 4)
        assert np.max(abs(wax[35, :3, 3] - [0, -1.59, 1.16])) < 0.002
        housing = np.array([f["Block"] for f in frames]).reshape(-1, 4, 4)
        drum = np.array([f["Sheave"] for f in frames]).reshape(-1, 4, 4)
        local = np.linalg.inv(housing) @ drum
        assert np.max(abs(local[:, :3, 3])) < 0.001
        assert np.linalg.norm(local[12] - local[27]) > 0.2
        for i in range(11):
            drop = np.array([f[f"Wax.{i}"] for f in frames]).reshape(-1, 4, 4)
            assert np.linalg.norm(drop[35, :3, 0]) > 0.99
            assert (
                np.linalg.norm(drop[27 + i % 4, :3, 3] - housing[27 + i % 4, :3, 3])
                < 0.17
            )

    if actor == "surf_scraper":

        def posed(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        if name == "Attack":
            for s in (-1, 1):
                wing = posed(f"Wing.{s}.4")
                assert wing[15, 2, 3] - wing[23, 2, 3] > 0.32
                sand = posed(f"Spray.{s}.4")
                assert np.linalg.norm(sand[23, :3, 0]) > 0.97
                assert np.linalg.norm(sand[36, :3, 0]) < 0.001
            tip = posed("Wing.1.4")
            assert tip[37, 1, 3] < -1.94 and abs(tip[37, 0, 3]) < 0.48
            assert posed("Root")[:, 1, 3].argmin() == 37
        if name == "Move":
            assert np.ptp(posed("Tail.17")[:, 0, 3]) > 0.42

    if actor == "brineglass_limpet":

        def posed(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        if name == "Attack":
            shell = posed("Shell")
            assert shell[15, 0, 1] > 0.24 and shell[15, 1, 1] > 0.182
            assert shell[26, 0, 1] < -0.032
            assert posed("Foot.9")[24, 2, 3] > 0.18
            assert posed("Foot.0")[24, 2, 3] < 0.056
            assert posed("Root")[:, 1, 3].argmin() == 39
            assert min(posed(f"Feeler.{s}.3")[39, 1, 3] for s in (-1, 1)) < -2.13
        if name == "Move":
            heights = np.array([posed(f"Foot.{j}")[:, 2, 3] for j in range(11)])
            assert np.min(np.ptp(heights, axis=1)) > 0.046
            assert np.max(np.min(heights, axis=0)) < 0.055

    if actor == "shingle_snatcher" and name == "Attack":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        pebble = np.linalg.inv(track("Root")) @ track("Pebble")
        claw = track("Arm.-1.Claw")
        b = 0.401425728
        tip = (
            claw
            @ np.linalg.inv(claw[0])
            @ np.array(
                [
                    np.sin(b) * 1.432 - 0.143 * np.cos(b),
                    -np.cos(b) * 1.432 - 0.143 * np.sin(b),
                    0.178,
                    1,
                ]
            )
        )
        x = tip[:, 0] * np.cos(b) + tip[:, 1] * np.sin(b)
        d = tip[:, 0] * np.sin(b) - tip[:, 1] * np.cos(b)
        pinch = np.linalg.inv(claw) @ track("Arm.-1.Thumb")
        print(
            "Grip",
            pebble[16, 1, 3] - pebble[0, 1, 3],
            d.argmax(),
            x[42],
            d[42],
            tip[42, 2],
            np.linalg.norm(pinch[34] - pinch[42]),
        )
        assert abs(pebble[16, 1, 3] - pebble[0, 1, 3]) > 0.13
        assert np.linalg.norm(pinch[16] - pinch[0]) < 1e-4
        assert np.linalg.norm(pinch[34] - pinch[42]) > 0.819
        assert d.argmax() == 42 and abs(x[42]) < 0.012 and d[42] > 1.75
        for j, s in [(0, -1), (1, 1), (2, -1), (3, 1)]:
            foot = track(f"Leg.{s}.{j}.Foot")
            assert np.max(np.abs(foot - foot[0])) < 1e-4

    if actor == "marnie_bale":
        if name != "Move":
            assert all(distance(f["Foot.1"], first["Foot.1"]) < 0.0001 for f in frames)
        if name == "Attack":
            mat = np.array([f["Float"] for f in frames]).reshape(-1, 4, 4)
            assert mat[:, 1, 3].argmin() == 39
            assert abs(mat[39, 0, 3]) < 0.058 and mat[39, 1, 3] < -1.438
        points = np.array(
            [[f[b] for b in ["Implement", "Line.1", "Line.2", "Float"]] for f in frames]
        ).reshape(-1, 4, 4, 4)
        lengths = np.linalg.norm(np.diff(points[:, :, :3, 3], axis=1), axis=2)
        assert np.ptp(lengths) < 0.0001

    if actor == "rip_current_eel" and name == "Attack":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        skull = track("Head")
        assert skull[40, 1, 3] < -1.55 and abs(skull[40, 0, 3]) < 0.02
        assert skull[21, 0, 3] > 0.21
        jaw = np.linalg.inv(skull) @ track("Jaw")
        assert np.linalg.norm(jaw[33] - jaw[40]) > 0.66
        for side in (-1, 1):
            fin = np.linalg.inv(track("Current.1")) @ track(f"Pectoral.{side}")
            assert np.linalg.norm(fin[21] - fin[40]) > 1.15
    if actor == "rope_rat_kinglet" and name == "Attack":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        tail = track("Hawser.9")[:, :3, 3] - track("Hawser.0")[:, :3, 3]
        head = track("Head")
        tip = head @ np.linalg.inv(head[0]) @ np.array([0, -1.081, 0.957, 1])
        print("Rope", tail[0], tail[24], tip[39], flush=True)
        assert (
            tail[24, 1] > tail[0, 1] + 1
            and abs(tip[39, 0]) < 0.147
            and tip[39, 1] < -1.82
        )
        for side in (1, -1):
            paw = track(f"Fore.{side}.Foot")
            assert np.ptp(paw[:27, 2, 3]) < 0.001 and paw[35, 2, 3] > 0.441

    if actor == "tess_drail":
        if name != "Move":
            assert all(distance(f["Foot.1"], first["Foot.1"]) < 0.0001 for f in frames)
        if name == "Attack":
            mallet = np.array([f["Implement"] for f in frames]).reshape(-1, 4, 4)
            point = np.linalg.inv(mallet[0]) @ np.array([-0.128, -0.274, 0.778, 1])
            tip = (mallet @ point)[:, :3]
            assert tip[:, 1].argmin() == 33
            assert abs(tip[33, 0]) < 0.054 and tip[33, 1] < -1.14

    if actor == "docklamp_mosquito":

        def posed(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        if name == "Attack":
            for j in range(6):
                flare = np.linalg.norm(posed(f"Lantern.{j}")[:, :3, 0], axis=1)
                assert np.nonzero(flare > 1.101)[0][0] == 12 + 2 * j
                assert flare[22] > 1.103 and flare[0] < 1.001
            wick = posed("Wick")
            tip = wick[:, :3, 3] + 0.645 * wick[:, :3, 1]
            assert tip[:, 1].argmin() == 33 and tip[33, 1] < -2.16
            assert np.ptp(posed("Wing.1")[25:42, 2, 1]) > 0.68
        if name == "Move":
            for s in (-1, 1):
                for j in range(3):
                    assert np.ptp(posed(f"Leg.{j}.{s}.Toe")[:, 2, 3]) > 0.15
    if actor == "ludo_quay" and name == "Attack":
        letters = np.array([f["Letter.0"] for f in frames]).reshape(-1, 4, 4)
        assert np.max(abs(letters[37, :3, 3] - [0, -1.62, 1.12])) < 0.002
        ring = np.array([f["Ring"] for f in frames]).reshape(-1, 4, 4)
        for i in range(5):
            key = np.array([f[f"Key.{i}"] for f in frames]).reshape(-1, 4, 4)
            assert (
                np.max(
                    abs(np.linalg.norm(key[:, :3, 3] - ring[:, :3, 3], axis=1) - 0.076)
                )
                < 0.001
            )
        assert all(f"Tag.{i}" in moving for i in range(9))
    if actor == "ballast_brawler" and name == "Attack":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        links = np.array([track("Span.%d" % i)[:, :3, 3] for i in range(20)])
        lengths = np.linalg.norm(np.diff(links, axis=0), axis=2)
        reach = np.linalg.norm(links[0] - links[-1], axis=1)
        point = links[10]
        d = point[:, 0] * np.sin(0.436332313) - point[:, 1] * np.cos(0.436332313)
        print(
            "Stretch",
            np.max(abs(lengths - 0.094)),
            reach[[0, 16, 30, 47]],
            d.argmax(),
            d[47],
            point[47, 2],
        )
        assert np.max(abs(lengths - 0.094)) < 1e-4
        assert reach[16] < 1.11 and np.min(reach[30:49]) > 1.76
        assert d.argmax() == 47 and 1.645 < d[47] < 1.66
        assert 1.07 < point[47, 2] < 1.11
        for s in (-1, 1):
            foot = track(f"Leg.{s}.Foot")
            assert abs(foot[46:49] - foot[47]).max() < 1e-4
        # Keep the hanging links ahead of the leading knee on recovery.
        knee = track("Leg.1.Shin")[:, :, 3]
        ahead = np.array([0.422618262, -0.906307787, 0])
        gap = (links[4:17, 53:63] - knee[53:63, :3]) @ ahead
        print("Leading knee clearance", gap.min())
        assert gap.min() > 0.24

    if actor == "wenna_slip":
        if name != "Move":
            assert all(distance(f["Foot.1"], first["Foot.1"]) < 0.0001 for f in frames)
        if name == "Attack":
            mat = np.array([f["Drape.3"] for f in frames]).reshape(-1, 4, 4)
            assert mat[:, 1, 3].argmin() == 37
            assert abs(mat[37, 0, 3]) < 0.051 and mat[37, 1, 3] < -1.521

    if actor == "faron_lusk" and name == "Attack":
        assert "Jaw" in moving and "Fringe" in moving
        for i in range(3):
            note = np.array([f[f"Note.{i}"] for f in frames]).reshape(-1, 4, 4)
            assert np.max(abs(note[41 + i * 6, :3, 3] - [0, -1.67, 1.21])) < 0.002
            assert np.linalg.norm(note[41 + i * 6, :3, 0]) > 1 - 0.214 * i

    if actor == "coil_sail_adder":

        def posed(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        if name == "Attack":
            for i in range(4):
                sail = posed(f"Sail.{i}.1")[:, :3, 3] - posed(f"Sail.{i}.-1")[:, :3, 3]
                span = np.linalg.norm(sail, axis=1)
                assert span[26] > 0.59 and span[44] < 0.23 and span[0] < 0.01
            head = posed("Head")[:, :3, 3]
            assert head[:, 1].argmin() == 37 and head[37, 1] < -1.89
            assert head[26, 2] > head[37, 2] + 0.92
            chain = np.array(
                [posed(f"Segment.{i}")[:, :3, 3] for i in range(36, 57)] + [head]
            )
            assert (
                np.ptp(np.linalg.norm(np.diff(chain, axis=0), axis=2), axis=1).max()
                < 1e-4
            )
        if name == "Move":
            assert np.ptp(posed("Segment.8")[:, 1, 3]) > 0.16

    if actor == "chainclaw_lobster" and name == "Attack":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        b = 0.506145483
        for s in (-1, 1):
            claw = track(f"Chela.{s}.Loop")
            tip = (
                claw
                @ np.linalg.inv(claw[0])
                @ np.array(
                    [
                        np.sin(b) * 1.427 + s * 0.287 * np.cos(b),
                        -np.cos(b) * 1.427 + s * 0.287 * np.sin(b),
                        0.104,
                        1,
                    ]
                )
            )
            x = tip[:, 0] * np.cos(b) + tip[:, 1] * np.sin(b)
            d = tip[:, 0] * np.sin(b) - tip[:, 1] * np.cos(b)
            pinch = np.linalg.inv(claw) @ track(f"Chela.{s}.Thumb")
            print(
                "Catch",
                x[22],
                x[32],
                d.argmax(),
                d[43],
                x[43],
                tip[43, 2],
                np.linalg.norm(pinch[24] - pinch[43]),
            )
            assert abs(x[22]) < 0.019 and abs(x[32]) < 0.019
            assert d.argmax() == 43 and 1.57 < d[43] < 1.61 and 0.24 < s * x[43] < 0.28
            assert np.linalg.norm(pinch[24] - pinch[43]) > 0.741
            assert (
                abs(track(f"Leg.{s}.0.Tip")[39:47] - track(f"Leg.{s}.0.Tip")[43]).max()
                < 1e-4
            )

    if actor == "bilge_glutton" and name == "Attack":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        early = track("Bubble.0")
        late = track("Bubble.14")
        assert (
            np.linalg.norm(early[15, :3, 0]) > 0.9
            and np.linalg.norm(late[15, :3, 0]) < 0.03
        )
        assert (
            np.linalg.norm(late[29, :3, 0]) > 0.9
            and np.linalg.norm(late[44, :3, 0]) < 0.03
        )
        wake = track("Wake")
        assert np.linalg.norm(wake[42, :3, 0]) < 0.001
        assert np.linalg.norm(wake[57, :3, 0]) > 1.1
        assert abs(wake[55, 2, 3] - 0.013) < 0.001
        assert track("Throat")[44, 1, 3] < -1.3

    if actor == "viko_plank":
        if name != "Move":
            assert all(distance(f["Foot.1"], first["Foot.1"]) < 0.0001 for f in frames)
        if name == "Attack":
            mat = np.array([f["Return"] for f in frames]).reshape(-1, 4, 4)
            tip = mat[:, :3, 3] + 0.421 * mat[:, :3, 1]
            assert tip[:, 1].argmin() == 41
            assert abs(tip[41, 0]) < 0.064 and tip[41, 1] < -1.4

    if actor == "iris_jut":
        folio = np.array([f["Folio"] for f in frames]).reshape(-1, 4, 4)
        for i in range(5):
            sheet = np.array([f[f"Sheet.{i}"] for f in frames]).reshape(-1, 4, 4)
            local = np.linalg.inv(folio) @ sheet
            assert np.max(abs(local[:, :3, 3] - local[0, :3, 3])) < 0.001
        if name == "Attack":
            mark = np.array([f["Mark.0"] for f in frames]).reshape(-1, 4, 4)
            assert np.max(abs(mark[34, :3, 3] - [0, -1.54, 1.08])) < 0.002
            assert np.linalg.norm(mark[34, :3, 0]) > 1

    if actor == "slipway_gull":

        def posed(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            chain = np.array(
                [
                    posed(f"Leg.{s}" + j)[:, :3, 3]
                    for j in ("", ".Shin", ".Tarsus", ".Foot")
                ]
            )
            assert (
                np.ptp(np.linalg.norm(np.diff(chain, axis=0), axis=2), axis=1).max()
                < 1e-4
            )
        if name == "Attack":
            small = posed("Leg.-1.Foot")[:, :3, 3]
            broad = posed("Leg.1.Foot")[:, :3, 3]
            assert np.ptp(small[:21], axis=0).max() < 1e-4
            assert np.ptp(broad[:33, 2]) < 1e-4
            assert (
                broad[21, 0] > broad[6, 0] + 0.13 and broad[21, 1] > broad[6, 1] + 0.15
            )
            assert small[26, 2] > 0.28 and small[31, 1] < -0.60
            head = posed("Head")
            bill = head[:, :3, 3] + 0.396 * head[:, :3, 1]
            assert bill[:, 1].argmin() == 35 and bill[35, 1] < -1.70
            assert bill[24, 2] - bill[35, 2] > 0.6
        if name == "Move":
            for s in (-1, 1):
                assert np.ptp(posed(f"Leg.{s}.Foot")[:, 2, 3]) > 0.172

    if actor == "pulley_widow" and name == "Attack":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        b = 0.645771823
        reel = np.linalg.inv(track("Root")) @ track("Reel")
        knot = track("Cord.12")[:, :, 3]
        x = knot[:, 0] * np.cos(b) + knot[:, 1] * np.sin(b)
        d = knot[:, 0] * np.sin(b) - knot[:, 1] * np.cos(b)
        print(
            "Drop",
            d.argmax(),
            d[46],
            x[46],
            knot[[17, 40, 46], 2],
            np.linalg.norm(reel[0] - reel[17]),
        )
        assert d.argmax() == 46 and abs(x[46]) < 0.002 and 1.62 < d[46] < 1.63
        assert knot[40, 2] > 0.94 and 0.168 < knot[46, 2] < 0.19
        assert np.linalg.norm(reel[0] - reel[17]) > 0.801
        for s in (-1, 1):
            paw = track(f"Leg.{s}.0.Tip")
            assert np.abs(paw[38:51] - paw[46]).max() < 1e-4

    if actor == "hull_rasp" and name == "Attack":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        b = 0.55850536
        for s in (-1, 1):
            hook = track(f"Hook.{s}")
            tip = (
                hook
                @ np.linalg.inv(hook[0])
                @ np.array(
                    [
                        np.sin(b) * 1.204 + s * 0.101 * np.cos(b),
                        -np.cos(b) * 1.204 + s * 0.101 * np.sin(b),
                        0.208,
                        1,
                    ]
                )
            )
            x = tip[:, 0] * np.cos(b) + tip[:, 1] * np.sin(b)
            d = tip[:, 0] * np.sin(b) - tip[:, 1] * np.cos(b)
            print(
                "Rasp",
                s,
                x[30],
                d.argmax(),
                d[38],
                x[38],
                tip[38, 2],
                tip[:20, 2].min(),
            )
            assert d.argmax() == 38 and abs(x[38]) < 0.047 and d[38] > 1.61
            assert abs(x[30] - x[38]) > 0.043
            leg = track(f"Leg.{s}.0.Tip")
            assert np.abs(leg[34:43] - leg[38]).max() < 1e-4

    if actor == "foghorn_wailer" and name == "Attack":
        for i in range(3):
            air = np.array([f[f"Breath.{i}"] for f in frames]).reshape(-1, 4, 4)
            radius = np.linalg.norm(air[:, :3, 0], axis=1)
            assert (
                radius[12 + 5 * i] < 0.001 and radius[48] > 0.99 and radius[62] < 0.001
            )
            c = air[48, :3, 3]
            offset = (
                np.array([0, -2.142, 1.065]) - air[0, :3, 3] + np.array([0, 0, 0.239])
            )
            assert (c + offset)[1] < -2.21

    if actor == "solvi_reel":
        if name != "Move":
            assert all(distance(f["Foot.1"], first["Foot.1"]) < 0.0001 for f in frames)
        # Distance of each wire joint to the local axle. Check the drum
        # clearance throughout the step, including the returning frames.
        drum = np.array([f["Spool"] for f in frames]).reshape(-1, 4, 4)
        wire = np.array([[f[f"Wire.{i}"] for i in range(12)] for f in frames]).reshape(
            -1, 12, 4, 4
        )
        local = np.linalg.inv(drum)[:, None] @ wire
        assert np.linalg.norm(local[:, :, [0, 2], 3], axis=2).min() > 0.282
        if name == "Attack":
            mount = np.array([f["Implement"] for f in frames]).reshape(-1, 4, 4)
            rotation = np.linalg.inv(mount) @ drum
            assert abs(rotation[0] - rotation[38]).max() > 0.36
            eye = np.array([f["Eye"] for f in frames]).reshape(-1, 4, 4)
            tip = eye[:, :3, 3] + 0.11 * eye[:, :3, 1]
            assert tip[:, 1].argmin() == 38
            assert abs(tip[38, 0]) < 0.061 and tip[38, 1] < -1.44

    if actor == "damar_root" and name == "Attack":
        hit = np.array(frames[37]["Tile.0"]).reshape(4, 4)
        assert np.max(abs(hit[:3, 3] - [0, -1.63, 1.08])) < 0.002
        assert "Train" in moving and all(f"Tile.{i}" in moving for i in range(7))

    if actor == "copper_pipe_crawler" and name == "Attack":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        b = -0.48869219
        for s in (-1, 1):
            hook = track(f"Fang.{s}")
            tip = (
                hook
                @ np.linalg.inv(hook[0])
                @ np.array(
                    [
                        np.sin(b) * 1.733 + s * 0.035 * np.cos(b),
                        -np.cos(b) * 1.733 + s * 0.035 * np.sin(b),
                        0.095,
                        1,
                    ]
                )
            )
            x = tip[:, 0] * np.cos(b) + tip[:, 1] * np.sin(b)
            d = tip[:, 0] * np.sin(b) - tip[:, 1] * np.cos(b)
            print(
                "Fang",
                s,
                tip[34, 2],
                d.argmax(),
                d[42],
                x[42],
                tip[42, 2],
                tip[:, 2].min(),
            )
            assert d.argmax() == 42 and abs(x[42]) < 0.05 and d[42] > 1.95
            assert tip[34, 2] - tip[42, 2] > 0.71
            foot = track(f"Pipe.{s}.10.Needle")
            mesh = bodies[0][0]
            group = mesh.vertex_groups[f"Pipe.{s}.10.Needle"].index
            point = min(
                (
                    v.co
                    for v in mesh.data.vertices
                    if any(g.group == group for g in v.groups)
                ),
                key=lambda v: v.z,
            )
            toe = foot @ np.linalg.inv(foot[0]) @ np.array([*point, 1])
            assert np.abs(toe[33:50] - toe[42]).max() < 1e-4

    if actor == "mortar_slug":

        def xyz(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)[:, :3, 3]

        if name == "Attack":
            gap = xyz("Root")[:, 1] - xyz("Wetline")[:, 1]
            assert gap[17] > gap[0] + 0.55 and gap[31] < gap[0]
            front = xyz("Head")
            assert front[:, 1].argmin() == 40 and front[40, 1] < -1.90
            assert front[18, 1] > -0.68
            arch = xyz("Vault")
            assert arch[40, 2] < arch[50, 2] - 0.041
        if name == "Move":
            for s in (-1, 1):
                foot = xyz(f"Palm.{s}")
                assert np.ptp(foot[:, 2]) > 0.08 and np.ptp(foot[:, 1]) > 0.115
            assert np.ptp(xyz("Fold.2")[:, 1] - xyz("Fold.6")[:, 1]) > 0.213

    if actor == "grate_shadow" and name == "Attack":

        def trace(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)[:, :3, 3]

        assert trace("Shade")[18, 1] < -1.10
        assert trace("Head")[36, 1] < -1.34
        assert "Fan.1" in moving
        for side in (-1, 1):
            paw = trace(f"Fore.{side}.Foot")
            assert np.max(abs(paw[:28] - paw[0])) < 0.001
            assert np.min(paw[28:41, 2]) > 0.12
            assert paw[36, 1] < -1.45

    if actor == "pia_loam":
        if name != "Move":
            assert all(distance(f["Foot.1"], first["Foot.1"]) < 0.0001 for f in frames)
        pot = np.array([f["Implement"] for f in frames]).reshape(-1, 4, 4)
        support = np.array([f["Support"] for f in frames]).reshape(-1, 4, 4)
        relative = np.linalg.inv(pot) @ support
        assert abs(relative - relative[0]).max() < 0.001
        if name == "Attack":
            vapor = np.array([f["Steam.0"] for f in frames]).reshape(-1, 4, 4)
            assert vapor[:, 1, 3].argmin() == 39
            assert abs(vapor[39, 0, 3]) < 0.061 and vapor[39, 1, 3] < -1.47

    if actor == "juna_hem" and name == "Attack":
        hit = np.array(frames[39]["Flood.0"]).reshape(4, 4)
        assert np.max(abs(hit[:3, 3] - [0, -1.67, 1.12])) < 0.002
        assert "Pail" in moving and all(f"Flood.{i}" in moving for i in range(3))
        front = np.array([frames[39][f"Flood.{i}"] for i in range(3)]).reshape(3, 4, 4)
        assert np.all(np.linalg.norm(front[:, :3, 0], axis=1) > 1)
        assert np.max(np.abs(np.diff(front[:, 2, 3]) + 0.238)) < 0.002

    if actor == "sump_jaw" and name == "Attack":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        b = 0.872664626
        snout = track("Head")
        tip = (
            snout
            @ np.linalg.inv(snout[0])
            @ np.array([np.sin(b) * 2.093, -np.cos(b) * 2.093, 0.59, 1])
        )
        x = tip[:, 0] * np.cos(b) + tip[:, 1] * np.sin(b)
        d = tip[:, 0] * np.sin(b) - tip[:, 1] * np.cos(b)
        print("Snout", x[33], x[52], d.argmax(), d[44], x[44], tip[44, 2], tip[19, 2])
        foot = track("Leg.-1.0.Foot")
        assert np.abs(foot - foot[0]).max() < 1e-4
        assert d.argmax() == 44 and abs(x[44]) < 0.02 and d[44] > 2.39
        assert x[33] > 1.2 and x[52] < -1.1
        mesh = bodies[0][0]
        g = mesh.vertex_groups["Jaw"].index
        row = np.array(
            [
                [*v.co, 1]
                for v in mesh.data.vertices
                if any(w.group == g for w in v.groups)
            ]
        )
        j = track("Jaw")
        low = ((j[18:25] @ np.linalg.inv(j[0]))[:, 2, :] @ row.T).min(axis=1)
        print("Floor pin", low)
        assert np.max(np.abs(low - 0.002)) < 0.0001

    if actor == "mildew_lantern":

        def posed(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        for i in range(20):
            chain = np.array(
                [posed(f"Hypha.{i}.{z}")[:, :3, 3] for z in range(7 if i < 5 else 5)]
            )
            assert np.ptp(np.linalg.norm(np.diff(chain, axis=0), axis=2)) < 1e-4
        if name == "Attack":
            glow = np.linalg.norm(posed("Phosphor")[:, :3, 0], axis=1)
            assert np.array_equal(
                np.nonzero(
                    (glow[1:-1] > 1.4)
                    & (glow[1:-1] > glow[:-2])
                    & (glow[1:-1] > glow[2:])
                )[0]
                + 1,
                [11, 28],
            )
            tip = posed("Hypha.0.6")
            end = tip[:, :3, 3] + (1.628 / 7) * tip[:, :3, 1]
            assert end[:, 1].argmin() == 44 and end[44, 1] < -2.15
            assert end[35, 2] > end[11, 2] + 0.61 and end[35, 2] > end[44, 2] + 0.61

    if actor == "threadbare_mouser" and name == "Attack":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        gaze = track("Brow.1")
        tail = track("Brush.7")
        assert gaze[22, 2, 3] < gaze[0, 2, 3] - 0.23
        assert np.ptp(tail[18:31, 0, 3]) > 0.15
        assert track("Fore.1.Foot")[39, 1, 3] < -1.89
        assert track("Head")[39, 2, 3] > 1.09

    if actor == "lissi_dell" and name == "Attack":
        hit = np.array(frames[34]["Step.0"]).reshape(4, 4)
        assert np.max(abs(hit[:3, 3] - [0, -1.54, 1.11])) < 0.002
        assert "Lamp" in moving and all(f"Step.{i}" in moving for i in range(6))
        steps = np.array([frames[34][f"Step.{i}"] for i in range(6)]).reshape(6, 4, 4)
        assert np.all(np.linalg.norm(steps[:, :3, 0], axis=1) > 1)
        assert np.max(np.abs(np.diff(steps[:, 2, 3]) + 0.139)) < 0.002

    if actor == "slate_vein_skitter":

        def posed(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        if name == "Attack":
            light = np.linalg.norm(
                posed("Gular")[:, :3, 3] - posed("Dewlap")[:, :3, 3], axis=1
            )
            assert light[0] < 1e-4 and light[17] > 0.027 and light[31] < 1e-4
            head = posed("Head")
            assert head[0, 2, 3] - head[17, 2, 3] > 0.45
            assert head[33, 1, 3] < -1.53 and head[:, 1, 3].argmin() == 33
            for end in ("Fore", "Hind"):
                for side in (-1, 1):
                    foot = posed(f"{end}.{side}.Foot")
                    assert np.ptp(foot[:20, :3, 3], axis=0).max() < 1e-4
                    assert foot[0, 1, 3] - foot[33, 1, 3] > 0.75
        chain = np.array(
            [posed("Tail" if j == 0 else f"Tail.{j}")[:, :3, 3] for j in range(18)]
        )
        assert (
            np.ptp(np.linalg.norm(np.diff(chain, axis=0), axis=2), axis=1).max() < 1e-4
        )

    if actor == "understep_flitter" and name == "Attack":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        b = 0.645771823
        snout = track("Head")
        tip = (
            snout
            @ np.linalg.inv(snout[0])
            @ np.array([np.sin(b) * 0.692, -np.cos(b) * 0.692, 1.611, 1])
        )
        x = tip[:, 0] * np.cos(b) + tip[:, 1] * np.sin(b)
        d = tip[:, 0] * np.sin(b) - tip[:, 1] * np.cos(b)
        thumb = track("Thumb.1")
        finger = (
            thumb
            @ np.linalg.inv(thumb[0])
            @ np.array(
                [
                    np.sin(b) * 0.104 + np.cos(b) * 0.849,
                    -np.cos(b) * 0.104 + np.sin(b) * 0.849,
                    1.882,
                    1,
                ]
            )
        )
        print(
            "Nose",
            d.argmax(),
            d[36],
            x[36],
            tip[36, 2],
            "Finger",
            finger[:, 2].argmax(),
            finger[:, 2].max(),
        )
        foot = track("Leg.-1.Foot")
        assert np.abs(foot - foot[0]).max() < 1e-4
        assert (
            d.argmax() == 36
            and d[36] > 1.51
            and abs(x[36]) < 0.02
            and tip[36, 2] < 0.85
        )
        assert finger[:, 2].argmax() == 12 and finger[12, 2] > 2.4

    if actor == "floodchain_haunt":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        links = np.array([track(f"Link.{i}")[:, :3, 3] for i in range(21)])
        pitch = np.linalg.norm(np.diff(links, axis=0), axis=2)
        assert np.max(abs(pitch - 0.088)) < 1e-4
        wrist = track("Arm.-1.Hand")[:, :3, 3]
        assert np.max(abs(wrist - links[8])) < 1e-4
        eddy = track("Eddy")
        assert np.max(abs(eddy - eddy[0])) < 1e-4
        if name == "Attack":
            b = 0.471238898
            pt = links[-1]
            x = pt[:, 0] * np.cos(b) + pt[:, 1] * np.sin(b)
            d = pt[:, 0] * np.sin(b) - pt[:, 1] * np.cos(b)
            reach = np.linalg.norm(links[-1] - links[0], axis=1)
            print("Pull", reach[[0, 29, 47]], d.argmax(), d[47], x[47], pt[47, 2])
            assert reach[29] < 0.67 and abs(reach[47] - 1.76) < 1e-4
            assert d.argmax() == 47 and d[47] > 2.24 and abs(x[47]) < 0.015

    if actor == "brick_dust_borer" and name == "Attack":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        drill = track("Spiral")
        tip = drill[:, :3, 3] + drill[:, :3, 1] * 1.002
        assert np.max(abs(tip[45] - [0, -1.77526, 1.40053])) < 0.003
        rim = np.linalg.norm(track("Rim")[:, :3, 0], axis=1)
        assert max(rim[25], rim[55]) < 0.001 and min(rim[31:49]) > 0.99
        for i in range(16):
            grain = track(f"Fall.{i}")
            start = 6 + i * 7 % 16
            assert grain[start + 4, 2, 3] - grain[start + 23, 2, 3] > 0.97
            assert np.linalg.norm(grain[start + 29, :3, 0]) < 0.001
    if actor == "fira_clove":
        if name != "Move":
            assert all(distance(f["Foot.1"], first["Foot.1"]) < 0.0001 for f in frames)
        paws = np.array([f["Paw.Front.1"] for f in frames]).reshape(-1, 4, 4)
        if name == "Attack":
            assert paws[:, 1, 3].argmin() == 41
            assert abs(paws[41, 0, 3]) < 0.063 and paws[41, 1, 3] < -1.46
            assert 0.64 < paws[41, 2, 3] < 0.78

    if actor == "asha_burr" and name == "Attack":
        hit = np.array(frames[31]["Ferrule.0"]).reshape(4, 4)
        assert np.max(abs(hit[:3, 3] - [0, -1.68, 1.04])) < 0.002
        assert "Braid" in moving and all(f"Ferrule.{i}" in moving for i in range(1))

    if actor == "wheelcap_weevil" and name == "Attack":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        b = -0.83775804
        beak = track("Rostrum")
        tip = (
            beak
            @ np.linalg.inv(beak[0])
            @ np.array([np.sin(b) * 1.169, -np.cos(b) * 1.169, 0.056, 1])
        )
        d = tip[:, 0] * np.sin(b) - tip[:, 1] * np.cos(b)
        hub = track("Wheel")
        roll = track("Root")
        print(
            "Tip", d.argmax(), d[44], tip[44, 2], "Hub", hub[32, 2, 3], roll[32, 2, 3]
        )
        assert d.argmax() == 44 and d[44] > 2.27 and 0.138 < tip[44, 2] < 0.216
        assert hub[32, 2, 3] + 0.47 < roll[32, 2, 3]
        world = hub[:21, :3, :3] @ np.linalg.inv(hub[0, :3, :3])
        assert np.min(np.trace(world, axis1=1, axis2=2)) < -0.88

    if actor == "axle_crook":

        def limb(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)[:, :3, 3]

        for end in ("Fore", "Hind"):
            for side in (-1, 1):
                chain = np.array(
                    [
                        limb(f"{end}.{side}" + part)
                        for part in ("", ".Lower", ".Hock", ".Foot")
                    ]
                )
                assert (
                    np.ptp(np.linalg.norm(np.diff(chain, axis=0), axis=2), axis=1).max()
                    < 1e-4
                )
        if name == "Attack":
            pivot = limb("Hind.1.Foot")
            assert np.ptp(pivot, axis=0).max() < 1e-4
            reach = limb("Fore.1.Foot")
            assert reach[22, 0] > 0.56 and abs(reach[36, 0]) < 0.05
            assert reach[36, 1] < -1.92 and reach[36, 2] > 0.59
            assert limb("Hind.1")[22, 2] + 0.17 < limb("Hind.-1")[22, 2]

    if actor == "rut_antler" and name == "Attack":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        tine = track("Tine") @ np.linalg.inv(
            np.array(rig.data.bones["Tine"].matrix_local)
        )
        tip = tine @ np.array([0.801, -0.907, 2.31, 1])
        assert tip[:, 1].argmin() == 39 and abs(tip[39, 0]) < 0.012
        assert tip[39, 1] < -2.18 and 1.26 < tip[39, 2] < 1.3
        assert tip[24, 0] > 0.94 and tip[43, 0] < -0.09
        for side in (-1, 1):
            for leg in ("Fore", "Hind"):
                foot = track(f"{leg}.{side}.Foot")
                assert np.ptp(foot[38:49, :3, 3], axis=0).max() < 0.001
    if actor == "rolm_thaw":
        if name != "Move":
            assert all(distance(f["Foot.1"], first["Foot.1"]) < 0.0001 for f in frames)
        if name == "Attack":
            ice = np.array([f["Block.1"] for f in frames]).reshape(-1, 4, 4)
            tip = ice[:, :3, 3] + 0.165 * ice[:, :3, 1]
            assert tip[:, 1].argmin() == 44
            assert abs(tip[44, 0]) < 0.07 and tip[44, 1] < -1.32

    if actor == "neve_wren":
        if name != "Move":
            assert all(distance(f["Foot.1"], first["Foot.1"]) < 0.0001 for f in frames)
        if name == "Attack":
            ribbon = np.array([f["Ribbon.1.4"] for f in frames]).reshape(-1, 4, 4)
            tip = ribbon[:, :3, 3] + 0.2256 * ribbon[:, :3, 1]
            assert tip[:, 1].argmin() == 34
            assert abs(tip[34, 0]) < 0.07 and tip[34, 1] < -1.69

    if actor == "dilan_mire" and name == "Attack":
        hit = np.array(frames[41]["Note.0"]).reshape(4, 4)
        assert np.max(abs(hit[:3, 3] - [0, -1.71, 1.14])) < 0.002
        assert "Clapper" in moving and all(f"Note.{i}" in moving for i in range(4))
        for side in (-1, 1):
            line = np.array([f[f"Twin.{side}"] for f in frames]).reshape(-1, 4, 4)
            bell = np.array([f[f"Ringer.{side}"] for f in frames]).reshape(-1, 4, 4)
            assert (
                np.ptp(np.linalg.norm(line[:, :3, 3] - bell[:, :3, 3], axis=1)) < 0.001
            )
            swing = (np.linalg.inv(line) @ bell)[:, :3, :3]
            assert np.max(np.abs(swing - swing[0])) > 0.5

    if actor == "milepost_mimic" and name == "Attack":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        b = 0.55850536
        hand = track("Arm.-1.Digits")[:, :3, 3]
        x = hand[:, 0] * np.cos(b) + hand[:, 1] * np.sin(b)
        d = hand[:, 0] * np.sin(b) - hand[:, 1] * np.cos(b)
        print("Slam", d.argmax(), x[47], d[47], hand[47, 2], hand[32, 2])
        chalk = track("Chalk.0")
        print("Chalk", chalk[[0, 10, 24, 31], 2, 3])
        assert d.argmax() == 47 and abs(x[47]) < 0.025 and d[47] > 2.12
        assert hand[32, 2] > 1.446 and hand[47, 2] < 0.19
        assert chalk[10, 2, 3] - chalk[24, 2, 3] > 2
        foot = track("Leg.1.Heel")
        assert np.max(abs(foot - foot[0])) < 1e-4
        mesh = bodies[0][0]
        low = 10
        for n in ("Arm.-1.Palm", "Arm.-1.Digits"):
            g = mesh.vertex_groups[n].index
            verts = np.array(
                [
                    [*v.co, 1]
                    for v in mesh.data.vertices
                    if any(w.group == g for w in v.groups)
                ]
            )
            arm = track(n)
            row = (arm[47] @ np.linalg.inv(arm[0]))[2, :]
            low = min(low, (verts @ row).min())
        assert abs(low - 0.002) < 1e-4

    if actor == "thistle_charger" and name == "Attack":

        def ram(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        burr = ram("Burr.0.1")[4:21, :3, :3]
        assert np.linalg.norm(np.diff(burr, axis=0), axis=(1, 2)).sum() > 8
        head = ram("Head")[:, :3, 3]
        assert head[0, 2] - head[22, 2] > 0.43 and head[34, 1] < -1.93
        assert head[:, 1].argmin() == 34 and head[44, 2] - head[34, 2] > 0.78
        for end in ("Fore", "Hind"):
            for side in (-1, 1):
                hoof = ram(f"{end}.{side}.Foot")[:, :3, 3]
                assert np.ptp(hoof[:17], axis=0).max() < 1e-4
                assert np.ptp(hoof[34:42], axis=0).max() < 1e-4
                assert hoof[0, 1] - hoof[34, 1] > 0.799

    if actor == "road_ribbon_serpent":

        def trace(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)[:, :3, 3]

        chain = np.array([trace(f"Warp.{i}") for i in range(15, 25)] + [trace("Head")])
        span = np.linalg.norm(np.diff(chain, axis=0), axis=2)
        assert np.max(np.ptp(span, axis=1)) < 0.0001
        if name == "Attack":
            tip = chain[-1]
            assert tip[:, 1].argmin() == 39 and abs(tip[39, 0]) < 0.001
            assert tip[39, 1] < -1.72 and 1.02 < tip[39, 2] < 1.04
            assert tip[20, 1] > -0.20 and tip[20, 2] < 1.26

    if actor == "romi_hay" and name == "Attack":
        hit = np.array(frames[37]["Dye.0"]).reshape(4, 4)
        assert np.max(abs(hit[:3, 3] - [0, -1.64, 1.02])) < 0.002
        assert "Bucket" in moving and all(f"Dye.{i}" in moving for i in range(9))
        for mount, name2, angle in (
            ("Rack", "Frame", 0.24),
            ("Rack", "Sheets", 0.17),
            ("Bail", "Bucket", 0.84),
        ):
            parent = np.array([f[mount] for f in frames]).reshape(-1, 4, 4)
            swung = np.array([f[name2] for f in frames]).reshape(-1, 4, 4)
            local = np.linalg.inv(parent) @ swung
            assert np.max(np.abs(local[:, :3, 3])) < 0.002
            assert np.max(np.abs(local[:, :3, :3] - local[0, :3, :3])) > angle

    if actor == "cartshade_harrier":

        def bird(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)[:, :3, 3]

        for side in (-1, 1):
            chain = np.array(
                [
                    bird(f"Leg.{side}" + part)
                    for part in ("", ".Shin", ".Tarsus", ".Foot")
                ]
            )
            assert (
                np.ptp(np.linalg.norm(np.diff(chain, axis=0), axis=2), axis=1).max()
                < 1e-4
            )
        if name == "Attack":
            head = bird("Head")
            assert head[:, 1].argmin() == 37 and head[37, 1] < -1.67
            assert abs(head[37, 0]) < 0.01 and head[22, 1] - head[37, 1] > 1.21
            assert np.ptp(bird("Leg.1.Foot")[:24], axis=0).max() < 1e-4
            assert np.ptp(bird("Leg.-1.Foot")[23:37], axis=0).max() < 1e-4
            assert np.ptp(bird("Leg.1.Foot")[33:55], axis=0).max() < 1e-4
            for side in (-1, 1):
                hem = bird(f"Hem.3.{side}")
                assert hem[22, 1] - hem[37, 1] > 0.69 and hem[37, 2] - hem[22, 2] > 0.31

    if actor == "saddleburr_clinger" and name == "Attack":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        b = -0.383972435
        for s in (-1, 1):
            hook = track(f"Hook.{s}")
            tip = (
                hook
                @ np.linalg.inv(hook[0])
                @ np.array(
                    [
                        np.sin(b) * 0.789 + s * 0.02 * np.cos(b),
                        -np.cos(b) * 0.789 + s * 0.02 * np.sin(b),
                        0.278,
                        1,
                    ]
                )
            )
            x = tip[:, 0] * np.cos(b) + tip[:, 1] * np.sin(b)
            d = tip[:, 0] * np.sin(b) - tip[:, 1] * np.cos(b)
            print("Hook", d.argmax(), d[34], x[34], tip[34, 2])
            assert d.argmax() == 34 and d[34] > 1.57 and abs(x[34]) < 0.021
            forefoot = track(f"Hock.{s}.0.Grip")
            assert np.max(abs(forefoot[32:39] - forefoot[34])) < 1e-4
        burr = track("Burr")
        lateral = burr[:, 0, 3] * np.cos(b) + burr[:, 1, 3] * np.sin(b)
        assert np.ptp(lateral[:23]) > 0.32

    if actor == "wayside_shoveller" and name == "Attack":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        b = 0.71558499
        front = track("Leg.-1.0.Claw")
        p = (
            front
            @ np.linalg.inv(front[0])
            @ np.array(
                [
                    1.214 * np.sin(b) - 0.576 * np.cos(b),
                    -1.214 * np.cos(b) - 0.576 * np.sin(b),
                    0,
                    1,
                ]
            )
        )
        d = p[:, 0] * np.sin(b) - p[:, 1] * np.cos(b)
        x = p[:, 0] * np.cos(b) + p[:, 1] * np.sin(b)
        print("Strike", d.argmax(), d[41], x[41], p[41, 2], p[16:30, 2])
        brace = track("Leg.1.0.Paw")
        assert np.max(abs(brace - brace[0])) < 1e-4
        print("Gravel", track("Gravel.1")[[26, 35, 41, 44, 48], 2, 3])
        assert d.argmax() == 41 and abs(x[41]) < 0.013 and d[41] > 1.93
        assert np.max(abs(p[16:29, 2])) < 1e-4 and 0.42 < p[41, 2] < 0.46
        rock = track("Gravel.1")
        assert (
            rock[41, 2, 3] - rock[35, 2, 3] > 0.37
            and rock[48, 2, 3] < rock[41, 2, 3] - 0.21
        )

    if actor == "gravel_fan_moth" and name == "Attack":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        skull = track("Head")
        tip = skull[:, :3, 3] + 0.145 * skull[:, :3, 1]
        assert (
            tip[:, 1].argmin() == 41 and tip[41, 1] < -1.95 and 1.23 < tip[41, 2] < 1.25
        )
        for side in (-1, 1):
            comb = np.linalg.inv(skull) @ track(f"Antenna.{side}")
            assert np.linalg.norm(comb[17] - comb[0]) > 0.9
            assert np.ptp(track(f"Fan.{side}.0")[28:50, 2, 1]) > 0.21
    if actor == "borin_dace":
        if name != "Move":
            assert all(distance(f["Foot.1"], first["Foot.1"]) < 0.0001 for f in frames)
        if name == "Attack":
            wheel = np.array([f["Wheel"] for f in frames]).reshape(-1, 4, 4)
            tip = wheel[:, :3, 3]
            assert tip[:, 1].argmin() == 38
            assert abs(tip[38, 0]) < 0.06 and tip[38, 1] < -1.5
            assert 0.29 < tip[38, 2] < 0.34

    if actor == "mera_glade":
        if name != "Move":
            assert all(distance(f["Foot.1"], first["Foot.1"]) < 0.0001 for f in frames)
        if name == "Attack":
            wave = np.array([f["Cascade"] for f in frames]).reshape(-1, 4, 4)
            tip = wave[:, :3, 3]
            assert tip[:, 1].argmin() == 42
            assert abs(tip[42, 0]) < 0.06 and tip[42, 1] < -1.61
            assert 0.94 < tip[42, 2] < 1.08

    if actor == "mirror_beetle":

        def beetle(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        for i in range(3):
            for side in (-1, 1):
                limb = np.array(
                    [
                        beetle(f"Leg.{i}.{side}" + part)[:, :3, 3]
                        for part in ("", ".Tibia", ".Foot")
                    ]
                )
                assert (
                    np.ptp(np.linalg.norm(np.diff(limb, axis=0), axis=2), axis=1).max()
                    < 1e-4
                )
                if name == "Attack":
                    assert np.ptp(limb[-1, :18], axis=0).max() < 1e-4
                    assert np.ptp(limb[-1, 35:40], axis=0).max() < 1e-4
                    assert limb[-1, 0, 1] - limb[-1, 35, 1] > 0.74
        if name == "Attack":
            ahead = beetle("Reflection")
            head = beetle("Head")[:, :3, 3]
            assert np.ptp(head[:17], axis=0).max() < 1e-4
            assert ahead[0, 1, 3] - ahead[16, 1, 3] > 0.12
            assert np.linalg.norm(ahead[18, :3, 0]) > 1.19
            assert head[:, 1].argmin() == 35 and head[35, 1] < -1.51

    if actor == "lacquer_centipede":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        feet = np.stack(
            [track(f"Step.{i:02}.{s}.Foot") for i in range(16) for s in (-1, 1)]
        )
        heels = feet[:, :, 2, 3] - 0.071
        assert heels.min() > -0.001 and (abs(heels) < 0.001).sum(axis=0).min() >= 12
        if name == "Move":
            assert np.all(heels.max(axis=1) > 0.054)
            assert len(set(heels.argmax(axis=1))) >= 8
        if name == "Attack":
            assert np.abs(feet[12:] - feet[12:, 0:1]).max() < 0.0001
            assert track("Head")[31, 2, 3] > 0.95
            jaw = track("Jaw.L")
            b = np.radians(-38)
            tip = (
                jaw
                @ np.linalg.inv(jaw[0])
                @ np.array(
                    [
                        2.128 * np.sin(b) - 0.015 * np.cos(b),
                        -2.128 * np.cos(b) - 0.015 * np.sin(b),
                        0.183,
                        1,
                    ]
                )
            )
            depth = tip[:, 0] * np.sin(b) - tip[:, 1] * np.cos(b)
            assert depth.argmax() == 43 and depth[43] > 2.35
            assert abs(tip[43, 0] * np.cos(b) + tip[43, 1] * np.sin(b)) < 0.02

    if actor == "maud_trefoil":

        def maud(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        def mark(label):
            return maud(label)[:, :3, 3]

        pan = mark("Pan")
        chain = maud("Chain")
        assert (
            np.max(np.abs(np.linalg.norm(pan - chain[:, :3, 3], axis=1) - 0.278)) < 1e-5
        )
        # Hinge passes through both anchor points on the pan.
        pivot = np.linalg.inv(chain) @ maud("Pan")
        assert np.ptp(pivot[:, :3, 3], axis=0).max() < 1e-5
        for side in ["-1", "1"]:
            for segments in [
                ("Thigh.", "Shin.", "Foot."),
                ("Arm.", "Forearm.", "Hand."),
            ]:
                links = np.array([mark(label + side) for label in segments])
                assert (
                    np.ptp(np.linalg.norm(np.diff(links, axis=0), axis=2), axis=1).max()
                    < 1e-4
                )
        if name == "Attack":
            assert (
                pan[:, 1].argmin() == 38
                and pan[38, 1] < -1.50
                and abs(pan[38, 0]) < 0.08
            )
            assert pan[22, 1] > 0.12 and pan[22, 2] - pan[0, 2] > 0.39
            assert np.ptp(maud("Foot.-1")[:26], axis=0).max() < 1e-4
            assert np.ptp(maud("Foot.1")[26:52], axis=0).max() < 1e-4
            assert np.ptp(maud("Foot.-1")[35:64], axis=0).max() < 1e-4
            assert np.ptp(maud("Foot.1")[64:], axis=0).max() < 1e-4
        if name == "Victory":
            assert mark("Writs")[:, 2].max() > 1.56

    if actor == "hearthworm":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        if name == "Attack":
            plate = []
            for i in reversed(range(5)):
                heat = np.linalg.norm(track(f"Heat.{i}")[:, :3, 0], axis=1)
                plate.append(np.flatnonzero(heat > 1.028)[0])
                assert np.min(heat[32:56]) > 1.035
            assert 5 <= plate[0] and min(np.diff(plate)) >= 5 and plate[-1] <= 32
            root = track("Root")
            delta = root @ np.linalg.inv(root[0])
            roll = np.arccos(
                np.clip((np.trace(delta[:, :3, :3], axis1=1, axis2=2) - 1) * 0.5, -1, 1)
            )
            assert roll.argmax() == 54 and roll[54] > 1.18 and roll[32] < 0.13
            assert track("Tip")[54, 2, 3] > 3.4
            for j in range(3):
                for s in (-1, 1):
                    toe = np.linalg.inv(root) @ track(f"Leg.{j}.{s}.Foot")
                    assert np.linalg.norm(toe[54, :3, 3] - toe[0, :3, 3]) > 0.24
        if name == "Move":
            steps = [
                track(f"Leg.{j}.{s}.Foot")[:, 2, 3] for j in range(3) for s in (-1, 1)
            ]
            assert min(np.ptp(z) for z in steps) > 0.098
            assert len(set(np.argmax(z) for z in steps)) == 6

    if actor == "galen_sedge":
        if name != "Move":
            assert all(distance(f["Foot.1"], first["Foot.1"]) < 0.0001 for f in frames)
        if name == "Attack":
            wave = np.array([f["Note.0"] for f in frames]).reshape(-1, 4, 4)
            tip = wave[:, :3, 3]
            assert tip[:, 1].argmin() == 35
            assert abs(tip[35, 0]) < 0.06 and tip[35, 1] < -1.55
            assert 1.2 < tip[35, 2] < 1.36
        a = np.array([f["Implement"] for f in frames]).reshape(-1, 4, 4)
        b = np.array([f["Low grip"] for f in frames]).reshape(-1, 4, 4)
        assert (
            np.max(abs(np.linalg.norm(a[:, :3, 3] - b[:, :3, 3], axis=1) - 0.125))
            < 0.001
        )

    if actor == "soren_rooke":
        if name != "Move":
            assert all(distance(f["Foot.1"], first["Foot.1"]) < 0.0001 for f in frames)
        if name == "Attack":
            roll = np.array([f["Roller"] for f in frames]).reshape(-1, 4, 4)
            tip = roll[:, :3, 3]
            assert tip[:, 1].argmin() == 40
            assert abs(tip[40, 0]) < 0.06 and tip[40, 1] < -1.4
            assert 1.08 < tip[40, 2] < 1.29

    if actor == "plaster_finch":

        def finch(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        def pin(label):
            return finch(label)[:, :3, 3]

        jaw = finch("Jaw")
        beak = (jaw @ np.linalg.inv(jaw[0]) @ [0, -1.058, 0.872, 1])[:, :3]
        for s in ("-1", "1"):
            for chain in (
                ("Leg.", "Shin.", "Tarsus.", "Foot."),
                ("Wing.", "Carpus.", "Fan."),
            ):
                p = np.array([pin(label + s) for label in chain])
                assert (
                    np.ptp(np.linalg.norm(np.diff(p, axis=0), axis=2), axis=1).max()
                    < 1e-4
                )
        assert np.ptp(np.linalg.norm(pin("Petition") - pin("Fold"), axis=1)) < 1e-4
        if name == "Attack":
            for i in range(10):
                f = 12 + 2 * i
                mark = pin("Trace." + str(i))
                assert np.ptp(mark[f:52], axis=0).max() < 1e-4
                assert abs(mark[f, :2] - beak[f, :2]).max() < 1e-4
            assert abs(beak[12:31, 2] - 0.008).max() < 1e-4
            assert beak[30, 0] - beak[12, 0] > 0.98
            assert (
                beak[:, 1].argmin() == 43
                and beak[43, 1] < -1.865
                and abs(beak[43, 0]) < 0.001
            )
            assert np.ptp(finch("Foot.-1")[:37], axis=0).max() < 1e-4
            assert np.ptp(finch("Foot.1")[36:49], axis=0).max() < 1e-4
            assert np.ptp(finch("Foot.-1")[43:59], axis=0).max() < 1e-4

    if actor == "kiln_thrall":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        block = track("Hammer")
        for s in (-1, 1):
            hand = track(f"Hand.{s}")
            grip = np.linalg.inv(block) @ hand
            assert np.max(abs(grip - grip[0])) < 0.0001
            lower = f"Arm.{s}.Lower"
            wrist = np.linalg.inv(track(lower)) @ hand
            assert np.max(abs(wrist[:, :3, 3] - wrist[0, :3, 3])) < 0.0001
            upper = np.linalg.inv(track("Boiler")) @ track(f"Arm.{s}")
            assert np.max(abs(upper[:, :3, 3] - upper[0, :3, 3])) < 0.0001
            if name == "Attack":
                boot = track(f"Foot.{s}")
                assert np.max(abs(boot - boot[0])) < 0.0001
        if name == "Attack":
            assert np.max(abs(block[49:61] - block[49])) < 0.0001
            heat = np.linalg.norm(track("Slag")[:, :3, 0], axis=1)
            assert heat[32] > 1.13 and heat[49] < 0.76
            high = block[:, :, 3] + 0.62 * block[:, :, 1]
            assert high[33, 2] > 2.98 and high[49, 2] < 0.29

    if actor == "tick_wren":
        matrices = {
            n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first
        }
        for parent, child in (
            [("Breast", "Key"), ("Head", "Beak")]
            + [(f"Foot.{s}", f"Toe.{s}.{j}") for j in (-1, 0, 1, 2) for s in (-1, 1)]
            + [(f"Link.{s}", f"Pinion.{s}") for s in (-1, 1)]
        ):
            relative = np.linalg.inv(matrices[parent]) @ matrices[child]
            assert np.abs(relative[:, :3, 3] - relative[0, :3, 3]).max() < 0.0001, (
                parent,
                child,
            )
        if name == "Attack":
            tip = matrices["Beak"][:, :3, 3]
            assert (
                tip[:, 1].argmin() == 27
                and abs(tip[27, 0]) < 0.01
                and tip[27, 1] < -1.37
            ), tip
            assert matrices["Foot.1"][27, 2, 3] > 0.27
            keywheel = np.linalg.inv(matrices["Breast"]) @ matrices["Key"]
            assert np.abs(keywheel - keywheel[0]).max() > 1.4
            print("Wren beak and feet", tip[27], matrices["Foot.1"][27, :3, 3])

    if actor == "sump_ox":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        wet = np.linalg.norm(track("Flood.1")[:, :3, 1], axis=1)
        dry = np.linalg.norm(track("Flood.-1")[:, :3, 1], axis=1)
        assert dry.max() < 0.34 and np.ptp(wet) > 0.045
        cloth = np.linalg.inv(track("Head")) @ track("Sleeve")
        assert (
            np.ptp(cloth[:, 2, 3]) > 0.009
            or np.ptp(cloth[:, :3, :3], axis=0).max() > 0.04
        )
        if name == "Attack":
            assert wet[31] > 0.92 and wet[53] > 0.91 and wet[0] < 0.51
            b = np.radians(29)
            lower = track("Flood.1")[:, :3, 3]
            across = lower[:, 0] * np.cos(b) + lower[:, 1] * np.sin(b)
            depth = lower[:, 0] * np.sin(b) - lower[:, 1] * np.cos(b)
            assert lower[38, 2] < 0.61 and lower[53, 2] < 0.383
            assert (
                across[38] - across[53] > 0.68
                and abs(across[53]) < 0.08
                and depth[53] > 1.55
            )
            assert track("Flood.-1")[53, 2, 3] > 2
            for i in range(2):
                for s in (-1, 1):
                    foot = track(f"Leg.{i}.{s}.Foot")
                    assert np.max(abs(foot - foot[0])) < 0.0001

    if actor == "mist_hare":

        def hare(label):
            return np.array([row[label] for row in frames]).reshape(-1, 4, 4)

        for s in ("-1", "1"):
            for labels in [
                [f"Ear.{s}", f"Fold.{s}", f"Leaf.{s}"],
                [f"Fore.{s}" + suffix for suffix in ("", ".Lower", ".Foot")],
                [f"Hind.{s}" + suffix for suffix in ("", ".Lower", ".Hock", ".Foot")],
            ]:
                chain = np.array([hare(k)[:, :3, 3] for k in labels])
                assert (
                    np.ptp(np.linalg.norm(np.diff(chain, axis=0), axis=2), axis=1).max()
                    < 1e-4
                )
            if name == "Attack":
                assert np.ptp(hare(f"Hind.{s}.Foot")[:21], axis=0).max() < 1e-4
                assert np.ptp(hare(f"Fore.{s}.Foot")[43:52], axis=0).max() < 1e-4
                assert np.ptp(hare(f"Hind.{s}.Foot")[47:63], axis=0).max() < 1e-4
        if name == "Attack":
            dark = hare("Outline")
            assert dark[0, 1, 3] - dark[31, 1, 3] > 1.91
            assert np.ptp(dark[31:48], axis=0).max() < 1e-4
            assert hare("Root")[31, 2, 3] - hare("Root")[43, 2, 3] > 0.49

    if actor == "winding_hare":
        matrices = {
            n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first
        }
        for parent, child in (
            [(f"Ear.{s}", f"Hand.{s}") for s in (-1, 1)]
            + [(f"Paw.{s}", f"Digit.{s}.{j}") for j in range(4) for s in (-1, 1)]
            + [(f"Foot.{s}", f"Pad.{s}.{j}") for j in range(4) for s in (-1, 1)]
        ):
            relative = np.linalg.inv(matrices[parent]) @ matrices[child]
            assert np.abs(relative[:, :3, 3] - relative[0, :3, 3]).max() < 0.0001, (
                parent,
                child,
            )
        if name == "Attack":
            tip = matrices["Tap"][:, :3, 3]
            print("Winding Hare tap", tip[34])
            assert (
                tip[:, 1].argmin() == 34
                and abs(tip[34, 0]) < 0.024
                and tip[34, 1] < -1.57
            ), tip
            assert 1.09 < tip[34, 2] < 1.27
            dial = np.linalg.inv(matrices["Ear.1"]) @ matrices["Hand.1"]
            assert np.abs(dial - dial[0]).max() > 0.13

    if actor == "vellum_tortoise":
        matrices = {
            n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first
        }
        for s in (-1, 1):
            for j in (-1, 1):
                root = matrices[f"Foot.{s}.{j}"]
                for i in range(4):
                    digit = matrices[f"Toe.{s}.{j}.{i}"]
                    delta = np.linalg.inv(root) @ digit
                    assert np.abs(delta[:, :3, 3] - delta[0, :3, 3]).max() < 0.0001
        if name == "Attack":
            tip = matrices["Beak"][:, :3, 3]
            print("Vellum Tortoise beak", tip[44])
            assert (
                tip[:, 1].argmin() == 44
                and abs(tip[44, 0]) < 0.023
                and tip[44, 1] < -1.73
            )
            assert 0.464 < tip[44, 2] < 0.891
            relative = np.linalg.inv(matrices["Body"]) @ matrices["Plaque.1.0"]
            assert np.abs(relative[10:25] - relative[0]).max() > 0.211

    if actor == "paten_tortoise":

        def tortoise(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        for prefix in ("Front.", "Rear."):
            for s in ("-1", "1"):
                limb = np.array(
                    [tortoise(prefix + s + l)[:, :3, 3] for l in ("", ".Shin", ".Foot")]
                )
                assert (
                    np.ptp(np.linalg.norm(np.diff(limb, axis=0), axis=2), axis=1).max()
                    < 1e-4
                )
                if name == "Attack":
                    assert np.ptp(limb[-1, 46:52], axis=0).max() < 1e-4
                    assert np.ptp(limb[-1, :19], axis=0).max() < 1e-4
                    assert limb[-1, 0, 1] - limb[-1, 47, 1] > 0.49
        neck = np.array(
            [tortoise(n)[:, :3, 3] for n in ("Neck.0", "Neck.1", "Neck.2", "Head")]
        )
        assert (
            np.ptp(np.linalg.norm(np.diff(neck, axis=0), axis=2), axis=1).max() < 1e-4
        )
        if name == "Attack":
            head = tortoise("Head")
            beak = (head @ np.linalg.inv(head[0]) @ [0, -1.397, 1.225, 1])[:, :3]
            assert (
                beak[:, 1].argmin() == 47
                and beak[47, 1] < -2.12
                and abs(beak[47, 0]) < 0.012
            )
            for i in range(14):
                paten = np.linalg.inv(tortoise("Carapace")) @ tortoise(f"Rim.{i}")
                assert np.ptp(paten[:, :3, 3], axis=0).max() < 1e-4
                assert np.ptp(paten[:, :3, :3], axis=0).max() > 0.086

    if actor == "mother_of_reeds":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        grip = np.linalg.inv(track("Crook")) @ track("Hand.-1")
        assert np.max(abs(grip - grip[0])) < 0.0001
        for s in (-1, 1):
            wrist = np.linalg.inv(track(f"Sleeve.{s}")) @ track(f"Hand.{s}")
            assert np.max(abs(wrist[:, :3, 3] - wrist[0, :3, 3])) < 0.0001
            pivot = np.linalg.inv(track("Chest")) @ track(f"Arm.{s}")
            assert np.max(abs(pivot[:, :3, 3] - pivot[0, :3, 3])) < 0.0001
        if name == "Attack":
            shadow = track("Shadow")
            assert np.linalg.norm(shadow[26, :3, 0]) > 17
            assert np.linalg.norm(shadow[0, :3, 0]) < 0.001
            assert np.linalg.norm(shadow[56, :2, 3]) > 2.10
            c = shadow[56, :3, 3]
            for j in range(2):
                tip = track(f"Knot.{j}.12")
                assert np.argmax(tip[:, 2, 3]) == 56 and tip[56, 2, 3] > 1.2
                assert np.linalg.norm(tip[56, :2, 3] - c[:2]) < 0.22
                assert np.linalg.norm(tip[42, :2, 3] - c[:2]) > 0.54
            assert track("Crook")[26, 2, 3] > 0.225
            for i in range(8):
                assert np.max(abs(track(f"Hem.{i}") - track(f"Hem.{i}")[0])) < 0.0001

    if actor == "writ_stag":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        ring = np.linalg.inv(track("Root")) @ track("Boundary")
        assert np.max(abs(ring[:, :3, 3] - ring[0, :3, 3])) < 0.034
        for i in range(2):
            for s in (-1, 1):
                foot = track(f"Leg.{i}.{s}.Foot")
                if name == "Move":
                    assert foot[:, 2, 3].max() > 0.298
                elif name == "Attack" and (i, s) != (0, 1):
                    assert np.max(abs(foot - foot[0])) < 0.0001
        if name == "Attack":
            cue = track("Leaf")[:, :3, 3]
            assert cue[14, 2] > 2.4 and cue[29, 2] > 0.441
            assert np.max(abs(cue[38:65, 2] - cue[38, 2])) < 0.001
            assert track("Leg.0.1.Foot")[16, 2, 3] > 0.34
            fruit = track("Harvest")[:, :3, 3]
            a = np.radians(44)
            side = fruit[:, 0] * np.cos(a) + fruit[:, 1] * np.sin(a)
            ahead = fruit[:, 0] * np.sin(a) - fruit[:, 1] * np.cos(a)
            assert side[43] > 0.813 and side[61] < -0.368 and ahead[55] > 1.734

    if actor == "shade_kite":

        def kite_pose(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            for labels in [
                [f"Wing{s}.{i}" for i in range(4)],
                [f"Cloth{s}.{i}" for i in range(5)],
                [f"{part}.{s}" for part in ("Leg", "Hock", "Foot", "Talons")],
            ]:
                joints = np.array([kite_pose(label)[:, :3, 3] for label in labels])
                assert (
                    np.ptp(
                        np.linalg.norm(np.diff(joints, axis=0), axis=2), axis=1
                    ).max()
                    < 1e-4
                )
            if name == "Attack":
                foot = kite_pose(f"Foot.{s}")[:, :3, 3]
                assert np.ptp(foot[:23], axis=0).max() < 1e-4
                assert np.ptp(foot[69:], axis=0).max() < 1e-4
                toe = kite_pose(f"Talons.{s}")[:, :3, 3]
                assert toe[:, 1].argmin() == 48 and toe[48, 1] < -1.95
                assert 0.1 < toe[48, 2] < 0.14 and 0.15 < s * toe[48, 0] < 0.22
        if name == "Attack":
            patch = kite_pose("Patch")
            assert abs(patch[15:34, :3, 3] - [0, -2.15, 0.069]).max() < 1e-4
            size = np.linalg.norm(patch[:, :3, 0], axis=1)
            assert np.array_equal(np.nonzero(size > 0.01)[0], np.arange(16, 33))
            assert np.linalg.norm(kite_pose("Glare")[19, :3, 0]) > 0.55

    if actor == "hush_ape":
        matrices = {
            n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first
        }
        for parent, child in (
            [("Forearm.1", "Latchkey"), ("Chest", "Head")]
            + [(f"Palm.{s}", f"Finger.{s}.{j}") for j in range(5) for s in (-1, 1)]
            + [(f"Finger.{s}.{j}", f"Tip.{s}.{j}") for j in range(5) for s in (-1, 1)]
        ):
            relative = np.linalg.inv(matrices[parent]) @ matrices[child]
            assert np.abs(relative[:, :3, 3] - relative[0, :3, 3]).max() < 0.0001, (
                parent,
                child,
            )
        if name == "Attack":
            assert np.max(np.abs(matrices["Foot.1"][:49, 2, 3] - 0.148)) < 0.0001
            tip = matrices["Ear.-1"][:, :3, 3]
            assert (
                tip[:, 1].argmin() == 64
                and abs(tip[64, 0]) < 0.038
                and tip[64, 1] < -2.1
            ), tip
            for side in ("-1", "1"):
                ear = matrices["Ear." + side]
                assert np.max(ear[22:37, 2, 3]) < 0.05
                relative = np.linalg.inv(matrices["Palm." + side]) @ ear
                assert np.abs(relative[45] - relative[38]).max() > 0.81
                assert matrices["Foot." + side][57, 2, 3] > 0.56
            print("Hush Ape ear and feet", tip[64], matrices["Foot.1"][57, :3, 3])

    if actor == "the_long_father":
        for f in frames:

            def origin(bone):
                return np.array(f[bone]).reshape(4, 4)[:3, 3]

            assert min(abs(origin(f"Hoof.{j}")[2] - 0.154) for j in (-1, 1)) < 1e-4
            for j in (-1, 1):
                assert abs(origin(f"Hook.{j}")[2] - 0.109) < 1e-4
                for a, b in [(f"Line.{j}.0", f"Hand.{j}"), (f"Line.{j}.3", "Halo")]:
                    rest = (
                        rig.data.bones[b].matrix_local.inverted()
                        @ rig.data.bones[a].head_local
                    )
                    local = (
                        np.linalg.inv(np.array(f[b]).reshape(4, 4))
                        @ np.r_[origin(a), 1.0]
                    )
                    assert np.linalg.norm(local[:3] - np.array(rest)) < 1e-4
        if name == "Attack":
            point = np.linalg.inv(
                np.array(rig.data.bones["Halo"].matrix_local)
            ) @ np.array([0, -0.641, 1.116, 1.0])
            wheel = np.array([f["Halo"] for f in frames]).reshape(-1, 4, 4) @ point
            assert np.argmin(wheel[:, 1]) == 47
            assert abs(wheel[47, 0]) < 0.01 and wheel[47, 1] < -2.30

    if actor == "falsewater_camel":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        crown = track("Crown")
        wave = track("Wave")
        jaw = np.linalg.inv(track("Head")) @ track("Jaw")
        assert np.ptp(jaw[:, :3, :3], axis=0).max() > 0.042
        if name != "Attack":
            assert np.linalg.norm(crown[:, :3, 0], axis=1).max() < 0.001
            assert np.linalg.norm(wave[:, :3, 0], axis=1).max() < 0.001
        if name == "Attack":
            for i in range(2):
                for s in (-1, 1):
                    foot = track(f"Leg.{i}.{s}.Foot")
                    assert np.max(abs(foot - foot[0])) < 0.0001
            spout = track("Spill.0")
            tip = track("Spill.12")
            assert spout[41, 2, 3] > 1.844 and spout[41, 2, 3] < 2.204
            assert tip[44, 2, 3] > 1.511 and tip[53, 2, 3] > 0.57
            assert abs(tip[57, 2, 3] - 0.019) < 0.001
            assert np.linalg.norm(tip[57, :3, 3] - wave[57, :3, 3]) < 0.001
            assert np.linalg.norm(tip[57, :2, 3]) > 2.202
            assert np.linalg.norm(crown[54, :3, 0]) < 0.001
            assert np.linalg.norm(crown[61, :3, 0]) > 18
            assert np.linalg.norm(wave[69, :3, 0]) > 21
        if name == "Move":
            for i in range(2):
                for s in (-1, 1):
                    foot = track(f"Leg.{i}.{s}.Foot")
                    assert np.ptp(foot[:, 2, 3]) > 0.22

    if actor == "gilt_lamprey":

        def lamp(label):
            return np.array([frame[label] for frame in frames]).reshape(-1, 4, 4)

        for labels in [
            [f"Spine.{i}" for i in range(30)] + ["Head"],
            [f"Linen1.{i}" for i in range(4)],
            [f"Linen-1.{i}" for i in range(4)],
            ["Head", "Tether", "Scallop"],
        ]:
            points = np.array([lamp(j)[:, :3, 3] for j in labels])
            assert (
                np.ptp(np.linalg.norm(np.diff(points, axis=0), axis=2), axis=1).max()
                < 1e-4
            )
        if name == "Attack":
            head = lamp("Head")
            jaw = lamp("Sucker")
            assert jaw[:, 1, 3].argmin() == 41 and jaw[41, 1, 3] < -2.08
            assert abs(jaw[41, 0, 3]) < 0.024 and 0.805 < jaw[41, 2, 3] < 0.991
            throat = np.linalg.inv(head) @ jaw
            assert np.linalg.norm(throat[41, :3, 3] - throat[23, :3, 3]) > 0.11
            for i in range(18):
                hook = np.linalg.inv(jaw) @ lamp(f"Hook.{i}")
                assert np.ptp(hook[:, :3, 3], axis=0).max() < 1e-4
                assert np.linalg.norm(hook[46, :3, :3] - hook[34, :3, :3]) > 1

    if actor == "grainshell":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        local = np.linalg.inv(track("Shell"))
        drop = (local @ track("Grain.3"))[:, :3, 3]
        assert np.linalg.norm(drop.max(axis=0) - drop.min(axis=0)) > 0.189
        if name == "Attack":
            gate = track("Upper")[:, :3, 3]
            grain = track("Midnight")[:, :3, 3]
            assert np.linalg.norm(grain[0] - gate[0]) > 0.243
            assert np.linalg.norm(grain[26] - gate[26]) < 0.001
            assert grain[34, 2] < gate[34, 2] - 0.15
            assert np.linalg.norm(track("Midnight")[39, :3, 0]) < 0.003
            burst = track("Root")[:, :3, 3]
            assert np.linalg.norm(burst[39] - burst[0]) > 1.7
            assert np.linalg.norm(burst[26] - burst[0]) < 0.18
        if name == "Move":
            for i in range(9):
                pad = track(f"Sole.{i}")
                assert np.ptp(pad[:, 2, 3]) < 0.001
                assert np.ptp(np.linalg.norm(pad[:, :3, 1], axis=1)) > 0.26

    if actor == "drowned_deacon":

        def deacon(label):
            return np.array([frame[label] for frame in frames]).reshape(-1, 4, 4)

        for s in (-1, 1):
            for labels in [
                [f"{j}.{s}" for j in ["Arm", "Fore", "Hand", "Fingers"]],
                [f"{j}.{s}" for j in ["Thigh", "Shin", "Foot"]],
                [f"Train.{s}.{i}" for i in range(5)],
                [f"Cuff.{s}.{i}" for i in range(4)],
            ]:
                joints = np.array([deacon(j)[:, :3, 3] for j in labels])
                assert (
                    np.ptp(
                        np.linalg.norm(np.diff(joints, axis=0), axis=2), axis=1
                    ).max()
                    < 1e-4
                )
        if name == "Attack":
            school = np.array([deacon(f"Shoal.{i}")[:, :3, 3] for i in range(12)])
            assert school[0, :, 1].argmin() == 44
            assert abs(school[0, 44] - [0, -2.159, 1.218]).max() < 1e-4
            ring = school[:, 24][:, [0, 2]]
            assert np.ptp(np.linalg.norm(ring - ring.mean(axis=0), axis=1)) < 1e-4
            assert np.ptp(ring[:, 0]) > 0.42 and np.ptp(ring[:, 1]) > 0.42
            assert np.all(school[:, :, 1].min(axis=1) < -1.42)

    if actor == "vessa_spurway":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        for prop, side in (("Nail", -1), ("Horn", 1)):
            grip = np.linalg.inv(track(prop)) @ track(f"Hand.{side}")
            assert np.max(abs(grip - grip[0])) < 0.0001
            join = np.linalg.inv(track("Chest")) @ track(f"Arm.{side}")
            assert np.max(abs(join[:, :3, 3] - join[0, :3, 3])) < 0.0001
            if name == "Attack":
                hoof = track(f"Hoof.{side}")
                assert np.max(abs(hoof - hoof[0])) < 0.0001
        if name in ("Attack", "Victory"):
            a, b = (38, 60) if name == "Attack" else (31, 65)
            lips = track("Lip")[a : b + 1, :3, 3]
            mouthpiece = track("Horn")[a : b + 1, :3, 3]
            assert np.max(abs(lips - mouthpiece)) < 0.0001
        if name == "Attack":
            point = track("Call.0")
            assert np.linalg.norm(point[38, :3, 0]) < 0.002
            assert np.linalg.norm(point[54, :3, 0]) > 21.9
            assert abs(np.linalg.norm(point[54, :2, 3]) - 2.292) < 0.001
            assert abs(point[54, 2, 3] - 1.138) < 0.001
            assert np.linalg.norm(point[54, :2, 3] - track("Call.3")[54, :2, 3]) > 0.28

    if actor == "halon_breck":
        for f in frames:
            assert min(abs(f[f"Paw.{side}"][11] - 0.076) for side in (-1, 1)) < 1e-4
        if name == "Attack":
            wax = np.array([f["Wax"] for f in frames]).reshape(-1, 4, 4)
            assert np.argmin(wax[:, 1, 3]) == 26
            assert abs(wax[26, 0, 3]) < 0.01 and wax[26, 1, 3] < -1.211
            assert all(f"Brush.{j}" in moving for j in range(6))

    if actor == "abbot_of_exact_words":

        def abbot(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        root = abbot("Root")
        for s in (-1, 1):
            shoulder = abbot(f"Shoulder.{s}")
            assert (
                np.ptp((np.linalg.inv(root) @ shoulder)[:, :3, 3], axis=0).max() < 1e-4
            )
            for labels in [("Shoulder", "Elbow", "Knot"), ("Shin", "Bight", "Knot")]:
                rope = np.array([abbot(f"{j}.{s}")[:, :3, 3] for j in labels])
                assert (
                    np.ptp(np.linalg.norm(np.diff(rope, axis=0), axis=2), axis=1).max()
                    < 1e-4
                )
            foot = abbot(f"Foot.{s}")
            assert abs(foot[:, :3, 3] - abbot(f"Shin.{s}")[:, :3, 3]).max() < 1e-4
            assert (
                abs(foot[:, :3, 3] - abbot(f"Loop.{0 if s<0 else 6}")[:, :3, 3]).max()
                < 1e-4
            )
            if name == "Attack" and s < 0:
                assert np.ptp(foot, axis=0).max() < 1e-4
        if name == "Attack":
            stop = abbot("Stop")
            assert stop[:, 1, 3].argmin() == 43
            assert abs(stop[43, :3, 3] - [0, -2.181, 1.146]).max() < 1e-4
            for i, start in enumerate([6] * 2 + [12] * 5 + [19] * 3 + [26] * 3 + [32]):
                local = np.linalg.inv(
                    stop if i == 13 else abbot(f"Letter.{i}")
                ) @ abbot(f"Ink.{i}")
                lit = np.linalg.norm(local[:, :3, 3], axis=1)
                assert np.nonzero(lit > 0.01)[0][0] == start

    if actor == "oathless_scion":
        for f in frames:
            assert min(abs(f[f"Boot.{side}"][11] - 0.105) for side in (-1, 1)) < 1e-4
        if name == "Attack":
            signet = np.array([f["Signet"] for f in frames]).reshape(-1, 4, 4)
            assert np.argmin(signet[:, 1, 3]) == 34
            assert abs(signet[34, 0, 3]) < 0.01 and signet[34, 1, 3] < -1.88
            assert all(f"Cape.{j}" in moving for j in range(5))
        else:
            for f in frames:
                offset = np.linalg.inv(
                    np.array(f["Dispatches"]).reshape(4, 4)
                ) @ np.array(f["Signet"]).reshape(4, 4)
                rest = (
                    rig.data.bones["Dispatches"].matrix_local.inverted()
                    @ rig.data.bones["Signet"].matrix_local
                )
                assert np.max(np.abs(offset - np.array(rest))) < 1e-4

    if actor == "starved_seer":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        grip = np.linalg.inv(track("Rod")) @ track("Hand.-1")
        assert np.max(abs(grip - grip[0])) < 0.0001
        for s in (-1, 1):
            joint = np.linalg.inv(track("Chest")) @ track(f"Arm.{s}")
            assert np.max(abs(joint[:, :3, 3] - joint[0, :3, 3])) < 0.0001
            clasp = np.linalg.inv(track("Chest")) @ track(f"Chain.{s}.0")
            assert np.max(abs(clasp[:, :3, 3] - clasp[0, :3, 3])) < 0.0001
            strand = track(f"Chain.{s}.5")[:, :3, 3]
            assert (
                np.max(
                    abs(
                        np.linalg.norm(strand - track("Lens")[:, :3, 3], axis=1) - 0.067
                    )
                )
                < 0.0001
            )
            if name == "Attack":
                boot = track(f"Boot.{s}")
                assert np.max(abs(boot - boot[0])) < 0.0001
        if name == "Attack":
            grip = (np.linalg.inv(track("Hand.1")) @ track("Lens"))[20:64]
            assert np.max(abs(grip - grip[0])) < 0.0001
            gaze = (np.linalg.inv(track("Head")) @ track("Lens"))[36:54]
            assert np.max(abs(gaze - gaze[0])) < 0.0001
            e = track("Shadow.0")
            assert (
                np.linalg.norm(e[34, :3, 0]) < 0.002
                and np.linalg.norm(e[49, :3, 0]) > 12.8
            )
            assert abs(np.linalg.norm(e[49, :2, 3]) - 2.074) < 0.001
            assert np.linalg.norm(e[49, :3, 3] - track("Fork")[49, :3, 3]) > 0.8

    if actor == "pritch_glass":

        def posed(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        for a, b in [("Chest", "Pack"), ("Hand.1", "Strap"), ("Hand.-1", "Implement")]:
            assert np.ptp(np.linalg.inv(posed(a)) @ posed(b), axis=0).max() < 1e-4
        for s in (-1, 1):
            for chain in [("Arm", "Forearm", "Hand"), ("Thigh", "Shin", "Foot")]:
                joints = np.array([posed(f"{j}.{s}")[:, :3, 3] for j in chain])
                assert (
                    np.ptp(
                        np.linalg.norm(np.diff(joints, axis=0), axis=2), axis=1
                    ).max()
                    < 1e-4
                )
            if name == "Attack":
                assert np.ptp(posed(f"Foot.{s}")[36:44], axis=0).max() < 1e-4
        if name == "Attack":
            palm = posed("Hand.-1")
            assert abs(palm[36, :3, 3] - [-0.191, -1.236, 0.918]).max() < 0.004
            hook = (palm @ np.linalg.inv(palm[0]) @ [-0.476, -0.531, 0.322, 1])[:, :3]
            assert abs(hook[36, 0]) < 0.09 and hook[36, 1] < -1.88

    if actor == "vellin_the_unwritten":
        matrices = {
            n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first
        }
        chain = ["Chalk", "Line"] + ["Dash." + str(i) for i in range(1, 8)] + ["Mark"]
        for parent, child in [
            ("Hand.-1", "Chalk"),
            ("Hand.1", "Compass"),
            ("Compass", "Sight"),
            ("Compass", "Needle"),
            ("Spine", "Frame"),
        ] + list(zip(chain, chain[1:])):
            relative = np.linalg.inv(matrices[parent]) @ matrices[child]
            assert np.abs(relative[:, :3, 3] - relative[0, :3, 3]).max() < 0.0001, (
                parent,
                child,
            )
        if name == "Attack":
            tip = matrices["Mark"][:, :3, 3]
            assert (
                tip[:, 1].argmin() == 39
                and abs(tip[39, 0]) < 0.04
                and tip[39, 1] < -1.65
            ), tip
            assert (
                abs(np.linalg.norm(tip[39] - matrices["Line"][39, :3, 3]) - 0.68)
                < 0.0001
            )
            print("Unwritten road", tip[39])

    if actor == "dripping_marten":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        base = track("Wick")[:, :3, 3]
        brush = [track(f"Brush.{i}")[:, :3, 3] for i in range(7)] + [base]
        for a, b in zip(brush, brush[1:]):
            assert np.ptp(np.linalg.norm(a - b, axis=1)) < 0.0001
        if name == "Attack":
            axis = np.array([-0.927183855, -0.374606594, 0])
            tip = track("Tongue")[:, :3, 3] - base
            travel = track("Root")[:, :3, 3] @ axis
            lean = tip @ axis
            assert tip[0, 2] > 0.091 and tip[21, 2] < 0
            assert lean[0] < 0.091 and lean[19] > 0.125
            assert travel[:24].max() < 0.001 and travel[38] > 1.56
            assert np.max(abs(track("Head")[38, :2, 3] @ axis[:2] - 2.278)) < 0.003
            for s in (-1, 1):
                for part in ("Fore", "Rear"):
                    foot = track(f"{part}.{s}.Paw")[:, :3, 3]
                    z = foot[23:40, 2]
                    assert np.ptp(z) > 0.086
        if name == "Yield":
            assert np.linalg.norm(track("Wick")[-1, :3, 0]) < 0.25

    if actor == "bel_surn":
        for hand, prop in (("Hand.-1", "Taper"), ("Hand.1", "Pan")):
            offsets = np.array(
                [
                    np.linalg.inv(np.array(f[hand]).reshape(4, 4))
                    @ np.array(f[prop]).reshape(4, 4)
                    for f in frames
                ]
            )
            assert np.max(np.abs(offsets - offsets[0])) < 1e-5
        if name == "Attack":
            surge = np.array([f["Conflagration"] for f in frames]).reshape(-1, 4, 4)
            width = np.linalg.norm(surge[:, :3, 0], axis=1)
            assert width[46] < 0.001 and width[51] > 0.99 and width[62] < 0.001
            assert abs(surge[51, 1, 3] + 1.696) < 0.001
            assert frames[51]["Spark"][7] < -0.86

    if actor == "hobb_marr_shade_driver":
        for f in frames:
            assert min(abs(f[f"Boot.{side}"][11] - 0.105) for side in (-1, 1)) < 1e-4
            for side in (-1, 1):
                forearm = f"Forearm.{side}"
                transform = (
                    rig.data.bones[forearm].matrix_local.inverted()
                    @ rig.data.bones[f"Hand.{side}"].matrix_local
                )
                end = np.array(f[forearm]).reshape(4, 4) @ np.array(transform)[:, 3]
                hand = np.array(f[f"Hand.{side}"]).reshape(4, 4)[:, 3]
                assert np.max(np.abs(end - hand)) < 1e-4, (name, side, end, hand)
        if name == "Attack":
            hub = np.array([f["Hub"] for f in frames]).reshape(-1, 4, 4)
            print("HUB", np.argmin(hub[:, 1, 3]), hub[36, :, 3])
            assert np.argmin(hub[:, 1, 3]) == 36
            assert abs(hub[36, 0, 3]) < 0.01 and hub[36, 1, 3] < -1.32
            assert all(f"Tail.{j}" in moving for j in range(7))

    if actor == "minn_ash_public_route_witness":

        def track(n):
            return np.array([f[n] for f in frames]).reshape(-1, 4, 4)

        carrier = track("Frame")
        assert np.max(abs(track("Hand.-1") - track("Hand.-1")[0])) < 0.0001
        for n, r in [("Wheel.1", 0.441), ("Wheel.-1", 0.441), ("Caster", 0.147)]:
            wheel = np.linalg.inv(carrier) @ track(n)
            assert np.max(abs(wheel[:, :3, 3] - wheel[0, :3, 3])) < 0.0001
            delta = np.linalg.inv(wheel[:-1]) @ wheel[1:]
            steps = np.arccos(
                np.clip((np.trace(delta[:, :3, :3], axis1=1, axis2=2) - 1) * 0.5, -1, 1)
            )
            if name == "Move":
                assert np.max(abs(steps * r - 2 * np.pi * 0.441 / 40)) < 0.0001
            else:
                assert np.max(abs(wheel - wheel[0])) < 0.0001
        cords = np.stack([track(f"Cord.{j}")[:, :3, 3] for j in range(13)], axis=1)
        assert (
            np.max(np.ptp(np.linalg.norm(np.diff(cords, axis=1), axis=2), axis=0))
            < 0.0001
        )
        assert np.max(abs(cords[:, 0] - cords[:, 12])) < 0.0001
        grip = np.linalg.inv(track("Hand.1")) @ track("Cord.0")
        assert np.max(abs(grip[:, :3, 3] - grip[0, :3, 3])) < 0.0001
        if name == "Attack":
            for j in (-1, 1):
                boot = track(f"Boot.{j}")
                assert np.max(abs(boot - boot[0])) < 0.0001
            assert np.linalg.norm(track("Burn")[24, :3, 0]) > 1.41
            line = cords[:, 6, :2] @ np.array([0.292371705, -0.956304756])
            assert line.argmax() == 46 and 1.78 < line[46] < 1.84

    if actor == "ferry_pike":

        def pike(label):
            return np.array([f[label] for f in frames]).reshape(-1, 4, 4)

        for label in (
            "Head",
            "Oar.0.-1",
            "Oar.0.1",
            "Oar.1.-1",
            "Oar.1.1",
            "Tail.0",
            "Dorsal",
        ):
            parent = pike(
                "Tail.1" if label.startswith("Oar.1") or label == "Dorsal" else "Body"
            )
            local = np.linalg.inv(parent) @ pike(label)
            assert np.ptp(local[:, :3, 3], axis=0).max() < 1e-4
            assert np.ptp(local[:, :3, :3], axis=0).max() > 0.015
        for i in range(7):
            coin = pike(f"Toll.{i}")
            flash = np.linalg.norm(coin[:, :3, 0], axis=1)
            if name == "Attack":
                assert np.flatnonzero(flash > 1)[0] == 7 + 2 * i
                assert abs(coin[9 + 2 * i, 1, 3] + 0.516 + 0.299 * i) < 1e-4
                assert coin[9 + 2 * i, 2, 3] > 0.10
            else:
                assert flash.max() < 1
        head = pike("Head")
        tip = (head @ np.linalg.inv(head[0]) @ [0, -1.3699, 0.794, 1])[:, :3]
        for i, impact in enumerate([39, 52]):
            splash = pike(f"Splash.{i}")
            size = np.linalg.norm(splash[:, :3, 0], axis=1)
            if name == "Attack":
                assert np.flatnonzero(size > 99)[0] == impact
                assert abs(splash[impact, :3, 3] - [0, -2.303, 0.013]).max() < 1e-4
                assert (
                    abs(tip[impact, 0]) < 0.006 and abs(tip[impact, 1] + 2.317) < 0.004
                )
                assert (
                    tip[impact, 2] < 0.56 and tip[46, 2] > 0.85 and tip[46, 1] > -2.15
                )
            else:
                assert size.max() < 1

    if actor == "nabroth":
        matrices = {
            n: np.array([f[n] for f in frames]).reshape(-1, 4, 4) for n in first
        }
        for parent, child in [
            ("Spine", "Prow"),
            ("Prow", "Keel"),
            ("Head", "Chin"),
            ("Hand.-1", "Pole"),
            ("Pole", "Heel"),
        ] + [(f"Finger.{j}", f"Distal.{j}") for j in range(5)]:
            local = np.linalg.inv(matrices[parent]) @ matrices[child]
            assert np.abs(local[:, :3, 3] - local[0, :3, 3]).max() < 1e-4
        if name == "Attack":
            tip = matrices["Keel"][:, :3, 3]
            assert (
                tip[:, 1].argmin() == 47
                and abs(tip[47, 0]) < 0.058
                and tip[47, 1] < -1.79
            ), tip
            print("Crossing", tip[47])
