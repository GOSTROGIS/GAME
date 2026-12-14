"""Sidra Weft • Penny Mourners. Blender 4.3 -- sidra_weft/model.glb.
Original construction. All surface maps and the complete skeleton are authored here.
"""

import bpy, sys, random, numpy as np
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import V, Q, X, Y, Z, bake

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as h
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
)

F = -Y
sides = (-1, 1)
rng = random.Random(63043)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Sidra Weft", bpy.data.armatures.new("Penny Mourners")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones


def p(x, d, z):
    return x * X + d * F + z * Z


root = p(0, -0.018, 0.964)
chest = p(0, 0.021, 1.183)
head = p(0.009, 0.094, 1.761)
jaw = head + p(0, 0.031, -0.046)
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.132 * Z, "Chest")
joint("Jaw", jaw, jaw + 0.092 * F - 0.053 * Z, "Head")
legs = {}
arms = {}
for s in sides:
    a = p(0.111 * s, -0.005, 0.923)
    k = p(0.162 * s, 0.069 - 0.039 * s, 0.543)
    b = p(0.174 * s, -0.038 - 0.104 * s, 0.123)
    legs[s] = a, k, b
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b + 0.166 * F, f"Shin.{s}")
    a = p(0.224 * s, 0.025, 1.503)
    k = p(s * 0.341, 0.045, 1.192 if s < 0 else 1.239)
    b = p(-0.456, 0.228, 0.946) if s < 0 else p(0.537, 0.319, 1.426)
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.093 * F, "Root")
    joint(
        f"Eye.{s}", head + p(s * 0.047, 0.098, 0), head + p(s * 0.047, 0.147, 0), "Head"
    )
    u = p(0.129 * s, 0.018, 0.956)
    joint(f"Coat.{s}", u, u - 0.417 * Z, "Root")
    u = p(0.168 * s, 0.154, 1.006)
    joint(f"Purse.{s}", u, u - 0.168 * Z, "Root")
    ear = head + p(0.121 * s, 0.014, -0.056)
    joint(f"Penny.{s}", ear, ear - 0.057 * Z, "Head")
grip = arms[-1][2]
seat = arms[1][2]
joint("Bail", grip, grip - 0.112 * Z, "Hand.-1")
joint("Lantern", grip - 0.11 * Z, grip - 0.454 * Z, "Bail")
a = grip - 0.29 * Z
joint("Flame", a, a + 0.095 * Z, "Lantern")
joint("Chair", seat, seat - 0.466 * X, "Hand.1")
a = seat - 0.214 * X
joint("Confession", a, a + 0.13 * F, "Chair")
cane = p(0, -0.321, 1.386)
joint("Cane", cane, cane + 0.172 * Z, "Chest")
h.sculpt()


def patina(name, color, rough=0.53, metal=0, wear=0, glow=0):
    m = material(name, color)
    m.roughness = rough
    m.metallic = metal
    if not wear and not glow:
        return m
    m.use_nodes = True
    tree = m.node_tree
    b = tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.224 if not metal else 0.392
    if glow:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = glow
    if wear:
        # Tileable pigment blooms, oxide pits, and isolated hot edge chips.
        sz = 256
        j, i = np.mgrid[:sz, :sz] * tau / sz
        color = np.array(color, dtype=float)
        gridnoise = np.random.default_rng(int(1881 * wear + 7333 * rough))
        f = np.sin(7 * i + 3 * np.sin(5 * j)) + np.cos(9 * j + 4 * np.sin(6 * i))
        for k in [11, 21, 43, 71, 97]:
            f += (
                np.sin(k * i + 5 * np.sin(j * (k - 4)))
                * np.cos((k - 2) * j + np.cos(i * 11))
                * 1.134
            )
        f += gridnoise.normal(0, 0.624, (sz, sz))
        mixin = np.clip((f - 1.29) * 0.621, 0, 1)[:, :, None]
        rgba = np.ones((sz, sz, 4), np.float32)
        c = (
            np.array([0.305, 0.076, 0.017])
            if metal
            else (
                np.array([0.169, 0.069, 0.035])
                if rough > 0.7
                else np.array([0.132, 0.062, 0.027])
            )
        )
        rgba[:, :, :3] = np.clip(
            ((1 - mixin * wear) * color + mixin * wear * c)
            * (1 + (0.056 if name == "Chestnut" else 0.164) * f[:, :, None])
            * 1.082,
            0,
            1,
        ) ** (1 / 2.2)
        im = bpy.data.images.new(name + " bloom", width=sz, height=sz)
        im.pixels.foreach_set(rgba.ravel())
        im.pack()
        node = tree.nodes.new("ShaderNodeTexImage")
        node.image = im
        tree.links.new(node.outputs[0], b.inputs["Base Color"])
    return m


