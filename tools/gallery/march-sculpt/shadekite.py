"""Shade Kite · Mirage Carriers of the Salt Waste.
blender -t 1 -b -P shadekite.py -- shade-kite.glb /tmp/shade_kite/model.glb
"""

import bpy, sys, random
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
src, destination = map(Path, sys.argv[sys.argv.index("--") + 1 :])
assert src.resolve() != destination.resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
import harbor_mesh as h
from harbor_mesh import (
    grid,
    oval,
    tube,
    group,
    mix,
    joint,
    profile,
    material,
    paint,
    path,
    ease,
    solve,
)
from performance import bake, X, Y, Z, Q, V

old = bpy.data.objects["Continuous articulated wing.0.0"]
assert len(old.data.vertices) == 17238
rig = h.rig = old.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH":
        bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.objects.active = rig
rig.name = "Shade Kite"
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
for bone in list(bones):
    if bone.name != "body":
        bones.remove(bone)
F = -Y
rng = random.Random(5217)
rf = rng.uniform
sides = (-1, 1)
root = V((0, 0.061, 1.106))
bones["body"].name = "Root"
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.15
neck = V((0, -0.288, 1.34))
head = V((0, -0.421, 1.764))
jaw = head + F * 0.104 - Z * 0.054
joint("Neck", neck, head, "Root")
joint("Head", head, head + F * 0.203, "Neck")
joint("Jaw", jaw, jaw + F * 0.177, "Head")
joint("Crown", head + Z * 0.089, head + Y * 0.238 + Z * 0.148, "Head")
breast = V((0, -0.607, 1.134))
normal = (F - Z * 0.38).normalized()
joint(
    "Glare", breast - normal * 0.182, breast - normal * 0.182 + normal * 0.078, "Root"
)
joint("Patch", root, root + Y * 0.18, "Root")
eyes = {}
legs = {}
wings = {}
fork = {}
for s in sides:
    k = f".{s}"
    eyes[s] = head + V((s * 0.128, -0.092, 0.023))
    joint("Blink" + k, eyes[s], eyes[s] + Z * 0.047, "Head")
    a, b, c = (
        V((0.176 * s, 0.041, 0.956)),
        V((0.259 * s, 0.316, 0.487)),
        V((0.324 * s, -0.069 - 0.086 * s, 0.094)),
    )
    legs[s] = a, b, c
    joint("Leg" + k, a, b, "Root")
    joint("Hock" + k, b, c, "Leg" + k)
    joint("Foot" + k, c, c + F * 0.152, "Hock" + k)
    d = c + F * 0.062 - Z * 0.029
    joint("Talons" + k, d, d + F * 0.144, "Foot" + k)
    wing = [
        V((s * x, y, z))
        for x, y, z in [
            (0.224, -0.224, 1.364),
            (0.633, 0.137, 1.371),
            (1.137, -0.241, 1.723),
            (1.671, -0.188, 1.794),
            (2.451, 0.452, 1.541),
        ]
    ]
    wings[s] = wing
    parent = "Root"
    for i in range(4):
        n = f"Wing{s}.{i}"
        joint(n, wing[i], wing[i + 1], parent)
        parent = n
    cloth = [
        V((s * x, y, z))
        for x, y, z in [
            (0.083, 0.636, 1.003),
            (0.178, 1.102, 0.846),
            (0.266, 1.519, 0.71),
            (0.416, 1.949, 0.612),
            (0.612, 2.328, 0.561),
            (0.806, 2.662, 0.342),
        ]
    ]
    fork[s] = cloth
    parent = "Root"
    for i in range(5):
        n = f"Cloth{s}.{i}"
        joint(n, cloth[i], cloth[i + 1], parent)
        parent = n
    joint("Charm" + k, cloth[1], cloth[1] - Z * 0.188, f"Cloth{s}.1")
h.sculpt()
master = (
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/mirage_carriers/shade-kite-v1.png"
)
h.front = feathers = paint("Soot primaries", master)


def tex(x, y):
    return x / 900, 1 - y / 600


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


linen = layer("Suncloth", 0.811)
mane = layer("Ivory mantle")
mirror = layer("Mirage sky", 0.208, 0.632)
dark = pbr("Obsidian bill", (0.015, 0.011, 0.013), 0.449)
shaft = pbr("Amber shaft", (0.053, 0.036, 0.026))
wingInk = pbr("Ink vane", (0.021, 0.017, 0.019))
dove = pbr("Ear coverts", (0.314, 0.251, 0.192))
mask = pbr("Kohl", (0.023, 0.016, 0.018))
skin = pbr("Tarsus", (0.072, 0.048, 0.033))
scale = pbr("Tarsal scales", (0.148, 0.092, 0.053))
cere = pbr("Cere", (0.193, 0.131, 0.082))
rim = pbr("Mirror rim", (0.568, 0.405, 0.237), 0.245, 0.739)
metal = pbr("Tarnished silver", (0.121, 0.103, 0.084), 0.371, 0.621)
coin = pbr("Sun gold", (0.373, 0.183, 0.039), 0.307, 0.663)
red = pbr("Madder", (0.167, 0.036, 0.013))
hemp = pbr("Hemp", (0.342, 0.237, 0.131))
ochre = pbr("Auburn iris", (0.282, 0.071, 0.009), 0.186)
jet = pbr("Dark pupil", (0.0015, 0.001, 0.001), 0.113)
light = pbr("Light in eyes", (0.829, 0.666, 0.421), 0.123)


