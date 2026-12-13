"""Drowned Parish • Hymn Eel. Blender 4.3
blender -b -t 1 --python-exit-code 1 -P hymn.py -- assets/bestiary/forms/drowned-parish/hymn-eel-v1.png hymn_eel/model.glb
The source painting is sampled in a 710 x 473 reference space.
"""

import bpy, sys, random
from pathlib import Path
from math import pi, tau, sin, cos

sys.path.insert(0, str(Path(__file__).parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
from performance import X, Y, Z, V, Q, bake
import harbor_mesh as h
from harbor_mesh import (
    oval,
    tube,
    grid,
    path,
    smooth,
    group,
    mix,
    joint,
    material,
    paint,
)

rng = random.Random(1721)
h.front = paint("Parish • drowned silk", Path(sys.argv[-2]).resolve())
h.front.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.361


def finish(n, c, r, m=0):
    mat = material(n, c)
    mat.roughness = r
    mat.metallic = m
    return mat


salt = finish("Tarnished aureole", (0.345, 0.204, 0.073), 0.39, 0.69)
ivory = finish("Mother of pearl", (0.484, 0.407, 0.28), 0.28, 0.45)
ink = finish("Gullet", (0.009, 0.013, 0.016), 0.34)
slate = finish("Blackwater", (0.033, 0.049, 0.052), 0.37, 0.21)
brass = finish("Old bronze", (0.131, 0.085, 0.043), 0.44, 0.47)
voice = finish("Psallite", (0.185, 0.34, 0.43), 0.23, 0.37)
mist = finish("Plainsong", (0.434, 0.696, 0.805), 0.22, 0.29)


def uv(x, y):
    return (x / 710, 1 - y / 473)


def pearl(c, r, w, m):
    oval(c, X * r, Y * r, Z * r, m, w, 7, 4)


def curve(pts, r, w, m, k=7, n=14):
    tube(lambda u: path(pts, u), r, w, m, n, k)


# Dorsal ridge turns away at the waist. The backflow crosses under the throat
# almost a metre behind the arms, then doubles back beneath the left hand.
spine = list(
    map(
        V,
        [
            (0, -0.025, 1.81),
            (-0.034, 0, 1.63),
            (-0.048, 0.025, 1.39),
            (0.006, 0.008, 1.12),
            (0.113, 0.049, 0.913),
            (0.36, 0.135, 0.725),
            (0.651, 0.277, 0.633),
            (0.826, 0.59, 0.603),
            (0.662, 0.889, 0.53),
            (0.252, 0.95, 0.494),
            (-0.216, 0.813, 0.455),
            (-0.555, 0.567, 0.408),
            (-0.731, 0.217, 0.421),
            (-0.744, -0.162, 0.443),
            (-0.63, -0.439, 0.391),
            (-0.378, -0.627, 0.358),
            (-0.103, -0.66, 0.418),
            (0.197, -0.553, 0.549),
        ],
    )
)
radii = [
    0.064,
    0.179,
    0.223,
    0.207,
    0.201,
    0.193,
    0.179,
    0.151,
    0.132,
    0.111,
    0.099,
    0.091,
    0.084,
    0.072,
    0.063,
    0.049,
    0.025,
    0.002,
]
skull = V((0, -0.106, 1.959))
mouth = skull - Y * 0.092 - Z * 0.097
bpy.ops.object.armature_add()
rig = h.rig = bpy.context.object
rig.name = "Drowned cantor"
bpy.ops.object.mode_set(mode="EDIT")
h.bones = rig.data.edit_bones
base = h.bones[0]
base.name = "Root"
base.head = spine[4]
base.tail = base.head + 0.1 * Z
joint("Body", spine[4], spine[0], "Root")
joint("Head", spine[0], skull, "Body")
joint("Halo", skull, skull + 0.09 * Z, "Head")
for i in range(13):
    joint(f"Tail.{i}", spine[4 + i], spine[5 + i], f"Tail.{i-1}" if i else "Root")
limbs = {}
for s in [-1, 1]:
    a, b, c, d = limbs[s] = [
        V((s * 0.124, 0.009, 1.648)),
        V((s * 0.482, 0.015 + s * 0.1, 1.411 + 0.069 * s)),
        V((s * 0.807, -0.218, 1.291 + s * 0.105)),
        V((s * 0.934, -0.31, 1.284 + s * 0.113)),
    ]
    joint(f"Arm.{s}", a, b, "Body")
    joint(f"Forearm.{s}", b, c, f"Arm.{s}")
    joint(f"Hand.{s}", c, d, f"Forearm.{s}")
    joint(f"Veil.{s}", (b + c) / 2, (b + c) / 2 + Y * 0.32 - Z * 0.36, f"Forearm.{s}")


def psalm(u):
    return mouth + V((0.248 * u, -1.573 * u, -0.087 * u - 0.044 * sin(5 * u)))


for i in range(6):
    joint(f"Song.{i}", psalm(i / 6), psalm((i + 1) / 6), f"Song.{i-1}" if i else "Head")
h.sculpt()


def blend(names, x):
    t = max(0, min(x, len(names) - 1.00001))
    i = int(t)
    return mix(names[i], names[i + 1], t - i)


def weight(t):
    return blend(["Body", "Root"] + [f"Tail.{i}" for i in range(13)], t - 2.76)


# Parallel transport across the turn so the pores follow one continuous line.
frames = []
R = X
for i in range(341):
    t = i / 20
    tangent = (
        smooth(spine, min(t + 0.002, 17)) - smooth(spine, max(0, t - 0.002))
    ).normalized()
    F = tangent.cross(R).normalized()
    R = F.cross(tangent)
    frames.append((R, F))


def surface(t, a, r=1):
    R, F = frames[round(t * 20)]
    return smooth(spine, t) + r * smooth(radii, t) * (
        R * cos(a) + F * (0.89 + 0.11 * min(1, t / 4)) * sin(a)
    )


def scale_uv(t, v):
    x, y = h.profile(
        [
            (281, 289),
            (322, 316),
            (378, 348),
            (453, 369),
            (517, 370),
            (582, 347),
            (619, 361),
        ],
        t / 17,
    )
    if t < 3.7:
        x, y = 201, 132 + 41 * t
    return uv(
        x + (29 if t < 3.7 else 2) * cos(tau * v),
        y + (3 if t < 3.7 else 15) * sin(tau * v),
    )


grid(
    204,
    40,
    lambda u, v: (
        surface(u * 17, tau * v, 1 + 0.018 * sin(v * tau * 11 + 0.2 * sin(u * 24))),
        weight(u * 17),
        scale_uv(u * 17, v),
    ),
    h.front,
)
for s in (-1, 1):
    for j in range(9):
        t = 1 + j * 0.336

        def rib(u):
            return surface(
                t - 0.108 * sin(u * pi), pi / 2 + s * (0.166 + u * 2.74), 1.033
            )

        tube(rib, lambda u: 0.0075 + 0.009 * sin(pi * u), weight(t), brass, 24, 8)
        tube(lambda u: rib(u) + 0.01 * Z, 0.0038, weight(t), salt, 25, 5)
        pearl(rib(0), 0.012, weight(t), ivory)
    tube(
        lambda u: surface(0.7 + u * 3.8, pi / 2 + s * 0.089, 1.069),
        lambda u: 0.018 * sin(pi * u) ** 0.45,
        lambda u: weight(0.7 + u * 3.8),
        slate,
        39,
        9,
    )
    for j in range(50):
        t = 4 + j * 0.235
        for k in range(2):
            a = (pi if s < 0 else 0) + 0.23 * k
            r = smooth(radii, t)
            w = weight(t)
            p = surface(t, a, 1.028)
            normal = (p - smooth(spine, t)).normalized()
            along = (surface(t + 0.01, a) - surface(t - 0.01, a)).normalized()
            across = normal.cross(along)

            def pore(u):
                return p + (cos(tau * u) * along + sin(tau * u) * across) * r * (
                    0.085 - 0.029 * k
                )

            tube(pore, 0.018 * r, w, salt if k else ivory, 10, 4)
            pearl(p, 0.063 * r, w, ink)
# Fluted dorsal and ventral fin membranes, with torn streamers
for side in (-1, 1):
    for j in range(14):
        start = 3.51 + j * 0.897
        end = min(17, start + 2.3)
        extent = (0.132 + rng.uniform(-0.039, 0.059)) * (0.63 if side == 1 else 1)

        def sail(u, v):
            t = start + (end - start) * u
            p = surface(t, side * pi / 2, 0.92)
            D = (p - smooth(spine, t)).normalized()
            return (
                p
                + D * extent * (1.04 * v + 0.09) * sin(pi * u) ** 0.79
                + frames[round(t * 20)][0]
                * (0.018 * sin(8 * u + j + 7 * v) * sin(pi * u))
            )

        grid(
            18,
            6,
            lambda u, v: (
                sail(u, v),
                weight(start + (end - start) * u),
                uv(249 + 29 * v + 54 * u, 161 + 111 * u),
            ),
            h.front,
            side < 0,
        )
        for k in [0.55, 1]:
            tube(
                lambda u: sail(u, k),
                lambda u: 0.0045 * (1 - u) ** 0.6,
                lambda u: weight(start + (end - start) * u),
                salt if k == 1 else slate,
                26,
                5,
            )
# Chalk death mask, a recessed mouth and three crowns of thorn
head = group("Head")
curve(
    [spine[1], spine[0], skull],
    lambda u: 0.094 - 0.027 * sin(pi * u),
    lambda u: mix("Body", "Head", u),
    slate,
    16,
)


def mask(u, v):
    a = tau * v
    w = sin(pi * u)
    dx = cos(a) * w * (0.737 + 0.36 * u)
    z = -cos(pi * u)
    return (
        skull + V((dx * 0.111, sin(a) * w * 0.113 + 0.012 * z, z * 0.147)),
        head,
        uv(209 + 17 * dx, 73 - 21 * z),
    )


grid(28, 36, mask, h.front)
for s in (-1, 1):
    curve(
        [
            skull + V((s * 0.084, -0.081, 0.009)),
            skull + V((s * 0.058, -0.101, -0.016)),
            skull + V((s * 0.038, -0.099, -0.027)),
        ],
        lambda u: 0.005 * sin(u * pi),
        head,
        ink,
    )
    for j in range(4):
        curve(
            [
                skull + V((s * (0.087 + 0.006 * j), -0.032, 0.072)),
                skull + V((s * (0.114 + 0.01 * j), 0.003, -0.021)),
                spine[0] + X * s * (0.052 + 0.01 * j),
                spine[1] + s * 0.18 * X + 0.038 * j * Y,
            ],
            lambda u: 0.007 * (1 - u * 0.75),
            lambda u: mix("Body", "Head", 1 - h.ease((u - 0.53) * 2)),
            slate if j % 2 else brass,
        )
    for j in range(4):
        pearl(
            skull + V((s * (0.025 + 0.013 * j), -0.108 + 0.004 * j, 0.046 - 0.009 * j)),
            0.0038,
            head,
            salt,
        )
oval(mouth, 0.033 * X, 0.01 * Y, 0.021 * Z, ink, head)
tube(
    lambda u: mouth - Y * 0.008 + X * 0.034 * cos(tau * u) + Z * 0.022 * sin(tau * u),
    0.0043,
    head,
    brass,
    24,
)
for j in range(3):
    r = 0.176 + 0.037 * j

    def halo(u):
        return (
            skull
            + Y * (0.144 + 0.004 * sin(17 * tau * u))
            + (X * cos(tau * u) + Z * sin(tau * u)) * r
        )

    w = group("Halo")
    tube(halo, 0.0068 - j * 0.001, w, salt, 102, 7)
    for k in range(19 + j * 4):
        a = tau * k / (19 + j * 4)
        p = halo(a / tau)
        d = X * cos(a) + Z * sin(a)
        curve(
            [p - 0.021 * d, p, p + 0.024 * d + Y * 0.014],
            lambda u: 0.007 * (1 - u),
            w,
            ivory,
            5,
            4,
        )
        pearl(p, 0.009, w, brass)
# Long tapering sleeves opening into independent ragged pectoral fins
for s, (a, b, c, d) in limbs.items():
    arm, fore, palm, veil = [f"{n}.{s}" for n in ("Arm", "Forearm", "Hand", "Veil")]

    def aw(u):
        return blend([arm, fore, palm], 2 * u - 0.38)

    tube(
        lambda u: path([a, b, c], u),
        lambda u: smooth([0.111, 0.087, 0.061, 0.068, 0.041], 4 * u),
        aw,
        h.front,
        40,
        18,
        lambda u, v: uv(238 + 142 * u, 137 + 68 * u + 13 * cos(tau * v)),
    )
    for j in range(6):
        u = 0.477 + 0.086 * j
        p = path([a, b, c], u)
        T = (path([a, b, c], u + 0.01) - path([a, b, c], u - 0.01)).normalized()
        B = T.cross(Z).normalized()
        A = B.cross(T)
        tube(
            lambda v: p + (0.074 - 0.003 * j) * (A * cos(tau * v) + B * sin(tau * v)),
            0.008,
            aw(u),
            salt if j % 2 else brass,
            26,
            7,
        )
    for j in range(8):
        u0 = 0.315 + 0.083 * j
        length = rng.uniform(0.79, 1.13)

        def stream(u, v):
            p = path([a, b, c], u0 + 0.11 * v)
            return (
                p
                + V(
                    (
                        s * (0.212 * u + 0.064 * sin(5 * u + j * 0.21) * u),
                        0.712 * u + 0.056 * sin(j + v * 3 + 7 * u) * u,
                        -(0.706 - 0.034 * j) * u + 0.042 * sin(8 * u + j * 0.31) * u,
                    )
                )
                * (length - 0.137 * v * u)
                + Z * 0.019 * sin(v * 6) * sin(pi * u)
            )

        def sw(u):
            return mix(fore, veil, h.ease(u * 3))

        grid(
            24,
            7,
            lambda u, v: (stream(u, v), sw(u), uv(91 + 41 * u + 22 * v, 259 + 83 * u)),
            h.front,
            s < 0,
        )
        for k in [0, 0.55, 1]:
            tube(
                lambda u: stream(u, k),
                lambda u: 0.0053 * (1 - 0.91 * u),
                sw,
                salt if k == 0 else slate,
                26,
                5,
            )
    w = group(palm)
    T = (d - c).normalized()
    B = T.cross(Z).normalized()
    A = B.cross(T)
    oval((c + d) / 2, T * 0.101, B * 0.045, A * 0.078, h.front, w, 18, 12, uv(438, 208))
    for j in range(-2, 3):
        p = d + A * (j * 0.032)
        m = p + T * (0.077 - 0.01 * abs(j)) + A * j * 0.022
        tip = m + T * (0.064 - 0.007 * abs(j)) + A * (j * 0.017 + 0.009) + 0.049 * B * s
        curve([p - T * 0.054, p, m, tip], lambda u: 0.017 - 0.007 * u, w, slate)
        for point in [p, m]:
            pearl(point, 0.018, w, brass)
        curve(
            [tip - T * 0.016, tip, tip + T * 0.026 + B * s * 0.018],
            lambda u: 0.011 * (1 - u),
            w,
            ivory,
            7,
            6,
        )
# Six weighted segments per strand. Offset phases produce crossing harmonics.
for j in range(31):
    phase = rng.uniform(0, tau)
    length = rng.uniform(0.57, 1)

    def thread(u):
        t = u * length
        return (
            psalm(t)
            + (X * cos(phase + 5 * t) + Z * sin(phase + 5 * t))
            * (0.011 + (0.071 + 0.068 * sin(t * 8 + j)) * t)
            + Z * 0.045 * sin(19 * t + phase) * t
        )

    tube(
        thread,
        lambda u: (0.0021 + 0.0016 * (j % 4 == 0)) * (1 - u**3),
        lambda u: blend([f"Song.{k}" for k in range(6)], 6 * u * length - 0.5),
        [mist, voice, slate, voice][j % 4],
        48,
        5,
    )
h.finish("Chant of the submerged")


def pose(name, t, p, key, beat):
    draw = beat("Attack", 0.05, 0.31, 0.32, 0.5)
    cast = beat("Attack", 0.348, 43 / 84, 0.53, 0.852)
    recoil = beat("Hit", 0, 0.29, 0.32, 1)
    rise = beat("Victory", 0.052, 0.38, 0.66, 1)
    sink = beat("Yield", 0.115, 0.965)
    swim = 1 if name == "Move" else 0
    sway = sin(p)
    key(
        "Root",
        Q(
            Z,
            0.061 * sway
            + 0.12 * swim * sway
            - 0.26 * draw
            + 0.08 * cast
            - 0.22 * recoil
            + 0.25 * rise,
        ),
        V(
            (
                0.053 * sway,
                0.161 * draw - 0.37 * cast + 0.161 * recoil,
                0.032 * sway + 0.08 * draw + 0.102 * rise - 0.047 * sink,
            )
        ),
    )
    key(
        "Body",
        Q(
            X,
            0.056 * sway
            - 0.32 * draw
            + 0.47 * cast
            - 0.287 * recoil
            - 0.21 * rise
            + 0.735 * sink
            + 0.21 * swim,
        )
        @ Q(Y, 0.082 * sin(p + 0.3) - 0.22 * recoil + 0.17 * sink),
    )
    key(
        "Head",
        Q(
            X,
            -0.059 * sway
            + 0.225 * draw
            - 0.21 * cast
            - 0.124 * rise
            + 0.37 * sink
            + 0.31 * recoil,
        )
        @ Q(Z, 0.129 * cos(p) + 0.41 * draw - 0.171 * cast),
    )
    key(
        "Halo",
        Q(Y, 0.25 * sin(p) + 0.631 * rise + 0.43 * cast + 0.19 * sink)
        @ Q(X, 0.084 * cos(p) - 0.27 * recoil),
    )
    for i in range(13):
        key(
            f"Tail.{i}",
            Q(
                Z,
                (0.059 + 0.117 * swim) * sin(p - 0.71 * i)
                - 0.042 * draw
                + 0.049 * cast
                + 0.051 * rise
                - 0.024 * sink
                + 0.101 * recoil * cos(i),
            )
            @ Q(X, 0.013 * sin(p - 0.88 * i) + 0.015 * rise * cos(i)),
        )
    for s in (-1, 1):
        key(
            f"Arm.{s}",
            Q(
                Z,
                s
                * (
                    0.092 * cos(p + s)
                    + 0.585 * draw
                    - 0.747 * cast
                    + 0.39 * recoil
                    - 0.281 * sink
                ),
            )
            @ Q(
                Y,
                s
                * (
                    0.096 * sway
                    - 0.474 * rise
                    + 0.61 * sink
                    + 0.174 * swim * sin(p + s)
                ),
            ),
        )
        key(
            f"Forearm.{s}",
            Q(
                Z,
                s
                * (
                    -0.106 * sin(p + s)
                    - 0.241 * draw
                    - 0.315 * cast
                    - 0.541 * sink
                    - 0.16 * rise
                    - 0.265 * swim * sway
                ),
            ),
        )
        key(
            f"Hand.{s}",
            Q(
                Y,
                s
                * (
                    0.14 * sin(p - s)
                    + 0.5 * draw
                    - 0.429 * cast
                    + 0.59 * sink
                    - 0.282 * rise
                ),
            )
            @ Q(X, s * 0.2 * cos(p)),
        )
        key(
            f"Veil.{s}",
            Q(
                X,
                0.18 * sin(p + s)
                + 0.381 * draw
                - 0.21 * cast
                + 0.19 * rise
                + 0.12 * swim,
            ),
        )
    for i in range(6):
        key(
            f"Song.{i}",
            Q(
                X,
                0.035 * cos(p - i)
                - 0.106 * draw
                + 0.029 * cast
                - 0.017 * rise
                - 0.28 * sink
                + 0.13 * recoil,
            )
            @ Q(Z, 0.029 * sin(p - i) - 0.086 * draw + 0.041 * cast),
        )


bake(rig, (116, 44, 84, 24, 96, 78), pose)
