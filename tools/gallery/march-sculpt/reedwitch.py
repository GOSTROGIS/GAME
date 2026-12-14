"""Reed Witch • Stacking Silence. Blender 4.3 -- reed_witch/model.glb."""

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
rng = random.Random(11603)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new("Reed Witch", bpy.data.armatures.new("Dunmire"))
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = V((-0.087, 0.03, 1.334))
chest = V((-0.143, 0.051, 1.584))
head = V((-0.127, -0.117, 2.311))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.207 * Z, "Chest")
joint("Mantle", chest, chest + 0.273 * Y, "Chest")
legs = {}
arms = {}
for s in sides:
    a = root + X * 0.138 * s
    k = V((0.341, -0.319, 0.806)) if s > 0 else V((-0.243, -0.099, 0.618))
    b = V((0.239, -0.121, 0.216)) if s > 0 else V((-0.392, 0.207, 0.216))
    legs[s] = (a, k, b)
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b - 0.243 * Y, f"Shin.{s}")
    joint(f"Skirt.{s}", a, a - 0.312 * Z, "Root")
    a = V((-0.242 + s * 0.146, -0.047 * s, 1.973 - 0.064 * s))
    k = V((-0.047, -0.368, 1.686)) if s > 0 else V((-0.596, 0.134, 1.551))
    b = V((0.263, -0.523, 1.624)) if s > 0 else V((-0.541, -0.069, 1.248))
    arms[s] = (a, k, b)
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.12 * F, "Root")
joint("Weights", arms[-1][2], arms[-1][2] - 0.217 * Z, "Hand.-1")
R = V((0.921, -0.389, 0)).normalized()
A = R.cross(Z)
center = arms[1][2] + 0.503 * R
joint("Choir", center, center + 0.296 * Z, "Hand.1")
joint("Nave", center, center + 0.224 * Z, "Choir")
joint("Loft", center, center + 0.161 * Z, "Nave")
joint("Clapper", center, center - 0.123 * Z, "Loft")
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
                np.array([0.119, 0.106, 0.041])
                if rough > 0.7
                else np.array([0.36, 0.218, 0.11])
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


h.front = stalk = patina("Hollow straw", (0.31, 0.192, 0.091), 0.622, 0, 0.474)
pith = patina("Bleached cores", (0.438, 0.297, 0.169), 0.549, 0, 0.49)
binding = patina("Twisted sedge", (0.115, 0.073, 0.029), 0.724, 0, 0.561)
pitch = patina("Waterlogged roots", (0.058, 0.039, 0.017), 0.642, 0, 0.276)
mud = patina("Mire stain", (0.046, 0.043, 0.017), 0.802, 0, 0.61)
leaf = patina("Drowned rushes", (0.048, 0.056, 0.047), 0.734, 0, 0.614)
gilt = patina("Old choir brass", (0.237, 0.153, 0.072), 0.391, 0.664, 0.374)
iron = patina("Sunken bell", (0.041, 0.047, 0.048), 0.334, 0.694, 0.118)
shade = patina("Choir loft", (0.009, 0.007, 0.005), 0.715)
pearl = patina("Mother of pearl", (0.346, 0.318, 0.232), 0.284, 0.171, 0.291)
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


# Reed bundles vary in hue, turn gently at the joints and are bound
# with crossed whipcord. Individual stalks extend beyond each binding.
def bind(p, x, y, w, r=0.0042):
    axis = x.cross(y).normalized()
    for s in sides:
        tube(
            lambda t: p
            + cos(tau * t) * x
            + sin(tau * t) * y
            + axis
            * (s * r * 1.131 + 0.004 * sin(3 * tau * t) + s * r * sin(15 * tau * t)),
            r,
            w,
            binding,
            53,
            5,
        )
    ring(p, x, y, 0.0022, w, pith, 32, 4)


