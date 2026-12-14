"""Burnie Vell • Chain Divers. Blender 4.3 -- burnie_vell/model.glb.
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
rng = random.Random(61091)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Burnie Vell", bpy.data.armatures.new("Chain Divers")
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
    a = p(0.129 * s, -0.005, 0.923)
    k = p(0.174 * s, 0.069 - 0.039 * s, 0.543)
    b = p(0.196 * s, -0.038 - 0.104 * s, 0.123)
    legs[s] = a, k, b
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b + 0.166 * F, f"Shin.{s}")
    a = p(0.258 * s, 0.051, 1.503)
    k = p(s * 0.413, 0.146, 1.427 if s < 0 else 1.18)
    b = p(-0.451, 0.367, 1.714) if s < 0 else p(0.566, 0.318, 1.031)
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.093 * F, "Root")
    joint(
        f"Eye.{s}", head + p(s * 0.047, 0.098, 0), head + p(s * 0.047, 0.147, 0), "Head"
    )
    u = p(0.129 * s, 0.018, 0.956)
    joint(f"Coat.{s}", u, u - 0.417 * Z, "Root")
anchor = p(-0.184, 0.234, 0.958)
joint("Chain", anchor, anchor - 0.197 * Z, "Root")
grip = arms[-1][2]
pot = arms[1][2] - 0.192 * X
joint("Ladle", grip, grip + 0.217 * Z, "Hand.-1")
joint("Stockpot", pot, pot + 0.126 * Z, "Hand.1")
bowl = grip + p(0.057, 0.123, -0.192)
joint("Vapour", bowl, bowl + 0.184 * Z, "Ladle")
for s in sides:
    a = pot + p(0, s * 0.174, 0.09)
    joint(f"Bail.{s}", a, a - 0.092 * Z, "Stockpot")
for i in range(5):
    u = bowl + p(i * 0.016 - 0.033, 0.041, 0.008)
    joint(f"Broth.{i}", u, u + 0.046 * Z, "Ladle")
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
            * (1 + 0.164 * f[:, :, None])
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
skin = patina("Ash pallor", (0.292, 0.151, 0.108), 0.628, 0, 0.41)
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


def egg(o, x, y, z, w, m, k=16):
    oval(o, x * X, y * Y, z * Z, m, w, k, k // 2)


ochre = patina("Tattered oilskin", (0.373, 0.18, 0.029), 0.652, 0, 0.431)
silver = patina("Frosted ends", (0.487, 0.401, 0.293), 0.72)
beard = patina("Bay whiskers", (0.134, 0.043, 0.019), 0.91, 0, 0.221)
scarlet = patina("Madder", (0.137, 0.009, 0.005), 0.821, 0, 0.248)
navy = patina("Boat cloth", (0.017, 0.024, 0.046), 0.87, 0, 0.121)
sea = patina("December sea", (0.04, 0.134, 0.169), 0.26)


def bellcurve(x, z, w, d):
    return exp(-((x / w) ** 2 + (z / d) ** 2))


def face(t, v):
    a = tau * v
    z, r, d, offset = profile(
        [
            (-0.131, 0.001, 0.001, 0.07),
            (-0.118, 0.078, 0.081, 0.051),
            (-0.092, 0.108, 0.097, 0.028),
            (-0.054, 0.116, 0.105, 0.012),
            (-0.027, 0.116, 0.111, 0.012),
            (0.005, 0.112, 0.11, 0.011),
            (0.047, 0.119, 0.119, 0.005),
            (0.106, 0.118, 0.11, -0.012),
            (0.169, 0.069, 0.048, -0.003),
            (0.173, 0.001, 0.001, 0),
        ],
        t,
    )
    x = r * sin(a)
    y = offset + d * cos(a)
    l = abs(x)
    y += max(0, cos(a)) * (
        0.013 * bellcurve(l - 0.074, z + 0.038, 0.037, 0.021)
        - 0.012 * bellcurve(l - 0.046, z, 0.027, 0.015)
        + 0.029 * bellcurve(x, z + 0.071, 0.061, 0.025)
        + 0.017 * bellcurve(x, z - 0.031, 0.079, 0.017)
        - 0.009 * bellcurve(l - 0.041 + 0.35 * (z + 0.067), z + 0.059, 0.007, 0.031)
    )
    return head + p(x, y, z), mask, (v, t)


grid(62, 82, face, skin)
egg(head + p(0, 0.098, -0.104), 0.038, 0.033, 0.025, chin, skin)

for s in sides:
    egg(head + p(0.021 * s, 0.165, -0.044), 0.018, 0.024, 0.016, mask, skin)
    egg(head + p(0.024 * s, 0.184, -0.052), 0.006, 0.007, 0.004, mask, blood)
    u = head + p(0.047 * s, 0.107, 0.001)
    n = group(f"Eye.{s}")
    egg(u, 0.022, 0.014, 0.014, n, enamel, 24)
    egg(u + p(-s * 0.002, 0.011, 0), 0.009, 0.004, 0.009, n, sea, 14)
    egg(u + 0.016 * F, 0.005, 0.003, 0.006, n, pitch)
    egg(u + p(-0.003, 0.019, 0.003), 0.0017, 0.001, 0.0017, n, silver, 8)
    for j in (-1, 1):

        def lid(t):
            return u + p(
                s * (t - 0.5) * 0.053,
                0.012 - 0.009 * t + 0.006 * sin(t * pi),
                j * (0.003 + 0.007 * sin(t * pi)) + 0.008 * (t - 0.5),
            )

        tube(lid, lambda t: 0.004 + 0.003 * sin(t * pi), mask, skin, 27, 8)
        tube(lambda t: lid(t) + 0.006 * F - j * 0.002 * Z, 0.0012, mask, hide, 21, 5)
    for j in range(2):
        arc(
            [
                u + p(-0.021 * s, 0.012, -0.011),
                u + p(0.006 * s, 0.01, -0.015 - j * 0.004),
                u + p(0.039 * s, -0.01, -0.011 - j * 0.004),
            ],
            0.0014,
            mask,
            scar,
            16,
            5,
        )
    for j in range(22):
        q = u + p(-0.034 * s, 0.016 + rf(-0.004, 0.006), rf(0.008, 0.024))
        arc(
            [q, q + p(0.046 * s, 0.002, 0.017), q + p(0.082 * s, -0.048, 0.001)],
            lambda t: 0.0037 * (1 - 0.951 * t),
            mask,
            silver if j % 4 == 0 else soot,
            12,
            4,
        )
    ear = head + p(0.108 * s, 0, -0.026)
    egg(ear, 0.022, 0.029, 0.045, mask, skin)
    ring(ear + 0.016 * s * X, 0.021 * Y, 0.037 * Z, 0.005, mask, scar)
for i in range(3):
    arc(
        [
            head + p(-0.073, 0.091, 0.046 + 0.009 * i),
            head + p(-0.011, 0.121, 0.039 + 0.009 * i),
            head + p(0.074, 0.09, 0.048 + 0.009 * i),
        ],
        0.0021,
        mask,
        scar,
        23,
        6,
    )
for i in range(22):
    x = rf(-0.017, 0.017)
    egg(
        head + p(x, 0.201 - 0.007 * (x / 0.017) ** 2, rf(-0.05, -0.032)),
        0.002,
        0.001,
        0.002,
        mask,
        raw if i % 4 else skin,
        7,
    )
egg(head + p(0, 0.147, -0.086), 0.048, 0.011, 0.006, chin, pitch)
egg(head + p(0, 0.144, -0.093), 0.039, 0.012, 0.008, chin, scar)
for s in sides:
    arc(
        [
            head + p(0.003 * s, 0.159, -0.065),
            head + p(0.044 * s, 0.132, -0.073),
            head + p(0.067 * s, 0.101, -0.122),
        ],
        lambda t: 0.021 - 0.009 * t,
        mask,
        soot,
        21,
        12,
    )
    for j in range(80):
        h0 = rf(-0.013, 0.011)
        arc(
            [
                head + p(0.004 * s, 0.16, -0.063 + h0),
                head + p(0.038 * s, 0.173, -0.074 + h0),
                head + p(0.073 * s, 0.109 + rf(-0.022, 0.019), -0.088 + h0),
                head + p(s * rf(0.069, 0.098), rf(0.056, 0.111), rf(-0.17, -0.1)),
            ],
            lambda t: 0.0033 * (1 - t * t),
            mask,
            soot if j % 9 else silver,
            19,
            5,
        )
    for i in range(101):
        a = rf(1.172, pi)
        u = head + p(0.114 * s * sin(a), 0.113 * cos(a), rf(0.034, 0.102))
        arc(
            [
                u,
                u + p(0.021 * s, -0.047, -0.043),
                u + p(0.004 * s, -0.05, -0.089),
                u + p(0.033 * s, -0.089, -0.135),
            ],
            lambda t: 0.006 * (1 - t * t),
            mask,
            silver if i % 5 == 1 else beard,
            12,
            4,
        )
egg(head + p(0, 0.096, -0.123), 0.058, 0.053, 0.044, chin, soot)
for j in range(405):
    x = rf(-0.057, 0.057)
    u = head + p(x, 0.15 - x * x * 6, rf(-0.142, -0.1))
    arc(
        [
            u,
            u + p(0, 0.008, -0.017),
            u + p(rf(-0.008, 0.008), -0.039, rf(-0.053, -0.021)),
        ],
        lambda t: 0.003 * (1 - t * t),
        chin,
        silver if j % 4 == 0 else soot,
        9,
        4,
    )
cap = patina("Sailor red", (0.221, 0.021, 0.006), 0.874, 0, 0.317)
o = head + p(-0.012, -0.019, 0.092)
egg(o, 0.157, 0.159, 0.105, mask, cap, 32)
for i in range(7):
    ring(
        o + Z * (0.006 * i - 0.019),
        0.148 * X + 0.023 * Z,
        0.144 * Y - 0.009 * Z,
        0.017,
        mask,
        cap,
        52,
        8,
    )
for i in range(88):
    a = tau * i / 88
    u = o + p(0.164 * sin(a), 0.161 * cos(a), 0.023 * sin(a) + 0.009 * cos(a))
    arc([u - 0.022 * Z, u + 0.021 * Z], 0.0022, mask, raw, 4, 4)
for i in range(18):
    a = tau * i / 18
    tube(
        lambda t: o
        + p(
            0.155 * sin(a) * cos(1.58 * t) - 0.026 * t,
            0.16 * cos(a) * cos(1.58 * t),
            0.098 * sin(1.58 * t),
        ),
        0.009,
        mask,
        cap,
        16,
        6,
    )


def bridge(t, v):
    z, y, w, d = profile(
        [
            (-0.066, 0.172, 0.001, 0.002),
            (-0.057, 0.178, 0.014, 0.014),
            (-0.043, 0.163, 0.026, 0.039),
            (-0.026, 0.143, 0.021, 0.048),
            (-0.011, 0.133, 0.017, 0.041),
            (0.027, 0.109, 0.019, 0.032),
            (0.05, 0.099, 0.022, 0.018),
        ],
        t,
    )
    return head + p(w * sin(tau * v), y + d * cos(tau * v), z), mask, (t, v)


grid(33, 35, bridge, skin)
for s in sides:
    arc(
        [
            head + p(0.009 * s, 0.185, -0.022),
            head + p(0.022 * s, 0.191, -0.036),
            head + p(0.019 * s, 0.186, -0.051),
        ],
        0.0021,
        mask,
        scar,
        15,
        5,
    )
    for i in range(58):
        u = head + p(0.117 * s, 0.04, rf(-0.044, 0.058))
        arc(
            [
                u,
                u + p(0.023 * s, 0.014, -0.022),
                u + p(0.025 * s, -0.003, -0.071),
                u + p(s * rf(-0.029, 0.021), 0.02, -0.113),
            ],
            lambda t: 0.004 * (1 - t * t),
            mask,
            silver if i % 7 == 0 else beard,
            18,
            4,
        )
green = patina("Tarred jersey", (0.012, 0.031, 0.035), 0.79, 0, 0.314)
wader = patina("Fallow twill", (0.123, 0.079, 0.041), 0.95, 0, 0.498)
reed = patina("Carved willow", (0.253, 0.103, 0.034), 0.724, 0, 0.391)
apron = patina("Soup hide", (0.181, 0.068, 0.017), 0.642, 0, 0.713)
verdigris = patina("Harbour bronze", (0.054, 0.117, 0.083), 0.45, 0.453, 0.541)


def coat(t, v):
    z, r, d, o = profile(
        [
            (0.488, 0.341, 0.251, -0.012),
            (0.886, 0.326, 0.237, 0.016),
            (1.029, 0.283, 0.241, 0.021),
            (1.173, 0.304, 0.261, 0.034),
            (1.376, 0.288, 0.204, 0.033),
            (1.512, 0.266, 0.158, 0.058),
            (1.589, 0.107, 0.112, 0.067),
        ],
        t,
    )
    a = tau * v
    k = 0.011 * sin(17 * a + 2.35 * t) + 0.009 * sin(42 * t + 4 * a)
    w = (
        mix("Root", "Chest", ease((t - 0.31) / 0.35))
        if t > 0.31
        else mix("Root", f"Coat.{1 if sin(a)>0 else -1}", ease(1 - t / 0.31))
    )
    return (
        p(
            (r + k) * sin(a),
            o + (d + k) * cos(a),
            z + 0.022 * sin(a * 19) * ((1 - t) ** 7 + t**6),
        ),
        w,
        (t, v),
    )


grid(46, 84, coat, green)
arc([chest + 0.233 * Z, head - 0.137 * Z, head], 0.107, body, skin, 15, 17)
for i in range(4):
    ring(
        p(0, 0.056, 1.532 + 0.022 * i),
        (0.193 - 0.012 * i) * X,
        0.169 * Y + 0.017 * Z + 0.028 * sin(i * 1.51) * X,
        0.026,
        body,
        green,
        32,
    )


def bib(t, v, ext=0.013):
    u = 0.724 * t
    a = (v - 0.5) * (3.73 - 2.31 * t**4)
    pt, w, uv = coat(u, a / tau)
    return pt + p(sin(a) * ext, cos(a) * ext, -0.037 * (1 - t) ** 3), w, (v, t)


grid(44, 64, bib, apron)
for s in sides:
    a = bib(0.98, 0.5 + 0.39 * s)[0]
    pathpoints = [
        a,
        p(0.177 * s, 0.193, 1.482),
        p(0.196 * s, 0.049, 1.59),
        p(0.207 * s, -0.112, 1.52),
        p(-0.094 * s, -0.205, 1.339),
        p(-0.167 * s, -0.205, 1.253),
        p(-0.18 * s, -0.213, 1.01),
    ]
    for j in range(3):
        arc([u + 0.011 * (j - 1) * X for u in pathpoints], 0.013, body, hide, 42, 7)
    ring(
        pathpoints[1] + 0.017 * F,
        0.031 * X,
        0.041 * Z - 0.01 * F,
        0.006,
        body,
        brass,
        22,
    )
    for i in range(4):
        u = a + 0.022 * Z * i + 0.018 * F
        egg(u, 0.004, 0.004, 0.004, body, brass, 8)
    a, k, b = legs[s]
    thigh, shin, shoe = [group(f"{n}.{s}") for n in ("Thigh", "Shin", "Foot")]
    arc(
        [a, k],
        lambda t: 0.116 + 0.021 * sin(t * pi) - 0.01 * t**4,
        thigh,
        wader,
        21,
        21,
    )
    egg(k, 0.099, 0.092, 0.099, shin, wader)
    arc([k, b], lambda t: 0.097 + 0.017 * sin(27 * t) - 0.026 * t, shin, wader, 31, 16)
    post(k.lerp(b, 0.656), b, 0.071, shin, hide, 20)
    for j in range(3):
        u = k.lerp(b, 0.68 + 0.118 * j)
        ring(u, 0.072 * X, 0.072 * Y + 0.009 * Z, 0.011, shin, strap, 24)
    o = b + p(0, 0.062, -0.04)
    egg(o, 0.093, 0.176, 0.071, shoe, reed, 22)
    egg(o - 0.041 * Z, 0.093, 0.17, 0.037, shoe, strap, 22)
    for j in range(6):
        u = o + p(0, 0.052 + j * 0.017, 0.061)
        arc([u - 0.047 * X, u + 0.016 * Z, u + 0.045 * X], 0.004, shoe, reed, 7, 4)
    a, k, b = arms[s]
    arm, low, hand = [group(f"{n}.{s}") for n in ("Arm", "Forearm", "Hand")]
    arc([a, k], lambda t: 0.099 + 0.019 * sin(17 * t), arm, green, 24, 15)
    egg(a, 0.112, 0.121, 0.105, arm, green)
    egg(k, 0.107, 0.111, 0.107, arm, green)
    arc([k, b], lambda t: 0.049 + 0.019 * sin(t * 4), low, skin, 16, 13)
    e = (b - k).normalized()
    x = e.orthogonal().normalized()
    y = e.cross(x)
    for i in range(5):
        u = k.lerp(b, 0.039 + 0.067 * i)
        ring(
            u,
            x * (0.088 - 0.002 * i),
            y * (0.088 - 0.002 * i),
            0.021,
            low,
            strap if i == 4 else green,
        )
    egg(b - 0.033 * F, 0.059, 0.053, 0.073, hand, skin)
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
for i in range(24):
    a = i * tau / 24
    u = p(
        0.311 * sin(a),
        0.02 + 0.284 * cos(a),
        1.024 - 0.046 * cos(a) + 0.018 * sin(3 * a),
    )
    ring(
        u,
        0.056 * (X * cos(a) + Y * sin(a)),
        0.033 * (Z if i % 2 else X * sin(a) - Y * cos(a)),
        0.013,
        waist,
        verdigris if i % 3 else brass,
        19,
        7,
    )
for i in range(5):
    ring(
        anchor - 0.043 * i * Z,
        0.026 * (F if i % 2 else X),
        0.037 * Z,
        0.011,
        group("Chain"),
        verdigris,
    )
for a, b, l, hgt, col in [
    (0.18, 0.12, 0.21, 0.23, hide),
    (0.5, 0.24, 0.23, 0.201, hide),
    (0.35, 0.037, 0.13, 0.127, scarlet),
    (0.26, 0.79, 0.394, 0.117, wader),
]:
    grid(
        13,
        13,
        lambda t, v: bib(
            b + hgt * t, a + l * v, 0.021 + 0.047 * sin(pi * v) * sin(pi * t * 0.55)
        ),
        col,
    )
    for j in range(13):
        for f in (
            lambda u, v: bib(b + hgt * u, a + l * v, 0.028),
            lambda u, v: bib(b + hgt * v, a + l * u, 0.028),
        ):
            u, w, _ = f(j / 13, 0)
            arc([u, f(j / 13 + 0.008, 0.069)[0]], 0.002, w, enamel, 4, 4)
for i in range(3):
    u = p(0.033 + i * 0.06, 0.317, 0.871 + 0.041 * sin(2 * i))
    a = p((i - 1) * 0.035, 0.008, 0.116)
    post(u - a, u, 0.011, waist, enamel)
    for s in sides:
        egg(u + 0.011 * s * X, 0.014, 0.016, 0.021, waist, enamel, 11)
for i in range(197):
    t = rf(0.747, 0.89)
    a = rf(0, 1)
    u, w, _ = coat(t, a)
    egg(u, 0.004, 0.004, 0.006, w, reed if i % 3 else enamel, 7)
# Pocket sewn over the keepsakes.
u = p(0.093, 0.327, 0.72)
grid(
    9,
    14,
    lambda t, v: (
        u + p(0.18 * (v - 0.5), 0.018 * sin(v * pi) - 0.016 * (1 - t), 0.12 * t),
        waist,
        (t, v),
    ),
    apron,
)
for s in sides:
    for j in range(7):
        a = u + p(0.087 * s, -0.016 + 0.016 * j / 7, j * 0.017)
        arc(
            [a - 0.012 * s * X, a + 0.008 * F, a + 0.011 * s * X - 0.034 * F],
            0.0024,
            waist,
            enamel,
            6,
            4,
        )
ring(p(0.012, -0.195, 1.401), 0.037 * X, 0.046 * Z, 0.007, body, brass)
copper = patina("Blackened copper", (0.326, 0.082, 0.023), 0.363, 0.779, 0.74)
stew = patina("Wreck broth", (0.272, 0.248, 0.032), 0.186, 0.053, 0.318, 0.35)
mist = patina("Yellow salt", (0.283, 0.264, 0.113), 0.55, 0, 0.19, 0.33)


def vessel(o, rows, w, m):
    def form(t, v):
        z, r = profile(rows, t)
        return o + p(r * sin(tau * v), r * cos(tau * v), z), w, (t, v)

    grid(33, 51, form, m)


w = group("Stockpot")
vessel(
    pot,
    [
        (-0.128, 0.001),
        (-0.126, 0.135),
        (-0.097, 0.166),
        (0.109, 0.181),
        (0.136, 0.186),
        (0.138, 0.174),
        (-0.102, 0.154),
        (-0.114, 0.002),
    ],
    w,
    copper,
)
egg(pot + 0.097 * Z, 0.173, 0.173, 0.013, w, stew, 32)
for i in range(28):
    a = rf(0, tau)
    r = rf(0.03, 0.142)
    egg(
        pot + p(r * sin(a), r * cos(a), 0.108),
        0.008,
        0.008,
        0.009,
        w,
        mist if i % 5 else enamel,
        8,
    )
for s in sides:
    a = pot + p(0, s * 0.174, 0.09)
    for j in sides:
        egg(a + j * 0.052 * X, 0.028, 0.012, 0.025, w, brass, 12)
    post(a - 0.062 * X, a + 0.062 * X, 0.011, w, iron)
    ring(
        a - 0.051 * Z + 0.021 * s * F,
        0.057 * X,
        0.051 * Z,
        0.009,
        group(f"Bail.{s}"),
        brass,
    )
    ring(
        pot + 0.132 * s * Z,
        0.183 * X if s == 1 else 0.134 * X,
        0.183 * Y if s == 1 else 0.134 * Y,
        0.008,
        w,
        brass,
    )
w = group("Ladle")
arc(
    [
        bowl - 0.069 * F,
        grip - 0.059 * Z,
        grip + 0.071 * Z,
        grip + p(-0.038, 0, 0.152),
        grip + p(-0.099, 0, 0.131),
        grip + p(-0.105, 0, 0.079),
    ],
    0.016,
    w,
    iron,
    46,
    11,
)
ring(grip + p(-0.105, 0, 0.071), 0.026 * X, 0.034 * Z, 0.004, w, brass)
vessel(
    bowl,
    [
        (-0.059, 0.001),
        (-0.044, 0.054),
        (-0.016, 0.084),
        (0.012, 0.096),
        (0.014, 0.089),
        (-0.031, 0.055),
        (-0.047, 0.001),
    ],
    w,
    brass,
)
egg(bowl, 0.089, 0.089, 0.009, w, stew)
for j in range(5):
    u = bowl + p(j * 0.016 - 0.033, 0.041, 0.008)
    w = group(f"Broth.{j}")
    egg(u, 0.018, 0.024, 0.018, w, stew, 11)
    arc(
        [u, u + 0.017 * Z, u + 0.045 * Z - 0.014 * F],
        lambda t: 0.014 * (1 - t),
        w,
        mist,
    )
for j in range(3):
    tube(
        lambda t: bowl + p(0.024 * sin(9 * t + j), 0.031 * cos(13 * t + j), 0.231 * t),
        lambda t: 0.005 * (1 - t),
        group("Vapour"),
        mist,
        26,
        6,
    )
h.finish("The captain's portion")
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
        0.163 * pour - 0.086 * recoil,
        0.014 * cos(q)
        - 0.219 * fall
        - 0.037 * walk * (1 + cos(2 * q))
        - 0.073 * recoil,
    )
    key("Root", Q(), shift)
    rot = Q(Z, 0.084 * sin(q) + 0.461 * pour - 0.271 * count + 0.171 * recoil) @ Q(
        X, 0.123 * pour - 0.14 * win + 0.339 * fall
    )
    key("Chest", rot)
    key(
        "Head",
        Q(Z, 0.146 * cos(q) + 0.217 * count - 0.361 * pour)
        @ Q(X, 0.077 * sin(q) + 0.171 * count - 0.11 * win),
    )
    key("Jaw", Q(X, 0.036 * sin(q) + 0.11 * count + 0.097 * win))
    key(
        "Chain",
        Q(Y, 0.273 * sin(2 * q) - 0.62 * pour)
        @ Q(X, 0.142 * cos(3 * q) + 0.418 * fall),
    )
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
        key(f"Bail.{s}", Q(X, s * (0.373 + 0.287 * sin(3 * q) + 0.63 * pour)))
    for s, (a, k, b) in arms.items():
        dest = b + p(0.016 * sin(q), -0.087 * s * walk * cos(q), 0.021 * sin(q))
        if s < 0:
            wrist = ladle = Q(Y, -0.227 * count + 0.366 * pour) @ Q(
                X, 0.107 * sin(q) + 0.367 * count - 0.951 * pour - 0.396 * fall
            )
            dest += (
                p(-0.119, -0.223, 0.079) * count
                + p(0.382, 0.257, -0.31) * pour
                + 0.114 * win * Z
                - 0.301 * Z * fall
                + 0.07 * Z * recoil
            )
        else:
            wrist = Q(X, 0.102 * cos(q) + 0.066 * pour - 0.17 * win)
            dest += p(0.009, -0.232, 0.017) * pour + 0.277 * win * Z + 0.041 * count * Z
        origin = chest + rot @ (a - chest)
        top, low, extra = solve(a, k, b, origin, dest, s * X - 0.49 * Z + 0.383 * Y)
        key(f"Arm.{s}", rot.inverted() @ top, rot.inverted() @ extra)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", wrist, dest - b)
    key("Stockpot", Q())
    key("Ladle", Q())
    key("Vapour", Q(Y, 0.28 * sin(q * 4) + 0.572 * pour) @ Q(X, 0.196 * sin(q * 2)))
    for j in range(5):
        cast = beat(
            "Attack",
            0.327 + 0.021 * j,
            0.477 + 0.02 * j,
            0.486 + 0.02 * j,
            0.489 + 0.02 * j,
        )
        u = (
            p((j - 2) * 0.179, 1.329, -0.601 + 0.102 * cos(3 * j)) * cast
            + 0.008 * Z * sin(4 * q + j)
            + Z
            * (
                0.259 * sin(pi * cast)
                - 0.059
                * beat("Attack", 0.489 + 0.02 * j, 0.493 + 0.02 * j, 0.773, 0.932)
            )
        )
        key(f"Broth.{j}", Q(X, 0.266 * sin(q) + cast), ladle.inverted() @ u)


bake(rig, tuple(counts.values()), pose)
