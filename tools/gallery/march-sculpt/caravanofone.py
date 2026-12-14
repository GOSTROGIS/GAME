"""The Caravan of One • Unpack the Lost. Blender 4.3 -- model.glb."""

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
    "The Caravan of One", bpy.data.armatures.new("Salt Waste Frontier")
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
rng = random.Random(4482)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0.044, 1.248))
head = V((0.032, -0.302, 1.912))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.114, 0.057, 1.113))
    knee = V((s * 0.149, -0.11 + s * 0.039, 0.593))
    ankle = V((s * 0.18, 0.048 + s * 0.093, 0.103))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle + 0.133 * F, f"Shin.{s}")
    shoulder = V((s * 0.242, -0.101, 1.707 + 0.034 * s))
    elbow = V((-0.323, -0.217, 1.329)) if s < 0 else V((0.376, 0.012, 1.342))
    wrist = V((-0.131, -0.542, 1.262)) if s < 0 else V((0.37, -0.193, 0.991))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist + 0.118 * F, "Root")
    joint(f"Cape.{s}", shoulder, shoulder - 0.979 * Z, "Chest")
    joint(f"Skirt.{s}", hip, hip - 0.691 * Z, "Root")
    joint(f"Chain.{s}", shoulder, shoulder - 0.447 * Z, "Chest")
joint("Cowl", head, head - 0.29 * Z, "Head")
yoke = V((0, 0.179, 1.659))
joint("Yoke", yoke, yoke + 0.996 * Z, "Chest")
loads = [
    (-0.619, 0.374, 2.263, 0.222, 0.235),
    (-0.078, 0.746, 2.347, 0.203, 0.202),
    (0.498, 0.271, 2.237, 0.221, 0.247),
    (-0.759, 0.211, 1.763, 0.155, 0.163),
    (-0.478, 0.54, 1.741, 0.161, 0.227),
    (-0.587, 0.657, 1.114, 0.178, 0.226),
    (-0.755, 0.538, 0.604, 0.131, 0.158),
]
bags = []
for i, (x, y, z, r, h) in enumerate(loads):
    c = V((x, y, z))
    p = c + (h + 0.051) * Z
    bags.append((p, c, r, h))
    joint(f"Pack.{i}", p, c, "Yoke")
grip = arms[-1][2] + 0.064 * F + 0.014 * X
joint("Staff", grip, grip - 0.831 * Z, "Hand.-1")
joint("Manifest", grip, grip + 0.373 * F, "Hand.-1")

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
torso = group("Chest")
waist = group("Root")
black = finish("Interior", (0.016, 0.011, 0.009))
shoeplate = finish("Leather", (0.052, 0.034, 0.027), 0.159, 0.562)
lead = finish("Gunmetal", (0.096, 0.081, 0.066), 0.582, 0.427)
edge = finish("Heavy braid", (0.271, 0.177, 0.097), 0.741, 0.332)
leaf = finish("Worn gilt", (0.463, 0.299, 0.148), 0.724, 0.291)
salt = finish("Calcite", (0.518, 0.432, 0.364), 0.109, 0.488)
bone = finish("Back frame", (0.397, 0.293, 0.209), 0.078, 0.611)
pearl = finish("Salt rim", (0.717, 0.614, 0.48), 0.147, 0.397)
veil = finish("Midnight lens", (0.018, 0.049, 0.081), 0.647, 0.223)
mirror = finish("Moon facet", (0.039, 0.074, 0.103), 0.531, 0.257)
flame = finish("Returned shade", (0.13, 0.532, 0.803), glow=1.887)


