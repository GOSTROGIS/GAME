"""Venna Sallow • Widow of the salt train. Blender 4.3 -- model.glb."""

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
    "Venna Sallow", bpy.data.armatures.new("Salt Waste")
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
rng = random.Random(181351)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.162, 2.394))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.138, 0, 1.05))
    knee = V((s * 0.181, -0.051, 0.578))
    ankle = V((s * 0.208, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.287, 0, 1.656))
    elbow = V((s * 0.413, -0.062, 1.298))
    wrist = V((-0.486, -0.251, 1.23)) if s < 0 else V((0.549, -0.411, 1.788))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
    p = head + s * 0.107 * X - 0.015 * Y
    joint(f"Lock.{s}", p, p - 0.13 * Z, "Head")

for s in sides:
    p = arms[s][2]
    joint(f"Cuff.{s}", p, p + 0.068 * Z, f"Forearm.{s}")
    for j in range(4):
        q = p + 0.036 * s * X + 0.036 * F - (0.035 + 0.024 * j) * Z
        m = q + 0.052 * F
        joint(f"Sign.{s}.{j}", q, m, f"Hand.{s}")
        joint(f"Tip.{s}.{j}", m, m + 0.044 * F, f"Sign.{s}.{j}")
    q = p - 0.039 * s * X - 0.025 * Z
    joint(f"Thumb.{s}", q, q - 0.051 * Z + 0.031 * F, f"Hand.{s}")


def post(a, b, r, w, m, k=13, end=None):
    d = (b - a).normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)

    def at(t, v):
        u, p = profile(
            [(0, 0.001), (0, 0.934), (0.052, 1), (0.94, 1), (1, 0.94), (1, 0.001)], t
        )
        return (
            a.lerp(b, u)
            + p
            * (r if end is None else r + (end - r) * u)
            * (x * cos(v * tau) + y * sin(v * tau)),
            w,
            (t, v),
        )

    grid(5, k, at, m)


def block(q, x, y, z, w, m):
    def edge(t, v):
        l, r = profile(
            [(-1, 0.001), (-1, 0.841), (-0.88, 1), (0.88, 1), (1, 0.841), (1, 0.001)], t
        )
        u = cos(v * tau)
        a = sin(v * tau)
        square = lambda b: (1 if b > 0 else -1) * abs(b) ** 0.291
        return q + l * z + r * (x * square(u) + y * square(a)), w, (v, t)

    grid(5, 8, edge, m, x.cross(y).dot(z) < 0)


grip = arms[-1][2] + 0.043 * F - 0.083 * Z
rack = arms[1][2] + 0.043 * F - 0.083 * Z
pan = rack + 0.396 * X + 0.632 * Z
joint("Scale", rack, rack + 0.113 * Z, "Hand.1")
joint("Pan", pan, pan - 0.271 * Z, "Scale")
q = grip - 0.043 * Z
for s in sides:
    joint(f"Boot.{s}", q, q - 0.317 * Z, "Hand.-1")
    p = head + 0.121 * s * X + 0.041 * Y
    joint(f"Ear.{s}", p, p + 0.093 * s * X + 0.071 * Z, "Head")
    p = V((0.13 * s, 0.334, 2.027))
    joint(f"Veil.{s}", p, p + 0.221 * Y - 0.298 * Z, "Chest")
joint("Lip", head + 0.244 * F - 0.131 * Z, head + 0.356 * F - 0.163 * Z, "Head")
joint("Pennant", root + 0.248 * F + 0.113 * Z, root + 0.288 * F - 0.231 * Z, "Root")


mesh.sculpt()
panel = mesh.front = paint(
    "Salt train",
    Path(__file__).resolve().parents[3] / "site/factions/pelt_court/venna_sallow.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.79
shader.inputs["Specular IOR Level"].default_value = 0.206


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


sable = finish("Kohl", (0.009, 0.006, 0.004))
tear = finish("Obsidian", (0.008, 0.008, 0.008), 0.48, 0.137)
amber = finish("Topaz", (0.34, 0.124, 0.026), 0.26, 0.27)
eye = finish("Umber iris", (0.041, 0.022, 0.011), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.109, 0.037, 0.012))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.432, 0.202, 0.052), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


def uv(x, y):
    return (x / 573, 1 - y / 860)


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


skin = finish("Hands", (0.271, 0.124, 0.064))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Tawny guard hairs", (0.298, 0.193, 0.125))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")

frame = finish("Assay brass", (0.453, 0.257, 0.076), 0.818, 0.29)
lens = finish("Miners gilt", (0.733, 0.371, 0.108), 0.663, 0.239)
nail = finish("Horn shoe", (0.119, 0.074, 0.044), 0.271, 0.451)
wine = finish("Salt cochineal", (0.286, 0.017, 0.008), 0.023, 0.779)
boot = finish("Salt hide", (0.086, 0.037, 0.017), 0.136, 0.567)
white = finish("Milk lashes", (0.878, 0.805, 0.712), 0.016, 0.432)
salt = finish("Widow salt", (0.956, 0.747, 0.661), 0.201, 0.342, 0.343)
fleece = finish("Bactrian flax", (0.472, 0.261, 0.123))
down = finish("Apricot", (0.598, 0.364, 0.219))
soft = finish("Muzzle", (0.344, 0.189, 0.107))


