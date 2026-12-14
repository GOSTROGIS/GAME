"""Shuttleback • Across the Row. Blender 4.3 -- model.glb."""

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
    "Shuttleback", bpy.data.armatures.new("Salt Looms")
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
rng = random.Random(4154)
rand = rng.uniform
root = V((0, 0.348, 0.869))
chest = V((0, -0.391, 0.897))
neck = V((0, -0.741, 1.111))
head = V((0, -1.052, 1.546))
spool = head + 0.378 * F - 0.047 * Z
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, neck, "Root")
joint("Neck", neck, head, "Chest")
joint("Head", head, head + 0.277 * F, "Neck")
joint("Shuttle", spool, spool + 0.241 * X, "Head")
joint("Jaw", head - 0.037 * Z, spool - 0.059 * Z, "Head")
joint("Loom", chest, chest + 0.511 * Y, "Chest")
joint("Weave", spool, spool + 0.328 * F, "Head")
legs = {}
for s in sides:
    for e in sides:
        a = V((s * 0.249, -0.534 * e + 0.051, 0.932 if e > 0 else 0.821))
        k = V((s * 0.497, -0.204 * e + 0.037 * s, 0.512 if e > 0 else 0.457))
        h = V((s * 0.459, -0.736 * e + 0.099 * s, 0.113))
        l = f"{e}.{s}"
        legs[e, s] = a, k, h
        joint(f"Upper.{l}", a, k, "Chest" if e > 0 else "Root")
        joint(f"Lower.{l}", k, h, f"Upper.{l}")
        joint(f"Paw.{l}", h, h + 0.191 * F, f"Lower.{l}")
    a = V((s * 0.391, 0.315, 0.718))
    joint(f"Tassel.{s}", a, a - 0.331 * Z, "Loom")
trail = [
    V(v)
    for v in [
        (0, 0.473, 0.943),
        (0.029, 0.873, 0.912),
        (0.118, 1.411, 0.703),
        (0.217, 1.913, 0.433),
        (0.097, 2.176, 0.337),
        (-0.349, 2.257, 0.406),
    ]
]
for j in range(5):
    joint(
        "Tail" if j == 0 else f"Tail.{j}",
        trail[j],
        trail[j + 1],
        "Root" if j == 0 else ("Tail" if j == 1 else f"Tail.{j-1}"),
    )
anchor = V((0.421, -0.449, 1.149))


def yarn(u, p=spool, q=anchor):
    return p.lerp(q, u) - 0.212 * Z * sin(pi * u) + 0.142 * X * sin(pi * u)


for i in range(9):
    a = yarn(i / 8)
    joint(f"Yarn.{i}", a, a + 0.041 * Y, "Root")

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
L = group("Loom")
dark = finish("Jet", (0.017, 0.011, 0.006), 0.147, 0.523)
claw = finish("Talons", (0.074, 0.049, 0.033), 0.211, 0.426)
red = finish("Crest", (0.178, 0.039, 0.011), 0.097, 0.481)
oil = finish("Oil", (0.113, 0.057, 0.033), 0.122, 0.551)
oak = finish("Walnut", (0.317, 0.183, 0.091), 0.122, 0.41)
flax = finish("Flax", (0.612, 0.456, 0.297), 0.083, 0.571)
cream = finish("Weft", (0.54, 0.389, 0.251), 0.055, 0.657)
stripe = finish("Red stitch", (0.241, 0.062, 0.031))
sea = finish("Blue stitch", (0.054, 0.099, 0.132))
belt = finish("Bridle", (0.087, 0.046, 0.027), 0.112, 0.447)
gold = finish("Pegs", (0.371, 0.204, 0.092), 0.679, 0.379)
glass = finish("Glass shuttle", (0.014, 0.128, 0.231), 0.61, 0.177, 0.314)
bs = glass.node_tree.nodes["Principled BSDF"]
bs.inputs["Base Color"].default_value = (0.009, 0.104, 0.191, 1)
bs.inputs["Metallic"].default_value = 0.516
bs.inputs["Roughness"].default_value = 0.152
eye = finish("Ember iris", (0.283, 0.116, 0.031), 0.264, 0.173)
pupil = finish("Pupil", (0.007, 0.004, 0.003), 0.218, 0.152)
spark = finish("Spark", (0.863, 0.797, 0.686), 0.217, 0.171, 0.415)


