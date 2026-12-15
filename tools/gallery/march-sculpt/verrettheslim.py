"""Verret the Slim • The Pit of the Ninth Hour. Blender 4.3 -- verret_the_slim/model.glb.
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
rng = random.Random(80354)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Verret the Slim", bpy.data.armatures.new("The Pit of the Ninth Hour")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones


def p(x, d, z):
    return x * X + d * F + z * Z


root = p(0, -0.018, 0.964)
chest = p(0, 0.092, 1.183)
head = p(0.021, 0.389, 1.612)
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
    b = p(0.176 * s, -0.038 - 0.104 * s, 0.123)
    legs[s] = a, k, b
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b + 0.166 * F, f"Shin.{s}")
    a = p(0.199 * s, 0.244, 1.464)
    k = p(s * 0.308, 0.282, 1.141 + 0.041 * s)
    b = p(-0.102 + 0.262 * s, 0.441 + 0.129 * s, 1.019 + 0.21 * s)
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.093 * F, "Root")
    joint(
        f"Eye.{s}", head + p(s * 0.047, 0.098, 0), head + p(s * 0.047, 0.147, 0), "Head"
    )
    u = p(0.129 * s, 0.018, 0.956)
    joint(f"Coat.{s}", u, u - 0.417 * Z, "Root")
u = head + p(0.014, 0.141, -0.132)
joint("Beard", u, u - 0.157 * Z, "Jaw")
block = arms[1][2] + p(0.007, 0.026, 0.128)
joint("Keystone", block, block + 0.22 * Z, "Hand.1")
joint("Mouth", block + 0.093 * F, block + 0.161 * F, "Keystone")
grip = arms[-1][2] + p(0, 0.061, 0)
joint("Trowel", grip, grip - 0.311 * Z, "Hand.-1")
u = p(0.133, 0.213, 0.924)
joint("Rule", u, u - 0.237 * Z, "Root")
base = p(0, -0.296, 0.932)
joint("Keep", base, base + 0.62 * Z, "Chest")
summit = base + p(0, 0.232, 0.72)
joint("Belfry", summit, summit + 0.521 * Z, "Keep")
for i in range(4):
    u = base + p(0, 0.154 + 0.04 * i, 0.186 + 0.229 * i)
    joint(f"Watch.{i}", u, u + 0.101 * F, "Keep" if i < 3 else "Belfry")
for i in range(3):
    joint(f"Stone.{i}", summit, summit + 0.108 * F, "Root")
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
            * (1 + (0.056 if name == "Kiln ash" else 0.164) * f[:, :, None])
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
skin = patina("Kiln ash", (0.301, 0.161, 0.113), 0.628, 0, 0.149)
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


pearl = patina("Pearl", (0.693, 0.572, 0.413), 0.211, 0.197, 0.11)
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


def visage(t, v):
    z, r, d, o = profile(
        [
            (-0.157, 0.002, 0.002, 0.123),
            (-0.136, 0.042, 0.038, 0.11),
            (-0.089, 0.064, 0.057, 0.084),
            (-0.058, 0.074, 0.066, 0.059),
            (-0.026, 0.113, 0.088, 0.026),
            (0.011, 0.106, 0.106, 0.003),
            (0.057, 0.107, 0.109, 0),
            (0.109, 0.096, 0.098, -0.011),
            (0.148, 0.007, 0.008, -0.018),
        ],
        t,
    )
    a = v * tau
    x = r * sin(a)
    y = (
        o
        + d * cos(a)
        + max(0, cos(a)) ** 2
        * (
            0.031 * gauss(abs(x) - 0.057, z + 0.039, 0.036, 0.017)
            - 0.017 * gauss(abs(x) - 0.044, z + 0.071, 0.021, 0.02)
            + 0.023 * gauss(x, z + 0.087, 0.063, 0.017)
            + 0.023 * gauss(abs(x) - 0.041, z - 0.006 - 0.43 * abs(x), 0.061, 0.015)
        )
    )
    return head + p(x, y, z), mask, (t, v)


grid(66, 71, visage, skin)


def bridge(t, v):
    z, y, w, d = profile(
        [
            (-0.09, 0.211, 0.001, 0.001),
            (-0.071, 0.197, 0.016, 0.024),
            (-0.058, 0.166, 0.023, 0.052),
            (-0.034, 0.142, 0.018, 0.041),
            (0.012, 0.111, 0.014, 0.031),
            (0.046, 0.093, 0.013, 0.021),
        ],
        t,
    )
    return head + p(w * sin(tau * v), y + d * cos(tau * v), z), mask, (v, t)


grid(36, 31, bridge, skin)
for s in sides:
    u = head + p(s * 0.019, 0.161, -0.059)
    egg(u, 0.015, 0.022, 0.012, mask, skin)
    egg(u + 0.014 * F - 0.007 * Z, 0.009, 0.006, 0.005, mask, blood)
    a = head + p(0.039 * s, 0.11, 0.001)
    w = group(f"Eye.{s}")
    egg(a, 0.021, 0.014, 0.011, w, enamel, 24)
    egg(a + 0.012 * F, 0.008, 0.005, 0.01, w, fire)
    egg(a + 0.016 * F, 0.003, 0.002, 0.009, w, pitch)
    for j in sides:

        def lid(t):
            return a + p(
                0.026 * s * (2 * t - 1),
                0.012 + 0.006 * sin(pi * t) - 0.015 * t,
                0.016 * (t - 0.5) + 0.0075 * j * sin(t * pi),
            )

        tube(lid, 0.005, mask, skin, 23, 7)
        tube(lambda t: lid(t) + 0.005 * F, 0.0017, mask, hide, 19, 5)
    for j in range(32):
        u = a + p(rf(-0.032, -0.023) * s, 0.014, rf(0.003, 0.014))
        arc(
            [
                u,
                u + p(0.045 * s, -0.002, 0.021),
                u + p(0.078 * s, -0.03, 0.033),
                u + p(0.094 * s, -0.066, 0.021),
            ],
            lambda t: 0.002 * sin(pi * t) ** 0.6,
            mask,
            soot,
            18,
            5,
        )
    for j in range(4):
        arc(
            [
                a + p(0, 0.006, -0.015),
                a + p(0.027 * s, 0.002, -0.014 - 0.005 * j),
                a + p(0.061 * s, -0.067, -0.008 * j),
            ],
            0.001,
            mask,
            hide,
            17,
            5,
        )
    u = head + p(0.095 * s, -0.004, -0.029)
    arc(
        [u, u + p(0.043 * s, -0.032, 0.039), u + p(0.112 * s, -0.084, 0.091)],
        lambda t: 0.039 * (1 - t * t),
        mask,
        skin,
        19,
        17,
    )
    arc(
        [u + 0.031 * F, u + p(0.047 * s, 0.003, 0.034), u + p(0.103 * s, -0.06, 0.084)],
        lambda t: 0.019 * (1 - t),
        mask,
        raw,
        19,
        12,
    )
    u = head + p(0.012 * s, 0.164, -0.095)
    post(u, u + p(0.003 * s, 0, -0.022), 0.006, chin, enamel, 9, end=0.002)
tube(
    lambda t: head
    + p(
        (t - 0.5) * 0.084,
        0.166 - 0.044 * (t * 2 - 1) ** 2,
        -0.094 - 0.013 * (t * 2 - 1) ** 2,
    ),
    0.004,
    mask,
    blood,
    23,
    6,
)
for i in range(142):
    u = head + p(rf(-0.031, 0.031), rf(0.119, 0.144), rf(-0.152, -0.129))
    arc(
        [u, u + p(0.009, 0.014, -0.06), head + p(0.012, 0.135, rf(-0.33, -0.251))],
        lambda t: 0.0035 * (1 - t),
        group("Beard"),
        rng.choice([wool, soot, pitch]),
        15,
        5,
    )
for i in range(154):
    a = rf(1.01, tau - 1.01)
    e = F * cos(a) + X * sin(a)
    u = head + 0.089 * Z + 0.113 * e
    arc(
        [
            u,
            u + 0.023 * e - 0.072 * Z,
            u - 0.142 * Z + 0.024 * Y,
            u - 0.21 * Z + 0.077 * Y,
        ],
        lambda t: 0.009 * (1 - t),
        mask,
        rng.choice([soot, wool, pitch]),
        17,
        6,
    )


def cap(t, v):
    a = tau * v

    def sq(x):
        return x / (0.2 + abs(x)) ** 0.62

    r = 0.151 + 0.007 * cos(7 * a + 8 * t) - 0.023 * t
    return (
        head
        + p(
            sq(sin(a)) * r,
            sq(cos(a)) * r,
            0.051 + 0.106 * t + 0.021 * sin(3 * a + 2 * t) + 0.009 * cos(a),
        ),
        mask,
        (t, v),
    )


grid(21, 57, cap, chalk)
egg(head + 0.144 * Z, 0.139, 0.138, 0.038, mask, chalk)
tube(lambda t: cap(0.041, t)[0], 0.005, mask, hide, 57, 7)
for s in sides:

    def horn(t):
        return head + p(
            s * (0.153 - 0.067 * cos(4.72 * t)),
            0.056 + 0.029 * sin(t * 5),
            0.136 + 0.086 * sin(4.72 * t),
        )

    tube(
        horn, lambda t: (0.028 + 0.003 * cos(106 * t)) * (1 - t**2), mask, brass, 86, 12
    )
rag = patina("Ash burlap", (0.07, 0.046, 0.026), 0.852, 0, 0.47)
red = patina("Dried madder", (0.192, 0.022, 0.013), 0.787, 0, 0.36)


def smock(t, v):
    a = tau * v
    z, r, o, d = profile(
        [
            (0.783, 0.214, 0, 0.171),
            (0.986, 0.142, 0.002, 0.129),
            (1.198, 0.144, 0.113, 0.13),
            (1.394, 0.161, 0.192, 0.143),
            (1.491, 0.179, 0.247, 0.116),
            (1.537, 0.096, 0.282, 0.096),
        ],
        t,
    )
    f = 0.013 * sin(17 * a + 8 * t)
    return (
        p((r + f) * sin(a), o + (d + f) * cos(a), z),
        mix("Root", "Chest", ease(t * 1.47)),
        (t, v),
    )


grid(37, 91, smock, rag)
arc([chest + 0.177 * Z, head - 0.083 * Z, head], 0.079, body, skin, 18, 16)
for s in sides:
    w = group(f"Coat.{s}")

    def tail(t, v):
        a = s * (0.12 + v * 3.09 - 0.055 * t)
        r = 0.387 - 0.213 * t + 0.021 * sin(19 * a + 4 * t)
        d = 0.34 - 0.174 * t + 0.026 * sin(17 * a + 5 * t)
        z = (
            0.441
            + 0.619 * t
            + (1 - t) ** 3
            * (0.099 * cos(a * 3) + 0.086 * sin(8 * a) + 0.046 * sin(31 * a))
        )
        return (
            p(r * sin(a), 0.016 + d * cos(a), z),
            mix("Root", f"Coat.{s}", ease(1 - t)),
            (t, v),
        )

    grid(31, 135, tail, red)
    grid(31, 6, lambda t, v: tail(t, 0.007 + 0.027 * v), hide)

    def flap(t, v):
        a = s * (0.023 + 0.5 * t + v * (2.71 - 0.314 * t))
        u, w, _ = smock(0.242 + 0.708 * t, a / tau)
        return u + p(0.031 * sin(a), 0.024 * cos(a), 0.019 * sin(13 * a) * t), w, (t, v)

    grid(37, 71, flap, red)
    grid(39, 5, lambda t, v: flap(t, 0.021 + 0.018 * v), hide)
    arc(
        [
            p(0.138 * s, -0.168, 1.001),
            p(0.129 * s, 0.033, 1.406),
            p(0.148 * s, 0.217, 1.563),
            p(0.154 * s, 0.391, 1.427),
            p(0.121 * s, 0.285, 1.238),
            p(0.137 * s, 0.123, 1.012),
        ],
        0.032,
        body,
        hide,
        37,
        9,
    )
    for i in range(6):
        stud(p(0.14 * s, 0.375 - 0.025 * i, 1.38 - 0.034 * i), F, 0.009, body)
for j in range(3):
    ring(
        p(0, 0.008, 0.941 + 0.026 * j), 0.21 * X, 0.204 * Y, 0.019, waist, strap, 44, 8
    )
w = group("Rule")
post(p(0.094, 0.229, 0.976), p(0.217, 0.229, 0.976), 0.014, w, bright, 6)
post(p(0.13, 0.229, 0.984), p(0.13, 0.229, 0.702), 0.018, w, bright, 6)
for i in range(18):
    u = p(0.122, 0.246, 0.959 - 0.014 * i)
    post(u, u + 0.017 * X, 0.0018, w, iron, 5)
for s in sides:
    a, k, b = legs[s]
    thigh, shin, shoe = [group(f"{n}.{s}") for n in ("Thigh", "Shin", "Foot")]
    arc(
        [a, k], lambda t: 0.072 + 0.012 * sin(t * pi) - 0.01 * t**4, thigh, soot, 21, 21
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
    arc([a, k], lambda t: 0.064 + 0.008 * sin(17 * t), arm, red, 24, 15)
    egg(a, 0.071, 0.073, 0.072, arm, red)
    egg(k, 0.052, 0.051, 0.053, arm, red)
    arc([k, b], lambda t: 0.038 + 0.012 * sin(t * 4), low, skin, 16, 13)
    e = (b - k).normalized()
    x = e.orthogonal().normalized()
    y = e.cross(x)
    for i in range(1):
        u = k.lerp(b, 0.039 + 0.067 * i)
        ring(
            u,
            x * (0.045 - 0.002 * i),
            y * (0.045 - 0.002 * i),
            0.021,
            low,
            strap if i == 4 else rag,
        )
    egg(b, 0.048, 0.059, 0.049, hand, skin)
    if s < 0:
        for i in range(4):
            a = b + p(0.024 - 0.018 * i, 0.024, 0.027)
            arc(
                [
                    a,
                    a + p(0, 0.045, 0.012),
                    a + p(0, 0.094, 0.005),
                    a + p(0, 0.098, -0.039),
                    a + p(0, 0.055, -0.048),
                ],
                0.015,
                hand,
                skin,
                17,
                8,
            )
        arc(
            [b + 0.036 * X, b + p(0.041, 0.043, -0.034), b + p(0.018, 0.091, -0.043)],
            0.018,
            hand,
            skin,
        )
    else:
        for i in range(4):
            a = b + p(0.019 - 0.019 * i, 0.018, -0.018)
            arc(
                [
                    a,
                    a + p(0.006, 0.093, -0.016),
                    a + p(0.031, 0.122, 0.027),
                    a + p(0.041, 0.117, 0.068 - 0.015 * i),
                ],
                0.014,
                hand,
                skin,
                13,
                8,
            )
        arc(
            [b + 0.033 * X, b + p(0.063, 0.061, 0.029), b + p(0.078, 0.062, 0.096)],
            0.017,
            hand,
            skin,
        )
slate = patina("Faulted slate", (0.036, 0.032, 0.031), 0.872, 0, 0.49)
granite = patina("Lime mortar", (0.16, 0.137, 0.11), 0.869, 0, 0.49)
cinder = patina("Slag", (0.049, 0.042, 0.038), 0.671, 0.34, 0.316)


def ashlar(o, x, d, z, w, m):
    def grit(t, v):
        a = tau * v
        u, r = profile(
            [(-1, 0.002), (-1, 0.87), (-0.84, 1), (0.87, 1), (1, 0.91), (1, 0.001)], t
        )

        def sq(a):
            return (a / (0.041 + abs(a))) * 1.031

        r += 0.019 * sin(14 * a + 32 * t) + 0.027 * sin(5 * a - 12 * t)
        return o + p(x * r * sq(sin(a)), d * r * sq(cos(a)), z * u), w, (v, t)

    grid(10, 24, grit, m)


w = group("Trowel")
post(grip + 0.114 * Z, grip - 0.112 * Z, 0.022, w, hide)
post(grip - 0.084 * Z, grip - 0.155 * Z, 0.012, w, brass)
for s in sides:

    def blade(t, v):
        return (
            grip
            + p(
                s * 0.006 * sin(pi * v),
                0.035 + 0.097 * (v * 2 - 1) * (1 - t * t),
                -0.133 - 0.212 * t,
            ),
            w,
            (t, v),
        )

    grid(19, 8, blade, steel)
w = group("Keystone")
ashlar(block, 0.193, 0.102, 0.131, w, granite)
for s in sides:
    u = block + p(0.041 * s, 0.103, 0.043)
    egg(u, 0.033, 0.014, 0.021, w, slate)
    egg(u, 0.022, 0.017, 0.012, w, fire)
    for i in range(13):
        a = block + p(0.036 * s, 0.129, 0.123)
        arc(
            [
                a,
                a + p(s * 0.084, 0.031, -0.034 * i / 9),
                a + p(s * 0.081, 0.022, -0.085),
                a + p(s * 0.149, 0.017, -0.131 - 0.007 * i),
                a + p(s * 0.122, 0, -0.21),
            ],
            lambda t: 0.011 * (1 - t),
            w,
            granite,
            21,
            7,
        )
egg(block + 0.115 * F, 0.019, 0.036, 0.039, w, granite)
w = group("Mouth")
u = block + p(0, 0.131, -0.062)
ring(u, 0.041 * X, 0.056 * Z, 0.011, w, granite)
egg(u, 0.041, 0.013, 0.061, w, pitch)
for j in range(7):
    egg(u + p(0.009 * (j - 3), 0.014, 0.043), 0.004, 0.006, 0.01, w, granite)


def axis(t):
    return base + p(0.048 * sin(3 * t), 0.304 * t - 0.061 * sin(5 * t), t)


for i in range(14):
    w = group("Keep" if i < 8 else "Belfry")
    u = axis(0.09 * i)
    r = 0.233 - 0.004 * i
    for j in range(9):
        a = tau * (j + 0.5 * (i % 2)) / 9
        v = cos(a) * F + sin(a) * X
        m = rng.choice([iron, slate, slate, cinder])
        if i == 13 and j % 2:
            continue
        if i in [2, 4, 6, 9] and j in (2, 5, 7):
            continue
        ashlar(u + v * r, 0.081, 0.081, 0.049, w, m)
    if i in [2, 4, 6, 9]:
        n = group(f"Watch.{[2,4,6,9].index(i)}")
        for j in [2, 5, 7]:
            a = tau * (j + 0.5 * (i % 2)) / 9
            v = cos(a) * F + sin(a) * X
            k = u + v * (r + 0.044)
            bead(k, 0.061, n, iron)
            bead(k + 0.021 * v, 0.043, n, fire)
            egg(k + 0.063 * v, 0.009, 0.009, 0.038, n, pitch)
    if i in [1, 5, 10]:
        for j in range(46):
            a = tau * j / 46
            e = cos(a) * F + sin(a) * X
            ring(
                u + (r + 0.098) * e + 0.065 * sin(2 * a) * Z,
                0.031 * (cos(a) * X - sin(a) * F),
                0.016 * (Z if j % 2 else e),
                0.008,
                w,
                steel,
                12,
                6,
            )
    if i == 11:
        for j in range(6):
            a = tau * j / 6
            v = cos(a) * F + sin(a) * X
            e = cos(a) * X - sin(a) * F
            k = u + v * 0.265
            egg(k, 0.043, 0.043, 0.094, w, fire)
            tube(
                lambda t: k + 0.111 * cos(t * pi) * e + 0.167 * sin(t * pi) * Z,
                0.025,
                w,
                granite,
                19,
                8,
            )
            for s in sides:
                post(
                    k + s * 0.111 * e,
                    k + s * 0.111 * e - 0.172 * Z,
                    0.018,
                    w,
                    granite,
                    8,
                )
w = group("Keep")
for s in sides:
    u = base + s * 0.237 * X + 0.271 * F
    post(u - 0.048 * Z, u + p(0, 0.264, 0.684), 0.041, w, hide, 6)
    post(u, u - 0.557 * F, 0.045, w, hide, 6)
    for i in range(4):
        stud(u + 0.151 * i * Z + 0.056 * i * F, s * X, 0.016, w)
for i in range(3):
    w = group(f"Stone.{i}")
    ashlar(summit, 0.106, 0.096, 0.072, w, slate)
    ring(summit, 0.098 * X, 0.092 * Y, 0.014, w, fire)
h.finish("The widow's load")
counts = dict(Idle=114, Move=46, Attack=100, Hit=30, Victory=116, Yield=84)


def pose(name, t, q, key, beat):
    count = beat("Attack", 0.023, 0.218, 0.274, 0.393)
    pour = beat("Attack", 0.312, 0.456, 0.524, 0.876)
    recoil = beat("Hit", 0, 0.214, 0.315, 0.836)
    win = beat("Victory", 0.067, 0.326, 0.693, 0.957)
    fall = beat("Yield", 0.06, 0.961)
    walk = float(name == "Move")
    shift = p(
        0.029 * walk * sin(q),
        0.144 * pour - 0.086 * recoil,
        0.014 * cos(q)
        - 0.075 * fall
        - 0.037 * walk * (1 + cos(2 * q))
        - 0.073 * recoil,
    )
    key("Root", Q(), shift)
    rot = Q(Z, 0.084 * sin(q) + 0.213 * pour - 0.293 * count + 0.171 * recoil) @ Q(
        X, 0.295 * pour - 0.14 * win + 0.154 * fall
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
            Q(X, -0.097 - 0.226 * walk * max(0, -cos(phase)) - 0.022 * fall),
        )
        key(f"Eye.{s}", Q(Z, 0.137 * cos(2 * q) + 0.192 * count))
    key("Rule", Q(X, -0.145 + 0.119 * cos(q) - 0.38 * pour) @ Q(Y, 0.212 * sin(q)))
    key("Beard", Q(X, 0.162 * cos(q) - 0.32 * pour) @ Q(Y, 0.206 * sin(q)))
    key(
        "Keep",
        Q(
            X,
            0.038 * sin(q)
            - 0.227 * count
            + 0.069 * pour
            + 0.073 * win
            - 0.151 * recoil,
        ),
    )
    key(
        "Belfry",
        Q(Y, 0.074 * cos(q) - 0.172 * count + 0.077 * pour)
        @ Q(X, 0.067 * sin(2 * q) - 0.231 * count + 0.042 * pour),
    )
    for i in range(4):
        key(f"Watch.{i}", Q(Z, 0.116 * sin(q + i) + 0.136 * count))
    for s, (a, k, b) in arms.items():
        if s < 0:
            delta = p(
                0.032 * sin(q) - 0.106 * count + 0.112 * pour,
                0.104 * count + 0.382 * pour,
                0.046 * cos(q)
                + 0.196 * count
                + 0.36 * pour
                + 0.461 * win
                - 0.189 * fall,
            )
            hand = Q(Y, 0.089 * sin(q) - 0.219 * count) @ Q(
                X, -0.267 + 0.084 * sin(q) - 1.427 * pour - 0.512 * win
            )
        else:
            delta = p(
                0.019 * sin(q) + 0.112 * count + 0.137 * pour,
                0.031 * cos(q) + 0.179 * pour,
                -0.085 + 0.018 * sin(q) - 0.082 * count + 0.156 * win - 0.194 * fall,
            )
            hand = Q(Z, -0.222 + 0.096 * cos(q) + 0.126 * count) @ Q(
                X, -0.046 - 0.148 * win + 0.211 * fall
            )
        dest = b + delta
        origin = chest + rot @ (a - chest)
        top, low, extra = solve(a, k, b, origin, dest, s * X - 0.62 * Z + 0.066 * Y)
        key(f"Arm.{s}", rot.inverted() @ top, rot.inverted() @ extra)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", hand, delta)
    key("Mouth", Q(X, 0.033 * cos(q) + 0.346 * pour + 0.247 * win))
    for i in range(3):
        peak = 0.461 + 0.088 * i
        r = beat("Attack", peak - 0.217, peak, peak + 0.008, peak + 0.251)
        life = beat("Attack", peak - 0.218, peak - 0.167, peak + 0.012, peak + 0.068)
        key(
            f"Stone.{i}",
            Q(X, r * 5) @ Q(Z, sin(q + i)),
            p(
                0.105 * (i - 1) + r * 0.134 * (1 - i),
                0.021 + 2.311 * r,
                0.412 - 1.397 * r + 0.391 * sin(pi * r),
            ),
        )
        f = rig.pose.bones[f"Stone.{i}"]
        f.scale = (0.001 + life,) * 3
        f.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
