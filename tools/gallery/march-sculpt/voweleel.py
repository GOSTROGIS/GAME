"""Vowel Eel • Namewater Eels. Blender 4.3 -- model.glb."""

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
    "Vowel Eel",
    bpy.data.armatures.new("Voiced tide"),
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


def pt(x, d, z):
    return x * X + d * F + z * Z


root = pt(0, 0, 1.247)
bones["Root"].head = root
bones["Root"].tail = root + 0.19 * Z


# A ribbon crossing the current in three turns.
def back(t):
    return pt(
        0.536 * sin(t * 3 * pi - 0.873) + 0.391 * (1 - t),
        1.031 - 1.951 * t + 0.117 * sin(3 * pi * t),
        1.988 - 1.49 * t - 0.174 * sin(4 * pi * t),
    )


head = back(0)
joint("Head", head, head + 0.137 * Z, "Root")
joint("Jaw", head - 0.047 * Z, head + 0.208 * F - 0.134 * Z, "Head")
for s in sides:
    c = head + pt(s * 0.074, 0.211, 0.017)
    joint(f"Barbel.{s}", c, c + 0.107 * s * X, "Head")
for i in range(15):
    c = back(i / 14)
    joint(f"Ray.{i}", c, c + 0.113 * Z, "Root")
letters = {}
for i in range(19):
    t = i / 18
    o = pt(
        0.873 * cos(t * 2.31 * pi + 1.31),
        0.967 * sin(t * 2.31 * pi + 1.31) + 0.338,
        1.928 - 1.463 * t + 0.246 * sin(t * tau),
    )
    n = f"Pearl.{i}"
    letters[n] = o
    joint(n, o, o + 0.081 * Z, "Root")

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
hide = mesh.front = finish("Namesake blue", (0.038, 0.069, 0.147), 0.32, 0.419)
tint = finish("Oilskin", (0.013, 0.022, 0.047), 0.473, 0.284)
edge = finish("Silver fin", (0.293, 0.357, 0.411), 0.589, 0.426)
white = finish("Writ pearl", (0.629, 0.647, 0.561), 0.39, 0.224)
lip = finish("Eel blood", (0.128, 0.048, 0.042))
gill = finish("Throat milk", (0.248, 0.194, 0.166), 0.203, 0.53)
gleam = finish("Lost word", (0.371, 0.693, 0.985), 0.317, 0.22, 1.14)
black = finish("Flood pupil", (0.004, 0.006, 0.011), 0.295, 0.229)


def weights(t):
    i = min(13, int(14 * t))
    return mix(f"Ray.{i}", f"Ray.{i+1}", 14 * t - i)


def rad(t):
    return (0.108 + 0.027 * sin(t * 11)) * (1 - 0.971 * t**1.42)


def basis(t):
    axis = (back(t + 0.0001) - back(t - 0.0001)).normalized()
    across = axis.cross(Z).normalized()
    up = across.cross(axis)
    return across, up


def scale(t, a):
    side, up = basis(t)
    return back(t) + rad(t) * (
        cos(a) * side + (1.17 + 0.056 * cos(3 * a)) * sin(a) * up
    )


grid(139, 34, lambda t, v: (scale(t, v * tau), weights(t), (v, t)), hide)
for s in sides:
    for i in range(5):
        mesh.tube(
            lambda t: scale(t, 0.19 * i + 0.061 * sin(39 * t) + (pi if s > 0 else 0)),
            lambda t: 0.0047 * (1 - t),
            weights,
            edge if i == 0 else tint,
            136,
            4,
        )

    def fin(t, v):
        a = s * pi / 2
        side, up = basis(t)
        wave = sin(17 * pi * t)
        r = sin(t * pi) ** 0.43 * (0.149 + 0.024 * wave + 0.014 * cos(78 * pi * t))
        return scale(t, a) + s * r * v * up + 0.046 * v * sin(t * 29) * side

    grid(182, 6, lambda t, v: (fin(t, v), weights(t), (t, v)), tint, s < 0)
    mesh.tube(lambda t: fin(t, 1), 0.004, weights, edge, 183, 5)
    for i in range(84):
        t = (i + 0.5) / 84
        mesh.tube(
            lambda v: fin(t + 0.004 * v, v),
            0.0024,
            weights(t),
            edge if i % 4 == 0 else hide,
            6,
            4,
        )
