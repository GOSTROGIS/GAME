"""Plaster Finch · petition layer of the Appeal Masons.
blender -t 1 -b -P plasterfinch.py -- plaster-finch-authored.glb /tmp/plaster_finch/model.glb
"""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
source, destination = map(Path, sys.argv[sys.argv.index("--") + 1 :])
assert source.resolve() != destination.resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
import harbor_mesh as h
from harbor_mesh import (
    oval,
    grid,
    tube,
    group,
    mix,
    material,
    paint,
    joint,
    solve,
    ease,
    path,
    profile,
)
from performance import bake, Q, V, X, Y, Z

F = -Y
old = bpy.data.objects["geometry_0"]
assert len(old.data.vertices) == 30064
rig = h.rig = old.find_armature()
assert rig.name == "plaster_finch skeleton"
# Reuse the pelvis and replace the single wing and detached toe decorations.
for o in list(bpy.context.scene.objects):
    if o.type == "MESH":
        bpy.data.objects.remove(o, do_unlink=True)
rig.name = "Plaster Finch"
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
rig.parent = None
rig.matrix_world.identity()
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "pelvis":
        bones.remove(b)
root = V((0, 0.04, 0.69))
neck = V((0, -0.22, 0.826))
head = V((0, -0.455, 1.104))
jaw = V((0, -0.632, 1.047))
tip = V((0, -1.058, 0.872))
hinge = V((0, -0.895, 0.966))
tail = V((0, 0.334, 0.578))
bones["pelvis"].name = "Root"
bones["Root"].head = root
bones["Root"].tail = neck
joint("Neck", neck, head, "Root")
joint("Head", head, jaw, "Neck")
joint("Jaw", jaw, tip, "Head")
joint("Petition", hinge, hinge + F * 0.174, "Jaw")
joint("Fold", hinge + F * 0.174, hinge + F * 0.362, "Petition")
joint("Banner", V((0, -0.496, 0.797)), V((0, -0.496, 0.36)), "Root")
joint("Tail", tail, tail + Y * 0.451 - Z * 0.186, "Root")
sides = (-1, 1)
arms = {}
legs = {}
eyes = {}
for s in sides:
    k = f".{s}"
    eyes[s] = head + V((s * 0.146, -0.132, 0.031))
    joint("Lid" + k, eyes[s], eyes[s] + Z * 0.054, "Head")
    a = V((s * 0.204, -0.112, 0.898))
    b = V((s * 0.282, 0.163, 0.807))
    c = V((s * 0.312, -0.056, 0.921))
    d = V((s * 0.254, 0.656, 0.455))
    arms[s] = a, b, c, d
    joint("Wing" + k, a, b, "Root")
    joint("Carpus" + k, b, c, "Wing" + k)
    joint("Fan" + k, c, d, "Carpus" + k)
    for i in range(3):
        e = c.lerp(d, 0.291) + Z * (i - 1) * 0.049
        joint(f"Primary.{i}" + k, e, e + Y * 0.298 - Z * 0.141, "Fan" + k)
    a = V((s * 0.144, 0.106, 0.644))
    b = V((s * 0.168, -0.062, 0.433))
    c = V((s * 0.204, 0.183 - s * 0.044, 0.252))
    d = V((s * 0.214, 0.022 - s * 0.044, 0.047))
    legs[s] = a, b, c, d
    joint("Leg" + k, a, b, "Root")
    joint("Shin" + k, b, c, "Leg" + k)
    joint("Tarsus" + k, c, d, "Shin" + k)
    joint("Foot" + k, d, d + F * 0.154, "Tarsus" + k)
for i in range(10):
    b = bones.new("Trace." + str(i))
    b.head = V((0, 0, 0))
    b.tail = Z * 0.016
bpy.ops.object.mode_set(mode="OBJECT")
rng = random.Random(1638)
rf = rng.uniform
source_art = (
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/appeal_masons/plaster-finch-v1.png"
)
feathers = h.front = paint("Lime plumage", source_art)


def tex(x, y):
    return x / 755, 1 - y / 504


def layer(title, r=0.669, m=0.0):
    mat = feathers.copy()
    mat.name = title
    node = mat.node_tree.nodes["Principled BSDF"]
    node.inputs["Roughness"].default_value = r
    node.inputs["Metallic"].default_value = m
    return mat


def pbr(title, color, r=0.66, m=0):
    a = material(title, color)
    a.roughness = r
    a.metallic = m
    return a


red = layer("Mason stripe")
cloth = layer("Mason tabard")
vellum = layer("Mottled parchment")
iron = layer("Steel trowel", 0.41, 0.46)
ink = pbr("Ink", (0.043, 0.021, 0.013))
umber = pbr("Copper scales", (0.197, 0.098, 0.064))
toe = pbr("Russet foot", (0.087, 0.038, 0.024))
brass = pbr("Gilt edge", (0.381, 0.218, 0.091), 0.366, 0.661)
rim = pbr("Worn gold", (0.622, 0.421, 0.219), 0.307, 0.483)
pale = pbr("Limestone", (0.643, 0.525, 0.415))
ash = pbr("Quill", (0.339, 0.243, 0.169))
down = pbr("Straw", (0.506, 0.393, 0.284))
garnet = pbr("Seal wax", (0.163, 0.019, 0.011), 0.309)
wax = pbr("Seal pattern", (0.347, 0.048, 0.019), 0.284)
cord = pbr("Sealing tape", (0.088, 0.016, 0.011))
ivory = pbr("Chalk", (0.872, 0.785, 0.642))
ivory.use_nodes = True
node = ivory.node_tree.nodes["Principled BSDF"]
node.inputs["Emission Strength"].default_value = 0.441
node.inputs["Emission Color"].default_value = ivory.diffuse_color
black = pbr("Pupil", (0.003, 0.0016, 0.002), 0.157)
sienna = pbr("Iris", (0.155, 0.037, 0.009), 0.254)
shine = pbr("Catchlight", (0.819, 0.778, 0.689), 0.147)
body = group("Root")
face = group("Head")
bill = group("Jaw")


