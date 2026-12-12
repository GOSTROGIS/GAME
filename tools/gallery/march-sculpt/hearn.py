"""Dov Hearn, sun-clock carrier on the Salt Waste Frontier. Reopen his studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Dov Hearn"]
# The studio scan fused the belt and arms into the draped chest.
# Retain the rig and recover his asymmetry from the measured facial points.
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


pivot = V((0, -0.049, 1.657))
joint("Root", (0, 0, 0.946))
joint("Spine", (0, 0, 0.964), "Root")
joint("Head", (0, -0.021, 1.541), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.139, 0.011, 0.946), "Root")
    joint("Shin" + k, (s * 0.166, -0.089 + 0.062 * s, 0.532), "Thigh" + k)
    joint("Foot" + k, (s * 0.195, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 1.049), "Root")
    joint("Arm" + k, (s * 0.222, 0.003, 1.398), "Spine")
    joint(
        "Forearm" + k,
        (-0.353, -0.152, 1.127) if s < 0 else (0.382, -0.111, 1.134),
        "Arm" + k,
    )
    joint(
        "Hand" + k,
        (-0.188, -0.413, 1.073) if s < 0 else (0.317, -0.394, 1.092),
        "Forearm" + k,
    )
joint("Dial", (0.061, -0.417, 1.186), "Hand.1")
joint("Noon", (0.061, -0.417, 1.186), "Dial")
joint("Satchel", (-0.197, -0.061, 1.043), "Root")
joint("Weight", (0.169, -0.147, 1.051), "Root")
joint("Pin", (-0.134, -0.202, 1.385), "Spine")
joint("Mantle", (0, 0.08, 1.401), "Spine")
joint("Train", (0, 0.19, 1.072), "Mantle")
joint("Roll", (-0.263, 0.12, 1.368), "Spine")
joint("Locks", (-0.015, -0.072, 1.727), "Head")
turn = Q(Z, 0.27) @ Q(X, -0.075) @ Q(Y, 0.059)
for i in range(12):
    joint(f"Ray.{i}", (0, 0, 1.133), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(915)
front = paint("The hour", folder / "march-concepts/dov_hearn.webp")
back = paint("Ochre mantle", folder / "march-back-paintings/dov_hearn-rear.webp")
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
    [(0.835, 0.155, 0.112, 0), (0.942, 0.191, 0.138, 0), (1.091, 0.161, 0.125, 0)],
    back,
    lambda u, v: (270 + 25 * sin(tau * u), 329 - 55 * v),
)

# Laced leather boots beneath the skirt.
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Foot" + k
    p = V((0.195 * s, 0.067 * s, 0))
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
        lambda u, v: (315 + s * 74 + 17 * sin(tau * u), 601 - v * 47),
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
        line(a, end, 0.068 if n else 0.087, leather)
        globe("Knee", a, (0.074, 0.079, 0.081), leather, 12)

import bmesh

ochre = material("Ochre", (0.353, 0.151, 0.028))
earth = material("Burnt sienna", (0.194, 0.061, 0.014))
linen = material("Calico", (0.379, 0.25, 0.137))
brim = material("Rim", (0.269, 0.238, 0.203))
stone = material("Gritstone", (0.19, 0.16, 0.147))
sun = material("Sunlight", (0.986, 0.641, 0.203))
pale = material("Noon", (0.969, 0.858, 0.589))


def spot(p, r, mat):
    globe("Stud", p, (r, r, r), mat, 8)


# Long loose trouser legs with folds gathering at the knees and boot tops.
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Shin" + k
    a = points[b.bone]
    p = points["Foot" + k]
    q = Z.rotation_difference((a - p).normalized())

    def gaiter(u, v):
        angle = tau * u
        r = (
            0.082
            + 0.034 * sin(v * 2.39)
            + 0.008 * cos(11 * angle + 9 * v)
            + 0.014 * sin(4 * angle - 22 * v)
        )
        return p + q @ V(
            (
                r * sin(angle),
                -r * cos(angle),
                0.129 + 0.261 * v + 0.021 * sin(6 * angle - 11 * v),
            )
        )

    cloth(
        "Boot folds",
        gaiter,
        42,
        31,
        front,
        lambda u, v: (250 + 17 * sin(6 * u), 469 - 63 * v),
    )
    band("Roll", p + q @ Z * 0.151, 0.086, 0.092, 0.012, umber, q)
    globe("Knee", a, (0.105, 0.11, 0.112), leather)
    b.bone = "Thigh" + k
    hip = points[b.bone]

    def leg(u, v):
        angle = tau * u
        w = (
            0.108
            + 0.035 * sin(pi * v)
            + 0.014 * cos(8 * angle + 3 * v)
            + 0.009 * sin(5 * angle + 14 * v)
        )
        return hip.lerp(a, 1.19 * v - 0.046) + V(
            (w * sin(angle), -w * cos(angle), 0.014 * cos(11 * angle + v * 4))
        )

    cloth(
        "Traveller trousers",
        leg,
        43,
        29,
        front,
        lambda u, v: (259 + 15 * sin(u * 6), 403 + 33 * v),
    )
    b.tube("Felled seam", lambda t: leg(s * 0.248, t), lambda t: 0.003, umber, 36)
    b.bone = "Apron" + k
    # Layers of frayed linen flare beneath a split belt.
    for j in range(2):

        def flap(u, v):
            a = s * (0.021 + 0.119 * j + (u if s > 0 else 1 - u) * 3.237 - 0.213 * v)
            w = (
                0.222
                + 0.093 * v
                + 0.019 * j
                + 0.013 * cos(18 * a - 4 * v)
                + 0.009 * sin(a * 31 + 3 * v)
            )
            z = 1.069 - v * (
                0.442
                - 0.112 * j
                + 0.08 * sin(3 * a + 2 * j)
                + 0.048 * cos(5 * a)
                + 0.017 * sin(25 * a)
                + 0.013 * cos(48 * a)
            )
            return V((w * sin(a), -0.86 * w * cos(a), z))

        obj = cloth(
            "Linen skirt",
            flap,
            44,
            17,
            back if j == 0 else front,
            lambda u, v: (
                (317 + 24 * sin(6 * u), 329 + 82 * v)
                if not j
                else (307 + 15 * sin(5 * u), 268 + 87 * v)
            ),
        )
        g = obj.vertex_groups.new(name="Root")
        for vert in obj.data.vertices:
            w = min(1, max(0, (vert.co.z - 0.643) * 2.91))
            g.add([vert.index], w, "REPLACE")
            obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
        for i in range(21):
            p = flap(i / 21, 1)
            line(
                p, p - Z * rng.uniform(0.011, 0.051), 0.0022, linen if j == 1 else umber
            )
b.bone = "Root"
for j in range(3):
    band(
        "Belt",
        Z * (1.033 + 0.017 * j),
        0.238,
        0.206,
        0.015,
        umber if not j else leather,
    )
for s in (-1, 1):
    b.tube(
        "Crossed belt",
        lambda t: V(
            (
                s * 0.214 * sin(pi * (t - 0.5)),
                -0.226 * sin(pi * t),
                1.013 + 0.151 * (t - 0.5),
            )
        ),
        lambda t: 0.019,
        leather,
        37,
    )
    band(
        "Link", V((s * 0.142, -0.194, 1.037)), 0.026, 0.023, 0.005, brass, Q(X, pi / 2)
    )
b.bone = "Spine"
profile(
    "Neck",
    V(),
    [
        (1.35, 0.103, 0.104, 0),
        (1.437, 0.078, 0.074, -0.012),
        (1.573, 0.079, 0.081, -0.021),
        (1.607, 0.087, 0.081, -0.033),
    ],
    front,
    lambda u, v: (288 + 6 * sin(6 * u), 101 - 31 * v),
)


def shirt(u, v):
    a = u * tau
    w = (
        0.191
        + 0.049 * sin(pi * v * 0.98)
        - 0.106 * v**8
        + 0.012 * sin(16 * a + 3 * v)
        + 0.007 * sin(27 * a - 8 * v)
    )
    return V((w * sin(a), -0.829 * w * cos(a), 1.001 + 0.472 * v))


cloth(
    "Ruffled shirt",
    shirt,
    57,
    29,
    front,
    lambda u, v: (289 + 11 * sin(tau * u), 204 - 54 * v),
)
for s in (-1, 1):
    b.tube("Trim", lambda t: shirt(0.039 * s, t), lambda t: 0.011, umber, 32)
    for j in range(7):
        spot(shirt(0.039 * s, 0.081 + 0.131 * j), 0.0072, brass)
b.bone = "Satchel"
p = points[b.bone] + V((-0.097, -0.069, -0.161))
q = Q(Z, -1.128) @ Q(Y, -0.127)
profile(
    "Saddle bag",
    p,
    [
        (-0.114, 0, 0, 0),
        (-0.106, 0.103, 0.042, 0),
        (0.074, 0.101, 0.067, 0),
        (0.103, 0.085, 0.051, 0),
        (0.111, 0, 0, 0),
    ],
    back,
    lambda u, v: (329 + 18 * sin(tau * u), 342 - 57 * v),
    29,
    q,
)
for s in (-1, 1):
    line(points[b.bone] + Y * 0.042 * s, p + q @ V((s * 0.078, 0, 0.089)), 0.014, umber)
    line(
        p + q @ V((s * 0.073, -0.056, 0.084)),
        p + q @ V((s * 0.073, -0.056, -0.089)),
        0.008,
        leather,
    )


def flap(u, v):
    return p + q @ V(
        (
            0.197 * (u - 0.5),
            -0.079 * sin(1.854 * v),
            0.108 - 0.134 * v + 0.026 * abs(2 * u - 1) ** 3,
        )
    )


cloth("Flap", flap, 19, 13, back, lambda u, v: (312 + 39 * u, 285 + 27 * v))
b.tube("Lip", lambda t: flap(t, 1), lambda t: 0.004, umber, 22)
for j in range(3):
    spot(flap(0.5, 0.256 + 0.263 * j), 0.0088, brass)
line(p, p + q @ Y * 0.135, 0.022, leather)
b.bone = "Weight"
p = points[b.bone] + V((0.078, -0.063, -0.228))
b.tube(
    "Fitting",
    lambda t: points[b.bone].lerp(p + Z * 0.079, t) + X * 0.018 * sin(pi * t),
    lambda t: 0.009,
    leather,
    16,
)
band("Ring", p + 0.086 * Z, 0.023, 0.021, 0.005, brass, Q(X, pi / 2))
globe("Sphere", p, (0.064, 0.064, 0.067), brim, 29)
for j in range(3):
    band("Meridian", p, 0.065, 0.068, 0.0034, brass, Q(Z, j * pi / 3) @ Q(X, pi / 2))
band("Equator", p, 0.065, 0.065, 0.004, brass)
# The weathered ochre cape falls in overlapping strips. The near
# shoulder carries the long face and the pale backing shows on the far side.
b.bone = "Mantle"
for j in range(3):

    def trail(u, v):
        a = [-1.818 + 3.777 * u, -1.826 + 3.997 * u, -2.286 + 2.464 * u][j]
        r = (
            0.262
            + 0.204 * v
            + 0.024 * j
            + 0.019 * cos(14 * a - v * 4)
            + 0.011 * sin(29 * a + v * 7)
        )
        y = 0.176 + 0.194 * v + 0.036 * j + 0.013 * cos(16 * a - 3 * v)
        z = (
            1.449
            + 0.019 * cos(11 * a) * (1 - v) ** 3
            - v
            * (
                [1.131, 0.749, 1.093][j]
                + 0.071 * sin(3 * a + 2 * j)
                + 0.063 * cos(6 * a + 0.041)
                + 0.025 * sin(23 * a)
                + 0.017 * sin(51 * a)
            )
        )
        tuck = (1 - v) ** 6
        return V(
            (
                r * sin(a) * (1 - 0.368 * tuck) - 0.059 * v,
                y * cos(a) * (1 - 0.624 * tuck) + 0.093 * v,
                z - 0.056 * tuck,
            )
        )

    def dye(u, v):
        return [
            (249 + 28 * sin(8 * u), 186 + 162 * v),
            (235 + 17 * sin(8 * u), 153 + 68 * v),
            (209 - 53 * v + 10 * sin(8 * u), 159 + 163 * v),
        ][j]

    obj = cloth("Sun mantle", trail, 59, 23, front if j == 2 else back, dye)
    g = obj.vertex_groups.new(name="Train")
    for vert in obj.data.vertices:
        w = min(1, max(0, (1.227 - vert.co.z) * 3.261))
        g.add([vert.index], w, "REPLACE")
        obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
    m = bmesh.new()
    m.from_mesh(obj.data)
    bmesh.ops.delete(
        m,
        geom=[
            f
            for f in m.faces
            if f.calc_center_median().z < (0.549 if j != 1 else 0.841)
            and rng.random() < 0.054
        ],
        context="FACES",
    )
    m.to_mesh(obj.data)
    m.free()
    b.bone = "Train"
    for i in range(42):
        d = trail((i + 0.216) / 42, 1)
        length = rng.uniform(0.009, 0.068)
        b.tube(
            "Fringe",
            lambda t: d + V((-0.015 * t, 0.005 * cos(t * 7), -length * t)),
            lambda t: 0.0026 * (1 - 0.871 * t),
            ochre if j == 2 else hemp,
            6,
        )
    b.bone = "Mantle"


def shoulder(u, v):
    a = tau * u
    w = 0.137 + 0.253 * v + 0.009 * cos(11 * a + 4 * v)
    r = 0.146 + 0.186 * v + 0.043 * v * sin(a) ** 2 + 0.011 * sin(13 * a - 7 * v)
    h = (
        1.494
        + 0.121 * sin(a) ** 2 * max(0, sin(pi * v)) ** 0.748
        - v * (0.263 - 0.168 * max(0, cos(a)) ** 3 + 0.171 * max(0, -cos(a)) ** 3)
        + 0.016 * sin(7 * a - v * 4)
    )
    return V((w * sin(a), -0.019 - r * cos(a), h))


cloth(
    "Gathered cape",
    shoulder,
    72,
    23,
    back,
    lambda u, v: (305 + 36 * sin(6 * u), 86 + 38 * v),
)
for j in range(4):
    b.tube(
        "Swag",
        lambda t: shoulder(t, 0.042 + 0.247 * j),
        lambda t: 0.014 - 0.003 * j,
        ochre if j % 2 else earth,
        72,
    )
for i in range(53):
    p = shoulder(i / 53, 1)
    line(p, p - Z * rng.uniform(0.011, 0.044), 0.0026, ochre)
b.bone = "Pin"
p = points[b.bone] - 0.107 * Y
band("Sun pin", p, 0.051, 0.051, 0.009, brass, Q(X, pi / 2))
for i in range(9):
    a = i * tau / 9
    spot(p + V((0.05 * sin(a), -0.004, 0.05 * cos(a))), 0.008, sun)
line(p + V((-0.046, 0, 0.014)), p + V((0.052, 0, -0.023)), 0.006, brass)
b.bone = "Roll"
p = points[b.bone] + V((-0.071, 0.094, 0.024))
q = Q(Y, 1.683) @ Q(X, -0.196)


def roll(u, v):
    a = 5.16 * pi * u
    r = 0.018 + 0.081 * u
    return p + q @ V((r * sin(a), r * cos(a), 0.408 * (v - 0.5) + 0.006 * cos(a * 7)))


cloth(
    "Bedroll", roll, 66, 19, back, lambda u, v: (386 + 12 * sin(tau * u), 91 + 26 * v)
)
for s in (-1, 1):
    b.tube("Roll seam", lambda t: roll(t, (s + 1) / 2), lambda t: 0.006, umber, 67)
    d = p + q @ Z * (s * 0.115)
    spin("Roll strap", d, [(-0.023, 0.104), (0.023, 0.104)], leather, 26, q)
    for h in (-1, 1):
        band("Strap welt", d + q @ Z * (h * 0.021), 0.104, 0.104, 0.004, hemp, q)
    line(d + q @ Y * 0.083, d + Y * 0.047 - Z * 0.167, 0.013, leather)
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Arm" + k
    a = points[b.bone]
    c = points["Forearm" + k]
    q = Z.rotation_difference((c - a).normalized())

    def sleeve(u, v):
        angle = tau * u
        r = (
            0.078
            + 0.025 * sin(v * 2.367)
            + 0.013 * cos(6 * angle - v * 8)
            + 0.009 * sin(15 * angle + v * 13)
        )
        r *= min(1, v * 6)
        return a.lerp(c, v * 1.218 - 0.194) + q @ V(
            (r * sin(angle), -r * cos(angle), 0.019 * cos(6 * angle) * v)
        )

    cloth(
        "Blouse",
        sleeve,
        47,
        29,
        front,
        lambda u, v: (238 + 8 * sin(7 * u), 211 + 42 * v),
    )
    globe("Elbow", c, (0.072, 0.074, 0.076), flesh)
    globe("Shoulder", a, (0.083, 0.084, 0.081), leather)
    b.bone = "Forearm" + k
    wrist = points["Hand" + k]
    q = Z.rotation_difference((wrist - c).normalized())
    l = (wrist - c).length
    profile(
        "Forearm",
        c,
        [
            (-0.051, 0.064, 0.059, 0),
            (0.038, 0.072, 0.071, 0),
            (0.109, 0.059, 0.056, 0),
            (0.157, 0.047, 0.043, 0),
            (l - 0.05, 0.032, 0.032, 0),
            (l, 0.037, 0.038, 0),
        ],
        front,
        lambda u, v: (289 + 11 * v, 216 + 7 * sin(6 * u)),
        turn=q,
    )

    def cuff(u, v):
        a = u * tau
        r = (
            0.064
            + 0.007 * cos(11 * a + 6 * v)
            + 0.021 * sin(v * pi)
            + 0.008 * sin(8 * a - 17 * v)
        )
        return c + q @ V(
            (r * sin(a), -r * cos(a), -0.061 + 0.136 * v + 0.023 * sin(4 * a + v))
        )

    cloth(
        "Gathered cuff",
        cuff,
        52,
        24,
        front,
        lambda u, v: (232 + 8 * cos(6 * u), 215 + 34 * v),
    )
    for edge in (0, 1):
        cloth(
            "Inner fold",
            lambda u, v: cuff(u, edge).lerp(c + q @ Z * (0.062 * edge), v),
            52,
            4,
            front,
            lambda u, v: (230 + 8 * u, 218 + 19 * v),
        )
    b.tube("Inner seam", lambda t: cuff(t, 0.01), lambda t: 0.014, umber, 47)
    b.tube("Linen hem", lambda t: cuff(t, 1), lambda t: 0.007, hemp, 52)
    globe("Wrist", wrist, (0.039, 0.042, 0.039), flesh, 15)
    for j in range(4):
        band(
            "Bangle",
            wrist - q @ Z * (0.031 + 0.019 * j),
            0.046 + 0.003 * j,
            0.043 + 0.003 * j,
            0.0056,
            brass if j % 3 else leather,
            q,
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
        (folder / "march-source-final/dov_hearn/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 2.691
    return local(1.109 * d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Sun-clock carrier")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Dov Hearn", mesh)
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
    return (a.x * 627 * (1 - v) + (308 + 4 * u) * v, a.y * 627 * (1 - v) + 29 * v)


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
        (-0.057, 0.072, 0.056, 0.012),
        (-0.021, 0.084, 0.077, 0.012),
        (0.025, 0.089, 0.079, 0.006),
        (0.059, 0.072, 0.069, 0.009),
        (0.078, 0.054, 0.051, 0.008),
        (0.09, 0.029, 0.033, 0.008),
        (0.094, 0, 0, 0.006),
    ],
    front,
    lambda u, v: (304 + 4 * sin(6 * u), 58 - 12 * v),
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
    end = local(0.085 * sin(a), 0.021 - 0.031 * cos(a), -0.076 + 0.042 * abs(sin(a)))
    return p.lerp(end, v) - turn @ Z * (0.005 * sin(pi * v))


cloth(
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (306 + 4 * sin(4 * u), 45 + 5 * v)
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
    p = local(s * 0.092, -0.005, -0.024)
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
# A determined high chin, subtle squint and the ringlets escaping from
# the forehead. Round the upper lid to follow each measured orbit.
for i in (33, 133, 263, 362):
    mesh.vertices[i].co -= turn @ (Y * (0.0082 if i in (33, 133) else 0.0092))
b.eyes(mesh, gaze=0.539, opening=0.00394)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.301, 0.255, 0.207, 1)
chestnut = material("Chestnut", (0.022, 0.01, 0.007))
copper = material("Copper", (0.053, 0.028, 0.013))
for s in (-1, 1):
    a, brow, c = [vs[i] for i in ((55, 52, 46) if s < 0 else (285, 282, 276))]

    def arch(t):
        return (
            (1 - t) ** 2 * a
            + 2 * t * (1 - t) * brow
            + t * t * c
            + turn @ V((0, -0.002 - 0.006 * sin(pi * t), 0.002 * sin(pi * t)))
        )

    b.tube("Brow", arch, lambda t: 0.001 + 0.0028 * sin(pi * t), chestnut, 22)
    for i in range(19):
        p = arch(i / 19)
        line(
            p,
            p + turn @ V((0.003 * s, -0.001, 0.0036)),
            0.00073,
            copper if i % 8 == 0 else chestnut,
        )
salt = material("Salt grey", (0.118, 0.091, 0.066))
for i in range(45):
    a = 1.033 + 4.018 * i / 44
    length = rng.uniform(0.139, 0.221)
    r = rng.uniform(0.095, 0.111)

    def curl(t):
        k = a + 0.123 * cos(17 * t + i) + 0.108 * sin(9 * t + 0.671 * i)
        return local(
            (r + 0.012 * sin(19 * t + i)) * sin(k),
            -r * cos(k) + 0.039 * t,
            0.079 - length * t + 0.011 * sin(17 * t + i),
        )

    b.tube(
        "Tousled lock",
        curl,
        lambda t: 0.0049 * (1 - t * t) + 0.00061,
        chestnut if i % 4 else copper,
        26,
    )
# Weathered moustache and beard, seeded on the measured jaw planes.
for s in (-1, 1):
    for i in range(21):
        c = vs[61 if s < 0 else 291]

        def whisker(t):
            return vs[13].lerp(c, t) + turn @ V(
                (
                    s * (0.002 + 0.022 * t * t),
                    -0.009 + 0.00039 * i - 0.006 * sin(pi * t),
                    0.009 + 0.00053 * i - 0.013 * t**3 + 0.004 * sin(pi * t),
                )
            )

        b.tube(
            "Moustache",
            whisker,
            lambda t: 0.0023 * (1 - 0.78 * t),
            salt if i % 8 == 0 else chestnut if i % 3 else copper,
            17,
        )
for tri in faces:
    p = sum((vs[i] for i in tri), V()) / 3
    x, y, z = turn.inverted() @ (p - pivot)
    if (
        z < -0.078 or (z < -0.019 and abs(x) > 0.054) or (z < -0.049 and abs(x) > 0.039)
    ) and y < -0.027:
        h = rng.uniform(0.024, 0.061)

        def tuft(t):
            return p + turn @ V(
                (
                    (0.002 + 0.002 * cos(x * 211)) * sin(t * 5 + z * 97)
                    + 0.089 * x * sin(pi * t),
                    -0.007 * sin(pi * t),
                    -h * t,
                )
            )

        b.tube(
            "Whiskers",
            tuft,
            lambda t: 0.0031 * (1 - t * t) + 0.00027,
            rng.choice([salt, copper, copper, chestnut, chestnut, chestnut]),
            9,
        )
for i in range(41):
    a = i * 2.399
    p = vs[152] + turn @ V((0.033 * cos(a), -0.006 + 0.012 * sin(a), 0.014))
    b.tube(
        "Chin beard",
        lambda t: p
        + turn
        @ V(
            (
                0.003 * sin(t * 5 + a),
                -0.004 * sin(pi * t),
                -(0.043 + 0.014 * cos(a * 3)) * t,
            )
        ),
        lambda t: 0.0031 * (1 - t * t),
        salt if i % 7 == 0 else copper if i % 3 else chestnut,
        13,
    )


# Windswept hair combed back at the temples.
def crown(u, v):
    a = tau * u
    h = v * pi / 2
    r = (0.112 + 0.009 * cos(a * 13 + v * 4) + 0.005 * sin(17 * a - v * 3)) * cos(h)
    return local(
        r * sin(a),
        0.009 - r * cos(a) - 0.018 * cos(a) ** 3 * cos(h),
        0.001 + 0.061 * cos(a) * cos(h) + 0.121 * sin(h),
    )


b.grid("Crown", crown, 61, 19, chestnut)
for s in (-1, 1):
    for j in range(18):

        def curl(t):
            a = -0.251 + 0.081 * cos(j * 4) + s * (3.232 * t + 0.072 * sin(17 * t + j))
            h = (j + 0.76) / 19 + 0.076 * sin(11 * t + j) + 0.04 * cos(23 * t - j)
            return crown(a / tau, h) + turn @ V(
                (
                    0.009 * cos(14 * t + j) * sin(a),
                    -0.011 * sin(t * 16 + j) * cos(a),
                    0.011 * cos(16 * t + j),
                )
            )

        b.tube(
            "Loose curl",
            curl,
            lambda t: 0.0057 * (0.16 + 0.84 * max(0, sin(pi * t)) ** 0.47),
            copper if j % 6 == 0 else chestnut,
            26,
        )
    b.bone = "Locks"
    for j in range(12):

        def strand(t):
            return local(
                s * (0.041 + 0.082 * t + 0.011 * cos(13 * t + j)),
                -0.107 + 0.05 * t * t + 0.012 * sin(11 * t + j),
                0.082
                - (0.121 + 0.049 * cos(j * 3)) * t
                + 0.016 * sin(t * 8 + j * 0.216),
            )

        b.tube(
            "Ringlet",
            strand,
            lambda t: 0.0025 * (1 - 0.91 * t),
            chestnut if j % 4 else copper,
            19,
        )
    b.bone = "Head"
    for j in range(3):
        a = vs[33 if s < 0 else 263]
        b.tube(
            "Smile crease",
            lambda t: a
            + turn @ V((s * 0.017 * t, 0.014 * t, -0.008 + 0.005 * (j - 1) * t)),
            lambda t: 0.00073 * sin(pi * t),
            lip,
            8,
        )
# Hand-cut stone dial. Individual wedges are separated by recessed dark
# joints. All three main meridians carry a different number of inlays.
b.bone = "Dial"
origin = points["Dial"]
angle = Q(Z, 0.116) @ Q(Y, 0.081) @ Q(X, 0.842)


def dial(x, y, z):
    return origin + angle @ V((x, y, z))


def polar(a, r, h):
    return dial(r * sin(a), r * cos(a), h)


spin(
    "Stone core",
    origin,
    [
        (-0.043, 0),
        (-0.041, 0.166),
        (-0.032, 0.209),
        (-0.026, 0.229),
        (0.013, 0.229),
        (0.018, 0.196),
        (0.019, 0),
    ],
    stone,
    48,
    angle,
)
for j in range(20):
    a = tau * j / 20
    relief = rng.uniform(0.038, 0.043)

    def wedge(u, v):
        levels = [
            (0.034, 0.019),
            (0.034, relief),
            (0.189, relief),
            (0.198, relief - 0.009),
            (0.201, relief),
            (0.223, relief + 0.003),
            (0.231, relief - 0.006),
            (0.231, -0.021),
            (0.218, -0.035),
        ]
        r, h = levels[round(v * 8)]
        return polar(a + 0.004 + 0.306 * u, r, h + 0.002 * sin(8 * u + j))

    cloth(
        "Dressed stone",
        wedge,
        9,
        8,
        front,
        lambda u, v: (356 + 23 * sin(u * 2 + j), 169 + 32 * v),
    )
    for end in (0, 1):
        b.grid(
            "Joint",
            lambda u, v: wedge(end, u).lerp(polar(a + 0.306 * end, 0.112, 0.007), v),
            8,
            2,
            stone,
        )
    line(polar(a, 0.039, 0.04), polar(a, 0.192, 0.04), 0.0023, umber)
    for i in range(1 + j % 3):
        d = a + 0.157 + (i - j % 3 / 2) * 0.041
        line(polar(d, 0.179, 0.044), polar(d, 0.194, 0.044), 0.0018, brass)
    for i in range(4):
        d = a + rng.uniform(0.027, 0.282)
        spot(polar(d, rng.uniform(0.071, 0.186), relief + 0.001), 0.0032, brim)
    spot(polar(a + 0.154, 0.212, relief + 0.003), 0.0053, brass)
band("Brass ring", origin + angle @ Z * 0.038, 0.034, 0.034, 0.005, brass, angle)
band("Rear support", origin - angle @ Z * 0.043, 0.167, 0.167, 0.006, leather, angle)


def pointer(t):
    return dial(0.13 * t + 0.011 * sin(t * pi), 0.073 * t, 0.009 + 0.294 * t)


b.tube(
    "Bone gnomon", pointer, lambda t: 0.024 - 0.015 * t + 0.003 * cos(11 * t), pale, 28
)
globe("Rounded end", pointer(1), (0.011, 0.012, 0.013), pale, 12)
for i in range(4):
    b.tube(
        "Bone grain",
        lambda t: pointer(0.2 + 0.762 * t)
        + angle @ V((0.013 * sin(i * 1.571), 0.014 * cos(i * 1.571), 0)),
        lambda t: 0.0016 * sin(pi * t),
        linen,
        16,
    )
b.bone = "Noon"
# An articulated shadow moves over the face independently of the dial.
b.tube(
    "Moving shadow",
    lambda t: dial(0, 0.032 + 0.145 * t, 0.046),
    lambda t: 0.006 * (1 - 0.896 * t),
    ink,
    18,
)
for s in (-1, 1):
    b.bone = f"Hand.{s}"
    wrist = points[b.bone]
    palm = dial(s * 0.217, -0.079, -0.049)
    line(wrist, palm, 0.037, flesh)
    globe("Palm", palm, (0.039, 0.06, 0.032), flesh, 21, angle @ Q(Z, s * 1.286))
    for j in range(4):
        a = s * (1.724 + 0.093 * j)

        def finger(t):
            return polar(
                a + s * 0.031 * t,
                0.219 + 0.029 * sin(pi * t) + 0.002 * j,
                -0.056 + 0.109 * t - 0.004 * j,
            )

        b.tube(
            "Curled finger",
            finger,
            lambda t: 0.0118 * (1 - 0.211 * t + 0.046 * sin(12 * t)),
            flesh,
            14,
        )
        globe("Tip", finger(1), (0.009, 0.01, 0.009), flesh, 10)
        spot(finger(1) + angle @ Z * 0.008, 0.0059, hemp)

    def thumb(t):
        return palm.lerp(polar(s * 1.55, 0.184, 0.054), t) + angle @ V(
            (s * 0.044 * sin(pi * t), 0.004, 0.031 * sin(pi * t))
        )

    b.tube("Thumb", thumb, lambda t: 0.016 - 0.004 * t, flesh, 16)
    globe("Tip", thumb(1), (0.013, 0.013, 0.013), flesh, 12)
    spot(thumb(1) + angle @ Z * 0.011, 0.0072, hemp)
# A travelling light with three distinct crowns. The first carries the
# timing marker, while the flanking shafts catch up as it dissipates.
for i in range(12):
    b.bone = f"Ray.{i}"
    p = points[b.bone]
    if not i:
        globe("Noon", p, (0.057, 0.051, 0.057), pale, 22)
        band("Halo", p, 0.094, 0.094, 0.006, sun, Q(X, pi / 2))
        for j in range(3):
            a = tau * j / 3
            b.tube(
                "Crown",
                lambda t: p
                + V((0.136 * sin(a + 1.81 * t), 0, 0.136 * cos(a + 1.81 * t))),
                lambda t: 0.005 * sin(t * pi),
                pale,
                16,
            )
    else:
        b.tube(
            "Rays",
            lambda t: p + Y * (0.249 * (t - 0.5)),
            lambda t: 0.011 * (1 - 0.914 * t),
            sun if i % 3 else pale,
            9,
        )
        spot(p - Y * 0.119, 0.007, pale)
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


counts = dict(Idle=98, Move=42, Attack=68, Hit=20, Victory=78, Yield=60)
flight = {}


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])
    rest = sin(p) if name == "Idle" else 0
    read = beat("Idle", 0.046, 0.228, 0.331, 0.542)
    horizon = beat("Idle", 0.353, 0.561, 0.742, 0.953)
    step = sin(p) if name == "Move" else 0

    def wind(a, b, c, d):
        return beat("Attack", a / 68, b / 68, c / 68, d / 68)

    shade = wind(0, 11, 14, 23)
    find = wind(9, 21, 24, 31)
    tilt = wind(20, 29, 31, 37)
    cast = wind(28, 36, 39, 48)
    glare = wind(36, 42, 45, 54)
    turn = wind(43, 52, 55, 62)
    reset = wind(53, 61, 63, 68)
    hit = beat("Hit", 0, 0.118, 0.22, 0.506)
    cover = beat("Hit", 0.139, 0.454, 0.561, 0.98)
    east = beat("Victory", 0.039, 0.177, 0.238, 0.389)
    west = beat("Victory", 0.209, 0.418, 0.479, 0.627)
    crown = beat("Victory", 0.467, 0.714, 0.783, 0.972)
    smile = beat("Victory", 0.726, 0.956)
    recoil = beat("Yield", 0.023, 0.187, 0.241, 0.519)
    sink = beat("Yield", 0.127, 0.644)
    shade_face = beat("Yield", 0.438, 0.924)
    shift = V(
        (
            0.047 * step
            + 0.034 * read
            - 0.036 * horizon
            + 0.067 * shade
            - 0.081 * find
            - 0.031 * tilt
            + 0.114 * cast
            - 0.039 * glare
            - 0.061 * turn
            + 0.029 * reset
            - 0.071 * hit
            + 0.079 * east
            - 0.081 * west
            + 0.057 * crown
            - 0.109 * sink,
            0.011 * read
            - 0.051 * shade
            + 0.082 * find
            + 0.014 * tilt
            - 0.179 * cast
            + 0.047 * glare
            + 0.042 * turn
            + 0.086 * hit
            - 0.014 * east
            + 0.021 * west
            - 0.053 * crown
            + 0.074 * recoil
            - 0.103 * shade_face,
            0.006 * rest
            - 0.036 * step**2
            - 0.061 * read
            - 0.084 * shade
            - 0.037 * find
            - 0.05 * tilt
            - 0.14 * cast
            - 0.039 * glare
            - 0.066 * turn
            - 0.081 * hit
            - 0.035 * cover
            - 0.057 * east
            - 0.053 * west
            - 0.038 * crown
            - 0.253 * sink,
        )
    )
    key("Root", Q(), shift)
    lean = (
        0.026 * rest
        + 0.179 * read
        - 0.041 * horizon
        + 0.081 * step**2
        + 0.224 * shade
        - 0.126 * find
        - 0.087 * tilt
        + 0.328 * cast
        - 0.067 * glare
        + 0.113 * turn
        + 0.063 * reset
        - 0.186 * hit
        + 0.203 * cover
        + 0.117 * east
        + 0.139 * west
        - 0.169 * crown
        - 0.079 * smile
        - 0.171 * recoil
        + 0.284 * sink
        + 0.189 * shade_face
    )
    twist = (
        0.173 * read
        - 0.227 * horizon
        + 0.167 * step
        + 0.243 * shade
        - 0.31 * find
        - 0.163 * tilt
        + 0.354 * cast
        + 0.127 * glare
        - 0.237 * turn
        + 0.083 * reset
        - 0.231 * hit
        + 0.287 * cover
        + 0.373 * east
        - 0.421 * west
        + 0.122 * crown
        + 0.198 * smile
        - 0.238 * recoil
        + 0.181 * shade_face
    )
    spine = (
        Q(X, lean)
        @ Q(Z, twist)
        @ Q(
            Y,
            0.063 * step
            + 0.084 * read
            + 0.139 * shade
            - 0.147 * find
            + 0.094 * tilt
            + 0.133 * cast
            - 0.141 * turn
            - 0.197 * hit
            + 0.146 * east
            - 0.157 * west
            + 0.067 * crown
            - 0.143 * sink,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.289 * read
            - 0.381 * horizon
            - 0.132 * step
            - 0.431 * shade
            + 0.426 * find
            - 0.017 * tilt
            - 0.481 * cast
            + 0.114 * glare
            + 0.326 * turn
            - 0.162 * reset
            + 0.306 * hit
            - 0.417 * cover
            + 0.199 * east
            - 0.147 * west
            + 0.137 * crown
            + 0.119 * smile
            + 0.214 * recoil
            - 0.206 * shade_face,
        )
        @ Q(
            X,
            0.036 * rest
            + 0.311 * read
            - 0.097 * horizon
            + 0.057 * step
            + 0.317 * shade
            - 0.152 * find
            + 0.169 * tilt
            - 0.177 * cast
            - 0.096 * glare
            + 0.178 * turn
            + 0.118 * reset
            - 0.247 * hit
            + 0.217 * cover
            + 0.141 * east
            + 0.213 * west
            - 0.279 * crown
            + 0.161 * smile
            - 0.181 * recoil
            + 0.312 * sink
            + 0.261 * shade_face,
        )
        @ Q(
            Y,
            -0.132 * read
            + 0.118 * horizon
            - 0.139 * shade
            + 0.165 * find
            - 0.137 * tilt
            + 0.164 * cast
            - 0.141 * turn
            - 0.169 * hit
            - 0.131 * east
            + 0.117 * west
            - 0.133 * smile
            + 0.159 * shade_face,
        ),
    )
    key(
        "Locks",
        Q(
            X,
            0.074 * rest
            + 0.138 * step
            + 0.127 * read
            + 0.117 * shade
            - 0.169 * find
            + 0.267 * cast
            - 0.144 * turn
            - 0.237 * hit
            + 0.149 * west
            - 0.177 * crown
            + 0.161 * shade_face,
        ),
    )
    key(
        "Satchel",
        Q(
            X,
            0.19 * step
            - 0.148 * shade
            + 0.127 * find
            - 0.187 * cast
            + 0.153 * glare
            + 0.174 * hit
            + 0.142 * west
            - 0.311 * sink,
        ),
    )
    key(
        "Weight",
        Q(
            Y,
            0.079 * rest
            - 0.221 * step
            + 0.169 * shade
            - 0.246 * find
            + 0.348 * cast
            - 0.163 * glare
            - 0.174 * turn
            + 0.262 * hit
            - 0.166 * east
            + 0.228 * west
            - 0.151 * crown
            + 0.171 * sink,
        ),
    )
    key(
        "Pin",
        Q(
            Y,
            0.071 * step
            + 0.087 * shade
            - 0.113 * cast
            + 0.157 * hit
            + 0.116 * west
            - 0.122 * sink,
        ),
    )
    key(
        "Roll",
        Q(
            X,
            0.041 * rest
            + 0.083 * step
            - 0.067 * shade
            + 0.123 * cast
            - 0.076 * glare
            + 0.138 * hit
            + 0.093 * west
            - 0.117 * sink,
        ),
    )
    cloak = Q(
        X,
        0.047 * rest
        + 0.086 * step**2
        + 0.124 * shade
        + 0.107 * find
        + 0.181 * cast
        + 0.148 * glare
        - 0.082 * turn
        + 0.131 * hit
        + 0.082 * east
        + 0.079 * west
        + 0.162 * crown
        + 0.083 * shade_face,
    ) @ Q(Z, 0.057 * step - 0.137 * cast + 0.103 * turn + 0.113 * hit)
    key("Mantle", cloak)
    pivot = points["Spine"] + spine @ (points["Mantle"] - points["Spine"]) + shift
    natural = pivot + spine @ cloak @ (points["Train"] - points["Mantle"])
    train = Q(
        X,
        0.071 * rest
        + 0.169 * step**2
        + 0.157 * shade
        + 0.171 * find
        + 0.418 * cast
        + 0.19 * glare
        + 0.177 * turn
        + 0.181 * hit
        + 0.156 * east
        + 0.118 * west
        + 0.193 * crown
        + 0.214 * shade_face,
    ) @ Q(
        Z,
        0.111 * step
        + 0.123 * shade
        - 0.177 * find
        + 0.253 * cast
        - 0.143 * turn
        + 0.139 * hit
        + 0.147 * east
        - 0.187 * west,
    )
    goal = natural.copy()
    goal.z = max(1.09, natural.z)
    goal.y = max(0.157, natural.y)
    inv = (spine @ cloak).inverted()
    key("Train", inv @ train, inv @ (goal - natural))
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.143 * step)
            + Z * (0.089 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.188 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.178 * step
                + 0.067 * shade
                - 0.151 * cast
                + 0.08 * hit
                - 0.179 * sink,
            )
            @ Q(Y, -s * (0.083 * shade + 0.127 * cast + 0.171 * sink)),
            Z * max(0, -shift.z - 0.009),
        )
    center = origin + V(
        (
            0.021 * rest - 0.038 * step,
            -0.019 * rest - 0.036 * step**2,
            0.017 * rest + 0.041 * step**2,
        )
    )
    for w, o in [
        (read, (0.074, -0.486, 1.182)),
        (horizon, (0.137, -0.401, 1.203)),
        (shade, (0.074, -0.508, 1.067)),
        (find, (-0.116, -0.431, 1.363)),
        (tilt, (-0.074, -0.377, 1.416)),
        (cast, (0.056, -0.769, 1.191)),
        (glare, (0.117, -0.536, 1.278)),
        (turn, (-0.119, -0.463, 1.101)),
        (reset, (0.09, -0.417, 1.18)),
        (hit, (0.179, -0.442, 1.31)),
        (cover, (0.073, -0.378, 1.279)),
        (east, (0.181, -0.467, 1.241)),
        (west, (-0.167, -0.471, 1.22)),
        (crown, (0.047, -0.382, 1.564)),
        (smile, (0.079, -0.417, 1.204)),
        (recoil, (0.146, -0.451, 1.339)),
        (sink, (0.019, -0.489, 0.853)),
        (shade_face, (0.014, -0.597, 0.803)),
    ]:
        center = center.lerp(V(o), w)
    q = (
        Q(
            Z,
            0.047 * rest
            - 0.141 * step
            + 0.174 * read
            - 0.223 * horizon
            + 0.236 * shade
            - 0.347 * find
            - 0.118 * tilt
            - 0.143 * cast
            + 0.314 * glare
            - 0.263 * turn
            + 0.133 * reset
            + 0.309 * hit
            - 0.218 * cover
            + 0.343 * east
            - 0.386 * west
            + 0.108 * crown
            - 0.14 * recoil
            + 0.131 * shade_face,
        )
        @ Q(
            X,
            0.083 * step
            - 0.443 * read
            + 0.093 * horizon
            - 0.531 * shade
            - 0.163 * find
            + 0.314 * tilt
            + 0.664 * cast
            + 0.219 * glare
            - 0.318 * turn
            + 0.12 * reset
            + 0.364 * hit
            + 0.581 * cover
            - 0.33 * east
            - 0.367 * west
            - 0.146 * crown
            + 0.167 * smile
            + 0.316 * recoil
            - 0.381 * sink
            + 0.192 * shade_face,
        )
        @ Q(
            Y,
            0.109 * step
            - 0.137 * read
            + 0.18 * shade
            - 0.263 * find
            + 0.091 * tilt
            + 0.163 * cast
            - 0.124 * glare
            - 0.177 * turn
            + 0.243 * hit
            - 0.115 * cover
            + 0.247 * east
            - 0.263 * west
            + 0.063 * crown
            + 0.114 * recoil
            - 0.184 * sink,
        )
    )
    for _ in range(7):
        for s in (-1, 1):
            k = f".{s}"
            a, c, h = [points[n + k] for n in ("Arm", "Forearm", "Hand")]
            shoulder = points["Spine"] + shift + spine @ (a - points["Spine"])
            delta = center + q @ (h - origin) - shoulder
            limit = (c - a).length + (h - c).length - 0.008
            if delta.length > limit:
                center -= delta.normalized() * (delta.length - limit)
    for s in (-1, 1):
        k = f".{s}"
        target = center + q @ (points["Hand" + k] - origin)
        local = points["Spine"] + spine.inverted() @ (target - points["Spine"] - shift)
        reach(
            key,
            ["Arm" + k, "Forearm" + k, "Hand" + k],
            local,
            V((s * 0.751, 0.097, -1)),
            spine.inverted() @ q,
        )
    key("Dial")
    # He checks two competing readings of noon and lifts the dial into
    # the sun. A pulse starts at the tip of the gnomon, then travels free.
    shadow = (
        0.246 * rest
        + 0.213 * step
        + 0.841 * read
        - 0.548 * horizon
        + 1.461 * shade
        - 1.071 * find
        + 0.17 * tilt
        + 0.217 * turn
        + 0.414 * hit
        + 1.461 * east
        - 1.461 * west
        + 0.394 * smile
        + 1.902 * shade_face
    )
    key("Noon", angle @ Q(Z, shadow) @ angle.inverted())
    for i in range(12):
        k = f"Ray.{i}"
        start = 32 + i % 3
        end = start + 18
        if name == "Attack" and frame == start:
            flight[i] = center + q @ (pointer(1) - origin)
        u = min(1, max(0, (frame - start) / 9))
        late = max(0, frame - start - 9)
        target = V((0, -1.71, 1.17))
        if i:
            target += V(
                (0.268 * sin(i * 2.43), 0.096 * sin(i * 4), 0.259 * cos(i * 2.43))
            )
        pos = flight.get(i, center).lerp(target, u) + V(
            (0, -0.087 * late, 0.09 * sin(u * pi))
        )
        active = wind(start - 1, start, end, end + 3)
        visible = wind(start, start + 3, end - 7, end)
        if name == "Victory" and not i:
            active = beat("Victory", 0.531, 0.576, 0.734, 0.803)
            visible = beat("Victory", 0.581, 0.656, 0.709, 0.768)
            pos = center + q @ (pointer(1) - origin)
        key(
            k,
            Q(Y, (i * 0.363 + u * 2.417 + 0.091 * late) * active),
            active * (pos - points[k] - shift),
        )
        ctrl = rig.pose.bones[k]
        ctrl.scale = V((1, 1, 1)) * max(0.0001, visible * (0.391 + 0.731 * u))
        ctrl.keyframe_insert("scale", frame=frame)


bake(rig, counts.values(), pose)
