"""Render the exported submission GLB using Blender Cycles. Pass -- submissions/<actor>."""

import bpy, sys
from pathlib import Path

bpy.ops.wm.read_factory_settings(use_empty=True)
path = Path(sys.argv[-1]).resolve()
bpy.ops.import_scene.gltf(filepath=str(path / "model.glb"))
import math
from mathutils import Vector

s = bpy.context.scene
if path.name == "brant_glasswick":
    s.frame_set(25)
if path.name in {"hearth_draft", "pump_leech", "tinder_prowler", "barrow_breaker"}:
    # Start before any sparks or droplets leave the body.
    s.frame_set(0)
s.render.engine = "CYCLES"
s.cycles.samples = 18
s.cycles.use_denoising = False
s.render.resolution_x = s.render.resolution_y = 768
s.render.resolution_percentage = 100
s.world = bpy.data.worlds.new("Studio")
s.world.color = (0.35, 0.35, 0.35)
s.render.image_settings.file_format = "WEBP"
s.render.image_settings.quality = 96
s.world.use_nodes = True
world = s.world.node_tree
background = world.nodes["Background"]
mix = world.nodes.new("ShaderNodeMixRGB")
mix.inputs[1].default_value = (0.35, 0.35, 0.35, 1)
mix.inputs[2].default_value = (0.008, 0.012, 0.014, 1)
ray = world.nodes.new("ShaderNodeLightPath")
world.links.new(ray.outputs["Is Camera Ray"], mix.inputs[0])
world.links.new(mix.outputs[0], background.inputs["Color"])
s.view_settings.view_transform = "Standard"
bpy.ops.object.camera_add()
c = s.camera = bpy.context.object
c.data.type = "ORTHO"
for pos, w in [((-2, -3, 4), 160), ((2, 1, 3), 210)]:
    bpy.ops.object.light_add(type="AREA", location=pos)
    l = bpy.context.object
    l.data.energy = w
    l.data.shape = "DISK"
    l.data.size = 2
    l.rotation_euler = (
        (Vector((0, 0, 1.5)) - l.location).to_track_quat("-Z", "Y").to_euler()
    )
