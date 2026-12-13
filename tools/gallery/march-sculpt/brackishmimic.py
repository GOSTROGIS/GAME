"""Brackish Mimic. Blender -- original.glb model.glb. Only the shadow tells the truth."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import Q, V, X, Y, Z, bake
import harbor_mesh as h
from harbor_mesh import grid, oval, tube, group, joint, path, ease, mix, material, paint

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
parts = [o for o in bpy.context.scene.objects if o.type == "MESH"]
old = next(o for o in parts if o.find_armature())
rig = h.rig = old.find_armature()
assert "true.shadow" in rig.data.bones
for obj in parts:
    bpy.data.objects.remove(obj, do_unlink=True)
rig.animation_data_clear()
for act in list(bpy.data.actions):
    bpy.data.actions.remove(act)
rig.matrix_world.identity()
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
for b in list(bones):
    bones.remove(b)
bones.new("Root")
h.R = X
F = h.F = -Y
rng = random.Random(374)
r = rng.uniform
art = Path(__file__).resolve().parents[3]
hide = h.front = paint(
    "Brackish scales", art / "assets/bestiary/forms/veil-coast/brackish-mimic-v1.png"
)
hide.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.43
deep = material("Blue pitch", (0.012, 0.021, 0.026))
sea = material("Blue shell", (0.043, 0.077, 0.106))
rim = material("Old silver", (0.204, 0.252, 0.267))
bronze = material("Bell bronze", (0.236, 0.164, 0.092))
rope = material("Kelp fibre", (0.087, 0.067, 0.039))
coral = material("Tarnished coral", (0.314, 0.068, 0.043))
pearl = material("Black pearl", (0.004, 0.006, 0.009))
shore = material("False shore", (0.073, 0.161, 0.171))
foam = material("Spindrift", (0.45, 0.752, 0.728))
pool = material("Undertow", (0.003, 0.007, 0.012))
amber = material("Beacon", (0.875, 0.406, 0.094))
for m in (rim, bronze, sea, pearl):
    m.roughness = 0.27
    m.metallic = 0.51
D = 280


def P(x, d, y):
    return V((x, -d, 780 - y)) / D


def uv(x, y):
    return (x / 534, 1 - y / 800)


def bud(p, a, b, c, w, m=hide, patch=(172, 200), n=10, k=6):
    oval(p, X * a / D, F * b / D, Z * c / D, m, w, n, k, uv(*patch))


def cord(points, width, w, m, k=6, n=12, tip=0.88):
    tube(
        lambda t: path(points, t),
        lambda t: width * (1 - t + t * tip) / D,
        w,
        m,
        n,
        k,
        lambda t, v: uv(245 + 9 * sin(v * tau), 542 + 35 * t + 6 * cos(v * tau)),
    )


def spine(points, width, w, m):
    cord(points, width, w, m, n=7, tip=0.009)


def branch(start, axis, size, w, level=2):
    end = start + axis
    mid = start.lerp(end, 0.47) + X * r(-3, 3) / D + F * r(-4, 4) / D
    cord([start, mid, end], size, w, coral if level == 0 else rope, n=5, tip=0.45)
    bud(end, size * 0.67, size * 0.65, size * 0.78, w, coral, n=6, k=4)
    if level:
        for p, s in [(mid, 1), (end, -1)]:
            branch(p, Q(F, s * r(0.54, 0.91)) @ axis * 0.67, size * 0.72, w, level - 1)


sides = (-1, 1)
root = P(0, 0, 373)
h.root_at(root, P(0, 1, 144))
joint("Back", root, P(0, 0, 148), "Root")
h.bones["Head"].parent = h.bones["Back"]
joint("Jaw", P(0, 9, 124), P(0, 36, 89), "Head")
joint("Tide", P(0, -56, 246), P(0, -56, 228), "Back")
fork = P(0, 80, 779)
point = P(0, 249, 779)
joint("Fork", fork, fork + F * 0.065, "Root")
joint("Breaker", point, point + F * 0.066, "Root")
body = group("Back")
head = group("Head")
jaw = group("Jaw")
legs = {}
for s in sides:
    a, k, f = P(s * 42, 0, 380), P(s * 56, 44, 537), P(s * 72, -12, 697)
    legs[s] = a, k, f
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, f, f"Thigh.{s}")
    joint(f"Foot.{s}", f, P(s * 88, 83, 776), f"Shin.{s}")
    joint(f"Shoulder.{s}", P(s * 80, 0, 194), P(s * 126, 9, 286), "Back")
    joint(f"Elbow.{s}", P(s * 126, 9, 286), P(s * 159, 46, 372), f"Shoulder.{s}")
    joint(f"Palm.{s}", P(s * 159, 46, 372), P(s * 159, 53, 412), f"Elbow.{s}")
    joint(f"Fan.{s}", P(s * 159, 53, 412), P(s * 159, 64, 461), f"Palm.{s}")
    joint(f"Skirt.{s}", P(s * 47, -33, 346), P(s * 47, -33, 518), "Root")
    joint(f"Spur.{s}", P(s * 21, -9, 119), P(s * 51, -46, 94), "Head")
    joint(f"Print.{s}", P(s * 77, 17, 779), P(s * 77, 29, 779), "Root")
joint("Surf", point, point + Z * 0.12, "Breaker")
h.sculpt()


# Sweep measured sections. The painted ridge is offset on each return
# so a scale crossing the silhouette continues into a different flank.
def sweep(rows, w, n=47, k=24):
    def at(t, v, relief=0):
        x, d, y, a, b, u, l, span = h.profile(rows, t)
        sn = sin(tau * v)
        c = cos(tau * v)
        groove = (
            1
            + 0.016 * sin(8 * v * tau + 4 * t)
            + 0.027 * sin(v * tau * 5 + t * 37) * sin(7 * tau * t)
        )
        p = P(x + sn * (a * groove + relief), d + c * (b * groove + relief), y)
        return (
            p,
            w(t) if callable(w) else w,
            uv(u + span * (0.89 * sn + c * 0.082), l + 2 * cos(v * tau * 5)),
        )

    grid(n, k, at, hide, True)
    return at


chest = sweep(
    [
        (0, 0, 110, 17, 19, 259, 125, 16),
        (0, -3, 137, 27, 32, 260, 144, 24),
        (0, -7, 160, 55, 47, 264, 164, 42),
        (0, -8, 189, 82, 57, 265, 190, 60),
        (0, -4, 220, 79, 64, 269, 218, 62),
        (0, -1, 257, 68, 56, 275, 255, 55),
        (0, 3, 300, 56, 41, 275, 295, 45),
        (0, 2, 338, 59, 43, 274, 331, 46),
        (0, 0, 373, 72, 47, 279, 365, 51),
        (0, 0, 394, 42, 27, 276, 382, 39),
        (0, 0, 396, 1, 1, 268, 382, 1),
    ],
    lambda t: mix("Back", "Root", ease((t - 0.68) / 0.15)),
    65,
    52,
)
# Dark sawtooth scales and separate ribs on the barrel.
for s in sides:
    for i in range(9):
        t = 0.304 + i * 0.04

        def rib(u):
            return chest(
                t + 0.064 * sin(pi * u) + 0.028 * u, s * (0.102 + u * 0.29), 1
            )[0]

        tube(
            rib,
            lambda u: (1 + 4 * sin(pi * u)) / D,
            body,
            hide,
            20,
            8,
            lambda u, v: uv(236 + 13 * sin(tau * v), 188 + 12 * i + 8 * u),
        )
        for j in range(4):
            p = rib(0.22 + 0.175 * j)
            spine(
                [p, p + h.P(s * 0.018, 0, -0.018), p + h.P(s * 0.008, -0.021, -0.043)],
                3.1,
                body,
                sea if j != 1 else rim,
            )
    for j in range(6):
        line = [
            chest(0.14 + j * 0.03 + u * 0.21, s * (0.015 + u * 0.133), 1)[0]
            for u in [0, 0.19, 0.51, 0.87, 1]
        ]
        cord(line, 1.2, body, sea)
for i in range(17):
    p = chest(0.18 + 0.031 * i, 0.5)[0]
    bud(p, 7, 7, 7, body, hide, (247, 259))
    spine([p, p - F * 0.03, p - F * 0.058 - Z * 0.041], 4.4, body, deep)


# The curved shore fits across the shoulder blades. Its horizon stays
# fixed while a separate foam line climbs out of the shallows.
def coast(u, v):
    x = 2 * v - 1
    y = 213 + 62 * u + 6 * x * x + 4 * cos(v * 18) * (1 - u) + 13 * sin(v * 7) * (1 - u)
    return P(53 * x, -74 + 22 * x * x + 13 * u * u, y)


grid(
    11,
    28,
    lambda u, v: (coast(u, v), body, uv(275 + 39 * (2 * v - 1), 192 + 78 * u)),
    hide,
)
for i in range(25):
    v = (i + 0.5) / 25
    p = coast(0, v)
    size = r(3, 11) + 7 * cos(7 * v)
    bud(p, 4, 4, max(3, size), body, sea if i % 4 else deep, n=8, k=5)
    if i in (5, 18):
        cord([p, p + Z * 0.082], 3.4, body, rim, tip=0.63)
        bud(p + Z * 0.082, 3, 3, 3, body, amber)
        spine([p + Z * 0.09, p + Z * 0.118], 4, body, deep)
for j in range(9):
    v = r(0, 0.71)
    pts = [
        coast((j + 1) / 10, v + u * 0.26) - F * 0.009 + Z * 0.007 * sin(17 * u + j)
        for u in [0, 0.18, 0.42, 0.7, 0.87, 1]
    ]
    cord(pts, 1.37, body, shore, tip=0.12)
for j in range(2):
    pts = [
        P(51 * x, -75 + 19 * x * x, 246 + 4 * j + 2 * sin(9 * x + j))
        for x in [i / 10 for i in range(-10, 11)]
    ]
    cord(pts, 1.26, group("Tide"), foam if j == 0 else shore, n=44)

# Beaked fish skull, paired gill sails and forked growths.
skull = sweep(
    [
        (0, 2, 36, 0.25, 0.25, 274, 39, 0.1),
        (0, 5, 48, 9, 15, 273, 51, 8),
        (0, 7, 66, 16, 22, 272, 69, 14),
        (0, 6, 88, 29, 31, 272, 88, 26),
        (0, 1, 107, 38, 36, 269, 108, 32),
        (0, -5, 125, 34, 31, 265, 124, 28),
        (0, -4, 147, 24, 24, 261, 138, 19),
    ],
    head,
    47,
    36,
)
bud(P(0, 29, 116), 23, 18, 22, jaw, hide, (281, 100), 17, 14)
for s in sides:
    for j in range(6):
        points = [
            skull(0.08 + t * 0.90, s * (0.011 + j * 0.067 + 0.071 * t), 1)[0]
            for t in [i / 10 for i in range(11)]
        ]
        cord(points, 1.4, head, deep if j % 2 else sea, n=21)
    p = P(21 * s, 30, 94)
    bud(p, 10, 7, 8, head, deep)
    bud(p + F * 0.017, 7, 5, 6, head, pearl)
    bud(p + F * 0.033, 3.8, 2, 3.9, head, amber)
    bud(p + F * 0.039, 1, 1, 3.4, head, pearl)
    bud(p + F * 0.041 + Z * 0.007, 1, 1, 1, head, foam)
    cord(
        [P(s * 3, 35, 93), P(s * 18, 36, 85), P(s * 28, 31, 88), P(s * 36, 12, 101)],
        2.3,
        head,
        rim,
    )
    cord(
        [P(0, 44, 103), P(s * 14, 39, 103), P(s * 24, 31, 108), P(s * 31, 24, 116)],
        2.4,
        head,
        deep,
    )
    for j in range(6):
        p = P(s * (3 + 3 * j), 43 - j, 103)
        spine([p, p + h.P(s * 0.004, 0.005, r(-0.018, -0.009))], 1.26, head, rim)
    cord(
        [P(0, 47, 105), P(s * 12, 44, 106), P(s * 19, 39, 109), P(s * 26, 29, 113)],
        2,
        head,
        pearl,
    )
    cord(
        [P(0, 47, 110), P(s * 12, 44, 112), P(s * 19, 39, 114), P(s * 22, 28, 116)],
        1.44,
        jaw,
        rim,
    )
    for i in range(4):
        pts = [
            P(s * (19 + i * 3), 23, 109 + i * 6),
            P(s * 36, 5, 115 + i * 6),
            P(s * 39, -18, 100 + i * 7),
            P(s * (37 + i * 3), -38, 81 + i * 8),
        ]
        cord(pts, 4, head, hide, n=14, tip=0.043)
    w = group(f"Spur.{s}")
    for i in range(5):
        branch(
            P(s * (21 + i * 3), -9, 92 + i * 9), h.P(s * 0.057, -0.053, 0.062), 1.84, w
        )

    def sail(t, v):
        p = P(
            s * (24 + 32 * t + 7 * sin(pi * v)),
            3 - 47 * t,
            87 + 44 * v - 25 * t + 12 * t * sin(v * pi * 4),
        )
        return p, mix("Head", f"Spur.{s}", t), uv(267 + s * (15 + 12 * t), 77 + 48 * v)

    grid(8, 20, sail, hide, s == 1)
    for j in range(5):
        tube(
            lambda t: sail(t, j / 4)[0],
            lambda t: (2.5 - 2 * t) / D,
            lambda t: sail(t, j / 4)[1],
            rim,
            8,
            6,
        )


def braid(c, axis, b, radius, pitch, count, w):
    for j in range(3):

        def at(t):
            a = t * tau * count
            h = tau * j / 3 + a * 4
            return (
                c
                + axis * pitch * (t - 0.5) / D
                + (radius + 1.25 * cos(h)) / D * (b * cos(a) + axis.cross(b) * sin(a))
                + axis * 1.21 * sin(h) / D
            )

        tube(at, 1.45 / D, w, bronze if j == 2 else rope, round(count * 36), 6)


# A flexible fan between every pair of digits. The membranes and raised
# rays sample the same path and weights, including across the knuckles.
def fan(curves, weight, radius, u, v):
    def ray(t, i):
        return path(curves[i], t)

    for i in range(len(curves) - 1):

        def web(t, a):
            b = t * (0.84 - 0.13 * sin(pi * a)) + 0.073
            p = ray(b, i).lerp(ray(b, i + 1), a) + F * (0.01 * sin(a * pi) * sin(b * 4))
            return p, weight(b), uv(u + 12 * (a - 0.5), v + 21 * t + 3 * i)

        grid(11, 6, web, hide)
        tube(lambda t: web(1, t)[0], 0.87 / D, lambda t: web(1, t)[1], sea, 8, 5)
    for i in range(len(curves)):
        tube(
            lambda t: ray(t, i),
            lambda t: radius * (1 + 0.27 * sin(t * 18)) * (1 - 0.86 * t * t) / D,
            weight,
            hide,
            23,
            8,
            lambda t, a: uv(u + 7 * sin(tau * a), v - 10 + t * 35),
        )
        tube(
            lambda t: ray(0.87 + 0.13 * t, i),
            lambda t: (0.01 + 0.32 * radius * (1 - t)) / D,
            weight(1),
            rim,
            7,
            6,
        )


for s in sides:
    upper = f"Shoulder.{s}"
    lower = f"Elbow.{s}"
    hand = f"Palm.{s}"

    def arm_weight(t):
        return mix(upper, lower, ease((t - 0.409) / 0.178))

    arm = sweep(
        [
            (s * x, d, y, a, b, u, l, a * 0.78)
            for x, d, y, a, b, u, l in [
                (74, 0, 166, 7, 9, 337, 180),
                (82, 0, 193, 28, 29, 340, 199),
                (95, 0, 221, 25, 26, 346, 219),
                (108, 4, 252, 21, 22, 352, 247),
                (126, 9, 286, 16, 17, 370, 278),
                (133, 18, 301, 20, 24, 381, 297),
                (145, 32, 327, 19, 20, 396, 324),
                (154, 41, 353, 14, 15, 405, 351),
                (159, 46, 380, 13, 14, 414, 376),
            ]
        ],
        arm_weight,
        43,
        24,
    )
    for j in range(5):
        tube(
            lambda t: arm(0.208 + 0.748 * t, s * (0.026 + j * 0.061 + 0.13 * t), 0.6)[
                0
            ],
            (1.81 if j % 2 else 1.15) / D,
            lambda t: arm_weight(0.208 + 0.748 * t),
            sea if j % 2 else deep,
            21,
            5,
        )
    for j in range(5):
        t = 0.54 + 0.061 * j
        p = arm(t, s * 0.23)[0]
        spine(
            [p, p + h.P(s * 0.044, -0.012, 0.041), p + h.P(s * 0.055, -0.052, 0.079)],
            3.82,
            group(lower),
            bronze if j == 1 else sea,
        )
        if j < 2:
            branch(p, h.P(s * 0.034, -0.023, 0.05), 1.4, group(lower), 1)
    # Scalloped shell pauldrons, curved round each shoulder, with small
    # bronze fasteners. Encrustations grow along the high seam.
    w = group(upper)
    for j in range(3):

        def plate(t, v, j=j):
            a = pi * (v - 0.5)
            span = (0.56 + 0.532 * t) * (0.84 + 0.1 * j)
            p = P(
                s * (66 + 41 * cos(a) * span + 6 * j + 12 * t),
                -4 + 47 * span * sin(a),
                147 + 19 * j + 39 * t + 19 * cos(a) * t + 5 * cos(v * 8 * pi) * t * t,
            )
            return p, w, uv(173 + 22 * sin(a), 179 + 14 * j + 28 * t + 3 * cos(7 * a))

        grid(12, 27, plate, hide, s == 1)
        for edge in (0, 1):
            tube(lambda t: plate(edge, t)[0], 2 / D, w, sea if j else rim, 33, 6)
        for i in range(9):
            p = plate(1, (i + 0.5) / 9)[0]
            bud(p, 1.65, 1.65, 1.65, w, bronze, n=6, k=4)
            if i % 2:
                spine([p, p + h.P(s * 0.017, 0, -0.031)], 2.91, w, rim)
            if j == 0 and i in (2, 3, 4, 5):
                branch(plate(0.33, i / 9)[0], h.P(s * 0.036, -0.012, 0.054), 1.73, w, 1)
    # Support the leading rim on a pad. This stays inside the armoured
    # socket when the lifted arm opens away from the rib cage.
    bud(P(s * 77, 0, 178), 25, 32, 29, w, hide, (180, 202), 19, 14)
    for side in (-1, 1):
        cord(
            [
                P(s * 46, side * 17, 153),
                P(s * 59, side * 20, 151),
                P(s * 79, side * 21, 160),
            ],
            3.25,
            w,
            deep,
        )
    # Barnacle bosses.
    c = P(s * 90, 39, 192)
    bud(c, 15, 9, 18, w, deep)
    bud(c + F * 0.012, 13, 9, 15, w, hide, (181, 197), 16, 10)
    tube(
        lambda t: c + F * 0.02 + X * 0.046 * sin(t * tau) + Z * 0.052 * cos(t * tau),
        1.87 / D,
        w,
        bronze,
        24,
        6,
    )
    for j in range(7):
        p = c + F * 0.032 + (X * sin(j * tau / 7) + Z * cos(j * tau / 7)) * 0.043
        cord([c + F * 0.047, p], 1.21, w, rim, k=5, n=5)
    for i in range(6):
        p = plate(0.91, 0.107 + i * 0.08)[0]
        q = p - Z * r(0.173, 0.45) - F * r(0.035, 0.127)
        pts = [p, p.lerp(q, 0.43) + X * 0.009 * s, q + X * 0.014 * s]
        spine(pts, 2.68, w, rope)
    axis = (P(s * 159, 46, 372) - P(s * 126, 9, 286)).normalized()
    braid(
        P(s * 155, 42, 361), axis, axis.cross(X).normalized(), 17, 22, 3, group(lower)
    )
    # Hands.
    bud(P(s * 161, 46, 395), 17, 13, 28, group(hand), hide, (413, 401), 16, 11)
    curves = []
    for i in range(5):
        x = 143 + i * 9
        y = 454 - 4 * (i - 2) ** 2
        if i == 0:
            curves.append(
                [
                    P(s * 154, 51, 385),
                    P(s * 142, 56, 393),
                    P(s * 130, 62, 403),
                    P(s * 122, 69, 419),
                    P(s * 119, 79, 422),
                ]
            )
        else:
            dx = (i - 2) * 8
            curves.append(
                [
                    P(s * x, 53, 382),
                    P(s * (x + dx * 0.3), 52, 406),
                    P(s * (x + dx * 0.69), 57, 425),
                    P(s * (x + dx), 62, y),
                    P(s * (x + dx - 5), 77, y + 3),
                ]
            )
    fan(
        curves, lambda t: mix(hand, f"Fan.{s}", ease((t - 0.23) / 0.21)), 4.66, 413, 394
    )
    cord(
        [P(s * 169, 39, 366), P(s * 179, 28, 394), P(s * 180, 26, 425)],
        1.49,
        group(hand),
        rope,
    )
    bud(P(s * 180, 26, 425), 5, 5, 8, group(hand), bronze)
    for j in range(3):
        spine(
            [
                P(s * 180, 26, 428),
                P(s * (177 + j * 3), 24, 448),
                P(s * (175 + j * 4), 27, 466 + j * 6),
            ],
            1.37,
            group(hand),
            rope,
        )

    def leg_weight(t):
        return mix(f"Thigh.{s}", f"Shin.{s}", ease((t - 0.42) / 0.14))

    leg = sweep(
        [
            (s * x, d, y, a, b, u, l, a * 0.86)
            for x, d, y, a, b, u, l in [
                (39, 0, 345, 17, 19, 241, 451),
                (43, 4, 377, 31, 33, 233, 459),
                (47, 12, 429, 28, 36, 225, 476),
                (51, 28, 487, 23, 27, 226, 501),
                (56, 44, 537, 21, 22, 232, 523),
                (61, 32, 566, 23, 26, 251, 546),
                (67, 13, 605, 24, 24, 266, 584),
                (72, -7, 661, 14, 17, 291, 626),
                (72, -12, 703, 16, 16, 306, 660),
            ]
        ],
        leg_weight,
        49,
        25,
    )
    for j in range(4):
        tube(
            lambda t: leg(0.45 + 0.54 * t, s * (0.041 + j * 0.066 - 0.08 * t), 1)[0],
            1.6 / D,
            lambda t: leg_weight(0.45 + 0.54 * t),
            sea,
            18,
            6,
        )
    for j in range(7):
        p = leg(0.51 + 0.06 * j, s * 0.28)[0]
        spine(
            [p, p + h.P(s * 0.019, -0.031, 0.018), p + h.P(s * 0.024, -0.051, 0.049)],
            4,
            group(f"Shin.{s}"),
            deep if j % 2 else rim,
        )
    bud(P(s * 56, 61, 539), 19, 13, 19, leg_weight(0.5), hide, (245, 546), 13, 10)
    for j in range(3):
        tube(
            lambda t: leg(0.49 + 0.059 * j - 0.035 * sin(t * tau), t, 2)[0],
            1.9 / D,
            lambda t: leg_weight(0.49 + 0.059 * j - 0.035 * sin(t * tau)),
            bronze if j == 1 else deep,
            24,
            6,
        )
    # Broad, folded flippers. A load-bearing metatarsal pad on each.
    w = group(f"Foot.{s}")
    for x, d, y, a, b, c in [
        (72, -9, 702, 15, 17, 21),
        (74, -4, 721, 17, 20, 26),
        (77, 7, 746, 19, 26, 28),
        (81, 23, 763, 26, 26, 17),
    ]:
        bud(P(s * x, d, y), a, b, c, w, hide, (302, 655), 16, 10)
    curves = []
    for j in range(5):
        dx = j - 2
        curves.append(
            [
                P(s * (73 + dx * 4), -2, 711),
                P(s * (76 + dx * 6), 15, 737),
                P(s * (84 + dx * 13), 42, 757),
                P(s * (87 + dx * 21), 78 - 4 * dx * dx, 770),
                P(s * (91 + dx * 25), 105 - 7 * dx * dx, 777),
            ]
        )
    fan(curves, lambda t: w, 6.87, 336, 714)
    # Each lappet has its own pleat, ragged hem and pearl-buttoned seam.
    for j in range(10):
        a = s * (0.067 + j * 0.318)
        length = r(103, 174) + 48 * abs(cos(a))

        def fringe(t, v):
            angle = a + s * (v - 0.5) * 0.404 * (1 - t * 0.77) + s * 0.154 * t
            width = 68 + 26 * t + 3 * cos(11 * v + 7 * t)
            p = P(
                width * sin(angle),
                (53 + 17 * t + 8 * t * sin(7 * v + 4 * j)) * cos(angle),
                333
                + length * t
                - 18 * t * t * abs(2 * v - 1)
                + 4 * sin(8 * pi * v) * t**3,
            )
            return (
                p,
                mix("Root", f"Skirt.{s}", ease(t * 2)),
                uv(262 + j % 3 * 16 + 14 * v, 351 + t * 116 + 7 * cos(8 * v)),
            )

        grid(15, 7, fringe, hide, s == 1)
        tube(
            lambda t: fringe(t, 0.46)[0],
            lambda t: (2.3 - 1.62 * t) / D,
            lambda t: fringe(t, 0.46)[1],
            deep,
            14,
            5,
        )
        bud(fringe(0.07, 0.47)[0], 2, 2, 2, group("Root"), bronze, n=6, k=4)
        for k in range(3):
            v = r(0.08, 0.86)
            p = fringe(0.98, v)[0]
            spine(
                [fringe(0.83, v)[0], p, p - Z * r(0.017, 0.11)],
                1.09,
                group(f"Skirt.{s}"),
                rope,
            )
for j in range(3):
    tube(
        lambda t: P(
            69 * sin(t * tau),
            55 * cos(t * tau),
            332 + 4 * j + 17 * abs(cos(t * tau)) ** 5 + 2 * sin(17 * tau * t + j),
        ),
        2.2 / D,
        group("Root"),
        rope if j != 1 else bronze,
        92,
        6,
    )
for j in range(10):
    p = P(0, 62 + 9 * j / 10, 355 + 10 * j)
    bud(p, 4, 4, 6, group("Root"), bronze if j % 3 else rim)

# The fork is attached to both ground prints. A single narrow shadow
# runs on from their common edge, and breaks upwards at the far tip.
for s in sides:

    def branch_shadow(t, v):
        start = P(s * 78 + (v - 0.5) * 29, 12, 779)
        end = fork + X * (v - 0.5) * 0.138 + X * s * 0.064
        p = start.lerp(end, t)
        return p, mix(f"Print.{s}", "Fork", t), (t, v)

    grid(11, 4, branch_shadow, pool)
    tube(
        lambda t: branch_shadow(t, 0.98 if s == 1 else 0.02)[0],
        0.73 / D,
        lambda t: branch_shadow(t, 0.5)[1],
        shore,
        13,
        6,
    )


def runnel(t, v):
    u = v * 2 - 1
    p = fork.lerp(point, t) + X * (0.135 + 0.009 * sin(t * 23)) * u + Z * 0.0006
    return p, mix("Fork", "Breaker", t), (t, v)


grid(26, 5, runnel, pool)
for s in sides:
    tube(
        lambda t: runnel(t, 0.99 if s == 1 else 0.01)[0],
        0.78 / D,
        lambda t: runnel(t, 0.5)[1],
        shore,
        26,
        5,
    )
for i in range(17):
    u = r(0.023, 0.891)
    v = r(0.02, 0.98)
    tube(
        lambda t: runnel(u + 0.088 * t, v + 0.018 * sin(7 * t))[0] + Z * 0.001,
        lambda t: 0.0024 * sin(pi * t) / 1.14,
        lambda t: runnel(u + 0.088 * t, v)[1],
        shore,
        6,
        5,
    )
# Fold the teeth of a breaking wave down along the dark surface between
# strikes. Horizontal compression stops the crest drifting past contact.
for i in range(-4, 5):
    dx = i * 0.052
    height = 0.72 - 0.027 * i * i + r(-0.065, 0.059)

    def breaker(t, v):
        p = (
            point
            + X * (dx + 0.069 * (v - 0.5) - 0.073 * sin(t * pi + i * 0.23))
            + F * (-0.32 * (1 - t) ** 2 - 0.038 * abs(i))
            + Z * (height * t + 0.031 * sin(8 * v + i) * t)
        )
        return p, group("Surf"), uv(286 + 12 * v, 304 - 83 * t)

    grid(14, 7, breaker, hide)
    tube(
        lambda t: breaker(t, 0.51)[0],
        lambda t: 0.012 * (1 - t * 0.82) * ease(10 * t),
        group("Surf"),
        shore,
        14,
        6,
    )
    tube(lambda v: breaker(1, v)[0], 0.008, group("Surf"), foam, 9, 5)
    for j in range(5):
        p = (
            breaker(1, r(0.04, 0.96))[0]
            + Z * r(0.021, 0.115)
            + h.P(r(-0.016, 0.03), r(-0.087, 0), 0)
        )
        bud(p, 1.2, 1.43, r(2, 6), group("Surf"), foam, n=6, k=4)
h.finish("Brackish Mimic")


def pose(name, t, p, key, beat):
    def a(i, j, k, l):
        return beat("Attack", i / 88, j / 88, k / 88, l / 88)

    charge = a(0, 23, 27, 44)
    sweep = a(23, 42, 42, 76)
    crash = a(32, 42, 43, 53)
    recoil = a(35, 47, 54, 79)
    hit = beat("Hit", 0, 0.27, 0.32, 0.96)
    sink = beat("Yield", 0.037, 0.884)
    crow = beat("Victory", 0.071, 0.396, 0.689, 0.987)
    run = float(name == "Move")
    wave = sin(p)
    shift = h.P(
        0.043 * wave * run + 0.093 * charge,
        -0.085 * charge - 0.226 * sweep - 0.13 * hit,
        -0.049
        + 0.013 * wave
        - 0.034 * run * cos(p) ** 2
        - 0.19 * charge
        - 0.131 * sweep
        - 0.097 * hit
        - 0.385 * sink,
    )
    key("Root", Q(), shift)
    key(
        "Back",
        Q(
            Z,
            0.05 * wave
            + 0.153 * run * cos(p)
            + 0.93 * charge
            - 1.21 * recoil
            + 0.382 * hit,
        )
        @ Q(
            X,
            0.057
            + 0.042 * wave
            + 0.311 * charge
            - 0.227 * sweep
            - 0.316 * crow
            - 0.17 * hit
            + 0.737 * sink,
        ),
    )
    key(
        "Head",
        Q(Z, 0.165 * wave - 0.57 * charge + 0.812 * recoil - 0.281 * hit)
        @ Q(
            X, -0.066 * wave - 0.18 * charge + 0.348 * sweep - 0.24 * crow + 0.25 * sink
        ),
    )
    key(
        "Jaw",
        Q(X, 0.09 * wave + 0.302 * charge + 0.631 * crash + 0.511 * crow + 0.234 * hit),
    )
    key(
        "Tide",
        Q(),
        Z
        * (
            0.019 * wave + 0.085 * charge - 0.071 * recoil + 0.062 * crow - 0.041 * sink
        ),
    )
    key(
        "Fork",
        Q(),
        h.P(-0.156 + 0.067 * wave + 0.156 * sweep, 0.117 * sweep, 0) - shift,
    )
    key(
        "Breaker",
        Q(),
        h.P(
            (-0.381 + 0.126 * wave) * (1 - sweep),
            (0.053 * wave) * (1 - sweep) + sweep * (2.38 - point.dot(F)),
            0,
        )
        - shift,
    )
    key("Surf")
    b = rig.pose.bones["Surf"]
    scale = 0.009 + 0.991 * crash + 0.317 * crow
    b.scale = (scale, scale, scale)
    b.keyframe_insert(
        "scale",
        frame=(
            round(t * 88)
            if name == "Attack"
            else round(t * dict(Idle=118, Move=44, Hit=24, Victory=96, Yield=74)[name])
        ),
    )
    for s in sides:
        stride = run * s * cos(p)
        key(
            f"Spur.{s}",
            Q(
                Z,
                s
                * (0.118 * sin(2 * p + s) + 0.55 * charge + 0.62 * crow - 0.51 * sink),
            ),
        )
        key(
            f"Shoulder.{s}",
            Q(
                X,
                0.061 * wave
                - 0.38 * stride
                - 0.672 * charge
                - 0.412 * sweep
                + 0.481 * sink
                - 0.12 * crow,
            )
            @ Q(
                Y,
                s
                * (
                    -0.103
                    - 0.067 * wave
                    - 0.551 * charge
                    - 1.266 * recoil
                    - 1.887 * crow
                    - 0.362 * hit
                ),
            ),
        )
        key(
            f"Elbow.{s}",
            Q(X, -0.061 - 0.1 * run - 0.98 * charge - 0.157 * hit - 0.611 * crow),
        )
        key(
            f"Palm.{s}",
            Q(Z, 0.196 * s * wave - 0.331 * charge + 0.261 * sweep)
            @ Q(X, -0.294 * hit + 0.281 * sink),
        )
        key(
            f"Fan.{s}",
            Q(
                X,
                -0.117
                - 0.14 * sin(p + s)
                - 0.84 * charge
                + 0.364 * recoil
                - 0.609 * hit
                - 0.414 * sink,
            ),
        )
        key(
            f"Skirt.{s}",
            Q(
                X,
                0.094 * sin(2 * p + s)
                - 0.166 * stride
                + 0.125 * charge
                - 0.192 * recoil
                + 0.329 * sink,
            ),
        )
        hip, knee, heel = legs[s]
        step = -0.194 * stride
        lift = 0.115 * run * max(0, s * sin(p)) ** 2
        target = heel + h.P(0, step, lift)
        top, lower, extra = h.solve(
            hip, knee, heel, hip + shift, target, F + s * 0.253 * X
        )
        key(f"Thigh.{s}", top, extra)
        key(f"Shin.{s}", top.inverted() @ lower)
        key(f"Foot.{s}", lower.inverted())
        key(f"Print.{s}", Q(), step * F - shift)


bake(rig, (118, 44, 88, 24, 96, 74), pose)