def cloth(name, base, seed):
    m = finish(name, base)
    m.use_nodes = True
    tree = m.node_tree
    bs = tree.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.719
    y, x = np.mgrid[0:384, 0:384]
    u = x / 24
    v = y / 32
    q = np.sin(2 * pi * u) * np.cos(pi * v)
    u = u + 0.032 * q
    v = v + 0.041 * np.sin(pi * v) * np.sin(2 * pi * u)
    dist = np.minimum(
        np.hypot(u - np.round(u), v - np.round(v)),
        np.hypot(u - 0.5 - np.round(u - 0.5), v - 0.5 - np.round(v - 0.5)),
    )
    f = (
        np.random.default_rng(seed).normal(0.649, 0.041, x.shape)
        + 0.094 * np.sin(pi * 12 * v)
        + 0.283 * np.exp(-(((dist - 0.351) * 39) ** 2))
        - 0.156 * np.exp(-(((dist - 0.366) * 55) ** 2))
        + 0.081 * np.cos(pi * 2 * u) * np.cos(pi * 2 * v)
    )
    rgba = np.ones((384, 384, 4), np.float32)
    rgba[:, :, :3] = np.clip(f[:, :, None] * base, 0.01, 1)
    im = bpy.data.images.new(name, width=384, height=384)
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = im
    tree.links.new(tex.outputs[0], bs.inputs["Base Color"])
    return m


panel = mesh.front = cloth("Salt scales", (0.957, 0.912, 0.854), 283)
grey = cloth("Dust mantle", (0.591, 0.56, 0.51), 569)


def beam(p, q, d, r, w, m):
    axis = (q - p).normalized()
    v = axis.cross(Y if abs(axis.y) < 0.98 else X).normalized()
    b = axis.cross(v).normalized()
    outline = [
        (-0.83, -1),
        (0.83, -1),
        (1, -0.83),
        (1, 0.83),
        (0.83, 1),
        (-0.83, 1),
        (-1, 0.83),
        (-1, -0.83),
        (-0.83, -1),
    ]

    def section(u, t):
        l = [0, 0.01, 0.04, 0.96, 0.99, 1][round(5 * u)]
        k = [0.001, 0.93, 1, 1, 0.93, 0.001][round(5 * u)]
        a, c = outline[round(8 * t)]
        return p.lerp(q, l) + k * (a * d * v + c * r * b)

    grid(5, 8, lambda u, t: (section(u, t), w, (u, t)), m)


def lens(c, w, scale=1):
    # Each softly bevelled facet catches a different strip of sky.
    def glass(u, v):
        a = tau * v
        d = sin(u * pi * 0.5)
        return c + scale * (
            0.107 * d * sin(a) * X
            + 0.163 * d * cos(a) * Z
            + 0.071 * cos(pi * 0.5 * u) * F
        )

    for j in range(9):
        n = 4 + j * 2
        for i in range(n):

            def tile(t, u):
                a = (j + t) * pi / 18
                return glass(
                    (j + 0.019 + 0.962 * t) / 9,
                    (i + 0.5 * (j % 2) + 0.013 + 0.974 * u) / n,
                ) + 0.003 * F * sin(pi * t) * sin(pi * u)

            grid(
                3,
                3,
                lambda t, u: (tile(t, u), w, (t, u)),
                mirror if (i + j * 2) % 9 == 0 else veil,
            )
    oval(
        c - 0.014 * F, 0.111 * scale * X, 0.077 * scale * Y, 0.163 * scale * Z, veil, w
    )
    for r, m in [(1.097, edge), (1.041, leaf)]:
        ring(c, 0.108 * scale * X * r, 0.163 * scale * Z * r, 0.006, w, m, 42)
    for j in range(21):
        a = tau * j / 21
        bead(
            c + scale * (0.116 * X * sin(a) + 0.176 * Z * cos(a)) + 0.006 * F,
            0.004,
            w,
            leaf,
        )


