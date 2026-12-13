"""Gorse Waylan • Glass guild examiner. Blender 4.3 -- model.glb."""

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
    "Gorse Waylan", bpy.data.armatures.new("Ember Gate")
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
rng = random.Random(4277)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.038, 1.85))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Apron", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.133, 0, 1.05))
    knee = V((s * 0.185, -0.047, 0.578))
    ankle = V((s * 0.201, 0.014 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.255, 0, 1.589))
    elbow = V((s * 0.565, -0.066, 1.241 + 0.096 * s))
    wrist = V((s * 0.539, -0.382, 1.548 + s * 0.115))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")
    ear = head + V((s * 0.132, -0.021, 0.119))
    joint(f"Ear.{s}", ear, ear + 0.1 * Z, "Head")


# Fourteen glass stations plus both end knots. The guild stamped ten twice.
def knot(s):
    return arms[s][2] + F * 0.089


def string(t):
    return knot(-1).lerp(knot(1), t) - 0.393 * sin(pi * t) * Z + 0.034 * sin(pi * t) * F


for i in range(15):
    p = string(i / 14)
    joint(f"Station.{i}", p, p - 0.05 * Z, "Root")
for s in sides:
    p = knot(s)
    joint(f"Ribbon.{s}", p, p - 0.24 * Z, f"Hand.{s}")
    joint(f"Whisker.{s}", head + 0.232 * F, head + 0.28 * F - 0.09 * Z, "Head")
joint("Echo", string(0.5), string(0.5) + 0.05 * X, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Ember Gate • summer coat",
    Path(__file__).resolve().parents[3] / "site/factions/pelt_court/gorse_waylan.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.79
shader.inputs["Specular IOR Level"].default_value = 0.206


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


sable = finish("Kohl", (0.009, 0.006, 0.004))
nose = finish("Black glass", (0.014, 0.009, 0.007), 0.11, 0.24)
tear = finish("Obsidian", (0.008, 0.008, 0.008), 0.48, 0.137)
amber = finish("Topaz", (0.34, 0.124, 0.026), 0.26, 0.27)
eye = finish("Malt", (0.093, 0.038, 0.007), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.109, 0.037, 0.012))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.432, 0.202, 0.052), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
velvet = finish("Madder lake", (0.089, 0.006, 0.004))
wine = finish("Burgundy", (0.041, 0.003, 0.003))
sage = finish("Mourning scarf", (0.021, 0.03, 0.026))
wood = finish("Walnut", (0.063, 0.025, 0.008))
silver = finish("Silver foil", (0.527, 0.421, 0.305), 0.78, 0.23)
glass = finish("Cut crown", (0.457, 0.721, 0.738), 0.47, 0.179, 0.26)
ray = finish("Daystar", (0.987, 0.748, 0.44), 0, 0.36, 2.312)


def uv(x, y):
    return (x / 546, 1 - y / 820)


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


torso = group("Chest")
skull = group("Head")
honey = finish("Burnt honey", (0.39, 0.122, 0.015), 0.1, 0.27)
chalk = finish("Chalk ends", (0.709, 0.538, 0.36))


# A single continuous ram profile from chin through cheekbones to the poll.
def face(u, v):
    a = (v - 0.5) * tau
    x, y, d, z = profile(
        [
            (0.031, 0.151, 0.045, -0.038),
            (0.094, 0.112, 0.128, 0.014),
            (0.139, 0.086, 0.173, 0.069),
            (0.162, 0.042, 0.174, 0.137),
            (0.143, 0.035, 0.151, 0.211),
            (0.118, 0.022, 0.126, 0.259),
            (0.008, 0.034, 0.032, 0.289),
        ],
        u,
    )
    wall = exp(-(((abs(a) - 0.657) / 0.253) ** 2))
    d += 0.024 * wall * exp(-(((u - 0.415) / 0.081) ** 2)) - 0.022 * wall * exp(
        -(((u - 0.527) / 0.057) ** 2)
    )
    d += 0.033 * wall * exp(-(((u - 0.632) / 0.066) ** 2))
    p = head + X * x * sin(a) + F * (y + d * cos(a)) + Z * z
    return p, skull, uv(282 - abs(sin(a)) * 67, 137 - 94 * u)


