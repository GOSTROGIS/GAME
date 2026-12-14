"""Ilar Rook, The Unhoused Shadow.
Run with Blender 4.3 as -- ORIGINAL.glb model.glb.
The original is actor-production/work/actor-drafts/cast/ilar_rook_unhoused_shadow/ilar-rook-unhoused-shadow-authored.glb
Archive revision 28bf54a041f7daa2223973e466582b076bcd4e12.
SHA-256 497325c1d48e70603a20141f89658f827c7542f9fcec0e425a65235087db8504.
Preserve its continuous charcoal grain,
original posterior and front faces, separate frame and convex brass tenancy seal.
"""

import sys, bpy, hashlib
from pathlib import Path
from math import pi, tau, sin, cos

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from harbor_mesh import solve

source, target = map(Path, sys.argv[-2:])
assert source.resolve() != target.resolve()
assert (
    hashlib.sha256(source.read_bytes()).hexdigest()
    == "497325c1d48e70603a20141f89658f827c7542f9fcec0e425a65235087db8504"
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
rig = bpy.data.objects["Ilar Rook"]
# The Blender importer adds a non-rendering Icosphere for joint display.
for item in list(bpy.context.scene.objects):
    if item.type == "MESH" and item.parent is None and item.name == "Icosphere":
        bpy.data.objects.remove(item, do_unlink=True)
pieces = [o for o in bpy.context.scene.objects if o.type == "MESH"]
assert len(pieces) == 20
F = -Y
sides = (-1, 1)
names = {
    "root": "Root",
    "chest": "Chest",
    "head": "Head",
    "seal": "Seal",
    "threshold": "Threshold",
}
for s in sides:
    side = "R" if s < 0 else "L"
    for original, new in [
        ("upper", "Arm"),
        ("fore", "Forearm"),
        ("fingers", "Hand"),
        ("thigh", "Thigh"),
        ("shin", "Shin"),
        ("toes", "Foot"),
    ]:
        names[f"{original}.{side}"] = f"{new}.{s}"
for a, b in names.items():
    rig.data.bones[a].name = b
    for o in pieces:
        if a in o.vertex_groups:
            o.vertex_groups[a].name = b
# Independent digits pivot at the widest first knuckle, keeping the exact
# painted contact at rest. The main shadow retains its original blend weights.
bpy.ops.object.select_all(action="DESELECT")
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
digits = []
for i, o in enumerate(
    sorted(
        (o for o in pieces if o.name.startswith("Long articulated digit")),
        key=lambda o: o.name,
    )
):
    s = -1 if i < 4 else 1
    j = i % 4
    digit = bones.new(f"Digit.{s}.{j}")
    digit.parent = bones[f"Hand.{s}"]
    end = max(v.co.z for v in o.data.vertices)
    roots = [v.co for v in o.data.vertices if v.co.z > end - 0.011]
    digit.head = sum(roots, V((0, 0, 0))) / len(roots)
    digit.tail = digit.head - 0.092 * Z
    digits.append((o, digit.name))
marker = bones.new("Eviction")
marker.head = V((0, 0.131, 0.0878))
marker.tail = marker.head + 0.153 * X
marker.parent = bones["Threshold"]
bpy.ops.object.mode_set(mode="OBJECT")
for o, n in digits:
    o.vertex_groups.clear()
    o.vertex_groups.new(name=n).add([v.index for v in o.data.vertices], 1, "REPLACE")


# Add a fine bronze sill, with a notch at either end lining up with the jambs.
def witness():
    verts = []
    faces = []
    for p, h in [
        (V((-0.049, 0.132, 0.101)), V((0.339, 0.009, 0.008))),
        (V((-0.385, 0.133, 0.111)), V((0.012, 0.011, 0.024))),
        (V((0.288, 0.131, 0.151)), V((0.011, 0.011, 0.061))),
    ]:
        n = len(verts)
        for s in sides:
            for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
                verts.append(p + V((h.x * i, h.y * j, h.z * s)))
        faces.extend([(n, n + 3, n + 2, n + 1), (n + 4, n + 5, n + 6, n + 7)])
        for i in range(4):
            a = n + i
            b = n + (i + 1) % 4
            faces.append((a, b, b + 4, a + 4))
    mesh = bpy.data.meshes.new("Right of passage")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    node = bpy.data.objects.new("Notched brass sill", mesh)
    bpy.context.collection.objects.link(node)
    mesh.materials.append(bpy.data.materials["Worn bronze seal"])
    node.parent = rig
    node.modifiers.new("Bind", "ARMATURE").object = rig
    node.vertex_groups.new(name="Eviction").add(list(range(len(verts))), 1, "REPLACE")
    return node


pieces.append(witness())
low = min(v.co.z for o in pieces for v in o.data.vertices)
assert 0.017 < low < 0.019
bpy.ops.object.select_all(action="DESELECT")
for o in pieces:
    o.select_set(True)
bpy.context.view_layer.objects.active = bpy.data.objects["Continuous charcoal witness"]
bpy.ops.object.join()
witness_body = bpy.context.object
assert len(witness_body.data.vertices) > 37000
bind = {b.name: b.head_local.copy() for b in rig.data.bones}
door = bind["Threshold"]
sill = bind["Eviction"]
counts = dict(Idle=121, Move=49, Attack=92, Hit=33, Victory=112, Yield=97)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 92, b / 92, c / 92, d / 92)

    walk = float(name == "Move")
    check = beat("Idle", 0.079, 0.247, 0.462, 0.806)
    lease = cue(2, 18, 24, 42)
    unseal = cue(17, 31, 37, 51)
    throw = cue(30, 51, 55, 76)
    shut = cue(52, 71, 77, 89)
    hit = beat("Hit", 0.027, 0.147, 0.248, 0.573)
    tremble = beat("Hit", 0.239, 0.493, 0.601, 0.919)
    witness = beat("Victory", 0.062, 0.267, 0.649, 0.946)
    bow = beat("Victory", 0.337, 0.491, 0.559, 0.837)
    fold = beat("Yield", 0.083, 0.692)
    sink = beat("Yield", 0.354, 0.917)
    baseline = -low * Z
    shift = baseline + V(
        (
            0.019 * sin(p)
            + 0.047 * walk * cos(p)
            - 0.118 * lease
            + 0.093 * throw
            - 0.087 * hit,
            -0.031
            + 0.036 * cos(p)
            + 0.041 * lease
            - 0.182 * throw
            + 0.048 * hit
            - 0.109 * fold,
            -0.017
            + 0.009 * sin(2 * p)
            - 0.036 * walk
            - 0.024 * walk * cos(2 * p)
            - 0.072 * lease
            - 0.119 * throw
            - 0.084 * hit
            - 0.294 * fold,
        )
    )
    key("Root", Q(), shift)
    for s in sides:
        a, b, h = [bind[f"{n}.{s}"] for n in ["Thigh", "Shin", "Foot"]]
        phase = p + pi * (s > 0)
        target = (
            h
            + baseline
            + walk * (0.213 * cos(phase) * Y + 0.154 * max(0, sin(phase)) ** 2 * Z)
        )
        u, v, slide = solve(a, b, h, a + shift, target, F + 0.241 * s * X)
        key(f"Thigh.{s}", u, slide)
        key(f"Shin.{s}", u.inverted() @ v)
        key(f"Foot.{s}", v.inverted())
    key(
        "Chest",
        Q(
            Z,
            0.076 * sin(p)
            + 0.142 * walk * cos(p)
            + 0.576 * lease
            - 0.373 * throw
            + 0.178 * shut
            - 0.321 * hit
            - 0.153 * check,
        )
        @ Q(
            X,
            0.034 * cos(p)
            + 0.046 * walk
            - 0.139 * lease
            + 0.364 * throw
            - 0.233 * hit
            + 0.151 * tremble
            - 0.126 * witness
            + 0.428 * fold,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.132 * sin(p)
            + 0.316 * check
            - 0.461 * lease
            + 0.297 * throw
            + 0.319 * tremble
            + 0.277 * witness,
        )
        @ Q(
            X,
            0.056 * cos(2 * p)
            + 0.273 * lease
            - 0.159 * throw
            - 0.173 * hit
            + 0.223 * bow
            + 0.288 * sink,
        ),
    )
    key(
        "Seal",
        Q(Y, 0.018 * sin(p) + 0.138 * lease - 0.131 * throw + 0.063 * hit),
        F * (0.014 * lease + 0.026 * unseal + 0.011 * witness),
    )
    for s in sides:
        left = s < 0
        reach = 1 if left else 0.751
        key(
            f"Arm.{s}",
            Q(
                Y,
                -s
                * (
                    0.068
                    + 0.047 * sin(p)
                    + 0.469 * lease
                    + 0.311 * unseal
                    + 0.193 * hit
                    + 0.571 * witness
                ),
            )
            @ Q(
                X,
                -0.037
                + 0.284 * walk * s * cos(p)
                - 0.379 * lease
                - 0.179 * unseal
                - 0.907 * throw * reach
                - 0.296 * tremble
                - 0.873 * bow
                - 0.267 * fold,
            ),
        )
        key(
            f"Forearm.{s}",
            Q(
                X,
                -0.113
                - 0.687 * lease
                - 0.393 * unseal
                - 0.527 * throw
                - 0.133 * hit
                - 0.441 * witness
                + 0.073 * shut,
            )
            @ Q(Z, 0.143 * s * lease + 0.243 * s * throw + 0.284 * s * hit),
        )
        key(
            f"Hand.{s}",
            Q(
                Y,
                0.117 * s * sin(2 * p)
                + 0.161 * s * lease
                - 0.307 * s * throw
                + 0.316 * s * hit,
            )
            @ Q(X, 0.081 * cos(p) + 0.451 * throw - 0.211 * hit + 0.238 * witness),
        )
        for j in range(4):
            key(
                f"Digit.{s}.{j}",
                Q(
                    Y,
                    s
                    * (j - 1.5)
                    * (
                        0.031
                        + 0.022 * sin(p + j)
                        + 0.093 * lease
                        + 0.136 * throw
                        + 0.063 * hit
                        + 0.086 * witness
                    ),
                )
                @ Q(
                    X,
                    0.067 * sin(2 * p + j)
                    - 0.441 * lease
                    + 0.196 * throw
                    - 0.176 * hit
                    - 0.316 * sink,
                ),
            )
    # The body travels out of the room. At frame 51 the whole threshold strikes.
    turn = Q(
        Z,
        (
            0.071 * sin(p)
            + 0.164 * walk * cos(p)
            - 0.216 * lease
            + 0.386 * unseal
            + 0.133 * hit
            - 0.291 * fold
        )
        * (1 - throw),
    ) @ Q(
        X, (0.021 * cos(p) + 0.086 * lease - 0.061 * hit + 0.173 * sink) * (1 - throw)
    )
    loc = (
        door
        + baseline
        + 0.026 * Y
        + 0.066 * lease * Y
        + 0.222 * unseal * Z
        + 0.214 * shut * Z
        + 0.082 * hit * Z
    )
    loc = loc.lerp(V((0, -2.192, 0.019)) - (sill - door), throw)
    key("Threshold", turn, loc - door - shift)
    key("Eviction", Q())


bake(rig, tuple(counts.values()), pose)
