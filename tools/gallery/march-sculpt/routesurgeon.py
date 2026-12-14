"""Route Surgeon • Living Detour. Blender 4.3 -- model.glb."""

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
    "Route Surgeon", bpy.data.armatures.new("Last Pest Cart")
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
rng = random.Random(4089)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0.044, 1.248))
head = V((0, -0.177, 2.253))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.126, 0.039, 1.184))
    knee = V((s * 0.172, -0.083 + s * 0.038, 0.663))
    ankle = V((s * 0.214, 0.049 + s * 0.129, 0.174))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle + 0.144 * F, f"Shin.{s}")
    shoulder = V((s * 0.205, 0.014, 1.932 + 0.039 * s))
    elbow = V((-0.387, -0.111, 1.513)) if s < 0 else V((0.418, 0.059, 1.528))
    wrist = V((-0.377, -0.537, 1.356)) if s < 0 else V((0.481, -0.137, 1.086))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist + 0.118 * F, "Root")
    joint(f"Skirt.{s}", hip, hip - 0.492 * Z, "Root")
    joint(f"Spur.{s}", knee, knee + 0.148 * s * X, f"Shin.{s}")
muzzle = head + V((0, -0.197, -0.041))
joint("Lantern", muzzle, muzzle - 0.271 * Z, "Head")
palm = arms[-1][2]
forward = V((-0.336, -0.794, -0.507)).normalized()
edge = V((0.881, -0.271, -0.478))
normal = forward.cross(edge).normalized()
edge = normal.cross(forward).normalized()
pivot = palm + 0.341 * forward
joint("Shears", pivot, pivot + 0.38 * forward, "Hand.-1")
joint("Shank", pivot, pivot + 0.35 * forward + 0.191 * edge, "Shears")
joint("Index", palm, palm + 0.155 * forward, "Hand.-1")
N = 10


def line(u):
    return V(
        (
            (u - 0.5) * 1.761,
            -0.868 + 0.141 * sin(tau * u),
            1.516 + 0.099 * cos(tau * u * 2),
        )
    )


for j in range(N + 1):
    c = line(j / N)
    joint(f"Thread.{j}", c, c - 0.123 * Z, "Root")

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
tar = finish("Oiled leather", (0.034, 0.019, 0.012), 0.215, 0.435)
iron = finish("Ink", (0.038, 0.037, 0.034), 0.759, 0.279)
horn = finish("Ebony", (0.011, 0.008, 0.006), 0.631, 0.289)
brass = finish("Survey brass", (0.263, 0.147, 0.063), 0.728, 0.363)
gold = finish("Leaf", (0.472, 0.303, 0.152), 0.797, 0.317)
steel = finish("Etched", (0.238, 0.209, 0.163), 0.759, 0.327)
thread = finish("Living route", (0.931, 0.022, 0.009), glow=0.897)
twine = finish("Bookbinder", (0.236, 0.143, 0.071), 0.279, 0.393)
silk = finish("Torn edge", (0.496, 0.366, 0.219), 0.093, 0.531)
light = finish("Quarantine", (0.811, 0.31, 0.048), glow=1.392)


def mapcloth():
    m = finish("Road skin", (0.39, 0.271, 0.162), 0.079, 0.598)
    m.use_nodes = True
    t = m.node_tree
    bs = t.nodes["Principled BSDF"]
    im = bpy.data.images.new("Ways", width=512, height=512)
    y, x = np.mgrid[:512, :512] / 512
    a = (
        x
        + 0.014 * np.cos(tau * (y * 6 + x))
        + 0.034 * np.sin(2 * tau * y)
        + 0.008 * np.sin(tau * (12 * x + 9 * y))
    )
    b = (
        y
        + 0.034 * np.sin(3 * tau * x)
        + 0.017 * np.cos(tau * (y * 3 + x * 2))
        + 0.004 * np.sin(tau * (x * 21 - y * 14))
    )
    near = lambda d: abs(d - np.rint(d))
    rng = np.random.default_rng(1951)
    mottle = rng.normal(0.791, 0.039, x.shape) - 0.038 * np.sin(a * 81 + b * 48)
    dist = np.minimum(near(a * 9), near(b * 8))
    roads = np.minimum(near((a + b) * 4), near((a - b) * 3))
    towns = np.hypot(near(a * 9), near(b * 8))
    val = (
        mottle
        - 0.184 * (dist < 0.024)
        - 0.45 * (roads < 0.015)
        - 0.418 * (abs(towns - 0.085) < 0.027)
        - 0.367 * (towns < 0.039)
        + 0.093 * (abs(roads - 0.018) < 0.003)
    )
    rgba = np.ones((512, 512, 4), np.float32)
    rgba[:, :, :3] = np.clip(val[:, :, None] * (1.0, 0.887, 0.735), 0.035, 1)
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = im
    t.links.new(tex.outputs[0], bs.inputs["Base Color"])
    return m


