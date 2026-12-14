"""Exact-Word Adept • Reserved Word. Blender 4.3 -- exact_word_adept/model.glb."""

import bpy, sys, random, numpy as np
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import V, Q, X, Y, Z, bake

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as h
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
)

F = -Y
sides = (-1, 1)
rng = random.Random(17161)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Exact-Word Adept", bpy.data.armatures.new("Hollow Abbey")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = V((0, 0.046, 0.846))
chest = V((0, 0.03, 1.324))
head = V((0.014, -0.047, 2.239))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.249 * Z, "Chest")
joint("Word", head + 0.106 * F, head + 0.184 * F - 0.136 * Z, "Head")
legs = {}
arms = {}
for s in sides:
    a = V((0.361 * s, 0.019, 0.849))
    k = V((s * 0.431, -0.102 - 0.088 * s, 0.483))
    b = V((s * 0.401, -0.136 * s, 0.128))
    legs[s] = (a, k, b)
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b - 0.232 * Y, f"Shin.{s}")
    a = V((s * 0.347, -0.039 * s, 1.881))
    k = V((s * 0.471, 0.078 - 0.061 * s, 1.474))
    b = V((s * 0.531, -0.201 - 0.104 * s, 1.153))
    arms[s] = (a, k, b)
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b - 0.124 * Z, "Root")
    a = head + 0.118 * F + 0.118 * s * X
    joint(f"Veil.{s}", a, a - 0.263 * Z, "Head")
for i in (-1, 0, 1):
    a = root + V((0.217 * i, -0.291 + 0.047 * i * i, -0.038))
    joint(f"Tablet.{i}", a, a - 0.451 * Z, "Root")
h.sculpt()


def patina(name, color, rough=0.53, metal=0, wear=0, glow=0):
    m = material(name, color)
    m.roughness = rough
    m.metallic = metal
    if not wear and not glow:
        return m
    m.use_nodes = True
    tree = m.node_tree
    b = tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.224 if not metal else 0.392
    if glow:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = glow
    if wear:
        # Tileable pigment blooms, oxide pits, and isolated hot edge chips.
        sz = 384
        j, i = np.mgrid[:sz, :sz] * tau / sz
        color = np.array(color, dtype=float)
        gridnoise = np.random.default_rng(int(1881 * wear + 7333 * rough))
        f = np.sin(7 * i + 3 * np.sin(5 * j)) + np.cos(9 * j + 4 * np.sin(6 * i))
        for k in [11, 21, 43, 71, 97]:
            f += (
                np.sin(k * i + 5 * np.sin(j * (k - 4)))
                * np.cos((k - 2) * j + np.cos(i * 11))
                * 1.134
            )
        f += gridnoise.normal(0, 0.624, (sz, sz))
        mixin = np.clip((f - 1.29) * 0.621, 0, 1)[:, :, None]
        rgba = np.ones((sz, sz, 4), np.float32)
        c = (
            np.array([0.305, 0.076, 0.017])
            if metal
            else (
                np.array([0.207, 0.154, 0.099])
                if rough > 0.7
                else np.array([0.168, 0.121, 0.068])
            )
        )
        rgba[:, :, :3] = np.clip(
            ((1 - mixin * wear) * color + mixin * wear * c)
            * (1 + 0.164 * f[:, :, None])
            * 1.082,
            0,
            1,
        ) ** (1 / 2.2)
        im = bpy.data.images.new(name + " bloom", width=sz, height=sz)
        im.pixels.foreach_set(rgba.ravel())
        im.pack()
        node = tree.nodes.new("ShaderNodeTexImage")
        node.image = im
        tree.links.new(node.outputs[0], b.inputs["Base Color"])
    return m


