"""Nim Tremain • The Pelt Court. Blender 4.3 -- nim_tremain/model.glb.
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
rng = random.Random(81905)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Nim Tremain", bpy.data.armatures.new("The Pelt Court")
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
head = p(0.016, 0.099, 1.801)
jaw = head + p(0, 0.138, -0.033)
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
    b = p(0.176 * s, -0.038 - 0.104 * s, 0.096)
    legs[s] = a, k, b
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b + 0.166 * F, f"Shin.{s}")
    a = p(0.243 * s, 0.037, 1.503)
    k = p(s * 0.387, 0.114, 1.171 + 0.041 * s)
    b = p(-0.18 + 0.319 * s, 0.303 + 0.109 * s, 1.098 + 0.227 * s)
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.093 * F, "Root")
    joint(
        f"Eye.{s}",
        head + p(s * 0.119, 0.091, 0.02),
        head + p(s * 0.144, 0.114, 0.024),
        "Head",
    )
    u = p(0.129 * s, 0.018, 0.956)
    joint(f"Coat.{s}", u, u - 0.417 * Z, "Root")
u = head + p(0.162, 0.117, -0.183)
joint("Knot", u, u - 0.221 * Z, "Chest")
joint("Tail", u - 0.221 * Z, u - 0.436 * Z, "Knot")
board = arms[1][2] + p(-0.018, -0.032, 0.03)
joint("Board", board, board + 0.231 * X, "Hand.1")
joint("Twin", board, board - 0.214 * X, "Board")
grip = arms[-1][2] + p(0, 0.063, 0)
joint("Ring", grip, grip - 0.083 * Z, "Hand.-1")
cap = grip - 0.083 * Z
joint("Buoy", cap, cap - 0.61 * Z, "Ring")
lamp = cap + p(0, 0.079, -0.276)
joint("Flame", lamp, lamp - 0.166 * Z, "Buoy")
joint("Clapper", cap - 0.491 * Z, cap - 0.689 * Z, "Buoy")
u = p(-0.202, 0.218, 0.951)
joint("Rope", u, u - 0.202 * Z, "Root")
for s in sides:
    u = arms[s][1] + p(s * 0.042, -0.062, 0.019)
    joint(f"Plume.{s}", u, u - 0.358 * Z, f"Arm.{s}")
for i in range(2):
    joint(f"Echo.{i}", lamp, lamp + 0.217 * F, "Root")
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


def egg(o, x, y, z, w, m, k=16):
    oval(o, x * X, y * Y, z * Z, m, w, k, k // 2)


black = patina("Velvet remiges", (0.009, 0.012, 0.017), 0.581, 0, 0.026)
slate = patina("Slate tips", (0.028, 0.033, 0.041), 0.649, 0, 0.069)
pearl = patina("Winter down", (0.576, 0.523, 0.443), 0.813, 0, 0.113)
cobalt = patina("Cobalt blue", (0.014, 0.171, 0.574), 0.251, 0.16)
amber = patina("Amber ring", (0.927, 0.319, 0.018), 0.355)
coral = patina("Vermilion bill", (0.706, 0.079, 0.009), 0.422, 0, 0.113)
tealcloth = patina("Storm serge", (0.022, 0.064, 0.051), 0.841, 0, 0.176)
rope = patina("Coir", (0.234, 0.139, 0.056), 0.86, 0, 0.177)
egg(head, 0.178, 0.201, 0.181, mask, black, 43)
for i in range(579):
    a = rf(0, tau)
    b = rf(-0.452, 1.482)
    u = head + p(0.174 * sin(a) * cos(b), 0.199 * cos(a) * cos(b), 0.181 * sin(b))
    arc(
        [u, u + 0.009 * Z + 0.033 * Y, u + 0.064 * Y - 0.032 * Z],
        lambda t: 0.0061 * (1 - t * t),
        mask,
        rng.choice([slate, black, black]),
        11,
        5,
    )
for s in sides:
    egg(head + p(0.119 * s, 0.044, -0.008), 0.067, 0.158, 0.133, mask, pearl, 36)
    for i in range(241):
        a = rf(1.171, 4.638)
        b = rf(0.963, 1.501)

        def barb(t, v):
            k = a + 0.113 * t + 0.067 * (v - 0.5) * (1 - t)
            d = b + 0.36 * t
            return (
                head
                + p(
                    s * (0.119 + 0.068 * cos(d)),
                    0.044 + 0.156 * cos(k) * sin(d) - 0.012 * t,
                    -0.008 + 0.132 * sin(k) * sin(d) - 0.006 * t,
                ),
                mask,
                (t, v),
            )

        grid(6, 3, barb, pearl)
    e = head + p(s * 0.173, 0.099, 0.024)
    for j in sides:
        arc(
            [e + 0.043 * F, e + 0.026 * j * Z, e - 0.113 * F - 0.012 * Z],
            lambda t: 0.009 * (1 - t * t),
            mask,
            black,
            21,
            8,
        )
    n = group(f"Eye.{s}")
    bead(e, 0.027, n, hide)
    bead(e + 0.011 * s * X, 0.022, n, pitch)
    bead(e + 0.031 * s * X + 0.006 * Z, 0.004, n, sun)
    arc(
        [e + 0.024 * F + 0.029 * Z, e + 0.043 * Z, e - 0.03 * F + 0.033 * Z],
        lambda t: 0.008 * sin(t * pi),
        mask,
        cobalt,
        24,
        8,
    )
    egg(head + p(0.099 * s, 0.172, -0.024), 0.024, 0.044, 0.026, mask, amber)


def bill(t, v, s):
    y, x, z, d = profile(
        [
            (0.114, 0.095, -0.034, 0.168),
            (0.173, 0.088, -0.026, 0.142),
            (0.236, 0.079, -0.032, 0.113),
            (0.317, 0.046, -0.056, 0.066),
            (0.35, 0.017, -0.078, 0.035),
            (0.361, 0.001, -0.091, 0.001),
        ],
        t,
    )
    a = pi * v
    return (
        head
        + p(
            x * cos(a),
            y,
            z + s * d * (0.449 if s < 0 else 1) * sin(a) ** 0.83 + s * 0.002,
        ),
        mask if s > 0 else chin,
        (t, v),
    )


for s in sides:
    for a, b, m in [
        (0, 0.244, slate),
        (0.244, 0.291, amber),
        (0.291, 0.486, coral),
        (0.486, 0.509, amber),
        (0.509, 0.669, coral),
        (0.669, 0.691, rust),
        (0.691, 1, coral),
    ]:
        grid(13, 31, lambda t, v: bill(a + (b - a) * t, v, s), m)
        tube(lambda v: bill(b, v, s)[0], 0.0021, mask if s > 0 else chin, m, 31, 6)
for s in [0, 1]:
    tube(lambda t: bill(t, s, 1)[0] - 0.002 * Z, 0.003, mask, strap, 31, 7)


def pea(t, v):
    a = tau * v
    z, r, d, o = profile(
        [
            (0.547, 0.342, 0.294, 0.008),
            (0.736, 0.315, 0.257, 0.01),
            (0.973, 0.248, 0.204, 0.017),
            (1.13, 0.246, 0.194, 0.034),
            (1.401, 0.281, 0.221, 0.051),
            (1.505, 0.253, 0.176, 0.062),
            (1.581, 0.151, 0.143, 0.076),
        ],
        t,
    )
    f = 0.009 * cos(13 * a + 6 * t) + 0.008 * sin(24 * a - 3 * t)
    w = (
        mix("Root", f"Coat.{1 if sin(a)>0 else -1}", 1 - ease(t * 3))
        if t < 0.33
        else mix("Root", "Chest", ease((t - 0.33) * 2.76))
    )
    return (
        p(
            (r + f) * sin(a),
            o + (d + f) * cos(a),
            z + 0.062 * sin(3 * a) * (1 - t) ** 4,
        ),
        w,
        (t, v),
    )


grid(62, 99, pea, tealcloth)
arc([chest + 0.164 * Z, head - 0.072 * Z, head], 0.131, body, black, 21, 16)
for s in sides:
    for i in range(8):
        u, w, _ = pea(0.054 + 0.107 * i, 0.069 * s)
        stud(u, F, 0.021, w)
    arc(
        [
            p(0.131 * s, 0.259, 1.362),
            p(0.221 * s, 0.193, 1.549),
            p(0.193 * s, 0.033, 1.581),
            p(0.142 * s, -0.152, 1.412),
            p(0.124 * s, -0.213, 0.935),
        ],
        0.033,
        body,
        hide,
        24,
        10,
    )
    u = p(0.179 * s, 0.243, 1.443)
    post(u - 0.046 * X, u + 0.046 * X, 0.012, body, brass)
    for j in sides:
        post(u + 0.039 * j * X, u + 0.039 * j * X + 0.067 * Z, 0.007, body, brass)
for i in range(3):
    ring(
        p(0, 0.028, 0.972 + 0.022 * i), 0.268 * X, 0.231 * Y, 0.019, waist, hide, 53, 7
    )
for i in range(5):
    u = p(-0.212, 0.19, 0.848) + 0.011 * i * F
    ring(u, 0.081 * X, 0.146 * Z, 0.013, group("Rope"), rope)


def knit(t, v):
    a = tau * v
    r = 0.196 + 0.021 * sin(t * 13) + 0.02 * sin(a * 4 + t * 3)
    return (
        p(r * sin(a), 0.064 + r * cos(a), 1.473 + 0.19 * t + 0.042 * sin(a)),
        body,
        (t, v),
    )


mustard = patina("Crooked mustard", (0.381, 0.163, 0.009), 0.831, 0, 0.252)
for j in range(8):
    m = mustard if j % 2 == 0 else wool
    grid(6, 76, lambda t, v: knit((j + t) / 8, v), m)

    def tongue(t, v):
        q = (t + j) / 8
        return (
            p(
                0.163 + 0.09 * (v - 0.5) + 0.023 * sin(q * 9),
                0.211 + 0.149 * sin(q * 2) + 0.017 * sin(v * 9),
                1.581 - 0.493 * q,
            ),
            mix("Knot", "Tail", ease(q * 4 - 1.5)),
            (t, v),
        )

    grid(6, 21, tongue, m)
for s in sides:
    a, k, b = legs[s]
    thigh, shin, shoe = [group(f"{n}.{s}") for n in ("Thigh", "Shin", "Foot")]
    arc([a, k], lambda t: 0.12 + 0.015 * sin(26 * t), thigh, strap, 29, 17)
    egg(k, 0.107, 0.108, 0.115, shin, strap)
    arc([k, b], lambda t: 0.102 + 0.014 * cos(39 * t) - 0.066 * t, shin, wool, 41, 17)
    for i in range(4):
        ring(
            k.lerp(b, 0.672 + 0.077 * i),
            0.068 * X,
            0.067 * Y + 0.012 * Z,
            0.016,
            shin,
            hide,
        )
    egg(b - 0.019 * Z, 0.051, 0.061, 0.052, shoe, coral)

    def toe(t, j):
        return b + p(
            j * 0.106 * t,
            0.215 * t - 0.036 * t * abs(j),
            -0.024 - 0.049 * t - 0.009 * sin(pi * t),
        )

    for j in (-1, 0, 1):
        tube(lambda t: toe(t, j), lambda t: 0.031 - 0.011 * t, shoe, coral, 17, 9)
        arc(
            [toe(0.951, j), toe(1, j) + 0.013 * F, toe(1, j) + 0.039 * F - 0.019 * Z],
            lambda t: 0.015 * (1 - t),
            shoe,
            strap,
        )
    for j in (-1, 0):

        def web(t, v):
            q = t * (1 - 0.139 * sin(pi * v))
            return (
                toe(q, j).lerp(toe(q, j + 1), v) - 0.008 * sin(pi * v) * Z,
                shoe,
                (t, v),
            )

        grid(15, 15, web, coral)
    a, k, b = arms[s]
    arm, low, hand = [group(f"{n}.{s}") for n in ("Arm", "Forearm", "Hand")]
    egg(a, 0.103, 0.107, 0.099, arm, tealcloth)
    arc([a, k], lambda t: 0.102 + 0.012 * cos(22 * t), arm, tealcloth, 31, 18)
    egg(k, 0.103, 0.097, 0.104, low, tealcloth)
    arc(
        [k, b],
        lambda t: 0.096 + 0.012 * cos(22 * t) - 0.031 * t,
        low,
        tealcloth,
        27,
        18,
    )
    post(k.lerp(b, 0.791), k.lerp(b, 0.956), 0.083, low, hide)
    egg(b, 0.063, 0.065, 0.057, hand, black)
    for i in range(4):
        u = b + p(0.036 - 0.022 * i, 0.021, 0.029)
        arc(
            [
                u,
                u + p(0, 0.044, 0.013),
                u + p(0, 0.067, -0.013),
                u + p(0, 0.042, -0.063),
            ],
            0.014,
            hand,
            black,
            14,
            9,
        )
    arc(
        [b, b + p(-s * 0.043, 0.037, -0.014), b + p(-s * 0.014, 0.062, -0.054)],
        0.022,
        hand,
        slate,
    )
    w = group(f"Plume.{s}")
    for i in range(31):
        l = i / 31
        u = k + p(
            s * (0.042 + 0.036 * sin(i)), 0.019 - 0.142 * l, 0.041 + rf(-0.008, 0.01)
        )

        def quill(t, v):
            x = 0.024 * sin(t * pi) ** 0.46 * (2 * v - 1)
            return (
                u
                + p(
                    s
                    * (
                        0.064 * sin(t * pi)
                        + 0.085 * t
                        + 0.043 * t * l
                        + 0.006 * sin(pi * v)
                    ),
                    x - (0.163 + 0.081 * l) * t,
                    -(0.421 - 0.21 * l) * t - x * 0.367,
                ),
                w,
                (t, v),
            )

        grid(16, 7, quill, black if i % 3 else slate)
        tube(lambda t: quill(t, 0.5)[0], 0.0014, w, strap, 15, 5)
# A pair of bleached oak name boards pass through the same fist
for j, name in enumerate(["Board", "Twin"]):
    w = group(name)
    u = board + p(0, -0.031, 0.052 - 0.11 * j)
    post(u - 0.201 * X, u + 0.201 * X, 0.046, w, pearl, 8)
    for s in sides:
        egg(u + s * 0.201 * X, 0.047, 0.042, 0.046, w, pearl)
        stud(u + 0.211 * s * X + 0.039 * F, F, 0.015, w)
        for i in range(6):
            a = u + p(0.159 * s, 0.038, 0.007 * i - 0.017)
            post(a, a - 0.082 * s * X, 0.001, w, hide, 5)
w = group("Ring")
ring(grip - 0.041 * Z, 0.064 * X, 0.047 * Z, 0.012, w, iron)
w = group("Buoy")
red = patina("Chipped buoy", (0.296, 0.034, 0.014), 0.463, 0.411, 0.681)
post(cap, cap - 0.038 * Z, 0.071, w, red, 21)


def bell(t, v):
    z, r = profile(
        [
            (-0.596, 0.226),
            (-0.553, 0.219),
            (-0.496, 0.193),
            (-0.172, 0.133),
            (-0.085, 0.096),
            (0, 0.058),
        ],
        t,
    )
    a = tau * (0.128 + 0.744 * v)
    return cap + p(sin(a) * r, cos(a) * r, z), w, (t, v)


grid(24, 49, bell, red)
for i in range(4):
    tube(lambda t: bell(t, i / 3)[0], 0.008, w, iron, 22, 6)
for j in range(3):
    r = [0.217, 0.189, 0.119][j]
    ring(cap - [0.571, 0.482, 0.151][j] * Z, r * X, r * Y, 0.012, w, brass, 40, 8)
post(cap - 0.581 * Z, cap - 0.615 * Z, 0.229, w, red, 36)
u = cap - 0.491 * Z
post(u, u - 0.176 * Z, 0.015, group("Clapper"), iron)
bead(u - 0.178 * Z, 0.029, group("Clapper"), brass)
w = group("Flame")
post(lamp + 0.139 * Z, lamp, 0.009, w, brass)
egg(lamp - 0.078 * Z, 0.083, 0.086, 0.131, w, fire)
egg(lamp - 0.078 * Z + 0.044 * F, 0.056, 0.063, 0.109, w, sun)
for s in sides:
    flange(lamp + (0.132 * s - 0.078) * Z, s * Z, 0.092, 0.014, w)
for i in range(8):
    a = tau * i / 8
    e = X * sin(a) + F * cos(a)
    arc(
        [
            lamp + 0.064 * Z + 0.071 * e,
            lamp - 0.075 * Z + 0.117 * e,
            lamp - 0.207 * Z + 0.082 * e,
        ],
        0.005,
        w,
        brass,
    )
for i in range(2):
    w = group(f"Echo.{i}")
    for j in range(2):
        ring(
            lamp + 0.04 * j * F,
            (0.296 - 0.03 * j) * X,
            (0.296 - 0.03 * j) * Z,
            0.009,
            w,
            sun if j else fire,
            43,
            7,
        )
u = p(0, -0.296, 1.244)
post(u - 0.411 * Z, u + 0.521 * Z, 0.038, body, iron, 8)
ring(u + 0.586 * Z, 0.079 * X, 0.079 * Z, 0.019, body, iron)
post(u + 0.383 * Z - 0.338 * X, u + 0.383 * Z + 0.338 * X, 0.037, body, iron, 12)
for s in sides:
    arc(
        [u - 0.416 * Z, u + p(0.246 * s, 0, -0.329), u + p(0.389 * s, 0, -0.117)],
        lambda t: 0.044 - 0.017 * t,
        body,
        iron,
        21,
        12,
    )
    post(
        u + p(0.366 * s, 0, -0.153),
        u + p(0.429 * s, 0, -0.038),
        0.067,
        body,
        iron,
        4,
        end=0.001,
    )
    for j in range(6):
        ring(
            u + 0.363 * Z + s * (0.089 + 0.021 * j) * X,
            0.051 * Y,
            0.058 * Z,
            0.012,
            body,
            rope,
        )
    arc(
        [
            u + 0.366 * Z + 0.148 * s * X,
            u + 0.139 * Z,
            u - 0.118 * Z - 0.111 * s * X,
            p(-0.213 * s, -0.119, 1.096),
        ],
        0.022,
        body,
        rope,
        21,
        9,
    )
h.finish("Two ships by one name")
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
        - 0.056 * fall
        - 0.037 * walk * (1 + cos(2 * q))
        - 0.073 * recoil,
    )
    key("Root", Q(), shift)
    rot = Q(Z, 0.084 * sin(q) + 0.213 * pour - 0.293 * count + 0.171 * recoil) @ Q(
        X, 0.089 * pour - 0.14 * win + 0.157 * fall
    )
    key("Chest", rot)
    key(
        "Head",
        Q(Z, 0.146 * cos(q) + 0.391 * count + 0.254 * pour)
        @ Q(X, -0.093 + 0.055 * sin(q) - 0.151 * count - 0.16 * win + 0.207 * pour),
    )
    key("Jaw", Q(X, -0.037 * sin(q) - 0.081 * count - 0.045 * win - 0.239 * pour))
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
            f"Plume.{s}",
            Q(X, 0.313 * sin(q + s) - 0.324 * pour + 0.192 * win)
            @ Q(Y, -s * (0.241 + 0.57 * count + 0.491 * win)),
        )
    key("Rope", Q(X, -0.108 + 0.11 * cos(q) - 0.22 * pour) @ Q(Y, 0.086 * sin(q)))
    key("Knot", Q(X, 0.09 * cos(q) - 0.169 * pour) @ Q(Y, 0.133 * sin(q)))
    key("Tail", Q(Y, 0.229 * sin(q - 1) + 0.331 * count))
    for s, (a, k, b) in arms.items():
        if s < 0:
            delta = p(
                0.022 * sin(q) - 0.104 * count + 0.287 * pour,
                -0.264 * count + 0.426 * pour,
                0.028 * cos(q)
                + 0.326 * count
                + 0.401 * pour
                + 0.642 * win
                + 0.151 * fall,
            )
            hand = Q(Y, 0.082 * sin(q) - 0.081 * count) @ Q(
                X, 0.035 * sin(q) - 0.377 * pour
            )
        else:
            delta = p(
                0.036 * sin(q) + 0.086 * count + 0.054 * pour,
                0.024 * cos(q) + 0.086 * pour,
                0.028 * sin(q) - 0.084 * count + 0.093 * win - 0.183 * fall,
            )
            hand = Q(Z, -0.213 + 0.096 * cos(q) + 0.126 * count) @ Q(
                Y, -0.236 - 0.179 * win + 0.226 * fall
            )
        dest = b + delta
        origin = chest + rot @ (a - chest)
        top, low, extra = solve(a, k, b, origin, dest, s * X - 0.62 * Z + 0.066 * Y)
        key(f"Arm.{s}", rot.inverted() @ top, rot.inverted() @ extra)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", hand, delta)
    key("Twin", Q(Y, 0.132 + 0.081 * sin(q) - 0.479 * win - 0.344 * count))
    key(
        "Buoy",
        Q(X, 0.142 * cos(q) + 0.526 * count - 0.918 * pour)
        @ Q(Y, 0.27 + 0.146 * sin(q)),
    )
    key("Flame", Q(X, 0.114 * cos(q) - 0.199 * win - 0.211 * pour))
    key("Clapper", Q(X, 0.361 * cos(2 * q) + 0.896 * pour - 0.413 * count))
    for i in range(2):
        peak = 0.516 + 0.122 * i
        r = beat("Attack", peak - 0.129, peak, peak + 0.004, peak + 0.29)
        life = beat("Attack", peak - 0.13, peak - 0.048, peak + 0.019, peak + 0.054)
        key(
            f"Echo.{i}",
            Q(Y, r * 5),
            p(0.267 + 0.242 * r, 1.004 + 1.213 * r, 0.448 - 0.191 * r),
        )
        f = rig.pose.bones[f"Echo.{i}"]
        f.scale = (0.001 + life,) * 3
        f.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
