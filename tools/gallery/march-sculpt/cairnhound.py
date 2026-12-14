"""Cairn Hound • The weight of cairns. Blender 4.3 -- model.glb."""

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
    "Cairn Hound", bpy.data.armatures.new("Graven March")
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
rng = random.Random(2190)
rand = rng.uniform
root = V((0, 0.401, 1.044))
chest = V((0, -0.131, 0.976))
neck = V((0, -0.503, 1.143))
head = V((0, -0.841, 1.017))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, neck, "Root")
joint("Neck", neck, head, "Chest")
joint("Head", head, head + 0.261 * F - 0.091 * Z, "Neck")
joint("Jaw", head - 0.059 * Z, head + 0.219 * F - 0.107 * Z, "Head")
legs = {}
ears = {}
for s in sides:
    ears[s] = head + 0.099 * s * X + 0.049 * Y + 0.034 * Z
    joint(f"Ear.{s}", ears[s], ears[s] + 0.119 * s * X, "Head")
    joint(
        f"Shoulder.{s}",
        V((s * 0.142, -0.274, 1.054)),
        V((s * 0.209, -0.143, 0.811)),
        "Chest",
    )
    for e in sides:
        if e > 0:
            a = V((s * 0.144, -0.397, 1.013))
            k = V((s * 0.183, -0.265, 0.642))
            h = V((s * 0.171, -0.523 + s * 0.162, 0.209))
            p = h + 0.074 * F - 0.143 * Z
        else:
            a = V((s * 0.107, 0.451, 1.089))
            k = V((s * 0.146, 0.196, 0.729))
            h = V((s * 0.158, 0.672 + s * 0.139, 0.384))
            p = h + 0.093 * F - 0.318 * Z
        l = f"{e}.{s}"
        legs[e, s] = a, k, h, p
        joint(f"Upper.{l}", a, k, "Chest" if e > 0 else "Root")
        joint(f"Lower.{l}", k, h, f"Upper.{l}")
        joint(f"Hock.{l}", h, p, f"Lower.{l}")
        joint(f"Paw.{l}", p, p + 0.129 * F, f"Hock.{l}")
trail = [
    V(v)
    for v in [
        (0, 0.491, 1.091),
        (0.039, 0.697, 1.026),
        (0.117, 0.894, 0.814),
        (0.169, 1.073, 0.618),
        (0.091, 1.271, 0.591),
        (-0.036, 1.402, 0.642),
    ]
]
for j in range(5):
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
dark = finish("Ash", (0.011, 0.01, 0.009), 0.116, 0.497)
claw = finish("Claw", (0.124, 0.113, 0.096), 0.119, 0.377)
lip = finish("Rose", (0.049, 0.021, 0.016), 0.146, 0.374)
pearl = finish("Clock pearl", (0.716, 0.593, 0.452), 0.367, 0.217)
strand = finish("Whisker", (0.224, 0.209, 0.191), 0.173, 0.483)
glow = finish("Living fissure", (0.976, 0.396, 0.039), glow=2.917)
glow.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    1,
    0.627,
    0.147,
    1,
)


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
        + 0.119 * np.sin(tau * u * 142)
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


panel = mesh.front = fur("Cairn rough", (0.187, 0.177, 0.164), 411)
ruff = fur("Slate shade", (0.237, 0.219, 0.186), 421)


def lock(p, d, w, r=0.018, m=panel):
    n = d.normalized()
    a = n.orthogonal().normalized()
    b = n.cross(a)
    phase = rand(0, tau)

    def point(t, v):
        k = phase + 1.913 * t
        axis = a * sin(k) + b * cos(k)
        return (
            p
            + t * d
            + axis * r * (sin(7 * t) + 0.376 * sin(13 * t)) * t
            + r
            * (1 - t) ** 0.74
            * ((2 * v - 1) * axis + 0.43 * sin(v * pi) * n.cross(axis))
        )

    grid(11, 4, lambda t, v: (point(t, v), w, (v * 0.261, t * 0.471)), m)
    tube(lambda t: point(t, 0.554), lambda t: 0.0019 * (1.01 - t), w, ruff, 11, 4)


