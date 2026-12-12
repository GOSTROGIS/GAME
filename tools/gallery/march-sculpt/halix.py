"""Halix, Bell of Noon. Begin with the authored production GLB.

blender -b -P halix.py -- <original.glb> <model.glb>
"""

import sys, bpy, bmesh
from pathlib import Path
from math import pi, tau, sin, cos, exp

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from measured import uv
from performance import X, Y, Z, V, Q, bake

source, target = map(Path, sys.argv[sys.argv.index("--") + 1 :])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
rig = bpy.data.objects["Deacon Halix"]
body = bpy.data.objects["plate"]
nacre = body.data.materials["Native nacre"]


# Preserve the twenty original tuning tines and their cast bronze frames.
# Bend their common suspension into a swept arc behind the scapulae.
def sweep(p):
    x, y, z = p
    side = 1 if x > 0 else -1
    span = abs(x) - 0.192
    return V(
        (
            x + side * (0.048 + 0.074 * span),
            0.107 + 2.04 * y + 0.256 * span + 0.257 * (2.32 - z),
            z,
        )
    )


m = bmesh.new()
m.from_mesh(body.data)
layer = m.verts.layers.deform.active
discard = []
for v in m.verts:
    g = body.vertex_groups[max(v[layer].keys(), key=v[layer].get)].name
    if g.startswith(("wing.", "fork.")):
        v.co = sweep(v.co)
    else:
        discard.append(v)
bmesh.ops.delete(m, geom=discard, context="VERTS")
m.to_mesh(body.data)
m.free()
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
bones["helm"].name = "Head"
for bone in bones:
    if bone.name.startswith(("wing.", "fork.")):
        bone.head = sweep(bone.head)
        bone.tail = sweep(bone.tail)


def joint(name, pos, parent=None):
    bone = bones.get(name) or bones.new(name)
    bone.head = V(pos)
    bone.tail = bone.head + 0.066 * Z
    bone.parent = bones[parent] if parent else None


joint("Root", (0, 0, 1.197))
joint("pelvis", (0, 0, 1.234), "Root")
joint("spine", (0, 0, 1.507), "pelvis")
joint("chest", (0, 0, 1.849), "spine")
joint("Head", (0, -0.012, 2.081), "chest")
sides = [(-1, ".L"), (1, ".R")]
for s, k in sides:
    joint("upper" + k, (s * 0.224, 0, 1.947), "chest")
    joint("forearm" + k, (s * 0.283, 0.046, 1.666), "upper" + k)
    joint("hand" + k, (s * 0.384, -0.098, 1.359), "forearm" + k)
    joint("fingers" + k, (s * 0.406, -0.12, 1.247), "hand" + k)
    joint("thigh" + k, (s * 0.129, 0, 1.282), "pelvis")
    joint("shin" + k, (s * 0.087, -0.061, 0.898), "thigh" + k)
    joint("foot" + k, (s * 0.056, 0.141 if s > 0 else 0.054, 0.456), "shin" + k)
    joint("collar" + k, (s * 0.098, 0, 1.993), "chest")
