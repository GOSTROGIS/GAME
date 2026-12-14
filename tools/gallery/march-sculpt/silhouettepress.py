"""Silhouette Press. Impressions of the Veil Coast.
Blender 4.3.2 -- silhouettepress.py -- silhouette_press/model.glb
"""

import bpy, sys
from math import atan2, sin, cos, pi, tau, sqrt
from pathlib import Path
import random
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as mesh
from harbor_mesh import (
    group,
    mix,
    grid,
    tube,
    path,
    oval,
    joint,
    solve,
    profile,
    ease,
    material,
)

F = -Y
rng = random.Random(974311)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Silhouette Press", bpy.data.armatures.new("Sea mist")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0.219, 0.681))
chest = V((0, 0.024, 1.079))
head = V((0, -0.316, 1.454))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.209 * F, "Chest")
for s in (-1, 1):
    joint(f"Fin.{s}", chest + X * 0.196 * s, chest + X * 0.466 * s, "Chest")
    a = head + X * s * 0.156 + F * 0.169 - Z * 0.097
    joint(f"Feeler.{s}", a, a - Z * 0.166, "Head")
for i in range(4):
    c = head + V((0.097 * (i - 1.5), -0.21, -0.054))
    joint(f"Barbel.{i}", c, c - 0.181 * Z, "Head")
upper = V((0, -1.118, 1.398))
lower = V((0, -1.118, 0.849))
joint("Upper", upper, upper + F * 0.254, "Root")
joint("Lower", lower, lower + F * 0.254, "Root")
for j in range(7):
    c = lower + Z * (0.102 + j * 0.057)
    joint(f"Mist.{j}", c, c + Z * 0.036, "Root")
limbs = []
for j in range(4):
    for s in (-1, 1):
        if j < 2:
            f = 1 - 2 * j
            a = V((s * 0.261, 0.261 - 0.258 * f, 0.878))
            k = V((s * 0.639, 0.226 - 0.537 * f, 0.496))
            h = V((s * 0.549, 0.19 - 0.599 * f, 0.096))
            parent = "Root"
        else:
            up = j == 3
            a = head + V((s * 0.197, -0.031, -0.276 - 0.137 * (not up)))
            k = V((s * 0.471, -0.842, 1.525 if up else 0.536))
            h = (upper if up else lower) + V(
                (s * (0.166 if up else 0.346), 0.012, 0.176 if up else -0.029)
            )
            parent = "Head"
        i = len(limbs)
        limbs.append((a, k, h))
        joint(f"Tentacle.{i}", a, k, parent)
        joint(f"Curl.{i}", k, h, f"Tentacle.{i}")
        joint(f"Grip.{i}", h, h + 0.123 * F, f"Curl.{i}")
mesh.sculpt()


def surface(label, c, metal=0.0, rough=0.57, light=0, cloth=False):
    m = material(label, c)
    m.metallic = metal
    m.roughness = rough
    if light or cloth:
        m.use_nodes = True
        tree = m.node_tree
        bs = tree.nodes["Principled BSDF"]
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Roughness"].default_value = rough
        if light:
            bs.inputs["Base Color"].default_value = (*c, 1)
            bs.inputs["Emission Color"].default_value = (*c, 1)
            bs.inputs["Emission Strength"].default_value = light
        if cloth:
            n = 512
            y, x = np.mgrid[:n, :n]

            def octave(size):
                val = np.random.default_rng(751 + size).normal(size=(size, size))
                i = x * size / n
                j = y * size / n
                a = i.astype(int)
                b = j.astype(int)
                u = i - a
                v = j - b
                return (1 - u) * (
                    (1 - v) * val[a, b] + v * val[a, (b + 1) % size]
                ) + u * (
                    (1 - v) * val[(a + 1) % size, b]
                    + v * val[(a + 1) % size, (b + 1) % size]
                )

            d = (
                octave(6) * 0.101
                + octave(24) * 0.133
                + octave(91) * 0.109
                + octave(512) * 0.083
            )
            if cloth == "mantle":
                fleck = octave(12) + 0.42 * octave(47) + 0.238 * octave(171)
                d += np.where(
                    fleck > 0.682, 0.943, np.where(fleck < -0.5, -0.437, -0.061)
                ) + 0.088 * octave(171)
            if cloth == "iron":
                d += (
                    np.maximum(octave(126) - 1, 0) * 0.25
                    + np.maximum(octave(173) - 1.96, 0) * 0.68
                )
            else:
                d += np.cos((x + y) * tau / 5) * 0.046 + np.sin(x * tau / 4) * 0.041
            image = bpy.data.images.new(label + " · patina", width=n, height=n)
            pixels = np.ones((n, n, 4), np.float32)
            pixels[:, :, :3] = np.clip((1 + d[:, :, None]) * np.power(c, 1 / 2.2), 0, 1)
            image.pixels.foreach_set(pixels.ravel())
            image.pack()
            tint = tree.nodes.new("ShaderNodeTexImage")
            tint.image = image
            tree.links.new(tint.outputs[0], bs.inputs["Base Color"])
    return m


