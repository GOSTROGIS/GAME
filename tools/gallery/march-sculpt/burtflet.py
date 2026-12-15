"""Burt Flet • The Washhouse Kin. Blender 4.3 -- burt_flet/model.glb.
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
rng = random.Random(82021)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Burt Flet", bpy.data.armatures.new("The Washhouse Kin")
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
head = p(0.006, 0.066, 1.683)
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
    b = p(0.201 * s, -0.038 - 0.104 * s, 0.123)
    legs[s] = a, k, b
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b + 0.166 * F, f"Shin.{s}")
    a = p(0.258 * s, 0.011, 1.475)
    k = p(s * 0.445, 0.142, 1.206 + 0.009 * s)
    b = p(-0.033 + 0.396 * s, 0.414 + 0.028 * s, 1.163 + 0.034 * s)
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.093 * F, "Root")
    joint(
        f"Eye.{s}", head + p(s * 0.047, 0.098, 0), head + p(s * 0.047, 0.147, 0), "Head"
    )
    u = p(0.129 * s, 0.018, 0.956)
    joint(f"Coat.{s}", u, u - 0.417 * Z, "Root")
for s in sides:
    u = head + p(s * 0.026, 0.124, -0.063)
    joint(f"Whisker.{s}", u, u + p(0.046 * s, 0.021, -0.053), "Head")
    for j in range(4):
        u = head + p(s * (0.016 + 0.027 * j), 0.133 - 0.005 * j * j, 0.053)
        joint(f"Knock.{s}.{j}", u, u - 0.042 * Z, "Head")
bowl = arms[1][2] + p(-0.008, 0.048, 0.019)
joint("China", bowl, bowl + 0.061 * Z, "Hand.1")
joint("Spare", bowl + 0.061 * Z, bowl + 0.142 * Z, "China")
grip = arms[-1][2] + p(0, 0.069, 0)
joint("Ring", grip, grip - 0.186 * Z, "Hand.-1")
lion = grip - 0.118 * Z
joint("Lion", lion, lion + 0.105 * F, "Ring")
joint("Growl", lion - 0.032 * Z, lion - 0.121 * Z, "Lion")
for s in sides:
    u = p(0.179 * s, 0.247, 0.907)
    joint(f"Fob.{s}", u, u - 0.162 * Z, "Root")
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
chestnut = patina("Chestnut", (0.093, 0.027, 0.005), 0.752, 0, 0.227)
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


cream = patina("Tarnished damask", (0.37, 0.271, 0.172), 0.714, 0, 0.197)
snow = patina("Grey curls", (0.468, 0.423, 0.356), 0.79, 0, 0.046)


def visage(t, v):
    a = v * tau
    z, r, d, o = profile(
        [
            (-0.216, 0.001, 0.001, 0.079),
            (-0.182, 0.121, 0.121, 0.043),
            (-0.156, 0.129, 0.134, 0.026),
            (-0.139, 0.123, 0.116, 0.029),
            (-0.096, 0.127, 0.138, 0.019),
            (-0.047, 0.137, 0.14, 0.013),
            (-0.012, 0.129, 0.119, 0.009),
            (0.03, 0.137, 0.135, 0.001),
            (0.11, 0.122, 0.109, -0.008),
            (0.153, 0.099, 0.091, -0.009),
            (0.185, 0.046, 0.043, 0),
            (0.19, 0.001, 0.001, 0),
        ],
        t,
    )
    x = r * sin(a)
    y = (
        o
        + d * cos(a)
        + max(0, cos(a)) ** 3
        * (
            0.015 * gauss(abs(x) - 0.071, z + 0.036, 0.033, 0.018)
            - 0.011 * gauss(abs(x) - 0.051, z, 0.032, 0.018)
            - 0.009 * gauss(abs(x) - 0.038 + 0.4 * (z + 0.062), z + 0.062, 0.009, 0.051)
        )
    )
    return head + p(x, y, z), mask, (t, v)


grid(76, 81, visage, skin)
rose = patina("Gin blossom", (0.291, 0.077, 0.049), 0.464, 0, 0.161)


def nose(t, v):
    z, y, w, d = profile(
        [
            (-0.063, 0.157, 0.003, 0.003),
            (-0.049, 0.167, 0.032, 0.036),
            (-0.028, 0.171, 0.027, 0.029),
            (0.004, 0.138, 0.016, 0.029),
            (0.041, 0.119, 0.017, 0.022),
        ],
        t,
    )
    return (
        head + p(0.007 * sin(6 * t) + w * sin(tau * v), y + d * cos(tau * v), z),
        mask,
        (t, v),
    )


grid(36, 32, nose, rose)
egg(head + p(0, 0.133, -0.119), 0.056, 0.046, 0.047, chin, skin)
for j in sides:
    tube(
        lambda t: head
        + p(
            (t - 0.5) * 0.096,
            0.172 - 0.023 * (2 * t - 1) ** 2,
            -0.089 - 0.014 * (2 * t - 1) ** 2 + 0.005 * j,
        ),
        lambda t: 0.007 * sin(t * pi),
        mask if j > 0 else chin,
        rose,
        18,
        7,
    )
for s in sides:
    egg(head + p(0.026 * s, 0.159, -0.049), 0.018, 0.017, 0.013, mask, rose)
    egg(head + p(0.026 * s, 0.171, -0.056), 0.008, 0.006, 0.004, mask, blood)
    e = head + p(0.049 * s, 0.117, 0.003)
    w = group(f"Eye.{s}")
    egg(e, 0.023, 0.017, 0.016, w, enamel, 24)
    bead(e + p(0.002 * s, 0.012, 0.001), 0.012, w, fog)
    bead(e + p(0.003 * s, 0.021, 0.001), 0.007, w, pitch)
    bead(e + p(0.003, 0.027, 0.005), 0.002, w, pearl)
    for j in sides:

        def lid(t):
            return e + p(
                0.028 * s * (2 * t - 1),
                0.018 - 0.018 * t + 0.009 * sin(pi * t),
                0.009 * j * sin(pi * t) - 0.004 * t,
            )

        tube(lid, 0.006, mask, skin, 22, 7)
        tube(lambda t: lid(t) + 0.005 * F, 0.0017, mask, hide, 23, 6)
    for i in range(4):
        u = rig.data.bones[f"Knock.{s}.{i}"].head_local
        w = group(f"Knock.{s}.{i}")
        egg(u, 0.016, 0.021, 0.022, w, skin)
        egg(u + p(0, 0.011, -0.016), 0.015, 0.016, 0.018, w, skin)
        egg(u + p(0.001, 0.025, -0.016), 0.01, 0.004, 0.011, w, cream)
        for j in range(2):
            arc(
                [
                    u + p(-0.011, 0.016, 0.007 * j),
                    u + p(0, 0.022, 0.003 + 0.007 * j),
                    u + p(0.011, 0.016, 0.007 * j),
                ],
                0.001,
                w,
                hide,
            )
        arc(
            [
                e + p(-0.023 * s, 0.015, -0.013 - 0.003 * i),
                e + p(0.009 * s, 0.016, -0.019 - 0.005 * i),
                e + p(0.047 * s, -0.024, -0.021 - 0.002 * i),
            ],
            0.00094,
            mask,
            hide,
            17,
            5,
        )
    for i in range(141):
        u = head + p(rf(0, 0.023) * s, 0.161, rf(-0.075, -0.056))
        arc(
            [
                u,
                u + p(0.017 * s, 0.021, -0.006),
                head + p(s * rf(0.041, 0.062), 0.149, rf(-0.099, -0.077)),
                head + p(s * rf(0.065, 0.076), 0.136, rf(-0.148, -0.103)),
            ],
            lambda t: 0.0039 * (1 - t * t),
            group(f"Whisker.{s}"),
            rng.choice([soot, strap, wool]),
            19,
            5,
        )
    egg(head + p(0.131 * s, 0.004, -0.031), 0.028, 0.023, 0.044, mask, skin)
    for i in range(219):
        phase, length = rf(0, tau), rf(0.086, 0.151)
        u = head + p(rf(0.099, 0.132) * s, rf(-0.084, 0.072), rf(-0.036, 0.076))
        tube(
            lambda t: u
            + p(
                s * (0.034 * t + 0.009 * sin(12 * t + phase)),
                0.033 * t + 0.013 * sin(9 * t + phase),
                -length * t + 0.021 * t * t,
            ),
            lambda t: 0.0032 * (1 - t * t),
            mask,
            rng.choice([silver, snow, snow, wool]),
            23,
            5,
        )
pine = patina("Bottle green", (0.019, 0.037, 0.021), 0.759, 0, 0.161)
lace = patina("Soft cotton", (0.467, 0.344, 0.234), 0.811, 0, 0.16)
shoe = patina("Burgundy velvet", (0.074, 0.009, 0.008), 0.694, 0, 0.242)


def jacket(t, v):
    a = tau * v
    z, r, d, o = profile(
        [
            (0.873, 0.24, 0.207, 0.012),
            (0.968, 0.306, 0.271, 0.021),
            (1.138, 0.338, 0.34, 0.041),
            (1.24, 0.32, 0.3, 0.026),
            (1.384, 0.276, 0.229, 0.032),
            (1.474, 0.244, 0.179, 0.033),
            (1.543, 0.114, 0.143, 0.052),
        ],
        t,
    )
    f = 0.008 * sin(11 * a + 25 * t)
    return (
        p(sin(a) * (r + f), o + cos(a) * (d + f), z),
        mix("Root", "Chest", ease(t * 1.52)),
        (t, v),
    )


grid(51, 86, jacket, cream)
arc([chest + 0.201 * Z, head - 0.071 * Z, head], 0.123, body, skin, 19, 19)
for j in range(9):
    u, w, _ = jacket(0.036 + j * 0.102, 0.001)
    stud(u, F, 0.015, w)
for s in sides:

    def cloth(t, v):
        a = s * (0.791 + 0.17 * sin(pi * t) + 2.471 * v)
        u, w, _ = jacket(t, a / tau)
        return u + p(0.044 * sin(a), 0.042 * cos(a), 0.011), w, (t, v)

    grid(53, 44, cloth, pine)
    grid(54, 3, lambda t, v: cloth(t, 0.021 + 0.007 * v), brass)
    for i in range(9):
        u, w, _ = cloth(0.153 + i * 0.087, 0.041)
        stud(u, F, 0.016, w)
        for j in sides:
            egg(u + p(0.011 * s, 0.008, j * 0.026), 0.008, 0.006, 0.017, w, brass)

    def trail(t, v):
        a = s * (0.996 + 2.232 * v)
        d = 0.397 - 0.108 * t + 0.021 * sin(19 * a + 3 * t)
        z = (
            0.8
            + 0.127 * cos(a)
            + 0.293 * (cos(a) - 0.481) * (1 - t)
            + 0.164 * t
            - 0.091 * cos(a) * t
        )
        return (
            p(d * sin(a), 0.031 + d * cos(a), z),
            mix("Root", f"Coat.{s}", ease(1 - t)),
            (t, v),
        )

    grid(38, 65, trail, pine)
    grid(4, 65, lambda t, v: trail(0.039 + 0.014 * t, v), brass)
    arc(
        [
            p(0.077 * s, 0.228, 1.454),
            p(0.061 * s, 0.254, 1.501),
            p(0.093 * s, 0.206, 1.493),
            p(0.03 * s, 0.226, 1.487),
            p(0.063 * s, 0.315, 1.352),
        ],
        0.027,
        body,
        lace,
        26,
        11,
    )
    a, k, b = legs[s]
    thigh, shin, foot = [group(f"{n}.{s}") for n in ("Thigh", "Shin", "Foot")]
    arc([a, k], lambda t: 0.142 + 0.018 * sin(22 * t) - 0.032 * t, thigh, strap, 32, 21)
    egg(k, 0.121, 0.119, 0.12, shin, strap)
    arc([k, b], lambda t: 0.083 + 0.009 * cos(41 * t) - 0.025 * t, shin, cream, 43, 19)
    for i in range(3):
        ring(k.lerp(b, 0.104 + 0.061 * i), 0.099 * X, 0.101 * Y, 0.023, shin, hide)
    u = b + p(0, 0.069, -0.039)
    egg(u, 0.096, 0.171, 0.069, foot, shoe, 24)
    egg(u - 0.041 * Z, 0.099, 0.179, 0.038, foot, strap, 24)
    for j in sides:
        ring(
            u + p(j * 0.042, 0.072, 0.061),
            0.041 * X,
            0.019 * Y + 0.006 * Z,
            0.008,
            foot,
            brass,
            17,
            6,
        )
    a, k, b = arms[s]
    arm, low, hand = [group(f"{n}.{s}") for n in ("Arm", "Forearm", "Hand")]
    egg(a, 0.114, 0.117, 0.106, arm, pine)
    arc([a, k], lambda t: 0.118 + 0.014 * cos(t * 18), arm, pine, 23, 18)
    egg(k, 0.108, 0.11, 0.119, low, pine)
    arc([k, b], lambda t: 0.096 + 0.014 * sin(17 * t), low, pine, 24, 16)
    for j in range(5):
        u = k.lerp(b, 0.661 + 0.061 * j)
        post(
            u,
            u + 0.025 * F,
            0.117 if j < 4 else 0.102,
            low,
            [brass, pine, pine, brass, lace][j],
            25,
        )
    egg(b, 0.064, 0.061, 0.052, hand, skin)
    for i in range(4):
        u = b + p(0.033 - 0.023 * i, 0.028, 0.029 if s < 0 else -0.032)
        arc(
            [
                u,
                u + p(0.004, 0.048, -0.011),
                u + p(0.004, 0.067, -0.041 if s < 0 else 0.052),
                u + p(0.003, 0.051, -0.061 if s < 0 else 0.071),
            ],
            0.015,
            hand,
            skin,
            18,
            8,
        )
    arc([b, b + p(0.061, 0.057, 0.023), b + p(0.051, 0.091, 0.038)], 0.021, hand, skin)
for j in range(3):
    ring(p(0, 0.019, 0.916 + 0.027 * j), 0.309 * X, 0.29 * Y, 0.022, waist, hide, 46, 8)
for s in sides:
    for i in range(23):
        u, w, _ = cloth(0.133 + 0.032 * i, 0.945 - 0.246 * i / 22)
        stud(u, Y, 0.006, w, brass)
for s in sides:
    u = p(0.179 * s, 0.247, 0.907)
    w = group(f"Fob.{s}")
    ring(u, 0.037 * X, 0.049 * Z, 0.009, w, brass)
    if s > 0:
        post(u - 0.041 * Z, u - 0.103 * Z, 0.037, w, brass, 9)
        egg(u - 0.132 * Z, 0.043, 0.026, 0.052, w, brass)
        for j in range(4):
            a = u + p((j - 1.5) * 0.017, 0, -0.149)
            arc([a, a + p(0, 0.015, -0.045), a + p(0, -0.007, -0.073)], 0.009, w, brass)
    else:
        for i in range(6):
            v = u + p((i - 3) * 0.031, 0.009 * sin(i), -0.101 - 0.018 * cos(2 * i))
            ring(v, 0.021 * X, 0.031 * Z, 0.006, w, brass)
            post(u - 0.026 * Z, v + 0.025 * Z, 0.005, w, brass)
            post(v - 0.027 * Z, v - 0.157 * Z, 0.009, w, brass)
            for j in range(3):
                a = v - (0.121 + j * 0.014) * Z
                post(a, a - 0.021 * X, 0.006, w, brass)
for j in range(2):
    w = group("China" if not j else "Spare")
    u = bowl + 0.073 * j * Z

    def dish(t, v):
        z, r = profile(
            [
                (0, 0.001),
                (0, 0.062),
                (0.024, 0.093),
                (0.071, 0.121),
                (0.106, 0.131),
                (0.106, 0.123),
                (0.042, 0.092),
                (0.017, 0.001),
            ],
            t,
        )
        return u + p(r * cos(v * tau), r * sin(v * tau), z), w, (t, v)

    grid(37, 47, dish, pearl)
    ring(u + 0.105 * Z, 0.13 * X, 0.13 * Y, 0.003, w, brass, 45)
    for i in range(16):
        a = tau * i / 16
        k = u + 0.124 * (F * cos(a) + X * sin(a)) + 0.078 * Z
        bead(k, 0.01, w, blood if j else fog)
        for q in sides:
            bead(k + p(q * 0.011, 0, 0.012), 0.006, w, blood if j else fog)
w = group("Ring")
ring(lion, 0.153 * X, 0.139 * Z, 0.021, w, iron, 51, 13)
w = group("Lion")
egg(lion, 0.086, 0.052, 0.093, w, brass, 24)
for i in range(56):
    a = tau * i / 56
    e = cos(a) * X + sin(a) * Z
    arc(
        [
            lion + 0.036 * F + 0.048 * e,
            lion + 0.069 * F + 0.091 * e,
            lion + 0.038 * F + 0.126 * e + 0.017 * X,
        ],
        lambda t: 0.013 * (1 - t * t),
        w,
        brass,
        14,
        6,
    )
for s in sides:
    egg(lion + p(0.051 * s, 0.054, 0.041), 0.024, 0.023, 0.023, w, brass)
    egg(lion + p(0.038 * s, 0.068, 0.025), 0.015, 0.014, 0.011, w, pitch)
    egg(lion + p(0.038 * s, 0.079, 0.024), 0.009, 0.009, 0.007, w, fire)
    egg(lion + p(0.026 * s, 0.079, -0.017), 0.031, 0.041, 0.023, w, brass)
    post(
        lion + p(0.035 * s, 0.091, -0.016),
        lion + p(0.035 * s, 0.096, -0.052),
        0.008,
        w,
        bright,
        9,
        end=0.001,
    )
egg(lion + p(0, 0.088, 0.019), 0.023, 0.022, 0.039, w, brass)
egg(lion + p(0, 0.112, 0.004), 0.02, 0.014, 0.01, w, iron)
egg(lion + p(0, 0.069, -0.054), 0.042, 0.054, 0.019, group("Growl"), brass)
h.finish("A knock for Elske")
counts = dict(Idle=114, Move=46, Attack=100, Hit=30, Victory=116, Yield=84)


def pose(name, t, q, key, beat):
    count = beat("Attack", 0.023, 0.218, 0.274, 0.393)
    pour = beat("Attack", 0.312, 0.456, 0.524, 0.876)
    recoil = beat("Hit", 0, 0.214, 0.315, 0.836)
    win = beat("Victory", 0.067, 0.326, 0.693, 0.957)
    fall = beat("Yield", 0.06, 0.961)
    walk = float(name == "Move")
    one = beat("Attack", 0.132, 0.353, 0.356, 0.478)
    two = beat("Attack", 0.471, 0.617, 0.621, 0.852)
    hit = one * 0.834 + two
    shift = p(
        0.023 * walk * sin(q),
        0.257 * hit - 0.083 * recoil,
        0.009 * cos(q)
        - 0.038 * fall
        - 0.033 * walk * (1 + cos(2 * q))
        - 0.055 * recoil,
    )
    key("Root", Q(), shift)
    rot = Q(Z, 0.053 * sin(q) + 0.288 * hit - 0.22 * count + 0.16 * recoil) @ Q(
        X, 0.24 * hit - 0.14 * win + 0.141 * fall
    )
    key("Chest", rot)
    key(
        "Head",
        Q(Z, 0.133 * cos(q) + 0.251 * count + 0.132 * hit)
        @ Q(X, -0.163 + 0.064 * sin(q) - 0.17 * count - 0.192 * win + 0.281 * hit),
    )
    key("Jaw", Q(X, -0.045 * sin(q) - 0.113 * count - 0.138 * hit))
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
            Q(X, -0.097 - 0.121 * walk * max(0, -cos(phase)) - 0.022 * fall),
        )
        key(f"Eye.{s}", Q(Z, 0.137 * cos(2 * q) + 0.192 * count))
        key(f"Whisker.{s}", Q(X, 0.12 * sin(q + s) + 0.27 * hit))
        key(
            f"Fob.{s}",
            Q(X, -0.148 + 0.094 * cos(q + s) - 0.491 * hit) @ Q(Y, 0.096 * sin(q)),
        )
        for j in range(4):
            key(f"Knock.{s}.{j}", Q(X, 0.131 * cos(q * 3 + j) + 0.341 * hit))
    for s, (a, k, b) in arms.items():
        if s < 0:
            delta = p(
                0.031 * sin(q) + 0.394 * hit - 0.083 * count,
                -0.139 * count + 0.508 * hit,
                0.022 * cos(q)
                + 0.167 * count
                + 0.124 * hit
                + 0.448 * win
                - 0.203 * fall,
            )
            hand = Q(Y, 0.122 * sin(q) + 0.199 * count) @ Q(
                X, 0.094 * sin(q) - 0.196 * hit
            )
        else:
            delta = p(
                0.023 * sin(q) + 0.112 * hit,
                0.022 * cos(q) + 0.091 * hit,
                0.018 * sin(q) - 0.096 * hit + 0.16 * win - 0.112 * fall,
            )
            hand = Q(Z, -0.18 + 0.093 * cos(q)) @ Q(Y, -0.041 + 0.047 * sin(q))
        dest = b + delta
        origin = chest + rot @ (a - chest)
        top, low, extra = solve(a, k, b, origin, dest, s * X - 0.62 * Z + 0.066 * Y)
        key(f"Arm.{s}", rot.inverted() @ top, rot.inverted() @ extra)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", hand, delta)
    key(
        "Spare", Q(Y, 0.106 * cos(q) + 0.386 * hit) @ Q(X, 0.131 * win), 0.054 * hit * Z
    )
    key("Lion", Q(X, 0.123 * sin(q) - 0.312 * count + 0.107 * hit))
    key("Growl", Q(X, -0.158 + 0.123 * cos(q) - 0.72 * hit))


bake(rig, tuple(counts.values()), pose)
