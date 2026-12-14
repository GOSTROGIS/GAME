"""Processional Ram • The Last Gate. Blender 4.3 -- processional_ram/model.glb."""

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
rng = random.Random(491002)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Processional Ram", bpy.data.armatures.new("Hollow Abbey")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = V((0, 0.311, 1.291))
chest = V((0, -0.363, 1.423))
neck = V((0, -0.674, 1.693))
head = V((0, -0.983, 2.141))
tail = V((0, 1.104, 1.432))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, neck, "Root")
joint("Neck", neck, head, "Chest")
joint("Head", head, head - 0.312 * Y + 0.011 * Z, "Neck")
joint("Muzzle", head - 0.134 * Y - 0.103 * Z, head - 0.341 * Y - 0.081 * Z, "Head")
joint("Tail", tail, tail + 0.318 * Y - 0.416 * Z, "Root")
bell = V((0, -1.078, 1.716))
joint("Bell", bell, bell - 0.313 * Z, "Neck")
joint("Clapper", bell - 0.097 * Z, bell - 0.294 * Z, "Bell")
legs = {}
for s in sides:
    ear = head + 0.154 * s * X + 0.017 * Z
    joint(f"Ear.{s}", ear, ear + 0.246 * s * X + 0.047 * Z, "Head")
    p = V((s * 0.376, -0.202, 1.571))
    joint(f"Mantle.{s}", p, p - 0.672 * Z, "Chest")
    p = head + V((s * 0.619, -0.012, -0.428))
    joint(f"Chime.{s}", p, p - 0.201 * Z, "Head")
    for fore in (True, False):
        n = ("Fore" if fore else "Hind") + f".{s}"
        a = V((s * 0.227, -0.547 if fore else 0.753, 1.366 if fore else 1.326))
        k = V((s * 0.293, -0.643 if fore else 1.101, 0.712 if fore else 0.749))
        b = V(
            (
                s * (0.307 if fore else 0.243),
                (-0.673 if fore else 0.904) + s * (0.172 if fore else -0.193),
                0.148,
            )
        )
        legs[n] = (a, k, b)
        joint(n, a, k, "Root")
        joint(n + ".Cannon", k, b, n)
        joint(n + ".Hoof", b, b + 0.183 * F - 0.087 * Z, n + ".Cannon")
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


h.front = coat = patina("Pilgrim fleece", (0.516, 0.363, 0.233), 0.666, 0.036, 0.617)
fawn = patina("Wool fringe", (0.287, 0.183, 0.089), 0.786, 0.017, 0.427)
wool = patina("Lamb white", (0.731, 0.572, 0.361), 0.68, 0.041, 0.32)
pitch = patina("Tea shadow", (0.089, 0.036, 0.016), 0.651)
hoof = patina("Dark horn", (0.092, 0.046, 0.028), 0.351, 0.336, 0.074)
skin = patina("Rose leather", (0.382, 0.183, 0.121), 0.68, 0.049, 0.191)
shadow = patina("Pupil", (0.016, 0.007, 0.003), 0.155)
iris = patina("Copper iris", (0.262, 0.111, 0.017), 0.299, 0.058, 0, 0.106)
brass = patina("Chapel brass", (0.467, 0.213, 0.061), 0.302, 0.663, 0.191)
gold = patina("Goldwork", (0.759, 0.437, 0.152), 0.268, 0.572, 0.148)
pearl = patina("Mother of pearl", (0.593, 0.422, 0.384), 0.239, 0.419, 0.41)
white = patina("Glass bead", (0.787, 0.713, 0.603), 0.151, 0.392, 0, 0.126)
brocade = patina("Worn brocade", (0.444, 0.281, 0.156), 0.58, 0.166, 0.118)
body = group("Chest")
waist = group("Root")
mask = group("Head")


def arc(points, r, w, m, n=10, k=5):
    tube(lambda t: path(points, t), r, w, m, n, k)