def pole(a, b, r, w):
    d = (b - a).normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)
    tube(
        lambda t: a.lerp(b, t),
        lambda t: r * (1 + 0.373 * abs(2 * t - 1) ** 11 + 0.073 * cos(63 * t)),
        w,
        bone,
        27,
        9,
    )
    for u in [0, 1]:
        oval(a.lerp(b, u), r * 1.19 * x, r * 1.19 * y, r * 0.823 * d, bone, w)
    for t in [0.071, 0.22, 0.819, 0.922]:
        for j in range(3):
            ring(
                a.lerp(b, t) + d * 0.009 * j,
                r * 1.25 * x,
                r * 1.25 * y,
                0.005,
                w,
                leaf if j == 1 else edge,
                13,
                5,
            )


def pendant(a, b, w, n=16):
    u = (b - a).normalized()
    t = u.orthogonal().normalized()
    for j in range(n):
        x = t if j % 2 else u.cross(t)
        ring(
            a.lerp(b, (j + 0.5) / n),
            0.008 * x,
            (b - a) * (0.677 / n),
            0.0029,
            w,
            leaf,
            9,
            4,
        )


oval(head, 0.144 * X, 0.146 * Y, 0.207 * Z, black, H, 26, 18)
lens(head + 0.137 * F, H)
for j in range(4):

    def hood(t, v):
        a = tau * v
        r = (
            (0.127 + j * 0.019)
            * (1 + 0.031 * sin(17 * a + 8 * t))
            * sin(0.119 * pi + 0.731 * pi * t) ** 0.322
        )
        return head + V(
            (
                r * sin(a),
                0.225 - 0.361 * t - 0.018 * cos(a) + 0.012 * j,
                0.042
                + (1.412 * r + 0.022 * j) * cos(a)
                - 0.129 * j * (1 - cos(a)) * 0.363,
            )
        )

    grid(
        26, 61, lambda t, v: (hood(t, v), H, (v * 2, t)), panel if j % 2 == 0 else grey
    )
    for t in [0.934, 0.984]:
        tube(lambda v: hood(t, v), 0.005, H, salt if t > 0.974 else lead, 48)
    for i in range(29):
        a = hood(0.978, i / 29)
        tube(
            lambda t: a + t * (0.013 * F - 0.02 * Z),
            lambda t: 0.006 * (1 - t),
            H,
            salt,
            4,
            4,
        )
c = head + 0.129 * F - 0.184 * Z
w = group("Cowl")
for j in range(4):
    ring(c - 0.016 * j * Z, 0.013 * X, 0.014 * Z, 0.003, w, leaf, 11, 4)
oval(c - 0.072 * Z, 0.021 * X, 0.013 * Y, 0.037 * Z, leaf, w)


def garment(t):
    return mix("Root", "Chest", ease((t - 0.179) * 2.72))


def coat(t, v):
    x, d, y, z = profile(
        [
            (0.234, 0.176, 0.05, 0.921),
            (0.253, 0.211, 0.032, 1.056),
            (0.197, 0.173, 0.016, 1.223),
            (0.226, 0.162, -0.011, 1.474),
            (0.262, 0.173, -0.099, 1.609),
            (0.17, 0.117, -0.139, 1.757),
            (0.077, 0.098, -0.24, 1.924),
        ],
        t,
    )
    a = tau * v
    f = 0.009 * sin(24 * a + 8 * t)
    return V(((x + f) * sin(a), y - (d + f) * cos(a), z))


grid(43, 67, lambda t, v: (coat(t, v), garment(t), (v * 2, t * 2)), grey)
for j in [0.211, 0.278, 0.566, 0.611]:
    tube(lambda t: coat(j, t), 0.008, garment(j), edge, 47)


# Weathered salt flakes on the divided panels of the cloak.
def fringe(fn, w, m):
    grid(21, 11, lambda t, v: (fn(t, v), w, (v * 0.498, t * 1.724)), m)
    for j in [0, 1]:
        tube(lambda t: fn(t, j), 0.003, w, salt if j else lead, 24, 4)
        for i in range(11):
            b = fn(0.059 + 0.084 * i, j)
            tube(
                lambda t: b - 0.023 * t * Z - 0.011 * t * F,
                lambda t: 0.0041 * (1 - t),
                w,
                bone,
                4,
                4,
            )


