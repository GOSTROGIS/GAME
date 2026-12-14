"""Cracked Acolyte • Hearthmere. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from measured import paint

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as mesh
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
    ink,
    umber,
    jet,
    gold,
    bronze,
    shine,
)

rig = mesh.rig = bpy.data.objects.new(
    "Cracked Acolyte", bpy.data.armatures.new("Seam Toll")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
bones.new("Root")
F = mesh.F = -Y
R = mesh.R = X
sides = (-1, 1)
rng = random.Random(154337)
rand = rng.uniform
root = 1.267 * Z
bones["Root"].head = root
bones["Root"].tail = root + 0.211 * Z
head = 1.974 * Z
joint("Head", head, head + 0.293 * Z, "Root")
arms = {}
legs = {}
weights = {}
for s in sides:
    a = 0.303 * s * X + 1.844 * Z
    k = 0.458 * s * X + 0.061 * F + 1.496 * Z
    h = 0.571 * s * X + 0.108 * F + 1.103 * Z
    arms[s] = a, k, h
    joint(f"Half.{s}", root + 0.084 * s * X, a, "Root")
    joint(f"Hood.{s}", head + 0.059 * s * X, head + 0.109 * s * X + 0.341 * Z, "Head")
    joint(f"Arm.{s}", a, k, f"Half.{s}")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h - 0.169 * Z, f"Forearm.{s}")
    c = h + 0.084 * s * X - 0.064 * Z
    weights[s] = c
    joint(f"Clapper.{s}", c, c - 0.394 * Z, f"Hand.{s}")
    a = 0.158 * s * X + 1.199 * Z
    k = 0.161 * s * X + 0.091 * F + 0.665 * Z
    h = 0.207 * s * X + 0.147 * Z
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, f"Half.{s}")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.139 * F, f"Shin.{s}")
heart = root + 0.213 * F + 0.491 * Z
joint("Toll", heart, heart - 0.263 * Z, "Root")
edge = V((0, -1.911, 0.051))
joint("Reunion", edge, edge + 0.149 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Belfry bronze",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/bell-revenants/cracked-acolyte-v2.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.512
shader.inputs["Specular IOR Level"].default_value = 0.277


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


B = group("Root")
H = group("Head")
ink = finish("Belfry soot", (0.025, 0.021, 0.017), 0.124, 0.782)
brass = finish("Old gilt", (0.386, 0.239, 0.079), 0.858, 0.317)
edgegold = finish("Gilt lip", (0.769, 0.522, 0.192), 0.817, 0.298)
green = finish("Pitted bronze", (0.091, 0.119, 0.091), 0.561, 0.531)
crack = finish("Toll light", (1, 0.403, 0.052), 0.061, 0.239, 4.319)
crack.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    1,
    0.403,
    0.052,
    1,
)


def bell(c, r, w):
    def cast(t, v):
        d, z = profile(
            [
                (0.067, 0.61),
                (0.416, 0.547),
                (0.632, 0.312),
                (0.684, -0.387),
                (0.916, -0.699),
                (1, -0.811),
                (0.913, -0.941),
                (0.517, -0.461),
                (0.312, 0.241),
                (0.027, 0.271),
            ],
            t,
        )
        return (
            c + r * (d * (cos(tau * v) * X + sin(tau * v) * Y) + z * Z),
            w,
            uv(125 + 23 * v, 485 + 23 * t),
        )

    grid(23, 24, cast, brass, True)
    ring(c - 0.839 * r * Z, 0.968 * r * X, 0.968 * r * Y, r * 0.076, w, edgegold)
    ring(c + 0.594 * r * Z, 0.231 * r * X, 0.286 * r * Z, r * 0.076, w, brass)
    arc([c, c - 1.027 * r * Z], r * 0.083, w, ink)
    bead(c - 1.043 * r * Z, 0.182 * r, w, edgegold)


def chain(a, b, w, n=13):
    for i in range(n):
        ring(
            a.lerp(b, i / n),
            0.007 * (X if i % 2 else Y),
            0.677 * (b - a) / n,
            0.003,
            w,
            brass,
            10,
            4,
        )


def uv(x, y):
    return (x / 480, 1 - y / 720)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


def stitch(fn, w, m, count, r=0.0011):
    for j in range(count):
        tube(
            lambda t: fn((j + 0.16 + 0.67 * t) / count),
            r,
            w((j + 0.5) / count) if callable(w) else w,
            m,
            2,
            4,
        )


def sampled(x, y, a, b):
    return lambda u, v: uv(x + a * v, y + b * u)


def textile(c, dx, dy, dz, w, sample, n=16, m=10):
    oval(c, dx, dy, dz, panel, w, n, m, uv(*sample))


def fault(z):
    return 0.032 * sin(z * 11.3) + 0.016 * sin(z * 21.31) + 0.006 * cos(z * 51.73)


for s in sides:
    # A thick return on each inner wall leaves daylight through the casting.
    for cap in [True, False]:
        w = group(f"Hood.{s}" if cap else f"Half.{s}")
        shape = (
            [
                (2.059, 0.213, 0.224, 0.069),
                (2.136, 0.191, 0.196, 0.056),
                (2.271, 0.152, 0.166, 0.047),
                (2.377, 0.097, 0.117, 0.041),
                (2.401, 0.059, 0.073, 0.031),
            ]
            if cap
            else [
                (1.178, 0.274, 0.206, 0.053),
                (1.388, 0.216, 0.166, 0.046),
                (1.609, 0.258, 0.199, 0.071),
                (1.871, 0.301, 0.184, 0.057),
                (1.96, 0.136, 0.139, 0.041),
                (2.149, 0.103, 0.131, 0.052),
            ]
        )

        def shell(t, v):
            z, x, y, g = profile(shape, t)
            d = sin(pi * v)
            a = fault(z) * cos(pi * v)
            return (
                (s * (g + (x - g) * d) + a * (1 - d)) * X + cos(pi * v) * y * F + z * Z
            )

        grid(
            47,
            26,
            lambda t, v: (
                shell(t, v),
                w,
                uv((208 if s < 0 else 301) + 16 * cos(tau * v), 202 + 127 * (1 - t)),
            ),
            panel,
            s < 0,
        )
        grid(
            47,
            7,
            lambda t, v: (shell(t, 0).lerp(shell(t, 1), v), w, uv(194, 263)),
            ink,
            s > 0,
        )
        for t in [0, 1]:
            grid(
                5,
                26,
                lambda u, v: (
                    shell(t, v).lerp(shell(t, 0).lerp(shell(t, 1), v), u),
                    w,
                    uv(192 + 26 * v, 229 + 31 * u),
                ),
                green,
                (s < 0) != (t == 0),
            )
        for a in [0, 1]:
            tube(lambda t: shell(t, a), 0.012, w, brass, 58, 7)
            tube(
                lambda t: shell(t, a) + 0.011 * (1 - 2 * a) * F, 0.006, w, crack, 56, 6
            )
        for t in [0.012, 0.051, 0.821]:
            tube(lambda v: shell(t, v), 0.014 if t < 0.03 else 0.008, w, brass, 33, 7)
            for j in range(9):
                bead(shell(t, (j + 0.5) / 9), 0.013, w, edgegold)
        for i in range(10):
            t = (i + 0.29) / 11
            for j in range(8):
                v = (j + 0.36 + 0.36 * (i % 2)) / 8
                o = shell(t, v)
                d = cos(pi * v) * F + sin(pi * v) * X * s
                oval(
                    o,
                    0.031 * d.cross(Z),
                    0.008 * d,
                    (0.029 if cap else 0.049) * Z,
                    green if (j + i) % 5 else panel,
                    w,
                    7,
                    5,
                    uv(214, 232),
                )
    for j in range(3):
        chain(
            head + 0.163 * s * X + 0.093 * Z + 0.047 * j * Y,
            arms[s][0] + 0.049 * Z + 0.047 * j * Y,
            group(f"Half.{s}"),
            8,
        )
chain(heart, heart - 0.212 * Z, group("Toll"), 11)
bell(heart - 0.243 * Z, 0.059, group("Toll"))

for s in sides:
    for lower, (a, k, h), names in [
        (True, legs[s], ("Thigh", "Shin")),
        (False, arms[s], ("Arm", "Forearm")),
    ]:
        for j, (p, q) in enumerate([(a, k), (k, h)]):
            w = group(names[j] + f".{s}")
            u = (q - p).normalized()
            v = u.cross(X).normalized()
            d = v.cross(u)
            r = (0.108 if lower else 0.082) * (0.866 if j else 1)

            def flute(t, y):
                z = cos(tau * y) * d + sin(tau * y) * v
                return p.lerp(q, t) + z * r * (
                    1 - 0.312 * sin(pi * t) + 0.164 * cos(3 * tau * y) ** 4
                )

            grid(
                19,
                25,
                lambda t, y: (
                    flute(t, y),
                    w,
                    uv(179 + 23 * cos(tau * y), 272 + 97 * t),
                ),
                panel,
            )
            for t in [0.046, 0.119, 0.803, 0.94]:
                tube(lambda y: flute(t, y), 0.011, w, brass, 24, 6)
            for y in [0.081, 0.273, 0.511, 0.752]:
                tube(lambda t: flute(t, y), 0.006, w, brass, 23, 5)
            if lower:
                tube(
                    lambda t: flute(t, 0.25 + s * 0.097 + 0.021 * sin(11 * t))
                    + 0.011 * F,
                    0.007,
                    w,
                    crack,
                    31,
                    6,
                )
            oval(p, r * 1.093 * X, r * 1.143 * F, r * 1.18 * Z, green, w, 16, 10)
            ring(p + 0.081 * s * X, r * 0.705 * Y, r * 0.705 * Z, 0.014, w, brass)
            bead(p + 0.098 * s * X, 0.027, w, edgegold)
    a, k, h = legs[s]
    w = group(f"Foot.{s}")
    oval(
        h - 0.056 * Z + 0.097 * F,
        0.109 * X,
        0.239 * Y,
        0.091 * Z,
        panel,
        w,
        22,
        12,
        uv(151, 607),
    )
    ring(h - 0.076 * Z + 0.083 * F, 0.114 * X, 0.244 * Y, 0.012, w, brass)
    arc(
        [
            h + 0.041 * Z,
            h + 0.109 * F + 0.029 * Z,
            h + 0.277 * F - 0.014 * Z,
            h + 0.354 * F - 0.093 * Z,
        ],
        0.009,
        w,
        edgegold,
    )
    bead(h + 0.354 * F - 0.093 * Z, 0.018, w, brass)
    a, k, h = arms[s]
    w = group(f"Hand.{s}")
    oval(h - 0.034 * Z, 0.079 * X, 0.059 * Y, 0.097 * Z, green, w)
    for j in range(5):
        q = h - 0.062 * Z + s * (j - 2) * 0.028 * X
        for i in range(3 if j else 2):
            r = q - 0.053 * Z - (0.016 * i) * F
            arc([q, r], lambda t: 0.014 - 0.002 * t, w, brass, 7, 7)
            bead(q, 0.018, w, green)
            q = r
        bead(q, 0.012, w, brass)
    c = weights[s]
    w = group(f"Clapper.{s}")
    chain(c, c - 0.351 * Z, w, 16)
    bell(c - 0.399 * Z, 0.069, w)
R = group("Reunion")
for j in range(3):
    r = 0.277 + 0.081 * j
    ring(edge, r * X, r * Y, 0.009, R, crack, 39, 6)
for s in sides:
    arc(
        [
            edge + 0.401 * s * X,
            edge + 0.171 * s * X + 0.179 * Z,
            edge + 0.111 * s * X + 0.41 * Z,
            edge + 0.561 * Z,
        ],
        lambda t: 0.019 * (1 - 0.927 * t),
        R,
        crack,
        17,
        6,
    )

mesh.finish("Seam Toll")
counts = dict(Idle=119, Move=54, Attack=94, Hit=29, Victory=111, Yield=85)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    walk = float(name == "Move")
    listen = beat("Idle", 0.094, 0.326, 0.563, 0.872)
    divide = cue(5, 29, 37, 51)
    close = cue(39, 51, 56, 78)
    echo = cue(52, 66, 71, 89)
    struck = beat("Hit", 0.027, 0.144, 0.247, 0.619)
    check = beat("Hit", 0.263, 0.468, 0.612, 0.921)
    triumph = beat("Victory", 0.051, 0.273, 0.687, 0.929)
    peal = beat("Victory", 0.196, 0.437, 0.542, 0.737)
    bow = beat("Yield", 0.036, 0.729)
    sink = beat("Yield", 0.337, 0.948)
    shift = V(
        (
            0.016 * sin(p) + 0.039 * walk * cos(p) - 0.081 * struck,
            0.012 * cos(p)
            + 0.063 * divide
            - 0.183 * close
            + 0.086 * struck
            - 0.073 * sink,
            -0.026
            + 0.015 * sin(2 * p)
            - 0.031 * walk
            - 0.022 * walk * cos(2 * p)
            - 0.039 * divide
            - 0.099 * close
            - 0.073 * struck
            + 0.022 * triumph
            - 0.216 * bow,
        )
    )
    key("Root", Q(), shift)
    look = Q(Z, 0.067 * sin(p) + 0.163 * listen + 0.161 * struck - 0.147 * triumph) @ Q(
        X,
        0.027 * cos(2 * p)
        - 0.096 * divide
        + 0.086 * close
        - 0.041 * check
        + 0.137 * sink,
    )
    key("Head", look)
    key(
        "Toll",
        Q(
            X,
            0.136 * cos(p)
            + 0.273 * walk * sin(2 * p)
            + 0.319 * divide
            - 0.509 * close
            + 0.336 * echo
            + 0.281 * struck
            + 0.413 * peal
            - 0.261 * bow,
        ),
    )
    for s in sides:
        phase = p + pi * (s > 0)
        distance = (
            0.019
            + 0.011 * sin(p)
            + 0.043 * walk * sin(phase)
            + 0.316 * divide
            - 0.021 * close
            + 0.081 * echo
            + 0.113 * struck
            + 0.146 * triumph
            - 0.016 * bow
        )
        separate = (
            s * distance * X
            + 0.064 * walk * cos(phase) * F
            + 0.026 * walk * sin(phase) * Z
        )
        turn = Q(
            Y,
            s
            * (
                0.019 * sin(p)
                + 0.162 * divide
                - 0.021 * close
                + 0.064 * struck
                + 0.079 * triumph
            ),
        ) @ Q(
            X,
            0.031 * walk * cos(phase)
            - 0.021 * listen
            + 0.061 * close
            - 0.169 * struck
            + 0.164 * sink,
        )
        key(f"Half.{s}", turn, separate)
        key(f"Hood.{s}", turn, look.inverted() @ (separate + 0.72 * (turn @ Z - Z)))
        a, k, h = legs[s]
        pivot = root + 0.084 * s * X
        start = pivot + shift + separate + turn @ (a - pivot)
        target = (
            h
            + walk * (0.198 * cos(phase) * Y + 0.148 * max(0, sin(phase)) ** 2 * Z)
            + 0.043 * bow * s * X
        )
        u, v, slide = solve(a, k, h, start, target, F + 0.169 * s * X)
        key(f"Thigh.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Shin.{s}", u.inverted() @ v)
        key(f"Foot.{s}", v.inverted())
        key(
            f"Arm.{s}",
            Q(
                Y,
                -s
                * (
                    0.076
                    + 0.029 * cos(p)
                    + 0.217 * divide
                    - 0.102 * close
                    + 0.161 * struck
                    + 0.424 * triumph
                ),
            )
            @ Q(
                X,
                0.223 * walk * cos(phase)
                + 0.286 * divide
                - 0.643 * close
                + 0.166 * echo
                + 0.249 * struck
                - 0.473 * peal
                - 0.291 * bow,
            ),
        )
        key(
            f"Forearm.{s}",
            Q(
                X,
                -0.091
                - 0.044 * sin(p)
                - 0.249 * listen
                - 0.441 * divide
                - 0.293 * close
                - 0.365 * check
                - 0.421 * triumph
                + 0.062 * sink,
            ),
        )
        key(
            f"Hand.{s}",
            Q(
                Y,
                0.127 * s * cos(2 * p)
                + s
                * (
                    0.316 * divide
                    - 0.303 * close
                    + 0.619 * struck
                    - 0.551 * peal
                    + 0.173 * bow
                ),
            ),
        )
        key(
            f"Clapper.{s}",
            Q(
                Y,
                -s
                * (
                    0.067
                    + 0.057 * sin(2 * p)
                    + 0.112 * walk * cos(p)
                    + 0.156 * divide
                    - 0.163 * close
                    + 0.179 * echo
                    + 0.196 * struck
                    - 0.097 * triumph
                ),
            )
            @ Q(
                X,
                0.151 * cos(p)
                + 0.216 * walk * sin(phase)
                + 0.271 * divide
                - 0.596 * close
                + 0.313 * echo
                + 0.341 * struck
                + 0.241 * peal
                + 0.187 * bow,
            ),
        )
    key("Reunion", Q(Z, 0.079 * sin(p)), -shift)
    b = rig.pose.bones["Reunion"]
    b.scale = (0.002 + 0.998 * cue(43, 51, 54, 65),) * 3
    b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
