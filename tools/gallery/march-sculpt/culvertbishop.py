"""Culvert Bishop • Uncrossed Waters. Blender 4.3 -- model.glb."""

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
    "Culvert Bishop", bpy.data.armatures.new("Black Sluice")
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
rng = random.Random(2351)
rand = rng.uniform
root = Z * 1.393
chest = Z * 1.624
head = V((0, -0.087, 2.611))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, Z * 2.148, "Root")
joint("Neck", Z * 2.349, head, "Chest")
joint("Head", head, head + Z * 0.233, "Neck")
joint("Halo", head + 0.181 * Z, head + 0.327 * Z, "Head")
arch = Z * 2.026
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.182, 0, 1.39))
    knee = V((s * 0.224, -0.139, 0.818))
    ankle = V((s * 0.262, s * 0.223, 0.161))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle + 0.211 * F, f"Shin.{s}")
    a = V((s * 0.382, 0.021, 2.226))
    k = V((s * 0.571, -0.094, 1.884))
    h = V((s * 0.748, -0.417 if s < 0 else -0.166, 1.604))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Elbow.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + s * 0.139 * X - 0.123 * Z, f"Elbow.{s}")
    p = arch + V((s * 0.222, s * 0.12, 0.078))
    joint(f"Pipe.{s}", p, p + 0.528 * F, "Chest")
    p = V((s * 0.291, 0.183, 1.673))
    joint(f"Tendril.{s}", p, p + 0.673 * Y - 0.629 * Z, "Chest")
    p = V((s * 0.137, 0.101, 2.416))
    joint(f"Veil.{s}", p, p + 0.417 * Y + 0.241 * Z, "Neck")
    for j in range(3):
        p = V((s * 0.201, (j - 1) * 0.171, 1.518))
        joint(f"Stream.{s}.{j}", p, p - 0.93 * Z, "Root")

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
black = mesh.front = finish("Black pitch", (0.019, 0.026, 0.032), 0.432, 0.317)
pitch = finish("Sluice stain", (0.036, 0.058, 0.058), 0.316, 0.344)
stone = finish("Consecrated shale", (0.191, 0.172, 0.143), 0.159, 0.614)
mortar = finish("Bog mortar", (0.082, 0.079, 0.073), 0.17, 0.682)
green = finish("Wall moss", (0.093, 0.103, 0.049), 0.057, 0.707)
teal = finish("Skyless water", (0.112, 0.316, 0.405), 0.297, 0.219, 0.523)
silver = finish("Cold scar", (0.331, 0.568, 0.647), 0.249, 0.278, 0.649)
water = finish("Falling bead", (0.247, 0.432, 0.481), 0.327, 0.312)
brass = finish("Pipe scales", (0.296, 0.204, 0.116), 0.711, 0.38)
void = finish("Hollow", (0.002, 0.004, 0.005), 0.087, 0.709)
film = finish("Echo", (0.112, 0.351, 0.426), 0.439, 0.292, 0.187)
film.use_nodes = True
film.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.351
film.blend_method = "BLEND"


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


def skin(fn, w, m, n=17, k=31, rev=False):
    grid(n, k, lambda t, v: (fn(t, v), w, (t, v)), m, rev)


def bubble(p, r, w):
    oval(p, r * X, r * Y, r * 1.61 * Z, water, w, 9, 7)
    bead(p + 0.663 * Z * r - 0.871 * Y * r, r * 0.25, w, silver)


def tendril(pts, r, w, material=black):
    def point(t):
        return path(pts, t)

    def width(t):
        return r * (1 - 0.973 * t**1.327) * (1 + 0.146 * sin(t * 19))

    tube(point, width, w, material, 43, 13)
    for j in range(3):

        def vein(t):
            a = t * 15 + j * tau / 3
            return point(t) + 0.938 * width(t) * V((sin(a), cos(a), 0.256 * sin(t * 8)))

        tube(vein, lambda t: width(t) * 0.131, w, pitch if j else brass, 41, 6)
        for i in range(4):
            bead(vein(rand(0.071, 0.82)), rand(0.003, 0.009), w, water)


