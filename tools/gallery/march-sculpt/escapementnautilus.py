"""Escapement Nautilus • Widowed minute. Blender 4.3 -- model.glb."""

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
    "Escapement Nautilus", bpy.data.armatures.new("Hollow Abbey")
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
rng = random.Random(4910)
rand = rng.uniform
root = V((0, 0.164, 1.379))
head = V((0, -0.449, 1.232))
pivot = root - 0.416 * Z
bones["Root"].head = root
bones["Root"].tail = root + 0.368 * Z
joint("Head", head, head + 0.336 * F, "Root")
joint("Pendulum", pivot, pivot - 0.634 * Z, "Root")
joint("Gear", pivot, pivot + 0.119 * Y, "Root")
arms = {}
chambers = {}
for s in sides:
    a = head + 0.164 * s * X + 0.211 * F
    joint(f"Fin.{s}", a, a + 0.436 * s * X, "Head")
    for i in range(5):
        a = (
            head
            + (0.063 + 0.033 * i) * s * X
            + (0.328 - 0.066 * i) * F
            + (0.103 - 0.064 * i) * Z
        )
        m = (
            a
            + s * (0.089 + 0.019 * i) * X
            + (0.49 - 0.021 * i * i) * F
            - Z * (0.147 + 0.091 * i)
        )
        p = m + s * 0.119 * X + (0.263 - 0.141 * i) * F - Z * (0.379 - 0.072 * i)
        arms[s, i] = a, m, p
        joint(f"Arm.{s}.{i}", a, m, "Head")
        joint(f"Curl.{s}.{i}", m, p, f"Arm.{s}.{i}")
for i in range(7):
    a = 1.846 - i * 0.386
    d = Y * cos(a) + Z * sin(a)
    p = root + 0.574 * d
    chambers[i] = p, d
    joint(f"Hour.{i}", p, p + 0.121 * d, "Root")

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


