"""Fog Loaner • Repossess Outline. Blender 4.3 -- model.glb."""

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
    "Fog Loaner", bpy.data.armatures.new("Reed Coven")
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
rng = random.Random(4077)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0.044, 1.248))
head = V((0, -0.37, 2.457))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
cord = {}
for s in sides:
    hip = V((s * 0.147, 0.037, 1.103))
    knee = V((s * 0.308, -0.128 + s * 0.057, 0.605))
    ankle = V((s * 0.329, 0.044 + s * 0.141, 0.128))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle + 0.161 * F, f"Shin.{s}")
    shoulder = V((s * 0.274, 0.078, 1.947 + 0.039 * s))
    elbow = V((-0.508, -0.123, 1.453)) if s < 0 else V((0.55, 0.036, 1.535))
    wrist = V((-0.628, -0.564, 1.637)) if s < 0 else V((0.743, -0.242, 1.217))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist + 0.118 * F, "Root")
    joint(f"Skirt.{s}", hip, hip - 0.671 * Z, "Root")
    for i in range(3):
        c = wrist + V(
            (s * (i - 1) * 0.072, -0.192 + 0.037 * abs(i - 1), -0.017 - 0.196 * (s > 0))
        )
        cord[s, i] = c
        joint(f"Cord.{s}.{i}", c, c - 0.425 * Z, f"Hand.{s}")
joint("Debtor", V((0, -0.334, 1.559)), V((0, -0.334, 1.826)), "Chest")
joint("Reclaim", V((0, -0.334, 1.559)), V((0, -0.731, 1.559)), "Root")

mesh.sculpt()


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


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


H = group("Head")
torso = group("Chest")
waist = group("Root")
panel = mesh.front = finish("Soaked willow", (0.074, 0.048, 0.029), 0.257, 0.52)
rush = finish("Rush", (0.175, 0.107, 0.056), 0.4, 0.469)
rootlet = finish("Old gold", (0.357, 0.224, 0.119), 0.657, 0.394)
leaf = finish("Peat", (0.043, 0.037, 0.019), 0.18, 0.517)
lichen = finish("Bog myrtle", (0.113, 0.097, 0.04), 0.316, 0.531)
shade = finish("Outline", (0.003, 0.008, 0.007), 0.21, 0.391)
silk = finish("Hemp", (0.253, 0.187, 0.091), 0.091, 0.56)
pith = finish("Borrowed light", (0.447, 0.758, 0.579), glow=1.83)
gleam = finish("Marshlight", (0.123, 0.273, 0.193), glow=0.57)
glass = finish("Brackish glass", (0.051, 0.084, 0.071), 0.381, 0.366, 0.39)
horn = finish("Beetle shell", (0.092, 0.073, 0.047), 0.36, 0.349)


# Speckled vapour, carried in the glass.
def vapour():
    m = finish("Dawn mist", (0.24, 0.31, 0.221), 0.339, 0.277)
    m.use_nodes = True
    t = m.node_tree
    bs = t.nodes["Principled BSDF"]
    im = bpy.data.images.new("Cage", width=512, height=512)
    y, x = np.mgrid[:512, :512] / 512
    f = np.zeros_like(x)
    for i in range(35):
        k = 1 + i // 3
        f += (
            np.sin(
                tau
                * (
                    x * rng.randint(-k, k)
                    + y * k
                    + 0.025 * k * np.cos(tau * (x * 5 + y * 3))
                    + 0.03 * k * np.sin(tau * (x * 12 - y * 7))
                    + rand(0, 1)
                )
            )
            / k**0.7
        )
    rgba = np.ones((512, 512, 4), np.float32)
    rgba[:, :, :3] = np.clip(
        (0.48 + 0.09 * f[:, :, None]) * (0.687, 0.93, 0.78), 0.05, 1
    )
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = im
    for l in ["Base Color", "Emission Color"]:
        t.links.new(tex.outputs[0], bs.inputs[l])
    bs.inputs["Emission Strength"].default_value = 0.625
    return m


mist = vapour()


