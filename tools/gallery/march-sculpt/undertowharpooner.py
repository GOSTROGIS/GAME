"""Undertow Harpooner • Veil Coast Frontier. Blender 4.3 -- model.glb."""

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
    "Undertow Harpooner", bpy.data.armatures.new("Current Harpoon")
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
rng = random.Random(23811)
rand = rng.uniform
root = V((0, 0.039, 1.244))
chest = V((0, 0, 1.409))
head = V((0, -0.087, 1.971))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + Z * 0.229, "Chest")
legs = {}
arms = {}
bar = V((0, -0.427, 1.363))
axis = V((1, 0, -0.159)).normalized()
U = axis.cross(Y)
joint("Bar", bar, bar + axis, "Root")
for s in sides:
    a = V((s * 0.137, 0.026, 1.257))
    k = V((-0.361, -0.292, 1.014)) if s < 0 else V((0.298, -0.094, 0.733))
    h = V((-0.163, 0.112, 0.778)) if s < 0 else V((0.418, 0.141, 0.287))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + F * 0.197 - Z * 0.221, f"Shin.{s}")
    a = V((s * 0.271, 0.017, 1.824))
    k = V((s * 0.462, 0.017, 1.547))
    h = bar + axis * s * 0.324 + Y * 0.069 + Z * 0.059
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + F * 0.11 - Z * 0.041, "Bar")
    joint(f"Reef.{s}", head + s * 0.101 * X, head + X * s * 0.198 + 0.228 * Z, "Head")
    joint(f"Fin.{s}", a + Y * 0.116, a + 0.284 * Y - 0.143 * Z, "Chest")
    joint(
        f"Kilt.{s}", V((s * 0.177, 0.104, 1.312)), V((s * 0.341, 0.209, 0.827)), "Root"
    )
    q = bar + axis * s * 0.683
    joint(f"Knot.{s}", q, q - 0.163 * Z, "Bar")
joint("Shell", chest + F * 0.183, chest + F * 0.179 + 0.261 * Z, "Chest")
joint("Keel", root + 0.114 * Y, root + 0.368 * Y - 0.604 * Z, "Root")
# The loop runs back over the shoulder and becomes a streak of current.
anchor = bar + axis * 0.449
foam = [
    anchor,
    V((0.794, -0.153, 1.356)),
    V((0.856, 0.268, 1.833)),
    V((0.56, 0.263, 2.417)),
    V((0.773, 0.343, 2.448)),
    V((1.092, 0.517, 2.52)),
]
for i in range(5):
    joint(f"Current.{i}", foam[i], foam[i + 1], "Bar" if i == 0 else f"Current.{i-1}")
joint("Lure", foam[3], foam[3] - X * 0.433, "Current.3")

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
hide = mesh.front = finish("Squall blue", (0.028, 0.076, 0.104), 0.286, 0.541)
black = finish("Abyss", (0.004, 0.008, 0.011), 0.157, 0.716)
sea = finish("Seaweed", (0.021, 0.058, 0.058), 0.229, 0.713)
iron = finish("Scoured iron", (0.062, 0.104, 0.129), 0.668, 0.421)
plate = finish("Enamel", (0.103, 0.166, 0.211), 0.643, 0.349)
brass = finish("Silt gilt", (0.184, 0.119, 0.061), 0.647, 0.401)
brine = finish("Salted metal", (0.262, 0.231, 0.167), 0.637, 0.371)
coral = finish("Fire coral", (0.323, 0.047, 0.026), 0.133, 0.644)
rust = finish("Bracken", (0.171, 0.063, 0.039), 0.146, 0.729)
bone = finish("Barnacles", (0.336, 0.297, 0.237), 0.29, 0.517)
thread = finish("Hemp", (0.163, 0.124, 0.071), 0.147, 0.67)
cyan = finish("Siren light", (0.025, 0.254, 0.341), 0.204, 0.221, 0.686)
bright = finish("Blue pearl", (0.476, 0.821, 0.864), 0.147, 0.237, 1.262)
azure = finish("Current vein", (0.061, 0.181, 0.282), 0.141, 0.306, 0.273)


def transparent(name, c, opacity):
    m = finish(name, c, 0.154, 0.428)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*c, 1)
    p.inputs["Alpha"].default_value = opacity
    m.surface_render_method = "BLENDED"
    return m


wave = transparent("Rip water", (0.029, 0.141, 0.277), 0.411)
spray = transparent("Foam", (0.128, 0.337, 0.527), 0.226)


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


