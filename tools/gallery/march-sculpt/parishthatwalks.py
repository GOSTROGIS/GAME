"""The Parish That Walks • Procession Tide. Blender 4.3 -- parish_that_walks/model.glb."""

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
rng = random.Random(583311)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "The Parish That Walks", bpy.data.armatures.new("Dunmire")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = V((0, 0, 1.736))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = root + 0.161 * Z
joint("Nave", root, root + 0.725 * Z, "Root")
crown = V((0, -0.193, 3.023))
joint("Head", crown, crown + 0.273 * Z, "Nave")
peal = V((0, -0.163, 2.643))
joint("Bell", peal, peal - 0.772 * Z, "Nave")
joint("Tongue", peal - 0.127 * Z, peal - 0.813 * Z, "Bell")
legs = {}
for i in range(14):
    a = tau * i / 14
    d = sin(a) * X + cos(a) * F
    n = f"Choir.{i}"
    top = 0.493 * d + 1.217 * Z
    k = 0.714 * d + 0.611 * Z + 0.121 * F
    b = 0.838 * d + 0.129 * Z
    legs[n] = (top, k, b, d, i)
    joint(n, top, k, "Root")
    joint(n + ".Shin", k, b, n)
    joint(n + ".Foot", b, b + 0.175 * F - 0.081 * Z, n + ".Shin")
arms = {}
for s in sides:
    a = V((s * 0.299, -0.013, 2.851))
    k = V((s * 0.584, -0.156, 2.299 + 0.117 * s))
    b = V((s * 0.631, -0.671, 2.011 + 0.113 * s))
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Nave")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Handbell.{s}", b, b - 0.361 * Z, f"Forearm.{s}")
for i in range(8):
    p = V((0, 0.235, 2.924 - 0.112 * i))
    joint(f"Wake.{i}", p, p + 0.689 * Y, "Nave")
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
            np.array([0.497, 0.287, 0.121])
            if rough > 0.5
            else np.array([0.613, 0.736, 0.851])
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


h.front = cloth = patina("Drowned brocade", (0.054, 0.061, 0.047), 0.711, 0.09, 0.135)
wake = patina("Wake", (0.026, 0.043, 0.041), 0.792, 0.014, 0.091)
bronze = patina("Cathedral bronze", (0.173, 0.132, 0.084), 0.421, 0.679, 0.126)
gold = patina("Gilt ribs", (0.271, 0.166, 0.079), 0.418, 0.593, 0.136)
bells = patina("Handbells", (0.337, 0.224, 0.137), 0.324, 0.699, 0.075)
skin = patina("Rainstone", (0.094, 0.083, 0.078), 0.481, 0.249, 0.154)
rope = patina("Bell rope", (0.111, 0.073, 0.042), 0.811, 0, 0.177)
shade = patina("Vestibule", (0.018, 0.016, 0.022), 0.691)
spray = patina("Spray", (0.183, 0.412, 0.479), 0.176, 0.224, 0, 0.474)


def arc(points, r, w, m, n=10, k=5):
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


# The peal hangs inside a hollow, barrel-backed chapel. Carved ribs
# sweep around the apse and stop short of the centre on the open side.
w = group("Nave")


def nave(t, v):
    z, r = profile(
        [
            (1.484, 0.224),
            (1.649, 0.411),
            (1.942, 0.487),
            (2.411, 0.495),
            (2.731, 0.461),
            (2.915, 0.319),
            (3.017, 0.123),
        ],
        t,
    )
    a = pi * (0.421 + 1.158 * v)
    return (
        z * Z + (r + 0.023 * cos(17 * a + t * 4)) * (X * sin(a) + F * cos(a)),
        w,
        (v, t),
    )