def arc(points, r, w, m, n=11, k=6):
    tube(lambda t: path(points, t), r, w, m, n, k)


def ring(c, a, b, r, w, m, n=22, k=6):
    tube(lambda v: c + a * cos(v * tau) + b * sin(v * tau), r, w, m, n, k)


def bead(p, r, w, m, n=9):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def plume(p, d, n, w, r, patch=(309, 134), m=feathers, rib=False):
    # Two vanes meet on a ridged rachis, flaring apart toward the tip.
    a = d.cross(n).normalized()
    n = a.cross(d).normalized()
    a0 = rf(-0.167, 0.167)

    def at(t, v):
        q = v * 2 - 1
        width = r * (sin(t * pi) ** 0.669 + 0.001) * (1 + 0.15 * q)
        cut = sin(t * 31 + a0 * 12) * 0.021 * abs(q)
        p1 = p + d * t + n * r * (0.27 * sin(t * pi) + 0.081 * t)
        p1 += width * (a * (q + a0 * t) - n * (0.331 * abs(q) + cut))
        p1 -= d * (cut * abs(q) * min(1, t * 4))
        return p1, w, tex(patch[0] + q * 11 - 19 * t, patch[1] + 14 * t - 3 * q)

    grid(12 if rib else 6, 6 if rib else 4, at, m)
    if rib:
        tube(
            lambda t: at(t, 0.5)[0] + n * 0.0012,
            lambda t: 0.0024 * (1 - t) + 0.00037,
            w,
            ash,
            12,
            4,
        )
        for i in range(3):
            u = 0.398 + i * 0.172
            arc(
                [at(u, 0.521)[0], at(u + 0.048, 0.784)[0], at(u + 0.118, 0.986)[0]],
                0.00064,
                w,
                down if m == feathers else cord,
                4,
                3,
            )


def coat(p, x, y, z, w, rows, n, patch=(322, 137), tip=0.121):
    oval(p, x, y, z, feathers, w, 24, 14, tex(*patch))
    for i in range(rows):
        angle = -1.287 + 2.686 * i / rows
        for j in range(n):
            a = tau * (j + 0.51 * (i % 2) + rf(-0.261, 0.261)) / n
            normal = (x.normalized() * sin(a) + y.normalized() * cos(a)) * cos(
                angle
            ) + z.normalized() * sin(angle)
            d = Y * 0.897 - Z * (0.115 + 0.316 * cos(angle)) + X * rf(-0.143, 0.143)
            d -= normal * d.dot(normal)
            if d.length < 0.033:
                d = Y
            d = (d.normalized() + normal * rf(0.044, 0.148)) * rf(0.72, 1.11) * tip
            start = p + (x * sin(a) + y * cos(a)) * cos(angle) + z * sin(angle)
            plume(
                start,
                d,
                normal,
                w,
                rf(0.196, 0.357) * tip,
                (patch[0] + rf(-17, 18), patch[1] + rf(-10, 11)),
            )


coat(root, Y * 0.541, X * 0.297, Z * 0.299, body, 15, 28, (315, 131), 0.128)
oval(
    root + Y * 0.258 - Z * 0.088,
    X * 0.229,
    Y * 0.293,
    Z * 0.166,
    feathers,
    body,
    21,
    12,
    tex(251, 173),
)
# The neck follows the diagonal bill stroke with a full feather mantle.
axis = (head - neck).normalized()
lateral = X.cross(axis).normalized()


def collar(t, v):
    a = tau * v
    r = 0.239 - 0.059 * t + 0.017 * sin(t * tau)
    p = neck.lerp(head, t) + (X * sin(a) + lateral * cos(a)) * r
    return (
        p,
        mix("Neck", "Head", ease((t - 0.271) / 0.682)),
        tex(457 + 27 * sin(a), 172 - 93 * t),
    )


grid(19, 36, collar, feathers, True)
for i in range(9):
    for j in range(22):
        t = (i + 0.4) / 9
        v = (j + 0.5 * (i % 2) + rf(-0.23, 0.23)) / 22
        n = X * sin(v * tau) + lateral * cos(v * tau)
        p, w, _ = collar(t, v)
        plume(
            p,
            -axis * 0.121 + n * 0.027 + Y * 0.041,
            n,
            w,
            rf(0.023, 0.044),
            (461 + rf(-13, 17), 121 + rf(-6, 11)),
        )
# Finch face, short bill and hinged lower trowel.
oval(head, X * 0.204, Y * 0.219, Z * 0.201, feathers, face, 29, 20, tex(473, 58))
for i in range(23):
    u = -1.21 + i * 0.122
    for j in range(37):
        v = tau * (j + 0.49 * (i % 2) + rf(-0.147, 0.147)) / 37
        n = (X * sin(v) + F * cos(v)) * cos(u) + Z * sin(u)
        p = head + V((n.x * 0.204, n.y * 0.219, n.z * 0.201))
        if (
            min((p - o).length for o in eyes.values()) < 0.071
            or (p - jaw).length < 0.106
        ):
            continue
        d = Y - Z * 0.274 + X * rf(-0.117, 0.117)
        d -= n * d.dot(n)
        plume(
            p,
            (d.normalized() + n * rf(0.074, 0.269)) * rf(0.047, 0.079),
            n,
            face,
            rf(0.009, 0.023),
            (475 + rf(-11, 27), 54 + rf(-19, 17)),
        )