for s in sides:
    # Chain pendants occupy their own hanging joints.
    w = group(f"Chain.{s}")
    for i in [0, 1, 2]:
        a = arms[s][0] + 0.133 * F - 0.044 * s * X
        b = V((s * (0.088 + 0.064 * i), -0.269 + 0.007 * i, 1.083 + 0.119 * i))
        pendant(a, b, w, 17)
        ring(b, 0.028 * X, 0.031 * Z, 0.004, w, leaf)
    w = group(f"Skirt.{s}")
    for j in range(10):

        def skirt(t, v):
            a = s * (0.161 + 0.323 * j + 0.491 * (v - 0.5) + 0.132 * sin(t * pi))
            r = (
                0.229
                + 0.276 * t
                + 0.026 * cos(9 * v + 3 * t)
                - 0.128 * t**3 * abs(v - 0.5)
            )
            return V(
                (
                    r * sin(a),
                    0.045 + 0.057 * t - r * 0.974 * cos(a),
                    1.165
                    - (0.884 + 0.084 * sin(2 * j)) * t
                    + 0.194 * t**4 * abs(2 * v - 1),
                )
            )

        fringe(skirt, w, grey if j % 3 else lead)
    w = group(f"Cape.{s}")
    for j in range(9):

        def cloak(t, v):
            a = s * (0.801 + 0.27 * j + 0.389 * (v - 0.5) + 0.118 * t)
            r = 0.204 + 0.483 * t + 0.036 * sin(8 * v + 2 * t)
            return V(
                (
                    r * sin(a),
                    -0.106 + 0.212 * t - r * 0.832 * cos(a),
                    1.774
                    - (1.211 + 0.148 * sin(j * 3.74)) * t
                    + 0.22 * t**4 * abs(2 * v - 1),
                )
            )

        fringe(cloak, w, panel if j % 3 == 0 else grey)
    for j in range(3):
        p = arms[s][0]

        def cap(t, v):
            a = tau * v
            r = 0.067 + 0.113 * t + 0.015 * j
            return p + V(
                (
                    0.064 * s * t + r * sin(a),
                    r * cos(a),
                    0.083 - 0.071 * j - 0.184 * t + 0.031 * sin(12 * a) * t,
                )
            )

        grid(13, 51, lambda t, v: (cap(t, v), w, (t, v)), panel if not j else grey)
        tube(lambda v: cap(1, v), 0.004, w, salt, 49)
w = group("Hem")


def apron(t, v):
    return V(
        (
            (v - 0.5) * (0.211 - 0.067 * t),
            -0.237 - 0.147 * t + 0.019 * sin(13 * v + t * 3),
            1.162 - 0.967 * t + 0.029 * cos(19 * v) * t,
        )
    )


fringe(apron, w, lead)
for s in sides:
    for j in range(5):
        tube(
            lambda t: apron(t, 0.5 + 0.458 * sin(19 * t + j * 1.257 * s)) + 0.006 * F,
            0.0021,
            w,
            leaf,
            73,
            4,
        )
oval(V((0.069, -0.258, 1.147)), 0.087 * X, 0.022 * Y, 0.09 * Z, edge, w)
ring(V((0.069, -0.279, 1.147)), 0.072 * X, 0.076 * Z, 0.005, w, leaf)
for j in range(8):
    a = j * tau / 8
    ring(
        V((0.069, -0.281, 1.147)) + 0.037 * (cos(a) * Z + sin(a) * X),
        0.014 * X,
        0.017 * Z,
        0.003,
        w,
        leaf,
    )