grid(25, 81, nave, wake)
for j in range(7):
    z = 1.971 + j * 0.139
    r = 0.471 - 0.062 * (j / 7) ** 3

    def rib(t, v):
        a = 0.193 + (0.5 * tau - 0.193) * t
        b = cos(v * tau)
        c = sin(v * tau)
        shaped = lambda l: (1 if l > 0 else -1) * abs(l) ** 0.379
        d = F * cos(a) + X * sin(a)
        return (
            d * (r + 0.023 * shaped(b) + 0.031 * cos(a))
            + Z * (z + 0.043 * cos(2 * a) + 0.023 * shaped(c) + 0.014 * cos(7 * a)),
            w,
            (t, v),
        )

    for s in sides:

        def beam(t, v):
            a, b, u = rib(t, v)
            a.x *= s
            return a, b, u

        grid(29, 8, beam, bronze, s < 0)
        a = rib(0, 0)[0]
        a.x *= s
        post(a - 0.011 * s * X, a + 0.018 * s * X, 0.031, w, gold, 8)
        q = rib(0.151, 0)[0]
        q.x *= s
        bead(q, 0.022, w, gold)
for s in sides:

    def doorway(t):
        z, r, y = profile(
            [
                (1.619, 0.013, -0.491),
                (1.725, 0.237, -0.477),
                (1.91, 0.338, -0.432),
                (2.149, 0.353, -0.418),
                (2.617, 0.331, -0.396),
                (2.822, 0.289, -0.41),
                (2.943, 0.172, -0.341),
                (2.981, 0.009, -0.196),
            ],
            t,
        )
        return V((r * s, y, z))

    tube(doorway, 0.033, w, bronze, 29, 9)
    for k in [-1, 1]:
        tube(
            lambda t: doorway(t) + 0.023 * s * k * X + 0.022 * F, 0.009, w, gold, 29, 5
        )
    for k in range(27):
        bead(doorway(k / 27) + 0.032 * F, 0.008, w, gold)
    # Hands of the procession grip the ribs from both sides.
    for j in range(6):
        u = 0.146 + 0.121 * j + 0.029 * s
        grip = doorway(u)
        q = grip + 0.126 * s * X - 0.041 * F - 0.072 * Z
        arc(
            [q - 0.191 * F - 0.064 * Z, q, grip + 0.051 * s * X],
            lambda t: 0.049 - 0.017 * t,
            w,
            skin,
            8,
            7,
        )
        oval(
            grip + 0.046 * s * X + 0.024 * F,
            0.049 * X,
            0.037 * F,
            0.051 * Z,
            skin,
            w,
            9,
            6,
        )
        for i in range(4):
            a = grip + 0.034 * F + Z * (i - 1.5) * 0.022
            arc(
                [
                    a + 0.083 * s * X - 0.031 * Z,
                    a + 0.029 * s * X + 0.028 * F,
                    a - 0.019 * s * X + 0.018 * F,
                    a - 0.041 * s * X - 0.011 * F,
                ],
                lambda t: 0.012 - 0.005 * t,
                w,
                skin,
                8,
            )
        arc(
            [
                grip + 0.062 * s * X - 0.037 * Z,
                grip + 0.032 * s * X - 0.068 * Z + 0.033 * F,
                grip - 0.024 * s * X - 0.067 * Z + 0.024 * F,
            ],
            0.012,
            w,
            skin,
            6,
        )
        ring(q, 0.051 * F, 0.046 * Z, 0.007, w, gold, 11, 5)