h.front = iron = patina(
    "Mottled wrought iron", (0.059, 0.051, 0.048), 0.448, 0.697, 0.73
)
rust = patina("Red scale", (0.153, 0.052, 0.016), 0.582, 0.52, 0.71)
brass = patina("Hammered brass", (0.384, 0.162, 0.036), 0.328, 0.674, 0.39)
bright = patina("Scraped nickel", (0.362, 0.296, 0.232), 0.282, 0.71)
steel = patina("Steel", (0.118, 0.107, 0.089), 0.38, 0.634)
pitch = patina("Black pitch", (0.006, 0.004, 0.003), 0.31)
wool = patina("Sooted wool", (0.027, 0.027, 0.023), 0.867, 0, 0.091)
hide = patina("Rendered hide", (0.078, 0.027, 0.011), 0.73, 0, 0.397)
strap = patina("Black strap", (0.018, 0.011, 0.008), 0.507)
skin = patina("Chestnut", (0.143, 0.046, 0.022), 0.547, 0, 0.072)
raw = patina("Inflamed graft", (0.191, 0.042, 0.026), 0.55, 0, 0.227)
blood = patina("Dried blood", (0.089, 0.008, 0.004), 0.428)
scar = patina("Keloid", (0.343, 0.113, 0.066), 0.71)
enamel = patina("Rotten ivory", (0.493, 0.334, 0.192), 0.517)
fire = patina("Flue heat", (0.976, 0.137, 0.009), 0.261, 0.093, glow=1.7)
sun = patina("Molten gold", (1, 0.626, 0.111), 0.182, 0.061, glow=2.4)
glass = patina("Ox-blood crystal", (0.214, 0.022, 0.006), 0.194, 0.382, glow=0.633)
teal = patina("Oxide glass", (0.011, 0.105, 0.102), 0.191, 0.438, glow=0.479)
soot = patina("Charcoal", (0.016, 0.009, 0.006), 0.779)
body = group("Chest")
waist = group("Root")
mask = group("Head")
chin = group("Jaw")


def arc(points, r, w, m, n=12, k=6):
    tube(lambda t: path(points, t), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, w, m, n, k)


def post(p, q, r, w, m, k=16, end=None):
    axis = (q - p).normalized()
    x = axis.orthogonal().normalized()
    y = axis.cross(x)

    def station(t, v):
        u, b = profile(
            [(0, 0.001), (0, 0.946), (0.026, 1), (0.968, 1), (1, 0.931), (1, 0.001)], t
        )
        pt = p.lerp(q, u) + b * (r if end is None else r + u * (end - r)) * (
            x * cos(v * tau) + y * sin(v * tau)
        )
        return pt, w, (t, v)

    grid(5, k, station, m)


def stud(p, d, r, w, m=brass):
    post(p, p + d * r * 0.636, r, w, m, 6)
    bead(p + d * r * 0.69, r * 0.311, w, steel)


def flange(p, d, r, height, w, m=iron):
    a = d.orthogonal().normalized()
    b = d.cross(a)
    post(p, p + d * height, r, w, m, 30)
    for i in range(10):
        v = i * tau / 10
        stud(p + d * height + 0.835 * r * (a * cos(v) + b * sin(v)), d, r * 0.081, w)


fog = patina("Clouded blue", (0.034, 0.083, 0.092), 0.22, 0.41, 0.13)
smoke = patina("Clouded ochre", (0.182, 0.073, 0.009), 0.213, 0.33, 0.17)


