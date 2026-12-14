"""Cissy Creel • The Rushlight Post. Blender 4.3 -- cissy_creel/model.glb.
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
rng = random.Random(76238)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Cissy Creel", bpy.data.armatures.new("The Rushlight Post")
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
head = p(0.009, 0.084, 1.681)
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
    a = p(0.221 * s, 0.037, 1.452)
    k = p(s * 0.356, 0.138, 1.213)
    b = p(0.386 * s, 0.398, 1.363 - 0.026 * s)
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.093 * F, "Root")
    joint(
        f"Eye.{s}", head + p(s * 0.047, 0.098, 0), head + p(s * 0.047, 0.147, 0), "Head"
    )
    u = p(0.129 * s, 0.018, 0.956)
    u = b + p(0, 0.082, 0.021)
    joint(f"Wick.{s}", u, u + 0.178 * Z, f"Hand.{s}")
    u += 0.175 * Z
    joint(f"Flame.{s}", u, u + 0.116 * Z, f"Wick.{s}")
    u += 0.224 * Z
    joint(f"Voice.{s}", u, u + 0.087 * F, "Root")
    joint(f"Lip.{s}", u - 0.054 * Z, u + 0.081 * F - 0.054 * Z, f"Voice.{s}")
    joint(f"Pennant.{s}", a, a - 0.356 * Z, "Chest")
u = p(-0.181, 0.152, 1.018)
joint("Bundle", u, u - 0.432 * Z, "Root")
u = head + p(-0.022, -0.066, 0.248)
joint("Tuft", u, u + 0.088 * Z, "Head")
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
            (-0.125, 0.077, 0.052, 0.066),
            (-0.087, 0.118, 0.096, 0.041),
            (-0.055, 0.128, 0.112, 0.025),
            (-0.026, 0.136, 0.116, 0.014),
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
        - 0.001 * gauss(l - 0.076, z + 0.075, 0.029, 0.023)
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
spume = patina("Sea foam", (0.081, 0.041, 0.027), 0.234, 0.131, 0, 0.839)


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
egg(head + p(0, 0.114, -0.119), 0.057, 0.036, 0.033, chin, skin)


def lipline(t):
    return head + p(
        (t - 0.5) * 0.109,
        0.168 - 0.031 * (2 * t - 1) ** 2,
        -0.086 + 0.014 * (2 * t - 1) ** 2 - 0.0014 * cos(4 * t * pi),
    )


for j in sides:
    tube(
        lambda t: lipline(t) + j * 0.016 * sin(t * pi) ** 0.71 * Z,
        lambda t: 0.0004 + (0.006 if j > 0 else 0.0064) * sin(t * pi),
        mask if j > 0 else chin,
        lip,
        27,
        9,
    )

for s in sides:
    egg(head + p(0.016 * s, 0.147, -0.048), 0.013, 0.013, 0.011, mask, skin)
    egg(head + p(0.016 * s, 0.157, -0.055), 0.005, 0.004, 0.003, mask, soot)
    n = group(f"Eye.{s}")
    u = head + p(0.051 * s, 0.111, 0.003)
    egg(u, 0.022, 0.013, 0.013, n, enamel, 23)
    egg(u + p(-0.001 * s, 0.012, 0.005), 0.009, 0.004, 0.009, n, hide, 17)
    egg(u + p(-0.001 * s, 0.016, 0.005), 0.0055, 0.0025, 0.0055, n, pitch)
    egg(u + p(-0.003, 0.019, 0.007), 0.0017, 0.001, 0.0017, n, chalk, 8)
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
        u0 = u + p(-s * 0.031, 0.018 + rf(-0.002, 0.002), rf(0.021, 0.029))
        arc(
            [
                u0,
                u0 + p(0.029 * s, -0.002, 0.013),
                u0 + p(0.055 * s, -0.019, 0.004),
                u0 + p(0.069 * s, -0.042, -0.009),
            ],
            lambda t: 0.0021 * (1 - t * t),
            mask,
            hide,
            16,
            4,
        )
    for i in range(54):
        u = visage(rf(0.344, 0.434), s * rf(0.024, 0.175))[0]
        r = rf(0.0003, 0.0013)
        egg(u, r, 0.00065, r, mask, lip if i % 3 else chestnut, 8)
egg(head + p(0, 0.145, -0.085), 0.045, 0.019, 0.018, mask, soot)
for s in sides:
    for i in range(4):
        u = head + p(
            s * (0.0075 + i * 0.011), 0.163 - 0.0023 * i * i, -0.077 + 0.001 * i
        )
        egg(
            u,
            0.0069 - 0.0008 * i,
            0.004,
            0.009 - 0.0017 * i + 0.004 * (i == 0),
            mask,
            chalk,
        )
    for i in range(64):
        u = visage(rf(0.31, 0.46), s * rf(0.074, 0.147))[0]
        bead(u, 0.0014, mask, lip if i % 5 else raw)
egg(head + p(0, 0.151, -0.095), 0.023, 0.01, 0.009, chin, lip)
reed = patina("Reeds", (0.218, 0.112, 0.028), 0.749, 0, 0.299)
rush = patina("Waxed reeds", (0.406, 0.237, 0.073), 0.548, 0, 0.243)
carmine = patina("Rain cape", (0.176, 0.014, 0.009), 0.466, 0, 0.257)
egg(head + p(0, -0.052, 0.026), 0.167, 0.115, 0.174, mask, soot)
for j in range(172):
    d = rf(-0.276, 0.031)
    x = rf(-0.013, 0.012)

    def thatch(t):
        a = (t - 0.5) * pi * 1.21
        return head + p(
            0.199 * sin(a) + x,
            0.088 + d + 0.021 * cos(a * 4),
            (0.268 - 0.09 * max(0, -d - 0.09) * 4) * cos(a) - 0.038 + 0.052 * d,
        )

    tube(thatch, rf(0.006, 0.012), mask, rng.choice([reed, reed, rush, hide]), 43, 5)
    if j % 3 == 0:
        u = thatch(rng.random())
        arc([u, u + p(x, 0.044, 0.007), u + p(0.022, 0.065, -0.031)], 0.002, mask, rush)
for i in range(54):
    a = rf(-1.81, 1.81)
    o = head + p(0.153 * sin(a), 0.094 + rf(-0.023, 0.011), 0.166 * cos(a) - 0.011)
    tube(
        lambda t: o
        + p(
            0.021 * cos(t * 12 + i),
            0.019 * sin(t * 12 + i),
            -(0.042 + 0.032 * cos(i)) * t,
        ),
        0.0046,
        mask,
        soot if i % 4 else chestnut,
        21,
        5,
    )
w = group("Tuft")
u = rig.data.bones["Tuft"].head_local
egg(u, 0.047, 0.049, 0.049, w, carmine)
for i in range(152):
    v = p(rf(-1, 1), rf(-1, 1), rf(-1, 1)).normalized()
    post(
        u + 0.032 * v,
        u + rf(0.057, 0.073) * v,
        0.004,
        w,
        carmine if i % 3 else blood,
        4,
        0.001,
    )
for j in range(64):
    a = (j - 32) * pi / 58
    u = head + p(0.179 * sin(a), -0.168, 0.037)
    arc(
        [
            head + p(0.136 * sin(a), -0.123, 0.118 * cos(a)),
            u + p(0, -0.018, 0.113 * cos(a)),
            u + p(0.006 * sin(6 * a), -0.022, -0.014),
            u + p(-0.021 * sin(a), -0.007, -0.134),
        ],
        0.008,
        mask,
        rng.choice([rush, reed, hide]),
        18,
        6,
    )
night = patina("Olive wool", (0.081, 0.072, 0.028), 0.828, 0, 0.367)
twill = patina("Rain felt", (0.194, 0.116, 0.062), 0.78, 0, 0.319)


def gown(t, v):
    a = tau * v
    z, x, y, d = profile(
        [
            (0.839, 0.263, 0.199, 0.009),
            (1.104, 0.207, 0.189, 0.019),
            (1.281, 0.192, 0.154, 0.038),
            (1.451, 0.162, 0.097, 0.054),
            (1.532, 0.127, 0.102, 0.065),
        ],
        t,
    )
    f = 0.009 * sin(a * 19 + 11 * t)
    return (
        p((x + f) * sin(a), d + (y + f) * cos(a), z),
        mix("Root", "Chest", ease(t * 1.41)),
        (v, t),
    )


grid(44, 71, gown, night)
arc([chest + 0.198 * Z, head - 0.057 * Z, head], 0.093, body, skin)


def mantle(t, v):
    a = tau * v
    r = 0.133 + 0.288 * t**0.64 + 0.023 * sin(19 * a + t * 7)
    z = 1.53 - 0.514 * t + 0.023 * sin(5 * a + t * 7) + 0.224 * t * cos(a)
    return (
        p(r * sin(a), 0.045 + r * cos(a) * 0.913, z),
        mix("Chest", f"Pennant.{1 if sin(a)>0 else -1}", ease(t)),
        (v, t),
    )


grid(47, 139, mantle, carmine)
for i in range(3):
    grid(
        2,
        139,
        lambda t, v: mantle(0.919 + i * 0.031 + 0.011 * t, v),
        blood if i != 1 else rush,
    )
stud(p(0, 0.348, 1.375), F, 0.043, body, brass)
for j in range(4):
    ring(p(0, 0.016, 0.969 + j * 0.036), 0.244 * X, 0.219 * Y, 0.021, waist, hide)
for j in range(6):
    u = p(0.131, 0.221, 0.934 - j * 0.031)
    ring(u, 0.027 * X, 0.021 * Z, 0.004, waist, brass)
arc(
    [
        p(-0.322, 0.218, 0.927),
        p(-0.111, 0.274, 1.147),
        p(0.243, 0.298, 1.282),
        p(0.191, 0.051, 1.565),
        p(0.061, -0.235, 1.258),
        p(-0.251, -0.184, 0.953),
    ],
    0.032,
    body,
    reed,
    43,
    10,
)
w = group("Bundle")
o = p(-0.314, 0.212, 0.749)


def bag(t, v):
    a = tau * v + 0.571 * t
    r = 0.131 + 0.081 * sin(t * pi) + 0.014 * sin(17 * a)
    return (
        o
        + p(
            r * sin(a) + 0.119 * t,
            r * 0.796 * cos(a),
            -0.194 + 0.431 * t + 0.069 * t * sin(a),
        ),
        w,
        (t, v),
    )


for i in range(18):
    grid(32, 7, lambda t, v: bag(t, (i + v) / 18), reed if i % 2 else strap)
for i in range(13):
    a = tau * i / 13
    u = o + p(0.114 * sin(a) + 0.116, 0.081 * cos(a), 0.166)
    d = p(0.069 * sin(a), 0.063 * cos(a), rf(0.137, 0.233))
    post(u, u + d, 0.019, w, rush, 9)
    for j in range(8):
        v = u + d
        post(
            v,
            v + p(rf(-0.031, 0.031), rf(-0.031, 0.031), rf(0.013, 0.061)),
            0.004,
            w,
            rush,
            5,
        )
    ring(u + 0.811 * d, 0.024 * X, 0.024 * Y, 0.006, w, hide)
for s in sides:
    a, k, b = legs[s]
    thigh, shin, shoe = [group(f"{n}.{s}") for n in ("Thigh", "Shin", "Foot")]
    arc(
        [a, k],
        lambda t: 0.119 + 0.038 * sin(t * pi) - 0.01 * t**4,
        thigh,
        night,
        21,
        21,
    )
    egg(k, 0.099, 0.092, 0.099, shin, hide)
    arc([k, b], lambda t: 0.098 + 0.019 * sin(27 * t) - 0.026 * t, shin, hide, 31, 16)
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
    arc([a, k], lambda t: 0.085 + 0.021 * sin(17 * t), arm, carmine, 24, 15)
    egg(a, 0.09, 0.094, 0.078, arm, carmine)
    egg(k, 0.079, 0.086, 0.091, arm, carmine)
    arc([k, b], lambda t: 0.061 + 0.022 * sin(t * 4), low, twill, 16, 13)
    e = (b - k).normalized()
    x = e.orthogonal().normalized()
    y = e.cross(x)
    for i in range(5):
        u = k.lerp(b, 0.532 + 0.071 * i)
        ring(
            u,
            x * (0.072 - 0.002 * i),
            y * (0.072 - 0.002 * i),
            0.021,
            low,
            strap if i == 4 else twill,
        )
    egg(b, 0.044, 0.056, 0.047, hand, skin)
mist = patina("Chapel smoke", (0.119, 0.078, 0.054), 0.711, 0, 0.4, glow=0.22)
for s in sides:
    u = rig.data.bones[f"Wick.{s}"].head_local
    w = group(f"Wick.{s}")
    hand = group(f"Hand.{s}")
    post(u - 0.166 * Z, u + 0.177 * Z, 0.018, w, rush, 13)
    for j in range(9):
        a = tau * j / 9
        v = u + p(0.017 * sin(a), 0.017 * cos(a), 0)
        post(v - 0.163 * Z, v + rf(0.147, 0.179) * Z, 0.004, w, reed, 5)
    for j in [-0.071, 0.105, 0.119]:
        ring(u + j * Z, 0.023 * X, 0.023 * Y, 0.006, w, strap)
    for j in range(4):
        v = u + (0.029 - 0.022 * j) * Z
        arc(
            [
                v - 0.061 * F,
                v + s * 0.038 * X,
                v + 0.032 * F,
                v - s * 0.023 * X + 0.009 * F,
            ],
            0.013,
            hand,
            skin,
            16,
            8,
        )
    arc(
        [u - 0.083 * F, u - 0.039 * s * X - 0.031 * F, u - 0.023 * s * X + 0.041 * Z],
        0.015,
        hand,
        skin,
    )
    w = group(f"Flame.{s}")
    v = u + 0.178 * Z
    arc(
        [v, v + 0.034 * Z, v + p(0.011 * s, 0, 0.063), v + p(0.007 * s, 0, 0.102)],
        lambda t: 0.022 * (1 - t) + 0.002,
        w,
        fire,
        13,
        10,
    )
    egg(v + p(0, 0.012, 0.029), 0.011, 0.011, 0.027, w, sun)
    w = group(f"Voice.{s}")
    jaww = group(f"Lip.{s}")
    o = rig.data.bones[f"Voice.{s}"].head_local
    egg(o, 0.087, 0.089, 0.093, w, mist)
    egg(o + p(0, 0.068, -0.037), 0.052, 0.038, 0.061, w, soot)
    egg(o + p(0, 0.049, -0.094), 0.061, 0.057, 0.035, jaww, mist)
    egg(o + p(0, 0.097, 0.009), 0.021, 0.036, 0.021, w, mist)
    for j in sides:
        egg(o + p(j * 0.037, 0.081, 0.026), 0.016, 0.009, 0.009, w, fire)
        arc(
            [
                o + p(0, 0.097, 0.029),
                o + p(j * 0.042, 0.086, 0.047),
                o + p(j * 0.079, 0.067, 0.064),
            ],
            0.012,
            w,
            mist,
        )
        arc(
            [
                o + p(j * 0.066, 0.037, 0.007),
                o + p(j * 0.073, 0.069, -0.016),
                o + p(j * 0.04, 0.097, -0.021),
            ],
            0.019,
            w,
            mist,
        )
        for k in range(4):
            v = o + p(j * (0.006 + 0.009 * k), 0.099, -0.034)
            post(v, v - 0.017 * Z, 0.005, w, enamel, 6, 0.001)
    for j in range(15):
        a = tau * j / 15
        v = o + p(0.064 * sin(a), -0.017, 0.071 * cos(a))
        arc(
            [
                v,
                v + p(0.027 * sin(a), -0.097, 0.043 * cos(a)),
                v + p(-0.091 * sin(a), -0.17, 0.041 * cos(a)),
                v + p(0.061 * s, -0.341, -0.092),
            ],
            lambda t: 0.017 * (1 - t) + 0.001,
            w,
            mist,
            17,
            6,
        )
h.finish("The two tellings")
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
        - 0.106 * fall
        - 0.037 * walk * (1 + cos(2 * q))
        - 0.073 * recoil,
    )
    key("Root", Q(), shift)
    rot = Q(Z, 0.084 * sin(q) + +0.161 * pour - 0.237 * count + 0.171 * recoil) @ Q(
        X, 0.116 * pour - 0.14 * win + 0.339 * fall
    )
    key("Chest", rot)
    key(
        "Head",
        Q(Z, 0.146 * cos(q) + 0.391 * count + 0.254 * pour)
        @ Q(X, --0.066 + 0.037 * sin(q) - 0.151 * count - 0.16 * win + 0.207 * pour),
    )
    key("Jaw", Q(X, -0.037 * sin(q) - 0.081 * count - 0.045 * win - 0.192 * pour))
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
        key(f"Eye.{s}", Q(Z, 0.137 * cos(2 * q) + 0.192 * count))
        key(
            f"Pennant.{s}",
            Q(X, -0.081 * walk + 0.116 * sin(q + s)) @ Q(Y, -0.154 * s * pour),
        )
    key(
        "Bundle",
        Q(Y, 0.097 * sin(q) + 0.146 * win) @ Q(X, -0.181 - 0.271 * walk - 0.171 * pour),
    )
    key("Tuft", Q(X, 0.151 * sin(2 * q) + 0.439 * pour))
    for s, (a, k, b) in arms.items():
        delta = p(
            s * (0.033 * sin(q) + 0.101 * win - 0.146 * count),
            0.042 * cos(q) + 0.126 * pour,
            0.041 * sin(q + s) - 0.169 * fall + 0.131 * win + 0.169 * count,
        )
        hand = Q(Y, s * 0.063 * sin(q) + 0.071 * count) @ Q(
            X, 0.059 * sin(q) + 0.382 * pour
        )
        dest = b + delta
        origin = chest + rot @ (a - chest)
        top, low, extra = solve(a, k, b, origin, dest, s * X - 0.62 * Z + 0.066 * Y)
        key(f"Arm.{s}", rot.inverted() @ top, rot.inverted() @ extra)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", hand, delta)
        key(
            f"Flame.{s}",
            Q(Y, 0.163 * sin(6 * q + s) + 0.43 * count) @ Q(X, 0.121 * cos(9 * q)),
        )
        key(f"Lip.{s}", Q(X, 0.472 * sin(5 * q + s) + 0.391 * pour))
        peak = 0.494 + 0.061 * s
        r = beat("Attack", peak - 0.224, peak, peak + 0.009, peak + 0.209)
        life = beat("Attack", 0.009, 0.201, peak + 0.016, peak + 0.087)
        key(
            f"Voice.{s}",
            Q(Z, -s * 1.31 * (1 - r)) @ Q(X, 0.117 * cos(4 * q)),
            p(
                -s * (0.141 * count + 0.276 * r),
                r * (1.725 + 0.153 * s),
                0.101 * sin(2 * q + s) - 0.679 * r,
            ),
        )
        f = rig.pose.bones[f"Voice.{s}"]
        f.scale = (
            0.001 + 0.421 + 0.578 * sin(q) ** 2 if name != "Attack" else 0.001 + life,
        ) * 3
        f.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