def chime(p, size, w, m, large=False):
    # Concave flared skirt with inner wall, ornamental bands and open lip.
    def wall(t, v):
        z, r = profile(
            [
                (0, 0.01),
                (0.053, 0.176),
                (0.093, 0.201),
                (0.19, 0.214),
                (0.333, 0.219),
                (0.632, 0.247),
                (0.783, 0.281),
                (0.903, 0.339),
                (0.977, 0.371),
                (1, 0.364),
                (0.987, 0.327),
                (0.939, 0.317),
                (0.817, 0.266),
                (0.611, 0.211),
                (0.221, 0.184),
                (0.11, 0.143),
                (0.101, 0.01),
            ],
            t,
        )
        return p + size * ((X * cos(v * tau) + Y * sin(v * tau)) * r - z * Z), w, (v, t)

    grid(32 if large else 16, 39 if large else 15, wall, m)
    for z, r in (
        [
            (0.171, 0.214),
            (0.209, 0.217),
            (0.297, 0.221),
            (0.736, 0.273),
            (0.792, 0.288),
            (0.918, 0.347),
            (0.961, 0.365),
        ]
        if large
        else [(0.21, 0.221), (0.78, 0.284), (0.962, 0.358)]
    ):
        ring(
            p - z * size * Z,
            r * size * X,
            r * size * Y,
            size * 0.009,
            w,
            gold,
            31 if large else 14,
            5,
        )
    ring(
        p + 0.038 * size * Z, 0.081 * size * X, 0.094 * size * Z, 0.024 * size, w, m, 15
    )
    if large:
        for i in range(24):
            a = tau * i / 24
            d = sin(a) * X + cos(a) * F
            b = d.cross(Z)
            for z, r in [(0.249, 0.219), (0.766, 0.281)]:
                q = p + size * (r * d - z * Z)
                arc(
                    [
                        q - 0.018 * Z,
                        q + 0.019 * b,
                        q + 0.018 * Z,
                        q - 0.019 * b,
                        q - 0.018 * Z,
                    ],
                    0.004,
                    w,
                    bronze,
                    7,
                    4,
                )
                bead(q, 0.006, w, gold)
    ch = group("Tongue") if large else w
    post(p - 0.173 * size * Z, p - 1.011 * size * Z, 0.021 * size, ch, bronze, 9)
    bead(p - 1.024 * size * Z, 0.051 * size, ch, m)


w = group("Nave")
ring(peal + 0.077 * Z, 0.114 * Z, 0.061 * Y, 0.019, w, gold, 16)
post(peal - 0.064 * Y + 0.131 * Z, peal + 0.5 * Y + 0.131 * Z, 0.041, w, bronze, 11)
chime(peal, 0.832, group("Bell"), bronze, True)
# The congregation bears one immobile, blank votive face. Rain and
# knotted ribs stream from the thorn halo into the nave.
w = group("Head")
q = crown + 0.237 * Z


def saint(t, v):
    z, x, y = profile(
        [
            (-0.169, 0.008, 0.021),
            (-0.137, 0.047, 0.057),
            (-0.112, 0.067, 0.086),
            (-0.047, 0.089, 0.094),
            (-0.008, 0.096, 0.102),
            (0.03, 0.101, 0.101),
            (0.071, 0.096, 0.097),
            (0.112, 0.081, 0.092),
            (0.135, 0.057, 0.069),
            (0.147, 0.004, 0.009),
        ],
        t,
    )
    a = tau * v
    return (
        q + x * sin(a) * X + y * cos(a) * F + z * Z + 0.016 * Y * sin(t * pi * 1.9),
        w,
        (t, v),
    )


grid(29, 32, saint, skin)
halo = q + 0.144 * Y + 0.036 * Z
for j in range(3):

    def thorn(t):
        a = t * tau
        return (
            halo
            + (0.229 + 0.023 * j + 0.009 * sin(9 * a + j)) * (sin(a) * X + cos(a) * Z)
            + 0.011 * sin(11 * a + j * 2) * Y
        )

    tube(thorn, 0.009, w, gold if j == 1 else bronze, 41, 7)
    for i in range(19):
        p = thorn(i / 19)
        post(
            p, p + (p - halo) * 0.127 + rf(-0.021, 0.021) * Y, 0.008, w, gold, 6, 0.001
        )
        if (i + j) % 4 == 0:
            n = p - rf(0.011, 0.19) * Z
            post(p, n, 0.001, w, spray, 4)
            oval(n, 0.004 * X, 0.004 * Y, 0.014 * Z, spray, w, 6, 4)
