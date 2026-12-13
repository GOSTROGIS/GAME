"""Merrit Knoxall • Air seller. Blender 4.3 -- model.glb."""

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
    "Merrit Knoxall", bpy.data.armatures.new("Smothered Kiln")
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
head = V((0, -0.013, 1.706))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
joint("Sack", head + F * 0.129, head + F * 0.29, "Head")
joint("Belt jar", V((-0.344, -0.215, 1.021)), V((-0.344, -0.241, 0.873)), "Root")
# The two leaves meet at a brass hinge. Carry the grip of the moving
# handle on its own leaf and solve each elbow back to its own shoulder.
axis = (0.746 * X + 0.666 * Z).normalized()
across = Z * axis.x - X * axis.z
hinge = V((0.315, -0.446, 1.623))
joint("Bellows", hinge, hinge - axis * 0.297, "Root")
joint("Board", hinge, hinge - axis * 0.178, "Bellows")
joint("Exhale", V((0, 0, 0)), 0.155 * F, "Root")
arms = {}
legs = {}
for s in sides:
    a = V((s * 0.189, 0, 1.031))
    k = V((s * 0.266, -0.064, 0.522))
    h = V((s * 0.23, 0.04 + 0.031 * s, 0.111))
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.15 * F, f"Shin.{s}")
    legs[s] = a, k, h
    a = V((s * 0.314, 0, 1.553))
    k = V((s * 0.611, -0.105, 1.169 + s * 0.028))
    h = V((-0.263, -0.477, 1.118)) if s < 0 else V((0.36, -0.392, 1.387))
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h - X * s * 0.145, "Board" if s < 0 else "Bellows")
    arms[s] = a, k, h
    e = head + X * s * 0.168 + F * 0.135 + Z * 0.285
    joint(f"Lid.{s}", e, e + 0.031 * Z, "Head")