for i in range(364):
    t = rand(0.041, 0.942)
    a = rand(-0.843, 0.986) + (i % 2) * pi
    r = rand(0.003, 0.012) * (1 - t * 0.62)
    oval(
        scale(t, a),
        r * X,
        r * Y,
        r * 0.76 * Z,
        edge if i % 6 == 0 else tint,
        weights(t),
        6,
        4,
    )

# The chin sac is held by a crescent fan of luminous gill seams.
oval(head, 0.14 * X, 0.211 * Y, 0.121 * Z, hide, H, 24, 17)
oval(head + pt(0, 0.087, -0.126), 0.103 * X, 0.194 * Y, 0.078 * Z, gill, "Jaw", 25, 18)
for s in sides:
    for j in range(7):
        a = j * 0.167
        arc(
            [
                head + pt(s * 0.097, -0.044, 0.027),
                head + pt(s * (0.122 - 0.034 * a), 0.05, -0.073 - 0.122 * a),
                head + pt(s * 0.057, 0.219, -0.119),
            ],
            0.003,
            "Jaw",
            edge if j else white,
            19,
        )
    o = head + pt(s * 0.117, 0.087, 0.048)
    oval(o, 0.027 * X, 0.041 * Y, 0.026 * Z, tint, H)
    oval(o + pt(s * 0.021, 0.022, -0.005), 0.016 * X, 0.022 * Y, 0.013 * Z, white, H)
    oval(o + pt(s * 0.032, 0.031, -0.005), 0.005 * X, 0.008 * Y, 0.011 * Z, black, H)
    for i in range(7):
        u = head + pt(s * 0.076, 0.251, 0.028) + Z * i * 0.005
        v = pt(s * rand(0.236, 0.576), rand(-0.358, 0.198), rand(0.036, 0.289))
        tube(
            lambda t: u + v * t + 0.089 * sin(t * pi) * Z + 0.082 * sin(5 * t) * F,
            lambda t: 0.005 * (1 - 0.971 * t),
            f"Barbel.{s}",
            white if i % 3 == 0 else tint,
            23,
            4,
        )
    for i in range(4):
        p0 = head + pt(s * 0.049, 0.257, -0.124)
        v = pt(s * rand(0.01, 0.137), rand(-0.646, -0.244), rand(-0.22, -0.074))
        tube(
            lambda t: p0 + v * t - 0.102 * Z * sin(t * pi),
            lambda t: 0.004 * (1 - 0.962 * t),
            "Jaw",
            edge,
            19,
            5,
        )
for s in sides:
    n = H if s > 0 else "Jaw"
    o = head + pt(0, 0.193, 0.052 * s - 0.024)
    oval(o, 0.079 * X, 0.199 * Y, 0.039 * Z, hide if s > 0 else gill, n, 23, 14)
    ring(o - s * 0.029 * Z, 0.067 * X, 0.19 * Y, 0.006, n, lip, 35)
    oval(o - s * 0.027 * Z, 0.066 * X, 0.181 * Y, 0.009 * Z, lip, n)
    for i in range(11):
        a = i * pi / 10
        u = o - s * 0.03 * Z + 0.057 * cos(a) * X + 0.18 * sin(a) * F
        tube(lambda t: u - s * 0.033 * t * Z, lambda t: 0.004 * (1 - t), n, white, 4, 6)
for i, (n, o) in enumerate(letters.items()):
    r = 0.027 + 0.063 * ((i + 1) % 4) / 3
    for j in range(2):
        d = cos(j * pi / 2) * X + sin(j * pi / 2) * Y
        ring(o, d * r, Z * r, 0.003, n, edge, 20, 4)
    oval(
        o + pt(-0.346 * r, 0.711 * r, 0.528 * r),
        0.151 * r * X,
        0.107 * r * Y,
        0.142 * r * Z,
        gleam,
        n,
        10,
        7,
    )
    tube(
        lambda t: o
        + 0.936 * r * (X * cos(t * 2 + 0.116) + Z * sin(t * 2 + 0.116))
        + 0.19 * r * F,
        0.004,
        n,
        white,
    )
