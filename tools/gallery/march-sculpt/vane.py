"""Carris Vane, the Wind Reader. Run on the restored Afterward stage in Blender 4.3."""

import bpy, bmesh, sys, random, json
from pathlib import Path
from math import pi, tau, sin, cos

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material
from measured import paint, uv

src = Path(bpy.data.filepath)
rig = bpy.data.objects["Carris Vane"]
body = bpy.data.objects["carris_vane · fitted organs, hands and dress"]
assert len(body.data.vertices) == 22750
rng = random.Random(86)
b = portrait(rig)
front = paint("Weather forecast", src.parent / "march-concepts/carris_vane.webp")
back = paint(
    "Cloth of the mire", src.parent / "march-back-paintings/carris_vane-rear.webp"
)
for mat in (front, back):
    node = mat.node_tree.nodes.get("Principled BSDF")
    node.inputs["Roughness"].default_value = 0.88
    node.inputs["Specular IOR Level"].default_value = 0.17
skin = material("Cold skin", (0.211, 0.109, 0.083))
horn = material("Horn", (0.127, 0.07, 0.052))
oxblood = material("Torn madder", (0.086, 0.018, 0.024))
russet = material("Thin vein", (0.113, 0.037, 0.027))
leather = material("Ribbon edge", (0.041, 0.024, 0.016))
flax = material("Flax", (0.25, 0.156, 0.091))
brass = material("Compass bronze", (0.337, 0.182, 0.075))
brass.metallic = 0.78
brass.roughness = 0.34
bronze = material("Old brass", (0.112, 0.067, 0.033))
bronze.metallic = 0.74