mesh.sculpt()
panel = mesh.front = paint(
    "Smothered Kiln • buyers of air",
    Path(__file__).resolve().parents[3] / "site/factions/pelt_court/merrit_knoxall.png",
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
moss = finish("Ochre flecks", (0.157, 0.082, 0.017), 0.031, 0.42)
peat = finish("Peat", (0.039, 0.017, 0.007))
throat = finish("Iris blue", (0.041, 0.092, 0.17), 0.18, 0.42)
rose = finish("Rust silk", (0.291, 0.089, 0.051))
bronzed = finish("Still pools", (0.451, 0.214, 0.046), 0.34, 0.216)


# Broad, wedge-shaped jaw. Paint the near cheek on both sides, keeping
# the eyelids and the nostrils out of the skin samples.
def face(u, v):
    a = (v - 0.5) * tau
    x, d, y, z = profile(
        [
            (0.179, 0.176, 0.006, -0.035),
            (0.257, 0.233, 0.009, 0.028),
            (0.306, 0.274, 0.024, 0.112),
            (0.284, 0.295, 0.046, 0.164),
            (0.263, 0.287, 0.042, 0.212),
            (0.23, 0.224, 0.034, 0.259),
            (0.179, 0.156, 0.014, 0.291),
            (0.002, 0.009, 0.006, 0.313),
        ],
        u,
    )
    relief = 0.006 * sin(13 * a + 5 * u) * sin(6 * pi * u)
    p = (
        head
        + X * (x + relief) * sin(a)
        + F * (y + (d + relief) * cos(a))
        + Z * (z + 0.059 * cos(a) * sin(pi * u))
    )
    return p, skull, uv(308 - 124 * abs(sin(a)), 113 - 50 * u - 10 * cos(a))


grid(56, 90, face, panel)


def jaw(t):
    a = (2 * t - 1) * 1.85
    return (
        head
        + X * 0.301 * sin(a)
        + F * (0.047 + 0.299 * cos(a))
        + Z * (0.137 + 0.078 * cos(a) + 0.009 * cos(4 * a))
    )


tube(jaw, 0.0095, skull, ink, 66, 9)
for j in sides:
    tube(
        lambda t: jaw(t) + 0.017 * j * Z,
        lambda t: 0.018 + 0.011 * sin(pi * t),
        skull,
        panel,
        68,
        11,
        lambda t, v: uv(192 + 113 * t, 85 + 12 * v),
    )
for s in sides:
    side = s * X
    c = head + 0.166 * side + 0.135 * F + 0.284 * Z
    n = (F + 0.465 * side).normalized()
    a = (side - 0.465 * F).normalized()
    textile(c - 0.032 * n, 0.114 * side, 0.132 * F, 0.103 * Z, skull, (203, 87), 28, 17)
    oval(c + 0.064 * n, 0.076 * a, 0.062 * n, 0.073 * Z, peat, skull, 26, 14)
    oval(c + 0.101 * n, 0.056 * a, 0.028 * n, 0.051 * Z, bronzed, skull, 31, 20)
    # A ring of irregular bronze filaments contracts around the dark lens.
    for j in range(62):
        d = a * cos(tau * j / 62) + Z * sin(tau * j / 62)
        arc(
            [
                c + 0.124 * n + 0.032 * d,
                c + 0.119 * n + 0.041 * d,
                c + 0.108 * n + 0.051 * d,
            ],
            rand(0.0007, 0.0016),
            skull,
            rng.choice([moss, brass, mesh.oxide]),
            5,
            4,
        )
    oval(c + 0.126 * n, 0.045 * a, 0.008 * n, 0.022 * Z, jet, skull, 30, 14)
    oval(
        c + 0.134 * n - 0.014 * a + 0.011 * Z,
        0.006 * a,
        0.002 * n,
        0.004 * Z,
        pearl,
        skull,
    )
    bead(c + 0.131 * n - 0.004 * a + 0.017 * Z, 0.0024, skull, pearl)
    for j in sides:
        w = group(f"Lid.{s}") if j > 0 else skull
        for k in range(3):

            def fold(t):
                b = t * pi
                return (
                    c
                    + (0.072 + 0.009 * k) * a * cos(b)
                    + (0.077 + 0.043 * sin(b) - 0.013 * k) * n
                    + Z * j * ((0.031 + 0.017 * k) * sin(b) + 0.003)
                )

            tube(
                fold,
                0.012 if k else 0.008,
                w,
                panel,
                29,
                8,
                sampled(152 + 12 * k, 98, 17, 19),
            )
    for i in range(64):
        t = rand(0.25, 0.74)
        p = face(t, 0.5 + s * rand(0.141, 0.428))[0]
        r = rand(0.004, 0.017)
        textile(
            p, r * X, r * Y, r * 0.94 * Z, skull, (rand(187, 238), rand(82, 112)), 9, 6
        )
    p = head + 0.072 * side + 0.327 * F + 0.261 * Z
    textile(p - 0.014 * F, 0.041 * X, 0.026 * F, 0.032 * Z, skull, (275, 80))
    oval(p + 0.009 * F, 0.016 * X, 0.006 * F, 0.009 * Z, peat, skull)
    ring(p + 0.012 * F, 0.017 * X, 0.009 * Z, 0.003, skull, moss)


# Pleated gular skin, stretched along a separate joint during the intake.
def pouch(u, v):
    a = (v - 0.5) * tau
    r = sin(pi * u) ** 0.78 * (1 + 0.045 * sin(21 * a + 2 * u))
    p = (
        head
        + F * (0.144 + 0.193 * r * cos(a))
        + 0.244 * r * X * sin(a)
        + Z * (-0.089 + 0.296 * u + 0.038 * cos(a) * r)
    )
    return p, group("Sack"), uv(256 + 46 * sin(a), 174 - 48 * u + 5 * sin(12 * a))


grid(36, 78, pouch, panel)
for j in range(-12, 13):
    tube(
        lambda t: pouch(0.079 + 0.49 * t, 0.5 + j * 0.014)[0],
        0.0027,
        group("Sack"),
        throat,
        16,
        5,
    )
# A transverse lip ridge interrupts the paint across the mouth opening.
tube(lambda t: jaw(t) + 0.021 * F, 0.0049, skull, peat, 66, 7)
for s in sides:
    c = head + 0.166 * s * X + 0.135 * F + 0.284 * Z
    n = (F + 0.465 * s * X).normalized()
    a = (s * X - 0.465 * F).normalized()
    for k in range(18):
        t = rand(-1.17, 1.17)
        p = c + 0.094 * sin(t) * a + 0.078 * Z * cos(t) + 0.047 * n
        r = rand(0.003, 0.008)
        oval(p, r * X, r * Y, r * Z, moss, skull, 9, 5)


# Ragged short jerkin over a gathered linen shirt. The back is cut from
# the unbroken pink seam on the left of the examiner's portrait.
def barrel(u, a, r=0):
    x, y, z = profile(
        [
            (0.392, 0.301, 0.898),
            (0.401, 0.309, 0.984),
            (0.386, 0.322, 1.128),
            (0.383, 0.296, 1.241),
            (0.337, 0.264, 1.438),
            (0.346, 0.249, 1.582),
            (0.278, 0.221, 1.708),
            (0.193, 0.16, 1.777),
        ],
        u,
    )
    pleat = (0.009 + 0.009 * (1 - u) ** 3) * (
        sin(21 * a + 2 * u) + 0.47 * sin(34 * a - 3 * u)
    )
    return (
        X * (x + pleat + r) * sin(a)
        + F * (y + pleat + r) * cos(a)
        + Z * (z + 0.014 * cos(8 * a) * (1 - u))
    )


def beltweight(u):
    return mix("Root", "Chest", ease((u - 0.18) * 2.9))


grid(
    48,
    92,
    lambda u, v: (
        barrel(u, tau * v),
        beltweight(u),
        uv(89 + 26 * sin(tau * v), 263 - 54 * u),
    ),
    panel,
)
for j in [0, 0.035, 0.88, 0.955]:
    tube(lambda t: barrel(j, tau * t), 0.005, beltweight(j), leather, 82)


def jerkin(u, v):
    angle = 0.26 + 0.23 * (1 - u) ** 2 + 0.21 * u**6
    a = angle + v * (tau - 2 * angle)
    t = 0.125 + 0.756 * u
    return barrel(t, a, 0.028) + Z * 0.009 * sin(tau * v * 47) * (1 - u) ** 8


def jw(u):
    return beltweight(0.125 + 0.756 * u)


grid(
    41,
    97,
    lambda u, v: (jerkin(u, v), jw(u), uv(172 + 20 * cos(tau * v), 292 - 114 * u)),
    panel,
)
for s in [0, 1]:
    tube(lambda t: jerkin(t, s), 0.007, jw, leather, 37)
    stitch(lambda t: jerkin(t, 0.012 + 0.976 * s) + 0.004 * F, jw, floss, 48)
    tube(lambda t: jerkin(s, t), 0.007, jw(s), rose, 96)
for i in range(5):
    u = 0.36 + 0.116 * i
    c = jerkin(u, 0.977) + 0.006 * F
    oval(c, 0.028 * X, 0.012 * Y, 0.028 * Z, brass, jw(u))
    ring(c + 0.008 * F, 0.019 * X, 0.019 * Z, 0.002, jw(u), gold)
    for j in range(7):
        a = tau * j / 7
        bead(c + 0.013 * F + 0.011 * (cos(a) * X + sin(a) * Z), 0.003, jw(u), copper)
for i in range(75):
    p = jerkin(0, rand(0, 1))
    arc(
        [
            p,
            p + 0.004 * X - 0.015 * Z,
            p + rand(-0.02, 0.02) * X - rand(0.017, 0.044) * Z,
        ],
        lambda t: 0.003 * (1 - t),
        jw(0),
        rose,
        4,
        4,
    )


def cinch(t, w):
    return barrel(0.203 + 0.064 * w, t * tau, 0.055)


grid(
    6,
    84,
    lambda u, v: (
        cinch(v, u),
        group("Root"),
        uv(212 + 13 * u, 431 + 12 * cos(v * tau)),
    ),
    panel,
)
for j in [0, 1]:
    tube(lambda t: cinch(t, j), 0.004, group("Root"), leather, 79)
# Sling runs over the right shoulder to the glass flask at the left hip.
strap = [
    (-0.364, -0.231, 1.015),
    (-0.263, -0.339, 1.142),
    (-0.113, -0.347, 1.306),
    (0.025, -0.311, 1.522),
    (0.148, -0.242, 1.672),
    (0.225, -0.115, 1.761),
    (0.241, 0.052, 1.765),
    (0.174, 0.232, 1.684),
    (0.075, 0.302, 1.511),
    (-0.106, 0.339, 1.293),
    (-0.313, 0.267, 1.038),
]


def sling(t, w):
    return path(list(map(V, strap)), t) + (0.033 * w) * (X - Z * 0.49 * cos(tau * t))


def slingw(t):
    return mix("Root", "Chest", ease((min(t, 1 - t)) / 0.236))


grid(
    76,
    7,
    lambda t, v: (
        sling(t, 2 * v - 1),
        slingw(t),
        uv(218 + 27 * v, 430 + 12 * cos(t * 2 * pi)),
    ),
    panel,
)
for j in sides:
    tube(lambda t: sling(t, j), 0.005, slingw, leather, 62)
    stitch(lambda t: sling(t, j * 0.83) + F * 0.004 * cos(t * tau), slingw, floss, 88)
ring(
    sling(0.32, 0) + 0.009 * F,
    0.043 * X - 0.024 * Z,
    0.036 * Z + 0.024 * X,
    0.007,
    torso,
    brass,
    8,
)
p = V((-0.344, -0.215, 1.021))
w = group("Belt jar")
c = p + 0.123 * F - 0.197 * Z
arc([p, p + 0.102 * F - 0.039 * Z, c + 0.109 * Z], 0.013, w, leather)
textile(c, 0.094 * X, 0.089 * Y, 0.114 * Z, w, (109, 528), 30, 20)
ring(c, 0.087 * X, 0.102 * Z, 0.009, w, bronze, 35)
oval(c + 0.117 * Z, 0.034 * X, 0.032 * Y, 0.042 * Z, leather, w)
for h in [0.092, 0.111, 0.139]:
    ring(c + h * Z, 0.04 * X, 0.04 * Y, 0.005, w, gold)
oval(c + 0.052 * Z + 0.066 * F - 0.031 * X, 0.013 * X, 0.006 * F, 0.019 * Z, shine, w)
# Keep a selvage and visible mends on the reverse as well.
for i in [0.318, 0.491, 0.509, 0.682]:
    tube(lambda t: jerkin(t, i), 0.005, jw, leather, 36)
    stitch(lambda t: jerkin(t, i + 0.007) + 0.004 * Y, jw, floss, 40)
for i in range(7):
    v = 0.494 + i * 0.024
    tube(
        lambda t: jerkin(0.51 + 0.058 * sin(t * pi), v + 0.068 * t),
        0.004,
        jw(0.55),
        wine,
        10,
        6,
    )
ring(
    sling(0.753, 0) + 0.013 * Y,
    0.048 * X - 0.021 * Z,
    0.033 * Z + 0.016 * X,
    0.005,
    torso,
    bronze,
    8,
)
for j in [0.672, 0.713, 0.803]:
    bead(sling(j, 0) + 0.01 * Y, 0.009, slingw(j), gold)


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
        [0.173, 0.212, 0.22, 0.195, 0.171, 0.111, 0.085, 0.065, 0.078],
        lambda u, v: uv(
            156 + 27 * sin(tau * v),
            488 + 202 * u if u < 0.605 else 660 + 129 * (u - 0.605),
        ),
    )
    for j in [0.535, 0.562, 0.598]:
        tube(lambda t: leg(j, t), 0.008, lw(j), leather, 31)
    p = leg(0.558, 0.25)
    arc(
        [p, p + s * 0.027 * X - 0.022 * Z, p + 0.011 * Y - 0.088 * Z],
        lambda t: 0.012 * (1 - t * 0.72),
        lw(0.558),
        panel,
        8,
        6,
        sampled(141, 573, 12, 27),
    )
    textile(h - 0.033 * Z, 0.093 * X, 0.113 * F, 0.076 * Z, shoe, (146, 691))

    def toe(t, j):
        a = (j - 1.5) * 0.414 + s * 0.29
        d = X * sin(a) + F * cos(a)
        return (
            h
            + d * (0.042 + t * (0.298 - 0.027 * abs(j - 1.5)))
            + Z * (-0.051 - 0.032 * t - 0.012 * sin(t * pi))
        )

    for i in range(4):
        tube(
            lambda t: toe(t, i),
            lambda t: 0.021 + 0.018 * (1 - t) ** 3 + 0.004 * cos(t * 4 * pi),
            shoe,
            panel,
            24,
            11,
            sampled(116, 738, 25, 28),
        )
        textile(toe(1, i), 0.027 * X, 0.034 * F, 0.02765 * Z, shoe, (129, 761))
        if i < 3:

            def web(t, v):
                u = 0.077 + t * (0.768 - 0.204 * sin(v * pi))
                p = toe(u, i).lerp(toe(u, i + 1), v) + Z * 0.006 * sin(v * pi)
                return p, shoe, uv(112 + 18 * v, 731 + 41 * t)

            grid(17, 10, web, panel, True)
            tube(
                lambda v: web(1, v)[0],
                0.006,
                shoe,
                panel,
                18,
                6,
                sampled(126, 753, 19, 14),
            )
    a, k, h = arms[s]
    n = f"Arm.{s}"
    l = f"Forearm.{s}"
    sleeve, sw = limb(
        a + 0.058 * Z,
        k,
        h,
        n,
        l,
        [0.118, 0.157, 0.154, 0.147, 0.133, 0.112, 0.085, 0.074, 0.069],
        lambda u, v: (
            uv(87 + 21 * cos(v * tau), 196 + 118 * u)
            if u < 0.707
            else uv(147 + 33 * cos(v * tau), 340 + 41 * u)
        ),
    )
    textile(a, 0.139 * X, 0.153 * Y, 0.128 * Z, group(n), (92, 201), 24, 14)
    textile(
        a - 0.047 * X * s, 0.152 * X, 0.158 * Y, 0.132 * Z, torso, (159, 211), 24, 15
    )
    for j in [0.22, 0.44, 0.621, 0.664, 0.698]:
        tube(
            lambda t: sleeve(j, t),
            0.014 if j > 0.6 else 0.006,
            sw(j),
            panel,
            32,
            7,
            sampled(104, 311, 16, 31),
        )
    for j in range(35):
        t = rand(0.723, 0.99)
        r = rand(0.003, 0.01)
        textile(sleeve(t, rand(0, 1)), X * r, Y * r, Z * r, sw(t), (168, 351), 7, 5)
    # Four long fingers curl around each handle, free thumb against the rim.
    w = group(f"Hand.{s}")
    palm = h - 0.064 * s * X + 0.025 * F
    textile(palm, 0.105 * X, 0.072 * Y, 0.081 * Z, w, (198, 370), 26, 16)
    for i in range(4):
        p = palm + Z * (i - 1.5) * 0.035
        a = 0.167 - 0.014 * abs(i - 1.6)
        line = [
            p,
            p - 0.057 * s * X + 0.064 * F,
            p - a * 0.72 * s * X + 0.084 * F,
            p - a * s * X + 0.067 * F - 0.011 * Z,
        ]
        arc(
            line,
            lambda t: 0.019 * (1.15 - 0.32 * t),
            w,
            panel,
            18,
            9,
            sampled(178, 347, 21, 24),
        )
        textile(line[-1], 0.019 * X, 0.016 * Y, 0.015 * Z, w, (191, 367))
        for j in [0.42, 0.76]:
            textile(path(line, j), 0.017 * X, 0.018 * Y, 0.017 * Z, w, (173, 373))
    arc(
        [
            palm,
            palm + 0.064 * Z,
            palm + 0.1 * Z - 0.067 * s * X,
            palm + 0.088 * Z - 0.122 * s * X + 0.007 * Y,
        ],
        lambda t: 0.027 - 0.012 * t,
        w,
        panel,
        13,
        9,
        sampled(125, 338, 21, 28),
    )