def sheaf(a, b, r, q, w, count=10, knots=(0.124, 0.851)):
    z = (b - a).normalized()
    x = z.orthogonal().normalized()
    y = z.cross(x)
    post(a, b, r * 0.793, w, pitch, 13, q * 0.775)
    for j in range(count):
        ang = j * tau / count
        dx = rf(-0.016, 0.018)

        def stem(t):
            theta = ang + 0.174 * t + 0.038 * cos(t * 14 + j)
            return (
                a.lerp(b, t)
                + (x * cos(theta) + y * sin(theta))
                * (0.798 * (r + (q - r) * t) + 0.003 * sin(8 * t + j))
                + dx * z * (t - 0.3)
            )

        tube(
            stem,
            lambda t: (r * (1 - t) + q * t) * 2.92 / count,
            w,
            rng.choice([stalk, pith, stalk, binding]),
            9,
            7,
        )
        if j % 3 == 0:
            v = stem(0.879)
            arc(
                [
                    v,
                    v + 0.043 * z,
                    v + 0.081 * z + 0.024 * cos(ang) * x + 0.024 * sin(ang) * y,
                ],
                lambda t: 0.005 * (1 - 0.93 * t),
                w,
                binding,
                6,
                4,
            )
    for t in knots:
        radius = (r * (1 - t) + q * t) * 1.095
        bind(a.lerp(b, t), radius * x, radius * y, w)


for s in sides:
    a, k, b = legs[s]
    thigh = group(f"Thigh.{s}")
    shin = group(f"Shin.{s}")
    foot = group(f"Foot.{s}")
    sheaf(a, k, 0.089, 0.068, thigh, 15, (0.163, 0.844, 0.901))
    oval(k, 0.073 * X, 0.074 * Y, 0.076 * Z, pitch, shin)
    sheaf(k, b, 0.061, 0.049, shin, 12, (0.126, 0.164, 0.761, 0.891))
    for j in range(7):
        angle = -1.19 + 2.348 * j / 6 + 0.452 * s
        d = V((sin(angle), -cos(angle), 0))
        if j == 6:
            d = V((0.237 * s, 0.971, 0))
        first = b + 0.039 * d + 0.043 * Z
        last = b + d * rf(0.131, 0.274) - 0.201 * Z
        knee = first.lerp(last, 0.71) + 0.036 * F - 0.026 * d
        arc([first, knee, last], lambda t: 0.019 - 0.006 * t, foot, stalk, 11, 8)
        post(last - 0.016 * d, last + 0.012 * d, 0.0145, foot, pith, 9)
        ring(last, d.cross(Z) * 0.01, Z * 0.01, 0.003, foot, pitch, 8)
    bind(b, 0.053 * X, 0.053 * Y, foot)
    a, k, b = arms[s]
    upper = group(f"Arm.{s}")
    lower = group(f"Forearm.{s}")
    sheaf(a, k, 0.075, 0.054, upper, 11, (0.189, 0.797, 0.891))
    oval(k, 0.048 * X, 0.055 * Y, 0.052 * Z, pitch, lower)
    sheaf(k, b, 0.052, 0.039, lower, 10, (0.158, 0.583, 0.894))
    w = group(f"Hand.{s}")
    d = R if s > 0 else -Z
    u = Z if s > 0 else X
    v = A if s > 0 else F
    sheaf(b, b + 0.083 * d, 0.04, 0.048, w, 8, (0.136,))
    for i in range(5):
        q = b + 0.057 * d + (0.015 * i - 0.024) * u
        if i == 4:
            pts = [
                q,
                q - 0.014 * d + 0.041 * u + 0.013 * v,
                q + 0.036 * d + 0.035 * u + 0.013 * v,
                q + 0.079 * d - 0.018 * u + 0.023 * v,
            ]
        elif s > 0:
            pts = [
                q,
                q + 0.061 * d + 0.022 * v,
                q + 0.086 * d + 0.033 * v,
                q + 0.094 * d - 0.019 * v,
                q + 0.063 * d - 0.032 * v,
            ]
        else:
            pts = [
                q,
                q + 0.087 * d + 0.019 * (i - 2) * u,
                q + d * (0.147 - 0.012 * abs(i - 1)) + 0.026 * (i - 2) * u - 0.026 * v,
                q + d * (0.158 - 0.013 * abs(i - 1)) + 0.029 * (i - 2) * u - 0.061 * v,
            ]
        for start, end in zip(pts, pts[1:]):
            post(start, end, 0.011, w, stalk, 7, 0.009)
            bead(start, 0.012, w, binding)


