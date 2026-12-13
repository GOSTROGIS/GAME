"""blender -b -t 4 --python-exit-code 1 -P tools/gallery/bake-arts.py

Author and sample upper-body actions on the shipped Bell Warden. No GLB
rewrite. Local quaternion samples multiply the joint's bind rotation on
the right. Times are seconds, tracks are flat XYZW including both endpoints.
"""
import json
from math import radians
from pathlib import Path

import bpy
from mathutils import Quaternion

ROOT = Path(__file__).resolve().parents[2] / "site/fight"
FPS = 24
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)


def rot(x=0, y=0, z=0):
    return Quaternion(Z, radians(z)) @ Quaternion(X, radians(x)) @ Quaternion(Y, radians(y))


# Degrees in the model's Blender axes, facing -Y. Each key describes
# torso pitch/roll/yaw, left and right arms (lift, spread, yaw, elbow
# flexion, wrist pitch, wrist roll), then bell pitch, bank and tongue.
REST = ((0, 0, 0), (0,)*6, (0,)*6, (0, 0, 0))
BRACE = ((11, -3, -13), (42, -11, -17, 51, -3, 39), (29, 10, 18, 58, -7, 0), (7, 6, -6))
ACTIONS = {
    # Open the left elbow wide, hold at the apex, then carry the
    # shoulder across the body. The bell lags behind the recovery.
    "Crush": (.82, {
        0: REST,
        5: ((8, 2, 8), (25, -20, 14, 27, 4, -8), (27, 10, 5, 36, 3, 0), (18, 5, -9)),
        12: ((-7, -8, 33), (105, -28, 19, 39, 2, -16), (34, 8, 12, 40, 6, 0), (6, -7, 10)),
        16: ((-10, -8, 36), (116, -25, 14, 42, 3, -16), (26, 12, 10, 33, 0, 0), (-9, 5, 5)),
        19.68: ((20, 5, -23), (78, -9, 0, 10, 3, 7), (-17, 14, -5, 12, 0, 0), (-27, 10, 19)),
        22: ((25, 9, -38), (48, -5, -10, 6, 12, 12), (-25, 17, -3, 8, 0, 0), (13, 22, -10)),
        26: ((23, 7, -34), (39, -4, -13, 11, 14, 10), (-13, 9, 0, 9, 0, 0), (28, 8, -16)),
        31: ((8, 1, -8), (22, -10, -3, 15, 5, 12), (10, 4, 0, 11, 0, 0), (-18, -6, 13)),
        36: REST,
    }),
    # A compact draw, then a straight extension of the lead wrist.
    "Dart": (.35, {
        0: REST,
        4: ((-2, 1, 17), (3, -13, -4, 86, -22, 4), (14, 6, 5, 33, 4, 0), (13, -4, -8)),
        6: ((2, 0, 3), (35, -9, -1, 61, -6, 5), (5, 6, 9, 19, 3, 3), (6, 1, -4)),
        8.4: ((9, -3, -22), (85, -6, 9, 6, 3, 7), (-16, 10, 0, 6, 0, 0), (-15, 7, 9)),
        10: ((7, -2, -21), (81, -5, 8, 4, 8, 8), (-11, 7, 0, 7, 0, 0), (7, 8, -5)),
        13: ((1, -1, -9), (41, -12, 8, 27, 0, 9), (8, 6, 0, 13, 0, 0), (11, 2, -7)),
        18: REST,
    }),
    # Lift by the loop. The bronze shell swings out on release, and
    # its clapper continues through the reversal of the bell.
    "Sigil": (.45, {
        0: REST,
        5: ((5, 2, -8), (9, -17, 10, 13, -3, 3), (37, 28, -14, 47, 4, -8), (24, -9, -13)),
        9: ((-8, 6, 14), (4, -32, 8, 12, -7, -8), (98, 20, -9, 39, 3, -9), (10, 19, 14)),
        10.8: ((-7, 6, 16), (12, -31, 10, 14, -6, -7), (105, 10, -10, 18, -21, -9), (-46, 14, 27)),
        13: ((-4, 5, 19), (16, -29, 10, 14, -4, -8), (88, 12, -9, 12, -12, -5), (-69, -7, -8)),
        16: ((4, 1, 14), (9, -23, 6, 15, -2, -3), (63, 14, -5, 13, 4, 1), (-11, 6, -25)),
        20: ((6, 1, 6), (3, -8, 0, 4, 0, 0), (22, 9, 0, 16, 3, 0), (26, 5, -12)),
        24: REST,
    }),
    "Guard": (None, {
        0: BRACE,
        12: ((9, -3, -12), (44, -11, -17, 52, -4, 39), (32, 10, 18, 57, -7, 0), (3, 4, -4)),
        24: ((10, -2, -11), (43, -10, -17, 51, -3, 38), (31, 9, 18, 58, -6, 0), (-3, 3, 2)),
        36: ((12, -2, -13), (41, -10, -18, 52, -2, 40), (28, 9, 17, 59, -5, 0), (1, 5, 1)),
        48: BRACE,
    }),
}