def flame(name, tint, emission):
    m = pbr(name, tint)
    m.use_nodes = True
    node = m.node_tree.nodes["Principled BSDF"]
    node.inputs["Emission Strength"].default_value = emission
    node.inputs["Emission Color"].default_value = (*tint, 1)
    return m


white = flame("High sun", (0.994, 0.829, 0.573), 2.263)
gold = flame("Sun halo", (0.883, 0.488, 0.114), 0.812)
body = group("Root")
face = group("Head")
bill = group("Jaw")


def arc(points, r, w, m, n=11, k=6):
    tube(lambda t: path(points, t), r, w, m, n, k)


def ring(c, a, b, r, w, m, n=22, k=6):
    tube(lambda v: c + a * cos(v * tau) + b * sin(v * tau), r, w, m, n, k)


def bead(p, r, w, m, n=9):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def feather(p, d, n, w, r, m=feathers, uv=(384, 115), detail=False, bend=0.237):
    # Asymmetric spreading vanes with narrow splits, separate central spine,
    # and fine hooked barbs tracing the grain along the outer flight feathers.
    x = d.cross(n).normalized()
    n = x.cross(d).normalized()
    skew = rf(-0.178, 0.211)
    phase = rf(-pi, pi)
    width = rf(0.913, 1.097)

    def center(t):
        return (
            p
            + d * t
            + r * (x * skew * t * t + n * (bend * sin(pi * t) - 0.138 * t * t))
        )

    def at(t, v):
        a = 2 * v - 1
        tip = sin(pi * t) ** 0.698
        u = width * (0.011 + tip * (1 + 0.204 * a))
        nick = max(0, sin(phase + 39 * t + 2 * a)) ** 11 * abs(a) ** 4 * t
        q = center(t) + u * r * (
            x * a * (1 - 0.267 * nick) - n * (0.376 * abs(a) + 0.076 * a)
        )
        q -= d * 0.067 * nick
        wt = w(t) if callable(w) else w
        if detail:
            return q, wt, tex(uv[0] - 113 * t + 7 * a, uv[1] + 36 * t + 17 * a)
        return q, wt, tex(uv[0] - 15 * t + 6 * a, uv[1] + 11 * t + 5 * a)

    grid(26 if detail else 8, 8 if detail else 4, at, m)
    if detail:
        tube(
            lambda t: center(t) + n * 0.0018,
            lambda t: 0.0048 * (1 - t) ** 0.742 + 0.00043,
            w,
            shaft,
            21,
            5,
        )
        for s in sides:
            for i in range(5):
                a = 0.271 + 0.103 * i + rf(-0.03, 0.03)
                arc(
                    [
                        at(a, 0.5)[0],
                        at(a + 0.071, 0.5 + 0.201 * s)[0],
                        at(a + 0.189, 0.5 + 0.465 * s)[0],
                    ],
                    0.00083,
                    w(a) if callable(w) else w,
                    shaft,
                    5,
                    3,
                )


# Keel and back. A convex silver breastplate carries a sliver of the painted
# dunes and sky even under the courtyard's diffuse skylight.
oval(root, X * 0.358, Y * 0.685, Z * 0.379, feathers, body, 31, 19, tex(413, 117))
oval(
    root + Y * 0.412 - Z * 0.021,
    X * 0.245,
    Y * 0.53,
    Z * 0.237,
    feathers,
    body,
    26,
    16,
    tex(505, 159),
)
oval(neck, X * 0.313, Y * 0.308, Z * 0.312, feathers, body, 28, 18, tex(514, 187))
u = normal.cross(X)
oval(breast - normal * 0.184, X * 0.313, u * 0.409, normal * 0.157, metal, body, 33, 21)
for i in range(9):
    a = i / 8 - 0.5
    p = (
        head
        + F * (0.165 - 0.051 * abs(a))
        + X * (a * 0.213)
        + Z * (0.084 - 0.038 * abs(a))
    )
    feather(
        p,
        Y * 0.256 + Z * rf(0.074, 0.102) + X * 0.109 * a,
        Z,
        face,
        0.029,
        mane,
        (735 + 4 * a, 47),
    )
for j in range(4):
    for i in range(11):
        a = (i - 5) * 0.261
        v = X * sin(a) + Z * cos(a)
        q = root + v * (0.34 - 0.021 * j) + Y * (0.126 + j * 0.151)
        feather(
            q,
            Y * 0.411 - Z * 0.059 + v * 0.061,
            v,
            body,
            0.092,
            feathers,
            (383 + 7 * j, 88 + 8 * sin(i)),
        )


def shield(t, v):
    a = tau * v
    x, z = sin(a), cos(a)
    height = 0.197 * (1 - t * t)
    p = (
        breast
        + normal * (height - 0.116)
        + u * 0.401 * t * z
        + X * 0.294 * x * t * (1 - 0.086 * z)
    )
    return p, body, tex(711 + 29 * x * t + 28 * z * t, 245 - 72 * z * t + 16 * x * t)


