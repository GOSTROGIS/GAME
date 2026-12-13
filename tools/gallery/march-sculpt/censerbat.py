"""Censer Bat • Tomas Vane's bellows. Blender -- original.glb model.glb."""

import sys, bpy, random
from math import sin, cos, pi, tau, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint

src, out = map(Path, sys.argv[sys.argv.index("--") + 1 :])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
rig = bpy.data.objects["Censer Bat"].find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rig.animation_data_clear()
rig.matrix_world.identity()
for a in list(bpy.data.actions):
    bpy.data.actions.remove(a)
import harbor_mesh as shell
from harbor_mesh import (
    group,
    grid,
    joint,
    mix,
    tube,
    oval,
    bead,
    path,
    material,
    ease,
    ink,
    umber,
    bronze,
    gold,
    jet,
    shine,
)

rng = random.Random(389)
art = Path(__file__).resolve().parents[3]
skin = shell.front = paint(
    "Vesper leather", art / "site/infirmary/procession/censer_bat.webp"
)
brocade = paint(
    "Repousse", art / "tools/gallery/saint-beast-studio/surface/censer_bat.png"
)
for m, r, g in [(skin, 0.51, 0.095), (brocade, 0.38, 0.39)]:
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = r
    bs.inputs["Metallic"].default_value = g
brass = material("Ormolu", (0.54, 0.306, 0.107))
pearl = material("Moonstone", (0.84, 0.729, 0.614))
red = material("Gum", (0.18, 0.049, 0.031))
ear = material("Blush", (0.39, 0.196, 0.102))
for m in [brass, bronze, gold, pearl, jet]:
    m.roughness = 0.26
    m.metallic = 0.56 if m in [gold, bronze, brass] else 0.05


def glow(name, color, amount, alpha=1):
    m = material(name, color)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Emission Color"].default_value = (*color, 1)
    bs.inputs["Emission Strength"].default_value = amount
    bs.inputs["Alpha"].default_value = alpha
    return m


coal = glow("Embers", (1, 0.34, 0.038), 2.5)
haze = glow("Benzoin", (0.701, 0.612, 0.508), 0.15, 0.069)
silk = glow("Myrrh", (0.766, 0.718, 0.641), 0.24, 0.28)
shell.rig = rig
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = shell.bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Body":
        bones.remove(b)
bones["Body"].name = "Root"
shell.R = X
shell.F = -Y
root = V((0, 0, 1.65))
head = V((0, -0.366, 1.766))
hinge = head + V((0, -0.09, -0.034))
ball = root - 1.08 * Z
shell.root_at(root, head)
joint("Jaw", hinge, hinge - 0.21 * Y, "Head")
joint("Cage", root, ball, "Root")
joint("Censer", ball, ball - 0.1 * Z, "Cage")
joint("Vapour", ball - 0.129 * Z, ball - 0.31 * Z, "Censer")
joint("Flame", root - 0.89 * Z, root - 0.58 * Z, "Cage")
sides = (-1, 1)
for s in sides:
    joint(f"Ear.{s}", head + s * 0.104 * X, head + s * 0.3 * X + 0.28 * Z, "Head")
    joint(f"Foot.{s}", V((s * 0.109, 0.24, 1.65)), V((s * 0.25, 0.62, 1.26)), "Root")
    joint(f"Wing.{s}", root + 0.115 * s * X, V((s * 0.53, 0.11, 1.55)), "Root")
    joint(
        f"Wrist.{s}",
        V((s * 0.53, 0.11, 1.55)),
        V((s * 0.954, -0.219, 2.164)),
        f"Wing.{s}",
    )
    for j in range(5):
        joint(
            f"Ray.{s}.{j}",
            V((s * 0.954, -0.219, 2.164)),
            V((s * 1.32, 0.147, 1.85)),
            f"Wrist.{s}",
        )
shell.sculpt()
body = group("Root")
face = group("Head")
jaw = group("Jaw")
cage = group("Cage")
censer = group("Censer")


def arc(points, r, w, m, n=11, k=6):
    tube(lambda t: path(points, t), r, w, m, n, k)


def setting(p, d, r, w):
    d = d.normalized()
    a = d.orthogonal().normalized()
    b = d.cross(a)
    oval(p, a * r, b * r, d * 0.76 * r, brass, w, 10, 6)
    oval(p + 0.51 * r * d, a * 0.65 * r, b * 0.65 * r, d * 0.63 * r, pearl, w, 10, 6)