def nacre():
    m = finish("Spiral pearl", (0.364, 0.232, 0.169))
    m.use_nodes = True
    t = m.node_tree
    bs = t.nodes["Principled BSDF"]
    bs.inputs["Metallic"].default_value = 0.36
    bs.inputs["Roughness"].default_value = 0.313
    im = bpy.data.images.new("Iridescence", width=512, height=512)
    y, x = np.mgrid[:512, :512] / 512
    r = np.random.default_rng(491)
    h = r.normal(size=x.shape) * 0.069
    for i in [4, 8, 16]:
        h += (
            r.normal(size=(512 // i, 512 // i)).repeat(i, axis=0).repeat(i, axis=1)
            * 0.031
        )
    h += (
        0.467
        + 0.043 * np.cos(69 * y + 13 * x + 6 * np.sin(26 * x + 14 * y))
        + 0.023 * np.cos(631 * y + 16 * x)
    )
    rgba = np.ones((512, 512, 4), np.float32)
    for i, col in enumerate((0.936, 0.771, 0.707)):
        rgba[:, :, i] = np.clip(
            col * h
            + 0.034 * np.cos(61 * x + 17 * y + 3.91 * i + 4 * np.sin(51 * y + 11 * x)),
            0.013,
            1,
        )
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = im
    t.links.new(tex.outputs[0], bs.inputs["Base Color"])
    return m


panel = mesh.front = nacre()
sand = finish("Sand", (0.691, 0.423, 0.194), 0.223, 0.464)
brass = finish("Hour brass", (0.433, 0.226, 0.079), 0.741, 0.41)
bronze = finish("Glazed copper", (0.231, 0.129, 0.063), 0.759, 0.336)
black = finish("Aperture", (0.018, 0.013, 0.011), 0.377, 0.249)
glass = finish("Glass", (0.121, 0.094, 0.071), 0.472, 0.132)
flesh = finish("Mantle", (0.311, 0.131, 0.071), 0.231, 0.463)
skin = finish("Tentacle", (0.243, 0.116, 0.074), 0.171, 0.406)
yellow = finish("Iris", (0.641, 0.286, 0.041), 0.561, 0.213)
R = group("Root")
H = group("Head")
P = group("Pendulum")
G = group("Gear")


def spiral(t):
    a = t * 9.74 - 0.315
    d = Y * cos(a) + Z * sin(a)
    r = 0.042 + 0.391 * t**1.491
    c = root + r * d
    return c, d


def shell(t, v):
    c, d = spiral(t)
    u = d * cos(tau * v) + X * sin(tau * v)
    return c + 0.014 * d + u * (0.047 + 0.201 * t**1.221 + 0.008 * sin(161 * t))


grid(167, 36, lambda t, v: (shell(t, v), R, (v, t)), panel, True)
oval(root, 0.211 * X, 0.451 * Y, 0.498 * Z, panel, R, 39, 19)
for s in sides:
    tube(lambda t: spiral(t)[0] + s * (0.221 + 0.051 * t) * X, 0.037, R, bronze, 131, 9)
    tube(lambda t: spiral(t)[0] + s * (0.257 + 0.051 * t) * X, 0.011, R, brass, 131, 7)
    for j in range(59):
        t = (j + 0.184) / 59
        c, d = spiral(t)
        bead(c + s * (0.256 + 0.051 * t) * X, 0.014, R, brass)
        if j % 2:
            tube(
                lambda v: shell(t + 0.017 * sin(v * pi), s * 0.5 * v),
                0.006,
                R,
                bronze,
                17,
            )
    p = root + s * 0.263 * X
    ring(p, 0.061 * Y, 0.061 * Z, 0.011, R, brass)
    bead(p, 0.056, R, bronze)
for i, (p, d) in chambers.items():
    v = d.cross(X)
    w = group(f"Hour.{i}")
    arc(
        [p - 0.158 * d, p + 0.196 * d],
        lambda t: 0.021 + 0.072 * cos(pi * t) ** 2,
        R,
        glass,
        27,
        16,
    )
    for k in [-0.167, 0.202]:
        h = p + k * d
        ring(h, 0.121 * v, 0.121 * X, 0.024, R, bronze, 28)
        ring(h + 0.017 * d, 0.127 * v, 0.127 * X, 0.009, R, brass, 28)
        arc([h - 0.017 * d, h + 0.017 * d], 0.112, R, bronze, 5, 18)
    for j in range(5):
        a = tau * j / 5
        u = cos(a) * X + sin(a) * v
        arc([p - 0.164 * d + 0.117 * u, p + 0.209 * d + 0.138 * u], 0.009, R, brass)
        bead(p + 0.207 * d + 0.139 * u, 0.021, R, bronze)
    for s in sides:
        center = p + s * 0.107 * X + 0.019 * d
        arc(
            [center - 0.154 * d, center + 0.143 * d],
            lambda t: 0.006 + 0.023 * cos(pi * t) ** 2,
            R,
            glass,
            15,
            7,
        )
        arc(
            [center - 0.131 * d, center + 0.021 * d],
            lambda t: 0.003 + 0.048 * (1 - t) ** 2,
            w,
            sand,
            17,
            8,
        )
        arc(
            [center + 0.131 * d, center + 0.099 * d],
            lambda t: 0.037 * (1 - t * 0.294),
            w,
            sand,
            7,
            9,
        )
        bead(center - 0.054 * d, 0.007, w, sand)
    bead(p + 0.244 * d, 0.028, R, brass)
for s in sides:
    for j in range(13):
        t = 0.329 + j * 0.047
        c, d = spiral(t)
        p = spiral(t + 0.283)[0]
        arc(
            [c + 0.239 * s * X, c.lerp(p, 0.43) + 0.261 * s * X, p + 0.239 * s * X],
            0.004,
            R,
            brass,
            16,
            5,
        )

oval(head, 0.279 * X, 0.363 * Y, 0.217 * Z, flesh, H, 29, 18)
for s in sides:
    p = head + s * 0.351 * X + 0.141 * F - 0.056 * Z
    oval(p, 0.106 * X, 0.121 * Y, 0.103 * Z, bronze, H)
    oval(p + 0.071 * s * X, 0.061 * X, 0.073 * Y, 0.073 * Z, yellow, H)
    oval(p + 0.126 * s * X, 0.013 * X, 0.014 * Y, 0.073 * Z, black, H)
    bead(p + 0.139 * s * X + 0.026 * F + 0.023 * Z, 0.008, H, sand)

    def fin(t, v):
        return (
            head
            + s * X * (0.239 + 0.529 * t)
            + Y * (0.266 * v + 0.067 * t - 0.193)
            - Z * (0.2 + 0.219 * t + 0.096 * sin(t * 9 + v * 3))
        )

    w = group(f"Fin.{s}")
    grid(31, 21, lambda t, v: (fin(t, v), w, (v, t)), flesh)
    for i in range(9):
        tube(lambda t: fin(t, i / 8), 0.003, w, bronze, 19, 5)


def hood(t, v):
    a = (v - 0.5) * 3.257
    return (
        root
        + 0.249 * sin(a) * (1 + 0.514 * t) * X
        + F * (0.196 + 0.826 * t - 0.161 * sin(a) ** 2)
        + (0.214 + 0.04 * cos(t * 5)) * Z * cos(a)
        - 0.276 * t * t * Z
    )


grid(35, 33, lambda t, v: (hood(t, v), H, (v, t)), bronze)
for i in range(13):
    v = (i + 0.5) / 13
    tube(lambda t: hood(t, v), 0.004, H, brass, 26, 5)
    for j in range(7):
        t = 0.261 + 0.097 * j
        u = (hood(t + 0.011, v) - hood(t, v)).normalized()
        d = (hood(t, v + 0.011) - hood(t, v)).normalized()
        p = hood(t, v)
        ring(p, 0.029 * u, 0.019 * d, 0.005, H, brass, 12, 5)
        oval(p, 0.017 * d, 0.027 * u, 0.007 * u.cross(d), black, H, 9, 4)
tube(lambda t: hood(1, t), 0.013, H, brass, 57, 7)

for (s, i), (a, m, p) in arms.items():
    j = f"Arm.{s}.{i}"
    k = f"Curl.{s}.{i}"

    def curve(t):
        q = t * 1.331
        if q <= 1:
            return path(
                [
                    a,
                    (a + m) * 0.5 - 0.053 * s * X + 0.066 * Z,
                    m,
                    (m + p) * 0.5 + 0.088 * s * X - 0.019 * Z,
                    p,
                ],
                q,
            )
        h = q - 1
        ang = (13.9 + 3.61 * i) * h
        d = F * cos(i * 1.15) + s * X * sin(i * 1.15)
        r = 0.116 - 0.007 * i
        return p + r * d * (1 - cos(ang)) - Z * r * sin(ang)

    def w(t):
        return mix(j, k, ease((t - 0.294) / 0.181))

    def radius(t):
        return 0.071 * (1 - t) ** 1.237 + 0.001

    tube(curve, radius, w, skin, 71, 12)
    for jn in range(29):
        t = 0.126 + jn * 0.027
        h = (curve(t + 0.01) - curve(t - 0.01)).normalized()
        u = (X * s - 0.41 * Z).cross(h).normalized()
        d = h.cross(u)
        q = curve(t) + 0.947 * d * radius(t)
        r = radius(t) * 0.411
        ring(q, r * u, r * h, r * 0.256, w(t), flesh, 8, 5)
        oval(q, r * 0.63 * u, r * 0.621 * h, r * 0.118 * d, bronze, w(t), 6, 4)
    for jn in [0, 1]:
        t = 0.127 + 0.024 * i + 0.227 * jn
        h = (curve(t + 0.01) - curve(t - 0.01)).normalized()
        u = h.orthogonal().normalized()
        v = h.cross(u)
        r = radius(t)
        if jn and i % 2:
            continue
        for x in [-1, 0, 1]:
            ring(
                curve(t) + 0.013 * x * h,
                r * u,
                r * v,
                0.008,
                w(t),
                bronze if x == 0 else brass,
                17,
                6,
            )
        for x in range(9):
            bead(
                curve(t) + r * (cos(tau * x / 9) * u + sin(tau * x / 9) * v),
                0.009,
                w(t),
                brass,
            )

# The escapement is anchored between two hoops with a separate swinging bob.
for s in sides:
    p = pivot + s * 0.116 * X
    ring(p, 0.271 * Y, 0.271 * Z, 0.016, R, brass, 51)
    ring(p, 0.163 * Y, 0.163 * Z, 0.023, G, bronze, 43)
    for j in range(23):
        a = tau * j / 23
        d = cos(a) * Y + sin(a) * Z
        arc([p + d * 0.141, p + d * 0.198], 0.014, G, brass, 4)
        if j % 4 == 0:
            arc([p, p + d * 0.167], 0.009, G, bronze)
arc([pivot - 0.155 * X, pivot + 0.155 * X], 0.052, G, bronze)
p = pivot - 0.637 * Z
arc([pivot, p], 0.019, P, brass)
for j in range(3):
    q = pivot - (0.271 + 0.074 * j) * Z
    ring(q, 0.039 * X, 0.039 * Y, 0.011, P, bronze)
oval(p, 0.141 * X, 0.141 * Y, 0.151 * Z, bronze, P, 31, 18)
for j in range(11):
    a = j * tau / 11
    d = 0.141 * (X * cos(a) + Y * sin(a))
    tube(
        lambda t: p + 0.153 * Z * cos(t * pi) + d * sin(t * pi), 0.004, P, brass, 21, 6
    )
bead(p - 0.153 * Z, 0.017, P, brass)

mesh.finish("The widowed minute")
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
            0.043 * breath + 0.141 * step * cos(p) + 0.17 * hit - 0.119 * inhale,
            -0.061 * breath + 0.213 * inhale - 0.719 * vent + 0.076 * hit,
            0.033 * cos(p)
            + 0.114 * step
            + 0.091 * step * sin(2 * p)
            + 0.217 * inhale
            + 0.132 * vent
            + 0.099 * hit
            + 0.263 * trace
            - 0.067 * kneel,
        )
    )
    key(
        "Root",
        Q(
            Z,
            0.053 * breath
            + 0.086 * step
            - 0.214 * inhale
            + 0.037 * vent
            + 0.231 * hit
            + 0.427 * trace,
        )
        @ Q(
            X,
            0.027 * cos(p)
            + 0.073 * step
            - 0.088 * inhale
            + 0.106 * vent
            - 0.219 * hit
            + 0.181 * bow,
        ),
        offset,
    )
    key(
        "Head",
        Q(
            Y,
            0.071 * breath
            + 0.094 * step
            - 0.143 * inhale
            + 0.171 * vent
            + 0.214 * hit
            - 0.126 * trace,
        )
        @ Q(
            X,
            0.033 * breath - 0.134 * inhale - 0.194 * vent + 0.143 * hit + 0.137 * bow,
        ),
    )
    key("Gear", Q(X, p + 0.487 * inhale - 0.471 * vent + 0.36 * hit + 0.91 * trace))
    key(
        "Pendulum",
        Q(
            X,
            0.417 * sin(p * 2)
            + 0.238 * step
            - 0.633 * inhale
            + 0.778 * vent
            - 0.441 * hit
            + 0.213 * trace
            + 0.129 * bow,
        ),
    )
    for i in range(7):
        n = f"Hour.{i}"
        tick = cue(1 + i * 5, 16 + i * 5, 23 + i * 5, 41 + i * 5)
        key(n, Q(X, 0.026 * sin(p - i) + 0.037 * step + 0.049 * hit + 0.097 * trace))
        b = rig.pose.bones[n]
        b.scale = V((1, 0.571 + 0.417 * tick, 1))
        b.keyframe_insert("scale", frame=round(t * counts[name]))
    for s in sides:
        key(
            f"Fin.{s}",
            Q(
                Y,
                s
                * (
                    0.143 * sin(2 * p)
                    + 0.187 * step
                    + 0.328 * inhale
                    - 0.317 * vent
                    + 0.321 * hit
                    - 0.561 * trace
                    + 0.154 * bow
                ),
            ),
        )
        for i in range(5):
            flare = cue(7 + i * 3, 27 + i * 3, 31 + i * 3, 53 + i * 3)
            key(
                f"Arm.{s}.{i}",
                Q(
                    X,
                    0.083 * cos(p * 2 + i)
                    + 0.117 * step
                    + 0.153 * flare
                    - 0.471 * vent
                    - 0.157 * hit
                    + 0.171 * trace
                    + 0.102 * bow,
                )
                @ Q(
                    Z,
                    s
                    * (
                        0.084 * sin(p + i)
                        + 0.107 * step
                        + 0.216 * flare
                        - 0.267 * vent
                        + 0.247 * hit
                        - 0.221 * trace
                    ),
                ),
            )
            key(
                f"Curl.{s}.{i}",
                Q(
                    Y,
                    s
                    * (
                        0.114 * sin(2 * p + i)
                        + 0.14 * step
                        + 0.207 * flare
                        + 0.131 * vent
                        - 0.176 * hit
                        + 0.246 * trace
                    ),
                )
                @ Q(
                    X,
                    0.097 * cos(p - i)
                    + 0.166 * step
                    - 0.266 * flare
                    - 0.291 * vent
                    + 0.142 * hit
                    - 0.197 * trace,
                ),
            )


bake(rig, tuple(counts.values()), pose)