for name, a in [("front", 0), ("side", 1.57), ("rear", math.pi), ("combat", -0.72)]:
    height = {
        "rolm_thaw": 1.89,
        "evan_truss": 1.91,
        "neve_wren": 1.92,
        "borin_dace": 1.94,
        "clara_tuff": 1.91,
        "dilan_mire": 1.87,
        "tollin_fern": 1.91,
        "mera_glade": 1.92,
        "galen_sedge": 1.91,
        "yetta_crowl": 1.92,
        "soren_rooke": 1.92,
        "romi_hay": 1.94,
        "juna_hem": 1.88,
        "fira_clove": 1.86,
        "otto_lint": 1.86,
        "elior_thimble": 1.851,
        "damar_root": 1.82,
        "pia_loam": 1.843,
        "iris_jut": 1.76,
        "viko_plank": 1.86,
        "enna_hake": 1.87,
        "solvi_reel": 1.841,
        "gerrit_pool": 1.882,
        "faron_lusk": 1.85,
        "wenna_slip": 1.858,
        "ludo_quay": 1.78,
        "tess_drail": 1.835,
        "sana_blot": 1.895,
        "aden_gull": 1.84,
        "marnie_bale": 1.836,
        "kito_varn": 1.87,
        "vaila_dray": 1.87,
        "orrel_lash": 1.81,
        "hetty_greyfin": 1.88,
        "faye_lorn": 1.87,
        "brina_shoal": 1.87,
        "sae_dune": 1.84,
        "tomis_reef": 1.84,
        "pavo_silt": 1.86,
        "yara_speargrass": 1.84,
        "dov_hearn": 1.83,
        "uma_serr": 1.942,
        "esme_clast": 1.82,
        "rik_vial": 1.974,
        "nara_shale": 1.872,
        "tarin_foss": 1.888,
        "ola_kern": 1.94,
        "brami_dove": 1.65,
        "crust_stepper": 2.93,
        "ysol_knot": 1.88,
        "rem_vell": 1.89,
        "dara_quin": 1.79,
        "taney_bell": 1.74,
        "pal_aster": 1.89,
        "gwena_moss": 1.896,
        "odo_spur": 1.85,
        "inder_clay": 1.915,
        "anis_bask": 1.89,
        "hett_sorn": 1.913,
        "runa_folden": 1.68,
        "ivo_nesset": 1.908,
        "dell_oriel": 1.895,
        "keir_cobb": 1.901,
        "zera_wicklow": 1.85,
        "nima_cinder": 1.817,
        "eska_rill": 1.87,
        "cor_rindle": 1.946,
        "tova_lye": 1.866,
        "pol_dew": 1.84,
        "iona_ness": 1.82,
        "maud_weir": 1.85,
        "jori_wale": 1.86,
        "deni_hush": 1.8,
        "vera_hull": 1.86,
        "las_marr": 1.72,
        "etta_gorse": 1.80,
        "orsa_glint": 1.862,
        "lev_mote": 1.93,
        "armistice_giant": 2.8,
        "marshlight_midwife": 2.68,
        "teth_varo": 2.18,
        "the_unentered": 2.82,
        "ash_husk": 2.71,
        "razorwing_moth": 2.62,
        "jana_vetch": 1.83,
        "amos_bracken": 1.85,
        "tilla_dane": 1.83,
        "kell_oren": 1.86,
        "standing_stone_walker": 1.84,
        "iben_rusk": 1.85,
        "rhea_oat": 1.86,
        "noll_brace": 1.85,
        "wreath_sifter": 1.29,
        "shale_pincer": 1.51,
        "fence_runner": 1.21,
        "eris_holt": 1.78,
        "perrin_lark": 1.86,
        "siv_harrow": 1.83,
        "mound_knocker": 1.00,
        "barrow_breaker": 1.63,
        "rutted_ripper": 1.26,
        "cathedral_stag": 1.86,
        "deacon_halix_bell_of_noon": 2.57,
        "canoness_vael_kindly_knife": 2.58,
        "mother_nacre_open_rib": 2.58,
        "orderless_pikeman": 2.23,
        "aisle_floater": 1.63,
        "hesta_moor": 1.91,
        "davo_keel": 1.9,
        "fara_winn": 1.92,
        "irin_baleen": 1.96,
        "cella_under": 1.32,
        "sera_tillow": 2.32,
        "mila_thrum": 1.95,
        "uma_sallow": 1.91,
        "jeth_bow": 1.86,
        "darr_woad": 1.9,
        "orven_tack": 2.0,
        "illa_rung": 1.94,
        "carris_vane": 1.83,
        "owey_rasp": 1.66,
        "dorra_clack": 1.36,
        "nett_ower": 2.06,
        "ebin_yoke": 1.63,
        "noam_flint": 1.86,
        "leda_pike": 1.82,
        "sootpot_brute": 1.80,
        "harl_tench": 1.90,
        "cato_cress": 1.81,
        "cairn_rack": 2.8,
        "shutter_gnawer": 0.725,
        "rooftile_lurker": 0.60,
        "chimney_kite": 1.21,
        "una_dorr": 1.79,
        "halric_penn": 1.77,
        "mira_croft": 1.78,
        "fenn_kiver": 1.79,
        "mavis_latch": 1.48,
        "hearth_draft": 1.72,
        "cinder_snout": 1.37,
        "bodil_knell": 2.0,
        "bess_arn": 1.81,
        "tallow_flutter": 0.68,
    }.get(path.name, 1.73)
    p = Vector((0, -0.04, height / 2))
    c.data.ortho_scale = max(height * 1.11, 0.92)
    if path.name == "bread_mite_swarm":
        a += 0.86
        c.data.ortho_scale = 2.57
        p = Vector((0, 0, 0.31))
    c.location = (
        p + Vector((math.sin(a), -math.cos(a), 0.12 if name == "combat" else 0.025)) * 3
    )
    if path.name == "bread_mite_swarm":
        c.location.z += 2.17 if name == "combat" else 0.98
    if path.name == "shutter_gnawer":
        c.data.ortho_scale = 1.37
        c.location.z += 0.57
    if path.name == "rooftile_lurker":
        c.location.z += 1.55 if name == "combat" else 0.69
    if path.name == "pump_leech":
        c.data.ortho_scale = 0.796 if name == "combat" else 0.71
        p = Vector((0, -0.049, 0.175))
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.34 if name != "combat" else 0.66))
            * 3
        )
    if path.name == "tinder_prowler":
        c.data.ortho_scale = 1.83
        p = Vector((0, -0.017, 0.494))
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.09 if name != "combat" else 0.33))
            * 3
        )
    if path.name == "cella_under":
        a = 0.72 if name == "combat" else a
        c.data.ortho_scale = 2.19
        p = Vector((0, 0, 0.657))
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.377 if name == "combat" else 0.123))
            * 3
        )
    if path.name == "sera_tillow":
        a = {"combat": 0.72, "side": 1.87}.get(name, a)
        c.data.ortho_scale = 2.49
        p = Vector((0, 0, 1.063))
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.377 if name == "combat" else 0.123))
            * 3
        )
    if path.name == "dorra_clack":
        c.data.ortho_scale = 1.48
        p = Vector((0, -0.065, 0.548))
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.123 if name != "combat" else 0.377))
            * 3
        )
    if path.name == "canoness_vael_kindly_knife":
        c.data.ortho_scale = 2.94
    if path.name == "mother_nacre_open_rib":
        c.data.ortho_scale = 3.26
        p = Vector((0, 0, 1.40))
        if name == "combat":
            a = 0.72
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.175 if name == "combat" else 0.042))
            * 3
        )
    if path.name == "cathedral_stag":
        c.data.ortho_scale = 2.78
        p = Vector((0, 0, 0.9))
        a = {"front": 1.15, "side": 1.57, "rear": math.pi + 0.51, "combat": -0.72}[name]
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.24 if name == "combat" else 0.081))
            * 3
        )
    if path.name == "barrow_breaker":
        a = {"combat": -0.82, "side": 1.04}.get(name, a)
        p = Vector((0, 0, 0.395))
        c.data.ortho_scale = 1.63 if name == "side" else 1.57
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.416 if name == "combat" else 0.134))
            * 3
        )
    if path.name == "wreath_sifter":
        a = 0.68 if name == "front" else a
        p = Vector((0, 0.025, 0.625))
        c.data.ortho_scale = 1.484
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.18 if name == "combat" else 0.07))
            * 3
        )
    if path.name == "coffin_clicker":
        a, z = {
            "front": (0.53, 0.31),
            "side": (1.57, 0.18),
            "rear": (math.pi, 0.10),
            "combat": (-0.69, 0.43),
        }[name]
        c.data.ortho_scale = 2.52
        p = Vector((0, -0.087, 0.428))
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "ditchfold_creeper":
        a = {"front": 0, "side": 1.93, "rear": 3.47, "combat": 1.112}[name]
        c.data.ortho_scale = 3.61 if name == "side" else 2.44
        p = Vector((0.022, -0.048, 0.239))
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.466 if name != "combat" else 0.86))
            * 3
        )
    if path.name == "shale_pincer":
        a = {"front": 0, "side": 1.93, "rear": 3.924, "combat": 0.898}[name]
        c.data.ortho_scale = 1.97 if name == "side" else 1.83
        p = Vector((0, 0, 0.526))
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.203 if name != "combat" else 0.446))
            * 3
        )
    if path.name == "marshlight_midwife":
        a = 0.72 if name == "combat" else a
        p = Vector((0, 0, 1.337))
        c.data.ortho_scale = 3.14
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.175 if name == "combat" else 0.042))
            * 3
        )
    if path.name == "razorwing_moth":
        a, z = {
            "front": (0.34, 0.136),
            "side": (1.57, 0.096),
            "rear": (math.pi, 0.09),
            "combat": (-0.67, 0.21),
        }[name]
        p = Vector((0, -0.043, 1.32))
        c.data.ortho_scale = 2.81
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "fence_runner":
        a = {"front": 0.83, "rear": math.pi + 0.74, "side": 1.57, "combat": -0.56}[name]
        p = Vector((0, 0, 0.582))
        c.data.ortho_scale = 1.94
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.154)) * 3
    if path.name == "rutted_ripper":
        a = {"front": 0.97, "rear": math.pi + 0.83, "side": 1.57, "combat": -0.66}[name]
        p = Vector((0, 0, 0.626))
        c.data.ortho_scale = 2.12
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.16)) * 3
    if path.name == "aisle_floater":
        p = Vector((0.35, 0, 0.85))
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.23 if name == "combat" else 0.102))
            * 3
        )
        c.data.ortho_scale = 2.71
    if path.name == "mire_bucket_crab":
        p = Vector((0, -0.112, 0.39))
        c.data.ortho_scale = 1.46
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.28)) * 3
    if path.name == "reedjaw_skulker":
        a = {"front": 0, "side": 2.201, "rear": 3.167, "combat": 1.164}[name]
        p = Vector((0.043, 0.139, 0.308))
        c.data.ortho_scale = {"side": 4.27, "combat": 3.63}.get(name, 3.12)
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.512 if name == "combat" else 0.255))
            * 3
        )
    if path.name == "bog_lantern_fly":
        a, z = {
            "front": (0.48, 0.154),
            "side": (1.57, 0.117),
            "rear": (math.pi, 0.145),
            "combat": (-0.72, 0.277),
        }[name]
        p = Vector((0, 0.044, 0.842))
        c.data.ortho_scale = 2.45
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "rush_loom_spider":
        p = Vector((0, 0, 0.451))
        c.data.ortho_scale = 1.56
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.28)) * 3
    if path.name == "eelgrass_strangler":
        a = {"front": 0, "side": 2.07, "rear": 3.59, "combat": 1.27}[name]
        p = Vector((0, -0.04, 0.768))
        c.data.ortho_scale = 2.87
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.541 if name == "combat" else 0.313))
            * 3
        )
    if path.name == "mudbell_toad":
        a, z = {
            "front": (0.59, 0.146),
            "side": (1.57, 0.108),
            "rear": (math.pi, 0.159),
            "combat": (-0.744, 0.227),
        }[name]
        p = Vector((0, -0.038, 0.594))
        c.data.ortho_scale = 2.16
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "drownlight_drifter":
        p = Vector((0, 0, 0.837))
        c.data.ortho_scale = 1.77
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.043)) * 3
    if path.name == "sedge_hook_heron":
        a = {"front": 0.978, "side": 2.42, "rear": 3.8, "combat": 0.349}[name]
        p = Vector((-0.08, 0.017, 1.042))
        c.data.ortho_scale = 2.68
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.28 if name == "combat" else 0.071))
            * 3
        )
    if path.name == "peatback_groundling":
        a, z = {
            "front": (0.701, 0.192),
            "side": (1.57, 0.148),
            "rear": (math.pi, 0.129),
            "combat": (-0.844, 0.249),
        }[name]
        p = Vector((0, -0.085, 0.83))
        c.data.ortho_scale = 2.81
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "blackwater_slink":
        a = {"front": 0, "side": 2.291, "rear": 3.416, "combat": 1.298}[name]
        c.data.ortho_scale = {"side": 2.911, "combat": 3.14}.get(name, 2.981)
        p = (
            Vector((-0.016, 0.244, 0.368))
            if name == "combat"
            else Vector((-0.061, 0.066, 0.368))
        )
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.238 if name != "combat" else 0.582))
            * 3
        )
    if path.name in {"slag_tapper", "scoria_mauler"}:
        if path.name == "slag_tapper":
            a = {"front": 0.012, "side": 1.57, "rear": 3.47, "combat": -0.732}[name]
            z = {"front": 0.208, "side": 0.127, "rear": 0.324, "combat": 0.416}[name]
            p = Vector((0, -0.141, 0.625))
            c.data.ortho_scale = 2.69 if name == "combat" else 2.441
        else:
            a = {"front": 0.076, "side": 1.57, "rear": math.pi, "combat": -0.759}[name]
            z = {"front": 0.183, "side": 0.125, "rear": 0.163, "combat": 0.241}[name]
            p = Vector((0, -0.188, 1.024))
            c.data.ortho_scale = 2.98 if name == "front" else 3.89
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "flue_siphon":
        a = {"front": 0.456, "side": 1.927, "rear": 3.556, "combat": -0.618}[name]
        c.data.ortho_scale = 2.104
        p = Vector((0, 0, 0.894))
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.071 if name != "combat" else 0.28))
            * 3
        )
    if path.name == "chapel_echo":
        a = {"front": 0, "side": 2.266, "rear": 3.836, "combat": 1.163}[name]
        c.data.ortho_scale = 3.291
        p = Vector((-0.081, 0.153, 1.323))
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.194 if name != "combat" else 0.362))
            * 3
        )
    if path.name == "vellum_spinner":
        a, z = {
            "front": (0.688, 0.318),
            "side": (1.57, 0.37),
            "rear": (3.38, 0.35),
            "combat": (-0.68, 0.25),
        }[name]
        p = Vector((0, 0, 0.688))
        c.data.ortho_scale = 3.16
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "vault_waxwing":
        a = {"front": 0, "side": 2.266, "rear": 3.836, "combat": 1.163}[name]
        c.data.ortho_scale = 1.995
        p = Vector((-0.157, 0.077, 0.758))
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.194 if name != "combat" else 0.362))
            * 3
        )
    if path.name == "sel_ard":
        p = Vector((0, -0.04, 0.905))
        c.data.ortho_scale = 2.0091
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.09 if name != "combat" else 0.33))
            * 3
        )
    if path.name == "bell_dust_bat":
        a, z = {
            "front": (0.21, 0.29),
            "side": (1.081, 0.092),
            "rear": (3.217, 0.171),
            "combat": (-0.47, 0.29),
        }[name]
        p = Vector((0, 0, 1.32))
        c.data.ortho_scale = 3.56
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "folio_stalker":
        a = {"front": 0, "side": 2.266, "rear": 3.836, "combat": 1.163}[name]
        c.data.ortho_scale = 3.343
        p = Vector((-0.124, 0.081, 1.106))
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.194 if name != "combat" else 0.362))
            * 3
        )
    if path.name == "chantry_threadworm":
        a, z = {
            "front": (-0.61, 0.386),
            "side": (1.57, 0.336),
            "rear": (3.66, 0.547),
            "combat": (0.783, 0.687),
        }[name]
        p = Vector((0.035, 0.182, 0.445))
        c.data.ortho_scale = 3.47
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "pew_rail_ram":
        a, z = {
            "front": (0.58, 0.181),
            "side": (1.57, 0.161),
            "rear": (3.39, 0.216),
            "combat": (-0.701, 0.234),
        }[name]
        p = Vector((0, -0.097, 1.018))
        c.data.ortho_scale = 3.03
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "cloister_burrower":
        a = {"front": 0.735, "side": 1.57, "rear": 3.31, "combat": -0.85}[name]
        p = Vector((0, -0.065, 0.516))
        c.data.ortho_scale = {
            "front": 2.23,
            "side": 2.46,
            "rear": 1.67,
            "combat": 2.27,
        }[name]
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.246 if name != "combat" else 0.39))
            * 3
        )
    if path.name == "margin_nibbler":
        a = {"front": -0.614, "side": -1.57, "rear": 3.396, "combat": 0.79}[name]
        p = Vector((-0.085, -0.092, 0.457))
        c.data.ortho_scale = {
            "front": 1.858,
            "side": 1.995,
            "rear": 1.526,
            "combat": 1.984,
        }[name]
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.206 if name != "combat" else 0.44))
            * 3
        )
    if path.name == "organ_pipe_viper":
        a = {"front": 0.895, "side": 1.57, "rear": 3.36, "combat": -0.78}[name]
        z = {"front": 0.219, "side": 0.182, "rear": 0.277, "combat": 0.26}[name]
        p = Vector((0, 0, 0.946))
        c.data.ortho_scale = 2.73
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "ventwing_rook":
        a = {"front": 0.931, "side": 1.57, "rear": 3.14, "combat": -0.81}[name]
        z = {"front": 0.156, "side": 0.133, "rear": 0.167, "combat": 0.238}[name]
        p = Vector((0, 0.042, 0.619))
        c.data.ortho_scale = 1.734
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "crucible_scuttler":
        a = {"front": 0, "side": 1.226, "rear": 2.866, "combat": -0.742}[name]
        p = Vector((0, -0.043, 0.56))
        c.data.ortho_scale = 2.646
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.194 if name != "combat" else 0.362))
            * 3
        )
    if path.name == "ash_ladle_golem":
        a = {"front": 0, "side": 1.85, "rear": 3.547, "combat": -0.318}[name]
        p = Vector((0.152, -0.128, 1.632))
        c.data.ortho_scale = 3.727
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.194 if name != "combat" else 0.362))
            * 3
        )
    if path.name == "cinder_sieve_worm":
        a = {"front": -0.361, "side": 1.57, "rear": 3.496, "combat": -0.962}[name]
        z = {"front": 0.151, "side": 0.084, "rear": 0.24, "combat": 0.417}[name]
        p = Vector((-0.292, 0.06, 1.21))
        c.data.ortho_scale = 3.209
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "frit_skimmer":
        a = {"front": 0.363, "side": 1.57, "rear": 3.394, "combat": -0.903}[name]
        z = {"front": 0.221, "side": 0.103, "rear": 0.429, "combat": 0.48}[name]
        p = Vector((0.075, 0.129, 0.443))
        c.data.ortho_scale = {
            "front": 2.292,
            "side": 2.902,
            "rear": 2.304,
            "combat": 2.928,
        }[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "kilnwhistle_runner":
        a = {"front": 0.85, "side": 1.57, "rear": 2.96, "combat": -0.741}[name]
        z = {"front": 0.145, "side": 0.113, "rear": 0.152, "combat": 0.219}[name]
        p = Vector((0, -0.031, 1.022))
        c.data.ortho_scale = 2.87
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "glaze_needle":
        a = {"front": -0.683, "side": 0.821, "rear": 2.311, "combat": 0.052}[name]
        c.data.ortho_scale = 3.165
        p = Vector((0.167, 0.131, 0.685))
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.194 if name != "combat" else 0.362))
            * 3
        )
    if path.name == "crust_stepper":
        a = {"front": 1.082, "side": -0.547, "rear": 4.42, "combat": 0.252}[name]
        c.data.ortho_scale = 3.314
        p = Vector((0.074, -0.052, 1.242))
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.194 if name != "combat" else 0.362))
            * 3
        )
    if path.name == "dune_flask_beetle":
        a = {"front": 0.098, "side": 1.399, "rear": 3.358, "combat": -0.654}[name]
        c.data.ortho_scale = 3.31 if name == "combat" else 2.844
        p = Vector((0, -0.116, 0.56))
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.384 if name == "combat" else 0.185))
            * 3
        )
    if path.name == "whitepan_viper":
        a, z = {
            "front": (-0.752, 0.284),
            "side": (1.43, 0.238),
            "rear": (3.392, 0.353),
            "combat": (0.511, 0.218),
        }[name]
        c.data.ortho_scale = 2.551
        p = Vector((0, 0, 0.856))
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "sunsplit_glider":
        a = {"front": 0.215, "side": -0.602, "rear": -2.398, "combat": 1.419}[name]
        z = {"front": -0.193, "side": 0.657, "rear": 0.913, "combat": 0.418}[name]
        c.data.ortho_scale = 3.824 if name != "side" else 4.043
        p = Vector((-0.224, 0.253, 0.851))
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "rattle_husk":
        a = {"front": 0.292, "side": 1.431, "rear": 3.433, "combat": -0.694}[name]
        c.data.ortho_scale = {
            "front": 2.91,
            "side": 3.53,
            "rear": 3.01,
            "combat": 3.792,
        }[name]
        p = Vector((0, -0.323, 1.01))
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.374 if name == "combat" else 0.187))
            * 3
        )
    if path.name == "drywell_skink":
        a, z = {
            "front": (0.781, 0.22),
            "side": (1.57, 0.17),
            "rear": (-2.917, 0.294),
            "combat": (-0.612, 0.205),
        }[name]
        c.data.ortho_scale = 2.656 if name == "rear" else 3.11
        p = Vector((0, 0.173, 0.719))
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "oasis_blister":
        a, z = {
            "front": (0.667, 0.22),
            "side": (1.57, 0.17),
            "rear": (3.313, 0.294),
            "combat": (-0.612, 0.205),
        }[name]
        c.data.ortho_scale = 3.17
        p = Vector((0, 0, 0.729))
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "salt_lather_jackal":
        c.data.ortho_scale = 3.258
        p = Vector((-0.042, 0.044, 1.03))
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.194 if name != "combat" else 0.362))
            * 3
        )
    if path.name == "thirst_wicker":
        a = {"front": 0.223, "side": 1.571, "rear": 3.37, "combat": -0.651}[name]
        c.data.ortho_scale = 3.04
        p = Vector((0, -0.058, 1.343))
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.082)) * 3
    if path.name == "gnomon_stalker":
        a, z = {
            "front": (0.771, 0.19),
            "side": (1.57, 0.161),
            "rear": (3.29, 0.16),
            "combat": (-0.654, 0.18),
        }[name]
        c.data.ortho_scale = 3.41
        p = Vector((0, -0.051, 1.108))
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "brina_shoal":
        p = Vector((0.073, -0.119, 0.94))
        c.data.ortho_scale = 2.135
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.104)) * 3
    if path.name == "keel_cat":
        a = {"front": 0.713, "side": 1.57, "rear": 3.973, "combat": -0.867}[name]
        p = Vector((0.325, 0.135, 0.795))
        c.data.ortho_scale = 3.156
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.171)) * 3
    if path.name == "sae_dune":
        a += 0.611
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.064)) * 3
    if path.name == "spur_shell_hound":
        p = Vector((0, 0, 1.03))
        c.data.ortho_scale = 3.12
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.187)) * 3
    if path.name == "tide_tassel":
        a, z = {
            "front": (0.647, -0.087),
            "side": (1.57, 0.166),
            "rear": (3.33, 0.037),
            "combat": (-0.671, 0.227),
        }[name]
        c.data.ortho_scale = 2.79
        p = Vector((0, 0, 1.179))
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "hetty_greyfin":
        p = Vector((0.22, -0.228, 0.904))
        c.data.ortho_scale = 2.13
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.12)) * 3
    if path.name == "faye_lorn":
        a += 0.593
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.064)) * 3
    if path.name == "shoreline_auger":
        a = {"front": 0.713, "side": 1.57, "rear": 3.973, "combat": -0.867}[name]
        p = Vector((0, 0.071, 0.461))
        c.data.ortho_scale = 3.73
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.364)) * 3
    if path.name == "paddlejaw_diver":
        p = Vector((-0.042, 0.044, 0.616))
        c.data.ortho_scale = 3.29 if name == "combat" else 3.086
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.193)) * 3
    if path.name == "kelp_cloak_crane":
        a, z = {
            "front": (0.944, 0.119),
            "side": (1.57, 0.139),
            "rear": (3.69, 0.114),
            "combat": (-0.731, 0.166),
        }[name]
        c.data.ortho_scale = 3.08
        p = Vector((0, 0.02, 1.13))
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "vaila_dray":
        p = Vector((0.06, -0.389, 0.953))
        c.data.ortho_scale = 2.09
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.137)) * 3
    if path.name == "kito_varn":
        p = Vector((0.109, -0.323, 0.949))
        c.data.ortho_scale = 2.12
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.137)) * 3
    if path.name == "marnie_bale":
        a -= 0.663
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.064)) * 3
    if path.name == "rip_current_eel":
        a = {"front": 0.713, "side": 1.57, "rear": 3.973, "combat": -0.867}[name]
        p = Vector((0, 0.062, 0.461))
        c.data.ortho_scale = 4.07
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.571)) * 3
    if path.name == "surf_scraper":
        a, z = {
            "front": (0.537, 0.684),
            "side": (1.47, 0.471),
            "rear": (3.39, 0.72),
            "combat": (-0.633, 0.413),
        }[name]
        p = Vector((0, 0.27, 0.27))
        c.data.ortho_scale = 3.94
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "shingle_snatcher":
        p = Vector((0.116, -0.132, 0.58))
        c.data.ortho_scale = 3.347
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.261)) * 3
    if path.name == "brineglass_limpet":
        a, z = {
            "front": (1.006, 0.249),
            "side": (1.57, 0.196),
            "rear": (3.395, 0.304),
            "combat": (-0.638, 0.197),
        }[name]
        p = Vector((0, -0.078, 0.678))
        c.data.ortho_scale = 2.71
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "tess_drail":
        a -= 0.681
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.064)) * 3
    if path.name == "docklamp_mosquito":
        p = Vector((0, 0.104, 0.854))
        c.data.ortho_scale = 2.96
        a, z = {
            "front": (0.843, 0.21),
            "side": (1.57, 0.206),
            "rear": (3.361, 0.192),
            "combat": (-0.644, 0.175),
        }[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "ballast_brawler":
        p = Vector((0, 0.034, 1.32))
        c.data.ortho_scale = 3.35
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.138)) * 3
    if path.name == "rope_rat_kinglet":
        a, z = {
            "front": (0.773, 0.237),
            "side": (1.57, 0.276),
            "rear": (3.78, 0.388),
            "combat": (-0.849, 0.347),
        }[name]
        p = Vector((0.197, 0, 0.577))
        c.data.ortho_scale = 3.36
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "wenna_slip":
        a += 0.611
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.064)) * 3
    if path.name == "coil_sail_adder":
        p = Vector((0, 0.061, 0.966))
        c.data.ortho_scale = 2.65
        a, z = {
            "front": (0.637, 0.187),
            "side": (1.57, 0.17),
            "rear": (3.311, 0.202),
            "combat": (-0.588, 0.154),
        }[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "chainclaw_lobster":
        p = Vector((0.012, 0.023, 0.648))
        c.data.ortho_scale = 3.69
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.254)) * 3
    if path.name == "bilge_glutton":
        p = Vector((0, -0.058, 0.825))
        c.data.ortho_scale = 3.34
        a = {"front": 0.713, "side": 1.57, "rear": 3.973, "combat": -0.867}[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.272)) * 3
    if path.name == "solvi_reel":
        a += 1.09956
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.064)) * 3
    if path.name == "viko_plank":
        a -= 0.628
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.064)) * 3
    if path.name == "slipway_gull":
        p = Vector((0, 0.021, 0.818))
        c.data.ortho_scale = 2.38
        a, z = {
            "front": (0.777, 0.361),
            "side": (1.57, 0.287),
            "rear": (3.31, 0.142),
            "combat": (-0.588, 0.196),
        }[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "pulley_widow":
        p = Vector((0, 0.018, 0.939))
        c.data.ortho_scale = 3.747
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.178)) * 3
    if path.name == "hull_rasp":
        p = Vector((0, 0, 0.546))
        c.data.ortho_scale = 3.114
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.277)) * 3
    if path.name == "foghorn_wailer":
        p = Vector((-0.16, 0.332, 1.634))
        c.data.ortho_scale = 3.86
        a = {"front": 0.713, "side": 1.57, "rear": 3.973, "combat": -0.867}[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.076)) * 3
    if path.name == "bell_warden":
        p = Vector((0, 0, 0.518))
        c.data.ortho_scale = 1.19
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.17 if name == "combat" else 0.06)) * 3
    if path.name == "sana_blot":
        aim, span, offset = {
            "front": ((0.012, -0.247, 0.948), 2.15, (0.6, -3, 0.35)),
            "side": ((0.06, -0.632, 0.941), 2.64, (3, -0.33, 0.38)),
            "rear": ((0.019, -0.248, 0.934), 2.49, (-0.561, 3, 0.33)),
            "combat": ((0.447, -0.385, 0.921), 2.4, (-1.83, -2.6, 0.38)),
        }[name]
        p = Vector(aim)
        c.data.ortho_scale = span
        c.location = p + Vector(offset)
    if path.name == "pia_loam":
        a += 0.715585
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.064)) * 3
    if path.name == "grate_shadow":
        p = Vector((0, 0.015, 0.568))
        c.data.ortho_scale = 2.29
        a = {"front": 0.442, "side": 1.57, "rear": 3.563, "combat": -0.728}[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.158)) * 3
    if path.name == "mortar_slug":
        p = Vector((0, 0.006, 0.782))
        c.data.ortho_scale = 2.89
        a, z = {
            "front": (0.777, 0.209),
            "side": (1.57, 0.171),
            "rear": (3.31, 0.283),
            "combat": (-0.588, 0.201),
        }[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "copper_pipe_crawler":
        p = Vector((-0.102, -0.099, 0.393))
        c.data.ortho_scale = 4.113
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.558)) * 3
    if path.name == "threadbare_mouser":
        p = Vector((0, 0.018, 0.594))
        c.data.ortho_scale = 2.64
        a = {"front": 0.693, "side": 1.57, "rear": 3.563, "combat": -0.728}[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.158)) * 3
    if path.name == "mildew_lantern":
        p = Vector((0, 0, 1.31))
        c.data.ortho_scale = 2.82
        a, z = {
            "front": (0.777, 0.183),
            "side": (1.57, 0.168),
            "rear": (3.31, 0.135),
            "combat": (-0.588, 0.131),
        }[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "sump_jaw":
        a = {"front": 0.237, "side": 2.443, "rear": 4.286, "combat": 1.654}[name]
        p = Vector((0.082, -0.075, 0.61))
        c.data.ortho_scale = 4.927
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.268)) * 3
    if path.name == "brick_dust_borer":
        p = Vector((0.376, 0.101, 0.528))
        c.data.ortho_scale = 4.14
        a = {"front": 0.816, "side": 1.57, "rear": 3.563, "combat": -0.552}[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.441)) * 3
    if path.name == "slate_vein_skitter":
        p = Vector((0.225, 0.164, 0.644))
        c.data.ortho_scale = 3.155
        a, z = {
            "front": (0.794, 0.181),
            "side": (1.57, 0.217),
            "rear": (3.31, 0.411),
            "combat": (-0.619, 0.187),
        }[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name in ("understep_flitter", "floodchain_haunt"):
        p, span, z = (
            ((0, 0, 1.081), 3.61, 0.138)
            if path.name == "understep_flitter"
            else ((0.026, -0.036, 1.133), 3.14, 0.174)
        )
        p = Vector(p)
        c.data.ortho_scale = span
        a = {"front": 0.693, "side": 1.57, "rear": 3.563, "combat": -0.728}[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name in ("rut_antler", "wheelcap_weevil"):
        p, span, z = (
            ((0.112, -0.074, 1.155), 2.88, 0.104)
            if path.name == "rut_antler"
            else ((-0.113, -0.089, 0.54), 3.073, 0.283)
        )
        p = Vector(p)
        c.data.ortho_scale = span
        a = {"front": 0.574, "side": 1.57, "rear": 3.563, "combat": -0.728}[name]
        if path.name == "wheelcap_weevil":
            a = {"front": -0.355, "side": 0.733, "rear": 2.511, "combat": -1.553}[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "axle_crook":
        p = Vector((0.214, -0.223, 0.821) if name == "combat" else (0, -0.074, 0.792))
        c.data.ortho_scale = 4.22 if name == "combat" else 3.296
        a, z = {
            "front": (0.777, 0.211),
            "side": (1.57, 0.17),
            "rear": (2.974, 0.233),
            "combat": (0.676, 0.309),
        }[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "thistle_charger":
        p = Vector((0, -0.466, 0.93) if name == "combat" else (0, -0.091, 0.949))
        c.data.ortho_scale = 4.067 if name == "combat" else 2.938
        a, z = {
            "front": (0.595, 0.175),
            "side": (1.57, 0.16),
            "rear": (2.97, 0.255),
            "combat": (0.924, 0.203),
        }[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "milepost_mimic":
        p = Vector((0.064, -0.067, 1.477))
        c.data.ortho_scale = 3.883
        a = {"front": 0.574, "side": 1.57, "rear": 3.563, "combat": -0.728}[name]
        if path.name == "gravel_fan_moth":
            a = {"front": 0.973, "side": 1.57, "rear": 3.243, "combat": -0.728}[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.129)) * 3
    if path.name == "road_ribbon_serpent":
        p = Vector((0, 0, 0.798))
        c.data.ortho_scale = 2.492
        a = {"front": 0.574, "side": 1.57, "rear": 3.563, "combat": -0.728}[name]
        if path.name == "gravel_fan_moth":
            a = {"front": 0.973, "side": 1.57, "rear": 3.243, "combat": -0.728}[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.241)) * 3
    if path.name == "cartshade_harrier":
        p = Vector((0.221, -0.134, 1.047) if name == "combat" else (0, 0.109, 1.021))
        c.data.ortho_scale = 4.479 if name == "combat" else 3.647
        a, z = {
            "front": (0.777, 0.211),
            "side": (1.57, 0.17),
            "rear": (2.974, 0.255),
            "combat": (0.891, 0.292),
        }[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "saddleburr_clinger":
        p = Vector((0, 0, 0.645))
        c.data.ortho_scale = 2.884
        a = {"front": 0.574, "side": 1.57, "rear": 3.563, "combat": -0.728}[name]
        if path.name == "gravel_fan_moth":
            a = {"front": 0.973, "side": 1.57, "rear": 3.243, "combat": -0.728}[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.179)) * 3
    if path.name == "gravel_fan_moth":
        p = Vector((0, 0.16, 0.626))
        c.data.ortho_scale = 3.658
        a = {"front": 0.574, "side": 1.57, "rear": 3.563, "combat": -0.728}[name]
        if path.name == "gravel_fan_moth":
            a = {"front": 0.973, "side": 1.57, "rear": 3.243, "combat": -0.728}[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.275)) * 3
    if path.name == "wayside_shoveller":
        p = Vector((0.092, -0.094, 0.705))
        c.data.ortho_scale = 3.43
        a = {"front": 0.574, "side": 1.57, "rear": 3.563, "combat": -0.728}[name]
        if path.name == "gravel_fan_moth":
            a = {"front": 0.973, "side": 1.57, "rear": 3.243, "combat": -0.728}[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.211)) * 3
    if path.name == "mirror_beetle":
        p = Vector((0, -0.466, 0.581) if name == "combat" else (0, -0.074, 0.633))
        c.data.ortho_scale = 4.23 if name == "combat" else 3.573
        a, z = {
            "front": (-0.777, 0.529),
            "side": (1.57, 0.274),
            "rear": (2.941, 0.568),
            "combat": (-0.822, 0.518),
        }[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "lacquer_centipede":
        p = Vector((-0.12, -0.16, 0.24))
        c.data.ortho_scale = (
            3.94 if name == "front" else 4.86 if name in ("combat", "side") else 4.18
        )
        a = {"front": 0, "side": 0.908, "rear": 2.745, "combat": -1.46}[name]
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.68 if name != "combat" else 0.798))
            * 3
        )
    if path.name == "hearthworm":
        a = {"front": -0.289, "side": 0.716, "rear": 2.955, "combat": -1.79}[name]
        c.data.ortho_scale = (
            4.76 if name == "front" else 5.81 if name == "side" else 5.29
        )
        p = Vector((0.475, 0.32, 0.851))
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.205 if name != "combat" else 0.621))
            * 3
        )
    if path.name == "maud_trefoil":
        p = Vector((0, -0.507, 0.925) if name == "combat" else (0, -0.074, 0.914))
        c.data.ortho_scale = 2.179 if name == "combat" else 2.075
        a, z = {
            "front": (-0.423, 0.142),
            "side": (1.57, 0.107),
            "rear": (2.865, 0.102),
            "combat": (-0.765, 0.177),
        }[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "romi_hay" and name == "combat":
        c.data.ortho_scale *= 1.24
    if path.name == "kiln_thrall":
        a = {"front": 0, "side": 1.188, "rear": 2.819, "combat": 0.528}[name]
        c.data.ortho_scale = 2.842
        p = Vector((-0.048, -0.053, 1.253))
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.094 if name != "combat" else 0.273))
            * 3
        )
    if path.name == "plaster_finch":
        p = Vector((0, -0.426, 0.671) if name == "combat" else (0, -0.087, 0.662))
        c.data.ortho_scale = 2.814 if name == "combat" else 2.674
        a, z = {
            "front": (-0.922, 0.192),
            "side": (1.57, 0.203),
            "rear": (2.862, 0.472),
            "combat": (-0.757, 0.272),
        }[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "vathriel":
        p = Vector((0.054, -0.176, 1.739))
        c.data.ortho_scale = 4.27
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.119)) * 3
    if path.name == "tick_wren":
        p = Vector((0, 0.012, 0.512))
        c.data.ortho_scale = 2.227
        c.location = p + Vector(
            {
                "front": (0, -3, 0.12),
                "side": (3, 0, 0.09),
                "rear": (0, 3, 0.08),
                "combat": (-2.1, -3, 0.61),
            }[name]
        )
    if path.name == "sump_ox":
        a = {"front": 0, "side": 2.077, "rear": 3.721, "combat": 1.148}[name]
        c.data.ortho_scale = 4.43
        p = Vector((0, 0.018, 1.21))
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.175 if name != "combat" else 0.443))
            * 3
        )
    if path.name == "winding_hare":
        c.data.ortho_scale = 2.485
        p = Vector((0, -0.112, 1.083))
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.066 if name != "combat" else 0.26))
            * 3
        )
    if path.name == "mist_hare":
        p = Vector((0, -0.535, 0.811) if name == "combat" else (0, 0.172, 0.754))
        c.data.ortho_scale = 3.241 if name == "combat" else 2.985
        a, z = {
            "front": (-1.022, 0.466),
            "side": (1.57, 0.203),
            "rear": (2.842, 0.598),
            "combat": (-0.757, 0.486),
        }[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "mother_ossua":
        p = Vector((-0.112, -0.661, 1.263))
        c.data.ortho_scale = 3.08
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.137)) * 3
    if path.name == "vellum_tortoise":
        p = Vector((0.06, -0.201, 0.645))
        c.data.ortho_scale = 3.107
        if name == "combat":
            a = 0.961
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.168)) * 3
    if path.name == "paten_tortoise":
        p = Vector((0, -0.371, 0.813) if name == "combat" else (0, -0.084, 0.862))
        c.data.ortho_scale = 3.364 if name == "combat" else 3.073
        a, z = {
            "front": (-0.816, 0.506),
            "side": (1.57, 0.294),
            "rear": (2.842, 0.565),
            "combat": (-0.757, 0.339),
        }[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "mother_of_reeds":
        p = Vector((-0.022, -0.04, 1.419))
        c.data.ortho_scale = 3.18
        a = {"front": 0, "side": 1.257, "rear": 2.878, "combat": -0.961}[name]
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.069 if name != "combat" else 0.236))
            * 3
        )
    if path.name == "writ_stag":
        p = Vector((0.157, -0.172, 1.692))
        c.data.ortho_scale = 4.386
        a = {"front": 0, "side": 2.339, "rear": 3.91, "combat": 1.071}[name]
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.101 if name != "combat" else 0.44))
            * 3
        )
    if path.name == "shade_kite":
        p = Vector(
            (-0.186, 0.168, 1.525)
            if name == "combat"
            else (0, 0.737 if name == "side" else 0.367, 1.155)
        )
        a, z, c.data.ortho_scale = {
            "front": (-0.445, 0.23, 5.633),
            "side": (1.249, -0.057, 4.566),
            "rear": (2.64, 0.732, 5.856),
            "combat": (-0.902, 0.351, 5.583),
        }[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "veksa_nine_masks":
        p = Vector((0.127, -0.398, 1.578))
        c.data.ortho_scale = 3.6
        c.location = p + Vector((math.sin(a), -math.cos(a), 0.119)) * 3
    if path.name == "hush_ape":
        p = Vector((0, -0.22, 1.126))
        c.data.ortho_scale = 2.652
        c.location = p + Vector(
            {
                "front": (0, -3, 0.12),
                "side": (3, 0, 0.09),
                "rear": (0, 3, 0.08),
                "combat": (-2.1, -3, 0.61),
            }[name]
        )
    if path.name == "the_long_father":
        p = Vector((-0.002, -0.307, 1.837) if name == "combat" else (0, 0, 1.885))
        c.data.ortho_scale = 4.39
        c.location = p + Vector(
            {
                "front": (0.32, -3, 0.1),
                "side": (-3, -1, 0.46),
                "rear": (0, 3, 0.36),
                "combat": (-1.83, -2.6, 0.38),
            }[name]
        )
    if path.name == "falsewater_camel":
        p = Vector((0.132, -0.059, 1.604))
        c.data.ortho_scale = 4.806
        a = {"front": 0, "side": 2.688, "rear": 3.877, "combat": 0.447}[name]
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.193 if name != "combat" else 0.511))
            * 3
        )
    if path.name == "gilt_lamprey":
        p = Vector((0.045, -0.545, 1.061) if name == "combat" else (0, -0.021, 0.956))
        c.data.ortho_scale = 3.854 if name == "combat" else 3.166
        a, z = {
            "front": (-0.419, 0.457),
            "side": (1.57, 0.294),
            "rear": (2.842, 0.565),
            "combat": (-0.859, 0.379),
        }[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "grainshell":
        p = Vector((0.105, -0.073, 0.543))
        c.data.ortho_scale = 1.782
        a = {"front": 0, "side": 2.531, "rear": 3.645, "combat": 0.493}[name]
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.088 if name != "combat" else 0.393))
            * 3
        )
    if path.name == "drowned_deacon":
        p = Vector(
            {
                "front": (0.126, 0.102, 1.238),
                "side": (0.028, 0.416, 1.233),
                "rear": (0.13, 0.1, 1.181),
                "combat": (0.027, -0.376, 1.49),
            }[name]
        )
        c.data.ortho_scale = 3.056 if name == "combat" else 2.594
        a, z = {
            "front": (-0.180, 0.113),
            "side": (1.467, 0.085),
            "rear": (2.971, 0.186),
            "combat": (-0.815, 0.272),
        }[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "vessa_spurway":
        p = Vector((-0.038, -0.064, 1.328))
        c.data.ortho_scale = 2.976
        a = {"front": 0, "side": 1.379, "rear": 2.95, "combat": -0.816}[name]
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.059 if name != "combat" else 0.379))
            * 3
        )
    if path.name == "halon_breck":
        p = Vector((-0.148, -0.079, 0.877) if name == "combat" else (0, 0, 0.91))
        c.data.ortho_scale = 2.12
        c.location = p + Vector(
            {
                "front": (0.32, -3, 0.1),
                "side": (-3, -1, 0.46),
                "rear": (0, 3, 0.36),
                "combat": (-1.83, -2.6, 0.38),
            }[name]
        )
    if path.name == "abbot_of_exact_words":
        p = Vector(
            {
                "front": (0.016, 0.032, 1.158),
                "side": (0.019, 0.025, 1.154),
                "rear": (0.034, 0.033, 1.166),
                "combat": (0.128, -0.619, 1.329),
            }[name]
        )
        c.data.ortho_scale = 2.804 if name == "combat" else 2.774
        a, z = {
            "front": (-0.180, 0.113),
            "side": (1.467, 0.085),
            "rear": (2.971, 0.186),
            "combat": (-0.815, 0.344),
        }[name]
        c.location = p + Vector((math.sin(a), -math.cos(a), z)) * 3
    if path.name == "oathless_scion":
        p = Vector((-0.023, -0.209, 0.955) if name == "combat" else (0, 0, 0.956))
        c.data.ortho_scale = 2.41
        c.location = p + Vector(
            {
                "front": (0.32, -3, 0.1),
                "side": (-3, -1, 0.46),
                "rear": (0, 3, 0.36),
                "combat": (-1.83, -2.6, 0.38),
            }[name]
        )
    if path.name == "starved_seer":
        a = {"front": 0, "side": 1.745, "rear": 3.315, "combat": -0.515}[name]
        c.data.ortho_scale = 2.615
        p = Vector((-0.033, -0.041, 1.142))
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.026 if name != "combat" else 0.296))
            * 3
        )
    if path.name == "pritch_glass":
        p = Vector(
            {
                "front": (-0.063, 0.032, 0.953),
                "side": (0.019, 0.025, 0.951),
                "rear": (0.034, 0.033, 0.97),
                "combat": (0.02, 0.01, 0.965),
            }[name]
        )
        c.data.ortho_scale = 2.219
        c.location = p + Vector(
            {
                "front": (-0.547, -3, 0.346),
                "side": (3, -0.314, 0.257),
                "rear": (0.516, 3, 0.574),
                "combat": (1.64, -3, 0.777),
            }[name]
        )
    if path.name == "vellin_the_unwritten":
        p = Vector((0, -0.031, 0.98))
        c.data.ortho_scale = 2.24
        c.location = p + Vector(
            {
                "front": (0, -3, 0.12),
                "side": (3, 0, 0.09),
                "rear": (0, 3, 0.08),
                "combat": (-2.1, -3, 0.61),
            }[name]
        )
    if path.name == "dripping_marten":
        p = Vector((0.154, 0.048, 0.552))
        c.data.ortho_scale = 2.427
        a = {"front": 0, "side": -1.19, "rear": 3.256, "combat": -0.567}[name]
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.296 if name == "combat" else 0.078))
            * 3
        )
    if path.name == "bel_surn":
        p = Vector((0, -0.04, 0.942))
        c.data.ortho_scale = 2.113
        a = {"front": 0.04, "side": 1.54, "rear": 3.22, "combat": -0.63}[name]
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.056 if name != "combat" else 0.11))
            * 3
        )
    if path.name == "hobb_marr_shade_driver":
        p = Vector((0.156, -0.466, 0.876) if name == "combat" else (0, -0.34, 0.894))
        c.data.ortho_scale = 2.22
        c.location = p + Vector(
            {
                "front": (0.12, -3, 0.1),
                "side": (3, -0.48, 0.36),
                "rear": (0, 3, 0.36),
                "combat": (-2.9, -2, 0.41),
            }[name]
        )
    if path.name == "minn_ash_public_route_witness":
        a = {"front": 0, "side": -1.241, "rear": 3.381, "combat": -0.637}[name]
        c.data.ortho_scale = 2.754
        p = Vector((-0.319, -0.082, 1.129))
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.098 if name != "combat" else 0.296))
            * 3
        )
    if path.name == "ferry_pike":
        y, z, a, h, w = {
            "front": (0.029, 0.545, -0.66, 0.231, 2.561),
            "side": (0.031, 0.527, 1.467, 0.147, 3.151),
            "rear": (0.001, 0.523, 2.549, 0.252, 2.337),
            "combat": (0.025, 0.532, 0.85, 0.345, 2.846),
        }[name]
        p = Vector((0, y, z))
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "nabroth":
        p = Vector((0, -0.146, 1.304))
        c.data.ortho_scale = 3.076
        c.location = p + Vector(
            {
                "front": (0, -3, 0.12),
                "side": (3, 0, 0.09),
                "rear": (0, 3, 0.08),
                "combat": (1.55, -3, 0.4),
            }[name]
        )
    if path.name == "mara_wick":
        p = Vector((-0.024, 0.064, 1.293))
        c.data.ortho_scale = 3.082
        a = {"front": 0, "side": 1.906, "rear": 3.298, "combat": -0.518}[name]
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.296 if name == "combat" else 0.026))
            * 3
        )
    if path.name == "iolan_reed":
        p = Vector(
            {
                "front": (-0.049, 0.006, 1.05),
                "side": (-0.003, 0.008, 1.046),
                "rear": (-0.042, 0.007, 1.03),
                "combat": (0.301, -0.442, 1.033),
            }[name]
        )
        c.data.ortho_scale = 2.704 if name == "combat" else 2.37
        c.location = p + Vector(
            {
                "front": (-0.361, -3, 0.082),
                "side": (-3, -0.62, 0.27),
                "rear": (0.201, 3, 0.41),
                "combat": (-2.9, -2, 0.41),
            }[name]
        )
    if path.name == "torren_vale":
        (a, h), center = {
            "front": ((-0.18, 0.114), (-0.063, 0.032, 0.953)),
            "side": ((1.467, 0.085), (0.019, 0.025, 0.951)),
            "rear": ((2.971, 0.186), (0.034, 0.033, 0.97)),
            "combat": ((0.500, 0.223), (0.02, 0.01, 0.965)),
        }[name]
        p = Vector(center)
        c.data.ortho_scale = 2.219
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "arch_lumen_seraphel_orr":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.024, (0, 0.035, 1.34), 3.027),
                    (1.38, 0.057, (0, 0.035, 1.34), 3.027),
                    (3.14, 0.094, (0, 0.035, 1.34), 3.027),
                    (0.506, 0.19, (0, 0.035, 1.34), 3.027),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "saint_vespera_second_shadow":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.026, (-0.197, 0.085, 1.281), 3.022),
                    (1.117, 0.026, (-0.197, 0.085, 1.281), 3.022),
                    (2.884, 0.026, (-0.197, 0.085, 1.281), 3.022),
                    (-0.829, 0.296, (-0.197, 0.085, 1.281), 3.022),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "nerin_veil":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.209), 2.789),
                    (1.571, 0.03, (0, 0.021, 1.209), 2.789),
                    (3.142, 0.027, (0, 0.021, 1.209), 2.789),
                    (-0.611, 0.167, (0, 0.021, 1.209), 2.789),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "rasp_snail":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.084, 0.326, (0.03, -0.374, 0.68), 2.743),
                    (1.467, 0.147, (0, -0.319, 0.69), 3.027),
                    (2.56, 0.252, (0, -0.331, 0.663), 2.543),
                    (0.692, 0.307, (0, -0.321, 0.675), 2.661),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "sahr_the_red":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.045, (0.06, -0.05, 0.94), 2.135),
                    (1.56, 0.045, (0.06, -0.05, 0.94), 2.135),
                    (3.26, 0.045, (0.06, -0.05, 0.94), 2.135),
                    (-0.47, 0.12, (0.06, -0.05, 0.94), 2.135),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "drowned_nave":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.18, 0.113, (0, -0.024, 1.476), 3.354),
                    (1.467, 0.085, (0.03, -0.056, 1.454), 3.354),
                    (2.971, 0.186, (0, 0.062, 1.477), 3.354),
                    (0.5, 0.223, (0.063, -0.018, 1.477), 3.354),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "font_bearer":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.018, 0.097, (0, 0.083, 1.226), 2.821),
                    (1.536, 0.097, (0, 0.083, 1.226), 2.821),
                    (3.38, 0.097, (0, 0.083, 1.226), 2.821),
                    (-0.448, 0.236, (0, 0.083, 1.226), 2.821),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "dessa_mirel":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.026, (-0.082, -0.008, 1.109), 2.62),
                    (1.241, 0.026, (-0.082, -0.008, 1.109), 2.62),
                    (2.884, 0.026, (-0.082, -0.008, 1.109), 2.62),
                    (-0.829, 0.296, (-0.082, -0.008, 1.109), 2.62),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "maela_voss":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.127), 2.557),
                    (1.571, 0.03, (0, 0.021, 1.127), 2.557),
                    (3.142, 0.027, (0, 0.021, 1.127), 2.557),
                    (0.477, 0.133, (0, 0.021, 1.127), 2.557),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "choir_cicada":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.084, 0.326, (0.03, -0.033, 0.778), 2.671),
                    (1.467, 0.147, (0, -0.019, 0.713), 2.844),
                    (2.56, 0.252, (0, 0.031, 0.741), 2.536),
                    (0.692, 0.307, (0, -0.021, 0.74), 2.73),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "sister_orra":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.018, 0.097, (0, 0.064, 0.948), 2.185),
                    (1.536, 0.097, (0, 0.064, 0.948), 2.185),
                    (3.38, 0.097, (0, 0.064, 0.948), 2.185),
                    (-0.448, 0.153, (0, 0.064, 0.948), 2.185),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "edda_quill":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.026, (-0.028, -0.054, 1.102), 2.571),
                    (1.064, 0.026, (-0.028, -0.054, 1.102), 2.571),
                    (2.664, 0.026, (-0.028, -0.054, 1.102), 2.571),
                    (-0.987, 0.296, (-0.028, -0.054, 1.102), 2.571),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "alda_rime":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.131), 2.557),
                    (1.571, 0.03, (0, 0.021, 1.131), 2.557),
                    (3.142, 0.027, (0, 0.021, 1.131), 2.557),
                    (0.477, 0.119, (0, 0.021, 1.131), 2.557),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "oathstone_boar":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.084, 0.326, (0, -0.08, 0.812), 2.491),
                    (1.467, 0.147, (0, -0.09, 0.767), 3.817),
                    (2.56, 0.252, (0, 0.04, 0.713), 2.936),
                    (0.692, 0.307, (0, -0.085, 0.754), 3.106),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "pace_ox":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.084, 0.326, (0, -0.023, 1.137), 3.038),
                    (1.467, 0.147, (0, -0.09, 1.143), 3.623),
                    (2.56, 0.252, (0, 0.04, 1.129), 3.31),
                    (-0.692, 0.307, (0, -0.085, 1.127), 3.46),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "dilla_crimp":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.026, (0.173, 0.081, 1.231), 2.917),
                    (1.879, 0.026, (0.173, 0.081, 1.231), 2.917),
                    (3.359, 0.026, (0.173, 0.081, 1.231), 2.917),
                    (-0.748, 0.296, (0.173, 0.081, 1.231), 2.917),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "oris_clegg":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.189), 2.724),
                    (1.571, 0.03, (0, 0.021, 1.189), 2.724),
                    (3.142, 0.027, (0, 0.021, 1.189), 2.724),
                    (0.477, 0.119, (0, 0.021, 1.189), 2.724),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "knell_crab":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.116, 0.431, (0, -0.238, 0.658), 3.626),
                    (1.467, 0.147, (0, -0.429, 0.647), 3.461),
                    (2.56, 0.252, (0, -0.288, 0.68), 3.998),
                    (-0.498, 0.489, (0, -0.274, 0.641), 3.933),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "gorath_of_the_glove":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.018, 0.097, (0, -0.167, 0.923), 2.142),
                    (1.536, 0.097, (0, -0.167, 0.923), 2.142),
                    (3.38, 0.097, (0, -0.167, 0.923), 2.142),
                    (-0.448, 0.153, (0, -0.167, 0.923), 2.142),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "bram_caul":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.105), 2.557),
                    (1.571, 0.03, (0, 0.021, 1.105), 2.557),
                    (3.142, 0.027, (0, 0.021, 1.105), 2.557),
                    (0.477, 0.119, (0, 0.021, 1.105), 2.557),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "olan_vey":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.026, (0, -0.041, 1.106), 2.622),
                    (1.571, 0.026, (0, -0.041, 1.106), 2.622),
                    (3.141, 0.026, (0, -0.041, 1.106), 2.622),
                    (-0.749, 0.296, (0, -0.041, 1.106), 2.622),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "pail_newt":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-1.057, 0.158, (0, -0.075, 0.923), 3.32),
                    (0.09, 0.158, (0, -0.075, 0.923), 3.32),
                    (2.982, 0.158, (0, -0.075, 0.923), 3.32),
                    (0.811, 0.312, (0, -0.075, 0.923), 3.32),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "pall_courser":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.344, 0.191, (0, -0.023, 1.347), 3.536),
                    (-1.467, 0.147, (0, 0.31, 1.333), 4.273),
                    (2.56, 0.252, (0, 0.04, 1.33), 3.955),
                    (0.751, 0.19, (0, 0.005, 1.377), 4.173),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "tithe_sow":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.222, 0.399, (0, -0.111, 0.716), 2.289),
                    (1.467, 0.147, (0, -0.116, 0.733), 3.222),
                    (2.56, 0.252, (0, -0.064, 0.71), 2.933),
                    (-0.982, 0.299, (0, -0.098, 0.717), 3.096),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "grandmother_grell":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.574, 0.097, (0, 0.013, 0.929), 2.142),
                    (1.37, 0.097, (0, 0.013, 0.929), 2.142),
                    (3.38, 0.097, (0, 0.013, 0.929), 2.142),
                    (0.118, 0.153, (0, 0.013, 0.929), 2.142),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "avren_doss":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.067), 2.463),
                    (1.571, 0.03, (0, 0.021, 1.067), 2.463),
                    (3.142, 0.027, (0, 0.021, 1.067), 2.463),
                    (0.477, 0.119, (0, 0.021, 1.067), 2.463),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "bera_claymother":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.026, (0, 0.024, 1.112), 2.657),
                    (1.276, 0.026, (0, 0.024, 1.112), 2.657),
                    (2.92, 0.026, (0, 0.024, 1.112), 2.657),
                    (-0.883, 0.296, (0, 0.024, 1.112), 2.657),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "gloamfarer":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.096), 2.562),
                    (1.571, 0.03, (0, 0.021, 1.096), 2.562),
                    (3.142, 0.027, (0, 0.021, 1.096), 2.562),
                    (0.477, 0.119, (0, 0.021, 1.096), 2.562),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "mire_physicker":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.413, 0.026, (0, 0.024, 1.112), 2.657),
                    (1.81, 0.026, (0, 0.024, 1.112), 2.657),
                    (3.51, 0.026, (0, 0.024, 1.112), 2.657),
                    (-0.621, 0.296, (0, 0.024, 1.112), 2.657),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "grave_tithe_runner":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.067), 2.463),
                    (1.571, 0.03, (0, 0.021, 1.067), 2.463),
                    (3.142, 0.027, (0, 0.021, 1.067), 2.463),
                    (0.477, 0.119, (0, 0.021, 1.067), 2.463),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "cinder_mason":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.136, 0.026, (0, 0.024, 1.112), 2.657),
                    (1.326, 0.026, (0, 0.024, 1.112), 2.657),
                    (2.981, 0.026, (0, 0.024, 1.112), 2.657),
                    (-0.851, 0.296, (0, 0.024, 1.112), 2.657),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "pearl_lamprey":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.874, 0.158, (0, 0.372, 0.788), 3.614),
                    (-1.479, 0.158, (0, 0.372, 0.788), 3.614),
                    (2.771, 0.158, (0, 0.372, 0.788), 3.614),
                    (-0.419, 0.312, (0, 0.372, 0.788), 3.614),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "pearl_nautilus":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.361, 0.038, (0, -0.046, 1.114), 2.84),
                    (-1.467, 0.147, (0, 0.033, 1.092), 2.841),
                    (2.56, 0.252, (0, 0.04, 1.109), 2.83),
                    (1.095, 0.144, (0, 0.017, 1.131), 2.869),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "seam_eel":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.586, 0.046, (0, -0.046, 0.623), 1.669),
                    (-1.467, 0.147, (0, -0.083, 0.612), 1.678),
                    (2.095, 0.141, (0, -0.046, 0.639), 1.734),
                    (-1.026, 0.159, (0, -0.084, 0.631), 1.68),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "heth_ninefingers":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.508, 0.097, (0, -0.048, 0.934), 2.142),
                    (-1.394, 0.097, (0, -0.048, 0.934), 2.142),
                    (3.38, 0.097, (0, -0.048, 0.934), 2.142),
                    (-0.164, 0.153, (0, -0.048, 0.934), 2.142),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "thorn_poacher":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.067), 2.463),
                    (1.571, 0.03, (0, 0.021, 1.067), 2.463),
                    (3.142, 0.027, (0, 0.021, 1.067), 2.463),
                    (0.477, 0.119, (0, 0.021, 1.067), 2.463),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "fenn_joryn":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.079, 0.026, (0, 0.024, 1.112), 2.657),
                    (1.828, 0.026, (0, 0.024, 1.112), 2.657),
                    (3.516, 0.026, (0, 0.024, 1.112), 2.657),
                    (-0.548, 0.296, (0, 0.024, 1.112), 2.657),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "flue_lynx":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.3145, 0.0536, (0, -0.111, 0.968), 2.192),
                    (1.4665, 0.1482, (0, -0.014, 0.927), 2.739),
                    (2.5603, 0.258, (0, -0.064, 0.891), 2.577),
                    (-0.7363, 0.0981, (0, -0.098, 0.896), 2.595),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "avar_smoke":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.314, 0.097, (0, 0.019, 0.96), 2.34),
                    (-1.394, 0.097, (0, 0.019, 0.96), 2.34),
                    (3.38, 0.097, (0, 0.019, 0.96), 2.34),
                    (-0.425, 0.153, (0, 0.019, 0.96), 2.34),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "kett_sable":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.067), 2.463),
                    (1.571, 0.03, (0, 0.021, 1.067), 2.463),
                    (3.142, 0.027, (0, 0.021, 1.067), 2.463),
                    (0.477, 0.119, (0, 0.021, 1.067), 2.463),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "neris_thorn":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.067), 2.463),
                    (1.571, 0.03, (0, 0.021, 1.067), 2.463),
                    (3.142, 0.027, (0, 0.021, 1.067), 2.463),
                    (0.477, 0.119, (0, 0.021, 1.067), 2.463),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "gallows_peacock":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.0563, (0, 0.081, 1.399), 3.24),
                    (1.4665, 0.1482, (0, 0.066, 1.403), 3.27),
                    (2.5603, 0.258, (-0.382, 0.317, 1.375), 3.38),
                    (-0.5414, 0.255, (-0.387, 0.271, 1.397), 3.41),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "dol_veyra":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.018, 0.097, (0, 0.064, 0.948), 2.185),
                    (1.536, 0.097, (0, 0.064, 0.948), 2.185),
                    (3.38, 0.097, (0, 0.064, 0.948), 2.185),
                    (-0.448, 0.153, (0, 0.064, 0.948), 2.185),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "ysra_pell":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.067), 2.463),
                    (1.571, 0.03, (0, 0.021, 1.067), 2.463),
                    (3.142, 0.027, (0, 0.021, 1.067), 2.463),
                    (0.477, 0.119, (0, 0.021, 1.067), 2.463),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "nima_reed":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.067), 2.463),
                    (1.571, 0.03, (0, 0.021, 1.067), 2.463),
                    (3.142, 0.027, (0, 0.021, 1.067), 2.463),
                    (0.477, 0.119, (0, 0.021, 1.067), 2.463),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "snow_bellwether":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.303, 0.0735, (0, -0.091, 1.021), 2.36),
                    (1.4665, 0.1482, (0, -0.064, 1.008), 3.28),
                    (2.5603, 0.258, (0, -0.064, 1.008), 3.19),
                    (-0.5414, 0.2551, (0, -0.087, 0.999), 3.17),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "orrabas":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.128, 0.097, (0, 0.021, 1.11), 2.63),
                    (-1.451, 0.097, (0, 0.021, 1.11), 2.63),
                    (3.332, 0.097, (0, 0.021, 1.11), 2.63),
                    (-0.584, 0.153, (0, 0.021, 1.11), 2.63),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "cal_harrow":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.067), 2.463),
                    (1.571, 0.03, (0, 0.021, 1.067), 2.463),
                    (3.142, 0.027, (0, 0.021, 1.067), 2.463),
                    (0.477, 0.119, (0, 0.021, 1.067), 2.463),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "iva_pell":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.067), 2.463),
                    (1.571, 0.03, (0, 0.021, 1.067), 2.463),
                    (3.142, 0.027, (0, 0.021, 1.067), 2.463),
                    (0.477, 0.119, (0, 0.021, 1.067), 2.463),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "jamb_lizard":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.08, 0.65, (0.455, 0.62, 0.237), 3.6),
                    (1.397, 0.47, (0.455, 0.62, 0.237), 3.96),
                    (3.43, 0.95, (0.455, 0.62, 0.237), 3.6),
                    (-0.48, 1.37, (0.455, 0.62, 0.237), 3.6),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "the_lodger_in_brass":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.163, 0.097, (0, 0.017, 1.064), 2.44),
                    (-1.441, 0.097, (0, 0.017, 1.064), 2.44),
                    (3.423, 0.097, (0, 0.017, 1.064), 2.44),
                    (-0.419, 0.153, (0, 0.017, 1.064), 2.44),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "pall_mole":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.2172, 0.373, (0, -0.131, 0.531), 2.693),
                    (1.4102, 0.2465, (0, -0.176, 0.529), 3.41),
                    (2.5673, 0.4341, (0, -0.176, 0.529), 3.41),
                    (-0.469, 0.4285, (0, -0.207, 0.558), 3.044),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "vesca_shortcloth":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.104, 0.097, (0, -0.073, 1.069), 2.51),
                    (-1.408, 0.097, (0, -0.073, 1.069), 2.51),
                    (3.381, 0.097, (0, -0.073, 1.069), 2.51),
                    (-0.469, 0.153, (0, -0.073, 1.069), 2.51),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "tess_fen":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.067), 2.463),
                    (1.571, 0.03, (0, 0.021, 1.067), 2.463),
                    (3.142, 0.027, (0, 0.021, 1.067), 2.463),
                    (0.477, 0.119, (0, 0.021, 1.067), 2.463),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "roan_drel":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.067), 2.463),
                    (1.571, 0.03, (0, 0.021, 1.067), 2.463),
                    (3.142, 0.027, (0, 0.021, 1.067), 2.463),
                    (0.477, 0.119, (0, 0.021, 1.067), 2.463),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "brine_camel":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.3785, 0.0917, (0, -0.147, 1.233), 2.965),
                    (1.4787, 0.1962, (0, -0.102, 1.234), 3.307),
                    (2.6093, 0.2941, (0, -0.102, 1.234), 3.368),
                    (-0.5241, 0.2444, (0, -0.114, 1.211), 3.241),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "mardek_twice_paid":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.301, 0.097, (0, -0.018, 1.071), 2.49),
                    (1.361, 0.097, (0, -0.018, 1.071), 2.49),
                    (3.47, 0.097, (0, -0.018, 1.071), 2.49),
                    (0.432, 0.153, (0, -0.018, 1.071), 2.49),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "orik_senn":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.067), 2.463),
                    (1.571, 0.03, (0, 0.021, 1.067), 2.463),
                    (3.142, 0.027, (0, 0.021, 1.067), 2.463),
                    (0.477, 0.119, (0, 0.021, 1.067), 2.463),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "sava_quench":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.067), 2.463),
                    (1.571, 0.03, (0, 0.021, 1.067), 2.463),
                    (3.142, 0.027, (0, 0.021, 1.067), 2.463),
                    (0.477, 0.119, (0, 0.021, 1.067), 2.463),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "noon_shrike":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.3061, 0.2355, (0, -0.047, 1.174), 3.938),
                    (1.3356, 0.2097, (0, 0.254, 1.265), 3.54),
                    (2.7232, 0.311, (0, 0.254, 1.129), 3.971),
                    (-0.549, 0.3401, (0, -0.012, 1.137), 3.814),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "the_lord_of_the_minute":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.061, 0.097, (0, 0.002, 1.103), 2.53),
                    (1.308, 0.097, (0, 0.002, 1.103), 2.53),
                    (3.381, 0.097, (0, 0.002, 1.103), 2.53),
                    (0.49, 0.153, (0, 0.002, 1.103), 2.53),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "tarn_widow":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.067), 2.463),
                    (1.571, 0.03, (0, 0.021, 1.067), 2.463),
                    (3.142, 0.027, (0, 0.021, 1.067), 2.463),
                    (0.477, 0.119, (0, 0.021, 1.067), 2.463),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "mera_bolt":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.067), 2.463),
                    (1.571, 0.03, (0, 0.021, 1.067), 2.463),
                    (3.142, 0.027, (0, 0.021, 1.067), 2.463),
                    (0.477, 0.119, (0, 0.021, 1.067), 2.463),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "rut_hyena":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.4309, 0.1006, (0, -0.139, 0.773), 2.069),
                    (1.4983, 0.1243, (0, -0.121, 0.756), 2.887),
                    (2.6208, 0.2755, (0, -0.121, 0.756), 2.941),
                    (-0.5841, 0.2714, (0, -0.154, 0.76), 2.56),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "kethran":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.061, 0.097, (0, 0.002, 1.103), 2.53),
                    (1.308, 0.097, (0, 0.002, 1.103), 2.53),
                    (3.381, 0.097, (0, 0.002, 1.103), 2.53),
                    (0.49, 0.153, (0, 0.002, 1.103), 2.53),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "dain_coal":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.067), 2.583),
                    (1.571, 0.03, (0, 0.021, 1.067), 2.583),
                    (3.142, 0.027, (0, 0.021, 1.067), 2.583),
                    (0.477, 0.119, (0, 0.021, 1.067), 2.583),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "gatewarden_nhal":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.067), 2.583),
                    (1.571, 0.03, (0, 0.021, 1.067), 2.583),
                    (3.142, 0.027, (0, 0.021, 1.067), 2.583),
                    (0.477, 0.119, (0, 0.021, 1.067), 2.583),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "briar_ibex":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.3405, 0.1169, (0, -0.139, 1.196), 2.91),
                    (1.4222, 0.1694, (0, -0.051, 1.225), 3.128),
                    (2.6708, 0.2166, (0, -0.051, 1.225), 3.02),
                    (-0.5258, 0.2433, (0, -0.131, 1.182), 3.075),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "zaroth_the_gardener":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.061, 0.097, (0, 0.002, 1.103), 2.53),
                    (1.308, 0.097, (0, 0.002, 1.103), 2.53),
                    (3.381, 0.097, (0, 0.002, 1.103), 2.53),
                    (0.49, 0.153, (0, 0.002, 1.103), 2.53),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "moira_quiet":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.067), 2.463),
                    (1.571, 0.03, (0, 0.021, 1.067), 2.463),
                    (3.142, 0.027, (0, 0.021, 1.067), 2.463),
                    (0.477, 0.119, (0, 0.021, 1.067), 2.463),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "seln_clause":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.067), 2.463),
                    (1.571, 0.03, (0, 0.021, 1.067), 2.463),
                    (3.142, 0.027, (0, 0.021, 1.067), 2.463),
                    (0.477, 0.119, (0, 0.021, 1.067), 2.463),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "vellum_wolf":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.4663, 0.1652, (0, -0.083, 0.943), 2.621),
                    (1.4297, 0.2244, (0, -0.092, 0.929), 3.217),
                    (2.7372, 0.33, (0, -0.092, 0.929), 3.085),
                    (-0.5338, 0.3159, (0, -0.265, 0.887), 3.22),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "esh_of_the_last_amen":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.061, 0.097, (0, 0.002, 1.103), 2.53),
                    (1.308, 0.097, (0, 0.002, 1.103), 2.53),
                    (3.381, 0.097, (0, 0.002, 1.103), 2.53),
                    (0.49, 0.153, (0, 0.002, 1.103), 2.53),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "ferran_wheal":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.36315, 0.13105, (0, -0.067, 1.11), 2.525),
                    (-1.47872, 0.1693, (0, -0.143, 1.09), 2.56),
                    (2.8064, 0.23542, (0, -0.143, 1.09), 2.655),
                    (0.52309, 0.24232, (0, -0.075, 1.07), 2.613),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "nelle_latchford":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.061, 0.097, (0, 0.002, 1.103), 2.53),
                    (1.308, 0.097, (0, 0.002, 1.103), 2.53),
                    (3.381, 0.097, (0, 0.002, 1.103), 2.53),
                    (0.49, 0.153, (0, 0.002, 1.103), 2.53),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "brother_iven":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.067), 2.463),
                    (1.571, 0.03, (0, 0.021, 1.067), 2.463),
                    (3.142, 0.027, (0, 0.021, 1.067), 2.463),
                    (0.477, 0.119, (0, 0.021, 1.067), 2.463),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "aven_tongueless":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.067), 2.463),
                    (1.571, 0.03, (0, 0.021, 1.067), 2.463),
                    (3.142, 0.027, (0, 0.021, 1.067), 2.463),
                    (0.477, 0.119, (0, 0.021, 1.067), 2.463),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "winna_chett":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.38538, 0.16016, (0, -0.064, 0.99), 2.229),
                    (1.4903, 0.16979, (0, -0.087, 0.99), 2.259),
                    (-2.83856, 0.25906, (0, -0.087, 0.99), 2.285),
                    (-0.4061, 0.28676, (0, -0.082, 0.978), 2.316),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "batty_latchford":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.061, 0.097, (0, 0.002, 1.103), 2.53),
                    (1.308, 0.097, (0, 0.002, 1.103), 2.53),
                    (3.381, 0.097, (0, 0.002, 1.103), 2.53),
                    (0.49, 0.153, (0, 0.002, 1.103), 2.53),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "joric_loam":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.31965, 0.14517, (0.054, -0.052, 0.98), 2.264),
                    (1.45663, 0.13528, (0.042, -0.077, 0.98), 2.257),
                    (-2.77815, 0.19891, (0.042, -0.077, 0.98), 2.306),
                    (-0.44454, 0.2354, (0.05, -0.067, 0.968), 2.292),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "alma_fenning":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.061, 0.097, (0, 0.002, 1.103), 2.53),
                    (1.308, 0.097, (0, 0.002, 1.103), 2.53),
                    (3.381, 0.097, (0, 0.002, 1.103), 2.53),
                    (0.49, 0.153, (0, 0.002, 1.103), 2.53),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "griff_thatcham":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.34231, 0.16108, (0, -0.069, 0.949), 2.18),
                    (-1.43137, 0.15977, (0, -0.09, 0.949), 2.201),
                    (2.75736, 0.22003, (0, -0.09, 0.949), 2.274),
                    (0.40582, 0.24103, (0, -0.071, 0.952), 2.232),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "arda_ducket":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.061, 0.097, (0, 0.002, 1.103), 2.53),
                    (1.308, 0.097, (0, 0.002, 1.103), 2.53),
                    (3.381, 0.097, (0, 0.002, 1.103), 2.53),
                    (0.49, 0.153, (0, 0.002, 1.103), 2.53),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "noll_ducket":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.061, 0.097, (0, 0.002, 1.103), 2.53),
                    (1.308, 0.097, (0, 0.002, 1.103), 2.53),
                    (3.381, 0.097, (0, 0.002, 1.103), 2.53),
                    (0.49, 0.153, (0, 0.002, 1.103), 2.53),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "sarette_plash":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.061, 0.097, (0, 0.002, 1.103), 2.53),
                    (1.308, 0.097, (0, 0.002, 1.103), 2.53),
                    (3.381, 0.097, (0, 0.002, 1.103), 2.53),
                    (0.49, 0.153, (0, 0.002, 1.103), 2.53),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "hobb_yarroway":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.27, 0.106, (0, 0.021, 1.067), 2.407),
                    (1.42, 0.106, (0, 0.021, 1.067), 2.407),
                    (3.41, 0.106, (0, 0.021, 1.067), 2.407),
                    (-0.562, 0.139, (0, 0.021, 1.067), 2.407),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "isca_peat":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.061, 0.097, (0, 0.002, 1.103), 2.53),
                    (1.308, 0.097, (0, 0.002, 1.103), 2.53),
                    (3.381, 0.097, (0, 0.002, 1.103), 2.53),
                    (0.49, 0.153, (0, 0.002, 1.103), 2.53),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "kora_path":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.067), 2.583),
                    (1.571, 0.03, (0, 0.021, 1.067), 2.583),
                    (3.142, 0.027, (0, 0.021, 1.067), 2.583),
                    (0.477, 0.119, (0, 0.021, 1.067), 2.583),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "marn_upland":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.067), 2.583),
                    (1.571, 0.03, (0, 0.021, 1.067), 2.583),
                    (3.142, 0.027, (0, 0.021, 1.067), 2.583),
                    (0.477, 0.119, (0, 0.021, 1.067), 2.583),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "perris_hake":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.342, 0.161, (0, -0.071, 1.076), 2.332),
                    (-1.431, 0.16, (0, -0.071, 1.076), 2.373),
                    (2.758, 0.22, (0, -0.071, 1.076), 2.411),
                    (0.406, 0.242, (0, -0.071, 1.076), 2.394),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "etty_glasswick":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.342, 0.161, (0, -0.082, 1.11), 2.422),
                    (-1.431, 0.16, (0, -0.082, 1.148), 2.546),
                    (2.758, 0.22, (0, -0.082, 1.148), 2.567),
                    (0.406, 0.242, (0, -0.082, 1.076), 2.396),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "kaia_whet":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.061, 0.097, (0, 0.002, 1.103), 2.53),
                    (1.308, 0.097, (0, 0.002, 1.103), 2.53),
                    (3.381, 0.097, (0, 0.002, 1.103), 2.53),
                    (0.49, 0.153, (0, 0.002, 1.103), 2.53),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "brant_glasswick":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.046, (-0.058, 0, 1.07), 2.37),
                    (1.347, 0.092, (-0.01, -0.046, 1.07), 2.37),
                    (3.252, 0.084, (-0.047, -0.006, 1.074), 2.37),
                    (0.618, 0.14, (-0.062, -0.042, 1.064), 2.37),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "cairn_maggot":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.21, 0.18, (0.19, 0.03, 1.0), 2.91),
                    (1.53, 0.18, (0.19, 0.03, 1.0), 2.91),
                    (3.36, 0.18, (0.19, 0.03, 1.0), 2.91),
                    (-0.58, 0.18, (0.19, 0.03, 1.0), 3.2),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "censer_bat":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.02, (0, 0, 1.29), 4.62),
                    (1.26, 0.07, (0.085, 0.252, 1.34), 2.68),
                    (2.96, 0.168, (-0.069, 0.013, 1.32), 4.61),
                    (-0.85, 0.21, (-0.14, 0.16, 1.39), 3.34),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "netta_aster":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.04, (0, 0.021, 1.067), 2.463),
                    (1.571, 0.03, (0, 0.021, 1.067), 2.463),
                    (3.142, 0.027, (0, 0.021, 1.067), 2.463),
                    (0.477, 0.119, (0, 0.021, 1.067), 2.463),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "iri_north":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.342, 0.161, (0, -0.06, 1.086), 2.423),
                    (-1.431, 0.16, (0, -0.06, 1.086), 2.438),
                    (2.758, 0.22, (0, -0.06, 1.086), 2.411),
                    (0.406, 0.242, (0, -0.06, 1.086), 2.394),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "ash_tenant":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.036, (0, -0.055, 1.335), 3.015),
                    (1.49, 0.065, (0, -0.055, 1.335), 3.015),
                    (3.14, 0.035, (0, -0.055, 1.335), 3.015),
                    (-0.478, 0.158, (0, -0.055, 1.335), 3.015),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "brackish_mimic":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.105, (0, -0.142, 1.31), 3.052),
                    (1.49, 0.097, (0, -0.142, 1.31), 3.052),
                    (3.14, 0.083, (0, -0.142, 1.31), 3.052),
                    (-0.643, 0.252, (0, -0.142, 1.31), 3.052),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "gorse_waylan":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.045, (0, -0.086, 1.139), 2.537),
                    (1.414, 0.064, (0, -0.086, 1.139), 2.537),
                    (3.14, 0.05, (0, -0.086, 1.139), 2.537),
                    (-0.476, 0.142, (0, -0.086, 1.139), 2.537),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "merrit_knoxall":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.045, (0, -0.086, 1.063), 2.391),
                    (1.414, 0.064, (0, -0.086, 1.063), 2.391),
                    (3.14, 0.05, (0, -0.086, 1.063), 2.391),
                    (-0.476, 0.142, (0, -0.086, 1.063), 2.391),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "sime_brockden":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.045, (0, -0.09, 1.045), 2.31),
                    (1.414, 0.064, (0, -0.09, 1.045), 2.31),
                    (3.14, 0.05, (0, -0.09, 1.045), 2.31),
                    (-0.476, 0.142, (0, -0.09, 1.045), 2.31),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "reva_sinter":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.036, (0, -0.022, 1.04), 2.337),
                    (1.49, 0.065, (0, -0.022, 1.04), 2.337),
                    (3.14, 0.035, (0, -0.022, 1.04), 2.337),
                    (-0.478, 0.158, (0, -0.022, 1.04), 2.337),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "dolly_warmwell":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.055, (0, -0.09, 0.944), 2.135),
                    (1.414, 0.074, (0, -0.09, 0.944), 2.135),
                    (3.14, 0.05, (0, -0.09, 0.944), 2.135),
                    (-0.47, 0.142, (0, -0.09, 0.944), 2.135),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "ulla_spadeley":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.045, (0, -0.09, 1.045), 2.36),
                    (1.414, 0.064, (0, -0.09, 1.045), 2.36),
                    (3.14, 0.05, (0, -0.09, 1.045), 2.36),
                    (-0.476, 0.142, (0, -0.09, 1.045), 2.36),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "bessie_surl":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.069), 2.476),
                    (1.454, 0.047, (0, -0.053, 1.069), 2.476),
                    (3.14, 0.037, (0, -0.053, 1.069), 2.476),
                    (-0.538, 0.151, (0, -0.053, 1.069), 2.476),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "harlowe_nitt":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.045, (0, -0.094, 1.07), 2.4),
                    (1.414, 0.064, (0, -0.094, 1.07), 2.4),
                    (3.14, 0.05, (0, -0.094, 1.07), 2.4),
                    (-0.476, 0.142, (0, -0.094, 1.07), 2.4),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "liria_whelp":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.055, (0, -0.09, 0.944), 2.135),
                    (1.414, 0.074, (0, -0.09, 0.944), 2.135),
                    (3.14, 0.05, (0, -0.09, 0.944), 2.135),
                    (-0.47, 0.142, (0, -0.09, 0.944), 2.135),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "enoch_last_lamplighter":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.128), 2.53),
                    (1.454, 0.047, (0, -0.053, 1.128), 2.53),
                    (3.14, 0.037, (0, -0.053, 1.128), 2.53),
                    (0.548, 0.151, (0, -0.053, 1.128), 2.53),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "heel_crab":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 1.36, (0, 0.407, 0.446), 3.433),
                    (1.52, 0.35, (0, 0.576, 0.365), 4.17),
                    (3.14, 0.82, (0, 0.474, 0.325), 3.71),
                    (-0.448, 1.073, (0, 0.323, 0.452), 3.641),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "hymn_eel":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.09, (0, 0.03, 1.21), 2.835),
                    (1.571, 0.092, (0, -0.334, 1.286), 3.21),
                    (3.142, 0.14, (0, 0.048, 1.21), 2.835),
                    (-0.789, 0.26, (0, -0.19, 1.25), 3.27),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "stonejaw_vixen":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.216, 0.219, (0, 0.097, 0.734), 2.733),
                    (1.533, 0.173, (0, 0.097, 0.734), 3.98),
                    (2.78, 0.269, (0, 0.097, 0.734), 2.83),
                    (0.664, 0.302, (0, 0.097, 0.734), 3.76),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "rime_ferret":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.05, 0.129, (-0.18, -0.01, 0.412), 1.42),
                    (1.571, 0.216, (0, 0.01, 0.423), 2.224),
                    (3.013, 0.344, (-0.213, 0.061, 0.452), 1.677),
                    (-0.849, 0.315, (-0.094, 0.036, 0.415), 2.191),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "prism_larva":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.24, 0.16, (0, 0.0, 0.612), 2.11),
                    (1.571, 0.072, (0, -0.02, 0.612), 3.63),
                    (3.33, 0.17, (0, 0.0, 0.61), 2.02),
                    (-1.01, 0.36, (0, -0.07, 0.61), 3.38),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "kessa_pale_absence_clerk":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.018), 2.278),
                    (1.454, 0.047, (0, -0.053, 1.018), 2.278),
                    (3.14, 0.037, (0, -0.053, 1.018), 2.278),
                    (-0.524, 0.107, (0, -0.053, 1.018), 2.278),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "sapmirror_lynx":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.321, 0.147, (0, 0.057, 0.948), 2.488),
                    (1.471, 0.105, (0, 0.057, 0.948), 3.56),
                    (3.568, 0.124, (0, 0.057, 0.948), 2.515),
                    (0.785, 0.241, (0, 0.057, 0.948), 3.064),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "ironroot_auroch":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.094, (0, 0, 1.221), 3.54),
                    (1.427, 0.113, (0, 0.173, 1.167), 4.342),
                    (3.14, 0.145, (0, 0.124, 1.213), 3.485),
                    (0.616, 0.301, (0, -0.336, 1.17), 4.48),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "warm_cairn_ram":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.01, 0.069, (0, -0.21, 1.021), 2.252),
                    (1.571, 0.121, (0, -0.133, 0.973), 3.059),
                    (3.141, 0.156, (0, -0.082, 1.002), 2.368),
                    (-0.688, 0.102, (0.012, -0.147, 1.011), 2.886),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "maw_behind_mercy":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.03, (0, 0.02, 1.865), 3.829),
                    (1.571, 0.045, (0, 0.02, 1.865), 3.829),
                    (3.142, 0.03, (0, 0.02, 1.865), 3.829),
                    (-0.685, 0.147, (0, 0.02, 1.865), 3.829),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "edris_fold":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.056), 2.42),
                    (1.454, 0.047, (0, -0.053, 1.056), 2.42),
                    (3.14, 0.037, (0, -0.053, 1.056), 2.42),
                    (0.548, 0.151, (0, -0.053, 1.056), 2.42),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "iven_slack":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.056), 2.321),
                    (1.454, 0.047, (0, -0.053, 1.056), 2.321),
                    (3.14, 0.037, (0, -0.053, 1.056), 2.321),
                    (0.548, 0.151, (0, -0.053, 1.056), 2.321),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "sella_fen":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.056), 2.42),
                    (1.454, 0.047, (0, -0.053, 1.056), 2.42),
                    (3.14, 0.037, (0, -0.053, 1.056), 2.42),
                    (0.548, 0.151, (0, -0.053, 1.056), 2.42),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "bram_kettle":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.128, 1.056), 2.42),
                    (1.454, 0.047, (0, -0.128, 1.056), 2.42),
                    (3.14, 0.037, (0, -0.128, 1.056), 2.42),
                    (0.548, 0.151, (0, -0.128, 1.056), 2.42),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "ren_venn":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.056), 2.42),
                    (1.454, 0.047, (0, -0.053, 1.056), 2.42),
                    (3.14, 0.037, (0, -0.053, 1.056), 2.42),
                    (0.548, 0.151, (0, -0.053, 1.056), 2.42),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "tavi_spool":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.08), 2.49),
                    (1.454, 0.047, (0, -0.053, 1.08), 2.49),
                    (3.14, 0.037, (0, -0.053, 1.08), 2.49),
                    (-0.71, 0.153, (0, -0.053, 1.08), 2.49),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "osric_pair":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.056), 2.306),
                    (1.454, 0.047, (0, -0.053, 1.056), 2.306),
                    (3.14, 0.037, (0, -0.053, 1.056), 2.306),
                    (0.548, 0.151, (0, -0.053, 1.056), 2.306),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "elva_lehr":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.085), 2.457),
                    (1.454, 0.047, (0, -0.053, 1.085), 2.457),
                    (3.14, 0.037, (0, -0.053, 1.085), 2.457),
                    (-0.513, 0.174, (0, -0.053, 1.085), 2.457),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "ruun_mallow":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.096, 1.094), 2.525),
                    (1.431, 0.064, (0, -0.096, 1.094), 2.525),
                    (3.14, 0.037, (0, -0.096, 1.094), 2.525),
                    (-0.617, 0.141, (0, -0.096, 1.094), 2.525),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "pellin_tin":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.056), 2.42),
                    (1.454, 0.047, (0, -0.053, 1.056), 2.42),
                    (3.14, 0.037, (0, -0.053, 1.056), 2.42),
                    (0.548, 0.151, (0, -0.053, 1.056), 2.42),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "prince_thirteen_throats":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.928), 4.48),
                    (1.454, 0.047, (0, -0.053, 1.928), 4.48),
                    (3.14, 0.037, (0, -0.053, 1.928), 4.48),
                    (-0.71, 0.153, (0, -0.053, 1.928), 4.48),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "dravik_soot":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.154, 1.251), 3.078),
                    (1.454, 0.047, (0, -0.154, 1.251), 3.078),
                    (3.14, 0.037, (0, -0.154, 1.251), 3.078),
                    (0.548, 0.151, (0, -0.154, 1.251), 3.078),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "nyx_vey":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.21), 2.86),
                    (1.454, 0.047, (0, -0.053, 1.21), 2.86),
                    (3.14, 0.037, (0, -0.053, 1.21), 2.86),
                    (-0.71, 0.153, (0, -0.053, 1.21), 2.86),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "king_ash_without_country":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.28), 3.1),
                    (1.454, 0.047, (0, -0.053, 1.28), 3.1),
                    (3.14, 0.037, (0, -0.053, 1.28), 3.1),
                    (-0.71, 0.153, (0, -0.053, 1.28), 3.1),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "sava_quiet_thirteenth_auditor":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.085), 2.457),
                    (1.454, 0.047, (0, -0.053, 1.085), 2.457),
                    (3.14, 0.037, (0, -0.053, 1.085), 2.457),
                    (-0.513, 0.174, (0, -0.053, 1.085), 2.457),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "ilyen_doorborn_outer_age":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.026, 1.041), 2.328),
                    (1.431, 0.064, (0, -0.026, 1.041), 2.328),
                    (3.14, 0.037, (0, -0.026, 1.041), 2.328),
                    (-0.617, 0.141, (0, -0.026, 1.041), 2.328),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "eri_cinderglass_descendant_in_dispute":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.056), 2.42),
                    (1.454, 0.047, (0, -0.053, 1.056), 2.42),
                    (3.14, 0.037, (0, -0.053, 1.056), 2.42),
                    (0.548, 0.151, (0, -0.053, 1.056), 2.42),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "orra_rain_in_ribs":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.07, 1.026), 2.248),
                    (1.454, 0.047, (0, -0.07, 1.026), 2.248),
                    (3.14, 0.037, (0, -0.07, 1.026), 2.248),
                    (0.548, 0.151, (0, -0.07, 1.026), 2.248),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "della_quorum_unseated_cost":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.085), 2.52),
                    (1.454, 0.047, (0, -0.053, 1.085), 2.52),
                    (3.14, 0.037, (0, -0.053, 1.085), 2.52),
                    (-0.71, 0.153, (0, -0.053, 1.085), 2.52),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "subcanon_liora_seventh_apology":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, 0.037, 1.091), 2.437),
                    (1.464, 0.047, (0, 0.037, 1.091), 2.437),
                    (3.14, 0.037, (0, 0.037, 1.091), 2.437),
                    (-0.559, 0.174, (0, 0.037, 1.091), 2.437),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "tesse_amble_shadow_midwife":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.036, 1.065), 2.471),
                    (1.431, 0.064, (0, -0.036, 1.065), 2.471),
                    (3.14, 0.037, (0, -0.036, 1.065), 2.471),
                    (-0.617, 0.141, (0, -0.036, 1.065), 2.471),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "arden_pike_orchard_sexton":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.056), 2.42),
                    (1.454, 0.047, (0, -0.053, 1.056), 2.42),
                    (3.14, 0.037, (0, -0.053, 1.056), 2.42),
                    (0.548, 0.151, (0, -0.053, 1.056), 2.42),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "cail_orren_executor_face_without_body":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.09, 1.048), 2.294),
                    (1.454, 0.047, (0, -0.09, 1.048), 2.294),
                    (3.14, 0.037, (0, -0.09, 1.048), 2.294),
                    (0.548, 0.151, (0, -0.09, 1.048), 2.294),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "sera_dusk":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.056), 2.42),
                    (1.454, 0.047, (0, -0.053, 1.056), 2.42),
                    (3.14, 0.037, (0, -0.053, 1.056), 2.42),
                    (0.548, 0.151, (0, -0.053, 1.056), 2.42),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "mirla_seton":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0.025, 0.084, 1.083), 2.448),
                    (1.44, 0.047, (0.025, 0.084, 1.083), 2.448),
                    (3.14, 0.037, (0.025, 0.084, 1.083), 2.448),
                    (-0.579, 0.174, (0.025, 0.084, 1.083), 2.448),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "stellan_kay":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.249), 3.18),
                    (1.454, 0.047, (0, -0.053, 1.249), 3.18),
                    (3.14, 0.037, (0, -0.053, 1.249), 3.18),
                    (-0.71, 0.153, (0, -0.053, 1.249), 3.18),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "luthra_sift":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (-0.041, -0.093, 1.101), 2.663),
                    (1.431, 0.064, (-0.041, -0.093, 1.101), 2.663),
                    (3.14, 0.037, (-0.041, -0.093, 1.101), 2.663),
                    (-0.617, 0.141, (-0.041, -0.093, 1.101), 2.663),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "ursella_finch":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (-0.064, -0.117, 1.061), 2.323),
                    (1.454, 0.047, (-0.064, -0.117, 1.061), 2.323),
                    (3.14, 0.037, (-0.064, -0.117, 1.061), 2.323),
                    (-0.548, 0.151, (-0.064, -0.117, 1.061), 2.323),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "garth_mora":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (-0.052, 0.019, 1.111), 2.556),
                    (1.538, 0.047, (-0.052, 0.019, 1.111), 2.556),
                    (3.14, 0.037, (-0.052, 0.019, 1.111), 2.556),
                    (0.506, 0.174, (-0.052, 0.019, 1.111), 2.556),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "vesta_sill":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0.011, -0.124, 1.124), 2.649),
                    (1.431, 0.064, (0.011, -0.124, 1.124), 2.649),
                    (3.14, 0.037, (0.011, -0.124, 1.124), 2.649),
                    (-0.617, 0.141, (0.011, -0.124, 1.124), 2.649),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "calder_vestry":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.197), 2.709),
                    (1.454, 0.047, (0, -0.053, 1.197), 2.709),
                    (3.14, 0.037, (0, -0.053, 1.197), 2.709),
                    (0.548, 0.151, (0, -0.053, 1.197), 2.709),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "istel_hake":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.117, 1.105), 2.397),
                    (1.454, 0.047, (0, -0.117, 1.105), 2.397),
                    (3.14, 0.037, (0, -0.117, 1.105), 2.397),
                    (-0.548, 0.151, (0, -0.117, 1.105), 2.397),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "dorcas_wrenlow":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0.019, -0.042, 1.134), 2.536),
                    (1.514, 0.047, (0.019, -0.042, 1.134), 2.536),
                    (3.14, 0.037, (0.019, -0.042, 1.134), 2.536),
                    (0.539, 0.174, (0.019, -0.042, 1.134), 2.536),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "anka_mire":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0.001, -0.096, 1.107), 2.558),
                    (1.431, 0.064, (0.001, -0.096, 1.107), 2.558),
                    (3.14, 0.037, (0.001, -0.096, 1.107), 2.558),
                    (-0.617, 0.141, (0.001, -0.096, 1.107), 2.558),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "belda_strake":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.129), 2.571),
                    (1.454, 0.047, (0, -0.053, 1.129), 2.571),
                    (3.14, 0.037, (0, -0.053, 1.129), 2.571),
                    (0.548, 0.151, (0, -0.053, 1.129), 2.571),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "lida_parry":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.117, 1.201), 2.633),
                    (1.454, 0.047, (0, -0.117, 1.201), 2.633),
                    (3.14, 0.037, (0, -0.117, 1.201), 2.633),
                    (-0.548, 0.151, (0, -0.117, 1.201), 2.633),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "kell_argo_steward_shared_exhale":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (-0.195, 0.03, 1.081), 2.431),
                    (-1.297, 0.074, (-0.195, 0.03, 1.081), 2.431),
                    (2.925, 0.056, (-0.195, 0.03, 1.081), 2.431),
                    (0.397, 0.168, (-0.195, 0.03, 1.081), 2.431),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "tava_orr_weight_clerk":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0.019, -0.042, 1.064), 2.392),
                    (1.514, 0.047, (0.019, -0.042, 1.064), 2.392),
                    (3.14, 0.037, (0.019, -0.042, 1.064), 2.392),
                    (-0.612, 0.132, (0.019, -0.042, 1.064), 2.392),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "tesk_marrow_ebb_counter":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0.093, -0.096, 1.074), 2.466),
                    (1.431, 0.064, (0.093, -0.096, 1.074), 2.466),
                    (3.14, 0.037, (0.093, -0.096, 1.074), 2.466),
                    (-0.617, 0.141, (0.093, -0.096, 1.074), 2.466),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "orrin_wake":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.006, 1.163), 2.621),
                    (1.454, 0.047, (0, -0.006, 1.163), 2.621),
                    (3.14, 0.037, (0, -0.006, 1.163), 2.621),
                    (-0.493, 0.191, (0, -0.006, 1.163), 2.621),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "ada_quill":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, 0.03, 1.109), 2.596),
                    (-1.319, 0.074, (0, 0.03, 1.109), 2.596),
                    (3.042, 0.056, (0, 0.03, 1.109), 2.596),
                    (0.397, 0.168, (0, 0.03, 1.109), 2.596),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "elian_toll":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0.019, -0.042, 1.137), 2.567),
                    (1.514, 0.047, (0.019, -0.042, 1.137), 2.567),
                    (3.14, 0.037, (0.019, -0.042, 1.137), 2.567),
                    (-0.571, 0.142, (0.019, -0.042, 1.137), 2.567),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "mother_tallow":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.037, 1.118), 2.584),
                    (-1.424, 0.064, (0, -0.037, 1.118), 2.584),
                    (3.14, 0.037, (0, -0.037, 1.118), 2.584),
                    (-0.441, 0.141, (0, -0.037, 1.118), 2.584),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "cera_loom":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.043, 1.175), 2.789),
                    (1.454, 0.047, (0, -0.043, 1.175), 2.789),
                    (3.14, 0.037, (0, -0.043, 1.175), 2.789),
                    (-0.351, 0.163, (0, -0.043, 1.175), 2.789),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "tomas_vane":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.249), 3.66),
                    (1.454, 0.047, (0, -0.053, 1.249), 3.66),
                    (3.14, 0.037, (0, -0.053, 1.249), 3.66),
                    (0.548, 0.151, (0, -0.053, 1.249), 3.66),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "iria_lens":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, 0.03, 1.157), 2.793),
                    (1.369, 0.074, (0, 0.03, 1.157), 2.793),
                    (3.042, 0.056, (0, 0.03, 1.157), 2.793),
                    (0.784, 0.168, (0, 0.03, 1.157), 2.793),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "dane_crook":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0.019, -0.042, 1.138), 2.563),
                    (1.514, 0.047, (0.019, -0.042, 1.138), 2.563),
                    (3.14, 0.037, (0.019, -0.042, 1.138), 2.563),
                    (0.583, 0.146, (0.019, -0.042, 1.138), 2.563),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "edda_key":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.013, 1.114), 2.789),
                    (1.431, 0.064, (0, -0.013, 1.114), 2.789),
                    (3.14, 0.037, (0, -0.013, 1.114), 2.789),
                    (0.277, 0.109, (0, -0.013, 1.114), 2.789),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "aurel_seam":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.027, 1.214), 3.133),
                    (1.454, 0.047, (0, -0.027, 1.214), 3.133),
                    (3.14, 0.037, (0, -0.027, 1.214), 3.133),
                    (-0.548, 0.151, (0, -0.027, 1.214), 3.133),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "pella_salt":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, 0.03, 1.17), 2.876),
                    (1.271, 0.074, (0, 0.03, 1.17), 2.876),
                    (3.042, 0.056, (0, 0.03, 1.17), 2.876),
                    (-0.438, 0.168, (0, 0.03, 1.17), 2.876),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "cyr_dial":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0.019, -0.042, 1.142), 2.638),
                    (1.514, 0.047, (0.019, -0.042, 1.142), 2.638),
                    (3.14, 0.037, (0.019, -0.042, 1.142), 2.638),
                    (-0.428, 0.173, (0.019, -0.042, 1.142), 2.638),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "linn_spoke":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (-0.056, -0.042, 1.165), 3.094),
                    (1.431, 0.064, (-0.056, -0.042, 1.165), 3.094),
                    (3.14, 0.037, (-0.056, -0.042, 1.165), 3.094),
                    (0.388, 0.108, (-0.056, -0.042, 1.165), 3.094),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "orel_thorn":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.043, 1.221), 3.032),
                    (1.454, 0.047, (0, -0.043, 1.221), 3.032),
                    (3.14, 0.037, (0, -0.043, 1.221), 3.032),
                    (0.554, 0.165, (0, -0.043, 1.221), 3.032),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "ansa_fan":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.249), 3.66),
                    (1.454, 0.047, (0, -0.053, 1.249), 3.66),
                    (3.14, 0.037, (0, -0.053, 1.249), 3.66),
                    (-0.46, 0.139, (0, -0.053, 1.249), 3.66),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "sister_sile":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.249), 3.66),
                    (1.454, 0.047, (0, -0.053, 1.249), 3.66),
                    (3.14, 0.037, (0, -0.053, 1.249), 3.66),
                    (0.548, 0.151, (0, -0.053, 1.249), 3.66),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "avice_quoin":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, 0.079, 1.326), 3.139),
                    (1.346, 0.074, (0, 0.079, 1.326), 3.139),
                    (3.042, 0.056, (0, 0.079, 1.326), 3.139),
                    (-0.493, 0.168, (0, 0.079, 1.326), 3.139),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "hesk_runnel":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0.019, -0.042, 1.166), 2.671),
                    (1.514, 0.047, (0.019, -0.042, 1.166), 2.671),
                    (3.14, 0.037, (0.019, -0.042, 1.166), 2.671),
                    (0.539, 0.174, (0.019, -0.042, 1.166), 2.671),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "vexen_orris":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.009, 1.144), 2.714),
                    (1.431, 0.064, (0, -0.009, 1.144), 2.714),
                    (3.14, 0.037, (0, -0.009, 1.144), 2.714),
                    (-0.44, 0.141, (0, -0.009, 1.144), 2.714),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "sethra_flux":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.043, 1.289), 2.864),
                    (1.454, 0.047, (0, -0.043, 1.289), 2.864),
                    (3.14, 0.037, (0, -0.043, 1.289), 2.864),
                    (0.554, 0.165, (0, -0.043, 1.289), 2.864),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "pyre_bailiff":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (-0.03, -0.129, 1.173), 2.731),
                    (1.514, 0.047, (-0.03, -0.129, 1.173), 2.731),
                    (3.14, 0.037, (-0.03, -0.129, 1.173), 2.731),
                    (0.539, 0.174, (-0.03, -0.129, 1.173), 2.731),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "wax_seal_archer":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (-0.04, -0.093, 1.299), 3.083),
                    (1.489, 0.064, (-0.04, -0.093, 1.299), 3.083),
                    (3.14, 0.037, (-0.04, -0.093, 1.299), 3.083),
                    (0.559, 0.139, (-0.04, -0.093, 1.299), 3.083),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "bannerless_scout":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, 0.079, 1.467), 3.414),
                    (1.346, 0.074, (0, 0.079, 1.467), 3.414),
                    (3.042, 0.056, (0, 0.079, 1.467), 3.414),
                    (0.452, 0.168, (0, 0.079, 1.467), 3.414),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "sealed_sapper":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.036, 0.123, (0, -0.043, 1.281), 2.872),
                    (1.454, 0.047, (0, -0.043, 1.281), 2.872),
                    (3.14, 0.037, (0, -0.043, 1.281), 2.872),
                    (-0.473, 0.239, (0, -0.043, 1.281), 2.872),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "captain_ninth_blank":
        a = {"front": 0, "side": 1.477, "rear": 3.142, "combat": -0.524}[name]
        p = Vector((0, -0.023, 1.235))
        c.data.ortho_scale = 3.05
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "marshal_vesk_unreported":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.249), 2.92),
                    (1.454, 0.047, (0, -0.053, 1.249), 2.92),
                    (3.14, 0.037, (0, -0.053, 1.249), 2.92),
                    (0.548, 0.151, (0, -0.053, 1.249), 2.92),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "reed_witch":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0.137, -0.123, 1.211), 2.977),
                    (1.346, 0.074, (0.137, -0.123, 1.211), 2.977),
                    (3.042, 0.056, (0.137, -0.123, 1.211), 2.977),
                    (0.452, 0.168, (0.137, -0.123, 1.211), 2.977),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "bog_charm_tender":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.09, (0, 0.03, 1.253), 2.73),
                    (1.571, 0.092, (0, -0.031, 1.274), 2.805),
                    (3.142, 0.14, (0, 0.048, 1.253), 2.73),
                    (0.658, 0.165, (0, -0.05, 1.251), 2.79),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "pale_salt_diviner":
        a = {"front": 0, "side": 1.365, "rear": 3.142, "combat": -0.39}[name]
        p = Vector((0.11, -0.163, 1.183))
        c.data.ortho_scale = 2.91
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "chain_stoker":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.247, 0.165, (0, -0.043, 1.286), 2.961),
                    (1.454, 0.047, (0, -0.043, 1.286), 2.961),
                    (3.14, 0.037, (0, -0.043, 1.286), 2.961),
                    (-0.856, 0.194, (0, -0.043, 1.286), 2.961),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "furnace_shield_guard":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0.071, -0.163, 1.485), 3.584),
                    (-1.461, 0.064, (0.071, -0.163, 1.485), 3.584),
                    (3.14, 0.037, (0.071, -0.163, 1.485), 3.584),
                    (0.57, 0.141, (0.071, -0.163, 1.485), 3.584),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "slag_foreman":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.249), 3.09),
                    (1.454, 0.047, (0, -0.053, 1.249), 3.09),
                    (3.14, 0.037, (0, -0.053, 1.249), 3.09),
                    (0.548, 0.151, (0, -0.053, 1.249), 3.09),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "hush_monk":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.061, 1.092), 2.446),
                    (1.475, 0.071, (0, -0.061, 1.092), 2.446),
                    (3.14, 0.037, (0, -0.061, 1.092), 2.446),
                    (0.539, 0.174, (0, -0.061, 1.092), 2.446),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "exact_word_adept":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, 0.003, 1.211), 2.884),
                    (1.346, 0.074, (0, 0.003, 1.211), 2.884),
                    (3.042, 0.056, (0, 0.003, 1.211), 2.884),
                    (0.452, 0.168, (0, 0.003, 1.211), 2.884),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "inkless_lector":
        a = {"front": 0, "side": 1.469, "rear": 3.142, "combat": -0.537}[name]
        p = Vector((0, -0.164, 1.101))
        c.data.ortho_scale = 2.62
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "choirmaster_without_lungs":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.043, 1.509), 3.078),
                    (1.454, 0.047, (0, -0.043, 1.509), 3.078),
                    (3.14, 0.037, (0, -0.043, 1.509), 3.078),
                    (-0.592, 0.171, (0, -0.043, 1.509), 3.078),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "crypt_assembler":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.454, (0, -0.073, 0.989), 3.819),
                    (-1.493, 0.231, (0, -0.073, 0.989), 3.819),
                    (3.14, 0.349, (0, -0.073, 0.989), 3.819),
                    (0.62, 0.553, (0, -0.073, 0.989), 3.819),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "the_borrowed_saint":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.285), 3.06),
                    (1.295, 0.047, (0, -0.053, 1.285), 3.06),
                    (3.14, 0.037, (0, -0.053, 1.285), 3.06),
                    (0.548, 0.151, (0, -0.053, 1.285), 3.06),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "salt_veil_strider":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, 0.036, 1.148), 2.64),
                    (1.475, 0.071, (0, 0.036, 1.148), 2.64),
                    (3.14, 0.037, (0, 0.036, 1.148), 2.64),
                    (0.539, 0.174, (0, 0.036, 1.148), 2.64),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "sealed_mirror_bearer":
        a = {"front": 0, "side": 1.469, "rear": 3.142, "combat": -0.537}[name]
        p = Vector((0, -0.164, 1.101))
        c.data.ortho_scale = 2.62
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "brine_oracle":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.081, 1.178), 2.932),
                    (1.346, 0.074, (0, -0.081, 1.178), 2.932),
                    (3.042, 0.056, (0, -0.081, 1.178), 2.932),
                    (0.452, 0.168, (0, -0.081, 1.178), 2.932),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "caravan_of_one":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.117, 0.079, (0, -0.043, 1.323), 2.987),
                    (1.454, 0.047, (0, -0.043, 1.323), 2.987),
                    (3.14, 0.037, (0, -0.043, 1.323), 2.987),
                    (-0.473, 0.239, (0, -0.043, 1.323), 2.987),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "eastward_witness":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0.024, -0.016, 1.103), 2.641),
                    (-1.461, 0.064, (0.024, -0.016, 1.103), 2.641),
                    (3.14, 0.037, (0.024, -0.016, 1.103), 2.641),
                    (0.57, 0.141, (0.024, -0.016, 1.103), 2.641),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "saint_of_closed_mirrors":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.301), 3.12),
                    (1.26, 0.047, (0, -0.053, 1.301), 3.12),
                    (3.14, 0.037, (0, -0.053, 1.301), 3.12),
                    (0.548, 0.151, (0, -0.053, 1.301), 3.12),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "latitude_abductor":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, 0.014, 1.146), 3.186),
                    (1.346, 0.074, (0, 0.014, 1.146), 3.186),
                    (3.042, 0.056, (0, 0.014, 1.146), 3.186),
                    (0.452, 0.168, (0, 0.014, 1.146), 3.186),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "moonless_netling":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.174, 0.411, (0, -0.542, 0.813), 2.29),
                    (1.454, 0.047, (0, -0.359, 0.857), 2.166),
                    (3.14, 0.037, (0, -0.359, 0.857), 2.166),
                    (-0.519, 0.38, (0, -0.542, 0.813), 2.29),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "lantern_gilled_raider":
        a = {"front": 0, "side": 1.469, "rear": 3.142, "combat": -0.537}[name]
        p = Vector((0, -0.164, 1.101))
        c.data.ortho_scale = 2.62
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "undertow_harpooner":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.09, (0.132, 0.03, 1.501), 3.318),
                    (1.571, 0.092, (0, -0.031, 1.484), 3.27),
                    (3.142, 0.14, (0.129, 0.048, 1.501), 3.318),
                    (0.658, 0.165, (0.119, -0.05, 1.501), 3.37),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "reefwife_karra":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.266), 3.05),
                    (1.454, 0.047, (0, -0.053, 1.266), 3.05),
                    (3.14, 0.037, (0, -0.053, 1.266), 3.05),
                    (0.548, 0.151, (0, -0.053, 1.266), 3.05),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "coral_reeve":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.247, (0, -0.134, 1.619), 3.935),
                    (-1.493, 0.231, (0, -0.134, 1.619), 3.935),
                    (3.14, 0.349, (0, -0.134, 1.619), 3.935),
                    (0.616, 0.317, (0, -0.134, 1.619), 3.935),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "redaction_warden":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.089, 1.167), 2.895),
                    (1.346, 0.074, (0, -0.089, 1.167), 2.895),
                    (3.042, 0.056, (0, -0.089, 1.167), 2.895),
                    (0.452, 0.168, (0, -0.089, 1.167), 2.895),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "receipt_soldier":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (-0.03, -0.129, 1.173), 2.731),
                    (1.514, 0.047, (-0.03, -0.129, 1.173), 2.731),
                    (3.14, 0.037, (-0.03, -0.129, 1.173), 2.731),
                    (0.539, 0.174, (-0.03, -0.129, 1.173), 2.731),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "fog_loaner":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.198, 0.059, (0, -0.043, 1.323), 2.987),
                    (1.454, 0.047, (0, -0.043, 1.323), 2.987),
                    (3.14, 0.037, (0, -0.043, 1.323), 2.987),
                    (-0.601, 0.169, (0, -0.043, 1.323), 2.987),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "dust_novice":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0.012, -0.016, 1.169), 2.813),
                    (-1.461, 0.064, (0.012, -0.016, 1.169), 2.813),
                    (3.14, 0.037, (0.012, -0.016, 1.169), 2.813),
                    (0.57, 0.141, (0.012, -0.016, 1.169), 2.813),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "comma_blade":
        a = {"front": 0, "side": 1.469, "rear": 3.142, "combat": -0.537}[name]
        p = Vector((-0.131, 0.063, 1.174))
        c.data.ortho_scale = 2.782
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "urn_moth":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.316), 3.32),
                    (1.19, 0.047, (0, -0.053, 1.316), 3.32),
                    (3.14, 0.037, (0, -0.053, 1.316), 3.32),
                    (0.548, 0.151, (0, -0.053, 1.316), 3.32),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "night_physician":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.058, 1.141), 2.761),
                    (-1.461, 0.064, (0, -0.058, 1.141), 2.761),
                    (3.14, 0.037, (0, -0.058, 1.141), 2.761),
                    (0.57, 0.141, (0, -0.058, 1.141), 2.761),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "wax_driver":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.237, 0.043, (0, -0.452, 1.137), 2.962),
                    (1.483, 0.074, (0, -0.452, 1.137), 2.962),
                    (3.042, 0.056, (0, -0.452, 1.137), 2.962),
                    (0.791, 0.145, (0, -0.452, 1.137), 2.962),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "route_surgeon":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.231, 0.077, (0, -0.172, 1.342), 3.039),
                    (1.454, 0.047, (0, -0.172, 1.342), 3.039),
                    (3.14, 0.037, (0, -0.172, 1.342), 3.039),
                    (0.617, 0.141, (0, -0.172, 1.342), 3.039),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "last_outrider":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.104, (0, 0, 1.18), 3.71),
                    (1.571, 0.125, (0, 0, 1.18), 3.71),
                    (3.14, 0.14, (0, 0, 1.18), 3.71),
                    (0.814, 0.211, (0, 0, 1.18), 3.71),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "voice_assessor":
        a = {"front": 0, "side": 1.469, "rear": 3.142, "combat": -0.537}[name]
        p = Vector((0, -0.056, 1.221))
        c.data.ortho_scale = 2.857
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "nave_resonator":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.053, 1.43), 3.16),
                    (1.19, 0.047, (0, -0.053, 1.43), 3.16),
                    (3.14, 0.037, (0, -0.053, 1.43), 3.16),
                    (0.548, 0.151, (0, -0.053, 1.43), 3.16),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "tally_corpse":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0.118, -0.043, 1.186), 2.876),
                    (1.206, 0.074, (0.118, -0.043, 1.186), 2.876),
                    (3.042, 0.056, (0.118, -0.043, 1.186), 2.876),
                    (0.593, 0.145, (0.118, -0.043, 1.186), 2.876),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "plumb_line_butcher":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.093, 1.568), 3.691),
                    (-1.461, 0.064, (0, -0.093, 1.568), 3.691),
                    (3.14, 0.037, (0, -0.093, 1.568), 3.691),
                    (0.57, 0.141, (0, -0.093, 1.568), 3.691),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "pallid_sexton":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.198, 0.059, (0, -0.122, 1.428), 3.255),
                    (1.454, 0.047, (0, -0.122, 1.428), 3.255),
                    (3.14, 0.037, (0, -0.122, 1.428), 3.255),
                    (-0.601, 0.169, (0, -0.122, 1.428), 3.255),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "root_fingerling":
        a = {"front": 0, "side": 1.469, "rear": 3.142, "combat": -0.537}[name]
        p = Vector((0, -0.036, 1.015))
        c.data.ortho_scale = 2.324
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "gutter_double":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.09, (0, 0.03, 1.253), 3.04),
                    (-1.512, 0.083, (0, -0.031, 1.274), 3.03),
                    (3.142, 0.14, (0, 0.048, 1.253), 3.04),
                    (0.658, 0.165, (0, -0.05, 1.251), 3.091),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "warehouse_one_body":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.137, 1.862), 4.15),
                    (1.19, 0.047, (0, -0.137, 1.862), 4.15),
                    (3.14, 0.037, (0, -0.137, 1.862), 4.15),
                    (0.548, 0.151, (0, -0.137, 1.862), 4.15),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "upstream_widow":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.383, 0.084, (0, 0.074, 1.301), 3.28),
                    (-1.461, 0.064, (0, 0.074, 1.301), 3.28),
                    (3.14, 0.037, (0, 0.074, 1.301), 3.28),
                    (0.717, 0.147, (0, 0.074, 1.301), 3.28),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "culvert_bishop":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.104, (0, 0, 1.484), 3.459),
                    (1.571, 0.125, (0, 0, 1.484), 3.459),
                    (3.14, 0.14, (0, 0, 1.484), 3.459),
                    (0.814, 0.211, (0, 0, 1.484), 3.459),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "keeper_beneath_grate":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.054, 1.535), 3.728),
                    (1.346, 0.074, (0, -0.054, 1.535), 3.728),
                    (3.042, 0.056, (0, -0.054, 1.535), 3.728),
                    (0.452, 0.168, (0, -0.054, 1.535), 3.728),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "direction_eater":
        a = {"front": 0, "side": 1.469, "rear": 3.142, "combat": -0.537}[name]
        p = Vector((0, -0.032, 1.208))
        c.data.ortho_scale = 2.883
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "destination_without_land":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.05, 1.618), 3.74),
                    (-1.997, 0.106, (0, -0.05, 1.618), 3.74),
                    (3.14, 0.037, (0, -0.05, 1.618), 3.74),
                    (-0.48, 0.151, (0, -0.05, 1.618), 3.74),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "signal_mate":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.096, 0.048, (0, -0.122, 1.249), 2.84),
                    (1.454, 0.047, (0, -0.122, 1.249), 2.84),
                    (3.14, 0.037, (0, -0.122, 1.249), 2.84),
                    (-0.601, 0.169, (0, -0.122, 1.249), 2.84),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "quarantine_bosun":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (-0.066, 0.047, 1.416), 3.332),
                    (1.346, 0.074, (-0.066, 0.047, 1.416), 3.332),
                    (3.042, 0.056, (-0.066, 0.047, 1.416), 3.332),
                    (0.452, 0.168, (-0.066, 0.047, 1.416), 3.332),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "captain_under_keel":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.09, (0, 0.03, 1.627), 3.786),
                    (-1.512, 0.083, (0, -0.031, 1.608), 3.799),
                    (3.142, 0.14, (0, 0.048, 1.627), 3.786),
                    (0.658, 0.165, (0, -0.122, 1.621), 3.811),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "fleet_one_shadow":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, 0, 1.511), 4.356),
                    (1.19, 0.047, (0, 0, 1.511), 4.356),
                    (3.14, 0.037, (0, 0, 1.511), 4.356),
                    (0.548, 0.151, (0, 0, 1.511), 4.356),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "gantry_elk":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.279, 0.118, (0, -0.192, 1.346), 3.393),
                    (-1.488, 0.084, (0, -0.192, 1.346), 3.393),
                    (3.344, 0.182, (0, -0.192, 1.346), 3.393),
                    (0.993, 0.213, (0, -0.192, 1.346), 3.393),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "silhouette_press":
        a = {"front": 0.237, "side": 1.469, "rear": 3.142, "combat": -1.047}[name]
        p = Vector((0, -0.141, 0.893))
        c.data.ortho_scale = 2.447 if name in ("front", "rear") else 3.137
        c.location = (
            p
            + Vector(
                (
                    math.sin(a),
                    -math.cos(a),
                    0.279 if name == "front" else 0.169 if name == "combat" else 0.035,
                )
            )
            * 3
        )
    if path.name == "shuttleback":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.179, 0.169, (0, -0.389, 0.863), 2.437),
                    (1.473, 0.179, (0, 0.391, 0.829), 4.289),
                    (3.19, 0.437, (0, 0.221, 0.862), 3.127),
                    (0.834, 0.291, (0, 0.391, 0.861), 3.726),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "sleet_tusker":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.391, 0.065, (0, -0.053, 1.154), 4.172),
                    (1.346, 0.074, (0, -0.053, 1.154), 4.172),
                    (3.042, 0.056, (0, -0.053, 1.154), 4.172),
                    (0.802, 0.163, (0, -0.053, 1.154), 4.172),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "yardling":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.626, 0.188, (0, -0.017, 0.732), 2.857),
                    (-1.488, 0.105, (0, -0.017, 0.732), 2.857),
                    (3.845, 0.213, (0, -0.017, 0.732), 2.857),
                    (1.132, 0.192, (0, -0.017, 0.732), 2.857),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "pikeflower":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.023, 1.063), 2.99),
                    (1.19, 0.047, (0, -0.023, 1.063), 2.99),
                    (3.14, 0.037, (0, -0.023, 1.063), 2.99),
                    (0.548, 0.151, (0, -0.023, 1.063), 2.99),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "satchel_jack":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.104, (0, 0, 0.857), 1.971),
                    (1.571, 0.125, (0, 0, 0.857), 1.971),
                    (3.14, 0.14, (0, 0, 0.857), 1.971),
                    (1.043, 0.112, (0, 0, 0.857), 1.971),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "knotjaw":
        a = {"front": 0.237, "side": 1.469, "rear": 3.142, "combat": -1.034}[name]
        p = Vector((0, 0.31, 0.936))
        c.data.ortho_scale = 2.571 if name in ("front", "rear") else 3.992
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "recess_hound":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.211, 0.129, (0, -0.189, 0.757), 1.897),
                    (1.444, 0.129, (0, 0.142, 0.764), 3.179),
                    (3.028, 0.227, (0, 0.479, 0.761), 2.264),
                    (0.884, 0.251, (0, 0.111, 0.731), 2.841),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "tallow_kid":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.463, 0.065, (0, -0.114, 0.905), 2.964),
                    (1.346, 0.074, (0, -0.114, 0.905), 2.964),
                    (3.042, 0.056, (0, -0.114, 0.905), 2.964),
                    (0.802, 0.163, (0, -0.114, 0.905), 2.964),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "rain_gable":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.104, (0, 0, 0.828), 2.591),
                    (1.571, 0.125, (0, 0, 0.828), 2.591),
                    (3.14, 0.14, (0, 0, 0.828), 2.591),
                    (0.757, 0.112, (0, 0, 0.828), 2.591),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "ridgecock":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, 0.169, 0.929), 2.74),
                    (1.37, 0.047, (0, 0.169, 0.929), 2.74),
                    (3.14, 0.037, (0, 0.169, 0.929), 2.74),
                    (0.548, 0.151, (0, 0.169, 0.929), 2.74),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "cantor_in_oak":
        a = {"front": 0.237, "side": 1.469, "rear": 3.142, "combat": -0.932}[name]
        p = Vector((0, 0.082, 1.19))
        c.data.ortho_scale = 3.769 if name in ("front", "rear") else 3.91
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "snuffcap":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.161, 0.116, (0, -0.145, 0.468), 1.257),
                    (1.444, 0.124, (0, 0.071, 0.478), 1.836),
                    (2.986, 0.146, (0, 0.271, 0.47), 1.313),
                    (0.827, 0.185, (0, 0.017, 0.47), 1.591),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "reliquary_beetle":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.363, 0.507, (0, -0.271, 0.754), 2.922),
                    (-1.352, 0.216, (0, -0.271, 0.754), 2.922),
                    (3.394, 0.413, (0, -0.271, 0.754), 2.922),
                    (0.697, 0.617, (0, -0.271, 0.754), 3.132),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "vigil_stag":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.207, 0.033, (0, -0.113, 1.37), 3.493),
                    (-1.488, 0.084, (0, -0.113, 1.37), 3.493),
                    (3.344, 0.182, (0, -0.113, 1.37), 3.493),
                    (0.871, 0.187, (0, -0.113, 1.37), 3.493),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "votive_hound":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.173, 0.093, (0, -0.149, 0.938), 2.174),
                    (1.444, 0.132, (0, 0.229, 0.917), 2.837),
                    (3.028, 0.193, (0, 0.371, 0.949), 2.334),
                    (0.891, 0.211, (0, 0.152, 0.947), 2.678),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "processional_ram":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.38, 0.044, (0, 0.035, 1.254), 3.329),
                    (1.346, 0.074, (0, 0.035, 1.254), 3.329),
                    (3.042, 0.056, (0, 0.035, 1.254), 3.329),
                    (0.802, 0.163, (0, 0.035, 1.254), 3.329),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "testament_crane":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, 0.03, 1.383), 3.25),
                    (1.37, 0.047, (0, 0.03, 1.383), 3.25),
                    (3.14, 0.037, (0, 0.03, 1.383), 3.25),
                    (0.548, 0.151, (0, 0.03, 1.383), 3.25),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "wick_fox":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.104, (0, 0, 0.802), 2.42),
                    (1.571, 0.125, (0, 0, 0.802), 2.42),
                    (3.14, 0.14, (0, 0, 0.802), 2.42),
                    (0.771, 0.112, (0, 0, 0.802), 2.42),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "suture_scorpion":
        a = {"front": 0.237, "side": 1.469, "rear": 3.142, "combat": -0.906}[name]
        p = Vector((0, -0.044, 0.98))
        c.data.ortho_scale = 2.931 if name in ("front", "rear") else 3.142
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "shrine_bison":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.103, 1.259), 3.882),
                    (1.37, 0.047, (0, -0.103, 1.259), 3.882),
                    (3.14, 0.037, (0, -0.103, 1.259), 3.882),
                    (0.548, 0.151, (0, -0.103, 1.259), 3.882),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "sister_calve_unlit_hospice":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.076, 1.056), 2.462),
                    (1.346, 0.074, (0.01, -0.076, 1.056), 2.462),
                    (3.042, 0.056, (0.01, -0.076, 1.056), 2.462),
                    (0.452, 0.168, (0.01, -0.076, 1.056), 2.462),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "tor_vannic_defector_of_dawn":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.096, 0.048, (0, -0.046, 1.049), 2.384),
                    (1.454, 0.047, (0, -0.046, 1.049), 2.384),
                    (3.14, 0.037, (0, -0.046, 1.049), 2.384),
                    (-0.601, 0.169, (0, -0.046, 1.049), 2.384),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "nima_sorn_keeper_of_one_shadow":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0.281, 0.056, 1.235), 2.871),
                    (1.679, 0.047, (0.281, 0.056, 1.235), 2.871),
                    (3.14, 0.037, (0.281, 0.056, 1.235), 2.871),
                    (-0.414, 0.122, (0.281, 0.056, 1.235), 2.871),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "oren_lusk_last_calendarer":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 1.001))
        c.data.ortho_scale = 2.298
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "mira_drel_bearer_of_margin_four":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.055, 1.063), 2.389),
                    (1.454, 0.047, (0, -0.055, 1.063), 2.389),
                    (3.14, 0.037, (0, -0.055, 1.063), 2.389),
                    (-0.46, 0.139, (0, -0.055, 1.063), 2.389),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "fenn_vargo_counter_of_teeth":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.119, 0.037, (0.006, -0.042, 1.042), 2.369),
                    (1.431, 0.064, (0.006, -0.042, 1.042), 2.369),
                    (3.14, 0.037, (0.006, -0.042, 1.042), 2.369),
                    (-0.617, 0.141, (0.006, -0.042, 1.042), 2.369),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "pella_vein_keeper_of_last_failure":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.101, 0.134, (0.107, -0.051, 1.049), 2.531),
                    (1.431, 0.064, (0.107, -0.051, 1.049), 2.531),
                    (3.132, 0.107, (0.107, -0.051, 1.049), 2.531),
                    (-0.617, 0.141, (0.107, -0.051, 1.049), 2.531),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "solenne_marrow_child_of_both_skies":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.233, (0, 0.137, 0.913), 2.789),
                    (1.571, 0.176, (0, 0.137, 0.913), 2.789),
                    (3.14, 0.301, (0, 0.137, 0.913), 2.789),
                    (0.425, 0.39, (0, 0.137, 0.913), 2.789),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "roa_nullstreet_seventh_tenant":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.055, 1.063), 2.389),
                    (1.454, 0.047, (0, -0.055, 1.063), 2.389),
                    (3.14, 0.037, (0, -0.055, 1.063), 2.389),
                    (-0.46, 0.139, (0, -0.055, 1.063), 2.389),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "bek_tallow_patient_zero_of_policy":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.076, 1.056), 2.462),
                    (1.346, 0.074, (0.01, -0.076, 1.056), 2.462),
                    (3.042, 0.056, (0.01, -0.076, 1.056), 2.462),
                    (0.452, 0.168, (0.01, -0.076, 1.056), 2.462),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "pell_nacreyear_road_witness":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.167, 0.058, (0, -0.116, 0.737), 1.723),
                    (1.454, 0.047, (0, -0.116, 0.737), 1.723),
                    (3.14, 0.037, (0, -0.116, 0.737), 1.723),
                    (0.721, 0.166, (0, -0.116, 0.737), 1.723),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "gannet_triune_veto_clerk":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 1.046))
        c.data.ortho_scale = 2.448
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "roen_fitch_dusk_gardener":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, 0.027, 1.056), 2.462),
                    (1.346, 0.074, (0.01, 0.027, 1.056), 2.462),
                    (3.042, 0.056, (0.01, 0.027, 1.056), 2.462),
                    (0.452, 0.168, (0.01, 0.027, 1.056), 2.462),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "tima_vale_twice_born":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.041), 2.49),
                    (1.571, 0.066, (0, 0, 1.041), 2.49),
                    (3.14, 0.041, (0, 0, 1.041), 2.49),
                    (0.614, 0.113, (0, 0, 1.041), 2.49),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "parn_exit_law":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 1.046))
        c.data.ortho_scale = 2.448
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "meret_spall_night_engineer":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.096, 0.048, (0, -0.046, 1.049), 2.384),
                    (1.454, 0.047, (0, -0.046, 1.049), 2.384),
                    (3.14, 0.037, (0, -0.046, 1.049), 2.384),
                    (-0.601, 0.169, (0, -0.046, 1.049), 2.384),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "bessa_vein_weather_bailiff":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.068, 0.043, (0.064, -0.037, 1.071), 2.483),
                    (1.431, 0.064, (0.064, -0.037, 1.071), 2.483),
                    (3.14, 0.037, (0.064, -0.037, 1.071), 2.483),
                    (-0.617, 0.141, (0.064, -0.037, 1.071), 2.483),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "nell_orrery_minute_widow":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.055, 1.063), 2.389),
                    (1.454, 0.047, (0, -0.055, 1.063), 2.389),
                    (3.14, 0.037, (0, -0.055, 1.063), 2.389),
                    (-0.46, 0.139, (0, -0.055, 1.063), 2.389),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "vekh_tallowmouth_appetite_assessor":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.056), 2.462),
                    (1.346, 0.074, (0.01, -0.063, 1.056), 2.462),
                    (3.042, 0.056, (0.01, -0.063, 1.056), 2.462),
                    (0.452, 0.168, (0.01, -0.063, 1.056), 2.462),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "cera_invi_probate_advocate":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0.056, 0, 1.061), 2.51),
                    (1.571, 0.074, (0.056, 0, 1.061), 2.51),
                    (3.14, 0.057, (0.056, 0, 1.061), 2.51),
                    (-0.574, 0.115, (0.056, 0, 1.061), 2.51),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "iro_pennant_without_wind":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.041, 1.128))
        c.data.ortho_scale = 2.738
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "dara_kest_heat_mourner":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.096, 0.048, (0, -0.046, 1.049), 2.384),
                    (1.454, 0.047, (0, -0.046, 1.049), 2.384),
                    (3.14, 0.037, (0, -0.046, 1.049), 2.384),
                    (-0.601, 0.169, (0, -0.046, 1.049), 2.384),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "moth_winn_surname_ferryman":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.181, 0.091, (0.097, -0.097, 1.092), 2.574),
                    (1.431, 0.064, (0.097, -0.097, 1.092), 2.574),
                    (3.14, 0.037, (0.097, -0.097, 1.092), 2.574),
                    (-0.617, 0.141, (0.097, -0.097, 1.092), 2.574),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "mayor_sile_rusk_chimney_elected":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.055, 1.063), 2.389),
                    (1.454, 0.047, (0, -0.055, 1.063), 2.389),
                    (3.14, 0.037, (0, -0.055, 1.063), 2.389),
                    (-0.46, 0.139, (0, -0.055, 1.063), 2.389),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "linen_moth":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.018, 0.042, (0, 0.048, 1.172), 4.887),
                    (1.356, 0.091, (0, 0.118, 1.161), 3.128),
                    (3.117, 0.046, (0, 0.093, 1.169), 4.878),
                    (0.671, 0.136, (0, 0.119, 1.196), 4.623),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "basin_skate":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.427, (0, 0.174, 0.758), 3.244),
                    (1.571, 0.241, (0, 0.174, 0.758), 3.244),
                    (3.14, 0.637, (0, 0.174, 0.758), 3.244),
                    (0.683, 0.789, (0, 0.174, 0.758), 3.244),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "chalice_adder":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.227, 0.187, (0, -0.127, 0.814), 2.227),
                    (1.421, 0.216, (0, -0.166, 0.813), 2.352),
                    (3.017, 0.216, (0, -0.078, 0.827), 2.232),
                    (0.866, 0.214, (0, -0.162, 0.791), 2.296),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "cradle_spider":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.363, 0.507, (0, -0.121, 1.05), 4.064),
                    (-1.352, 0.265, (0, -0.121, 1.05), 4.064),
                    (3.394, 0.413, (0, -0.121, 1.05), 4.064),
                    (0.697, 0.617, (0, -0.121, 1.05), 4.41),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "mercy_heron":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, 0.03, 1.383), 3.25),
                    (1.37, 0.047, (0, 0.03, 1.383), 3.25),
                    (3.14, 0.037, (0, 0.03, 1.383), 3.25),
                    (0.548, 0.151, (0, 0.03, 1.383), 3.25),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "ader_coil_deaf_bellwright":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.056), 2.462),
                    (1.346, 0.074, (0.01, -0.063, 1.056), 2.462),
                    (3.042, 0.056, (0.01, -0.063, 1.056), 2.462),
                    (0.452, 0.168, (0.01, -0.063, 1.056), 2.462),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "elian_brine_mirror_husband":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0.136, 0, 1.093), 2.749),
                    (1.571, 0.074, (0.136, 0, 1.093), 2.749),
                    (3.14, 0.057, (0.136, 0, 1.093), 2.749),
                    (-0.391, 0.234, (0.136, 0, 1.093), 2.749),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "latch_vey_counterfactual_lamplighter":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 1.046))
        c.data.ortho_scale = 2.448
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "leto_fain_custodian_unclaimed_symptoms":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.096, 0.048, (0, -0.046, 1.049), 2.384),
                    (1.454, 0.047, (0, -0.046, 1.049), 2.384),
                    (3.14, 0.037, (0, -0.046, 1.049), 2.384),
                    (-0.601, 0.169, (0, -0.046, 1.049), 2.384),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "drom_hesh_boundary_host":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.181, 0.091, (0, 0.104, 1.079), 2.539),
                    (1.431, 0.064, (0, 0.104, 1.079), 2.539),
                    (3.14, 0.037, (0, 0.104, 1.079), 2.539),
                    (-0.617, 0.141, (0, 0.104, 1.079), 2.539),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "sorel_vane_pilot_dry_anchors":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.055, 1.063), 2.389),
                    (1.454, 0.047, (0, -0.055, 1.063), 2.389),
                    (3.14, 0.037, (0, -0.055, 1.063), 2.389),
                    (-0.46, 0.139, (0, -0.055, 1.063), 2.389),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "mera_wold_keeper_borrowed_sight":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.016, 0.032, (0.143, 0.136, 1.056), 2.572),
                    (1.346, 0.074, (0.143, 0.136, 1.056), 2.572),
                    (3.042, 0.056, (0.143, 0.136, 1.056), 2.572),
                    (-0.372, 0.168, (0.143, 0.136, 1.056), 2.572),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "pera_knell_architect_word_before":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0.056, 0, 1.061), 2.498),
                    (1.571, 0.074, (0.056, 0, 1.061), 2.498),
                    (3.14, 0.057, (0.056, 0, 1.061), 2.498),
                    (-0.511, 0.28, (0.056, 0, 1.061), 2.498),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "nerin_quay_diver_missing_toll":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 0.985))
        c.data.ortho_scale = 2.31
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "vela_shale_surveyor_owns_no_ground":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.096, 0.048, (0, -0.046, 1.049), 2.384),
                    (1.454, 0.047, (0, -0.046, 1.049), 2.384),
                    (3.14, 0.037, (0, -0.046, 1.049), 2.384),
                    (-0.601, 0.169, (0, -0.046, 1.049), 2.384),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "vara_oss_stiller_last_returns":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.181, 0.091, (0.037, 0.064, 1.051), 2.516),
                    (1.431, 0.064, (0.037, 0.064, 1.051), 2.516),
                    (3.14, 0.037, (0.037, 0.064, 1.051), 2.516),
                    (-0.617, 0.141, (0.037, 0.064, 1.051), 2.516),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "senn_avir_residue_orderly":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.055, 1.063), 2.389),
                    (1.454, 0.047, (0, -0.055, 1.063), 2.389),
                    (3.14, 0.037, (0, -0.055, 1.063), 2.389),
                    (-0.46, 0.139, (0, -0.055, 1.063), 2.389),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "orra_dell_night_invitations":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.096, 0.048, (0, -0.046, 1.049), 2.384),
                    (1.454, 0.047, (0, -0.046, 1.049), 2.384),
                    (3.14, 0.037, (0, -0.046, 1.049), 2.384),
                    (-0.601, 0.169, (0, -0.046, 1.049), 2.384),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "pel_reed_safe_cell_keeper":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0.056, 0, 1.061), 2.51),
                    (1.571, 0.074, (0.056, 0, 1.061), 2.51),
                    (3.14, 0.057, (0.056, 0, 1.061), 2.51),
                    (-0.574, 0.115, (0.056, 0, 1.061), 2.51),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "iress_pike_thaw_witness":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.181, 0.091, (0.042, 0.041, 1.073), 2.564),
                    (1.431, 0.064, (0.042, 0.041, 1.073), 2.564),
                    (3.14, 0.037, (0.042, 0.041, 1.073), 2.564),
                    (-0.617, 0.141, (0.042, 0.041, 1.073), 2.564),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "mora_quay_dry_berth_steward":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 1.014))
        c.data.ortho_scale = 2.435
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "brin_oss_return_water_carrier":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.055, 1.063), 2.389),
                    (1.454, 0.047, (0, -0.055, 1.063), 2.389),
                    (3.14, 0.037, (0, -0.055, 1.063), 2.389),
                    (-0.46, 0.139, (0, -0.055, 1.063), 2.389),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "rin_waymark":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.096, 0.048, (0, -0.046, 1.106), 2.678),
                    (1.454, 0.047, (0, -0.046, 1.106), 2.678),
                    (3.14, 0.037, (0, -0.046, 1.106), 2.678),
                    (-0.601, 0.169, (0, -0.046, 1.106), 2.678),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "elo_veer":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0.056, 0, 1.061), 2.51),
                    (1.571, 0.074, (0.056, 0, 1.061), 2.51),
                    (3.14, 0.057, (0.056, 0, 1.061), 2.51),
                    (-0.574, 0.115, (0.056, 0, 1.061), 2.51),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "ilse_crow":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.181, 0.091, (-0.031, -0.093, 1.036), 2.413),
                    (1.431, 0.064, (-0.031, -0.093, 1.036), 2.413),
                    (3.14, 0.037, (-0.031, -0.093, 1.036), 2.413),
                    (-0.617, 0.141, (-0.031, -0.093, 1.036), 2.413),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "garran_low":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 1.091))
        c.data.ortho_scale = 2.481
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "orris_pale":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.055, 1.063), 2.389),
                    (1.454, 0.047, (0, -0.055, 1.063), 2.389),
                    (3.14, 0.037, (0, -0.055, 1.063), 2.389),
                    (-0.46, 0.139, (0, -0.055, 1.063), 2.389),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "ledger_crawler":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.541, 0.446, (0, -0.021, 0.766), 3.16),
                    (1.387, 0.226, (0, -0.021, 0.766), 3.16),
                    (3.543, 0.336, (0, -0.021, 0.766), 3.16),
                    (-0.681, 0.552, (0, -0.021, 0.766), 3.16),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "cinder_mourner":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0.056, 0, 1.061), 2.51),
                    (1.571, 0.074, (0.056, 0, 1.061), 2.51),
                    (3.14, 0.057, (0.056, 0, 1.061), 2.51),
                    (-0.574, 0.115, (0.056, 0, 1.061), 2.51),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "tagless_stalker":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.181, 0.091, (0.187, 0.113, 1.069), 2.849),
                    (1.431, 0.064, (0.187, 0.113, 1.069), 2.849),
                    (3.14, 0.037, (0.187, 0.113, 1.069), 2.849),
                    (-0.617, 0.141, (0.187, 0.113, 1.207), 2.978),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "cairn_hound":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.173, 0.093, (0, -0.149, 0.769), 2.174),
                    (1.444, 0.132, (0, 0.07, 0.787), 3.214),
                    (3.028, 0.193, (0, 0.371, 0.751), 2.334),
                    (0.891, 0.211, (0, 0.046, 0.793), 2.891),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "mirebound":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 1.259))
        c.data.ortho_scale = 2.958
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "vestry_drifter":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.055, 1.063), 2.389),
                    (1.454, 0.047, (0, 0.19, 1.063), 2.46),
                    (3.14, 0.037, (0, -0.055, 1.063), 2.389),
                    (-0.46, 0.139, (0, -0.055, 1.063), 2.389),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "sexton_below":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.055, 1.063), 2.389),
                    (1.454, 0.047, (0, 0.19, 1.063), 2.46),
                    (3.14, 0.037, (0, -0.055, 1.063), 2.389),
                    (-0.46, 0.139, (0, -0.055, 1.063), 2.389),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "parish_that_walks":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.446, 0.226, (0, 0.117, 1.786), 4.42),
                    (1.387, 0.226, (0, 0.117, 1.786), 4.42),
                    (3.543, 0.284, (0, 0.117, 1.786), 4.42),
                    (-0.681, 0.287, (0, 0.117, 1.786), 4.42),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "quenchless_smith":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0.056, 0, 1.061), 2.51),
                    (1.571, 0.074, (0.056, 0, 1.061), 2.51),
                    (3.14, 0.057, (0.056, 0, 1.061), 2.51),
                    (-0.574, 0.115, (0.056, 0, 1.061), 2.51),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "kiln_knight_rusk":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.181, 0.091, (0, -0.046, 1.809), 4.251),
                    (1.431, 0.064, (0, -0.046, 1.809), 4.251),
                    (3.14, 0.037, (0, -0.046, 1.809), 4.251),
                    (-0.617, 0.141, (0, -0.046, 1.809), 4.251),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "shard_tick":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 0.635))
        c.data.ortho_scale = 2.671
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.927 if name == "combat" else 0.432))
            * 3
        )
    if path.name == "glasswood_hart":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.173, 0.093, (0, -0.149, 1.301), 3.164),
                    (1.444, 0.132, (0, -0.073, 1.306), 3.271),
                    (3.028, 0.121, (0, 0.134, 1.334), 3.267),
                    (0.891, 0.211, (0, -0.146, 1.316), 3.479),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "vow_sweeper":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.055, 1.063), 2.389),
                    (1.454, 0.047, (0, 0.19, 1.063), 2.46),
                    (3.14, 0.037, (0, -0.055, 1.063), 2.389),
                    (-0.46, 0.139, (0, -0.055, 1.063), 2.389),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "urn_whisper":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.043, 1.394), 3.126),
                    (1.84, 0.166, (0, -0.043, 1.394), 3.126),
                    (3.14, 0.037, (0, -0.043, 1.394), 3.126),
                    (0.563, 0.177, (0, -0.043, 1.394), 3.126),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "wall_canticle":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.347, 0.123, (0, 0.021, 1.372), 3.4),
                    (1.257, 0.174, (0, 0.021, 1.372), 3.4),
                    (3.581, 0.149, (0, 0.021, 1.372), 3.4),
                    (-0.681, 0.552, (0, 0.021, 1.372), 3.4),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "resonance_beadle":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.073, (0, 0, 1.191), 2.641),
                    (1.571, 0.144, (0, 0, 1.191), 2.641),
                    (3.14, 0.152, (0, 0, 1.191), 2.641),
                    (0.764, 0.316, (0, 0, 1.191), 2.641),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "stone_soprano":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.465, 0.129, (0, -0.059, 1.487), 3.033),
                    (1.431, 0.064, (0, -0.059, 1.487), 3.033),
                    (3.14, 0.037, (0, -0.059, 1.487), 3.033),
                    (-0.617, 0.141, (0, -0.059, 1.487), 3.033),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "cantor_oss":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 1.443))
        c.data.ortho_scale = 3.39
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "finger_mice":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.043, 1.318), 3.066),
                    (1.267, 0.24, (0, -0.043, 1.318), 3.066),
                    (3.14, 0.037, (0, -0.043, 1.318), 3.066),
                    (0.563, 0.177, (0, -0.043, 1.318), 3.066),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "verdigris_ringer":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0.056, 0, 1.061), 2.51),
                    (1.571, 0.074, (0.056, 0, 1.061), 2.51),
                    (3.14, 0.057, (0.056, 0, 1.061), 2.51),
                    (-0.574, 0.115, (0.056, 0, 1.061), 2.51),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "memory_carillonneur":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.055, 1.063), 2.389),
                    (1.454, 0.047, (0, 0.19, 1.063), 2.46),
                    (3.14, 0.037, (0, -0.055, 1.063), 2.389),
                    (-0.46, 0.139, (0, -0.055, 1.063), 2.389),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "dusk_toll_collector":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.181, 0.091, (0, -0.046, 1.624), 3.663),
                    (1.431, 0.064, (0, -0.046, 1.624), 3.663),
                    (3.14, 0.037, (0, -0.046, 1.624), 3.663),
                    (-0.617, 0.141, (0, -0.046, 1.624), 3.663),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "admiral_of_the_inland_tide":
        a = {"front": 0.414, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 1.211))
        c.data.ortho_scale = 3.987
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.297 if name == "combat" else 0.164))
            * 3
        )
    if path.name == "wicket_eater":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.527, 0.166, (0, -0.016, 1.21), 2.847),
                    (1.398, 0.129, (0, -0.016, 1.21), 2.847),
                    (3.611, 0.166, (0, -0.016, 1.21), 2.847),
                    (0.443, 0.286, (0, -0.016, 1.21), 2.847),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "smoke_notary":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.055, 1.063), 2.389),
                    (1.454, 0.047, (0, 0.19, 1.063), 2.46),
                    (3.14, 0.037, (0, -0.055, 1.063), 2.389),
                    (-0.46, 0.139, (0, -0.055, 1.063), 2.389),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "trench_waif":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.181, 0.091, (0, -0.046, 1.021), 2.413),
                    (1.431, 0.064, (0, -0.046, 1.021), 2.413),
                    (3.14, 0.037, (0, -0.046, 1.021), 2.413),
                    (-0.617, 0.141, (0, -0.046, 1.021), 2.413),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "tide_sacristan":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.139), 2.69),
                    (1.571, 0.074, (0, 0, 1.139), 2.69),
                    (3.14, 0.057, (0, 0, 1.139), 2.69),
                    (-0.574, 0.115, (0, 0, 1.139), 2.69),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "wicker_child":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.416, 0.091, (0.112, -0.021, 0.847), 2.161),
                    (1.397, 0.163, (0.112, -0.021, 0.847), 2.161),
                    (3.341, 0.178, (0.112, -0.021, 0.847), 2.161),
                    (-0.721, 0.231, (0.112, -0.021, 0.847), 2.161),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "knot_leg_magus":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 1.258))
        c.data.ortho_scale = 3.07
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "furnace_louse":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.043, 0.574), 2.979),
                    (1.463, 0.119, (0, -0.043, 0.574), 2.979),
                    (3.14, -0.21, (0, -0.043, 0.574), 2.979),
                    (0.728, 0.567, (0, -0.043, 0.574), 2.979),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "clinker_page":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.181, 0.091, (0, -0.046, 1.171), 2.696),
                    (1.431, 0.064, (0, -0.046, 1.171), 2.696),
                    (3.14, 0.037, (0, -0.046, 1.171), 2.696),
                    (-0.617, 0.141, (0, -0.046, 1.171), 2.696),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "mute_porter":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.065), 2.46),
                    (1.571, 0.074, (0, 0, 1.065), 2.46),
                    (3.14, 0.057, (0, 0, 1.065), 2.46),
                    (-0.574, 0.115, (0, 0, 1.065), 2.46),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "pause_inquisitor":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.055, 1.063), 2.389),
                    (1.454, 0.047, (0, 0.19, 1.063), 2.46),
                    (3.14, 0.037, (0, -0.055, 1.063), 2.389),
                    (-0.46, 0.139, (0, -0.055, 1.063), 2.389),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "breathless_note":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.319, 0.091, (0.021, -0.021, 1.191), 2.836),
                    (1.429, 0.171, (0.021, -0.021, 1.191), 2.836),
                    (3.412, 0.137, (0.021, -0.021, 1.191), 2.836),
                    (-0.546, 0.239, (0.021, -0.021, 1.191), 2.836),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "interval_thief":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 1.112))
        c.data.ortho_scale = 3.154
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "tooth_rook":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.043, 0.968), 2.254),
                    (1.422, 0.103, (0, -0.043, 0.968), 2.49),
                    (3.14, 0.037, (0, -0.043, 0.968), 2.254),
                    (-0.71, 0.199, (0, -0.043, 0.968), 2.254),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "marrow_factor":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 1.211))
        c.data.ortho_scale = 3.423
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "pelvis_paladin":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.181, 0.091, (0, -0.046, 1.323), 3.316),
                    (1.314, 0.064, (0, -0.046, 1.323), 3.316),
                    (3.14, 0.037, (0, -0.046, 1.323), 3.316),
                    (-0.617, 0.141, (0, -0.046, 1.323), 3.316),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "rope_larva":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.043, 1.364), 2.996),
                    (1.256, 0.143, (0, -0.043, 1.364), 2.996),
                    (3.14, 0.037, (0, -0.043, 1.364), 2.996),
                    (-0.611, 0.153, (0, -0.043, 1.364), 2.996),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "echo_sutler":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.055, 1.063), 2.389),
                    (1.454, 0.047, (0, 0.19, 1.063), 2.46),
                    (3.14, 0.037, (0, -0.055, 1.063), 2.389),
                    (-0.46, 0.139, (0, -0.055, 1.063), 2.389),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "vesper_engine":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.357, 0.157, (0, 0.037, 1.429), 3.953),
                    (1.323, 0.163, (0, 0.037, 1.429), 3.953),
                    (3.432, 0.178, (0, 0.037, 1.429), 3.953),
                    (-0.553, 0.194, (0, 0.037, 1.429), 3.953),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "needle_pilgrim":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.073, (0, 0, 1.169), 2.812),
                    (1.571, 0.144, (0, 0, 1.169), 2.812),
                    (3.14, 0.152, (0, 0, 1.169), 2.812),
                    (0.764, 0.316, (0, 0, 1.169), 2.812),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "compass_slug":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.043, 0.873), 3.083),
                    (1.467, 0.13, (0, -0.043, 0.873), 3.083),
                    (3.14, 0.037, (0, -0.043, 0.873), 3.083),
                    (-0.991, 0.221, (0, -0.043, 0.873), 3.083),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "keel_crawler":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 0.688))
        c.data.ortho_scale = 3.814 if name == "combat" else 3.373
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.783 if name == "combat" else 0.426))
            * 3
        )
    if path.name == "sheet_orderly":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.437, 0.229, (0, -0.046, 0.846), 3.096),
                    (1.391, 0.191, (0, -0.046, 0.846), 3.096),
                    (3.14, 0.037, (0, -0.046, 0.846), 3.096),
                    (-1.083, 0.317, (0, -0.046, 0.846), 3.096),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "wax_nurse":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.046), 2.436),
                    (1.571, 0.074, (0, 0, 1.046), 2.436),
                    (3.14, 0.057, (0, 0, 1.046), 2.436),
                    (-0.574, 0.115, (0, 0, 1.046), 2.436),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "matron_empty_beds":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.055, 1.231), 3.15),
                    (1.454, 0.047, (0, 0.19, 1.231), 2.94),
                    (3.14, 0.037, (0, -0.055, 1.231), 3.15),
                    (-0.46, 0.139, (0, -0.055, 1.231), 3.15),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "house_that_cares":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.519, 0.073, (0, 0.037, 1.583), 5.462),
                    (1.333, 0.161, (0, 0.037, 1.583), 5.462),
                    (3.731, 0.166, (0, 0.037, 1.583), 5.462),
                    (0.583, 0.293, (0, 0.037, 1.583), 5.462),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "drawerling":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.043, 0.54), 2.672),
                    (1.445, 0.151, (0, -0.043, 0.54), 2.672),
                    (3.14, 0.037, (0, -0.043, 0.54), 2.672),
                    (-0.69, 0.191, (0, -0.043, 0.54), 2.672),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "folded_registrar":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.032, (0, -0.055, 1.29), 3.31),
                    (1.454, 0.047, (0, -0.49, 1.29), 3.01),
                    (3.14, 0.037, (0, -0.055, 1.29), 3.31),
                    (-0.46, 0.139, (0, -0.055, 1.29), 3.31),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "master_cubit":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.328, 0.091, (0, -0.046, 1.692), 3.994),
                    (1.331, 0.064, (0, -0.046, 1.692), 3.994),
                    (3.14, 0.037, (0, -0.046, 1.692), 3.994),
                    (-0.617, 0.141, (0, -0.046, 1.692), 3.994),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "puddle_face":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 2.581, (0, 0, 0.076), 2.671),
                    (1.571, 0.561, (0, 0, 0.076), 2.671),
                    (3.14, 1.511, (0, 0, 0.076), 2.671),
                    (0.514, 1.141, (0, 0, 0.076), 2.671),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "river_remembers_backward":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 1.32))
        c.data.ortho_scale = 3.821
        c.location = (
            p
            + Vector(
                (
                    math.sin(a),
                    -math.cos(a),
                    0.423 if name == "combat" else 0.927 if name == "front" else 0.291,
                )
            )
            * 3
        )
    if path.name == "empty_caravan":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.339, 0.73, (0, -0.097, 0.597), 5.391),
                    (1.377, 0.432, (0, -0.097, 0.597), 5.391),
                    (3.463, 0.531, (0, -0.097, 0.597), 5.391),
                    (-0.641, 0.722, (0, -0.097, 0.597), 5.391),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "destination_erased":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.118, (0, -0.055, 1.463), 3.47),
                    (1.454, 0.047, (0, 0.0, 1.463), 3.47),
                    (3.14, 0.037, (0, -0.055, 1.463), 3.47),
                    (0.67, 0.191, (0, -0.055, 1.463), 3.47),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "sleeve_crawler":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.043, 0.959), 3.399),
                    (1.47, 0.166, (0, -0.043, 0.959), 3.399),
                    (3.14, 0.037, (0, -0.043, 0.959), 3.399),
                    (0.563, 0.177, (0, -0.043, 0.959), 3.399),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "hollow_smelter":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.181, 0.091, (0, -0.046, 1.441), 3.361),
                    (1.431, 0.064, (0, -0.046, 1.441), 3.361),
                    (3.14, 0.037, (0, -0.046, 1.441), 3.361),
                    (-0.617, 0.141, (0, -0.046, 1.441), 3.361),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "ninth_breath_collector":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.073, (0, 0, 1.236), 2.769),
                    (1.571, 0.144, (0, 0, 1.236), 2.769),
                    (3.14, 0.152, (0, 0, 1.236), 2.769),
                    (0.764, 0.316, (0, 0, 1.236), 2.769),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "lung_tax_office":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 1.294))
        c.data.ortho_scale = 4.21
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.411 if name == "combat" else 0.139))
            * 3
        )
    if path.name == "eastmost_penitent":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (1.048, 0.29, (0, -1.117, 0.72), 4.51),
                    (1.559, 0.107, (0, -1.117, 0.72), 4.51),
                    (4.301, 0.317, (0, -1.117, 0.72), 4.51),
                    (-0.849, 0.427, (0, -1.117, 0.72), 4.51),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "grave_cap":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.118, (0, -0.055, 1.21), 2.91),
                    (1.454, 0.047, (0, 0.0, 1.21), 2.91),
                    (3.14, 0.037, (0, -0.055, 1.21), 2.91),
                    (0.67, 0.191, (0, -0.055, 1.21), 2.91),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "nerve_gardener":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.043, 1.113), 2.639),
                    (1.387, 0.166, (0, -0.043, 1.113), 2.639),
                    (3.14, 0.037, (0, -0.043, 1.113), 2.639),
                    (0.563, 0.177, (0, -0.043, 1.113), 2.639),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "communion_walker":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (0, -0.046, 1.661), 3.936),
                    (1.457, 0.064, (0, -0.046, 1.661), 3.936),
                    (3.14, 0.037, (0, -0.046, 1.661), 3.936),
                    (-0.617, 0.141, (0, -0.046, 1.661), 3.936),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "orchard_below":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.116, (0, 0, 1.394), 4.153),
                    (1.571, 0.218, (0, 0, 1.394), 4.153),
                    (3.14, 0.211, (0, 0, 1.394), 4.153),
                    (0.764, 0.393, (0, 0, 1.394), 4.153),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "hawser_hand":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, 0.312, 0.509))
        c.data.ortho_scale = 3.647
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.998 if name == "combat" else 0.596))
            * 3
        )
    if path.name == "hinge_widow":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.428, 0.157, (0, -0.036, 1.271), 3.572),
                    (1.384, 0.158, (0, -0.036, 1.271), 3.572),
                    (3.481, 0.197, (0, -0.036, 1.271), 3.572),
                    (0.562, 0.332, (0, -0.036, 1.271), 3.572),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "lanternhind":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.118, (0, -0.17, 1.37), 3.34),
                    (1.454, 0.047, (0, 0.0, 1.37), 3.34),
                    (3.14, 0.037, (0, -0.17, 1.37), 3.34),
                    (0.67, 0.191, (0, -0.17, 1.37), 3.34),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "folio_heron":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.043, 1.201), 3.216),
                    (1.487, 0.166, (0, -0.043, 1.201), 3.216),
                    (3.14, 0.037, (0, -0.043, 1.201), 3.216),
                    (0.563, 0.177, (0, -0.043, 1.201), 3.216),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "bootlace_leveret":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.249, 0.071, (0, -0.046, 0.746), 2.134),
                    (1.417, 0.064, (0, -0.046, 0.746), 2.134),
                    (3.14, 0.037, (0, -0.046, 0.746), 2.134),
                    (-0.617, 0.141, (0, -0.046, 0.746), 2.134),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "castfin":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.746, (0, 0, 0.397), 3.671),
                    (1.571, 0.281, (0, 0, 0.397), 3.671),
                    (3.14, 0.779, (0, 0, 0.397), 3.671),
                    (0.764, 1.143, (0, 0, 0.397), 3.671),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "weir_mother":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, 0.181, 0.912))
        c.data.ortho_scale = 3.638
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.337 if name == "combat" else 0.137))
            * 3
        )
    if path.name == "anther_barge":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.821, 0.266, (0, -0.139, 0.857), 3.474),
                    (1.48, 0.223, (0, -0.139, 0.857), 3.474),
                    (3.471, 0.337, (0, -0.139, 0.857), 3.474),
                    (-0.669, 0.424, (0, -0.139, 0.857), 3.474),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "vowel_eel":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.118, (0, -0.183, 1.23), 3.44),
                    (1.454, 0.047, (0, -0.21, 1.23), 3.44),
                    (3.14, 0.037, (0, -0.183, 1.23), 3.44),
                    (1.05, 0.121, (0, -0.183, 1.23), 3.44),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "ladle_bough":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.043, 0.901), 3.132),
                    (1.431, 0.166, (0, -0.043, 0.901), 3.132),
                    (3.14, 0.037, (0, -0.043, 0.901), 3.132),
                    (0.563, 0.177, (0, -0.043, 0.901), 3.132),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "mortar_lung":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.347, 0.194, (0, -0.046, 0.521), 2.951),
                    (1.376, 0.197, (0, -0.046, 0.521), 2.951),
                    (3.261, 0.243, (0, -0.046, 0.521), 2.951),
                    (-0.872, 0.219, (-0.163, 0.131, 0.521), 3.163),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "chimney_ram":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.093, (0, 0, 1.134), 3.212),
                    (1.571, 0.119, (0, 0, 1.134), 3.212),
                    (3.14, 0.137, (0, 0, 1.134), 3.212),
                    (0.764, 0.316, (0, 0, 1.134), 3.212),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "quench_dancer":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 1.441))
        c.data.ortho_scale = 4.23
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.584 if name == "combat" else 0.271))
            * 3
        )
    if path.name == "vitrifier":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.643, 0.163, (0, 0.066, 1.116), 3.631),
                    (1.413, 0.172, (0, 0.066, 1.116), 3.631),
                    (3.413, 0.227, (0, 0.066, 1.116), 3.631),
                    (-0.552, 0.291, (0, 0.066, 1.116), 3.631),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "pew_auger":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.289, (0, -0.25, 0.784), 3.21),
                    (1.58, 0.047, (0, -0.34, 0.784), 3.21),
                    (3.14, 0.266, (0, -0.25, 0.784), 3.21),
                    (1.028, 0.403, (0, -0.25, 0.784), 3.21),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "escapement_nautilus":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.288, 1.169), 3.179),
                    (1.476, 0.166, (0, -0.288, 1.169), 3.179),
                    (3.14, 0.037, (0, -0.288, 1.169), 3.179),
                    (0.563, 0.177, (0, -0.288, 1.169), 3.179),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "candlewake_crane":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.512, 0.069, (0, -0.046, 1.387), 3.334),
                    (1.412, 0.074, (0, -0.046, 1.387), 3.334),
                    (3.501, 0.131, (0, -0.046, 1.387), 3.334),
                    (-1.017, 0.157, (0, -0.046, 1.387), 3.334),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "gloam_cricket":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.093, (0, 0, 0.857), 3.394),
                    (-1.571, 0.119, (0, 0, 0.857), 3.394),
                    (3.14, 0.137, (0, 0, 0.857), 3.394),
                    (-0.764, 0.316, (0, 0, 0.857), 3.394),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "halo_mole":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, 0.044, 0.567))
        c.data.ortho_scale = 3.078
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.414 if name == "combat" else 0.218))
            * 3
        )
    if path.name == "warp_shrew":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.861, 0.169, (0, 0.337, 0.686), 3.279),
                    (1.417, 0.148, (0, 0.337, 0.686), 3.279),
                    (3.739, 0.181, (0, 0.337, 0.686), 3.279),
                    (-0.693, 0.289, (0, 0.337, 0.686), 3.279),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "keelseed":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.079, (0, -0.055, 0.914), 2.83),
                    (1.454, 0.047, (0, 0.0, 0.914), 2.83),
                    (3.14, 0.238, (0, -0.055, 0.914), 2.83),
                    (0.963, 0.217, (0, -0.055, 0.914), 2.83),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "plummet_ray":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0.538, 0.34, 1.13), 5.181),
                    (1.488, 0.166, (0.114, 0.383, 1.13), 3.897),
                    (3.14, 0.037, (0.499, 0.367, 1.13), 5.067),
                    (0.563, 0.177, (0.622, 0.581, 1.13), 5.218),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "capstan_octopus":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.332, 0.276, (-0.08269, -0.18152, 0.41945), 2.99738),
                    (1.363, 0.271, (0.12393, 0.03427, 0.39966), 2.97767),
                    (3.161, 0.319, (-0.17634, 0.11486, 0.27111), 2.67245),
                    (-0.841, 0.371, (-0.24515, -0.00294, 0.37089), 2.79293),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "graft_fox":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.129, (0, 0, 0.637), 2.963),
                    (-1.571, 0.119, (0, 0, 0.637), 2.963),
                    (3.14, 0.183, (0, 0, 0.637), 2.963),
                    (-0.946, 0.316, (0, 0, 0.637), 2.963),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "counterpoise_frog":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 0.721))
        c.data.ortho_scale = 2.883
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.398 if name == "combat" else 0.137))
            * 3
        )
    if path.name == "marrow_mouse":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (1.039, 0.171, (0.118, 0.011, 0.504), 2.267),
                    (1.547, 0.128, (0.118, 0.011, 0.504), 2.267),
                    (3.771, 0.181, (0.118, 0.011, 0.504), 2.267),
                    (0.643, 0.321, (0.118, 0.011, 0.504), 2.267),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "lintel_sow":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.089, (0, -0.055, 0.732), 2.94),
                    (1.454, 0.047, (0, 0.0, 0.732), 2.94),
                    (3.14, 0.236, (0, -0.055, 0.732), 2.94),
                    (0.839, 0.172, (0, -0.055, 0.732), 2.94),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "mott_vane":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 1.015), 2.294),
                    (1.454, 0.047, (0, 0.0, 1.015), 2.294),
                    (3.14, 0.041, (0, -0.03, 1.015), 2.294),
                    (-0.481, 0.105, (0, -0.03, 1.015), 2.294),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "wound_scribe_keth":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.043, 0.917), 3.354),
                    (1.398, 0.166, (0, -0.043, 0.917), 3.354),
                    (3.14, 0.037, (0, -0.043, 0.917), 3.354),
                    (0.563, 0.177, (0, -0.043, 0.917), 3.354),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "ilar_rook_unhoused_shadow":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.102, 0.056, (0, -0.046, 1.062), 2.462),
                    (1.316, 0.068, (0, -0.046, 1.062), 2.462),
                    (3.224, 0.077, (0, -0.046, 1.062), 2.462),
                    (-0.617, 0.141, (0, -0.046, 1.062), 2.462),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "davren_holt_widower_of_unrecorded_wife":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.021), 2.399),
                    (1.571, 0.074, (0, 0, 1.021), 2.399),
                    (3.14, 0.057, (0, 0, 1.021), 2.399),
                    (-0.391, 0.234, (0, 0, 1.021), 2.399),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "mara_quoin_counter_deed":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 0.985))
        c.data.ortho_scale = 2.31
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "jorem_mortality_bearer":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.056), 2.462),
                    (1.346, 0.074, (0.01, -0.063, 1.056), 2.462),
                    (3.042, 0.056, (0.01, -0.063, 1.056), 2.462),
                    (0.452, 0.168, (0.01, -0.063, 1.056), 2.462),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "lichen_back":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.118, (0, -0.055, 1.21), 3.89),
                    (1.454, 0.047, (0, 0.0, 1.21), 3.89),
                    (3.14, 0.037, (0, -0.055, 1.21), 3.89),
                    (0.977, 0.173, (0, -0.055, 1.21), 3.89),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "graveheat_matron":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.043, 1.173), 3.637),
                    (1.484, 0.166, (0, -0.043, 1.173), 3.637),
                    (3.14, 0.037, (0, -0.043, 1.173), 3.637),
                    (0.563, 0.177, (0, -0.043, 1.173), 3.637),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "antlered_cairn":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (0, -0.042, 1.923), 4.98),
                    (1.457, 0.064, (0, -0.042, 1.923), 4.98),
                    (3.14, 0.037, (0, -0.042, 1.923), 4.98),
                    (-0.617, 0.141, (0, -0.042, 1.923), 4.98),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "widow_in_the_glass":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.073, (0, 0, 1.642), 4.579),
                    (1.571, 0.299, (0, 0, 1.642), 4.579),
                    (3.14, 0.152, (0, 0, 1.642), 4.579),
                    (-0.537, 0.397, (0, 0, 1.642), 4.579),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "prior_cord":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 0.985))
        c.data.ortho_scale = 2.435
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "ribcage_screecher":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.079, 0.151, (0, -0.054, 0.931), 2.94),
                    (1.497, 0.157, (0, -0.054, 0.931), 2.94),
                    (3.318, 0.171, (0, -0.054, 0.931), 2.94),
                    (-0.588, 0.339, (0, -0.054, 0.931), 2.94),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "borrowed_spine":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.118, (0, -0.055, 1.287), 3.91),
                    (1.454, 0.047, (0, 0.0, 1.287), 3.91),
                    (3.14, 0.037, (0, -0.055, 1.287), 3.91),
                    (0.67, 0.191, (0, -0.055, 1.287), 3.91),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "reliquary_millipede":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.566, 0.067, (0, -0.043, 0.71), 4.594),
                    (1.483, 0.166, (0, -0.043, 0.71), 4.594),
                    (3.598, 0.037, (0, -0.043, 0.71), 4.594),
                    (1.067, 0.177, (0, -0.043, 0.71), 4.594),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "ropewalker":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (0, -0.031, 1.788), 3.976),
                    (1.457, 0.064, (0, -0.031, 1.788), 3.976),
                    (3.14, 0.037, (0, -0.031, 1.788), 3.976),
                    (-0.617, 0.141, (0, -0.031, 1.788), 3.976),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "clapper_squire":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0.056, 0, 1.061), 2.51),
                    (1.571, 0.074, (0.056, 0, 1.061), 2.51),
                    (3.14, 0.057, (0.056, 0, 1.061), 2.51),
                    (-0.574, 0.115, (0.056, 0, 1.061), 2.51),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "bell_without_tower":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 0.827))
        c.data.ortho_scale = 2.156
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "coral_knuckle":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.492, 0.169, (0, -0.054, 1.352), 3.254),
                    (1.497, 0.157, (0, -0.054, 1.352), 3.254),
                    (3.378, 0.178, (0, -0.054, 1.352), 3.254),
                    (-0.588, 0.339, (0, -0.054, 1.352), 3.254),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "flint_pelt":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.118, (0, -0.055, 0.937), 3.93),
                    (1.454, 0.047, (0, 0.0, 0.937), 3.93),
                    (3.14, 0.037, (0, -0.055, 0.937), 3.93),
                    (1.013, 0.217, (0, -0.055, 0.937), 3.93),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "barrow_listener":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.078, 0.913), 3.714),
                    (1.433, 0.166, (0, -0.078, 0.913), 4.041),
                    (3.14, 0.037, (0, -0.078, 0.913), 3.714),
                    (0.563, 0.177, (0, -0.078, 0.913), 3.714),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "command_leech":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (0, -0.073, 1.027), 3.021),
                    (1.457, 0.064, (-0.04747, -0.52286, 0.9657), 3.85884),
                    (3.14, 0.037, (0, -0.073, 1.027), 3.021),
                    (-0.617, 0.141, (0, -0.073, 1.027), 3.021),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "charm_mite":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.093, (0, 0, 1.074), 2.452),
                    (1.571, 0.119, (0, 0, 1.074), 2.452),
                    (3.14, 0.137, (0, 0, 1.074), 2.452),
                    (0.764, 0.316, (0, 0, 1.074), 2.452),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "draft_taster":
        a = {"front": 0.353, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 0.527))
        c.data.ortho_scale = 3.238
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.461 if name == "combat" else 0.212))
            * 3
        )
    if path.name == "crucible_centurion":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.492, 0.169, (0, -0.054, 1.227), 4.103),
                    (1.497, 0.157, (0, -0.054, 1.227), 4.103),
                    (3.378, 0.178, (0, -0.054, 1.227), 4.103),
                    (-0.588, 0.339, (0, -0.054, 1.227), 4.103),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "splinter_doe":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.197, (0, -0.055, 1.376), 4.19),
                    (1.566, 0.047, (0, 0.0, 1.376), 4.19),
                    (3.14, 0.037, (0, -0.055, 1.376), 4.19),
                    (1.21, 0.149, (0, -0.055, 1.376), 4.19),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "reflection_finch":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.043, 1.356), 2.764),
                    (1.414, 0.166, (0, -0.043, 1.356), 2.764),
                    (3.14, 0.037, (0, -0.043, 1.356), 2.764),
                    (0.563, 0.177, (0, -0.043, 1.356), 2.764),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "cracked_acolyte":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (0, -0.041, 1.207), 2.966),
                    (1.457, 0.064, (-0.08772, -0.81406, 1.19712), 2.78605),
                    (3.14, 0.037, (0, -0.041, 1.207), 2.966),
                    (-0.617, 0.141, (0, -0.041, 1.207), 2.966),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "curtain_listener":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.093, (0, 0, 1.246), 2.916),
                    (1.396, 0.119, (0, 0, 1.246), 2.916),
                    (3.261, 0.149, (0, 0, 1.246), 2.916),
                    (0.764, 0.316, (0, 0, 1.246), 2.916),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "wheel_porter":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 0.913))
        c.data.ortho_scale = 2.558
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "exhale_rag":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.492, 0.169, (0, -0.054, 1.217), 3.218),
                    (1.497, 0.157, (0, -0.054, 1.217), 3.218),
                    (3.378, 0.178, (0, -0.054, 1.217), 3.218),
                    (-0.588, 0.339, (0, -0.054, 1.217), 3.218),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "salt_compass":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.118, (0, -0.055, 1.21), 2.91),
                    (1.454, 0.047, (0, 0.0, 1.21), 2.91),
                    (3.14, 0.037, (0, -0.055, 1.21), 2.91),
                    (0.67, 0.191, (0, -0.055, 1.21), 2.91),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "horizon_kneeler":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.043, 0.917), 2.796),
                    (1.421, 0.166, (0, -0.043, 0.917), 2.796),
                    (3.14, 0.037, (0, -0.043, 0.917), 2.796),
                    (0.563, 0.177, (0, -0.043, 0.917), 2.796),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "meridian_widow":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (0.0125, -0.02603, 1.38077), 3.46127),
                    (1.457, 0.064, (-0.09722, -0.86478, 1.47768), 3.2428),
                    (3.14, 0.037, (0, -0.019, 1.469), 3.184),
                    (-0.617, 0.141, (0.24584, -0.20946, 1.37608), 3.46532),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "buoy_corpse":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.073, (0, 0, 1.566), 3.419),
                    (1.571, 0.144, (0, 0, 1.566), 3.419),
                    (3.14, 0.152, (0, 0, 1.566), 3.419),
                    (0.764, 0.316, (0, 0, 1.566), 3.419),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "gutter_shuttle":
        a = {"front": 0.192, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 0.792))
        c.data.ortho_scale = 2.756
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.346 if name == "combat" else 0.126))
            * 3
        )
    if path.name == "spoutback":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.118, (0, -0.055, 0.85), 2.91),
                    (1.454, 0.047, (0, 0.0, 0.85), 2.91),
                    (3.14, 0.037, (0, -0.055, 0.85), 2.91),
                    (0.67, 0.191, (0, -0.055, 0.85), 2.91),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "notchbill":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.327, 0.067, (0, -0.043, 0.779), 2.681),
                    (1.45, 0.166, (0, -0.043, 0.779), 2.681),
                    (3.14, 0.037, (0, -0.043, 0.779), 2.681),
                    (0.96, 0.177, (0, -0.043, 0.779), 2.681),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "clasp_burr":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (0, -0.073, 0.873), 2.639),
                    (1.457, 0.064, (0, -0.073, 0.873), 2.639),
                    (3.14, 0.037, (0, -0.073, 0.873), 2.639),
                    (-0.617, 0.141, (-0.03897, -0.05501, 0.81713), 2.848),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "pollen_skater":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.194, 0.297, (0, 0, 0.916), 3.719),
                    (-1.434, 0.157, (0, 0, 0.916), 3.719),
                    (3.14, 0.137, (0, 0, 0.916), 3.719),
                    (-0.973, 0.397, (0, 0, 0.916), 3.719),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "crucible_pear":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 1.043))
        c.data.ortho_scale = 2.638
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "linny_ternock":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 0.879), 2.05),
                    (1.454, 0.047, (0, 0.0, 0.879), 2.05),
                    (3.14, 0.041, (0, -0.03, 0.879), 2.05),
                    (-0.481, 0.105, (0, -0.03, 0.879), 2.05),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "bardel_pith":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.071), 2.536),
                    (1.84, 0.166, (0, -0.083, 1.071), 2.536),
                    (3.14, 0.037, (0, -0.083, 1.071), 2.536),
                    (0.563, 0.177, (0, -0.083, 1.071), 2.536),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "marrit_anvil":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (-0.04827, -0.0596, 1.00111), 2.67325),
                    (1.457, 0.064, (-0.08891, -0.81515, 1.04927), 2.84728),
                    (3.14, 0.037, (0, -0.043, 1.039), 2.493),
                    (-0.617, 0.141, (0.2389, -0.21705, 1.01255), 2.71935),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "cyr_malvek":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.057), 2.46),
                    (1.571, 0.074, (0, 0, 1.057), 2.46),
                    (3.14, 0.057, (0, 0, 1.057), 2.46),
                    (-0.391, 0.234, (0, 0, 1.057), 2.46),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "vira_axil":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 1.09))
        c.data.ortho_scale = 2.714
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "iven_coil":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (-0.143, 0.042, (0.01, -0.063, 1.106), 2.776),
                    (1.346, 0.074, (0.01, -0.063, 1.106), 2.776),
                    (3.042, 0.056, (0.01, -0.063, 1.106), 2.776),
                    (0.452, 0.168, (0.01, -0.063, 1.106), 2.776),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "arthur_pennel":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 0.879), 2.05),
                    (1.454, 0.047, (0, 0.0, 0.879), 2.05),
                    (3.14, 0.041, (0, -0.03, 0.879), 2.05),
                    (-0.481, 0.105, (0, -0.03, 0.879), 2.05),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "minda_lap":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.094), 2.684),
                    (1.54, 0.166, (0, -0.083, 1.094), 2.684),
                    (3.14, 0.037, (0, -0.083, 1.094), 2.684),
                    (0.563, 0.177, (0, -0.083, 1.094), 2.684),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "berm_collet":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (0, -0.063, 1.049), 2.687),
                    (1.457, 0.064, (0, -0.063, 1.049), 2.687),
                    (3.14, 0.037, (0, -0.063, 1.049), 2.687),
                    (-0.617, 0.141, (0, -0.063, 1.049), 2.687),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "willow_quay":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.146), 2.667),
                    (1.571, 0.074, (0, 0, 1.146), 2.667),
                    (3.14, 0.057, (0, 0, 1.146), 2.667),
                    (-0.391, 0.234, (0, 0, 1.146), 2.667),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "polly_ven":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 1.081))
        c.data.ortho_scale = 2.659
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "elsa_mink":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.056), 2.462),
                    (1.346, 0.074, (0.01, -0.063, 1.056), 2.462),
                    (3.042, 0.056, (0.01, -0.063, 1.056), 2.462),
                    (0.452, 0.168, (0.01, -0.063, 1.056), 2.462),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "matty_wickes":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 1.039), 2.391),
                    (1.454, 0.047, (0, 0.0, 1.039), 2.391),
                    (3.14, 0.041, (0, -0.03, 1.039), 2.391),
                    (-0.481, 0.105, (0, -0.03, 1.039), 2.391),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "orlo_fenwick":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.127), 2.765),
                    (1.556, 0.166, (0, -0.083, 1.127), 2.765),
                    (3.14, 0.037, (0, -0.083, 1.127), 2.765),
                    (0.563, 0.177, (0, -0.083, 1.127), 2.765),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "bolette_venn":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (-0.0779, -0.04675, 1.08138), 2.75158),
                    (1.457, 0.064, (-0.09388, -0.81148, 1.11962), 3.14307),
                    (3.14, 0.037, (-0.03379, -0.03347, 1.11528), 2.58768),
                    (-0.617, 0.141, (0.26544, -0.2128, 1.08461), 2.78151),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "pello_march":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.217), 2.951),
                    (1.571, 0.074, (0, 0, 1.217), 2.951),
                    (3.14, 0.057, (0, 0, 1.217), 2.951),
                    (-0.391, 0.234, (0, 0, 1.217), 2.951),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "len_hodges":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 1.042))
        c.data.ortho_scale = 2.577
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "bel_crowfoot":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.158), 2.882),
                    (1.346, 0.074, (0.01, -0.063, 1.158), 2.882),
                    (3.042, 0.056, (0.01, -0.063, 1.158), 2.882),
                    (0.452, 0.168, (0.01, -0.063, 1.158), 2.882),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "burnie_vell":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 1.039), 2.391),
                    (1.454, 0.047, (0, 0.0, 1.039), 2.391),
                    (3.14, 0.041, (0, -0.03, 1.039), 2.391),
                    (-0.481, 0.105, (0, -0.03, 1.039), 2.391),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "amon_pleat":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.051), 2.587),
                    (1.648, 0.166, (0, -0.083, 1.051), 2.587),
                    (3.14, 0.037, (0, -0.083, 1.051), 2.587),
                    (0.563, 0.177, (0, -0.083, 1.051), 2.587),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "altan_beech":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (0.01363, -0.0608, 0.96097), 2.66453),
                    (1.457, 0.064, (0, -0.012, 1.05226), 2.524),
                    (3.14, 0.037, (0, -0.049, 1.093), 2.611),
                    (-0.617, 0.141, (0.18787, -0.20565, 0.95777), 2.67779),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "jonquil_berrin":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.223), 2.838),
                    (1.571, 0.074, (0, 0, 1.223), 2.838),
                    (3.14, 0.057, (0, 0, 1.223), 2.838),
                    (-0.391, 0.234, (0, 0, 1.223), 2.838),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "selda_ditch":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 1.028))
        c.data.ortho_scale = 2.479
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "gwen_skerry":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.088), 2.913),
                    (1.346, 0.074, (0.01, -0.063, 1.088), 2.913),
                    (3.042, 0.056, (0.01, -0.063, 1.088), 2.913),
                    (0.452, 0.168, (0.01, -0.063, 1.088), 2.913),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "petrel_wick":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 1.039), 2.391),
                    (1.454, 0.047, (0, 0.0, 1.039), 2.391),
                    (3.14, 0.041, (0, -0.03, 1.039), 2.391),
                    (-0.481, 0.105, (0, -0.03, 1.039), 2.391),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "ronnet_try":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.091), 2.666),
                    (1.648, 0.166, (0, -0.083, 1.091), 2.666),
                    (3.14, 0.037, (0, -0.083, 1.091), 2.666),
                    (0.563, 0.177, (0, -0.083, 1.091), 2.666),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "osse_bellam":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (-0.0387, -0.06254, 0.96704), 2.57384),
                    (1.457, 0.064, (-0.07678, -0.7408, 1.03282), 2.8249),
                    (3.14, 0.037, (0, -0.039, 1.086), 2.556),
                    (-0.617, 0.141, (0.28722, -0.2653, 0.95559), 2.60124),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "yule_appen":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.036), 2.47),
                    (1.571, 0.074, (0, 0, 1.036), 2.47),
                    (3.14, 0.057, (0, 0, 1.036), 2.47),
                    (-0.391, 0.234, (0, 0, 1.036), 2.47),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "pavel_keat":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 0.791))
        c.data.ortho_scale = 1.919
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "petra_doff":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (-0.043, -0.214, 1.082), 2.733),
                    (1.346, 0.074, (-0.043, -0.214, 1.082), 2.733),
                    (3.042, 0.056, (-0.043, -0.214, 1.082), 2.733),
                    (0.452, 0.168, (-0.043, -0.214, 1.082), 2.733),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "sidra_weft":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 1.039), 2.391),
                    (1.454, 0.047, (0, 0.0, 1.039), 2.391),
                    (3.14, 0.041, (0, -0.03, 1.039), 2.391),
                    (-0.481, 0.105, (0, -0.03, 1.039), 2.391),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "neris_cade":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.08), 2.647),
                    (1.54, 0.166, (0, -0.083, 1.08), 2.647),
                    (3.14, 0.037, (0, -0.083, 1.08), 2.647),
                    (0.563, 0.177, (0, -0.083, 1.08), 2.647),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "lysa_odd":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (0.02066, -0.03305, 0.98295), 2.6713),
                    (1.457, 0.064, (0, 0.087, 1.054), 2.524),
                    (3.14, 0.037, (0, -0.031, 1.046), 2.493),
                    (-0.617, 0.141, (0.20339, -0.18723, 0.97687), 2.67709),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "kiva_meade":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.096), 2.55),
                    (1.571, 0.074, (0, 0, 1.096), 2.55),
                    (3.14, 0.057, (0, 0, 1.096), 2.55),
                    (-0.391, 0.234, (0, 0, 1.096), 2.55),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "linnet_gowe":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 1.037))
        c.data.ortho_scale = 2.426
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "damra_kite":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.092), 2.823),
                    (1.346, 0.074, (0.01, -0.063, 1.092), 2.823),
                    (3.042, 0.056, (0.01, -0.063, 1.092), 2.823),
                    (0.452, 0.168, (0.01, -0.063, 1.092), 2.823),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "tove_brail":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 1.039), 2.391),
                    (1.454, 0.047, (0, 0.0, 1.039), 2.391),
                    (3.14, 0.041, (0, -0.03, 1.039), 2.391),
                    (-0.481, 0.105, (0, -0.03, 1.039), 2.391),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "iskar_fettle":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.094), 2.684),
                    (1.54, 0.166, (0, -0.083, 1.094), 2.684),
                    (3.14, 0.037, (0, -0.083, 1.094), 2.684),
                    (0.563, 0.177, (0, -0.083, 1.094), 2.684),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "una_tillot":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (-0.05211, -0.0835, 0.95648), 2.60752),
                    (1.457, 0.064, (0, 0.087, 1.054), 2.524),
                    (3.14, 0.037, (0, -0.061, 1.037), 2.612),
                    (-0.617, 0.141, (0.39471, -0.35774, 0.94016), 2.63676),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "sable_trine":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.131), 2.713),
                    (1.571, 0.074, (0, 0, 1.131), 2.713),
                    (3.14, 0.057, (0, 0, 1.131), 2.713),
                    (-0.391, 0.234, (0, 0, 1.131), 2.713),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "orxa_null":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 1.116))
        c.data.ortho_scale = 2.514
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "brenz_gloam":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.176), 3.137),
                    (1.346, 0.074, (0.01, -0.063, 1.176), 3.137),
                    (3.042, 0.056, (0.01, -0.063, 1.176), 3.137),
                    (0.452, 0.168, (0.01, -0.063, 1.176), 3.137),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "maisy_kepp":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 1.039), 2.391),
                    (1.454, 0.047, (0, 0.0, 1.039), 2.391),
                    (3.14, 0.041, (0, -0.03, 1.039), 2.391),
                    (-0.481, 0.105, (0, -0.03, 1.039), 2.391),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "fenn_docket":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.121), 2.888),
                    (1.54, 0.166, (0, -0.083, 1.121), 2.888),
                    (3.14, 0.037, (0, -0.083, 1.121), 2.888),
                    (0.563, 0.177, (0, -0.083, 1.121), 2.888),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "avice_carrow":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (-0.09392, -0.05596, 1.01355), 2.73888),
                    (1.457, 0.064, (0, 0.087, 1.054), 2.524),
                    (3.14, 0.037, (0, -0.026, 1.067), 2.573),
                    (-0.617, 0.141, (0.36699, -0.29745, 1.00275), 2.77275),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "sut_the_underclerk":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.121), 2.649),
                    (1.571, 0.074, (0, 0, 1.121), 2.649),
                    (3.14, 0.057, (0, 0, 1.121), 2.649),
                    (-0.391, 0.234, (0, 0, 1.121), 2.649),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "hobbis_wax":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 1.138))
        c.data.ortho_scale = 2.598
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "old_varkel":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.169), 3.144),
                    (1.346, 0.074, (0.01, -0.063, 1.169), 3.144),
                    (3.042, 0.056, (0.01, -0.063, 1.169), 3.144),
                    (0.452, 0.168, (0.01, -0.063, 1.169), 3.144),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "tavia_rindle":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 1.039), 2.391),
                    (1.454, 0.047, (0, 0.0, 1.039), 2.391),
                    (3.14, 0.041, (0, -0.03, 1.039), 2.391),
                    (-0.481, 0.105, (0, -0.03, 1.039), 2.391),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "dorn_crofter":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 0.921), 2.412),
                    (1.54, 0.166, (0, -0.083, 0.921), 2.412),
                    (3.14, 0.037, (0, -0.083, 0.921), 2.412),
                    (0.563, 0.177, (0, -0.083, 0.921), 2.412),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "sylva_churn":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (0.00634, -0.07218, 1.00197), 2.67709),
                    (1.457, 0.064, (0, 0.074, 1.058), 2.637),
                    (3.14, 0.037, (0, -0.062, 1.104), 2.712),
                    (-0.617, 0.141, (0.06895, -0.12817, 1.00421), 2.69968),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "eckel_tyne":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.124), 2.637),
                    (1.571, 0.074, (0, 0, 1.124), 2.637),
                    (3.14, 0.057, (0, 0, 1.124), 2.637),
                    (-0.391, 0.234, (0, 0, 1.124), 2.637),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "polly_chimewell":
        a = {"front": 0.193, "side": 1.469, "rear": 3.142, "combat": 0.687}[name]
        p = Vector((0, -0.046, 1.069))
        c.data.ortho_scale = 2.53
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "venna_sallow":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.391, 0.032, (0.01, -0.063, 1.279), 3.341),
                    (1.346, 0.074, (0.01, -0.063, 1.279), 3.341),
                    (3.042, 0.056, (0.01, -0.063, 1.279), 3.341),
                    (0.452, 0.168, (0.01, -0.063, 1.279), 3.341),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "prent_lowes":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 1.039), 2.391),
                    (1.454, 0.047, (0, 0.0, 1.039), 2.391),
                    (3.14, 0.041, (0, -0.03, 1.039), 2.391),
                    (-0.481, 0.105, (0, -0.03, 1.039), 2.391),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "mort_tagley":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.094), 2.684),
                    (1.54, 0.166, (0, -0.083, 1.094), 2.684),
                    (3.14, 0.037, (0, -0.083, 1.094), 2.684),
                    (0.563, 0.177, (0, -0.083, 1.094), 2.684),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "roderick_guile":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (-0.08426, -0.12342, 0.96843), 2.63061),
                    (1.457, 0.064, (0, 0.087, 1.054), 2.524),
                    (3.14, 0.037, (0, -0.09, 1.073), 2.69),
                    (-0.617, 0.141, (0.24827, -0.28527, 0.96223), 2.63519),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "nel_hartwood":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.087), 2.563),
                    (1.571, 0.074, (0, 0, 1.087), 2.563),
                    (3.14, 0.057, (0, 0, 1.087), 2.563),
                    (-0.391, 0.234, (0, 0, 1.087), 2.563),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "alwynn_rusk":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": 0.628}[name]
        p = Vector((0, -0.046, 0.988))
        c.data.ortho_scale = 2.257
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "renna_vale":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.056), 2.462),
                    (1.346, 0.074, (0.01, -0.063, 1.056), 2.462),
                    (3.042, 0.056, (0.01, -0.063, 1.056), 2.462),
                    (0.452, 0.168, (0.01, -0.063, 1.056), 2.462),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "saela_ryne":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 1.039), 2.391),
                    (1.454, 0.047, (0, 0.0, 1.039), 2.391),
                    (3.14, 0.041, (0, -0.03, 1.039), 2.391),
                    (-0.481, 0.105, (0, -0.03, 1.039), 2.391),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "idra_keat":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.151), 2.873),
                    (1.54, 0.166, (0, -0.083, 1.151), 2.873),
                    (3.14, 0.037, (0, -0.083, 1.151), 2.873),
                    (0.563, 0.177, (0, -0.083, 1.151), 2.873),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "wendell_vick":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (-0.01128, -0.08346, 0.9622), 2.61259),
                    (1.457, 0.064, (0, 0.087, 1.054), 2.524),
                    (3.14, 0.037, (0, -0.07, 1.054), 2.579),
                    (-0.617, 0.141, (0.26855, -0.27833, 0.95089), 2.64004),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "iva_suttle":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.084), 2.487),
                    (1.571, 0.074, (0, 0, 1.084), 2.487),
                    (3.14, 0.057, (0, 0, 1.084), 2.487),
                    (-0.391, 0.234, (0, 0, 1.084), 2.487),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "olo_bestwick":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": 0.624}[name]
        p = Vector((0, -0.046, 1.062))
        c.data.ortho_scale = 2.48
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "orvis_cole":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.086), 2.857),
                    (1.346, 0.074, (0.01, -0.063, 1.086), 2.857),
                    (3.042, 0.056, (0.01, -0.063, 1.086), 2.857),
                    (0.452, 0.168, (0.01, -0.063, 1.086), 2.857),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "zella_krait":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 1.226), 2.71),
                    (1.454, 0.047, (0, 0.0, 1.226), 2.71),
                    (3.14, 0.041, (0, -0.03, 1.226), 2.71),
                    (-0.481, 0.105, (0, -0.03, 1.226), 2.71),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "drex_vanta":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.341), 3.383),
                    (1.54, 0.166, (0, -0.083, 1.341), 3.383),
                    (3.14, 0.037, (0, -0.083, 1.341), 3.383),
                    (0.563, 0.177, (0, -0.083, 1.341), 3.383),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "loxley_nix":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (-0.07393, -0.06139, 1.09968), 2.99963),
                    (1.457, 0.064, (0, 0.062, 1.207), 2.928),
                    (3.14, 0.037, (0, -0.026, 1.244), 2.963),
                    (-0.617, 0.141, (0.38616, -0.32719, 1.08638), 3.02943),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "clem_arbour":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.136), 2.653),
                    (1.571, 0.074, (0, 0, 1.136), 2.653),
                    (3.14, 0.057, (0, 0, 1.136), 2.653),
                    (-0.391, 0.234, (0, 0, 1.136), 2.653),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "rozel_hook":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.672}[name]
        p = Vector((0, -0.046, 1.019))
        c.data.ortho_scale = 2.402
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "gann_orlop":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.421, 0.081, (0.01, -0.527, 1.073), 3.471),
                    (1.346, 0.074, (0.01, -0.527, 1.073), 3.471),
                    (3.042, 0.056, (0.01, -0.527, 1.073), 3.471),
                    (0.574, 0.191, (0.01, -0.527, 1.073), 3.471),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "mott_sumner":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 1.142), 2.506),
                    (1.454, 0.047, (0, 0.0, 1.142), 2.506),
                    (3.14, 0.041, (0, -0.03, 1.142), 2.506),
                    (-0.481, 0.105, (0, -0.03, 1.142), 2.506),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "orin_wakefield":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.094), 2.684),
                    (1.54, 0.166, (0, -0.083, 1.094), 2.684),
                    (3.14, 0.037, (0, -0.083, 1.094), 2.684),
                    (0.563, 0.177, (0, -0.083, 1.094), 2.684),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "merrin_dale":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (0.02368, -0.03022, 0.96759), 2.63173),
                    (1.457, 0.064, (0, 0.087, 1.054), 2.524),
                    (3.14, 0.037, (0, -0.026, 1.056), 2.531),
                    (-0.617, 0.141, (0.235, -0.20771, 0.9692), 2.65532),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "gill_yander":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.042), 2.487),
                    (1.571, 0.074, (0, 0, 1.042), 2.487),
                    (3.14, 0.057, (0, 0, 1.042), 2.487),
                    (-0.391, 0.234, (0, 0, 1.042), 2.487),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "dissy_elder":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.546}[name]
        p = Vector((0, -0.046, 0.919))
        c.data.ortho_scale = 2.143
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "kessa_dulm":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.094), 2.727),
                    (1.346, 0.074, (0.01, -0.063, 1.094), 2.727),
                    (3.042, 0.056, (0.01, -0.063, 1.094), 2.727),
                    (0.452, 0.168, (0.01, -0.063, 1.094), 2.727),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "missus_dread":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 1.274), 2.838),
                    (1.454, 0.047, (0, 0.0, 1.274), 2.838),
                    (3.14, 0.041, (0, -0.03, 1.274), 2.838),
                    (-0.481, 0.105, (0, -0.03, 1.274), 2.838),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "pith_adder":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.094), 2.684),
                    (1.54, 0.166, (0, -0.083, 1.094), 2.684),
                    (3.14, 0.037, (0, -0.083, 1.094), 2.684),
                    (0.563, 0.177, (0, -0.083, 1.094), 2.684),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "garn_of_the_quench":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (-0.07613, -0.11993, 1.15916), 3.08701),
                    (1.457, 0.064, (0, -0.113, 1.267), 3.121),
                    (3.14, 0.037, (0, -0.089, 1.26), 3.114),
                    (-0.617, 0.141, (0.17594, -0.23104, 1.16032), 3.10885),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "hewin_cot":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.097), 2.607),
                    (1.571, 0.074, (0, 0, 1.097), 2.607),
                    (3.14, 0.057, (0, 0, 1.097), 2.607),
                    (-0.391, 0.234, (0, 0, 1.097), 2.607),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "talla_skep":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.546}[name]
        p = Vector((0, -0.046, 0.968))
        c.data.ortho_scale = 2.232
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "brig_malvern":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.091), 2.913),
                    (1.346, 0.074, (0.01, -0.063, 1.091), 2.913),
                    (3.042, 0.056, (0.01, -0.063, 1.091), 2.913),
                    (0.452, 0.168, (0.01, -0.063, 1.091), 2.913),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "hira_talc":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 0.942), 2.113),
                    (1.454, 0.047, (0, 0.0, 0.942), 2.113),
                    (3.14, 0.041, (0, -0.03, 0.942), 2.113),
                    (-0.481, 0.105, (0, -0.03, 0.942), 2.113),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "orren_rooke":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.094), 2.684),
                    (1.54, 0.166, (0, -0.083, 1.094), 2.684),
                    (3.14, 0.037, (0, -0.083, 1.094), 2.684),
                    (0.563, 0.177, (0, -0.083, 1.094), 2.684),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "bera_driftwick":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (-0.02788, -0.08024, 0.9529), 2.59857),
                    (1.457, 0.064, (0, 0.087, 1.054), 2.524),
                    (3.14, 0.037, (0, -0.06, 1.067), 2.553),
                    (-0.617, 0.141, (0.25234, -0.25952, 0.94832), 2.60751),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "pippa_valeglass":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (-0.276, 0, 1.29), 3.241),
                    (1.571, 0.074, (-0.276, 0, 1.29), 3.241),
                    (3.14, 0.057, (-0.276, 0, 1.29), 3.241),
                    (-0.391, 0.234, (-0.276, 0, 1.29), 3.241),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "gannet_olvey":
        a = {"front": 0.193, "side": 1.469, "rear": 3.142, "combat": -0.746}[name]
        p = Vector((0, 0.088, 1.128))
        c.data.ortho_scale = 2.599
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "jannic_bore":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.169), 3.137),
                    (1.346, 0.074, (0.01, -0.063, 1.169), 3.137),
                    (3.042, 0.056, (0.01, -0.063, 1.169), 3.137),
                    (0.452, 0.168, (0.01, -0.063, 1.169), 3.137),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "marda_fennel":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 1.039), 2.391),
                    (1.454, 0.047, (0, 0.0, 1.039), 2.391),
                    (3.14, 0.041, (0, -0.03, 1.039), 2.391),
                    (-0.481, 0.105, (0, -0.03, 1.039), 2.391),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "jora_linnet":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.094), 2.684),
                    (1.54, 0.166, (0, -0.083, 1.094), 2.684),
                    (3.14, 0.037, (0, -0.083, 1.094), 2.684),
                    (0.563, 0.177, (0, -0.083, 1.094), 2.684),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "hilde_briar":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (-0.03909, -0.04523, 0.98623), 2.65502),
                    (1.457, 0.064, (0, 0.087, 1.054), 2.524),
                    (3.14, 0.037, (0, -0.026, 1.067), 2.573),
                    (-0.617, 0.141, (0.26142, -0.22545, 0.98602), 2.67325),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "theron_clout":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.143), 2.641),
                    (1.571, 0.074, (0, 0, 1.143), 2.641),
                    (3.14, 0.057, (0, 0, 1.143), 2.641),
                    (-0.391, 0.234, (0, 0, 1.143), 2.641),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "rinna_cowl":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.546}[name]
        p = Vector((0, -0.046, 1.056))
        c.data.ortho_scale = 2.387
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "tallis_grebe":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.077), 2.857),
                    (1.346, 0.074, (0.01, -0.063, 1.077), 2.857),
                    (3.042, 0.056, (0.01, -0.063, 1.077), 2.857),
                    (0.452, 0.168, (0.01, -0.063, 1.077), 2.857),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "vesta_shore":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 1.039), 2.391),
                    (1.454, 0.047, (0, 0.0, 1.039), 2.391),
                    (3.14, 0.041, (0, -0.03, 1.039), 2.391),
                    (-0.481, 0.105, (0, -0.03, 1.039), 2.391),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "aurelian_ness":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.094), 2.684),
                    (1.54, 0.166, (0, -0.083, 1.094), 2.684),
                    (3.14, 0.037, (0, -0.083, 1.094), 2.684),
                    (0.563, 0.177, (0, -0.083, 1.094), 2.684),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "vassu_pearl":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (0.05394, -0.02293, 1.07532), 2.92966),
                    (1.457, 0.064, (0, 0.087, 1.169), 2.864),
                    (3.14, 0.037, (0, -0.026, 1.167), 2.876),
                    (-0.617, 0.141, (0.23527, -0.21139, 1.06002), 2.95893),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "elske_fray":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.133), 2.844),
                    (1.571, 0.074, (0, 0, 1.133), 2.844),
                    (3.14, 0.057, (0, 0, 1.133), 2.844),
                    (-0.391, 0.234, (0, 0, 1.133), 2.844),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "davy_ettle":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.546}[name]
        p = Vector((0, -0.046, 1.023))
        c.data.ortho_scale = 2.337
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "horace_gild":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.129), 2.986),
                    (1.346, 0.074, (0.01, -0.063, 1.129), 2.986),
                    (3.042, 0.056, (0.01, -0.063, 1.129), 2.986),
                    (0.452, 0.168, (0.01, -0.063, 1.129), 2.986),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "ida_swanne":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 1.039), 2.391),
                    (1.454, 0.047, (0, 0.0, 1.039), 2.391),
                    (3.14, 0.041, (0, -0.03, 1.039), 2.391),
                    (-0.481, 0.105, (0, -0.03, 1.039), 2.391),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "sivert_coil":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.094), 2.684),
                    (1.54, 0.166, (0, -0.083, 1.094), 2.684),
                    (3.14, 0.037, (0, -0.083, 1.094), 2.684),
                    (0.563, 0.177, (0, -0.083, 1.094), 2.684),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "kilda_merren":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (-0.0143, -0.03876, 0.98393), 2.66024),
                    (1.457, 0.064, (0, 0.087, 1.054), 2.524),
                    (3.14, 0.037, (0, -0.026, 1.063), 2.591),
                    (-0.617, 0.141, (0.23875, -0.20933, 0.98224), 2.67501),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "tammie_bolt":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.124), 2.637),
                    (1.571, 0.074, (0, 0, 1.124), 2.637),
                    (3.14, 0.057, (0, 0, 1.124), 2.637),
                    (-0.391, 0.234, (0, 0, 1.124), 2.637),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "innis_dove":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.546}[name]
        p = Vector((0, -0.046, 1.018))
        c.data.ortho_scale = 2.398
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "ulan_wroth":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.167), 3.147),
                    (1.346, 0.074, (0.01, -0.063, 1.167), 3.147),
                    (3.042, 0.056, (0.01, -0.063, 1.167), 3.147),
                    (0.452, 0.168, (0.01, -0.063, 1.167), 3.147),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "cissy_creel":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 1.039), 2.391),
                    (1.454, 0.047, (0, 0.0, 1.039), 2.391),
                    (3.14, 0.041, (0, -0.03, 1.039), 2.391),
                    (-0.481, 0.105, (0, -0.03, 1.039), 2.391),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "ewan_prell":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.094), 2.684),
                    (1.54, 0.166, (0, -0.083, 1.094), 2.684),
                    (3.14, 0.037, (0, -0.083, 1.094), 2.684),
                    (0.563, 0.177, (0, -0.083, 1.094), 2.684),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "wilma_gale":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (-0.03116, -0.04644, 0.99738), 2.70168),
                    (1.457, 0.064, (0, 0.087, 1.054), 2.524),
                    (3.14, 0.037, (0, -0.026, 1.106), 2.673),
                    (-0.617, 0.141, (0.22527, -0.20553, 0.99185), 2.70753),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "githa_sway":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.206), 2.913),
                    (1.571, 0.074, (0, 0, 1.206), 2.913),
                    (3.14, 0.057, (0, 0, 1.206), 2.913),
                    (-0.391, 0.234, (0, 0, 1.206), 2.913),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "tella_pave":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.546}[name]
        p = Vector((0, -0.046, 1.036))
        c.data.ortho_scale = 2.417
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "taro_glen":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 0.863), 2.287),
                    (1.346, 0.074, (0.01, -0.063, 0.863), 2.287),
                    (3.042, 0.056, (0.01, -0.063, 0.863), 2.287),
                    (0.452, 0.168, (0.01, -0.063, 0.863), 2.287),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "asta_splice":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 1.127), 2.611),
                    (1.454, 0.047, (0, 0.0, 1.127), 2.611),
                    (3.14, 0.041, (0, -0.03, 1.127), 2.611),
                    (-0.481, 0.105, (0, -0.03, 1.127), 2.611),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "yevra_glass":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.227), 2.939),
                    (1.54, 0.166, (0, -0.083, 1.227), 2.939),
                    (3.14, 0.037, (0, -0.083, 1.227), 2.939),
                    (0.563, 0.177, (0, -0.083, 1.227), 2.939),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "odinel_vossik":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (-0.04234, -0.04746, 1.14901), 3.10503),
                    (1.457, 0.064, (0, 0.087, 1.238), 2.917),
                    (3.14, 0.037, (0, -0.026, 1.242), 2.783),
                    (-0.617, 0.141, (0.30091, -0.25865, 1.13097), 3.13119),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "adra_pinch":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.111), 2.671),
                    (1.571, 0.074, (0, 0, 1.111), 2.671),
                    (3.14, 0.057, (0, 0, 1.111), 2.671),
                    (-0.391, 0.234, (0, 0, 1.111), 2.671),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "yorn_brisk":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.546}[name]
        p = Vector((0, -0.046, 1.012))
        c.data.ortho_scale = 2.486
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "pella_lusk":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.122), 3.074),
                    (1.346, 0.074, (0.01, -0.063, 1.122), 3.074),
                    (3.042, 0.056, (0.01, -0.063, 1.122), 3.074),
                    (0.452, 0.168, (0.01, -0.063, 1.122), 3.074),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "numa_stile":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 0.906), 2.094),
                    (1.454, 0.047, (0, 0.0, 0.906), 2.094),
                    (3.14, 0.041, (0, -0.03, 0.906), 2.094),
                    (-0.481, 0.105, (0, -0.03, 0.906), 2.094),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "tolla_rusk":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.094), 2.684),
                    (1.54, 0.166, (0, -0.083, 1.094), 2.684),
                    (3.14, 0.037, (0, -0.083, 1.094), 2.684),
                    (0.563, 0.177, (0, -0.083, 1.094), 2.684),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "janna_gooden":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (-0.03309, -0.04567, 1.04325), 2.8366),
                    (1.457, 0.064, (0, 0.087, 1.159), 2.824),
                    (3.14, 0.037, (0, -0.026, 1.141), 2.697),
                    (-0.617, 0.141, (0.18741, -0.18008, 1.01879), 2.86843),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "lewin_spall":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.097), 2.594),
                    (1.571, 0.074, (0, 0, 1.097), 2.594),
                    (3.14, 0.057, (0, 0, 1.097), 2.594),
                    (-0.391, 0.234, (0, 0, 1.097), 2.594),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "merrick_gull":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.546}[name]
        p = Vector((0, -0.046, 1.012))
        c.data.ortho_scale = 2.776
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "osa_kemp":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.122), 3.043),
                    (1.346, 0.074, (0.01, -0.063, 1.122), 3.043),
                    (3.042, 0.056, (0.01, -0.063, 1.122), 3.043),
                    (0.452, 0.168, (0.01, -0.063, 1.122), 3.043),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "alma_grieve":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 0.973), 2.119),
                    (1.454, 0.047, (0, 0.0, 0.973), 2.119),
                    (3.14, 0.041, (0, -0.03, 0.973), 2.119),
                    (-0.481, 0.105, (0, -0.03, 0.973), 2.119),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "mateo_spelt":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.094), 2.684),
                    (1.54, 0.166, (0, -0.083, 1.094), 2.684),
                    (3.14, 0.037, (0, -0.083, 1.094), 2.684),
                    (0.563, 0.177, (0, -0.083, 1.094), 2.684),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "rowan_glass":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (-0.09104, -0.06078, 0.97551), 2.65184),
                    (1.457, 0.064, (0, 0.087, 1.054), 2.524),
                    (3.14, 0.037, (0, -0.026, 1.077), 2.584),
                    (-0.617, 0.141, (0.17511, -0.16781, 0.97528), 2.67074),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "ansel_pry":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.124), 2.647),
                    (1.571, 0.074, (0, 0, 1.124), 2.647),
                    (3.14, 0.057, (0, 0, 1.124), 2.647),
                    (-0.391, 0.234, (0, 0, 1.124), 2.647),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "lysanne_chip":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.546}[name]
        p = Vector((0, -0.046, 1.091))
        c.data.ortho_scale = 2.458
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "harra_twelve":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.213), 3.214),
                    (0.974, 0.074, (0.01, -0.063, 1.213), 3.214),
                    (3.042, 0.056, (0.01, -0.063, 1.213), 3.214),
                    (0.452, 0.168, (0.01, -0.063, 1.213), 3.214),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "verret_the_slim":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 1.161), 2.636),
                    (1.454, 0.047, (0, 0.0, 1.161), 2.636),
                    (3.14, 0.041, (0, -0.03, 1.161), 2.636),
                    (-0.481, 0.105, (0, -0.03, 1.161), 2.636),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "malda_knock":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.251), 2.955),
                    (1.54, 0.166, (0, -0.083, 1.251), 2.955),
                    (3.14, 0.037, (0, -0.083, 1.251), 2.955),
                    (0.563, 0.177, (0, -0.083, 1.251), 2.955),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "cantor_spite":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (-0.09509, -0.06128, 1.16706), 3.12676),
                    (1.457, 0.064, (0, 0.087, 1.276), 3.069),
                    (3.14, 0.037, (0, -0.026, 1.264), 2.981),
                    (-0.617, 0.141, (0.31321, -0.26732, 1.15333), 3.16481),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "lys_buckle":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.164), 2.734),
                    (1.571, 0.074, (0, 0, 1.164), 2.734),
                    (3.14, 0.057, (0, 0, 1.164), 2.734),
                    (-0.391, 0.234, (0, 0, 1.164), 2.734),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "cale_pinner":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.546}[name]
        p = Vector((0, -0.046, 0.916))
        c.data.ortho_scale = 2.171
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "enid_cosh":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.129), 2.815),
                    (1.346, 0.074, (0.01, -0.063, 1.129), 2.815),
                    (3.042, 0.056, (0.01, -0.063, 1.129), 2.815),
                    (0.452, 0.168, (0.01, -0.063, 1.129), 2.815),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "nim_tremain":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 1.007), 2.251),
                    (1.454, 0.047, (0, 0.0, 1.007), 2.251),
                    (3.14, 0.041, (0, -0.03, 1.007), 2.251),
                    (-0.481, 0.105, (0, -0.03, 1.007), 2.251),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "ruth_sandlace":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.014), 2.493),
                    (1.54, 0.166, (0, -0.083, 1.014), 2.493),
                    (3.14, 0.037, (0, -0.083, 1.014), 2.493),
                    (0.563, 0.177, (0, -0.083, 1.014), 2.493),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "cormac_muirfin":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (-0.04732, -0.05274, 1.05623), 2.82054),
                    (1.457, 0.064, (0, 0.087, 1.127), 2.739),
                    (3.14, 0.037, (0, -0.026, 1.184), 2.793),
                    (-0.617, 0.141, (0.25519, -0.22961, 1.05338), 2.83164),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "dessa_cawl":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.164), 2.823),
                    (1.571, 0.074, (0, 0, 1.164), 2.823),
                    (3.14, 0.057, (0, 0, 1.164), 2.823),
                    (-0.391, 0.234, (0, 0, 1.164), 2.823),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "balin_fluke":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.546}[name]
        p = Vector((0, -0.046, 1.139))
        c.data.ortho_scale = 2.736
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "elsin_cresset":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.301), 3.341),
                    (1.346, 0.074, (0.01, -0.063, 1.301), 3.341),
                    (3.042, 0.056, (0.01, -0.063, 1.301), 3.341),
                    (0.452, 0.168, (0.01, -0.063, 1.301), 3.341),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "burt_flet":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 0.973), 2.119),
                    (1.454, 0.047, (0, 0.0, 0.973), 2.119),
                    (3.14, 0.041, (0, -0.03, 0.973), 2.119),
                    (-0.481, 0.105, (0, -0.03, 0.973), 2.119),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "hester_morrel":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.21), 2.943),
                    (1.54, 0.166, (0, -0.083, 1.21), 2.943),
                    (3.14, 0.037, (0, -0.083, 1.21), 2.943),
                    (0.563, 0.177, (0, -0.083, 1.21), 2.943),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "emmie_hobnail":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (-0.01305, -0.04352, 0.96297), 2.64316),
                    (1.457, 0.064, (0, 0.087, 1.054), 2.524),
                    (3.14, 0.037, (0, -0.026, 1.086), 2.574),
                    (-0.617, 0.141, (0.25178, -0.22581, 0.9634), 2.66381),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "trema_vail":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.091), 2.531),
                    (1.571, 0.074, (0, 0, 1.091), 2.531),
                    (3.14, 0.057, (0, 0, 1.091), 2.531),
                    (-0.391, 0.234, (0, 0, 1.091), 2.531),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "jackel_vint":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.546}[name]
        p = Vector((0, -0.046, 0.966))
        c.data.ortho_scale = 2.264
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "junie_hasp":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.129), 2.831),
                    (1.346, 0.074, (0.01, -0.063, 1.129), 2.831),
                    (3.042, 0.056, (0.01, -0.063, 1.129), 2.831),
                    (0.452, 0.168, (0.01, -0.063, 1.129), 2.831),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "skalt_bolt":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 1.132), 2.523),
                    (1.454, 0.047, (0, 0.0, 1.132), 2.523),
                    (3.14, 0.041, (0, -0.03, 1.132), 2.523),
                    (-0.481, 0.105, (0, -0.03, 1.132), 2.523),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "coryn_flint":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.094), 2.684),
                    (1.54, 0.166, (0, -0.083, 1.094), 2.684),
                    (3.14, 0.037, (0, -0.083, 1.094), 2.684),
                    (0.563, 0.177, (0, -0.083, 1.094), 2.684),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "gailen_fitz":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (-0.01016, -0.04179, 0.96259), 2.62188),
                    (1.457, 0.064, (0, 0.087, 1.054), 2.524),
                    (3.14, 0.037, (0, -0.026, 1.077), 2.584),
                    (-0.617, 0.141, (0.28569, -0.2492, 0.95822), 2.63102),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "ross_farthing":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.097), 2.561),
                    (1.571, 0.074, (0, 0, 1.097), 2.561),
                    (3.14, 0.057, (0, 0, 1.097), 2.561),
                    (-0.391, 0.234, (0, 0, 1.097), 2.561),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "marn_bodkin":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.546}[name]
        p = Vector((0, -0.046, 1.009))
        c.data.ortho_scale = 2.391
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "ilva_garth":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.129), 2.871),
                    (1.346, 0.074, (0.01, -0.063, 1.129), 2.871),
                    (3.042, 0.056, (0.01, -0.063, 1.129), 2.871),
                    (0.452, 0.168, (0.01, -0.063, 1.129), 2.871),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "ferris_noon":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 1.043), 2.344),
                    (1.454, 0.047, (0, 0.0, 1.043), 2.344),
                    (3.14, 0.041, (0, -0.03, 1.043), 2.344),
                    (-0.481, 0.105, (0, -0.03, 1.043), 2.344),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "derrick_bale":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.229), 2.986),
                    (1.54, 0.166, (0, -0.083, 1.229), 2.986),
                    (3.14, 0.037, (0, -0.083, 1.229), 2.986),
                    (0.563, 0.177, (0, -0.083, 1.229), 2.986),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "odo_thresher":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (-0.04344, -0.05622, 0.96164), 2.6583),
                    (1.457, 0.064, (0, 0.087, 1.054), 2.524),
                    (3.14, 0.037, (0, -0.026, 1.128), 2.782),
                    (-0.617, 0.141, (0.3615, -0.31327, 0.94966), 2.69824),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "tris_cleary":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.112), 2.643),
                    (1.571, 0.074, (0, 0, 1.112), 2.643),
                    (3.14, 0.057, (0, 0, 1.112), 2.643),
                    (-0.391, 0.234, (0, 0, 1.112), 2.643),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "keir_tingle":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.546}[name]
        p = Vector((0, -0.046, 1.039))
        c.data.ortho_scale = 2.433
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "bree_aspen":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.483), 3.593),
                    (1.346, 0.074, (0.01, -0.063, 1.483), 3.593),
                    (3.042, 0.056, (0.01, -0.063, 1.483), 3.593),
                    (0.452, 0.168, (0.01, -0.063, 1.483), 3.593),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "aster_coldbed":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 1.017), 2.229),
                    (1.454, 0.047, (0, 0.0, 1.017), 2.229),
                    (3.14, 0.041, (0, -0.03, 1.017), 2.229),
                    (-0.481, 0.105, (0, -0.03, 1.017), 2.229),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "brammel_bow":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.094), 2.684),
                    (1.54, 0.166, (0, -0.083, 1.094), 2.684),
                    (3.14, 0.037, (0, -0.083, 1.094), 2.684),
                    (0.563, 0.177, (0, -0.083, 1.094), 2.684),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "corin_wyre":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (-0.02826, -0.04858, 0.98053), 2.63842),
                    (1.457, 0.064, (0, 0.087, 1.054), 2.524),
                    (3.14, 0.037, (0, -0.026, 1.114), 2.562),
                    (-0.617, 0.141, (0.25442, -0.2304, 0.97564), 2.64618),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "porla_jenk":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (0, 0, 1.076), 2.426),
                    (1.571, 0.074, (0, 0, 1.076), 2.426),
                    (3.14, 0.057, (0, 0, 1.076), 2.426),
                    (-0.391, 0.234, (0, 0, 1.076), 2.426),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "yvette_knot":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.546}[name]
        p = Vector((0, -0.046, 1.005))
        c.data.ortho_scale = 2.316
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "paul_dornay":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.129), 2.841),
                    (1.346, 0.074, (0.01, -0.063, 1.129), 2.841),
                    (3.042, 0.056, (0.01, -0.063, 1.129), 2.841),
                    (0.452, 0.168, (0.01, -0.063, 1.129), 2.841),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "unna_rend":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.023, (0, -0.03, 1.005), 2.207),
                    (1.454, 0.047, (0, 0.0, 1.005), 2.207),
                    (3.14, 0.041, (0, -0.03, 1.005), 2.207),
                    (-0.481, 0.105, (0, -0.03, 1.005), 2.207),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "merek_tin":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.082, 0.067, (0, -0.083, 1.094), 2.684),
                    (1.54, 0.166, (0, -0.083, 1.094), 2.684),
                    (3.14, 0.037, (0, -0.083, 1.094), 2.684),
                    (0.563, 0.177, (0, -0.083, 1.094), 2.684),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "elspie_mull":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.248, 0.112, (0.08233, -0.01767, 0.97066), 2.65124),
                    (1.457, 0.064, (0, 0.087, 1.054), 2.524),
                    (3.14, 0.037, (0, -0.026, 1.079), 2.547),
                    (-0.617, 0.141, (0.15462, -0.15508, 0.96684), 2.66162),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "dovet_clove":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0, 0.031, (-0.235, 0.184, 1.081), 2.686),
                    (1.571, 0.074, (-0.235, 0.184, 1.081), 2.686),
                    (3.14, 0.057, (-0.235, 0.184, 1.081), 2.686),
                    (-0.391, 0.234, (-0.235, 0.184, 1.081), 2.686),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    if path.name == "suvi_brant":
        a = {"front": 0.064, "side": 1.469, "rear": 3.142, "combat": -0.546}[name]
        p = Vector((0, -0.046, 1.076))
        c.data.ortho_scale = 2.491
        c.location = (
            p
            + Vector((math.sin(a), -math.cos(a), 0.119 if name == "combat" else 0.035))
            * 3
        )
    if path.name == "bran_lowrush":
        a, h, center, w = dict(
            zip(
                ("front", "side", "rear", "combat"),
                [
                    (0.146, 0.032, (0.01, -0.063, 1.129), 2.879),
                    (1.346, 0.074, (0.01, -0.063, 1.129), 2.879),
                    (3.042, 0.056, (0.01, -0.063, 1.129), 2.879),
                    (0.452, 0.168, (0.01, -0.063, 1.129), 2.879),
                ],
            )
        )[name]
        p = Vector(center)
        c.data.ortho_scale = w
        c.location = p + Vector((math.sin(a), -math.cos(a), h)) * 3
    c.rotation_euler = (p - c.location).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = str(path / (name + ".webp"))
    bpy.ops.render.render(write_still=True)