def blade(a, b, w, axis, width, m, bend=0.012):
    def mid(t):
        return a.lerp(b, t) + bend * sin(pi * t) * axis.cross((b - a).normalized())

    def point(t, v):
        d = (v - 0.5) * 2
        return (
            mid(t)
            + axis
            * width
            * sin(0.094 + 3.047 * t) ** 0.624
            * d
            * (1 + 0.073 * sin(29 * t))
            + axis.cross((b - a).normalized()) * width * 0.22 * d * d
        )

    grid(11, 4, lambda t, v: (point(t, v), w, (t, v)), m)
    tube(mid, lambda t: 0.0038 * (1.02 - t), w, rush, 11, 5)


def cage(t, v, d=0):
    r, y = profile(
        [
            (0.131, 0.159),
            (0.283, 0.27),
            (0.34, 0.323),
            (0.371, 0.349),
            (0.365, 0.336),
            (0.327, 0.302),
            (0.289, 0.243),
            (0.211, 0.178),
            (0.107, 0.12),
        ],
        t,
    )
    return V(
        ((r + d) * sin(tau * v), 0.024 - (y + d) * cos(tau * v), 1.032 + t * 1.176)
    )


grid(55, 87, lambda t, v: (cage(t, v), torso, (v, t)), mist)
for j in range(-12, 12):
    if abs(j) < 3 or abs(j) > 9:
        continue
    for i in [-1, 1]:
        tube(
            lambda t: cage(t, j / 24 + i * 0.004 + 0.002 * sin(12 * t + j), 0.016),
            0.011,
            torso,
            panel if i == -1 else rush,
            31,
            6,
        )
    for k in range(1, 11):
        t = k / 11
        c = cage(t, j / 24, 0.018)
        v = tau * j / 24
        for n in [-1, 1]:
            ring(c + Z * 0.006 * n, 0.026 * X, 0.025 * Y, 0.0047, torso, silk, 11, 5)
for j in range(13):
    for i in [-1, 1]:
        start = 0.122 if j in range(3, 10) else 0
        tube(
            lambda t: cage(
                0.039 + j * 0.077 + 0.005 * i + 0.009 * sin(t * 16),
                start + t * (1 - 2 * start),
                0.024,
            ),
            0.008,
            torso,
            rush if i == 1 else panel,
            46,
        )
# Rounded brass-framed hatch at the back.
for s in sides:
    for i in [-1, 1]:
        tube(
            lambda t: cage(0.103 + 0.779 * t, 0.5 + s * 0.101 + i * 0.004, 0.052),
            0.009,
            torso,
            rootlet,
            19,
        )
        tube(
            lambda t: cage(0.493 + s * 0.39 + i * 0.004, 0.399 + 0.201 * t, 0.052),
            0.009,
            torso,
            rootlet,
            19,
        )
    c = cage(0.493 + s * 0.24, 0.404, 0.052)
    oval(c, 0.026 * X, 0.024 * Y, 0.055 * Z, horn, torso)
    for i in [-1, 1]:
        ring(c + i * 0.027 * Z, 0.031 * X, 0.029 * Y, 0.005, torso, rootlet)
c = cage(0.51, 0.599, 0.058)
ring(c, 0.043 * X, 0.053 * Z, 0.011, torso, rootlet)
oval(c - 0.055 * Z, 0.037 * X, 0.023 * Y, 0.047 * Z, horn, torso)
bead(c + 0.021 * Y - 0.046 * Z, 0.011, torso, shade)

# Bundle bends forward over the body, binding the six mask panels.
neckpoints = [
    V((0, 0.038, 2.029)),
    V((0, -0.014, 2.256)),
    V((0, -0.131, 2.422)),
    V((0, -0.262, 2.485)),
    head,
]


def neck(t, v):
    a = path(neckpoints, min(1, t + 0.001)) - path(neckpoints, max(0, t - 0.001))
    r = 0.153 - 0.079 * sin(pi * t * 0.81)
    return path(neckpoints, t) + r * (
        X * sin(tau * v) + X.cross(a.normalized()) * cos(tau * v)
    )


def nw(t):
    return mix("Chest", "Head", ease((t - 0.262) / 0.65))