hide = mesh.front = surface(
    "Mottled mantle", (0.221, 0.104, 0.063), 0.082, 0.49, cloth="mantle"
)
back = surface("Dappled umber", (0.124, 0.067, 0.048), 0.081, 0.538, cloth="mantle")
cream = surface("Cream speckle", (0.582, 0.409, 0.242), 0.037, 0.513, cloth="iron")
suede = surface("Underarm", (0.341, 0.187, 0.103), 0.081, 0.544, cloth="iron")
wine = surface("Fin veins", (0.143, 0.056, 0.028), 0.098, 0.611)
copper = surface("Wrought bronze", (0.338, 0.169, 0.056), 0.693, 0.424, cloth="iron")
gold = surface("Gilt relief", (0.594, 0.341, 0.099), 0.724, 0.353)
shadow = surface("Iron recess", (0.051, 0.033, 0.022), 0.726, 0.531)
iris = surface("Iris", (0.764, 0.359, 0.043), 0.286, 0.293, 0.112)
black = surface("Deep water", (0.007, 0.004, 0.002), 0.029, 0.287)
nacre = surface("Nacre", (0.738, 0.65, 0.427), 0.296, 0.221)
mist = surface("Sea mist", (0.271, 0.511, 0.429), 0.187, 0.48, 0.391)


def line(fn, r, w, m, n=16, k=6):
    tube(fn, r, w, m, n, k)


def arc(points, r, w, m, n=14, k=6):
    line(lambda t: path(points, t), r, w, m, n, k)


def loop(c, a, b, r, w, m, n=28, k=6):
    line(lambda t: c + a * cos(t * tau) + b * sin(t * tau), r, w, m, n, k)


def stud(c, r, w, m, n=7):
    oval(c, X * r, Y * r, Z * r, m, w, n, 4)


def studs(fn, w, num, r=0.006, m=gold):
    for i in range(num):
        stud(fn((i + 0.5) / num), r, w, m)


def axes(d):
    u = d.orthogonal().normalized()
    return u, d.normalized().cross(u)


def ring(c, d, r, w, m=gold, gauge=0.006, n=22):
    u, v = axes(d)
    loop(c, r * u, r * v, gauge, w, m, n, 5)


# Round-ended geometry for the skin, packed chromatophores and suckers.
def skin(points, radii, weight, outer=hide, twist=0, feet=False, rows=18, cols=16):
    def cross(t):
        d = path(points, min(1, t + 0.001)) - path(points, max(0, t - 0.001))
        d.normalize()
        a = (d.cross(X) if abs(d.x) < 0.986 else d.cross(Y)).normalized()
        b = d.cross(a)
        return a, b

    def surface_at(t, v):
        a, b = cross(t)
        q = tau * v + twist * t
        d = cos(q) * a + sin(q) * b
        c = path(points, t)
        r = max(0.0001, mesh.smooth(radii, t * (len(radii) - 1)))
        p = c + r * d
        if feet:
            p.z = max(0.00017, p.z)
        return p

    def w(t):
        return weight(t) if callable(weight) else weight

    grid(rows, cols, lambda t, v: (surface_at(t, v), w(t), (v, t)), outer)
    return surface_at


def cup(c, d, r, w):
    x, y = axes(d)
    oval(c, x * r, y * r, d * r * 0.47, suede, w, 8, 5)
    loop(c + d * r * 0.471, x * r * 0.746, y * r * 0.746, r * 0.18, w, cream, 10, 4)
    oval(c + d * r * 0.442, x * r * 0.643, y * r * 0.643, d * r * 0.094, wine, w, 8, 4)