def uv(x, y):
    return x / 760, 1 - y / 760


# Rib lantern. The ribs end in a lotus cup above a perforated pomander.
def circle(a):
    return X * sin(a) - Y * cos(a)


def radius(t):
    return 0.071 + 0.292 * sin(pi * t) ** 0.78


def rib(t, a):
    return root + radius(t) * circle(a + 0.132 * sin(t * tau)) - (0.035 + t * 0.855) * Z


for i in range(10):
    a = i * tau / 10
    tube(
        lambda t: rib(t, a),
        lambda t: 0.010 + 0.007 * cos(2 * pi * t) ** 4,
        cage,
        brass if i % 2 == 0 else gold,
        32,
        8,
    )
    tube(
        lambda t: rib(t, a) + 0.011 * circle(a + 0.132 * sin(t * tau)),
        0.0027,
        cage,
        bronze,
        28,
        5,
    )
    for j in [0.245, 0.478, 0.695]:
        p = rib(j, a)
        if i % 2 == 0:
            setting(p, circle(a), 0.027, cage)
        else:
            bead(p, 0.017, cage, gold)

    def loop(t):
        v = a + t * tau / 10
        return rib(0.245 + 0.144 * sin(t * pi), v)

    tube(loop, 0.0054, cage, gold, 14)
    # The cup holds the incense and shields the coals.
    p = root - 0.879 * Z
    arc(
        [
            p + 0.046 * circle(a),
            p + 0.126 * circle(a) + 0.05 * Z,
            p + 0.143 * circle(a) + 0.112 * Z,
        ],
        lambda t: 0.038 * (1.01 - t**3),
        cage,
        gold,
        9,
        8,
    )
for j in [0.245, 0.478, 0.695, 0.866]:
    tube(lambda t: rib(j, tau * t), 0.0095, cage, gold, 60)


def ring(p, r, thick, w, m=brass):
    tube(lambda t: p + r * circle(tau * t), thick, w, m, 36)


for z, r in [(0.815, 0.112), (0.875, 0.088), (0.916, 0.051), (0.94, 0.048)]:
    ring(root - z * Z, r, 0.011, cage)
oval(root - 0.898 * Z, 0.067 * X, 0.067 * Y, 0.085 * Z, brocade, cage, 18, 10)
oval(root - 0.807 * Z, 0.111 * X, 0.111 * Y, 0.058 * Z, coal, cage, 16, 9)
for i in range(9):
    a = i * tau / 9
    d = circle(a)
    tube(
        lambda t: root
        - (0.805 - (0.098 + 0.024 * (i % 3)) * t) * Z
        + 0.055 * (1 + 0.33 * sin(t * 5 + i)) * circle(a + t),
        lambda t: 0.031 * (1.008 - t),
        group("Flame"),
        coal,
        10,
    )
oval(ball, 0.119 * X, 0.119 * Y, 0.126 * Z, brocade, censer, 40, 24)
for z in [-1, 1]:
    for j, r in [(0.057, 0.11), (0.106, 0.072), (0.13, 0.041)]:
        ring(ball + j * z * Z, r, 0.007, censer)
    for i in range(14):
        d = circle(i * tau / 14)
        oval(
            ball + 0.087 * d + 0.082 * z * Z,
            0.017 * d,
            0.011 * d.cross(Z),
            0.016 * Z,
            ink,
            censer,
            8,
            5,
        )
for i in range(9):
    d = circle(i * tau / 9)
    b = d.cross(Z)
    p = ball + 0.119 * d
    for t in range(4):
        a = t * pi / 2
        oval(
            p + 0.018 * (cos(a) * b + sin(a) * Z),
            0.006 * d,
            0.016 * b,
            0.016 * Z,
            ink,
            censer,
            8,
            5,
        )
    bead(p + 0.004 * d, 0.011, censer, coal)
for s in sides:
    for i in range(16):

        def chain(t):
            return (
                ball
                + s * (0.108 + 0.194 * t + 0.052 * sin(pi * t)) * X
                + (0.001 + 0.451 * t**1.61) * Z
            )

        p = chain((i + 0.5) / 16)
        d = chain((i + 1) / 16) - chain(i / 16)
        b = Q(d.normalized(), i * 1.571) @ Y
        tube(
            lambda t: p + 0.762 * cos(tau * t) * d + 0.009 * sin(tau * t) * b,
            0.0032,
            cage,
            gold,
            10,
            5,
        )
