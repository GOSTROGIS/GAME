"""Linny Ternock • The Rivet Hospice. Blender 4.3 -- linny_ternock/model.glb.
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
rng = random.Random(4823)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Linny Ternock", bpy.data.armatures.new("Rivet Hospice")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones


def p(x, d, z):
    return x * X + d * F + z * Z


root = p(0, -0.01, 0.827)
chest = p(0, 0.021, 1.033)
head = p(0.019, 0.202, 1.524)
jaw = head + p(0, 0.034, -0.055)
tank = p(-0.027, -0.21, 1.341)
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.121 * Z, "Chest")
joint("Jaw", jaw, jaw + 0.089 * F - 0.058 * Z, "Head")
joint("Bobbin", tank, tank + 0.209 * X, "Chest")
legs = {}
arms = {}
for s in sides:
    a = p(0.107 * s, 0, 0.81)
    k = p(0.125 * s, 0.076 - 0.029 * s, 0.438)
    b = p(0.154 * s, -0.028 - 0.068 * s, 0.129)
    legs[s] = a, k, b
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b + 0.166 * F, f"Shin.{s}")
    a = p(0.214 * s, 0.057, 1.339)
    k = p(0.313 * s, 0.082, 1.049)
    b = p(-0.386, 0.309, 0.841) if s < 0 else p(0.375, 0.361, 1.202)
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.103 * F, "Root")
    u = head + p(s * 0.065, 0.119, 0.002)
    joint(f"Lens.{s}", u, u + 0.085 * F, "Head")
    u = p(0.117 * s, 0.018, 0.815)
    joint(f"Apron.{s}", u, u - 0.361 * Z, "Root")
a = arms[-1][2]
joint("Handle", a, a - 0.293 * Z, "Hand.-1")
for i in range(7):
    u = p((i - 3) * 0.041, 0.208 - 0.007 * (i - 3) ** 2, 0.891 - 0.013 * cos(i))
    joint(f"Chalk.{i}", u, u - 0.166 * Z, "Root")
for i in range(5):
    u = arms[1][2] + p(0.041, 0.024, -0.192 * i)
    joint(f"Sleeve.{i}", u, u - 0.192 * Z, "Hand.1" if not i else f"Sleeve.{i-1}")
for i in range(11):
    u = head + p(0.021, 0.161, -0.081).lerp(arms[1][2] - head, i / 10)
    joint(f"Thread.{i}", u, u + 0.031 * Z, "Root")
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
            (-0.144, 0.001, 0.001, 0.087),
            (-0.128, 0.056, 0.052, 0.066),
            (-0.091, 0.08, 0.083, 0.041),
            (-0.055, 0.102, 0.094, 0.025),
            (-0.026, 0.115, 0.116, 0.014),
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
        0.022 * gauss(l - 0.071, z + 0.038, 0.028, 0.021)
        - 0.021 * gauss(l - 0.076, z + 0.075, 0.029, 0.023)
        + 0.022 * gauss(x, z + 0.077, 0.062, 0.023)
        + 0.013 * gauss(x, z - 0.042, 0.078, 0.02)
        - 0.009 * gauss(l - 0.044 + 0.33 * (z + 0.081), z + 0.073, 0.006, 0.029)
    )
    return head + p(x, y, z), mask, (v, t)


grid(67, 76, visage, skin)
egg(head + p(0, 0.121, -0.119), 0.048, 0.032, 0.033, chin, skin)
arc(
    [
        head + p(0, 0.112, 0.036),
        head + p(0, 0.142, -0.016),
        head + p(0.005, 0.161, -0.045),
    ],
    lambda t: 0.013 + 0.008 * t,
    mask,
    skin,
    23,
    14,
)
egg(head + p(0.005, 0.164, -0.05), 0.025, 0.026, 0.023, mask, skin)


def lip(t):
    x = (t - 0.5) * 0.089
    return head + p(
        x,
        0.152 - 0.023 * (2 * t - 1) ** 2,
        -0.086 - 0.013 * (2 * t - 1) ** 2 + 0.003 * cos(t * 10),
    )


tube(lip, lambda t: 0.001 + 0.011 * sin(t * pi), mask, pitch, 24, 9)
for i in (1, 2, 3, 5, 6):
    egg(lip(i / 8) + p(0, 0.008, 0.003), 0.004, 0.004, 0.006, mask, enamel, 10)
for s in sides:
    egg(head + p(0.016 * s, 0.164, -0.059), 0.006, 0.007, 0.004, mask, blood)
    for j in range(2):
        tube(
            lambda t: lip(t) + (0.009 if j else -0.01) * Z + 0.006 * F,
            lambda t: 0.001 + 0.004 * sin(t * pi),
            mask if j else chin,
            scar,
            24,
        )
    for j in range(5):
        u = head + p(s * (0.017 + 0.004 * j), 0.143 - 0.006 * j, -0.052 - 0.002 * j)
        arc(
            [u, u + p(0.021 * s, -0.012, -0.021), u + p(0.031 * s, -0.065, -0.048)],
            0.00087,
            mask,
            raw if j == 0 else scar,
        )
    ear = head + p(0.108 * s, 0, -0.028)
    egg(ear, 0.019, 0.027, 0.042, mask, skin)
    ring(ear + 0.013 * s * X, 0.02 * Y, 0.035 * Z, 0.004, mask, scar)
    ring(ear - 0.051 * Z, 0.015 * X, 0.019 * Z, 0.0025, mask, brass)
    n = group(f"Lens.{s}")
    u = rig.data.bones[f"Lens.{s}"].head_local
    r = 0.045 if s < 0 else 0.032
    post(u - 0.044 * F, u + 0.037 * F, r, mask, brass, 32)
    for j in range(3):
        ring(
            u + (0.012 * j + 0.014) * F,
            r * X,
            r * Z,
            0.004,
            mask,
            iron if j == 1 else bright,
            32,
        )
    for j in range(14):
        d = Q(Y, j * tau / 14) @ X
        b = u + 0.036 * F + d * (r + 0.007)
        post(b - 0.013 * F, b + 0.002 * F, 0.004, mask, brass, 6)
        if j % 2 or abs(d.x) > 0.32:
            continue
        l = u + (r + 0.011) * d - 0.02 * F
        arc(
            [l, l + 0.022 * d - 0.019 * F, l + 0.026 * d - 0.067 * F], 0.0027, mask, raw
        )
        for k in range(3):
            a = l + (0.004 * k) * d - (0.007 * k) * F
            arc(
                [a - 0.006 * d.cross(F), a + 0.003 * F, a + 0.006 * d.cross(F)],
                0.001,
                mask,
                strap,
                5,
                4,
            )
    v = u + 0.04 * F
    egg(v, r * 0.91, 0.009, r * 0.91, n, fog if s < 0 else smoke, 28)
    for j in range(3):
        ring(
            v + (0.009 + 0.001 * j) * F,
            (0.61 + j * 0.115) * r * X,
            (0.61 + j * 0.115) * r * Z,
            0.002,
            n,
            brass if j == 1 else iron,
        )
    ring(v + 0.009 * F, 0.51 * r * X, 0.51 * r * Z, 0.002, n, steel)
    egg(v + 0.009 * F, 0.46 * r, 0.004, 0.451 * r, n, pitch)
    egg(v + 0.013 * F + 0.01 * Z - 0.009 * X, 0.002, 0.002, 0.002, n, chalk, 9)
    for j in range(62):
        a = rf(-0.2, 1.45)
        u = head + p(s * 0.121 * cos(a), 0.134 * sin(a), rf(0.024, 0.065))
        arc(
            [
                u,
                u + p(s * 0.018, 0.013, -0.029),
                ear + p(0.023 * s, rf(-0.061, 0.043), 0.019),
                ear + p(s * 0.036, -0.034, -rf(0.021, 0.093)),
                ear + p(0.001, -0.072, -0.061),
            ],
            lambda t: 0.0016 * (1 - 0.94 * t),
            mask,
            silver if j % 4 else hide,
            17,
            4,
        )
egg(head + p(-0.027, -0.021, 0.127), 0.157, 0.16, 0.081, mask, wool, 31)
for j in range(5):
    ring(
        head + p(0, -0.011, 0.076 + j * 0.009),
        (0.137 + 0.003 * j) * X,
        0.149 * Y + 0.015 * Z,
        0.011,
        mask,
        wool if j != 1 else strap,
        44,
    )
for j in range(4):
    u = head + p(-0.124, -0.071 + 0.026 * j, 0.14)
    v = u + p(-0.036, 0.01, 0.059 - 0.013 * j)
    post(u, v, 0.0016, mask, bright, 6)
    ring(v, 0.006 * X, 0.009 * Z, 0.0014, mask, brass)
for j in range(79):
    a = rf(-1.701, 1.701)
    u = head + p(0.13 * sin(a), -0.139 * cos(a), 0.091)
    arc(
        [
            u,
            u + p(0.01 * sin(a), -0.017 * cos(a), -0.056),
            head + p(0.139 * sin(a), -0.139 * cos(a), -0.039),
            head + p(0.067 * sin(a), -0.124, -0.09),
            head + p(0.067 * sin(a + 0.78), -0.077, -0.146),
        ],
        lambda t: 0.003 * (1 - 0.86 * t),
        mask,
        silver if j % 4 else hide,
        18,
        4,
    )
for i in range(24):
    a = tau * i / 24
    u = head + p(0.139 * sin(a), -0.15 * cos(a) - 0.011, 0.083 - 0.015 * cos(a))
    arc(
        [u, u + p(0.002 * sin(a), -0.006 * cos(a), 0.011), u + 0.017 * Z + 0.006 * X],
        0.0015,
        mask,
        hide,
        6,
        4,
    )
for j in range(4):
    u = head + p(0.114, -0.046 + 0.025 * j, 0.139)
    post(u, u + p(0.029, 0.003, 0.043), 0.002, mask, bright, 7)
    bead(u + p(0.029, 0.003, 0.043), 0.005, mask, thread)


def tunic(t, v):
    a = tau * v
    z, r, d, c = profile(
        [
            (0.331, 0.311, 0.251, 0.031),
            (0.489, 0.298, 0.25, 0.013),
            (0.813, 0.226, 0.178, 0.012),
            (0.976, 0.186, 0.148, 0),
            (1.18, 0.234, 0.158, 0.023),
            (1.318, 0.232, 0.164, 0.061),
            (1.398, 0.167, 0.139, 0.086),
            (1.445, 0.086, 0.089, 0.096),
        ],
        t,
    )
    m = 0.019 * (1 - t) * sin(14 * a + 2 * t) + 0.007 * cos(7 * a - 5 * t)
    return (
        p(
            (r + m) * sin(a),
            (d + m) * cos(a) + c,
            z + 0.021 * (sin(10 * a) + sin(31 * a)) * (1 - t) ** 7,
        ),
        mix("Root", "Chest", ease((t - 0.34) / 0.32)),
        (v, t),
    )


grid(37, 87, tunic, ochre)
arc([chest + 0.27 * Z, head - 0.097 * Z, head], 0.082, body, skin, 15, 14)
for s in sides:
    for j in range(2):
        u = p(0.144 * s, 0.164, 0.925)
        arc(
            [
                u,
                p(s * 0.174, 0.21, 1.253),
                p(s * 0.15, 0.082, 1.422),
                p(s * 0.144, -0.109, 1.296),
                p(0.128 * s, -0.158, 0.907),
            ],
            0.021 - j * 0.003,
            body,
            hide if not j else strap,
            31,
            7,
        )
        for k in range(5):
            stud(u + p(0.007 * s * k, 0.019 + 0.01 * k, 0.046 * k), F, 0.008, body)
    a, k, b = legs[s]
    thigh, shin, shoe = [group(f"{n}.{s}") for n in ("Thigh", "Shin", "Foot")]
    arc([a, k], 0.101, thigh, strap)
    egg(k, 0.089, 0.092, 0.086, shin, iron)
    post(k, b, 0.053, shin, rust)
    for j in range(5):
        u = k.lerp(b, 0.13 + j * 0.184)
        post(u, u - 0.028 * Z, 0.069, shin, brass if j in (1, 3) else iron)
    for j in (-1, 1):
        u = p(0.042 * j, 0.048, 0)
        post(k + u, b + u, 0.012, shin, bright)
    o = b + p(0, 0.047, -0.041)
    egg(o, 0.085, 0.15, 0.071, shoe, hide, 22)
    egg(o - 0.05 * Z, 0.089, 0.159, 0.037, shoe, strap, 24)
    egg(o + 0.089 * F, 0.086, 0.074, 0.057, shoe, iron)
    for i in range(6):
        u = o + p(0.071 * cos(i * 0.61), 0.099 + 0.054 * sin(i * 0.61), -0.014)
        bead(u, 0.008, shoe, brass)
    for j in range(3):
        ring(b + p(0, 0.023, 0.013 * j), 0.086 * X, 0.097 * Y, 0.009, shoe, strap)
    a, k, b = arms[s]
    arm, low, hand = [group(f"{n}.{s}") for n in ("Arm", "Forearm", "Hand")]
    arc(
        [a, k],
        lambda t: 0.081 + 0.015 * sin(4 * pi * t) + 0.018 * (1 - t),
        arm,
        ochre,
        27,
        16,
    )
    egg(a, 0.111, 0.103, 0.083, arm, ochre)
    egg(k, 0.094, 0.091, 0.096, arm, hide)
    post(k, b, 0.043, low, rust)
    e = (b - k).normalized()
    x = e.cross(X).normalized()
    y = e.cross(x)
    for j in range(5):
        v = (cos(j * 1.257) * x + sin(j * 1.257) * y) * 0.047
        post(k + v, b + v, 0.012, low, bright, 9)
        post(k + v, k.lerp(b, 0.38) + v, 0.019, low, brass, 10)
    for j in range(6):
        u = k.lerp(b, 0.091 + 0.033 * j)
        ring(
            u,
            x * (0.078 - 0.003 * j),
            y * (0.078 - 0.003 * j),
            0.014,
            low,
            raw if j % 3 else enamel,
        )
    flange(b - e * 0.044, e, 0.066, 0.03, low)
    egg(b, 0.058, 0.061, 0.065, hand, hide)
    for i in range(4):
        u = b + p(0.019 * (i - 1), 0.031, 0.021)
        arc(
            [
                u,
                u + p(0.022, 0.033, -0.018),
                u + p(0.026, 0.014, -0.071),
                u + p(0.022, -0.014, -0.076),
            ],
            0.011,
            hand,
            hide,
        )


# The apron has two weighted halves below the belt.
def cloth(t, v):
    a = (v - 0.5) * (1.58 + 0.65 * t)
    f = 0.018 * sin(38 * v + 1.2 * t) * t
    co = p(
        (0.272 + 0.071 * t) * sin(a),
        (0.199 + 0.11 * t) * cos(a) + f + 0.033,
        0.947 - 0.568 * t + 0.023 * sin(53 * v) * t**6,
    )
    return co, mix("Root", f"Apron.{1 if v>.5 else -1}", ease(t)), (t, v)


grid(27, 58, cloth, wool)
ring(p(0, 0.021, 0.949), 0.224 * X, 0.213 * Y, 0.035, waist, hide, 48)
for i in range(7):
    n = f"Chalk.{i}"
    w = group(n)
    u = rig.data.bones[n].head_local
    post(u + 0.053 * Z + 0.044 * F, u + 0.039 * F, 0.017, waist, brass, 10)
    d = u + 0.037 * F
    for j in range(3):
        v = d + p(0.011 * (i - 3), 0.027 - 0.013 * j, -0.081 + 0.016 * j)
        post(d, v, 0.015 - j * 0.002, w, chalk, 9, 0.009 - j * 0.001)
        egg(d, 0.016 - j * 0.002, 0.017 - j * 0.002, 0.012, w, enamel, 10)
        bead(d + 0.014 * F, 0.004, w, brass)
        d = v
# Needle roll with two pairs of curled handles, fastened to the right brace.
for i in range(2):
    o = p(-0.102 + i * 0.052, 0.215, 1.089 + i * 0.018)
    for s in sides:
        ring(o + X * s * 0.014, 0.012 * X, 0.021 * Z, 0.004, body, brass)
        post(o + X * s * 0.009, o - 0.137 * Z - X * s * 0.01, 0.005, body, bright, 7)
    stud(o - 0.051 * Z, F, 0.007, body)
grid(
    11,
    17,
    lambda t, v: (
        p(
            -0.154 + 0.139 * v,
            0.217 + 0.018 * sin(pi * v),
            0.97 + 0.091 * t + 0.006 * sin(pi * v),
        ),
        body,
        (v, t),
    ),
    hide,
)
for j in range(10):
    u = p(-0.152 + 0.014 * j, 0.221 + 0.018 * sin(pi * j / 10), 0.987)
    post(u, u + 0.008 * X, 0.0014, body, enamel, 5)
for j in range(4):
    ring(
        p(0, 0.106, 1.377 + j * 0.016),
        (0.149 - 0.006 * j) * X,
        (0.169 - 0.011 * j) * Y + 0.033 * Z,
        0.016,
        body,
        hide if j % 2 else wool,
        31,
    )
w = group("Bobbin")
post(tank - 0.202 * X, tank + 0.202 * X, 0.137, w, blood, 35)
for j in range(57):
    u = tank + (0.0067 * j - 0.188) * X
    r = rf(0.134, 0.141)
    ring(
        u,
        r * Y + rf(-0.008, 0.008) * X,
        r * Z,
        0.005,
        w,
        thread if j % 4 else blood,
        32,
        5,
    )
for s in sides:
    b = tank + 0.205 * s * X
    flange(b, s * X, 0.171, 0.022, w, brass)
    flange(b + 0.024 * s * X, s * X, 0.076, 0.021, w, rust)
    post(b, b + 0.074 * s * X, 0.033, w, iron)
    arc(
        [b + 0.056 * s * X, p(0.262 * s, -0.183, 1.011), p(0.107 * s, -0.139, 0.848)],
        0.019,
        body,
        brass,
    )
    for j in range(12):
        u = b + 0.03 * s * X + 0.105 * (Q(X, tau * j / 12) @ Y)
        post(u, u + 0.007 * s * X, 0.021, w, hide, 11)


# The thread is a connected strip interpolated between control points.
def cord(t):
    return rig.data.bones[f"Thread.{int(round(t*10))}"].head_local


for i in range(10):
    a, b = cord(i / 10), cord((i + 1) / 10)
    tube(
        lambda t: a.lerp(b, t),
        0.0026,
        lambda t: mix(f"Thread.{i}", f"Thread.{i+1}", t),
        thread,
        4,
        5,
    )
w = group("Handle")
a = arms[-1][2]
post(a + 0.081 * Z, a - 0.194 * Z, 0.031, w, brass)
for i in range(8):
    ring(a - (0.08 + 0.013 * i) * Z, 0.034 * X, 0.034 * Y, 0.005, w, iron)
for s in sides:
    d = a - 0.17 * Z
    arc(
        [
            d,
            d - 0.134 * Z + s * 0.059 * F,
            d - p(0, -s * 0.119, 0.251 if s > 0 else 0.178),
            d + p(0, 0.174 if s > 0 else -0.107, -0.306 if s > 0 else -0.211),
        ],
        lambda t: 0.023 * (1 - t**2),
        w,
        bright if s > 0 else rust,
        22,
        6,
    )
egg(d + p(0, -0.109, -0.202), 0.021, 0.021, 0.02, w, blood)


def sleeve(t, v):
    a = tau * v
    i = min(4, int(t * 5))
    r = 0.062 + 0.047 * t + 0.013 * sin(7 * a - 4 * t)
    u = arms[1][2] + p(
        0.041 + 0.061 * sin(4 * t) + r * cos(a),
        0.024 + 0.146 * t + r * sin(a),
        -0.963 * t + 0.022 * t**5 * cos(22 * a),
    )
    return u, mix(f"Sleeve.{i}", f"Sleeve.{min(4,i+1)}", t * 5 - i), (t, v)


grid(49, 43, sleeve, raw)
for j in range(9):
    v = j / 9
    tube(lambda t: sleeve(t, v)[0], 0.003, lambda t: sleeve(t, v)[1], blood, 36, 4)
h.finish("The seventh finger")
counts = (114, 46, 100, 30, 116, 84)


def pose(name, t, pulse, key, beat):
    t0 = beat("Attack", 0.043, 0.241, 0.292, 0.438)
    cut = beat("Attack", 0.296, 0.49, 0.493, 0.814)
    recoil = beat("Hit", 0, 0.214, 0.318, 0.811)
    win = beat("Victory", 0.031, 0.341, 0.71, 0.967)
    fall = beat("Yield", 0.02, 0.934)
    walk = float(name == "Move")
    sway = sin(pulse)
    shift = p(
        0.035 * sway * walk,
        0.147 * cut - 0.081 * t0 - 0.084 * recoil,
        0.012 * sway
        - 0.071 * cut
        - 0.189 * fall
        - 0.083 * recoil
        - 0.034 * walk * (1 + cos(pulse * 2)),
    )
    key("Root", Q(), shift)
    rot = Q(Z, 0.35 * cut - 0.191 * t0 + 0.137 * recoil + 0.063 * sway) @ Q(
        X, 0.148 * cut - 0.218 * t0 + 0.393 * fall - 0.139 * win
    )
    key("Chest", rot)
    nod = Q(X, 0.037 * cos(pulse) - 0.117 * cut + 0.181 * fall) @ Q(
        Z, 0.096 * sway - 0.212 * win
    )
    key("Head", nod)
    key("Jaw", Q(X, 0.036 * sway + 0.173 * cut + 0.117 * win))
    key("Bobbin", Q(X, -pulse - 0.391 * sway - 2.84 * cut - 1.71 * win))
    for i in range(7):
        key(
            f"Chalk.{i}",
            Q(X, -0.192 - 0.157 * sin(pulse + i) - 0.37 * cut - 0.44 * fall)
            @ Q(Y, 0.089 * sway),
        )
    for s, (a, k, b) in legs.items():
        phase = pulse + pi * (s < 0)
        target = (
            b
            + 0.154 * walk * cos(phase) * Y
            + 0.112 * walk * max(0, sin(phase)) ** 2 * Z
        )
        top, low, extra = solve(a, k, b, a + shift, target, F + 0.186 * s * X)
        key(f"Thigh.{s}", top, extra)
        key(f"Shin.{s}", top.inverted() @ low)
        key(f"Foot.{s}", low.inverted())
        key(
            f"Apron.{s}",
            Q(X, -0.123 - 0.352 * walk * max(0, -cos(phase)) - 0.437 * fall),
        )
        key(f"Lens.{s}", Q(Y, s * (sway * 0.294 + cut * 1.743 + win * 2)))
    for s, (a, k, b) in arms.items():
        dest = b + p(0.043 * sway, -0.09 * s * walk * cos(pulse), 0.031 * sway)
        if s < 0:
            dest += (
                p(-0.104, -0.104, 0.362) * t0
                + p(0.212, 0.418, 0.241) * cut
                - 0.107 * Z * recoil
                + 0.231 * Z * win
            )
            wrist = Q(X, -0.21 * t0 - 1.084 * cut + 0.172 * sway + 0.582 * win)
        else:
            dest += (
                p(0.074, 0.043, 0.257) * win
                + p(0.154, -0.111, 0.063) * cut
                + 0.171 * Z * fall
            )
            wrist = Q(Z, 0.169 * sway)
        origin = chest + rot @ (a - chest)
        top, low, extra = solve(a, k, b, origin, dest, s * X - 0.47 * Z + 0.426 * Y)
        key(f"Arm.{s}", rot.inverted() @ top, rot.inverted() @ extra)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", wrist, dest - b)
    key("Handle", Q())
    for i in range(5):
        key(
            f"Sleeve.{i}",
            Q(X, 0.063 * sin(pulse - i * 0.46) + 0.059 * cut + 0.095 * fall),
        )
    mouth = chest + rot @ (head - chest + nod @ p(0.021, 0.161, -0.081))
    for i in range(11):
        n = f"Thread.{i}"
        key(n, Q(), mouth.lerp(dest, i / 10) - rig.data.bones[n].head_local)


bake(rig, counts, pose)
