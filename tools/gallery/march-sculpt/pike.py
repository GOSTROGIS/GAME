"""Restore Leda Pike's seated chickadee and medical kit in Blender 4.3.
Run from leda_pike.blend beside alma_tern.blend and the two painted studies.
"""

from pathlib import Path
import bpy, bmesh, sys, random
from math import sin, cos, pi, tau

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material, finish
from measured import paint, uv

src = Path(bpy.data.filepath)
assert src.stem == "leda_pike"
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 18017
rig = body.find_armature()
# The scan joined both props, skirt and sleeves into one mass. Preserve the
# distinct boot lasts, then dress the restored armature in separate layers.
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj != body:
        bpy.data.objects.remove(obj, do_unlink=True)
bm = bmesh.new()
bm.from_mesh(body.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 0.233], context="VERTS")
bm.to_mesh(body.data)
bm.free()
body.data.update()

rng = random.Random(3261)
b = portrait(rig)
front = paint("Leda's apron", src.parent / "march-concepts/leda_pike.webp")
back = paint(
    "Hood and falling hem", src.parent / "march-back-paintings/leda_pike-rear.webp"
)
for painted in (front, back):
    shader = painted.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = 0.87
    shader.inputs["Specular IOR Level"].default_value = 0.18
pivot = V((0.013, 0.018, 1.6))
hip = V((0, 0, 0.89))
arms = {
    "-1": (
        V((-0.161, 0.015, 1.36)),
        V((-0.234, -0.027, 1.06)),
        V((-0.302, -0.162, 0.866)),
    ),
    "1": (V((0.159, 0, 1.36)), V((0.27, -0.144, 1.236)), V((0.338, -0.239, 1.449))),
}
grip = arms["-1"][2] + V((-0.009, -0.021, -0.062))
perch = arms["1"][2] + V((-0.053, -0.023, 0.133))
bird = perch + Z * 0.036
hook = V((0.213, -0.074, 1.045))
legs = {}
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(n, p, q, parent=None):
    ob = bones.get(n) or bones.new(n)
    ob.use_connect = False
    ob.head = p
    ob.tail = q
    if parent:
        ob.parent = bones[parent]


joint("Root", hip - Z * 0.17, hip)
joint("Spine", hip, pivot - Z * 0.1, "Root")
joint("Head", pivot - Z * 0.1, pivot + Z * 0.091, "Spine")
for side, (s, e, h) in arms.items():
    i = int(side)
    joint("Arm." + side, s, e, "Spine")
    joint("Forearm." + side, e, h, "Arm." + side)
    joint("Hand." + side, h, perch if i > 0 else grip, "Forearm." + side)
    a = hip + X * 0.087 * i
    ankle = V((0.103, 0.057, 0.139) if i > 0 else (-0.189, -0.114, 0.135))
    k = a.lerp(ankle, 0.46) - Y * 0.133
    legs[side] = (a, k, ankle)
    joint("Thigh." + side, a, k, "Root")
    joint("Shin." + side, k, ankle, "Thigh." + side)
    joint("Foot." + side, ankle, ankle - Y * 0.128 - Z * 0.061, "Shin." + side)
joint("Case", grip, grip - Z * 0.34, "Hand.-1")
joint("Cage", hook, hook - Z * 0.288, "Spine")
joint("Chickadee", bird, bird - X * 0.041, "Hand.1")
joint(
    "Bird head", bird - X * 0.027 + Z * 0.012, bird - X * 0.06 + Z * 0.025, "Chickadee"
)
for i in (-1, 1):
    wing = bird + Y * 0.017 * i + Z * 0.012
    joint("Wing." + str(i), wing, wing + Y * 0.069 * i, "Chickadee")
for j in range(7):
    p = hip + X * ((j - 3) * 0.057) + Y * 0.067
    joint("Rear drape." + str(j), p, p - Z * 0.552, "Root")
bpy.ops.object.mode_set(mode="OBJECT")