def droplet(c, w, r, m):
    oval(c, r * X, r * Y, 1.34 * r * Z, m, w)
    arc([c, c + 2.7 * r * Z], lambda t: r * (1 - 0.909 * t), w, m)


slate = fur("Cairn granite", (0.379, 0.367, 0.343), 721)
brow = fur("Crown slate", (0.349, 0.327, 0.301), 451)
moss = fur("Lichen", (0.579, 0.567, 0.388), 291)
quartz = finish("Fog quartz", (0.191, 0.174, 0.142), rough=0.858)


# Unequal joint planes on the burial slates with pale silica intrusions.
def rock(c, a, b, h, w, m=slate):
    n = a.cross(b).normalized()
    phase = rand(0, tau)
    options = [
        (0.81, -0.731),
        (1, -0.517),
        (0.888, 0.717),
        (0.427, 0.986),
        (-0.673, 0.89),
        (-1, 0.211),
        (-0.787, -0.761),
        (-0.279, -1),
    ]
    points = [
        x * rand(0.846, 1.106) * a + y * rand(0.869, 1.073) * b for x, y in options
    ]

    def facet(t, v):
        q = points[round(v * 8) % 8]
        r, d = [(0.03, -0.77), (0.84, -0.71), (1, 0.107), (0.73, 0.79), (0.07, 0.941)][
            round(t * 4)
        ]
        return c + r * q + h * (d + 0.186 * sin(v * tau * 3 + phase)) * n

    start = len(mesh.faces)
    grid(4, 8, lambda t, v: (facet(t, v), w, (v, t)), m)
    mesh.flat.update(range(start, len(mesh.faces)))
    for k in range(3):
        i = rng.randrange(8)
        p = facet(0.74, i / 8)
        q = facet(0.74, (i + 1) / 8)
        arc([p, p.lerp(q, 0.47) + 0.002 * n, q], 0.0015, w, quartz, 5, 4)
    arc(
        [
            facet(0.74, 0),
            c + h * n + 0.04 * a,
            c + 0.29 * b + 0.93 * h * n,
            facet(0.74, 0.5),
        ],
        0.0014,
        w,
        quartz,
        12,
        4,
    )


def lichen(c, w):
    for i in range(18):
        p = c + V((rand(-0.032, 0.032), rand(-0.051, 0.051), rand(-0.037, 0.037)))
        d = V((rand(-0.039, 0.039), rand(-0.019, 0.033), rand(-0.079, 0.017)))
        arc(
            [p, p + 0.71 * d + 0.011 * X, p + d],
            lambda t: 0.004 * (1.02 - t),
            w,
            moss,
            6,
            4,
        )
        for s in sides:
            q = p + 0.653 * d + s * 0.014 * X
            oval(q, 0.011 * X, 0.008 * Y, 0.007 * Z, moss, w, 6, 4)


def bodyPoint(t, v, d=0):
    x, z, h = profile(
        [
            (0.062, 0.079, 1.044),
            (0.159, 0.189, 1.021),
            (0.141, 0.158, 1.062),
            (0.149, 0.149, 1.091),
            (0.169, 0.196, 1.004),
            (0.209, 0.236, 1.01),
            (0.274, 0.301, 1.046),
            (0.268, 0.279, 1.063),
            (0.201, 0.231, 1.066),
            (0.112, 0.159, 1.128),
        ],
        t,
    )
    return V(((x + d) * sin(v * tau), 0.661 - 1.266 * t, h + (z + d) * cos(tau * v)))


def tw(t):
    return mix("Root", "Chest", ease((t - 0.126) / 0.374))


grid(51, 41, lambda t, v: (bodyPoint(t, v), tw(t), (v * 1.641, t * 1.619)), panel)
for s in sides:
    for j in range(133):
        t = rand(0.137, 0.817)
        v = rand(0.137, 0.449) * s
        lock(
            bodyPoint(t, v),
            V((rand(0, 0.043) * s, 0.101, rand(-0.182, 0.017))),
            tw(t),
            rand(0.011, 0.028),
            ruff if j % 3 else panel,
        )