# Continuous frontal sculpture from poll to convex muzzle, with a
# lateral depression beneath each brow and a median split in the lip.
def skull(t, v):
    d, z, x, h = profile(
        [
            (-0.181, 0.034, 0.001, 0.001),
            (-0.159, 0.028, 0.084, 0.107),
            (-0.121, 0.021, 0.126, 0.152),
            (-0.052, 0.01, 0.143, 0.168),
            (0.02, 0.007, 0.151, 0.168),
            (0.081, 0.001, 0.147, 0.154),
            (0.126, -0.014, 0.123, 0.139),
            (0.177, -0.017, 0.111, 0.126),
            (0.221, -0.026, 0.112, 0.111),
            (0.251, -0.038, 0.105, 0.103),
            (0.288, -0.057, 0.109, 0.09),
            (0.338, -0.071, 0.095, 0.075),
            (0.366, -0.068, 0.066, 0.057),
            (0.375, -0.068, 0.001, 0.001),
        ],
        t,
    )
    a = tau * v

    def g(x):
        return 2.71828 ** (-x * x)

    q = x * sin(a)
    b = z + h * cos(a)
    ridge = g((d - 0.09) / 0.064) * (
        0.014 * g((b - 0.072) / 0.029) - 0.016 * g((b - 0.029) / 0.025)
    )
    q += sin(a) * ridge
    d -= 0.033 * g(q / 0.013) * g((d - 0.361) / 0.058) * g((b + 0.098) / 0.062)
    return head + V((q, -d, b)), H, uv(323 + 10 * sin(a), 105 + 39 * t + 6 * cos(a))


grid(58, 76, skull, panel, True)
M = group("Lip")
oval(head + 0.241 * F - 0.153 * Z, 0.094 * X, 0.124 * Y, 0.041 * Z, soft, M, 27, 16)
arc(
    [
        head + 0.381 * F - 0.067 * Z,
        head + 0.358 * F - 0.108 * Z,
        head + 0.342 * F - 0.139 * Z,
    ],
    0.004,
    H,
    fold,
    13,
)
# Long camel ears, inset nostrils and fine white lashes.
for s in sides:
    q = head + s * 0.044 * X + 0.314 * F - 0.101 * Z
    oval(q, 0.056 * X, 0.072 * Y, 0.056 * Z, soft, H, 25, 16)
    p = head + s * 0.043 * X + 0.329 * F - 0.031 * Z
    arc(
        [
            p + 0.016 * s * X - 0.019 * F + 0.018 * Z,
            p + 0.035 * F,
            p + 0.044 * F - 0.019 * Z,
            p - 0.024 * s * X + 0.057 * F - 0.031 * Z,
        ],
        lambda t: 0.008 * sin(pi * t),
        H,
        fold,
        23,
    )
    arc(
        [
            p + 0.037 * s * X - 0.022 * F + 0.021 * Z,
            p + 0.041 * F + 0.013 * Z,
            p + 0.049 * F - 0.006 * Z,
            p - 0.019 * s * X + 0.056 * F - 0.026 * Z,
        ],
        lambda t: 0.014 * sin(pi * t),
        H,
        soft,
        23,
    )
    arc(
        [
            q - 0.041 * s * X + 0.023 * F - 0.049 * Z,
            q + 0.046 * F - 0.044 * Z,
            q + 0.037 * s * X - 0.011 * F - 0.046 * Z,
            q + 0.048 * s * X - 0.057 * F - 0.034 * Z,
        ],
        0.004,
        M,
        fold,
        21,
    )
    for j in range(14):
        a = rand(0.13, 1.25)
        r = q + 0.05 * cos(a) * s * X + 0.059 * sin(a) * F + rand(-0.026, 0.016) * Z
        arc(
            [
                r,
                r + 0.013 * s * X + 0.013 * F,
                r + 0.021 * s * X + 0.016 * F - 0.012 * Z,
            ],
            lambda t: 0.0014 * (1 - t),
            H,
            linen,
            6,
            4,
        )
    p = head + 0.104 * s * X + 0.128 * F + 0.021 * Z
    out = (0.712 * s * X + 0.702 * F).normalized()
    side = 0.712 * F - 0.702 * s * X
    oval(p, 0.047 * s * side, 0.029 * out, 0.043 * Z, fold, H, 23, 17)
    center = p + 0.016 * out
    oval(center, 0.031 * s * side, 0.024 * out, 0.028 * Z, tear, H, 26, 18)
    oval(center + 0.019 * out, 0.021 * s * side, 0.006 * out, 0.019 * Z, eye, H, 18, 12)
    ring(center + 0.0241 * out, 0.015 * side, 0.013 * Z, 0.0013, H, amber, 22)
    oval(
        center + 0.025 * out, 0.014 * s * side, 0.002 * out, 0.009 * Z, sable, H, 21, 12
    )
    bead(center + 0.026 * out + 0.006 * side + 0.008 * Z, 0.0031, H, white)
    bead(center + 0.024 * out - 0.007 * side + 0.007 * Z, 0.0016, H, pearl)

    def lid(t, j):
        return (
            center
            + 0.038 * side * cos(pi * t)
            + (0.006 + 0.015 * sin(pi * t)) * out
            + (0.009 * cos(pi * t) + (0.019 if j else -0.023) * sin(pi * t)) * Z
        )

    for i in [0, 1]:
        tube(lambda t: lid(t, i), lambda t: 0.006 + 0.003 * sin(pi * t), H, skin, 29, 8)
        tube(lambda t: lid(t, i) + 0.006 * out, 0.0028, H, sable, 26, 6)
    for j in range(30):
        t = 0.081 + 0.897 * j / 29
        a = lid(t, 1) + 0.006 * out + 0.002 * Z
        r = 0.022 + 0.068 * t + 0.004 * sin(19 * j)
        arc(
            [
                a,
                a + 0.022 * out + 0.003 * Z,
                a + 0.046 * out - r * 0.563 * side + 0.011 * Z,
                a + 0.052 * out - r * side + (0.016 + 0.041 * t) * Z,
            ],
            lambda t: 0.00174 * (1 - t * t),
            H,
            white if j % 4 else pearl,
            13,
            5,
        )
    for j in range(12):
        a = lid(0.161 + 0.66 * j / 11, 0)
        arc(
            [
                a,
                a + 0.013 * out - 0.006 * Z,
                a + 0.014 * out - 0.013 * Z - 0.012 * side,
            ],
            0.001,
            H,
            hair,
            7,
            4,
        )
    if s < 0:
        a = lid(0.426, 0) + 0.005 * out
        arc(
            [
                a,
                a - 0.011 * out - 0.022 * Z,
                a - 0.032 * out - 0.048 * Z,
                a - 0.035 * out - 0.077 * Z,
            ],
            0.0013,
            H,
            salt,
            14,
        )
        oval(a - 0.035 * out - 0.078 * Z, 0.003 * X, 0.003 * Y, 0.006 * Z, salt, H)
    p = head + 0.166 * s * X + 0.027 * Y + 0.044 * Z
    E = group(f"Ear.{s}")
    d = 0.781 * s * X + 0.628 * Z
    e = 0.628 * s * X - 0.781 * Z
    oval(p, 0.079 * s * d, 0.034 * F, 0.044 * e, fleece, E, 17, 13)
    oval(p + 0.019 * F, 0.062 * s * d, 0.019 * F, 0.032 * e, fold, E, 17, 13)
    for i in range(23):
        t = tau * i / 23
        q = p + 0.065 * cos(t) * d + 0.037 * sin(t) * e + 0.018 * F
        arc(
            [q, q + 0.013 * F, q + 0.019 * F - 0.013 * Z],
            lambda t: 0.006 * (1 - t),
            E,
            down,
            7,
            4,
        )