def smooth(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def tube(fn, r, m, n=18):
    b.tube("Cord", fn, r if callable(r) else lambda t: r, m, n)


def rod(a, c, r, m, n=7):
    tube(lambda u: a.lerp(c, u), r, m, n)


def ring(p, x, y, r, m, n=32):
    tube(lambda u: p + x * cos(tau * u) + y * sin(tau * u), r, m, n)


def orb(p, r, m, n=16, axes=(X, Y, Z)):
    x, y, z = axes
    return b.grid(
        "Volume",
        lambda t, u: p
        + sin(pi * u) * (x * r[0] * cos(tau * t) + y * r[1] * sin(tau * t))
        + z * r[2] * cos(pi * u),
        n,
        n // 2,
        m,
    )


def bind(o, fn, n, k):
    o.vertex_groups.clear()
    for i in range((n + 1) * (k + 1)):
        weights = fn((i % (n + 1)) / n, (i // (n + 1)) / k)
        for name, w in weights.items():
            if w > 1e-6:
                (o.vertex_groups.get(name) or o.vertex_groups.new(name=name)).add(
                    [i], w, "REPLACE"
                )


def cloth(name, fn, n, k, m, pixel, weights=None):
    obj = b.grid(name, fn, n, k, m)

    def tex(i):
        x, y = pixel((i % (n + 1)) / n, (i // (n + 1)) / k)
        return (x / 627, 1 - y / 627)

    uv(obj, tex)
    if weights:
        bind(obj, weights, n, k)
    return obj


hip = V((0.014, 0, 0.93))
pivot = V((0.074, -0.066, 1.683))
plumb = V((-0.046, -0.148, 1.123))
arms = {}
legs = {}
for s in (-1, 1):
    arms[s] = (
        V((s * 0.154 + 0.021, -0.036, 1.401)),
        V((0.019 + s * 0.362, -0.069, 1.256 - s * 0.016)),
        V((-0.034 + s * 0.593, -0.141, 1.18 - s * 0.021)),
    )
    a = hip + X * 0.063 * s
    h = V((0.015 + 0.087 * s, 0.061 * s, 0.116))
    k = a.lerp(h, 0.48) - Y * 0.133
    legs[s] = (a, k, h)


def needle(s):
    return V((s * 0.196 + 0.006, -0.026, 0.904 - s * 0.026))


def vane(t, n):
    return V(
        (
            -0.164 - 0.593 * t,
            -0.023 + 0.065 * sin(t * 7 + n) + 0.09 * t,
            0.93
            - 0.319 * t
            - 0.093 * n
            + 0.029 * cos(14 * t + n * 1.83)
            + 0.013 * sin(39 * t),
        )
    )


# Preserve the measured finger segments, nails and pivots. Clear the two
# superimposed membranes, blockout hood and fused dress from the same stage.
bpy.data.objects.remove(bpy.data.objects["geometry_0"], do_unlink=True)
bpy.data.objects.remove(bpy.data.objects["Icosphere"], do_unlink=True)
bm = bmesh.new()
bm.from_mesh(body.data)
layer = bm.verts.layers.deform.active
remove = []
digits = ("Thumb", "Index", "Middle", "Ring", "Little")


def move_hand(s, p):
    old = rig.data.bones["Hand." + str(s)].head_local
    return arms[s][2] + (p - old) * 1.14


for v in bm.verts:
    g = body.vertex_groups[max(v[layer].keys(), key=v[layer].get)].name
    if g.split(".")[0] in ("Hand",) + digits:
        v.co = move_hand(int(g.split(".")[1]), v.co)
    else:
        remove.append(v)
bmesh.ops.delete(bm, geom=remove, context="VERTS")
for face in bm.faces:
    face.material_index = 1 if face.material_index == 5 else 0
bm.to_mesh(body.data)
bm.free()
body.data.materials.clear()
body.data.materials.append(skin)
body.data.materials.append(horn)
tips = {
    d + "." + str(s): move_hand(s, rig.data.bones[d + "." + str(s)].head_local)
    for d in digits
    for s in arms
}
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(n, a, c, parent=None):
    bone = bones.get(n) or bones.new(n)
    bone.use_connect = False
    bone.head = a
    bone.tail = c
    if parent:
        bone.parent = bones[parent]


joint("Root", hip - 0.145 * Z, hip)
joint("Spine", hip, pivot - Z * 0.108, "Root")
joint("Head", pivot - Z * 0.103, pivot + Z * 0.102, "Spine")
joint("Storm glass", plumb, plumb - Z * 0.267, "Spine")
for s, (a, e, h) in arms.items():
    k = "." + str(s)
    joint("Arm" + k, a, e, "Spine")
    joint("Forearm" + k, e, h, "Arm" + k)
    joint("Hand" + k, h, h + V((0.051 * s, 0, -0.083)), "Forearm" + k)
    for d in digits:
        joint(d + k, tips[d + k], tips[d + k] - Z * 0.054, "Hand" + k)
    joint("Grown elbow membrane" + k, e, needle(s), "Arm" + k)
    joint("Membrane" + k, needle(s), a, "Spine")
    joint("Train" + k, hip + s * X * 0.126, hip + s * X * 0.256 - Z * 0.742, "Root")
    a, knee, h = legs[s]
    joint("Petticoat" + k, knee, knee - Y * 0.11, "Root")
    joint("Thigh" + k, a, knee, "Root")
    joint("Shin" + k, knee, h, "Thigh" + k)
    joint("Foot" + k, h, h - Y * 0.126 - Z * 0.076, "Shin" + k)
for n in (0, 1):
    for j in range(3):
        name = f"Pennant.{n}.{j}"
        joint(
            name,
            vane(j / 3, n),
            vane((j + 1) / 3, n),
            "Spine" if j == 0 else f"Pennant.{n}.{j-1}",
        )
bpy.ops.object.mode_set(mode="OBJECT")

# The measured face in this study is almost in profile. Match left to
# right using the opposing triangle windings to recover the hidden cheek.
b.bone = "Head"
with bpy.data.libraries.load(str(src.parent / "alma_tern.blend")) as (_, dst):
    dst.objects = ["Measured portrait facial musculature"]
template = dst.objects[0]
tri = [tuple(f.vertices) for f in template.data.polygons if max(f.vertices) < 468]
bpy.data.objects.remove(template, do_unlink=True)
opposite = {}
for t in tri:
    for i, j, k in (t, t[1:] + t[:1], t[2:] + t[:2]):
        opposite[i, j] = k
mirror = {10: 10, 151: 151}
while True:
    last = len(mirror)
    for (i, j), k in opposite.items():
        if i in mirror and j in mirror and (mirror[j], mirror[i]) in opposite:
            other = opposite[mirror[j], mirror[i]]
            mirror[k] = other
            mirror[other] = k
    if len(mirror) == last:
        break
assert len(mirror) == 468 and mirror[33] == 263
lm = json.loads(
    (src.parent / "march-source-final/carris_vane/face-landmarks.json").read_text()
)[:468]
right = V((cos(1.019), sin(1.019), 0))
forward = right.cross(Z)
up = Z


def local(x, y, z):
    return pivot + right * x + forward * y + Z * z


vtx = [V((x, 0.83 * d, y)) * 2.89 for x, y, d in lm]
center = (vtx[33] + vtx[263]) / 2
lateral = (vtx[263] - vtx[33]).normalized()
depth = (vtx[152] - vtx[10]).cross(lateral).normalized()
vertical = lateral.cross(depth)
asym = [p - center for p in vtx]
verts = []
for i, p in enumerate(asym):
    other = asym[mirror[i]]
    mid = (p + other) * 0.5
    z = -mid.dot(vertical) * 0.81
    x = (p - other).dot(lateral) * 0.5 * (1.154 - 0.097 * smooth((-z - 0.052) / 0.055))
    y = -mid.dot(depth) * 0.95
    verts.append(local(x, 0.077 + y - 0.226 * z, 0.024 + z + 0.226 * y))
mesh = bpy.data.meshes.new("Carris cheek planes")
mesh.from_pydata(verts, [], tri)
mesh.materials.append(front)
head = bpy.data.objects.new("Carris portrait", mesh)
bpy.context.collection.objects.link(head)
head.parent = rig
head.vertex_groups.new(name="Head").add(list(range(468)), 1, "REPLACE")
head.modifiers.new("Face pose", "ARMATURE").object = rig
for poly in mesh.polygons:
    poly.use_smooth = True
uv(head, lambda i: (lm[min(i, mirror[i])][0], 1 - lm[min(i, mirror[i])][1]))
b.eyes(mesh, gaze=0.536, opening=0.0034)
shadow = material("Under jaw", (0.162, 0.084, 0.063))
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


def mandible(u, v):
    a = (u - 0.5) * pi
    rear = local(0.071 * sin(a), -0.021 + 0.044 * cos(a), -0.091 + 0.076 * abs(sin(a)))
    return verts[jaw[round(u * (len(jaw) - 1))]].lerp(rear, v) - Z * 0.006 * sin(pi * v)


b.grid("Jaw", mandible, len(jaw) - 1, 9, shadow)
axes = (right, forward, up)
orb(local(0, 0.003, -0.012), (0.068, 0.057, 0.078), shadow, 24, axes)
orb(local(0, -0.022, 0), (0.086, 0.081, 0.106), leather, 26, axes)
for s in (-1, 1):
    orb(local(0.079 * s, -0.004, -0.012), (0.013, 0.018, 0.027), skin, 16, axes)
# Draw cords from the shifted cheekbone into the throat seam.
for j in range(6):
    p = verts[[33, 130, 226, 113, 247, 246][j]]
    end = local(-0.068 - 0.003 * j, -0.012 + 0.008 * j, -0.087)
    tube(
        lambda t: p.lerp(end, t)
        - right * (0.012 * sin(t * pi))
        + forward * (0.018 * sin(pi * t))
        + Z * (0.006 * sin(14 * t + j)),
        lambda t: 0.0006 + 0.0015 * sin(pi * t),
        russet,
        25,
    )


def hood(a, v):
    # The cowl opening is eccentric to the neck. Its rim follows the jaw.
    width = 0.113 + 0.008 * sin(7 * a + 4 * v) + 0.004 * cos(12 * a - 5 * v)
    d = 0.143 * v - 0.069 + 0.018 * cos(a)
    return local(
        width * sin(a) * (0.86 + 0.17 * sin(pi * v)),
        -d,
        (0.119 * cos(a) + 0.008 * sin(7 * a + v * 9)) * (0.92 + 0.08 * sin(pi * v)),
    )


for j in range(3):

    def cowl(u, v):
        a = tau * u
        p = hood(a, v * 0.59 + j * 0.308)
        return p + (right * sin(a) + Z * cos(a)) * (0.006 * sin(pi * v) + j * 0.005)

    cloth(
        "Hood",
        cowl,
        61,
        13,
        back,
        lambda u, v: (315 + 22 * sin(tau * u), 52 - 29 * cos(tau * u) + 7 * v),
    )
    tube(lambda t: cowl(t, 0), 0.0047, oxblood, 61)
    tube(lambda t: cowl(t, 0.08), 0.0018, bronze, 61)
# A folded liner follows the brow below the raised outer hood.
for j in range(3):

    def liner(u, v):
        a = (u - 0.5) * 2.99
        return local(
            (0.084 + 0.002 * j) * sin(a),
            0.035 + 0.02 * cos(a) + 0.004 * j - 0.02 * v,
            (0.068 + 0.012 * j + 0.028 * v) * cos(a) + 0.005 * sin(6 * a + 5 * v),
        )

    cloth(
        "Hood lining",
        liner,
        49,
        8,
        back,
        lambda u, v: (316 + 22 * (2 * u - 1), 24 + 9 * v),
    )
    tube(lambda t: liner(t, 0), 0.0038, oxblood if j != 1 else leather, 46)
orb(local(0, -0.087, 0.002), (0.108, 0.052, 0.12), oxblood, 25, axes)
for j in range(6):
    t = j / 5

    def wrap(u, v):
        a = u * tau
        r = 0.108 - 0.055 * t + 0.006 * sin(12 * a + v)
        return local(
            r * sin(a),
            -0.091 - 0.034 * t - 0.009 * sin(v * pi),
            r * cos(a) + 0.022 * sin(4 * a + t + v),
        )

    cloth(
        "Gathered folds",
        wrap,
        36,
        5,
        back,
        lambda u, v: (318 + 21 * sin(tau * u), 46 + 27 * cos(tau * u) + 5 * v),
    )
for j in range(4):
    tube(
        lambda u: local(
            0.102 * cos(tau * u),
            -0.111 - 0.022 * sin(tau * u),
            (0.104 - 0.011 * j) * sin(tau * u) + 0.02 * j * cos(tau * u),
        ),
        0.005,
        leather if j % 2 else bronze,
        38,
    )

b.bone = "Spine"


def throat(u, v):
    a = tau * u
    p = V((0.012, -0.019, 1.414)).lerp(pivot - Z * 0.063, v)
    r = 0.066 + 0.014 * (1 - v) + 0.006 * cos(a * 13 + v * 5)
    return p + V((r * sin(a), -r * cos(a), 0))


cloth(
    "Reed throat",
    throat,
    56,
    21,
    front,
    lambda u, v: (326 + 12 * sin(tau * u), 94 - 24 * v),
)
for j in range(8):
    a = j / 8
    tube(lambda u: throat(0.869 + 0.24 * a + 0.04 * u, u), 0.0025, skin, 18)
for i in range(4):

    def scarf(u, v):
        a = tau * u
        r = 0.083 + 0.011 * sin(pi * v) + 0.006 * cos(13 * a + v * 4)
        return V(
            (
                0.025 + r * sin(a),
                -0.028 - r * cos(a),
                1.423 + 0.025 * i + 0.042 * v + 0.014 * cos(a * 4 + i),
            )
        )

    cloth(
        "Scarf",
        scarf,
        58,
        8,
        front,
        lambda u, v: (327 + 12 * sin(tau * u), 112 - 10 * v),
    )
    tube(lambda t: scarf(t, 0.98), 0.0028, oxblood, 56)

for s, (a, knee, h) in legs.items():
    b.bone = "Foot." + str(s)

    def boot(u, v):
        a = tau * u
        w, d, l, z = [
            (0.061, 0.135, -0.042, 0),
            (0.066, 0.144, -0.042, 0.021),
            (0.064, 0.146, -0.046, 0.056),
            (0.06, 0.132, -0.039, 0.078),
            (0.055, 0.088, -0.022, 0.104),
            (0.054, 0.064, 0, 0.147),
            (0.061, 0.061, 0, 0.206),
        ][round(v * 6)]
        return V((h.x + sin(a) * w + s * 0.125 * cos(a) * d, h.y - d * cos(a) + l, z))

    cloth(
        "Ankle boots",
        boot,
        28,
        6,
        back,
        lambda u, v: (315 + s * 21 + 12 * sin(u * tau), 609 - 39 * v),
    )
    tube(lambda u: boot(u, 1 / 6), 0.0045, leather, 36)
    for i in range(4):
        for j in (-1, 1):
            p = h + X * 0.031 * j - Y * (0.092 - 0.009 * i) + Z * (0.017 * i - 0.018)
            rod(p, p - X * 0.062 * j + Y * 0.012 + Z * 0.018, 0.0035, leather)
    b.bone = "Shin." + str(s)
    rod(h, knee, 0.052, leather)
    b.bone = "Thigh." + str(s)
    rod(knee, a, 0.057, leather)


# Three asymmetrical overskirts. Deep alternating flutes and frayed seams
# billow independently of the stays above the waist.
def train(a, v, j):
    z0 = (
        0.149
        + 0.046 * cos(a)
        + 0.027 * sin(23 * a)
        + 0.032 * sin(9 * a)
        + 0.019 * cos(51 * a + 5 * j)
    )
    z0 += [0, 0.092 + 0.048 * sin(a * 4), 0.211 + 0.066 * cos(a * 2)][j]
    r = (
        0.018 * sin(a * 17 + v * 1.7)
        + 0.009 * cos(31 * a + v * 2)
        + 0.003 * cos(68 * a)
    )
    width = 0.12 + v * (0.185 + r + 0.016 * j)
    depth = 0.103 + v * (0.102 + r + 0.017 * j) + 0.04 * sin(v * pi) ** 2
    return V(
        (
            0.012 + width * sin(a) - 0.065 * v * v,
            -depth * cos(a) + 0.011 * v,
            1.154 + (z0 - 1.154) * v,
        )
    )


def split(label, fn, n, k, texture, weights=None):
    for rev in (False, True):

        def side(u):
            return pi * (u - 0.5 + int(rev))

        cloth(
            label,
            lambda u, v: fn(side(u), v),
            n,
            k,
            back if rev else front,
            lambda u, v: texture(sin((u - 0.5) * pi), v, rev),
            (lambda u, v: weights(side(u), v)) if weights else None,
        )


def dress_weights(a, v):
    spine = smooth((0.281 - v) / 0.184)
    f = smooth((v - 0.198) / 0.251)
    l = smooth((sin(a) + 1) * 0.5)
    press = (
        smooth((cos(a) - 0.11) / 0.58)
        * smooth((v - 0.45) / 0.102)
        * smooth((0.985 - v) / 0.22)
    )
    return {
        "Spine": spine,
        "Root": (1 - spine - f) * (1 - press),
        "Train.1": f * l * (1 - press),
        "Train.-1": f * (1 - l) * (1 - press),
        "Petticoat.1": press * l,
        "Petticoat.-1": press * (1 - l),
    }


b.bone = "Spine"
for j in range(3):
    split(
        "Gauze layer",
        lambda a, v: train(a, v, j),
        85,
        29,
        lambda x, v, r: (
            (318 if r else 329) + x * (25 + 68 * v),
            228 + v * (320 - 40 * j),
        ),
        dress_weights,
    )
for s in (-1, 1):
    b.bone = "Train." + str(s)
    for i in range(32):
        a = s * rng.random() * pi
        start = train(a, 1, 1)
        rod(
            start,
            start + V((rng.uniform(-0.015, 0.015), 0.011, -rng.uniform(0.016, 0.072))),
            rng.uniform(0.001, 0.003),
            flax if i % 6 == 0 else leather,
        )
# A narrow torn linen facing falls clear of the darker skirt.
for rev in (False, True):

    def flap(u, v):
        a = (u - 0.5) * 0.66 + 0.069 * sin(v * 7) + pi * rev
        return train(a, v * (0.761 + 0.043 * sin(9 * u) + 0.032 * cos(31 * u)), 2) + V(
            (0.006, -0.018 + 0.036 * rev, 0)
        )

    cloth(
        "Centre facing",
        flap,
        36,
        25,
        back if rev else front,
        lambda u, v: ((318 if rev else 350) + (u - 0.5) * (8 + 27 * v), 259 + 159 * v),
        lambda u, v: dress_weights(
            (u - 0.5) * 0.66 + pi * rev,
            v * (0.761 + 0.043 * sin(9 * u) + 0.032 * cos(31 * u)),
        ),
    )
for n in (0, 1):

    def ribbon(t, v):
        return vane(t, n) + V((0, 0.031 * sin(t * 18 + n), 0.021 * cos(19 * t + n))) * (
            v - 0.5
        ) * 2.2 * (1 - t**3)

    def tail_weights(t, v):
        i = max(0, min(1, int(t * 3 - 0.63)))
        f = smooth((t * 3 - i - 0.63) / 0.74)
        return {f"Pennant.{n}.{i}": 1 - f, f"Pennant.{n}.{i+1}": f}

    cloth(
        "Wind tails",
        ribbon,
        61,
        7,
        back,
        lambda t, v: (357 + 9 * v, 299 + 113 * t),
        tail_weights,
    )

b.bone = "Spine"


def stays(a, v):
    r = 0.121 - 0.037 * sin(v * pi) + 0.032 * v + 0.011 * sin(9 * a) * v
    return V(
        (
            0.013 + r * sin(a),
            -(r * 0.921) * cos(a) - 0.019 * v,
            0.985 + 0.427 * v - 0.097 * sin(a) ** 2 * (1 - v) ** 3,
        )
    )


split(
    "Whalebone stays",
    stays,
    49,
    21,
    lambda x, v, r: ((317 if r else 330) + x * (18 + 17 * v), 222 - v * 84),
)
for i in range(14):
    a = tau * i / 14
    tube(lambda v: stays(a, v), 0.0033, bronze)
for s in (-1, 1):
    p = needle(s)
    root = stays(s * pi * 0.5, 0.43)
    tube(
        lambda t: root.lerp(p, t) + X * 0.023 * s * sin(pi * t),
        lambda t: 0.029 * (1 - t) ** 0.7 + 0.002,
        leather,
    )
    tube(
        lambda t: root.lerp(p, t) + X * 0.038 * s * sin(pi * t) - Y * 0.012,
        0.0038,
        bronze,
    )
for j in range(5):
    a = j * 0.117 + 0.19
    tube(lambda t: stays(t * tau, a), 0.0078, leather, 47)
    for o in (0, pi):
        p = stays(o, a)
        ring(p, X * 0.017, Z * 0.019, 0.003, brass, 19)
        rod(p - X * 0.021, p + X * 0.021, 0.0026, brass)
# Mantle pleats descend toward each upper arm.
for j in range(3):

    def mantle(a, v):
        r = (
            0.096
            + 0.113 * v
            + 0.016 * j
            + 0.01 * cos(11 * a + v * 4)
            + 0.006 * sin(31 * a)
        )
        return V(
            (
                0.012 + r * sin(a),
                -0.019 - 0.839 * r * cos(a),
                1.505
                - 0.113 * v
                - 0.027 * j
                + 0.011 * sin(a * 8 + v * 2)
                - 0.037 * sin(a) ** 2 * v,
            )
        )

    split(
        "Cape",
        mantle,
        67,
        13,
        lambda x, v, r: ((313 if r else 319) + x * (32 + 29 * v), 98 + 14 * j + 20 * v),
    )
    tube(lambda t: mantle(t * tau, 1), 0.0043, oxblood if j != 2 else bronze, 98)
for s in (-1, 1):
    for sign in (0, pi):

        def throw(t):
            return mantle(sign + s * t * 1.51, 0.92 - 0.731 * t) + Z * 0.021

        tube(throw, 0.012, oxblood, 36)
        tube(lambda t: throw(t) + Z * 0.012, 0.0029, bronze, 36)
        for j in range(5):
            orb(
                throw(0.08 + j * 0.12) - Y * 0.011 * cos(sign),
                (0.004, 0.004, 0.004),
                brass,
                9,
            )
p = mantle(0, 0.906) - Y * 0.012 + Z * 0.014
ring(p, X * 0.033, Z * 0.024, 0.004, brass)
orb(p, (0.019, 0.013, 0.019), bronze)
rod(stays(0, 0.36), plumb, 0.006, leather)
b.bone = "Storm glass"
center = plumb - Z * 0.28
for j in range(13):
    ring(
        plumb - Z * (j * 0.017),
        X * 0.007 if j % 2 else Y * 0.007,
        Z * 0.012,
        0.0024,
        brass,
        13,
    )
orb(center, (0.045, 0.045, 0.045), bronze, 25)
for i in range(3):
    a = tau * i / 6
    ring(center, (X * cos(a) + Y * sin(a)) * 0.049, Z * 0.049, 0.0032, brass)
ring(center, X * 0.055, Y * 0.055, 0.004, brass)
rod(center - Z * 0.075, center + Z * 0.067, 0.004, brass)

# The membrane is a fan with two roots under the moving arm and a single
# tension point at the hip. The same weights drive its veins and selvage.
for s, (a, e, h) in arms.items():
    k = "." + str(s)
    for part, (start, end, ra, rb) in enumerate(
        [(a, e, 0.042, 0.033), (e, h, 0.033, 0.019)]
    ):
        b.bone = ("Arm" if part == 0 else "Forearm") + k
        along = (end - start).normalized()
        normal = along.cross(Z).normalized()
        tangent = normal.cross(along)

        def sinew(u, v):
            r = (
                ra * (1 - v)
                + rb * v
                + 0.006 * sin(pi * v)
                + 0.002 * cos(7 * tau * u + v * 3)
            )
            return (
                start.lerp(end, v)
                + (normal * cos(tau * u) + tangent * sin(tau * u)) * r
            )

        cloth(
            "Sinewed arm",
            sinew,
            24,
            15,
            front,
            lambda u, v: (
                (192 - 70 * v if part else 241 - 41 * v),
                (191 + 14 * v if part else 161 + 26 * v) + 6 * sin(tau * u),
            ),
        )
        for j in range(4):
            tube(lambda t: sinew((j * 0.25 + 0.12 * t) % 1, t), 0.0022, skin)
        ring(start, normal * ra, tangent * ra, 0.004, russet)
        orb(end, (rb, rb, rb), skin)
    for j in range(2):
        ring(
            h - (h - e) * (0.083 + 0.041 * j),
            normal * 0.024,
            tangent * 0.024,
            0.0032,
            bronze if j else russet,
        )

    def arm_line(u):
        return a.lerp(e, u * 2) if u < 0.5 else e.lerp(h, u * 2 - 1)

    def sail(u, v):
        p = arm_line(u).lerp(needle(s), v)
        d = sin(pi * v)
        # The outer edge sweeps in under the wrist, exposing the hip spike.
        p.x -= s * d * (0.043 + 0.034 * u**3)
        p.z -= 0.017 * d * (0.5 + u)
        p.y += d * (
            0.056 * sin(3.1 * u) + 0.01 * cos(18 * u + v) + 0.004 * sin(62 * u - 9 * v)
        )
        return p

    def tension(u, v):
        # At v=0, deformation matches arm_line. At v=1 the spine owns the tip.
        elbow = smooth((u - 0.429) / 0.142)
        bow = 0.79 * sin(pi * v) * (0.76 + 0.24 * sin(pi * u))
        top = (1 - bow) * (1 - v)
        lower = bow * v * smooth((abs(u - 0.5) - 0.073) / 0.21)
        return {
            "Arm" + k: top * (1 - elbow),
            "Forearm" + k: top * elbow,
            "Spine": (1 - bow) * v,
            "Grown elbow membrane" + k: bow - lower,
            "Membrane" + k: lower,
        }

    for rev in (False, True):
        direction = 1 if rev else -1

        def tex(u, v):
            if rev:
                x = 318 - s * (66 + 122 * u)
                y = 139 + 44 * u
                return (
                    x * (1 - v) + (318 - s * 67) * v + s * 9 * sin(v * pi),
                    y * (1 - v) + 273 * v,
                )
            x = 314 + s * (52 + 129 * u)
            y = 161 + 56 * u + 5 * s
            return (
                x * (1 - v) + (319 + s * 60) * v - s * 15 * sin(v * pi),
                y * (1 - v) + 291 * v,
            )

        cloth(
            "Veil lining" if rev else "Veil",
            lambda u, v: sail(u, v) + Y * (direction * 0.0014),
            64,
            25,
            back if rev else front,
            tex,
            tension,
        )

    def vein(fn, w, m, n=23):
        def pos(t, u):
            a, v = fn(t)
            p = sail(a, v)
            edge = (sail(*fn(t + 0.0005)) - sail(*fn(t - 0.0005))).normalized()
            cross = edge.cross(Y).normalized()
            return p + (Y * cos(tau * u) + cross * sin(tau * u)) * w * (1.27 - 0.45 * t)

        rib = b.grid("Membrane rib", pos, n, 6, m)
        bind(rib, lambda t, u: tension(*fn(t)), n, 6)

    for i in range(8):
        x = i / 7

        def cord(t):
            return x + 0.027 * sin(t * pi) * sin(9 * x), t

        vein(cord, 0.0043 if i in (0, 7) else 0.0025, skin if i % 2 else russet)
        if i not in (0, 7):
            for j in range(3):
                base = 0.35 + 0.17 * j

                def branch(t):
                    return (
                        cord(base)[0] + 0.112 * t + 0.017 * sin(pi * t),
                        base - 0.189 * t,
                    )

                vein(branch, 0.0018, russet, 10)

# Consolidate without throwing away the blended skin weights.
bpy.ops.object.select_all(action="DESELECT")
for o in bpy.context.scene.objects:
    if o.type == "MESH" and o.find_armature() == rig:
        o.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()


def pose(name, t, p, key, beat):
    walk = name == "Move"
    step = sin(p) * walk
    hush = sin(p) * (name == "Idle")
    unfurl = beat("Attack", 0, 0.289, 0.346, 0.492)
    gust = beat("Attack", 0.342, 0.498, 0.539, 0.826)
    billow = beat("Attack", 0.437, 0.597, 0.623, 0.883)
    trail = beat("Attack", 0.586, 0.737, 0.746, 1)
    lunge = beat("Attack", 0.207, 0.457, 0.681, 0.974)
    hit = beat("Hit", 0, 0.176, 0.191, 0.782)
    reel = beat("Hit", 0.178, 0.394, 0.47, 0.997)
    listen = beat("Victory", 0.023, 0.357, 0.422, 0.672)
    rise = beat("Victory", 0.343, 0.712)
    sigh = beat("Victory", 0.607, 0.821, 0.826, 1)
    drop = beat("Yield", 0.071, 0.688)
    fold = beat("Yield", 0.273, 0.917)
    sway = 0.031 * step - 0.047 * lunge + 0.038 * hit + 0.026 * listen
    shift = V(
        (
            sway,
            0.057 * unfurl - 0.117 * gust + 0.102 * hit + 0.037 * drop,
            0.009 * hush
            - 0.024 * step**2
            + 0.014 * unfurl
            - 0.057 * gust
            - 0.028 * hit
            + 0.015 * rise
            - 0.125 * drop,
        )
    )
    pitch = (
        -0.092 * unfurl
        + 0.224 * gust
        - 0.132 * hit
        + 0.127 * listen
        - 0.089 * rise
        + 0.271 * drop
    )
    twist = (
        0.048 * hush
        + 0.076 * step
        + 0.243 * unfurl
        - 0.217 * gust
        + 0.123 * trail
        + 0.281 * hit
        - 0.173 * listen
        - 0.165 * fold
    )
    spine = (
        Q(X, pitch)
        @ Q(Z, twist)
        @ Q(Y, 0.024 * step + 0.062 * hit - 0.143 * listen + 0.039 * drop)
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.68 * twist
            - 0.78 * gust
            + 0.209 * hush
            - 0.87 * listen
            + 0.151 * rise
            - 0.614 * fold,
        )
        @ Q(
            X,
            0.061 * hush
            - 0.118 * unfurl
            + 0.132 * gust
            - 0.206 * hit
            - 0.143 * rise
            + 0.35 * fold,
        )
        @ Q(Y, -0.157 * listen + 0.244 * reel),
    )
    # Damped independent counterturn under the moving bodice.
    glass = (
        -0.398
        + 0.053 * hush
        + 0.072 * step
        - 0.13 * unfurl
        + 0.057 * gust
        - 0.413 * billow
        + 0.079 * trail
        - 0.132 * hit
        - 0.273 * reel
        + 0.055 * listen
        - 0.218 * drop
    )
    key(
        "Storm glass",
        spine.inverted()
        @ Q(X, glass)
        @ Q(Y, -0.39 * twist + 0.105 * step - 0.094 * sigh),
    )
    for n in (0, 1):
        for j in range(3):
            delay = 0.59 * j + 0.72 * n
            wave = sin(p - delay) * (name in ("Move", "Idle"))
            key(
                f"Pennant.{n}.{j}",
                Q(
                    Y,
                    0.152 * wave
                    + 0.213 * unfurl
                    + (0.38 - 0.076 * j) * billow
                    - 0.232 * trail
                    + 0.214 * hit
                    - 0.133 * reel
                    + 0.122 * rise
                    + 0.047 * fold,
                )
                @ Q(Z, 0.12 * wave + 0.25 * gust - 0.183 * trail - 0.224 * hit),
            )
    for s, (a, e, h) in arms.items():
        k = "." + str(s)
        pulse = sin(p + s * 0.52) * (name == "Idle")
        spread = (
            0.061 * pulse
            + 0.069 * step * s
            + 0.527 * unfurl
            + 0.041 * gust
            - 0.12 * trail
            - 0.315 * hit
            + 0.19 * reel
            + 0.256 * listen * s
            + 0.482 * rise
            - 0.134 * sigh
            - 0.58 * drop
        )
        sweep = (
            0.124 * step * s
            - 0.302 * unfurl
            + 0.95 * gust
            - 0.063 * trail
            + 0.281 * reel
            - 0.167 * rise
            + 0.34 * fold
        )
        key("Arm" + k, Q(Z, -s * sweep) @ Q(Y, -s * spread))
        key(
            "Forearm" + k,
            Q(
                Z,
                -s
                * (
                    0.069 * pulse
                    + 0.084 * step
                    - 0.17 * unfurl
                    + 0.385 * gust
                    + 0.486 * hit
                    - 0.27 * reel
                    + 0.191 * listen
                    + 0.61 * fold
                ),
            )
            @ Q(Y, s * (0.124 * unfurl - 0.19 * gust + 0.296 * drop)),
        )
        key(
            "Hand" + k,
            Q(
                Y,
                s
                * (
                    0.112 * pulse
                    - 0.43 * unfurl
                    - 0.351 * gust
                    + 0.213 * trail
                    + 0.426 * hit
                    - 0.271 * rise
                    + 0.34 * fold
                ),
            )
            @ Q(X, 0.33 * billow + 0.22 * hit + 0.24 * fold),
        )
        for j, d in enumerate(digits):
            curl = (
                0.08 * pulse
                + 0.054 * step
                - 0.168 * unfurl
                + 0.351 * gust
                + 0.211 * reel
                + 0.241 * fold
            )
            key(
                d + k,
                Q(Y, s * curl * (0.62 + j * 0.12))
                @ Q(X, 0.049 * (j - 2) * (gust - unfurl)),
            )
        wind = (
            0.021 * pulse
            + 0.034 * s * step
            - 0.091 * unfurl
            + 0.185 * billow
            - 0.072 * trail
            + 0.093 * hit
            - 0.074 * reel
            + 0.067 * rise
            - 0.057 * fold
        )
        key("Grown elbow membrane" + k, Q(X, 0.31 * wind), Y * wind)
        key("Membrane" + k, Q(X, -0.27 * wind), Y * (0.61 * wind))
        key(
            "Train" + k,
            Q(
                X,
                0.127 * s * cos(p) * walk
                - 0.046 * gust
                + 0.038 * billow
                - 0.053 * hit
                + 0.053 * drop,
            )
            @ Q(Y, -s * (0.061 * billow + 0.045 * hit + 0.033 * rise + 0.183 * drop))
            @ Q(Z, 0.16 * twist + 0.036 * s * step),
            Z * max(0, -shift.z + 0.022 * walk),
        )
        top, knee, ankle = legs[s]
        lead = lunge if s < 0 else 0
        toe = 0.078 * max(0, step * s) ** 2 + 0.247 * lead * (1 - lead)
        target = (
            ankle
            - top
            - shift
            + Y * (0.117 * s * cos(p) * walk - 0.179 * lead)
            + Z * toe
        )
        thigh = knee - top
        lower = ankle - knee
        unit = target.normalized()
        extend = unit * max(0, target.length - thigh.length - lower.length + 0.0001)
        target -= extend
        axis = (thigh - unit * thigh.dot(unit)).normalized()
        length = (
            thigh.length_squared - lower.length_squared + target.length_squared
        ) / (2 * target.length)
        bend = (
            unit * length + axis * max(0, thigh.length_squared - length * length) ** 0.5
        )
        upper = thigh.rotation_difference(bend)
        calf = lower.rotation_difference(target - bend)
        key(
            "Petticoat" + k, Q(), Y * min(-0.03, bend.y + 0.077) + Z * (-0.37 * shift.z)
        )
        key("Thigh" + k, upper, extend)
        key("Shin" + k, upper.inverted() @ calf)
        key("Foot" + k, calf.inverted())


bake(rig, (96, 32, 48, 16, 64, 48), pose)