h.front = hemp = patina("Unbleached hemp", (0.234, 0.167, 0.121), 0.747, 0, 0.611)
tow = patina("Bright tow", (0.352, 0.253, 0.179), 0.685, 0, 0.529)
cord = patina("Damp cord", (0.084, 0.053, 0.031), 0.76, 0, 0.426)
linen = patina("Limewashed linen", (0.494, 0.433, 0.386), 0.727, 0, 0.471)
silk = patina("Stained vellum", (0.311, 0.241, 0.192), 0.511, 0, 0.761)
dark = patina("Inside the hood", (0.037, 0.025, 0.017), 0.896, 0, 0.162)
brass = patina("Old gold", (0.436, 0.284, 0.148), 0.405, 0.619, 0.281)
thread = patina("Abbey thread", (0.609, 0.511, 0.361), 0.682, 0, 0.28)
ivory = patina("Crazed porcelain", (0.391, 0.316, 0.278), 0.346, 0.101, 0.382)
flesh = patina("Reserved word", (0.442, 0.273, 0.239), 0.303, 0.058, 0.19)
glaze = patina("Written gold", (0.639, 0.461, 0.284), 0.28, 0.424, 0.141, 0.14)
body = group("Chest")
waist = group("Root")
mask = group("Head")


def arc(points, r, w, m, n=12, k=6):
    tube(lambda t: path(points, t), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, w, m, n, k)


def post(p, q, r, w, m, k=16, end=None):
    axis = (q - p).normalized()
    x = axis.orthogonal().normalized()
    y = axis.cross(x)

    def station(t, v):
        u, b = profile(
            [(0, 0.001), (0, 0.946), (0.026, 1), (0.968, 1), (1, 0.931), (1, 0.001)], t
        )
        pt = p.lerp(q, u) + b * (r if end is None else r + u * (end - r)) * (
            x * cos(v * tau) + y * sin(v * tau)
        )
        return pt, w, (t, v)

    grid(5, k, station, m)


# Three-laid rope, with a secondary contrasting ply on each strand.
def lay(fn, w, n, r=0.037, turns=3):
    def sample(t):
        d = (fn(t + 0.0001) - fn(t - 0.0001)).normalized()
        ref = Z if abs(d.z) < 0.782 and abs(d.y) > 0.49 else Y
        return d, ref

    # Parallel transport avoids the helices swapping sides on the bends.
    cache = []
    for j in range(n + 1):
        t = j / n
        d, ref = sample(t)
        if j == 0:
            x = d.cross(ref).normalized()
        y = d.cross(x).normalized()
        x = y.cross(d).normalized()
        cache.append((x, y))

    def axis(t):
        h = max(0, min(t * n, n - 0.00001))
        k = int(h)
        return [a.lerp(b, h - k) for a, b in zip(cache[k], cache[k + 1])]

    tube(fn, 0.427 * r, w, cord, n, 5)
    for i in range(3):

        def strand(t, extra=0):
            x, y = axis(t)
            a = tau * (i / 3 + turns * t)
            radial = x * cos(a) + y * sin(a)
            edge = -x * sin(a) + y * cos(a)
            return fn(t) + r * (
                (0.551 + extra) * radial + extra * 0.317 * edge * sin(a * 5)
            )

        tube(strand, r * 0.468, w, [hemp, tow, hemp][i], n, 8)
        tube(lambda t: strand(t, 0.448), r * 0.065, w, cord, n, 4)


def shape(points, w, n, r=0.037, turns=3):
    lay(lambda t: path(points, t), w, n, r, turns)


def belt(t):
    a = tau * t
    return root + V(
        (0.401 * sin(a), -0.284 * cos(a), 0.027 * sin(a) ** 2 - 0.036 * cos(a))
    )