def neckline(t):
    return path(
        [V((0, -0.354, 1.018)), V((0, -0.516, 1.127)), V((0, -0.719, 1.094)), head], t
    )


def throat(t, v, d=0):
    a = tau * v
    q = neckline(min(1, t + 0.001)) - neckline(max(0, t - 0.001))
    r = mesh.smooth([0.274, 0.239, 0.214, 0.153], 3 * t) + d
    return neckline(t) + r * (X * sin(a) + X.cross(q.normalized()) * 1.156 * cos(a))


def nw(t):
    return (
        mix("Chest", "Neck", ease(t / 0.426))
        if t < 0.5
        else mix("Neck", "Head", ease((t - 0.553) / 0.451))
    )


grid(33, 31, lambda t, v: (throat(t, v), nw(t), (v, t)), panel)
for j in range(126):
    t = rand(0.039, 0.947)
    v = rand(0.113, 0.874)
    lock(
        throat(t, v),
        V((rand(-0.031, 0.031), rand(0.049, 0.127), rand(-0.169, -0.051))),
        nw(t),
        rand(0.012, 0.034),
        panel if j % 3 else ruff,
    )
for s in sides:
    for j in range(29):
        a = bodyPoint(rand(0.606, 0.861), s * rand(0.178, 0.321))
        lock(
            a,
            V((s * rand(0.03, 0.11), 0.043, -rand(0.139, 0.378))),
            group(f"Shoulder.{s}"),
            rand(0.013, 0.039),
        )

# Narrow, stepped snout. Recess the pupils behind a torn parapet of shale.
oval(head, 0.144 * X, 0.183 * Y, 0.159 * Z, panel, H, 29, 19)


def bridge(t):
    return head + (0.016 + 0.346 * t) * F - (0.017 + 0.176 * t**1.68) * Z


def muzzle(t, v):
    a = tau * v
    return bridge(t) + (0.112 - 0.073 * t) * (X * sin(a) + Z * cos(a))


grid(31, 34, lambda t, v: (muzzle(t, v), H, (t, v)), panel)
for i in range(4):
    t = 0.218 + 0.217 * i
    rock(
        bridge(t) + (0.094 - 0.059 * t) * Z,
        0.104 * (1 - 0.59 * t) * X,
        0.096 * (Y + (0.117 + 0.639 * t) * Z),
        0.034,
        H,
        brow if i % 2 else slate,
    )
nose = bridge(1)
oval(nose, 0.046 * X, 0.049 * Y, 0.034 * Z, dark, H, 18, 12)
rock(nose + 0.021 * Z, 0.039 * X, 0.061 * (Y + 0.73 * Z), 0.021, H)
jaw = group("Jaw")


def chin(t):
    return bridge(t) - (0.119 - 0.059 * t) * Z + 0.017 * Y


arc([chin(i / 12) for i in range(13)], lambda t: 0.059 - 0.037 * t, jaw, lip, 23, 10)
for j in range(5):
    t = 0.151 + 0.191 * j
    rock(
        chin(t) - (0.039 - 0.018 * t) * Z,
        (0.081 - 0.059 * t) * X,
        -0.067 * (Y + (0.233 + 0.548 * t) * Z),
        0.024,
        jaw,
        brow,
    )