# Smoke is modelled in three dimensions. Each strand narrows as it leaves the bowl.
for origin, axis, pivot, length, width, count in [
    (root - 0.754 * Z, Z, "Flame", 0.584, 0.138, 12),
    (ball - 0.133 * Z, -Z, "Vapour", 0.216, 0.126, 8),
]:
    for i in range(count):
        a = i * tau / count

        def smoke(t):
            return (
                origin
                + length * t * axis
                + width
                * (
                    1.09 * t * circle(7 * t)
                    + (0.15 + 0.69 * t) * circle(a + 5 * t)
                    + 0.24 * sin(12 * t + a) * circle(a)
                )
            )

        tube(
            smoke,
            lambda t: (0.009 if i % 3 == 0 else 0.054)
            * (0.034 + sin(pi * t) ** 0.67)
            * (1 + 0.26 * sin(20 * t + a)),
            group(pivot),
            silk if i % 3 == 0 else haze,
            28,
            7,
        )
# Each radial panel has an independent billow, a scalloped trailing edge,
# vein bifurcations and a rolled welt. UV points follow the painted fingers.
for s in sides:
    arm = f"Wing.{s}"
    wrist = f"Wrist.{s}"
    rays = [f"Ray.{s}.{i}" for i in range(5)]

    def pt(x, y, z):
        return V((s * x, y, z))

    elbow = pt(0.53, 0.11, 1.55)
    knuckle = pt(0.954, -0.219, 2.164)
    shoulder = pt(0.108, 0, 1.65)
    arc(
        [shoulder, pt(0.31, 0.098, 1.564), elbow],
        lambda t: 0.071 - 0.047 * t,
        group(arm),
        brocade,
        12,
        10,
    )
    arc(
        [elbow, pt(0.736, -0.068, 1.806), knuckle],
        lambda t: 0.034 - 0.02 * t,
        group(wrist),
        brocade,
        14,
        10,
    )
    setting(elbow, -Y, 0.046, group(wrist))
    setting(knuckle, -Y, 0.046, group(wrist))
    arc(
        [
            knuckle,
            knuckle + pt(0.048, -0.043, 0.116),
            knuckle + pt(0.135, -0.053, 0.142),
            knuckle + pt(0.156, -0.052, 0.102),
        ],
        lambda t: 0.021 * (1.008 - t),
        group(wrist),
        gold,
        14,
    )
    spans = [
        [
            knuckle,
            pt(1.297, -0.221, 2.273),
            pt(1.613, -0.134, 2.275),
            pt(1.84, -0.029, 2.238),
        ],
        [
            knuckle,
            pt(1.359, -0.114, 2.129),
            pt(1.738, 0.026, 1.962),
            pt(2.026, 0.267, 1.662),
        ],
        [
            knuckle,
            pt(1.277, -0.011, 1.882),
            pt(1.407, 0.259, 1.495),
            pt(1.614, 0.61, 1.054),
        ],
        [
            knuckle,
            pt(0.988, 0.019, 1.736),
            pt(1.038, 0.326, 1.448),
            pt(1.175, 0.72, 0.848),
        ],
        [knuckle, pt(0.736, -0.068, 1.806), elbow, pt(0.535, 0.405, 1.147)],
    ]
    marks = [
        [(344, 57), (226, 29), (159, 24), (98, 23)],
        [(344, 57), (243, 80), (129, 125), (18, 218)],
        [(344, 57), (264, 127), (212, 249), (116, 430)],
        [(344, 57), (309, 138), (316, 223), (321, 366)],
        [(344, 57), (330, 149), (399, 222), (382, 294)],
    ]

    def weight(i, t):
        return mix(wrist, rays[i], ease(t * 3 - 2) if i == 4 else ease(t * 5))

    for i, line in enumerate(spans):
        w = lambda t: weight(i, t)
        curve = lambda t: path(line, t)
        tube(curve, lambda t: 0.026 - 0.017 * t, w, brocade, 28, 9)
        tube(lambda t: curve(t) - (0.023 - 0.016 * t) * Y, 0.005, w, brass, 28)
        for t in [1 / 3, 2 / 3, 0.97]:
            setting(curve(t) - 0.012 * Y, -Y, 0.027 - 0.009 * t, w(t))
            bead(curve(t) + 0.011 * Y, 0.016, w(t), brass)
        p = line[-1]
        d = (p - line[-2]).normalized()
        arc(
            [p, p + d * 0.085, p + d * 0.151 - 0.052 * Z - 0.022 * Y],
            lambda t: 0.013 * (1.008 - t),
            w(1),
            gold,
        )
        if i == 4:
            continue

        def panel(u, v):
            a = path(line, u)
            b = path(spans[i + 1], u)
            belly = sin(pi * v)
            point = (
                a.lerp(b, v)
                + belly * u * (0.077 + 0.036 * sin(pi * u) + 0.009 * cos(36 * v)) * Y
            )
            point += (
                belly
                * u**3.6
                * (knuckle - point).normalized()
                * [0.127, 0.293, 0.327, 0.232][i]
            )
            point += u**8 * (0.008 * sin(64 * v) + 0.011 * cos(41 * v)) * belly * Z
            wa = ease(u * 5)
            wb = ease(3 * u - 2) if i == 3 else wa
            weights = (
                (wrist, 1 - (1 - v) * wa - v * wb),
                (rays[i], (1 - v) * wa),
                (rays[i + 1], v * wb),
            )
            xy = path([V(k) for k in marks[i]], u).lerp(
                path([V(k) for k in marks[i + 1]], u), v
            )
            xy += (
                belly
                * u**3.6
                * (V((344, 57)) - xy).normalized()
                * [34, 105, 128, 72][i]
            )
            return point, weights, uv(*xy)

        grid(34, 32, panel, skin, s < 0)
        tube(lambda v: panel(1, v)[0], 0.005, lambda v: panel(1, v)[1], bronze, 36)
        for j in range(5):

            def strut(t):
                return panel(0.156 + 0.182 * j - 0.089 * sin(t * pi) + 0.072 * t, t)

            tube(
                lambda t: strut(t)[0] - 0.002 * Y,
                0.0045 if j % 2 == 0 else 0.003,
                lambda t: strut(t)[1],
                gold if j % 2 == 0 else bronze,
                18,
                5,
            )
            if j % 2 == 0:
                bead(strut(0.48)[0], 0.01, strut(0.48)[1], brass)
            for l in range(3):

                def branch(t):
                    v = 0.16 + l * 0.285
                    return panel(
                        0.156 + 0.182 * j - 0.089 * sin(v * pi) + 0.072 * v + 0.119 * t,
                        v + 0.097 * t + 0.021 * sin(t * 9),
                    )

                tube(
                    lambda t: branch(t)[0] - 0.003 * Y,
                    lambda t: 0.003 * (1.01 - t),
                    lambda t: branch(t)[1],
                    bronze,
                    9,
                    4,
                )
    # Proximal web returns to the heel.
    foot = f"Foot.{s}"
    hip = pt(0.1, 0.195, 1.663)
    knee = pt(0.245, 0.454, 1.487)
    heel = pt(0.2, 0.594, 1.252)
    arc(
        [hip, knee, heel], lambda t: 0.041 * (1 - 0.74 * t), group(foot), brocade, 17, 9
    )
    for j in range(4):
        arc(
            [
                heel,
                heel + pt(0.026 * (j - 1.5), 0.089, -0.127),
                heel + pt(0.047 * (j - 1.5), 0.042, -0.165),
            ],
            lambda t: 0.012 * (1.02 - t),
            group(foot),
            bronze,
            10,
        )

    def flank(u, v):
        p = path(spans[4], (2 + u) / 3).lerp(path([shoulder, hip, knee, heel], u), v)
        p += sin(v * pi) * (0.07 * Y + 0.163 * u**3 * Z)
        return (
            p,
            (
                (wrist, (1 - v) * (1 - ease(u))),
                (rays[4], (1 - v) * ease(u)),
                ("Root", v * (1 - u)),
                (foot, v * u),
            ),
            uv(350 + 39 * v, 203 + 73 * u),
        )

    grid(12, 17, flank, skin, s < 0)