def tuft(p, d, n, r, w, m, count=2, k=5):
    across = d.cross(n).normalized()
    mid = p + 0.481 * d + 0.67 * r * n
    points = [p - 0.39 * r * n, mid, p + d]

    def strand(t, v):
        a = tau * v
        b = r * h.smooth([0.419, 1, 0.681, 0.347, 0.004], 4 * t)
        return path(points, t) + b * (across * cos(a) + 0.511 * n * sin(a)), w, (v, t)

    grid(4, k, strand, m)
    for i in range(count):
        j = rf(-0.956, 0.956)
        q = mid + r * (across * j + n * 0.514)
        a = p + 0.511 * r * across * j
        b = p + d * rf(0.85, 1.26) + r * (j * across + 0.262 * n)
        arc(
            [a, q, b],
            lambda t: r * 0.144 * (1 - t) + 0.0003,
            w,
            rng.choice([m, m, coat, fawn]),
            4,
            3,
        )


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


def lock(p, d, n, r, w, m):
    right = d.cross(n).normalized()
    mid = p + 0.36 * d + 0.88 * r * n
    twist = rf(-0.93, 0.93)
    q = mid + 0.422 * d + twist * r * right - 0.216 * n * r
    pts = [p, mid, q, p + d + twist * right * 0.217 * r]

    def strand(t, u):
        a = tau * u + t * twist
        width = r * h.smooth([0.41, 0.84, 1, 0.701, 0.382, 0.014], t * 5)
        return path(pts, t) + width * (right * cos(a) + 0.62 * n * sin(a)), w, (t, u)

    grid(5, 5, strand, m)
    for j in [-1, 1]:
        filaments = [
            p + 0.27 * r * j * right,
            mid + 0.677 * r * j * right + 0.32 * r * n,
            q + 0.401 * r * j * right,
            pts[-1] + 0.022 * j * right + rf(0.03, 0.16) * d,
        ]
        arc(
            filaments,
            lambda u: r * (0.13 - 0.123 * u),
            w,
            rng.choice([wool, coat, coat, fawn]),
            5,
            3,
        )


def chime(p, r, w):
    def skirt(t, v):
        z, d = profile(
            [
                (0, 0.026),
                (-0.08, 0.411),
                (-0.241, 0.649),
                (-0.616, 0.75),
                (-1.161, 0.823),
                (-1.476, 1),
                (-1.58, 1),
                (-1.58, 0.91),
                (-1.199, 0.76),
                (-0.467, 0.492),
                (-0.227, 0.014),
            ],
            t,
        )
        return p + r * (d * cos(v * tau) * X + d * sin(v * tau) * Y + z * Z), w, (v, t)

    grid(14, 19, skirt, brass, True)
    for z, d in [(0.311, 0.706), (1.413, 0.962)]:
        ring(p - z * r * Z, d * r * X, d * r * Y, r * 0.043, w, gold, 19, 4)
    ring(p + 0.083 * r * Z, r * 0.176 * X, r * 0.217 * Z, r * 0.053, w, gold, 11, 4)


# A high wither, full breast and long, wool-framed ribcage.
curve = [
    (-1.056, 2.151, 0.079, 0.077),
    (-0.949, 2.009, 0.179, 0.18),
    (-0.832, 1.83, 0.244, 0.236),
    (-0.697, 1.604, 0.314, 0.377),
    (-0.515, 1.411, 0.369, 0.431),
    (-0.199, 1.349, 0.356, 0.421),
    (0.168, 1.322, 0.291, 0.344),
    (0.529, 1.296, 0.27, 0.318),
    (0.819, 1.288, 0.296, 0.372),
    (1.013, 1.312, 0.237, 0.297),
    (1.141, 1.312, 0.036, 0.038),
]


def barrel(t, a):
    y, z, r, d = profile(curve, t)
    n = X * cos(a) + Z * sin(a)
    normal = (
        X * cos(a) + (Z * 0.411 + F * 0.913 if t < 0.312 else Z) * sin(a)
    ).normalized()
    p = V((r * cos(a), y, z)) + d * sin(a) * (Z * 0.511 + Y * 0.742 if t < 0.231 else Z)
    w = (
        mix("Neck", "Chest", ease((t - 0.214) / 0.202))
        if t < 0.473
        else mix("Chest", "Root", ease((t - 0.473) / 0.177))
    )
    return p, normal, w


def barrel_skin(t, v):
    p, n, w = barrel(t, tau * v)
    return p, w, (t, v)


