"""Illa Rung, stair witness. Open the restored Afterward stage before running."""

import bpy, sys
from math import sin, cos, pi, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, V, Q, X, Y, Z
from portrait import material, portrait, finish
from measured import fit_face, paint, uv

folder = Path(bpy.data.filepath).parent
rig = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
# The stage has a solid mass behind the ladder and a second face within the hood.
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(name, base, parent):
    b = bones.get(name) or bones.new(name)
    b.head = base
    b.tail = base + Z * 0.038
    b.parent = bones[parent]


def rail(s, t):
    return V(
        (
            s * (0.056 + 0.074 * sin(pi * t) - 0.021 * t),
            -0.046 - 0.038 * cos(2 * pi * t) - 0.05 * t,
            1.275 + 0.497 * t,
        )
    )


joint("Spine", V((0, 0, 0.956)), "Root")
joint("Rail neck", V((0, -0.05, 1.298)), "Spine")
pivot = V((0.007, -0.12, 1.811))
joint("Head", pivot, "Rail neck")
for i in range(7):
    joint("Finger rung " + str(i), rail(-1, 0.82 - i * 0.105), "Rail neck")
joint("Purse", V((-0.15, -0.198, 1.23)), "Spine")
for s in (-1, 1):
    k = "." + str(s)
    joint("Spinal rail" + k, rail(s, 0), "Rail neck")
    joint("Arm" + k, V((s * 0.19, 0, 1.263)), "Spine")
    joint("Forearm" + k, V((s * 0.195, -0.18, 1.042)), "Arm" + k)
    joint("Hand" + k, V((s * 0.069, -0.296, 0.986)), "Forearm" + k)
    joint("Foot" + k, V((s * 0.088, s * 0.063, 0.11)), "Root")
    joint("Skirt" + k, V((s * 0.14, 0, 0.79)), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
front = paint("Winter foreground", folder / "march-concepts/illa_rung.webp")
rear = paint("Dunmire back", folder / "march-back-paintings/illa_rung-rear.webp")
gold = material("Rubbed bronze", (0.366, 0.178, 0.055))
dark = material("Damp hair", (0.062, 0.032, 0.021))
honey = material("Sunlit curl", (0.179, 0.107, 0.065))
flax = material("Thread", (0.239, 0.15, 0.081))
flesh = material("Raw umber", (0.224, 0.11, 0.084))
nail = material("Moon", (0.37, 0.222, 0.157))
leather = material("Oxhide", (0.065, 0.031, 0.017))


def sheet(name, fn, n, k, mat, dye):
    o = b.grid(name, fn, n, k, mat)
    uv(o, lambda i: dye(i % (n + 1) / n, (i // (n + 1)) / k))
    return o


def ball(c, x, y, z, mat):
    def fn(u, v):
        return c + sin(pi * v) * (x * sin(tau * u) - y * cos(tau * u)) - z * cos(pi * v)

    b.grid(mat.name, fn, 14, 9, mat)


def cord(name, fn, r, mat, n=22):
    b.tube(name, fn, lambda t: r, mat, n)


def buckle(c, w, h):
    cord(
        "Buckle",
        lambda t: c + X * w * sin(tau * t) + Z * h * cos(tau * t),
        0.004,
        gold,
        30,
    )
    cord("Pin", lambda t: c + X * w * (t - 0.04) - Y * 0.006, 0.0027, gold, 6)


for s in (-1, 1):
    k = "." + str(s)
    b.bone = "Foot" + k

    def last(u, v):
        z, r, d, l = [
            (0, 0.06, 0.137, 0.051),
            (0.021, 0.065, 0.143, 0.051),
            (0.052, 0.068, 0.151, 0.054),
            (0.073, 0.069, 0.139, 0.048),
            (0.09, 0.067, 0.101, 0.028),
            (0.125, 0.055, 0.064, 0),
            (0.15, 0.062, 0.072, 0),
            (0.25, 0.064, 0.063, 0),
            (0.48, 0.078, 0.084, 0),
        ][round(v * 8)]
        return V(
            (
                s * 0.088 + r * sin(tau * u) + 0.015 * sin(tau * u) ** 2,
                s * 0.063 - d * cos(tau * u) - l,
                z,
            )
        )

    sheet(
        "Worn boot",
        last,
        32,
        8,
        rear,
        lambda u, v: (0.514 + s * 0.032 + 0.018 * sin(tau * u), 0.029 + 0.078 * v),
    )
    for j in (1, 3, 5, 6):
        cord("Seam", lambda t: last(t, j / 8), 0.005, leather, 36)
    b.bone = "Root"
    # Broad A-line, longer at the back. Each hanging panel has its own torn edge.
    for layer in range(3):
        for back in (0, 1):

            def dress(u, v):
                a = pi * (-0.003 + 0.51 * u + 0.087 * layer) * (1 - 0.14 * layer)
                a = s * (a if not back else pi - a)
                a += 0.013 * sin(10 * v + u * 7)
                hem = (
                    0.116
                    + 0.033 * cos(12 * u)
                    + 0.018 * sin(66 * u)
                    + 0.009 * cos(117 * u)
                    + layer * 0.233
                    + 0.051 * (1 - back)
                )
                z = hem + v * (1.334 - hem)
                pleat = (
                    0.016 * cos(39 * a + 3 * v)
                    + 0.008 * sin(69 * a + v)
                    + 0.004 * sin(21 * v + 15 * a)
                )
                r = 0.379 - 0.161 * z + 0.026 * layer + pleat + 0.058 * z**9 / 14
                return V((r * sin(a), -0.69 * r * cos(a), z))

            def tint(u, v):
                x, y, z = dress(u, v)
                if back:
                    return 0.504 - 0.395 * x, 0.06 + 0.489 * z
                return (
                    0.484 + 0.36 * x if z < 0.74 else 0.482 + s * (0.068 + 0.027 * u)
                ), 0.067 + 0.446 * z + 0.013 * sin(8 * u)

            obj = sheet(
                "Winter panel",
                lambda u, v: dress(u if (s > 0) != back else 1 - u, v),
                51,
                39,
                rear if back else front,
                lambda u, v: tint(u if (s > 0) != back else 1 - u, v),
            )
            hemgroup = obj.vertex_groups.new(name="Skirt" + k)
            torso = obj.vertex_groups.new(name="Spine")
            for vert in obj.data.vertices:
                z = vert.co.z
                a = max(0, min(1, (0.84 - z) * 1.8))
                d = max(0, min(1, (z - 0.89) * 3))
                obj.vertex_groups["Root"].add([vert.index], 1 - a - d, "REPLACE")
                hemgroup.add([vert.index], a, "REPLACE")
                torso.add([vert.index], d, "REPLACE")
    # Bell sleeves, projecting cuffs and crossed wrists.
    b.bone = "Arm" + k
    ball(V((s * 0.172, -0.016, 1.264)), X * 0.086, Y * 0.101, Z * 0.082, leather)

    def wool(u, v):
        a = tau * u
        w = (0.078 + 0.017 * sin(a * 11 + 6 * v) + 0.027 * sin(pi * v)) * (
            1 - 0.79 * v**9
        )
        return V(
            (
                s * (0.19 - 0.036 * v**6) + w * sin(a),
                -0.177 + 0.179 * v - w * cos(a),
                0.977 + 0.351 * v + 0.014 * cos(7 * a) - 0.056 * s * sin(a) * v**4,
            )
        )

    sheet(
        "Claret wool",
        wool,
        42,
        23,
        rear,
        lambda u, v: (0.49 + s * 0.092 + 0.013 * sin(tau * u), 0.298 + 0.101 * v),
    )
    b.bone = "Forearm" + k

    def linen(u, v):
        a = tau * u
        w = 0.063 + 0.023 * (1 - v) + 0.006 * cos(9 * a + v)
        return V(
            (
                s * (0.067 + 0.14 * v) + w * sin(a),
                -0.301 + 0.126 * v - 0.45 * w * cos(a),
                0.982 + 0.058 * v + 0.95 * w * cos(a) + 0.013 * sin(5 * a),
            )
        )

    sheet(
        "Linen cuff",
        linen,
        48,
        18,
        front,
        lambda u, v: (0.47 + 0.019 * sin(tau * u), 0.465 + 0.104 * v),
    )
    for j in range(3):
        cord("Drawstring", lambda t: linen(t, 0.048 * j), 0.005, flax, 42)
    ball(V((s * 0.086, -0.293, 0.984)), X * 0.069, Y * 0.068, Z * 0.065, leather)
    b.bone = "Hand" + k
    c = V((s * 0.044, -0.312 + s * 0.014, 0.969 + s * 0.009))
    ball(c, X * 0.058, Y * 0.035, Z * 0.039, flesh)
    for j in range(5):

        def finger(t):
            return (
                c
                + X * s * (0.007 - 0.069 * t)
                + Y * (-0.022 - 0.014 * sin(pi * t))
                + Z * (0.032 - 0.014 * j - 0.036 * t + 0.014 * sin(pi * t))
            )

        b.tube("Clasp", finger, lambda t: 0.0095 - 0.003 * t, flesh, 12)
        ball(finger(0.92) - Y * 0.006, X * 0.009, Y * 0.002, Z * 0.005, nail)
b.bone = "Spine"
ball(V((0, 0, 1.204)), X * 0.181, Y * 0.144, Z * 0.202, leather)


def cowl(u, v):
    a = tau * u
    w = 0.245 - 0.086 * v + 0.018 * cos(4 * pi * v + 2 * a) + 0.014 * cos(13 * a)
    return V(
        (
            w * sin(a),
            -0.816 * w * cos(a) - 0.024,
            1.265 + 0.166 * v - 0.152 * max(0, cos(a)) ** 3 + 0.012 * cos(6 * a),
        )
    )


sheet(
    "Folded hood",
    cowl,
    96,
    22,
    rear,
    lambda u, v: (0.504 + 0.085 * sin(tau * u), 0.64 + 0.085 * v),
)
for j in range(2):
    cord("Rolled selvedge", lambda t: cowl(t, 0.98 - 0.11 * j), 0.009, leather, 86)
buckle(V((0.033, -0.237, 1.199)), 0.036, 0.028)
b.bone = "Purse"


def bag(u, v):
    a = tau * u
    return V(
        (
            -0.22 + (0.069 + 0.014 * sin(pi * v)) * sin(a),
            -0.21 - 0.055 * cos(a),
            0.744 + 0.193 * v + 0.008 * sin(6 * a),
        )
    )


sheet(
    "Medicine pouch",
    bag,
    42,
    16,
    rear,
    lambda u, v: (0.645 + 0.018 * sin(tau * u), 0.404 + 0.08 * v),
)
for i in range(3):
    cord("Stitch", lambda t: bag(0.037 + i * 0.097, t), 0.0026, flax)
for i in (-1, 1):
    cord(
        "Purse strap",
        lambda t: bag(0.25 * i, 1).lerp(V((-0.143, -0.173, 1.23)), t),
        0.011,
        leather,
    )
buckle(V((-0.21, -0.269, 0.887)), 0.016, 0.021)
# Two branches carry seven independently flexing rows, with the far tendons visible through the gaps.
for s in (-1, 1):
    b.bone = "Spinal rail." + str(s)

    def strut(u, v):
        a = u * tau
        r = 0.018 + 0.007 * cos(7 * pi * v) ** 6 + 0.003 * sin(7 * a + 12 * v)
        return rail(s, v) + r * (X * sin(a) - Y * cos(a))

    sheet(
        "Rail",
        strut,
        28,
        55,
        front,
        lambda u, v: (
            0.503 + s * (0.042 + 0.019 * sin(pi * v)) + 0.005 * sin(tau * u),
            0.721 + 0.161 * v,
        ),
    )
    for j in range(4):
        cord("Tendon", lambda t: strut(j * 0.25 + 0.09 * t, t), 0.0039, flesh, 36)
    for j in range(5):
        a = 0.254 + 0.113 * j
        b.tube(
            "Spur",
            lambda t: rail(s, a)
            + X * s * (0.015 + 0.043 * t)
            + Y * 0.042 * t
            + Z * (0.031 * t - 0.041 * t * t),
            lambda t: 0.011 * (1 - t),
            flax,
            11,
        )
for i in range(7):
    b.bone = "Finger rung " + str(i)
    v = 0.82 - i * 0.105
    for s in (-1, 1):
        root = rail(s, v)
        ball(root, X * 0.024, Y * 0.028, Z * 0.021, flesh)
        for j in (-1, 0, 1):

            def cross(t):
                return V(
                    (
                        root.x * (1 - t) - s * 0.007 * t,
                        root.y - 0.019 * sin(pi * t) + 0.008 * s * t,
                        root.z + 0.011 * j + 0.008 * sin(t * tau) + 0.004 * s * t,
                    )
                )

            b.tube(
                "Crossing digit",
                cross,
                lambda t: 0.008 - 0.003 * t + 0.0014 * sin(t * 3 * pi),
                flesh,
                15,
            )
            ball(cross(0.956) - Y * 0.005, X * 0.008, Y * 0.0025, Z * 0.004, nail)
b.bone = "Head"
local, right, fw, up, pts, skin = fit_face(
    folder, "illa_rung", rig, b, front, pivot, 0.078, 0.124, 1.85, False, 0.50, 0.00365
)


def crown(u, v):
    a = tau * u
    l = (2.65 - 1.21 * cos(a)) * (1 - v)
    return local(
        0.091 * sin(a) * sin(l), 0.098 * cos(a) * sin(l) - 0.021, 0.101 * cos(l)
    )


target = sheet(
    "Crown",
    crown,
    48,
    23,
    rear,
    lambda u, v: (0.517 + 0.035 * sin(tau * u), 0.909 + 0.052 * v),
)
ball(local(0, -0.087, -0.012), right * 0.059, fw * 0.059, up * 0.054, dark)
for i in range(27):
    a = tau * i / 27

    def coil(t):
        r = 0.067 - 0.063 * t
        l = a + 2 * t
        return local(r * cos(l), -0.11 - 0.048 * sin(t * pi * 0.53), r * sin(l) - 0.012)

    b.tube(
        "Pinned chignon",
        coil,
        lambda t: 0.003 + 0.005 * sin(t * pi),
        dark if i % 3 else honey,
        22,
    )
for i in range(14):

    def wave(t):
        a = t * 2.62 - 1.31
        return local(
            0.093 * sin(a),
            0.084 * cos(a) - 0.012,
            0.066 + 0.017 * sin(3 * a + i * 0.12) + 0.002 * i,
        )

    b.tube(
        "Fringe",
        wave,
        lambda t: 0.002 + 0.002 * sin(pi * t),
        dark if i % 4 else honey,
        22,
    )

for s in (-1, 1):
    for i in range(51):
        a = s * (0.33 + 0.056 * i)

        def curl(t):
            l = a + s * (0.86 * t + 0.11 * sin(17 * t + i))
            r = 0.025 + 0.075 * sin(t * 2.54) + 0.006 * cos(21 * t + 3 * i)
            return local(
                r * sin(l),
                r * cos(l) - 0.017,
                0.101 - 0.134 * t**1.46 + 0.009 * sin(12 * t + i),
            )

        b.tube(
            "Marcel wave",
            lambda t: curl(max(0, t)),
            lambda t: 0.0025 + 0.004 * sin(pi * t),
            dark if i % 4 else honey,
            26,
        )
    for i in range(15):
        a = s * (1.13 + i * 0.09)

        def tendril(t):
            l = a + 0.177 * sin(12 * t + i)
            r = 0.084 + 0.033 * t + 0.01 * sin(i + 19 * t)
            return local(
                sin(l) * r,
                cos(l) * r - 0.017,
                0.029 - 0.165 * t + 0.019 * sin(9 * t + i),
            )

        b.tube(
            "Loose curl",
            tendril,
            lambda t: 0.0032 * (1 - t * t),
            honey if i % 3 else dark,
            26,
        )
finish(target, rig, None)


def pose(name, t, p, key, beat):
    walk = name == "Move"
    step = sin(p) if walk else 0
    breathe = sin(p) if name == "Idle" else 0
    draw = beat("Attack", 0.03, 0.3, 0.32, 0.47)
    fall = beat("Attack", 0.315, 0.515, 0.57, 0.82)
    bounce = beat("Attack", 0.61, 0.8, 0.84, 1)
    hit = beat("Hit", 0, 0.21, 0.27, 0.94)
    toss = beat("Hit", 0.16, 0.35, 0.37, 0.74)
    high = beat("Victory", 0.07, 0.41)
    turn = beat("Victory", 0.24, 0.58, 0.68, 0.99)
    yield_ = beat("Yield", 0.03, 0.79)
    bow = beat("Yield", 0.31, 0.94)
    key(
        "Spine",
        Q(X, -0.21 * draw + 0.48 * fall - 0.095 * hit + 0.39 * yield_)
        @ Q(Z, 0.115 * step + 0.19 * draw - 0.2 * fall - 0.23 * turn),
        Z
        * (
            0.011 * breathe
            + 0.025 * draw
            - 0.034 * step**2
            - 0.052 * fall
            - 0.059 * yield_
        ),
    )
    key(
        "Rail neck",
        Q(
            X,
            -0.16 * draw
            + 0.57 * fall
            - 0.19 * bounce
            + 0.26 * toss
            - 0.11 * high
            + 0.55 * bow,
        )
        @ Q(Y, 0.127 * breathe - 0.157 * step + 0.21 * draw - 0.37 * hit + 0.23 * turn),
    )
    key(
        "Head",
        Q(Z, 0.28 * breathe - 0.61 * turn + 0.11 * step)
        @ Q(
            X,
            0.17 * draw
            - 0.81 * fall
            + 0.14 * bounce
            - 0.46 * hit
            - 0.21 * high
            + 0.29 * bow,
        ),
    )
    for i in range(7):
        lift = beat(
            "Attack",
            0.287 - 0.039 * i,
            0.43 - 0.035 * i,
            0.454 - 0.032 * i,
            0.59 - 0.027 * i,
        )
        ripple = beat(
            "Victory",
            0.42 - 0.056 * i,
            0.65 - 0.052 * i,
            0.72 - 0.05 * i,
            0.97 - 0.045 * i,
        )
        pulse = sin(3 * p + i * 0.79) if name == "Idle" else 0
        key(
            "Finger rung " + str(i),
            Q(X, 0.63 * lift + 0.18 * pulse + 0.42 * ripple + 0.4 * toss + 0.26 * bow)
            @ Q(Y, 0.032 * pulse + 0.034 * step),
            Y * (-0.016 * lift - 0.012 * ripple + 0.004 * pulse),
        )
    key(
        "Purse",
        Q(X, 0.26 * step - 0.26 * fall + 0.1 * draw + 0.12 * hit - 0.12 * yield_)
        @ Q(Y, 0.078 * breathe + 0.086 * turn),
    )
    for s in (-1, 1):
        k = "." + str(s)
        key(
            "Spinal rail" + k,
            Q(
                Y,
                s
                * (
                    0.011 * sin(p * 5)
                    if name == "Idle"
                    else 0.019 * draw - 0.013 * fall + 0.012 * step + 0.013 * toss
                ),
            ),
        )
        key(
            "Arm" + k,
            Q(Y, -s * (0.62 * draw + 0.52 * fall + 0.158 * hit + 0.284 * high))
            @ Q(
                X,
                -0.113 * draw
                - 0.91 * fall
                + 0.073 * step * s
                - 0.21 * high
                + 0.13 * yield_,
            ),
        )
        key(
            "Forearm" + k,
            Q(Z, -s * (0.54 * draw + 0.72 * fall + 0.28 * high))
            @ Q(X, -0.22 * draw + 0.33 * fall - 0.28 * hit),
        )
        key(
            "Hand" + k,
            Q(Z, -s * (0.31 * fall + 0.22 * high))
            @ Q(X, 0.18 * draw - 0.36 * fall + 0.24 * hit + 0.19 * bow),
        )
        key(
            "Foot" + k,
            Q(),
            Y * (s * 0.103 * step)
            + Z * (0.069 * max(0, s * cos(p)) ** 2 if walk else 0),
        )
        key(
            "Skirt" + k,
            Q(X, -s * 0.178 * step + 0.068 * fall - 0.046 * bounce + 0.045 * hit)
            @ Q(Y, -s * (0.023 * breathe + 0.06 * draw + 0.045 * turn)),
        )


bake(rig, (94, 36, 58, 18, 70, 46), pose)
