"""salt_compass. Blender 4.3, with original painted model and armature.
blender -b -t 1 --python-exit-code 1 -P saltcompass.py -- ORIGINAL.glb model.glb
ORIGINAL.glb is work/actor-drafts/bestiary/salt_compass/salt-compass-authored.glb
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
    == "c5033d8bc007076bcf48e17450d4b31ec83c18c328aea6ecc43a11169eff24bf"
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


body.data.materials[0].name = "Wind salt"
m = Matrix.Translation(pt(0.405, 0, 0.042))
rig.data.transform(m)
for o in parts:
    o.data.transform(m)
    if o != body:
        for v in o.data.vertices:
            v.co.y += (
                0.34
                * ((v.co.x**2 + (v.co.z - 1.187) ** 2) ** 0.5)
                * (0.5 + 0.47 * sin(8 * v.co.z + 5 * v.co.x))
            )
axes = ["north", "east", "south", "west"]
for a, b in [("hub", "Head")] + [
    (d + ".hand", f"Palm.{i}") for i, d in enumerate(axes)
]:
    rig.data.bones[a].name = b
    for o in parts:
        if a in o.vertex_groups:
            o.vertex_groups[a].name = b
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
c = pt(0, 0, 1.187)
root = bones.new("Root")
root.head = c
root.tail = c + 0.126 * Z
bones["Head"].parent = root
for i in range(4):
    joint(f"Star.{i}", c, c + 0.043 * Z, "Head")
mesh.sculpt()
stone = mesh.front = material("Frosted ivory", (0.51, 0.43, 0.36))
white = material("White vein", (0.881, 0.803, 0.654))
slate = material("Rift", (0.028, 0.016, 0.032))
ice = material("Brine", (0.232, 0.514, 0.601))
ash = material("Trail", (0.117, 0.086, 0.124))
egg(c + 0.137 * F, 0.086, 0.032, 0.087, "Head", slate)
for s in sides:
    u = c + 0.161 * F * s
    ring(u, 0.114 * X, 0.114 * Z, 0.009, "Head", stone)
    ring(u, 0.086 * X, 0.086 * Z, 0.006, "Head", white)
    for i in range(32):
        d = Q(Y, i * pi / 16) @ Z
        arc([u + 0.089 * d, u + (0.111 if i % 4 else 0.137) * d], 0.004, "Head", white)
for i, d in enumerate(axes):
    w = f"Palm.{i}"
    b = rig.data.bones[w]
    a = (b.tail_local - b.head_local).normalized()
    side = F.cross(a).normalized()
    for j in range(27):
        u = b.head_local + a * rand(-0.027, 0.076) + rand(-0.041, 0.041) * side
        l = rand(0.019, 0.058)
        tip = (
            u
            + rand(0.009, 0.045) * side
            - l * a
            + rand(0.033, 0.069) * (F if j % 2 else -F)
        )
        arc(
            [u, u.lerp(tip, 0.57), tip],
            lambda t: 0.015 * (1 - t**3),
            w,
            white if j % 5 == 0 else stone,
            6,
            4,
        )
    r = Q(Y, i * pi / 2) @ Z
    h = F.cross(r)
    n = f"Star.{i}"
    u = c + 0.178 * F
    for k in range(5):
        v = u + h * (k - 2) * 0.009
        arc(
            [v, v + 0.032 * r, v + r * (0.117 - 0.021 * abs(k - 2))],
            lambda t: 0.008 * (1 - t * t),
            n,
            ice if k else white,
            9,
            5,
        )
    for j in range(5):
        u = c + r * rand(0.203, 0.41) + 0.04 * Y
        arc(
            [u, u + 0.087 * h + 0.136 * Y, u + 0.209 * h + 0.191 * Y - 0.123 * r],
            lambda t: 0.009 * (1 - t**0.78),
            d + ".arm",
            ash,
            19,
            4,
        )
mesh.finish("Salt dial and efflorescence")
counts = dict(Idle=114, Move=46, Attack=100, Hit=30, Victory=116, Yield=84)


def pose(name, t, p, key, beat):
    prep = beat("Attack", 0.03, 0.17, 0.198, 0.39)
    rush = beat("Attack", 0.19, 0.48, 0.49, 0.931)
    spin = beat("Attack", 0.152, 0.58)
    hit = beat("Hit", 0, 0.216, 0.32, 0.92)
    win = beat("Victory", 0.041, 0.269, 0.767, 0.977)
    fall = beat("Yield", 0.062, 0.89)
    moving = float(name == "Move")
    key(
        "Root",
        Q(X, 1.529 * fall - 0.09 * hit),
        Z * (0.032 * sin(p) + 0.156 * rush + 0.13 * win - 0.881 * fall)
        + F * (0.534 * rush - 0.171 * hit),
    )
    key(
        "Head",
        Q(
            Y,
            0.074 * sin(p)
            - 0.417 * prep
            + tau * spin
            + p * moving
            + 0.472 * hit
            + win * 0.651,
        ),
    )
    for i, d in enumerate(axes):
        axis = Q(Y, i * pi / 2) @ X
        f = sin(p * 2 - i * pi / 2)
        key(d + ".arm", Q(axis, 0.078 * f + 0.271 * prep - 0.196 * win - 0.146 * fall))
        key(
            d + ".forearm",
            Q(axis, 0.113 * cos(p + i) + 0.315 * rush + 0.261 * hit + 0.124 * fall),
        )
        key(f"Palm.{i}", Q(axis, 0.211 * f + 0.61 * prep - 0.347 * rush + 0.28 * win))
        burst = beat("Attack", 0.276, 0.49, 0.491, 0.711)
        key(
            f"Star.{i}",
            Q(Y, p + 0.098 * f),
            burst * (1.511 * F + (Q(Y, i * pi / 2) @ Z) * 0.415),
        )
        if d != "east":
            key(
                "shade." + d,
                Q(Y, 0.116 * sin(p + i) + 0.32 * prep - 0.138 * rush)
                @ Q(axis, 0.129 * f),
            )


bake(rig, tuple(counts.values()), pose)