def chip(q, r, w, m):
    start = len(mesh.faces)
    oval(q, X * r, Y * r * 0.817, Z * r * rand(0.93, 1.37), m, w, 4, 2)
    mesh.flat.update(range(start, len(mesh.faces)))


def reef(q, d, w, layers=2):
    v = d.normalized()
    h = q + d * 0.49 + V((0.009, 0.008, -0.011))
    arc(
        [q, h, q + d],
        lambda t: (0.003 + 0.002 * layers) * (1 - 0.732 * t),
        w,
        coral if layers == 0 else rust,
        6,
        5,
    )
    if layers:
        for i in [-1, 1]:
            a = rand(0.45, 0.98)
            p = h.lerp(q + d, a)
            e = Q(Y, rand(0.319, 1.089) * i) @ d
            reef(p, e * rand(0.45, 0.743), w, layers - 1)


def pearl(p, r, w):
    for j, m in enumerate([brass, brine, black]):
        ring(
            p + F * j * 0.003,
            X * r * (1.229 - j * 0.084),
            Z * r * (1.229 - j * 0.084),
            r * 0.139,
            w,
            m,
            23,
        )
    oval(p + F * 0.007, X * r, Y * r * 0.622, Z * r, cyan, w, 17, 12)
    bead(p + F * r * 0.774 + Z * 0.113 * r, r * 0.381, w, bright)
    for i in range(8):
        a = tau * i / 8
        chip(p + X * r * 1.36 * sin(a) + Z * r * 1.36 * cos(a), r * 0.143, w, brine)


def encrust(fn, w, count, size=0.014):
    for j in range(count):
        t, v = rand(0.011, 0.982), rand(0.013, 0.984)
        q = fn(t, v)
        r = rand(0.003, size)
        chip(
            q,
            r,
            w(t) if callable(w) else w,
            rng.choice([rust, brass, sea, iron, brine]),
        )


# The visor follows the bowed keel of an overturned skiff, with a central thorn
# and two reef gardens growing from its flanges.
w = group("Head")
oval(head + Z * 0.077, 0.136 * X, 0.157 * Y, 0.181 * Z, iron, w, 31, 24)
for s in sides:

    def face(t, v):
        d = 0.016 + 0.119 * sin(t * 2.91) ** 0.76
        return head + V(
            (
                s * d * v,
                -0.183
                + 0.12 * v**2
                + 0.034 * t
                - 0.037 * (1 - v) ** 5
                + 0.009 * sin(7 * t + 12 * v),
                -0.117 + t * 0.372 + 0.137 * v * (1 - t) - 0.031 * sin(t * pi) * v,
            )
        )

    grid(27, 23, lambda t, v: (face(t, v), w, (t, v)), plate, s < 0)
    for v in [0.049, 0.616, 0.94]:
        tube(lambda t: face(t, v), 0.004, w, brass if v > 0.5 else brine, 28)
    for j in range(4):
        t = 0.127 + j * 0.137
        arc(
            [face(t, 0.033), face(t + 0.063, 0.542) + F * 0.008, face(t + 0.099, 0.94)],
            0.012,
            w,
            iron,
            18,
        )
        tube(lambda v: face(t + 0.127 * v, v) - Y * 0.019, 0.0034, w, brass, 19)
    encrust(face, w, 61, 0.009)
    p = face(0.284, 0.57) - Y * 0.018
    oval(p, 0.036 * X, 0.011 * Y, 0.017 * Z, black, w, 17, 8)
    arc(
        [
            p - s * 0.021 * X + F * 0.014,
            p + F * 0.015 + 0.006 * Z,
            p + 0.032 * s * X + F * 0.013 + 0.022 * Z,
        ],
        0.004,
        w,
        cyan,
    )
    for j in range(3):
        q = head + V((s * 0.096, -0.091 + 0.03 * j, 0.021 + 0.057 * j))
        d = V((s * 0.114, 0.094, 0.158 - 0.029 * j))

        def fin(t, v):
            return (
                q
                + t * d
                + v * (1 - t) * V((s * 0.042, 0.117, 0.019))
                + 0.013 * sin(t * pi) * Z
            )

        grid(11, 9, lambda t, v: (fin(t, v), w, (t, v)), iron, s < 0)
        tube(lambda t: fin(t, 0.026), lambda t: 0.009 * (1 - 0.874 * t), w, brine, 13)
    w1 = group(f"Reef.{s}")
    for j in range(3):
        q = head + X * 0.122 * s + Z * (0.013 + j * 0.047) + Y * 0.019 * j
        reef(
            q, V((s * (0.087 - j * 0.024), 0.023 + 0.007 * j, 0.091 + 0.027 * j)), w1, 2
        )
