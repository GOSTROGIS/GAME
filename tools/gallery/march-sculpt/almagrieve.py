"""Alma Grieve • The Black Kiln Compact. Blender 4.3 -- alma_grieve/model.glb.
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
rng = random.Random(79044)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Alma Grieve", bpy.data.armatures.new("The Black Kiln Compact")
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
head = p(-0.011, 0.071, 1.724)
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
    a = p(0.243 * s, 0.037, 1.503)
    k = p(s * 0.387, 0.114, 1.171 + 0.041 * s)
    b = p(-0.105 + 0.325 * s, 0.324 + 0.046 * s, 1.094 + 0.167 * s)
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.093 * F, "Root")
    joint(
        f"Eye.{s}", head + p(s * 0.047, 0.098, 0), head + p(s * 0.047, 0.147, 0), "Head"
    )
    u = p(0.129 * s, 0.018, 0.956)
    joint(f"Coat.{s}", u, u - 0.417 * Z, "Root")
u = head + p(-0.099, -0.104, -0.008)
joint("Knot", u, u - 0.133 * Z, "Head")
joint("Tail", u - 0.133 * Z, u - 0.316 * Z, "Knot")
house = arms[1][2] + p(0, 0.066, 0.005)
hinge = house + p(-0.123, 0.052, 0)
joint("Home", house, house + 0.189 * Z, "Hand.1")
joint("Door", hinge, hinge + 0.204 * Z, "Home")
grip = arms[-1][2] + p(0, 0.068, 0.002)
joint("Mallet", grip, grip + 0.355 * Z, "Hand.-1")
u = p(-0.171, 0.293, 0.961)
joint("Samples", u, u - 0.184 * Z, "Root")
for i in range(6):
    joint(f"Latch.{i}", house, house + 0.109 * Z, "Root")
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
            * (1 + (0.056 if name == "Kiln tan" else 0.164) * f[:, :, None])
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
skin = patina("Kiln tan", (0.211, 0.081, 0.037), 0.628, 0, 0.149)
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


# Cheek hollows, temples, malar ridge and a long upper lip folded over the gums
def visage(t, v):
    a = tau * v
    z, r, d, offset = profile(
        [
            (-0.146, 0.001, 0.001, 0.087),
            (-0.117, 0.083, 0.052, 0.066),
            (-0.087, 0.119, 0.083, 0.041),
            (-0.055, 0.123, 0.094, 0.025),
            (-0.026, 0.13, 0.116, 0.014),
            (0.008, 0.126, 0.113, 0.006),
            (0.047, 0.127, 0.121, 0.001),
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
        0.013 * gauss(l - 0.071, z + 0.038, 0.028, 0.021)
        - 0.012 * gauss(l - 0.076, z + 0.075, 0.029, 0.023)
        + 0.011 * gauss(x, z + 0.077, 0.062, 0.023)
        + 0.013 * gauss(x, z - 0.042, 0.078, 0.02)
        - 0.017 * gauss(l - 0.056, z + 0.062, 0.009, 0.009)
    )
    return head + p(x, y, z), mask, (v, t)


grid(67, 76, visage, skin)
mark = patina("Port wine", (0.121, 0.012, 0.032), 0.671, 0, 0.26)
lip = patina("Cold rose", (0.198, 0.039, 0.026), 0.596, 0, 0.031)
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
    return (
        head + p(0.009 * sin(6 * t) + w * sin(tau * v), y + d * cos(tau * v), z),
        mask,
        (t, v),
    )


grid(36, 35, bridge, bright)
egg(head + p(0, 0.108, -0.119), 0.041, 0.036, 0.027, chin, skin)


def lipline(t):
    return head + p(
        (t - 0.5) * 0.096,
        0.149 - 0.023 * (2 * t - 1) ** 2,
        -0.082 + 0.016 * (2 * t - 1) ** 2 - 0.0014 * cos(4 * t * pi),
    )


for j in sides:
    tube(
        lambda t: lipline(t) + j * 0.0031 * sin(t * pi) * Z,
        lambda t: 0.0004 + (0.004 if j > 0 else 0.0054) * sin(t * pi),
        mask if j > 0 else chin,
        lip,
        27,
        9,
    )
tube(lambda t: lipline(t) + 0.005 * F, 0.0008, mask, blood, 29, 6)
for s in sides:
    egg(head + p(0.011 * s, 0.147, -0.048), 0.013, 0.013, 0.011, mask, skin)
    egg(head + p(0.011 * s, 0.157, -0.055), 0.005, 0.004, 0.003, mask, blood)
    n = group(f"Eye.{s}")
    u = head + p(0.046 * s, 0.108, 0.003)
    egg(u, 0.022, 0.013, 0.011, n, enamel, 23)
    egg(u + p(-0.001 * s, 0.012, 0.003), 0.009, 0.004, 0.009, n, teal, 17)
    egg(u + p(-0.001 * s, 0.016, 0.003), 0.0055, 0.0025, 0.0055, n, pitch)
    egg(u + p(-0.003, 0.019, 0.005), 0.0017, 0.001, 0.0017, n, chalk, 8)
    for j in sides:

        def lid(t):
            return u + p(
                s * (t - 0.5) * 0.052,
                0.012 - 0.013 * t + 0.008 * sin(t * pi),
                j * (0.001 + 0.007 * sin(t * pi)) + 0.003 * t,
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
                u0 + p(0.029 * s, -0.002, 0.011),
                u0 + p(0.055 * s, -0.019, 0.005),
                u0 + p(0.069 * s, -0.042, -0.009),
            ],
            lambda t: 0.0021 * (1 - t * t),
            mask,
            hide,
            16,
            4,
        )
    for i in range(37):
        u = visage(rf(0.344, 0.434), s * rf(0.024, 0.175))[0]
        r = rf(0.0003, 0.0013)
        egg(u, r, 0.00065, r, mask, lip if i % 3 else chestnut, 8)
for s in sides:
    for j in range(1):
        x = 0.043 + 0.008 * j
        arc(
            [
                head + p(0.024 * s, 0.148, -0.051),
                head + p(x * s, 0.136, -0.069),
                head + p((x + 0.003) * s, 0.117 - 0.009 * j, -0.083),
                head + p((x + 0.013) * s, 0.098, -0.106),
            ],
            0.00064,
            mask,
            hide,
        )
        tube(
            lambda t: head
            + p(
                s * (0.019 + 0.054 * t),
                0.128 - 0.026 * t**2 - 0.003 * j,
                -0.008 - 0.005 * j - 0.008 * sin(pi * t),
            ),
            0.0016,
            mask,
            scar,
            19,
            5,
        )
    egg(head + p(s * 0.117, 0, -0.024), 0.026, 0.031, 0.043, mask, skin)
    bead(head + p(s * 0.133, 0.024, -0.058), 0.008, mask, pearl)
indigo = patina("Midnight calico", (0.031, 0.019, 0.023), 0.83, 0, 0.17)
for s in sides:
    egg(head + p(0.056 * s, 0.113, -0.063), 0.002, 0.001, 0.0027, mask, chestnut)
    for i in range(87):
        y = rf(-0.13, 0.068)
        u = head + p(s * rf(0.021, 0.089), y, 0.138)
        arc(
            [
                u,
                u + p(0.038 * s, 0.029, 0.024),
                head + p(0.133 * s, 0.021 + y, 0.102),
                head + p(0.109 * s, 0.053 + y, 0.03),
            ],
            lambda t: 0.007 * (1 - t),
            mask,
            rng.choice([strap, soot, chestnut, wool]),
            18,
            6,
        )


def cap(t, v):
    a = tau * v
    b = t * (1.512 - 0.58 * cos(a)) + 0.017
    r = 0.158 + 0.006 * sin(19 * a + 7 * t)
    return (
        head
        + p(r * sin(a) * sin(b), -0.038 + 0.168 * cos(a) * sin(b), 0.043 + r * cos(b)),
        mask,
        (t, v),
    )


grid(36, 113, cap, indigo)
for i in range(3):
    tube(
        lambda t: cap(0.88 + i * 0.052, t)[0],
        0.002,
        mask,
        hide if i != 1 else brass,
        111,
        5,
    )
u = rig.data.bones["Knot"].head_local
egg(u, 0.086, 0.087, 0.071, mask, indigo)
for s in sides:

    def ribbon(t, v):
        return (
            u
            + p(
                0.061 * (v - 0.5) + 0.055 * s * t - 0.023 * sin(7 * t),
                -0.076 * t + 0.034 * cos(v * 9) * t,
                -0.298 * t,
            ),
            mix("Knot", "Tail", ease(t * 4 - 1.3)),
            (t, v),
        )

    grid(29, 16, ribbon, indigo)
night = patina("Mill rust", (0.138, 0.033, 0.009), 0.811, 0, 0.412)
fur = patina("Winter seal", (0.062, 0.041, 0.031), 0.875, 0, 0.36)
sleet = patina("Rime", (0.206, 0.183, 0.14), 0.718, 0, 0.221)


def layer(t, v, j):
    a = v * tau
    r = (
        0.394
        - 0.024 * j
        - 0.151 * t
        + 0.021 * sin(23 * a + t * 4)
        + 0.015 * cos(7 * a - 6 * t)
    )
    z = (
        0.229
        + 0.088 * j
        + (0.797 - 0.074 * j) * t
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
            (1.086, 0.196, 0.158, 0.009),
            (1.292, 0.181, 0.166, 0.036),
            (1.421, 0.211, 0.192, 0.048),
            (1.516, 0.216, 0.134, 0.061),
            (1.567, 0.126, 0.113, 0.078),
        ],
        t,
    )
    f = 0.009 * sin(13 * a + 17 * t)
    return (
        p((r + 0.047 + f) * sin(a), o + (d + 0.047 + f) * cos(a), z),
        mix("Root", "Chest", ease(t * 1.927)),
        (v, t),
    )


blue = patina("Washed chambray", (0.113, 0.136, 0.168), 0.79, 0, 0.17)
grid(39, 68, gown, blue)
arc([chest + 0.198 * Z, head - 0.086 * Z, head], 0.104, body, skin, 18, 17)
linen = patina("Pressed flax", (0.394, 0.295, 0.192), 0.834, 0, 0.34)
twill = patina("Woven shroud", (0.343, 0.259, 0.168), 0.731, 0, 0.115)
cross = patina("Cochineal", (0.247, 0.018, 0.009), 0.631)
for j in range(2):
    grid(37, 137, lambda t, v: layer(t, v, j), fur)
    for i in range(2):
        grid(2, 137, lambda t, v: layer(0.017 + 0.026 * i + 0.011 * t, v, j), strap)


def slip(t, v):
    a = (v - 0.5) * (3.24 - 2.12 * t)
    if t < 0.59:
        u, w, _ = layer(0.086 + t * 1.539, a / tau, 0)
    else:
        u, w, _ = gown((t - 0.59) * 2.371, a / tau)
    return u + p(0.033 * sin(a), 0.054 * cos(a), 0.013 * cos(v * 12)), w, (t, v)


grid(79, 37, slip, night)
for s in sides:

    def pocket(t, v):
        a = 0.5 + s * (0.151 + 0.241 * v)
        u, w, _ = slip(0.261 + 0.201 * t, a)
        return (
            u
            + p(
                s * 0.036 * sin(v * pi),
                0.069 * sin(v * pi) * (0.712 + 0.288 * t),
                -0.038 * sin(v * pi),
            ),
            w,
            (t, v),
        )

    grid(24, 21, pocket, hide)
    grid(2, 21, lambda t, v: pocket(0.946 + 0.046 * t, v), strap)
for i in range(2):
    ring(
        p(0, 0.031, 1.044 - 0.039 * i),
        0.263 * X,
        0.243 * Y - 0.022 * Z,
        0.033,
        waist,
        strap,
        55,
        10,
    )
u = p(0, 0.305, 1.038)
for s in sides:
    post(u + p(0.074 * s, 0, 0.049), u + p(0.074 * s, 0, -0.049), 0.009, waist, brass)
    post(u + p(-0.074, 0, 0.049 * s), u + p(0.074, 0, 0.049 * s), 0.009, waist, brass)
    for i in range(5):
        v = 0.613 + 0.141 * i
        stud(
            p(s * 0.281 * sin(v), 0.036 + 0.268 * cos(v), 1.036),
            s * sin(v) * X + cos(v) * F,
            0.012,
            waist,
        )
post(u - 0.078 * X, u + 0.031 * X, 0.006, waist, bright)


def hingeplate(o, w, size):
    for s in sides:
        for i in range(4):
            u = o + size * p(0.012 * s, 0, 0.024 * (i - 1.5))
            post(u, u + 0.033 * s * size * X, size * 0.013, w, brass, 6)
            stud(u + 0.024 * s * size * X, F, size * 0.006, w, bright)
    post(o - size * 0.058 * Z, o + size * 0.058 * Z, 0.009 * size, w, brass)


w = group("Samples")
for j in range(2):

    def chain(t):
        return p(
            -0.29 + 0.295 * t,
            0.133 + 0.19 * sin(t * 1.59),
            1.024 - 0.068 * t - (0.126 + 0.068 * j) * sin(t * pi),
        )

    for i in range(32):
        a = chain(i / 32)
        b = chain((i + 1) / 32)
        ring(a, 0.81 * (b - a), 0.008 * (Y if i % 2 else X), 0.0029, w, brass, 11, 5)
    for i in range(3):
        u = chain(0.12 + 0.285 * i + 0.143 * j)
        post(u, u - 0.075 * Z, 0.004, w, brass)
        hingeplate(u - 0.105 * Z, w, 0.66)
for s in sides:
    arc(
        [
            p(0.121 * s, 0.294, 1.408),
            p(0.166 * s, 0.163, 1.544),
            p(0.147 * s, 0.008, 1.598),
            p(0.171 * s, -0.152, 1.362),
            p(-0.086 * s, -0.218, 1.04),
        ],
        0.035,
        body,
        hide,
        29,
        12,
    )
    hingeplate(p(0.153 * s, 0.238, 1.497), body, 0.76)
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
    arc([a, k], lambda t: 0.093 + 0.015 * sin(17 * t), arm, blue, 24, 15)
    egg(a, 0.09, 0.094, 0.078, arm, blue)
    egg(k, 0.079, 0.086, 0.091, arm, blue)
    arc([k, b], lambda t: 0.053 + 0.018 * sin(t * 4), low, skin, 16, 13)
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
            strap if i == 4 else blue,
        )
    egg(b, 0.055, 0.062, 0.051, hand, skin)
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
w = group("Mallet")
post(grip - 0.137 * Z, grip + 0.378 * Z, 0.026, w, hide, 17, end=0.021)
for i in range(7):
    ring(grip + (0.101 + 0.014 * i) * Z, 0.026 * X, 0.026 * Y, 0.006, w, strap)
u = grip + 0.351 * Z
post(u - 0.105 * F, u + 0.109 * F, 0.054, w, iron, 8, end=0.041)
flange(u + 0.106 * F, F, 0.051, 0.019, w, bright)
post(u - 0.096 * F, u - 0.174 * F, 0.056, w, iron, 6, end=0.016)
for s in sides:
    stud(u + 0.049 * s * X, s * X, 0.02, w)
# An open-front reliquary with a recessed staircase, candle and little window.
w = group("Home")


def panel(t, v):
    return (
        house
        + p(
            0.246 * (v - 0.5),
            -0.029,
            t * (0.198 + 0.123 * sqrt(max(0, 1 - (2 * v - 1) ** 2))),
        ),
        w,
        (t, v),
    )


grid(4, 44, panel, hide)


def rim(t):
    return house + p(0.123 * cos(t * pi), 0, 0.198 + 0.123 * sin(t * pi))


for i in range(7):
    v = 0.014 * (i - 2)
    tube(lambda t: rim(t) + v * F, 0.011, w, brass, 31, 7)
    for s in sides:
        u = house + 0.123 * s * X + v * F
        post(u, u + 0.199 * Z, 0.011, w, brass, 9)
    post(house - 0.127 * X + v * F, house + 0.127 * X + v * F, 0.015, w, iron)
for i in range(5):
    u = house + p(0, 0.046 - 0.013 * i, 0.026 + 0.012 * i)
    post(u - 0.096 * X, u + 0.096 * X, 0.009, w, bright, 6)
for i in range(3):
    for j in range(4):
        u = house + p((i - 1) * 0.046, 0, 0.113 + 0.031 * j)
        post(u - 0.018 * X, u + 0.018 * X, 0.014, w, fire if i != 1 else sun, 6)
for s in sides:
    u = house + p(s * 0.082, 0.021, 0.074)
    post(u, u + 0.089 * Z, 0.009, w, enamel, 9)
    egg(u + 0.103 * Z, 0.007, 0.008, 0.017, w, sun)
for i in range(17):
    stud(rim(i / 16) + 0.067 * F, F, 0.007, w, bright)
w = group("Door")
grid(16, 48, lambda t, v: (panel(t, v)[0] + 0.111 * F, w, (t, v)), rust)
for i in range(13):
    a = panel(0, i / 12)[0] + 0.112 * F
    b = panel(1, i / 12)[0] + 0.112 * F
    post(a, b, 0.003, w, brass, 7)
u = house + 0.096 * F
post(u, u + 0.244 * Z, 0.008, w, brass)
for s in sides:
    for j in range(5):
        a = u + (0.043 + 0.047 * j) * Z
        b = a + p(s * (0.102 - 0.007 * j), 0, 0.047)
        arc([a, a + 0.047 * s * X, b], 0.004, w, brass)
        egg(b, 0.009, 0.008, 0.015, w, brass)
for j in range(2):
    hingeplate(hinge + p(0.012, 0.051, 0.048 + 0.12 * j), w, 0.66)
for i in range(6):
    hingeplate(house, group(f"Latch.{i}"), 0.91)
h.finish("A door to the foundry")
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
        - 0.072 * fall
        - 0.037 * walk * (1 + cos(2 * q))
        - 0.073 * recoil,
    )
    key("Root", Q(), shift)
    rot = Q(Z, 0.084 * sin(q) + 0.213 * pour - 0.293 * count + 0.171 * recoil) @ Q(
        X, 0.174 * pour - 0.14 * win + 0.339 * fall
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
            Q(X, -0.097 - 0.381 * walk * max(0, -cos(phase)) - 0.022 * fall),
        )
        key(f"Eye.{s}", Q(Z, 0.137 * cos(2 * q) + 0.192 * count))
    key(
        "Samples", Q(X, -0.094 + 0.05 * cos(q) - 0.33 * pour) @ Q(Y, 0.132 * sin(2 * q))
    )
    key("Knot", Q(X, 0.145 * cos(q) + 0.456 * pour) @ Q(Y, 0.156 * sin(q)))
    key("Tail", Q(Y, 0.295 * sin(q - 1) + 0.419 * count))
    for s, (a, k, b) in arms.items():
        if s < 0:
            delta = p(
                0.027 * sin(q) - 0.131 * count + 0.315 * pour,
                0.099 * count + 0.514 * pour,
                0.036 * cos(q)
                + 0.813 * count
                + 0.166 * pour
                + 0.51 * win
                - 0.156 * fall,
            )
            hand = Q(Y, 0.063 * sin(q) - 0.176 * count) @ Q(
                X, 0.772 + 0.084 * sin(q) - 1.335 * count + 0.844 * pour - 0.594 * win
            )
        else:
            delta = p(
                0.02 * sin(q) + 0.074 * count + 0.089 * pour,
                0.029 * cos(q) + 0.126 * pour,
                0.024 * sin(q) - 0.044 * count + 0.102 * win - 0.149 * fall,
            )
            hand = Q(Z, -0.29 + 0.093 * cos(q) + 0.088 * count) @ Q(
                X, -0.061 - 0.17 * win + 0.317 * fall
            )
        dest = b + delta
        origin = chest + rot @ (a - chest)
        top, low, extra = solve(a, k, b, origin, dest, s * X - 0.62 * Z + 0.066 * Y)
        key(f"Arm.{s}", rot.inverted() @ top, rot.inverted() @ extra)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", hand, delta)
    key(
        "Door",
        Q(
            Z,
            -1.904
            + 0.147 * sin(q)
            + 1.837 * count
            - 0.779 * pour
            - 0.623 * win
            + 1.587 * fall,
        ),
    )
    for i in range(6):
        peak = 0.519 + 0.012 * i
        r = beat("Attack", peak - 0.136, peak, peak + 0.005, peak + 0.181)
        life = beat("Attack", peak - 0.137, peak - 0.092, peak + 0.006, peak + 0.067)
        key(
            f"Latch.{i}",
            Q(X, r * 5) @ Q(Z, sin(q + i)),
            p(
                0.073 + r * (0.0 - 0.297 + 0.274 * sin(i * 2.4)),
                0.237 + r * (1.256 + 0.17 * (i == 2)),
                0.19 + r * (0.233 * cos(i) - 0.426) + 0.213 * sin(pi * r),
            ),
        )
        f = rig.pose.bones[f"Latch.{i}"]
        f.scale = (0.001 + life,) * 3
        f.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