# Mantle, muzzle, whiskers and concentric folds in the ear.
def furrow(p, d, r, w, patch):
    tube(
        lambda t: p + d * t + Z * r * 1.03 * sin(t * pi),
        lambda t: r * (1.004 - t**1.32),
        w,
        skin,
        6,
        5,
        lambda u, v: uv(patch + 22 * u, 155 + 17 * v),
    )


oval(root, 0.196 * X, 0.374 * Y, 0.166 * Z, skin, body, 26, 17, uv(461, 175))
oval(
    root - 0.256 * Y + 0.064 * Z,
    0.139 * X,
    0.229 * Y - 0.084 * Z,
    0.127 * Z,
    skin,
    body,
    20,
    14,
    uv(477, 166),
)
for i in range(260):
    a = rng.uniform(0, tau)
    u = rng.uniform(-0.92, 0.93)
    d = 0.197 * X * cos(a) + 0.167 * Z * sin(a)
    p = root + 0.365 * u * Y + d * (1 - u * u) ** 0.5
    furrow(
        p - 0.023 * d.normalized(),
        Y * rng.uniform(0.074, 0.207) + rng.uniform(0.031, 0.091) * d.normalized(),
        rng.uniform(0.012, 0.036),
        body,
        rng.uniform(407, 466),
    )