grid(49, 38, barrel_skin, coat)
for i in range(22):
    for j in range(22):
        t = 0.049 + 0.042 * i + rf(-0.016, 0.016)
        a = (j + rf(-0.41, 0.41)) * tau / 22
        if 0.531 < t < 0.778 and abs(sin(a)) < 0.477:
            continue
        p, n, w = barrel(t, a)
        if t < 0.327:
            p += 0.021 * n
        d = (
            Y * rf(0.044, 0.131)
            - Z * (0.22 - 0.112 * sin(a) + rf(-0.037, 0.069))
            + 0.053 * n
        )
        if t < 0.36:
            d += 0.067 * F - 0.047 * Z
        lock(p, d, n, rf(0.031, 0.057), w, rng.choice([fawn, coat, coat, wool]))
for s in sides:
    # Pearly gaps between exposed ribs, below the gold saddle.
    w = waist
    p = V((s * 0.301, 0.467, 1.339))
    oval(p, 0.067 * X, 0.374 * Y, 0.193 * Z, skin, w, 22, 13)
    for i in range(6):
        q = p + Y * (i - 2.5) * 0.104
        arc(
            [
                q + 0.212 * Z,
                q + 0.073 * s * X + 0.101 * Z,
                q + 0.083 * s * X - 0.079 * Z + 0.021 * Y,
                q - 0.183 * Z + 0.073 * Y,
            ],
            0.022,
            w,
            pearl,
            18,
            7,
        )
        arc(
            [
                q + 0.207 * Z,
                q + 0.093 * s * X + 0.093 * Z,
                q + 0.102 * s * X - 0.073 * Z + 0.021 * Y,
                q - 0.163 * Z + 0.073 * Y,
            ],
            0.004,
            w,
            gold,
            17,
            4,
        )
    for i in range(17):
        p = V((s * rf(0.163, 0.263), rf(-0.932, -0.833), rf(1.694, 1.993)))
        q = p + 0.019 * s * X + 0.046 * F
        lock(
            q,
            0.093 * Y - 0.243 * Z + 0.063 * s * X,
            s * X,
            0.027,
            group("Neck"),
            rng.choice([wool, coat, fawn]),
        )
for i in range(32):
    p = tail + V((rf(-0.111, 0.111), 0, rf(-0.034, 0.071)))
    q = p + V((rf(-0.127, 0.127), rf(0.227, 0.449), rf(-1.031, -0.687)))
    points = [
        p,
        p + 0.133 * Y - 0.129 * Z,
        p + 0.187 * Y - 0.46 * Z,
        q + 0.163 * Z - 0.039 * Y,
        q,
    ]
    arc(
        points,
        lambda t: 0.031 * (1 - t) + 0.001,
        group("Tail"),
        rng.choice([wool, coat, fawn]),
        19,
        5,
    )
