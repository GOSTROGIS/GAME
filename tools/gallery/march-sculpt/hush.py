"""Deni Hush, leech counter of the Dunmire. Reopen her studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Deni Hush"]
# The studio scan fused the jars and hands into the draped chest.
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


pivot = V((0, -0.049, 1.626))
joint("Root", (0, 0, 0.946))
joint("Spine", (0, 0, 0.964), "Root")
joint("Head", (0, -0.021, 1.505), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.107, 0.011, 0.946), "Root")
    joint("Shin" + k, (s * 0.134, -0.089 + 0.062 * s, 0.532), "Thigh" + k)
    joint("Foot" + k, (s * 0.157, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 1.049), "Root")
    joint("Arm" + k, (s * 0.183, 0.003, 1.366), "Spine")
    joint("Forearm" + k, (0.341 if s > 0 else -0.243, -0.059, 1.096), "Arm" + k)
    joint(
        "Hand" + k,
        (-0.323, -0.126, 0.814) if s < 0 else (0.196, -0.342, 1.036),
        "Forearm" + k,
    )
joint("Implement", (-0.002, 0, 1), "Hand.-1")
bones["Implement"].head = bones["Hand.-1"].head
bones["Implement"].tail = bones["Implement"].head + 0.093 * Z
joint("Rack", (0.196, -0.342, 1.036), "Hand.1")
joint("Lid", (-0.263, -0.114, 0.759), "Implement")
joint("Satchel", (-0.156, -0.12, 1.105), "Root")
joint("Snips", (0.207, -0.091, 1.081), "Root")
joint("Cravat", (0.009, -0.165, 1.362), "Spine")
joint("Curls", (-0.081, -0.042, 1.668), "Head")
for i in range(19):
    joint(f"Leech.{i}", (0, 0, 1.142 + 0.009 * i), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(521)
front = paint("Leech counter", folder / "march-concepts/deni_hush.webp")
back = paint("Mulberry", folder / "march-back-paintings/deni_hush-rear.webp")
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
    p = V((0.157 * s, 0.067 * s, 0))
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
        lambda u, v: (317 + s * 52 + 17 * sin(tau * u), 601 - v * 47),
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

# Laced boots and loose trousers bound below each knee.
oat = material("Unbleached", (0.349, 0.243, 0.143))
violet = material("Blackberry", (0.089, 0.039, 0.062))
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Shin" + k
    p = points["Foot" + k]
    q = Z.rotation_difference((points[b.bone] - p).normalized())
    for i in range(4):

        def strap(t):
            a = tau * t
            return p + q @ V(
                (
                    0.078 * sin(a),
                    -0.089 * cos(a),
                    0.033 + 0.037 * i + 0.02 * sin(a + 3 * i),
                )
            )

        b.tube("Boot ties", strap, lambda t: 0.009, umber, 35)

    def gaiter(u, v):
        a = tau * u
        r = 0.082 + 0.017 * sin(pi * v) + 0.006 * cos(17 * a + 6 * v)
        return p + q @ V(
            (r * sin(a), -r * cos(a), 0.134 + 0.112 * v + 0.014 * sin(9 * a))
        )

    cloth(
        "Gaiter",
        gaiter,
        42,
        8,
        front,
        lambda u, v: (246 + 12 * sin(tau * u), 532 - 16 * v),
    )
    b.tube("Felled edge", lambda t: gaiter(t, 1), lambda t: 0.006, leather, 44)
    for i in range(16):
        a = gaiter(i / 16, 0)
        line(a, a - 0.029 * Z, 0.002, hemp)
    b.bone = "Thigh" + k
    a = points[b.bone]
    c = points["Shin" + k]

    def leg(u, v):
        angle = tau * u
        top = a.lerp(c, 1.201 * v)
        w = (
            0.107
            + 0.041 * sin(v * pi)
            + 0.016 * sin(angle * 9 + v * 5)
            + 0.007 * sin(angle * 16 + v * 10)
        )
        return top + V((w * sin(angle), w * cos(angle), 0.011 * sin(angle * 11)))

    cloth(
        "Trouser",
        leg,
        42,
        31,
        front,
        lambda u, v: (252 + 22 * sin(6 * u), 389 + 88 * v),
    )
    b.bone = "Shin" + k

    def cuff(u, v):
        angle = tau * u
        r = (
            0.101
            + 0.034 * sin(pi * v)
            + 0.011 * cos(angle * 11 + 5 * v)
            + 0.013 * sin(17 * v + 3 * angle)
        )
        return p + q @ V(
            (
                r * sin(angle),
                -r * cos(angle),
                0.183 + 0.315 * v + 0.022 * cos(9 * angle),
            )
        )

    cloth(
        "Blousing",
        cuff,
        42,
        22,
        back,
        lambda u, v: (258 + 21 * cos(u * 6), 474 - 71 * v),
    )
    b.bone = "Apron" + k
    for j in range(2):

        def skirt(u, v):
            t = u if s > 0 else 1 - u
            a = s * (-0.112 + 3.29 * t)
            z = (
                0.681
                + 0.045 * sin(4 * a)
                + 0.024 * cos(11 * a)
                + 0.009 * sin(19 * a)
                - 0.162 * j
            )
            r = (
                0.186
                + 0.149 * (1 - v) ** 1.341
                - 0.023 * j
                + 0.013 * sin(a * 13 + v * 5)
                + 0.011 * sin(a * 23 + v * 4)
            )
            return V((r * sin(a), -0.901 * r * cos(a), z + (1.104 - z) * v))

        def dye(u, v):
            return (
                (250 + 13 * sin(7 * u), 334 - 47 * v)
                if not j
                else (298 + 12 * sin(7 * u), 377 - 58 * v)
            )

        cloth("Violet tails" if not j else "Linen shirt", skirt, 55, 26, front, dye)
        b.tube(
            "Contrast edge",
            lambda t: skirt(t, 0.044),
            lambda t: 0.003,
            hemp if j else violet,
            56,
        )
b.bone = "Spine"
profile(
    "Neck",
    V(),
    [
        (1.371, 0.085, 0.085, 0),
        (1.447, 0.063, 0.063, -0.021),
        (1.545, 0.057, 0.061, -0.029),
        (1.58, 0.062, 0.068, -0.033),
    ],
    front,
    lambda u, v: (304 + 7 * sin(6 * u), 111 - 25 * v),
)


def smock(u, v):
    a = tau * u
    r = (
        0.182
        + 0.044 * sin(v * pi * 0.947)
        - 0.107 * v**9
        + 0.009 * cos(9 * a + 11 * v)
        + 0.007 * cos(21 * a + 3 * v)
    )
    return V((r * sin(a), -0.837 * r * cos(a) - 0.011, 1.019 + 0.423 * v))


cloth(
    "Madder print",
    smock,
    62,
    37,
    back,
    lambda u, v: (285 + 19 * sin(tau * u), 193 - 74 * v),
)
for i in range(5):
    p = V((0.001, -0.203 + 0.012 * abs(i - 2), 1.114 + 0.046 * i))
    globe("Button", p, (0.009, 0.007, 0.009), brass, 10)
for s in (-1, 1):

    def lapel(u, v):
        return V(
            (
                s * (0.027 + 0.099 * u + 0.019 * v),
                -0.187 + 0.066 * u + 0.054 * v,
                1.327 + 0.109 * v + 0.013 * u - 0.072 * sin(pi * u) * (1 - v),
            )
        )

    cloth("Lapel", lapel, 21, 16, front, lambda u, v: (267 + 12 * u, 135 - 16 * v))
    b.tube("Piping", lambda t: lapel(t, 0), lambda t: 0.005, leather, 21)
for j in range(3):
    b.tube(
        "Neckerchief",
        lambda t: V(
            (
                0.105 * sin(t * tau),
                -0.021 - 0.107 * cos(t * tau),
                1.408 + 0.016 * j - 0.038 * cos(t * tau) + 0.015 * sin(2 * tau * t + j),
            )
        ),
        lambda t: 0.019,
        hemp if j == 0 else oat,
        45,
    )
b.bone = "Cravat"
for s in (-1, 1):
    cloth(
        "Tie",
        lambda u, v: V(
            (
                s * (0.015 + 0.029 * u + 0.026 * v),
                -0.154 - 0.059 * v + 0.006 * sin(9 * u),
                1.394 - 0.174 * v + 0.018 * u,
            )
        ),
        14,
        21,
        front,
        lambda u, v: (296 + 7 * u, 145 - 19 * v),
    )
b.bone = "Root"
for j in range(2):
    p = V((0, 0, 1.079 + 0.037 * j))
    profile(
        "Counting belt",
        p,
        [(-0.027, 0.224, 0.191, 0), (0.027, 0.224, 0.191, 0)],
        back,
        lambda u, v: (319 + 28 * sin(6 * u), 232 - 13 * v),
    )
    band("Welting", p + 0.027 * Z, 0.224, 0.192, 0.004, leather)
band("Buckle", V((0, -0.198, 1.098)), 0.033, 0.029, 0.005, brass, Q(X, pi / 2))
for j in range(14):
    a = j * 0.386 + 0.272
    globe(
        "Rivet",
        V((0.225 * sin(a), -0.194 * cos(a), 1.104)),
        (0.007, 0.007, 0.007),
        iron,
        10,
    )
b.bone = "Snips"
p = V((0.215, -0.16, 0.889))
for s in (-1, 1):
    line(points["Snips"], p + 0.027 * X * s, 0.005, leather)
    band("Loop", p + 0.027 * X * s, 0.021, 0.031, 0.004, iron, Q(X, pi / 2))
    line(p + X * 0.027 * s - 0.031 * Z, p - 0.133 * Z, 0.005, iron)
b.bone = "Satchel"
for j in range(2):
    p = V((-0.197 - 0.019 * j, -0.18 + 0.107 * j, 0.946 - 0.124 * j))
    q = Q(Z, -0.689 - 0.323 * j)
    profile(
        "Counting pouch",
        p,
        [
            (-0.073, 0, 0, 0),
            (-0.068, 0.063, 0.042, 0),
            (-0.045, 0.081, 0.054, 0),
            (0.041, 0.074, 0.051, 0),
            (0.064, 0.063, 0.036, 0),
            (0.065, 0, 0, 0),
        ],
        front,
        lambda u, v: (254 + 11 * sin(6 * u), 317 - 26 * v),
        26,
        q,
    )
    cloth(
        "Flap",
        lambda u, v: p
        + q
        @ V(
            ((u - 0.5) * 0.134, -0.056 + 0.022 * v**3, 0.064 * v + 0.028 * abs(u - 0.5))
        ),
        14,
        8,
        back,
        lambda u, v: (267 + 19 * u, 269 - 11 * v),
    )
    band(
        "Catch", p + q @ V((0, -0.062, 0)), 0.015, 0.018, 0.004, brass, q @ Q(X, pi / 2)
    )
    line(p + q @ V((0, -0.063, 0.044)), p + q @ V((0, -0.063, -0.051)), 0.011, leather)
    line(p + 0.053 * Z, points["Satchel"], 0.014, leather)
b.bone = "Spine"
for j in range(4):
    b.tube(
        "Crossbody",
        lambda t: V(
            (
                -0.192 + 0.328 * t + 0.01 * j,
                -0.129 - 0.086 * sin(pi * t) + 0.141 * t**7,
                1.038 + 0.391 * t,
            )
        ),
        lambda t: 0.0079,
        umber if j in (1, 2) else leather,
    )
    b.tube(
        "Reverse",
        lambda t: V(
            (
                -0.19 + 0.328 * t + 0.01 * j,
                0.093 + 0.107 * sin(pi * t) - 0.093 * t**7,
                1.038 + 0.391 * t,
            )
        ),
        lambda t: 0.0079,
        umber if j in (1, 2) else leather,
    )
band(
    "Slide",
    V((0.034, 0.184, 1.286)),
    0.031,
    0.028,
    0.004,
    brass,
    Q(X, pi / 2) @ Q(Z, 0.724),
)
# Puffed fell seams with rolled, scalloped cuffs. Skin meets each palm
# under the fold of the thumb so the knuckles can flex independently.
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Arm" + k
    a = points[b.bone]
    c = points["Forearm" + k]
    q = Z.rotation_difference((c - a).normalized())

    def sleeve(u, v):
        angle = tau * u
        r = (
            0.077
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
        47,
        29,
        front,
        lambda u, v: (247 + 12 * sin(7 * u), 158 + 53 * v),
    )

    def yoke(u, v):
        t = (v - 0.5) * pi
        r = 0.081 + 0.009 * sin(29 * u + 8 * v)
        return a + V(
            (r * sin(tau * u) * cos(t), -r * cos(tau * u) * cos(t), 0.071 * sin(t))
        )

    cloth(
        "Patterned yoke",
        yoke,
        32,
        15,
        back,
        lambda u, v: (279 + 13 * cos(u * 6), 178 - 53 * v),
    )
    b.tube("Yoke seam", lambda t: yoke(t, 0.636), lambda t: 0.0029, violet, 41)
    b.bone = "Forearm" + k
    wrist = points["Hand" + k]
    q = Z.rotation_difference((wrist - c).normalized())
    l = (wrist - c).length
    profile(
        "Forearm",
        c,
        [
            (-0.06, 0.062, 0.057, 0),
            (0.038, 0.066, 0.069, 0),
            (0.131, 0.059, 0.054, 0),
            (0.198, 0.047, 0.043, 0),
            (l - 0.05, 0.032, 0.032, 0),
            (l, 0.037, 0.038, 0),
        ],
        front,
        lambda u, v: (230 + 3 * sin(6 * u) - 7 * v, 266 + 41 * v),
        turn=q,
    )

    def cuff(u, v):
        a = u * tau
        r = (
            0.059
            + 0.008 * cos(11 * a + 6 * v)
            + 0.023 * sin(v * pi)
            + 0.008 * sin(8 * a - 17 * v)
        )
        return c + q @ V(
            (r * sin(a), -r * cos(a), -0.06 + 0.134 * v + 0.023 * sin(4 * a + v))
        )

    cloth(
        "Gathered cuff",
        cuff,
        52,
        24,
        front,
        lambda u, v: (233 + 9 * cos(6 * u), 234 + 23 * v),
    )
    b.tube("Linen hem", lambda t: cuff(t, 1), lambda t: 0.007, hemp, 52)
    b.bone = "Hand" + k
    globe("Palm", wrist, (0.046, 0.043, 0.048), flesh, 22)

    for j in range(4):

        def finger(t):
            return wrist + V(
                (
                    -s * (0.011 + 0.052 * sin(1.889 * t)),
                    0.004 - 0.048 * sin(pi * t) + 0.013 * t,
                    0.032 - 0.021 * j + 0.004 * cos(5 * t) - 0.009 * t,
                )
            )

        b.tube("Curl", finger, lambda t: 0.011 - 0.003 * t, flesh, 18)
        globe("Knuckle", finger(0.33), (0.013, 0.014, 0.013), flesh, 12)
        globe("Nail", finger(0.905) + X * (-s * 0.006), (0.004, 0.008, 0.005), hemp, 10)
    b.bone = "Hand" + k
    b.tube(
        "Thumb",
        lambda t: wrist
        + V(
            (
                -s * (0.012 + 0.041 * t),
                0.019 - 0.05 * t * t,
                0.025 + 0.036 * sin(pi * t) - 0.007 * t,
            )
        ),
        lambda t: 0.019 - 0.006 * t,
        flesh,
        17,
    )
b.bone = "Spine"
b.bone = "Head"
with bpy.data.libraries.load(str(folder / "alma_tern.blend")) as (src, dst):
    dst.objects = ["Measured portrait facial musculature"]
template = dst.objects[0]
faces = [tuple(f.vertices) for f in template.data.polygons if max(f.vertices) < 468]
bpy.data.objects.remove(template, do_unlink=True)
lm = [
    V(p)
    for p in json.loads(
        (folder / "march-source-final/deni_hush/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)
turn = Q(Z, 0.163) @ Q(X, -0.091) @ Q(Y, 0.105)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 1.891
    return local(d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Measured keeper")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Deni", mesh)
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
    return (a.x * 627 * (1 - v) + (304 + 6 * u) * v, a.y * 627 * (1 - v) + 44 * v)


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
        (-0.102, 0.04, 0.047, 0.008),
        (-0.066, 0.065, 0.058, 0.012),
        (-0.021, 0.084, 0.077, 0.012),
        (0.025, 0.089, 0.079, 0.006),
        (0.059, 0.072, 0.069, 0.009),
        (0.078, 0.054, 0.051, 0.008),
        (0.09, 0.029, 0.033, 0.008),
        (0.094, 0, 0, 0.006),
    ],
    front,
    lambda u, v: (305 + 5 * sin(6 * u), 67 - 11 * v),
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
    end = local(0.074 * sin(a), 0.012 - 0.033 * cos(a), -0.089 + 0.061 * abs(sin(a)))
    return p.lerp(end, v) - Z * (0.005 * sin(pi * v))


cloth(
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (305 + 3 * sin(4 * u), 59 + 6 * v)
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
# A determined high chin, subtle squint and the ringlets escaping from
# the short crop. Round the upper lid to follow each measured orbit.
for i in (33, 133, 263, 362):
    mesh.vertices[i].co -= turn @ (Y * (0.0061 if i in (33, 133) else 0.0071))
b.eyes(mesh, gaze=0.51, opening=0.00358)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.229, 0.181, 0.131, 1)
chestnut = material("Chestnut", (0.026, 0.015, 0.012))
copper = material("Copper", (0.072, 0.039, 0.03))
for s in (-1, 1):
    a, c = (33, 133) if s < 0 else (362, 263)

    def arch(t):
        return vs[a].lerp(vs[c], t) + turn @ V(
            (
                0,
                -0.007 - 0.005 * sin(pi * t),
                0.014 + 0.006 * sin(pi * t) + 0.004 * s * (0.5 - t),
            )
        )

    b.tube("Brow", arch, lambda t: 0.001 + 0.0022 * sin(pi * t), chestnut, 17)
    for i in range(22):
        p = arch(i / 22)
        line(
            p,
            p + V((0.0026 * s, -0.001, 0.0036)),
            0.00068,
            copper if i % 5 == 0 else chestnut,
        )
    band(
        "Hoop",
        local(0.094 * s, -0.021, -0.061),
        0.011,
        0.016,
        0.0023,
        brass,
        Q(X, pi / 2),
    )
    globe("Drop", local(0.094 * s, -0.021, -0.076), (0.005, 0.006, 0.008), brass, 12)
for i in range(71):
    a = 1.077 + 4.137 * i / 70
    length = rng.uniform(0.118, 0.219)
    r = rng.uniform(0.079, 0.114)

    def curl(t):
        k = a + 0.18 * sin(15 * t + i) + 0.114 * cos(19 * t - 0.7 * i)
        return local(
            (r + 0.018 * sin(t * 16 + i)) * sin(k),
            -(r + 0.014 * cos(t * 19 + i)) * cos(k) + 0.034 * t,
            0.082 - length * t + 0.014 * sin(13 * t + i),
        )

    b.tube(
        "Lock",
        curl,
        lambda t: 0.0053 * (1 - t * t) + 0.0004,
        chestnut if i % 4 else copper,
        25,
    )


def crown(u, v):
    a = tau * u
    t = v * pi / 2
    r = (0.109 + 0.007 * cos(13 * a + 4 * v) + 0.004 * sin(21 * a + v * 4)) * cos(t)
    return local(
        r * sin(a), 0.008 - r * cos(a), 0.019 + 0.044 * cos(a) * cos(t) + 0.111 * sin(t)
    )


b.grid("Crop", crown, 61, 24, chestnut)
for i in range(85):
    a = tau * i / 85
    h = rng.uniform(0.06, 0.097)

    def wave(t):
        angle = a + 0.177 * sin(13 * t + i)
        return local(
            0.123 * sin(angle) * t,
            0.011 - 0.129 * cos(angle) * t,
            0.126 - h * t * t + 0.016 * sin(t * 14 + i) + 0.023 * cos(a),
        )

    b.tube(
        "Unruly wave",
        wave,
        lambda t: 0.0065 * (1 - t * t) + 0.001,
        chestnut if i % 5 else copper,
        24,
    )
# Freckles sit on the cheek itself, using the fitted triangular surface.
for tri in faces:
    p = sum((vs[i] for i in tri), V()) / 3
    x, y, z = turn.inverted() @ (p - pivot)
    if (
        0.018 < abs(x) < 0.067
        and -0.041 < z < -0.003
        and y < -0.079
        and rng.random() < 0.54
    ):
        r = rng.uniform(0.00066, 0.0016)
        globe("Freckle", p, (r, r, r), lip if rng.random() < 0.54 else copper, 8)
b.bone = "Curls"
for i in range(19):
    s = 1 if i % 5 else -1

    def bang(t):
        return local(
            -0.043 + s * (0.131 * t + 0.015 * sin(t * 7 + i * 0.5)),
            -0.074 - 0.031 * sin(t * pi) + 0.022 * t * t + 0.008 * sin(t * 6 + i),
            0.123 - 0.107 * t + 0.017 * sin(9 * t + i * 0.32),
        )

    b.tube(
        "Loose curl",
        bang,
        lambda t: 0.0045 * (1 - t * t) + 0.00029,
        chestnut if i % 4 else copper,
        34,
    )


# Hand-blown specimen glass. Leave the interior visible. The doubled
# bevel and meniscus pick up two distinct highlights even in low light.
def glass(name, color, alpha):
    mat = material(name, color)
    mat.roughness = 0.184
    mat.diffuse_color = (*color, alpha)
    mat.surface_render_method = "BLENDED"
    mat.use_backface_culling = True
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Alpha"].default_value = alpha
    shader.inputs["Roughness"].default_value = 0.157
    return mat


clear = glass("Bottle glass", (0.137, 0.217, 0.224), 0.159)
edge = glass("Ground lip", (0.261, 0.327, 0.306), 0.495)
water = glass("Ditch water", (0.149, 0.083, 0.019), 0.436)
wine = glass("Russet", (0.168, 0.034, 0.009), 0.879)
glint = material("Glint", (0.526, 0.527, 0.438))
eel = material("Leech", (0.034, 0.026, 0.015))
eel.roughness = 0.196
sucker = material("Sucker", (0.246, 0.081, 0.049))


def jar(p, r, h, wide=False):
    neck = 0.817 if wide else 0.447
    shape = [
        (0, 0),
        (0.021, 0.87),
        (0.062, 1),
        (0.725, 1),
        (0.798, 0.948),
        (0.842, neck),
        (0.907, neck),
        (0.923, neck + 0.059),
        (0.963, neck + 0.059),
        (0.982, neck),
    ]
    spin("Bottle", p, [(z * h, w * r) for z, w in shape], clear, 36)
    for z, w in (
        (0.043, 0.951),
        (0.733, 0.991),
        (0.922, neck + 0.041),
        (0.978, neck + 0.027),
    ):
        band("Rim", p + Z * z * h, r * w, r * w, 0.0035, edge)
    spin(
        "Water",
        p,
        [
            (0.057 * h, 0),
            (0.06 * h, 0.944 * r),
            (0.479 * h, 0.956 * r),
            (0.469 * h, 0.859 * r),
            (0.461 * h, 0),
        ],
        water if wide else wine,
        31,
    )
    band("Meniscus", p + 0.471 * h * Z, 0.957 * r, 0.957 * r, 0.0021, edge)
    for a in (-0.776, 1.102):
        bar = p + V((r * sin(a), -r * cos(a), 0))
        b.tube(
            "Catchlight",
            lambda t: bar + Z * h * (0.563 + t * 0.111),
            lambda t: 0.0016 * sin(pi * t),
            glint,
            10,
        )
    if not wide:
        spin(
            "Cork",
            p,
            [
                (0.947 * h, 0),
                (0.948 * h, r * 0.452),
                (1.113 * h, r * 0.474),
                (1.121 * h, 0),
            ],
            hemp,
            18,
        )
        band("Seal", p + Z * h * 1.033, r * 0.467, r * 0.467, 0.003, umber)


b.bone = "Rack"


def slat(p, size):
    x, y, z = size

    def plank(u, v):
        a = u * tau
        d = V((sin(a), -cos(a), 0))
        return p + V(
            (
                x * d.x / max(0.001, abs(d.x)) ** 0.9,
                y * d.y / max(0.001, abs(d.y)) ** 0.9,
                z * (v * 2 - 1),
            )
        )

    cloth(
        "Oak slat",
        plank,
        26,
        4,
        front,
        lambda u, v: (348 + 27 * sin(u * 6), 228 - 6 * v),
    )
    for s in (-1, 1):
        cloth(
            "End grain",
            lambda u, v: p + V((x * (2 * u - 1), y * (2 * v - 1), s * z)),
            3,
            3,
            front,
            lambda u, v: (335 + 12 * u, 229 - 5 * v),
        )


base = V((0.237, -0.298, 1.048))
slat(base, (0.157, 0.103, 0.018))
for s in (-1, 1):
    for side in (-1, 1):
        a = base + V((0.149 * s, 0.096 * side, 0.118))
        slat(a, (0.012, 0.012, 0.119))
        for i in range(2):
            globe(
                "Peg",
                a + V((0, 0.015 * side, 0.091 * i - 0.029)),
                (0.008, 0.007, 0.008),
                brass,
                10,
            )
    for z in (0.083, 0.207):
        slat(base + V((0, 0.093 * s, z)), (0.142, 0.008, 0.011))
        slat(base + V((0.143 * s, 0, z)), (0.009, 0.09, 0.011))
for i in range(3):
    for j in range(2):
        jar(
            base + V(((i - 1) * 0.093, (j - 0.5) * 0.088, 0.018)),
            0.041,
            0.217 + 0.051 * sin(1.22 * i + 2 * j) ** 2,
        )
# Deni holds the jar by the brass bail, leaving the hinged stopper free.
b.bone = "Implement"
vessel = V((-0.324, -0.121, 0.544))
jar(vessel, 0.085, 0.217, True)
for j in range(3):
    band(
        "Collar",
        vessel + Z * (0.191 + 0.009 * j),
        0.076,
        0.076,
        0.005,
        umber if j else brass,
    )
b.tube(
    "Bail",
    lambda t: vessel
    + V((0.083 * cos(t * pi), -0.014 * sin(t * pi), 0.201 + 0.074 * sin(pi * t))),
    lambda t: 0.006,
    brass,
    36,
)
for s in (-1, 1):
    globe("Swivel", vessel + V((0.079 * s, 0, 0.198)), (0.011, 0.01, 0.01), iron, 14)
for j in range(3):

    def coil(t):
        a = t * 6 + j * 2.097
        return vessel + V(
            (0.053 * cos(a), 0.055 * sin(a), 0.032 + 0.021 * j + 0.017 * sin(2 * a + j))
        )

    b.tube("Specimen", coil, lambda t: 0.011 + 0.004 * sin(pi * t), eel, 36)
    for i in range(9):
        p = coil(i / 9)
        globe("Marking", p + V((0, -0.012, 0)), (0.004, 0.003, 0.003), umber, 8)
b.bone = "Lid"
spin(
    "Hinged lid",
    vessel,
    [(0.209, 0), (0.209, 0.074), (0.221, 0.076), (0.234, 0.073), (0.234, 0)],
    umber,
    36,
)
band("Brass ring", vessel + 0.227 * Z, 0.075, 0.075, 0.004, brass)
globe("Hinge", points["Lid"], (0.016, 0.023, 0.013), brass, 12)
# One articulated leech can uncurl up through the mouth of the jar.
# The axial overlap stretches as the nineteen muscular rings lengthen.
for i in range(19):
    b.bone = f"Leech.{i}"
    p = points[b.bone]
    r = 0.024 + 0.014 * sin(i * pi / 18)
    globe("Segment", p, (r, r, 0.059), eel, 16)
    for j in range(2):
        band(
            "Annulus",
            p + Z * (0.012 * j - 0.006),
            r,
            r,
            0.0017,
            umber if i % 5 == 0 else leather,
        )
    if i == 18:
        spin(
            "Sucker",
            p,
            [
                (0.019, 0.028),
                (0.052, 0.038),
                (0.057, 0.034),
                (0.052, 0.023),
                (0.036, 0.015),
            ],
            sucker,
            29,
        )
        band("Lip", p + 0.055 * Z, 0.036, 0.036, 0.003, hemp)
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


counts = dict(Idle=94, Move=34, Attack=62, Hit=18, Victory=76, Yield=52)


def pose(name, t, p, key, beat):
    rest = sin(p) if name == "Idle" else 0
    count = beat("Idle", 0.039, 0.343, 0.509, 0.792)
    check = beat("Idle", 0.471, 0.693, 0.758, 0.982)
    step = sin(p) if name == "Move" else 0

    def cast(a, b, c, d):
        return beat("Attack", a / 62, b / 62, c / 62, d / 62)

    lift = cast(1, 15, 19, 28)
    recoil = cast(12, 21, 24, 33)
    tip = cast(21, 32, 39, 53)
    fly = cast(28, 36, 37, 48)
    catch = cast(38, 47, 51, 62)
    hit = beat("Hit", 0, 0.177, 0.241, 0.64)
    shake = beat("Hit", 0.146, 0.417, 0.534, 1)
    inspect = beat("Victory", 0.041, 0.217, 0.29, 0.501)
    lower = beat("Victory", 0.247, 0.497, 0.751, 1)
    slip = beat("Victory", 0.443, 0.688)
    watch = beat("Victory", 0.54, 0.819)
    cradle = beat("Yield", 0, 0.274, 0.377, 0.758)
    bow = beat("Yield", 0.242, 0.726)
    hide = beat("Yield", 0.517, 0.96)
    shift = V(
        (
            0.029 * step
            + 0.024 * count
            - 0.071 * lift
            + 0.059 * fly
            - 0.063 * hit
            - 0.062 * lower
            + 0.074 * bow,
            0.043 * recoil - 0.09 * tip + 0.037 * hit - 0.079 * lower - 0.042 * bow,
            0.004 * rest
            - 0.029 * step**2
            - 0.031 * lift
            - 0.046 * tip
            - 0.035 * fly
            - 0.063 * shake
            - 0.194 * lower
            - 0.176 * bow,
        )
    )
    key("Root", Q(), shift)
    pitch = (
        0.031 * rest
        + 0.063 * count
        + 0.03 * step**2
        - 0.101 * lift
        - 0.081 * recoil
        + 0.147 * tip
        + 0.052 * fly
        + 0.144 * catch
        - 0.206 * hit
        + 0.152 * shake
        - 0.096 * inspect
        + 0.369 * lower
        + 0.071 * watch
        + 0.399 * bow
    )
    twist = (
        0.128 * count
        - 0.139 * check
        + 0.102 * step
        - 0.214 * lift
        - 0.232 * recoil
        + 0.258 * tip
        + 0.154 * fly
        - 0.175 * catch
        + 0.292 * hit
        - 0.276 * inspect
        + 0.142 * lower
        - 0.284 * cradle
        + 0.167 * hide
    )
    spine = (
        Q(X, pitch)
        @ Q(Z, twist)
        @ Q(
            Y,
            0.046 * step
            - 0.064 * count
            - 0.083 * lift
            + 0.146 * fly
            + 0.12 * hit
            - 0.09 * inspect
            - 0.241 * lower
            + 0.178 * bow,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.053
            + 0.305 * count
            - 0.455 * check
            - 0.119 * step
            - 0.126 * lift
            + 0.354 * recoil
            - 0.327 * tip
            - 0.142 * fly
            - 0.328 * catch
            + 0.243 * hit
            - 0.112 * inspect
            - 0.314 * lower
            - 0.224 * watch
            + 0.336 * cradle
            + 0.257 * hide,
        )
        @ Q(
            X,
            0.016
            + 0.048 * rest
            + 0.253 * count
            + 0.179 * check
            + 0.091 * lift
            - 0.113 * recoil
            - 0.046 * tip
            - 0.154 * fly
            + 0.234 * catch
            - 0.226 * hit
            + 0.169 * shake
            + 0.183 * inspect
            + 0.238 * lower
            + 0.157 * watch
            + 0.278 * bow,
        )
        @ Q(
            Y,
            0.146 * count
            - 0.084 * check
            - 0.131 * recoil
            + 0.072 * fly
            - 0.173 * hit
            - 0.117 * lower
            + 0.144 * hide,
        ),
    )
    key(
        "Curls",
        Q(
            X,
            0.174 * step
            + 0.114 * count
            - 0.15 * lift
            + 0.204 * tip
            - 0.138 * catch
            - 0.317 * hit
            + 0.186 * lower,
        )
        @ Q(
            Y,
            0.091 * rest
            + 0.106 * step
            - 0.224 * recoil
            + 0.276 * fly
            - 0.173 * inspect
            + 0.166 * watch,
        ),
    )
    key(
        "Cravat",
        Q(
            Y,
            0.132 * step
            - 0.149 * check
            + 0.217 * lift
            - 0.338 * tip
            + 0.153 * catch
            + 0.207 * hit
            - 0.172 * lower
            + 0.163 * bow,
        ),
    )
    key(
        "Satchel",
        Q(
            X,
            0.149 * step
            + 0.114 * lift
            - 0.149 * tip
            + 0.189 * hit
            - 0.134 * lower
            - 0.144 * bow,
        )
        @ Q(
            Y,
            0.057 * rest
            - 0.156 * recoil
            + 0.124 * fly
            + 0.131 * shake
            + 0.211 * lower
            + 0.157 * hide,
        ),
    )
    key(
        "Snips",
        Q(
            X,
            -0.173 * step
            - 0.223 * lift
            - 0.181 * fly
            + 0.219 * catch
            + 0.192 * hit
            - 0.117 * lower
            - 0.113 * bow,
        )
        @ Q(
            Y,
            0.069 * rest + 0.211 * recoil - 0.239 * tip + 0.22 * shake - 0.174 * watch,
        ),
    )
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.137 * step)
            + Z * (0.087 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.326 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.218 * step
                - 0.123 * tip
                + 0.114 * hit
                - 0.184 * lower
                - 0.168 * bow,
            )
            @ Q(Y, -s * (0.058 * recoil + 0.049 * tip + 0.156 * lower + 0.134 * bow)),
        )
    # Keep the rack level as the carrier folds at the waist. Let it rise
    # under the arm during a flinch so the bottles stay seated.
    rack = points["Hand.1"] + V(
        (
            0.034 * step
            + 0.041 * lift
            + 0.076 * tip
            + 0.034 * hit
            + 0.091 * lower
            - 0.071 * cradle,
            -0.018 * rest
            - 0.054 * count
            + 0.027 * recoil
            + 0.041 * tip
            - 0.042 * hit
            - 0.082 * cradle,
            0.018 * rest
            + 0.069 * count
            + 0.024 * step
            - 0.064 * lift
            + 0.038 * tip
            + 0.106 * hit
            + 0.067 * lower
            + 0.193 * cradle
            + 0.028 * bow,
        )
    )
    angle = (
        Q(
            X,
            -pitch * 0.696
            + 0.074 * step
            - 0.137 * count
            + 0.133 * hit
            - 0.148 * cradle,
        )
        @ Q(
            Y,
            -0.183
            + 0.052 * rest
            - 0.139 * count
            + 0.091 * tip
            - 0.119 * hit
            + 0.213 * lower
            + 0.078 * bow,
        )
        @ Q(Z, -0.137 + 0.128 * step - 0.143 * recoil + 0.169 * tip - 0.161 * lower)
    )
    reach(key, ["Arm.1", "Forearm.1", "Hand.1"], rack, V((0.953, 0.263, -0.293)), angle)
    key("Rack")
    hand = points["Hand.-1"] + V(
        (-0.022 * rest - 0.057 * step**2, -0.139 * step, 0.029 * step**2 + 0.016 * rest)
    )
    for weight, target in [
        (check, (-0.343, -0.282, 1.081)),
        (lift, (-0.427, -0.319, 1.277)),
        (recoil, (-0.44, -0.229, 1.491)),
        (tip, (-0.276, -0.522, 1.366)),
        (catch, (-0.27, -0.371, 1.183)),
        (hit, (-0.458, -0.104, 1.034)),
        (shake, (-0.38, -0.26, 0.962)),
        (inspect, (-0.298, -0.362, 1.373)),
        (lower, (-0.327, -0.319, 0.927)),
        (cradle, (-0.238, -0.362, 1.147)),
        (bow, (-0.306, -0.194, 0.884)),
    ]:
        hand = hand.lerp(V(target), weight)
    tilt = Q(
        X,
        -0.057 * rest
        + 0.233 * step
        - 0.134 * lift
        - 0.183 * recoil
        + 0.624 * tip
        - 0.138 * catch
        - 0.28 * hit
        + 0.249 * shake
        + 0.063 * inspect
        + 1.594 * lower
        - 0.166 * bow,
    ) @ Q(
        Y,
        0.063 * count
        - 0.119 * check
        - 0.126 * lift
        + 0.171 * tip
        + 0.114 * fly
        - 0.162 * hit
        - 0.169 * inspect
        + 0.111 * lower
        - 0.123 * bow,
    )
    reach(
        key, ["Arm.-1", "Forearm.-1", "Hand.-1"], hand, V((-0.968, 0.194, -0.327)), tilt
    )
    key("Implement")
    lid = cast(19, 27, 49, 56) + beat("Victory", 0.301, 0.433, 0.767, 0.924)
    key("Lid", Q(Y, 1.957 * lid))
    # Arc-length sampling of one smooth centreline keeps neighbouring
    # segments overlapping on the outward stroke and the retraction.
    lip = (
        points["Spine"]
        + spine
        @ (hand + tilt @ (vessel + Z * 0.221 - points["Hand.-1"]) - points["Spine"])
        + shift
    )
    extend = fly + slip
    active = cast(23, 26, 51, 55) + beat("Victory", 0.367, 0.41, 0.929, 1)
    show = cast(26, 31, 45, 51) + beat("Victory", 0.418, 0.491, 0.809, 0.916)
    end = lip.lerp(
        V((-0.04, -1.683, 1.061)) if name == "Attack" else V((-0.681, -1.112, 0.066)),
        extend,
    )
    start = lip if name == "Attack" else lip.lerp(V((-0.521, -0.769, 0.057)), watch)
    d = spine @ tilt @ Z

    def path(u):
        arch = 0.213 if name == "Attack" else 0.029
        pos = (
            start.lerp(end, u)
            + sin(pi * u)
            * (
                0.126 * d
                + V((0.06 * sin(8 * u - p * 3), 0, arch + 0.043 * sin(5 * u + p * 2)))
            )
            * extend
        )
        pos.z = max(0.044, pos.z)
        return pos

    curve = [path(i / 64) for i in range(65)]
    dist = [0.0]
    for a, c in zip(curve, curve[1:]):
        dist.append(dist[-1] + (c - a).length)

    def sample(u):
        target = u * dist[-1]
        i = next((j for j in range(64) if dist[j + 1] >= target), 63)
        return curve[i].lerp(
            curve[i + 1], (target - dist[i]) / max(1e-8, dist[i + 1] - dist[i])
        )

    for i in range(19):
        k = f"Leech.{i}"
        u = i / 18
        a = sample(max(0, u - 0.026))
        c = sample(min(1, u + 0.026))
        rotation = (
            Z.rotation_difference((c - a).normalized())
            if (c - a).length > 0.0001
            else Q()
        )
        key(k, rotation if active else Q(), active * (sample(u) - points[k] - shift))
        ctrl = rig.pose.bones[k]
        r = max(0.0001, show)
        ctrl.scale = V((r, r * max(0.401, dist[-1] / 1.351), r))
        ctrl.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, counts.values(), pose)
