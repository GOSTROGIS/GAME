"""Sime Brockden • Hospice orderly. Blender 4.3 -- model.glb."""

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
    "Sime Brockden", bpy.data.armatures.new("Hollow Abbey")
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
rng = random.Random(8291)
rand = rng.uniform
root = V((0, 0, 0.96))
chest = V((0, 0, 1.114))
head = V((0, -0.042, 1.754))
brick = V((0, -0.546, 1.23))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.21 * Z, "Chest")
joint("Nose", head + 0.336 * F + 0.1 * Z, head + 0.465 * F + 0.092 * Z, "Head")
joint("Brick", brick, brick + 0.158 * X, "Root")
joint("Paper", brick + 0.071 * X + 0.09 * Z, brick + 0.179 * X + 0.161 * Z, "Brick")
joint("Hem", V((0, 0, 0.97)), V((0, 0, 0.6)), "Root")
legs = {}
arms = {}
for s in sides:
    joint(
        f"Whisker.{s}",
        head + 0.317 * F + s * 0.084 * X + 0.12 * Z,
        head + 0.456 * F + 0.27 * s * X + 0.099 * Z,
        "Nose",
    )
    hip, knee, ankle = (
        V((s * 0.182, 0, 0.964)),
        V((s * 0.245, -0.07, 0.5)),
        V((s * 0.304, 0.031 * s, 0.101)),
    )
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle + F * 0.152, f"Shin.{s}")
    a, k, h = (
        V((s * 0.316, 0, 1.545)),
        V((s * 0.546, -0.146, 1.162)),
        brick + s * 0.397 * X + 0.091 * Y - 0.02 * Z,
    )
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.1 * F, "Brick")
mesh.sculpt()
panel = mesh.front = paint(
    "Hollow Abbey • oil on linen",
    Path(__file__).resolve().parents[3] / "site/factions/pelt_court/sime_brockden.png",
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


def uv(x, y):
    return (x / 640, 1 - y / 960)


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


skull = group("Head")
wrap = group("Brick")
rose = finish("Rosewood", (0.325, 0.094, 0.057))
crease = finish("Thickened skin", (0.149, 0.033, 0.015))
horn = finish("Horn", (0.403, 0.208, 0.091), 0.05, 0.381)
linen = finish("Oat stitching", (0.454, 0.314, 0.177))
hemp = finish("Hemp", (0.205, 0.115, 0.046))
fur = finish("Seal brown", (0.027, 0.014, 0.009))
fibre = finish("Chestnut undercoat", (0.063, 0.029, 0.015))


# A single surface from the back of the skull to the bare tip of the nose.
def face(t, a):
    d, r, h, z = profile(
        [
            (-0.253, 0.006, 0.002, 0.099),
            (-0.219, 0.146, 0.14, 0.112),
            (-0.09, 0.257, 0.23, 0.108),
            (0.054, 0.275, 0.247, 0.102),
            (0.172, 0.247, 0.208, 0.1),
            (0.255, 0.19, 0.16, 0.098),
            (0.296, 0.132, 0.112, 0.101),
            (0.344, 0.094, 0.079, 0.109),
            (0.401, 0.07, 0.061, 0.092),
            (0.455, 0.054, 0.053, 0.08),
            (0.484, 0.038, 0.03, 0.081),
            (0.492, 0.001, 0.001, 0.081),
        ],
        t,
    )
    ripple = (
        0.0016 * sin(t * 232 + sin(4 * a)) if t > 0.61 else 0.0015 * sin(31 * a + t * 2)
    )
    return head + F * d + X * (r + ripple) * cos(a) + Z * (z + (h + ripple) * sin(a))


def headw(t):
    return mix("Head", "Nose", ease((t - 0.569) * 5))


def flesh(t, v):
    a = v * tau
    x = 202 + 36 * sin(pi * t / 0.57) + 18 * cos(a)
    y = 109 - 43 * sin(a)
    if t > 0.53:
        x, y = profile(
            [
                (235, y),
                (318, 146 - 12 * sin(a)),
                (362, 132 - 17 * sin(a)),
                (388, 134 - 13 * sin(a)),
                (402, 146 - 8 * sin(a)),
            ],
            (t - 0.53) / 0.47,
        )
    return face(t, a), headw(t), uv(x, y)


grid(94, 70, flesh, panel)
for i in range(620):
    t = rand(0.09, 0.579)
    a = rand(0, tau)
    p = face(t, a)
    out = (X * cos(a) + Z * sin(a)).normalized()
    arc(
        [
            p - 0.004 * out,
            p + 0.004 * out - 0.006 * F,
            p + out * rand(0.004, 0.013) - F * rand(0.016, 0.035),
        ],
        lambda u: 0.0026 * (1.01 - u),
        headw(t),
        rng.choice([fur, fur, sable, fibre]),
        3,
        3,
    )
for s in sides:
    side = X * s
    normal = (side * 0.684 + F * 0.73).normalized()
    along = side * 0.73 - F * 0.684
    # The near-black iris sits under a heavy upper lid and a narrower lower fold.
    p = face(0.478, 0.287 if s == 1 else pi - 0.287) + normal * 0.005
    oval(p, along * 0.043, normal * 0.013, Z * 0.029, sable, skull, 20, 14)
    oval(
        p + normal * 0.008, along * 0.024, normal * 0.014, Z * 0.021, eye, skull, 22, 16
    )
    oval(
        p + normal * 0.017,
        along * 0.014,
        normal * 0.008,
        Z * 0.016,
        tear,
        skull,
        22,
        16,
    )
    bead(p + normal * 0.025 + 0.006 * Z - 0.005 * along, 0.0043, skull, pearl)
    for j in sides:

        def lid(t):
            return (
                p
                + along * 0.044 * (2 * t - 1)
                + Z * (0.013 * j * sin(pi * t) - 0.009 * (2 * t - 1))
                + 0.016 * normal * sin(pi * t)
            )

        tube(
            lid,
            lambda t: 0.006 * sin(pi * t) ** 0.5 + 0.002,
            skull,
            fur if j > 0 else leather,
            21,
        )
        if j > 0:
            tube(
                lambda t: lid(t) + 0.013 * Z - 0.008 * normal,
                lambda t: 0.018 * sin(pi * t) ** 0.7 + 0.001,
                skull,
                panel,
                20,
                9,
                sampled(219, 111, 24, -17),
            )
    sn = head + 0.481 * F + 0.022 * side + 0.081 * Z
    oval(sn, 0.012 * X, 0.009 * F, 0.009 * Z, crease, group("Nose"))
    oval(sn + 0.004 * F, 0.008 * X, 0.007 * F, 0.006 * Z, sable, group("Nose"))
    for i in range(26):
        t = rand(0.601, 0.728)
        a = rand(-0.62, 0.239)
        src = face(t, a if s > 0 else pi - a)
        w = group(f"Whisker.{s}")
        bead(src, 0.0029, w, crease)
        end = (
            src
            + side * rand(0.116, 0.269)
            + F * rand(-0.026, 0.167)
            + Z * rand(-0.169, 0.052)
        )
        arc(
            [src, src.lerp(end, 0.49) + Z * rand(0.013, 0.039), end],
            lambda t: 0.00165 * (1.01 - t),
            w,
            whisker if i % 4 == 0 else hemp,
            9,
            4,
        )


# Smock, hanging bib and the two independent apron ties.
def cloth(t, a):
    x, d, z = profile(
        [
            (0.542, 0.403, 0.205),
            (0.524, 0.374, 0.461),
            (0.487, 0.363, 0.754),
            (0.422, 0.319, 0.992),
            (0.445, 0.322, 1.239),
            (0.432, 0.287, 1.481),
            (0.379, 0.241, 1.602),
            (0.246, 0.219, 1.69),
            (0.204, 0.163, 1.793),
        ],
        t,
    )
    tuck = 0.016 * (sin(14 * a + 3 * t) + 0.58 * cos(23 * a - t)) * (1.3 - t)
    return (
        X * (x + tuck) * sin(a)
        + F * (d + tuck) * cos(a)
        + Z * (z + 0.018 * (1 - t) * cos(9 * a))
    )


def cw(t):
    return (
        mix("Hem", "Root", ease((t - 0.117) * 4))
        if t < 0.385
        else mix("Root", "Chest", ease((t - 0.385) * 4))
    )


grid(
    60,
    96,
    lambda t, v: (
        cloth(t, tau * v),
        cw(t),
        uv(63 + 30 * t + 16 * cos(2 * tau * v), 785 - 172 * t),
    ),
    panel,
)
for t in [0.01, 0.034, 0.875, 0.92]:
    tube(lambda v: cloth(t, tau * v), 0.005, cw(t), hemp, 92)
stitch(lambda v: cloth(0.052, tau * v), cw(0.052), hemp, 139, 0.0022)


def bib(t, v):
    u = 0.044 + 0.627 * t
    a = (2 * v - 1) * (1.113 - 0.477 * ease((t - 0.5) * 2))
    return cloth(u, a) + 0.022 * (X * sin(a) + F * cos(a)) + Z * 0.011 * sin(v * 9)


def bw(t):
    return cw(0.044 + 0.627 * t)


grid(
    57,
    65,
    lambda t, v: (
        bib(t, v),
        bw(t),
        uv(122 + 314 * v, 773 - 169 * t if t < 0.56 else 782 - 205 * (t - 0.56)),
    ),
    panel,
)
for j in (0, 1):
    tube(lambda t: bib(t, j), 0.006, bw, linen, 52)
    tube(lambda v: bib(j, v), 0.005, bw(j), linen, 52)
    stitch(lambda t: bib(t, 0.02 + 0.96 * j) + 0.003 * F, bw, hemp, 62, 0.0019)
    s = 2 * j - 1
    cord = [
        bib(1, j),
        V((s * 0.245, -0.197, 1.676)),
        V((s * 0.271, -0.037, 1.697)),
        V((s * 0.242, 0.179, 1.666)),
        V((s * 0.112, 0.323, 1.403)),
        V((-s * 0.169, 0.352, 0.976)),
    ]
    tube(
        lambda t: path(cord, t),
        0.026,
        group("Chest"),
        panel,
        28,
        9,
        sampled(325, 612, 19, 96),
    )
for j in range(2):

    def belt(v):
        a = tau * v
        return (
            X * 0.478 * sin(a)
            + F * 0.395 * cos(a)
            + Z * (0.908 + j * 0.089 + 0.014 * sin(2 * a + j))
        )

    tube(belt, 0.021, group("Root"), panel, 69, 10, sampled(219, 658, 22, 109))
    tube(
        lambda t: belt(t)
        + 0.019
        * (
            Z * cos(51 * tau * t)
            + sin(51 * tau * t) * (X * sin(t * tau) + F * cos(t * tau))
        ),
        0.005,
        group("Root"),
        hemp,
        305,
        5,
    )
    p = belt(0.032 + 0.012 * j) + F * 0.011
    for s in sides:
        ring(p + 0.014 * s * X, 0.029 * F, 0.029 * Z, 0.012, group("Root"), linen)
        arc(
            [
                p,
                p + 0.035 * F + 0.021 * s * X,
                p + 0.045 * F + 0.052 * s * X - 0.076 * Z,
                p
                + (0.081 + 0.038 * j) * s * X
                - (0.189 + 0.086 * j + 0.021 * s) * Z
                + 0.084 * F,
            ],
            0.014,
            group("Root"),
            panel,
            12,
            8,
            sampled(324, 646, 18, 57),
        )


# An old hem repair with broken stitches and two pulled threads.
def mend(u, v):
    return (
        bib(0.127 + 0.121 * u, 0.086 + 0.168 * v)
        + F * (0.011 + 0.002 * cos(u * pi * 12))
        - 0.01 * X
    )


grid(
    14,
    18,
    lambda u, v: (mend(u, v), bw(0.127 + 0.121 * u), uv(155 + 47 * v, 738 - 46 * u)),
    panel,
)
for j in [0, 1]:
    for n in range(11):
        t = n / 11 + 0.036
        if n != 3 + j:
            arc(
                [
                    mend(j - 0.053, t),
                    mend(j, t) + 0.006 * F,
                    mend(j + 0.053, t + 0.011),
                ],
                0.0021,
                bw(0.127 + 0.121 * j),
                linen,
                4,
                4,
            )
        arc(
            [mend(t, j - 0.033), mend(t, j) + 0.005 * F, mend(t, j + 0.033)],
            0.0022,
            bw(0.127 + 0.121 * t),
            hemp,
            4,
            4,
        )
    arc(
        [
            mend(0, 0.2 * j),
            mend(0, 0.2 * j) + 0.023 * F - 0.014 * Z,
            mend(0, 0.2 * j) + 0.01 * X + 0.029 * F - 0.056 * Z,
        ],
        0.0018,
        bw(0.127),
        linen,
    )
# Five tapered claws per paw. Rings of thicker skin break up the digits.
for s in sides:
    a, k, h = legs[s]
    limb(
        a,
        k,
        h,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.161, 0.164, 0.133, 0.113, 0.119, 0.11],
        sampled(61, 673, 22, 97),
    )
    w = group(f"Foot.{s}")
    textile(h + 0.046 * F, 0.138 * X, 0.169 * F, 0.1005 * Z, w, (174, 114), 24, 14)
    for j in range(-2, 3):
        start = h + 0.128 * F + 0.044 * j * X - 0.022 * Z
        end = start + F * (0.136 - 0.015 * abs(j)) + 0.012 * j * X - 0.022 * Z
        arc(
            [start, start.lerp(end, 0.51) + 0.022 * Z, end],
            lambda t: 0.042 - 0.013 * t,
            w,
            panel,
            12,
            10,
            sampled(193, 386, 42, 45),
        )
        arc(
            [
                end,
                end + 0.034 * F - 0.011 * Z,
                end + 0.066 * F - 0.044 * Z + 0.009 * j * X,
            ],
            lambda t: 0.029 * (1.01 - t) ** 0.68,
            w,
            horn,
            9,
            9,
        )
        for j1 in range(3):
            ring(
                end - 0.022 * F * (j1 + 1) + Z * 0.011 * (j1 + 1),
                0.036 * X,
                0.031 * Z,
                0.0019,
                w,
                crease,
                13,
                4,
            )
    a, k, h = arms[s]
    sleeve, sw = limb(
        a - 0.05 * s * X + 0.014 * Z,
        k,
        h,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.118, 0.199, 0.183, 0.179, 0.157, 0.166, 0.154, 0.17, 0.161, 0.145],
        lambda u, v: uv(117 + 23 * cos(tau * v), 234 + 61 * u),
    )
    textile(a, 0.187 * X, 0.185 * F, 0.147 * Z, group(f"Arm.{s}"), (128, 231), 24, 16)
    for t in [0.21, 0.39, 0.63]:
        tube(lambda v: sleeve(t, v), 0.005, sw(t), hemp, 36)
    for j in range(4):
        t = 0.872 + 0.038 * j
        tube(
            lambda v: sleeve(t, v),
            0.032 - 0.009 * sin(j),
            sw(t),
            panel,
            34,
            11,
            sampled(248, 650, 34, 79),
        )
    w = group(f"Hand.{s}")
    textile(
        h + 0.061 * F - 0.052 * s * X,
        0.128 * X,
        0.152 * Y,
        0.154 * Z,
        w,
        (210, 391),
        25,
        15,
    )
    for j in range(5):
        z = 0.065 * (j - 2)
        a = h + F * 0.077 - 0.081 * s * X + Z * z
        b = (
            brick
            + F * (0.165 - 0.013 * abs(j - 2))
            + Z * (z - 0.018 + 0.011 * s)
            - X * (-s * 0.242)
        )
        tip = (
            b
            - s * X * (0.08 - 0.031 * abs(j - 2))
            + F * 0.009
            + Z * (0.007 * (j - 2) + 0.011 * s)
        )
        curve = [a, a.lerp(b, 0.53) + 0.039 * F, b, tip]
        tube(
            lambda u: path(curve, u),
            lambda t: 0.046 - 0.011 * t + 0.003 * sin(4 * pi * t),
            w,
            panel,
            20,
            11,
            sampled(226, 374, 40, 44),
        )
        for n in range(5):
            c = path(curve, 0.44 + n * 0.084)
            ring(c, 0.038 * F, 0.038 * Z, 0.0018, w, crease, 17, 4)
        arc(
            [
                tip,
                tip - 0.046 * s * X + 0.014 * F,
                tip
                - (0.085 - 0.008 * abs(j - 2)) * s * X
                - 0.016 * F
                - (0.031 + 0.008 * (j - 2)) * Z,
            ],
            lambda t: 0.032 * (1.01 - t) ** 0.63,
            w,
            horn,
            12,
            11,
        )
        ring(tip - 0.009 * s * X, 0.031 * F, 0.031 * Z, 0.0016, w, linen, 14, 4)


