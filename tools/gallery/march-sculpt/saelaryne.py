"""Saela Ryne • Brine Caravan. Blender 4.3 -- saela_ryne/model.glb.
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
rng = random.Random(68149)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Saela Ryne", bpy.data.armatures.new("Brine Caravan")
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
head = p(0.009, 0.082, 1.692)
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
    a = p(0.092 * s, -0.005, 0.923)
    k = p(0.123 * s, 0.069 - 0.039 * s, 0.543)
    b = p(0.141 * s, -0.038 - 0.104 * s, 0.123)
    legs[s] = a, k, b
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b + 0.166 * F, f"Shin.{s}")
    a = p(0.204 * s, 0.018, 1.438)
    k = p(s * 0.31, 0.099, 1.211 - 0.081 * s)
    b = p(0.417 * s, 0.351, 1.194 - 0.296 * s)
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.093 * F, "Root")
    joint(
        f"Eye.{s}", head + p(s * 0.047, 0.098, 0), head + p(s * 0.047, 0.147, 0), "Head"
    )
    u = p(0.129 * s, 0.018, 0.956)
    joint(f"Coat.{s}", u, u - 0.417 * Z, "Root")
    for j in range(3):
        u = head + p(s * 0.102, -0.055 + 0.068 * j, 0.054)
        joint(f"Lock.{s}.{j}", u, u - 0.359 * Z, "Head")
    u = p(0.157 * s, 0.172, 0.931)
    joint(f"Gear.{s}", u, u - 0.214 * Z, "Root")
wheel = arms[1][2] + p(0.02, 0.03, -0.339)
joint("Rim", wheel, wheel + 0.245 * X, "Hand.1")
u = wheel + 0.298 * Z
joint("Salt", u, u - 0.171 * Z, "Rim")
joint("Echo", wheel, wheel + 0.167 * F, "Rim")
u = arms[-1][2] + p(0, 0.031, 0)
joint("Loop", u, u - 0.142 * Z, "Hand.-1")
bells = []
for j in range(6):
    b = u + p(
        (j % 3 - 1) * (0.124 - 0.016 * (j // 3)),
        0.031 + 0.026 * cos(j),
        -0.208 - 0.219 * (j // 3) - [0.051, 0, 0.10, 0.024, 0.091, -0.022][j],
    )
    bells.append(b)
    joint(f"Line.{j}", u, b, "Loop")
    joint(f"Bell.{j}", b, b - 0.106 * Z, f"Line.{j}")
    joint(f"Tongue.{j}", b - 0.023 * Z, b - 0.138 * Z, f"Bell.{j}")
u = head + p(0.091, -0.11, 0.11)
joint("Knot", u, u + 0.209 * X, "Head")
joint("Silk", u + 0.209 * X, u + 0.528 * X, "Knot")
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
                else np.array([0.262, 0.121, 0.068])
            )
        )
        rgba[:, :, :3] = np.clip(
            ((1 - mixin * wear) * color + mixin * wear * c)
            * (1 + (0.056 if name == "Salt bronze" else 0.164) * f[:, :, None])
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
skin = patina("Salt bronze", (0.255, 0.096, 0.043), 0.628, 0, 0.149)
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


chestnut = patina("Chestnut", (0.093, 0.027, 0.008), 0.752, 0, 0.227)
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
            (-0.144, 0.001, 0.001, 0.087),
            (-0.125, 0.058, 0.052, 0.066),
            (-0.087, 0.092, 0.083, 0.041),
            (-0.055, 0.102, 0.094, 0.025),
            (-0.026, 0.118, 0.106, 0.014),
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
        0.011 * gauss(l - 0.071, z + 0.038, 0.028, 0.021)
        - 0.006 * gauss(l - 0.076, z + 0.075, 0.029, 0.023)
        + 0.011 * gauss(x, z + 0.077, 0.062, 0.023)
        + 0.013 * gauss(x, z - 0.042, 0.078, 0.02)
        - 0.013 * gauss(l - 0.049 + 0.33 * (z + 0.081), z + 0.073, 0.006, 0.029)
    )
    return head + p(x, y, z), mask, (v, t)


grid(67, 76, visage, skin)
mark = patina("Port wine", (0.121, 0.012, 0.032), 0.671, 0, 0.26)
lip = patina("Cold rose", (0.262, 0.055, 0.047), 0.596, 0, 0.031)
blonde = patina("Salt gold", (0.291, 0.193, 0.109), 0.749, 0, 0.187)
hood = patina("Storm hood", (0.089, 0.099, 0.127), 0.794, 0, 0.13)
mulberry = patina("Mulberry", (0.109, 0.018, 0.029), 0.694, 0, 0.169)
spume = patina("Sea foam", (0.244, 0.681, 0.814), 0.234, 0.131, 0, 0.839)


def bridge(t, v):
    z, y, w, d = profile(
        [
            (-0.062, 0.151, 0.001, 0.002),
            (-0.057, 0.155, 0.011, 0.014),
            (-0.046, 0.148, 0.025, 0.039),
            (-0.031, 0.139, 0.019, 0.029),
            (-0.013, 0.129, 0.013, 0.029),
            (0.028, 0.111, 0.014, 0.025),
            (0.05, 0.097, 0.018, 0.017),
        ],
        t,
    )
    return head + p(w * sin(tau * v), y + d * cos(tau * v), z), mask, (t, v)


grid(36, 35, bridge, skin)
egg(head + p(0, 0.108, -0.119), 0.041, 0.036, 0.027, chin, skin)
night = patina("Indigo", (0.023, 0.029, 0.085), 0.768, 0, 0.251)
ochre = patina("Saffron", (0.366, 0.197, 0.064), 0.77, 0, 0.194)
azure = patina("Horizon", (0.027, 0.062, 0.199), 0.21, 0.616, 0.167)


def grin(t):
    r = 2 * t - 1
    return head + p(
        0.051 * r, 0.147 - 0.026 * r * r, -0.083 + 0.012 * r * r + 0.008 * r
    )


for s in sides:
    tube(
        lambda t: grin(t) + s * 0.01 * sin(pi * t) ** 0.65 * Z,
        lambda t: 0.001 + 0.0046 * sin(t * pi),
        mask if s > 0 else chin,
        lip,
        32,
        7,
    )
tube(
    lambda t: grin(t) - 0.006 * F,
    lambda t: 0.001 + 0.012 * sin(pi * t),
    mask,
    blood,
    32,
    9,
)
for i in range(9):
    u = grin(0.5 + 0.098 * (i - 4))
    egg(
        u + 0.004 * F + 0.002 * Z,
        0.0056,
        0.005,
        0.0081 - 0.0009 * abs(i - 4),
        mask,
        enamel,
    )
for s in sides:
    egg(head + p(0.016 * s, 0.147, -0.048), 0.013, 0.013, 0.011, mask, skin)
    egg(head + p(0.016 * s, 0.157, -0.055), 0.005, 0.004, 0.003, mask, blood)
    n = group(f"Eye.{s}")
    u = head + p(0.046 * s, 0.108, 0.003)
    egg(u, 0.022, 0.013, 0.013, n, enamel, 23)
    egg(u + p(-0.002 * s - 0.003, 0.012, 0.003), 0.009, 0.004, 0.009, n, hide, 17)
    egg(u + p(-0.002 * s - 0.003, 0.016, 0.003), 0.0055, 0.0025, 0.0055, n, pitch)
    egg(u + p(-0.006, 0.019, 0.005), 0.0017, 0.001, 0.0017, n, chalk, 8)
    for j in sides:

        def lid(t):
            return u + p(
                s * (t - 0.5) * 0.052,
                0.012 - 0.013 * t + 0.008 * sin(t * pi),
                j * (0.001 + 0.01 * sin(t * pi)) + 0.004 * t,
            )

        tube(lid, 0.005, mask, skin, 26, 7)
        tube(
            lambda t: lid(t) + 0.005 * F - j * 0.001 * Z,
            0.0013,
            mask,
            soot if j > 0 else scar,
            19,
            5,
        )
    for i in range(21):
        v = lid(0.2 + 0.036 * i)
        tube(
            lambda t: v + p(0.003 * s * t, 0.004 + 0.006 * t, 0.004 * t * t),
            lambda t: 0.0006 * (1 - t),
            mask,
            soot,
            5,
            4,
        )
    for i in range(22):
        u0 = u + p(-s * 0.031, 0.018 + rf(-0.002, 0.002), rf(0.031, 0.04))
        arc(
            [
                u0,
                u0 + p(0.029 * s, -0.002, -0.002),
                u0 + p(0.055 * s, -0.019, -0.017),
                u0 + p(0.069 * s, -0.042, -0.026),
            ],
            lambda t: 0.0015 * (1 - t * t),
            mask,
            soot,
            16,
            4,
        )
    for i in range(87):
        u = visage(rf(0.344, 0.434), s * rf(0.024, 0.175))[0]
        r = rf(0.0003, 0.0013)
        egg(u, r, 0.00065, r, mask, lip if i % 4 else chalk, 8)
    ear = head + p(s * 0.11, 0.002, -0.033)
    egg(ear, 0.029, 0.023, 0.041, mask, skin)
    ring(ear - 0.043 * Z, 0.021 * X, 0.035 * Z, 0.003, mask, brass)
egg(head + p(0, -0.062, 0.066), 0.138, 0.139, 0.16, mask, night, 32)
for i in range(4):
    ring(
        head + p(0, -0.008, 0.09 + 0.025 * i),
        (0.136 - 0.007 * i) * X + 0.019 * Z,
        (0.139 - 0.003 * i) * Y - 0.012 * Z,
        0.028,
        mask,
        night if i != 1 else hide,
        47,
        8,
    )
for s in sides:
    u = head + p(s * 0.059, 0.158, 0.122 - 0.014 * s)
    d = (F + 0.163 * Z + s * 0.189 * X).normalized()
    x = d.cross(Z).normalized()
    y = d.cross(x)
    post(u - 0.04 * d, u, 0.051, mask, hide, 31)
    post(u, u + 0.009 * d, 0.046, mask, azure, 33)
    ring(u + 0.009 * d, x * 0.05, y * 0.05, 0.0046, mask, brass, 35, 8)
    v = u + 0.011 * d + p(0.011 * s, 0, 0.006)
    for i in range(7):
        a = i * tau / 7 + 0.18 * s
        tip = u + 0.011 * d + 0.044 * (x * cos(a) + y * sin(a))
        arc([v, tip.lerp(v, 0.63) + 0.005 * x, tip], 0.0007, mask, bright, 8, 4)
    arc(
        [
            u + 0.05 * s * X,
            u + p(0.081 * s, -0.071, 0),
            u + p(0.067 * s, -0.193, 0.011),
        ],
        0.014,
        mask,
        strap,
    )
    for j in range(3):
        w = group(f"Lock.{s}.{j}")
        u = rig.data.bones[f"Lock.{s}.{j}"].head_local
        for k in range(6):
            z = rf(0.331, 0.567)
            dx = rf(0.026, 0.109)

            def braid(t):
                return u + p(
                    s * (0.023 + 0.017 * sin(9 * t + j) + t * dx + 0.004 * k),
                    0.014 * cos(13 * t + k) + 0.142 * t * (j - 1),
                    -z * t,
                )

            tube(braid, lambda t: 0.008 * (1 - 0.53 * t), w, soot, 36, 6)
            for m in range(2):
                tube(
                    lambda t: braid(t)
                    + p(0.006 * sin(77 * t + m * pi), 0.005 * cos(77 * t + m * pi), 0),
                    0.002,
                    w,
                    strap,
                    73,
                    4,
                )
            t = rf(0.46, 0.93)
            post(braid(t), braid(t + 0.044), 0.009, w, brass, 8)
arc(
    [
        head + p(-0.016, 0.166, 0.108),
        head + p(0, 0.169, 0.129),
        head + p(0.016, 0.166, 0.121),
    ],
    0.007,
    mask,
    brass,
)
for j in range(2):

    def wrap(t, v):
        u = rig.data.bones["Knot"].head_local
        return (
            u
            + p(
                0.521 * t,
                -0.066 * t + 0.083 * sin(7 * t + j) * t + 0.016 * cos(17 * v),
                0.028 * cos(9 * t + j)
                - 0.267 * t * t
                + 0.076 * v
                + 0.018 * sin(22 * t)
                - j * 0.056,
            ),
            mix("Knot", "Silk", ease(4 * t - 1.133)),
            (t, v),
        )

    grid(61, 16, wrap, night)
    grid(61, 3, lambda t, v: wrap(t, 0.067 + 0.042 * v), ochre)
for i in range(23):
    s = -1 if i < 11 else 1
    u = head + p((i - 11) * 0.009, -0.152 + 0.004 * abs(i - 11), 0.053)
    length = rf(0.277, 0.458)

    def plait(t):
        return u + p(
            s * 0.017 * sin(12 * t + i),
            -0.061 * t - 0.094 * sin(2 * t) + 0.014 * sin(14 * t + i),
            -length * t,
        )

    w = mix("Head", f"Lock.{s}.0", 0.535)
    tube(plait, 0.009, w, soot, 22, 6)
    for j in range(2):
        tube(
            lambda t: plait(t)
            + p(0.006 * sin(61 * t + pi * j), 0.006 * cos(61 * t + pi * j), 0),
            0.004,
            w,
            strap,
            57,
            4,
        )
    t = rf(0.73, 0.936)
    post(plait(t), plait(t + 0.06), 0.011, w, brass, 9)
brick = patina("Sunset quilt", (0.314, 0.064, 0.013), 0.687, 0, 0.437)
sandy = patina("Sand", (0.317, 0.195, 0.109), 0.786, 0, 0.431)
blue = patina("Dust blue", (0.056, 0.051, 0.086), 0.784, 0, 0.491)


def layer(t, v):
    a = tau * v
    z, r, d, h = profile(
        [
            (0.667, 0.314, 0.253, 0.016),
            (0.843, 0.271, 0.236, 0.006),
            (0.996, 0.197, 0.184, 0.026),
            (1.151, 0.222, 0.178, 0.023),
            (1.352, 0.238, 0.191, 0.054),
            (1.442, 0.231, 0.151, 0.048),
            (1.51, 0.109, 0.107, 0.052),
        ],
        t,
    )
    f = 0.006 * sin(17 * a + 6 * t) + 0.012 * abs(
        sin(8 * a + 23 * t) * sin(8 * a - 23 * t)
    )
    w = (
        mix("Root", f"Coat.{1 if sin(a)>0 else -1}", 1 - ease(t * 3.11))
        if t < 0.334
        else mix("Root", "Chest", ease((t - 0.34) * 2.61))
    )
    return (
        p(
            (r + f) * sin(a),
            h + (d + f) * cos(a),
            z + 0.026 * cos(a * 8) * (1 - t) ** 6,
        ),
        w,
        (v, t),
    )


grid(113, 174, layer, brick)
for j in range(16):
    for s in sides:
        grid(83, 2, lambda t, v: layer(t, (j + v * 0.021 + s * 7.321 * t) / 16), hide)
arc([chest + 0.151 * Z, head - 0.121 * Z, head], 0.067, body, skin, 17, 16)
for t in [0.315, 0.349, 0.381]:
    tube(lambda v: layer(t, v)[0], 0.021, waist, strap if t == 0.349 else hide, 65, 7)
for s in sides:
    for j in range(2):
        u = p(0.078 * s, 0.246, 1.021 + 0.052 * j)
        post(u, u + p(-0.156 * s, 0, 0), 0.006, waist, brass)
        post(u, u - 0.053 * Z, 0.007, waist, brass)
    a, k, b = legs[s]
    thigh, shin, shoe = [group(f"{n}.{s}") for n in ("Thigh", "Shin", "Foot")]

    def pant(t, v):
        r = 0.112 + 0.027 * sin(pi * t) + 0.014 * sin(12 * t + 8 * tau * v)
        u = a.lerp(k, t)
        return u + p(r * sin(v * tau), r * cos(v * tau), 0), thigh, (t, v)

    grid(32, 79, pant, blue)
    for i in range(8):
        grid(31, 4, lambda t, v: pant(t, i / 8 + 0.018 * v), sandy)
    egg(k, 0.117, 0.111, 0.107, shin, blue)
    arc([k, b], lambda t: 0.089 + 0.008 * sin(36 * t) - 0.021 * t, shin, hide, 36, 16)
    for j in range(13):
        u = k.lerp(b, 0.167 + 0.058 * j)
        ring(
            u,
            (0.098 - 0.002 * j) * X,
            (0.097 - 0.002 * j) * Y + 0.022 * (-1) ** j * Z,
            0.019,
            shin,
            sandy if j % 5 else hide,
            25,
            6,
        )
    o = b + p(0, 0.062, -0.04)
    egg(o, 0.089, 0.158, 0.071, shoe, hide, 22)
    egg(o - 0.041 * Z, 0.093, 0.17, 0.037, shoe, strap, 22)
    for j in range(6):
        u = o + p(0, 0.049 + j * 0.017, 0.054)
        arc([u - 0.068 * X, u + 0.016 * Z, u + 0.068 * X], 0.008, shoe, sandy, 12, 4)
    a, k, b = arms[s]
    arm, low, hand = [group(f"{n}.{s}") for n in ("Arm", "Forearm", "Hand")]
    arc([a, k], lambda t: 0.088 + 0.016 * sin(25 * t), arm, brick, 34, 16)
    egg(a, 0.096, 0.097, 0.087, arm, brick)
    egg(k, 0.088, 0.085, 0.089, low, brick)
    arc([k, b], lambda t: 0.071 + 0.018 * cos(23 * t) - 0.025 * t, low, brick, 29, 15)
    e = (b - k).normalized()
    x = e.orthogonal().normalized()
    y = e.cross(x)
    for i in range(7):
        u = k.lerp(b, 0.54 + 0.066 * i)
        ring(
            u,
            x * (0.072 - 0.003 * i),
            y * (0.072 - 0.003 * i),
            0.018,
            low,
            hide if i % 3 else sandy,
        )
    egg(b, 0.049, 0.048, 0.042, hand, strap)
    for j in range(4):
        u = b + p(0.021 * (j - 1.5), 0.009, 0.019)
        arc(
            [
                u,
                u + p(0, 0.037, 0.021),
                u + p(0, 0.063, -0.013),
                u + p(0, 0.047, -0.058),
            ],
            0.012,
            hand,
            hide,
            17,
            7,
        )
    arc(
        [b, b + p(0.057 * s, 0.022, 0), b + p(0.041 * s, 0.059, -0.011)],
        0.013,
        hand,
        hide,
    )
    w = group(f"Gear.{s}")
    u = rig.data.bones[f"Gear.{s}"].head_local
    for j in range(6):
        ring(
            u + p(0.013 * s * j, 0.023 + 0.008 * j, -0.114),
            0.043 * X,
            0.13 * Z,
            0.009,
            w,
            sandy,
            37,
            5,
        )
    if s < 0:
        egg(u + p(-0.089, 0.021, -0.117), 0.079, 0.107, 0.113, w, hide)
        stud(u + p(-0.089, 0.127, -0.091), F, 0.016, w)


def wrap(t, v):
    u = path(
        [
            p(-0.181, -0.028, 1.521),
            p(-0.133, 0.189, 1.463),
            p(0.133, 0.247, 1.317),
            p(0.233, 0.103, 1.246),
            p(0.197, -0.147, 1.336),
            p(-0.082, -0.166, 1.447),
            p(-0.181, -0.028, 1.521),
        ],
        t,
    )
    return (
        u
        + p(
            0.011 * cos(8 * v),
            0.008 * sin(6 * v),
            0.137 * (v - 0.48) + 0.013 * sin(14 * t + 7 * v),
        ),
        body,
        (t, v),
    )


grid(87, 28, wrap, night)
for i in [0, 0.12, 0.81, 0.964]:
    grid(87, 3, lambda t, v: wrap(t, i + 0.034 * v), ochre)
for j in range(33):
    u = wrap(0.19 + 0.276 * j / 33, 0.07)[0]
    post(u, u - Z * rf(0.038, 0.081), 0.003, body, sandy)
wood = patina("Salt cedar", (0.125, 0.057, 0.021), 0.601, 0, 0.546)
crystal = patina("Salt glass", (0.629, 0.731, 0.853), 0.171, 0.367, 0, 1.349)
w = group("Rim")
for r, m in [(0.329, wood), (0.359, strap), (0.319, wood)]:
    ring(wheel, r * X, r * Z, 0.027 if m == wood else 0.009, w, m, 81, 10)
post(wheel - 0.063 * F, wheel + 0.089 * F, 0.084, w, wood, 21)
post(wheel + 0.067 * F, wheel + 0.111 * F, 0.059, w, rust, 19)
stud(wheel + 0.109 * F, F, 0.029, w, brass)
for i in range(9):
    a = tau * (i + 0.5) / 9
    d = p(sin(a), 0, cos(a))
    post(wheel + d * 0.052, wheel + d * 0.319, 0.019, w, wood, 8, 0.013)
    stud(wheel + d * 0.332 + 0.023 * F, F, 0.009, w, steel)
    if i in (1, 5, 7):
        arc(
            [
                wheel + d * 0.36,
                wheel + d * 0.341 + 0.033 * F,
                wheel + d * 0.297 + 0.046 * F,
            ],
            0.013,
            w,
            brick,
        )


def chime(u, w, m, j):
    def shell(t, v):
        r, z = profile(
            [
                (0.001, 0.011),
                (0.019, 0.006),
                (0.026, -0.014),
                (0.027 + 0.013 * (j % 2), -0.067),
                (0.046, -0.087),
                (0.049, -0.099),
                (0.041, -0.098),
                (0.02, -0.021),
                (0.001, -0.013),
            ],
            t,
        )
        a = v * tau
        return u + p(r * cos(a), r * sin(a), z + 0.004 * sin(7 * a) * t), w, (v, t)

    grid(25, 34, shell, m)
    for t in [0.382, 0.551, 0.62]:
        tube(lambda v: shell(t, v)[0], 0.002, w, bright if j % 2 else brass, 29, 5)
    ring(u + 0.013 * Z, 0.009 * X, 0.017 * Z, 0.003, w, brass)


u = rig.data.bones["Loop"].head_local
for j, b in enumerate(bells):
    w = group(f"Line.{j}")
    arc([u, b + 0.024 * Z, b], 0.006, w, sandy if j % 2 else hide, 18, 6)
    w = group(f"Bell.{j}")
    chime(b, w, brass if j % 3 else rust, j)
    w = group(f"Tongue.{j}")
    post(b - 0.02 * Z, b - 0.117 * Z, 0.004, w, strap)
    bead(b - 0.116 * Z, 0.012, w, brass)
w = group("Salt")
u = wheel + 0.222 * Z
post(u, wheel + 0.321 * Z, 0.006, w, sandy)
chime(u, w, crystal, 1)
bead(u - 0.101 * Z, 0.013, w, crystal)
w = group("Echo")
ring(wheel, 0.29 * X, 0.29 * Z, 0.012, w, crystal, 62, 8)
for i in range(7):
    a = tau * i / 7
    u = wheel + p(0.246 * cos(a), 0, 0.246 * sin(a))
    post(wheel, u, 0.008, w, crystal, 5, 0.002)
    bead(u, 0.021, w, crystal)
h.finish("The seventh horizon")
counts = dict(Idle=114, Move=46, Attack=100, Hit=30, Victory=116, Yield=84)


def pose(name, t, q, key, beat):
    count = beat("Attack", 0.023, 0.222, 0.247, 0.351)
    pour = beat("Attack", 0.234, 0.424, 0.535, 0.853)
    recoil = beat("Hit", 0, 0.214, 0.315, 0.836)
    win = beat("Victory", 0.067, 0.326, 0.693, 0.957)
    fall = beat("Yield", 0.06, 0.961)
    walk = float(name == "Move")
    shift = p(
        0.029 * walk * sin(q),
        0.109 * pour - 0.086 * recoil,
        0.014 * cos(q)
        - 0.106 * fall
        - 0.037 * walk * (1 + cos(2 * q))
        - 0.073 * recoil,
    )
    key("Root", Q(), shift)
    rot = Q(Z, 0.084 * sin(q) + -0.341 * pour - 0.271 * count + 0.171 * recoil) @ Q(
        X, 0.123 * pour - 0.14 * win + 0.339 * fall
    )
    key("Chest", rot)
    key(
        "Head",
        Q(Z, 0.146 * cos(q) + 0.296 * count + 0.254 * pour)
        @ Q(X, -0.093 + 0.055 * sin(q) - 0.151 * count - 0.16 * win + 0.207 * pour),
    )
    key("Jaw", Q(X, -0.037 * sin(q) - 0.081 * count - 0.045 * win - 0.177 * pour))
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
            f"Gear.{s}",
            Q(X, -0.073 - 0.146 * sin(q) - 0.356 * pour) @ Q(Y, 0.231 * sin(q + s)),
        )
        for j in range(3):
            key(
                f"Lock.{s}.{j}",
                Q(X, 0.132 * cos(q + s + j) - 0.251 * walk + 0.327 * pour)
                @ Q(Y, -0.084 * s + 0.172 * cos(q + j) + 0.314 * pour),
            )
    key(
        "Knot",
        Q(Z, 0.146 * sin(q) - 0.232 * pour) @ Q(Y, 0.09 * cos(2 * q) - 0.287 * pour),
    )
    key(
        "Silk",
        Q(X, 0.293 * cos(2 * q) + 0.182 * count)
        @ Q(Y, 0.217 * sin(2 * q) + 0.191 * pour),
    )
    key(
        "Salt",
        Q(X, 0.213 * sin(2 * q) + 0.502 * pour) @ Q(Y, 0.234 * cos(q) + 0.391 * count),
    )
    for s, (a, k, b) in arms.items():
        if s < 0:
            delta = p(
                0.057 * sin(q) + 0.122 * count - 0.076 * pour,
                0.109 * pour - 0.081 * count,
                0.069 * sin(q) + 0.112 * count - 0.237 * pour - 0.331 * fall,
            )
            tilt = Q(Y, 0.216 * cos(2 * q) + 0.277 * count)
        else:
            delta = p(
                0.026 * cos(q) - 0.311 * pour,
                0.103 * pour + 0.052 * walk,
                0.028 * sin(q) + 0.414 * pour + 0.062 * fall + 0.136 * win,
            )
            tilt = Q(X, 0.083 * sin(q) - 0.271 * count + 0.151 * pour) @ Q(
                Y, 0.121 * sin(q) - 0.148 * count - 0.054 * pour
            )
        top, low, extra = solve(
            a, k, b, chest + rot @ (a - chest), b + delta, s * X - 0.613 * Z + 0.181 * Y
        )
        key(f"Arm.{s}", rot.inverted() @ top, rot.inverted() @ extra)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", tilt, delta)
    for j in range(6):
        ringout = beat(
            "Attack",
            0.08 + 0.031 * j,
            0.197 + 0.034 * j,
            0.26 + 0.033 * j,
            0.47 + 0.027 * j,
        )
        key(
            f"Line.{j}",
            Q(X, 0.112 * sin(q + j) + 0.393 * ringout)
            @ Q(Y, -0.172 * cos(2 * q) - 0.192 * count),
        )
        key(f"Bell.{j}", Q(Y, 0.11 * sin(q + j) + 0.34 * ringout))
        key(f"Tongue.{j}", Q(X, 0.226 * cos(q + j) + 0.437 * ringout * sin(q * 7)))
    v = beat("Attack", 0.334, 0.552, 0.565, 0.866)
    show = beat("Attack", 0.266, 0.372, 0.564, 0.63)
    key("Echo", Q(Y, 4.29 * v), tilt.inverted() @ p(-0.039, 1.861, 0.018) * v)
    echo = rig.pose.bones["Echo"]
    echo.scale = (0.001 + show,) * 3
    echo.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
