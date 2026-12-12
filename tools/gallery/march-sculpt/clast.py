"""Esme Clast, mirage diarist on the Salt Waste Frontier. Reopen her studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Esme Clast"]
# The studio scan fused the diary and sleeves into the draped chest.
# Retain the rig and recover her asymmetry from the measured facial points.
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj.find_armature() == rig:
        bpy.data.objects.remove(obj, do_unlink=True)

bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for bone in list(bones):
    if bone.name.startswith("Rear drape"):
        bones.remove(bone)


def joint(name, pos, parent=None):
    bone = bones.get(name) or bones.new(name)
    bone.head = V(pos)
    bone.tail = bone.head + 0.071 * Z
    bone.parent = bones[parent] if parent else None


pivot = V((0, -0.036, 1.648))
joint("Root", (0, 0, 0.953))
joint("Spine", (0, 0, 0.968), "Root")
joint("Head", (0, -0.011, 1.538), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.107, 0.011, 0.953), "Root")
    joint("Shin" + k, (s * 0.134, -0.069 + 0.031 * s, 0.511), "Thigh" + k)
    joint("Foot" + k, (s * 0.149, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.149, 0, 1.067), "Root")
    joint("Arm" + k, (s * 0.179, 0.011, 1.391), "Spine")
    joint(
        "Forearm" + k,
        (-0.334, -0.172, 1.138) if s < 0 else (0.322, -0.146, 1.146),
        "Arm" + k,
    )
    joint(
        "Hand" + k,
        (-0.237, -0.301, 1.229) if s < 0 else (0.161, -0.367, 1.067),
        "Forearm" + k,
    )
joint("Journal", (0.014, -0.458, 1.127), "Hand.1")
joint("Pencil", (-0.165, -0.299, 1.287), "Hand.-1")
joint("Page", (0.014, -0.458, 1.127), "Journal")
joint("Ribbon", (0.013, -0.38, 1.028), "Journal")
joint("Satchel", (0.181, -0.036, 1.033), "Root")
joint("Compass", (0.122, -0.173, 1.014), "Root")
joint("Cylinder", (-0.224, -0.098, 0.944), "Root")
joint("Mantle", (0, 0.079, 1.444), "Spine")
joint("Train", (0, 0.187, 1.131), "Mantle")
joint("Spectacles", (0, -0.154, 1.672), "Head")
joint("Locks", (0, -0.082, 1.669), "Head")
for s in (-1, 1):
    joint(f"Braid.{s}", (0.089 * s, -0.07, 1.611), "Head")
    joint(f"Fall.{s}", (0.104 * s, -0.169, 1.411), f"Braid.{s}")
    joint(f"Tie.{s}", (0.111 * s, -0.231, 1.308), f"Fall.{s}")
turn = Q(Z, 0.177) @ Q(X, -0.137) @ Q(Y, -0.034)
for i in range(2):
    joint(f"Mirage.{i}", (0, 0, 1.131), "Root")
for i in range(8):
    joint(f"Ray.{i}", (0, 0, 1.131), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(809)
front = paint("A distant light", folder / "march-concepts/esme_clast.webp")
back = paint("The returning haze", folder / "march-back-paintings/esme_clast-rear.webp")
for surface in (front, back):
    surface.node_tree.nodes.get("Principled BSDF").inputs[
        "Roughness"
    ].default_value = 0.932
leather = material("Worn boot", (0.049, 0.024, 0.017))
hemp = material("Coir", (0.237, 0.139, 0.079))
umber = material("Oiled oak", (0.127, 0.061, 0.032))
rust = material("Rust", (0.169, 0.043, 0.019))
brass = material("Tarnished brass", (0.351, 0.171, 0.049))
brass.metallic = 0.636
iron = material("Steel", (0.139, 0.123, 0.109))
iron.metallic = 0.627
flesh = material("Ruddy", (0.258, 0.124, 0.085))
ink = material("Crease", (0.027, 0.009, 0.005))


def cloth(name, fn, n, m, mat, dye):
    obj = b.grid(name, fn, n, m, mat)
    uv(
        obj,
        lambda i: (lambda x, y: (x / 627, 1 - y / 627))(
            *dye((i % (n + 1)) / n, (i // (n + 1)) / m)
        ),
    )
    return obj


def profile(name, pos, rows, mat, dye=None, n=30, turn=Q()):
    def surf(u, v):
        z, w, d, y = rows[round(v * (len(rows) - 1))]
        return pos + turn @ V((w * sin(tau * u), y - d * cos(tau * u), z))

    if dye:
        return cloth(name, surf, n, len(rows) - 1, mat, dye)
    return b.grid(name, surf, n, len(rows) - 1, mat)


def globe(name, p, r, mat, n=16, turn=Q()):
    def point(u, v):
        t = pi * (v - 0.5)
        return p + turn @ V(
            (r[0] * sin(tau * u) * cos(t), -r[1] * cos(tau * u) * cos(t), r[2] * sin(t))
        )

    b.grid(name, point, n, n // 2, mat)


def spin(name, p, pairs, mat, n=24, turn=Q()):
    profile(name, p, [(z, r, r, 0) for z, r in pairs], mat, None, n, turn)


def band(name, p, w, d, r, mat, turn=Q()):
    b.tube(
        name,
        lambda u: p + turn @ V((w * sin(tau * u), -d * cos(tau * u), 0)),
        lambda u: r,
        mat,
        40,
    )


def line(a, c, r, mat):
    b.tube("Binding", lambda u: a.lerp(c, u), lambda u: r, mat, 5)


b.bone = "Root"
body = profile(
    "Hips",
    V(),
    [(0.843, 0.155, 0.112, 0), (0.942, 0.191, 0.138, 0), (1.092, 0.161, 0.125, 0)],
    back,
    lambda u, v: (270 + 25 * sin(tau * u), 329 - 55 * v),
)

# Laced leather boots beneath the skirt.
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Foot" + k
    p = V((0.149 * s, 0.067 * s, 0))
    q = Q(Z, 0.241 * s)
    profile(
        "Work boot",
        p,
        [
            (0, 0, 0, -0.073),
            (0, 0.077, 0.16, -0.073),
            (0.026, 0.082, 0.166, -0.073),
            (0.048, 0.08, 0.166, -0.073),
            (0.071, 0.079, 0.158, -0.071),
            (0.094, 0.073, 0.122, -0.048),
            (0.139, 0.065, 0.079, -0.005),
            (0.178, 0.064, 0.077, 0),
            (0.208, 0.078, 0.081, 0),
            (0.239, 0.073, 0.08, 0),
            (0.28, 0.076, 0.081, 0),
        ],
        back,
        lambda u, v: (324 + s * 53 + 17 * sin(tau * u), 601 - v * 47),
        36,
        q,
    )
    band("Sole welt", p + q @ V((0, -0.073, 0.024)), 0.079, 0.164, 0.005, leather, q)
    for j in range(5):
        h = 0.099 + j * 0.024
        for side in (-1, 1):

            def lace(t):
                a = side * (t - 0.5) * 1.608
                return p + q @ V(
                    (
                        0.073 * sin(a),
                        -(0.079 + 0.054 * exp(-j * 2)) * cos(a),
                        h + 0.027 * t,
                    )
                )

            b.tube("Criss-cross tie", lace, lambda t: 0.0038, leather, 13)
            globe("Eyelet", lace(0), (0.006, 0.006, 0.006), iron, 10)
    for n, limb in enumerate(("Thigh", "Shin")):
        b.bone = limb + k
        a = points[b.bone]
        end = points[("Shin", "Foot")[n] + k]
        line(a, end, 0.056 if n else 0.069, leather)
        globe("Knee", a, (0.063, 0.059, 0.071), leather, 12)

import bmesh

pearl = material("Silver hair", (0.341, 0.271, 0.219))
ivory = material("Pearl", (0.493, 0.427, 0.316))
smoke = material("Dust", (0.157, 0.139, 0.107))
flax = material("Linen", (0.339, 0.218, 0.151))
gilt = material("Old gilt", (0.398, 0.229, 0.113))
night = material("Blue leather", (0.014, 0.024, 0.046))
gold = material("Sundial", (0.622, 0.368, 0.115))
gold.metallic = 0.731
inkblue = material("Prussian blue", (0.012, 0.017, 0.026))
char = material("Storm wool", (0.051, 0.039, 0.035))
paper = material("Paper", (0.493, 0.383, 0.269))


def bead(p, r, mat):
    globe("Stud", p, (r, r, r), mat, 8)


# Hem silhouettes alternate between linen, blue wool and the two split
# faces of the loose overskirt. The centre panel is tied over one thigh.
for s in (-1, 1):
    b.bone = f"Apron.{s}"
    for j in range(3):

        def hem(u, v):
            t = u if s > 0 else 1 - u
            a = s * (-0.126 + 3.401 * t)
            if j == 2:
                a = s * (0.091 + 0.091 * s + 0.451 * v + 2.405 * t)
            w = (
                0.175
                + 0.109 * v
                + 0.022 * j
                + 0.016 * cos(17 * a - v * 7)
                + 0.009 * cos(31 * a + 5 * v)
            )
            h = (
                1.083
                - (0.819 - 0.087 * j) * v
                + 0.014 * v * cos(31 * a)
                + 0.034 * v * cos(6 * a + j * 0.271)
            )
            if j == 2:
                h += 0.147 * v * max(0, cos(a - 0.14))
            return V((w * sin(a), -0.873 * w * cos(a) + 0.024 * v + 0.011 * s * v, h))

        def dye(u, v):
            return [
                (348 + 27 * sin(4 * u), 503 + 26 * v),
                (323 + 21 * sin(5 * u), 383 + 94 * v),
                (343 + 26 * sin(6 * u), 355 + 71 * v),
            ][j]

        obj = cloth(
            ["Linen", "Azure wool", "Duster"][j],
            hem,
            48,
            20,
            back if not j else front,
            dye,
        )
        g = obj.vertex_groups.new(name="Root")
        for vert in obj.data.vertices:
            w = min(1, max(0, (vert.co.z - 0.572) * 2.649))
            g.add([vert.index], w, "REPLACE")
            obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
        b.tube(
            "Hem",
            lambda t: hem(t, 0.985),
            lambda t: 0.0028,
            flax if not j else umber,
            57,
        )
        for i in range(18):
            p = hem(i / 18, 1)
            line(
                p,
                p + V((0.004, 0, -rng.uniform(0.007, 0.046))),
                0.0021,
                flax if j == 0 else umber,
            )
b.bone = "Apron.-1"


def panel(u, v):
    a = -0.639 + 0.92 * u - 0.431 * v
    r = 0.19 + 0.166 * v + 0.012 * sin(19 * u + 4 * v) + 0.011 * cos(26 * u - 4 * v)
    return V(
        (
            r * sin(a),
            -0.909 * r * cos(a),
            1.039 - v * (0.524 + 0.091 * cos(u * 3) + 0.028 * sin(23 * u)),
        )
    )


cloth(
    "Crossed sash",
    panel,
    43,
    25,
    front,
    lambda u, v: (277 + 19 * sin(6 * u), 299 + 71 * v),
)
for i in range(24):
    p = panel(i / 24, 1)
    line(p, p - Z * rng.uniform(0.007, 0.032), 0.0022, flax)
b.bone = "Spine"
profile(
    "Neck",
    V(),
    [
        (1.369, 0.083, 0.083, 0),
        (1.448, 0.056, 0.06, -0.008),
        (1.539, 0.053, 0.061, -0.018),
        (1.597, 0.063, 0.059, -0.027),
    ],
    front,
    lambda u, v: (316 + 6 * sin(6 * u), 89 - 19 * v),
)
profile(
    "Linen shirt",
    V(),
    [
        (0.971, 0.157, 0.146, 0),
        (1.081, 0.153, 0.13, 0),
        (1.201, 0.167, 0.149, -0.005),
        (1.307, 0.194, 0.178, -0.019),
        (1.373, 0.192, 0.123, -0.009),
        (1.429, 0.135, 0.084, -0.006),
        (1.452, 0.065, 0.063, -0.014),
    ],
    front,
    lambda u, v: (351 + 7 * sin(tau * u), 211 - 42 * v),
    43,
)
for s in (-1, 1):
    for j in range(2):
        b.tube(
            "Robe facing",
            lambda t: V(
                (
                    s * (0.143 + 0.022 * j - 0.127 * t),
                    -0.115 - 0.074 * sin(3 * t),
                    1.39 - 0.332 * t,
                )
            ),
            lambda t: 0.014,
            umber if j else char,
            32,
        )
    b.tube(
        "Strap",
        lambda t: V(
            (
                -0.139 + 0.342 * t,
                s * (0.084 + 0.128 * sin(t * pi * 0.839)),
                1.447 - 0.426 * t,
            )
        ),
        lambda t: 0.017,
        leather,
        35,
    )
for i in range(4):

    def collar(t):
        a = t * tau
        r = 0.082 + 0.012 * i + 0.011 * cos(7 * a + 4 * i)
        return V(
            (
                r * sin(a),
                -0.009 - (r + 0.032 * i * 0.28) * cos(a),
                1.488 - 0.018 * i - 0.043 * cos(a) ** 4 + 0.016 * sin(3 * a + 2 * i),
            )
        )

    b.tube(
        "Silk collar",
        collar,
        lambda t: 0.014 + 0.003 * cos(t * 26),
        char if i != 1 else leather,
        53,
    )
b.bone = "Root"
for j in range(3):
    band(
        "Belt",
        V((0, 0, 1.04 + 0.021 * j)),
        0.196,
        0.168,
        0.014,
        leather if j else umber,
    )
b.bone = "Satchel"
p = points[b.bone] + V((0.094, -0.019, -0.156))
q = Q(Z, 1.142) @ Q(Y, -0.191)
profile(
    "Pouch",
    p,
    [
        (-0.099, 0, 0, 0),
        (-0.084, 0.083, 0.049, 0),
        (0.034, 0.091, 0.058, 0),
        (0.09, 0.068, 0.042, 0),
        (0.095, 0, 0, 0),
    ],
    front,
    lambda u, v: (376 + 16 * sin(tau * u), 329 - 46 * v),
    30,
    q,
)
for s in (-1, 1):
    line(
        points[b.bone] + Y * 0.047 * s, p + q @ V((s * 0.062, 0, 0.071)), 0.017, leather
    )
    b.tube(
        "Piping",
        lambda t: p
        + q @ V((0.048 * s, -0.046 - 0.014 * sin(pi * t), 0.104 - 0.183 * t)),
        lambda t: 0.004,
        hemp,
        16,
    )


def flap(u, v):
    return p + q @ V(
        (
            (u - 0.5) * 0.153,
            -0.068 * sin(v * 1.743),
            0.089 - 0.104 * v + 0.023 * abs(2 * u - 1) ** 3,
        )
    )


cloth("Flap", flap, 19, 12, front, lambda u, v: (367 + 19 * u, 281 + 16 * v))
b.tube("Lip", lambda t: flap(t, 1), lambda t: 0.004, umber, 24)
bead(flap(0.52, 0.78), 0.011, brass)
# A travel folio hangs against the far side of the satchel.
p = points[b.bone] + V((0.05, 0.205, -0.094))
q = Q(Z, 2.459) @ Q(Y, 0.242)


def folio(u, v):
    return p + q @ V(((u - 0.5) * 0.193, -0.065, 0.206 * (v - 0.5)))


cloth("Sun folio", folio, 12, 17, back, lambda u, v: (357 + 44 * u, 304 - 55 * v))
for s in (-1, 1):
    line(folio(0, (s + 1) / 2), folio(1, (s + 1) / 2), 0.008, umber)
    line(folio((s + 1) / 2, 0), folio((s + 1) / 2, 1), 0.008, leather)
    line(folio((s + 1) / 2, 0.873), points[b.bone] + Y * 0.104, 0.013, umber)


def star(p, q, r):
    band("Sun", p, r, r, 0.0024, gilt, q @ Q(X, pi / 2))
    for j in range(12):
        a = tau * j / 12
        d = q @ V((sin(a), 0, cos(a)))
        line(p + d * (r + 0.004), p + d * (r + 0.014 + 0.012 * (j % 2)), 0.0026, gilt)


star(folio(0.5, 0.5), q, 0.024)
b.bone = "Compass"
p = points[b.bone] + V((0.076, -0.067, -0.18))
q = Q(Z, 0.571) @ Q(X, pi / 2)
b.tube(
    "Compass lanyard",
    lambda t: points[b.bone].lerp(p + 0.037 * Z, t) + 0.013 * sin(t * pi) * X,
    lambda t: 0.0043,
    hemp,
    31,
)
spin(
    "Compass", p, [(-0.015, 0), (-0.008, 0.036), (0.01, 0.036), (0.011, 0)], iron, 22, q
)
band("Bezel", p + q @ Z * 0.011, 0.035, 0.035, 0.005, brass, q)
line(p + q @ V((-0.016, 0.021, 0.012)), p + q @ V((0.016, -0.021, 0.012)), 0.0027, rust)
b.bone = "Cylinder"
p = points[b.bone] + V((-0.082, -0.021, -0.151))
line(points[b.bone] + Z * 0.104, p + Z * 0.106, 0.014, umber)
spin(
    "Map tube",
    p,
    [
        (-0.14, 0),
        (-0.134, 0.033),
        (-0.121, 0.039),
        (0.072, 0.037),
        (0.078, 0.046),
        (0.119, 0.047),
        (0.128, 0),
    ],
    brass,
    28,
)
for z in (-0.117, -0.063, 0.041, 0.073, 0.111):
    band("Binding", p + Z * z, 0.044, 0.044, 0.0044, umber)
# Two split, wind-fretted sheets, painted with the rear view of the cape.
# The upper edge follows the body while its lower folds lag behind.
b.bone = "Mantle"
for j in range(2):

    def trail(u, v):
        a = (u - 0.5) * (3.114 + 0.545 * j)
        r = (
            0.214
            + 0.274 * v
            + 0.026 * j
            + 0.019 * cos(11 * a + 4 * v)
            + 0.009 * sin(a * 23 - 6 * v)
        )
        h = 1.367 - v * (
            0.893
            - 0.223 * j
            + 0.118 * sin(3 * a + j)
            + 0.081 * cos(4 * a)
            + 0.027 * sin(31 * a)
            + 0.017 * cos(52 * a)
        )
        return V(
            (
                r * sin(a) + 0.144 * v * v,
                (0.142 + 0.176 * v + 0.026 * j) * cos(a)
                + 0.219 * v
                + 0.017 * cos(9 * a - 6 * v),
                h,
            )
        )

    obj = cloth(
        "Weathered mantle",
        trail,
        84,
        32,
        back,
        lambda u, v: (275 + 81 * (u - 0.5), 213 + v * (158 - 17 * j)),
    )
    g = obj.vertex_groups.new(name="Train")
    for vert in obj.data.vertices:
        w = min(1, max(0, (1.119 - vert.co.z) * 3.106))
        g.add([vert.index], w, "REPLACE")
        obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    torn = [
        f
        for f in mesh.faces
        if f.calc_center_median().z < 0.66 + 0.21 * j and rng.random() < 0.069
    ]
    bmesh.ops.delete(mesh, geom=torn, context="FACES")
    mesh.to_mesh(obj.data)
    mesh.free()
    b.bone = "Train"
    for i in range(64):
        p = trail((i + 0.26) / 64, 1)
        length = rng.uniform(0.028, 0.095)
        b.tube(
            "Flyaway thread",
            lambda t: p + V((0.034 * t * t, 0.008 * sin(t * 9), -t * length)),
            lambda t: 0.0021 * (1 - 0.841 * t),
            umber if i % 4 else char,
            5,
        )
    b.bone = "Mantle"


def cape(u, v):
    a = tau * u
    w = 0.122 + 0.267 * v + 0.008 * cos(11 * a + v * 4)
    r = 0.117 + 0.129 * v + 0.062 * v * sin(a) ** 2 + 0.014 * cos(13 * a - 7 * v)
    h = (
        1.459
        + 0.128 * sin(a) ** 2 * max(0, sin(pi * v)) ** 0.68
        - v * (0.239 - 0.114 * max(0, cos(a)) ** 3 + 0.182 * max(0, -cos(a)) ** 4)
        + 0.014 * cos(7 * a + v * 4)
    )
    return V((w * sin(a), -0.012 - r * cos(a), h))


cloth(
    "Shoulder cape",
    cape,
    72,
    21,
    back,
    lambda u, v: (247 + 33 * cos(2 * tau * u), 272 + 64 * v),
)
for j in range(3):
    b.tube(
        "Seam",
        lambda t: cape(t, 0.14 + 0.39 * j),
        lambda t: 0.009 if not j else 0.004,
        leather if j == 2 else char,
        79,
    )
for i in range(56):
    p = cape(i / 56, 1)
    line(p, p - 0.042 * Z, 0.0019, char)
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Arm" + k
    a = points[b.bone]
    c = points["Forearm" + k]
    q = Z.rotation_difference((c - a).normalized())

    def sleeve(u, v):
        angle = tau * u
        r = (
            0.068
            + 0.019 * sin(v * 2.367)
            + 0.008 * cos(6 * angle - v * 8)
            + 0.009 * sin(15 * angle + v * 13)
        )
        r *= min(1, v * 6, (1 - v) * 8)
        return a.lerp(c, v * 1.301 - 0.175) + q @ V(
            (r * sin(angle), -r * cos(angle), 0.011 * cos(6 * angle) * v)
        )

    cloth(
        "Blouse",
        sleeve,
        47,
        29,
        front,
        lambda u, v: (359 + 8 * sin(7 * u), 178 + 51 * v),
    )
    globe("Elbow", c, (0.075, 0.073, 0.071), flax)
    globe("Shoulder", a, (0.081, 0.08, 0.079), flax)
    b.bone = "Forearm" + k
    wrist = points["Hand" + k]
    q = Z.rotation_difference((wrist - c).normalized())
    l = (wrist - c).length
    profile(
        "Forearm",
        c,
        [
            (-0.06, 0.062, 0.057, 0),
            (0.038, 0.056, 0.061, 0),
            (0.098, 0.049, 0.046, 0),
            (0.132, 0.039, 0.038, 0),
            (l - 0.05, 0.032, 0.032, 0),
            (l, 0.032, 0.031, 0),
            (l + 0.029, 0.027, 0.026, 0),
        ],
        front,
        lambda u, v: (283 + 33 * v, 226 + 5 * sin(tau * u)),
        turn=q,
    )

    def cuff(u, v):
        a = u * tau
        r = (
            0.071
            + 0.006 * cos(11 * a + 6 * v)
            + 0.027 * sin(v * pi)
            + 0.006 * sin(8 * a - 17 * v)
        )
        return c + q @ V(
            (r * sin(a), -r * cos(a), -0.043 + 0.144 * v + 0.016 * sin(4 * a + v))
        )

    cloth(
        "Gathered cuff",
        cuff,
        52,
        24,
        front,
        lambda u, v: (341 + 7 * cos(6 * u), 199 + 37 * v),
    )
    for edge in (0, 1):
        cloth(
            "Inner fold",
            lambda u, v: cuff(u, edge).lerp(c + q @ Z * (0.084 * edge), v),
            52,
            4,
            front,
            lambda u, v: (339 + 8 * v, 198 + 19 * u),
        )
    b.tube("Linen hem", lambda t: cuff(t, 1), lambda t: 0.007, hemp, 52)
    globe("Wrist", wrist, (0.034, 0.034, 0.033), flesh, 14)
# A folded collar and rolled hood stand clear of the trailing layers.
b.bone = "Mantle"


def hood(u, v):
    a = pi * (u - 0.5)
    return V(
        (
            (0.124 + 0.151 * v) * sin(a),
            0.014
            + (0.106 + 0.393 * v - 0.193 * v * v) * cos(a)
            + 0.006 * cos(a * 17 + 5 * v),
            1.488 + 0.013 * sin(5 * a) - v * (0.106 + 0.212 * cos(a) ** 3),
        )
    )


cloth(
    "Folded hood", hood, 45, 18, back, lambda u, v: (254 + 66 * (u - 0.5), 286 + 54 * v)
)
for j in range(3):
    b.tube(
        "Cowl",
        lambda t: hood(t, 0.137 + 0.421 * j),
        lambda t: 0.014 - 0.002 * j,
        char,
        47,
    )
b.bone = "Head"
with bpy.data.libraries.load(str(folder / "alma_tern.blend")) as (src, dst):
    dst.objects = ["Measured portrait facial musculature"]
template = dst.objects[0]
faces = [tuple(f.vertices) for f in template.data.polygons if max(f.vertices) < 468]
bpy.data.objects.remove(template, do_unlink=True)
lm = [
    V(p)
    for p in json.loads(
        (folder / "march-source-final/esme_clast/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 2.295
    return local(d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Diarist")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Esme", mesh)
bpy.context.collection.objects.link(face)
face.parent = rig
face.vertex_groups.new(name="Head").add(list(range(468)), 1, "REPLACE")
face.modifiers.new("Portrait", "ARMATURE").object = rig
for f in mesh.polygons:
    f.use_smooth = True
uv(face, lambda i: (lm[i].x, 1 - lm[i].y))
rim = [127, 162, 21, 54, 103, 67, 109, 10, 338, 297, 332, 284, 251, 389, 356]


def temple(u, v):
    a = (u - 0.5) * pi
    p = vs[rim[round(u * 14)]]
    return p.lerp(local(0.088 * sin(a), 0.021, 0.011 + 0.084 * cos(a)), v) + turn @ V(
        (0.005 * sin(a), -0.008, 0.012 * cos(a))
    ) * sin(v * pi)


def brow_color(u, v):
    a = lm[rim[round(14 * u)]]
    return (a.x * 627 * (1 - v) + (326 + 4 * u) * v, a.y * 627 * (1 - v) + 32 * v)


cloth("Continuous forehead", temple, 14, 11, front, brow_color)
for s in (-1, 1):
    globe(
        "Nostril",
        vs[2] + turn @ V((0.008 * s, -0.003, 0.002)),
        (0.0041, 0.002, 0.0023),
        ink,
        16,
        turn,
    )
profile(
    "Crown",
    pivot,
    [
        (-0.082, 0.036, 0.036, 0.012),
        (-0.057, 0.064, 0.056, 0.012),
        (-0.021, 0.084, 0.077, 0.012),
        (0.025, 0.089, 0.079, 0.006),
        (0.059, 0.072, 0.069, 0.009),
        (0.078, 0.054, 0.051, 0.008),
        (0.09, 0.029, 0.033, 0.008),
        (0.094, 0, 0, 0.006),
    ],
    front,
    lambda u, v: (321 + 4 * sin(6 * u), 63 - 11 * v),
    42,
    turn,
)
jaw = [
    127,
    234,
    93,
    132,
    58,
    172,
    136,
    150,
    149,
    176,
    148,
    152,
    377,
    400,
    378,
    379,
    365,
    397,
    288,
    361,
    323,
    454,
    356,
]


def jowl(u, v):
    p = vs[jaw[round(u * 22)]]
    a = (u - 0.5) * pi
    end = local(0.074 * sin(a), 0.021 - 0.031 * cos(a), -0.076 + 0.042 * abs(sin(a)))
    return p.lerp(end, v) - turn @ Z * (0.005 * sin(pi * v))


cloth(
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (321 + 4 * sin(4 * u), 54 + 6 * v)
)
lip = material("Lid rose", (0.227, 0.086, 0.066))
for s in (-1, 1):

    def fold(t):
        return vs[2].lerp(vs[61 if s < 0 else 291], t) + turn @ V(
            (s * (0.009 + 0.004 * sin(pi * t)), 0.008, 0.003 - 0.014 * t)
        )

    b.tube("Smile line", fold, lambda t: 0.0007 * sin(pi * t), lip, 18)

    def lips(t):
        return vs[13].lerp(vs[61 if s < 0 else 291], t) + turn @ V(
            (0, -0.0015 * sin(pi * t), 0.001 * sin(t * 2 * pi))
        )

    b.tube("Mouth", lips, lambda t: 0.0013 * (1 - t * t), ink, 16)
    b.tube(
        "Lower lip",
        lambda t: lips(t) - Z * 0.003,
        lambda t: 0.002 * (1 - t * t),
        lip,
        15,
    )
for s in (-1, 1):
    p = local(s * 0.086, -0.005, -0.024)
    globe("Ear", p, (0.019, 0.023, 0.034), flesh)
    globe("Concha", p + V((0.011 * s, -0.01, 0)), (0.009, 0.014, 0.019), lip)
    band(
        "Helix",
        p + V((0.014 * s, -0.012, 0)),
        0.026,
        0.016,
        0.004,
        flesh,
        Q(Z, -s * 0.66) @ Q(Y, pi / 2),
    )
# A searching glance, subtle squint and the ringlets escaping from
# the forehead. Round the upper lid to follow each measured orbit.
for i in (33, 133, 263, 362):
    mesh.vertices[i].co -= turn @ (Y * (0.0082 if i in (33, 133) else 0.009))
b.eyes(mesh, gaze=0.579, opening=0.004)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.242, 0.196, 0.153, 1)
chestnut = pearl
copper = ivory
for s in (-1, 1):
    a, brow, c = [vs[i] for i in ((55, 52, 46) if s < 0 else (285, 282, 276))]

    def arch(t):
        return (
            (1 - t) ** 2 * a
            + 2 * t * (1 - t) * brow
            + t * t * c
            + turn @ V((0, -0.004 - 0.006 * sin(pi * t), 0.002 * sin(pi * t)))
        )

    b.tube("Brow", arch, lambda t: 0.001 + 0.0023 * sin(pi * t), smoke, 22)
    for i in range(15):
        p = arch(i / 15)
        line(
            p,
            p + turn @ V((0.003 * s, -0.001, 0.0036)),
            0.00073,
            copper if i % 8 == 0 else chestnut,
        )


# Hair swept from an uneven part to a knotted bun. Follow the contour of
# the head, then leave the shorter curls loose around the ears.
def crown(u, v):
    a = tau * u
    t = v * pi / 2
    r = (0.098 + 0.004 * cos(14 * a + 5 * v) + 0.003 * cos(23 * a + 6 * v)) * cos(t)
    return local(
        r * sin(a),
        0.008 - r * cos(a) - 0.024 * cos(a) ** 3 * cos(t),
        0.009 + 0.052 * cos(a) * cos(t) + 0.124 * sin(t),
    )


b.grid("Crown", crown, 87, 24, chestnut)
for s in (-1, 1):
    for i in range(17):
        u = (i + 0.31) / 17

        def strand(t):
            a = (
                -0.117
                + 0.07 * cos(5 * u)
                + 0.119 * sin(u * 11)
                + s * (-0.051 + 0.047 * cos(i * 2) + (pi + 0.045) * t)
            )
            h = (
                0.038
                + 0.912 * u
                + 0.038 * sin(13 * t + u * 19)
                + 0.026 * sin(33 * t + i * 4)
            )
            return crown(a / tau, h) + turn @ V(
                (
                    (0.004 + 0.008 * cos(14 * t + i * 3)) * sin(a),
                    -(0.006 + 0.011 * sin(17 * t + 5 * i)) * cos(a),
                    (0.005 + 0.008 * cos(12 * t + i)) * sin(pi * h / 2),
                )
            )

        b.tube(
            "Rolled crown",
            strand,
            lambda t: 0.0044 * (0.11 + 0.89 * max(0, sin(pi * t)) ** 0.4),
            copper if i % 8 == 0 else chestnut,
            27,
        )
for s in (-1, 1):
    b.bone = "Locks"
    for i in range(9):
        n = i * 0.498

        def wisp(t):
            a = 0.003 + s * (0.113 * t + 0.013 * sin(9 * t + n))
            return local(
                a,
                -0.105 + 0.073 * t * t + 0.013 * sin(12 * t + n),
                0.122 - (0.119 + 0.043 * cos(n)) * t * t + 0.011 * cos(9 * t + n),
            )

        b.tube(
            "Locks",
            wisp,
            lambda t: (0.0031 if i % 4 else 0.0013) * (1 - 0.93 * t * t),
            chestnut if i % 7 else copper,
            24,
        )
    for j in range(9):

        def fly(t):
            return local(
                s * (0.064 + 0.049 * sin(2.52 * t) + 0.011 * sin(t * 13 + j * 0.78)),
                -0.099 + 0.063 * t + 0.014 * cos(14 * t + j * 0.7),
                0.086 - 0.168 * t + 0.029 * cos(t * 6 + j * 0.59),
            )

        b.tube(
            "Strays",
            fly,
            lambda t: 0.0023 * (1 - 0.91 * t),
            chestnut if j % 4 else copper,
            19,
        )
b.bone = "Head"
p = local(-0.004, 0.092, 0.024)
globe("Gathered hair", p, (0.066, 0.059, 0.073), pearl, 24)
for i in range(24):
    a = i * tau / 24

    def coil(t):
        r = 0.079 * cos(1.405 * t) + 0.008 * sin(i + 12 * t)
        return p + turn @ V(
            (r * sin(a + 3 * t), 0.066 * sin(1.384 * t), r * cos(a + 3 * t))
        )

    b.tube(
        "Knot",
        coil,
        lambda t: 0.008 * (1 - 0.8 * t),
        smoke if i % 5 == 0 else ivory if i % 3 else pearl,
        21,
    )
for s in (-1, 1):
    p = local(0.093 * s, -0.029, -0.052)
    band("Drop earring", p, 0.008, 0.012, 0.0019, brass, turn @ Q(X, pi / 2))
    bead(p - 0.015 * Z, 0.006, ivory)
    # Fine laugh lines and the slight hollow beneath her lower lids.
    a = vs[33 if s < 0 else 263]
    for i in range(3):
        b.tube(
            "Crow's foot",
            lambda t: a
            + turn @ V((s * 0.019 * t, 0.024 * t, t * (i - 0.8) * 0.007 - 0.006)),
            lambda t: 0.00074 * (1 - t * t),
            lip,
            11,
        )
    # Three locks cross under and over each other, first behind the ear,
    # then over the shawl. Gold ties hold the looser ends together.
    k = f".{s}"

    def plait(t):
        a = 20 * t + n * tau / 3
        r = 0.018 - 0.007 * t
        return V(
            (
                0.104 * s + 0.01 * sin(5 * t + s) + r * sin(a),
                -0.037 - 0.222 * sin(1.51 * t) + 0.014 * cos(2 * a) * (1 - 0.27 * t),
                1.629 - 0.321 * t,
            )
        )

    for n in range(3):
        for j in (0, 1):
            b.bone = ("Braid" if j == 0 else "Fall") + k

            def segment(t):
                return plait(0.635 * t if j == 0 else 0.635 + 0.365 * t)

            b.tube(
                "Braid",
                segment,
                lambda t: 0.0152 - 0.003 * j - 0.002 * t,
                pearl if n != 1 else ivory,
                28,
            )
            for side in (-1, 1):
                b.tube(
                    "Woven hair",
                    lambda t: segment(t)
                    + V((0.009 * side, -0.011 + 0.002 * sin(t * 21 + n), 0.001)),
                    lambda t: 0.0021,
                    smoke if n == 0 and side == 1 else ivory,
                    23,
                )
    b.bone = "Tie" + k
    p = V((0.104 * s + 0.01 * sin(5 + s), -0.258, 1.308))
    for j in range(3):
        band(
            "Braid cuff",
            p - 0.008 * j * Z,
            0.028,
            0.03,
            0.0047,
            brass if j != 1 else gilt,
        )
    for j in range(14):
        a = j * tau / 14
        b.tube(
            "Loose tips",
            lambda t: p
            + V(
                (
                    0.021 * sin(a + t * 2) + s * 0.016 * t * t,
                    0.02 * cos(a + t * 3) - 0.028 * t,
                    -0.073 * t,
                )
            ),
            lambda t: 0.0059 * (1 - 0.836 * t),
            ivory if j % 3 else pearl,
            14,
        )
    b.bone = "Locks"
    for j in range(9):

        def wisp(t):
            return local(
                s * (0.066 + 0.128 * t) + 0.012 * sin(13 * t + j),
                -0.061 + 0.13 * t + 0.021 * cos(9 * t + j),
                0.074 - 0.163 * t + 0.023 * cos(9 * t + 2 * j),
            )

        b.tube(
            "Windswept curls",
            wisp,
            lambda t: 0.0013 * (1 - 0.846 * t),
            ivory if j % 2 else pearl,
            26,
        )
# Brass half-rims, restrained highlights, nose pads and hooked temples.
tint = material("Smoked quartz", (0.041, 0.023, 0.019))
tint.metallic = 0.217
tint.roughness = 0.196
b.bone = "Spectacles"
for s in (-1, 1):
    p = local(s * 0.034, -0.123, 0.013)
    q = turn @ Q(Z, 0.171 * s) @ Q(X, -0.053)
    globe("Lens", p, (0.029, 0.004, 0.025), tint, 28, q)
    band("Brass rim", p, 0.029, 0.025, 0.0018, brass, q @ Q(X, pi / 2))
    b.tube(
        "Sky",
        lambda t: p + q @ V((s * (0.011 + 0.012 * t), -0.003, 0.016 - 0.014 * t * t)),
        lambda t: 0.0013 * sin(t * pi),
        smoke,
        12,
    )
    d = p + q @ V((s * 0.03, 0, 0.006))
    bead(d, 0.0034, gold)
    b.tube(
        "Temple",
        lambda t: d.lerp(local(s * 0.095, 0.016, -0.016), t)
        + turn @ V((s * 0.017 * sin(pi * t), 0, 0.014 * sin(pi * t))),
        lambda t: 0.0022,
        brass,
        21,
    )
    bead(p + q @ V((-0.026 * s, 0.006, -0.008)), 0.0031, hemp)
b.tube(
    "Bridge",
    lambda t: local(0.016 * (t - 0.5), -0.127, 0.016 + 0.004 * sin(pi * t)),
    lambda t: 0.0021,
    gold,
    12,
)
b.bone = "Head"
for i in range(27):
    a = 1.434 + i * 0.128

    def nape(t):
        k = a + 0.083 * sin(i + 8 * t)
        r = 0.088 + 0.007 * sin(11 * t + i)
        return local(
            r * sin(k), 0.013 - r * cos(k), 0.021 - (0.082 + 0.015 * sin(6 * i)) * t
        )

    b.tube(
        "Nape",
        nape,
        lambda t: 0.009 * (1 - 0.81 * t),
        smoke if i % 4 == 0 else pearl,
        14,
    )
# The spine and the two board covers are separate from the page edges.
# Coordinates in the open book are measured from its central fold.
b.bone = "Journal"
origin = points["Journal"]
angle = Q(Y, -0.131) @ Q(X, 0.746)


def book(x, y, z):
    return origin + angle @ V((x, y + 0.51 * abs(x), z))


def leaf(u, v, s, h):
    return book(s * (0.007 + 0.174 * u), h - 0.011 * sin(u * pi), 0.254 * (v - 0.5))


line(book(0, 0, -0.129), book(0, 0, 0.129), 0.022, night)
for i in range(5):
    p = book(0, 0, 0.053 * i - 0.106)
    band("Spine rib", p, 0.023, 0.023, 0.0022, brass, angle)
for s in (-1, 1):
    for h in (-0.012, 0.025):
        b.grid(
            "Blue sketchbook" if h < 0 else "Pages",
            lambda u, v: leaf(u, v, s, h),
            18,
            11,
            night if h < 0 else paper,
        )
    for j in range(4):

        def edge(t, h):
            return leaf(*[(t, 0), (t, 1), (0, t), (1, t)][j], s, h)

        b.grid("Page block", lambda u, v: edge(u, 0.037 * v - 0.012), 19, 4, paper)
        for h in (-0.012, -0.004, 0.005, 0.017):
            b.tube(
                "Binding",
                lambda t: edge(t, h),
                lambda t: 0.0039 if h < -0.009 else 0.0011,
                inkblue if h < -0.009 else flax,
                21,
            )
    for j in (0, 1):

        def border(t):
            a = 0.081 + 0.829 * t
            return leaf(a, 0.063 + 0.871 * j, s, -0.015)

        b.tube("Gold tooling", border, lambda t: 0.0019, gilt, 18)
        b.tube(
            "Gold tooling",
            lambda t: leaf(0.068 + 0.856 * j, 0.06 + 0.879 * t, s, -0.015),
            lambda t: 0.0019,
            gilt,
            19,
        )
        for h in (0.069, 0.931):
            bead(leaf(h, 0.064 + 0.871 * j, s, -0.016), 0.0046, brass)
    star(leaf(0.5, 0.523, s, -0.016), angle @ Q(Z, s * 0.471), 0.017)
    # Twin horizon sketches in graphite.
    for i in range(4):
        b.tube(
            "Pencil mark",
            lambda t: leaf(
                0.116 + 0.781 * t, 0.358 + 0.036 * i + 0.017 * sin(23 * t + i), s, 0.026
            ),
            lambda t: 0.0011,
            inkblue,
            22,
        )
    b.tube(
        "Sketched sun",
        lambda t: leaf(
            0.497 + 0.13 * cos(t * tau), 0.613 + 0.095 * sin(t * tau), s, 0.026
        ),
        lambda t: 0.0013,
        inkblue,
        24,
    )
b.bone = "Page"
b.grid(
    "Turning leaf",
    lambda u, v: leaf(u, v, 1, 0.029) + angle @ Y * 0.007 * sin(u * pi),
    24,
    13,
    paper,
)
b.bone = "Ribbon"
b.tube(
    "Silk bookmark",
    lambda t: book(
        0.012 + 0.019 * sin(t * 4), 0.03 + 0.015 * cos(6 * t), -0.115 - 0.121 * t
    ),
    lambda t: 0.0047,
    night,
    18,
)
bead(book(0.012 + 0.019 * sin(4), 0.03 + 0.015 * cos(6), -0.236), 0.009, brass)


# Taper the fingertips and press them individually against the cover.
def finger(a, c, d, r):
    b.tube(
        "Finger",
        lambda t: a * (1 - t) ** 2 + c * 2 * t * (1 - t) + d * t * t,
        lambda t: r * (1 - 0.244 * t + 0.033 * sin(13 * t)),
        flesh,
        13,
    )
    globe("Tip", d, (r * 0.809, r * 0.815, r * 0.84), flesh, 11)
    globe("Nail", d + V((0, -0.006, 0.001)), (r * 0.526, r * 0.214, r * 0.539), hemp, 9)


b.bone = "Hand.1"
p = book(0.133, -0.044, -0.084)
line(points[b.bone], p, 0.038, flesh)
globe("Palm", p, (0.061, 0.031, 0.042), flesh, 20, angle @ Q(Z, 0.374))
for i in range(4):
    h = -0.041 - 0.02 * i
    finger(
        book(0.134, -0.041, h),
        book(0.076, -0.057, h + 0.017),
        book([0.055, 0.036, 0.047, 0.067][i], -0.023, h + 0.014 - 0.004 * i),
        0.0114,
    )
finger(p + X * 0.02, book(0.213, -0.028, -0.032), book(0.166, 0.043, -0.016), 0.014)
b.bone = "Hand.-1"
pin = points["Pencil"]
p = pin + V((-0.042, 0.013, -0.023))
globe("Palm", p, (0.046, 0.031, 0.042), flesh, 18, Q(Y, -0.47))
line(points[b.bone], p, 0.032, flesh)
for i in range(4):
    finger(
        pin + V((-0.052, 0.003, 0.011 - 0.02 * i)),
        pin + V((0.019 - 0.004 * i, -0.024, 0.032 - 0.021 * i)),
        pin + V((0.012 - 0.012 * i, 0.002, 0.003 - 0.016 * i)),
        0.011,
    )
finger(
    pin + V((-0.049, 0.036, -0.021)),
    pin + V((0.003, 0.046, 0.017)),
    pin + V((0.013, 0.016, 0.003)),
    0.014,
)
b.bone = "Pencil"
point = leaf(0.535, 0.712, -1, 0.027)
axis = (point - pin).normalized()
length = (point - pin).length
q = Z.rotation_difference(axis)
spin(
    "Cedar pencil",
    pin,
    [
        (-0.139, 0),
        (-0.138, 0.007),
        (length - 0.022, 0.007),
        (length - 0.007, 0.003),
        (length, 0),
    ],
    umber,
    10,
    q,
)
line(point - 0.008 * axis, point, 0.0024, inkblue)
band("Ferrule", pin - axis * 0.132, 0.007, 0.007, 0.0028, gold, q)
# Each mirage carries a thin gilt sun, a streak of reflected sky and
# three wavering lines above the salt. The second image inverts the first.
sea = material("Distant water", (0.176, 0.421, 0.507))
dawn = material("Heat haze", (0.94, 0.446, 0.092))
for i in range(2):
    b.bone = f"Mirage.{i}"
    p = points[b.bone]
    for j in range(2):
        r = 0.112 - 0.029 * j
        b.tube(
            "Sun",
            lambda t: p + V((r * cos(t * pi), 0.012 * cos(t * 9), r * sin(t * pi))),
            lambda t: 0.006 - 0.002 * j,
            dawn if not j else gold,
            37,
        )
    for j in range(3):
        b.tube(
            "Salt line",
            lambda t: p
            + V(
                (
                    (t - 0.5) * (0.413 - 0.036 * j),
                    0.017 * cos(j + 13 * t),
                    0.011 * sin(17 * t + j) - 0.026 * j,
                )
            ),
            lambda t: 0.006 * sin(pi * t),
            sea if not j else ivory,
            36,
        )
for i in range(8):
    b.bone = f"Ray.{i}"
    p = points[b.bone]
    b.tube(
        "Refraction",
        lambda t: p + V((0.049 * (t - 0.5), 0, 0.013 * cos(4 * t))),
        lambda t: 0.006 * sin(pi * t),
        ivory if i % 2 else dawn,
        9,
    )
finish(body, rig, None)
# Join at the original landmarks so the temple and jaw share normals
# with the central portrait, while retaining each patch's UV boundary.
import bmesh

m = bmesh.new()
m.from_mesh(body.data)
seams = {tuple(round(x, 5) for x in vs[i]) for i in rim + jaw}
border = [v for v in m.verts if tuple(round(x, 5) for x in v.co) in seams]
bmesh.ops.remove_doubles(m, verts=border, dist=0.000001)
m.to_mesh(body.data)
m.free()


# Analytic two-link solver in parent coordinates. Hands retain the exact
# tool orientation, and each boot stays flat during its loaded half step.
def reach(key, chain, goal, pole, q):
    a, k, h = [points[n] for n in chain]
    upper = k - a
    lower = h - k
    axis = goal - a
    n = axis.normalized()
    tangent = (pole - n * pole.dot(n)).normalized()
    d = (upper.length_squared - lower.length_squared + axis.length_squared) / (
        2 * axis.length
    )
    elbow = d * n + sqrt(max(0, upper.length_squared - d * d)) * tangent
    arm = upper.rotation_difference(elbow)
    fore = lower.rotation_difference(axis - elbow)
    key(chain[0], arm)
    key(chain[1], arm.inverted() @ fore)
    key(chain[2], fore.inverted() @ q)


counts = dict(Idle=110, Move=40, Attack=66, Hit=19, Victory=80, Yield=56)
flight = {}


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])
    rest = sin(p) if name == "Idle" else 0
    sketch = beat("Idle", 0.046, 0.199, 0.326, 0.467)
    sight = beat("Idle", 0.373, 0.571, 0.693, 0.838)
    recall = beat("Idle", 0.646, 0.804, 0.878, 0.992)
    step = sin(p) if name == "Move" else 0

    def wind(a, b, c, d):
        return beat("Attack", a / 66, b / 66, c / 66, d / 66)

    first = wind(0, 6, 11, 17)
    check = wind(9, 15, 16, 21)
    second = wind(15, 21, 23, 29)
    align = wind(22, 28, 29, 34)
    draw = wind(28, 35, 38, 47)
    fade = wind(39, 48, 50, 58)
    erase = wind(49, 57, 59, 66)
    hit = beat("Hit", 0, 0.164, 0.217, 0.486)
    close = beat("Hit", 0.11, 0.439, 0.538, 0.991)
    compare = beat("Victory", 0.022, 0.159, 0.221, 0.423)
    turn_page = beat("Victory", 0.149, 0.391, 0.496, 0.712)
    reveal = beat("Victory", 0.448, 0.743)
    sign = beat("Victory", 0.59, 0.779, 0.846, 0.98)
    stumble = beat("Yield", 0.017, 0.174, 0.232, 0.454)
    stoop = beat("Yield", 0.123, 0.582)
    shade = beat("Yield", 0.427, 0.953)
    shift = V(
        (
            0.039 * step
            - 0.021 * sketch
            + 0.038 * sight
            - 0.043 * first
            + 0.061 * check
            - 0.054 * second
            - 0.079 * align
            + 0.117 * draw
            - 0.071 * fade
            + 0.058 * erase
            + 0.067 * hit
            + 0.061 * compare
            - 0.046 * turn_page
            + 0.067 * reveal
            + 0.109 * stoop,
            0.021 * sketch
            - 0.021 * first
            + 0.048 * check
            - 0.052 * second
            + 0.073 * align
            - 0.177 * draw
            + 0.013 * fade
            + 0.061 * hit
            + 0.044 * compare
            - 0.071 * reveal
            + 0.046 * stumble
            - 0.113 * shade,
            0.006 * rest
            - 0.034 * step**2
            - 0.043 * sketch
            - 0.051 * first
            - 0.024 * check
            - 0.097 * second
            - 0.034 * align
            - 0.149 * draw
            - 0.035 * fade
            - 0.045 * erase
            - 0.113 * hit
            - 0.029 * close
            - 0.024 * compare
            - 0.061 * turn_page
            - 0.043 * reveal
            - 0.241 * stoop,
        )
    )
    key("Root", Q(), shift)
    lean = (
        0.017 * rest
        + 0.116 * sketch
        - 0.063 * sight
        + 0.087 * recall
        + 0.068 * step**2
        + 0.134 * first
        - 0.129 * check
        + 0.177 * second
        - 0.163 * align
        + 0.273 * draw
        - 0.049 * fade
        + 0.159 * erase
        - 0.218 * hit
        + 0.249 * close
        + 0.084 * compare
        - 0.126 * turn_page
        + 0.085 * reveal
        - 0.148 * stumble
        + 0.254 * stoop
        + 0.203 * shade
    )
    twist = (
        -0.091 * sketch
        + 0.251 * sight
        - 0.114 * recall
        + 0.155 * step
        + 0.124 * first
        - 0.193 * check
        + 0.237 * second
        - 0.411 * align
        + 0.519 * draw
        - 0.247 * fade
        + 0.121 * erase
        + 0.279 * hit
        - 0.236 * close
        - 0.213 * compare
        + 0.257 * turn_page
        - 0.263 * reveal
        - 0.214 * stumble
        + 0.267 * shade
    )
    spine = (
        Q(X, lean)
        @ Q(Z, twist)
        @ Q(
            Y,
            0.043 * step
            - 0.092 * sketch
            - 0.041 * first
            + 0.081 * check
            - 0.116 * second
            - 0.173 * align
            + 0.147 * draw
            - 0.103 * fade
            + 0.184 * hit
            - 0.09 * close
            + 0.119 * compare
            - 0.123 * turn_page
            + 0.168 * stoop,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.214 * sketch
            + 0.168 * sight
            - 0.414 * recall
            - 0.153 * step
            - 0.298 * first
            + 0.129 * check
            - 0.346 * second
            + 0.137 * align
            - 0.581 * draw
            + 0.026 * fade
            - 0.216 * erase
            - 0.318 * hit
            + 0.037 * close
            - 0.331 * compare
            + 0.037 * turn_page
            + 0.26 * reveal
            - 0.312 * sign
            + 0.228 * stumble
            - 0.227 * shade,
        )
        @ Q(
            X,
            0.024 * rest
            + 0.391 * sketch
            - 0.159 * sight
            + 0.324 * recall
            + 0.048 * step
            + 0.281 * first
            - 0.085 * check
            + 0.326 * second
            + 0.094 * align
            - 0.119 * draw
            + 0.094 * fade
            + 0.266 * erase
            - 0.227 * hit
            + 0.241 * close
            + 0.371 * compare
            + 0.198 * turn_page
            - 0.207 * reveal
            + 0.296 * sign
            - 0.121 * stumble
            + 0.294 * stoop
            + 0.231 * shade,
        )
        @ Q(
            Y,
            0.141 * sketch
            - 0.119 * sight
            + 0.104 * first
            - 0.119 * check
            + 0.187 * second
            - 0.147 * align
            + 0.168 * draw
            - 0.13 * hit
            + 0.144 * compare
            - 0.104 * turn_page
            + 0.167 * shade,
        ),
    )
    key(
        "Spectacles",
        Q(
            X,
            0.029 * sketch
            - 0.026 * check
            + 0.037 * second
            + 0.072 * hit
            + 0.039 * shade,
        ),
    )
    key(
        "Locks",
        Q(
            X,
            0.074 * rest
            + 0.135 * step
            + 0.116 * sketch
            - 0.141 * align
            + 0.258 * draw
            - 0.159 * fade
            - 0.242 * hit
            + 0.197 * compare
            + 0.163 * shade,
        ),
    )
    key(
        "Satchel",
        Q(
            X,
            -0.144 * step
            + 0.091 * sketch
            + 0.132 * first
            - 0.121 * align
            + 0.232 * draw
            - 0.182 * fade
            + 0.187 * hit
            - 0.131 * compare
            + 0.117 * turn_page
            - 0.163 * stoop,
        ),
    )
    key(
        "Compass",
        Q(
            Y,
            0.138 * step
            - 0.147 * first
            + 0.221 * align
            - 0.216 * draw
            + 0.177 * fade
            - 0.187 * hit
            + 0.148 * turn_page
            + 0.159 * stoop,
        ),
    )
    key(
        "Cylinder",
        Q(
            X,
            0.167 * step
            + 0.091 * second
            - 0.161 * align
            + 0.23 * draw
            - 0.156 * hit
            + 0.164 * compare
            - 0.211 * stoop,
        ),
    )
    key(
        "Mantle",
        Q(
            X,
            0.034 * rest
            + 0.111 * step**2
            + 0.083 * first
            + 0.071 * second
            + 0.168 * align
            + 0.235 * draw
            + 0.106 * fade
            + 0.112 * hit
            + 0.094 * compare
            + 0.078 * stoop,
        )
        @ Q(Z, -0.116 * draw + 0.087 * hit),
    )
    key(
        "Train",
        Q(
            X,
            0.072 * rest
            + 0.128 * step
            + 0.086 * second
            - 0.072 * align
            + 0.209 * draw
            + 0.167 * fade
            + 0.119 * close
            + 0.114 * turn_page
            + 0.231 * stoop,
        )
        @ Q(
            Z,
            0.073 * rest
            - 0.177 * step
            + 0.146 * check
            - 0.087 * second
            + 0.164 * align
            - 0.268 * draw
            + 0.243 * fade
            - 0.147 * hit
            + 0.126 * turn_page
            - 0.217 * shade,
        ),
        Z * (0.041 * step**2 + 0.133 * stoop),
    )
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.142 * step)
            + Z * (0.087 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.186 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.164 * step
                + 0.081 * first
                - 0.147 * draw
                + 0.079 * hit
                - 0.189 * stoop,
            )
            @ Q(
                Y, -s * (0.061 * first + 0.091 * second + 0.089 * draw + 0.166 * stoop)
            ),
            Z * max(0, -shift.z - 0.007),
        )
        key(
            "Braid" + k,
            Q(
                X,
                0.037 * rest
                + 0.063 * step
                - 0.219 * sketch
                + 0.127 * sight
                - 0.168 * first
                + 0.071 * check
                - 0.231 * second
                + 0.066 * align
                - 0.101 * draw
                - 0.117 * erase
                + 0.129 * hit
                - 0.246 * compare
                - 0.24 * shade,
            )
            @ Q(
                Y,
                0.052 * step
                - 0.064 * sketch
                + 0.119 * draw
                - 0.123 * hit
                + 0.091 * reveal,
            ),
        )
        key(
            "Fall" + k,
            Q(
                Y,
                0.079 * rest
                + 0.129 * step
                - 0.137 * first
                + 0.132 * second
                - 0.216 * draw
                + 0.172 * fade
                + 0.139 * hit
                - 0.099 * turn_page
                - 0.157 * stoop,
            ),
        )
        key(
            "Tie" + k,
            Q(
                X,
                0.098 * rest
                + 0.181 * step
                - 0.173 * sketch
                + 0.17 * check
                - 0.311 * draw
                + 0.159 * fade
                + 0.229 * hit
                + 0.146 * turn_page
                - 0.214 * shade,
            ),
        )
    # Keep the pencil on the paper while recording each pass. Its point
    # alone leaves the moving page on the flourish and the field sighting.
    center = origin + V(
        (
            0.012 * rest - 0.047 * step,
            -0.014 * rest - 0.037 * step**2,
            0.017 * rest + 0.044 * step**2,
        )
    )
    for w, o in [
        (sketch, (0.01, -0.441, 1.104)),
        (sight, (0.079, -0.41, 1.167)),
        (recall, (0.012, -0.437, 1.108)),
        (first, (0.044, -0.412, 1.061)),
        (check, (0.103, -0.433, 1.242)),
        (second, (0.021, -0.461, 1.041)),
        (align, (0.144, -0.451, 1.18)),
        (draw, (0.314, -0.296, 1.106)),
        (fade, (0.131, -0.482, 1.234)),
        (erase, (-0.026, -0.42, 1.094)),
        (hit, (0.222, -0.373, 1.264)),
        (close, (0.08, -0.341, 1.244)),
        (compare, (0.072, -0.463, 1.179)),
        (turn_page, (0.043, -0.434, 1.292)),
        (reveal, (0.136, -0.43, 1.17)),
        (stumble, (0.229, -0.428, 1.298)),
        (stoop, (0.069, -0.524, 0.884)),
        (shade, (0.126, -0.596, 0.761)),
    ]:
        center = center.lerp(V(o), w)
    q = (
        Q(
            Z,
            0.066 * rest
            - 0.105 * step
            - 0.061 * sketch
            - 0.177 * sight
            + 0.091 * first
            - 0.156 * check
            + 0.068 * second
            - 0.177 * align
            + 0.398 * draw
            - 0.143 * fade
            - 0.089 * erase
            + 0.277 * hit
            - 0.177 * close
            - 0.141 * compare
            + 0.182 * turn_page
            - 0.221 * reveal
            - 0.174 * stumble
            + 0.193 * shade,
        )
        @ Q(
            X,
            0.142 * sketch
            - 0.339 * sight
            + 0.18 * first
            - 0.24 * check
            + 0.137 * second
            - 0.446 * align
            - 0.596 * draw
            - 0.19 * fade
            + 0.163 * erase
            - 0.326 * hit
            - 0.527 * close
            + 0.049 * compare
            - 0.34 * turn_page
            - 0.137 * reveal
            - 0.257 * stumble
            + 0.157 * shade,
        )
        @ Q(
            Y,
            0.127 * step
            + 0.106 * sketch
            - 0.193 * first
            + 0.186 * check
            - 0.186 * second
            - 0.089 * align
            + 0.21 * draw
            - 0.109 * fade
            + 0.283 * hit
            + 0.099 * close
            - 0.117 * compare
            + 0.138 * turn_page
            - 0.108 * reveal
            + 0.249 * stumble
            - 0.189 * shade,
        )
    )
    pen = Q(
        Z,
        0.088 * step
        - 0.163 * sketch
        + 0.287 * sight
        - 0.243 * first
        - 0.139 * check
        + 0.187 * second
        - 0.531 * align
        - 0.416 * draw
        + 0.177 * fade
        + 0.233 * hit
        - 0.199 * compare
        + 0.241 * turn_page
        - 0.123 * reveal
        + 0.239 * stumble
        - 0.257 * shade,
    ) @ Q(
        Y,
        -0.082 * sketch
        - 0.249 * sight
        - 0.127 * first
        + 0.097 * check
        + 0.169 * second
        - 0.761 * align
        - 0.281 * draw
        + 0.147 * fade
        + 0.217 * hit
        - 0.193 * turn_page
        + 0.186 * reveal
        + 0.28 * shade,
    )
    for s, k, mat in [(1, ".1", q), (-1, ".-1", pen)]:
        if s == 1:
            target = center
        else:
            trace = sketch + first + second + erase + recall + sign
            uv = 0.535 + 0.249 * sin(4 * p) * trace
            page = leaf(uv, 0.712 + trace * (0.081 * cos(4 * p) - 0.113), -1, 0.027)
            target = center + q @ (page - origin) - pen @ (point - pin)
            for w, o in [
                (sight, (-0.368, -0.414, 1.544)),
                (check, (-0.224, -0.401, 1.315)),
                (align, (-0.521, -0.32, 1.518)),
                (draw, (-0.036, -0.851, 1.247)),
                (fade, (-0.301, -0.54, 1.15)),
                (hit, (-0.511, -0.367, 1.44)),
                (close, (-0.231, -0.473, 1.189)),
                (turn_page, (-0.33, -0.49, 1.33)),
                (reveal, (-0.239, -0.472, 1.293)),
                (stumble, (-0.439, -0.447, 1.034)),
                (shade, (-0.27, -0.601, 1.028)),
            ]:
                target = target.lerp(V(o), w)
        a, c, h = [points[n + k] for n in ("Arm", "Forearm", "Hand")]
        shoulder = points["Spine"] + shift + spine @ (a - points["Spine"])
        offset = mat @ (h - points["Journal" if s == 1 else "Pencil"])
        delta = target + offset - shoulder
        limit = (c - a).length + (h - c).length - 0.009
        if delta.length > limit:
            target -= delta.normalized() * (delta.length - limit)
        local = points["Spine"] + spine.inverted() @ (
            target + offset - points["Spine"] - shift
        )
        reach(
            key,
            ["Arm" + k, "Forearm" + k, "Hand" + k],
            local,
            V((s * 0.781, 0.16, -1)),
            spine.inverted() @ mat,
        )
    key("Journal")
    key("Pencil")
    key(
        "Page",
        angle
        @ Q(
            Z,
            0.067 * rest
            + 0.081 * step
            + 0.123 * sight
            + 0.106 * check
            + 0.227 * align
            + 0.33 * draw
            + 0.297 * hit
            + 0.807 * turn_page
            + 0.162 * shade,
        )
        @ angle.inverted(),
    )
    key(
        "Ribbon",
        Q(
            X,
            0.168 * step
            + 0.176 * first
            - 0.317 * draw
            + 0.199 * fade
            - 0.24 * hit
            + 0.171 * reveal
            - 0.163 * shade,
        ),
    )
    for i in range(10):
        k = f"Mirage.{i}" if i < 2 else f"Ray.{i-2}"
        start = 30 + i % 4
        end = start + 17
        if name == "Attack" and frame == start:
            flight[i] = target + pen @ (point - pin)
        u = min(1, max(0, (frame - start) / 9))
        late = max(0, frame - start - 9)
        goal = V((0, -1.71, 1.14))
        if i == 1:
            goal += V((0.018, 0.017, -0.137))
        if i >= 2:
            goal += V((0.278 * sin(i * 2.39), 0.082 * cos(i), 0.196 * cos(i * 2.39)))
        pos = flight.get(i, target).lerp(goal, u) + V(
            (
                0.086 * sin(u * pi) * (-1 if i == 1 else 1),
                -0.092 * late,
                0.173 * sin(pi * u) - 0.003 * late**2,
            )
        )
        active = wind(start - 1, start, end, end + 3)
        visible = wind(start, start + 2, end - 6, end)
        key(
            k,
            Q(Z, 0.108 * sin(pi * u) * active)
            @ Q(Y, (pi * i if i < 2 else i * 0.46 + u * 0.313) * active),
            active * (pos - points[k] - shift),
        )
        ctrl = rig.pose.bones[k]
        ctrl.scale = V((1, 1, 1)) * max(0.0001, visible * (0.29 + 0.77 * u))
        ctrl.keyframe_insert("scale", frame=frame)


bake(rig, counts.values(), pose)