grid(50, 68, face, panel)
textile(head + 0.015 * Z, 0.183 * X, 0.174 * Y, 0.194 * Z, torso, (198, 145), 26, 18)
for s in sides:
    side = X * s
    # Raised orbit with a copper iris around a horizontal pupil.
    normal = (F * 0.83 + side * 0.554).normalized()
    along = side * 0.83 - F * 0.554
    c = head + 0.098 * side + 0.171 * F + 0.149 * Z
    oval(c, 0.036 * along, 0.019 * normal, 0.027 * Z, sable, skull, 20, 12)
    oval(
        c + 0.008 * normal, 0.025 * along, 0.017 * normal, 0.019 * Z, eye, skull, 20, 12
    )
    oval(
        c + 0.019 * normal,
        0.017 * along,
        0.008 * normal,
        0.015 * Z,
        honey,
        skull,
        21,
        13,
    )
    oval(c + 0.026 * normal, 0.013 * along, 0.003 * normal, 0.0046 * Z, jet, skull)
    bead(c + 0.029 * normal + 0.006 * Z - 0.007 * along, 0.003, skull, pearl)
    for top in sides:

        def lid(t):
            return (
                c
                + along * 0.035 * (2 * t - 1)
                + 0.011 * normal
                + Z * (top * 0.019 * sin(t * pi) + 0.009 * (t - 0.5))
            )

        tube(lid, lambda t: 0.003 + 0.005 * sin(pi * t), skull, umber, 17)
        tube(
            lambda t: lid(t) + Z * top * 0.013,
            lambda t: 0.001 + 0.011 * sin(pi * t),
            skull,
            panel,
            17,
            8,
            sampled(245, 70, 19, 13),
        )
    textile(
        head + 0.219 * F + 0.043 * side + 0.067 * Z,
        0.052 * side,
        0.062 * F,
        0.048 * Z,
        skull,
        (282, 115),
    )
    c = head + 0.277 * F + 0.091 * Z
    oval(c + 0.016 * side, 0.023 * X, 0.014 * F, 0.016 * Z, nose, skull)
    oval(
        c + 0.024 * side + 0.01 * F,
        0.011 * side + 0.007 * Z,
        0.006 * F,
        0.006 * Z,
        ink,
        skull,
    )
    arc(
        [
            c,
            c - 0.043 * Z + 0.004 * F,
            c - 0.051 * Z + 0.025 * side,
            c - 0.045 * Z + 0.052 * side - 0.015 * F,
        ],
        0.003,
        skull,
        ink,
    )
    # Spoon ears with dark folded interiors.
    w = group(f"Ear.{s}")
    e = head + 0.195 * side - 0.01 * F + 0.119 * Z
    textile(e, 0.105 * side - Z * 0.028, 0.038 * F, 0.046 * Z, w, (200, 131), 22, 11)
    oval(e + 0.026 * F, 0.087 * side - Z * 0.023, 0.017 * F, 0.024 * Z, umber, w)
    for j in range(16):
        p = e + side * rand(0, 0.063) + Z * rand(-0.021, 0.017) + 0.036 * F
        arc(
            [p, p + 0.024 * side, p + 0.048 * side - 0.023 * Z],
            lambda t: 0.007 * (1 - t),
            w,
            panel,
            6,
            4,
            sampled(180, 145, 16, 12),
        )

    # The distal turn of the near horn has broken across the grain.
    def horn(t):
        a = 6.45 * t - 0.61
        r = 0.181 - 0.072 * t
        return (
            head
            + side * (0.081 + 0.225 * sin(pi * t * 0.98))
            + F * (0.039 - r * sin(a) + 0.124 * t * t - 0.083 * (1 - t) ** 6)
            + Z * (0.158 + r * cos(a) - 0.064 * (1 - t) ** 8 - 0.051 * t * t)
        )

    end = 0.848 if s < 0 else 1

    def hornwidth(t):
        return (0.095 - 0.091 * t**1.45) * (1 + 0.046 * sin(39 * tau * t))

    tube(
        lambda t: horn(end * t),
        lambda t: hornwidth(t * end),
        skull,
        panel,
        149,
        24,
        lambda u, v: uv(156 + 49 * u, 31 + 21 * v),
    )
    textile(horn(0), 0.071 * X, 0.085 * Y, 0.073 * Z, skull, (186, 38), 23, 16)
    for j in range(1, int(end * 38)):
        a = j / 38
        normal = (horn(a + 0.001) - horn(a - 0.001)).normalized()
        tangent = normal.cross(side).normalized()
        rad = hornwidth(a)
        ring(
            horn(a),
            rad * tangent,
            rad * normal.cross(tangent),
            0.0019,
            skull,
            umber,
            22,
            5,
        )
    if s < 0:
        normal = (horn(end + 0.001) - horn(end - 0.001)).normalized()
        tangent = normal.cross(side).normalized()
        oval(
            horn(end),
            0.038 * tangent,
            0.038 * normal.cross(tangent),
            0.007 * normal,
            mesh.silt,
            skull,
        )
        for j in range(13):
            p = horn(end) + 0.025 * (
                tangent * cos(j * 2) + normal.cross(tangent) * sin(j * 2)
            )
            arc(
                [p, p + normal * rand(0.01, 0.029)],
                lambda t: 0.009 * (1 - t),
                skull,
                mesh.rust,
                4,
            )
    for j in range(95):
        a = rand(0.06, 2.97)
        z = rand(-0.088, 0.098)
        p = head + 0.157 * side * sin(a) + F * (0.027 + 0.145 * cos(a)) + z * Z
        r = rand(0.013, 0.032)
        arc(
            [
                p,
                p + side * 0.027 + 0.032 * F,
                p + side * 0.041 + 0.025 * F - Z * 0.056,
                p + side * 0.024 + 0.018 * F - Z * 0.094,
            ],
            lambda t: r * (1 - t * t),
            skull,
            panel,
            9,
            6,
            sampled(rand(160, 219), rand(135, 156), 18, 25),
        )
    # Combed chalk sweeps leave the mouth seam and nostrils clear.
    for j in range(45):
        p = c + V((s * rand(0.008, 0.041), rand(-0.005, 0.015), rand(-0.032, -0.018)))
        a = rand(0.079, 0.108)
        arc(
            [
                p,
                p + side * 0.045 + 0.006 * F - 0.025 * Z,
                p + side * a - 0.109 * Z,
                p + side * (a + 0.038) - 0.113 * Z,
                p + side * (a + 0.061) - 0.076 * Z,
            ],
            lambda t: 0.0048 * (1 - t**1.45),
            group(f"Whisker.{s}"),
            rng.choice([chalk, mesh.ivory, mesh.silt]),
            15,
            5,
        )