w = group("Yoke")
# Braced pack frame. A second spar projects aft to the aftermost sac.
cross = [
    V((-0.769, 0.371, 2.547)),
    V((-0.34, 0.388, 2.661)),
    V((0.182, 0.292, 2.614)),
    V((0.721, 0.231, 2.503)),
]
for i in range(3):
    pole(cross[i], cross[i + 1], 0.023, w)
for s in sides:
    p = yoke + s * 0.212 * X
    q = p + V((0.067 * s, 0.269, -0.768))
    pole(p, q, 0.024, w)
    pole(p, cross[1 if s < 0 else 2], 0.021, w)
    pole(p, arms[s][0] + 0.037 * Z, 0.019, w)
    pole(p, q - 0.113 * s * X + 0.112 * Z, 0.017, w)
for j in range(4):
    b = yoke + V((0, 0.028 * j, -0.139 * j))
    pole(b - 0.224 * X, b + 0.224 * X, 0.019, w)
for i, (p, c, r, h) in enumerate(bags):
    if i == 0:
        b = cross[0].lerp(cross[1], 0.361)
    elif i == 1:
        b = cross[1].lerp(cross[2], 0.473)
    elif i == 2:
        b = cross[2].lerp(cross[3], 0.597)
    elif i == 3:
        b = V((-0.276, 0.199, 1.842))
    else:
        b = V((-0.274, 0.223 + 0.081 * (i - 4), 1.697 - 0.283 * (i - 4)))
    pole(b, p, 0.016, w)
    for s in sides:
        ring(p + 0.012 * s * Z, 0.031 * X, 0.03 * Y, 0.005, w, leaf)
    v = group(f"Pack.{i}")
    pendant(p, c + (h - 0.009) * Z, v, 4)

    def bag(u, t):
        a = t * tau
        d = sin(pi * u) ** 0.719
        # A pinched dimple on the front of each salt cocoon.
        return c + V(
            (
                sin(a) * r * d,
                -r * d * cos(a) + 0.042 * exp(-47 * (u - 0.48) ** 2 - 19 * sin(a) ** 2),
                h * cos(pi * u),
            )
        )

    grid(24, 39, lambda u, t: (bag(u, t), v, (t * 2, u)), panel)
    for s in sides:
        tube(lambda t: bag(t, 0.246 * s), 0.004, v, edge, 23)
        for j in range(11):
            bead(bag(0.105 + j * 0.079, 0.246 * s), 0.0049, v, leaf)
    if i == 0:
        lens(c + 0.184 * F + 0.023 * Z, v, 1.077)
    else:
        ring(bag(0.48, 0), 0.024 * X, 0.026 * Z, 0.0038, v, bone)
        bead(bag(0.48, 0) + 0.003 * F, 0.006, v, pearl)
    ring(c - h * Z, 0.014 * X, 0.018 * Z, 0.004, v, edge)
    if i in [3, 6]:
        for j in range(5 if i == 3 else 1):
            a = c - h * Z
            d = a + (j - 2) * 0.031 * X - (0.242 - 0.051 * abs(j - 2)) * Z
            arc(
                [a, a.lerp(d, 0.4) - 0.02 * Y, d],
                lambda t: 0.019 * sin(pi * t) ** 0.623,
                v,
                grey,
                13,
                6,
            )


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
            + 0.0017 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.0012 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), panel)
    return point, weights