for s in sides:
    c = head + 0.137 * s * X + 0.121 * F + 0.009 * Z
    oval(c, 0.027 * X, 0.047 * Y, 0.024 * Z, dark, H)
    oval(c + 0.022 * s * X + 0.021 * F, 0.014 * X, 0.029 * Y, 0.009 * Z, glow, H, 19, 9)
    bead(c + 0.036 * s * X + 0.029 * F, 0.003, H, pearl)
    rock(c + 0.046 * Z, 0.071 * X, 0.101 * Y + 0.017 * Z, 0.041, H, brow)
    rock(c + 0.075 * Y - 0.034 * Z, 0.098 * Y, 0.063 * (s * Z + 0.256 * X), 0.019, H)
    for j in range(8):
        t = 0.231 + j * 0.097
        for u in [0, 1]:
            p = (
                (chin(t) if u else bridge(t))
                + s * ((0.056 - 0.033 * t) if u else (0.079 - 0.057 * t)) * X
                + Z * (0.019 if u else -0.033)
            )
            arc(
                [
                    p,
                    p + 0.009 * Y + (0.039 if j == 5 else 0.023) * (1 if u else -1) * Z,
                ],
                lambda t: 0.009 * (1.013 - t),
                jaw if u else H,
                quartz,
                7,
                5,
            )
    w = group(f"Ear.{s}")
    d = ears[s]
    arc(
        [
            d,
            d + 0.057 * s * X + 0.053 * Y + 0.049 * Z,
            d + 0.089 * s * X + 0.164 * Y + 0.177 * Z,
        ],
        lambda t: 0.061 * (1.019 - t),
        w,
        panel,
        13,
        8,
    )
    for j in range(13):
        p = d + 0.059 * s * X + rand(0, 0.059) * Y
        lock(
            p,
            V((s * rand(0.013, 0.073), rand(0.07, 0.172), rand(0.071, 0.179))),
            w,
            0.018,
        )
    for j in range(36):
        p = head + V((s * rand(0.087, 0.134), rand(-0.026, 0.103), rand(-0.113, 0.046)))
        lock(p, V((s * rand(0.016, 0.044), 0.119, rand(-0.127, 0.013))), H, 0.021)
    for j in range(5):
        p = bridge(0.682 + j * 0.037) + 0.047 * s * X
        arc(
            [p, p + 0.043 * s * X, p + 0.076 * s * X + 0.064 * Y - 0.041 * Z],
            0.001,
            H,
            strand,
            14,
            4,
        )

for j in range(8):
    t = 0.111 + j * 0.107
    p = bodyPoint(t, 0, -0.009)
    rock(p, 0.148 * X, 0.126 * Y + 0.046 * Z, 0.083, tw(t))
    if j in [1, 4, 6]:
        lichen(p + 0.061 * Z, tw(t))
for s in sides:
    w = group(f"Shoulder.{s}")
    for row in range(2):
        for j in range(4):
            p = V(
                (
                    s * (0.216 + 0.057 * row),
                    -0.591 + 0.236 * j - 0.068 * row,
                    1.298 - 0.179 * row - 0.063 * (j == 3) + 0.021 * sin(j),
                )
            )
            rock(
                p,
                rand(0.091, 0.119) * (X - s * (0.639 + 0.71 * row) * Z),
                rand(0.139, 0.167) * Y + rand(-0.048, 0.051) * Z,
                0.042,
                w,
                brow if j == 0 else slate,
            )
            arc(
                [
                    p - 0.042 * Y + 0.059 * s * X,
                    p + 0.099 * s * X - 0.078 * Z,
                    p + 0.134 * Y - 0.083 * Z + 0.066 * s * X,
                ],
                0.003,
                w,
                glow,
            )
            if (row + j) % 2 == 0:
                lichen(p + 0.098 * s * X - 0.101 * Z, w)
    for j in range(3):
        p = V((0.162 * s, 0.29 + 0.119 * j, 1.172 + j * 0.018))
        rock(p, 0.096 * (X - 0.813 * s * Z), 0.111 * Y - 0.017 * Z, 0.044, waist)
        lichen(p + 0.037 * s * X - 0.046 * Z, waist)
    for j in range(3):
        p = V((0.141 * s, -0.526 - 0.102 * j, 1.312 - 0.071 * j))
        rock(
            p,
            0.099 * (X - s * 0.83 * Z),
            0.133 * Y + 0.079 * Z,
            0.052,
            group("Neck"),
            brow,
        )


def tailname(i):
    return "Tail" if i == 0 else f"Tail.{i}"


def tailw(t):
    u = max(0, min(4, t * 5 - 0.5))
    j = min(3, int(u))
    return mix(tailname(j), tailname(j + 1), u - j)