panel = mesh.front = mapcloth()


def branch(p, q, w, d=1, r=0.009):
    e = q - p
    arc([p, q], lambda t: r * (1 - 0.62 * t), w, brass, 6)
    for t in [0.17, 0.56, 0.817]:
        bead(p + e * t, r * 1.272, w, gold)
    if d:
        for s in sides:
            branch(q, q + 0.429 * e + 0.041 * s * Z - 0.016 * Y, w, d - 1, r * 0.757)


def band(p, q, r, w, m, n=4):
    e = (q - p).normalized()
    a = e.orthogonal().normalized()
    b = e.cross(a)
    arc([p, q], r, w, m, 6, 13)
    for j in range(n):
        c = p.lerp(q, (j + 0.5) / n)
        ring(c, r * a, r * b, 0.004, w, brass, 14, 5)


def coat(t, v, d=0):
    x, y, u = profile(
        [
            (0.184, 0.151, 0.041),
            (0.159, 0.137, 0.071),
            (0.132, 0.107, 0.064),
            (0.167, 0.128, 0.029),
            (0.218, 0.149, -0.009),
            (0.237, 0.134, 0.007),
            (0.092, 0.091, 0.023),
        ],
        t,
    )
    a = tau * v
    return V(((x + d) * sin(a), u - (y + d) * cos(a), 1.099 + 0.948 * t))


def cw(t):
    return mix("Root", "Chest", ease((t - 0.13) / 0.271))


grid(29, 47, lambda t, v: (coat(t, v, -0.001), cw(t), (v, t)), tar)
for s in sides:

    def paper(t, v, r=0):
        a = 0.018 + 0.064 * t**2
        return coat(t, s * (a + (0.5 - a) * v), 0.012 + r + 0.003 * sin(v * 37 + t * 8))

    grid(36, 38, lambda t, v: (paper(t, v), cw(t), (v, t)), panel)
    for v in [0.001, 0.247, 0.469, 0.971]:
        tube(lambda t: paper(t, v, 0.004), 0.0056, cw, tar, 21)
        for j in range(20):
            t = (j + 0.43) / 20
            arc(
                [
                    paper(t, v - 0.017, 0.003),
                    paper(t + 0.007, v, 0.016),
                    paper(t + 0.012, v + 0.017, 0.002),
                ],
                0.0027,
                cw(t),
                twine,
                6,
                4,
            )
    for i in range(2):

        def bandoleer(t):
            return 0.096 + 0.016 * cos(pi * t) + i * 0.018

        tube(lambda t: paper(t, bandoleer(t), 0.008), 0.007, cw, tar, 36)
    for j in range(22):
        t = 0.099 + 0.04 * j
        arc(
            [
                paper(t, bandoleer(t) - 0.039, 0.009),
                paper(t, bandoleer(t) - 0.012, 0.023),
                paper(t, bandoleer(t) + 0.015, 0.01),
            ],
            0.004,
            cw(t),
            brass,
            7,
        )
    for j in range(13):
        t = 0.222 + 0.051 * j
        c = coat(t, 0.007 * s, 0.013)
        arc([c, paper(t, 0.004, 0.017)], 0.0057, cw(t), brass)
        bead(c, 0.009, cw(t), gold)
# Belt and quartered brass satchel.
for i in range(6):
    tube(
        lambda v: coat(0.11 + 0.064 * sin(v * tau + 0.318) + 0.012 * i, v, 0.033),
        0.008,
        waist,
        brass if i in [0, 5] else tar,
        46,
    )
for j in range(15):
    a = j / 15
    bead(coat(0.133 + 0.064 * sin(tau * a + 0.318), a, 0.041), 0.009, waist, gold)
satchel = V((0, -0.151, 1.097))