tube(lambda t: face(t, 0.005), lambda t: 0.008 + 0.009 * t, w, brine, 27)
arc(
    [
        head - 0.157 * Y + 0.188 * Z,
        head - 0.108 * Y + 0.27 * Z,
        head - 0.062 * Y + 0.369 * Z,
    ],
    lambda t: 0.031 * (1 - 0.961 * t),
    w,
    plate,
    19,
    8,
)
for j in range(7):
    p = head + V((0, 0.14, 0.006 + j * 0.033))
    arc(
        [p, p + Y * 0.073 + 0.016 * Z, p + Y * 0.113 + 0.068 * Z],
        lambda t: 0.016 * (1 - 0.891 * t),
        w,
        brass if j % 3 else iron,
        9,
    )

torso = group("Chest")


def mail(t, v):
    a = tau * v
    r = 0.203 + 0.084 * sin(t * 2.56) ** 2 - 0.112 * t**8 + 0.011 * cos(12 * a + t * 8)
    return V((r * sin(a), -0.012 - 0.786 * r * cos(a), 1.216 + 0.734 * t))


def coat(t):
    return mix("Root", "Chest", ease((t - 0.041) * 2.77))


grid(32, 53, lambda t, v: (mail(t, v), coat(t), (v, t)), hide)
for j in range(7):

    def scales(t, v):
        a = tau * v
        h = 0.067 + j * 0.099 + 0.141 * t - 0.089 * abs(cos(a)) * (1 - t)
        return mail(h, v) + (0.026 - 0.018 * t) * (X * sin(a) - Y * cos(a))

    grid(
        9,
        48,
        lambda t, v: (scales(t, v), coat(j * 0.099 + 0.121 * t), (t, v)),
        iron if j % 2 else plate,
    )
    tube(lambda v: scales(0.016, v), 0.006, coat(j * 0.099), brass, 48)
    encrust(scales, coat(j * 0.099), 18)
w = group("Shell")
p = V((0, -0.24, 1.578))
for s in sides:
    for j in range(3):
        q = p + V((s * (0.089 + 0.036 * j), 0.028 - 0.009 * j, -0.114 + 0.123 * j))
        pearl(q, 0.024 + j * 0.003, w)
    for j in range(5):
        z = 1.475 + 0.079 * j
        arc(
            [
                V((0.011 * s, -0.26, z)),
                V((0.16 * s, -0.197, z + 0.069)),
                V((0.254 * s, -0.112, z + 0.133)),
            ],
            0.013,
            w,
            sea,
            15,
        )
pearl(p - 0.021 * Y, 0.053, w)
pearl(p - 0.011 * Y + 0.142 * Z, 0.032, w)
for j in range(7):
    q = V((0, 0.16, 1.399 + 0.071 * j))
    chip(q, 0.051, torso, brass)
    arc(
        [q, q + Y * 0.114 + Z * 0.034, q + Y * 0.174 + Z * 0.087],
        lambda t: 0.027 * (1 - 0.946 * t),
        torso,
        iron,
        14,
    )
for s in sides:
    w = group(f"Fin.{s}")
    for j in range(4):
        p = arms[s][0] + V((s * 0.019 * j, 0.048 * j, -0.02 * j))
        d = V((s * (0.061 + 0.037 * j), 0.243, 0.139 - 0.131 * j))

        def ray(t, v):
            return (
                p
                + t * d
                + V((0.077 * s * v, -0.024 * v, -0.218 * v)) * (1 - t)
                + V((s * 0.026 * sin(pi * t), 0.016 * cos(v * 8), 0.009 * sin(v * 19)))
            )

        grid(17, 13, lambda t, v: (ray(t, v), w, (v, t)), sea, s < 0)
        for v in [0, 0.282, 0.6, 1]:
            tube(lambda t: ray(t, v), lambda t: 0.008 * (1 - 0.751 * t), w, brass, 19)
