"""Snuffcap • Extinguish. Blender 4.3 -- model.glb."""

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
    "Snuffcap", bpy.data.armatures.new("Votive Snuffers")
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
rng = random.Random(4199)
rand = rng.uniform
root = V((0, 0.191, 0.294))
chest = V((0, -0.106, 0.339))
head = V((0, -0.379, 0.369))
nose = head + 0.279 * F - 0.046 * Z
bell = head + 0.013 * Y + 0.016 * Z
loop = bell + 0.819 * Y + 0.516 * Z
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.223 * F, "Chest")
joint("Nose", nose, nose + 0.048 * F, "Head")
joint("Jaw", head - 0.046 * Z, head + 0.219 * F - 0.071 * Z, "Head")
joint("Bell", bell, bell + 0.311 * Z, "Head")
joint("Ribbon", loop, loop - 0.413 * Z, "Bell")
joint("Fringe", loop - 0.287 * Z, loop - 0.478 * Z, "Ribbon")
legs = {}
for s in sides:
    for e in sides:
        if e > 0:
            a = V((s * 0.143, -0.191, 0.338))
            k = V((s * 0.284, -0.101, 0.193))
            h = V((s * 0.299, -0.336 + s * 0.043, 0.089))
        else:
            a = V((s * 0.123, 0.265, 0.282))
            k = V((s * 0.207, 0.169, 0.163))
            h = V((s * 0.192, 0.372 + s * 0.039, 0.071))
        l = f"{e}.{s}"
        legs[e, s] = a, k, h
        joint(f"Upper.{l}", a, k, "Chest" if e > 0 else "Root")
        joint(f"Lower.{l}", k, h, f"Upper.{l}")
        joint(f"Paw.{l}", h, h + 0.136 * F, f"Lower.{l}")
        if e > 0:
            for j in range(4):
                p = h + 0.107 * F + 0.045 * (j - 1.5) * X
                joint(f"Claw.{s}.{j}", p, p + 0.089 * F, f"Paw.{l}")
trail = [
    V(v)
    for v in [
        (0, 0.348, 0.25),
        (0.031, 0.494, 0.187),
        (0.096, 0.631, 0.152),
        (0.101, 0.741, 0.117),
        (0.043, 0.864, 0.091),
    ]
]
for j in range(4):
    joint(
        "Tail" if j == 0 else f"Tail.{j}",
        trail[j],
        trail[j + 1],
        "Root" if j == 0 else ("Tail" if j == 1 else f"Tail.{j-1}"),
    )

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
B = group("Bell")
copper = finish("Copper", (0.352, 0.131, 0.049), 0.717, 0.348)
rust = finish("Verdigris", (0.041, 0.126, 0.111), 0.461, 0.547)
gold = finish("Rivet", (0.462, 0.227, 0.127), 0.772, 0.323)
rope = finish("Twine", (0.147, 0.049, 0.026), 0.233, 0.49)
red = finish("Ribbon", (0.192, 0.009, 0.006), 0.019, 0.563)
fray = finish("Fray", (0.344, 0.043, 0.021), 0.071, 0.616)
horn = finish("Horn", (0.241, 0.137, 0.072), 0.219, 0.521)
ash = finish("Ash", (0.023, 0.012, 0.007), 0.144, 0.467)
lip = finish("Lip", (0.187, 0.072, 0.053), 0.084, 0.513)
pink = finish("Rose", (0.497, 0.151, 0.121), 0.061, 0.394)
claw = finish("Claw", (0.519, 0.362, 0.203), 0.148, 0.41)
silk = finish("Whisker", (0.441, 0.34, 0.276), 0.231, 0.353)