grid(32, 54, shield, mirror)
grid(
    4, 54, lambda t, v: (shield(1, v)[0] - normal * 0.116 * t, body, (0.5, 0.5)), metal
)
for r, m, thickness in [(1, metal, 0.012), (0.966, rim, 0.004), (0.91, metal, 0.002)]:
    tube(lambda v: shield(r, v)[0], thickness, body, m, 49, 6)
for i in range(17):
    a = i / 17
    bead(shield(0.943, a)[0] + normal * 0.003, 0.008, body, rim)
# The breast flash and reflected patch expand independently during the tell.
# Both rings are recessed at rest, with no effect on the bind-pose bounds.
for label, p, x, y in [("Glare", breast - normal * 0.182, X, u), ("Patch", root, X, Y)]:
    w = group(label)
    n = x.cross(y).normalized()
    ring(p, x * 0.174, y * 0.158, 0.0046, w, gold, 36)
    ring(p, x * 0.153, y * 0.139, 0.0029, w, white, 36)
    oval(p, x * 0.049, y * 0.046, n * 0.012, white, w)
    for i in range(12):
        a = tau * i / 12
        d = x * cos(a) + y * sin(a)
        v = n.cross(d)
        l = 0.282 if i % 3 == 0 else 0.114
        oval(
            p + d * l * 0.531,
            d * l * 0.562,
            v * 0.013,
            n * 0.005,
            white if i % 3 == 0 else gold,
            w,
            8,
            5,
        )
for s in sides:
    for j in range(7):
        a = 0.25 + j * 0.121
        p = V((s * (0.266 + 0.071 * sin(a * pi)), a - 0.438, 1.337 - 0.239 * a))
        for k in range(5):
            q = p + Z * (0.076 - 0.067 * k) - s * X * (0.011 * (k - 1) ** 2)
            d = V((s * 0.059, 0.382, -0.123 - 0.069 * a))
            feather(
                q,
                d,
                X * s + Z * (0.82 - 0.29 * k),
                body,
                0.085,
                feathers if k < 4 else mane,
                (401 + j * 13, 117 + k * 13) if k < 4 else (674, 92),
            )
    for j in range(12):
        p = V((s * (0.05 + 0.018 * j), 0.423, 1.244 - 0.011 * j))
        feather(
            p,
            V((0.063 * s, 0.888 - j * 0.025, -0.351 - 0.005 * j)),
            Z,
            body,
            0.108,
            feathers,
            (355, 91),
            True,
        )
# Neck cape overlaps breast and shoulder.
np = group("Neck")
oval(
    neck.lerp(head, 0.517),
    X * 0.177,
    Y * 0.162,
    (head - neck) * 0.741,
    mane,
    np,
    24,
    16,
    tex(733, 88),
)
for j in range(5):
    for i in range(18):
        a = tau * (i + 0.5 * (j % 2)) / 18
        v = X * sin(a) + Y * cos(a)
        p = neck.lerp(head, 0.291 + 0.132 * j) + v * (0.165 - 0.006 * j)
        d = v * (0.11 + 0.112 * max(0, cos(a))) - Z * (0.271 - 0.022 * j) + Y * 0.061
        feather(
            p,
            d,
            v,
            np,
            0.061,
            feathers if j == 0 and cos(a) > 0 else mane,
            (717 + 13 * sin(i), 94 + 14 * cos(i)),
        )
# The crest is swept back in distinct pennons. Smoky feathers shade a recessed
# faceted iris and the movable lid rolls down around the actual eyeball.
oval(head, X * 0.179, Y * 0.195, Z * 0.168, mane, face, 29, 18, tex(735, 86))
for j in range(4):
    for i in range(15):
        a = (-0.589 + 0.081 * i) * pi
        n = X * sin(a) + Z * cos(a)
        p = head + n * (0.143 + 0.014 * sin(j * pi / 3)) + Y * (-0.089 + 0.048 * j)
        d = n * rf(0.037, 0.084) + Y * rf(0.18, 0.289) - Z * (0.044 * j + 0.018)
        feather(
            p,
            d,
            n,
            group("Crown") if j > 0 and abs(a) < 1.16 else face,
            0.041,
            mane,
            (733 + 8 * sin(i), 43 + 6 * cos(j)),
        )