lay(belt, waist, 158, 0.036, 13)
for s in sides:
    a, k, b = legs[s]
    thigh = group(f"Thigh.{s}")
    shin = group(f"Shin.{s}")
    foot = group(f"Foot.{s}")
    lay(
        lambda t: path([a, k, b], t),
        lambda t: mix(f"Thigh.{s}", f"Shin.{s}", ease((t - 0.443) * 8.7)),
        72,
        0.041,
        6,
    )
    # Bare porcelain feet have separate knuckles, nails and a splayed
    # big toe. The metatarsals fan away from each other in plan.
    length = V((0.504 * s, -0.864, 0))
    side = V((0.864, 0.504 * s, 0))
    oval(
        b - 0.056 * Z + 0.021 * length,
        0.066 * side,
        0.113 * length,
        0.0717 * Z,
        ivory,
        foot,
        21,
        13,
    )
    oval(
        b - 0.081 * Z + 0.133 * length,
        0.082 * side,
        0.116 * length,
        0.0468 * Z,
        ivory,
        foot,
        21,
        11,
    )
    for i in range(5):
        p = b + 0.165 * length + (0.032 * i - 0.061) * s * side - 0.091 * Z
        q = p + (0.116 - 0.011 * i) * length + 0.003 * (i - 2) * side - 0.011 * Z
        d = 0.025 - 0.0019 * i
        oval(
            q - 0.031 * length,
            side * d * 0.847,
            length * 0.053,
            Z * d,
            ivory,
            foot,
            14,
            9,
        )
        arc([p, q - 0.048 * length, q], d * 0.857, foot, ivory, 8, 8)
        arc(
            [b - 0.011 * Z, p - 0.092 * length + 0.047 * Z, p + 0.033 * Z],
            lambda t: 0.014 - 0.006 * t,
            foot,
            ivory,
            9,
        )
        oval(
            q + 0.003 * length + 0.92 * d * Z,
            d * 0.65 * side,
            0.014 * length,
            0.004 * Z,
            linen,
            foot,
            9,
            6,
        )
        ring(q - 0.037 * length, side * d * 0.866, Z * d, 0.0015, foot, silk, 14, 4)
    a, k, b = arms[s]
    lay(
        lambda t: path([a, k, b], t),
        lambda t: mix(f"Arm.{s}", f"Forearm.{s}", ease((t - 0.427) * 6)),
        79,
        0.042,
        6,
    )
    shape(
        [
            b,
            b - 0.141 * Z + 0.039 * s * X,
            V((0.461 * s, -0.174, 0.896)),
            belt(0.161 * s),
        ],
        lambda t: mix(f"Hand.{s}", "Root", ease((t - 0.034) * 1.246)),
        52,
        0.031,
        4,
    )
    shape(
        [
            head + 0.133 * s * X,
            head + 0.168 * s * X - 0.193 * Z,
            a - 0.077 * s * X + 0.032 * Z,
            a,
        ],
        body,
        51,
        0.037,
        4,
    )
    w = group(f"Hand.{s}")
    p = b + 0.056 * F
    oval(p + 0.021 * Y - 0.047 * Z, 0.065 * X, 0.05 * Y, 0.099 * Z, ivory, w, 22, 14)
    for i in range(4):
        x = 0.031 * i - 0.043
        start = p + s * x * X - 0.101 * Z
        d = 1 - 0.132 * abs(i - 1)
        joints = [
            start,
            start + V((s * (x * 0.246 + 0.006), 0.008, -0.079 * d)),
            start + V((s * (x * 0.289 - 0.003), 0.028, -0.123 * d)),
            start + V((s * (x * 0.231 - 0.013), 0.057, -0.147 * d)),
        ]
        arc(
            [
                p - 0.031 * s * X + 0.029 * Z,
                p + s * x * 0.726 * X + 0.039 * F - 0.037 * Z,
                start + 0.021 * F,
            ],
            lambda t: 0.009 + 0.008 * t,
            w,
            ivory,
            9,
        )
        for j, (c, hp) in enumerate(zip(joints, joints[1:])):
            r = 0.018 - 0.0018 * j
            oval(c, r * X, r * Y, 1.17 * r * Z, ivory, w, 11, 7)
            post(c, hp, r * 0.917, w, ivory, 9, r * 0.721)
            ring(c + 0.011 * Z, r * 0.868 * X, r * 0.879 * Y, 0.0014, w, brass, 11, 4)
        oval(joints[-1], 0.012 * X, 0.015 * Y, 0.012 * Z, ivory, w, 10, 6)
        oval(
            joints[-1] - 0.01 * Z - 0.007 * Y,
            0.008 * X,
            0.012 * Y,
            0.004 * Z,
            linen,
            w,
            9,
            5,
        )
    arc(
        [
            p - 0.042 * s * X,
            p - 0.073 * s * X - 0.064 * Z,
            p - 0.089 * s * X - 0.116 * Z + 0.013 * Y,
            p - 0.081 * s * X - 0.153 * Z + 0.029 * Y,
        ],
        lambda t: 0.024 - 0.011 * t,
        w,
        ivory,
        15,
        9,
    )