def fur(name, color, seed):
    m = finish(name, color)
    m.use_nodes = True
    t = m.node_tree
    bs = t.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.613
    im = bpy.data.images.new(name, width=384, height=384)
    y, x = np.mgrid[:384, :384] / 384
    u = x + 0.016 * np.cos(4 * tau * y) + 0.013 * np.sin(5 * tau * x + 19 * y)
    f = (
        np.random.default_rng(seed).normal(0.786, 0.069, x.shape)
        + 0.037 * np.sin(71 * y + u * 37)
        + 0.079 * np.sin(tau * u * 142)
        + 0.056 * np.cos(tau * u * 66 + 7 * y)
        + 0.083 * np.cos(tau * u * 10 + 11 * y)
    )
    rgba = np.ones((384, 384, 4), np.float32)
    rgba[:, :, :3] = np.clip(f[:, :, None] * color, 0.018, 1)
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = im
    t.links.new(tex.outputs[0], bs.inputs["Base Color"])
    return m


panel = mesh.front = fur("Burrow velvet", (0.312, 0.251, 0.211), 411)
ruff = fur("Ruff", (0.437, 0.326, 0.247), 421)


def tuft(a, b, w, m, r=0.017):
    d = b - a
    axis = d.orthogonal().normalized()
    tangent = d.normalized().cross(axis)

    def vertex(t, v):
        return (
            a.lerp(b, t)
            + axis * r * (1 - t) ** 0.69 * (2 * v - 1)
            + tangent * (r * 0.5 * sin(pi * t) + r * 0.39 * sin(pi * v) * (1 - t))
        )

    grid(6, 3, lambda t, v: (vertex(t, v), w, (v * 0.117, t * 0.481)), m)


def aging():
    copper.use_nodes = True
    t = copper.node_tree
    bs = t.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.349
    bs.inputs["Metallic"].default_value = 0.736
    im = bpy.data.images.new("Hammered copper", width=512, height=512)
    y, x = np.mgrid[:512, :512] / 512
    u = (
        x
        + 0.021 * np.cos(tau * y * 7)
        + 0.013 * np.sin(tau * x * 13)
        + 0.003 * np.sin(72 * tau * x)
    )
    a = np.random.default_rng(412).normal(0.035, 0.044, x.shape)
    for i in range(22):
        a += (
            np.sin(
                tau * (u * rng.randint(2, 37) + y * rng.randint(-17, 24) + rand(0, 1))
            )
            * 0.071
        )
    verd = np.clip((a - 0.251) * 8, 0, 1)[:, :, None]
    rgba = np.ones((512, 512, 4), np.float32)
    rgba[:, :, :3] = np.clip(
        (0.816 + a[:, :, None] * 0.527)
        * ((1 - verd) * (0.891, 0.534, 0.371) + verd * (0.27, 0.49, 0.433)),
        0.02,
        1,
    )
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = im
    t.links.new(tex.outputs[0], bs.inputs["Base Color"])


aging()


def back(t, v, d=0):
    r, z, h = profile(
        [
            (0.061, 0.059, 0.27),
            (0.164, 0.191, 0.285),
            (0.219, 0.227, 0.304),
            (0.253, 0.234, 0.322),
            (0.242, 0.226, 0.326),
            (0.229, 0.215, 0.353),
            (0.199, 0.187, 0.351),
            (0.141, 0.156, 0.342),
            (0.071, 0.098, 0.341),
        ],
        t,
    )
    return V(((r + d) * sin(tau * v), 0.471 - 0.922 * t, h + (z + d) * cos(tau * v)))


def bw(t):
    return mix("Root", "Chest", ease((t - 0.279) / 0.326))


grid(52, 41, lambda t, v: (back(t, v), bw(t), (v, t * 1.331)), panel)
for j in range(596):
    t = rand(0.049, 0.931)
    v = rand(-0.371, 0.371)
    a = back(t, v)
    d = back(t, v, 0.006) - a
    m = panel if j % 4 else ruff
    drift = rand(-0.011, 0.011)
    length = rand(0.046, 0.096)

    def curl(f):
        return back(
            t - f * length, v + f * drift, 0.0004 + 0.003 * sin(pi * f) + 0.004 * f
        )

    tube(
        curl,
        lambda f: 0.0032 * (1.04 - f),
        bw(t),
        m,
        6,
        4,
        lambda f, l: (l * 0.118, f * 0.346),
    )