def sculpted(pts, radii, w):
    def width(t):
        return mesh.smooth(radii, t * (len(radii) - 1))

    tube(lambda t: path(pts, t), width, w, black, 32, 18)
    for j in range(7):

        def vein(t):
            a = t * 4 + j * tau / 7
            return path(pts, t) + width(t) * V((sin(a), cos(a), 0.09))

        tube(
            vein,
            lambda t: 0.009 * sin(pi * t) + 0.002,
            w,
            brass if j == 1 else pitch,
            31,
            6,
        )


waist = group("Root")
torso = group("Chest")
oval(root, 0.349 * X, 0.329 * Y, 0.219 * Z, black, waist, 27, 19)
for s in sides:
    a, k, h = legs[s]

    def leg(t):
        return mix(f"Thigh.{s}", f"Shin.{s}", ease((t - 0.431) / 0.143))

    sculpted(
        [a, a.lerp(k, 0.528), k, k.lerp(h, 0.327), h],
        [0.162, 0.156, 0.093, 0.111, 0.067],
        leg,
    )
    w = group(f"Foot.{s}")
    oval(h - 0.078 * Y - 0.127 * Z, 0.098 * X, 0.219 * Y, 0.0336 * Z, black, w, 23, 11)
    oval(h - 0.061 * Y - 0.063 * Z, 0.089 * X, 0.174 * Y, 0.095 * Z, pitch, w, 21, 12)
    for j in range(4):
        c = h + 0.041 * X * (j - 1.5)
        tendril(
            [
                c,
                c + 0.129 * F - 0.086 * Z,
                c + 0.227 * F - 0.113 * Z,
                c + 0.324 * F - 0.128 * Z,
            ],
            0.028,
            w,
        )
    for i in range(3):
        w = group(f"Stream.{s}.{i}")
        for j in range(3):
            y = (i - 1) * 0.214
            a = 0.189 + 0.097 * j
            pts = [
                V((s * 0.236, y, 1.512)),
                V((s * a, y + 0.138, 1.271)),
                V((s * (0.583 - 0.076 * j), y + 0.179, 0.771)),
                V((s * (0.487 + 0.061 * j), y + 0.329, 0.371)),
                V((s * (0.443 + 0.139 * j), y + 0.171, 0.241)),
                V((s * (0.363 + 0.212 * j), y + 0.105, 0.276 + 0.093 * i)),
            ]
            tendril(pts, 0.106 - 0.008 * j, w, pitch if i == 1 else black)
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    oval(a, 0.151 * X, 0.199 * Y, 0.163 * Z, black, w, 21, 16)

    def shoulder(t):
        return mix(f"Arm.{s}", f"Elbow.{s}", ease((t - 0.411) / 0.162))

    sculpted(
        [a, a.lerp(k, 0.411), k, k.lerp(h, 0.332), h],
        [0.108, 0.113, 0.072, 0.086, 0.059],
        shoulder,
    )
    w = group(f"Hand.{s}")
    c = h + V((s * 0.066, -0.039, -0.063))
    oval(c, 0.094 * X, 0.052 * Y, 0.096 * Z, black, w, 21, 13)
    for j in range(5):
        u = j - 2
        q = c + V((0.036 * u * s, -0.01, -0.029))
        p = q + V((s * (0.058 + 0.027 * u), -0.076, -0.082 + 0.019 * u * u))
        tip = p + V((s * (0.046 + 0.017 * u), -0.087, -0.062 + 0.008 * u * u))
        arc([q, p, tip], lambda t: 0.021 - 0.012 * t, w, black, 18, 9)
        bead(p, 0.024, w, pitch)
        bubble(tip, 0.012, w)
        if j % 2 == 1:
            r = tip - Z * (0.084 + 0.031 * j)
            arc([tip, r], lambda t: 0.004 * (1 - 0.71 * t), w, water, 9)
            bubble(r, 0.008, w)
    # Collar fibres turn through the back of the culvert.
    w = group(f"Tendril.{s}")
    for j in range(3):
        tendril(
            [
                a,
                V((s * 0.479, 0.298, 2.084)),
                V((s * (0.581 + 0.056 * j), 0.596, 1.631)),
                V((s * 0.472, 0.711 + j * 0.212, 1.219 - 0.213 * j)),
                V((s * 0.344, 0.812 + 0.117 * j, 1.352 - 0.211 * j)),
            ],
            0.082 - j * 0.011,
            w,
        )

