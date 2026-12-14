"""Bannerless Scout • Unnoticed Pass. Blender 4.3 -- bannerless_scout/model.glb."""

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
rng = random.Random(26301)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Bannerless Scout", bpy.data.armatures.new("Graven March")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = V((0.017, 0.03, 1.431))
chest = V((0.029, 0.032, 1.664))
head = V((-0.089, -0.051, 2.479))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.206 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    a = V((0.207 * s, 0, 1.412))
    k = V((s * 0.291, -0.087 + 0.095 * s, 0.791))
    b = V((s * 0.339, 0.07 + 0.207 * s, 0.136))
    legs[s] = (a, k, b)
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b - 0.232 * Y, f"Shin.{s}")
    a = V((s * 0.244, -0.006, 2.169 + 0.045 * s))
    k = V((s * 0.449, -0.036 - 0.161 * s, 1.763))
    b = V((0.519, -0.462, 1.327)) if s > 0 else V((-0.521, -0.298, 1.423))
    arms[s] = (a, k, b)
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.12 * F, "Root")
staff = arms[-1][2] + 0.061 * F - 0.067 * Z
axis = V((-0.319, 0.037, 0.9469)).normalized()
buckler = arms[1][2] + V((0.056, -0.133, 0.042))
pivot = V((0.174, 0.227, 1.746))
joint("Pin", staff, staff + 0.22 * axis, "Hand.-1")
joint("Kite", buckler, buckler + 0.226 * Z, "Hand.1")
joint("Standard", pivot, pivot + 0.674 * Z, "Chest")
joint("Streamer", V((0.279, 0.344, 2.706)), V((0.591, 0.487, 2.169)), "Standard")
joint("Wake", V((0.536, 0.493, 2.349)), V((0.691, 0.553, 2.054)), "Streamer")
joint("Pendant", V((0.099, -0.061, 1.537)), V((0.103, -0.016, 0.949)), "Root")
for i in range(3):
    p = V((-0.141, -0.066, 1.768))
    joint(f"Ash.{i}", p, p + 0.192 * Z, "Chest")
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
                np.array([0.169, 0.069, 0.035])
                if rough > 0.7
                else np.array([0.262, 0.121, 0.068])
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


h.front = iron = patina(
    "Mottled wrought iron", (0.059, 0.051, 0.048), 0.448, 0.697, 0.73
)
pewter = patina("Sanded pewter", (0.142, 0.133, 0.119), 0.348, 0.707, 0.401)
brass = patina("Tarnished studs", (0.279, 0.156, 0.074), 0.353, 0.634, 0.349)
steel = patina("Edge scratches", (0.411, 0.366, 0.307), 0.274, 0.709)
hide = patina("Bark-tanned leather", (0.077, 0.031, 0.018), 0.662, 0, 0.269)
pitch = patina("Undercoat", (0.012, 0.008, 0.006), 0.691)
bone = patina("Soot on ivory", (0.511, 0.402, 0.292), 0.601, 0, 0.237)
silk = patina("Faded standard", (0.071, 0.056, 0.042), 0.832, 0, 0.379)
ash = patina("Ash border", (0.307, 0.262, 0.226), 0.721, 0, 0.182, 0.067)
dust = patina("Loose ash", (0.488, 0.441, 0.391), 0.772, 0, 0.154, 0.163)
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


def stud(p, d, r, w, m=brass):
    post(p, p + d * r * 0.636, r, w, m, 6)
    bead(p + d * r * 0.69, r * 0.311, w, steel)


def flange(p, d, r, height, w, m=iron):
    a = d.orthogonal().normalized()
    b = d.cross(a)
    post(p, p + d * height, r, w, m, 30)
    for i in range(10):
        v = i * tau / 10
        stud(p + d * height + 0.835 * r * (a * cos(v) + b * sin(v)), d, r * 0.081, w)