for s in sides:
    p = eyes[s]
    n = (X * s + F * 0.644 + Z * 0.083).normalized()
    x = Z.cross(n).normalized()
    y = n.cross(x)
    oval(p, x * 0.074, y * 0.048, n * 0.042, mask, face, 21, 13)
    oval(p + n * 0.019, x * 0.047, y * 0.042, n * 0.036, jet, face, 22, 12)
    oval(p + n * 0.042, x * 0.033, y * 0.032, n * 0.015, ochre, face, 18, 11)
    oval(p + n * 0.05 + F * 0.003, x * 0.021, y * 0.021, n * 0.009, jet, face, 17, 9)
    bead(p + n * 0.058 + Z * 0.011 + Y * 0.007, 0.004, face, light)
    ring(p + n * 0.033, x * 0.048, y * 0.038, 0.005, face, shaft)

    def lid(t, v):
        a = v * pi
        b = 0.711 + 1.626 * t
        return (
            p + x * 0.054 * cos(a) + (n * cos(b) + y * sin(b)) * 0.061 * sin(a),
            group(f"Blink.{s}"),
            tex(745 + 6 * cos(a), 69 + 4 * t),
        )

    grid(11, 18, lid, mane, True)
    for i in range(7):
        q = (
            p
            + n * (0.034 - 0.003 * i)
            + F * (0.084 - 0.011 * i)
            + Z * (0.026 + 0.005 * i)
        )
        feather(
            q,
            Y * (0.176 - 0.008 * i) + Z * 0.051 + X * s * 0.027,
            n,
            face,
            0.028,
            mane,
            (724 + 4 * i, 38),
        )
    for j in range(4):
        for i in range(7):
            q = (
                p
                + X * s * (0.011 - 0.012 * j)
                + F * (0.044 - 0.026 * i)
                - Z * (0.043 + j * 0.026)
            )
            feather(
                q,
                X * s * 0.037 + Y * 0.161 - Z * (0.042 + j * 0.014),
                n,
                face,
                0.038,
                mane,
                (711 + 6 * sin(i), 83 + 9 * sin(j)),
            )


# Hooked tomium curves down over a narrower independent lower bill.
def billmesh(t, v):
    a = tau * v
    d, z, x, r = profile(
        [
            (0.102, 0.011, 0.102, 0.078),
            (0.191, 0.005, 0.086, 0.076),
            (0.253, -0.003, 0.062, 0.061),
            (0.301, -0.031, 0.043, 0.057),
            (0.327, -0.084, 0.021, 0.039),
            (0.321, -0.137, 0.001, 0.001),
        ],
        t,
    )
    return (
        head + V((x * sin(a), -d, z + r * cos(a))),
        face,
        tex(681 - 22 * t, 78 + 7 * sin(a)),
    )


grid(32, 23, billmesh, dark, True)
oval(jaw + F * 0.082 - Z * 0.018, X * 0.071, F * 0.103, Z * 0.038, dark, bill, 19, 11)
oval(
    jaw + F * 0.036 + Z * 0.086,
    X * 0.096,
    Y * 0.076,
    Z * 0.064,
    mane,
    face,
    18,
    10,
    tex(685, 53),
)
for s in sides:
    p = head + V((s * 0.074, -0.199, 0.034))
    n = (s * X + F * 0.773 + Z * 0.174).normalized()
    oval(p, n * 0.009, Y * 0.026, Z * 0.017, cere, face)
    oval(p + n * 0.007, n * 0.006, Y * 0.019, Z * 0.011, jet, face)
    arc(
        [
            head + V((s * x, -d, z))
            for x, d, z in [
                (0.092, 0.141, -0.051),
                (0.083, 0.194, -0.046),
                (0.061, 0.252, -0.043),
                (0.031, 0.312, -0.063),
                (0.008, 0.324, -0.114),
            ]
        ],
        0.004,
        face,
        skin,
    )
