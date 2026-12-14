"""Linen Moth • Veil of Mercy. Blender 4.3 -- linen_moth/model.glb."""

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
rng = random.Random(492233)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new("Linen Moth", bpy.data.armatures.new("Hollow Abbey"))
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = V((0, 0.089, 1.041))
chest = V((0, -0.119, 1.332))
head = V((0, -0.424, 1.753))
tail = V((0, 0.113, 1.089))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.151 * F, "Chest")
snout = head + 0.176 * F - 0.059 * Z
joint("Tongue", snout, snout + 0.114 * F - 0.374 * Z, "Head")
joint("Abdomen", tail, tail + 0.753 * Y - 0.467 * Z, "Root")
bell = V((0, -0.523, 1.118))
joint("Censer", bell, bell - 0.476 * Z, "Chest")
legs = {}
for s in sides:
    p = head + 0.087 * s * X + 0.086 * Z
    joint(f"Feeler.{s}", p, p + 0.462 * s * X + 0.292 * Z, "Head")
    p = V((s * 0.298, -0.486, 1.637))
    joint(f"Stole.{s}", p, p - 0.634 * Z, "Chest")
    p = V((s * 0.264, 0.009, 1.57))
    joint(f"Wing.{s}", p, p + 1.271 * s * X + 0.458 * Y + 0.229 * Z, "Chest")
    q = V((s * 1.374, 0.373, 1.703))
    joint(f"Silk.{s}", q, q + 0.541 * s * X + 0.232 * Y, f"Wing.{s}")
    p = V((s * 0.251, 0.157, 1.44))
    joint(f"Hindwing.{s}", p, p + 0.941 * s * X + 0.612 * Y - 0.342 * Z, "Chest")
    for j, n in enumerate(["Fore", "Middle", "Hind"]):
        n += f".{s}"
        a = V(
            (
                s * [0.154, 0.201, 0.191][j],
                [-0.319, -0.029, 0.273][j],
                [1.108, 0.973, 0.997][j],
            )
        )
        k = V(
            (
                s * [0.359, 0.679, 0.697][j],
                [-0.691, 0.006, 0.831][j],
                [0.766, 1.043, 0.708][j],
            )
        )
        b = V(
            (s * [0.549, 1.058, 1.249][j], [-0.832, 0.083, 1.093][j] + s * 0.052, 0.074)
        )
        legs[n] = (a, k, b, j)
        joint(n, a, k, "Root")
        joint(n + ".Tibia", k, b, n)
        joint(n + ".Foot", b, b + 0.121 * F - 0.063 * Z, n + ".Tibia")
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


h.front = coat = patina("Fringed chasuble", (0.32, 0.207, 0.129), 0.666, 0.036, 0.617)
fawn = patina("Wool tufts", (0.207, 0.123, 0.061), 0.786, 0.017, 0.427)
wool = patina("Flax", (0.731, 0.572, 0.361), 0.68, 0.041, 0.32)
pitch = patina("Tea shadow", (0.089, 0.036, 0.016), 0.651)
hoof = patina("Dark horn", (0.092, 0.046, 0.028), 0.351, 0.336, 0.074)
skin = patina("Rose leather", (0.382, 0.183, 0.121), 0.68, 0.049, 0.191)
shadow = patina("Pupil", (0.016, 0.007, 0.003), 0.155)
iris = patina("Lamp eyes", (0.568, 0.452, 0.296), 0.299, 0.058, 0, 0.59)
brass = patina("Ciborium", (0.467, 0.213, 0.061), 0.302, 0.663, 0.191)
gold = patina("Aureole", (0.759, 0.437, 0.152), 0.268, 0.572, 0.148)
pearl = patina("Tarnished wire", (0.593, 0.422, 0.384), 0.239, 0.419, 0.41)
white = patina("Glow", (0.787, 0.713, 0.603), 0.151, 0.392, 0, 1.19)
brocade = patina("Band of crosses", (0.444, 0.281, 0.156), 0.58, 0.166, 0.118)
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


from measured import paint

panel = paint(
    "Torn gauze",
    Path(__file__).resolve().parents[3] / "site/infirmary/procession/linen_moth.webp",
)


def uv(x, y):
    return x / 730, 1 - y / 486.5