# Neck line sweeps forwards from between the fulcrum of the humps
# and the neck opening, narrowing underneath the camel jaw.
def neck(t, v):
    z, y, r, h = profile(
        [
            (1.589, 0.026, 0.156, 0.172),
            (1.728, -0.039, 0.151, 0.146),
            (1.959, -0.091, 0.128, 0.139),
            (2.166, -0.109, 0.104, 0.122),
            (2.31, -0.161, 0.114, 0.126),
            (2.439, -0.179, 0.093, 0.109),
        ],
        t,
    )
    a = tau * v
    ripple = 0.008 * cos(19 * a + t * 5) + 0.006 * sin(11 * a - t * 6)
    p = V(((r + ripple) * sin(a), y - (h + ripple) * cos(a), z))
    return (
        p,
        mix("Chest", "Head", ease((t - 0.298) * 1.489)),
        uv(314 + 15 * sin(a), 178 - 74 * t),
    )


grid(28, 41, neck, panel)


def wisp(p, d, w, m, r=0.009):
    u = rand(0.017, 0.031)
    a = rand(-0.027, 0.027)
    arc(
        [
            p,
            p + 0.313 * d + 0.017 * F + a * X,
            p + 0.726 * d + u * F - 0.39 * a * X,
            p + d + u * F + a * X,
        ],
        lambda t: r * (1 - 0.981 * t),
        w,
        m,
        9,
        4,
    )


for i in range(116):
    p, w, _ = neck(rand(0.263, 0.869), rand(-0.239, 0.239))
    wisp(
        p,
        -rand(0.074, 0.227) * Z,
        w,
        rng.choice([hair, linen, fleece, straw, floss]),
        0.012,
    )
for j in range(69):
    x = rand(-0.101, 0.084)
    p = head + x * X + rand(-0.021, 0.081) * F + 0.11 * Z
    u = rand(-0.032, 0.07)
    h = rand(0.054, 0.103) - abs(x) * 0.431
    a = rand(0.043, 0.076)
    arc(
        [
            p,
            p + 0.034 * F + 0.044 * Z,
            p + u * X + 0.017 * F + h * Z,
            p + u * X + a * F + (h + 0.017) * Z,
            p + 0.029 * X + (a + 0.022) * F + (h - 0.019) * Z,
            p - 0.031 * X + (a + 0.009) * F + 0.042 * Z,
        ],
        lambda t: 0.009 * (1 - t * t),
        H,
        rng.choice([fleece, hair, floss, linen]),
        14,
        5,
    )
# Two distinct peaks in the saddle. Tangled guard hairs protect the ridge.
for i in range(2):
    p = V((0, 0.233 + 0.399 * i, 1.573 - 0.052 * i))
    textile(p, 0.219 * X, 0.241 * Y, 0.531 * Z, torso, (227, 148), 29, 21)
    ring(p + 0.028 * Z, 0.231 * X, 0.248 * Y, 0.017, torso, leather, 33)
    for j in range(66):
        a = rand(0.178, 0.951)
        v = tau * j / 66
        q = (
            p
            + 0.21 * sin(a) * sin(v) * X
            + 0.228 * sin(a) * cos(v) * Y
            + 0.501 * cos(a) * Z
        )
        d = 0.131 * sin(v) * X + 0.139 * cos(v) * Y
        arc(
            [
                q,
                q + 0.082 * Z,
                q + 0.697 * d + 0.087 * Z,
                q + d - 0.019 * Z,
                q + 1.109 * d - 0.094 * Z,
            ],
            lambda t: 0.016 * (1 - 0.982 * t),
            torso,
            rng.choice([hair, fleece, floss, straw]),
            9,
            5,
        )
