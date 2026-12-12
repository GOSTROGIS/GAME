"""Perrin Lark, letterer of the Graven March. Reopen his studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Perrin Lark"]
# The old robe and scan include the tablet fused to Perrin's shoulder.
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


pivot = V((0, -0.037, 1.733))
joint("Root", (0, 0, 0.946))
joint("Spine", (0, 0, 0.964), "Root")
joint("Head", (0, -0.021, 1.592), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.107, 0.011, 0.946), "Root")
    joint("Shin" + k, (s * 0.134, -0.089 + 0.062 * s, 0.532), "Thigh" + k)
    joint("Foot" + k, (s * 0.157, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 1.049), "Root")
    joint("Arm" + k, (s * 0.201, 0.003, 1.468), "Spine")
    joint("Forearm" + k, (s * 0.288, -0.011, 1.161), "Arm" + k)
    joint(
        "Hand" + k,
        (-0.306, -0.148, 0.897) if s < 0 else (0.281, -0.294, 1.294),
        "Forearm" + k,
    )
joint("Implement", (-0.002, 0, 1), "Hand.1")
bones["Implement"].head = bones["Hand.1"].head
bones["Implement"].tail = bones["Implement"].head + 0.093 * Z
joint("Mallet", bones["Hand.-1"].head, "Hand.-1")
knot = V((-0.063, -0.213, 1.036))
joint("Bow", knot, "Root")
for i in range(3):
    joint(f"Chisel.{i}", knot + V(((i - 1) * 0.042, -0.02, -0.041)), "Bow")
for i in range(14):
    joint(f"Chip.{i}", (0, 0, 1.24), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(707)
front = paint("Light on rust", folder / "march-concepts/perrin_lark.webp")
back = paint(
    "The letterer's back", folder / "march-back-paintings/perrin_lark-rear.webp"
)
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
blue = material("Indigo", (0.027, 0.061, 0.157))
silk = material("Moonlit blue", (0.114, 0.212, 0.367))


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

# Loose brown breeches and the deeply folded cuff above the boot.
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
        lambda u, v: (313 + s * 81 + 17 * sin(tau * u), 601 - v * 47),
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
    for upper in (True, False):
        b.bone = ("Thigh" if upper else "Shin") + k
        a = points[b.bone]
        end = points[("Shin" if upper else "Foot") + k]
        axis = end - a

        def leg(u, v):
            a0 = u * tau
            r = (
                0.11 - 0.016 * v
                if upper
                else 0.094 - 0.018 * v + 0.024 * exp(-(((v - 0.622) / 0.177) ** 2))
            )
            r += (
                0.004 * sin(8 * a0 + 6 * v)
                + 0.007 * sin(26 * v + 3 * a0)
                + 0.004 * cos(43 * v - 2 * a0)
            )
            return (
                a
                + axis * (v - 0.103)
                + V((r * sin(a0), -r * 1.071 * cos(a0), 0.006 * sin(3 * a0 + 13 * v)))
            )

        cloth(
            "Trouser",
            leg,
            37,
            31,
            back,
            lambda u, v: (
                315 + 66 * s + 18 * sin(tau * u),
                435 + 67 * v + 37 * (not upper),
            ),
        )
        globe("Gusset", a, (0.094, 0.094, 0.102), leather)
    b.bone = "Apron" + k

    def apron(u, v):
        t = u if s > 0 else 1 - u
        a = s * (pi * t + 0.102 * (1 - v) * sin(6 * t + 0.6))
        fold = 0.009 * cos(19 * a + v) + 0.005 * sin(43 * a + 4 * v)
        r = 0.211 + 0.091 * (1 - v) ** 1.52 + fold
        z = (
            0.544
            + 0.108 * (s > 0)
            + 0.061 * sin(5 * t)
            + 0.025 * sin(2 * a)
            + 0.008 * sin(43 * t)
            + 0.003 * cos(113 * t)
        )
        return V((r * sin(a), -0.807 * r * cos(a), z + (1.083 - z) * v))

    obj = cloth(
        "Riven apron",
        apron,
        71,
        33,
        back,
        lambda u, v: (308 + apron(u, v).x * 187, 373 - 97 * v + 8 * sin(11 * u)),
    )
    g = obj.vertex_groups.new(name="Root")
    for vert in obj.data.vertices:
        w = min(1, max(0, (vert.co.z - 0.713) * 3.35))
        g.add([vert.index], w, "REPLACE")
        obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
    b.tube("Hem", lambda t: apron(t, 0), lambda t: 0.0035, leather, 71)
    for i in range(28):
        p = apron((i + 0.28) / 28, 0)
        line(
            p, p + X * 0.003 * sin(7 * i) - Z * rng.uniform(0.004, 0.029), 0.0016, hemp
        )

    def flap(u, v):
        a = 1.21 * u - 0.16 + 0.093 * v
        w = 0.321 - 0.111 * v + 0.005 * sin(16 * a + 3 * v)
        return V(
            (
                s * w * sin(a),
                -s * 0.813 * w * cos(a),
                0.594 + 0.014 * u + 0.067 * sin(a) + v * (0.432 - 0.069 * sin(a)),
            )
        )

    cloth(
        "Apron overlap", flap, 32, 17, front, lambda u, v: (333 + 42 * u, 389 - 109 * v)
    )
    b.tube("Apron edge", lambda u: flap(u, 0), lambda u: 0.003, umber)
    for j in range(21):
        p = flap(j / 21, 0)
        line(p, p + 0.013 * X * s, 0.0018, hemp)

b.bone = "Root"
for side in (-1, 1):
    p = V((side * 0.132, 0.146, 1.027))
    line(p - Z * 0.092, p + Z * 0.047, 0.012, umber)
    band("Latten loop", p, 0.017, 0.032, 0.004, brass, Q(X, pi / 2))
    globe("Rivet", p - Z * 0.071 + Y * 0.012, (0.007, 0.006, 0.007), brass, 10)
for j in range(2):
    q = Q(Y, 0.109 * (-1) ** j)
    p = V((0, 0, 1.043 + 0.057 * j))
    profile(
        "Belt",
        p,
        [(-0.031, 0.221, 0.182, 0), (0.031, 0.221, 0.182, 0)],
        back,
        lambda u, v: (306 + 37 * sin(tau * u), 263 - 9 * v),
        turn=q,
    )
    for side in (-1, 1):
        band(
            "Belt binding", p + q @ (Z * side * 0.029), 0.221, 0.182, 0.003, leather, q
        )
band("Buckle", V((0.079, -0.18, 1.074)), 0.03, 0.023, 0.005, brass, Q(X, pi / 2))

# Laced waistcoat, pointed fronts and battered lapels.
b.bone = "Spine"
profile(
    "Shirt",
    V(),
    [
        (1.006, 0.152, 0.122, 0),
        (1.283, 0.18, 0.137, 0),
        (1.423, 0.204, 0.133, 0),
        (1.477, 0.204, 0.108, 0),
        (1.51, 0.129, 0.094, 0),
        (1.555, 0.068, 0.072, 0),
    ],
    back,
    lambda u, v: (387 + 11 * sin(tau * u), 208 - 51 * v),
)
for s in (-1, 1):

    def vest(u, v):
        l = u if s > 0 else 1 - u
        cut = 0.052 * max(0, 0.235 - v) ** 0.4 + 0.432 * max(0, (v - 0.612) / 0.388)
        a = s * (pi * l + cut * (1 - l))
        ease = 0.012 * sin(37 * v + 3 * a) * exp(
            -(((v - 0.246) / 0.207) ** 2)
        ) + 0.003 * cos(11 * v - 14 * a)
        w = 0.189 + 0.039 * v - 0.113 * v**16 + ease
        d = 0.145 + 0.015 * sin(v * pi) - 0.067 * v**15 + ease
        z = 1.073 - 0.031 * exp(-27 * l) + 0.02 * cos(a * 3) + 0.473 * v
        return V((w * sin(a), -d * cos(a), z))

    def dye(u, v):
        x, y, z = vest(u, v)
        return (310 + 217 * x, 215 - v * 101 + 7 * sin(6 * u))

    cloth("Russet waistcoat", vest, 55, 43, back, dye)
    b.tube("Piping", lambda t: vest(t, 0), lambda t: 0.0035, umber, 47)

    def lapel(u, v):
        a = s * (0.019 + 0.728 * v + 0.331 * u + 0.063 * sin(pi * u))
        return V(
            (
                (0.226 - 0.061 * v) * sin(a),
                -(0.171 - 0.043 * v) * cos(a),
                1.283 + 0.193 * v + 0.043 * u,
            )
        )

    cloth(
        "Lapel",
        lapel,
        12,
        27,
        front,
        lambda u, v: (284 + 44 * (s == 1) + 9 * u, 136 - 28 * v),
    )
    b.tube("Lapel welt", lambda t: lapel(1, t), lambda t: 0.003, umber)

    def collar(u, v):
        a = s * (0.124 + 3.02 * u)
        return V(
            (
                (0.112 - 0.026 * v) * sin(a),
                -(0.107 - 0.014 * v) * cos(a),
                1.507 + 0.058 * v + 0.008 * sin(3 * a),
            )
        )

    cloth(
        "Linen collar", collar, 36, 9, front, lambda u, v: (213 + 12 * u, 167 + 26 * v)
    )
    b.tube("Collar welt", lambda t: collar(t, 1), lambda t: 0.003, hemp)
# Neck cloth tucked into the front of the shirt.
b.bone = "Spine"
globe("Tie knot", V((0, -0.112, 1.513)), (0.031, 0.025, 0.032), umber)
for s in (-1, 1):

    def tie(u, v):
        return V(
            (
                s * 0.026 * (u - 0.5) + s * 0.012 * v,
                -0.125 - 0.028 * v + 0.007 * sin(u * 8),
                1.509 - 0.104 * v,
            )
        )

    cloth("Scarf", tie, 12, 16, front, lambda u, v: (310 + 7 * u, 106 + 18 * v))
for j in range(5):
    p = V((0.007, -0.16 - 0.003 * sin(j), 1.104 + 0.042 * j))
    globe("Button", p, (0.011, 0.006, 0.011), brass)
    globe("Well", p - Y * 0.005, (0.005, 0.003, 0.005), leather, 10)
for j in range(7):
    z = 1.177 + 0.046 * j
    for s in (-1, 1):
        line(
            V((0.021 * s, 0.16, z)), V((-0.021 * s, 0.161, z + 0.024)), 0.0028, leather
        )
for s in (-1, 1):
    line(V((s * 0.021, 0.157, 1.202)), V((s * 0.021, 0.156, 1.487)), 0.003, umber)
band("Back cinch", V((0, 0, 1.141)), 0.204, 0.154, 0.012, leather)
band("Clasp", V((0, 0.167, 1.142)), 0.022, 0.018, 0.004, brass, Q(X, pi / 2))
# The three steel letters are independently suspended. The ribbon keeps
# the reflected blue of the original front painting even in shadow.
band("Ribbon belt", V((0, 0, 1.042)), 0.225, 0.188, 0.009, blue)
line(V((-0.069, -0.177, 1.047)), knot, 0.011, blue)
b.bone = "Bow"
for s in (-1, 1):

    def loop(u, v):
        a = tau * u
        r = 0.045 + 0.014 * (v - 0.5)
        return knot + V(
            (
                s * r * (1 - cos(a)),
                -0.013 - 0.019 * sin(a),
                0.028 * sin(a) - 0.037 * (1 - cos(a)) + 0.02 * (v - 0.5),
            )
        )

    b.grid("Silk loop", loop, 29, 5, blue)
    b.tube("Blue silk edge", lambda t: loop(t, 1), lambda t: 0.002, silk, 28)
globe("Knot", knot - Y * 0.018, (0.022, 0.018, 0.014), blue)
for i in range(3):
    b.bone = f"Chisel.{i}"
    p = points[b.bone]
    q = Q(Y, (1 - i) * 0.164)
    line(knot, p, 0.006, blue)
    spin(
        "Grip",
        p,
        [
            (-0.139, 0.013),
            (-0.112, 0.016),
            (-0.053, 0.014),
            (-0.031, 0.017),
            (-0.023, 0.014),
            (-0.004, 0.011),
            (0, 0),
        ],
        umber,
        16,
        q,
    )
    for h in (-0.141, -0.037, -0.019):
        band("Ferrule", p + q @ (h * Z), 0.016, 0.016, 0.0035, brass, q)
    profile(
        "Chisel",
        p,
        [
            (-0.241, 0.024, 0.004, 0),
            (-0.233, 0.023, 0.007, 0),
            (-0.184, 0.011, 0.011, 0),
            (-0.131, 0.012, 0.012, 0),
        ],
        iron,
        None,
        8,
        q,
    )

# Rolled sleeves, exposed forearms, veins and callused fingers.
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Arm" + k
    shoulder = points[b.bone]
    elbow = points["Forearm" + k]
    axis = elbow - shoulder
    q = Z.rotation_difference(axis.normalized())

    def sleeve(u, v):
        a = tau * u
        r = (
            0.077
            + 0.006 * sin(7 * a + 3 * v)
            + 0.003 * cos(14 * a - 2 * v)
            + 0.006 * cos(33 * v + a * 3)
        )
        r *= min(1, 0.43 + 4 * v)
        return (
            shoulder + axis * (1.265 * v - 0.193) + q @ V((r * sin(a), -r * cos(a), 0))
        )

    cloth(
        "Gathered linen",
        sleeve,
        44,
        35,
        back,
        lambda u, v: (310 + s * 86 + 14 * sin(tau * u), 118 + 94 * v),
    )
    globe("Shoulder", shoulder, (0.078, 0.079, 0.075), hemp)
    for i in range(3):

        def cuff(u, v):
            a = tau * u
            r = 0.084 + 0.009 * sin(pi * v) + 0.003 * cos(7 * a + 4 * v)
            return elbow + q @ V(
                (
                    r * sin(a),
                    -r * cos(a),
                    -0.051 + 0.024 * i + 0.033 * v + 0.008 * sin(4 * a + i),
                )
            )

        cloth(
            "Roll",
            cuff,
            37,
            6,
            front,
            lambda u, v: (212 + 13 * sin(tau * u), 198 + 11 * v),
        )
    b.bone = "Forearm" + k
    wrist = points["Hand" + k]
    axis = wrist - elbow
    q = Z.rotation_difference(axis.normalized())
    globe("Elbow", elbow, (0.071, 0.07, 0.069), flesh)
    profile(
        "Forearm",
        elbow,
        [
            (-0.021, 0.064, 0.063, 0),
            (0.037, 0.069, 0.069, 0),
            (0.091, 0.061, 0.062, 0),
            (0.163, 0.048, 0.047, 0),
            (0.215, 0.037, 0.039, 0),
            (axis.length - 0.048, 0.034, 0.037, 0),
            (axis.length - 0.007, 0.031, 0.032, 0),
        ],
        front,
        lambda u, v: (219 + 9 * sin(tau * u), 233 + 67 * v),
        turn=q,
    )
    for j in (-1, 1):

        def vein(t):
            r = 0.067 - 0.037 * t
            return (
                elbow
                + axis * t
                + q
                @ V(
                    (
                        r * sin(0.48 * j + 0.24 * sin(t * 7)),
                        r * cos(0.48 * j + 0.24 * sin(t * 7)),
                        0,
                    )
                )
            )

        b.tube("Vein", vein, lambda t: 0.0024 * sin(pi * t), flesh, 15)
    b.bone = "Hand" + k
    globe("Palm", wrist, (0.05, 0.044, 0.062), flesh)
    for j in range(4):

        def finger(t):
            if s < 0:
                a = -1.86 + t * 3.433
                return wrist + V(
                    (0.034 * sin(a), -0.035 * cos(a), 0.04 - 0.022 * j - 0.008 * t)
                )
            return wrist + V(
                (
                    0.023 - 0.069 * t,
                    -0.051 * sin(t * pi * 0.719) - 0.012,
                    0.035 - 0.022 * j - 0.009 * t,
                )
            )

        b.tube("Finger", finger, lambda t: 0.013 - 0.003 * t, flesh, 18)
        globe("Nail", finger(0.966) - Y * 0.008, (0.008, 0.003, 0.007), hemp, 12)
    b.tube(
        "Thumb",
        lambda t: wrist
        + V((-s * 0.042 * t, 0.036 * s * sin(t * pi * 0.82), 0.011 + 0.036 * t)),
        lambda t: 0.018 - 0.006 * t,
        flesh,
        15,
    )

# The mallet and slate are parented to their palms. Bring the two contact
# surfaces together in the pose solver without letting either grip drift.
b.bone = "Mallet"
hammer = points["Hand.-1"]
profile(
    "Ash haft",
    hammer,
    [
        (-0.302, 0.016, 0.016, 0),
        (-0.207, 0.017, 0.017, 0),
        (-0.06, 0.019, 0.019, 0),
        (0.063, 0.021, 0.021, 0),
        (0.074, 0.017, 0.017, 0),
        (0.074, 0, 0, 0),
    ],
    front,
    lambda u, v: (228 + 3 * sin(tau * u), 377 - 24 * v),
)
head = hammer - Z * 0.268
profile(
    "Dressed mallet",
    head,
    [
        (-0.081, 0, 0, 0),
        (-0.081, 0.058, 0.06, 0),
        (-0.074, 0.069, 0.069, 0),
        (0.073, 0.069, 0.069, 0),
        (0.081, 0.058, 0.058, 0),
        (0.081, 0, 0, 0),
    ],
    front,
    lambda u, v: (237 + 16 * sin(tau * u), 414 - 24 * v),
    12,
    Q(Y, pi / 2),
)
for s in (-1, 1):
    band("Hoop", head + X * 0.062 * s, 0.068, 0.068, 0.003, iron, Q(Y, pi / 2))
b.bone = "Implement"
slate = points["Hand.1"]
angle = Q(X, 0.427)
stone = material("Fresh limestone", (0.416, 0.353, 0.265))


def plate(u, v, depth):
    return slate + angle @ V((-0.217 + 0.239 * u, depth, -0.116 + 0.294 * v))


for s in (-1, 1):
    cloth(
        "Tablet",
        lambda u, v: plate(u, v, 0.028 * s),
        12,
        16,
        front,
        lambda u, v: (391 + 31 * u - 21 * (1 - v), 189 - 61 * v),
    )
    for j in (0, 1):

        def edge(u, v):
            return (
                plate(u, j, v * 0.056 - 0.028)
                if s < 0
                else plate(j, u, v * 0.056 - 0.028)
            ) + V((0.0012 * sin(u * 67), 0.001 * sin(71 * u + v), 0.0012 * sin(54 * u)))

        cloth(
            "Broken stone", edge, 42, 7, back, lambda u, v: (211 + 13 * v, 141 + 23 * u)
        )
for i in range(4):
    for j in range(6 if i != 3 else 3):
        x = 0.128 + j * 0.119
        y = 0.894 - 0.163 * i
        line(plate(x, y, 0.028), plate(x + 0.038, y - 0.069, 0.028), 0.0026, stone)
        line(
            plate(x + 0.014, y - 0.031, 0.028),
            plate(x + 0.068, y - 0.015, 0.028),
            0.002,
            stone,
        )
for i in range(14):
    b.bone = f"Chip.{i}"
    p = points[b.bone]
    profile(
        "Chip",
        p,
        [
            (-0.009, 0, 0, 0),
            (-0.005, 0.012, 0.007, 0),
            (0.009, 0.007, 0.01, 0),
            (0.013, 0, 0, 0),
        ],
        stone,
        None,
        5,
        Q(X, i * 2),
    )
b.bone = "Spine"
profile(
    "Neck",
    V((0, -0.012, 0)),
    [
        (1.477, 0.086, 0.082, 0),
        (1.536, 0.079, 0.078, 0),
        (1.612, 0.067, 0.071, -0.009),
        (1.687, 0.074, 0.076, -0.004),
    ],
    front,
    lambda u, v: (302 + 4 * sin(tau * u), 79 - 16 * v),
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
        (folder / "march-source-final/perrin_lark/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)
turn = Q(X, 0.078) @ Q(Z, 0.083)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 2.153
    return local(d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Measured stone letterer")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Perrin", mesh)
bpy.context.collection.objects.link(face)
face.parent = rig
face.vertex_groups.new(name="Head").add(list(range(468)), 1, "REPLACE")
face.modifiers.new("Portrait", "ARMATURE").object = rig
for f in mesh.polygons:
    f.use_smooth = True
uv(face, lambda i: (lm[i].x, 1 - lm[i].y))
# The downward glance leaves the inner lid almost flush
# with the cheek. Bring both corneas proud of the fitted surface.
for i in (33, 133, 263, 362):
    mesh.vertices[i].co -= turn @ (Y * (0.005 if i in (33, 133) else 0.0068))
b.eyes(mesh, gaze=0.54, opening=0.0038)
rim = [127, 162, 21, 54, 103, 67, 109, 10, 338, 297, 332, 284, 251, 389, 356]


def temple(u, v):
    a = (u - 0.5) * pi
    p = vs[rim[round(u * 14)]]
    return p.lerp(local(0.088 * sin(a), 0.021, 0.011 + 0.084 * cos(a)), v) + turn @ V(
        (0.005 * sin(a), -0.008, 0.012 * cos(a))
    ) * sin(v * pi)


def brow_color(u, v):
    a = lm[rim[round(14 * u)]]
    return (a.x * 627 * (1 - v) + (326 + 7 * u) * v, a.y * 627 * (1 - v) + 31 * v)


cloth("Continuous forehead", temple, 14, 11, front, brow_color)

beard = material("Pepper beard", (0.076, 0.04, 0.026))
gray = material("Strands of silver", (0.211, 0.149, 0.099))
lip = material("Wind burn", (0.219, 0.092, 0.059))
for i, j in ((33, 133), (362, 263)):
    a, c = vs[i], vs[j]

    def brow(t):
        return a.lerp(c, t) + turn @ V(
            (0, -0.013 - 0.002 * sin(pi * t), 0.012 + 0.005 * sin(pi * t))
        )

    b.tube("Brow", brow, lambda t: 0.0007 + 0.0032 * sin(pi * t), beard, 19)
    for k in range(5):
        b.tube(
            "Tuft",
            lambda t: brow(0.11 + 0.15 * k + 0.125 * t) - Y * 0.003 + Z * 0.003 * t,
            lambda t: 0.00054 * (1 - t),
            gray,
            6,
        )
    b.tube(
        "Lid crease",
        lambda t: a.lerp(c, t)
        + turn @ V((0, -0.007 - 0.003 * sin(pi * t), -0.01 * sin(pi * t))),
        lambda t: 0.0014 * sin(pi * t),
        lip,
        20,
    )
globe(
    "Mouth shadow",
    (vs[13] + vs[14]) * 0.5 + 0.002 * Y,
    (0.022, 0.002, 0.001),
    ink,
    20,
    turn,
)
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
        (-0.102, 0.06, 0.058, 0.008),
        (-0.066, 0.078, 0.071, 0.012),
        (-0.021, 0.084, 0.077, 0.012),
        (0.025, 0.089, 0.079, 0.006),
        (0.059, 0.072, 0.069, 0.009),
        (0.078, 0.054, 0.051, 0.008),
        (0.09, 0.029, 0.033, 0.008),
        (0.094, 0, 0, 0.006),
    ],
    front,
    lambda u, v: (325 + 6 * sin(6 * u), 48 - 17 * v),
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
    end = local(0.082 * sin(a), 0.028 - 0.037 * cos(a), -0.089 + 0.061 * abs(sin(a)))
    return p.lerp(end, v) - Z * (0.014 * sin(pi * v))


cloth(
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (317 + 7 * sin(4 * u), 76 + 8 * v)
)
for i in range(95):
    root = jowl(0.105 + 0.79 * rng.random(), rng.uniform(0, 0.24))
    b.tube(
        "Stubble",
        lambda t: root + V((0.002 * sin(pi * t), -0.003 * t, -0.011 * t)),
        lambda t: 0.0016 * (1 - t),
        beard if i % 4 else gray,
        5,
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
coal = material("Walnut", (0.039, 0.018, 0.011))
# Split moustache, widow's peak, windswept greying ringlets and goatee.
for s in (-1, 1):
    for i in range(12):

        def tuft(t):
            return vs[2] + turn @ V(
                (
                    s * (0.001 * i + 0.021 * t),
                    -0.001 + 0.019 * t * t,
                    0.00029 * i - 0.008 - 0.016 * t,
                )
            )

        b.tube(
            "Whisker",
            tuft,
            lambda t: 0.0018 * (1 - t) + 0.0004,
            beard if i % 3 else gray,
            11,
        )
    for j in range(17):
        p = local(s * (0.051 + j * 0.0014), -0.073 + j * 0.002, -0.045 + j * 0.002)
        b.tube(
            "Sideburn",
            lambda t: p + turn @ V((-0.014 * s * t, -0.006 * sin(t * pi), -0.038 * t)),
            lambda t: 0.0033 * (1 - t) + 0.001,
            gray if j % 3 else beard,
            9,
        )
for i in range(62):
    a = rng.uniform(-0.033, 0.033)
    p = local(a, -0.092 + 0.011 * (a / 0.033) ** 2, -0.082 + rng.uniform(-0.015, 0.002))

    def whisker(t):
        return p + turn @ V(
            (0.005 * sin(6 * t + i) - 0.163 * a * t, -0.004 * sin(pi * t), -0.039 * t)
        )

    b.tube(
        "Beard",
        whisker,
        lambda t: 0.003 * (1 - t) + 0.001,
        gray if i % 3 else beard,
        10,
    )
for i in range(129):
    a = 0.771 + 4.74 * i / 129
    h = rng.uniform(0.063, 0.106)
    length = rng.uniform(0.108, 0.174)
    width = rng.uniform(0.092, 0.109)

    def curl(t):
        a0 = a + 0.093 * sin(18 * t + i) + 0.022 * sin(32 * t - i)
        radius = (
            width * (0.79 + 0.29 * sin(pi * t))
            + 0.009 * cos(15 * t + i)
            - 0.038 * (1 - t) ** 5
        )
        return local(
            radius * sin(a0),
            -radius * cos(a0) + 0.029 * t,
            h - length * t + 0.009 * sin(16 * t + i),
        )

    b.tube(
        "Curl",
        curl,
        lambda t: 0.0032 * (1 - t * t) + 0.00042,
        coal if i % 3 else (gray if i % 11 == 0 else beard),
        25,
    )
# Wisps above a receding temple. Break up the harsh edge of the
# portrait under the left ear with salt-and-pepper sideburns.
for s in (-1, 1):
    for i in range(24):
        h = 0.048 + rng.random() * 0.032

        def wisp(t):
            return local(
                s * (0.079 - 0.044 * t + 0.004 * sin(t * 16 + i)),
                -0.056 + 0.04 * t + 0.011 * cos(t * 14 + i),
                h + 0.041 * t + 0.009 * sin(11 * t + i),
            )

        b.tube(
            "Loose curl",
            wisp,
            lambda t: 0.0029 * (1 - t) + 0.00037,
            gray if i % 4 == 0 else coal,
            20,
        )
    for i in range(19):
        p = local(s * (0.075 + 0.005 * sin(i * 5)), -0.018 - i * 0.0024, -0.024)
        b.tube(
            "Sideburn",
            lambda t: p
            + turn
            @ V(
                (
                    -0.016 * s * t + 0.003 * cos(8 * t + i),
                    -0.003 * sin(t * pi),
                    -0.049 * t,
                )
            ),
            lambda t: 0.0031 * (1 - t) + 0.0006,
            beard if i % 3 else gray,
            10,
        )
for i in range(2):

    def crease(t):
        return local(
            0.042 * (t - 0.5),
            -0.097 - 0.013 * sin(t * pi) - 0.004 * i,
            0.052 + 0.007 * i + 0.0014 * sin(t * 9),
        )

    b.tube("Brow line", crease, lambda t: 0.001 * sin(pi * t), lip, 19)
# Short flyaways bridging the receding hairline and a split forelock.
for i in range(29):
    off = rng.uniform(-0.006, 0.006)

    def forelock(t):
        return local(
            -0.04 + 0.082 * t + 0.016 * sin(t * 5 + i) * t,
            -0.034 - 0.069 * t + off,
            0.095 + 0.015 * sin(t * 5) + off + 0.008 * cos(13 * t + i),
        )

    b.tube(
        "Forelock",
        forelock,
        lambda t: 0.0022 * (1 - t) + 0.00051,
        coal if i % 6 else gray,
        19,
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


counts = dict(Idle=90, Move=30, Attack=50, Hit=18, Victory=64, Yield=48)


def pose(name, t, p, key, beat):
    breath = sin(p) if name == "Idle" else 0
    step = sin(p) if name == "Move" else 0
    read = beat("Idle", 0.14, 0.371, 0.583, 0.943)
    measure = beat("Attack", 0, 0.187, 0.227, 0.369)
    lift = beat("Attack", 0.135, 0.391, 0.412, 0.6)
    strike = beat("Attack", 0.413, 0.6, 0.608, 0.854)
    brace = beat("Attack", 0.191, 0.431, 0.684, 0.981)
    bounce = beat("Attack", 0.608, 0.704, 0.72, 0.968)
    hit = beat("Hit", 0, 0.217, 0.279, 0.858)
    recover = beat("Hit", 0.196, 0.431, 0.503, 1)
    pride = beat("Victory", 0.057, 0.35, 0.489, 0.79)
    view = beat("Victory", 0.359, 0.651)
    lower = beat("Yield", 0.04, 0.315, 0.358, 0.68)
    slump = beat("Yield", 0.27, 0.81)
    tired = beat("Yield", 0.44, 0.914)
    twist = (
        0.071 * step
        + 0.094 * read
        + 0.296 * measure
        - 0.284 * lift
        + 0.129 * strike
        - 0.16 * hit
        + 0.104 * pride
        + 0.361 * view
        - 0.14 * lower
    )
    lean = (
        0.018 * breath
        + 0.063 * step**2
        + 0.056 * measure
        - 0.121 * lift
        + 0.258 * strike
        - 0.083 * bounce
        - 0.172 * hit
        + 0.118 * recover
        - 0.09 * pride
        + 0.041 * view
        + 0.287 * slump
    )
    shift = Z * (
        0.004 * breath
        - 0.031 * step**2
        - 0.039 * lift
        - 0.087 * strike
        - 0.048 * hit
        - 0.139 * slump
    ) + X * (0.022 * step + 0.051 * hit - 0.041 * lift)
    key("Root", Q(), shift)
    spine = (
        Q(X, lean)
        @ Q(Z, twist)
        @ Q(Y, 0.047 * step + 0.068 * read - 0.123 * lift + 0.091 * hit + 0.083 * slump)
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            0.217
            + 0.254 * read
            - 0.241 * lift
            - 0.132 * strike
            - 0.093 * step
            - 0.377 * hit
            + 0.114 * view
            - 0.16 * lower,
        )
        @ Q(
            X,
            0.134
            + 0.181 * read
            + 0.051 * measure
            - 0.24 * lift
            + 0.014 * strike
            - 0.288 * hit
            - 0.31 * pride
            + 0.209 * view
            + 0.226 * tired,
        )
        @ Q(Y, 0.052 * breath + 0.079 * view - 0.197 * recover + 0.126 * lower),
    )
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.142 * step)
            + Z * (0.082 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.258 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -0.21 * step * s
                - 0.169 * strike
                + 0.083 * bounce
                + 0.113 * hit
                - 0.286 * slump,
            )
            @ Q(Y, -s * (0.037 * lift + 0.066 * strike + 0.093 * slump)),
        )
    key(
        "Bow",
        Q(
            X,
            -0.113 * step
            - 0.217 * strike
            + 0.223 * bounce
            + 0.114 * hit
            - 0.247 * slump,
        ),
    )
    for i in range(3):
        lag = i * 0.029
        knock = beat("Attack", 0.514 + lag, 0.646 + lag, 0.688 + lag, 0.943 + lag)
        key(
            f"Chisel.{i}",
            Q(
                X,
                -0.052 * breath
                + 0.122 * step
                - 0.133 * lift
                - 0.481 * knock
                + 0.213 * hit
                - 0.093 * view
                - 0.196 * tired,
            )
            @ Q(Y, 0.133 * step + 0.147 * hit + 0.103 * knock * (i - 1)),
        )
    # Turn the slate from reading height to horizontal before contact.
    table = points["Hand.1"] + V(
        (-0.058 * read, -0.037 * read + 0.031 * step, 0.028 * read + 0.026 * breath)
    )
    table = table.lerp(V((0.168, -0.424, 1.149)), brace) + V(
        (
            0.082 * hit - 0.11 * view,
            0.083 * hit + 0.151 * slump - 0.043 * pride,
            -0.023 * strike
            - 0.064 * hit
            + 0.142 * pride
            + 0.042 * view
            - 0.269 * slump,
        )
    )
    book = Q(
        X,
        0.142 * read
        - 0.08 * step
        - 0.197 * hit
        - 0.244 * pride
        + 0.236 * view
        - 0.61 * slump,
    ) @ Q(Y, 0.134 * breath + 0.227 * hit - 0.241 * view)
    book = book.slerp(Q(X, pi / 2 - 0.427), brace)
    reach(key, ["Arm.1", "Forearm.1", "Hand.1"], table, V((0.69, 0.52, -1)), book)
    key("Implement")
    # A traced arc, then a short rebound. At frame 30 the dressed end
    # arrives flush on the written face, exactly .081 above the surface.
    hammer = points["Hand.-1"] + V((-0.041 * breath, -0.112 * step, 0.021 * step**2))
    hammer = hammer.lerp(V((-0.327, -0.341, 1.192)), measure)
    hammer = hammer.lerp(V((-0.413, -0.328, 1.653)), lift)
    hitpoint = table + V((-0.097, -0.031, 0.028))
    hammer = hammer.lerp(hitpoint + V((-0.268, 0, 0.081)), strike) + Z * 0.226 * bounce
    hammer += V(
        (
            -0.12 * hit - 0.101 * pride,
            0.042 * hit - 0.186 * pride - 0.064 * lower,
            0.148 * hit + 0.181 * pride + 0.133 * lower + 0.058 * slump,
        )
    )
    mallet = Q(
        X,
        -0.463
        - 0.083 * step
        + 0.047 * breath
        - 0.486 * hit
        - 0.769 * pride
        - 0.113 * slump,
    ) @ Q(Y, -0.124 - 0.196 * view + 0.282 * lower)
    mallet = mallet.slerp(Q(X, -1.24), measure)
    mallet = mallet.slerp(Q(Y, -2.796) @ Q(X, -0.459), lift)
    mallet = mallet.slerp(Q(Y, -pi / 2), strike)
    reach(
        key, ["Arm.-1", "Forearm.-1", "Hand.-1"], hammer, V((-1, 0.921, -0.109)), mallet
    )
    key("Mallet")
    origin = points["Spine"] + spine @ (hitpoint - points["Spine"])
    for i in range(14):
        k = f"Chip.{i}"
        u = max(0, min(1, (50 * t - 29 - i % 3) / (12 + i % 4)))
        active = beat("Attack", 0.493, 0.569, 0.93, 0.999)
        end = V((0.551 * sin(2.27 * i), -1.99 + 0.272 * cos(4 * i), 0.221))
        point = origin.lerp(end, u) + Z * (u * (1 - u) * (2.01 + 0.722 * sin(3 * i)))
        key(
            k,
            Q(X, active * u * 11) @ Q(Y, active * u * i),
            active * (point - points[k]),
        )
        control = rig.pose.bones[k]
        control.scale = V((1, 1, 1)) * max(0.0001, active * min(1, u * 8, (1 - u) * 6))
        control.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, counts.values(), pose)