for s in sides:
    a, k, h = legs[s]
    shoe = group(f"Foot.{s}")
    leg, lw = limb(
        a,
        k,
        h,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.111, 0.101, 0.086, 0.082, 0.071, 0.074, 0.064, 0.052, 0.046],
        lambda t, v: (t, v),
    )
    for j in range(7):
        t = 0.578 + 0.057 * j
        tube(lambda v: leg(t, v), 0.009, lw(t), lead, 21)

    def boot(t, v):
        a = tau * v
        q = 1 - 0.517 * t * t
        return h + V(
            (
                0.079 * sin(a) * q,
                -(0.162 * q * cos(a) + 0.063 - 0.044 * t),
                -0.1026 + 0.19 * t - 0.073 * t * max(0, cos(a)),
            )
        )

    grid(11, 34, lambda t, v: (boot(t, v), shoe, (t, v)), lead)
    oval(
        h - 0.065 * Y - 0.094 * Z,
        0.078 * X,
        0.164 * Y,
        0.0084 * Z,
        shoeplate,
        shoe,
        24,
        8,
    )
    for j in [0.047, 0.117, 0.811]:
        tube(lambda t: boot(j, t), 0.005, shoe, black, 31)
    for j in range(8):
        tube(lambda t: boot(t, j / 8), 0.002, shoe, black)
    for j in range(5):
        tube(
            lambda t: boot(0.064 + 0.156 * j, 0.489 * (t - 0.5)),
            0.0039,
            shoe,
            black,
            24,
        )
    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    sleeve, armw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.107, 0.103, 0.091, 0.083, 0.069, 0.077, 0.062, 0.052, 0.044],
        lambda t, v: (v, t),
    )
    for j in range(10):
        t = 0.552 + 0.047 * j
        tube(lambda v: sleeve(t, v), 0.012, armw(t), lead, 28, 8)
        tube(lambda v: sleeve(t + 0.009, v), 0.004, armw(t), edge, 28)
        for i in range(6):
            bead(sleeve(t, i / 6), 0.005, armw(t), leaf)


def gauntlet(pts, w, r):
    arc(pts, r * 0.832, w, black, 14)
    for p, q in zip(pts, pts[1:]):
        d = (q - p).normalized()
        a = d.orthogonal().normalized()
        b = d.cross(a)
        tube(
            lambda t: p.lerp(q, t),
            lambda t: r * (1 + 0.116 * cos(tau * t)),
            w,
            lead,
            8,
            8,
        )
        for u in [0.09, 0.849]:
            ring(p.lerp(q, u), r * a, r * b, 0.002, w, edge, 11, 4)
        bead(q, r * 1.18, w, edge)


w = group("Hand.-1")
oval(grip + 0.029 * Y + 0.016 * X, 0.051 * X, 0.057 * Y, 0.073 * Z, lead, w)
for i in range(4):
    p = grip + (0.034 - i * 0.023) * Z
    gauntlet(
        [
            p - 0.049 * X + 0.011 * Y,
            p - 0.037 * X + 0.027 * F,
            p + 0.006 * X + 0.038 * F,
            p + 0.032 * X + 0.019 * F,
            p + 0.033 * X + 0.013 * Y,
        ],
        w,
        0.013,
    )
gauntlet(
    [
        grip + 0.043 * Y,
        grip + 0.047 * X + 0.054 * Z,
        grip + 0.017 * X + 0.029 * F + 0.039 * Z,
    ],
    w,
    0.014,
)
p = arms[1][2]
w = group("Hand.1")
oval(p - 0.049 * Z, 0.046 * X, 0.031 * Y, 0.066 * Z, lead, w)
for i in range(4):
    b = p - 0.074 * Z + (0.031 - 0.022 * i) * X
    gauntlet(
        [
            b,
            b - 0.039 * Z - 0.009 * Y,
            b - 0.068 * Z - 0.029 * Y,
            b - 0.072 * Z - 0.043 * Y,
        ],
        w,
        0.012,
    )
gauntlet([p, p - 0.053 * X - 0.046 * Z, p - 0.051 * X - 0.08 * Z], w, 0.014)

w = group("Staff")
end = grip - 0.134 * X - 0.041 * Y - 1.153 * Z
pole(grip + 0.147 * Z, end, 0.022, w)
tube(lambda t: end - 0.058 * t * Z, lambda t: 0.023 * (1.002 - t), w, edge)
for i in range(5):
    ring(grip + 0.076 * Z + 0.008 * i * Z, 0.029 * X, 0.029 * Y, 0.0038, w, leaf)