# Curving back and two full skirts of wet rushes. A central ridge
# and clipped-out steps at either edge break up the individual leaves.
def leaf_blade(points, side, width, w, m, k=12, vein=True):
    phase = rf(0, tau)
    side = side.normalized()
    d = (points[-1] - points[0]).normalized()
    normal = d.cross(side)

    def tip(t, v):
        x = 2 * v - 1
        envelope = (0.501 + 0.471 * sin(t * pi) - 0.471 * t * t) * width
        jag = 1 - 0.139 * abs(x) * sin(t * 43 + phase) - 0.193 * abs(x) * sin(t * 27)
        edge = normal * (x * x - 0.422 + 0.157 * cos(t * 41 + phase)) * envelope * 0.411
        return path(points, t) + side * x * envelope * jag + edge

    grid(k, 4, lambda t, v: (tip(t, v), w(t) if callable(w) else w, (v, t)), m)
    if vein:
        tube(
            lambda t: tip(t, 0.5),
            lambda t: 0.00397 * (1 - 0.938 * t),
            w,
            binding if m in [mud, leaf] else pith,
            k,
            4,
        )


def trunk(t):
    return path(
        [
            root - 0.045 * Z,
            chest - 0.11 * Z,
            chest,
            V((-0.176, 0.032, 1.822)),
            V((-0.244, 0, 2.075)),
        ],
        t,
    )


def coat(t):
    return mix("Root", "Chest", ease((t - 0.142) * 2.748))


def bulk(t, v):
    r = profile([(0.173,), (0.142,), (0.117,), (0.156,), (0.119,)], t)[0]
    return trunk(t) + r * (1.159 * cos(v * tau) * X + sin(v * tau) * Y)


grid(29, 44, lambda t, v: (bulk(t, v), coat(t), (v, t)), pitch)
for j in range(24):
    tube(
        lambda t: bulk(t * 0.902, j / 24 + 0.082 * t + 0.012 * sin(11 * t + j)),
        0.019,
        coat,
        stalk if j % 4 else pitch,
        18,
        6,
    )
for t in [0.178, 0.269, 0.529, 0.823, 0.919]:
    bind(
        trunk(t),
        bulk(t, 0) - trunk(t) + 0.021 * X,
        bulk(t, 0.25) - trunk(t) + 0.021 * Y,
        coat(t),
        0.007,
    )
for j in range(3):
    tube(
        lambda v: bulk(0.459 + 0.386 * v + 0.022 * j, v) * 1
        + 0.024 * (X * cos(tau * v) + Y * sin(tau * v)),
        0.008,
        body,
        binding,
        30,
        5,
    )
for row in range(3):
    for j in range(28):
        angle = tau * (j + rf(-0.42, 0.42)) / 28
        direction = Y * cos(angle) + X * sin(angle)
        s = 1 if direction.x > 0 else -1
        side = Z.cross(direction)
        if row == 0:
            # Break at each front knee. The back reaches almost to the ankle.
            p = trunk(0.31) + direction * 0.119
            z = rf(0.792, 1.218) + min(direction.y, 0) * 0.381
            points = [
                p,
                p + direction * 0.118 - Z * 0.226,
                p + direction * 0.178 - Z * 0.541,
                p + direction * 0.209 - Z * z + 0.082 * side * sin(angle * 3),
            ]

            def w(t):
                return mix("Root", f"Skirt.{s}", ease(t / 0.681))

        else:
            p = trunk(0.94) + direction * 0.07
            z = rf(0.317, 0.619) + 0.196 * (row - 1) + 0.191 * direction.y
            points = [
                p,
                p + direction * 0.143 + 0.066 * s * X - 0.066 * Z,
                p + direction * 0.189 + 0.108 * s * X - 0.401 * z * Z,
                p + direction * 0.264 + 0.119 * s * X - z * Z,
            ]

            def w(t):
                return mix("Chest", "Mantle", ease(t / 0.916))

        leaf_blade(
            points,
            side + direction * rf(-0.767, 0.851),
            rf(0.037, 0.084),
            w,
            rng.choice([leaf, mud, leaf, pitch]),
            14,
        )
        if j % 2 == 0:
            leaf_blade(
                [p + 0.042 * direction for p in points],
                side + 0.89 * direction,
                0.034,
                w,
                binding,
                12,
                False,
            )