for s in sides:
    p = eyes[s]
    n = (X * s + F * 0.717 + Z * 0.092).normalized()
    d = Z.cross(n).normalized()
    l = n.cross(d).normalized()
    oval(p, n * 0.037, d * 0.044, l * 0.041, ink, face, 20, 12)
    oval(p + n * 0.018, n * 0.027, d * 0.037, l * 0.035, black, face, 21, 13)
    oval(p + n * 0.031, n * 0.016, d * 0.027, l * 0.029, sienna, face, 21, 13)
    oval(p + n * 0.036, n * 0.013, d * 0.021, l * 0.022, black, face, 21, 13)
    for i in range(17):
        a = i * tau / 17
        q = p + n * 0.04 + (d * cos(a) + l * sin(a)) * 0.024
        bead(q, 0.0018, face, umber, 5)
    bead(p + n * 0.046 + d * 0.007 + l * 0.011, 0.0042, face, shine, 10)
    bead(p + n * 0.046 - d * 0.011 - l * 0.007, 0.0017, face, down, 7)
    ring(p + n * 0.012, d * 0.048, l * 0.037, 0.0049, face, ash, 29)

    def lid(t, v):
        a = v * pi
        b = 0.632 + 1.324 * t
        point = p + d * cos(a) * 0.052 + (l * sin(b) + n * cos(b)) * 0.051 * sin(a)
        return point, group("Lid." + str(s)), tex(521 + 13 * cos(a), 57 + 4 * t)

    grid(6, 19, lid, feathers, True)
    for j in range(13):
        q = p + n * 0.023 + l * (0.032 + 0.00009 * j * j) + d * (j - 6) * 0.007
        plume(
            q,
            Y * rf(0.048, 0.098) + Z * rf(0.015, 0.038) + n * 0.019,
            n,
            face,
            0.012,
            (482, 62),
        )


def maxilla(t, v):
    a = tau * v
    d, z, r = profile(
        [
            (0, 0.012, 0.083),
            (0.063, 0.043, 0.066),
            (0.124, 0.017, 0.049),
            (0.161, -0.011, 0.028),
            (0.198, -0.049, 0.001),
        ],
        t,
    )
    return (
        jaw + F * d + Z * z + (X * sin(a) + Z * 0.776 * cos(a)) * r,
        face,
        tex(557 + 36 * t - 4 * sin(a), 88 + 33 * t - 3 * cos(a)),
    )


grid(19, 21, maxilla, feathers, True)
for s in sides:
    p = jaw + V((0.057 * s, -0.08, 0.06))
    n = V((0.681 * s, -0.514, 0.483))
    oval(p, X * 0.011, Y * 0.023, Z * 0.007, ink, face)
    arc(
        [
            p + Z * 0.009 + Y * 0.014,
            p + n * 0.012 + Z * 0.008,
            p + F * 0.027 - Z * 0.006,
        ],
        0.003,
        face,
        umber,
    )


def blade(t, v):
    q = 2 * v - 1
    r = profile(
        [(0.044,), (0.079,), (0.106,), (0.122,), (0.111,), (0.084,), (0.009,)], t
    )[0]
    p = jaw.lerp(tip, t) - Z * 0.038 * sin(pi * t)
    p += X * q * r + Z * r * 0.304 * q * q + Y * r * 0.142 * abs(q)
    return p, bill, tex(553 + 102 * t - 8 * q, 116 + 67 * t + 11 * q)


grid(31, 14, blade, iron, True)
grid(
    31,
    14,
    lambda t, v: (
        blade(t, v)[0] - Z * (0.004 + 0.014 * sin(pi * t)),
        bill,
        tex(577 + 59 * t, 147 + 27 * t + 17 * v),
    ),
    iron,
)
for side in (0, 1):
    tube(
        lambda t: blade(t, side)[0] - Z * 0.003,
        lambda t: 0.004 + 0.005 * sin(pi * t),
        bill,
        brass,
        32,
        7,
    )
    n = X * (2 * side - 1)
    p = jaw + n * 0.062
    oval(p, X * 0.022, Y * 0.038, Z * 0.039, iron, bill, 18, 11, tex(582, 142))
    ring(p + n * 0.017, Y * 0.024, Z * 0.024, 0.0033, bill, brass)
    bead(p + n * 0.023, 0.0095, bill, rim)
    for i in range(7):
        q = blade(0.228 + i * 0.079, side)[0]
        bead(q + Z * 0.001, 0.0035, bill, rim, 6)
arc(
    [blade(t, 0.5)[0] + Z * 0.002 for t in (0, 0.226, 0.496, 0.792, 1)],
    0.0031,
    bill,
    rim,
    22,
)
# The folded plea hinges on a little crimp in the trowel. Its lower
# fold can lift independently of the upper fold when the bird stoops.
tube(lambda t: hinge + X * (t - 0.5) * 0.15, 0.009, bill, brass)
for s in sides:
    arc(
        [
            hinge + X * s * 0.071,
            hinge + X * s * 0.074 + Y * 0.018 - Z * 0.023,
            blade(0.57, 0.5 + s * 0.26)[0],
        ],
        0.007,
        bill,
        brass,
    )


def paperWeight(t):
    return mix("Petition", "Fold", ease((t - 0.431) / 0.116))