for i in range(21):
    a = tau * i / 21
    d = X * sin(a) + F * cos(a)
    points = [
        q + 0.061 * d - 0.107 * Z,
        q + 0.053 * d - 0.137 * Z,
        q + 0.056 * d - 0.189 * Z,
        q + 0.111 * d - 0.247 * Z,
        q + 0.223 * d - 0.314 * Z,
        0.294 * d + 2.801 * Z,
    ]
    if cos(a) > 0.51:
        points[-1] = points[-2] + rf(0.117, 0.351) * F - rf(0.136, 0.387) * Z

    def wrap(t):
        return mix("Head", "Nave", ease((t - 0.271) * 2))

    arc(points, rf(0.007, 0.016), wrap, bronze if i % 4 == 1 else shade, 16, 6)
    if cos(a) > 0.51:
        for j in range(8):
            p = path(points, rf(0.157, 1)) + 0.009 * F - rf(0, 0.241) * Z
            oval(
                p,
                0.003 * X,
                0.003 * Y,
                rf(0.005, 0.021) * Z,
                spray,
                group("Nave"),
                5,
                4,
            )
for s, (a, k, b) in arms.items():
    arm = f"Arm.{s}"
    elbow = f"Forearm.{s}"

    def sleeve(t):
        return mix(arm, elbow, ease((t - 0.357) * 4.1))

    arc(
        [a, k, b],
        lambda t: 0.064 + 0.038 * (1 - t) + 0.014 * sin(t * 41),
        sleeve,
        cloth,
        19,
        11,
    )
    w = group(elbow)
    arc([k, k.lerp(b, 0.5), b], lambda t: 0.081 - 0.039 * t, w, skin, 12, 12)
    for t in [0.023, 0.197, 0.425, 0.741, 0.903]:
        e = (k - b).normalized()
        v = e.orthogonal().normalized()
        r = 0.087 - 0.039 * t
        ring(k.lerp(b, t), r * v, r * e.cross(v), 0.007, w, bronze, 11, 6)
    p = b + 0.021 * F - 0.033 * Z
    oval(p, 0.048 * X, 0.064 * F, 0.079 * Z, skin, w, 11, 9)
    for j in range(4):
        n = p + 0.023 * (j - 1.5) * X + 0.067 * F - 0.044 * Z
        arc(
            [
                n + 0.051 * Z - 0.04 * F,
                n + 0.024 * Z,
                n - 0.031 * Z,
                n - 0.061 * Y - 0.047 * Z,
                n - 0.074 * F - 0.028 * Z,
            ],
            0.014,
            w,
            skin,
            10,
            6,
        )
    arc(
        [
            p - 0.029 * s * X + 0.034 * Z,
            p - 0.056 * s * X - 0.034 * Z,
            p - 0.023 * s * X - 0.076 * Z,
        ],
        0.021,
        w,
        skin,
    )
    w = group(f"Handbell.{s}")
    post(b - 0.057 * Z, b - 0.141 * Z, 0.023, w, bronze, 11)
    chime(b - 0.133 * Z, 0.312, w, bells)
    if s > 0:
        for i in range(18):
            x = X if i % 2 else Y
            ring(
                b + 0.114 * X - 0.023 * i * Z,
                0.011 * x,
                0.017 * Z,
                0.003,
                w,
                gold,
                9,
                4,
            )
        arc([b, b + 0.061 * X + 0.021 * Z, b + 0.114 * X], 0.009, w, gold)
        chime(b + 0.114 * X - 0.433 * Z, 0.254, w, bronze)
# A folded pall covers the arm sockets. The stitched borders turn
# down at each corner into a long train behind the forearm.
for s, (a, k, b) in arms.items():

    def cope(t, v):
        q = path(
            [
                crown + 0.068 * s * X,
                a + 0.111 * Z + 0.072 * s * X,
                k + 0.131 * s * X + 0.191 * Z,
                k + 0.171 * s * X - 0.242 * Z + 0.194 * Y,
            ],
            t,
        )
        d = V(
            (
                s * 0.172 * (sin(pi * v) - 0.614),
                0.372 * (v - 0.387),
                0.026 * sin(t * 11 + v * 4),
            )
        )
        return (
            q + (0.468 + t) * d + 0.023 * sin(21 * v + 3 * t) * s * X,
            mix("Nave", f"Arm.{s}", ease((t - 0.091) * 1.779)),
            (t, v),
        )

    grid(26, 22, cope, cloth)
    for v in [0, 0.116, 0.96]:
        tube(lambda t: cope(t, v)[0], 0.009, lambda t: cope(t, v)[1], bronze, 23, 6)
    for i in range(22):
        q, w, _ = cope(i / 22, 0.073)
        bead(q + 0.019 * F, 0.009, w, gold)