for i in range(3):
    joint(f"Noon.{i}", (0, -0.187, 1.713), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {bone.name: bone.head_local.copy() for bone in rig.data.bones}
b = portrait(rig)


def metal(name, rgb, factor=0.69, rough=0.333):
    mat = material(name, rgb)
    mat.metallic = factor
    mat.roughness = rough
    return mat


gold = metal("Noon gilding", (0.533, 0.288, 0.101))
bronze = metal("Deep bronze", (0.142, 0.062, 0.018))
brass = metal("Warm brass", (0.326, 0.163, 0.052))
bone = metal("Ivory edging", (0.641, 0.51, 0.346), 0.332)
iron = metal("Blackened iron", (0.035, 0.022, 0.016))
black = metal("Smoked glass", (0.009, 0.011, 0.014), 0.509, 0.179)
sun = metal("Meridian", (0.994, 0.814, 0.474))
sun.use_nodes = True
shader = sun.node_tree.nodes.get("Principled BSDF")
shader.inputs["Emission Color"].default_value = (1, 0.826, 0.531, 1)
shader.inputs["Emission Strength"].default_value = 2.3


def cloth(name, fn, n, m, mat, dye):
    obj = b.grid(name, fn, n, m, mat)
    uv(
        obj,
        lambda i: (lambda x, y: (x / 512, 1 - y / 768))(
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


def stud(p, r, axis):
    q = Z.rotation_difference(axis.normalized())
    spin(
        "Rosette",
        p,
        [
            (0, 0.82 * r),
            (0.12 * r, r),
            (0.29 * r, r),
            (0.39 * r, 0.76 * r),
            (0.61 * r, 0.71 * r),
            (0.74 * r, 0.45 * r),
            (0.77 * r, 0),
        ],
        brass,
        24,
        q,
    )
    band("Rim", p + q @ (Z * 0.267 * r), r, r, 0.067 * r, gold, q)
    globe(
        "Cabochon",
        p + q @ (Z * 0.764 * r),
        (0.296 * r, 0.296 * r, 0.249 * r),
        gold,
        14,
        q,
    )


def between(a, c, rows, texture):
    axis = c - a
    q = Z.rotation_difference(axis.normalized())
    profile(
        "Articulated ivory",
        a,
        [(t * axis.length, w, d, y) for t, w, d, y in rows],
        nacre,
        texture,
        34,
        q,
    )
    for t, w, d, y in [rows[1], rows[-2]]:
        band("Footing", a + axis * t + q @ (Y * y), w, d, 0.0048, gold, q)


# Continuous solid core, narrow waist, deep breast and a painted reverse.
# The two doors on either side of the noon-slit have separate curved edges.
b.bone = "spine"
rows = [
    (1.093, 0.027, 0.061, -0.052),
    (1.159, 0.072, 0.094, -0.041),
    (1.219, 0.123, 0.121, -0.021),
    (1.313, 0.177, 0.147, 0),
    (1.397, 0.159, 0.137, 0.008),
    (1.466, 0.126, 0.114, 0.015),
    (1.545, 0.104, 0.091, 0.018),
    (1.63, 0.111, 0.106, 0.009),
    (1.726, 0.14, 0.128, 0),
    (1.842, 0.174, 0.144, -0.006),
    (1.94, 0.207, 0.153, -0.007),
    (1.984, 0.211, 0.147, 0),
    (2.021, 0.161, 0.118, 0),
    (2.047, 0.089, 0.083, 0),
]


def fit(t):
    x = min(0.999999, max(0, t)) * (len(rows) - 1)
    i = int(x)
    return tuple(a + (c - a) * (x - i) for a, c in zip(rows[i], rows[i + 1]))


def torso(u, v):
    z, w, d, y = fit(v)
    a = pi * u
    return V((w * sin(a), y - d * cos(a), z))


def blend(obj):
    chest = obj.vertex_groups.new(name="chest")
    pelvis = obj.vertex_groups.new(name="pelvis")
    for v in obj.data.vertices:
        h = v.co.z
        a = min(1, max(0, (h - 1.683) * 4.25))
        c = min(1, max(0, (1.58 - h) * 4.25))
        chest.add([v.index], a, "REPLACE")
        pelvis.add([v.index], c, "REPLACE")
        obj.vertex_groups["spine"].add([v.index], 1 - a - c, "REPLACE")


core = profile(
    "Shadow inside the seam",
    V(),
    [(z, 0.96 * w, 0.947 * d, y) for z, w, d, y in rows],
    black,
    None,
    40,
)
blend(core)


def wrapped_tube(name, path, r, mat, n=52):
    b.tube(name, path, lambda t: r, mat, n)
    blend(bpy.context.collection.objects[-1])


for s, k in sides:

    def arc(v):
        z, w, d, y = fit(v)
        return min(0.41, (0.004 + 0.029 * sin(pi * v) ** 0.614) / (pi * w))

    def panel(u, v):
        return torso(s * (arc(v) + u * (1 - arc(v))), v)

    def dye(u, v):
        z, w, d, y = fit(v)
        # Pull the visible shoulder painting around the reverse pauldrons.
        px = 265 - 2.1 * sin(7 * v) - min(1, w / 0.186) * (8 + 32 * sin(u * pi) ** 1.19)
        return (px, 441 - 244 * v + 4 * sin(4 * u))

    obj = cloth("Porcelain flank", panel, 42, 52, nacre, dye)
    blend(obj)
    wrapped_tube("Gilt slit", lambda t: panel(0, max(0, min(1, t))), 0.006, gold)
    wrapped_tube(
        "Reverse keel", lambda t: panel(0.962, max(0, min(1, t))), 0.004, brass
    )
    for j in range(4):

        def tracery(t):
            v = 0.332 + 0.081 * j + 0.357 * t
            a = 0.271 + 0.093 * j - 0.207 * sin(t * pi)
            return panel(a, v)

        wrapped_tube("Flank seam", tracery, 0.0037, brass, 28)
    for j in range(4):

        def rib(t):
            v = 0.41 + 0.093 * j + 0.094 * sin(t * pi) + 0.137 * t
            return panel(0.973 - 0.362 * t, v)

        wrapped_tube("Vertebral arch", rib, 0.005, gold, 28)
wrapped_tube(
    "Light of noon", lambda t: torso(0, 0.06 + 0.869 * t) - Y * 0.002, 0.0037, sun
)
b.bone = "chest"
stud(V((0, -0.149, 1.989)), 0.027, -Y)
stud(V((0, 0.142, 1.9)), 0.063, Y)
for i in range(12):
    a = tau * i / 12
    p = V((0.081 * sin(a), 0.14, 1.9 + 0.076 * cos(a)))
    line(p, p + V((0.037 * sin(a), -0.017, 0.026 * cos(a))), 0.0038, brass)
b.bone = "pelvis"
stud(V((0, -0.142, 1.179)), 0.021, -Y)
b.bone = "chest"
for i in range(6):
    r = 0.061 + 0.004 * sin(i * 3)
    spin(
        "Gorget",
        V((0, 0, 2.012 + i * 0.018)),
        [(0, r), (0.011, r + 0.004), (0.016, r)],
        bronze if i % 2 else brass,
    )

# Mouthless bell. A continuous wall returns into the soot-dark interior
# beneath the flared rim. The slit is recessed between gilded lips.
b.bone = "Head"
helm = V((0, -0.011, 2.112))
cap = [
    (0, 0.116, 0.121),
    (0.021, 0.105, 0.115),
    (0.071, 0.088, 0.094),
    (0.159, 0.079, 0.086),
    (0.239, 0.078, 0.079),
    (0.257, 0.081, 0.084),
    (0.274, 0.073, 0.076),
    (0.306, 0.061, 0.062),
    (0.321, 0.041, 0.043),
    (0.332, 0.022, 0.023),
]
profile(
    "Inner bell", helm, [(z, w * 0.91, d * 0.92, 0) for z, w, d in cap], iron, None, 40
)
for s, k in sides:

    def bell(u, v):
        z, w, d = cap[round(v * 9)]
        a = s * (0.092 + u * (pi - 0.092))
        return helm + V(
            (w * sin(a), -d * cos(a), z + 0.03 * abs(sin(a)) * (1 - v) ** 6)
        )

    cloth(
        "Bell helm",
        bell,
        42,
        9,
        nacre,
        lambda u, v: (258 - 17 * sin(pi * u), 145 - 71 * v),
    )
    b.tube("Everted lip", lambda u: bell(u, 0), lambda u: 0.006, gold, 36)
    for i in range(9):
        for u in (0.004, 0.712):
            line(bell(u, i / 9), bell(u, (i + 1) / 9), 0.0038, brass)
    for j in range(7):
        p = bell(0.12 + j * 0.12, 5 / 9)
        globe("Boss", p, (0.005, 0.005, 0.006), gold, 10)
for h, r in ((0.25, 0.082), (0.263, 0.081), (0.33, 0.033)):
    band("Crown", helm + h * Z, r, r, 0.005, gold)
spin(
    "Finial",
    helm,
    [
        (0.316, 0.031),
        (0.349, 0.023),
        (0.363, 0.014),
        (0.381, 0.026),
        (0.399, 0.018),
        (0.408, 0.011),
        (0.463, 0),
    ],
    gold,
)
for s, k in sides:
    # Lower plates taper to suspended points. Each joint rotates on a
    # concentric gilded bearing seated in a bronze socket.
    thigh, shin, foot = [points[n + k] for n in ("thigh", "shin", "foot")]
    b.bone = "thigh" + k
    globe("Hip", thigh, (0.087, 0.102, 0.094), iron, 20)
    between(
        thigh,
        shin,
        [
            (0, 0.047, 0.06, 0),
            (0.092, 0.095, 0.104, 0),
            (0.244, 0.092, 0.109, 0),
            (0.517, 0.078, 0.091, 0),
            (0.802, 0.064, 0.076, 0),
            (0.922, 0.062, 0.067, 0),
            (0.982, 0.042, 0.049, 0),
        ],
        lambda u, v: (252 + 6 * sin(tau * u), 233 + 63 * v),
    )
    for side in (-1, 1):

        def guard(t):
            return thigh.lerp(shin, t) + V(
                (0.025 * s, side * (0.058 + 0.029 * sin(pi * t)), 0.009)
            )

        b.tube("Chausses", guard, lambda t: 0.006, brass)

    def hip(u, v):
        a = (u - 0.5) * 4.104
        w = 0.071 + 0.039 * v - 0.035 * (1 - v) ** 2
        brim = 0.15 - 0.084 * abs(sin(a))
        return thigh + V(
            (
                s * w * cos(a),
                (0.083 + 0.036 * v) * sin(a),
                brim * (1 - v) + v * (-0.031 - 0.111 * abs(sin(a)) ** 5),
            )
        )

    cloth(
        "Tasset",
        hip,
        36,
        16,
        nacre,
        lambda u, v: (223 + 14 * sin(pi * u), 341 + 42 * v),
    )
    b.tube("Rim", lambda t: hip(t, 1), lambda t: 0.005, gold, 40)
    b.tube("Binding", lambda t: hip(t, 0), lambda t: 0.0065, brass, 40)
    for u in (0.121, 0.879):
        b.tube("Leaf", lambda t: hip(u + 0.042 * sin(3 * t), t), lambda t: 0.004, gold)
        stud(hip(u, 0.646), 0.016, Y * (-1 if u < 0.5 else 1))
    b.bone = "shin" + k
    globe("Knee", shin, (0.069, 0.065, 0.063), bronze, 22)
    stud(shin - 0.045 * Y, 0.048, -Y)
    stud(shin + X * s * 0.048, 0.038, X * s)
    between(
        shin,
        foot,
        [
            (0, 0.04, 0.036, 0),
            (0.082, 0.063, 0.072, 0),
            (0.225, 0.067, 0.084, 0.009),
            (0.443, 0.052, 0.064, 0.012),
            (0.704, 0.036, 0.041, 0.005),
            (0.965, 0.028, 0.031, 0),
            (0.991, 0.018, 0.019, 0),
        ],
        lambda u, v: (250 + 6 * sin(tau * u), 232 + 54 * v),
    )
    axis = foot - shin
    for j in (-1, 1):
        b.tube(
            "Flange",
            lambda t: shin
            + t * axis
            + V((j * (0.061 - 0.036 * t), -0.021 * sin(pi * t), 0)),
            lambda t: 0.003,
            brass,
        )
    b.bone = "foot" + k
    globe("Ankle", foot, (0.039, 0.042, 0.044), bronze, 16)
    q = Q(X, 0.27 if s == 1 else 0.076)
    length = 0.25 if s > 0 else 0.34
    profile(
        "Sabaton",
        foot,
        [
            (-length, 0.001, 0.002, 0),
            (-length + 0.043, 0.014, 0.015, 0),
            (-length + 0.071, 0.022, 0.026, 0),
            (-0.099, 0.033, 0.036, 0),
            (-0.048, 0.039, 0.044, 0),
            (-0.03, 0.034, 0.035, 0),
        ],
        nacre,
        lambda u, v: (241 + 3 * sin(tau * u), 683 - 41 * v),
        24,
        q,
    )
    for h, w in ((-0.037, 0.041), (-0.052, 0.042), (-length + 0.059, 0.022)):
        band("Ferrule", foot + q @ (Z * h), w, w + 0.002, 0.004, gold, q)
    for side in (-1, 1):
        line(
            foot + X * side * 0.031,
            foot + q @ V((side * 0.007, 0, -length + 0.014)),
            0.0032,
            gold,
        )

    shoulder, elbow, wrist, knuckle = [
        points[n + k] for n in ("upper", "forearm", "hand", "fingers")
    ]
    b.bone = "upper" + k
    globe("Ball", shoulder, (0.074, 0.084, 0.08), bronze, 25)
    stud(shoulder + X * s * 0.054, 0.053, X * s)
    stud(shoulder - Y * 0.058, 0.045, -Y)
    between(
        shoulder,
        elbow,
        [
            (0, 0.043, 0.041, 0),
            (0.172, 0.046, 0.056, 0),
            (0.338, 0.039, 0.042, 0),
            (0.671, 0.038, 0.041, 0),
            (0.897, 0.048, 0.051, 0),
            (0.942, 0.037, 0.038, 0),
        ],
        lambda u, v: (192 - 14 * v + 5 * sin(tau * u), 224 + 45 * v),
    )
    b.bone = "collar" + k

    def paul(u, v):
        a = pi * (u - 0.5)
        r = 0.076 + 0.061 * v
        return shoulder + V(
            (
                s * r * sin(a),
                -0.129 * cos(a),
                0.099 - 0.088 * v - 0.046 * v * cos(a) ** 2 - 0.029 * sin(a),
            )
        )

    cloth("Shoulder", paul, 38, 15, nacre, lambda u, v: (218 + 23 * u, 182 + 21 * v))
    b.tube("Scroll", lambda t: paul(t, 1), lambda t: 0.006, gold, 36)
    for i in (0.163, 0.664, 0.843):
        stud(paul(i, 0.843), 0.012, -Y)
    b.bone = "forearm" + k
    globe("Elbow", elbow, (0.045, 0.054, 0.051), iron, 20)
    stud(elbow + X * s * 0.041, 0.034, X * s)
    between(
        elbow,
        wrist,
        [
            (0, 0.029, 0.028, 0),
            (0.094, 0.043, 0.044, 0),
            (0.175, 0.056, 0.058, 0),
            (0.39, 0.047, 0.051, 0),
            (0.818, 0.03, 0.036, 0),
            (0.945, 0.038, 0.041, 0),
            (0.987, 0.024, 0.024, 0),
        ],
        lambda u, v: (176 - 29 * v + 4 * sin(tau * u), 309 + 57 * v),
    )
    b.tube(
        "Vambrace ridge",
        lambda t: elbow.lerp(wrist, t)
        - Y * (0.044 + 0.016 * sin(pi * t))
        + X * s * 0.011,
        lambda t: 0.0036,
        brass,
    )
    b.bone = "hand" + k
    globe("Wrist", wrist, (0.036, 0.037, 0.034), bronze)
    between(
        wrist,
        knuckle,
        [
            (0, 0.023, 0.025, 0),
            (0.239, 0.029, 0.031, 0),
            (0.703, 0.041, 0.034, 0),
            (0.918, 0.038, 0.029, 0),
            (1, 0.031, 0.017, 0),
        ],
        lambda u, v: (141 + 3 * sin(tau * u), 391 + 12 * v),
    )
    b.bone = "fingers" + k
    for j in range(5):
        origin = knuckle + V(
            (s * (-0.036 + 0.019 * j), -0.006 + 0.003 * j, 0.052 if not j else 0.005)
        )
        for i in range(3):
            length = 0.039 + 0.012 * cos(j - 2.6)
            offset = V(
                (
                    s * (0.005 * (j - 2) - 0.011 * i - 0.009 * (j == 0)),
                    -0.014 + 0.011 * i,
                    -length * (1 - 0.16 * i),
                )
            )
            q = Z.rotation_difference(offset.normalized())
            spin(
                "Segment",
                origin,
                [
                    (0, 0.009),
                    (0.008, 0.011),
                    (offset.length * 0.755, 0.007),
                    (offset.length, 0.006 if i < 2 else 0.001),
                ],
                brass,
                11,
                q,
            )
            globe("Pivot", origin, (0.011, 0.01, 0.009), gold, 10)
            origin += offset

    # Layered sockets keep the rising wings seated in the shoulder blades.
    b.bone = "chest"
    mount = points["wing" + k]
    anchor = V((s * 0.119, 0.076, 1.943))
    line(anchor, mount, 0.037, bronze)
    direction = (mount - anchor).normalized()
    q = Z.rotation_difference(direction)
    for j in range(4):
        band(
            "Wing coupler",
            anchor.lerp(mount, 0.32 + 0.152 * j),
            0.039,
            0.039,
            0.004,
            brass if j % 2 else gold,
            q,
        )
    line(anchor - Z * 0.14, mount - Z * 0.02, 0.019, brass)
    stud(mount, 0.051, Y)
    b.bone = "wing" + k
    globe("Wing bearing", mount, (0.044, 0.041, 0.043), bronze, 16)
    for i in range(1, 6):
        name = f"fork{k}.{i}"
        root = points[name]
        stud(root, 0.02, -Y)
        b.bone = name
        tip = points[name + ".tines"]
        globe("Resonator", tip, (0.021, 0.021, 0.021), brass, 14)
        stud(tip + Y * 0.009, 0.016, Y)
        b.bone = "wing" + k

# Three thin rings of daylight describe the staggered sound fronts.
for j in range(3):
    b.bone = f"Noon.{j}"
    center = points[b.bone]
    band("Chime", center, 0.417, 0.417, 0.006, sun, Q(X, pi / 2))
    band("Harmonic", center + Y * 0.019, 0.445, 0.445, 0.0028, gold, Q(X, pi / 2))
    for i in range(12):
        a = tau * i / 12 + j * 0.051
        v = V((sin(a), 0, cos(a)))
        line(
            center + 0.421 * v,
            center + (0.501 if i % 3 == 0 else 0.467) * v,
            0.005,
            sun,
        )
finish(body, rig, None)

counts = dict(Idle=96, Move=34, Attack=64, Hit=20, Victory=72, Yield=56)


def pose(name, t, p, key, beat):
    floatup = sin(p) if name == "Idle" else 0
    glide = sin(p) if name == "Move" else 0
    gather = beat("Attack", 0, 0.251, 0.316, 0.461)
    fan = beat("Attack", 0.091, 0.332, 0.367, 0.567)
    call = beat("Attack", 0.317, 0.502, 0.592, 0.846)
    answer = beat("Attack", 0.556, 0.701, 0.775, 0.982)
    hit = beat("Hit", 0, 0.176, 0.294, 0.838)
    tremor = beat("Hit", 0.199, 0.419, 0.51, 1)
    salute = beat("Victory", 0.074, 0.351, 0.544, 0.836)
    listen = beat("Victory", 0.4, 0.825)
    breakoff = beat("Yield", 0, 0.232, 0.29, 0.611)
    fall = beat("Yield", 0.138, 0.737)
    hush = beat("Yield", 0.474, 0.938)
    pitch = (
        0.021 * floatup
        + 0.148 * glide
        - 0.173 * gather
        + 0.241 * call
        - 0.128 * answer
        - 0.192 * hit
        + 0.109 * tremor
        - 0.126 * salute
        + 0.16 * fall
    )
    key(
        "pelvis",
        Q(X, pitch) @ Q(Y, 0.053 * glide + 0.149 * hit - 0.061 * listen - 0.091 * hush),
        Z
        * (
            0.052 * floatup
            + 0.084 * glide**2
            + 0.158 * gather
            + 0.043 * call
            + 0.093 * answer
            + 0.027 * hit
            + 0.142 * salute
            - 0.047 * fall
        )
        + Y * (-0.175 * call + 0.096 * hit),
    )
    key(
        "spine",
        Q(X, -0.108 * gather + 0.09 * call - 0.131 * hit + 0.163 * fall)
        @ Q(
            Z,
            0.058 * floatup
            - 0.137 * glide
            + 0.088 * tremor
            + 0.15 * salute
            - 0.158 * breakoff,
        ),
    )
    key(
        "chest",
        Q(X, 0.026 * floatup - 0.146 * call - 0.107 * salute + 0.233 * hush)
        @ Q(Y, -0.082 * glide + 0.165 * tremor),
    )
    key(
        "Head",
        Q(
            X,
            0.069 * floatup
            - 0.341 * gather
            + 0.155 * call
            - 0.123 * answer
            + 0.168 * glide
            - 0.298 * hit
            + 0.203 * tremor
            - 0.354 * salute
            + 0.166 * listen
            + 0.461 * fall,
        )
        @ Q(
            Z,
            0.172 * floatup
            - 0.116 * glide
            - 0.133 * fan
            + 0.291 * hit
            + 0.682 * listen
            - 0.28 * breakoff,
        ),
    )
    for s, k in sides:
        key(
            "thigh" + k,
            Q(
                X,
                0.128 * s * floatup
                + 0.283 * glide * s
                + 0.223 * gather
                - 0.113 * call
                + 0.149 * hit
                + 0.184 * salute
                + 0.303 * fall
                + (0.314 if s > 0 else -0.081),
            )
            @ Q(
                Y, -s * (0.082 * glide + 0.191 * gather + 0.079 * salute + 0.097 * fall)
            ),
        )
        key(
            "shin" + k,
            Q(
                X,
                0.054 * floatup
                + 0.152 * glide * s
                + 0.185 * fan
                + 0.251 * call
                + 0.111 * answer
                + 0.26 * hit
                + 0.128 * salute
                + 0.476 * hush,
            ),
        )
        key(
            "foot" + k,
            Q(
                X,
                0.091 * glide
                - 0.166 * gather
                + 0.139 * call
                - 0.115 * hit
                + 0.151 * listen
                + 0.179 * hush,
            ),
        )
        key(
            "collar" + k,
            Q(Y, -s * (0.191 * fan + 0.058 * floatup + 0.186 * hit + 0.099 * salute)),
        )
        spread = (
            0.049
            + 0.067 * floatup
            + 0.132 * glide
            + 0.291 * gather
            + 0.763 * fan
            + 0.393 * call
            + 0.168 * answer
            + 0.315 * hit
            + 0.873 * salute
            + 0.114 * listen
            + 0.37 * breakoff
        )
        key(
            "upper" + k,
            Q(Y, -s * spread)
            @ Q(
                X,
                0.199 * glide
                + 0.193 * fan
                - 0.539 * call
                + 0.159 * answer
                - 0.331 * hit
                - 0.714 * salute
                - 0.284 * listen
                + 0.12 * hush,
            ),
        )
        key(
            "forearm" + k,
            Q(
                X,
                -0.083 * floatup
                - 0.188 * glide
                - 0.326 * gather
                - 0.264 * call
                + 0.137 * answer
                - 0.481 * tremor
                - 0.722 * salute
                - 0.297 * fall,
            ),
        )
        key(
            "hand" + k,
            Q(
                Z,
                s
                * (
                    0.115 * floatup
                    + 0.279 * glide
                    - 0.673 * gather
                    + 0.533 * call
                    - 0.127 * hit
                    + 0.683 * salute
                    + 0.124 * fall
                ),
            ),
        )
        key(
            "fingers" + k,
            Q(
                Y,
                s
                * (
                    0.173 * floatup
                    + 0.419 * gather
                    - 0.218 * call
                    + 0.119 * glide
                    + 0.526 * hit
                    + 0.137 * listen
                    + 0.451 * hush
                ),
            ),
        )
        sweep = (
            0.091 * floatup
            + 0.266 * glide
            + 0.147 * gather
            + 0.461 * fan
            - 0.341 * call
            + 0.173 * answer
            - 0.111 * hit
            + 0.352 * salute
            - 0.239 * fall
        )
        key(
            "wing" + k,
            Q(Y, -s * sweep)
            @ Q(
                Z,
                s
                * (
                    0.103 * floatup
                    + 0.441 * glide
                    + 0.29 * gather
                    - 0.41 * call
                    + 0.158 * hit
                    + 0.154 * salute
                    + 0.365 * fall
                ),
            ),
        )
        for i in range(1, 6):
            joint = f"fork{k}.{i}"
            delay = (i - 1) * 0.024
            peal = beat(
                "Attack", 0.264 + delay, 0.372 + delay, 0.416 + delay, 0.61 + delay
            )
            ring = beat("Attack", 0.412 + delay, 0.529 + delay, 0.69 + delay, 0.96)
            beatwing = (
                sin(p + i * 0.32) - sin(i * 0.32) if name in ("Idle", "Move") else 0
            )
            key(
                joint,
                Q(
                    Y,
                    -s
                    * (
                        0.064 * beatwing
                        + 0.38 * peal
                        - 0.182 * ring
                        - 0.172 * tremor
                        + 0.174 * salute
                        - 0.116 * fall
                    ),
                )
                @ Q(X, -0.161 * glide + 0.317 * peal + 0.159 * hit - 0.24 * hush),
            )
            vibration = sin(9 * p - i * 0.57) * (
                ring * 0.142 + 0.106 * tremor + 0.042 * salute
            )
            key(
                joint + ".tines",
                Q(
                    X,
                    0.045 * beatwing
                    + 0.145 * glide
                    - 0.345 * peal
                    + 0.338 * ring
                    + vibration
                    + 0.146 * hit
                    + 0.167 * salute
                    + 0.118 * fall,
                )
                @ Q(Y, s * vibration),
            )
    for i in range(3):
        joint = f"Noon.{i}"
        u = min(1, max(0, (64 * t - 24 - i * 3) / 19))
        active = beat("Attack", 0.315, 0.38, 0.831, 0.947)
        key(
            joint,
            Q(Y, active * (1.19 * u + i * 0.17)),
            active * V((0, -0.232 - 2.091 * u, -0.078 - 0.421 * u)),
        )
        control = rig.pose.bones[joint]
        control.scale = V((1, 1, 1)) * max(
            0.0001, active * min(1, u * 7, (1 - u) * 7) * (0.23 + 1.516 * u)
        )
        control.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, counts.values(), pose)