# Front and rear hem both curve between the ankles.
for j in sides:

    def hem(t):
        s = 2 * t - 1
        return legs[-1][2].lerp(legs[1][2], t) + (0.207 * j * Y - 0.078 * Z) * sin(
            pi * t
        )

    def hw(t):
        s = 1 if t > 0.5 else -1
        return mix("Foot.-1", "Foot.1", ease(t))

    lay(hem, hw, 76, 0.031, 6)


# A bowed vellum tablet is lashed at three points around the belt.
# Small figures kneel in raised porcelain on each one.
def seam(fn, w, num=12, material=thread):
    tube(fn, 0.0019, w, cord, num * 2, 4)
    for i in range(num):
        arc([fn((i + 0.1) / num), fn((i + 0.68) / num)], 0.0027, w, material, 3, 5)


for i in (-1, 0, 1):
    w = group(f"Tablet.{i}")
    x = 0.56 * i
    d = X * cos(x) + Y * sin(x)
    f = F * cos(x) + X * sin(x)
    top = belt(x / tau)

    def page(t, v, depth=0):
        u = v * 2 - 1
        return (
            top
            + (0.091 + 0.011 * t) * u * d
            + (
                0.014 * sin(8 * t)
                - 0.011 * u * u
                + 0.031 * t
                + 0.003 * cos(14 * v)
                + depth
            )
            * f
            - (0.574 + 0.037 * u * (1 if i == 1 else -1)) * t * Z
        )

    grid(26, 19, lambda t, v: (page(t, v), w, (v, t)), silk, True)
    grid(26, 19, lambda t, v: (page(t, v, -0.011), w, (v, t)), linen)
    for j in [0, 1]:
        grid(23, 2, lambda t, v: (page(t, j, -0.011 * v), w, (t, v)), brass)
        tube(lambda t: page(t, j), 0.004, w, tow, 28)
        for k in range(14):
            p = page(0.027 + 0.069 * k, j)
            bead(p, 0.0038, w, brass)
            if k > 5 and (k + j) % 2 == 0:
                arc(
                    [p, p + 0.009 * d * (2 * j - 1) - 0.019 * Z],
                    0.0017,
                    w,
                    thread,
                    4,
                    4,
                )
        seam(lambda t: page(t, j, -0.011), w, 18)
    for j in range(5):
        seam(lambda t: page(t, 0.057 + 0.22 * j, 0.002), w, 15)
        for fringe in range(12):
            p = page(0.998, fringe / 11)
            if j == 0:
                arc(
                    [p, p - 0.028 * Z + 0.014 * (0.5 - sin(fringe)) * d],
                    lambda t: 0.0028 * (1 - 0.657 * t),
                    w,
                    thread,
                    5,
                    4,
                )
    for j in range(3):
        p = page(0.045, 0.167 + 0.333 * j, 0.01)
        ring(p + 0.024 * Z, f * 0.038, Z * 0.046, 0.005, w, brass, 16)
    p = page(0.298, 0.498, 0.022)
    # Profile in relief. Both hands are held in prayer to the left.
    oval(p, 0.032 * d, 0.019 * f, 0.039 * Z, ivory, w, 21, 12)
    oval(
        p - 0.029 * d + 0.007 * f - 0.009 * Z,
        0.009 * d,
        0.009 * f,
        0.01 * Z,
        ivory,
        w,
        11,
        7,
    )
    bead(p - 0.026 * d + 0.014 * f, 0.004, w, cord)
    arc([p - 0.026 * Z, p - 0.053 * Z, p - 0.063 * Z + 0.012 * d], 0.016, w, ivory, 8)
    arc(
        [p - 0.063 * Z, p - 0.103 * Z + 0.006 * d, p - 0.179 * Z + 0.016 * d],
        lambda t: 0.033 - 0.014 * t,
        w,
        ivory,
        11,
        9,
    )
    arc(
        [
            p + 0.012 * d - 0.181 * Z,
            p - 0.036 * d - 0.242 * Z,
            p - 0.042 * d - 0.264 * Z,
            p + 0.047 * d - 0.263 * Z,
            p + 0.061 * d - 0.277 * Z,
        ],
        lambda t: 0.024 - 0.012 * t,
        w,
        ivory,
        14,
        9,
    )
    arc(
        [
            p - 0.067 * Z + 0.028 * d + 0.006 * f,
            p - 0.134 * Z + 0.012 * d + 0.024 * f,
            p - 0.056 * d - 0.13 * Z + 0.013 * f,
            p - 0.059 * d - 0.077 * Z + 0.009 * f,
        ],
        lambda t: 0.015 - 0.006 * t,
        w,
        ivory,
        15,
        8,
    )
    arc(
        [
            p - 0.077 * Z - 0.011 * d,
            p - 0.113 * Z - 0.036 * d,
            p - 0.067 * d - 0.113 * Z,
            p - 0.066 * d - 0.066 * Z,
        ],
        0.009,
        w,
        ivory,
        11,
    )
    for s in sides:
        seam(
            lambda v: p
            + (0.034 * d * cos(pi * v) + 0.044 * Z * sin(pi * v)) * s
            + 0.014 * f,
            w,
            9,
            brass,
        )
    seam(lambda v: p + 0.036 * d + 0.012 * f - 0.076 * Z - v * 0.112 * Z, w, 6, brass)
    seam(lambda v: p - 0.281 * Z - 0.051 * d + 0.109 * v * d + 0.019 * f, w, 7, brass)
    for k in range(3):
        seam(lambda v: page(0.772 + 0.041 * k, 0.214 + 0.565 * v, -0.013), w, 6, brass)