# Radiating guard hairs break the outline of the thorax. The long
# ridged abdomen recedes from the breast, clear of the hind legs.
oval(chest, 0.409 * X, 0.428 * Y, 0.487 * Z, coat, body, 38, 27)
for i in range(16):
    for j in range(19):
        a = tau * (j + rf(-0.25, 0.25)) / 19
        t = pi * (i + 0.377 + rf(-0.221, 0.216)) / 16
        n = X * sin(t) * cos(a) + Y * sin(t) * sin(a) + Z * cos(t)
        p = chest + V((0.392 * n.x, 0.41 * n.y, 0.476 * n.z))
        d = n * rf(0.054, 0.129) + Y * rf(0.008, 0.107) - Z * rf(0.08, 0.174)
        lock(p, d, n, rf(0.036, 0.059), body, rng.choice([coat, coat, fawn, wool]))
w = group("Abdomen")
axis = (Y - 0.662 * Z).normalized()
up = X.cross(axis)
for i in range(8):
    p = tail + (0.141 * i) * axis
    r = 0.313 - 0.029 * i + 0.038 * sin(0.547 * i)
    oval(p, 0.944 * r * X, 0.168 * axis, r * up, fawn if i % 3 else coat, w, 26, 14)
    ring(p + 0.063 * axis, 0.91 * r * X, 0.964 * r * up, 0.013, w, pitch, 27, 6)
    for j in range(17):
        a = tau * j / 17 + 0.113 * i
        n = X * cos(a) + up * sin(a)
        tuft(
            p + 0.947 * r * n,
            0.171 * axis + 0.042 * n - 0.017 * Z,
            n,
            0.041,
            w,
            rng.choice([coat, fawn, fawn, wool]),
            1,
        )
for name, (a, k, b, j) in legs.items():
    upper = group(name)
    lower = group(name + ".Tibia")
    foot = group(name + ".Foot")
    s = 1 if a.x > 0 else -1
    for u, v, r, w in [(a, k, 0.064 if j == 0 else 0.076, upper), (k, b, 0.047, lower)]:
        d = (v - u).normalized()
        x = Y.cross(d).normalized()
        y = d.cross(x)

        def stalk(t, angle):
            length, width = profile(
                [
                    (-0.036, 0.31),
                    (0.021, 1.123),
                    (0.217, 0.842),
                    (0.467, 0.793),
                    (0.633, 0.508),
                    (0.741, 0.76),
                    (0.808, 0.561),
                    (0.969, 0.48),
                    (1.023, 0.222),
                ],
                t,
            )
            n = x * cos(angle) + y * sin(angle)
            return u.lerp(v, length) + r * width * n, n

        grid(
            17,
            13,
            lambda t, v: (stalk(t, tau * v)[0], w, (t, v)),
            coat if w == upper else skin,
        )
        oval(u, r * 0.916 * X, r * 0.916 * Y, r * 0.916 * Z, pitch, w, 12, 8)
        for i in range(8 if w == lower else 15):
            p, n = stalk(rf(0.091, 0.557), rf(0, tau))
            tuft(
                p,
                d * rf(0.053, 0.139) + n * rf(0.021, 0.036),
                n,
                0.018,
                w,
                rng.choice([coat, coat, fawn, wool]),
                0,
            )
        if w == lower:
            for i in [0.59, 0.672, 0.733]:
                p = u.lerp(v, i)
                ring(p, r * 0.765 * x, r * 0.765 * y, 0.009, w, brass, 13, 5)
                for z in [-1, 1]:
                    q = p + z * r * 0.754 * x
                    arc(
                        [q, q + 0.057 * d + 0.013 * z * x],
                        lambda t: 0.009 - 0.008 * t,
                        w,
                        gold,
                        3,
                        4,
                    )
    direction = (s * 0.759 * X + [0.853, 0.278, -0.548][j] * F).normalized()
    q = b + 0.124 * direction - 0.04 * Z
    arc([b + 0.034 * Z, b, q], lambda t: 0.026 - 0.013 * t, foot, pitch, 9, 7)
    for toe in [-1, 1]:
        pad = q + 0.064 * direction + 0.031 * toe * Z.cross(direction)
        post(q, pad, 0.016, foot, brass, 9, 0.011)
        arc(
            [pad, pad + 0.024 * direction, pad + 0.038 * direction - 0.034 * Z],
            lambda t: 0.012 - 0.011 * t,
            foot,
            hoof,
            9,
            5,
        )
