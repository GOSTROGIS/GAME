"""Keeper Beneath the Grate • Distributed Key. Blender 4.3 -- keeper_beneath_grate/model.glb."""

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
rng = random.Random(65475)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Keeper Beneath the Grate", bpy.data.armatures.new("Dunmire")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = V((0, 0.051, 1.249))
chest = V((0, 0.044, 1.537))
head = V((0, -0.097, 2.416))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.293 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    a = V((s * 0.197, 0.071, 1.244))
    k = V((s * 0.265, -0.117 + 0.141 * s, 0.713))
    b = V((s * 0.355, 0.184 * s, 0.177))
    legs[s] = (a, k, b)
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b - 0.231 * Y, f"Shin.{s}")
    a = V((s * 0.431, 0.037, 2.176))
    k = V((s * 0.686, 0.031, 1.761))
    b = V((s * 0.741, -0.223, 1.261))
    arms[s] = (a, k, b)
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b - 0.138 * Z, f"Forearm.{s}")
    a = V((s * 0.314, 0.266, 1.783))
    joint(f"Tendril.{s}", a, a - 0.363 * Z, "Chest")
    joint(f"Spray.{s}", head + Z * 0.258, head + Z * 0.443, "Head")
joint("Gate", V((0, -0.45, 1.784)), V((0, -0.45, 2.147)), "Chest")
cells = {}
for i in range(4):
    for j in range(4):
        p = V(((i - 1.5) * 0.278, -0.314, 1.277 + j * 0.278))
        cells[(i, j)] = p
        joint(f"Cell.{i}.{j}", p, p + 0.086 * Z, "Gate")
keyorigin = cells[1, 2] + 0.171 * F
joint("Key", keyorigin, keyorigin + 0.097 * Z, "Gate")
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
            np.array([0.086, 0.128, 0.135])
            if metal
            else np.array([0.033, 0.116, 0.082])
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


h.front = water = patina("Black water", (0.017, 0.032, 0.044), 0.208, 0.458, 0.661)
gr = patina("Grate", (0.049, 0.039, 0.034), 0.374, 0.683, 0.459)
steel = patina("Sluice bolts", (0.117, 0.109, 0.094), 0.315, 0.786, 0.314)
brass = patina("Lost brass", (0.639, 0.343, 0.083), 0.226, 0.438, 0.0, 0.141)
glow = patina("Key glow", (0.923, 0.592, 0.178), 0.254, 0.377, 0.0, 0.734)
black = patina("Drain", (0.006, 0.009, 0.012), 0.322, 0.323)
reed = patina("Underflow", (0.037, 0.071, 0.061), 0.212, 0.457, 0.454)
ripple = patina("Crest", (0.156, 0.218, 0.227), 0.149, 0.621)
body = group("Chest")
waist = group("Root")
mask = group("Head")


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


gate = group("Gate")


def broken(p, q, r, w, m=water, k=21, n=14, flare=0):
    axis = (q - p).normalized()
    x = axis.orthogonal().normalized()
    y = axis.cross(x)

    def at(u, v):
        t, b = profile(
            [
                (0, 0.001),
                (0.03, 0.668),
                (0.117, 1),
                (0.291, 1.065),
                (0.602, 0.949),
                (0.891, 0.873 + flare),
                (1, 0.921 + flare),
                (1, 0.001),
            ],
            u,
        )
        a = tau * v + 0.25 * sin(t * 4)
        amp = (
            0.047 * sin(13 * a + 4 * t) + 0.029 * cos(7 * a - 9 * t) + rf(-0.076, 0.076)
        )
        return (
            p.lerp(q, t + 0.028 * sin(a * 6) * b)
            + r * b * (1 + amp) * (x * cos(a) + y * sin(a)),
            w,
            (u, v),
        )

    grid(n, k, at, m)


def rivulet(points, r, w, m=reed, n=28, pearls=True):
    def R(t):
        return (
            r * (1 - t) ** 0.57 * (1 + 0.223 * sin(26 * t) + 0.093 * cos(t * 48))
            + 0.0005
        )

    arc(points, R, w, m, n, 7)
    arc(
        [p + 0.63 * r * F * (1 - i / len(points)) for i, p in enumerate(points)],
        lambda t: 0.22 * R(t),
        w,
        ripple,
        n,
        4,
    )
    if pearls:
        for t in [0.221, 0.492, 0.847, 0.992]:
            p = path(points, t)
            drop = R(t) * 1.216 + 0.003
            oval(
                p,
                drop * X,
                drop * Y,
                drop * 1.43 * Z,
                m,
                w(t) if callable(w) else w,
                7,
                4,
            )


