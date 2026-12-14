"""Chalice Adder • Wakewater. Blender 4.3 -- model.glb."""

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
    "Chalice Adder", bpy.data.armatures.new("Black Sluice")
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
rng = random.Random(4936)
rand = rng.uniform
# From the tail tip inwards through the two coils. Bend only above the floor.
axis = [V((0, 0, 0)) for i in range(34)]
for j in range(26):
    a = j * tau / 15.25 - 1.564
    r = 0.973 - 0.0231 * j
    axis[j] = V(
        (
            r * cos(a),
            0.913 * r * sin(a),
            0.113
            + 0.023 * ease(j / 8)
            + 0.044 * sin(a * 3) ** 2
            + 0.102 * ease((j - 19) / 6),
        )
    )
axis[26:] = [
    V(t)
    for t in [
        (-0.198, 0.153, 0.316),
        (-0.087, -0.109, 0.396),
        (0.079, -0.299, 0.561),
        (0.15, -0.271, 0.77),
        (0.091, -0.021, 0.978),
        (0.016, 0.094, 1.162),
        (0.003, -0.013, 1.337),
        (0, -0.201, 1.453),
    ]
]
head = axis[-1]
cup = V((0, 0.079, 1.361))
bones["Root"].head = axis[23]
bones["Root"].tail = axis[24]
coils = ["Tail", *(f"Coil.{j}" for j in range(1, 14))]
for i, n in enumerate(coils):
    joint(n, axis[2 * i], axis[2 * i + 1], "Root")
for i in range(5):
    joint(f"Lift.{i}", axis[i + 28], axis[i + 29], f"Lift.{i-1}" if i else "Root")
joint("Head", head, head + 0.273 * F + 0.087 * Z, "Lift.4")
joint("Jaw", head - 0.059 * Z, head + 0.329 * F - 0.031 * Z, "Head")
joint("Tongue", head + 0.232 * F - 0.069 * Z, head + 0.52 * F - 0.069 * Z, "Jaw")
joint("Tine", head + 0.427 * F - 0.069 * Z, head + 0.676 * F - 0.059 * Z, "Tongue")
joint("Cup", cup, cup + 0.183 * Y, "Lift.4")
for s in sides:
    joint(f"Fan.{s}", cup, cup + 0.263 * s * X, "Cup")
    joint(f"Rain.{s}", cup + 0.266 * s * X, cup + 0.266 * s * X - 0.167 * Z, f"Fan.{s}")
joint("Dew", head + 0.317 * F - 0.087 * Z, head + 0.317 * F - 0.177 * Z, "Jaw")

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
J = group("Jaw")
C = group("Cup")
gold = finish("Cup gold", (0.52, 0.273, 0.088), 0.793, 0.347)
pearl = finish("Nacre", (0.631, 0.481, 0.356), 0.199, 0.317)
rose = finish("Rose mouth", (0.284, 0.089, 0.069), 0.117, 0.269)
fork = finish("Fork tongue", (0.263, 0.068, 0.034), 0.137, 0.286)
fang = finish("Fang", (0.829, 0.658, 0.456), 0.076, 0.223)
dark = finish("Dark pupil", (0.018, 0.007, 0.004), 0.29, 0.157)
iris = finish("Copper iris", (0.573, 0.227, 0.028), 0.529, 0.199)
sore = finish("Fissure", (0.161, 0.047, 0.026), 0.126, 0.339)
water = finish("Wakewater", (0.396, 0.727, 0.861), 0.158, 0.159, glow=0.857)
water.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.424,
    0.787,
    0.831,
    1,
)


def glaze(name, color, seed):
    m = finish(name, color, 0.273, 0.327)
    m.use_nodes = True
    tree = m.node_tree
    bs = tree.nodes["Principled BSDF"]
    im = bpy.data.images.new(name, width=384, height=384)
    y, x = np.mgrid[:384, :384] / 384
    v = y + 0.017 * np.sin(62 * x) + 0.011 * np.sin(17 * y + 29 * x)
    f = (
        0.836
        + np.random.default_rng(seed).normal(0, 0.052, y.shape)
        + 0.086 * np.cos(v * 102 + 41 * x)
        + 0.147 * np.sin(27 * x + 15 * y)
    )
    rgba = np.ones((384, 384, 4), np.float32)
    rgba[:, :, :3] = np.clip(f[:, :, None] * color, 0.018, 1)
    rgba[:, :, 2] += 0.143 * np.sin(49 * v - 7 * x) ** 4
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = im
    tree.links.new(tex.outputs[0], bs.inputs["Base Color"])
    return m