nape = group("Neck")
oval(head - 0.091 * Z, 0.139 * X, 0.147 * Y, 0.169 * Z, black, nape, 27, 13)
for s in sides:
    for j in range(6):
        d = s * (0.089 + 0.009 * j)
        arc(
            [
                head + V((d, -0.061 + 0.028 * j, 0.107)),
                head + V((d * 0.763, -0.066 + 0.031 * j, -0.091)),
                V((s * 0.313, -0.209 + 0.083 * j, 2.379)),
            ],
            0.026,
            nape,
            black if j != 3 else brass,
            19,
            8,
        )
    w = group(f"Veil.{s}")
    for j in range(3):
        p = head + V((0.103 * s, 0.116, 0.014 + j * 0.041))
        tendril(
            [
                p,
                p + 0.143 * Y + 0.081 * s * X,
                p + V((s * (0.141 + 0.093 * j), 0.28, 0.091 + 0.086 * j)),
                p + V((s * (0.231 + 0.094 * j), 0.43, -0.064 + 0.062 * j)),
                p + V((s * 0.265 + 0.073 * j, 0.59 + 0.099 * j, -0.136 + 0.164 * j)),
            ],
            0.041 + j * 0.006,
            w,
        )
# The polished brow breaks into a jagged lower lip above a lightless drain.
w = group("Head")
c = head + 0.118 * Z
oval(c - 0.032 * Z, 0.133 * X, 0.149 * Y, 0.197 * Z, void, w, 33, 21)


def brow(t, v):
    a = v * tau
    angle = t * (2.679 - 0.991 * max(0, cos(a)) ** 2 + 0.133 * cos(a * 17))
    return c + V(
        (0.161 * sin(angle) * sin(a), -0.184 * sin(angle) * cos(a), 0.181 * cos(angle))
    )


skin(brow, w, black, 27, 51)
tube(lambda v: brow(1, v), 0.007, w, pitch, 83)
for i in range(19):
    v = i / 19
    if 0.233 < v < 0.763:
        tube(lambda t: brow(t, v), 0.008, w, brass if i % 5 == 0 else pitch, 17)
    else:
        q = brow(1, v)
        arc(
            [q, q + F * 0.018 - 0.026 * Z, q - Z * rand(0.046, 0.112)],
            lambda t: 0.012 * (1 - 0.934 * t),
            w,
            black,
            13,
        )
for s in sides:
    q = c + s * 0.149 * X
    ring(q, 0.069 * Y, 0.089 * Z, 0.008, w, pitch)
    ring(q + s * 0.011 * X, 0.044 * Y, 0.062 * Z, 0.005, w, brass)
    for j in range(5):
        tendril(
            [
                q,
                q + V((s * 0.046, 0.071, 0.086)),
                q + V((s * (0.052 + 0.019 * j), 0.129, 0.051 + 0.018 * j)),
                q + V((s * 0.147, 0.191 + 0.071 * j, 0.11 + 0.029 * j)),
            ],
            0.018,
            group("Halo"),
        )