for s in sides:
    # Flex the vane roots together along the arm, letting primary tips bend
    # on a fourth joint on the downstroke instead of sliding at the wrist.
    wing = wings[s]

    def wingweight(q):
        n = max(0, min(2, int(q - 0.486)))
        return mix(f"Wing{s}.{n}", f"Wing{s}.{n+1}", ease(q - n - 0.486))

    def edge(t):
        return path(wing, t * 0.75)

    def arm(t, v):
        q = tau * v
        x = 0.113 - 0.071 * t
        p = edge(t) + Z * (x * sin(q)) + Y * (0.096 + x) * cos(q)
        return (
            p,
            wingweight(t * 3),
            tex(557 - 235 * t + 14 * cos(q), 146 - 91 * t - 12 * sin(q)),
        )

    grid(57, 18, arm, feathers)
    for j in range(18):
        t = j / 17
        a = t * pi / 2
        p = edge(0.131 + 0.81 * t)
        tip = V(
            (
                s * (0.449 + 2.182 * sin(a)),
                1.384 - 0.771 * t + 0.114 * sin(4 * t),
                0.896 + 0.716 * t + 0.161 * sin(4 * a),
            )
        )
        if j > 13:
            tip.y -= 0.116 * (j - 13)
        d = tip - p
        r = 0.149 - 0.052 * t + 0.014 * sin(j)
        wt = lambda u: wingweight(0.371 + 2.476 * t + u * (0.192 + 0.767 * t))
        feather(
            p,
            d,
            Z + Y * 0.527,
            wt,
            r,
            feathers,
            (316 + 66 * t, 106 - 61 * t),
            True,
            0.732,
        )
    for j in range(5):
        for i in range(17):
            t = (i + 0.289 * (j % 2)) / 17
            p = edge(0.051 + 0.946 * t)
            d = V((s * (0.082 + 0.581 * t), 0.868 - 0.553 * t, -0.411 + 0.284 * t))
            if j > 2:
                p -= Z * 0.078
                n = -Z - Y * 0.384
            else:
                p += Z * (0.094 - 0.022 * j)
                n = Z + Y * 0.364
            p += d * (0.228 * (j % 3) - 0.062)
            wt = lambda u: wingweight(0.151 + 2.813 * t + u * 0.374)
            feather(
                p,
                d * (0.611 + 0.119 * (j % 3)),
                n,
                wt,
                0.092,
                feathers,
                (396 + 61 * sin(3 * i), 103 + 26 * cos(i + j)),
            )
    for i in range(13):
        p = edge(0.841 + 0.152 * i / 13) + Z * 0.051
        feather(
            p,
            V((0.434 * s, -0.16 + 0.019 * i, 0.021 + 0.021 * sin(i))),
            Z,
            wingweight(2.66),
            0.065,
            feathers,
            (394, 51),
        )
    # Scaly tarsus, overlapping spats, opposed rear toe and three closing talons.
    a, b, c = legs[s]
    thigh = group(f"Leg.{s}")
    leg = group(f"Hock.{s}")
    foot = group(f"Foot.{s}")
    talon = group(f"Talons.{s}")
    oval(
        a.lerp(b, 0.362),
        X * 0.143,
        Y * 0.162,
        (b - a) * 0.623,
        mane,
        thigh,
        21,
        15,
        tex(575, 348),
    )
    for j in range(3):
        for i in range(11):
            v = X * cos(tau * (i + 0.5 * (j % 2)) / 11) + Y * sin(
                tau * (i + 0.5 * (j % 2)) / 11
            )
            p = a.lerp(b, 0.193 + 0.169 * j) + v * (0.132 - 0.011 * j)
            feather(
                p,
                (b - a) * 0.486 + v * 0.024,
                v,
                thigh,
                0.057,
                mane,
                (709 + 11 * sin(i), 103 + 13 * cos(i)),
            )
    tube(
        lambda t: b.lerp(c, t),
        lambda t: 0.031 + 0.009 * cos(pi * t * 2),
        leg,
        skin,
        19,
        10,
    )
    bead(b, 0.051, leg, skin)
    n = (c - b).normalized()
    y = n.cross(X).normalized()
    for j in range(19):
        p = b.lerp(c, 0.061 + 0.048 * j)
        r = 0.033 + 0.009 * cos(j * pi / 9)
        oval(p, X * r, y * r, n * 0.014, scale, leg, 11, 5)
        ring(p, X * r, y * r, 0.0022, leg, skin, 11, 4)
    oval(c, X * 0.057, Y * 0.072, Z * 0.046, skin, foot)
    for i in [-1, 0, 1, 2]:
        d = (
            (F + X * (0.777 * i + 0.156 * s)).normalized()
            if i != 2
            else (Y - X * 0.228 * s).normalized()
        )
        v = Z.cross(d)
        l = 0.197 - 0.029 * abs(i)
        w = talon if i != 2 else foot
        p = c + d * 0.011

        def toe(t):
            return p + d * l * t - Z * 0.054 * sin(t * 2.359)

        tube(toe, lambda t: 0.025 + 0.005 * cos(18 * t), w, skin, 17, 9)
        for j in range(7):
            q = toe(0.231 + 0.115 * j)
            oval(q, v * 0.027, d * 0.017, Z * 0.029, scale, w, 9, 5)
        q = toe(1)
        arc(
            [
                q,
                q + d * 0.033 + Z * 0.011,
                q + d * 0.068 - Z * 0.011,
                q + d * 0.081 - Z * 0.061,
            ],
            lambda t: 0.026 * (1 - t**1.49) + 0.0006,
            w,
            dark,
            16,
            8,
        )
    # Two salt-stained lengths of woven cloth are tied to the rectrices.
    # The sun cipher, selvedge and tears are all in the moving cloth frame.
    cloth = fork[s]

    def silk(t):
        i = max(0, min(3, int(t * 5 - 0.5)))
        return mix(f"Cloth{s}.{i}", f"Cloth{s}.{i+1}", ease(t * 5 - i - 0.5))

    def linenpoint(t, v):
        p = path(cloth, t)
        w = 0.031 + 0.102 * sin(pi * t) ** 0.711 + 0.039 * sin(pi * t * 3) ** 2
        w *= 1 - 0.113 * sin(31 * t + 0.591 * v)
        y = V((s * (0.24 + 0.412 * t), 1, -0.241)).normalized()
        x = Q(y, s * (0.119 + 0.423 * sin(8 * t + 0.26))) @ y.cross(Z).normalized()
        n = x.cross(y)
        rag = 0.043 * max(0, sin(83 * t + 0.9 * v)) ** 14 * abs(v) ** 7
        return (
            p
            + x * w * v * (1 - rag * 5)
            + n * (0.011 * sin(11 * v + 7 * t) + 0.013 * sin(16 * t) + 0.023 * v * v)
            - y * rag
        )

    grid(
        82,
        15,
        lambda t, v: (
            linenpoint(t, v * 2 - 1),
            silk(t),
            tex(297 - 68 * t, 367 + 12 * (v * 2 - 1)),
        ),
        linen,
    )
    for side in sides:
        tube(
            lambda t: linenpoint(t, 0.847 * side) + Z * 0.004, 0.0024, silk, hemp, 52, 4
        )
        for j in range(39):
            t = 0.204 + 0.793 * (j + rf(-0.36, 0.36)) / 39
            q = linenpoint(t, side)
            arc(
                [
                    q,
                    q + Y * 0.031 + X * side * 0.008,
                    q + Y * rf(0.054, 0.118) + X * side * 0.017 - Z * rf(0.011, 0.051),
                ],
                0.0013,
                silk(t),
                hemp,
                6,
                3,
            )
    for i in range(2):
        tube(
            lambda t: linenpoint(0.311 + t * 0.318, (-0.824 + 1.648 * t) * (-1) ** i)
            + Z * 0.007,
            0.0039,
            lambda t: silk(0.311 + t * 0.318),
            red,
            35,
            5,
        )

    def glyph(x, y):
        t = 0.721 + 0.059 * y
        return linenpoint(t, x * 0.814) + Z * 0.007, silk(t)

    for r in [0.271, 0.412]:
        grid(
            31,
            4,
            lambda t, v: (
                *glyph((r + 0.079 * v) * sin(tau * t), (r + 0.079 * v) * cos(tau * t)),
                (0.5, 0.5),
            ),
            red,
        )
    for j in range(12):
        a = tau * j / 12
        grid(
            8,
            2,
            lambda t, v: (
                *glyph(
                    (0.449 + 0.526 * t) * sin(a) + 0.061 * cos(a) * (v - 0.5) * (1 - t),
                    (0.449 + 0.526 * t) * cos(a) - 0.061 * sin(a) * (v - 0.5) * (1 - t),
                ),
                (0.5, 0.5),
            ),
            red,
        )
    p = cloth[1]
    bind = group(f"Cloth{s}.1")
    charm = group(f"Charm.{s}")
    for j in range(4):
        ring(
            p + Y * (0.028 * j),
            X * 0.146 + Z * 0.061 * s,
            Z * 0.057,
            0.011,
            bind,
            red if j == 2 else hemp,
        )
    q = p - Z * 0.144
    arc([p, p - Z * 0.081, q], 0.0054, charm, red)
    n = (X * s + F * 0.658).normalized()
    u = Z.cross(n).normalized()
    oval(q, u * 0.059, Z * 0.059, n * 0.01, coin, charm, 21, 7)
    for sign in sides:
        ring(q + n * 0.009 * sign, u * 0.049, Z * 0.049, 0.004, charm, rim)
        bead(q + n * 0.009 * sign, 0.012, charm, rim)