for name, (a, k, b) in legs.items():
    upper = group(name)
    lower = group(name + ".Cannon")
    foot = group(name + ".Hoof")
    fore = name.startswith("Fore")
    s = 1 if a.x > 0 else -1
    for u, v, r, w in [
        (a, k, 0.135 if fore else 0.157, upper),
        (k, b, 0.063 if fore else 0.066, lower),
    ]:
        d = (v - u).normalized()
        x = Y.cross(d).normalized()
        y = d.cross(x)

        def muscle(t, angle):
            if w == upper:
                f, breadth = profile(
                    [
                        (-0.18, 0.056),
                        (-0.104, 0.811),
                        (0.106, 1.224),
                        (0.41, 1.042),
                        (0.68, 0.664),
                        (0.923, 0.47),
                        (0.972, 0.52),
                        (1.055, 0.133),
                    ],
                    t,
                )
            else:
                f, breadth = profile(
                    [
                        (-0.137, 0.067),
                        (-0.037, 1.314),
                        (0.083, 1.343),
                        (0.26, 0.872),
                        (0.466, 0.867),
                        (0.746, 0.784),
                        (0.963, 1.157),
                        (1.053, 0.733),
                    ],
                    t,
                )
            n = x * cos(angle) + y * sin(angle)
            return u.lerp(v, f) + r * breadth * n, n

        def leg(t, angle):
            return muscle(t, tau * angle)[0], w, (t, angle)

        grid(19, 17, leg, coat)
        for i in range(32 if w == upper else 11):
            t = rf(0.144, 0.638 if w == upper else 0.661)
            p, n = muscle(t, rf(0, tau))
            tuft(
                p,
                d * rf(0.137, 0.216 if w == upper else 0.114)
                + n * rf(0.007, 0.019)
                + 0.019 * Y,
                n,
                rf(0.017, 0.031 if w == upper else 0.018),
                w,
                rng.choice([wool, coat, coat, fawn]),
                1,
            )
    for i in range(13):
        angle = tau * i / 13
        n = X * cos(angle) + Y * sin(angle)
        p = b + 0.104 * Z + 0.057 * n
        lock(p, 0.037 * n - 0.144 * Z, n, 0.023, foot, rng.choice([coat, wool, fawn]))
    for toe in [-1, 1]:

        def keratin(t, v):
            z, r, f = profile(
                [
                    (0, 0.061, 0.051),
                    (0, 0.963, 0.047),
                    (0.024, 1, 0.046),
                    (0.078, 0.741, 0.009),
                    (0.149, 0.476, -0.003),
                    (0.151, 0.001, 0.008),
                ],
                t,
            )
            p = (
                b
                + Z * (max(0, z) - 0.148)
                + f * F
                + toe * (0.038 + 0.019 * r) * X
                + (0.052 * X * cos(tau * v) + 0.136 * Y * sin(tau * v)) * r
            )
            return p, foot, (t, v)

        grid(15, 17, keratin, hoof)
        p = b + 0.047 * toe * X + 0.044 * Y + 0.036 * Z
        arc(
            [p, p + 0.028 * Y, p + 0.033 * Y - 0.06 * Z],
            lambda t: 0.016 - 0.015 * t,
            foot,
            hoof,
            12,
            6,
        )
    p = b + 0.073 * Z
    ring(p, 0.079 * X, 0.084 * Y, 0.016, lower, brass)
    for j in range(8):
        bead(
            p + 0.077 * cos(j * pi / 4) * X + 0.081 * sin(j * pi / 4) * Y,
            0.012,
            lower,
            gold,
        )


# Raised chin and Roman nose. Bright outer rim, horizontal pupil and
# a distinct tear duct sit under the break of each brow.
def face(t, v):
    y, z, r, d = profile(
        [
            (0.154, -0.017, 0.038, 0.046),
            (0.076, 0.027, 0.178, 0.159),
            (-0.061, 0.03, 0.209, 0.194),
            (-0.189, 0.034, 0.17, 0.131),
            (-0.26, 0.031, 0.137, 0.093),
            (-0.327, 0.041, 0.107, 0.088),
            (-0.379, 0.046, 0.027, 0.039),
        ],
        t,
    )
    a = tau * v
    return head + V((r * cos(a), y, z + d * sin(a))), mask, (t, v)