def hide():
    m = finish("Scale", (0.218, 0.141, 0.087), 0.121, 0.46)
    m.use_nodes = True
    t = m.node_tree
    bs = t.nodes["Principled BSDF"]
    im = bpy.data.images.new("Spotted scale", width=384, height=384)
    y, x = np.mgrid[:384, :384] / 384
    a = 18 * x + 0.135 * np.cos(tau * y * 5) + 0.121 * np.sin(tau * x * 11)
    b = 18 * y + 0.191 * np.sin(tau * x * 6) + 0.097 * np.cos(tau * y * 8)
    a += 0.5 * (np.floor(b) % 2)
    dist = np.hypot(a - np.round(a), 0.781 * (b - np.floor(b) - 0.5))
    f = (
        np.random.default_rng(438).normal(0.751, 0.061, x.shape)
        + 0.093 * np.sin(x * 41 + y * 23)
        + 0.087 * np.cos(y * 73 - x * 29)
        - 0.176 * np.exp(-(((dist - 0.431) * 22) ** 2))
        + 0.117 * np.exp(-(((dist - 0.367) * 34) ** 2))
    )
    rgba = np.ones((384, 384, 4), np.float32)
    rgba[:, :, :3] = np.clip(f[:, :, None] * (0.587, 0.469, 0.368), 0.025, 1)
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = im
    t.links.new(tex.outputs[0], bs.inputs["Base Color"])
    return m


panel = mesh.front = hide()


def fin(a, b, d, w, m):
    def edge(t, v):
        f = (v - 0.5) * 2
        return (
            a.lerp(b, t)
            + d * f * (1 - t**1.734) * (1 + 0.167 * cos(19 * t))
            + 0.019 * X * sin(pi * t) * (1 - f * f)
        )

    grid(11, 4, lambda t, v: (edge(t, v), w, (v * 0.27, t * 0.32)), m)
    tube(lambda t: edge(t, 0.5), lambda t: 0.005 * (1.02 - t), w, oak, 10, 5)


# Saddled torso and high arched throat.
def torsoPoint(t, v, d=0):
    x, z, h = profile(
        [
            (0.096, 0.114, 0.871),
            (0.286, 0.254, 0.879),
            (0.347, 0.332, 0.911),
            (0.384, 0.363, 0.919),
            (0.391, 0.34, 0.923),
            (0.369, 0.311, 0.941),
            (0.342, 0.334, 0.963),
            (0.251, 0.251, 1.027),
            (0.109, 0.132, 1.108),
        ],
        t,
    )
    return V(((x + d) * sin(v * tau), 0.863 - 1.69 * t, h + (z + d) * cos(tau * v)))


def tw(t):
    return mix("Root", "Chest", ease((t - 0.162) / 0.523))


grid(49, 44, lambda t, v: (torsoPoint(t, v), tw(t), (t * 1.46, v * 2.19)), panel)
for i in range(10):
    t = i * 0.081 + 0.02
    p = torsoPoint(t, 0)
    fin(p, p + 0.134 * Y + 0.081 * Z, 0.063 * Y, tw(t), red if i % 3 else panel)
for i in range(4):
    t = 0.201 + 0.186 * i
    grid(5, 42, lambda u, v: (torsoPoint(t + 0.028 * u, v, 0.017), tw(t), (u, v)), belt)
    for j in range(2):
        tube(lambda v: torsoPoint(t + 0.028 * j, v, 0.017), 0.006, tw(t), oil, 44)
    for j in range(10):
        bead(torsoPoint(t, j / 10, 0.022), 0.008, tw(t), gold)


def nape(t):
    return path(
        [V((0, -0.513, 0.937)), V((0, -0.732, 1.18)), V((0, -0.829, 1.432)), head], t
    )


def hidepoint(t, v, d=0):
    a = tau * v
    q = nape(min(1, t + 0.001)) - nape(max(0, t - 0.001))
    r = mesh.smooth([0.316, 0.257, 0.209, 0.157, 0.127], t * 4) + d
    return nape(t) + r * (X * sin(a) + X.cross(q.normalized()) * 1.04 * cos(a))


def nw(t):
    return (
        mix("Chest", "Neck", ease(t / 0.473))
        if t < 0.5
        else mix("Neck", "Head", ease((t - 0.548) / 0.317))
    )


