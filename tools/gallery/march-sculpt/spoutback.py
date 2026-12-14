"""spoutback. Blender 4.3, with original painted model and armature.
blender -b -t 1 --python-exit-code 1 -P spoutback.py -- ORIGINAL.glb model.glb
ORIGINAL.glb is work/actor-drafts/bestiary/spoutback/spoutback-authored.glb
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
    == "beebe6df07efe3fc7008b81ab25632e5eda009ea5ef74ede15351405517b6668"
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


body.data.materials[0].name = "Cistern"
m = Matrix.Rotation(-pi / 2, 4, "Z")
rig.data.transform(m)
body.data.transform(m)
for a, b in (("body", "Root"), ("bubble", "Drop")):
    rig.data.bones[a].name = b
    if a in body.vertex_groups:
        body.vertex_groups[a].name = b
# Restore the painted perspective's foreshortened feet to a common ground plane.
for i in range(8):
    n = f"leg.{i}.3"
    g = body.vertex_groups[n]
    vs = [
        v
        for v in body.data.vertices
        if any(t.group == g.index and t.weight > 0.41 for t in v.groups)
    ]
    floor = min(v.co.z for v in vs)
    joint_z = rig.data.bones[n].head_local.z
    for v in vs:
        w = ease((joint_z - v.co.z) / (joint_z - floor))
        v.co.z += (0.014 - floor) * w
        v.co.x += w * (0.19 if i < 4 else -0.19)
for v in body.data.vertices:
    for t in v.groups:
        k = body.vertex_groups[t.group].name.split(".")
        if k[0] == "leg" and int(k[1]) in (2, 3, 6, 7):
            v.co.x += (
                t.weight
                * (0.187 if int(k[1]) < 4 else -0.187)
                * ease((0.85 - v.co.y) / 1.21)
            )
    if v.co.z < 0.01:
        v.co.z = 0.01
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
c = pt(-0.038, 0.442, 0.714)
joint("Head", c, c + 0.194 * F, "Root")
for s in sides:
    a = c + pt(0.115 * s, 0.077, -0.029)
    joint(f"Fang.{s}", a, a + 0.166 * F - 0.113 * Z, "Head")
for i in range(8):
    a = pt(-0.04, 0.721, 1.114)
    joint(f"Rain.{i}", a, a + 0.063 * F, "spout")
mesh.sculpt()
clay = mesh.front = material("Fired clay", (0.211, 0.085, 0.037))
dark = material("Dark joint", (0.024, 0.012, 0.009))
twine = material("Waxed cord", (0.441, 0.274, 0.127))
water = material("Rain pool", (0.027, 0.35, 0.405))
sheen = material("Wet enamel", (0.412, 0.791, 0.893))
egg(c, 0.176, 0.191, 0.123, "Head", dark)
egg(c + 0.055 * Z, 0.171, 0.181, 0.109, "Head", clay)
for s in sides:
    for j in range(80):
        a = rand(0.06, 1.64)
        t = rand(0.14, 1.14)
        u = c + pt(
            s * 0.169 * cos(a) * cos(t), 0.184 * sin(a) * cos(t), 0.055 + 0.106 * sin(t)
        )
        arc(
            [u, u + pt(0.007 * s, -0.017, 0.012), u + pt(0.014 * s, -0.043, 0.019)],
            lambda t: 0.005 * (1 - t**2),
            "Head",
            [twine, dark, clay, clay, clay][j % 5],
            5,
            4,
        )
    for j in range(3):
        a = 0.26 + 0.42 * j
        u = c + pt(s * 0.176 * sin(a), 0.189 * cos(a), 0.051 - j * 0.013)
        r = 0.036 - j * 0.005
        egg(u, r, r, r, "Head", dark)
        egg(u + 0.024 * F + 0.017 * Z, 0.007, 0.007, 0.006, "Head", sheen)
    n = f"Fang.{s}"
    a = rig.data.bones[n].head_local
    b = a + pt(0.024 * s, 0.144, -0.037)
    arc(
        [a, b, b + pt(-0.074 * s, 0.089, -0.137)],
        lambda t: 0.057 * (1 - t**3),
        n,
        dark,
        21,
        11,
    )
    for j in range(62):
        w = a.lerp(b, rand(0.161, 0.947)) + pt(
            s * rand(0.032, 0.067), 0, rand(-0.03, 0.031)
        )
        arc(
            [w, w + 0.058 * F + 0.021 * Z, w + pt(0.032 * s, 0.097, -0.045)],
            lambda t: 0.007 * (1 - t**0.9),
            n,
            clay if j % 4 else twine,
            9,
            4,
        )
# Follow the existing painted vessel contour at the waterline.
g = body.vertex_groups["bladder"]
vs = [
    v.co
    for v in body.data.vertices
    if any(t.group == g.index and t.weight > 0.5 for t in v.groups)
]
center = pt(0.1, -0.4, 1.174)
for j in range(2):
    line = []
    for k in range(80):
        a = tau * k / 80
        d = cos(a) * X + sin(a) * F
        u = center + 0.017 * j * Z
        p = min(
            vs,
            key=lambda v: abs((v - u).dot(Z))
            + abs((v - u).dot(d.cross(Z)))
            - 0.31 * (v - u).dot(d),
        )
        line.append(u + d * ((p - u).dot(d) + 0.013))
    for k, u in enumerate(line):
        arc(
            [u, line[(k + 1) % 80]],
            0.012 if j == 0 else 0.005,
            "bladder",
            water if j == 0 else sheen,
            3,
            6,
        )
o = pt(-0.039, 0.716, 1.0)
egg(o, 0.028, 0.029, 0.042, "Drop", water)
arc([o, o + 0.063 * Z, o + 0.164 * Z], lambda t: 0.022 * (1 - t**0.41), "Drop", water)
egg(o + 0.023 * F + 0.012 * Z, 0.009, 0.009, 0.013, "Drop", sheen)
for i in range(8):
    n = f"Rain.{i}"
    a = rig.data.bones[n].head_local
    egg(a, 0.025, 0.078, 0.027, n, water)
    egg(a + 0.018 * Z, 0.012, 0.043, 0.011, n, sheen)
mesh.finish("Water teeth and cistern")
counts = dict(Idle=114, Move=46, Attack=100, Hit=30, Victory=116, Yield=84)


def pose(name, t, p, key, beat):
    fill = beat("Attack", 0.024, 0.097, 0.111, 0.192) + beat(
        "Attack", 0.19, 0.264, 0.283, 0.361
    )
    spit = beat("Attack", 0.342, 0.48, 0.49, 0.719)
    hit = beat("Hit", 0, 0.172, 0.331, 0.813)
    win = beat("Victory", 0.041, 0.26, 0.767, 0.947)
    fall = beat("Yield", 0.072, 0.91)
    moving = float(name == "Move")
    shift = Z * (
        0.018 + 0.012 * sin(p) - 0.267 * fall + 0.071 * win - 0.057 * hit
    ) + F * (0.084 * spit - 0.087 * hit)
    key("Root", Q(), shift)
    key(
        "Head",
        Q(X, 0.054 * cos(p) - 0.141 * fill + 0.211 * hit + 0.278 * fall)
        @ Q(Z, 0.094 * sin(p)),
    )
    for s in sides:
        key(f"Fang.{s}", Q(Z, s * (0.082 * cos(2 * p) + 0.247 * spit + 0.212 * win)))
    key(
        "bladder",
        Q(X, 0.033 * cos(p) + 0.121 * hit - 0.128 * fall),
        Z * (0.067 * fill - 0.042 * spit),
    )
    key("spout", Q(X, 0.031 * cos(p) - 0.126 * fill - 0.174 * spit + 0.251 * fall))
    key(
        "Drop",
        Q(Z, 0.172 * sin(2 * p) + 0.51 * fill),
        -Z * (0.019 * cos(p) + 0.078 * fill),
    )
    key("anchor", Q(X, 0.131 * sin(p) + 0.29 * hit))
    for i in range(8):
        phase = p + (i + i // 4) * pi
        lift = max(0, sin(phase)) ** 2 * moving
        for j in range(4):
            key(
                f"leg.{i}.{j}",
                Q(Z, (0.023 + 0.132 * moving) * cos(phase + 0.4 * j) * (-1) ** j),
                (0.032 * lift * Z + 0.028 * moving * F * cos(phase) - shift * 0.25),
            )
        n = f"Rain.{i}"
        v = beat(
            "Attack",
            0.321 + i * 0.011,
            0.47 + i * 0.011,
            0.471 + i * 0.011,
            0.548 + i * 0.011,
        )
        key(
            n,
            Q(X, 0.131 * cos(p + i) + v * 0.21),
            v * pt(0.419 * sin(4 * i), 1.524, 0.27 * cos(i) + 0.14),
        )
        b = rig.pose.bones[n]
        b.scale = V((1, 1, 1)) * (0.0001 + v)
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