panel = mesh.front = glaze("Ablution scale", (0.671, 0.462, 0.284), 293)
scale = glaze("Rain scute", (0.831, 0.683, 0.491), 603)
chalice = glaze("Flange", (0.944, 0.817, 0.673), 893)


def spine(x):
    return path(axis, min(1, max(0, x / 33)))


def radius(x):
    return (
        0.007
        + 0.144 * ease(x / 7)
        - 0.046 * ease((x - 21) / 11)
        + 0.016 * ease((x - 31) / 2)
    )


def weight(x):
    j = min(12, int(x / 2))
    if x < 24:
        return mix(coils[j], coils[j + 1], x / 2 - j)
    names = [
        coils[-2],
        coils[-1],
        "Root",
        "Lift.0",
        "Lift.1",
        "Lift.2",
        "Lift.3",
        "Lift.4",
        "Head",
    ]
    y = (x - 24) / 2 if x < 26 else max(1, min(8, x - 25))
    j = min(7, int(y))
    return mix(names[j], names[j + 1], y - j)


# Keep the belly facing outwards on the rising S and flatten only the floor contacts.
def crosssection(x):
    t = (spine(x + 0.002) - spine(x - 0.002)).normalized()
    w = ease((x - 25) / 2)
    d = Z * (1 - w) + t.cross(X) * w
    u = d.cross(t).normalized()
    return spine(x), u, t.cross(u), radius(x)


def scalePoint(x, v, h=0):
    p, u, n, r = crosssection(x)
    q = p + (r + h) * (u * sin(v * tau) + n * cos(v * tau))
    if x < 26:
        q.z = max(0.0042 if h > 0.015 else 0.00041, q.z)
    return q


grid(201, 39, lambda t, v: (scalePoint(33 * t, v), weight(33 * t), (v, t * 5)), panel)


def plate(x, v, dx, dv, m, high):
    def scute(t, k):
        a = x + (t - 0.5) * dx
        b = v + 0.5 * dv * (2 * k - 1) * (0.907 - 0.603 * t**4 + 0.093 * sin(t * pi))
        return scalePoint(
            a,
            b,
            0.001
            + high * (0.211 + 0.789 * sin(t * pi) * sin(pi * k) + 0.364 * (1 - t)),
        )

    grid(
        4,
        5,
        lambda t, k: (
            scute(t, k),
            weight(x + (t - 0.5) * dx),
            (k * 0.18 + x * 0.031, t * 0.26 + v),
        ),
        m,
    )


for i in range(118):
    x = 1.7 + i * 0.261
    for j in range(-5, 6):
        a = (j + 0.411 * (i % 2)) / 13
        if x < 24 and abs(a) > 0.324:
            continue
        plate(
            x,
            a,
            0.266,
            0.079,
            scale if (j + i) % 5 else panel,
            min(0.012, 0.002 + 0.00031 * x),
        )
    if x > 23.7:
        plate(x, 0.5, 0.279, 0.209, pearl, 0.009)
for s in sides:
    for i in range(44):
        x = 3 + i * 0.661
        a = s * (0.161 + 0.097 * sin(2 * x))
        u = scalePoint(x, a)
        q = scalePoint(x + 0.137, a, 0.049)
        v = scalePoint(x - 0.272, a, 0.069)
        arc(
            [u, q, v],
            lambda t: 0.016 * (1.011 - t),
            weight(x),
            gold if i % 5 == 1 else panel,
            8,
            5,
        )
    for start in [7.1, 13.2, 17.8, 22.6, 27.1]:

        def scarpoint(t, v, h):
            x = start + t * 2.74
            a = s * (0.093 + 0.081 * sin(t * tau) + 0.233 * t + 0.019 * v * sin(t * pi))
            return scalePoint(x, a, h)

        def sw(t):
            return weight(start + t * 2.74)

        grid(27, 7, lambda t, v: (scarpoint(t, 2 * v - 1, 0.017), sw(t), (v, t)), sore)
        for j in sides:
            tube(lambda t: scarpoint(t, j, 0.021), 0.0031, sw, gold, 31, 6)
        for i in range(9):
            t = (i + 1) / 10
            arc(
                [
                    scarpoint(t, -1, 0.019),
                    scarpoint(t + 0.024, 0, 0.026),
                    scarpoint(t + 0.014, 1, 0.02),
                ],
                0.0024,
                sw(t),
                rose,
                7,
                4,
            )