# Scalloped pearwood leaves and a continuous pleated leather gusset.
outer = group("Board")
inner = group("Bellows")


def leaf(t, r, w):
    length, width = profile(
        [
            (0, 0.041),
            (0.09, 0.062),
            (0.196, 0.135),
            (0.345, 0.181),
            (0.45, 0.154),
            (0.544, 0.078),
            (0.656, 0.044),
            (0.72, 0.052),
        ],
        t,
    )
    return hinge - axis * length + across * width * r + F * ((0.033 + 0.063 * t) * w)


for s in sides:
    w = outer if s == 1 else inner
    grid(
        46,
        27,
        lambda t, v: (leaf(t, 2 * v - 1, s), w, uv(364 + 49 * v, 236 + 42 * t)),
        panel,
        s > 0,
    )
    for j in sides:
        tube(lambda t: leaf(t, j, s), 0.013, w, wood, 44, 9)
        tube(lambda t: leaf(t, j * 0.924, s) + F * 0.003 * s, 0.004, w, bronze, 45, 7)
        for i in range(8):
            bead(leaf(0.117 + i * 0.104, j * 0.887, s) + F * 0.008 * s, 0.008, w, brass)
    for t in [0, 1]:
        tube(lambda v: leaf(t, 2 * v - 1, s), 0.012, w, wood, 16)