def petition(t, v):
    return (
        hinge
        + F * (0.349 * t + 0.008 * sin(16 * v) * t**4)
        + X * 0.277 * (v - 0.5)
        + Z * (0.009 * sin(pi * v) + 0.003 * sin(t * 11 + 7 * v))
    )


def leaf(t, v):
    return (
        petition(t, v),
        paperWeight(t),
        tex(621 + 61 * v + 21 * t, 192 + 23 * t - 11 * v),
    )


grid(16, 25, leaf, vellum, True)
grid(
    16,
    25,
    lambda t, v: (
        petition(t, v) - Z * 0.011 + X * 0.004,
        paperWeight(t),
        tex(629 + 47 * v, 201 + 19 * t),
    ),
    vellum,
)
for i in (0, 1):
    arc(
        [petition(i, 0), petition(i, 0.32), petition(i, 0.681), petition(i, 1)],
        0.003,
        paperWeight(i),
        down,
        18,
        5,
    )
    tube(lambda t: petition(t, i), 0.003, paperWeight, down, 17, 5)
grid(
    12,
    16,
    lambda t, v: (
        petition(0.58 * t, 0.5 + (v - 0.5) * (1 - t)) + Z * (0.008 + t * 0.003),
        paperWeight(0.58 * t),
        tex(626 + 48 * v, 182 + 14 * t),
    ),
    cloth,
    True,
)
for i in (0, 1):
    tube(
        lambda t: petition(0.58 * t, i + (0.5 - i) * t) + Z * 0.011,
        0.0023,
        lambda t: paperWeight(0.58 * t),
        ash,
        14,
        4,
    )
for j in range(5):
    a = 0.69 + j * 0.058
    tube(
        lambda t: petition(a, 0.1 + 0.637 * t) + Z * 0.003 + F * 0.001 * sin(t * 61),
        lambda t: 0.0012 * (1 - t**6),
        paperWeight(a),
        ash,
        16,
        4,
    )


def seal(c, u, v, r, w):
    n = u.cross(v).normalized()
    oval(c, u * r, v * r, n * r * 0.304, garnet, w, 20, 9)
    ring(c + n * r * 0.249, u * r * 0.762, v * r * 0.721, 0.0029, w, wax)
    arc(
        [
            c + n * r * 0.311 + v * r * y + u * r * x
            for x, y in [
                (-0.41, -0.266),
                (-0.41, 0.19),
                (0, 0.481),
                (0.41, 0.19),
                (0.41, -0.266),
            ]
        ],
        r * 0.075,
        w,
        wax,
        9,
    )
    arc([c + n * r * 0.311, c + n * r * 0.311 - v * r * 0.47], r * 0.057, w, wax, 3)


seal(petition(0.594, 0.5) + Z * 0.014, -X, F, 0.039, group("Fold"))
seal(petition(0.594, 0.5) - Z * 0.015, X, F, 0.039, group("Fold"))
for j in sides:
    for i in sides:
        tube(
            lambda t: petition(0.59 + t * 0.41, 0.5 + i * 0.044)
            + Z * (0.017 * j - 0.004),
            0.0038,
            group("Fold"),
            cord,
            12,
        )
# The forking red badge of the Appeal Masons, on its own cloth bib.
buck = group("Banner")


def banner(t, v):
    return V(
        (
            0.206 * (v - 0.5) * (1 - 0.374 * t**3),
            -0.496 - 0.058 * sin(pi * t) - 0.004 * sin(21 * v),
            0.797 - t * (0.344 + 0.071 * (1 - abs(v - 0.5) * 2)) + 0.004 * sin(v * 43),
        )
    )


grid(
    15,
    23,
    lambda t, v: (banner(t, v), buck, tex(438 + 56 * v, 237 + 104 * t)),
    cloth,
    True,
)
for j in (0, 1):
    tube(lambda t: banner(t, j), 0.005, buck, ash, 14)
for j in range(21):
    p = banner(0.996, j / 21)
    arc(
        [p, p - Z * 0.008, p - Z * rf(0.012, 0.031) + X * rf(-0.018, 0.015)],
        0.0022,
        buck,
        down,
        5,
        4,
    )


def collarPoint(v):
    a = tau * v
    return (
        Y * 0.018
        + X * 0.295 * sin(a)
        + F * (0.512 if cos(a) > 0 else 0.29) * cos(a)
        + Z
        * (
            0.884
            - 0.076 * cos(a)
            + 0.068 * cos(a) ** 2
            - 0.119 * max(0, cos(a)) ** 4
            - 0.116 * max(0, -cos(a)) ** 2
        )
    )


grid(
    7,
    76,
    lambda t, v: (
        collarPoint(v) + Z * (t - 0.5) * 0.084,
        body,
        tex(449 + 52 * sin(11 * v), 232 - 17 * t),
    ),
    cloth,
)
for i in sides:
    tube(lambda t: collarPoint(t) + Z * 0.041 * i, 0.006, body, ash, 74)