# Shepherd's crook neck and split mask. The very dark eye cavity
# is cut into the silhouette by two banks of tapering vertical rushes.
def crook(t):
    return path(
        [
            V((-0.247, 0.011, 1.981)),
            V((-0.276, -0.013, 2.163)),
            V((-0.229, -0.043, 2.318)),
            head + 0.081 * Z,
            V((0.024, -0.212, 2.364)),
            V((0.097, -0.237, 2.226)),
            V((0.109, -0.241, 2.039)),
            V((0.091, -0.246, 1.867)),
        ],
        t,
    )


def neck(t):
    return mix("Chest", "Head", ease((t - 0.299) * 5.884))


def brow(t):
    return profile(
        [
            (0.082,),
            (0.061,),
            (0.059,),
            (0.086,),
            (0.108,),
            (0.102,),
            (0.067,),
            (0.006,),
        ],
        t,
    )[0]


def face(t, v):
    along = (crook(t + 0.0001) - crook(t - 0.0001)).normalized()
    x = (along.cross(Y)).normalized()
    y = along.cross(x)
    return crook(t) + brow(t) * (x * cos(tau * v) + y * sin(tau * v))


tube(crook, lambda t: brow(t) * 0.902, neck, shade, 41, 21)
for j in range(22):
    gap = (j - 16.6) / 22

    def edge(t):
        return face(
            t,
            j / 22
            + 0.016 * sin(t * 13 + j * 0.1)
            + 0.073 * sin(15 * t) * exp(-((gap / 0.081) ** 2)),
        )

    tube(
        edge, lambda t: brow(t) * 0.153, neck, rng.choice([stalk, pith, binding]), 39, 7
    )
    if abs(gap) > 0.075:
        leaf_blade(
            [edge(t) for t in [0.363, 0.492, 0.591, 0.728, 0.883, 1]],
            V((0.119, 1, 0.13)) if j % 3 else V((1, 0.71, 0)),
            0.039,
            mask,
            stalk if j % 5 else binding,
            19,
        )
for j in range(24):
    t = rf(0.304, 0.911)
    a = face(t, rf(0, 1))
    d = V((rf(-0.057, 0.113), rf(-0.057, 0.144), rf(-0.061, 0.095)))
    arc(
        [a, a + d * 0.511 + 0.019 * Z, a + d],
        lambda u: 0.004 * (1 - 0.928 * u),
        neck(t),
        stalk,
        7,
        4,
    )
for t in [0.067, 0.164, 0.263, 0.322, 0.384]:
    c = crook(t)
    bind(c, (face(t, 0) - c) * 1.168, (face(t, 0.25) - c) * 1.142, neck(t), 0.0067)


# The missing patch of braid creates a single deep listening slit.
def slit(t, v):
    p = V((0.079 + 0.035 * t, -0.386 + 0.034 * t, 2.294 - 0.234 * t))
    x = (v - 0.5) * 2
    return (
        p
        + 0.032 * x * (sin(pi * t) ** 0.68) * X
        + 0.008 * x * x * Y
        + 0.006 * sin(t * 13) * X
    )


grid(21, 13, lambda t, v: (slit(t, v), mask, (v, t)), shade, True)
for s in sides:
    for i in range(5):

        def listening(t):
            return (
                slit(t, 0.5 + 0.481 * s)
                + s * 0.009 * i * X
                + (0.001 + 0.001 * i) * F
                + 0.003 * X * cos(t * 31 + i)
            )

        arc(
            [
                crook(0.429) + 0.095 * Z + 0.076 * F,
                listening(0.034),
                listening(0.283),
                listening(0.559),
                listening(0.851),
                listening(1),
                crook(0.976) + 0.018 * F,
            ],
            lambda t: (0.009 - 0.00074 * i) * (1 - 0.61 * t),
            mask,
            stalk if i % 3 else binding,
            23,
            6,
        )
