"""Tomis Reef, kelp paper maker on the Veil Coast. Reopen his studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Tomis Reef"]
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


pivot = V((0, -0.049, 1.653))
joint("Root", (0, 0, 0.946))
joint("Spine", (0, 0, 0.964), "Root")
joint("Head", (0, -0.021, 1.537), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.139, 0.011, 0.946), "Root")
    joint("Shin" + k, (s * 0.166, -0.089 + 0.062 * s, 0.532), "Thigh" + k)
    joint("Foot" + k, (s * 0.195, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 1.049), "Root")
    joint("Arm" + k, (s * 0.231, 0.008, 1.42), "Spine")
    joint(
        "Forearm" + k,
        (-0.398, -0.053, 1.131) if s < 0 else (0.393, -0.22, 1.187),
        "Arm" + k,
    )
    joint(
        "Hand" + k,
        (-0.278, -0.206, 1.013) if s < 0 else (0.447, -0.246, 0.916),
        "Forearm" + k,
    )
joint("Screen", (0.362, -0.201, 1.046), "Hand.1")
joint("Locks", (-0.01, -0.082, 1.73), "Head")
joint("Fingers", (-0.235, -0.255, 0.984), "Hand.-1")
joint("Kelp", (-0.134, -0.145, 1.044), "Root")
joint("Fronds", (-0.24, -0.158, 0.731), "Kelp")
joint("Wake", (-0.116, 0.145, 1.046), "Root")
joint("Tangle", (0.176, 0.012, 1.409), "Spine")
turn = Q(Z, 0.337) @ Q(X, -0.132) @ Q(Y, 0.046)
for i in range(6):
    joint(f"Slip.{i}", (0, 0, 1.02), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(811)
front = paint("Cloudbank", folder / "march-concepts/tomis_reef.webp")
back = paint("A shore of paper", folder / "march-back-paintings/tomis_reef-rear.webp")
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
        lambda u, v: (310 + s * 69 + 11 * sin(tau * u), 588 - v * 47),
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

weed = material("Kelp green", (0.151, 0.092, 0.014))
linen = material("Calico", (0.379, 0.25, 0.172))
dew = material("Rain", (0.664, 0.696, 0.636))
dew.roughness = 0.131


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
        39,
        27,
        front,
        lambda u, v: (256 + 14 * sin(6 * u), 560 - 62 * v),
    )
    band("Roll", p + q @ Z * 0.151, 0.086, 0.092, 0.012, umber, q)
    globe("Knee", a, (0.105, 0.11, 0.112), leather)
    b.bone = "Thigh" + k
    hip = points[b.bone]

    def leg(u, v):
        angle = tau * u
        w = (
            0.093
            + 0.016 * sin(pi * v)
            + 0.014 * cos(8 * angle + 3 * v)
            + 0.009 * sin(5 * angle + 14 * v)
        )
        return hip.lerp(a, 1.19 * v - 0.046) + V(
            (w * sin(angle), -w * cos(angle), 0.014 * cos(11 * angle + v * 4))
        )

    cloth(
        "Drying trousers",
        leg,
        36,
        23,
        front,
        lambda u, v: (365 + 21 * sin(u * 6), 444 + 37 * v),
    )
    b.tube("Felled seam", lambda t: leg(s * 0.248, t), lambda t: 0.003, umber, 36)
    b.bone = "Apron" + k
    # Layers of frayed linen flare beneath a split belt.
    for j in range(3):

        def flap(u, v):
            a = s * (0.021 + 0.119 * j + (u if s > 0 else 1 - u) * 3.237 - 0.213 * v)
            w = (
                0.204
                + 0.102 * v
                + 0.012 * j
                + 0.013 * cos(18 * a - 4 * v)
                + 0.009 * sin(a * 31 + 3 * v)
            )
            z = 1.069 - v * (
                0.617
                - 0.128 * j
                + 0.021 * sin(3 * a + 2 * j)
                + 0.023 * cos(5 * a)
                + 0.008 * sin(25 * a)
                + 0.004 * cos(48 * a)
            )
            return V((w * sin(a), -0.86 * w * cos(a), z))

        obj = cloth(
            "Linen skirt",
            flap,
            44,
            17,
            back if j != 1 else front,
            lambda u, v: [
                (267 + 38 * sin(5 * u), 394 + 95 * v),
                (364 + 18 * sin(7 * u), 378 + 45 * v),
                (271 + 42 * sin(7 * u), 254 + 119 * v),
            ][j],
        )
        g = obj.vertex_groups.new(name="Root")
        for vert in obj.data.vertices:
            w = min(1, max(0, (vert.co.z - 0.643) * 2.91))
            g.add([vert.index], w, "REPLACE")
            obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
        for i in range(15):
            p = flap(i / 15, 1)
            line(
                p, p - Z * rng.uniform(0.007, 0.026), 0.0022, linen if j == 1 else umber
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
        (1.422, 0.109, 0.096, -0.008),
        (1.457, 0.093, 0.091, -0.012),
        (1.501, 0.079, 0.083, -0.023),
        (1.549, 0.083, 0.084, -0.036),
        (1.573, 0.088, 0.083, -0.041),
        (1.607, 0.087, 0.081, -0.033),
    ],
    front,
    lambda u, v: (304 + 8 * sin(6 * u), 99 - 34 * v),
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
    return V((w * sin(a), -0.829 * w * cos(a), 1.001 + 0.491 * v))


cloth(
    "Ruffled shirt",
    shirt,
    57,
    29,
    front,
    lambda u, v: (254 + 9 * sin(tau * u), 196 - 59 * v),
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
        42,
        22,
        front,
        lambda u, v: (257 + 11 * sin(7 * u), 131 + 68 * v),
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
            (0.041, 0.058, 0.057, 0),
            (0.096, 0.046, 0.044, 0),
            (0.121, 0.041, 0.039, 0),
            (l - 0.05, 0.032, 0.032, 0),
            (l, 0.037, 0.038, 0),
        ],
        front,
        lambda u, v: (435 + 6 * sin(6 * u), 205 + 73 * v),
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
        42,
        18,
        front,
        lambda u, v: (230 + 11 * cos(6 * u), 182 + 29 * v),
    )
    for edge in (0, 1):
        cloth(
            "Inner fold",
            lambda u, v: cuff(u, edge).lerp(c + q @ Z * (0.062 * edge), v),
            52,
            4,
            front,
            lambda u, v: (224 + 18 * u, 192 + 17 * v),
        )
    b.tube("Inner seam", lambda t: cuff(t, 0.01), lambda t: 0.014, umber, 47)
    b.tube("Linen hem", lambda t: cuff(t, 1), lambda t: 0.007, linen, 52)
    globe("Wrist", wrist, (0.035, 0.036, 0.036), flesh, 15)
    for i in (-1, 1):
        b.tube(
            "Wrist tendon",
            lambda t: c.lerp(wrist, t) + q @ V((i * 0.012, -0.046 + 0.013 * t, 0)),
            lambda t: 0.0038 * sin(t * pi),
            flesh,
            15,
        )
# Narrow laced collar and broad strap over the free shoulder.
b.bone = "Spine"


def collar(u, v):
    a = tau * u
    return V(
        (
            (0.084 + 0.101 * v) * sin(a),
            -0.019 - (0.109 + 0.073 * v) * cos(a),
            1.509
            + 0.007 * sin(9 * a + 5 * v)
            - v * (0.058 + 0.124 * max(0, cos(a)) ** 6),
        )
    )


cloth(
    "Collar", collar, 53, 12, front, lambda u, v: (256 + 8 * cos(u * 6), 139 + 45 * v)
)
b.tube("Open edge", lambda t: collar(t, 1), lambda t: 0.007, hemp, 54)


def strap(u, v):
    a = pi * v
    return V(
        (
            -0.136 + 0.052 * (u - 0.5) + 0.048 * cos(2 * a),
            -0.199 * cos(a),
            1.052 + 0.432 * sin(a),
        )
    )


b.grid("Harness", strap, 4, 44, leather)
for u in (0, 1):
    b.tube("Stitch", lambda t: strap(u, t), lambda t: 0.0026, umber, 46)
for v in (0.207, 0.833):
    band("Buckle", strap(0.5, v), 0.031, 0.027, 0.0048, brass, Q(X, pi * 0.5 - pi * v))
# A cord plaited into the waist with kelp blades doubled back around it.
b.bone = "Root"
for j in range(3):

    def rope(t):
        a = tau * t
        c = 27 * a + j * tau / 3
        return V(
            (
                (0.239 + 0.011 * cos(c)) * sin(a),
                -(0.218 + 0.011 * cos(c)) * cos(a),
                1.032 + 0.013 * sin(c) + 0.021 * sin(3 * a),
            )
        )

    b.tube("Bound cord", rope, lambda t: 0.0085, hemp if j == 0 else umber, 118)


bladder = material("Wrack • amber air sacs", (0.21, 0.098, 0.019))
bladder.roughness = 0.325


def kelp(section, n, wide, seed, hanging=False):
    # Damp wrack twists about a stout midrib. Cuts on one margin pull
    # the blade in without also pinching its opposite edge.
    tide = Random(501 + seed)
    losses = [
        (
            tide.uniform(0.22, 0.99),
            tide.uniform(0.011, 0.034),
            tide.uniform(0.22, 0.75),
            tide.choice((-1, 1)),
        )
        for _ in range(10)
    ]

    def strip(u, v):
        k = u - 0.5
        wobble = 0.011 * sin(36 * v + seed + 5 * u) + 0.005 * cos(69 * v - seed + 7 * u)
        w = wide * (1 - 0.91 * v**7) * (0.931 + 0.126 * sin(32 * v + seed))
        if hanging:
            torn = max(
                (
                    amount * max(0, 1 - abs(v - start) / span)
                    for start, span, amount, side in losses
                    if k * side > 0
                ),
                default=0,
            )
            w *= (1 - torn) * (1 - 0.32 * v + 0.171 * sin(42 * v + 11 * u + seed))
            angle = 0.88 * sin(11 * v + seed * 3) * v + 0.42 * cos(22 * v + seed)
        else:
            angle = 0
        x = w * k
        y = 0.103 * k * k + 0.011 * sin(v * 9 + seed) * k + wobble
        return section(v) + V(
            (
                cos(angle) * x - sin(angle) * y,
                sin(angle) * x + cos(angle) * y,
                0.014 * sin(21 * v + 7 * u + seed),
            )
        )

    obj = cloth(
        "Dried wrack",
        strip,
        8,
        n,
        front,
        lambda u, v: (313 + 12 * u + 4 * sin(7 * v + seed) - 42 * v, 274 + 117 * v),
    )
    b.tube(
        "Midrib", lambda t: strip(0.49, t), lambda t: 0.0029 * (1 - 0.723 * t), weed, n
    )
    for j in range(6):
        p = strip(rng.uniform(0.119, 0.891), rng.uniform(0.013, 0.923))
        spot(p, rng.uniform(0.0021, 0.0046), dew)
    if hanging:
        for v in (tide.uniform(0.25, 0.39), tide.uniform(0.54, 0.8)):
            for u in (0.365, 0.635):
                p = strip(u, v)
                globe("Air sac", p, (0.005, 0.006, 0.012), bladder, 8)
                spot(p + V((0, -0.005, 0.004)), 0.0018, dew)
    return obj


b.bone = "Tangle"
for j in range(5):

    def crossing(t):
        a = pi * t
        return V(
            (
                -0.104 + 0.295 * sin(a) ** 2 + 0.034 * (j - 2) + 0.022 * sin(8 * a + j),
                -(0.223 + 0.009 * j) * cos(a) + 0.009 * cos(4 * a + j),
                1.024 + (0.466 + 0.004 * j) * sin(a),
            )
        )

    kelp(crossing, 56, 0.119, j)
for j in range(9):
    b.bone = "Kelp" if j < 5 else "Wake"
    length = 0.537 + 0.327 * rng.random()
    h = -1 if j < 5 else 1

    # Use separate fall, lateral curl and exposed length for each leaf.
    # Keep the long wet ends on the outside of the boot.
    fall = (0.812, 0.714, 0.658, 0.549, 0.432, 0.631, 0.709, 0.535, 0.484)[j] + 0.13 * (
        length - 0.696
    )
    spread = (0.213, 0.158, 0.101, 0.076, 0.065, 0.19, 0.141, 0.092, 0.059)[j]

    def tail(t):
        return V(
            (
                -0.11
                - spread * t
                - 0.072 * sin(2.62 * t)
                + 0.047 * ((j % 5) - 2)
                + (0.013 + 0.019 * t) * sin(12 * t + j * 2.7)
                + 0.043 * t * t * sin(7 * t + j),
                h
                * (
                    0.228
                    - 0.091 * max(0, 1 - t / 0.182) ** 2
                    + 0.072 * t
                    + 0.049 * sin(7 * t + j)
                    + 0.011 * (j % 5)
                    + 0.047 * t * sin(10 * t + 2.4 * j)
                ),
                1.076 - fall * t + 0.013 * sin(8 * t + 2 * j) * t,
            )
        )

    first = set(bpy.context.scene.objects)
    obj = kelp(tail, 68, 0.107, j, hanging=True)
    if j < 5:
        # Flex the lower half behind the leading leg; use the same weights
        # for the rib and glints born on this blade.
        for part in set(bpy.context.scene.objects) - first:
            if (
                part.type != "MESH"
                or part.vertex_groups.get("Kelp") is None
                or part.vertex_groups.get("Fronds") is not None
            ):
                continue
            g = part.vertex_groups.new(name="Fronds")
            for v in part.data.vertices:
                w = min(1, max(0, (0.859 - v.co.z) * 3.048))
                g.add([v.index], w, "REPLACE")
                part.vertex_groups["Kelp"].add([v.index], 1 - w, "REPLACE")
# Raised clavicle, neck cords and the worn notch in his rolled neckband.
b.bone = "Spine"
for s in (-1, 1):
    b.tube(
        "Neck cord",
        lambda t: V(
            (s * (0.025 + 0.043 * t), -0.097 + 0.039 * t * t, 1.452 + 0.106 * t)
        ),
        lambda t: 0.009 * sin(pi * t),
        flesh,
        17,
    )

    def roll(t):
        a = s * (0.139 + t * 3.003)
        return collar(a / tau, 0.193)

    b.tube("Rolled edge", roll, lambda t: 0.0075 + 0.0012 * cos(33 * t), hemp, 37)
    for j in range(3):
        spot(roll(0.067 + 0.025 * j), 0.005, brass)
b.bone = "Head"
with bpy.data.libraries.load(str(folder / "alma_tern.blend")) as (src, dst):
    dst.objects = ["Measured portrait facial musculature"]
template = dst.objects[0]
faces = [tuple(f.vertices) for f in template.data.polygons if max(f.vertices) < 468]
bpy.data.objects.remove(template, do_unlink=True)
lm = [
    V(p)
    for p in json.loads(
        (folder / "march-source-final/tomis_reef/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 2.293
    return local(1.048 * d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Kelp paper maker")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Tomis Reef", mesh)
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
    return (a.x * 627 * (1 - v) + (310 + 4 * u) * v, a.y * 627 * (1 - v) + 25 * v)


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
    lambda u, v: (310 + 4 * sin(6 * u), 55 - 13 * v),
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
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (311 + 4 * sin(4 * u), 41 + 5 * v)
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
    p = local(0.088 * s, -0.004, -0.019)
    globe("Ear", p, (0.017, 0.023, 0.032), flesh, 19, turn)
    globe(
        "Concha",
        p + turn @ V((0.012 * s, -0.007, 0)),
        (0.006, 0.011, 0.018),
        lip,
        17,
        turn,
    )

    def helix_arc(t):
        a = -0.69 + 4.71 * t
        return p + turn @ V(
            (
                s * (0.009 + 0.007 * sin(pi * t)),
                0.019 * cos(a) - 0.004,
                0.026 * sin(a) + 0.002,
            )
        )

    b.tube("Helix", helix_arc, lambda t: 0.001 + 0.0036 * sin(pi * t), flesh, 22)
    b.tube(
        "Antihelix",
        lambda t: p + turn @ V((s * 0.017, 0.004 * cos(t * pi), -0.013 + 0.03 * t)),
        lambda t: 0.0027 * sin(pi * t),
        flesh,
        12,
    )
# A determined high chin, subtle squint and the ringlets escaping from
# the forehead. Round the upper lid to follow each measured orbit.
for i in (33, 133, 263, 362):
    mesh.vertices[i].co -= turn @ (Y * (0.0093 if i in (33, 133) else 0.0133))
b.eyes(mesh, gaze=0.568, opening=0.00516)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.184, 0.141, 0.104, 1)
chestnut = material("Chestnut", (0.018, 0.012, 0.008))
copper = material("Copper", (0.054, 0.033, 0.019))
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
    a = 1.171 + 3.875 * i / 44
    length = rng.uniform(0.122, 0.213)
    r = rng.uniform(0.095, 0.111)

    def curl(t):
        k = a + 0.16 * cos(22 * t + i) + 0.108 * sin(9 * t + 0.671 * i)
        return local(
            (r + 0.012 * sin(19 * t + i)) * sin(k),
            -r * cos(k) + 0.039 * t,
            0.079 - length * t + 0.011 * sin(17 * t + i),
        )

    b.tube(
        "Tousled lock",
        curl,
        lambda t: 0.0063 * (1 - t * t) + 0.00061,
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
                    0.009
                    + 0.00053 * i
                    - (0.009 + 0.007 * sin(7 * i)) * t**3
                    + 0.004 * sin(pi * t),
                )
            )

        b.tube(
            "Moustache",
            whisker,
            lambda t: 0.00164 * (1 - 0.88 * t),
            salt if i % 8 == 0 else chestnut if i % 3 else copper,
            17,
        )
for tri in faces:
    p = sum((vs[i] for i in tri), V()) / 3
    x, y, z = turn.inverted() @ (p - pivot)
    if (
        z < -0.075 or (z < -0.019 and abs(x) > 0.054) or (z < -0.049 and abs(x) > 0.039)
    ) and y < -0.027:
        h = rng.uniform(0.011, 0.027)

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
                0.006 * sin(t * 5 + a),
                -0.004 * sin(pi * t),
                -(0.018 + 0.008 * cos(a * 3)) * t,
            )
        ),
        lambda t: 0.0028 * (1 - t * t),
        salt if i % 7 == 0 else copper if i % 3 else chestnut,
        13,
    )


# Saltwater curls swept back from a broken centre part.
def crown(u, v):
    a = tau * u
    h = v * pi / 2
    r = (0.107 + 0.007 * cos(a * 13 + v * 4) + 0.005 * sin(17 * a - v * 3)) * cos(h)
    return local(
        r * sin(a),
        0.009 - r * cos(a) - 0.018 * cos(a) ** 3 * cos(h),
        0.006 + 0.059 * cos(a) * cos(h) + 0.128 * sin(h),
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
            lambda t: 0.0047 * (0.16 + 0.84 * max(0, sin(pi * t)) ** 0.47),
            copper if j % 6 == 0 else chestnut,
            26,
        )
        # Fine flyaways separate from the wet lock where it twists.
        for k in range(2):
            b.tube(
                "Windblown strands",
                lambda t: curl(t)
                + turn
                @ V(
                    (
                        s * 0.014 * sin(19 * t + 3 * k + j) * sin(pi * t),
                        -0.008 * cos(t * 18 + j + k),
                        0.008 + 0.009 * sin(11 * t + 7 * j + 4 * k),
                    )
                ),
                lambda t: 0.00096 * (1 - 0.81 * t),
                copper if k else chestnut,
                32,
            )
    b.bone = "Locks"
    for j in range(24):

        def strand(t):
            return local(
                s * (0.039 + 0.094 * t + 0.016 * cos(13 * t + j)),
                -0.107 + 0.05 * t * t + 0.012 * sin(11 * t + j),
                0.098
                - (0.111 + 0.042 * cos(j * 3)) * t
                + 0.016 * sin(t * 8 + j * 0.216),
            )

        b.tube(
            "Ringlet",
            strand,
            lambda t: 0.00187 * (1 - 0.94 * t),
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
# A papermaking mould. The chain and laid wires actually pass over and
# under each other, leaving an open surface for water to run through.
b.bone = "Screen"
origin = points[b.bone]
angle = Q(Z, 0.361) @ Q(Y, -0.248)


def mould(x, y, z):
    return origin + angle @ V((x, y, z))


wire = material("Flax", (0.272, 0.197, 0.137))
wire.metallic = 0.43
for s in (-1, 1):
    for wall in (False, True):

        def beam(u, v):
            a = tau * u
            w = 0.024 * (abs(sin(a)) ** 0.4) * (1 if sin(a) > 0 else -1)
            d = 0.022 * (abs(cos(a)) ** 0.4) * (1 if cos(a) > 0 else -1)
            x = s * 0.176 + w
            z = (v - 0.5) * (0.39 if wall else 0.325)
            return mould(x, d, z) if wall else mould(z, d, x)

        cloth(
            "Ash mould",
            beam,
            16,
            26,
            front,
            lambda u, v: (355 + 41 * v + 3 * sin(u * tau), 207 + 99 * v),
        )
        for j in (-1, 1):
            pin = mould(s * 0.178, -0.024, j * 0.177)
            spot(pin, 0.008, brass)
            for k in range(2):
                z = j * (0.129 + 0.013 * k)
                band(
                    "Binding", mould(s * 0.176, 0, z), 0.029, 0.026, 0.0024, hemp, angle
                )
                band(
                    "Binding",
                    mould(z, 0, s * 0.176),
                    0.029,
                    0.026,
                    0.0024,
                    hemp,
                    angle @ Q(Y, pi * 0.5),
                )
        for edge in (0, 1):
            b.grid(
                "End grain",
                lambda u, v: beam(u, edge).lerp(
                    beam(0, edge).lerp(beam(0.5, edge), 0.5), v
                ),
                16,
                2,
                umber,
            )
for i in range(25):
    d = 0.0125 * (i - 12)

    def weave(t):
        return 0.0022 * (-1) ** i * cos((25 * t - 0.5) * pi)

    b.grid(
        "Chain",
        lambda t, v: mould(
            d + 0.0022 * cos(tau * v),
            weave(t) + 0.0022 * sin(tau * v),
            0.3125 * (t - 0.5),
        ),
        50,
        4,
        wire,
    )
    b.grid(
        "Laid",
        lambda t, v: mould(
            0.3125 * (t - 0.5),
            -weave(t) + 0.0019 * sin(tau * v),
            d + 0.0019 * cos(tau * v),
        ),
        50,
        4,
        hemp,
    )
# The right knuckles descend over the cheek of the bottom rail, finger
# tips curl underneath while the thumb braces the rim.
b.bone = "Hand.1"
nail = material("Nails", (0.424, 0.234, 0.146))
p = mould(0.019, -0.052, -0.143)
globe("Palm", p, (0.051, 0.024, 0.053), flesh, 18, angle)
line(points[b.bone], p, 0.034, flesh)
for i in range(4):
    x = (i - 1.5) * 0.024 + 0.014

    def grip(t):
        a = -0.165 + t * 2.87
        return mould(
            x + 0.004 * sin(t * pi),
            -0.039 * cos(a),
            -0.164 - (0.066 - 0.004 * abs(i - 1)) * sin(a),
        )

    b.tube(
        "Hooked finger",
        grip,
        lambda t: 0.0127 * (1 - 0.196 * t + 0.087 * sin(13 * t)),
        flesh,
        18,
    )
    globe("Knuckle", grip(0.113), (0.013, 0.014, 0.014), flesh, 11)
    globe("Tip", grip(1), (0.011, 0.012, 0.013), flesh, 10)
    globe(
        "Nail", grip(0.952) + angle @ Y * 0.01, (0.007, 0.0031, 0.01), nail, 10, angle
    )
    line(
        grip(0.079) - angle @ Y * 0.012,
        points[b.bone] + angle @ Z * 0.019 - angle @ Y * 0.005,
        0.0042,
        flesh,
    )


def thumb(t):
    return mould(
        -0.006 - 0.061 * sin(2.16 * t),
        -0.042 + 0.007 * t,
        -0.139 + 0.013 * sin(4.53 * t) - 0.021 * t,
    )


b.tube("Thumb pressure", thumb, lambda t: 0.017 - 0.005 * t, flesh, 18)
globe("Pad", thumb(1), (0.014, 0.013, 0.012), flesh, 11)
b.bone = "Hand.-1"
p = points["Fingers"]
globe("Free palm", p, (0.053, 0.031, 0.046), flesh, 18, Q(Y, 0.26))
line(points[b.bone], p, 0.034, flesh)
b.bone = "Fingers"
for i in range(4):

    def pinch(t):
        return p + V(
            (
                0.018 + (0.105 - 0.007 * abs(i - 1)) * t,
                -0.023 - 0.033 * sin(t * 2.31),
                0.027 - 0.022 * i - 0.03 * t + 0.028 * sin(t * 3.16),
            )
        )

    b.tube(
        "Finger",
        pinch,
        lambda t: 0.0119 * (1 - 0.183 * t + 0.081 * sin(t * 12)),
        flesh,
        16,
    )
    globe("Tip", pinch(1), (0.011, 0.011, 0.01), flesh, 11)
    globe("Nail", pinch(0.948) - Y * 0.009, (0.008, 0.0026, 0.007), nail, 10)
    line(pinch(0.102) - Y * 0.004, p - X * 0.028 - Y * 0.022, 0.0041, flesh)
b.tube(
    "Thumb",
    lambda t: p + V((0.07 * t, 0.023 * sin(t * 2), 0.023 + 0.036 * t)),
    lambda t: 0.017 - 0.005 * t,
    flesh,
    15,
)
globe("Pad", p + V((0.07, 0.021, 0.059)), (0.013, 0.014, 0.014), flesh, 11)
# Creased, deckle-edged receipts carry six successive seasons of rain.
pulp = material("Kelp paper", (0.784, 0.634, 0.376))
for i in range(6):
    b.bone = f"Slip.{i}"
    n = points[b.bone]

    def slip(u, v):
        return n + V(
            (
                0.109 * (u - 0.5) + 0.0023 * cos(97 * v),
                0.209 * (v - 0.5) + 0.003 * sin(66 * u),
                0.024 * abs(u - 0.5)
                + 0.012 * sin(6 * v + 2 * i)
                - 0.011 * cos(9 * v + 3 * u),
            )
        )

    b.grid("Leaf", slip, 13, 17, pulp)
    for j in range(6):
        b.tube(
            "Line",
            lambda t: slip(
                0.126 + t * (0.623 + 0.129 * sin(4 * j)),
                0.152 + 0.096 * j + 0.018 * sin(18 * t + j),
            )
            + Z * 0.0018,
            lambda t: 0.0015,
            ink,
            15,
        )
    globe("Seal", slip(0.712, 0.842), (0.018, 0.016, 0.006), rust, 13)
    for j in range(5):
        globe(
            "Droplet",
            slip(0.137 * j, 0.94) + Y * (0.042 * j),
            (0.005, 0.019, 0.005),
            dew,
            9,
        )
# The skirt folds and wet kelp include blended weights. Consolidate both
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


counts = dict(Idle=96, Move=38, Attack=64, Hit=18, Victory=76, Yield=56)
flight = {}


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])
    rest = sin(p) if name == "Idle" else 0
    study = beat("Idle", 0.026, 0.247, 0.417, 0.692)
    peer = beat("Idle", 0.379, 0.621, 0.747, 0.966)
    step = sin(p) if name == "Move" else 0

    def wind(a, b, c, d):
        return beat("Attack", a / 64, b / 64, c / 64, d / 64)

    dip = wind(0, 9, 12, 20)
    haul = wind(11, 21, 23, 29)
    flick = wind(22, 29, 30, 39)
    catch = wind(29, 37, 39, 48)
    drain = wind(39, 48, 51, 59)
    shake = wind(51, 56, 57, 64)
    hit = beat("Hit", 0, 0.179, 0.223, 0.627)
    brace = beat("Hit", 0.206, 0.446, 0.563, 0.995)
    inspect = beat("Victory", 0.015, 0.241, 0.296, 0.468)
    raise_up = beat("Victory", 0.259, 0.489, 0.638, 0.831)
    salute = beat("Victory", 0.585, 0.878)
    gasp = beat("Yield", 0.036, 0.177, 0.201, 0.517)
    sink = beat("Yield", 0.137, 0.691)
    let_go = beat("Yield", 0.492, 0.958)
    shift = V(
        (
            0.048 * step
            + 0.041 * study
            - 0.079 * peer
            + 0.092 * dip
            + 0.137 * haul
            - 0.083 * flick
            - 0.083 * catch
            + 0.074 * drain
            - 0.023 * shake
            - 0.111 * hit
            + 0.059 * brace
            - 0.048 * inspect
            + 0.124 * raise_up
            - 0.078 * salute
            + 0.061 * gasp
            - 0.147 * sink,
            0.033 * study
            - 0.061 * dip
            + 0.049 * haul
            - 0.168 * flick
            - 0.089 * catch
            + 0.033 * drain
            - 0.026 * shake
            + 0.076 * hit
            - 0.057 * brace
            - 0.053 * inspect
            + 0.033 * raise_up
            - 0.043 * salute
            + 0.067 * gasp
            - 0.138 * let_go,
            0.009 * rest
            - 0.029 * step**2
            - 0.048 * study
            - 0.018 * peer
            - 0.193 * dip
            - 0.04 * haul
            - 0.119 * flick
            - 0.079 * catch
            - 0.063 * drain
            - 0.019 * shake
            - 0.037 * hit
            - 0.096 * brace
            - 0.098 * inspect
            - 0.012 * raise_up
            - 0.051 * salute
            - 0.046 * gasp
            - 0.249 * sink
            - 0.086 * let_go,
        )
    )
    key("Root", Q(), shift)
    bend = (
        0.021 * rest
        + 0.116 * step**2
        + 0.215 * study
        - 0.098 * peer
        + 0.401 * dip
        - 0.163 * haul
        + 0.209 * flick
        + 0.167 * catch
        + 0.132 * drain
        - 0.061 * shake
        - 0.231 * hit
        + 0.319 * brace
        + 0.239 * inspect
        - 0.124 * raise_up
        + 0.141 * salute
        - 0.182 * gasp
        + 0.164 * sink
        + 0.419 * let_go
    )
    twist = (
        -0.183 * step
        + 0.243 * study
        - 0.296 * peer
        + 0.326 * dip
        + 0.629 * haul
        - 0.472 * flick
        - 0.398 * catch
        + 0.289 * drain
        + 0.198 * shake
        - 0.356 * hit
        + 0.186 * brace
        - 0.103 * inspect
        + 0.461 * raise_up
        - 0.219 * salute
        + 0.168 * gasp
        - 0.329 * sink
    )
    spine = (
        Q(X, bend)
        @ Q(Z, twist)
        @ Q(
            Y,
            0.076 * step
            + 0.104 * study
            - 0.068 * peer
            + 0.148 * dip
            + 0.201 * haul
            - 0.153 * flick
            - 0.094 * catch
            + 0.119 * drain
            - 0.223 * hit
            + 0.066 * brace
            - 0.111 * inspect
            + 0.114 * raise_up
            - 0.057 * salute
            - 0.179 * sink,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            0.113 * step
            - 0.198 * study
            - 0.412 * peer
            - 0.319 * dip
            - 0.593 * haul
            + 0.154 * flick
            + 0.303 * catch
            - 0.3 * drain
            + 0.144 * shake
            + 0.216 * hit
            - 0.273 * brace
            - 0.185 * inspect
            + 0.117 * raise_up
            - 0.267 * salute
            + 0.274 * gasp
            + 0.231 * let_go,
        )
        @ Q(
            X,
            0.027 * rest
            - 0.061 * step
            + 0.332 * study
            - 0.117 * peer
            + 0.246 * dip
            + 0.172 * haul
            - 0.104 * flick
            - 0.083 * catch
            + 0.356 * drain
            + 0.074 * shake
            - 0.182 * hit
            + 0.228 * brace
            + 0.271 * inspect
            - 0.31 * raise_up
            + 0.156 * salute
            - 0.151 * gasp
            + 0.286 * sink
            + 0.119 * let_go,
        )
        @ Q(
            Y,
            -0.101 * study
            + 0.11 * dip
            - 0.173 * haul
            + 0.132 * flick
            - 0.117 * catch
            + 0.185 * drain
            - 0.157 * hit
            - 0.199 * raise_up
            + 0.109 * salute
            - 0.187 * sink,
        ),
    )
    key(
        "Locks",
        Q(
            X,
            0.063 * rest
            + 0.173 * step
            + 0.106 * study
            + 0.142 * dip
            - 0.245 * haul
            + 0.314 * flick
            - 0.152 * catch
            + 0.162 * shake
            + 0.273 * hit
            - 0.147 * raise_up
            + 0.156 * let_go,
        ),
    )
    key(
        "Tangle",
        Q(
            Y,
            0.023 * rest
            + 0.053 * step
            - 0.045 * dip
            + 0.065 * haul
            - 0.071 * flick
            + 0.053 * drain
            + 0.052 * hit
            - 0.037 * inspect
            + 0.051 * salute
            + 0.082 * let_go,
        ),
    )
    # The wet belt leads, the outer leaves lag behind at the change of direction.
    lag = wind(12, 25, 27, 35) - wind(26, 34, 36, 46)
    lift = max(0, -shift.z - 0.022)
    key(
        "Kelp",
        Q(
            X,
            -0.233 * step
            - 0.228 * study
            - 0.466 * dip
            + 0.126 * haul
            - 0.344 * flick
            - 0.241 * catch
            - 0.166 * drain
            + 0.187 * hit
            - 0.249 * brace
            - 0.284 * inspect
            + 0.11 * raise_up
            - 0.198 * salute
            - 0.463 * sink,
        )
        @ Q(
            Y,
            0.132 * step
            + 0.163 * dip
            + 0.316 * haul
            - 0.164 * flick
            - 0.082 * catch
            + 0.08 * drain
            + 0.24 * hit
            - 0.183 * raise_up
            + 0.216 * sink,
        ),
    )
    key(
        "Fronds",
        Q(
            Y,
            0.065 * rest
            + 0.193 * step
            + 0.173 * study
            + 0.315 * lag
            - 0.198 * drain
            - 0.204 * hit
            + 0.116 * inspect
            + 0.234 * raise_up
            - 0.227 * salute
            + 0.419 * sink,
        )
        @ Q(X, -0.18 * step - 0.25 * dip + 0.172 * lag - 0.397 * sink),
        Z * lift * 0.47,
    )
    key(
        "Wake",
        Q(
            X,
            0.219 * step
            + 0.074 * peer
            + 0.418 * dip
            + 0.113 * haul
            + 0.42 * flick
            + 0.184 * catch
            + 0.096 * shake
            + 0.433 * brace
            + 0.317 * inspect
            + 0.214 * salute
            + 0.601 * sink,
        )
        @ Q(
            Y,
            0.184 * step
            - 0.148 * study
            + 0.271 * lag
            - 0.311 * hit
            + 0.169 * raise_up
            + 0.281 * let_go,
        ),
    )
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.137 * step)
            + Z * (0.096 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.368 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.191 * step
                - 0.116 * study
                - 0.166 * dip
                - 0.109 * flick
                - 0.132 * brace
                - 0.158 * inspect
                - 0.237 * sink,
            )
            @ Q(Y, -s * (0.117 * dip + 0.129 * haul + 0.093 * catch + 0.174 * sink)),
            Z * lift * 0.69,
        )
    center = origin + V(
        (
            0.012 * rest + 0.039 * step,
            -0.018 * rest - 0.079 * step,
            0.014 * rest + 0.038 * step**2,
        )
    )
    palm = points["Fingers"] + V(
        (-0.019 * rest - 0.113 * abs(step), -0.052 * step**2, -0.046 * step**2)
    )
    # Dip to the vat, raise aloft, turn the frame, press then drain it.
    for w, o, h in [
        (study, (0.209, -0.46, 1.292), (-0.073, -0.385, 1.237)),
        (peer, (0.424, -0.417, 1.174), (-0.404, -0.34, 1.496)),
        (dip, (0.31, -0.709, 0.752), (-0.131, -0.534, 0.858)),
        (haul, (0.69, -0.355, 1.603), (-0.203, -0.431, 1.467)),
        (flick, (0.119, -0.987, 1.227), (-0.649, -0.104, 1.271)),
        (catch, (-0.1, -0.855, 0.923), (-0.467, 0.019, 1.048)),
        (drain, (0.491, -0.369, 1.312), (-0.165, -0.441, 1.203)),
        (shake, (0.314, -0.454, 1.103), (-0.234, -0.277, 0.937)),
        (hit, (0.483, -0.36, 1.352), (-0.639, -0.171, 1.223)),
        (brace, (0.019, -0.44, 1.32), (-0.281, -0.399, 1.221)),
        (inspect, (0.142, -0.542, 1.186), (-0.163, -0.512, 1.21)),
        (raise_up, (0.522, -0.401, 1.926), (-0.426, -0.332, 1.442)),
        (salute, (0.146, -0.382, 1.216), (-0.178, -0.439, 1.209)),
        (gasp, (0.431, -0.347, 1.324), (-0.442, -0.263, 1.292)),
        (sink, (0.337, -0.457, 0.697), (-0.442, -0.415, 0.631)),
        (let_go, (0.126, -0.738, 0.213), (-0.482, -0.588, 0.352)),
    ]:
        center = center.lerp(V(o), w)
        palm = palm.lerp(V(h), w)
    q = (
        Q(
            Z,
            0.061 * rest
            - 0.192 * step
            - 0.312 * study
            - 0.079 * peer
            - 0.291 * dip
            + 0.107 * haul
            - 0.317 * flick
            - 0.539 * catch
            + 0.379 * drain
            - 0.217 * shake
            + 0.317 * hit
            - 0.422 * brace
            - 0.414 * inspect
            + 0.098 * raise_up
            - 0.463 * salute
            - 0.227 * sink
            - 0.151 * let_go,
        )
        @ Q(
            X,
            0.112 * step
            + 0.981 * study
            + 0.213 * peer
            + 1.393 * dip
            - 0.451 * haul
            + 0.401 * flick
            + 1.082 * catch
            + 1.269 * drain
            + 0.371 * shake
            - 0.463 * hit
            + 0.132 * brace
            + 1.161 * inspect
            - 0.317 * raise_up
            + 0.247 * salute
            + 0.143 * gasp
            + 0.219 * sink
            + 1.307 * let_go,
        )
        @ Q(
            Y,
            0.091 * rest
            + 0.183 * study
            + 0.238 * dip
            + 0.579 * haul
            + 0.183 * flick
            - 0.521 * catch
            + 0.695 * drain
            - 0.251 * shake
            + 0.429 * hit
            - 0.319 * brace
            + 0.262 * inspect
            + 0.127 * raise_up
            + 0.218 * salute
            - 0.219 * sink
            + 0.403 * let_go,
        )
    )
    hand = Q(
        Z,
        -0.36 * step
        + 0.164 * study
        - 0.723 * peer
        - 0.241 * dip
        + 0.368 * haul
        + 0.761 * flick
        + 0.309 * catch
        - 0.271 * drain
        + 0.368 * hit
        - 0.739 * brace
        - 0.146 * inspect
        + 0.274 * raise_up
        - 0.187 * salute
        - 0.416 * sink,
    ) @ Q(
        Y,
        0.117 * rest
        + 0.613 * step**2
        - 0.651 * study
        - 0.371 * peer
        + 0.457 * dip
        - 0.571 * haul
        + 1.379 * flick
        + 1.887 * catch
        - 0.419 * drain
        + 1.314 * hit
        - 0.717 * brace
        - 0.429 * inspect
        - 1.47 * raise_up
        - 0.612 * salute
        + 1.471 * sink,
    )
    for s, k, mat, target in [(1, ".1", q, center), (-1, ".-1", hand, palm)]:
        a, c, h = [points[n + k] for n in ("Arm", "Forearm", "Hand")]
        shoulder = points["Spine"] + shift + spine @ (a - points["Spine"])
        offset = mat @ (h - points["Screen" if s == 1 else "Fingers"])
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
            V((s * 0.862, 0.133, -1)),
            spine.inverted() @ mat,
        )
    key("Screen")
    key(
        "Fingers",
        Q(
            Y,
            -0.119 * rest
            + 0.291 * step
            - 0.427 * study
            - 0.293 * dip
            - 0.215 * haul
            + 0.366 * flick
            - 0.531 * drain
            - 0.412 * inspect
            + 0.461 * raise_up
            - 0.42 * salute
            + 0.331 * sink,
        ),
    )
    for i in range(6):
        k = f"Slip.{i}"
        start = 29 + i % 3
        if name == "Attack" and frame == start:
            flight[i] = center + q @ angle @ V(
                (0.061 * sin(i * 2.4), -0.017, 0.073 * cos(i * 2.4))
            )
        u = min(1, max(0, (frame - start) / 8))
        late = max(0, frame - start - 8)
        target = V((0, -1.62, 1.12))
        if i:
            target += V(
                (0.294 * sin(i * tau / 5), 0.069 * sin(i * 4), 0.244 * cos(i * tau / 5))
            )
        pos = flight.get(i, center).lerp(target, u) + V(
            (
                0.034 * sin(pi * u * 2),
                -0.058 * late,
                (0.161 + i * 0.014) * sin(u * pi) - 0.005 * late**2,
            )
        )
        active = wind(start - 1, start, start + 18, start + 21)
        size = wind(start, start + 3, start + 11, start + 18)
        if name == "Victory" and i == 0:
            active = beat("Victory", 0.249, 0.298, 0.626, 0.707)
            size = beat("Victory", 0.307, 0.395, 0.584, 0.648)
            pos = palm + hand @ V((0.084, -0.031, 0.104))
        key(
            k,
            Q(Y, active * (i * 0.54 + u * 2.407 + 0.126 * late))
            @ Q(X, active * (0.722 + 0.495 * cos(i * 3 + frame * 0.49))),
            active * (pos - shift - points[k]),
        )
        ctrl = rig.pose.bones[k]
        ctrl.scale = V((1, 1, 1)) * max(0.0001, size)
        ctrl.keyframe_insert("scale", frame=frame)


bake(rig, counts.values(), pose)