def case(p, x, y, z, w, m):
    def surface(t, v):
        s = [
            (-1, -0.831),
            (-0.861, -1),
            (0.861, -1),
            (1, -0.831),
            (1, 0.831),
            (0.861, 1),
            (-0.861, 1),
            (-1, 0.831),
            (-1, -0.831),
        ]
        a, b = s[round(v * 8)]
        k = [0.001, 0.907, 1, 1, 0.907, 0.001][round(5 * t)]
        return (
            p
            + k * (x * a * X + y * b * Y)
            + z * [-1, -1, -0.877, 0.877, 1, 1][round(5 * t)] * Z
        )

    grid(5, 8, lambda t, v: (surface(t, v), w, (t, v)), m)


w = group("Hem")
case(satchel, 0.129, 0.051, 0.099, w, tar)
case(satchel - 0.019 * Y + 0.051 * Z, 0.129, 0.047, 0.052, w, horn)
for s in sides:
    p = satchel + 0.076 * s * X + 0.066 * F
    case(p, 0.017, 0.012, 0.107, w, tar)
    ring(p + 0.017 * F, 0.023 * X, 0.029 * Z, 0.004, w, brass, 18)
    for j in range(4):
        bead(p + 0.013 * F + (0.072 - 0.043 * j) * Z, 0.005, w, gold)


# Scroll mask opens into a hollow muzzle instead of a mouth.
def hood(t, v, d=0):
    x, y, z = profile(
        [
            (0.082, 0.076, -0.053),
            (0.117, 0.092, 0.009),
            (0.143, 0.119, 0.058),
            (0.124, 0.108, 0.107),
            (0.079, 0.064, 0.133),
        ],
        t,
    )
    a = tau * v
    return head + V(
        (
            (x + d) * sin(a),
            0.114 - 0.331 * t,
            z - 0.169 * t + 0.081 * sin(pi * t) + (y + d) * cos(a),
        )
    )


grid(34, 36, lambda t, v: (hood(t, v, -0.008), H, (t, v)), iron)
for i in range(-4, 4):

    def panelpt(t, v, d=0):
        return hood(
            t * (1 - 0.089 * (i % 2) - 0.041 * cos(v * 17)),
            (i + v) / 9,
            0.002 + d + 0.003 * sin(t * 9),
        )

    grid(22, 8, lambda t, v: (panelpt(t, v), H, (t * 0.771, (v + i) / 8)), panel)
    tube(lambda t: panelpt(t, 0.001, 0.004), 0.0038, H, tar, 21)
    for j in range(10):
        t = (j + 0.49) / 10
        arc(
            [
                panelpt(t, -0.177, 0.002),
                panelpt(t + 0.021, 0, 0.012),
                panelpt(t + 0.036, 0.241, 0.003),
            ],
            0.0028,
            H,
            twine,
            5,
            4,
        )
for s in sides:
    c = head + s * 0.121 * X + 0.058 * Z
    oval(c, 0.024 * X, 0.052 * Y, 0.051 * Z, brass, H)
    ring(c + 0.018 * s * X, 0.041 * Y, 0.041 * Z, 0.006, H, gold)
    bead(c + 0.026 * s * X, 0.019, H, iron)
    for j in range(8):
        bead(
            c + 0.022 * s * X + 0.041 * (Y * sin(j * pi / 4) + Z * cos(j * pi / 4)),
            0.005,
            H,
            tar,
        )


# Cowl folds over a black column, steel staples close the bound spine.
def neck(t):
    return path(
        [
            V((0, 0.033, 1.911)),
            V((0, 0.029, 2.066)),
            head - 0.033 * Z,
            head + 0.046 * Z,
        ],
        t,
    )


def nw(t):
    return mix("Chest", "Head", ease((t - 0.159) / 0.649))


tube(neck, 0.079, nw, tar, 24, 19)
for i in range(10):
    t = i / 10
    ring(neck(t), 0.079 * X, 0.08 * Y - 0.038 * Z, 0.008, nw(t), iron)
    for s in sides:
        bead(neck(t) + 0.071 * F + 0.029 * Z + 0.029 * s * X, 0.006, nw(t), brass)
