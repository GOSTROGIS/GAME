"""Dravik Soot • The Rivet Hospice. Blender 4.3 -- dravik_soot/model.glb.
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
rng = random.Random(17326)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Dravik Soot", bpy.data.armatures.new("Rivet Hospice")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = V((0, 0.04, 1.032))
chest = V((0, 0.016, 1.224))
head = V((-0.038, -0.202, 1.999))
jaw = head + V((0, -0.043, -0.083))
tank = V((-0.089, 0.297, 1.659))
grate = V((0.016, -0.327, 1.469))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.208 * Z, "Chest")
joint("Jaw", jaw, jaw + 0.147 * F - 0.106 * Z, "Head")
joint("Boiler", tank, tank + 0.34 * Z, "Chest")
joint("Regulator", grate, grate + 0.149 * F, "Chest")
for i in range(3):
    p = tank + V((0.082 * i - 0.101, 0.116, 0.429))
    joint(f"Vent.{i}", p, p + 0.119 * Z, "Boiler")
legs = {}
arms = {}
for s in sides:
    a = V((s * 0.166, 0.019, 1.056))
    k = V((s * 0.227, -0.063 + s * 0.067, 0.566))
    b = V((s * 0.294, 0.035 + s * 0.137, 0.139))
    legs[s] = (a, k, b)
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b - 0.211 * Y, f"Shin.{s}")
    joint(
        f"Apron.{s}", chest + 0.146 * s * X, chest - 0.587 * Z + 0.196 * s * X, "Root"
    )
    a = V((s * (0.411 if s > 0 else 0.363), -0.048, 1.784 if s > 0 else 1.681))
    k = V((s * (0.623 if s > 0 else 0.484), 0.006, 1.367 if s > 0 else 1.308))
    b = V((0.692, -0.379, 1.043)) if s > 0 else V((-0.512, -0.483, 1.172))
    arms[s] = (a, k, b)
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.116 * F, "Root")
    p = head + V((0.052 * s, -0.153, 0.014))
    joint(f"Lens.{s}", p, p + 0.059 * F, "Head")
hand = arms[-1][2]
handle = hand + F * 0.104
fist = arms[1][2] + F * 0.125
joint("Wrench", handle, handle + 0.428 * Z, "Hand.-1")
joint("Ram", fist, fist + 0.148 * F, "Hand.1")
joint("Piston", arms[1][1], arms[1][2], "Forearm.1")
for i in range(4):
    p = fist + (i - 1.5) * 0.068 * Z
    joint(f"Digit.{i}", p, p + 0.109 * F, "Ram")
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
        sz = 384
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


# The right parietal bone is compressed beneath the rivet cap. The
# opposite zygoma has healed proud of the jaw after an old fracture.
def gauss(x, y, w, h):
    return exp(-((x / w) ** 2) - (y / h) ** 2)


def brow(x, z):
    f = 0.011 * gauss(x + 0.09, z + 0.041, 0.037, 0.036)
    f -= 0.028 * gauss(x - 0.089, z + 0.044, 0.038, 0.033)
    f += 0.019 * gauss(abs(x) - 0.063, z - 0.018, 0.031, 0.025)
    f -= 0.024 * gauss(abs(x) - 0.056, z - 0.051, 0.067, 0.024)
    f -= 0.039 * gauss(x + 0.009, z + 0.009, 0.02, 0.048)
    f -= 0.049 * gauss(x - 0.003, z + 0.054, 0.026, 0.019)
    f -= 0.023 * gauss(abs(x) - 0.022, z + 0.062, 0.018, 0.018)
    f -= 0.016 * gauss(x, z + 0.098, 0.066, 0.028)
    f += 0.007 * gauss(abs(x) - 0.054 + 0.38 * (z + 0.091), z + 0.09, 0.004, 0.038)
    f += 0.006 * gauss(x - 0.029 - 0.419 * z, z - 0.086, 0.004, 0.093)
    f += 0.0031 * sin(284 * z + cos(71 * x)) * gauss(x, z - 0.097, 0.076, 0.042)
    f += (
        0.0022
        * cos(331 * z + 1.3 * cos(x * 79))
        * gauss(x + 0.076, z + 0.063, 0.05, 0.059)
    )
    return f


skullrows = [
    (-0.142, 0.024, -0.101, 0.034),
    (-0.123, 0.079, -0.049, 0.099),
    (-0.091, 0.099, -0.024, 0.118),
    (-0.05, 0.134, 0.009, 0.149),
    (-0.008, 0.138, 0.019, 0.161),
    (0.054, 0.127, 0.026, 0.157),
    (0.112, 0.124, 0.032, 0.146),
    (0.147, 0.102, 0.037, 0.117),
    (0.182, 0.051, 0.033, 0.061),
    (0.189, 0.002, 0.031, 0.002),
]


def skull(t, a):
    z, r, y, d = profile(skullrows, t)
    x = r * sin(a)
    return head + V(
        (
            x + 0.006 * sin(z * 19),
            y - d * cos(a) + brow(x, z) * ease((cos(a) - 0.04) * 2.6),
            z + 0.009 * sin(a),
        )
    )


grid(94, 93, lambda t, v: (skull(t, tau * v), mask, (t, v)), skin)
oval(head + V((0, 0.079, -0.133)), 0.157 * X, 0.179 * Y, 0.239 * Z, raw, body, 27, 18)
for s in sides:
    p = head + V((s * 0.128, 0.014, -0.036))
    oval(p, 0.037 * X, 0.026 * Y, 0.049 * Z, skin, mask)
    oval(p + 0.015 * F, 0.021 * X, 0.013 * Y, 0.036 * Z, raw, mask)
    ring(p + 0.019 * F, 0.029 * X, 0.046 * Z, 0.007, mask, skin)
    for i in range(3):
        ring(
            p + V((s * (0.003 + i * 0.008), -0.011, -0.048 + i * 0.003)),
            0.007 * X,
            0.013 * Z,
            0.0018,
            mask,
            brass,
            13,
            4,
        )
# Torn cheek, an offset metal nose bridge and old closure stitches.
nose = head + V((0.005, -0.196, -0.054))
for s in sides:
    tip = nose + V((s * 0.019, 0.012, -0.005))
    oval(tip, 0.023 * X, 0.022 * Y, 0.014 * Z, skin, mask)
    oval(
        tip + V((s * 0.002, -0.017, -0.005)),
        0.009 * X,
        0.004 * Y,
        0.005 * Z,
        pitch,
        mask,
    )
    arc(
        [
            nose + s * 0.011 * X + 0.049 * Z,
            nose + s * 0.019 * X + 0.021 * Z,
            tip + 0.015 * F,
        ],
        0.003,
        mask,
        rust,
    )
    for j in range(3):
        p = nose + V((s * 0.017, -0.002, 0.011 + 0.013 * j))
        bead(p, 0.0047, mask, brass)
    for j in range(4):
        arc(
            [
                head + V((s * 0.087, -0.113, -0.043 - 0.004 * j)),
                head + V((s * 0.108, -0.092, -0.049 - 0.008 * j)),
                head + V((s * 0.114, -0.053, -0.076 - 0.007 * j)),
            ],
            0.0026,
            mask,
            scar if j % 2 else blood,
        )
# A sunken oral cavity follows both lips as the jaw opens. The broken
# tooth line follows the displaced maxilla, right down to the brass caps.
maw = head + V((0.004, -0.151, -0.113))
void = patina("Mouth shadow", (0.0024, 0.0011, 0.0006), 0.96)


def snarl(u, upper):
    x = 2 * u - 1
    z = (
        0.015 * x
        + 0.011 * x * x
        + 0.0023 * sin(13 * u)
        + (0.018 if upper else -0.022) * (1 - 0.883 * x * x)
    )
    return maw + V((0.086 * x, 0.046 * x * x - 0.036, z))


def gum(t, v):
    p = snarl(t, True).lerp(snarl(t, False), v)
    return p + 0.013 * Y * sin(pi * v), mix("Head", "Jaw", v), (t, v)


grid(23, 9, gum, void)
oval(
    maw + V((0.004, 0.031, -0.057)), 0.092 * X, 0.057 * Y, 0.051 * Z, skin, chin, 26, 13
)
for upper in [True, False]:
    w = mask if upper else chin
    d = Z * (-1 if upper else 1)
    tube(lambda t: snarl(t, upper), 0.009, w, blood, 32, 7)

    def cheek(t, v):
        x = t * 2 - 1
        p = snarl(t, upper)
        top = maw + V((x * 0.112, 0.061 * x * x - 0.008, 0.065 if upper else -0.079))
        return p.lerp(top, v) - 0.011 * Y * sin(pi * v), w, (t, v)

    grid(28, 13, cheek, raw if not upper else skin)
    tube(lambda t: snarl(t, upper) - d * 0.007 + 0.003 * F, 0.0055, w, raw, 29, 7)
    for j in range(13):
        if j in ([2, 5, 9] if upper else [3, 5, 6]):
            continue
        u = (j + 0.5) / 13
        p = snarl(u, upper) + 0.003 * F
        length = (0.019 if upper else 0.016) * (0.619 + 0.454 * sin(pi * u)) + rf(
            -0.004, 0.004
        )
        tip = p + d * length + V((rf(-0.005, 0.005), -0.001, 0))
        post(
            p,
            tip,
            rf(0.0052, 0.007),
            w,
            brass if j in [4, 10] else enamel,
            7,
            rf(0.0022, 0.0051),
        )
        bead(p + d * 0.001, 0.0052, w, raw)
        if j in [1, 8, 12]:
            bead(tip, 0.0028, w, blood)
for s in sides:
    p = snarl(0.024 if s < 0 else 0.978, False)
    for j in range(5):
        q = p + Y * (0.008 * j) + X * s * 0.005 * j + Z * (0.009 * j)
        arc(
            [
                q + V((-0.008 * s, 0.008, -0.013)),
                q + 0.011 * s * X + 0.009 * F,
                q + V((-0.004 * s, 0.005, 0.012)),
            ],
            0.0028,
            mask,
            steel,
            6,
        )
    # The cheek is pulled up to the bottom of the ocular ring.
    arc(
        [p + 0.012 * Z, p + 0.016 * s * X + 0.026 * Z, p + 0.019 * s * X + 0.061 * Z],
        0.011,
        mask,
        raw,
        14,
    )
    arc(
        [
            p + 0.017 * Z + 0.006 * F,
            p + 0.012 * s * X + 0.036 * Z + 0.009 * F,
            p + 0.018 * s * X + 0.051 * Z,
        ],
        0.004,
        mask,
        blood,
    )
for i in range(17):
    t = (i + 0.5) / 17
    p = snarl(t, False) + Y * 0.004 - 0.018 * Z
    arc(
        [p, p - 0.018 * Z, p + Y * 0.034 - 0.061 * Z],
        lambda t: 0.00153 * (1 - t),
        chin,
        blood if i % 4 == 0 else soot,
        7,
        4,
    )
# Offset trapezoidal jaw cradle.
arc(
    [
        jaw - 0.09 * X,
        jaw + V((-0.086, -0.078, -0.082)),
        maw - 0.068 * Z,
        maw + 0.078 * X - 0.043 * Z,
        jaw + 0.108 * X,
    ],
    0.013,
    chin,
    iron,
    25,
    8,
)
for j in range(7):
    x = (j - 3) / 3
    post(
        maw + V((0.069 * x, 0.019 * x * x, -0.066 + 0.021 * x * x)),
        maw + V((0.069 * x, -0.017 + 0.019 * x * x, -0.066 + 0.021 * x * x)),
        0.011,
        chin,
        rust if j % 2 else brass,
        7,
    )
for s in sides:
    # One exposed screw-in eye is markedly larger than the socket that holds it.
    w = group(f"Lens.{s}")
    r = 0.068 if s > 0 else 0.052
    c = head + V((s * 0.067, -0.142, 0.017 if s > 0 else 0.008))
    oval(c + 0.014 * Y, 1.207 * r * X, 0.048 * Y, 1.176 * r * Z, raw, mask, 24, 13)
    post(c + 0.021 * Y, c + 0.04 * F, r * 1.089, mask, iron, 31)
    for i, m in enumerate([rust, brass, iron, steel]):
        ring(c + F * (0.008 + 0.0093 * i), X * r, Z * r, 0.008, w, m, 31, 6)
    for i in range(12):
        a = i * tau / 12
        d = X * cos(a) + Z * sin(a)
        stud(c + 0.038 * F + r * d, F, 0.0062, w, brass)
        arc(
            [
                c + 0.018 * F + 1.077 * r * d,
                c + 1.276 * r * d,
                c + 0.025 * Y + 1.318 * r * d,
            ],
            0.0024,
            mask,
            blood if i % 2 else scar,
            6,
            4,
        )
    oval(
        c + 0.046 * F,
        0.945 * r * X,
        0.036 * F,
        0.945 * r * Z,
        glass if s > 0 else teal,
        w,
        27,
        14,
    )
    p = c + 0.081 * F
    ring(
        p - 0.003 * F,
        0.462 * r * X,
        0.462 * r * Z,
        0.0035,
        w,
        fire if s > 0 else bright,
    )
    for j in range(6):
        a = j * tau / 6
        arc(
            [
                p + r * 0.364 * (cos(a) * X + sin(a) * Z),
                p + r * 0.143 * (cos(a + 0.6) * X + sin(a + 0.6) * Z),
            ],
            0.003,
            w,
            brass,
            5,
        )
    oval(p + 0.002 * F, 0.015 * X, 0.007 * F, 0.019 * Z, pitch, w)
    oval(p + 0.009 * F, 0.004 * X, 0.002 * F, 0.012 * Z, sun, w)
    bead(p + 0.011 * F + 0.009 * Z - 0.005 * X, 0.003, w, enamel)
    if s < 0:
        for d in [-1, 1]:
            arc(
                [
                    p - 0.019 * X + 0.006 * Z,
                    p - 0.024 * X + 0.021 * d * Z,
                    p - 0.04 * X + 0.025 * d * Z - 0.013 * F,
                ],
                0.0011,
                w,
                bright,
            )
# Cracked scalp, copper staples and a circle of failed drill holes.
for s in sides:
    line = [
        skull(0.383 + 0.438 * i / 11, s * (0.752 + 0.071 * sin(i * 1.6)))
        for i in range(12)
    ]
    arc(line, 0.0059, mask, raw, 26)
    arc([p + s * 0.003 * X + 0.005 * F for p in line], 0.0024, mask, blood, 26)
    for i, p in enumerate(line):
        arc(
            [p - 0.01 * X, p + 0.011 * F + 0.007 * s * X, p + 0.014 * X],
            0.0021,
            mask,
            brass if i % 3 else steel,
            8,
            5,
        )
for i in range(13):
    t = 0.68 + 0.017 * i
    p = skull(t, -1.224)
    ring(p - 0.004 * X, 0.009 * Y, 0.006 * Z, 0.0022, mask, raw, 14, 4)
    oval(p - 0.004 * X, 0.003 * X, 0.007 * Y, 0.004 * Z, pitch, mask)


def plate(t, u):
    return (
        skull(0.643 + 0.23 * t, 0.307 + u * 1.43 + 0.137 * sin(t * 4))
        + 0.003 * Z
        + 0.003 * X
        + 0.001 * F
    )


grid(16, 20, lambda t, u: (plate(t, u), mask, (t, u)), iron)
for j in [0, 1]:
    tube(lambda t: plate(j, t), 0.005, mask, rust, 22)
    tube(lambda t: plate(t, j), 0.005, mask, rust, 19)
    for i in range(7):
        stud(plate(j, (i + 0.5) / 7), Z, 0.007, mask)
# Coarse hairs grow in islands beyond the metal.
for i in range(169):
    a = rf(1.945, 5.356)
    t = rf(0.584, 0.908)
    p = skull(t, a)
    d = rf(0.023, 0.09) * Y + 0.01 * sin(a) * X + Z * rf(0.021, 0.078)
    arc(
        [p, p + 0.004 * X + 0.407 * d, p + 0.721 * d + rf(0.001, 0.013) * Z, p + d],
        lambda u: 0.0037 * (1 - u) + 0.0001,
        mask,
        soot if i % 5 else steel,
        7,
        4,
    )

# A broken lens, crooked bridge and fluted brass hoods.
for s in sides:
    w = group(f"Lens.{s}")
    r = 0.068 if s > 0 else 0.052
    c = head + V((s * 0.067, -0.142, 0.017 if s > 0 else 0.008))

    def guard(t, v):
        phi = (t * 1.044 - 0.031) * pi
        d = X * cos(phi) + Z * sin(phi)
        slant = 0.014 * s * cos(phi)
        return (
            c
            + d * r * (1.08 - 0.062 * v)
            + F * (0.006 + v * 0.056)
            + Z * (slant - 0.014 * v),
            w,
            (t, v),
        )

    grid(33, 8, guard, iron)
    for i in range(2):
        tube(lambda t: guard(t, i)[0], 0.0049, w, rust if i else steel, 29, 5)
    for k in range(6):
        p = guard(0.071 + k * 0.163, 0.756)[0]
        stud(p, F, 0.0044, w, brass)
    for k in range(17):
        a = tau * k / 17
        d = X * cos(a) + Z * sin(a)
        q = c + F * 0.079 + d * r * 0.513
        arc(
            [q, q + d * r * 0.136 - F * 0.004],
            0.0013,
            w,
            brass if s < 0 else steel,
            3,
            4,
        )
    for a in [1.92, 2.88, 4.19] if s < 0 else [0.71, 1.028]:
        pts = []
        for i in range(6):
            b = a + 0.127 * sin(4 * i)
            v = 0.27 + 0.123 * i
            pts.append(
                c
                + r * v * (X * cos(b) + Z * sin(b))
                + F * (0.048 + 0.037 * sqrt(max(0, 1 - (v / 0.961) ** 2)))
            )
        arc(pts, 0.0017, w, pitch if s < 0 else steel, 12, 4)
arc(
    [nose - 0.019 * X, nose + 0.063 * Z + 0.013 * F, nose + 0.02 * X],
    0.004,
    mask,
    steel,
    21,
)
for i in range(6):
    p = head + V((-0.027 + 0.007 * i, -0.145 + 0.004 * i, 0.069 + 0.011 * i))
    arc(
        [p - 0.009 * X, p + 0.004 * F, p + 0.013 * X - 0.005 * Z],
        0.0024,
        mask,
        brass,
        9,
        4,
    )
# The leather gorget hides the graft under his jaw.
for i in range(3):
    ring(
        V((-0.029, -0.092, 1.764 + 0.034 * i)),
        (0.241 - 0.014 * i) * X,
        (0.258 - 0.017 * i) * Y,
        0.025,
        body,
        strap if i != 1 else hide,
        30,
    )
for s in sides:
    p = V((s * 0.116, -0.331, 1.764))
    arc(
        [p, p + s * 0.057 * X - 0.026 * Z, p + 0.077 * s * X - 0.066 * Z],
        0.019,
        body,
        rust,
    )
    stud(p, F, 0.016, body)


# Barrel torso in overlapping irregular leather and an iron breast gate.
def trunk(t, a, pad=0):
    x, d, z, skew = profile(
        [
            (0.276, 0.222, 0.94, 0.025),
            (0.312, 0.246, 1.107, 0.018),
            (0.278, 0.237, 1.217, 0.002),
            (0.331, 0.302, 1.416, -0.021),
            (0.381, 0.292, 1.597, -0.032),
            (0.392, 0.266, 1.704, -0.041),
            (0.297, 0.207, 1.829, -0.061),
            (0.132, 0.107, 1.899, -0.091),
        ],
        t,
    )
    z += 0.063 * sin(a) * t
    ripple = 0.011 * cos(19 * a + 6 * t) + 0.009 * sin(9 * a - 5 * t)
    return V(((x + ripple + pad) * sin(a), -(d + ripple + pad) * cos(a) + skew, z))


def tw(t):
    return mix("Root", "Chest", ease((t - 0.178) / 0.286))


grid(41, 77, lambda u, v: (trunk(u, tau * v), tw(u), (v, u)), wool)
for s in sides:
    w = group(f"Apron.{s}")

    def bib(t, v):
        a = s * (0.034 + (1.563 + 0.327 * t) * v)
        r = 0.326 + 0.137 * (1 - t) ** 1.486 + 0.019 * sin(13 * a + t * 7)
        return V(
            (
                r * sin(a),
                -(r - 0.031) * cos(a) - 0.033,
                0.448 + 0.788 * t + (0.044 * sin(8 * a) + s * 0.068) * (1 - t),
            )
        )

    def apronweight(t):
        return mix(f"Apron.{s}", "Root", ease((t - 0.53) * 2.21))

    grid(27, 34, lambda u, v: (bib(u, v), apronweight(u), (v, u)), hide, s < 0)
    for u in [0.016, 0.487, 0.821]:
        tube(lambda t: bib(u, t), 0.009, apronweight(u), strap, 36)
    for j in range(9):
        t = 0.048 + j * 0.102
        p = bib(t, 0.041)
        stud(p, F, 0.008, apronweight(t))
    for j in range(32):
        a = rf(0.079, 0.58)
        v = rf(0.091, 0.483)
        tube(
            lambda t: bib(a + t * 0.093, v + 0.018 * sin(t * 6 + j)) + 0.005 * F,
            lambda t: 0.003 * sin(pi * t),
            apronweight(a),
            blood,
            8,
            4,
        )
    for i in range(2):
        v = 0.014 + i * 0.913
        tube(lambda t: bib(t, v), 0.008, apronweight, strap, 33)
        for j in range(23):
            t = 0.049 + j * 0.038
            arc(
                [bib(t, v - 0.009), bib(t, v) + 0.009 * F, bib(t + 0.017, v + 0.027)],
                0.0021,
                apronweight(t),
                enamel,
                5,
                4,
            )
    for j in range(9):
        u = 0.176 + 0.032 * j
        v = 0.316 + 0.043 * sin(17 * u)
        p = bib(u, v)
        arc(
            [bib(u, v - 0.039), p + 0.016 * F, bib(u + 0.032, v + 0.041)],
            0.003,
            apronweight(u),
            brass,
            6,
            4,
        )

    def yoke(u, v):
        return path(
            [
                V((s * 0.162, -0.207, 1.197)),
                V((s * 0.239, -0.282, 1.495)),
                V((s * 0.268, -0.271, 1.702 + 0.041 * s)),
                V((s * 0.25, -0.097, 1.896 + 0.051 * s)),
                V((s * 0.243, 0.162, 1.743)),
                V((s * 0.174, 0.253, 1.292)),
            ],
            u,
        ) + v * (X + 0.021 * Z)

    grid(44, 7, lambda t, v: (yoke(t, 0.089 * (v - 0.5)), body, (t, v)), hide)
    for i in [-1, 1]:
        tube(lambda t: yoke(t, i * 0.044), 0.007, body, strap, 39)
    for i in range(9):
        p = yoke(0.058 + 0.056 * i, 0.019)
        stud(p, F, 0.012, body, brass)
    for j in range(4):
        p = V((s * 0.207, -0.256, 1.374 + 0.083 * j))
        q = V((s * 0.321, -0.087, 1.363 + 0.099 * j))
        arc(
            [p, p.lerp(q, 0.511) + s * 0.06 * X + 0.043 * F, q],
            0.024,
            body,
            iron,
            14,
            8,
        )
        stud(p, F, 0.018, body)
for i in range(2):
    t = 0.212 + i * 0.071
    tube(lambda u: trunk(t, u * tau, 0.021), 0.039, waist, strap, 65, 9)
    for j in range(16):
        a = j * tau / 16
        d = X * sin(a) + F * cos(a)
        stud(trunk(t, a, 0.056), d, 0.012, waist, rust if j % 3 else brass)
# Distinct vented hearth and a spinning brass dial.
flange(grate, F, 0.173, 0.059, body)
post(grate + 0.056 * F, grate + 0.076 * F, 0.129, body, pitch, 27)
for j in range(7):
    p = grate + 0.079 * F + (j - 3) * 0.028 * X
    d = 0.093 * sqrt(1 - ((j - 3) / 4) ** 2) * Z
    arc([p - d, p + d], 0.009, body, fire, 4, 5)
ring(grate + 0.09 * F, 0.111 * X, 0.111 * Z, 0.008, group("Regulator"), brass)
for i in range(5):
    a = i * tau / 5
    arc(
        [grate + 0.094 * F, grate + 0.095 * F + 0.114 * (cos(a) * X + sin(a) * Z)],
        0.01,
        group("Regulator"),
        steel,
    )
stud(grate + 0.098 * F, F, 0.033, group("Regulator"), brass)
for s in sides:
    a, k, b = legs[s]
    high = group(f"Thigh.{s}")
    low = group(f"Shin.{s}")
    shoe = group(f"Foot.{s}")
    arc(
        [a + 0.069 * Z, a, k + 0.126 * Z, k],
        lambda t: 0.121 + 0.047 * sin(pi * t),
        high,
        wool,
        23,
        14,
    )
    oval(k, 0.131 * X, 0.143 * Y, 0.144 * Z, iron, low, 18, 11)
    flange(k + 0.117 * F, F, 0.105, 0.041, low, steel)
    arc([k, b], lambda t: 0.123 - 0.046 * t, low, hide, 14, 12)
    for j in range(6):
        t = 0.082 + 0.148 * j
        r = 0.122 - 0.044 * t
        ring(k.lerp(b, t), X * r, Y * r, 0.016, low, iron if j % 3 else rust, 17, 6)
        stud(k.lerp(b, t) + r * F, F, 0.018, low)

    def boot(u, v):
        t = v * tau
        z, x, d, f = profile(
            [
                (0.011, 0.117, 0.196, 0.082),
                (0.024, 0.131, 0.239, 0.082),
                (0.078, 0.133, 0.238, 0.091),
                (0.113, 0.121, 0.219, 0.083),
                (0.159, 0.106, 0.137, 0.036),
                (0.239, 0.092, 0.103, 0),
            ],
            u,
        )
        return V((b.x + x * sin(t), b.y - f - d * cos(t), max(0.006, z)))

    grid(15, 29, lambda u, v: (boot(u, v), shoe, (u, v)), iron)
    for i in [0.143, 0.314, 0.646]:
        tube(lambda v: boot(i, v), 0.009, shoe, steel if i == 0.646 else strap, 31)
    oval(
        V((b.x, b.y - 0.085, 0.017)),
        0.124 * X,
        0.222 * Y,
        0.0168 * Z,
        strap,
        shoe,
        27,
        8,
    )
    for j in range(7):
        t = (j - 3) * 0.063
        stud(boot(0.517, t), F, 0.01, shoe, rust)
# Firebox on the back, supported by a pair of bent brackets.
boiler = group("Boiler")
post(tank - 0.326 * Z, tank + 0.281 * Z, 0.223, boiler, iron, 37)
for i in range(5):
    p = tank + (-0.314 + i * 0.146) * Z
    ring(p, 0.226 * X, 0.226 * Y, 0.026, boiler, rust if i in (1, 3) else steel)
    for j in range(11):
        a = (j - 5) * 0.317
        d = X * sin(a) + Y * cos(a)
        stud(p + 0.247 * d, d, 0.011, boiler)
for j in range(9):
    a = (j - 4) * 0.229
    d = Y * cos(a) + X * sin(a)
    arc(
        [tank + 0.224 * d - 0.245 * Z, tank + 0.224 * d + 0.221 * Z],
        0.009,
        boiler,
        fire if j % 2 else rust,
    )
flange(tank + 0.226 * Y, Y, 0.149, 0.053, boiler, brass)
post(tank + 0.277 * Y, tank + 0.292 * Y, 0.104, boiler, pitch, 27)
for j in range(10):
    a = j * tau / 10
    d = X * cos(a) + Z * sin(a)
    post(
        tank + 0.296 * Y + d * 0.063,
        tank + 0.296 * Y + d * 0.095,
        0.005,
        boiler,
        enamel,
        6,
    )
arc([tank + 0.299 * Y, tank + 0.299 * Y + 0.053 * X + 0.048 * Z], 0.006, boiler, fire)
for j in range(3):
    p = tank + V((0.082 * j - 0.101, 0.116, 0.429))
    d = (Z + X * (j - 1) * 0.198).normalized()
    q = p + d * (0.173 - 0.044 * j)
    post(p - 0.197 * Z, q, 0.049, boiler, rust if j == 1 else iron, 16)
    post(q, q + 0.039 * d, 0.071, boiler, brass, 17)
    post(q + 0.039 * d, q + 0.041 * d, 0.051, boiler, pitch, 17)
    disk = group(f"Vent.{j}")
    for i in range(9):
        a = tau * i / 9
        u = X * cos(a) + Y * sin(a)
        post(
            q + 0.042 * d + 0.037 * u, q + 0.073 * d + 0.057 * u, 0.009, disk, steel, 6
        )
    ring(q + 0.049 * d, X * 0.035, Y * 0.035, 0.005, disk, fire, 19)
for s in sides:
    for j in range(3):
        start = tank + V((s * 0.134, 0.011, 0.189 - 0.063 * j))
        stop = V((s * (0.342 + 0.013 * j), -0.17, 1.743 - 0.073 * j))
        pts = [
            start,
            start + 0.119 * s * X + 0.129 * Z,
            stop + 0.036 * s * X + 0.193 * Z,
            stop,
        ]
        arc(pts, 0.024, body, iron if j % 2 else rust, 25, 9)
        for i in range(8):
            t = 0.12 + i * 0.096
            post(
                path(pts, t),
                path(pts, t + 0.014),
                0.027,
                body,
                brass if i % 3 else steel,
                10,
            )


# Cast surgery tags, scorched buckles and two draped chains identify
# the Rivet Hospice even with the boiler turned away from the camera.
def chain(pts, w, count):
    for i in range(count):
        t = (i + 0.5) / count
        p = path(pts, t)
        d = path(pts, (i + 1) / count) - path(pts, i / count)
        axis = d.normalized()
        u = axis.cross(F).normalized()
        v = axis.cross(u)
        ring(
            p,
            0.858 * d,
            (v if i % 2 == 0 else u) * 0.014,
            0.0041,
            w,
            brass if i % 7 == 0 else steel,
            13,
            5,
        )


chain(
    [
        V((-0.249, -0.292, 1.621)),
        V((-0.173, -0.355, 1.571)),
        V((-0.084, -0.406, 1.621)),
        V((0.044, -0.391, 1.572)),
        V((0.201, -0.306, 1.644)),
    ],
    body,
    23,
)
chain(
    [
        V((-0.188, -0.244, 1.201)),
        V((-0.133, -0.334, 1.062)),
        V((0.043, -0.358, 0.977)),
        V((0.246, -0.222, 1.153)),
    ],
    waist,
    27,
)
for i in range(3):
    p = V((-0.239 + 0.027 * i, -0.237 - 0.019 * i, 1.132 - 0.046 * sin(i)))
    ring(p + 0.024 * Z, 0.019 * X, 0.043 * Z, 0.004, waist, steel)
    post(p - 0.044 * Z, p - 0.087 * Z, 0.019, waist, brass, 9)
    for j in range(2):
        ring(
            p - Z * (0.046 + j * 0.027),
            0.022 * X,
            0.022 * Y,
            0.003,
            waist,
            steel,
            14,
            4,
        )
for s in sides:
    for i in range(9):
        p = V((s * 0.132, -0.266 + 0.023 * abs(i - 4), 1.161 + (i - 4) * 0.013))
        arc([p, p + X * s * 0.029 + 0.03 * Y], 0.007, waist, rust)
    a, k, b = legs[s]
    w = group(f"Shin.{s}")
    p = b + 0.088 * F + 0.067 * Z
    post(p, p - 0.043 * Y + 0.214 * Z, 0.037, w, iron, 9)
    for j in range(4):
        stud(p + Z * (0.069 * j) + 0.019 * F, F, 0.012, w, brass)
    for i in range(5):
        t = 0.132 + 0.164 * i
        q = b.lerp(k, t) + 0.065 * Z
        for j in range(2):
            arc(
                [
                    q + X * 0.086 + F * 0.051,
                    q + F * 0.126 + Z * 0.032 * j,
                    q - X * 0.093 + F * 0.059 + Z * 0.04 * j,
                ],
                0.005,
                w,
                strap,
                9,
            )
    # Rear trouser straps descend beneath the boiler to reinforced kneecaps.
    w = group(f"Thigh.{s}")
    arc(
        [a + 0.123 * Y, a.lerp(k, 0.366) + 0.168 * Y, k + 0.106 * Y], 0.023, w, hide, 17
    )
    for j in range(3):
        q = a.lerp(k, 0.371 + 0.134 * j)
        ring(q, 0.167 * X, 0.179 * Y, 0.017, w, strap, 23)
        stud(q + 0.191 * Y, Y, 0.013, w)
# Frayed suture line across the rough flesh of the graft.
a, k, b = arms[1]
for j in range(16):
    t = 0.186 + j * 0.038
    p = a.lerp(k, t) + V((0.046, 0.063, -0.018))
    n = (X * cos(t * 6.4) + F * sin(t * 6.4)).normalized()
    q = a.lerp(k, t) + 0.172 * n
    arc(
        [q - 0.014 * Z, q + 0.009 * n, q + 0.038 * Z],
        0.0041,
        group("Arm.1"),
        scar if j % 2 else blood,
        5,
        5,
    )
for j in range(4):
    p = V((0.227, -0.204, 1.756 - 0.026 * j))
    arc(
        [p, p + V((0.096, -0.012, 0.096)), p + V((0.156, 0.036, 0.051))],
        0.014,
        body,
        iron,
    )
# The left shoulder still wears a hospital sleeve. The elbow falls into
# an oversized channel of metal, split sutures and hanging feed lines.
for s in sides:
    a, k, b = arms[s]
    upper = group(f"Arm.{s}")
    lower = group(f"Forearm.{s}")
    d = (k - a).normalized()
    u = d.cross(F).normalized()
    v = d.cross(u)
    arc(
        [a + 0.044 * Z, a.lerp(k, 0.449), k],
        lambda t: 0.141 + 0.043 * sin(pi * t),
        upper,
        raw if s > 0 else hide,
        19,
        13,
    )
    oval(a, 0.184 * X, 0.197 * Y, 0.169 * Z, iron if s > 0 else wool, upper, 19, 13)
    for j in range(4):
        p = a.lerp(k, 0.179 + 0.15 * j)
        r = 0.178 + 0.014 * sin(j)
        ring(p, r * u, r * v, 0.017, upper, strap if s < 0 else rust, 23)
        for i in range(6):
            t = tau * i / 6
            n = u * cos(t) + v * sin(t)
            stud(p + n * (r + 0.012), n, 0.012, upper)
    if s < 0:
        for j in range(3):
            p = a - 0.056 * j * Z
            oval(
                p,
                0.214 * X,
                0.219 * Y,
                0.111 * Z,
                iron if j == 0 else rust,
                upper,
                18,
                10,
            )
            ring(p, 0.211 * X, 0.214 * Y, 0.011, upper, steel)
    else:
        flange(a + 0.147 * X, X, 0.195, 0.091, upper)
        post(a + 0.233 * X, a + 0.252 * X, 0.127, upper, rust, 23)
        ring(a + 0.25 * X, 0.104 * Y, 0.104 * Z, 0.011, upper, fire)
        for i in range(7):
            j = i / 6
            p = a.lerp(k, 0.383 + 0.094 * j) + F * 0.163 + 0.096 * (2 * j - 1) * X
            arc(
                [p + 0.051 * Z, p + 0.046 * F, p - 0.061 * Z],
                0.005,
                upper,
                brass if i % 3 else steel,
            )
            arc(
                [p - 0.077 * Z, p - 0.134 * Z + 0.01 * F, p - 0.177 * Z],
                lambda t: 0.009 * (1 - t),
                upper,
                blood,
            )
    flange(k + s * 0.126 * X, X * s, 0.137, 0.054, lower, rust)
    stud(k + s * 0.186 * X, s * X, 0.041, lower)
    if s < 0:
        arc([k, b], lambda t: 0.136 - 0.046 * t, lower, hide, 19, 12)
        for j in range(6):
            p = k.lerp(b, 0.172 + 0.153 * j)
            post(
                p,
                p + (b - k) * 0.061,
                0.142 - 0.007 * j,
                lower,
                iron if j % 2 else rust,
                17,
            )
        continue
    post(k, b, 0.106, lower, iron, 17)
    d = (b - k).normalized()
    v = d.cross(X)
    u = v.cross(d)
    for i in range(5):
        angle = tau * i / 5
        n = 0.141 * (u * cos(angle) + v * sin(angle))
        post(
            k + 0.087 * d + n,
            b - 0.139 * d + n,
            0.047,
            lower,
            rust if i % 2 else iron,
            13,
        )
        post(k + 0.197 * d + n, b + 0.015 * d + n, 0.027, group("Piston"), bright, 12)
        for l in [0.027, 0.118, 0.241]:
            post(
                k + d * (l + 0.083) + n,
                k + d * (l + 0.098) + n,
                0.051,
                lower,
                brass,
                13,
            )
    flange(k + d * 0.086, d, 0.19, 0.041, lower)
    flange(b - d * 0.106, d, 0.186, 0.056, lower)
    for j in range(3):
        h0 = k - 0.028 * d + 0.129 * u
        h1 = b - 0.074 * d
        arc(
            [
                h0,
                h0 + X * (0.16 + 0.015 * j) + 0.063 * Z,
                h1 + X * (0.216 + 0.026 * j) + 0.02 * Y,
                h1 + 0.132 * X,
            ],
            0.012,
            lower,
            [blood, strap, rust][j],
            18,
        )
# Brass fingers of the unlicensed press. Each closes separately.
w = group("Ram")
p = arms[1][2]
post(p + 0.107 * Y, fist + 0.027 * F, 0.16, w, iron, 17)
flange(fist + 0.019 * F, F, 0.168, 0.038, w, rust)
ring(fist + 0.065 * F, 0.094 * X, 0.094 * Z, 0.01, w, fire)
for i in range(4):
    w = group(f"Digit.{i}")
    p = fist + (i - 1.5) * 0.068 * Z
    q = p + 0.127 * F + 0.087 * X
    r = q + 0.117 * F - 0.051 * X
    post(p + 0.076 * X, q, 0.043, w, steel, 8)
    post(q, r, 0.043, w, iron, 8)
    post(r, r - 0.117 * X - 0.022 * Y, 0.037, w, rust, 7, 0.021)
    post(q - 0.043 * Z, q + 0.043 * Z, 0.034, w, brass, 8)
    bead(r + 0.024 * F, 0.011, w, blood)
arc(
    [
        fist - 0.103 * X + 0.021 * Z,
        fist - 0.134 * X + 0.139 * F,
        fist - 0.067 * X + 0.161 * F,
    ],
    0.046,
    group("Ram"),
    rust,
)
# A massive chipped open wrench, with a threaded adjuster and stamped
# red cross. The hand stays rigid on the double-wrapped leather grip.
w = group("Hand.-1")
oval(hand + 0.049 * F, 0.104 * X, 0.098 * Y, 0.112 * Z, hide, w)
for j in range(4):
    p = handle + (j - 1.5) * 0.048 * Z
    arc(
        [
            p - 0.087 * X - 0.068 * F,
            p - 0.072 * X + 0.041 * F,
            p - 0.038 * X + 0.096 * F,
            p + 0.034 * X + 0.093 * F,
            p + 0.077 * X + 0.044 * F,
        ],
        0.025,
        w,
        hide,
        14,
        8,
    )
    stud(p + 0.092 * F - 0.031 * X, F, 0.017, w, steel)
arc(
    [
        handle + 0.063 * X + 0.018 * Z,
        handle + 0.069 * X + 0.051 * F + 0.062 * Z,
        handle + 0.028 * X + 0.085 * F + 0.089 * Z,
    ],
    0.035,
    w,
    hide,
)
w = group("Wrench")
post(handle - 0.311 * Z, handle + 0.778 * Z, 0.052, w, iron, 14, 0.071)
for i in range(22):
    p = handle + Z * (i * 0.016 - 0.177)
    ring(p, X * 0.054, Y * 0.054, 0.01, w, hide if i % 4 else blood, 13, 5)
for i in [-0.282, 0.219, 0.552, 0.711]:
    post(
        handle + i * Z, handle + (i + 0.051) * Z, 0.077, w, brass if i < 0 else rust, 12
    )
ring(handle - 0.371 * Z, 0.084 * X, 0.084 * Z, 0.028, w, iron, 21, 7)
for s in sides:
    post(
        handle + 0.212 * Z + s * 0.052 * X,
        handle + 0.696 * Z + s * 0.074 * X,
        0.022,
        w,
        steel,
        7,
    )
boss = handle + 0.808 * Z


# Forged cross section, square throat and blunted jaws.
def extrusion(outline, half, mat):
    def point(t, v):
        i = round(v * len(outline)) % len(outline)
        x, z = outline[i]
        return boss + X * x + (t * 2 - 1) * half * Y + Z * z, w, (v, t)

    grid(1, len(outline), point, mat)
    for j in (0, 1):
        pts = [point(j, k / len(outline))[0] for k in range(len(outline))]
        start = len(h.verts)
        for k, p in enumerate(pts):
            h.verts.append(p)
            h.weights.append(w)
            h.uvs.append((0.5 + outline[k][0], 0.5 + outline[k][1]))
        h.faces.append(
            tuple(
                start + k
                for k in (range(len(pts)) if j == 0 else reversed(range(len(pts))))
            )
        )
        h.indices.append(h.materials.index(mat))
        for a, b in zip(pts, pts[1:] + pts[:1]):
            arc([a, b], 0.008, w, steel, 3, 5)


extrusion(
    [
        (-0.144, -0.078),
        (-0.007, -0.14),
        (0.153, -0.07),
        (0.237, 0.061),
        (0.213, 0.28),
        (0.178, 0.306),
        (0.109, 0.227),
        (0.094, 0.094),
        (0.047, 0.052),
        (-0.144, 0.044),
    ],
    0.066,
    iron,
)
extrusion(
    [
        (-0.147, -0.08),
        (-0.239, 0.041),
        (-0.246, 0.179),
        (-0.176, 0.288),
        (-0.126, 0.224),
        (-0.126, 0.126),
        (-0.069, 0.062),
        (-0.074, -0.053),
    ],
    0.072,
    rust,
)
post(boss - 0.169 * X - 0.077 * F, boss + 0.124 * X - 0.077 * F, 0.032, w, steel, 12)
for i in range(17):
    ring(
        boss + X * (0.015 * i - 0.147) + 0.075 * F,
        0.039 * Y,
        0.039 * Z,
        0.006,
        w,
        brass if i % 5 == 0 else bright,
        13,
    )
for s in sides:
    p = boss + 0.174 * s * X + 0.073 * F
    for j in range(6):
        v = p + Z * (0.118 + 0.018 * j)
        post(v, v + 0.046 * s * X, 0.007, w, blood, 5)
    for j in range(4):
        stud(p + Z * (0.016 + 0.023 * j), F, 0.01, w)
    for d in [X, Z]:
        post(
            handle + 0.361 * Z + 0.066 * s * F - 0.044 * d,
            handle + 0.361 * Z + 0.066 * s * F + 0.044 * d,
            0.012,
            w,
            blood,
            7,
        )
h.finish("Dravik Soot • The Rivet Hospice")
counts = dict(Idle=122, Move=52, Attack=106, Hit=29, Victory=102, Yield=92)


def pose(name, t, p, key, beat):
    def attack(a, b, c, d):
        return beat("Attack", a / 106, b / 106, c / 106, d / 106)

    walk = float(name == "Move")
    heat = attack(0, 14, 19, 29)
    press = attack(13, 28, 28.01, 42)
    cock = attack(19, 38, 44, 55)
    crush = attack(44, 57, 57.01, 85)
    recover = attack(59, 72, 74, 100)
    hit = beat("Hit", 0, 0.246, 0.267, 0.792)
    wake = beat("Hit", 0.242, 0.607, 0.644, 1)
    boast = beat("Victory", 0.029, 0.31, 0.64, 0.89)
    rattle = beat("Victory", 0.242, 0.406, 0.65, 0.827) * sin(6 * p)
    kneel = beat("Yield", 0.029, 0.711)
    fail = beat("Yield", 0.399, 0.967)
    wave = sin(p)
    shift = V(
        (
            0.019 * wave
            + 0.043 * walk * cos(p)
            - 0.073 * press
            + 0.117 * cock
            - 0.074 * crush
            + 0.119 * hit,
            -0.023 * wave
            + 0.121 * heat
            - 0.263 * press
            + 0.151 * cock
            - 0.278 * crush
            + 0.158 * hit,
            -0.046
            + 0.025 * wave
            - 0.073 * walk
            - 0.032 * walk * cos(p * 2)
            - 0.089 * heat
            - 0.077 * press
            + 0.027 * cock
            - 0.151 * crush
            - 0.106 * hit
            - 0.275 * kneel,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        target = (
            b
            + 0.232 * walk * cos(phase) * Y
            + Z * 0.142 * walk * max(0, sin(phase)) ** 2
        )
        top, low, extra = solve(a, k, b, a + shift, target, F + 0.235 * s * X)
        key(f"Thigh.{s}", top, extra)
        key(f"Shin.{s}", top.inverted() @ low)
        key(f"Foot.{s}", low.inverted())
        key(
            f"Apron.{s}",
            Q(
                X,
                -0.167
                - 0.433 * walk * max(0, -cos(phase))
                - 0.213 * press
                - 0.36 * crush
                - 0.59 * kneel,
            )
            @ Q(Y, -s * (0.026 + 0.122 * walk + 0.169 * kneel)),
        )
        key(
            f"Lens.{s}",
            Q(Z, 0.051 * sin(p * 4 + s) + 0.117 * heat - 0.103 * hit)
            @ Q(
                Y,
                0.112 * s * sin(3 * p)
                + 0.487 * s * press
                - 0.421 * crush
                + 0.291 * boast,
            ),
        )
    turn = Q(
        Z,
        0.064 * wave
        + 0.156 * walk * cos(p)
        + 0.283 * heat
        - 0.477 * press
        - 0.333 * cock
        + 0.571 * crush
        - 0.236 * hit,
    ) @ Q(
        X,
        0.032 * wave
        + 0.101 * walk
        + 0.087 * press
        - 0.169 * cock
        + 0.241 * crush
        - 0.297 * hit
        + 0.256 * wake
        - 0.147 * boast
        + 0.435 * fail,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.021
            + 0.218 * wave
            - 0.195 * heat
            + 0.253 * press
            + 0.218 * cock
            - 0.489 * crush
            + 0.296 * hit
            + 0.244 * rattle,
        )
        @ Q(
            X,
            0.031 * cos(2 * p)
            + 0.13 * walk
            - 0.102 * press
            - 0.114 * cock
            + 0.137 * crush
            - 0.279 * boast
            + 0.428 * fail,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.119 * (1 - cos(2 * p))
            + 0.347 * press
            + 0.376 * crush
            + 0.442 * hit
            + 0.469 * boast
            + 0.114 * rattle
            + 0.23 * fail,
        ),
    )
    key(
        "Boiler",
        Q(
            Y,
            0.019 * sin(p * 2)
            + 0.068 * walk
            + 0.059 * heat
            - 0.121 * press
            + 0.098 * crush
            + 0.075 * hit,
        )
        @ Q(X, 0.015 * cos(3 * p) - 0.072 * cock + 0.104 * crush),
    )
    key(
        "Regulator",
        Q(
            Y,
            1.7 * wave
            + 2.119 * heat
            - 0.872 * press
            - 1.621 * cock
            + 1.477 * crush
            + 1.08 * boast
            - 0.317 * kneel,
        ),
    )
    for j in range(3):
        key(
            f"Vent.{j}",
            Q(
                Z,
                0.561 * sin(2 * p + j) + 1.301 * press + 1.553 * crush + 0.749 * rattle,
            ),
        )
    for s, (a, k, b) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            motion = V(
                (
                    -0.022 * wave
                    - 0.127 * walk
                    - 0.106 * heat
                    - 0.178 * press
                    - 0.122 * cock
                    + 0.334 * crush
                    - 0.113 * hit
                    - 0.142 * boast
                    + 0.118 * kneel,
                    0.027 * wave
                    + 0.151 * walk * cos(p)
                    + 0.083 * press
                    + 0.196 * cock
                    - 0.413 * crush
                    + 0.16 * hit
                    + 0.121 * boast
                    - 0.032 * fail,
                    0.03 * wave
                    + 0.074 * walk
                    + 0.151 * press
                    + 0.972 * cock
                    - 0.067 * crush
                    + 0.123 * recover
                    + 0.135 * hit
                    + 0.326 * boast
                    + 0.205 * kneel,
                )
            )
            roll = Q(
                Y,
                -0.314
                + 0.067 * wave
                - 0.083 * press
                - 0.336 * cock
                + 0.29 * crush
                + 0.332 * boast,
            )
            orient = (
                Q(
                    X,
                    0.207
                    + 0.039 * wave
                    + 0.117 * walk
                    - 0.236 * press
                    - 0.75 * cock
                    + 1.989 * crush
                    + 1.104 * recover
                    - 0.126 * hit
                    - 0.306 * boast
                    + 0.411 * kneel,
                )
                @ roll
            )
        else:
            motion = V(
                (
                    0.046 * wave
                    + 0.077 * walk
                    + 0.062 * heat
                    - 0.312 * press
                    + 0.19 * cock
                    + 0.201 * crush
                    + 0.08 * hit
                    + 0.088 * boast
                    - 0.276 * fail,
                    +0.036 * wave
                    - 0.176 * walk * cos(p)
                    + 0.121 * heat
                    - 0.593 * press
                    + 0.133 * cock
                    + 0.263 * crush
                    - 0.119 * hit
                    - 0.25 * boast
                    - 0.13 * fail,
                    0.031 * wave
                    + 0.066 * walk
                    + 0.229 * heat
                    + 0.466 * press
                    + 0.164 * cock
                    + 0.187 * crush
                    + 0.169 * hit
                    + 0.893 * boast
                    + 0.089 * rattle
                    + 0.071 * fail,
                )
            )
            orient = Q(
                X,
                0.072 * wave
                + 0.106 * walk
                - 0.272 * heat
                + 0.073 * press
                + 0.243 * crush
                - 0.721 * boast
                + 0.362 * fail,
            ) @ Q(Y, 0.123 * wave + 0.366 * press + 0.244 * hit)
        target = b + motion
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (k - a).length - (b - k).length + 0.002
        )
        upper, lower, extra = solve(
            a, k, b, start, target, X * s * 0.793 + Y * 0.51 - Z * 0.694
        )
        key(f"Arm.{s}", turn.inverted() @ upper, extra)
        key(f"Forearm.{s}", upper.inverted() @ lower)
        key(f"Hand.{s}", orient, target - b)
    key("Wrench")
    stroke = 0.013 * wave + 0.192 * press + 0.116 * boast - 0.044 * heat + 0.038 * hit
    key("Piston", Q(), (arms[1][2] - arms[1][1]).normalized() * stroke * 0.592)
    key("Ram", Q(), F * stroke)
    for j in range(4):
        key(
            f"Digit.{j}",
            Q(
                Z,
                0.131 * sin(p + j * 0.33)
                + 0.37 * heat
                - 0.386 * press
                + 0.399 * cock
                + 0.518 * boast
                + 0.25 * fail,
            ),
        )


bake(rig, counts.values(), pose)