grid(42, 34, lambda t, v: (hidepoint(t, v), nw(t), (t, v * 1.57)), panel)
for i in range(9):
    t = 0.092 + 0.092 * i
    a = hidepoint(t, 0.5)
    b = a + (0.201 - 0.079 * t) * Y + (0.091 + 0.026 * sin(15 * t)) * Z
    fin(a, b, 0.073 * Z, nw(t), red)
    for s in sides:
        p = hidepoint(t, 0.384 * s)
        fin(p, p + 0.157 * Y + 0.023 * s * X, 0.069 * Z, nw(t), panel if i % 2 else red)
        tube(lambda v: hidepoint(t, 0.169 * v * s, 0.003), 0.009, nw(t), oak, 13)
        for j in range(4):
            p = hidepoint(t, (0.19 + j * 0.034) * s)
            n = (p - nape(t)).normalized()
            u = n.cross(Z).normalized()
            oval(
                p,
                0.023 * u,
                0.031 * n.cross(u),
                0.008 * n,
                panel if (i + j) % 3 else oak,
                nw(t),
                10,
                6,
            )


# The jaw has a gap for the spindle. Scutes follow the profile around both nostrils.
def skull(t, v, d=0):
    rx, rz, h = profile(
        [
            (0.09, 0.081, 0.011),
            (0.15, 0.119, 0.019),
            (0.163, 0.121, 0.023),
            (0.142, 0.106, 0.021),
            (0.118, 0.079, 0.031),
            (0.103, 0.059, 0.042),
            (0.081, 0.044, 0.041),
            (0.023, 0.016, 0.027),
        ],
        t,
    )
    a = v * tau
    return (
        head
        + (0.502 * t - 0.112) * F
        + (h + (rz + d) * cos(a)) * Z
        + (rx + d) * X * sin(a)
    )


grid(39, 41, lambda t, v: (skull(t, v), H, (v, t * 0.691)), panel)
jaw = group("Jaw")
oval(skull(0.967, 0) - 0.022 * Z, 0.049 * X, 0.016 * Y, 0.019 * Z, panel, H)
oval(head + 0.096 * F - 0.087 * Z, 0.122 * X, 0.196 * Y, 0.069 * Z, oil, jaw, 23, 14)
oval(head + 0.099 * F - 0.066 * Z, 0.123 * X, 0.202 * Y, 0.013 * Z, dark, H)
for s in sides:
    c = head + 0.145 * s * X + 0.087 * F + 0.057 * Z
    n = (s * X + 0.379 * F).normalized()
    u = n.cross(Z)
    oval(c, 0.038 * n, 0.056 * u, 0.049 * Z, oil, H, 22, 13)
    p = c + 0.021 * n
    oval(p, 0.024 * n, 0.037 * u, 0.032 * Z, eye, H, 22, 14)
    oval(p + 0.018 * n, 0.009 * n, 0.019 * u, 0.025 * Z, pupil, H)
    bead(p + 0.027 * n + 0.013 * Z, 0.004, H, spark)
    for j in range(3):
        tube(
            lambda t: p
            + u * (0.041 + 0.009 * j) * cos(pi * t)
            + Z * (0.037 + 0.007 * j) * sin(pi * t)
            + n * 0.009,
            0.008,
            H,
            oak if j == 0 else panel,
            19,
        )
    arc(
        [
            c - 0.081 * u + 0.017 * Z,
            c + 0.038 * Z + 0.029 * n,
            c + 0.079 * u + 0.021 * Z,
        ],
        lambda t: 0.018 - 0.009 * t,
        H,
        panel,
        17,
    )
    p = skull(0.82, s * 0.172)
    oval(p, 0.013 * n, 0.021 * u, 0.013 * Z, dark, H)
    ring(p + 0.002 * n, 0.022 * u, 0.016 * Z, 0.006, H, oak)
    for j in range(15):
        t = 0.226 + 0.051 * j
        p = skull(t, 0.302 * s)
        oval(p, 0.012 * X, 0.017 * Y, 0.017 * Z, oak if j % 2 else panel, H, 10, 6)
    for j in range(5):
        t = 0.146 + 0.058 * j
        p = skull(t, 0.107 * s)
        fin(p, p + 0.119 * Y + 0.061 * Z, 0.042 * Y, H, oak)
w = group("Shuttle")


def point(t, v):
    r = mesh.smooth(
        [0.001, 0.021, 0.047, 0.043, 0.027, 0.031, 0.027, 0.043, 0.047, 0.021, 0.001],
        t * 10,
    )
    return spool + X * (0.612 * t - 0.306) + r * (Y * cos(v * tau) + Z * sin(v * tau))