grid(27, 31, face, coat, True)
nose = head + 0.339 * F + 0.058 * Z
oval(nose, 0.107 * X, 0.047 * Y, 0.058 * Z, skin, mask, 21, 14)
oval(nose - 0.074 * Z, 0.111 * X, 0.046 * Y, 0.044 * Z, coat, mask, 19, 11)
oval(
    head + 0.253 * F - 0.086 * Z,
    0.117 * X,
    0.123 * Y,
    0.059 * Z,
    coat,
    group("Muzzle"),
    19,
    11,
)
arc(
    [
        nose + v * 0.103 * X - 0.054 * F - (0.117 - 0.012 * v**2) * Z
        for v in [-1, -0.5, 0, 0.5, 1]
    ],
    0.007,
    mask,
    pitch,
    18,
)
for s in sides:
    p = nose + 0.048 * s * X + 0.041 * F
    arc(
        [
            p - 0.022 * s * X - 0.011 * Z,
            p + 0.006 * F + 0.016 * Z,
            p + 0.034 * s * X + 0.011 * Z,
        ],
        0.011,
        mask,
        pitch,
        11,
    )
    q = head + V((s * 0.155, -0.171, 0.057))
    outward = (s * 0.819 * X + 0.573 * F).normalized()
    right = Z.cross(outward)
    oval(q, 0.046 * right, 0.034 * outward, 0.039 * Z, fawn, mask, 20, 11)
    q += 0.03 * outward
    oval(q, 0.031 * right, 0.011 * outward, 0.027 * Z, iris, mask, 19, 11)
    oval(
        q + 0.011 * outward,
        0.025 * right,
        0.004 * outward,
        0.009 * Z,
        shadow,
        mask,
        17,
        10,
    )
    bead(q + 0.015 * outward + 0.006 * right + 0.009 * Z, 0.004, mask, white)
    for j in [-1, 1]:
        arc(
            [
                q - right * 0.049 - 0.019 * outward,
                q - right * 0.022 + 0.021 * j * Z,
                q + j * 0.027 * Z,
                q + right * 0.027 + j * 0.019 * Z - 0.004 * outward,
                q + right * 0.044 - 0.026 * outward,
            ],
            0.008,
            mask,
            fawn,
            17,
            5,
        )
    for i in range(14):
        p = q + rf(-0.032, 0.032) * right + rf(0.037, 0.047) * Z - 0.016 * outward
        tuft(
            p,
            0.081 * Y + 0.026 * Z + 0.017 * s * X,
            outward,
            0.012,
            mask,
            rng.choice([wool, coat, fawn]),
            1,
        )
    for i in range(28):
        p = head + V((s * rf(0.137, 0.181), rf(-0.144, 0.053), rf(-0.117, -0.029)))
        lock(
            p,
            0.034 * Y - 0.134 * Z + 0.013 * s * X,
            s * X,
            0.021,
            mask,
            rng.choice([wool, fawn, coat]),
        )
    w = group(f"Ear.{s}")
    base = head + 0.154 * s * X + 0.017 * Z

    def flap(t, v):
        u, k = profile(
            [(0, 0.076), (0.224, 0.892), (0.517, 0.941), (0.736, 0.631), (1, 0.001)], t
        )
        return (
            base
            + u * (0.284 * s * X + 0.139 * F + 0.041 * Z)
            + k * (Z * 0.057 * (v * 2 - 1) + 0.061 * F * sin(pi * v)),
            w,
            (v, t),
        )

    grid(15, 12, flap, skin, s > 0)
    for v in [0, 1]:
        tube(lambda t: flap(t, v)[0], lambda t: 0.021 - 0.018 * t, w, wool, 17, 5)
for i in range(39):
    p = head + V((rf(-0.113, 0.113), rf(-0.211, -0.114), rf(-0.135, -0.084)))
    lock(
        p,
        rf(0.01, 0.094) * F - rf(0.179, 0.337) * Z,
        F,
        0.017,
        group("Muzzle"),
        rng.choice([wool, coat, coat, fawn]),
    )
# Two spiral reliquaries. Their inner gates carry the hospice chime.
for s in sides:
    points = [
        head + V((s * x, y, z))
        for x, y, z in [
            (0.126, 0.004, 0.113),
            (0.293, 0.023, 0.229),
            (0.544, 0.031, 0.259),
            (0.759, 0.017, 0.104),
            (0.84, -0.012, -0.122),
            (0.763, -0.051, -0.338),
            (0.565, -0.081, -0.411),
            (0.378, -0.108, -0.364),
            (0.337, -0.141, -0.237),
            (0.415, -0.171, -0.163),
            (0.471, -0.194, -0.229),
        ]
    ]

    def shell(t, a, b=1):
        d = (
            path(points, min(1, t + 0.001)) - path(points, max(0, t - 0.001))
        ).normalized()
        x = d.cross(Y).normalized()
        y = d.cross(x)
        r = h.smooth(
            [
                0.093,
                0.107,
                0.124,
                0.113,
                0.101,
                0.081,
                0.067,
                0.054,
                0.033,
                0.018,
                0.002,
            ],
            t * 10,
        )
        return path(points, t) + b * r * (cos(a) * x + sin(a) * y)

    def horn(t, v):
        return shell(t, tau * v, 0.981 + 0.016 * cos(63 * pi * t)), mask, (t, v)

    grid(64, 19, horn, pearl)
    for i in range(13):
        t = 0.054 + 0.071 * i
        tube(lambda v: shell(t, v * tau, 1.007), 0.006, mask, gold, 18, 4)
        p = shell(t, pi * 0.5)
        bead(p, 0.014, mask, white)
    for d in [-1, 1]:
        tube(
            lambda t: shell(t, d * 5 * tau * t, 1.013),
            lambda t: 0.007 - 0.003 * t,
            mask,
            brass,
            97,
            5,
        )
    for j in range(8):
        p = head + V((s * (0.313 + 0.061 * j), 0.041, 0))
        z = 0.111 - 0.016 * abs(j - 3)
        post(p + 0.166 * Z, p - (0.151 + 0.061 * j * 0.45) * Z, 0.005, mask, brass, 7)
        bead(p - 0.019 * Z, 0.009, mask, gold)
    w = group(f"Chime.{s}")
    p = head + V((s * 0.619, -0.012, -0.428))
    for j in [-1, 1]:
        q = p + 0.069 * s * j * X
        r = q - Z * (0.084 + 0.033 * j)
        post(q + 0.074 * Z, r, 0.005, w, gold, 7)
        chime(r, 0.036, w)
        bead(r - 0.063 * Z, 0.011, w, brass)