# An individual riveted shell. Narrow lozenges inlaid with a second
# metal run diagonally across the surface. Worn lines stop at each rim.
def lattice(fn, w, rows, cols, thick=0.0026):
    for slope in sides:
        for j in range(cols):

            def curve(t):
                v = (j + t * rows * slope * 0.5) / cols
                return fn(t, v)

            tube(curve, thick, w, hide, rows * 6, 4)
    for i in range(rows + 1):
        for j in range(cols):
            p = fn(i / rows, (j + 0.5 * (i % 2)) / cols)
            bead(p, thick * 1.89, w, brass)


def shell(a, b, r, end, w, rows=3, n=6):
    z = (b - a).normalized()
    x = z.orthogonal().normalized()
    y = z.cross(x)

    def panel(t, v):
        ang = tau * v
        radial = x * cos(ang) + y * sin(ang)
        radius = r + (end - r) * t - 0.009 * sin(pi * t) + 0.0017 * cos(5 * ang + 2 * t)
        return a.lerp(b, t) + radius * radial + 0.013 * z * sin(ang * 2) * t

    grid(11, 39, lambda t, v: (panel(t, v), w, (v, t)), iron)
    lattice(panel, w, rows, n)
    for t in [0, 1]:
        tube(lambda v: panel(t, v), 0.007, w, hide, 27)
        tube(lambda v: panel(0.039 + 0.922 * t, v), 0.002, w, steel, 26, 4)
    for i in range(7):
        p = panel(rf(0.07, 0.849), rf(0, 1))
        arc([p, p + 0.015 * z, p + 0.027 * z], 0.0015, w, steel, 4, 4)


# A close helm canted down over the missing breast. No eye lights in
# the narrow black opening. The lower rim is open underneath.
def helm(t, v, d=0):
    a = tau * v
    r, z = profile(
        [
            (0.109, -0.138),
            (0.117, -0.089),
            (0.122, -0.012),
            (0.129, 0.068),
            (0.122, 0.108),
            (0.103, 0.138),
            (0.067, 0.161),
            (0.023, 0.169),
        ],
        t,
    )
    r += d + 0.0021 * cos(12 * a)
    return head + V((r * sin(a), -(r + 0.029) * cos(a), z - 0.022 * cos(a) * (1 - t)))


grid(36, 62, lambda t, v: (helm(t, v), mask, (v, t)), iron)
grid(16, 38, lambda t, v: (helm(t, v, -0.011), mask, (v, t)), pitch, True)
lattice(lambda t, v: helm(0.032 + 0.924 * t, v, 0.001), mask, 7, 8, 0.0024)
for t in [0, 0.062, 0.518, 0.55, 0.926]:
    tube(
        lambda v: helm(t, v, 0.004),
        0.0068 if t in (0, 0.518) else 0.0032,
        mask,
        pewter,
        43,
    )
for s in sides:

    def opening(t, v):
        return helm(0.389 + 0.096 * t, 0.019 * s + s * 0.167 * v, 0.006)

    grid(4, 21, lambda t, v: (opening(t, v), mask, (v, t)), pitch)
    for t in [0, 1]:
        tube(lambda v: opening(t, v), 0.004, mask, brass, 17)
    tube(lambda u: helm(u, 0.248 * s, 0.002), 0.008, mask, hide, 24)
    for i in range(6):
        bead(helm(0.16 * i, 0.248 * s, 0.009), 0.006, mask, brass)