for i, (a, k, h) in enumerate(limbs):
    walk = i < 4
    s = -1 if i % 2 == 0 else 1
    u = X * s
    p = [
        a,
        a.lerp(k, 0.478) + u * 0.051,
        k,
        k.lerp(h, 0.463) - u * (0.101 if walk else 0.049),
        h,
    ]
    if i >= 4:
        p[1] += Z * (0.087 if i > 5 else -0.096)
        p[3] += Z * (0.066 if i > 5 else -0.057)

    def bind(t):
        if t > 0.84:
            return mix(f"Curl.{i}", f"Grip.{i}", ease((t - 0.84) * 6.25))
        return mix(f"Tentacle.{i}", f"Curl.{i}", ease((t - 0.401) * 5.14))

    r = (
        [0.146, 0.114, 0.092, 0.081, 0.069]
        if walk
        else [0.104, 0.089, 0.079, 0.072, 0.063]
    )
    at = skin(p, r, bind, hide, -0.443 * s, walk, 31, 19)
    for j in range(13):
        t = 0.094 + 0.066 * j
        c = path(p, t)
        points = [at(t, v / 24) for v in range(24)]
        d = -u * 0.471 - Z * 0.793 if i != 4 and i != 5 else Z * 0.748 + F * 0.32
        p0 = max(points, key=lambda q: (q - c).dot(d))
        if not walk or p0.z > 0.046:
            cup(p0, (p0 - c).normalized(), 0.033 - 0.012 * t, bind(t))
        for m in range(4):
            v = rand(0.003, 0.995)
            b = at(t + rand(-0.023, 0.022), v)
            if b.z > 0.034:
                stud(b, rand(0.004, 0.012), bind(t), cream if m % 2 else back, 6)
    w = group(f"Grip.{i}")
    if walk:
        oval(h, X * 0.071, Y * 0.073, Z * 0.074, hide, w, 13, 9)
        f = 1 if i < 2 else -1
        pts = [
            h,
            h + V((0.009 * s, -0.054 * f, -0.033)),
            h + V((0.042 * s, -0.134 * f, -0.046)),
            h + V((0.137 * s, -0.192 * f, -0.065)),
            h + V((0.214 * s, -0.174 * f, -0.093)),
        ]
        at = skin(pts, [0.068, 0.068, 0.052, 0.036, 0.002], w, hide, 0, True)
        for j in range(8):
            t = 0.094 + 0.107 * j
            q = path(pts, t)
            c = max([at(t, v / 15) for v in range(15)], key=lambda b: b.x * s)
            cup(c + Z * 0.012, (c - q + Z * 0.009).normalized(), 0.023 - 0.014 * t, w)
    elif i == 4 or i == 5:
        pts = [
            h,
            h + X * s * 0.043 - Z * 0.02,
            h - X * s * 0.039 - Z * 0.069,
            h - X * s * 0.123 + Y * 0.039 - Z * 0.069,
            h - X * s * 0.237 + Y * 0.072 - Z * 0.051,
        ]
        at = skin(pts, [0.063, 0.058, 0.039, 0.027, 0.004], w, hide, -0.516)
        for j in range(5):
            t = 0.324 + 0.117 * j
            c = max([at(t, v / 18) for v in range(18)], key=lambda x: x.z)
            cup(c, Z, 0.02 - 0.013 * t, w)
    else:
        pts = [
            h,
            h + Y * 0.058 + Z * 0.031,
            h + Z * 0.081,
            h - Y * 0.064 + Z * 0.041,
            h - Y * 0.051 - Z * 0.026,
            h + X * s * 0.028 - Z * 0.021,
        ]
        at = skin(pts, [0.063, 0.061, 0.057, 0.046, 0.034, 0.002], w, hide)
        for j in range(8):
            t = 0.061 + 0.073 * j
            c = min([at(t, v / 18) for v in range(18)], key=lambda x: x.x * s)
            cup(c, -X * s, 0.021, w)
# The muscular mantle is deep, with a ruffled fringe along either side.
cw = group("Chest")