# Paired labial pits below the keeled brow. The mouth remains hollow at the gape.
def brow(t, v, d=0):
    x, h, z = profile(
        [
            (0.087, 0.072, 0.009),
            (0.127, 0.087, 0.019),
            (0.139, 0.091, 0.044),
            (0.117, 0.079, 0.079),
            (0.096, 0.062, 0.104),
            (0.081, 0.059, 0.131),
            (0.047, 0.031, 0.151),
            (0.004, 0.002, 0.152),
        ],
        t,
    )
    return (
        head
        + F * (t * 0.492 - 0.084)
        + X * ((x + d) * sin(tau * v))
        + Z * (z + (h + d) * cos(tau * v))
    )


grid(36, 37, lambda t, v: (brow(t, v), H, (v, t)), panel)


def chin(t, v, d=0):
    r = mesh.smooth([0.101, 0.119, 0.089, 0.063, 0.043, 0.003], 5 * t)
    return (
        head
        + F * (0.421 * t - 0.018)
        + X * ((r + d) * sin(v * tau))
        + Z * (-0.084 + 0.113 * t + (0.043 - 0.017 * t + d) * cos(tau * v))
    )


grid(34, 31, lambda t, v: (chin(t, v), J, (v, t)), pearl)
grid(24, 19, lambda t, v: (chin(t, 0.5 * (v - 0.5), 0.001), J, (t, v)), rose)
grid(27, 19, lambda t, v: (brow(t, 0.356 + 0.288 * v, 0.001), H, (t, v)), rose)
for s in sides:
    for j in range(12):
        t = (j + 0.37) / 13
        a = brow(t, 0.341 * s)
        oval(a, 0.021 * X, 0.027 * Y, 0.017 * Z, pearl, H, 10, 6)
        a = chin(t, 0.21 * s)
        oval(a, 0.018 * X, 0.019 * Y, 0.014 * Z, pearl, J, 9, 7)
        if j in [4, 6, 8, 9]:
            oval(brow(t, s * 0.298, 0.004), 0.004 * X, 0.007 * Y, 0.005 * Z, sore, H)
    for j in range(9):
        t = 0.131 + j * 0.063
        for k in range(3):
            p = brow(t, (k + 0.263) * s * 0.047)
            oval(p, 0.018 * X, 0.022 * Y, 0.011 * Z, scale, H, 9, 6)
    # A soft cheek membrane joins the upper and lower jaw.
    grid(
        11,
        13,
        lambda t, v: (
            chin(0.322 * t, 0.188 * s).lerp(brow(0.31 * t + 0.114, 0.342 * s), v)
            + 0.011 * sin(16 * t) * s * X,
            H if v > 0.999 else mix("Jaw", "Head", v),
            (t, v),
        ),
        rose,
    )
    tube(
        lambda t: chin(0.321, 0.188 * s).lerp(brow(0.424, 0.342 * s), t),
        0.005,
        lambda t: mix("Jaw", "Head", t),
        pearl,
        15,
    )
    p = brow(0.487, 0.143 * s)
    n = (s * X + 0.813 * F + 0.561 * Z).normalized()
    u = Z.cross(n).normalized()
    v = n.cross(u).normalized()
    oval(p, 0.049 * u, 0.046 * v, 0.032 * n, dark, H, 27, 15)
    b = p + 0.017 * n
    oval(b, 0.043 * u, 0.039 * v, 0.026 * n, iris, H, 23, 16)
    ring(b + 0.012 * n, 0.043 * u, 0.04 * v, 0.004, H, gold, 29)
    for i in range(29):
        q = tau * i / 29
        a = cos(q) * u + sin(q) * v
        arc(
            [b + 0.017 * a + 0.022 * n, b + 0.036 * a + 0.014 * n],
            0.00094,
            H,
            sore,
            6,
            4,
        )
    oval(b + 0.025 * n, 0.006 * u, 0.033 * v, 0.004 * n, dark, H, 19, 11)
    bead(b + 0.031 * n + 0.011 * u + 0.012 * v, 0.0054, H, fang)
    arc(
        [brow(0.241, 0.157 * s), b + 0.043 * v, brow(0.637, 0.147 * s)],
        0.009,
        H,
        gold,
        18,
    )
    c = brow(0.817, 0.14 * s)
    oval(c, 0.013 * X, 0.017 * Y, 0.013 * Z, dark, H)
    d = brow(0.753, 0.372 * s)
    arc(
        [
            d,
            d + 0.031 * F - 0.037 * Z,
            d + 0.053 * F - 0.089 * Z,
            d + 0.042 * F - 0.131 * Z,
        ],
        lambda t: 0.0167 * (1.018 - t),
        H,
        fang,
        21,
        9,
    )
    for j in range(5):
        a = brow(0.481 + 0.046 * j, s * 0.396)
        arc([a, a + 0.006 * F - 0.023 * Z], lambda t: 0.0071 * (1.023 - t), H, fang, 6)