def tail(t, v):
    u = (path(trail, min(1, t + 0.001)) - path(trail, max(0, t - 0.001))).normalized()
    n = u.cross(Z).normalized()
    r = 0.076 * (1 - t) ** 0.594 + 0.003
    return path(trail, t) + r * (n * sin(v * tau) + u.cross(n) * cos(v * tau))


grid(41, 18, lambda t, v: (tail(t, v), tailw(t), (v, t * 1.78)), panel)
for j in range(163):
    t = rand(0.04, 0.948)
    a = tail(t, rand(0, 1))
    lock(
        a,
        V((rand(-0.069, 0.059), rand(0.046, 0.167), rand(-0.257, 0.011))),
        tailw(t),
        rand(0.011, 0.033),
        ruff if j % 3 else panel,
    )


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


for (e, s), (a, k, h, p) in legs.items():
    l = f"{e}.{s}"
    thigh, calf = f"Upper.{l}", f"Lower.{l}"
    radii = (
        [0.133, 0.111, 0.094, 0.069, 0.061, 0.049, 0.043, 0.036, 0.032]
        if e > 0
        else [0.161, 0.136, 0.101, 0.084, 0.072, 0.064, 0.059, 0.041, 0.032]
    )
    f, g = limb(a, k, h, thigh, calf, radii, lambda u, v: (v, u * 1.164))
    oval(a, 0.111 * X, 0.132 * Y, 0.124 * Z, panel, group(thigh), 19, 13)
    for i in range(39):
        t = rand(0.049, 0.881)
        b = f(t, rand(0, 1))
        lock(b, 0.057 * Y - 0.123 * Z, g(t), 0.017, panel if i % 3 == 0 else ruff)
    w = group(f"Hock.{l}")
    oval(h, 0.046 * X, 0.05 * Y, 0.041 * Z, panel, w)
    arc([h, h.lerp(p, 0.67), p], lambda t: 0.039 - 0.007 * sin(pi * t), w, ruff, 21, 13)
    for i in range(9):
        lock(h.lerp(p, i / 9), 0.046 * Y - 0.062 * Z, w, 0.014)

    w = group(f"Paw.{l}")
    c = p + 0.059 * F - 0.019 * Z
    oval(c, 0.068 * X, 0.082 * Y, 0.041 * Z, panel, w, 21, 13)
    oval(p, 0.049 * X, 0.052 * Y, 0.048 * Z, panel, w, 18, 11)
    oval(c - 0.037 * Z, 0.047 * X, 0.049 * Y, 0.0096 * Z, dark, w)
    for i in range(4):
        d = c + 0.047 * (i - 1.5) * X + (0.103 - 0.023 * abs(i - 1.5)) * F - 0.016 * Z
        oval(d, 0.019 * X, 0.046 * Y, 0.029 * Z, ruff, w, 16, 9)
        oval(d - 0.023 * Z, 0.016 * X, 0.026 * Y, 0.0076 * Z, lip, w, 14, 8)
        arc(
            [d + 0.011 * F, d + 0.037 * F, d + 0.073 * F - 0.027 * Z],
            lambda t: 0.013 * (1.02 - t),
            w,
            claw,
            9,
        )
        lock(d + 0.006 * Z, 0.031 * Y + 0.027 * Z, w, 0.011, panel)
        rock(d + 0.018 * Z, 0.015 * X, 0.032 * Y, 0.017, w, brow)