def mantle(t, v):
    y, width, height, z = profile(
        [
            (-0.412, 0.114, 0.131, 1.212),
            (-0.204, 0.323, 0.278, 1.199),
            (0.134, 0.434, 0.392, 1.133),
            (0.441, 0.428, 0.352, 1.118),
            (0.731, 0.318, 0.267, 1.141),
            (0.966, 0.077, 0.094, 1.078),
            (1.002, 0.001, 0.001, 1.081),
        ],
        t,
    )
    return V((width * cos(tau * v), y, z + height * sin(tau * v)))


grid(43, 53, lambda t, v: (mantle(t, v), cw, (t, v)), hide, True)
for j in range(207):
    t = rand(0.091, 0.887)
    v = rand(0.001, 0.998)
    stud(mantle(t, v), rand(0.004, 0.015), cw, cream if j % 3 == 0 else back, 6)
for s in (-1, 1):

    def fin(t, v):
        c = mantle(0.148 + 0.829 * t, 0.105 if s > 0 else 0.395)
        return c + V(
            (
                s * (0.046 + v * (0.149 + 0.062 * sin(pi * t))) * sin(pi * t) ** 0.528,
                0.119 * v * t,
                -v * (0.111 + 0.101 * cos(t * 24.5)) + v * v * 0.038 * cos(t * 51),
            )
        )

    def finw(t, v):
        return mix("Chest", f"Fin.{s}", ease(v))

    grid(51, 19, lambda t, v: (fin(t, v), finw(t, v), (t, v)), back)
    line(lambda t: fin(t, 1), 0.006, group(f"Fin.{s}"), cream, 52, 5)
    for j in range(29):
        t = (j + 0.5) / 29
        line(
            lambda v: fin(t, v),
            lambda v: 0.004 - 0.002 * v,
            lambda v: finw(t, v),
            wine,
            11,
            4,
        )
mask = group("Head")
oval(head, X * 0.304, Y * 0.296, Z * 0.237, hide, mask, 33, 21)
oval(head + Y * 0.053 - Z * 0.178, X * 0.294, Y * 0.319, Z * 0.176, suede, mask, 25, 16)
for s in (-1, 1):
    d = V((s * 0.729, -0.68, 0.12)).normalized()
    u = Z.cross(d).normalized()
    c = head + X * s * 0.237 + F * 0.162 + Z * 0.103
    oval(c, u * 0.116, d * 0.109, Z * 0.109, back, mask, 24, 14)
    c += d * 0.066
    oval(c, u * 0.079, d * 0.058, Z * 0.073, gold, mask, 21, 14)
    c += d * 0.033
    oval(c, u * 0.069, d * 0.034, Z * 0.063, iris, mask, 23, 14)
    c += d * 0.032

    # Horizontal W pupil. Flecks of nacre repeat around the iris.
    def pupil(t):
        return (
            c
            + u * (t - 0.5) * 0.119
            + Z * 0.009 * cos(t * tau * 2)
            - d * (0.051 * (t - 0.5) ** 2)
        )

    line(pupil, lambda t: 0.004 + 0.009 * sin(t * pi), mask, black, 23, 9)
    for j in range(19):
        q = tau * j / 19
        stud(
            c + u * 0.056 * cos(q) + Z * 0.046 * sin(q) - d * 0.012,
            0.0036,
            mask,
            nacre,
            6,
        )
    stud(c + 0.024 * Z - u * 0.027, 0.0074, mask, nacre)
    for j in range(3):
        line(
            lambda t: c
            + u * 0.094 * cos(t * pi)
            + Z * (0.073 + 0.014 * j) * sin(t * pi)
            - d * (0.039 + 0.018 * j),
            0.017 - 0.003 * j,
            mask,
            hide if j % 2 == 0 else back,
            16,
            8,
        )
    a = head + X * s * 0.156 + F * 0.169 - Z * 0.097
    pts = [
        a,
        a + u * s * 0.104 + F * 0.104 - Z * 0.062,
        a + u * s * 0.121 + F * 0.186 - Z * 0.153,
        a + F * 0.192 - Z * 0.244,
        a - u * s * 0.026 + F * 0.138 - Z * 0.289,
        a + F * 0.112 - Z * 0.276,
    ]
    w = group(f"Feeler.{s}")
    at = skin(pts, [0.067, 0.059, 0.042, 0.027, 0.011, 0.001], w, back)
    for j in range(7):
        t = 0.193 + 0.073 * j
        p = path(pts, t)
        q = max([at(t, k / 13) for k in range(13)], key=lambda x: x.dot(F))
        cup(q, (q - p).normalized(), 0.013, w)