# A body assembled from standing water. The high shoulder caps and each
# separate shin cuff break away into ribbons before they reach the joints.
broken(root - 0.136 * Z, head - 0.047 * Z, 0.277, body, k=39, n=26, flare=0.214)
for s in sides:
    a, k, b = legs[s]
    upper = group(f"Thigh.{s}")
    lower = group(f"Shin.{s}")
    toe = group(f"Foot.{s}")
    broken(a + 0.066 * Z, k + 0.041 * Z, 0.148, upper)
    broken(k + 0.103 * Z, b - 0.048 * Z, 0.106, lower, flare=-0.369)
    broken(k + 0.018 * Z, k.lerp(b, 0.431), 0.117, lower, flare=0.225)
    broken(b + 0.036 * Z, b + 0.154 * F - 0.104 * Z, 0.069, toe)
    for i in range(4):
        p = b + 0.096 * F - 0.071 * Z + (i - 1.5) * 0.036 * X
        q = V((p.x + (i - 1.5) * 0.023, p.y - 0.169 + 0.029 * abs(i - 1.5), 0.019))
        arc(
            [p, p + 0.084 * F - 0.028 * Z, q],
            lambda t: 0.028 - 0.013 * t,
            toe,
            water,
            10,
            8,
        )
        post(q + 0.016 * Z, q - 0.019 * Z, 0.012, toe, black, 7, 0.007)
    for i in range(6):
        p = b + 0.049 * Y + 0.019 * Z
        arc(
            [
                p,
                p + 0.047 * Y - 0.058 * Z,
                p + 0.114 * Y - 0.126 * Z + 0.023 * (i - 2) * X,
            ],
            lambda t: 0.028 - 0.015 * t,
            toe,
            water,
            9,
            6,
        )
    a, k, b = arms[s]
    upper = group(f"Arm.{s}")
    lower = group(f"Forearm.{s}")
    hand = group(f"Hand.{s}")
    broken(a - 0.213 * s * X, a + 0.087 * s * X, 0.187, upper, k=28, n=18)
    broken(a + 0.109 * Z, k - 0.039 * Z, 0.129, upper)
    broken(a + 0.171 * Z, a.lerp(k, 0.537), 0.185, upper, k=22, n=15, flare=0.197)
    broken(k + 0.102 * Z, b - 0.054 * Z, 0.112, lower, flare=-0.315)
    broken(k + 0.021 * Z, k.lerp(b, 0.55), 0.126, lower)
    broken(b + 0.026 * Z, b - 0.167 * Z, 0.067, hand, flare=0.046)
    for i in range(5):
        p = b - 0.125 * Z + (i - 2) * 0.029 * s * X
        q = p - 0.177 * Z + 0.074 * F + 0.011 * (i - 2) * s * X
        arc(
            [p, p - 0.063 * Z + 0.058 * F, q, q + 0.026 * Z - 0.062 * s * X],
            lambda t: 0.023 - 0.019 * t,
            hand,
            water,
            17,
            8,
        )
        bead(q, 0.016, hand, ripple)
    if s < 0:
        # A long frozen runnel hanging straight from the fist.
        source = b + 0.044 * F - 0.146 * Z
        broken(
            source,
            source + 0.276 * F - 0.961 * Z - 0.129 * X,
            0.061,
            hand,
            k=17,
            n=20,
            flare=-0.855,
        )
        for i in range(5):
            r = 0.042 * (X * cos(i * tau / 5) + F * sin(i * tau / 5))
            arc(
                [
                    source + r,
                    source + r * 0.77 + 0.119 * F - 0.422 * Z - 0.054 * X,
                    source + 0.276 * F - 0.961 * Z - 0.129 * X,
                ],
                lambda t: 0.008 * (1 - t) + 0.001,
                hand,
                reed,
                16,
                5,
            )
    # Swirls of runoff in the wake of each arm.
    for i in range(4):
        a = V((s * rf(0.26, 0.409), rf(0.068, 0.272), rf(1.803, 2.232)))
        points = [a]
        for j in range(1, 11):
            points.append(
                V(
                    (
                        s
                        * (
                            0.448
                            + 0.225 * sin(j * 0.971 + 0.57 * i + 0.311 * s)
                            + 0.191 * sin(0.31 * j + 0.214 * i)
                            + 0.053 * i
                        ),
                        a.y + 0.176 * sin(0.763 * j + 0.433 * i),
                        a.z - (a.z - 0.167 - 0.046 * i) * j / 10,
                    )
                )
            )
        rivulet(
            points,
            0.035 if i < 2 else 0.019,
            lambda t: mix("Chest", f"Tendril.{s}", ease(t * 1.84)),
            reed,
            47,
        )
    for a, k, b, label, r in [(*legs[s], "Thigh", 0.135), (*arms[s], "Arm", 0.153)]:
        for i in range(8):
            angle = tau * (i + 0.21) / 8
            points = []
            for j in range(9):
                p = a.lerp(k, j / 4) if j < 4 else k.lerp(b, (j - 4) / 4)
                u = angle + 0.27 * sin(j * 0.921 + i)
                points.append(
                    p
                    + (X * cos(u) + Y * sin(u))
                    * r
                    * (1.151 - 0.068 * j + 0.213 * cos(j * 1.311))
                )
            rivulet(
                points,
                0.017,
                lambda t: mix(
                    f"{label}.{s}",
                    ("Shin" if label == "Thigh" else "Forearm") + f".{s}",
                    ease(5 * t - 2),
                ),
                water,
                21,
                False,
            )