post(head + 0.16 * Z, head + 0.181 * Z, 0.053, mask, pewter, 15, 0.021)
post(head - 0.127 * Z, head - 0.139 * Z, 0.093, mask, pitch, 19)
# One intact collarbone, one corroded strip of ribs, little iron
# effigies along the remnant of the spine.
arm = arms[1][0]
arc(
    [head - 0.095 * Z, head + 0.091 * X - 0.171 * Z, arm - 0.084 * X, arm],
    lambda t: 0.038 + 0.008 * sin(13 * t),
    body,
    bone,
    24,
    13,
)
arc(
    [
        head - 0.129 * Z,
        head + 0.021 * Y - 0.348 * Z,
        V((0.024, 0.041, 1.879)),
        V((0.064, 0.049, 1.763)),
        root,
    ],
    0.023,
    lambda t: mix("Chest", "Root", ease((t - 0.623) * 3)),
    pitch,
    34,
    10,
)
# The iron mourners hang in staggered ranks from a single plumb line.
anchor = V((0.032, 0.037, 2.217))
arc(
    [head - 0.109 * Z, anchor, V((0.03, 0.037, 1.697)), V((0.032, 0.037, 1.255))],
    0.006,
    lambda t: mix("Chest", "Root", ease((t - 0.457) * 4)),
    hide,
    36,
)
for i in range(9):
    z = 0.118 * i
    p = V((-0.026 + 0.081 * sin(13 * z), -0.057 - 0.024 * sin(6 * z), 2.174 - z))
    g = body if i < 5 else waist
    anchor = V((0.032, 0.037, p.z + 0.043))
    arc([anchor, p + 0.029 * Z, p], 0.0029, g, brass, 9, 4)
    ring(anchor, 0.012 * X, 0.012 * Y, 0.003, g, brass, 12, 4)
    bead(p, 0.013, g, pewter)
    post(p - 0.013 * Z, p - 0.05 * Z, 0.014, g, iron, 8, 0.011)
    for s in sides:
        arc(
            [
                p - 0.015 * Z,
                p - 0.026 * Z + 0.017 * s * X,
                p - 0.052 * Z + 0.019 * s * X,
            ],
            0.004,
            g,
            brass,
            6,
            4,
        )
        arc([p - 0.048 * Z, p - 0.081 * Z + 0.008 * s * X], 0.0049, g, pewter, 5, 4)


def remains(t):
    return path(
        [
            arm,
            arm - 0.074 * X - 0.023 * Z,
            V((0.157, 0.017, 1.999)),
            V((0.119, 0.028, 1.804)),
            V((0.111, 0.069, 1.612)),
            V((0.127, 0.009, 1.507)),
            legs[1][0],
        ],
        t,
    )


def back(t):
    return mix("Chest", "Root", ease((t - 0.489) * 3.124))


tube(remains, 0.032, back, iron, 39, 13)
for i in range(9):
    t = 0.076 + 0.102 * i
    p = remains(t)
    ring(p, 0.056 * X, 0.059 * Y, 0.006, back(t), brass, 16, 5)
    arc(
        [
            p + 0.041 * Y,
            p + 0.072 * X,
            p + 0.058 * X + 0.054 * F,
            p - 0.028 * X + 0.081 * F,
        ],
        lambda t: 0.011 * (1 - 0.473 * t),
        back(t),
        pewter,
        14,
    )
    stud(p - 0.028 * X + 0.082 * F, F, 0.007, back(t))
for j in [0, 1]:
    p = V((0.078, 0.021, 1.547))
    arc(
        [
            p,
            p - 0.174 * Z + 0.012 * j * X,
            p - 0.452 * Z + 0.042 * j * X,
            p - 0.578 * Z + 0.149 * j * X,
        ],
        lambda t: 0.013 * (1 - 0.924 * t),
        group("Pendant"),
        hide if j else brass,
        26,
    )
