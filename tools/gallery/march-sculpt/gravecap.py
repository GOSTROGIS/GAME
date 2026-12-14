"""Grave Cap • Pallid Root Communion. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake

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
    "Grave Cap",
    bpy.data.armatures.new("The Waiting Face"),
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
rng = random.Random(7721)
rand = rng.uniform
root = V((0, 0.149, 1.059))
bones["Root"].head = root
bones["Root"].tail = root + 0.177 * Z
crown = V((0, 0.026, 1.864))
joint("Head", root, crown, "Root")
chin = V((0, -0.349, 1.53))
for s in sides:
    c = chin + 0.067 * s * X + 0.102 * F
    joint(f"Lid.{s}", c, c + 0.076 * Z, "Head")
legs = {}
for i in range(3):
    a = -0.476 + i * tau / 3
    d = cos(a) * X + sin(a) * Y
    k = d * (0.571 if i == 0 else 0.446) + 0.566 * Z
    foot = 0.531 * d + 0.132 * Z
    n = f"Stilt.{i}"
    joint(n, root, k, "Root")
    joint(f"Heel.{i}", k, foot, n)
    legs[n] = (k, foot, d)
for i in range(9):
    a = i * tau / 9
    u = chin + 0.153 * (X * cos(a) + Y * sin(a)) + 0.271 * Z
    joint(f"Spore.{i}", u, u + 0.079 * Z, "Head")

mesh.sculpt()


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


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


def weight(w):
    return group(w) if isinstance(w, str) else w


def oval(p, x, y, z, m, w, *args):
    mesh.oval(p, x, y, z, m, weight(w), *args)


def tube(fn, r, w, m, *args):
    mesh.tube(fn, r, weight(w), m, *args)


H = "Head"
T = "Root"
soil = mesh.front = finish("Cemetery loam", (0.173, 0.127, 0.079), 0.065, 0.856)
bark = finish("Root bark", (0.067, 0.044, 0.025), 0.051, 0.751)
milk = finish("Agaric ivory", (0.474, 0.352, 0.196), 0.038, 0.671)
gill = finish("Pale gill", (0.263, 0.183, 0.092))
kohl = finish("Night soil", (0.011, 0.007, 0.003))
dew = finish("Spore pearl", (0.894, 0.769, 0.411), 0.128, 0.29, 1.61)
vein = finish("Fungal vein", (0.339, 0.231, 0.112))


def mask(x, z, i):
    def g(cx, cz, wx, wz):
        return exp(-(((abs(x) - cx) / wx) ** 2) - ((z - cz) / wz) ** 2)

    v = 0.142 * sqrt(max(0, 1 - x * x - z * z))
    v += 0.026 * g(0.387, 0.216 - 0.102 * abs(x), 0.31, 0.119) - 0.021 * g(
        0.381, 0.029, 0.193, 0.102
    )
    v += 0.057 * g(0, -0.053, 0.188, 0.337) + (0.044 + i * 0.0015) * g(
        0, -0.232, 0.192, 0.129
    )
    v += 0.02 * g(0.164, -0.263, 0.078, 0.082) + 0.026 * g(0.519, -0.207, 0.206, 0.162)
    v -= 0.018 * g(0.316, -0.399, 0.084, 0.162)
    v += (
        0.012 * g(0.1, -0.452, 0.168, 0.047)
        + 0.014 * g(0, -0.543, 0.261, 0.05)
        + 0.032 * g(0, -0.719, 0.279, 0.162)
    )
    return v


# Radial cracks and folded lamellae follow the same scalloped rim.
def cap(t, a):
    r = 0.779 * t * (1 + 0.026 * sin(5 * a) + 0.011 * sin(13 * a))
    z = (
        0.504 * max(0, 1 - t**1.426) ** 0.84
        + 0.013 * cos(t * 21 + a * 3)
        + 0.009 * sin(46 * a + 0.4 * sin(t * 12)) * t
    )
    return crown + r * (X * cos(a) + Y * sin(a)) + Z * z


grid(46, 176, lambda t, v: (cap(t, tau * v), group(H), (t, v)), soil, True)
for i in range(93):
    a = i * tau / 93
    u = cap(1, a)

    def blade(t):
        return u.lerp(crown - 0.121 * Z, t) + 0.067 * Z * sin(pi * t)

    tube(
        blade, lambda t: 0.004 + 0.014 * sin(pi * t), H, gill if i % 3 else bark, 14, 5
    )
    start = rand(0.041, 0.88)
    tube(
        lambda t: cap(start + (1 - start) * t, a + 0.014 * sin(11 * t)) + 0.003 * Z,
        lambda t: 0.001 + 0.004 * t,
        H,
        bark if i % 3 else vein,
        16,
        4,
    )
    if i % 4 == 1:
        end = u - Z * rand(0.056, 0.217)
        arc([u, u - 0.042 * Z, end], 0.003, H, gill)
        oval(end, 0.006 * X, 0.006 * Y, 0.012 * Z, vein, H, 6, 4)
for i in range(256):
    a = rand(0, tau)
    t = rand(0.042, 0.981)
    r = rand(0.003, 0.017)
    oval(cap(t, a), X * r, Y * r, Z * r * 0.81, gill if i % 4 else milk, H, 6, 4)
for i in range(9):
    a = i * tau / 9
    u = chin + 0.153 * (X * cos(a) + Y * sin(a)) + 0.271 * Z
    oval(u, 0.016 * X, 0.016 * Y, 0.022 * Z, dew, f"Spore.{i}", 8, 6)


# Fibres follow the bowed stem, then split into a third of the roots.
def trunk(t):
    return root.lerp(crown, t) - 0.134 * X * sin(pi * t) + 0.059 * Y * sin(pi * t)


tube(trunk, lambda t: 0.159 - 0.061 * sin(pi * t) + 0.08 * t**4, H, bark, 30, 22)
for i in range(43):

    def barkline(t):
        a = i * tau / 43 + t * 2 + 0.086 * sin(t * 16 + i)
        return trunk(t) + (0.159 - 0.061 * sin(pi * t) + 0.08 * t**4) * (
            cos(a) * X + sin(a) * Y
        )

    tube(barkline, rand(0.006, 0.014), H, soil if i % 4 else gill, 25, 5)
for i, (n, (k, f, d)) in enumerate(legs.items()):
    h = f"Heel.{i}"
    e = Z.cross(d)

    def limb(t):
        if t < 0.5:
            return root.lerp(k, 2 * t) + 0.081 * Z * sin(2 * pi * t)
        return k.lerp(f, 2 * t - 1) + 0.041 * e * sin(2 * pi * t)

    def thick(t):
        return 0.106 - 0.061 * t + 0.016 * cos(4 * pi * t)

    def weighting(t):
        return mix(n, h, ease((t - 0.42) * 6.25))

    mesh.tube(limb, thick, weighting, bark, 28, 15)
    for j in range(15):

        def strand(t):
            a = 2 * t + tau * j / 15 + 0.132 * cos(j + t * 16)
            return limb(t) + thick(t) * (d * cos(a) + e * sin(a))

        mesh.tube(strand, 0.007, weighting, soil if j % 4 else gill, 23, 5)
    if i == 0:

        def coil(t):
            return limb(0.462 + 0.41 * t) + (0.119 - 0.041 * t) * (
                d * cos(t * 19) + e * sin(t * 19)
            )

        tube(coil, lambda t: 0.032 - 0.014 * t, h, soil, 68, 9)
        tube(lambda t: coil(t) + 0.023 * Z, 0.006, h, gill, 70, 6)
    for j in range(9):
        direction = cos(j * tau / 9) * d + sin(j * tau / 9) * e
        tip = f + rand(0.101, 0.27) * direction - 0.111 * Z

        def rootlet(t):
            return f.lerp(tip, t) - 0.043 * sin(t * pi) * Z + 0.019 * e * sin(7 * t)

        tube(rootlet, lambda t: 0.023 - 0.021 * t, h, soil if j % 3 else bark, 13, 6)
        arc([rootlet(0.33), rootlet(0.51) + 0.043 * e, tip + 0.063 * e], 0.004, h, gill)

# The mourner hangs upside down from the gill bed. Living lids rise toward the chin.
oval(chin, 0.157 * X, 0.101 * Y, 0.246 * Z, milk, H, 30, 20)


def face(x, z, r=0):
    return (
        chin
        + 0.164 * x * (0.954 + 0.161 * z) * X
        - 0.247 * z * Z
        + F * (0.87 * mask(x, z, 0) + r + 0.013)
    )


def maskpoint(t, v):
    z = 2 * t - 1
    x = (2 * v - 1) * sqrt(max(0, 1 - z * z))
    return face(x, z), group(H), (v, t)


grid(83, 76, maskpoint, milk, True)
for s in sides:
    w = f"Lid.{s}"
    o = face(s * 0.382, 0.064, 0.004)
    oval(o, X * 0.029, Y * 0.006, Z * 0.012, kohl, H, 17, 9)
    oval(o + 0.006 * F, 0.008 * X, 0.003 * Y, 0.009 * Z, dew, H, 12, 6)
    oval(o + 0.012 * F, 0.032 * X, 0.009 * Y, 0.014 * Z, milk, w, 22, 11)
    tube(
        lambda t: o
        + X * 0.035 * (2 * t - 1)
        + F * (0.013 + 0.008 * sin(pi * t))
        + 0.006 * sin(pi * t) * Z,
        0.0031,
        w,
        bark,
        21,
    )
    tube(
        lambda t: face(
            s * (0.127 + 0.539 * t), 0.192 + 0.067 * sin(pi * t) - 0.073 * t, 0.003
        ),
        lambda t: 0.006 - 0.004 * t,
        H,
        gill,
        23,
    )
    oval(face(0.133 * s, -0.276, 0.004), 0.009 * X, 0.004 * Y, 0.004 * Z, bark, H)
    for j in range(7):
        u = face(s * (0.22 + 0.087 * j), -0.643 + 0.076 * j, 0.001)
        arc(
            [
                u,
                u + 0.073 * Z + 0.009 * s * X - 0.033 * F,
                crown + 0.109 * s * X + 0.211 * F,
                crown + s * (0.237 + 0.053 * j) * X + 0.212 * F,
            ],
            0.005,
            H,
            gill,
        )
for j in sides:
    tube(
        lambda t: face(0.577 * (t - 0.5), -0.494 + j * 0.037 * sin(pi * t), 0.002),
        lambda t: 0.002 + 0.006 * sin(t * pi),
        H,
        gill,
        19,
    )
tube(lambda t: face(0.527 * (t - 0.5), -0.492, 0.009), 0.002, H, kohl, 24)
# Root crown collars and fine hyphae over the temples.
oval(root, 0.174 * X, 0.169 * Y, 0.156 * Z, bark, T, 24, 17)
for i in range(18):
    a = tau * i / 18
    d = X * cos(a) + Y * sin(a)
    arc(
        [
            root - 0.102 * Z + 0.109 * d,
            root + 0.174 * d,
            root + 0.067 * Z + 0.151 * d - 0.035 * X,
            root + 0.146 * Z + 0.114 * d - 0.079 * X,
        ],
        0.011,
        T,
        soil,
        12,
    )
for s in sides:
    for j in range(4):

        def fibre(t):
            return face(
                s * (0.217 + 0.093 * j + 0.079 * sin(6 * t + j)),
                0.743 - 0.069 * j - 0.291 * t,
                0.002,
            )

        tube(fibre, lambda t: 0.0032 - 0.0021 * t, H, gill, 16, 5)
    arc(
        [
            face(s * 0.041, 0.284),
            face(s * 0.084, 0.349, 0.002),
            face(s * 0.109, 0.471, 0.002),
        ],
        0.0017,
        H,
        gill,
    )
    tube(
        lambda t: face(
            s * (0.17 + 0.438 * t), -0.057 + 0.041 * t - 0.021 * sin(pi * t), 0.003
        ),
        0.0027,
        H,
        gill,
        14,
    )

mesh.finish("Patient Shade")
counts = dict(Idle=114, Move=46, Attack=100, Hit=30, Victory=116, Yield=84)


def pose(name, t, p, key, beat):
    openeye = beat("Attack", 0.07, 0.28, 0.56, 0.79)
    hop = beat("Attack", 0.215, 0.372, 0.384, 0.52)
    strike = beat("Attack", 0.27, 0.52, 0.521, 0.832)
    hit = beat("Hit", 0, 0.217, 0.26, 0.79)
    hail = beat("Victory", 0.094, 0.49, 0.661, 0.962)
    fall = beat("Yield", 0.11, 0.923)
    pace = float(name == "Move")
    key(
        "Root",
        Q(Z, 0.046 * cos(p) + 0.174 * strike + 0.093 * pace * sin(p)),
        F * (0.318 * strike - 0.156 * hit)
        + Z * (0.021 + 0.21 * hop + 0.173 * pace * sin(p) ** 2 + 0.074 * hail),
    )
    key(
        "Head",
        Q(
            X,
            0.027 * sin(p)
            - 0.196 * openeye
            + 0.391 * strike
            - 0.171 * hit
            + 0.561 * fall,
        )
        @ Q(Y, 0.053 * sin(p) + 0.132 * hit + 0.324 * fall),
        Z * (0.028 * cos(p) - 0.176 * fall),
    )
    for i, (n, (k, f, d)) in enumerate(legs.items()):
        axis = Z.cross(d)
        a = (
            0.019 * sin(p + i)
            + 0.163 * hop
            + 0.21 * fall
            + 0.029 * hit
            + 0.114 * pace * sin(p + i) ** 2
            + 0.076 * hail
        )
        key(n, Q(axis, -a))
        key(f"Heel.{i}", Q(axis, a * 0.84 + 0.023 * cos(p + i)))
    for s in sides:
        key(
            f"Lid.{s}",
            Q(X, -0.021 * sin(p + s) + 0.32 * openeye + 0.141 * hail),
            Z * (0.0017 * sin(p + s) + 0.017 * openeye + 0.014 * hail),
        )
    for i in range(9):
        n = f"Spore.{i}"
        a = i * tau / 9
        burst = beat("Attack", 0.264 + 0.011 * i, 0.52, 0.521, 0.681 + 0.019 * i)
        key(
            n,
            Q(X, 0.241 * sin(p + i)),
            F * (1.53 * burst)
            + X * (0.559 * burst * cos(a))
            + Z
            * (
                0.47 * burst * sin(a)
                - 0.325 * burst
                + 0.061 * sin(p + i)
                - 0.446 * hail
            ),
        )
        b = rig.pose.bones[n]
        b.scale = V((1, 1, 1)) * (0.051 + 1.86 * burst + 0.733 * hail)
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