# Face interrupted by silver ripples, with two crests of spray above it.
oval(head + 0.153 * Z, 0.141 * X, 0.143 * Y, 0.196 * Z, water, mask, 27, 20)


# Convex, almost featureless face as if hammered from a single reflection.
def mirror(t, v):
    a = tau * v
    z, b = profile(
        [
            (-0.081, 0.016),
            (-0.046, 0.328),
            (0.038, 0.59),
            (0.151, 0.861),
            (0.249, 1),
            (0.306, 0.889),
            (0.35, 0.622),
            (0.371, 0.005),
        ],
        t,
    )
    r = b * (0.138 + 0.007 * sin(4 * a + 11 * t) + 0.002 * sin(23 * a + 33 * t))
    return (
        head
        + F * (0.097 + 0.038 * (1 - t))
        + z * Z
        + r * (0.873 * X * cos(a) + Y * sin(a)),
        mask,
        (t, v),
    )


grid(35, 45, mirror, water)
for s in sides:
    for i in range(4):
        p = head + 0.26 * Z + 0.073 * s * X + 0.202 * F
        rivulet(
            [
                p + 0.014 * i * Y,
                p - 0.081 * Z - 0.016 * i * s * X + 0.032 * F,
                p - 0.165 * Z - 0.032 * i * s * X + 0.011 * F,
                p - 0.287 * Z - 0.081 * s * X,
            ],
            0.007,
            mask,
            black,
            24,
        )

for s in sides:
    for i in range(9):
        u = i * 0.281
        p = head + 0.125 * Z + 0.13 * (s * X * sin(u) + F * cos(u))
        q = p + 0.148 * Z + 0.017 * s * X
        points = [
            q,
            p + 0.056 * Z + 0.024 * F,
            p - 0.037 * Z - 0.016 * s * X,
            p - 0.166 * Z - 0.093 * s * X,
        ]
        rivulet(points, 0.012, mask, reed if i % 3 else water, 19)
    for i in range(3):
        p = head + 0.292 * Z + 0.042 * s * X + 0.053 * i * Y
        d = 0.328 if s > 0 else 0.184
        points = [
            p,
            p + Z * d * 0.264 + s * X * 0.029,
            p + Z * d * 0.375 + s * X * (0.142 + 0.034 * i),
            p + Z * d * 0.719 + s * X * (0.163 + 0.054 * i),
            p + Z * d * 0.772 + s * X * (0.268 + 0.038 * i),
            p + Z * d * (1.117 - i * 0.105) + s * X * (0.316 + 0.049 * i) + Y * 0.098,
        ]
        rivulet(
            points,
            0.025 / (1 + i * 0.511),
            lambda t: mix("Head", f"Spray.{s}", ease(t * 2)),
            reed,
            38,
        )
        for j in range(3):
            bead(
                points[-1] + Z * 0.019 * j + X * (0.019 + 0.016 * j) * s,
                0.006 - 0.001 * j,
                group(f"Spray.{s}"),
                ripple,
            )
    for i in range(5):
        p = V((s * rf(0.272, 0.416), rf(0.039, 0.197), 2.216))
        points = [
            p,
            p + 0.11 * s * X + 0.113 * Z,
            p + 0.21 * s * X + 0.027 * Y + 0.188 * Z,
            p + (0.132 + 0.026 * i) * s * X + 0.273 * Z,
            p + 0.243 * s * X + (0.508 - 0.041 * i) * Z,
        ]
        rivulet(points, 0.024, body, water, 34)
