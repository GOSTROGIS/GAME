"""The Antlered Cairn • Graven March. Blender 4.3 -- model.glb."""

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
    "The Antlered Cairn", bpy.data.armatures.new("Migration of Stone")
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
rng = random.Random(153266)
rand = rng.uniform
root = 1.405 * Z
bones["Root"].head = root
bones["Root"].tail = root + 0.191 * Z
head = 1.021 * F + 1.729 * Z
joint("Head", head, head + 0.49 * F, "Root")
legs = {}
for s in sides:
    c = head + 0.392 * s * X + 0.324 * F + 0.366 * Z
    joint(f"Antler.{s}", c, c + 0.521 * Z, "Head")
    for f in sides:
        i = f"{s}.{f}"
        a = 0.514 * s * X + 0.863 * f * F + 1.371 * Z
        k = 0.765 * s * X + 0.693 * f * F + 0.817 * Z
        h = 0.791 * s * X + 1.11 * f * F + 0.245 * Z
        legs[i] = a, k, h, s, f
        joint("Leg." + i, a, k, "Root")
        joint("Shin." + i, k, h, "Leg." + i)
        joint("Foot." + i, h, h + 0.239 * F, "Shin." + i)
stones = []
for i in range(6):
    c = (
        0.586 * (-1) ** i * X
        + (0.318 + 0.493 * (i // 2)) * Y
        + (2.483 - 0.178 * (i // 2)) * Z
    )
    stones.append(c)
    joint(f"Scree.{i}", c, c + 0.141 * Z, "Root")
for s in sides:
    p = head + 0.243 * s * X + 0.637 * F
    joint(f"Plate.{s}", p, p - 0.396 * Z, "Head")

mesh.sculpt()
panel = mesh.front = paint(
    "Burial shale",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/cairn-beasts/antlered-cairn-v1.png",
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
dark = finish("Lignite", (0.027, 0.021, 0.017), 0.126, 0.789)
rim = finish("New fracture", (0.372, 0.324, 0.237), 0.161, 0.424)
golden = finish("Flint heart", (0.883, 0.143, 0.028), 0.043, 0.311, 1.007)
golden.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.883,
    0.143,
    0.028,
    1,
)


def rock(c, x, y, z, w, mat=panel, n=7):
    # A chipped prism with unequal shoulders, strongly faceted crown and stepped sides.
    phase = rand(0, tau)
    texture = (rand(174, 269), rand(352, 409))
    section = [
        (0.012, -1),
        (0.792, -0.836),
        (1, -0.302),
        (0.927, 0.41),
        (0.761, 0.789),
        (0.016, 1),
    ]

    def at(u, v):
        r, h = section[round(u * 5)]
        a = tau * v + phase + 0.183 * h
        t = r * (1 + 0.112 * sin(3 * a + h) + 0.063 * cos(2 * a - h))
        return (
            c + t * (x * cos(a) + y * sin(a)) + z * (h + 0.118 * t * sin(2 * a)),
            w,
            uv(texture[0] + 23 * t * cos(a), texture[1] + 26 * h + 9 * t * sin(a)),
        )

    grid(5, n, at, mat, x.cross(y).dot(z) < 0)


def splinter(a, b, r, w, m=panel, n=6):
    d = b - a
    u = d.orthogonal().normalized()
    v = d.normalized().cross(u)
    rock((a + b) / 2, u * r, v * r * 0.812, d * 0.552, w, m, n)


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


# Shale beard and flaring brows leave a recessed fire in the center.
rock(head + 0.264 * F, 0.593 * X, 0.574 * Y, 0.533 * Z, H, dark, 14)
core = head + 0.807 * F - 0.193 * Z
rock(core, 0.089 * X, 0.107 * Y, 0.164 * Z, H, golden)
for s in sides:
    for j in range(5):
        cheek = group(f"Plate.{s}") if j < 3 else H
        a = 0.271 * j + 0.203
        d = s * sin(a) * X + cos(a) * F
        q = head + 0.288 * F + 0.533 * d
        rock(
            q - 0.126 * Z,
            0.147 * d,
            0.158 * V((cos(a), s * sin(a), 0)),
            0.453 * Z + 0.109 * F + 0.066 * s * X,
            cheek,
        )
        rock(q + 0.223 * Z, 0.157 * d, 0.197 * X, 0.207 * Z + 0.176 * s * X, H)
        if j == 1:
            rock(
                q + 0.164 * d + 0.074 * Z,
                0.137 * X,
                0.054 * Y,
                0.032 * Z + 0.058 * X * s,
                cheek,
                golden,
            )
            splinter(q + 0.145 * Z + 0.213 * d, q + 0.327 * Z + 0.481 * s * X, 0.101, H)
    c = head + 0.392 * s * X + 0.324 * F + 0.366 * Z
    A = group(f"Antler.{s}")

    def fork(start, end, width, depth):
        d = end - start
        mid = start + 0.453 * d + 0.091 * depth * s * X + 0.081 * Y
        rock(start, width * 1.047 * X, width * 1.163 * Y, width * 1.37 * Z, A)
        splinter(start, mid, width, A)
        splinter(mid, end, width * 0.717, A)
        for j in range(3):
            u = rand(0.139, 0.876)
            q = start.lerp(mid, u)
            splinter(
                q,
                q + s * width * rand(1.08, 1.76) * X + width * 1.311 * Z,
                width * 0.412,
                A,
            )
        if depth:
            fork(
                end,
                end + 0.309 * s * X + 0.569 * Z + 0.083 * Y,
                width * 0.601,
                depth - 1,
            )
            fork(
                mid,
                mid - 0.237 * s * X + 0.507 * Z + 0.131 * F,
                width * 0.507,
                depth - 1,
            )
        else:
            arc(
                [end - 0.051 * Z, end + 0.129 * Z, end + 0.227 * Z + 0.081 * s * X],
                lambda t: width * 0.808 * (1 - t) + 0.002,
                A,
                rim,
                7,
                6,
            )
            arc(
                [mid, mid + 0.097 * Z - 0.083 * s * X, mid + 0.224 * Z - 0.142 * s * X],
                lambda t: width * 0.717 * (1 - t) + 0.002,
                A,
                panel,
                7,
                6,
                lambda t, v: uv(164 + 24 * v, 222 + 42 * t),
            )

    fork(c, c + 0.371 * s * X + 0.521 * Z, 0.167, 2)
    fork(c, c + 0.083 * s * X + 0.593 * Z + 0.311 * F, 0.116, 1)
# Lock two keystones across the heart until both plates shear apart.
for s in sides:
    w = group(f"Plate.{s}")
    p = head + 0.868 * F + 0.056 * s * X
    splinter(p + 0.134 * Z, p + 0.142 * F - 0.351 * Z, 0.083, w)
    splinter(
        p + 0.067 * Z + 0.134 * F, p + 0.172 * F - 0.428 * Z + 0.037 * s * X, 0.061, w
    )
    splinter(
        p + 0.083 * s * X - 0.031 * Z,
        p + 0.091 * F - 0.327 * Z + 0.124 * s * X,
        0.049,
        w,
    )
    for j in range(4):
        o = head + 0.467 * F + 0.194 * s * X + 0.391 * Z + 0.041 * j * Z
        splinter(
            o - 0.231 * s * X - 0.031 * Z, o + 0.211 * s * X - 0.117 * j * F, 0.092, H
        )

# Courses of shale with a high broken ridge and overhanging tail.
oval(root, 0.811 * X, 1.461 * Y, 0.622 * Z, dark, B, 22, 14)
for i in range(9):
    u = i / 8
    y = -1.116 + 2.423 * u
    h = 0.779 - 0.196 * u + 0.093 * sin(pi * u)
    r = 0.581 + 0.281 * sin(pi * u) - 0.113 * u
    for j in range(-6, 7):
        a = 0.309 * j + 0.061 * (i % 2)
        d = sin(a) * X + cos(a) * Z
        v = cos(a) * X - sin(a) * Z
        c = root + y * Y + sin(a) * r * X + h * cos(a) * Z
        rock(c, 0.183 * v, 0.311 * Y - 0.139 * d, 0.171 * d, B)
        if (i + j) % 3 == 0:
            splinter(c, c + 0.231 * d + 0.231 * Y, 0.107, B)
for i in range(-3, 4):
    q = root + 0.986 * Y + 0.119 * i * X
    splinter(q, q + (1.063 - 0.123 * abs(i)) * Y - 0.342 * Z + 0.038 * i * X, 0.217, B)
for i, c in enumerate(stones):
    w = group(f"Scree.{i}")
    rock(c, 0.158 * X, 0.172 * Y, 0.159 * Z, w)
    rock(c + 0.109 * Z, 0.067 * X, 0.073 * Y, 0.093 * Z, w, rim)
for i, (a, k, h, s, f) in legs.items():
    L = group("Leg." + i)
    S = group("Shin." + i)
    P = group("Foot." + i)
    for p, q, w, r in [(a, k, L, 0.354), (k, h, S, 0.254)]:
        splinter(p - 0.111 * (q - p), q + 0.091 * (q - p), r, w)
        for j in range(7):
            d = cos(tau * j / 7) * X + sin(tau * j / 7) * Y
            splinter(p + r * 0.651 * d, q + r * 0.493 * d, r * 0.429, w)
        rock(p, r * X, r * Y, r * Z, w)
    oval(h - 0.064 * Z, 0.269 * X, 0.331 * Y, 0.181 * Z, panel, P, 14, 8, uv(219, 388))
    for j in range(-2, 3):
        c = h + 0.113 * j * X + (0.313 - 0.027 * abs(j)) * F - 0.092 * Z
        rock(c, 0.084 * X, 0.197 * Y, 0.128 * Z, P)
        splinter(c + 0.047 * Z, c + 0.149 * F - 0.052 * Z, 0.061, P, rim)

mesh.finish("Migration of Stone")
counts = dict(Idle=129, Move=56, Attack=104, Hit=36, Victory=118, Yield=91)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 104, b / 104, c / 104, d / 104)

    walk = float(name == "Move")
    scent = beat("Idle", 0.084, 0.314, 0.513, 0.813)
    gather = cue(5, 28, 34, 55)
    drive = cue(42, 58, 64, 93)
    expose = cue(54, 69, 78, 99)
    recoil = beat("Hit", 0.039, 0.147, 0.257, 0.591)
    stagger = beat("Hit", 0.229, 0.453, 0.574, 0.961)
    triumph = beat("Victory", 0.081, 0.306, 0.617, 0.912)
    salute = beat("Victory", 0.269, 0.448, 0.528, 0.791)
    kneel = beat("Yield", 0.062, 0.713)
    fade = beat("Yield", 0.352, 0.959)
    shift = V(
        (
            0.014 * sin(p) + 0.059 * walk * cos(p) + 0.132 * recoil,
            0.021 * cos(p) + 0.136 * gather - 0.279 * drive + 0.066 * recoil,
            -0.016
            + 0.014 * sin(p)
            - 0.041 * walk
            - 0.034 * walk * cos(2 * p)
            + 0.057 * gather
            - 0.132 * drive
            - 0.066 * recoil
            + 0.065 * triumph
            - 0.397 * kneel,
        )
    )
    key("Root", Q(), shift)
    for i, (a, k, h, s, f) in legs.items():
        phase = p + pi * (s * f > 0) + 0.127 * f
        target = (
            h
            + walk * (0.294 * cos(phase) * Y + 0.211 * max(0, sin(phase)) ** 2 * Z)
            + 0.143 * kneel * s * X
        )
        u, v, slide = solve(a, k, h, a + shift, target, 0.556 * s * X + f * Y)
        key("Leg." + i, u, slide)
        key("Shin." + i, u.inverted() @ v)
        key("Foot." + i, v.inverted())
    key(
        "Head",
        Q(Z, 0.038 * sin(p) + 0.236 * scent - 0.264 * recoil + 0.264 * salute)
        @ Q(
            X,
            0.039 * cos(2 * p)
            + 0.092 * walk * sin(p)
            - 0.257 * gather
            + 0.417 * drive
            - 0.253 * expose
            - 0.162 * recoil
            + 0.205 * stagger
            - 0.285 * triumph
            + 0.358 * fade,
        ),
    )
    for s in sides:
        key(
            f"Antler.{s}",
            Q(
                Y,
                s
                * (
                    0.028 * sin(p + s)
                    + 0.087 * scent
                    - 0.068 * gather
                    + 0.123 * drive
                    - 0.094 * recoil
                    + 0.111 * stagger
                    + 0.117 * triumph
                    - 0.086 * fade
                ),
            ),
        )
        key(
            f"Plate.{s}",
            Q(
                Y,
                -s
                * (
                    0.013 * sin(p)
                    + 0.031 * scent
                    + 0.063 * gather
                    + 0.036 * drive
                    + 0.187 * expose
                    + 0.079 * recoil
                    + 0.053 * triumph
                    + 0.029 * fade
                ),
            ),
            s * X * (0.057 * drive + 0.153 * expose),
        )
    for i, c in enumerate(stones):
        s = (-1) ** i
        j = i // 2
        fly = cue(23 + 4 * j, 58, 62, 79 + 6 * j)
        orbit = c + V(
            (
                0.136 * sin(p + i)
                + s * (0.292 * walk + 0.326 * gather + 0.113 * recoil),
                0.264 * cos(p + i) - 0.091 * gather,
                0.139 * sin(2 * p + i) + 0.211 * triumph - 0.586 * fade,
            )
        )
        dest = V((s * 0.149, -2.383 + 0.294 * (j - 1), 0.223))
        pos = orbit.lerp(dest, fly) + sin(pi * fly) * (0.913 * s * X + 0.776 * Z)
        key(
            f"Scree.{i}",
            Q(
                Y,
                0.329 * sin(p + i) + 1.849 * fly * s + 0.438 * salute + 0.639 * recoil,
            ),
            pos - c - shift,
        )


bake(rig, tuple(counts.values()), pose)
