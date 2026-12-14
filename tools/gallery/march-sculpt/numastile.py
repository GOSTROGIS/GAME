"""Numa Stile • The Chain Divers. Blender 4.3 -- numa_stile/model.glb.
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
rng = random.Random(78061)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Numa Stile", bpy.data.armatures.new("The Chain Divers")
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
head = p(0.018, 0.183, 1.612)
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
    a = p(0.231 * s, 0.037, 1.431)
    k = p(s * 0.401, 0.146, 1.252 + 0.105 * s)
    b = p(0.431 * s, 0.439, 1.297 + 0.339 * s)
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.093 * F, "Root")
    joint(
        f"Eye.{s}", head + p(s * 0.047, 0.098, 0), head + p(s * 0.047, 0.147, 0), "Head"
    )
    u = p(0.129 * s, 0.018, 0.956)
    joint(f"Coat.{s}", u, u - 0.417 * Z, "Root")
    u = b + 0.071 * F
    joint("Line" if s > 0 else "Tags", u, u - 0.062 * Z, f"Hand.{s}")
    if s < 0:
        for i in range(4):
            joint(f"Guest.{i}", u, u - 0.291 * Z, "Tags")
for i in range(9):
    u = arms[1][2] + 0.071 * F - 0.1 * i * Z
    joint(f"Chain.{i}", u, u - 0.1 * Z, "Line" if not i else f"Chain.{i-1}")
u = p(0.095, 0.24, 0.918)
joint("Keys", u, u - 0.236 * Z, "Root")
u = head + p(-0.046, 0.139, 0.002)
joint("Lens", u, u + 0.03 * F, "Head")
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
            (-0.153, 0.001, 0.001, 0.087),
            (-0.125, 0.066, 0.052, 0.066),
            (-0.087, 0.104, 0.083, 0.041),
            (-0.055, 0.102, 0.094, 0.025),
            (-0.026, 0.118, 0.116, 0.014),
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
        - 0.012 * gauss(l - 0.076, z + 0.075, 0.029, 0.023)
        + 0.011 * gauss(x, z + 0.077, 0.062, 0.023)
        + 0.013 * gauss(x, z - 0.042, 0.078, 0.02)
        - 0.009 * gauss(l - 0.044 + 0.33 * (z + 0.081), z + 0.073, 0.006, 0.029)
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
    return head + p(w * sin(tau * v), y + d * cos(tau * v), z), mask, (t, v)


grid(36, 35, bridge, skin)
egg(head + p(0, 0.108, -0.119), 0.041, 0.036, 0.027, chin, skin)


def lipline(t):
    return head + p(
        (t - 0.5) * 0.082,
        0.148 - 0.024 * (2 * t - 1) ** 2,
        -0.082 + 0.007 * (2 * t - 1) ** 2 - 0.0014 * cos(4 * t * pi),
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
    egg(u, 0.022, 0.013, 0.011, n, enamel, 23)
    egg(
        u + p(-0.001 * s, 0.012, 0.003),
        0.009,
        0.004,
        0.009,
        n,
        hide if s > 0 else pearl,
        17,
    )
    egg(
        u + p(-0.001 * s, 0.016, 0.003),
        0.0055,
        0.0025,
        0.0055,
        n,
        pitch if s > 0 else pearl,
    )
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
    for j in range(3):
        x = 0.043 + 0.008 * j
        arc(
            [
                head + p(0.024 * s, 0.148, -0.051),
                head + p(x * s, 0.136, -0.069),
                head + p((x + 0.003) * s, 0.117 - 0.009 * j, -0.083),
                head + p((x + 0.013) * s, 0.098, -0.106),
            ],
            0.00087,
            mask,
            scar,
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
egg(head + p(0, -0.059, 0.056), 0.146, 0.131, 0.131, mask, wool)
for s in sides:
    for i in range(179):
        x = rf(-0.016, 0.002)
        y = rf(-0.121, 0.049)
        u = head + p(-0.029 + x, 0.069 + y, 0.151 + rf(-0.017, 0.013))
        arc(
            [
                u,
                head + p(s * 0.051, 0.061 + y, 0.173 + x),
                head + p(s * 0.109, 0.052 + y, 0.118 + x),
                head + p(s * 0.126, 0.021 + y, 0.053 + x),
                head + p(s * 0.144, -0.038 + y, 0.038 + x),
            ],
            lambda t: 0.0039 * (1 - t * t),
            mask,
            rng.choice([silver, wool, soot, steel]),
            21,
            5,
        )
u = head + p(-0.046, 0.144, 0.002)
w = group("Lens")
ring(u, 0.054 * X, 0.054 * Z, 0.006, w, brass, 45)
ring(u + 0.007 * F, 0.048 * X, 0.048 * Z, 0.003, w, bright, 45)
ruby = patina("Garnet", (0.204, 0.004, 0.011), 0.151, 0.157, 0.151, glow=0.18)
for j in range(8):
    a = tau * j / 8
    stud(u + 0.054 * (X * cos(a) + Z * sin(a)), F, 0.005, w)
egg(u, 0.047, 0.011, 0.047, w, ruby, 32)
egg(u + 0.009 * F, 0.015, 0.005, 0.016, w, pearl)
arc(
    [u - 0.049 * X, head + p(-0.124, 0.076, 0.024), head + p(-0.139, -0.054, 0.026)],
    0.005,
    mask,
    brass,
)
# Waves combed down into a knot at the nape
for j in range(131):
    a = tau * j / 131

    def lock(t):
        b = a + 0.39 * sin(t * pi) + 0.11 * sin(4 * t * pi)
        h = 0.06 + t * 2.09
        r = sin(h) * (0.148 + 0.005 * cos(19 * a))
        return head + p(r * sin(b), -0.061 + r * cos(b) * 0.921, 0.055 + 0.133 * cos(h))

    tube(lock, 0.0044, mask, [wool, soot, wool, silver, wool][j % 5], 29, 5)
for j in range(55):
    a = tau * j / 55
    tube(
        lambda t: head
        + p(
            0.063 * cos(a + 4 * t) * sin(t * pi),
            -0.156 - 0.051 * sin(t * pi),
            -0.022 + 0.048 * sin(a + 4 * t) * sin(t * pi),
        ),
        0.007,
        mask,
        [steel, wool, wool, silver][j % 4],
        23,
        5,
    )
oil = patina("Old yellow oilskin", (0.271, 0.103, 0.016), 0.366, 0.147, 0.624)
night = patina("Undertow", (0.024, 0.019, 0.036), 0.628, 0, 0.364)
rope = patina("Fouled sisal", (0.237, 0.146, 0.067), 0.847, 0, 0.368)


def coat(t, v):
    a = tau * (0.063 + 0.874 * v)
    z, r, d, o = profile(
        [
            (0.251, 0.39, 0.348, -0.064),
            (0.662, 0.364, 0.291, -0.039),
            (0.994, 0.328, 0.241, 0.004),
            (1.209, 0.312, 0.237, 0.024),
            (1.398, 0.277, 0.179, 0.096),
            (1.513, 0.164, 0.121, 0.125),
        ],
        t,
    )
    f = 0.017 * sin(21 * a + 5 * t) + 0.008 * sin(44 * a)
    w = (
        mix("Root", f"Coat.{1 if sin(a)>0 else -1}", 1 - ease(t * 2.61))
        if t < 0.398
        else mix("Root", "Chest", ease((t - 0.398) * 2.41))
    )
    return (
        p(
            (r + f) * sin(a),
            o + (d + f) * cos(a),
            z + 0.041 * sin(11 * a) * (1 - t) ** 5,
        ),
        w,
        (t, v),
    )


grid(63, 158, coat, oil)
for j in sides:
    grid(62, 4, lambda t, v: coat(t, 0.5 + j * (0.499 - 0.012 * v)), hide)
for i in range(143):
    t, v = rf(0.014, 0.154), rf(0.006, 0.994)
    u, w, _ = coat(t, v)
    n = V((u.x, u.y, 0)).normalized()
    r = rf(0.007, 0.026)
    post(u, u + 0.023 * n, r, w, enamel, 7, r * 0.73)
    post(u + 0.022 * n, u + 0.024 * n, 0.525 * r, w, wool, 6)
arc([root, chest, head], lambda t: 0.22 - 0.117 * t * t, body, night, 23, 18)


def skirt(t, v):
    a = v * tau
    r = 0.297 - 0.104 * t + 0.016 * sin(21 * a + 14 * t)
    return (
        p(r * sin(a), 0.039 + r * cos(a), 0.409 + 0.806 * t),
        mix("Root", f"Coat.{1 if sin(a)>0 else -1}", ease(1 - t)),
        (t, v),
    )


grid(32, 91, skirt, hide)
for j in range(4):
    ring(p(0, 0.019, 0.936 + 0.031 * j), 0.321 * X, 0.281 * Y, 0.021, waist, strap)
    u = p(-0.137, 0.278, 0.762 + 0.158 * j)
    arc([u, u + p(0.054, 0.019, 0), u + p(0.104, 0.015, 0.008)], 0.012, waist, enamel)
    for i in [0, 0.104]:
        egg(u + p(i, 0.018, 0), 0.017, 0.017, 0.024, waist, enamel)
for i in range(3):

    def ruff(t, v):
        a = tau * v
        r = 0.09 + t * 0.146 + 0.018 * sin(23 * a)
        return (
            head
            + p(
                r * sin(a),
                -0.056 + r * cos(a),
                -0.109 - 0.035 * i - 0.141 * t * cos(a) + 0.023 * cos(23 * a),
            ),
            body,
            (t, v),
        )

    grid(17, 147, ruff, night)
    grid(2, 147, lambda t, v: ruff(0.967 + 0.027 * t, v), steel)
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
    arc([a, k], lambda t: 0.102 + 0.016 * sin(17 * t), arm, oil, 24, 15)
    egg(a, 0.09, 0.094, 0.078, arm, oil)
    egg(k, 0.079, 0.086, 0.091, arm, oil)
    arc([k, b], lambda t: 0.093 + 0.016 * sin(t * 4), low, oil, 16, 13)
    e = (b - k).normalized()
    x = e.orthogonal().normalized()
    y = e.cross(x)
    for i in range(5):
        u = k.lerp(b, 0.512 + 0.081 * i)
        ring(
            u,
            x * (0.097 - 0.002 * i),
            y * (0.072 - 0.002 * i),
            0.021,
            low,
            strap if i == 4 else oil,
        )
    egg(b, 0.044, 0.056, 0.047, hand, skin)
    for i in range(4):
        v = b + p((i - 1.5) * 0.023, 0.056, 0.026)
        arc(
            [v - 0.031 * F, v + 0.021 * Z, v + 0.036 * F, v + 0.028 * F - 0.051 * Z],
            0.013,
            hand,
            skin,
            14,
            7,
        )
    arc(
        [
            b + 0.032 * s * X,
            b + p(0.039 * s, 0.044, -0.029),
            b + p(-0.011 * s, 0.073, -0.026),
        ],
        0.015,
        hand,
        skin,
    )
# Retired bell and the flooded inspection ports
u = p(-0.144, -0.267, 1.366)
egg(u, 0.243, 0.244, 0.244, body, brass, 41)
for d in [-X, Y, X]:
    o = u + 0.203 * d
    x = d.cross(Z)
    post(o, o + 0.044 * d, 0.131, body, iron, 31)
    o += 0.046 * d
    ring(o, 0.125 * x, 0.125 * Z, 0.017, body, brass, 34)
    for i in range(9):
        a = i * tau / 9
        stud(o + 0.122 * (x * sin(a) + Z * cos(a)), d, 0.012, body)
    for e in [x, Z]:
        post(o - 0.117 * e, o + 0.117 * e, 0.009, body, bright)
for j in range(2):
    ring(u - Z * (0.161 + j * 0.046), 0.216 * X, 0.224 * Y, 0.019, body, brass)
ring(u + 0.245 * Z, 0.052 * X, 0.049 * Z, 0.012, body, brass)
for s in sides:
    arc(
        [
            u + p(0.231 * s, -0.109, -0.157),
            u + p(0.16 * s, -0.116, 0.228),
            u + p(0.146 * s, 0.171, 0.207),
            p(0.209 * s, 0.078, 1.514),
            p(0.241 * s, 0.243, 1.226),
            p(0.236 * s, 0.169, 0.893),
        ],
        0.029,
        body,
        hide,
        43,
        10,
    )
    ring(p(0.211 * s, 0.213, 1.438), 0.039 * X, 0.047 * Z, 0.009, body, brass)
w = group("Keys")
o = p(0.097, 0.346, 0.903)
ring(o, 0.051 * X, 0.052 * Z, 0.008, w, brass)
for j in range(5):
    u = o + p(0.021 * (j - 2), 0.007 * j, -0.062)
    ring(u, 0.014 * X, 0.022 * Z, 0.004, w, brass)
    d = p((j - 2) * 0.032, 0.019, -0.149 + 0.036 * cos(j * 4))
    post(u, u + d, 0.007, w, brass)
    post(u + d, u + d + 0.029 * X, 0.008, w, brass)
for i in range(4):
    u = rig.data.bones["Tags"].head_local
    w = group(f"Guest.{i}")
    v = u + p((i - 1.5) * 0.078, 0.014 * i, -0.212 + 0.041 * cos(i * 4))
    post(u, v, 0.003, w, rope)

    def tag(t, c):
        r = 0.037 - 0.016 * ease((t - 0.76) * 4)
        return v + p(r * (c * 2 - 1), 0, (t - 1) * 0.138 + 0.021), w, (t, c)

    grid(9, 5, tag, enamel)
    ring(v, 0.01 * X, 0.01 * Z, 0.003, w, iron)
    for j in range(4):
        a = v - 0.029 * Z - j * 0.014 * Z + 0.003 * F
        post(a - 0.021 * X, a + 0.016 * X, 0.002, w, hide)
for i in range(9):
    u = rig.data.bones[f"Chain.{i}"].head_local
    w = group(f"Chain.{i}")
    for j in range(6):
        ring(
            u - j * 0.01667 * Z,
            0.009 * (X if j % 2 else Y),
            0.013 * Z,
            0.0027,
            w,
            brass,
            12,
            5,
        )
post(u - 0.095 * Z, u - 0.339 * Z, 0.066, w, brass, 26, 0.002)
post(u - 0.095 * Z, u - 0.066 * Z, 0.068, w, brass, 26, 0.028)
ring(u - 0.095 * Z, 0.067 * X, 0.067 * Y, 0.005, w, bright)
h.finish("Passengers by weight")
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
        - 0.051 * fall
        - 0.037 * walk * (1 + cos(2 * q))
        - 0.073 * recoil,
    )
    key("Root", Q(), shift)
    rot = Q(Z, 0.084 * sin(q) + -0.273 * pour + 0.387 * count + 0.171 * recoil) @ Q(
        X, 0.198 * pour - 0.14 * win + 0.11 * fall
    )
    key("Chest", rot)
    key(
        "Head",
        Q(Z, 0.146 * cos(q) + 0.391 * count + 0.254 * pour)
        @ Q(X, -0.039 + 0.035 * sin(q) - 0.151 * count - 0.16 * win + 0.207 * pour),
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
            Q(X, -0.097 - 0.381 * walk * max(0, -cos(phase)) - 0.055 * fall),
        )
        key(f"Eye.{s}", Q(Z, 0.137 * cos(2 * q) + 0.192 * count))
    key(
        "Keys",
        Q(X, -0.125 + 0.071 * cos(q) - 0.283 * pour - 0.244 * walk)
        @ Q(Y, 0.134 * sin(2 * q)),
    )
    key("Lens", Q(Y, 0.088 * sin(q)), Z * (0.002 * sin(q)))
    toss = beat("Attack", 0.214, 0.481, 0.506, 0.878)
    for s, (a, k, b) in arms.items():
        if s > 0:
            delta = p(
                -0.31 * toss,
                -0.213 * count + 0.232 * toss,
                0.023 * sin(q)
                + 0.15 * count
                - 0.347 * toss
                + 0.13 * win
                - 0.116 * fall,
            )
        else:
            delta = p(
                -0.091 * toss,
                0.021 * cos(q) + 0.093 * count,
                0.038 * sin(q) + 0.128 * count + 0.386 * win,
            )
        hand = Q(Z, 0.104 * cos(q) + 0.217 * s * count)
        dest = b + delta
        origin = chest + rot @ (a - chest)
        top, low, extra = solve(a, k, b, origin, dest, s * X - 0.62 * Z + 0.066 * Y)
        key(f"Arm.{s}", rot.inverted() @ top, rot.inverted() @ extra)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", hand, delta)
    for i in range(9):
        drag = beat(
            "Attack",
            0.18 + 0.012 * i,
            0.441 + 0.012 * i,
            0.491 + 0.011 * i,
            0.831 + 0.011 * i,
        )
        key(
            f"Chain.{i}",
            Q(
                X,
                (
                    -1.143 * toss - 0.29 * count + 0.044 * cos(q)
                    if i == 0
                    else -0.056 * drag + 0.017 * sin(2 * q - 0.47 * i)
                ),
            )
            @ Q(Y, 0.024 * cos(q - 0.21 * i) + 0.032 * count),
        )
    for i in range(4):
        key(
            f"Guest.{i}",
            Q(Y, 0.139 * sin(2 * q + 0.56 * i) - 0.172 * toss)
            @ Q(X, 0.294 * cos(q - 0.251 * i) - 0.382 * win - 0.172 * count),
        )


bake(rig, tuple(counts.values()), pose)