for s in sides:
    a, k, b = legs[s]
    thigh = group(f"Thigh.{s}")
    shin = group(f"Shin.{s}")
    foot = group(f"Foot.{s}")
    if s > 0:
        post(a, k, 0.043, thigh, bone, 19, 0.035)
        shell(a, a.lerp(k, 0.327), 0.087, 0.093, thigh, 3, 7)
    else:
        # Filaments outline a missing thigh instead of a solid limb.
        for j in range(7):
            d = 0.059 * (X * cos(tau * j / 7) + Y * sin(tau * j / 7))
            tube(
                lambda t: a.lerp(k, t)
                + d
                + 0.007 * X * sin(24 * t + j)
                + 0.006 * Y * cos(31 * t + j),
                0.0019,
                thigh,
                ash,
                26,
                4,
            )
    post(k, b, 0.046, shin, bone, 17, 0.034)
    shell(k + 0.079 * Z, k.lerp(b, 0.093), 0.072, 0.068, shin, 2, 6)
    shell(k.lerp(b, 0.627), k.lerp(b, 0.832), 0.063, 0.079, shin, 2, 6)
    for t, g, u, v in [(0.787, thigh, a, k), (0.286, shin, k, b), (0.888, shin, k, b)]:
        if g == thigh and s < 0:
            continue
        c = u.lerp(v, t)
        post(c - 0.021 * Z, c + 0.021 * Z, 0.056, g, hide, 12)
        ring(c + 0.058 * F, 0.019 * X, 0.024 * Z, 0.003, g, brass, 13)
    # Worn brass clasps and a pair of torn tail straps on each calf.
    for j, t in enumerate([0.127, 0.286, 0.606, 0.832]):
        c = k.lerp(b, t) + s * 0.061 * X
        ring(c, 0.024 * Y, 0.018 * Z, 0.004, shin, brass, 15)
        stud(c, s * X, 0.011, shin, pewter)

        def tongue(a, v):
            return (
                c
                + 0.014 * (v - 0.5) * Y
                + s * 0.011 * sin(a * 5) * X
                - a * (0.052 + j * 0.013) * Z
                + a * 0.083 * Y
            )

        grid(11, 4, lambda a, v: (tongue(a, v), shin, (v, a)), hide)
        for v in [0, 1]:
            tube(lambda a: tongue(a, v), 0.002, shin, hide, 10, 4)
    oval(b - 0.064 * Y - 0.049 * Z, 0.079 * X, 0.172 * Y, 0.081 * Z, iron, foot, 21, 13)
    oval(
        b - 0.071 * Y - 0.125 * Z, 0.078 * X, 0.179 * Y, 0.0109 * Z, hide, foot, 24, 11
    )
    for j in range(5):
        c = b - (j * 0.047 + 0.046) * Y - Z * (0.029 + 0.011 * j)
        post(c, c + 0.049 * F, 0.087 - 0.008 * j, foot, iron, 14, 0.078 - 0.011 * j)
        ring(
            c,
            X * (0.086 - 0.007 * j),
            Z * (0.083 - 0.01 * j),
            0.005,
            foot,
            brass,
            16,
            5,
        )
        for u in sides:
            stud(c + u * (0.087 - 0.007 * j) * X, u * X, 0.0065, foot)
    post(
        b - 0.263 * Y - 0.079 * Z,
        b - 0.327 * Y - 0.086 * Z,
        0.041,
        foot,
        iron,
        15,
        0.009,
    )
    a, k, b = arms[s]
    upper = group(f"Arm.{s}")
    lower = group(f"Forearm.{s}")
    if s > 0:
        post(a, k, 0.047, upper, bone, 18, 0.043)
        shell(a + 0.054 * Z, a.lerp(k, 0.228), 0.108, 0.111, upper, 3, 8)
        oval(a, 0.106 * X, 0.122 * Y, 0.111 * Z, iron, upper)
        ring(a, 0.103 * X, 0.12 * Y, 0.007, upper, brass)
    else:
        for j in range(6):
            d = 0.047 * (X * sin(j * tau / 6) + Y * cos(j * tau / 6))
            tube(
                lambda t: a.lerp(k, t)
                + d
                + 0.009 * X * sin(19 * t + j)
                + 0.008 * Y * cos(24 * t + j),
                0.0017,
                upper,
                ash,
                22,
                4,
            )
    post(k, b, 0.044, lower, bone, 17, 0.033)
    shell(k + 0.061 * Z, k.lerp(b, 0.139), 0.071, 0.079, lower, 2, 6)
    shell(k.lerp(b, 0.784), b, 0.057, 0.066, lower, 2, 6)
    for t, g, u, v in [(0.562, upper, a, k), (0.607, lower, k, b)]:
        if s < 0 and g == upper:
            continue
        p = u.lerp(v, t)
        post(p - 0.018 * Z, p + 0.018 * Z, 0.061, g, hide, 12)
        stud(p + 0.062 * F, F, 0.017, g)
# A face-height loop and an anatomically narrower waist open out
# into two legs. Nothing fills the contour. The ash goes through it.
vacancy = [
    (-0.216, 1.044),
    (-0.278, 1.428),
    (-0.3, 1.657),
    (-0.337, 1.891),
    (-0.217, 2.009),
    (-0.277, 2.113),
    (-0.271, 2.231),
    (-0.208, 2.266),
    (-0.136, 2.252),
    (-0.098, 2.196),
    (-0.114, 2.061),
    (-0.047, 2),
    (0.026, 1.957),
    (-0.024, 1.716),
    (-0.068, 1.57),
    (-0.038, 1.324),
    (0.044, 1.106),
    (-0.061, 1.314),
    (-0.138, 1.403),
    (-0.187, 1.277),
    (-0.216, 1.044),
]