# The tunnel is open through the body and built of separate voussoirs.
def masonry(fn):
    for t in (0, 1):
        skin(lambda u, v: fn(t, u, v), torso, stone, 5, 9, t == 1)
    for v in (0, 1):
        skin(lambda t, u: fn(t, u, v), torso, stone, 9, 5, v == 1)
    for u in (0, 1):
        skin(lambda t, v: fn(t, u, v), torso, mortar if u == 0 else stone, 9, 9, u == 0)
    for j in range(11):
        t, u = rand(0.03, 0.969), rand(0.03, 0.969)
        p = fn(t, u, j % 2)
        r = rand(0.003, 0.014)
        oval(
            p,
            r * X,
            0.003 * Y,
            0.716 * r * Z,
            green if j % 3 == 0 else mortar,
            torso,
            7,
            5,
        )


for i in range(17):

    def block(t, u, v):
        a = pi * (i + 0.015 + 0.97 * t) / 17
        r = 0.239 + u * (0.147 + 0.069 * (i == 8) + 0.027 * (i in [0, 16]))
        return arch + V(
            (
                cos(a) * r,
                (v - 0.5) * (0.703 + 0.021 * cos(3 * i) + 0.024 * u),
                sin(a) * r,
            )
        )

    masonry(block)
for s in sides:
    for i in range(6):

        def block(t, u, v):
            return arch + V(
                (
                    s * (0.241 + 0.153 * u + 0.028 * u * (i == 0)),
                    (v - 0.5) * (0.716 + 0.021 * u + 0.034 * (i == 0)),
                    -0.088 * (i + t * 0.971),
                )
            )

        masonry(block)
for i in range(8):
    y = -0.349 + i * 0.099

    def jamb(t):
        a = pi * t
        return arch + V((0.236 * cos(a), y, 0.236 * sin(a)))

    tube(jamb, 0.014, torso, pitch if i not in (0, 7) else brass, 41)
    for s in sides:
        q = arch + Y * y + X * s * 0.236
        arc([q, q - 0.528 * Z], 0.013, torso, black if i not in (0, 7) else brass, 17)
for s in sides:
    for i in range(5):
        q = arch + V((s * (0.258 + i * 0.027), -0.353, -0.462))
        tendril(
            [
                q,
                q + V((-0.167 * s, -0.061, -0.143)),
                q + V((-0.349 * s, -0.069, -0.489)),
                q + V((-0.318 * s, -0.139, -0.816)),
                q + V((-0.583 * s, -0.059, -1.043)),
            ],
            0.032,
            waist,
        )
    w = group(f"Pipe.{s}")

    def stream(t):
        return arch + V(
            (
                s * 0.233 * (1 - 2 * t),
                s * 0.132 + 0.037 * sin(t * tau),
                0.119 - 0.573 * t + 0.041 * sin(t * tau * 1.73 + s * 0.71),
            )
        )

    tube(stream, 0.019, w, teal, 42, 11)
    tube(stream, 0.038, w, film, 47, 12)
    for j in range(3):

        def helix(t):
            a = 21 * t + j * tau / 3
            return stream(t) + 0.026 * V((cos(a), sin(a), -0.52 * s * cos(a)))

        tube(helix, 0.004, w, silver, 51)
        for i in range(11):
            bubble(helix(rand(0, 1)), rand(0.003, 0.011), w)
# Drain covers, mineral streaks and broken moss along the retaining walls.
for s in sides:
    for i in range(4):
        p = arch + V((s * 0.394, 0.177 * (i - 1.5), -0.278))
        ring(p, Y * 0.062, Z * 0.071, 0.011, torso, mortar)
        oval(p + s * X * 0.006, 0.008 * X, 0.054 * Y, 0.061 * Z, black, torso, 13, 11)
        for j in [-1, 0, 1]:
            q = p + s * X * 0.017 + Y * j * 0.026
            arc([q - Z * 0.053, q + Z * 0.053], 0.0045, torso, brass, 7)
    for i in range(17):
        y = rand(-0.338, 0.341)
        z = rand(-0.518, -0.034)
        p = arch + V((0.393 * s, y, z))
        r = rand(0.009, 0.032)
        oval(p, 0.008 * X, 0.604 * r * Y, 1.62 * r * Z, green, torso, 8, 6)
        tendril(
            [p, p - 0.091 * Z + 0.017 * s * X, p - 0.222 * Z + 0.031 * s * X],
            0.009,
            torso,
            green,
        )
    for i in range(36):
        a = rand(0, pi)
        p = arch + V((0.396 * cos(a), rand(-0.349, 0.349), 0.396 * sin(a)))
        bead(p, rand(0.005, 0.018), torso, green if i % 3 else mortar)

