"""Matty Wickes • The Fen Post. Blender 4.3 -- matty_wickes/model.glb.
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
rng = random.Random(61885)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new("Matty Wickes", bpy.data.armatures.new("Fen Post"))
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
basket = p(0, -0.361, 1.253)
joint("Basket", basket, basket + 0.591 * Z, "Chest")
for s in sides:
    for j in range(2):
        a = basket + p(s * 0.122, 0, 0.184 + 0.216 * j)
        joint(f"Flame.{s}.{j}", a, a + 0.091 * Z, "Basket")
legs = {}
arms = {}
for s in sides:
    a = p(0.093 * s, -0.005, 0.923)
    k = p(0.115 * s, 0.069 - 0.039 * s, 0.543)
    b = p(0.174 * s, -0.038 - 0.104 * s, 0.123)
    legs[s] = a, k, b
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b + 0.166 * F, f"Shin.{s}")
    a = p(0.202 * s, 0.051, 1.503)
    k = p(s * 0.322, 0.147, 1.221)
    b = p(-0.422, 0.348, 1.459) if s < 0 else p(0.383, 0.367, 1.436)
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.093 * F, "Root")
    joint(
        f"Eye.{s}", head + p(s * 0.047, 0.098, 0), head + p(s * 0.047, 0.147, 0), "Head"
    )
    u = p(0.129 * s, 0.018, 0.956)
    joint(f"Coat.{s}", u, u - 0.417 * Z, "Root")
    for j in range(4):
        u = p(0.123 * s, 0.187, 1.324 - 0.208 * j)
        joint(f"Mail.{s}.{j}", u, u + 0.097 * Z, "Chest" if j < 2 else f"Coat.{s}")
grip = arms[-1][2]
cup = arms[1][2] - 0.084 * X
joint("Funnel", grip, grip + 0.391 * Z, "Hand.-1")
joint("Cup", cup, cup + 0.072 * Z, "Hand.1")
for i in range(3):
    u = cup + (0.101 + 0.077 * i) * Z
    joint(f"Drop.{i}", u, u + 0.058 * Z, "Cup")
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


def egg(o, x, y, z, w, m, k=16):
    oval(o, x * X, y * Y, z * Z, m, w, k, k // 2)


ochre = patina("Tattered oilskin", (0.373, 0.18, 0.029), 0.652, 0, 0.431)
silver = patina("Frosted ends", (0.487, 0.401, 0.293), 0.72)
beard = patina("Bay whiskers", (0.134, 0.043, 0.019), 0.91, 0, 0.221)
scarlet = patina("Madder", (0.137, 0.009, 0.005), 0.821, 0, 0.248)
navy = patina("Boat cloth", (0.017, 0.024, 0.046), 0.87, 0, 0.121)
sea = patina("December sea", (0.04, 0.134, 0.169), 0.26)


def bellcurve(x, z, w, d):
    return exp(-((x / w) ** 2 + (z / d) ** 2))


def face(t, v):
    a = tau * v
    z, r, d, offset = profile(
        [
            (-0.131, 0.001, 0.001, 0.07),
            (-0.118, 0.049, 0.068, 0.051),
            (-0.092, 0.085, 0.09, 0.028),
            (-0.054, 0.098, 0.102, 0.012),
            (-0.027, 0.116, 0.111, 0.012),
            (0.005, 0.112, 0.11, 0.011),
            (0.047, 0.119, 0.119, 0.005),
            (0.106, 0.118, 0.11, -0.012),
            (0.169, 0.069, 0.048, -0.003),
            (0.173, 0.001, 0.001, 0),
        ],
        t,
    )
    x = r * sin(a)
    y = offset + d * cos(a)
    l = abs(x)
    y += max(0, cos(a)) * (
        0.013 * bellcurve(l - 0.074, z + 0.038, 0.037, 0.021)
        - 0.012 * bellcurve(l - 0.046, z, 0.027, 0.015)
        + 0.029 * bellcurve(x, z + 0.071, 0.061, 0.025)
        + 0.017 * bellcurve(x, z - 0.031, 0.079, 0.017)
        - 0.009 * bellcurve(l - 0.041 + 0.35 * (z + 0.067), z + 0.059, 0.007, 0.031)
    )
    return head + p(x, y, z), mask, (v, t)


grid(62, 82, face, skin)
egg(head + p(0, 0.098, -0.104), 0.038, 0.033, 0.025, chin, skin)
arc(
    [
        head + p(0, 0.127, 0.031),
        head + p(-0.002, 0.144, -0.011),
        head + p(0.003, 0.151, -0.035),
    ],
    lambda t: 0.012 + 0.005 * t,
    mask,
    skin,
    22,
    14,
)
egg(head + p(0.003, 0.155, -0.034), 0.019, 0.019, 0.016, mask, skin)

for s in sides:
    egg(head + p(0.018 * s, 0.148, -0.037), 0.015, 0.016, 0.011, mask, skin)
    egg(head + p(0.018 * s, 0.157, -0.045), 0.006, 0.007, 0.004, mask, blood)
    u = head + p(0.047 * s, 0.107, 0.001)
    n = group(f"Eye.{s}")
    egg(u, 0.022, 0.014, 0.014, n, enamel, 24)
    egg(u + p(-s * 0.002, 0.011, 0), 0.009, 0.004, 0.009, n, sea, 14)
    egg(u + 0.016 * F, 0.005, 0.003, 0.006, n, pitch)
    egg(u + p(-0.003, 0.019, 0.003), 0.0017, 0.001, 0.0017, n, silver, 8)
    for j in (-1, 1):

        def lid(t):
            return u + p(
                s * (t - 0.5) * 0.053,
                0.012 - 0.009 * t + 0.006 * sin(t * pi),
                j * (0.003 + 0.009 * sin(t * pi)) + 0.003 * (t - 0.5),
            )

        tube(lid, lambda t: 0.004 + 0.003 * sin(t * pi), mask, skin, 27, 8)
        tube(lambda t: lid(t) + 0.006 * F - j * 0.002 * Z, 0.0012, mask, hide, 21, 5)
    for j in range(2):
        arc(
            [
                u + p(-0.021 * s, 0.012, -0.011),
                u + p(0.006 * s, 0.01, -0.015 - j * 0.004),
                u + p(0.039 * s, -0.01, -0.011 - j * 0.004),
            ],
            0.0014,
            mask,
            scar,
            16,
            5,
        )
    for j in range(22):
        q = u + p(-0.034 * s, 0.016 + rf(-0.004, 0.006), rf(0.008, 0.024))
        arc(
            [q, q + p(0.046 * s, 0.002, 0.008), q + p(0.082 * s, -0.048, 0.001)],
            lambda t: 0.0026 * (1 - 0.951 * t),
            mask,
            silver if j % 6 == 0 else beard,
            12,
            4,
        )
    ear = head + p(0.108 * s, 0, -0.026)
    egg(ear, 0.022, 0.029, 0.045, mask, skin)
    ring(ear + 0.016 * s * X, 0.021 * Y, 0.037 * Z, 0.005, mask, scar)
cream = patina("Fair curls", (0.728, 0.619, 0.483), 0.687)


def grin(t):
    x = (t - 0.5) * 0.097
    return head + p(
        x,
        0.152 - 0.037 * (2 * t - 1) ** 2,
        -0.082 + 0.019 * (2 * t - 1) ** 2 + 0.055 * x,
    )


tube(grin, lambda t: 0.001 + 0.009 * sin(t * pi), mask, pitch, 27, 8)
for j in (1, -1):
    tube(
        lambda t: grin(t) + j * 0.009 * sin(pi * t) * Z + 0.007 * F,
        lambda t: 0.001 + 0.004 * sin(pi * t),
        mask if j == 1 else chin,
        scar,
        24,
        6,
    )
for j in range(8):
    o = grin(0.164 + 0.096 * j) + 0.01 * F + 0.005 * Z
    egg(o, 0.0061, 0.004, 0.004 if j == 4 else 0.0078, mask, enamel, 9)
for s in sides:
    for i in range(19):
        a = rf(0.23, 0.73)
        u = head + p(s * 0.121 * sin(a), 0.014 + 0.109 * cos(a), rf(-0.043, -0.021))
        bead(u, 0.0017, mask, hide)
egg(head + p(-0.013, -0.018, 0.107), 0.121, 0.129, 0.064, mask, silver, 25)
for i in range(235):
    a = rf(-pi, pi)
    b = rf(0.07, 1.657 if abs(a) < 0.91 else 2.511)
    n = p(sin(b) * sin(a), sin(b) * cos(a), cos(b))
    A = n.orthogonal().normalized()
    B = n.cross(A)
    o = head + p(0, -0.012, 0.079) + n * 0.106
    r = rf(0.015, 0.031)
    for j in range(2):

        def curl(t):
            phase = t * 10.54 + 0.24 * j
            return (
                o
                + t * n * 0.073
                - 0.039 * t * t * Z
                + r * (A * sin(phase) + B * cos(phase))
            )

        tube(
            curl,
            lambda t: (0.008 - j * 0.002) * (1 - t**3),
            mask,
            cream if j else silver,
            16,
            4,
        )
for i in range(56):
    a = i * 2.39996
    u = head + p(0.114 * sin(a), 0.121 * cos(a), rf(0.076, 0.114))
    r = rf(0.023, 0.034)
    egg(u, r, r, r, mask, silver if i % 3 else cream, 10)
green = patina("Waxed canvas", (0.061, 0.073, 0.027), 0.79, 0, 0.23)
wader = patina("Wet reed", (0.049, 0.052, 0.027), 0.33, 0, 0.271)
reed = patina("Dry reed", (0.253, 0.103, 0.034), 0.724, 0, 0.159)
ginger = patina("Fox scarf", (0.323, 0.064, 0.009), 0.897, 0, 0.29)
paper = patina("Folded linen", (0.566, 0.407, 0.216), 0.716, 0, 0.124)


def coat(t, v):
    a = tau * v
    z, r, d, o = profile(
        [
            (0.52, 0.284, 0.254, 0.006),
            (0.74, 0.258, 0.209, 0),
            (0.997, 0.181, 0.143, 0.016),
            (1.159, 0.173, 0.135, 0.024),
            (1.414, 0.194, 0.156, 0.052),
            (1.526, 0.207, 0.134, 0.056),
            (1.582, 0.098, 0.109, 0.061),
        ],
        t,
    )
    k = 0.01 * (1 - t) * sin(19 * a + 2 * t) + 0.007 * cos(9 * a + 3 * t)
    w = (
        mix("Root", "Chest", ease((t - 0.31) / 0.35))
        if t > 0.31
        else mix("Root", f"Coat.{1 if sin(a)>0 else -1}", ease(1 - t / 0.31))
    )
    return (
        p(
            (r + k) * sin(a),
            o + (d + k) * cos(a),
            z + 0.025 * sin(a * 19) * ((1 - t) ** 7 + t**6),
        ),
        w,
        (t, v),
    )


grid(39, 68, coat, green)
arc([chest + 0.263 * Z, head - 0.093 * Z, head], 0.076, body, skin, 15, 17)
for i in range(5):
    ring(
        p(0, 0.073, 1.48 + 0.025 * i),
        (0.164 - 0.008 * i) * X,
        0.137 * Y + 0.034 * Z + 0.026 * sin(i * 1.51) * X,
        0.027,
        body,
        ginger,
        32,
    )
for s in sides:
    arc(
        [
            p(0.123 * s, -0.179, 1.046),
            p(0.164 * s, -0.071, 1.495),
            p(0.145 * s, 0.089, 1.557),
            p(0.161 * s, 0.156, 1.34),
            p(0.131 * s, 0.128, 1.003),
        ],
        0.019,
        body,
        hide,
        28,
        9,
    )
    for j in range(4):
        n = f"Mail.{s}.{j}"
        u = rig.data.bones[n].head_local
        if j == 0:
            u -= 0.014 * F
        if j in (1, 2):
            u -= 0.051 * F
        if j == 3:
            u += 0.017 * F
        w = group(n)
        grid(
            5,
            8,
            lambda t, v: (
                u + p((v - 0.5) * 0.128, 0.031 * sin(v * pi), 0.11 * t),
                w,
                (v, t),
            ),
            green,
        )
        grid(
            4,
            6,
            lambda t, v: (
                u + p((v - 0.5) * 0.107, 0.011, 0.053 + 0.11 * t + 0.013 * s * v),
                w,
                (v, t),
            ),
            paper,
        )
        a = u + p(0, 0.015, 0.117)
        for i in sides:
            arc([u + p(i * 0.051, 0.015, 0.157), a], 0.002, w, hide, 4, 4)
        egg(a, 0.013, 0.005, 0.013, w, scarlet)
        for i in range(2):
            arc(
                [
                    u + p(0.061, -0.061 * i, 0.004),
                    u + p(0.061, 0.004, 0.061),
                    u + p(0.063, -0.053, 0.113),
                ],
                0.005,
                w,
                hide,
            )
    a, k, b = legs[s]
    thigh, shin, shoe = [group(f"{n}.{s}") for n in ("Thigh", "Shin", "Foot")]
    arc(
        [a, k],
        lambda t: 0.091 + 0.021 * sin(t * pi) - 0.01 * t**4,
        thigh,
        wader,
        21,
        21,
    )
    egg(k, 0.099, 0.092, 0.099, shin, wader)
    arc([k, b], lambda t: 0.087 + 0.013 * sin(27 * t) - 0.026 * t, shin, wader, 31, 16)
    post(k.lerp(b, 0.656), b, 0.071, shin, hide, 20)
    for j in range(3):
        u = k.lerp(b, 0.68 + 0.118 * j)
        ring(u, 0.072 * X, 0.072 * Y + 0.009 * Z, 0.011, shin, strap, 24)
    o = b + p(0, 0.062, -0.04)
    egg(o, 0.089, 0.158, 0.071, shoe, hide, 22)
    egg(o - 0.041 * Z, 0.093, 0.17, 0.037, shoe, strap, 22)
    for j in range(6):
        u = o + p(0, 0.052 + j * 0.017, 0.061)
        arc([u - 0.047 * X, u + 0.016 * Z, u + 0.045 * X], 0.004, shoe, reed, 7, 4)
    a, k, b = arms[s]
    arm, low, hand = [group(f"{n}.{s}") for n in ("Arm", "Forearm", "Hand")]
    arc([a, k], lambda t: 0.071 + 0.015 * sin(17 * t), arm, green, 24, 15)
    egg(a, 0.09, 0.094, 0.078, arm, green)
    egg(k, 0.079, 0.086, 0.091, arm, green)
    arc([k, b], lambda t: 0.044 + 0.009 * sin(t * 4), low, skin, 16, 13)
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
            strap if i == 4 else green,
        )
    egg(b - 0.033 * F, 0.051, 0.041, 0.073, hand, skin)
    for i in range(4):
        u = b + p(0, 0, 0.035 - 0.022 * i)
        arc(
            [
                u + p(0.045 * s, -0.026, 0),
                u + p(0.031 * s, 0.029, 0),
                u + p(-0.012 * s, 0.039, 0),
                u + p(-0.031 * s, 0.011, 0),
            ],
            0.012,
            hand,
            skin,
            13,
            7,
        )
    arc(
        [
            b + p(-0.031 * s, -0.042, -0.019),
            b + p(-0.042 * s, 0, 0.031),
            b + p(0, 0.022, 0.051),
        ],
        0.014,
        hand,
        skin,
    )
ring(p(0, 0.008, 1.024), 0.196 * X, 0.163 * Y, 0.029, waist, hide, 39)
egg(p(-0.191, 0.071, 0.868), 0.074, 0.066, 0.096, waist, steel)
post(p(-0.18, 0.074, 0.949), p(-0.179, 0.073, 1.016), 0.021, waist, brass)
w = group("Basket")
blue = patina("Blue cup", (0.025, 0.091, 0.25), 0.276, 0.34)
for j in range(32):
    t = j / 31
    u = basket + (0.11 - 0.552 * t) * Z
    ring(
        u,
        (0.257 - 0.053 * t) * X,
        (0.177 - 0.028 * t) * Y,
        0.01,
        w,
        reed if j % 2 else hide,
        37,
        5,
    )
for j in range(20):
    a = tau * j / 20

    def line(t):
        z = -0.42 + 0.519 * t
        m = 0.006 * sin(t * tau * 14)
        return basket + p(
            (0.204 + 0.055 * t + m) * cos(a), (0.153 + 0.026 * t + m) * sin(a), z
        )

    tube(line, 0.009, w, reed, 43, 4)
    u = line(1)
    if j % 2 == 0:
        arc(
            [
                u,
                u + 0.373 * Z,
                basket + 0.649 * Z + (u - basket - 0.098 * Z) * 0.803,
                basket + 0.736 * Z,
            ],
            0.011,
            w,
            reed,
            24,
            5,
        )
for j in range(4):
    u = basket + (0.089 + 0.157 * j) * Z
    ring(u, 0.249 * X, 0.179 * Y, 0.013, w, reed, 41, 6)
for j in range(2):
    u = basket + (0.091 + 0.219 * j) * Z
    post(u, u + 0.01 * Z, 0.184, w, hide, 23)
    for s in sides:
        n = f"Flame.{s}.{j}"
        a = rig.data.bones[n].head_local
        post(a - 0.083 * Z, a - 0.037 * Z, 0.058, w, brass, 19, 0.042)
        post(a + 0.058 * Z, a + 0.103 * Z, 0.053, w, steel, 16, 0.029)
        egg(a, 0.043, 0.043, 0.059, group(n), fire)
        egg(a - 0.02 * Z, 0.049, 0.048, 0.021, group(n), sun)
        for v in (X, Y):
            ring(a, 0.062 * v, 0.083 * Z, 0.004, w, iron, 25)
# Drawn tin with doubled rim and a shallow internal lip.
w = group("Funnel")
post(grip - 1.374 * Z, grip + 0.242 * Z, 0.017, w, steel, 16, 0.028)
for j in range(6):
    u = grip + (0.149 - 0.276 * j) * Z
    post(u, u + 0.017 * Z, 0.033, w, brass)


def tin(t, v):
    l = 2 * min(t, 1 - t)
    r = 0.026 + 0.133 * l**1.47 - (0.005 if t > 0.5 else 0)
    return (
        grip + (0.227 + 0.173 * l) * Z + r * (cos(tau * v) * X + sin(tau * v) * Y),
        w,
        (t, v),
    )


grid(24, 40, tin, bright, True)
ring(grip + 0.4 * Z, 0.161 * X, 0.161 * Y, 0.006, w, brass, 41)
w = group("Cup")
post(cup - 0.049 * Z, cup + 0.037 * Z, 0.039, w, blue, 23, 0.056)
ring(cup + 0.037 * Z, 0.055 * X, 0.055 * Y, 0.004, w, brass)
ring(cup + 0.071 * X, 0.032 * X, 0.034 * Z, 0.007, w, blue)
for i in range(3):
    n = f"Drop.{i}"
    u = rig.data.bones[n].head_local
    egg(u, 0.017, 0.017, 0.022, group(n), sun)
    arc(
        [u, u + 0.022 * Z, u + 0.047 * Z],
        lambda t: 0.017 * (1 - t),
        group(n),
        fire,
        8,
        7,
    )
h.finish("Three spoonfuls")
counts = dict(Idle=114, Move=46, Attack=100, Hit=30, Victory=116, Yield=84)


def pose(name, t, q, key, beat):
    count = beat("Attack", 0.023, 0.222, 0.247, 0.351)
    pour = beat("Attack", 0.234, 0.456, 0.509, 0.853)
    recoil = beat("Hit", 0, 0.214, 0.315, 0.836)
    win = beat("Victory", 0.067, 0.326, 0.693, 0.957)
    fall = beat("Yield", 0.06, 0.961)
    walk = float(name == "Move")
    shift = p(
        0.029 * walk * sin(q),
        0.119 * pour - 0.086 * recoil,
        0.014 * cos(q)
        - 0.219 * fall
        - 0.037 * walk * (1 + cos(2 * q))
        - 0.073 * recoil,
    )
    key("Root", Q(), shift)
    rot = Q(Z, 0.084 * sin(q) - 0.21 * pour + 0.137 * count + 0.171 * recoil) @ Q(
        X, 0.123 * pour - 0.14 * win + 0.339 * fall
    )
    key("Chest", rot)
    key(
        "Head",
        Q(Z, 0.146 * cos(q) + 0.379 * count)
        @ Q(X, 0.077 * sin(q) + 0.171 * count - 0.11 * win),
    )
    key("Jaw", Q(X, 0.036 * sin(q) + 0.11 * count + 0.097 * win))
    key(
        "Basket",
        Q(Y, 0.069 * sin(q) + 0.133 * recoil) @ Q(X, 0.064 * cos(q) + 0.091 * fall),
    )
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
        key(f"Eye.{s}", Q(Z, 0.137 * cos(2 * q) + 0.192 * count))
        for j in range(2):
            key(
                f"Flame.{s}.{j}",
                Q(Y, 0.117 * cos(5 * q + j + s)),
                Z * 0.008 * sin(6 * q + j + s),
            )
        for j in range(4):
            key(f"Mail.{s}.{j}", Q(X, 0.07 * sin(2 * q + j + s) + 0.16 * pour))
    for s, (a, k, b) in arms.items():
        dest = b + p(0.021 * sin(q), -0.076 * s * walk * cos(q), 0.021 * sin(q))
        if s < 0:
            wrist = Q(
                X, 0.19 + 0.11 * sin(q) - 0.963 * pour + 0.414 * win - 0.924 * fall
            )
            dest += (
                p(-0.011, 0.078, 0.143) * pour
                + 0.088 * win * Z
                + 0.135 * Z * fall
                + 0.051 * Z * recoil
                + 0.076 * Z * walk
            )
        else:
            wrist = Q(X, 0.079 * cos(q) + 1.24 * pour + 0.331 * count)
            dest += p(-0.271, 0.247, 0.02) * pour + 0.139 * win * Z + 0.069 * count * Z
        origin = chest + rot @ (a - chest)
        top, low, extra = solve(a, k, b, origin, dest, s * X - 0.47 * Z + 0.426 * Y)
        key(f"Arm.{s}", rot.inverted() @ top, rot.inverted() @ extra)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", wrist, dest - b)
    key("Funnel", Q())
    key("Cup", Q())
    for j in range(3):
        cast = beat(
            "Attack",
            0.334 + 0.03 * j,
            0.47 + 0.03 * j,
            0.472 + 0.03 * j,
            0.689 + 0.039 * j,
        )
        u = p((j - 1) * 0.173, 1.46, -0.467) * cast + 0.023 * Z * sin(3 * q + j)
        key(f"Drop.{j}", Q(X, 0.266 * sin(q) + cast), wrist.inverted() @ u)


bake(rig, tuple(counts.values()), pose)