def smooth(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def bind(v, weights):
    for i in [g.group for g in v.groups]:
        body.vertex_groups[i].remove([v.index])
    for n, w in weights.items():
        if w > 0:
            (body.vertex_groups.get(n) or body.vertex_groups.new(name=n)).add(
                [v.index], w, "REPLACE"
            )


def tube(fn, r, m, n=20):
    b.tube("Edge", fn, r if callable(r) else lambda t: r, m, n)


def ring(p, x, y, r, m, n=28):
    tube(lambda u: p + x * cos(u * tau) + y * sin(u * tau), r, m, n)


def rod(a, c, r, m, n=9):
    tube(lambda u: a.lerp(c, u), r, m, n)


def orb(p, r, m, n=18, axes=(X, Y, Z)):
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


def panel(name, fn, n, k, mat, pixel):
    obj = b.grid(name, fn, n, k, mat)

    def map_uv(i):
        x, y = pixel(i % (n + 1) / n, i // (n + 1) / k)
        return (x / 627, 1 - y / 627)

    uv(obj, map_uv)
    return obj


walnut = material("Walnut leather", (0.078, 0.033, 0.017))
oxhide = material("Tanned edges", (0.164, 0.079, 0.038))
gilt = material("Gilt embroidery", (0.339, 0.181, 0.065))
brass = material("Burnished brass", (0.318, 0.164, 0.057))
brass.metallic = 0.79
brass.roughness = 0.32
steel = material("Blackened iron", (0.057, 0.044, 0.036))
steel.metallic = 0.66
steel.roughness = 0.35
umber = material("Dark wool", (0.039, 0.024, 0.019))
madder = material("Madder ribbon", (0.121, 0.027, 0.023))
linen = material("Oat linen", (0.389, 0.26, 0.16))
skin = material("Sunlit arm", (0.345, 0.16, 0.097))
hair = [
    material("Chestnut lock " + str(i), (0.049 * k, 0.024 * k, 0.016 * k))
    for i, k in enumerate((0.24, 0.36, 0.52, 0.86, 1.36, 1.91))
]
sole = {s: min(v.co.z for v in body.data.vertices if v.co.x * int(s) > 0) for s in legs}
for v in body.data.vertices:
    s = "1" if v.co.x > 0 else "-1"
    v.co.x += 0.029 if s == "1" else 0.043
    v.co.z -= sole[s]
    bind(v, {"Foot." + s: 1})
for s, (a, k, h) in legs.items():
    b.bone = "Shin." + s
    rod(k, h, 0.049, umber)
    b.bone = "Foot." + s

    # High gaiters hide the shaft cut and carry the crossed laces.
    def gaiter(u, v):
        a = u * tau
        r = 0.049 + 0.006 * v + 0.004 * sin(v * 27 + a * 2)
        return h + V((r * cos(a), r * sin(a) * 1.14 + 0.024 * v, 0.16 * v))

    panel(
        "Gaiter",
        gaiter,
        36,
        21,
        front,
        lambda u, v: (233 + 13 * sin(tau * u), 555 - 62 * v),
    )
    for j in range(4):
        h1 = h + Y * (-0.061 + 0.003 * j) + Z * (0.004 + 0.026 * j)
        for i in (-1, 1):
            rod(
                h1 + X * 0.027 * i,
                h1 - X * 0.026 * i + Z * 0.024 + Y * 0.004,
                0.0027,
                oxhide,
            )
            orb(h1 + X * 0.027 * i, (0.004, 0.004, 0.004), brass, 8)
    ring(h + Z * 0.153 + Y * 0.023, X * 0.054, Y * 0.062, 0.006, walnut)

# Measured turned face. The occluded temple is painted from the visible cheek.
b.bone = "Head"
# Reconstruct the hidden side of Leda's strongly turned face. Opposite
# windings on Alma's shared triangular topology identify each mirrored pair.
# Use a second UV island on the far cheek instead of sampling the sky.
import json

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
    (src.parent / "march-source-final/leda_pike/face-landmarks.json").read_text()
)[:468]
right = V((cos(0.67), sin(0.67), 0))
forward = right.cross(Z)
up = Z


def local(x, y, z):
    return pivot + right * x + forward * y + Z * z


vtx = [V((x, 0.83 * d, y)) * 2.29 for x, y, d in lm]
center = (vtx[33] + vtx[263]) / 2
lateral = (vtx[263] - vtx[33]).normalized()
depth = (vtx[152] - vtx[10]).cross(lateral).normalized()
vertical = lateral.cross(depth)
asym = [p - center for p in vtx]
verts = []
for i, p in enumerate(asym):
    other = asym[mirror[i]]
    mid = (p + other) * 0.5
    z = -mid.dot(vertical)
    x = (p - other).dot(lateral) * 0.5 * (0.968 - 0.12 * smooth((-z - 0.052) / 0.055))
    y = -mid.dot(depth) * 0.78
    verts.append(local(x, 0.077 + y - 0.092 * z, 0.021 + z + 0.092 * y))
mesh = bpy.data.meshes.new("Leda cheek planes")
mesh.from_pydata(verts, [], tri)
mesh.materials.append(front)
head = bpy.data.objects.new("Leda portrait", mesh)
bpy.context.collection.objects.link(head)
head.parent = rig
head.vertex_groups.new(name="Head").add(list(range(468)), 1, "REPLACE")
head.modifiers.new("Face pose", "ARMATURE").object = rig
for poly in mesh.polygons:
    poly.use_smooth = True
uv(head, lambda i: (lm[min(i, mirror[i])][0], 1 - lm[min(i, mirror[i])][1]))
b.eyes(mesh, gaze=0.536, opening=0.0046)
shadow = material("Under jaw", (0.226, 0.109, 0.079))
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
# Brown brows and a warm line of shadow between the lips.
for s in [-1, 1]:

    def brow(t):
        return local(
            s * (0.015 + 0.046 * t),
            0.085 - 0.026 * t * t,
            0.039 + 0.008 * sin(t * pi) - 0.006 * t,
        )

    tube(brow, lambda t: 0.00035 + 0.0018 * (1 - t) ** 0.51, hair[0], 17)
lip = material("Lip shadow", (0.119, 0.029, 0.021))
line = [61, 40, 37, 0, 267, 270, 291]


def mouth(t):
    x = t * (len(line) - 1)
    k = min(int(x), len(line) - 2)
    p = verts[line[k]].lerp(verts[line[k + 1]], x - k)
    return p.lerp(verts[13], 0.24) + forward * 0.0015 - Z * 0.002


tube(mouth, lambda t: 0.0003 + 0.0012 * sin(t * pi), lip, 24)
face_axes = (right, forward, up)
orb(local(0, -0.028, 0.012), (0.085, 0.092, 0.106), hair[0], 32, face_axes)
orb(local(0, -0.004, -0.019), (0.063, 0.056, 0.067), shadow, 26, face_axes)
for side in (-1, 1):
    p = local(side * 0.079, -0.007, -0.004)
    orb(p, (0.014, 0.012, 0.026), skin, 18, face_axes)
    ring(p - Z * 0.024, right * 0.005, Z * 0.009, 0.0016, brass, 16)
# Swept hairline, an offset coiled bun, rolled strands and loose temple curls.
bun = local(-0.057, -0.106, -0.011)
orb(bun, (0.070, 0.069, 0.064), hair[1], 24, face_axes)
for j in range(64):
    u = j / 64
    a = (u - 0.5) * pi * 1.65
    start = local(0.085 * sin(a), 0.087 * cos(a) - 0.014, 0.031 + 0.046 * cos(a))
    mid = local(0.106 * sin(a), -0.03, 0.073 + 0.075 * cos(a))
    end = bun + right * 0.051 * sin(a) + Z * 0.021 * cos(a)
    phase = rng.uniform(0, tau)

    def lock(t):
        return (
            start * (1 - t) ** 2
            + mid * 2 * t * (1 - t)
            + end * t * t
            + right * (0.005 * sin(15 * t + phase))
            + Z * 0.005 * sin(22 * t + phase)
        )

    tube(lock, lambda t: 0.001 + 0.009 * sin(pi * t) ** 0.55, rng.choice(hair[:5]), 25)
# Full occipital coverage and swept hair following the sitter's own hairline.
for j in range(79):
    a = (j / 78 - 0.5) * tau
    phase = rng.random() * tau

    def fall(t):
        b0 = 0.13 + (1.8 - 0.97 * cos(a) + 0.106 * sin(a * 8)) * t
        return local(
            (0.093 + 0.004 * sin(12 * t + phase)) * sin(b0) * sin(a),
            0.106 * sin(b0) * cos(a) - 0.018 + 0.004 * cos(16 * t + phase),
            0.113 * cos(b0) + 0.016 + 0.005 * sin(13 * t + phase),
        )

    tube(fall, lambda t: 0.001 + 0.009 * (1 - t**6), rng.choice(hair[:5]), 19)
for j in range(45):
    a = (j / 44 - 0.5) * 3.1
    phase = rng.random() * tau
    start = local(0.084 * sin(a), 0.081 * cos(a), 0.074 - 0.069 * abs(sin(a)) ** 3)
    mid = local(0.116 * sin(a), 0.017, 0.166 - 0.14 * abs(sin(a)) ** 2)
    end = bun + right * 0.059 * sin(a) + Z * 0.03 * cos(a)

    def sweep(t):
        return (
            start * (1 - t) ** 2
            + mid * 2 * t * (1 - t)
            + end * t * t
            + Z * 0.006 * sin(t * 22 + phase)
            + right * 0.009 * sin(t * 9 + phase)
        )

    tube(sweep, lambda t: 0.001 + 0.007 * sin(pi * t) ** 0.54, rng.choice(hair), 23)

for j in range(43):
    a = rng.uniform(0, tau)
    phase = rng.uniform(0, tau)
    axis = right * cos(a) + up * sin(a)
    normal = up * cos(a) - right * sin(a)
    radius = rng.uniform(0.024, 0.059)

    def coil(t):
        u = t * tau
        return (
            bun
            + axis * (0.032 + 0.033 * sin(u + phase))
            + normal * (radius * cos(u + phase))
            - forward * (0.062 * sin(u) + 0.009 * cos(3 * u + phase))
        )

    tube(coil, rng.uniform(0.002, 0.008), rng.choice(hair), 26)
# Part the short fringe into swept curls to soften the forehead seam.
for i in (-1, 1):
    for j in range(19):
        f = j / 18
        a = local(-0.019 + i * f * 0.032, 0.066, 0.092 + 0.015 * sin(4 * f))
        c = local(0.057 * i, 0.108 - 0.021 * f, 0.092 - 0.035 * f)
        end = local(0.078 * i, 0.043, 0.019 - 0.039 * f)

        def wisp(t):
            return (
                a * (1 - t) ** 2
                + c * 2 * t * (1 - t)
                + end * t * t
                + Z * (0.005 * sin(13 * t + j * 1.71))
                + forward * (0.004 * sin(17 * t + f * 3))
            )

        tube(
            wisp, lambda t: 0.0004 + 0.0035 * sin(t * pi) ** 0.68, hair[(j * 7) % 5], 21
        )
    for j in range(11):
        phase = rng.random() * tau

        def curl(t):
            return local(
                i * (0.061 + 0.02 * sin(2.1 * t) + 0.009 * cos(13 * t + phase)),
                0.043 - 0.023 * t + 0.007 * sin(15 * t + phase),
                0.081 - (0.112 + 0.004 * j) * t + 0.006 * sin(17 * t),
            )

        tube(
            curl,
            lambda t: (0.0038 if j < 6 else 0.0017) * (1 - t) + 0.00035,
            rng.choice(hair),
            29,
        )
b.bone = "Spine"
orb(local(0, -0.009, -0.125), (0.048, 0.057, 0.123), skin, 24, face_axes)


# Each face of the garment follows its own painting. Continuous contours
# share the same fold positions along the two seams.
def split(name, fn, pixels, n=64, k=24):
    for rev in (False, True):
        panel(
            name,
            lambda u, v: fn((u - 0.5) * pi + pi * rev, v),
            n,
            k,
            back if rev else front,
            lambda u, v: pixels(sin((u - 0.5) * pi), v, rev),
        )


def skirt(a, v):
    pleat = (
        0.012 * sin(18 * a + v * 1.7) + 0.006 * cos(31 * a - v) + 0.009 * sin(9 * a + v)
    )
    x = (0.149 + 0.155 * v + pleat * v) * sin(a)
    y = -(0.129 + 0.096 * v + pleat * v) * cos(a)
    return V(
        (x, y, 1.109 - 0.802 * v + 0.014 * sin(a * 15 + v) * v + 0.013 * cos(5 * a) * v)
    )


split(
    "Box pleats",
    skirt,
    lambda x, v, r: (312 + x * (43 + 48 * v), 202 + v * (282 if r else 277)),
    96,
    36,
)
for j in range(3):
    tube(
        lambda t: skirt(t * tau, 1 - j * 0.011),
        0.0026,
        umber if j != 1 else oxhide,
        128,
    )
for section in (-1, 1):
    for rev in (False, True):

        def layer(u, v):
            a = (0.36 + u * 1.28) * section + pi * rev
            t = v * (0.858 + 0.026 * sin(9 * a) + 0.012 * cos(14 * a))
            return skirt(a, t) + V((sin(a), -cos(a), 0)) * (
                0.009 + 0.007 * sin(28 * a) * v
            )

        panel(
            "Madder overdress",
            layer,
            36,
            32,
            back if rev else front,
            lambda u, v: (314 + section * (27 + u * 25 + v * 16), 298 + 149 * v),
        )
for rev in (False, True):

    def apron(u, v):
        a = (u - 0.5) * (1.56 - 0.39 * v) + pi * rev
        t = v * (0.747 + 0.055 * sin(4 * u) + 0.023 * cos(u * 10) + 0.012 * sin(42 * u))
        return skirt(a, t) + V((sin(a), -cos(a), 0)) * (0.016 + 0.008 * cos(31 * u + v))

    panel(
        "Torn apron",
        apron,
        56,
        32,
        back if rev else front,
        lambda u, v: (
            (314 if rev else 331) + (u - 0.5) * (56 + 15 * v),
            219 + v * (159 if rev else 171),
        ),
    )
    for j in range(54):
        u = rng.random()
        p = apron(u, 1)
        rod(
            p,
            p - Z * rng.uniform(0.004, 0.021) + X * rng.uniform(-0.004, 0.004),
            0.0013,
            linen,
            5,
        )


def bodice(a, v):
    return V(
        ((0.142 + 0.056 * v) * sin(a), -(0.119 + 0.025 * v) * cos(a), 1.042 + 0.351 * v)
    )


split("Laced bodice", bodice, lambda x, v, r: (316 + x * (39 + 14 * v), 220 - 94 * v))
for j in range(2):

    def belt(a, v):
        return V(
            (
                0.161 * sin(a),
                -0.15 * cos(a),
                1.038 + j * 0.052 + 0.049 * v + 0.017 * sin(a * 2 + j),
            )
        )

    split("Belt", belt, lambda x, v, r: (315 + x * 34, 217 - 17 * v), 48, 6)
    for t in (0, 1):
        tube(lambda u: belt(tau * u, t), 0.003, walnut, 75)
for x in (-0.024, 0.024):
    rod(V((x, -0.16, 1.074)), V((x, -0.16, 1.119)), 0.004, brass)
for z in (1.074, 1.119):
    rod(V((-0.024, -0.16, z)), V((0.024, -0.16, z)), 0.004, brass)


def cape(a, v):
    edge = (
        0.253
        + 0.082 * sin(a) ** 2
        - 0.092 * max(0, sin(a))
        - 0.133 * max(0, cos(a)) ** 6
    )
    width = (
        0.092
        + 0.188 * v**0.52
        + 0.013 * v * sin(14 * a + v * 2)
        + 0.009 * cos(a * 23) * v
    )
    return V(
        (
            width * sin(a),
            -width * 0.837 * cos(a),
            1.439 - edge * v**1.43 + 0.013 * v * cos(11 * a),
        )
    )


split(
    "Waxed cape",
    cape,
    lambda x, v, r: (311 + x * (38 + 38 * v), 101 + v * (86 if r else 69)),
    94,
    27,
)
for j in (0, 1):
    tube(
        lambda t: cape(t * tau, 1 - 0.041 * j),
        0.0037 if not j else 0.002,
        gilt if j else walnut,
        142,
    )
for j in range(42):
    a = tau * j / 42
    p = cape(a, 0.911)
    radial = V((sin(a), -cos(a), 0))
    across = V((cos(a), sin(a), 0))
    ring(
        p + radial * 0.004,
        across * 0.006,
        (Z - radial * 0.41) * 0.009,
        0.0015,
        gilt,
        12,
    )
for j in range(3):

    def hood(u, v):
        a = (u - 0.5) * 2.93
        return V(
            (
                (0.139 + 0.016 * j) * sin(a),
                0.051 + (0.109 + 0.016 * j) * cos(a) + 0.012 * sin(pi * v),
                1.454
                - 0.04 * j
                - (0.068 + 0.022 * j) * cos(a)
                - 0.063 * v
                + 0.006 * sin(15 * a),
            )
        )

    panel(
        "Folded hood",
        hood,
        58,
        14,
        back,
        lambda u, v: (314 + 81 * (u - 0.5), 96 + 16 * j + 13 * v),
    )
    tube(lambda t: hood(t, 1), 0.004, oxhide, 48)
for j in range(3):

    def collar(t):
        a = t * tau
        return V(
            (
                (0.097 - 0.006 * j) * sin(a),
                -(0.092 - 0.005 * j) * cos(a),
                1.425 + j * 0.015 + 0.017 * sin(3 * a + j) - 0.017 * cos(a),
            )
        )

    tube(collar, 0.019, madder if j == 1 else umber, 62)
    tube(lambda t: collar(t) - Z * 0.017, 0.002, oxhide, 60)
for i in (-1, 1):
    # The tabs carry the gold cloak clasp over the folds of the hood.
    start = V((0, -0.139, 1.397))

    def tab(t, v):
        return start + V(
            (
                i * (0.057 * t + 0.021 * v),
                -0.051 * t + 0.005 * sin(14 * t) - 0.018 * v,
                -0.135 * t - 0.022 * v,
            )
        )

    panel(
        "Madder tie",
        tab,
        18,
        6,
        front,
        lambda t, v: (311 + 13 * t + 5 * v, 117 + 38 * t),
    )
    tube(lambda t: tab(t, 0), 0.0025, gilt, 18)
    p = V((i * 0.047, -0.127, 1.389))
    ring(p, X * 0.013, Z * 0.013, 0.0036, brass)
    rod(p, V((0, -0.14, 1.387)), 0.003, gilt)
# Puffed sleeves, rolled cuffs and two hands with separate finger poses.
for s, (a, e, h) in arms.items():
    b.bone = "Arm." + s
    axis = (e - a).normalized()
    side = axis.cross(Y).normalized()
    ortho = side.cross(axis)

    def sleeve(u, v):
        t = tau * u
        r = (
            0.058
            + 0.007 * sin(10 * t + v * 4)
            + 0.009 * sin(3 * t - v * 6)
            + 0.009 * cos(4 * pi * v)
        ) * (0.69 + 0.31 * smooth(v * 4))
        return a.lerp(e, v) + (side * cos(t) + ortho * sin(t)) * r

    panel(
        "Gathered sleeve",
        sleeve,
        42,
        19,
        front,
        lambda u, v: (238 + 14 * sin(tau * u), 199 + 31 * v),
    )
    for j in range(2):
        tube(lambda u: sleeve(u, 1 - 0.106 * j), 0.008, linen if j else oxhide, 44)
    b.bone = "Forearm." + s
    orb(e, (0.049, 0.047, 0.051), skin)
    tube(
        lambda t: e.lerp(h, t), lambda t: 0.044 - 0.017 * t + 0.006 * sin(pi * t), skin
    )
    orb(h, (0.027, 0.027, 0.031), skin)
    if s == "1":
        d = (h - e).normalized()
        side = d.cross(Y).normalized()
        across = side.cross(d)

        def cuff(u, v):
            r = 0.039 + 0.026 * (1 - v) ** 2 + 0.003 * cos(8 * tau * u + v)
            return (
                h
                + d * (v * 0.151 - 0.132)
                + (side * cos(tau * u) + across * sin(tau * u)) * r
            )

        panel(
            "Split glove cuff",
            cuff,
            38,
            16,
            front,
            lambda u, v: (416 + 9 * cos(tau * u), 137 - 27 * v),
        )
        for f in (0, 0.51, 0.66, 0.78, 1):
            tube(lambda u: cuff(u, f), 0.0037, oxhide, 36)
        for j in range(12):
            p = cuff(0.31, 0.035 + j * 0.08)
            rod(p - X * 0.004, p + X * 0.004, 0.0014, gilt, 4)

b.bone = "Hand.-1"
palm = grip + Z * 0.022
orb(palm, (0.036, 0.022, 0.05), skin)
for i in range(4):
    start = palm + X * (i - 1.5) * 0.016

    def finger(t):
        return start + V(
            (
                0.007 * t,
                -0.012 - 0.019 * sin(t * pi * 1.21),
                -0.006 - 0.052 * t + 0.014 * t**4,
            )
        )

    tube(finger, lambda t: 0.0092 - 0.002 * t, skin, 14)
    orb(finger(1), (0.007, 0.007, 0.007), skin, 10)
tube(
    lambda t: palm + V((0.026 + 0.017 * sin(t * pi), -0.015 * t, 0.016 - 0.049 * t)),
    0.011,
    skin,
    14,
)
b.bone = "Hand.1"
wrist = arms["1"][2]
orb(wrist + V((-0.008, -0.005, 0.045)), (0.045, 0.035, 0.065), walnut)
for i in range(4):

    def talon(t):
        return wrist + V(
            (
                -0.087 * t,
                -0.025 + 0.016 * i - 0.009 * sin(pi * t),
                0.069 + 0.012 * (3 - i) + 0.021 * sin(pi * t),
            )
        )

    tube(talon, lambda t: 0.013 - 0.003 * t, walnut)
    orb(talon(1), (0.011, 0.012, 0.011), oxhide, 12)
    tube(lambda t: talon(t) - Y * 0.011, 0.0013, gilt, 14)
tube(
    lambda t: wrist + V((-0.063 * t, -0.027 - 0.011 * sin(pi * t), 0.037 + 0.036 * t)),
    0.015,
    oxhide,
)
# Leather case hangs from a pivot through the fingers, independent of the wrist.
b.bone = "Case"
bag = grip - Z * 0.218
for i in (-1, 1):
    tube(
        lambda u: grip
        + X * (0.087 * (2 * u - 1))
        + Z * (-0.113 * (2 * u - 1) ** 2)
        + Y * i * (0.011 + 0.03 * (2 * u - 1) ** 2),
        0.009,
        walnut,
        30,
    )
    for j in (-1, 1):
        ring(
            grip + V((j * 0.087, i * 0.043, -0.119)),
            X * 0.013,
            Z * 0.015,
            0.0028,
            brass,
            16,
        )


def rounded(q):
    return (1 if q > 0 else -1) * abs(q) ** 0.42


def case(u, v):
    a = tau * u
    d = pi * v
    return bag + V(
        (
            0.123 * rounded(cos(a)) * sin(d) ** 0.39,
            0.08 * rounded(sin(a)) * sin(d) ** 0.46,
            0.111 * rounded(cos(d)),
        )
    )


panel(
    "Oiled bag",
    case,
    49,
    24,
    front,
    lambda u, v: (222 + 29 * rounded(cos(tau * u)), 359 + 60 * v),
)
for t in (0.203, 0.796):
    tube(lambda u: case(u, t), 0.003, oxhide, 52)


def flap(u, v):
    return bag + V(
        (
            0.186 * (u - 0.5),
            -0.089 + 0.017 * (2 * u - 1) ** 6,
            0.096 - 0.129 * v + 0.017 * v * (2 * u - 1) ** 2,
        )
    )


panel("Lapped flap", flap, 24, 12, front, lambda u, v: (200 + 42 * u, 360 + 35 * v))
tube(lambda u: flap(u, 1), 0.004, oxhide)
rod(bag - Y * 0.094 + Z * 0.074, bag - Y * 0.094 - Z * 0.069, 0.011, walnut)
ring(bag - Y * 0.103 - Z * 0.036, X * 0.017, Z * 0.019, 0.0032, brass)
for j in range(5):
    orb(bag + V((0, -0.103, 0.056 - 0.015 * j)), (0.002, 0.002, 0.002), brass, 8)
# Cage with a domed crown and separate cradle, perch and curved brass wires.
b.bone = "Cage"
center = hook + X * 0.051 - Y * 0.031 - Z * 0.104
ring(hook - Z * 0.025, X * 0.021, Z * 0.029, 0.004, brass)
rod(hook, center, 0.006, walnut)
for j in range(15):
    a = tau * j / 15
    radius = 0.081 * (X * cos(a) + Y * sin(a))

    def bar(t):
        theta = pi * 0.5 * min(1, t / 0.318)
        return (
            center
            + radius * sin(theta)
            + Z * (0.061 * cos(theta) - 0.168 * max(0, t - 0.318) / 0.682)
        )

    tube(bar, 0.003, brass, 26)
for z, r in (
    (0.056, 0.03),
    (0.001, 0.084),
    (-0.014, 0.084),
    (-0.112, 0.084),
    (-0.145, 0.084),
    (-0.165, 0.084),
):
    ring(center + Z * z, X * r, Y * r, 0.004, oxhide if z == -0.112 else brass)
orb(center - Z * 0.169, (0.085, 0.085, 0.01), walnut, 30)
rod(center - Z * 0.093 - X * 0.082, center - Z * 0.093 + X * 0.082, 0.007, oxhide)
# A loop for the cage, two small apothecary bottles and folded scissors.
b.bone = "Spine"
rod(V((0.122, -0.095, 1.102)), hook, 0.014, walnut)
pocket = V((-0.141, -0.118, 0.94))


def purse(u, v):
    return pocket + V(
        (
            0.084 * rounded(cos(tau * u)) * sin(pi * v) ** 0.49,
            0.07 * rounded(sin(tau * u)) * sin(pi * v) ** 0.51,
            0.099 * rounded(cos(pi * v)),
        )
    )


panel(
    "Field purse",
    purse,
    32,
    18,
    front,
    lambda u, v: (271 + 19 * cos(tau * u), 241 + 51 * v),
)
for j in [-1, 1]:
    rod(
        pocket + V((0.044 * j, -0.063, 0.082)),
        pocket + V((0.043 * j, -0.072, -0.037)),
        0.007,
        walnut,
    )
    ring(pocket + V((0.044 * j, -0.073, 0.021)), X * 0.011, Z * 0.014, 0.0026, brass)
ring(V((-0.141, -0.174, 0.981)), X * 0.052, Z * 0.034, 0.0023, oxhide)
orb(V((-0.14, -0.179, 0.977)), (0.01, 0.009, 0.01), brass)
amber = material("Amber glass", (0.214, 0.064, 0.013))
amber.roughness = 0.21
for p in (V((-0.055, -0.175, 0.938)), V((0.137, -0.112, 1.073))):
    orb(p, (0.032, 0.029, 0.052), amber)
    rod(p + Z * 0.038, p + Z * 0.073, 0.015, walnut)
    ring(p + Z * 0.058, X * 0.017, Y * 0.017, 0.004, steel)
    for j in range(3):
        ring(p + Z * 0.005 * (j - 1), X * 0.032, Y * 0.029, 0.003, linen)
for i in (-1, 1):
    p = V((0.051, -0.175, 1.011))
    ring(p + X * 0.017 * i, X * 0.014, Z * 0.022, 0.0034, steel)
    rod(p + X * 0.016 * i - Z * 0.019, p - X * 0.009 * i - Z * 0.142, 0.005, steel)
orb(p - Z * 0.062, (0.006, 0.006, 0.006), brass)

# Black cap, pale cheek, barred primaries and a rust breast. The front toe
# pair curl around the upper seam of the split glove.
ink = material("Black cap", (0.011, 0.009, 0.009))
cheek = material("Cheek flash", (0.664, 0.576, 0.419))
breast = material("Buff breast", (0.394, 0.239, 0.117))
slate = material("Slate coverts", (0.066, 0.069, 0.069))
barred = material("Wing bar", (0.27, 0.254, 0.192))
b.bone = "Chickadee"
orb(bird, (0.051, 0.027, 0.027), breast, 22)
orb(bird + Z * 0.01, (0.048, 0.025, 0.021), slate)
for i in range(-2, 3):
    p = bird + V((0.031, 0.004 * i, 0.006))
    tube(
        lambda t: p + V((0.071 * t, i * 0.003 * t, -0.018 * t)),
        lambda t: 0.005 - 0.002 * t,
        slate if abs(i) < 2 else ink,
    )
for side in (-1, 1):
    foot = perch + X * 0.011 * side - Z * 0.007
    rod(foot, bird + X * 0.009 * side, 0.0024, ink)
    for j in (-1, 1):
        tube(
            lambda t: foot + V((side * 0.006 * t, 0.011 * t * j, -0.008 * t * t)),
            0.0016,
            ink,
            9,
        )
b.bone = "Bird head"
p = bird + V((-0.032, 0, 0.021))
orb(p, (0.024, 0.021, 0.023), ink)
for side in (-1, 1):
    orb(p + V((-0.003, 0.013 * side, -0.004)), (0.019, 0.009, 0.01), cheek)
    orb(p + V((-0.011, 0.018 * side, 0.003)), (0.0045, 0.0045, 0.0045), ink, 12)
    orb(p + V((-0.013, 0.022 * side, 0.0045)), (0.0013, 0.001, 0.0012), cheek, 8)
tube(
    lambda t: p - X * (0.018 + 0.024 * t) - Z * 0.002 * t,
    lambda t: 0.008 * (1 - t) + 0.0006,
    ink,
)
for side in (-1, 1):
    b.bone = "Wing." + str(side)
    hinge = bird + Y * 0.017 * side + Z * 0.012
    # Folded primaries point back at rest and fan out on the forward stroke.
    for i in range(10):

        def feather(u, v):
            width = 0.007 * sin(pi * v) ** 0.58
            return hinge + V(
                (
                    v * (0.077 - 0.004 * i) + width * cos(tau * u),
                    side * (0.007 * v + 0.003 * sin(tau * u) * sin(pi * v)),
                    0.007 * sin(v * pi) - 0.0032 * i * v + width * sin(tau * u),
                )
            )

        b.grid("Primary", feather, 8, 12, barred if i % 4 == 1 else slate)
    orb(hinge + V((0.023, 0.004 * side, -0.003)), (0.031, 0.008, 0.011), slate)

finish(body, rig, None)
# Blend skirt panels and apron together from the waist down, with each
# side following its own leg on the stride. The case and cage stay rigid.
for v in body.data.vertices:
    if not any(body.vertex_groups[g.group].name == "Spine" for g in v.groups):
        continue
    x, y, z = v.co
    sway = smooth((1.02 - z) / 0.647)
    u = min(6, max(0, 3 + x * 9.8))
    i = min(5, int(u))
    f = u - i
    spine = smooth((z - 0.898) / 0.159)
    bind(
        v,
        {
            "Root": (1 - sway) * (1 - spine),
            "Spine": (1 - sway) * spine,
            f"Rear drape.{i}": sway * (1 - f),
            f"Rear drape.{i+1}": sway * f,
        },
    )


def pose(name, t, p, key, beat):
    walk = name == "Move"
    stride = sin(p) * walk
    breathe = sin(p) * (name == "Idle")
    tuck = beat("Attack", 0, 0.225, 0.25, 0.394)
    cast = beat("Attack", 0.238, 0.409, 0.491, 0.813)
    follow = beat("Attack", 0.393, 0.632, 0.673, 0.933)
    step = beat("Attack", 0.177, 0.395, 0.685, 0.991)
    hurt = beat("Hit", 0, 0.174, 0.233, 0.804)
    guard = beat("Hit", 0.105, 0.366, 0.519, 0.983)
    lift = beat("Victory", 0.054, 0.347, 0.54, 0.889)
    greet = beat("Victory", 0.497, 0.72)
    bow = beat("Yield", 0.031, 0.84)
    lower = beat("Yield", 0.33, 0.948)
    shift = (
        X * (0.025 * stride - 0.049 * cast - 0.036 * hurt)
        + Y * (0.056 * tuck - 0.119 * cast + 0.077 * hurt)
        + Z
        * (
            0.008 * breathe
            - 0.021 * stride**2
            - 0.044 * tuck
            - 0.027 * cast
            - 0.042 * hurt
            + 0.012 * lift
            - 0.136 * bow
        )
    )
    twist = (
        0.064 * stride
        + 0.029 * breathe
        + 0.236 * tuck
        - 0.402 * cast
        + 0.14 * follow
        + 0.207 * hurt
        - 0.125 * greet
    )
    tilt = -0.092 * tuck + 0.178 * cast - 0.149 * hurt - 0.085 * lift + 0.237 * bow
    spine = (
        Q(X, tilt)
        @ Q(Z, twist)
        @ Q(Y, -0.027 * stride - 0.083 * hurt + 0.057 * cast + 0.071 * bow)
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            0.099 * breathe
            - 0.55 * twist
            - 0.481 * cast
            - 0.181 * follow
            + 0.18 * greet
            - 0.16 * guard,
        )
        @ Q(
            X,
            0.038 * breathe
            + 0.096 * tuck
            - 0.047 * cast
            + 0.151 * follow
            + 0.149 * guard
            - 0.114 * lift
            + 0.063 * greet
            + 0.33 * lower,
        ),
    )
    # Place the raised glove under the bird on landing. Avoid a second
    # translation at release by describing the flight in the glove frame.
    arm = (
        Q(
            X,
            -0.068 * stride
            + 0.123 * tuck
            + 0.409 * cast
            - 0.178 * guard
            + 0.052 * lift
            - 0.23 * bow,
        )
        @ Q(Y, 0.15 * tuck - 0.203 * cast - 0.078 * hurt - 0.21 * lift + 0.226 * bow)
        @ Q(Z, -0.32 * cast - 0.35 * guard)
    )
    fore = Q(
        X,
        0.068 * breathe
        - 0.316 * tuck
        + 0.676 * cast
        + 0.22 * guard
        - 0.093 * lift
        + 0.312 * bow,
    ) @ Q(Z, 0.172 * cast - 0.173 * guard)
    wrist = Q(X, 0.103 * tuck - 0.152 * cast - 0.067 * lift - 0.16 * bow) @ Q(
        Y, 0.188 * tuck - 0.13 * cast - 0.134 * guard + 0.124 * greet
    )
    key("Arm.1", arm)
    key("Forearm.1", fore)
    key("Hand.1", wrist)
    glove = spine @ arm @ fore @ wrist
    open_wing = beat("Attack", 0.227, 0.329, 0.82, 0.938) + beat(
        "Victory", 0.096, 0.227, 0.419, 0.572
    )
    out = beat("Attack", 0.299, 0.54, 0.541, 0.879)
    bank = beat("Attack", 0.394, 0.621, 0.655, 0.884)
    flap = open_wing * sin(p * (7 if name == "Attack" else 6))
    path = V(
        (
            -0.181 * out - 0.237 * bank,
            -1.02 * out,
            0.202 * open_wing - 0.431 * out + 0.023 * flap,
        )
    )
    turn = (
        Q(Z, 1.42 * out + 1.76 * bank)
        @ Q(Y, -0.257 * out + 0.209 * bank + 0.095 * breathe)
        @ Q(X, -0.551 * bank + 0.066 * flap)
    )
    key("Chickadee", glove.inverted() @ turn, glove.inverted() @ path)
    key(
        "Bird head",
        Q(Z, 0.41 * breathe - 0.21 * stride + 0.32 * bank - 0.45 * greet + 0.28 * hurt)
        @ Q(Y, 0.18 * breathe + 0.22 * guard - 0.35 * lower + 0.13 * flap),
    )
    for side in (-1, 1):
        key(
            "Wing." + str(side),
            Q(X, side * (1.03 * flap + 0.21 * open_wing))
            @ Q(Z, side * (1.34 * open_wing + 0.045 * breathe + 0.165 * hurt)),
        )
    carrying = Q(
        X, 0.147 * stride - 0.203 * tuck + 0.328 * cast - 0.111 * hurt - 0.131 * bow
    ) @ Q(Y, 0.16 * cast + 0.115 * hurt + 0.166 * bow)
    elbow = Q(
        X,
        -0.061 * breathe - 0.139 * stride - 0.239 * guard - 0.156 * lift - 0.224 * bow,
    )
    hand = Q(Z, 0.096 * stride + 0.217 * hurt + 0.141 * bow)
    key("Arm.-1", carrying)
    key("Forearm.-1", elbow)
    key("Hand.-1", hand)
    drag = (
        0.119 * stride
        + 0.097 * tuck
        - 0.276 * cast
        + 0.234 * follow
        - 0.18 * hurt
        + 0.182 * guard
        - 0.193 * bow
    )
    key(
        "Case",
        (spine @ carrying @ elbow @ hand).inverted()
        @ Q(X, drag)
        @ Q(Y, 0.156 * cast + 0.143 * hurt + 0.122 * bow)
        @ Q(Z, 0.28 * twist),
    )
    key(
        "Cage",
        spine.inverted()
        @ Q(X, 0.055 * breathe + 0.084 * stride + 0.63 * drag)
        @ Q(Y, -0.1 - 0.129 * cast - 0.24 * guard - 0.063 * lift)
        @ Q(Z, twist * 0.67 + 0.182 * follow),
    )
    for j in range(7):
        bias = (j - 3) / 3
        swing = bias * (0.14 * cos(p) * walk + 0.064 * step)
        key(
            f"Rear drape.{j}",
            Q(X, swing + 0.067 * drag + 0.05 * bow)
            @ Q(Z, 0.18 * twist + 0.019 * stride),
        )
    # The ankle solves stay parallel to the floor during the plant phase.
    for s, (a, k, h) in legs.items():
        sign = int(s)
        lead = step if sign < 0 else 0
        toe = 0.079 * max(0, sign * stride) ** 2 + 0.222 * lead * (1 - lead)
        target = (
            h - a - shift + Y * (0.126 * sign * cos(p) * walk - 0.157 * lead) + Z * toe
        )
        upper = k - a
        lower = h - k
        unit = target.normalized()
        extension = unit * max(0, target.length - upper.length - lower.length + 0.0001)
        target -= extension
        plane = (upper - unit * upper.dot(unit)).normalized()
        length = (
            upper.length_squared - lower.length_squared + target.length_squared
        ) / (2 * target.length)
        knee = (
            unit * length
            + plane * max(0, upper.length_squared - length * length) ** 0.5
        )
        femur = upper.rotation_difference(knee)
        calf = lower.rotation_difference(target - knee)
        key("Thigh." + s, femur, extension)
        key("Shin." + s, femur.inverted() @ calf)
        key("Foot." + s, calf.inverted())


bake(rig, (84, 28, 52, 16, 56, 42), pose)