for s in sides:
    # Air catches both torn panels. The centre line dips between the peaks.
    def veil(t, v):
        x, y, z = profile(
            [
                (0.023, -0.149, 2.573),
                (0.062, 0.038, 2.43),
                (0.091, 0.262, 2.162),
                (0.068, 0.447, 1.889),
                (0.169, 0.631, 2.092),
                (0.194, 0.866, 1.765),
                (0.257, 1.113, 1.371),
                (0.318, 1.261, 1.23),
            ],
            t,
        )
        x += v * (0.149 + 0.271 * t) + 0.027 * sin(25 * v + 11 * t)
        z -= v * (0.113 + 0.645 * t) + 0.028 * sin(v * 23 + t * 3)
        y += t**7 * (0.041 * sin(41 * v) + 0.143 * sin(7 * v))
        p = V((s * x, y, z))
        return (
            p,
            mix("Head", f"Veil.{s}", ease(t * 2.486)),
            uv(216 + 16 * v, 91 + 47 * t),
        )

    grid(44, 29, veil, panel, s < 0)
    tube(lambda t: veil(t, 0.993)[0], 0.006, lambda t: veil(t, 0.993)[1], wine, 41)
    tube(lambda t: veil(t, 0.091)[0], 0.003, lambda t: veil(t, 0.091)[1], copper, 41)
    for j in range(17):
        p, w, _ = veil(0.992, j / 17)
        arc(
            [
                p,
                p + 0.082 * Y + 0.029 * s * X,
                p + 0.141 * Y - 0.052 * Z,
                p + rand(0.145, 0.224) * Y - 0.089 * Z,
            ],
            lambda t: 0.008 * (1 - 0.97 * t),
            w,
            wine,
            9,
            4,
        )

    def edge(t):
        return path(
            [
                head + 0.182 * Z + 0.031 * F,
                head + 0.091 * s * X + 0.154 * Z + 0.053 * F,
                head + 0.146 * s * X + 0.062 * Z,
                head + 0.137 * s * X + 0.054 * F - 0.158 * Z,
                head + 0.181 * s * X + 0.094 * F - 0.383 * Z,
            ],
            t,
        )

    tube(edge, 0.019, H, wine, 29)
    tube(lambda t: edge(t) + 0.018 * F, 0.004, H, lens, 28)
    for j in range(12):
        u = j / 12
        ring(edge(u) + 0.021 * F, 0.013 * X, 0.017 * Z, 0.003, H, frame, 11, 4)
    for j in range(2):
        p = edge(0.863 + 0.099 * j)
        w = group(f"Lock.{s}")
        arc(
            [p, p - 0.071 * Z + 0.019 * s * X, p - 0.133 * Z + 0.021 * F],
            0.003,
            w,
            frame,
            9,
            5,
        )
        oval(p - 0.132 * Z + 0.021 * F, 0.016 * X, 0.009 * Y, 0.029 * Z, lens, w)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.284, 0.231, 0.904),
            (0.269, 0.218, 1.087),
            (0.229, 0.175, 1.279),
            (0.239, 0.186, 1.411),
            (0.266, 0.211, 1.519),
            (0.268, 0.17, 1.608),
            (0.222, 0.156, 1.683),
            (0.147, 0.144, 1.726),
        ],
        u,
    )
    fold = 0.007 * sin(a * 17 + u * 7) + 0.004 * cos(31 * a - u * 11) + extra
    return V(
        (
            (x + fold) * sin(a),
            -(y + fold) * cos(a) - 0.017 - 0.018 * u,
            z + 0.044 * (1 - u) ** 7 * sin(3 * a),
        )
    )


def jw(t):
    return mix("Hem", "Chest", ease((t - 0.19) / 0.33))


grid(
    36,
    76,
    lambda u, v: (
        jerkin(u, tau * v),
        jw(u),
        uv(299 + 21 * sin(tau * v), 282 - 92 * u),
    ),
    panel,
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
            + 0.006 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.004 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), panel)
    return point, weights


# The split padded feet bend with the gait rather than the hem.
for s in sides:
    a, k, b = legs[s]
    leg, lw = limb(
        a,
        k,
        b,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.131, 0.128, 0.126, 0.099, 0.088, 0.097, 0.073, 0.064, 0.059],
        lambda t, v: uv(173 + 8 * sin(tau * v), 759 - 44 * t),
    )
    foot = group(f"Foot.{s}")
    oval(b + 0.026 * F - 0.044 * Z, 0.092 * X, 0.133 * Y, 0.067 * Z, skin, foot, 23, 13)
    for j in sides:
        q = b + 0.147 * F - 0.052 * Z + 0.053 * j * X
        oval(q, 0.059 * X, 0.119 * Y, 0.058 * Z, soft, foot, 19, 13)
        oval(
            q + 0.074 * F - 0.007 * Z,
            0.047 * X,
            0.048 * Y,
            0.041 * Z,
            nail,
            foot,
            15,
            11,
        )
        arc(
            [
                q + 0.033 * F - 0.047 * j * X,
                q + 0.111 * F - 0.02 * j * X,
                q + 0.098 * F + 0.011 * j * X + 0.029 * Z,
            ],
            0.003,
            foot,
            floss,
            9,
            5,
        )
    for j in range(27):
        v = j / 27
        p = leg(rand(0.788, 0.862), v)
        wisp(
            p,
            rand(0.073, 0.125) * (-Z + 0.361 * sin(tau * v) * X),
            group(f"Shin.{s}"),
            rng.choice([fleece, hair, linen]),
            0.013,
        )
    for i in range(3):

        def coat(t, v):
            a = s * (0.012 + 0.127 * i + (pi - 0.062 * i) * v)
            r = (
                0.235
                + 0.241 * t
                + 0.027 * i
                + 0.013 * sin(19 * a + 3 * t)
                + 0.008 * cos(36 * a - 8 * t)
            )
            z = (
                1.353
                - t * (0.998 - 0.144 * i + 0.089 * v)
                + 0.063 * sin(11 * v + 2 * i) * t
                + 0.019 * t * sin(49 * v)
            )
            p = V((r * sin(a), 0.113 * t - 0.967 * r * cos(a), z))
            return (
                p,
                mix("Root", f"Tail.{s}", ease(t * 1.343)),
                uv(197 + 47 * v, 427 + 124 * t - 12 * i),
            )

        grid(26, 39, coat, panel, s > 0)
        tube(
            lambda v: coat(0.937, v)[0],
            0.005,
            group(f"Tail.{s}"),
            [linen, copper, brass][i],
            41,
        )
        for j in range(16):
            p, w, _ = coat(0.989, (j + 0.5) / 16)
            arc(
                [
                    p,
                    p - 0.017 * Y - 0.031 * Z,
                    p + rand(-0.029, 0.029) * Y - rand(0.036, 0.074) * Z,
                ],
                0.004,
                w,
                linen if i == 0 else leather,
                6,
                4,
            )
    a, k, b = arms[s]
    arm, aw = limb(
        a,
        k,
        b,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.122, 0.139, 0.134, 0.113, 0.101, 0.117, 0.093, 0.081, 0.067],
        lambda t, v: uv(187 + 9 * cos(tau * v), 263 + 117 * t),
    )
    for j in range(3):
        u = 0.616 + 0.106 * j
        tube(
            lambda v: arm(u + 0.012 * cos(13 * v), v),
            0.009,
            aw(u),
            wine if j != 1 else copper,
            23,
        )

    def mantle(t, v):
        a = tau * v
        q = arm(0.074 + 0.427 * t, v)
        return (
            q + (0.026 + 0.041 * t) * V((s * cos(a), sin(a), 0)) - 0.139 * t * t * Z,
            aw(0.076 + 0.424 * t),
            uv(218 + 19 * v, 207 + 114 * t),
        )

    grid(24, 27, mantle, panel)
    tube(lambda t: mantle(0.849, t)[0], 0.009, aw(0.462), leather, 27)
    tube(lambda t: mantle(0.908, t)[0], 0.004, aw(0.453), frame, 27)
    p = V((s * 0.203, -0.156, 1.631))
    oval(p, 0.071 * X, 0.023 * Y, 0.071 * Z, frame, torso, 18, 9)
    ring(p + 0.021 * F, 0.061 * X, 0.061 * Z, 0.004, torso, lens, 21)
    for j in range(7):
        a = tau * j / 7
        bead(p + 0.046 * (cos(a) * X + sin(a) * Z) + 0.023 * F, 0.007, torso, wood)
    arc(
        [
            p,
            p + 0.079 * F - 0.091 * Z,
            p + 0.112 * F - 0.184 * Z,
            p + 0.112 * F - 0.231 * Z,
        ],
        0.004,
        torso,
        frame,
        11,
    )
    for i in range(6):
        q = p + 0.112 * F - 0.231 * Z
        arc([q, q + (0.019 - i * 0.006) * X - 0.071 * Z], 0.004, torso, lens, 4, 4)