for i in range(34):
    t = rf(0.332, 0.789)
    v = rf(0, 1)
    if t > 0.497 and abs(v - 0.75) < 0.111:
        continue
    p = face(t, v)
    a = face(t + 0.072, v)
    direction = (a - p).normalized()
    d = (p - crook(t)).normalized()
    tip = a + direction * rf(0.011, 0.126) + d * rf(0.037, 0.082) + 0.019 * X
    leaf_blade(
        [p, p.lerp(a, 0.7) + d * 0.032, tip],
        d.cross(direction),
        rf(0.009, 0.023),
        neck(t),
        rng.choice([stalk, pitch, binding]),
        8,
    )
for j in range(4):
    t = 0.421 + 0.009 * j
    arc(
        [
            face(t, i / 12) * 1.0 + 0.016 * (face(t, i / 12) - crook(t)).normalized()
            for i in range(13)
        ],
        0.0047,
        mask,
        pitch if j % 2 else binding,
        34,
    )
bind(trunk(0.945), X * 0.166, Y * 0.134, body, 0.008)
for s in sides:
    w = group(f"Shin.{s}")
    p = legs[s][1]
    bind(p, 0.075 * X, 0.077 * Y, w)
    for i in range(8):
        d = Q(Y, tau * i / 8) @ X
        arc(
            [p + 0.069 * F, p + 0.068 * F + 0.049 * d, p + 0.039 * F + 0.071 * d],
            0.006,
            w,
            stalk,
            6,
        )


# A hollow choir bead hangs by a strand of metal shavings. The outer
# rim stays clamped in the right hand while the inner rims precess.
def knot(a, b, w, k=6):
    arc([a, b], 0.0036, w, pitch, 5, 5)
    for i in range(k):
        bead(a.lerp(b, (i + 0.5) / k), 0.007, w, gilt if i % 3 else iron)


for j, n in enumerate(["Choir", "Nave", "Loft"]):
    w = group(n)
    r = 0.364 - j * 0.119
    q = 0.018 - 0.003 * j
    ring(center, r * R, r * Z, q * 0.797, w, pitch, 54, 7)
    for i in range(7):

        def curve(t):
            theta = tau * t
            u = tau * i / 7 + theta * 0.992
            return (
                center
                + (R * cos(theta) + Z * sin(theta)) * (r + q * 0.762 * cos(u))
                + A * q * 0.829 * sin(u)
            )

        tube(curve, q * 0.414, w, pith if i % 3 else stalk, 62, 6)
    counts = [16, 12, 8]
    for i in range(counts[j]):
        t = tau * i / counts[j]
        d = R * cos(t) + Z * sin(t)
        p = center + d * r
        bind(p, d * q * 1.356, A * q * 1.356, w, 0.0034)
        bead(p + 1.432 * q * A, 0.0052, w, gilt)
    for s in sides:
        knot(center + r * Z * s, center + (r - 0.118) * Z * s, w, 8)
    if j == 0:
        for i in range(7):
            theta = 4.61 + 0.067 * (i - 3)
            p = center + r * (R * cos(theta) + Z * sin(theta))
            arc(
                [p, p - 0.086 * Z, p - Z * rf(0.116, 0.247) + 0.016 * A],
                lambda t: 0.004 * (1 - 0.939 * t),
                w,
                pitch,
                8,
                4,
            )
post(center - 0.463 * R, center - 0.119 * R, 0.016, group("Choir"), binding, 11)
w = group("Clapper")
oval(center, 0.059 * R, 0.057 * A, 0.082 * Z, iron, w, 26, 14)
for z in [-0.029, 0.011, 0.032]:
    ring(center + z * Z, 0.054 * R, 0.055 * A, 0.004, w, gilt, 19)
for i in range(5):
    theta = tau * i / 5
    ring(
        center,
        0.06 * (R * cos(theta) + A * sin(theta)),
        0.081 * Z,
        0.0022,
        w,
        iron,
        25,
        4,
    )
bead(center + 0.057 * A, 0.011, w, pearl)