for s in sides:

    def fall(t, v):
        return neck(t) + V(
            (
                s * (0.176 - 0.083 * t - 0.029 * sin(pi * t)) * sin(v * 2.513 + 0.511),
                -0.111 * cos(v * 2.513 + 0.511) + 0.046 * (1 - t),
                -0.077 * (1 - t),
            )
        )

    grid(21, 22, lambda t, v: (fall(t, v), nw(t), (t * 0.771, v * 0.731)), panel)
    tube(lambda t: fall(t, 0.0), 0.004, nw, tar, 23)
    for j in range(11):
        t = (j + 0.39) / 11
        arc(
            [
                fall(t, -0.036),
                fall(t + 0.017, 0.006) + 0.009 * F,
                fall(t + 0.029, 0.073),
            ],
            0.0031,
            nw(t),
            twine,
        )
# Respirator suspended by a hinged nose ring.
band(head + 0.119 * F + 0.074 * Z, muzzle, 0.049, H, iron)
ring(muzzle, 0.048 * X, 0.048 * Z, 0.008, H, brass)
w = group("Lantern")
c = muzzle - 0.207 * Z
for s in sides:
    arc(
        [
            muzzle,
            c + 0.089 * Z + s * 0.066 * X,
            c + s * 0.057 * X,
            c - 0.065 * Z + 0.042 * s * X,
        ],
        0.006,
        w,
        brass,
    )
    ring(c + 0.06 * Z + s * 0.064 * X, 0.017 * Z, 0.018 * Y, 0.005, w, gold)
band(c + 0.082 * Z, c - 0.064 * Z, 0.052, w, iron, 6)
oval(c + 0.043 * F, 0.023 * X, 0.019 * Y, 0.041 * Z, light, w)
for i in range(7):
    u = X * sin(i * tau / 7) + Y * cos(i * tau / 7)
    arc(
        [
            c + 0.079 * Z + 0.058 * u,
            c + 0.065 * u,
            c - 0.071 * Z + 0.046 * u,
            c - 0.14 * Z + 0.039 * u,
        ],
        lambda t: 0.007 * (1.02 - t),
        w,
        gold,
    )
for j in [0, 1]:
    ring(c + (0.064 - 0.117 * j) * Z, 0.067 * X, 0.067 * Y, 0.009, w, brass)

for s in sides:
    w = group(f"Skirt.{s}")

    def tail(t, v, r=0):
        a = s * (0.047 + 0.453 * v + 0.041 * t)
        z = 0.469 + 0.143 * cos(v * 11) + 0.062 * sin(12 * v) + 0.052 * sin(55 * v)
        return V(
            (
                (0.196 + 0.147 * t + r) * sin(a * tau),
                0.029 + 0.079 * t - (0.186 + 0.143 * t + r) * cos(a * tau),
                1.249 - z * t,
            )
        )

    grid(31, 47, lambda t, v: (tail(t, v), w, (v, t)), panel)
    for a in [0.011, 0.31, 0.61, 0.977]:
        tube(lambda t: tail(t, a, 0.005), 0.005, w, tar, 21)
        for j in range(14):
            t = (j + 0.41) / 14
            arc(
                [
                    tail(t, a - 0.017),
                    tail(t + 0.011, a, 0.014),
                    tail(t + 0.017, a + 0.011),
                ],
                0.003,
                w,
                brass,
                6,
                5,
            )
    for a in range(15):
        v = a / 15
        arc(
            [tail(0.952, v), tail(1, v) - rand(0.023, 0.08) * Z],
            lambda t: 0.005 * (1.02 - t),
            w,
            twine,
        )
# Cartographers' brass instrument projects above the nape.
arch = [
    V((0, 0.189, 1.776)),
    V((0, 0.291, 1.938)),
    V((0, 0.266, 2.284)),
    V((0, 0.071, 2.484)),
    V((0, -0.142, 2.472)),
]


def flex(t):
    return mix("Chest", "Head", ease(t))