for j in range(90):
    p = head + X * rand(-0.109, 0.109) + F * rand(0.119, 0.207) + 0.015 * Z
    a = rand(-0.04, 0.04)
    arc(
        [
            p,
            p + F * 0.026 - Z * 0.055,
            p + a * X + F * 0.043 - Z * 0.102,
            p + a * 0.65 * X + F * 0.028 - Z * rand(0.132, 0.191),
        ],
        lambda t: 0.021 * (1 - t * t),
        skull,
        panel,
        8,
        5,
        sampled(228, 150, 18, 23),
    )

# Loop the fleece round the nape, including the hidden rear quarter.
for j in range(195):
    a = rand(-1.63, 1.63)
    p = (
        head
        + Y * (0.167 * cos(a) - 0.011)
        + X * 0.174 * sin(a)
        + Z * rand(-0.046, 0.145)
    )
    dx = X * rand(-0.025, 0.029)
    arc(
        [
            p,
            p + dx + 0.024 * Y,
            p + 0.031 * Y - 0.067 * Z,
            p + dx + 0.011 * Y - 0.124 * Z,
        ],
        lambda t: 0.022 * (1 - t * t),
        skull,
        panel,
        8,
        5,
        sampled(rand(150, 191), rand(138, 161), 21, 28),
    )