for p in h.verts:
    p.z = max(0.0004, p.z)
h.finish("Mirror of the Salt Waste")
counts = {"Idle": 96, "Move": 34, "Attack": 90, "Hit": 23, "Victory": 78, "Yield": 62}


def pose(name, t, p, key, beat):
    f = round(counts[name] * t)

    def attack(a, b, c, d, lag=0):
        return beat(
            "Attack", (a + lag) / 90, (b + lag) / 90, (c + lag) / 90, (d + lag) / 90
        )

    idle = name == "Idle"
    move = name == "Move"
    breath = idle * sin(p)
    glance = beat("Idle", 0.117, 0.252, 0.419, 0.579)
    nod = beat("Idle", 0.316, 0.442, 0.49, 0.674)
    scan = beat("Idle", 0.573, 0.711, 0.778, 0.947)
    sway = move * sin(p)
    bob = move * sin(2 * p)
    brace = attack(1, 14, 17, 24)
    display = attack(6, 16, 22, 32)
    lift = attack(20, 32, 33, 48)
    flight = attack(22, 32, 59, 69)
    reach = attack(31, 48, 48, 67)
    rake = attack(36, 48, 48, 58)
    curl = attack(48, 53, 56, 62)
    climb = attack(48, 58, 59, 69)
    land = attack(65, 71, 73, 86)
    hit = beat("Hit", 0, 0.158, 0.21, 0.561)
    reel = beat("Hit", 0.157, 0.437, 0.566, 0.996)
    high = beat("Victory", 0.023, 0.36, 0.708, 0.96)
    cry = beat("Victory", 0.218, 0.329, 0.397, 0.52) + beat(
        "Victory", 0.493, 0.609, 0.684, 0.812
    )
    kneel = beat("Yield", 0.038, 0.493)
    lower = beat("Yield", 0.354, 0.898)
    blink = (
        beat("Idle", 0.277, 0.309, 0.323, 0.364)
        + beat("Idle", 0.64, 0.678, 0.702, 0.743)
        + beat("Move", 0.509, 0.58, 0.61, 0.717)
        + attack(17, 19, 21, 23)
        + attack(52, 54, 55, 58)
        + hit
        + beat("Victory", 0.399, 0.454, 0.498, 0.566)
        + lower
    )
    shift = V(
        (
            0.061 * sway
            + 0.021 * glance
            - 0.019 * scan
            - 0.025 * brace
            + 0.097 * lift
            - 0.113 * climb
            + 0.071 * hit
            - 0.041 * reel
            - 0.053 * lower,
            0.01 * breath
            + 0.032 * brace
            - 0.161 * lift
            - 1.254 * reach
            - 0.067 * climb
            + 0.044 * land
            + 0.084 * hit
            - 0.028 * high
            + 0.092 * kneel,
            0.017 * breath
            - 0.049 * move
            + 0.034 * bob
            - 0.183 * brace
            + 0.721 * lift
            - 0.189 * rake
            + 0.541 * climb
            - 0.172 * land
            + 0.021 * hit
            - 0.184 * reel
            + 0.031 * high
            - 0.316 * kneel
            - 0.082 * lower,
        )
    )
    yaw = (
        0.087 * glance
        - 0.106 * scan
        + 0.091 * sway
        - 0.161 * brace
        + 0.139 * lift
        - 0.121 * climb
        + 0.197 * hit
        - 0.163 * reel
        + 0.107 * cry
        - 0.14 * lower
    )
    pitch = (
        0.019 * breath
        + 0.041 * bob
        + 0.099 * move
        + 0.129 * brace
        - 0.08 * display
        - 0.132 * lift
        + 0.168 * reach
        + 0.211 * land
        - 0.123 * hit
        + 0.126 * reel
        - 0.075 * high
        + 0.193 * kneel
        + 0.093 * lower
    )
    roll = (
        -0.06 * sway
        - 0.067 * display
        + 0.193 * lift
        - 0.208 * climb
        - 0.129 * hit
        + 0.114 * reel
        + 0.056 * cry
        - 0.084 * lower
    )
    rootQ = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, roll)
    key("Root", rootQ, shift)
    gaze = (
        0.816 * glance
        - 0.673 * scan
        - 0.128 * sway
        + 0.152 * brace
        - 0.092 * lift
        + 0.219 * climb
        - 0.166 * land
        - 0.348 * hit
        - 0.206 * reel
        - 0.316 * cry
        + 0.482 * high
        + 0.453 * lower
    )
    focus = (
        0.023 * breath
        + 0.262 * nod
        - 0.051 * scan
        + 0.061 * bob
        + 0.22 * brace
        + 0.477 * lift
        + 0.297 * rake
        + 0.394 * climb
        + 0.162 * land
        - 0.218 * hit
        + 0.227 * reel
        - 0.481 * cry
        + 0.128 * kneel
        + 0.616 * lower
    )
    neckQ = Q(Z, 0.521 * gaze) @ Q(
        X, 0.692 * focus - 0.076 * breath + 0.032 * bob - 0.097 * display
    )
    headQ = (
        Q(Z, gaze)
        @ Q(X, focus)
        @ Q(
            Y,
            0.182 * glance
            - 0.229 * scan
            + 0.21 * hit
            - 0.264 * reel
            + 0.113 * high
            + 0.189 * lower,
        )
    )
    key("Neck", rootQ.inverted() @ neckQ)
    key("Head", neckQ.inverted() @ headQ)
    key(
        "Jaw",
        Q(
            X,
            0.047 * nod
            + 0.106 * scan
            + 0.156 * display
            + 0.089 * lift
            + 0.236 * curl
            + 0.248 * hit
            + 0.474 * cry
            + 0.067 * kneel,
        ),
    )
    key(
        "Crown",
        Q(
            X,
            0.184 * glance
            + 0.118 * scan
            + 0.071 * bob
            + 0.427 * display
            - 0.175 * reach
            + 0.11 * curl
            + 0.216 * land
            - 0.17 * hit
            + 0.135 * reel
            + 0.182 * cry
            - 0.211 * lower,
        ),
    )
    # One mirrored sun on the breast and one on the target. Transform the
    # second through inverse motion so the light stays planted as she rises.
    flash = attack(13, 17, 28, 34)
    glint = attack(15, 19, 29, 33)
    for label, scale in [
        ("Glare", flash * (0.681 + 0.106 * sin(11 * p))),
        ("Patch", glint * (0.993 + 0.156 * sin(13 * p))),
    ]:
        if label == "Glare":
            key(
                label,
                Q(normal, 0.3 * flash * sin(p * 6)),
                normal * 0.287 * min(1, flash * 6),
            )
        elif name == "Attack" and 15 <= f <= 33:
            aim = V((0, -2.15, 0.069))
            key(
                label,
                rootQ.inverted() @ Q(Z, -0.67 * p),
                rootQ.inverted() @ (aim - root - shift),
            )
        else:
            key(label)
        bone = rig.pose.bones[label]
        bone.scale = (max(0.0001, scale),) * 3
        bone.keyframe_insert("scale", frame=f)
    for s in sides:
        k = f".{s}"
        n = (X * s + F * 0.644 + Z * 0.083).normalized()
        key("Blink" + k, Q(Z.cross(n).normalized(), 1.337 * blink))
        prev = rootQ
        for i in range(4):
            lag = 0.976 * i
            # Fingered tips trail both power strokes and fall below the wrist
            # on recovery. Root and wrist fold in opposite planes on defeat.
            up = attack(4, 18, 19, 28, lag)
            beat1 = attack(19, 27, 28, 36, lag)
            reset = attack(27, 35, 36, 43, lag)
            brake = attack(37, 48, 48, 54, lag)
            beat2 = attack(48, 54, 55, 63, lag)
            flare = attack(55, 63, 65, 72, lag)
            finish = attack(65, 73, 74, 87, lag)
            rise = (
                0.043 * breath
                + 0.079 * scan
                + 0.092 * move * sin(2 * p - 0.431 * i)
                + 0.591 * up
                - 0.677 * beat1
                + 0.297 * reset
                + 0.466 * brake
                - 0.616 * beat2
                + 0.516 * flare
                - 0.239 * finish
                - 0.236 * hit
                + 0.219 * reel
                + 0.587 * high
                + 0.073 * cry
                - 0.179 * kneel
                - 0.026 * lower
            )
            rise += (
                0.144 * s * hit
                - 0.068 * s * glance
                + 0.097 * s * lift
                - 0.149 * s * climb
            )
            fold = (
                0.041 * glance
                + 0.13 * move
                + 0.059 * sway
                + 0.161 * brace
                + 0.286 * reach
                - 0.151 * brake
                + 0.135 * land
                + 0.166 * hit
                + 0.183 * reel
                - 0.093 * high
                + 0.299 * kneel
                + 0.217 * lower
            )
            q = (
                Q(Z, yaw * 0.684 + s * fold * (0.451 + 0.401 * i))
                @ Q(Y, roll - s * rise * (0.753 + 0.129 * i))
                @ Q(
                    X,
                    0.286 * pitch
                    + 0.059 * bob
                    - 0.113 * beat1
                    + 0.075 * reset
                    + 0.136 * brake
                    - 0.094 * beat2
                    - 0.107 * hit
                    + 0.086 * cry
                    - 0.141 * lower,
                )
            )
            key(f"Wing{s}.{i}", prev.inverted() @ q)
            prev = q
        prev = rootQ
        for i in range(5):
            lag = i * 0.7
            flutter = (
                0.049 * idle * sin(p - 0.761 * i + s)
                + 0.097 * move * sin(2 * p - i * 0.614 + 0.28 * s)
                + 0.063 * flight * sin(5 * p - 0.849 * i + 0.261 * s)
            )
            angle = (
                flutter
                + 0.109 * brace
                - 0.261 * attack(23, 31, 32, 43, lag)
                + 0.343 * attack(32, 46, 48, 55, lag)
                - 0.173 * attack(51, 57, 58, 68, lag)
                + 0.149 * land
                + 0.143 * hit
                + 0.085 * reel
                + 0.141 * high
                + 0.074 * cry
                + 0.122 * kneel
                + 0.046 * lower
            )
            sweep = (
                0.091 * glance
                - 0.122 * scan
                + 0.149 * move * sin(p - i * 0.67)
                + 0.167 * s * display
                - 0.167 * s * lift
                - 0.244 * s * rake
                + 0.166 * s * climb
                - 0.296 * hit
                + 0.123 * reel
                - 0.253 * s * high
                + 0.168 * s * lower
            )
            q = (
                Q(Z, sweep)
                @ Q(X, angle)
                @ Q(
                    Y,
                    0.112 * breath
                    + 0.151 * bob
                    + 0.261 * s * display
                    - 0.426 * s * rake
                    + 0.136 * land
                    - 0.467 * hit
                    + 0.323 * cry
                    - 0.136 * lower,
                )
            )
            key(f"Cloth{s}.{i}", prev.inverted() @ q)
            prev = q
        key(
            "Charm" + k,
            Q(
                X,
                0.118 * breath
                + 0.363 * bob
                - 0.274 * brace
                - 0.578 * lift
                + 0.517 * rake
                - 0.308 * climb
                + 0.444 * land
                - 0.302 * hit
                + 0.267 * high
                - 0.191 * lower,
            )
            @ Q(
                Y,
                0.331 * sway
                + 0.231 * s * lift
                - 0.304 * s * climb
                + 0.322 * hit
                + 0.264 * cry,
            ),
        )
        a, b, c = legs[s]
        phase = (t + (0.5 if s > 0 else 0)) % 1
        swing = move * min(1, phase / 0.397)
        stance = move * max(0, (phase - 0.397) / 0.603)
        step = move * (ease(swing) - stance - 0.5)
        highstep = move * sin(pi * swing) ** 2
        target = c + F * 0.312 * step + Z * 0.159 * highstep
        # Feet draw back for the ascent, extend forward along the dive,
        # and snap inward just after contact before reaching for the ground.
        air = c + shift + Y * 0.283 + Z * 0.419 + X * s * 0.029
        aim = V((s * 0.182, -1.898, 0.151))
        target = target.lerp(air, flight).lerp(aim, rake) + Z * 0.051 * curl
        hip = root + shift + rootQ @ (a - root)
        top, lowerQ, offset = solve(a, b, c, hip, target, Y + 0.053 * s * X)
        key("Leg" + k, rootQ.inverted() @ top, rootQ.inverted() @ offset)
        key("Hock" + k, top.inverted() @ lowerQ)
        footQ = Q(
            X, -0.193 * highstep + 0.493 * flight - 0.483 * rake + 0.099 * curl
        ) @ Q(Z, s * (0.119 * highstep + 0.16 * flight - 0.179 * rake))
        key("Foot" + k, lowerQ.inverted() @ footQ)
        key(
            "Talons" + k,
            Q(X, 0.428 * highstep + 0.573 * flight - 0.563 * rake + 0.293 * curl),
        )


bake(rig, tuple(counts.values()), pose)