arc(arch, 0.017, flex, iron, 38, 11)
for i in range(16):
    t = (i + 0.36) / 16
    a = path(arch, t)
    b = path(arch, t + 0.01) - a
    ring(a, 0.021 * X, 0.022 * b.normalized().cross(X), 0.004, flex(t), brass)
    if i % 4 == 1:
        s = (-1) ** (i // 4)
        branch(a, a + 0.156 * s * X + 0.067 * Z, flex(t), 2)

# Two free landmarks are connected by a thread of eleven moving points.
for j in range(N):
    a = line(j / N)
    b = line((j + 1) / N)

    def wt(t):
        return mix(f"Thread.{j}", f"Thread.{j+1}", t)

    tube(lambda t: a.lerp(b, t), 0.0054, wt, thread, 6)
    tube(
        lambda t: a.lerp(b, t) + 0.005 * Y * sin(29 * t) + 0.005 * Z * cos(29 * t),
        0.0021,
        wt,
        brass,
        18,
        4,
    )
    bead(a, 0.008, wt(0), thread)
for j in [0, N]:
    c = line(j / N)
    w = group(f"Thread.{j}")
    case(c, 0.029, 0.023, 0.068, w, brass)
    case(c + 0.018 * F, 0.023, 0.011, 0.059, w, tar)
    bead(c + 0.03 * F, 0.012, w, thread)
    ring(c + 0.031 * F, 0.017 * X, 0.02 * Z, 0.004, w, gold)
    bead(c + 0.081 * Z, 0.023, w, iron)
    arc([c - 0.045 * Z, c - 0.139 * Z], lambda t: 0.012 * (1.01 - t), w, gold)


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


def marked(a, k, h, j, l, r, s, spur):
    f, g = limb(a, k, h, j, l, r, lambda t, v: (t, v * 0.751))
    for v in [0.021, 0.491]:
        tube(lambda t: f(t, v), 0.004, g, tar, 21)
        for i in range(21):
            t = (i + 0.63) / 21
            arc(
                [
                    f(t, v - 0.045),
                    f(t + 0.009, v).lerp(path([a, k, h], t), -0.137),
                    f(t + 0.013, v + 0.041),
                ],
                0.003,
                g(t),
                twine,
                5,
                4,
            )
    for t in [0.167, 0.491, 0.916]:
        tube(lambda v: f(t, v), 0.0058, g(t), iron, 28)
        for i in range(10):
            v = i / 10
            arc(
                [
                    f(t - 0.019, v),
                    f(t, v).lerp(path([a, k, h], t), -0.127),
                    f(t + 0.013, v),
                ],
                0.0032,
                g(t),
                brass,
                5,
                4,
            )
        c = path([a, k, h], t)
        branch(
            c + 0.041 * s * X,
            c + 0.145 * s * X + 0.056 * Z,
            spur if 0.45 < t < 0.54 else g(t),
            1,
            0.008,
        )


for s in sides:
    a, k, h = legs[s]
    marked(
        a,
        k,
        h,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.103, 0.102, 0.087, 0.073, 0.061, 0.067, 0.052, 0.042, 0.041],
        s,
        group(f"Spur.{s}"),
    )
    w = group(f"Foot.{s}")
    b = h + 0.047 * F - 0.062 * Z
    band(h + 0.049 * Z, b, 0.042, w, iron, 5)
    oval(b, 0.036 * X, 0.036 * Y, 0.038 * Z, brass, w)
    c = h + 0.114 * F - 0.166 * Z
    arc([b, c], lambda t: 0.029 - 0.022 * t, w, steel, 9, 9)
    oval(c, 0.012 * X, 0.017 * Y, 0.00771 * Z, iron, w)
    arc(
        [h, h + 0.043 * Y - 0.056 * Z, h + 0.074 * Y - 0.154 * Z],
        lambda t: 0.022 - 0.018 * t,
        w,
        iron,
    )
    a, k, h = arms[s]
    marked(
        a,
        k,
        h,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.086, 0.081, 0.071, 0.057, 0.054, 0.056, 0.049, 0.038, 0.034],
        s,
        group(f"Forearm.{s}"),
    )
    w = group(f"Arm.{s}")
    oval(a, 0.088 * X, 0.091 * Y, 0.086 * Z, tar, w)
    for i in range(9):
        v = i / 9 * tau
        e = Y * cos(v) + X * sin(v)
        p = a + 0.081 * e
        arc([p - 0.061 * Z, p, p + 0.053 * Z], 0.005, w, brass)


def finger(pts, w, r):
    arc(pts, lambda t: r * (1 - 0.81 * t), w, iron, 12, 8)
    for i, c in enumerate(pts[:-1]):
        bead(c, r * (1.13 - 0.137 * i), w, brass)
        ring(c, 0.98 * r * X, 0.97 * r * Y, 0.003, w, gold, 12)