for side in sides:
    p = collarPoint(0.147 * side)
    n = (X * side + F * 0.492).normalized()
    u = Z.cross(n)
    ring(p + n * 0.016, u * 0.049, Z * 0.057, 0.01, body, brass, 22)
    bead(p + n * 0.026, 0.019, body, rim)
    # Paper rolls tucked against each flank. The inner rim winds
    # through two turns and the tie returns to the shoulder buckle.
    for i in range(2):
        center = V((side * (0.312 + 0.023 * i), -0.036, 0.553 + 0.108 * i))
        axis = (F + X * side * 0.147 + Z * 0.264).normalized()
        d = axis.cross(Z).normalized()
        b = axis.cross(d)

        def roll(t, v):
            a = v * 13.147
            r = 0.026 + 0.034 * v
            return (
                center
                + axis * ((t - 0.5) * (0.332 - 0.053 * i) + 0.005 * sin(6 * a))
                + (d * cos(a) + b * sin(a)) * r,
                body,
                tex(271 + 28 * t, 284 + 14 * sin(a)),
            )

        grid(6, 58, roll, vellum)
        for j in (0, 1):
            tube(lambda t: roll(j, t)[0], 0.0022, body, down, 53, 4)
        ring(center, d * 0.061, b * 0.061, 0.005, body, cord)
        arc(
            [p, center + X * side * 0.067 + Z * 0.049, center + X * side * 0.058],
            0.0064,
            body,
            cord,
        )
        if i == 0:
            seal(center + X * side * 0.061, Y * side, Z, 0.035, body)
for s in sides:
    k = f".{s}"
    a, b, c, d = arms[s]
    w = group("Wing" + k)
    elbow = group("Carpus" + k)
    fan = group("Fan" + k)
    for p, q, weight in [(a, b, w), (b, c, elbow)]:
        tube(
            lambda t: p.lerp(q, t),
            lambda t: 0.086 - 0.022 * t,
            weight,
            feathers,
            12,
            12,
            lambda t, v: tex(307 + 18 * sin(v * tau), 115 + t * 32),
        )
    oval(b, X * 0.081, Y * 0.093, Z * 0.082, feathers, w, 16, 9, tex(287, 149))
    oval(c, X * 0.078, Y * 0.11, Z * 0.068, feathers, fan, 15, 10, tex(301, 135))
    for j in range(12):
        t = j / 11
        p = c + X * s * 0.018 + Y * (t * 0.157) + Z * (0.017 - 0.136 * t)
        end = d + V(
            (
                s * (0.076 - 0.076 * t),
                0.149 * sin(t * pi) - 0.285 * t * t,
                0.112 - 0.282 * t - 0.02 * sin(pi * t),
            )
        )
        n = (X * s + Z * (0.61 - 0.637 * t)).normalized()
        wt = group(f"Primary.{j//4}" + k)
        patch = (
            (198 + rf(-8, 11), 228 + rf(-7, 11))
            if j in [4, 5, 6, 7, 8]
            else (281 + rf(-14, 8), 147 + rf(-6, 21))
        )
        plume(
            p,
            end - p,
            n,
            wt,
            0.087,
            patch,
            red if j in [4, 5, 6, 7, 8] else feathers,
            True,
        )
    for j in range(10):
        t = (j + 0.5) / 10
        p = a.lerp(b, t)
        n = (X * s + Z * 0.286).normalized()
        plume(
            p + X * s * 0.062,
            Y * 0.216 + Z * (-0.118 - 0.031 * t) + X * s * 0.056,
            n,
            w,
            0.089,
            (263 + rf(-21, 27), 156),
            feathers,
            True,
        )
        plume(
            c + Y * 0.111 * t + Z * 0.043 + X * s * 0.066,
            Y * (0.349 + 0.016 * t) + Z * (-0.023 - 0.226 * t) + X * s * 0.041,
            n,
            fan,
            0.066,
            (302 + rf(-13, 18), 128),
            feathers,
            True,
        )
    for j in range(36):
        t = j / 36
        n = X * s * cos(t * pi) + Z * sin(t * pi)
        plume(
            c + n * 0.066 + Y * rf(-0.02, 0.029),
            n * 0.029 + Y * rf(0.119, 0.227) - Z * rf(0.029, 0.081),
            n,
            fan,
            0.041,
            (314 + rf(-14, 18), 122),
        )
    a, b, c, d = legs[s]
    thigh = group("Leg" + k)
    shin = group("Shin" + k)
    met = group("Tarsus" + k)
    foot = group("Foot" + k)
    oval(
        a.lerp(b, 0.43),
        X * 0.1,
        Y * 0.121,
        Z * 0.149,
        feathers,
        thigh,
        18,
        11,
        tex(304, 146),
    )
    tube(
        lambda t: b.lerp(c, t),
        lambda t: 0.091 - 0.056 * t,
        shin,
        feathers,
        12,
        15,
        lambda t, v: tex(239 + 16 * sin(tau * v), 305 + 33 * t),
    )
    for j in range(59):
        v = tau * j / 59
        n = X * sin(v) + Y * cos(v)
        p = b.lerp(c, rf(0, 0.52)) + n * 0.071
        plume(p, (c - b) * rf(0.43, 0.737) + n * 0.009, n, shin, 0.027, (252, 317))
    bead(c, 0.039, met, toe, 15)
    tube(
        lambda t: c.lerp(d, t),
        lambda t: 0.025 + 0.012 * cos(t * pi) ** 2,
        met,
        toe,
        12,
        11,
    )
    line = (d - c).normalized()
    n = X.cross(line).normalized()
    for j in range(10):
        r = 0.026 + 0.009 * cos(j * pi / 10) ** 2
        ring(c.lerp(d, j / 10), n * r, n.cross(line) * r, 0.0033, met, umber, 12, 5)
    oval(d, X * 0.041, Y * 0.049, Z * 0.04, toe, foot, 14, 9)
    # Three leading toes and one opposed hallux per foot.
    for j in (-1, 0, 1, 2):
        out = (
            (F + X * 0.792 * j + X * s * 0.044).normalized()
            if j != 2
            else (Y - X * s * 0.381).normalized()
        )
        length = 0.208 - 0.033 * abs(j)

        def digit(t):
            return (
                d
                + out * (length * t)
                + Z * (0.0043 * sin(t * 17) - 0.021 * sin(t * pi) + 0.007 * t * t)
            )

        tube(digit, lambda t: 0.021 - 0.007 * t, foot, toe, 20, 9)
        for i in range(7):
            t = (i + 0.73) / 8
            q = digit(t)
            r = 0.0215 - 0.006 * t
            ring(q, Z * r, Z.cross(out) * r, 0.0028, foot, umber, 12, 4)
        p = digit(1)
        arc(
            [
                p,
                p + out * 0.036 + Z * 0.002,
                p + out * 0.057 - Z * 0.013,
                p + out * 0.071 - Z * 0.052,
            ],
            lambda t: 0.015 * (1 - t * t) + 0.00047,
            foot,
            ash,
            13,
            7,
        )
        arc(
            [p + Z * 0.014, p + out * 0.031 + Z * 0.014, p + out * 0.057 - Z * 0.006],
            lambda t: 0.0023 * (1 - t),
            foot,
            down,
            7,
            4,
        )
