"""Marda Fennel • The Hearthmere Roll. Blender 4.3 -- marda_fennel/model.glb.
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
rng = random.Random(73133)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Marda Fennel", bpy.data.armatures.new("The Hearthmere Roll")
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
    a = p(0.092 * s, -0.005, 0.923)
    k = p(0.123 * s, 0.069 - 0.039 * s, 0.543)
    b = p(0.141 * s, -0.038 - 0.104 * s, 0.123)
    legs[s] = a, k, b
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b + 0.166 * F, f"Shin.{s}")
    a = p(0.243 * s, 0.037, 1.503)
    k = p(s * 0.405, 0.174, 1.337 - 0.096 * s)
    b = p(-0.079 + 0.356 * s, 0.452, 1.432 - 0.237 * s)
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
    if s > 0:
        joint("Plait", a, a - 0.386 * Z, "Head")
u = head + p(-0.129, 0, -0.051)
joint("Scarf", u, u - 0.133 * Z, "Head")
joint("End", u - 0.133 * Z, u - 0.327 * Z, "Scarf")
book = arms[1][2] + p(-0.037, 0.089, 0.066)
joint("Ledger", book, book + 0.081 * Z, "Hand.1")
joint("Leaf", book, book + 0.18 * X, "Ledger")
grip = arms[-1][2] + p(0, 0.089, -0.024)
joint("Hoop", grip, grip - 0.159 * Z, "Hand.-1")
bar = grip - 0.159 * Z
joint("Balance", bar, bar + 0.194 * X, "Hoop")
for s in sides:
    u = bar + s * 0.166 * X
    joint(f"Pan.{s}", u, u - 0.294 * Z, "Balance")
for i in range(9):
    u = bar - 0.166 * X - 0.246 * Z
    joint(f"Dust.{i}", u, u + 0.118 * F, "Root")
u = p(0.202, 0.241, 0.861)
joint("Scoop", u, u - 0.203 * Z, "Root")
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
            (-0.125, 0.074, 0.052, 0.066),
            (-0.087, 0.105, 0.083, 0.041),
            (-0.055, 0.113, 0.094, 0.025),
            (-0.026, 0.119, 0.116, 0.014),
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
        0.015 * gauss(l - 0.071, z + 0.038, 0.028, 0.021)
        - 0.002 * gauss(l - 0.076, z + 0.075, 0.029, 0.023)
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
egg(head + p(0, 0.108, -0.119), 0.041, 0.036, 0.027, chin, skin)


def lipline(t):
    return head + p(
        (t - 0.5) * 0.085,
        0.147 - 0.024 * (2 * t - 1) ** 2,
        -0.082 - 0.009 * (2 * t - 1) ** 2 - 0.0014 * cos(4 * t * pi),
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
    egg(u, 0.022, 0.013, 0.013, n, enamel, 23)
    egg(u + p(-0.001 * s, 0.012, 0.003), 0.009, 0.004, 0.009, n, hide, 17)
    egg(u + p(-0.001 * s, 0.016, 0.003), 0.0055, 0.0025, 0.0055, n, pitch)
    egg(u + p(-0.003, 0.019, 0.005), 0.0017, 0.001, 0.0017, n, chalk, 8)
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
        u0 = u + p(-s * 0.031, 0.018 + rf(-0.002, 0.002), rf(0.024, 0.031))
        arc(
            [
                u0,
                u0 + p(0.029 * s, -0.002, -0.004),
                u0 + p(0.055 * s, -0.019, -0.006),
                u0 + p(0.069 * s, -0.042, -0.009),
            ],
            lambda t: 0.0021 * (1 - t * t),
            mask,
            hide,
            16,
            4,
        )
    for i in range(87):
        u = visage(rf(0.344, 0.434), s * rf(0.024, 0.175))[0]
        r = rf(0.0003, 0.0013)
        egg(u, r, 0.00065, r, mask, lip if i % 3 else chestnut, 8)
red = patina("Kerchief", (0.105, 0.024, 0.009), 0.761, 0, 0.324)
egg(head + p(0, -0.047, 0.014), 0.16, 0.135, 0.198, mask, red, 32)
for j in range(5):
    tube(
        lambda t: head
        + p(
            (0.131 + 0.006 * j) * cos(pi * t),
            0.049 - 0.013 * j + 0.041 * sin(pi * t),
            (0.247 + 0.006 * j) * sin(pi * t) - 0.104,
        ),
        0.015,
        mask,
        red,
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
                head + p(0.104 * s, 0.136 + k, -0.053),
                head + p(0.136 * s, 0.126 + k, -0.091),
            ],
            lambda t: 0.0026 * (1 - t**6),
            mask,
            chestnut if i % 7 else silver,
            21,
            4,
        )
    if s < 0:
        continue
    colour = chestnut
    a = rig.data.bones["Plait"].head_local
    n = group("Plait")

    def braid(t, u):
        return a + p(
            (0.031 - 0.018 * t) * sin(u + 27 * t) - s * 0.041 * t,
            0.148 * sin(t * pi * 0.631) + 0.013 * sin(u * 2 + 54 * t),
            -(0.407) * t,
        )

    for j in range(3):
        tube(
            lambda t: braid(t, j * tau / 3),
            lambda t: 0.022 - 0.011 * t,
            n,
            colour,
            84,
            9,
        )
        for k in range(4):
            tube(
                lambda t: braid(t, j * tau / 3 + k * 0.27) + (0.018 - 0.008 * t) * F,
                0.0016,
                n,
                silver if k == 3 else colour,
                84,
                4,
            )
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
            colour,
            11,
            4,
        )
knot = head + p(-0.129, 0, -0.051)
egg(knot, 0.059, 0.062, 0.057, mask, red)
for j in sides:

    def ribbon(t, v):
        x = (v - 0.5) * 0.089
        return (
            knot
            + p(
                x - 0.051 * t,
                0.021 * sin(11 * t + 9 * v) - 0.191 * t + 0.044 * j,
                -0.318 * t + 0.048 * sin(v * 19) * t**8,
            ),
            mix("Scarf", "End", ease((t - 0.27) / 0.23)),
            (t, v),
        )

    grid(35, 19, ribbon, red)
for i in range(3):
    arc(
        [
            head + p(-0.034, 0.118, 0.048 + 0.01 * i),
            head + p(0, 0.126, 0.052 + 0.01 * i),
            head + p(0.034, 0.118, 0.047 + 0.01 * i),
        ],
        0.0014,
        mask,
        skin,
    )
arc(
    [
        lipline(0.73) + F * 0.007,
        lipline(0.73) + p(0.004, 0.005, -0.008),
        lipline(0.73) + p(0.008, 0.001, -0.022),
    ],
    lambda t: 0.0025 - 0.0014 * t,
    mask,
    blood,
)
for i in range(223):
    u = visage(rf(0.255, 0.472), rf(0.051, 0.162))[0]
    egg(u + F * 0.0013, rf(0.0002, 0.0019), 0.001, rf(0.0007, 0.0023), mask, chalk, 7)
night = patina("Mill rust", (0.138, 0.033, 0.009), 0.811, 0, 0.412)
fur = patina("Winter seal", (0.062, 0.041, 0.031), 0.875, 0, 0.36)
sleet = patina("Rime", (0.206, 0.183, 0.14), 0.718, 0, 0.221)


def layer(t, v, j):
    a = v * tau
    r = (
        0.426
        - 0.024 * j
        - 0.183 * t
        + 0.021 * sin(23 * a + t * 4)
        + 0.015 * cos(7 * a - 6 * t)
    )
    z = (
        0.248
        + 0.088 * j
        + (0.812 - 0.074 * j) * t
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
        p((r + 0.047 + f) * sin(a), o + (d + 0.047 + f) * cos(a), z),
        mix("Root", "Chest", ease(t * 1.927)),
        (v, t),
    )


grid(39, 68, gown, night)
arc([chest + 0.198 * Z, head - 0.086 * Z, head], 0.104, body, skin, 18, 17)
linen = patina("Pressed flax", (0.394, 0.295, 0.192), 0.834, 0, 0.34)
twill = patina("Woven shroud", (0.343, 0.259, 0.168), 0.731, 0, 0.115)
cross = patina("Cochineal", (0.247, 0.018, 0.009), 0.631)
for j in range(2):
    grid(37, 137, lambda t, v: layer(t, v, j), night)
    for i in range(2):
        grid(2, 137, lambda t, v: layer(0.017 + 0.026 * i + 0.011 * t, v, j), twill)


def slip(t, v):
    a = (v - 0.5) * (2.31 - 1.37 * t)
    if t < 0.59:
        u, w, _ = layer(0.106 + t * 1.51, a / tau, 0)
    else:
        u, w, _ = gown((t - 0.59) * 2.371, a / tau)
    return u + p(0.033 * sin(a), 0.039 * cos(a), 0.013 * cos(v * 12)), w, (t, v)


grid(79, 37, slip, linen)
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

    grid(24, 21, pocket, twill)
    grid(2, 21, lambda t, v: pocket(0.946 + 0.046 * t, v), linen)
for i in range(4):
    ring(
        p(0, 0.019, 0.981 + 0.025 * i),
        0.278 * X,
        0.262 * Y + 0.031 * sin(i) * Z,
        0.021,
        waist,
        twill,
        51,
        8,
    )
for s in sides:
    arc(
        [
            p(0, 0.296, 1.019),
            p(0.113 * s, 0.321, 1.054),
            p(0.106 * s, 0.335, 0.986),
            p(0, 0.291, 1.016),
            p(0.058 * s, 0.357, 0.848),
            p(0.081 * s, 0.403, 0.531 + 0.078 * s),
        ],
        0.019,
        waist,
        linen,
        36,
        12,
    )
w = group("Scoop")
u = p(0.164, 0.347, 0.838)
arc([u - 0.208 * Z, u, u + 0.044 * X + 0.071 * Z], 0.017, w, hide)
egg(u + p(0.042, 0, 0.083), 0.049, 0.021, 0.076, w, bright)
egg(u + p(0.042, 0.013, 0.084), 0.041, 0.013, 0.067, w, steel)
egg(p(-0.161, 0.361, 0.786), 0.069, 0.074, 0.128, waist, twill)
ring(p(-0.161, 0.361, 0.857), 0.06 * X, 0.062 * Y, 0.012, waist, strap)
for s in sides:
    arc(
        [
            p(0.118 * s, 0.265, 1.408),
            p(0.166 * s, 0.163, 1.544),
            p(0.147 * s, 0.008, 1.598),
            p(0.171 * s, -0.152, 1.362),
            p(0.099 * s, -0.179, 1.04),
        ],
        0.044,
        body,
        linen,
        29,
        12,
    )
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
    arc([a, k], lambda t: 0.088 + 0.021 * sin(17 * t), arm, night, 24, 15)
    egg(a, 0.09, 0.094, 0.078, arm, night)
    egg(k, 0.079, 0.086, 0.091, arm, night)
    arc([k, b], lambda t: 0.048 + 0.017 * sin(t * 4), low, skin, 16, 13)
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
    if s < 0:
        for i in range(4):
            a = b + p(0.024 - 0.018 * i, 0.024, 0.027)
            arc(
                [
                    a,
                    a + p(0, 0.045, 0.012),
                    a + p(0, 0.076, 0.005),
                    a + p(0, 0.08, -0.039),
                    a + p(0, 0.055, -0.048),
                ],
                0.012,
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
                0.011,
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
ink = patina("Gall", (0.041, 0.019, 0.008), 0.849)
dust = patina("Bakery flour", (0.662, 0.551, 0.382), 0.921, 0, 0.108, glow=0.119)
w = group("Ledger")
post(book - 0.054 * Z, book + 0.237 * Z, 0.022, w, hide, 18)
for s in sides:

    def page(t, v, y=0):
        return (
            book
            + p(
                0.192 * t * s,
                -0.093 * t + 0.013 * sin(pi * t) + y,
                0.278 * v - 0.049 + 0.019 * t,
            ),
            w,
            (t, v),
        )

    grid(21, 7, lambda t, v: page(t, v, 0.012), hide)
    for i in range(9):
        grid(
            17,
            9,
            lambda t, v: page(0.98 * t, 0.021 + 0.956 * v, 0.007 - i * 0.0026),
            twill if i % 2 else linen,
        )
    for i in range(18):
        a = page(0.084, 0.113 + i * 0.047, -0.016)[0]
        for j in range(4):
            u = a + p(0.037 * j * s, -0.019 * j, 0.003 * j)
            post(u, u + p(0.026 * s, -0.014, 0.002), 0.0009, w, ink, 4)
w = group("Leaf")
grid(18, 8, lambda t, v: page(0.914 * t, 0.031 + 0.93 * v, -0.022), twill)
w = group("Hoop")
ring(grip - 0.027 * Z, 0.034 * X, 0.042 * Z, 0.005, w, brass)
post(grip - 0.068 * Z, bar, 0.008, w, brass)
for i in range(4):
    u = bar + (0.011 + 0.018 * i) * Z
    egg(u, 0.016, 0.016, 0.01, w, brass)
w = group("Balance")
for s in sides:
    u = bar + 0.166 * s * X
    arc([bar, bar + 0.062 * s * X + 0.012 * Z, u - 0.026 * s * X, u], 0.009, w, brass)
    ring(u, 0.016 * X, 0.016 * Z, 0.004, w, brass)
    w0 = group(f"Pan.{s}")
    o = u - 0.294 * Z
    for j in range(3):
        a = tau * j / 3
        v = o + p(0.118 * sin(a), 0.118 * cos(a), 0)
        post(u, v, 0.0019, w0, brass, 5)
        for k in range(16):
            ring(
                u.lerp(v, k / 16),
                0.005 * (X if k % 2 else Y),
                0.009 * Z,
                0.0016,
                w0,
                brass,
                10,
                4,
            )
    ring(o, 0.119 * X, 0.119 * Y, 0.005, w0, brass, 38)

    def pan(t, v):
        r = 0.119 * t
        return (
            o + p(r * sin(v * tau), r * cos(v * tau), -0.046 * (1 - t**2)),
            w0,
            (t, v),
        )

    grid(14, 41, pan, brass)
    if s > 0:
        ring(o - 0.022 * Z, 0.038 * X, 0.038 * Y + 0.019 * Z, 0.007, w0, brass)
        ring(o - 0.018 * Z, 0.036 * X, 0.036 * Y + 0.019 * Z, 0.002, w0, bright)
    else:
        post(o - 0.014 * Z, o + 0.073 * Z, 0.111, w0, dust, 39, 0.013)
        for i in range(133):
            a = rf(0, tau)
            r = rf(0.011, 0.101)
            bead(
                o + p(r * sin(a), r * cos(a), 0.08 - 0.86 * r),
                rf(0.002, 0.009),
                w0,
                dust,
            )
for i in range(9):
    u = rig.data.bones[f"Dust.{i}"].head_local
    w = group(f"Dust.{i}")
    for j in range(71):
        bead(
            u + p(rf(-0.091, 0.091), rf(-0.142, 0.147), rf(-0.101, 0.088)),
            rf(0.002, 0.014),
            w,
            dust,
        )
h.finish("An ounce for every name")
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
    rot = Q(Z, 0.084 * sin(q) + +0.334 * pour - 0.293 * count + 0.171 * recoil) @ Q(
        X, 0.239 * pour - 0.14 * win + 0.339 * fall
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
        if s > 0:
            key(
                "Plait",
                Q(X, 0.112 * sin(q + s) - 0.04 - 0.143 * pour)
                @ Q(Y, 0.096 * cos(2 * q + s)),
            )
    key("Scoop", Q(X, 0.094 * cos(q) - 0.33 * pour) @ Q(Y, 0.187 * sin(2 * q)))
    key("Scarf", Q(X, 0.192 * cos(q) + 0.432 * pour) @ Q(Y, 0.223 * sin(q)))
    key("End", Q(Y, 0.271 * sin(q - 1) + 0.411 * count))
    for s, (a, k, b) in arms.items():
        if s < 0:
            delta = p(
                0.037 * sin(q) + 0.177 * pour,
                -0.122 * count + 0.286 * pour,
                0.013 * cos(q)
                + 0.179 * count
                - 0.204 * pour
                + 0.209 * win
                - 0.283 * fall,
            )
            hand = Q(Y, 0.063 * sin(q) + 0.125 * count) @ Q(X, 0.054 * sin(q))
        else:
            delta = p(
                0.038 * sin(q) - 0.087 * count,
                0.032 * cos(q) - 0.105 * pour,
                0.037 * sin(q) + 0.093 * count - 0.084 * fall,
            )
            hand = Q(Z, 0.093 * cos(q) + 0.088 * count) @ Q(
                X, -0.55 - 0.17 * win + 0.314 * fall
            )
        dest = b + delta
        origin = chest + rot @ (a - chest)
        top, low, extra = solve(a, k, b, origin, dest, s * X - 0.62 * Z + 0.066 * Y)
        key(f"Arm.{s}", rot.inverted() @ top, rot.inverted() @ extra)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", hand, delta)
    key("Leaf", Q(Z, 0.227 + 0.119 * sin(2 * q) + 1.897 * count + 1.729 * win))
    tilt = 0.119 * cos(2 * q) - 0.336 * count + -0.76 * pour + 0.267 * win
    key("Balance", Q(Y, tilt))
    for s in sides:
        key(
            f"Pan.{s}",
            Q(Y, -tilt + 0.109 * sin(q + s) - 0.134 * pour)
            @ Q(X, 0.153 * cos(q) + 0.787 * pour),
        )
    for i in range(9):
        peak = 0.476 + 0.009 * i
        r = beat("Attack", peak - 0.193, peak, peak + 0.006, peak + 0.162)
        life = beat("Attack", peak - 0.204, peak - 0.089, peak + 0.005, peak + 0.061)
        key(
            f"Dust.{i}",
            Q(X, r * 3) @ Q(Z, sin(q + i)),
            p(
                0.208 + r * (0.388 + 0.269 * sin(i * 2.4)),
                0.41 + r * (1.126 + 0.226 * (i == 4)),
                0.063 + r * (0.27 * cos(i) - 0.208) + 0.184 * sin(pi * r),
            ),
        )
        f = rig.pose.bones[f"Dust.{i}"]
        f.scale = (0.001 + life,) * 3
        f.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
