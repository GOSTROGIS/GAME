"""Perris Hake · Rent above water.
blender -b -t 1 -P perris.py -- /tmp/perris_hake/model.glb
"""

import sys, bpy, random
from pathlib import Path
from math import pi, tau, sin, cos

sys.path.insert(0, str(Path(__file__).parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as h
from harbor_mesh import (
    oval,
    tube,
    grid,
    paint,
    material,
    group,
    joint,
    profile,
    path,
    ease,
)
from performance import X, Y, Z, V, Q, bake

F = -Y
sides = (-1, 1)
rng = random.Random(1733)
rf = rng.uniform
art = Path(__file__).resolve().parents[3] / "site/factions/pelt_court/perris_hake.png"
h.front = scale = paint("Water bailiff", art)


def layer(name, r, m):
    mat = scale.copy()
    mat.name = name
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = r
    shader.inputs["Metallic"].default_value = m
    return mat


scale.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.641


def ink(label, col, r=0.48, m=0.0, glow=0.0, alpha=1):
    a = material(label, col)
    a.metallic = m
    a.roughness = r
    if glow or alpha < 1:
        a.use_nodes = True
        b = a.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*col, 1)
        b.inputs["Roughness"].default_value = r
        b.inputs["Metallic"].default_value = m
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = glow
        if alpha < 1:
            b.inputs["Alpha"].default_value = alpha
            a.surface_render_method = "BLENDED"
    return a


tar = ink("Bitumen", (0.017, 0.011, 0.006), 0.315)
bronze = ink("Dulled bronze", (0.161, 0.079, 0.017), 0.337, 0.611)
brass = ink("Struck brass", (0.44, 0.239, 0.056), 0.347, 0.623)
black = ink("Maw", (0.008, 0.003, 0.001))
sun = ink("Eye glint", (0.813, 0.723, 0.588), 0.176, 0.19, 0.448)


def arc(points, r, w, m, n=12, k=6):
    tube(lambda v: path(points, v), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, w, m, n, k)


def bead(p, r, w, m, n=9):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def uv(u, v):
    return u / 1024, 1 - v / 1536


arm = bpy.data.armatures.new("Registry")
rig = h.rig = bpy.data.objects.new("Perris Hake", arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = arm.edit_bones
root = bones.new("Root")
root.head = V((0, 0, 0))
root.tail = Z * 0.13
from harbor_mesh import solve


def P(x, d, z):
    return X * x + F * d + Z * z


def ellipse(p, x, y, z, w, m, u, v, n=16, k=10):
    oval(p, X * x, Y * y, Z * z, m, w, n, k, uv(u, v))


def patch(u, v, x=15, y=28):
    return lambda t, r: uv(u + x * cos(tau * r) * 0.5, v - y * (t - 0.5))


def rim(fn, r, w, m, n=19, k=5):
    tube(fn, r, w, m, n, k)


def loft(p, rows, w, m, box, n=16, k=24, rough=0, exp=1):
    # height, offset along the sagittal plane and two cross-section radii
    x, y, l, d = box

    def at(t, v):
        z, o, rx, ry = profile(rows, t)
        a = tau * v
        u = sin(a)
        g = cos(a)
        frill = 1 + rough * (sin(8 * a + t * 3) + 0.43 * sin(13 * a - 5 * t))
        return (
            p
            + P(
                rx * frill * u * abs(u + 0.000001) ** (exp - 1),
                o + ry * frill * g * abs(g + 0.000001) ** (exp - 1),
                z,
            ),
            w(t) if callable(w) else w,
            uv(x + u * l * 0.5, y + d * (0.5 - t)),
        )

    grid(n, k, at, m)


def velvet(line, r, w, m, u, v, n=17, k=9):
    tube(lambda t: path(line, t), r, w, m, n, k, patch(u, v, 19, 22))


# Shoulder sockets, books and pendants have separate hinges.
axis = P(0, 0, 1.013)
chest = P(0, 0, 1.288)
head = P(0, 0.084, 1.982)
joint("Pelvis", axis, chest, "Root")
joint("Chest", chest, head, "Pelvis")
joint("Head", head, head + F * 0.142, "Chest")
joint("Jaw", head + P(0, 0.073, -0.014), head + P(0, 0.344, -0.127), "Head")
arms = {}
legs = {}
hinge = P(-0.321, 0.392, 1.287)
keys = P(0.103, 0.213, 1.194)
joint("Keys", keys, keys - Z * 0.121, "Chest")
for s in sides:
    a = P(s * 0.196, 0, 1.603)
    b = P(s * 0.291, 0.041, 1.309)
    c = hinge + P(-0.078, -0.062, -0.131) if s < 0 else P(0.334, 0.219, 1.055)
    arms[s] = a, b, c
    grip = hinge if s < 0 else c + P(0.012, 0.047, -0.109)
    joint(f"Arm.{s}", a, b, "Chest")
    joint(f"Forearm.{s}", b, c, f"Arm.{s}")
    joint(f"Hand.{s}", c, grip, f"Forearm.{s}")
    joint(f"Grip.{s}", grip, grip + F * 0.078, f"Hand.{s}")
    joint(f"Cuff.{s}", b, b + 0.093 * F, f"Forearm.{s}")
    a = P(0.102 * s, 0, 0.995)
    b = P(0.116 * s, 0.076, 0.523)
    c = P(0.132 * s, -0.037 - 0.059 * s, 0.069)
    legs[s] = a, b, c
    joint(f"Thigh.{s}", a, b, "Pelvis")
    joint(f"Shin.{s}", b, c, f"Thigh.{s}")
    joint(f"Boot.{s}", c, c + F * 0.137, f"Shin.{s}")
    joint(
        f"Lid.{s}",
        head + P(0.068 * s, 0.071, 0.032),
        head + P(0.068 * s, 0.071, 0.013),
        "Head",
    )
    joint(
        f"Crest.{s}",
        head + P(0.042 * s, -0.034, 0.066),
        head + P(0.075 * s, -0.184, 0.048),
        "Head",
    )
    joint(f"Skirt.{s}", P(0.123 * s, 0.124, 1.03), P(0.179 * s, 0.141, 0.702), "Pelvis")
joint("Book", hinge, hinge + Z * 0.203, "Grip.-1")
for i in range(6):
    joint(f"Page.{i}", hinge, hinge + 0.116 * X, "Book")
for i in range(3):
    j = keys + X * 0.036 * (i - 1) - Z * 0.104
    joint(f"Key.{i}", j, j - Z * 0.149, "Keys")
for i in range(11):
    joint(f"Surge.{i}", axis, axis + Z * 0.163, "Pelvis")
h.sculpt()
C = group("Chest")
W = group("Head")
B = group("Pelvis")
J = group("Jaw")
feather = layer("Ivory down", 0.738, 0.029)
silk = layer("Gilt brocade", 0.511, 0.147)
coat = layer("Velvet", 0.881, 0.043)
boot = layer("Scutes", 0.548, 0.102)
book = layer("Parchment", 0.68, 0.031)
silver = ink("Gilt braid", (0.282, 0.138, 0.045), 0.383, 0.501)
umber = ink("Bark", (0.081, 0.034, 0.011), 0.498)
iris = ink("Gold iris", (0.378, 0.174, 0.037), 0.17, 0.274, 0.157)
ivory = ink("Cream", (0.474, 0.381, 0.268), 0.401, 0.029)
gold = ink("Gold leaf", (0.573, 0.314, 0.084), 0.27, 0.781)
obsidian = ink("Crest", (0.012, 0.009, 0.012), 0.571)
slate = ink("Grey", (0.108, 0.095, 0.089), 0.587)
chalk = ink("Throat", (0.337, 0.249, 0.158))
ebony = ink("Coal", (0.033, 0.021, 0.016))
horn = ink("Culm", (0.269, 0.149, 0.041), 0.36)
ochre = ink("Lower bill", (0.161, 0.082, 0.027))


def plume(line, width, w, m, normal=Z, n=12):
    def pt(t):
        return path(line, t)

    def at(t, v):
        along = (pt(min(1, t + 0.001)) - pt(max(0, t - 0.001))).normalized()
        side = along.cross(normal).normalized()
        u = v * 2 - 1
        return (
            pt(t)
            + side
            * (u * width * (0.014 + 0.622 * (1 - t) + 0.682 * sin(pi * t) ** 0.716))
            + normal * (width * (0.147 - 0.313 * u * u)),
            w,
            (0, 0),
        )

    grid(n, 6, at, m)
    rim(
        lambda t: pt(t) + normal * 0.162 * width,
        lambda t: 0.071 * width * (1 - 0.93 * t),
        w,
        slate if m == obsidian else m,
        n,
        4,
    )


# A mature heron's S-shaped neck. Long plumes overlap the collar.
neck = [
    P(0, 0.093, 1.492),
    P(0, 0.027, 1.698),
    P(0, 0.047, 1.826),
    P(0, -0.011, 1.927),
    head,
]
tube(
    lambda t: path(neck, t),
    lambda t: path([0.099, 0.079, 0.062, 0.054, 0.078], t),
    lambda t: h.mix("Chest", "Head", ease((t - 0.245) / 0.671)),
    feather,
    29,
    26,
    patch(534, 238, 36, 136),
)
for i in range(42):
    a = tau * i / 42
    q = P(sin(a), cos(a), 0)
    d = rf(0.077, 0.168)
    start = rf(0.329, 0.592)
    line = [
        path(neck, start - j * 0.073) + q * (0.051 + 0.017 * j) - Z * d * j * 0.291
        for j in range(4)
    ]
    plume(
        line,
        0.009,
        h.mix("Chest", "Head", ease((start - 0.245) / 0.671)),
        rng.choice([ivory, chalk, chalk]),
        q,
    )
loft(
    head,
    [
        (-0.087, 0.014, 0.004, 0.012),
        (-0.066, 0.011, 0.047, 0.077),
        (-0.037, 0.016, 0.076, 0.102),
        (0.011, 0.012, 0.085, 0.113),
        (0.051, 0.006, 0.081, 0.111),
        (0.085, -0.012, 0.061, 0.083),
        (0.097, -0.019, 0.034, 0.061),
        (0.103, -0.018, 0.002, 0.002),
    ],
    W,
    feather,
    (498, 81, 39, 31),
    31,
    37,
    0.011,
)
# Maxilla and mandible meet on a dark suture and articulate independently.
for j in sides:

    def bill(t, v):
        a = tau * v
        r = (1 - t) ** 0.856 + 0.007
        return (
            head
            + P(
                0.044 * sin(a) * r,
                0.086 + t * 0.296,
                -0.011 - 0.119 * t + j * (0.001 + 0.017 * r) + r * 0.018 * cos(a),
            ),
            W if j > 0 else J,
            (0, 0),
        )

    grid(31, 23, bill, horn if j > 0 else ochre)
for s in sides:
    arc(
        [
            head + P(0.044 * s, 0.097, -0.011),
            head + P(0.029 * s, 0.211, -0.061),
            head + P(0.001 * s, 0.381, -0.13),
        ],
        lambda t: 0.0026 * (1 - 0.921 * t),
        W,
        tar,
    )
    oval(
        head + P(0.039 * s, 0.123, 0.002),
        X * 0.002,
        Z * 0.003,
        F * 0.014 - Z * 0.006,
        tar,
        W,
    )
    out = P(0.861 * s, 0.509, 0)
    tangent = P(-0.509 * s, 0.861, 0)
    eye = head + P(0.068 * s, 0.073, 0.027)
    oval(eye - out * 0.006, tangent * 0.031, Z * 0.025, out * 0.014, tar, W, 22, 13)
    oval(eye, tangent * 0.018, Z * 0.017, out * 0.012, iris, W, 25, 15)
    oval(eye + out * 0.011, tangent * 0.009, Z * 0.009, out * 0.003, black, W, 18, 11)
    bead(eye + out * 0.014 + Z * 0.005 + tangent * 0.003, 0.0023, W, sun)
    for j in sides:

        def lid(t):
            x = t * 2 - 1
            return (
                eye
                + tangent * 0.024 * x
                + Z * (j * 0.015 * (1 - x * x) - 0.006 * x)
                + out * (0.013 - 0.011 * x * x)
            )

        rim(lid, 0.003, W if j < 0 else group(f"Lid.{s}"), tar, 16)
        rim(lambda t: lid(t) + Z * 0.006 * j, 0.004, W, ivory if j < 0 else chalk)
    for i in range(5):
        line = [
            head + P(s * x, d, z + 0.006 * i)
            for x, d, z in [
                (0.047, 0.109, 0.027),
                (0.079, 0.054, 0.045),
                (0.081, -0.016, 0.046),
                (0.067, -0.089, 0.029),
                (0.056, -0.153, 0.01),
            ]
        ]
        plume(line, 0.012, W, obsidian if i < 4 else slate, X * s)
    for i in range(11):
        a = rf(0.024, 0.067)
        d = rf(0.167, 0.371)
        line = [
            head + P(s * a * 0.53, 0.069, 0.064),
            head + P(s * a, -0.011, 0.098),
            head + P(s * a * 1.18, -0.092, 0.078),
            head + P(s * a * 1.43, -d * 0.627, 0.066 - d * 0.194),
            head + P(s * a * 2.07, -d, 0.092 - d * 0.943),
        ]
        plume(line, 0.011, group(f"Crest.{s}"), obsidian if i % 4 else ebony, Z)
    for i in range(10):
        a = rf(0.026, 0.077)
        line = [
            head + P(0.046 * s, 0.082, -0.013),
            head + P(s * 0.072, 0.046, -a * 0.571),
            head + P(s * 0.081, -0.003, -a),
            head + P(s * 0.066, -0.078, -a * 1.62),
        ]
        plume(line, 0.008, W, rng.choice([ivory, chalk]), X * s, 9)
    # Spectacle temples join each rim at the hinge.
    lens = head + P(s * 0.056, 0.164, -0.004)
    ring(lens, X * 0.038, Z * 0.038 + F * 0.009, 0.0026, W, gold, 37)
    arc(
        [
            lens + X * s * 0.038,
            head + P(s * 0.098, 0.124, 0.007),
            head + P(s * 0.083, 0.024, 0.014),
            head + P(s * 0.083, -0.036, -0.004),
        ],
        0.0018,
        W,
        brass,
    )
    bead(lens + X * s * 0.038, 0.004, W, gold)
    rim(
        lambda t: lens
        + 0.034 * (X * cos(t * 0.697 + 1.79) + Z * sin(t * 0.697 + 1.79) + F * 0.201),
        0.00086,
        W,
        sun,
        11,
        4,
    )
arc(
    [
        head + P(x, 0.164, z)
        for x, z in [
            (-0.019, -0.004),
            (-0.017, 0.005),
            (0, 0.008),
            (0.017, 0.005),
            (0.019, -0.004),
        ]
    ],
    0.0023,
    W,
    gold,
)
# Draped layers. The jagged hem and its lining are patterned separately.
loft(
    V(),
    [
        (0.979, 0, 0.198, 0.154),
        (1.193, 0, 0.174, 0.157),
        (1.279, 0, 0.187, 0.148),
        (1.49, 0.009, 0.208, 0.157),
        (1.601, 0, 0.228, 0.142),
        (1.66, 0, 0.187, 0.124),
        (1.734, 0, 0.072, 0.064),
    ],
    C,
    coat,
    (543, 505, 98, 167),
    31,
    49,
    0.059,
)


def skirt(t, v, r=0):
    a = tau * v
    hem = (
        0.372
        + 0.043 * cos(a)
        + 0.044 * sin(6 * a)
        + 0.024 * cos(24 * a)
        + 0.014 * sin(46 * a)
    )
    radius = (
        0.18
        + 0.149 * (1 - t)
        + 0.019 * sin(15 * a + 1.83 * t)
        + 0.012 * cos(28 * a - 0.052 * t)
        + r
    )
    return P(
        radius * sin(a),
        radius * 0.882 * cos(a) - 0.048 * (1 - t),
        hem + (1.21 - hem) * t,
    )


def drape(t, v):
    return h.mix("Pelvis", f"Skirt.{1 if sin(tau*v)>0 else -1}", 1 - ease(t / 0.85))


grid(
    32,
    164,
    lambda t, v: (
        skirt(t, v),
        drape(t, v),
        uv(412 + 127 * sin(3 * tau * v + 0.1 * sin(3 * t)), 1108 - 349 * t),
    ),
    coat,
)
for s in sides:

    def stole(t, v):
        a = s * (0.017 + 0.091 * v + 0.021 * sin(4 * t))
        return skirt(t, a, 0.016) + Z * 0.041 * (1 - t)

    grid(
        33,
        16,
        lambda t, v: (
            stole(t, v),
            drape(t, s * 0.039),
            uv(465 + 45 * v, 1040 - (t * 2 % 1) * 271),
        ),
        silk,
    )
    for j in (0, 1):
        rim(lambda t: stole(t, j), 0.0025, lambda t: drape(t, s * 0.039), silver, 38)

    def collar(t, v):
        a = pi * t
        return P(
            s * (0.024 + 0.172 * sin(a) + 0.073 * v),
            0.176 * cos(a) + 0.071 * sin(a) + 0.013 * v,
            1.211 + 0.417 * sin(a) + 0.091 * t + 0.021 * v,
        )

    grid(39, 14, lambda t, v: (collar(t, v), C, uv(466 + 42 * v, 969 - 245 * t)), silk)
    for v in (0, 1):
        rim(lambda t: collar(t, v), 0.003, C, silver, 48)
    for j in range(17):
        p = collar((j + 0.5) / 17, 0.5)
        bead(p, 0.005, C, brass)
for z in [1.175, 1.223]:
    ring(Z * z, X * 0.207, F * 0.187, 0.004, C, brass, 45)
grid(
    5,
    49,
    lambda t, v: (
        P(0.206 * sin(v * tau), 0.187 * cos(v * tau), 1.175 + t * 0.048),
        C,
        uv(372 + 85 * cos(v * tau), 462 + 41 * t),
    ),
    coat,
)
for s in sides:
    arc(
        [P(0.04 * s, 0.191, 1.171), P(0.04 * s, 0.191, 1.229), P(0, 0.192, 1.229)],
        0.005,
        C,
        brass,
    )
    arc([P(0.04 * s, 0.191, 1.171), P(0, 0.192, 1.171)], 0.005, C, brass)
for s in sides:
    upper = group(f"Arm.{s}")
    lower = group(f"Forearm.{s}")
    hand = group(f"Hand.{s}")
    a, b, c = arms[s]
    sleeve = [a, a.lerp(b, 0.411), b, b.lerp(c, 0.58), c]
    tube(
        lambda t: path(sleeve, t),
        lambda t: path([0.094, 0.097, 0.119, 0.091, 0.077], t) + 0.006 * sin(64 * t),
        lambda t: h.mix(f"Arm.{s}", f"Forearm.{s}", ease((t - 0.401) / 0.193)),
        coat,
        45,
        26,
        patch(294, 414, 51, 71),
    )
    ellipse(a, 0.103, 0.097, 0.096, upper, coat, 313, 401)
    d = (c - b).normalized()
    u = d.cross(X).normalized()
    v = d.cross(u).normalized()

    def cuff(t, x):
        a = tau * x
        return (
            c
            + d * (-0.009 - 0.084 * t)
            + (u * cos(a) + v * sin(a)) * (0.084 + 0.015 * (1 - t) + 0.005 * cos(9 * a))
            + Z * min(0, u.z * cos(a) + v.z * sin(a)) * 0.089 * (1 - t)
        )

    w = group(f"Cuff.{s}")
    grid(
        13,
        39,
        lambda t, x: (cuff(t, x), w, uv(465 + 45 * t, 1028 - 267 * (3 * x % 1))),
        silk,
    )
    for i in (0, 1):
        rim(lambda x: cuff(i, x), 0.003, w, brass, 44)
    wrist = c + P(0.046, 0.044, -0.031) if s < 0 else c + P(0.012, 0.037, -0.054)
    oval(wrist, X * 0.046, F * 0.036, Z * 0.061, slate, hand)
    for j in range(5):
        if s < 0:
            end = hinge + P(0.093 - j * 0.009, 0.041, -0.153 - j * 0.017)
            line = [
                wrist,
                hinge + P(-0.033, 0.017, -0.113 - 0.019 * j),
                hinge + P(0.019, 0.038, -0.14 - 0.019 * j),
                end,
            ]
        else:
            end = wrist + P(
                0.022 * (j - 2), 0.062 - 0.021 * j, -0.177 + 0.011 * abs(j - 2)
            )
            line = [wrist, wrist.lerp(end, 0.433) + F * 0.027, end]
        arc(line, lambda t: 0.014 * (1 - 0.874 * t), hand, slate)
        for i in range(3):
            k = V((0, 0, 1)) * 0.021 * i if s < 0 else F * 0.012 * i
            plume(
                [c + k, wrist + k, line[1] + k, end],
                0.011,
                hand,
                rng.choice([slate, ebony]),
                F if s < 0 else X,
                9,
            )
    hip, knee, ankle = legs[s]
    velvet([hip, knee], 0.052, group(f"Thigh.{s}"), coat, 401, 894)
    shin = group(f"Shin.{s}")
    foot = group(f"Boot.{s}")
    velvet(
        [knee, ankle],
        lambda t: 0.016 + 0.013 * (1 - t) ** 2 + 0.012 * t**9,
        shin,
        boot,
        523,
        1362,
        19,
        17,
    )
    for i in range(22):
        r = 0.016 + 0.013 * (1 - i / 22) ** 2 + 0.012 * (i / 22) ** 9
        ring(knee.lerp(ankle, i / 22), X * r, F * r, 0.0014, shin, umber, 12, 4)
    center = ankle - Z * 0.033
    oval(center, X * 0.041, F * 0.052, Z * 0.036, ochre, foot, 19, 12)
    for a in (-0.894, 0.061, 0.892, 3.11):
        direction = P(sin(a), cos(a), 0)
        lateral = direction.cross(Z)
        end = (
            ankle + direction * (0.198 + 0.029 * cos(a) if a < 3 else 0.099) - Z * 0.047
        )
        start = center + direction * 0.016
        velvet(
            [start, start.lerp(end, 0.49) - Z * 0.008, end],
            lambda t: 0.017 - 0.006 * t,
            foot,
            boot,
            372,
            1432,
            13,
            9,
        )
        for j in range(11):
            t = j / 11
            p = start.lerp(end, t) - Z * 0.008 * sin(pi * t)
            r = 0.017 - 0.006 * t
            ring(p, lateral * r, Z * r, 0.0015, foot, horn, 11, 4)
        arc(
            [
                end,
                end + 0.024 * direction + Z * 0.002,
                end + 0.046 * direction - Z * 0.017,
            ],
            lambda t: 0.011 * (1 - 0.983 * t),
            foot,
            tar,
            10,
        )
# Hinged calfskin binding, inked spreads and pendant water keys.
G = group("Book")
arc([hinge - Z * 0.204, hinge + Z * 0.201], 0.024, G, umber, 12, 18)
for i in range(8):
    ring(hinge + Z * (-0.192 + i * 0.054), X * 0.025, F * 0.025, 0.003, G, brass, 18)
vellum = ink("Vellum", (0.431, 0.313, 0.165))
for i in range(6):
    w = group(f"Page.{i}")
    cover = i in (0, 5)
    r = 0.007 if cover else 0.003

    def page(t, v):
        return hinge + P(
            0.261 * t,
            (i - 2.5) * 0.009 * ease(t * 4) + 0.007 * sin(t * pi),
            0.391 * (v - 0.5),
        )

    for j in sides:
        grid(
            13,
            11,
            lambda t, v: (page(t, v) + F * r * j, w, uv(305 + 113 * t, 678 - 172 * v)),
            book if cover else vellum,
            j < 0,
        )
    for j in (0, 1):
        grid(
            13,
            2,
            lambda t, v: (page(t, j) + F * r * (2 * v - 1), w, (0, 0)),
            umber if cover else chalk,
        )
    grid(
        2,
        14,
        lambda t, v: (page(1, v) + F * r * (2 * t - 1), w, (0, 0)),
        umber if cover else chalk,
    )
    if not cover:
        for j in range(15):
            width = rf(0.512, 0.812)
            rim(
                lambda t: page(
                    0.082 + t * width, 0.88 - j * 0.054 + 0.004 * sin(21 * t + j)
                )
                + F * r * 1.3,
                0.0014,
                w,
                tar,
                13,
                4,
            )
    else:
        d = 1 if i == 5 else -1
        for j in (0.042, 0.958):
            rim(lambda t: page(t, j) + F * d * r, 0.002, w, brass)
            rim(lambda t: page(j, t) + F * d * r, 0.002, w, brass)
            for v in (0.045, 0.955):
                bead(page(j, v) + F * d * r, 0.009, w, gold)
        for v in (0.173, 0.812):
            arc(
                [
                    page(0.873, v) + F * d * r,
                    page(1, v) + F * d * r,
                    page(1, v) - F * d * 0.007,
                ],
                0.012,
                w,
                brass,
            )
            bead(page(0.887, v) + F * d * 0.019, 0.005, w, gold)
K = group("Keys")
arc([keys - F * 0.049, keys, keys - 0.026 * Z], 0.011, K, brass)
ring(keys - 0.064 * Z, X * 0.054, Z * 0.054, 0.007, K, gold)
for i in range(3):
    w = group(f"Key.{i}")
    p = keys + X * 0.036 * (i - 1) - Z * 0.104
    ring(p - Z * 0.014, F * 0.018, Z * 0.021, 0.004, w, gold)
    r = 0.114 + 0.019 * i
    arc([p - Z * 0.033, p - Z * r], 0.006, w, brass)
    for j in (0.037, 0.052, r - 0.029, r):
        ring(p - Z * j, X * 0.008, F * 0.008, 0.003, w, gold, 11)
    for j in range(3):
        q = p - Z * (r - 0.009 * j)
        arc([q, q - X * (0.019 + 0.01 * (j != 1))], 0.005, w, brass, 5)
water = ink("Chapel water", (0.047, 0.236, 0.229), 0.193, 0.319, 0.472)
foam = ink("Crest light", (0.492, 0.792, 0.663), 0.177, 0.124, 0.752)
for i in range(11):
    w = group(f"Surge.{i}")
    oval(axis - Z * 0.544, X * 0.141, F * 0.181, Z * 0.143, water, w, 14, 11)
    for j in range(3):
        rad = rf(0.047, 0.092) - 0.011 * j
        height = rf(0.642, 0.947) - 0.047 * j + 0.117 * cos(i * 2.368)
        phase = rf(0, tau)
        curl = rf(0.092, 0.196)

        def helix(t):
            a = t * 5.82 + 2.094 * j + phase
            return axis + P(
                rad * cos(a) * (0.392 + t),
                rad * sin(a) * (0.392 + t) + curl * t**3,
                t * height - 0.591 - curl * t**8,
            )

        rim(helix, lambda t: 0.036 * sin(pi * t) ** 0.533 + 0.002, w, water, 18, 7)
        rim(lambda t: helix(t) + Z * 0.024, 0.003, w, foam, 18, 5)
        for k in range(4):
            bead(
                helix(0.971) + P(rf(-0.054, 0.054), rf(-0.047, 0.047), rf(0, 0.134)),
                rf(0.004, 0.013),
                w,
                foam,
            )
h.finish("Perris and the flooded aisle")
counts = (124, 46, 94, 24, 93, 83)


def pose(name, t, p, key, beat):
    frame = round(
        t * counts[("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)]
    )

    def weigh(*args):
        return beat("Attack", *(v / 94 for v in args))

    def size(label, x):
        bone = rig.pose.bones[label]
        bone.scale = (max(0.0001, x),) * 3
        bone.keyframe_insert("scale", frame=frame)

    breath = sin(p) * (name == "Idle")
    snort = beat("Idle", 0.187, 0.336, 0.419, 0.676)
    blink = beat("Idle", 0.221, 0.256, 0.271, 0.315) + beat(
        "Idle", 0.719, 0.757, 0.779, 0.821
    )
    step = sin(p) * (name == "Move")
    bob = sin(2 * p) * (name == "Move")
    tuck = weigh(2, 14, 18, 32)
    raisebeam = weigh(12, 29, 33, 49)
    thrust = weigh(32, 47, 51, 68)
    clang = weigh(43, 51, 53, 63)
    settle = weigh(55, 68, 72, 94)
    rattle = weigh(46, 53, 59, 66) * sin(p * 8)
    wound = beat("Hit", 0, 0.231, 0.266, 0.764)
    sag = beat("Hit", 0.293, 0.618, 0.681, 1)
    nod = beat("Victory", 0, 0.213, 0.272, 0.55)
    feast = beat("Victory", 0.137, 0.46, 0.661, 0.948)
    bark = beat("Victory", 0.356, 0.484, 0.582, 0.763)
    slump = beat("Yield", 0, 0.411)
    kneel = beat("Yield", 0.324, 0.878)
    swing = (
        0.079 * breath
        + 0.167 * step
        + 0.138 * tuck
        - 0.191 * raisebeam
        + 0.251 * thrust
        - 0.238 * settle
        + 0.041 * rattle
        - 0.295 * wound
        + 0.146 * sag
        + 0.126 * nod
        - 0.194 * feast
        + 0.146 * slump
        - 0.135 * kneel
    )
    shift = P(
        0.033 * step
        + 0.021 * tuck
        - 0.048 * thrust
        + 0.082 * wound
        - 0.037 * feast
        + 0.053 * kneel,
        0.011 * breath
        - 0.031 * tuck
        + 0.112 * thrust
        - 0.046 * settle
        - 0.103 * wound
        - 0.039 * slump
        - 0.037 * kneel,
        -0.013 * snort
        - 0.024 * abs(step)
        - 0.052 * tuck
        - 0.061 * thrust
        - 0.028 * settle
        - 0.051 * sag
        - 0.046 * nod
        - 0.072 * slump
        - 0.103 * kneel,
    )
    turn = Q(
        Z,
        0.077 * step
        - 0.094 * tuck
        + 0.149 * thrust
        - 0.136 * wound
        + 0.132 * feast
        - 0.093 * slump,
    )
    spine = Q(
        X,
        0.023 * breath
        + 0.046 * snort
        + 0.039 * bob
        + 0.088 * tuck
        - 0.146 * raisebeam
        + 0.174 * thrust
        - 0.038 * settle
        - 0.191 * wound
        + 0.177 * sag
        + 0.143 * nod
        - 0.154 * feast
        + 0.116 * slump
        + 0.196 * kneel,
    ) @ Q(
        Z,
        -0.168 * step
        - 0.155 * tuck
        + 0.231 * thrust
        - 0.177 * settle
        - 0.161 * wound
        + 0.203 * feast
        + 0.172 * kneel,
    )
    headq = (
        Q(
            Z,
            0.149 * breath
            - 0.212 * snort
            + 0.077 * step
            + 0.118 * tuck
            - 0.238 * raisebeam
            - 0.264 * thrust
            + 0.19 * settle
            + 0.218 * wound
            - 0.164 * feast
            + 0.208 * kneel,
        )
        @ Q(
            X,
            0.059 * breath
            + 0.17 * snort
            + 0.044 * bob
            + 0.117 * tuck
            + 0.174 * raisebeam
            - 0.119 * thrust
            + 0.071 * settle
            + 0.021 * rattle
            - 0.227 * wound
            + 0.262 * sag
            + 0.199 * nod
            - 0.187 * bark
            + 0.174 * slump
            + 0.152 * kneel,
        )
        @ Q(
            Y,
            0.081 * snort
            - 0.083 * step
            + 0.114 * raisebeam
            - 0.131 * clang
            + 0.263 * wound
            - 0.134 * feast
            + 0.129 * slump,
        )
    )
    key("Root")
    key("Pelvis", turn, shift)
    key("Chest", spine)
    key("Head", headq)
    key(
        "Jaw",
        Q(
            X,
            0.033 * breath
            + 0.073 * snort
            + 0.042 * bob
            + 0.134 * clang
            + 0.159 * wound
            + 0.314 * bark * (1 + 0.591 * sin(10 * p))
            + 0.073 * slump,
        ),
    )
    for s in sides:
        key(
            f"Crest.{s}",
            Q(X, swing * 0.561)
            @ Q(
                Y,
                s
                * (
                    0.086 * snort
                    + 0.14 * bob
                    + 0.292 * clang
                    - 0.168 * settle
                    + 0.239 * wound
                    + 0.267 * bark
                    - 0.117 * kneel
                ),
            ),
        )
        key(
            f"Lid.{s}",
            shift=-Z * 0.017 * (blink + 0.83 * wound + 0.65 * clang + 0.87 * slump),
        )
        a, b, c = legs[s]
        phase = (t + 0.5 * (s < 0)) % 1
        v = min(1, phase / 0.421)
        stride = (
            0.129
            * (2 * ease(v) - 1 if phase < 0.421 else 1 - 2 * (phase - 0.421) / 0.579)
            * (name == "Move")
        )
        lift = (
            0.097 * sin(pi * v) * (name == "Move")
            + 0.127 * wound * (s < 0)
            + 0.086 * nod * (s > 0)
        )
        target = c + P(
            0.087 * s * kneel,
            stride - 0.099 * slump * (s < 0) - 0.099 * wound * (s < 0),
            lift,
        )
        u, v, slide = solve(
            a, b, c, axis + shift + turn @ (a - axis), target, P(0.153 * s, 1, 0)
        )
        key(f"Thigh.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Shin.{s}", u.inverted() @ v)
        key(f"Boot.{s}", v.inverted() @ Q(X, 0.781 * lift))
        key(
            f"Skirt.{s}",
            Q(
                X,
                -0.711 * max(0, stride)
                - 0.771 * lift
                - 0.114 * thrust
                - 0.118 * slump
                - 0.071 * kneel,
            )
            @ Q(Y, -s * (0.083 * thrust + 0.177 * kneel)),
        )
        a, b, c = arms[s]
        if s < 0:
            u = Q(
                Y,
                0.096 * step
                + 0.201 * raisebeam
                - 0.14 * thrust
                + 0.257 * wound
                + 0.143 * feast
                + 0.181 * kneel,
            ) @ Q(
                X,
                0.046 * breath
                + 0.174 * step
                + 0.213 * tuck
                - 0.623 * raisebeam
                - 0.823 * thrust
                - 0.667 * feast
                + 0.132 * kneel,
            )
            v = Q(
                X,
                -0.063 * breath
                - 0.122 * step
                - 0.181 * tuck
                + 0.171 * raisebeam
                + 0.702 * thrust
                + 0.062 * rattle
                - 0.372 * wound
                - 0.14 * feast
                + 0.54 * slump,
            )
            hand = Q(
                X,
                0.071 * breath
                + 0.091 * step
                - 0.44 * raisebeam
                + 0.37 * thrust
                + 0.082 * rattle
                + 0.32 * wound
                - 0.48 * feast
                + 0.54 * kneel,
            ) @ Q(
                Z,
                -0.177
                + 0.19 * step
                + 0.236 * raisebeam
                + 0.166 * thrust
                - 0.25 * feast,
            )
            key("Book")
            for j in range(6):
                flip = weigh(15 + 3 * (5 - j), 29 + 3 * (5 - j), 54 + j, 74 + j)
                key(f"Page.{j}", Q(Z, -(0.494 * j) * (flip + 0.711 * feast)))
        else:
            u = Q(
                Y,
                -0.057 * breath
                + 0.084 * step
                - 0.17 * tuck
                - 0.51 * raisebeam
                - 0.823 * thrust
                - 0.436 * wound
                - 0.58 * feast
                - 0.342 * kneel,
            ) @ Q(
                X,
                0.047 * breath
                - 0.296 * step
                - 0.361 * tuck
                - 0.61 * raisebeam
                - 1.41 * thrust
                + 0.116 * settle
                - 0.502 * wound
                - 0.216 * nod
                + 0.181 * slump,
            )
            v = Q(
                X,
                0.031 * breath
                - 0.168 * snort
                + 0.118 * step
                - 0.684 * tuck
                - 0.713 * raisebeam
                + 0.264 * thrust
                - 0.464 * wound
                - 0.874 * nod
                - 0.53 * feast
                + 0.081 * kneel,
            )
            hand = (
                turn
                @ spine
                @ u
                @ v
                @ Q(Y, 0.482 * swing)
                @ Q(X, 0.327 * thrust - 0.417 * nod + 0.237 * slump)
            )
        key(f"Arm.{s}", u)
        key(f"Forearm.{s}", v)
        key(f"Hand.{s}", (turn @ spine @ u @ v).inverted() @ hand)
        key(f"Grip.{s}")
        key(f"Cuff.{s}", Q(X, swing * 0.16))
    key("Keys", (turn @ spine).inverted() @ Q(X, -0.944 * swing - 0.333 * kneel))
    for i in range(3):
        key(
            f"Key.{i}",
            Q(X, swing * (0.251 + 0.147 * i) + 0.072 * rattle)
            @ Q(Y, 0.119 * (1 - i) + 0.359 * swing),
        )
    for i in range(11):
        delay = abs(i - 5)
        label = f"Surge.{i}"
        show = weigh(34 + delay, 49 + delay, 53 + delay, 63 + delay)
        point = P((i - 5) * 0.119, 2.23 - 0.041 * delay, 0.69 - 0.319 * (1 - show))
        key(
            label,
            turn.inverted() @ Q(Z, 1.827 * show),
            turn.inverted() @ (point - axis - shift) if show else V(),
        )
        size(label, show)


bake(rig, counts, pose)