# Uneven pauldrons and the knot from the collar.
for s in sides:
    a = arms[s][0]
    for row in [0, 1]:
        w = body if row else group(f"Arm.{s}")

        def shoulder(t, v):
            u = 2 * v - 1
            return (
                a
                + s * X * (0.096 * u - 0.079 * row + 0.041 * t)
                + Y * (0.114 - 0.247 * t - 0.026 * (1 - u * u))
                + Z
                * (
                    0.041
                    + 0.019 * u
                    - 0.191 * t**3
                    - 0.12 * t * row
                    + 0.056 * s * u * t
                )
            )

        grid(16, 13, lambda t, v: (shoulder(t, v), w, (t, v)), silk if row else linen)
        for j in range(6):
            seam(lambda t: shoulder(t, j / 5), w, 11)
            p = shoulder(1, j / 5)
            arc([p, p - 0.023 * Z], 0.0021, w, brass, 5, 4)
    if s > 0:
        p = a - 0.081 * X + 0.041 * Z - 0.063 * Y
        lay(
            lambda t: p
            + 0.074 * (X * cos(t * tau) + Z * sin(t * tau))
            + 0.036 * sin(t * tau * 2) * Y,
            body,
            43,
            0.024,
            3,
        )


# Elliptical mouth encloses a true cavity almost three tenths deep.
# A second surface folds over at the rim and runs down inside to the crown.
def hood(t, v, inside=0):
    a = tau * v
    depth, rx, rz = profile(
        [
            (-0.174, 0.124, 0.141),
            (-0.099, 0.146, 0.176),
            (0.036, 0.155, 0.193),
            (0.131, 0.123, 0.163),
            (0.179, 0.074, 0.097),
            (0.196, 0.002, 0.002),
        ],
        t,
    )
    fold = 0.005 * sin(15 * a + 4 * t) + 0.003 * cos(9 * a - 5 * t)
    return head + V(
        (
            (rx + fold - inside) * sin(a),
            depth
            - 0.043 * cos(a) * (1 - t)
            + 0.022 * sin(4 * a) * sin(t * pi)
            - inside,
            (rz + fold - inside) * cos(a) - 0.013 + 0.026 * sin(t * pi),
        )
    )


grid(36, 71, lambda t, v: (hood(t, v), mask, (v, t)), linen)
grid(32, 71, lambda t, v: (hood(t, v, 0.016 * (1 - t)), mask, (v, t)), dark, True)
grid(4, 71, lambda t, v: (hood(0, v, 0.016 * t), mask, (v, t)), tow)
for j in range(16):
    seam(lambda t: hood(t * 0.832, j / 16), mask, 16)
    for k in range(5):
        p = hood(k * 0.157, j / 16)
        bead(p, 0.005, mask, brass)
