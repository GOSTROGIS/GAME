"""Ash Husk, the unnamed. Reopen the authored GLB and keep its paintings.

blender -b -P husk.py -- <original.glb> <model.glb>
"""

from pathlib import Path
import bpy, sys
from math import pi, tau, sin, cos, sqrt, exp, asin
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from performance import V, Q, X, Y, Z, bake
from measured import uv

source, target = map(Path, sys.argv[sys.argv.index("--") + 1 :])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
rig = bpy.data.objects["Ash Husk"]
original = next(o for o in bpy.context.scene.objects if o.type == "MESH")
front, back, soot, iron = original.data.materials[:]
# The original surfaces run from one edge of the front painting to the
# other. Recut them as individual closed volumes around the old rig.
bpy.data.objects.remove(original, do_unlink=True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for src, dst in [
    ("head", "Head"),
    ("pelvis", "Root"),
    ("spine", "Spine"),
    ("tablet", "Tablet"),
]:
    bones[src].name = dst
for i, s in enumerate((-1, 1)):
    for old, new in [("arm", "Arm"), ("leg", "Thigh")]:
        bones[f"{old}.{i}.0"].name = f"{new}.{s}"
        bones[f"{old}.{i}.1"].name = ("Forearm" if old == "arm" else "Shin") + f".{s}"


def joint(name, pos, parent=None):
    bone = bones.get(name) or bones.new(name)
    bone.use_connect = False
    bone.head = V(pos)
    bone.tail = bone.head + 0.097 * Z
    bone.parent = bones[parent] if parent else None


joint("Root", (0, 0, 1.372))
joint("Spine", (0, 0, 1.475), "Root")
joint("Head", (0, -0.019, 2.296), "Spine")
joint("Jaw", (0, -0.054, 2.442), "Head")
joint("Tablet", (0, -0.251, 2.128), "Spine")
joint("Knot", (0.062, 0.268, 1.684), "Root")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (0.158 * s, 0, 1.372), "Root")
    joint("Shin" + k, (0.208 * s, -0.143 + 0.041 * s, 0.751), "Thigh" + k)
    joint("Foot" + k, (0.261 * s, 0.082 * s, 0.187), "Shin" + k)
    joint("Hem" + k, (0.149 * s, 0.059, 1.683), "Root")
    joint("Arm" + k, (0.283 * s, 0.009, 2.204), "Spine")
    joint("Forearm" + k, (0.402 * s, 0.041, 1.739), "Arm" + k)
    joint("Hand" + k, (0.441 * s, -0.166, 1.321), "Forearm" + k)
    joint("Fingers" + k, (0.437 * s, -0.191, 1.225), "Hand" + k)
    joint("Drape" + k, (0.491 * s, -0.081, 1.418), "Forearm" + k)
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(414)
salt = material("Efflorescence", (0.22, 0.171, 0.133))
ash = material("Ash gray", (0.105, 0.093, 0.081))
coal = material("Cold seam", (0.015, 0.01, 0.007))
rust = material("Scale", (0.108, 0.044, 0.017))
linen = material("Rope", (0.112, 0.061, 0.031))
cinder = material("Coal heart", (0.636, 0.128, 0.019))
cinder.use_nodes = True
shader = cinder.node_tree.nodes.get("Principled BSDF")
shader.inputs["Emission Color"].default_value = (1, 0.152, 0.014, 1)
shader.inputs["Emission Strength"].default_value = 1.41