for j in sides:

    def gusset(t, v):
        u = 0.92 * t
        edge = leaf(u, j, 2 * v - 1)
        edge += across * j * (0.019 * sin(pi * v * 6) * (0.34 + 0.66 * t))
        return edge, mix("Bellows", "Board", v), uv(310 + 33 * v, 373 - 24 * t)

    grid(46, 36, gusset, panel, j < 0)
    for i in [1, 5, 9]:
        tube(lambda t: gusset(t, i / 12)[0], 0.005, gusset(0, i / 12)[1], wine, 34)
for j in range(7):
    arc(
        [
            leaf(0.347, -0.8, 1),
            leaf(0.329 + 0.012 * j, 0, 1) + 0.006 * F,
            leaf(0.347, 0.8, 1),
        ],
        0.002,
        outer,
        copper,
        14,
    )
for d in [0.087, 0.069, 0.043]:
    ring(leaf(0.465, 0, 1) + 0.005 * F, axis * d, across * d, 0.0033, outer, gold, 32)
for j in range(8):
    a = j * pi / 4
    c = leaf(0.465, 0, 1) + 0.006 * F
    arc([c, c + 0.07 * (cos(a) * axis + sin(a) * across)], 0.0025, outer, bronze, 7)


def nozzle(t):
    return hinge + axis * (0.215 * t - 0.024)


