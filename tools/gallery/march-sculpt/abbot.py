"""Abbot of Exact Words · Sentence of Ending, Hush Order.
blender -t 1 -b -P abbot.py -- abbot-of-exact-words-rope.glb /tmp/abbot_of_exact_words/model.glb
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

old = bpy.data.objects["geometry_0"]
assert len(old.data.vertices) == 22980
rig = h.rig = old.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH":
        bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.objects.active = rig
rig.name = "Abbot of Exact Words"
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
for bone in list(bones):
    if bone.name != "cowl":
        bones.remove(bone)
F = -Y
rng = random.Random(4145)
rf = rng.uniform
sides = (-1, 1)
root = V((0, 0, 1.694))
bones["cowl"].name = "Root"
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.15
head = V((0, -0.062, 1.846))
crest = V((0, -0.068, 2.114))
jaw = V((0, -0.278, 1.749))
halo = V((0, 0.204, 1.974))
joint("Head", head, crest, "Root")
joint("Brow", head + Z * 0.113, crest, "Head")
joint("Jaw", jaw, jaw + F * 0.091, "Head")
joint("Halo", halo, halo + Z * 0.218, "Root")
for i in range(7):
    x = (i - 3) / 3
    q = jaw + X * 0.178 * x + Y * 0.049 * x * x + Z * 0.021 * x * x
    joint(f"Tooth.{i}", q, q - Z * 0.067, "Jaw")
# Each side is one unbroken length of cord with two solved bends. The
# hands are knots in the length, not the ends of two detached arms.
arms = {}
legs = {}
for s in sides:
    k = f".{s}"
    a = V((s * 0.274, -0.015, 1.717))
    b = V((s * 0.419, 0.172, 1.476))
    c = V((s * 0.443, -0.179, 1.295))
    arms[s] = a, b, c
    ankle = V((s * 0.331, -0.108 * s, 0.212))
    knee = V((s * 0.441, 0.194 - 0.039 * s, 0.743))
    legs[s] = ankle, knee, c
    joint("Shoulder" + k, a, b, "Root")
    joint("Elbow" + k, b, c, "Shoulder" + k)
    joint("Knot" + k, c, c + F * 0.13, "Root")
    joint("Hand" + k, c, c + F * 0.162, "Knot" + k)
    joint("Finger" + k, c + F * 0.146, c + F * 0.207 + Z * 0.089, "Hand" + k)
    joint("Foot" + k, ankle, ankle + F * 0.157 - Z * 0.164, "Root")
    joint("Shin" + k, ankle, knee, "Root")
    joint("Bight" + k, knee, c, "Shin" + k)
    parent = "Knot" + k
    for i in range(4):
        q = c + Y * 0.042 - Z * (0.112 + 0.173 * i) - X * 0.073 * s
        label = f"Stole{s}.{i}"
        joint(label, q, q - Z * 0.173, parent)
        parent = label
bow = []
for i in range(7):
    t = i / 6
    p = (
        legs[-1][0].lerp(legs[1][0], t)
        + Y * (0.361 * sin(pi * t))
        - Z * (0.154 * sin(pi * t))
    )
    bow.append(p)
    joint(f"Loop.{i}", p, p + Z * 0.076, "Root")
tiles = []
for i in range(14):
    a = -1.941 + i * 0.283
    p = halo + V((0.324 * sin(a), 0.018 * sin(a * 2), 0.331 * cos(a)))
    if i == 13:
        p += V((0.087, -0.082, 0.022))
    label = f"Letter.{i}" if i < 13 else "Stop"
    tiles.append((label, p, a if i < 13 else 1.178))
    joint(label, p, p + Z * 0.048, "Halo")
    joint(f"Ink.{i}", p, p + Z * 0.024, label)
h.sculpt()
master = (
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/hush-order/abbot-of-exact-words-v1.png"
)
h.front = feathers = paint("Black sackcloth", master)


def tex(x, y):
    return x / 560, 1 - y / 840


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


hemp = layer("Twisted hemp", 0.649, 0.069)
fiber = layer("Pitch braid", 0.714, 0.103)
stone = layer("Cracked hands", 0.481, 0.109)
ivory = layer("Old ivory", 0.313, 0.181)
linen = layer("Abbatial vestment", 0.681, 0.043)
hood = layer("Chapel cowl", 0.782, 0.026)
slate = layer("Word tablet", 0.581, 0.116)
thread = pbr("Oakum", (0.151, 0.097, 0.054))
dark = pbr("Pitch", (0.033, 0.019, 0.011))
inside = pbr("Unspoken", (0.0027, 0.0025, 0.0031))
black = pbr("Stroke", (0.011, 0.009, 0.008))
grey = pbr("Ash lining", (0.043, 0.038, 0.036))
clay = pbr("Shale", (0.134, 0.101, 0.074))
chalk = pbr("Chalk", (0.312, 0.251, 0.202))
gold = pbr("Old gilt", (0.488, 0.307, 0.146), 0.408, 0.639)
bronze = pbr("Tarnish", (0.184, 0.104, 0.048), 0.527, 0.446)
seam = pbr("Brocade", (0.339, 0.247, 0.144), 0.587, 0.191)
edge = pbr("Worn ivory", (0.598, 0.482, 0.343), 0.367)


def glow(name, c, e):
    m = pbr(name, c, 0.376)
    m.use_nodes = True
    n = m.node_tree.nodes["Principled BSDF"]
    n.inputs["Emission Color"].default_value = (*c, 1)
    n.inputs["Emission Strength"].default_value = e
    return m


fire = glow("Spoken gold", (0.851, 0.427, 0.127), 1.214)
white = glow("Last glint", (0.946, 0.723, 0.454), 2.247)


def arc(points, r, w, m, n=11, k=6):
    tube(lambda t: path(points, t), r, w, m, n, k)


def ring(c, a, b, r, w, m, n=22, k=6):
    tube(lambda v: c + a * cos(v * tau) + b * sin(v * tau), r, w, m, n, k)


def bead(p, r, w, m, n=9):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def frame(curve, steps):
    result = []
    for i in range(steps + 1):
        t = i / steps
        d = (curve(min(1, t + 0.0003)) - curve(max(0, t - 0.0003))).normalized()
        x = d.orthogonal().normalized() if not i else last.rotation_difference(d) @ x
        y = d.cross(x).normalized()
        result.append((x.copy(), y))
        last = d
    return result


def rope(curve, r, w, turns, rows=None, detail=True):
    steps = rows or max(34, int(14 * turns))
    drift = frame(curve, steps)
    tube(curve, r * 0.654, w, dark, steps, 6)
    for j in range(4):
        a0 = tau * j / 4

        def twist(t, skin=0):
            i = min(steps - 1, int(t * steps))
            f = t * steps - i
            a = a0 + t * tau * turns + skin
            n = drift[i][0].lerp(drift[i + 1][0], f) * cos(a) + drift[i][1].lerp(
                drift[i + 1][1], f
            ) * sin(a)
            return curve(t) + n * r * (0.571 + 0.021 * sin(46 * t + j))

        tube(
            twist,
            0.476 * r,
            w,
            hemp if j % 2 == 0 else fiber,
            steps,
            6,
            lambda t, v: tex(
                131 + 5 * cos(v * tau), 541 + 56 * sin(10 * t) + 6 * sin(v * tau)
            ),
        )
        if detail:

            def filament(t):
                p = curve(t)
                d = twist(t, 0.25 * sin(turns * t * 42)) - p
                return p + d * 1.804

            tube(filament, 0.039 * r, w, thread if j % 2 else seam, steps, 3)


def knot(p, r, w, axis):
    x = axis.orthogonal().normalized()
    y = axis.cross(x).normalized()
    for j in range(3):

        def loop(t):
            a = t * tau
            return (
                p
                + (x * cos(a) + y * sin(a)) * r * (0.74 + 0.09 * sin(2 * a + j))
                + axis * (0.336 * r * sin(2 * a + j * 2))
            )

        rope(loop, r * 0.31, w, 4, 47, False)


def influence(t, labels):
    q = t * (len(labels) - 1)
    i = min(len(labels) - 2, int(q))
    return mix(labels[i], labels[i + 1], q - i)


# The grounding strand between the feet recedes in depth. Its lowest
# fibers hang just above the sole and never hover on a second floor.
rope(
    lambda t: path(bow, t),
    0.031,
    lambda t: influence(t, [f"Loop.{j}" for j in range(7)]),
    9.75,
)
# A pitched hood sewn from curved panels opens onto an unoccupied space.
# A rolled binding describes the opening. The lining recedes to the back.
face = group("Head")
jawW = group("Jaw")


def rim(t, a):
    x = sin(a)
    z = cos(a)
    d, y, w, hgt = profile(
        [
            (0.192, 0.033, 0.201, 0.226),
            (0.153, 0.022, 0.194, 0.221),
            (0.049, 0.026, 0.184, 0.212),
            (-0.052, 0.036, 0.166, 0.194),
            (-0.115, 0.043, 0.132, 0.143),
            (-0.148, 0.038, 0.089, 0.104),
            (-0.166, 0.024, 0.003, 0.004),
        ],
        t,
    )
    shape = 0.884 - 0.171 * z + 0.066 * cos(a * 3) + 0.011 * sin(41 * a + 3 * t)
    q = head + V(
        (
            w * shape * x,
            -d + 0.056 * x * x * 0.83 + 0.017 * cos(3 * a + 2 * t),
            y + hgt * z,
        )
    )
    q.z += 0.031 * sin(a * 2 + 0.711) * (1 - t)
    return (
        q,
        mix("Head", "Brow", ease((z - 0.076) / 0.823)),
        tex(276 + 19 * sin(a), 279 + 4 * cos(11 * t) - 3 * cos(a)),
    )


# Only the inside is ink dark. Inner rings run in opposite winding.
grid(51, 54, lambda t, v: rim(t, tau * v), hood)


def lining(t, v):
    q, w, _ = rim(t, v * tau)
    return head + (q - head) * (0.933 + 0.048 * (1 - t)) - F * 0.007, w, (0.5, 0.5)


grid(38, 45, lining, inside, True)
for i in range(9):
    a = i * tau / 9
    tube(lambda t: rim(t, a)[0], 0.0026, lambda t: rim(t, a)[1], grey, 22, 4)
tube(lambda v: rim(0, v * tau)[0], 0.013, lambda v: rim(0, v * tau)[1], grey, 68, 7)
for s in sides:
    k = f".{s}"
    a, b, c = arms[s]
    u, v, _ = legs[s]

    def edging(t):
        angle = t * 1.651 * s
        q = rim(0.022, angle)[0] + F * 0.006
        return q.lerp(a, ease((t - 0.671) / 0.329))

    def bind_edge(t):
        # The hood can turn independently of both shoulder braids. Pin
        # each lower end in the shoulder socket throughout the turn.
        if t < 0.741:
            return mix("Head", "Brow", 1 - ease((t - 0.291) / 0.45))
        return mix("Head", "Root", ease((t - 0.741) / 0.259))

    rope(edging, 0.023, bind_edge, 6.179)
    arc(
        [head + X * 0.137 * s + Z * 0.039, a + Y * 0.067, a + Y * 0.087 - Z * 0.063],
        0.026,
        lambda t: mix("Head", "Shoulder" + k, ease(t / 0.568)),
        grey,
    )
    if s == 1:
        knot(edging(0.798), 0.049, bind_edge(0.798), Y)

    def cord(t):
        return path(
            [
                a,
                a.lerp(b, 0.427) + X * 0.046 * s,
                b,
                b.lerp(c, 0.603) + X * 0.023 * s,
                c,
            ],
            t,
        )

    def bend(t):
        if t < 0.573:
            return mix("Shoulder" + k, "Elbow" + k, ease((t - 0.386) / 0.187))
        return mix("Elbow" + k, "Knot" + k, ease((t - 0.862) / 0.138))

    rope(cord, 0.037, bend, 7.616)

    def leg(t):
        return path(
            [
                u,
                u.lerp(v, 0.512) + X * 0.021 * s,
                v,
                v.lerp(c, 0.538) + X * 0.021 * s,
                c,
            ],
            t,
        )

    def weight(t):
        if t < 0.54:
            return mix("Shin" + k, "Bight" + k, ease((t - 0.401) / 0.139))
        return mix("Bight" + k, "Knot" + k, ease((t - 0.91) / 0.09))

    rope(leg, 0.034, weight, 12.731)
    knot(c, 0.091, group("Knot" + k), F)
    knot(u, 0.069, group("Foot" + k), Z)


# A torn, flaring strip makes the lower lip; the seven incisors lift to
# speak without filling the empty space behind the hood.
def bib(t, v):
    a = tau * v
    d = 0.196 + 0.036 * t
    p = head + V(
        (
            d * sin(a),
            0.026 - 0.147 * cos(a),
            -0.101 - t * (0.099 + 0.007 * sin(a * 11) + 0.012 * cos(a * 15)),
        )
    )
    p.y -= max(0, cos(a)) * 0.048 * t + 0.006 * sin(18 * a + t * 7)
    return p, jawW, tex(257 + 33 * sin(a), 266 + 18 * t)


grid(14, 53, bib, hood, True)


def gums(t):
    x = t * 2 - 1
    return jaw + X * 0.198 * x + Y * 0.052 * x * x + Z * 0.021 * x * x


tube(
    gums,
    0.014,
    jawW,
    ivory,
    36,
    10,
    lambda t, v: tex(258 + 16 * t, 237 + 2 * sin(tau * v)),
)
for i in range(7):
    x = (i - 3) / 3
    p = gums(0.5 + 0.45 * x)
    w = group(f"Tooth.{i}")
    r = 0.023 + 0.002 * cos(i)

    def fang(t):
        return (
            p
            - Z * t * (0.101 - 0.028 * abs(x))
            + F * 0.024 * sin(2.132 * t)
            - X * x * 0.012 * t
        )

    tube(
        fang,
        lambda t: r * (1 - t**1.587) + 0.0004,
        w,
        ivory,
        17,
        11,
        lambda t, v: tex(266 + 5 * cos(v * tau), 239 + 22 * t),
    )
    tube(
        lambda t: fang(t) + (X * 0.406 + F * 0.907) * r * (1 - t**1.587),
        lambda t: 0.0014 * (1 - t),
        w,
        edge,
        12,
        4,
    )
    ring(p - Z * 0.009, X * r, Y * r, 0.003, w, bronze)
for s in sides:
    k = f".{s}"
    a, b, c = arms[s]
    w = group("Hand" + k)
    palm = c + F * 0.104
    oval(palm, X * 0.069, F * 0.081, Z * 0.047, stone, w, 23, 13, tex(124, 374))
    oval(
        palm + F * 0.012 - X * 0.041 * s,
        X * 0.033,
        F * 0.059,
        Z * 0.039,
        stone,
        w,
        17,
        11,
        tex(122, 368),
    )
    for i in range(5):
        thumb = i == 0
        d = i - 2.5
        q = (
            palm
            + X * s * (-0.052 if thumb else d * 0.031)
            + F * (0.001 if thumb else 0.053 - 0.012 * d * d)
        )
        bone = w if thumb else group("Finger" + k)
        if thumb:
            points = [
                q,
                q - X * s * 0.024 + Z * 0.051,
                q - X * s * 0.041 + F * 0.021 + Z * 0.094,
                q - X * s * 0.035 + F * 0.049 + Z * 0.117,
            ]
        else:
            l = 0.102 - 0.019 * abs(d - 0.19)
            points = [
                q,
                q + F * 0.038 + X * s * 0.014 * d + Z * l * 0.225,
                q + F * 0.047 + X * s * 0.021 * d + Z * l * 0.704,
                q + F * 0.031 + X * s * 0.027 * d + Z * l,
            ]
            arc(
                [c + F * 0.052, palm + X * s * d * 0.021 - Z * 0.033, q],
                0.0087,
                w,
                clay,
            )
        for j, (u, v) in enumerate(zip(points, points[1:])):
            r = 0.0195 - 0.0021 * j + 0.003 * thumb
            tube(
                lambda t: u.lerp(v, t),
                lambda t: r * (0.95 - 0.067 * sin(pi * t)),
                bone,
                stone,
                7,
                9,
                lambda t, a: tex(117 + 5 * t, 364 + 9 * cos(a * tau)),
            )
            oval(u, X * r, F * r, Z * r, stone, bone, 11, 6, tex(127, 374))
            if j == 1:
                n = (v - u).normalized()
                y = n.cross(X).normalized()
                ring(
                    u,
                    n.cross(y) * r,
                    y * r,
                    0.0016,
                    bone,
                    bronze if i == 4 else clay,
                    12,
                    4,
                )
        bead(points[-1], 0.014, bone, clay)
        oval(
            points[-1] + F * 0.009 - Z * 0.007,
            X * 0.011,
            Y * 0.006,
            Z * 0.016,
            chalk,
            bone,
            11,
            6,
        )
    for j in range(3):
        arc(
            [
                palm + X * 0.037 * s + F * 0.009 * j + Z * 0.027,
                palm + F * 0.009 * j + Z * 0.046,
                palm - X * 0.041 * s + F * 0.009 * j + Z * 0.035,
            ],
            0.0017,
            w,
            grey,
        )
    # The heels hang inside the ankle knot. The forefoot bears weight,
    # with a slanted instep, high arch, separate joints and five nails.
    p = legs[s][0]
    w = group("Foot" + k)
    aim = (F + X * 0.449 * s).normalized()
    x = Z.cross(aim)

    def instep(t, v):
        a = tau * v
        d, z, l, r = profile(
            [
                (-0.086, 0.121, 0.001, 0.001),
                (-0.058, 0.126, 0.045, 0.056),
                (0.004, 0.135, 0.051, 0.08),
                (0.057, 0.095, 0.048, 0.069),
                (0.116, 0.066, 0.062, 0.059),
                (0.177, 0.043, 0.067, 0.043),
                (0.212, 0.037, 0.051, 0.033),
                (0.224, 0.028, 0.001, 0.001),
            ],
            t,
        )
        return (
            p + aim * d + x * l * sin(a) + Z * (z + r * cos(a) - p.z),
            w,
            tex(183 - 28 * t + 4 * sin(a), 749 + 41 * t + 9 * cos(a)),
        )

    grid(38, 27, instep, stone, True)
    oval(
        p - Z * 0.048, X * 0.042, F * 0.044, Z * 0.081, stone, w, 16, 11, tex(177, 739)
    )
    for j in range(5):
        d = j - 2
        q = p + x * d * 0.025 * s + aim * (0.221 - 0.009 * d) - Z * 0.188
        oval(
            q,
            x * (0.014 - 0.0012 * d),
            aim * (0.042 - 0.004 * d),
            Z * 0.024,
            stone,
            w,
            15,
            8,
            tex(151, 803),
        )
        oval(
            q + aim * 0.025 + Z * 0.016,
            x * 0.011,
            aim * 0.018,
            Z * 0.007,
            chalk,
            w,
            11,
            6,
        )
        arc(
            [
                p + Z * 0.009,
                p + x * d * 0.016 * s + aim * 0.091 - Z * 0.079,
                q + Z * 0.019,
            ],
            0.0056,
            w,
            clay,
        )
    # Rows of overlapping canon straps and thin gold fringes.
    for i in range(5):
        offset = i * 0.039

        def mantle(t, v):
            d = offset + t * 0.049
            a = v * 4.636 - 1.988
            q = arms[s][0].lerp(b, d * 1.273) + X * s * (0.021 + 0.021 * sin(d * 9))
            q += Y * 0.092 * sin(a) + Z * 0.081 * cos(a) + X * s * 0.031 * cos(a)
            q -= Z * (0.121 + 0.017 * sin(41 * t + i)) * abs(v * 2 - 1) ** 5
            return q, group("Shoulder" + k), tex(176 + 7 * t, 244 + 23 * v)

        grid(9, 18, mantle, linen, s < 0)
        tube(lambda t: mantle(0.954, t)[0], 0.0027, group("Shoulder" + k), gold, 19, 4)
        for j in range(4):
            q, w, _ = mantle(rf(0, 1), 0)
            arc(
                [q, q - Z * 0.023 + X * 0.002, q - Z * rf(0.041, 0.084)],
                0.0018,
                w,
                seam,
                6,
                3,
            )

    def banner(t, v):
        d = v * 2 - 1
        l = 0.69 + 0.049 * sin(18 * v) * t**5 + 0.086 * v
        q = (
            c
            + Y * (0.033 + 0.224 * t + 0.027 * sin(11 * v + 8 * t))
            + X * s * (-0.083 + d * (0.058 + 0.021 * t) + 0.057 * t * t)
            - Z * (0.083 + l * t)
        )
        wt = influence(t, [f"Stole{s}.{j}" for j in range(4)])
        return q, wt, tex(162 + 12 * d, 464 + 137 * t)

    grid(52, 24, banner, linen, s < 0)
    arc(
        [
            c,
            c - X * s * 0.04 + Y * 0.023 - Z * 0.05,
            banner(0, 0.5)[0],
            banner(0.058, 0.5)[0],
        ],
        0.017,
        group("Knot" + k),
        bronze,
    )
    bead(banner(0.03, 0.5)[0] + F * 0.012, 0.013, group("Knot" + k), gold)
    for v in [0.024, 0.241, 0.573, 0.927]:
        tube(
            lambda t: banner(t, v)[0],
            0.0023,
            lambda t: banner(t, v)[1],
            gold if v < 0.5 else bronze,
            46,
            4,
        )
    for j in range(23):
        p, w, _ = banner(1, j / 23)
        arc(
            [p, p - Z * 0.039 + Y * 0.012, p - Z * rf(0.046, 0.118) + Y * 0.033],
            0.00134,
            w,
            seam,
            6,
            3,
        )
# Blackletter strokes cut through thirteen raised stones and the final
# punctuation. The matching hot inlay lifts to the surface as each word
# is pronounced, then recedes. Characters remain legible in profile turns.
letters = {
    "B": [
        [(-1, -1), (-1, 1), (0.5, 1), (1, 0.63), (1, 0.29), (0.5, 0), (-1, 0)],
        [(0.5, 0), (1, -0.28), (1, -0.69), (0.5, -1), (-1, -1)],
    ],
    "E": [[(1, -1), (-1, -1), (-1, 1), (1, 1)], [(-1, 0.06), (0.61, 0.06)]],
    "S": [
        [
            (1, 0.79),
            (0.53, 1),
            (-0.51, 1),
            (-1, 0.651),
            (-1, 0.253),
            (0.91, -0.26),
            (1, -0.67),
            (0.426, -1),
            (-0.481, -1),
            (-1, -0.713),
        ]
    ],
    "T": [[(-1, 1), (1, 1)], [(0, 1), (0, -1)]],
    "I": [[(-0.69, 1), (0.69, 1)], [(0, 1), (0, -1)], [(-0.69, -1), (0.69, -1)]],
    "L": [[(-1, 1), (-1, -1), (1, -1)]],
    "A": [[(-1, -1), (0, 1), (1, -1)], [(-0.61, -0.24), (0.61, -0.24)]],
    "N": [[(-1, -1), (-1, 1), (1, -1), (1, 1)]],
    "D": [[(-1, -1), (-1, 1), (0.19, 1), (1, 0.45), (1, -0.49), (0.2, -1), (-1, -1)]],
    "O": [
        [
            (-1, -0.56),
            (-1, 0.56),
            (-0.5, 1),
            (0.5, 1),
            (1, 0.56),
            (1, -0.56),
            (0.5, -1),
            (-0.5, -1),
            (-1, -0.56),
        ]
    ],
    "W": [[(-1, 1), (-0.52, -1), (0, 0.286), (0.52, -1), (1, 1)]],
}
for i, (label, p, a) in enumerate(tiles):
    glyph = "BESTILLANDBOW."[i]
    w = group(label)
    light = group(f"Ink.{i}")
    x = X * cos(a) - Z * sin(a)
    y = X * sin(a) + Z * cos(a)

    def rounded(t, v):
        d, r = profile(
            [
                (-0.026, 0.005),
                (-0.026, 0.847),
                (-0.019, 1),
                (0.021, 1),
                (0.027, 0.897),
                (0.027, 0.003),
            ],
            t,
        )
        b = tau * v

        def curve(g):
            return g * abs(g) ** -0.691 if abs(g) > 1e-6 else 0

        return (
            p + F * d + r * (x * 0.041 * curve(cos(b)) + y * 0.032 * curve(sin(b))),
            w,
            tex(280 + 13 * cos(b), 41 + 8 * sin(b)),
        )

    grid(21, 25, rounded, slate)
    for t in [0.218, 0.753]:
        tube(lambda v: rounded(t, v)[0], 0.0019, w, bronze, 31, 4)
    for j in range(3):
        bead(p + Y * 0.025 + x * 0.021 * (j - 1), 0.0048, w, clay)
    if glyph == ".":
        oval(p + F * 0.026, x * 0.011, y * 0.011, F * 0.003, black, w)
        oval(p + F * 0.017, x * 0.013, y * 0.013, F * 0.003, white, light)
    else:
        for chain in letters[glyph]:
            for d, r, wt, m in [
                (0.027, 0.0034, w, black),
                (0.017, 0.0031, light, fire),
            ]:
                points = [p + x * u * 0.013 + y * v * 0.018 + F * d for u, v in chain]
                for b, c in zip(points, points[1:]):
                    tube(lambda t: b.lerp(c, t), r, wt, m, 3, 5)
                for q in points:
                    bead(q, r, wt, m, 6)
    tube(lambda v: rounded(0.806, v)[0] - F * 0.009, 0.0029, light, fire, 27, 5)
for p in h.verts:
    p.z = max(0.0004, p.z)
h.finish("Sentence of Ending")
counts = {"Idle": 90, "Move": 36, "Attack": 88, "Hit": 22, "Victory": 80, "Yield": 60}


def pose(name, t, p, key, beat):
    f = round(counts[name] * t)

    def cast(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    idle = name == "Idle"
    move = name == "Move"
    breath = idle * sin(p)
    mark = beat("Idle", 0.106, 0.248, 0.496, 0.76)
    listen = beat("Idle", 0.412, 0.571, 0.676, 0.819)
    sway = move * sin(p)
    bob = move * sin(2 * p)
    command = sum(cast(u - 4, u, u + 1, u + 5) for u in [6, 12, 19, 26])
    tense = cast(0, 18, 24, 35)
    draw = cast(17, 29, 30, 41)
    lean = cast(25, 41, 43, 69)
    point = cast(31, 41, 42, 55)
    echo = cast(43, 55, 57, 71)
    settle = cast(59, 71, 73, 86)
    recoil = beat("Hit", 0, 0.106, 0.173, 0.481)
    sting = beat("Hit", 0.117, 0.362, 0.517, 0.98)
    rise = beat("Victory", 0.029, 0.34, 0.669, 0.941)
    cry = beat("Victory", 0.14, 0.309, 0.406, 0.544) + beat(
        "Victory", 0.519, 0.644, 0.731, 0.845
    )
    kneel = beat("Yield", 0.018, 0.612)
    fallen = beat("Yield", 0.414, 0.911)
    shift = V(
        (
            0.019 * breath
            + 0.038 * mark
            + 0.071 * sway
            - 0.056 * tense
            + 0.096 * draw
            - 0.031 * point
            - 0.064 * echo
            + 0.122 * recoil
            - 0.059 * sting
            + 0.037 * cry
            + 0.048 * kneel,
            0.012 * breath
            + 0.041 * mark
            + 0.036 * bob
            + 0.046 * tense
            + 0.094 * draw
            - 0.417 * lean
            + 0.041 * echo
            + 0.121 * recoil
            - 0.079 * sting
            + 0.033 * rise
            - 0.193 * kneel
            - 0.119 * fallen,
            0.022 * breath
            - 0.036 * listen
            - 0.068 * move
            + 0.043 * bob
            - 0.106 * tense
            + 0.084 * draw
            - 0.182 * lean
            - 0.057 * point
            + 0.028 * echo
            - 0.061 * settle
            + 0.016 * recoil
            - 0.196 * sting
            + 0.071 * rise
            + 0.026 * cry
            - 0.385 * kneel
            - 0.101 * fallen,
        )
    )
    yaw = (
        0.117 * mark
        - 0.142 * sway
        - 0.113 * tense
        + 0.206 * draw
        - 0.196 * point
        + 0.077 * echo
        + 0.361 * recoil
        - 0.2 * sting
        + 0.136 * cry
        + 0.161 * kneel
    )
    pitch = (
        0.019 * breath
        + 0.078 * move
        + 0.029 * bob
        + 0.037 * command
        + 0.098 * tense
        - 0.073 * draw
        + 0.163 * lean
        - 0.094 * echo
        + 0.074 * settle
        - 0.086 * recoil
        + 0.134 * sting
        - 0.075 * rise
        + 0.139 * kneel
        + 0.117 * fallen
    )
    roll = (
        0.037 * listen
        - 0.059 * sway
        + 0.063 * tense
        - 0.118 * draw
        + 0.121 * echo
        + 0.177 * recoil
        - 0.109 * sting
        + 0.079 * cry
        - 0.133 * kneel
    )
    rootQ = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, roll)
    key("Root", rootQ, shift)
    # The cowl turns toward an unheard reply. The upper fold and the row
    # of incisors separate in successive syllables before the last word.
    turn = (
        0.387 * mark
        - 0.289 * listen
        + 0.179 * sway
        - 0.246 * tense
        + 0.492 * draw
        + 0.142 * point
        - 0.237 * echo
        + 0.241 * recoil
        - 0.174 * sting
        - 0.281 * cry
        + 0.117 * fallen
    )
    nod = (
        0.064 * breath
        + 0.116 * mark
        + 0.063 * bob
        + 0.108 * command
        - 0.212 * draw
        + 0.119 * point
        + 0.216 * echo
        - 0.283 * recoil
        + 0.213 * sting
        - 0.136 * rise
        - 0.278 * cry
        + 0.307 * kneel
        + 0.271 * fallen
    )
    key(
        "Head",
        Q(Z, turn)
        @ Q(X, nod)
        @ Q(
            Y,
            0.242 * listen
            + 0.059 * sway
            + 0.206 * draw
            - 0.171 * echo
            - 0.19 * sting
            + 0.196 * cry
            - 0.341 * fallen,
        ),
    )
    gape = (
        0.104 * breath
        - 0.231 * listen
        + 0.087 * bob
        + 0.493 * command
        + 0.346 * draw
        + 0.764 * point
        - 0.178 * echo
        + 0.131 * settle
        + 0.392 * recoil
        - 0.168 * sting
        + 0.653 * cry
        - 0.246 * kneel
        - 0.127 * fallen
    )
    key(
        "Brow",
        Q(X, -gape * 0.279)
        @ Q(
            Y,
            0.067 * breath
            + 0.087 * listen
            - 0.094 * command
            + 0.079 * point
            - 0.086 * recoil
            + 0.134 * cry
            + 0.236 * fallen,
        ),
        Z * 0.038 * gape,
    )
    key("Jaw", Q(X, gape * 0.161), -Z * 0.026 * gape)
    for i in range(7):
        pulse = cast(2 + 3 * i, 5 + 3 * i, 6 + 3 * i, 10 + 3 * i)
        key(
            f"Tooth.{i}",
            Q(Y, (3 - i) * 0.061 * gape)
            @ Q(X, -0.274 * gape + 0.059 * move * sin(p + i)),
            Z * (0.022 * pulse - 0.007 * gape + 0.004 * idle * sin(2 * p + i)),
        )
    # The break in the nimbus is a literal full stop. Each word takes
    # light on its own beat. The detached stop leads the end of the cast.
    haloQ = (
        Q(Z, 0.269 * yaw)
        @ Q(
            X,
            0.137 * listen
            - 0.081 * draw
            + 0.133 * point
            - 0.14 * recoil
            + 0.164 * sting
            + 0.129 * rise
            + 0.47 * fallen,
        )
        @ Q(
            Y,
            0.081 * breath
            + 0.096 * sway
            + 0.147 * tense
            - 0.217 * draw
            + 0.137 * echo
            + 0.327 * recoil
            - 0.147 * sting
            + 0.137 * cry
            - 0.338 * kneel,
        )
    )
    drift = (
        Z
        * (0.012 * breath + 0.043 * tense + 0.073 * draw + 0.11 * rise - 0.027 * kneel)
        + Y * 0.041 * fallen
    )
    key("Halo", rootQ.inverted() @ haloQ, rootQ.inverted() @ drift)
    center = root + shift + rootQ @ (halo - root) + drift
    for i, (label, home, angle) in enumerate(tiles):
        start = 6 if i < 2 else 12 if i < 7 else 19 if i < 10 else 26 if i < 13 else 32
        lit = cast(start - 1, start, 47 + i * 0.431, 54 + i * 0.431) + rise
        amplitude = cast(start - 3, start, start + 1, start + 7)
        ray = home - halo
        local = ray.normalized() * (
            0.018 * amplitude
            + 0.031 * draw
            + 0.008 * idle * sin(p + i * 0.541)
            + 0.013 * move * sin(2 * p - 0.61 * i)
            + 0.047 * rise
            + 0.023 * cry
        )
        local += F * (
            0.057 * amplitude
            + 0.046 * lit
            + 0.041 * sin(i * 2) * recoil
            + 0.059 * fallen * sin(i)
        )
        rot = Q(
            Y,
            0.116 * amplitude
            + 0.197 * recoil
            + 0.13 * cry
            + 0.34 * fallen * cos(i * 7),
        ) @ Q(X, 0.073 * command + 0.069 * bob - 0.271 * fallen)
        if label == "Stop":
            loose = cast(21, 31, 32, 42)
            flight = cast(31, 43, 43, 61)
            turnback = cast(45, 53, 59, 72)
            end = center + haloQ @ (ray + local)
            end += V(
                (
                    0.11 * loose - 0.168 * turnback,
                    -0.423 * loose - 0.24 * turnback,
                    -0.338 * loose + 0.157 * turnback,
                )
            )
            end = end.lerp(V((0, -2.181, 1.146)), flight)
            end += X * 0.187 * sin(pi * flight) + Z * 0.076 * sin(pi * flight)
            local = haloQ.inverted() @ (end - center) - ray
            rot = Q(Y, flight * tau * 1.56 - 0.214 * loose + 0.163 * turnback) @ Q(
                X, -0.189 * flight + 0.457 * turnback
            )
            b = rig.pose.bones[label]
            b.scale = (1 + 1.224 * flight + 0.231 * loose + 0.321 * cry,) * 3
            b.keyframe_insert("scale", frame=f)
        key(label, rot, local)
        key(f"Ink.{i}", Q(), F * 0.014 * lit)
    soles = {}
    for s in sides:
        k = f".{s}"
        u, v, c = legs[s]
        a, b, c = arms[s]
        phase = (t + (0.5 if s > 0 else 0)) % 1
        swing = move * min(1, phase / 0.432)
        stance = move * max(0, (phase - 0.432) / 0.568)
        step = move * (ease(swing) - stance - 0.5)
        lift = move * sin(pi * swing) ** 2
        forward = (s == 1) * cast(23, 33, 57, 69)
        raised = (s == 1) * sin(pi * forward) ** 2
        target = (
            u
            + F * (0.442 * step + 0.292 * forward)
            + Z * (0.112 * lift + 0.108 * raised)
            + X * 0.039 * s * (lift + raised)
        )
        footQ = Q(X, -0.137 * lift - 0.153 * raised) @ Q(Z, 0.039 * lift * s)
        key(
            "Foot" + k,
            rootQ.inverted() @ footQ,
            rootQ.inverted() @ (target - root - shift) - (u - root),
        )
        soles[s] = target
        shoulder = root + shift + rootQ @ (a - root)
        palm = V(
            (
                s
                * (
                    0.451
                    + 0.044 * breath
                    + 0.112 * listen
                    + 0.074 * move
                    + 0.035 * command
                    - 0.131 * tense
                    + 0.116 * draw
                    - 0.199 * point
                    + 0.078 * echo
                    - 0.051 * settle
                    + 0.079 * recoil
                    - 0.11 * sting
                    + 0.371 * rise
                    - 0.118 * kneel
                ),
                -0.184
                + 0.023 * breath
                - 0.167 * mark * s
                + 0.126 * s * sway
                - 0.137 * command
                - 0.144 * tense
                + 0.071 * draw * s
                - 0.676 * lean
                - 0.113 * point
                + 0.241 * echo
                + 0.182 * recoil
                - 0.218 * sting
                + 0.174 * rise
                + 0.062 * cry
                - 0.186 * kneel,
                1.292
                + 0.031 * breath
                + 0.149 * mark * s
                + 0.106 * listen
                + 0.109 * move
                + 0.067 * roll * s
                + 0.141 * command
                + 0.081 * tense
                + 0.211 * draw
                + 0.163 * point
                - 0.164 * echo
                + 0.052 * settle
                + 0.069 * recoil * s
                - 0.146 * sting
                + 0.312 * rise
                + 0.139 * cry
                - 0.403 * kneel
                - 0.149 * fallen,
            )
        )
        # Keep the wrist knot reachable by both ends of the loop.
        for _ in range(4):
            for origin, length in [
                (shoulder, (a - b).length + (b - c).length),
                (target, (u - v).length + (v - c).length),
            ]:
                if (palm - origin).length > length - 0.004:
                    palm = origin + (palm - origin).normalized() * (length - 0.004)
        top, lo, extra = solve(
            a, b, c, shoulder, palm, Y * 0.76 + X * s * 0.713 - Z * 0.317
        )
        key("Shoulder" + k, rootQ.inverted() @ top, rootQ.inverted() @ extra)
        key("Elbow" + k, top.inverted() @ lo)
        shin, bight, offset = solve(u, v, c, target, palm, Y + 0.113 * s * X)
        key(
            "Shin" + k,
            rootQ.inverted() @ shin,
            rootQ.inverted() @ (target + offset - root - shift) - (u - root),
        )
        key("Bight" + k, shin.inverted() @ bight)
        knotQ = Q(Z, 0.51 * yaw) @ Q(
            X,
            0.126 * breath
            - 0.137 * command
            + 0.133 * lean
            - 0.216 * recoil
            + 0.109 * cry
            + 0.173 * kneel,
        )
        key(
            "Knot" + k,
            rootQ.inverted() @ knotQ,
            rootQ.inverted() @ (palm - root - shift) - (c - root),
        )
        handQ = (
            Q(
                Z,
                s
                * (
                    0.136
                    + 0.093 * breath
                    + 0.257 * mark
                    - 0.136 * command
                    - 0.179 * tense
                    + 0.226 * draw
                    - 0.287 * point
                    + 0.197 * echo
                    + 0.247 * recoil
                    + 0.611 * rise
                    + 0.257 * fallen
                ),
            )
            @ Q(
                X,
                0.103 * breath
                - 0.209 * listen
                + 0.291 * move
                - 0.296 * command
                - 0.263 * tense
                - 0.719 * draw
                + 0.438 * point
                + 0.259 * echo
                + 0.37 * recoil
                + 0.11 * sting
                - 0.438 * rise
                - 0.137 * cry
                + 0.897 * kneel
                + 0.311 * fallen,
            )
            @ Q(
                Y,
                s
                * (
                    0.231 * breath
                    + 0.329 * listen
                    + 0.316 * command
                    - 0.314 * draw
                    + 0.652 * point
                    + 0.449 * recoil
                    - 0.52 * rise
                    + 0.327 * fallen
                ),
            )
        )
        key("Hand" + k, knotQ.inverted() @ handQ)
        key(
            "Finger" + k,
            Q(
                X,
                -0.236 * breath
                - 0.409 * mark
                - 0.27 * move
                - 0.416 * command
                - 0.344 * tense
                - 0.266 * draw
                + 0.316 * point
                - 0.352 * echo
                - 0.336 * recoil
                - 0.31 * sting
                + 0.279 * rise
                - 0.641 * fallen,
            ),
        )
        prev = knotQ
        for i in range(4):
            phase = p - 0.431 * i + 0.47 * s
            q = Q(
                X,
                0.096 * idle * sin(phase)
                + 0.194 * move * sin(2 * phase)
                + 0.161 * move
                + 0.139 * tense
                - 0.196 * draw
                + 0.514 * lean
                - 0.428 * echo
                + 0.177 * settle
                - 0.187 * recoil
                + 0.134 * sting
                + 0.273 * cry
                + 0.649 * kneel
                + 0.171 * fallen,
            ) @ Q(
                Y,
                s
                * (
                    0.11 * idle * cos(phase)
                    + 0.217 * move * cos(phase)
                    + 0.05 * command
                    - 0.186 * draw
                    + 0.211 * point
                    - 0.211 * echo
                    + 0.177 * recoil
                    - 0.337 * rise
                    - 0.264 * kneel
                ),
            )
            key(f"Stole{s}.{i}", prev.inverted() @ q)
            prev = q
    for i, home in enumerate(bow):
        u = i / 6
        wave = sin(pi * u)
        point1 = home + (soles[-1] - legs[-1][0]).lerp(soles[1] - legs[1][0], u)
        point1 += wave * V(
            (
                0.013 * breath
                + 0.041 * sway
                + 0.048 * draw
                - 0.063 * lean
                + 0.037 * recoil
                + 0.083 * kneel,
                0.033 * breath
                + 0.099 * bob
                - 0.126 * lean
                + 0.054 * echo
                - 0.09 * sting
                - 0.144 * kneel,
                0.011 * breath
                + 0.045 * move
                + 0.021 * tense
                + 0.046 * point
                + 0.022 * recoil
                + 0.031 * rise
                + 0.084 * kneel,
            )
        )
        key(
            f"Loop.{i}",
            rootQ.inverted()
            @ Q(Z, wave * (0.116 * sway + 0.181 * lean - 0.123 * kneel)),
            rootQ.inverted() @ (point1 - root - shift) - (home - root),
        )


bake(rig, tuple(counts.values()), pose)