grid(25, 18, lambda t, v: (neck(t, v), nw(t), (t, v)), panel)
for i in range(15):
    tube(
        lambda t: neck(t, i / 15 + 0.061 * t + 0.013 * cos(10 * t + i)),
        rand(0.011, 0.018),
        nw,
        [rush, panel, leaf][i % 3],
        24,
    )
for i in range(3):
    for j in range(3):
        t = 0.101 + 0.261 * i + 0.024 * j
        tube(
            lambda v: neck(t, v).lerp(path(neckpoints, t), -0.188),
            0.007,
            nw(t),
            silk if j == 1 else panel,
            34,
        )


def mask(t, v, d=0):
    rx, ry, y = profile(
        [
            (0.004, 0.003, -0.238),
            (0.032, 0.035, -0.212),
            (0.072, 0.067, -0.181),
            (0.115, 0.104, -0.147),
            (0.134, 0.144, -0.104),
            (0.144, 0.158, -0.067),
            (0.121, 0.131, -0.052),
            (0.071, 0.078, -0.061),
            (0.001, 0.002, -0.072),
        ],
        t,
    )
    a = v * tau
    return head + V(((rx + d) * sin(a), y - (ry + d) * cos(a), -0.502 + 0.661 * t))


grid(53, 47, lambda t, v: (mask(t, v), H, (v, t)), shade)
for j in range(-11, 11):

    def gap(t):
        return 0.039 * sin(pi * max(0, min(1, (t - 0.323) / 0.429))) ** 0.81

    def cover(t, v, d=0):
        u = (j + v) / 22
        return mask(t, u + (1 if j >= 0 else -1) * gap(t) * (1 - abs(2 * u)), 0.004 + d)

    grid(
        36,
        5,
        lambda t, v: (cover(t, v, 0.004 * sin(v * pi)), H, (t, v)),
        [horn, panel, rush, horn][j % 4],
    )
    tube(
        lambda t: cover(t, 0.03, 0.004),
        0.0033,
        H,
        rootlet if j % 4 == 0 else panel,
        28,
        5,
    )
    for i in range(6):
        t = 0.199 + 0.109 * i + 0.019 * sin(j)
        arc(
            [
                cover(t, 0.04, 0.006),
                cover(t + 0.057, 0.51, 0.009),
                cover(t + 0.088, 0.96, 0.007),
            ],
            0.0027,
            H,
            rush,
            5,
            4,
        )
for s in sides:
    for i in range(2):

        def ridge(t):
            return mask(t, s * (0.18 + 0.019 * i + 0.07 * sin(pi * t)), 0.014)

        tube(ridge, 0.007, H, panel, 33)
        for j in range(9):
            t = 0.314 + j * 0.075
            a = ridge(t)
            arc(
                [a, a + 0.019 * s * X + 0.013 * Z, a + 0.041 * s * X + 0.051 * Z],
                lambda u: 0.006 * (1.01 - u),
                H,
                rush,
                7,
                5,
            )
    for i in range(4):
        c = mask(0.41 + i * 0.063, s * 0.162)
        d = c + V((0.019 * s, -0.028, -rand(0.174, 0.268)))
        arc([c, d], lambda t: 0.005 * (1.03 - t), H, leaf)
        bead(d, 0.004, H, glass)