def outline(t, depth):
    p = path([V((x, depth, z)) for x, z in vacancy], t)
    p.y += 0.034 * sin(t * 38) + 0.028 * cos(t * 8)
    return p


def vw(t):
    x = outline(t, 0).z
    return mix("Root", "Chest", ease((x - 1.385) / 0.53))


for j in range(6):

    def fleck(t):
        return outline(t, -0.137 + 0.038 * j) + V(
            (
                0.006 * sin(183 * t + j),
                0.007 * sin(317 * t + j),
                0.007 * cos(t * 167 + j),
            )
        )

    tube(
        fleck,
        lambda t: 0.0021 + 0.0011 * sin(149 * t + j),
        vw,
        ash if j % 3 else dust,
        151,
        4,
    )
for j in range(246):
    t = rf(0, 1)
    p = outline(t, rf(-0.147, 0.088))
    p += V((rf(-0.019, 0.018), rf(-0.011, 0.011), rf(-0.012, 0.013)))
    d = V((rf(-0.013, 0.009), rf(-0.003, 0.024), rf(0.007, 0.031)))
    arc(
        [p, p + 0.628 * d + 0.007 * Y, p + d],
        lambda t: 0.0028 * (1 - 0.84 * t),
        group(f"Ash.{j%3}"),
        dust if j % 4 == 0 else ash,
        4,
        4,
    )
for j in range(57):
    t = rf(0.047, 0.959)
    a = outline(t, -0.148)
    b = outline(t + 0.012, 0.072)
    arc(
        [a, a.lerp(b, 0.31) + 0.012 * X, a.lerp(b, 0.632) - 0.017 * X, b],
        0.0012,
        vw(t),
        ash,
        9,
        4,
    )
# Split standards offset in depth behind the shoulder.
w = group("Standard")
post(pivot - 0.149 * X, pivot + 0.189 * X, 0.028, w, hide, 11)
arc(
    [V((0.164, 0.007, 2.047)), pivot + 0.168 * Z, pivot, V((0.109, 0.017, 1.581))],
    0.022,
    body,
    hide,
    12,
)
for s in sides:
    p = pivot + V((0.128 * s, 0.026 * s, 0))
    d = V((0.042 * s, 0.112, 1.103))
    post(p - 0.702 * d, p + d, 0.012, w, hide, 12)
    for i in [0.127, 0.521, 0.698, 0.896]:
        ring(p + d * i, 0.018 * X, 0.018 * Y, 0.004, w, brass, 12)
    post(p + d, p + d + 0.123 * Z, 0.027, w, pewter, 9, 0.001)
    oval(p + d, 0.031 * X, 0.03 * Y, 0.031 * Z, iron, w)


def veil(t, v):
    return V(
        (
            0.174 + (0.336 - 0.213 * t) * (v - 0.5) - 0.054 * t,
            0.346 + 0.069 * sin(pi * v) + 0.013 * sin(17 * v + 7 * t) + 0.106 * t,
            2.832 - 0.118 * sin(v * pi) - 0.817 * t + 0.107 * t * t * cos(v * 4),
        )
    )


grid(34, 23, lambda t, v: (veil(t, v), w, (v, t)), silk)
for v in [0, 0.487, 1]:
    tube(lambda t: veil(t, v), 0.005, w, hide, 31)
for j in range(8):
    t = 0.029 + j * 0.111
    bead(veil(t, 0.486) - 0.006 * Y, 0.005, w, brass)


# A separate tattered right swallowtail flutters clear of the shield.
def flag(t, v):
    return V(
        (
            0.329 + 0.53 * t - 0.041 * sin(6 * t) - 0.144 * v + 0.148 * v * t,
            0.346
            + 0.139 * t
            + 0.057 * sin(t * 6 + v * 3)
            + 0.018 * sin(t * 21 + v * 11),
            2.829
            - 0.521 * v
            - 0.563 * t
            - 0.082 * sin(t * 7)
            + 0.124 * t**5 * cos(v * 21),
        )
    )