for i in range(5):
    ring(
        V((0, -0.043, 1.099 + 0.036 * i)),
        0.284 * X,
        0.221 * Y,
        0.027,
        waist,
        boot if i % 2 else leather,
        39,
    )
    ring(
        V((0, -0.043, 1.117 + 0.036 * i)), 0.304 * X, 0.239 * Y, 0.003, waist, frame, 39
    )
for i in range(4):
    ring(
        V((0, -0.041, 1.637 + 0.031 * i)), 0.244 * X, 0.209 * Y, 0.026, torso, wine, 36
    )


def stole(t, v):
    x = 0.097 + 0.081 * t + (v - 0.5) * 0.218
    return (
        V(
            (
                x,
                -0.267 - 0.241 * t + 0.022 * sin(t * 12 + v * 5),
                1.113 - 0.721 * t + 0.028 * cos(8 * v) * t * t,
            )
        ),
        group("Pennant"),
        uv(318 + 38 * v, 368 + 181 * t),
    )


grid(24, 15, stole, panel, True)
for v in [0.07, 0.93]:
    tube(lambda t: stole(t, v)[0], 0.004, group("Pennant"), frame, 23)
for j in range(9):
    p, w, _ = stole(0.948, j / 9)
    arc(
        [p, p - 0.013 * Y - 0.039 * Z, p - 0.015 * Y - 0.089 * Z], 0.003, w, frame, 7, 4
    )
    bead(p - 0.015 * Y - 0.089 * Z, 0.009, w, lens)
# Weigh-house harness wraps both humps and closes at the breast.
for i in range(2):
    p = V((0, 0.233 + 0.399 * i, 1.573 - 0.052 * i))
    for j in range(3):
        ring(
            p - 0.071 * j * Z,
            0.228 * X,
            0.251 * Y,
            0.013,
            torso,
            boot if j else brass,
            31,
        )
    for s in sides:
        q = p + 0.231 * s * X
        arc(
            [q, q - 0.219 * Z, q - 0.163 * Y - 0.258 * Z, V((0.216 * s, -0.103, 1.26))],
            0.024,
            torso,
            leather,
            19,
        )
        ring(q, 0.034 * Y, 0.034 * Z, 0.006, torso, frame, 16)
for i in range(3):
    arc(
        [
            V((-0.213, -0.137, 1.636)),
            V((-0.137, -0.234, 1.563)),
            V((0.12, -0.238, 1.461 - 0.044 * i)),
            V((0.238, -0.087, 1.409 - 0.054 * i)),
        ],
        0.018,
        torso,
        leather if i != 1 else brass,
        32,
    )
for j in range(7):
    p = V((0.078 + 0.015 * j, -0.261, 1.384 + 0.009 * j))
    arc([p, p - 0.043 * Z, p - 0.124 * Z + 0.023 * F], 0.003, torso, frame, 9)
    bead(p - 0.124 * Z + 0.023 * F, 0.008, torso, lens)