def cloth(name, fn, n, m, mat, dye):
    obj = b.grid(name, fn, n, m, mat)
    uv(
        obj,
        lambda i: (lambda x, y: (x / 1024, 1 - y / 1536))(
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
    "Pelvis",
    V(),
    [(1.187, 0.214, 0.153, 0), (1.373, 0.251, 0.169, 0), (1.577, 0.201, 0.161, 0)],
    back,
    lambda u, v: (142 + 603 * u, 680 - 201 * v),
)
# Replace the flat toe caps with wrapped leather shoes. A wide last
# under the ball, a narrow heel and overlapping strips around the ankle.
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Foot" + k
    p = points[b.bone] - 0.187 * Z
    q = Q(Z, 0.275 * s)
    profile(
        "Mourning boot",
        p,
        [
            (0, 0, 0, -0.092),
            (0, 0.086, 0.19, -0.092),
            (0.024, 0.092, 0.201, -0.092),
            (0.058, 0.094, 0.199, -0.091),
            (0.084, 0.092, 0.177, -0.074),
            (0.126, 0.089, 0.137, -0.047),
            (0.162, 0.088, 0.105, -0.01),
            (0.193, 0.085, 0.099, 0),
            (0.287, 0.097, 0.107, 0.012),
            (0.342, 0.106, 0.11, 0.008),
            (0.421, 0.104, 0.107, 0.001),
        ],
        front,
        lambda u, v: (641 + 25 * sin(tau * u), 1437 - 152 * v),
        40,
        q,
    )
    band("Burned sole", p + q @ V((0, -0.091, 0.026)), 0.091, 0.202, 0.007, coal, q)
    for i in range(7):

        def wrap(u, v):
            a = tau * u
            r = 0.088 + 0.004 * i + 0.005 * sin(pi * v) + 0.004 * cos(a * 11)
            return p + q @ V(
                (
                    r * sin(a),
                    -r * 1.117 * cos(a),
                    0.158 + 0.033 * i + 0.049 * v + 0.021 * cos(a + i * 2),
                )
            )

        cloth(
            "Windings",
            wrap,
            34,
            7,
            front,
            lambda u, v: (644 + 28 * sin(tau * u), 1359 - 22 * v - 9 * i),
        )
        b.tube(
            "Binding",
            lambda u: wrap(u, 1),
            lambda t: 0.003,
            coal if i % 3 else soot,
            43,
        )
    for i in range(4):
        a = 0.153 * i
        b.tube(
            "Worn instep",
            lambda u: p
            + q
            @ V(
                (
                    0.079 * sin(pi * (u - 0.5)),
                    -0.261 + 0.037 * i,
                    0.055 + 0.029 * i + 0.023 * sin(pi * u),
                )
            ),
            lambda t: 0.005,
            ash if i == 0 else soot,
            17,
        )
    for limb, end in (("Thigh", "Shin"), ("Shin", "Foot")):
        b.bone = limb + k
        a = points[b.bone]
        c = points[end + k]
        q = Z.rotation_difference((c - a).normalized())

        def leg(u, v):
            w = (
                0.097
                - 0.019 * v
                + 0.005 * sin(14 * pi * u + 16 * v)
                + 0.006 * sin(47 * v + 2 * pi * u)
            )
            return a.lerp(c, v) + q @ V((w * sin(tau * u), -w * cos(tau * u), 0))

        cloth(
            "Trousers",
            leg,
            29,
            31,
            front,
            lambda u, v: (425 + 21 * cos(u * tau), 1169 + 117 * v),
        )
        globe("Knee", a, (0.097, 0.104, 0.098), coal, 13)
# Three different heights of trailing, burned cloth. Pin the shoulder of
# each panel to the cinch while the lower edges brush the shins.
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Hem" + k
    for j in range(3):

        def robe(u, v):
            t = u if s > 0 else 1 - u
            a = s * [-0.035 + pi * 1.051 * t, 0.264 + 2.887 * t, 1.824 + 1.439 * t][j]
            h = (
                [0.55, 0.242, 0.224][j]
                + 0.022 * sin(21 * a)
                + 0.019 * sin(42 * a + j)
                + 0.012 * cos(87 * a)
                + 0.039 * sin(4 * a + j)
                + 0.044 * cos(3 * a) * (1 if j == 0 else -1)
            )
            fold = (
                0.016 * sin(17 * a + v * 2)
                + 0.009 * sin(38 * a - v * 3)
                + 0.004 * cos(63 * a + 5 * v)
            )
            r = 0.255 + 0.19 * (1 - v) ** 1.214 + fold + 0.027 * j + 0.057 * sin(v * pi)
            fit = min(1, max(0, (v - 0.59) * 4.3))
            r = r * (1 - fit) + (0.231 + 0.013 * j + 0.46 * fold) * fit
            return V(
                (
                    r * sin(a),
                    -0.897 * r * cos(a) + 0.071 * t * (1 - v),
                    max(0.203, h) + (1.761 - max(0.203, h)) * v,
                )
            )

        def dye(u, v):
            x, y, z = robe(u, v)
            if j == 0:
                return (456 + 129 * x, 1151 - 479 * v)
            if j == 1:
                return (581 + 29 * sin(u * 6), 1232 - 587 * v)
            return (201 + 624 * u, 992 - 807 * v)

        obj = cloth(
            ("Scorched linen", "Split habit", "Rear mantle")[j],
            robe,
            89,
            42,
            back if j == 2 else front,
            dye,
        )
        g = obj.vertex_groups.new(name="Root")
        for vert in obj.data.vertices:
            w = min(1, max(0, (vert.co.z - 1.021) * 1.84))
            g.add([vert.index], w, "REPLACE")
            obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
        b.tube("Singe", lambda t: robe(t, 0), lambda t: 0.0031, coal, 109)
        for i in range(43):
            p = robe(i / 43, 0)
            line(p, p + V((0.007 * s, 0.007, -rng.uniform(0.004, 0.041))), 0.002, soot)
b.bone = "Spine"


def chest(u, v):
    a = tau * u
    w = 0.233 + 0.114 * sin(2.34 * v) ** 2 - 0.199 * v**11 + 0.008 * cos(18 * a + v * 4)
    return V((w * sin(a), -0.785 * w * cos(a) - 0.019 * v, 1.463 + 0.877 * v))


cloth(
    "Shroud",
    chest,
    73,
    37,
    front,
    lambda u, v: (657 + 21 * sin(tau * u), 554 - 152 * v),
)
profile(
    "Throat",
    V(),
    [
        (2.197, 0.13, 0.139, -0.028),
        (2.314, 0.109, 0.114, -0.03),
        (2.401, 0.112, 0.123, -0.037),
        (2.456, 0.1, 0.114, -0.042),
    ],
    front,
    lambda u, v: (523 + 11 * sin(6 * u), 294 - 32 * v),
)
for j in range(5):

    def collar(u, v):
        a = tau * u
        r = 0.229 - 0.019 * j - 0.021 * v + 0.011 * sin(5 * a + j) + 0.009 * sin(pi * v)
        return V(
            (
                r * sin(a),
                -0.924 * r * cos(a) - 0.031,
                2.179
                + 0.032 * j
                + 0.072 * v
                - 0.04 * cos(a)
                + 0.034 * sin(a + j * 0.842),
            )
        )

    cloth(
        "Cowl",
        collar,
        57,
        12,
        front,
        lambda u, v: (501 + 44 * sin(tau * u), 307 - 28 * v),
    )
    b.tube("Turned edge", lambda t: collar(t, 0.974), lambda t: 0.005, soot, 69)
for s in (-1, 1):
    for j in range(3):

        def belt(t):
            a = t * pi
            return V(
                (
                    s * (0.17 + 0.056 * sin(a) + 0.015 * j),
                    -0.284 * cos(a) - 0.024,
                    2.093 + 0.177 * sin(a) + 0.016 * j,
                )
            )

        b.tube("Harness", belt, lambda t: 0.018, linen if j == 1 else soot, 43)
    for i in range(5):
        globe("Stud", belt(0.61 + 0.063 * i), (0.009, 0.009, 0.009), iron, 11)
# Bring the shoulder straps down to the back cinch. Cross the straps
# behind the spine and pick out their rivets and hand sewn borders.
for s in (-1, 1):
    for j in range(3):

        def brace(t):
            return V(
                (
                    s * (0.182 - 0.327 * t + 0.013 * j),
                    0.251 - 0.028 * t + 0.041 * sin(pi * t),
                    2.11 + 0.015 * j - 0.447 * t,
                )
            )

        b.tube("Crossed harness", brace, lambda t: 0.012, linen if j == 1 else soot, 31)
    for i in range(7):
        globe("Rivet", brace(i / 7) + 0.009 * Y, (0.007, 0.007, 0.007), iron, 11)
b.bone = "Root"
for i in range(9):

    def twist(t):
        a = tau * t
        return V(
            (
                (0.305 + 0.005 * cos(29 * a)) * sin(a),
                -(0.263 + 0.005 * sin(29 * a)) * cos(a),
                1.574 + 0.018 * i + 0.043 * sin(a + i * 0.69),
            )
        )

    b.tube("Hemp", twist, lambda t: 0.016, linen if i % 3 else soot, 127)
b.bone = "Knot"
for s in (-1, 1):
    b.tube(
        "Tangled knot",
        lambda t: points["Knot"]
        + V(
            (0.117 * s * sin(t * pi), 0.026 + 0.014 * cos(11 * t), 0.051 * sin(t * tau))
        ),
        lambda t: 0.016,
        linen,
    )
    b.tube(
        "Trailing cords",
        lambda t: points["Knot"]
        + V(
            (0.019 * s + 0.04 * sin(t * 7), 0.01 + 0.197 * t, -t * (0.344 + s * 0.071))
        ),
        lambda t: 0.014,
        linen,
    )
# The blank clay name tablet. Paint carries through the scorched bevel,
# with a narrow live seam below it and charcoal caught against the rim.
b.bone = "Tablet"


def plate(u, v):
    a = u * tau
    w, d, y = [
        (0.004, 0.003, 0.013),
        (0.186, 0.153, 0.011),
        (0.204, 0.168, -0.001),
        (0.204, 0.168, -0.041),
        (0.19, 0.161, -0.057),
        (0.179, 0.149, -0.056),
        (0.174, 0.144, -0.051),
        (0.002, 0.002, -0.035),
    ][round(v * 7)]
    x, z = sin(a), -cos(a)
    jag = 0.0029 * sin(31 * a) + 0.0018 * sin(71 * a)
    return V(
        (
            (w + jag) * x / max(0.000001, abs(x)) ** 0.784,
            -0.262 + y + jag,
            1.962 + (d + jag) * z / max(0.000001, abs(z)) ** 0.784,
        )
    )


def paint_plate(u, v):
    x, y, z = plate(u, v)
    return 493 + 428 * x, 423 - 426 * (z - 1.962)


cloth("Blank tablet", plate, 182, 7, front, paint_plate)


def flat(u, v):
    return V(
        (
            (u - 0.5) * 0.344,
            -0.321 - 0.002 * sin(u * 23) * cos(v * 31),
            1.962 + (v - 0.5) * 0.281,
        )
    )


cloth(
    "Unwritten face", flat, 31, 24, front, lambda u, v: (421 + 145 * u, 482 - 115 * v)
)
for i in (3, 5):
    b.tube(
        "Burned rim",
        lambda u: plate(u, i / 7),
        lambda t: 0.005,
        iron if i == 3 else soot,
        153,
    )
for i in range(83):
    p = plate(rng.random(), 0.624)
    r = rng.uniform(0.002, 0.009)
    globe("Cinder", p, (r, r, 0.836 * r), cinder if i % 7 == 0 else coal, 9)
for s in (-1, 1):
    for h in (-1, 1):
        globe(
            "Nail",
            V((0.166 * s, -0.317, 1.962 + 0.134 * h)),
            (0.009, 0.012, 0.01),
            iron,
            11,
        )
# A cut bell cuff with its front edge pulled back to the wrist and
# the back corner hanging well below the hand. The shadow is a second
# surface inside the opening. Both layers share the same torn lip.
import harbor_mesh as hems

hems.rig = rig
hems.front = front
charcoal = material("Charcoal lining", (0.022, 0.017, 0.013))
scab = material("Cooled clay", (0.049, 0.034, 0.024))
spall = material("Fired nail", (0.173, 0.126, 0.095))
seam = material("Burnt braid", (0.061, 0.049, 0.038))
# Keep sleeve damage independent from the random stream for the mask.
thread = Random(1081)


def soft(a, b, x):
    return hems.ease((x - a) / (b - a))


for s in (-1, 1):
    k = f".{s}"
    a, c, p = [points[n + k] for n in ("Arm", "Forearm", "Hand")]
    upper, lower, fall = "Arm" + k, "Forearm" + k, "Drape" + k
    hand, fingers = "Hand" + k, "Fingers" + k

    def cloth_weights(v, depth):
        elbow = soft(0.374, 0.633, v)
        lag = soft(0.033, 0.331, depth) * soft(0.67, 0.97, v)
        return [(upper, 1 - elbow), (lower, elbow * (1 - lag)), (fall, elbow * lag)]

    def bell(v, u, inset=0):
        # Use a rounded sleeve head and an uninterrupted grain line.
        angle = tau * u
        sn, cs = sin(angle), cos(angle)
        x, y, z, width, depth = hems.profile(
            [
                (-0.037, -0.014, 0.116, 0.001, 0.001),
                (-0.011, -0.013, 0.079, 0.111, 0.121),
                (0.024, -0.012, -0.021, 0.142, 0.142),
                (0.066, 0.003, -0.193, 0.124, 0.127),
                (0.096, 0.021, -0.332, 0.119, 0.128),
                (0.119, 0.031, -0.465, 0.134, 0.144),
                (0.127, -0.003, -0.546, 0.133, 0.148),
                (0.139, -0.052, -0.641, 0.141, 0.151),
                (0.15, -0.099, -0.75, 0.164, 0.162),
                (0.158, -0.128, -0.837, 0.182, 0.17),
                (0.164, -0.13, -0.891, 0.194, 0.17),
            ],
            v,
        )
        # Long creases at the cap flatten out, then gather into short
        # diagonal folds along the inside of the bent elbow.
        weave = angle * 9 + 2.3 * v + 0.46 * cos(v * 8)
        grain = soft(0, 0.21, v) * (
            0.008 * sin(weave) + 0.004 * sin(angle * 14 - 6 * v)
        )
        wrinkle = (
            0.011 * sin(49 * v + cs * 4 - 2 * angle) * exp(-(((v - 0.59) / 0.19) ** 2))
        )
        fold = grain + wrinkle + 0.004 * sin(17 * angle + 9 * v) * v - inset
        lip = 1.0 - soft(0.09, 0.85, cs - 0.18 * sn)
        trailing = (0.09 + 0.31 * lip + 0.096 * sn - 0.197 * cs) * v**4
        notch = (
            0.009 * sin(angle * 23) + 0.007 * cos(angle * 41) + 0.004 * sin(angle * 76)
        ) * v**19
        center = a + V((s * x, y, z))
        point = center + V(
            (
                s * ((width + fold) * sn + 0.086 * lip * v**4),
                -(depth + fold) * cs,
                -trailing + notch,
            )
        )
        u0 = 655 + 42 * v if s > 0 else 365 - 94 * v
        dye = (
            (u0 + 26 * sn + 19 * cs) / 1024,
            1 - (292 + 486 * v + 61 * lip * v**4 + 13 * cs) / 1536,
        )
        return point, cloth_weights(v, p.z - point.z), dye

    hems.grid(58, 96, bell, front, s == 1)

    def lining(v, u):
        return bell(0.46 + 0.54 * v, u, 0.011 + 0.003 * cos(8 * u * tau))

    hems.grid(23, 96, lining, charcoal, s == -1)

    def turn(v, u):
        side = bell(1, u)
        return side[0].lerp(lining(1, u)[0], v), side[1], (u, v)

    hems.grid(2, 96, turn, seam, s == 1)
    # Continuous rolled edge with broken basting and irregular scorched
    # scallops. The separate drape joint carries the heavy back corner.
    hems.tube(
        lambda t: bell(0.994, t)[0],
        lambda t: 0.004 + 0.0014 * cos(t * tau * 23),
        lambda t: bell(0.994, t)[1],
        seam,
        188,
        6,
    )
    for i in range(51):
        u = (i + 0.21) / 51
        if i % 7 not in (1, 5):

            def stitch(t):
                return bell(0.981 + 0.005 * t, u + t * 0.009, -0.0012)

            hems.tube(
                lambda t: stitch(t)[0], 0.00129, lambda t: stitch(t)[1], ash, 4, 4
            )
        if cos(tau * u) < 0.54:
            point, w, _ = bell(1, u)
            length = thread.uniform(0.01, 0.056)
            hems.tube(
                lambda t: point - Z * length * t + X * 0.004 * sin(t * 5),
                lambda t: 0.0022 * (1 - 0.88 * t),
                w,
                coal,
                7,
                4,
            )
    # Compression folds fade into the upper sleeve under the shoulder seam.
    for i in range(6):
        offset = 0.09 + i * 0.022

        def tuck(t):
            return bell(offset + 0.13 * sin(pi * t), 0.03 + 0.53 * t, -0.002)

        hems.tube(
            lambda t: tuck(t)[0],
            lambda t: 0.0037 * sin(t * pi),
            lambda t: tuck(t)[1],
            seam if i in (0, 4) else front,
            29,
            6,
            lambda t, v: tuck(t)[2],
        )
    hems.tube(
        lambda t: c.lerp(p, t),
        lambda t: 0.071 - 0.023 * t,
        hems.group(lower),
        charcoal,
        17,
        18,
    )
    # The palm tapers towards the wrist. Spread each finger from the
    # knuckle, articulate the last two phalanges with the old finger
    # hinge and expose the bare ember under one chipped nail.
    hw = hems.group(hand)
    fw = hems.group(fingers)

    def palm(t, u):
        z, x, w, d, y = hems.profile(
            [
                (0.064, 0, 0.025, 0.024, 0.014),
                (0.024, 0, 0.047, 0.038, 0.002),
                (-0.015, 0, 0.051, 0.043, -0.012),
                (-0.067, 0, 0.071, 0.039, -0.024),
                (-0.093, 0.002, 0.066, 0.032, -0.027),
                (-0.11, 0.004, 0.048, 0.019, -0.027),
                (-0.115, 0.002, 0.014, 0.011, -0.026),
            ],
            t,
        )
        point = p + V((s * (x + w * sin(u * tau)), y - d * cos(u * tau), z))
        return (
            point,
            hw,
            (
                (266 + 21 * sin(u * tau)) / 1024,
                1 - (753 + 80 * t + 13 * cos(tau * u)) / 1536,
            ),
        )

    hems.grid(22, 26, palm, front, s == 1)

    def scale_bump(o, w, x, y, z, mat):
        hems.oval(o, X * x, Y * y, Z * z, mat, w, 12, 7)

    for j in range(5):
        if j == 4:
            curve = [
                (-0.029, -0.032, -0.011),
                (-0.056, -0.052, -0.045),
                (-0.081, -0.064, -0.076),
                (-0.092, -0.073, -0.114),
                (-0.086, -0.08, -0.143),
                (-0.077, -0.082, -0.154),
            ]
        else:
            x = (j - 1.5) * 0.032
            spread = (j - 1.28) * 0.013
            length = (0.116, 0.143, 0.127, 0.094)[j]
            curve = [
                (x * 0.53, -0.039, 0.006),
                (x * 0.77, -0.052, -0.058),
                (x, -0.042, -0.092),
                (x + spread, -0.057, -0.091 - length * 0.45),
                (x + 1.27 * spread - 0.012, -0.044, -0.091 - length * 0.81),
                (
                    x + 1.15 * spread - 0.022,
                    -0.014 + 0.009 * sin(j * 1.7),
                    -0.091 - length,
                ),
            ]

        def digit(t):
            x, y, z = hems.profile(curve, t)
            return p + V((s * x, y, z))

        def weight(t):
            return hw if j == 4 else hems.mix(hand, fingers, soft(0.32, 0.48, t))

        def radius(t):
            return (
                (0.021 if j == 4 else 0.0168)
                * (0.91 + 0.087 * cos(10 * pi * t) - 0.24 * t)
                * sqrt(max(0.0001, 1 - soft(0.948, 1, t)))
            )

        hems.tube(digit, radius, weight, ash, 31, 11)
        for i in (2, 3, 4):
            t = i / 5
            q = radius(t)
            scale_bump(digit(t), weight(t), 1.01 * q, 0.99 * q, 1.15 * q, ash)
            hems.tube(
                lambda a: digit(t)
                + V(
                    (
                        (a - 0.5) * q * 1.5,
                        -q * (0.97 - 1.32 * (a - 0.5) ** 2),
                        0.0017 * sin(a * 6),
                    )
                ),
                0.00123,
                weight(t),
                scab,
                8,
                5,
            )
        scale_bump(digit(0.93) - Y * 0.009, weight(1), 0.008, 0.005, 0.014, spall)
        scale_bump(digit(0.976) - Y * 0.006, weight(1), 0.006, 0.005, 0.007, coal)
        if j < 4:
            # Thin tendons rise from the back of the hand into the knuckles.
            hems.tube(
                lambda t: digit(0.15 + 0.253 * t) - Y * (0.012 + 0.004 * sin(t * pi)),
                lambda t: 0.0048 * sin(pi * t),
                hw,
                ash,
                14,
                6,
            )
        if j == 1:
            scale_bump(
                digit(0.94) - Y * 0.014, weight(1), 0.0016, 0.0014, 0.0039, cinder
            )
hems.finish("Swept cuffs and hands")

# The original stone face, tilted toward its inscription. Rows measure
# the chin, corners, temples and cranium in the three-quarter painting.
# Map both halves independently to account for the foreshortened cheek.
b.bone = "Head"
pivot = V((0, -0.066, 2.493))
rows = [
    # z, width, depth, y offset, painted x at middle, y, left, right
    (-0.172, 0.013, 0.021, -0.086, 458, 261, 454, 463),
    (-0.163, 0.045, 0.056, -0.059, 457, 256, 439, 474),
    (-0.137, 0.069, 0.08, -0.034, 457, 244, 430, 498),
    (-0.105, 0.093, 0.101, -0.012, 455, 230, 427, 507),
    (-0.069, 0.111, 0.111, -0.004, 448, 216, 418, 511),
    (-0.041, 0.122, 0.119, 0.003, 442, 203, 414, 512),
    (-0.011, 0.128, 0.127, 0.008, 441, 188, 410, 516),
    (0.024, 0.133, 0.139, 0.013, 438, 172, 407, 515),
    (0.066, 0.134, 0.148, 0.023, 438, 147, 406, 501),
    (0.106, 0.126, 0.138, 0.028, 440, 127, 414, 501),
    (0.139, 0.106, 0.114, 0.027, 452, 106, 427, 499),
    (0.166, 0.074, 0.082, 0.021, 461, 91, 445, 497),
    (0.187, 0.036, 0.043, 0.017, 467, 82, 454, 488),
    (0.193, 0, 0, 0.013, 473, 80, 473, 473),
]


def section(z):
    for lo, hi in zip(rows, rows[1:]):
        if z <= hi[0] + 1e-6:
            t = max(0, (z - lo[0]) / (hi[0] - lo[0]))
            return [a * (1 - t) + b * t for a, b in zip(lo[1:], hi[1:])]
    return rows[-1][1:]


def gaussian(x, h, u, v, w, d):
    return exp(-(((x - u) / w) ** 2) - ((h - v) / d) ** 2)


def relief(x, z):
    f = lambda u, v, w, d: gaussian(abs(x), z, u, v, w, d)
    return (
        0.017 * f(0.058, 0.033, 0.038, 0.016)
        - 0.017 * f(0.053, 0.002, 0.038, 0.019)
        + 0.014 * f(0.076, -0.029, 0.029, 0.024)
        - 0.009 * f(0.084, -0.073, 0.031, 0.026)
        + 0.029 * f(0, -0.019, 0.014, 0.069)
        + 0.022 * f(0, -0.053, 0.019, 0.018)
        + 0.014 * f(0.019, -0.057, 0.011, 0.011)
        - 0.008 * f(0, -0.074, 0.008, 0.008)
        + 0.011 * f(0, -0.09, 0.047, 0.026)
        + 0.009 * f(0, -0.141, 0.039, 0.022)
    )


def cranium(a, z):
    w, d, y, *_ = section(z)
    x = w * sin(a)
    return pivot + V((x, y - d * cos(a) - max(0, cos(a)) * relief(x, z), z))


def on_face(x, z):
    return cranium(asin(min(1, max(-1, x / max(0.001, section(z)[0])))), z)


def pigment(a, z):
    w, d, y, c, h, left, right = section(z)
    t = sin(a)
    return (c + t * (right - c if t > 0 else c - left), h - 8 * t)


for rear in (0, 1):

    def scalp(u, v):
        a = (u - 0.5) * pi + pi * rear
        return cranium(a, -0.172 + 0.365 * v)

    def stone(u, v):
        if rear:
            return (479 + 34 * sin(3 * u), 105 + 23 * v + 6 * sin(4 * u))
        return pigment((u - 0.5) * pi, -0.172 + 0.365 * v)

    obj = cloth(
        "Cranial vault" if rear else "Funeral mask",
        scalp,
        56 if rear else 109,
        46 if rear else 111,
        front,
        stone,
    )
    group = obj.vertex_groups.new(name="Jaw")
    for vert in obj.data.vertices:
        x, y, z = vert.co - pivot
        weight = min(1, max(0, (-z - 0.094) * 78)) * min(1, max(0, (-y - 0.013) * 18))
        group.add([vert.index], weight, "REPLACE")
        obj.vertex_groups["Head"].add([vert.index], 1 - weight, "REPLACE")
# Fired lids, fracture edges, relief nostrils and chipped, parted lips.
for s in (-1, 1):

    def eye(t, v):
        x = s * (0.021 + 0.062 * t)
        z = -0.008 + 0.011 * t - 0.006 * sin(pi * t) + v * 0.023 * sin(pi * t)
        return on_face(x, z) - Y * (0.002 + 0.014 * sin(pi * t) * cos(1.47 * v))

    cloth(
        "Lid",
        eye,
        26,
        12,
        front,
        lambda u, v: (
            423 + 14 * (u - 0.5) if s < 0 else 468 + 19 * (u - 0.5),
            182 - 8 * v if s < 0 else 178 - 7 * v,
        ),
    )
    b.tube(
        "Closed eye",
        lambda t: eye(t, 0) - 0.0009 * Y,
        lambda t: 0.0016 * sin(t * pi),
        coal,
        24,
    )
    b.tube(
        "Lower lid", lambda t: eye(t, -0.173), lambda t: 0.0025 * sin(t * pi), ash, 24
    )
    globe(
        "Nostril",
        on_face(0.014 * s, -0.061) - 0.004 * Y,
        (0.007, 0.004, 0.003),
        coal,
        16,
        Q(Y, -0.261 * s),
    )
    p = pivot + V((0.121 * s, 0.006, -0.012))
    globe("Ear", p, (0.017, 0.026, 0.044), ash, 18)
    globe("Concha", p + 0.012 * s * X, (0.008, 0.016, 0.027), soot, 14)
    band("Helix", p + 0.011 * s * X, 0.038, 0.024, 0.005, ash, Q(Y, pi / 2))


def lip(t):
    x = (t - 0.5) * 0.087
    z = -0.095 + 0.007 * abs(t - 0.5) + 0.002 * cos(12 * t)
    return on_face(x, z) - 0.004 * Y


b.tube("Lost name", lip, lambda t: 0.005 * sin(pi * t), coal, 28)
b.tube(
    "Upper lip", lambda t: lip(t) + 0.004 * Z, lambda t: 0.0049 * sin(pi * t), ash, 28
)
for i in range(6):
    globe(
        "Syllable",
        lip(0.29 + i * 0.082) + V((0, 0.001, -0.004)),
        (0.0034, 0.0031, 0.004),
        cinder if i in (1, 4) else salt,
        11,
    )
b.bone = "Jaw"
b.tube(
    "Lower lip", lambda t: lip(t) - 0.006 * Z, lambda t: 0.0068 * sin(pi * t), ash, 28
)
b.bone = "Head"


def split(path):
    for start, end in zip(path, path[1:]):

        def fault(t):
            x = start[0] * (1 - t) + end[0] * t
            z = start[1] * (1 - t) + end[1] * t
            return on_face(x, z) + V((0, -0.0007, 0.001 * cos(20 * t)))

        b.tube("Crack", fault, lambda t: 0.00113 + 0.0004 * sin(15 * t), coal, 19)
        b.tube("Lime", lambda t: fault(t) + 0.002 * Z, lambda t: 0.00071, salt, 17)


split(
    [
        (-0.116, 0.071),
        (-0.061, 0.098),
        (0.026, 0.093),
        (0.066, 0.071),
        (0.104, 0.021),
        (0.111, -0.039),
        (0.083, -0.091),
    ]
)
split([(0.026, 0.093), (0.044, 0.127), (0.037, 0.147), (0.051, 0.161)])
split([(-0.061, 0.098), (-0.053, 0.066), (-0.017, 0.057), (-0.004, 0.028)])
split([(0.056, -0.024), (0.084, -0.047), (0.11, -0.05)])
split([(-0.036, -0.022), (-0.067, -0.049), (-0.057, -0.079), (-0.078, -0.084)])
for i in range(91):
    z = rng.uniform(-0.127, 0.157)
    a = rng.uniform(0.636, 5.52)
    p = cranium(a, z)
    r = rng.uniform(0.001, 0.0034)
    globe("Spall", p, (r, r, r * 0.827), ash if i % 4 else salt, 7)
finish(body, rig, None)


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


counts = dict(Idle=96, Move=38, Attack=70, Hit=22, Victory=72, Yield=58)


def pose(name, t, p, key, beat):
    # The name behind the teeth catches twice per breath.
    rest = sin(p) if name == "Idle" else 0
    catch = beat("Idle", 0.224, 0.259, 0.264, 0.418) + beat(
        "Idle", 0.704, 0.738, 0.756, 0.874
    )
    drift = beat("Idle", 0.286, 0.571, 0.639, 1)
    walk = sin(p) if name == "Move" else 0

    def flurry(a, b, c, d):
        return beat("Attack", a / 70, b / 70, c / 70, d / 70)

    wide = flurry(0, 13, 19, 25)
    tremble = flurry(11, 16, 32, 40) * sin(27 * p)
    left = flurry(19, 25, 25, 32)
    right = flurry(26, 32, 32, 38)
    recoil = flurry(30, 36, 37, 41)
    strike = flurry(36, 41, 42, 51)
    spent = flurry(43, 51, 56, 70)
    hit = beat("Hit", 0, 0.176, 0.215, 0.526)
    twist = beat("Hit", 0.124, 0.405, 0.486, 1)
    read = beat("Victory", 0.037, 0.304, 0.416, 0.687)
    lament = beat("Victory", 0.349, 0.608, 0.706, 0.849)
    silence = beat("Victory", 0.646, 0.927)
    shield = beat("Yield", 0.013, 0.229, 0.323, 0.648)
    sag = beat("Yield", 0.261, 0.683)
    slump = beat("Yield", 0.551, 0.939)
    shift = V(
        (
            0.024 * rest
            + 0.039 * walk
            - 0.086 * left
            + 0.076 * right
            + 0.042 * hit
            - 0.093 * slump,
            0.093 * wide
            - 0.074 * left
            - 0.081 * right
            + 0.051 * recoil
            - 0.147 * strike
            - 0.081 * spent
            + 0.092 * hit
            + 0.069 * sag,
            -0.009 * rest
            - 0.043 * walk**2
            - 0.064 * wide
            - 0.087 * left
            - 0.076 * right
            - 0.119 * strike
            - 0.133 * spent
            - 0.087 * twist
            - 0.045 * read
            - 0.081 * silence
            - 0.196 * sag,
        )
    )
    key("Root", Q(), shift)
    lean = (
        0.041 * rest
        + 0.066 * walk**2
        - 0.194 * wide
        + 0.199 * left
        + 0.181 * right
        - 0.099 * recoil
        + 0.359 * strike
        + 0.466 * spent
        - 0.28 * hit
        + 0.261 * twist
        + 0.208 * read
        - 0.299 * lament
        + 0.123 * silence
        + 0.111 * shield
        + 0.456 * sag
        + 0.162 * slump
    )
    yaw = (
        0.18 * drift
        + 0.136 * walk
        - 0.181 * wide
        + 0.336 * left
        - 0.37 * right
        + 0.047 * tremble
        + 0.109 * strike
        - 0.198 * spent
        + 0.344 * hit
        - 0.15 * twist
        - 0.193 * read
        + 0.216 * lament
        - 0.302 * shield
        + 0.185 * slump
    )
    key(
        "Spine",
        Q(X, lean)
        @ Q(Z, yaw)
        @ Q(
            Y,
            -0.116 * left
            + 0.114 * right
            + 0.043 * walk
            + 0.124 * hit
            - 0.127 * read
            - 0.179 * slump,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            -0.053
            - 0.237 * drift
            - 0.128 * walk
            + 0.199 * wide
            - 0.256 * left
            + 0.401 * right
            - 0.104 * strike
            + 0.192 * spent
            + 0.248 * hit
            + 0.214 * read
            - 0.241 * lament
            - 0.298 * slump,
        )
        @ Q(
            X,
            0.076
            + 0.074 * rest
            - 0.059 * catch
            - 0.168 * wide
            - 0.106 * left
            - 0.177 * right
            - 0.262 * strike
            + 0.244 * spent
            - 0.348 * hit
            + 0.176 * twist
            + 0.386 * read
            - 0.487 * lament
            + 0.261 * silence
            + 0.389 * slump,
        )
        @ Q(
            Y,
            0.14 * drift
            + 0.042 * tremble
            - 0.246 * twist
            + 0.177 * lament
            - 0.148 * sag,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            -0.027 * rest
            - 0.154 * catch
            - 0.041 * walk**2
            - 0.109 * wide
            - 0.073 * tremble
            - 0.131 * left
            - 0.158 * right
            - 0.29 * strike
            - 0.078 * spent
            - 0.223 * hit
            - 0.284 * lament
            - 0.093 * sag,
        ),
    )
    key(
        "Tablet",
        Q(
            X,
            -0.022 * rest
            - 0.049 * walk**2
            - 0.073 * left
            - 0.091 * right
            - 0.21 * strike
            - 0.301 * spent
            - 0.146 * twist
            - 0.053 * read
            - 0.244 * slump,
        )
        @ Q(Y, 0.028 * walk + 0.042 * left - 0.053 * right + 0.079 * slump),
    )
    key(
        "Knot",
        Q(X, 0.132 * walk + 0.124 * wide - 0.143 * strike + 0.172 * hit - 0.132 * sag)
        @ Q(
            Y,
            0.091 * rest
            - 0.176 * left
            + 0.182 * right
            + 0.144 * spent
            - 0.147 * twist
            + 0.183 * lament,
        ),
    )
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.204 * walk)
            + Z * (0.099 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.118 * s, -1, 0)), Q())
        key(
            "Hem" + k,
            Q(
                X,
                -0.091 * s * walk
                - 0.081 * walk**2
                - 0.112 * wide
                - 0.174 * left
                - 0.143 * right
                - 0.173 * strike
                - 0.048 * hit
                - 0.196 * sag
                - 0.126 * twist
                - 0.174 * spent,
            )
            @ Q(
                Y,
                -s
                * (
                    0.039 * wide
                    + 0.064 * left
                    + 0.061 * right
                    + 0.073 * strike
                    + 0.064 * spent
                    + 0.117 * sag
                ),
            ),
            Z
            * (
                0.099 * strike
                + 0.145 * spent
                + 0.238 * sag
                + 0.058 * left
                + 0.058 * right
                + 0.031 * walk**2
                + 0.052 * twist
            ),
        )
        swipe, opposite = (left, right) if s < 0 else (right, left)
        # Lock the elbows out, flick inward twice, rake together and then
        # let the weight of both sleeves carry the shoulders down.
        palm = points["Hand" + k] + V(
            (
                s * (0.017 * rest + 0.037 * drift + 0.029 * walk**2),
                -0.226 * s * walk + 0.016 * rest,
                0.012 * rest + 0.047 * walk**2,
            )
        )
        for weight, point in [
            (wide, (1.175 * s, 0.066, 2.219)),
            (swipe, (0.204 * s, -0.883, 2.071)),
            (opposite, (0.724 * s, -0.208, 1.842)),
            (recoil * (1 if s < 0 else 0.35), (0.716 * s, -0.322, 2.717)),
            (strike, (0.174 * s, -0.898, 2.134)),
            (spent, (0.354 * s, -0.282, 1.372)),
            (hit, (0.614 * s, 0.241, 1.666)),
            (twist, (0.332 * s, -0.396, 1.507)),
            (read, (0.167 * s, -0.398, 1.842)),
            (lament, (0.811 * s, -0.26, 2.634)),
            (silence, (0.252 * s, -0.379, 1.626)),
            (shield, (0.139 * s, -0.413, 2.277)),
            (sag, (0.354 * s, -0.237, 1.399)),
        ]:
            palm = palm.lerp(V(point), weight)
        palm += V((s * 0.019 * tremble, -0.024 * tremble, 0.046 * tremble))
        rotation = Q(
            Y,
            s
            * (
                -1.311 * wide
                + 0.451 * swipe
                - 0.428 * opposite
                + 0.269 * strike
                - 0.383 * hit
                + 0.421 * read
                - 1.884 * lament
                + 0.227 * shield
            ),
        ) @ Q(
            X,
            -0.15 * s * walk
            - 0.127 * wide
            - 1.214 * swipe
            - 0.571 * opposite
            - 1.421 * strike
            - 0.413 * spent
            + 0.284 * hit
            - 1.383 * read
            - 2.511 * shield
            - 0.53 * silence,
        )
        reach(
            key,
            ["Arm" + k, "Forearm" + k, "Hand" + k],
            palm,
            V((s, 0.129, -0.694)),
            rotation,
        )
        key(
            "Fingers" + k,
            Q(
                X,
                0.093 * rest
                + 0.194 * catch
                + 0.179 * walk
                - 0.32 * wide
                + 0.381 * swipe
                + 0.436 * strike
                + 0.274 * spent
                - 0.134 * hit
                + 0.419 * read
                - 0.22 * lament
                + 0.386 * shield,
            ),
        )
        key(
            "Drape" + k,
            Q(
                X,
                0.118 * s * walk
                + 0.164 * wide
                - 0.226 * swipe
                - 0.17 * strike
                + 0.204 * spent
                + 0.246 * hit
                - 0.183 * twist
                + 0.198 * lament
                - 0.176 * sag,
            )
            @ Q(
                Y,
                s
                * (
                    0.343 * wide
                    - 0.242 * swipe
                    + 0.196 * opposite
                    - 0.164 * strike
                    + 0.157 * hit
                    - 0.283 * shield
                ),
            ),
        )


bake(rig, counts.values(), pose)