def fw(t):
    return (
        mix("Standard", "Streamer", ease(t * 2.8))
        if t < 0.44
        else mix("Streamer", "Wake", ease((t - 0.447) * 2.69))
    )


for i in range(11):
    stop = rf(0.697, 1.0)
    grid(
        27,
        5,
        lambda t, v: (flag(t * stop, (i + v * 0.979) / 11), fw(t * stop), (t, v)),
        silk,
    )
    tube(
        lambda t: flag(t * stop, i / 11),
        lambda t: 0.0031 * (1 - 0.849 * t),
        lambda t: fw(t * stop),
        hide,
        31,
        4,
    )
    if i % 3 == 0:
        tube(lambda t: flag(t, i / 11) + 0.006 * Z, 0.0016, fw, brass, 27, 4)
# Overlapping dark mail fingers around the pin and the shield strap.
for s in sides:
    p = arms[s][2]
    w = group(f"Hand.{s}")
    oval(p + V((0, -0.028, -0.053)), 0.054 * X, 0.049 * Y, 0.076 * Z, iron, w, 19, 11)
    for i in range(4):
        q = p - (0.018 + 0.024 * i) * Z - 0.029 * Y
        a = q + 0.038 * s * X
        b = q + 0.047 * s * X + 0.056 * F
        c = q + 0.011 * s * X + 0.084 * F
        d = q - 0.017 * s * X + 0.061 * F
        for first, last in [(a, b), (b, c), (c, d)]:
            post(first, last, 0.014, w, pewter, 7, 0.011)
            bead(first, 0.015, w, iron)
        bead(b + 0.008 * F, 0.007, w, brass)
    arc(
        [
            p + 0.051 * F - 0.036 * s * X,
            p + 0.038 * F - 0.069 * s * X - 0.058 * Z,
            p + 0.074 * F - 0.039 * s * X - 0.076 * Z,
        ],
        0.018,
        w,
        hide,
        13,
    )
w = group("Pin")
post(staff - 0.388 * axis, staff + 0.236 * axis, 0.018, w, hide, 12)
u = axis.cross(Y).normalized()
v = axis.cross(u)
for j in [-0.339, -0.289, -0.153, 0.112, 0.153, 0.236]:
    ring(staff + j * axis, 0.022 * u, 0.022 * v, 0.005, w, brass, 16)
p = staff + 0.211 * axis
post(p, p + 0.073 * axis, 0.025, w, brass, 9, 0.039)


def fin(t, k):
    d, r = profile(
        [(0, 0.022), (0.187, 0.056), (0.337, 0.041), (0.513, 0.024), (1, 0.001)], t
    )
    return (
        p
        + axis * (0.069 + d * 0.248)
        + r * (cos(tau * k) * u + 0.49 * sin(tau * k) * v)
    )


grid(19, 8, lambda t, k: (fin(t, k), w, (t, k)), iron)
for j in range(4):
    tube(lambda t: fin(t, j / 4), 0.0028, w, steel, 19, 4)
    for i in range(3):
        bead(fin(0.154 + 0.072 * i, j / 4), 0.005, w, brass)
post(staff - 0.358 * axis, staff - 0.481 * axis, 0.021, w, pewter, 8, 0.001)
w = group("Kite")
right = V((0.784, 0.613, 0.086)).normalized()
up = V((0.097, -0.216, 0.971)).normalized()
front = right.cross(up).normalized()


def kite(t, v, d=0):
    r = profile(
        [(0.017,), (0.124,), (0.15,), (0.172,), (0.134,), (0.088,), (0.026,), (0.001,)],
        t,
    )[0]
    x = 2 * v - 1
    return (
        buckler
        + right * r * x
        + up * (0.456 - 0.989 * t - 0.069 * x * (1 - t))
        + front * (0.091 * (1 - x * x) * min(1, 8 * r) + d)
    )