oval(head - 0.056 * Y, 0.141 * X, 0.15 * Y, 0.122 * Z, skin, face, 24, 17, uv(483, 161))
oval(
    head - 0.164 * Y + 0.029 * Z,
    0.086 * X,
    0.157 * Y - 0.057 * Z,
    0.064 * Z,
    skin,
    face,
    21,
    12,
    uv(491, 175),
)
oval(head - 0.303 * Y + 0.082 * Z, 0.044 * X, 0.026 * Y, 0.027 * Z, umber, face)
oval(hinge - 0.096 * Y, 0.066 * X, 0.13 * Y, 0.029 * Z, skin, jaw, 20, 12, uv(494, 193))
oval(hinge - 0.095 * Y + 0.021 * Z, 0.054 * X, 0.113 * Y, 0.014 * Z, red, jaw)
for s in sides:
    w = group(f"Ear.{s}")

    def hollow(u, v):
        x = 0.112 + 0.253 * u + 0.137 * (v - 0.5) * (1 - u**3)
        z = 0.002 + 0.341 * u - 0.113 * (v - 0.5) * (1 - u**3) + 0.045 * sin(pi * u)
        y = (
            -0.026
            + 0.087 * u
            + 0.076 * sin(pi * v) * sin(pi * u) ** 0.5
            - 0.024 * sin(3 * pi * v) * (1 - u)
        )
        return (
            head + pt(x, y, z),
            w,
            uv(547 - 83 * u + 27 * (v - 0.5), 183 - 106 * u - 41 * (v - 0.5) * (1 - u)),
        )

    grid(27, 23, hollow, skin, s > 0)
    for v in [0, 1]:
        tube(lambda t: hollow(t, v)[0], lambda t: 0.017 * (1.005 - t), w, ear, 22)
    for j in range(6):
        tube(
            lambda t: hollow(
                0.043 + j * 0.089 + 0.149 * sin(t * pi), 0.043 + 0.884 * t
            )[0]
            - 0.004 * Y,
            lambda t: 0.01 * (1 - 0.12 * j) * sin(pi * t),
            w,
            ear,
            15,
        )
    p = head + pt(0.107, -0.15, 0.035)
    d = pt(0.68, -0.721, 0.128).normalized()
    b = d.cross(Z)
    oval(p, 0.051 * b, 0.033 * d, 0.042 * Z, umber, face)
    oval(p + 0.019 * d, 0.033 * b, 0.027 * d, 0.03 * Z, jet, face)
    oval(p + 0.038 * d, 0.019 * b, 0.011 * d, 0.021 * Z, brass, face)
    oval(p + 0.049 * d, 0.009 * b, 0.005 * d, 0.014 * Z, ink, face)
    bead(p + 0.055 * d + 0.008 * Z, 0.006, face, pearl)
    arc(
        [
            p + pt(-0.071, -0.045, 0.009),
            p + pt(0.002, 0, 0.038),
            p + pt(0.035, 0.07, 0.026),
        ],
        lambda t: 0.018 * sin(t * pi),
        face,
        ear,
    )
    oval(head + pt(0.021, -0.323, 0.088), 0.009 * X, 0.006 * Y, 0.01 * Z, ink, face)
    for i in range(7):
        u = i / 6
        d = pt(0.055 - 0.026 * u, -0.127 - 0.159 * u, -0.009 + 0.057 * u)
        arc(
            [
                head + d,
                head + d - 0.021 * Z - 0.004 * Y,
                head + d - (0.034 + 0.028 * (i == 5)) * Z + 0.007 * Y,
            ],
            lambda t: 0.009 * (1.01 - t),
            face,
            pearl,
            7,
        )
        arc(
            [
                hinge + pt(0.043 - 0.021 * u, -0.051 - 0.154 * u, 0.021),
                hinge + pt(0.04 - 0.021 * u, -0.053 - 0.146 * u, 0.054),
            ],
            lambda t: 0.007 * (1.01 - t),
            jaw,
            pearl,
            6,
        )
    for i in range(24):
        a = rng.uniform(-1.29, 1.26)
        furrow(
            head + pt(0.124 * cos(a), -0.092, 0.11 * sin(a)),
            pt(0.063, 0.104, -0.066),
            0.02,
            face,
            483,
        )
    for i in range(5):
        p = head + pt(0.065, -0.212, 0.014 + i * 0.006)
        arc(
            [
                p,
                p + pt(0.057, 0.002, -0.009),
                p + pt(0.107, -0.014, -0.013 - 0.019 * i),
            ],
            lambda t: 0.00135 * (1.01 - t),
            face,
            shine,
        )
    for i in range(28):
        u = rng.uniform(0.03, 0.94)
        p = hinge + pt(0.043 - 0.023 * u, -0.187 * u, -0.012)
        furrow(p, pt(0.01, 0.04, -rng.uniform(0.032, 0.074)), 0.009, jaw, 457)
    for i in range(32):
        u = rng.uniform(0, 1)
        p = head + pt(0.085 * u, -0.126 + 0.06 * u, 0.108 - 0.018 * u)
        furrow(p, pt(0.016, 0.071, rng.uniform(0.023, 0.061)), 0.01, face, 431)