# Small pilgrim badges and scraps of choral metal hang in the mantle.
def badge(p, n, w):
    q = p - n * Z
    knot(p, q, w, 10)
    for i in range(3):
        c = p.lerp(q, 0.781 - i * 0.141)
        oval(c, 0.017 * X, 0.016 * Y, 0.024 * Z, iron if i % 2 else gilt, w, 9, 6)
    oval(q, 0.043 * X, 0.023 * Y, 0.054 * Z, gilt, w, 15, 9)
    ring(q + 0.012 * F, 0.041 * X, 0.054 * Z, 0.004, w, gilt, 19)
    for j in range(8):
        t = tau * j / 8
        arc(
            [q - 0.026 * Y, q + 0.017 * F + 0.039 * cos(t) * X + 0.047 * sin(t) * Z],
            0.0027,
            w,
            gilt,
            5,
            4,
        )
    bead(q + 0.027 * F, 0.009, w, pearl)
    arc(
        [q, q - 0.073 * Z, q - 0.123 * Z + 0.02 * Y],
        lambda t: 0.011 * (1 - 0.951 * t),
        w,
        gilt,
        7,
        5,
    )


for i in range(7):
    t = tau * i / 7 - 0.319
    badge(
        trunk(0.87) + 0.224 * (X * cos(t) + Y * sin(t)) - 0.038 * Z,
        rf(0.213, 0.504),
        group("Mantle"),
    )
for s in sides:
    badge(arms[-1][2] + 0.053 * s * X, 0.271 + 0.061 * s, group("Weights"))