T = group("Tongue")
N = group("Tine")


def tongue(t):
    return (
        head + F * (0.107 + t * 0.377) + Z * (-0.018 + 0.093 * t + 0.021 * sin(5 * t))
    )


tube(
    tongue,
    lambda t: 0.028 - 0.021 * t,
    lambda t: mix("Jaw", "Tongue", ease((t - 0.321) / 0.421)),
    fork,
    27,
    9,
)
for s in sides:
    p = tongue(1)
    arc(
        [
            p,
            p + 0.081 * F + 0.011 * s * X,
            p + 0.172 * F + 0.057 * s * X - 0.041 * Z,
            p + 0.243 * F + 0.083 * s * X - 0.101 * Z,
        ],
        lambda t: 0.0084 * (1.039 - t),
        lambda t: mix("Tongue", "Tine", ease(t / 0.31)),
        fork,
        21,
        6,
    )


def drop(p, r, w):
    arc([p + 0.09 * Z, p], lambda t: 0.0019 + r * t**7, w, water, 9, 7)
    oval(p, r * X, r * Y, 1.49 * r * Z, water, w, 13, 8)


drop(chin(0.847, 0.5) - 0.083 * Z, 0.0087, group("Dew"))

# Each fan is half a shallow, cupped frill. The tips of the two halves roll independently.
for s in sides:
    w = group(f"Fan.{s}")
    rain = group(f"Rain.{s}")

    def fan(t, v, d=0):
        a = 0.057 + v * (pi - 0.121)
        r = t * (1 + 0.029 * sin(13 * a))
        return cup + V(
            (
                s * 0.364 * r * sin(a),
                -0.247 * r * cos(a),
                -0.073
                + 0.173 * t * t
                + 0.044 * t * t * (-cos(a))
                + 0.009 * t * sin(a * 13)
                + d,
            )
        )

    def fw(t):
        return mix("Cup", f"Fan.{s}", ease(t / 0.761))

    grid(29, 73, lambda t, v: (fan(t, v), fw(t), (v, t)), chalice)
    grid(18, 47, lambda t, v: (fan(t, v, -0.009), fw(t), (v, t)), scale)
    for v in [0, 1]:
        tube(lambda t: fan(t, v), 0.005, fw, gold, 29)
    tube(lambda v: fan(1, v), 0.008, w, gold, 62)
    for j in range(14):
        v = (j + 0.138) / 14
        tube(
            lambda t: fan(t, v, 0.003), lambda t: 0.0024 + 0.0017 * t, fw, pearl, 19, 6
        )
        p = fan(1, v)
        bead(p, 0.007, w, gold)
        if j % 2:
            d = p + (0.041 + rand(-0.021, 0.014)) * s * X - rand(0.073, 0.137) * Z
            arc(
                [p, p + 0.024 * s * X - 0.011 * Z, d],
                lambda t: 0.021 * (1.012 - t),
                w,
                gold,
                9,
            )
            if j in [3, 7, 11]:
                drop(d - 0.081 * Z, 0.014, rain)
    for j in range(19):
        p = fan(rand(0.553, 0.939), rand(0.04, 0.966), 0.004)
        bead(p, rand(0.004, 0.011), w, water)