# Rectangular brick with chipped edges and a folded sheet. Wrap the
# parchment around the underside, leaving its red upper corner visible.
def square(q):
    return (1 if q >= 0 else -1) * abs(q) ** 0.18


def block(u, v):
    a = tau * v
    r = 1 - 0.074 * abs(2 * u - 1) ** 8 + 0.009 * sin(13 * a + 23 * u)
    return (
        brick
        + r * (0.289 * X * square(sin(a)) + 0.128 * F * square(cos(a)))
        + 0.13 * Z * (2 * u - 1)
    )


grid(
    24,
    58,
    lambda u, v: (block(u, v), wrap, uv(419 + 42 * square(sin(tau * v)), 354 - 39 * u)),
    panel,
)
for j in [0, 1]:
    grid(
        9,
        58,
        lambda u, v: (
            block(j, v).lerp(brick + 0.13 * (2 * j - 1) * Z, u),
            wrap,
            uv(399 + 43 * v, 314 + 24 * u),
        ),
        panel,
        j == 0,
    )


# Sweep from the lower front edge up the back, across the top and down.
def folded(t, v):
    a = -1.107 + 0.636 * (1 - v) - t * (5.1 - 0.78 * v)
    return (
        brick
        + X * (v - 0.5) * 0.609
        + F * (0.144 * square(cos(a)) + 0.005 * sin(v * 9 + t * 6))
        + Z * (0.143 * square(sin(a)) + 0.007 * cos(v * 18 + 3 * t) + 0.022 * t**7 * v)
    )