for j in range(-5, 6):
    p = tail + X * j * 0.019 + Z * 0.007 * abs(j)
    d = V((0.037 * j, 0.695 - 0.014 * abs(j), -0.352 + 0.024 * abs(j)))
    plume(p, d, Z, group("Tail"), 0.062, (283, 144), feathers, True)
    plume(p + Z * 0.021, d * 0.645, Z, group("Tail"), 0.056, (313, 136))
for i in range(61):
    a = tau * i / 61
    n = X * sin(a) + Z * cos(a)
    p = tail + n * 0.134 + Y * 0.064
    plume(
        p,
        Y * rf(0.133, 0.294) + n * 0.014 - Z * 0.116,
        n,
        group("Tail"),
        0.047,
        (312, 139),
    )
# The petition droops in the hand-rest pose, then folds clear of the
# lower edge while the bird crouches.
for i, w in enumerate(h.weights):
    if w[0][0] in ("Petition", "Fold"):
        h.verts[i] = hinge + Q(X, 0.378) @ (h.verts[i] - hinge)
bpy.ops.object.mode_set(mode="EDIT")
fold = rig.data.edit_bones["Fold"]
fold.head = hinge + Q(X, 0.378) @ (fold.head - hinge)
fold.tail = hinge + Q(X, 0.378) @ (fold.tail - hinge)
bpy.ops.object.mode_set(mode="OBJECT")
for p in h.verts:
    p.z = max(0.0004, p.z)
# The white cut follows the sampled bill tip. The ten joints are
# independent of the pelvis, so the completed arc stays in one place.
for i in range(9):
    w0 = "Trace." + str(i)
    w1 = "Trace." + str(i + 1)
    grid(
        7,
        4,
        lambda t, v: (
            V(
                (
                    0,
                    0.056 * (v - 0.5) * (1 + 0.14 * sin(16 * t + i)),
                    0.0046 - 0.0058 * abs(v - 0.5),
                )
            ),
            mix(w0, w1, t),
            (t, v),
        ),
        ivory,
    )
    for j in range(6):
        f = rf(0.053, 0.931)
        p = V((0, rf(-0.049, 0.061), 0.004))
        oval(
            p,
            X * rf(0.003, 0.014),
            Y * rf(0.001, 0.006),
            Z * 0.002,
            ivory,
            mix(w0, w1, f),
            5,
            3,
        )
h.finish("Petition layer")
counts = {"Idle": 92, "Move": 30, "Attack": 84, "Hit": 18, "Victory": 66, "Yield": 56}


def sweep(f):
    return -1 + 2 * ease((f - 12) / 18)


def beak(turn, neckTurn, gaze, openBill, shift):
    return (
        root
        + shift
        + turn @ (neck - root)
        + neckTurn @ (head - neck)
        + gaze @ (jaw - head)
        + openBill @ (tip - jaw)
    )


def chalk(f):
    u = sweep(f)
    a = Q(Z, 0.207 * u) @ Q(X, 0.522)
    b = Q(Z, 0.553 * u) @ Q(X, 0.977)
    c = Q(Z, 0.772 * u) @ Q(X, 0.714)
    return beak(a, b, c, c, V((0.037 * u, -0.079, -0.137)))