def coatpoint(u, a):
    x, d, z = profile(
        [
            (0.272, 0.211, 1.005),
            (0.228, 0.176, 1.123),
            (0.201, 0.156, 1.255),
            (0.219, 0.179, 1.455),
            (0.251, 0.174, 1.634),
            (0.221, 0.143, 1.694),
            (0.125, 0.112, 1.767),
            (0.118, 0.117, 1.849),
        ],
        u,
    )
    tuck = (
        0.008
        * (0.62 + 0.38 * cos(3 * pi * u))
        * (sin(19 * a + 3 * u) + 0.436 * sin(33 * a - 6 * u))
    )
    return (
        X * 1.28 * (x + tuck) * sin(a)
        + F * 1.34 * (d + tuck) * cos(a)
        + Z * (z + 0.008 * sin(7 * a) * (1 - u))
    )


def cw(u):
    return mix("Root", "Chest", ease((u - 0.121) * 3.4))


grid(
    41,
    69,
    lambda u, v: (
        coatpoint(u, tau * v),
        cw(u),
        uv(131 + 19 * sin(tau * v), 269 - 64 * u),
    ),
    panel,
)
for u in [0.015, 0.873, 0.964, 0.995]:
    tube(lambda t: coatpoint(u, tau * t), 0.005, cw(u), leather, 47)
for s in sides:
    a = s * 0.153
    tube(lambda u: coatpoint(u, a), 0.0036, cw, leather, 22)
    for i in range(6):
        u = 0.62 + 0.051 * i
        bead(coatpoint(u, a), 0.009, cw(u), brass)


def apron(u, v):
    q = 2 * v - 1
    x, d, z = profile(
        [
            (0.246, 0.258, 0.622),
            (0.235, 0.23, 0.835),
            (0.228, 0.239, 1.032),
            (0.201, 0.202, 1.152),
            (0.191, 0.166, 1.262),
            (0.164, 0.182, 1.429),
            (0.124, 0.184, 1.606),
        ],
        u,
    )
    r = 0.004 * sin(18 * v + 4 * u) + 0.004 * cos(37 * v - 8 * u)
    return (
        X * q * x * 1.25
        + F * (d * 1.32 + 0.013 + r - (0.035 + 0.044 * u) * q * q)
        + Z * (z + 0.009 * sin(9 * v) * (1 - u) ** 4)
    )


def aw(u):
    return mix("Apron", "Chest", ease((u - 0.49) * 3.7))


grid(
    43,
    43,
    lambda u, v: (
        apron(u, v),
        aw(u),
        uv(245 + 81 * v, 582 - 104 * u if u < 0.55 else 356 - 148 * (u - 0.55)),
    ),
    panel,
)
# Use uninterrupted grain, away from the hands and box in the painting.
for s in sides:
    i = (s + 1) / 2
    tube(lambda t: apron(t, i), 0.0048, aw, leather, 28)
    stitch(lambda t: apron(t, i - 0.021 * s) + 0.003 * F, aw, floss, 52)
    line = [
        apron(1, 0.5 + s * 0.378),
        V((s * 0.123, -0.176, 1.66)),
        V((s * 0.145, -0.119, 1.725)),
        V((s * 0.152, -0.022, 1.737)),
        V((s * 0.149, 0.119, 1.708)),
        V((s * 0.106, 0.189, 1.434)),
        V((s * 0.025, 0.191, 1.262)),
    ]

    def strap(t, q):
        return path(line, t) + Y * (0.067 * sin((t - 0.38) * pi * 1.45)) + q * 0.024 * X

    grid(
        31,
        6,
        lambda t, v: (strap(t, 2 * v - 1), torso, uv(234 + 11 * v, 282 + 37 * t)),
        panel,
    )
    for j in [-1, 1]:
        tube(lambda t: strap(t, j), 0.003, torso, leather, 25)
    p = strap(0.134, 0) + F * 0.009
    ring(p, 0.026 * X, 0.026 * Z, 0.005, torso, brass, 12)
    arc([p - 0.023 * Z, p + 0.007 * Z + 0.006 * F], 0.003, torso, brass)
    for j in [0.016, 0.071, 0.208]:
        bead(strap(j, 0) + 0.005 * F, 0.006, torso, brass)


