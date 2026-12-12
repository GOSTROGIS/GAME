"""Pavo Silt, well lip mason on the Salt Waste Frontier. Reopen his studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Pavo Silt"]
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


pivot = V((0, -0.049, 1.681))
joint("Root", (0, 0, 0.946))
joint("Spine", (0, 0, 0.964), "Root")
joint("Head", (0, -0.021, 1.565), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.139, 0.011, 0.946), "Root")
    joint("Shin" + k, (s * 0.166, -0.089 + 0.062 * s, 0.532), "Thigh" + k)
    joint("Foot" + k, (s * 0.195, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 1.049), "Root")
    joint("Arm" + k, (s * 0.231, 0.008, 1.42), "Spine")
    joint(
        "Forearm" + k,
        (-0.399, -0.091, 1.147) if s < 0 else (0.431, -0.132, 1.117),
        "Arm" + k,
    )
    joint(
        "Hand" + k,
        (-0.462, -0.238, 0.931) if s < 0 else (0.429, -0.338, 1.241),
        "Forearm" + k,
    )
joint("Fork", (0.428, -0.403, 1.292), "Hand.1")
joint("Plumb", (0.584, -0.389, 0.816), "Root")
joint("Square", (0.19, -0.083, 1.055), "Root")
joint("Mallet", (0.029, -0.188, 1.048), "Root")
joint("Pouch", (-0.202, -0.054, 1.011), "Root")
joint("Cravat", (0.011, -0.147, 1.455), "Spine")
joint("Locks", (0, -0.074, 1.738), "Head")
joint("Fingers", (-0.483, -0.252, 0.908), "Hand.-1")
turn = Q(Z, 0.313) @ Q(X, -0.147) @ Q(Y, -0.022)
for i in range(18):
    joint(f"Twine.{i}", (0, 0, 1.12), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(631)
front = paint("A deeper well", folder / "march-concepts/pavo_silt.webp")
back = paint("Road maps", folder / "march-back-paintings/pavo_silt-rear.webp")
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

limestone = material("Dust", (0.48, 0.363, 0.251))
stone = material("Sandstone", (0.341, 0.151, 0.061))
chalk = material("Chipped edge", (0.474, 0.26, 0.117))
flax = material("Measuring cord", (0.538, 0.361, 0.198))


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
                0.129 + 0.278 * v + 0.021 * sin(6 * angle - 11 * v),
            )
        )

    cloth(
        "Boot folds",
        gaiter,
        42,
        31,
        front,
        lambda u, v: (257 + 13 * sin(6 * u), 478 - 61 * v),
    )
    band("Roll", p + q @ Z * 0.151, 0.086, 0.092, 0.012, umber, q)
    globe("Knee", a, (0.105, 0.11, 0.112), leather)
    b.bone = "Thigh" + k
    hip = points[b.bone]

    def leg(u, v):
        angle = tau * u
        w = (
            0.111
            + 0.042 * sin(pi * v)
            + 0.014 * cos(8 * angle + 3 * v)
            + 0.009 * sin(5 * angle + 14 * v)
        )
        return hip.lerp(a, 1.19 * v - 0.046) + V(
            (w * sin(angle), -w * cos(angle), 0.014 * cos(11 * angle + v * 4))
        )

    cloth(
        "Mason trousers",
        leg,
        43,
        29,
        front,
        lambda u, v: (263 + 16 * sin(u * 6), 401 + 48 * v),
    )
    b.tube("Felled seam", lambda t: leg(s * 0.248, t), lambda t: 0.003, umber, 36)
    b.bone = "Apron" + k

    def flap(u, v):
        a = s * (-0.126 + 3.401 * (u if s > 0 else 1 - u))
        r = (
            0.237
            + 0.076 * v
            + 0.013 * cos(16 * a + v * 3)
            + 0.012 * sin(29 * a - 6 * v)
        )
        z = 1.102 - v * (
            0.449 + 0.045 * sin(5 * a) + 0.018 * sin(29 * a) + 0.009 * sin(51 * a)
        )
        return V((r * sin(a), -0.871 * r * cos(a), z))

    obj = cloth(
        "Patched tunic",
        flap,
        54,
        22,
        back,
        lambda u, v: (322 + 73 * sin(6 * u), 316 + 62 * v),
    )
    g = obj.vertex_groups.new(name="Root")
    for vert in obj.data.vertices:
        w = min(1, max(0, (vert.co.z - 0.685) * 2.951))
        g.add([vert.index], w, "REPLACE")
        obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
    b.tube("Welt", lambda t: flap(t, 0.989), lambda t: 0.0034, hemp, 61)
    for j in range(27):
        p = flap(j / 27, 1)
        line(p, p - Z * rng.uniform(0.007, 0.037), 0.0021, umber)
b.bone = "Root"
for j in range(3):
    band(
        "Belt",
        Z * (1.04 + 0.021 * j),
        0.243,
        0.222,
        0.014,
        umber if j != 1 else leather,
    )
band("Buckled", V((-0.017, -0.228, 1.064)), 0.051, 0.033, 0.007, brass, Q(X, pi / 2))
line(V((-0.056, -0.232, 1.064)), V((0.009, -0.237, 1.064)), 0.004, brass)
for s in (-1, 1):
    for j in range(4):
        a = s * (0.417 + 0.729 * j)
        d = V((0.244 * sin(a), -0.222 * cos(a), 1.057))
        line(d + 0.045 * Z, d - 0.045 * Z, 0.011, leather)
        spot(d + 0.014 * Z, 0.0088, brass)
    b.bone = f"Apron.{s}"

    def leatherwork(u, v):
        a = s * ((u if s > 0 else 1 - u) * 0.72 - 0.016)
        w = 0.258 + 0.093 * v + 0.006 * sin(16 * a + 4 * v)
        return V(
            (
                w * sin(a),
                -0.904 * w * cos(a),
                1.05 - v * (0.432 + 0.011 * cos(9 * a) + 0.007 * sin(38 * a)),
            )
        )

    o = cloth(
        "Rawhide apron",
        leatherwork,
        21,
        19,
        front,
        lambda u, v: (355 + 16 * sin(6 * u), 334 + 38 * v),
    )
    g = o.vertex_groups.new(name="Root")
    for vert in o.data.vertices:
        w = min(1, max(0, (vert.co.z - 0.635) * 3.09))
        g.add([vert.index], w, "REPLACE")
        o.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
    for j in range(19):
        p = leatherwork(rng.random(), rng.uniform(0.35, 0.96))
        spot(p, rng.uniform(0.0017, 0.0041), limestone)
    b.bone = "Root"
# Buckled pouches under the crossed straps. The wooden mallet and
# mason's square swing from their own loops.
for j in range(3):
    b.bone = "Pouch" if not j else "Root"
    q = Q(Z, (-1.412, 1.461, pi)[j])
    p = q @ V((0, -0.284, 0.933))
    profile(
        "Tool pouch",
        p,
        [
            (-0.089, 0, 0, 0),
            (-0.081, 0.092, 0.049, 0),
            (0.048, 0.092, 0.063, 0),
            (0.081, 0.076, 0.046, 0),
            (0.084, 0, 0, 0),
        ],
        back,
        lambda u, v: (321 + 19 * cos(tau * u), 297 - 42 * v),
        29,
        q,
    )
    for s in (-1, 1):
        line(
            p + q @ V((0.061 * s, 0, 0.061)),
            p + q @ V((0.053 * s, 0.046, 0.146)),
            0.013,
            leather,
        )

    def flap(u, v):
        return p + q @ V(
            (
                0.169 * (u - 0.5),
                -0.068 * sin(v * 1.831),
                0.08 - 0.091 * v + 0.017 * abs(2 * u - 1) ** 3,
            )
        )

    cloth("Flap", flap, 17, 11, back, lambda u, v: (298 + 37 * u, 252 + 17 * v))
    b.tube("Welt", lambda t: flap(t, 1), lambda t: 0.0048, umber, 22)
    line(flap(0.5, 0.77), flap(0.5, 1) - Z * 0.044, 0.016, leather)
    spot(flap(0.5, 0.866), 0.009, brass)


def bar(p, r, q, mat):
    v = [
        p + q @ V((x * r[0], y * r[1], z * r[2]))
        for z in (-1, 1)
        for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))
    ]
    for face in [(0, 3, 2, 1), (4, 5, 6, 7)] + [
        (i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)
    ]:
        b.grid(
            "Rule",
            lambda u, t: v[face[0]]
            .lerp(v[face[1]], u)
            .lerp(v[face[3]].lerp(v[face[2]], u), t),
            1,
            1,
            mat,
        )


b.bone = "Square"
p = V((0.257, -0.183, 0.958))
q = Q(Z, 0.782) @ Q(Y, -0.177)
line(points[b.bone], p, 0.018, leather)
bar(p - q @ Z * 0.123, (0.026, 0.009, 0.158), q, iron)
bar(p - q @ X * 0.058, (0.081, 0.009, 0.026), q, iron)
for j in range(17):
    a = p + q @ V((0.008, -0.009, -0.041 - 0.013 * j))
    line(a, a + q @ X * (0.018 if j % 4 == 0 else 0.01), 0.0019, hemp)
b.bone = "Mallet"
p = V((0.029, -0.317, 0.831))
line(points[b.bone], p, 0.018, umber)
spin(
    "Mallet",
    p,
    [
        (-0.067, 0),
        (-0.067, 0.039),
        (-0.057, 0.048),
        (0.051, 0.048),
        (0.067, 0.039),
        (0.067, 0),
    ],
    hemp,
    21,
    Q(Y, pi / 2),
)
for s in (-1, 1):
    band("Endgrain", p + s * X * 0.046, 0.049, 0.049, 0.004, leather, Q(Y, pi / 2))
b.bone = "Spine"
profile(
    "Neck",
    V(),
    [
        (1.388, 0.107, 0.101, 0),
        (1.463, 0.081, 0.078, -0.014),
        (1.553, 0.077, 0.074, -0.024),
        (1.607, 0.084, 0.084, -0.026),
    ],
    front,
    lambda u, v: (317 + 8 * sin(6 * u), 96 - 25 * v),
)


def vest(u, v):
    a = tau * u
    w = 0.198 + 0.048 * sin(pi * v * 0.963) - 0.123 * v**9 + 0.006 * sin(15 * a - v * 6)
    return V((w * sin(a), -0.811 * w * cos(a) - 0.006, 1.014 + 0.452 * v))


cloth(
    "Apron bib", vest, 58, 33, front, lambda u, v: (319 + 15 * sin(6 * u), 205 - 62 * v)
)
for s in (-1, 1):

    def waistcoat(u, v):
        a = s * (0.226 + 0.289 * v + 2.957 * (u if s > 0 else 1 - u))
        w = (
            0.213
            + 0.055 * sin(v * pi * 0.899)
            - 0.141 * v**9
            + 0.006 * cos(17 * a + v * 4)
        )
        return V((w * sin(a), -0.82 * w * cos(a), 1.023 + 0.446 * v))

    cloth(
        "Vest",
        waistcoat,
        52,
        31,
        back,
        lambda u, v: (328 + 30 * sin(6 * u), 211 - 87 * v),
    )
    b.tube(
        "Facing",
        lambda t: waistcoat(0 if s > 0 else 1, t),
        lambda t: 0.005,
        leather,
        37,
    )
    for i in range(5):
        spot(waistcoat(0 if s > 0 else 1, 0.092 + 0.153 * i), 0.0077, brass)

    def curve_brace(x, z, orientation):
        v = min(1, max(0, (z - 1.023) / 0.446))
        w = 0.213 + 0.055 * sin(v * pi * 0.899) - 0.141 * v**9
        depth = 0.82 * sqrt(max(0, w * w - x * x)) + 0.014
        return V((x, orientation * depth, z))

    def strap(u, v):
        a = pi * v
        x = s * (0.159 + 0.009 * sin(a)) + 0.046 * (u - 0.5)
        z = 1.291 + 0.152 * sin(a)
        contact = curve_brace(x, z, 1 if v > 0.5 else -1)
        cap = V((x, -0.181 * cos(a), z))
        return contact.lerp(cap, max(0, min(1, (sin(a) - 0.57) / 0.281)))

    def front_strap(u, v):
        return curve_brace(
            s * (0.159 + 0.023 * v) + 0.046 * (u - 0.5), 1.291 - 0.265 * v, -1
        )

    def back_strap(u, v):
        return curve_brace(
            s * (0.159 - 0.336 * v) + 0.046 * (u - 0.5), 1.291 - 0.265 * v, 1
        )

    for f in (strap, front_strap, back_strap):
        cloth("Braces", f, 7, 32, front, lambda u, v: (277 + 7 * u, 92 + 29 * v))
        for edge in (0, 1):
            b.tube("Welt", lambda t: f(edge, t), lambda t: 0.0026, umber, 33)
        for i in range(5):
            spot(f(0.5, 0.117 + i * 0.204), 0.0052, brass)
    band(
        "Adjuster",
        strap(0.5, 0.011) - Y * 0.007,
        0.027,
        0.019,
        0.0042,
        brass,
        Q(X, pi / 2),
    )
    for i in range(3):
        spot(back_strap(0.5, 0.417 + 0.067 * i) + Y * 0.005, 0.007, brass)


def kerchief(u, v):
    a = tau * u
    w = 0.108 + 0.039 * v + 0.014 * sin(pi * v) + 0.007 * cos(a * 9 + v * 4)
    return V(
        (
            w * sin(a),
            -0.011 - (w + 0.031 * v) * cos(a),
            1.534
            - 0.087 * v
            - 0.027 * cos(a) ** 2
            - 0.056 * v * max(0, cos(a)) ** 3
            + 0.011 * sin(a * 4 + v * 4),
        )
    )


cloth(
    "Kerchief",
    kerchief,
    51,
    16,
    front,
    lambda u, v: (331 + 11 * sin(tau * u), 109 + 12 * v),
)
for j in range(3):
    b.tube(
        "Rust neckerchief",
        lambda t: kerchief(t, 0.053 + 0.428 * j),
        lambda t: 0.0068,
        umber if j != 1 else leather,
        53,
    )
for s in (-1, 1):

    def cap(u, v):
        a = pi * (v - 0.5)
        return V(
            (
                s * (0.133 + 0.131 * u + 0.031 * cos(a)),
                0.179 * sin(a),
                1.248 + 0.232 * cos(a) - 0.047 * u + 0.008 * sin(11 * u + 4 * v),
            )
        )

    cloth(
        "Apron shoulder", cap, 18, 27, back, lambda u, v: (280 + 17 * u, 143 + 52 * v)
    )
    for edge in (0, 1):
        b.tube("Edging", lambda t: cap(edge, t), lambda t: 0.0041, leather, 29)
    b.grid(
        "Lined shoulder",
        lambda u, v: cap(0, v).lerp(
            V((s * 0.078, 0.094 * sin(pi * (v - 0.5)), 1.411)), u
        ),
        5,
        26,
        leather,
    )
    for i in range(8):
        spot(cap(0.846, 0.193 + i * 0.081), 0.004, hemp)
b.bone = "Cravat"
globe("Knot", points[b.bone], (0.033, 0.027, 0.032), umber, 15)
for s in (-1, 1):

    def tie(u, v):
        return points["Cravat"] + V(
            (
                s * 0.039 * sin(pi * v) + 0.043 * (u - 0.5),
                -0.066 * v + 0.005 * cos(4 * u + 7 * v),
                -0.123 * v + 0.016 * u * v,
            )
        )

    cloth("Tail", tie, 12, 16, front, lambda u, v: (304 + 7 * u, 106 + 15 * v))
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
        lambda u, v: (237 + 8 * sin(7 * u), 128 + 39 * v),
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
            (0.098, 0.061, 0.058, 0),
            (0.142, 0.047, 0.043, 0),
            (l - 0.05, 0.032, 0.032, 0),
            (l, 0.037, 0.038, 0),
        ],
        front,
        lambda u, v: (202 + 5 * sin(6 * u) - 10 * v, 245 + 17 * v),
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
        lambda u, v: (213 + 12 * cos(6 * u), 218 + 12 * v),
    )
    for edge in (0, 1):
        cloth(
            "Inner fold",
            lambda u, v: cuff(u, edge).lerp(c + q @ Z * (0.062 * edge), v),
            52,
            4,
            front,
            lambda u, v: (207 + 13 * v, 216 + 11 * u),
        )
    b.tube("Inner seam", lambda t: cuff(t, 0.01), lambda t: 0.014, umber, 47)
    b.tube("Linen hem", lambda t: cuff(t, 1), lambda t: 0.007, hemp, 52)
    globe("Wrist", wrist, (0.038, 0.04, 0.039), flesh, 17)
    # Six sandstone sections at each elbow with leather retaining straps.

    b.bone = "Arm" + k
    qa = Z.rotation_difference((a - c).normalized())

    def guard(u, v):
        phi = tau * u
        r = 0.113 + 0.007 * cos(6 * phi) + 0.009 * sin(pi * v)
        return c + qa @ V(
            (r * cos(phi), r * sin(phi), -0.053 + 0.164 * v + 0.009 * cos(3 * phi))
        )

    cloth(
        "Sandstone",
        guard,
        49,
        15,
        front,
        lambda u, v: (209 + 11 * cos(tau * u), 206 - 29 * v),
    )
    for j in range(6):
        b.tube("Seam", lambda t: guard(j / 6, t), lambda t: 0.003, umber, 13)
        for h in (0, 1):
            b.tube("Chip", lambda t: guard((j + t) / 6, h), lambda t: 0.004, chalk, 11)
        for i in range(4):
            spot(
                guard((j + rng.random()) / 6, rng.random()),
                rng.uniform(0.002, 0.005),
                stone,
            )
    for h in (0.126, 0.84):
        b.tube("Strap", lambda t: guard(t, h), lambda t: 0.012, leather, 59)
        for j in range(9):
            spot(guard((j + 0.19) / 9, h), 0.014, brass)
    for end in (0, 1):
        b.grid(
            "Cuff lining",
            lambda u, v: guard(u, end).lerp(c + qa @ Z * (0.114 * end - 0.019), v),
            41,
            3,
            leather,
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
        (folder / "march-source-final/pavo_silt/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 2.576
    return local(1.072 * d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Well lip mason")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Pavo Silt", mesh)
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
    return (a.x * 627 * (1 - v) + (318 + 4 * u) * v, a.y * 627 * (1 - v) + 25 * v)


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
    lambda u, v: (318 + 4 * sin(6 * u), 55 - 13 * v),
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
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (315 + 4 * sin(4 * u), 41 + 5 * v)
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
    mesh.vertices[i].co -= turn @ (Y * (0.0085 if i in (33, 133) else 0.0112))
b.eyes(mesh, gaze=0.532, opening=0.00419)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.184, 0.141, 0.104, 1)
chestnut = material("Chestnut", (0.029, 0.015, 0.009))
copper = material("Copper", (0.072, 0.036, 0.019))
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
salt = material("Salt grey", (0.112, 0.091, 0.079))
for i in range(45):
    a = 1.033 + 4.018 * i / 44
    length = rng.uniform(0.097, 0.192)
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
        h = rng.uniform(0.021, 0.052)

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
            lambda t: 0.0028 * (1 - t * t) + 0.00027,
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
                -(0.031 + 0.012 * cos(a * 3)) * t,
            )
        ),
        lambda t: 0.0028 * (1 - t * t),
        salt if i % 7 == 0 else copper if i % 3 else chestnut,
        13,
    )


# Sun-bleached curls swept back from a broken centre part.
def crown(u, v):
    a = tau * u
    h = v * pi / 2
    r = (0.107 + 0.007 * cos(a * 13 + v * 4) + 0.005 * sin(17 * a - v * 3)) * cos(h)
    return local(
        r * sin(a),
        0.009 - r * cos(a) - 0.018 * cos(a) ** 3 * cos(h),
        0.006 + 0.059 * cos(a) * cos(h) + 0.118 * sin(h),
    )


b.grid("Crown", crown, 61, 19, chestnut)
for s in (-1, 1):
    for j in range(21):

        def curl(t):
            a = -0.076 + 0.073 * cos(j * 4) + s * (3.232 * t + 0.072 * sin(17 * t + j))
            h = (j + 0.46) / 22 + 0.076 * sin(11 * t + j) + 0.04 * cos(23 * t - j)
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
                s * (0.039 + 0.081 * t + 0.008 * cos(13 * t + j)),
                -0.107 + 0.05 * t * t + 0.012 * sin(11 * t + j),
                0.098
                - (0.142 + 0.038 * cos(j * 3)) * t
                + 0.016 * sin(t * 8 + j * 0.216),
            )

        b.tube(
            "Ringlet",
            strand,
            lambda t: 0.0021 * (1 - 0.91 * t),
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
# Broad grasp at the bottom of a forked wooden winder. Each branch
# retains a substantial wrap even when the bob is fully extended.
b.bone = "Fork"
origin = points["Fork"]


def branch(s, t):
    return origin + V(
        (0.05 * t + s * (0.004 + 0.066 * t * t), 0.003 * cos(t * 7), 0.022 + 0.259 * t)
    )


for s in (-1, 1):
    b.tube("Fork", lambda t: branch(s, t), lambda t: 0.014 - 0.004 * t, umber, 27)
    for j in (0, 1):
        b.tube(
            "Wood grain",
            lambda t: branch(s, t) + V((0.004 * j, -0.013 + 0.004 * t, 0)),
            lambda t: 0.0014,
            hemp,
            19,
        )
    for h in (0.769, 0.814):
        band("Lashing", branch(s, h), 0.015, 0.015, 0.0033, flax)
spin(
    "Handle",
    origin,
    [
        (-0.108, 0),
        (-0.107, 0.024),
        (-0.094, 0.026),
        (-0.088, 0.019),
        (0.042, 0.018),
        (0.054, 0.021),
    ],
    umber,
    19,
)
for i in range(14):
    h = 0.353 + 0.029 * i
    a = branch(-1, h)
    c = branch(1, h)

    def coil(t):
        return (a + c) / 2 + V(
            (
                ((c - a).length / 2 + 0.017) * sin(t * tau),
                -0.017 * cos(t * tau),
                0.004 * sin(3 * pi * t + i),
            )
        )

    b.tube("Coiled cord", coil, lambda t: 0.0047, flax if i % 4 else hemp, 22)
b.bone = "Hand.1"
p = origin + V((0.024, 0.036, -0.019))
line(points[b.bone], p, 0.034, flesh)
globe("Palm", p, (0.032, 0.037, 0.053), flesh, 18)
for i in range(4):

    def knuckle(t):
        a = 3.437 * t - 0.214
        return origin + V(
            (
                (0.037 - 0.002 * i) * sin(a),
                (0.039 - 0.003 * i) * cos(a),
                0.017 - 0.021 * i + 0.004 * sin(5 * t) - 0.008 * t,
            )
        )

    b.tube(
        "Grasp",
        knuckle,
        lambda t: 0.0126 * (1 - 0.167 * t + 0.044 * sin(9 * t)),
        flesh,
        18,
    )
    globe("Tip", knuckle(1), (0.009, 0.011, 0.009), flesh, 9)
    spot(knuckle(1) - Y * 0.008, 0.006, hemp)
b.tube(
    "Thumb",
    lambda t: origin
    + V((-0.031 * sin(t * 2.736), 0.032 - 0.073 * t, -0.021 + 0.056 * t)),
    lambda t: 0.016 - 0.004 * t,
    flesh,
    16,
)
globe(
    "Thumb tip", origin + V((-0.013, -0.041, 0.035)), (0.013, 0.012, 0.014), flesh, 13
)
b.bone = "Hand.-1"
p = points["Fingers"]
line(points[b.bone], p, 0.034, flesh)
globe("Palm", p, (0.029, 0.052, 0.058), flesh, 17, Q(X, -0.441))
b.bone = "Fingers"
for i in range(4):
    h = [0.079, 0.094, 0.089, 0.071][i]

    def digit(t):
        return p + V(
            (
                -0.013 * sin(t * pi) + 0.019 * t * t,
                (i - 1.5) * 0.023 - 0.022 + 0.009 * t,
                -0.034 - 0.005 * i - h * t,
            )
        )

    b.tube(
        "Counting finger",
        digit,
        lambda t: 0.012 * (1 - 0.228 * t + 0.061 * sin(14 * t)),
        flesh,
        15,
    )
    globe("Tip", digit(1), (0.009, 0.009, 0.011), flesh, 10)
    spot(digit(1) - X * 0.007, 0.006, hemp)
b.tube(
    "Thumb",
    lambda t: p + V((0.022 * t, -0.044 - 0.021 * sin(t * pi), 0.024 - 0.086 * t)),
    lambda t: 0.015 - 0.003 * t,
    flesh,
    19,
)
# Faceted sandstone bob, ring and two separate strands of measuring line.
b.bone = "Plumb"
p = points[b.bone]
spin(
    "Plumb",
    p,
    [(-0.061, 0), (-0.007, 0.041), (0.006, 0.041), (0.029, 0.019), (0.033, 0)],
    stone,
    9,
)
band("Collar", p, 0.041, 0.041, 0.0046, brass)
band("Eye", p + Z * 0.04, 0.012, 0.016, 0.004, brass, Q(X, pi / 2))
for i in range(18):
    b.bone = f"Twine.{i}"
    p = points[b.bone]
    b.tube("Measuring line", lambda t: p + Z * 0.1 * t, lambda t: 0.0046, flax, 2)
    spot(p, 0.0067, umber if i % 3 == 0 else flax)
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


counts = dict(Idle=106, Move=38, Attack=62, Hit=18, Victory=72, Yield=57)


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])
    rest = sin(p) if name == "Idle" else 0
    test = beat("Idle", 0.052, 0.244, 0.311, 0.532)
    glance = beat("Idle", 0.417, 0.629, 0.741, 0.948)
    step = sin(p) if name == "Move" else 0

    def wind(a, b, c, d):
        return beat("Attack", a / 62, b / 62, c / 62, d / 62)

    feed = wind(0, 9, 13, 20)
    swing = wind(9, 21, 23, 30)
    throw = wind(22, 31, 35, 44)
    reach_out = wind(27, 35, 35, 46)
    pull = wind(36, 46, 49, 57)
    settle = wind(48, 55, 57, 62)
    hit = beat("Hit", 0, 0.142, 0.203, 0.511)
    brace = beat("Hit", 0.132, 0.447, 0.548, 0.992)
    lower = beat("Victory", 0.044, 0.256, 0.329, 0.536)
    raise_up = beat("Victory", 0.278, 0.571, 0.668, 0.844)
    proud = beat("Victory", 0.61, 0.89)
    gasp = beat("Yield", 0.061, 0.163, 0.248, 0.522)
    sink = beat("Yield", 0.148, 0.619)
    rest_hand = beat("Yield", 0.416, 0.931)
    shift = V(
        (
            0.047 * step
            + 0.033 * test
            - 0.041 * glance
            + 0.058 * feed
            + 0.131 * swing
            - 0.106 * throw
            - 0.039 * reach_out
            + 0.077 * pull
            - 0.051 * settle
            - 0.063 * hit
            - 0.079 * lower
            + 0.081 * raise_up
            - 0.053 * proud
            + 0.129 * sink,
            0.017 * test
            - 0.036 * feed
            + 0.084 * swing
            - 0.122 * throw
            - 0.091 * reach_out
            + 0.063 * pull
            + 0.064 * hit
            - 0.109 * lower
            + 0.032 * raise_up
            + 0.071 * gasp
            - 0.105 * rest_hand,
            0.008 * rest
            - 0.031 * step**2
            - 0.058 * test
            - 0.061 * feed
            - 0.082 * swing
            - 0.093 * throw
            - 0.066 * reach_out
            - 0.036 * pull
            - 0.017 * settle
            - 0.074 * hit
            - 0.051 * brace
            - 0.161 * lower
            - 0.036 * raise_up
            - 0.269 * sink,
        )
    )
    key("Root", Q(), shift)
    lean = (
        0.023 * rest
        + 0.194 * test
        - 0.044 * glance
        + 0.084 * step**2
        + 0.139 * feed
        - 0.123 * swing
        + 0.276 * throw
        + 0.087 * reach_out
        - 0.116 * pull
        + 0.067 * settle
        - 0.174 * hit
        + 0.223 * brace
        + 0.329 * lower
        - 0.106 * raise_up
        - 0.081 * proud
        - 0.173 * gasp
        + 0.288 * sink
        + 0.229 * rest_hand
    )
    twist = (
        0.173 * test
        - 0.191 * glance
        - 0.164 * step
        + 0.251 * feed
        + 0.533 * swing
        - 0.526 * throw
        - 0.167 * reach_out
        + 0.361 * pull
        - 0.153 * settle
        + 0.284 * hit
        - 0.196 * brace
        + 0.116 * lower
        - 0.317 * raise_up
        + 0.204 * proud
        + 0.182 * gasp
        - 0.258 * rest_hand
    )
    spine = (
        Q(X, lean)
        @ Q(Z, twist)
        @ Q(
            Y,
            0.054 * step
            + 0.09 * test
            + 0.043 * feed
            + 0.184 * swing
            - 0.138 * throw
            - 0.068 * reach_out
            + 0.113 * pull
            - 0.162 * hit
            - 0.124 * lower
            + 0.111 * raise_up
            + 0.183 * sink,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.083 * test
            - 0.419 * glance
            + 0.137 * step
            - 0.312 * feed
            - 0.609 * swing
            + 0.312 * throw
            + 0.168 * reach_out
            - 0.369 * pull
            + 0.137 * settle
            - 0.26 * hit
            + 0.132 * brace
            - 0.218 * lower
            + 0.472 * raise_up
            - 0.103 * proud
            - 0.317 * gasp
            + 0.138 * rest_hand,
        )
        @ Q(
            X,
            0.036 * rest
            + 0.297 * test
            - 0.131 * glance
            + 0.038 * step
            + 0.231 * feed
            + 0.144 * swing
            - 0.137 * throw
            + 0.114 * reach_out
            + 0.187 * pull
            + 0.139 * settle
            - 0.176 * hit
            + 0.236 * brace
            + 0.228 * lower
            - 0.191 * raise_up
            - 0.113 * proud
            - 0.163 * gasp
            + 0.191 * sink
            + 0.262 * rest_hand,
        )
        @ Q(
            Y,
            -0.168 * test
            + 0.067 * glance
            + 0.131 * feed
            - 0.162 * swing
            + 0.116 * throw
            + 0.115 * pull
            - 0.153 * hit
            + 0.118 * lower
            - 0.138 * proud
            - 0.196 * sink,
        ),
    )
    key(
        "Locks",
        Q(
            X,
            0.058 * rest
            + 0.142 * step
            + 0.162 * test
            - 0.137 * swing
            + 0.267 * throw
            - 0.254 * pull
            + 0.21 * hit
            - 0.169 * raise_up
            + 0.198 * rest_hand,
        ),
    )
    key(
        "Pouch",
        Q(
            X,
            0.17 * step
            - 0.11 * test
            + 0.219 * swing
            - 0.128 * throw
            + 0.13 * pull
            + 0.226 * hit
            - 0.169 * lower
            - 0.276 * sink,
        ),
    )
    key(
        "Mallet",
        Q(
            Y,
            0.071 * rest
            + 0.179 * step
            + 0.137 * test
            + 0.262 * swing
            - 0.384 * throw
            + 0.309 * pull
            - 0.175 * settle
            + 0.327 * hit
            + 0.138 * lower
            - 0.17 * raise_up
            - 0.07 * sink,
        )
        @ Q(X, -0.269 * lower - 0.21 * rest_hand),
    )
    key(
        "Square",
        Q(
            X,
            -0.153 * step
            + 0.086 * feed
            - 0.163 * swing
            + 0.207 * throw
            - 0.147 * pull
            + 0.18 * hit
            - 0.187 * lower
            + 0.139 * raise_up
            - 0.162 * sink,
        ),
    )
    key(
        "Cravat",
        Q(
            Y,
            0.076 * step
            - 0.131 * test
            + 0.147 * swing
            - 0.121 * throw
            + 0.114 * pull
            + 0.14 * hit
            - 0.16 * lower
            + 0.159 * sink,
        ),
    )
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.147 * step)
            + Z * (0.099 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.278 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.189 * step
                + 0.086 * feed
                - 0.191 * throw
                + 0.096 * hit
                - 0.173 * lower
                - 0.166 * sink,
            )
            @ Q(Y, -s * (0.081 * feed + 0.124 * swing + 0.104 * throw + 0.169 * sink)),
            Z * max(0, -shift.z - 0.023),
        )
    fork = origin + V(
        (
            0.02 * rest + 0.061 * step,
            -0.023 * rest - 0.109 * step,
            0.018 * rest - 0.054 * step,
        )
    )
    palm = points["Fingers"] + V(
        (
            0.027 * rest - 0.038 * step,
            -0.021 * rest + 0.161 * step,
            0.017 * rest + 0.061 * step**2,
        )
    )
    for w, o, h in [
        (test, (0.159, -0.499, 1.196), (-0.089, -0.461, 1.122)),
        (glance, (0.481, -0.346, 1.339), (-0.544, -0.262, 0.977)),
        (feed, (0.161, -0.478, 1.238), (-0.053, -0.477, 1.136)),
        (swing, (0.696, -0.198, 1.424), (-0.176, -0.523, 1.123)),
        (throw, (0.079, -0.798, 1.279), (-0.672, -0.179, 1.123)),
        (reach_out, (-0.011, -0.862, 1.176), (-0.614, -0.121, 1.051)),
        (pull, (0.46, -0.46, 1.404), (-0.231, -0.462, 1.171)),
        (settle, (0.246, -0.438, 1.217), (-0.331, -0.412, 1.099)),
        (hit, (0.573, -0.361, 1.439), (-0.623, -0.241, 1.309)),
        (brace, (0.151, -0.419, 1.278), (-0.104, -0.439, 1.248)),
        (lower, (0.343, -0.657, 0.953), (-0.331, -0.59, 0.931)),
        (raise_up, (0.274, -0.438, 1.609), (-0.123, -0.457, 1.097)),
        (proud, (0.516, -0.303, 1.483), (-0.448, -0.141, 0.998)),
        (gasp, (0.556, -0.312, 1.426), (-0.481, -0.319, 1.328)),
        (sink, (0.42, -0.431, 1.027), (-0.481, -0.446, 0.726)),
        (rest_hand, (0.222, -0.562, 0.93), (-0.386, -0.527, 0.48)),
    ]:
        fork = fork.lerp(V(o), w)
        palm = palm.lerp(V(h), w)
    q = (
        Q(
            Z,
            0.113 * rest
            - 0.162 * step
            + 0.312 * test
            + 0.389 * feed
            + 0.517 * swing
            - 0.391 * throw
            + 0.293 * pull
            + 0.276 * hit
            - 0.147 * brace
            - 0.271 * lower
            - 0.123 * raise_up
            + 0.287 * sink,
        )
        @ Q(
            X,
            0.092 * step
            + 0.29 * test
            - 0.169 * glance
            + 0.241 * feed
            - 0.78 * swing
            + 1.147 * throw
            + 0.421 * reach_out
            - 0.373 * pull
            + 0.131 * settle
            - 0.389 * hit
            + 0.113 * brace
            + 0.536 * lower
            - 0.221 * raise_up
            + 0.168 * proud
            - 0.134 * gasp
            + 0.588 * sink
            + 0.264 * rest_hand,
        )
        @ Q(
            Y,
            0.09 * rest
            - 0.297 * test
            + 0.173 * glance
            - 0.459 * feed
            + 0.411 * swing
            - 0.117 * throw
            - 0.216 * reach_out
            + 0.127 * pull
            + 0.317 * hit
            - 0.393 * brace
            - 0.178 * lower
            - 0.147 * raise_up
            + 0.229 * proud
            + 0.134 * gasp
            - 0.323 * sink,
        )
    )
    hand = Q(
        Z,
        -0.299 * step
        + 0.169 * test
        + 0.367 * feed
        + 0.269 * swing
        - 0.516 * throw
        + 0.32 * pull
        - 0.297 * hit
        + 0.173 * raise_up
        - 0.177 * sink,
    ) @ Q(
        Y,
        -1.082 * test
        - 1.396 * feed
        - 0.56 * swing
        + 0.487 * throw
        - 0.876 * pull
        + 0.437 * hit
        - 0.721 * brace
        - 0.687 * lower
        - 0.981 * raise_up
        + 0.312 * sink
        - 0.591 * rest_hand,
    )
    for s, k, mat, target in [(1, ".1", q, fork), (-1, ".-1", hand, palm)]:
        a, c, h = [points[n + k] for n in ("Arm", "Forearm", "Hand")]
        shoulder = points["Spine"] + shift + spine @ (a - points["Spine"])
        offset = mat @ (h - points["Fork" if s == 1 else "Fingers"])
        delta = target + offset - shoulder
        limit = (c - a).length + (h - c).length - 0.008
        if delta.length > limit:
            target -= delta.normalized() * (delta.length - limit)
        local = points["Spine"] + spine.inverted() @ (
            target + offset - points["Spine"] - shift
        )
        reach(
            key,
            ["Arm" + k, "Forearm" + k, "Hand" + k],
            local,
            V((s * 0.796, 0.134, -1)),
            spine.inverted() @ mat,
        )
    key("Fork")
    key(
        "Fingers",
        Q(
            Y,
            -0.214 * rest
            - 0.273 * step
            - 0.614 * test
            - 0.527 * feed
            - 0.214 * swing
            + 0.116 * throw
            - 0.317 * pull
            - 0.36 * brace
            - 0.624 * raise_up
            + 0.189 * rest_hand,
        ),
    )
    # Match the ends to both prongs. Carry both strands over the ring on
    # the bob as it swings clear of the legs. The winding absorbs slack.
    anchor = [fork + q @ (branch(s, 0.802) - origin) for s in (-1, 1)]
    bob = fork + V(
        (
            0.191 + 0.054 * rest + 0.103 * step,
            -0.082 - 0.152 * step,
            -0.424 + 0.031 * rest + 0.032 * step**2,
        )
    )
    for w, o in [
        (test, (0.263, -0.571, 0.733)),
        (feed, (0.177, -0.574, 0.719)),
        (swing, (0.969, -0.076, 1.238)),
        (throw, (0.419, -1.229, 0.818)),
        (reach_out, (0, -1.53, 1.09)),
        (pull, (0.702, -0.417, 0.992)),
        (settle, (0.316, -0.591, 0.813)),
        (lower, (0.413, -0.731, 0.187)),
        (raise_up, (0.377, -0.498, 1.127)),
        (rest_hand, (0.273, -0.571, 0.128)),
    ]:
        bob = bob.lerp(V(o), w)
    rot = Q(
        X,
        0.107 * rest
        + 0.27 * step
        - 0.464 * swing
        + 0.717 * throw
        + 0.413 * reach_out
        - 0.346 * pull
        + 0.142 * hit
        + 0.113 * lower,
    ) @ Q(
        Y,
        0.118 * step
        - 0.613 * swing
        + 0.147 * throw
        - 0.322 * pull
        + 0.118 * hit
        - 0.137 * raise_up,
    )
    key("Plumb", rot, bob - shift - points["Plumb"])
    for n in range(2):
        end = bob + rot @ V((0.008 * (2 * n - 1), 0, 0.047))

        def linepoint(t):
            d = sin(t * pi)
            return anchor[n].lerp(end, t) + V(
                (
                    (2 * n - 1) * (0.056 - 0.039 * reach_out) * d,
                    -0.063 * d * (1 - 0.617 * reach_out),
                    -0.05 * d * (1 - 0.836 * reach_out),
                )
            )

        for j in range(9):
            k = f"Twine.{9*n+j}"
            start = linepoint(j / 9)
            delta = linepoint((j + 1) / 9) - start
            key(k, Z.rotation_difference(delta.normalized()), start - shift - points[k])
            ctrl = rig.pose.bones[k]
            ctrl.scale = V((1, 10 * delta.length, 1))
            ctrl.keyframe_insert("scale", frame=frame)


bake(rig, counts.values(), pose)