shell.finish("Censer Bat")
print("polys", len(shell.faces))


def pose(name, t, p, key, beat):
    # The bat backs up, drops under its own smoke, then brakes in the air.
    # Resolve the drive to the courtyard's low target with the gilded ball.
    f = 94 * t
    wind = beat("Attack", 0, 0.235, 0.247, 0.464)
    strike = beat("Attack", 0.241, 50 / 94, 50 / 94, 0.843)
    return_arc = beat("Attack", 0.566, 0.741, 0.754, 1)
    recoil = beat("Hit", 0, 0.185, 0.214, 0.774)
    rebound = beat("Hit", 0.38, 0.705, 0.73, 1)
    soar = beat("Victory", 0.049, 0.332, 0.581, 0.937)
    fall = beat("Yield", 0.136, 0.926)
    gasp = beat("Yield", 0, 0.175, 0.176, 0.51)
    run = float(name == "Move")
    rhythm = (
        p
        * {"Idle": 5, "Move": 3, "Attack": 5, "Victory": 5, "Hit": 1, "Yield": 3}[name]
    )
    bob = (1 - fall) * (1 - strike)
    bank = (
        (0.065 * sin(p) + 0.135 * sin(2 * p) * run + 0.38 * wind - 0.32 * return_arc)
        * (1 - strike)
        + 0.35 * recoil
        - 0.154 * rebound
        + 0.145 * fall
    )
    tilt = (
        0.31 * wind
        - 0.224 * strike
        + 0.39 * recoil
        - 0.19 * rebound
        + 0.33 * soar
        + 0.416 * fall
        + 0.134 * run
        + 0.052 * sin(rhythm) * bob
    )
    twist = (
        (0.09 * sin(p) + 0.257 * wind - 0.243 * return_arc) * (1 - strike)
        + 0.42 * soar * sin(2 * p)
        + 0.12 * fall
    )
    turn = Q(Z, twist) @ Q(Y, bank) @ Q(X, tilt)
    x = (
        (0.063 * sin(p) + 0.314 * wind - 0.34 * return_arc) * (1 - strike)
        + 0.27 * recoil
        + 0.404 * fall
    )
    y = (
        0.36 * wind
        - (2.38 - 1.08 * sin(0.83)) * strike
        + 0.135 * return_arc
        + 0.429 * recoil
        + 0.087 * run * sin(p)
        + 0.247 * fall
    )
    z = (
        (0.066 * sin(rhythm) + 0.043 * sin(p)) * bob
        + 0.34 * wind
        + (1 + 1.08 * cos(0.83) - root.z) * strike
        + 0.12 * return_arc
        + 0.144 * recoil
        - 0.022 * rebound
        + 0.511 * soar
        + 0.146 * gasp
        - 0.852 * fall
        + 0.073 * sin(pi * fall)
    )
    key("Root", turn, V((x, y, z)))
    # Tilt is independent from the body. The shell and chain links share a frame.
    swing = (
        0.146 * sin(p * 2) * (1 - strike) * (1 - fall)
        + 0.684 * wind
        - 0.83 * strike
        + 0.41 * return_arc
        - 0.422 * recoil
        + 0.26 * rebound
        + 0.39 * run
        + 0.276 * soar * sin(p * 2)
        + 1.34 * beat("Yield", 0.03, 0.78)
    )
    key("Cage", turn.inverted() @ Q(Y, 0.31 * bank) @ Q(X, swing))
    key("Censer", Q(Z, 0.24 * sin(p) + 0.731 * strike))
    key(
        "Flame",
        Q(Z, 0.85 * sin(3 * p) + 1.235 * strike)
        @ Q(X, 0.14 * sin(4 * p) - 0.19 * wind),
    )
    key(
        "Vapour",
        Q(X, 0.438 * sin(2 * p) + 0.49 * strike + 0.31 * run + 0.58 * fall)
        @ Q(Z, 0.76 * sin(4 * p)),
    )
    key(
        "Head",
        Q(Z, -0.127 * sin(p) - 0.202 * wind + 0.13 * recoil)
        @ Q(
            X,
            -0.11 * sin(2 * p)
            - 0.286 * strike
            + 0.186 * wind
            - 0.192 * gasp
            + 0.401 * fall,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.041
            + 0.051 * sin(2 * p)
            + 0.188 * wind
            + 0.204 * strike
            + 0.12 * recoil
            + 0.18 * soar
            - 0.124 * fall,
        ),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                Y,
                s
                * (
                    0.052 * sin(rhythm - 0.61)
                    - 0.226 * wind
                    + 0.34 * recoil
                    + 0.145 * fall
                ),
            )
            @ Q(X, -0.237 * run - 0.23 * strike),
        )
        key(
            f"Foot.{s}",
            Q(
                X,
                0.159 * sin(rhythm - 0.76 + s * 0.33)
                + 0.368 * run
                + 0.369 * strike
                + 0.413 * fall,
            )
            @ Q(Y, s * (0.119 * sin(p) - 0.198 * recoil)),
        )
        sweep = (
            (0.346 + 0.113 * run + 0.084 * soar) * sin(rhythm) * (1 - fall)
            + 0.32 * wind
            - 0.214 * strike
            - 0.362 * recoil
            - 0.068 * fall
        )
        key(
            f"Wing.{s}",
            Q(Y, s * sweep)
            @ Q(
                Z,
                s
                * (
                    0.124 * sin(rhythm - 0.33)
                    + 0.21 * run
                    + 0.311 * fall
                    - 0.143 * strike
                ),
            ),
        )
        key(
            f"Wrist.{s}",
            Q(
                Y,
                s
                * (
                    0.134 * sin(rhythm - 0.51) * (1 - fall)
                    - 0.181 * wind
                    + 0.238 * recoil
                    + 0.049 * fall
                ),
            )
            @ Q(Z, s * (0.092 * cos(rhythm) + 0.164 * run + 0.168 * fall)),
        )
        for j in range(5):
            curl = (
                0.17 * sin(rhythm - 0.952 - 0.227 * j) * (1 - fall)
                + 0.16 * wind
                + 0.247 * recoil
                + 0.173 * fall
            )
            key(
                f"Ray.{s}.{j}",
                Q(Y, s * curl * (1 - 0.181 * j))
                @ Q(
                    Z,
                    s
                    * (0.14 * run + 0.13 * wind + 0.517 * fall - 0.146 * strike)
                    * (1 - 0.2 * j),
                ),
            )


bake(rig, (116, 44, 94, 26, 92, 78), pose)