# The opened loads cast three memories down the road.
w = group("Manifest")
for i in [-1, 0, 1]:
    p = grip + F * (1.437 + 0.557 * (1 - abs(i))) + i * 0.354 * X - 0.091 * Z
    oval(p + 0.216 * Z, 0.079 * X, 0.064 * Y, 0.098 * Z, black, w)
    lens(p + 0.066 * F + 0.217 * Z, w, 0.512)
    for j in range(6):
        b = p + 0.16 * Z
        d = p + V(
            (0.069 * (j - 3) + 0.121 * i, -0.054 * cos(j), -0.381 + 0.126 * sin(i + j))
        )
        arc(
            [b, p + 0.042 * X * (j - 3), d], lambda t: 0.069 * (1.001 - t), w, black, 17
        )
    ring(p, 0.231 * X, 0.403 * Z, 0.006, w, flame, 33)
    pole(p + 0.169 * X + 0.219 * Z, p + 0.25 * X - 0.421 * Z, 0.014, w)
mesh.finish("The missing travellers")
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
    offset = V(
        (
            0.017 * breath
            + 0.041 * step * cos(p)
            - 0.055 * inhale
            + 0.037 * vent
            + 0.041 * hit,
            -0.008 * breath
            + 0.089 * inhale
            - 0.171 * vent
            + 0.154 * recover
            + 0.075 * hit,
            -0.009
            - 0.008 * breath
            - 0.037 * step
            - 0.018 * step * cos(2 * p)
            - 0.061 * inhale
            - 0.093 * vent
            - 0.054 * back
            - 0.057 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + 0.206 * step * cos(phase) * F + 0.12 * swing**2 * Z
        upper, lower, slide = solve(a, k, h, a + offset, to, F + 0.13 * s * X)
        clearance = max(clearance, ((upper @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", upper, slide)
        key(f"Shin.{s}", upper.inverted() @ lower)
        key(f"Foot.{s}", lower.inverted())
    key("Hem", Q(X, -max(0, clearance - 0.095) * 1.58))
    turn = Q(
        Z,
        0.091
        + 0.043 * breath
        + 0.116 * step * sin(p)
        - 0.184 * inhale
        + 0.276 * vent
        - 0.206 * hit
        + 0.227 * trace,
    ) @ Q(
        X,
        0.083
        + 0.039 * sin(p)
        + 0.071 * step
        - 0.131 * inhale
        + 0.283 * vent
        - 0.217 * hit
        + 0.105 * back
        - 0.119 * trace
        + 0.251 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.141
            + 0.086 * breath
            + 0.291 * inhale
            - 0.281 * vent
            + 0.138 * hit
            + 0.201 * trace,
        )
        @ Q(
            X,
            -0.097
            + 0.036 * cos(p)
            - 0.101 * inhale
            - 0.094 * vent
            - 0.13 * trace
            + 0.278 * bow,
        ),
    )
    key(
        "Cowl",
        Q(
            Y,
            0.087 * breath + 0.149 * step + 0.127 * inhale - 0.282 * vent + 0.117 * hit,
        ),
    )
    key(
        "Yoke",
        Q(
            Y,
            0.036
            + 0.021 * breath
            + 0.039 * step * sin(p)
            + 0.112 * inhale
            - 0.088 * vent
            + 0.119 * hit
            - 0.13 * trace,
        )
        @ Q(X, 0.016 * sin(p) - 0.074 * step - 0.184 * vent - 0.119 * kneel),
    )
    for j in range(7):
        beatpack = cue(3 + 3 * j, 12 + 3 * j, 16 + 3 * j, 41 + 2 * j)
        key(
            f"Pack.{j}",
            Q(
                X,
                0.078 * sin(p + j)
                + 0.179 * step * cos(p + j)
                + 0.233 * beatpack * sin(8 * p + j)
                - 0.289 * vent
                + 0.16 * hit
                + 0.167 * trace,
            )
            @ Q(Y, 0.067 * cos(p + j) + 0.157 * beatpack - 0.083 * vent - 0.132 * back),
        )
    for s, (a, k, h) in arms.items():
        key(
            f"Cape.{s}",
            turn.inverted()
            @ Q(
                Y,
                -s
                * (
                    0.034
                    + 0.017 * breath
                    + 0.061 * step
                    + 0.121 * inhale
                    + 0.078 * vent
                    + 0.048 * hit
                    + 0.101 * trace
                ),
            )
            @ Q(X, -0.051 - 0.093 * step - 0.129 * vent + 0.038 * cos(2 * p + s)),
        )
        key(
            f"Skirt.{s}",
            Q(
                Y,
                -s
                * (
                    0.026
                    + 0.018 * cos(p)
                    + 0.049 * step
                    + 0.091 * vent
                    + 0.041 * kneel
                    + 0.031 * inhale
                ),
            )
            @ Q(X, 0.041 * sin(p + s) + 0.116 * step * cos(p) * s - 0.061 * hit),
        )
        key(
            f"Chain.{s}",
            Q(
                Y,
                0.056 * breath
                + 0.113 * step
                + 0.181 * vent
                - 0.122 * hit
                + 0.178 * trace,
            ),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = Q(
                Y, 0.041 + 0.018 * breath - 0.073 * step - 0.149 * inhale + 0.166 * vent
            ) @ Q(
                X,
                -0.048
                + 0.046 * breath
                - 0.157 * step * sin(p)
                - 0.291 * inhale
                - 0.871 * vent
                - 0.237 * hit
                - 0.294 * kneel
                - 0.299 * trace,
            )
            disp = V(
                (
                    0.043 * breath
                    + 0.078 * step
                    - 0.199 * inhale
                    + 0.096 * vent
                    - 0.177 * hit
                    - 0.114 * trace,
                    -0.025 * breath
                    - 0.089 * step * cos(p)
                    + 0.101 * inhale
                    - 0.469 * vent
                    - 0.073 * hit
                    - 0.19 * kneel,
                    0.013
                    + 0.012 * breath
                    + 0.17 * step
                    + 0.551 * inhale
                    + 0.279 * vent
                    + 0.162 * hit
                    + 0.146 * back
                    + 0.753 * trace
                    + 0.175 * kneel,
                )
            )
        else:
            hand = Q(Z, 0.059 * breath + 0.247 * inhale - 0.427 * vent) @ Q(
                X,
                0.064 * step
                - 0.848 * inhale
                - 0.471 * vent
                - 0.592 * hit
                - 0.977 * trace
                - 0.221 * bow,
            )
            disp = V(
                (
                    0.014 * breath
                    + 0.061 * step
                    + 0.247 * inhale
                    + 0.151 * vent
                    + 0.106 * hit
                    + 0.196 * trace,
                    -0.03 * breath
                    + 0.133 * step * cos(p)
                    - 0.307 * inhale
                    - 0.292 * vent
                    - 0.264 * hit
                    - 0.388 * kneel
                    - 0.227 * trace,
                    0.026 * breath
                    + 0.043 * step
                    + 0.536 * inhale
                    + 0.263 * vent
                    + 0.271 * hit
                    + 0.721 * trace
                    + 0.119 * kneel,
                )
            )
        target = h + disp
        d = target - start
        target -= d.normalized() * max(
            0, d.length - (a - k).length - (h - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, h, start, target, s * 0.824 * X + 0.57 * Y - 0.558 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", hand, target - h)
        if s < 0:
            key("Staff", Q())
            key("Manifest", hand.inverted())
            b = rig.pose.bones["Manifest"]
            b.scale = V((1, 1, 1)) * (0.0001 + cue(33, 49, 49.01, 73))
            b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
