"""Dara Quin, name restorer at the Hollow Abbey. Reopen her studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Dara Quin"]
# The studio scan fused the rubbing and sleeves into the draped chest.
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


pivot = V((0, -0.044, 1.604))
joint("Root", (0, 0, 0.924))
joint("Spine", (0, 0, 0.944), "Root")
joint("Head", (0, -0.019, 1.497), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.107, 0.011, 0.924), "Root")
    joint("Shin" + k, (s * 0.134, -0.069 + 0.031 * s, 0.492), "Thigh" + k)
    joint("Foot" + k, (s * 0.149, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.149, 0, 1.034), "Root")
    joint("Arm" + k, (s * 0.172, 0.009, 1.355), "Spine")
    joint(
        "Forearm" + k,
        (-0.308, -0.154, 1.103) if s < 0 else (0.283, -0.173, 1.096),
        "Arm" + k,
    )
    joint(
        "Hand" + k,
        (-0.241, -0.412, 1.196) if s < 0 else (0.157, -0.439, 1.174),
        "Forearm" + k,
    )
joint("Rubbing", (-0.051, -0.471, 1.178), "Hand.-1")
joint("Crumple", (-0.051, -0.471, 1.136), "Rubbing")
joint("Satchel", (0.189, -0.037, 1.017), "Root")
joint("Seal", (0.246, -0.172, 0.885), "Satchel")
joint("Mantle", (0, 0.079, 1.414), "Spine")
joint("Braid", (-0.042, 0.036, 1.633), "Head")
joint("Plait", (-0.033, 0.145, 1.411), "Braid")
joint("Locks", (-0.011, -0.092, 1.656), "Head")
joint("Scrolls", (0.287, -0.164, 1.102), "Forearm.1")
turn = Q(Z, 0.278) @ Q(X, -0.133) @ Q(Y, -0.047)
for i in range(7):
    joint(f"Mark.{i}", (0, 0, 1.131), "Root")
for i in range(12):
    joint(f"Dust.{i}", (0, 0, 1.131), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(306)
front = paint("Recovered impressions", folder / "march-concepts/dara_quin.webp")
back = paint("The eighth stone", folder / "march-back-paintings/dara_quin-rear.webp")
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
    [(0.826, 0.155, 0.112, 0), (0.942, 0.191, 0.138, 0), (1.063, 0.161, 0.125, 0)],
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
        lambda u, v: (312 + s * 77 + 17 * sin(tau * u), 601 - v * 47),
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
        line(a, end, 0.056 if n else 0.069, leather)
        globe("Knee", a, (0.063, 0.059, 0.071), leather, 12)

wool = material("Black watch", (0.023, 0.021, 0.023))
flax = material("Calico", (0.307, 0.238, 0.162))
burgundy = material("Wine", (0.078, 0.022, 0.019))
gilt = material("Old gilt", (0.247, 0.141, 0.054))
pewter = material("Pewter", (0.096, 0.081, 0.064))
paper = material("Parchment", (0.489, 0.391, 0.278))
chalk = material("Chalk dust", (0.864, 0.831, 0.781))


def bead(p, r, mat):
    globe("Bead", p, (r, r, r), mat, 8)


# Rough linen projects from the split faces of three wine-coloured gores.
for s in (-1, 1):
    b.bone = f"Apron.{s}"
    for j in range(3):

        def skirt(u, v):
            a = s * (
                (u if s > 0 else 1 - u) * [3.4, 3.518, 2.964][j]
                + [-0.113, -0.218, 0.138][j]
            )
            w = (
                0.177
                + 0.144 * v
                + 0.017 * cos(14 * a - v * 3)
                + 0.008 * sin(29 * a + v * 2)
                + 0.019 * j
            )
            z = 1.062 - v * (
                0.843 - 0.118 * j + 0.051 * cos(a * 2) + 0.018 * sin(a * 13)
            )
            if j == 2:
                z -= v * (0.061 + 0.049 * sin(a * 5 + 0.32) + 0.007 * cos(24 * a))
            return V(
                (
                    w * sin(a),
                    -0.849 * w * cos(a) + 0.006 * v + 0.012 * s * v,
                    z + 0.017 * v * sin(26 * a + v),
                )
            )

        def dye(u, v):
            return [
                (304 + 29 * sin(4 * u), 492 + 45 * v),
                (374 + 28 * sin(7 * u), 366 + 128 * v),
                (220 + 137 * u, 338 + 75 * v),
            ][j]

        obj = cloth(["Calico", "Madder", "Gore"][j], skirt, 56, 24, back, dye)
        group = obj.vertex_groups.new(name="Root")
        for vert in obj.data.vertices:
            w = min(1, max(0, (vert.co.z - 0.586) * 2.84))
            group.add([vert.index], w, "REPLACE")
            obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
        for edge in (1, 0.967):
            b.tube(
                "Welt",
                lambda t: skirt(t, edge),
                lambda t: 0.0024,
                flax if j == 0 else burgundy if edge == 1 else umber,
                62,
            )
        for i in range(25):
            p = skirt((i + 0.56) / 25, 1)
            h = rng.uniform(0.009, 0.047)
            b.tube(
                "Ragged yarn",
                lambda t: p + V((0.003 * t, 0.004 * sin(7 * t), -t * h)),
                lambda t: 0.0024 * (1 - 0.913 * t),
                hemp if j == 0 else burgundy,
                6,
            )
    # Loose strips of old patterned fabric under the belt.
    for i in range(4):
        a = s * (i * 0.852 + 0.512)

        def tab(u, v):
            angle = a + 0.371 * (u - 0.5) + 0.09 * sin(3 * v + i)
            d = 0.232 + 0.141 * v + 0.011 * cos(11 * u + 5 * v)
            return V(
                (
                    d * sin(angle),
                    -0.88 * d * cos(angle),
                    1.034
                    - v
                    * (0.371 + 0.066 * cos(2 * i) + 0.056 * u + 0.014 * cos(11 * u)),
                )
            )

        cloth("Tab", tab, 13, 21, front, lambda u, v: (268 + 12 * u, 244 + 106 * v))
        for edge in (0, 1):
            b.tube("Fine piping", lambda t: tab(edge, t), lambda t: 0.0023, gilt, 19)
b.bone = "Spine"
profile(
    "Neck",
    V(),
    [
        (1.334, 0.08, 0.076, 0),
        (1.407, 0.058, 0.06, -0.013),
        (1.526, 0.054, 0.064, -0.028),
        (1.571, 0.063, 0.061, -0.038),
    ],
    front,
    lambda u, v: (271 + 6 * sin(6 * u), 96 - 15 * v),
)
profile(
    "Vest",
    V(),
    [
        (0.948, 0.164, 0.144, 0),
        (1.029, 0.176, 0.155, 0),
        (1.22, 0.192, 0.168, -0.003),
        (1.288, 0.201, 0.164, -0.012),
        (1.374, 0.186, 0.112, -0.012),
        (1.412, 0.077, 0.073, -0.024),
    ],
    back,
    lambda u, v: (325 + 18 * sin(tau * u), 284 - 73 * v),
    44,
)
for j in range(11):
    h = 1.044 + 0.023 * j
    bead(V((0.011, -0.171, h)), 0.008, brass)
b.bone = "Root"
for j in range(3):
    band(
        "Belt",
        V((0, 0, 1.02 + 0.017 * j)),
        0.199,
        0.167,
        0.014,
        leather if j else umber,
    )
# The shoulder strap is continuous from front to back, tapering towards
# the buckles near the worn grey satchel.
b.bone = "Spine"
for s in (-1, 1):

    def strap(t):
        return V(
            (
                -0.131 + 0.371 * t,
                s * (0.114 * sin(t * pi) + 0.082 * t + 0.044),
                1.433 - 0.441 * t,
            )
        )

    b.tube("Leather strap", strap, lambda t: 0.017, leather, 38)
    b.tube("Seam", lambda t: strap(t) + Y * 0.015 * s, lambda t: 0.0019, hemp, 38)
b.bone = "Satchel"
p = points[b.bone] + V((0.102, -0.059, -0.174))
q = Q(Z, 1.027) @ Q(Y, 0.099)
profile(
    "Satchel",
    p,
    [
        (-0.132, 0, 0, 0),
        (-0.121, 0.126, 0.056, 0),
        (-0.087, 0.158, 0.074, 0),
        (0.089, 0.151, 0.069, 0),
        (0.112, 0.125, 0.058, 0),
        (0.117, 0, 0, 0),
    ],
    front,
    lambda u, v: (336 + 23 * sin(tau * u), 332 - 58 * v),
    44,
    q,
)
for s in (-1, 1):
    d = p + q @ V((s * 0.13, 0, 0.112))
    line(d, points[b.bone] + Y * 0.104 * s, 0.018, leather)
    band("Link", d, 0.024, 0.026, 0.005, brass, q @ Q(Y, pi / 2))
    b.tube(
        "Welt",
        lambda t: p + q @ V((s * 0.127, -0.046, 0.106 - 0.212 * t)),
        lambda t: 0.0042,
        leather,
        22,
    )


def lid(u, v):
    return p + q @ V(
        (
            (u - 0.5) * (0.291 - 0.038 * v),
            -0.088 * sin(pi * v * 0.626),
            0.118 - 0.117 * v + 0.027 * abs(2 * u - 1) ** 3,
        )
    )


cloth("Satchel flap", lid, 28, 14, front, lambda u, v: (312 + 57 * u, 272 + 27 * v))
b.tube("Turned edge", lambda t: lid(t, 1), lambda t: 0.0058, leather, 36)
for j in range(3):
    bead(lid(0.5, 0.674) - Z * 0.038 * j, 0.009, brass)
line(lid(0.5, 0.484), lid(0.5, 1) - Z * 0.067, 0.014, leather)
band(
    "Buckle",
    lid(0.5, 0.838) - q @ Y * 0.016,
    0.018,
    0.016,
    0.005,
    brass,
    q @ Q(X, pi / 2),
)
b.bone = "Seal"
d = points[b.bone]
line(d, d - Z * 0.061, 0.004, umber)
spin(
    "Stamp",
    d,
    [
        (-0.098, 0.021),
        (-0.084, 0.021),
        (-0.081, 0.011),
        (-0.054, 0.013),
        (-0.044, 0.005),
    ],
    brass,
    19,
)
b.bone = "Mantle"


def knit(u, v):
    a = tau * u
    r = 0.103 + 0.256 * v + 0.009 * cos(a * 12 + 2 * v)
    h = (
        1.449
        + 0.123 * sin(a) ** 2 * max(0, sin(pi * v)) ** 0.73
        - v * (0.217 + 0.121 * cos(a) ** 4 + 0.036 * sin(a))
        - 0.009 * cos(6 * a) * v
    )
    return V(
        (
            r * sin(a),
            -0.009
            - (
                0.109
                + 0.128 * v
                + 0.052 * max(0, sin(pi * v))
                + 0.062 * v * sin(a) ** 2
                + 0.009 * sin(15 * a + v * 2)
            )
            * cos(a),
            h,
        )
    )


cloth(
    "Shawl",
    knit,
    93,
    29,
    back,
    lambda u, v: (299 + 29 * cos(2 * tau * u), 127 + 36 * v),
)
for j in range(4):
    b.tube(
        "Fold",
        lambda t: knit(t, 0.018 + 0.211 * j),
        lambda t: 0.016 - 0.003 * j,
        wool,
        93,
    )
for v in (0.883, 0.961):
    b.tube("Gilt edge", lambda t: knit(t, v), lambda t: 0.0031, gilt, 97)
for j in range(57):
    u = (j + 0.3) / 57
    b.tube(
        "Embroidered lozenge",
        lambda t: knit(u + 0.005 * cos(tau * t), 0.922 + 0.031 * sin(tau * t)),
        lambda t: 0.0019,
        gilt,
        11,
    )
    d = knit(u, 1)
    for i in (-1, 1):
        b.tube(
            "Fringe",
            lambda t: d
            + V(
                (
                    0.005 * i * t + 0.003 * sin(9 * t),
                    0.007 * cos(7 * t),
                    -t * (0.071 + 0.032 * sin(j)),
                )
            ),
            lambda t: 0.0028 * (1 - 0.85 * t),
            wool,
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
        lambda u, v: (381 + 9 * sin(7 * u), 182 + 39 * v),
    )
    globe("Elbow", c, (0.075, 0.073, 0.071), flax)
    globe("Shoulder", a, (0.081, 0.08, 0.079), flax)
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
        lambda u, v: (221 + 39 * v, 199 + 6 * sin(9 * u)),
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
        lambda u, v: (320 + 9 * cos(6 * u), 156 + 29 * v),
    )
    for edge in (0, 1):
        cloth(
            "Inner fold",
            lambda u, v: cuff(u, edge).lerp(c + q @ Z * (0.084 * edge), v),
            52,
            4,
            front,
            lambda u, v: (319 + 9 * v, 164 + 16 * u),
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
        (folder / "march-source-final/dara_quin/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 2.01
    return local(d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Restorer")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Dara", mesh)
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
    return (a.x * 627 * (1 - v) + (278 + 4 * u) * v, a.y * 627 * (1 - v) + 38 * v)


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
        (-0.082, 0.036, 0.036, 0.012),
        (-0.057, 0.064, 0.056, 0.012),
        (-0.021, 0.084, 0.077, 0.012),
        (0.025, 0.089, 0.079, 0.006),
        (0.059, 0.072, 0.069, 0.009),
        (0.078, 0.054, 0.051, 0.008),
        (0.09, 0.029, 0.033, 0.008),
        (0.094, 0, 0, 0.006),
    ],
    front,
    lambda u, v: (273 + 4 * sin(6 * u), 66 - 11 * v),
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
    end = local(0.074 * sin(a), 0.021 - 0.031 * cos(a), -0.076 + 0.042 * abs(sin(a)))
    return p.lerp(end, v) - turn @ Z * (0.005 * sin(pi * v))


cloth(
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (277 + 4 * sin(4 * u), 58 + 6 * v)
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
# A searching glance, subtle squint and the ringlets escaping from
# the forehead. Round the upper lid to follow each measured orbit.
for i in (33, 133, 263, 362):
    mesh.vertices[i].co -= turn @ (Y * (0.0082 if i in (33, 133) else 0.009))
b.eyes(mesh, gaze=0.607, opening=0.0046)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.242, 0.196, 0.153, 1)
chestnut = material("Chestnut", (0.083, 0.026, 0.012))
copper = material("Copper", (0.192, 0.064, 0.018))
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
    r = (0.103 + 0.004 * cos(14 * a + 5 * v) + 0.003 * cos(23 * a + 6 * v)) * cos(t)
    return local(
        r * sin(a),
        0.008 - r * cos(a) - 0.024 * cos(a) ** 3 * cos(t),
        0.009 + 0.052 * cos(a) * cos(t) + 0.115 * sin(t),
    )


b.grid("Crown", crown, 87, 24, chestnut)
for s in (-1, 1):
    for i in range(20):
        u = (i + 0.31) / 20

        def strand(t):
            a = (
                -0.117
                + 0.07 * cos(5 * u)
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
            a = 0.025 + s * (0.102 * t + 0.013 * sin(9 * t + n))
            return local(
                a,
                -0.119 + 0.084 * t * t + 0.013 * sin(12 * t + n),
                0.121 - (0.171 + 0.064 * cos(n)) * t * t + 0.011 * cos(9 * t + n),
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
# Thick auburn hair tied low at the nape with an over-under braid. Its
# lower half rides the back of the mantle independently of the head.
b.bone = "Braid"
p = local(-0.018, 0.107, -0.044)
globe("Knot", p, (0.083, 0.074, 0.071), chestnut, 22)
for i in range(31):
    n = tau * i / 31

    def knot(t):
        a = n + 2.264 * t
        w = 0.087 - 0.063 * t * t + 0.009 * cos(18 * t + i)
        return p + V(
            (w * sin(a), 0.079 * sin(1.718 * t) + 0.006 * cos(15 * t + i), w * cos(a))
        )

    b.tube(
        "Waves",
        knot,
        lambda t: 0.009 * (1 - 0.78 * t),
        chestnut if i % 5 else copper,
        19,
    )
for i in range(14):

    def loose(t):
        a = t * 14 + i
        return p + V(
            (
                0.081 * cos(i) + 0.021 * sin(a),
                0.046 * sin(i) + 0.023 * cos(a),
                0.013 - 0.132 * t + 0.021 * cos(a),
            )
        )

    b.tube(
        "Flyaway",
        loose,
        lambda t: 0.003 * (1 - 0.822 * t),
        chestnut if i % 3 else copper,
        18,
    )
for j in range(3):

    def braid(t):
        a = j * tau / 3 + 16 * t
        return V(
            (
                -0.052 + 0.036 * t + 0.034 * sin(a) * (1 - 0.4 * t),
                0.112 + 0.167 * sin(t * 1.74) + 0.019 * cos(2 * a),
                1.537 - 0.428 * t,
            )
        )

    for i in (0, 1):
        b.bone = "Braid" if i == 0 else "Plait"
        d = 0.301
        strand = lambda t: braid(t * d if not i else d + (1 - d) * t)
        b.tube("Plait", strand, lambda t: 0.022 - 0.004 * t - 0.004 * i, chestnut, 26)
        b.tube(
            "Curl",
            lambda t: strand(t) + V((0.009 * sin(23 * t), 0.018, 0.003 * cos(t * 18))),
            lambda t: 0.0042,
            copper,
            26,
        )
    b.tube(
        "Tail",
        lambda t: braid(1)
        + V((0.018 * sin(6 * t + j), 0.017 * cos(7 * t), -0.071 * t)),
        lambda t: 0.012 * (1 - 0.944 * t),
        chestnut,
        12,
    )
band("Bronze tie", V((-0.016, 0.277, 1.111)), 0.036, 0.04, 0.009, brass)
b.bone = "Locks"
for i in range(7):

    def curl(t):
        return local(
            -0.032 - 0.068 * t + 0.011 * cos(15 * t + 0.241 * i),
            -0.119 + 0.034 * t + 0.013 * sin(16 * t + 0.593 * i),
            0.102 - 0.209 * t + 0.018 * sin(12 * t + 0.193 * i),
        )

    b.tube(
        "Temple curl",
        curl,
        lambda t: 0.0027 * (1 - 0.963 * t),
        chestnut if i % 3 else copper,
        21,
    )
# Double-wrapped chalk rolls on her cuff. The inner spiral is open.
b.bone = "Scrolls"
c = points["Forearm.1"]
h = points["Hand.1"]
q = Z.rotation_difference((h - c).normalized())
for i in range(3):
    p = c.lerp(h, 0.37) + q @ V(
        (0.098 * cos(0.67 * i - 0.6), 0.104 * sin(0.67 * i - 0.6), 0.009 * i)
    )

    def spiral(t, v):
        r = 0.011 + t * 0.024
        return p + q @ V(
            (
                r * cos(t * 5 * pi),
                r * sin(t * 5 * pi),
                -0.123 + 0.241 * v + 0.006 * cos(t * 11 + i),
            )
        )

    cloth(
        "Chalk roll",
        spiral,
        49,
        5,
        front,
        lambda u, v: (301 + 19 * v, 183 + 6 * sin(tau * u)),
    )
    for top in (0, 1):
        b.tube("Paper edge", lambda t: spiral(t, top), lambda t: 0.0023, paper, 43)
    for s in (-1, 1):
        spin(
            "Leather tie",
            p + q @ Z * (s * 0.058),
            [(-0.012, 0.037), (0.012, 0.037)],
            leather,
            20,
            q,
        )
for s in (-1, 1):
    band(
        "Binding",
        c.lerp(h, 0.37) + q @ Z * (s * 0.058),
        0.122,
        0.093,
        0.009,
        leather,
        q,
    )
# Hand-burnished rubbing, frayed edges and torn corners from the source
# painting. Weight the lower flap progressively to cross the paper crease.
b.bone = "Rubbing"
origin = points["Rubbing"]


def sheet(u, v):
    x = u - 0.5
    z = v - 0.5
    return origin + V(
        (
            0.312 * x + 0.033 * z + 0.002 * cos(29 * v) + 0.001 * sin(81 * v),
            -0.007 * cos(4 * pi * x)
            + 0.009 * sin(v * 9) * cos(pi * x)
            + 0.004 * sin(23 * u) * z
            - 0.021 * z * z,
            0.404 * z - 0.037 * x + 0.004 * cos(19 * u) + 0.003 * sin(62 * u),
        )
    )


def graphite(u, v):
    return (119 + 75 * u - 2 * v, 122 + 23 * u + (1 - v) * 105)


obj = cloth("Rubbing", sheet, 56, 50, front, graphite)


def crease(obj):
    g = obj.vertex_groups.new(name="Crumple")
    for vert in obj.data.vertices:
        w = min(1, max(0, (1.139 - vert.co.z) * 9.4))
        g.add([vert.index], w, "REPLACE")
        obj.vertex_groups["Rubbing"].add([vert.index], 1 - w, "REPLACE")


crease(obj)
for i in (0, 1):
    b.bone = "Crumple" if i == 0 else "Rubbing"
    for j in range(37):
        p = sheet(round((j + 0.371) * 56 / 37) / 56, i)
        line(
            p,
            p
            + V(
                (
                    0.002 * sin(j),
                    0.003 * cos(j),
                    (0.012 + 0.007 * cos(14 * j)) * (i - 0.5),
                )
            ),
            0.0011,
            paper,
        )
b.bone = "Crumple"
for i in range(6):
    p = sheet(0.08 + 0.157 * i, 0.113) - Y * 0.005
    b.tube(
        "Rubbing mark",
        lambda t: p + V((0.01 * sin(8 * t), 0, 0.028 * t)),
        lambda t: 0.0016,
        pewter,
        9,
    )
b.bone = "Rubbing"
for i in range(7):
    u = 0.211 + 0.088 * i
    v = 0.521 + 0.21 * i / 7
    for j in range(3):
        a = pi * (2 * j / 3 - 0.5) + i * 0.417

        def lettering(t):
            x = 0.044 * ((1 - t) * sin(a) + t * sin(a + 1.423))
            y = 0.043 * ((1 - t) * cos(a) + t * cos(a + 1.423))
            return sheet(u + x, v + y) - Y * 0.002

        b.tube(
            "Recovered print", lettering, lambda t: 0.0021 * (1 - 0.41 * t), pewter, 7
        )
for i in range(2):
    b.tube(
        "Lintel",
        lambda t: sheet(0.127 + t * 0.746, 0.801 + 0.098 * sin(pi * t) + 0.031 * i)
        - 0.002 * Y,
        lambda t: 0.0019,
        pewter,
        34,
    )


# Both hands pinch the opposing edges.
def finger(a, c, d, r):
    def curve(t):
        return a * (1 - t) ** 2 + c * 2 * t * (1 - t) + d * t * t

    b.tube(
        "Finger", curve, lambda t: r * (1 - 0.28 * t + 0.034 * sin(12 * t)), flesh, 12
    )
    globe("Tip", d, (0.73 * r, 0.74 * r, 0.71 * r), flesh, 9)
    globe("Nail", d - Y * 0.006, (0.48 * r, 0.22 * r, 0.61 * r), hemp, 9)


for s in (-1, 1):
    b.bone = f"Hand.{s}"
    p = sheet(1 if s == 1 else 0, 0.511)
    palm = p + V((0.028 * s, 0.035, 0))
    line(points[b.bone], palm, 0.031, flesh)
    globe("Palm", palm, (0.037, 0.033, 0.051), flesh, 19)
    for i in range(4):
        a = p + V(((0.032 + 0.002 * i) * s, 0.027, 0.031 - 0.021 * i + 0.009 * s))
        end = a + V(
            (
                [-0.073, -0.084, -0.078, -0.058][i] * s,
                -0.048 + 0.002 * i,
                [0.014, 0.004, 0.001, -0.006][i] + 0.012 * max(0, s),
            )
        )
        finger(
            a,
            a + V((0.012 * s, -0.077, 0.013 - 0.003 * i)),
            end,
            0.011 if i < 3 else 0.009,
        )
        bead(a.lerp(end, 0.36) + V((0.017 * s, -0.028, 0.004)), 0.009, flesh)
    finger(
        palm + Z * 0.035,
        palm + V((-0.047 * s, 0.006, 0.051)),
        p + V((-0.04 * s, 0.02, 0.022)),
        0.014,
    )
# Seven different white impressions leave the sheet, keeping the eighth
# position blank as requested in the field notes.
for i in range(7):
    b.bone = f"Mark.{i}"
    p = points[b.bone]
    for j in range(3):
        a = pi * (2 * j / 3 - 0.5) + i * 0.417
        d = V((0.036 * sin(a), 0, 0.052 * cos(a)))
        c = V((0.047 * sin(a + 1.423), -0.009, 0.036 * cos(a + 1.423)))
        b.tube(
            "Chalk impression",
            lambda t: p + d * (1 - t) + c * t + 0.008 * sin(4 * t + i) * Z,
            lambda t: 0.0069 * (1 - 0.47 * t),
            chalk,
            8,
        )
    bead(p, 0.009, paper)
for i in range(12):
    b.bone = f"Dust.{i}"
    p = points[b.bone]
    for j in range(4):
        d = V(tuple(rng.uniform(-0.037, 0.037) for k in range(3)))
        bead(p + d, 0.006 if j else 0.009, chalk)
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


counts = dict(Idle=102, Move=40, Attack=62, Hit=19, Victory=76, Yield=55)
launch = {}


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])
    rest = sin(p) if name == "Idle" else 0
    read = beat("Idle", 0.052, 0.293, 0.33, 0.612)
    scan = beat("Idle", 0.241, 0.467, 0.526, 0.681)
    look = beat("Idle", 0.516, 0.703, 0.847, 0.98)
    step = sin(p) if name == "Move" else 0

    def wind(a, b, c, d):
        return beat("Attack", a / 62, b / 62, c / 62, d / 62)

    study = wind(0, 10, 11, 21)
    raise_up = wind(9, 21, 23, 31)
    strike = wind(22, 29, 32, 41)
    recoil = wind(30, 37, 39, 48)
    smooth = wind(41, 51, 53, 62)
    hit = beat("Hit", 0, 0.149, 0.202, 0.581)
    save = beat("Hit", 0.166, 0.471, 0.553, 0.956)
    count = beat("Victory", 0.027, 0.233, 0.316, 0.532)
    match = beat("Victory", 0.223, 0.448, 0.526, 0.824)
    salute = beat("Victory", 0.586, 0.913)
    shock = beat("Yield", 0.023, 0.194, 0.273, 0.589)
    stoop = beat("Yield", 0.134, 0.59)
    grieve = beat("Yield", 0.419, 0.917)
    shift = V(
        (
            0.043 * step
            - 0.024 * read
            + 0.019 * scan
            - 0.033 * study
            + 0.096 * raise_up
            - 0.082 * strike
            - 0.036 * recoil
            + 0.054 * smooth
            + 0.081 * hit
            - 0.043 * count
            + 0.074 * match
            - 0.048 * salute
            - 0.097 * stoop,
            0.039 * read
            - 0.029 * study
            + 0.069 * raise_up
            - 0.181 * strike
            + 0.03 * recoil
            + 0.067 * hit
            + 0.042 * match
            - 0.034 * salute
            + 0.084 * shock
            - 0.108 * grieve,
            0.007 * rest
            - 0.032 * step**2
            - 0.036 * read
            - 0.067 * study
            - 0.034 * raise_up
            - 0.153 * strike
            - 0.034 * recoil
            - 0.042 * smooth
            - 0.091 * hit
            - 0.033 * save
            - 0.062 * count
            - 0.044 * match
            - 0.241 * stoop,
        )
    )
    key("Root", Q(), shift)
    lean = (
        0.024 * rest
        + 0.192 * read
        + 0.089 * scan
        - 0.079 * look
        + 0.062 * step**2
        + 0.261 * study
        - 0.184 * raise_up
        + 0.339 * strike
        - 0.067 * recoil
        + 0.113 * smooth
        - 0.218 * hit
        + 0.213 * save
        + 0.231 * count
        - 0.116 * match
        - 0.087 * salute
        - 0.176 * shock
        + 0.278 * stoop
        + 0.191 * grieve
    )
    twist = (
        0.109 * read
        - 0.21 * scan
        + 0.139 * look
        + 0.131 * step
        + 0.184 * study
        + 0.387 * raise_up
        - 0.312 * strike
        + 0.102 * recoil
        + 0.133 * smooth
        - 0.261 * hit
        + 0.189 * save
        - 0.224 * count
        + 0.306 * match
        - 0.196 * salute
        + 0.244 * shock
        - 0.167 * grieve
    )
    spine = (
        Q(X, lean)
        @ Q(Z, twist)
        @ Q(
            Y,
            0.047 * step
            + 0.068 * read
            + 0.041 * study
            + 0.118 * raise_up
            - 0.131 * strike
            + 0.084 * recoil
            + 0.146 * hit
            - 0.093 * save
            - 0.11 * count
            + 0.157 * match
            + 0.161 * stoop,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.352 * read
            - 0.092 * scan
            + 0.199 * look
            - 0.123 * step
            - 0.323 * study
            - 0.434 * raise_up
            + 0.119 * strike
            - 0.328 * recoil
            + 0.094 * smooth
            + 0.166 * hit
            - 0.321 * save
            - 0.383 * count
            + 0.164 * match
            - 0.078 * salute
            + 0.278 * shock
            - 0.225 * grieve,
        )
        @ Q(
            X,
            0.024 * rest
            + 0.287 * read
            + 0.143 * scan
            - 0.118 * look
            + 0.052 * step
            + 0.392 * study
            - 0.091 * raise_up
            + 0.132 * strike
            + 0.106 * recoil
            + 0.261 * smooth
            - 0.236 * hit
            + 0.273 * save
            + 0.348 * count
            - 0.147 * match
            + 0.128 * salute
            - 0.073 * shock
            + 0.292 * stoop
            + 0.243 * grieve,
        )
        @ Q(
            Y,
            -0.117 * read
            + 0.094 * look
            + 0.125 * study
            - 0.132 * raise_up
            + 0.116 * strike
            + 0.042 * recoil
            + 0.149 * hit
            + 0.126 * count
            - 0.134 * match
            + 0.169 * grieve,
        ),
    )
    key(
        "Locks",
        Q(
            X,
            0.066 * rest
            + 0.126 * step
            + 0.147 * read
            - 0.156 * raise_up
            + 0.251 * strike
            - 0.159 * recoil
            - 0.216 * hit
            + 0.148 * count
            + 0.209 * grieve,
        ),
    )
    key(
        "Braid",
        Q(
            Y,
            -0.039 * rest
            - 0.091 * step
            + 0.106 * raise_up
            - 0.112 * strike
            + 0.146 * hit
            - 0.097 * salute
            - 0.113 * grieve,
        ),
    )
    key(
        "Plait",
        Q(
            X,
            0.163
            - 0.271 * read
            - 0.301 * study
            + 0.114 * raise_up
            - 0.221 * strike
            + 0.117 * recoil
            + 0.338 * hit
            - 0.431 * save
            - 0.354 * count
            + 0.186 * match
            - 0.599 * grieve,
        )
        @ Q(
            Y,
            0.176 * step
            + 0.236 * raise_up
            - 0.226 * strike
            + 0.163 * recoil
            - 0.177 * hit
            + 0.139 * salute
            - 0.22 * stoop,
        ),
    )
    key(
        "Satchel",
        Q(
            X,
            0.211 * step
            + 0.102 * read
            + 0.119 * study
            - 0.168 * raise_up
            + 0.263 * strike
            - 0.151 * recoil
            + 0.147 * hit
            - 0.074 * count
            + 0.169 * match
            - 0.298 * stoop,
        ),
    )
    key(
        "Seal",
        Q(
            Y,
            0.134 * step
            - 0.132 * raise_up
            + 0.216 * strike
            - 0.169 * recoil
            + 0.173 * hit
            + 0.152 * match
            - 0.173 * stoop,
        ),
    )
    key(
        "Mantle",
        Q(
            X,
            0.017 * rest
            + 0.081 * step**2
            - 0.048 * read
            + 0.079 * raise_up
            + 0.123 * strike
            + 0.079 * recoil
            + 0.105 * hit
            + 0.059 * count
            + 0.064 * grieve,
        ),
    )
    key(
        "Scrolls",
        Q(
            Y,
            0.013 * step
            + 0.036 * strike
            - 0.024 * recoil
            + 0.034 * hit
            + 0.011 * match,
        ),
    )
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.138 * step)
            + Z * (0.094 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.147 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.176 * step
                + 0.053 * read
                - 0.167 * strike
                + 0.077 * hit
                - 0.171 * stoop,
            )
            @ Q(
                Y, -s * (0.061 * study + 0.096 * strike + 0.093 * match + 0.167 * stoop)
            ),
            Z * max(0, -shift.z - 0.011),
        )
    center = origin + V(
        (
            0.017 * rest + 0.052 * step,
            0.023 * rest - 0.046 * step**2,
            0.018 * rest + 0.044 * step**2,
        )
    )
    for w, goal in [
        (read, (-0.088, -0.371, 1.263)),
        (scan, (0.084, -0.432, 1.303)),
        (look, (-0.148, -0.47, 1.153)),
        (study, (0.017, -0.387, 1.114)),
        (raise_up, (0.117, -0.364, 1.571)),
        (strike, (-0.036, -0.773, 1.141)),
        (recoil, (-0.089, -0.527, 1.319)),
        (smooth, (0.023, -0.483, 1.118)),
        (hit, (-0.178, -0.425, 1.363)),
        (save, (-0.019, -0.272, 1.223)),
        (count, (-0.082, -0.429, 1.177)),
        (match, (0.211, -0.407, 1.515)),
        (salute, (-0.017, -0.256, 1.318)),
        (shock, (0.126, -0.416, 1.347)),
        (stoop, (-0.161, -0.568, 0.807)),
        (grieve, (-0.018, -0.626, 0.934)),
    ]:
        center = center.lerp(V(goal), w)
    q = (
        Q(
            Z,
            0.053 * rest
            - 0.177 * step
            + 0.223 * read
            - 0.279 * scan
            + 0.216 * look
            - 0.124 * study
            + 0.203 * raise_up
            - 0.196 * strike
            + 0.141 * recoil
            + 0.089 * smooth
            + 0.327 * hit
            - 0.192 * save
            + 0.173 * count
            - 0.273 * match
            - 0.106 * salute
            + 0.211 * shock
            - 0.114 * stoop,
        )
        @ Q(
            X,
            0.071 * step
            + 0.364 * read
            + 0.09 * scan
            + 0.413 * study
            - 0.234 * raise_up
            - 0.217 * strike
            + 0.226 * recoil
            + 0.348 * smooth
            - 0.216 * hit
            + 0.127 * save
            + 0.371 * count
            - 0.139 * match
            + 0.134 * salute
            - 0.142 * shock
            + 0.551 * stoop
            - 0.121 * grieve,
        )
        @ Q(
            Y,
            0.053 * rest
            - 0.183 * step
            - 0.131 * read
            + 0.149 * look
            + 0.158 * study
            - 0.231 * raise_up
            + 0.139 * strike
            - 0.094 * recoil
            - 0.297 * hit
            + 0.164 * save
            + 0.146 * count
            - 0.211 * match
            - 0.119 * salute
            + 0.281 * shock
            - 0.276 * stoop,
        )
    )
    for _ in range(7):
        for s in (-1, 1):
            k = f".{s}"
            a, c, h = [points[n + k] for n in ("Arm", "Forearm", "Hand")]
            shoulder = points["Spine"] + shift + spine @ (a - points["Spine"])
            delta = center + q @ (h - origin) - shoulder
            limit = (c - a).length + (h - c).length - 0.008
            if delta.length > limit:
                center -= delta.normalized() * (delta.length - limit)
    for s in (-1, 1):
        k = f".{s}"
        target = center + q @ (points["Hand" + k] - origin)
        local = points["Spine"] + spine.inverted() @ (target - points["Spine"] - shift)
        reach(
            key,
            ["Arm" + k, "Forearm" + k, "Hand" + k],
            local,
            V((s * 0.751, 0.097, -1)),
            spine.inverted() @ q,
        )
    key("Rubbing")
    key(
        "Crumple",
        Q(
            X,
            0.103 * rest
            - 0.231 * step
            + 0.174 * read
            - 0.154 * look
            + 0.239 * study
            - 0.317 * raise_up
            + 0.496 * strike
            - 0.432 * recoil
            + 0.241 * smooth
            - 0.281 * hit
            + 0.137 * save
            + 0.192 * count
            - 0.294 * match
            + 0.157 * salute
            + 0.169 * shock
            - 0.376 * stoop
            + 0.414 * grieve,
        ),
    )
    # The print lifts from the front of the sheet while it still carries
    # momentum and fans out as she draws it back. No eighth inscription.
    for i in range(19):
        dust = i >= 7
        k = f"Dust.{i-7}" if dust else f"Mark.{i}"
        start = 27 + i % 4 if not dust else 29 + i % 5
        end = start + 19
        if name == "Attack" and frame == start:
            launch[i] = center + q @ (
                sheet(0.19 + 0.103 * (i % 7), 0.559 + 0.083 * sin(4 * i))
                - origin
                - 0.014 * Y
            )
        u = min(1, max(0, (frame - start) / 10))
        late = max(0, frame - start - 10)
        target = V((0, -1.68, 1.13))
        if i:
            target += V((0.286 * cos(i * 2.47), 0.087 * sin(i), 0.252 * sin(i * 2.47)))
        pos = launch.get(i, center).lerp(target, u) + V(
            (
                0.154 * sin(pi * u) * cos(i),
                -0.068 * late,
                0.139 * sin(pi * u) - 0.005 * late**2,
            )
        )
        active = wind(start - 1, start, end, end + 3)
        visible = wind(start, start + 3, end - 7, end)
        if dust:
            pos += V((0.137 * cos(i) * u, 0, 0.159 * sin(4 * i) * u))
        angle = active * (i * 0.271 + 0.654 * u + 0.068 * late)
        key(
            k,
            Q(Y, angle) @ Q(X, 0.38 * sin(7 * u) * active),
            active * (pos - points[k] - shift),
        )
        ctrl = rig.pose.bones[k]
        ctrl.scale = V((1, 1, 1)) * max(0.0001, visible * (0.347 + u * 0.926))
        ctrl.keyframe_insert("scale", frame=frame)


bake(rig, counts.values(), pose)
