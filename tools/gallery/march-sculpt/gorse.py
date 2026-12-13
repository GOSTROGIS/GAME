"""Etta Gorse, eel smoker of Dunmire. Reopen her studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Etta Gorse"]
# The studio scan fused the oilskin and hands into the draped chest.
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


pivot = V((0, -0.049, 1.596))
joint("Root", (0, 0, 0.946))
joint("Spine", (0, 0, 0.964), "Root")
joint("Head", (0, -0.021, 1.483), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.107, 0.011, 0.946), "Root")
    joint("Shin" + k, (s * 0.134, -0.089 + 0.062 * s, 0.532), "Thigh" + k)
    joint("Foot" + k, (s * 0.157, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 1.049), "Root")
    joint("Arm" + k, (s * 0.204, 0.003, 1.366), "Spine")
    joint("Forearm" + k, (s * 0.392, -0.057, 1.107), "Arm" + k)
    joint(
        "Hand" + k,
        (-0.206, -0.221, 1.094) if s < 0 else (0.407, -0.212, 1.334),
        "Forearm" + k,
    )
joint("Implement", (-0.002, 0, 1), "Hand.1")
bones["Implement"].head = bones["Hand.1"].head
bones["Implement"].tail = bones["Implement"].head + 0.093 * Z
joint("Heel", (0.386, -0.204, 0.015), "Implement")
joint("Fork", (0.42, -0.221, 1.493), "Implement")
joint("Towel", (-0.221, -0.082, 1.067), "Root")
joint("Knot", (0, 0.072, 1.634), "Head")
joint("Tail", (-0.043, 0.146, 1.506), "Knot")
joint("String", (0.099, -0.201, 1.058), "Root")
for i in range(11):
    joint(f"Cinder.{i}", (0, 0, 1.125), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(709)
front = paint("Smokehouse", folder / "march-concepts/etta_gorse.webp")
back = paint("Green kerchief", folder / "march-back-paintings/etta_gorse-rear.webp")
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


# Waxy reflections are part of the oilskin itself. Preserve the high
# highlights from the front painting, and use the reverse for the skirt.
def wax(mat, name):
    o = mat.copy()
    o.name = name
    shader = o.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = 0.398
    return o


oil = wax(front, "Smoked oilskin")
slick = wax(back, "Waterproofed reverse")
pitch = material("Pitch", (0.028, 0.019, 0.014))
cream = material("Flour sack", (0.389, 0.271, 0.156))
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Shin" + k
    p = points["Foot" + k]
    q = Z.rotation_difference((points[b.bone] - p).normalized())

    def boot(u, v):
        a = tau * u
        r = (
            0.078
            + 0.014 * v
            + 0.009 * sin(a * 4 - v * 19)
            + 0.006 * cos(13 * a + 5 * v)
        )
        return p + q @ V((r * sin(a), -r * cos(a), 0.029 + 0.362 * v))

    cloth(
        "Loose boot",
        boot,
        35,
        33,
        front,
        lambda u, v: (240 + 16 * sin(u * tau), 559 - 44 * v),
    )
    for j in range(3):
        b.tube(
            "Wrap",
            lambda t: boot(t, 0.154 + 0.092 * j + 0.068 * sin(tau * t + j)),
            lambda t: 0.008,
            leather,
            47,
        )
    b.bone = "Apron" + k
    for j in range(3):

        def skirt(u, v):
            a = s * pi * (u if s > 0 else 1 - u)
            bottom = (
                [0.28, 0.332, 0.394][j]
                + 0.014 * sin(13 * a + j)
                + 0.026 * cos(4 * a + 0.7 * j)
                + 0.009 * sin(34 * a)
            )
            r = (
                0.218
                + 0.14 * (1 - v) ** 1.471
                + 0.016 * j
                + 0.014 * sin(17 * a + 3 * v)
                + 0.007 * cos(28 * a - v * 4)
            )
            return V((r * sin(a), -0.817 * r * cos(a), bottom + (1.098 - bottom) * v))

        def dye(u, v):
            if j == 0:
                return (282 + 18 * cos(6 * u), 505 - 35 * v)
            if j == 1:
                return (244 + 13 * sin(6 * u), 478 - 36 * v)
            return (300 + 53 * sin(6 * u), 451 - 206 * v)

        obj = cloth("Weather skirt", skirt, 72, 28, slick if j == 2 else back, dye)
        g = obj.vertex_groups.new(name="Root")
        for vert in obj.data.vertices:
            w = max(0, min(1, (vert.co.z - 0.61) * 2.476))
            g.add([vert.index], w, "REPLACE")
            obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
        for i in range(2):
            b.tube(
                "Tarred seam",
                lambda t: skirt(t, 0.012 * i),
                lambda t: 0.003,
                umber if i else pitch,
                88,
            )
# A contrasting rag at the left hip. Carry the woven stripes round the
# folds and let the fringes lag independently of the skirt.
b.bone = "Towel"


def towel(u, v):
    a = -1.519 + 0.771 * u + 0.062 * sin(6 * v)
    r = 0.274 + 0.147 * v + 0.017 * sin(u * 21 + v * 3)
    return V(
        (
            r * sin(a),
            -0.86 * r * cos(a),
            1.113 - v * (0.484 + 0.072 * sin(u * 9) + 0.051 * cos(u * 5)),
        )
    )


cloth("Striped towel", towel, 36, 36, front, lambda u, v: (264 + 33 * u, 273 + 87 * v))
for j in range(4):
    b.tube("Stripe", lambda t: towel(t, 0.293 + j * 0.187), lambda t: 0.004, rust, 36)
for j in range(42):
    a = towel(j / 42, 1)
    line(
        a,
        a + V((-0.012, 0.003, -rng.uniform(0.014, 0.067))),
        0.002,
        cream if j % 4 else umber,
    )
b.bone = "Spine"
profile(
    "Throat",
    V(),
    [
        (1.351, 0.126, 0.13, 0),
        (1.456, 0.072, 0.074, -0.019),
        (1.48, 0.067, 0.068, -0.022),
        (1.503, 0.066, 0.069, -0.022),
        (1.527, 0.063, 0.068, -0.021),
        (1.556, 0.068, 0.068, -0.028),
        (1.589, 0.068, 0.068, -0.033),
    ],
    front,
    lambda u, v: (319 + 6 * sin(6 * u), 109 - 21 * v),
)
profile(
    "Tunic",
    V(),
    [
        (0.962, 0.213, 0.153, 0),
        (1.08, 0.218, 0.16, 0),
        (1.214, 0.239, 0.199, -0.006),
        (1.306, 0.244, 0.191, -0.009),
        (1.379, 0.217, 0.141, 0),
        (1.427, 0.094, 0.096, -0.021),
    ],
    front,
    lambda u, v: (301 + 19 * cos(6 * u), 178 - 67 * v),
)


def bib(u, v):
    a = (u - 0.5) * (2.667 - 1.191 * v)
    r = (
        0.229
        + 0.041 * sin(pi * v)
        + 0.013 * cos(16 * u + 7 * v)
        + 0.009 * sin(33 * u - v * 8)
    )
    return V(
        (
            r * sin(a),
            -0.837 * r * cos(a) - 0.022,
            1.039 + 0.304 * v + 0.017 * cos(u * 9) * v,
        )
    )


cloth("Black bib", bib, 49, 33, oil, lambda u, v: (312 + 67 * u, 194 - 49 * v))
for i in range(3):
    b.tube(
        "Piping",
        lambda t: bib(t, 1 - 0.023 * i),
        lambda t: 0.0041,
        leather if i != 1 else pitch,
        43,
    )
for s in (-1, 1):
    for j in range(4):

        def strap(t):
            a = t * pi
            return V(
                (
                    s * (0.142 + 0.041 * sin(a) + 0.009 * j),
                    -0.182 * cos(a) - 0.005,
                    1.301 + 0.141 * sin(a),
                )
            )

        b.tube(
            "Bib strap", strap, lambda t: 0.0067, leather if j in (0, 3) else umber, 29
        )
        b.tube(
            "Back cross",
            lambda t: strap(1).lerp(V((-s * 0.141 + s * 0.009 * j, 0.188, 1.091)), t)
            + Y * 0.029 * sin(pi * t),
            lambda t: 0.0068,
            leather if j in (0, 3) else umber,
            15,
        )
    p = V((s * 0.151, -0.192, 1.327))
    band("Lug", p, 0.024, 0.022, 0.004, brass, Q(X, pi / 2))
    globe("Stud", p, (0.007, 0.008, 0.007), iron, 12)
    b.tube(
        "Collar",
        lambda t: V(
            (s * 0.135 * t, -0.168 + 0.061 * t, 1.345 + 0.081 * t + 0.013 * sin(16 * t))
        ),
        lambda t: 0.019,
        hemp,
        24,
    )
band("Cross buckle", V((0, 0.223, 1.199)), 0.032, 0.033, 0.005, brass, Q(X, pi / 2))
b.bone = "Root"
for i in range(5):
    b.tube(
        "Rope belt",
        lambda t: V(
            (
                (0.263 + 0.006 * cos(17 * tau * t)) * sin(tau * t),
                -0.223 * cos(tau * t),
                1.064 + 0.013 * i + 0.016 * sin(tau * t + 2 * i),
            )
        ),
        lambda t: 0.0094,
        leather if i % 2 else umber,
        94,
    )
b.bone = "String"
for s in (-1, 1):
    b.tube(
        "Loop",
        lambda t: V(
            (
                0.091 + s * 0.068 * sin(pi * t),
                -0.239 + 0.012 * sin(t * 7),
                1.081 + 0.043 * sin(t * tau),
            )
        ),
        lambda t: 0.0063,
        hemp,
    )
    b.tube(
        "Loose end",
        lambda t: V(
            (
                0.091 + s * 0.046 * t + 0.016 * sin(8 * t),
                -0.239 - 0.054 * t,
                1.081 - (0.197 + 0.056 * s) * t,
            )
        ),
        lambda t: 0.007 * (1 - 0.41 * t),
        hemp,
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
            0.081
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
        lambda u, v: (234 + 15 * sin(7 * u), 131 + 43 * v),
    )
    globe("Shoulder", a, (0.083, 0.084, 0.081), leather)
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
            (0.161, 0.047, 0.043, 0),
            (l - 0.05, 0.032, 0.032, 0),
            (l, 0.037, 0.038, 0),
        ],
        front,
        lambda u, v: (219 + 4 * sin(6 * u) + 42 * v, 194 + 35 * v),
        turn=q,
    )

    def cuff(u, v):
        a = u * tau
        r = (
            0.069
            + 0.008 * cos(11 * a + 6 * v)
            + 0.027 * sin(v * pi)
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
        lambda u, v: (219 + 12 * cos(6 * u), 131 + 43 * v),
    )
    b.tube("Linen hem", lambda t: cuff(t, 1), lambda t: 0.007, hemp, 52)
    b.bone = "Hand" + k
    globe("Palm", wrist, (0.049, 0.044, 0.051), flesh, 22)

    for j in range(4):

        def finger(t):
            return wrist + V(
                (
                    -s * (0.013 + 0.055 * sin(1.889 * t)),
                    0.004 - 0.048 * sin(pi * t) + 0.013 * t,
                    0.034 - 0.022 * j + 0.004 * cos(5 * t) - 0.009 * t,
                )
            )

        b.tube("Curl", finger, lambda t: 0.012 - 0.003 * t, flesh, 18)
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
# Stand collar, gathered under the leather straps.
b.bone = "Spine"
for i in range(3):

    def facing(u, v):
        a = tau * u
        r = 0.146 - 0.026 * v - 0.016 * i + 0.009 * sin(9 * a + i)
        return V(
            (
                r * sin(a),
                -0.019 - r * cos(a),
                1.37 + 0.031 * i + 0.063 * v - 0.035 * cos(a) + 0.014 * sin(a * 3 + i),
            )
        )

    cloth(
        "Hemp collar",
        facing,
        52,
        9,
        front,
        lambda u, v: (267 + 9 * cos(u * 6), 158 - 27 * v),
    )
    b.tube("Fold", lambda t: facing(t, 0.985), lambda t: 0.0042, umber, 51)
b.bone = "Head"
with bpy.data.libraries.load(str(folder / "alma_tern.blend")) as (src, dst):
    dst.objects = ["Measured portrait facial musculature"]
template = dst.objects[0]
faces = [tuple(f.vertices) for f in template.data.polygons if max(f.vertices) < 468]
bpy.data.objects.remove(template, do_unlink=True)
lm = [
    V(p)
    for p in json.loads(
        (folder / "march-source-final/etta_gorse/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)
turn = Q(Z, 0.097) @ Q(X, -0.131) @ Q(Y, -0.061)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 1.925
    return local(d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Measured smoker")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Etta", mesh)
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
    return (a.x * 627 * (1 - v) + (324 + 5 * u) * v, a.y * 627 * (1 - v) + 42 * v)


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
    lambda u, v: (326 + 4 * sin(6 * u), 72 - 16 * v),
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
    end = local(0.063 * sin(a), 0.011 - 0.037 * cos(a), -0.096 + 0.034 * abs(sin(a)))
    return p.lerp(end, v) - turn @ V((-0.005 * sin(a), 0.005 * cos(a), 0.009)) * sin(
        pi * v
    )


# Curl back under the chin with the winding of the original face.
# Sample just inside the cheek to keep the source's edge shadow from
# being stretched across the underside of the jaw.
def cheek_dye(u, v):
    cell = lm[jaw[round(22 * (1 - u))]]
    return ((1 - v) * cell.x * 627 + v * 328, (1 - v) * cell.y * 627 + v * 71)


cloth("Lower cheek", lambda u, v: jowl(1 - u, v), 22, 11, front, cheek_dye)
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
# the tied kerchief. Round the upper lid to follow each measured orbit.
for i in (33, 133, 263, 362):
    mesh.vertices[i].co -= turn @ (Y * (0.0069 if i in (33, 133) else 0.0066))
b.eyes(mesh, gaze=0.505, opening=0.00348)
# The upper lid covers part of the limbus. Keep just a pin of light
# on its surface, visible from the left and right approach.
for eye_part in bpy.context.scene.objects:
    if eye_part.type != "MESH" or not eye_part.name.startswith(
        ("Catchlight", "Lash charcoal", "Hazel")
    ):
        continue
    center = sum((v.co for v in eye_part.data.vertices), V()) / len(
        eye_part.data.vertices
    )
    scale = (
        0.818
        if eye_part.name.startswith("Catchlight")
        else 1.095 if eye_part.name.startswith("Hazel") else 1.159
    )
    for v in eye_part.data.vertices:
        d = turn.inverted() @ (v.co - center)
        d.x *= scale
        if scale < 1:
            d.z *= scale
        v.co = center + turn @ d
    eye_part.data.materials[0].roughness = 0.904

for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.237, 0.185, 0.14, 1)
chestnut = material("Chestnut", (0.051, 0.024, 0.016))
copper = material("Copper", (0.119, 0.069, 0.039))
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
for i in range(66):
    a = 0.941 + 4.369 * i / 65
    h = rng.uniform(0.073, 0.169)
    length = rng.uniform(0.108, 0.158)

    def curl(t):
        k = a + 0.136 * cos(17 * t + i) + 0.077 * sin(12 * t + i)
        return local(
            (0.104 + 0.013 * sin(18 * t + i)) * sin(k),
            -(0.097 + 0.015 * cos(19 * t + i)) * cos(k) + 0.023 * t,
            0.071 - length * t + 0.014 * sin(21 * t + i),
        )

    b.tube(
        "Wisp",
        curl,
        lambda t: 0.0024 * (1 - t * t) + 0.00029,
        chestnut if i % 4 else copper,
        27,
    )
# The damp strands gather under the kerchief, catching the wind where
# it opens behind her left ear. Work in the skull frame so the
# wisps keep their clearance during the downward fork swing.
chestnut.roughness = 0.911
copper.roughness = 0.867
charcoal = material("Smoked roots", (0.024, 0.012, 0.01))
charcoal.roughness = 0.92
breeze = Random(529)


def stray(group, points, width, phase, shade, bend):
    def path(t):
        n = len(points) - 1
        i = max(0, min(n - 1, int(t * n)))
        v = t * n - i
        a, p, q, d = (
            points[max(0, i - 1)],
            points[i],
            points[i + 1],
            points[min(n, i + 2)],
        )
        u = 0.5 * (
            2 * p
            + (q - a) * v
            + (2 * a - 5 * p + 4 * q - d) * v**2
            + (3 * p - a - 3 * q + d) * v**3
        )
        k = phase + 14 * t
        return u + turn @ V((cos(k), sin(k), cos(k * 1.314))) * bend * (0.19 + 0.67 * t)

    b.tube(group, path, lambda t: width * (1 - 0.976 * t**1.63), shade, 26)


for s in (-1, 1):
    for j in range(19):
        v = j / 18
        phase = breeze.uniform(0, tau)
        shade = breeze.choice((charcoal, chestnut, chestnut, copper))
        stray(
            "Smoke curl",
            [
                local(0.023 * s, -0.063, 0.089),
                local(s * (0.036 + 0.019 * v), -0.092, 0.075 + 0.011 * v),
                local(s * 0.069, -0.077, 0.049 + 0.029 * v),
                local(s * 0.094, -0.054, 0.051),
                local(s * 0.115, -0.048, 0.021 + 0.022 * v),
                local(s * (0.116 + 0.019 * v), -0.033, -0.013 - 0.051 * v),
            ],
            0.0011 + 0.00138 * sin(pi * v),
            phase,
            shade,
            0.016,
        )
    for j in range(24):
        v = j / 23
        phase = breeze.uniform(0, tau)
        stray(
            "Temple wave",
            [
                local(0.048 * s, -0.074, 0.068),
                local(0.076 * s, -0.071, 0.044),
                local(0.095 * s, -0.053, 0.021),
                local(0.087 * s, -0.041, -0.009),
                local((0.081 + 0.016 * v) * s, -0.044, -0.034 - 0.039 * v),
            ],
            0.0012 + 0.0013 * sin(pi * v),
            phase,
            chestnut if j % 4 else charcoal,
            0.009,
        )
for j in range(12):
    v = j / 11
    stray(
        "Part",
        [
            local(-0.051, -0.059, 0.079),
            local(-0.031, -0.09, 0.084),
            local(-0.016 + 0.034 * v, -0.098, 0.073),
            local(0.047, -0.085, 0.049 + 0.015 * v),
            local(0.079, -0.068, 0.036 + 0.021 * v),
        ],
        0.00115 + 0.0009 * sin(pi * v),
        v * 6,
        chestnut if j % 3 else charcoal,
        0.009,
    )
# Gathered marsh-green kerchief, biased so the knot stands clear of
# the silhouette when seen from the front.
moss = material("Olive", (0.112, 0.119, 0.034))
reed = material("Reed", (0.181, 0.156, 0.057))


def wrap(u, v):
    a = tau * u
    w = (0.129 + 0.007 * sin(14 * a + v * 4) + 0.004 * cos(21 * a - 7 * v)) * cos(
        v * pi * 0.5
    )
    return local(
        w * sin(a) - 0.021 * v,
        0.047 - 0.997 * w * cos(a),
        0.013 + 0.071 * cos(a) * cos(v * pi * 0.5) + 0.141 * sin(v * pi * 0.5),
    )


def cloth_dye(u, v):
    return (332 + 24 * sin(6 * u), 47 - 28 * v + 6 * sin(4 * u))


kerchief = back.copy()
kerchief.name = "Smoke-dark linen"
kerchief.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.929
cloth("Kerchief", wrap, 73, 28, kerchief, cloth_dye)
for j in range(3):
    b.tube(
        "Kerchief seam",
        lambda t: wrap(t, 0.023 * j),
        lambda t: 0.0029,
        reed if j == 1 else moss,
        93,
    )
b.bone = "Knot"
knot = V((-0.067, 0.109, 1.586))
globe("Knot", knot, (0.053, 0.051, 0.056), moss, 17)
for i in range(3):
    band(
        "Knot twist",
        knot + X * (i - 1) * 0.014,
        0.054,
        0.058,
        0.004,
        reed,
        Q(Y, pi / 2),
    )

    def end(u, v):
        return knot + V(
            (
                -0.114 * v + 0.037 * u + 0.009 * sin(u * 9),
                -0.027 * v + 0.022 * cos(11 * u + v * 2),
                -0.01 + 0.083 * v * (u - 0.5) + 0.023 * sin(4 * v + i),
            )
        )

    cloth("Short tail", end, 15, 20, back, lambda u, v: (349 + 18 * u, 61 + 33 * v))
for i in range(27):
    phase = breeze.uniform(0, tau)
    v = i / 26
    stray(
        "Bed of knot",
        [
            knot + Z * 0.026,
            knot + Z * 0.061 - X * 0.029 + Y * 0.021,
            knot + Y * 0.057 - Z * 0.009 - X * 0.052,
            knot + Y * 0.049 - X * 0.038 - Z * 0.056,
            knot + Y * 0.081 - Z * (0.066 + 0.047 * v),
        ],
        0.00179,
        phase,
        charcoal if i % 2 else chestnut,
        0.018,
    )
b.bone = "Tail"
for s in (-1, 1):

    def tie(u, v):
        return knot + V(
            (
                s * 0.052 * v + 0.076 * (u - 0.5) + 0.021 * sin(6 * v),
                0.079 * sin(v * 2.281) + 0.014 * sin(13 * u + v * 5),
                -0.232 * v + 0.028 * v * s + 0.017 * v * sin(7 * u),
            )
        )

    cloth("Tails", tie, 25, 24, back, lambda u, v: (357 + 17 * u, 69 + 36 * v))
# The spit is a natural fork with stripped bark, knots, pale end grain
# and a soot-darkened heel. Its heel follows the carrying hand exactly.
b.bone = "Implement"
foot = points["Heel"]
fork = points["Fork"]
grip = points["Hand.1"] + V((-0.031, -0.013, 0))


def hazel(t):
    return foot.lerp(grip, t) + V(
        (0.019 * sin(8 * t), 0.014 * sin(5 * t), 0.009 * cos(t * 14))
    ) * sin(pi * t)


def bark(path, r):
    def branch(u, v):
        a = tau * u
        width = r * (
            1.131 - 0.166 * v + 0.116 * sin(9 * a - 7 * v) + 0.109 * cos(24 * v)
        )
        return path(v) + V((width * sin(a), -width * cos(a), 0))

    cloth(
        "Hazel",
        branch,
        23,
        62,
        front,
        lambda u, v: (434 + 2 * cos(6 * u), 458 - 244 * v),
    )
    for i in range(5):
        b.tube(
            "Bark scar",
            lambda t: branch((i + 0.112 * sin(t * 17)) / 5, t),
            lambda t: 0.00152,
            hemp if i == 0 else leather,
            39,
        )


bark(hazel, 0.018)
bark(lambda t: grip.lerp(fork, t), 0.0171)
for i in range(9):
    a = i * 2.394
    p = hazel(0.126 + 0.089 * i)
    r = V((0.022 * sin(a), 0.022 * cos(a), 0.016))
    globe("Burl", p + r * 0.667, (0.015, 0.014, 0.024), umber, 12)
    globe("Scar", p + r, (0.006, 0.006, 0.008), hemp, 9)
spin("Charred foot", foot, [(0, 0), (0, 0.019), (0.044, 0.021), (0.079, 0.019)], pitch)
b.bone = "Fork"
for s in (-1, 1):

    def tine(t):
        return fork + V(
            (
                s * (0.084 * t + 0.014 * sin(t * 4)),
                0.022 * t * s + 0.009 * sin(8 * t),
                (0.202 + s * 0.021) * t,
            )
        )

    bark(tine, 0.0127)
    spin("End grain", tine(1), [(-0.014, 0.013), (0, 0.013), (0.002, 0)], hemp, 15)
    p = tine(0.517)
    line(p, p + V((s * 0.025, 0.009, 0.024)), 0.008, umber)
globe("Crotch", fork, (0.021, 0.022, 0.025), umber)
ember = material("Hot ash", (0.916, 0.178, 0.021))
ember.use_nodes = True
shader = ember.node_tree.nodes.get("Principled BSDF")
shader.inputs["Emission Color"].default_value = (1, 0.113, 0.009, 1)
shader.inputs["Emission Strength"].default_value = 2.418
for i in range(11):
    b.bone = f"Cinder.{i}"
    globe(
        "Coal fleck",
        points[b.bone],
        (0.006, 0.004, 0.009 + 0.011 * sin(i) ** 2),
        ember,
        9,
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


counts = dict(Idle=88, Move=36, Attack=56, Hit=18, Victory=69, Yield=50)
embers = {}


def pose(name, t, p, key, beat):
    rest = sin(p) if name == "Idle" else 0
    sniff = beat("Idle", 0.132, 0.289, 0.426, 0.721)
    inspect = beat("Idle", 0.426, 0.657, 0.701, 0.951)
    step = sin(p) if name == "Move" else 0

    def sweep(a, b, c, d):
        return beat("Attack", a / 56, b / 56, c / 56, d / 56)

    lift = sweep(0, 11, 16, 26)
    draw = sweep(8, 20, 23, 32)
    thrust = sweep(22, 33, 34, 47)
    drift = sweep(33, 39, 43, 53)
    settle = sweep(39, 49, 51, 56)
    hit = beat("Hit", 0, 0.181, 0.237, 0.664)
    flinch = beat("Hit", 0.149, 0.426, 0.524, 1)
    wipe = beat("Victory", 0.057, 0.249, 0.422, 0.68)
    pride = beat("Victory", 0.381, 0.704)
    nod = beat("Victory", 0.62, 0.73, 0.783, 0.96)
    shade = beat("Yield", 0, 0.28, 0.399, 0.76)
    lean = beat("Yield", 0.184, 0.689)
    bend = beat("Yield", 0.523, 0.948)
    shift = V(
        (
            0.024 * step
            + 0.058 * lift
            - 0.053 * draw
            + 0.052 * thrust
            - 0.05 * hit
            + 0.041 * pride
            + 0.095 * lean,
            0.066 * draw - 0.089 * thrust - 0.026 * drift + 0.046 * hit - 0.063 * lean,
            0.004 * rest
            - 0.03 * step**2
            - 0.043 * lift
            - 0.051 * draw
            - 0.076 * thrust
            - 0.061 * drift
            - 0.046 * flinch
            - 0.025 * wipe
            - 0.157 * lean,
        )
    )
    key("Root", Q(), shift)
    pitch = (
        0.023 * rest
        + 0.047 * step**2
        - 0.079 * sniff
        + 0.088 * inspect
        - 0.074 * lift
        - 0.099 * draw
        + 0.243 * thrust
        + 0.116 * drift
        - 0.169 * hit
        + 0.182 * flinch
        + 0.092 * wipe
        - 0.073 * pride
        + 0.336 * lean
    )
    turn = (
        0.115 * step
        + 0.146 * inspect
        - 0.164 * lift
        + 0.428 * draw
        - 0.41 * thrust
        - 0.246 * drift
        + 0.162 * settle
        - 0.256 * hit
        + 0.21 * wipe
        - 0.151 * pride
        - 0.267 * shade
        + 0.178 * bend
    )
    spine = (
        Q(X, pitch)
        @ Q(Z, turn)
        @ Q(
            Y,
            0.064 * step
            - 0.059 * sniff
            + 0.126 * lift
            - 0.184 * draw
            + 0.127 * thrust
            + 0.164 * hit
            - 0.121 * wipe
            + 0.227 * lean,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.086
            + 0.265 * sniff
            + 0.206 * inspect
            - 0.151 * step
            + 0.15 * lift
            - 0.354 * draw
            + 0.413 * thrust
            + 0.217 * drift
            - 0.203 * hit
            - 0.279 * wipe
            + 0.26 * pride
            - 0.278 * shade
            + 0.286 * bend,
        )
        @ Q(
            X,
            -0.025
            - 0.164 * sniff
            + 0.189 * inspect
            + 0.09 * lift
            + 0.061 * draw
            - 0.079 * thrust
            + 0.212 * drift
            - 0.203 * hit
            + 0.19 * flinch
            + 0.165 * wipe
            - 0.141 * pride
            + 0.246 * nod
            + 0.31 * bend,
        )
        @ Q(
            Y,
            0.088 * sniff
            + 0.073 * inspect
            - 0.126 * lift
            + 0.151 * draw
            - 0.179 * flinch
            - 0.127 * pride
            + 0.171 * bend,
        ),
    )
    key(
        "Towel",
        Q(
            X,
            0.157 * step
            + 0.167 * lift
            - 0.126 * draw
            + 0.241 * thrust
            - 0.181 * drift
            + 0.166 * hit
            + 0.131 * wipe
            - 0.19 * lean,
        )
        @ Q(
            Y,
            0.049 * rest
            + 0.214 * draw
            - 0.146 * thrust
            + 0.151 * flinch
            - 0.147 * pride
            + 0.26 * bend,
        ),
    )
    key(
        "String",
        Q(
            Y,
            0.163 * step
            - 0.123 * inspect
            + 0.279 * draw
            - 0.34 * thrust
            + 0.193 * drift
            - 0.231 * hit
            + 0.192 * pride
            - 0.263 * lean,
        ),
    )
    key(
        "Knot",
        Q(
            X,
            0.117 * rest
            + 0.219 * step
            - 0.119 * lift
            + 0.313 * draw
            - 0.213 * thrust
            + 0.349 * hit
            - 0.203 * wipe
            - 0.163 * bend,
        )
        @ Q(
            Z,
            -0.087 * inspect
            + 0.163 * lift
            - 0.33 * draw
            + 0.357 * thrust
            + 0.239 * flinch
            - 0.218 * pride,
        ),
    )
    key(
        "Tail",
        Q(
            Y,
            0.212 * step
            + 0.159 * sniff
            + 0.213 * draw
            - 0.371 * thrust
            + 0.21 * settle
            + 0.31 * hit
            - 0.259 * shade
            + 0.17 * bend,
        ),
    )
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.133 * step)
            + Z * (0.071 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.258 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(X, -s * 0.153 * step - 0.123 * thrust + 0.117 * hit - 0.126 * lean)
            @ Q(
                Y, -s * (0.032 * lift + 0.038 * thrust + 0.039 * flinch + 0.124 * lean)
            ),
            Z * (0.047 * thrust + 0.092 * lean),
        )
    # Work from the heel of the hazel stick, maintaining a fixed floor
    # contact during idle. Remove torso rotation before solving the arm.
    tilt = (
        Q(
            Z,
            0.077 * step
            - 0.172 * lift
            + 0.576 * draw
            - 0.101 * thrust
            - 0.768 * drift
            - 0.214 * hit
            + 0.238 * wipe,
        )
        @ Q(
            X,
            -0.119 * step
            - 0.163 * lift
            + 0.251 * draw
            - 1.392 * thrust
            - 0.367 * drift
            + 0.138 * hit
            - 0.181 * wipe
            - 0.114 * lean,
        )
        @ Q(
            Y,
            0.056 * rest
            - 0.058 * inspect
            - 0.093 * step
            - 0.233 * lift
            - 0.618 * draw
            + 0.042 * thrust
            + 0.087 * drift
            - 0.213 * hit
            - 0.139 * wipe
            - 0.207 * lean,
        )
    )
    world_palm = points["Hand.1"] + V(
        (
            0.025 * step
            + 0.077 * lift
            + 0.064 * draw
            - 0.197 * thrust
            + 0.044 * drift
            + 0.115 * hit
            + 0.082 * wipe
            - 0.078 * lean,
            0.137 * step
            - 0.142 * lift
            + 0.186 * draw
            - 0.354 * thrust
            - 0.062 * drift
            + 0.064 * hit
            - 0.097 * pride
            - 0.133 * lean,
            0.065 * abs(step)
            + 0.213 * lift
            + 0.119 * draw
            - 0.013 * thrust
            + 0.084 * drift
            + 0.059 * settle
            + 0.117 * hit
            + 0.103 * wipe
            + 0.042 * shade,
        )
    )
    rel = points["Heel"] - points["Hand.1"]
    if name == "Idle":
        world_palm = points["Heel"] - tilt @ rel
    world_palm.z += max(0, 0.014 - (world_palm + tilt @ rel).z)
    hand = points["Spine"] + spine.inverted() @ (world_palm - shift - points["Spine"])
    reach(
        key,
        ["Arm.1", "Forearm.1", "Hand.1"],
        hand,
        V((1, 0.279, -0.934)),
        spine.inverted() @ tilt,
    )
    key("Implement")
    key("Heel")
    key("Fork")
    palm = points["Hand.-1"] + V((-0.083 * step**2, -0.083 * step, 0.039 * rest))
    for weight, target in [
        (sniff, (-0.071, -0.283, 1.491)),
        (lift, (-0.238, -0.32, 1.217)),
        (draw, (-0.221, -0.467, 1.312)),
        (thrust, (-0.497, -0.067, 1.139)),
        (drift, (-0.284, -0.173, 1.078)),
        (hit, (-0.233, -0.237, 1.384)),
        (wipe, (-0.049 + 0.079 * sin(11 * t), -0.235, 1.605)),
        (shade, (-0.059, -0.227, 1.532)),
        (lean, (-0.157, -0.308, 1.193)),
    ]:
        palm = palm.lerp(V(target), weight)
    reach(
        key,
        ["Arm.-1", "Forearm.-1", "Hand.-1"],
        palm,
        V((-0.978, 0.197, -0.289)),
        Q(
            Y,
            -0.129
            + 0.127 * step
            - 0.519 * sniff
            - 0.427 * lift
            - 0.364 * draw
            + 0.63 * thrust
            - 0.438 * hit
            - 0.819 * wipe
            - 0.598 * shade,
        )
        @ Q(
            Z, -0.312 * step - 0.51 * draw + 0.241 * thrust - 0.199 * wipe - 0.33 * lean
        ),
    )
    # The charred butt trails sparks in the forward sweep. Retain a
    # per-particle release position so they do not follow the return.
    f = round(counts[name] * t)
    for i in range(11):
        k = f"Cinder.{i}"
        start = 30 + i % 6
        u = min(1, max(0, (f - start) / 12))
        if name == "Attack" and f == start:
            embers[i] = world_palm + tilt @ rel
        origin = embers.get(i, points[k])
        drifted = origin + V(
            (
                0.43 * u * sin(i * 2.412),
                -0.336 * u,
                0.534 * u * cos(i * 4) - 0.762 * u * u,
            )
        )
        drifted.z = max(0.023, drifted.z)
        active = sweep(start - 1, start, start + 12, start + 13)
        visible = sweep(start, start + 2, start + 6, start + 12)
        key(k, Q(Y, visible * i), active * (drifted - points[k] - shift))
        control = rig.pose.bones[k]
        control.scale = V((1, 1, 1)) * max(0.0001, visible)
        control.keyframe_insert("scale", frame=f)


bake(rig, counts.values(), pose)