# The back harness is riveted into a broad waist strap.
def belt(t, u):
    return 0.27 * X * sin(t * tau) + 0.242 * Y * cos(t * tau) + Z * (1.236 + 0.06 * u)


grid(44, 6, lambda t, u: (belt(t, u), torso, uv(286 + 16 * u, 494 + 39 * t)), panel)
for j in [0, 1]:
    tube(lambda t: belt(t, j), 0.003, torso, leather, 42)
ring(V((0, 0.245, 1.264)), 0.035 * X, 0.031 * Z, 0.005, torso, brass)
for s in sides:
    bead(V((s * 0.025, 0.244, 1.26)), 0.007, torso, brass)
for u in [0, 1]:
    tube(lambda t: apron(u, t), 0.004, aw(u), leather, 39)
    stitch(lambda t: apron(u * 0.982 + 0.009, t) + 0.004 * F, aw(u), floss, 28)


def pocket(u, v):
    return apron(0.316 + 0.17 * u, 0.206 + 0.588 * v) + F * (
        0.006 + 0.017 * sin(pi * v) * u
    )


grid(
    14,
    24,
    lambda u, v: (pocket(u, v), group("Apron"), uv(267 + 115 * v, 567 - 61 * u)),
    panel,
)
for j in [0, 1]:
    for fn in [lambda t: pocket(j, t), lambda t: pocket(t, j)]:
        tube(fn, 0.0029, group("Apron"), leather, 19)
        stitch(lambda t: fn(t) + 0.003 * F, group("Apron"), floss, 17)
    bead(pocket(0.968, 0.021 + 0.958 * j) + 0.003 * F, 0.0064, group("Apron"), brass)


# An articulated sleeve uses a single surface across the bend.
def limb(start, knee, end, upper, lower, radii, patch):
    def point(u, v):
        c = path([start, knee, end], u)
        d = (
            path([start, knee, end], min(1, u + 0.001))
            - path([start, knee, end], max(0, u - 0.001))
        ).normalized()
        a = X.cross(d).normalized()
        h = a * cos(tau * v) + d.cross(a) * sin(tau * v)
        r = mesh.smooth(radii, (len(radii) - 1) * u)
        return c + h * (
            r
            + 0.006 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.004 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), panel)
    return point, weights