grid(30, 13, lambda t, v: (point(t, v), w, (v, t)), glass)
for j in range(23):
    r = 0.058 - 0.15 * abs(j - 11) * 0.007
    ring(
        spool + X * ((j - 11) * 0.007),
        r * Y,
        r * Z,
        0.005,
        w,
        flax if j % 3 else cream,
        19,
        5,
    )
for s in sides:
    for j in range(2):
        ring(spool + s * (0.151 + 0.009 * j) * X, 0.044 * Y, 0.044 * Z, 0.004, w, glass)

# Broad bentwood frames stand proud of the harness. Warp and weft interlace.
for s in sides:

    def hoop(t, d=0):
        return V(
            (
                s * (0.389 + 0.031 * sin(t * tau) + d),
                0.587 * cos(t * tau),
                0.974 + 0.303 * sin(t * tau) + 0.046 * cos(t * tau),
            )
        )

    tube(hoop, 0.029, L, oak, 57, 9)
    tube(lambda t: hoop(t, 0.027), 0.006, L, oil, 57)
    for j in range(14):
        t = j / 14
        p = hoop(t)
        q = hoop(t + 0.021)
        arc([p, q], 0.033, L, belt, 5, 9)
        bead(hoop(t + 0.009, 0.032), 0.009, L, gold)
    for i in range(23):
        k = i / 11 - 1
        h = sqrt(1 - 0.718 * k * k) * 0.294
        p = V((s * 0.396, 0.494 * k, 0.981 + 0.042 * k))
        arc(
            [p + Z * h + 0.024 * s * X, p - Z * h - 0.021 * s * X],
            0.0041,
            L,
            flax,
            10,
            5,
        )
    for i in range(17):

        def thread(t):
            k = 2 * t - 1
            return V(
                (
                    s * (0.402 + 0.006 * cos(22 * pi * t + i * pi)),
                    k * 0.426,
                    0.756 + 0.013 * i + 0.04 * k + 0.09 * k * k + 0.019 * cos(7 * t),
                )
            )

        tube(
            thread,
            0.008,
            L,
            cream if i not in range(6, 10) else (stripe if i < 8 else sea),
            64,
            5,
        )
    arc(
        [V((s * 0.432, -0.639, 1.039)), V((s * 0.432, 0.661, 1.101))],
        0.016,
        L,
        oil,
        19,
        8,
    )
    for i in range(21):
        c = V((s * 0.432, (i - 10) * 0.051, 1.067 + 0.0024 * i))
        ring(c, 0.019 * X, 0.021 * Z, 0.004, L, flax, 13, 5)
    w = group(f"Tassel.{s}")
    c = V((s * 0.391, 0.315, 0.718))
    for i in range(11):
        d = X * cos(i * tau / 11) + Y * sin(i * tau / 11)
        arc(
            [c, c - 0.137 * Z + 0.061 * d, c - 0.249 * Z + 0.037 * d, c - 0.292 * Z],
            0.009,
            w,
            flax if i % 2 else stripe,
            12,
        )
    for j in range(4):
        ring(c - (0.041 + j * 0.009) * Z, 0.036 * X, 0.039 * Y, 0.006, w, oak)
arc([anchor, hoop(0.377)], 0.013, L, oak)
for i in range(8):
    tube(
        lambda t: yarn((i + t) / 8),
        0.0049,
        lambda t: mix(f"Yarn.{i}", f"Yarn.{i+1}", t),
        flax,
        7,
    )


# Five-joint taper. Dorsal vanes overlap the leather girth.
def tailname(i):
    return "Tail" if i == 0 else f"Tail.{i}"


def tailw(t):
    u = max(0, min(4, t * 5 - 0.5))
    j = min(3, int(u))
    return mix(tailname(j), tailname(j + 1), u - j)


def tail(t, v):
    u = (path(trail, min(1, t + 0.001)) - path(trail, max(0, t - 0.001))).normalized()
    n = u.cross(Z).normalized()
    r = 0.231 * (1 - t) ** 1.211 + 0.003
    return path(trail, t) + r * (n * sin(v * tau) + u.cross(n) * cos(v * tau))