for j in range(16):
    a = j * tau / 16
    w = group("Keel" if abs(cos(a)) > 0.877 else f"Kilt.{1 if sin(a)>0 else -1}")

    def kilt(t, v):
        b = a + 0.521 * v * (1 - 0.82 * t) + 0.167 * sin(t * 3.1)
        r = 0.222 + 0.22 * t + 0.059 * sin(t * pi) + 0.031 * cos(14 * v + 8 * t)
        return V(
            (
                r * sin(b),
                -0.807 * r * cos(b) + 0.411 * t**2,
                1.331
                - t * (0.423 + 0.104 * cos(a * 7) - 0.214 * cos(a))
                + 0.027 * sin(v * 13),
            )
        )

    grid(14, 13, lambda t, v: (kilt(t, v), w, (v, t)), [sea, hide, iron, black][j % 4])
    for v in [0.024, 0.467, 0.96]:
        tube(
            lambda t: kilt(t, v),
            lambda t: 0.006 * (1 - 0.774 * t),
            w,
            brass if v < 0.1 else sea,
            15,
        )
    encrust(kilt, w, 8)


def limb(fn, w, n):
    def point(t, v):
        q = fn(t)
        d = (fn(min(1, t + 0.001)) - fn(max(0, t - 0.001))).normalized()
        x = d.cross(X).normalized()
        u = x * sin(v * tau) + d.cross(x) * cos(v * tau)
        r = mesh.smooth(n, (len(n) - 1) * t)
        return q + u * (r + 0.003 * sin(23 * t + 31 * v))

    grid(38, 27, lambda t, v: (point(t, v), w(t), (v, t)), hide)
    for v in [0.041, 0.257, 0.46, 0.684, 0.91]:
        tube(lambda t: point(t, v + 0.034 * sin(9 * t)), 0.005, w, sea, 29)
    for t in [0.219, 0.386, 0.543, 0.623, 0.856, 0.938]:
        tube(
            lambda v: point(t + 0.014 * cos(tau * v), v),
            0.008,
            w(t),
            brass if t < 0.75 else iron,
            24,
        )
    for j in range(3):

        def shield(t, v):
            a = 0.591 + j * 0.098 + t * 0.123 + 0.034 * sin(tau * v)
            return point(a, v) + (point(a, v) - fn(a)).normalized() * (
                0.014 + 0.008 * (1 - t)
            )

        grid(
            9,
            25,
            lambda t, v: (shield(t, v), w(0.784), (v, t)),
            [plate, iron, plate][j],
        )
        tube(lambda v: shield(0.014, v), 0.006, w(0.784), brine, 28)
        encrust(shield, w(0.784), 13)
    encrust(point, w, 54)


