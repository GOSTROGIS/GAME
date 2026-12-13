"""Veksa of the Nine Masks. Blender 4.3, -- model.glb.

The eight arguing faces move independently around the silent mask.
All nine are mounted on a deep willow frame. Both hands retain their
grip while the seed husks and pendants swing on separate pivots.
"""

import sys, bpy, random
from pathlib import Path
from math import pi, tau, cos, sin, sqrt, exp, atan2

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material, finish
from measured import paint, uv

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rig = bpy.data.objects.new("Veksa", bpy.data.armatures.new("The Ninth Bargain"))
scene.collection.objects.link(rig)
body = bpy.data.objects.new("Drowned willow", bpy.data.meshes.new("Reed Coven"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Absolution", "ARMATURE").object = rig
brush = portrait(rig)
rng = random.Random(15199)
toward = -Y
right = X
front = paint(
    "Bog oak",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/reed-coven/veksa-nine-masks-v2.png",
)
shader = front.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.846
shader.inputs["Specular IOR Level"].default_value = 0.149


def pt(x, y, z):
    return x * right + y * toward + z * Z


def smooth(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def at(t, rows):
    i = min(len(rows) - 2, int(t * (len(rows) - 1)))
    f = t * (len(rows) - 1) - i
    return tuple(x + (y - x) * f for x, y in zip(rows[i], rows[i + 1]))


def patch(name, fn, n, m, mat, texture):
    obj = brush.grid(name, fn, n, m, mat)
    uv(
        obj,
        lambda i: (
            texture(i % (n + 1) / n, (i // (n + 1)) / m)[0] / 657,
            1 - texture(i % (n + 1) / n, (i // (n + 1)) / m)[1] / 986,
        ),
    )
    return obj


def tube(fn, r, mat, n=16):
    radius = r if callable(r) else lambda t: r
    if max(radius(0), radius(0.5), radius(1)) > 0.0043:
        brush.tube("Binding", fn, radius, mat, n)
        return
    # Four facets suffice for the coarse hair and fine goldwork threads.
    frames = []
    for i in range(n + 1):
        t = i / n
        d = (fn(t + 0.0001) - fn(t - 0.0001)).normalized()
        x = d.orthogonal().normalized() if not i else prev.rotation_difference(d) @ x
        frames.append((x, x.cross(d)))
        prev = d

    def binding(u, v):
        x, y = frames[round(u * n)]
        return fn(u) + radius(u) * (x * cos(tau * v) + y * sin(tau * v))

    brush.grid("Thread", binding, n, 4, mat)


def oval(p, x, y, z, mat, n=12):
    return brush.grid(
        "Form",
        lambda u, v: p
        + sin(pi * v) * (x * cos(tau * u) + y * sin(tau * u))
        + z * cos(pi * v),
        n,
        n // 2,
        mat,
    )


def bead(p, r, mat):
    oval(p, r * X, r * Y, r * Z, mat, 8)


def ring(p, x, y, r, mat, n=30):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, mat, n)


def arc(a, b, r, direction=right):
    axis = (b - a).normalized()
    x = axis.cross(direction).normalized()
    y = x.cross(axis)

    def shape(u, v):
        q = v * tau
        return a.lerp(b, u) + (x * cos(q) + y * sin(q)) * r(u, v)

    return shape


def wave(rows, t):
    f = min(len(rows) - 2, max(0, int(t * (len(rows) - 1))))
    u = t * (len(rows) - 1) - f
    a, b, c, d = [rows[min(len(rows) - 1, max(0, i))] for i in range(f - 1, f + 3)]
    return b.lerp(c, smooth(u)) + 0.5 * u * (1 - u) * ((c - a) * (1 - u) - (d - b) * u)


def pigment(name, color, rough=0.63, metal=0):
    mat = material(name, color)
    mat.metallic = metal
    mat.roughness = rough
    return mat


wood = [
    pigment("Wicker " + str(j), (0.081 * k, 0.047 * k, 0.021 * k), 0.479)
    for j, k in enumerate([0.145, 0.318, 0.61, 1, 1.48, 2.28])
]
leaf = [
    pigment("Kelp " + str(j), (0.029 * k, 0.024 * k, 0.006 * k), 0.612)
    for j, k in enumerate([0.31, 0.64, 1, 1.67])
]
iron = pigment("Old bronze", (0.051, 0.034, 0.017), 0.319, 0.69)
gold = pigment("Gilt", (0.331, 0.184, 0.051), 0.374, 0.626)
brass = pigment("Wire", (0.179, 0.096, 0.031), 0.316, 0.541)
bone = pigment("Horn", (0.32, 0.204, 0.109), 0.342)
rim = pigment("Polished", (0.139, 0.082, 0.043), 0.501)
hollow = pigment("Throat", (0.0026, 0.0015, 0.0006), 0.951)
water = pigment("Peat", (0.011, 0.026, 0.021), 0.193, 0.353)
glow = pigment("False promise", (0.047, 0.318, 0.261), 0.218, 0.446)
glow.use_nodes = True
bsdf = glow.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.047, 0.318, 0.261, 1)
bsdf.inputs["Emission Color"].default_value = (0.014, 0.339, 0.271, 1)
bsdf.inputs["Emission Strength"].default_value = 2.046
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def place(name, a, b, parent=None):
    bone = bones.new(name)
    bone.head = a
    bone.tail = b
    if parent:
        bone.parent = bones[parent]


hip = pt(0, 0, 1.382)
neck = pt(0, 0.011, 2.014)
place("Root", hip - 0.138 * Z, hip)
place("Spine", hip, neck, "Root")
place("Head", neck, neck + Z * 0.467, "Spine")
masks = []
# Inner pair on a shallow V, rim pair pointing inward across
# the gallery. The high pair are set another tier further back.
for j, (x, y, z, yaw, slope, roll, size) in enumerate(
    [
        (-0.343, 0.14, 2.419, -0.429, 0.056, 0.134, 0.989),
        (0.343, 0.14, 2.438, 0.549, 0.036, -0.171, 0.967),
        (-0.708, -0.141, 2.383, -0.251, 0.14, 0.189, 1.037),
        (0.708, -0.141, 2.361, 0.32, 0.167, -0.14, 1.01),
        (-0.414, -0.392, 2.851, -0.789, -0.079, 0.124, 1.058),
        (0.414, -0.392, 2.829, 0.751, -0.116, -0.096, 1.051),
        (-0.477, 0.029, 1.934, -0.563, 0.079, 0.16, 0.917),
        (0.477, 0.029, 1.908, 0.527, 0.103, -0.113, 0.936),
        (0, 0.391, 2.388, 0, 0.093, 0, 1.196),
    ]
):
    frame = Q(Z, yaw) @ Q(X, slope) @ Q(Y, roll)
    p = pt(x, y, z)
    masks.append((p, frame, size))
    place(f"Mask.{j}", p, p + frame @ toward * 0.17, "Head")
    if j != 8:
        place(f"Jaw.{j}", p, p - frame @ Z * 0.214, f"Mask.{j}")
        place(f"Oath.{j}", p, p + Z * 0.073, "Head")
cords = []
for i in (-1, 1):
    for j in range(3):
        p = pt(i * (0.708 + 0.087 * j), -0.099 - 0.068 * j, 1.834 - 0.031 * j)
        place(f"Fruit.{len(cords)}", p, p - Z * 0.366, "Head")
        cords.append(p)
for j in range(6):
    a = j * tau / 6
    p = hip + pt(0.181 * sin(a), 0.18 * cos(a), 0.224)
    place(f"Reed.{j}", p, p - Z * 1.099, "Root")
for j in range(3):
    p = hip + pt(0.188 * sin(2.2 * j), 0.241 * cos(2.2 * j), 0.261)
    place(f"Pledge.{j}", p, p - Z * 0.527, "Spine")
legs = {}
arms = {
    "-1": (
        pt(-0.192, 0.031, 1.861),
        pt(-0.381, 0.067, 1.443),
        pt(-0.579, 0.357, 1.197),
        pt(-0.631, 0.434, 1.103),
    ),
    "1": (
        pt(0.192, 0.031, 1.861),
        pt(0.353, -0.104, 1.461),
        pt(0.521, 0.237, 1.449),
        pt(0.613, 0.319, 1.401),
    ),
}
for s, (a, e, w, h) in arms.items():
    i = int(s)
    place("Arm." + s, a, e, "Spine")
    place("Forearm." + s, e, w, "Arm." + s)
    place("Hand." + s, w, h, "Forearm." + s)
    place("Trail." + s, h, h - Z * 0.39, "Hand." + s)
    b = hip + X * i * 0.153
    k = pt(i * 0.316, 0.183, 0.866)
    f = pt(i * 0.404, -0.067, 0.223)
    legs[s] = b, k, f
    place("Thigh." + s, b, k, "Root")
    place("Shin." + s, k, f, "Thigh." + s)
    place("Foot." + s, f, f + toward * 0.173 - Z * 0.184, "Shin." + s)
staff = arms["-1"][-1] + pt(-0.036, 0.021, 0.014)
axis = pt(-0.49, 0.087, -0.846).normalized()
place("Sceptre", staff, staff + axis * 0.831, "Hand.-1")
lantern = arms["1"][-1] + pt(0.05, 0.011, -0.031)
place("Censer", lantern, lantern - Z * 0.137, "Hand.1")
place("Chalice", lantern, lantern - Z * 0.363, "Censer")
place("Tail", lantern - Z * 0.367, lantern - Z * 0.714, "Chalice")
bpy.ops.object.mode_set(mode="OBJECT")


def braid(a, b, r, twist=0.73, stems=7):
    d = (b - a).normalized()
    x = d.orthogonal().normalized()
    y = x.cross(d)
    tube(lambda t: a.lerp(b, t), 0.766 * r, wood[1], 11)
    for j in range(stems):

        def cord(t):
            theta = j * tau / stems + twist * t + 0.037 * sin(12 * t + j)
            return a.lerp(b, t) + 0.793 * r * (x * cos(theta) + y * sin(theta))

        tube(
            cord,
            lambda t: r * (0.21 + 0.041 * cos(17 * t + j)),
            wood[(j * 3 + 1) % 5],
            12,
        )
    for t in (0.027, 0.803, 0.89):
        ring(a.lerp(b, t), x * r, y * r, 0.0049, brass if t < 0.85 else iron, 16)


def lash(p, d, r, n=5):
    axis = d.normalized()
    x = axis.orthogonal().normalized()
    y = x.cross(axis)
    for k in range(n):
        tube(
            lambda t: p
            + axis * (0.011 * (k - 0.5 * n) + 0.009 * cos(t * tau + k))
            + r * (x * cos(t * tau) + y * sin(t * tau)),
            0.0057,
            brass if k % 3 else iron,
            19,
        )


def pod(p, d, r, mat):
    axis = d.normalized()
    x = axis.orthogonal().normalized()
    y = x.cross(axis)
    oval(p, r * x, r * y, 1.63 * r * axis, mat, 15)
    for j in range(6):
        a = tau * j / 6
        tube(
            lambda t: p
            + axis * r * 1.741 * cos(pi * t)
            + 1.071 * r * sin(pi * t) * (x * cos(a + t) + y * sin(a + t)),
            0.0028,
            brass if j % 2 else wood[3],
            12,
        )
    ring(p, r * x, r * y, 0.0043, iron, 19)


def pennant(p, d, w, mat):
    a = d.normalized()
    x = a.cross(toward).normalized()
    y = x.cross(a)

    def frond(u, v):
        b = u * 2 - 1
        return (
            p
            + d * v
            + w
            * (
                x
                * (b + 0.147 * sin(23 * v) + 0.067 * cos(73 * v))
                * max(0, sin(pi * v)) ** 0.66
                + y * (0.237 * b * b + 0.44 * cos(13 * v))
            )
        )

    brush.grid("Dead reed", frond, 4, 23, mat)
    tube(lambda t: frond(0.5, t), 0.0027, leaf[2], 16)
    if w > 0.032:
        for j in range(5):
            a = 0.093 + j * 0.134
            for k in (-1, 1):
                tube(
                    lambda t: frond(0.5 + k * 0.467 * t, a + 0.143 * t),
                    0.0013,
                    leaf[(j + k) % 3],
                    5,
                )
        for j in range(4):
            bead(frond(0.57 + 0.246 * sin(13 * j), 0.229 + 0.147 * j), 0.0038, brass)


brush.bone = "Head"
root = pt(0, -0.056, 2.327)
braid(neck, root, 0.102, 0.693, 12)
pod(neck, Z, 0.108, wood[1])
lash(neck, Z, 0.115, 7)
# Curved stays tie opposite, staggered tiers to the trunk. Exterior
# rails and the central arch remain legible in rear silhouette.
for j, (p, q, k) in enumerate(masks):
    start = root if j in (0, 1, 4, 5, 8) else masks[j - 2 if j < 4 else j - 6][0]
    braid(start, p, 0.034)
    direction = (p - start).normalized()
    lash(p, direction, 0.051, 3)
for a, b in ((4, 5), (4, 2), (5, 3), (6, 2), (7, 3), (0, 8), (1, 8), (6, 7)):
    p = masks[a][0]
    q = masks[b][0]
    if a != 6 or b != 7:
        braid(p, q, 0.023, -0.336, 5)
    else:
        tube(
            lambda t: p.lerp(q, t) + pt(0, 0.259 * sin(pi * t), -0.087 * sin(pi * t)),
            0.019,
            wood[2],
            31,
        )
    for j in range(3):
        tube(
            lambda t: p.lerp(q, t)
            + pt(0, -0.031 * sin(pi * t + j), -(0.037 + 0.034 * j) * sin(pi * t)),
            0.0041,
            wood[1 + j],
            19,
        )
# The damp suspension lines hang inside the frame. Their low
# points follow the centre of gravity of the votives.
for side in (-1, 1):
    high = masks[4 + (side > 0)][0]
    low = masks[6 + (side > 0)][0]
    inner = masks[0 + (side > 0)][0]
    for n in range(3):

        def fall(t):
            return high.lerp(inner, t) + pt(
                side * (0.017 + 0.076 * n) * sin(pi * t),
                0.016 * cos(23 * t + n),
                -0.066 * sin(pi * t),
            )

        tube(fall, 0.0067, wood[1 + n], 16)
        if n == 0:
            bead(fall(0.441), 0.024, iron)
            ring(fall(0.436), 0.021 * X, 0.033 * Z, 0.0042, brass, 14)
    for i in range(5):
        p = inner.lerp(low, 0.226 * i)
        tube(
            lambda t: p
            + pt(side * 0.061 * sin(t * 4), 0.051 * cos(pi * t), -0.146 * t),
            lambda t: 0.0091 - 0.0089 * t,
            leaf[i % 3],
            9,
        )
        bead(p, 0.014, brass)
    for a in range(4):

        def rosary(t):
            return low.lerp(neck, t) + pt(
                0.059 * side * sin(pi * t),
                (0.154 + 0.026 * a) * sin(pi * t),
                -(0.089 + 0.031 * a) * sin(pi * t),
            )

        tube(rosary, 0.0071, wood[a], 19)
        if a == 3:
            for i in range(14):
                bead(rosary((i + 0.5) / 14), 0.013, brass if i % 2 else iron)
    for k in range(3):
        p = high.lerp(masks[5 - (side > 0)][0], 0.141 + 0.036 * k)
        lash(p, X, 0.029, 3)
        tube(
            lambda t: p
            + pt(0.014 * sin(t * 5), -0.021 * sin(t * pi), -(0.254 + 0.049 * k) * t),
            0.0041,
            leaf[1],
            15,
        )
for j, p in enumerate(cords):
    if j % 3 == 0:
        braid(masks[6 + j // 3][0], cords[j + 2], 0.017)
    lash(p, pt(1, 0.24, -0.316), 0.022, 3)
    brush.bone = f"Fruit.{j}"
    length = 0.257 + 0.071 * (j % 3) + 0.024 * sin(j)
    tube(lambda t: p - t * length * Z, 0.0043, wood[2], 11)
    for k in range(2):
        pod(p - Z * length * (0.71 + 0.29 * k), Z, 0.031 + 0.007 * sin(j + k), iron)
    brush.bone = "Head"
# The masks are hollow shells. Each eye has an almond-shaped
# opening between two veneers, with a deep black cup behind it.
for j, (p, q, k) in enumerate(masks):
    brush.bone = f"Mask.{j}"

    def point(x, y, z):
        return p + q @ pt(x, y, z) * k

    def bowl(u, v):
        a = tau * u
        r = sin(pi * v)
        return point(
            0.109 * sin(a) * r, 0.003 + 0.129 * cos(a) * r, 0.014 - 0.162 * cos(pi * v)
        )

    patch(
        "Skull",
        bowl,
        29,
        19,
        front,
        lambda u, v: (207 + 14 * sin(tau * u), 132 - 42 * v),
    )
    for i in range(7):
        tube(
            lambda t: bowl(0.241 + 0.083 * i, 0.047 + 0.903 * t),
            0.0049,
            wood[i % 4],
            22,
        )
    for i in (-1, 1):
        oval(
            point(i * 0.111, -0.017, 0.011),
            q @ X * 0.034,
            q @ Y * 0.042,
            q @ Z * 0.039,
            iron,
            13,
        )
        ring(
            point(i * 0.133, -0.017, 0.011),
            q @ Y * 0.024,
            q @ Z * 0.026,
            0.0042,
            brass,
            16,
        )

        def shell(u, v):
            x = 0.132 * u * (0.931 + 0.069 * sin(pi * v))
            z0 = (
                -0.157 + 0.123 * max(0, u) ** 0.739
                if j == 8
                else -0.111 + 0.106 * max(0, u) ** 0.718 + 0.014 * sin(j)
            )
            z1 = 0.193 - 0.129 * max(0, u) ** 2.71 + 0.013 * sin(7 * j + 0.3)
            z = z0 + (z1 - z0) * v
            depth = (
                0.171
                - 0.132 * u * u
                - 0.107 * v**4
                + 0.041 * (1 - v) ** 3
                + 0.024 * exp(-u * 13)
                + 0.004 * cos(41 * u + v * 4 + sin(j))
            )
            return point(i * x, depth, z)

        def cut(u, side):
            t = max(0, min(1, (u - 0.163) / 0.641))
            return (
                (0.418 if j == 8 else 0.331)
                + 0.014 * sin(j)
                - 0.019 * u
                + side * 0.057 * sin(t * pi) ** 0.677
            )

        for upper in (0, 1):

            def sheet(u, v):
                seam = cut(u, 2 * upper - 1)
                return shell(u, seam + (1 - seam) * v if upper else v * seam)

            patch(
                "Lapped willow",
                sheet,
                23,
                14,
                front,
                lambda u, v: (
                    330 + i * (2 + 18 * u),
                    (259 - 31 * v - 3 * u if upper else 312 - 29 * v - 8 * u),
                ),
            )
        for sign in (1, -1):

            def socket(t):
                u = 0.163 + 0.641 * t
                return shell(u, cut(u, sign))

            brush.grid(
                "Recess",
                lambda u, v: socket(u) - q @ toward * (0.042 * v),
                18,
                4,
                wood[1],
            )
            tube(socket, 0.0039, wood[4] if j == 8 else wood[1], 19)
            tube(lambda t: socket(t) - q @ toward * 0.025, 0.0047, hollow, 17)
        oval(
            point(0.056 * i, 0.116, 0.022),
            q @ pt(0.047 * i, -0.038, 0.022),
            q @ pt(0.018, 0.031 * i, 0),
            q @ Z * 0.022,
            hollow,
            15,
        )
        tube(lambda t: shell(t, 0), 0.0042, brass if j == 8 else rim, 19)
        for a in range(8):
            u0 = 0.046 + 0.123 * a

            def strip(t):
                return shell(
                    u0 * (0.587 + 0.402 * t) + 0.007 * sin(9 * t + j), t
                ) + q @ pt(0.002 * i, 0.001, 0)

            # Scored ridges stop at both lips of the eye.
            for low, hi in [(0, cut(u0, -1) - 0.009), (cut(u0, 1) + 0.009, 1)]:
                tube(
                    lambda t: strip(low + (hi - low) * t),
                    lambda t: 0.0009 + 0.0018 * sin(pi * t),
                    wood[(a + j) % 4 + 1],
                    13,
                )
            if a % 2 == 0:
                bead(strip(0.741), 0.0047, gold)
            start = strip(0.94)
            reach = 0.021 + rng.random() * 0.063
            tube(
                lambda t: start
                + q @ pt(0.048 * i * t, -0.133 * t, reach * t + 0.013 * sin(6 * t)),
                lambda t: 0.0041 - 0.0038 * t,
                wood[3 + a % 3],
                13,
            )
        # Ribs bend around each temple into the brass fittings.
        for a in range(7):
            start = shell(0.792, 0.051 + a * 0.137)
            back = point(0.11 * i, -0.072, -0.073 + 0.037 * a)
            tube(
                lambda t: start.lerp(back, t)
                + q
                @ pt(i * 0.037 * sin(pi * t), 0.016 * sin(pi * t), 0.013 * sin(8 * t)),
                lambda t: 0.0041 + 0.0047 * sin(pi * t),
                wood[2 + (j + a) % 3],
                19,
            )
        for a in range(3):
            p0 = point(i * 0.091, -0.034, 0.034 * a)
            length = rng.uniform(0.193, 0.449)
            tube(
                lambda t: p0 + q @ pt(0.006 * sin(t * 8), 0.017 * t, -length * t),
                lambda t: 0.0057 - 0.0049 * t,
                leaf[a],
                11,
            )
            if a == 0:
                bead(p0 - q @ Z * length, 0.0071, water)
                pennant(p0, q @ pt(0.013 * i, -0.03, -0.36), 0.017, leaf[1])
    tube(
        lambda t: shell(0, t),
        lambda t: 0.0041 + 0.0072 * sin(pi * t),
        brass if j == 8 else wood[5],
        27,
    )
    tube(
        lambda t: point(
            0,
            0.207 - 0.011 * t,
            (-0.149 if j == 8 else -0.102 + 0.014 * sin(j)) - 0.036 * t,
        ),
        lambda t: 0.011 - 0.01 * t,
        iron,
        12,
    )
    if j == 8:
        # The unspoken mask has a sealed chin and nine gilt wires.
        for i in range(-4, 5):
            x = i * 0.019
            tube(
                lambda t: point(
                    x * (1 + 0.293 * t),
                    0.112 - 0.047 * t,
                    0.142 + t * (0.123 - 0.016 * abs(i)),
                ),
                lambda t: 0.0071 - 0.0068 * t,
                gold,
                15,
            )
            bead(point(x, 0.107, 0.177), 0.011, brass)
    else:
        brush.bone = f"Jaw.{j}"

    def mandible(u, v):
        a = tau * u
        r = 0.096 * max(0.001, 1 - v) ** 0.736
        return point(
            r * sin(a),
            0.153 * v + 0.059 * cos(a) * (1 - v),
            -0.004 - (0.257 + 0.012 * cos(j)) * v + 0.017 * sin(pi * v),
        )

    if j == 8:
        # A continuous metal-bound plate seals the ninth mouth.
        def seal(u, v):
            return shell(u, 0.006).lerp(mandible(i * 0.207 * u, 0.937 - 0.657 * u), v)

        for i in (-1, 1):
            patch(
                "Sealed jaw",
                seal,
                16,
                9,
                front,
                lambda u, v: (329 + i * (3 + 9 * u), 294 + 15 * v),
            )
            tube(lambda t: seal(t, 1), 0.0041, gold, 16)
        tube(lambda t: seal(0, t), 0.0054, brass, 13)
    else:
        # The mouth is a bowl cut into the mandible. Its dark
        # lining runs between two upturned slices of willow.
        def lining(u, v):
            width = 0.093 * (1 - v) ** 0.723
            return point(
                (2 * u - 1) * width,
                0.084 * (1 - v) + 0.168 * v + 0.037 * sin(pi * u),
                -0.041 - 0.198 * v + 0.031 * sin(pi * u),
            )

        brush.grid("Hollow", lining, 15, 17, hollow)
        for i in (0, 1):
            for a in range(3):
                tube(
                    lambda t: lining(0.149 + 0.702 * i + 0.031 * a, 0.108 + 0.813 * t),
                    0.0029,
                    wood[1 + a % 2],
                    16,
                )
            tube(lambda t: lining(i, min(1, t)), 0.0056, rim, 15)
            brush.grid(
                "Gusset",
                lambda u, v: lining(i, v).lerp(mandible(0.166 * (2 * i - 1), v), u),
                4,
                14,
                wood[2],
            )
    patch(
        "Lower bill",
        mandible,
        22,
        13,
        front,
        lambda u, v: (213 + 7 * sin(tau * u), 309 + 16 * v),
    )
    for a in range(6):
        tube(lambda t: mandible(a / 6, t), 0.0041, rim if a else brass, 16)
    tube(
        lambda t: point(0, 0.011 + 0.12 * t, -0.019 - 0.216 * t),
        lambda t: 0.053 - 0.051 * t,
        hollow,
        17,
    )
    for i in (-1, 1):
        tube(lambda t: mandible(0.193 * i, t), 0.0041, brass, 14)
    # Undertow running from the lower point of each bill.
    tube(
        lambda t: point(0, 0.153, -0.257 - 0.012 * cos(j) - 0.053 * t),
        lambda t: 0.0037 - 0.0031 * t,
        water,
        8,
    )
    bead(point(0, 0.153, -0.31 - 0.012 * cos(j)), 0.0036, water)
brush.bone = "Root"
oval(hip, 0.207 * X, 0.144 * Y, 0.194 * Z, wood[0], 29)
for s, (a, k, f) in legs.items():
    side = int(s)
    brush.bone = "Thigh." + s
    brush_bones = [("Thigh.", a, k, 0.088), ("Shin.", k, f, 0.071)]
    for name, start, end, r in brush_bones:
        brush.bone = name + s
        stalk = arc(
            start,
            end,
            lambda u, v: r * (1 + 0.107 * sin(tau * v * 11 + u * 3) - 0.127 * u),
            X,
        )
        patch(
            "Split reed",
            stalk,
            30,
            57,
            front,
            lambda u, v: (219 + 8 * cos(tau * v), 676 - 58 * u),
        )
        for j in range(13):
            a0 = tau * j / 13

            def fiber(t):
                return stalk(t, (a0 + 0.071 * sin(6 * t + j)) / tau)

            tube(fiber, lambda t: 0.0044 + 0.0057 * sin(pi * t), wood[j % 5], 13)
        d = (end - start).normalized()
        lash(start + d * 0.043, d, r * 1.04, 5)
        lash(end - d * 0.037, d, r, 4)
        oval(start, r * X, r * Y, r * Z, wood[2], 12)
    brush.bone = "Foot." + s
    for j in range(7):
        angle = j * tau / 7
        ray = pt(sin(angle), cos(angle), 0)
        end = (
            f + pt(0.061 * side, 0.038, -0.19) + ray * (0.151 + 0.026 * cos(3 * angle))
        )

        def toe(t):
            return wave(
                [
                    f + ray * 0.033,
                    f + 0.041 * ray - Z * 0.074,
                    end - Z * 0.011 - ray * 0.069,
                    end,
                ],
                t,
            )

        tube(toe, lambda t: 0.022 - 0.006 * t, wood[2 + j % 4], 16)
        bead(end, 0.016, wood[2 + j % 4])
        tube(
            lambda t: end + ray * 0.031 * t + Z * (0.014 * t * t),
            lambda t: 0.013 - 0.0129 * t,
            wood[3],
            8,
        )
        tube(lambda t: toe(t) + ray * 0.014, 0.0029, wood[5], 14)
    lash(f - Z * 0.039, Z, 0.06, 4)
    for i in range(6):
        angle = tau * i / 6
        ray = pt(sin(angle), cos(angle), 0)
        tube(
            lambda t: f
            + ray * (0.041 + 0.074 * t)
            + Z * (0.057 - 0.19 * t + 0.021 * cos(6 * t)),
            lambda t: 0.0043 - 0.0041 * t,
            wood[2 + i % 3],
            11,
        )
brush.bone = "Spine"


def chest(u, v):
    r, y = at(
        v,
        [
            (0.233, 0.172),
            (0.137, 0.154),
            (0.249, 0.169),
            (0.216, 0.184),
            (0.118, 0.106),
        ],
    )
    a = tau * u
    return hip + pt(r * sin(a), y * cos(a), 0.686 * v - 0.064)


patch(
    "Osier", chest, 54, 21, front, lambda u, v: (303 + 17 * sin(tau * u), 488 - 121 * v)
)
for j in range(26):

    def rib(t):
        return chest(j / 26 + 0.041 * sin(pi * t + j), t) + pt(
            0.016 * sin(j * tau / 26), 0.016 * cos(j * tau / 26), 0
        )

    tube(rib, lambda t: 0.009 + 0.007 * sin(pi * t), wood[j % 4], 21)
    if j % 2:
        pennant(
            rib(0.69), pt(0.041 * sin(j), 0.074 * cos(j), -0.453), 0.04, leaf[j % 3]
        )
for v in (0.173, 0.241, 0.816, 0.887):
    tube(
        lambda t: chest(t, v)
        + pt(
            0.026 * sin(t * tau), 0.026 * cos(t * tau), 0.027 * sin(t * 4 * pi + v * 67)
        ),
        0.011,
        brass if v < 0.811 else wood[3],
        43,
    )
for j in range(6):
    brush.bone = f"Reed.{j}"
    a = j * tau / 6
    for k in range(5):
        q = a + 0.13 * (k - 2)
        start = hip + pt(0.191 * sin(q), 0.192 * cos(q), 0.159 + 0.04 * cos(q * 6))
        end = hip + pt(0.346 * sin(q), 0.317 * cos(q), -0.719 - 0.511 * rng.random())
        tilt = pt(0.041 * sin(k), 0.053 * cos(k), 0)

        def blade(t):
            return start.lerp(end, t) + tilt * sin(pi * t)

        tube(blade, lambda t: 0.013 - 0.011 * t, wood[(j + k) % 3], 16)
        pennant(start, end - start, 0.041 + 0.011 * sin(k), leaf[k % 4])
        for i in range(4):
            t = rng.uniform(0.167, 0.848)
            bead(blade(t) + pt(0.016 * sin(q), 0.017 * cos(q), 0), 0.0046, brass)
    for k in range(3):
        ray = pt(sin(a + 0.19 * k), cos(a + 0.19 * k), 0)
        base = hip + ray * 0.199 + Z * 0.199
        d = ray * (0.229 + 0.189 * sin(k)) - Z * (0.799 + 0.29 * sin(6.81 * j + k))
        pennant(base, d, 0.058, leaf[(j + k) % 4])
        for i in range(6):
            t = (i + 1) / 8
            p = base + d * t
            tube(
                lambda u: p + pt(0.029 * sin(u * pi), 0.026 * cos(7 * u), -0.103 * u),
                lambda u: 0.0041 - 0.0039 * u,
                leaf[i % 4],
                7,
            )
for j in range(3):
    brush.bone = f"Pledge.{j}"
    p = rig.data.bones[brush.bone].head_local
    for i in range(6):
        ring(
            p - 0.097 * i * Z,
            0.013 * (X if i % 2 else Y),
            0.059 * Z,
            0.0046,
            wood[2],
            18,
        )
        if i in (0, 2, 5):
            pod(p - 0.106 * i * Z, Z, 0.046 if i else 0.061, brass if i == 0 else iron)
for s, (a, e, w, h) in arms.items():
    brush.bone = "Arm." + s
    braid(a, e, 0.058, 1.741, 11)
    pod(a, e - a, 0.069, iron)
    brush.bone = "Forearm." + s
    braid(e, w, 0.053, 1.247, 11)
    lash(e, w - e, 0.057, 5)
    bead(e, 0.058, wood[1])
    for j in range(3):
        pennant(
            e + pt(0.021 * j, 0.021, 0),
            pt(0.13 * int(s), -0.036, -0.191 - 0.047 * j),
            0.013,
            leaf[j],
        )
    brush.bone = "Hand." + s
    braid(w, h, 0.044, 1.416)
    lash(w, h - w, 0.057, 6)
    # Each wicker finger curls individually around its grip. The
    # binding wire follows the over-under crossings at the wrist.
    grip = staff if s == "-1" else lantern
    direct = axis if s == "-1" else -Z
    x = direct.cross(Y).normalized()
    y = direct.cross(x)
    for j in range(5):
        center = grip + direct * (j - 1.5) * 0.028 if j < 4 else grip - direct * 0.033
        out = -1 if j == 4 else 1
        r = 0.047 if s == "-1" else 0.033

        def finger(t):
            q = out * (0.647 + 4.469 * t) + (0.09 * j if s == "1" else -0.118 * j)
            curl = center + r * (x * cos(q) + y * sin(q))
            return (h + toward * 0.013).lerp(curl, smooth(4.173 * t))

        tube(finger, lambda t: 0.017 - 0.009 * t, wood[3 + j % 3], 28)
        for t in (0.327, 0.576, 0.793):
            p = finger(t)
            bead(p, 0.017 - 0.006 * t, wood[j % 3 + 1])
            lash(p, finger(t + 0.011) - finger(t - 0.011), 0.016 - 0.005 * t, 1)
    tube(lambda t: h.lerp(grip, t), 0.03, wood[0], 8)
    brush.bone = "Trail." + s
    for j in range(5):
        d = pt(0.036 * (j - 2), -0.086 - 0.067 * sin(j), -0.354 - 0.164 * cos(j))
        pennant(h, d, 0.033, leaf[j % 4])
brush.bone = "Sceptre"
x = axis.cross(Y).normalized()
y = axis.cross(x)
braid(staff - 0.247 * axis, staff + 0.407 * axis, 0.038, 1.219, 9)
pod(staff - 0.243 * axis, axis, 0.048, brass)


def sceptre(u, v):
    r = at(
        v,
        [
            (0.041,),
            (0.101,),
            (0.129,),
            (0.112,),
            (0.098,),
            (0.071,),
            (0.039,),
            (0.023,),
            (0.003,),
        ],
    )[0]
    a = tau * u
    return (
        staff
        + axis * (0.061 + 0.762 * v)
        + (x * sin(a) + y * cos(a)) * r * (1 + 0.091 * cos(11 * a))
    )


patch(
    "Bundled rushlight",
    sceptre,
    58,
    33,
    front,
    lambda u, v: (105 + 11 * sin(tau * u) - 39 * v, 678 + 61 * v),
)
for j in range(13):
    tube(
        lambda t: sceptre((j + 0.19 * sin(pi * t)) / 13, t),
        lambda t: 0.0091 - 0.0081 * t,
        wood[1 + j % 5],
        23,
    )
for v in (0.031, 0.071, 0.163, 0.201, 0.294, 0.307):
    tube(lambda t: sceptre(t, v), 0.0079, brass if v < 0.17 else iron, 42)
bead(staff + axis * 0.819, 0.005, brass)
brush.bone = "Censer"
pod(lantern, Z, 0.029, gold)
brush.bone = "Chalice"
for j in range(3):
    p = lantern - Z * 0.09 * j
    ring(p - Z * 0.041, 0.017 * (X if j % 2 else Y), 0.053 * Z, 0.0047, brass, 17)
end = lantern - 0.299 * Z
pod(end, Z, 0.096, iron)
oval(end, 0.097 * X, 0.097 * Y, 0.116 * Z, leaf[2], 19)
for j in range(37):
    a = tau * j / 37
    b = 0.83 * sin(7 * j)
    p = end + pt(0.098 * sin(a) * cos(b), 0.098 * cos(a) * cos(b), 0.116 * sin(b))
    bead(p, 0.0036 + 0.002 * sin(j), gold)
for i in range(8):
    a = tau * i / 8
    ray = pt(sin(a), cos(a), 0)
    tube(
        lambda t: end + Z * 0.169 * cos(pi * t) + ray * 0.106 * sin(pi * t),
        0.0043,
        gold,
        14,
    )
    bead(end + ray * 0.105, 0.0081, water)
brush.bone = "Tail"
pod(end - Z * 0.227, Z, 0.036, brass)
for i in range(9):
    a = tau * i / 9
    pennant(
        end + pt(0.066 * sin(a), 0.066 * cos(a), 0.063),
        pt(0.097 * sin(a), 0.087 * cos(a), -0.333 - 0.116 * cos(3 * a)),
        0.024,
        leaf[i % 3],
    )
# Eight small, wet splinters of gilded willow spill from the mouths.
# In repose they lie completely inside the crania.
for j, (p, q, k) in enumerate(masks[:-1]):
    brush.bone = f"Oath.{j}"
    oval(p, 0.026 * X, 0.016 * Y, 0.056 * Z, glow, 12)
    for i in (-1, 1):
        tube(
            lambda t: p
            + pt(i * 0.043 * sin(pi * t), 0.009 * cos(tau * t), 0.174 * (t - 0.5)),
            lambda t: 0.0063 - 0.0051 * t,
            gold,
            12,
        )
        bead(p + pt(0.043 * i, 0, 0), 0.007, glow)
    for i in range(5):
        bead(
            p + pt(0.017 * sin(i * 7), 0.009 * cos(i), -0.019 * i),
            0.0064 - 0.0008 * i,
            glow,
        )
finish(body, rig, None)
# Flatten the twig tips into a common contact plane and keep the
# exact footprint through the rooted portion of each stride.
hem = {f"Reed.{j}": [] for j in range(6)}
for v in body.data.vertices:
    if not v.groups:
        continue
    n = body.vertex_groups[v.groups[0].group].name
    if n.startswith("Foot."):
        v.co.z = max(0, v.co.z - 0.008)
    if n in hem:
        hem[n].append(v.co.copy() - rig.data.bones[n].head_local)
shaft = axis


def pose(name, t, p, key, beat):
    idle = float(name == "Idle")
    moving = float(name == "Move")
    stride = moving * sin(p)
    breath = idle * sin(2 * p)
    # The two high voices start the dispute. The other six answer
    # across the shoulders, and the centre holds its gaze.
    high = beat("Idle", 0.016, 0.149, 0.226, 0.361)
    answer = beat("Idle", 0.141, 0.277, 0.341, 0.471)
    near = beat("Idle", 0.33, 0.494, 0.563, 0.71)
    listen = beat("Idle", 0.613, 0.77, 0.848, 0.977)
    # Point the sceptre, draw a breath through all eight voices,
    # then turn them forward and cast their competing bargains.
    point = beat("Attack", 0.017, 0.119, 0.193, 0.314)
    draw = beat("Attack", 0.094, 0.267, 0.331, 0.459)
    lift = beat("Attack", 0.163, 0.317, 0.384, 0.562)
    release = beat("Attack", 0.312, 44 / 84, 0.558, 0.706)
    sweep = beat("Attack", 0.453, 0.621, 0.687, 0.832)
    recover = beat("Attack", 0.661, 0.799, 0.891, 0.981)
    # Recoil through the crown before a backward shudder of reeds.
    sting = beat("Hit", 0.002, 0.15, 0.221, 0.391)
    shock = beat("Hit", 0.086, 0.296, 0.404, 0.644)
    shy = beat("Hit", 0.381, 0.569, 0.711, 0.978)
    # Present the censer. Each jaw clicks shut when the oath is paid.
    raise_cup = beat("Victory", 0.024, 0.319, 0.647, 0.791)
    witness = beat("Victory", 0.204, 0.417, 0.491, 0.672)
    pay = beat("Victory", 0.41, 0.637, 0.714, 0.882)
    seal = beat("Victory", 0.691, 0.928)
    # Knees crumple in sequence. The sceptre turns sideways and the
    # centre face is the last one to look down.
    falter = beat("Yield", 0.013, 0.194, 0.264, 0.43)
    dip = beat("Yield", 0.181, 0.539)
    sink = beat("Yield", 0.441, 0.843)
    hush = beat("Yield", 0.726, 0.973)
    sway = (
        0.114 * breath
        + 0.16 * stride
        + 0.272 * high
        - 0.296 * answer
        + 0.157 * near
        - 0.187 * listen
        - 0.26 * point
        + 0.259 * draw
        - 0.174 * lift
        - 0.343 * release
        + 0.346 * sweep
        - 0.192 * recover
        - 0.341 * sting
        + 0.317 * shock
        - 0.241 * shy
        + 0.287 * raise_cup
        - 0.21 * witness
        + 0.181 * pay
        - 0.231 * seal
        + 0.369 * falter
        - 0.273 * dip
        + 0.129 * sink
    )
    shift = pt(
        0.414 * sway,
        0.033 * stride**2
        - 0.067 * high
        + 0.064 * answer
        + 0.103 * near
        - 0.083 * listen
        + 0.093 * point
        - 0.104 * draw
        - 0.043 * lift
        + 0.211 * release
        + 0.076 * sweep
        - 0.113 * recover
        - 0.113 * sting
        - 0.072 * shock
        + 0.141 * shy
        + 0.107 * raise_cup
        - 0.08 * witness
        + 0.161 * pay
        - 0.106 * seal
        - 0.122 * falter
        + 0.122 * dip
        + 0.117 * sink,
        -0.093 * moving
        + 0.049 * stride**2
        + 0.029 * breath
        - 0.051 * high
        - 0.04 * answer
        - 0.081 * near
        - 0.036 * listen
        - 0.073 * point
        - 0.103 * draw
        + 0.046 * lift
        - 0.131 * release
        - 0.074 * sweep
        - 0.084 * recover
        - 0.041 * sting
        - 0.146 * shock
        - 0.053 * shy
        - 0.089 * raise_cup
        + 0.031 * witness
        - 0.074 * pay
        + 0.016 * seal
        - 0.141 * falter
        - 0.326 * dip
        - 0.262 * sink,
    )
    contacts = {}
    for s, (a, k, h) in legs.items():
        side = int(s)
        phase = p + pi * (side < 0)
        step = moving * max(0, sin(phase)) ** 2
        enter = beat("Attack", 0.164, 0.321, 0.707, 0.881) if side < 0 else 0
        step_up = (
            beat("Attack", 0.164, 0.221, 0.267, 0.321)
            + beat("Attack", 0.707, 0.779, 0.822, 0.881)
            if side < 0
            else 0
        )
        foot = h + pt(
            0.047 * side * step,
            -0.214 * moving * cos(phase) + 0.244 * enter,
            0.138 * step + 0.113 * step_up,
        )
        contacts[s] = foot
        limit = (
            h.z
            - a.z
            + sqrt(
                max(
                    0.0001,
                    ((k - a).length + (h - k).length - 0.003) ** 2
                    - (foot - a - shift).xy.length_squared,
                )
            )
        )
        shift.z = min(shift.z, limit)
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        dest = contacts[s] - shift
        axis_leg = (dest - a).normalized()
        pole = toward + X * int(s) * (0.123 + 0.463 * dip + 0.379 * sink)
        perp = (pole - axis_leg * pole.dot(axis_leg)).normalized()
        span = (dest - a).length
        along = ((k - a).length_squared - (h - k).length_squared + span**2) / (2 * span)
        knee = (
            a
            + axis_leg * along
            + perp * sqrt(max(0.00001, (k - a).length_squared - along**2))
        )
        up = (k - a).rotation_difference(knee - a)
        low = (h - k).rotation_difference(dest - knee)
        key("Thigh." + s, up)
        key("Shin." + s, up.inverted() @ low, up.inverted() @ (knee - a) - (k - a))
        key("Foot." + s, low.inverted(), low.inverted() @ (dest - knee) - (h - k))
    yaw = (
        0.713 * sway
        - 0.173 * stride
        + 0.191 * high
        - 0.247 * answer
        + 0.171 * near
        - 0.257 * listen
        + 0.513 * point
        - 0.603 * draw
        + 0.376 * lift
        + 0.318 * release
        - 0.727 * sweep
        + 0.27 * recover
        + 0.46 * sting
        - 0.589 * shock
        + 0.263 * shy
        - 0.479 * raise_cup
        + 0.263 * witness
        - 0.407 * pay
        + 0.234 * seal
        - 0.547 * falter
        + 0.396 * dip
        - 0.174 * sink
    )
    pitch = (
        0.056 * breath
        + 0.114 * moving
        - 0.143 * high
        + 0.191 * answer
        + 0.186 * near
        - 0.163 * listen
        + 0.213 * point
        - 0.23 * draw
        - 0.116 * lift
        + 0.391 * release
        + 0.181 * sweep
        - 0.193 * recover
        - 0.26 * sting
        + 0.227 * shock
        + 0.186 * shy
        + 0.167 * raise_cup
        - 0.234 * witness
        + 0.193 * pay
        - 0.162 * seal
        - 0.216 * falter
        + 0.264 * dip
        + 0.197 * sink
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, 0.67 * sway)
    key("Spine", spine)
    head = (
        Q(
            Z,
            -0.629 * yaw
            + 0.219 * stride
            - 0.336 * high
            + 0.281 * answer
            - 0.177 * near
            + 0.307 * listen
            - 0.213 * point
            + 0.23 * draw
            - 0.147 * lift
            - 0.19 * release
            + 0.477 * sweep
            + 0.341 * sting
            - 0.274 * shock
            + 0.17 * shy
            + 0.451 * raise_cup
            - 0.237 * witness
            + 0.184 * pay
            - 0.211 * seal
            + 0.437 * falter
            - 0.179 * dip
            + 0.119 * sink,
        )
        @ Q(
            X,
            -0.71 * pitch
            + 0.083 * stride
            + 0.19 * high
            - 0.196 * answer
            + 0.226 * near
            - 0.139 * listen
            + 0.099 * point
            - 0.173 * draw
            + 0.26 * lift
            + 0.116 * release
            + 0.13 * sweep
            - 0.176 * recover
            - 0.371 * sting
            + 0.241 * shock
            + 0.163 * shy
            + 0.149 * raise_cup
            - 0.153 * witness
            + 0.298 * pay
            - 0.194 * seal
            - 0.23 * falter
            + 0.311 * dip
            + 0.214 * hush,
        )
        @ Q(
            Y,
            -0.316 * sway
            - 0.169 * high
            + 0.236 * answer
            - 0.161 * near
            + 0.167 * listen
            + 0.197 * lift
            - 0.231 * release
            + 0.153 * shock
            - 0.184 * witness
            + 0.107 * pay
            - 0.391 * sink
            + 0.231 * hush,
        )
    )
    key("Head", head)
    crown = spine @ head
    top = hip + shift + spine @ (neck - hip)
    response = (
        0.233 * breath
        - 0.31 * stride
        + 0.167 * high
        - 0.134 * answer
        + 0.146 * near
        - 0.101 * listen
        + 0.173 * point
        - 0.29 * draw
        + 0.211 * lift
        + 0.307 * release
        - 0.347 * sweep
        + 0.174 * recover
        - 0.281 * sting
        + 0.276 * shock
        - 0.211 * shy
        + 0.194 * raise_cup
        - 0.151 * witness
        + 0.237 * pay
        - 0.164 * seal
        + 0.231 * falter
        - 0.176 * dip
        + 0.291 * sink
    )
    for j, (base, frame, size) in enumerate(masks):
        side = 1 if j % 2 else -1
        if j == 8:
            key(
                "Mask.8",
                Q().slerp(crown.inverted(), 0.736)
                @ Q(X, 0.034 * breath - 0.046 * release + 0.061 * shock + 0.714 * hush),
            )
            continue
        phase = (j + 3) % 8
        speak = beat(
            "Idle",
            0.046 + 0.086 * phase,
            0.104 + 0.086 * phase,
            0.226 + 0.086 * phase,
            0.349 + 0.086 * phase,
        )
        argue = beat(
            "Attack",
            0.027 + 0.026 * phase,
            0.177 + 0.023 * phase,
            0.306 + 0.021 * phase,
            0.459 + 0.024 * phase,
        )
        close = beat("Victory", 0.393 + 0.047 * phase, 0.463 + 0.046 * phase)
        give = beat("Yield", 0.19 + 0.064 * phase, 0.426 + 0.061 * phase)
        chatter = 0.5 + 0.5 * sin(11 * p + j * 3)
        gape = (
            (speak + argue) * (0.249 + 0.376 * chatter)
            + 0.319 * release
            + 0.303 * shock
            + 0.211 * raise_cup
            + 0.086 * stride
        )
        bill = Q(
            Z,
            -side
            * (
                0.29 * speak
                + 0.214 * argue
                + 0.273 * release
                - 0.171 * shock
                - 0.21 * witness
                + 0.169 * pay
                - 0.231 * give
            ),
        ) @ Q(
            X,
            0.217 * response
            - 0.311 * speak
            - 0.167 * argue
            + 0.316 * release
            + 0.474 * give,
        )
        key(f"Mask.{j}", bill)
        key(
            f"Jaw.{j}",
            frame
            @ Q(X, 0.067 + 0.093 * sin(j) + gape - 0.271 * close + 0.213 * give)
            @ frame.inverted(),
        )
        voice = beat(
            "Attack",
            0.217 + 0.013 * j,
            0.317 + 0.014 * j,
            0.617 + 0.012 * j,
            0.789 + 0.012 * j,
        )
        cast = beat(
            "Attack",
            0.34 + 0.012 * j,
            44 / 84 + 0.006 * j,
            0.528 + 0.01 * j,
            0.709 + 0.011 * j,
        )
        rise = beat(
            "Victory",
            0.29 + 0.033 * j,
            0.448 + 0.032 * j,
            0.566 + 0.034 * j,
            0.746 + 0.033 * j,
        )
        angle = tau * j / 8 + 1.48 * cast
        r = (0.218 + 0.094 * sin(angle * 3)) if j else 0
        dest = pt(r * sin(angle), 2.889 - 0.039 * j, 1.301 + r * cos(angle))
        motion = frame @ pt(0, 0.327, -0.102) * voice
        motion = motion.lerp(crown.inverted() @ (dest - top) - (base - neck), cast)
        motion += pt(0.14 * sin(angle), 0, 0.219) * sin(pi * cast)
        motion += pt(-base.x * 0.677, 0.423, 0.537 + 0.146 * sin(angle)) * rise
        key(f"Oath.{j}", Q(Y, tau * (cast + rise)) @ Q(X, 1.33 * cast), motion)
    for j, _ in enumerate(cords):
        key(
            f"Fruit.{j}",
            crown.inverted()
            @ Q(X, response * (0.74 + 0.181 * j))
            @ Q(Y, -0.431 * sway + 0.066 * sin(2 * p + j) * moving),
        )
    for j in range(6):
        n = f"Reed.{j}"
        a = tau * j / 6
        q = Q(
            X,
            -(0.089 + 0.157 * moving + 0.173 * release + 0.563 * dip + 0.287 * sink)
            * cos(a)
            - 0.192 * stride
            + 0.213 * response,
        ) @ Q(
            Y,
            -(0.132 + 0.081 * moving + 0.463 * dip + 0.317 * sink) * sin(a)
            - 0.18 * sway,
        )
        base = rig.data.bones[n].head_local
        row = q.inverted() @ Z
        z = base.z + shift.z + min(row.dot(v) for v in hem[n])
        key(n, q, Z * max(0, 0.019 - z))
    for j in range(3):
        n = f"Pledge.{j}"
        key(
            n,
            spine.inverted()
            @ Q(X, response * (0.823 + 0.124 * j))
            @ Q(Y, -0.61 * sway),
        )
    for s, (a, e, w, h) in arms.items():
        side = int(s)
        if side < 0:
            goal = h + pt(
                -0.093 * stride
                - 0.117 * high
                + 0.141 * answer
                - 0.167 * near
                + 0.16 * listen
                + 0.314 * point
                - 0.206 * draw
                + 0.19 * lift
                + 0.266 * release
                + 0.471 * sweep
                - 0.173 * recover
                - 0.144 * sting
                + 0.117 * shock
                - 0.213 * shy
                - 0.173 * raise_cup
                + 0.273 * witness
                - 0.167 * pay
                + 0.219 * seal
                - 0.146 * falter
                - 0.143 * dip
                - 0.167 * sink,
                0.171 * stride
                + 0.134 * high
                + 0.136 * answer
                + 0.241 * near
                + 0.16 * listen
                + 0.377 * point
                - 0.161 * draw
                + 0.187 * lift
                + 0.451 * release
                + 0.39 * sweep
                + 0.19 * recover
                + 0.201 * sting
                + 0.231 * shock
                + 0.177 * shy
                + 0.161 * raise_cup
                + 0.264 * witness
                + 0.397 * pay
                + 0.114 * seal
                + 0.178 * falter
                + 0.194 * dip
                + 0.24 * sink,
                0.127 * moving
                + 0.067 * stride
                + 0.167 * high
                + 0.071 * answer
                + 0.163 * near
                + 0.074 * listen
                + 0.263 * point
                + 0.29 * draw
                + 0.674 * lift
                + 0.469 * release
                + 0.274 * sweep
                + 0.14 * recover
                + 0.171 * sting
                + 0.319 * shock
                + 0.137 * shy
                + 0.091 * raise_cup
                + 0.317 * witness
                + 0.26 * pay
                + 0.134 * seal
                + 0.163 * falter
                + 0.17 * dip
                + 0.111 * sink,
            )
            turn = (
                0.167 * stride
                - 0.241 * high
                + 0.181 * answer
                - 0.261 * near
                + 0.219 * listen
                + 0.311 * point
                - 0.267 * draw
                - 0.789 * lift
                + 0.117 * release
                + 0.331 * sweep
                - 0.23 * recover
                - 0.49 * sting
                + 0.317 * shock
                - 0.314 * shy
                - 0.231 * raise_cup
                + 0.271 * witness
                + 0.196 * pay
                - 0.341 * seal
                - 0.31 * falter
                - 0.531 * dip
                - 0.377 * sink
            )
            sweep_angle = (
                0.091 * stride
                - 0.234 * high
                + 0.24 * answer
                - 0.317 * near
                + 0.118 * listen
                - 1.277 * point
                - 0.417 * draw
                - 2.31 * lift
                - 0.814 * release
                - 1.147 * sweep
                - 0.416 * recover
                - 0.317 * sting
                - 0.981 * shock
                - 0.46 * shy
                - 0.37 * raise_cup
                - 1.139 * witness
                - 0.713 * pay
                - 0.142 * seal
                - 0.414 * falter
                - 0.713 * dip
                - 0.376 * sink
            )
            wrist = (
                Q(
                    Z,
                    0.221 * stride
                    + 0.926 * point
                    - 0.869 * draw
                    + 0.673 * lift
                    + 0.514 * release
                    + 1.301 * sweep
                    - 0.517 * shock
                    + 0.347 * shy
                    - 0.469 * pay
                    + 0.421 * seal
                    - 0.619 * dip,
                )
                @ Q(X, sweep_angle)
                @ Q(Y, turn)
            )
        else:
            goal = h + pt(
                0.091 * stride
                + 0.093 * high
                - 0.173 * answer
                + 0.141 * near
                - 0.116 * listen
                + 0.117 * point
                - 0.229 * draw
                + 0.218 * lift
                + 0.134 * release
                - 0.28 * sweep
                + 0.162 * recover
                + 0.14 * sting
                - 0.231 * shock
                + 0.149 * shy
                - 0.427 * raise_cup
                + 0.137 * witness
                - 0.13 * pay
                + 0.241 * seal
                - 0.179 * falter
                + 0.167 * dip
                - 0.109 * sink,
                -0.157 * stride
                + 0.133 * high
                + 0.231 * answer
                + 0.157 * near
                + 0.161 * listen
                + 0.18 * point
                + 0.287 * draw
                + 0.178 * lift
                - 0.134 * release
                + 0.231 * sweep
                + 0.287 * recover
                + 0.116 * sting
                + 0.273 * shock
                + 0.18 * shy
                + 0.451 * raise_cup
                + 0.061 * witness
                + 0.137 * pay
                + 0.147 * seal
                + 0.179 * falter
                + 0.107 * dip
                + 0.234 * sink,
                0.079 * moving
                - 0.083 * stride
                + 0.064 * breath
                + 0.097 * high
                + 0.317 * answer
                + 0.161 * near
                + 0.137 * listen
                + 0.081 * point
                + 0.296 * draw
                + 0.136 * lift
                - 0.14 * release
                + 0.217 * sweep
                + 0.32 * recover
                + 0.187 * sting
                + 0.336 * shock
                + 0.121 * shy
                + 0.661 * raise_cup
                - 0.19 * witness
                + 0.312 * pay
                - 0.147 * seal
                + 0.14 * falter
                + 0.213 * dip
                + 0.126 * sink,
            )
            wrist = (
                Q(
                    Z,
                    -0.447 * sway
                    - 0.431 * answer
                    + 0.369 * point
                    - 0.617 * draw
                    + 0.416 * release
                    - 0.319 * sweep
                    + 0.591 * sting
                    - 0.379 * shy
                    - 0.734 * raise_cup
                    + 0.43 * seal
                    + 0.327 * dip,
                )
                @ Q(
                    X,
                    -0.614 * response
                    - 0.413 * answer
                    + 0.37 * lift
                    - 0.274 * shock
                    - 0.711 * raise_cup
                    + 0.441 * witness
                    + 0.371 * sink,
                )
                @ Q(Y, 0.391 * sway - 0.281 * pay - 0.413 * hush)
            )
        # The sceptre and arm turn as one if the tip approaches
        # the floor. Preserve all link lengths and the hand socket.
        for attempt in range(18):
            target = goal - wrist @ (h - w)
            guide = e - a + pt(0.086 * side, -0.139, -0.113)
            delta = target - a
            axis_arm = delta.normalized()
            dist = min(delta.length, (e - a).length + (w - e).length - 0.001)
            target = a + axis_arm * dist
            real = hip + shift + spine @ (target - hip)
            if side > 0:
                break
            lowest = real.z + (spine @ wrist @ (staff + shaft * 0.828 - w)).z
            if lowest > 0.055:
                break
            wrist = spine.inverted() @ Q(Y, 0.136) @ spine @ wrist
        axis = axis_arm
        distance = dist
        length = (
            (e - a).length_squared - (w - e).length_squared + distance * distance
        ) / (2 * distance)
        pole_axis = (guide - axis * axis.dot(guide)).normalized()
        joint = (
            a
            + length * axis
            + pole_axis * sqrt(max(0.00009, (e - a).length_squared - length**2))
        )
        upper = (e - a).rotation_difference(joint - a)
        lower = (w - e).rotation_difference(target - joint)
        key("Arm." + s, upper)
        key(
            "Forearm." + s,
            upper.inverted() @ lower,
            upper.inverted() @ (joint - a) - (e - a),
        )
        key(
            "Hand." + s,
            lower.inverted() @ wrist,
            lower.inverted() @ (target - joint) - (w - e),
        )
        frame = spine @ wrist
        swing = Q(X, response - 0.131 * stride + 0.267 * release - 0.144 * sweep) @ Q(
            Y, -side * (0.131 + 0.277 * moving + 0.243 * shock + 0.437 * dip)
        )
        key("Trail." + s, frame.inverted() @ swing)
        if side < 0:
            key("Sceptre")
        else:
            key("Censer")
            key("Chalice", frame.inverted() @ swing)
            key(
                "Tail",
                Q(X, response + 0.191 * stride - 0.247 * witness - 0.326 * sink)
                @ Q(Y, -0.261 * sway - 0.397 * sink),
            )


bake(rig, (112, 46, 84, 22, 92, 78), pose)