grid(54, 22, lambda t, v: (tail(t, v), tailw(t), (v, t * 2.531)), panel)
for j in range(8):
    t = 0.073 + j * 0.103
    for i in range(2):
        tube(lambda v: tail(t + i * 0.012, v), 0.007, tailw(t), red, 21)
    for s in sides:
        p = tail(t, 0.51 + s * 0.09)
        fin(p, p + 0.144 * Y + 0.049 * Z, 0.052 * Y, tailw(t), red if j % 2 else panel)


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
    j, l = f"Upper.{e}.{s}", f"Lower.{e}.{s}"
    f, g = limb(
        a,
        k,
        h,
        j,
        l,
        [0.162, 0.157, 0.142, 0.107, 0.091, 0.102, 0.079, 0.065, 0.058],
        lambda u, v: (v, u * 1.541),
    )
    oval(a, 0.149 * X, 0.178 * Y, 0.167 * Z, panel, group(j), 22, 14)
    for i in range(11):
        t = 0.063 + 0.076 * i
        for m in range(3):
            p = f(t, 0.112 * m + 0.037 * i)
            n = (p - path([a, k, h], t)).normalized()
            v = n.orthogonal().normalized()
            oval(
                p,
                0.023 * v,
                0.018 * v.cross(n),
                0.009 * n,
                panel if i % 4 else oak,
                g(t),
                9,
                5,
            )
    for t in [0.211, 0.414, 0.732, 0.817, 0.894]:
        tube(lambda v: f(t, v), 0.007, g(t), red if t < 0.8 else oil, 22, 5)
    w = group(f"Paw.{e}.{s}")
    c = h - 0.048 * Z + 0.063 * F
    oval(h + 0.008 * F - 0.011 * Z, 0.069 * X, 0.079 * Y, 0.073 * Z, panel, w, 21, 12)
    for j in range(3):
        ring(
            h + 0.018 * F - (0.011 + 0.013 * j) * Z, 0.074 * X, 0.078 * Y, 0.005, w, oak
        )
    oval(c, 0.113 * X, 0.129 * Y, 0.061 * Z, panel, w, 16, 10)
    for i in range(-2, 3):
        d = c + 0.074 * i * X + (0.217 - 0.039 * abs(i)) * F - 0.043 * Z
        b = c + 0.037 * i * X + 0.092 * F
        arc([c, b, d], lambda t: 0.032 - 0.012 * t, w, panel, 14, 9)
        oval(d, 0.027 * X, 0.031 * Y, 0.0216 * Z, oak, w)
        arc(
            [d, d + 0.039 * F + 0.018 * Z, d + 0.093 * F - 0.017 * Z],
            lambda t: 0.017 * (1.02 - t),
            w,
            claw,
            11,
            8,
        )
        for j in range(2):
            p = b.lerp(d, 0.271 + j * 0.461)
            ring(p, 0.026 * X, 0.026 * Z, 0.004, w, oil, 14, 5)

# Bobbins and straps gather the open ends of the fabric.
for s in sides:
    c = V((s * 0.411, 0.578, 0.994))
    for j in range(9):
        a = tau * j / 9
        p = X * cos(a) + Y * sin(a)
        arc(
            [c + 0.112 * Z, c + 0.023 * p, c + 0.071 * p - 0.132 * Z, c - 0.217 * Z],
            0.007,
            L,
            cream,
            11,
        )
    for j in range(3):
        ring(c - 0.017 * j * Z, 0.031 * X, 0.033 * Y, 0.006, L, belt)

w = group("Weave")
for i in range(4):
    d = 0.311 + 0.266 * i
    u = 0.32 + 0.091 * i
    for j in range(4):
        p = spool + d * F + (0.11 * j - 0.147) * Z
        arc(
            [p - u * X, p + 0.067 * F, p + u * X],
            0.009,
            w,
            [glass, flax, stripe, glass][j],
            23,
        )
    for j in range(12):
        p = spool + (d + 0.057) * F + u * (j / 5.5 - 1) * X
        arc([p - 0.183 * Z, p + 0.213 * Z], 0.004, w, flax)