# Fourteen independent barefoot walkers, in two interleaved ranks.
for n, (a, k, b, d, i) in legs.items():

    def weight(t):
        return mix(n, n + ".Shin", ease((t - 0.387) * 4.059))

    arc(
        [a, a.lerp(k, 0.5), k, b.lerp(k, 0.5), b],
        lambda t: 0.043 + 0.071 * (1 - t) + 0.016 * sin(6 * pi * t),
        weight,
        skin,
        16,
        9,
    )
    oval(k, 0.068 * X, 0.081 * Y, 0.091 * Z, skin, group(n), 9, 6)
    w = group(n + ".Foot")
    v = F + 0.249 * d.x * X
    x = V((-v.y, v.x, 0))

    def barefoot(t, u):
        y, r, z = profile(
            [
                (-0.059, 0.021, 0.094),
                (-0.041, 0.046, 0.139),
                (0.001, 0.054, 0.167),
                (0.046, 0.056, 0.136),
                (0.089, 0.051, 0.097),
                (0.146, 0.066, 0.076),
                (0.173, 0.068, 0.059),
                (0.191, 0.039, 0.051),
            ],
            t,
        )
        h = (
            0.004
            + z * (0.5 + 0.5 * cos(tau * u))
            + 0.022 * exp(-(((y - 0.084) / 0.031) ** 2))
        )
        return b - 0.129 * Z + v * y + r * x * sin(tau * u) + h * Z, w, (t, u)

    grid(13, 10, barefoot, skin)
    for j in range(5):
        r = 0.017 - 0.0016 * j
        p = b + (0.201 - 0.006 * j) * v - 0.108 * Z + (j - 2) * 0.025 * x
        oval(p, r * x, 0.041 * v, (0.021 - j * 0.001) * Z, skin, w, 8, 4)
        oval(p + 0.02 * v + 0.012 * Z, 0.009 * x, 0.011 * v, 0.004 * Z, skin, w, 6, 4)
        if j % 2 == 0:
            arc(
                [
                    b + 0.168 * v + (j - 2) * 0.021 * x - 0.076 * Z,
                    b + 0.081 * v + (j - 2) * 0.017 * x - 0.027 * Z,
                    b + 0.046 * v + 0.036 * Z,
                ],
                0.004,
                w,
                skin,
                6,
                4,
            )
    # Diamond-turned shroud with hand-gilt hems. Stagger both the
    # bottom and shoulder seams around the entire circumference.
    h0 = rf(0.037, 0.274)

    def winding(t, u):
        a = tau * (u - 0.5) / 11 + 0.056 * sin(4 * t + i)
        r = (
            0.306
            + 0.66 * t
            + 0.152 * sin(pi * t)
            + 0.037 * sin(11 * u + t * 3)
            + 0.023 * sin(t * 17 + u * 3 + i)
        )
        h = (
            1.947
            - 1.68 * t
            + t**4 * (0.061 * sin(11 * u + i) + 0.471 * abs(u - 0.51) + h0)
        )
        return (
            d * r * cos(a) + d.cross(Z) * r * sin(a) + h * Z + 0.091 * sin(pi * t) * F,
            (
                mix("Root", n, ease((t - 0.375) * 3.287))
                if t < 0.687
                else mix(n, n + ".Foot", ease((t - 0.687) * 3.437))
            ),
            (u, t),
        )

    grid(21, 15, winding, cloth if i % 2 else wake)
    for side in [0, 0.989]:
        tube(
            lambda t: winding(t, side)[0],
            0.006,
            lambda t: winding(t, side)[1],
            gold if i % 3 == 1 else rope,
            20,
            4,
        )
    if i % 3 == 1:
        p = winding(0.309, 0.65)[0] + 0.076 * d
        arc([peal - 0.851 * Z, p + 0.327 * Z, p], 0.009, group("Root"), rope)
        chime(p, 0.243, group("Root"), bronze)