# Sample the painted linen on a corrugated, swept surface. The
# rightmost remnant hangs off a torn selvedge and frays in flight.
for s in sides:
    for rear in (False, True):
        if rear:
            top = [(49, 187), (79, 192), (109, 219), (163, 236), (214, 251), (239, 263)]
            hem = [(44, 215), (93, 289), (142, 327), (171, 334), (214, 317), (244, 287)]
        elif s < 0:
            top = [
                (61, 183),
                (119, 167),
                (191, 141),
                (254, 119),
                (314, 116),
                (352, 133),
            ]
            hem = [(55, 222), (92, 232), (132, 246), (179, 259), (224, 267), (236, 269)]
        else:
            top = [
                (55, 187),
                (115, 177),
                (171, 159),
                (227, 143),
                (255, 144),
                (274, 154),
            ]
            hem = [
                (55, 217),
                (102, 232),
                (143, 244),
                (176, 263),
                (211, 268),
                (237, 274),
            ]

        def sail(t, v):
            x0, z0 = profile(top, t)
            x1, z1 = profile(hem, t)
            x = x0 * (1 - v) + x1 * v
            z = z0 * (1 - v) + z1 * v
            bend = sin(pi * t) * (0.16 + 0.109 * cos(5 * v)) + 0.047 * sin(
                17 * v + 0.811 * t
            ) * sin(pi * t)
            y = 0.073 + 0.45 * t + 0.127 * v + bend + (0.283 + 0.094 * t if rear else 0)
            jitter = 0.013 * cos(37 * v + 5 * t) + v**4 * (
                0.014 * sin(41 * t) + 0.008 * sin(131 * t)
            )
            if s > 0:
                jitter += v**5 * (0.051 * sin(37 * t) + 0.027 * cos(68 * t))
            p = V((s * x * 0.00626, y, (461 - z) * 0.00626 + jitter))
            w = (
                group(f"Hindwing.{s}")
                if rear
                else mix(f"Wing.{s}", f"Silk.{s}", ease((t - 0.453) * 2.673))
            )
            # Both hindwings use intact swatches to avoid borrowing leg shadows.
            return p, w, uv(365 + (-x if rear else s * x), z)

        grid(46, 27, sail, panel, s < 0)
        # The sockets overlap both thoracic down and the basal folds.
        # These short fibers wrap from the moving hinge into the wing,
        # filling the undercut visible at oblique angles.
        pivot = V((s * 0.251, 0.157, 1.44)) if rear else V((s * 0.264, 0.009, 1.57))
        w = group(f"Hindwing.{s}" if rear else f"Wing.{s}")
        q = sail(0.017, 0.52)[0]
        oval(pivot + 0.023 * X * s, 0.163 * X, 0.174 * Y, 0.164 * Z, coat, w, 17, 11)
        oval(pivot.lerp(q, 0.66), 0.126 * X, 0.177 * Y, 0.166 * Z, fawn, w, 16, 12)
        for i in range(13):
            u = 0.039 + i * 0.074
            p = pivot + 0.049 * F + (0.073 - 0.143 * u) * Z
            tip = sail(0.093 + 0.021 * sin(41 * u), u)[0] + 0.038 * F
            n = (F + 0.317 * Z + 0.641 * s * X).normalized()
            lock(p, tip - p, n, 0.046, w, rng.choice([coat, wool, fawn]))
        for i in [0, 0.193, 0.474, 0.781, 0.994]:
            tube(
                lambda t: sail(t, i)[0] + 0.006 * F,
                lambda t: 0.015 - 0.011 * t,
                lambda t: sail(t, i)[1],
                brocade,
                33,
                5,
            )
        for i in range(33):
            t = rf(0.313, 0.999)
            p, w, _ = sail(t, 1)
            arc(
                [
                    p,
                    p + V((s * 0.012, 0.007, -0.021)),
                    p
                    + V(
                        (
                            rf(-0.012, 0.027) * s,
                            0.019,
                            -rf(0.021, 0.103 if s > 0 else 0.039),
                        )
                    ),
                ],
                0.0016,
                w,
                coat,
                4,
                3,
            )
        for i in range(19):
            t = 0.118 + i * 0.044
            p, w, _ = sail(t, 0)
            tuft(p, 0.121 * s * X + 0.046 * Y + 0.014 * Z, F, 0.018, w, coat, 0)
        if rear:
            continue
        at = 0.719 if s < 0 else 0.80
        for edge in [-1, 1]:
            u = at + 0.041 * edge
            tube(
                lambda t: sail(u, t)[0] + 0.012 * F,
                0.004,
                lambda t: sail(u, t)[1],
                gold,
                27,
                4,
            )
        for i in range(5):
            u = 0.119 + i * 0.19
            p, w, _ = sail(at, u)
            x = (sail(at + 0.041, u)[0] - sail(at - 0.041, u)[0]).normalized()
            y = (sail(at, u + 0.059)[0] - sail(at, u - 0.059)[0]).normalized()
            p += 0.024 * F
            post(p - 0.046 * y, p + 0.063 * y, 0.008, w, brass, 6)
            post(p - 0.031 * x, p + 0.031 * x, 0.007, w, brass, 6)
            bead(p + 0.004 * F, 0.011, w, gold)
        if s < 0:
            tube(lambda t: sail(1, t)[0], 0.005, group("Silk.-1"), coat, 23, 5)
        else:
            w = group("Silk.1")

            def tear(t, v):
                a = sail(1, v)[0]
                b = V(
                    (
                        2.18 - 0.081 * v,
                        0.761 + 0.12 * v,
                        1.613 - 0.339 * v - 0.082 * sin(pi * v),
                    )
                )
                return (
                    a.lerp(b, t)
                    + 0.093 * sin(t * pi) * Z
                    - 0.136 * sin(v * 2 * pi) * sin(pi * t) ** 2 * v**3 * Z,
                    w,
                    uv(604 + 18 * t, 152 + 74 * v),
                )

            grid(21, 16, tear, panel)
            for i in range(39):
                p = tear(rf(0.37, 1), 1)[0]
                arc(
                    [
                        p,
                        p + 0.011 * X - 0.061 * Z,
                        p + 0.017 * X + rf(-0.029, 0.036) * Y - rf(0.091, 0.283) * Z,
                    ],
                    0.002,
                    w,
                    brocade,
                    5,
                    4,
                )