mesh.finish("The loom on the road")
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
            0.029 * breath
            + 0.056 * step * cos(p)
            + 0.041 * inhale
            - 0.039 * vent
            + 0.083 * hit,
            -0.019 * breath
            + 0.094 * inhale
            - 0.197 * vent
            + 0.063 * recover
            + 0.106 * hit,
            -0.017
            + 0.015 * breath
            - 0.027 * step * cos(2 * p)
            - 0.086 * inhale
            - 0.096 * vent
            - 0.056 * back
            - 0.294 * kneel,
        )
    )
    key("Root", Q(), offset)
    turn = Q(
        Z,
        0.046 * breath
        + 0.071 * step * cos(p)
        + 0.247 * inhale
        - 0.139 * vent
        - 0.139 * hit
        - 0.184 * trace,
    ) @ Q(
        X,
        0.033 * cos(p)
        + 0.043 * step * sin(2 * p)
        - 0.089 * inhale
        + 0.202 * vent
        - 0.151 * hit
        - 0.18 * trace
        + 0.107 * bow,
    )
    key("Chest", turn)
    bend = Q(
        Z, 0.107 * breath - 0.761 * inhale + 0.184 * vent - 0.209 * hit + 0.393 * trace
    ) @ Q(
        X,
        0.039 * cos(p)
        - 0.136 * step
        + 0.416 * inhale
        + 0.217 * vent
        - 0.246 * hit
        - 0.259 * trace
        + 0.354 * bow,
    )
    tilt = Q(
        Z,
        0.124 * breath
        + 0.071 * step
        - 0.437 * inhale
        + 0.109 * vent
        - 0.183 * hit
        - 0.416 * trace,
    ) @ Q(
        X,
        -0.017
        + 0.057 * cos(p)
        - 0.173 * inhale
        - 0.369 * vent
        + 0.191 * hit
        + 0.178 * trace
        + 0.116 * bow,
    )
    key("Neck", bend)
    key("Head", tilt)
    key("Jaw", Q(X, 0.027 * breath + 0.073 * vent + 0.091 * hit + 0.071 * trace))
    key(
        "Shuttle",
        Q(
            X,
            0.16 * breath
            + 0.34 * step * cos(p)
            + 0.566 * inhale
            - 1.619 * vent
            + 0.423 * hit
            - 0.381 * trace,
        ),
    )
    key("Loom", Q())
    start = chest + turn @ (neck - chest)
    brow = start + turn @ bend @ (head - neck)
    mouth = brow + turn @ bend @ tilt @ (spool - head)
    end = chest + turn @ (anchor - chest)
    for i in range(9):
        u = i / 8
        to = yarn(u, mouth, end) + sin(u * pi) * (
            0.039 * X * sin(p + i * 0.164) - 0.041 * step * Z + 0.07 * Y * inhale
        )
        key(f"Yarn.{i}", Q(), to - yarn(u))
    key("Weave", (turn @ bend @ tilt).inverted())
    b = rig.pose.bones["Weave"]
    b.scale = V((1, 1, 1)) * (0.0001 + cue(38, 49, 49.01, 62))
    b.keyframe_insert("scale", frame=round(t * counts[name]))
    for (e, s), (a, k, h) in legs.items():
        phase = p + pi * (s * e < 0)
        to = (
            h
            + 0.196 * step * cos(phase) * F
            + 0.133 * step * max(0, sin(phase)) ** 2 * Z
        )
        origin = chest + turn @ (a - chest) if e > 0 else a
        upper, lower, slide = solve(a, k, h, origin + offset, to, e * Y + 0.499 * s * X)
        base = turn if e > 0 else Q()
        key(f"Upper.{e}.{s}", base.inverted() @ upper, base.inverted() @ slide)
        key(f"Lower.{e}.{s}", upper.inverted() @ lower)
        key(f"Paw.{e}.{s}", lower.inverted())
    for s in sides:
        key(
            f"Tassel.{s}",
            turn.inverted()
            @ Q(
                X,
                0.116 * breath
                + 0.319 * step * cos(p)
                - 0.271 * vent
                + 0.23 * hit
                + 0.217 * trace,
            )
            @ Q(Y, -s * (0.191 + 0.083 * cos(p) + 0.196 * bow)),
        )
    for j in range(5):
        key(
            tailname(j),
            Q(
                Z,
                0.149 * sin(p - 0.521 * j)
                + 0.108 * step * cos(p - j * 0.31)
                + 0.177 * inhale
                - 0.217 * vent
                + 0.128 * hit
                - 0.19 * trace,
            )
            @ Q(
                X,
                0.023 * sin(p - j * 0.474)
                + 0.013 * step
                + 0.076 * vent
                + 0.121 * kneel * (j == 0)
                + 0.124 * trace,
            ),
        )


bake(rig, tuple(counts.values()), pose)
