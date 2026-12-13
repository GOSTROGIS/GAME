"""Prism Larva. Blender 4.3.2 -- prism-larva-v7.png prism_larva/model.glb"""

import sys, bpy, random
from pathlib import Path
from math import cos, sin, tau, pi

sys.path.insert(0, str(Path(__file__).parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
from performance import X, Y, Z, V, Q, bake
import harbor_mesh as h
from harbor_mesh import joint, oval, grid, tube, path, material, group, mix, paint

rng = random.Random(271)
r = rng.uniform
h.front = paint("Ironwood pontil", Path(sys.argv[-2]).resolve())
h.R = X
F = h.F = -Y
bpy.ops.object.armature_add()
rig = h.rig = bpy.context.object
rig.name = "Glasswood"
bpy.ops.object.mode_set(mode="EDIT")
h.bones = rig.data.edit_bones
h.bones[0].name = "Root"
head = V((0, -1.19, 0.577))
h.root_at(Z * 0.51, head)
legs = {}


def center(i):
    return V(
        (
            0.077 * sin(i * 0.91),
            0.348 * (i - 3),
            0.682 + 0.135 * sin(pi * (i + 0.12) / 6.4),
        )
    )


centers = [center(i) for i in range(7)]
for i, c in enumerate(centers):
    tag = "Pane." + str(i)
    joint(tag, c, c + Z * 0.133, "Root")
    joint("Shadow." + str(i), c, c + Z * 0.066, tag)
    for side in [-1, 1]:
        a = c + X * 0.21 * side - Z * 0.158
        b = V((a.x + side * 0.276, c.y + 0.047 * (i - 3), 0.357 + 0.03 * sin(i)))
        foot = V(
            (
                a.x + side * (0.322 + 0.04 * cos(i)),
                c.y + 0.052 * (i - 3) - 0.144,
                0.0534,
            )
        )
        name = f"Tarsus.{i}.{side}"
        joint(name, a, b, "Root")
        joint(name + ".Shin", b, foot, name)
        joint(name + ".Tip", foot, foot + F * 0.103, name + ".Shin")
        legs[name] = (i, side, a, b, foot)
for s in (-1, 1):
    a = head + X * 0.111 * s
    joint(f"Jaw.{s}", a, a + F * 0.23, "Head")
h.sculpt()


def mat(name, rgb, metal=0.2, rough=0.38):
    m = material(name, rgb)
    m.metallic = metal
    m.roughness = rough
    return m


iron = mat("Cold sap", (0.032, 0.021, 0.015), 0.49)
brown = mat("Shellac", (0.087, 0.04, 0.021))
gold = mat("Gilded seam", (0.45, 0.217, 0.047), 0.68, 0.31)
ash = mat("Mineral barb", (0.44, 0.299, 0.131))
dark = mat("Prism shadow", (0.003, 0.001, 0.006), 0.1, 0.74)
light = mat("Prism glint", (0.86, 0.66, 0.39))


def ball(c, d, w, m, n=9):
    oval(c, X * d, Y * d, Z * d, m, w, n, 6)


def stroke(pts, d, w, m, n=10, k=6):
    tube(lambda t: path(pts, t), d, w, m, n, k)


colors = [
    (0.59, 0.019, 0.009),
    (0.043, 0.043, 0.047),
    (0.86, 0.252, 0.013),
    (0.81, 0.575, 0.015),
    (0.015, 0.42, 0.46),
    (0.023, 0.103, 0.602),
    (0.213, 0.029, 0.417),
]
# Each enamel well has a separate figure constrained to its two opposite faces.
for i, c in enumerate(centers):
    w = group("Pane." + str(i))
    sh = group("Shadow." + str(i))
    color = colors[i]
    glass = mat("Prism pane " + str(i), color, 0.29, 0.19)
    aura = mat("Prism bloom " + str(i), tuple(v * 0.55 for v in color), 0.1, 0.29)
    radius = 0.318 + 0.092 * sin(pi * (i + 0.06) / 6.21)

    def shell(u, a):
        d = (0.93 + 0.07 * sin(pi * u)) * (1 + 0.013 * sin(13 * a + 0.65 * i + u))
        return (
            c
            + Y * ((u - 0.5) * 0.37)
            + X * (radius * 0.89 * d * cos(a))
            + Z * radius * d * sin(a)
        )

    oval(c, X * radius * 0.79, Y * 0.271, Z * radius * 0.88, iron, w, 22, 16)
    grid(13, 58, lambda u, v: (shell(u, tau * v), w, (u, v)), glass, True)
    for u in [0.025, 0.97]:
        tube(lambda t: shell(u, t * tau), 0.024, w, iron, 56, 8)
        tube(
            lambda t: shell(u, t * tau) + 0.022 * (X * cos(t * tau) + Z * sin(t * tau)),
            0.005,
            w,
            gold,
            56,
            6,
        )
    for s in [-1, 1]:
        # Inset leaded medallions on both sides, with a gold outer lip.
        normal = s * X
        origin = c + normal * (0.886 * radius)
        oval(origin, normal * 0.022, Y * 0.143, Z * radius * 0.745, aura, w, 26, 17)
        for size, metal, diam in [(1, iron, 0.012), (0.933, gold, 0.004)]:
            tube(
                lambda t: origin
                + Y * 0.145 * size * cos(tau * t)
                + Z * radius * 0.751 * size * sin(tau * t)
                + normal * 0.009,
                diam,
                w,
                metal,
                46,
                6,
            )
        for j in range(16):
            t = j * tau / 16
            ball(
                origin
                + Y * 0.146 * cos(t)
                + Z * radius * 0.76 * sin(t)
                + normal * 0.022,
                0.008,
                w,
                gold,
                7,
            )
        shadow = origin + normal * 0.032
        oval(shadow + Z * 0.105, Y * 0.064, Z * 0.076, X * 0.011, dark, sh, 18, 12)
        stroke(
            [
                shadow + Z * 0.066,
                shadow - Y * 0.033 + Z * 0.018,
                shadow - Z * 0.079,
                shadow + Y * 0.043 - Z * 0.103,
                shadow + Y * 0.052 - Z * 0.049,
            ],
            lambda t: 0.046 * (1 - 0.83 * t),
            sh,
            dark,
            16,
            9,
        )
        for j in range(3):
            v = shadow + Z * (0.022 - 0.04 * j)
            stroke(
                [v, v + Y * 0.041 - Z * 0.019, v + Y * 0.066 + Z * 0.003],
                lambda t: 0.013 * (1 - 0.94 * t),
                sh,
                dark,
                6,
                5,
            )
        for j in range(2):
            pos = origin + normal * 0.038 + Z * (0.18 + j * 0.028) - Y * 0.04
            oval(pos, X * 0.002, Y * 0.009, Z * 0.016, light, w, 8, 5)
    for j in range(13):
        a = 0.4 + j * 0.193
        v = shell(0.92, a)
        d = X * cos(a) + Z * sin(a)
        ball(v + d * 0.02, 0.024, w, brown)
        tube(
            lambda t: v + d * (0.028 + 0.066 * t) + Y * (0.11 * t * t),
            lambda t: 0.021 * (1 - 0.95 * t),
            w,
            ash,
            6,
            5,
        )
    for j in range(46):
        a = r(0, tau)
        v = shell(r(0.12, 0.89), a)
        ball(v, r(0.002, 0.009), w, gold if j % 5 == 0 else aura, 6)
# Two tapered horns of old sap cap the fore and aft ends.
for i, d in [(0, F), (6, Y)]:
    c = centers[i] + d * 0.098
    w = group("Head" if not i else "Pane.6")

    def tip(t):
        return c + d * 0.383 * t - Z * (0.201 * t * t + 0.056 * t)

    def at(t, a):
        return tip(t) + (X * cos(a) + Z * sin(a)) * (
            0.27 * (1 - 0.965 * t**1.5) * (1 + 0.043 * cos(9 * a))
        )

    grid(
        22,
        48,
        lambda u, v: (at(u, tau * v), w, (0.15 + 0.11 * u, 0.31 + 0.31 * v)),
        h.front,
        i == 0,
    )
    for j in range(13):
        a = j * tau / 13
        tube(
            lambda t: at(t, a),
            lambda t: 0.013 * (1 - 0.81 * t),
            w,
            iron if j % 3 else gold,
            17,
            6,
        )
    for j in range(4):
        tube(lambda t: at(0.07 + 0.19 * j, tau * t), 0.011, w, brown, 31, 6)
for s in [-1, 1]:
    w = group("Head")
    for j in range(4):
        v = (
            head
            + F * (0.086 + 0.045 * j)
            + X * s * (0.223 - 0.035 * j)
            + Z * (0.034 - 0.02 * j)
        )
        ball(v, 0.039, w, iron)
        ball(v + X * 0.019 * s + F * 0.021, 0.024, w, gold)
        ball(v + X * 0.024 * s + F * 0.036 + Z * 0.009, 0.008, w, light)
    a = head + X * 0.118 * s - Z * 0.084
    stroke(
        [
            a,
            a + F * 0.194 + X * 0.113 * s - Z * 0.037,
            a + F * 0.352 + X * 0.086 * s - Z * 0.165,
            a + F * 0.428 - X * 0.044 * s - Z * 0.208,
        ],
        lambda t: 0.063 * (1 - 0.94 * t),
        group(f"Jaw.{s}"),
        brown,
        26,
        10,
    )
    stroke(
        [
            a + Z * 0.184,
            a + F * 0.139 + Z * 0.288 + X * s * 0.125,
            a + F * 0.316 + Z * 0.247 + X * s * 0.233,
            a + F * 0.429 + Z * 0.126 + X * s * 0.275,
        ],
        lambda t: 0.014 * (1 - 0.84 * t),
        w,
        gold,
        17,
    )
for name, (i, side, a, b, foot) in legs.items():
    for start, end, bone in [(a, b, name), (b, foot, name + ".Shin")]:
        w = group(bone)
        D = end - start
        ball(start, 0.071, w, iron)
        tube(
            lambda t: start + D * t,
            lambda t: 0.057 - 0.031 * t + 0.004 * sin(43 * t),
            w,
            brown,
            20,
            9,
        )
        for j in range(5):
            v = start + D * (0.23 + j * 0.145)
            tube(
                lambda t: v + D * 0.048 * t,
                0.056 - j * 0.005,
                w,
                gold if j == 0 else iron,
                3,
                8,
            )
            stroke(
                [v, v + X * 0.085 * side + Y * 0.029, v + X * 0.105 * side + Y * 0.063],
                lambda t: 0.017 * (1 - 0.91 * t),
                w,
                ash,
                5,
                5,
            )
    w = group(name + ".Tip")
    ball(foot, 0.053, w, iron)
    for j in [-1, 1]:
        stroke(
            [
                foot,
                foot + F * 0.057 + X * j * 0.025 - Z * 0.035,
                foot + F * 0.118 + X * j * 0.041 - Z * 0.049,
            ],
            lambda t: 0.025 * (1 - 0.88 * t),
            w,
            brown,
            10,
            7,
        )
h.finish("Prism Larva")


def pose(name, t, p, key, beat):
    strike = beat("Attack", 0.32, 0.5, 0.52, 0.83)
    coil = beat("Attack", 0, 0.27, 0.31, 0.48)
    win = beat("Victory", 0.08, 0.4, 0.69, 1)
    hit = beat("Hit", 0, 0.24, 0.28, 1)
    loss = beat("Yield", 0.06, 0.83)
    walk = float(name == "Move")
    shift = Z * (0.009 * sin(2 * p) - 0.08 * loss - 0.035 * hit) + F * (
        0.075 * strike - 0.03 * coil
    )
    key("Root", Q(), shift)

    def offset(i):
        f = 1 - i / 6
        return (
            F * (0.465 * strike - 0.11 * coil) * f**1.7
            + Z
            * (
                (0.069 * coil + 0.183 * win - 0.089 * loss - 0.061 * strike) * f
                + 0.02 * sin(p + i * 0.91)
            )
            + X * (0.029 * sin(p - 0.71 * i) + 0.11 * hit * f)
        )

    for i in range(7):
        key(f"Pane.{i}", Q(Y, 0.038 * sin(p - i * 0.53) + 0.14 * hit), offset(i))
        key(
            f"Shadow.{i}",
            Q(X, 0.19 * sin(p * (1 + i % 3) + i * 1.11) + 0.21 * coil - 0.2 * strike),
            Z * (0.023 * cos(2 * p + i) - 0.035 * loss),
        )
    key("Head", Q(X, 0.15 * hit + 0.119 * strike - 0.251 * win), offset(0))
    for s in [-1, 1]:
        key(
            f"Jaw.{s}",
            Q(Z, s * (0.068 * sin(p) + 0.49 * coil - 0.236 * strike + 0.165 * win)),
        )
    for tag, (i, s, a, b, foot) in legs.items():
        phase = p - i * 0.92 + (pi if s < 0 else 0)
        target = foot + walk * (
            F * 0.084 * sin(phase) + Z * 0.082 * max(0, cos(phase)) ** 2
        )
        q, v, e = h.solve(a, b, foot, a + shift, target, b - a)
        key(tag, q, e)
        key(tag + ".Shin", q.inverted() @ v)
        key(tag + ".Tip", v.inverted())


bake(rig, (96, 42, 84, 24, 84, 72), pose)