h.finish("Reed Witch • Stacking Silence")
counts = dict(Idle=116, Move=44, Attack=96, Hit=32, Victory=119, Yield=93)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 96, b / 96, c / 96, d / 96)

    step = float(name == "Move")
    lift = cue(0, 14, 18, 31)
    spiral = cue(12, 26, 53, 71)
    push = cue(34, 61, 65, 91)
    recoil = cue(64, 77, 79, 96)
    hit = beat("Hit", 0, 0.193, 0.236, 0.697)
    back = beat("Hit", 0.274, 0.661, 0.683, 1)
    salute = beat("Victory", 0.019, 0.329, 0.654, 0.968)
    sing = beat("Victory", 0.182, 0.473, 0.533, 0.832)
    kneel = beat("Yield", 0.042, 0.849)
    bow = beat("Yield", 0.253, 0.968)
    wind = sin(p)
    offset = V(
        (
            0.029 * wind
            + 0.061 * step * cos(p)
            - 0.066 * lift
            - 0.078 * spiral
            + 0.113 * push
            - 0.127 * hit
            - 0.096 * kneel,
            -0.021 * wind
            - 0.121 * step
            + 0.119 * lift
            - 0.137 * spiral
            - 0.248 * push
            + 0.098 * recoil
            + 0.151 * hit
            - 0.061 * bow,
            -0.032
            - 0.027 * wind
            - 0.074 * step
            - 0.042 * step * cos(p * 2)
            - 0.082 * lift
            - 0.063 * spiral
            - 0.141 * push
            - 0.094 * hit
            - 0.238 * kneel
            - 0.041 * salute,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        target = b + step * (
            0.211 * F * cos(phase) + 0.142 * Z * max(0, sin(phase)) ** 2
        )
        top, bottom, shift = solve(a, k, b, a + offset, target, F + 0.456 * s * X)
        key(f"Thigh.{s}", top, shift)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
        key(
            f"Skirt.{s}",
            Q(
                X,
                0.131 * step
                + 0.091 * wind
                + 0.204 * spiral
                - 0.159 * hit
                + 0.382 * bow,
            )
            @ Q(Y, -0.073 * s - 0.089 * step * s * cos(p) - 0.198 * s * kneel),
        )
    turn = Q(
        Z,
        0.074 * wind
        + 0.166 * step * cos(p)
        + 0.354 * lift
        - 0.319 * spiral
        - 0.434 * push
        + 0.217 * salute
        - 0.391 * hit,
    ) @ Q(
        X,
        0.046 * wind
        + 0.117 * step
        - 0.156 * lift
        + 0.163 * spiral
        + 0.219 * push
        - 0.326 * hit
        + 0.218 * back
        + 0.445 * bow,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(Y, -0.138 + 0.127 * wind - 0.246 * lift + 0.292 * hit - 0.147 * bow)
        @ Q(Z, 0.213 - 0.119 * wind - 0.241 * lift + 0.41 * push - 0.55 * sing)
        @ Q(
            X, -0.079 + 0.054 * sin(2 * p) - 0.246 * push + 0.212 * bow - 0.339 * salute
        ),
    )
    key(
        "Mantle",
        Q(X, 0.062 * wind + 0.133 * step - 0.176 * hit + 0.213 * spiral + 0.166 * push)
        @ Q(Z, 0.046 * wind - 0.187 * spiral),
    )
    for s, (a, k, b) in arms.items():
        start = chest + turn @ (a - chest)
        if s > 0:
            move = V(
                (
                    -0.024 * wind
                    + 0.077 * lift
                    - 0.237 * spiral
                    - 0.361 * push
                    + 0.068 * recoil
                    - 0.106 * bow,
                    0.103 * step * cos(p)
                    + 0.118 * lift
                    - 0.228 * spiral
                    - 0.371 * push
                    + 0.15 * hit
                    - 0.163 * salute,
                    0.037 * wind
                    + 0.051 * step
                    + 0.369 * lift
                    + 0.196 * spiral
                    + 0.068 * push
                    + 0.046 * hit
                    + 0.526 * salute
                    - 0.249 * bow,
                )
            )
            orient = (
                Q(
                    Z,
                    0.088 * wind
                    + 0.258 * lift
                    - 0.211 * spiral
                    + 0.128 * push
                    - 0.218 * salute
                    + 0.158 * hit,
                )
                @ Q(
                    X,
                    0.083 * wind
                    - 0.139 * step
                    - 0.395 * lift
                    + 0.076 * push
                    + 0.21 * bow,
                )
                @ Q(A, 0.039 * wind + 0.211 * salute - 0.291 * bow)
            )
        else:
            move = V(
                (
                    0.046 * wind
                    - 0.269 * lift
                    + 0.318 * spiral
                    - 0.196 * push
                    + 0.227 * hit
                    + 0.143 * sing
                    + 0.071 * kneel,
                    -0.196 * step * cos(p)
                    - 0.031 * lift
                    - 0.633 * spiral
                    + 0.34 * push
                    - 0.241 * hit
                    - 0.382 * salute
                    - 0.356 * bow,
                    0.023 * wind
                    + 0.047 * step
                    + 0.376 * lift
                    + 0.593 * spiral
                    + 0.029 * push
                    + 0.244 * recoil
                    + 0.261 * hit
                    + 0.886 * salute
                    - 0.124 * bow,
                )
            )
            orient = Q(
                X,
                0.064 * wind
                - 0.317 * lift
                - 1.132 * spiral
                + 0.231 * push
                - 0.984 * salute
                + 0.209 * hit,
            ) @ Q(Y, 0.047 * wind - 0.434 * spiral + 0.424 * push - 0.421 * salute)
        target = b + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (b - k).length + 0.004
        )
        top, bottom, shift = solve(
            a, k, b, start, target, s * 0.681 * X + 0.346 * Y - Z
        )
        key(f"Arm.{s}", turn.inverted() @ top, turn.inverted() @ shift)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", orient, target - b)
        if s < 0:
            key(
                "Weights",
                orient.inverted()
                @ Q(
                    X,
                    0.107 * wind
                    + 0.179 * step
                    + 0.481 * spiral
                    - 0.252 * hit
                    + 0.44 * sing
                    + 0.319 * bow,
                ),
            )
    key("Choir")
    for i, n in enumerate(["Nave", "Loft"]):
        start = 10 + i * 16
        spin = beat("Attack", start / 96, (start + 19) / 96)
        exalt = beat("Victory", (0.158 + 0.099 * i), 0.663 + 0.168 * i)
        key(
            n,
            Q(
                Z,
                (-1) ** i
                * (
                    tau * (spin + exalt)
                    + 0.198 * sin(p * (i + 1))
                    + 0.214 * step
                    - 0.622 * hit
                    + 0.717 * bow
                ),
            ),
        )
    key(
        "Clapper",
        Q(
            X,
            0.139 * wind
            + 0.13 * step
            + 0.716 * push
            - 0.224 * recoil
            + 0.316 * hit
            + 0.518 * sing,
        ),
    )


bake(rig, tuple(counts.values()), pose)