for s in sides:
    a, k, h = legs[s]
    n = f"Thigh.{s}"
    l = f"Shin.{s}"
    shoe = group(f"Foot.{s}")
    leg, lw = limb(
        a + 0.07 * Z,
        k,
        h,
        n,
        l,
        [0.139, 0.161, 0.164, 0.148, 0.122, 0.119, 0.073, 0.069, 0.067],
        lambda u, v: uv(
            120 + 21 * sin(tau * v), 486 + 164 * u if u < 0.6 else 647 + 237 * (u - 0.6)
        ),
    )
    for i in [0.512, 0.623, 0.917]:
        tube(lambda t: leg(i, t), 0.006, lw(i), leather, 26)
    p = leg(0.601, 0.73 if s < 0 else 0.27)
    for j in [-1, 1]:
        arc(
            [p, p + 0.045 * j * X + 0.009 * F, p + 0.04 * j * X + 0.02 * F - 0.069 * Z],
            lambda t: 0.01 * (1.01 - t * 0.79),
            lw(0.601),
            panel,
            8,
            6,
            sampled(127, 698, 13, 22),
        )
    textile(h, 0.066 * X, 0.065 * Y, 0.061 * Z, shoe, (136, 735))
    for j in [-1, 1]:

        def hoof(u, v):
            a = tau * v
            r = 1 - 0.45 * u * u
            p = (
                h
                + 0.037 * j * X * (1 - 0.26 * u)
                + 0.041 * r * X * sin(a)
                + F * (0.044 + 0.091 * r * cos(a) - 0.044 * u)
                + Z * (0.118 * u - 0.1106)
            )
            return p, shoe, uv(117 + 13 * sin(a), 804 - 23 * u)

        grid(13, 21, hoof, panel)
    for j in range(7):
        tube(
            lambda t: leg(0.636 + j * 0.046 + 0.038 * t, t),
            0.008,
            lw(0.68),
            panel,
            21,
            6,
            sampled(126, 697, 12, 22),
        )

    a, k, h = arms[s]
    n = f"Arm.{s}"
    l = f"Forearm.{s}"
    sleeve, sw = limb(
        a + 0.024 * Z,
        k,
        h,
        n,
        l,
        [0.108, 0.153, 0.135, 0.109, 0.108, 0.092, 0.095, 0.091, 0.089],
        lambda u, v: uv(129 + 26 * sin(tau * v), 204 + 54 * u),
    )
    textile(a, 0.103 * X, 0.114 * Y, 0.093 * Z, group(n), (131, 222))
    textile(a - 0.057 * X * s, 0.104 * X, 0.119 * Y, 0.078 * Z, torso, (124, 231))
    arc([a + 0.11 * Y, a + 0.086 * Z, a - 0.11 * Y], 0.0043, group(n), leather, 17)
    for j in [0.141, 0.704]:
        tube(lambda t: sleeve(j, t), 0.005, sw(j), leather, 28)
    d = (h - k).normalized()
    b = d.cross(Z).normalized()
    c = d.cross(b)

    def cuff(u, t):
        return (
            h
            - (0.151 - 0.167 * u) * d
            + (0.094 + 0.006 * cos(tau * u)) * (b * cos(t * tau) + c * sin(t * tau))
        )

    grid(
        16,
        32,
        lambda u, v: (cuff(u, v), group(l), uv(145 + 13 * cos(tau * v), 657 + 43 * u)),
        panel,
    )
    oval(h + d * 0.01, 0.093 * b, 0.092 * c, 0.008 * d, wine, group(l), 22, 8)
    for j in [0.021, 0.856, 0.973]:
        tube(lambda t: cuff(j, t), 0.004, group(l), wine, 27)
    for j in range(9):
        tube(
            lambda t: cuff(
                0.44 + 0.172 * cos(tau * t), (j + 0.5 + 0.268 * sin(tau * t)) / 9
            ),
            0.0023,
            group(l),
            copper,
            14,
            5,
        )
        bead(cuff(0.44, (j + 0.5) / 9), 0.0048, group(l), brass)
    w = group(f"Hand.{s}")
    p = knot(s)
    textile(p + 0.035 * Y, 0.061 * X, 0.074 * Y, 0.068 * Z, w, (58, 316))
    for j in range(4):
        c = p + Z * (j - 1.5) * 0.028
        arc(
            [
                c + s * 0.039 * X + 0.022 * Y,
                c + s * 0.043 * X + 0.019 * F,
                c + 0.037 * F,
                c - s * 0.034 * X + 0.021 * F,
            ],
            0.016,
            w,
            panel,
            11,
            8,
            sampled(45, 293, 15, 23),
        )
    arc(
        [
            p - s * 0.045 * X + 0.04 * Y,
            p - s * 0.052 * X + 0.039 * Z,
            p - 0.012 * s * X + 0.071 * Z + 0.013 * F,
        ],
        0.021,
        w,
        panel,
        12,
        7,
        sampled(51, 286, 21, 16),
    )
    for j in range(3):
        arc(
            [
                p,
                p + 0.068 * s * X + 0.034 * Z,
                p + 0.103 * s * X - 0.079 * Z,
                p + (0.084 + j * 0.021) * s * X - 0.246 * Z,
                p + 0.121 * s * X - Z * (0.357 + 0.039 * j),
            ],
            lambda t: 0.014 * (1 - t**4),
            group(f"Ribbon.{s}"),
            [velvet, wine, panel][j],
            18,
            6,
            sampled(65, 377, 9, 63),
        )


def cord(t):
    i = min(13, int(t * 14))
    return mix(f"Station.{i}", f"Station.{i+1}", t * 14 - i)