def egg(o, x, y, z, w, m, k=16):
    oval(o, x * X, y * Y, z * Z, m, w, k, k // 2)


ochre = patina("Yellow ticking", (0.286, 0.112, 0.022), 0.8, 0, 0.316)
thread = patina("Clotted silk", (0.37, 0.009, 0.005), 0.47)
silver = patina("Pewter curls", (0.327, 0.26, 0.193), 0.67)
chalk = patina("Bone chalk", (0.736, 0.567, 0.392), 0.51, 0, 0.13)


def gauss(x, z, w, d):
    return exp(-((x / w) ** 2 + (z / d) ** 2))


# Cheek hollows, temples, malar ridge and a long upper lip folded over the gums
def visage(t, v):
    a = tau * v
    z, r, d, offset = profile(
        [
            (-0.14, 0.001, 0.001, 0.058),
            (-0.132, 0.047, 0.067, 0.056),
            (-0.088, 0.094, 0.091, 0.039),
            (-0.051, 0.117, 0.102, 0.025),
            (-0.031, 0.123, 0.118, 0.014),
            (0.008, 0.112, 0.113, 0.006),
            (0.047, 0.119, 0.121, 0.001),
            (0.11, 0.11, 0.11, -0.016),
            (0.151, 0.091, 0.076, -0.013),
            (0.166, 0.001, 0.001, 0),
        ],
        t,
    )
    x = r * sin(a)
    y = offset + d * cos(a)
    l = abs(x)
    y += max(0, cos(a)) ** 2 * (
        0.015 * gauss(l - 0.071, z + 0.038, 0.028, 0.021)
        - 0.006 * gauss(l - 0.076, z + 0.075, 0.029, 0.023)
        + 0.023 * gauss(x, z + 0.077, 0.062, 0.023)
        + 0.013 * gauss(x, z - 0.042, 0.078, 0.02)
        - 0.016 * gauss(l - 0.044 + 0.33 * (z + 0.081), z + 0.073, 0.006, 0.029)
    )
    return head + p(x, y, z), mask, (v, t)


grid(67, 76, visage, skin)
mark = patina("Port wine", (0.121, 0.012, 0.032), 0.671, 0, 0.26)
lip = patina("Cold rose", (0.121, 0.018, 0.01), 0.596, 0, 0.031)
blonde = patina("Salt gold", (0.291, 0.193, 0.109), 0.749, 0, 0.187)
hood = patina("Storm hood", (0.089, 0.099, 0.127), 0.794, 0, 0.13)
mulberry = patina("Mulberry", (0.109, 0.018, 0.029), 0.694, 0, 0.169)
spume = patina("Sea foam", (0.244, 0.681, 0.814), 0.234, 0.131, 0, 0.839)


def bridge(t, v):
    z, y, w, d = profile(
        [
            (-0.062, 0.151, 0.001, 0.002),
            (-0.057, 0.155, 0.011, 0.014),
            (-0.046, 0.148, 0.024, 0.033),
            (-0.031, 0.139, 0.017, 0.028),
            (-0.013, 0.129, 0.013, 0.029),
            (0.028, 0.111, 0.014, 0.025),
            (0.05, 0.097, 0.018, 0.017),
        ],
        t,
    )
    return head + p(w * sin(tau * v), y + d * cos(tau * v), z), mask, (t, v)


grid(36, 35, bridge, skin)
egg(head + p(0, 0.108, -0.12), 0.056, 0.039, 0.029, chin, skin)


def lipline(t):
    x = (t - 0.5) * 0.101
    return head + p(
        x,
        0.16 - 0.029 * (2 * t - 1) ** 2,
        -0.087 - 0.007 * (2 * t - 1) ** 2 + 0.001 * sin(5 * pi * t),
    )


for j in sides:
    tube(
        lambda t: lipline(t) + (0.006 if j == 1 else -0.007) * Z,
        lambda t: 0.002 + 0.006 * sin(t * pi),
        mask if j == 1 else chin,
        lip,
        33,
        10,
    )
tube(lambda t: lipline(t) + 0.006 * F, 0.0017, mask, pitch, 24, 6)
for s in sides:
    egg(head + p(0.022 * s, 0.15, -0.048), 0.019, 0.019, 0.014, mask, skin)
    egg(head + p(0.024 * s, 0.165, -0.056), 0.005, 0.004, 0.003, mask, blood)
    n = group(f"Eye.{s}")
    u = head + p(0.046 * s, 0.109, 0.003)
    egg(u, 0.022, 0.013, 0.013, n, enamel, 23)
    egg(u + p(-0.001 * s, 0.012, 0), 0.009, 0.004, 0.009, n, hide, 17)
    egg(u + p(-0.001 * s, 0.014, 0), 0.005, 0.002, 0.005, n, pitch)
    egg(u + p(-0.003, 0.016, 0.005), 0.0015, 0.001, 0.0015, n, chalk, 8)
    for j in sides:

        def lid(t):
            return u + p(
                s * (t - 0.5) * 0.052,
                0.01 - 0.009 * t + 0.009 * sin(t * pi),
                j * (0.003 + 0.008 * sin(t * pi)) + 0.002,
            )

        tube(lid, 0.005, mask, skin, 26, 7)
        tube(
            lambda t: lid(t) + 0.005 * F - j * 0.002 * Z,
            0.0013,
            mask,
            soot if j > 0 else scar,
            19,
            5,
        )
    for i in range(22):
        u0 = u + p(-s * 0.027, 0.018 + rf(-0.002, 0.002), rf(0.019, 0.026))
        arc(
            [
                u0,
                u0 + p(0.029 * s, -0.001, 0.011),
                u0 + p(0.055 * s, -0.019, 0.008),
                u0 + p(0.069 * s, -0.042, -0.009),
            ],
            lambda t: 0.0021 * (1 - t * t),
            mask,
            hide if i % 11 else silver,
            16,
            4,
        )
gray = patina("Old silver", (0.43, 0.386, 0.319), 0.762, 0, 0.063)
wrinkle = patina("Old crease", (0.061, 0.015, 0.007), 0.68)
for s in sides:
    u = head + p(0.119 * s, 0.013, -0.029)
    egg(u, 0.018, 0.029, 0.042, mask, skin)
    ring(u + 0.012 * s * X, 0.019 * Y, 0.031 * Z, 0.004, mask, skin)
    w = group(f"Penny.{s}")
    ring(u - 0.053 * Z, 0.021 * X, 0.029 * Z, 0.003, w, brass, 18)
    post(u - 0.061 * Z, u - 0.061 * Z + 0.003 * F, 0.016, w, brass)
    for i in range(1):
        u = head + p(0.035 * s, 0.144 - i * 0.005, -0.059 - i * 0.005)
        arc(
            [u, u + p(0.023 * s, -0.025, -0.013), u + p(0.034 * s, -0.058, -0.046)],
            0.0011,
            mask,
            wrinkle,
        )
    for j in range(4):
        arc(
            [
                head + p(0.027 * s, 0.115, -0.009 - j * 0.004),
                head + p(0.072 * s, 0.109, -0.014 - j * 0.005),
                head + p(0.109 * s, 0.068, 0.009 - j * 0.009),
            ],
            0.0011,
            mask,
            wrinkle,
            19,
            5,
        )
    for i in range(23):
        u = head + p(0.111 * s, 0.051, rf(0.011, 0.061))
        arc(
            [
                u,
                u + p(0.021 * s, -0.032, -0.018),
                u + p(0.024 * s, -0.041, -0.055),
                u + p(s * rf(-0.006, 0.019), -0.097, -0.083),
            ],
            lambda t: 0.0026 * (1 - t),
            mask,
            gray if i % 3 else silver,
            17,
            4,
        )
for i in range(4):
    arc(
        [
            head + p(-0.078, 0.096, 0.043 + 0.009 * i),
            head + p(0.008, 0.124, 0.037 + 0.01 * i),
            head + p(0.072, 0.097, 0.052 + 0.007 * i),
        ],
        0.0014,
        mask,
        wrinkle,
        21,
        5,
    )
egg(head + p(0, -0.054, 0.073), 0.151, 0.142, 0.128, mask, silver, 28)
for i in range(3):

    def crown(t, j):
        a = t * tau
        r = 0.149 + 0.018 * sin(a * 14 + tau * i / 3) + 0.002 * j
        return head + p(
            r * sin(a),
            -0.018 + r * cos(a),
            0.051 + 0.079 * cos(a) + 0.018 * cos(a * 28 + tau * i / 3) + j * 0.005,
        )

    tube(lambda t: crown(t, 0), 0.026, mask, gray, 229, 9)
    for j in range(-2, 3):
        tube(lambda t: crown(t, j) + 0.021 * Z, 0.002, mask, silver, 234, 4)
for s in sides:
    for j in range(4):
        a = s * (0.714 + 0.177 * j)
        d = sin(a) * X + cos(a) * F
        u = head + p(0, -0.018, 0.04 + 0.076 * cos(a)) + 0.18 * d
        post(u, u + 0.008 * d, 0.016, mask, brass, 19)
        stud(u + 0.008 * d, d, 0.007, mask, bright)
for i in range(117):
    a = i * 2.39996
    u = head + p(0.127 * sin(a), 0.112 * cos(a) - 0.056, 0.129 + rf(-0.023, 0.022))
    arc(
        [
            u,
            u + p(-0.036 * sin(a), -0.046 * cos(a), 0.052),
            u + p(-0.092 * sin(a), -0.083 * cos(a), 0.061),
            head + p(0, -0.127, 0.147),
        ],
        0.008,
        mask,
        gray if i % 3 else silver,
        16,
        5,
    )
mourning = patina("Black damask", (0.016, 0.012, 0.014), 0.793, 0, 0.083)
apron = patina("Oil teal", (0.011, 0.054, 0.051), 0.644, 0, 0.153)
purse = patina("Velvet", (0.071, 0.008, 0.006), 0.761, 0, 0.144)
coin = patina("Tarnished penny", (0.297, 0.127, 0.035), 0.362, 0.564, 0.398)
canehair = patina("Bleached cane", (0.443, 0.205, 0.061), 0.553, 0, 0.176)


def shell(t, a):
    z, r, d, o = profile(
        [
            (0.231, 0.428, 0.348, -0.03),
            (0.572, 0.364, 0.303, -0.018),
            (0.851, 0.301, 0.22, 0.01),
            (1.074, 0.204, 0.172, 0.016),
            (1.19, 0.198, 0.175, 0.039),
            (1.398, 0.223, 0.193, 0.042),
            (1.523, 0.206, 0.147, 0.059),
            (1.581, 0.118, 0.115, 0.067),
        ],
        t,
    )
    k = 0.016 * sin(21 * a + 7 * t) + 0.008 * sin(33 * a + 3 * t)
    w = (
        mix("Root", "Chest", ease((t - 0.419) / 0.263))
        if t > 0.419
        else mix("Root", f"Coat.{1 if sin(a)>0 else -1}", ease(1 - t / 0.419))
    )
    return (
        p(
            (r + k) * sin(a),
            o + (d + k) * cos(a),
            z + 0.028 * cos(11 * a + 2 * t) * (1 - t) ** 3,
        ),
        w,
        (a / tau, t),
    )


grid(59, 132, lambda t, v: shell(t, tau * v), mourning)


def panel(t, v, d=0.024):
    a = (v - 0.5) * (1.66 - 0.45 * t)
    u, w, uv = shell(t * 0.827 + 0.067, a)
    return (
        u
        + p(
            sin(a) * d,
            cos(a) * d + 0.007 * cos(28 * t + 3 * v),
            0.024 * sin(9 * t + 2 * v),
        ),
        w,
        (t, v),
    )


grid(56, 31, panel, apron)
arc([chest + 0.228 * Z, head - 0.109 * Z, head], 0.093, body, skin, 14, 16)
for j in range(37):
    a = j * tau / 37
    u = p(0.117 * sin(a), 0.064 + 0.115 * cos(a), 1.523)
    post(
        u, u + p(0.037 * sin(a), 0.038 * cos(a), 0.097), 0.009, body, mourning, 9, 0.018
    )
for j in range(3):
    ring(p(0, 0.023, 1.048 + 0.018 * j), 0.233 * X, 0.214 * Y, 0.018, waist, strap, 53)
ring(p(0.028, 0.241, 1.061), 0.039 * X, 0.031 * Z, 0.006, waist, coin)
for s in sides:
    for i in range(29):
        t = i / 28
        v = 0.5 + 0.49 * s
        u, w, _ = panel(t, v, 0.032)
        d = (F + 0.682 * s * X).normalized()
        post(u, u + 0.009 * d, 0.021, w, coin, 15)
        stud(u + 0.009 * d, d, 0.005, w, brass)
    a = panel(0.988, 0.5 + 0.49 * s)[0]
    arc(
        [
            a,
            p(0.177 * s, 0.151, 1.527),
            p(0.182 * s, -0.009, 1.566),
            p(0.141 * s, -0.183, 1.37),
            p(0.16 * s, -0.198, 1.016),
        ],
        0.022,
        body,
        hide,
        31,
        8,
    )
    u = rig.data.bones[f"Purse.{s}"].head_local + 0.038 * F
    n = group(f"Purse.{s}")
    for j in range(2):
        o = u + s * 0.064 * j * X - 0.034 * j * Z
        arc([o + 0.071 * Z, o, o - 0.048 * Z], 0.004, n, brass)
        egg(o - 0.086 * Z, 0.046, 0.046, 0.059, n, purse)
        ring(o - 0.038 * Z, 0.031 * X, 0.031 * F, 0.005, n, coin)
        for i in range(5):
            post(
                o - 0.126 * Z,
                o + p(0.009 * (i - 2), 0.007, -0.183),
                0.004,
                n,
                canehair,
                5,
            )
    a, k, b = legs[s]
    thigh, shin, shoe = [group(f"{n}.{s}") for n in ("Thigh", "Shin", "Foot")]
    arc(
        [a, k], lambda t: 0.091 + 0.021 * sin(t * pi) - 0.01 * t**4, thigh, soot, 21, 21
    )
    egg(k, 0.099, 0.092, 0.099, shin, soot)
    arc([k, b], lambda t: 0.087 + 0.013 * sin(27 * t) - 0.026 * t, shin, soot, 31, 16)
    post(k.lerp(b, 0.656), b, 0.071, shin, hide, 20)
    for j in range(3):
        u = k.lerp(b, 0.68 + 0.118 * j)
        ring(u, 0.072 * X, 0.072 * Y + 0.009 * Z, 0.011, shin, strap, 24)
    o = b + p(0, 0.062, -0.04)
    egg(o, 0.089, 0.158, 0.071, shoe, hide, 22)
    egg(o - 0.041 * Z, 0.093, 0.17, 0.037, shoe, strap, 22)
    for j in range(6):
        u = o + p(0, 0.052 + j * 0.017, 0.061)
        arc([u - 0.047 * X, u + 0.016 * Z, u + 0.045 * X], 0.004, shoe, bright, 7, 4)
    a, k, b = arms[s]
    arm, low, hand = [group(f"{n}.{s}") for n in ("Arm", "Forearm", "Hand")]
    arc([a, k], lambda t: 0.091 + 0.016 * sin(17 * t), arm, mourning, 24, 15)
    egg(a, 0.114, 0.119, 0.104, arm, mourning)
    egg(k, 0.079, 0.086, 0.091, arm, mourning)
    arc([k, b], lambda t: 0.063 + 0.023 * sin(t * 20), low, mourning, 16, 13)
    e = (b - k).normalized()
    x = e.orthogonal().normalized()
    y = e.cross(x)
    for i in range(5):
        u = k.lerp(b, 0.039 + 0.067 * i)
        ring(
            u,
            x * (0.072 - 0.002 * i),
            y * (0.072 - 0.002 * i),
            0.021,
            low,
            strap if i == 4 else mourning,
        )
    egg(b - 0.033 * F, 0.051, 0.041, 0.073, hand, skin)
    for i in range(4):
        u = b + p(0, 0, 0.035 - 0.022 * i)
        arc(
            [
                u + p(0.045 * s, -0.026, 0),
                u + p(0.031 * s, 0.029, 0),
                u + p(-0.012 * s, 0.039, 0),
                u + p(-0.031 * s, 0.011, 0),
            ],
            0.014,
            hand,
            skin,
            13,
            7,
        )
    arc(
        [
            b + p(-0.031 * s, -0.042, -0.019),
            b + p(-0.042 * s, 0, 0.031),
            b + p(0, 0.022, 0.051),
        ],
        0.014,
        hand,
        skin,
    )
    for j in range(3):
        d = (k - a).normalized()
        x = d.orthogonal().normalized()
        y = d.cross(x)
        u = a + d * j * 0.074
        post(u - 0.051 * d, u + d * 0.063, 0.068, arm, mourning, 22, 0.146 - 0.016 * j)
        ring(
            u + 0.063 * d,
            x * (0.146 - 0.016 * j),
            y * (0.146 - 0.016 * j),
            0.007,
            arm,
            strap,
        )
    for i in range(4):
        egg(
            b + p(0.031 * s, 0.029, 0.035 - 0.022 * i),
            0.016,
            0.016,
            0.016,
            hand,
            raw,
            9,
        )
w = group("Cane")
for i in range(19):
    o = cane + p(rf(-0.023, 0.023), rf(-0.052, 0.042), rf(-0.033, 0.017))
    r = rf(0.24, 0.302)
    ring(o, r * X, r * Z, 0.005, w, canehair, 48, 5)
    if i % 3 == 1:
        arc(
            [
                o - r * X,
                o + p(-r, 0.021, -0.274),
                o + p(-0.21, 0.074, -0.564),
                o + p(-0.307, -0.056, -0.703),
            ],
            0.005,
            w,
            canehair,
            21,
            4,
        )
for i in range(3):
    a = i * tau / 3
    d = sin(a) * X + cos(a) * Z
    ring(cane + d * 0.276, d * 0.067, 0.073 * F, 0.019, w, hide)
w = group("Bail")
ring(grip - 0.056 * Z, 0.054 * X, 0.059 * Z, 0.009, w, iron)
o = grip - 0.11 * Z
w = group("Lantern")
for i in range(6):
    a = tau * i / 6
    d = sin(a) * X + cos(a) * F
    post(o + 0.113 * d - 0.069 * Z, o + 0.113 * d - 0.334 * Z, 0.008, w, iron, 9)
    stud(o + 0.113 * d - 0.071 * Z, d, 0.011, w, brass)
for hgt in [0.073, 0.213, 0.339]:
    ring(o - hgt * Z, 0.115 * X, 0.115 * F, 0.009, w, iron, 6, 7)
post(o, o - 0.07 * Z, 0.032, w, iron, 6, 0.129)
post(o - 0.34 * Z, o - 0.356 * Z, 0.129, w, iron, 6, 0.091)
post(o - 0.332 * Z, o - 0.18 * Z, 0.042, w, enamel)
for i in range(7):
    a = tau * i / 7
    u = o + 0.039 * (sin(a) * X + cos(a) * F) - 0.18 * Z
    post(u, u - Z * rf(0.021, 0.116), 0.007, w, enamel, 7)
u = grip - 0.29 * Z
w = group("Flame")
tube(
    lambda t: u + t * 0.081 * Z + 0.01 * t * t * X,
    lambda t: 0.001 + 0.023 * sin(pi * t) * (1 - 0.65 * t),
    w,
    sun,
    16,
    9,
)
w = group("Chair")
center = seat - 0.214 * X
for s in sides:
    for d, e in [(X, Z), (Z, X)]:
        u = center + 0.214 * s * d
        post(u - 0.232 * e, u + 0.232 * e, 0.029, w, hide, 8)
        for j in sides:
            a = u + 0.193 * j * e
            post(a - 0.026 * F, a + 0.031 * F, 0.034, w, iron, 7)
            stud(a + 0.032 * F, F, 0.009, w, coin)
# Crossed diagonals stop on the four inside edges of the frame.
for j in range(-13, 14):
    k = 0.015 * j
    for d, e in [(X, Z), (Z, X)]:
        u = center + d * k
        tube(
            lambda t: u
            + e * (0.407 * t - 0.2035)
            + F * 0.002 * sin(t * 27 * pi + j * pi),
            0.0024,
            w,
            canehair,
            53,
            4,
        )
    for s in sides:
        span = 0.202 - abs(k)
        u = center + k * X + s * k * Z
        post(
            u - span * (X - s * Z) + F * 0.004,
            u + span * (X - s * Z) + F * 0.004,
            0.0022,
            w,
            coin,
            5,
        )
w = group("Confession")


def votive(t, v):
    a = tau * v
    z, r, d = profile(
        [
            (-0.159, 0.001, 0.002),
            (-0.105, 0.077, 0.056),
            (-0.047, 0.113, 0.067),
            (0.026, 0.127, 0.061),
            (0.12, 0.095, 0.047),
            (0.153, 0.002, 0.001),
        ],
        t,
    )
    x = r * sin(a)
    relief = (
        0.051 * gauss(x, z + 0.029, 0.023, 0.053)
        - 0.039 * gauss(abs(x) - 0.051, z - 0.009, 0.023, 0.021)
        - 0.028 * gauss(x, z + 0.089, 0.029, 0.022)
        + 0.022 * gauss(abs(x) - 0.041, z - 0.047, 0.053, 0.017)
    )
    return center + p(x, 0.021 + d * cos(a) + relief * max(0, cos(a)), z), w, (t, v)


amber = patina("Votive amber", (0.613, 0.091, 0.004), 0.51, 0.132, 0.162, 0.42)
grid(38, 54, votive, amber)
for i in range(2, 30, 2):
    tube(lambda v: votive(i / 31, v)[0] + 0.002 * F, 0.0013, w, fire, 52, 4)
for i in range(9):
    tube(lambda t: votive(t, (i - 4) / 20)[0], 0.0014, w, fire, 36, 4)
for s in sides:
    u = center + p(0.052 * s, 0.094, 0.009)
    egg(u, 0.035, 0.015, 0.024, w, soot)
    egg(u + 0.014 * F, 0.009, 0.009, 0.01, w, sun)
    arc(
        [
            u + p(-0.037 * s, 0.014, 0.027),
            u + p(0.018 * s, 0.009, 0.046),
            u + p(0.056 * s, -0.039, 0.041),
        ],
        0.005,
        w,
        sun,
    )
egg(center + p(0, 0.089, -0.087), 0.039, 0.017, 0.038, w, pitch)
ring(center + p(0, 0.102, -0.087), 0.039 * X, 0.036 * Z, 0.004, w, sun)
h.finish("The debtor speaks")
counts = dict(Idle=114, Move=46, Attack=100, Hit=30, Victory=116, Yield=84)


def pose(name, t, q, key, beat):
    count = beat("Attack", 0.023, 0.222, 0.247, 0.351)
    pour = beat("Attack", 0.234, 0.504, 0.56, 0.853)
    recoil = beat("Hit", 0, 0.214, 0.315, 0.836)
    win = beat("Victory", 0.067, 0.326, 0.693, 0.957)
    fall = beat("Yield", 0.06, 0.961)
    walk = float(name == "Move")
    shift = p(
        0.029 * walk * sin(q),
        0.109 * pour - 0.086 * recoil,
        0.014 * cos(q)
        - 0.099 * fall
        - 0.037 * walk * (1 + cos(2 * q))
        - 0.073 * recoil,
    )
    key("Root", Q(), shift)
    rot = Q(Z, 0.084 * sin(q) + -0.293 * pour + 0.184 * count + 0.171 * recoil) @ Q(
        X, 0.123 * pour - 0.14 * win + 0.339 * fall
    )
    key("Chest", rot)
    key(
        "Head",
        Q(Z, 0.146 * cos(q) + 0.244 * count + 0.279 * pour)
        @ Q(X, -0.033 + 0.055 * sin(q) - 0.151 * count - 0.16 * win + 0.207 * pour),
    )
    key("Jaw", Q(X, -0.037 * sin(q) - 0.081 * count - 0.045 * win - 0.103 * pour))
    for s, (a, k, b) in legs.items():
        phase = q + pi * (s < 0)
        target = (
            b
            + Y * 0.182 * walk * cos(phase)
            + 0.111 * Z * walk * max(0, sin(phase)) ** 2
        )
        top, low, extra = solve(a, k, b, a + shift, target, F + 0.186 * s * X)
        key(f"Thigh.{s}", top, extra)
        key(f"Shin.{s}", top.inverted() @ low)
        key(f"Foot.{s}", low.inverted())
        key(
            f"Coat.{s}",
            Q(X, -0.097 - 0.381 * walk * max(0, -cos(phase)) - 0.318 * fall),
        )
        key(f"Eye.{s}", Q(Z, 0.137 * cos(2 * q) + 0.192 * count))
        key(
            f"Purse.{s}",
            Q(X, -0.217 + 0.191 * cos(q * 2 + s) - 0.262 * pour)
            @ Q(Y, 0.128 * sin(q + s)),
        )
        key(f"Penny.{s}", Q(Y, 0.214 * cos(2 * q + s) - 0.412 * pour))
    key(
        "Cane",
        Q(Y, 0.079 * sin(2 * q) + 0.132 * pour) @ Q(X, 0.043 * cos(q) + 0.076 * recoil),
    )
    for s, (a, k, b) in arms.items():
        dest = b + p(0.01 * sin(q), -0.069 * s * walk * cos(q), 0.023 * sin(q))
        if s < 0:
            wrist = Q(X, 0.161 * sin(q) + 0.211 * count - 0.179 * pour)
            dest += (
                p(0.351, 0.149, 0.601) * pour
                + p(0.046, 0.162, 0.317) * count
                + 0.569 * win * Z
                - 0.082 * Z * fall
            )
        else:
            wrist = Q(Z, -0.109 * sin(q) + 0.227 * count) @ Q(
                Y, 0.077 * sin(q) - 0.101 * pour
            )
            dest += (
                p(-0.387, 0.306, -0.193) * pour
                + 0.186 * win * Z
                + p(-0.128, 0.116, 0.068) * count
            )
        origin = chest + rot @ (a - chest)
        top, low, extra = solve(a, k, b, origin, dest, s * X - 0.41 * Z + 0.261 * Y)
        key(f"Arm.{s}", rot.inverted() @ top, rot.inverted() @ extra)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", wrist, dest - b)
    key("Bail", Q())
    key("Chair", Q())
    key(
        "Lantern",
        Q(X, -0.131 * cos(2 * q) - 0.097 * count + 0.159 * pour)
        @ Q(Y, 0.169 * sin(q) + 0.231 * count),
    )
    key("Flame", Q(Y, 0.184 * sin(8 * q) + 0.211 * win) @ Q(X, 0.16 * cos(5 * q)))
    light = beat("Attack", 0.314, 0.493, 0.621, 0.73) + 0.561 * win
    breath = beat("Attack", 0.417, 0.541, 0.552, 0.731)
    key(
        "Confession",
        Q(Z, -0.423 * breath) @ Q(Y, 0.137 * sin(2 * q) + 0.165 * breath),
        F * 1.63 * breath,
    )
    ghost = rig.pose.bones["Confession"]
    ghost.scale = (0.0001 + light + 0.628 * breath,) * 3
    ghost.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
