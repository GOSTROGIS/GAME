"""Halon Breck, Clerk of Impressions. Blender 4.3, -- model.glb.

A pine marten studies a stolen wax seal, exposing the thimbles sewn
into his cuffs. His brush counterbalances the lunge to mark the thief.
"""

import sys, bpy, random
from pathlib import Path
from math import pi, tau, cos, sin, sqrt, exp, atan2

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material, finish
from measured import paint, uv

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rig = bpy.data.objects.new("Breck", bpy.data.armatures.new("Impressions"))
scene.collection.objects.link(rig)
body = bpy.data.objects.new("Clerk", bpy.data.meshes.new("Pine marten"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Writ", "ARMATURE").object = rig
brush = portrait(rig)
rng = random.Random(10643)
toward = -Y
right = X
front = paint(
    "Discharge",
    Path(__file__).resolve().parents[3] / "site/factions/pelt_court/halon_breck.png",
)
shader = front.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.846
shader.inputs["Specular IOR Level"].default_value = 0.149


def pt(x, y, z):
    return x * right + y * toward + z * Z


def smooth(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def at(t, rows):
    i = min(len(rows) - 2, int(t * (len(rows) - 1)))
    f = t * (len(rows) - 1) - i
    return tuple(x + (y - x) * f for x, y in zip(rows[i], rows[i + 1]))


def patch(name, fn, n, m, mat, texture):
    obj = brush.grid(name, fn, n, m, mat)
    uv(
        obj,
        lambda i: (
            texture(i % (n + 1) / n, (i // (n + 1)) / m)[0] / 683,
            1 - texture(i % (n + 1) / n, (i // (n + 1)) / m)[1] / 1024,
        ),
    )
    return obj


def tube(fn, r, mat, n=16):
    radius = r if callable(r) else lambda t: r
    if max(radius(0), radius(0.5), radius(1)) > 0.0043:
        brush.tube("Binding", fn, radius, mat, n)
        return
    # Four facets suffice for the coarse hair and fine goldwork threads.
    frames = []
    for i in range(n + 1):
        t = i / n
        d = (fn(t + 0.0001) - fn(t - 0.0001)).normalized()
        x = d.orthogonal().normalized() if not i else prev.rotation_difference(d) @ x
        frames.append((x, x.cross(d)))
        prev = d

    def binding(u, v):
        x, y = frames[round(u * n)]
        return fn(u) + radius(u) * (x * cos(tau * v) + y * sin(tau * v))

    brush.grid("Thread", binding, n, 4, mat)


def oval(p, x, y, z, mat, n=12):
    return brush.grid(
        "Form",
        lambda u, v: p
        + sin(pi * v) * (x * cos(tau * u) + y * sin(tau * u))
        + z * cos(pi * v),
        n,
        n // 2,
        mat,
    )


def bead(p, r, mat):
    oval(p, r * X, r * Y, r * Z, mat, 8)


def ring(p, x, y, r, mat, n=30):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, mat, n)


def arc(a, b, r, direction=right):
    axis = (b - a).normalized()
    x = axis.cross(direction).normalized()
    y = x.cross(axis)

    def shape(u, v):
        q = v * tau
        return a.lerp(b, u) + (x * cos(q) + y * sin(q)) * r(u, v)

    return shape


def wave(rows, t):
    f = min(len(rows) - 2, max(0, int(t * (len(rows) - 1))))
    u = t * (len(rows) - 1) - f
    a, b, c, d = [rows[min(len(rows) - 1, max(0, i))] for i in range(f - 1, f + 3)]
    return b.lerp(c, smooth(u)) + 0.5 * u * (1 - u) * ((c - a) * (1 - u) - (d - b) * u)


def pigment(name, color, rough=0.63, metal=0):
    mat = material(name, color)
    mat.metallic = metal
    mat.roughness = rough
    return mat


ivory = pigment("Old ivory", (0.314, 0.209, 0.128))
deep = pigment("Abyss", (0.0017, 0.0011, 0.0007))
iris = pigment("Topaz", (0.058, 0.024, 0.007), 0.214)
shine = pigment("Tear", (0.536, 0.437, 0.301), 0.211)
gold = pigment("Filigree", (0.331, 0.167, 0.046), 0.411, 0.608)
brass = pigment("Lacquer", (0.139, 0.061, 0.019), 0.426, 0.616)
cloth = pigment("Habit", (0.019, 0.023, 0.012))
red = pigment("Carmine", (0.217, 0.019, 0.01))
scarlet = pigment("Cord", (0.099, 0.009, 0.006))
copper = pigment("Blood", (0.493, 0.185, 0.062))
brocade = pigment("Chasuble", (0.073, 0.012, 0.006))
thread = pigment("Orphrey", (0.216, 0.117, 0.046))
leather = pigment("Hide", (0.052, 0.023, 0.013))
fur = [
    pigment("Seal brown " + str(i), (0.039 * k, 0.021 * k, 0.012 * k))
    for i, k in enumerate([0.146, 0.237, 0.453, 0.781, 1.137, 1.779])
]
beard = [
    pigment("Tobacco " + str(i), (0.121 * k, 0.068 * k, 0.041 * k))
    for i, k in enumerate([0.213, 0.419, 0.721, 1, 1.55, 2.39])
]
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def place(name, a, b, parent=None):
    bone = bones.new(name)
    bone.head = a
    bone.tail = b
    if parent:
        bone.parent = bones[parent]


hip = pt(0, 0, 1.006)
neck = pt(0, 0.008, 1.476)
skull = pt(0, 0.054, 1.633)
seal = pt(-0.164, 0.324, 1.636)
paper = pt(0.123, 0.267, 1.166)
place("Root", hip - Z * 0.1, hip)
place("Spine", hip, neck, "Root")
place("Head", neck, skull, "Spine")
place("Jaw", skull + pt(0, 0.081, -0.026), skull + pt(0, 0.173, -0.056), "Head")
arms = {}
legs = {}
for i in (-1, 1):
    s = str(i)
    p = skull + pt(0.083 * i, -0.009, 0.052)
    place("Ear." + s, p, p + pt(i * 0.031, 0, 0.066), "Head")
    p = skull + pt(i * 0.048, 0.116, 0.014)
    place("Lid." + s, p, p - 0.031 * Z, "Head")
    p = skull + pt(i * 0.033, 0.14, -0.037)
    place("Whisker." + s, p, p + X * i * 0.097, "Head")
    a = pt(0.153 * i, 0.003, 1.397)
    e = pt(-0.294, 0.143, 1.164) if i < 0 else pt(0.281, 0.051, 1.106)
    h = pt(-0.271, 0.282, 1.554) if i < 0 else pt(0.194, 0.299, 1.161)
    arms[s] = a, e, h
    place("Arm." + s, a, e, "Spine")
    place("Forearm." + s, e, h, "Arm." + s)
    place("Hand." + s, h, h - X * i * 0.074, "Forearm." + s)
    place("Cuff." + s, h.lerp(e, 0.224), h.lerp(e, 0.224) - Z * 0.226, "Forearm." + s)
    b = hip + pt(i * 0.094, 0, 0)
    k = pt(i * 0.167, 0.168, 0.547)
    f = pt(i * 0.184, 0.031 if i < 0 else -0.063, 0.076)
    legs[s] = b, k, f
    place("Thigh." + s, b, k, "Root")
    place("Shin." + s, k, f, "Thigh." + s)
    place("Paw." + s, f, f + toward * 0.113 - 0.067 * Z, "Shin." + s)
place("Wax", seal, seal + Z * 0.036, "Hand.-1")
place("Roll", paper, paper + Z * 0.113, "Hand.1")
place("Bag", pt(0.151, 0.167, 1.117), pt(0.228, 0.174, 0.847), "Spine")
place("Tassel", pt(-0.039, 0.166, 1.159), pt(-0.081, 0.233, 0.792), "Spine")
tail = [
    pt(*xyz)
    for xyz in [
        (0, -0.086, 0.922),
        (-0.123, -0.304, 0.809),
        (-0.319, -0.442, 0.647),
        (-0.477, -0.453, 0.444),
        (-0.535, -0.341, 0.266),
        (-0.523, -0.197, 0.163),
        (-0.456, -0.08, 0.128),
    ]
]
for j in range(6):
    place(f"Brush.{j}", tail[j], tail[j + 1], f"Brush.{j-1}" if j else "Root")
for j in range(8):
    a = (j + 0.5) * tau / 8
    p = pt(0.174 * sin(a), 0.144 * cos(a), 1.119)
    place(f"Skirt.{j}", p, p - Z * 0.955, "Root")
bpy.ops.object.mode_set(mode="OBJECT")


def ridge(fn, r, mat, n=13):
    tube(fn, lambda t: r * (0.127 + 0.873 * sin(pi * t)), mat, n)


def taper(fn, r, mat, n=13):
    tube(fn, lambda t: r * (1 - 0.963 * t), mat, n)


pieces = []


def zone(o, weights):
    for j, g in enumerate(o.vertex_groups):
        if j == 0:
            g.remove(list(range(len(o.data.vertices))))
    groups = {g.name: g for g in o.vertex_groups}
    for row, mix in weights:
        for name, value in mix.items():
            if value <= 0.000001:
                continue
            if name not in groups:
                groups[name] = o.vertex_groups.new(name=name)
            groups[name].add(row, value, "REPLACE")
    pieces.append(o)


brush.bone = "Head"


def profile(u, v):
    # Cross sections from occiput to rhinarium. Sink sockets into
    # the tapering wedge while retaining the high bridge of a marten.
    a = tau * v
    w, d, h, z = at(
        u,
        [
            (0.001, -0.107, 0.002, 0.004),
            (0.074, -0.085, 0.079, 0.003),
            (0.106, -0.052, 0.101, 0.003),
            (0.117, -0.014, 0.109, 0.006),
            (0.114, 0.034, 0.104, 0.005),
            (0.095, 0.074, 0.091, 0.001),
            (0.072, 0.104, 0.067, -0.007),
            (0.056, 0.125, 0.044, -0.02),
            (0.046, 0.151, 0.031, -0.032),
            (0.035, 0.172, 0.022, -0.034),
            (0.013, 0.183, 0.013, -0.032),
        ],
    )
    x = w * sin(a)
    z += h * cos(a)
    socket = 0.011 * exp(
        -(
            (abs(x) - 0.05) ** 2 / 0.00044
            + (z - 0.013) ** 2 / 0.00041
            + (d - 0.107) ** 2 / 0.0011
        )
    )
    return skull + pt(x, d - socket, z - socket * 0.31)


patch(
    "Marten",
    profile,
    54,
    66,
    front,
    lambda u, v: (97 + 33 * sin(tau * v) - 17 * u, 708 + 109 * u - 22 * cos(tau * v)),
)
# Broken guard hairs follow the nap, sweeping around each cheek.
for j in range(613):
    u = rng.uniform(0.173, 0.831)
    v = rng.random()
    p = profile(u, v)
    a = tau * v
    if u > 0.559 and abs(p.z - skull.z - 0.012) < 0.039:
        continue
    d = 0.024 * (1.118 - u) + rng.uniform(0.003, 0.011)
    taper(
        lambda t: profile(u - t * d * 3.9, v + 0.007 * sin(a) * t)
        + pt(0.002 * sin(a), -0.0004, 0.002 * cos(a)) * t,
        rng.uniform(0.00037, 0.00112),
        rng.choice(fur[1:] + beard[:3]),
        5,
    )
nose = skull + pt(0, 0.184, -0.027)
oval(nose, X * 0.021, Y * 0.012, Z * 0.013, fur[0], 24)
ridge(
    lambda t: nose + pt(0.033 * t - 0.0165, 0.008, 0.006 + 0.002 * sin(t * pi)),
    0.0011,
    beard[2],
)
for side in (-1, 1):
    s = str(side)
    brush.bone = "Head"
    nostril = nose + pt(0.012 * side, 0.009, -0.001)
    oval(nostril, X * 0.0061, Y * 0.004, Z * 0.0038, deep)
    tube(
        lambda t: nostril + pt(0.0061 * side * cos(pi * t), 0.002, 0.004 * sin(pi * t)),
        0.0013,
        fur[1],
        10,
    )
    eye = skull + pt(side * 0.052, 0.103, 0.011)
    facing = pt(side * 0.477, 0.879, 0.081).normalized()
    across = pt(side * 0.879, -0.477, 0.21).normalized()
    oval(eye, across * 0.022, facing * 0.014, Z * 0.014, deep, 28)
    oval(eye + facing * 0.009, across * 0.0137, facing * 0.0068, Z * 0.012, iris, 26)
    oval(
        eye + facing * 0.012 - across * 0.002,
        across * 0.0097,
        facing * 0.005,
        Z * 0.011,
        deep,
        18,
    )
    bead(eye + facing * 0.016 - X * 0.002 + Z * 0.004, 0.00283, shine)
    bead(eye + facing * 0.017 + X * 0.004 - Z * 0.001, 0.0013, ivory)

    def rim(t):
        return (
            eye
            + 0.022 * across * cos(tau * t)
            + 0.013 * Z * sin(tau * t)
            + facing * (0.003 + 0.004 * sin(tau * t) ** 2)
        )

    tube(rim, 0.0024, fur[1], 27)
    ridge(lambda t: rim(0.5 + 0.5 * t) + facing * 0.0017, 0.0012, beard[2])
    for j in range(17):
        a = rim(0.11 + 0.017 * j)
        taper(
            lambda t: a
            + pt(side * 0.023, -0.008, 0.011 + 0.00049 * j) * t
            + Z * 0.004 * sin(pi * t),
            0.00129,
            rng.choice(fur[2:] + beard[1:3]),
            7,
        )
    for j in range(5):
        p = eye + pt(side * (0.014 + 0.007 * j), -0.017, 0.009)
        taper(
            lambda t: p + pt(side * 0.017, -0.032, 0.026 + 0.008 * sin(j)) * t,
            0.00086,
            fur[1],
            9,
        )
    brush.bone = "Lid." + s
    patch(
        "Eyelid",
        lambda u, v: rim(0.5 * u)
        + pt(0.004 * side, -0.006 * v, 0.012 * v)
        + facing * 0.001,
        23,
        8,
        front,
        lambda u, v: (365 + 6 * cos(u * pi), 94 - 6 * v),
    )
    ridge(lambda t: rim(t * 0.5), 0.0033, fur[0])
    brush.bone = "Head"
    pad = skull + pt(side * 0.023, 0.145, -0.041)
    oval(pad, X * 0.026, Y * 0.033, Z * 0.019, fur[4], 20)
    for j in range(18):
        u = rng.uniform(0.007, 0.026)
        p = pad + pt(
            side * u, 0.031 * sqrt(1 - (u / 0.026) ** 2), rng.uniform(-0.005, 0.006)
        )
        taper(
            lambda t: p + pt(side * 0.014, -0.009, -0.007) * t,
            0.0017,
            rng.choice(beard[:3]),
            5,
        )
    brush.bone = "Whisker." + s
    for j in range(14):
        start = pad + pt(side * (0.012 + 0.007 * cos(j)), 0.021, 0.007 * sin(j))
        d = pt(
            side * rng.uniform(0.084, 0.159),
            rng.uniform(-0.064, 0.036),
            rng.uniform(-0.057, 0.011),
        )
        taper(
            lambda t: start + d * t + 0.013 * Z * sin(pi * t),
            rng.uniform(0.00056, 0.00103),
            rng.choice(beard[2:] + [ivory]),
            12,
        )
    # Cup-shaped ears. The inner skin curls round into the outer coat.
    brush.bone = "Ear." + s
    base = skull + pt(side * 0.096, -0.008, 0.076)
    e = pt(side * 0.854, 0.073, -0.52)
    g = pt(side * 0.51, -0.15, 0.848)

    def ear(u, v):
        a = tau * u
        radius, y = at(
            v,
            [
                (0.001, -0.007),
                (0.539, 0.001),
                (0.736, 0.009),
                (0.864, 0.018),
                (0.974, 0.014),
                (1, 0.006),
                (0.919, -0.009),
                (0.667, -0.019),
                (0.007, -0.028),
            ],
        )
        return base + radius * (e * 0.043 * cos(a) + g * 0.061 * sin(a)) + y * toward

    patch(
        "Pinna",
        ear,
        36,
        26,
        front,
        lambda u, v: (
            418 + 11 * cos(tau * u) * sin(pi * v),
            75 - 9 * sin(tau * u) * sin(pi * v),
        ),
    )
    tube(lambda t: ear(t, 0.491), 0.0031, beard[3], 31)
    for j in range(46):
        u = rng.random()
        p = ear(u, rng.uniform(0.158, 0.583))
        taper(
            lambda t: p + (toward * 0.009 + g * 0.011 + e * 0.003 * cos(j)) * t,
            0.0011,
            rng.choice(beard[1:]),
            6,
        )
brush.bone = "Jaw"
oval(skull + pt(0, 0.116, -0.061), X * 0.044, Y * 0.055, Z * 0.021, beard[2], 24)
ridge(
    lambda t: skull
    + pt(
        0.083 * t - 0.0415,
        0.169 - 0.031 * (t * 2 - 1) ** 2,
        -0.053 - 0.009 * sin(pi * t),
    ),
    0.0026,
    deep,
    24,
)
brush.bone = "Head"


# Pale throat bib tucks inside the high collar.
def bib(u, v):
    a = tau * u
    r, d, y, z = at(
        v,
        [
            (0.103, 0.101, 0.007, 1.404),
            (0.101, 0.102, 0.032, 1.486),
            (0.087, 0.102, 0.054, 1.54),
            (0.103, 0.098, 0.047, 1.582),
            (0.094, 0.087, 0.037, 1.644),
        ],
    )
    return pt(r * sin(a), d * cos(a) + y, z)


patch("Scruff", bib, 59, 32, front, lambda u, v: (91 + 24 * sin(tau * u), 714 + 95 * v))
for j in range(213):
    u = rng.uniform(0.143, 0.857)
    v = rng.uniform(0.19, 0.831)
    p = bib(u, v)
    taper(
        lambda t: bib(u + 0.013 * sin(tau * u) * t, v - 0.164 * t)
        + pt(0.008 * sin(tau * u), 0.008 * cos(tau * u), -0.003) * t,
        0.0019,
        rng.choice(fur[2:] + beard[:2]),
        6,
    )


def bib_front(u, v):
    a = (u - 0.5) * (0.211 + 0.241 * v)
    return bib(a, 0.184 + 0.546 * v + 0.217 * (2 * u - 1) ** 2 * (1 - v)) + pt(
        0.009 * sin(tau * a), 0.013 * cos(tau * a), 0
    )


patch("Cream bib", bib_front, 33, 23, front, lambda u, v: (339 + 28 * u, 171 - 28 * v))
for j in range(417):
    u = rng.random()
    v = rng.uniform(0.002, 1.071)

    def tuft(t):
        return bib_front(u - 0.044 * t * (2 * u - 1), v - 0.141 * t) + pt(
            0.004 * (u - 0.5), 0.008 * t, 0
        )

    colour = rng.choice(beard[3:] + [ivory] if 0.157 < u < 0.843 else beard[1:4])
    taper(tuft, rng.uniform(0.0008, 0.0034), colour, 6)
for s, (a, k, f) in legs.items():
    side = int(s)
    # The knees are hidden under the robe. Skin only the exposed
    # lower legs, so folded knees cannot project through the cloth.
    brush.bone = "Shin." + s
    shin = arc(
        k.lerp(f, 0.693), f, lambda u, v: 0.026 + 0.017 * (1 - u) + 0.004 * sin(8 * u)
    )
    patch(
        "Sock", shin, 18, 19, front, lambda u, v: (217 + 9 * cos(tau * v), 944 + 29 * u)
    )
    brush.bone = "Paw." + s
    yaw = Q(Z, side * 0.313)
    oval(f - Z * 0.022, yaw @ X * 0.041, yaw @ Y * 0.049, Z * 0.048, fur[2], 18)
    oval(
        f + toward * 0.035 - Z * 0.042,
        yaw @ X * 0.048,
        yaw @ Y * 0.064,
        Z * 0.034,
        fur[3],
        20,
    )
    for j in range(-2, 3):
        p = f + yaw @ pt(0.021 * j, 0.084 - 0.008 * j * j, -0.053)
        oval(p, yaw @ X * 0.014, yaw @ Y * 0.038, Z * 0.023, fur[j % 2 + 2], 16)
        taper(
            lambda t: p
            + yaw @ pt(0.002 * j * t, 0.027 + 0.019 * t, 0.012 - 0.029 * t * t),
            0.0063,
            beard[2],
            9,
        )
        for r in range(6):
            q = p + pt(0.013 * cos(r), 0, 0.014 + 0.007 * sin(r))
            taper(
                lambda t: q + yaw @ pt(0.003 * t, 0.029 * t, -0.008 * t),
                0.0017,
                rng.choice(fur[3:]),
                6,
            )


# The brush uses a blended mesh between adjacent joints. Longer
# streamers break its silhouette and carry the dark colour to the tip.
def mix_tail(t):
    u = min(5, max(0, 6 * t - 0.389))
    j = min(4, int(u))
    return {f"Brush.{j}": 1 - (u - j), f"Brush.{j+1}": u - j}


def plume(u, v):
    p = wave(tail, u)
    d = (wave(tail, u + 0.001) - wave(tail, u - 0.001)).normalized()
    x = d.cross(X).normalized()
    y = d.cross(x)
    r = at(
        u,
        [
            (0.041,),
            (0.061,),
            (0.073,),
            (0.094,),
            (0.113,),
            (0.129,),
            (0.139,),
            (0.127,),
            (0.094,),
            (0.061,),
            (0.006,),
        ],
    )[0]
    return p + (x * cos(tau * v) + y * sin(tau * v)) * r * (
        1 + 0.039 * sin(19 * tau * v + 7 * u)
    )


brush.bone = "Brush.0"
o = patch(
    "Sable", plume, 78, 38, front, lambda u, v: (78 + 24 * sin(v * tau), 644 + 199 * u)
)
zone(o, [(list(range(i, 79 * 39, 79)), mix_tail(i / 78)) for i in range(79)])
for j in range(471):
    u = rng.uniform(0.061, 0.921)
    v = rng.random()
    k = rng.uniform(0.067, 0.132)

    def strand(t, q):
        w = u + k * t
        p = plume(w, v + 0.007 * sin(4 * t + j))
        side = (p - wave(tail, w)).normalized()
        thick = (0.003 + 0.008 * (0.5 + 0.5 * cos(j))) * (1 - 0.984 * t)
        return (
            p
            + side * (0.019 * t + 0.011 * sin(pi * t) + thick * cos(q * tau))
            + thick * sin(q * tau) * side.cross(Z)
        )

    o = brush.grid("Feather", strand, 6, 4, rng.choice(fur[1:] + beard[:3]))
    zone(o, [(list(range(i, 35, 7)), mix_tail(u + k * i / 6)) for i in range(7)])


def braid(fn, n=51, width=0.003, mat=thread):
    tube(fn, width, mat, n)
    for j in range(2):

        def strand(t):
            d = (fn(t + 0.0001) - fn(t - 0.0001)).normalized()
            x = d.cross(Y).normalized()
            y = d.cross(x)
            a = tau * (n * 0.147 * t + j * 0.5)
            return fn(t) + width * (x * cos(a) + y * sin(a))

        tube(strand, width * 0.53, gold if mat == thread else beard[1], n)


# Open lapels, homespun undershirt, twisted cord belt.
brush.bone = "Spine"


def jacket(u, v):
    gap = 0.039 + 0.311 * smooth((v - 0.601) / 0.37)
    a = gap + (tau - 2 * gap) * u
    r, d, z = at(
        v,
        [
            (0.167, 0.153, 1.081),
            (0.169, 0.14, 1.153),
            (0.161, 0.136, 1.172),
            (0.183, 0.143, 1.213),
            (0.201, 0.143, 1.324),
            (0.221, 0.138, 1.405),
            (0.181, 0.121, 1.467),
            (0.129, 0.138, 1.516),
        ],
    )
    fold = (
        0.006 * cos(21 * a + 3 * v)
        + 0.008 * sin(11 * a + 4 * v)
        + 0.003 * sin(35 * v + 9 * a)
    )
    return pt((r + fold) * sin(a), (d + fold) * cos(a), z - 0.061 * v**6 * cos(a))


patch(
    "Surcoat",
    jacket,
    104,
    41,
    front,
    lambda u, v: (316 + 27 * sin(tau * u), 389 - 151 * v),
)
patch(
    "Flax",
    lambda u, v: pt(
        0.143 * sin(tau * u),
        0.134 * cos(tau * u) + 0.004 * sin(22 * tau * u),
        1.198 + 0.233 * v,
    ),
    67,
    34,
    front,
    lambda u, v: (374 + 9 * sin(tau * u), 244 - 27 * v),
)
for j in range(7):
    p = pt(0, 0.144, 1.251 + 0.027 * j)
    bead(p, 0.0058, beard[2])
    ring(p, 0.003 * X, 0.004 * Z, 0.0017, brass, 11)
for side in (0, 1):
    braid(lambda t: jacket(side, t), 66, 0.006)
    for j in range(21):
        ridge(
            lambda t: jacket(abs(side - 0.013 * t), (0.984 * j + 0.31 * t) / 21),
            0.0026,
            thread,
            6,
        )
braid(lambda t: jacket(t, 0.999), 83, 0.005)


def belt(t):
    a = tau * t
    return pt(0.179 * sin(a), 0.156 * cos(a), 1.158 + 0.008 * cos(5 * a))


for j in (-1, 0, 1):
    braid(
        lambda t: belt(t) + pt(0.004 * cos(tau * t), 0.005 * sin(tau * t), j * 0.012),
        161,
        0.007,
        leather,
    )
brush.bone = "Tassel"
p = pt(-0.039, 0.166, 1.159)
for j in range(5):
    q = p + pt(0.009 * cos(j), 0.007 * sin(j), -0.014 + 0.008 * j)
    ring(q, X * 0.022, Y * 0.023, 0.0068, leather if j % 2 else beard[1], 18)
for side in (-1, 1):

    def end(t):
        return p + pt(
            0.011 * side - 0.027 * t,
            0.074 * t + 0.026 * sin(pi * t),
            -(0.338 + 0.022 * side) * t,
        )

    braid(end, 67, 0.0071, leather)
    for u in (0.631, 0.839):
        for k in range(3):
            ring(end(u) + Z * 0.006 * k, X * 0.013, Y * 0.011, 0.0046, leather, 15)
    for j in range(11):
        taper(
            lambda t: end(0.991)
            + pt(
                0.013 * cos(j * 4) * (1 + t),
                0.009 * sin(j * 4),
                -(0.074 + 0.017 * sin(j)) * t,
            ),
            0.0038,
            rng.choice(beard[:3]),
            7,
        )
# Eight hanging panels with a cutaway over unbleached linen.
for j in range(8):
    brush.bone = f"Skirt.{j}"

    def skirt(u, v):
        a = tau * (j + u) / 8
        if j == 0:
            a += (0.023 + 0.246 * (1 - v) ** 2) * (1 - u)
        if j == 7:
            a -= (0.023 + 0.246 * (1 - v) ** 2) * u
        r, d, z = at(
            v,
            [
                (0.337, 0.317, 0.126),
                (0.329, 0.303, 0.171),
                (0.294, 0.272, 0.308),
                (0.273, 0.253, 0.464),
                (0.244, 0.231, 0.72),
                (0.207, 0.19, 0.957),
                (0.173, 0.148, 1.169),
            ],
        )
        fold = (0.014 - 0.009 * v) * (
            cos(12 * a + 3 * v)
            + 0.63 * sin(24 * a - 4 * v)
            + 0.31 * sin(41 * a - 5 * v)
            + 0.81 * cos(8 * a + 11 * v)
        )
        return pt(
            (r + fold) * sin(a),
            (d + fold) * cos(a),
            z
            + (
                0.016 * sin(5 * a)
                + 0.007 * cos(21 * a)
                + 0.009 * cos(13 * a)
                + 0.046 * cos(a)
            )
            * (1 - v) ** 3,
        )

    patch(
        "Hem",
        lambda u, v: skirt(u * 1.039 - 0.019 if j not in (0, 7) else u, v),
        28,
        51,
        front,
        lambda u, v: (274 + 25 * sin(4 * u + 1.6 * j), 826 - 338 * v),
    )
    braid(lambda t: skirt(t, 0.021), 31, 0.0057)
    tube(lambda t: skirt(t, 0.043), 0.0024, thread, 27)
    for i in range(27):
        u = i / 27
        taper(
            lambda t: skirt(u + 0.006 * t, 0) - Z * t * (0.009 + 0.006 * sin(i)),
            0.0016,
            cloth,
            4,
        )
    if j in (0, 7):
        braid(lambda t: skirt(j / 7, t), 151, 0.0071)
        for k in range(37):
            ridge(
                lambda t: skirt(abs(j / 7 - 0.057 * t), (k + 0.27 * t) / 37),
                0.0024,
                thread,
                7,
            )

        def lining(u, v):
            a = (1 if not j else -1) * (0.51 * u - 0.054)
            d = 0.29 - 0.154 * v + 0.007 * sin(22 * a + v)
            return pt(
                d * sin(a),
                d * cos(a),
                0.117 + v * 1.035 + 0.016 * sin(44 * a) * (1 - v),
            )

        patch(
            "Shift",
            lining,
            21,
            36,
            front,
            lambda u, v: (367 + 13 * sin(5 * u), 849 - 94 * v),
        )
# Blend every edge between the two adjacent panels, including
# thread and fraying, so the skirt stays sewn in the deep crouch.
for o in list(scene.objects):
    if o.type != "MESH" or o == body or len(o.vertex_groups) != 1:
        continue
    if not o.vertex_groups[0].name.startswith("Skirt."):
        continue
    j = int(o.vertex_groups[0].name.split(".")[1])

    def blend(v):
        angle = atan2(v.co.x, -v.co.y) * 8 / tau
        a = (angle - j + 4) % 8 - 4
        amount = min(1, max(0, abs(a - 0.5)))
        other = j + (-1 if a < 0.5 else 1)
        if other < 0 or other > 7:
            amount = 0
        return {f"Skirt.{j}": 1 - amount, f"Skirt.{other%8}": amount}

    zone(o, [([v.index], blend(v)) for v in o.data.vertices])
# Broad worn satchel with a tied flap, box gusset and hand stitching.
brush.bone = "Spine"
strap = [
    pt(0.141, 0.192, 1.03),
    pt(0.119, 0.171, 1.167),
    pt(0.107, 0.132, 1.279),
    pt(0.129, 0.118, 1.407),
    pt(0.134, 0.039, 1.492),
    pt(0.157, -0.101, 1.42),
    pt(0.201, -0.128, 1.217),
    pt(0.23, -0.076, 1.02),
    pt(0.206, 0.144, 0.932),
]


def sling(u, v):
    return wave(strap, u) + (v - 0.5) * 0.061 * X


patch("Harness", sling, 87, 8, front, lambda u, v: (429 + 11 * v, 507 - 22 * u))
for v in (0.041, 0.961):
    tube(lambda t: sling(t, v), 0.0027, leather, 73)
brush.bone = "Bag"


def bag(u, v):
    a = tau * u
    r, d, z = at(
        v,
        [
            (0.011, 0.008, 0.767),
            (0.091, 0.056, 0.778),
            (0.123, 0.078, 0.819),
            (0.116, 0.076, 0.963),
            (0.111, 0.064, 1.051),
            (0.097, 0.051, 1.067),
        ],
    )
    return pt(
        0.221 + r * sin(a) - 0.037 * v,
        0.154 + d * cos(a) + 0.007 * sin(7 * a + v),
        z - 0.033 * v * cos(a),
    )


patch(
    "Dispatch bag",
    bag,
    48,
    27,
    front,
    lambda u, v: (432 + 36 * sin(tau * u), 565 - 96 * v),
)


def flap(u, v):
    a = 0.093 * (u - 0.5)
    return pt(
        0.19 + a * 2.37 + 0.021 * v,
        0.218 + 0.029 * sin(2 * v) - 0.043 * (2 * u - 1) ** 4,
        1.033 - 0.176 * v + 0.032 * cos(tau * u) * v,
    )


patch("Flap", flap, 27, 27, front, lambda u, v: (391 + 83 * u, 467 + 78 * v))
for u in (0, 1):
    tube(lambda t: flap(u, t), 0.0039, leather, 17)
tube(lambda t: flap(t, 1), 0.0037, leather, 29)
for j in range(21):
    ridge(lambda t: flap((j + 0.63 * t) / 21, 0.94), 0.0016, thread, 4)
bead(flap(0.499, 0.841), 0.0092, brass)
for s, (a, e, h) in arms.items():
    side = int(s)
    brush.bone = "Arm." + s
    sleeve = arc(
        a + Z * 0.043,
        e - (e - a).normalized() * 0.004,
        lambda u, v: 0.082
        + 0.024 * sin(u * pi)
        + 0.011 * cos(tau * 8 * v + u * 8)
        + 0.0061 * cos(6 * tau * u + 19 * v),
    )
    patch(
        "Gabardine",
        sleeve,
        41,
        43,
        front,
        lambda u, v: (281 + 12 * cos(tau * v), 219 + 95 * u),
    )
    oval(a, X * 0.084, Y * 0.078, Z * 0.063, cloth, 18)
    oval(e, X * 0.078, Y * 0.081, Z * 0.077, cloth, 21)
    brush.bone = "Forearm." + s
    cuff = arc(
        e,
        h,
        lambda u, v: 0.091
        - 0.018 * u
        + 0.012 * sin(v * 7 * tau + u * 8)
        + 0.006 * cos(14 * u + 17 * v),
    )
    patch(
        "Russet",
        lambda u, v: cuff(0.779 * u, v),
        33,
        49,
        front,
        lambda u, v: (287 + 13 * cos(tau * v), 229 + 94 * u),
    )
    patch(
        "Pelt",
        arc(e, h, lambda u, v: 0.046 - 0.012 * u + 0.006 * sin(tau * v * 7)),
        32,
        23,
        front,
        lambda u, v: (202 + 8 * sin(tau * v), 177 - 42 * u),
    )
    for u in (0.71, 0.75):
        tube(lambda t: cuff(u, t), 0.0046, thread, 41)
    brush.bone = "Cuff." + s
    edge = h.lerp(e, 0.224)

    def gather(u, v):
        a = tau * u
        r, z = at(
            v,
            [
                (0.069, -0.036),
                (0.076, -0.018),
                (0.067, 0.003),
                (0.066, 0.021),
                (0.053, 0.037),
                (0.049, 0.044),
                (0.041, 0.051),
                (0.028, 0.056),
            ],
        )
        r += 0.004 * cos(11 * a + 3 * v) + 0.002 * sin(17 * a)
        return edge + pt(r * sin(a), r * cos(a), z + 0.003 * sin(7 * a))

    patch(
        "Gathers",
        gather,
        61,
        21,
        front,
        lambda u, v: (312 + 16 * sin(tau * u), 239 + 71 * v),
    )
    for v in (0.471, 0.574, 0.661):
        tube(lambda t: gather(t, v), 0.0026, thread, 47)
    for j in range(17):
        ridge(
            lambda t: gather((j + 0.47 * t) / 17, 0.566 + 0.193 * t),
            0.00163,
            beard[1],
            6,
        )

    def sleeve_end(u, v):
        theta = tau * u
        w, d, z = at(
            v,
            [
                (0.061, 0.067, 0.019),
                (0.094, 0.11, -0.081),
                (0.111, 0.133, -0.178),
                (0.097, 0.11, -0.279),
                (0.056, 0.061, -0.389),
                (0.007, 0.013, -0.491),
            ],
        )
        fold = 0.009 * sin(8 * theta + v * 4)
        return edge + pt(
            (w + fold) * sin(theta),
            d * cos(theta) - 0.118 * v,
            z + (0.228 if side < 0 else 0.119) * max(cos(theta), 0) * v,
        )

    patch(
        "Bell cuff",
        sleeve_end,
        64,
        31,
        front,
        lambda u, v: (228 + 8 * sin(tau * u), 281 + 81 * v),
    )

    def turned(u, v):
        w = (u - 0.5) * (0.029 + 0.137 * v)
        return edge + pt(
            w,
            0.086 + 0.042 * sin(pi * v) - 0.032 * v + 0.008 * sin(tau * 3 * u),
            -0.037 - 0.185 * v + 0.021 * sin(u * 3) * v,
        )

    patch("Turnback", turned, 33, 29, front, lambda u, v: (169 + 39 * u, 236 + 49 * v))
    for u in (0, 1):
        braid(lambda t: turned(u, t), 39, 0.0046)
    for u in (-0.191, 0.191):
        braid(lambda t: sleeve_end(u + 0.026 * sin(4 * t), t), 43, 0.0044)
    # Three copper thimbles sewn to the linen on each arm.
    for j in range(3):
        p = turned(0.146 + 0.35 * j, 0.842) + pt(0, 0.012, 0)
        rot = Q(Y, 0.213 * (j - 1)) @ Q(X, -0.077)

        def thimble(u, v):
            a = tau * u
            r, z = at(
                v,
                [
                    (0.013, -0.017),
                    (0.016, -0.016),
                    (0.015, 0.009),
                    (0.013, 0.016),
                    (0.009, 0.018),
                    (0, 0.018),
                ],
            )
            return p + rot @ pt(r * sin(a), r * cos(a), z)

        brush.grid("Thimble", thimble, 26, 11, copper)
        for v in (0.177, 0.254, 0.599):
            tube(lambda t: thimble(t, v), 0.0017, brass if v > 0.25 else gold, 19)
        for k in range(3):
            for m in range(6):
                bead(
                    thimble((m - 2.5 + 0.5 * (k % 2)) / 15, 0.292 + 0.089 * k),
                    0.00146,
                    brass,
                )
        for k in (-1, 1):
            ridge(
                lambda t: p + pt(0.014 * k, -0.024 * t, 0.008 - 0.017 * t),
                0.0017,
                thread,
                6,
            )
    brush.bone = "Hand." + s
    oval(h, X * 0.034, Y * 0.032, Z * 0.031, fur[2], 18)
    if side < 0:
        palm = h + pt(0.011, 0.014, 0.027)
        oval(palm, X * 0.043, Y * 0.026, Z * 0.041, fur[3], 18)
        for i in range(4):
            a = palm + pt(0.019, 0.009, 0.019 - i * 0.016)
            q = seal + pt(-0.029 - 0.006 * i, 0.011, 0.008 - 0.012 * i)
            if i > 1:
                q += pt(-0.021, -0.003, -0.002)
            path = [
                a,
                a + pt(0.013, 0.01, 0.011 - 0.004 * i),
                q + pt(-0.011, 0.004, 0.007 - 0.002 * i),
                q,
                q + pt(0.007, -0.006, -0.006),
            ]
            tube(
                lambda t: wave(path, t),
                lambda t: 0.0082 - 0.0031 * t + 0.00066 * sin(t * 5 * pi),
                fur[3 - i % 2],
                17,
            )
            taper(
                lambda t: wave(path, 1) + pt(0.006 * t, -0.004 * t, -0.007 * t),
                0.005,
                beard[3],
                6,
            )
        tube(
            lambda t: wave(
                [
                    palm,
                    palm + pt(0.036, -0.019, 0.017),
                    seal + pt(-0.021, -0.014, -0.018),
                ],
                t,
            ),
            lambda t: 0.014 - 0.006 * t,
            fur[2],
            14,
        )
    else:
        palm = h + pt(-0.023, 0.011, 0.003)
        oval(palm, X * 0.047, Y * 0.027, Z * 0.041, fur[2], 18)
        for i in range(4):
            a = palm + pt(-0.012, 0.014, 0.031 - 0.015 * i)
            b = paper + pt(
                -0.026 - 0.004 * i + 0.004 * abs(i - 1), 0.004, 0.026 - 0.015 * i
            )
            path = [
                a,
                a + pt(-0.019, 0.006, 0.007 - 0.003 * i),
                b + pt(0.012, 0.031, 0.011 - 0.005 * i),
                b + pt(-0.007, 0.021, 0.003 - 0.003 * i),
                b + pt(-0.011, 0.001, -0.006 - 0.002 * i),
            ]
            tube(
                lambda t: wave(path, t),
                lambda t: 0.0091 - 0.0035 * t + 0.0011 * cos(t * 5 * pi),
                fur[3 - i % 2],
                19,
            )
            taper(
                lambda t: wave(path, 1) + pt(0.002 * t, -0.007 * t, -0.006 * t),
                0.0042,
                beard[2],
                6,
            )
        tube(
            lambda t: wave(
                [
                    palm,
                    palm + pt(-0.005, -0.026, 0.031),
                    paper + pt(-0.027, -0.029, 0.028),
                ],
                t,
            ),
            lambda t: 0.014 - 0.005 * t,
            fur[2],
            15,
        )
    for j in range(36):
        p = palm + pt(0.031 * sin(3 * j), 0.021, 0.022 * cos(4 * j))
        taper(
            lambda t: p + pt(0.009 * side * t, 0.006 * t, -0.018 * t),
            0.0014,
            rng.choice(fur[2:] + beard[:2]),
            5,
        )
# Emboss a broken print with a bifurcating ridge at the centre.
brush.bone = "Wax"


def seal_edge(u, v):
    a = tau * u
    r, y = at(
        v,
        [
            (0.001, -0.006),
            (0.029, -0.006),
            (0.039, -0.009),
            (0.042, 0.004),
            (0.037, 0.008),
            (0.031, 0.01),
            (0.028, 0.004),
            (0.006, 0.004),
            (0, 0.004),
        ],
    )
    r += 0.0026 * sin(pi * v) * (sin(5 * a) + 0.71 * cos(11 * a) + 0.37 * sin(23 * a))
    return seal + pt(r * sin(a), y + 0.001 * cos(4 * a) * sin(pi * v), r * cos(a))


brush.grid("Blood wax", seal_edge, 72, 31, red)
for r in (0.029, 0.026):
    ring(seal + toward * 0.005, X * r, Z * r, 0.0011, scarlet, 36)
for j in range(6):
    r = 0.023 - 0.0031 * j
    ridge(
        lambda t: seal + pt(r * cos(5 * t - 0.95), 0.0056, r * sin(5 * t - 0.95)),
        0.0013,
        scarlet if j % 2 else red,
        23,
    )
ridge(
    lambda t: seal + pt(0.0016 * sin(4 * t), 0.006, 0.004 - 0.021 * t), 0.0016, scarlet
)
# Rolled parchment has visible inner surfaces and staggered, torn rims.
brush.bone = "Roll"
for side in (-1, 1):
    center = paper + pt(0.024 * side, 0, side * 0.012)
    spin = Q(Y, 0.223 + 0.061 * side) @ Q(X, 0.046)

    def roll(u, v):
        r = 0.008 + 0.016 * u
        a = tau * 2.73 * u + 0.74 * side
        z = 0.298 * (v - 0.5) + 0.004 * sin(71 * u) + 0.003 * cos(97 * u)
        return center + spin @ pt(r * sin(a), r * cos(a), z)

    patch(
        "Parchment",
        roll,
        86,
        27,
        front,
        lambda u, v: (415 + 11 * cos(u * 9) + 23 * v, 358 - 74 * v),
    )
    for v in (0, 1):
        tube(lambda t: roll(t, v), 0.00087, beard[3], 84)
    for u in (0.011, 0.994):
        tube(lambda t: roll(u, t), 0.0014, beard[4], 19)
    for j in range(4):
        ridge(
            lambda t: roll(0.727 + 0.086 * t, 0.731 + 0.022 * j), 0.00094, beard[1], 9
        )
bpy.ops.object.select_all(action="DESELECT")
for obj in pieces + [body]:
    obj.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
finish(body, rig, None)
low = {f"Skirt.{j}": [] for j in range(8)}
for v in body.data.vertices:
    if v.co.z < 0.261:
        for w in v.groups:
            n = body.vertex_groups[w.group].name
            if n in low:
                low[n].append(v.co.copy() - rig.data.bones[n].head_local)

envelope = []
for j in range(6):
    g = body.vertex_groups[f"Brush.{j}"].index
    cloud = [
        v.co.copy() - tail[j]
        for v in body.data.vertices
        if any(w.group == g for w in v.groups)
    ]
    directions = [
        pt(
            sin(a * 2.4) * sqrt(1 - (a / 48) ** 2),
            cos(a * 2.4) * sqrt(1 - (a / 48) ** 2),
            a / 48,
        )
        for a in range(-48, 49)
    ]
    envelope.append([min(cloud, key=d.dot) for d in directions])


def pose(name, t, p, key, beat):
    walk = float(name == "Move")
    breath = float(name == "Idle") * sin(2 * p)
    stride = walk * sin(p)
    # Read the print, tilt it to the light, then glance over the scroll.
    study = beat("Idle", 0.017, 0.174, 0.239, 0.381)
    tilt = beat("Idle", 0.193, 0.361, 0.479, 0.614)
    alert = beat("Idle", 0.368, 0.557, 0.619, 0.747)
    look = beat("Idle", 0.617, 0.766, 0.836, 0.978)
    blink = beat("Idle", 0.231, 0.251, 0.262, 0.294) + beat(
        "Idle", 0.594, 0.617, 0.633, 0.666
    )
    # Show the seal. Draw the paw down to the chest, plant, stamp,
    # look down at the mark and peel the wax away in an arc.
    flash = beat("Attack", 0.013, 0.112, 0.163, 0.297)
    load = beat("Attack", 0.114, 0.281, 0.324, 0.481)
    plant = beat("Attack", 0.18, 0.414, 0.622, 0.887)
    mark = beat("Attack", 0.327, 0.52, 0.521, 0.692)
    read = beat("Attack", 0.487, 0.627, 0.672, 0.804)
    peel = beat("Attack", 0.602, 0.766, 0.823, 0.971)
    # Protect the paper first; shield the eyes second.
    wince = beat("Hit", 0.01, 0.164, 0.19, 0.437)
    cover = beat("Hit", 0.114, 0.362, 0.464, 0.681)
    recoil = beat("Hit", 0.381, 0.63, 0.731, 0.979)
    # Set seal against the scroll, nod twice and hold it up as evidence.
    compare = beat("Victory", 0.037, 0.209, 0.299, 0.418)
    nod = beat("Victory", 0.243, 0.34, 0.367, 0.451) + beat(
        "Victory", 0.419, 0.49, 0.514, 0.609
    )
    certify = beat("Victory", 0.347, 0.548, 0.617, 0.786)
    hail = beat("Victory", 0.571, 0.836)
    raise_brow = beat("Victory", 0.786, 0.907)
    # Drop to a crouch, bring both paws to the heart, droop ears and tail.
    stumble = beat("Yield", 0, 0.163, 0.237, 0.429)
    bow = beat("Yield", 0.177, 0.644)
    clutch = beat("Yield", 0.363, 0.754)
    drop = beat("Yield", 0.584, 0.943)
    lean = (
        0.031 * breath
        - 0.117 * stride
        - 0.139 * study
        + 0.16 * tilt
        - 0.146 * alert
        + 0.19 * look
        - 0.16 * flash
        + 0.233 * load
        - 0.097 * plant
        - 0.166 * mark
        + 0.136 * read
        + 0.177 * peel
        + 0.256 * wince
        - 0.229 * cover
        + 0.161 * recoil
        - 0.143 * compare
        + 0.157 * certify
        - 0.117 * hail
        + 0.207 * stumble
        - 0.206 * bow
        + 0.144 * clutch
    )
    yaw = (
        0.049 * breath
        + 0.163 * stride
        - 0.074 * study
        + 0.132 * tilt
        - 0.149 * alert
        + 0.27 * look
        - 0.193 * flash
        - 0.396 * load
        + 0.091 * plant
        + 0.413 * mark
        + 0.176 * read
        - 0.217 * peel
        + 0.371 * wince
        - 0.231 * cover
        + 0.199 * recoil
        - 0.231 * compare
        + 0.307 * certify
        - 0.218 * hail
        + 0.268 * stumble
        - 0.166 * bow
        + 0.107 * clutch
    )
    pitch = (
        0.024 * breath
        + 0.096 * walk
        + 0.077 * study
        - 0.061 * tilt
        + 0.149 * alert
        - 0.086 * look
        - 0.126 * flash
        + 0.139 * load
        + 0.04 * plant
        + 0.267 * mark
        + 0.137 * read
        - 0.153 * peel
        - 0.24 * wince
        + 0.221 * cover
        + 0.153 * recoil
        + 0.08 * compare
        + 0.111 * nod
        + 0.117 * certify
        - 0.119 * hail
        + 0.182 * stumble
        + 0.133 * bow
        + 0.16 * clutch
        + 0.121 * drop
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, lean * 0.347)
    shift = pt(
        0.241 * lean,
        0.036 * stride**2
        + 0.011 * study
        - 0.026 * tilt
        + 0.031 * alert
        - 0.014 * look
        + 0.017 * flash
        - 0.041 * load
        + 0.122 * plant
        + 0.157 * mark
        + 0.046 * read
        - 0.039 * peel
        - 0.056 * wince
        + 0.049 * cover
        + 0.021 * recoil
        + 0.041 * compare
        - 0.019 * nod
        + 0.047 * certify
        - 0.039 * hail
        + 0.062 * stumble
        - 0.031 * bow
        + 0.093 * drop,
        0.011 * breath
        - 0.045 * walk
        + 0.034 * stride**2
        - 0.021 * study
        - 0.013 * tilt
        - 0.024 * alert
        - 0.017 * look
        - 0.032 * flash
        - 0.073 * load
        - 0.042 * plant
        - 0.043 * mark
        - 0.029 * read
        - 0.048 * peel
        - 0.043 * wince
        - 0.071 * cover
        - 0.028 * recoil
        - 0.029 * compare
        - 0.013 * nod
        - 0.041 * certify
        + 0.011 * hail
        - 0.072 * stumble
        - 0.137 * bow
        - 0.127 * clutch
        - 0.069 * drop,
    )
    feet = {}
    for s, (a, k, f) in legs.items():
        side = int(s)
        phase = p + pi * (side < 0)
        up = walk * max(0, sin(phase)) ** 2
        plant_lift = beat("Attack", 0.18, 0.271, 0.314, 0.414) + beat(
            "Attack", 0.622, 0.71, 0.781, 0.887
        )
        dest = f + pt(
            side * (0.017 * up + 0.031 * stumble),
            -0.178 * walk * cos(phase) + (0.32 * plant if side < 0 else 0),
            0.093 * up + (0.083 * plant_lift if side < 0 else 0),
        )
        feet[s] = dest
        radius = (k - a).length + (f - k).length - 0.001
        limit = (
            dest.z
            - a.z
            + sqrt(max(0.001, radius**2 - (dest - a - shift).xy.length_squared))
        )
        shift.z = min(shift.z, limit)
    key("Root", Q(), shift)
    key("Spine", spine)
    gaze = (
        -0.406
        - 0.607 * yaw
        - 0.137 * study
        + 0.17 * tilt
        + 0.361 * alert
        + 0.956 * look
        + 0.299 * walk
        - 0.159 * flash
        + 0.331 * load
        + 0.147 * plant
        + 0.107 * mark
        + 0.193 * read
        - 0.219 * peel
        - 0.513 * wince
        + 0.4 * cover
        + 0.161 * compare
        + 0.253 * certify
        + 0.647 * hail
        - 0.574 * stumble
        + 0.173 * clutch
        + 0.197 * drop
    )
    key(
        "Head",
        Q(Z, gaze)
        @ Q(
            X,
            -0.526 * pitch
            + 0.039 * stride
            + 0.111 * study
            - 0.117 * tilt
            - 0.18 * alert
            + 0.114 * look
            - 0.16 * flash
            + 0.177 * load
            + 0.206 * mark
            + 0.317 * read
            - 0.26 * peel
            - 0.329 * wince
            + 0.223 * cover
            + 0.127 * recoil
            + 0.19 * compare
            + 0.243 * nod
            + 0.196 * certify
            - 0.211 * hail
            + 0.176 * raise_brow
            - 0.211 * stumble
            + 0.273 * bow
            + 0.244 * drop,
        )
        @ Q(
            Y,
            0.084
            + 0.157 * study
            - 0.263 * tilt
            + 0.13 * alert
            - 0.076 * look
            - 0.569 * lean
            + 0.057 * stride
            + 0.227 * wince
            - 0.163 * recoil
            + 0.134 * certify
            - 0.211 * raise_brow
            - 0.193 * drop,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.079 * alert + 0.14 * mark + 0.159 * wince + 0.13 * hail + 0.154 * stumble,
        ),
    )
    trail = (
        0.089 * breath
        + 0.317 * stride
        + 0.176 * study
        - 0.195 * tilt
        + 0.254 * alert
        - 0.136 * look
        + 0.204 * flash
        - 0.297 * load
        + 0.399 * mark
        - 0.267 * read
        + 0.236 * peel
        - 0.261 * wince
        + 0.224 * cover
        - 0.182 * recoil
        + 0.119 * compare
        - 0.176 * nod
        + 0.172 * certify
        - 0.252 * hail
        + 0.281 * stumble
        - 0.244 * bow
        + 0.146 * drop
    )
    key(
        "Bag",
        Q(X, -0.197 * trail - 0.093 * walk - 0.131 * mark - 0.229 * bow)
        @ Q(Y, -0.397 * lean),
    )
    key(
        "Tassel",
        Q(X, -0.111 - 0.211 * trail - 0.124 * walk - 0.243 * plant - 0.189 * bow)
        @ Q(Y, -0.676 * lean),
    )

    def solve(a, b, c, dest, pole):
        radius = (b - a).length + (c - b).length - 0.0003
        axis = (dest - a).normalized()
        span = min(radius, (dest - a).length)
        if span < 0.14:
            span = 0.14
        dest = a + span * axis
        edge = (pole - axis * axis.dot(pole)).normalized()
        along = ((b - a).length_squared - (c - b).length_squared + span * span) / (
            2 * span
        )
        joint = (
            a
            + axis * along
            + edge * sqrt(max(0.000001, (b - a).length_squared - along * along))
        )
        return (b - a).rotation_difference(joint - a), (c - b).rotation_difference(
            dest - joint
        )

    for s, (a, k, f) in legs.items():
        side = int(s)
        up, lower = solve(
            a, k, f, feet[s] - shift, toward + X * (0.321 + 0.357 * bow) * side
        )
        key("Thigh." + s, up)
        key("Shin." + s, up.inverted() @ lower)
        key("Paw." + s, lower.inverted())
        flick = beat(
            "Idle",
            0.513 if side > 0 else 0.589,
            0.536 if side > 0 else 0.613,
            0.564 if side > 0 else 0.643,
            0.641 if side > 0 else 0.69,
        )
        key(
            "Ear." + s,
            Q(
                Y,
                side
                * (
                    0.411 * flick
                    + 0.274 * trail
                    + 0.713 * wince
                    + 0.631 * bow
                    + 0.217 * drop
                ),
            )
            @ Q(
                Z, side * (0.16 * study - 0.231 * alert - 0.277 * mark + 0.191 * cover)
            ),
        )
        key(
            "Lid." + s,
            Q(X, -0.311 * (blink + wince + drop)),
            pt(0, 0.004, -0.018) * (blink + wince + drop),
        )
        key(
            "Whisker." + s,
            Q(Z, side * (0.37 * trail + 0.177 * alert - 0.393 * cover + 0.261 * drop)),
        )
        a, e, h = arms[s]
        if side < 0:
            dest = h + pt(
                -0.036
                + 0.043 * study
                - 0.029 * tilt
                + 0.061 * alert
                - 0.091 * look
                + 0.033 * stride
                - 0.099 * flash
                + 0.114 * load
                - 0.057 * peel
                - 0.067 * wince
                + 0.109 * cover
                + 0.056 * recoil
                + 0.163 * compare
                + 0.199 * certify
                - 0.124 * hail
                + 0.067 * stumble
                + 0.109 * bow
                + 0.061 * clutch,
                0.023 * breath
                + 0.049 * study
                - 0.07 * tilt
                + 0.036 * alert
                + 0.071 * look
                - 0.114 * stride
                - 0.043 * flash
                - 0.099 * load
                + 0.083 * peel
                - 0.097 * wince
                + 0.044 * cover
                - 0.053 * recoil
                + 0.051 * compare
                - 0.066 * certify
                - 0.057 * hail
                + 0.019 * stumble
                - 0.057 * bow
                + 0.044 * clutch,
                0.018 * breath
                - 0.049 * study
                + 0.081 * tilt
                - 0.129 * alert
                - 0.057 * look
                - 0.163 * walk
                + 0.071 * stride
                + 0.113 * flash
                - 0.266 * load
                - 0.128 * peel
                - 0.139 * wince
                + 0.099 * cover
                - 0.106 * recoil
                - 0.203 * compare
                - 0.327 * certify
                + 0.193 * hail
                - 0.209 * stumble
                - 0.177 * bow
                - 0.113 * clutch,
            )
            hand = Q(
                Y,
                -0.181 * study
                + 0.226 * tilt
                + 0.223 * stride
                + 0.346 * load
                + 0.269 * peel
                - 0.417 * cover
                + 0.233 * certify
                - 0.512 * hail,
            ) @ Q(
                Z,
                0.183
                + 0.16 * study
                - 0.143 * tilt
                + 0.341 * alert
                - 0.234 * look
                + 0.137 * flash
                - 0.233 * load
                + 0.37 * peel
                - 0.277 * wince
                + 0.236 * cover
                - 0.231 * compare
                + 0.319 * certify
                - 0.198 * hail,
            )
            # Square the wax impression against the target.
            orient = Q(Y, 0.191)
            strike = hip + spine.inverted() @ (
                pt(0, 1.218, 1.238) - orient @ (seal - h) - hip - shift
            )
            dest = dest.lerp(strike, mark)
            hand = hand.slerp(spine.inverted() @ orient, mark)
        else:
            dest = h + pt(
                0.021 * stride
                + 0.026 * alert
                + 0.024 * load
                + 0.077 * mark
                - 0.041 * read
                + 0.053 * wince
                - 0.029 * cover
                + 0.024 * compare
                - 0.027 * certify
                + 0.091 * hail
                - 0.029 * clutch,
                0.018 * breath
                + 0.041 * stride
                + 0.039 * tilt
                + 0.023 * look
                - 0.023 * load
                - 0.044 * mark
                + 0.033 * peel
                - 0.032 * wince
                + 0.021 * recoil
                + 0.034 * compare
                - 0.027 * certify
                + 0.031 * hail
                - 0.037 * stumble
                + 0.023 * drop,
                0.012 * breath
                - 0.037 * stride
                + 0.063 * alert
                - 0.026 * look
                + 0.089 * load
                - 0.051 * mark
                + 0.047 * read
                + 0.061 * wince
                + 0.043 * cover
                - 0.037 * recoil
                + 0.083 * compare
                + 0.039 * certify
                + 0.16 * hail
                + 0.081 * stumble
                + 0.067 * clutch,
            )
            hand = Q(
                Y,
                -0.416 * trail
                + 0.229 * load
                + 0.307 * mark
                - 0.169 * cover
                + 0.223 * compare
                - 0.271 * certify
                + 0.213 * hail
                - 0.196 * drop,
            ) @ Q(
                X,
                -0.134 * alert
                + 0.119 * mark
                + 0.14 * peel
                - 0.169 * wince
                + 0.171 * certify
                + 0.086 * stumble,
            )
        up, lower = solve(
            a, e, h, dest, pt(side * (0.474 + 0.372 * walk), -0.116, -0.997)
        )
        key("Arm." + s, up)
        key("Forearm." + s, up.inverted() @ lower)
        key("Hand." + s, lower.inverted() @ hand)
        swing = Q(
            X,
            0.349 * trail
            + 0.177 * mark
            - 0.311 * read
            - 0.129 * walk
            - 0.36 * bow
            - 0.217 * drop,
        ) @ Q(
            Y,
            side
            * (
                -0.097
                - 0.083 * stride**2
                - 0.239 * mark
                - 0.191 * cover
                - 0.287 * clutch
            ),
        )
        key("Cuff." + s, (spine @ lower).inverted() @ swing)
    key("Wax")
    key("Roll")
    for j in range(8):
        n = f"Skirt.{j}"
        a = (j + 0.5) * tau / 8
        flare = (
            0.027
            + 0.097 * walk
            + 0.163 * plant
            + 0.067 * mark
            + 0.133 * cover
            + 0.274 * bow
            + 0.226 * clutch
            + 0.204 * drop
        )
        q = Q(X, -flare * cos(a) + 0.067 * trail + 0.141 * stride * sin(a)) @ Q(
            Y, -flare * sin(a) - 0.191 * lean
        )
        low_z = (
            rig.data.bones[n].head_local.z + shift.z + min((q @ v).z for v in low[n])
        )
        key(n, q, Z * max(0, 0.014 - low_z))
    # Curl the tail across the paving as his legs fold. Every
    # weighted point stays above its lowest rigid contributor.
    turns = []
    transformed = []
    absolute = Q()
    start = V()
    for j in range(6):
        u = j / 5
        delay = 0.063 * sin((p - 1.367 * u) * 2) * float(
            name == "Idle"
        ) + 0.139 * walk * sin(p - 1.2 * u)
        rotation = (
            Q(Z, -0.194 * trail + 0.213 * lean + delay - 0.093 * bow)
            @ Q(
                Y,
                -0.021
                + 0.047 * stride
                + 0.011 * walk
                + 0.071 * load
                + 0.023 * plant
                + 0.036 * mark
                + 0.053 * read
                + 0.049 * cover
                + 0.029 * hail
                + 0.032 * stumble
                + 0.041 * bow
                + 0.047 * clutch
                - 0.026 * drop,
            )
            @ Q(X, 0.097 * lean + 0.092 * trail)
        )
        turns.append(rotation)
        absolute = absolute @ rotation
        transformed.extend(start + absolute @ v for v in envelope[j])
        start += absolute @ (tail[j + 1] - tail[j])
    axis = (X + Y * 1.56).normalized()

    def clearance(angle):
        row = Q(axis, angle).inverted() @ Z
        return tail[0].z + shift.z + min(row.dot(v) for v in transformed)

    lo, hi = 0, 1.12
    if clearance(0) < 0.044:
        for _ in range(9):
            mid = (lo + hi) / 2
            if clearance(mid) > 0.044:
                hi = mid
            else:
                lo = mid
        turns[0] = Q(axis, hi) @ turns[0]
    for j, q in enumerate(turns):
        key(f"Brush.{j}", q)


bake(rig, (92, 30, 50, 17, 76, 62), pose)
