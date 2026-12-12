"""Blender 4.3: append two sampled actions without re-encoding the existing GLB.
Run with -- path/to/original.glb output.glb. Use assets at 73fe435 as inputs.
"""

import bpy, sys, json, struct, math
from pathlib import Path
from mathutils import Quaternion, Vector, Matrix
from collections import defaultdict

source, target = map(Path, sys.argv[sys.argv.index("--") + 1 :])
actor = source.stem
root = {"bell-warden": "pelvis", "vesper-cant": "root", "knucklelatch": "thorax"}[actor]
raw = source.read_bytes()
size = struct.unpack_from("<I", raw, 12)[0]
doc = json.loads(raw[20 : 20 + size])
blob = bytearray(raw[28 + size :])
assert len(doc["buffers"]) == 1 and not any(
    a["name"] in ("Yield", "Victory") for a in doc["animations"]
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source.resolve()))
rig = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
rig.animation_data_clear()
bones = rig.pose.bones
ids = {doc["nodes"][i]["name"]: i for i in doc["skins"][0]["joints"]}
# Blender and glTF can pick different local rolls. Conjugate world-space
# deltas into each respective rest frame before sampling and writing keys.
base = {}
world = {}
for b in bones:
    node = doc["nodes"][ids[b.name]]
    x, y, z, w = node.get("rotation", [0, 0, 0, 1])
    base[b.name] = Quaternion((w, x, y, z))
    world[b.name] = (world[b.parent.name] if b.parent else Quaternion()) @ base[b.name]
carrier = rig.matrix_world.to_quaternion()
convert = Quaternion((1, 0, 0), -math.pi / 2) @ carrier.inverted()


def rotate(name, pitch=0, yaw=0, roll=0):
    q = (
        Quaternion((0, 0, 1), math.radians(yaw))
        @ Quaternion((1, 0, 0), math.radians(pitch))
        @ Quaternion((0, 1, 0), math.radians(roll))
    )
    b = bones[name]
    r = carrier @ b.bone.matrix_local.to_quaternion()
    b.rotation_mode = "QUATERNION"
    b.rotation_quaternion = r.inverted() @ q @ r
    g = world[name]
    local = base[name] @ g.inverted() @ convert @ q @ convert.inverted() @ g
    samples[name, "rotation"].append((local.x, local.y, local.z, local.w))