grid(39, 24, lambda t, v: (kite(t, v), w, (v, t)), iron)
grid(27, 21, lambda t, v: (kite(t, v, -0.022), w, (v, t)), hide, True)
for j in [0, 1]:
    grid(26, 5, lambda t, v: (kite(t, j, -0.022 * v), w, (t, v)), brass)
    tube(lambda t: kite(t, j), 0.008, w, pewter, 33)
    tube(lambda t: kite(t, 0.033 + 0.934 * j), 0.0039, w, brass, 28)
    for i in range(16):
        p = kite(0.068 + 0.054 * i, 0.063 + 0.874 * j, 0.007)
        stud(p, front, 0.008, w, brass)
tube(lambda t: kite(t, 0.5, 0.004), 0.008, w, pewter, 34)
for t in [0.091, 0.427, 0.699]:
    tube(lambda v: kite(t, v, 0.004), 0.009, w, brass, 29)
# Inset lozenges follow the dish of the shield.
for i in range(10):
    for j in range(4):
        t = 0.074 + i * 0.083
        k = 0.156 + j * 0.231
        arc(
            [kite(t, k), kite(t + 0.042, k + 0.113), kite(t + 0.083, k)],
            0.0026,
            w,
            hide,
            8,
            4,
        )
        arc(
            [kite(t, k), kite(t + 0.042, k - 0.113), kite(t + 0.083, k)],
            0.0026,
            w,
            hide,
            8,
            4,
        )
        bead(kite(t, k, 0.004), 0.005, w, brass)