for s in sides:
    a, k, h = legs[s]
    limb(
        lambda t: path([a, k, h], t),
        lambda t: mix(f"Thigh.{s}", f"Shin.{s}", ease((t - 0.347) * 3.517)),
        [0.113, 0.131, 0.128, 0.11, 0.091, 0.099, 0.081, 0.058, 0.051],
    )
    w = group(f"Foot.{s}")
    oval(h + 0.021 * F, 0.059 * X, 0.088 * Y, 0.069 * Z, hide, w)

    def web(t, v):
        d = 2 * v - 1
        return h + V(
            (
                s * 0.036 * t + 0.051 * d * (1 + 1.746 * t),
                -0.021 - t * (0.216 - 0.026 * d * d + 0.012 * cos(v * tau * 4)),
                -0.016
                - 0.17 * t
                - 0.033 * t * cos(v * tau * 4)
                - 0.009 * t * sin(31 * v),
            )
        )

    grid(23, 41, lambda t, v: (web(t, v), w, (v, t)), hide, s > 0)
    for i in range(5):
        v = i / 4
        tube(lambda t: web(t, v), lambda t: 0.017 - 0.011 * t, w, iron, 17, 7)
        q = web(1, v)
        arc([q, q + F * 0.019 - 0.019 * Z], lambda t: 0.011 - 0.009 * t, w, brine, 6)
    for j in range(3):
        tube(lambda v: web(0.17 + 0.079 * j, v), 0.005, w, brass, 27)
    w = group(f"Thigh.{s}")
    for i in range(3):
        q = k + V((s * 0.068, -0.039 + i * 0.034, 0.041))
        arc(
            [q, q + X * s * 0.076 + 0.021 * Z, q + 0.113 * X * s + 0.151 * Z],
            lambda t: 0.018 * (1 - 0.93 * t),
            w,
            iron,
            10,
        )
    reef(k + X * s * 0.081, V((s * 0.062, -0.044, 0.084)), w)
    a, k, h = arms[s]
    limb(
        lambda t: path([a, k, h], t),
        lambda t: mix(f"Arm.{s}", f"Forearm.{s}", ease((t - 0.38) * 4.2)),
        [0.134, 0.129, 0.11, 0.096, 0.083, 0.081, 0.089, 0.066, 0.047],
    )
    w = group(f"Arm.{s}")
    for j in range(3):

        def pauldron(t, v):
            b = tau * v
            r = 0.019 + (0.149 - 0.016 * j) * sin(1.694 * t)
            return a + V(
                (
                    s * (r * sin(b) + 0.047 * t + 0.034 * j),
                    -1.147 * r * cos(b),
                    0.111
                    - 0.136 * t
                    - 0.047 * j
                    - 0.066 * t * sin(b)
                    + 0.016 * sin(9 * b) * t,
                )
            )

        grid(
            15,
            39,
            lambda t, v: (pauldron(t, v), w, (v, t)),
            plate if j % 2 == 0 else iron,
            s > 0,
        )
        for t in [0.149, 0.822, 0.963]:
            tube(lambda v: pauldron(t, v), 0.005, w, brass if t < 0.9 else brine, 36)
        encrust(pauldron, w, 56)
    for j in range(3):
        reef(
            a + X * 0.044 * j * s + Y * 0.037 * j + 0.071 * Z,
            V((s * 0.067, 0.044, 0.123 - 0.019 * j)),
            w,
        )
    # Webs meet each finger at its first joint.
    w = group(f"Hand.{s}")
    g = bar + axis * 0.324 * s
    oval(h - 0.038 * Y, 0.086 * axis, 0.071 * Y, 0.058 * U, hide, w, 20, 11)

    def finger(t, v):
        q = g + axis * (v - 0.5) * 0.124
        return path(
            [
                q + 0.051 * Y + 0.051 * U,
                q + 0.069 * U,
                q - 0.051 * Y + 0.049 * U,
                q - 0.058 * Y + 0.007 * U,
                q - 0.039 * Y - 0.031 * U,
            ],
            t,
        )

    grid(14, 21, lambda t, v: (finger(t * 0.712, v), w, (v, t)), hide)
    for i in range(4):
        v = i / 3
        tube(lambda t: finger(t, v), lambda t: 0.023 - 0.008 * t, w, hide, 19, 8)
        arc(
            [finger(t, v) - Y * 0.016 for t in [0.143, 0.409, 0.679, 0.864]],
            0.003,
            w,
            iron,
            8,
        )
        bead(finger(0.46, v), 0.022, w, plate)
        chip(finger(0.996, v), 0.016, w, brine)
    arc(
        [
            h,
            h - X * s * 0.069,
            g - X * 0.073 * s - 0.029 * U,
            g - X * s * 0.043 - 0.039 * U - 0.024 * Y,
        ],
        0.024,
        w,
        hide,
        13,
        9,
    )

# The drowned pilgrim carries a coral relic. A translucent shoal runs out of its knot.
w = group("Bar")
a = bar - 0.752 * axis
b = bar + 0.799 * axis
arc([a, b], 0.036, w, thread, 12, 13)
for j in range(4):
    tube(
        lambda t: a.lerp(b, t)
        + 0.034
        * (U * sin(t * tau * 18 + j * pi * 0.5) + Y * cos(t * tau * 18 + j * pi * 0.5)),
        0.004,
        w,
        brass if j % 2 else sea,
        131,
        4,
    )
for j in range(12):
    q = a.lerp(b, 0.011 + 0.089 * j)
    ring(q, Y * 0.041, U * 0.041, 0.006, w, brass, 17)
for s in sides:
    q = bar + 0.697 * axis * s
    for j in range(2):
        reef(q + X * s * 0.074 * j, V((s * 0.123, 0.016, 0.078 - 0.12 * j)), w)
    w1 = group(f"Knot.{s}")
    arc([q, q - Z * 0.114 + F * 0.017, q - Z * 0.173], 0.007, w1, thread, 11)
    for i in range(7):
        ring(q - Z * 0.017 * i, X * 0.011, Y * 0.011, 0.005, w1, brass, 12)
    for i in range(5):
        r = (
            q
            - Z * 0.19
            + V((rand(-0.019, 0.02), rand(-0.019, 0.019), rand(-0.031, 0.025)))
        )
        arc([q - 0.133 * Z, r], 0.003, w1, sea, 7)