tube(
    nozzle,
    lambda t: mesh.smooth([0.046, 0.053, 0.042, 0.032, 0.024, 0.031, 0.043], t * 6),
    inner,
    brass,
    31,
    24,
)
for t, r in [
    (0, 0.048),
    (0.191, 0.055),
    (0.294, 0.049),
    (0.866, 0.034),
    (0.992, 0.044),
]:
    ring(nozzle(t), across * r, F * r, 0.006, inner, gold, 23)
oval(nozzle(0.993), 0.039 * across, 0.038 * F, 0.002 * axis, ink, inner)
# Exhaled vapour is wound from three tapering filaments.
mist = finish("Stray vapour", (0.32, 0.56, 0.63), 0.21, 0.324)
for i in range(3):

    def spiral(t):
        a = t * 9.6 + tau * i / 3
        return F * 1.51 * t + (0.016 + 0.192 * t) * (X * cos(a) + Z * sin(a))

    tube(spiral, lambda t: 0.003 + 0.012 * sin(t * pi), group("Exhale"), mist, 57, 7)
    for j in range(8):
        p = spiral((j + 0.42) / 8) + V((rand(-0.021, 0.021), 0, 0.022))
        bead(p, rand(0.009, 0.022), group("Exhale"), shine)
mesh.finish("Merrit Knoxall")

