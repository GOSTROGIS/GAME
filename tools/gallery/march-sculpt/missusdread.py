"""Missus Dread • The Ninth Hour. Blender 4.3 -- missus_dread/model.glb.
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
rng = random.Random(71025)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Missus Dread", bpy.data.armatures.new("The Ninth Hour")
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
head = p(0.009, 0.051, 2.184)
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
    k = p(0.162 * s, 0.069 - 0.039 * s, 0.543)
    b = p(0.183 * s, -0.038 - 0.104 * s, 0.123)
    legs[s] = a, k, b
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b + 0.166 * F, f"Shin.{s}")
    a = p(0.287 * s, 0.026, 1.573)
    k = p(s * 0.492, 0.19, 1.324 + 0.119 * s)
    b = p(0.592 * s, 0.517, 1.54 + 0.117 * s)
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.093 * F, "Root")
    joint(
        f"Eye.{s}", head + p(s * 0.047, 0.098, 0), head + p(s * 0.047, 0.147, 0), "Head"
    )
    u = p(0.129 * s, 0.018, 0.956)
    joint(f"Coat.{s}", u, u - 0.417 * Z, "Root")
    a = head + p(0.137 * s, -0.026, 0.064)
    joint(f"Lace.{s}", a, a - 0.341 * Z, "Head")
    joint(f"Grip.{s}", b, b - 0.122 * Z, f"Hand.{s}")
    joint(f"Hang.{s}", b, b - 0.421 * Z, f"Grip.{s}")
    joint(f"End.{s}", b - 0.421 * Z, b - 0.754 * Z, f"Hang.{s}")
u = head + p(0, 0.104, 0.072)
joint("Third", u, u + 0.075 * F, "Head")
for j in range(5):
    u = p(0.032 + 0.132 * j, 0.692 - 0.011 * j - 0.011 * j * j, 0.978 - 0.012 * j)
    joint(f"Cage.{j}", u, u - 0.211 * Z, "Root")
for i in range(7):
    u = p(0.041 * cos(4 * i), 0.147, 1.695 + 0.044 * i)
    joint(f"Voice.{i}", u, u + 0.045 * Z, "Chest")


def selvage(t):
    return arms[-1][2].lerp(arms[1][2], t) + p(0, 0.161, -0.291) * sin(pi * t)


for j in range(13):
    u = selvage(j / 12)
    joint(f"Silk.{j}", u, u - 0.152 * Z, "Root")
for j in range(3):
    u = selvage(0.5) + p(0, 0.015, -0.072)
    joint(f"Wail.{j}", u, u + 0.201 * F, "Root")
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
            * (1 + (0.056 if name == "Tallow pallor" else 0.164) * f[:, :, None])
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
skin = patina("Tallow pallor", (0.361, 0.277, 0.236), 0.628, 0, 0.149)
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
            (-0.125, 0.058, 0.052, 0.066),
            (-0.087, 0.106, 0.085, 0.041),
            (-0.055, 0.102, 0.094, 0.025),
            (-0.026, 0.129, 0.126, 0.014),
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
        - 0.02 * gauss(l - 0.044 + 0.33 * (z + 0.081), z + 0.073, 0.006, 0.029)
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
            (-0.046, 0.148, 0.022, 0.043),
            (-0.031, 0.139, 0.019, 0.029),
            (-0.013, 0.129, 0.013, 0.029),
            (0.028, 0.111, 0.014, 0.025),
            (0.05, 0.097, 0.018, 0.017),
        ],
        t,
    )
    return head + p(w * sin(tau * v), y + d * cos(tau * v), z), mask, (t, v)


grid(36, 35, bridge, skin)
egg(head + p(0, 0.108, -0.119), 0.057, 0.043, 0.039, chin, skin)
silk = patina("Scorch", (0.216, 0.003, 0.011), 0.426, 0.114, 0.301)
horn = patina("Mutton", (0.32, 0.209, 0.139), 0.744, 0, 0.518)
midnight = patina("Stove", (0.013, 0.005, 0.009), 0.773, 0, 0.362)
mulberry = patina("First bruise", (0.057, 0.009, 0.031), 0.718, 0, 0.338)
cobalt = patina("Blue glass", (0.007, 0.018, 0.169), 0.136, 0.531, 0.138, 0.327)
scream = patina("Voice", (0.131, 0.194, 0.884), 0.181, 0.138, 0, 1.446)
gold = patina("Brocade", (0.369, 0.146, 0.021), 0.476, 0.454, 0.284)
amber = patina("Yellow warning", (0.831, 0.288, 0.002), 0.198, 0.198, 0.037, 0.648)


def smile(t):
    x = t * 2 - 1
    return head + p(
        0.063 * x,
        0.153 - 0.041 * x * x,
        -0.082 + 0.026 * x * x - 0.0015 * cos(4 * t * pi),
    )


for s in sides:
    tube(
        lambda t: smile(t) + s * 0.005 * sin(t * pi) * Z,
        lambda t: 0.001 + 0.007 * sin(pi * t),
        mask if s > 0 else chin,
        mulberry,
        28,
        8,
    )
    u = head + p(0.019 * s, 0.149, -0.05)
    egg(u, 0.016, 0.013, 0.012, mask, skin)
    egg(u + 0.011 * F, 0.006, 0.007, 0.004, mask, soot)
    for i in range(6):
        u = head + p(0.026 * s, 0.146, -0.043)
        arc(
            [
                u,
                u + p(0.041 * s, -0.034, -0.017),
                u + p(0.046 * s, -0.051, -0.031 - 0.006 * i),
            ],
            0.0015,
            mask,
            skin if i % 2 else hide,
            17,
            5,
        )
for s in (-1, 1, 0):
    w = group(f"Eye.{s}" if s else "Third")
    u = head + p(0.051 * s, 0.117 if s else 0.102, 0.003 if s else 0.074)
    egg(u, 0.036, 0.019, 0.023, mask, mulberry)
    egg(u + 0.013 * F, 0.019, 0.012, 0.017, w, amber, 24)
    egg(u + 0.023 * F, 0.005, 0.004, 0.014, w, pitch, 19)
    egg(u + p(0.004, 0.028, 0.005), 0.002, 0.002, 0.002, w, chalk)
    for j in sides:

        def lid(t):
            return u + p(
                (t - 0.5) * 0.064,
                0.011 + 0.017 * sin(pi * t),
                j * (0.003 + 0.008 * sin(pi * t)) + 0.004 * s * t,
            )

        tube(lid, 0.006, mask, skin if not s else mulberry, 27, 7)
        tube(lambda t: lid(t) + 0.006 * F, 0.0013, mask, pitch, 23, 5)
        for i in range(3):
            tube(
                lambda t: lid(t) + p(0, -0.011 - 0.002 * i, j * (0.012 + 0.004 * i)),
                0.0024,
                mask,
                skin if i % 2 else hide,
                20,
                5,
            )
    if s:
        arc(
            [
                u + p(-s * 0.034, 0.012, 0.021),
                u + p(s * 0.006, -0.003, 0.038),
                u + p(s * 0.064, -0.049, 0.031),
            ],
            lambda t: 0.007 * (1 - t * t),
            mask,
            soot,
            22,
            7,
        )
        ear = head + p(s * 0.112, -0.013, -0.06)
        egg(ear, 0.027, 0.024, 0.051, mask, skin)
        ring(ear + 0.022 * F, 0.026 * X, 0.039 * Z, 0.004, mask, brass)
egg(head + p(0, -0.083, 0.032), 0.166, 0.171, 0.196, mask, midnight, 29)
for s in sides:
    w = group(f"Lace.{s}")
    for j in range(8):
        a = pi * j / 7
        u = head + p(
            0.137 * s * cos(a * 0.66), 0.036 - 0.176 * sin(a * 0.75), 0.101 - 0.017 * j
        )

        def veil(t, v):
            return (
                u
                + p(
                    s * (0.112 * t + 0.021 * sin(v * 24 + j)),
                    0.113 * (v - 0.56) - 0.123 * t,
                    0.056 * cos(9 * v) - (0.261 + 0.027 * j) * t,
                ),
                mix("Head", f"Lace.{s}", ease(t * 3)),
                (v, t),
            )

        grid(16, 36, veil, midnight if j % 2 else mulberry)
        for i in range(9):
            u0 = veil(0.989, i / 9)[0]
            ring(u0, 0.009 * X, 0.016 * Z, 0.002, w, soot, 10, 4)
            post(u0, u0 - Z * rf(0.031, 0.066), 0.003, w, midnight, 5, 0.001)

    def crook(t):
        return head + p(
            s * (0.101 + 0.246 * sin(2.644 * t)),
            0.013 - 0.087 * sin(t * pi) + 0.149 * t**3,
            0.089 + 0.174 * sin(pi * t) - 0.246 * t * t,
        )

    tube(crook, lambda t: 0.089 * (1 - t**1.39) + 0.002, mask, horn, 68, 22)
    for i in range(29):
        t = (i + 0.24) / 31
        d = (crook(t + 0.01) - crook(t)).normalized()
        x = d.orthogonal().normalized()
        y = d.cross(x)
        r = 0.089 * (1 - t**1.39)
        ring(crook(t), x * r, y * r, 0.008 * (1 - t) + 0.002, mask, horn, 25, 6)
for i in range(33):
    a = pi * i / 32
    u = head + p(0.158 * cos(a), 0.053, 0.184 * sin(a) - 0.016)
    ring(u, 0.028 * X, 0.033 * Z, 0.012, mask, midnight, 15, 6)


def gown(t, v):
    a = tau * v
    z, r, d, h = profile(
        [
            (0.189, 0.744, 0.686, 0.001),
            (0.398, 0.722, 0.663, 0),
            (0.813, 0.632, 0.554, 0.023),
            (1.132, 0.402, 0.339, 0.013),
            (1.304, 0.242, 0.214, 0.033),
            (1.494, 0.272, 0.254, 0.043),
            (1.575, 0.352, 0.192, 0.021),
            (1.628, 0.121, 0.113, 0.031),
        ],
        t,
    )
    f = 0.028 * cos(33 * a + 6 * t) * (1 - t) + 0.011 * sin(17 * a + 24 * t) * sin(
        17 * a - 27 * t
    )
    w = (
        mix("Root", f"Coat.{1 if sin(a)>0 else -1}", 0.427 * (1 - ease(2.43 * t)))
        if t < 0.46
        else mix("Root", "Chest", ease(3 * t - 1.42))
    )
    return (
        p(
            (r + f) * sin(a),
            h + (d + f) * cos(a),
            z + 0.025 * sin(26 * a) * (1 - t) ** 4,
        ),
        w,
        (v, t),
    )


grid(92, 192, gown, mulberry)
for j in range(36):
    for s in sides:
        grid(65, 3, lambda t, v: gown(t, (j + 0.036 * v + 8.68 * s * t) / 36), midnight)
    for k in range(8):
        u, w, _ = gown(k / 11 + 0.06, j / 36)
        bead(u, 0.004, w, brass)
for i in range(18):
    v = (i + 0.21) / 18
    grid(55, 4, lambda t, v0: gown(t * 0.474, v + 0.004 * v0), gold)
    for j in range(8):
        u, w, _ = gown(0.021 + i % 3 * 0.012 + j * 0.046, v)
        d = p(cos(v * tau), -sin(v * tau), 0)
        arc(
            [
                u,
                u + 0.023 * d + 0.017 * Z,
                u + 0.039 * Z,
                u - 0.018 * d + 0.032 * Z,
                u + 0.013 * Z,
            ],
            0.0018,
            w,
            gold,
            16,
            4,
        )
for t in (0.041, 0.523, 0.561):
    tube(
        lambda v: gown(t, v)[0],
        0.021 if t > 0.05 else 0.009,
        waist,
        strap if t > 0.05 else gold,
        78,
        7,
    )


def neck(t, v):
    z, r = profile(
        [
            (1.576, 0.144),
            (1.674, 0.145),
            (1.789, 0.096),
            (1.95, 0.058),
            (2.049, 0.089),
            (2.097, 0.101),
        ],
        t,
    )
    return p(r * sin(tau * v), 0.048 + r * cos(tau * v), z), body, (t, v)


grid(59, 44, neck, cobalt)
for t in [0.113, 0.164, 0.769, 0.821]:
    tube(lambda v: neck(t, v)[0], 0.012, body, brass, 43, 6)


def specter(u, w, m, r):
    egg(u, 0.032 * r, 0.018 * r, 0.047 * r, w, m, 14)
    for s in sides:
        egg(
            u + p(s * 0.014, 0.017, 0.012) * r,
            0.006 * r,
            0.004 * r,
            0.006 * r,
            w,
            midnight,
            10,
        )
    egg(u + p(0, 0.018, -0.016) * r, 0.011 * r, 0.006 * r, 0.016 * r, w, midnight, 12)
    arc(
        [u, u + p(0.009, -0.003, -0.036) * r, u + p(-0.013, -0.013, -0.078) * r],
        lambda t: r * 0.018 * (1 - t),
        w,
        m,
    )


for i in range(7):
    u = rig.data.bones[f"Voice.{i}"].head_local
    specter(
        u + p(0, 0.031 - 0.011 * i, 0), group(f"Voice.{i}"), scream, 0.83 - 0.038 * i
    )
for s in sides:
    a, k, b = legs[s]
    thigh, shin, shoe = [group(f"{n}.{s}") for n in ("Thigh", "Shin", "Foot")]
    post(a, k, 0.079, thigh, midnight)
    post(k, b, 0.067, shin, strap, 15, 0.043)
    o = b + p(0, 0.062, -0.04)
    egg(o, 0.071, 0.157, 0.069, shoe, strap, 22)
    egg(o - 0.041 * Z, 0.072, 0.168, 0.037, shoe, midnight, 22)
    arc(
        [o + 0.098 * F, o + 0.167 * F, o + 0.212 * F + 0.017 * Z],
        lambda t: 0.036 * (1 - t),
        shoe,
        strap,
        15,
        8,
    )
    a, k, b = arms[s]
    arm, low, hand = [group(f"{n}.{s}") for n in ("Arm", "Forearm", "Hand")]
    arc([a, k], lambda t: 0.117 + 0.021 * cos(23 * t), arm, mulberry, 32, 21)
    egg(a, 0.142, 0.145, 0.11, arm, mulberry)
    egg(k, 0.119, 0.113, 0.113, low, midnight)
    arc([k, b], lambda t: 0.082 + 0.02 * cos(31 * t) - 0.034 * t, low, midnight, 32, 17)
    e = (b - k).normalized()
    x = e.orthogonal().normalized()
    y = e.cross(x)
    for i in range(5):
        u = k.lerp(b, 0.447 + 0.062 * i)
        ring(
            u,
            x * (0.104 - 0.009 * i),
            y * (0.104 - 0.009 * i),
            0.014,
            low,
            horn if i % 2 else mulberry,
        )
    egg(b, 0.059, 0.054, 0.041, hand, strap)
    for i in range(5):
        u = b + p((i - 2) * 0.021, 0.012, 0.021)
        arc(
            [
                u,
                u + p(s * 0.008, 0.042, 0.003),
                u + p(s * 0.026, 0.059, -0.048),
                u + p(s * 0.023, 0.037, -0.081),
            ],
            lambda t: 0.012 * (1 - t**5),
            hand,
            strap,
            14,
            6,
        )
        stud(u + 0.016 * Z, Z, 0.009, hand, brass)
    for i in range(2):

        def arch(t):
            return a + p(
                s * (t - 0.44) * 0.414,
                0.146 - 0.122 * i,
                0.129 * sin(pi * t) - 0.041 + 0.051 * i,
            )

        tube(arch, 0.011, arm, brass, 31, 7)
        for j in range(11):
            u = arch(j / 10)
            post(u, u + p(0.049 * s, 0, 0.079), 0.013, arm, brass, 7, 0.001)
            bead(u, 0.017, arm, gold)
for j in range(5):
    u = rig.data.bones[f"Cage.{j}"].head_local
    w = group(f"Cage.{j}")
    arc([u, u - 0.044 * F + 0.121 * Z, u - 0.319 * F + 0.17 * Z], 0.007, w, hide)
    u -= Z * (0.144 + 0.041 * (j % 2))
    for z in (-0.063, 0.062):
        post(u + (z - 0.006) * Z, u + (z + 0.006) * Z, 0.046, w, brass, 19)
    for k in range(9):
        d = p(sin(tau * k / 9), cos(tau * k / 9), 0)
        arc(
            [u + 0.046 * d - 0.062 * Z, u + 0.046 * d + 0.062 * Z, u + 0.101 * Z],
            0.003,
            w,
            brass,
        )
    post(u + 0.101 * Z, rig.data.bones[f"Cage.{j}"].head_local, 0.005, w, brass)
    specter(u, w, chalk, 0.791)


def weft(t):
    i = min(int(12 * t), 11)
    return mix(f"Silk.{i}", f"Silk.{i+1}", 12 * t - i)


def cloth(t, v):
    u = selvage(t)
    return (
        u
        + p(
            0,
            0.015 * sin(19 * v + 29 * t) + 0.031 * v,
            -(0.033 + 0.163 * sin(pi * t) ** 0.61) * v,
        ),
        weft(t),
        (v, t),
    )


grid(108, 25, cloth, silk)
for j in (0.047, 0.93):
    grid(112, 3, lambda t, v: cloth(t, j + 0.023 * v), gold)
for i in range(11):
    t = (i + 1) / 12
    u = cloth(t, 0.3)[0] + 0.012 * F
    specter(u, weft(t), gold, 0.75 if i % 2 else 0.681)
for s in sides:
    u = arms[s][2]
    w = group(f"Grip.{s}")
    egg(u, 0.047, 0.041, 0.044, w, silk)

    def train(t, v):
        z = 0.432 * t if s > 0 else 0.997 * t
        return (
            u
            + p(
                s * (0.056 * t + 0.147 * (v - 0.5) * t),
                0.055 * cos(11 * t) * t + 0.017 * sin(22 * v + 9 * t) + 0.19 * t,
                -z + 0.039 * sin(14 * v) * t,
            ),
            mix(f"Hang.{s}", f"End.{s}", ease((z - 0.317) * 3)),
            (t, v),
        )

    grid(57, 45, train, silk)
    for v in (0.09, 0.95):
        grid(57, 3, lambda t, q: train(t, v + 0.036 * q), gold)
    for i in range(5):
        u0, w, _ = train(0.209 + 0.164 * i, 0.461)
        ring(u0, 0.028 * X, 0.047 * Z, 0.002, w, gold)
    for i in range(24):
        u0, w, _ = train(1, i / 24)
        post(u0, u0 - rf(0.032, 0.108) * Z, 0.002, w, silk)
for j in range(3):
    u = rig.data.bones[f"Wail.{j}"].head_local
    w = group(f"Wail.{j}")
    specter(u, w, scream, 2.05)
    for i in range(9):
        v = pi * i / 8
        a = u + p(0.068 * cos(v), 0, 0.084 * sin(v))
        arc(
            [
                a,
                a + p(0.02 * cos(v), -0.085, 0.028),
                a + p(0.126 * cos(v), -0.269, 0.062 * sin(v)),
            ],
            lambda t: 0.007 * (1 - t),
            w,
            cobalt,
            11,
            5,
        )
h.finish("Throat of the kiln")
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
        0.085 * pour - 0.086 * recoil,
        0.014 * cos(q)
        - 0.057 * fall
        - 0.037 * walk * (1 + cos(2 * q))
        - 0.073 * recoil,
    )
    key("Root", Q(), shift)
    rot = Q(Z, 0.084 * sin(q) + -0.226 * pour - 0.326 * count + 0.171 * recoil) @ Q(
        X, 0.123 * pour - 0.14 * win + 0.224 * fall
    )
    key("Chest", rot)
    key(
        "Head",
        Q(Z, 0.146 * cos(q) + 0.391 * count + 0.254 * pour)
        @ Q(X, -0.093 + 0.103 * sin(q) - 0.151 * count - 0.16 * win + 0.207 * pour),
    )
    key("Jaw", Q(X, -0.037 * sin(q) - 0.081 * count - 0.045 * win - 0.274 * pour))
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
            Q(X, -0.097 - 0.147 * walk * max(0, -cos(phase)) - 0.083 * fall),
        )
        key(f"Eye.{s}", Q(Z, 0.137 * cos(2 * q) + 0.192 * count))
        key(f"Lace.{s}", Q(Y, s * 0.119 * cos(q + s) + 0.144 * pour))
    key("Third", Q(Z, 0.218 * sin(2 * q) + 0.223 * count))
    for i in range(7):
        key(
            f"Voice.{i}",
            Q(Z, 0.184 * cos(q + i)),
            p(0.011 * sin(2 * q + i), 0, 0.016 * cos(q + i) + 0.027 * pour),
        )
    for j in range(5):
        key(
            f"Cage.{j}",
            Q(Y, 0.063 * cos(q + j) + 0.106 * walk) @ Q(X, -0.177 - 0.226 * pour),
        )
    for j in range(13):
        y = j / 12
        u = selvage(y)
        delta = p(
            (2 * y - 1) * (0.087 * pour - 0.141 * count),
            0.122 * pour - 0.11 * count + 0.052 * sin(q + pi * y),
            0.052 * sin(q + 2 * y)
            + 0.193 * pour
            + 0.154 * win
            - 0.144 * count
            + 0.317 * sin(pi * y) * pour
            + 0.051 * sin(4 * pi * y + 2 * q) * sin(pi * y),
        )
        tilt = Q(X, 0.115 * cos(q + pi * y) - 0.31 * pour)
        key(f"Silk.{j}", tilt, delta)
        if j in (0, 12):
            s = -1 if j == 0 else 1
            a, k, b = arms[s]
            top, low, extra = solve(
                a,
                k,
                b,
                chest + rot @ (a - chest),
                b + delta,
                s * X - 0.631 * Z + 0.113 * Y,
            )
            key(f"Arm.{s}", rot.inverted() @ top, rot.inverted() @ extra)
            key(f"Forearm.{s}", top.inverted() @ low)
            key(f"Hand.{s}", tilt, delta)
            key(
                f"Hang.{s}",
                Q(Y, -s * 0.108 + 0.121 * cos(q + s))
                @ Q(X, -0.071 * cos(2 * q) - 0.126 * count),
            )
            key(f"End.{s}", Q(Y, 0.267 * sin(q + s)) @ Q(X, 0.141 * cos(2 * q + s)))
    for j in range(3):
        d = 0.068 * j
        rush = beat("Attack", 0.284 + d, 0.43 + d, 0.443 + d, 0.718 + d)
        visible = beat("Attack", 0.259 + d, 0.323 + d, 0.448 + d, 0.537 + d)
        key(
            f"Wail.{j}",
            Q(Y, 0.28 * sin(q + j)),
            p(0.243 * (j - 1) * rush, 1.614 * rush, 0.369 + 0.051 * j - 0.611 * rush),
        )
        ghost = rig.pose.bones[f"Wail.{j}"]
        ghost.scale = (0.001 + visible,) * 3
        ghost.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