# The blind muzzle sits just below the uneven rim.
def snout(t, v):
    x, z, h = profile(
        [
            (0.136, 0.143, 0.011),
            (0.178, 0.137, 0.008),
            (0.141, 0.105, -0.012),
            (0.081, 0.063, -0.042),
            (0.043, 0.036, -0.049),
            (0.016, 0.017, -0.044),
        ],
        t,
    )
    return (
        head
        + (0.384 * t - 0.081) * F
        + Z * (h + z * cos(tau * v))
        + X * (x * sin(tau * v))
    )


grid(35, 37, lambda t, v: (snout(t, v), H, (v, t)), panel)
w = group("Nose")
oval(nose, 0.056 * X, 0.049 * Y, 0.041 * Z, lip, w, 31, 19)
oval(nose + 0.019 * F, 0.05 * X, 0.047 * Y, 0.039 * Z, pink, w, 29, 18)
for s in sides:
    p = nose + 0.061 * F + 0.02 * s * X
    oval(p, 0.012 * X, 0.008 * Y, 0.01 * Z, ash, w)
    ring(p + 0.001 * F, 0.014 * X, 0.012 * Z, 0.004, w, lip, 17)
    arc(
        [
            p - 0.014 * s * X,
            p + 0.015 * Z,
            p + 0.018 * s * X + 0.004 * Z,
            p + 0.015 * s * X - 0.009 * Z,
        ],
        0.0034,
        w,
        pink,
        17,
    )
    for j in range(16):
        t = rand(0.667, 0.814)
        v = rand(0.164, 0.311) * s
        a = snout(t, v)
        b = (
            a
            + rand(0.081, 0.177) * s * X
            + rand(0.021, 0.147) * F
            + rand(-0.081, 0.031) * Z
        )
        bead(a, 0.0027, H, lip)
        arc(
            [a, a.lerp(b, 0.431) + rand(0.007, 0.034) * Z, b],
            lambda t: 0.00163 * (1.02 - t),
            H,
            silk,
            12,
            4,
        )
    for j in range(39):
        p = snout(rand(0.236, 0.673), s * rand(0.183, 0.399))
        tuft(
            p,
            p + 0.037 * Y + 0.009 * s * X - 0.024 * Z,
            H,
            ruff if j % 4 else panel,
            0.008,
        )
arc(
    [nose + 0.048 * F + 0.019 * Z, nose + 0.061 * F, nose + 0.054 * F - 0.021 * Z],
    0.002,
    w,
    lip,
)
oval(head + 0.144 * F - 0.094 * Z, 0.083 * X, 0.111 * Y, 0.026 * Z, ruff, group("Jaw"))
arc(
    [
        head - 0.079 * X + 0.149 * F - 0.089 * Z,
        head + 0.256 * F - 0.087 * Z,
        head + 0.079 * X + 0.149 * F - 0.089 * Z,
    ],
    0.005,
    group("Jaw"),
    lip,
    21,
)


# The dent bends around the right face of the bell. Its six foils cut fully through.
def bellPoint(t, v, d=0):
    r = mesh.smooth([0.267, 0.226, 0.194, 0.173, 0.158, 0.121, 0.061, 0.011], t * 7)
    a = tau * v
    p = bell + Z * (0.367 * t - 0.034 + 0.047 * cos(a) * (1 - t)) + (0.046 * t) * Y
    dent = 0.039 * exp(-(((t - 0.577) / 0.092) ** 2) - ((v - 0.228) / 0.059) ** 2)
    return p + (r + d - dent + 0.002 * sin(11 * a + 39 * t)) * (X * sin(a) + F * cos(a))


for i in range(6):

    def foil(t, v, d=0):
        a = tau * v
        k = max(abs(cos(a)), abs(sin(a)))
        r = (0.366 + 0.103 * cos(4 * a)) * (1 - t) + t / k
        return 0.224 + 0.162 * r * sin(a), i / 6 + 0.083333333 * r * cos(a) * (
            0.817 + 0.183 * t
        )

    def surface(t, v):
        h, a = foil(t, v)
        return bellPoint(h, a), B, (a, h)

    grid(12, 44, surface, copper)
    tube(lambda v: bellPoint(*foil(0, v), 0.001), 0.0027, B, gold, 39, 5)
