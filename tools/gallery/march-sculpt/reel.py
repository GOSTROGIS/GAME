"""Solvi Reel, lift cable splicer. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
import bmesh
from pathlib import Path
from math import sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/solvi_reel"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Solvi Reel" and len(body.data.vertices) == 25405
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj != body:
        bpy.data.objects.remove(obj, do_unlink=True)


def ease(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)


hip = V((0, 0.006, 1.02))
face = V((0.005, -0.021, 1.696))
body.data.clear_geometry()
body.data.materials.clear()
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(name, start, end, parent):
    bone = bones.get(name) or bones.new(name)
    bone.use_connect = False
    bone.head = start
    bone.tail = end
    bone.parent = bones[parent] if parent else None


joint("Root", hip - Z * 0.169, hip, None)
joint("Spine", hip, V((0, 0.001, 1.505)), "Root")
joint("Head", face - Z * 0.083, face + Z * 0.082, "Spine")
legs = {}
for side in (-1, 1):
    s = "." + str(side)
    ankle = V((side * 0.195, -side * -0.113, 0.13))
    start = hip + X * 0.109 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.121
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)


arms = {}
names = ["Thumb", "Index", "Middle", "Ring", "Little"]
digits = {}
# Cable reel carried across the shoulder. Knuckles fold over the
# inboard flange. The bare fingertips of the free hand remain open.
hub = V((-0.367, 0.028, 1.223))
axle = V((0.948, -0.318, 0)).normalized()
tangent = Z.cross(axle)


def wheel(ax, angle, r):
    return hub + axle * ax + (Z * cos(angle) - tangent * sin(angle)) * r


grip = wheel(0.127, 0.104, 0.335)
mouth = wheel(-0.029, pi / 2, 0.283)
for side in (-1, 1):
    s = "." + str(side)
    a = V((side * 0.181, 0, 1.458 - 0.004 * side))
    if side < 0:
        e = V((-0.361, 0.227, 1.597))
        w = wheel(-0.01, 0.019, 0.375)
        rows = [
            [
                wheel(0.062 + i * 0.023, 0.154 + 0.068 * i, r)
                for i, r in enumerate((0.358, 0.357, 0.351, 0.337))
            ]
        ]
        for j in range(4):
            rows.append(
                [
                    wheel(x, 0.151 - 0.062 * j + 0.041 * t, r)
                    for t, x, r in [
                        (0, 0.078, 0.376),
                        (0.34, 0.115, 0.366),
                        (0.67, 0.149, 0.351),
                        (1, 0.163, 0.326),
                    ]
                ]
            )
    else:
        e = V((0.298, -0.021, 1.151))
        w = V((0.371, -0.147, 0.906))
        rows = [
            [
                w + V(v)
                for v in [
                    (-0.018, -0.024, -0.018),
                    (-0.037, -0.043, -0.031),
                    (-0.058, -0.049, -0.058),
                    (-0.065, -0.043, -0.081),
                ]
            ]
        ]
        for j in range(4):
            rows.append(
                [
                    w
                    + V(
                        (
                            -0.004 - 0.03 * t**2 - 0.008 * t * j,
                            -0.037 + 0.023 * j + 0.012 * t,
                            -0.061 - (0.077 - 0.009 * abs(j - 1)) * t,
                        )
                    )
                    for t in (0, 0.333, 0.667, 1)
                ]
            )
    c = rows[2][0]
    arms[side] = a, e, w, c
    digits[side] = rows
    joint("Arm" + s, a, e, "Spine")
    joint("Forearm" + s, e, w, "Arm" + s)
    joint("Hand" + s, w, c, "Forearm" + s)
    for label, row in zip(names, rows):
        joint(label + s, row[0], row[-1], "Hand" + s)
    joint("Hem" + s, hip + X * 0.094 * side, hip + X * 0.248 * side - Z * 0.451, "Root")
joint("Implement", grip, hub, "Hand.-1")
joint("Spool", hub, hub + axle * 0.19, "Implement")
for i in range(12):
    joint(
        "Wire." + str(i),
        mouth - Z * (i * 0.045),
        mouth - Z * ((i + 1) * 0.045),
        "Implement",
    )
joint("Eye", mouth - Z * 0.54, mouth - Z * 0.65, "Wire.11")
joint("Rag", V((-0.149, -0.182, 1.092)), V((-0.202, -0.234, 0.746)), "Root")
joint("Keys", V((0.212, -0.063, 1.074)), V((0.292, -0.041, 0.623)), "Root")


def braid(t):
    return V(
        (
            0.054 + 0.054 * sin(t * 4),
            0.098 + 0.144 * sin(0.396 * pi * t),
            1.667 - 0.478 * t,
        )
    )


for i in range(4):
    joint(
        "Braid." + str(i),
        braid(i / 4),
        braid((i + 1) / 4),
        "Spine" if not i else "Braid." + str(i - 1),
    )
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(966)
front = paint("Harbour", folder / "march-concepts/solvi_reel.webp")
back = paint("Quayside", folder / "march-back-paintings/solvi_reel-rear.webp")
# Rough flax and sun-worn skin retain the painted value range under
# the courtyard key. Avoid a second, glossy highlight on the nose.
for paintmat in (front, back):
    shader = paintmat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = 0.899
    shader.inputs["Specular IOR Level"].default_value = 0.194
night = material("Dark umber", (0.041, 0.019, 0.012))
iron = material("Iron", (0.065, 0.043, 0.031))
iron.metallic = 0.64
brass = material("Hook", (0.384, 0.214, 0.091))
brass.metallic = 0.47
hemp = material("Thread", (0.211, 0.133, 0.076))
knot = material("Calfskin", (0.089, 0.042, 0.026))
wood = material("Oak", (0.226, 0.108, 0.047))
pale = material("Worn edge", (0.323, 0.188, 0.091))
flesh = material("Windburn", (0.238, 0.107, 0.055))


def sphere(p, r, mat, n=14):
    return b.grid(
        "Form",
        lambda u, v: p
        + V(
            (
                r[0] * cos(tau * u) * sin(pi * v),
                r[1] * sin(tau * u) * sin(pi * v),
                r[2] * cos(pi * v),
            )
        ),
        n,
        n // 2,
        mat,
    )


def tube(fn, r, mat, n=22):
    radius = r if callable(r) else lambda t: r
    # Tapered hair is only a few pixels wide in portrait views.
    # Retain the arc, but use three faces around the smallest fibres.
    hair = mat.name.startswith("Smoked oak")
    if radius(0.5) > 0.007 and not hair:
        b.tube("Cord", fn, radius, mat, n)
        return
    # A separate, lighter cross section for individual stitches and
    # flyaway hair. Transport each section to avoid twisting the seam.
    sides = 4 if radius(0.5) < 0.003 else 5
    if hair:
        sides = 3 if radius(0.5) < 0.0027 else 4
    n = max(3, round((0.366 if hair else 0.556) * n))
    axes = []
    for i in range(n + 1):
        t = i / n
        direction = (fn(t + 0.0001) - fn(t - 0.0001)).normalized()
        if direction.length < 0.001:
            direction = Z
        x = (
            previous.rotation_difference(direction) @ x
            if i
            else direction.orthogonal().normalized()
        )
        axes.append((x, x.cross(direction)))
        previous = direction

    def fibre(t, v):
        x, y = axes[round(n * t)]
        return fn(t) + radius(t) * (x * cos(v * tau) + y * sin(v * tau))

    b.grid("Fibre", fibre, n, sides, mat)


def loop(p, x, z, r, mat, n=28):
    tube(lambda u: p + x * cos(u * tau) + z * sin(u * tau), r, mat, n)


def cloth(fn, n, m, mat, texture):
    obj = b.grid("Woven panel", fn, n, m, mat)
    uv(obj, lambda i: texture((i % (n + 1)) / n, (i // (n + 1)) / m))
    return obj


def bind(v, weights):
    for i in [g.group for g in v.groups]:
        body.vertex_groups[i].remove([v.index])
    # Normalize after pruning the negligible overlap at the hips.
    ranked = sorted(weights.items(), key=lambda pair: -pair[1])[:4]
    total = sum(w for name, w in ranked)
    for name, w in ranked:
        if w > 0:
            group = body.vertex_groups.get(name) or body.vertex_groups.new(name=name)
            group.add([v.index], w / total, "REPLACE")


# Correct the artist's lifted chin and three-quarter view in landmark
# space first. Preserve the natural eye cant and irregular cheek shapes.
lm = json.loads((source / "face-landmarks.json").read_text())[:468]
ps = [V((u, 0.9 * d, -v)) for u, v, d in lm]
mid = (ps[33] + ps[263]) * 0.5
xaxis = (ps[263] - ps[33]).normalized()
out = (ps[152] - ps[10]).cross(xaxis).normalized()
vertical = out.cross(xaxis)
fitted = []
for v in ps:
    d = (v - mid) * 2.341
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x *= 0.981 - 0.164 * ease((-z - 0.038) / 0.041)
    z *= 1.043
    y -= 0.005 * ease((y - 0.023) / 0.023)
    fitted.append([0.5 + x, 0.5 - z, -y / 0.83])
# Extend the visible cheek onto the far side. Reconstruct landmark
# pairs by walking the symmetric triangles from the eye corners.
from collections import defaultdict

edges = defaultdict(set)
template = bpy.data.objects.get("Measured portrait facial musculature")
if not template:
    with bpy.data.libraries.load(str(folder / "alma_tern.blend")) as (_, dst):
        dst.objects = ["Measured portrait facial musculature"]
    template = dst.objects[0]
for f in template.data.polygons:
    if max(f.vertices) >= 468:
        continue
    x, y, z = f.vertices
    for a, b0, c in [(x, y, z), (y, z, x), (z, x, y)]:
        edges[a, b0].add(c)
        edges[b0, a].add(c)
bpy.data.objects.remove(template, do_unlink=True)
mirror = {
    i: i
    for i in [
        10,
        151,
        9,
        8,
        168,
        6,
        197,
        195,
        5,
        4,
        1,
        19,
        94,
        2,
        164,
        0,
        13,
        14,
        17,
        152,
        199,
        200,
        11,
        12,
        15,
        16,
        18,
        175,
    ]
}
for a, c in [
    (33, 263),
    (133, 362),
    (159, 386),
    (145, 374),
    (61, 291),
    (234, 454),
    (127, 356),
    (109, 338),
]:
    mirror[a] = c
    mirror[c] = a
while len(mirror) < 468:
    n = len(mirror)
    for (a, b0), cs in list(edges.items()):
        if a not in mirror or b0 not in mirror:
            continue
        ds = edges[mirror[a], mirror[b0]]
        l = cs - mirror.keys()
        r = ds - mirror.keys()
        if len(l) == len(r) == 1 and l != r:
            i, j = l.pop(), r.pop()
            mirror[i] = j
            mirror[j] = i
    assert n < len(mirror)
for i, j in mirror.items():
    if i == j:
        fitted[i][0] = 0.5
    elif fitted[i][0] < fitted[j][0]:
        x = (1 - fitted[i][0] + fitted[j][0]) * 0.5
        fitted[i][0] = 1 - x
        fitted[j][0] = x
        for k in (1, 2):
            avg = (fitted[i][k] + fitted[j][k]) / 2
            for m in (i, j):
                fitted[m][k] = 0.88 * avg + 0.12 * fitted[m][k]


# The portrait looks over the distant quay. Fit both lids to
# the measured canthi and draw the iris on the curved cornea, with
# a darker limbal ring, tiny amber spokes and a high catchlight.
def keen(mesh, offset=0, gaze=0.531, opening=0.00441):
    white = bpy.data.materials["Warm sclera"]
    iris = bpy.data.materials["Hazel"]
    ink = bpy.data.materials["Lash charcoal"]
    glint = bpy.data.materials["Catchlight"]
    rim = bpy.data.materials["Lid rose"]
    fleck = material("Iris gold", (0.129, 0.061, 0.024))
    for side, ids in ((-1, (33, 133)), (1, (362, 263))):
        p, q = [mesh.vertices[i].co.copy() for i in ids]
        x = (q - p).normalized()
        normal = x.cross(Z).normalized()
        vertical = normal.cross(x)
        p += normal * 0.00309
        q += normal * 0.00309

        def surface(t, v):
            return (
                p.lerp(q, t)
                + normal * (0.0013 + 0.0042 * sin(pi * t) * (1 - 0.33 * v * v))
                + vertical
                * (0.00083 + 0.00081 * sin(pi * t) + opening * sin(pi * t) * v)
            )

        b.grid("Cornea", lambda t, v: surface(t, 2 * v - 1), 29, 13, white)

        def disk(a, r, d):
            u = gaze + (r * cos(a)) / (p - q).length
            h = max(-1, min(1, (r * sin(a) + 0.00054) / (opening * sin(pi * u))))
            return surface(u, h) + normal * d

        for m, r, d in (
            (ink, 0.00567, 0.00015),
            (iris, 0.00496, 0.00028),
            (ink, 0.00297, 0.00045),
        ):
            b.grid("Iris", lambda t, v: disk(t * tau, r * v, d), 27, 6, m)
        for i in range(18):
            tube(
                lambda t: disk(
                    i * tau / 18 + 0.044 * sin(t * pi), 0.00281 + 0.00144 * t, 0.000344
                ),
                0.000141,
                fleck,
                5,
            )
        sphere(disk(2.344, 0.00257, 0.00053), (0.00074,) * 3, glint, 8)
        for sign in (-1, 1):
            tube(
                lambda t: surface(t, sign) + vertical * sign * 0.00069,
                lambda t: 0.00039 + 0.00098 * sin(t * pi),
                rim,
                27,
            )
        tube(
            lambda t: surface(t, 1) + normal * 0.00119,
            lambda t: 0.00027 + 0.00062 * sin(pi * t),
            ink,
            29,
        )
        for i in range(9):
            f = 0.041 + 0.036 * i if side < 0 else 0.959 - 0.036 * i
            pt = surface(f, 1) + normal * 0.0011
            tube(
                lambda t: pt
                + normal * t * 0.00173
                + side * x * 0.00271 * t
                + vertical * 0.00151 * t * t,
                lambda t: 0.00041 * (1 - t),
                ink,
                6,
            )


b.eyes = keen
with tempfile.TemporaryDirectory() as tmp:
    coords = Path(tmp) / "portrait.json"
    coords.write_text(json.dumps(fitted))
    loc, right, forward, up, points, skin = fit_face(
        folder,
        "solvi_reel",
        rig,
        b,
        front,
        face,
        0.153,
        -0.318,
        1,
        False,
        0.512,
        0.00383,
        landmarks=coords,
    )
for name, rgb, rough in [
    ("Warm sclera", (0.306, 0.204, 0.158), 0.72),
    ("Hazel", (0.022, 0.049, 0.041), 0.47),
    ("Lid rose", (0.237, 0.099, 0.059), 0.804),
    ("Shadowed sienna", (0.23, 0.094, 0.046), 0.879),
]:
    mat = bpy.data.materials[name]
    mat.diffuse_color = (*rgb, 1)
    mat.roughness = rough
portrait_mesh = bpy.data.objects["Measured portrait"].data


# The centre of the chin was almost outside the painting. Keep it
# away from the dark background pixels and let its highlight roll
# into the jaw instead of mirroring the shadow under the lower lip.
def face_uv(i):
    u, v, d = lm[mirror[i] if fitted[i][0] > 0.5 else i]
    lower = ease((627 * v - 61) / 4.5)
    middle = ease((627 * u - 335) / 12)
    return (
        u + 0.011 * ease((332 - 627 * u) / 12) - 0.0085 * lower * middle,
        v - 0.0017 * lower * middle,
    )


for l in portrait_mesh.loops:
    u, v = face_uv(l.vertex_index)
    portrait_mesh.uv_layers.active.data[l.index].uv = (u, 1 - v)
bpy.data.objects.remove(bpy.data.objects["Mandible return"], do_unlink=True)


def px(x, y):
    return x / 627, 1 - y / 627


# Turn the entire portrait boundary back into one continuous skull,
# including the underside of the jaw. Register a second cheek sample
# to tint the skin behind the ears and under the hair.
rim = [
    10,
    338,
    297,
    332,
    284,
    251,
    389,
    356,
    454,
    323,
    361,
    288,
    397,
    365,
    379,
    378,
    400,
    377,
    152,
    148,
    176,
    149,
    150,
    136,
    172,
    58,
    132,
    93,
    234,
    127,
    162,
    21,
    54,
    103,
    67,
    109,
]


def skull(t, v):
    idx = round(36 * t) % 36
    a = idx * tau / 36
    p = points[rim[idx]]
    x = 0.082 * sin(a) * (1 - 0.078 * max(0, -cos(a)))
    z = 0.009 + 0.106 * cos(a)
    if v <= 0.386:
        f = v / 0.386
        return (
            p.lerp(loc(x, -0.016, z), f)
            + up * (0.007 * cos(a) * sin(pi * f))
            + right * (0.004 * sin(a) * sin(pi * f))
        )
    q = (v - 0.386) / 0.614 * pi * 0.5
    return loc(x * cos(q), -0.016 - 0.097 * sin(q), z * cos(q) + 0.017 * sin(q))


# Bake a cylindrical transition in linear colour. A single forward
# projection would drag eyebrow and ear pixels all around her skull.
import numpy as np


def plate(mat):
    image = next(n.image for n in mat.node_tree.nodes if n.type == "TEX_IMAGE")
    a = np.empty(len(image.pixels), dtype=np.float32)
    image.pixels.foreach_get(a)
    a = a.reshape(627, 627, 4)[::-1, :, :3]
    a = np.where(a < 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)

    def sample(x, y):
        i, j = x.astype(int), y.astype(int)
        u, v = (x - i)[..., None], (y - j)[..., None]
        return (a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (
            a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u
        ) * v

    return sample


def smoothstep(a):
    a = np.clip(a, 0, 1)
    return a * a * (3 - 2 * a)


width, height = 576, 224
t, v = np.meshgrid(np.linspace(0, 1, width), np.linspace(0, 1, height))
a = t * tau
rc = np.array([face_uv(i) for i in rim + [rim[0]]])
u, y = [np.interp(t * 36, np.arange(37), col) * 627 for col in rc.T]
edge = plate(front)(u, y)
# Wrap a strip across the temple. Sample the upper cheek in a radial
# fan and scatter fine mottling under the parietal ridge.
r = smoothstep((v - 0.321) / 0.679)
x = 334 - 5 * np.sin(a) * np.cos(r * pi / 2) + 4 * np.sin(5 * v + a) * np.sin(v * pi)
z = 51 - 3 * np.cos(a) * np.cos(r * pi / 2) + 2 * np.sin(10 * a + 7 * v) * (1 - r)
rear = plate(front)(x, z)
# Retain the muted shading of the cheeks, without carrying
# highlights in the portrait into long stripes across the crown.
rng0 = np.random.default_rng(229)
noise = rng0.normal(1, 0.065, (height, width, 1))
tone = 0.53 + 0.45 * np.cos(a) * np.cos(r * pi * 0.5) + 0.14 * r
reddening = 0.025 * np.sin(19 * t + 7 * v) * np.cos(a * 3 - 31 * v)
side = np.array([0.244, 0.114, 0.069]) * (
    0.85 + 0.28 * tone[..., None] + reddening[..., None]
)
# Diffuse the extreme highlights into the scalp over the first
# centimetre while matching the colour of the cut edge exactly.
soft = edge.copy()
for _ in range(4):
    soft = 0.15 * np.roll(soft, 5, 1) + 0.7 * soft + 0.15 * np.roll(soft, -5, 1)
edge = edge + (soft - edge) * smoothstep(v / 0.061)[..., None]
blend = smoothstep(v / 0.119)[..., None]
amount = smoothstep((v - 0.26) / 0.55)[..., None]
mix = side + (0.108 + 0.102 * amount) * (np.minimum(rear, 0.33) - side)
pixels = (edge * (1 - blend) + mix * blend) * (
    1 + (noise - 1) * np.sin(v * pi)[..., None] ** 0.5
)
tex = bpy.data.images.new("Temple", width, height, alpha=False)
rgba = np.ones((height, width, 4), dtype=np.float32)
rgba[:, :, :3] = np.clip(1.055 * np.maximum(pixels, 0) ** (1 / 2.4) - 0.055, 0, 1)
tex.pixels.foreach_set(rgba.ravel())
tex.update()
tex.pack()
scalp = front.copy()
scalp.name = "Warm temple"
next(n for n in scalp.node_tree.nodes if n.type == "TEX_IMAGE").image = tex
shell = cloth(
    skull,
    36,
    33,
    scalp,
    lambda t, v: ((t * (width - 1) + 0.5) / width, (v * (height - 1) + 0.5) / height),
)
bpy.ops.object.select_all(action="DESELECT")
face_obj = bpy.data.objects["Measured portrait"]
bpy.context.view_layer.objects.active = face_obj
for o in [shell, face_obj]:
    o.select_set(True)
bpy.ops.object.join()
bm = bmesh.new()
bm.from_mesh(face_obj.data)
bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.000001)
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
# Soften only the join, retaining the characteristic bony brow.
bm.verts.ensure_lookup_table()
for i in range(4):
    bmesh.ops.smooth_vert(
        bm,
        verts=[bm.verts[k] for k in rim] + list(bm.verts)[468:686],
        factor=0.492,
        use_axis_x=True,
        use_axis_y=True,
        use_axis_z=True,
    )
bm.to_mesh(face_obj.data)
bm.free()
umber = material("Charcoal stubble", (0.041, 0.021, 0.013))
grey = material("Pewter grey", (0.113, 0.084, 0.066))
rose = material("Chapped lip", (0.208, 0.064, 0.045))
for side in (-1, 1):
    p = loc(0.078 * side, -0.003, -0.016)
    sphere(p, (0.013, 0.022, 0.033), flesh, 19)
    sphere(p + right * 0.011 * side, (0.004, 0.014, 0.019), rose, 14)
    loop(p + right * 0.008 * side, forward * 0.019, up * 0.027, 0.0048, skin, 24)
    tube(
        lambda t: p
        + right * 0.013 * side
        + forward * (0.002 + 0.008 * sin(t * pi))
        + up * (0.021 * t - 0.009),
        0.0032,
        flesh,
        13,
    )
    sphere(p + right * 0.006 * side - Z * 0.026, (0.01, 0.01, 0.012), skin, 11)
    row = [
        points[idx]
        for idx in ([70, 63, 105, 66, 107] if side < 0 else [300, 293, 334, 296, 336])
    ]

    def brow(t):
        idx = min(3, max(0, int(t * 4)))
        return (
            row[idx].lerp(row[idx + 1], 4 * t - idx)
            + forward * 0.0032
            - up * (0.004 + 0.002 * t - 0.003 * sin(t * pi))
        )

    tube(brow, lambda t: 0.0004 + 0.00237 * sin(2.92 * t), umber, 21)
    for j in range(16):
        p = brow(0.043 + j * 0.056)
        tube(
            lambda t: p
            + up * 0.004 * (t - 0.39)
            + right * side * 0.005 * t
            + forward * 0.002,
            0.00054,
            umber,
            5,
        )
for ids, mat in [
    ([61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291], skin),
    ([61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291], rose),
]:

    def lip(t):
        i = min(9, max(0, int(10 * t)))
        return points[ids[i]].lerp(points[ids[i + 1]], 10 * t - i)

    tube(lip, lambda t: 0.0011 * sin(t * pi), mat, 28)
seam = [points[i] for i in (61, 78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308, 291)]


def crease(t):
    i = max(0, min(11, int(12 * t)))
    return seam[i].lerp(seam[i + 1], 12 * t - i) + forward * 0.0026


tube(crease, lambda t: 0.0011 * sin(t * pi), night, 27)
b.bone = "Spine"


# Shape the sternomastoid ridges from the clavicles to just behind
# the ears. Tuck the nape inside the occiput and blend the neck
# into the head joint across its full range of rotation.
def neck(t, v):
    a = tau * t
    f = ease((v - 0.367) / 0.633)
    d = 0.153 * f
    upper = ease((v - 0.764) / 0.236)
    ridges = (
        0.009
        * sin(pi * v) ** 2
        * (max(0, cos(abs((a + pi) % tau - pi) - (0.173 + 1.466 * v)))) ** 27
    )
    r = 0.048 + 0.054 * (1 - v) ** 2 + 0.009 * f - 0.031 * upper + ridges
    front = (r + 0.005) * cos(a)
    return V(
        (
            0.009 * f + r * sin(a) * cos(d) + front * sin(d),
            -0.023 * f + r * sin(a) * sin(d) - front * cos(d) + 0.014 * (1 - v),
            1.437 + 0.267 * v,
        )
    )


cloth(neck, 60, 31, front, lambda t, v: px(345 + 6 * cos(t * tau + v), 95 - 14 * v))
b.bone = "Head"
curls = [
    material(f"Smoked oak {i}", c)
    for i, c in enumerate(
        [
            (0.038, 0.013, 0.004),
            (0.089, 0.024, 0.006),
            (0.149, 0.039, 0.011),
            (0.181, 0.069, 0.023),
            (0.229, 0.097, 0.031),
        ]
    )
]
berry = material("Madder", (0.149, 0.029, 0.018))
dye = material("Vermilion", (0.284, 0.071, 0.041))
gold = material("Filigree", (0.429, 0.216, 0.057))
gold.metallic = 0.746


def arc(a, h, c, t):
    return a.lerp(h, t).lerp(h.lerp(c, t), t)


def lock(fn, r, i, n):
    tube(
        fn,
        lambda t: r * (0.171 + 0.829 * ease(t / 0.137)) * (1 - 0.929 * t),
        curls[i],
        n,
    )
    tube(
        lambda t: fn(t) + right * 0.002 * sin(14 * t + i) + Z * 0.003,
        lambda t: r * 0.261 * (1 - t),
        curls[(i + 2) % 5],
        n,
    )


def cap(a, v, r=0):
    p = v * (1.836 - 0.939 * cos(a) + 0.032 * cos(7 * a))
    return loc(
        (0.1 + r) * sin(a) * sin(p),
        (0.116 + r) * cos(a) * sin(p) - 0.014,
        0.011 + (0.12 + r) * cos(p),
    )


b.grid("Hair", lambda t, v: cap(t * tau, v), 43, 17, curls[0])
bun = braid(0)
for side in (-1, 1):
    for i in range(24):
        u = i / 23
        a = side * (0.02 + 1.887 * u + 0.043 * cos(24 * i))

        def swept(t):
            if t < 0.671:
                f = t / 0.671
                return cap(
                    a + (side * 2.77 - a) * f,
                    1 - (0.86 - 0.711 * u) * sin(pi * f * 0.83),
                    0.003 + 0.005 * cos(17 * t + i * 1.735),
                )
            return arc(
                swept(0.6709),
                loc(0.059 * side, -0.152, 0.029 - 0.081 * u),
                bun,
                (t - 0.671) / 0.329,
            )

        lock(
            lambda t: swept(t) + right * 0.006 * sin(21 * t + i * 2.973),
            0.0085,
            i % 3,
            39,
        )
    for i in range(11):
        p = cap((0.353 + 0.073 * i) * side, 0.758)
        q = loc(side * (0.079 + 0.008 * cos(i * 2)), 0.094, 0.051)
        r = loc(
            side * (0.067 + 0.009 * cos(i * 0.426)),
            0.066,
            -0.036 + 0.026 * sin(i * 6.04),
        )

        def wisp(t):
            return arc(p, q, r, t) + 0.009 * (
                right * cos(16 * t + i * 0.332) + forward * sin(13 * t + i * 0.496)
            )

        lock(wisp, 0.0046, i % 4, 35)
    p = loc(0.086 * side, -0.003, -0.038)
    loop(p, right * 0.007, up * 0.009, 0.00144, gold, 17)
    sphere(p - Z * 0.014, (0.0038, 0.0038, 0.0061), gold, 9)
b.bone = "Head"
for side in (-1, 1):
    # Soften the line where the short curls meet the temples.
    for j in range(22):
        f = j / 21
        p = loc(side * (0.054 + 0.025 * f), 0.059 - 0.032 * f, 0.081 - 0.059 * f)
        q = loc(side * (0.083 + 0.023 * f), 0.062 - 0.034 * f, 0.072 - 0.059 * f)
        r = loc(side * (0.081 + 0.012 * f), -0.053, 0.059 - 0.056 * f)
        lock(
            lambda t: arc(p, q, r, t) + Z * 0.0036 * sin(16 * t + 0.46 * j),
            0.0052,
            j % 4,
            27,
        )
        if j % 4 == 0:
            tube(
                lambda t: arc(p, q, r, t)
                + right * 0.006 * side
                + Z * 0.002 * sin(13 * t + 0.54 * j),
                0.00121,
                curls[3],
                18,
            )
# Wind lifts the short auburn spirals from the face. Follow each
# with a thinner sunlit thread of its own.
for side in (-1, 1):
    for i in range(19):
        u = i / 18
        start = cap(side * (0.26 + 1.827 * u), 0.94)
        tuck = loc(side * (0.077 + 0.028 * u), 0.058 - 0.141 * u, 0.127 - 0.188 * u)
        end = loc(side * (0.081 + 0.034 * u), 0.061 - 0.126 * u, 0.036 - 0.108 * u)

        def cork(t):
            r = 0.012 * sin(t * pi)
            return arc(start, tuck, end, t) + r * (
                Z * cos(19 * t + 0.517 * i) + right * sin(19 * t + 0.517 * i)
            )

        lock(cork, 0.0051, 1 + i % 3, 37)
for i in range(9):
    start = cap(-0.814 - 0.049 * i, 0.709)
    end = loc(
        -0.117 - 0.068 * abs(sin(3 * i)),
        0.011 - 0.032 * cos(i),
        0.026 + 0.067 * cos(i * 0.838),
    )

    def fly(t):
        r = 0.017 * sin(t * pi * 0.835)
        return start.lerp(end, t) + r * (
            up * sin(15 * t + 0.49 * i) + forward * cos(14 * t + 0.38 * i)
        )

    lock(fly, 0.0043, i % 5, 101)
# The high knot shelters the start of the long braid. Keep two
# loose ringlets at the temples and plait a shorter lock in front.
b.bone = "Braid.0"
p = braid(0)
sphere(p, (0.053, 0.047, 0.048), curls[1], 18)
for j in range(19):
    a = j * tau / 19
    d = right * sin(a) + up * cos(a)
    tube(
        lambda t: p
        + d * (0.054 * sin(pi * t) + 0.009 * cos(12 * t + a * 4.81))
        + 0.057 * forward * cos(pi * t)
        + 0.017 * (right * cos(a) - up * sin(a)) * sin(7 * t + a * 4.319),
        0.0103,
        curls[j % 3],
        32,
    )
loop(p - Z * 0.048, X * 0.042, Y * 0.029, 0.009, knot, 26)
# Three separately woven locks, weighted along a four-joint chain.
b.bone = "Braid.0"
for j in range(3):

    def plait(t):
        a = t * tau * 4 + j * tau / 3
        r = 0.024 - 0.017 * t
        return braid(t) + X * r * sin(a) + Y * 0.62 * r * cos(2 * a)

    tube(plait, lambda t: 0.021 - 0.014 * t, curls[j], 96)
    for k in range(3):
        tube(
            lambda t: plait(t)
            + (Y * cos(k * 2) + X * sin(k * 2)) * (0.017 - 0.012 * t),
            0.0023,
            curls[k + 1],
            92,
        )
for i in range(15):
    p = braid(0.109 + i * 0.055)
    lock(
        lambda t: p + V((0.028 * sin(8 * t + i) * t, 0.037 * t, -0.082 * t)),
        0.0038,
        i % 4,
        19,
    )
for i in range(3):
    loop(braid(0.912 + i * 0.017), X * 0.018, Y * 0.014, 0.0031, gold, 13)
for i in range(21):
    lock(
        lambda t: braid(0.941)
        + V((0.015 * cos(9 * t + i), 0.011 * sin(6 * t + i), -0.113 * t)),
        0.0063,
        i % 4,
        19,
    )
b.bone = "Head"
for i in range(39):
    a = -0.931 + i * 0.044
    p = cap(a, 0.967)
    q = loc(0.011 + 0.103 * a, 0.101, 0.151 - 0.051 * a * a)
    h = loc(0.032 + 0.071 * a, 0.007, 0.128 - 0.041 * a * a)
    end = loc(0.036 + 0.048 * a, -0.118, 0.031)

    def crown(t):
        m = (
            arc(p, q, h, 2 * t)
            if t < 0.5
            else arc(h, loc(0.054 * a, -0.13, 0.159), end, 2 * t - 1)
        )
        return (
            m + right * 0.007 * sin(21 * t + i * 0.899) + up * 0.005 * cos(20 * t + i)
        )

    lock(crown, 0.0087, i % 4, 36)
for side in (-1, 1):
    for j in range(16):
        p = cap(side * (0.313 + 0.054 * j), 0.891)
        h = loc(side * 0.151, 0.054, 0.141 - 0.005 * j)
        end = loc(side * 0.092, 0.046, -0.024 + 0.047 * cos(j * 1.723))

        def curlicue(t):
            return arc(p, h, end, t) + 0.016 * t * (
                right * sin(21 * t + 0.457 * j) + forward * cos(18 * t + 0.517 * j)
            )

        lock(curlicue, 0.0044, 1 + j % 4, 41)
b.bone = "Spine"


def little(t):
    return V((0.083 + 0.037 * t, -0.049 - 0.134 * sin(1.287 * t), 1.676 - 0.341 * t))


for j in range(3):

    def plait(t):
        a = t * tau * 5 + j * tau / 3
        return little(t) + (0.012 - 0.005 * t) * (X * sin(a) + Y * 0.536 * cos(2 * a))

    tube(plait, lambda t: 0.011 - 0.004 * t, curls[j + 1], 78)
    tube(lambda t: plait(t) - Y * 0.008, 0.0017, curls[j + 2], 87)
loop(little(0.933), X * 0.017, Y * 0.013, 0.0039, brass, 17)
for i in range(9):
    lock(
        lambda t: little(0.957)
        + V((0.009 * cos(5 * t + i), 0.01 * sin(8 * t + i), -0.069 * t)),
        0.0051,
        i % 4,
        17,
    )
b.bone = "Head"
for side in (-1, 1):
    # Loose copper curls carried over the swept-back hair.
    for j in range(21):
        f = j / 20
        p = cap(side * (0.414 + 1.317 * f), 0.711)
        q = loc(
            side * 0.149,
            0.042 - 0.121 * f + 0.021 * cos(7 * j),
            0.107 - 0.082 * f + 0.019 * cos(4 * j),
        )
        h = loc(
            side * (0.031 + 0.023 * f), -0.107, 0.076 - 0.112 * f + 0.017 * sin(13 * j)
        )
        lock(
            lambda t: arc(p, q, h, t)
            + 0.011
            * sin(pi * t)
            * (right * cos(13 * t + 1.719 * j) + up * sin(15 * t + 2.25 * j)),
            0.0059,
            j % 3,
            33,
        )
for j in range(42):
    side = 1 if j % 2 else -1
    a = side * (0.849 + 0.064 * (j // 2))
    start = cap(a, 0.516 + 0.219 * sin(j * 4.9))
    end = braid(0) + V((0.027 * cos(j), 0.028 * sin(j * 3.19), 0.014 * cos(5 * j)))
    mid = loc(
        (0.121 + 0.023 * sin(8 * j)) * side,
        -0.086 + 0.041 * cos(j * 5),
        0.033 + 0.053 * sin(4 * j),
    )

    def undercurl(t):
        return arc(start, mid, end, t) + 0.009 * (
            right * sin(18 * t + 0.38 * j) + up * cos(21 * t + 2 * j)
        )

    tube(undercurl, lambda t: 0.0093 * (0.33 + 0.67 * sin(pi * t)), curls[j % 3], 41)
worn = material("Waxed hide", (0.107, 0.051, 0.024))
for side in (-1, 1):
    s = "." + str(side)
    a, k, h = legs[s]
    base = h - Z * 0.13
    b.bone = "Foot" + s
    thread = hemp

    def shoe(t, v):
        z, w, d, y = [
            (0, 0.076, 0.16, -0.067),
            (0.014, 0.079, 0.161, -0.067),
            (0.038, 0.079, 0.16, -0.067),
            (0.071, 0.076, 0.156, -0.063),
            (0.091, 0.073, 0.132, -0.05),
            (0.124, 0.066, 0.091, -0.021),
            (0.164, 0.063, 0.08, 0),
            (0.187, 0.062, 0.074, 0),
        ][round(v * 7)]
        return base + V(
            (
                w * sin(t * tau) + 0.284 * side * d * cos(t * tau),
                y - d * cos(t * tau),
                z,
            )
        )

    cloth(
        shoe,
        43,
        7,
        front,
        lambda t, v: px(
            (404 if side > 0 else 237) + 9 * sin(t * tau),
            (563 if side > 0 else 591) - 26 * v,
        ),
    )
    b.grid("Tread", lambda t, v: shoe(t, 0).lerp(base, v), 43, 5, night)
    for j in (1, 2):
        tube(lambda t: shoe(t, j / 7), 0.006, knot if j == 2 else night, 41)
    for j in range(34):
        tube(lambda t: shoe((j + 0.65 * t) / 34, 2 / 7), 0.0023, thread, 5)
    b.bone = "Shin" + s

    def boot(t, v):
        p = h.lerp(k, -0.047 + 0.318 * v)
        a = t * tau
        r = (
            0.063
            + 0.004 * v
            + 0.008 * cos(7 * a + v * 4)
            + 0.008 * cos(v * 29 + 4 * sin(a)) * (1 - v)
        )
        return p + V((r * sin(a), -(r + 0.003) * cos(a), 0.017 * sin(a * 3 + v * 8)))

    cloth(
        boot,
        33,
        19,
        back,
        lambda t, v: px((238 if side > 0 else 399) + 8 * sin(t * tau), (568 - 26 * v)),
    )

    for sign in (-1, 1):

        def strip(t, v):
            u = 0.313 + t * 2.466 * sign
            return boot(u, 0.043 + 0.827 * t + 0.029 * v) + V(
                (0.003 * sin(tau * u), -0.003 * cos(tau * u), 0)
            )

        b.grid("Crossing laces", strip, 49, 3, worn if sign > 0 else knot)
        tube(lambda t: strip(t, 1), 0.0024, hemp, 72)
    for i in range(4):
        tube(
            lambda t: boot(t, 0.749 + 0.063 * i + 0.037 * sin(7 * t + i)),
            0.008,
            knot if i % 2 == 0 else worn,
            36,
        )
    # Dyed stocking bands share a contour at every colour change.
    for i in range(14):

        def hose(t, v):
            u = t * tau
            f = (v + i) / 14
            r = 0.047 + 0.023 * sin(2.364 * f) + 0.002 * cos(7 * u + f * 2)
            return h.lerp(k, 0.171 + 1.023 * f) + V(
                (r * sin(u), -r * cos(u), 0.006 * sin(u + f * 6))
            )

        cloth(
            hose,
            31,
            4,
            front,
            lambda t, v: px(378 + 8 * sin(t * tau), 454 + 11 * (i % 2) + 3 * v),
        )
    for sign in (-1, 1):
        loop(
            h - Y * 0.066 + X * sign * 0.027 + Z * 0.083,
            X * 0.028,
            Z * 0.014,
            0.0034,
            worn,
            17,
        )
    b.bone = "Thigh" + s

    def breeches(t, v):
        u = t * tau
        r = (
            0.119
            + 0.019 * sin(v * pi)
            + 0.014 * cos(8 * u + v * 3)
            + 0.014 * cos(v * 13 + 3 * sin(3 * u))
        )
        return k.lerp(a, -0.061 + 1.138 * v) + V(
            (
                r * sin(u) + side * 0.017 * sin(pi * v),
                -(r + 0.017 * v) * cos(u),
                0.021 * cos(u * 5 + v),
            )
        )

    cloth(
        breeches,
        43,
        24,
        front,
        lambda t, v: px(371 + 21 * sin(t * tau + v), 401 - 49 * v),
    )
    b.grid("Hem", lambda t, v: breeches(t, 0).lerp(k + Z * 0.008, v), 43, 4, knot)
    for j in (0, 1):
        tube(lambda t: breeches(t, 0.083 * j), 0.0063, worn, 42)
    for j in range(21):
        tube(lambda t: breeches((j + 0.64 * t) / 21, 0) - Z * 0.0061, 0.0017, hemp, 5)
    p = k + X * 0.101 * side - Y * 0.061 + Z * 0.041
    loop(p, X * 0.022, Y * 0.021, 0.0049, brass, 18)
b.bone = "Root"
sphere(hip, (0.159, 0.133, 0.154), night, 23)
linen = material("Rolled linen", (0.321, 0.211, 0.144))
strap = material("Oilskin", (0.092, 0.039, 0.019))
glove = material("Goatskin", (0.121, 0.056, 0.026))
b.bone = "Spine"


# Fitted undercoat.
def blouse(a, v):
    z, w, d = [
        (1.022, 0.187, 0.15),
        (1.094, 0.159, 0.138),
        (1.143, 0.15, 0.127),
        (1.208, 0.143, 0.125),
        (1.266, 0.157, 0.142),
        (1.319, 0.177, 0.151),
        (1.376, 0.183, 0.156),
        (1.434, 0.186, 0.129),
        (1.476, 0.185, 0.111),
        (1.512, 0.146, 0.09),
        (1.539, 0.078, 0.07),
    ][round(v * 10)]
    r = (
        0.004 * cos(13 * a + v * 7)
        + 0.004 * cos(17 * a - v * 3)
        + 0.007 * sin(21 * v + 2 * sin(5 * a))
    )
    return V(((w + r) * sin(a), -(d + r) * cos(a), z + 0.005 * cos(4 * a - 7 * v)))


cloth(
    lambda t, v: blouse(t * tau, v),
    86,
    10,
    front,
    lambda t, v: px(307 + 6 * sin(6 * tau * t + v * 2), 168 - 48 * v),
)
b.grid("Liner", lambda t, v: blouse(t * tau, 0).lerp(hip, v), 86, 4, knot)
b.grid(
    "Collar return",
    lambda t, v: blouse(t * tau, 1).lerp(V((0, 0, 1.527)), v),
    86,
    4,
    strap,
)


def band(t, v):
    a = t * tau
    r = 0.123 - 0.041 * v + 0.006 * sin(a * 7 + v * 3)
    return V(
        (
            r * sin(a),
            -0.009 - (r + 0.004) * cos(a),
            1.476 + 0.087 * v - 0.018 * cos(a) + 0.005 * sin(a * 4 + v),
        )
    )


cloth(band, 44, 11, front, lambda t, v: px(351 + 9 * sin(tau * t + v), 126 - 13 * v))
b.grid("Collar backing", lambda t, v: band(t, 1).lerp(V((0, 0, 1.537)), v), 44, 4, hemp)
tube(lambda t: band(t, 1), 0.003, hemp, 41)


def kerchief(t, v):
    a = t * tau
    r = 0.151 - 0.053 * v + 0.007 * sin(7 * a + v * 4) + 0.006 * cos(11 * v + 3 * a)
    return V(
        (
            r * sin(a),
            -0.016 - r * cos(a),
            1.444 + 0.096 * v - 0.031 * cos(a + 0.446) + 0.009 * sin(4 * a + v * 3),
        )
    )


cloth(
    kerchief, 54, 13, front, lambda t, v: px(357 + 6 * sin(t * tau + v), 114 + 16 * v)
)
for k in (0, 1):
    tube(lambda t: kerchief(t, k), 0.0031, hemp, 55)
for j in range(3):
    tube(
        lambda t: kerchief(t, 0.124 + 0.309 * j + 0.061 * sin(t * tau * 2 + j)),
        0.0021,
        knot,
        49,
    )
# Split leather apron, waist strap and twin shoulder braces.
umberHide = material("Scuffed hide", (0.095, 0.046, 0.024))
for side in (-1, 1):
    for rear in (0, 1):

        def brace(t, v):
            a = (
                pi + side * (0.423 - 0.963 * v + 0.198 * t)
                if rear
                else side * (0.434 + 0.357 * v + 0.196 * t)
            )
            r = 0.143 + 0.033 * sin(v * pi) + 0.013 * t - 0.043 * v**5
            return V(((r + 0.033) * sin(a), -r * cos(a), 1.162 + 0.359 * v - 0.007 * t))

        cloth(brace, 7, 23, front, lambda t, v: px(367 + 9 * t, 192 - 13 * v))
        for k in (0, 1):
            tube(lambda t: brace(k, t), 0.0046, worn, 26)
            for j in range(14):
                tube(lambda t: brace(k, (j + 0.441 * t) / 14), 0.0015, hemp, 5)
        if not rear:
            p = brace(0.461, 0.393)
            loop(p - Y * 0.011, X * 0.023, Z * 0.017, 0.0042, brass, 17)

            def top(t, v):
                return arc(
                    brace(t, 1),
                    V((0.158 * side, 0, 1.536)),
                    V((0.085 * side, 0.091, 1.494)),
                    v,
                )

            cloth(top, 7, 17, front, lambda t, v: px(341 + 6 * t, 177 + 13 * v))
            for k in (0, 1):
                tube(lambda t: top(k, t), 0.0044, worn, 17)

    def neckband(t, v):
        return V(
            (
                side * (0.073 + 0.067 * t + 0.058 * v),
                -0.141 + 0.103 * v + 0.011 * sin(t * pi),
                1.381 + 0.167 * v + 0.017 * sin(pi * t) - 0.028 * t,
            )
        )

    cloth(neckband, 14, 16, front, lambda t, v: px(309 + 12 * t, 109 + 17 * v))
    tube(lambda t: neckband(0, t), 0.0044, knot, 21)


def bib(t, v):
    a = (t - 0.5) * (2.721 - 1.415 * v)
    r = (
        0.178
        + 0.019 * cos(4 * v)
        + 0.006 * sin(7 * a + v * 6)
        + 0.007 * cos(a * 9 + v * 8)
    )
    return V(
        (
            (r + 0.024) * sin(a),
            -r * cos(a),
            1.133 + 0.251 * v + 0.018 * cos(4 * a + 2 * v),
        )
    )


cloth(bib, 37, 17, front, lambda t, v: px(341 + 27 * t, 188 - 36 * v))
for k in (0, 1):
    tube(lambda t: bib(k, t), 0.0042, worn, 23)
tube(lambda t: bib(t, 1), 0.005, knot, 42)
for j in range(21):
    tube(lambda t: bib((j + 0.57 * t) / 21, 1) - Y * 0.0049, 0.0016, hemp, 4)
for t in (0.067, 0.933):
    sphere(bib(t, 0.962) - Y * 0.004, (0.009,) * 3, brass, 8)
b.bone = "Hem.1"


def tab(t, v):
    a = t * tau
    r = 0.178 + 0.059 * v + 0.008 * sin(15 * a + v)
    return V(
        ((r + 0.033) * sin(a), -r * cos(a), 1.171 - 0.231 * v - 0.024 * sin(6 * a + v))
    )


cloth(tab, 67, 13, back, lambda t, v: px(291 + 28 * sin(t * tau * 2), 217 + 21 * v))
for j in range(21):
    t = j / 21
    tube(lambda v: tab(t, v), 0.0047, knot, 13)
b.bone = "Root"
# Overlapping buckled waistbands. The splicer's strap crosses from
# the right shoulder down to the left hip.
for j in range(2):

    def belt(t, v):
        a = t * tau
        r = 0.192 + 0.026 * j + 0.006 * sin(11 * a + v)
        return V(
            (
                (r + 0.019) * sin(a),
                -r * cos(a),
                1.206 - 0.081 * j - 0.063 * v + 0.037 * (1 - 2 * j) * sin(a),
            )
        )

    cloth(belt, 61, 7, front, lambda t, v: px(333 + 14 * sin(t * tau), 220 + 9 * v))
    for k in (0, 1):
        tube(lambda t: belt(t, k), 0.0041, worn, 59)
    p = belt(0.019 - 0.091 * j, 0.5)
    loop(p - Y * 0.014, X * 0.033, Z * 0.034, 0.0053, iron if j == 0 else brass, 19)
    for i in range(17):
        sphere(belt(i / 17, 0.618), (0.007,) * 3, brass, 8)
b.bone = "Spine"
for sign in (-1, 1):

    def sash(t, v):
        return V(
            (
                -0.162 + 0.309 * v + 0.037 * t,
                sign * (0.167 + 0.052 * cos(2.96 * v) - 0.066 * v**7),
                1.069 + 0.464 * v - 0.027 * t,
            )
        )

    cloth(sash, 9, 32, front, lambda t, v: px(365 + 7 * t, 165 + 12 * v))
    for k in (0, 1):
        tube(lambda t: sash(k, t), 0.0053, knot, 26)
        for j in range(21):
            tube(
                lambda t: sash(k, (j + 0.51 * t) / 21) + Y * 0.005 * sign,
                0.0016,
                hemp,
                6,
            )
    loop(
        sash(0.518, 0.351) + Y * 0.009 * sign,
        V((0.031, 0, -0.023)),
        V((0.018, 0, 0.027)),
        0.0041,
        brass,
        23,
    )
b.bone = "Root"
for side in (-1, 1):

    def bag(t, v):
        u = t * tau
        return V(
            (
                side * (0.148 + 0.032 * v) + 0.077 * sin(u),
                -0.179 - 0.027 * v - 0.061 * cos(u),
                1.126 - 0.264 * v + 0.022 * sin(u),
            )
        )

    cloth(bag, 31, 17, front, lambda t, v: px(392 + 12 * sin(t * tau), 303 + 29 * v))
    for k in (0, 1):
        b.grid(
            "Leather",
            lambda t, v: bag(t, k).lerp((bag(0.25, k) + bag(0.75, k)) * 0.5, v),
            31,
            4,
            night,
        )
        tube(lambda t: bag(t, k), 0.0054, hemp, 26)
    for i in range(2):
        p = bag(0.069 - 0.112 * i, 0.018)
        tube(lambda t: p + V((0.011 * t * side, 0, 0.112 * t)), 0.014, iron, 8)
        loop(p + Z * 0.126, X * 0.012, Z * 0.023, 0.0036, brass, 15)
    tube(lambda t: bag(t, 0.39), 0.0081, worn, 30)
    loop(bag(0, 0.39) - Y * 0.009, X * 0.016, Z * 0.012, 0.0036, brass, 15)
b.bone = "Rag"


def rag(t, v):
    return V(
        (
            -0.093 - 0.119 * t - 0.119 * v + 0.011 * sin(13 * t + v),
            -0.235 - 0.023 * t - 0.064 * v - 0.026 * sin(4 * pi * t + v * 2),
            1.129 - 0.036 * t - v * (0.286 + 0.156 * t + 0.037 * cos(7 * t)),
        )
    )


cloth(rag, 29, 27, front, lambda t, v: px(273 + 7 * t, 317 + 27 * v))
for k in (0, 1):
    tube(lambda t: rag(k, t), 0.0031, berry, 26)
tube(lambda t: rag(t, 1), 0.0033, dye, 27)
b.bone = "Keys"


def pendant(t):
    return V((0.226 + 0.019 * t, -0.022 + 0.011 * sin(5 * t), 1.119 - 0.443 * t))


tube(pendant, 0.0061, knot, 23)
loop(pendant(1), X * 0.018, Z * 0.024, 0.0053, brass, 17)
tube(lambda t: pendant(1) - Z * (0.022 + 0.077 * t), 0.0062, iron, 8)
for i in (0, 1):
    tube(
        lambda t: pendant(1) - Z * (0.079 + 0.015 * i) + X * 0.02 * t, 0.0049, brass, 6
    )
# Rolled sleeves, exposed forearms and hand contours.
for side in (-1, 1):
    s = "." + str(side)
    a, e, w, c = arms[side]
    b.bone = "Spine"
    cloth(
        lambda t, v: a
        + V(
            (
                0.064 * sin(pi * v) * sin(t * tau),
                0.067 * sin(pi * v) * cos(t * tau),
                0.064 * cos(pi * v),
            )
        ),
        19,
        10,
        front,
        lambda t, v: px(307 + 8 * sin(t * tau), 129 + 26 * v),
    )
    b.bone = "Arm" + s
    along = (e - a).normalized()
    cross = along.cross(Y).normalized()
    depth = along.cross(cross)

    def sleeve(t, v):
        u = t * tau
        r = (
            0.063
            + 0.017 * sin(pi * v)
            + 0.007 * sin(8 * u + v * 3)
            + 0.007 * cos(21 * v + 2 * sin(4 * u))
        )
        return a.lerp(e, -0.084 + 1.019 * v) + r * (cross * sin(u) + depth * cos(u))

    cloth(
        sleeve,
        37,
        23,
        front,
        lambda t, v: px(407 + 6 * sin(t * tau + 2 * v), 141 + 49 * v),
    )
    b.grid(
        "Sleeve return",
        lambda t, v: sleeve(t, 0).lerp(a - along * 0.066, v),
        37,
        4,
        linen,
    )
    b.grid("Sleeve lining", lambda t, v: sleeve(t, 1).lerp(e, v), 37, 4, hemp)
    for i in range(3):
        tube(
            lambda t: sleeve(t, 0.734 + 0.073 * i + 0.053 * cos(8 * t + i)),
            0.014,
            linen if i != 1 else hemp,
            36,
        )
    sphere(e, (0.044, 0.044, 0.042), flesh, 13)
    b.bone = "Forearm" + s
    along = (w - e).normalized()
    cross = along.cross(Z).normalized()
    depth = along.cross(cross)

    def forearm(t, v):
        u = t * tau
        r = (
            0.041
            - 0.013 * v
            + 0.013 * sin(pi * v)
            + 0.004 * sin(4 * u + v * 2)
            + 0.002 * cos(6 * u + v * 4)
        )
        return e.lerp(w, v) + r * (cross * sin(u) + depth * cos(u))

    cloth(
        forearm,
        28,
        17,
        front,
        lambda t, v: px(417 + 6 * v + 6 * sin(t * tau), 229 + 36 * v),
    )
    for j in range(3):
        tube(
            lambda t: forearm(t, 0.09 * j + 0.029 * sin(t * tau * 4 + j)),
            0.0112,
            linen if j != 1 else hemp,
            27,
        )
    loop(w, depth * 0.031, cross * 0.036, 0.0056, worn, 27)

    def wrist(t, v):
        u = t * tau
        return forearm(t, 0.649 + 0.362 * v) + 0.0047 * (
            cross * sin(u) + depth * cos(u)
        )

    cloth(wrist, 28, 12, front, lambda t, v: px(424 + 6 * sin(t * tau), 281 + 19 * v))
    for i in range(4):
        tube(
            lambda t: wrist(t, 0.067 + 0.27 * i + 0.063 * sin(tau * t + i)),
            0.0048,
            worn if i % 2 else knot,
            27,
        )
    b.bone = "Hand" + s
    rows = digits[side]
    sphere(w, (0.032, 0.033, 0.031), glove, 15)
    if side < 0:
        sphere(w.lerp(rows[2][0], 0.479), (0.052, 0.041, 0.026), glove, 18)
    else:

        def palm(t, v):
            u = t * tau
            return w + V(
                (
                    -0.006 * v + (0.028 - 0.009 * v) * sin(u),
                    0.002 * v + (0.033 + 0.011 * v) * cos(u),
                    -(0.069 - 0.009 * sin(u) ** 2) * v,
                )
            )

        cloth(
            palm, 31, 12, front, lambda t, v: px(425 + 6 * sin(t * tau), 302 + 19 * v)
        )
        b.grid("Palm", lambda t, v: palm(t, 1).lerp(w - Z * 0.067, v), 31, 4, glove)
        for i in range(4):
            tube(
                lambda t: palm(
                    0.25 + (0.082 * (i - 1.5)) * (0.47 + 0.53 * t), 0.08 + 0.892 * t
                ),
                lambda t: 0.0017 * sin(pi * t),
                worn,
                12,
            )
    for j, path in enumerate(rows):
        knuckle = path[0]
        b.bone = "Hand" + s
        tube(lambda t: w.lerp(knuckle, t), 0.013 if j else 0.016, glove, 9)
        b.bone = names[j] + s

        def finger(t):
            i = max(0, min(2, int(3 * t)))
            f = t * 3 - i
            r, p, q, u = [path[min(3, max(0, k))] for k in range(i - 1, i + 3)]
            return p.lerp(q, f) + 0.5 * f * (1 - f) * (
                (1 - f) * (p * 2 - r - q) + f * (q * 2 - u - p)
            )

        r = 0.0123 - 0.00081 * j
        tube(finger, lambda t: r * (1 - 0.23 * t + 0.052 * cos(6 * pi * t)), flesh, 16)
        tube(lambda t: finger(t * 0.357), lambda t: r * (1.093 - 0.077 * t), glove, 7)
        sphere(knuckle, (r * 1.141,) * 3, glove, 8)
        sphere(path[-1], (r * 0.798,) * 3, flesh, 9)
        if j:
            sphere(finger(0.924) + X * r * 0.691, (0.0039, 0.0048, 0.0048), skin, 8)
# Two rim cheeks remain stationary in Solvi's hand. The open
# spoke drum runs on an iron race under the rims, paying out wire.
steel = material("Lift cable", (0.061, 0.057, 0.052))
steel.metallic = 0.716
gleam = material("Cable highlight", (0.319, 0.293, 0.239))
gleam.metallic = 0.683
b.bone = "Implement"


def rim(ax, low, high, w, mat):
    for r in (low, high):
        b.grid(
            "Wheel edge", lambda t, v: wheel(ax + w * (v - 0.5), tau * t, r), 56, 3, mat
        )
    for sign in (-1, 1):

        def faceplate(t, v):
            return wheel(ax + w * 0.5 * sign, t * tau, low + (high - low) * v)

        if mat is wood:
            cloth(
                faceplate,
                64,
                4,
                back,
                lambda t, v: px(444 + 6 * sin(4 * pi * t) + 4 * v, 108 + 59 * v),
            )
        else:
            b.grid("Rim", faceplate, 57, 4, mat)
        for r in (low, high):
            tube(
                lambda t: wheel(ax + w * 0.5 * sign, t * tau, r),
                0.0037,
                worn if mat is wood else iron,
                52,
            )


for side in (-1, 1):
    ax = side * 0.129
    rim(ax, 0.305, 0.346, 0.039, wood)
    tube(lambda t: wheel(ax, t * tau, 0.346), 0.005, iron, 54)
    for i in range(28):
        a = i * tau / 28
        sphere(
            wheel(ax + side * 0.022, a, 0.327),
            (0.007,) * 3,
            brass if i % 3 else steel,
            8,
        )
        if i % 4 == 0:
            b.grid(
                "Iron band",
                lambda t, v: wheel(
                    ax + 0.042 * (v - 0.5), a + 0.039 * (t - 0.5), 0.352
                ),
                4,
                3,
                iron,
            )
    b.bone = "Spool"
    rim(ax, 0.269, 0.301, 0.035, worn)
    rim(ax, 0.038, 0.087, 0.057, iron)
    for i in range(6):
        a = i * tau / 6

        def spoke(t, v):
            r = 0.073 + 0.211 * v
            return wheel(
                ax + (0.023 - 0.01 * v) * sin(t * tau), a + 0.024 * cos(t * tau) / r, r
            )

        cloth(spoke, 11, 9, back, lambda t, v: px(399 + 6 * sin(t * tau), 153 + 46 * v))
        for r in (0.103, 0.258):
            sphere(wheel(ax + side * 0.019, a, r), (0.008,) * 3, brass, 9)
    for j in range(11):
        sphere(wheel(ax + side * 0.029, j * tau / 11, 0.066), (0.0066,) * 3, brass, 8)
    b.bone = "Implement"
b.bone = "Spool"
for r, m in [(0.041, night), (0.251, iron)]:
    b.grid("Barrel", lambda t, v: wheel(0.238 * (v - 0.5), tau * t, r), 56, 3, m)


# One continuous cable with two lighter plies. The suspended
# strand has a separate chain to keep its eye rigid as it swings.
def coil(t):
    return wheel(-0.104 + 0.208 * t, t * tau * 9, 0.266)


tube(coil, 0.0131, steel, 317)
for j in range(2):

    def strand(t):
        a = 78 * tau * t + j * pi
        return wheel(
            -0.104 + 0.208 * t + 0.012 * sin(a), t * tau * 9, 0.266 + 0.012 * cos(a)
        )

    tube(strand, 0.0042, gleam if j == 0 else iron, 972)
b.bone = "Wire.0"
tube(lambda t: mouth - Z * 0.537 * t, 0.0132, steel, 73)
for j in range(4):

    def strand(t):
        a = t * tau * 12 + j * tau / 4
        return mouth - Z * 0.537 * t + 0.01 * (X * sin(a) + Y * cos(a))

    tube(strand, 0.0042, gleam if j % 2 else iron, 162)
b.bone = "Eye"
p = mouth - Z * 0.54
tube(lambda t: p + Z * (0.038 - 0.038 * t), 0.017, iron, 7)
for i in range(3):
    loop(p + Z * (0.011 * i), X * 0.018, Y * 0.018, 0.0034, brass, 17)


def thimble(t):
    a = t * tau
    return p + X * (0.029 - 0.012 * cos(a)) * sin(a) - Z * 0.054 * (1 - cos(a))


tube(thimble, 0.0086, brass, 28)
tube(lambda t: thimble(t) - Y * 0.007, 0.002, hemp, 24)
finish(body, rig, None)
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
    if name == "Hem.1":
        f = ease((1.124 - z) / 0.542)
        left = ease((0.181 - x) / 0.362)
        bind(v, {"Hem.1": f * (1 - left), "Hem.-1": f * left, "Root": 1 - f})
    elif name == "Wire.0":
        u = (mouth.z - z) / 0.045
        i = min(11, max(0, int(u)))
        f = min(1, max(0, u - i))
        nextJoint = "Eye" if i == 11 else f"Wire.{i+1}"
        bind(v, {f"Wire.{i}": 1 - f, nextJoint: f})
    elif name == "Braid.0":
        u = (1.667 - z) * 4 / 0.478 - 0.5
        i = min(2, max(0, int(u)))
        f = ease(u - i)
        bind(v, {f"Braid.{i}": 1 - f, f"Braid.{i+1}": f})
    elif name == "Spine" and z > 1.545 and x * x + y * y < 0.007:
        f = ease((z - 1.545) / 0.087)
        bind(v, {"Head": f, "Spine": 1 - f})
    elif name == "Spine" and z < 1.337:
        f = ease((z - 1.131) / 0.181)
        bind(v, {"Root": 1 - f, "Spine": f})
counts = dict(Idle=134, Move=44, Attack=72, Hit=23, Victory=89, Yield=67)


def solve(a, k, h, d):
    upper = k - a
    lower = h - k
    unit = d.normalized()
    extension = unit * max(0, d.length - upper.length - lower.length + 0.0001)
    d = d - extension
    pole = (h - a).rotation_difference(unit) @ upper
    plane = (pole - unit * pole.dot(unit)).normalized()
    along = (upper.length_squared - lower.length_squared + d.length_squared) / (
        2 * d.length
    )
    p = unit * along + plane * sqrt(max(0, upper.length_squared - along * along))
    return upper.rotation_difference(p), lower.rotation_difference(d - p), extension


def pose(name, t, p, key, beat):
    walk = name == "Move"
    pace = sin(p) * walk
    # Listen for the bell above, test the weight, then follow the
    # brake release with a short, hard step.
    idle = sin(p) * (name == "Idle")
    bell = beat("Idle", 0.078, 0.261, 0.351, 0.548)
    weigh = beat("Idle", 0.347, 0.615, 0.703, 0.913)
    rock = beat("Attack", 0.024, 0.149, 0.183, 0.327)
    hoist = beat("Attack", 0.11, 0.267, 0.289, 0.432)
    feed = beat("Attack", 0.261, 0.467, 0.477, 0.711)
    cast = beat("Attack", 0.317, 38 / 72, 38 / 72, 0.761)
    brake = beat("Attack", 0.564, 0.711, 0.729, 0.878)
    latch = beat("Attack", 0.729, 0.839, 0.877, 0.993)
    snap = beat("Hit", 0.011, 0.182, 0.217, 0.462)
    duck = beat("Hit", 0.124, 0.439, 0.512, 0.914)
    signal = beat("Victory", 0.031, 0.193, 0.242, 0.403)
    pay = beat("Victory", 0.217, 0.409, 0.591, 0.846)
    salute = beat("Victory", 0.439, 0.638, 0.742, 0.928)
    smile = beat("Victory", 0.738, 0.968)
    stop = beat("Yield", 0.017, 0.386)
    bow = beat("Yield", 0.307, 0.912)
    shift = V(
        (
            0.049 * pace
            - 0.029 * bell
            + 0.037 * weigh
            + 0.063 * rock
            - 0.055 * hoist
            - 0.059 * feed
            + 0.035 * cast
            + 0.077 * brake
            - 0.041 * latch
            + 0.068 * snap
            - 0.061 * duck
            + 0.031 * signal
            - 0.066 * pay
            + 0.106 * salute
            - 0.063 * smile
            - 0.049 * stop
            + 0.071 * bow,
            0.009 * idle
            + 0.019 * bell
            - 0.036 * weigh
            + 0.046 * rock
            + 0.023 * hoist
            - 0.172 * feed
            - 0.083 * cast
            + 0.071 * brake
            - 0.033 * latch
            + 0.124 * snap
            - 0.081 * duck
            - 0.017 * signal
            - 0.048 * pay
            + 0.082 * salute
            - 0.014 * smile
            + 0.053 * stop
            - 0.164 * bow,
            -0.039 * pace**2
            + 0.01 * idle
            + 0.004 * bell
            - 0.021 * weigh
            - 0.064 * rock
            + 0.004 * hoist
            - 0.064 * feed
            - 0.039 * cast
            - 0.052 * brake
            - 0.039 * latch
            - 0.077 * snap
            - 0.114 * duck
            - 0.032 * signal
            - 0.039 * pay
            + 0.017 * salute
            - 0.014 * smile
            - 0.048 * stop
            - 0.132 * bow,
        )
    )
    yaw = (
        -0.127 * pace
        + 0.304 * bell
        - 0.236 * weigh
        - 0.257 * rock
        - 0.211 * hoist
        + 0.32 * feed
        + 0.082 * cast
        + 0.248 * brake
        - 0.218 * latch
        + 0.342 * snap
        - 0.196 * duck
        + 0.241 * signal
        - 0.317 * pay
        + 0.122 * salute
        - 0.073 * smile
        + 0.321 * stop
        - 0.226 * bow
    )
    pitch = (
        0.088 * pace**2
        + 0.019 * idle
        - 0.138 * bell
        + 0.198 * weigh
        + 0.11 * rock
        - 0.185 * hoist
        + 0.21 * feed
        + 0.061 * cast
        - 0.113 * brake
        + 0.152 * latch
        - 0.216 * snap
        + 0.329 * duck
        + 0.137 * signal
        + 0.161 * pay
        - 0.31 * salute
        + 0.193 * smile
        - 0.092 * stop
        + 0.453 * bow
    )
    lean = (
        0.054 * pace
        - 0.088 * bell
        - 0.097 * weigh
        + 0.136 * rock
        - 0.119 * hoist
        + 0.084 * feed
        + 0.034 * cast
        - 0.109 * brake
        + 0.112 * latch
        + 0.149 * snap
        - 0.097 * duck
        + 0.067 * signal
        - 0.113 * pay
        + 0.171 * salute
        - 0.047 * smile
        - 0.088 * stop
        + 0.136 * bow
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, lean)
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.784 * yaw
            + 0.473 * bell
            - 0.401 * weigh
            - 0.189 * rock
            - 0.313 * hoist
            - 0.178 * feed
            + 0.041 * cast
            - 0.417 * brake
            - 0.311 * latch
            + 0.271 * snap
            - 0.23 * duck
            + 0.347 * signal
            - 0.271 * pay
            + 0.203 * salute
            + 0.176 * smile
            - 0.424 * stop
            + 0.139 * bow,
        )
        @ Q(
            X,
            0.049 * pace
            - 0.043 * idle
            - 0.139 * bell
            + 0.476 * weigh
            + 0.167 * rock
            - 0.084 * hoist
            + 0.021 * feed
            - 0.124 * cast
            + 0.249 * brake
            + 0.211 * latch
            - 0.143 * snap
            + 0.211 * duck
            + 0.219 * signal
            + 0.327 * pay
            - 0.298 * salute
            + 0.151 * smile
            + 0.237 * stop
            + 0.282 * bow,
        )
        @ Q(
            Y,
            0.131 * bell
            - 0.208 * weigh
            + 0.114 * rock
            - 0.157 * hoist
            - 0.108 * feed
            + 0.172 * brake
            + 0.217 * snap
            - 0.148 * duck
            + 0.163 * signal
            - 0.127 * salute
            + 0.158 * smile
            - 0.263 * stop,
        ),
    )
    sway = (
        0.164 * pace
        - 0.037 * idle
        + 0.11 * bell
        - 0.119 * weigh
        - 0.146 * rock
        + 0.171 * hoist
        + 0.168 * feed
        - 0.043 * cast
        - 0.28 * brake
        + 0.129 * latch
        - 0.269 * snap
        + 0.213 * duck
        - 0.176 * signal
        + 0.194 * pay
        - 0.25 * salute
        + 0.107 * smile
        - 0.191 * stop
        + 0.171 * bow
    )
    key(
        "Rag",
        Q(
            X,
            -0.213 * abs(pace)
            - 0.131 * weigh
            - 0.211 * rock
            - 0.347 * feed
            - 0.174 * cast
            - 0.131 * brake
            - 0.289 * snap
            - 0.216 * duck
            - 0.136 * pay
            - 0.177 * stop
            - 0.328 * bow,
        )
        @ Q(Y, sway),
    )
    key(
        "Keys",
        Q(Y, -sway)
        @ Q(
            X,
            0.227 * walk * cos(p)
            + 0.114 * bell
            - 0.165 * weigh
            + 0.216 * rock
            + 0.156 * hoist
            - 0.329 * feed
            + 0.138 * cast
            + 0.221 * brake
            - 0.189 * latch
            + 0.234 * snap
            - 0.196 * duck
            + 0.118 * signal
            - 0.239 * pay
            + 0.182 * salute
            - 0.129 * smile
            + 0.127 * stop
            - 0.174 * bow,
        ),
    )
    for j in range(4):
        delay = (
            0.048 * walk * sin(p - 0.72 * j)
            + 0.026 * idle
            - 0.037 * bell
            + 0.086 * weigh
            + 0.067 * rock
            - 0.102 * hoist
            + 0.162 * feed
            - 0.097 * cast
            + 0.137 * brake
            - 0.093 * latch
            + 0.13 * snap
            - 0.07 * duck
            + 0.071 * signal
            + 0.102 * pay
            - 0.117 * salute
            + 0.064 * smile
            - 0.057 * stop
            + 0.098 * bow
        )
        key(
            f"Braid.{j}",
            Q(X, delay - 0.42 * pitch * (j > 1)) @ Q(Y, -sway * (0.79 - 0.102 * j)),
        )
    for side in (-1, 1):
        s = "." + str(side)
        a, k, h = legs[s]
        step = beat("Attack", 0.123, 0.398, 0.57, 0.818) if side < 0 else 0
        target = (
            h
            + Y * (0.139 * side * cos(p) * walk - 0.245 * step)
            + Z * (0.084 * max(0, side * pace) ** 2 + 0.416 * step * (1 - step))
        )
        upper, lower, ext = solve(a, k, h, target - a - shift)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted())
        key(
            "Hem" + s,
            Q(
                X,
                0.241 * side * cos(p) * walk
                - 0.319 * step
                - 0.119 * weigh
                - 0.168 * rock
                + 0.137 * feed
                + 0.098 * cast
                - 0.112 * brake
                - 0.149 * duck
                - 0.091 * signal
                - 0.136 * pay
                - 0.211 * bow,
            )
            @ Q(
                Y,
                -side
                * (
                    0.067 * abs(pace)
                    + 0.079 * rock
                    + 0.113 * feed
                    + 0.13 * brake
                    + 0.057 * snap
                    + 0.087 * duck
                    + 0.091 * pay
                    + 0.162 * bow
                ),
            ),
        )
        a, e, w, c = arms[side]
        if side < 0:
            # Anchor the left glove to the rim throughout. Carry the
            # drum beyond the knee before uncoiling the free end.
            delta = V(
                (
                    -0.019 * abs(pace)
                    - 0.028 * bell
                    - 0.02 * weigh
                    - 0.063 * rock
                    - 0.037 * hoist
                    - 0.085 * feed
                    + 0.029 * cast
                    - 0.11 * brake
                    - 0.043 * latch
                    - 0.119 * snap
                    - 0.033 * duck
                    - 0.034 * signal
                    - 0.094 * pay
                    - 0.061 * salute
                    - 0.039 * smile
                    - 0.114 * stop
                    - 0.041 * bow,
                    0.061 * walk * cos(p)
                    + 0.021 * idle
                    + 0.043 * bell
                    - 0.061 * weigh
                    + 0.109 * rock
                    - 0.067 * hoist
                    - 0.172 * feed
                    - 0.072 * cast
                    - 0.104 * brake
                    + 0.018 * latch
                    - 0.144 * snap
                    - 0.082 * duck
                    - 0.033 * signal
                    - 0.132 * pay
                    + 0.111 * salute
                    + 0.027 * smile
                    - 0.079 * stop
                    - 0.074 * bow,
                    0.029 * abs(pace)
                    + 0.014 * idle
                    + 0.042 * bell
                    - 0.039 * weigh
                    + 0.027 * rock
                    + 0.139 * hoist
                    - 0.071 * feed
                    + 0.049 * cast
                    + 0.116 * brake
                    - 0.064 * latch
                    + 0.073 * snap
                    - 0.058 * duck
                    + 0.097 * signal
                    - 0.013 * pay
                    + 0.187 * salute
                    + 0.019 * smile
                    - 0.073 * stop
                    - 0.179 * bow,
                )
            )
            d = w + delta - a
            rot = (
                Q(
                    Z,
                    0.14 * pace
                    - 0.052 * idle
                    + 0.108 * bell
                    - 0.139 * weigh
                    - 0.24 * rock
                    + 0.206 * hoist
                    + 0.269 * feed
                    - 0.167 * cast
                    - 0.219 * brake
                    + 0.127 * latch
                    - 0.29 * snap
                    + 0.147 * duck
                    + 0.191 * signal
                    - 0.26 * pay
                    + 0.271 * salute
                    - 0.087 * smile
                    - 0.206 * stop
                    + 0.131 * bow,
                )
                @ Q(
                    X,
                    -0.116 * walk * cos(p)
                    + 0.057 * bell
                    - 0.074 * weigh
                    + 0.125 * rock
                    - 0.263 * hoist
                    - 0.169 * feed
                    + 0.419 * cast
                    - 0.18 * brake
                    + 0.093 * latch
                    - 0.267 * snap
                    + 0.11 * duck
                    - 0.13 * signal
                    + 0.221 * pay
                    - 0.247 * salute
                    + 0.128 * smile
                    - 0.112 * stop
                    + 0.109 * bow,
                )
                @ Q(
                    Y,
                    0.09 * abs(pace)
                    + 0.07 * bell
                    + 0.111 * weigh
                    + 0.17 * rock
                    + 0.261 * hoist
                    + 0.171 * feed
                    + 0.13 * cast
                    + 0.197 * brake
                    + 0.26 * snap
                    + 0.159 * duck
                    + 0.16 * signal
                    + 0.226 * pay
                    + 0.186 * salute
                    + 0.27 * stop
                    + 0.311 * bow,
                )
            )
        else:
            d = (
                w
                - a
                + V(
                    (
                        0.049 * abs(pace)
                        + 0.092 * bell
                        + 0.039 * weigh
                        + 0.147 * rock
                        + 0.058 * hoist
                        + 0.161 * feed
                        + 0.078 * cast
                        + 0.071 * brake
                        + 0.053 * latch
                        + 0.104 * snap
                        + 0.071 * duck
                        + 0.156 * signal
                        - 0.101 * pay
                        + 0.127 * salute
                        + 0.09 * smile
                        + 0.142 * stop
                        + 0.023 * bow,
                        -0.177 * walk * cos(p)
                        + 0.018 * idle
                        - 0.11 * bell
                        - 0.081 * weigh
                        - 0.183 * rock
                        - 0.166 * hoist
                        + 0.166 * feed
                        + 0.123 * cast
                        - 0.178 * brake
                        - 0.124 * latch
                        - 0.236 * snap
                        - 0.188 * duck
                        - 0.207 * signal
                        - 0.261 * pay
                        - 0.057 * salute
                        - 0.096 * smile
                        - 0.106 * stop
                        - 0.091 * bow,
                        0.068 * abs(pace)
                        + 0.024 * idle
                        + 0.166 * bell
                        + 0.041 * weigh
                        + 0.214 * rock
                        + 0.193 * hoist
                        + 0.113 * feed
                        + 0.137 * cast
                        + 0.381 * brake
                        + 0.058 * latch
                        + 0.43 * snap
                        + 0.134 * duck
                        + 0.552 * signal
                        + 0.291 * pay
                        + 0.664 * salute
                        + 0.091 * smile
                        + 0.187 * stop
                        + 0.071 * bow,
                    )
                )
            )
            rot = Q(
                X,
                -0.339 * walk * cos(p)
                - 0.324 * bell
                - 0.14 * weigh
                - 0.574 * rock
                - 0.231 * hoist
                + 0.376 * feed
                + 0.197 * cast
                - 1.03 * brake
                - 0.227 * latch
                - 1.087 * snap
                - 0.336 * duck
                - 1.649 * signal
                - 0.737 * pay
                - 1.947 * salute
                - 0.217 * smile
                - 0.516 * stop
                - 0.176 * bow,
            ) @ Q(
                Y,
                0.131 * pace
                - 0.287 * bell
                + 0.141 * weigh
                - 0.369 * rock
                + 0.161 * hoist
                - 0.377 * feed
                - 0.371 * cast
                + 0.298 * brake
                + 0.162 * latch
                - 0.479 * snap
                + 0.174 * duck
                - 0.811 * signal
                + 0.37 * pay
                - 0.851 * salute
                - 0.145 * smile
                - 0.443 * stop
                + 0.126 * bow,
            )
        d = d.normalized() * min(d.length, (e - a).length + (w - e).length - 0.004)
        upper, lower, ext = solve(a, e, w, d)
        key("Arm" + s, upper, ext)
        key("Forearm" + s, upper.inverted() @ lower)
        key("Hand" + s, lower.inverted() @ rot)
        for j, label in enumerate(names):
            key(
                label + s,
                Q(
                    Y,
                    (
                        0.021 * sway
                        if side < 0
                        else (0.41 + 0.16 * j)
                        * (
                            0.083 * pace
                            - 0.084 * bell
                            + 0.251 * weigh
                            + 0.213 * rock
                            - 0.113 * hoist
                            - 0.23 * feed
                            - 0.197 * cast
                            + 0.361 * brake
                            + 0.213 * latch
                            - 0.283 * snap
                            + 0.39 * duck
                            - 0.301 * signal
                            + 0.337 * pay
                            - 0.356 * salute
                            + 0.087 * smile
                            + 0.172 * stop
                            + 0.254 * bow
                        )
                    ),
                ),
            )
        if side < 0:
            base = hip + shift + spine @ (a + d - hip + rot @ (mouth - w))
            gripQ = spine @ rot
    key("Implement")
    key(
        "Spool",
        Q(
            axle,
            0.23 * pace
            + 0.097 * idle
            + 0.14 * bell
            - 0.32 * weigh
            - 0.47 * rock
            - 0.319 * hoist
            + 0.384 * feed
            + 0.846 * cast
            - 0.293 * brake
            + 0.177 * latch
            - 0.314 * snap
            + 0.287 * duck
            + 0.214 * signal
            + 0.847 * pay
            - 0.36 * salute
            + 0.167 * smile
            + 0.239 * stop
            + 0.516 * bow,
        ),
    )
    # Offset the centreline in world space so gravity always carries
    # the eye down. Phase the bow of the wire behind the turning rim.
    impulse = beat("Attack", 0.344, 38 / 72, 38 / 72, 0.709)
    hang = Q(
        X,
        0.201 * walk * cos(p)
        + 0.057 * idle
        + 0.164 * bell
        - 0.171 * weigh
        + 0.11 * rock
        - 0.184 * hoist
        - 0.41 * feed
        - 0.173 * cast
        - 0.137 * brake
        + 0.093 * latch
        - 0.259 * snap
        + 0.152 * duck
        - 0.113 * signal
        - 0.329 * pay
        + 0.127 * salute
        - 0.073 * smile
        - 0.217 * stop
        + 0.074 * bow,
    ) @ Q(
        Y,
        -0.617 * sway
        + 0.221 * rock
        + 0.319 * hoist
        - 0.34 * feed
        + 0.279 * brake
        + 0.126 * snap
        + 0.171 * pay
        + 0.164 * stop,
    )
    goal = (base + hang @ (-0.65 * Z)).lerp(V((0, -1.52, 0.96)), impulse)
    end = goal - (goal - base).normalized() * 0.11

    def wire(t):
        candidate = base.lerp(end, t) + V(
            (
                -0.087 * feed
                - 0.073 * hoist
                - 0.119 * brake
                + 0.037 * cast
                - 0.063 * pay,
                -0.043 * abs(pace)
                - 0.106 * rock
                - 0.061 * feed
                - 0.113 * brake
                - 0.061 * snap
                - 0.12 * pay,
                -0.048 * cast - 0.039 * feed,
            )
        ) * sin(pi * t)
        # The line runs under its own weight, but the winding drum
        # still supports it as the shoulder rolls back.
        radial = gripQ.inverted() @ (candidate - base) - 0.283 * tangent
        radial -= axle * radial.dot(axle)
        minimum = 0.283 + 0.009 * ease(t * 8)
        if radial.length < minimum:
            candidate += gripQ @ (radial.normalized() * (minimum - radial.length))
        return candidate

    for i in range(12):
        pos = wire(i / 12)
        q = (-Z).rotation_difference(wire((i + 1) / 12) - pos)
        key(
            f"Wire.{i}",
            gripQ.inverted() @ q,
            gripQ.inverted() @ (pos - base) + Z * 0.045 * i,
        )
    eye = (-Z).rotation_difference(goal - end)
    key("Eye", q.inverted() @ eye, q.inverted() @ (end - pos) + Z * 0.045)


bake(rig, tuple(counts.values()), pose)
