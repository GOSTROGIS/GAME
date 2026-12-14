"""Petrel Wick • Rime Watch. Blender 4.3 -- petrel_wick/model.glb.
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
rng = random.Random(62445)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new("Petrel Wick", bpy.data.armatures.new("Rime Watch"))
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
    a = p(0.092 * s, -0.005, 0.923)
    k = p(0.123 * s, 0.069 - 0.039 * s, 0.543)
    b = p(0.141 * s, -0.038 - 0.104 * s, 0.123)
    legs[s] = a, k, b
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b + 0.166 * F, f"Shin.{s}")
    a = p(0.194 * s, 0.025, 1.503)
    k = p(s * 0.327, 0.124, 1.516 if s < 0 else 1.189)
    b = p(-0.482, 0.324, 1.783) if s < 0 else p(0.174, 0.362, 1.147)
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.093 * F, "Root")
    joint(
        f"Eye.{s}", head + p(s * 0.047, 0.098, 0), head + p(s * 0.047, 0.147, 0), "Head"
    )
    u = p(0.129 * s, 0.018, 0.956)
    joint(f"Coat.{s}", u, u - 0.417 * Z, "Root")
    a = head + p(s * 0.122, 0.094, -0.074)
    joint(f"Plait.{s}", a, a - 0.386 * Z, "Head")
    a = arms[s][1]
    joint(f"Fringe.{s}", a, a - 0.292 * Z, f"Arm.{s}")
grip = arms[-1][2]
harp = arms[1][2] + 0.044 * F
joint("Line", grip, grip - 0.1 * Z, "Hand.-1")
joint("Lyre", harp, harp + 0.182 * Z, "Hand.1")
for j in range(6):
    a = grip - 0.181 * j * Z
    joint(f"Knot.{j}", a, a - 0.181 * Z, "Line" if j == 0 else f"Knot.{j-1}")
for j in range(3):
    a = head + p(0, 0.179, -0.082)
    joint(f"Echo.{j}", a, a + 0.098 * F, "Head")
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
            * (1 + (0.056 if name == "Ash pallor" else 0.164) * f[:, :, None])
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
skin = patina("Ash pallor", (0.292, 0.151, 0.108), 0.628, 0, 0.149)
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
            (-0.153, 0.001, 0.001, 0.087),
            (-0.134, 0.049, 0.052, 0.066),
            (-0.094, 0.083, 0.083, 0.041),
            (-0.055, 0.102, 0.094, 0.025),
            (-0.026, 0.115, 0.116, 0.014),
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
        0.016 * gauss(l - 0.071, z + 0.038, 0.028, 0.021)
        - 0.012 * gauss(l - 0.076, z + 0.075, 0.029, 0.023)
        + 0.011 * gauss(x, z + 0.077, 0.062, 0.023)
        + 0.013 * gauss(x, z - 0.042, 0.078, 0.02)
        - 0.009 * gauss(l - 0.044 + 0.33 * (z + 0.081), z + 0.073, 0.006, 0.029)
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
            (-0.046, 0.148, 0.019, 0.034),
            (-0.031, 0.139, 0.016, 0.033),
            (-0.013, 0.129, 0.013, 0.029),
            (0.028, 0.111, 0.014, 0.025),
            (0.05, 0.097, 0.018, 0.017),
        ],
        t,
    )
    return head + p(w * sin(tau * v), y + d * cos(tau * v), z), mask, (t, v)


grid(36, 35, bridge, skin)
egg(head + p(0, 0.108, -0.134), 0.042, 0.036, 0.027, chin, skin)
egg(head + p(0.002, 0.135, -0.091), 0.032, 0.013, 0.018, mask, pitch, 29)
for j in sides:

    def mouth(t):
        return head + p(
            (t - 0.5) * 0.075,
            0.153 - 0.017 * (2 * t - 1) ** 2,
            -0.093 + j * 0.019 * sin(t * pi) + 0.0008 * cos(4 * t * pi),
        )

    tube(
        mouth,
        lambda t: 0.002 + 0.0035 * sin(t * pi),
        mask if j == 1 else chin,
        lip,
        25,
        9,
    )
for i in range(6):
    x = (i - 2.5) * 0.009
    egg(
        head + p(x, 0.15 - 11 * x * x, -0.079 - 0.002 * abs(i - 2.5) / 2.5),
        0.0048,
        0.004,
        0.005,
        mask,
        enamel,
        10,
    )
for s in sides:
    egg(head + p(0.016 * s, 0.147, -0.048), 0.013, 0.013, 0.011, mask, skin)
    egg(head + p(0.016 * s, 0.157, -0.055), 0.005, 0.004, 0.003, mask, blood)
    n = group(f"Eye.{s}")
    u = head + p(0.046 * s, 0.108, 0.003)
    egg(u, 0.022, 0.013, 0.013, n, enamel, 23)
    egg(u + p(-0.001 * s, 0.012, 0.003), 0.009, 0.004, 0.009, n, fog, 17)
    egg(u + p(-0.001 * s, 0.014, 0.003), 0.005, 0.002, 0.005, n, pitch)
    egg(u + p(-0.003, 0.016, 0.005), 0.0015, 0.001, 0.0015, n, chalk, 8)
    for j in sides:

        def lid(t):
            return u + p(
                s * (t - 0.5) * 0.052,
                0.01 - 0.009 * t + 0.009 * sin(t * pi),
                j * (0.003 + 0.008 * sin(t * pi)) + 0.002,
            )

        tube(lid, 0.006, mask, skin, 26, 7)
        tube(
            lambda t: lid(t) + 0.005 * F - j * 0.002 * Z,
            0.0013,
            mask,
            soot if j > 0 else scar,
            19,
            5,
        )
    for i in range(22):
        u0 = u + p(-s * 0.031, 0.018 + rf(-0.002, 0.002), rf(0.021, 0.029))
        arc(
            [
                u0,
                u0 + p(0.029 * s, -0.002, -0.003),
                u0 + p(0.055 * s, -0.019, -0.001),
                u0 + p(0.069 * s, -0.042, -0.009),
            ],
            lambda t: 0.0021 * (1 - t * t),
            mask,
            hide,
            16,
            4,
        )


# Trace the birthmark along the actual cheek surface.
def stain(t, v):
    u = 0.242 + 0.188 * t + 0.004 * sin(29 * v) * t**5
    half = (0.006 + 0.031 * t) * (0.93 + 0.134 * cos(21 * t) + 0.063 * sin(51 * t))
    a = -0.103 - 0.017 * cos(u * 13.4) + (2 * v - 1) * half + 0.002 * sin(t * 32)
    o = visage(u, a)[0]
    return o + p(-0.0012, 0.0012, 0), mask, (v, t)


grid(58, 26, stain, mark)
for i in range(67):
    t = rf(0.032, 0.998)
    u = stain(t, rf(-0.29, 0.02) if i % 2 else rf(0.98, 1.32))[0]
    egg(u, 0.0018, 0.001, 0.0026, mask, mark, 7)
egg(head + p(0, -0.047, 0.014), 0.16, 0.135, 0.198, mask, hood, 32)
for j in range(5):
    tube(
        lambda t: head
        + p(
            (0.131 + 0.006 * j) * cos(pi * t),
            0.049 - 0.013 * j + 0.041 * sin(pi * t),
            (0.247 + 0.006 * j) * sin(pi * t) - 0.104,
        ),
        0.021,
        mask,
        hood,
        52,
        9,
    )
for s in sides:
    for i in range(76):
        k = rf(-0.021, 0.014)
        u = head + p(s * rf(0, 0.041), 0.102 + k, 0.122 + rf(-0.006, 0.009))
        arc(
            [
                u,
                head + p(0.088 * s, 0.106 + k, 0.064),
                head + p(0.11 * s, 0.104 + k, 0.022),
                head + p(0.104 * s, 0.119 + k, -0.053),
                head + p(0.136 * s, 0.126 + k, -0.091),
            ],
            lambda t: 0.004 * (1 - t**6),
            mask,
            blonde if i % 4 else silver,
            21,
            4,
        )
    a = rig.data.bones[f"Plait.{s}"].head_local
    n = group(f"Plait.{s}")

    def braid(t, u):
        return a + p(
            (0.031 - 0.018 * t) * sin(u + 27 * t) - s * 0.041 * t,
            0.153 * sin(t * pi * 0.631) + 0.013 * sin(u * 2 + 54 * t),
            -0.517 * t,
        )

    for j in range(3):
        tube(
            lambda t: braid(t, j * tau / 3),
            lambda t: 0.022 - 0.011 * t,
            n,
            blonde,
            84,
            9,
        )
        for k in range(4):
            tube(
                lambda t: braid(t, j * tau / 3 + k * 0.27) + (0.018 - 0.008 * t) * F,
                0.0016,
                n,
                silver,
                84,
                4,
            )
    for j in range(8):
        u = braid(j / 8, 0.21) + 0.027 * F
        egg(u, 0.008, 0.008, 0.012, n, bright, 12)
    o = braid(0.999, 0)
    ring(o, 0.026 * X, 0.026 * Y, 0.008, n, thread)
    for i in range(42):
        arc(
            [
                o,
                o + p(rf(-0.021, 0.021), rf(-0.019, 0.019), -0.041),
                o + p(rf(-0.031, 0.031), rf(-0.031, 0.031), rf(-0.116, -0.071)),
            ],
            lambda t: 0.005 * (1 - t),
            n,
            blonde,
            11,
            4,
        )
night = patina("Crossing velvet", (0.019, 0.022, 0.057), 0.811, 0, 0.412)
fur = patina("Winter seal", (0.062, 0.041, 0.031), 0.875, 0, 0.36)
sleet = patina("Rime", (0.206, 0.183, 0.14), 0.718, 0, 0.221)


def layer(t, v, j):
    a = v * tau
    r = (
        0.381
        - 0.034 * j
        - 0.176 * t
        + 0.021 * sin(23 * a + t * 4)
        + 0.015 * cos(7 * a - 6 * t)
    )
    z = (
        0.298
        + 0.132 * j
        + (0.756 - 0.112 * j) * t
        + 0.077 * sin(3 * a + 0.515 * j) * (1 - t) ** 3
        + 0.05 * cos(a) * (1 - t) ** 2
    )
    w = mix("Root", f"Coat.{1 if sin(a)>0 else -1}", ease(1 - t))
    return p(r * sin(a), 0.023 + 0.836 * r * cos(a), z), w, (t, v)


for j in range(4):
    grid(23, 117, lambda t, v: layer(t, v, j), night if j % 2 else mulberry)
    for k in range(2):
        t = 0.015 + 0.067 * k
        grid(2, 143, lambda u, v: layer(t + 0.009 * u, v, j), sleet)
    for i in range(35):
        a = i / 35
        u, w, _ = layer(0.061, a, j)
        tip = layer(0.061, a + 0.021, j)[0]
        d = tip - u
        k = Z.cross(d).normalized()
        oval(u + 0.53 * d, d * 0.416, k * 0.006, 0.009 * Z, sleet, w, 9, 5)
        for s in sides:
            arc(
                [u + 0.27 * d, u + s * 0.012 * Z - 0.26 * d],
                lambda t: 0.005 * t + 0.001,
                w,
                sleet,
                6,
                4,
            )


def gown(t, v):
    a = v * tau
    z, r, d, o = profile(
        [
            (0.932, 0.211, 0.173, 0.002),
            (1.086, 0.16, 0.139, 0.009),
            (1.292, 0.181, 0.166, 0.036),
            (1.421, 0.211, 0.192, 0.048),
            (1.516, 0.216, 0.134, 0.061),
            (1.567, 0.126, 0.113, 0.078),
        ],
        t,
    )
    f = 0.009 * sin(13 * a + 17 * t)
    return (
        p((r + f) * sin(a), o + (d + f) * cos(a), z),
        mix("Root", "Chest", ease(t * 1.927)),
        (v, t),
    )


grid(39, 68, gown, mulberry)
arc([chest + 0.198 * Z, head - 0.086 * Z, head], 0.077, body, skin, 18, 17)
for i in range(5):
    ring(
        p(0, 0.053, 1.481 + 0.026 * i),
        (0.192 - 0.013 * i) * X,
        0.137 * Y + 0.017 * Z + 0.028 * cos(i * 2.2) * X,
        0.029,
        body,
        hood,
        36,
        9,
    )
for i in range(3):
    ring(
        p(0, 0.028, 1.022 + 0.027 * i),
        (0.208 - 0.009 * i) * X,
        0.184 * Y + 0.014 * Z,
        0.023,
        waist,
        hide,
        37,
    )
ring(p(-0.019, 0.214, 1.051), 0.047 * X, 0.036 * Z, 0.007, waist, brass)
egg(p(-0.193, 0.114, 0.961), 0.086, 0.068, 0.109, waist, hide)
for i in range(4):
    o = p(0.026 - 0.052 * i, 0.236, 0.847 + 0.039 * sin(i * 7))
    arc([p(-0.006, 0.218, 1.034), o], 0.005, waist, hide, 8, 5)
    post(o, o - 0.057 * Z, 0.011, waist, brass, 12, 0.027)
    bead(o - 0.059 * Z, 0.011, waist, iron)


def cape(t, v):
    a = v * tau
    l = 0.23 + 0.488 * (1 - cos(a)) + 0.069 * cos(9 * a)
    r = 0.119 + 0.234 * sin(t * pi * 0.776) + 0.027 * sin(17 * a + 3 * t) * t
    return (
        p(
            r * sin(a),
            0.048 + r * cos(a) * (0.68 + 0.25 * t),
            1.586 + 0.075 * sin(t * 5.2) - l * t,
        ),
        body,
        (v, t),
    )


grid(38, 84, cape, fur)
for i in range(918):
    t = rf(0.06, 0.98)
    v = rf(0, 1)
    u = cape(t, v)[0]
    tip = cape(t + 0.05, v)[0] + p(
        0.036 * sin(v * tau), 0.038 * cos(v * tau), rf(-0.134, -0.041)
    )
    mid = (u + tip) * 0.5 + p(0.019 * sin(v * tau), 0.02 * cos(v * tau), 0.017)
    arc(
        [u, mid, tip],
        lambda t: 0.016 * (1 - t**1.3),
        body,
        fur if i % 6 else sleet,
        6,
        4,
    )
for s in sides:
    a, k, b = legs[s]
    thigh, shin, shoe = [group(f"{n}.{s}") for n in ("Thigh", "Shin", "Foot")]
    arc(
        [a, k],
        lambda t: 0.091 + 0.021 * sin(t * pi) - 0.01 * t**4,
        thigh,
        night,
        21,
        21,
    )
    egg(k, 0.099, 0.092, 0.099, shin, night)
    arc([k, b], lambda t: 0.087 + 0.013 * sin(27 * t) - 0.026 * t, shin, night, 31, 16)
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
    arc([a, k], lambda t: 0.071 + 0.015 * sin(17 * t), arm, mulberry, 24, 15)
    egg(a, 0.09, 0.094, 0.078, arm, mulberry)
    egg(k, 0.079, 0.086, 0.091, arm, mulberry)
    arc([k, b], lambda t: 0.044 + 0.009 * sin(t * 4), low, skin, 16, 13)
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
            strap if i == 4 else mulberry,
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
            0.012,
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
    w = group(f"Fringe.{s}")
    for j in range(36):
        u = k + p(rf(-0.077, 0.077), rf(-0.057, 0.069), rf(0.016, 0.087))
        arc(
            [
                u,
                u + p(0.043 * s, 0, -0.173),
                u + p(0.061 * s, -0.064, rf(-0.506, -0.231)),
            ],
            lambda t: 0.027 * (1 - t * t),
            w,
            fur if j % 4 else sleet,
            12,
            6,
        )
    for j in range(6):
        ring(
            legs[s][1] - 0.13 * Z - 0.018 * j * Z,
            0.103 * X,
            0.103 * Y + 0.023 * Z,
            0.023,
            shin,
            fur,
            28,
            6,
        )
w = group("Line")
egg(grip, 0.021, 0.028, 0.039, w, hood)
for j in range(6):
    o = grip - j * 0.181 * Z
    w = group(f"Knot.{j}")
    for i in range(3):

        def strand(t):
            a = tau * (i / 3 + 4 * t)
            return o + p(0.006 * cos(a), 0.006 * sin(a), -0.181 * t)

        tube(strand, 0.0065, w, hood if i else chalk, 42, 5)
    for i in range(4):
        ring(
            o - (0.014 + 0.008 * i) * Z,
            0.016 * X,
            0.015 * F + 0.011 * sin(2 * i) * Z,
            0.007,
            w,
            thread,
            14,
            5,
        )
u = grip - 1.086 * Z
ring(u, 0.026 * X, 0.031 * Z, 0.007, w, bright)
post(u - 0.021 * Z, u - 0.071 * Z, 0.018, w, iron, 12, 0.034)
egg(u - 0.096 * Z, 0.053, 0.056, 0.074, w, steel, 21)
for i in range(3):
    ring(u - (0.097 + 0.012 * i) * Z, 0.053 * X, 0.055 * F, 0.002, w, brass)
o = harp + 0.151 * Z
w = group("Lyre")
for j in range(3):
    ring(
        o + j * 0.011 * F,
        0.144 * X,
        0.151 * Z,
        0.018,
        w,
        bright if j % 2 else iron,
        61,
        9,
    )
for j in range(41):
    a = j * tau / 41
    u = o + p(0.146 * cos(a), 0.039, 0.151 * sin(a))
    egg(u, 0.005, 0.003, 0.005, w, brass, 8)
for j in range(7):
    x = 0.026 * (j - 3)
    height = 0.142 * sqrt(1 - (x / 0.144) ** 2)
    a = o + x * X
    post(a - height * Z, a + height * Z, 0.0019, w, bright if j % 2 else brass, 7)
    egg(a + height * Z + 0.025 * F, 0.009, 0.011, 0.009, w, steel)
for a in [0, pi * 0.5, pi]:
    d = X * cos(a) + Z * sin(a)
    cross = Z * cos(a) - X * sin(a)

    def fin(t, v):
        v = 2 * v - 1
        return (
            o
            + (0.134 + t * (0.081 + 0.019 * v * v)) * d
            + v * (0.02 + 0.059 * t) * cross
            + 0.016 * F * sin(t * pi),
            w,
            (v, t),
        )

    grid(13, 14, fin, steel)
    for j in range(7):
        tube(lambda t: fin(t, j / 6)[0], lambda t: 0.007 - 0.005 * t, w, bright, 15, 6)
for j in range(3):
    u = head + p(0, 0.179, -0.082)
    w = group(f"Echo.{j}")
    ring(u, 0.219 * X, 0.187 * Z, 0.008, w, spume, 23, 5)
h.finish("Depths instead of hymns")
counts = dict(Idle=114, Move=46, Attack=100, Hit=30, Victory=116, Yield=84)


def pose(name, t, q, key, beat):
    count = beat("Attack", 0.023, 0.222, 0.247, 0.351)
    pour = beat("Attack", 0.234, 0.456, 0.509, 0.853)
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
    rot = Q(Z, 0.084 * sin(q) + 0.332 * pour - 0.271 * count + 0.171 * recoil) @ Q(
        X, 0.123 * pour - 0.14 * win + 0.339 * fall
    )
    key("Chest", rot)
    key(
        "Head",
        Q(Z, 0.146 * cos(q) + 0.097 * count - 0.361 * pour)
        @ Q(X, -0.093 + 0.055 * sin(q) - 0.151 * count - 0.16 * win + 0.207 * pour),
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
            f"Plait.{s}",
            Q(X, 0.112 * sin(q + s) - 0.04 - 0.143 * pour)
            @ Q(Y, 0.096 * cos(2 * q + s)),
        )
        key(
            f"Fringe.{s}",
            Q(Y, 0.249 * sin(2 * q + s) - 0.17 * s * count)
            @ Q(X, 0.21 * cos(q + s) + 0.26 * pour),
        )
    for s, (a, k, b) in arms.items():
        dest = b + p(0.019 * sin(q), -0.066 * s * walk * cos(q), 0.013 * sin(q))
        if s < 0:
            wrist = Q(X, 0.125 * cos(q) + 0.113 * count - 0.433 * pour)
            dest += (
                p(-0.124, -0.136, 0.062) * count
                + p(0.172, 0.311, -0.271) * pour
                + 0.109 * win * Z
                - 0.41 * Z * fall
            )
        else:
            wrist = Q(X, 0.062 * cos(q) + 0.093 * pour) @ Q(
                Y, 0.084 * sin(q) + 0.21 * win
            )
            dest += p(0.17, 0.065, 0.088) * pour + 0.224 * win * Z + 0.035 * count * Z
        origin = chest + rot @ (a - chest)
        top, low, extra = solve(a, k, b, origin, dest, s * X - 0.47 * Z + 0.284 * Y)
        key(f"Arm.{s}", rot.inverted() @ top, rot.inverted() @ extra)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", wrist, dest - b)
    key("Line", Q())
    key("Lyre", Q())
    for j in range(6):
        bell = beat(
            "Attack",
            0.251 + 0.024 * j,
            0.444 + 0.018 * j,
            0.502 + 0.018 * j,
            0.717 + 0.031 * j,
        )
        arc_angle = 0.907 if j == 0 else 0.158
        key(
            f"Knot.{j}",
            Q(
                X,
                (0.123 if j == 0 else 0.039) * sin(q * 2 - j * 0.55)
                - arc_angle * bell
                + 0.078 * count,
            )
            @ Q(Y, 0.057 * cos(2 * q - j * 0.56) - 0.046 * bell),
        )
    for j in range(3):
        pulse = beat(
            "Attack",
            0.292 + j * 0.055,
            0.462 + j * 0.055,
            0.466 + j * 0.055,
            0.47 + j * 0.055,
        )
        key(
            f"Echo.{j}",
            Q(Y, 0.384 * sin(2 * q + j)),
            p(0.062 * sin(q + j), 2.131, -0.363) * pulse - 0.058 * F,
        )
        wave = rig.pose.bones[f"Echo.{j}"]
        wave.scale = (max(0.0001, pulse**0.667),) * 3
        wave.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