chip(a, 0.064, w, plate)
pearl(a - 0.044 * Y, 0.023, w)
for s in sides:

    def fin(t, v):
        q = b + axis * (0.289 * t - 0.064)
        return (
            q
            + U * s * (1 - t) * (0.041 + 0.061 * (1 - v)) * sin(pi * t + 0.466)
            + Y * (v - 0.5) * 0.051 * (1 - t)
        )

    grid(26, 13, lambda t, v: (fin(t, v), w, (v, t)), plate, s < 0)
    tube(lambda t: fin(t, 0.024), lambda t: 0.009 - 0.007 * t, w, brine, 31)
arc(
    [b - 0.084 * axis, b, b + 0.227 * axis], lambda t: 0.033 - 0.031 * t, w, iron, 17, 8
)


def fw(t):
    d = 3 * t
    i = min(2, int(d))
    return mix(f"Current.{i}", f"Current.{i+1}", ease(d - i))


def leash(t):
    return path(foam[:4], t)


tube(leash, 0.009, fw, thread, 61)
for j in range(3):
    tube(
        lambda t: leash(t)
        + 0.009
        * (X * sin(t * tau * 27 + j * 2.094) + Y * cos(t * tau * 27 + j * 2.094)),
        0.003,
        fw,
        brass if j == 1 else brine,
        124,
        4,
    )
w = group("Current.3")
for i in range(5):
    ring(
        foam[3] + Z * 0.012 * i,
        0.041 * X,
        0.044 * Y,
        0.009,
        w,
        thread if i % 2 else brass,
    )
pearl(foam[3] - 0.036 * Y, 0.027, w)


# The living current splits into ribbons behind the glass float.
def stream(t, v):
    d = v * 2 - 1
    w = (0.037 + 0.142 * t * t + 0.033 * cos(t * 7)) * sin(pi * t) ** 0.241
    return foam[3] + V(
        (
            (t - 0.5) * 1.192,
            0.215 * sin(t * 6.91) + 0.048 * sin(11 * t + v * 7) + w * d * 0.311,
            0.119 * sin(t * 8.35 + 0.39)
            - 0.083 * t
            + 0.102
            + w * d
            + 0.024 * sin(19 * v + 13 * t),
        )
    )


def wake(t):
    if t < 0.5:
        return mix("Lure", "Current.3", ease((t - 0.227) * 4.16))
    return mix("Current.3", "Current.4", ease((t - 0.591) * 3.73))


for j in range(15):

    def strip(t, v):
        q = stream(t, (j + v * 1.813) / 16)
        return (
            q
            + X * (0.139 * sin(j * 1.61) * t**4 + 0.089 * sin(j * 0.691) * (1 - t) ** 4)
            + Y * 0.044 * sin(j * 5.73 + t * 13)
            + Z * 0.024 * cos(t * 14 + j)
        )

    grid(37, 5, lambda t, v: (strip(t, v), wake(t), (v, t)), wave if j % 3 else spray)
    tube(
        lambda t: strip(t, 0.467),
        lambda t: 0.0006 + 0.0034 * sin(t * pi),
        wake,
        azure if j % 3 == 0 else wave,
        42,
        4,
    )
for j in range(54):
    t = rand(0.036, 0.97)
    q = stream(t, rand(-0.21, 1.21))
    bead(q, rand(0.001, 0.006), wake(t), azure if j % 6 else cyan)