counts = dict(Idle=120, Move=42, Attack=82, Hit=22, Victory=94, Yield=76)


def pose(name, t, p, key, beat):
    f = round(counts[name] * t)

    def cue(a, b, c, d):
        return beat("Attack", a / 82, b / 82, c / 82, d / 82)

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
            - 0.189 * tired,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.174 * cos(phase) * F + 0.128 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.19 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    chest_turn = (
        Q(
            Z,
            0.059 * breath
            + 0.156 * step * sin(p)
            + 0.127 * gasp
            - 0.133 * turn
            + 0.154 * sink
            - 0.205 * hit
            + 0.115 * echo
            + 0.086 * trophy,
        )
        @ Q(
            X,
            0.029 * breath
            + 0.119 * step
            - 0.131 * gasp
            + 0.059 * turn
            - 0.225 * hit
            + 0.119 * echo
            - 0.096 * trophy
            + 0.272 * bow
            + 0.197 * tired,
        )
        @ Q(F, 0.067 * gasp + 0.089 * hit - 0.262 * tired)
    )
    key("Chest", chest_turn)
    key(
        "Head",
        Q(
            Z,
            -0.138 * breath - 0.147 * gasp + 0.11 * turn + 0.193 * hit - 0.18 * trophy,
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
            + 0.108 * tired,
        ),
    )
    frame = round(t * counts[name])
    intake = cue(2, 22, 24, 39)
    expel = cue(21, 40, 44, 68)
    pump = cue(30, 41, 47, 68)
    wave = cue(32, 41, 42, 52)
    blink = (
        beat("Idle", 0.437, 0.455, 0.47, 0.493)
        + beat("Hit", 0.01, 0.18, 0.26, 0.44)
        + cue(28, 31, 33, 36)
    )
    for s in sides:
        key(f"Lid.{s}", Q(X, 0.36 * blink + 0.09 * intake + 0.195 * tired))
    key(
        "Belt jar",
        Q(X, 0.069 * breath + 0.211 * step * cos(p) - 0.334 * hit + 0.21 * turn)
        @ Q(Y, 0.122 * sin(p) + 0.26 * hit),
    )
    key("Sack", Q(X, -0.028 * breath + 0.048 * tired))
    b = rig.pose.bones["Sack"]
    inflation = (
        0.057 * breath + 0.261 * intake - 0.123 * pump + 0.169 * trophy - 0.044 * hit
    )
    b.scale = (1 + inflation * 0.59, 1 + inflation, 1 + inflation * 0.561)
    b.keyframe_insert("scale", frame=frame)
    # Tip the hinge down and turn the nozzle into the centre lane before
    # the two boards squeeze shut. Pull the leading arm with its handle.
    orient = Q(
        Z, -1.445 * expel + 0.04 * breath + 0.058 * step * cos(p) - 0.086 * hit
    ) @ Q(Y, 0.731 * expel + 0.06 * breath - 0.172 * trophy + 0.094 * tired)
    hinge_shift = V(
        (
            0.022 * breath - 0.239 * expel - 0.031 * hit,
            0.031 * intake - 0.512 * expel + 0.074 * hit,
            0.022 * breath - 0.242 * expel + 0.075 * trophy - 0.098 * tired,
        )
    )
    opening = Q(
        across,
        0.036 * breath + 0.169 * intake - 0.174 * pump + 0.066 * trophy - 0.093 * tired,
    )

    def grip(s, h):
        return (
            hinge + hinge_shift + orient @ ((opening if s < 0 else Q()) @ (h - hinge))
        )

    for _ in range(3):
        for s, (a, k, h) in arms.items():
            start = chest + chest_turn @ (a - chest)
            d = grip(s, h) - start
            hinge_shift -= d.normalized() * max(
                0, d.length - (a - k).length - (h - k).length + 0.003
            )
    key("Bellows", orient, hinge_shift)
    key("Board", opening)
    for s, (a, k, h) in arms.items():
        origin = chest + chest_turn @ (a - chest)
        top, bottom, slide = solve(
            a, k, h, origin, grip(s, h), s * X * 0.74 + Y * 0.21 - Z
        )
        key(f"Arm.{s}", chest_turn.inverted() @ top, chest_turn.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}")
    tip = hinge + hinge_shift + orient @ (nozzle(1) - hinge)
    key("Exhale", Q(F, frame * 0.22 * wave) @ F.rotation_difference(orient @ axis), tip)
    b = rig.pose.bones["Exhale"]
    b.scale = (0.0001 + wave,) * 3
    b.keyframe_insert("scale", frame=frame)


bake(rig, tuple(counts.values()), pose)