oval(cup - 0.049 * Z, 0.183 * X, 0.156 * Y, 0.018 * Z, water, C, 29, 11)
for i in range(2):
    ring(
        cup - 0.036 * Z,
        (0.071 + i * 0.034) * X,
        (0.058 + i * 0.029) * Y,
        0.0021,
        C,
        fang,
    )
# Bridge the roots of the two independent shells with a single translucent-looking seam.
for sign in sides:

    def keel(t, v):
        k = v * 2 - 1
        return cup + V(
            (
                0.035 * t * k,
                0.247 * sign * t,
                -0.075 + (0.166 + 0.044 * sign) * t * t - 0.012 * abs(k),
            )
        )

    grid(23, 9, lambda t, v: (keel(t, v), C, (t, v)), chalice)
    tube(lambda t: keel(t, 0.5) + 0.003 * Z, 0.004, C, gold, 19)
    for j in range(7):
        a = keel((j + 1) / 8, 0.5)
        bead(a + 0.004 * Z, 0.005, C, pearl)

# Two torn strips carry the flare down the nape.
for s in sides:

    def side(t, v):
        x = 28.7 + 3.5 * t
        a = scalePoint(x, s * 0.203)
        return a + (v**0.818) * (
            X * (0.183 * s * t + 0.026 * s * sin(19 * t))
            + Y * (0.071 * t)
            + Z * (0.043 * sin(14 * t) + 0.039 * t)
        )

    def skin(t):
        return weight(28.7 + 3.5 * t)

    grid(34, 13, lambda t, v: (side(t, v), skin(t), (v, t)), scale)
    tube(lambda t: side(t, 1), 0.0041, skin, gold, 31)
    for j in range(9):
        t = (j + 0.29) / 9
        p = side(t, 1)
        d = p + 0.042 * s * X - 0.082 * Z
        arc(
            [p, p + 0.031 * s * X - 0.017 * Z, d],
            lambda t: 0.019 * (1.013 - t),
            skin(t),
            scale,
            9,
        )
        if j % 3 == 0:
            drop(d - 0.077 * Z, 0.009, skin(t))

