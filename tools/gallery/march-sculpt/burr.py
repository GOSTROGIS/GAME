"""Asha Burr, wayside cobbler of the Graven Road. Reopen her studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Asha Burr"]
# The studio scan fused the belt and arms into the draped chest.
# Retain the rig and recover her asymmetry from the measured facial points.
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj.find_armature() == rig:
        bpy.data.objects.remove(obj, do_unlink=True)

bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for bone in list(bones):
    if bone.name.startswith(
        ("Rear drape", "Thumb.", "Index.", "Middle.", "Ring.", "Little.", "Implement")
    ):
        bones.remove(bone)


def joint(name, pos, parent=None):
    bone = bones.get(name) or bones.new(name)
    bone.head = V(pos)
    bone.tail = bone.head + 0.071 * Z
    bone.parent = bones[parent] if parent else None


pivot = V((0, -0.049, 1.611))
joint("Root", (0, 0, 0.946))
joint("Spine", (0, 0, 0.964), "Root")
joint("Head", (0, -0.021, 1.501), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.139, 0.011, 0.946), "Root")
    joint("Shin" + k, (s * 0.166, -0.089 + 0.062 * s, 0.532), "Thigh" + k)
    joint("Foot" + k, (s * 0.195, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 1.049), "Root")
    joint("Arm" + k, (s * 0.183, -0.009, 1.371), "Spine")
    joint(
        "Forearm" + k,
        (-0.279, -0.14, 1.111) if s < 0 else (0.439, -0.062, 1.194),
        "Arm" + k,
    )
    joint(
        "Hand" + k,
        (-0.351, -0.324, 1.028) if s < 0 else (0.249, -0.182, 1.083),
        "Forearm" + k,
    )
joint("Last", (-0.367, -0.373, 0.985), "Hand.-1")
joint("Ferrule.0", (-0.367, -0.373, 0.005), "Last")
joint("Fingers", (0.213, -0.205, 1.064), "Hand.1")
joint("Braid", (-0.086, 0.028, 1.557), "Head")
joint("Locks", (0.086, -0.096, 1.683), "Head")
joint("Tie", (-0.102, 0.044, 1.651), "Head")
joint("Satchel", (0.206, -0.041, 1.042), "Root")
joint("Tools", (-0.076, -0.193, 1.038), "Root")
turn = Q(Z, 0.236) @ Q(X, -0.096) @ Q(Y, 0.107)
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(177)
front = paint("Wayside cobbler", folder / "march-concepts/asha_burr.webp")
back = paint("Graven Road", folder / "march-back-paintings/asha_burr-rear.webp")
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
flesh = material("Ruddy", (0.201, 0.087, 0.054))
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
        24,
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
        lambda u, v: (316 + s * 57 + 11 * sin(tau * u), 588 - v * 47),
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

linen = material("Calico", (0.379, 0.25, 0.172))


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
            0.079
            + 0.015 * sin(v * 2.39)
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
        32,
        21,
        front,
        lambda u, v: (239 + 9 * sin(6 * u), 553 - 39 * v),
    )
    band("Roll", p + q @ Z * 0.151, 0.086, 0.092, 0.012, umber, q)
    globe("Knee", a, (0.105, 0.11, 0.112), leather)
    b.bone = "Thigh" + k
    hip = points[b.bone]

    def leg(u, v):
        angle = tau * u
        w = (
            0.083
            + 0.013 * sin(pi * v)
            + 0.014 * cos(8 * angle + 3 * v)
            + 0.009 * sin(5 * angle + 14 * v)
        )
        return hip.lerp(a, 1.19 * v - 0.046) + V(
            (w * sin(angle), -w * cos(angle), 0.014 * cos(11 * angle + v * 4))
        )

    cloth(
        "Drying trousers",
        leg,
        28,
        17,
        front,
        lambda u, v: (285 + 16 * sin(u * 6), 439 + 43 * v),
    )
    b.tube("Felled seam", lambda t: leg(s * 0.248, t), lambda t: 0.003, umber, 36)
    b.bone = "Apron" + k

    # Layers of frayed linen flare beneath a split belt.
    def flap(u, v):
        a = s * (0.108 + 0.093 * v + (u if s > 0 else 1 - u) * 3.06 - 0.061 * v)
        w = (
            0.225
            + 0.143 * v
            + 0.013 * cos(18 * a - 4 * v)
            + 0.009 * sin(a * 31 + 3 * v)
        )
        z = 1.069 - v * (
            0.799
            + 0.017 * sin(3 * a)
            + 0.04 * cos(4 * a)
            + 0.008 * sin(25 * a)
            + 0.004 * cos(48 * a)
        )
        return V((w * sin(a), -0.86 * w * cos(a), z))

    obj = cloth(
        "Linen skirt",
        flap,
        37,
        13,
        back,
        lambda u, v: (303 + 29 * sin(u * 8), 306 + 155 * v),
    )
    g = obj.vertex_groups.new(name="Root")
    for vert in obj.data.vertices:
        w = min(1, max(0, (vert.co.z - 0.643) * 2.91))
        g.add([vert.index], w, "REPLACE")
        obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
    for i in range(15):
        p = flap(i / 15, 1)
        line(p, p - Z * rng.uniform(0.007, 0.026), 0.0022, umber)
b.bone = "Root"
for j in range(3):
    band(
        "Belt", Z * (1.033 + 0.017 * j), 0.21, 0.187, 0.021, umber if not j else leather
    )
for s in (-1, 1):
    b.tube(
        "Crossed belt",
        lambda t: V(
            (
                s * 0.211 * sin(pi * (t - 0.5)),
                -0.192 * sin(pi * t),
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
        (1.35, 0.081, 0.074, 0),
        (1.422, 0.067, 0.063, -0.011),
        (1.457, 0.061, 0.059, -0.017),
        (1.492, 0.056, 0.057, -0.023),
        (1.522, 0.058, 0.06, -0.036),
        (1.585, 0.069, 0.074, -0.041),
        (1.611, 0.067, 0.071, -0.033),
    ],
    front,
    lambda u, v: (314 + 6 * sin(6 * u), 97 - 17 * v),
)


def shirt(u, v):
    a = u * tau
    w = (
        0.165
        + 0.044 * sin(pi * v * 0.98)
        - 0.106 * v**8
        + 0.012 * sin(16 * a + 3 * v)
        + 0.007 * sin(27 * a - 8 * v)
    )
    return V((w * sin(a), -0.829 * w * cos(a), 1.001 + 0.451 * v))


cloth(
    "Ruffled shirt",
    shirt,
    49,
    21,
    front,
    lambda u, v: (312 + 11 * sin(tau * u), 168 - 53 * v),
)
for s in (-1, 1):
    b.tube("Trim", lambda t: shirt(0.039 * s, t), lambda t: 0.011, umber, 32)
    for j in range(7):
        spot(shirt(0.039 * s, 0.081 + 0.131 * j), 0.0072, brass)
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Arm" + k
    a = points[b.bone]
    c = points["Forearm" + k]
    q = Z.rotation_difference((c - a).normalized())

    def sleeve(u, v):
        angle = tau * u
        r = (
            0.081
            + 0.023 * sin(v * 2.367)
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
        38,
        17,
        front,
        lambda u, v: (262 + 8 * sin(7 * u), 149 + 33 * v),
    )
    globe("Elbow", c, (0.072, 0.074, 0.076), flesh)
    globe("Shoulder", a, (0.049, 0.051, 0.043), leather)
    b.bone = "Forearm" + k
    wrist = points["Hand" + k]
    q = Z.rotation_difference((wrist - c).normalized())
    l = (wrist - c).length
    profile(
        "Forearm",
        c,
        [
            (-0.051, 0.064, 0.059, 0),
            (0.041, 0.058, 0.057, 0),
            (0.096, 0.046, 0.044, 0),
            (0.121, 0.041, 0.039, 0),
            (l - 0.05, 0.032, 0.032, 0),
            (l, 0.037, 0.038, 0),
        ],
        front,
        lambda u, v: (220 + 22 * v, 235 - 24 * v + 4 * sin(6 * u)),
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
            (r * sin(a), -r * cos(a), -0.061 + 0.147 * v + 0.023 * sin(4 * a + v))
        )

    cloth(
        "Gathered cuff",
        cuff,
        36,
        15,
        front,
        lambda u, v: (245 + 13 * cos(6 * u), 194 + 19 * v),
    )
    for edge in (0, 1):
        cloth(
            "Inner fold",
            lambda u, v: cuff(u, edge).lerp(c + q @ Z * (0.084 * edge), v),
            43,
            3,
            front,
            lambda u, v: (232 + 12 * u, 195 + 18 * v),
        )
    b.tube("Inner seam", lambda t: cuff(t, 0.01), lambda t: 0.014, umber, 47)
    b.tube("Linen hem", lambda t: cuff(t, 1), lambda t: 0.007, linen, 52)
    globe("Wrist", wrist, (0.035, 0.036, 0.036), flesh, 15)
    for i in (-1, 1):
        b.tube(
            "Wrist tendon",
            lambda t: c.lerp(wrist, t) + q @ V((i * 0.012, -0.042 + 0.017 * t, 0)),
            lambda t: 0.0027 * sin(t * pi),
            flesh,
            15,
        )
b.bone = "Spine"
# Madder bodice, pieced flour sacks and the cobbler's leather fall.
red = material("Cochineal", (0.182, 0.022, 0.014))
soot = material("Grime", (0.022, 0.011, 0.008))
for s in (-1, 1):
    b.bone = f"Apron.{s}"
    for j in range(2):

        def layer(u, v):
            a = s * ((u if s > 0 else 1 - u) * 3.16 - 0.027)
            w = (
                0.227
                + 0.172 * v
                + 0.013 * j
                + 0.016 * cos(17 * a - 6 * v)
                + 0.012 * sin(31 * a + 4 * v)
            )
            z = (
                1.039
                - (
                    0.627
                    - 0.129 * j
                    + 0.079 * j * max(0, sin(a))
                    + 0.036 * cos(5 * a + 0.4)
                    + 0.011 * sin(26 * a)
                )
                * v
            )
            return V((w * sin(a), -0.858 * w * cos(a), z))

        obj = cloth(
            "Mended linen",
            layer,
            53,
            17,
            front,
            lambda u, v: (
                (282 + 21 * sin(17 * u), 397 + 51 * v)
                if not j
                else (291 + 28 * sin(13 * u), 317 + 67 * v)
            ),
        )
        g = obj.vertex_groups.new(name="Root")
        for vert in obj.data.vertices:
            w = min(1, max(0, (vert.co.z - 0.552) * 2.31))
            g.add([vert.index], w, "REPLACE")
            obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
        for i in range(27):
            a = layer(i / 27, 1)
            line(
                a,
                a + V((0.009 * sin(i * 4), 0, -rng.uniform(0.011, 0.037))),
                0.0022,
                hemp,
            )
            line(layer(i / 27, 0.971), layer((i + 0.52) / 27, 0.977), 0.0017, linen)
        if j:

            def insert(u, v):
                return layer(0.379 + 0.172 * u, v) + V((s * 0.024, 0, -0.126 * v))

            cloth(
                "Gore",
                insert,
                17,
                19,
                front,
                lambda u, v: (402 + 9 * sin(8 * u), 368 + 72 * v),
            )
            b.tube("Bind", lambda t: insert(0, t), lambda t: 0.0038, red, 27)
    b.bone = f"Arm.{s}"

    def sleeve_cap(u, v):
        a = tau * u
        t = pi * (v - 0.5)
        r = (0.097 + 0.009 * cos(a * 14 + 5 * v)) * cos(t)
        return points[b.bone] + V((r * sin(a), -r * cos(a), 0.089 * sin(t)))

    cloth(
        "Gather",
        sleeve_cap,
        36,
        13,
        front,
        lambda u, v: (402 + 11 * sin(17 * u), 139 - 13 * v),
    )
b.bone = "Spine"


def bodice(u, v):
    a = tau * u
    r = 0.171 + 0.065 * sin(pi * 0.944 * v) - 0.023 * v**7 + 0.009 * sin(13 * a + 5 * v)
    return V(
        (
            r * sin(a),
            -0.879 * r * cos(a),
            1.017 + 0.408 * v - 0.156 * v * max(0, cos(a)) ** 9 - 0.029 * sin(tau * v),
        )
    )


cloth(
    "Red wool",
    bodice,
    76,
    26,
    front,
    lambda u, v: (348 + 9 * sin(tau * u), 183 - 57 * v),
)
for s in (-1, 1):
    if s > 0:
        b.tube("Binding", lambda t: bodice(t, 0.987), lambda t: 0.005, red, 68)
    b.tube("Facing", lambda t: bodice(s * 0.019, t), lambda t: 0.008, leather, 27)
    for j in range(6):
        p = bodice(0.019 * s, 0.081 + 0.147 * j)
        spot(p, 0.007, brass)
        line(p, bodice(-0.019 * s, 0.187 + 0.147 * j), 0.003, hemp)
    for j in range(18):
        line(
            bodice(s * (0.044 + j * 0.021), 0.952),
            bodice(s * (0.054 + j * 0.021), 0.958),
            0.002,
            hemp,
        )
for j in range(3):

    def collar(u, v):
        a = tau * u
        w = 0.079 + 0.022 * j + 0.026 * v + 0.006 * cos(9 * a - 5 * v + j * 2)
        return V(
            (
                w * sin(a),
                -0.023 - w * cos(a),
                1.494 - 0.019 * j - 0.036 * v - 0.029 * cos(a + 0.91 * j),
            )
        )

    cloth(
        "Neckerchief",
        collar,
        57,
        8,
        front,
        lambda u, v: (320 + 18 * cos(11 * u), 102 + 11 * v),
    )
    b.tube("Edge", lambda t: collar(t, 1), lambda t: 0.005, umber, 54)
for s in (-1, 1):

    def strap(u, v):
        return V(
            (
                -0.111 + 0.323 * v + 0.054 * (u - 0.5),
                s * (0.09 + 0.127 * sin(pi * v) + 0.071 * v),
                1.419 - 0.386 * v + 0.053 * (u - 0.5),
            )
        )

    cloth(
        "Sling", strap, 8, 26, back, lambda u, v: (344 + 6 * u - 39 * v, 117 + 87 * v)
    )
    for edge in (0, 1):
        b.tube("Edge", lambda t: strap(edge, t), lambda t: 0.004, leather, 29)
    band(
        "Buckle",
        strap(0.51, 0.523),
        0.032,
        0.022,
        0.004,
        brass,
        Q(Y, 0.887) @ Q(X, pi / 2),
    )
    for j in range(4):
        spot(strap(0.53, 0.281 + 0.067 * j), 0.005, brass)
b.bone = "Forearm.-1"
a = points[b.bone]
z = points["Hand.-1"] - a
q = Z.rotation_difference(z.normalized())
for j in range(5):
    band(
        "Bangle",
        a + z * (0.691 + 0.061 * j),
        0.036 + 0.002 * cos(j),
        0.037,
        0.0047,
        leather if j != 2 else brass,
        q,
    )
b.bone = "Satchel"
p = points[b.bone] + V((0.118, 0.026, -0.206))
q = Q(Z, 1.107) @ Q(Y, 0.147)
profile(
    "Kit",
    p,
    [
        (-0.108, 0, 0, 0),
        (-0.096, 0.107, 0.067, 0),
        (-0.059, 0.127, 0.079, 0),
        (0.071, 0.117, 0.061, 0),
        (0.092, 0.102, 0.052, 0),
        (0.093, 0, 0, 0),
    ],
    front,
    lambda u, v: (411 + 17 * sin(tau * u), 348 - 58 * v),
    28,
    q,
)
for s in (-1, 1):
    line(p + q @ V((s * 0.1, 0, 0.064)), points[b.bone], 0.016, leather)
    line(
        p + q @ V((s * 0.061, -0.071, -0.06)),
        p + q @ V((s * 0.061, -0.071, 0.081)),
        0.008,
        umber,
    )


def lid(u, v):
    return p + q @ V(
        (
            0.226 * (u - 0.5),
            -0.078 * sin(v * 1.596),
            0.101 - 0.137 * v + 0.027 * abs(2 * u - 1),
        )
    )


cloth("Flap", lid, 19, 13, front, lambda u, v: (399 + 23 * u, 282 + 11 * v))
b.tube("Lip", lambda t: lid(t, 1), lambda t: 0.004, leather, 21)
band("Slide", lid(0.525, 0.981), 0.021, 0.016, 0.004, brass, q @ Q(X, pi / 2))
b.bone = "Tools"


def pocket(u, v):
    return V(
        (
            -0.207 + 0.311 * u + 0.037 * v,
            -0.268 - 0.083 * v + 0.059 * (2 * u - 1) ** 2 - 0.015 * sin(pi * u),
            0.883 - 0.134 * v - 0.043 * u,
        )
    )


cloth("Shoe pocket", pocket, 27, 13, front, lambda u, v: (273 + 47 * u, 289 + 21 * v))
for edge in (0, 1):
    b.tube("Pocket hem", lambda t: pocket(t, edge), lambda t: 0.006, leather, 28)
    a = pocket(edge, 0)
    line(a, points[b.bone], 0.013, umber)
    spot(a, 0.009, brass)
for j in range(16):
    line(pocket(j / 16, 0.934), pocket((j + 0.481) / 16, 0.934), 0.0017, linen)
for j in range(4):
    p = pocket(0.143 + 0.244 * j, 0.286) + Y * 0.016
    q = Q(Y, -0.196 + 0.119 * j) @ Q(X, 0.194)

    def tip(z):
        return p + q @ Z * z

    if j == 0:
        spin(
            "Bobbin",
            p,
            [
                (0, 0.021),
                (0.093, 0.021),
                (0.093, 0.031),
                (0.104, 0.031),
                (0.104, 0.011),
                (0.081, 0.011),
            ],
            umber,
            19,
            q,
        )
        for i in range(7):
            band("Waxed thread", tip(0.049 + i * 0.006), 0.026, 0.026, 0.003, hemp, q)
    elif j == 3:
        spin("Hammer haft", p, [(0, 0.012), (0.146, 0.012)], umber, 14, q)
        spin(
            "Heel hammer",
            tip(0.139),
            [
                (-0.051, 0),
                (-0.051, 0.019),
                (-0.042, 0.021),
                (-0.031, 0.013),
                (0, 0.021),
                (0.043, 0.014),
                (0.051, 0.019),
                (0.051, 0),
            ],
            iron,
            17,
            q @ Q(Y, pi / 2),
        )
    else:
        spin(
            "Burnisher",
            p,
            [(0, 0.011), (0.059, 0.016), (0.071, 0.012), (0.129, 0)],
            iron,
            15,
            q,
        )
        band("Trim", tip(0.048), 0.016, 0.016, 0.004, brass, q)
b.bone = "Root"


# A roll with spare punches and burnishers slung across the back.
def roll(u, v):
    a = (u - 0.5) * 1.436
    return V(
        (
            0.309 * sin(a),
            0.273 * cos(a) + 0.071 * v,
            0.913 - 0.211 * v + 0.014 * sin(13 * u),
        )
    )


cloth("Spare roll", roll, 27, 13, back, lambda u, v: (338 + 28 * u, 274 + 41 * v))
for j in (0, 1):
    b.tube("Piping", lambda t: roll(t, j), lambda t: 0.006, leather, 27)
    line(roll(j, 0), V((0.184 * (2 * j - 1), 0.114, 1.033)), 0.013, umber)
for j in range(4):
    a = roll(0.181 + 0.207 * j, 0.197)
    q = Q(Y, 0.113 * (j - 1.5)) @ Q(X, 0.233)
    spin(
        "Spindle",
        a,
        [
            (0, 0.021),
            (0.036, 0.024),
            (0.051, 0.019),
            (0.087, 0.021),
            (0.106, 0.024),
            (0.112, 0),
        ],
        umber if j % 2 else hemp,
        15,
        q,
    )
    band("Cap", a + q @ Z * 0.079, 0.021, 0.021, 0.004, brass, q)
    for side in (-1, 1):
        b.tube(
            "Loop",
            lambda t: roll(0.181 + 0.207 * j + 0.081 * side, t),
            lambda t: 0.006,
            umber,
            9,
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
        (folder / "march-source-final/asha_burr/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 1.953
    return local(1.063 * d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Wayside cobbler")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Asha Burr", mesh)
bpy.context.collection.objects.link(face)
face.parent = rig
face.vertex_groups.new(name="Head").add(list(range(468)), 1, "REPLACE")
face.modifiers.new("Portrait", "ARMATURE").object = rig
for f in mesh.polygons:
    f.use_smooth = True
# The study is a three-quarter view. Continue the painted, visible
# cheek around the far side instead of projecting background onto it.
from mathutils.kdtree import KDTree

coords = [turn.inverted() @ (v - pivot) for v in vs]
tree = KDTree(len(coords))
for j, c in enumerate(coords):
    if c.x < 0.003:
        tree.insert(c, j)
tree.balance()


def texel(i):
    p = coords[i]
    if p.x > 0.004:
        _, j, _ = tree.find(V((-p.x, p.y, p.z)))
        return lm[j]
    return lm[i]


uv(face, lambda i: (texel(i).x, 1 - texel(i).y))
rim = [127, 162, 21, 54, 103, 67, 109, 10, 338, 297, 332, 284, 251, 389, 356]


def temple(u, v):
    a = (u - 0.5) * pi
    p = vs[rim[round(u * 14)]]
    return p.lerp(local(0.088 * sin(a), 0.021, 0.011 + 0.084 * cos(a)), v) + turn @ V(
        (0.005 * sin(a), -0.008, 0.012 * cos(a))
    ) * sin(v * pi)


def brow_color(u, v):
    a = texel(rim[round(14 * u)])
    return (a.x * 627 * (1 - v) + (324 + 4 * u) * v, a.y * 627 * (1 - v) + 26 * v)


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
    lambda u, v: (324 + 4 * sin(6 * u), 49 - 13 * v),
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
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (325 + 4 * sin(4 * u), 43 + 5 * v)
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
    mesh.vertices[i].co -= turn @ (Y * (0.0079 if i in (33, 133) else 0.0094))
b.eyes(mesh, gaze=0.57, opening=0.00413)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.083, 0.062, 0.052, 1)
chestnut = material("Chestnut", (0.015, 0.009, 0.008))
copper = material("Copper", (0.055, 0.031, 0.021))
for s in (-1, 1):
    a, brow, c = [vs[i] for i in ((55, 52, 46) if s < 0 else (285, 282, 276))]

    def arch(t):
        return (
            (1 - t) ** 2 * a
            + 2 * t * (1 - t) * brow
            + t * t * c
            + turn @ V((0, -0.002 - 0.006 * sin(pi * t), 0.002 * sin(pi * t)))
        )

    b.tube("Brow", arch, lambda t: 0.001 + 0.0022 * sin(pi * t), chestnut, 22)
    for i in range(19):
        p = arch(i / 19)
        line(
            p,
            p + turn @ V((0.003 * s, -0.001, 0.0036)),
            0.00073,
            copper if i % 8 == 0 else chestnut,
        )
for s in (-1, 1):
    cheek = vs[123 if s < 0 else 352]
    for j in range(7):
        p = cheek + turn @ V((0.013 * cos(j * 3), -0.001, 0.008 * sin(j * 1.3)))
        spot(p, 0.0016, copper)
    p = local(s * 0.098, -0.009, -0.054)
    band("Ear wire", p, 0.011, 0.021, 0.002, brass, turn @ Q(X, pi / 2))
    globe("Moon bead", p - turn @ Z * 0.024, (0.007, 0.007, 0.009), linen, 12)


def crown(u, v):
    a = tau * u
    h = v * pi * 0.5
    r = (0.101 + 0.004 * cos(15 * a + v * 6) + 0.006 * sin(19 * a - 4 * v)) * cos(h)
    return local(
        r * sin(a),
        0.019 - 1.116 * r * cos(a),
        -0.016 + 0.086 * cos(a) * cos(h) + 0.123 * sin(h),
    )


b.grid("Hair", crown, 62, 22, chestnut)


# Kerchief turns into a knot behind her left ear. A second, thinner
# plait goes around the back of the red waistcoat.
def kerchief(u, v):
    h = v * pi * 0.5
    a = tau * u
    r = (0.122 + 0.006 * cos(13 * a - 6 * v) + 0.007 * sin(12 * a + 4 * v)) * cos(h)
    return local(
        r * sin(a) - 0.02 * v,
        0.025 - 1.075 * r * cos(a),
        0.001 + 0.077 * cos(a + 0.193) * cos(h) + 0.131 * sin(h),
    )


cloth(
    "Madder kerchief",
    kerchief,
    62,
    17,
    back,
    lambda u, v: (314 + 17 * cos(u * 11 + v * 4), 43 - 19 * v),
)
for h in (0, 0.183, 0.293):
    b.tube("Selvage", lambda t: kerchief(t, h), lambda t: 0.0037, red, 57)
for j in range(36):
    a = j * 2.399

    def tuft(t):
        return local(
            0.118 * sin(a) + 0.007 * cos(t * 14 + j),
            0.023 - 0.113 * cos(a) + 0.013 * sin(t * 11 + 0.74 * j),
            0.022 + 0.052 * cos(a) - 0.061 * t + 0.011 * cos(j + 13 * t),
        )

    if cos(a) < 0.87:
        b.tube(
            "Flyaway",
            tuft,
            lambda t: 0.0053 * (1 - 0.813 * t),
            chestnut if j % 3 else copper,
            19,
        )
b.bone = "Tie"
p = local(-0.079, 0.118, -0.016)
globe("Knot", p, (0.041, 0.044, 0.038), red, 17)
for s in (-1, 1):

    def end(u, v):
        return p + V(
            (
                0.067 * (u - 0.5) - 0.08 * v + 0.059 * s * v,
                0.06 * v + 0.014 * cos(11 * u - 3 * v),
                -0.142 * v + 0.062 * s * v * (u - 0.5),
            )
        )

    cloth("Ribbon", end, 16, 11, back, lambda u, v: (308 + 18 * u, 57 + 31 * v))
    for j in range(8):
        a = end(j / 8, 1)
        line(a, a - Z * rng.uniform(0.011, 0.037), 0.0021, red)
b.bone = "Braid"
for side in (-1, 1):

    def path(t):
        if side < 0:
            return V(
                (
                    -0.106 - 0.066 * sin(pi * t * 0.931),
                    0.021 - 0.254 * sin(t * 1.554),
                    1.569 - 0.331 * t,
                )
            )
        return V((-0.059 + 0.051 * t, 0.072 + 0.129 * sin(t * 1.68), 1.578 - 0.349 * t))

    for j in range(6):
        a = j * tau / 3

        def plait(t):
            r = (0.019 + 0.004 * (j // 3)) * (1 - 0.613 * t * t)
            return path(t) + V(
                (
                    r * sin(a + 34 * t),
                    0.73 * r * cos(a + 68 * t),
                    0.003 * cos(25 * t + j),
                )
            )

        b.tube(
            "Plait",
            plait,
            lambda t: (0.014 if j < 3 else 0.004) * (1 - 0.511 * t),
            copper if j > 3 else chestnut,
            59,
        )
    for h in (0.731, 0.914):
        band("Binding", path(h), 0.021, 0.019, 0.005, brass if h < 0.8 else red)
    for j in range(12):
        b.tube(
            "Tail",
            lambda t: path(0.934)
            + V((0.014 * sin(11 * t + j), 0.012 * cos(8 * t + j), -0.084 * t)),
            lambda t: 0.005 * (1 - 0.91 * t),
            chestnut,
            15,
        )
b.bone = "Locks"
for s in (-1, 1):
    for j in range(11):

        def curl(t):
            return local(
                0.089 * s + 0.018 * sin(12 * t + j * 0.341) + 0.038 * s * t,
                -0.061 - 0.014 * sin(17 * t + j * 0.618) + 0.03 * t,
                0.084 - (0.151 + 0.042 * sin(j)) * t + 0.021 * cos(13 * t + 0.813 * j),
            )

        b.tube(
            "Curl",
            curl,
            lambda t: 0.0036 * (1 - 0.873 * t),
            copper if j % 5 == 0 else chestnut,
            23,
        )
    for j in range(13):

        def fringe(t):
            return local(
                0.016 + s * (0.109 - 0.019 * s) * t + 0.012 * sin(11 * t + j * 0.43),
                -0.099 - 0.011 * cos(9 * t + 0.31 * j) + 0.041 * t,
                0.081 - 0.046 * t + 0.011 * sin(9 * t + 0.471 * j),
            )

        b.tube(
            "Parting",
            fringe,
            lambda t: 0.0043 * (1 - 0.731 * t),
            chestnut if j % 5 else copper,
            18,
        )
for s in (-1, 1):
    for i in range(17):

        def wave(t):
            x = 0.037 + s * 0.103 * t - 0.036 * t
            return local(
                x + 0.009 * sin(10 * t + 0.27 * i),
                -0.092 - 0.011 * sin(pi * t) + 0.007 * cos(9 * t + i) + 0.022 * t * t,
                0.081 + 0.015 * sin(8 * t + 0.33 * i) - 0.031 * t - 0.012 * cos(i),
            )

        b.tube(
            "Loose wisps",
            wave,
            lambda t: 0.0047 * (1 - 0.914 * t),
            chestnut if i % 5 else copper,
            21,
        )
for mat in bpy.data.materials:
    if mat.name.startswith("Hazel"):
        mat.diffuse_color = (0.034, 0.017, 0.009, 1)
origin = points["Last"]
b.bone = "Last"
profile(
    "Walking stick",
    origin,
    [
        (-0.947, 0.014, 0.014, 0),
        (-0.829, 0.014, 0.013, -0.004),
        (-0.761, 0.013, 0.015, 0),
        (-0.543, 0.017, 0.016, 0.004),
        (-0.279, 0.018, 0.017, -0.003),
        (-0.111, 0.018, 0.017, 0),
        (-0.104, 0.023, 0.023, 0),
        (-0.053, 0.023, 0.022, 0),
        (-0.024, 0.029, 0.029, 0),
        (0, 0.031, 0.031, 0),
    ],
    front,
    lambda u, v: (190 + 4 * cos(tau * u) + 8 * v, 509 - 172 * v),
    22,
)
for z in (-0.115, -0.082, -0.039):
    band("Bronze ring", origin + Z * z, 0.023, 0.023, 0.004, brass)
b.bone = "Ferrule.0"
spin(
    "Ferrule",
    points[b.bone],
    [(0, 0), (0, 0.012), (0.007, 0.017), (0.049, 0.017), (0.051, 0.015)],
    iron,
    21,
)
b.bone = "Last"


# The heel narrows into an instep and the toe fans out to one side.
def last(u, v):
    a = tau * u
    x, y, z, w, h = [
        (-0.087, 0, 0.014, 0.001, 0.001),
        (-0.081, 0, 0.016, 0.034, 0.034),
        (-0.063, 0, 0.017, 0.039, 0.039),
        (-0.019, 0, 0.013, 0.034, 0.033),
        (0.026, -0.003, 0.009, 0.031, 0.028),
        (0.065, -0.008, 0.004, 0.039, 0.025),
        (0.119, -0.013, 0, 0.046, 0.022),
        (0.153, -0.017, -0.004, 0.034, 0.019),
        (0.169, -0.017, -0.003, 0.001, 0.001),
    ][round(v * 8)]
    return origin + V((x, y + w * sin(a), z - h * cos(a)))


cloth(
    "Hornbeam last",
    last,
    32,
    8,
    front,
    lambda u, v: (185 + 39 * v, 275 + 6 * cos(6 * u) + 9 * v),
)
for i in range(8):
    spot(last(0.459, 0.663 + 0.037 * i), 0.0031, brass)
b.bone = "Hand.-1"
p = origin + V((-0.013, 0.009, 0.065))
line(points[b.bone], p, 0.026, flesh)
globe("Palm", p, (0.046, 0.037, 0.027), flesh, 16)
for j in range(4):

    def wrap(t):
        a = t * 2.927 - 0.167
        return origin + V(
            (-0.043 + 0.019 * j + 0.008 * t, -0.043 * sin(a), 0.014 + 0.043 * cos(a))
        )

    b.tube(
        "Grip",
        wrap,
        lambda t: 0.0103 * (1 - 0.158 * t + 0.063 * sin(16 * t)),
        flesh,
        17,
    )
    line(wrap(0.09), p, 0.008, flesh)
    spot(wrap(1), 0.009, flesh)
    a = wrap(0.673)
    line(a - Y * 0.009, wrap(0.739) - Y * 0.009, 0.0043, linen)


def thumb(t):
    return p + V((0.014 + 0.041 * t, 0.016 + 0.021 * sin(t * pi), -0.061 * t))


b.tube("Thumb", thumb, lambda t: 0.013 - 0.002 * t, flesh, 15)
spot(thumb(1), 0.011, flesh)
b.bone = "Hand.1"
p = points["Fingers"]
line(points[b.bone], p, 0.024, flesh)
globe("Palm", p, (0.037, 0.022, 0.043), flesh)
b.bone = "Fingers"
for i in range(4):

    def rest_finger(t):
        return p + V(
            (
                -0.011 - (0.073 - 0.007 * abs(i - 1)) * t,
                -0.013 - 0.018 * sin(pi * t) + 0.022 * t * t,
                0.018 * (i - 1.5) * (1 + 0.31 * t) + 0.017 * t - 0.027 * t * t,
            )
        )

    b.tube(
        "Resting finger",
        rest_finger,
        lambda t: 0.0095 * (1 - 0.151 * t + 0.079 * sin(13 * t)),
        flesh,
        16,
    )
    line(rest_finger(0.137), p, 0.006, flesh)
    spot(rest_finger(1), 0.0081, flesh)
    line(rest_finger(0.841) - Y * 0.007, rest_finger(0.967) - Y * 0.007, 0.0047, linen)
    if i == 1:
        band("Ring", rest_finger(0.343), 0.01, 0.01, 0.002, brass, Q(Y, pi / 2))
b.tube(
    "Thumb",
    lambda t: p
    + V((0.013 - 0.059 * t, 0.014 + 0.011 * sin(pi * t), 0.023 + 0.037 * t)),
    lambda t: 0.013 - 0.002 * t,
    flesh,
    13,
)
spot(p + V((-0.046, 0.014, 0.06)), 0.011, flesh)
# The skirt folds and tunic include blended weights. Consolidate both
# those and the rigid pieces, preserving vertex group names and UV seams.
bpy.ops.object.select_all(action="DESELECT")
for obj in bpy.context.scene.objects:
    if obj.type == "MESH" and obj.find_armature() == rig:
        obj.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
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


def arm(key, shift, spine, s, mat, target, mount):
    k = f".{s}"
    a, c, h = [points[n + k] for n in ("Arm", "Forearm", "Hand")]
    shoulder = points["Spine"] + shift + spine @ (a - points["Spine"])
    offset = mat @ (h - points[mount])
    delta = target + offset - shoulder
    limit = (c - a).length + (h - c).length - 0.006
    if delta.length > limit:
        target -= delta.normalized() * (delta.length - limit)
    local = points["Spine"] + spine.inverted() @ (
        target + offset - points["Spine"] - shift
    )
    reach(
        key,
        ["Arm" + k, "Forearm" + k, "Hand" + k],
        local,
        V((s * 0.829, 0.092, -1)),
        spine.inverted() @ mat,
    )


def rotate(a, b, c):
    return Q(X, a) @ Q(Y, b) @ Q(Z, c)


# Each beat states body weight, spine and head angles, then the two
# hand destinations with their rotations. Overlap beats on the recovery.
def direction(phrase, shift, torso, look, carry, grip, gesture, wrist):
    values = [shift, torso, look, carry, grip, gesture, wrist]
    for weight, *pose in phrase:
        if weight:
            for k, target in enumerate(pose):
                values[k] = values[k].lerp(V(target), weight)
    return values


counts = dict(Idle=92, Move=36, Attack=56, Hit=18, Victory=76, Yield=56)


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])
    rest = sin(p) if name == "Idle" else 0
    step = sin(p) if name == "Move" else 0

    def wind(a, b, c, d):
        return beat("Attack", a / 56, b / 56, c / 56, d / 56)

    assess = beat("Idle", 0.029, 0.214, 0.336, 0.509)
    offer = beat("Idle", 0.351, 0.563, 0.689, 0.976)
    tap = wind(0, 7, 9, 15)
    sweep = wind(7, 15, 16, 22)
    draw = wind(15, 22, 24, 29)
    extend = wind(23, 30, 31, 36)
    turn_back = wind(31, 37, 39, 45)
    plant = wind(39, 46, 48, 56)
    hit = beat("Hit", 0, 0.167, 0.232, 0.536)
    brace = beat("Hit", 0.162, 0.418, 0.527, 0.987)
    check = beat("Victory", 0.014, 0.211, 0.243, 0.421)
    polish = beat("Victory", 0.214, 0.39, 0.481, 0.63)
    present = beat("Victory", 0.441, 0.607, 0.688, 0.874)
    proud = beat("Victory", 0.69, 0.968)
    shock = beat("Yield", 0.011, 0.138, 0.207, 0.479)
    sink = beat("Yield", 0.16, 0.541)
    bend = beat("Yield", 0.454, 0.954)
    # Lift the ferrule out across her left side and bring the
    # narrow end around first. The open hand counterbalances the last.
    phrase = [
        (
            assess,
            (-0.075, -0.041, -0.069),
            (0.167, -0.121, -0.157),
            (0.292, 0.171, -0.389),
            (-0.367, -0.373, 0.985),
            (0, 0, -0.142),
            (0.217, -0.226, 1.016),
            (0.046, -0.091, 0.139),
        ),
        (
            offer,
            (0.062, -0.061, -0.068),
            (0.149, 0.104, -0.221),
            (0.133, -0.141, 0.19),
            (-0.367, -0.373, 0.985),
            (0, 0, 0.214),
            (0.179, -0.577, 1.097),
            (0.213, -0.319, 1.071),
        ),
        (
            tap,
            (-0.113, -0.119, -0.169),
            (0.32, -0.142, -0.279),
            (-0.047, 0.148, -0.109),
            (-0.367, -0.373, 0.985),
            (0, 0, -0.36),
            (0.173, -0.411, 0.961),
            (0.158, -0.424, 0.357),
        ),
        (
            sweep,
            (-0.161, 0.034, -0.08),
            (-0.119, -0.21, -0.41),
            (0.123, -0.198, 0.347),
            (-0.615, -0.277, 1.244),
            (-0.411, 0.86, -0.523),
            (0.112, -0.456, 1.358),
            (0.27, 0.476, 0.173),
        ),
        (
            draw,
            (-0.061, 0.063, -0.127),
            (-0.174, -0.111, -0.512),
            (0.036, 0.146, 0.112),
            (-0.611, -0.237, 1.519),
            (-1.566, 0.621, -0.573),
            (0.097, -0.473, 1.449),
            (0.497, 0.233, 0.583),
        ),
        (
            extend,
            (0.136, -0.171, -0.167),
            (0.267, 0.173, 0.491),
            (-0.111, -0.168, -0.569),
            (0, -0.7, 1.04),
            (-pi / 2, 0, 0.027),
            (0.694, -0.036, 1.263),
            (0.114, -0.563, 2.04),
        ),
        (
            turn_back,
            (0.091, -0.064, -0.117),
            (0.134, 0.146, 0.316),
            (0.138, 0.182, -0.487),
            (0.04, -0.621, 1.159),
            (-1.108, -0.561, 0.264),
            (0.473, -0.32, 1.073),
            (0.081, -0.316, 0.922),
        ),
        (
            plant,
            (-0.062, -0.016, -0.056),
            (0.144, -0.088, -0.136),
            (0.193, -0.114, -0.263),
            (-0.436, -0.442, 1.056),
            (-0.191, 0.164, -0.057),
            (0.201, -0.213, 1.021),
            (0.061, 0.119, 0.114),
        ),
        (
            hit,
            (-0.093, 0.098, -0.067),
            (-0.268, -0.206, -0.329),
            (-0.246, 0.132, 0.347),
            (-0.634, -0.149, 1.158),
            (-0.318, 0.543, -0.523),
            (0.476, -0.261, 1.373),
            (0.315, 0.543, 0.917),
        ),
        (
            brace,
            (0.068, -0.081, -0.139),
            (0.234, 0.151, 0.218),
            (0.143, -0.207, -0.449),
            (-0.211, -0.547, 1.084),
            (-0.319, -0.176, 0.279),
            (0.042, -0.369, 1.116),
            (0.151, 0.359, -0.114),
        ),
        (
            check,
            (-0.083, -0.093, -0.117),
            (0.261, -0.118, -0.319),
            (0.297, 0.247, -0.18),
            (-0.227, -0.463, 1.148),
            (-0.239, 0.264, -0.213),
            (-0.063, -0.427, 1.211),
            (0.214, 0.117, 0.133),
        ),
        (
            polish,
            (0.046, -0.054, -0.081),
            (0.196, 0.113, 0.081),
            (0.181, -0.184, -0.324),
            (-0.149, -0.482, 1.218),
            (-0.347, 0.228, -0.049),
            (0.024, -0.51, 1.297),
            (0.346, -0.083, 0.243),
        ),
        (
            present,
            (0.053, 0.029, -0.036),
            (-0.143, 0.082, 0.244),
            (-0.142, 0.091, -0.273),
            (-0.027, -0.587, 1.579),
            (-0.236, 0.329, 0.636),
            (0.163, -0.591, 1.498),
            (0.093, 0.324, 0.271),
        ),
        (
            proud,
            (0.071, 0.013, -0.031),
            (-0.093, 0.123, -0.198),
            (-0.066, -0.113, 0.162),
            (-0.367, -0.373, 0.985),
            (0, 0, 0.103),
            (0.269, -0.193, 1.052),
            (0.089, 0.114, 0.293),
        ),
        (
            shock,
            (0.101, 0.083, -0.086),
            (-0.233, 0.176, 0.319),
            (-0.216, -0.157, -0.51),
            (-0.176, -0.51, 1.118),
            (-0.361, -0.141, 0.246),
            (0.613, -0.194, 1.297),
            (0.146, -0.417, 1.621),
        ),
        (
            sink,
            (-0.121, -0.107, -0.226),
            (0.241, -0.176, -0.263),
            (0.269, 0.17, -0.163),
            (-0.274, -0.478, 0.985),
            (0, 0, -0.189),
            (-0.056, -0.439, 1.047),
            (0.128, 0.346, 0.217),
        ),
        (
            bend,
            (-0.127, -0.167, -0.346),
            (0.667, -0.162, -0.188),
            (0.218, 0.173, -0.141),
            (-0.283, -0.723, 0.985),
            (0, 0, -0.131),
            (-0.113, -0.708, 1.041),
            (0.233, 0.141, 0.095),
        ),
    ]
    stride = max(0, -cos(p)) ** 2 if name == "Move" else 0
    shift, tilt, look, last, angles, palm, wrist = direction(
        phrase,
        V((0.051 * step, 0, 0.007 * rest - 0.026 * step**2)),
        V((0.021 * rest + 0.079 * step**2, 0.063 * step, 0.144 * step)),
        V((0.053 * rest + 0.042 * step, 0.061 * rest, -0.151 * step)),
        origin + V((0.017 * step, -0.079 * step, 0.078 * stride)),
        V((-0.048 * step, 0.018 * step, 0.08 * rest + 0.132 * step)),
        points["Fingers"]
        + V((0.017 * rest, 0.091 * step, 0.016 * rest + 0.071 * step**2)),
        V((0.114 * step, 0.092 * rest, 0.223 * step)),
    )
    key("Root", Q(), shift)
    spine = rotate(*tilt)
    key("Spine", spine)
    key("Head", rotate(*look))
    lag = (
        0.128 * step
        - 0.131 * assess
        + 0.113 * offer
        - 0.162 * tap
        + 0.219 * sweep
        + 0.184 * draw
        - 0.361 * extend
        + 0.217 * turn_back
        - 0.163 * plant
        + 0.239 * hit
        - 0.149 * brace
        - 0.123 * check
        + 0.122 * polish
        + 0.193 * present
        - 0.116 * proud
        + 0.276 * shock
        - 0.172 * sink
        - 0.223 * bend
    )
    key(
        "Braid",
        Q(Y, 0.068 * rest - 0.841 * lag)
        @ Q(X, -0.217 * step - 0.226 * extend - 0.176 * brace - 0.069 * bend),
    )
    key("Locks", Q(X, 0.067 * rest - 0.917 * lag))
    key("Tie", Q(X, 0.097 * rest + 1.011 * lag) @ Q(Y, 0.117 * step))
    key("Satchel", Q(X, -0.224 * step + 0.773 * lag))
    key("Tools", Q(X, 0.107 * step + 0.726 * lag - 0.369 * bend) @ Q(Y, 0.711 * lag))
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.139 * step)
            + Z * (0.09 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.317 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.179 * step
                - 0.146 * tap
                - 0.176 * extend
                - 0.159 * brace
                - 0.189 * bend,
            )
            @ Q(Y, -s * (0.081 * draw + 0.136 * extend + 0.138 * sink)),
            Z * max(0, -shift.z - 0.032) * 0.911,
        )
    q = rotate(*angles)
    # Pivot on the bronze ferrule during both the approach and surrender.
    delta = q @ Z * 0.98
    last.z = max(last.z, delta.z + 0.005 + 0.017 * sqrt(delta.x**2 + delta.y**2))
    arm(key, shift, spine, -1, q, last, "Last")
    arm(key, shift, spine, 1, rotate(*wrist), palm, "Fingers")
    key("Last")
    key("Ferrule.0")
    key(
        "Fingers",
        Q(
            Z,
            0.126 * rest
            + 0.214 * step
            - 0.179 * assess
            + 0.341 * offer
            - 0.384 * draw
            + 0.239 * extend
            - 0.167 * turn_back
            + 0.418 * hit
            - 0.177 * check
            + 0.331 * present
            - 0.296 * bend,
        ),
    )


bake(rig, counts.values(), pose)
