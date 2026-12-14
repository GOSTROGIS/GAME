"""Zella Krait • Black Signal. Blender 4.3 -- zella_krait/model.glb.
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
rng = random.Random(69091)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Zella Krait", bpy.data.armatures.new("Black Signal")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones


def p(x, d, z):
    return x * X + d * F + z * Z


root = p(0, 0, 1.154)
chest = p(0, 0.007, 1.298)
head = p(0.012, 0.048, 1.914)
jaw = head + p(0, 0.033, -0.051)
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.141 * Z, "Chest")
joint("Jaw", jaw, jaw + 0.064 * F - 0.067 * Z, "Head")
legs = {}
arms = {}
for s in sides:
    a = p(0.091 * s, 0.002, 1.113)
    k = p(0.181 * s, 0.044 - 0.019 * s, 0.692)
    b = p(0.299 * s, -0.047 - 0.04 * s, 0.186)
    legs[s] = a, k, b
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b + 0.063 * F - 0.186 * Z, f"Shin.{s}")
    a = p(0.188 * s, 0.025, 1.651)
    k = p(0.493 * s, 0.121, 1.618 + 0.163 * s)
    b = p(0.727 * s, 0.227, 1.705 + 0.291 * s)
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.123 * s * X, f"Forearm.{s}")
    joint(f"Moon.{s}", b + 0.172 * s * X, b + 0.217 * s * X, f"Hand.{s}")
    joint(f"Wire.{s}", b, b - 0.214 * Z, f"Hand.{s}")
    u = head + p(s * 0.05, 0.106, 0)
    joint(f"Eye.{s}", u, u + 0.091 * F, "Head")
    u = head + p(s * 0.114, 0, -0.048)
    joint(f"Pendant.{s}", u, u - 0.159 * Z, "Head")
    for i in range(3):
        u = chest + p(0.091 * s, -0.139, 0.022 + i * 0.028)
        joint(f"Harp.{s}.{i}", u, u + 0.379 * s * X, "Chest")
    u = b + 0.179 * s * X
    joint(f"Return.{s}", u, u + 0.194 * F, f"Moon.{s}")
joint("Skirt", root, root - 0.25 * Z, "Root")
for i in range(16):
    a = tau * i / 16
    u = root + p(0.649 * sin(a), 0.649 * cos(a), -0.21)
    joint(f"Shard.{i}", u, u - 0.178 * Z, "Skirt")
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
            * (1 + (0.056 if name == "Crazed porcelain" else 0.164) * f[:, :, None])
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
skin = patina("Crazed porcelain", (0.537, 0.386, 0.328), 0.317, 0, 0.089)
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
            (-0.153, 0.001, 0.001, 0.087),
            (-0.125, 0.048, 0.052, 0.066),
            (-0.087, 0.079, 0.083, 0.041),
            (-0.055, 0.102, 0.094, 0.025),
            (-0.026, 0.107, 0.116, 0.014),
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
            (-0.031, 0.139, 0.019, 0.029),
            (-0.013, 0.129, 0.013, 0.029),
            (0.028, 0.111, 0.014, 0.025),
            (0.05, 0.097, 0.018, 0.017),
        ],
        t,
    )
    return head + p(w * sin(tau * v), y + d * cos(tau * v), z), mask, (t, v)


grid(36, 35, bridge, skin)
egg(head + p(0, 0.108, -0.119), 0.036, 0.038, 0.028, chin, skin)
void = patina("Vitreous salt", (0.021, 0.009, 0.024), 0.223, 0.525, 0.12)
onyx = patina("Clotted lacquer", (0.061, 0.018, 0.031), 0.316, 0.698, 0.342)
petrol = patina("Mirror hoof", (0.123, 0.083, 0.152), 0.198, 0.874, 0.295)
wire = patina("Rhodium", (0.287, 0.199, 0.128), 0.294, 0.864, 0.227)
rose = patina("Motor pulse", (0.746, 0.001, 0.167), 0.174, 0.128, 0, 2.256)
eye = patina("Stolen breath", (0.071, 0.711, 0.913), 0.181, 0.116, 0, 2.753)
ink = patina("Pitch iris", (0.005, 0.001, 0.006), 0.233)
berry = patina("Throat lacquer", (0.173, 0.003, 0.025), 0.281, 0.327)


def smile(t):
    x = t * 2 - 1
    return head + p(
        0.068 * x, 0.153 - 0.051 * x * x, -0.092 + 0.038 * x * x + 0.006 * x
    )


grid(
    45,
    17,
    lambda t, v: (
        smile(t)
        + (0.003 * cos(tau * v) + 0.002) * F
        + (0.003 + 0.017 * sin(pi * t)) * sin(tau * v) * Z,
        mask,
        (t, v),
    ),
    ink,
)
for s in sides:
    n = group(f"Eye.{s}")
    u = head + p(s * 0.048, 0.109, 0.001)
    egg(u, 0.037, 0.014, 0.017, mask, ink, 23)
    arc(
        [
            u + p(-0.024 * s, 0.013, -0.006),
            u + p(0, 0.016, 0.002),
            u + p(0.023 * s, 0.013, 0.006),
        ],
        0.004,
        n,
        eye,
        18,
        6,
    )
    for j in sides:
        u0 = u + p(0.025 * s, 0, 0.005)
        arc(
            [
                u0,
                u0 + p(0.016 * s, -0.009, 0.003),
                u0 + p(0.036 * s, -0.032, 0.016 * j),
            ],
            lambda t: 0.003 * (1 - t),
            mask,
            ink,
        )
    arc(
        [
            u + p(-0.032 * s, 0.012, 0.019),
            u + p(0.003 * s, 0.006, 0.039),
            u + p(0.046 * s, -0.055, 0.026),
        ],
        lambda t: 0.009 * (1 - t * t),
        mask,
        ink,
        24,
        6,
    )
    egg(head + p(0.015 * s, 0.153, -0.051), 0.008, 0.007, 0.005, mask, pitch)
    w = mask if s > 0 else chin
    tube(
        lambda t: smile(t) + s * 0.019 * sin(pi * t) * Z,
        lambda t: 0.001 + 0.005 * sin(t * pi),
        w,
        berry,
        32,
        8,
    )
    for i in range(11):
        t = 0.5 + 0.073 * (i - 5)
        u = smile(t) + 0.007 * F + s * 0.017 * sin(pi * t) * Z
        post(
            u, u - 0.013 * s * Z, 0.0049, w, bright if i % 3 == 0 else enamel, 6, 0.002
        )
    ear = head + p(0.112 * s, 0, -0.032)
    egg(ear, 0.024, 0.031, 0.047, mask, onyx)
    ring(ear + 0.016 * F, 0.021 * X, 0.029 * Z, 0.004, mask, wire)
    w = group(f"Pendant.{s}")
    for i in range(8):
        ring(
            ear + p(0, 0.018, -0.029 - 0.016 * i), 0.007 * X, 0.011 * Z, 0.0018, w, wire
        )
    post(ear - 0.154 * Z, ear - 0.202 * Z, 0.011, w, petrol, 4, 0.001)
for i in range(32):
    s = rng.choice(sides)
    v = rf(0.016, 0.247) * s
    t = rf(0.236, 0.799)
    points = [visage(t + 0.021 * k, v + rf(-0.012, 0.012))[0] for k in range(5)]
    arc(points, 0.0007, mask, ink, 10, 4)
seam = [
    head + p(x, y, z)
    for x, y, z in [
        (-0.024, 0.133, 0.124),
        (0.004, 0.132, 0.074),
        (-0.011, 0.139, 0.047),
        (0.009, 0.171, 0.016),
        (-0.006, 0.173, -0.026),
        (0.001, 0.189, -0.046),
        (0.005, 0.157, -0.071),
    ]
]
arc(seam, 0.0038, mask, rose, 47, 6)
arc(
    [
        head + p(0.006, 0.161, -0.108),
        head + p(-0.009, 0.144, -0.124),
        head + p(0.003, 0.128, -0.144),
    ],
    0.003,
    chin,
    rose,
)
for j in range(2):
    u = head + p(0, -0.016, 0.096 + 0.117 * j)
    ring(u, 0.155 * X, 0.144 * Y, 0.009, mask, wire, 52, 7)
    for i in range(15):
        a = tau * i / 15
        d = p(sin(a), cos(a), 0)
        v = u + 0.151 * d
        post(v, v + 0.043 * Z + 0.015 * d, 0.011, mask, onyx, 6, 0.001)
        bead(v, 0.008, mask, petrol)
for s in sides:

    def crown(t):
        return head + p(
            s * (0.125 + 0.031 * sin(t * 5.2) - 0.031 * t * t),
            -0.044 - 0.031 * sin(t * 4),
            0.048 + 0.469 * t,
        )

    tube(crown, lambda t: 0.038 * (1 - t * t) + 0.003, mask, void, 43, 12)
    for i in range(9):
        v = crown(0.1 * i)
        post(v, v + s * 0.061 * X + 0.033 * Z, 0.012, mask, onyx, 6, 0.001)
        ring(v, (0.038 - 0.003 * i) * X, (0.038 - 0.003 * i) * Y, 0.005, mask, wire)
egg(head + p(0, -0.075, 0.037), 0.124, 0.102, 0.152, mask, void, 29)
for i in range(15):
    a = tau * i / 15
    d = p(sin(a), cos(a), 0)
    u = head + p(0, -0.013, 0.103) + 0.148 * d
    arc([u, u - 0.032 * d + 0.044 * Z, head + p(0, -0.061, 0.193)], 0.004, mask, wire)


def torso(t, v):
    a = v * tau
    z, r, d, o = profile(
        [
            (1.057, 0.054, 0.062, 0.001),
            (1.127, 0.186, 0.142, 0.008),
            (1.206, 0.131, 0.116, 0.006),
            (1.326, 0.098, 0.097, 0.003),
            (1.513, 0.181, 0.146, 0.029),
            (1.612, 0.192, 0.139, 0.034),
            (1.682, 0.087, 0.082, 0.026),
        ],
        t,
    )
    w = mix("Root", "Chest", ease(t * 2 - 0.473))
    return p(r * sin(a), o + d * cos(a), z), w, (v, t)


grid(54, 71, torso, void)
for i in range(12):

    def segment(t, v):
        f = 0.195 + 0.06 * i + 0.066 * t + 0.086 * cos(tau * v) * sin(i * pi / 14)
        a = tau * v
        u, w, _ = torso(f, v)
        return u + p(sin(a), cos(a), 0) * (0.021 * (1 - t) ** 2 + 0.01), w, (t, v)

    grid(7, 61, segment, onyx if i % 3 == 0 else void)
    grid(2, 61, lambda t, v: segment(t * 0.043, v), wire)
    u, w, _ = segment(0, 0)
    stud(u, F, 0.007, w, petrol)
arc([p(0, 0.018, 1.634), head], 0.056, body, rose, 25, 12)
for i in range(7):
    u = p(0, 0.029, 0.028 * i + 1.661)
    ring(u, 0.061 * X, 0.062 * Y, 0.011, body, void, 31, 7)
for s in sides:
    a, k, b = legs[s]
    for v, u, name in [(a, k, "Thigh"), (k, b, "Shin")]:
        w = group(f"{name}.{s}")
        post(v, u, 0.048, w, void, 19, 0.034)
        d = (u - v).normalized()
        x = d.orthogonal().normalized()
        y = d.cross(x)
        for j in range(3):
            t = 0.09 + j * 0.218
            post(
                v.lerp(u, t),
                v.lerp(u, t + 0.231),
                0.078 - 0.01 * j,
                w,
                onyx if j == 0 else void,
                9,
                0.06 - 0.01 * j,
            )
            ring(
                v.lerp(u, t),
                x * (0.079 - 0.01 * j),
                y * (0.079 - 0.01 * j),
                0.005,
                w,
                petrol,
            )
        if name == "Shin":
            for j in sides:
                arc(
                    [
                        v.lerp(u, 0.76),
                        v.lerp(u, 0.35) + p(j * 0.042, 0.052, 0),
                        v + p(0.092 * j, 0.106, 0.04),
                    ],
                    lambda t: 0.019 * (1 - t),
                    w,
                    petrol,
                    19,
                    5,
                )
    w = group(f"Shin.{s}")
    bead(k, 0.064, w, rose)
    ring(k, 0.067 * Y, 0.067 * Z, 0.009, w, wire)
    egg(k + 0.057 * s * X, 0.017, 0.042, 0.042, w, void)
    w = group(f"Foot.{s}")
    tip = b + p(s * 0.047, 0.061, -0.1857)
    post(b, tip + 0.022 * Z, 0.051, w, void, 13, 0.024)
    egg(b, 0.056, 0.071, 0.054, w, onyx)
    post(tip + 0.036 * Z, tip, 0.033, w, void, 12, 0.026)
    for j in range(3):
        ring(
            b.lerp(tip, 0.216 + j * 0.191),
            0.045 * X,
            0.042 * Y + (-1) ** j * 0.031 * Z,
            0.007,
            w,
            petrol,
        )
    a, k, b = arms[s]
    for v, u, name in [(a, k, "Arm"), (k, b, "Forearm")]:
        w = group(f"{name}.{s}")
        post(v, u, 0.039, w, void, 15, 0.032)
        d = (u - v).normalized()
        x = d.orthogonal().normalized()
        y = d.cross(x)
        for j in range(3):
            t = 0.093 + j * 0.241
            r = (0.079 if name == "Arm" else 0.057) - j * 0.008
            post(
                v.lerp(u, t),
                v.lerp(u, t + 0.237),
                r,
                w,
                onyx if j == 1 else void,
                11,
                r - 0.016,
            )
            ring(v.lerp(u, t), r * x, r * y, 0.005, w, wire, 26, 5)
    w = group(f"Arm.{s}")
    bead(a, 0.081, w, petrol)
    for i in range(6):
        v = a + p(0.018 * i * s, 0.071 * cos(pi * i / 6), 0.071 * sin(pi * i / 6))
        post(v, v + p(0.117 * s, 0, 0.042), 0.019, w, void, 6, 0.002)
    w = group(f"Forearm.{s}")
    bead(k, 0.054, w, rose)
    ring(k, 0.059 * X, 0.059 * Y, 0.008, w, wire)
    w = group(f"Hand.{s}")
    egg(b + s * 0.051 * X, 0.079, 0.039, 0.032, w, void)
    for j in range(5):
        u = b + p(0.086 * s, (j - 2) * 0.014, 0.011 * j - 0.024)
        arc(
            [
                u,
                u + p(0.048 * s, 0.011, 0.018),
                u + p(0.097 * s, 0.023, -0.012),
                u + p((0.101 - 0.002 * j) * s, 0.051, -0.043),
            ],
            lambda t: 0.01 * (1 - t**4),
            w,
            onyx,
            16,
            7,
        )
        ring(u + 0.019 * s * X, 0.011 * Y, 0.011 * Z, 0.003, w, petrol)
    ring(b, 0.038 * Y, 0.038 * Z, 0.008, w, wire)
w = group("Skirt")


def skirt(t, v):
    a = tau * v
    r = 0.113 + 0.536 * t
    z = 0.024 - 0.235 * t**0.782 + 0.022 * cos(48 * a) * t + 0.033 * sin(11 * a) * t**6
    return root + p(r * sin(a), r * cos(a), z), w, (v, t)


grid(21, 294, skirt, void)
for i in range(48):

    def fold(t, v):
        u, w, uv = skirt(t, (i + 0.75 * v) / 48)
        return u + 0.012 * Z, w, uv

    grid(11, 8, fold, petrol if i % 4 == 0 else onyx)
    tube(lambda t: fold(t, 0)[0], 0.0026, w, wire, 21, 4)
    stud(fold(0.885, 0.5)[0], Z, 0.006, w, bright)
ring(root + 0.016 * Z, 0.171 * X, 0.171 * Y, 0.016, w, wire, 54, 6)
for i in range(16):
    a = tau * i / 16
    d = p(sin(a), cos(a), 0)
    x = p(cos(a), -sin(a), 0)
    v = rig.data.bones[f"Shard.{i}"].head_local
    post(v + 0.042 * Z, v - 0.058 * Z, 0.004, w, wire)
    n = group(f"Shard.{i}")
    for j in range(6):
        ring(
            v - Z * (0.021 + 0.017 * j),
            0.009 * (x if j % 2 else d),
            0.012 * Z,
            0.0018,
            n,
            wire,
            10,
            4,
        )
    u = v - 0.154 * Z
    for j in sides:
        end = u + p(0, 0, 0.071 * j)
        post(u, end, 0.044, n, bright if i % 3 else petrol, 4, 0.002)
    bead(u + 0.04 * d, 0.009, n, rose)
for s in sides:
    for i in range(3):
        w = group(f"Harp.{s}.{i}")
        start = rig.data.bones[f"Harp.{s}.{i}"].head_local
        end = root + p(0.495 * s, -0.233, -0.189)

        def harp(t):
            return path(
                [
                    start,
                    start + p(0.313 * s, -0.063, 0.361 + i * 0.125),
                    p((0.521 + 0.053 * i) * s, -0.164, 1.744 + i * 0.144),
                    p((0.688 + 0.091 * i) * s, -0.206, 1.352),
                    end,
                ],
                t,
            )

        tube(harp, 0.006, w, void, 61, 7)
        for t in [0.243, 0.48, 0.688]:
            u = harp(t)
            bead(u, 0.022, w, wire)
            for j in range(5):
                a = tau * j / 5
                post(
                    u,
                    u + p(0.047 * sin(a), 0, 0.047 * cos(a)),
                    0.008,
                    w,
                    onyx,
                    5,
                    0.001,
                )
    b = arms[s][2]
    w = group(f"Wire.{s}")
    arc(
        [
            b,
            b + p(0.019, 0, -0.127),
            b + p(0, 0.019, -0.231),
            b + p(-0.051, 0.023, -0.119),
            b,
        ],
        0.0021,
        w,
        eye,
        43,
        5,
    )

    def sickle(t, v):
        a = (t - 0.5) * pi * 1.17
        r = 0.16 + 0.041 * cos(v * tau) * sin(t * pi)
        return p(
            s * (r * cos(a) - 0.086), 0.012 * sin(t * pi) * sin(tau * v), 0.179 * sin(a)
        )

    for n in ["Moon", "Return"]:
        w = group(f"{n}.{s}")
        u = rig.data.bones[f"{n}.{s}"].head_local
        grid(39, 16, lambda t, v: (u + sickle(t, v), w, (v, t)), rose)
        tube(lambda t: u + sickle(t, 0.46), 0.0026, w, berry, 37, 5)
        for i in range(7):
            v = u + sickle(0.274 + 0.077 * i, 0.77)
            bead(v, 0.006, w, wire)
    post(b + 0.113 * s * X, b + 0.243 * s * X, 0.008, group(f"Moon.{s}"), onyx)
h.finish("The borrowed step")
counts = dict(Idle=114, Move=46, Attack=100, Hit=30, Victory=116, Yield=84)


def pose(name, t, q, key, beat):
    walk = float(name == "Move")
    breath = sin(q)
    wind = beat("Attack", 0.03, 0.18, 0.216, 0.34)
    throw = beat("Attack", 0.26, 0.481, 0.577, 0.85)
    turn = beat("Attack", 0.176, 0.467) + beat("Victory", 0.187, 0.798)
    raisefoot = beat("Attack", 0.127, 0.212, 0.453, 0.541) + beat(
        "Victory", 0.097, 0.243, 0.736, 0.842
    )
    win = beat("Victory", 0.064, 0.317, 0.781, 0.98)
    recoil = beat("Hit", 0, 0.178, 0.23, 0.789)
    fall = beat("Yield", 0.032, 0.933)
    r = Q(Z, tau * turn)
    pivot = legs[1][2] - root + p(0.047, 0.061, -0.1857)
    shift = (
        pivot
        - r @ pivot
        + p(
            0.024 * walk * sin(q),
            0.118 * throw - 0.114 * recoil,
            -0.021 * (1 - cos(q))
            - 0.057 * walk
            - 0.121 * recoil
            - 0.321 * fall
            - 0.056 * wind,
        )
    )
    key("Root", r, shift)
    bodyrot = (
        Q(Z, 0.189 * breath + 0.54 * wind - 0.141 * throw + 0.388 * win)
        @ Q(Y, -0.122 * cos(q) + 0.365 * fall)
        @ Q(X, -0.133 * win + 0.315 * recoil + 0.31 * fall)
    )
    key("Chest", bodyrot)
    key(
        "Head",
        Q(Z, -0.133 * breath - 0.281 * wind + 0.113 * throw)
        @ Q(X, -0.151 * cos(q) - 0.274 * win + 0.229 * throw + 0.531 * fall),
    )
    key("Jaw", Q(X, -0.091 - 0.06 * cos(q) - 0.232 * throw - 0.253 * recoil))
    key(
        "Skirt",
        Q(Z, -0.144 * breath - 0.341 * raisefoot) @ Q(Y, 0.03 * cos(q) + 0.077 * fall),
    )
    for j in range(16):
        key(
            f"Shard.{j}",
            Q(Z, tau * j / 16)
            @ Q(X, -0.121 + 0.097 * cos(q + j) - 0.941 * raisefoot)
            @ Q(Y, 0.231 * sin(2 * q + j) + 0.436 * throw)
            @ Q(Z, -tau * j / 16),
        )
    for s, (a, k, b) in legs.items():
        phase = q + pi * (s < 0)
        target = (
            b
            + Y * 0.186 * walk * cos(phase)
            + 0.12 * Z * walk * max(0, sin(phase)) ** 2
        )
        if s < 0:
            target += raisefoot * p(0.329, -0.128, 0.291)
        offset = r.inverted() @ (shift - pivot + r @ pivot)
        top, low, extra = solve(a, k, b, a + offset, target, F + 0.416 * s * X)
        key(f"Thigh.{s}", top, extra)
        key(f"Shin.{s}", top.inverted() @ low)
        key(f"Foot.{s}", low.inverted())
        key(f"Eye.{s}", Q(Z, 0.171 * sin(2 * q + s) + 0.301 * throw))
        key(
            f"Pendant.{s}",
            Q(X, 0.224 * cos(q + s) + 0.453 * raisefoot) @ Q(Y, 0.122 * breath),
        )
        for i in range(3):
            key(
                f"Harp.{s}.{i}",
                Q(Y, s * (0.03 * cos(q + i) - 0.083 * throw + 0.058 * recoil))
                @ Q(X, 0.031 * sin(2 * q + i)),
            )
    for s, (a, k, b) in arms.items():
        arm = Q(
            Z, -s * (0.118 * breath + 0.911 * throw - 0.515 * wind + 0.254 * fall)
        ) @ Q(Y, 0.223 * cos(q) - s * 0.403 * win + s * 0.693 * fall)
        elbow = Q(Z, -s * (0.148 * cos(q) - 0.187 * throw + 0.497 * recoil)) @ Q(
            Y, s * 0.232 * breath
        )
        hand = Q(Y, 0.225 * cos(q + s) - 0.569 * throw)
        key(f"Arm.{s}", arm)
        key(f"Forearm.{s}", elbow)
        key(f"Hand.{s}", hand)
        key(
            f"Wire.{s}",
            (bodyrot @ arm @ elbow @ hand).inverted()
            @ Q(X, 0.242 * sin(q + s) + 0.419 * wind),
        )
        delay = 0.023 * s
        rise = beat(
            "Attack", 0.433 + delay, 0.563 + delay, 0.575 + delay, 0.803 + delay
        )
        life = beat(
            "Attack", 0.407 + delay, 0.463 + delay, 0.578 + delay, 0.651 + delay
        )
        u = rig.data.bones[f"Return.{s}"].head_local
        world = r @ bodyrot @ arm @ elbow @ hand
        start = (
            root
            + shift
            + r
            @ (
                chest
                - root
                + bodyrot
                @ (a - chest + arm @ (k - a + elbow @ (b - k + hand @ (u - b))))
            )
        )
        target = p(s * (0.194 - 0.341 * rise), 2.464, 1.01 + 0.185 * s)
        off = world.inverted() @ (target - start) * rise
        key(f"Return.{s}", world.inverted() @ Q(Y, s * (pi + 4.27 * rise)), off)
        moon = rig.pose.bones[f"Return.{s}"]
        moon.scale = (0.001 + life,) * 3
        moon.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