# Sixteen separate mirrored cells recede behind a freestanding grate.
for (i, j), p in cells.items():
    w = group(f"Cell.{i}.{j}")

    def tile(u, v):
        t, b = profile(
            [
                (-0.35, 0.016),
                (-0.315, 0.893),
                (-0.25, 1),
                (-0.092, 0.964),
                (0.051, 0.922),
                (0.089, 0.833),
                (0.104, 0.497),
                (0.122, 0.001),
            ],
            u,
        )
        a = tau * v

        def square(x):
            return (1 if x > 0 else -1) * abs(x) ** 0.364

        return (
            p
            + (t + rf(-0.009, 0.009)) * F
            + (0.13 + rf(-0.006, 0.006))
            * b
            * (square(cos(a)) * X + square(sin(a)) * Z),
            w,
            (u, v),
        )

    grid(15, 24, tile, water)
    for k in range(3):
        x = -0.088 + k * 0.074
        points = [
            p + 0.096 * F + x * X + 0.112 * Z,
            p + 0.118 * F + (x + 0.025) * X + 0.044 * Z,
            p + 0.12 * F + (x - 0.015) * X - 0.082 * Z,
            p + 0.114 * F + x * X - 0.16 * Z,
        ]
        rivulet(points, 0.009, w, water, 11, False)
for i in range(5):
    for j in range(5):
        p = V(((i - 2) * 0.278, -0.552, (j - 2) * 0.278 + 1.694))
        post(p - 0.042 * F, p + 0.048 * F, 0.056, gate, gr, 8, 0.033)
        post(p + 0.048 * F, p + 0.063 * F, 0.023, gate, steel, 6, 0.018)
        if j == 0:
            post(
                p - Z * (0.112 if i % 2 else 0.151),
                p + Z * (1.26 - 0.049 * (i % 2) - 0.063 * (i == 2)),
                0.028,
                gate,
                gr,
                10,
                0.024,
            )
        if i == 0:
            post(p - 0.136 * X, p + 1.248 * X, 0.027, gate, gr, 10)
        if i in [0, 4] and j in [1, 3]:
            arc(
                [p, p + 0.224 * Y, p + 0.218 * Y - 0.117 * (i - 2) * X], 0.022, gate, gr
            )
# Fingers from the other side of the grate hook each rail at a
# different depth. Their roots twist back between the lower bars.
for s in sides:
    for i in range(4):
        p = V((s * (0.347 + 0.045 * i), -0.437, 2.059 if s < 0 else 1.778))
        q = p + 0.143 * F
        arc(
            [p, q, q + 0.058 * F - 0.057 * Z, q + 0.051 * F - 0.129 * Z, q - 0.143 * Z],
            lambda t: 0.024 * (1 - t**3),
            gate,
            reed,
            16,
            8,
        )
        for a in [q, q + 0.058 * F - 0.057 * Z]:
            oval(a, 0.023 * X, 0.023 * Y, 0.024 * Z, water, gate, 9, 6)
    for i in range(3):
        p = V((s * (0.097 + 0.024 * i), -0.394, 1.589))
        rivulet(
            [
                p,
                p + 0.22 * F,
                p + 0.27 * F - 0.111 * Z + 0.124 * s * X,
                p + 0.147 * F - 0.276 * Z + 0.209 * s * X,
                p + 0.113 * F - 0.341 * Z + 0.289 * s * X,
                p + 0.219 * F - 0.55 * Z + 0.191 * s * X,
            ],
            0.019,
            gate,
            reed,
            32,
        )
w = group("Key")
p = keyorigin + 0.056 * Z
ring(p, X * 0.033, Z * 0.033, 0.009, w, brass, 22, 8)
ring(p, X * 0.038, Z * 0.038, 0.003, w, glow, 23, 6)
post(p - 0.029 * Z, p - 0.167 * Z, 0.009, w, brass, 14)
for i in range(3):
    a = p - Z * (0.108 + 0.021 * i)
    post(a, a - X * (0.022 + 0.018 * (i % 2 == 0)), 0.008, w, glow, 8)
