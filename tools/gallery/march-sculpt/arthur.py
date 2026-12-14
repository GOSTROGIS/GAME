"""Arthur Pennel • The Drowned Pilots. Blender 4.3 -- arthur_pennel/model.glb.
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
rng = random.Random(56121)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Arthur Pennel", bpy.data.armatures.new("Drowned Pilots")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones


def p(x, d, z):
    return x * X + d * F + z * Z


root = p(0, -0.023, 0.764)
chest = p(0, 0.03, 0.956)
head = p(0.011, 0.076, 1.458)
jaw = head + p(0, 0.038, -0.059)
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.152 * Z, "Chest")
joint("Jaw", jaw, jaw + 0.11 * F - 0.07 * Z, "Head")
lip = head + p(0.002, 0.153, -0.072)
elbow = lip + p(0.051, 0.127, -0.098)
axis = p(-0.472, 0.53, -0.732).normalized()
A = axis.orthogonal().normalized()
B = axis.cross(A)
bell = elbow + axis * 1.046
joint("Horn", lip, elbow, "Root")
joint("Bell", elbow, bell, "Horn")
joint("Cord", bell, bell - 0.169 * Z, "Bell")
for i in range(7):
    a = bell + axis * (0.036 + i * 0.03)
    joint(f"Note.{i}", a, a + 0.118 * axis, "Bell")
legs = {}
arms = {}
for s in sides:
    a = p(0.123 * s, 0, 0.78)
    k = p(0.142 * s, 0.076 - 0.031 * s, 0.431)
    b = p(0.19 * s, -0.027 - 0.094 * s, 0.129)
    legs[s] = a, k, b
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b + 0.166 * F, f"Shin.{s}")
    a = p(0.248 * s, 0.042, 1.261)
    k = p(-0.337, 0.271, 1.047) if s < 0 else p(0.408, 0.233, 1.015)
    b = elbow + 0.423 * axis if s < 0 else elbow - 0.04 * (elbow - lip).normalized()
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.093 * F, "Horn")
    joint(
        f"Eye.{s}", head + p(s * 0.052, 0.121, 0), head + p(s * 0.052, 0.166, 0), "Head"
    )
    u = p(0.137 * s, -0.146, 1.252)
    joint(f"Cape.{s}", u, u - 0.539 * Z, "Chest")
    u = p(0.139 * s, 0.018, 0.821)
    joint(f"Coat.{s}", u, u - 0.281 * Z, "Root")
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
            (-0.147, 0.001, 0.001, 0.07),
            (-0.126, 0.076, 0.068, 0.051),
            (-0.092, 0.109, 0.096, 0.028),
            (-0.054, 0.129, 0.114, 0.012),
            (-0.027, 0.128, 0.119, 0.012),
            (0.005, 0.122, 0.114, 0.011),
            (0.047, 0.125, 0.126, 0.005),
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
egg(head + p(0, 0.098, -0.117), 0.058, 0.039, 0.033, chin, skin)
arc(
    [
        head + p(0, 0.127, 0.031),
        head + p(-0.009, 0.149, -0.011),
        head + p(0.006, 0.158, -0.034),
    ],
    lambda t: 0.016 + 0.007 * t,
    mask,
    skin,
    22,
    14,
)
egg(head + p(0.003, 0.158, -0.034), 0.024, 0.023, 0.023, mask, skin)
egg(lip, 0.025, 0.011, 0.012, chin, raw)
for s in sides:
    egg(head + p(0.023 * s, 0.148, -0.037), 0.015, 0.016, 0.011, mask, skin)
    egg(head + p(0.018 * s, 0.157, -0.045), 0.006, 0.007, 0.004, mask, blood)
    u = head + p(0.051 * s, 0.111, 0.001)
    n = group(f"Eye.{s}")
    egg(u, 0.022, 0.014, 0.014, n, enamel, 24)
    egg(u + p(-s * 0.002, 0.011, 0), 0.009, 0.004, 0.009, n, sea, 14)
    egg(u + 0.015 * F, 0.005, 0.002, 0.006, n, pitch)
    egg(u + p(-0.003, 0.017, 0.003), 0.0017, 0.001, 0.0017, n, silver, 8)
    for j in (-1, 1):

        def lid(t):
            return u + p(
                s * (t - 0.5) * 0.053,
                0.012 - 0.009 * t + 0.006 * sin(t * pi),
                j * (0.002 + 0.009 * sin(t * pi)) + 0.003 * (t - 0.5),
            )

        tube(lid, lambda t: 0.004 + 0.003 * sin(t * pi), mask, skin, 27, 8)
        tube(lambda t: lid(t) + 0.006 * F - j * 0.004 * Z, 0.0012, mask, hide, 21, 5)
    for j in range(3):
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
            lambda t: 0.0032 * (1 - 0.951 * t),
            mask,
            silver if j % 6 == 0 else beard,
            12,
            4,
        )
    ear = head + p(0.122 * s, 0, -0.026)
    egg(ear, 0.022, 0.029, 0.045, mask, skin)
    ring(ear + 0.016 * s * X, 0.021 * Y, 0.037 * Z, 0.005, mask, scar)
    for j in range(135):
        a = rf(0.977, pi)
        u = head + p(0.124 * s * sin(a), 0.123 * cos(a), rf(-0.046, 0.081))
        r = rf(0.027, 0.069)
        arc(
            [
                u,
                u + p(0.013 * s, 0.006, -0.018),
                u + p(0.023 * s, -0.012, -r),
                u + p(0.01 * s, -0.035, -r * 0.95),
            ],
            lambda t: 0.0048 * (1 - 0.917 * t),
            mask,
            silver if j % 6 == 0 else beard,
            11,
            4,
        )
    for j in range(67):
        u = head + p(
            s * rf(0.001, 0.022), 0.153 + rf(-0.006, 0.006), rf(-0.065, -0.046)
        )
        arc(
            [
                u,
                u + p(0.036 * s, 0.003, -0.014),
                head + p(s * rf(0.068, 0.094), rf(0.092, 0.114), rf(-0.091, -0.073)),
                head + p(0.127 * s, 0.112, rf(-0.082, -0.052)),
            ],
            lambda t: 0.0052 * (1 - 0.964 * t * t),
            mask,
            silver if j % 4 else beard,
            16,
            4,
        )
egg(head + p(-0.011, -0.009, 0.108), 0.143, 0.162, 0.086, mask, scarlet, 32)
for j in range(6):
    ring(
        head + p(0, -0.004, 0.061 + 0.007 * j),
        0.136 * X,
        0.15 * Y - 0.007 * Z,
        0.009,
        mask,
        scarlet,
        48,
    )
for i in range(116):
    a = tau * i / 116
    u = head + p(0.145 * sin(a), 0.159 * cos(a) - 0.004, 0.058 - 0.006 * cos(a))
    arc(
        [u, u + 0.021 * Z, u + p(0.007, 0, 0.043)],
        0.0023,
        mask,
        blood if i % 4 else scarlet,
        5,
        4,
    )
for j in range(185):
    a = rf(-1.29, 1.29)
    u = head + p(0.106 * sin(a), 0.034 + 0.101 * cos(a), -0.098 + 0.026 * abs(a))
    arc(
        [
            u,
            u + p(0.005 * sin(a), 0.008 * cos(a), -0.016),
            u + p(0.012 * sin(a), -0.012, -rf(0.026, 0.057)),
        ],
        lambda t: 0.0031 * (1 - 0.93 * t),
        chin,
        silver if j % 4 == 0 else beard,
        7,
        4,
    )


def tunic(t, v):
    a = tau * v
    z, r, d, c = profile(
        [
            (0.541, 0.323, 0.251, 0.016),
            (0.63, 0.316, 0.249, 0.011),
            (0.861, 0.261, 0.213, 0.007),
            (0.965, 0.258, 0.206, 0.014),
            (1.143, 0.276, 0.209, 0.031),
            (1.264, 0.263, 0.18, 0.027),
            (1.323, 0.186, 0.154, 0.053),
            (1.369, 0.103, 0.091, 0.072),
        ],
        t,
    )
    m = 0.013 * (1 - t) * sin(16 * a + t) + 0.005 * cos(9 * a - 4 * t)
    u = p(
        (r + m) * sin(a),
        (d + m) * cos(a) + c,
        z + 0.01 * (sin(6 * a) + sin(27 * a)) * (1 - t) ** 7,
    )
    w = (
        mix("Root", "Chest", ease((t - 0.34) / 0.32))
        if t > 0.24
        else mix("Root", f"Coat.{1 if v<.5 else -1}", ease(1 - t / 0.24))
    )
    return u, w, (v, t)


grid(43, 79, tunic, navy)
arc([chest + 0.267 * Z, head - 0.106 * Z, head], 0.115, body, skin)
for j in range(4):
    ring(
        p(0, 0.071, 1.277 + j * 0.016),
        0.164 * X,
        0.134 * Y + 0.017 * Z,
        0.021,
        body,
        scarlet,
        37,
    )
for s in sides:
    for i in range(7):
        t = 0.107 + 0.106 * i
        v = 0.057 * s
        u, w, _ = tunic(t, v)
        stud(u, F, 0.017, w, brass)
        ring(u + 0.011 * F, 0.014 * X, 0.014 * Z, 0.002, w, bright, 12)
    a, k, b = legs[s]
    thigh, shin, shoe = [group(f"{n}.{s}") for n in ("Thigh", "Shin", "Foot")]
    arc(
        [a, k],
        lambda t: 0.113 + 0.022 * sin(t * pi) - 0.036 * t**4,
        thigh,
        hide,
        21,
        21,
    )
    for j in range(13):
        q = Q(Z, tau * j / 13) @ X
        tube(
            lambda t: a.lerp(k, t) + q * (0.112 + 0.022 * sin(t * pi) - 0.036 * t**4),
            0.011,
            thigh,
            strap,
            14,
            5,
        )
    egg(k, 0.094, 0.103, 0.107, shin, hide)
    post(k, b, 0.096, shin, strap, 21, 0.079)
    for j in range(6):
        u = k.lerp(b, 0.081 + 0.157 * j)
        ring(
            u,
            (0.101 - 0.004 * j) * X,
            (0.101 - 0.004 * j) * Y + 0.008 * sin(j) * Z,
            0.014 if j < 2 else 0.009,
            shin,
            hide,
            26,
        )
    o = b + p(0, 0.059, -0.041)
    egg(o, 0.099, 0.175, 0.071, shoe, hide, 22)
    egg(o - 0.05 * Z, 0.108, 0.181, 0.037, shoe, strap, 24)
    egg(o + 0.086 * F, 0.096, 0.099, 0.061, shoe, strap, 21)
    a, k, b = arms[s]
    arm, low, hand = [group(f"{n}.{s}") for n in ("Arm", "Forearm", "Hand")]
    arc(
        [a, k],
        lambda t: 0.097 + 0.016 * sin(4 * pi * t) + 0.011 * (1 - t),
        arm,
        navy,
        27,
        16,
    )
    egg(a, 0.106, 0.104, 0.086, arm, navy)
    egg(k, 0.108, 0.104, 0.101, arm, hide)
    arc([k, b], lambda t: 0.064 + 0.018 * sin(1.5 * pi * t), low, skin, 17, 19)
    e = (b - k).normalized()
    x = e.orthogonal().normalized()
    y = e.cross(x)
    for j in range(6):
        u = k.lerp(b, 0.051 + 0.037 * j)
        ring(
            u,
            x * (0.09 - 0.002 * j),
            y * (0.09 - 0.002 * j),
            0.018,
            low,
            navy if j < 5 else strap,
        )
    g = axis if s < 0 else (elbow - lip).normalized()
    right = g.cross(X).normalized()
    palm = right.cross(g) * s
    egg(b + palm * 0.053, 0.056, 0.057, 0.057, hand, skin)
    for i in range(4):
        u = b + g * (i - 1.5) * 0.023
        arc(
            [
                u + palm * 0.064,
                u + right * 0.051 + palm * 0.024,
                u + right * 0.043 - palm * 0.033,
                u - 0.045 * palm,
                u - right * 0.021 - 0.028 * palm,
            ],
            0.012,
            hand,
            skin,
            14,
            7,
        )
    u = b - g * 0.054
    arc([u + 0.058 * palm, u - 0.054 * right, u - 0.032 * palm], 0.02, hand, skin)
for j in range(4):
    for k in range(3):

        def rope(t):
            a = t * tau
            m = a * 44 + k * tau / 3
            return p(
                (0.276 + 0.008 * cos(m)) * sin(a),
                (0.231 + 0.008 * cos(m)) * cos(a) + 0.008,
                0.859 + 0.029 * j + 0.024 * cos(2 * a + 0.5 * j) + 0.008 * sin(m),
            )

        tube(rope, 0.008, waist, hide if k == 0 else enamel, 178, 5)
for s in sides:

    def mantle(t, v):
        a = 0.512 + v * 2.624
        b = 0.5 - 0.5 * cos(pi * t)
        y = 0.026 + (0.163 + 0.18 * t) * cos(a)
        u = p(
            s * (0.151 + 0.294 * t) * sin(a),
            y,
            1.366
            + 0.084 * sin(pi * t)
            - 0.089 * b
            - 0.52 * b * v**2 * ease((v - 0.38) * 3)
            + 0.026 * sin(a * 8) * t
            + 0.022 * cos(a * 31) * t**7,
        )
        return u, mix("Chest", f"Cape.{s}", b * ease((v - 0.22) * 2.6)), (t, v)

    grid(29, 73, mantle, ochre, s < 0)
    for j in range(15):
        u, w, _ = mantle(0.999, j / 15)
        arc(
            [
                u,
                u + p(s * 0.005, 0.008, -0.037),
                u + p(s * 0.012, -0.012, -rf(0.041, 0.082)),
            ],
            lambda t: 0.004 * (1 - t**2),
            w,
            ochre,
            7,
            5,
        )
    for j in range(16):
        u, w, _ = mantle(0.936, j / 16)
        bead(u + 0.002 * Z, 0.004, w, brass)
mouth = group("Horn")
w = group("Bell")
post(lip, elbow, 0.016, mouth, brass, 18, 0.023)
post(lip, lip + (elbow - lip) * 0.14, 0.026, mouth, bright, 16)
egg(elbow, 0.034, 0.036, 0.034, w, brass)


def radius(t):
    return 0.022 + 0.024 * t + 0.13 * t**12


def instrument(t, v):
    a = tau * v
    l = 2 * min(t, 1 - t)
    r = radius(l) - (0.006 if t > 0.5 else 0)
    return elbow + axis * (1.046 * l) + r * (A * cos(a) + B * sin(a)), w, (v, t)


grid(86, 40, instrument, brass)
ring(bell, 0.176 * A, 0.176 * B, 0.007, w, bright, 51)
for i in range(7):
    l = 0.112 + 0.113 * i
    u = elbow + l * axis
    r = radius(l) + 0.009
    post(u, u + 0.016 * axis, r, w, brass, 24)
    ring(u, r * A, r * B, 0.004, w, bright)
    ring(u + r * A, 0.018 * A, 0.016 * axis, 0.004, w, brass, 17)
for i in range(16):

    def engraving(t):
        a = (i + 0.26 * sin(tau * 1.25 * t)) * tau / 16
        l = 0.836 + 0.163 * t
        return (
            elbow + l * 1.046 * axis + (radius(l) + 0.001) * (A * cos(a) + B * sin(a))
        )

    tube(engraving, 0.0024, w, bright, 23, 4)
for j in range(4):
    u = bell - axis * 0.197 + j * 0.008 * X
    arc(
        [u, u - 0.109 * Z, u + p(0.021, 0.011, -0.239 + 0.013 * j)],
        0.006,
        group("Cord"),
        scarlet,
    )
for i in range(7):
    u = bell + axis * (0.036 + i * 0.03)
    ring(
        u,
        0.192 * A,
        0.192 * B,
        0.003,
        group(f"Note.{i}"),
        sea if i % 2 else silver,
        34,
        4,
    )
h.finish("The return call")
counts = (114, 46, 100, 30, 116, 84)


def pose(name, t, q, key, beat):
    inhale = beat("Attack", 0.038, 0.209, 0.292, 0.411)
    call = beat("Attack", 0.27, 0.49, 0.516, 0.894)
    recoil = beat("Hit", 0, 0.214, 0.315, 0.836)
    win = beat("Victory", 0.067, 0.326, 0.693, 0.957)
    fall = beat("Yield", 0.06, 0.961)
    gait = float(name == "Move")
    shift = p(
        0.037 * gait * sin(q),
        0.091 * call - 0.073 * recoil,
        0.012 * cos(q)
        - 0.139 * fall
        - 0.043 * gait * (1 + cos(2 * q))
        - 0.071 * recoil,
    )
    key("Root", Q(), shift)
    rot = Q(Z, 0.051 * sin(q) + 0.23 * call - 0.217 * inhale + 0.136 * recoil) @ Q(
        X, -0.104 * inhale + 0.088 * call - 0.183 * win + 0.229 * fall
    )
    key("Chest", rot)
    nod = Q(Z, 0.119 * sin(q) + 0.181 * win) @ Q(
        X, 0.048 * cos(q) - 0.141 * call - 0.129 * win + 0.106 * recoil
    )
    key("Head", nod)
    key("Jaw", Q(X, 0.029 * sin(q) + 0.11 * inhale + 0.052 * call))
    for s, (a, k, b) in legs.items():
        phase = q + pi * (s < 0)
        target = (
            b
            + Y * 0.149 * gait * cos(phase)
            + 0.108 * Z * gait * max(0, sin(phase)) ** 2
        )
        top, low, extra = solve(a, k, b, a + shift, target, F + 0.186 * s * X)
        key(f"Thigh.{s}", top, extra)
        key(f"Shin.{s}", top.inverted() @ low)
        key(f"Foot.{s}", low.inverted())
        key(
            f"Coat.{s}", Q(X, -0.097 - 0.37 * gait * max(0, -cos(phase)) - 0.312 * fall)
        )
        key(
            f"Cape.{s}",
            Q(
                X,
                0.14
                + 0.066 * sin(2 * q + s)
                + 0.348 * call
                + 0.236 * gait
                + 0.247 * fall,
            ),
        )
        key(f"Eye.{s}", Q(Z, 0.112 * cos(2 * q) + 0.173 * recoil))
    mouth = chest + rot @ (head - chest + nod @ (lip - head))
    spin = (
        rot
        @ nod
        @ Q(Z, 0.34 * call + 0.179 * win + 0.201 * fall)
        @ Q(X, -0.625 * call - 0.495 * win - 0.196 * fall + 0.036 * sin(q))
    )
    key("Horn", spin, mouth - lip)
    key("Bell", Q())
    key("Cord", Q(X, 0.212 * sin(2 * q) + 0.551 * call + 0.318 * fall))
    for s, (a, k, b) in arms.items():
        origin = chest + rot @ (a - chest)
        dest = mouth + spin @ (b - lip)
        top, low, extra = solve(a, k, b, origin, dest, s * X - 0.47 * Z + 0.426 * Y)
        key(f"Arm.{s}", rot.inverted() @ top, rot.inverted() @ extra)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", Q())
    for i in range(7):
        u = beat(
            "Attack",
            0.353 + 0.023 * i,
            0.49 + 0.023 * i,
            0.493 + 0.023 * i,
            0.614 + 0.023 * i,
        )
        n = f"Note.{i}"
        key(n, Q(axis, q), axis * u * 0.56)
        b = rig.pose.bones[n]
        b.scale = V((1, 1, 1)) * (0.0001 + 1.63 * u)
        b.keyframe_insert(
            "scale", frame=round(t * counts[list(counts_names).index(name)])
        )


counts_names = ("Idle", "Move", "Attack", "Hit", "Victory", "Yield")
bake(rig, counts, pose)
