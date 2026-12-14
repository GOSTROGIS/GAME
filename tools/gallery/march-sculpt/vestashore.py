"""Vesta Shore • The Company of Unclaimed Dead. Blender 4.3 -- vesta_shore/model.glb.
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
rng = random.Random(74194)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Vesta Shore", bpy.data.armatures.new("The Company of Unclaimed Dead")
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
head = p(0.009, 0.069, 1.752)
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
    a = p(0.189 * s, 0.037, 1.476)
    k = p(s * 0.357, 0.173, 1.261 + 0.037 * s)
    b = p(-0.039 + 0.368 * s, 0.376, 1.451 + 0.144 * s)
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.093 * F, "Root")
    joint(
        f"Eye.{s}", head + p(s * 0.047, 0.098, 0), head + p(s * 0.047, 0.147, 0), "Head"
    )
    u = p(0.129 * s, 0.018, 0.956)
    joint(f"Coat.{s}", u, u - 0.417 * Z, "Root")
    a = p(0.145 * s, -0.014, 1.476)
    joint(f"Mantle.{s}", a, a - 0.714 * Z, "Chest")
    joint(f"Train.{s}", a - 0.714 * Z, a - 1.281 * Z, f"Mantle.{s}")
for i in range(5):
    a = p(0.078 * (i - 2), 0.211, 0.89)
    joint(f"Tally.{i}", a, a - 0.262 * Z, "Root")
roll = arms[1][2] + p(-0.012, -0.183, 0.028)
joint("Linen", roll, roll + 0.253 * F, "Hand.1")
for i in range(11):
    a = roll + p(0.156, 0.12, -0.123 * i)
    joint(f"Sheet.{i}", a, a - 0.123 * Z, "Linen" if not i else f"Sheet.{i-1}")
letters = arms[-1][2] + 0.088 * F
joint("Mail", letters, letters + 0.254 * Z, "Hand.-1")
for i in range(7):
    a = letters + F * 0.013 * i
    joint(f"Seal.{i}", a, a + 0.199 * Z, "Mail")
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
skin = patina("Copper", (0.161, 0.062, 0.029), 0.628, 0, 0.149)
raw = patina("Inflamed graft", (0.191, 0.042, 0.026), 0.55, 0, 0.227)
blood = patina("Dried blood", (0.089, 0.008, 0.004), 0.428)
scar = patina("Furrow", (0.11, 0.04, 0.018), 0.71)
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
            (-0.153, 0.001, 0.001, 0.087),
            (-0.125, 0.054, 0.052, 0.066),
            (-0.087, 0.079, 0.083, 0.041),
            (-0.055, 0.102, 0.094, 0.025),
            (-0.026, 0.113, 0.116, 0.014),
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
        0.019 * gauss(l - 0.071, z + 0.038, 0.028, 0.021)
        - 0.022 * gauss(l - 0.076, z + 0.075, 0.029, 0.023)
        + 0.011 * gauss(x, z + 0.077, 0.062, 0.023)
        + 0.013 * gauss(x, z - 0.042, 0.078, 0.02)
        - 0.009 * gauss(l - 0.044 + 0.33 * (z + 0.081), z + 0.073, 0.006, 0.029)
    )
    return head + p(x, y, z), mask, (v, t)


grid(67, 76, visage, skin)
mark = patina("Port wine", (0.121, 0.012, 0.032), 0.671, 0, 0.26)
lip = patina("Cold rose", (0.083, 0.022, 0.013), 0.596, 0, 0.031)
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


def lipline(t):
    return head + p(
        (t - 0.5) * 0.067,
        0.147 - 0.024 * (2 * t - 1) ** 2,
        -0.082 - 0.013 * (2 * t - 1) ** 2 - 0.0014 * cos(4 * t * pi),
    )


for j in sides:
    tube(
        lambda t: lipline(t) + j * 0.0035 * sin(t * pi) * Z,
        lambda t: 0.0004 + (0.004 if j > 0 else 0.0054) * sin(t * pi),
        mask if j > 0 else chin,
        lip,
        27,
        9,
    )
tube(lambda t: lipline(t) + 0.005 * F, 0.0008, mask, blood, 29, 6)
for s in sides:
    egg(head + p(0.016 * s, 0.147, -0.048), 0.013, 0.013, 0.011, mask, skin)
    egg(head + p(0.016 * s, 0.157, -0.055), 0.005, 0.004, 0.003, mask, blood)
    n = group(f"Eye.{s}")
    u = head + p(0.046 * s, 0.111, 0.003)
    egg(u, 0.022, 0.013, 0.013, n, enamel, 23)
    egg(u + p(-0.001 * s, 0.012, 0.003), 0.009, 0.004, 0.009, n, hide, 17)
    egg(u + p(-0.001 * s, 0.016, 0.003), 0.0055, 0.0025, 0.0055, n, pitch)
    egg(u + p(-0.003, 0.019, 0.005), 0.0017, 0.001, 0.0017, n, chalk, 8)
    for j in sides:

        def lid(t):
            return u + p(
                s * (t - 0.5) * 0.052,
                0.012 - 0.013 * t + 0.008 * sin(t * pi),
                j * (0.001 + 0.009 * sin(t * pi)) + 0.001 * t,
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
        u0 = u + p(-s * 0.031, 0.018 + rf(-0.002, 0.002), rf(0.021, 0.029))
        arc(
            [
                u0,
                u0 + p(0.029 * s, -0.002, 0.006),
                u0 + p(0.055 * s, -0.019, 0.003),
                u0 + p(0.069 * s, -0.042, -0.009),
            ],
            lambda t: 0.0021 * (1 - t * t),
            mask,
            hide,
            16,
            4,
        )
    for i in range(43):
        u = visage(rf(0.344, 0.434), s * rf(0.024, 0.175))[0]
        r = rf(0.0003, 0.0013)
        egg(u, r, 0.00065, r, mask, lip if i % 3 else chestnut, 8)
for s in sides:
    for j in range(3):
        x = 0.038 + 0.007 * j
        arc(
            [
                head + p(0.021 * s, 0.141, -0.052),
                head + p(x * s, 0.129, -0.071),
                head + p((x + 0.004) * s, 0.121 - 0.009 * j, -0.089),
                head + p((x + 0.009) * s, 0.099, -0.111),
            ],
            0.0019,
            mask,
            scar,
        )
        tube(
            lambda t: head
            + p(
                s * (0.019 + 0.054 * t),
                0.127 - 0.026 * t**2 - 0.003 * j,
                -0.006 - 0.004 * j - 0.008 * sin(pi * t),
            ),
            0.0013,
            mask,
            scar,
            19,
            5,
        )
    egg(head + p(s * 0.105, 0, -0.023), 0.023, 0.029, 0.039, mask, skin)
    ring(head + p(s * 0.123, 0.022, -0.072), 0.013 * X, 0.024 * Z, 0.003, mask, brass)
    for i in range(39):
        u = head + p(s * rf(0.087, 0.117), rf(0.014, 0.061), 0.053)
        arc(
            [
                u,
                u + p(0.015 * s, 0.01, -0.031),
                u + p(0.009 * s, -0.018, -0.094),
                u + p(0.027 * s, -0.065, rf(-0.222, -0.143)),
            ],
            lambda t: 0.0028 * (1 - t * t),
            mask,
            silver if i % 4 == 0 else wool,
            17,
            5,
        )
linen = patina("Grave linen", (0.347, 0.266, 0.181), 0.814, 0, 0.427)
seam = patina("Unbleached flax", (0.522, 0.411, 0.268), 0.78, 0, 0.273)
egg(head + p(0, -0.088, 0.093), 0.178, 0.195, 0.196, mask, linen, 38)
for j in range(10):
    a = j / 10
    u = head + p(0, -0.042 - 0.077 * a, 0.041 + 0.206 * a)
    r = 0.141 + 0.027 * sin(pi * a) - 0.054 * a**7
    ring(
        u,
        r * X + 0.038 * sin(1.4 * j) * Z,
        (r + 0.013) * F + (0.046 - 0.019 * a) * Z,
        0.027,
        mask,
        linen,
        69,
        11,
    )
    ring(
        u + 0.019 * Z,
        (r + 0.014) * X + 0.038 * sin(1.4 * j) * Z,
        (r + 0.026) * F + (0.046 - 0.019 * a) * Z,
        0.004,
        mask,
        seam,
        67,
    )
for i in range(7):
    a = (1 + i) / 10
    u = head + p(
        0.013,
        -0.042
        - 0.077 * a
        + 0.141
        + 0.027 * sin(pi * a)
        - 0.054 * a**7
        + 0.041
        + 0.008 * (i == 6),
        0.041 + 0.206 * a + 0.046 - 0.019 * a + 0.003 * sin(1.4 * (1 + i)),
    )
    post(u - 0.019 * X, u + 0.019 * X + 0.005 * Z, 0.004, mask, strap, 8)
    if i:
        post(last, u, 0.002, mask, strap)
    last = u
night = patina("Court broadcloth", (0.021, 0.031, 0.042), 0.811, 0, 0.412)
fur = patina("Winter seal", (0.062, 0.041, 0.031), 0.875, 0, 0.36)
sleet = patina("Rime", (0.206, 0.183, 0.14), 0.718, 0, 0.221)


def layer(t, v, j):
    a = v * tau
    r = (
        0.352
        - 0.034 * j
        - 0.176 * t
        + 0.021 * sin(23 * a + t * 4)
        + 0.015 * cos(7 * a - 6 * t)
    )
    z = (
        0.234
        + 0.094 * j
        + (0.82 - 0.074 * j) * t
        + 0.038 * sin(3 * a + 0.515 * j) * (1 - t) ** 3
        + 0.05 * cos(a) * (1 - t) ** 2
    )
    w = mix("Root", f"Coat.{1 if sin(a)>0 else -1}", ease(1 - t))
    return p(r * sin(a), 0.023 + 0.836 * r * cos(a), z), w, (t, v)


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


grid(39, 68, gown, night)
arc([chest + 0.198 * Z, head - 0.086 * Z, head], 0.062, body, skin, 18, 17)
net = patina("Knotted hemp", (0.336, 0.255, 0.174), 0.829, 0, 0.236)
for j in range(2):
    grid(37, 137, lambda t, v: layer(t, v, j), night)
for i in range(9):
    u, w, _ = gown(0.064 + i * 0.091, 0)
    stud(u + 0.018 * F, F, 0.014, w, brass)
for s in sides:
    arc(
        [
            head + p(0.119 * s, 0.062, -0.153),
            head + p(0.134 * s, -0.016, -0.203),
            head + p(0.163 * s, -0.086, -0.179),
            head + p(0.026 * s, -0.21, -0.148),
        ],
        0.056,
        body,
        soot,
        21,
        14,
    )

    def cloak(t, v):
        a = (0.31 + v * 0.692) * pi
        r = 0.263 + 0.242 * t + 0.03 * sin(41 * v + 4 * t)
        z = (
            1.512
            - 1.247 * t
            + 0.03 * sin(11 * v + 7 * t)
            + 0.021 * sin(23 * v) * t**4
            + 0.051 * cos(7 * v)
        )
        u = p(s * r * sin(a), r * cos(a) - 0.272 * t, z)
        w = (
            mix("Chest", f"Mantle.{s}", ease(t * 4.5))
            if t < 0.37
            else mix(f"Mantle.{s}", f"Train.{s}", ease((t - 0.37) * 3.7))
        )
        return u, w, (t, v)

    grid(66, 75, cloak, wool)

    def cord(t, v):
        a = (0.31 + v * 0.692) * pi
        u, w, _ = cloak(t, v)
        return u + p(s * 0.025 * sin(a), 0.025 * cos(a), 0), w, (t, v)

    for j in range(13):
        for sign in sides:

            def rope(t, v):
                a = (j + 0.27 + sign * 0.235 * sin(11 * t) + 0.062 * v) / 13
                return cord(0.049 + 0.604 * t, a)

            grid(49, 2, rope, net)
        for i in range(3):
            u, w, _ = rope(i * pi / 11, 0.25)
            bead(u, 0.012, w, net)
for i in range(2):
    ring(
        p(0, 0.017, 0.941 + 0.074 * i),
        0.235 * X,
        0.21 * Y + 0.011 * Z,
        0.026,
        waist,
        hide,
        42,
    )


def apron(t, v):
    a = (v - 0.5) * 1.776
    u, w, _ = layer(0.284 + 0.619 * t, a / tau, 0)
    return u + p(0.042 * sin(a), 0.049 * cos(a), 0.032 * cos(9 * v)), w, (t, v)


grid(40, 56, apron, linen)
for i in range(5):
    u = rig.data.bones[f"Tally.{i}"].head_local
    w = group(f"Tally.{i}")
    arc(
        [u - 0.054 * F + 0.067 * Z, u + 0.046 * F, u + 0.096 * F - 0.303 * Z],
        0.009,
        w,
        strap,
    )
    for j in range(8):
        v = u + p(0, 0.062 + 0.009 * j, -0.019 - 0.036 * j)
        post(v, v + 0.009 * F, 0.03, w, net, 16)
        for k in range(1 + j % 3):
            z = v + p(0.008 * (k - j % 3 * 0.5), 0.011, -0.013)
            post(z, z + 0.021 * Z, 0.0019, w, strap, 5)
for i in range(2):
    u = p(-0.238, 0.133, 0.903 - 0.168 * i)
    egg(u, 0.091, 0.083, 0.093, waist, hide)
    ring(u + 0.033 * Z, 0.087 * X, 0.081 * Y, 0.013, waist, strap)
    stud(u + 0.081 * F, F, 0.016, waist)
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
    arc([a, k], lambda t: 0.061 + 0.012 * sin(17 * t), arm, night, 24, 15)
    egg(a, 0.09, 0.094, 0.078, arm, night)
    egg(k, 0.079, 0.086, 0.091, arm, night)
    arc([k, b], lambda t: 0.044 + 0.009 * sin(t * 4), low, night, 16, 13)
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
            strap if i == 4 else night,
        )
    egg(b, 0.044, 0.056, 0.047, hand, skin)
    for j in range(4):
        u = b + p(s * 0.031, 0.012, 0.032 - 0.018 * j)
        arc(
            [
                u,
                u + p(0.007 * s, 0.058, 0.014),
                u + p(-s * 0.019, 0.091, 0.018),
                u + p(-s * 0.072, 0.099, 0.011),
            ],
            0.011,
            hand,
            skin,
            16,
            7,
        )
    arc(
        [
            b - s * 0.023 * X,
            b + p(-s * 0.041, 0.045, 0.019),
            b + p(-s * 0.032, 0.064, 0.063),
        ],
        0.014,
        hand,
        skin,
    )
w = group("Linen")


def shroud(t, v):
    a = v * tau
    r = 0.165 + 0.008 * sin(21 * a + 5 * t) + 0.007 * cos(t * 24 + 7 * a)
    return roll + p(r * sin(a), 0.716 * t - 0.452, r * cos(a)), w, (t, v)


grid(39, 97, shroud, linen)
for j in sides:
    u = roll + (0.358 * j - 0.094) * F
    post(u - 0.005 * F, u + 0.005 * F, 0.165, w, linen, 39)
    tube(
        lambda t: u + p(0.169 * t * sin(41 * t), 0.009 * j, 0.169 * t * cos(41 * t)),
        0.008,
        w,
        seam,
        213,
        7,
    )
for i in range(3):
    u = roll + (0.124 - 0.219 * i) * F
    ring(u, 0.174 * X, 0.174 * Z, 0.011, w, strap, 45)
    for j in sides:
        a = u + p(0.119 * j, 0, 0.128)
        bead(a, 0.021, w, hide)
        if i:
            arc([a, a + p(0.028 * j, 0.11, -0.033), a + 0.219 * F], 0.007, w, strap)


def unfurl(t, v):
    u = p(
        0.156 + 0.109 * ease(t * 9) + 0.024 * sin(8 * t + 23 * v),
        0.269 - 0.482 * v,
        -1.353 * t + 0.017 * sin(11 * v) * t**4,
    )
    w = mix(
        f"Sheet.{min(10,int(t*11))}", f"Sheet.{min(10,int(t*11)+1)}", ease(t * 11 % 1)
    )
    return roll + u, w, (v, t)


grid(91, 49, unfurl, linen)
for i in range(3):
    grid(3, 49, lambda t, v: unfurl(0.937 + 0.021 * i + 0.006 * t, v), seam)
for i in range(28):
    u, w, _ = unfurl(0.999, (i + 0.5) / 28)
    arc(
        [u, u + 0.01 * X - 0.021 * Z, u + 0.013 * X - rf(0.032, 0.062) * Z],
        0.003,
        w,
        linen,
    )
paper = patina("Vellum", (0.547, 0.358, 0.193), 0.752, 0, 0.362)
wax = patina("Red seal", (0.211, 0.007, 0.004), 0.41, 0, 0.173)
for i in range(7):
    a = 0.197 * (i - 3)
    x = X * cos(a) + Z * sin(a)
    z = Z * cos(a) - X * sin(a)
    u = letters + 0.013 * i * F
    w = group(f"Seal.{i}")

    def leaf(t, v):
        return (
            u
            + 0.132 * (v - 0.5) * x
            + (0.24 * t - 0.041) * z
            + F * 0.006 * sin(3 * pi * t),
            w,
            (t, v),
        )

    grid(15, 7, leaf, paper)
    for s in sides:
        arc(
            [
                leaf(0.996, (s + 1) * 0.5)[0],
                leaf(0.879, 0.5 + 0.25 * s)[0] + F * 0.006,
                leaf(0.72, 0.5)[0] + F * 0.008,
            ],
            0.002,
            w,
            hide,
        )
    v = leaf(0.72, 0.5)[0] + 0.003 * F
    post(v, v + 0.009 * F, 0.021, w, wax)
    ring(v + 0.011 * F, x * 0.014, z * 0.014, 0.002, w, blood)
    post(v - 0.061 * z, v - 0.087 * z, 0.011, w, wax, 6, 0.002)
w = group("Mail")
ring(letters + 0.041 * F + 0.044 * Z, 0.102 * X, 0.066 * Y, 0.008, w, blood)
h.finish("Seven marks upon the brow")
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
        0.144 * pour - 0.086 * recoil,
        0.014 * cos(q)
        - 0.044 * fall
        - 0.037 * walk * (1 + cos(2 * q))
        - 0.073 * recoil,
    )
    key("Root", Q(), shift)
    rot = Q(Z, 0.084 * sin(q) + -0.151 * pour + 0.427 * count + 0.171 * recoil) @ Q(
        X, 0.09 * pour - 0.14 * win + 0.131 * fall
    )
    key("Chest", rot)
    key(
        "Head",
        Q(Z, 0.146 * cos(q) + 0.391 * count + 0.254 * pour)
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
            Q(X, -0.097 - 0.381 * walk * max(0, -cos(phase)) - 0.139 * fall),
        )
        key(f"Eye.{s}", Q(Z, 0.137 * cos(2 * q) + 0.192 * count))
        key(
            f"Mantle.{s}",
            Q(X, -0.067 + 0.061 * cos(phase) - 0.111 * pour + 0.013 * walk)
            @ Q(Y, -0.053 * s * walk),
        )
        key(f"Train.{s}", Q(X, 0.067 * sin(phase) + 0.19 * pour - 0.066 * fall))
    for i in range(5):
        key(
            f"Tally.{i}",
            Q(X, -0.149 + 0.089 * sin(2 * q + 0.4 * i) - 0.267 * pour - 0.29 * walk)
            @ Q(Y, 0.084 * sin(q + i * 0.21)),
        )
    for s, (a, k, b) in arms.items():
        if s < 0:
            delta = p(
                0.294 * count + 0.172 * pour,
                0.03 * sin(q) + 0.181 * pour,
                0.047 * cos(q) + 0.193 * count - 0.212 * fall + 0.109 * win,
            )
            hand = Q(Y, 0.087 * sin(q) + 0.177 * count) @ Q(
                X, 0.059 * sin(q) + 0.337 * pour
            )
        else:
            delta = p(
                0.051 * pour,
                0.021 * cos(q) + 0.068 * pour,
                0.024 * sin(q) + 0.096 * win - 0.041 * fall,
            )
            hand = Q(X, 0.049 * sin(q) + 0.077 * count)
        dest = b + delta
        origin = chest + rot @ (a - chest)
        top, low, extra = solve(a, k, b, origin, dest, s * X - 0.62 * Z + 0.066 * Y)
        key(f"Arm.{s}", rot.inverted() @ top, rot.inverted() @ extra)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", hand, delta)
    for i in range(11):
        key(
            f"Sheet.{i}",
            Q(Y, -0.027 + 0.036 * sin(2 * q - i * 0.359) - 0.018 * win)
            @ Q(X, 0.029 * sin(q - 0.34 * i) + 0.069 * walk - 0.094 * pour),
        )
    for i in range(7):
        r = beat(
            "Attack",
            0.24 + 0.019 * i,
            0.442 + 0.019 * i,
            0.446 + 0.019 * i,
            0.689 + 0.023 * i,
        )
        key(
            f"Seal.{i}",
            Q(X, -r * (4.79 + 0.164 * i)) @ Q(Z, 0.074 * cos(2 * q + i) + r * 3.127),
            p(
                0.334 * sin(i * 1.053) + 0.128,
                1.438 + 0.243 * (i == 3),
                0.478 + 0.246 * cos(i) + 0.359 * sin(r * pi),
            )
            * r,
        )


bake(rig, tuple(counts.values()), pose)