for z in [0.036, 0.044, 0.158]:
    post(p - z * Z, p - (z + 0.007) * Z, 0.016, w, glow, 11)
for s in sides:
    for i in range(9):
        p = V((s * rf(0.112, 0.412), rf(0.137, 0.302), rf(1.983, 2.214)))
        points = [p]
        for j in range(8):
            points.append(
                V(
                    (
                        p.x + 0.123 * s * sin(j * 0.875 + i * 0.456),
                        p.y + 0.101 * cos(0.998 * j + i),
                        p.z - 0.253 * j,
                    )
                )
            )
        rivulet(
            points,
            rf(0.015, 0.044),
            lambda t: mix("Chest", f"Tendril.{s}", ease(t * 1.34)),
            water,
            32,
        )
h.finish("Keeper Beneath the Grate • Distributed Key")
counts = dict(Idle=124, Move=52, Attack=98, Hit=33, Victory=108, Yield=92)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 98, b / 98, c / 98, d / 98)

    gait = float(name == "Move")
    swell = cue(0, 21, 31, 49)
    trade = cue(30, 46, 73, 95)
    wind = cue(28, 45, 46, 62)
    pour = cue(44, 60, 62, 86)
    drip = cue(61, 76, 79, 97)
    snap = beat("Hit", 0, 0.179, 0.211, 0.753)
    shake = beat("Hit", 0.207, 0.497, 0.51, 0.949)
    rise = beat("Victory", 0.049, 0.334, 0.643, 0.927)
    crown = beat("Victory", 0.159, 0.412, 0.517, 0.765)
    melt = beat("Yield", 0.067, 0.783)
    drain = beat("Yield", 0.251, 0.976)
    pulse = sin(p)
    shift = V(
        (
            0.026 * pulse
            - 0.081 * gait * sin(p)
            + 0.051 * wind
            + 0.071 * pour
            - 0.062 * snap,
            -0.031 * pulse
            - 0.081 * gait
            + 0.061 * swell
            + 0.059 * wind
            - 0.365 * pour
            - 0.091 * drip
            + 0.167 * snap
            - 0.094 * rise
            + 0.104 * melt,
            -0.046
            + 0.026 * pulse
            - 0.076 * gait
            - 0.047 * gait * cos(2 * p)
            - 0.045 * swell
            - 0.09 * wind
            - 0.151 * pour
            - 0.105 * drip
            - 0.081 * snap
            - 0.206 * melt,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, b) in legs.items():
        u = p + pi * (s < 0)
        target = b + (0.276 * cos(u) * F + 0.125 * max(0, sin(u)) ** 2 * Z) * gait
        top, bottom, delta = solve(a, k, b, a + shift, target, F + 0.49 * s * X)
        key(f"Thigh.{s}", top, delta)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    rot = Q(
        Z,
        0.054 * pulse
        + 0.107 * gait * cos(p)
        - 0.151 * swell
        - 0.451 * wind
        + 0.542 * pour
        + 0.217 * snap
        - 0.261 * rise
        + 0.119 * melt,
    ) @ Q(
        X,
        0.038 * pulse
        + 0.142 * gait
        - 0.077 * swell
        - 0.098 * wind
        + 0.261 * pour
        + 0.146 * drip
        - 0.212 * snap
        + 0.078 * shake
        - 0.081 * rise
        + 0.328 * drain,
    )
    key("Chest", rot)
    key(
        "Head",
        Q(
            Z,
            -0.107 * pulse
            + 0.114 * swell
            + 0.331 * wind
            - 0.481 * pour
            - 0.235 * snap
            + 0.336 * rise,
        )
        @ Q(
            X,
            0.052 * sin(2 * p)
            + 0.339 * swell
            - 0.146 * wind
            - 0.182 * pour
            - 0.351 * snap
            + 0.134 * shake
            - 0.421 * crown
            + 0.416 * drain,
        ),
    )
    key(
        "Gate",
        Q(
            Y,
            0.021 * pulse
            + 0.105 * gait * cos(p)
            + 0.152 * swell
            - 0.123 * wind
            + 0.049 * pour
            - 0.213 * snap
            + 0.213 * rise
            - 0.216 * melt,
        ),
        F
        * (
            0.018 * pulse
            + 0.079 * swell
            - 0.066 * wind
            + 0.106 * pour
            - 0.076 * snap
            + 0.129 * rise
            - 0.111 * melt
        ),
    )
    for (i, j), pt in cells.items():
        phase = p * 2 - 0.827 * i + 0.913 * j
        weight = float((i, j) == (1, 2))
        move = (
            0.029 * sin(phase)
            + 0.047 * gait * sin(phase + p)
            + (0.125 * weight - 0.076) * swell
            + 0.092 * sin(phase + 0.748) * wind
            + 0.095 * pour
            - 0.079 * snap
            + 0.069 * sin(phase - p) * rise
            - 0.166 * drain
        )
        key(
            f"Cell.{i}.{j}",
            Q(Y, 0.046 * sin(phase) + 0.086 * wind + 0.077 * rise + 0.165 * drain),
            move * F,
        )
    key(
        "Key",
        Q(
            Y,
            0.146 * sin(2 * p)
            - 0.329 * swell
            + 0.029 * trade
            - 1.511 * wind
            + 0.371 * pour
            - 0.561 * snap
            + 2.431 * crown
            - 1.436 * drain,
        ),
        (0.278 * X - 0.278 * Z) * trade
        + F
        * (
            0.019 * pulse
            + 0.042 * swell
            + 0.165 * wind
            + 0.151 * pour
            + 0.257 * crown
            - 0.229 * drain
        )
        - 0.27 * Z * drain,
    )
    for s in sides:
        key(
            f"Spray.{s}",
            Q(
                Y,
                0.124 * sin(p * 2 + s)
                + s
                * (
                    0.216 * swell
                    - 0.19 * wind
                    + 0.277 * pour
                    - 0.195 * snap
                    + 0.323 * crown
                    + 0.936 * melt
                ),
            )
            @ Q(X, -0.241 * pulse - 0.482 * gait - 0.334 * pour + 0.523 * snap),
        )
        key(
            f"Tendril.{s}",
            Q(
                X,
                0.093 * sin(p * 2 + s)
                + 0.424 * gait
                + 0.123 * swell
                - 0.224 * wind
                + 0.34 * pour
                - 0.256 * snap
                + 0.35 * rise
                + 0.736 * melt,
            )
            @ Q(
                Y,
                0.117 * sin(p + s)
                - s
                * (
                    0.143 * swell
                    + 0.228 * wind
                    + 0.177 * pour
                    + 0.231 * snap
                    + 0.381 * rise
                    + 0.117 * drain
                ),
            ),
        )
        if s < 0:
            a = (
                -0.143
                + 0.079 * pulse
                - 0.241 * gait * cos(p)
                - 0.422 * swell
                - 0.719 * wind
                - 0.714 * pour
                - 0.311 * drip
                - 0.276 * rise
                - 0.144 * melt
            )
            b = (
                0.083
                - 0.117 * wind
                - 0.176 * pour
                + 0.051 * snap
                + 0.252 * rise
                + 0.149 * melt
            )
            bend = (
                -0.132
                - 0.383 * swell
                - 0.729 * wind
                - 0.161 * pour
                - 0.587 * rise
                - 0.321 * drain
            )
        else:
            a = (
                0.092 * pulse
                + 0.258 * gait * cos(p)
                - 0.263 * swell
                - 0.381 * wind
                + 0.436 * pour
                + 0.258 * snap
                - 1.141 * rise
                - 0.314 * melt
            )
            b = (
                -0.084
                - 0.276 * swell
                - 0.271 * wind
                - 0.1 * pour
                - 0.413 * snap
                - 0.752 * rise
                - 0.117 * melt
            )
            bend = (
                -0.063
                - 0.711 * swell
                - 0.472 * wind
                - 0.327 * pour
                - 0.743 * rise
                - 0.276 * drain
            )
        key(f"Arm.{s}", Q(Y, b) @ Q(X, a))
        key(
            f"Forearm.{s}",
            Q(X, bend + 0.046 * sin(p * 2 + s) - 0.167 * gait - 0.371 * snap),
        )
        key(
            f"Hand.{s}",
            Q(
                X,
                0.062 * pulse
                + 0.13 * wind
                - 0.244 * pour
                + 0.274 * drip
                + 0.273 * snap
                - 0.297 * rise
                + 0.231 * melt,
            )
            @ Q(
                Z,
                0.144 * sin(p - s)
                + 0.301 * swell
                - 0.432 * wind
                + 0.297 * pour
                + 0.471 * rise,
            ),
        )


bake(rig, tuple(counts.values()), pose)