p = arms[1][2] + 0.069 * F - 0.052 * Z
arc(
    [
        kite(0.351, 0.531, -0.021),
        p + 0.087 * Z,
        p - 0.091 * Z,
        kite(0.618, 0.572, -0.021),
    ],
    0.021,
    w,
    hide,
    18,
)
h.finish("Bannerless Scout • Unnoticed Pass")
counts = dict(Idle=121, Move=39, Attack=82, Hit=27, Victory=104, Yield=89)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 82, b / 82, c / 82, d / 82)

    step = float(name == "Move")
    fade = cue(0, 13, 19, 39)
    dart = cue(14, 27, 32, 48)
    reach = cue(27, 42, 43, 66)
    slip = cue(43, 56, 59, 81)
    hit = beat("Hit", 0, 0.211, 0.242, 0.761)
    back = beat("Hit", 0.239, 0.59, 0.611, 1)
    salute = beat("Victory", 0.047, 0.318, 0.589, 0.849)
    scan = beat("Victory", 0.151, 0.391, 0.556, 0.992)
    kneel = beat("Yield", 0.062, 0.802)
    bow = beat("Yield", 0.243, 0.968)
    wind = sin(p)
    offset = V(
        (
            0.021 * wind
            + 0.046 * step * cos(p)
            + 0.219 * fade
            - 0.192 * dart
            + 0.037 * reach
            - 0.096 * hit
            + 0.109 * slip,
            -0.021 * wind
            - 0.118 * step
            + 0.121 * fade
            - 0.081 * dart
            - 0.438 * reach
            + 0.166 * hit
            - 0.113 * bow,
            -0.023
            - 0.021 * wind
            - 0.081 * step
            - 0.033 * step * cos(p * 2)
            - 0.153 * fade
            - 0.096 * dart
            - 0.185 * reach
            - 0.119 * hit
            - 0.241 * kneel
            - 0.083 * salute,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        target = b + step * (
            0.201 * F * cos(phase) + 0.111 * Z * max(0, sin(phase)) ** 2
        )
        top, bottom, shift = solve(a, k, b, a + offset, target, F + 0.351 * s * X)
        key(f"Thigh.{s}", top, shift)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    turn = Q(
        Z,
        0.056 * wind
        + 0.152 * step * cos(p)
        + 0.291 * fade
        + 0.663 * dart
        - 0.659 * reach
        + 0.219 * salute
        - 0.284 * hit,
    ) @ Q(
        X,
        0.024 * wind
        + 0.142 * step
        + 0.188 * fade
        - 0.17 * dart
        + 0.371 * reach
        - 0.261 * hit
        + 0.146 * back
        + 0.327 * bow,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(Y, -0.283 + 0.112 * wind + 0.441 * hit - 0.155 * bow)
        @ Q(
            Z,
            0.088
            - 0.124 * wind
            - 0.242 * fade
            - 0.691 * dart
            + 0.691 * reach
            - 0.751 * scan,
        )
        @ Q(
            X, -0.116 + 0.038 * sin(2 * p) + 0.129 * fade - 0.218 * reach + 0.391 * bow
        ),
    )
    for s, (a, k, b) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            move = V(
                (
                    0.014 * wind
                    - 0.157 * dart
                    + 0.258 * reach
                    + 0.083 * salute
                    + 0.209 * bow,
                    0.031 * wind
                    - 0.157 * step * cos(p)
                    + 0.188 * fade
                    + 0.118 * dart
                    - 0.691 * reach
                    - 0.168 * slip
                    + 0.087 * hit
                    - 0.186 * salute,
                    0.033 * wind
                    + 0.029 * step
                    + 0.136 * fade
                    + 0.431 * dart
                    + 0.471 * reach
                    + 0.171 * slip
                    + 0.622 * salute
                    + 0.116 * hit
                    - 0.039 * bow,
                )
            )
            orient = Q(Y, 0.109 * wind + 0.637 * reach + 0.201 * salute) @ Q(
                X,
                0.047 * wind
                - 0.261 * dart
                + 1.664 * reach
                + 0.836 * slip
                - 0.413 * salute
                + 0.309 * hit,
            )
        else:
            move = V(
                (
                    -0.023 * wind
                    - 0.296 * fade
                    - 0.189 * dart
                    + 0.131 * reach
                    - 0.317 * salute
                    - 0.251 * bow,
                    0.159 * step * cos(p)
                    - 0.233 * fade
                    - 0.201 * dart
                    + 0.517 * reach
                    + 0.087 * hit
                    + 0.039 * salute,
                    0.011 * wind
                    + 0.103 * step
                    + 0.393 * fade
                    + 0.36 * dart
                    + 0.119 * reach
                    + 0.537 * salute
                    - 0.077 * bow,
                )
            )
            orient = Q(
                Z, -0.861 * fade - 0.762 * dart + 0.573 * reach - 0.513 * salute
            ) @ Q(X, 0.127 * wind - 0.219 * hit + 0.117 * reach + 0.367 * bow)
        target = b + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (b - k).length + 0.003
        )
        top, bottom, shift = solve(
            a, k, b, start, target, s * 0.731 * X + 0.411 * Y - Z
        )
        key(f"Arm.{s}", turn.inverted() @ top, turn.inverted() @ shift)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", orient, target - b)
    key("Pin")
    key("Kite")
    key(
        "Standard",
        Q(Y, 0.061 * wind + 0.119 * dart - 0.186 * hit + 0.197 * bow)
        @ Q(X, -0.016 - 0.073 * step - 0.107 * reach + 0.082 * salute),
    )
    key(
        "Streamer",
        Q(
            X,
            0.17 * sin(2 * p)
            + 0.291 * step
            + 0.341 * reach
            - 0.133 * bow
            + 0.228 * hit,
        )
        @ Q(Z, 0.157 * wind + 0.244 * fade),
    )
    key(
        "Wake",
        Q(Z, 0.344 * cos(2 * p) + 0.327 * step + 0.377 * reach)
        @ Q(X, 0.19 * sin(p * 3) + 0.244 * hit),
    )
    key(
        "Pendant",
        Q(X, 0.081 * wind + 0.119 * step + 0.611 * reach - 0.193 * hit + 0.231 * bow),
    )
    for i in range(3):
        key(
            f"Ash.{i}",
            Q(Z, 0.086 * sin(2 * p + i) + 0.276 * dart + 0.182 * reach + 0.187 * hit),
            V(
                (
                    0.018 * sin(p + i),
                    0.046 * cos(p * 2 + i),
                    0.014 * sin(3 * p + i)
                    + 0.097 * fade
                    + 0.231 * dart
                    + 0.071 * salute
                    - 0.146 * bow,
                )
            ),
        )


bake(rig, tuple(counts.values()), pose)