# Pearl eyes below the crown. Finer barbs growing in opposed
# directions turn each antenna into a bowed feather.
oval(head, 0.183 * X, 0.176 * Y, 0.187 * Z, coat, mask, 24, 17)
for i in range(78):
    a = tau * i / 78
    n = X * cos(a) + Z * sin(a)
    p = head + 0.169 * n + 0.032 * Y
    tuft(
        p,
        0.109 * n + 0.074 * Y - 0.047 * Z,
        n,
        0.029,
        mask,
        rng.choice([coat, fawn, wool]),
        1,
    )
for s in sides:
    q = head + 0.105 * s * X + 0.137 * F - 0.006 * Z
    oval(q, 0.084 * X, 0.059 * Y, 0.089 * Z, pitch, mask, 21, 14)
    oval(q + 0.022 * F, 0.057 * X, 0.053 * Y, 0.069 * Z, iris, mask, 21, 14)
    ring(q + 0.041 * F, 0.058 * X, 0.068 * Z, 0.005, mask, brass, 21)
    bead(q + 0.063 * F + 0.027 * Z - 0.013 * X, 0.012, mask, white)
    for j in range(11):
        p = head + V((s * rf(0.033, 0.127), -0.124, rf(0.061, 0.115)))
        tuft(p, 0.073 * s * X + 0.058 * Y + 0.051 * Z, Z, 0.021, mask, wool, 0)
    pts = [
        head + 0.097 * s * X + 0.142 * F + 0.087 * Z,
        head + 0.256 * s * X + 0.21 * F + 0.236 * Z,
        head + 0.522 * s * X + 0.155 * F + 0.388 * Z,
        head + 0.724 * s * X + 0.038 * F + 0.363 * Z,
        head + 0.906 * s * X - 0.071 * Y + 0.241 * Z,
        head + 0.991 * s * X + 0.036 * Y + 0.199 * Z,
    ]
    w = group(f"Feeler.{s}")
    arc(pts, lambda t: 0.014 - 0.011 * t, w, brass, 36, 7)
    for i in range(38):
        t = 0.091 + i * 0.022
        q = path(pts, t)
        r = 0.126 * sin(pi * (t - 0.081))
        for j in [-1, 1]:
            arc(
                [
                    q,
                    q + 0.047 * s * X + 0.053 * j * Z,
                    q + 0.104 * s * X + r * j * Z - 0.072 * Z,
                ],
                lambda t: 0.0048 - 0.004 * t,
                w,
                gold if i % 4 else pearl,
                7,
                4,
            )
    p = V((s * 0.263, -0.469, 1.697))
    w = group(f"Stole.{s}")

    def stole(t, v):
        return (
            p
            + V(
                (
                    s * (0.138 * (v - 0.5) + 0.025 * sin(4 * t)),
                    -0.117 * sin(t * pi) - 0.051 * t,
                    -0.748 * t + 0.027 * cos(v * 11) * t**4,
                )
            ),
            w,
            uv(313 + 21 * v, 213 + 68 * t),
        )

    grid(22, 11, stole, panel, s < 0)
    for v in [0.073, 0.931]:
        tube(lambda t: stole(t, v)[0], 0.005, w, brass, 17, 5)
    for t in [0.291, 0.531, 0.814]:
        q = stole(t, 0.5)[0] + 0.018 * F
        post(q - 0.062 * Z, q + 0.043 * Z, 0.007, w, gold, 6)
        post(q - 0.033 * X, q + 0.033 * X, 0.007, w, gold, 6)
    chime(stole(1, 0.877)[0], 0.028, w)