mesh.finish("The returning current")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    draw = cue(3, 23, 31, 47)
    point = cue(16, 32, 37, 48)
    pull = cue(36, 50, 50, 69)
    trail = cue(41, 54, 57, 73)
    settle = cue(52, 69, 75, 93)
    step = float(name == "Move")
    hit = beat("Hit", 0.013, 0.197, 0.286, 0.851)
    reel = beat("Hit", 0.173, 0.443, 0.537, 0.989)
    call = beat("Victory", 0.037, 0.355, 0.718, 0.977)
    bloom = beat("Victory", 0.243, 0.473, 0.572, 0.866)
    ebb = beat("Yield", 0.037, 0.896)
    hush = beat("Yield", 0.319, 0.954)
    breath = sin(p)
    shift = V(
        (
            0.031 * breath
            + 0.101 * step * cos(p)
            - 0.114 * draw
            + 0.072 * pull
            + 0.087 * hit,
            -0.023 * breath - 0.116 * step + 0.046 * draw - 0.214 * pull + 0.107 * hit,
            0.096
            + 0.052 * breath
            + 0.114 * step
            + 0.066 * step * cos(2 * p)
            + 0.096 * draw
            + 0.054 * pull
            + 0.039 * hit
            + 0.131 * call
            + 0.049 * ebb,
        )
    )
    key("Root", Q(), shift)
    turn = Q(
        Z,
        0.061 * breath
        + 0.109 * step * sin(p)
        - 0.239 * draw
        + 0.137 * pull
        - 0.227 * hit
        + 0.241 * bloom,
    ) @ Q(
        X,
        0.019 * cos(p)
        + 0.187 * step
        - 0.144 * point
        + 0.329 * pull
        - 0.266 * hit
        + 0.079 * reel
        - 0.129 * call
        + 0.417 * hush,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.036
            - 0.091 * breath
            + 0.113 * draw
            - 0.314 * point
            - 0.096 * pull
            + 0.197 * hit
            - 0.274 * bloom,
        )
        @ Q(
            X,
            0.013
            + 0.036 * sin(p * 2)
            - 0.137 * draw
            + 0.093 * point
            - 0.231 * pull
            + 0.129 * settle
            - 0.131 * hit
            + 0.318 * reel
            - 0.295 * call
            + 0.357 * hush,
        ),
    )
    key(
        "Shell",
        Q(Z, 0.026 * breath - 0.121 * pull + 0.118 * settle + 0.073 * hit)
        @ Q(X, 0.012 * cos(p) - 0.067 * step + 0.123 * hit + 0.053 * pull),
    )
    key(
        "Keel",
        Q(
            X,
            0.068
            + 0.123 * sin(p)
            + 0.496 * step
            + 0.143 * draw
            + 0.231 * pull
            + 0.168 * hit
            - 0.106 * ebb,
        )
        @ Q(Y, 0.136 * breath - 0.213 * draw + 0.207 * pull + 0.299 * call),
    )
    # Both hands move with the bar. The elbows follow the two grips.
    swing = (
        Q(
            Z,
            0.039 * cos(p)
            + 0.193 * step
            - 0.227 * draw
            + 0.471 * point
            - 0.147 * pull
            + 0.272 * hit
            - 0.39 * call,
        )
        @ Q(
            Y,
            0.042 * breath
            - 0.131 * step
            - 0.364 * draw
            + 0.433 * point
            - 0.151 * pull
            + 0.197 * settle
            + 0.331 * hit
            - 0.871 * bloom
            + 0.281 * ebb,
        )
        @ Q(
            X,
            0.073 * breath + 0.177 * draw - 0.118 * pull - 0.218 * hit + 0.244 * bloom,
        )
    )
    offset = V(
        (
            0.026 * breath
            + 0.067 * step
            + 0.147 * draw
            - 0.15 * point
            + 0.061 * pull
            - 0.09 * hit
            + 0.071 * bloom,
            0.028 * breath
            - 0.056 * step
            + 0.076 * draw
            - 0.243 * pull
            - 0.104 * hit
            - 0.073 * call
            - 0.082 * ebb,
            0.026 * cos(p)
            + 0.127 * step
            + 0.031 * draw
            + 0.127 * point
            + 0.094 * pull
            - 0.071 * settle
            + 0.201 * hit
            + 0.137 * call
            + 0.29 * bloom
            - 0.084 * hush,
        )
    )
    key("Bar", swing, offset)
    for s, (a, k, h) in arms.items():
        phase = p + s * 0.674
        start = chest + turn @ (a - chest)
        target = bar + offset + swing @ (h - bar)
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.963 + Y * 0.377 - Z * 0.563
        )
        key(f"Arm.{s}", turn.inverted() @ top, turn.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(
            f"Hand.{s}",
            Q(
                axis,
                0.044 * sin(phase)
                + 0.117 * point
                - 0.149 * pull
                + 0.218 * hit
                - 0.16 * bloom,
            ),
        )
        key(
            f"Reef.{s}",
            Q(
                Y,
                s
                * (
                    0.026 * sin(phase)
                    + 0.036 * step
                    + 0.073 * pull
                    - 0.116 * hit
                    + 0.073 * call
                ),
            ),
        )
        key(
            f"Knot.{s}",
            Q(
                X,
                0.093 * sin(phase)
                + 0.241 * step
                + 0.15 * draw
                - 0.412 * pull
                + 0.206 * settle
                + 0.291 * hit
                + 0.244 * hush,
            )
            @ Q(
                Y,
                0.127 * cos(phase)
                + 0.189 * draw
                + 0.122 * pull
                - 0.195 * hit
                + 0.531 * bloom,
            ),
        )
        key(
            f"Fin.{s}",
            Q(
                Y,
                -s
                * (
                    0.053 * cos(phase)
                    + 0.168 * step
                    + 0.228 * point
                    + 0.157 * pull
                    + 0.211 * hit
                    + 0.241 * call
                ),
            )
            @ Q(X, 0.082 * sin(phase) - 0.227 * pull - 0.187 * hit),
        )
        key(
            f"Kilt.{s}",
            Q(
                Y,
                -s
                * (
                    0.041 * breath
                    + 0.219 * step
                    + 0.183 * pull
                    + 0.177 * hit
                    + 0.227 * call
                ),
            )
            @ Q(X, 0.081 * cos(phase) + 0.266 * step + 0.245 * pull - 0.243 * ebb),
        )
        kick = s * sin(p) * step
        key(
            f"Thigh.{s}",
            Q(
                X,
                0.09 * sin(phase)
                + 0.374 * kick
                + 0.171 * step
                + 0.176 * draw
                + 0.292 * pull
                - 0.237 * hit
                + 0.288 * call
                - 0.171 * ebb,
            )
            @ Q(
                Y,
                s
                * (
                    0.064 * cos(phase)
                    + 0.184 * step
                    - 0.168 * draw
                    + 0.201 * pull
                    + 0.193 * hit
                    + 0.163 * ebb
                ),
            ),
        )
        key(
            f"Shin.{s}",
            Q(
                X,
                0.093 * sin(phase - 0.614)
                + 0.346 * step
                - 0.183 * kick
                + 0.271 * pull
                + 0.133 * hit
                + 0.273 * ebb,
            ),
        )
        key(
            f"Foot.{s}",
            Q(
                X,
                0.107 * cos(phase)
                + 0.213 * kick
                - 0.179 * step
                + 0.192 * pull
                - 0.166 * hit
                + 0.281 * ebb,
            )
            @ Q(Z, s * (0.137 * breath + 0.237 * step + 0.155 * pull + 0.231 * bloom)),
        )
    # The coral points off-axis. Its reflection crosses the centre line first.
    aim = (foam[3] - anchor).rotation_difference(V((-0.517, -1.113, 0.093)))
    gather = Q(Z, 0.147 * breath - 0.166 * draw + 0.211 * hit - 0.334 * call) @ Q(
        X,
        0.126 * cos(p)
        - 0.143 * step
        - 0.332 * draw
        + 0.31 * hit
        + 0.114 * settle
        - 0.33 * ebb,
    )
    orient = gather.slerp(aim, pull)
    key("Current.0", swing.inverted() @ orient)
    for i in [1, 2]:
        key(
            f"Current.{i}",
            Q(
                Y,
                (1 - pull)
                * (
                    0.077 * sin(p - i * 0.563)
                    + 0.178 * step
                    + 0.111 * draw
                    + 0.226 * hit
                    - 0.172 * bloom
                ),
            )
            @ Q(
                X,
                (1 - pull)
                * (
                    0.079 * cos(p - i)
                    + 0.131 * step
                    - 0.172 * draw
                    + 0.114 * point
                    + 0.257 * settle
                    - 0.181 * hit
                    + 0.278 * ebb
                ),
            ),
        )
    key(
        "Current.3",
        orient.inverted()
        @ Q(
            Z,
            0.117 * breath
            + 0.34 * step
            + 0.318 * draw
            - 0.279 * pull
            + 0.289 * hit
            - 0.312 * bloom,
        )
        @ Q(
            Y,
            0.167 * cos(p)
            + 0.184 * step
            - 0.23 * point
            + 0.273 * trail
            + 0.219 * hit
            - 0.178 * ebb,
        ),
    )
    key(
        "Current.4",
        Q(
            Y,
            0.194 * sin(p - 0.941)
            + 0.194 * step
            + 0.278 * draw
            + 0.48 * trail
            - 0.224 * hit
            + 0.224 * ebb,
        )
        @ Q(X, 0.183 * breath - 0.233 * draw + 0.397 * trail - 0.159 * settle),
    )
    key(
        "Lure",
        Q(
            Y,
            0.167 * sin(p + 0.519)
            - 0.227 * point
            + 0.361 * pull
            + 0.391 * hit
            + 0.287 * call
            + 0.315 * ebb,
        )
        @ Q(
            Z,
            0.119 * cos(p)
            + 0.316 * step
            - 0.276 * draw
            + 0.289 * trail
            - 0.31 * settle,
        ),
    )


counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)
bake(rig, tuple(counts.values()), pose)