# Scalloped cover and a pair of tattered stoles. Gold thread maps a
# leaf border over both faces of the hanging brocade.
for s in sides:
    w = group(f"Mantle.{s}")
    for col in range(3):

        def cloth(t, v):
            y = -0.367 + 0.189 * col + 0.181 * v + 0.019 * sin(t * 7 + v)
            z = (
                1.698
                - t * (1.071 - 0.17 * col)
                + t**5 * (0.087 * sin(19 * v + 3 * col) + 0.064 * sin(13 * v))
            )
            x = 0.329 + 0.08 * sin(pi * t) + 0.017 * sin(v * 9 + 1.739 * col + 3 * t)
            return V((s * x, y, z)), w, (t, v)

        grid(20, 17, cloth, brocade if col != 1 else coat, s < 0)
        for v in [0.05, 0.948]:
            tube(lambda t: cloth(t, v)[0] + s * X * 0.005, 0.008, w, gold, 23, 5)
        for i in range(8):
            t = 0.368 + 0.069 * i
            for v in [0.112, 0.844]:
                arc(
                    [
                        cloth(t - 0.035, 0.501)[0] + 0.009 * X * s,
                        cloth(t, v)[0] + 0.012 * s * X,
                        cloth(t + 0.034, 0.501)[0] + 0.009 * s * X,
                    ],
                    0.005,
                    w,
                    gold,
                    9,
                    4,
                )
        bead(cloth(0.98, 0.561)[0], 0.014, w, brass)
    for j in range(6):

        def cap(t, v):
            u = 0.384 + 0.094 * j + 0.121 * t
            a = (
                (0.233 + v * 1.373 + 0.071 * sin(v * 14))
                if s > 0
                else pi - (0.233 + v * 1.373 + 0.071 * sin(v * 14))
            )
            p, n, weight = barrel(u, a)
            return p + n * (0.061 + 0.031 * sin(t * pi)), weight, (t, v)

        grid(8, 13, cap, pearl, s > 0)
        tube(lambda v: cap(1, v)[0], 0.009, lambda v: cap(1, v)[1], brass, 26, 4)
        tube(lambda t: cap(t, 0)[0], 0.009, lambda t: cap(t, 0)[1], gold, 14, 4)
        bead(cap(1, 0.03)[0], 0.023, cap(1, 0.03)[1], white)
    for j in range(3):
        p = V((s * 0.439, -0.281 + 0.157 * j, 1.416))
        q = p - Z * (0.123 + 0.087 * j)
        post(p, q, 0.006, w, gold, 6)
        chime(q, 0.046, w)
        bead(q - 0.089 * Z, 0.013, w, gold)
    for j in range(3):
        p = V((s * (0.337 + 0.039 * j), -0.739 + 0.081 * j, 1.73 - 0.097 * j))
        arc(
            [p, p + 0.081 * s * X + 0.24 * Y - 0.13 * Z, p + 0.478 * Y - 0.07 * Z],
            0.009,
            body,
            brass,
            21,
            5,
        )