for s in sides:
    e = head + pt(s * 0.117, 0.087, 0.048)
    arc(
        [
            e + pt(0.011 * s, 0.057, -0.009),
            e + pt(0.032 * s, 0.022, 0.011),
            e + pt(0.023 * s, -0.014, 0.021),
            e + pt(0.009 * s, -0.131, 0.036),
        ],
        lambda t: 0.011 * (1 - t * t),
        H,
        hide,
        23,
    )
    oval(
        e + pt(0.035 * s, 0.035, 0.001), X * 0.003, Y * 0.004, Z * 0.004, gleam, H, 8, 6
    )
    for i in range(5):
        k = i / 5
        arc(
            [
                head + pt(0.059 * s, 0.238 + 0.017 * i, 0.059),
                head + pt(0.071 * s, 0.162, 0.064 - 0.011 * i),
                e + pt(0.002 * s, 0.061, 0.016 - 0.014 * i),
            ],
            0.003,
            H,
            edge if i == 2 else tint,
            17,
        )
    for j in range(3):
        p0 = head + pt(0.134 * s, 0.021 - 0.041 * j, 0.057)
        arc(
            [p0, p0 - 0.071 * Z - 0.061 * F, p0 - 0.139 * Z - 0.042 * F], 0.006, H, tint
        )

mesh.finish("The five vowels")
counts = dict(Idle=114, Move=46, Attack=100, Hit=30, Victory=116, Yield=84)


def pose(name, t, p, key, beat):
    gulp = beat("Attack", 0.018, 0.269, 0.317, 0.521)
    dart = beat("Attack", 0.257, 0.49, 0.491, 0.864)
    hit = beat("Hit", 0, 0.246, 0.342, 0.812)
    song = beat("Victory", 0.062, 0.462, 0.77, 0.949)
    fall = beat("Yield", 0.054, 0.927)
    swim = float(name == "Move")
    key(
        "Root",
        Q(Z, 0.114 * sin(p) + 0.176 * gulp - 0.266 * hit),
        Z * (0.057 * cos(p) + 0.062 * song - 0.177 * fall)
        + F * (0.346 * dart - 0.116 * hit),
    )
    for i in range(15):
        u = i / 14
        q = 2 * p - 8 * u
        recede = 0.192 * fall * (1 - u)
        key(
            f"Ray.{i}",
            Q(Z, 0.177 * cos(q) + 0.18 * swim * sin(q))
            @ Q(X, 0.133 * sin(q) + 0.186 * dart),
            X * ((0.146 + 0.111 * swim) * sin(q) * u)
            + Z * (0.103 * sin(q) * u - recede)
            + F * (0.109 * gulp * sin(pi * u)),
        )
    key(
        "Head",
        Q(Z, 0.189 * sin(p) - 0.166 * gulp)
        @ Q(X, -0.373 * gulp + 0.151 * dart + 0.282 * fall),
        -Z * 0.192 * fall,
    )
    key(
        "Jaw",
        Q(X, 0.152 + 0.096 * sin(p * 3) + 0.543 * gulp + 0.379 * song - 0.125 * dart),
    )
    for s in sides:
        key(
            f"Barbel.{s}",
            Q(Z, s * (0.185 * cos(3 * p) + 0.438 * gulp + 0.167 * song + 0.238 * hit)),
        )
    for i, (n, o) in enumerate(letters.items()):
        a = i / 18
        shot = beat("Attack", 0.243 + 0.181 * a, 0.49, 0.491, 0.881 - 0.121 * a)
        dark = beat(
            "Attack", 0.014 + 0.014 * i, 0.083 + 0.014 * i, 0.329 + 0.005 * i, 0.467
        )
        key(
            n,
            Q(Y, 0.221 * sin(p + i)),
            (
                pt(
                    0.734 * cos(i * tau / 19),
                    1.961 + 0.16 * sin(2 * i),
                    1.26 + 0.684 * sin(i * tau / 19),
                )
                - o
            )
            * shot
            + 0.053 * Z * cos(p * 2 + i)
            + 0.071 * X * sin(p + 2 * i)
            - 0.112 * fall * Z,
        )
        b = rig.pose.bones[n]
        b.scale = V((1, 1, 1)) * (
            0.939
            - 0.796 * dark
            + 0.473 * shot
            + 0.081 * cos(p + i) * (1 - shot)
            + 0.256 * song
        )
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