tube(lambda v: hood(0, v), 0.005, mask, brass, 57, 5)
# Inner noose closed around the lone surviving tongue.
lay(
    lambda t: head
    + V(
        (
            0.118 * sin(t * tau),
            -0.111 - 0.019 * sin(2 * t * tau),
            0.138 * cos(t * tau) - 0.038,
        )
    ),
    mask,
    86,
    0.024,
    7,
)
for s in sides:
    w = group(f"Veil.{s}")

    def flap(t, v):
        a, b = profile(
            [
                (0.081, 0.106),
                (0.127, 0.057),
                (0.139, -0.051),
                (0.16, -0.137),
                (0.203, -0.224),
                (0.247, -0.287),
            ],
            t,
        )
        return head + V(
            (
                s * (a + 0.021 * sin(v * pi) + 0.011 * sin(14 * v - 6 * t) * t),
                -0.192 + 0.307 * v + 0.054 * t,
                b + 0.057 * v - 0.051 * v * t + 0.046 * sin(v * pi) * t,
            )
        )

    grid(27, 21, lambda t, v: (flap(t, v), w, (t, v)), linen, s < 0)
    for j in range(7):
        seam(lambda t: flap(t, j / 6), w, 15)
        bead(flap(1, j / 6), 0.004, w, brass)
    for j in range(5):
        c = flap(j * 0.184 + 0.08, 0.01)
        ring(c, X * 0.009, Z * 0.014, 0.0021, w, brass, 11, 4)
    tube(lambda t: flap(t, 0), 0.004, w, tow, 18, 5)
w = group("Word")


def tongue(t, v):
    fill, z, y = profile(
        [
            (0.022, -0.043, -0.023),
            (0.042, -0.078, -0.104),
            (0.041, -0.111, -0.181),
            (0.033, -0.164, -0.204),
            (0.032, -0.201, -0.209),
            (0.027, -0.231, -0.213),
            (0.002, -0.241, -0.213),
        ],
        t,
    )
    return head + V(
        (
            fill * sin(tau * v) + 0.004 * sin(t * 8),
            y - 0.421 * fill * cos(tau * v) + 0.004 * exp(-((sin(tau * v) * 9) ** 2)),
            z,
        )
    )


grid(43, 32, lambda t, v: (tongue(t, v), w, (v, t)), flesh, True)
tube(lambda t: tongue(0.241 + 0.713 * t, 0), 0.0016, w, silk, 29, 4)
for s in sides:
    for j in range(11):
        q = 0.341 + j * 0.048
        tube(
            lambda t: tongue(q - 0.047 * t, s * (0.019 + 0.142 * t)) + 0.0016 * F,
            0.0017,
            w,
            glaze,
            9,
            4,
        )