# Light torn ribbons on the outgoing current. Each strip has a
# different spine, fold width and angular drag under acceleration.
for i in range(8):
    w = group(f"Wake.{i}")
    s = (-1) ** i

    def streamer(t, v):
        x = 0.181 + 0.482 * t + 0.139 * sin(t * 4 + i)
        y = 0.261 + t * (1.171 - 0.043 * i) + 0.063 * sin(9 * t + i)
        z = (
            2.924
            - 0.112 * i
            - (0.281 + 0.114 * i) * t
            - 0.153 * sin(7 * t + 0.54 * i)
            + 0.058 * sin(21 * t + i)
        )
        q = V((x * s, y, z))
        edge = (2 * v - 1) * (0.126 + (i % 3) * 0.03) * (0.991 - t**3)
        return (
            q
            + edge * (s * X * cos(7 * t) + Z * sin(7 * t) + 0.331 * Z)
            + 0.023 * Z * sin(t * 6 + 13 * v)
            - 0.124 * Z * t**8,
            w,
            (t, v),
        )

    grid(24, 9, streamer, cloth if i % 2 else wake)
    for b in (0, 1):
        tube(lambda t: streamer(t, b)[0], 0.005, w, bronze, 21, 4)
h.finish("The Parish That Walks • Procession Tide")
counts = dict(Idle=142, Move=48, Attack=126, Hit=37, Victory=147, Yield=113)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 126, b / 126, c / 126, d / 126)

    gait = float(name == "Move")
    collect = cue(0, 15, 21, 34)
    reply = cue(14, 29, 31, 42)
    rear = cue(26, 46, 52, 64)
    tide = cue(51, 68, 71, 101)
    wash = cue(71, 88, 99, 122)
    hit = beat("Hit", 0, 0.218, 0.244, 0.654)
    shock = beat("Hit", 0.217, 0.571, 0.642, 0.997)
    rise = beat("Victory", 0.034, 0.337, 0.622, 0.955)
    offer = beat("Victory", 0.304, 0.581, 0.73, 0.992)
    fall = beat("Yield", 0.033, 0.842)
    drop = beat("Yield", 0.424, 0.995)
    wave = sin(p)
    shift = V(
        (
            0.048 * wave
            + 0.107 * gait * cos(p)
            - 0.102 * collect
            + 0.121 * reply
            - 0.118 * tide
            + 0.179 * hit,
            0.044 * wave + 0.181 * rear - 0.883 * tide + 0.213 * hit + 0.143 * fall,
            0.031 * wave
            + 0.074 * gait * cos(2 * p)
            - 0.093 * collect
            - 0.119 * reply
            + 0.06 * rear
            - 0.229 * tide
            - 0.081 * wash
            - 0.151 * hit
            + 0.135 * rise
            - 0.389 * fall,
        )
    )
    key("Root", Q(), shift)
    for n, (a, k, b, d, i) in legs.items():
        phase = p + pi * (i % 2)
        stride = cue(31, 51, 72, 95) if i % 2 else cue(51, 68, 95, 116)
        target = (
            b + (0.261 * cos(phase) * F + 0.172 * max(0, sin(phase)) ** 2 * Z) * gait
        )
        target += (
            stride * (0.739 * F + 0.064 * d)
            + 0.241 * sin(pi * stride) * Z
            + 0.213 * fall * d
        )
        top, bottom, slide = solve(a, k, b, a + shift, target, F + 0.276 * d)
        key(n, top, slide)
        key(n + ".Shin", top.inverted() @ bottom)
        key(n + ".Foot", bottom.inverted())
    # Gather the two small bells in reverse order. A lift of the
    # cathedral bell precedes a forward bow and a single, late peal.
    lean = Q(
        Z,
        0.037 * wave
        + 0.081 * gait * sin(p)
        - 0.277 * collect
        + 0.261 * reply
        - 0.228 * rear
        + 0.074 * tide
        + 0.193 * wash
        + 0.239 * hit
        + 0.317 * rise
        - 0.294 * offer,
    ) @ Q(
        X,
        0.037 * sin(p * 2)
        + 0.039 * gait
        - 0.176 * rear
        + 0.289 * tide
        - 0.054 * wash
        - 0.193 * hit
        + 0.081 * shock
        + 0.077 * rise
        + 0.274 * fall,
    )
    key("Nave", lean)
    key(
        "Head",
        Q(
            Z,
            0.098 * wave
            + 0.084 * gait
            + 0.423 * collect
            - 0.451 * reply
            + 0.298 * rear
            - 0.124 * tide
            - 0.338 * hit
            - 0.327 * rise
            + 0.274 * offer
            + 0.417 * fall,
        )
        @ Q(
            X,
            0.069 * wave
            - 0.149 * rear
            + 0.131 * tide
            + 0.197 * shock
            - 0.136 * rise
            + 0.357 * drop,
        ),
    )
    key(
        "Bell",
        Q(
            X,
            0.064 * sin(2 * p)
            + 0.081 * gait
            - 0.225 * rear
            - 0.716 * tide
            + 0.139 * wash
            - 0.184 * hit
            + 0.119 * rise
            - 0.211 * offer
            - 0.197 * fall,
        )
        @ Q(
            Y,
            0.079 * wave
            - 0.21 * collect
            + 0.199 * reply
            + 0.097 * shock
            - 0.101 * rise
            + 0.113 * drop,
        ),
    )
    key(
        "Tongue",
        Q(
            X,
            0.116 * sin(2 * p - 0.731)
            + 0.092 * gait
            + 0.293 * rear
            - 0.251 * tide
            - 0.19 * wash
            + 0.273 * shock
            + 0.133 * rise
            - 0.157 * offer
            + 0.071 * drop,
        ),
    )
    for s in sides:
        hand = collect if s > 0 else reply
        key(
            f"Arm.{s}",
            Q(
                Y,
                -s
                * (
                    0.118
                    + 0.079 * wave
                    + 0.137 * hand
                    + 0.411 * rear
                    + 0.019 * tide
                    + 0.191 * hit
                    + 0.516 * rise
                    - 0.112 * drop
                ),
            )
            @ Q(
                X,
                0.093 * s * wave
                + 0.261 * gait * s * sin(p)
                - 0.411 * hand
                - 0.221 * rear
                - 0.649 * tide
                + 0.064 * wash
                - 0.167 * shock
                - 0.244 * offer
                + 0.107 * fall,
            ),
        )
        key(
            f"Forearm.{s}",
            Q(
                X,
                0.088 * wave
                - 0.812 * hand
                - 0.386 * rear
                + 0.281 * tide
                + 0.171 * hit
                - 0.711 * offer
                + 0.229 * drop,
            ),
        )
        key(
            f"Handbell.{s}",
            Q(
                X,
                0.161 * sin(p + 0.384 * s)
                + 0.159 * gait
                - 0.224 * hand
                + 0.654 * rear
                - 0.533 * tide
                + 0.287 * wash
                - 0.761 * shock
                + 0.281 * rise
                - 0.124 * offer
                + 0.079 * fall,
            ),
        )
    for i in range(8):
        lag = cue(54 + i, 72 + i, 78 + i, 109 + i)
        key(
            f"Wake.{i}",
            Q(
                X,
                0.112 * sin(2 * p + i)
                + 0.083 * gait
                - 0.214 * rear
                + 0.241 * lag
                - 0.159 * hit
                + 0.164 * rise
                - 0.161 * drop,
            )
            @ Q(
                Z,
                0.118 * sin(p + i)
                + 0.141 * reply
                - 0.126 * collect
                + 0.171 * wash
                + 0.114 * shock
                + 0.169 * offer,
            ),
        )


bake(rig, tuple(counts.values()), pose)