mesh.finish("A ridge that learned to walk")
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
            + 0.036 * step * cos(p)
            + 0.054 * inhale
            - 0.071 * vent
            + 0.065 * hit,
            -0.019 * breath
            + 0.066 * inhale
            - 0.267 * vent
            + 0.039 * recover
            + 0.111 * hit,
            -0.017
            + 0.014 * breath
            - 0.028 * step * cos(2 * p)
            - 0.063 * inhale
            - 0.094 * vent
            - 0.118 * back
            - 0.211 * kneel,
        )
    )
    key("Root", Q(), offset)
    turn = Q(
        Z,
        0.055 * breath
        + 0.077 * step * cos(p)
        + 0.169 * inhale
        - 0.172 * vent
        - 0.139 * hit
        + 0.137 * trace,
    ) @ Q(
        X,
        0.029 * cos(p)
        + 0.037 * step * sin(2 * p)
        - 0.136 * inhale
        + 0.082 * vent
        - 0.187 * hit
        - 0.069 * trace
        + 0.121 * bow,
    )
    key("Chest", turn)
    bend = Q(
        Z, 0.137 * breath - 0.267 * inhale + 0.194 * vent - 0.229 * hit + 0.229 * trace
    ) @ Q(
        X,
        0.062 * cos(p)
        + 0.053 * step
        - 0.372 * inhale
        + -0.209 * vent
        - 0.231 * hit
        + 0.279 * trace
        + 0.044 * bow,
    )
    tilt = Q(
        Z,
        -0.084
        + 0.159 * breath
        + 0.051 * step
        - 0.113 * inhale
        + 0.039 * vent
        - 0.369 * hit
        - 0.421 * trace,
    ) @ Q(
        X,
        0.038
        + 0.066 * cos(p)
        - 0.418 * inhale
        + -0.361 * vent
        + 0.171 * hit
        + 0.391 * trace
        + 0.097 * bow,
    )
    key("Neck", bend)
    key("Head", tilt)
    key(
        "Jaw",
        Q(
            X,
            0.061
            + 0.046 * breath
            + 0.344 * inhale
            + 0.022 * vent
            + 0.421 * cue(19, 36, 39, 49)
            + 0.169 * hit
            + 0.221 * trace
            + 0.098 * step,
        ),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                Y,
                s
                * (
                    0.091 * breath
                    + 0.141 * step * cos(2 * p + s)
                    - 0.173 * inhale
                    + 0.413 * vent
                    + 0.211 * hit
                    - 0.219 * trace
                    + 0.227 * kneel
                ),
            )
            @ Q(Z, s * 0.133 * sin(p + s)),
        )
        key(
            f"Shoulder.{s}",
            Q(
                Y,
                -s
                * (
                    0.014
                    + 0.024 * sin(p + s)
                    + 0.372 * inhale
                    + 0.072 * vent
                    + 0.061 * trace
                ),
            )
            @ Q(X, -0.021 + 0.066 * step * cos(p) * s - 0.061 * hit),
        )
    for (e, s), (a, k, h, foot) in legs.items():
        phase = p + pi * (s * e < 0)
        lift = step * max(0, sin(phase)) ** 2
        to = (
            foot
            + 0.233 * step * cos(phase) * F
            + 0.167 * lift * Z
            + (0.201 * trace * Z - 0.106 * trace * Y if s == e == 1 else V((0, 0, 0)))
        )
        hock = Q(
            X,
            e
            * (
                0.316 * lift
                + 0.182 * kneel
                + 0.123 * inhale
                - 0.134 * vent
                + 0.041 * back
            ),
        )
        target = to - hock @ (foot - h)
        origin = chest + turn @ (a - chest) if e > 0 else a
        upper, lower, slide = solve(
            a, k, h, origin + offset, target, e * Y + 0.154 * s * X
        )
        base = turn if e > 0 else Q()
        key(f"Upper.{e}.{s}", base.inverted() @ upper, base.inverted() @ slide)
        key(f"Lower.{e}.{s}", upper.inverted() @ lower)
        key(f"Hock.{e}.{s}", lower.inverted() @ hock)
        key(f"Paw.{e}.{s}", hock.inverted())
    for j in range(5):
        key(
            tailname(j),
            Q(
                Z,
                0.181 * sin(p - 0.472 * j)
                + 0.141 * step * cos(p - j * 0.34)
                + 0.176 * inhale
                - 0.312 * vent
                + 0.117 * hit
                + 0.208 * trace * sin(3 * p - 0.43 * j),
            )
            @ Q(
                X,
                0.045 * sin(p - j * 0.423)
                + 0.027 * step
                + 0.084 * vent
                + 0.138 * kneel * (j == 0)
                + 0.144 * trace,
            ),
        )


bake(rig, tuple(counts.values()), pose)