# Bound shoulder scales, loose skirt and the two sheaves under the hatch.
for s in sides:
    for j in range(9):
        v = s * (0.171 + j * 0.037)
        a = cage(0.991, v, 0.003)
        b = cage(0.537 + 0.131 * rand(-1, 1), v + 0.032 * s, 0.112)
        u = X * cos(tau * v) + Y * sin(tau * v)
        blade(a, b, torso, u, 0.081, leaf, -0.061)
        blade(
            a,
            cage(0.712 + rand(-0.054, 0.054), v, 0.117),
            torso,
            u,
            0.073,
            horn,
            -0.036,
        )
        blade(
            a,
            cage(0.784 + rand(-0.046, 0.031), v - 0.023 * s, 0.104),
            torso,
            u,
            0.057,
            panel,
            -0.044,
        )
    for j in range(15):
        v = s * (0.041 + 0.443 * j / 14)
        r = rand(0.243, 0.365)
        u = X * cos(tau * v) + Y * sin(tau * v)
        z = 0.179 + 0.568 * (abs(sin(tau * v))) ** 1.9 + 0.067 * rand(-1, 1)
        a = cage(0.122, v, -0.037)
        b = V((r * sin(tau * v), -r * cos(tau * v) + 0.188, z))
        w = group(f"Skirt.{s}")
        blade(a, b, w, u, 0.052, leaf if j % 3 else lichen, -0.052)
        blade(a, a.lerp(b, 0.68) + 0.034 * u, w, u, 0.062, horn, -0.079)
        blade(a, a.lerp(b, 0.38) - 0.024 * u, w, u, 0.066, panel, -0.098)
        if j % 3 == 1:
            tube(
                lambda t: a.lerp(b, t) + 0.031 * u * sin(t * 7),
                lambda t: 0.008 * (1.03 - t),
                w,
                rush,
                17,
            )
for j in range(5):
    a = cage(0.092, (j - 2) * 0.019)
    b = a + (0.197 + 0.088 * (j % 3)) * F - 0.456 * Z
    blade(a, b, group("Hem"), X, 0.034, horn, 0.065)


# Mist silhouettes have depth and a pale outline on the face of the glass.
def doll(c, h, w, rim, ry=1):
    def p(x, y, z):
        return c + h * V((x, y * ry, z))

    oval(p(0, 0, 0.39), h * 0.084 * X, h * 0.081 * ry * Y, h * 0.107 * Z, shade, w)
    oval(p(0, 0, 0.116), h * 0.121 * X, h * 0.089 * ry * Y, h * 0.208 * Z, shade, w)
    oval(p(0, 0, -0.072), h * 0.111 * X, h * 0.069 * ry * Y, h * 0.099 * Z, shade, w)
    for s in sides:
        arm = [
            p(x * s, 0, z)
            for x, z in [
                (0.041, 0.231),
                (0.139, 0.18),
                (0.164, 0.026),
                (0.188, -0.123),
                (0.189, -0.175),
            ]
        ]
        arc(arm, lambda t: h * (0.047 - 0.026 * t), w, shade, 18, 9)
        leg = [
            p(x * s, 0, z)
            for x, z in [
                (0.053, -0.06),
                (0.075, -0.272),
                (0.081, -0.468),
                (0.102, -0.492),
            ]
        ]
        arc(leg, lambda t: h * (0.064 - 0.037 * t), w, shade, 15, 9)
        edge = [
            p(x * s, -0.045, z)
            for x, z in [
                (0, 0.498),
                (0.064, 0.462),
                (0.083, 0.382),
                (0.055, 0.298),
                (0.06, 0.263),
                (0.165, 0.194),
                (0.192, 0.027),
                (0.206, -0.168),
                (0.171, -0.173),
                (0.132, 0.021),
                (0.112, -0.112),
                (0.114, -0.318),
                (0.126, -0.492),
                (0.061, -0.499),
                (0.022, -0.284),
                (0, -0.127),
            ]
        ]
        arc(edge, h * 0.0047, w, rim, 52, 5)


for s in sides:
    doll(V((s * 0.132, -0.306, 1.617 + 0.098 * s)), 0.357, torso, gleam, 0.46)
    doll(V((s * 0.093, 0.364, 1.604 - 0.087 * s)), 0.371, torso, gleam, 0.48)
doll(V((0, -0.294, 1.857)), 0.364, torso, gleam, 0.42)
doll(V((0, -0.359, 1.559)), 0.497, group("Debtor"), pith, 0.531)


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
            + 0.0017 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.0012 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), panel)
    return point, weights


def sheaf(a, k, h, j, l, r):
    f, g = limb(a, k, h, j, l, r, lambda t, v: (t, v))
    for i in range(11):
        tube(
            lambda t: f(t, i / 11 + 0.011 * sin(19 * t + i) + 0.081 * t),
            lambda t: 0.009 + 0.002 * sin(31 * t + i),
            g,
            [rush, leaf, horn][i % 3],
            29,
            5,
        )
    for i in [0.091, 0.466, 0.887]:
        for n in range(4):
            t = i + n * 0.013
            tube(
                lambda v: f(t + 0.011 * sin(v * tau + n), v).lerp(
                    path([a, k, h], t), -0.189
                ),
                0.0064,
                g(t),
                silk if n % 2 else rush,
                21,
                5,
            )


