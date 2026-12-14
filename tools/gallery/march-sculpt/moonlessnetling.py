"""Moonless Netling • Shadow Net. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
import numpy as np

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
    "Moonless Netling", bpy.data.armatures.new("Veil Coast Frontier")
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
rng = random.Random(38079)
rand = rng.uniform
root = V((0, 0.114, 0.567))
chest = V((0, 0.047, 0.783))
head = V((0, -0.262, 1.177))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.136 * F, "Chest")
joint("Jaw", head - 0.068 * Z, head - 0.168 * Z + 0.263 * F, "Head")
joint("Tail", root + 0.116 * Y, root + 0.354 * Y - 0.337 * Z, "Root")
lamp = V((0, -0.248, 0.846))
joint("Lantern", lamp, lamp + 0.093 * F, "Chest")
legs = {}
arms = {}
ends = {}
for s in sides:
    hip = V((0.107 * s, 0.104, 0.559))
    knee = V((0.219 * s, -0.208, 0.412))
    ankle = V((0.209 * s, 0.057 + 0.079 * s, 0.093))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle + 0.184 * F, f"Shin.{s}")
    shoulder = V((s * 0.197, -0.061, 1.024))
    elbow = V((s * 0.49, -0.121, 0.818))
    wrist = V((s * 0.642, -0.399, 0.579))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist + 0.142 * F, "Root")
    joint(f"Gill.{s}", head + s * 0.137 * X, head + s * 0.281 * X + 0.202 * Y, "Head")
    joint(f"Kelp.{s}", shoulder, shoulder - 0.441 * Z, "Chest")
    ends[s] = wrist + V((-0.027 * s, -0.105, -0.077))


def knots(l, r, p=0, cast=0, raise_net=0):
    # Resolve each transverse line from the two independently solved
    # wrists, then let the remaining rows rise and unroll in sequence.
    out = []
    for j in range(4):
        v = j / 3
        for i in range(7):
            u = i / 6
            b = l.lerp(r, u)
            q = sin(pi * u)
            b.z = (b.z - 0.198 * q - 0.028 * q * sin(2 * p + 4 * u)) * (1 - v) + v * (
                0.079
                + 0.047 * q
                + 0.024 * cos(tau * u + p)
                + 0.197 * raise_net
                + 0.21 * cast
            )
            b.y -= (
                v * (0.691 + 0.118 * sin(p + 3 * v) + 1.348 * cast - 0.254 * raise_net)
                + q * 0.063
            )
            b.x += (u - 0.5) * v * (0.137 + 0.367 * cast) + 0.063 * v * sin(
                p + j * 0.329
            )
            out.append(b)
    return out


rest = knots(ends[-1], ends[1])
for j, b in enumerate(rest):
    joint(f"Net.{j}", b, b + 0.052 * Z, "Root")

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


H = group("Head")
C = group("Chest")
W = group("Root")
skin = mesh.front = panel = finish("Tide skin", (0.016, 0.049, 0.078), 0.229, 0.252)
dark = finish("Under fin", (0.009, 0.018, 0.026), 0.189, 0.422)
rim = finish("Shell", (0.411, 0.369, 0.291), 0.591, 0.35)
blue = finish("Reef scales", (0.028, 0.069, 0.093), 0.294, 0.246)
rust = finish("Coral", (0.21, 0.046, 0.026), 0.398, 0.351)
kelp = finish("Kelp", (0.036, 0.047, 0.027), 0.089, 0.645)
shadow = finish("Shadow knot", (0.008, 0.011, 0.012))
light = finish("Blue chest light", (0.038, 0.428, 0.556), glow=1.26)
glass = finish("Fish glass", (0.019, 0.033, 0.044), 0.523, 0.118)
pupil = finish("Pupil", (0.002, 0.006, 0.009), 0.201, 0.089)
rope = finish("Flax", (0.226, 0.152, 0.069), 0.076, 0.79)


def coral(p, q, w, r):
    d = q - p
    u = d.orthogonal().normalized()
    arc(
        [p, p + d * 0.325 + u * 0.012, p + d * 0.603 - u * 0.009, q],
        lambda t: r * (1 - 0.813 * t),
        w,
        rust,
        14,
        6,
    )
    for j in [-1, 1]:
        k = 0.486 + 0.142 * j
        arc(
            [p + d * k, p + d * k + 0.019 * u * j, p + d * (k + 0.169) + 0.021 * u * j],
            lambda t: r * 0.492 * (1 - 0.818 * t),
            w,
            rust,
            8,
            5,
        )


def vane(points, w):
    for i, (a, b) in enumerate(points):
        tube(lambda t: a.lerp(b, t), lambda t: 0.013 * (1 - 0.779 * t), w, blue, 12, 6)
        coral(a.lerp(b, 0.693), b + 0.409 * (b - a), w, 0.0084)
        if not i:
            continue
        c, d = points[i - 1]

        def at(t, v):
            return c.lerp(a, v).lerp(
                d.lerp(b, v), t * (1 - 0.297 * sin(pi * v))
            ) + 0.008 * F * sin(11 * t + 6 * v)

        grid(16, 13, lambda t, v: (at(t, v), w, (t, v)), dark)
        tube(lambda v: at(1, v), 0.003, w, blue, 15)
        for j in range(5):
            arc(
                [
                    at(0.137, j / 5),
                    at(0.383, j / 5 + 0.109),
                    at(0.766, j / 5),
                    at(0.897, j / 5 + 0.079),
                ],
                0.0012,
                w,
                rim,
                8,
                4,
            )


def jewel(c, r, w):
    oval(c, r * X, 0.727 * r * Y, r * Z, light, w, 23, 15)
    ring(c, r * X, r * Z, 0.009, w, dark, 31)
    for s in sides:
        for u in [-0.61, 0, 0.61]:

            def strand(t):
                a = pi * t
                d = sin(a) * cos(u)
                return c + r * (
                    sin(a) * sin(u) * (X + s * Z) * 0.706
                    + 0.751 * d * F
                    + cos(a) * (Z - s * X) * 0.706
                )

            tube(strand, 0.0028, w, rope, 21, 5)
    bead(c + 0.738 * r * F, r * 0.079, w, rim)


def shell(c, r, w):
    oval(c, r * X, 0.518 * r * Y, r * Z, rim, w, 14, 9)
    for j in range(7):
        a = tau * j / 7
        d = cos(a) * X + sin(a) * Z
        oval(
            c + r * (0.503 * d + 0.313 * F),
            0.386 * r * d,
            0.222 * r * F,
            0.211 * r * Y.cross(d),
            rim,
            w,
            9,
            7,
        )
    bead(c + 0.528 * r * F, 0.173 * r, w, dark)


# The eye wells, brow and taper of the muzzle share one continuous surface.
def face(t, v):
    a = tau * v
    x, y, z, d = profile(
        [
            (0.071, -0.292, -0.166, 0.012),
            (0.154, -0.189, -0.081, 0.068),
            (0.196, -0.089, 0.018, 0.117),
            (0.194, 0.019, 0.059, 0.133),
            (0.134, 0.149, 0.071, 0.078),
            (0.018, 0.218, 0.054, 0.009),
        ],
        t,
    )
    return head + V((x * sin(a), y, z + d * cos(a)))


grid(44, 63, lambda t, v: (face(t, v), H, (t, v)), skin)
for i in range(93):
    b = face(rand(0.176, 0.764), rand(-0.213, 0.213))
    bead(b, rand(0.002, 0.009), H, rust if i % 11 == 0 else blue)
w = group("Jaw")
oval(head + V((0, -0.081, -0.124)), 0.142 * X, 0.191 * Y, 0.063 * Z, skin, w, 28, 17)
for s in sides:
    a = head + V((0, -0.278, -0.142))
    line = [
        a,
        a + 0.096 * s * X + 0.044 * Y,
        head + V((0.143 * s, -0.118, -0.116)),
        head + V((s * 0.137, 0.011, -0.061)),
    ]
    arc(line, 0.013, H, pupil, 25)
    arc([p - 0.019 * Z for p in line], 0.011, w, blue, 25)
    for j in range(8):
        b = path(line, 0.079 + j * 0.081)
        arc([b, b - 0.016 * Z], lambda t: 0.004 * (1 - t), H, rim, 5, 4)
    b = head + V((s * 0.133, -0.167, -0.038))
    d = V((s * 0.456, -0.801, 0.131)).normalized()
    u = Z.cross(d).normalized()
    v = d.cross(u)
    oval(b, 0.093 * u, 0.044 * d, 0.107 * v, dark, H, 27, 18)
    ring(b + 0.027 * d, 0.083 * u, 0.092 * v, 0.011, H, blue, 35)
    oval(b + 0.031 * d, 0.07 * u, 0.044 * d, 0.081 * v, glass, H, 31, 19)
    oval(
        b + 0.079 * d - 0.011 * s * u, 0.052 * u, 0.014 * d, 0.059 * v, pupil, H, 21, 13
    )
    bead(b + 0.073 * d + 0.039 * v - 0.027 * u, 0.009, H, rim)
    bead(b + 0.076 * d + 0.03 * v - 0.012 * u, 0.004, H, light)
    brow = [
        b - 0.084 * u * s + 0.028 * v + 0.028 * d,
        b - 0.031 * s * u + 0.082 * v + 0.047 * d,
        b + 0.051 * s * u + 0.109 * v + 0.012 * d,
        b + 0.078 * s * u + 0.12 * v - 0.039 * d,
    ]
    arc(brow, lambda t: 0.014 * (1.117 - 0.861 * t), H, dark, 22, 7)
    for j in range(7):
        bead(path(brow, j / 7) + 0.013 * d, 0.004, H, rim)
    p = head + V((s * 0.05, -0.236, -0.071))
    oval(p, 0.017 * X, 0.021 * Y, 0.028 * Z, dark, H)
    bead(p + 0.019 * F, 0.01, H, pupil)
    w2 = group(f"Gill.{s}")
    vane(
        [
            (
                head + V((s * 0.117, 0.049 * j, 0.082 - 0.026 * j)),
                head + V((s * (0.24 + 0.022 * j), 0.063 * j, 0.236 - 0.059 * j)),
            )
            for j in range(6)
        ],
        w2,
    )
    shell(head + V((s * 0.193, 0.016, 0.11)), 0.052, w2)
    coral(head + 0.169 * s * X, head + 0.282 * s * X + 0.21 * Y - 0.012 * Z, w2, 0.012)
for j in [-1, 0, 1]:
    pts = []
    for i in range(5):
        b = face(0.216 + 0.144 * i, 0.087 * j)
        pts.append(
            (
                b,
                b
                + V(
                    (
                        0.116 * j,
                        0.049 * i,
                        0.159 + 0.136 * sin(i * 0.791) - 0.062 * abs(j),
                    )
                ),
            )
        )
    vane(pts, H)


def mantle(t, v):
    a = tau * v
    x, d, y, z = profile(
        [
            (0.068, 0.073, 0.136, 0.449),
            (0.164, 0.153, 0.106, 0.521),
            (0.151, 0.142, 0.108, 0.671),
            (0.196, 0.158, 0.029, 0.831),
            (0.233, 0.218, -0.06, 0.959),
            (0.216, 0.205, -0.081, 1.041),
            (0.157, 0.169, -0.153, 1.134),
            (0.089, 0.129, -0.209, 1.207),
        ],
        t,
    )
    return V((x * sin(a), y - d * cos(a), z))


def weight(t):
    return mix("Root", "Chest", ease((t - 0.14) * 2.81))


grid(43, 57, lambda t, v: (mantle(t, v), weight(t), (t, v)), skin)
# Crisscrossed ribs and an exposed wick under the sternum.
for j in range(9):
    t = 0.301 + j * 0.052
    tube(lambda v: mantle(t + 0.023 * cos(7 * v), v), 0.0087, weight(t), blue, 43)
c = lamp
oval(c + 0.051 * Y, 0.109 * X, 0.121 * Y, 0.113 * Z, dark, C)
jewel(c + 0.059 * F, 0.093, group("Lantern"))
for s in sides:
    a = arms[s][0]
    jewel(a + 0.096 * F, 0.057, C)
    jewel(legs[s][0] + 0.081 * s * X + 0.042 * F, 0.066, W)
    shell(a + 0.059 * Z + 0.019 * F, 0.052, C)
    for i in range(5):
        points = []
        for j in range(5):
            p = a + V((0.036 * s * j, 0.013 * i - 0.043, 0.029 - 0.041 * i))
            points.append(
                (
                    p,
                    p
                    + V((s * 0.042, 0.296 + 0.089 * sin(0.787 * j), 0.019 - 0.044 * i)),
                )
            )
        vane(points, C)
    w = group(f"Kelp.{s}")
    for i in range(17):
        p = mantle(0.588 + 0.168 * sin(0.39 * i), s * (0.128 + 0.026 * i))
        q = p + V((0.089 * s, 0.081 + 0.089 * rand(-1, 1), -0.231 - 0.31 * rand(0, 1)))

        def leaf(t):
            return p.lerp(q, t) + 0.031 * sin(6 * t + i) * X + 0.016 * cos(7 * t) * Y

        grid(
            17,
            3,
            lambda t, v: (
                leaf(t)
                + 0.014 * (v - 0.5) * (1 - t) * (X * cos(9 * t) + Y * sin(9 * t)),
                w,
                (t, v),
            ),
            kelp,
        )
        tube(leaf, lambda t: 0.005 * (1.023 - t), w, dark, 16, 4)
    for j in range(4):
        tube(
            lambda t: mantle(0.219 + 0.026 * j + 0.028 * sin(9 * t), t),
            0.0068,
            W,
            rope,
            33,
        )
    p = mantle(0.246, 0.116 * s)
    for j in range(3):
        ring(p + 0.008 * F * j, 0.029 * X, 0.032 * Z, 0.004, W, rope)
w = group("Tail")
q = root + 0.149 * Y
arc(
    [
        root + 0.013 * Y,
        q,
        q + 0.102 * Y - 0.092 * Z,
        q + 0.147 * Y - 0.147 * Z + 0.094 * X,
    ],
    lambda t: 0.087 * (1.037 - t),
    w,
    blue,
    19,
    9,
)
for j in range(5):
    coral(q + 0.024 * j * Y - 0.02 * j * Z, q + 0.109 * Y + 0.014 * j * Z, w, 0.007)


def limb(start, knee, end, upper, lower, radii, patch):
    def point(u, v):
        c = path([start, knee, end], u)
        d = (
            path([start, knee, end], min(1, u + 0.001))
            - path([start, knee, end], max(0, u - 0.001))
        ).normalized()
        a = X.cross(d).normalized()
        h = a * cos(tau * v) + d.cross(a) * sin(tau * v)
        r = mesh.smooth(radii, (len(radii) - 1) * u)
        return c + h * (
            r
            + 0.0012 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.001 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), panel)
    return point, weights


def palm(fingers, w):
    # Suspended membranes share their entire border with each digit.
    for i, line in enumerate(fingers):

        def point(t):
            return path(line, t)

        tube(point, lambda t: 0.019 * (1.103 - 0.711 * t), w, skin, 21, 7)
        q = line[-1]
        arc([q, q + 0.021 * F - 0.008 * Z], lambda t: 0.011 * (1 - t), w, dark)
        if not i:
            continue

        def web(t, v):
            u = t * (0.901 - 0.114 * sin(v * pi))
            return path(fingers[i - 1], u).lerp(point(u), v) - 0.007 * Z * sin(v * pi)

        grid(16, 7, lambda t, v: (web(t, v), w, (t, v)), blue)
        tube(lambda v: web(1, v), 0.003, w, rim, 8, 4)


for s in sides:
    a, k, h = legs[s]
    leg, lw = limb(
        a,
        k,
        h,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.091, 0.089, 0.086, 0.079, 0.062, 0.071, 0.059, 0.042, 0.039],
        lambda t, v: (v, t),
    )
    for i in range(4):
        tube(lambda t: leg(t, 0.249 * i + 0.013 * sin(9 * t)), 0.003, lw, blue, 21)
    for j in range(3):
        b = leg(0.409 + 0.056 * j, 0.24 * s)
        coral(b, b + 0.05 * s * X + 0.066 * Z, lw(0.409 + 0.056 * j), 0.009)
    oval(k, 0.071 * X, 0.078 * Y, 0.068 * Z, skin, group(f"Shin.{s}"))
    shoe = group(f"Foot.{s}")
    oval(
        h + 0.064 * F - 0.043 * Z, 0.071 * X, 0.134 * Y, 0.0498 * Z, skin, shoe, 25, 14
    )
    fingers = []
    for j in range(-2, 3):
        fingers.append(
            [
                h + 0.039 * F - 0.03 * Z,
                h + 0.102 * F + 0.031 * j * X - 0.037 * Z,
                h + 0.191 * F + 0.057 * j * X - 0.054 * Z,
                h + (0.313 - 0.033 * abs(j)) * F + 0.077 * j * X - 0.067 * Z,
            ]
        )
    palm(fingers, shoe)
    a, k, h = arms[s]
    sleeve, sw = limb(
        a,
        k,
        h,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.074, 0.071, 0.058, 0.05, 0.044, 0.052, 0.047, 0.039, 0.034],
        lambda t, v: (v, t),
    )
    for j in range(4):
        tube(lambda t: sleeve(t, 0.229 * j), 0.004, sw, blue, 27)
        b = sleeve(0.51 + 0.109 * j, 0.263 * s)
        coral(b, b + 0.061 * s * X + 0.088 * Z, sw(0.51 + 0.109 * j), 0.009)
    w = group(f"Hand.{s}")
    oval(h + 0.04 * F - 0.024 * Z, 0.057 * X, 0.078 * F, 0.044 * Z, skin, w)
    p = ends[s]
    fingers = []
    for j in range(4):
        fingers.append(
            [
                h + 0.036 * F,
                h + 0.063 * F + 0.021 * j * s * X - 0.027 * Z,
                h + 0.137 * F + 0.039 * j * s * X - 0.039 * Z,
                p + 0.056 * j * s * X + 0.033 * F - 0.041 * Z,
            ]
        )
    palm(fingers, w)
    arc(
        [
            p - 0.021 * F - 0.043 * Z,
            p - 0.039 * s * X - 0.023 * Z,
            p - 0.029 * s * X + 0.049 * Y,
            h,
        ],
        0.015,
        w,
        skin,
        14,
    )
    ring(p, 0.024 * X, 0.022 * Z, 0.006, w, rope)


# The rope mesh is interpolated between 28 keyed junctions. Sag changes
# without separating adjacent strands or slipping the two hand loops.
def knot(j):
    return f"Net.{j}"


for j, p in enumerate(rest):
    i = j % 7
    w = group(knot(j))
    bead(p, 0.023 if j == 3 else 0.015, w, rope)
    ring(p, 0.017 * X, 0.016 * Z, 0.005, w, rope, 12, 5)
    ring(p, 0.014 * Y, 0.016 * Z, 0.003, w, rim, 12, 5)
    for k in [j + 1, j + 7, j + (8 if i % 2 == 0 else 6)]:
        if k >= 28 or abs(k % 7 - i) > 1:
            continue
        if k == j + 1 and i == 6:
            continue
        if k == j + 8 and i == 6:
            continue
        b = rest[k]

        def cable(t):
            return p.lerp(b, t) + sin(pi * t) * V(
                (0.002 * sin(29 * t), 0.002 * cos(29 * t), -0.013)
            )

        def row(t):
            return mix(knot(j), knot(k), t)

        tube(cable, 0.0059, row, rope, 14, 5)
        tube(
            lambda t: cable(t) + 0.005 * V((sin(29 * t), cos(29 * t), 0.09)),
            0.0014,
            row,
            rim,
            16,
            4,
        )
    if j >= 21 and j < 27:

        def snag(t, v):
            return p.lerp(rest[j + 1], v) + t * V(
                (
                    0.009 * sin(9 * v),
                    -0.084 + 0.037 * sin(13 * v),
                    -0.004 - 0.013 * sin(9 * v),
                )
            )

        grid(
            7,
            19,
            lambda t, v: (snag(t, v), mix(knot(j), knot(j + 1), v), (v, t)),
            shadow,
        )
    if j == 3:
        for r in [0.034, 0.046, 0.059]:
            ring(p, 0.9 * r * X, r * Z, 0.006, w, shadow, 20)
        oval(p, 0.028 * X, 0.037 * Y, 0.031 * Z, light, w)
mesh.finish("A catch of darkness")
counts = dict(Idle=132, Move=54, Attack=97, Hit=28, Victory=114, Yield=91)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 97, b / 97, c / 97, d / 97)

    step = float(name == "Move")
    inhale = cue(1, 21, 31, 49)
    sweep = cue(11, 25, 40, 67)
    vent = cue(29, 49, 49.01, 75)
    recover = cue(53, 65, 75, 97)
    hit = beat("Hit", 0, 0.243, 0.328, 0.761)
    back = beat("Hit", 0.287, 0.517, 0.651, 1)
    trace = beat("Victory", 0.021, 0.324, 0.613, 0.961)
    listen = beat("Victory", 0.284, 0.546, 0.678, 0.902)
    kneel = beat("Yield", 0.019, 0.799)
    bow = beat("Yield", 0.23, 0.957)
    breath = sin(p)
    throw = cue(31, 49, 49.01, 68)
    offset = V(
        (
            0.012 * breath
            + 0.051 * step * cos(p)
            - 0.041 * inhale
            + 0.028 * vent
            + 0.054 * hit,
            -0.013 * breath + 0.118 * inhale - 0.206 * throw + 0.122 * hit,
            -0.011
            - 0.009 * breath
            - 0.028 * step
            + 0.066 * step * sin(p) ** 2
            - 0.103 * inhale
            + 0.047 * vent
            - 0.069 * back
            - 0.13 * kneel
            + 0.077 * trace,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + 0.187 * step * cos(phase) * F + 0.149 * swing**2 * Z
        upper, lower, slide = solve(a, k, h, a + offset, to, F + 0.79 * s * X)
        key(f"Thigh.{s}", upper, slide)
        key(f"Shin.{s}", upper.inverted() @ lower)
        key(f"Foot.{s}", lower.inverted())
    turn = Q(
        Z,
        0.052 * breath
        - 0.134 * step * sin(p)
        + 0.184 * inhale
        - 0.171 * vent
        - 0.211 * hit
        + 0.263 * trace,
    ) @ Q(
        X,
        0.02 * cos(p)
        + 0.109 * step
        + 0.163 * inhale
        + 0.251 * vent
        - 0.215 * hit
        + 0.134 * back
        - 0.253 * trace
        + 0.394 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.179 * sin(p)
            - 0.161 * step
            + 0.294 * inhale
            + 0.181 * vent
            + 0.193 * hit
            - 0.291 * trace,
        )
        @ Q(
            X,
            -0.073
            + 0.037 * cos(p)
            - 0.123 * inhale
            - 0.169 * vent
            - 0.172 * trace
            + 0.189 * bow,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.021
            + 0.02 * breath
            + 0.087 * step
            + 0.061 * inhale
            + 0.327 * vent
            + 0.177 * hit
            + 0.34 * trace
            + 0.051 * sin(7 * p) * trace,
        ),
    )
    key(
        "Lantern",
        Q(
            X,
            0.067 * cos(p)
            + 0.044 * step
            + 0.134 * inhale
            + 0.137 * vent
            + 0.113 * hit
            - 0.113 * trace,
        ),
    )
    key(
        "Tail",
        Q(
            Z,
            0.201 * breath
            + 0.427 * step * sin(p)
            + 0.394 * inhale
            - 0.342 * vent
            - 0.361 * hit
            + 0.261 * trace,
        )
        @ Q(X, 0.101 * sin(2 * p) + 0.218 * vent - 0.133 * kneel),
    )
    tips = {}
    for s, (a, k, h) in arms.items():
        key(
            f"Gill.{s}",
            Q(
                Y,
                s
                * (
                    0.058 * breath
                    - 0.181 * step
                    + 0.24 * inhale
                    - 0.317 * vent
                    + 0.271 * hit
                    + 0.151 * trace
                    - 0.247 * kneel
                ),
            ),
        )
        key(
            f"Kelp.{s}",
            Q(
                X,
                0.029 * cos(p + s)
                - 0.184 * step
                + 0.193 * inhale
                - 0.219 * vent
                + 0.231 * hit
                - 0.281 * trace,
            )
            @ Q(Y, -s * (0.122 + 0.09 * step + 0.161 * kneel)),
        )
        start = chest + turn @ (a - chest)
        disp = V(
            (
                s
                * (
                    0.021 * breath
                    - 0.079 * step
                    - 0.269 * inhale
                    - 0.181 * throw
                    - 0.226 * hit
                    + 0.112 * trace
                ),
                -0.031 * cos(p)
                + 0.104 * step * cos(p) * s
                + 0.271 * inhale
                - 0.611 * throw
                + 0.091 * hit
                - 0.181 * kneel,
                0.026 * breath
                + 0.084 * step
                + 0.519 * inhale
                + 0.381 * vent
                + 0.126 * hit
                + 0.158 * back
                + 0.599 * trace
                + 0.035 * kneel,
            )
        )
        target = h + disp
        d = target - start
        target -= d.normalized() * max(
            0, d.length - (a - k).length - (h - k).length + 0.002
        )
        upper, lower, slide = solve(
            a, k, h, start, target, s * 0.92 * X + 0.317 * Y + 0.261 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ upper)
        key(f"Forearm.{s}", upper.inverted() @ lower)
        hand = Q(
            Y,
            s
            * (
                0.066 * breath
                + 0.179 * step
                + 0.37 * inhale
                - 0.152 * throw
                + 0.188 * hit
                - 0.327 * trace
            ),
        ) @ Q(
            X,
            -0.056 * breath
            - 0.397 * inhale
            - 0.166 * throw
            - 0.176 * hit
            - 0.487 * trace,
        )
        key(f"Hand.{s}", hand, target - h)
        tips[s] = target + hand @ (ends[s] - h)
    nodes = knots(tips[-1], tips[1], p, throw, inhale + 0.447 * kneel + trace)
    for j, b in enumerate(nodes):
        key(knot(j), Q(), b - rest[j] - (j // 7) / 3 * offset.z * Z)


bake(rig, tuple(counts.values()), pose)