for i in range(4):
    a = head + V((0.097 * (i - 1.5), -0.21, -0.054))
    u = X * (i - 1.5)
    skin(
        [
            a,
            a + F * 0.11 - Z * 0.068,
            a + u * 0.041 + F * 0.133 - Z * 0.166,
            a + u * 0.078 + F * 0.098 - Z * 0.234,
            a + u * 0.069 + F * 0.187 - Z * (0.286 + 0.033 * i),
        ],
        [0.053, 0.047, 0.034, 0.017, 0.001],
        group(f"Barbel.{i}"),
        hide,
    )
# Twin plates carry the same spiral in reversed relief. The lower plate is
# seated on two hooked arms, while the higher pair wraps around a raised bar.
for s, c, n in [(1, upper, "Upper"), (-1, lower, "Lower")]:
    w = group(n)

    def square(v):
        a = tau * v
        x = cos(a)
        y = sin(a)
        return V(
            (
                0.351 * x / (abs(x) ** 0.81 + 0.000001),
                0.276 * y / (abs(y) ** 0.81 + 0.000001),
                0,
            )
        )

    def plate(t, v):
        scale, z = profile(
            [
                (0.001, -0.034),
                (0.89, -0.034),
                (0.978, -0.041),
                (1, -0.028),
                (1, 0.027),
                (0.978, 0.041),
                (0.901, 0.033),
                (0.001, 0.033),
            ],
            t,
        )
        return c + square(v) * scale + Z * z

    grid(21, 71, lambda t, v: (plate(t, v), w, (v, t)), copper)
    for t in (0.189, 0.382, 0.622, 0.877):
        line(lambda v: plate(t, v), 0.0038, w, gold, 69, 4)
    for q in (-1, 1):
        surface = c + Z * 0.0368 * q
        line(lambda t: surface + square(t) * 0.836, 0.0043, w, gold, 74, 4)
        line(
            lambda t: surface
            + X * 0.122 * cos(13 * t) * t
            + Y * 0.121 * sin(13 * t) * t,
            0.006,
            w,
            gold,
            47,
        )
        loop(surface, X * 0.146, Y * 0.157, 0.006, w, gold, 37)
        for j in range(4):
            a = j * pi * 0.5
            end = V((0.227 * cos(a + 0.693), 0.169 * sin(a + 0.693), 0))
            line(
                lambda t: surface
                + end
                + X * 0.079 * cos(9 * t) * t
                + Y * 0.041 * sin(9 * t) * t,
                0.0041,
                w,
                gold,
                19,
            )
    for j in range(2):
        gate = c + X * (0.201 if j else -0.201)
        line(lambda t: gate + F * 0.281 + Z * (t - 0.5) * 0.084, 0.013, w, shadow, 6, 6)
        stud(gate + F * 0.293, 0.009, w, gold)
    if s == 1:
        arc(
            [
                c - X * 0.221 + Z * 0.029,
                c - X * 0.214 + Z * 0.186,
                c + Z * 0.19,
                c + X * 0.214 + Z * 0.186,
                c + X * 0.221 + Z * 0.029,
            ],
            0.027,
            w,
            copper,
            26,
            9,
        )
        for j in (-1, 1):
            ring(c + X * 0.219 * j + Z * 0.071, Z, 0.03, w, gold, 0.005)
            ring(c + X * 0.091 * j + Z * 0.193, X, 0.028, w, gold, 0.004)
    else:
        for j in (-1, 1):
            arc(
                [
                    c + X * 0.218 * j - Z * 0.03,
                    c + X * 0.254 * j - Z * 0.081,
                    c + X * 0.317 * j - Z * 0.059,
                    c + X * 0.321 * j - Z * 0.028,
                ],
                0.023,
                w,
                copper,
            )
            for t in (-1, 1):
                stud(c + X * 0.291 * j + Y * 0.146 * t - Z * 0.034, 0.026, w, shadow)