for s in sides:
    a, k, h = legs[s]
    sheaf(
        a,
        k,
        h,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.082, 0.078, 0.066, 0.059, 0.062, 0.053, 0.047, 0.036, 0.034],
    )
    w = group(f"Foot.{s}")
    for j in range(-2, 3):
        b = h + V((s * j * 0.047, -0.233 + 0.039 * abs(j), -0.111))
        arc(
            [
                h + 0.054 * Z,
                h + 0.018 * j * X - 0.041 * Z,
                b + 0.068 * Y + 0.017 * Z,
                b,
            ],
            lambda t: 0.019 - 0.008 * t,
            w,
            panel if j % 2 else rush,
            17,
            8,
        )
        oval(b - 0.008 * Z, 0.013 * X, 0.029 * Y, 0.0087 * Z, horn, w)
        arc(
            [h + 0.03 * Z, b + 0.099 * Y + 0.051 * Z, b + 0.009 * Z],
            lambda t: 0.006 * (1.04 - t),
            w,
            rootlet,
            9,
        )
    arc(
        [h + 0.061 * Z, h + 0.066 * Y - 0.054 * Z, h + 0.129 * Y - 0.112 * Z],
        lambda t: 0.019 - 0.013 * t,
        w,
        horn,
        16,
    )
    a, k, h = arms[s]
    sheaf(
        a,
        k,
        h,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.078, 0.064, 0.049, 0.046, 0.047, 0.042, 0.038, 0.032, 0.034],
    )
    oval(a, 0.091 * X, 0.087 * Y, 0.09 * Z, horn, group(f"Arm.{s}"))

for s in sides:
    h = arms[s][2]
    w = group(f"Hand.{s}")
    palm = h + 0.066 * F - 0.057 * (s > 0) * Z
    oval(palm, 0.077 * X, 0.064 * Y, 0.048 * Z, horn, w)
    arc(
        [
            h,
            palm - 0.064 * s * X,
            palm - 0.109 * s * X + 0.071 * F,
            palm - 0.082 * s * X + 0.127 * F,
        ],
        lambda u: 0.025 - 0.019 * u,
        w,
        rush,
    )
    for i in range(3):
        c = cord[s, i]
        path1 = [
            h,
            palm + 0.041 * s * (i - 1) * X,
            c + 0.043 * Y + 0.072 * Z,
            c,
            c - 0.024 * Y + 0.028 * Z,
        ]
        arc(path1, lambda u: 0.023 - 0.018 * u, w, rush if i % 2 else panel, 17, 7)
        for j in [1, 2, 3]:
            bead(path1[j], 0.02 - j * 0.002, w, horn)
        q = group(f"Cord.{s}.{i}")
        d = [0.239, 0.477, 0.327][i] + 0.097 * (s < 0)
        b = c - d * Z
        for n in sides:
            tube(
                lambda t: c
                - t * d * Z
                + 0.004 * n * (X * cos(t * 45) + Y * sin(t * 45)),
                0.0037,
                q,
                silk,
                29,
                4,
            )
        for j in range(3):
            bead(c - (d - 0.115 - j * 0.042) * Z, 0.017 - j * 0.002, q, horn)
        ring(c, 0.023 * X, 0.029 * Z, 0.006, q, rootlet, 15, 5)
        r = 0.055 + 0.007 * i
        oval(b, r * X, r * Y, r * 1.398 * Z, glass, q)
        for j in range(7):
            u = X * cos(tau * j / 7) + Y * sin(tau * j / 7)
            v = Z.cross(u)
            arc(
                [
                    b + 0.112 * Z,
                    b + 0.056 * Z + 0.045 * u,
                    b + r * u,
                    b - 0.059 * Z + 0.051 * u,
                    b - 0.118 * Z,
                ],
                0.0056,
                q,
                rush,
                18,
            )
            blade(b + 0.076 * Z, b - 0.037 * Z + 0.068 * u, q, v, 0.021, horn, -0.021)
        arc(
            [b - 0.089 * Z, b - 0.114 * Z, b - 0.167 * Z],
            lambda t: 0.012 * (1.02 - t),
            q,
            horn,
        )
        bead(b - 0.119 * Z, 0.008, q, gleam)

