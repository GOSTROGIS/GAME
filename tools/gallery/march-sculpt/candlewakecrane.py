"""Candlewake Crane • Hollow Abbey. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from measured import paint

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as mesh
from harbor_mesh import (
    group,
    mix,
    grid,
    oval,
    tube,
    path,
    profile,
    ease,
    joint,
    solve,
    material,
    bead,
    ink,
    umber,
    jet,
    gold,
    bronze,
    shine,
)

rig = mesh.rig = bpy.data.objects.new(
    "Candlewake Crane", bpy.data.armatures.new("Last Votive")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
bones.new("Root")
F = mesh.F = -Y
R = mesh.R = X
sides = (-1, 1)
rng = random.Random(493747)
rand = rng.uniform
root = Z * 1.423
bones["Root"].head = root
bones["Root"].tail = root + 0.174 * F
legs = {}
for s in sides:
    a = 0.139 * s * X + 0.069 * Y + 1.319 * Z
    b = 0.171 * s * X + 0.147 * Y + 0.755 * Z
    h = 0.189 * s * X + 0.169 * s * Y + 0.073 * Z
    legs[s] = a, b, h
    joint(f"Leg.{s}", a, b, "Root")
    joint(f"Shin.{s}", b, h, f"Leg.{s}")
    joint(f"Foot.{s}", h, h + 0.16 * F, f"Shin.{s}")
    p = root + 0.146 * s * X + 0.217 * F
    joint(f"Wing.{s}", p, p + 0.491 * Y, "Root")
base = 0.444 * F + 1.56 * Z
elbow = 0.653 * F + 2.167 * Z
head = 0.644 * F + 2.683 * Z
tip = head + 0.499 * F - 0.253 * Z
joint("Neck", base, elbow, "Root")
joint("Throat", elbow, head, "Neck")
joint("Head", head, tip, "Throat")
joint("Beak", head + 0.119 * F, tip, "Head")
joint("Taper", tip, tip + 0.147 * F, "Beak")


def rail(t):
    return root + (0.899 * t - 0.317) * Y + (0.486 - 0.287 * t**1.8) * Z


wick = rail(0) + 0.187 * Z
joint("Wax", wick, wick + 0.063 * Z, "Root")
beadpoint = V((0, -2.492, 1.411))
joint("Cinder", beadpoint, beadpoint + 0.123 * Y, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Plumage",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/votive_snuffers/candlewake-crane-v1.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.512
shader.inputs["Specular IOR Level"].default_value = 0.277


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


B = group("Root")
H = group("Head")
W = group("Beak")
crimson = finish("Carmine", (0.211, 0.012, 0.006), 0.124, 0.692)
taper = finish("Taper", (0.031, 0.021, 0.018), 0.441, 0.379)
brass = finish("Gold", (0.363, 0.209, 0.086), 0.763, 0.339)
bone = finish("Beeswax", (0.624, 0.519, 0.381), 0.124, 0.639)
pupil = finish("Pupil", (0.007, 0.004, 0.003), 0.129, 0.151)
white = finish("Glint", (0.889, 0.79, 0.681), 0.059, 0.183)
ashen = finish("Ash", (0.116, 0.084, 0.063), 0.121, 0.689)
down = finish("Down", (0.311, 0.273, 0.236), 0.096, 0.784)
fire = finish("Last spark", (0.983, 0.389, 0.037), 0.18, 0.376, 1.561)
fire.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.983,
    0.389,
    0.037,
    1,
)


def uv(x, y):
    return (x / 480, 1 - y / 720)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


def stitch(fn, w, m, count, r=0.0011):
    for j in range(count):
        tube(
            lambda t: fn((j + 0.16 + 0.67 * t) / count),
            r,
            w((j + 0.5) / count) if callable(w) else w,
            m,
            2,
            4,
        )


def sampled(x, y, a, b):
    return lambda u, v: uv(x + a * v, y + b * u)


def textile(c, dx, dy, dz, w, sample, n=16, m=10):
    oval(c, dx, dy, dz, panel, w, n, m, uv(*sample))


def feather(o, d, x, w, m):
    for s in sides:

        def at(t, v):
            r = sin(pi * (0.943 * t + 0.029)) ** 0.631
            point = o + t * d + r * x * (2 * v - 1) + 0.008 * s * r * Z
            return point, w, uv(168 + 22 * v, 294 + 65 * t)

        grid(7, 3, at, m, s < 0)
    arc([o, o + 0.891 * d], 0.002, w, down)


def trace(t):
    return path(
        [
            base - 0.141 * F - 0.074 * Z,
            base,
            elbow - 0.207 * Z + 0.049 * F,
            elbow,
            head - 0.166 * Z - 0.086 * F,
            head,
        ],
        t,
    )


def neck(t):
    return (
        mix("Root", "Neck", ease(t / 0.266))
        if t < 0.37
        else mix("Neck", "Throat", ease((t - 0.429) / 0.297))
    )


tube(
    trace,
    lambda t: 0.159 - 0.112 * t + 0.019 * cos(tau * t),
    neck,
    panel,
    33,
    19,
    lambda t, v: uv(308 + 13 * v, 231 - 113 * t),
)
for s in sides:
    tube(
        lambda t: trace(t) + (0.133 - 0.077 * t) * s * X + 0.035 * Y,
        0.012,
        neck,
        ashen,
        32,
        6,
    )
    tube(
        lambda t: trace(t) + (0.143 - 0.089 * t) * Y + 0.039 * s * X,
        0.016,
        neck,
        crimson,
        33,
        6,
    )
oval(head, 0.097 * X, 0.156 * Y, 0.116 * Z, panel, H, 23, 15, uv(322, 42))
oval(head + 0.086 * Z + 0.033 * F, 0.061 * X, 0.119 * Y, 0.044 * Z, crimson, H, 19, 11)
for s in sides:
    o = head + 0.081 * s * X + 0.071 * F + 0.009 * Z
    oval(o, 0.013 * X, 0.023 * Y, 0.022 * Z, brass, H, 14, 10)
    oval(o + 0.006 * s * X, 0.011 * X, 0.016 * Y, 0.017 * Z, pupil, H, 15, 11)
    bead(o + 0.017 * s * X + 0.008 * Z, 0.003, H, white)
    arc(
        [
            o + 0.016 * F - 0.012 * Z,
            o + 0.046 * Y - 0.019 * Z,
            o + 0.141 * Y - 0.041 * Z,
        ],
        lambda t: 0.009 * (1 - 0.966 * t),
        H,
        taper,
    )
    for j in range(8):
        p = head + 0.03 * Y + rand(0.037, 0.077) * Z + rand(0.011, 0.053) * s * X
        feather(
            p, rand(0.143, 0.264) * Y - 0.091 * Z, 0.011 * X, H, down if j % 4 else bone
        )
start = head + 0.095 * F - 0.037 * Z
axis = (tip - start).normalized()
tube(lambda t: start.lerp(tip, t), lambda t: 0.061 * (1 - 0.953 * t), W, taper, 17, 11)
for j in range(5):
    p = start.lerp(tip, 0.044 * j)
    r = 0.064 - 0.0024 * j
    ring(p, r * X, r * axis.cross(X), 0.006, W, brass, 18, 6)
arc([tip, tip + 0.023 * F - 0.031 * Z, tip + 0.019 * F - 0.066 * Z], 0.003, W, ashen)

oval(root, 0.241 * X, 0.579 * Y, 0.274 * Z, panel, B, 29, 16, uv(236, 303))
for s in sides:
    p = root + 0.177 * s * X
    g = group(f"Wing.{s}")
    oval(p, 0.117 * X, 0.469 * Y, 0.219 * Z, panel, g, 21, 13, uv(218, 289))
    for layer in range(4):
        for j in range(11):
            t = j / 10
            q = (
                p
                + (0.074 + 0.011 * layer) * s * X
                + (0.536 * t - 0.34) * Y
                + (0.064 * layer - 0.094 + 0.034 * sin(pi * t)) * Z
            )
            d = (0.239 + 0.347 * t - 0.041 * layer) * Y - (
                0.143 + 0.216 * t - 0.032 * layer
            ) * Z
            feather(q, d, 0.023 * X + 0.058 * Z, g, panel if j % 3 else down)
    for j in range(9):
        o = root + rand(0.043, 0.164) * s * X + 0.183 * Y
        feather(
            o,
            rand(0.619, 0.917) * Y - rand(0.431, 0.883) * Z,
            0.053 * X,
            B,
            ashen if j % 4 == 0 else panel,
        )
# Votives sit on a curved beam fitted to rib saddles. Their tenons pass through the leather.
tube(rail, 0.024, B, brass, 27, 8)
for j in range(6):
    t = j / 5
    o = rail(t)
    p = o + 0.031 * Z
    tube(lambda u: p + 0.089 * u * Z, lambda u: 0.047 + 0.014 * u, B, brass, 10, 16)
    for i in [0, 0.051, 0.089]:
        r = 0.049 + 0.121 * i
        ring(p + i * Z, r * X, r * Y, 0.007, B, taper, 16, 6)
    m = group("Wax") if not j else B
    for i in range(3):
        a = tau * i / 3
        h = p + 0.089 * Z + 0.024 * (cos(a) * X + sin(a) * Y)
        q = h + rand(0.029, 0.061) * Z
        arc([h, q], 0.019, m, bone)
        arc([q, q + 0.033 * Z], 0.004, m, taper)
    if not j:
        bead(wick, 0.016, m, taper)
    for s in sides:
        h = root + (0.899 * t - 0.317) * Y + 0.096 * s * X + (0.215 - 0.113 * t) * Z
        arc([o, h.lerp(o, 0.414) + 0.021 * s * X, h], 0.016, B, brass)
        arc([h, h - 0.046 * Z + 0.059 * s * X], 0.027, B, crimson)
    if j not in [0, 2, 4]:
        continue
    center = root + (0.899 * t - 0.317) * Y
    r = 0.311 if j != 4 else 0.268
    z = 0.286 if j != 4 else 0.216
    ring(center, r * X, z * Z, 0.024, B, crimson, 31, 7)
    for s in sides:
        q = center + r * s * X
        ring(q, 0.046 * Y, 0.046 * Z, 0.008, B, brass, 16, 6)
        arc(
            [q, q + 0.063 * Y - 0.174 * Z, q + 0.132 * Y - (0.431 + 0.082 * j) * Z],
            lambda t: 0.024 * (1.046 - t),
            B,
            crimson,
            14,
            6,
        )
for s in sides:
    arc(
        [
            root + 0.187 * Z + 0.433 * F,
            root + 0.247 * s * X + 0.264 * F,
            root + 0.291 * s * X + 0.042 * Y,
            root + 0.296 * s * X + 0.313 * Y,
            root + 0.541 * Y,
        ],
        0.019,
        B,
        crimson,
        23,
        7,
    )
p = root + 0.569 * F
ring(p, 0.096 * X, 0.096 * Z, 0.014, B, brass)
for i in range(8):
    a = tau * i / 8
    arc([p, p + 0.089 * (cos(a) * X + sin(a) * Z)], 0.009, B, brass)
for i in [-1, 0, 1]:
    q = p + 0.057 * i * X
    arc([q, q - 0.173 * Z], 0.007, B, brass)
    tube(
        lambda t: q - (0.169 + 0.07 * t) * Z,
        lambda t: 0.021 * (1 + t * t),
        B,
        brass,
        9,
        11,
    )
for s, (a, b, h) in legs.items():
    u = group(f"Leg.{s}")
    v = group(f"Shin.{s}")
    w = group(f"Foot.{s}")
    arc([a, b], lambda t: 0.043 - 0.026 * t, u, ashen)
    oval(a - 0.106 * Z, 0.081 * X, 0.079 * Y, 0.187 * Z, panel, u, 15, 9, uv(207, 379))
    bead(b, 0.033, v, taper)
    arc([b, h], lambda t: 0.021 - 0.008 * sin(t * pi), v, ashen)
    for i in range(12):
        q = h.lerp(b, 0.031 * i)
        ring(q, 0.021 * X, 0.021 * Y, 0.003, v, taper, 12, 5)
    for j in [-1, 0, 1, 2]:
        q = h + (j * 0.087 * X + 0.194 * F if j != 2 else 0.073 * Y) - 0.057 * Z
        arc(
            [h, h.lerp(q, 0.613) - 0.011 * Z, q],
            lambda t: 0.014 * (1 - 0.316 * t),
            w,
            ashen,
        )
        oval(q, 0.012 * X, 0.019 * Y, 0.0158 * Z, taper, w, 9, 6)
        arc(
            [q, q + 0.029 * F + 0.011 * Z, q + 0.041 * F - 0.011 * Z],
            lambda t: 0.008 * (1.06 - t),
            w,
            taper,
        )

g = group("Cinder")
for j in range(18):
    a = tau * j / 18
    d = cos(a) * X + sin(a) * Z
    n = rand(0.073, 0.163)
    c = beadpoint + n * d
    arc(
        [beadpoint, c + 0.086 * Y, c + rand(0.199, 0.398) * Y],
        lambda t: 0.008 * (1.023 - t),
        g,
        fire,
    )
    bead(c, 0.014, g, bone)
mesh.finish("Last votive")
counts = dict(Idle=126, Move=52, Attack=96, Hit=32, Victory=117, Yield=91)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 96, b / 96, c / 96, d / 96)

    walk = float(name == "Move")
    peer = beat("Idle", 0.051, 0.238, 0.476, 0.894)
    kiss = cue(3, 24, 29, 44)
    cast = cue(26, 43, 47, 73)
    echo = cue(47, 64, 71, 93)
    hit = beat("Hit", 0.013, 0.189, 0.251, 0.541)
    rock = beat("Hit", 0.171, 0.456, 0.614, 0.941)
    choir = beat("Victory", 0.052, 0.347, 0.661, 0.948)
    glory = beat("Victory", 0.182, 0.432, 0.591, 0.836)
    rest = beat("Yield", 0.053, 0.687)
    sink = beat("Yield", 0.241, 0.913)
    shift = V(
        (
            0.021 * sin(p) + 0.049 * walk * cos(p) + 0.118 * kiss - 0.066 * hit,
            0.031 * cos(p) + 0.061 * kiss - 0.153 * cast + 0.089 * hit - 0.039 * rest,
            -0.018
            + 0.012 * cos(p)
            - 0.036 * walk
            - 0.024 * walk * cos(2 * p)
            - 0.096 * kiss
            - 0.121 * cast
            - 0.072 * hit
            - 0.296 * rest,
        )
    )
    key("Root", Q(), shift)
    for s, (a, b, h) in legs.items():
        phase = p + pi * (s > 0)
        target = h + walk * (
            0.263 * cos(phase) * Y + 0.217 * max(0, sin(phase)) ** 2 * Z
        )
        uq, lq, delta = solve(a, b, h, a + shift, target, Y + 0.19 * s * X)
        key(f"Leg.{s}", uq, delta)
        key(f"Shin.{s}", uq.inverted() @ lq)
        key(f"Foot.{s}", lq.inverted())
        key(
            f"Wing.{s}",
            Q(
                Y,
                -s
                * (
                    0.063
                    + 0.064 * cos(p)
                    + 0.156 * kiss
                    + 0.381 * cast
                    + 0.207 * hit
                    + 0.418 * choir
                    + 0.316 * glory
                    + 0.121 * rest
                ),
            ),
        )
    forward = Q(Z, 0.241 * sin(p) + 0.327 * peer - 0.173 * hit + 0.286 * glory) @ Q(
        X,
        0.063 * cos(2 * p) + 0.03 * walk - 0.161 * choir + 0.231 * echo + 0.374 * sink,
    )
    dipped = (tip - head).rotation_difference(V((0.289, 0.338, -0.359)))
    turn = forward.slerp(dipped, kiss).slerp(Q(X, -0.127), cast)
    aim = (
        head
        + V(
            (
                0.024 * sin(p),
                0.061 * cos(p) + 0.078 * walk * cos(2 * p),
                -0.046 + 0.029 * cos(2 * p) - 0.087 * walk - 0.117 * hit - 0.419 * rest,
            )
        )
        + 0.163 * hit * Y
        - 0.123 * choir * F
    )
    aim = aim.lerp(wick - dipped @ (tip - head), kiss).lerp(V((0, -1.059, 2.104)), cast)
    top, bottom, slide = solve(
        base, elbow, head, base, aim, F + 0.18 * X - 0.731 * kiss * X + 0.413 * cast * Z
    )
    key("Neck", top, slide)
    key("Throat", top.inverted() @ bottom)
    key("Head", bottom.inverted() @ turn)
    for n in ["Beak", "Taper", "Wax"]:
        key(n, Q())
    spark = aim + turn @ (tip - head) + shift
    key("Cinder", Q(), spark.lerp(beadpoint, cue(42, 53, 66, 83)) - shift - beadpoint)
    m = rig.pose.bones["Cinder"]
    m.scale = (0.002 + 0.998 * cue(41, 48, 55, 65),) * 3
    m.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