for lo, hi in [(0, 0.062), (0.386, 1)]:
    grid(
        29,
        71,
        lambda t, v: (bellPoint(lo + t * (hi - lo), v), B, (v, lo + t * (hi - lo))),
        copper,
    )
for t, r in [(0, 0.009), (0.024, 0.004), (0.108, 0.004), (0.923, 0.007)]:
    tube(lambda v: bellPoint(t, v), r, B, gold, 64, 7)
for i in range(69):
    bead(bellPoint(0.067, i / 69, 0.003), 0.0056, B, gold)
for i in range(8):
    p = bellPoint(rand(0.313, 0.841), rand(0.123, 0.916))
    bead(p, 0.004, B, rust)
q = bell + 0.346 * Z + 0.046 * Y
oval(q, 0.059 * X, 0.063 * Y, 0.061 * Z, copper, B)
ring(q - 0.011 * Z, 0.061 * X, 0.063 * Y, 0.007, B, gold)
handle = [
    q,
    q + 0.094 * Z + 0.028 * Y,
    q + 0.151 * Z + 0.192 * Y,
    q + 0.103 * Z + 0.444 * Y,
    q + 0.084 * Z + 0.627 * Y,
    loop + 0.063 * Z - 0.019 * Y,
]
arc(handle, lambda t: 0.016 + 0.011 * (1 - t) ** 2, B, copper, 48, 13)
for j in range(4):
    a = path(handle, 0.054 + 0.023 * j)
    ring(a, 0.029 * X, 0.029 * Y, 0.005, B, gold)
ring(loop, 0.064 * Z, 0.067 * Y, 0.012, B, copper, 28, 7)
ring(loop + 0.063 * Z - 0.021 * Y, 0.019 * Y, 0.019 * Z, 0.009, B, gold, 21)

# A bell cord knots over the ring. Two independent bones turn the torn cloth.
w = group("Ribbon")
p = loop - 0.066 * Z
for i in range(4):
    ring(p + 0.009 * (i - 2) * Y, 0.016 * X, 0.017 * Z, 0.006, w, rope)
oval(p - 0.026 * Z, 0.031 * X, 0.029 * Y, 0.029 * Z, red, w)


def ribbon(t, v):
    return p + V(
        (
            0.061 * sin(7 * t) * t + (0.061 * t + 0.017) * (2 * v - 1),
            0.159 * t + 0.127 * t * t + 0.017 * sin(19 * v + t * 8) * t,
            -0.041 - 0.369 * t + 0.063 * cos(v * 22) * t**4,
        )
    )


def rw(t):
    return mix("Ribbon", "Fringe", ease((t - 0.301) / 0.372))


grid(41, 39, lambda t, v: (ribbon(t, v), rw(t), (v, t)), red)
for j in range(21):
    v = j / 20
    tube(lambda t: ribbon(t, v), 0.0016, rw, fray if j % 3 == 0 else red, 21, 4)
    a = ribbon(1, v)
    arc(
        [a, a + 0.013 * Y - 0.021 * Z, a + 0.023 * Y - rand(0.021, 0.06) * Z],
        lambda t: 0.0027 * (1.02 - t),
        rw(1),
        fray,
        7,
    )


def tailname(i):
    return "Tail" if i == 0 else f"Tail.{i}"


def tailw(t):
    u = max(0, min(3, t * 4 - 0.5))
    j = min(2, int(u))
    return mix(tailname(j), tailname(j + 1), u - j)


def tail(t, v):
    u = (path(trail, min(1, t + 0.001)) - path(trail, max(0, t - 0.001))).normalized()
    n = u.cross(Z).normalized()
    r = 0.034 * (1 - t) ** 0.814 + 0.002
    return path(trail, t) + r * (n * sin(v * tau) + u.cross(n) * cos(v * tau))


grid(32, 13, lambda t, v: (tail(t, v), tailw(t), (v, t)), lip)
for i in range(21):
    t = i / 22
    tube(lambda v: tail(t, v), 0.0018, tailw(t), horn, 14, 4)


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


