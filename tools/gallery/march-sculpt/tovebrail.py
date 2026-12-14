"""Tove Brail • The Rivet Hospice. Blender 4.3 -- tove_brail/model.glb.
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
rng = random.Random(64072)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Tove Brail", bpy.data.armatures.new("The Rivet Hospice")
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
    a = p(0.083 * s, -0.005, 0.923)
    k = p(0.121 * s, 0.069 - 0.039 * s, 0.543)
    b = p(0.167 * s, -0.038 - 0.104 * s, 0.123)
    legs[s] = a, k, b
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b + 0.166 * F, f"Shin.{s}")
    a = p(0.183 * s, 0.043, 1.503)
    k = p(s * 0.353, 0.238, 1.357 if s < 0 else 1.128)
    b = p(-0.34, 0.17, 1.701) if s < 0 else p(0.351, 0.303, 0.826)
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.093 * F, "Root")
    joint(
        f"Lens.{s}",
        head + p(s * 0.067, 0.121, 0.007),
        head + p(s * 0.067, 0.168, 0.007),
        "Head",
    )
    u = p(0.129 * s, 0.018, 0.956)
    joint(f"Coat.{s}", u, u - 0.417 * Z, "Root")
    u = head + p(s * 0.123, -0.021, -0.055)
    joint(f"Hose.{s}", u, u - 0.181 * Z, "Head")
cup = arms[-1][2]
joint("Saucer", cup, cup + 0.142 * F, "Hand.-1")
wrist = arms[1][2]
for j in range(5):
    a = wrist + p((j - 2) * 0.029, 0.01, -0.075)
    joint(f"Tine.{j}", a, a - 0.125 * Z, "Hand.1")
    joint(f"Claw.{j}", a - 0.125 * Z, a - 0.227 * Z, f"Tine.{j}")
engine = p(0.089, -0.276, 1.177)
joint("Bellows", engine, engine + 0.407 * Z, "Chest")
a = engine + p(0.063, 0, (0.527))
joint("Chimney", a, a + 0.137 * Z, "Bellows")
for i in range(6):
    a = p(
        (i - 2.5) * 0.061, 0.334 - 0.011 * (i - 2.5) ** 2, 0.911 + 0.038 * abs(i - 2.5)
    )
    joint(f"Chime.{i}", a, a - 0.146 * Z, "Root")
joint("Spring", legs[1][1], legs[1][2], "Shin.1")
for i in range(3):
    joint(f"Note.{i}", cup, cup + 0.09 * F, "Saucer")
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
            * (1 + (0.092 if name == "Ash pallor" else 0.164) * f[:, :, None])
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
skin = patina("Ash pallor", (0.267, 0.119, 0.078), 0.628, 0, 0.149)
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
            (-0.128, 0.045, 0.057, 0.066),
            (-0.091, 0.073, 0.088, 0.041),
            (-0.055, 0.102, 0.094, 0.025),
            (-0.026, 0.115, 0.116, 0.014),
            (0.008, 0.112, 0.113, 0.006),
            (0.047, 0.114, 0.121, 0.001),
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
        0.029 * gauss(l - 0.071, z + 0.038, 0.028, 0.021)
        - 0.021 * gauss(l - 0.076, z + 0.075, 0.029, 0.023)
        + 0.026 * gauss(x, z + 0.077, 0.062, 0.023)
        + 0.013 * gauss(x, z - 0.042, 0.078, 0.02)
        - 0.016 * gauss(l - 0.044 + 0.33 * (z + 0.081), z + 0.073, 0.006, 0.029)
    )
    return head + p(x, y, z), mask, (v, t)


grid(67, 76, visage, skin)
egg(head + p(0, 0.121, -0.119), 0.048, 0.032, 0.033, chin, skin)
milky = patina("Milk glass", (0.418, 0.399, 0.326), 0.163, 0.258, 0.053, 0.181)
amber = patina("Hot amber", (0.274, 0.051, 0.004), 0.21, 0.364, 0.863, 0.328)
scald = patina("Suture", (0.251, 0.038, 0.024), 0.523, 0, 0.294)
arc(
    [
        head + p(0, 0.12, 0.029),
        head + p(0, 0.154, -0.025),
        head + p(0.002, 0.17, -0.043),
    ],
    0.014,
    mask,
    skin,
)
egg(head + p(0.002, 0.169, -0.048), 0.015, 0.018, 0.016, mask, skin)


def lips(t):
    return head + p(
        (t - 0.5) * 0.082,
        0.157 - 0.025 * (2 * t - 1) ** 2,
        -0.079
        - 0.008 * (2 * t - 1) ** 2
        + 0.002 * cos(4 * pi * t)
        + 0.055 * (t - 0.5) * 0.085,
    )


tube(lips, 0.004, mask, pitch, 24, 8)
for s in sides:
    tube(
        lambda t: lips(t) + 0.004 * s * Z + 0.004 * F,
        0.0045,
        chin if s < 0 else mask,
        blood,
        24,
        7,
    )
    egg(head + p(0.014 * s, 0.153, -0.054), 0.011, 0.012, 0.008, mask, skin)
    egg(head + p(0.013 * s, 0.163, -0.059), 0.006, 0.006, 0.004, mask, blood)
    ear = head + p(0.108 * s, 0, -0.031)
    egg(ear, 0.023, 0.027, 0.045, mask, skin)
    ring(ear + 0.019 * s * X, 0.023 * Y, 0.033 * Z, 0.004, mask, scar)
    u = head + p(s * 0.031, 0.139, -0.125)
    arc(
        [u + p(-0.006, 0.002, 0.008), u + 0.014 * F, u + p(0.007, -0.007, -0.011)],
        0.004,
        chin,
        brass,
    )
    egg(u + 0.008 * F, 0.007, 0.008, 0.009, chin, brass)
    o = head + p(s * 0.067, 0.121, 0.007)
    w = group(f"Lens.{s}")
    r = 0.059 if s < 0 else 0.032
    for j in range(21):
        d = Q(Y, j * tau / 21) @ X
        a = o + (r + 0.005) * d - 0.009 * F
        if abs(a.x) < 0.021:
            continue
        arc(
            [a, a - 0.026 * F + 0.016 * d, a - 0.061 * F + 0.014 * d],
            0.005,
            mask,
            scald,
        )
        if j % 2 == 0:
            for k in range(3):
                v = a + 0.019 * d - 0.018 * k * F
                e = 0.009 * d.cross(F)
                arc([v - e, v + 0.006 * d, v + e], 0.0015, mask, strap, 6, 4)
    post(o - 0.071 * F, o + 0.047 * F, r, mask, iron, 36)
    for j in range(4):
        ring(
            o + 0.015 * j * F,
            r * X,
            r * Z,
            0.006,
            mask,
            brass if j != 1 else rust,
            38,
            8,
        )
    for j in range(12):
        d = Q(Y, j * tau / 12) @ X
        stud(o + r * d + 0.048 * F, F, 0.004, mask, bright)
    v = o + 0.049 * F
    egg(v, 0.899 * r, 0.012, 0.899 * r, w, amber if s < 0 else milky, 31)
    if s < 0:
        for i in range(7):
            d = Q(Y, i * tau / 7) @ X
            arc(
                [
                    v + 0.013 * F + 0.011 * d,
                    v + 0.012 * F + 0.026 * d + 0.006 * d.cross(F),
                    v + 0.01 * F + 0.037 * d,
                ],
                0.0024,
                w,
                brass,
            )
        egg(v + 0.014 * F, 0.01, 0.004, 0.011, w, soot)
        egg(v + 0.018 * F + 0.004 * Z, 0.004, 0.002, 0.004, w, sun)
arc(
    [
        head + p(-0.018, 0.153, 0.012),
        head + p(0.019, 0.16, 0.034),
        head + p(0.043, 0.151, 0.013),
    ],
    0.006,
    mask,
    brass,
)
for i in range(3):
    arc(
        [
            head + p(-0.072, 0.094, 0.051 + i * 0.009),
            head + p(0.009, 0.118, 0.06 + i * 0.007),
            head + p(0.086, 0.072, 0.079 + i * 0.01),
        ],
        0.0018,
        mask,
        scar,
    )
for i in range(321):
    a = rf(-pi, pi)
    u = head + p(0.091 * sin(a), -0.031 + 0.086 * cos(a), rf(0.095, 0.143))
    v = u + p(rf(-0.074, 0.022), rf(-0.051, 0.056), rf(0.031, 0.102))
    arc(
        [
            u,
            v,
            head + p(rf(-0.141, 0.1), -0.167, rf(0.146, 0.241)),
            head + p(rf(-0.242, 0.091), -0.258, rf(0.083, 0.257)),
            head + p(rf(-0.296, 0.076), -0.271, rf(-0.083, 0.228)),
        ],
        lambda t: 0.0038 * (1 - t * t),
        mask,
        chalk if i % 6 else silver,
        24,
        4,
    )
# Tension furrows along the mouth, and tiny interrupted closures at the hairline.
for s in sides:
    for i in range(4):
        u = head + p((0.013 + 0.004 * i) * s, 0.159 - 0.005 * i, -0.046 + 0.002 * i)
        arc(
            [
                u,
                u + p(0.019 * s, -0.011, -0.022),
                u + p(0.033 * s, -0.028, -0.046),
                u + p(0.038 * s, -0.061, -0.062),
            ],
            0.0009,
            mask,
            raw if i % 2 else skin,
            17,
            4,
        )
    ear = head + p(0.108 * s, 0, -0.031)
    egg(ear + 0.019 * s * X, 0.008, 0.019, 0.027, mask, raw)
    ring(ear + 0.026 * s * X, 0.014 * F, 0.023 * Z, 0.003, mask, skin)
    for j in range(5):
        u = head + p(0.064 * s, 0.096, 0.068 + 0.006 * j)
        arc(
            [u - 0.012 * s * X, u + 0.009 * F, u + 0.011 * s * X - 0.006 * F],
            0.0015,
            mask,
            raw,
            11,
            4,
        )
for i in range(13):
    u = head + p(-0.084 + 0.008 * i, 0.094 + 0.002 * i, 0.066 + 0.002 * i)
    arc(
        [u - 0.01 * Z, u + 0.009 * F, u + 0.013 * Z - 0.004 * F],
        0.0013,
        mask,
        strap,
        9,
        4,
    )
    egg(u - 0.009 * Z, 0.002, 0.002, 0.002, mask, blood, 8)
for j in range(63):
    u = head + p(rf(-0.08, 0.083), rf(-0.086, 0.017), rf(0.113, 0.152))
    arc(
        [
            u,
            u + p(rf(-0.091, 0.041), 0.078, 0.123),
            u + p(-0.167, -0.079, 0.077),
            u + p(-0.178, -0.144, -0.05),
            u + p(-0.143, -0.154, 0.016),
        ],
        lambda t: 0.0026 * (1 - t * t),
        mask,
        silver if j % 3 else chalk,
        31,
        4,
    )
linen = patina("Theatre gauze", (0.373, 0.214, 0.098), 0.847, 0, 0.496)
dirty = patina("Phlegm", (0.307, 0.154, 0.031), 0.623, 0, 0.497)
apron = patina("Cracked leather", (0.099, 0.019, 0.006), 0.651, 0, 0.614)
cobalt = patina("Blue enamel", (0.008, 0.023, 0.189), 0.198, 0.271, 0.163)


def cloth(t, v):
    a = tau * v
    z, r, d, o = profile(
        [
            (0.391, 0.323, 0.254, -0.013),
            (0.699, 0.281, 0.211, 0.003),
            (0.984, 0.192, 0.157, 0.024),
            (1.167, 0.137, 0.113, 0.039),
            (1.362, 0.161, 0.156, 0.056),
            (1.482, 0.186, 0.117, 0.051),
            (1.566, 0.082, 0.097, 0.052),
        ],
        t,
    )
    k = 0.014 * cos(23 * a + 3 * t) + 0.009 * sin(48 * a + 9 * t)
    w = (
        mix("Root", "Chest", ease((t - 0.31) / 0.41))
        if t > 0.31
        else mix("Root", f"Coat.{1 if sin(a)>0 else -1}", ease(1 - t / 0.31))
    )
    return (
        p(
            (r + k) * sin(a),
            o + (d + k) * cos(a),
            z + 0.037 * sin(23 * a + 8 * t) * (1 - t) ** 6,
        ),
        w,
        (t, v),
    )


grid(45, 146, cloth, linen)
for i in range(94):
    u, w, _ = cloth(0, i / 94)
    arc(
        [u, u + p(0.013, 0, -0.03), u + p(rf(-0.02, 0.02), -0.008, rf(-0.091, -0.034))],
        lambda t: 0.014 * (1 - t),
        w,
        linen if i % 5 else blood,
        7,
        5,
    )
arc([chest + 0.214 * Z, head - 0.113 * Z, head], 0.064, body, skin, 15, 18)
for i in range(5):
    ring(
        p(0, 0.06, 1.482 + 0.021 * i),
        (0.132 - 0.009 * i) * X,
        0.109 * Y + 0.024 * Z,
        0.018,
        body,
        linen,
        26,
        7,
    )


def leather(t, v, n):
    a = (v - 0.5) * (2.231 - 0.413 * t - 0.317 * n)
    u, w, _ = cloth(0.119 + 0.718 * t + 0.053 * n, a / tau)
    return (
        u
        + p(0.028 * sin(a), 0.044 * cos(a) + 0.013 * n, 0.025 * (v - 0.5) * (-1) ** n),
        w,
        (v, t),
    )


for n in range(2):
    grid(39, 33, lambda t, v: leather(t, v, n), apron if n == 0 else hide)
    for j in range(14):
        u, w, _ = leather(0.024, (j + 0.5) / 14, n)
        stud(u, F, 0.008, w, brass)
    for s in sides:
        for j in range(23):
            u, w, _ = leather(j / 23, 0.5 + 0.475 * s, n)
            stud(u, F, 0.006, w, brass if j % 4 else iron)
for s in sides:
    u = leather(1, 0.5 + 0.435 * s, 1)[0]
    arc(
        [
            u,
            p(s * 0.137, 0.166, 1.498),
            p(s * 0.157, 0.051, 1.566),
            p(s * 0.149, -0.161, 1.47),
            p(0.101 * s, -0.14, 1.066),
        ],
        0.024,
        body,
        apron,
        23,
        7,
    )
    ring(u + 0.022 * F, 0.027 * X, 0.036 * Z, 0.005, body, brass)
    a, k, b = legs[s]
    top, low, foot = [group(f"{q}.{s}") for q in ("Thigh", "Shin", "Foot")]
    arc([a, k], lambda t: 0.083 + 0.011 * sin(t * 21), top, hide, 21, 13)
    egg(k, 0.081, 0.073, 0.076, low, apron)
    if s < 0:
        post(k, b, 0.081, low, hide, 19, 0.059)
        for j in range(17):
            u = b.lerp(k, 0.09 + j * 0.049)
            arc(
                [
                    u + p(-0.056, 0.051, 0),
                    u + p(0.018, 0.081, 0.014),
                    u + p(0.051, 0.046, 0.024),
                ],
                0.004,
                low,
                strap,
                8,
                4,
            )
            stud(u + p(-0.049, 0.053, 0.003), F, 0.006, low, brass)
        egg(b + p(0, 0.059, -0.04), 0.089, 0.159, 0.069, foot, hide, 23)
        egg(b + p(0, 0.059, -0.081), 0.093, 0.17, 0.037, foot, strap, 22)
        for i in range(13):
            a = i * pi / 13
            stud(
                b + p(0.087 * cos(a), 0.056 + 0.154 * sin(a), -0.044),
                X * cos(a) + F * sin(a),
                0.009,
                foot,
                brass,
            )
    else:
        post(k, k.lerp(b, 0.456), 0.071, low, rust, 20, 0.052)
        post(k, b, 0.021, low, steel)
        for j in [0.303, 0.369, 0.431, 0.853, 0.91]:
            ring(k.lerp(b, j), 0.061 * X, 0.057 * Y, 0.012, low, brass)
        tube(
            lambda t: k.lerp(b, 0.411 + 0.51 * t)
            + 0.043 * (X * sin(41 * t) + F * cos(41 * t)),
            0.012,
            group("Spring"),
            iron,
            132,
            6,
        )
        for j in sides:
            post(
                b + 0.024 * j * X,
                b + p(0.043 * j, 0.036, -0.101),
                0.032,
                foot,
                rust,
                9,
                0.041,
            )
            post(
                b + p(0.043 * j, 0.036, -0.101),
                b + p(0.043 * j, 0.036, -0.1226),
                0.043,
                foot,
                iron,
                9,
                0.046,
            )
        egg(b, 0.066, 0.061, 0.041, foot, iron)
        post(b - 0.071 * X, b + 0.071 * X, 0.031, foot, brass, 11)
for j in range(2):
    ring(
        p(0, 0.041, 1.086 + 0.038 * j),
        0.204 * X,
        0.187 * Y + 0.025 * Z,
        0.021,
        waist,
        hide,
    )
for i in range(6):
    n = f"Chime.{i}"
    a = rig.data.bones[n].head_local
    w = group(n)
    arc([a + 0.156 * Z - 0.113 * F, a + 0.099 * Z - 0.039 * F, a], 0.006, waist, thread)
    arc([a, a - 0.091 * Z], 0.006, w, thread)
    ring(a, 0.012 * X, 0.013 * Z, 0.004, waist, brass)
    post(a - 0.096 * Z, a - 0.139 * Z, 0.019, w, brass, 12, 0.032)
    ring(a - 0.139 * Z, 0.031 * X, 0.031 * Y, 0.005, w, bright)
    bead(a - 0.146 * Z, 0.009, w, iron)
for j in range(4):
    u = p(0.036 * j - 0.046, 0.257, 1.198)
    post(u, u + 0.173 * Z, 0.012, body, steel if j % 2 else amber)
    ring(u + 0.17 * Z, 0.017 * F, 0.017 * X, 0.007, body, brass)
    post(u, u + 0.064 * Z, 0.021, body, apron)
for s in sides:
    arc(
        [
            p(0.153 * s, 0.058, 1.564),
            p(0.128 * s, 0.191, 1.466),
            p(0.136 * s, 0.226, 1.369),
            p(0.121 * s, 0.201, 1.103),
        ],
        0.021,
        body,
        hide,
        29,
        7,
    )
    for j in range(4):
        stud(p(0.133 * s, 0.228, 1.356 + 0.028 * j), F, 0.007, body, brass)
for i in range(71):
    a = rf(0.03, 0.81)
    v = rf(0.031, 0.923)
    u, w, _ = leather(a, v, 1)
    r = rf(0.001, 0.009)
    egg(u, 0.76 * r, 0.004, r, w, blood, 7)
a, k, b = arms[-1]
arm, low, hand = [group(f"{n}.-1") for n in ("Arm", "Forearm", "Hand")]
egg(a, 0.091, 0.096, 0.081, arm, linen)
arc([a, k], lambda t: 0.077 + 0.013 * cos(21 * t), arm, linen, 25, 17)
for i in range(43):
    u = k + p(rf(-0.062, 0.062), rf(-0.045, 0.041), rf(-0.013, 0.081))
    arc(
        [u, u + p(-0.037, -0.059, -0.12), u + p(-0.016, -0.107, rf(-0.284, -0.117))],
        lambda t: 0.017 * (1 - t),
        arm,
        linen if i % 5 else blood,
        12,
        5,
    )
egg(k, 0.049, 0.059, 0.051, low, skin)
arc(
    [k, k + 0.114 * Z, b],
    lambda t: 0.044 - 0.018 * t + 0.009 * sin(4 * t),
    low,
    skin,
    16,
    13,
)
egg(b, 0.031, 0.034, 0.058, hand, skin)
# Chipped listening dish supported between fingertips and thumb.
normal = p(0.662, 0.749, 0.046).normalized()
across = Z.cross(normal)
u = cup + 0.111 * across
w = group("Saucer")


def dish(t, v):
    r, d = profile(
        [
            (0.001, -0.032),
            (0.072, -0.029),
            (0.124, 0.011),
            (0.126, 0.022),
            (0.118, 0.023),
            (0.071, -0.014),
            (0.001, -0.017),
        ],
        t,
    )
    d -= 0.022 * gauss(v - 0.29, t - 0.435, 0.026, 0.16)
    return u + normal * d + r * (across * sin(v * tau) + Z * cos(v * tau)), w, (v, t)


grid(29, 63, dish, cobalt)
ring(u + 0.018 * normal, 0.123 * across, 0.123 * Z, 0.004, w, brass, 47)
for i in range(31):
    a = rf(0, tau)
    stud(
        u + 0.022 * normal + 0.119 * (across * sin(a) + Z * cos(a)),
        normal,
        rf(0.002, 0.007),
        w,
        dirty,
    )
for i in range(4):
    o = cup + Z * (i - 1.5) * 0.024
    arc(
        [
            o - 0.026 * normal,
            o - 0.041 * across,
            o + 0.049 * normal,
            o + 0.044 * across + 0.028 * normal,
        ],
        0.009,
        hand,
        skin,
        16,
        8,
    )
    egg(o + 0.041 * across + 0.036 * normal, 0.008, 0.004, 0.007, hand, enamel, 10)
arc(
    [cup - 0.052 * Z, cup - 0.067 * normal, cup + 0.068 * across - 0.047 * normal],
    0.013,
    hand,
    skin,
)
a, k, b = arms[1]
arm, low, hand = [group(f"{n}.1") for n in ("Arm", "Forearm", "Hand")]
egg(a, 0.085, 0.082, 0.082, arm, skin)
ring(a - 0.043 * Z, 0.076 * X, 0.072 * F, 0.011, arm, blood)
for i in range(11):
    d = X * cos(i * 0.57) + F * sin(i * 0.57)
    u = a + 0.078 * d - 0.04 * Z
    arc([u - 0.012 * Z, u + 0.014 * d, u + 0.022 * Z], 0.003, arm, strap, 6, 4)
for j, (start, end, n) in enumerate([(a, k, arm), (k, b, low)]):
    v = (end - start).normalized()
    x = v.orthogonal().normalized()
    y = v.cross(x)
    for i in range(3):
        d = 0.034 * (cos(i * tau / 3) * x + sin(i * tau / 3) * y)
        post(start + d, end + d, 0.017, n, bright)
        post(start + d, start.lerp(end, 0.59) + d, 0.026, n, brass if i else iron)
        ring(start.lerp(end, 0.589) + d, 0.026 * x, 0.026 * y, 0.005, n, steel)
    for i in range(9):
        o = start.lerp(end, 0.56 + 0.016 * i)
        ring(
            o,
            x * 0.071,
            y * 0.07 + 0.008 * v * cos(i),
            0.009,
            n,
            blood if i % 3 == 0 else linen,
        )
    o = start.lerp(end, 0.89)
    ring(o, 0.061 * x, 0.061 * y, 0.016, n, rust)
post(k - 0.083 * X, k + 0.083 * X, 0.074, low, iron, 19)
flange(k + 0.073 * X, X, 0.069, 0.031, low, brass)
post(b + 0.061 * Z, b - 0.086 * Z, 0.067, hand, rust, 9, 0.077)
ring(b, 0.067 * X, 0.067 * Y, 0.009, hand, linen)
for i in range(5):
    u = rig.data.bones[f"Tine.{i}"].head_local
    n = group(f"Tine.{i}")
    post(u, u - 0.125 * Z, 0.012, n, brass, 9)
    for j in range(3):
        ring(u - Z * (0.018 + j * 0.034), 0.013 * X, 0.013 * Y, 0.004, n, steel, 9)
    n = group(f"Claw.{i}")
    v = u - 0.125 * Z
    egg(v, 0.016, 0.019, 0.018, n, brass)
    arc(
        [v, v - 0.082 * Z, v + p(0, -0.039, -0.122), v + p(0, -0.065, -0.101)],
        lambda t: 0.013 * (1 - t**3),
        n,
        bright,
        13,
        7,
    )
w = group("Bellows")
for j in range(8):
    a = engine + 0.051 * j * Z
    post(a, a + 0.026 * Z, 0.146, w, apron, 21, 0.177)
    post(a + 0.026 * Z, a + 0.051 * Z, 0.177, w, hide, 21, 0.146)
for j in [0, 4, 8]:
    a = engine + 0.051 * j * Z
    ring(a, 0.165 * X, 0.165 * Y, 0.021, w, brass, 27)
    for i in range(17):
        d = X * cos(i * tau / 17) + Y * sin(i * tau / 17)
        stud(a + 0.182 * d, d, 0.008, w, iron)
post(engine + 0.398 * Z, engine + 0.47 * Z, 0.169, w, rust, 23, 0.117)
a = engine + p(0.063, 0, 0.527)
post(a - 0.093 * Z, a + 0.042 * Z, 0.043, w, brass)
w = group("Chimney")
post(a, a + 0.119 * Z, 0.041, w, iron)
for i in range(3):
    ring(a + Z * (0.092 + i * 0.012), 0.045 * X, 0.045 * Y, 0.008, w, brass)
for s in sides:
    w = group(f"Hose.{s}")
    start = rig.data.bones[f"Hose.{s}"].head_local
    pts = [
        start,
        p(0.139 * s, 0.139, 1.495),
        p(0.149 * s, 0.227, 1.412),
        p(0.204 * s, 0.171, 1.512),
        p(0.231 * s, -0.027, 1.634),
        engine + p(0.091 * s, 0, 0.397),
    ]
    arc(pts, 0.023, w, iron, 59, 8)
    for i in range(42):
        t = i / 42
        d = (path(pts, t + 0.011) - path(pts, t)).normalized()
        x = d.orthogonal().normalized()
        ring(path(pts, t), x * 0.025, d.cross(x) * 0.025, 0.005, w, brass, 11, 5)
for i in range(3):
    w = group(f"Note.{i}")
    ring(cup, 0.178 * X, 0.178 * Z, 0.009, w, amber, 34)
    for j in range(7):
        d = Q(Y, j * tau / 7) @ X
        post(cup + 0.149 * d, cup + 0.205 * d, 0.009, w, sun, 6)
h.finish("The old furnace dialect")
counts = dict(Idle=114, Move=46, Attack=100, Hit=30, Victory=116, Yield=84)


def pose(name, t, q, key, beat):
    count = beat("Attack", 0.023, 0.222, 0.247, 0.351)
    pour = beat("Attack", 0.234, 0.435, 0.501, 0.853)
    recoil = beat("Hit", 0, 0.214, 0.315, 0.836)
    win = beat("Victory", 0.067, 0.326, 0.693, 0.957)
    fall = beat("Yield", 0.06, 0.961)
    walk = float(name == "Move")
    shift = p(
        0.029 * walk * sin(q),
        0.109 * pour - 0.086 * recoil,
        0.014 * cos(q)
        - 0.087 * fall
        - 0.037 * walk * (1 + cos(2 * q))
        - 0.073 * recoil,
    )
    key("Root", Q(), shift)
    rot = Q(Z, 0.084 * sin(q) + -0.41 * pour + 0.184 * count + 0.171 * recoil) @ Q(
        X, 0.123 * pour - 0.14 * win + 0.339 * fall
    )
    key("Chest", rot)
    key(
        "Head",
        Q(Z, 0.146 * cos(q) + 0.147 * count + 0.215 * pour)
        @ Q(X, -0.033 + 0.055 * sin(q) - 0.151 * count - 0.16 * win + 0.207 * pour),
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
            Q(X, -0.097 - 0.381 * walk * max(0, -cos(phase)) - 0.318 * fall),
        )
        key(f"Lens.{s}", Q(Y, s * (0.226 * sin(q) + 1.74 * pour + 0.47 * count)))
        key(f"Hose.{s}", Q(X, 0.043 * sin(q + s) + 0.117 * count))
    key("Bellows", Q(Y, 0.028 * sin(q) - 0.058 * pour), Z * 0.014 * cos(q * 2))
    key("Chimney", Q(X, 0.065 * sin(3 * q)), Z * (0.042 * sin(3 * q) - 0.048 * pour))
    key("Spring", Q(Z, 0.372 * sin(2 * q) + 0.532 * pour), Z * 0.008 * sin(2 * q))
    for s, (a, k, b) in arms.items():
        dest = b + p(0.016 * sin(q), -0.046 * s * walk * cos(q), 0.013 * sin(q))
        if s < 0:
            wrist = Q(Z, 0.094 * sin(q) + 0.593 * pour - 0.241 * count)
            dest += (
                p(0.124, 0.351, -0.238) * pour
                + p(0.019, -0.05, 0.017) * count
                + 0.087 * win * Z
                - 0.227 * Z * fall
            )
        else:
            wrist = Q(X, -0.147 * cos(q) - 1.56 * pour - 0.61 * win) @ Q(
                Y, 0.134 * sin(q) + 0.109 * count
            )
            dest += (
                p(-0.182, 0.361, 0.413) * pour
                + 0.528 * win * Z
                + p(0.126, -0.187, 0.207) * count
            )
        origin = chest + rot @ (a - chest)
        top, low, extra = solve(a, k, b, origin, dest, s * X - 0.381 * Z + 0.351 * Y)
        key(f"Arm.{s}", rot.inverted() @ top, rot.inverted() @ extra)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", wrist, dest - b)
    key("Saucer", Q())
    for i in range(5):
        pinch = beat(
            "Attack",
            0.256 + i * 0.024,
            0.425 + i * 0.026,
            0.529 + i * 0.026,
            0.739 + 0.023 * i,
        )
        key(
            f"Tine.{i}",
            Q(X, 0.054 * sin(q + i) - 0.307 * count + 0.139 * pinch)
            @ Q(Y, 0.077 * (2 - i) * pinch),
        )
        key(f"Claw.{i}", Q(X, 0.33 + 0.193 * sin(q + i) + 0.716 * count - 0.45 * pinch))
    for i in range(6):
        key(
            f"Chime.{i}",
            Q(Y, 0.168 * sin(2 * q + i) + 0.364 * pour)
            @ Q(X, -0.16 + 0.127 * sin(q + i) - 0.144 * walk),
        )
    for i in range(3):
        chord = beat(
            "Attack",
            0.314 + 0.056 * i,
            0.47 + 0.05 * i,
            0.471 + 0.05 * i,
            0.479 + 0.05 * i,
        )
        key(
            f"Note.{i}",
            Q(Z, -0.593 * pour) @ Q(Y, 1.674 * chord),
            p(-0.71, 1.611, -0.259) * chord,
        )
        note = rig.pose.bones[f"Note.{i}"]
        note.scale = (0.0001 + 1.13 * chord,) * 3
        note.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