def pose(body, left, right, bell):
    x, y, z = body
    q = {
        "spine": rot(x*.37, y*.35, z*.36),
        "chest": rot(x*.63, y*.65, z*.64),
        "neck": rot(-x*.27, -y*.35, -z*.35),
        "head": rot(-x*.42, -y*.53, -z*.51),
    }
    for side, arm in (("L", left), ("R", right)):
        lift, bank, yaw, flex, pitch, roll = arm
        q["upper_arm."+side] = rot(-lift, bank, yaw)
        q["forearm."+side] = rot(-flex)
        q["hand."+side] = rot(pitch, roll)
    # The bell hangs freely rather than inheriting the hand's rotation.
    chain = q["spine"] @ q["chest"] @ q["upper_arm.R"] @ q["forearm.R"] @ q["hand.R"]
    q["Bell"] = chain.inverted() @ rot(bell[0], bell[1])
    q["Clapper"] = rot(bell[2])
    return q


def xyzw(q):
    return [round(v, 6) or 0 for v in (q.x, q.y, q.z, q.w)]


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(ROOT/"assets/bell-warden.glb"), bone_heuristic="BLENDER")
scene = bpy.context.scene
scene.render.fps = FPS
rig, = (o for o in scene.objects if o.type == "ARMATURE")
rig.animation_data_clear()
rig.animation_data_create()
for p in rig.pose.bones:
    p.matrix_basis.identity()
    p.rotation_mode = "QUATERNION"
bones = rig.data.bones
names = list(pose(*REST))
basis = {b.name: b.matrix_local.to_quaternion() for b in bones}
to_gltf = rot(-90) @ rig.matrix_world.to_quaternion()
data = {
    "fps": FPS,
    "rest": {k: xyzw(basis[bones[k].parent.name].inverted() @ basis[k]) for k in names},
    "restWorld": {k: xyzw(to_gltf @ basis[k]) for k in names},
    "clips": {},
}
for name, (contact, keys) in ACTIONS.items():
    action = bpy.data.actions.new(name)
    rig.animation_data.action = action
    previous = {}
    for frame, angles in keys.items():
        for k, delta in pose(*angles).items():
            q = basis[k].inverted() @ delta @ basis[k]
            if k in previous and q.dot(previous[k]) < 0:
                q.negate()
            previous[k] = q
            p = rig.pose.bones[k]
            p.rotation_quaternion = q
            p.keyframe_insert("rotation_quaternion", frame=frame)
    for curve in action.fcurves:
        for key in curve.keyframe_points:
            key.interpolation = "BEZIER"
            key.handle_left_type = key.handle_right_type = "AUTO_CLAMPED"
    tracks = {k: [] for k in names}
    end = max(keys)
    previous.clear()
    for frame in range(end+1):
        scene.frame_set(frame)
        for k, values in tracks.items():
            q = rig.pose.bones[k].rotation_quaternion.normalized()
            if k in previous and q.dot(previous[k]) < 0:
                q.negate()
            previous[k] = q
            assert abs(q.magnitude-1) < 1e-5
            values.extend(xyzw(q))
        for side in ("L", "R"):
            foot = rig.pose.bones["foot."+side]
            assert (foot.head-foot.bone.head_local).length < 1e-5
    data["clips"][name] = {"duration": end/FPS, "contact": contact, "tracks": tracks}

(ROOT/"warden-arts.json").write_text(json.dumps(data, separators=(",", ":"), allow_nan=False)+"\n")
