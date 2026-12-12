"""Taney Bell, curtain darnster at the Hollow Abbey. Reopen her studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Taney Bell"]
# The studio scan fused the hoop and sleeves into the draped chest.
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


pivot = V((0, -0.061, 1.563))
joint("Root", (0, 0, 0.896))
joint("Spine", (0, 0, 0.919), "Root")
joint("Head", (0, -0.027, 1.454), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.107, 0.011, 0.896), "Root")
    joint("Shin" + k, (s * 0.134, -0.071 + 0.039 * s, 0.492), "Thigh" + k)
    joint("Foot" + k, (s * 0.149, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.149, 0, 1.019), "Root")
    joint("Arm" + k, (s * 0.175, 0.015, 1.322), "Spine")
    joint(
        "Forearm" + k,
        (-0.279, -0.184, 1.078) if s < 0 else (0.316, -0.124, 1.074),
        "Arm" + k,
    )
    joint(
        "Hand" + k,
        (-0.162, -0.507, 1.183) if s < 0 else (0.397, -0.323, 1.09),
        "Forearm" + k,
    )
joint("Hoop", (0.095, -0.41, 1.121), "Hand.1")
joint("Thimble", (-0.085, -0.558, 1.23), "Hand.-1")
joint("Chatelaine", (0.18, -0.027, 1), "Root")
joint("Scissors", (0.25, -0.032, 0.888), "Chatelaine")
joint("Shawl", (0, 0.105, 1.332), "Spine")
joint("Drape", (0.254, -0.404, 1.155), "Hoop")
joint("Bun", (-0.054, 0.052, 1.638), "Head")
joint("Locks", (0.006, -0.113, 1.595), "Head")
turn = Q(Z, 0.314) @ Q(X, 0.171) @ Q(Y, 0.038)
for i in range(20):
    joint(f"Thread.{i}", (0, 0, 1.1), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(643)
front = paint("Red running stitch", folder / "march-concepts/taney_bell.webp")
back = paint("Curtain call", folder / "march-back-paintings/taney_bell-rear.webp")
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
    [(0.794, 0.155, 0.112, 0), (0.942, 0.191, 0.138, 0), (1.025, 0.161, 0.125, 0)],
    back,
    lambda u, v: (270 + 25 * sin(tau * u), 329 - 55 * v),
)

# Laced leather boots beneath the skirt.
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Foot" + k
    p = V((0.149 * s, 0.067 * s, 0))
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
        lambda u, v: (328 + s * 77 + 17 * sin(tau * u), 601 - v * 47),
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

red = material("Madder", (0.178, 0.018, 0.017))
flax = material("Flax", (0.321, 0.257, 0.181))
velvet = material("Burgundy", (0.078, 0.023, 0.023))
gilt = material("Pale thread", (0.393, 0.246, 0.112))
soot = material("Charred edge", (0.034, 0.014, 0.009))


def bead(p, r, mat):
    globe("Bead", p, (r, r, r), mat, 8)


# Long dark skirts, striped panel with exposed fringes, remnants of the
# abbey brocade draped from the left hip. Warp the once-straight hems.
for s in (-1, 1):
    b.bone = f"Apron.{s}"
    for j in range(3):

        def skirt(u, v):
            a = s * (
                (u if s > 0 else 1 - u) * [3.49, 3.382, 1.972][j]
                + [-0.16, -0.26, 0.526][j]
            )
            if j == 2:
                a += 0.16 * sin(v * 3)
            w = (
                0.181
                + 0.182 * v
                + 0.012 * cos(15 * a - v * 4)
                + 0.011 * sin(31 * a + v * 3)
                + 0.019 * j
            )
            z = 1.039 - v * (
                0.865 - 0.127 * j + 0.02 * sin(a * 4) + 0.018 * sin(a * 12)
            )
            if j == 2:
                z -= v * (0.115 - 0.194 * cos(a * 2) + 0.012 * cos(29 * a))
            return V(
                (
                    w * sin(a),
                    -0.898 * w * cos(a) + 0.007 * v + 0.014 * s * v,
                    z + 0.013 * v * sin(38 * a + v),
                )
            )

        def dye(u, v):
            return [
                (378 + 41 * sin(4 * u), 398 + 130 * v),
                (370 + 36 * sin(6 * u), 347 + 117 * v),
                ((395 if s > 0 else 249) + 43 * (u - 0.5), 362 + 109 * v),
            ][j]

        obj = cloth(
            ["Underskirt", "Stocking wool", "Brocade"][j],
            skirt,
            54,
            23,
            back if j == 2 else front,
            dye,
        )
        group = obj.vertex_groups.new(name="Root")
        for vert in obj.data.vertices:
            w = min(1, max(0, (vert.co.z - 0.526) * 2.8))
            group.add([vert.index], w, "REPLACE")
            obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
        for edge in (1, 0.959):
            b.tube(
                "Welt",
                lambda t: skirt(t, edge),
                lambda t: 0.0032,
                umber if j < 2 else (flax if s > 0 else velvet),
                62,
            )
        for i in range(30):
            p = skirt((i + 0.56) / 30, 1)
            h = rng.uniform(0.007, 0.048)
            b.tube(
                "Ragged yarn",
                lambda t: p + V((0.003 * t, 0.004 * sin(7 * t), -t * h)),
                lambda t: 0.0029 * (1 - 0.913 * t),
                hemp if j < 2 else flax if s > 0 else velvet,
                5,
            )
b.bone = "Spine"
profile(
    "Neck",
    V(),
    [
        (1.296, 0.08, 0.079, 0),
        (1.377, 0.058, 0.066, -0.013),
        (1.497, 0.058, 0.06, -0.045),
        (1.538, 0.063, 0.061, -0.047),
    ],
    front,
    lambda u, v: (293 + 6 * sin(6 * u), 139 - 19 * v),
)
profile(
    "Blouse",
    V(),
    [
        (0.944, 0.159, 0.139, 0),
        (1.044, 0.163, 0.138, 0),
        (1.193, 0.194, 0.176, -0.008),
        (1.266, 0.201, 0.164, -0.012),
        (1.339, 0.186, 0.116, -0.012),
        (1.374, 0.077, 0.073, -0.024),
    ],
    back,
    lambda u, v: (282 + 14 * sin(tau * u), 226 - 71 * v),
    45,
)
for s in (-1, 1):
    for j in range(2):
        b.tube(
            "Facing",
            lambda t: V(
                (
                    s * (0.117 + 0.019 * j - 0.071 * t),
                    -0.137 - 0.064 * sin(t * pi),
                    1.303 - 0.303 * t,
                )
            ),
            lambda t: 0.011,
            leather if j == 1 else velvet,
            29,
        )
for j in range(6):
    z = 1.063 + 0.039 * j
    r = 0.058 + 0.061 * (z - 1.063)
    for s in (-1, 1):
        line(V((-r, -0.178, z)), V((r, -0.178, z + 0.028 * s)), 0.0027, hemp)
b.bone = "Root"
for j in range(3):
    band(
        "Belt",
        V((0, 0, 1.001 + 0.017 * j)),
        0.192,
        0.155,
        0.013,
        leather if j else umber,
    )
b.bone = "Chatelaine"
p = points[b.bone] + V((0.089, -0.039, -0.177))
q = Q(Z, 1.192)
for j in range(3):
    d = p + q @ X * (0.07 * j - 0.07)
    profile(
        "Tool pouch",
        d,
        [
            (-0.068, 0, 0, 0),
            (-0.065, 0.031, 0.038, 0),
            (0.059, 0.039, 0.042, 0),
            (0.065, 0.038, 0.043, 0),
            (0.055, 0.032, 0.037, 0),
            (0.016, 0.028, 0.032, 0),
        ],
        leather,
        turn=q,
    )
    for h in (-0.058, 0.056):
        band("Rim", d + Z * h, 0.038, 0.046, 0.0048, hemp, q)
    bead(d - q @ Y * 0.047 + 0.034 * Z, 0.005, brass)
    if j == 1:
        continue
    spin(
        "Bobbins",
        d,
        [(0.038, 0.024), (0.106, 0.018), (0.111, 0.023), (0.12, 0.022), (0.121, 0)],
        umber,
        16,
    )
    for i in range(6):
        band(
            "Silk",
            d + Z * (0.069 + 0.005 * i),
            0.022,
            0.022,
            0.0036,
            red if j else gilt,
        )
    line(points[b.bone], d + 0.038 * Z, 0.017, leather)
b.bone = "Scissors"
for s in (-1, 1):
    d = p + V((0, 0.027 * s, 0.164))
    band("Snips", d, 0.018, 0.032, 0.005, iron, Q(Y, pi / 2))
    b.tube(
        "Steel",
        lambda t: d.lerp(p + V((0, -s * 0.024, 0.024)), t),
        lambda t: 0.003 + 0.005 * sin(t * pi),
        iron,
        11,
    )
bead(p + Z * 0.092, 0.011, brass)
# Triangular crochet shawl with a nested set of scallops on the back.
b.bone = "Shawl"


def knit(u, v):
    a = tau * u
    depth = max(0, -cos(a))
    r = 0.109 + 0.253 * v + 0.008 * cos(a * 17 + 2 * v)
    h = (
        1.429
        + 0.125 * sin(a) ** 2 * sin(pi * max(0, min(1, v))) ** 0.71
        - v * (0.235 + 0.207 * depth**4)
        - 0.031 * cos(6 * a) * v
    )
    return V(
        (
            r * sin(a),
            -0.017
            - (
                0.127
                + 0.123 * v
                + 0.048 * max(0, sin(pi * v))
                + 0.08 * v * sin(a) ** 2
                + 0.012 * sin(11 * a + v * 2)
            )
            * cos(a),
            h,
        )
    )


cloth(
    "Shawl",
    knit,
    93,
    25,
    back,
    lambda u, v: (328 + 37 * cos(2 * tau * u), 118 + 67 * v),
)
b.tube("Soft collar", lambda t: knit(t, 0), lambda t: 0.022, leather, 66)
for j in range(4):
    b.tube(
        "Shawl drape",
        lambda t: knit(t, 0.151 + 0.219 * j),
        lambda t: 0.009 - 0.001 * j,
        leather if j == 1 else umber,
        88,
    )
for j in (-1, 1):
    b.tube(
        "Open lace",
        lambda t: knit(t, 1 + 0.029 * j * sin(54 * pi * t)),
        lambda t: 0.0038,
        hemp,
        241,
    )
for j in range(54):
    d = knit(j / 54, 1)
    for i in (-1, 1):
        b.tube(
            "Tassel",
            lambda t: d
            + V(
                (
                    0.003 * i * t + 0.003 * sin(9 * t),
                    0.005 * cos(7 * t),
                    -t * (0.026 + 0.017 * sin(j)),
                )
            ),
            lambda t: 0.0026 * (1 - 0.85 * t),
            hemp,
            6,
        )
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Arm" + k
    a = points[b.bone]
    c = points["Forearm" + k]
    q = Z.rotation_difference((c - a).normalized())

    def sleeve(u, v):
        angle = tau * u
        r = (
            0.069
            + 0.026 * sin(v * 2.367)
            + 0.008 * cos(6 * angle - v * 8)
            + 0.009 * sin(15 * angle + v * 13)
        )
        r *= min(1, v * 6, (1 - v) * 8)
        return a.lerp(c, v * 1.301 - 0.175) + q @ V(
            (r * sin(angle), -r * cos(angle), 0.011 * cos(6 * angle) * v)
        )

    cloth(
        "Blouse",
        sleeve,
        47,
        29,
        front,
        lambda u, v: (226 + 14 * sin(7 * u), 187 + 79 * v),
    )
    for j in (0.45, 0.524):
        b.tube(
            "Mending",
            lambda t: sleeve(t, j + 0.026 * cos(12 * pi * t)),
            lambda t: 0.0024,
            gilt,
            72,
        )
    for j in range(18):
        line(sleeve(j / 18, 0.412), sleeve((j + 0.27) / 18, 0.551), 0.0018, gilt)
    globe("Elbow", c, (0.075, 0.073, 0.071), velvet)
    globe("Shoulder", a, (0.081, 0.08, 0.079), velvet)
    b.bone = "Forearm" + k
    wrist = points["Hand" + k]
    q = Z.rotation_difference((wrist - c).normalized())
    l = (wrist - c).length
    profile(
        "Forearm",
        c,
        [
            (-0.06, 0.062, 0.057, 0),
            (0.038, 0.056, 0.061, 0),
            (0.131, 0.049, 0.046, 0),
            (0.198, 0.039, 0.038, 0),
            (l - 0.05, 0.032, 0.032, 0),
            (l, 0.032, 0.031, 0),
            (l + 0.029, 0.027, 0.026, 0),
        ],
        front,
        lambda u, v: (282 + 6 * sin(6 * u) + 42 * v, 250 - 37 * v),
        turn=q,
    )

    def cuff(u, v):
        a = u * tau
        r = (
            0.071
            + 0.006 * cos(11 * a + 6 * v)
            + 0.027 * sin(v * pi)
            + 0.006 * sin(8 * a - 17 * v)
        )
        return c + q @ V(
            (r * sin(a), -r * cos(a), -0.043 + 0.144 * v + 0.016 * sin(4 * a + v))
        )

    cloth(
        "Gathered cuff",
        cuff,
        52,
        24,
        front,
        lambda u, v: (251 + 7 * cos(6 * u), 265 + 31 * v),
    )
    for edge in (0, 1):
        cloth(
            "Inner fold",
            lambda u, v: cuff(u, edge).lerp(c + q @ Z * (0.084 * edge), v),
            52,
            4,
            front,
            lambda u, v: (245 + 7 * v, 267 + 23 * u),
        )
    b.tube("Linen hem", lambda t: cuff(t, 1), lambda t: 0.007, hemp, 52)
b.bone = "Head"
with bpy.data.libraries.load(str(folder / "alma_tern.blend")) as (src, dst):
    dst.objects = ["Measured portrait facial musculature"]
template = dst.objects[0]
faces = [tuple(f.vertices) for f in template.data.polygons if max(f.vertices) < 468]
bpy.data.objects.remove(template, do_unlink=True)
lm = [
    V(p)
    for p in json.loads(
        (folder / "march-source-final/taney_bell/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 1.907
    return local(d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Darnster")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Taney", mesh)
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
    return (a.x * 627 * (1 - v) + (345 + 4 * u) * v, a.y * 627 * (1 - v) + 96 * v)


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
    lambda u, v: (332 + 4 * sin(6 * u), 126 - 11 * v),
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
    end = local(0.088 * sin(a), 0.028 - 0.037 * cos(a), -0.099 + 0.061 * abs(sin(a)))
    return p.lerp(end, v) - Z * (0.011 * sin(pi * v))


cloth(
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (332 + 4 * sin(4 * u), 121 + 6 * v)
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
# A bent brow, subtle squint and the ringlets escaping from
# the forehead. Round the upper lid to follow each measured orbit.
for i in (33, 133, 263, 362):
    mesh.vertices[i].co -= turn @ (Y * (0.0074 if i in (33, 133) else 0.0106))
b.eyes(mesh, gaze=0.545, opening=0.00418)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.242, 0.196, 0.153, 1)
chestnut = material("Chestnut", (0.022, 0.012, 0.008))
copper = material("Copper", (0.088, 0.039, 0.019))
for s in (-1, 1):
    a, brow, c = [vs[i] for i in ((55, 52, 46) if s < 0 else (285, 282, 276))]

    def arch(t):
        return (
            (1 - t) ** 2 * a
            + 2 * t * (1 - t) * brow
            + t * t * c
            + turn @ V((0, -0.004 - 0.006 * sin(pi * t), 0.002 * sin(pi * t)))
        )

    b.tube("Brow", arch, lambda t: 0.001 + 0.0028 * sin(pi * t), chestnut, 22)
    for i in range(15):
        p = arch(i / 15)
        line(
            p,
            p + turn @ V((0.003 * s, -0.001, 0.0036)),
            0.00073,
            copper if i % 8 == 0 else chestnut,
        )


# Hair swept from an uneven part to a knotted bun. Follow the contour of
# the head, then leave the shorter curls loose around the ears.
def crown(u, v):
    a = tau * u
    t = v * pi / 2
    r = (0.107 + 0.004 * cos(14 * a + 5 * v) + 0.003 * cos(23 * a + 6 * v)) * cos(t)
    return local(
        r * sin(a),
        0.008 - r * cos(a) - 0.024 * cos(a) ** 3 * cos(t),
        0.005 + 0.058 * cos(a) * cos(t) + 0.115 * sin(t),
    )


b.grid("Crown", crown, 87, 24, chestnut)
for s in (-1, 1):
    for i in range(20):
        u = (i + 0.31) / 20

        def strand(t):
            a = (
                0.171
                + 0.05 * cos(5 * u)
                + 0.119 * sin(u * 11)
                + s * (-0.051 + 0.047 * cos(i * 2) + (pi + 0.045) * t)
            )
            h = (
                0.038
                + 0.912 * u
                + 0.038 * sin(13 * t + u * 19)
                + 0.026 * sin(33 * t + i * 4)
            )
            return crown(a / tau, h) + turn @ V(
                (
                    (0.004 + 0.008 * cos(14 * t + i * 3)) * sin(a),
                    -(0.006 + 0.011 * sin(17 * t + 5 * i)) * cos(a),
                    (0.005 + 0.008 * cos(12 * t + i)) * sin(pi * h / 2),
                )
            )

        b.tube(
            "Rolled crown",
            strand,
            lambda t: 0.0049 * (0.11 + 0.89 * max(0, sin(pi * t)) ** 0.4),
            copper if i % 8 == 0 else chestnut,
            27,
        )
for s in (-1, 1):
    b.bone = "Locks"
    for i in range(12):
        n = i * 0.498

        def wisp(t):
            a = 0.003 + s * (0.099 * t + 0.013 * sin(9 * t + n))
            return local(
                a,
                -0.124 + 0.093 * t * t + 0.013 * sin(12 * t + n),
                0.112 - (0.186 + 0.059 * cos(n)) * t * t + 0.011 * cos(9 * t + n),
            )

        b.tube(
            "Locks",
            wisp,
            lambda t: (0.0031 if i % 4 else 0.0013) * (1 - 0.93 * t * t),
            chestnut if i % 7 else copper,
            24,
        )
    for j in range(9):

        def fly(t):
            return local(
                s * (0.051 + 0.059 * sin(2.52 * t) + 0.011 * sin(t * 13 + j * 0.78)),
                -0.099 + 0.063 * t + 0.014 * cos(14 * t + j * 0.7),
                0.082 - 0.186 * t + 0.029 * cos(t * 6 + j * 0.59),
            )

        b.tube(
            "Strays",
            fly,
            lambda t: 0.0023 * (1 - 0.91 * t),
            chestnut if j % 4 else copper,
            19,
        )
b.bone = "Bun"
p = local(-0.051, 0.114, 0.062)
globe("Bun", p, (0.071, 0.068, 0.073), chestnut, 26)
for i in range(25):
    a = tau * i / 25

    def coil(t):
        w = 0.071 * cos(1.318 * t) + 0.009 * sin(9 * t + i)
        return p + V(
            (
                w * sin(a + 4 * t),
                0.008 + 0.077 * sin(1.512 * t) + 0.011 * cos(14 * t + i),
                w * cos(a + 4 * t),
            )
        )

    b.tube(
        "Knotted coil",
        coil,
        lambda t: 0.009 * (1 - 0.94 * t),
        chestnut if i % 6 else copper,
        22,
    )
for i in range(3):
    band(
        "Twine",
        p - Y * 0.049,
        0.065,
        0.064,
        0.0037,
        umber if i != 1 else hemp,
        Q(Y, 0.41 * i) @ Q(X, 1.367 + 0.18 * i),
    )
for i in range(15):

    def ringlet(t):
        a = 13 * t + i
        return p + V(
            (
                0.074 * cos(i) + 0.014 * sin(a),
                0.046 * sin(i) + 0.018 * cos(a),
                0.014 - t * (0.096 + 0.052 * sin(4 * i)),
            )
        )

    b.tube(
        "Curl",
        ringlet,
        lambda t: 0.0023 * (1 - 0.88 * t),
        copper if i % 5 == 0 else chestnut,
        22,
    )
for i in range(15):
    a = tau * i / 15

    def braid(t):
        r = 0.075 + 0.011 * sin(13 * t + i)
        return p + V(
            (
                r * sin(a + 1.63 * t),
                0.023 + 0.029 * sin(pi * t) + 0.012 * cos(t * 16 + i),
                r * cos(a + 1.63 * t),
            )
        )

    b.tube(
        "Braided coil",
        braid,
        lambda t: 0.0043 * (1 - 0.89 * t),
        copper if i % 3 else chestnut,
        16,
    )
for i in range(9):

    def twist(t):
        a = i * 0.69 + 4 * t
        r = 0.078 * (1 - 0.63 * t)
        return p + V((r * cos(a), -0.029 - 0.055 * t, r * sin(a)))

    b.tube(
        "Swept coil",
        twist,
        lambda t: 0.006 * (1 - 0.78 * t),
        chestnut if i % 5 else copper,
        19,
    )
scarlet = material("Visible red stitch", (0.524, 0.015, 0.021))
oak = material("Walnut", (0.172, 0.073, 0.024))
origin = points["Hoop"]
orient = Q(Z, 0.161) @ Q(X, -0.193)
b.bone = "Hoop"


def hoop(x, y, z):
    return origin + orient @ V((x, y, z))


def radial(a, rad, y=0):
    return hoop(rad * cos(a), y, rad * sin(a))


for r, y, w, mat in [
    (0.286, 0, 0.014, oak),
    (0.293, -0.009, 0.0055, hemp),
    (0.273, -0.002, 0.004, leather),
    (0.295, 0.01, 0.004, umber),
]:
    b.tube("Embroidery hoop", lambda t: radial(t * tau, r, y), lambda t: w, mat, 94)
for j in range(6):
    for d in (-0.016, 0.016):
        a = 1.623 + j * tau / 6 + d
        band(
            "Hoop binding",
            radial(a, 0.287),
            0.017,
            0.016,
            0.0021,
            brass if not j else leather,
            orient @ Q(Y, -a),
        )
d = radial(1.623, 0.308)
for s in (-1, 1):
    line(d + s * X * 0.021, d + s * X * 0.021 - Z * 0.019, 0.006, brass)
line(d + 0.034 * X, d - 0.029 * X, 0.004, iron)
bead(d + 0.032 * X, 0.009, brass)


# Unroll the curtain from a scorched eye to the wooden rim. The offset
# aperture has a rippled irregular edge, with broken weft at the burn.
def brocade(u, v):
    a = u * tau
    r = 0.071 + 0.008 * sin(11 * a) + 0.005 * cos(31 * a) + 0.003 * cos(54 * a)
    x = 0.071 + r * cos(a) * 0.92 + 0.032 * sin(a)
    z = 0.028 + r * sin(a) * 1.318
    return hoop(
        x * (1 - v) + 0.286 * cos(a) * v,
        0.012 * sin(a * 11) * (1 - v) ** 4 + 0.004 * sin(19 * a - 11 * v) * sin(pi * v),
        z * (1 - v) + 0.286 * sin(a) * v,
    )


def pattern(u, v):
    d = orient.inverted() @ (brocade(u, v) - origin)
    return (403 + 338 * d.x - 109 * d.z, 248 - 211 * d.z - 131 * d.x)


cloth("Burned jacquard", brocade, 108, 24, front, pattern)
for i in range(2):
    b.tube(
        "Singe",
        lambda t: brocade(t, 0.022 * i),
        lambda t: 0.004 + 0.0017 * sin(83 * t),
        soot if not i else umber,
        122,
    )
for i in range(64):
    p = brocade(i / 64, 0)
    line(
        p,
        p + V((0.002 * cos(i), 0.006 * sin(i), -0.006 - 0.019 * sin(i) ** 2)),
        0.0017,
        soot if i % 4 else hemp,
    )
for i in range(10):
    p = hoop(-0.04 + 0.009 * i, -0.012, 0.105 - 0.011 * i)
    line(p, p + orient @ V((0.037, 0, 0.018)), 0.0027, red)
for i in range(3):
    b.tube(
        "Mending",
        lambda t: hoop(-0.044 + 0.114 * t, -0.009, 0.118 + 0.006 * i - 0.119 * t),
        lambda t: 0.0022,
        scarlet,
        18,
    )
for i in range(3):
    a = 2.964 + 0.848 * i

    def vine(t):
        return radial(a + 0.247 * t + 0.082 * sin(pi * t), 0.26 - 0.114 * t, -0.009)

    b.tube("Goldwork", vine, lambda t: 0.0027 - 0.001 * t, gilt, 24)
    for j in range(5):
        p = vine((j + 0.5) / 5)
        for s in (-1, 1):
            d = orient @ Q(Y, -a) @ V((-0.036, -0.002, s * 0.021))
            b.tube(
                "Laurel",
                lambda t: p + t * d + 0.011 * sin(pi * t) * Z,
                lambda t: 0.004 * sin(pi * t),
                gilt,
                9,
            )
b.bone = "Drape"


def drape(u, v):
    a = -0.273 - 1.061 * u
    return radial(a, 0.284) + V(
        (
            0.129 * v + 0.011 * cos(22 * u + 4 * v),
            0.041 * v + 0.036 * sin(17 * u + 3 * v),
            -v * (0.501 - 0.256 * u + 0.016 * sin(12 * u) + 0.012 * cos(32 * u)),
        )
    )


cloth("Loose curtain", drape, 47, 20, front, lambda u, v: (486 + 47 * u, 279 + 116 * v))
for i in range(33):
    p = drape(i / 33, 1)
    line(p, p + V((0.006, 0, -0.01 - 0.041 * sin(15 * i) ** 2)), 0.0021, hemp)


# Model curled fingers individually so the palm and thumb oppose each other.
def finger(a, c, d, r):
    def curve(t):
        return a * (1 - t) ** 2 + c * 2 * t * (1 - t) + d * t * t

    b.tube(
        "Finger", curve, lambda t: r * (1 - 0.28 * t + 0.034 * sin(12 * t)), flesh, 12
    )
    globe("Tip", d, (0.73 * r, 0.74 * r, 0.71 * r), flesh, 9)
    globe("Nail", d - Y * 0.006, (0.48 * r, 0.22 * r, 0.61 * r), hemp, 9)


b.bone = "Hand.1"
p = hoop(0.307, 0.023, 0.011)
globe("Palm", p, (0.035, 0.036, 0.062), flesh, 22)
line(points[b.bone], p, 0.031, flesh)
for i in range(4):
    z = 0.039 - 0.021 * i
    finger(
        hoop(0.319, 0.02, z),
        hoop(0.353, -0.063, z + 0.008),
        hoop(0.277, -0.024, z + 0.004),
        0.011,
    )
finger(p - 0.047 * Z, p - 0.083 * X - 0.032 * Z, hoop(0.245, 0.026, 0.03), 0.015)
b.bone = "Hand.-1"
p = points["Thimble"]
globe(
    "Palm",
    p + V((-0.042, 0.023, -0.026)),
    (0.049, 0.033, 0.039),
    flesh,
    19,
    Q(Y, -0.421),
)
line(points[b.bone], p + V((-0.025, 0.019, -0.01)), 0.033, flesh)
for i in range(4):
    finger(
        p + V((-0.052, 0.006, 0.006 - i * 0.019)),
        p + V((0.018 - 0.006 * i, -0.023, 0.029 - 0.017 * i)),
        p + V((0.006 - 0.015 * i, 0.006, 0.001 - 0.014 * i)),
        0.011,
    )
finger(
    p + V((-0.058, 0.048, -0.016)),
    p + V((-0.005, 0.043, -0.01)),
    p + V((0.007, 0.021, 0.004)),
    0.014,
)
b.bone = "Thimble"
spin(
    "Thimble",
    p,
    [(-0.004, 0.012), (0.016, 0.012), (0.019, 0.008), (0.019, 0)],
    brass,
    16,
)
band("Rim", p, 0.012, 0.012, 0.0025, gilt)
line(p - X * 0.016, p + V((0.056, 0.061, -0.037)), 0.0025, iron)
# Red silk runs between the pinched fingertips and the last visible stitch.
# Twenty contiguous segments animate the slack, loop and tightening.
for i in range(20):
    b.bone = f"Thread.{i}"
    p = points[b.bone]
    b.tube("Red silk", lambda t: p + Z * (0.1 * t), lambda t: 0.0053, scarlet, 2)
    bead(p, 0.0052, scarlet)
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


counts = dict(Idle=100, Move=38, Attack=64, Hit=18, Victory=70, Yield=56)


def pose(name, t, p, key, beat):
    frame = round(counts[name] * t)
    rest = sin(p) if name == "Idle" else 0
    inspect = beat("Idle", 0.061, 0.228, 0.257, 0.484)
    mend = beat("Idle", 0.259, 0.49, 0.553, 0.819)
    nod = beat("Idle", 0.54, 0.742, 0.801, 0.959)
    step = sin(p) if name == "Move" else 0

    def wind(a, b, c, d):
        return beat("Attack", a / 64, b / 64, c / 64, d / 64)

    feed = wind(0, 11, 13, 21)
    draw = wind(9, 22, 24, 32)
    cast = wind(23, 32, 34, 45)
    lash = wind(28, 36, 36, 48)
    roll = wind(35, 44, 46, 57)
    close = wind(48, 56, 57, 64)
    hit = beat("Hit", 0, 0.143, 0.219, 0.491)
    guard = beat("Hit", 0.131, 0.421, 0.533, 0.98)
    tuck = beat("Victory", 0.044, 0.221, 0.264, 0.421)
    pull = beat("Victory", 0.241, 0.427, 0.491, 0.728)
    present = beat("Victory", 0.494, 0.837)
    slip = beat("Yield", 0, 0.205, 0.311, 0.622)
    bend = beat("Yield", 0.164, 0.682)
    wilt = beat("Yield", 0.459, 0.943)
    shift = V(
        (
            -0.032 * step
            + 0.016 * inspect
            + 0.064 * feed
            - 0.113 * draw
            + 0.093 * cast
            + 0.062 * lash
            - 0.081 * roll
            - 0.067 * hit
            + 0.057 * tuck
            - 0.071 * pull
            + 0.074 * present
            - 0.088 * bend,
            0.031 * feed
            + 0.086 * draw
            - 0.137 * cast
            - 0.076 * lash
            + 0.012 * roll
            + 0.061 * hit
            - 0.027 * tuck
            + 0.036 * pull
            + 0.064 * slip
            - 0.087 * wilt,
            0.006 * rest
            - 0.031 * step**2
            - 0.024 * inspect
            - 0.062 * feed
            - 0.108 * draw
            - 0.053 * cast
            - 0.064 * lash
            - 0.042 * roll
            - 0.079 * hit
            - 0.027 * guard
            - 0.074 * tuck
            - 0.042 * pull
            - 0.248 * bend,
        )
    )
    key("Root", Q(), shift)
    lean = (
        0.029 * rest
        + 0.086 * inspect
        + 0.091 * mend
        + 0.037 * step**2
        + 0.153 * feed
        - 0.107 * draw
        + 0.224 * cast
        + 0.146 * lash
        - 0.024 * roll
        + 0.079 * close
        - 0.158 * hit
        + 0.211 * guard
        + 0.204 * tuck
        - 0.091 * pull
        - 0.117 * present
        - 0.171 * slip
        + 0.216 * bend
        + 0.227 * wilt
    )
    twist = (
        -0.091 * inspect
        + 0.104 * mend
        + 0.175 * step
        - 0.284 * feed
        - 0.479 * draw
        + 0.462 * cast
        + 0.164 * lash
        - 0.24 * roll
        + 0.069 * close
        + 0.296 * hit
        - 0.29 * guard
        - 0.234 * tuck
        - 0.318 * pull
        + 0.211 * present
        + 0.329 * slip
        - 0.239 * wilt
    )
    spine = (
        Q(X, lean)
        @ Q(Z, twist)
        @ Q(
            Y,
            -0.054 * step
            + 0.081 * mend
            - 0.157 * draw
            + 0.129 * cast
            - 0.097 * roll
            - 0.196 * hit
            + 0.071 * guard
            + 0.091 * tuck
            - 0.142 * pull
            + 0.138 * present
            - 0.207 * bend,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            0.177 * inspect
            - 0.243 * mend
            - 0.296 * nod
            - 0.147 * step
            + 0.241 * feed
            + 0.318 * draw
            - 0.471 * cast
            - 0.18 * lash
            + 0.112 * roll
            - 0.317 * hit
            + 0.092 * guard
            + 0.11 * tuck
            - 0.538 * pull
            - 0.227 * present
            - 0.246 * slip
            + 0.117 * bend,
        )
        @ Q(
            X,
            0.033 * rest
            + 0.166 * inspect
            + 0.221 * mend
            - 0.151 * nod
            + 0.194 * feed
            - 0.193 * draw
            - 0.179 * cast
            - 0.146 * lash
            + 0.164 * roll
            - 0.244 * hit
            + 0.191 * guard
            + 0.223 * tuck
            - 0.192 * pull
            - 0.179 * present
            - 0.244 * slip
            + 0.084 * bend
            + 0.321 * wilt,
        )
        @ Q(
            Y,
            0.164 * inspect
            - 0.116 * nod
            + 0.183 * draw
            - 0.138 * cast
            + 0.237 * hit
            - 0.153 * guard
            + 0.137 * tuck
            - 0.118 * present
            - 0.169 * wilt,
        ),
    )
    key(
        "Locks",
        Q(
            X,
            0.049 * rest
            - 0.135 * step
            + 0.16 * mend
            - 0.151 * draw
            + 0.301 * cast
            - 0.169 * roll
            - 0.261 * hit
            + 0.143 * tuck
            + 0.189 * wilt,
        ),
    )
    key(
        "Bun",
        Q(
            Y,
            -0.042 * rest
            + 0.119 * step
            + 0.179 * draw
            - 0.207 * cast
            + 0.171 * hit
            - 0.17 * present
            - 0.145 * wilt,
        ),
    )
    key(
        "Chatelaine",
        Q(
            X,
            -0.154 * step
            + 0.089 * feed
            + 0.138 * draw
            - 0.271 * cast
            + 0.169 * roll
            - 0.179 * hit
            - 0.146 * tuck
            + 0.114 * pull
            - 0.235 * bend,
        ),
    )
    key(
        "Scissors",
        Q(
            Y,
            -0.082 * step
            + 0.126 * draw
            - 0.206 * cast
            + 0.104 * roll
            + 0.177 * guard
            + 0.113 * tuck
            - 0.164 * bend,
        ),
    )
    key(
        "Shawl",
        Q(
            X,
            0.027 * rest
            + 0.056 * step**2
            + 0.074 * feed
            + 0.187 * cast
            + 0.091 * roll
            + 0.107 * hit
            + 0.054 * tuck
            + 0.111 * bend,
        ),
    )
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.128 * step)
            + Z * (0.083 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.214 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.173 * step
                + 0.076 * draw
                - 0.124 * cast
                + 0.076 * hit
                - 0.129 * bend,
            )
            @ Q(Y, -s * (0.059 * feed + 0.104 * draw + 0.07 * cast + 0.166 * bend)),
            Z * max(0, -shift.z - 0.008),
        )
    # The ring hand follows a supportive arc while the working hand
    # pulls silk across the cloth and whips a loop into the courtyard.
    center = origin + V(
        (
            0.016 * rest - 0.042 * step,
            -0.026 * rest - 0.051 * step**2,
            0.024 * rest + 0.047 * step**2,
        )
    )
    sew = points["Thimble"] + V(
        (
            -0.017 * rest - 0.062 * step,
            -0.013 * rest - 0.049 * step**2,
            0.018 * rest + 0.071 * step,
        )
    )
    for w, o, h in [
        (inspect, (0.071, -0.437, 1.19), (-0.062, -0.512, 1.279)),
        (mend, (0.044, -0.382, 1.134), (-0.278, -0.631, 1.359)),
        (nod, (0.043, -0.415, 1.092), (-0.091, -0.533, 1.138)),
        (feed, (0.067, -0.458, 1.062), (-0.024, -0.536, 1.128)),
        (draw, (0.164, -0.408, 1.112), (-0.679, -0.242, 1.48)),
        (cast, (0.348, -0.361, 1.087), (-0.087, -0.794, 1.154)),
        (lash, (0.272, -0.348, 1.043), (0.124, -0.813, 1.237)),
        (roll, (0.166, -0.433, 1.211), (-0.379, -0.502, 0.946)),
        (close, (0.065, -0.399, 1.092), (-0.091, -0.591, 1.206)),
        (hit, (0.193, -0.434, 1.213), (-0.397, -0.422, 1.391)),
        (guard, (0.036, -0.406, 1.318), (-0.186, -0.567, 1.267)),
        (tuck, (0.063, -0.489, 1.016), (-0.019, -0.533, 1.164)),
        (pull, (0.134, -0.434, 1.213), (-0.603, -0.309, 1.629)),
        (present, (0.082, -0.517, 1.224), (-0.269, -0.592, 1.112)),
        (slip, (0.256, -0.364, 1.306), (-0.483, -0.41, 1.011)),
        (bend, (0.112, -0.529, 0.832), (-0.316, -0.407, 0.719)),
        (wilt, (0.027, -0.597, 0.658), (-0.344, -0.392, 0.497)),
    ]:
        center = center.lerp(V(o), w)
        sew = sew.lerp(V(h), w)
    q = (
        Q(
            Z,
            0.091 * rest
            - 0.161 * step
            - 0.147 * inspect
            - 0.077 * feed
            - 0.289 * draw
            + 0.439 * cast
            + 0.176 * lash
            - 0.141 * roll
            - 0.134 * hit
            - 0.169 * guard
            - 0.124 * pull
            - 0.192 * present
            + 0.174 * slip
            - 0.234 * wilt,
        )
        @ Q(
            X,
            0.124 * inspect
            - 0.11 * mend
            + 0.251 * feed
            - 0.138 * draw
            - 0.247 * cast
            + 0.079 * lash
            + 0.219 * roll
            - 0.183 * hit
            + 0.227 * guard
            + 0.163 * tuck
            - 0.119 * pull
            + 0.204 * present
            - 0.134 * slip
            + 0.491 * wilt,
        )
        @ Q(
            Y,
            0.053 * step
            + 0.116 * mend
            + 0.129 * draw
            - 0.226 * cast
            + 0.269 * roll
            + 0.196 * hit
            - 0.17 * guard
            + 0.177 * pull
            - 0.216 * slip
            - 0.186 * wilt,
        )
    )
    pinch = Q(
        Z,
        0.086 * mend
        - 0.393 * draw
        + 0.37 * cast
        + 0.162 * roll
        + 0.091 * guard
        - 0.231 * pull
        - 0.613 * wilt,
    ) @ Q(
        Y,
        0.073 * inspect
        - 0.222 * draw
        + 0.331 * cast
        - 0.098 * roll
        + 0.269 * hit
        - 0.186 * pull
        + 0.811 * wilt,
    )
    for s, k, mat, target in [(1, ".1", q, center), (-1, ".-1", pinch, sew)]:
        a, c, h = [points[n + k] for n in ("Arm", "Forearm", "Hand")]
        shoulder = points["Spine"] + shift + spine @ (a - points["Spine"])
        offset = mat @ (h - points["Hoop" if s == 1 else "Thimble"])
        delta = target + offset - shoulder
        limit = (c - a).length + (h - c).length - 0.01
        if delta.length > limit:
            target -= delta.normalized() * (delta.length - limit)
        local = points["Spine"] + spine.inverted() @ (
            target + offset - points["Spine"] - shift
        )
        reach(
            key,
            ["Arm" + k, "Forearm" + k, "Hand" + k],
            local,
            V((s * 0.724, 0.071, -1)),
            spine.inverted() @ mat,
        )
    key("Hoop")
    key("Thimble")
    key(
        "Drape",
        q.inverted()
        @ Q(
            X,
            0.143 * step
            - 0.094 * inspect
            + 0.194 * draw
            - 0.236 * cast
            + 0.269 * roll
            + 0.137 * guard
            - 0.181 * pull
            + 0.293 * bend,
        )
        @ Q(
            Y,
            0.146 * step
            + 0.127 * draw
            - 0.257 * cast
            + 0.149 * roll
            + 0.163 * hit
            + 0.138 * tuck
            - 0.218 * slip
            - 0.37 * wilt,
        ),
    )
    a = center + q @ (hoop(-0.041, -0.022, 0.112) - origin)

    def silk(u):
        sag = (
            0.122
            + 0.036 * rest
            - 0.076 * mend
            + 0.101 * feed
            - 0.091 * draw
            + 0.072 * roll
            - 0.091 * pull
            + 0.164 * bend
        )
        d = sin(pi * u)
        slack = a.lerp(sew, u) + V((0.063 * d * sin(u * tau), -0.103 * d, -sag * d))
        arc = V((0, -1.62, 1.16))
        l = abs(2 * u - 1)
        snap = arc.lerp(a if u < 0.5 else sew, l) + V(
            (-0.278 * sin(u * tau), 0.035 * sin(u * 2 * tau), 0.21 * sin(u * tau))
        )
        return slack.lerp(snap, lash) + V(
            (
                0.126 * cast * sin(tau * u),
                -0.199 * cast * d,
                0.15 * cast * sin(pi * 3 * u),
            )
        ) * (1 - lash)

    for i in range(20):
        k = f"Thread.{i}"
        start = silk(i / 20)
        direction = silk((i + 1) / 20) - start
        key(k, Z.rotation_difference(direction.normalized()), start - points[k] - shift)
        ctrl = rig.pose.bones[k]
        ctrl.scale = V((1 + 0.49 * lash, 10 * direction.length, 1 + 0.49 * lash))
        ctrl.keyframe_insert("scale", frame=frame)


bake(rig, counts.values(), pose)
