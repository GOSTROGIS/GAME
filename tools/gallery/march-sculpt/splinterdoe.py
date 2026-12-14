"""splinter_doe. Blender 4.3, with original painted model and armature.
blender -b -t 1 --python-exit-code 1 -P splinterdoe.py -- ORIGINAL.glb model.glb
ORIGINAL.glb is work/actor-drafts/bestiary/splinter_doe/splinter-doe-authored.glb
from archive revision 28bf54a041f7daa2223973e466582b076bcd4e12.
"""

import bpy, sys, hashlib, random
from math import sin, cos, tau, pi, atan2, exp
from pathlib import Path
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake

source = Path(sys.argv[-2])
assert (
    hashlib.sha256(source.read_bytes()).hexdigest()
    == "a79940855bf9b661ca25f03e395453f8b456e9f74f069d1c630309cc7e450434"
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
import harbor_mesh as mesh
from harbor_mesh import group, oval, tube, material, solve, joint, ease

rig = mesh.rig = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
parts = [
    o
    for o in bpy.context.scene.objects
    if o.type == "MESH" and o.find_armature() == rig
]
body = max(parts, key=lambda o: len(o.data.vertices))
F = mesh.F = -Y
mesh.R = X
sides = (-1, 1)
rng = random.Random(3445)
rand = rng.uniform


def pt(x, d, h):
    return x * X + d * F + h * Z


def bind(o, v, values):
    for w in list(v.groups):
        o.vertex_groups[w.group].remove([v.index])
    for b, w in values:
        g = o.vertex_groups.get(b) or o.vertex_groups.new(name=b)
        if w > 0.00001:
            g.add([v.index], w, "REPLACE")


def arc(l, r, w, m, n=12, k=7):
    tube(lambda t: mesh.path(l, t), r, group(w), m, n, k)


def ring(o, a, b, r, w, m, n=26):
    tube(lambda t: o + a * cos(tau * t) + b * sin(tau * t), r, group(w), m, n, 6)


def egg(o, x, y, z, w, m, n=16):
    oval(o, x * X, y * Y, z * Z, m, group(w), n, max(n // 2, 4))


for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj not in parts:
        bpy.data.objects.remove(obj, do_unlink=True)
body.data.materials[0].name = "Splinter oak"
m = (
    Matrix.Scale(2.472, 4)
    @ Matrix.Translation(pt(0, 0, 0.518))
    @ Matrix.Rotation(pi / 2, 4, "Z")
)
rig.data.transform(m)
body.data.transform(m)
for a, b in (
    ("spine", "Root"),
    ("head", "Head"),
    ("ear.near", "Ear.1"),
    ("ear.far", "Ear.-1"),
):
    rig.data.bones[a].name = b
    if a in body.vertex_groups:
        body.vertex_groups[a].name = b
# Separate the two forelegs through the depth of the carved body.
for v in body.data.vertices:
    d = -v.co.y
    if d > 0.487 and v.co.z < 1.437:
        v.co.x += (0.112 if v.co.x > 0 else -0.112) * ease((1.437 - v.co.z) / 0.466)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
for s, j in ((1, "near"), (-1, "far")):
    for k in ("knee", "ankle", "hoof"):
        b = bones[f"fore.{j}.{k}"]
        b.use_connect = False
        b.head += s * 0.101 * X
        b.tail += s * 0.101 * X
    u = pt(s * 0.107, 0.994, 1.978)
    joint(f"Eye.{s}", u, u + 0.053 * Z, "Head")
for i in range(12):
    a = i / 11
    c = pt(0.071, -0.717 - 0.996 * a, 1.311 - 0.113 * sin(6 * a) + 0.319 * a**4)
    joint(f"Shard.{i}", c, c + 0.1 * Z, "shadow.thread" if i < 7 else "shadow.arc")
mesh.sculpt()
bark = mesh.front = material("Bark", (0.054, 0.024, 0.013))
amber = material("Sap gold", (0.579, 0.224, 0.024))
iris = material("Glass iris", (0.776, 0.448, 0.196))
dark = material("Dark grain", (0.017, 0.011, 0.009))
wood = material("Cut wood", (0.364, 0.216, 0.113))


def chip(o, a, b, w, m):
    tip = o + a
    mesh.grid(
        4,
        4,
        lambda t, v: (
            o.lerp(tip, t)
            + b * (2 * v - 1) * sin(pi * t) ** 0.571
            + 0.014 * X * sin(t * pi) * sin(v * pi),
            group(w),
            (v, t),
        ),
        m,
    )
    arc(
        [o, o + a * 0.36 + 0.009 * X, tip],
        lambda t: 0.004 * (1 - 0.963 * t),
        w,
        bark,
        5,
        4,
    )


for i in range(12):
    n = f"Shard.{i}"
    c = rig.data.bones[n].head_local
    for j in range(9):
        u = pt(rand(-0.096, 0.098), rand(-0.093, 0.082), rand(-0.078, 0.086))
        chip(
            c + u,
            pt(rand(-0.082, 0.048), -rand(0.043, 0.197), rand(-0.043, 0.07)),
            Z * rand(0.009, 0.023),
            n,
            [bark, dark, wood, bark][j % 4],
        )
for s in sides:
    n = f"Eye.{s}"
    o = rig.data.bones[n].head_local
    egg(o - s * 0.018 * X, 0.026, 0.043, 0.022, n, dark)
    for j in range(29):
        t = j * 2 * pi / 29
        u = o + pt(-s * 0.006, 0.043 * cos(t), 0.027 * sin(t))
        chip(
            u,
            pt(-s * 0.036, 0.079 * cos(t) - 0.015, 0.059 * sin(t)),
            pt(0.003 * s, -0.012 * sin(t), 0.012 * cos(t)),
            n,
            [wood, bark, dark, bark][j % 4],
        )
    egg(o, 0.022, 0.028, 0.014, n, amber)
    egg(o + s * 0.014 * X, 0.012, 0.017, 0.008, n, iris)
    for j in range(9):
        u = o + pt(s * 0.013, rand(-0.02, 0.043), rand(0.014, 0.052))
        chip(u, pt(-0.026 * s, -0.136, 0.084), Z * 0.011, n, wood if j % 3 else bark)
mesh.finish("Shards of the iron tree")


def pose(name, t, p, key, beat):
    leap = beat("Attack", 0.044, 0.218, 0.26, 0.501)
    rush = beat("Attack", 0.177, 0.501, 0.502, 0.861)
    hit = beat("Hit", 0, 0.226, 0.331, 0.828)
    win = beat("Victory", 0.091, 0.403, 0.687, 0.985)
    fall = beat("Yield", 0.041, 0.912)
    pace = float(name == "Move")
    key(
        "Root",
        Q(Z, 0.059 * sin(p) + 0.117 * hit),
        Z * (0.061 * sin(p) + 0.174 * pace * sin(p) ** 2 + 0.268 * leap - 0.173 * fall)
        + F * (0.526 * rush - 0.114 * hit),
    )
    key("shoulders", Q(X, 0.034 * sin(p) - 0.127 * leap + 0.089 * rush))
    key("neck", Q(X, 0.039 * cos(p) + 0.169 * rush - 0.137 * win + 0.228 * fall))
    key("Head", Q(Y, 0.057 * sin(p) + 0.195 * hit) @ Q(X, -0.209 * leap + 0.178 * rush))
    for s, j in ((1, "near"), (-1, "far")):
        key(
            f"Ear.{s}",
            Q(Z, s * (0.162 * cos(p) + 0.267 * leap - 0.254 * rush + 0.286 * win)),
        )
        key(f"Eye.{s}", Q(Y, 0.059 * sin(p) + 0.064 * rush))
        for end in ("fore", "hind"):
            k = 1 if end == "fore" else -1
            cycle = k * s * (0.041 + 0.236 * pace) * sin(2 * p)
            n = end + "." + j + "."
            key(n + "hip", Q(X, cycle - 0.263 * leap + 0.118 * rush - 0.269 * k * fall))
            key(
                n + "knee",
                Q(X, -cycle * 0.94 + k * (0.447 * leap - 0.161 * rush) - 0.261 * fall),
            )
            key(n + "ankle", Q(X, 0.141 * cos(p + s) + 0.146 * rush - 0.55 * k * leap))
            key(n + "hoof", Q(X, -0.156 * cos(p * 2) + 0.246 * leap))
    for i, n in enumerate(("tail.root", "tail.fan", "shadow.thread", "shadow.arc")):
        key(
            n,
            Q(Z, 0.122 * cos(2 * p - i) + 0.238 * hit - 0.138 * rush)
            @ Q(X, 0.086 * sin(p - i) + 0.167 * leap),
        )
    for i in range(12):
        split = beat("Attack", 0.02 + i * 0.013, 0.297, 0.319, 0.701)
        key(
            f"Shard.{i}",
            Q(Y, 0.326 * sin(2 * p - i) + 0.784 * split),
            V((0.073 * cos(p + i), 0, 0.042 * sin(2 * p + i)))
            + split * pt(0.222 * sin(i), 0.223, 0.121 * cos(i)),
        )


bake(rig, (114, 46, 100, 30, 116, 84), pose)
