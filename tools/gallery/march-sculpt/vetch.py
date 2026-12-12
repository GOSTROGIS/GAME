"""Jana Vetch, dog caller of the Graven March. Reopen her studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Jana Vetch"]
# The studio scan fused the whistle and hands into the draped chest.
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


pivot = V((0, -0.049, 1.613))
joint("Root", (0, 0, 0.946))
joint("Spine", (0, 0, 0.964), "Root")
joint("Head", (0, -0.021, 1.489), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.107, 0.011, 0.946), "Root")
    joint("Shin" + k, (s * 0.134, -0.089 + 0.062 * s, 0.532), "Thigh" + k)
    joint("Foot" + k, (s * 0.157, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 1.049), "Root")
    joint("Arm" + k, (s * 0.181, 0.003, 1.366), "Spine")
    joint("Forearm" + k, (s * 0.278, -0.116, 1.073), "Arm" + k)
    joint(
        "Hand" + k,
        (-0.097, -0.314, 1.263) if s < 0 else (0.349, -0.108, 0.791),
        "Forearm" + k,
    )
joint("Implement", (-0.002, 0, 1), "Hand.-1")
bones["Implement"].head = bones["Hand.-1"].head
bones["Implement"].tail = bones["Implement"].head + 0.093 * Z
joint("Leads", (0.349, -0.108, 0.791), "Hand.1")
joint("Hooks", (0.353, -0.119, 0.543), "Leads")
joint("Loops", (0.331, -0.116, 0.797), "Leads")
joint("Satchel", (-0.17, -0.166, 1.073), "Root")
joint("Braid", (-0.091, -0.023, 1.542), "Head")
joint("Lock", (-0.139, -0.114, 1.412), "Braid")
joint("Scarf", (0.053, -0.182, 1.321), "Spine")
for i in range(3):
    joint(f"Call.{i}", (0, 0, 1.215), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(907)
front = paint("Tin whistle", folder / "march-concepts/jana_vetch.webp")
back = paint("Sheepskin", folder / "march-back-paintings/jana_vetch-rear.webp")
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

# Wrapped gaiters beneath the split overskirt.
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Shin" + k
    p = points["Foot" + k]
    q = Z.rotation_difference((points[b.bone] - p).normalized())
    for j in range(4):

        def gaiter(u, v):
            a = tau * u
            r = 0.077 + 0.006 * sin(pi * v) + 0.003 * sin(17 * u)
            return p + q @ V(
                (
                    r * sin(a),
                    -r * cos(a),
                    0.103 + 0.031 * j + 0.047 * v + 0.013 * cos(a + j * 5),
                )
            )

        cloth(
            "Gaiter",
            gaiter,
            25,
            6,
            front,
            lambda u, v: (241 + 11 * sin(6 * u), 516 - 13 * v),
        )
        b.tube("Binding", lambda t: gaiter(t, 0), lambda t: 0.003, leather, 26)
    b.bone = "Apron" + k
    for j in range(4):

        def hem(u, v):
            t = u if s > 0 else 1 - u
            a = s * [pi * t, 0.15 + 2.74 * t, -0.126 + 2.35 * t, 2.28 + 0.94 * t][
                j
            ] + 0.156 * sin(2 * v + j)
            h = (
                [0.251, 0.322, 0.386, 0.427][j]
                + 0.029 * cos(11 * a)
                + 0.017 * sin(19 * a)
                + 0.019 * sin(31 * a)
                + 0.05 * sin(a * 2 + j)
                + 0.067 * sin(a + j)
            )
            r = (
                0.181
                + 0.155 * (1 - v) ** 1.24
                + 0.014 * j
                + (0.019 * sin(18 * a - 2 * v) + 0.008 * cos(36 * a + v))
                * max(0.38, 1 - 0.53 * v)
            )
            return V((r * sin(a), -0.891 * r * cos(a), h + (1.106 - h) * v))

        def dye(u, v):
            return [
                (324 + 21 * sin(5 * u), 513 - 43 * v),
                (277 + 15 * sin(6 * u), 469 - 182 * v),
                (302 + 45 * sin(3 * u), 433 - 157 * v),
                (323 + 14 * sin(5 * u), 451 - 176 * v),
            ][j]

        obj = cloth("Homespun", hem, 56, 23, front if j in (1, 2) else back, dye)
        group = obj.vertex_groups.new(name="Root")
        for vert in obj.data.vertices:
            w = min(1, max(0, (vert.co.z - 0.641) * 2.38))
            group.add([vert.index], w, "REPLACE")
            obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
        b.tube("Turned hem", lambda t: hem(t, 0.021), lambda t: 0.0024, umber, 56)
        for i in range(16):
            p = hem(i / 16, 0)
            line(
                p,
                p + V((s * 0.004, 0.003, -rng.uniform(0.009, 0.05))),
                0.0018,
                leather if j else hemp,
            )
b.bone = "Spine"
profile(
    "Neck",
    V(),
    [
        (1.366, 0.094, 0.103, 0),
        (1.453, 0.065, 0.062, -0.019),
        (1.551, 0.064, 0.068, -0.032),
        (1.566, 0.068, 0.061, -0.029),
    ],
    front,
    lambda u, v: (289 + 7 * sin(6 * u), 87 - 18 * v),
)
profile(
    "Bodice",
    V(),
    [
        (0.977, 0.17, 0.143, 0),
        (1.061, 0.155, 0.135, -0.003),
        (1.174, 0.168, 0.158, -0.006),
        (1.239, 0.191, 0.181, -0.011),
        (1.312, 0.201, 0.163, -0.009),
        (1.372, 0.191, 0.123, 0),
        (1.409, 0.154, 0.113, 0),
        (1.451, 0.084, 0.087, -0.016),
    ],
    front,
    lambda u, v: (286 + 19 * sin(6 * u), 191 - 75 * v),
)
# The shearling curls over both cut edges and down the back. Each tuft
# grows from the cloth, folds over a ridge and comes to a separate point.
oat = material("Oat", (0.363, 0.258, 0.162))
flax = material("Flax", (0.216, 0.148, 0.109))
for s in (-1, 1):

    def shear(u, v):
        a = s * (0.587 + 2.592 * (u if s > 0 else 1 - u) - 0.132 * v)
        r = 0.213 + 0.038 * sin(v * pi) - 0.027 * v + 0.009 * sin(a * 11 + v * 4)
        z = 0.989 + 0.056 * sin(a * 2) + 0.013 * cos(24 * a)
        return V((r * sin(a), -0.815 * r * cos(a), z + (1.443 - z) * v))

    cloth(
        "Sheepskin",
        shear,
        44,
        21,
        back,
        lambda u, v: (311 + 43 * sin(3 * u), 217 - 96 * v),
    )
    for i in range(167):
        u = rng.random() if i < 105 else rng.random() * 0.192
        v = rng.random()
        p = shear(u if s > 0 else 1 - u, v)
        outward = V((p.x, p.y, 0)).normalized()
        width = rng.uniform(0.006, 0.016)
        length = rng.uniform(0.029, 0.081)

        def tuft(t):
            return (
                p
                + outward * (0.013 + 0.018 * sin(t * pi * 0.778))
                + X * (0.011 * sin(8 * t + i))
                + Z * (0.013 * sin(t * pi) - length * t)
            )

        b.tube(
            "Shearling",
            tuft,
            lambda t: width * (1 - t * t),
            [oat, hemp, flax, umber][i % 4],
            7,
        )
    for j in range(3):
        b.tube(
            "Folded edge",
            lambda t: shear(0.019 * j if s > 0 else 1 - 0.019 * j, t)
            + V((0.011 * s, -0.018, 0.004 * sin(28 * t))),
            lambda t: 0.012,
            hemp if j % 2 else flax,
            37,
        )
# Red scarf and toggle.
for i in range(4):

    def scarf(u, v):
        a = tau * u
        r = 0.096 + 0.012 * i + 0.011 * sin(pi * v) + 0.004 * cos(8 * a)
        return V(
            (
                r * sin(a),
                -0.021 - 0.98 * r * cos(a),
                1.438 + 0.047 * v - 0.023 * i - 0.03 * cos(a) + 0.014 * sin(3 * a + i),
            )
        )

    cloth(
        "Scarf", scarf, 43, 9, front, lambda u, v: (289 + 9 * cos(6 * u), 119 - 14 * v)
    )
b.bone = "Scarf"
for s in (-1, 1):
    cloth(
        "Scarf ends",
        lambda u, v: V(
            (
                0.034 + 0.066 * s * v + 0.03 * u + 0.012 * sin(v * 9),
                -0.194 - 0.017 * v + 0.009 * cos(13 * u + v),
                1.373 - 0.176 * v + 0.012 * sin(6 * u),
            )
        ),
        13,
        19,
        front,
        lambda u, v: (288 + 8 * sin(6 * u), 117 - 12 * v),
    )
b.bone = "Root"
for j in range(3):
    q = Q(Y, 0.119 * j - 0.096)
    p = V((0, 0, 1.069 + 0.024 * j))
    profile(
        "Utility belt",
        p,
        [(-0.026, 0.225, 0.193, 0), (0.029, 0.225, 0.193, 0)],
        back,
        lambda u, v: (308 + 33 * sin(6 * u), 241 - 12 * v),
        turn=q,
    )
    band("Welting", p + q @ (Z * 0.026), 0.225, 0.194, 0.004, leather, q)
band("Buckle", V((0.053, -0.196, 1.085)), 0.038, 0.031, 0.005, brass, Q(X, pi / 2))
for j in range(8):
    a = 0.47 + 0.241 * j
    globe(
        "Rivet",
        V((0.226 * sin(a), -0.194 * cos(a), 1.094 - 0.024 * sin(a))),
        (0.007, 0.007, 0.007),
        brass,
        10,
    )
b.bone = "Satchel"
p = V((-0.184, -0.214, 0.889))
q = Q(Z, -0.541)
profile(
    "Post bag",
    p,
    [
        (-0.105, 0, 0, 0),
        (-0.101, 0.094, 0.052, 0),
        (-0.079, 0.112, 0.061, 0),
        (0.063, 0.12, 0.068, 0),
        (0.097, 0.106, 0.041, 0),
        (0.101, 0, 0, 0),
    ],
    front,
    lambda u, v: (255 + 19 * sin(6 * u), 309 - 46 * v),
    32,
    q,
)
for j in range(2):

    def flap(u, v):
        a = 2 * u - 1
        return p + q @ V(
            (
                a * 0.113,
                -0.073 + 0.035 * a * a + 0.027 * v**5 - 0.005 * j,
                0.005 + 0.092 * v + 0.025 * a * a + 0.007 * j,
            )
        )

    cloth("Oiled flap", flap, 23, 8, front, lambda u, v: (236 + 43 * u, 279 - 21 * v))
    b.tube("Piping", lambda t: flap(t, 0), lambda t: 0.004, umber, 28)
line(p + q @ V((0, -0.077, 0.064)), p + q @ V((0, -0.077, -0.08)), 0.012, leather)
band(
    "Bag clasp",
    p + q @ V((0, -0.088, -0.026)),
    0.019,
    0.022,
    0.004,
    brass,
    q @ Q(X, pi / 2),
)
for s in (-1, 1):
    line(p + q @ V((s * 0.084, 0, 0.076)), points["Satchel"], 0.014, leather)
b.bone = "Spine"
for j in range(3):
    b.tube(
        "Strap",
        lambda t: V(
            (
                -0.174 + 0.32 * t + 0.011 * j,
                -0.165 - 0.067 * sin(pi * t) + 0.178 * t**6,
                1.048 + 0.379 * t,
            )
        ),
        lambda t: 0.009,
        umber if j % 2 else leather,
    )
    b.tube(
        "Strap",
        lambda t: V(
            (
                -0.171 + 0.317 * t + 0.011 * j,
                0.025 + 0.2 * sin(pi * max(t, 0) ** 0.624),
                1.049 + 0.378 * t,
            )
        ),
        lambda t: 0.009,
        umber if j % 2 else leather,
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
            0.064
            + 0.027 * sin(v * 2.367)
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
        lambda u, v: (224 + 11 * sin(7 * u), 196 + 36 * v),
    )
    globe("Shoulder", a, (0.091, 0.089, 0.086), flax)
    for i in range(52):
        theta = tau * i / 52
        p = a + V((0.083 * sin(theta), 0.085 * cos(theta), 0.055 + 0.018 * cos(i * 4)))
        b.tube(
            "Fleece",
            lambda t: p
            + V(
                (
                    s * 0.037 * t + 0.008 * sin(12 * t + i),
                    0.033 * cos(theta) * t,
                    0.029 * sin(t * pi) - 0.041 * t,
                )
            ),
            lambda t: 0.014 * (1 - t * t),
            [hemp, flax, oat][i % 3],
            8,
        )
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
        lambda u, v: (239 + 3 * sin(6 * u) + 25 * v, 207 - 24 * v),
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
            (r * sin(a), -r * cos(a), -0.06 + 0.152 * v + 0.023 * sin(4 * a + v))
        )

    cloth(
        "Gathered cuff",
        cuff,
        52,
        24,
        front,
        lambda u, v: (218 + 12 * cos(6 * u), 196 + 36 * v),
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
        (folder / "march-source-final/jana_vetch/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)
turn = Q(Z, 0.171) @ Q(X, -0.094) @ Q(Y, 0.027)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 2.16
    return local(d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Measured caller")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Jana", mesh)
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
    return (a.x * 627 * (1 - v) + (290 + 7 * u) * v, a.y * 627 * (1 - v) + 35 * v)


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
        (-0.066, 0.071, 0.068, 0.012),
        (-0.021, 0.084, 0.077, 0.012),
        (0.025, 0.089, 0.079, 0.006),
        (0.059, 0.072, 0.069, 0.009),
        (0.078, 0.054, 0.051, 0.008),
        (0.09, 0.029, 0.033, 0.008),
        (0.094, 0, 0, 0.006),
    ],
    front,
    lambda u, v: (297 + 3 * sin(6 * u), 65 - 15 * v),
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
    end = local(0.077 * sin(a), 0.013 - 0.033 * cos(a), -0.089 + 0.061 * abs(sin(a)))
    return p.lerp(end, v) - Z * (0.006 * sin(pi * v))


cloth(
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (289 + 5 * sin(4 * u), 56 + 6 * v)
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
# the forehead. Round the upper lid to follow each measured orbit.
for i in (33, 133, 263, 362):
    mesh.vertices[i].co -= turn @ (Y * (0.0055 if i in (33, 133) else 0.0073))
b.eyes(mesh, gaze=0.533, opening=0.00354)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.238, 0.193, 0.157, 1)
chestnut = material("Chestnut", (0.033, 0.018, 0.012))
copper = material("Copper", (0.089, 0.041, 0.025))
for s in (-1, 1):
    a, c = (33, 133) if s < 0 else (362, 263)

    def arch(t):
        return vs[a].lerp(vs[c], t) + turn @ V(
            (
                0,
                -0.008 - 0.004 * sin(pi * t),
                0.014 + 0.005 * sin(pi * t) + 0.004 * s * (0.5 - t),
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
for i in range(98):
    a = 1.013 + 4.24 * i / 97
    length = rng.uniform(0.112, 0.311)
    r = rng.uniform(0.084, 0.117)

    def curl(t):
        k = a + 0.115 * sin(17 * t + i) + 0.131 * cos(10 * t - i)
        w = r + 0.012 * sin(pi * t) + 0.011 * cos(21 * t + i)
        return local(
            w * sin(k),
            -w * cos(k) + 0.103 * t,
            0.084 - length * t + 0.013 * sin(19 * t + i),
        )

    b.tube(
        "Flyaway",
        curl,
        lambda t: 0.004 * (1 - t * t) + 0.00051,
        chestnut if i % 4 else copper,
        27,
    )


# The high part flows around both temples, ending at a knotted chignon.
def crown(u, v):
    a = u * tau
    t = v * pi / 2
    r = (0.106 + 0.004 * cos(17 * a + 6 * v) + 0.002 * cos(24 * a + 2 * v)) * cos(t)
    return local(
        r * sin(a), 0.009 - r * cos(a), 0.017 + 0.043 * cos(a) * cos(t) + 0.122 * sin(t)
    )


b.grid("Dark hair", crown, 83, 21, chestnut)
for i in range(63):
    a = tau * i / 63

    def lock(t):
        side = 1 if sin(a) > 0 else -1
        start = crown(i / 63, 0.62 + 0.36 * sin(a))
        end = local(
            0.013 * sin(i * 5), 0.132 + 0.017 * cos(i * 6), 0.061 + 0.023 * sin(i)
        )
        return start.lerp(end, t) + V(
            (
                side * 0.058 * sin(t * pi) + 0.009 * sin(18 * t + i),
                -0.011 * cos(11 * t + i),
                0.044 * sin(t * pi) + 0.007 * sin(t * 17 + i),
            )
        )

    b.tube(
        "Gathered hair",
        lock,
        lambda t: (0.005 if i % 5 else 0.003) * (0.1 + 0.9 * sin(pi * t) ** 0.3),
        chestnut if i % 5 else copper,
        23,
    )
for s in (-1, 1):
    for i in range(16):

        def curl(t):
            return local(
                s * (0.018 + 0.089 * t + 0.015 * sin(11 * t + i * 0.4)),
                -0.088 + 0.047 * t + 0.014 * cos(t * 6 + i),
                0.105 - 0.138 * t * t + 0.008 * cos(t * 14 + i),
            )

        b.tube(
            "Temples",
            curl,
            lambda t: 0.004 * (1 - t * t) + 0.0005,
            chestnut if i % 4 else copper,
            26,
        )
for i in range(18):
    s = 1 if i % 3 == 0 else -1

    def bang(t):
        return local(
            -0.015 + s * (0.111 * t + 0.014 * sin(t * 8 + i * 0.361)),
            -0.081 - 0.026 * sin(t * pi) + 0.047 * t * t + 0.011 * cos(6 * t + i),
            0.103 - 0.135 * t + 0.015 * sin(8 * t + i * 0.23),
        )

    b.tube(
        "Forelock",
        bang,
        lambda t: 0.0037 * (1 - t * t) + 0.00022,
        chestnut if i % 5 else copper,
        27,
    )
for i in range(5):
    band(
        "Chignon",
        local(0, 0.157, 0.029 + i * 0.009),
        0.051,
        0.048,
        0.009,
        copper if i == 2 else chestnut,
        Q(X, 0.433 * i),
    )
for i in range(9):
    p = local(0.008 * sin(4 * i), 0.177, 0.011 - 0.017 * i)
    globe(
        "Knotted cord",
        p,
        (0.009, 0.009, 0.012),
        brass if i in (1, 5, 8) else leather,
        10,
    )
b.bone = "Braid"
for i in range(4):

    def plait(t):
        a = t * 34 + tau * i / 4
        return V(
            (
                -0.091 - 0.063 * sin(t * 2.311) + 0.014 * cos(a),
                -0.061 - 0.134 * sin(t * 1.884) + 0.014 * sin(a),
                1.589 - 0.396 * t,
            )
        )

    obj = b.grid(
        "Plait",
        lambda u, v: plait(u)
        + V((0.013 * cos(tau * v), 0.013 * sin(tau * v), 0)) * (1 - 0.541 * u),
        57,
        9,
        chestnut if i % 3 else copper,
    )
    group = obj.vertex_groups.new(name="Lock")
    for vert in obj.data.vertices:
        w = min(1, max(0, (1.481 - vert.co.z) * 8))
        group.add([vert.index], w, "REPLACE")
        obj.vertex_groups["Braid"].add([vert.index], 1 - w, "REPLACE")
b.bone = "Lock"
for j in range(3):
    band(
        "Cord",
        V((-0.148, -0.193, 1.267 - 0.009 * j)),
        0.024,
        0.023,
        0.006,
        brass if j == 1 else leather,
    )
# Carved tin whistle. Mouthpiece, windway, six finger holes, ferrules
# and a dark recess in the flared foot are separate surfaces.
b.bone = "Implement"
tin = material("Tin", (0.497, 0.438, 0.329))
tin.metallic = 0.751
tin.roughness = 0.284
axis = Q(Y, 0.358) @ Q(X, 0.071)
pivot_whistle = points["Hand.-1"] + V((0.039, -0.016, 0.004))
spin(
    "Whistle",
    pivot_whistle,
    [
        (-0.092, 0),
        (-0.092, 0.021),
        (-0.077, 0.014),
        (0.103, 0.014),
        (0.113, 0.016),
        (0.143, 0.016),
        (0.151, 0.013),
        (0.181, 0.011),
        (0.188, 0.007),
        (0.188, 0),
    ],
    tin,
    28,
    axis,
)
for z in (-0.089, -0.082, 0.081, 0.119, 0.148):
    band("Ferrule", pivot_whistle + axis @ (Z * z), 0.016, 0.016, 0.0025, brass, axis)
for j in range(6):
    p = pivot_whistle + axis @ V((0, -0.013, -0.045 + j * 0.029))
    globe("Tone hole", p, (0.0057, 0.0018, 0.007), ink, 14, axis)
    band("Emboss", p, 0.006, 0.007, 0.001, iron, axis @ Q(X, pi / 2))
globe(
    "Windway",
    pivot_whistle + axis @ V((0, -0.015, 0.133)),
    (0.009, 0.002, 0.007),
    ink,
    13,
    axis,
)
spin("Hollow foot", pivot_whistle, [(-0.093, 0.016), (-0.093, 0)], ink, 23, axis)
lip_point = (vs[13] + vs[14]) * 0.5 - turn @ (Y * 0.002)
mouthpiece = pivot_whistle + axis @ (Z * 0.186) - points["Hand.-1"]
print("Mouth", lip_point[:], "Whistle", mouthpiece[:])
# Worn leads fan out from the free hand. Their hanging snap hooks lag
# behind the heavier coils during a turn.
b.bone = "Leads"
hold = points["Leads"] + V((-0.018, -0.008, 0.006))
for i in range(5):
    h = 0.202 + 0.029 * i
    a = i * 1.372

    def lead(t):
        return hold + V(
            (
                0.026 * sin(a) + 0.068 * t * cos(a),
                0.016 * cos(a) + 0.084 * t * sin(a) + 0.031 * sin(pi * t),
                -h * t,
            )
        )

    obj = b.grid(
        "Reins",
        lambda u, v: lead(u) + V((0.013 * cos(tau * v), 0.009 * sin(tau * v), 0)),
        24,
        8,
        umber if i % 2 else leather,
    )
    group = obj.vertex_groups.new(name="Hooks")
    for vert in obj.data.vertices:
        w = min(1, max(0, ((vert.index // 25) / 24 - 0.411) * 4.619))
        group.add([vert.index], w, "REPLACE")
        obj.vertex_groups["Leads"].add([vert.index], 1 - w, "REPLACE")
    b.bone = "Hooks"
    for j in range(3):
        p = lead(0.66 + 0.123 * j) - Y * 0.011
        globe("Brass stud", p, (0.005, 0.003, 0.005), brass, 8)
    b.bone = "Hooks"
    p = lead(1)
    band("D-ring", p - Z * 0.014, 0.016, 0.021, 0.004, brass, Q(X, pi / 2))
    line(p - Z * 0.033, p - Z * 0.078, 0.005, iron)
    b.tube(
        "Snap",
        lambda t: p + V((0.016 * sin(5.744 * t), 0, -0.09 + 0.021 * cos(5.744 * t))),
        lambda t: 0.004,
        brass,
        21,
    )
    b.bone = "Leads"
b.bone = "Loops"
for j in range(6):
    angle = j * 0.732
    h = 0.233 + 0.064 * sin(j * 2)

    def strap(u, v):
        a = tau * u
        w = 0.086 + 0.023 * sin(j * 5) + 0.013 * (v - 0.5)
        return hold + Q(Z, angle) @ V(
            (
                w * sin(a),
                0.009 * sin(3 * a) + 0.026 * (v - 0.5),
                h * (cos(a) - 1) + 0.022 * cos(2 * a),
            )
        )

    cloth("Lead loop", strap, 45, 4, front, lambda u, v: (371 + 7 * v, 391 - 43 * u))
    for v in (0, 1):
        b.tube(
            "Welt",
            lambda t: strap(t, v),
            lambda t: 0.003,
            umber if j % 2 else leather,
            49,
        )
# Three staggered broken rings travelling out of the whistle.
pearl = material("Moon tin", (0.653, 0.817, 0.848))
for i in range(3):
    b.bone = f"Call.{i}"
    p = points[b.bone]
    for j in range(5):

        def wave(t):
            a = (j + 0.86 * t) * tau / 5
            return p + V((0.091 * sin(a), 0.002 * cos(a * 5), 0.091 * cos(a)))

        b.tube(
            "Whistle arc",
            wave,
            lambda t: 0.0022 * sin(t * pi) ** 0.61,
            pearl if j % 2 else tin,
            24,
        )
        globe("Bell note", wave(0), (0.0025, 0.0025, 0.0025), brass, 9)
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


counts = dict(Idle=90, Move=32, Attack=54, Hit=17, Victory=66, Yield=48)


def pose(name, t, p, key, beat):
    rest = sin(p) if name == "Idle" else 0
    listen = beat("Idle", 0.051, 0.308, 0.367, 0.719)
    greet = beat("Idle", 0.427, 0.641, 0.749, 0.981)
    step = sin(p) if name == "Move" else 0
    inhale = beat("Attack", 0, 0.221, 0.266, 0.467)
    whistle = beat("Attack", 0.133, 0.331, 0.681, 0.918) + beat(
        "Victory", 0.031, 0.287, 0.428, 0.617
    )
    sound = beat("Attack", 0.341, 0.439, 0.554, 0.734)
    echo = beat("Attack", 0.537, 0.694, 0.751, 1)
    hit = beat("Hit", 0, 0.193, 0.23, 0.533)
    stagger = beat("Hit", 0.168, 0.507, 0.574, 1)
    trill = beat("Victory", 0.288, 0.361, 0.411, 0.573)
    beckon = beat("Victory", 0.462, 0.717)
    pat = beat("Victory", 0.681, 0.783, 0.817, 0.994)
    hush = beat("Yield", 0.014, 0.251, 0.381, 0.721)
    stoop = beat("Yield", 0.228, 0.744)
    fold = beat("Yield", 0.519, 0.943)
    shift = V(
        (
            0.028 * step
            - 0.046 * inhale
            + 0.061 * sound
            - 0.052 * hit
            + 0.047 * beckon
            - 0.064 * stoop,
            0.046 * inhale
            - 0.073 * sound
            + 0.066 * hit
            - 0.063 * beckon
            + 0.039 * stoop,
            0.003 * rest
            - 0.026 * step**2
            - 0.037 * inhale
            - 0.046 * sound
            - 0.029 * echo
            - 0.074 * stagger
            - 0.134 * beckon
            - 0.159 * stoop,
        )
    )
    key("Root", Q(), shift)
    lean = (
        0.019 * rest
        + 0.054 * step**2
        - 0.127 * inhale
        + 0.176 * sound
        + 0.076 * echo
        - 0.284 * hit
        + 0.19 * stagger
        - 0.112 * trill
        + 0.29 * beckon
        + 0.117 * hush
        + 0.343 * stoop
    )
    twist = (
        0.105 * listen
        - 0.143 * step
        - 0.257 * inhale
        + 0.187 * sound
        - 0.127 * echo
        + 0.317 * hit
        - 0.241 * stagger
        + 0.316 * trill
        - 0.311 * beckon
        - 0.256 * hush
        + 0.142 * fold
    )
    spine = (
        Q(X, lean)
        @ Q(Z, twist)
        @ Q(
            Y,
            0.05 * step
            - 0.079 * listen
            - 0.132 * inhale
            + 0.105 * sound
            + 0.145 * hit
            + 0.146 * beckon
            - 0.15 * stoop,
        )
    )
    key("Spine", spine)
    head = (
        Q(
            Z,
            -0.087
            + 0.478 * listen
            - 0.243 * greet
            + 0.102 * step
            + 0.242 * inhale
            - 0.25 * sound
            + 0.266 * echo
            + 0.352 * hit
            - 0.487 * trill
            + 0.448 * beckon
            - 0.491 * hush
            + 0.163 * fold,
        )
        @ Q(
            X,
            0.037 * rest
            + 0.104 * listen
            - 0.123 * inhale
            - 0.126 * sound
            + 0.184 * echo
            - 0.194 * hit
            + 0.143 * stagger
            - 0.126 * trill
            + 0.129 * beckon
            + 0.123 * pat
            + 0.282 * fold,
        )
        @ Q(
            Y,
            0.163 * listen
            - 0.126 * greet
            + 0.094 * inhale
            - 0.092 * echo
            - 0.239 * hit
            + 0.154 * trill
            - 0.146 * pat
            + 0.132 * fold,
        )
    )
    key("Head", head)
    key(
        "Braid",
        Q(
            Y,
            0.13 * step
            + 0.146 * listen
            - 0.181 * greet
            + 0.331 * inhale
            - 0.294 * sound
            + 0.245 * echo
            - 0.376 * hit
            + 0.296 * trill
            - 0.314 * beckon
            + 0.242 * hush,
        )
        @ Q(X, -0.144 * step - 0.171 * sound - 0.23 * stoop),
    )
    key(
        "Lock",
        Q(
            Y,
            -0.146 * step
            + 0.231 * greet
            - 0.258 * inhale
            + 0.208 * echo
            + 0.314 * hit
            + 0.119 * pat
            - 0.197 * fold,
        ),
    )
    key(
        "Scarf",
        Q(
            Y,
            0.087 * rest
            + 0.096 * step
            - 0.191 * inhale
            + 0.194 * sound
            - 0.24 * hit
            + 0.179 * trill
            - 0.231 * beckon,
        ),
    )
    key(
        "Satchel",
        Q(
            X,
            0.147 * step
            + 0.122 * inhale
            - 0.117 * sound
            + 0.116 * echo
            + 0.179 * hit
            - 0.131 * beckon
            - 0.239 * stoop,
        )
        @ Q(
            Y,
            0.136 * step
            + 0.082 * greet
            - 0.199 * inhale
            + 0.237 * sound
            + 0.176 * hit
            + 0.215 * trill
            - 0.127 * beckon
            + 0.196 * fold,
        ),
    )
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.147 * step)
            + Z * (0.093 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.244 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -0.171 * s * step
                - 0.091 * sound
                + 0.093 * hit
                - 0.123 * beckon
                - 0.136 * stoop,
            )
            @ Q(
                Y,
                -s * (0.052 * sound + 0.047 * stagger + 0.114 * beckon + 0.134 * stoop),
            ),
            Z * (0.064 * beckon + 0.092 * stoop),
        )
    # Anchor the mouthpiece on the seam of the measured lips even through
    # the head turn. The palm and elbow are solved from this contact.
    lip = points["Head"] + head @ (lip_point - points["Head"])
    direction = V(
        (-0.118 + 0.162 * trill, 1, 0.256 + 0.032 * sound - 0.227 * trill)
    ).normalized()
    pin = Z.rotation_difference(direction) @ axis.inverted()
    hand = points["Hand.-1"] + V(
        (
            -0.034 * step - 0.042 * listen - 0.136 * hit - 0.096 * beckon,
            -0.034 * rest - 0.025 * listen - 0.044 * hit - 0.031 * stoop,
            0.03 * rest
            + 0.032 * step
            - 0.041 * greet
            + 0.127 * inhale
            + 0.056 * hit
            - 0.107 * stagger
            - 0.129 * beckon
            + 0.096 * hush
            - 0.241 * stoop,
        )
    )
    angle = Q(
        Y,
        0.146 * step
        - 0.189 * listen
        + 0.123 * inhale
        - 0.579 * hit
        + 0.239 * stagger
        - 0.266 * beckon
        + 0.541 * hush
        - 0.486 * stoop,
    ) @ Q(X, 0.12 * rest - 0.214 * greet - 0.221 * hit + 0.314 * beckon - 0.391 * fold)
    hand = hand.lerp(lip - pin @ mouthpiece, whistle)
    angle = angle.slerp(pin, whistle)
    reach(key, ["Arm.-1", "Forearm.-1", "Hand.-1"], hand, V((-0.823, 0.12, -1)), angle)
    key("Implement")
    # An upward jerk on the leads precedes the whistle. The hanging
    # snap hooks and the empty loops swing with distinct phase delays.
    left = points["Hand.1"] + V(
        (
            0.03 * step
            + 0.084 * greet
            + 0.124 * inhale
            + 0.143 * sound
            + 0.013 * hit
            + 0.066 * trill
            - 0.017 * beckon
            - 0.129 * hush
            - 0.156 * stoop,
            0.143 * step
            - 0.229 * greet
            - 0.214 * inhale
            - 0.133 * sound
            - 0.117 * echo
            - 0.049 * hit
            - 0.228 * trill
            - 0.313 * beckon
            - 0.196 * hush
            - 0.171 * stoop,
            0.025 * rest
            + 0.038 * step**2
            + 0.184 * greet
            + 0.389 * inhale
            + 0.147 * sound
            + 0.221 * hit
            + 0.048 * stagger
            + 0.397 * trill
            + 0.346 * beckon
            - 0.068 * pat
            + 0.481 * hush
            + 0.397 * stoop,
        )
    )
    q = Q(
        X,
        -lean
        + 0.157 * step
        + 0.156 * inhale
        - 0.134 * sound
        - 0.224 * hit
        + 0.213 * beckon
        - 0.149 * pat,
    ) @ Q(
        Y,
        -0.118
        + 0.049 * rest
        - 0.161 * greet
        - 0.242 * inhale
        - 0.112 * echo
        + 0.129 * hit
        - 0.171 * trill
        + 0.081 * hush,
    )
    reach(key, ["Arm.1", "Forearm.1", "Hand.1"], left, V((1, 0.689, -0.173)), q)
    key("Leads")
    key(
        "Loops",
        Q(
            X,
            -0.196 * step
            + 0.253 * greet
            + 0.261 * inhale
            - 0.364 * sound
            + 0.236 * echo
            - 0.27 * hit
            + 0.252 * trill
            + 0.231 * pat
            + 0.115 * fold,
        )
        @ Q(
            Y,
            0.07 * rest
            - 0.151 * inhale
            + 0.127 * sound
            + 0.119 * beckon
            - 0.153 * hush,
        ),
    )
    key(
        "Hooks",
        Q(
            X,
            0.162 * step
            - 0.218 * greet
            - 0.191 * inhale
            + 0.248 * sound
            - 0.316 * echo
            + 0.243 * hit
            - 0.256 * trill
            - 0.155 * pat
            + 0.199 * stoop,
        ),
    )
    for i in range(3):
        bone = f"Call.{i}"
        start = 22 + 3 * i
        u = max(0, min(1, (t * 54 - start) / 16))
        visible = beat(
            "Attack", start / 54, (start + 2) / 54, (start + 12) / 54, (start + 16) / 54
        )
        active = beat(
            "Attack", (start - 2) / 54, start / 54, (start + 16) / 54, (start + 18) / 54
        )
        focus = V(
            (
                0.019 * sin(tau * u + i),
                -0.486 - 1.761 * u,
                1.493 - 0.357 * u + 0.039 * cos(4 * u + i),
            )
        )
        key(
            bone, Q(Y, visible * (i + 2.8 * u)), active * (focus - points[bone] - shift)
        )
        control = rig.pose.bones[bone]
        control.scale = V((1, 1, 1)) * max(0.0001, visible * (0.642 + 5.074 * u))
        control.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, counts.values(), pose)