def pose(name, t, p, key, beat):
    f = round(t * counts[name])
    atk = lambda a, b, c, d: beat("Attack", a / 84, b / 84, c / 84, d / 84)
    step = name == "Move"
    sway = step * sin(p)
    bounce = step * sin(p * 2)
    idle = (name == "Idle") * sin(p)
    look = (
        beat("Idle", 0.101, 0.225, 0.395, 0.461)
        - beat("Idle", 0.53, 0.682, 0.719, 0.921) * 0.52
    )
    pick = beat("Idle", 0.302, 0.373, 0.403, 0.477)
    scrape = atk(2, 12, 30, 38)
    lift = atk(1, 9, 46, 59)
    wheel = atk(30, 34, 35, 42)
    drive = atk(30, 43, 43, 68)
    cut = atk(34, 43, 43, 54)
    counter = atk(43, 49, 52, 61)
    duck = atk(46, 53, 55, 68)
    tuck = atk(54, 68, 69, 84)
    hit = beat("Hit", 0, 0.207, 0.237, 0.658)
    rock = beat("Hit", 0.218, 0.471, 0.548, 1)
    soar = beat("Victory", 0.081, 0.318, 0.608, 0.936)
    beatWing = soar * sin(p * 3.38)
    chirp = beat("Victory", 0.214, 0.316, 0.339, 0.419) + beat(
        "Victory", 0.46, 0.54, 0.564, 0.643
    )
    dip = beat("Yield", 0.046, 0.634)
    bow = beat("Yield", 0.421, 0.903)
    u = sweep(f)
    shift = V(
        (
            0.026 * sway
            + 0.037 * u * scrape
            + 0.056 * wheel
            - 0.074 * counter
            + 0.071 * hit
            - 0.031 * dip,
            -0.036 * pick
            - 0.079 * scrape
            - 0.732 * drive
            + 0.041 * counter
            + 0.073 * hit
            - 0.043 * soar
            + 0.029 * dip,
            0.014 * idle
            - 0.041 * pick
            + 0.021 * bounce
            - 0.033 * step
            - 0.137 * scrape
            + 0.023 * wheel
            - 0.071 * cut
            - 0.022 * drive
            - 0.095 * duck
            + 0.026 * tuck
            - 0.041 * hit
            - 0.067 * rock
            + 0.014 * soar
            + 0.022 * beatWing
            - 0.17 * dip
            - 0.059 * bow,
        )
    )
    yaw = (
        0.053 * look
        + 0.094 * sway
        + 0.207 * u * scrape
        + 0.311 * wheel
        - 0.319 * counter
        + 0.113 * tuck
        - 0.229 * hit
        + 0.102 * rock
        + 0.146 * beatWing
        + 0.262 * bow
    )
    pitch = (
        0.034 * idle
        + 0.061 * bounce
        + 0.102 * pick
        + 0.522 * scrape
        + 0.161 * cut
        + 0.154 * duck
        - 0.104 * tuck
        - 0.16 * hit
        + 0.141 * rock
        - 0.134 * soar
        + 0.206 * dip
        + 0.109 * bow
    )
    turn = (
        Q(Z, yaw)
        @ Q(X, pitch)
        @ Q(
            Y,
            -0.073 * sway - 0.117 * wheel + 0.106 * counter + 0.174 * hit + 0.121 * dip,
        )
    )
    neckTurn = Q(
        Z,
        yaw
        + 0.094 * look
        - 0.096 * sway
        + 0.346 * u * scrape
        + 0.374 * wheel
        - 0.296 * counter
        + 0.162 * hit
        - 0.101 * beatWing,
    ) @ Q(
        X,
        pitch
        + 0.131 * pick
        + 0.029 * bounce
        + 0.455 * scrape
        + 0.271 * cut
        - 0.086 * counter
        - 0.11 * soar
        + 0.104 * chirp
        + 0.198 * bow,
    )
    gaze = (
        Q(
            Z,
            0.51 * look
            - 0.041 * sway
            + 0.772 * u * scrape
            + 0.973 * wheel
            - 0.933 * counter
            + 0.189 * tuck
            - 0.206 * hit
            + 0.125 * rock
            + 0.388 * beatWing
            - 0.236 * bow,
        )
        @ Q(
            X,
            -0.051 * idle
            + 0.062 * bounce
            + 0.28 * pick
            + 0.714 * scrape
            + 0.149 * cut
            + 0.271 * duck
            - 0.196 * tuck
            - 0.209 * hit
            + 0.19 * rock
            - 0.301 * soar
            + 0.225 * chirp
            + 0.422 * dip
            + 0.195 * bow,
        )
        @ Q(
            Y,
            0.189 * look
            - 0.102 * sway
            + 0.176 * wheel
            - 0.181 * counter
            + 0.216 * hit
            + 0.128 * soar
            + 0.241 * dip,
        )
    )
    hingeRot = gaze @ Q(
        X,
        0.076 * idle
        + 0.065 * pick
        + 0.078 * bounce
        + 0.186 * wheel
        - 0.052 * cut
        + 0.119 * counter
        + 0.062 * tuck
        + 0.185 * hit
        + 0.289 * chirp
        + 0.124 * dip,
    )
    mark = beak(turn, neckTurn, gaze, hingeRot, shift)
    dz = Z * (0.008 - mark.z) * scrape
    key("Root", turn, shift)
    key("Neck", turn.inverted() @ neckTurn)
    key("Head", neckTurn.inverted() @ gaze, neckTurn.inverted() @ dz)
    key("Jaw", gaze.inverted() @ hingeRot)
    key(
        "Petition",
        Q(
            X,
            -0.106 * idle
            + 0.072 * look
            - 0.113 * bounce
            - 1.068 * lift
            - 0.276 * scrape
            - 0.367 * cut
            + 0.144 * duck
            - 0.54 * hit
            + 0.117 * rock
            - 0.32 * soar
            + 0.199 * chirp
            - 0.529 * dip,
        ),
    )
    key(
        "Fold",
        Q(
            X,
            0.338 * (1 - lift)
            + 0.092 * idle
            + 0.183 * bounce
            - 0.192 * scrape
            - 0.496 * wheel
            - 0.461 * cut
            + 0.144 * counter
            + 0.128 * duck
            + 0.211 * hit
            - 0.166 * rock
            + 0.235 * beatWing
            - 0.181 * dip,
        ),
    )
    key(
        "Tail",
        Q(
            Z,
            -0.163 * look
            - 0.169 * sway
            - 0.227 * u * scrape
            + 0.303 * wheel
            + 0.498 * counter
            + 0.231 * hit
            - 0.161 * beatWing
            - 0.336 * dip,
        )
        @ Q(
            X,
            0.096 * idle
            - 0.117 * bounce
            + 0.077 * pick
            - 0.086 * scrape
            + 0.089 * wheel
            - 0.121 * cut
            - 0.156 * duck
            + 0.292 * tuck
            + 0.451 * hit
            + 0.319 * soar
            + 0.148 * beatWing
            - 0.109 * dip,
        ),
    )
    key(
        "Banner",
        turn.inverted()
        @ Q(Z, yaw)
        @ Q(
            X,
            0.044 * idle
            - 0.125 * sway
            - 0.087 * bounce
            + 0.561 * scrape
            + 0.266 * wheel
            + 0.269 * cut
            + 0.386 * duck
            + 0.151 * hit
            + 0.119 * rock
            - 0.111 * soar
            + 0.547 * dip
            + 0.248 * bow,
        ),
    )
    blink = (
        beat("Idle", 0.402, 0.433, 0.45, 0.488)
        + beat("Move", 0.51, 0.57, 0.604, 0.68)
        + atk(4, 6, 7, 10)
        + atk(47, 49, 50, 52)
        + hit
        + beat("Victory", 0.617, 0.659, 0.67, 0.723)
        + bow
    )
    for i in range(10):
        label = "Trace." + str(i)
        # Draw one sector at a time. Retreat along the same curve
        # before collapsing the entire line into the resting pose.
        cursor = min(f, 30 - 18 * ease((f - 51) / 14))
        point = chalk(min(cursor, 12 + i * 2))
        point.z = 0
        shown = atk(11, 12, 52, 66)
        key(label, Q(), point if name == "Attack" and 11 <= f <= 66 else root)
        marker = rig.pose.bones[label]
        marker.scale = V((1, 1, 1)) * max(shown, 0.00001)
        marker.keyframe_insert("scale", frame=f)
    for s in sides:
        k = f".{s}"
        key("Lid" + k, Q(V((0.717, s, 0)).normalized(), 1.345 * blink))
        flare = (
            0.026 * idle
            + 0.079 * pick
            + 0.105 * bounce
            + 0.129 * step
            + 0.452 * scrape
            + 0.619 * wheel
            + 0.876 * cut
            + 0.426 * counter
            - 0.062 * duck
            + 0.153 * tuck
            + 0.634 * hit
            + 0.17 * rock
            + 1.126 * soar
            + 0.206 * beatWing
            + 0.404 * dip
        )
        flutter = (
            0.026 * idle
            + 0.119 * sway * s
            + 0.073 * bounce
            - 0.077 * scrape
            + 0.309 * wheel
            - 0.148 * cut
            + 0.165 * counter
            - 0.052 * duck
            + 0.166 * tuck
            + 0.414 * hit
            - 0.09 * rock
            + 0.352 * soar
            + 0.581 * beatWing
            - 0.055 * dip
        )
        key("Wing" + k, Q(X, flutter) @ Q(Z, -s * flare * 0.794))
        key("Carpus" + k, Q(Z, s * 0.396 * flare) @ Q(X, -0.368 * flutter))
        key(
            "Fan" + k,
            Q(Z, -s * 0.908 * flare) @ Q(X, 0.711 * flutter) @ Q(Y, s * 0.344 * flare),
        )
        for i in range(3):
            key(
                f"Primary.{i}" + k,
                Q(Z, s * (i - 1) * 0.178 * flare)
                @ Q(
                    X,
                    (1 - i) * 0.152 * flare
                    + 0.033 * idle
                    - 0.124 * bounce
                    - 0.114 * wheel
                    + 0.166 * counter
                    - 0.153 * beatWing,
                ),
            )
        a, b, c, d = legs[s]
        phase = p + pi * (s < 0)
        high = step * max(0, sin(phase)) ** 2
        q = ease((f - (29 if s > 0 else 36)) / 7) if name == "Attack" else 0
        r = ease((f - (48 if s > 0 else 58)) / 10) if name == "Attack" else 0
        spring = sin(pi * q) + sin(pi * r)
        dest = (
            d
            + F * (0.681 * (q - r) - 0.136 * step * cos(phase))
            + Z * (0.109 * high + 0.138 * spring)
        )
        hip = root + shift + turn @ (a - root)
        # The crouch folds the hock toward the rump. Solve each link
        # against the planted tarsus rather than dragging the toes.
        axis = dest - hip
        leg = (b - a).length
        shin = (c - b).length
        tarsus = (d - c).length
        axisLen = min(axis.length, leg + shin + tarsus - 0.005)
        direction = axis.normalized()
        adjust = axis - direction * axisLen
        hip += adjust
        pole = F + X * s * 0.204
        pole = (pole - direction * direction.dot(pole)).normalized()
        rest = 0.72 + 0.11 * step - 0.36 * scrape - 0.25 * dip
        x = max(
            leg * rest,
            (axisLen**2 + leg**2 - (shin + tarsus - 0.003) ** 2) / (2 * axisLen),
        )
        knee = hip + direction * x + pole * sqrt(max(0, leg**2 - x * x))
        upper = (b - a).rotation_difference(knee - hip)
        lower, ankle, extra = solve(b, c, d, knee, dest, Y + X * s * 0.135)
        key("Leg" + k, turn.inverted() @ upper, turn.inverted() @ adjust)
        key("Shin" + k, upper.inverted() @ lower, upper.inverted() @ extra)
        key("Tarsus" + k, lower.inverted() @ ankle)
        key(
            "Foot" + k,
            ankle.inverted()
            @ Q(X, -0.236 * high - 0.266 * spring)
            @ Q(Z, s * 0.186 * high),
        )


bake(rig, tuple(counts.values()), pose)