for (e, s), (a, k, h) in legs.items():
    l = f"{e}.{s}"
    thigh, calf = f"Upper.{l}", f"Lower.{l}"
    r = (
        [0.119, 0.112, 0.107, 0.084, 0.073, 0.062, 0.056, 0.052, 0.049]
        if e > 0
        else [0.099, 0.097, 0.089, 0.071, 0.054, 0.047, 0.036, 0.032, 0.031]
    )
    f, g = limb(a, k, h, thigh, calf, r, lambda u, v: (v, u))
    oval(a, 0.103 * X, 0.117 * Y, 0.129 * Z, panel, group(thigh), 18, 12)
    for i in range(42):
        t = rand(0.093, 0.776)
        p = f(t, rand(0.061, 0.974))
        tuft(p, p + 0.034 * Y - 0.039 * Z, g(t), ruff if i % 4 == 1 else panel, 0.014)
    for i in range(5):
        t = 0.831 + i * 0.038
        tube(lambda v: f(t, v), 0.006, g(t), lip, 21)

for (e, s), (a, k, h) in legs.items():
    w = group(f"Paw.{e}.{s}")
    r = 1 if e > 0 else 0.724
    c = h + 0.062 * r * F - 0.021 * Z
    oval(c, 0.107 * r * X, 0.094 * r * Y, 0.062 * r * Z, lip, w, 21, 13)
    oval(h, 0.059 * r * X, 0.061 * r * Y, 0.057 * r * Z, lip, w, 19, 11)
    for i in range(4):
        a = h + r * (0.107 * F + 0.045 * (i - 1.5) * X)
        arc([h + 0.012 * (i - 1.5) * X, a], 0.024 * r, w, lip)
        q = group(f"Claw.{s}.{i}") if e > 0 else w
        b = a + r * V(((i - 1.5) * 0.009, -0.067 + 0.011 * abs(i - 1.5), -0.041))
        arc(
            [a, a.lerp(b, 0.538) + 0.009 * Z, b],
            lambda t: r * (0.029 - 0.008 * t),
            q,
            lip,
            14,
        )
        for j in range(3):
            p = a.lerp(b, 0.4 + j * 0.19) + 0.008 * Z
            ring(p, r * 0.024 * X, r * (0.023 * Z + 0.014 * Y), 0.003, q, horn, 14, 5)
        oval(b, 0.021 * r * X, 0.021 * r * Y, 0.023 * r * Z, lip, q)
        v = b + r * (0.017 * (i - 1.5) * X + 0.074 * F - 0.041 * Z)
        arc(
            [b, b + 0.036 * r * F + 0.009 * Z, v],
            lambda t: r * 0.017 * (1.021 - t),
            q,
            claw,
            13,
            9,
        )
    p = h + 0.091 * r * F - (0.072 if e > 0 else 0.054) * Z
    oval(p, 0.087 * r * X, 0.069 * r * Y, 0.0166 * Z, horn, w, 17, 11)


