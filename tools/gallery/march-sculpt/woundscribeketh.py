"""Wound-Scribe Keth • Scar index. Blender 4.3 -- model.glb."""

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
    "Wound-Scribe Keth", bpy.data.armatures.new("Dunmire")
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
rng = random.Random(5110)
rand = rng.uniform


# Registration points in the 550 × 367 study used for build-keth.py.
def pt(x, y, d=0):
    warp = (
        9
        + 22 * sin((x - 63) / 76)
        + 0.193 * (y - 147)
        + 17 * sin((x - 43) / 48 + (y - 97) / 55)
    )
    return V(((x - 275) / 211, (warp + d) / 211, (397 - y) / 211))


root = pt(265, 224)
chest = pt(256, 168)
head = pt(271, 99)
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.191 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    a = pt(267 + s * 71, 99, 12)
    k = pt(267 + s * 146, 153, 21)
    h = pt(267 + s * 195, 231, 31)
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h - 0.184 * Z, "Root")
    for i in range(2):
        a = pt(262 + (135 - 31 * i) * s, 208 - 31 * i, 51)
        k = V(((0.601 + 0.143 * i) * s, 0.494 - 0.573 * i, 0.607))
        h = V(((0.843 - 0.165 * i) * s, 0.553 - 1.014 * i, 0.039))
        legs[s, i] = a, k, h
        joint(f"Leg.{s}.{i}", a, k, "Root")
        joint(f"Shin.{s}.{i}", k, h, f"Leg.{s}.{i}")
        joint(f"Foot.{s}.{i}", h, h + 0.129 * F, f"Shin.{s}.{i}")
leaves = [
    ((151, 65), (185, 49), (149, 109), (236, 141)),
    ((342, 83), (388, 124), (278, 194), (391, 158)),
    ((123, 216), (153, 182), (189, 269), (243, 214)),
    ((352, 211), (405, 214), (335, 253), (405, 296)),
]
for i, (a, b, c, d) in enumerate(leaves):
    n = f"Page.{i}"
    joint(n, pt(*a, -7), pt(*b, -7), "Chest")
    joint(f"Scar.{i}", pt(*a, -7), pt(*b, -7), n)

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