h = arms[1][2]
w = group("Hand.1")
oval(h - 0.046 * Z, 0.059 * X, 0.039 * Y, 0.088 * Z, tar, w)
for j in range(4):
    a = h + 0.026 * (j - 1.5) * X - 0.003 * Z
    b = a - 0.117 * Z + 0.014 * (j - 1.5) * X
    c = b - 0.103 * Z + 0.013 * F
    finger([b, c, c + 0.041 * F - 0.081 * Z, c + 0.086 * F - 0.117 * Z], w, 0.014)

    def cover(t, v):
        return (
            a.lerp(b, t)
            + X * 0.014 * (2 * v - 1)
            + 0.041 * F
            - 0.029 * Z * sin(v * pi) * t
        )

    grid(9, 8, lambda t, v: (cover(t, v), w, (v * 0.124, t * 0.241)), panel)
finger(
    [
        h - 0.042 * X,
        h - 0.086 * X + 0.039 * F - 0.046 * Z,
        h - 0.104 * X - 0.121 * Z + 0.061 * F,
        h - 0.093 * X + 0.099 * F - 0.174 * Z,
    ],
    w,
    0.017,
)
w = group("Hand.-1")
oval(palm + 0.031 * forward, 0.058 * X, 0.069 * Y, 0.052 * Z, tar, w)
for j in [-1, 1]:
    w = group("Index" if j < 0 else "Hand.-1")
    for i in range(2):
        p = palm + 0.036 * forward + (0.021 - 0.038 * i) * normal
        c = p + 0.068 * forward - 0.033 * j * edge
        finger(
            [
                p,
                c - 0.041 * j * edge,
                c - 0.026 * normal,
                c + 0.024 * j * edge - 0.024 * forward,
            ],
            w,
            0.017,
        )

# Fixed and hinged scissor leaves meet on one pivot.
for s in sides:
    w = group("Shears" if s > 0 else "Shank")
    a = pivot + 0.009 * s * normal
    u = forward * cos(0.125) + edge * s * sin(0.125)
    v = -forward * sin(0.125) + edge * s * cos(0.125)
    handle = a - 0.253 * u
    ring(handle, 0.059 * u, 0.039 * v, 0.011, w, brass, 27, 7)
    ring(handle, 0.051 * u, 0.031 * v, 0.003, w, gold, 27)
    band(a - 0.199 * u, a - 0.021 * u, 0.024, w, iron, 5)

    def leaf(t, b):
        half = 0.041 * (1 - t**2) ** 0.716 + 0.0005
        return a + (0.021 + 0.462 * t) * u + v * (b * half + 0.009 * sin(pi * t))

    def section(t, l):
        x, y = [
            (-1, 0),
            (-0.85, 0.63),
            (0.11, 1),
            (0.93, 0.621),
            (1, 0),
            (0.91, -0.633),
            (0.13, -1),
            (-0.88, -0.612),
            (-1, 0),
        ][round(8 * l)]
        return leaf(t, x) + normal * 0.009 * y * (1 - t**3)

    grid(24, 8, lambda t, l: (section(t, l), w, (t, l)), steel)
    tube(lambda t: leaf(t, -1), 0.0021, w, gold, 26)
    for j in range(9):
        t = 0.057 + 0.076 * j
        arc(
            [
                leaf(t, 0.731),
                leaf(t + 0.023, 0.183) + 0.01 * normal,
                leaf(t + 0.048, 0.693),
            ],
            0.0021,
            w,
            brass,
            5,
        )
w = group("Shears")
band(pivot - 0.026 * normal, pivot + 0.026 * normal, 0.041, w, brass, 3)
bead(pivot - 0.026 * normal, 0.027, w, iron)
bead(pivot - 0.047 * normal, 0.013, w, gold)