p = head + 0.139 * Y + 0.051 * Z
ring(p, 0.372 * X, 0.372 * Z, 0.012, mask, gold, 57)
for i in range(19):
    a = pi * i / 18
    d = cos(a) * X + sin(a) * Z
    post(p + 0.309 * d, p + (0.43 + 0.046 * (i % 2)) * d, 0.008, mask, brass, 8, 0.002)
    bead(p + 0.372 * d, 0.014, mask, gold)
post(p + 0.372 * Z, p + 0.583 * Z, 0.013, mask, gold, 9)
post(p + 0.506 * Z - 0.067 * X, p + 0.506 * Z + 0.067 * X, 0.015, mask, gold, 9)
for d in [X, -X, Z]:
    bead(p + 0.506 * Z + 0.068 * d, 0.019, mask, gold)
w = group("Tongue")
arc(
    [
        snout + 0.038 * Z,
        snout + 0.083 * F - 0.076 * Z,
        snout + 0.106 * F - 0.249 * Z,
        snout + 0.129 * F - 0.467 * Z,
    ],
    lambda t: 0.038 - 0.036 * t,
    w,
    brass,
    24,
    10,
)
ring(snout + 0.077 * F - 0.092 * Z, 0.034 * X, 0.032 * Y, 0.005, w, gold, 20)
for s in sides:
    arc(
        [
            head + 0.096 * s * X + 0.131 * F - 0.057 * Z,
            head + 0.068 * s * X + 0.163 * F - 0.128 * Z,
            snout + 0.063 * F - 0.069 * Z,
        ],
        0.009,
        mask,
        wool,
        9,
        4,
    )
for s in sides:
    arc(
        [
            bell,
            head + 0.194 * s * X + 0.057 * F - 0.429 * Z,
            head + 0.279 * s * X + 0.094 * Y - 0.159 * Z,
        ],
        0.012,
        body,
        gold,
        18,
    )
post(bell, bell + 0.056 * F, 0.053, body, brass, 21)
ring(bell + 0.056 * F, 0.053 * X, 0.053 * Z, 0.006, body, gold)
w = group("Censer")
p = bell
for i in range(14):
    q = p - 0.027 * i * Z
    ring(q, 0.012 * (Y if i % 2 else X), 0.021 * Z, 0.004, w, brass, 9, 4)
q = p - 0.487 * Z
oval(q, 0.101 * X, 0.101 * Y, 0.132 * Z, brass, w, 21, 12)
for i in range(3):
    ring(q + 0.039 * (i - 1) * Z, 0.107 * X, 0.107 * Y, 0.007, w, gold, 21, 5)
for i in range(12):
    d = X * cos(i * pi / 6) + Y * sin(i * pi / 6)
    bead(q + 0.101 * d + 0.019 * Z, 0.012, w, pitch)
    arc([q - 0.119 * Z, q + 0.101 * d, q + 0.12 * Z], 0.004, w, gold, 11, 4)