h.finish("Exact-Word Adept • Reserved Word")
counts = dict(Idle=132, Move=46, Attack=93, Hit=31, Victory=116, Yield=94)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 93, b / 93, c / 93, d / 93)

    step = float(name == "Move")
    inhale = cue(0, 22, 29, 42)
    part = cue(19, 37, 57, 83)
    speak = cue(30, 46, 48, 66)
    ring = cue(48, 59, 61, 88)
    hit = beat("Hit", 0, 0.183, 0.228, 0.694)
    back = beat("Hit", 0.219, 0.596, 0.62, 1)
    salute = beat("Victory", 0.071, 0.329, 0.631, 0.916)
    prayer = beat("Victory", 0.223, 0.478, 0.619, 0.921)
    kneel = beat("Yield", 0.057, 0.884)
    bow = beat("Yield", 0.259, 0.957)
    wind = sin(p)
    offset = V(
        (
            0.014 * wind
            + 0.042 * step * cos(p)
            - 0.058 * inhale
            + 0.034 * speak
            - 0.081 * hit
            + 0.041 * kneel,
            -0.017 * wind
            - 0.089 * step
            + 0.094 * inhale
            - 0.161 * speak
            + 0.132 * hit
            + 0.038 * bow,
            -0.017
            - 0.014 * wind
            - 0.047 * step
            - 0.022 * step * cos(p * 2)
            - 0.014 * inhale
            - 0.082 * speak
            - 0.086 * hit
            - 0.124 * kneel
            - 0.026 * salute,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        target = b + step * (
            0.192 * F * cos(phase) + 0.089 * Z * max(0, sin(phase)) ** 2
        )
        top, bottom, shift = solve(a, k, b, a + offset, target, F + 0.366 * s * X)
        key(f"Thigh.{s}", top, shift)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    for i in (-1, 0, 1):
        key(
            f"Tablet.{i}",
            Q(
                X,
                0.047 * sin(p + i)
                + 0.127 * step * cos(p + 0.67 * i)
                - 0.139 * inhale
                - 0.436 * speak
                + 0.213 * ring
                + 0.289 * hit
                - 0.163 * back
                - 0.28 * kneel,
            )
            @ Q(Y, 0.073 * wind - 0.116 * i * speak + 0.108 * hit)
            @ Q(Z, 0.082 * cos(p * 2 + i) + 0.217 * part * i - 0.118 * hit),
        )
    turn = Q(
        Z,
        0.061 * wind
        + 0.113 * step * cos(p)
        + 0.128 * inhale
        - 0.119 * speak
        + 0.162 * salute
        - 0.296 * hit,
    ) @ Q(
        X,
        0.027 * wind
        + 0.126 * step
        - 0.096 * inhale
        + 0.214 * speak
        - 0.217 * hit
        + 0.183 * back
        + 0.294 * bow,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(Y, -0.068 + 0.087 * wind - 0.134 * inhale + 0.234 * hit - 0.081 * bow)
        @ Q(Z, 0.04 - 0.071 * wind - 0.231 * salute + 0.152 * hit)
        @ Q(
            X,
            -0.063
            + 0.036 * sin(2 * p)
            - 0.212 * inhale
            - 0.115 * speak
            + 0.231 * ring
            + 0.196 * bow
            + 0.192 * prayer,
        ),
    )
    key(
        "Word",
        Q(
            X,
            0.092 * wind
            + 0.113 * step
            - 0.193 * inhale
            - 1.107 * speak
            + 0.241 * ring
            + 0.543 * hit
            + 0.219 * bow,
        ),
        0.061 * F * speak,
    )
    for s, (a, k, b) in arms.items():
        start = chest + turn @ (a - chest)
        key(
            f"Veil.{s}",
            Q(
                Y,
                -s
                * (
                    0.048 * sin(2 * p)
                    + 0.418 * part
                    + 0.188 * hit
                    + 0.217 * salute
                    + 0.171 * bow
                ),
            )
            @ Q(X, 0.061 * wind + 0.231 * step + 0.372 * speak),
        )
        move = V(
            (
                s
                * (
                    0.016 * wind
                    - 0.211 * inhale
                    - 0.193 * speak
                    + 0.186 * ring
                    - 0.227 * salute
                    - 0.198 * prayer
                    - 0.139 * bow
                )
                + 0.091 * hit,
                -0.176 * s * step * cos(p)
                - 0.304 * inhale
                - 0.581 * speak
                - 0.193 * ring
                - 0.394 * salute
                + 0.169 * hit
                - 0.141 * bow,
                0.027 * wind
                + 0.034 * step
                + 0.534 * inhale
                + 0.622 * speak
                + 0.463 * ring
                + 0.551 * salute
                + 0.098 * prayer
                + 0.113 * hit
                - 0.023 * kneel,
            )
        )
        orient = Q(
            Y,
            s
            * (
                0.082 * wind
                + 0.811 * inhale
                + 0.417 * salute
                + 0.413 * prayer
                - 0.246 * ring
            ),
        ) @ Q(
            X,
            -0.129 * s * step * cos(p)
            - 0.149 * wind
            - 1.713 * inhale
            - 1.442 * speak
            - 1.102 * ring
            - 1.979 * salute
            - 0.552 * hit
            - 0.449 * bow,
        )
        target = b + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (b - k).length + 0.004
        )
        top, bottom, shift = solve(
            a, k, b, start, target, s * 0.612 * X + 0.511 * Y - Z
        )
        key(f"Arm.{s}", turn.inverted() @ top, turn.inverted() @ shift)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", orient, target - b)


bake(rig, tuple(counts.values()), pose)