tube(string, 0.011, cord, velvet, 112)
tube(
    lambda t: string(t) + 0.009 * (Z * cos(23 * tau * t) + F * sin(23 * tau * t)),
    0.002,
    cord,
    gold,
    226,
    5,
)
# Each stamp has its own inked digits. Both tens are left visible.
glyph = [
    "abcdef",
    "bc",
    "abdeg",
    "abcdg",
    "bcfg",
    "acdfg",
    "acdefg",
    "abc",
    "abcdefg",
    "abcdfg",
]
for i, num in enumerate([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 10, 11, 12], 1):
    w = group(f"Station.{i}")
    p = string(i / 14)
    ring(p - 0.009 * Z, 0.012 * X, 0.016 * Z, 0.004, w, brass)
    c = p - 0.065 * Z
    dye = [
        (0.342, 0.014, 0.006),
        (0.473, 0.159, 0.012),
        (0.121, 0.211, 0.068),
        (0.017, 0.117, 0.149),
        (0.125, 0.031, 0.153),
        (0.371, 0.181, 0.06),
        (0.482, 0.316, 0.159),
    ][(i - 1) // 2]
    gem = finish("Glass " + str(i), dye, 0.46, 0.155)
    oval(c, 0.038 * X, 0.038 * Y, 0.043 * Z, gem, w, 20, 14)
    oval(c + 0.023 * Z, 0.039 * X, 0.039 * Y, 0.021 * Z, gold, w, 20, 10)
    ring(c + 0.014 * Z, 0.038 * X, 0.038 * Y, 0.0023, w, brass)
    bead(c + 0.032 * F + 0.016 * X - 0.006 * Z, 0.0043, w, pearl)
    bead(c + 0.028 * F + 0.012 * X - 0.023 * Z, 0.0024, w, pearl)
    for k, digit in enumerate(str(num)):
        for a, b in zip(
            glyph[int(digit)],
            [
                dict(
                    a=(0, 2, 1, 2),
                    b=(1, 1, 1, 2),
                    c=(1, 0, 1, 1),
                    d=(0, 0, 1, 0),
                    e=(0, 0, 0, 1),
                    f=(0, 1, 0, 2),
                    g=(0, 1, 1, 1),
                )[x]
                for x in glyph[int(digit)]
            ],
        ):

            def mark(x, z):
                return (
                    c
                    + X * (0.008 * (x - 0.5) + 0.012 * (k - 0.5 * (len(str(num)) - 1)))
                    + F * 0.039
                    + Z * (0.017 + 0.008 * z)
                )

            arc([mark(*b[:2]), mark(*b[2:])], 0.0013, w, ink, 2, 5)
for j in range(2):
    ring(
        string(0.5),
        X * (0.21 + 0.12 * j),
        Z * (0.21 + 0.12 * j),
        0.009,
        group("Echo"),
        ray,
        52,
    )
mesh.finish("Gorse Waylan")

counts = dict(Idle=114, Move=46, Attack=74, Hit=24, Victory=90, Yield=78)


def pose(name, t, p, key, beat):
    f = round(counts[name] * t)

    def cue(a, b, c, d):
        return beat("Attack", a / 74, b / 74, c / 74, d / 74)

    step = float(name == "Move")
    gasp = cue(0, 16, 17, 32)
    lift = cue(15, 34, 41, 62)
    turn = cue(24, 39, 41, 53)
    sink = cue(43, 57, 58, 74)
    hit = beat("Hit", 0, 0.263, 0.28, 0.73)
    echo = beat("Hit", 0.24, 0.68, 0.683, 1)
    trophy = beat("Victory", 0, 0.319, 0.582, 0.944)
    bow = beat("Victory", 0.413, 0.743, 0.748, 1)
    tired = beat("Yield", 0.043, 0.893)
    breath = sin(p)
    offset = V(
        (
            0.012 * breath
            + 0.047 * step * sin(p)
            - 0.042 * gasp
            + 0.037 * turn
            - 0.073 * hit
            + 0.113 * tired,
            -0.015 * breath + 0.042 * gasp - 0.074 * turn + 0.062 * hit - 0.024 * echo,
            -0.012
            - 0.009 * breath
            - 0.025 * gasp
            - 0.014 * turn
            - 0.043 * step
            - 0.023 * step * cos(2 * p)
            - 0.042 * hit
            - 0.054 * echo
            - 0.018 * bow
            - 0.212 * tired,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.174 * cos(phase) * F + 0.091 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.19 * s * X)
        clearance = max(clearance, ((top @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Apron", Q(X, -max(0, (clearance - 0.11) * 2.06)))
    chest_turn = (
        Q(
            Z,
            0.059 * breath
            + 0.156 * step * sin(p)
            + 0.294 * gasp
            - 0.133 * turn
            + 0.154 * sink
            - 0.334 * hit
            + 0.115 * echo
            + 0.212 * trophy,
        )
        @ Q(
            X,
            0.029 * breath
            + 0.119 * step
            - 0.131 * gasp
            + 0.138 * turn
            - 0.225 * hit
            + 0.119 * echo
            - 0.096 * trophy
            + 0.272 * bow
            + 0.43 * tired,
        )
        @ Q(F, 0.067 * gasp + 0.089 * hit - 0.262 * tired)
    )
    key("Chest", chest_turn)
    key(
        "Head",
        Q(
            Z,
            -0.138 * breath - 0.147 * gasp + 0.11 * turn + 0.193 * hit - 0.374 * trophy,
        )
        @ Q(
            X,
            0.073 * sin(2 * p)
            + 0.232 * gasp
            - 0.169 * turn
            + 0.163 * sink
            - 0.189 * hit
            + 0.175 * echo
            - 0.191 * trophy
            + 0.161 * bow
            + 0.272 * tired,
        ),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                X,
                0.135 * sin(2 * p + s * 0.27)
                + 0.179 * step
                + 0.352 * gasp
                - 0.152 * turn
                + 0.377 * hit
                + 0.229 * tired,
            )
            @ Q(Y, s * (0.076 * breath + 0.121 * hit + 0.381 * tired)),
        )
    # Snap the sag into a bow. The pressure wave follows the string.
    snap = cue(20, 37, 37, 54)
    ends = {}
    for s, (a, k, h) in arms.items():
        start = chest + chest_turn @ (a - chest)
        move = V(
            (
                s * (0.037 * gasp - 0.128 * snap - 0.19 * tired),
                0.15 * gasp - 0.281 * snap + 0.088 * tired + 0.05 * hit,
                0.033 * breath * s
                + 0.124 * gasp
                - 0.138 * snap
                + 0.302 * trophy
                - 0.358 * tired
                + 0.13 * hit * s
                + 0.09 * step * s * cos(p),
            )
        )
        target = h + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.004
        )
        top, bottom, slide = solve(a, k, h, start, target, X * s * 0.73 + Y * 0.41 - Z)
        key(f"Arm.{s}", chest_turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", Q(), target - h)
        key(
            f"Ribbon.{s}",
            Q(X, 0.24 * sin(2 * p + s) + 0.69 * gasp - 0.92 * snap + 0.42 * hit),
        )
        key(f"Whisker.{s}", Q(X, 0.083 * sin(2 * p + s) + 0.221 * hit - 0.223 * snap))
        ends[s] = target - h
    for i in range(15):
        u = i / 14
        drift = ends[-1].lerp(ends[1], u) + sin(pi * u) * (
            Z * (0.299 * snap + 0.026 * sin(2 * p - 4 * u)) + 0.338 * snap * F
        )
        key(f"Station.{i}", Q(Y, 0.102 * sin(p - 3 * u) + 0.32 * hit), drift)
    wave = cue(32, 37, 41, 47)
    travel = cue(30, 43, 46, 62)
    key("Echo", Q(Y, 2 * travel), V((0, -0.22 - 1.48 * travel, 0.173)))
    b = rig.pose.bones["Echo"]
    b.scale = (0.0001 + wave * (0.22 + 1.04 * travel),) * 3
    b.keyframe_insert("scale", frame=f)


bake(rig, tuple(counts.values()), pose)
