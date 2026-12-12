"""Odo Spur, rail greaser of Cinderward. Reopen his studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Odo Spur"]
# The studio scan fused the rag and wrists into the draped chest.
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


pivot = V((0, -0.049, 1.646))
joint("Root", (0, 0, 0.946))
joint("Spine", (0, 0, 0.964), "Root")
joint("Head", (0, -0.021, 1.529), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.107, 0.011, 0.946), "Root")
    joint("Shin" + k, (s * 0.134, -0.089 + 0.062 * s, 0.532), "Thigh" + k)
    joint("Foot" + k, (s * 0.188, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 1.049), "Root")
    joint("Arm" + k, (s * 0.214, 0.003, 1.401), "Spine")
    joint(
        "Forearm" + k,
        (-0.377, -0.118, 1.126) if s < 0 else (0.387, -0.117, 1.141),
        "Arm" + k,
    )
    joint(
        "Hand" + k,
        (-0.086, -0.368, 1.247) if s < 0 else (0.086, -0.352, 1.211),
        "Forearm" + k,
    )
    joint("Grip" + k, bones["Hand" + k].head, "Hand" + k)
joint("Rag", (0, -0.36, 1.229), "Spine")
joint("Horn", (-0.211, -0.118, 1.019), "Root")
joint("Cap", (-0.296, -0.204, 0.887), "Horn")
joint("Spanner", (0.164, -0.192, 1.004), "Root")
joint("Pouch", (0.208, 0.05, 1.061), "Root")
joint("Cravat", (-0.014, -0.179, 1.423), "Spine")
joint("Peak", (0, -0.128, 1.718), "Head")
turn = Q(Z, 0.239) @ Q(X, -0.16) @ Q(Y, -0.079)
for i in range(15):
    joint(f"Oil.{i}", (0, 0, 1.171), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(876)
front = paint("Ember line", folder / "march-concepts/odo_spur.webp")
back = paint("Cinder path", folder / "march-back-paintings/odo_spur-rear.webp")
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
    p = V((0.188 * s, 0.067 * s, 0))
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
        lambda u, v: (308 + s * 69 + 17 * sin(tau * u), 601 - v * 47),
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

steel = material("Burnished steel", (0.167, 0.148, 0.122))
steel.metallic = 0.79
gloss = front.copy()
gloss.name = "Ox horn"
gloss.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.254
pitch = material("Pitch", (0.011, 0.009, 0.008))
pitch.roughness = 0.189
oil = material("Machine oil", (0.321, 0.117, 0.027))
oil.roughness = 0.153


def spot(p, r, mat):
    globe("Spatter", p, (r, r, r), mat, 8)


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
                0.129 + 0.299 * v + 0.021 * sin(6 * angle - 11 * v),
            )
        )

    cloth(
        "Boot folds",
        gaiter,
        42,
        31,
        front,
        lambda u, v: (305 + 62 * s + 17 * sin(6 * u), 503 - 91 * v),
    )
    band("Roll", p + q @ Z * 0.151, 0.086, 0.092, 0.012, umber, q)
    globe("Knee", a, (0.105, 0.11, 0.112), leather)
    b.bone = "Thigh" + k
    hip = points[b.bone]

    def leg(u, v):
        angle = tau * u
        w = (
            0.105
            + 0.036 * sin(pi * v)
            + 0.014 * cos(8 * angle + 3 * v)
            + 0.009 * sin(5 * angle + 14 * v)
        )
        return hip.lerp(a, 1.19 * v - 0.046) + V(
            (w * sin(angle), -w * cos(angle), 0.014 * cos(11 * angle + v * 4))
        )

    cloth(
        "Rail trousers",
        leg,
        43,
        29,
        front,
        lambda u, v: (261 + 22 * sin(u * 6) + 18 * (1 - v), 318 + 112 * v),
    )
    b.tube("Felled seam", lambda t: leg(s * 0.248, t), lambda t: 0.003, umber, 36)
    b.bone = "Apron" + k

    def flap(u, v):
        a = (u - 0.026) * pi * s if s > 0 else -(1.495 + 1.746 * u)
        w = (
            0.209
            + 0.109 * v
            + 0.016 * sin(a * 14 + 5 * v)
            + 0.008 * cos(a * 29 + v * 4)
        )
        length = 0.603 - 0.126 * u if s > 0 else 0.261 + 0.074 * sin(pi * u)
        return V(
            (
                w * sin(a),
                -0.828 * w * cos(a),
                1.051 - length * v + 0.019 * sin(16 * a) * v + 0.011 * sin(61 * a) * v,
            )
        )

    obj = cloth(
        "Asymmetric leathers",
        flap,
        63,
        27,
        front if s > 0 else back,
        lambda u, v: (
            (362 + 31 * sin(6 * u), 249 + 153 * v)
            if s > 0
            else (293 + 36 * sin(6 * u), 257 + 57 * v)
        ),
    )
    base = obj.vertex_groups.new(name="Root")
    for vert in obj.data.vertices:
        w = min(1, max(0, (vert.co.z - 0.664) * 2.726))
        base.add([vert.index], w, "REPLACE")
        obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
    b.tube("Leather hem", lambda t: flap(t, 1), lambda t: 0.0035, leather, 65)
    for j in range(18):
        p = flap(j / 18, 1)
        line(p, p - Z * rng.uniform(0.004, 0.047), 0.002, umber)
b.bone = "Root"


def tab(u, v):
    a = (u - 0.58) * 2.181 - 0.235 * v
    return V(
        (
            (0.229 + 0.055 * v) * sin(a),
            -(0.199 + 0.049 * v) * cos(a),
            1.032 - v * (0.213 + 0.068 * cos(3 * a) + 0.016 * sin(17 * a)),
        )
    )


cloth("Lap leather", tab, 44, 14, front, lambda u, v: (258 + 69 * u, 252 + 48 * v))
for i in range(7):
    spot(tab(0.064 + i * 0.145, 0.874) - Y * 0.004, 0.0053, brass)
b.bone = "Spine"
profile(
    "Neck",
    V(),
    [
        (1.388, 0.107, 0.101, 0),
        (1.463, 0.087, 0.082, -0.014),
        (1.553, 0.077, 0.074, -0.024),
        (1.607, 0.084, 0.084, -0.026),
    ],
    front,
    lambda u, v: (309 + 8 * sin(6 * u), 91 - 22 * v),
)


def vest(u, v):
    a = tau * u
    w = 0.198 + 0.048 * sin(pi * v * 0.963) - 0.123 * v**9 + 0.006 * sin(15 * a - v * 6)
    return V((w * sin(a), -0.811 * w * cos(a) - 0.006, 1.014 + 0.452 * v))


cloth(
    "Striped shirt",
    vest,
    58,
    33,
    front,
    lambda u, v: (311 + 9 * sin(6 * u), 145 - 37 * v),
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
        lambda u, v: (320 + 48 * sin(5 * u), 216 - 87 * v),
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
        depth = 0.82 * sqrt(max(0, w * w - x * x)) + 0.006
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
        cloth("Braces", f, 7, 32, front, lambda u, v: (263 + 7 * u, 98 + 28 * v))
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
for j in range(3):

    def scarf(t):
        a = tau * t
        w = 0.129 + 0.014 * j + 0.006 * sin(a * 7)
        return V(
            (
                w * sin(a),
                -0.011 - w * cos(a),
                1.475 - 0.012 * j - 0.038 * cos(a) ** 2 + 0.019 * sin(3 * a + j),
            )
        )

    b.tube(
        "Neckerchief",
        scarf,
        lambda t: 0.012 + 0.004 * sin(21 * t + j),
        hemp if j != 1 else umber,
        56,
    )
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
        lambda u, v: (374 + 12 * sin(7 * u) + 14 * v, 106 + 38 * v),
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
            (0.131, 0.067, 0.061, 0),
            (0.198, 0.047, 0.043, 0),
            (l - 0.05, 0.032, 0.032, 0),
            (l, 0.037, 0.038, 0),
        ],
        front,
        lambda u, v: (396 + 8 * sin(6 * u) - 35 * v, 171 + 4 * v),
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
        lambda u, v: (390 + 13 * cos(6 * u), 134 + 14 * v),
    )
    for edge in (0, 1):
        cloth(
            "Inner fold",
            lambda u, v: cuff(u, edge).lerp(c + q @ Z * (0.062 * edge), v),
            52,
            4,
            front,
            lambda u, v: (241 + 10 * v, 159 + 11 * u),
        )
    b.tube("Inner seam", lambda t: cuff(t, 0.01), lambda t: 0.014, umber, 47)
    b.tube("Linen hem", lambda t: cuff(t, 1), lambda t: 0.007, hemp, 52)
    profile(
        "Oily glove cuff",
        wrist,
        [
            (-0.119, 0.051, 0.052, 0),
            (-0.097, 0.052, 0.053, 0),
            (-0.028, 0.039, 0.041, 0),
            (0.016, 0.038, 0.038, 0),
        ],
        front,
        lambda u, v: (285 + 7 * sin(6 * u), 178 - 11 * v),
        23,
        q,
    )
    for j in range(3):
        band(
            "Seam",
            wrist - q @ Z * (0.061 + 0.024 * j),
            0.046 + 0.003 * j,
            0.048 + 0.002 * j,
            0.005,
            leather,
            q,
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
        (folder / "march-source-final/odo_spur/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 2.68
    return local(d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Measured rail worker")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Odo", mesh)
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
    return p.lerp(local(0.094 * sin(a), 0.021, 0.011 + 0.084 * cos(a)), v) + turn @ V(
        (0.005 * sin(a), -0.008, 0.012 * cos(a))
    ) * sin(v * pi)


def brow_color(u, v):
    a = lm[rim[round(14 * u)]]
    return (a.x * 627 * (1 - v) + (311 + 6 * u) * v, a.y * 627 * (1 - v) + 34 * v)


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
    lambda u, v: (311 + 4 * sin(6 * u), 56 - 11 * v),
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
    end = local(0.092 * sin(a), 0.028 - 0.037 * cos(a), -0.112 + 0.071 * abs(sin(a)))
    return p.lerp(end, v) - Z * (0.011 * sin(pi * v))


cloth(
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (311 + 4 * sin(4 * u), 46 + 5 * v)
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
    mesh.vertices[i].co -= turn @ (Y * (0.006 if i in (33, 133) else 0.0078))
b.eyes(mesh, gaze=0.539, opening=0.00393)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.301, 0.255, 0.207, 1)
chestnut = material("Chestnut", (0.023, 0.012, 0.009))
copper = material("Copper", (0.077, 0.038, 0.026))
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
salt = material("Salt grey", (0.168, 0.14, 0.123))
for i in range(82):
    a = 1.022 + 4.233 * i / 81
    length = rng.uniform(0.134, 0.216)
    r = rng.uniform(0.091, 0.12)

    def curl(t):
        k = a + 0.123 * cos(17 * t + i) + 0.108 * sin(9 * t + 0.671 * i)
        return local(
            (r + 0.012 * sin(19 * t + i)) * sin(k),
            -r * cos(k) + 0.052 * t,
            0.079 - length * t + 0.011 * sin(17 * t + i),
        )

    b.tube(
        "Tousled lock",
        curl,
        lambda t: 0.0061 * (1 - t * t) + 0.00061,
        chestnut if i % 4 else copper,
        26,
    )
# Salt-and-pepper moustache and beard, seeded on the measured jaw planes.
for s in (-1, 1):
    for i in range(23):
        c = vs[61 if s < 0 else 291]

        def whisker(t):
            return vs[13].lerp(c, t) + turn @ V(
                (
                    s * (0.002 + 0.024 * t * t),
                    -0.011 + 0.00039 * i - 0.007 * sin(pi * t),
                    0.008 + 0.00069 * i - 0.018 * t**3 + 0.007 * sin(pi * t),
                )
            )

        b.tube(
            "Moustache",
            whisker,
            lambda t: 0.0028 * (1 - 0.78 * t),
            salt if i % 8 == 0 else chestnut if i % 3 else copper,
            17,
        )
for tri in faces:
    p = sum((vs[i] for i in tri), V()) / 3
    x, y, z = turn.inverted() @ (p - pivot)
    if (
        z < -0.084 or (z < -0.019 and abs(x) > 0.054) or (z < -0.049 and abs(x) > 0.039)
    ) and y < -0.027:
        h = rng.uniform(0.013, 0.039)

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
            lambda t: 0.0042 * (1 - t * t) + 0.00027,
            rng.choice([salt, copper, copper, chestnut, chestnut, chestnut]),
            9,
        )
for i in range(43):
    a = i * 2.399
    p = vs[152] + turn @ V((0.029 * cos(a), -0.006 + 0.012 * sin(a), 0.014))
    b.tube(
        "Chin beard",
        lambda t: p
        + turn
        @ V(
            (
                0.003 * sin(t * 5 + a),
                -0.004 * sin(pi * t),
                -(0.029 + 0.007 * cos(a * 3)) * t,
            )
        ),
        lambda t: 0.0039 * (1 - t * t),
        salt if i % 5 == 0 else copper if i % 3 else chestnut,
        13,
    )
# Low, rumpled eight-panel cap over a hardened peak.
hat = local(0, 0.006, 0.069)
angle = turn @ Q(Y, -0.108) @ Q(X, -0.041)


def crown(u, v):
    a = tau * u
    w = (
        0.113
        + 0.045 * sin(v * pi)
        + 0.008 * cos(8 * a + 2 * v)
        + 0.004 * cos(19 * a - v * 5)
    ) * max(0, 1 - v**5) ** 0.47
    return hat + angle @ V(
        (
            w * sin(a) - 0.024 * v,
            -1.036 * w * cos(a) + 0.024 * v,
            0.009 * cos(4 * a) * sin(v * pi) + 0.099 * v - 0.009 * sin(a * 7 + v * 4),
        )
    )


cloth(
    "Flat cap",
    crown,
    81,
    31,
    front,
    lambda u, v: (294 + 17 * sin(tau * u), 26 - 12 * v),
)
for j in range(8):
    b.tube(
        "Panel seam",
        lambda t: crown(j / 8, 0.039 + 0.937 * t),
        lambda t: 0.0024,
        leather,
        29,
    )
for i in range(2):
    b.tube(
        "Hat band",
        lambda t: crown(t, 0.024 + 0.079 * i),
        lambda t: 0.007,
        leather if i else umber,
        69,
    )
globe("Button", crown(0, 1), (0.012, 0.013, 0.008), umber)
b.bone = "Peak"


def peak(u, v):
    a = (u - 0.5) * 2.651
    w = 0.109 + 0.082 * v * cos(a) ** 2
    return hat + angle @ V(
        (w * sin(a), -w * cos(a) - 0.009, 0.003 - 0.031 * sin(a) ** 2 + 0.011 * v)
    )


cloth(
    "Leather peak",
    peak,
    49,
    12,
    front,
    lambda u, v: (308 + 14 * sin(5 * u), 26 + 4 * v),
)
b.tube("Welt", lambda t: peak(t, 1), lambda t: 0.004, leather, 56)
for j in range(29):
    line(peak(j / 29, 0.916), peak((j + 0.46) / 29, 0.916), 0.0011, hemp)
# Two crossed belts carry a recessed pouch, integral horn clevis and
# hanging wrench. The black oil horn follows the outer hip as it curls.
b.bone = "Root"
for j in (-1, 1):

    def belt(u, v):
        a = tau * u
        return V(
            (
                0.249 * sin(a),
                -0.211 * cos(a),
                1.052 + 0.044 * sin(a + 0.23) * j + 0.046 * (v - 0.5),
            )
        )

    cloth(
        "Harness",
        belt,
        71,
        6,
        front,
        lambda u, v: (283 + 17 * sin(tau * u), 229 + 7 * v),
    )
    for edge in (0, 1):
        b.tube("Welt", lambda t: belt(t, edge), lambda t: 0.004, leather, 63)
    for i in range(23):
        spot(belt(i / 23, 0.51), 0.0053, brass)
    band(
        "Belt buckle",
        belt(0.043 * j, 0.5) - Y * 0.004,
        0.034,
        0.026,
        0.0047,
        brass,
        Q(X, pi / 2),
    )
for k in ("Horn", "Spanner", "Pouch"):
    p = points[k]
    band(
        "Belt ring",
        p,
        0.024,
        0.027,
        0.005,
        brass if k != "Spanner" else iron,
        Q(X, pi / 2),
    )
    line(p + Z * 0.024, V((p.x * 0.986, p.y * 1.021, 1.089)), 0.012, leather)
b.bone = "Pouch"
p = points[b.bone] + V((0.048, 0, -0.148))
q = Q(Z, 1.437)
profile(
    "Satchel",
    p,
    [
        (-0.104, 0, 0, 0),
        (-0.097, 0.092, 0.056, 0),
        (0.048, 0.108, 0.066, 0),
        (0.087, 0.088, 0.052, 0),
        (0.093, 0, 0, 0),
    ],
    back,
    lambda u, v: (356 + 22 * sin(tau * u), 321 - 58 * v),
    29,
    q,
)
for s in (-1, 1):
    line(points[b.bone], p + q @ V((s * 0.065, 0, 0.074)), 0.021, leather)
band("Latch", p + q @ V((0, -0.069, 0.01)), 0.02, 0.018, 0.004, brass, q @ Q(X, pi / 2))
b.bone = "Spanner"
p = points[b.bone] - Z * 0.035
band("Eye", p, 0.023, 0.025, 0.006, steel, Q(X, pi / 2))
profile(
    "Shank",
    p,
    [
        (-0.223, 0.02, 0.008, 0),
        (-0.197, 0.015, 0.007, 0),
        (-0.046, 0.012, 0.006, 0),
        (-0.019, 0.017, 0.007, 0),
    ],
    steel,
    None,
    12,
)
b.tube(
    "Jaw",
    lambda t: p
    + V((0.032 * sin((t - 0.5) * 4.63), 0, -0.244 + 0.034 * cos((t - 0.5) * 4.63))),
    lambda t: 0.007 + 0.005 * sin(t * pi),
    steel,
    31,
)
line(p + V((0, -0.008, -0.048)), p + V((0, -0.008, -0.193)), 0.003, iron)
b.bone = "Horn"
p = points[b.bone]
c = points["Cap"]
for s in (-1, 1):
    b.tube(
        "Horn hanger",
        lambda t: p.lerp(c, t)
        + V((s * 0.056 * t, -0.013 * sin(pi * t), 0.011 * sin(2 * t))),
        lambda t: 0.009,
        umber,
        22,
    )
    band(
        "Hanging link",
        p.lerp(c, 0.433) + V((s * 0.024, -0.014, 0.01)),
        0.017,
        0.023,
        0.004,
        brass,
        Q(X, pi / 2),
    )
band("Loop", c + V((-0.039, -0.021, 0.063)), 0.034, 0.04, 0.005, brass, Q(X, pi / 2))
b.bone = "Cap"
spin(
    "Plug",
    c,
    [
        (-0.024, 0.066),
        (0.011, 0.066),
        (0.019, 0.059),
        (0.019, 0.039),
        (0.034, 0.035),
        (0.034, 0),
    ],
    brass,
    42,
)
for j in (-1, 1):
    band("Rolled edge", c + j * Z * 0.021, 0.069, 0.069, 0.005, steel)
for i in range(18):
    a = tau * i / 18
    spot(c + V((0.066 * sin(a), -0.066 * cos(a), 0)), 0.0045, steel)


def curve(t):
    return c + V(
        (
            -0.026 * t - 0.181 * t * t,
            -0.041 * t - 0.024 * sin(pi * t),
            -0.022 - 0.342 * t + 0.147 * t**4,
        )
    )


def horn(u, v):
    a = tau * u
    q = Z.rotation_difference((curve(v - 0.001) - curve(v + 0.001)).normalized())
    r = 0.069 * (1 - v**2.472) + 0.003 + 0.0012 * sin(a * 7 + 4 * v)
    return curve(v) + q @ V((r * sin(a), -r * cos(a), 0))


cloth(
    "Blackened oil horn",
    horn,
    48,
    58,
    gloss,
    lambda u, v: (245 - 33 * v * v - 13 * v + 6 * (1 - v) * sin(tau * u), 301 + 51 * v),
)
for v in (0.047, 0.108, 0.865, 0.938):
    b.tube(
        "Horn trim",
        lambda t: horn(t, v),
        lambda t: 0.0029,
        iron if v < 0.1 else brass,
        51,
    )
for j in range(9):
    b.tube(
        "Striation",
        lambda t: horn(j / 9 + 0.016 * sin(7 * t), 0.128 + 0.686 * t),
        lambda t: 0.0012 * sin(pi * t),
        pitch,
        29,
    )
globe("Horn finial", curve(1), (0.013, 0.011, 0.014), brass)
# Wrapped finger joints pinch each corner of the rag.
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Hand" + k
    p = points[b.bone]
    globe("Glove", p + V((s * 0.022, 0.008, 0.002)), (0.054, 0.046, 0.055), leather)
    for i in range(4):

        def finger(t):
            a = 4.22 * t - 0.44
            return p + V(
                (
                    s * (0.014 - 0.048 * sin(a)),
                    -0.045 * cos(a),
                    0.033 - 0.022 * i - 0.006 * t,
                )
            )

        b.tube(
            "Finger",
            finger,
            lambda t: 0.015 - 0.004 * t,
            leather if i % 2 else umber,
            17,
        )
        globe("Knuckle", finger(0.179), (0.016, 0.016, 0.015), leather, 12)
        globe("Fingertip", finger(1), (0.012, 0.012, 0.012), umber, 11)
        line(finger(0.124) - Y * 0.014, finger(0.212) - Y * 0.014, 0.0019, hemp)

    def thumb(t):
        return p + V(
            (
                s * (0.032 - 0.072 * t),
                -0.016 - 0.028 * sin(t * pi),
                0.045 + 0.017 * sin(t * pi) - 0.024 * t,
            )
        )

    b.tube("Thumb", thumb, lambda t: 0.02 - 0.006 * t, leather, 16)
    globe("Tip", thumb(1), (0.014, 0.015, 0.015), umber)
    b.bone = "Grip" + k
    globe("Fold of cloth", p, (0.033, 0.026, 0.061), umber, 14)
# Pin the upper corners to each grip. Free threads and lower fabric lag
# behind the turning fists, then carry through as his arms stop.
b.bone = "Rag"


def clothpoint(u, v):
    a = points["Grip.-1"].lerp(points["Grip.1"], u)
    return a + V(
        (
            (u - 0.5) * 0.073 * v + 0.032 * v * cos(8 * v + 3 * u),
            0.019 * sin(27 * u + v * 4) + 0.009 * cos(14 * u - 8 * v) - 0.022 * v,
            -v * (0.283 + 0.063 * sin(5 * u) + 0.016 * cos(37 * u))
            + 0.017 * cos(6 * u),
        )
    )


rag = cloth(
    "Wiping cloth", clothpoint, 48, 32, front, lambda u, v: (307 + 24 * u, 176 + 48 * v)
)
for s in (-1, 1):
    group = rag.vertex_groups.new(name=f"Grip.{s}")
    for vert in rag.data.vertices:
        u = (vert.index % 49) / 48
        v = (vert.index // 49) / 32
        weight = max(0, 1 - v * 1.61)
        group.add([vert.index], weight * (u if s > 0 else 1 - u), "REPLACE")
        rag.vertex_groups["Rag"].add([vert.index], 1 - weight, "REPLACE")
for i in range(27):
    p = clothpoint(i / 27, 1)
    line(p, p + V((0.004 * sin(i), 0.006, -rng.uniform(0.012, 0.048))), 0.002, leather)
for i in range(15):
    b.bone = f"Oil.{i}"
    p = points[b.bone]
    globe("Oil drop", p, (0.024, 0.054, 0.023), pitch if i % 3 else oil, 12)
    b.tube(
        "Amber wake",
        lambda t: p + V((0.011 * t * t, 0.121 * t, 0.012 * sin(4 * t))),
        lambda t: 0.017 * (1 - 0.93 * t),
        oil,
        12,
    )
    for j in range(3):
        spot(
            p + V((0.021 * sin(i + j), 0.057 + 0.044 * j, 0.033 * cos(i - j))),
            0.007 - 0.0014 * j,
            oil,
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


counts = dict(Idle=98, Move=38, Attack=62, Hit=18, Victory=70, Yield=56)
launch = {}


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])
    rest = sin(p) if name == "Idle" else 0
    listen = beat("Idle", 0.076, 0.29, 0.381, 0.683)
    wipe = beat("Idle", 0.467, 0.654, 0.781, 0.979)
    step = sin(p) if name == "Move" else 0

    def swing(a, b, c, d):
        return beat("Attack", a / 62, b / 62, c / 62, d / 62)

    lift = swing(0, 12, 14, 24)
    wring = swing(7, 19, 22, 31)
    jerk = swing(16, 24, 25, 32)
    cast = swing(23, 31, 33, 44)
    snap = swing(27, 34, 36, 49)
    drop = swing(36, 45, 47, 58)
    draw = swing(45, 54, 55, 62)
    hit = beat("Hit", 0, 0.153, 0.24, 0.616)
    absorb = beat("Hit", 0.141, 0.447, 0.562, 1)
    victory = beat("Victory", 0.042, 0.28, 0.412, 0.667)
    study = beat("Victory", 0.293, 0.53, 0.602, 0.825)
    nod = beat("Victory", 0.694, 0.789, 0.811, 0.962)
    stand = beat("Victory", 0.603, 0.936)
    reel = beat("Yield", 0.022, 0.234, 0.293, 0.607)
    crouch = beat("Yield", 0.157, 0.747)
    slump = beat("Yield", 0.429, 0.961)
    shift = V(
        (
            0.037 * step
            + 0.057 * lift
            + 0.062 * wring
            - 0.088 * cast
            - 0.046 * snap
            + 0.033 * hit
            - 0.038 * victory
            + 0.049 * stand
            - 0.08 * crouch,
            0.041 * wring
            + 0.032 * jerk
            - 0.136 * cast
            - 0.037 * snap
            + 0.078 * hit
            + 0.053 * reel
            - 0.089 * slump,
            0.005 * rest
            - 0.04 * step**2
            - 0.022 * lift
            - 0.086 * wring
            - 0.031 * jerk
            - 0.083 * cast
            - 0.051 * drop
            - 0.034 * hit
            - 0.092 * absorb
            - 0.061 * study
            - 0.198 * crouch,
        )
    )
    key("Root", Q(), shift)
    lean = (
        0.016 * rest
        - 0.057 * listen
        + 0.072 * wipe
        + 0.051 * step**2
        - 0.084 * lift
        + 0.191 * wring
        - 0.236 * jerk
        + 0.247 * cast
        + 0.117 * snap
        + 0.067 * drop
        - 0.249 * hit
        + 0.178 * absorb
        - 0.076 * victory
        + 0.234 * study
        - 0.102 * stand
        - 0.134 * reel
        + 0.248 * crouch
        + 0.177 * slump
    )
    twist = (
        0.178 * listen
        - 0.207 * wipe
        + 0.144 * step
        + 0.216 * lift
        + 0.368 * wring
        + 0.159 * jerk
        - 0.219 * cast
        - 0.164 * snap
        + 0.161 * drop
        - 0.094 * draw
        - 0.228 * hit
        + 0.143 * absorb
        + 0.187 * victory
        - 0.379 * study
        + 0.224 * stand
        - 0.118 * reel
        + 0.266 * slump
    )
    spine = (
        Q(X, lean)
        @ Q(Z, twist)
        @ Q(
            Y,
            0.046 * step
            + 0.146 * lift
            + 0.132 * jerk
            - 0.163 * cast
            + 0.131 * hit
            - 0.138 * study
            + 0.163 * slump,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            0.394 * listen
            - 0.311 * wipe
            - 0.151 * step
            - 0.179 * lift
            - 0.443 * wring
            - 0.229 * jerk
            + 0.103 * cast
            + 0.311 * snap
            - 0.252 * drop
            + 0.243 * hit
            + 0.191 * victory
            - 0.159 * study
            + 0.238 * stand
            + 0.31 * reel
            - 0.168 * slump,
        )
        @ Q(
            X,
            0.04 * rest
            - 0.131 * listen
            + 0.252 * wipe
            + 0.117 * lift
            + 0.172 * wring
            - 0.178 * jerk
            - 0.227 * cast
            + 0.144 * drop
            - 0.233 * hit
            + 0.174 * absorb
            + 0.211 * victory
            + 0.203 * study
            + 0.299 * nod
            - 0.169 * stand
            + 0.31 * slump,
        )
        @ Q(
            Y,
            0.144 * wipe
            - 0.137 * lift
            + 0.163 * cast
            + 0.165 * hit
            - 0.154 * study
            + 0.184 * slump,
        ),
    )
    key(
        "Peak",
        Q(
            X,
            0.041 * rest
            + 0.056 * step
            - 0.084 * lift
            + 0.078 * jerk
            - 0.115 * cast
            + 0.126 * hit
            + 0.069 * nod
            + 0.113 * slump,
        ),
    )
    key(
        "Cravat",
        Q(
            Y,
            0.114 * rest
            + 0.123 * step
            - 0.123 * lift
            - 0.231 * wring
            + 0.281 * cast
            - 0.144 * drop
            + 0.221 * hit
            - 0.151 * stand
            + 0.192 * slump,
        ),
    )
    key(
        "Horn",
        Q(
            X,
            0.059 * rest
            + 0.227 * step
            - 0.149 * lift
            + 0.136 * wring
            - 0.211 * cast
            + 0.188 * drop
            - 0.197 * hit
            + 0.119 * study
            - 0.265 * slump,
        )
        @ Q(
            Y,
            0.052 * listen
            + 0.171 * wring
            + 0.096 * snap
            + 0.169 * reel
            + 0.193 * crouch,
        ),
    )
    key("Cap")
    key(
        "Spanner",
        Q(
            X,
            -0.137
            - 0.09 * step
            - 0.101 * wipe
            + 0.184 * lift
            - 0.2 * jerk
            + 0.115 * snap
            - 0.185 * drop
            + 0.232 * hit
            - 0.163 * victory
            + 0.228 * reel,
        )
        @ Q(Y, -0.075 * step - 0.122 * cast - 0.127 * hit - 0.144 * slump),
    )
    key(
        "Pouch",
        Q(
            X,
            -0.201 * step
            - 0.118 * lift
            + 0.167 * wring
            - 0.186 * snap
            + 0.137 * draw
            - 0.182 * hit
            + 0.141 * study
            - 0.219 * crouch,
        ),
    )
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.137 * step)
            + Z * (0.079 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.24 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.158 * step
                + 0.064 * lift
                - 0.132 * cast
                + 0.084 * hit
                - 0.153 * crouch,
            )
            @ Q(
                Y, -s * (0.081 * wring + 0.074 * cast + 0.038 * study + 0.151 * crouch)
            ),
            Z * (0.039 * wring + 0.119 * crouch),
        )
    # Wrists counter-rotate during the squeeze, then open across the rail.
    # Use a common midpoint for the pinned corners and delayed rag motion.
    center = points["Rag"] + V(
        (
            0.022 * rest + 0.044 * step,
            -0.018 * rest - 0.043 * step**2,
            0.024 * rest - 0.061 * step**2,
        )
    )
    for w, goal in [
        (listen, (0.056, -0.374, 1.338)),
        (wipe, (-0.127, -0.34, 1.115)),
        (lift, (0.158, -0.423, 1.464)),
        (wring, (0.19, -0.381, 1.259)),
        (jerk, (0.176, -0.421, 1.558)),
        (cast, (-0.041, -0.623, 1.338)),
        (snap, (-0.081, -0.594, 1.221)),
        (drop, (-0.132, -0.354, 1.051)),
        (draw, (0.077, -0.388, 1.282)),
        (hit, (-0.093, -0.366, 1.473)),
        (absorb, (0.117, -0.362, 1.137)),
        (victory, (0.026, -0.447, 1.473)),
        (study, (-0.239, -0.344, 1.113)),
        (stand, (0.082, -0.33, 1.195)),
        (reel, (-0.124, -0.414, 1.437)),
        (slump, (0.075, -0.393, 0.998)),
    ]:
        center = center.lerp(V(goal), w)
    tilt = Q(
        Y,
        0.116 * rest
        + 0.186 * step
        + 0.298 * listen
        - 0.534 * wipe
        - 0.324 * lift
        + 0.743 * wring
        - 0.428 * jerk
        + 0.126 * cast
        - 0.228 * drop
        - 0.58 * hit
        + 0.376 * absorb
        - 0.224 * victory
        + 0.463 * study
        + 0.47 * reel
        - 0.21 * slump,
    ) @ Q(
        Z,
        0.127 * step
        - 0.167 * lift
        + 0.211 * wring
        - 0.167 * cast
        + 0.116 * draw
        + 0.228 * hit
        - 0.133 * study,
    )
    stretch = (
        0.024 * wipe
        + 0.034 * lift
        + 0.046 * jerk
        + 0.069 * cast
        + 0.042 * snap
        + 0.061 * hit
        + 0.055 * victory
        + 0.052 * reel
    )
    for s in (-1, 1):
        k = f".{s}"
        hand = center + tilt @ (points["Hand" + k] - points["Rag"] + X * (s * stretch))
        wrist = tilt @ Q(
            X,
            s
            * (
                0.072 * rest
                - 0.417 * wipe
                + 0.427 * lift
                - 1.042 * wring
                + 0.152 * jerk
                + 0.52 * cast
                - 0.212 * drop
                + 0.326 * hit
                + 0.486 * study
                + 0.307 * reel
            ),
        )
        reach(
            key,
            ["Arm" + k, "Forearm" + k, "Hand" + k],
            hand,
            V((0.973 * s, 0.077, -0.88)),
            wrist,
        )
        key("Grip" + k)
    flap = Q(
        X,
        0.077 * rest
        + 0.162 * step
        - 0.186 * wipe
        + 0.226 * lift
        - 0.141 * wring
        + 0.31 * jerk
        - 0.441 * cast
        - 1.018 * snap
        + 0.271 * drop
        - 0.171 * draw
        + 0.461 * hit
        - 0.219 * absorb
        + 0.168 * victory
        - 0.281 * study
        - 0.163 * stand
        + 0.213 * reel
        - 0.357 * slump,
    ) @ Q(
        Y,
        0.109 * rest
        + 0.147 * step
        - 0.131 * lift
        + 0.203 * wring
        - 0.183 * cast
        + 0.277 * drop
        - 0.161 * hit
        + 0.218 * study,
    )
    key("Rag", flap, center - points["Rag"])
    origin = (
        points["Spine"] + shift + spine @ (center - points["Spine"] - flap @ Z * 0.251)
    )
    for i in range(15):
        k = f"Oil.{i}"
        start = 30 + i % 4
        end = 44 + i % 5
        if name == "Attack" and frame == start:
            launch[i] = origin + spine @ flap @ X * (0.091 * sin(i * 3.78))
        u = max(0, min(1, (frame - start) / (37 - start)))
        goal = V(
            (
                0.416 * sin(i * 2.322),
                -1.72 - 0.139 * sin(i * 6.718),
                1.15 + 0.272 * sin(i * 3.776),
            )
        )
        pos = launch.get(i, origin).lerp(goal, u) + Z * (1.181 * u * (1 - u))
        late = max(0, frame - 37)
        pos += V(
            (late * 0.011 * sin(i * 3), -0.056 * late, -0.081 * late - 0.007 * late**2)
        )
        pos.z = max(0.134, pos.z)
        active = swing(start - 1, start, end + 1, end + 4)
        visible = swing(start, start + 2, 41, end)
        key(
            k,
            Q(X, 0.364 * visible + 0.087 * late * active),
            active * (pos - points[k] - shift),
        )
        ctrl = rig.pose.bones[k]
        ctrl.scale = V((1, 1, 1)) * max(0.0001, visible)
        ctrl.keyframe_insert("scale", frame=frame)


bake(rig, counts.values(), pose)