p = bell
arc(
    [p + 0.198 * Z - 0.199 * X + 0.21 * Y, p, p + 0.198 * Z + 0.199 * X + 0.21 * Y],
    0.038,
    group("Neck"),
    brass,
    27,
    7,
)
chime(p - 0.039 * Z, 0.129, group("Bell"))
post(p - 0.097 * Z, p - 0.313 * Z, 0.014, group("Clapper"), gold, 11)
bead(p - 0.308 * Z, 0.034, group("Clapper"), brass)
h.finish("Processional Ram • The Last Gate")
counts = dict(Idle=138, Move=44, Attack=102, Hit=34, Victory=123, Yield=96)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 102, b / 102, c / 102, d / 102)

    gait = float(name == "Move")
    listen = cue(0, 18, 22, 43)
    ring = cue(12, 25, 29, 41)
    kneel = cue(21, 39, 41, 56)
    ram = cue(38, 54, 56, 84)
    echo = cue(54, 68, 71, 92)
    retract = cue(68, 79, 81, 100)
    hit = beat("Hit", 0, 0.187, 0.216, 0.713)
    back = beat("Hit", 0.193, 0.534, 0.573, 0.977)
    salute = beat("Victory", 0.037, 0.342, 0.587, 0.933)
    answer = beat("Victory", 0.421, 0.619, 0.693, 0.891)
    fall = beat("Yield", 0.073, 0.763)
    hush = beat("Yield", 0.177, 0.926)
    pulse = sin(p)
    shift = V(
        (
            0.016 * pulse
            + 0.043 * gait * cos(p)
            - 0.054 * listen
            + 0.117 * kneel
            - 0.073 * ram
            + 0.077 * echo
            - 0.083 * hit
            - 0.074 * fall,
            -0.011 * pulse
            - 0.097 * gait
            + 0.047 * listen
            + 0.114 * kneel
            - 0.534 * ram
            - 0.229 * echo
            - 0.117 * retract
            + 0.187 * hit
            + 0.098 * fall,
            -0.029
            + 0.018 * pulse
            - 0.073 * gait
            + 0.042 * gait * cos(2 * p)
            - 0.059 * ring
            - 0.174 * kneel
            - 0.107 * ram
            - 0.073 * echo
            - 0.127 * hit
            - 0.223 * fall,
        )
    )
    key("Root", Q(), shift)
    for n, (a, k, b) in legs.items():
        s = 1 if a.x > 0 else -1
        fore = n.startswith("Fore")
        phase = p + pi * ((s < 0) == fore)
        lead = (s < 0) == fore
        stride = cue(32, 43, 67, 79) if lead else cue(43, 53, 79, 92)
        target = (
            b + (0.246 * cos(phase) * F + 0.159 * max(0, sin(phase)) ** 2 * Z) * gait
        )
        target += stride * (0.439 * F + 0.043 * s * X) + 0.194 * sin(pi * stride) * Z
        if n == "Fore.-1":
            target += (
                float(name == "Idle") * (0.5 - 0.5 * cos(p))
                + cue(12, 24, 26, 31)
                + salute
            ) * (0.239 * Z + 0.106 * Y)
        top, bottom, slide = solve(
            a, k, b, a + shift, target, (F if fore else Y) + 0.291 * s * X
        )
        key(n, top, slide)
        key(n + ".Cannon", top.inverted() @ bottom)
        key(n + ".Hoof", bottom.inverted())
    key(
        "Chest",
        Q(
            Z,
            0.042 * pulse
            + 0.076 * gait * cos(p)
            - 0.126 * listen
            + 0.106 * kneel
            - 0.087 * ram
            + 0.076 * echo
            + 0.181 * hit,
        )
        @ Q(
            X,
            0.036 * pulse
            - 0.033 * gait
            + 0.156 * kneel
            + 0.197 * ram
            - 0.119 * echo
            - 0.139 * hit
            - 0.136 * salute
            + 0.228 * fall,
        ),
    )
    key(
        "Neck",
        Q(
            Z,
            0.061 * pulse
            + 0.123 * listen
            - 0.138 * kneel
            + 0.189 * ram
            - 0.248 * echo
            + 0.261 * hit
            - 0.117 * salute,
        )
        @ Q(
            X,
            0.046 * pulse
            + 0.077 * gait
            - 0.181 * listen
            + 0.441 * kneel
            + 0.487 * ram
            - 0.276 * echo
            + 0.131 * retract
            - 0.161 * hit
            - 0.316 * salute
            + 0.341 * hush,
        ),
    )
    key(
        "Head",
        Q(
            Y,
            0.051 * sin(2 * p)
            + 0.22 * listen
            + 0.132 * kneel
            - 0.162 * ram
            + 0.211 * echo
            + 0.194 * hit
            - 0.24 * back
            + 0.149 * answer
            - 0.276 * hush,
        )
        @ Q(
            Z,
            0.064 * pulse
            - 0.314 * listen
            + 0.346 * kneel
            - 0.187 * ram
            + 0.224 * echo
            - 0.317 * hit
            + 0.159 * salute,
        )
        @ Q(
            X,
            0.029 * sin(2 * p)
            + 0.081 * gait
            - 0.063 * listen
            + 0.193 * kneel
            + 0.278 * ram
            - 0.146 * echo
            + 0.099 * retract
            - 0.176 * hit
            + 0.128 * back
            - 0.187 * salute
            + 0.312 * answer
            + 0.322 * hush,
        ),
    )
    key(
        "Muzzle",
        Q(
            X,
            0.041 * pulse
            + 0.136 * gait
            + 0.121 * listen
            + 0.163 * ram
            + 0.321 * echo
            + 0.241 * hit
            + 0.341 * answer
            + 0.134 * hush,
        ),
    )
    key(
        "Tail",
        Q(
            Z,
            0.171 * sin(2 * p)
            + 0.259 * gait * cos(p)
            + 0.317 * listen
            - 0.283 * ram
            - 0.425 * hit
            + 0.571 * salute
            - 0.281 * hush,
        )
        @ Q(
            X,
            0.082 * pulse
            + 0.297 * gait
            + 0.132 * kneel
            + 0.231 * ram
            - 0.113 * hit
            + 0.237 * answer
            + 0.18 * fall,
        ),
    )
    # A delayed chime follows the blow. The clapper crosses the waist
    # later than the cup, as if answering the sound of the old gate.
    swing = (
        0.134 * sin(2 * p)
        + 0.34 * gait * cos(p)
        + 0.611 * ring
        - 0.287 * kneel
        + 0.283 * ram
        - 0.743 * echo
        + 0.497 * retract
        - 0.691 * hit
        + 0.472 * back
        + 0.539 * salute
        - 0.635 * answer
        - 0.536 * hush
    )
    key(
        "Bell",
        Q(X, swing)
        @ Q(
            Y,
            0.084 * pulse
            - 0.227 * ring
            + 0.253 * ram
            + 0.361 * echo
            + 0.213 * hit
            - 0.317 * answer,
        ),
    )
    key(
        "Clapper",
        Q(X, -0.34 * swing + 0.171 * sin(3 * p) - 0.326 * retract + 0.287 * back),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                Y,
                s
                * (
                    0.093 * sin(3 * p + s)
                    + 0.189 * gait
                    - 0.237 * listen
                    + 0.18 * ram
                    + 0.224 * hit
                    - 0.174 * salute
                    + 0.276 * hush
                ),
            )
            @ Q(
                X,
                0.077 * sin(p + s)
                + 0.381 * gait
                + 0.224 * kneel
                + 0.262 * ram
                - 0.366 * hit
                + 0.178 * answer,
            ),
        )
        key(
            f"Chime.{s}",
            Q(
                X,
                0.792 * swing
                + 0.094 * sin(2 * p + s)
                + 0.163 * listen
                - 0.272 * ram
                + 0.154 * echo
                - 0.297 * hush,
            ),
        )
        key(
            f"Mantle.{s}",
            Q(
                Y,
                s
                * (
                    -0.087
                    + 0.046 * sin(p + s)
                    - 0.057 * gait
                    - 0.091 * kneel
                    - 0.152 * ram
                    - 0.107 * hit
                    - 0.128 * salute
                    - 0.229 * fall
                ),
            )
            @ Q(
                X,
                0.071 * pulse
                + 0.347 * gait
                + 0.084 * listen
                - 0.147 * kneel
                + 0.227 * ram
                - 0.178 * echo
                - 0.283 * hit
                + 0.137 * salute
                - 0.181 * fall,
            ),
        )


bake(rig, tuple(counts.values()), pose)
