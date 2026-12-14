"""Gutter Double • Counterflow Crawl. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
import numpy as np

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
    "Gutter Double", bpy.data.armatures.new("Black Sluice")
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
rng = random.Random(1935)
rand = rng.uniform
ledger = V((0, 0, 2.36))
hips = V((0, 0, 1.388))
chest = V((0, -0.08, 0.845))
head = V((0, -0.147, 0.619))
bones["Root"].head = ledger
bones["Root"].tail = ledger - 0.319 * Z
joint("Hips", hips, chest, "Root")
joint("Chest", chest, chest - 0.13 * Z, "Hips")
joint("Neck", chest - 0.084 * Z, head, "Chest")
joint("Head", head, head - 0.249 * Z, "Neck")
joint("Halo", chest + Z * 0.181 + 0.181 * F, chest + Z * 0.181 + 0.277 * F, "Chest")
arms = {}
legs = {}
for s in sides:
    a = V((s * 0.141, -s * 0.033, 1.426))
    k = V((s * 0.181, 0.293 * s, 1.893))
    h = V((s * 0.231, 0.109 * s, 2.36 - s * 0.031))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Hips")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.188 * F, f"Shin.{s}")
    a = V((s * 0.242, -0.088, 0.774))
    k = V((s * 0.461, -0.178, 0.881))
    h = V((s * 0.696, 0.054 if s > 0 else -0.462, 0.576))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Elbow.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + V((s * 0.086, -0.061, -0.155)), f"Elbow.{s}")
    p = hips + s * 0.118 * X
    joint(f"Tendril.{s}", p, p + s * 0.407 * X, "Hips")
    p = ledger + s * 0.327 * X
    joint(f"Current.{s}", p, p + s * 0.397 * X, "Root")
for j in range(7):
    p = ledger + V(
        (-0.804 + 0.261 * j, rand(-0.116, 0.145), -1.972 + rand(-0.126, 0.17))
    )
    joint(f"Drop.{j}", p, p + 0.181 * Z, "Root")

mesh.sculpt()


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


# Bake dye, seams and patina into portable textures so the exported
# player keeps them in the Yard without any procedural shaders.
black = mesh.front = finish("Gutter pitch", (0.017, 0.023, 0.029), 0.42, 0.249)
silver = finish("Rain silver", (0.282, 0.351, 0.402), 0.778, 0.215)
teal = finish("Scummed oil", (0.039, 0.086, 0.099), 0.491, 0.39)
water = finish("Drain water", (0.082, 0.176, 0.226), 0.422, 0.311)
void = finish("Mouth of air", (0.003, 0.004, 0.006), 0.12, 0.202)
film = finish("Basin film", (0.138, 0.186, 0.209), 0.339, 0.212)
film.use_nodes = True
film.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.349
film.blend_method = "BLEND"
dark = finish("Bottle glass", (0.02, 0.037, 0.043), 0.529, 0.321)
brass = finish("Stale rim", (0.121, 0.073, 0.041), 0.535, 0.347)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


def skin(fn, w, m, n=20, k=25, rev=False):
    grid(n, k, lambda t, v: (fn(t, v), w, (t, v)), m, rev)


def wet(pathfn, r, w, n=21):
    tube(pathfn, r, w, black, n, 13)
    for j in range(4):
        a = j * pi * 0.5

        def strand(t):
            theta = a + 1.28 * t + 0.433 * sin(t * 9 + j)
            return pathfn(t) + 0.937 * r(t) * V(
                (cos(theta), sin(theta), 0.13 * sin(6 * t))
            )

        tube(
            strand,
            lambda t: 0.014 * sin(t * pi) + 0.003,
            w,
            dark if j % 2 else teal,
            n,
            7,
        )


def spill(points, r, w, m=dark):
    arc(points, lambda t: r * (1 - 0.919 * t), w, m, 21, 7)


def bubble(c, r, w, m=water):
    oval(c, X * r, Y * r, Z * r * 1.319, m, w, 9, 7)
    bubble_top = 0.51 * Z * r - 0.816 * Y * r
    bead(c + bubble_top, r * 0.231, w, silver)


def spine(t, v):
    r = mesh.smooth([0.127, 0.262, 0.198, 0.182, 0.138, 0.179, 0.092], t * 6)
    a = tau * v + 0.146 * sin(13 * t)
    y = -0.118 + 0.173 * t - 0.073 * sin(t * 6)
    return V(
        (sin(a) * r, y - (r * 0.763 + 0.021 * sin(22 * t)) * cos(a), 0.672 + 0.842 * t)
    )


def spinal(t):
    return mix("Chest", "Hips", ease((t - 0.147) / 0.691))


grid(49, 51, lambda t, v: (spine(t, v), spinal(t), (t, v)), black)
oval(hips, 0.191 * X, 0.149 * Y, 0.139 * Z, black, group("Hips"), 29, 21)
oval(
    chest + V((0, -0.09, -0.042)),
    0.237 * X,
    0.214 * Y,
    0.178 * Z,
    dark,
    group("Chest"),
    27,
    19,
)
for j in range(26):
    a = j / 26
    tube(
        lambda t: spine(t, a + 0.031 * cos(t * 11 + j)),
        lambda t: (0.011 + 0.009 * sin(9 * t + j)) * (0.321 + 0.641 * sin(pi * t)),
        spinal,
        teal if j % 3 == 0 else dark,
        41,
        7,
    )
for s in sides:
    n = f"Arm.{s}"
    a, k, h = arms[s]
    upper = group(n)
    # Sloping shoulder runs into the first knot of the elbow.
    oval(a, 0.121 * X, 0.117 * Y, 0.113 * Z, black, upper, 24, 18)
    path_arm = [
        a,
        a.lerp(k, 0.414) + Z * 0.024,
        k,
        k.lerp(h, 0.271) + Z * 0.037,
        k.lerp(h, 0.723),
        h,
    ]

    def muscle(t):
        return mesh.smooth([0.087, 0.078, 0.061, 0.068, 0.047, 0.036], t * 5)

    def elbow(t):
        return mix(n, f"Elbow.{s}", ease((t - 0.321) / 0.147))

    wet(lambda t: path(path_arm, t), muscle, elbow, 31)
    oval(k, 0.071 * X, 0.065 * Y, 0.071 * Z, dark, elbow(0.402), 18, 12)
    w = group(f"Hand.{s}")
    c = h + V((0.038 * s, -0.052, -0.069))
    oval(c, 0.079 * X, 0.046 * Y, 0.091 * Z, black, w, 19, 15)
    # Webbed fingers taper to separate drops with a single highlight each.
    for j in range(5):
        u = j - 2
        q = c + s * X * u * 0.029
        p = q + V(((0.043 + 0.031 * u) * s, -0.047 + 0.009 * u, -0.088 + 0.009 * u * u))
        tip = p + V((s * (0.021 + 0.019 * u), -0.066, -0.087 + 0.008 * u * u))
        arc([q, p, tip], lambda t: 0.023 - 0.012 * t, w, dark, 16, 8)
        bubble(p, 0.019, w, black)
        bubble(tip, 0.012, w)
        if j == 0:
            continue

        def fingers(t, v):
            return c + V(
                (
                    s * (0.029 * (u - v) + (0.043 + 0.031 * (u - v)) * t),
                    (-0.044 + 0.007 * (u - v)) * t,
                    -(0.102 - 0.008 * (u - v) ** 2) * t,
                )
            )

        skin(fingers, w, film, 7, 6)
    for j in range(4):
        q = k.lerp(h, 0.229 * j)
        spill(
            [q, q + Z * 0.142, q + Z * (0.191 + 0.081 * j) + 0.041 * s * X],
            0.014,
            elbow(0.423 + 0.126 * j),
            teal,
        )
    a, k, h = legs[s]

    def knee(t):
        return mix(f"Thigh.{s}", f"Shin.{s}", ease((t - 0.411) / 0.181))

    pts = [a, a.lerp(k, 0.433) - 0.023 * Y, k, k.lerp(h, 0.408) + 0.032 * Y, h]
    wet(
        lambda t: path(pts, t),
        lambda t: mesh.smooth([0.091, 0.102, 0.066, 0.081, 0.043], 4 * t),
        knee,
        37,
    )
    w = group(f"Foot.{s}")
    oval(h - 0.019 * Z, 0.063 * X, 0.107 * Y, 0.057 * Z, black, w, 19, 13)
    for i in range(7):
        a = tau * i / 7
        d = X * sin(a) + Y * cos(a)
        spill(
            [h - 0.259 * Z + 0.061 * d, h - 0.06 * Z + 0.059 * d, h + 0.196 * d],
            0.022,
            w,
        )
    w = group(f"Tendril.{s}")
    p = hips + X * 0.117 * s
    for i in range(4):
        a = [
            p,
            p + V((0.161 * s, 0.034, 0.154)),
            p + V((s * (0.289 + 0.017 * i), 0.066 * sin(i), 0.107 - 0.079 * i)),
            p + V((s * 0.359, 0.013, 0.198 + 0.09 * i)),
        ]
        spill(a, 0.029, w, teal if i == 1 else dark)
        for j in range(6):
            bubble(
                path(a, rand(0.07, 0.901))
                + V((rand(-0.021, 0.021), rand(-0.041, 0.041), rand(-0.032, 0.032))),
                rand(0.006, 0.016),
                w,
            )

nape = group("Neck")
w = group("Head")
oval(head + Z * 0.061, 0.106 * X, 0.122 * Y, 0.144 * Z, black, nape, 23, 13)
# The head has no human eyes. A scalloped pitch shell is eaten away at the front.
c = head + V((0, -0.079, -0.137))


def mask(t, v):
    a = (v - 0.5) * 5.052
    u = pi * (0.014 + t * 0.97)
    d = sin(u)
    return c + V((0.127 * d * sin(a), 0.164 * d * cos(a), 0.182 * cos(u)))


skin(mask, w, black, 33, 55)
oval(c, 0.099 * X, 0.092 * Y, 0.161 * Z, void, w, 23, 21)
for j in range(21):
    v = j / 20
    tube(
        lambda t: mask(t, v),
        lambda t: 0.003 + 0.007 * sin(pi * t) * (0.86 + 0.14 * sin(24 * t + j)),
        w,
        silver if j in [0, 20] else dark,
        29,
        7,
    )
for s in sides:
    me = mask(0.381, 0.038 if s < 0 else 0.962)
    arc(
        [
            me,
            c + V((s * 0.045, -0.112, 0.012)),
            c + V((s * 0.041, -0.073, -0.108)),
            mask(0.871, 0.042 if s < 0 else 0.958),
        ],
        0.009,
        w,
        teal,
        17,
    )
    bubble(me, 0.023, w)
    for j in range(4):
        q = mask(0.633 + 0.05 * j, 0 if s < 0 else 1)
        spill([q, q + Z * 0.011, q + 0.032 * X * (-s) + Z * 0.051], 0.009, w)
bubble(c - 0.194 * Z, 0.024, w)
# The dark hole in the stomach is a whirlpool turning independently of the chest.
w = group("Halo")
c = chest + Z * 0.181 + 0.229 * F
oval(c, 0.139 * X, 0.042 * Y, 0.155 * Z, void, w, 23, 15)
for j in range(6):
    r = 0.043 + 0.018 * j
    ring(
        c + F * (0.024 + 0.021 * sin(j * 0.782)),
        X * r,
        Z * r,
        0.008,
        w,
        silver if j in [2, 5] else teal,
        37,
    )
for j in range(13):
    a = tau * j / 13
    q = Z * cos(a) + X * sin(a)
    p = X * cos(a) - Z * sin(a)
    spill(
        [
            c + 0.129 * q,
            c + 0.101 * q + 0.051 * F + 0.011 * p,
            c + 0.051 * q + 0.049 * F + 0.038 * p,
        ],
        0.007,
        w,
        black,
    )
    bubble(c + 0.151 * q, rand(0.005, 0.012), w)
for j in range(8):
    q = chest + V((0.054 * sin(j * pi / 4), 0.174, 0.23 + 0.054 * cos(j * pi / 4)))
    bubble(q, 0.019, group("Chest"))

# The gutter slopes down to the right while the six wave crests climb to the left.
root = group("Root")


def rail(t, v):
    x = (2 * t - 1) * 1.042
    y = (v - 0.5) * 0.497 * (1 - 0.778 * (2 * t - 1) ** 4)
    return ledger + V(
        (
            x,
            y,
            -0.134 * x
            + 0.027 * sin(t * 19 + v * 0.41) * sin(t * pi)
            + 0.043 * (v - 0.5) ** 2,
        )
    )


skin(rail, root, film, 63, 17)
for v in (0, 0.182, 0.5, 0.813, 1):
    tube(
        lambda t: rail(t, v),
        0.006 if v != 0.5 else 0.019,
        root,
        silver if v in (0, 1) else black,
        47,
    )
tube(
    lambda t: rail(t, 0.5) + 0.021 * V((0, cos(88 * pi * t), sin(88 * pi * t))),
    0.005,
    root,
    brass,
    337,
    5,
)
for s in sides:
    q = legs[s][2]
    for j in range(3):
        c = q + Z * (0.022 + j * 0.009)
        ring(
            c,
            X * (0.097 + j * 0.042),
            Y * (0.087 + j * 0.03),
            0.009,
            root,
            silver if j == 2 else water,
            37,
        )
    for j in range(7):
        a = tau * j / 7
        d = X * cos(a) + Y * sin(a)
        spill(
            [q + 0.171 * d, q + 0.118 * d + 0.012 * Z, q + 0.099 * d + 0.121 * Z],
            0.011,
            root,
        )
    w = group(f"Current.{s}")
    for j in range(3):
        c = rail(0.5 + s * (0.071 + 0.154 * j), 0.5)
        arc(
            [
                c + X * 0.159,
                c + 0.041 * X + 0.014 * Z,
                c + 0.071 * Z,
                c - 0.052 * X + 0.031 * Z,
                c - 0.097 * X,
            ],
            0.008,
            w,
            silver,
            19,
        )
        bubble(c + Z * 0.081, 0.011, w)
# Beads travel from the lower tip to the gutter in a staggered cycle.
for j in range(7):
    w = group(f"Drop.{j}")
    c = V(rig.data.bones[f"Drop.{j}"].head_local)
    for i in range(4):
        q = c + Z * i * 0.063
        bubble(q, 0.017 - i * 0.003, w)
for j in range(5):
    p = rail(0.077 + j * 0.2, 0.578)
    q = p - Z * (0.366 + 0.213 * j)
    spill([p, p.lerp(q, 0.31), q], 0.009, root)
    bubble(q, 0.017, root)

mesh.finish("The wrong way up")
counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    move = float(name == "Move")
    draw = cue(2, 21, 26, 43)
    open_hand = cue(17, 30, 34, 49)
    reach = cue(33, 50, 50.01, 69)
    drag = cue(52, 67, 73, 94)
    pulse = cue(1, 27, 57, 81)
    hit = beat("Hit", 0.011, 0.206, 0.29, 0.831)
    sink = beat("Hit", 0.197, 0.463, 0.589, 1)
    arch = beat("Victory", 0.021, 0.311, 0.637, 0.967)
    claim = beat("Victory", 0.293, 0.556, 0.713, 1)
    ebb = beat("Yield", 0.037, 0.849)
    darken = beat("Yield", 0.381, 0.962)
    sway = sin(p)
    shift = V(
        (
            0.015 * sway
            + 0.078 * move * cos(p)
            + 0.066 * draw
            - 0.049 * reach
            + 0.087 * hit,
            0.028 * cos(p)
            + 0.103 * move * sin(2 * p)
            + 0.158 * draw
            - 0.258 * reach
            + 0.088 * drag
            + 0.217 * hit
            - 0.125 * arch,
            0.076
            + 0.021 * sin(2 * p)
            + 0.114 * move * sin(p) ** 2
            + 0.129 * draw
            + 0.097 * reach
            + 0.199 * hit
            + 0.215 * arch
            + 0.067 * ebb,
        )
    )
    turn = Q(
        X,
        -0.053 * cos(p)
        + 0.119 * move * sin(p)
        + 0.261 * draw
        - 0.612 * reach
        + 0.163 * drag
        + 0.331 * hit
        - 0.182 * sink
        - 0.319 * arch
        + 0.174 * claim
        - 0.164 * ebb,
    ) @ Q(
        Y,
        -0.053 * sway
        - 0.127 * move * cos(p)
        + 0.134 * draw
        - 0.095 * reach
        + 0.26 * hit
        + 0.269 * claim
        - 0.123 * ebb,
    )
    key("Hips", turn, shift)
    torso = Q(
        Z,
        0.104 * sin(p)
        + 0.218 * move * cos(p)
        - 0.234 * draw
        + 0.304 * reach
        - 0.086 * drag
        + 0.279 * hit
        + 0.198 * claim
        - 0.169 * ebb,
    ) @ Q(
        X,
        0.049 * sway
        + 0.109 * draw
        + 0.147 * reach
        - 0.091 * hit
        - 0.179 * arch
        + 0.097 * darken,
    )
    key("Chest", torso)
    key(
        "Neck",
        Q(
            X,
            -0.069
            - 0.036 * cos(p)
            - 0.211 * draw
            + 0.184 * reach
            - 0.175 * hit
            + 0.179 * sink
            + 0.104 * arch
            + 0.269 * ebb,
        ),
    )
    key(
        "Head",
        Q(
            Y,
            0.061 * sin(p)
            + 0.123 * draw
            - 0.219 * reach
            - 0.296 * hit
            - 0.321 * claim
            + 0.261 * darken,
        )
        @ Q(
            Z,
            -0.133 * sway
            - 0.254 * draw
            + 0.191 * reach
            - 0.236 * hit
            + 0.349 * arch
            - 0.483 * claim,
        ),
    )
    key(
        "Halo",
        Q(
            Y,
            -p
            + 0.461 * draw
            - 1.413 * reach
            + 0.208 * drag
            - 0.353 * hit
            + 0.232 * claim,
        ),
    )
    for s, (a, k, h) in legs.items():
        start = hips + shift + turn @ (a - hips)
        upper, lower, slide = solve(a, k, h, start, h, Y * s + 0.163 * s * X)
        key(f"Thigh.{s}", turn.inverted() @ upper, turn.inverted() @ slide)
        key(f"Shin.{s}", upper.inverted() @ lower)
        key(f"Foot.{s}", lower.inverted())
        z = s * (
            0.073 * sway
            + 0.315 * move * cos(p + s)
            - 0.461 * draw
            + 0.231 * open_hand
            + 0.631 * reach
            + 0.114 * drag
            + 0.301 * hit
            - 0.211 * sink
            + 0.524 * arch
            - 0.72 * claim
            + 0.39 * ebb
        )
        if s < 0:
            z = -z
        key(
            f"Arm.{s}",
            Q(Z, z)
            @ Q(
                X,
                0.122 * sin(p + s)
                - 0.178 * move
                + 0.591 * draw
                - 0.223 * open_hand
                - 0.312 * reach
                + 0.263 * drag
                + 0.277 * hit
                - 0.351 * arch
                + 0.296 * claim
                + 0.122 * ebb,
            )
            @ Q(
                Y,
                s
                * (
                    0.037 * sway
                    - 0.283 * draw
                    - 0.417 * open_hand
                    + 0.122 * reach
                    - 0.379 * hit
                    - 0.486 * claim
                    + 0.312 * darken
                ),
            ),
        )
        key(
            f"Elbow.{s}",
            Q(
                X,
                0.067 * cos(p + s)
                + 0.189 * move
                + 0.224 * draw
                - 0.269 * reach
                + 0.109 * drag
                + 0.433 * hit
                - 0.168 * arch
                - 0.261 * claim
                + 0.112 * ebb,
            ),
        )
        key(
            f"Hand.{s}",
            Q(
                Y,
                s
                * (
                    0.066 * sin(2 * p + s)
                    + 0.518 * draw
                    - 0.456 * open_hand
                    - 0.307 * reach
                    + 0.228 * drag
                    + 0.224 * hit
                    - 0.637 * claim
                    + 0.422 * darken
                ),
            )
            @ Q(
                X,
                0.073 * sway
                - 0.211 * move
                + 0.428 * draw
                - 0.319 * reach
                - 0.323 * hit
                + 0.711 * arch,
            ),
        )
        key(
            f"Tendril.{s}",
            Q(
                Y,
                s
                * (
                    0.131 * sin(p + s)
                    + 0.211 * move
                    + 0.391 * draw
                    - 0.751 * reach
                    + 0.261 * hit
                    + 0.334 * arch
                    + 0.617 * darken
                ),
            ),
        )
        key(
            f"Current.{s}",
            Q(Y, 0.027 * sway + 0.077 * hit - 0.046 * reach),
            -0.118 * X * sin(p + s * 0.617),
        )
    # Each upward droplet pinches closed as it reaches the rim before reforming below.
    for j in range(7):
        u = (
            t
            + 0.137 * j
            + 0.092 * move
            + 0.118 * pulse
            + 0.154 * hit
            + 0.151 * claim
            + 0.29 * ebb
        ) % 1
        n = f"Drop.{j}"
        key(n, Q(Z, p), Z * (1.614 * u) + Y * 0.044 * sin(tau * u))
        r = max(0.001, sin(pi * u) ** 0.43)
        b = rig.pose.bones[n]
        b.scale = (r, r, r)
        b.keyframe_insert("scale", frame=round(counts[name] * t))


bake(rig, tuple(counts.values()), pose)