mesh.finish("The blind snuffer")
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
    run = cue(28, 49, 49.01, 88)
    # The charge and the reverse each cross three alternating planting cycles.
    angle = p if step else run * 6 * pi
    sprint = cue(21, 30, 43, 49) + cue(49, 55, 81, 93)
    swing = step + sprint
    offset = V(
        (
            0.012 * breath
            + 0.019 * swing * cos(angle)
            - 0.041 * inhale
            + 0.163 * run
            + 0.036 * hit,
            -0.008 * breath + 0.069 * inhale - 1.173 * run + 0.084 * hit,
            -0.009
            + 0.007 * breath
            - 0.011 * swing * cos(2 * angle)
            - 0.027 * inhale
            - 0.022 * run
            - 0.032 * back
            - 0.039 * kneel,
        )
    )
    key("Root", Q(), offset)
    turn = Q(
        Z,
        0.051 * breath
        + 0.072 * swing * sin(angle)
        + 0.122 * inhale
        + 0.039 * run
        - 0.129 * hit
        - 0.136 * trace,
    ) @ Q(
        X,
        0.023 * cos(p)
        + 0.033 * swing * sin(2 * angle)
        - 0.119 * inhale
        + 0.103 * run
        - 0.151 * hit
        - 0.271 * trace
        + 0.079 * bow,
    )
    key("Chest", turn)
    tilt = Q(
        Z,
        0.116 * breath
        + 0.039 * swing
        - 0.127 * inhale
        + 0.058 * run
        - 0.217 * hit
        - 0.316 * trace,
    ) @ Q(
        X,
        -0.063
        + 0.039 * cos(p)
        - 0.087 * inhale
        + 0.146 * run
        + 0.092 * hit
        - 0.072 * trace
        + 0.171 * bow,
    )
    key("Head", tilt)
    key(
        "Jaw",
        Q(
            X,
            0.036
            + 0.029 * breath
            + 0.167 * run
            + 0.107 * hit
            + 0.118 * trace
            + 0.031 * swing,
        ),
    )
    key(
        "Nose",
        Q(Z, 0.132 * sin(4 * p) + 0.113 * swing * sin(angle))
        @ Q(X, 0.137 * cos(3 * p) + 0.211 * trace),
        0.008 * sin(4 * p) * Z + 0.011 * trace * F,
    )
    roll = Q(
        Y,
        0.056 * breath
        + 0.093 * swing * cos(angle)
        - 0.437 * inhale
        - 0.086 * run
        + 0.212 * hit
        + 0.176 * trace,
    ) @ Q(X, 0.038 * cos(p) + 0.083 * inhale + 0.044 * run + 0.213 * trace)
    key("Bell", roll)
    key(
        "Ribbon",
        (turn @ tilt @ roll).inverted()
        @ Q(
            X,
            0.036
            + 0.117 * breath
            + 0.124 * swing
            - 0.119 * inhale
            + 0.371 * run
            - 0.107 * hit
            + 0.251 * trace,
        )
        @ Q(Y, 0.137 * sin(p) + 0.241 * hit),
    )
    key(
        "Fringe",
        Q(
            X,
            0.163 * sin(p + 0.511)
            + 0.357 * swing * sin(angle)
            + 0.231 * run
            - 0.126 * trace,
        )
        @ Q(Y, 0.183 * cos(p) - 0.291 * hit),
    )
    for (e, s), (a, k, h) in legs.items():
        phase = angle + pi * (s * e < 0)
        lift = swing * max(0, sin(phase)) ** 2
        to = (
            h
            + swing * 0.093 * cos(phase) * F
            + 0.074 * lift * Z
            + 1.173 * run * F
            + 0.163 * run * X
        )
        origin = chest + turn @ (a - chest) if e > 0 else a
        upper, lower, slide = solve(a, k, h, origin + offset, to, e * Y + 0.478 * s * X)
        base = turn if e > 0 else Q()
        key(f"Upper.{e}.{s}", base.inverted() @ upper, base.inverted() @ slide)
        key(f"Lower.{e}.{s}", upper.inverted() @ lower)
        key(f"Paw.{e}.{s}", lower.inverted())
        if e > 0:
            for j in range(4):
                key(
                    f"Claw.{s}.{j}",
                    Q(
                        X,
                        -0.031
                        - 0.033 * sin(p + j)
                        - 0.241 * lift
                        - 0.17 * inhale
                        - 0.123 * run
                        - 0.141 * trace
                        - 0.081 * hit,
                    ),
                )
    for j in range(4):
        key(
            tailname(j),
            Q(
                Z,
                0.161 * sin(p - 0.472 * j)
                + 0.151 * swing * cos(angle - j * 0.34)
                + 0.176 * inhale
                - 0.174 * run
                + 0.117 * hit
                + 0.217 * trace * sin(3 * p - 0.43 * j),
            )
            @ Q(
                X,
                0.031 * sin(p - j * 0.423)
                + 0.091 * swing
                + 0.058 * run
                + 0.135 * kneel * (j == 0)
                + 0.199 * trace,
            ),
        )


bake(rig, tuple(counts.values()), pose)