# Two empty boots, each shod and buckled, tied by the eyelets.
q = grip - 0.043 * Z
post(grip, q, 0.011, group("Hand.-1"), straw)
for s in sides:
    p = q + 0.094 * s * X - 0.432 * Z
    w = group(f"Boot.{s}")

    def upper(t, v):
        scale, z, d = profile(
            [
                (0.004, 0, 0),
                (0.921, 0.006, 0),
                (0.993, 0.027, 0),
                (0.971, 0.071, 0),
                (0.846, 0.103, 0.019),
                (0.699, 0.136, 0.039),
                (0.677, 0.246, 0.053),
                (0.801, 0.251, 0.052),
                (0.706, 0.246, 0.052),
                (0.612, 0.137, 0.041),
                (0.001, 0.101, 0.021),
            ],
            t,
        )
        return (
            p + V((0.087 * scale * sin(v * tau), 0.139 * scale * cos(v * tau) + d, z)),
            w,
            (t, v),
        )

    grid(20, 24, upper, boot)
    oval(p + 0.012 * Z, 0.087 * X, 0.139 * Y, 0.013 * Z, nail, w, 18, 9)
    for a in [0.249, 0.532, 0.663]:
        tube(lambda v: upper(a, v)[0], 0.008, w, leather, 23)
    for i in range(2):
        r = p + 0.071 * s * X + 0.056 * Y + (0.146 + 0.061 * i) * Z
        ring(r, 0.031 * Y, 0.019 * Z, 0.004, w, frame, 13, 5)
    for k in sides:
        r = p + 0.054 * k * X + 0.047 * Y + 0.223 * Z
        arc([r, r + 0.031 * Z + 0.012 * k * X, q], 0.004, w, straw, 11, 5)
    for i in range(4):
        r = p + (0.102 + 0.029 * i) * Z + (0.079 - 0.012 * i) * F
        arc(
            [r - 0.05 * X, r + 0.016 * F, r + 0.046 * X + 0.012 * Z],
            0.004,
            w,
            straw,
            9,
            5,
        )
    for j in range(17):
        v = 0.411 + rand(0, 0.193)
        bead(upper(rand(0.249, 0.34), v)[0], rand(0.002, 0.006), w, linen)
# A freight balance with one missing pan. Keep the arm rigid in her
# fingers, letting the suspended pan describe its own arc.
w = group("Scale")
post(rack - 1.428 * Z, rack + 0.828 * Z, 0.024, w, wood, 17, 0.029)
for z in [
    -1.429,
    -1.331,
    -0.867,
    -0.413,
    -0.207,
    0.191,
    0.393,
    0.587,
    0.686,
    0.739,
    0.802,
]:
    p = rack + z * Z
    post(p - 0.022 * Z, p + 0.019 * Z, 0.034, w, frame, 17)
    ring(p, 0.037 * X, 0.037 * Y, 0.009, w, lens, 17)
p = rack + 0.813 * Z
oval(p, 0.067 * X, 0.061 * Y, 0.084 * Z, frame, w, 14, 11)
for i in range(7):
    a = i * tau / 7
    d = cos(a) * X + sin(a) * Y
    arc(
        [p + 0.071 * Z, p + 0.067 * d, p + 0.049 * d - 0.069 * Z], 0.006, w, lens, 11, 5
    )
q = rack + 0.624 * Z
arc(
    [
        q - 0.114 * X - 0.046 * Z,
        q - 0.107 * X + 0.021 * Z,
        q,
        q + 0.264 * X + 0.079 * Z,
        pan,
        pan + 0.036 * X + 0.052 * Z,
    ],
    0.024,
    w,
    frame,
    34,
    9,
)
ring(pan, 0.023 * X, 0.031 * Z, 0.007, w, lens, 17)
w = group("Pan")
p = pan - 0.347 * Z
for j in range(3):
    a = j * tau / 3
    d = 0.166 * (cos(a) * X + sin(a) * Y)
    arc([pan, pan.lerp(p + d, 0.491) + 0.017 * d, p + d], 0.004, w, frame, 14, 5)
    for i in range(10):
        bead(pan.lerp(p + d, i / 10), 0.007, w, lens)


def dish(t, v):
    r, z = profile(
        [
            (0.001, -0.067),
            (0.082, -0.054),
            (0.153, -0.019),
            (0.167, 0),
            (0.159, 0.009),
            (0.132, -0.011),
            (0.093, -0.033),
            (0.001, -0.049),
        ],
        t,
    )
    return p + r * (cos(v * tau) * X + sin(v * tau) * Y) + z * Z, w, (t, v)


grid(12, 29, dish, frame)
ring(p, 0.167 * X, 0.167 * Y, 0.011, w, lens, 28)
oval(p, 0.141 * X, 0.141 * Y, 0.073 * Z, pearl, w)
for i in range(39):
    a = i * 2.394
    r = 0.14 * (i / 39) ** 0.672
    q = p + r * (cos(a) * X + sin(a) * Y) + (0.086 - 0.462 * r) * Z
    d = rand(0.009, 0.026)
    oval(q, d * X, d * Y, d * Z, salt, w, 5, 3)


# Curl each pair of phalanges about a separate knuckle. The thumb
# crosses the palm last, releasing the fist in reverse order.
for s in sides:
    q = arms[s][2]
    w = group(f"Hand.{s}")
    oval(q - 0.063 * Z, 0.059 * X, 0.038 * Y, 0.068 * Z, skin, w, 17, 11)
    oval(q, 0.058 * X, 0.056 * Y, 0.058 * Z, skin, group(f"Forearm.{s}"), 15, 9)
    for i in range(4):
        p = q + 0.036 * s * X + 0.036 * F - (0.035 + 0.024 * i) * Z
        m = p + 0.052 * F
        n = m + 0.044 * F
        sign = group(f"Sign.{s}.{i}")
        tip = group(f"Tip.{s}.{i}")
        arc([p, p + 0.024 * F + 0.014 * s * X, m], 0.0134, sign, skin, 9, 7)
        arc(
            [m, m + 0.021 * F + 0.009 * s * X, n],
            lambda t: 0.0131 - 0.0024 * t,
            tip,
            skin,
            9,
            7,
        )
        bead(m, 0.014, tip, skin)
        bead(n, 0.011, tip, skin)
        oval(
            n - 0.011 * F + 0.011 * s * X,
            0.0016 * X,
            0.008 * F,
            0.007 * Z,
            nail,
            tip,
            9,
            5,
        )
        arc([p, q + 0.052 * s * X - 0.054 * Z, q], 0.014, w, skin)
    thumb = group(f"Thumb.{s}")
    p = q - 0.039 * s * X - 0.025 * Z
    arc(
        [
            p,
            p + 0.039 * F - 0.012 * Z,
            p + 0.082 * F - 0.034 * Z,
            p + 0.091 * F - 0.042 * Z + 0.019 * s * X,
        ],
        lambda t: 0.019 - 0.006 * t,
        thumb,
        skin,
        14,
        8,
    )
    cuff = group(f"Cuff.{s}")
    axis = (arms[s][1] - q).normalized()
    normal = axis.cross(X).normalized()
    side = axis.cross(normal)
    for j in range(3):
        u = q + (0.021 + j * 0.014) * axis
        ring(u, 0.067 * normal, 0.067 * side, 0.009, cuff, linen if j else boot, 25, 6)
    for i in range(6):
        angle = i * 0.4 - 0.7
        p = q + 0.044 * axis + 0.071 * (cos(angle) * normal + sin(angle) * side)
        bead(p, 0.004, cuff, frame)


painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
painting.scale(456, 684)
painting.pack()
mesh.finish("Venna Sallow • Widow of the salt train")


counts = dict(Idle=178, Move=52, Attack=144, Hit=37, Victory=203, Yield=111)


def pose(name, t, p, key, beat):
    def mark(a, b, c, d):
        return beat("Attack", a / 144, b / 144, c / 144, d / 144)

    step = float(name == "Move")
    look = mark(1, 21, 27, 48)
    lift = mark(27, 46, 51, 74)
    draw = mark(44, 62, 65, 82)
    strike = mark(63, 82, 85, 109)
    pendulum = mark(68, 86, 88, 119)
    wind = mark(84, 107, 113, 143)
    hit = beat("Hit", 0, 0.217, 0.273, 0.587)
    shake = beat("Hit", 0.238, 0.515, 0.661, 0.978)
    win = beat("Victory", 0.039, 0.259, 0.764, 0.966)
    cradle = beat("Victory", 0.193, 0.397, 0.533, 0.797)
    weep = beat("Victory", 0.339, 0.559, 0.612, 0.844)
    lower = beat("Yield", 0.073, 0.881)
    rest = beat("Yield", 0.496, 0.986)
    w = sin(p)
    offset = V(
        (
            0.036 * w
            + 0.049 * step * cos(p)
            - 0.077 * look
            + 0.083 * draw
            - 0.121 * strike
            + 0.124 * hit
            + 0.045 * cradle,
            -0.023 * w
            + 0.137 * draw
            - 0.459 * strike
            - 0.147 * wind
            + 0.109 * hit
            + 0.098 * lower,
            -0.026
            - 0.014 * w
            - 0.057 * step
            - 0.028 * step * cos(2 * p)
            - 0.084 * draw
            - 0.113 * strike
            - 0.045 * hit
            - 0.119 * lower
            - 0.038 * weep,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        to = b + step * (0.226 * cos(phase) * F + 0.097 * max(0, sin(phase)) ** 2 * Z)
        top, bottom, slide = solve(a, k, b, a + offset, to, F + 0.183 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -0.089 - 0.041 * w - 0.177 * step - 0.156 * strike - 0.103 * lower))
    key(
        "Pennant",
        Q(
            X,
            -0.119
            - 0.113 * w
            - 0.232 * step
            - 0.123 * look
            - 0.228 * strike
            + 0.113 * wind
            - 0.117 * lower,
        )
        @ Q(Y, 0.086 * w - 0.231 * draw + 0.363 * strike - 0.163 * wind),
    )
    turn = Q(
        Z,
        -0.097 * w
        - 0.142 * step * sin(p)
        + 0.186 * look
        + 0.467 * draw
        - 0.552 * strike
        + 0.196 * wind
        + 0.357 * hit
        + 0.239 * cradle,
    ) @ Q(
        X,
        -0.014
        + 0.052 * w
        + 0.061 * step
        - 0.117 * draw
        + 0.197 * strike
        - 0.217 * hit
        + 0.182 * shake
        + 0.151 * cradle
        + 0.083 * weep
        + 0.427 * lower,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.169
            + 0.142 * cos(p)
            + 0.617 * look
            - 0.337 * draw
            + 0.376 * strike
            - 0.231 * wind
            - 0.511 * hit
            - 0.537 * win
            + 0.162 * cradle,
        )
        @ Q(
            X,
            0.023
            + 0.061 * sin(2 * p)
            + 0.184 * look
            - 0.157 * draw
            + 0.049 * strike
            - 0.257 * hit
            + 0.209 * shake
            + 0.376 * cradle
            + 0.193 * weep
            + 0.244 * rest,
        ),
    )
    key(
        "Lip",
        Q(
            X,
            0.051
            + 0.049 * w
            + 0.183 * hit
            + 0.097 * lift
            + 0.124 * strike
            + 0.246 * weep
            + 0.076 * weep * sin(11 * p)
            + 0.073 * rest,
        ),
    )
    for s, (a, k, b) in arms.items():
        key(
            f"Lock.{s}",
            Q(Y, s * 0.074 * sin(2 * p + s))
            @ Q(
                X,
                0.057 * cos(p + s)
                + 0.181 * look
                - 0.123 * strike
                - 0.167 * hit
                + 0.146 * cradle,
            ),
        )
        key(
            f"Ear.{s}",
            Q(
                Z,
                s
                * (
                    0.112 * cos(3 * p + s)
                    + 0.414 * look
                    - 0.491 * hit
                    - 0.413 * draw
                    + 0.331 * strike
                    - 0.231 * weep
                ),
            )
            @ Q(Y, s * (0.184 * step + 0.491 * rest + 0.341 * weep)),
        )
        key(
            f"Veil.{s}",
            Q(Z, 0.119 * sin(p + s) - 0.181 * draw + 0.247 * strike - 0.164 * wind)
            @ Q(
                X,
                0.079 * sin(p + s)
                + 0.159 * step
                + 0.189 * pendulum
                - 0.083 * hit
                + 0.121 * cradle
                + 0.168 * lower,
            ),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.031
                    + 0.021 * sin(p + s)
                    + 0.097 * step
                    + 0.131 * strike
                    + 0.119 * lower
                ),
            )
            @ Q(X, 0.051 * cos(p + s) + 0.216 * step + 0.097 * strike + 0.094 * lower),
        )
        start = chest + turn @ (a - chest)
        if s > 0:
            move = V(
                (
                    0.037 * w
                    + 0.087 * look
                    + 0.113 * lift
                    + 0.097 * draw
                    - 0.651 * strike
                    - 0.087 * wind
                    + 0.173 * hit
                    + 0.067 * win
                    + 0.123 * lower,
                    -0.079
                    + 0.084 * step * cos(p)
                    - 0.126 * look
                    - 0.111 * lift
                    + 0.287 * draw
                    - 0.721 * strike
                    - 0.291 * wind
                    - 0.187 * hit
                    - 0.126 * win
                    - 0.119 * lower,
                    0.057
                    + 0.041 * w
                    + 0.051 * look
                    + 0.169 * lift
                    + 0.043 * draw
                    - 0.507 * strike
                    + 0.101 * wind
                    + 0.091 * hit
                    + 0.128 * win
                    - 0.034 * lower,
                )
            )
            rot = (
                Q(
                    X,
                    -0.091
                    + 0.069 * w
                    + 0.114 * look
                    - 0.261 * lift
                    + 0.967 * strike
                    + 0.284 * wind
                    - 0.347 * hit
                    - 0.127 * win
                    + 0.687 * lower,
                )
                @ Q(
                    Z,
                    0.079 * w
                    - 0.159 * look
                    + 0.179 * draw
                    - 1.481 * strike
                    - 0.541 * wind
                    + 0.179 * hit
                    + 0.201 * cradle,
                )
                @ Q(
                    Y,
                    -0.043
                    - 0.049 * w
                    + 0.138 * lift
                    + 0.187 * draw
                    + 0.627 * strike
                    + 0.186 * wind
                    + 0.437 * hit
                    + 0.169 * win
                    + 0.496 * lower,
                )
            )
        else:
            move = V(
                (
                    0.043 * w
                    + 0.193 * look
                    - 0.097 * lift
                    + 0.187 * draw
                    - 0.186 * strike
                    - 0.092 * wind
                    - 0.091 * hit
                    + 0.244 * win
                    + 0.113 * cradle
                    - 0.103 * lower,
                    -0.089
                    - 0.136 * step * cos(p)
                    - 0.235 * look
                    + 0.103 * lift
                    - 0.146 * draw
                    + 0.136 * strike
                    - 0.087 * wind
                    - 0.077 * hit
                    - 0.231 * win
                    - 0.146 * cradle
                    - 0.093 * lower,
                    0.026
                    + 0.041 * w
                    + 0.214 * look
                    + 0.097 * draw
                    + 0.132 * strike
                    + 0.131 * wind
                    + 0.139 * hit
                    + 0.387 * win
                    + 0.249 * cradle
                    - 0.147 * lower,
                )
            )
            rot = Q(
                Z,
                0.057 * w
                + 0.139 * look
                + 0.229 * draw
                - 0.217 * strike
                + 0.167 * wind
                - 0.171 * hit
                + 0.272 * cradle,
            ) @ Q(
                X,
                0.051 * w
                - 0.157 * look
                - 0.114 * draw
                + 0.171 * strike
                - 0.121 * wind
                + 0.109 * hit
                - 0.101 * cradle
                + 0.171 * lower,
            )
        target = b + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (b - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, b, start, target, s * 0.531 * X + 0.183 * Y - 0.527 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rot, target - b)
        key(f"Cuff.{s}", Q())
        for i in range(4):
            squeeze = (
                0.679
                + 0.026 * cos(p + i)
                + 0.019 * i
                + 0.131 * look
                + 0.109 * draw
                + 0.123 * strike
                + 0.087 * hit
                - 0.092 * win
                + 0.153 * cradle
            )
            key(f"Sign.{s}.{i}", Q(Z, -s * squeeze))
            key(f"Tip.{s}.{i}", Q(Z, -s * 1.843 * squeeze))
        key(
            f"Thumb.{s}",
            Q(Y, -s * (0.091 + 0.044 * strike - 0.094 * win + 0.161 * cradle)),
        )
        key(
            f"Boot.{s}",
            Q(
                Y,
                0.069 * sin(2 * p + s)
                + 0.161 * look
                - 0.263 * draw
                + 0.176 * strike
                - 0.181 * wind
                - 0.215 * hit
                + 0.131 * cradle,
            )
            @ Q(
                X,
                0.157 * cos(p + s * 0.541)
                + 0.276 * look
                - 0.271 * draw
                + 0.331 * strike
                - 0.163 * wind
                + 0.116 * hit
                + 0.159 * cradle,
            ),
        )
    key("Scale", Q())
    key(
        "Pan",
        Q(
            X,
            0.121 * cos(2 * p)
            + 0.141 * look
            - 0.279 * draw
            + 0.647 * strike
            - 0.517 * wind
            + 0.384 * hit
            + 0.236 * win
            - 0.311 * lower,
        )
        @ Q(
            Y,
            -0.067 * w
            + 0.219 * look
            - 0.246 * lift
            + 0.134 * draw
            + 0.817 * pendulum
            - 0.296 * wind
            - 0.284 * hit
            + 0.133 * cradle,
        ),
    )


bake(rig, tuple(counts.values()), pose)