mesh.finish("Elian's sleepless cure")
counts = dict(Idle=132, Move=54, Attack=97, Hit=28, Victory=114, Yield=91)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 97, b / 97, c / 97, d / 97)

    step = float(name == "Move")
    test = cue(2, 14, 21, 43)
    bank = cue(12, 23, 29, 48)
    strike = cue(31, 49, 49.01, 76)
    recoil = cue(53, 62, 71, 93)
    hit = beat("Hit", 0, 0.236, 0.323, 0.677)
    buckle = beat("Hit", 0.277, 0.48, 0.711, 1)
    proud = beat("Victory", 0.017, 0.337, 0.713, 0.972)
    sip = beat("Victory", 0.159, 0.536, 0.604, 0.827)
    bow = beat("Yield", 0.072, 0.824)
    heavy = beat("Yield", 0.351, 0.947)
    breath = sin(p) * (1 - strike)
    key(
        "Root",
        Q(),
        V(
            (
                0.019 * breath + 0.034 * step * cos(p) - 0.028 * hit,
                0.014 * breath - 0.113 * strike + 0.062 * hit,
                0,
            )
        ),
    )
    for j, n in enumerate(coils):
        k = j / 13
        m = (1 - k) ** 0.57
        phase = p - j * 0.514
        key(
            n,
            Q(
                Z,
                m
                * (
                    0.061 * sin(phase)
                    + 0.161 * step * cos(phase)
                    + 0.144 * test
                    - 0.196 * strike
                    + 0.112 * hit
                    + 0.093 * proud
                    - 0.144 * bow
                ),
            ),
            V(
                (
                    0.038 * m * sin(phase)
                    + 0.102 * step * m * cos(phase)
                    + 0.063 * m * test
                    - 0.084 * m * strike
                    - 0.072 * hit * m,
                    0.031 * m * cos(phase)
                    + 0.117 * step * m * sin(phase)
                    + 0.093 * m * strike
                    - 0.051 * m * proud,
                    0,
                )
            ),
        )
    turn = Q()
    for j in range(5):
        phase = p - j * 0.421
        lean = [-0.283, -0.279, 0.201, 0.263, -0.013][j] * bank + [
            0.516,
            0.351,
            0.241,
            -0.144,
            -0.189,
        ][j] * strike
        lean += [0.392, 0.341, 0.264, 0.108, -0.053][j] * bow
        q = Q(
            X,
            0.036 * breath
            + 0.029 * step * sin(phase)
            + lean
            - 0.087 * recoil
            - 0.102 * hit
            + 0.104 * buckle
            - 0.063 * proud
            + 0.146 * sip,
        )
        q = q @ Q(
            Y,
            0.051 * sin(phase) * (1 - strike)
            + 0.054 * step * sin(phase)
            - 0.094 * test
            + 0.114 * bank
            - 0.167 * hit
            + 0.081 * proud * sin(2 * phase)
            + 0.069 * heavy,
        )
        key(
            f"Lift.{j}",
            q,
            V(
                (
                    0.007 * step * sin(phase),
                    -0.044 * strike + 0.021 * recoil,
                    0.011 * breath
                    + 0.024 * bank
                    - 0.021 * strike
                    + 0.017 * proud
                    - 0.068 * bow,
                )
            ),
        )
        turn = turn @ q
    aim = Q(
        Z,
        0.169 * breath
        + 0.128 * step
        - 0.394 * test
        + 0.288 * bank
        - 0.163 * recoil
        + 0.317 * hit
        + 0.469 * proud * sin(p)
        - 0.379 * bow,
    ) @ Q(
        X,
        -0.086
        + 0.063 * breath
        + 0.101 * step
        - 0.209 * test
        - 0.277 * bank
        + 0.262 * strike
        - 0.236 * recoil
        + 0.167 * hit
        - 0.184 * proud
        + 0.471 * sip
        + 0.283 * heavy,
    )
    key("Head", turn.inverted() @ aim)
    jaw = Q(
        X,
        0.384
        + 0.101 * breath
        + 0.114 * step
        + 0.161 * test
        - 0.294 * bank
        + 0.321 * strike
        + 0.126 * hit
        - 0.131 * buckle
        + 0.133 * proud
        - 0.217 * sip
        - 0.282 * heavy,
    )
    key("Jaw", jaw)
    key(
        "Tongue",
        Q(
            X,
            -0.17
            + 0.129 * cos(p * 3)
            + 0.084 * step
            - 0.137 * test
            - 0.246 * strike
            + 0.163 * recoil
            - 0.147 * proud
            + 0.083 * bow,
        ),
        V(
            (
                0.016 * breath,
                -0.027 * breath + 0.051 * bank - 0.099 * strike + 0.046 * hit,
                0.017 * breath,
            )
        ),
    )
    key(
        "Tine",
        Q(
            Z,
            0.129 * sin(3 * p)
            + 0.163 * step
            + 0.101 * bank
            - 0.113 * strike
            + 0.217 * hit
            + 0.191 * proud
            - 0.137 * bow,
        )
        @ Q(X, 0.134 * cos(4 * p) - 0.119 * test - 0.227 * strike + 0.14 * recoil),
    )
    key(
        "Dew",
        (aim @ jaw).inverted()
        @ Q(X, 0.177 * breath - 0.296 * strike + 0.171 * hit + 0.293 * step * cos(p)),
    )
    level = Q(
        X,
        0.053 * sin(p + 0.6)
        + 0.117 * step * cos(p)
        - 0.209 * bank
        + 0.347 * strike
        - 0.163 * recoil
        + 0.18 * hit
        - 0.273 * proud
        + 0.373 * sip
        - 0.197 * heavy,
    )
    key("Cup", turn.inverted() @ level)
    for s in sides:
        fan = Q(
            Y,
            s
            * (
                0.073 * sin(p + s * 0.7)
                - 0.063 * step
                + 0.131 * test
                - 0.239 * bank
                + 0.281 * strike
                - 0.177 * recoil
                + 0.212 * hit
                - 0.163 * proud
                + 0.342 * heavy
            ),
        )
        key(f"Fan.{s}", fan)
        key(
            f"Rain.{s}",
            (level @ fan).inverted()
            @ Q(
                X,
                0.134 * sin(p + s * 0.54)
                + 0.117 * step
                - 0.213 * test
                + 0.189 * strike
                - 0.157 * hit
                + 0.182 * proud,
            ),
        )


bake(rig, tuple(counts.values()), pose)