mesh.finish("The wall that drank its priest")

counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    seek = cue(3, 21, 29, 46)
    divide = cue(17, 31, 35, 47)
    cast = cue(39, 50, 50.01, 72)
    empty = cue(53, 67, 72, 94)
    recoil = beat("Hit", 0.013, 0.226, 0.284, 0.749)
    rock = beat("Hit", 0.343, 0.598, 0.663, 1)
    open_ = beat("Victory", 0.019, 0.312, 0.537, 0.861)
    crown = beat("Victory", 0.343, 0.529, 0.629, 1)
    bow = beat("Yield", 0.132, 0.873)
    ebb = beat("Yield", 0.433, 0.941)
    breath = sin(p)
    shift = V(
        (
            0.021 * breath + 0.071 * step * cos(p) - 0.086 * seek + 0.089 * recoil,
            0.014 * cos(p) + 0.081 * seek - 0.208 * cast + 0.082 * recoil - 0.081 * bow,
            -0.046
            - 0.018 * breath
            - 0.058 * step
            - 0.031 * step * cos(2 * p)
            - 0.048 * seek
            - 0.114 * cast
            - 0.101 * recoil
            - 0.097 * bow,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        u = p + pi * (s < 0)
        target = h + 0.231 * step * cos(u) * F + 0.123 * step * max(0, sin(u)) ** 2 * Z
        upper, lower, slide = solve(a, k, h, a + shift, target, F + X * s * 0.183)
        key(f"Thigh.{s}", upper, slide)
        key(f"Shin.{s}", upper.inverted() @ lower)
        key(f"Foot.{s}", lower.inverted())
    turn = Q(
        Z,
        0.049 * breath
        + 0.133 * step * sin(p)
        - 0.227 * seek
        + 0.163 * cast
        + 0.271 * recoil
        - 0.169 * rock
        - 0.301 * open_
        + 0.476 * crown,
    ) @ Q(
        X,
        0.027 * cos(p)
        - 0.129 * seek
        + 0.286 * cast
        + 0.041 * step
        - 0.219 * recoil
        + 0.041 * rock
        - 0.161 * open_
        + 0.236 * bow,
    )
    key("Chest", turn)
    key(
        "Neck",
        Q(
            Z,
            -0.034 * breath
            + 0.131 * seek
            - 0.078 * cast
            + 0.147 * recoil
            + 0.366 * open_
            - 0.271 * crown,
        )
        @ Q(
            X,
            0.031
            + 0.061 * breath
            + 0.172 * seek
            - 0.141 * cast
            - 0.213 * recoil
            + 0.191 * bow,
        ),
    )
    key(
        "Head",
        Q(
            Y,
            0.043 * sin(p)
            + 0.118 * seek
            - 0.182 * cast
            + 0.097 * recoil
            + 0.174 * open_
            - 0.291 * crown
            + 0.126 * ebb,
        )
        @ Q(
            X,
            0.019 * cos(p)
            + 0.191 * seek
            - 0.091 * cast
            + 0.133 * empty
            - 0.187 * recoil
            + 0.193 * ebb,
        ),
    )
    key(
        "Halo",
        Q(
            Z,
            0.037 * breath
            - 0.197 * seek
            + 0.191 * cast
            - 0.217 * recoil
            - 0.195 * open_
            + 0.283 * crown,
        ),
    )
    for s in sides:
        phase = p + 0.62 * s
        # Each current leaves through its own arch. Only the image crosses.
        water_shift = V((-0.049 * s, -1.411 + s * 0.063, -0.097 * s + 0.103)) * cast
        key(
            f"Pipe.{s}",
            Q(
                Y,
                s
                * (
                    0.044 * sin(phase)
                    - 0.281 * seek
                    + 0.199 * cast
                    + 0.082 * empty
                    + 0.097 * recoil
                    - 0.21 * open_
                    + 0.318 * crown
                    - 0.087 * bow
                ),
            )
            @ Q(X, 0.021 * cos(p) - 0.153 * seek + 0.118 * divide + 0.113 * cast),
            water_shift,
        )
        key(
            f"Arm.{s}",
            Q(
                Y,
                s
                * (
                    0.082 * cos(phase)
                    + 0.062 * step
                    + 0.732 * seek
                    - 0.819 * divide
                    + 0.108 * cast
                    - 0.168 * empty
                    - 0.481 * recoil
                    - 1.129 * open_
                    + 0.464 * crown
                    + 0.248 * bow
                ),
            )
            @ Q(
                X,
                -0.062 * sin(phase)
                - 0.318 * s * step * cos(p)
                - 0.757 * seek
                - 0.236 * divide
                + 0.493 * cast
                - 0.22 * empty
                - 0.208 * recoil
                - 0.621 * open_
                + 0.317 * crown
                + 0.127 * ebb,
            ),
        )
        key(
            f"Elbow.{s}",
            Q(
                X,
                0.076 * sin(phase)
                - 0.219 * step
                - 0.591 * seek
                + 0.331 * divide
                - 0.079 * cast
                - 0.243 * recoil
                - 0.398 * open_
                + 0.19 * ebb,
            )
            @ Q(
                Y,
                s
                * (
                    0.049 * breath
                    + 0.373 * seek
                    - 0.131 * cast
                    - 0.262 * recoil
                    - 0.172 * open_
                    + 0.141 * bow
                ),
            ),
        )
        key(
            f"Hand.{s}",
            Q(
                Z,
                s
                * (
                    0.112 * cos(phase)
                    + 0.409 * seek
                    - 0.174 * divide
                    - 0.411 * cast
                    + 0.193 * recoil
                    + 0.399 * open_
                    - 0.238 * bow
                ),
            )
            @ Q(
                X,
                0.099 * breath
                - 0.424 * seek
                + 0.213 * cast
                - 0.293 * recoil
                + 0.152 * empty
                + 0.277 * open_,
            ),
        )
        key(
            f"Tendril.{s}",
            Q(
                X,
                0.071 * sin(phase)
                + 0.141 * step
                - 0.113 * seek
                + 0.344 * cast
                + 0.183 * recoil
                + 0.279 * open_
                + 0.131 * bow,
            )
            @ Q(
                Z,
                -s * (0.043 * cos(p) + 0.156 * divide + 0.092 * recoil - 0.184 * cast),
            ),
        )
        key(
            f"Veil.{s}",
            Q(
                X,
                0.077 * cos(phase)
                - 0.206 * seek
                + 0.203 * cast
                - 0.181 * recoil
                + 0.368 * open_
                + 0.141 * bow,
            ),
        )
        for j in range(3):
            # Keep the low curls opening outwards through the deepest kneel.
            key(
                f"Stream.{s}.{j}",
                Q(
                    Y,
                    -s
                    * (
                        0.118
                        + 0.061 * cos(phase + j)
                        + 0.161 * step
                        + 0.11 * seek
                        + 0.236 * cast
                        + 0.179 * recoil
                        + 0.141 * open_
                        + 0.212 * bow
                    ),
                )
                @ Q(
                    X,
                    0.057 * sin(phase + j)
                    + 0.115 * step
                    + 0.141 * cast
                    + 0.088 * recoil
                    - 0.071 * bow,
                ),
            )


bake(rig, tuple(counts.values()), pose)