def wood():
    m = finish("Archive bone", (0.119, 0.086, 0.067))
    m.use_nodes = True
    t = m.node_tree
    bs = t.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.719
    im = bpy.data.images.new("Strata", width=512, height=1024)
    y, x = np.mgrid[:1024, :512] / 512
    r = np.random.default_rng(5101)
    h = np.zeros(x.shape)
    for i in [1, 2, 4, 8, 16]:
        h += 0.029 * np.repeat(
            np.repeat(r.normal(size=(1024 // (i * 4), 512 // i)), i * 4, axis=0),
            i,
            axis=1,
        )
    x = (
        x
        + 0.018 * np.sin(y * 15)
        + 0.007 * np.cos(y * 43 + x * 9)
        + 0.011 * np.sin(28 * x + y * 4)
    )
    h += (
        0.284
        + 0.058 * np.sin(61 * x)
        + 0.043 * np.sin(241 * x)
        + 0.023 * np.cos(431 * x + 7 * y)
    )
    rgba = np.ones((1024, 512, 4), np.float32)
    rgba[:, :, :3] = np.clip(h[:, :, None] * (0.981, 0.849, 0.806), 0.059, 1)
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = im
    t.links.new(tex.outputs[0], bs.inputs["Base Color"])
    return m


panel = mesh.front = wood()
quill = finish("Steel thorn", (0.019, 0.017, 0.019), 0.621, 0.343)
paper = finish("Pain ledger", (0.392, 0.329, 0.279), 0.144, 0.623)
pale = finish("Pressure mark", (0.257, 0.217, 0.191), 0.133, 0.731)
bark = finish("Binding cord", (0.053, 0.044, 0.041), 0.323, 0.577)
vein = finish("Dry vein", (0.106, 0.079, 0.064), 0.29, 0.566)
scar = finish("Scar", (0.201, 0.103, 0.086), 0.261, 0.516)
edge = finish("Scar rim", (0.391, 0.276, 0.228), 0.348, 0.419)
C = group("Chest")
H = group("Head")
R = group("Root")


def cord(a, b, r, w, ribs=5, m=panel):
    d = b - a
    u = d.orthogonal().normalized()
    v = d.normalized().cross(u)
    mid = a.lerp(b, 0.5) + rand(-0.029, 0.036) * X + rand(-0.053, 0.039) * Y + 0.021 * Z
    line = lambda t: path([a, mid, b], t)
    tube(
        line,
        lambda t: r * (1.131 - 0.391 * sin(pi * t)),
        w,
        m,
        22,
        10,
        lambda t, v: (v, t),
    )
    for j in range(ribs):

        def streak(t):
            x = tau * j / ribs + 0.61 * sin(5 * t + j)
            return line(t) + r * (1.087 - 0.39 * sin(pi * t)) * (
                cos(x) * u + sin(x) * v
            )

        tube(
            streak,
            lambda t: r * (0.183 + 0.061 * sin(13 * t)),
            w,
            vein if j % 2 else edge,
            18,
            5,
        )


# Interlocking ribs form open windows, with a second row of deeper arches.
routes = [
    [
        (27, 289),
        (67, 196),
        (118, 87),
        (158, 53),
        (212, 61),
        (267, 84),
        (296, 71),
        (348, 83),
        (399, 135),
        (437, 182),
        (459, 237),
        (482, 314),
    ],
    [
        (26, 286),
        (101, 222),
        (163, 169),
        (226, 161),
        (276, 182),
        (319, 227),
        (368, 281),
        (407, 308),
        (478, 317),
    ],
    [
        (110, 91),
        (96, 154),
        (106, 207),
        (139, 242),
        (193, 274),
        (237, 219),
        (292, 167),
        (346, 94),
    ],
    [
        (159, 51),
        (149, 109),
        (172, 171),
        (219, 195),
        (239, 220),
        (275, 293),
        (308, 246),
        (350, 196),
        (408, 215),
        (459, 243),
    ],
    [
        (141, 133),
        (178, 113),
        (224, 143),
        (267, 83),
        (291, 167),
        (356, 201),
        (392, 153),
        (435, 179),
    ],
    [(276, 295), (319, 256), (369, 281), (421, 253), (479, 317)],
]


def attach(x, y):
    if 214 < x < 321 and y < 155:
        return mix("Chest", "Head", ease((151 - y) / 46))
    return C


for j, line in enumerate(routes):
    for i, (p, q) in enumerate(zip(line, line[1:])):
        a = pt(*p)
        b = pt(*q)
        w = attach(*p)
        v = attach(*q)

        def bind(t):
            return tuple(
                (n, (1 - t) * dict(w).get(n, 0) + t * dict(v).get(n, 0))
                for n in ("Chest", "Head")
            )

        cord(a, b, 0.037 if j < 2 else 0.024, bind)
        oval(a, 0.051 * X, 0.043 * Y, 0.046 * Z, panel, w)
        if j in [0, 1, 4]:
            q1 = a + 0.087 * Y
            cord(q1, b + 0.076 * Y, 0.019, bind, 3)
            cord(a, q1, 0.023, w, 3)
            cord(a.lerp(b, 0.46), b + 0.076 * Y, 0.014, v, 2)
    oval(pt(*line[-1]), 0.044 * X, 0.046 * Y, 0.039 * Z, panel, attach(*line[-1]))
for i, (a, b, c, d) in enumerate(leaves):
    cord(pt(*a, -7), pt(*b, -7), 0.036, C)
    for q in [a, b]:
        near = min(
            [p for row in routes for p in row],
            key=lambda p: (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2,
        )
        cord(pt(*q, -7), pt(*near), 0.029, C)

# Four stitched, folded sheets. Thin inner edges show between the scored
# front and a pale blind impression under the reverse.
for i, (a, b, c, d) in enumerate(leaves):
    n = f"Page.{i}"
    w = group(n)

    def sheet(t, v, layer=0):
        u = pt(*a, -9).lerp(pt(*b, -9), v)
        z = pt(*c, -14).lerp(pt(*d, -14), v)
        p = u.lerp(z, t)
        p += F * (
            0.053 * sin(t * pi)
            + 0.046 * sin(pi * v) * sin(t * pi * 0.744)
            + 0.021 * v * sin(t * tau)
            + layer
        )
        p += (u - pt(*a, -9) - (pt(*b, -9) - pt(*a, -9)) * 0.5) * (0.616 * sin(pi * t))
        return p + Z * 0.006 * sin(v * 29) * t**7

    for layer in [-1, 1]:
        grid(
            29,
            32,
            lambda t, v: (sheet(t, v, 0.006 * layer), w, (v, t)),
            paper if layer > 0 else pale,
            layer < 0,
        )
    for bdr in (0, 1):
        for switch in (True, False):

            def edgepath(x):
                return sheet(bdr, x) if switch else sheet(x, bdr)

            tube(edgepath, 0.012 if switch and bdr == 0 else 0.007, w, vein, 34, 7)
    for j in range(9):
        v = (j + 0.5) / 9
        p = sheet(0, v)
        q = sheet(0.073, v)
        arc(
            [
                p + 0.031 * Y + 0.017 * Z,
                p + 0.033 * Z + 0.033 * F,
                q + 0.014 * F,
                q - 0.019 * F,
            ],
            0.004,
            C,
            bark,
            8,
            6,
        )
        bead(q + 0.014 * F, 0.007, w, quill)
    for j in range(6):
        t = 0.191 + 0.103 * j
        x0 = rand(0.087, 0.173)
        x1 = rand(0.811, 0.917)

        def mark(x):
            return sheet(t + 0.01 * cos(41 * x), x0 + x * (x1 - x0))

        tube(
            lambda x: mark(x) + 0.009 * F, lambda x: 0.004 * sin(pi * x), w, scar, 27, 6
        )
        tube(
            lambda x: mark(x) + 0.007 * Y,
            lambda x: 0.0023 * sin(pi * x),
            w,
            paper,
            23,
            5,
        )
        for k in range(9):
            x = (k + 0.5) / 9
            p = mark(x)
            arc(
                [
                    p + 0.008 * F - 0.007 * Z,
                    p + 0.012 * F + 0.003 * X,
                    p + 0.014 * Z + 0.008 * F,
                ],
                0.0019,
                w,
                edge,
                4,
                4,
            )
    # A single sharpened stylus rests in a roll under the bound edge.
    p = sheet(0, 0.431)
    s = group(f"Scar.{i}")
    q = sheet(0.284, 0.47) + 0.054 * Y
    arc([p - 0.026 * F, q], lambda t: 0.026 - 0.021 * t, s, vein, 13, 8)
    arc(
        [q - 0.036 * Z, q, q - 0.314 * Z + 0.081 * Y],
        lambda t: 0.019 * (1 - t),
        s,
        quill,
        16,
        8,
    )

spines = [
    ((90, 137), (73, 118)),
    ((113, 81), (121, 14)),
    ((145, 55), (172, 19)),
    ((169, 47), (225, 8)),
    ((206, 57), (277, 27)),
    ((249, 77), (283, 39)),
    ((283, 67), (297, 53)),
    ((309, 73), (373, 43)),
    ((339, 83), (399, 72)),
    ((376, 115), (407, 104)),
    ((414, 154), (454, 147)),
    ((435, 183), (499, 207)),
    ((453, 239), (529, 282)),
    ((464, 285), (528, 320)),
    ((438, 312), (502, 350)),
    ((393, 302), (443, 350)),
    ((364, 282), (404, 333)),
    ((275, 294), (270, 318)),
    ((141, 254), (160, 297)),
    ((117, 211), (96, 245)),
    ((77, 175), (45, 151)),
    ((58, 204), (28, 174)),
    ((46, 237), (25, 208)),
]
# Roots are pressed into the nearest rib. The longest spurs curve away
# from the crossing as secondary points grow around their fat collars.
for i, (a, b) in enumerate(spines):
    points = [
        (pt(*p).lerp(pt(*q), j / 6), p)
        for row in routes
        for p, q in zip(row, row[1:])
        for j in range(7)
    ]
    p, k = min(points, key=lambda v: (v[0] - pt(*a)).length)
    w = attach(*k)
    q = pt(*b, (-1) ** i * (16 + i % 4 * 5))
    d = (q - p).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)
    oval(p, 0.046 * X, 0.039 * Y, 0.047 * Z, panel, w)
    arc(
        [p, p.lerp(q, 0.147) + 0.012 * Y, p.lerp(q, 0.494)],
        lambda t: 0.037 * (1.027 - t),
        w,
        panel,
        13,
        8,
    )
    arc(
        [p, p.lerp(q, 0.271) + 0.01 * Y, p.lerp(q, 0.671) + 0.013 * Z, q],
        lambda t: 0.023 * (1 - t),
        w,
        quill,
        19,
        8,
    )
    ring(p + d * 0.043, 0.029 * u, 0.029 * v, 0.004, w, edge, 15)
for (s, i), (a, k, h) in legs.items():
    for n, p, q in [(f"Leg.{s}.{i}", a, k), (f"Shin.{s}.{i}", k, h)]:
        w = group(n)
        cord(p, q, 0.031, w, 4)
        oval(p, 0.046 * X, 0.041 * Y, 0.047 * Z, panel, w)
    near = min([pt(*p) for row in routes for p in row], key=lambda p: (a - p).length)
    cord(near, a, 0.033, R)
    w = group(f"Foot.{s}.{i}")
    oval(h, 0.043 * X, 0.047 * Y, 0.039 * Z, vein, w, 16, 12)
    for j in range(3):
        q = h + (0.054 * (j - 1)) * X + (0.163 - 0.04 * abs(j - 1)) * F
        arc(
            [h, h.lerp(q, 0.5) + 0.033 * Z, q - 0.037 * Z],
            lambda t: 0.024 * (1 - t),
            w,
            quill,
            13,
            7,
        )

for s, (a, k, h) in arms.items():
    for n, p, q in [(f"Arm.{s}", a, k), (f"Forearm.{s}", k, h)]:
        w = group(n)
        cord(p, q, 0.051, w, 6)
        oval(p, 0.054 * X, 0.061 * Y, 0.064 * Z, panel, w)
    w = group(f"Hand.{s}")
    oval(h, 0.061 * X, 0.047 * Y, 0.054 * Z, panel, w)
    for j in range(4):
        q = h + (0.117 + 0.037 * j) * s * X + 0.091 * j * F - 0.336 * Z
        arc(
            [h, h.lerp(q, 0.474) + 0.012 * Z, q],
            lambda t: 0.028 * (1 - t),
            w,
            quill,
            14,
            8,
        )
        arc([h, h.lerp(q, 0.571)], lambda t: 0.038 * (1 - t), w, panel, 8)

mesh.finish("Historian of what hurt")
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
            0.017 * breath + 0.061 * step * cos(p) + 0.053 * hit - 0.077 * inhale,
            -0.033 * breath + 0.149 * inhale - 0.389 * vent + 0.173 * hit,
            -0.033
            + 0.024 * cos(p)
            - 0.041 * step
            - 0.055 * inhale
            - 0.076 * vent
            - 0.077 * hit
            - 0.131 * kneel,
        )
    )
    key("Root", Q(), offset)
    turn = Q(
        Y,
        0.059 * breath
        + 0.066 * step * cos(p)
        - 0.084 * inhale
        + 0.103 * vent
        - 0.119 * hit
        + 0.021 * trace,
    ) @ Q(
        X,
        0.041 * cos(p)
        + 0.067 * step
        - 0.153 * inhale
        + 0.237 * vent
        - 0.131 * hit
        - 0.093 * trace
        + 0.179 * bow,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            X,
            0.051 * breath
            + 0.091 * step
            + 0.217 * inhale
            - 0.136 * vent
            + 0.131 * hit
            - 0.123 * trace
            + 0.116 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        rise = cue(9 + s * 5, 29 + s * 7, 39 + s * 4, 49)
        hand = Q(
            Y,
            -s * (0.119 + 0.067 * breath + 0.196 * rise - 0.296 * vent + 0.196 * trace),
        ) @ Q(
            X,
            -0.107
            + 0.104 * breath
            - 0.134 * step * sin(p)
            - 0.487 * rise
            - 1.071 * vent
            - 0.377 * hit
            - 0.262 * kneel
            - 0.551 * trace,
        )
        disp = V(
            (
                s
                * (
                    0.017 * breath
                    - 0.071 * step
                    - 0.135 * rise
                    - 0.367 * vent
                    - 0.041 * hit
                    - 0.067 * trace
                ),
                -0.041 * breath
                + 0.193 * step * cos(p) * s
                - 0.221 * rise
                - 0.673 * vent
                + 0.091 * hit
                - 0.133 * kneel,
                0.021 * breath
                + 0.053 * step
                + 0.329 * rise
                + 0.094 * vent
                + 0.121 * hit
                - 0.053 * back
                + 0.327 * trace
                - 0.073 * kneel,
            )
        )
        d = h + disp - start
        target = (
            h
            + disp
            - d.normalized()
            * max(0, d.length - (a - k).length - (h - k).length + 0.002)
        )
        top, bottom, slide = solve(
            a, k, h, start, target, s * 0.821 * X + 0.41 * Y + 0.747 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", hand, target - h)
    for (s, i), (a, k, h) in legs.items():
        phase = p + pi * ((s < 0) != i)
        to = (
            h
            + 0.207 * step * cos(phase) * F
            + 0.159 * step * max(0, sin(phase)) ** 2 * Z
        )
        u, v, shift = solve(a, k, h, a + offset, to, (1 - 2 * i) * Y + s * 0.671 * X)
        key(f"Leg.{s}.{i}", u, shift)
        key(f"Shin.{s}.{i}", u.inverted() @ v)
        key(f"Foot.{s}.{i}", v.inverted())
    for i, (a, b, c, d) in enumerate(leaves):
        axis = (pt(*b) - pt(*a)).normalized()
        fan = cue(1 + i * 8, 21 + i * 8, 34 + i * 4, 66 + i * 4)
        key(
            f"Page.{i}",
            Q(
                axis,
                -0.074
                - 0.066 * cos(2 * p - i * 0.77)
                - 0.139 * step
                - 0.337 * fan
                - 0.197 * vent
                - 0.183 * hit
                - 0.298 * trace
                + 0.063 * bow,
            ),
        )
        key(
            f"Scar.{i}",
            Q(
                axis,
                0.068 * sin(p + i)
                - 0.123 * step
                + 0.124 * inhale
                - 0.737 * vent
                + 0.167 * hit
                + 0.13 * trace,
            ),
        )


bake(rig, tuple(counts.values()), pose)