pendant = q - 0.136 * Z
bead(pendant, 0.021, w, white)
h.finish("Linen Moth • Veil of Mercy")
counts = dict(Idle=117, Move=38, Attack=88, Hit=29, Victory=131, Yield=86)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    gait = float(name == "Move")
    shiver = cue(0, 11, 16, 29)
    draw = cue(9, 29, 31, 48)
    drive = cue(32, 47, 49, 68)
    after = cue(51, 63, 67, 82)
    drop = cue(58, 72, 76, 86)
    hit = beat("Hit", 0, 0.194, 0.226, 0.784)
    back = beat("Hit", 0.223, 0.648, 0.711, 0.988)
    flare = beat("Victory", 0.035, 0.334, 0.691, 0.951)
    answer = beat("Victory", 0.346, 0.524, 0.694, 0.907)
    fall = beat("Yield", 0.058, 0.831)
    hush = beat("Yield", 0.428, 0.995)
    tremor = sin(3 * p)
    pulse = sin(p)
    shift = V(
        (
            0.029 * pulse
            + 0.061 * gait * cos(p)
            + 0.069 * draw
            - 0.071 * drive
            + 0.11 * hit,
            0.014 * pulse + 0.11 * draw - 0.541 * drive - 0.091 * after + 0.173 * hit,
            0.027 * pulse
            + 0.037 * gait * cos(2 * p)
            - 0.061 * draw
            - 0.052 * drive
            + 0.071 * after
            - 0.102 * hit
            + 0.079 * flare
            - 0.193 * fall,
        )
    )
    key("Root", Q(), shift)
    # Two interleaved tripods plant in turn. Both tripods brace during
    # the forward sling and unwind on separate beats after contact.
    for n, (a, k, b, j) in legs.items():
        s = 1 if a.x > 0 else -1
        lead = (s > 0) != (j == 1)
        phase = p + pi * lead
        stride = cue(24, 36, 56, 69) if lead else cue(36, 46, 69, 81)
        target = (
            b + (0.213 * cos(phase) * F + 0.148 * max(0, sin(phase)) ** 2 * Z) * gait
        )
        target += stride * (0.426 * F + 0.037 * s * X) + 0.154 * sin(pi * stride) * Z
        top, bottom, slide = solve(
            a,
            k,
            b,
            a + shift,
            target,
            (k - a).normalized() * 0.42 + 0.72 * Z + s * 0.29 * X + 0.16 * (j - 1) * Y,
        )
        key(n, top, slide)
        key(n + ".Tibia", top.inverted() @ bottom)
        key(n + ".Foot", bottom.inverted())
    key(
        "Chest",
        Q(
            Z,
            -0.064 * pulse
            + 0.082 * gait * cos(p)
            - 0.166 * draw
            + 0.161 * drive
            + 0.204 * after
            - 0.311 * hit
            - 0.168 * answer,
        )
        @ Q(
            X,
            0.031 * pulse
            + 0.042 * gait
            - 0.162 * draw
            + 0.241 * drive
            - 0.112 * after
            - 0.204 * hit
            - 0.236 * flare
            + 0.213 * fall,
        ),
    )
    key(
        "Abdomen",
        Q(
            Z,
            0.189 * pulse
            + 0.123 * gait * cos(p)
            + 0.18 * draw
            - 0.241 * drive
            + 0.153 * hit
            + 0.218 * flare,
        )
        @ Q(
            X,
            0.063 * tremor
            + 0.116 * gait
            - 0.097 * draw
            + 0.136 * drive
            - 0.123 * after
            + 0.193 * flare
            + 0.161 * fall,
        ),
    )
    key(
        "Head",
        Q(
            Y,
            0.083 * sin(2 * p)
            + 0.166 * shiver
            - 0.217 * draw
            + 0.177 * drive
            + 0.152 * after
            - 0.317 * hit
            + 0.388 * answer
            + 0.216 * hush,
        )
        @ Q(
            Z,
            -0.166 * pulse
            - 0.212 * draw
            + 0.199 * drive
            - 0.196 * after
            - 0.143 * back
            + 0.228 * flare,
        )
        @ Q(
            X,
            0.051 * sin(2 * p)
            + 0.171 * draw
            - 0.094 * drive
            + 0.117 * after
            - 0.173 * hit
            - 0.218 * flare
            + 0.347 * hush,
        ),
    )
    key(
        "Tongue",
        Q(
            X,
            0.139 * pulse
            + 0.291 * gait
            + 0.352 * shiver
            + 0.218 * draw
            - 1.324 * drive
            + 0.137 * after
            - 0.331 * hit
            - 0.542 * flare
            - 0.156 * fall,
        ),
    )
    key(
        "Censer",
        Q(
            Y,
            0.207 * sin(2 * p)
            - 0.456 * draw
            + 0.174 * drive
            + 0.481 * after
            - 0.333 * hit
            + 0.57 * flare
            - 0.209 * hush,
        )
        @ Q(
            X,
            0.186 * pulse
            + 0.417 * gait * cos(p)
            + 0.537 * draw
            - 1.926 * drive
            + 0.281 * after
            - 0.391 * drop
            - 0.518 * hit
            + 0.237 * back
            - 0.967 * flare
            + 0.418 * answer
            - 0.224 * fall,
        ),
    )
    for s in sides:
        flutter = sin(5 * p + 0.102 * s) * (gait + 0.631 * shiver + flare)
        key(
            f"Feeler.{s}",
            Q(
                Y,
                s
                * (
                    0.112 * sin(3 * p + s)
                    - 0.214 * gait
                    + 0.124 * draw
                    - 0.277 * drive
                    + 0.277 * hit
                    - 0.241 * flare
                    + 0.486 * hush
                ),
            )
            @ Q(
                Z,
                s
                * (
                    0.099 * pulse
                    - 0.301 * shiver
                    - 0.18 * drive
                    + 0.167 * after
                    + 0.174 * answer
                ),
            ),
        )
        key(
            f"Stole.{s}",
            Q(
                Y,
                s
                * (
                    -0.081
                    + 0.037 * sin(p + s)
                    - 0.074 * gait
                    - 0.121 * draw
                    - 0.147 * drive
                    - 0.219 * hit
                    - 0.101 * flare
                    - 0.129 * fall
                ),
            )
            @ Q(
                X,
                0.147 * pulse
                + 0.31 * gait
                + 0.617 * draw
                - 0.464 * drive
                + 0.337 * after
                - 0.317 * hit
                - 0.477 * flare
                + 0.239 * fall,
            ),
        )
        # The torn corners and hind pair reverse later than the shoulders.
        key(
            f"Wing.{s}",
            Q(
                Z,
                s
                * (
                    0.071 * pulse
                    + 0.362 * gait
                    + 0.641 * draw
                    - 0.943 * drive
                    + 0.467 * after
                    - 0.171 * drop
                    + 0.591 * hit
                    - 0.342 * flare
                    + 0.713 * fall
                ),
            )
            @ Q(
                Y,
                s
                * (
                    0.074 * tremor
                    + 0.173 * flutter
                    - 0.517 * draw
                    + 0.136 * drive
                    - 0.276 * after
                    + 0.109 * hit
                    - 0.583 * flare
                    + 0.225 * fall
                ),
            ),
        )
        key(
            f"Silk.{s}",
            Q(
                Z,
                s
                * (
                    0.117 * sin(2 * p + s)
                    + 0.273 * gait
                    - 0.26 * draw
                    + 0.472 * drive
                    - 0.21 * after
                    + 0.128 * hit
                    - 0.279 * flare
                    + 0.46 * hush
                ),
            )
            @ Q(
                Y,
                s
                * (
                    0.098 * pulse
                    + 0.238 * gait
                    - 0.14 * draw
                    + 0.112 * after
                    - 0.193 * hit
                    + 0.188 * answer
                ),
            ),
        )
        key(
            f"Hindwing.{s}",
            Q(
                Z,
                s
                * (
                    0.092 * sin(2 * p)
                    + 0.317 * gait
                    + 0.421 * draw
                    - 0.672 * drive
                    + 0.239 * drop
                    + 0.496 * hit
                    - 0.296 * flare
                    + 0.38 * fall
                ),
            )
            @ Q(
                Y,
                s
                * (
                    0.074 * pulse
                    + 0.171 * flutter
                    - 0.268 * draw
                    + 0.112 * drive
                    - 0.219 * after
                    - 0.327 * flare
                    + 0.113 * hush
                ),
            ),
        )


bake(rig, tuple(counts.values()), pose)
