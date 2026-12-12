"""Runa Folden, candle-end gatherer at the Hollow Abbey. Reopen her studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Runa Folden"]
# The studio scan fused the tray and sleeves into the draped chest.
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


pivot = V((0, -0.123, 1.503))
joint("Root", (0, 0, 0.881))
joint("Spine", (0, 0, 0.904), "Root")
joint("Head", (0, -0.074, 1.411), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.107, 0.011, 0.881), "Root")
    joint("Shin" + k, (s * 0.134, -0.089 + 0.062 * s, 0.485), "Thigh" + k)
    joint("Foot" + k, (s * 0.131, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 0.973), "Root")
    joint("Arm" + k, (s * 0.166, -0.036, 1.274), "Spine")
    joint(
        "Forearm" + k,
        (-0.314, -0.176, 1.036) if s < 0 else (0.307, -0.152, 1.041),
        "Arm" + k,
    )
    joint(
        "Hand" + k,
        (-0.273, -0.449, 1.024) if s < 0 else (0.273, -0.449, 1.024),
        "Forearm" + k,
    )
joint("Tray", (0, -0.449, 1.024), "Hand.1")
joint("Taper", (-0.073, -0.411, 1.108), "Tray")
joint("Satchel", (-0.162, 0.13, 0.966), "Root")
joint("Clapper", (-0.262, -0.119, 0.752), "Satchel")
joint("Mantle", (0, 0.116, 1.298), "Spine")
joint("Pin", (0, -0.211, 1.189), "Spine")
joint("Cowl", (0, 0.074, 1.416), "Head")
joint("Locks", (-0.063, -0.147, 1.552), "Head")
turn = Q(Z, 0.233) @ Q(X, -0.186) @ Q(Y, -0.064)
for i in range(14):
    joint(f"Wax.{i}", (0, 0, 1.028), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(491)
front = paint("Vigil", folder / "march-concepts/runa_folden.webp")
back = paint("Embers", folder / "march-back-paintings/runa_folden-rear.webp")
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
    [(0.795, 0.155, 0.112, 0), (0.942, 0.191, 0.138, 0), (0.982, 0.161, 0.125, 0)],
    back,
    lambda u, v: (270 + 25 * sin(tau * u), 329 - 55 * v),
)

# Laced leather boots beneath the skirt.
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Foot" + k
    p = V((0.131 * s, 0.067 * s, 0))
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
        lambda u, v: (309 + s * 61 + 17 * sin(tau * u), 601 - v * 47),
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

linen = material("Flax", (0.363, 0.257, 0.161))
cord = material("Hemp", (0.171, 0.086, 0.037))
honey = material("Honey wax", (0.576, 0.304, 0.089))
wax = material("Ivory wax", (0.762, 0.568, 0.343))
cream = material("Pale tallow", (0.821, 0.705, 0.512))
clove = material("Clove", (0.039, 0.022, 0.019))
wool = material("Vigil wool", (0.063, 0.036, 0.031))
for m in (honey, wax, cream):
    m.roughness = 0.47


def spot(p, r, mat):
    globe("Bead", p, (r, r, r * 1.14), mat, 8)


def drip(p, h, r, mat):
    def tail(t):
        return p + V((0.002 * sin(5 * t), 0.001 * sin(t * 9), -h * t))

    b.tube("Set wax", tail, lambda t: r * (0.197 + 0.733 * (1 - t) ** 3), mat, 10)
    spot(tail(1), r * 0.437, mat)


def fleck(p, r, mat):
    globe("Spilt wax", p, (r, r * 0.91, r * 0.86), mat, 9)
    for j in range(4):
        a = j * 1.547
        spot(
            p + V((r * sin(a), -r * cos(a), r * 0.379 * cos(2 * a))),
            r * (0.431 + 0.233 * sin(j)),
            mat,
        )


# Each layer is shorter than the one below it, exposing a russet sash
# and the undyed petticoat where the overdress falls away.
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Apron" + k
    for j in range(4):

        def layer(u, v):
            a = s * (
                (u if s > 0 else 1 - u) * [3.254, 2.966, 2.948, 2.511][j]
                + [-0.058, 0.026, 0.295, 0.558][j]
            )
            w = (
                0.17
                + 0.169 * v
                + 0.019 * j
                + 0.014 * cos(a * 16 + 4 * v + j)
                + 0.008 * sin(a * 29 - 6 * v)
            )
            z = (
                0.991
                - (0.832 - 0.118 * j) * v
                + v
                * v
                * (
                    0.014 * sin(14 * a)
                    + 0.013 * cos(23 * a)
                    + 0.009 * sin(68 * a)
                    + 0.033 * cos(3 * a + j) * j * 0.46
                )
            )
            return V((w * sin(a), -0.811 * w * cos(a) + 0.048 * v + 0.041 * v * s, z))

        def dye(u, v):
            a = tau * u
            return [
                (297 + 16 * cos(a), 492 + 46 * v),
                (210 + 9 * sin(a), 397 + 84 * v),
                (279 + 37 * sin(a), 277 + 124 * v),
                (274 + 18 * cos(a), 246 + 92 * v),
            ][j]

        obj = cloth(
            ["Petticoat", "Russet", "Widow wool", "Overdress"][j],
            layer,
            49,
            19,
            back if j != 1 else front,
            dye,
        )
        root = obj.vertex_groups.new(name="Root")
        for vert in obj.data.vertices:
            w = min(1, max(0, (vert.co.z - 0.596) * 2.648))
            root.add([vert.index], w, "REPLACE")
            obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
        b.tube(
            "Warp",
            lambda t: layer(t, 0.997),
            lambda t: 0.0028,
            [hemp, rust, wool, umber][j],
            54,
        )
        for i in range(24):
            p = layer((i + 0.361) / 24, 1)
            h = rng.uniform(0.013, 0.046)
            b.tube(
                "Unravelling",
                lambda t: p + V((0.004 * sin(t * 7), 0.004 * t, -t * h)),
                lambda t: 0.0027 * (1 - 0.937 * t),
                [hemp, rust, clove, umber][j],
                6,
            )
b.bone = "Spine"
profile(
    "Neck",
    V(),
    [
        (1.268, 0.097, 0.084, -0.046),
        (1.351, 0.063, 0.065, -0.061),
        (1.454, 0.061, 0.068, -0.092),
        (1.488, 0.069, 0.072, -0.094),
    ],
    front,
    lambda u, v: (349 + 4 * sin(6 * u), 103 - 19 * v),
)
profile(
    "Dress",
    V(),
    [
        (0.894, 0.163, 0.143, 0),
        (0.972, 0.168, 0.139, 0),
        (1.078, 0.19, 0.151, -0.016),
        (1.161, 0.21, 0.17, -0.027),
        (1.254, 0.196, 0.143, -0.029),
        (1.302, 0.167, 0.127, -0.026),
        (1.362, 0.094, 0.093, -0.059),
    ],
    back,
    lambda u, v: (313 + 25 * sin(tau * u), 225 - 51 * v),
    39,
)
# Cut two overlapping capes from the star-embroidered reverse. Keep
# the individual wax rosettes proud of the wool and the forearms clear.
for j in range(2):

    def cape(u, v):
        a = tau * u + 0.462 * j
        w = 0.116 + 0.211 * max(0, v) ** 0.711 + 0.031 * j + 0.008 * cos(14 * a + 5 * v)
        radius = 0.112 + 0.144 * v + 0.023 * j + 0.008 * sin(17 * a - 2 * v)
        height = (
            0.158
            + 0.152 * max(0, -cos(a))
            + 0.071 * (1 - j)
            + 0.034 * cos(a * 3 + j)
            + 0.014 * sin(13 * a) * v
        )
        return V(
            (
                w * sin(a),
                -radius * cos(a) - 0.05 + 0.041 * v,
                1.357 - v * height + 0.017 * j + 0.007 * sin(67 * a) * v * v,
            )
        )

    cloth(
        "Draped wool",
        cape,
        79,
        23,
        back,
        lambda u, v: (309 + 48 * sin(tau * u), 116 + 71 * v),
    )
    b.tube("Blanket stitch", lambda t: cape(t, 1), lambda t: 0.0043, umber, 112)
    for i in range(42):
        p = cape(i / 42, 1)
        line(p, p - Z * rng.uniform(0.007, 0.033), 0.0018, hemp if i % 5 == 0 else wool)
    if j:
        for i in range(13):
            u = i / 13
            v = 0.744 + 0.145 * cos(i * 7)
            p = cape(u, v)
            ang = tau * u + 0.462
            tangent = V((cos(ang), sin(ang), 0))
            normal = V((sin(ang), -cos(ang), 0.48)).normalized()
            p += normal * 0.008
            for n in range(4):
                a = n * pi / 2
                spoke = tangent * sin(a) + normal.cross(tangent) * cos(a)
                b.tube(
                    "Embroidered star",
                    lambda t: p + spoke * 0.032 * t,
                    lambda t: 0.005 * (1 - 0.849 * t),
                    hemp if i % 2 else linen,
                    6,
                )
            spot(p, 0.008, wax)
        for i in range(23):
            u, v = rng.random(), rng.uniform(0.237, 1)
            a = tau * u + 0.462
            p = cape(u, v) + V((0.004 * sin(a), -0.004 * cos(a), 0.005))
            spot(p, rng.uniform(0.003, 0.009), wax if i % 3 else honey)
        for u in (0.029, 0.793, 0.841):
            p = cape(u, 1)
            fleck(p, 0.014, wax)
            drip(p, 0.079, 0.012, cream)
# The rear folds lift behind her; a small brooch pins the lappets in front.
b.bone = "Mantle"


def point(u, v):
    a = (u - 0.5) * 2.169
    w = 0.13 + 0.199 * v
    return V(
        (
            w * sin(a),
            w * 0.863 * cos(a) - 0.017,
            1.342 - v * (0.179 + 0.141 * cos(a) ** 5) + 0.016 * sin(a * 14 + 3 * v),
        )
    )


cloth("Mantle point", point, 37, 16, back, lambda u, v: (271 + 72 * u, 117 + 72 * v))
b.tube("Edge", lambda t: point(t, 1), lambda t: 0.0038, hemp, 52)
b.bone = "Spine"
for j in range(3):

    def cowl(t):
        a = tau * t
        w = 0.118 + 0.026 * j + 0.008 * sin(7 * a)
        return V(
            (
                w * sin(a),
                -0.053 - w * cos(a),
                1.393 - 0.038 * j - 0.073 * cos(a) ** 2 + 0.018 * cos(4 * a - j),
            )
        )

    b.tube(
        "Shoulder cowl",
        cowl,
        lambda t: 0.026 + 0.009 * cos(t * 32 + j),
        clove if j == 1 else wool,
        61,
    )
    if j > 0:
        b.tube("Darning", lambda t: cowl(t) + Z * 0.026, lambda t: 0.0028, umber, 67)
b.bone = "Pin"
p = points[b.bone] - 0.04 * Y
band("Mourning pin", p, 0.027, 0.031, 0.0045, brass, Q(X, pi / 2))
spot(p, 0.014, hemp)
for i in range(7):
    a = tau * i / 7
    spot(p + V((0.019 * sin(a), 0, 0.019 * cos(a))), 0.005, brass)
for s in (-1, 1):
    b.tube(
        "Tie",
        lambda t: p + V((0.027 * s * sin(3 * t), 0.009 * t, -0.105 * t)),
        lambda t: 0.004,
        hemp,
        18,
    )
b.bone = "Root"
for i in range(4):
    b.tube(
        "Girdle",
        lambda t: V(
            (
                (0.209 + 0.006 * cos(16 * tau * t + i)) * sin(tau * t),
                -0.176 * cos(tau * t) - 0.01,
                0.963 + 0.017 * i + 0.014 * cos(4 * pi * t + i),
            )
        ),
        lambda t: 0.012,
        umber if i % 2 else leather,
        77,
    )
# Folded sleeves and separate worn flax cuffs.
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Arm" + k
    a = points[b.bone]
    c = points["Forearm" + k]
    q = Z.rotation_difference((c - a).normalized())

    def sleeve(u, v):
        angle = tau * u
        r = (
            0.072
            + 0.025 * sin(pi * v)
            + 0.009 * cos(6 * angle - v * 8)
            + 0.009 * sin(12 * angle + v * 13)
        ) * min(1, v * 7, (1 - v) * 8)
        return a.lerp(c, v * 1.414 - 0.203) + q @ V(
            (r * sin(angle), -r * cos(angle), 0.012 * cos(6 * angle) * v)
        )

    cloth(
        "Sleeve",
        sleeve,
        38,
        26,
        front,
        lambda u, v: (246 + 9 * sin(7 * u), 188 + 24 * v),
    )
    globe("Elbow", c, (0.072, 0.073, 0.072), leather)
    globe("Shoulder", a, (0.073, 0.074, 0.071), wool)
    b.bone = "Forearm" + k
    wrist = points["Hand" + k]
    q = Z.rotation_difference((wrist - c).normalized())
    l = (wrist - c).length
    profile(
        "Forearm",
        c,
        [
            (-0.058, 0.05, 0.052, 0),
            (0.058, 0.053, 0.056, 0),
            (0.138, 0.051, 0.049, 0),
            (l - 0.068, 0.034, 0.031, 0),
            (l, 0.031, 0.032, 0),
            (l + 0.03, 0.03, 0.029, 0),
        ],
        front,
        lambda u, v: (275 + 5 * sin(6 * u) + 16 * v, 219 + 13 * v),
        turn=q,
    )

    def cuff(u, v):
        a = u * tau
        r = (
            0.071
            + 0.022 * sin(v * pi)
            + 0.009 * cos(9 * a + 4 * v)
            + 0.007 * sin(6 * a - 13 * v)
        )
        return c + q @ V(
            (r * sin(a), -r * cos(a), -0.052 + 0.195 * v + 0.021 * sin(4 * a + v))
        )

    cloth(
        "Tattered cuff",
        cuff,
        39,
        22,
        front,
        lambda u, v: (240 + 11 * cos(6 * u), 192 + 36 * v),
    )
    for edge in (0, 1):
        cloth(
            "Inner cuff",
            lambda u, v: cuff(u, edge).lerp(c + q @ Z * (0.113 * edge), v),
            39,
            4,
            front,
            lambda u, v: (243 + 9 * v, 207 + 15 * u),
        )
    b.tube("Turned linen", lambda t: cuff(t, 0.983), lambda t: 0.008, hemp, 52)
    for j in range(2):
        band(
            "Bracelet",
            wrist - q @ Z * (0.034 + 0.015 * j),
            0.037,
            0.036,
            0.0037,
            brass if j else umber,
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
        (folder / "march-source-final/runa_folden/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 2.145
    return local(d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Gatherer")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Runa", mesh)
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
    return (a.x * 627 * (1 - v) + (352 + 6 * u) * v, a.y * 627 * (1 - v) + 41 * v)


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
    lambda u, v: (352 + 4 * sin(6 * u), 72 - 14 * v),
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
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (352 + 4 * sin(4 * u), 63 + 5 * v)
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
b.eyes(mesh, gaze=0.556, opening=0.00431)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.264, 0.197, 0.161, 1)
chestnut = material("Chestnut", (0.084, 0.058, 0.039))
copper = material("Copper", (0.159, 0.126, 0.094))
for s in (-1, 1):
    a, brow, c = [vs[i] for i in ((55, 52, 46) if s < 0 else (285, 282, 276))]

    def arch(t):
        return (
            (1 - t) ** 2 * a
            + 2 * t * (1 - t) * brow
            + t * t * c
            + turn @ V((0, -0.002 - 0.006 * sin(pi * t), 0.002 * sin(pi * t)))
        )

    b.tube("Brow", arch, lambda t: 0.001 + 0.0018 * sin(pi * t), chestnut, 22)
    for i in range(19):
        p = arch(i / 19)
        line(
            p,
            p + turn @ V((0.003 * s, -0.001, 0.0036)),
            0.00073,
            copper if i % 8 == 0 else chestnut,
        )
    # Lateral creases narrow to a hairline at the end of each fold.
    corner = vs[33 if s < 0 else 263]
    for j in range(3):

        def wrinkle(t):
            return corner + turn @ V(
                (
                    s * (0.002 + 0.023 * t),
                    -0.002 + 0.012 * t * t,
                    (j - 2) * 0.006 * t - 0.004,
                )
            )

        b.tube("Eye crease", wrinkle, lambda t: 0.00071 * sin(pi * t), umber, 11)
    a, c = [vs[i] for i in ((133, 33) if s < 0 else (362, 263))]
    for j in range(2):

        def orbit(t):
            return a.lerp(c, t) + turn @ V(
                (
                    0,
                    -0.003 - 0.005 * sin(pi * t),
                    -0.004 - (0.006 + 0.003 * j) * sin(pi * t),
                )
            )

        b.tube(
            "Lower lid", orbit, lambda t: 0.00087 * sin(pi * t), lip if j else flesh, 17
        )
    for j in range(3):

        def cheek(t):
            return vs[2].lerp(vs[61 if s < 0 else 291], t) + turn @ V(
                (
                    s * (0.017 + 0.003 * j + 0.006 * sin(pi * t)),
                    0.012 + 0.005 * j,
                    0.005 - 0.019 * t,
                )
            )

        b.tube(
            "Cheek fold",
            cheek,
            lambda t: 0.00137 * sin(pi * t),
            umber if j == 1 else flesh,
            14,
        )
# Ash-grey hair and a few longer curls lit at the edges of the opening.
pewter = material("Ash grey", (0.217, 0.181, 0.144))
silver = material("Silver", (0.387, 0.338, 0.294))
for s in (-1, 1):
    globe(
        "Grey hair",
        local(0.074 * s, -0.038, 0.039),
        (0.029, 0.046, 0.064),
        pewter,
        17,
        turn,
    )
    for i in range(17):
        h = rng.uniform(0.117, 0.193)

        def curl(t):
            return local(
                0.011 + s * (0.079 * sin(1.719 * t) + 0.012 * sin(i * 0.558 + t * 11)),
                -0.104 + 0.063 * t + 0.014 * cos(11 * t + i * 0.27),
                0.093 - h * t * t + 0.007 * sin(13 * t + i),
            )

        b.tube(
            "Temple",
            curl,
            lambda t: 0.0034 * (1 - t * t) + 0.00034,
            silver if i % 6 == 0 else pewter if i % 2 else copper,
            23,
        )
b.bone = "Locks"
for i in range(17):
    s = 1 if i % 3 else -1
    h = rng.uniform(0.112, 0.24)

    def wisp(t):
        return local(
            0.007 + s * (0.142 * t + 0.017 * sin(11 * t + i * 0.59)),
            -0.111 + 0.029 * t + 0.014 * sin(16 * t + i),
            0.091 - h * t * t + 0.018 * cos(12 * t + i * 0.377),
        )

    b.tube(
        "Stray",
        wisp,
        lambda t: 0.00112 * (1 - t**2) + 0.00021,
        silver if i % 5 else pewter,
        25,
    )
# The hood follows the tilted head. A cloth-wrapped seam frames her
# cheeks, with irregular beads and runnels descending from the crown.
b.bone = "Head"


def hood(u, v):
    a = tau * u
    w = (
        0.112
        + 0.045 * sin(pi * v)
        + 0.008 * sin(5 * a + 9 * v)
        + 0.003 * cos(13 * a + 6 * v)
    )
    taper = 1 - v**5
    height = (
        0.127 + 0.033 * sin(pi * v) + 0.005 * sin(7 * a - v * 7) + 0.009 * cos(3 * a)
    )
    start = -0.086 - 0.043 * cos(a) ** 3 + 0.011 * cos(6 * a)
    return local(
        w * sin(a) * taper - 0.027 * v,
        start * (1 - v) + 0.231 * v,
        height * cos(a) * taper - 0.01 - 0.078 * v + 0.019 * cos(2 * a) * taper,
    )


cloth(
    "Hollow hood",
    hood,
    85,
    39,
    back,
    lambda u, v: (312 + 31 * sin(tau * u), 24 + 61 * v),
)
for j in range(2):
    b.tube(
        "Hood piping",
        lambda t: hood(t, 0.012 + 0.028 * j),
        lambda t: 0.006 if not j else 0.004,
        wool if j else hemp,
        87,
    )
for i in range(27):
    u, v = rng.uniform(-0.307, 0.337), rng.uniform(0.024, 0.772)
    p = hood(u, v)
    if i % 4 == 0:
        fleck(p, 0.009, wax)
        drip(p, 0.041, 0.0067, cream)
    else:
        spot(p, rng.uniform(0.003, 0.007), wax if i % 3 else honey)
for u in (0.153, 0.838, 0.055, 0.741):
    p = hood(u, 0.012)
    fleck(p, 0.008, wax)
    drip(p, 0.038 + 0.033 * cos(u * 23), 0.007, cream)
b.bone = "Cowl"
for j in range(3):

    def fold(t):
        a = (t - 0.5) * 3.927
        r = 0.128 + 0.021 * j + 0.011 * cos(7 * a + j)
        return pivot + V(
            (
                r * sin(a) - 0.018,
                0.054 + r * cos(a),
                -0.083 - 0.022 * j + 0.019 * sin(4 * a + j),
            )
        )

    b.tube(
        "Rear hood fold",
        fold,
        lambda t: 0.028 + 0.009 * cos(t * 33 + j),
        wool if j != 1 else clove,
        39,
    )


# Candles share the same wax recipe, but each rim melts to a different
# height around a singed, crooked wick.
def candle(p, h, r, col, q=Q()):
    def stump(u, v):
        t = tau * u
        d = r * (1 + 0.05 * sin(5 * t + 2 * v))
        k = h * v + (0.0037 * cos(5 * t) + 0.002 * sin(3 * t)) * v
        return p + q @ V((d * sin(t), -d * cos(t), k))

    b.grid("Beeswax", stump, 13, 4, col)
    b.grid(
        "Melted cup",
        lambda u, v: stump(u, 1).lerp(p + q @ Z * (h - 0.005), v),
        13,
        2,
        col,
    )
    b.grid("Foot", lambda u, v: stump(u, 0).lerp(p, v), 13, 1, col)
    line(p + q @ Z * (h - 0.006), p + q @ V((0.003, -0.002, h + 0.009)), 0.0017, ink)
    drip(stump(rng.random(), 1), min(h * 0.414, 0.022), 0.0038, col)


# Full sack of salvaged ends. Small bells pivot at its cinched shoulder.
b.bone = "Satchel"
p = V((-0.316, 0.074, 0.603))


def sack(u, v):
    a = tau * u
    w = 0.091 + 0.047 * sin(pi * v) - 0.026 * v + 0.01 * cos(11 * a + 5 * v)
    return p + V(
        (w * sin(a), -0.88 * w * cos(a), -0.107 + 0.251 * v + 0.013 * cos(7 * a) * v)
    )


cloth(
    "Linen sack", sack, 39, 21, back, lambda u, v: (342 + 22 * sin(6 * u), 367 - 54 * v)
)
b.tube("Drawstring", lambda t: sack(t, 1), lambda t: 0.0071, hemp, 43)
globe("Bottom", p - Z * 0.094, (0.096, 0.084, 0.034), hemp, 16)
for s in (-1, 1):
    b.tube(
        "Strap",
        lambda t: sack(0.251 + s * 0.212, 1).lerp(points["Satchel"], t)
        + V((-0.051 * sin(pi * t), 0.037 * sin(pi * t), 0)),
        lambda t: 0.014,
        umber,
        21,
    )
for j in range(7):
    a = j * 2.399
    candle(
        p + V((0.047 * sin(a), 0.046 * cos(a), 0.083)),
        0.119 + 0.032 * sin(5 * j),
        0.017,
        [wax, honey, cream][j % 3],
        Q(Y, 0.314 * cos(a)),
    )
b.bone = "Clapper"
p = points[b.bone]
line(sack(0.501, 0.93), p, 0.008, umber)
for s in (-1, 1):
    end = p + V((0.021 * s, -0.046, -0.055 - 0.022 * s))
    line(p, end, 0.0047, hemp)
    spin(
        "Bell",
        end,
        [
            (-0.057, 0.029),
            (-0.051, 0.027),
            (-0.026, 0.018),
            (-0.006, 0.014),
            (0.002, 0.004),
        ],
        brass,
        17,
    )
    spot(end - Z * 0.054, 0.009, iron)
# Oval wicker tray with upright stakes and interleaved horizontal reeds.
b.bone = "Tray"
origin = points["Tray"]


def basket(u, v, offset=0):
    a = tau * u
    return origin + V(
        (
            (0.217 + 0.061 * v + offset) * sin(a),
            -(0.164 + 0.047 * v + offset) * cos(a),
            -0.076 + 0.101 * v,
        )
    )


for i in range(36):
    b.tube(
        "Stake",
        lambda t: basket(i / 36, t),
        lambda t: 0.0048,
        cord if i % 3 else hemp,
        7,
    )
for j in range(9):
    b.tube(
        "Weft",
        lambda t: basket(t, 0.056 + j * 0.106, 0.0049 * cos(18 * tau * t + j * pi)),
        lambda t: 0.0057,
        hemp if j % 3 else cord,
        116,
    )
for i in range(2):
    b.tube(
        "Bound rim",
        lambda t: basket(t, 1, 0.005 * sin(31 * tau * t + i * pi))
        + Z * (0.005 * cos(31 * tau * t + i * pi)),
        lambda t: 0.0071,
        cord if i else hemp,
        136,
    )
b.grid(
    "Tray bottom",
    lambda u, v: origin.lerp(basket(u, 0), v) - Z * 0.076 * (1 - v),
    58,
    6,
    leather,
)
for j in range(8):
    b.tube(
        "Coil",
        lambda t: origin.lerp(basket(t, 0), 0.111 * (j + 1))
        - Z * 0.076 * (1 - 0.111 * (j + 1)),
        lambda t: 0.008,
        umber if j % 2 else cord,
        48,
    )
for i in range(19):
    a = i * 2.399
    d = 0.042 * sqrt(i)
    p = origin + V((d * sin(a), -0.77 * d * cos(a), -0.067))
    q = Q(Z, a) @ Q(X, 0.269 + 0.735 * sin(5 * i))
    candle(
        p,
        0.104 + 0.031 * sin(i * 6.013),
        0.024 + 0.006 * cos(9 * i),
        [wax, honey, cream][i % 3],
        q,
    )
for u in (0.021, 0.081, 0.117, 0.877, 0.951, 0.57, 0.324):
    p = basket(u, 1, 0.009)
    fleck(p, 0.011, cream)
    for j in range(3):
        h = 0.055 + 0.073 * (1 + 0.903 * sin(u * 77 + j * 3))
        drip(basket(u + 0.009 * (j - 1), 1, 0.012), h, 0.009, cream if j % 2 else wax)
candle(origin + V((-0.073, 0.038, -0.068)), 0.143, 0.017, honey)
b.bone = "Taper"
p = points["Taper"]
glow = material("Candlelight", (0.923, 0.581, 0.183))
glow.use_nodes = True
bsdf = glow.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Emission Color"].default_value = (1, 0.437, 0.073, 1)
bsdf.inputs["Emission Strength"].default_value = 3.1
spin(
    "Vigil flame", p, [(0, 0.001), (0.013, 0.012), (0.032, 0.008), (0.058, 0)], glow, 16
)
# Weathered hands beneath the wicker rim with thumbs curled over the lip.
for s in (-1, 1):
    b.bone = f"Hand.{s}"
    p = points[b.bone]
    globe("Palm", p + V((s * 0.012, 0.017, -0.012)), (0.032, 0.052, 0.053), flesh, 16)
    for i in range(4):

        def finger(t):
            a = t * 2.272
            return p + V(
                (
                    s * (0.031 * cos(a) - 0.009 * t),
                    -0.078 * sin(a * 0.872),
                    0.009 - 0.019 * i - 0.009 * t,
                )
            )

        b.tube("Finger", finger, lambda t: 0.0128 - 0.0044 * t, flesh, 14)
        spot(finger(0.264), 0.013, flesh)
        spot(finger(1), 0.009, flesh)
        globe(
            "Nail",
            finger(0.88) + V((s * 0.005, -0.009, 0)),
            (0.008, 0.002, 0.006),
            lip,
            9,
        )
        line(
            finger(0.286) + V((s * 0.011, 0, 0.004)),
            finger(0.297) + V((s * 0.011, 0, -0.004)),
            0.0009,
            umber,
        )

    def thumb(t):
        return p + V(
            (s * (0.012 - 0.064 * t), 0.019 - 0.043 * t, 0.014 + 0.039 * sin(2.66 * t))
        )

    b.tube("Thumb", thumb, lambda t: 0.018 - 0.006 * t, flesh, 15)
    spot(thumb(1), 0.012, flesh)
    for i in range(3):
        b.tube(
            "Tendon",
            lambda t: p + V((0.027 * s, 0.063 * t, 0.016 - 0.014 * i - 0.013 * t)),
            lambda t: 0.0021 * sin(pi * t),
            lip,
            7,
        )
for i in range(14):
    b.bone = f"Wax.{i}"
    p = points[b.bone]
    col = [wax, honey, cream][i % 3]
    globe("Cast wax", p, (0.023, 0.039, 0.024), col, 12)
    b.tube(
        "Thread",
        lambda t: p + V((0.01 * sin(t * 7), 0.122 * t, 0.027 * t * t)),
        lambda t: 0.012 * (1 - 0.91 * t),
        col,
        11,
    )
    for j in range(2):
        spot(
            p + V((0.031 * cos(i + j), 0.078 + 0.04 * j, 0.023 * sin(i - j))),
            0.007,
            col,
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


counts = dict(Idle=106, Move=40, Attack=66, Hit=20, Victory=78, Yield=58)
release = {}


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])
    rest = sin(p) if name == "Idle" else 0
    peer = beat("Idle", 0.053, 0.228, 0.357, 0.574)
    gaze = beat("Idle", 0.465, 0.687, 0.805, 0.982)
    step = sin(p) if name == "Move" else 0

    def toss(a, b, c, d):
        return beat("Attack", a / 66, b / 66, c / 66, d / 66)

    lift = toss(0, 13, 16, 26)
    draw = toss(6, 19, 22, 31)
    crouch = toss(16, 26, 27, 34)
    thrust = toss(25, 34, 36, 47)
    catch = toss(30, 39, 42, 53)
    rock = toss(39, 48, 51, 61)
    recover = toss(49, 58, 59, 66)
    hit = beat("Hit", 0, 0.151, 0.23, 0.569)
    shield = beat("Hit", 0.134, 0.411, 0.54, 0.991)
    kindle = beat("Victory", 0.013, 0.267, 0.329, 0.519)
    bright = beat("Victory", 0.234, 0.347)
    offer = beat("Victory", 0.299, 0.56, 0.659, 0.911)
    nod = beat("Victory", 0.651, 0.799, 0.842, 0.958)
    look = beat("Victory", 0.751, 0.961)
    shock = beat("Yield", 0.014, 0.218, 0.285, 0.582)
    kneel = beat("Yield", 0.122, 0.76)
    lower = beat("Yield", 0.426, 0.914)
    shift = V(
        (
            0.026 * step
            - 0.026 * peer
            + 0.052 * lift
            + 0.046 * draw
            - 0.081 * thrust
            - 0.037 * catch
            + 0.049 * hit
            - 0.044 * kindle
            + 0.034 * offer
            - 0.078 * kneel,
            0.036 * draw
            + 0.029 * crouch
            - 0.101 * thrust
            - 0.042 * catch
            + 0.07 * hit
            - 0.034 * offer
            + 0.048 * shock
            - 0.051 * lower,
            0.003 * rest
            - 0.042 * step**2
            - 0.024 * peer
            - 0.023 * lift
            - 0.065 * draw
            - 0.093 * crouch
            - 0.056 * thrust
            - 0.047 * catch
            - 0.024 * rock
            - 0.039 * hit
            - 0.074 * shield
            - 0.046 * kindle
            - 0.026 * nod
            - 0.172 * kneel,
        )
    )
    key("Root", Q(), shift)
    lean = (
        0.026 * rest
        + 0.094 * peer
        - 0.087 * gaze
        + 0.046 * step**2
        - 0.116 * lift
        - 0.102 * draw
        + 0.239 * crouch
        + 0.176 * thrust
        + 0.103 * catch
        - 0.081 * rock
        + 0.072 * recover
        - 0.241 * hit
        + 0.209 * shield
        + 0.187 * kindle
        - 0.077 * offer
        + 0.101 * nod
        - 0.077 * look
        - 0.151 * shock
        + 0.196 * kneel
        + 0.203 * lower
    )
    twist = (
        0.166 * peer
        - 0.211 * gaze
        - 0.13 * step
        + 0.273 * lift
        + 0.184 * draw
        - 0.116 * crouch
        - 0.178 * thrust
        - 0.296 * catch
        + 0.152 * rock
        - 0.253 * hit
        + 0.129 * shield
        - 0.184 * kindle
        + 0.223 * offer
        - 0.246 * look
        + 0.239 * shock
        - 0.181 * lower
    )
    spine = (
        Q(X, lean)
        @ Q(Z, twist)
        @ Q(
            Y,
            0.047 * step
            - 0.068 * peer
            + 0.116 * lift
            - 0.153 * thrust
            + 0.093 * rock
            - 0.158 * hit
            + 0.112 * offer
            - 0.159 * lower,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            0.172 * peer
            - 0.323 * gaze
            + 0.141 * step
            - 0.154 * lift
            - 0.391 * draw
            + 0.138 * thrust
            + 0.266 * catch
            - 0.28 * rock
            + 0.267 * hit
            - 0.156 * kindle
            - 0.247 * offer
            - 0.212 * look
            - 0.287 * shock
            + 0.179 * lower,
        )
        @ Q(
            X,
            0.036 * rest
            + 0.318 * peer
            - 0.212 * gaze
            + 0.164 * lift
            - 0.129 * draw
            + 0.174 * crouch
            - 0.241 * thrust
            + 0.146 * catch
            + 0.159 * rock
            - 0.209 * hit
            + 0.197 * shield
            + 0.283 * kindle
            - 0.207 * offer
            + 0.329 * nod
            - 0.113 * look
            + 0.361 * lower,
        )
        @ Q(
            Y,
            0.118 * gaze
            - 0.121 * lift
            + 0.141 * catch
            + 0.193 * hit
            - 0.16 * kindle
            + 0.18 * lower,
        ),
    )
    key(
        "Locks",
        Q(
            X,
            0.086 * rest
            + 0.122 * step
            - 0.128 * lift
            + 0.171 * crouch
            - 0.242 * thrust
            + 0.119 * rock
            - 0.213 * hit
            + 0.211 * nod
            + 0.186 * lower,
        ),
    )
    key(
        "Cowl",
        Q(
            Y,
            0.086 * rest
            + 0.127 * step
            - 0.112 * peer
            - 0.142 * draw
            + 0.238 * catch
            - 0.211 * hit
            + 0.133 * offer
            - 0.163 * lower,
        ),
    )
    key(
        "Pin",
        Q(
            Y,
            0.072 * rest
            + 0.151 * step
            - 0.121 * lift
            - 0.131 * draw
            + 0.196 * thrust
            - 0.148 * rock
            + 0.187 * hit
            - 0.116 * offer
            + 0.124 * lower,
        ),
    )
    key(
        "Mantle",
        Q(
            X,
            0.084 * rest
            + 0.138 * step
            - 0.112 * peer
            - 0.144 * lift
            + 0.261 * thrust
            + 0.123 * catch
            - 0.141 * rock
            + 0.209 * hit
            - 0.118 * offer
            + 0.196 * lower,
        ),
    )
    key(
        "Satchel",
        Q(
            X,
            0.142 * step
            - 0.066 * peer
            - 0.108 * lift
            + 0.137 * crouch
            - 0.211 * thrust
            + 0.152 * rock
            - 0.151 * hit
            + 0.122 * offer
            - 0.188 * kneel,
        )
        @ Q(
            Y,
            0.064 * rest + 0.164 * draw + 0.12 * catch + 0.143 * shock + 0.142 * kneel,
        ),
    )
    key(
        "Clapper",
        Q(
            Y,
            0.106 * rest
            - 0.197 * step
            + 0.197 * lift
            - 0.281 * thrust
            + 0.165 * rock
            + 0.221 * hit
            - 0.171 * kindle
            + 0.193 * nod
            + 0.142 * shock,
        ),
    )
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.106 * step)
            + Z * (0.067 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.24 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.133 * step
                + 0.079 * lift
                - 0.123 * thrust
                + 0.069 * hit
                - 0.156 * kneel,
            )
            @ Q(
                Y,
                -s * (0.079 * crouch + 0.074 * thrust + 0.053 * kindle + 0.131 * kneel),
            ),
            Z * (max(0, -shift.z - 0.005) + 0.024 * step**2),
        )
    # Evaluate the pose of a single tray. Its orientation stays referenced
    # to gravity while the two shoulder chains solve independently.
    center = origin + V(
        (
            0.016 * rest - 0.023 * step,
            -0.016 * rest - 0.012 * step**2,
            0.015 * rest + 0.026 * step**2,
        )
    )
    for w, goal in [
        (peer, (-0.043, -0.462, 1.159)),
        (gaze, (0.081, -0.457, 1.083)),
        (lift, (0.043, -0.469, 1.344)),
        (draw, (0.12, -0.409, 1.179)),
        (crouch, (0.073, -0.48, 0.879)),
        (thrust, (-0.031, -0.641, 1.196)),
        (catch, (-0.074, -0.583, 1.153)),
        (rock, (0.068, -0.441, 1.247)),
        (recover, (-0.021, -0.491, 1.065)),
        (hit, (0.061, -0.394, 1.279)),
        (shield, (-0.028, -0.474, 1.136)),
        (kindle, (-0.039, -0.464, 1.167)),
        (offer, (0.031, -0.574, 1.324)),
        (look, (-0.039, -0.428, 1.132)),
        (shock, (0.079, -0.419, 1.248)),
        (lower, (-0.046, -0.539, 0.772)),
    ]:
        center = center.lerp(V(goal), w)
    q = (
        Q(
            Z,
            0.037 * rest
            - 0.097 * step
            + 0.148 * peer
            - 0.176 * gaze
            + 0.186 * lift
            + 0.269 * draw
            - 0.145 * thrust
            - 0.193 * catch
            + 0.173 * rock
            - 0.235 * hit
            - 0.178 * kindle
            + 0.126 * offer
            + 0.156 * shock
            - 0.137 * lower,
        )
        @ Q(
            X,
            0.103
            + 0.057 * step
            - 0.086 * peer
            - 0.131 * lift
            - 0.221 * draw
            + 0.143 * crouch
            + 0.307 * thrust
            + 0.225 * catch
            - 0.217 * rock
            + 0.219 * hit
            - 0.097 * shield
            - 0.094 * kindle
            + 0.057 * offer
            + 0.161 * shock
            - 0.108 * lower,
        )
        @ Q(
            Y,
            0.031 * rest
            + 0.064 * step
            + 0.148 * draw
            - 0.127 * thrust
            + 0.13 * rock
            - 0.147 * hit
            + 0.139 * shock
            - 0.133 * lower,
        )
    )
    for _ in range(6):
        for s in (-1, 1):
            k = f".{s}"
            a, c, h = [points[n + k] for n in ("Arm", "Forearm", "Hand")]
            shoulder = points["Spine"] + shift + spine @ (a - points["Spine"])
            delta = center + q @ (h - origin) - shoulder
            limit = (c - a).length + (h - c).length - 0.009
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
            V((s * 0.777, 0.172, -1)),
            spine.inverted() @ q,
        )
    key("Tray")
    key("Taper", q.inverted() @ Q(Y, bright * 0.167 * sin(5 * p)))
    ctrl = rig.pose.bones["Taper"]
    ctrl.scale = V((1, 1 + 0.172 * sin(7 * p), 1)) * max(0.0001, bright)
    ctrl.keyframe_insert("scale", frame=frame)
    # Spots of soft wax clear the lip over four frames, then fall in arcs.
    for i in range(14):
        k = f"Wax.{i}"
        start = 30 + i % 4
        end = 48 + i % 5
        if name == "Attack" and frame == start:
            release[i] = center + q @ V((0.171 * sin(2.43 * i), -0.158, 0.058))
        u = max(0, min(1, (frame - start) / (39 - start)))
        goal = V(
            (
                0.391 * sin(i * 2.421),
                -1.7 - 0.112 * sin(i * 5.147),
                1.07 + 0.247 * sin(i * 3.624),
            )
        )
        pos = release.get(i, center).lerp(goal, u) + Z * (1.394 * u * (1 - u))
        late = max(0, frame - 39)
        pos += V(
            (
                late * 0.012 * sin(4 * i),
                -0.054 * late,
                -0.061 * late - 0.008 * late * late,
            )
        )
        pos.z = max(0.139, pos.z)
        active = toss(start - 1, start, end + 1, end + 4)
        visible = toss(start, start + 2, 43, end)
        key(
            k,
            Q(X, 0.417 * visible + 0.087 * late * active),
            active * (pos - points[k] - shift),
        )
        ctrl = rig.pose.bones[k]
        ctrl.scale = V((1, 1, 1)) * max(0.0001, visible)
        ctrl.keyframe_insert("scale", frame=frame)


bake(rig, counts.values(), pose)