for j in range(7):
    w = group(f"Mist.{j}")
    c = lower + Z * (0.102 + j * 0.057)
    for i in range(5):

        def fog(t):
            a = (j * 0.213 + t * 0.235) * tau + 0.413 * i
            return c + V(
                (
                    0.072 * cos(a + 0.522 * i) + 0.024 * sin(t * 6 + i),
                    0.039 * sin(a) + 0.021 * i - 0.021,
                    0.12 * (t - 0.5) + 0.016 * cos(7 * t + i),
                )
            )

        line(fog, lambda t: 0.001 + 0.0037 * sin(t * pi), w, mist, 18, 4)
        for k in (0.24, 0.414, 0.718):
            stud(fog(k) + X * rand(-0.019, 0.023), 0.003, w, nacre)
mesh.finish("The fog leaves a print")


def pose(name, t, p, key, beat):
    def press(a, b, c, d):
        return beat("Attack", a / 97, b / 97, c / 97, d / 97)

    walk = float(name == "Move")
    inhale = press(3, 23, 32, 49)
    open_ = press(19, 35, 39, 51)
    stamp = press(34, 51, 51, 74)
    hold = press(42, 51, 59, 77)
    release = press(58, 73, 79, 94)
    crack = beat("Hit", 0.01, 0.221, 0.314, 0.706)
    recoil = beat("Hit", 0.289, 0.584, 0.681, 0.932)
    salute = beat("Victory", 0.05, 0.334, 0.557, 0.929)
    flash = beat("Victory", 0.463, 0.64, 0.778, 0.974)
    sink = beat("Yield", 0.032, 0.819)
    lose = beat("Yield", 0.376, 0.956)
    off = V(
        (
            0.017 * sin(p)
            + 0.042 * walk * sin(2 * p)
            + 0.061 * inhale
            - 0.087 * release
            - 0.107 * crack
            + 0.079 * flash
            - 0.089 * lose,
            0.015 * cos(p)
            + 0.088 * inhale
            - 0.333 * stamp
            - 0.052 * hold
            + 0.111 * crack
            - 0.067 * recoil
            + 0.049 * salute
            + 0.116 * sink,
            -0.037
            + 0.026 * sin(p)
            - 0.048 * walk
            - 0.03 * walk * cos(2 * p)
            + 0.026 * inhale
            - 0.103 * stamp
            - 0.056 * release
            - 0.093 * crack
            - 0.147 * recoil
            + 0.031 * salute
            - 0.059 * flash
            - 0.271 * sink,
        )
    )
    key("Root", Q(), off)
    turn = Q(
        Z,
        0.084 * sin(p)
        + 0.153 * walk * cos(p)
        + 0.223 * inhale
        - 0.169 * stamp
        + 0.179 * release
        - 0.376 * crack
        + 0.214 * recoil
        - 0.341 * salute
        + 0.513 * flash
        - 0.329 * lose,
    ) @ Q(
        X,
        0.029 * cos(p)
        - 0.136 * walk
        + 0.142 * inhale
        + 0.226 * stamp
        - 0.103 * release
        - 0.324 * crack
        + 0.248 * recoil
        - 0.266 * salute
        + 0.236 * flash
        + 0.327 * sink,
    )
    nod = Q(
        X,
        0.048 * sin(p)
        + 0.112 * walk
        - 0.174 * inhale
        - 0.201 * stamp
        + 0.162 * release
        + 0.173 * crack
        - 0.159 * salute
        + 0.296 * lose,
    ) @ Q(
        Z,
        0.138 * cos(p)
        - 0.166 * inhale
        + 0.117 * stamp
        + 0.286 * crack
        + 0.323 * salute
        - 0.412 * flash
        + 0.247 * lose,
    )
    key("Chest", turn)
    key("Head", nod)
    for s in (-1, 1):
        key(
            f"Fin.{s}",
            Q(
                Y,
                s
                * (
                    0.174 * cos(p + s)
                    + 0.339 * walk * sin(2 * p + s)
                    + 0.396 * inhale
                    - 0.442 * stamp
                    + 0.381 * crack
                    - 0.521 * salute
                    + 0.592 * sink
                ),
            ),
        )
        key(
            f"Feeler.{s}",
            Q(
                Y,
                s
                * (
                    0.123
                    + 0.231 * sin(p + s)
                    + 0.317 * walk
                    + 0.672 * inhale
                    - 0.482 * stamp
                    + 0.261 * release
                    + 0.391 * crack
                    - 0.551 * salute
                    + 0.157 * lose
                ),
            ),
        )
    for i in range(4):
        key(
            f"Barbel.{i}",
            Q(
                X,
                0.194 * sin(p + i)
                + 0.218 * walk
                + 0.349 * inhale
                - 0.489 * stamp
                + 0.339 * crack
                - 0.492 * salute
                + 0.348 * lose,
            )
            @ Q(Y, 0.139 * sin(p + i * 0.714) + 0.206 * release),
        )
    center = upper.lerp(lower, 0.5) + V(
        (
            0.042 * sin(p)
            + 0.092 * inhale
            - 0.017 * stamp
            + 0.11 * crack
            - 0.091 * flash,
            0.026 * cos(p)
            + 0.086 * inhale
            - 0.321 * stamp
            - 0.049 * hold
            + 0.107 * crack
            - 0.106 * salute
            + 0.173 * sink,
            0.041 * sin(p)
            + 0.062 * walk
            + 0.107 * inhale
            + 0.073 * stamp
            - 0.066 * release
            - 0.047 * crack
            + 0.14 * salute
            - 0.337 * lose
            - 0.187 * (1 - stamp) * (1 - lose),
        )
    )
    angle = Q(
        Z,
        0.048 * sin(p)
        - 0.13 * inhale
        + 0.076 * stamp
        + 0.293 * crack
        - 0.226 * salute
        + 0.117 * lose,
    ) @ Q(
        Y,
        0.067 * cos(p)
        + 0.092 * inhale
        - 0.051 * stamp
        - 0.236 * crack
        + 0.177 * salute
        - 0.111 * lose,
    )
    width = (
        0.274
        + 0.033 * sin(p)
        + 0.038 * walk
        + 0.129 * open_
        - 0.089 * crack
        + 0.169 * salute
        - 0.186 * flash
    )
    width = width * (1 - hold) + 0.052 * hold
    width = width * (1 - lose) + 0.061 * lose
    for name, c, d in [("Upper", upper, 1), ("Lower", lower, -1)]:
        key(name, angle, center + angle @ (Z * width * d) - c)
    for i, (a, k, h) in enumerate(limbs):
        s = 1 if i % 2 else -1
        if i < 4:
            phase = p + pi * (i in (1, 2))
            lift = max(0, sin(phase))
            target = h + walk * (0.162 * F * cos(phase) + 0.136 * Z * lift**2)
            start = a + off
            top, low, slide = solve(
                a, k, h, start, target, X * s + 0.179 * Y - Z * 0.07
            )
            key(f"Tentacle.{i}", top, slide)
            key(f"Curl.{i}", top.inverted() @ low)
            key(f"Grip.{i}", low.inverted())
        else:
            base = upper if i > 5 else lower
            target = center + angle @ (h - base + Z * width * (1 if i > 5 else -1))
            start = chest + turn @ (head - chest + nod @ (a - head))
            normal = X * s * 0.811 + Z * (0.846 if i > 5 else -0.763) + F * 0.027
            top, low, slide = solve(a, k, h, start, target, normal)
            key(
                f"Tentacle.{i}",
                (turn @ nod).inverted() @ top,
                (turn @ nod).inverted() @ slide,
            )
            key(f"Curl.{i}", top.inverted() @ low)
            key(f"Grip.{i}", low.inverted() @ angle)
    for i in range(7):
        v = i / 6 - 0.5
        c = lower + Z * (0.102 + i * 0.057)
        pos = center + angle @ (
            Z * v * (width - 0.059) * 1.533
            + Y * (0.033 * cos(p + i) + 0.174 * inhale - 0.046 * stamp)
        )
        key(
            f"Mist.{i}",
            angle
            @ Q(
                Z,
                0.426 * sin(p + i * 0.614)
                + 0.293 * walk
                + 0.913 * inhale
                - 0.418 * stamp
                + 0.61 * release
                + 0.346 * crack
                + 0.747 * salute
                - 0.638 * lose,
            ),
            pos - c,
        )


bake(rig, (123, 52, 97, 28, 115, 93), pose)
