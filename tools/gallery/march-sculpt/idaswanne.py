"""Ida Swanne • The Drowned Pilots. Blender 4.3 -- ida_swanne/model.glb.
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
rng = random.Random(75134)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Ida Swanne", bpy.data.armatures.new("The Drowned Pilots")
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
head = p(-0.008, 0.067, 1.772)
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
    a = p(0.207 * s, 0.037, 1.507)
    k = p(s * 0.319, 0.166, 1.287 - 0.031 * s)
    b = p(0.443 * s, 0.461, 1.219 - 0.05 * s)
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.093 * F, "Root")
    joint(
        f"Eye.{s}", head + p(s * 0.047, 0.098, 0), head + p(s * 0.047, 0.147, 0), "Head"
    )
    u = p(0.129 * s, 0.018, 0.956)
    joint(f"Coat.{s}", u, u - 0.417 * Z, "Root")
    u = b + 0.107 * F
    joint(f"Fingers.{s}", u, u + 0.087 * F, f"Hand.{s}")
u = head + p(-0.177, -0.063, 0.071)
joint("Net", u, u - 0.341 * Z, "Head")
u = p(0.198, 0.17, 1.01)
joint("Case", u, u - 0.242 * Z, "Root")
for j in range(4):
    u = p(-0.249 + j * 0.158, 0.277, 0.689)
    joint(f"Wrack.{j}", u, u - 0.443 * Z, "Root")
gull = arms[-1][2] + p(0, -0.062, 0.152)
joint("Gull", gull, gull + 0.117 * F, "Hand.-1")
joint("Bill", gull + 0.031 * Z, gull + 0.053 * Z + 0.068 * F, "Gull")
for s in sides:
    a = gull + p(s * 0.051, 0, 0.026)
    joint(f"Wing.{s}", a, a + 0.159 * s * X, "Gull")
    a += 0.159 * s * X
    joint(f"Tip.{s}", a, a + 0.187 * s * X, f"Wing.{s}")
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
skin = patina("Sea pallor", (0.39, 0.264, 0.221), 0.627, 0, 0.038)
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


chestnut = patina("Chestnut", (0.084, 0.018, 0.006), 0.752, 0, 0.227)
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
            (-0.125, 0.052, 0.052, 0.066),
            (-0.087, 0.082, 0.083, 0.041),
            (-0.055, 0.102, 0.094, 0.025),
            (-0.026, 0.106, 0.116, 0.014),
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
lip = patina("Cold rose", (0.174, 0.047, 0.037), 0.596, 0, 0.031)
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
        (t - 0.5) * 0.071,
        0.147 - 0.024 * (2 * t - 1) ** 2,
        -0.082 - 0.004 * (2 * t - 1) ** 2 - 0.0014 * cos(4 * t * pi),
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
    u = head + p(0.046 * s, 0.108, 0.003)
    egg(u, 0.022, 0.013, 0.012, n, enamel, 23)
    egg(u + p(-0.001 * s, 0.012, 0.003), 0.009, 0.004, 0.009, n, fog, 17)
    egg(u + p(-0.001 * s, 0.016, 0.003), 0.0055, 0.0025, 0.0055, n, pitch)
    egg(u + p(-0.003, 0.019, 0.005), 0.0017, 0.001, 0.0017, n, chalk, 8)
    for j in sides:

        def lid(t):
            return u + p(
                s * (t - 0.5) * 0.052,
                0.012 - 0.013 * t + 0.008 * sin(t * pi),
                j * (0.001 + 0.01 * sin(t * pi)) + -0.002 * t,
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
                u0 + p(0.029 * s, -0.002, 0.002),
                u0 + p(0.055 * s, -0.019, -0.004),
                u0 + p(0.069 * s, -0.042, -0.009),
            ],
            lambda t: 0.0021 * (1 - t * t),
            mask,
            hide,
            16,
            4,
        )
    for i in range(36):
        u = visage(rf(0.344, 0.434), s * rf(0.024, 0.175))[0]
        r = rf(0.0003, 0.0013)
        egg(u, r, 0.00065, r, mask, lip if i % 3 else chestnut, 8)
ebony = patina("Mourning felt", (0.013, 0.012, 0.016), 0.76, 0, 0.068)
pearl = patina("Old pearls", (0.558, 0.517, 0.446), 0.193, 0.19, 0.136)
egg(head + p(0, -0.064, 0.019), 0.139, 0.103, 0.161, mask, chestnut, 31)
for s in sides:
    for j in range(79):
        d = rf(-0.011, 0.011)
        pts = [
            head + p(-0.023, 0.079 + d, 0.146),
            head + p(0.061 * s, 0.112 + d, 0.099 + rf(-0.009, 0.009)),
            head + p(0.097 * s, 0.083 + d, 0.051),
            head + p(0.123 * s, 0.041 + d, -0.005),
            head + p(0.117 * s, 0.013 + d, -0.071),
        ]
        if j % 6 == 0:
            pts[2] += p(-0.017 * s, 0.025, 0.004)
            pts += [
                head + p(0.109 * s, 0.071 + d, -0.112),
                head + p(0.094 * s, 0.091 + d, -0.183),
            ]
        arc(
            pts, lambda t: 0.0038 * (1 - t**4), mask, chestnut if j % 4 else hide, 29, 5
        )
    u = head + p(0.112 * s, -0.029, -0.069)
    egg(u, 0.048, 0.06, 0.064, mask, chestnut)
    for i in range(16):
        a = i * pi / 8
        ring(
            u + p(0.01 * cos(a), 0.016 * sin(a), 0.011 * sin(2 * a)),
            0.038 * X + 0.023 * Y,
            0.052 * Z,
            0.004,
            mask,
            hide if i % 4 == 0 else chestnut,
        )
    for i in range(6):
        bead(u + p(s * (0.027 + 0.016 * sin(i)), 0.038, 0.012 * i), 0.009, mask, pearl)
    v = head + p(0.057 * s, 0.124, -0.012)
    arc(
        [v, v + p(-0.004 * s, 0.006, -0.023), v + p(0.006 * s, -0.011, -0.054)],
        0.0018,
        mask,
        bright,
    )
u = head + p(-0.079, -0.017, 0.148)
r = Q(Y, -0.449)
oval(u, r @ X * 0.195, 0.184 * Y, r @ Z * 0.013, ebony, mask, 48, 12)
oval(u + 0.031 * (r @ Z), r @ X * 0.124, 0.128 * Y, r @ Z * 0.047, ebony, mask, 39, 15)
ring(u + 0.032 * (r @ Z), r @ X * 0.126, 0.13 * Y, 0.008, mask, strap)
for i in range(23):
    v = u + p(-0.128, 0.017, -0.009)
    arc(
        [
            v,
            v + p(-0.061, rf(-0.06, 0.066), 0.058),
            v + p(-0.146, rf(-0.131, 0.031), rf(-0.013, 0.096)),
        ],
        lambda t: 0.006 * (1 - t * t),
        mask,
        ebony,
        13,
        5,
    )
bead(u + p(-0.125, 0.022, 0.004), 0.019, mask, brass)


def veil(t, v):
    a = v * 2.72 - 0.73
    return (
        head
        + p(
            -0.077 - (0.159 + 0.138 * t) * cos(a),
            -0.036 - (0.173 + 0.057 * t) * sin(a),
            0.09 - 0.298 * t + 0.04 * cos(4 * v),
        ),
        group("Net"),
        (v, t),
    )


for j in range(16):
    for s in sides:
        grid(
            36,
            2,
            lambda t, v: veil(t, (j + 0.5 + s * 0.49 * cos(29 * t) + 0.064 * v) / 16),
            ebony,
        )
    bead(veil(1, j / 16)[0], 0.006, group("Net"), bright)


# Sweep the part over the crown, then wind the longer locks around the ears.
def wave(t, v):
    a = tau * v
    lo = 0.396 + 0.386 * max(0, cos(a)) ** 2 - 0.074 * abs(sin(a))
    u = visage(lo + (1 - lo) * t, v)[0]
    return (
        u + (u - head).normalized() * (0.011 + 0.004 * sin(28 * a + 13 * t)),
        mask,
        (v, t),
    )


grid(37, 102, wave, chestnut)
for s in sides:
    for j in range(117):
        a = rf(-0.042, 0.015)
        u = head + p(-0.017, 0.084 + a, 0.152)
        arc(
            [
                u,
                head + p(0.043 * s, 0.124 + a, 0.136),
                head + p(0.104 * s, 0.087 + a, 0.107),
                head + p(0.131 * s, 0.023 + a, 0.052),
                head + p(0.114 * s, -0.043 + a, -0.033),
            ],
            lambda t: 0.0042 * (1 - t**3),
            mask,
            chestnut if j % 4 else hide,
            29,
            4,
        )
night = patina("Channel green", (0.014, 0.041, 0.033), 0.811, 0, 0.412)
fur = patina("Winter seal", (0.062, 0.041, 0.031), 0.875, 0, 0.36)
sleet = patina("Rime", (0.206, 0.183, 0.14), 0.718, 0, 0.221)


def layer(t, v, j):
    a = v * tau
    r = (
        0.418
        - 0.016 * j
        - 0.207 * t
        + 0.021 * sin(23 * a + t * 4)
        + 0.015 * cos(7 * a - 6 * t)
    )
    z = (
        0.219
        + 0.073 * j
        + (0.842 - 0.067 * j) * t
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
arc([chest + 0.198 * Z, head - 0.086 * Z, head], 0.068, body, skin, 18, 17)
lace = patina("Salt lace", (0.542, 0.464, 0.327), 0.76, 0, 0.209)
drowned = patina("Drowned", (0.098, 0.132, 0.214), 0.481, 0, 0.317)
moss = patina("Wrack", (0.133, 0.089, 0.019), 0.446, 0.112, 0.367)
for j in range(3):

    def hem(t, v):
        u, w, _ = layer(t, v, j)
        return u + 0.066 * j * (1 - t) ** 2 * sin(pi * v * 5) ** 2 * Z, w, (t, v)

    grid(44, 156, hem, night if j else wool)
    grid(4, 156, lambda t, v: hem(0.021 + 0.013 * t, v), sleet if j == 0 else moss)
for i in range(4):
    o = rig.data.bones[f"Wrack.{i}"].head_local
    w = group(f"Wrack.{i}")
    for k in range(4):
        u = o + rf(-0.062, 0.062) * X
        l = rf(0.217, 0.473)

        def weed(t):
            return u + p(
                0.024 * sin(27 * t + k), 0.167 * t + 0.024 * sin(16 * t), -l * t
            )

        tube(weed, 0.004, w, moss, 35, 6)
        for j in range(9):
            v = weed(j / 10)
            arc(
                [v, v + 0.033 * (-1) ** j * X, v - 0.068 * Z + 0.025 * F],
                lambda t: 0.013 * sin(pi * t) + 0.0002,
                w,
                moss,
                9,
                5,
            )
for i in range(9):
    u, w, _ = gown(0.067 + 0.09 * i, 0)
    bead(u + 0.011 * F, 0.011, w, brass)
for i in range(2):
    ring(p(0, 0.026, 1.066 + i * 0.034), 0.202 * X, 0.179 * Y, 0.021, waist, hide)
arc(
    [
        p(0.215, 0.213, 0.932),
        p(0.129, 0.209, 1.119),
        p(-0.01, 0.246, 1.379),
        p(-0.173, 0.017, 1.551),
        p(-0.103, -0.159, 1.334),
        p(0.238, -0.097, 0.899),
    ],
    0.026,
    body,
    hide,
    40,
    10,
)
w = group("Case")
u = p(0.267, 0.197, 0.804)
for i in range(14):
    ring(u + (0.092 - 0.014 * i) * F, 0.136 * X, 0.127 * Z, 0.032, w, hide)
egg(u, 0.146, 0.119, 0.134, w, hide, 25)
for s in sides:
    ring(u + s * 0.063 * X, 0.132 * Y, 0.149 * Z, 0.016, w, strap)
    stud(u + p(s * 0.063, 0.144, 0.036), F, 0.021, w, brass)


def ruff(t, v):
    a = tau * v
    r = 0.089 + 0.208 * t + 0.019 * sin(24 * a)
    return (
        p(
            r * sin(a),
            0.042 + r * cos(a),
            1.582 - 0.136 * t + 0.054 * sin(17 * a + t * 5) - 0.058 * cos(a),
        ),
        body,
        (t, v),
    )


for i in range(25):
    grid(3, 212, lambda t, v: ruff((i + t * 0.53) / 25, v), lace)
for i in range(76):
    grid(24, 2, lambda t, v: ruff(t, (i + 0.43 * sin(t * 23) + v * 0.139) / 76), lace)
egg(p(0, 0.297, 1.456), 0.031, 0.014, 0.041, body, pearl)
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
        u = k.lerp(b, 0.461 + 0.105 * i)
        ring(
            u,
            x * (0.072 - 0.002 * i),
            y * (0.072 - 0.002 * i),
            0.021,
            low,
            lace if i == 4 else night,
        )
    egg(b + 0.057 * F, 0.064, 0.084, 0.032, hand, drowned)
    arc(
        [b + 0.034 * F, b + p(0.078 * s, 0.058, 0.022), b + p(0.111 * s, 0.109, 0.028)],
        0.018,
        hand,
        drowned,
    )
    for i in range(9):
        u = b + (0.009 + 0.011 * i) * F
        ring(u, 0.062 * X, 0.036 * Z, 0.0026, hand, lace)
    w = group(f"Fingers.{s}")
    for i in range(4):
        u = b + p((i - 1.5) * 0.029, 0.107, 0)
        arc(
            [
                u,
                u + 0.042 * F,
                u + p(0.013 * (i - 1.5), 0.067, 0.003),
                u + p(0.023 * (i - 1.5), 0.096 - 0.009 * abs(i - 2), 0.022),
            ],
            0.014,
            w,
            drowned,
        )
        for j in range(4):
            ring(
                u + (0.008 + 0.011 * j) * F, 0.016 * X, 0.016 * Z, 0.002, w, lace, 11, 4
            )
wing = patina("Reef grey", (0.142, 0.161, 0.19), 0.694, 0, 0.127)
ash = patina("Squall", (0.622, 0.618, 0.593), 0.662, 0, 0.218)
w = group("Gull")
egg(gull, 0.066, 0.124, 0.063, w, ash, 26)
for s in sides:
    u = gull + p(0.021 * s, 0, -0.046)
    arc(
        [u, u - 0.023 * F - 0.028 * Z, u + p(0.006 * s, 0.011, -0.073)],
        0.006,
        w,
        enamel,
    )
    for j in range(3):
        v = u + p(0.006 * s, 0.011, -0.073)
        post(v, v + p(0.016 * (j - 1), 0.036, -0.006), 0.003, w, enamel, 6, 0.001)
    u = gull + p(0.051 * s, 0, 0.026)
    for j in range(9):
        oval(
            gull + p(0.009 * (j - 4), -0.163, -0.015),
            0.014 * X,
            0.097 * Y,
            0.006 * Z,
            wing,
            w,
            11,
            5,
        )
    for i in range(2):
        b = group(f"{'Wing' if i==0 else 'Tip'}.{s}")
        a = u + 0.159 * i * s * X
        oval(a + 0.076 * s * X, 0.113 * X, 0.054 * Y, 0.023 * Z, wing, b, 18, 9)
        for j in range(10):
            v = a + 0.016 * s * j * X
            oval(
                v - 0.048 * F - 0.011 * Z,
                0.019 * X,
                -0.082 * F + 0.037 * s * X,
                0.009 * Z,
                ash if j % 3 == 0 else wing,
                b,
                15,
                6,
            )
            if i:
                oval(
                    v + 0.031 * s * X - 0.073 * F,
                    0.021 * X,
                    -0.091 * F + 0.068 * s * X,
                    0.005 * Z,
                    ebony,
                    b,
                    12,
                    5,
                )
w = group("Bill")
u = gull + p(0, 0.097, 0.089)
arc([gull, gull + 0.073 * F, u], 0.039, w, ash, 16, 14)
egg(u, 0.044, 0.052, 0.042, w, ash, 22)
for s in sides:
    bead(u + p(0.039 * s, 0.017, 0.011), 0.008, w, pitch)
    bead(u + p(0.044 * s, 0.022, 0.013), 0.002, w, pearl)
post(u + 0.032 * F, u + 0.119 * F, 0.012, w, enamel, 12, 0.002)
h.finish("The unpaid fare")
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
        - 0.063 * fall
        - 0.037 * walk * (1 + cos(2 * q))
        - 0.073 * recoil,
    )
    key("Root", Q(), shift)
    rot = Q(Z, 0.084 * sin(q) + +0.107 * pour - 0.184 * count + 0.171 * recoil) @ Q(
        X, 0.118 * pour - 0.14 * win + 0.193 * fall
    )
    key("Chest", rot)
    key(
        "Head",
        Q(Z, 0.146 * cos(q) + 0.391 * count + 0.254 * pour)
        @ Q(X, --0.087 + 0.037 * sin(q) - 0.151 * count - 0.16 * win + 0.207 * pour),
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
    key("Net", Q(X, 0.11 * cos(q) - 0.334 * pour))
    key(
        "Case",
        Q(Y, 0.125 * cos(q) - 0.109 * count)
        @ Q(X, -0.191 - 0.362 * walk - 0.211 * pour),
    )
    for i in range(4):
        key(
            f"Wrack.{i}",
            Q(X, -0.137 + 0.153 * sin(q + i) - 0.237 * walk - 0.139 * pour)
            @ Q(Y, 0.128 * sin(2 * q + i)),
        )
    lift = beat("Attack", 0.179, 0.356, 0.623, 0.786)
    strike = beat("Attack", 0.236, 0.488, 0.511, 0.773)
    for s, (a, k, b) in arms.items():
        delta = p(
            s * (0.029 * sin(q) + 0.111 * win - 0.061 * pour),
            0.032 * cos(q) + 0.086 * pour,
            0.032 * sin(q) - 0.126 * fall + 0.176 * win + 0.129 * count,
        )
        hand = Q(X, 0.094 * sin(q) - 0.111 * win + 0.029 * pour)
        dest = b + delta
        origin = chest + rot @ (a - chest)
        top, low, extra = solve(a, k, b, origin, dest, s * X - 0.62 * Z + 0.066 * Y)
        key(f"Arm.{s}", rot.inverted() @ top, rot.inverted() @ extra)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", hand, delta)
        key(f"Fingers.{s}", Q(X, -0.193 * cos(q + s) - 0.402 * count + 0.166 * win))
        flap = 0.331 + lift * (0.456 + 1.146 * sin(39 * t))
        key(
            f"Wing.{s}",
            Q(Z, s * (-1.364 + 0.046 * sin(q) + 1.411 * lift)) @ Q(Y, s * flap),
        )
        key(f"Tip.{s}", Q(Y, s * (0.082 * cos(q) + 0.443 * lift * cos(39 * t))))
    key(
        "Gull",
        Q(X, 0.034 * cos(q) + 0.432 * strike) @ Q(Z, 0.104 * sin(q)),
        p(0.394 * strike, 1.786 * strike, 0.514 * lift - 0.801 * strike),
    )
    key(
        "Bill",
        Q(Z, 0.346 * cos(2 * q) * (1 - strike)) @ Q(X, 0.132 * cos(q) - 0.246 * strike),
    )


bake(rig, tuple(counts.values()), pose)