def ease(t, a, b):
    x = min(1, max(0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def pose(t, yielding):
    recoil = ease(t, 0, 0.11) - ease(t, 0.11, 0.36)
    settle = ease(t, 0.12, 0.74) + 0.09 * (ease(t, 0.6, 0.74) - ease(t, 0.74, 0.97))
    follow = ease(t, 0.28, 0.94)
    lift = ease(t, 0.06, 0.58) - 0.32 * ease(t, 0.62, 1)
    if actor == "bell-warden":
        if yielding:
            rotate("chest", -21 * recoil + 33 * settle, 11 * settle, 5 * settle)
            rotate("head", -13 * recoil + 19 * follow)
            rotate("thigh.L", -47 * settle)
            rotate("shin.L", 76 * settle)
            rotate("foot.L", -29 * settle)
            rotate("thigh.R", -13 * settle)
            rotate("shin.R", 66 * settle)
            rotate("foot.R", -22 * settle)
            rotate("upper_arm.L", -42 * settle)
            rotate("forearm.L", -12 * follow)
            rotate("upper_arm.R", -48 * settle, 0, -12 * follow)
        else:
            rotate("chest", -6 * lift, 11 * lift)
            rotate("head", -8 * lift, -9 * follow)
            rotate("upper_arm.L", -42 * lift, 0, 14 * lift)
            rotate("forearm.L", -62 * lift)
            rotate("hand.L", -9 * follow)
            rotate("forearm.R", -21 * lift)
    elif actor == "vesper-cant":
        rotate("chest", -14 * recoil + 22 * settle if yielding else -6 * lift)
        rotate("neck", 14 * follow if yielding else -4 * lift)
        rotate("head", 12 * follow if yielding else -9 * lift)
        rotate("halo", 0, 0, 12 * follow if yielding else -9 * lift)
        for side, s in [("L", 1), ("R", -1)]:
            rotate(
                "wing." + side,
                -14 * settle if yielding else 4 * lift,
                s * (39 * settle if yielding else -23 * lift),
                s * (34 * settle if yielding else -21 * lift),
            )
            rotate(
                "wingtip." + side,
                8 * follow,
                s * (18 * follow if yielding else -16 * lift),
                s * (24 * follow if yielding else -11 * lift),
            )
            rotate(
                "arm." + side,
                -12 * settle if yielding else -38 * lift,
                0,
                s * (17 * follow if yielding else -26 * lift),
            )
            rotate("forearm." + side, -27 * follow if yielding else -12 * lift)
    else:
        if yielding:
            rotate("thorax", -8 * recoil + 4 * settle, 6 * settle)
            for i in range(6):
                sign = 1 if i < 3 else -1
                bend = ease(t, 0.08 + 0.03 * i, 0.61 + 0.03 * i)
                rotate(f"walk.{i}.0", 0, 0, sign * 26 * bend)
                rotate(f"walk.{i}.1", 0, 0, -sign * 12 * bend)
            rotate("hinge.arm", -12 * settle, 23 * follow)
            rotate("far.arm", -9 * settle, -9 * follow)
            rotate("eye.0", 24 * follow)
            rotate("eye.1", 20 * follow)
        else:
            snap = math.sin(4 * math.pi * ease(t, 0.28, 0.9)) ** 2
            rotate("hinge.arm", -44 * lift, -8 * lift)
            rotate("upper.beak", 0, -9 * snap, -18 * snap)
            rotate("lower.beak", 0, 9 * snap, 18 * snap)
            rotate("far.arm", -17 * lift)
            rotate("thorax", -6 * lift, 9 * lift)


def accessor(values, kind):
    flat = [x for v in values for x in v]
    data = struct.pack("<%df" % len(flat), *flat)
    doc["bufferViews"].append(
        dict(buffer=0, byteOffset=len(blob), byteLength=len(data))
    )
    blob.extend(data)
    a = dict(
        bufferView=len(doc["bufferViews"]) - 1,
        componentType=5126,
        count=len(values),
        type=kind,
    )
    if kind == "SCALAR":
        a.update(min=[min(flat)], max=[max(flat)])
    doc["accessors"].append(a)
    return len(doc["accessors"]) - 1


for clip, frames in [("Yield", 30), ("Victory", 36)]:
    samples = defaultdict(list)
    for b in bones:
        b.matrix_basis = Matrix.Identity(4)
    for frame in range(frames + 1):
        pose(frame / frames, clip == "Yield")
        # Sample the evaluated skin so the lowest contact stays on the floor.
        dg = bpy.context.evaluated_depsgraph_get()
        floor = min(
            (obj.matrix_world @ v.co).z
            for obj in dg.objects
            if obj.type == "MESH"
            for v in obj.data.vertices
        )
        if frame == 0:
            baseline = floor
        start = Vector(doc["nodes"][ids[root]]["translation"])
        samples[root, "translation"].append(
            tuple(start + Vector((0, baseline - floor, 0)))
        )
    timeline = accessor([(i / 24,) for i in range(frames + 1)], "SCALAR")
    action = dict(name=clip, channels=[], samplers=[])
    for (name, path), values in samples.items():
        assert len(values) == frames + 1
        output = accessor(values, "VEC4" if path == "rotation" else "VEC3")
        action["channels"].append(
            dict(
                sampler=len(action["samplers"]), target=dict(node=ids[name], path=path)
            )
        )
        action["samplers"].append(
            dict(input=timeline, output=output, interpolation="LINEAR")
        )
    doc["animations"].append(action)
doc["buffers"][0]["byteLength"] = len(blob)
body = json.dumps(doc, separators=(",", ":")).encode()
body += b" " * (-len(body) % 4)
target.write_bytes(
    struct.pack("<4sIII4s", b"glTF", 2, 28 + len(body) + len(blob), len(body), b"JSON")
    + body
    + struct.pack("<I4s", len(blob), b"BIN\0")
    + blob
)