# Cast the recovered outline across the mire.
w = group("Reclaim")
for i in range(3):
    a = V((0.097 * sin(4 * i), -1.156 - 0.903 * i, 1.42 - 0.186 * i))
    r = 0.344 + 0.091 * i
    ring(a, r * X, 1.73 * r * Z, 0.009, w, pith, 46)
    for s in sides:
        tube(
            lambda t: a
            + X * (s * r * cos(pi * t))
            + (1.85 * r * sin(pi * t)) * Z
            + 0.154 * F * sin(9 * t),
            0.006,
            w,
            gleam,
            25,
        )
    if i == 2:
        doll(a, 1.471, w, pith)
    for j in range(11):
        k = tau * j / 11
        c = a + r * (X * sin(k) + 1.73 * Z * cos(k))
        arc(
            [c + 0.133 * Y, c, c + rand(0.083, 0.205) * F],
            lambda t: 0.011 * (1.01 - t),
            w,
            gleam,
            5,
            4,
        )

mesh.finish("Hatch of the many")
counts = dict(Idle=132, Move=54, Attack=97, Hit=28, Victory=114, Yield=91)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 97, b / 97, c / 97, d / 97)

    step = float(name == "Move")
    inhale = cue(1, 21, 31, 49)
    sweep = cue(11, 25, 40, 67)
    vent = cue(29, 49, 49.01, 75)
    recover = cue(53, 65, 75, 97)
    hit = beat("Hit", 0, 0.243, 0.328, 0.761)
    back = beat("Hit", 0.287, 0.517, 0.651, 1)
    trace = beat("Victory", 0.021, 0.324, 0.613, 0.961)
    listen = beat("Victory", 0.284, 0.546, 0.678, 0.902)
    kneel = beat("Yield", 0.019, 0.799)
    bow = beat("Yield", 0.23, 0.957)
    breath = sin(p)
    offset = V(
        (
            0.017 * breath
            + 0.041 * step * cos(p)
            - 0.055 * inhale
            + 0.037 * vent
            + 0.041 * hit,
            -0.008 * breath
            + 0.089 * inhale
            - 0.171 * vent
            + 0.154 * recover
            + 0.075 * hit,
            -0.009
            - 0.008 * breath
            - 0.037 * step
            - 0.018 * step * cos(2 * p)
            - 0.061 * inhale
            - 0.093 * vent
            - 0.054 * back
            - 0.057 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + 0.206 * step * cos(phase) * F + 0.12 * swing**2 * Z
        upper, lower, slide = solve(a, k, h, a + offset, to, F + 0.13 * s * X)
        clearance = max(clearance, ((upper @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", upper, slide)
        key(f"Shin.{s}", upper.inverted() @ lower)
        key(f"Foot.{s}", lower.inverted())
    key("Hem", Q(X, -max(0, clearance - 0.095) * 1.58))
    turn = Q(
        Z,
        0.012
        + 0.051 * breath
        + 0.103 * step * cos(p)
        + 0.264 * inhale
        - 0.128 * vent
        - 0.317 * hit
        - 0.173 * trace,
    ) @ Q(
        X,
        0.031
        + 0.036 * cos(p)
        + 0.051 * step
        - 0.193 * inhale
        + 0.229 * vent
        - 0.295 * hit
        + 0.177 * back
        - 0.148 * trace
        + 0.39 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.249
            + 0.126 * breath
            + 0.414 * inhale
            - 0.357 * vent
            + 0.231 * hit
            - 0.417 * trace,
        )
        @ Q(
            X,
            -0.043
            + 0.057 * cos(p)
            - 0.286 * inhale
            + 0.139 * vent
            - 0.342 * trace
            + 0.311 * bow,
        ),
    )
    key(
        "Debtor",
        Q(Z, 0.152 * sin(p) + 0.494 * inhale - 0.243 * vent + 0.129 * hit),
        V(
            (
                0.017 * sin(p),
                -0.024 * inhale - 0.144 * vent + 0.017 * back,
                0.014 * cos(p) + 0.039 * inhale - 0.031 * vent,
            )
        ),
    )
    key("Reclaim", Q())
    b = rig.pose.bones["Reclaim"]
    b.scale = V((1, 1, 1)) * (0.0001 + cue(33, 49, 49.01, 72))
    b.keyframe_insert("scale", frame=round(t * counts[name]))
    for s, (a, k, h) in arms.items():
        key(
            f"Skirt.{s}",
            Q(
                Y,
                -s
                * (
                    0.041
                    + 0.021 * cos(p)
                    + 0.053 * step
                    + 0.094 * vent
                    + 0.073 * kneel
                    + 0.031 * inhale
                ),
            )
            @ Q(X, 0.051 * sin(p + s) - 0.167 * step * cos(p) * s - 0.071 * hit),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = Q(
                Y, 0.021 + 0.051 * breath - 0.073 * step - 0.273 * inhale + 0.298 * vent
            ) @ Q(
                X,
                -0.078
                + 0.046 * breath
                - 0.202 * step * sin(p)
                - 0.479 * inhale
                + 0.286 * vent
                - 0.237 * hit
                - 0.415 * kneel
                - 0.278 * trace,
            )
            disp = V(
                (
                    0.067 * breath
                    + 0.078 * step
                    + 0.069 * inhale
                    + 0.196 * vent
                    - 0.177 * hit
                    + 0.161 * trace,
                    -0.025 * breath
                    - 0.129 * step * cos(p)
                    + 0.169 * inhale
                    - 0.412 * vent
                    + 0.117 * hit
                    - 0.137 * kneel,
                    0.048 * breath
                    + 0.093 * step
                    + 0.562 * inhale
                    + 0.051 * vent
                    + 0.132 * hit
                    - 0.151 * back
                    + 0.838 * trace
                    - 0.154 * kneel,
                )
            )
        else:
            hand = Q(Z, 0.13 * breath + 0.247 * inhale - 0.303 * vent) @ Q(
                X,
                0.064 * step
                - 0.681 * inhale
                - 0.736 * vent
                - 0.473 * hit
                - 0.861 * trace
                - 0.393 * bow,
            )
            disp = V(
                (
                    0.037 * breath
                    + 0.061 * step
                    + 0.364 * inhale
                    - 0.235 * vent
                    + 0.178 * hit
                    - 0.091 * trace,
                    -0.079 * breath
                    + 0.119 * step * cos(p)
                    - 0.257 * inhale
                    - 0.777 * vent
                    - 0.264 * hit
                    - 0.531 * kneel
                    - 0.421 * trace,
                    0.063 * breath
                    + 0.067 * step
                    + 0.734 * inhale
                    + 0.433 * vent
                    + 0.271 * hit
                    + 0.655 * trace
                    + 0.243 * kneel,
                )
            )
        d = h + disp - start
        target = (
            h
            + disp
            - d.normalized()
            * max(0, d.length - (a - k).length - (h - k).length + 0.002)
        )
        top, bottom, slide = solve(
            a, k, h, start, target, s * 0.824 * X + 0.57 * Y - 0.558 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", hand, target - h)
        for i in range(3):
            a1 = (
                0.131 * sin(p + 0.6 * i)
                + 0.329 * step * cos(p + i * 0.44) * s
                + 0.272 * inhale
                - 0.611 * cue(28 + i * 3, 45 + i * 4, 53 + i * 3, 71 + i * 4)
                + 0.316 * recover
                - 0.136 * trace
                + 0.208 * hit
            )
            a2 = (
                0.153 * (i - 1)
                + 0.039 * cos(p + i)
                + 0.248 * s * hit
                + 0.181 * inhale
                - 0.169 * vent
            )
            key(f"Cord.{s}.{i}", hand.inverted() @ Q(X, a1) @ Q(Y, -s * a2))


bake(rig, tuple(counts.values()), pose)
