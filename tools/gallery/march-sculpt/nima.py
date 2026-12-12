"""Nima Cinder, cool-room steward of Cinderward. Reopen her studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Nima Cinder"]
# The studio scan fused the book and shawl into the draped chest.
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


pivot = V((0, -0.049, 1.621))
joint("Root", (0, 0, 0.946))
joint("Spine", (0, 0, 0.964), "Root")
joint("Head", (0, -0.021, 1.508), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.107, 0.011, 0.946), "Root")
    joint("Shin" + k, (s * 0.134, -0.089 + 0.062 * s, 0.532), "Thigh" + k)
    joint("Foot" + k, (s * 0.151, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 1.049), "Root")
    joint("Arm" + k, (s * 0.185, 0.003, 1.366), "Spine")
    joint(
        "Forearm" + k,
        (-0.321, -0.079, 1.102) if s < 0 else (0.357, -0.111, 1.085),
        "Arm" + k,
    )
    joint(
        "Hand" + k,
        (-0.531, -0.304, 0.947) if s < 0 else (0.202, -0.349, 1.204),
        "Forearm" + k,
    )
joint("Fingers", (-0.573, -0.334, 0.924), "Hand.-1")
joint("Book", (0.251, -0.301, 1.229), "Hand.1")
joint("Cord", (0, -0.143, 1.424), "Spine")
joint("Case", (0, -0.263, 1.115), "Cord")
joint("Bulb", (0, -0.284, 0.954), "Case")
joint("Towel", (0.212, -0.051, 0.958), "Root")
joint("Keys", (-0.176, -0.119, 1.038), "Root")
joint("Satchel", (0.031, 0.168, 1.031), "Root")
joint("Knot", (-0.053, 0.075, 1.623), "Head")
joint("Ties", (-0.063, 0.121, 1.624), "Knot")
turn = Q(Z, 0.177) @ Q(X, -0.089) @ Q(Y, 0.036)
for i in range(17):
    joint(f"Frost.{i}", (0, 0, 1.171), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(795)
front = paint("Cooling room", folder / "march-concepts/nima_cinder.webp")
back = paint("Cinder path", folder / "march-back-paintings/nima_cinder-rear.webp")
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
    p = V((0.151 * s, 0.067 * s, 0))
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
        lambda u, v: (315 + s * 69 + 17 * sin(tau * u), 601 - v * 47),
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

linen = material("Unbleached linen", (0.446, 0.332, 0.24))
pearl = material("Pearl", (0.609, 0.489, 0.354))
inkblue = material("Whortleberry", (0.027, 0.019, 0.024))
lace = material("Looped wool", (0.101, 0.061, 0.051))
scarlet = material("Spirit red", (0.517, 0.046, 0.012))
ice = material("Ice", (0.405, 0.709, 0.822))
hoar = material("Rime", (0.727, 0.876, 0.903))
for m in (pearl, brass, scarlet, ice):
    m.roughness = 0.274


def spot(p, r, mat):
    globe("Button", p, (r, r, r), mat, 9)


# Dark print skirt under a cream apron, hanging panels on both faces.
for s in (-1, 1):
    b.bone = f"Apron.{s}"

    def skirt(u, v):
        a = s * ((pi + 0.22) * u - 0.11)
        w = (
            0.189
            + 0.145 * v
            + 0.015 * cos(17 * a + 4 * v)
            + 0.009 * cos(31 * a - 5 * v)
        )
        return V(
            (
                w * sin(a),
                -0.819 * w * cos(a) + 0.033 * s * v,
                1.074 - 0.83 * v + 0.016 * v * sin(12 * a) + 0.014 * v * cos(5 * a),
            )
        )

    obj = cloth(
        "Printed wool",
        skirt,
        64,
        26,
        back,
        lambda u, v: (316 - 81 * s + 12 * sin(tau * u), 299 + 193 * v),
    )
    group = obj.vertex_groups.new(name="Root")
    for vert in obj.data.vertices:
        w = min(1, max(0, (vert.co.z - 0.651) * 2.63))
        group.add([vert.index], w, "REPLACE")
        obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
    b.tube("Gathered hem", lambda t: skirt(t, 1), lambda t: 0.005, inkblue, 83)
    for j in range(2):

        def apron(u, v):
            a = s * (0.912 * u - 0.057) + pi * j
            w = (
                0.217
                + 0.15 * v
                + 0.012 * sin(11 * a + 6 * v)
                + 0.006 * cos(31 * a + 5 * v)
            )
            h = 0.617 + 0.029 * sin(a * 3) + 0.014 * sin(15 * a) + 0.016 * j
            return V((w * sin(a), -0.817 * w * cos(a) + 0.021 * s * v, 1.047 - v * h))

        obj = cloth(
            "Pinny",
            apron,
            27,
            33,
            front if not j else back,
            lambda u, v: (
                (331 if not j else 306) + s * (39 if not j else 49) * u,
                245 + 178 * v,
            ),
        )
        group = obj.vertex_groups.new(name="Root")
        for vert in obj.data.vertices:
            w = min(1, max(0, (vert.co.z - 0.649) * 2.61))
            group.add([vert.index], w, "REPLACE")
            obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
        b.tube("Turned seam", lambda t: apron(t, 0.983), lambda t: 0.0033, hemp, 36)
        for i in range(17):
            p = apron(i / 17, 1)
            line(p, p - Z * rng.uniform(0.005, 0.025), 0.0013, linen)
b.bone = "Spine"
profile(
    "Neck",
    V(),
    [
        (1.348, 0.092, 0.093, 0),
        (1.433, 0.058, 0.059, -0.018),
        (1.538, 0.059, 0.063, -0.031),
        (1.566, 0.063, 0.064, -0.035),
    ],
    front,
    lambda u, v: (327 + 7 * sin(6 * u), 109 - 32 * v),
)
profile(
    "Bodice",
    V(),
    [
        (0.988, 0.164, 0.139, 0),
        (1.068, 0.161, 0.134, -0.003),
        (1.207, 0.183, 0.156, -0.009),
        (1.299, 0.205, 0.17, -0.013),
        (1.369, 0.197, 0.124, -0.006),
        (1.423, 0.124, 0.093, -0.007),
        (1.438, 0.073, 0.069, -0.013),
    ],
    front,
    lambda u, v: (338 + 10 * sin(tau * u), 191 - 69 * v),
    43,
)
for i in range(2):
    band(
        "Neck trim",
        V((0, -0.014, 1.414 + 0.012 * i)),
        0.099,
        0.091,
        0.008,
        linen if not i else inkblue,
    )


# Lacy shoulder fichu. The two diagonal yarn families leave real holes
# between the panels, a triangular point behind and a scalloped edge.
def shawl(u, v):
    a = tau * u
    w = 0.119 + 0.224 * max(0, v) ** 0.71 + 0.009 * sin(9 * a + 4 * v)
    r = 0.103 + 0.132 * v + 0.037 * sin(pi * v) + 0.011 * cos(13 * a + 3 * v)
    h = 0.151 + 0.113 * cos(a) ** 2 + 0.104 * max(0, -cos(a)) ** 5
    return V(
        (w * sin(a), -r * cos(a) - 0.017, 1.443 - h * v + 0.015 * cos(11 * a) * v * v)
    )


cloth(
    "Shawl",
    lambda u, v: shawl(u, 0.784 * v),
    87,
    19,
    back,
    lambda u, v: (316 + 44 * sin(tau * u), 101 + 63 * v),
)
for s in (-1, 1):
    for i in range(38):

        def thread(t):
            return shawl(i / 38 + s * 0.068 * t, 0.079 + 0.921 * t)

        b.tube(
            "Openwork",
            thread,
            lambda t: 0.0023 + 0.00067 * sin(34 * t),
            lace if i % 5 else umber,
            19,
        )
for i in range(5):
    b.tube(
        "Crochet",
        lambda t: shawl(t, 0.168 + 0.191 * i + 0.012 * sin(t * tau * 38)),
        lambda t: 0.0033,
        lace,
        159,
    )
for i in range(38):

    def scallop(t):
        return shawl((i + t) / 38, 0.941 + 0.101 * sin(pi * t))

    b.tube("Shell", scallop, lambda t: 0.0036, lace, 11)
    spot(scallop(0.5), 0.006, umber)
    if i % 2 == 0:
        p = scallop(0.5)
        h = 0.037 + 0.019 * cos(i)
        b.tube(
            "Tassel",
            lambda t: p + V((0.003 * sin(t * 14), 0, -t * h)),
            lambda t: 0.004 * (1 - 0.727 * t),
            lace,
            8,
        )
b.bone = "Root"
for i in range(4):

    def sash(t):
        a = t * tau
        return V(
            (
                (0.19 + 0.006 * sin(a * 11 + i)) * sin(a),
                -0.165 * cos(a),
                1.027 + 0.018 * i + 0.01 * sin(4 * a + i),
            )
        )

    b.tube("Braided sash", sash, lambda t: 0.014, hemp if i % 2 else umber, 61)
# Back pouch with curved flap and a separate latch.
b.bone = "Satchel"
p = points[b.bone] + V((-0.042, 0.093, -0.199))
profile(
    "Pocket",
    p,
    [
        (-0.101, 0, 0, 0),
        (-0.093, 0.099, 0.052, 0),
        (0.041, 0.113, 0.069, 0),
        (0.081, 0.101, 0.058, 0),
        (0.089, 0, 0, 0),
    ],
    back,
    lambda u, v: (293 + 23 * sin(tau * u), 314 - 38 * v),
    28,
)
for s in (-1, 1):
    line(p + V((0.071 * s, 0, 0.079)), points[b.bone] + X * 0.067 * s, 0.014, umber)
b.tube(
    "Pouch flap",
    lambda t: p
    + V(
        (
            0.096 * sin(pi * (t - 0.5)),
            0.073 * cos(pi * (t - 0.5)),
            0.066 - 0.08 * sin(pi * t),
        )
    ),
    lambda t: 0.006,
    leather,
    26,
)
band("Closure", p + Y * 0.071, 0.02, 0.022, 0.004, brass, Q(X, pi / 2))
# Folded striped kitchen towel at the right hip.
b.bone = "Towel"
p = points[b.bone]
band("Towel ring", p, 0.035, 0.043, 0.005, brass, Q(Z, 1.136) @ Q(X, pi / 2))


def towel(u, v):
    a = (u - 0.5) * 1.047
    w = 0.036 + 0.174 * v**0.6
    return p + V(
        (
            0.019
            + 0.121 * v
            + 0.015 * sin(21 * u + v * 6)
            + 0.011 * sin(v * 21)
            - 0.046 * a * a,
            w * a - 0.072 * v,
            -0.468 * v + 0.034 * v * sin(u * 14) + 0.012 * sin(u * 37),
        )
    )


cloth("Tea towel", towel, 33, 29, front, lambda u, v: (405 + 16 * u, 309 + 111 * v))
for j in range(3):
    b.tube(
        "Madder stripe",
        lambda t: towel(t, 0.681 + 0.034 * j),
        lambda t: 0.0047,
        rust if j != 1 else linen,
        46,
    )
for j in range(20):
    p0 = towel(j / 20, 1)
    line(p0, p0 - Z * rng.uniform(0.015, 0.052), 0.0016, linen)
b.bone = "Keys"
p = points[b.bone]
for i in range(11):
    band(
        "Chain",
        p + V((-0.005 * i, -0.009 * i, -0.027 * i)),
        0.015,
        0.019,
        0.0032,
        brass,
        Q(Z, 0.75 * i) @ Q(X, pi / 2),
    )
p += V((-0.054, -0.098, -0.317))
band("Key ring", p, 0.035, 0.036, 0.005, brass, Q(X, pi / 2))
for i in range(5):
    q = Q(Y, 0.139 * (i - 2))
    k = p + V((0.014 * (i - 2), 0, -0.026))
    h = 0.114 + 0.031 * sin(i * 6.77)
    band("Key eye", k, 0.009, 0.012, 0.0026, iron, q @ Q(X, pi / 2))
    line(k, k - q @ Z * h, 0.0048, brass if i % 2 else iron)
    for j in (0, 1):
        start = k - q @ Z * (h - 0.015 * j)
        line(start, start + q @ X * 0.016, 0.0048, brass)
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
        lambda u, v: (239 + 8 * sin(7 * u), 191 + 11 * v),
    )
    globe("Elbow", c, (0.075, 0.073, 0.071), inkblue)
    globe("Shoulder", a, (0.081, 0.08, 0.079), inkblue)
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
        lambda u, v: (213 + 4 * sin(6 * u) - 31 * v, 235 + 34 * v),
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
        lambda u, v: (227 + 10 * cos(6 * u), 211 + 13 * v),
    )
    for edge in (0, 1):
        cloth(
            "Inner fold",
            lambda u, v: cuff(u, edge).lerp(c + q @ Z * (0.084 * edge), v),
            52,
            4,
            front,
            lambda u, v: (229 + 12 * v, 211 + 14 * u),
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
        (folder / "march-source-final/nima_cinder/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 2.036
    return local(d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Measured steward")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Nima", mesh)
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
    return (a.x * 627 * (1 - v) + (329 + 6 * u) * v, a.y * 627 * (1 - v) + 33 * v)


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
    lambda u, v: (329 + 4 * sin(6 * u), 65 - 13 * v),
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
    return p.lerp(end, v) - Z * (0.011 * sin(pi * v))


cloth(
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (329 + 4 * sin(4 * u), 54 + 5 * v)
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
    mesh.vertices[i].co -= turn @ (Y * (0.0061 if i in (33, 133) else 0.0072))
b.eyes(mesh, gaze=0.53, opening=0.00416)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.264, 0.197, 0.161, 1)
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

    b.tube("Brow", arch, lambda t: 0.001 + 0.0024 * sin(pi * t), chestnut, 22)
    for i in range(19):
        p = arch(i / 19)
        line(
            p,
            p + turn @ V((0.003 * s, -0.001, 0.0036)),
            0.00073,
            copper if i % 8 == 0 else chestnut,
        )
    band(
        "Hoop",
        local(0.091 * s, -0.016, -0.058),
        0.008,
        0.015,
        0.002,
        brass,
        turn @ Q(X, pi / 2),
    )
    globe("Pearl", local(0.091 * s, -0.016, -0.074), (0.004, 0.005, 0.007), pearl, 11)


# The front hairline breaks the folded white band. More curls escape
# from her right temple, per the cool-room study.
def crown(u, v):
    a = tau * u
    t = v * pi / 2
    r = (0.103 + 0.005 * sin(17 * a + 6 * v)) * cos(t)
    return local(
        r * sin(a),
        0.009 - r * cos(a) - 0.019 * cos(a) ** 3 * cos(t),
        0.004 + 0.061 * cos(a) * cos(t) + 0.116 * sin(t),
    )


b.grid("Dark crown", crown, 72, 21, chestnut)
for s in (-1, 1):
    for i in range(17):

        def part(t):
            a = 0.011 + s * 1.423 * t + 0.013 * sin(13 * t + i)
            h = 0.035 + i * 0.021 + 0.022 * cos(t * 9 + i)
            return crown(a / tau, h) + turn @ V(
                (0.004 * sin(a), -0.004 * cos(a), 0.006 * cos(i + 8 * t))
            )

        b.tube(
            "Part",
            part,
            lambda t: 0.0037 * (1 - 0.93 * t * t),
            chestnut if i % 6 else copper,
            19,
        )
    for i in range(19 if s == 1 else 11):
        h = rng.uniform(0.084, 0.162)

        def curl(t):
            return local(
                s * (0.053 + 0.052 * sin(t * 1.73) + 0.013 * sin(17 * t + i * 0.513)),
                -0.091 + 0.063 * t + 0.019 * cos(17 * t + i * 0.566),
                0.076 - h * t + 0.011 * sin(11 * t + i),
            )

        b.tube(
            "Ringlet",
            curl,
            lambda t: 0.0047 * (1 - t * t) + 0.00041,
            chestnut if i % 4 else copper,
            29,
        )


# White linen gathered in radiating folds behind the ears.
def wrap(u, v):
    a = tau * u
    r = 0.124 + 0.003 * sin(14 * a + v * 6) + 0.002 * cos(25 * a - 5 * v)
    start = V(
        (r * sin(a), 0.014 - r * 0.86 * cos(a), 0.025 + 0.079 * cos(a) - 0.008 * sin(a))
    )
    end = V((-0.045 + 0.048 * sin(a), 0.154, 0.039 + 0.038 * cos(a)))
    return pivot + turn @ (
        start.lerp(end, v)
        + V(
            (
                0.037 * sin(a),
                -0.042 * cos(a),
                0.047 + 0.022 * cos(a) + 0.004 * cos(a * 13 + 3 * v),
            )
        )
        * sin(pi * v)
    )


cloth(
    "Steward linen",
    wrap,
    93,
    34,
    back,
    lambda u, v: (319 + 22 * sin(tau * u), 23 + 31 * v),
)
for j in range(2):
    b.tube(
        "Head cloth welt",
        lambda t: wrap(t, 0.027 * j),
        lambda t: 0.0039,
        linen if j else pearl,
        73,
    )
b.bone = "Knot"
p = points["Ties"]
line(p, pivot + turn @ V((-0.045, 0.154, 0.039)), 0.043, linen)
globe("Knot", p, (0.047, 0.046, 0.042), linen, 22)
for s in (-1, 1):
    b.tube(
        "Bow",
        lambda t: p
        + turn
        @ V(
            (s * 0.046 * sin(t * pi), 0.023 + 0.024 * sin(pi * t), 0.036 * sin(t * tau))
        ),
        lambda t: 0.016,
        linen if s < 0 else pearl,
        31,
    )
b.bone = "Ties"
for s in (-1, 1):

    def tail(u, v):
        return p + V(
            (
                0.066 * (u - 0.5) + s * 0.036 * v + 0.02 * sin(v * 8) - 0.081 * v,
                0.026 + 0.041 * v + 0.011 * cos(12 * u + 4 * v),
                -(0.289 + 0.041 * s) * v + 0.033 * u * v,
            )
        )

    cloth("Loose tie", tail, 15, 26, back, lambda u, v: (334 + 12 * u, 66 + 62 * v))
    for edge in (0, 1):
        b.tube("Rolled edge", lambda t: tail(edge, t), lambda t: 0.0023, linen, 25)
# Brass thermometer. Two equal lengths of cord and a single pivot line
# across the clavicles keep the cords taut through the case's forward arc.
b.bone = "Cord"
p = points["Cord"]
case = points["Case"]
for side in (-1, 1):
    a = p + X * 0.091 * side
    line(a, case, 0.0042, hemp)
    for i in range(12):
        spot(a.lerp(case, (i + 0.5) / 12), 0.0048, brass)
    b.bone = "Spine"
    b.tube(
        "Lay of cord",
        lambda u: a.lerp(V((side * 0.076, 0.019, 1.456)), u)
        + V((side * 0.026, 0, 0.021)) * sin(pi * u),
        lambda u: 0.0047,
        hemp,
        15,
    )
    b.bone = "Cord"
band("Swivel", case, 0.013, 0.015, 0.0037, brass, Q(X, pi / 2))
b.bone = "Case"


def racetrack(u, r):
    t = u * 4
    if t < 1:
        return V((r * cos(t * pi), 0, r * sin(t * pi) + 0.061))
    if t < 2:
        return V((-r, 0, 0.061 - 0.122 * (t - 1)))
    if t < 3:
        return V((-r * cos((t - 2) * pi), 0, -r * sin((t - 2) * pi) - 0.061))
    return V((r, 0, -0.061 + 0.122 * (t - 3)))


c = case - Z * 0.107
for j in range(2):
    b.tube(
        "Case edge",
        lambda u: c + racetrack(u, 0.029) - Y * 0.013 * j,
        lambda u: 0.0055,
        brass,
        69,
    )
    b.grid(
        "Backing",
        lambda u, v: c + racetrack(u, 0.029) * v - Y * 0.013 * j,
        72,
        8,
        pearl if j else brass,
    )
b.grid("Wall", lambda u, v: c + racetrack(u, 0.029) - Y * 0.013 * v, 73, 3, brass)
line(c + V((0, -0.019, -0.057)), c + V((0, -0.019, 0.065)), 0.004, iron)
line(c + V((0, -0.023, -0.057)), c + V((0, -0.023, 0.011)), 0.003, scarlet)
for j in range(23):
    p = c + V((0, -0.017, -0.053 + 0.00546 * j))
    for s in (-1, 1):
        line(
            p + s * 0.009 * X,
            p + s * (0.023 if j % 5 == 0 else 0.017) * X,
            0.001,
            inkblue,
        )
for j in (-1, 1):
    spot(c + V((0, -0.018, j * 0.077)), 0.0033, brass)
b.bone = "Bulb"
globe("Spirit", points["Bulb"], (0.008, 0.008, 0.011), scarlet)
# Leather-bound logbook, with page block, ribs, brass corners and ties.
b.bone = "Book"
p = points["Book"]
turn_book = Q(Z, 0.096) @ Q(Y, 0.276) @ Q(X, -0.108)


def book(x, y, z):
    return p + turn_book @ V((x, y, z))


def layer(y, h, w, d, mat):
    for s in (-1, 1):
        b.grid(
            "End",
            lambda u, v: book((2 * u - 1) * w, y + (2 * v - 1) * d, h * s),
            4,
            3,
            mat,
        )
        b.grid(
            "Edge",
            lambda u, v: book(w * s, y + (2 * u - 1) * d, (2 * v - 1) * h),
            4,
            5,
            mat,
        )
        if mat == front:
            cloth(
                "Binding",
                lambda u, v: book(w * (2 * u - 1), y + d * s, h * (2 * v - 1)),
                15,
                18,
                front,
                lambda u, v: (399 + 19 * u, 173 - 46 * v),
            )
        else:
            b.grid(
                "Sheet",
                lambda u, v: book(w * (2 * u - 1), y + d * s, h * (2 * v - 1)),
                5,
                6,
                mat,
            )


layer(0, 0.161, 0.087, 0.023, linen)
for side in (-1, 1):
    layer(0.027 * side, 0.169, 0.094, 0.005, front)
    for end in (-1, 1):
        for j in range(2):
            p0 = book(0.091 * end, 0.034 * side, (0.165 - 0.006 * j) * (-1 if j else 1))
            line(p0, p0 - turn_book @ X * 0.03 * end, 0.005, brass)
        spot(book(0.082 * end, 0.035 * side, 0.155), 0.004, brass)
for i in range(7):
    line(
        book(0.087, -0.02 + 0.006 * i, -0.159),
        book(0.087, -0.02 + 0.006 * i, 0.159),
        0.001,
        hemp,
    )
line(book(-0.091, 0, -0.169), book(-0.091, 0, 0.169), 0.032, leather)
for j in range(5):
    band(
        "Spine rib",
        book(-0.091, 0, -0.145 + 0.071 * j),
        0.032,
        0.033,
        0.004,
        umber,
        turn_book,
    )
line(book(0.017, -0.031, 0.135), book(0.017, -0.033, 0.204), 0.011, umber)
spot(book(0.017, -0.033, 0.211), 0.011, brass)
b.bone = "Hand.1"
globe("Palm", points[b.bone], (0.046, 0.032, 0.059), flesh, 19, turn_book)
for i in range(4):

    def grasp(t):
        return book(
            -0.039 - 0.079 * t,
            -0.051 - 0.013 * sin(pi * t) + 0.039 * t**5,
            0.019 - 0.021 * i - 0.017 * t,
        )

    b.tube("Finger", grasp, lambda t: 0.0127 - 0.003 * t, flesh, 15)
    globe("Tip", grasp(1), (0.009, 0.011, 0.011), flesh, 11)
    globe("Knuckle", grasp(0.268), (0.014, 0.014, 0.014), flesh, 11)
    globe(
        "Nail",
        grasp(0.837) - turn_book @ Y * 0.01,
        (0.009, 0.002, 0.006),
        lip,
        10,
        turn_book,
    )


def thumb(t):
    return book(-0.021 - 0.064 * t, -0.04 - 0.011 * sin(pi * t), 0.009 + 0.053 * t)


b.tube("Thumb", thumb, lambda t: 0.017 - 0.005 * t, flesh, 16)
spot(thumb(1), 0.012, flesh)
b.bone = "Hand.-1"
p = points[b.bone]
q = Q(Z, 0.541) @ Q(Y, -0.31)
globe("Palm", p + q @ V((-0.022, 0, 0)), (0.064, 0.041, 0.035), flesh, 21, q)
b.tube(
    "Thumb",
    lambda t: p + q @ V((-0.054 * t, 0.064 * sin(t * 1.826), -0.024 * t * t)),
    lambda t: 0.018 - 0.007 * t,
    flesh,
    15,
)
globe("Thumb tip", p + q @ V((-0.054, 0.062, -0.024)), (0.012, 0.012, 0.012), flesh)
globe("Wrist", p, (0.033, 0.033, 0.032), flesh)
b.bone = "Fingers"
for i in range(4):
    h = [0.089, 0.096, 0.088, 0.071][i]

    def finger(t):
        return p + q @ V(
            (
                -0.067 - t * h + 0.027 * t**4,
                (1.5 - i) * 0.021 * (1 + 0.412 * t),
                0.004 - 0.053 * t * t,
            )
        )

    b.tube("Finger", finger, lambda t: 0.0124 - 0.0032 * t, flesh, 17)
    globe("Pad", finger(1), (0.01, 0.009, 0.01), flesh)
    globe(
        "Nail",
        finger(0.901) + q @ V((-0.009, 0, 0.003)),
        (0.002, 0.006, 0.008),
        lip,
        9,
        q,
    )
    spot(finger(0.131), 0.013, flesh)
# A cold front rolls out of the left palm in two staggered curls.
for i in range(17):
    b.bone = f"Frost.{i}"
    p = points[b.bone]
    q = Q(Y, i * 2.743)
    profile(
        "Hoarfrost",
        p,
        [
            (-0.037, 0, 0, 0),
            (-0.015, 0.013, 0.019, 0),
            (0.013, 0.017, 0.023, 0),
            (0.051, 0, 0, 0),
        ],
        ice if i % 3 else hoar,
        None,
        5,
        q,
    )
    for j in (-1, 1):
        b.tube(
            "Vapour",
            lambda u: p
            + V(
                (0.018 * j + 0.012 * sin(5 * u + i), 0.193 * u, 0.026 * cos(5 * u + i))
            ),
            lambda u: 0.008 * (1 - 0.917 * u),
            hoar if j > 0 else ice,
            13,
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


counts = dict(Idle=104, Move=36, Attack=56, Hit=18, Victory=74, Yield=54)
release = {}


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])
    rest = sin(p) if name == "Idle" else 0
    read = beat("Idle", 0.062, 0.253, 0.381, 0.57)
    listen = beat("Idle", 0.457, 0.717, 0.814, 0.988)
    step = sin(p) if name == "Move" else 0

    def cold(a, b, c, d):
        return beat("Attack", a / 56, b / 56, c / 56, d / 56)

    draw = cold(0, 11, 13, 22)
    gather = cold(6, 18, 19, 27)
    dip = cold(13, 21, 23, 29)
    cast = cold(19, 27, 29, 39)
    chill = cold(25, 31, 35, 44)
    turn_back = cold(32, 41, 43, 51)
    lower = cold(40, 48, 49, 56)
    hit = beat("Hit", 0, 0.163, 0.231, 0.603)
    flinch = beat("Hit", 0.132, 0.48, 0.54, 0.992)
    high = beat("Victory", 0.013, 0.194, 0.317, 0.469)
    low = beat("Victory", 0.303, 0.526, 0.661, 0.89)
    nod = beat("Victory", 0.635, 0.752, 0.812, 0.933)
    note = beat("Victory", 0.726, 0.95)
    gasp = beat("Yield", 0.043, 0.279, 0.32, 0.617)
    huddle = beat("Yield", 0.153, 0.751)
    hide = beat("Yield", 0.419, 0.946)
    shift = V(
        (
            0.035 * step
            + 0.021 * read
            - 0.044 * draw
            - 0.066 * gather
            + 0.067 * cast
            + 0.043 * chill
            - 0.042 * hit
            - 0.041 * high
            - 0.066 * low
            + 0.073 * huddle,
            0.037 * gather
            + 0.034 * dip
            - 0.123 * cast
            - 0.041 * chill
            + 0.084 * hit
            - 0.033 * low
            + 0.049 * gasp
            - 0.051 * hide,
            0.004 * rest
            - 0.035 * step**2
            - 0.018 * read
            - 0.035 * draw
            - 0.084 * dip
            - 0.056 * cast
            - 0.056 * turn_back
            - 0.032 * hit
            - 0.077 * flinch
            - 0.166 * low
            - 0.034 * nod
            - 0.194 * huddle,
        )
    )
    key("Root", Q(), shift)
    lean = (
        0.016 * rest
        + 0.094 * read
        - 0.054 * listen
        + 0.053 * step**2
        - 0.071 * draw
        - 0.083 * gather
        + 0.148 * dip
        + 0.193 * cast
        + 0.061 * chill
        + 0.069 * turn_back
        - 0.224 * hit
        + 0.206 * flinch
        - 0.103 * high
        + 0.263 * low
        + 0.074 * nod
        - 0.147 * gasp
        + 0.163 * huddle
        + 0.191 * hide
    )
    twist = (
        0.187 * read
        - 0.179 * listen
        + 0.163 * step
        - 0.21 * draw
        - 0.294 * gather
        - 0.136 * dip
        + 0.314 * cast
        + 0.139 * chill
        - 0.132 * turn_back
        + 0.084 * lower
        + 0.218 * hit
        - 0.175 * flinch
        - 0.186 * high
        - 0.269 * low
        + 0.216 * note
        + 0.196 * gasp
        - 0.168 * hide
    )
    spine = (
        Q(X, lean)
        @ Q(Z, twist)
        @ Q(
            Y,
            0.046 * step
            + 0.113 * read
            - 0.077 * listen
            - 0.141 * draw
            - 0.118 * gather
            + 0.162 * cast
            - 0.146 * hit
            - 0.124 * low
            + 0.166 * hide,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            0.214 * read
            - 0.382 * listen
            - 0.213 * step
            + 0.152 * draw
            + 0.389 * gather
            + 0.121 * dip
            - 0.381 * cast
            - 0.177 * chill
            + 0.184 * turn_back
            - 0.278 * hit
            - 0.218 * high
            - 0.162 * low
            + 0.204 * note
            - 0.279 * gasp
            + 0.169 * hide,
        )
        @ Q(
            X,
            0.044 * rest
            + 0.361 * read
            - 0.143 * listen
            + 0.136 * draw
            - 0.174 * gather
            + 0.198 * dip
            - 0.17 * cast
            + 0.106 * turn_back
            - 0.206 * hit
            + 0.151 * flinch
            - 0.203 * high
            + 0.277 * low
            + 0.241 * nod
            + 0.113 * note
            + 0.329 * hide,
        )
        @ Q(
            Y,
            0.136 * read
            - 0.161 * gather
            + 0.162 * chill
            + 0.162 * hit
            - 0.127 * low
            + 0.132 * hide,
        ),
    )
    key(
        "Knot",
        Q(
            Y,
            0.071 * rest
            + 0.096 * step
            + 0.081 * read
            - 0.129 * gather
            + 0.193 * cast
            - 0.181 * hit
            + 0.139 * nod
            + 0.184 * hide,
        ),
    )
    key(
        "Ties",
        Q(
            X,
            0.096 * rest
            + 0.167 * step
            - 0.142 * read
            + 0.193 * draw
            + 0.231 * gather
            - 0.317 * cast
            + 0.161 * turn_back
            - 0.248 * hit
            + 0.223 * low
            - 0.172 * nod
            + 0.214 * hide,
        )
        @ Q(
            Y,
            0.117 * step
            - 0.283 * dip
            + 0.312 * chill
            - 0.147 * turn_back
            + 0.224 * flinch
            + 0.167 * note,
        ),
    )
    key(
        "Keys",
        Q(
            X,
            0.176 * step
            - 0.077 * read
            - 0.171 * draw
            + 0.163 * dip
            - 0.208 * cast
            + 0.169 * turn_back
            - 0.179 * hit
            + 0.127 * high
            - 0.224 * low
            - 0.229 * huddle,
        )
        @ Q(
            Y,
            0.081 * listen
            + 0.131 * gather
            + 0.164 * chill
            + 0.119 * low
            + 0.133 * huddle,
        ),
    )
    key(
        "Towel",
        Q(
            X,
            -0.169 * step
            - 0.094 * read
            + 0.123 * draw
            - 0.122 * dip
            + 0.267 * cast
            - 0.14 * lower
            + 0.187 * hit
            - 0.178 * low
            + 0.173 * hide,
        )
        @ Q(Y, -0.066 * listen - 0.128 * chill - 0.149 * high - 0.123 * huddle),
    )
    key(
        "Satchel",
        Q(
            X,
            0.114 * step
            + 0.089 * read
            - 0.153 * draw
            + 0.138 * cast
            - 0.181 * turn_back
            + 0.179 * hit
            + 0.21 * low
            + 0.274 * hide,
        ),
    )
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.129 * step)
            + Z * (0.076 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.24 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.163 * step
                + 0.089 * draw
                - 0.151 * cast
                + 0.112 * hit
                - 0.162 * low
                - 0.179 * huddle,
            )
            @ Q(Y, -s * (0.072 * gather + 0.092 * cast + 0.144 * low + 0.174 * huddle)),
            Z * (0.029 * cast + 0.115 * low + 0.129 * huddle),
        )
    # The hanging instrument pivots about a line through both shoulders.
    # Forward sway peaks a few frames after the palm changes direction.
    swing = (
        0.013 * rest
        - 0.069 * step**2
        - 0.083 * read
        - 0.041 * listen
        - 0.092 * draw
        - 0.053 * gather
        - 0.086 * dip
        - 0.117 * cast
        - 0.254 * chill
        + 0.027 * turn_back
        - 0.069 * lower
        - 0.031 * hit
        - 0.277 * flinch
        - 0.077 * high
        - 0.252 * low
        - 0.093 * nod
        - 0.067 * gasp
        - 0.107 * huddle
        - 0.142 * hide
    )
    key("Cord", Q(X, swing))
    key(
        "Case",
        Q(
            Y,
            0.072 * rest
            + 0.192 * step
            - 0.137 * read
            + 0.184 * draw
            + 0.131 * cast
            - 0.233 * chill
            + 0.124 * turn_back
            + 0.237 * hit
            - 0.162 * high
            + 0.127 * low
            - 0.196 * note
            + 0.149 * hide,
        )
        @ Q(X, -0.372 * swing),
    )
    key("Bulb")
    # Keep the book tucked against the right wrist. Only the free arm
    # reaches into the cold and checks the room at two different heights.
    right = points["Hand.1"] + V(
        (
            0.016 * rest + 0.019 * step,
            -0.014 * rest - 0.028 * step**2,
            0.013 * rest + 0.023 * step,
        )
    )
    for w, goal in [
        (read, (0.204, -0.464, 1.306)),
        (listen, (0.17, -0.372, 1.16)),
        (draw, (0.219, -0.351, 1.294)),
        (gather, (0.274, -0.276, 1.183)),
        (cast, (0.328, -0.231, 1.26)),
        (chill, (0.271, -0.314, 1.312)),
        (hit, (0.237, -0.318, 1.362)),
        (flinch, (0.17, -0.361, 1.234)),
        (high, (0.163, -0.349, 1.216)),
        (low, (0.221, -0.334, 1.141)),
        (note, (0.18, -0.397, 1.282)),
        (gasp, (0.223, -0.346, 1.293)),
        (hide, (0.139, -0.388, 1.363)),
    ]:
        right = right.lerp(V(goal), w)
    book = (
        Q(
            Y,
            0.026 * rest
            - 0.097 * step
            - 0.297 * read
            + 0.143 * gather
            + 0.211 * cast
            - 0.153 * hit
            - 0.207 * note
            - 0.334 * hide,
        )
        @ Q(
            X,
            0.294 * read
            - 0.108 * listen
            + 0.183 * draw
            - 0.188 * cast
            + 0.212 * hit
            - 0.116 * low
            + 0.141 * note,
        )
        @ Q(Z, 0.108 * listen + 0.151 * gather + 0.289 * cast - 0.167 * note)
    )
    reach(key, ["Arm.1", "Forearm.1", "Hand.1"], right, V((0.841, 0.111, -1)), book)
    key("Book")
    left = points["Hand.-1"] + V(
        (
            -0.021 * rest + 0.086 * step**2,
            -0.029 * rest + 0.124 * step,
            0.029 * rest + 0.073 * step**2,
        )
    )
    for w, goal in [
        (read, (-0.235, -0.354, 1.107)),
        (listen, (-0.579, -0.217, 1.221)),
        (draw, (-0.586, -0.34, 1.416)),
        (gather, (-0.491, 0.086, 1.596)),
        (dip, (-0.382, -0.142, 1.138)),
        (cast, (-0.181, -0.565, 1.391)),
        (chill, (-0.116, -0.533, 1.477)),
        (turn_back, (-0.456, -0.446, 1.196)),
        (lower, (-0.526, -0.196, 1.059)),
        (hit, (-0.571, 0.092, 1.366)),
        (flinch, (-0.282, -0.406, 1.237)),
        (high, (-0.501, -0.262, 1.716)),
        (low, (-0.404, -0.272, 0.918)),
        (note, (-0.204, -0.311, 1.087)),
        (gasp, (-0.528, -0.271, 1.453)),
        (hide, (-0.114, -0.402, 1.327)),
    ]:
        left = left.lerp(V(goal), w)
    wrist = (
        Q(
            Z,
            0.106 * rest
            - 0.191 * step
            + 0.173 * listen
            + 0.461 * draw
            - 0.376 * gather
            + 0.964 * cast
            + 0.24 * chill
            + 0.368 * turn_back
            - 0.228 * hit
            + 0.461 * high
            + 0.372 * low
            + 0.132 * hide,
        )
        @ Q(
            Y,
            0.071 * step
            + 0.667 * read
            + 0.397 * listen
            + 0.629 * draw
            + 0.179 * gather
            + 0.528 * cast
            + 0.24 * chill
            - 0.197 * hit
            + 0.747 * high
            + 0.189 * low
            + 0.767 * note
            + 0.891 * hide,
        )
        @ Q(
            X,
            0.137 * step
            + 0.346 * draw
            - 0.287 * gather
            + 0.319 * cast
            + 0.283 * high
            - 0.353 * low,
        )
    )
    reach(
        key, ["Arm.-1", "Forearm.-1", "Hand.-1"], left, V((-0.91, 0.142, -0.776)), wrist
    )
    fingers = Q(
        Y,
        0.074 * rest
        + 0.113 * step
        - 0.35 * read
        + 0.21 * draw
        - 0.607 * gather
        - 0.247 * dip
        + 0.384 * cast
        + 0.197 * chill
        - 0.144 * turn_back
        - 0.246 * hit
        + 0.301 * high
        + 0.231 * low
        - 0.387 * hide,
    )
    key("Fingers", fingers)
    origin = (
        points["Spine"]
        + shift
        + spine
        @ (
            left
            - points["Spine"]
            + wrist
            @ (
                points["Fingers"]
                - points["Hand.-1"]
                + fingers @ V((-0.042, -0.028, -0.023))
            )
        )
    )
    for i in range(17):
        k = f"Frost.{i}"
        start = 24 + i % 5
        end = 41 + i % 4
        if name == "Attack" and frame == start:
            release[i] = origin.copy()
        u = max(0, min(1, (frame - start) / (33 - start)))
        a = i * 2.399 + u * 3.38
        radius = 0.419 * sin(i * 3.827) * u
        pos = release.get(i, origin).lerp(V((0, -1.74 - 0.076 * sin(i), 1.14)), u) + V(
            (radius * cos(a), 0, 0.694 * u * (1 - u) + radius * sin(a))
        )
        late = max(0, frame - 33)
        pos += V((0.011 * late * cos(i), -0.057 * late, 0.024 * late * sin(i)))
        active = cold(start - 1, start, end + 1, end + 4)
        visible = cold(start, start + 2, 36, end)
        key(k, Q(Y, active * (i + u * 4)), active * (pos - points[k] - shift))
        ctrl = rig.pose.bones[k]
        ctrl.scale = V((1, 1, 1)) * max(0.0001, visible)
        ctrl.keyframe_insert("scale", frame=frame)


bake(rig, counts.values(), pose)