mesh.finish("Excision of roads")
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
        0.052
        + 0.049 * breath
        + 0.149 * step * cos(p)
        - 0.327 * inhale
        + 0.426 * vent
        - 0.314 * hit
        - 0.187 * trace,
    ) @ Q(
        X,
        0.049
        + 0.036 * cos(p)
        + 0.079 * step
        - 0.091 * inhale
        + 0.317 * vent
        - 0.224 * hit
        + 0.108 * back
        - 0.169 * trace
        + 0.354 * kneel,
    )
    key("Chest", turn)
    nod = Q(
        Z,
        -0.21
        + 0.081 * breath
        + 0.172 * inhale
        - 0.315 * vent
        + 0.297 * hit
        - 0.421 * trace,
    ) @ Q(
        X,
        0.01
        + 0.047 * cos(p)
        - 0.247 * inhale
        - 0.11 * vent
        - 0.29 * trace
        + 0.316 * bow,
    )
    key("Head", nod)
    key(
        "Lantern",
        (turn @ nod).inverted()
        @ Q(
            X,
            -0.119
            + 0.103 * breath
            + 0.266 * step * cos(p)
            + 0.221 * inhale
            - 0.354 * vent
            + 0.132 * back
            - 0.231 * kneel,
        )
        @ Q(Y, 0.093 * sin(p) + 0.239 * hit),
    )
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
        key(
            f"Spur.{s}",
            Q(
                Y,
                0.093 * breath
                + 0.162 * s * step * cos(p)
                - 0.221 * inhale
                + 0.273 * vent
                + 0.231 * hit
                - 0.173 * trace
                + 0.241 * bow,
            ),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = Q(
                Z,
                -0.148 + 0.074 * breath - 0.133 * step - 0.336 * inhale + 0.732 * vent,
            ) @ Q(
                X,
                0.119
                + 0.046 * breath
                - 0.142 * step * sin(p)
                - 1.168 * inhale
                - 0.756 * vent
                - 0.347 * hit
                - 0.281 * kneel
                - 1.516 * trace,
            )
            disp = V(
                (
                    0.027 * breath
                    - 0.069 * step
                    - 0.296 * inhale
                    + 0.223 * vent
                    - 0.197 * hit
                    - 0.015 * trace,
                    -0.043 * breath
                    - 0.147 * step * cos(p)
                    + 0.233 * inhale
                    - 0.479 * vent
                    + 0.127 * hit
                    - 0.139 * kneel,
                    0.024 * breath
                    + 0.093 * step
                    + 0.634 * inhale
                    + 0.137 * vent
                    + 0.186 * hit
                    - 0.151 * back
                    + 0.731 * trace
                    - 0.074 * kneel,
                )
            )
        else:
            hand = Q(Z, 0.13 * breath + 0.247 * inhale - 0.303 * vent) @ Q(
                X,
                0.064 * step
                - 0.981 * inhale
                - 0.536 * vent
                - 0.473 * hit
                - 0.861 * trace
                - 0.393 * bow,
            )
            disp = V(
                (
                    0.037 * breath
                    + 0.061 * step
                    + 0.117 * inhale
                    + 0.338 * vent
                    + 0.178 * hit
                    - 0.091 * trace,
                    -0.079 * breath
                    + 0.119 * step * cos(p)
                    - 0.661 * inhale
                    - 0.138 * vent
                    - 0.264 * hit
                    - 0.531 * kneel
                    - 0.421 * trace,
                    0.063 * breath
                    + 0.067 * step
                    + 0.593 * inhale
                    + 0.342 * vent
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
        if s < 0:
            angle = (
                0.046 * breath
                - 0.269 * cue(9, 28, 42, 49)
                + 0.209 * cue(42, 49, 57, 79)
                + 0.103 * hit
                + 0.129 * trace * cos(6 * p)
                + 0.088 * bow
            )
            key("Shears", Q())
            key("Shank", Q(normal, angle))
            key("Index", Q(normal, -1.734 * angle))
            cut = target + hand @ (0.619 * forward)
    for j in range(N + 1):
        u = j / N
        draw = cue(11 + abs(j - 5) * 3, 49, 49.01, 82 - abs(j - 5) * 3)
        to = line(u)
        to += V(
            (
                0.068 * breath + 0.029 * cos(u * 8 + p) + 0.117 * (u - 0.5) * inhale,
                0.043 * sin(u * 7 + p) + 0.067 * step - 0.139 * inhale,
                0.043 * cos(9 * u + p)
                + 0.151 * inhale
                - 0.283 * kneel
                + 0.363 * trace
                - 0.297 * hit,
            )
        )
        to = to.lerp(
            V(
                (
                    (u - 0.5) * 2.003,
                    -1.612 - 1.182 * abs(2 * u - 1),
                    1.457 + 0.14 * (u - 0.5),
                )
            ),
            draw,
        )
        if j == 5:
            to = to.lerp(cut, draw)
        key(
            f"Thread.{j}",
            Q(Y, 0.082 * breath + 0.131 * hit + 0.164 * trace),
            to - line(u),
        )


bake(rig, tuple(counts.values()), pose)