def pw(t):
    return mix("Brick", "Paper", ease((t - 0.759) * 4.2))


grid(
    51,
    40,
    lambda u, v: (folded(u, v), pw(u), uv(228 + 124 * v, 674 - 106 * u)),
    panel,
    True,
)
for t in [0, 1]:
    tube(lambda v: folded(t, v), 0.0037, pw(t), linen, 41)
for j in range(5):
    tube(
        lambda v: folded(0.867 + j * 0.018, 0.157 + 0.31 * v) + 0.002 * Z,
        0.0013,
        group("Paper"),
        leather,
        12,
        4,
    )
mesh.finish("Sime Brockden")
counts = dict(Idle=112, Move=44, Attack=76, Hit=22, Victory=88, Yield=80)


def pose(name, t, p, key, beat):
    draw = beat("Attack", 0, 19 / 76, 21 / 76, 35 / 76)
    shove = beat("Attack", 23 / 76, 0.5, 0.5, 64 / 76)
    settle = beat("Attack", 42 / 76, 58 / 76, 59 / 76, 1)
    jolt = beat("Hit", 0, 0.23, 0.28, 0.86)
    salute = beat("Victory", 0, 0.35, 0.56, 0.91)
    dip = beat("Victory", 0.49, 0.71, 0.72, 1)
    down = beat("Yield", 0.06, 0.86)
    walk = float(name == "Move")
    b = sin(p)
    offset = V(
        (
            0.009 * b + 0.046 * b * walk - 0.034 * draw - 0.082 * jolt + 0.051 * down,
            0.062 * draw - 0.121 * shove + 0.071 * jolt,
            -0.029
            + 0.009 * b
            - 0.044 * draw
            - 0.047 * shove
            - 0.038 * jolt
            - 0.047 * walk
            - 0.024 * walk * cos(2 * p)
            - 0.132 * down,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        to = h + walk * (F * 0.155 * cos(phase) + Z * 0.094 * max(0, sin(phase)) ** 2)
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.28 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key(
        "Hem",
        Q(Y, 0.029 * b + 0.052 * walk * sin(p + 0.28))
        @ Q(X, 0.046 * walk * cos(2 * p) - 0.031 * shove - 0.034 * down),
    )
    turn = Q(Z, 0.042 * b + 0.17 * draw - 0.132 * jolt + 0.157 * walk * b) @ Q(
        X,
        -0.112 * draw
        + 0.238 * shove
        - 0.144 * jolt
        - 0.164 * salute
        + 0.218 * dip
        + 0.34 * down,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(Z, 0.173 * sin(p + 0.3) - 0.17 * draw + 0.123 * shove + 0.35 * jolt)
        @ Q(
            X,
            0.056 * sin(2 * p)
            + 0.169 * draw
            - 0.267 * shove
            - 0.184 * salute
            + 0.178 * dip
            + 0.21 * down,
        ),
    )
    key(
        "Nose",
        Q(X, 0.083 * sin(4 * p) + 0.198 * jolt - 0.154 * draw)
        @ Q(Z, 0.04 * sin(5 * p)),
    )
    tilt = Q(
        Y, -0.107 + 0.058 * b + 0.113 * walk * b + 0.231 * jolt + 0.164 * down
    ) @ Q(X, 0.117 * draw - 0.099 * shove + 0.283 * salute)
    move = V(
        (
            0.027 * b + 0.081 * draw - 0.096 * jolt,
            -0.037 + 0.054 * draw - 0.274 * shove - 0.097 * down,
            0.018 * b
            + 0.119 * draw
            + 0.038 * shove
            - 0.077 * settle
            + 0.214 * salute
            - 0.12 * down
            + 0.06 * walk * cos(2 * p),
        )
    )
    key("Brick", tilt, move)
    key("Paper", Q(X, 0.07 * sin(2 * p) - 0.552 * shove + 0.167 * settle - 0.23 * jolt))
    for s, (a, k, h) in arms.items():
        key(
            f"Whisker.{s}",
            Q(X, 0.09 * sin(3 * p + s * 0.4) + 0.241 * shove + 0.227 * jolt),
        )
        target = brick + tilt @ (h - brick) + move
        origin = chest + turn @ (a - chest)
        top, bottom, slide = solve(
            a, k, h, origin, target, 0.78 * s * X + 0.24 * Y - 0.94 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top, turn.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}")


bake(rig, tuple(counts.values()), pose)
