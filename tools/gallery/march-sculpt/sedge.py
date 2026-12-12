"""Galen Sedge, roadside flute seller. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
import bmesh
from pathlib import Path
from math import sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/galen_sedge"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Galen Sedge" and len(body.data.vertices) > 0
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
    ankle = V((side * 0.159, -side * 0.071, 0.13))
    start = hip + X * 0.109 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.121
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)


arms = {}
names = ["Thumb", "Index", "Middle", "Ring", "Little"]
digits = {}
# The first hand covers the upper register and the second takes the
# three holes near the bell. The grip and mouth travel as one frame.
mouth = V((0.034, -0.129, 1.636))
axis = V((0.27, -0.693, -0.67)).normalized()
across = axis.cross(X).normalized()
rail = across.cross(axis).normalized()
grips = {}
tugs = {}
for side in (-1, 1):
    s = "." + str(side)
    a = V((side * 0.182, 0.006, 1.464))
    e = V((side * 0.227, -0.139, 1.205))
    g = mouth + axis * (0.132 if side > 0 else 0.257)
    w = g + V((side * 0.089, 0.034, -0.051))
    rows = [
        [
            g + V((side * x, y, z))
            for x, y, z in [
                (0.051, 0.016, -0.026),
                (0.024, 0.032, -0.025),
                (-0.007, 0.019, -0.021),
                (-0.016, 0.012, -0.009),
            ]
        ]
    ]
    for i in range(4):
        rows.append(
            [
                g
                + axis * (0.022 * i - 0.031)
                + rail * side * (0.052 - 0.072 * t)
                + across * (0.018 + 0.013 * sin(pi * t) - 0.011 * t * t)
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
    joint("Hem" + s, hip + X * 0.098 * side, hip + X * 0.253 * side - Z * 0.655, "Root")
    grips[side] = g
    tugs[side] = "Implement" if side > 0 else "Low grip"
    joint(tugs[side], g, g + axis * 0.067, "Hand" + s)
joint("Case", V((-0.218, -0.137, 1.114)), V((-0.315, -0.226, 0.753)), "Root")
joint("Scarf", V((0.077, -0.137, 1.477)), V((0.131, -0.264, 0.965)), "Spine")
joint("Shawl", V((-0.111, 0.121, 1.451)), V((-0.174, 0.231, 0.873)), "Spine")
for i in range(3):
    joint(f"Note.{i}", hip, hip + Z * 0.048, "Root")
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(966)
front = paint("Graven Road", folder / "march-concepts/galen_sedge.webp")
back = paint("Cobbles", folder / "march-back-paintings/galen_sedge-rear.webp")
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
    if radius(0.5) > 0.012 and not hair:
        b.tube("Cord", fn, radius, mat, n)
        return
    # A separate, lighter cross section for individual stitches and
    # flyaway hair. Transport each section to avoid twisting the seam.
    sides = 4 if radius(0.5) < 0.003 else 5
    if hair:
        sides = 3 if radius(0.5) < 0.0027 else 4
    n = max(3, round((0.415 if hair else 0.619) * n))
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
    d = (v - mid) * 2.811
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x *= 0.997 - 0.128 * ease((-z - 0.038) / 0.041)
    z *= 1.038
    y -= 0.003 * ease((y - 0.023) / 0.023)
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


# The portrait looks over the road verge. Fit both lids to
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
            (ink, 0.00621, 0.00019),
            (iris, 0.00539, 0.000337),
            (ink, 0.00337, 0.00049),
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
        "galen_sedge",
        rig,
        b,
        front,
        face,
        0.214,
        -0.143,
        1,
        False,
        0.409,
        0.00147,
        landmarks=coords,
    )
for name, rgb, rough in [
    ("Warm sclera", (0.174, 0.104, 0.081), 0.72),
    ("Hazel", (0.012, 0.023, 0.021), 0.47),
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
    lower = ease((627 * v - 59) / 4.5)
    middle = ease((627 * u - 315) / 12)
    return (
        u + 0.011 * ease((312 - 627 * u) / 12) - 0.0085 * lower * middle,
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
# projection would drag eyebrow and ear pixels all around his skull.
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
x = 314 - 5 * np.sin(a) * np.cos(r * pi / 2) + 4 * np.sin(5 * v + a) * np.sin(v * pi)
z = 52 - 3 * np.cos(a) * np.cos(r * pi / 2) + 2 * np.sin(10 * a + 7 * v) * (1 - r)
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

    tube(brow, lambda t: 0.0004 + 0.00273 * sin(2.92 * t), umber, 21)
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

    tube(lip, lambda t: 0.0015 * sin(t * pi), mat, 28)
b.bone = "Spine"


# Shape the sternomastoid ridges from the clavicles to just behind
# the ears. Tuck the nape inside the occiput and blend the neck
# into the head joint across its full range of rotation.
def neck(t, v):
    a = tau * t
    f = ease((v - 0.367) / 0.633)
    d = 0.227 * f
    upper = ease((v - 0.764) / 0.236)
    ridges = (
        0.009
        * sin(pi * v) ** 2
        * (max(0, cos(abs((a + pi) % tau - pi) - (0.173 + 1.466 * v)))) ** 27
    )
    r = 0.054 + 0.052 * (1 - v) ** 2 + 0.009 * f - 0.031 * upper + ridges
    front = (r + 0.005) * cos(a)
    return V(
        (
            0.009 * f + r * sin(a) * cos(d) + front * sin(d),
            -0.023 * f + r * sin(a) * sin(d) - front * cos(d) + 0.014 * (1 - v),
            1.437 + 0.267 * v,
        )
    )


cloth(neck, 60, 31, front, lambda t, v: px(322 + 6 * cos(t * tau + v), 95 - 14 * v))
b.bone = "Head"
curls = [
    material(f"Smoked oak {i}", c)
    for i, c in enumerate(
        [
            (0.037, 0.022, 0.014),
            (0.071, 0.051, 0.033),
            (0.124, 0.109, 0.091),
            (0.177, 0.161, 0.146),
            (0.23, 0.218, 0.193),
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
        lambda t: r * (0.128 + 0.872 * ease(t / 0.133)) * (1 - 0.929 * t),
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
    p = v * (1.836 - 0.939 * cos(a) + 0.047 * cos(7 * a))
    return loc(
        (0.096 + r) * sin(a) * sin(p),
        (0.107 + r) * cos(a) * sin(p) - 0.014,
        0.011 + (0.107 + r) * cos(p),
    )


b.grid("Hair", lambda t, v: cap(t * tau, v), 43, 17, curls[0])
# Silver curls turning back over the ears, with a high central part.
for side in (-1, 1):
    for i in range(28):
        f = i / 27
        p = cap(side * (0.05 + 1.739 * f), 0.913)
        h = loc(
            side * (0.056 + 0.091 * f + 0.019 * cos(3 * i)),
            0.111 - 0.133 * f,
            0.089 - 0.087 * f + 0.009 * cos(4 * i),
        )
        r = loc(
            side * (0.072 - 0.006 * f + 0.023 * sin(6 * i)),
            -0.081 - 0.063 * f,
            0.079 - 0.153 * f,
        )

        def comb(t):
            return arc(p, h, r, t) + (0.016 * sin(t * pi)) * (
                Z * sin(16 * t + i * 2.361) + right * cos(13 * t + 1.715 * i)
            )

        lock(comb, 0.009, i % 3, 37)
        tube(
            lambda t: comb(t) + up * 0.006 + right * 0.008 * side,
            lambda t: 0.00215 * sin(pi * t),
            curls[2 + i % 3],
            41,
        )
    for i in range(19):
        a = side * (1.021 + 0.113 * i)
        p = cap(a, 0.535)
        q = loc(
            side * 0.158 * cos(0.065 * i),
            0.001 - 0.218 * sin(0.073 * i),
            0.041 - 0.073 * sin(0.13 * i),
        )
        h = loc(
            0.068 * side * cos(0.065 * i),
            -0.029 - 0.077 * sin(0.081 * i),
            -0.114 + 0.036 * cos(i),
        )
        lock(
            lambda t: arc(p, q, h, t)
            + 0.008 * (right * sin(16 * t + i) + forward * cos(13 * t + i * 0.388)),
            0.0103,
            i % 4,
            37,
        )
    # Sideburns follow the measured jaw. Vary pointed salt-and-pepper
    # tufts across the chin, leaving a visible gap at the lower lip.
    ids = [234, 93, 132, 58, 172, 136, 150, 149, 176, 148, 152]
    if side > 0:
        ids = [mirror[i] for i in ids]

    def along(t):
        i = max(0, min(9, int(10 * t)))
        return points[ids[i]].lerp(points[ids[i + 1]], 10 * t - i)

    for j in range(37):
        t = j / 37
        p = along(t)
        out = right * side * cos(t * pi / 2) + forward * sin(t * pi / 2)
        head = (
            p
            + up * (0.014 + 0.017 * abs(sin(6 * t)) + 0.008 * cos(2 * j))
            + out * 0.006
            - right * 0.006 * side
        )
        end = p - up * (0.016 + 0.052 * t + 0.032 * sin(j * 4.2) ** 2) + out * 0.004
        lock(
            lambda t: arc(head, p + out * 0.024, end, t)
            + right * 0.004 * sin(9 * t + j * 2.71),
            0.0089,
            j % 3,
            15,
        )
    for j in range(16):
        f = j / 16
        p = points[0] + up * (0.014 + 0.004 * f) + right * side * 0.003 * f
        r = (
            points[61 if side < 0 else 291]
            + up * (0.014 - 0.016 * f)
            + right * side * (0.014 + 0.004 * f)
        )
        lock(
            lambda t: arc(
                p, points[0] + up * 0.016 + forward * 0.011 + right * side * 0.019, r, t
            )
            + up * 0.0017 * sin(11 * t + j),
            0.00436,
            1 + j % 2,
            13,
        )
    for j in range(12):
        p = loc(0.091 * side, 0.011, 0.027 - 0.007 * j)
        r = along(0.301) + right * side * 0.008
        lock(
            lambda t: arc(p, loc(0.107 * side, 0.026, -0.039), r, t), 0.0067, j % 3, 18
        )
    for j in range(22):
        f = j / 22
        p = cap(side * (0.169 + 1.417 * f), 0.945)
        r = loc(
            side * (0.017 + 0.112 * f),
            0.076 - 0.077 * f,
            0.094 - 0.089 * f + 0.011 * cos(7 * j),
        )
        h = loc(side * (0.069 + 0.056 * f), 0.106 - 0.046 * f, 0.146 - 0.088 * f)
        lock(
            lambda t: arc(r, h, p, t)
            + 0.006 * right * cos(9 * t + j)
            + 0.008 * up * sin(12 * t + j * 2),
            0.008,
            j % 4,
            23,
        )
        a = along(0.43 + 0.559 * f)
        q = a + up * 0.028 + forward * 0.01 + right * 0.009 * side
        z = a - up * (0.036 + 0.021 * sin(4 * j) ** 2) + forward * 0.014
        lock(
            lambda t: arc(q, a + forward * 0.023, z, t)
            + right * 0.003 * cos(11 * t + j),
            0.0056,
            j % 5,
            19,
        )
for j in range(44):
    f = j / 43
    p = points[17] + right * 0.061 * (f - 0.5) + up * (0.009 + 0.011 * cos(f * tau))
    q = p - up * 0.021 + forward * 0.022
    r = p - up * (0.095 + 0.026 * sin(4 * j) ** 2) + forward * 0.004
    lock(lambda t: arc(p, q, r, t) + 0.005 * right * sin(11 * t + j), 0.0061, j % 5, 16)
for sign in (-1, 1):
    for i in range(17):
        p = cap(sign * (1.284 + 0.099 * i), 0.695)
        q = loc(
            sign * (0.133 - 0.074 * sin(i * 0.084)),
            -0.111 * sin(i * 0.093),
            -0.051 - 0.066 * sin(i * 0.161),
        )
        h = loc(sign * 0.139, -0.179 * sin(i * 0.131), -0.042)
        lock(
            lambda t: arc(p, h, q, t)
            + 0.013 * (up * cos(17 * t + 0.4 * i) + right * sin(14 * t + 2.387 * i)),
            0.0096,
            i % 4,
            36,
        )
# Long-weathered felt. The lowered side carries stitch repairs and
# overhead sun catches the exposed edge of the brass-bound cord.
band = material("Chestnut", (0.065, 0.024, 0.011))
dust = material("Tan", (0.204, 0.111, 0.051))


def brim(t, v):
    a = tau * t
    r = 0.093 + 0.119 * v + 0.011 * v * sin(5 * a + v * 3)
    return loc(
        r * sin(a),
        0.949 * r * cos(a) - 0.018,
        0.079
        - 0.021 * v * v
        + 0.031 * cos(a)
        + r * 0.171 * sin(a)
        + 0.019 * v * sin(3 * a + v)
        + 0.005 * sin(14 * a) * v,
    )


cloth(brim, 93, 19, back, lambda t, v: px(308 + 13 * sin(t * tau * 2), 41 + 11 * v))
b.grid("Facing", lambda t, v: brim(t, v) - Z * 0.006, 93, 13, band)
tube(lambda t: brim(t, 1) - Z * 0.003, 0.0051, band, 87)
for i in range(91):
    tube(lambda t: brim((i + 0.617 * t) / 91, 0.986) + Z * 0.0015, 0.00187, dust, 6)


def crown(t, v):
    a = tau * t
    r = 0.136 - 0.041 * v + 0.004 * sin(a * 7 + v * 3) + 0.003 * cos(v * 10)
    return loc(
        r * sin(a),
        r * cos(a) - 0.018,
        0.068
        + 0.076 * v
        + 0.029 * cos(a)
        + 0.017 * sin(a)
        + 0.008 * sin(v * 3 + a * 4),
    )


cloth(crown, 61, 19, front, lambda t, v: px(298 + 8 * sin(t * tau), 23 + 7 * v))
b.grid(
    "Pinched crown",
    lambda t, v: crown(t, 1).lerp(loc(0, -0.018, 0.146), v) - Z * 0.018 * sin(pi * v),
    61,
    11,
    band,
)
for i in range(3):
    tube(
        lambda t: crown(t, 0.131 + 0.054 * i + 0.046 * sin(tau * t * 3 + i * 0.417)),
        0.0071,
        dust if i == 1 else band,
        57,
    )
p = crown(0.069, 0.166) + right * 0.008 + forward * 0.011
loop(p, right * 0.017, up * 0.014, 0.0038, brass, 18)
b.grid("Felt join", lambda t, v: crown(t, 0).lerp(brim(t, 0.367), v), 79, 6, band)
b.grid("Head band", lambda t, v: crown(t, 0.238).lerp(brim(t, 0.019), v), 67, 7, band)
for j in range(18):
    p = crown(j / 18, 0.241)
    sphere(p, (0.0036,) * 3, brass, 7)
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
            (366 if side > 0 else 272) + 9 * sin(t * tau),
            (572 if side > 0 else 560) - 26 * v,
        ),
    )
    b.grid("Tread", lambda t, v: shoe(t, 0).lerp(base, v), 43, 5, night)
    for j in (1, 2):
        tube(lambda t: shoe(t, j / 7), 0.006, knot if j == 2 else night, 41)
    for j in range(34):
        tube(lambda t: shoe((j + 0.65 * t) / 34, 2 / 7), 0.0023, thread, 5)
    b.bone = "Shin" + s

    def boot(t, v):
        p = h.lerp(k, -0.047 + 0.817 * v)
        a = t * tau
        r = (
            0.081
            + 0.006 * v
            + 0.008 * cos(7 * a + v * 4)
            + 0.008 * cos(v * 29 + 4 * sin(a)) * (1 - v)
        )
        return p + V((r * sin(a), -(r + 0.003) * cos(a), 0.017 * sin(a * 3 + v * 8)))

    cloth(
        boot,
        33,
        19,
        back,
        lambda t, v: px((352 if side > 0 else 272) + 8 * sin(t * tau), (571 - 51 * v)),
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
    tube(lambda t: h.lerp(k, 0.431 + 0.471 * t), 0.058, flesh, 12)

    def leg(t, v):
        u = t * tau
        r = (
            0.089
            + 0.014 * v
            + 0.008 * cos(u * 8 + v * 2)
            + 0.008 * cos(v * 29 + 2 * sin(u * 3))
        )
        return h.lerp(k, 0.677 + 0.486 * v) + V(
            (r * sin(u), -r * cos(u), 0.012 * cos(5 * u + v))
        )

    cloth(leg, 38, 18, back, lambda t, v: px(266 + 14 * sin(t * tau), 413 - 32 * v))
    b.grid("Turn", lambda t, v: leg(t, 0).lerp(h.lerp(k, 0.721), v), 38, 3, knot)
    for i in (0, 1):
        tube(
            lambda t: leg(t, 0.09 + 0.146 * i + 0.047 * sin(4 * tau * t)),
            0.008,
            knot,
            37,
        )

    def cuff(t, v):
        u = t * tau
        r = 0.111 + 0.009 * sin(6 * u + v) + 0.014 * (1 - v)
        return h.lerp(k, 0.596 + 0.306 * v) + V(
            (r * sin(u), -r * cos(u), 0.019 * sin(u))
        )

    cloth(
        cuff,
        42,
        14,
        front,
        lambda t, v: px((351 if side > 0 else 278) + 10 * sin(t * tau), 511 - 28 * v),
    )
    for k0 in (0, 1):
        tube(lambda t: cuff(t, k0), 0.0061, knot, 39)
    for j in range(15):
        tube(lambda t: cuff((j + 0.552 * t) / 15, 0.089), 0.0019, hemp, 6)
    b.bone = "Thigh" + s

    def thigh(t, v):
        u = t * tau
        r = 0.109 + 0.006 * cos(u * 8 + v * 2) + 0.012 * cos(v * 9 + 3 * sin(4 * u))
        return k.lerp(a, -0.102 + 1.277 * v) + V(
            (r * sin(u), -(r + 0.018 * v) * cos(u), 0.032 * sin(v * 3 + u))
        )

    cloth(thigh, 41, 21, front, lambda t, v: px(213 + 11 * sin(t * tau), 449 - 31 * v))
    sphere(k, (0.106, 0.111, 0.117), night, 15)
b.bone = "Root"
sphere(hip, (0.184, 0.153, 0.167), night, 23)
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
    return V(
        (
            (1.091 * w + r) * sin(a),
            -(1.071 * d + r) * cos(a),
            z + 0.005 * cos(4 * a - 7 * v),
        )
    )


cloth(
    lambda t, v: blouse(t * tau, v),
    86,
    10,
    front,
    lambda t, v: px(268 + 8 * sin(6 * tau * t + v * 2), 191 - 53 * v),
)
b.grid("Liner", lambda t, v: blouse(t * tau, 0).lerp(hip, v), 86, 4, knot)
b.grid(
    "Collar return",
    lambda t, v: blouse(t * tau, 1).lerp(V((0, 0, 1.527)), v),
    86,
    4,
    strap,
)
# Split work coat.
b.bone = "Hem.1"


def apron(a, v):
    r = 0.191 + 0.131 * v + 0.016 * sin(11 * a + v * 4) + 0.017 * cos(6 * a + v * 3)
    return V(
        (
            r * sin(a),
            -(r - 0.063 * v) * cos(a),
            1.134
            - v
            * (0.587 + 0.031 * sin(7 * a) + 0.009 * cos(21 * a) + 0.034 * cos(2 * a)),
        )
    )


for i in range(4):

    def panel(t, v):
        return apron((t - 0.5) * (1.907 - 0.217 * v) + pi * i / 2, v)

    cloth(
        panel,
        34,
        23,
        back,
        lambda t, v: px((308 if i % 2 else 344) + 29 * t, 357 + 64 * v),
    )
    for k in (0, 1):
        tube(lambda t: panel(k, t), 0.0041, night, 26)
    for j in range(24):
        tube(
            lambda t: panel(j / 24, 1)
            + V((0.008 * sin(t * 8), 0.011 * t, -0.031 * t * sin(7 * j) ** 2)),
            0.0019,
            worn,
            6,
        )
b.bone = "Root"


def belt(t, v):
    a = t * tau
    return V(
        (
            (0.211 + 0.017 * v) * sin(a),
            -(0.179 + 0.036 * v) * cos(a),
            1.118 - 0.092 * v + 0.013 * sin(2 * a + 2 * v),
        )
    )


cloth(belt, 58, 9, back, lambda t, v: px(353 + 9 * sin(t * tau), 224 + 12 * v))
for k in (0, 1, 0.519):
    tube(lambda t: belt(t, k), 0.006, worn if k == 1 else knot, 57)
loop(belt(-0.044, 0.489) - Y * 0.014, X * 0.038, Z * 0.031, 0.0059, brass, 22)
for i in range(23):
    sphere(belt(i / 23, 0.652), (0.008,) * 3, iron, 8)
    if i % 3 == 0:
        tube(lambda t: belt(i / 23, t), 0.011, worn, 9)
# Flax overcoat. Deep split cuffs echo the worn triangular hem.
b.bone = "Hem.1"
for sign in (-1, 1):
    for j in range(6):

        def coat(t, v):
            a = sign * (0.138 + 0.522 * j + 0.609 * t + 0.091 * v)
            r = (
                0.233
                + 0.104 * v
                + 0.039 * v * sin(a) ** 2
                + 0.017 * sin(11 * a + 3 * v)
                + 0.016 * cos(a * 17 + v * 5)
            )
            return V(
                (
                    r * sin(a),
                    -(r - 0.037 * v) * cos(a),
                    1.132
                    - v
                    * (0.614 + 0.076 * sin(a * 3) + 0.068 * t + 0.014 * sin(31 * t)),
                )
            )

        cloth(coat, 23, 19, back, lambda t, v: px(291 + 31 * t, 291 + 113 * v))
        tube(lambda t: coat(1, t), 0.0054, hemp, 24)
        for i in range(21):
            tube(
                lambda t: coat(i / 21, 1)
                + V(
                    (
                        0.004 * t,
                        0.003 * sin(9 * t + i),
                        -(0.019 + 0.042 * sin(i) ** 2) * t,
                    )
                ),
                0.0021,
                hemp,
                7,
            )
b.bone = "Spine"
for sign in (-1, 1):

    def robe(t, v):
        a = sign * (0.113 + 3.106 * t + 0.11 * v)
        r = (
            0.219
            - 0.048 * v
            + 0.007 * sin(31 * t + v)
            + 0.008 * cos(17 * t - v * 4)
            - 0.073 * v**4
        )
        return V(
            (
                (r + 0.023 * v) * sin(a),
                -r * cos(a),
                1.071 + 0.432 * v + 0.013 * sin(6 * a + v),
            )
        )

    cloth(robe, 59, 23, back, lambda t, v: px(267 + 17 * t, 257 - 74 * v))
    for i in (0, 1):
        tube(lambda t: robe(i, t), 0.0047, hemp, 26)
    for j in range(27):
        tube(lambda t: robe(0.026, (j + 0.637 * t) / 27), 0.0017, worn, 7)

    def baldric(t, v):
        a = -1.217 + 2.013 * v + 0.207 * (t - 0.5)
        r = (0.247 - 0.054 * v + 0.032 * sin(pi * v)) * cos(
            ease((v - 0.846) / 0.154) * pi * 0.5
        )
        return V(
            (
                (0.268 - 0.071 * v) * sin(a),
                r * sign * cos(a),
                1.079 + 0.479 * v - 0.019 * t - 0.023 * ease((v - 0.854) / 0.146),
            )
        )

    cloth(baldric, 9, 28, back, lambda t, v: px(297 + 12 * t, 161 + 17 * v))
    for i in (0, 1):
        tube(lambda t: baldric(i, t), 0.0051, worn, 28)
        for j in range(28):
            tube(lambda t: baldric(i, (j + 0.49 * t) / 28), 0.0014, hemp, 5)
    for i in range(6):
        sphere(
            baldric(0.5, 0.106 + 0.129 * i) + Y * 0.006 * sign, (0.0059,) * 3, brass, 8
        )
    loop(
        baldric(0.5, 0.197) + Y * 0.007 * sign,
        (X + Z) * 0.028,
        (X - Z) * 0.019,
        0.0046,
        brass,
        17,
    )


def cowl(t, v):
    a = t * tau
    r = 0.099 + 0.108 * v + 0.009 * sin(a * 6 + v * 3) + 0.011 * cos(v * 18 + 3 * a)
    return V(
        (
            r * sin(a),
            -0.016 - r * cos(a),
            1.604
            - 0.157 * v
            - 0.029 * cos(a)
            - 0.079 * v * cos(a) ** 6
            + 0.008 * sin(2 * a + v * 7),
        )
    )


cloth(cowl, 61, 21, back, lambda t, v: px(334 + 6 * sin(t * tau * 4 + v), 114 + 18 * v))
b.grid("Fold", lambda t, v: cowl(t, 0).lerp(V((0, -0.011, 1.558)), v), 61, 5, night)
b.grid("Fold", lambda t, v: cowl(t, 1).lerp(V((0, 0, 1.373)), v), 61, 4, strap)
for sign in (-1, 1):
    b.bone = "Scarf" if sign < 0 else "Shawl"

    def drape(t, v):
        return V(
            (
                sign * (0.027 - 0.173 * t) + 0.056 * v,
                sign * (0.141 + 0.181 * v + 0.019 * sin(t * 14 + v * 3)),
                1.506 - (0.563 + 0.042 * sin(t * 6) + 0.12 * sign) * v,
            )
        )

    cloth(drape, 21, 19, front, lambda t, v: px(351 + 9 * t, 208 + 47 * v))
    for i in range(24):
        tube(
            lambda t: drape(i / 24, 1)
            + V((0.007 * sin(7 * t + i), 0.004 * t, -0.096 * t * sin(i) ** 2)),
            0.0027,
            berry,
            9,
        )
b.bone = "Spine"
for j in range(2):

    def scarfstrip(t, v):
        a = t * tau
        return cowl(t, 0.294 + 0.263 * j + 0.308 * v) + V(
            (0.014 * sin(a), -0.017 * cos(a), 0.012 * sin(2 * a + v * 4 + j))
        )

    cloth(
        scarfstrip,
        53,
        8,
        front,
        lambda t, v: px(348 + 7 * sin(t * tau * 3 + v), 184 + 13 * v + j * 9),
    )
    tube(lambda t: scarfstrip(t, 0), 0.0051, band, 47)
    b.grid(
        "Folded edge",
        lambda t, v: scarfstrip(t, 0).lerp(cowl(t, 0.321 + 0.257 * j), v),
        53,
        4,
        band,
    )
# Rolled linen turnbacks and bare hands playing the reed.
for side in (-1, 1):
    s = "." + str(side)
    a, e, w, c = arms[side]
    b.bone = "Spine"
    cloth(
        lambda t, v: a
        + V(
            (
                0.082 * sin(pi * v) * sin(t * tau),
                0.083 * sin(pi * v) * cos(t * tau),
                0.069 * cos(pi * v),
            )
        ),
        19,
        10,
        back,
        lambda t, v: px(268 + 9 * sin(t * tau), 168 + 18 * v),
    )
    b.bone = "Arm" + s
    along = (e - a).normalized()
    cross = along.cross(Y).normalized()
    depth = along.cross(cross)

    def sleeve(t, v):
        u = t * tau
        r = (
            0.068
            + 0.012 * sin(pi * v)
            + 0.007 * sin(8 * u + v * 3)
            + 0.007 * cos(21 * v + 2 * sin(4 * u))
        )
        return a.lerp(e, -0.084 + 1.083 * v) + r * (cross * sin(u) + depth * cos(u))

    cloth(
        sleeve,
        37,
        23,
        back,
        lambda t, v: px(266 + 8 * sin(t * tau + 2 * v), 169 + 37 * v),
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
    sphere(e, (0.073, 0.073, 0.073), night, 13)
    b.bone = "Forearm" + s
    along = (w - e).normalized()
    cross = along.cross(Z).normalized()
    depth = along.cross(cross)

    def forearm(t, v):
        a = t * tau
        r = 0.059 - 0.027 * v + 0.009 * sin(pi * v) + 0.003 * sin(4 * a + 3 * v)
        return e.lerp(w, v) + r * (cross * sin(a) + depth * cos(a))

    cloth(forearm, 32, 19, front, lambda t, v: px(341 + 4 * sin(t * tau), 129 - 12 * v))

    def gusset(t, v):
        a = t * tau
        r = (
            0.096
            - 0.018 * v
            + 0.011 * sin(a * 7 + 3 * v)
            + 0.012 * cos(v * 11 + 2 * sin(5 * a))
        )
        return e.lerp(w, -0.123 + 0.82 * v) + r * (cross * sin(a) + depth * cos(a))

    cloth(gusset, 47, 24, front, lambda t, v: px(281 + 11 * sin(t * tau), 179 - 49 * v))
    b.grid("Facing", lambda t, v: gusset(t, 1).lerp(forearm(t, 0.471), v), 47, 7, worn)
    for k in (0, 1):
        tube(lambda t: gusset(t, 0.798 + 0.11 * k), 0.0069, hemp, 43)
    for i in range(34):
        tube(
            lambda t: gusset(i / 34, 1)
            + V((0.004 * t, 0.009 * sin(6 * t + i), -0.041 * t * sin(i) ** 2)),
            0.0022,
            hemp,
            7,
        )
    for j in range(2):
        loop(
            w - along * (0.017 + 0.012 * j),
            cross * 0.036,
            depth * 0.037,
            0.0057,
            knot,
            19,
        )
    b.bone = "Hand" + s
    sphere(w, (0.034, 0.037, 0.033), flesh, 14)
    rows = digits[side]
    palm = w.lerp(rows[2][0], 0.606)
    sphere(palm, (0.041, 0.036, 0.039), flesh, 17)
    for j, path in enumerate(rows):
        knuckle = path[0]
        b.bone = "Hand" + s
        tube(lambda t: w.lerp(knuckle, t), 0.018 if j else 0.019, flesh, 9)
        if j:
            tube(
                lambda t: w.lerp(knuckle, t)
                + X * side * 0.012
                + Z * 0.011 * sin(pi * t),
                0.002,
                skin,
                9,
            )
        b.bone = names[j] + s

        def finger(t):
            i = max(0, min(2, int(3 * t)))
            f = t * 3 - i
            r, p, q, u = [path[min(3, max(0, k))] for k in range(i - 1, i + 3)]
            return p.lerp(q, f) + 0.5 * f * (1 - f) * (
                (1 - f) * (p * 2 - r - q) + f * (q * 2 - u - p)
            )

        radius = 0.0114 - 0.00077 * j
        tube(
            finger,
            lambda t: radius * (1 - 0.217 * t + 0.057 * cos(6 * pi * t)),
            flesh,
            16,
        )
        sphere(knuckle, (radius * 1.027,) * 3, flesh, 9)
        sphere(path[-1], (radius * 0.826,) * 3, flesh, 9)
        if j:
            sphere(finger(0.894) + across * 0.007, (0.005, 0.004, 0.006), skin, 9)
    b.bone = "Hand" + s
    tube(lambda t: w.lerp(palm, t), lambda t: 0.033 + 0.003 * t, flesh, 11)
    b.bone = "Forearm" + s
    tube(lambda t: w.lerp(e, t * 0.218), lambda t: 0.034 + 0.012 * t, flesh, 11)
# The playing reed follows his breath. The seven in the case wait
# in individual leather sockets and show differently bound ends.
cane = material("Reed cane", (0.314, 0.142, 0.037))
sun = material("Reed pith", (0.488, 0.255, 0.093))
hole = material("Bore", (0.009, 0.004, 0.002))


def pipe(p, d, u, v, r, length, solo):
    tube(
        lambda t: p + d * t * length,
        lambda t: r * (1 + 0.123 * cos(pi * t)),
        cane,
        21 if solo else 9,
    )
    for a in (0.093, 0.741, 0.806, 0.966):
        loop(
            p + d * length * a,
            u * r,
            v * r,
            0.16 * r,
            brass if a != 0.806 else band,
            17 if solo else 9,
        )
    for j in range(6):
        f = (
            [0.051, 0.073, 0.095, 0.177, 0.199, 0.221][j]
            if solo
            else (0.207 + 0.09 * j) * length
        )
        c = p + d * f + u * 0.993 * r
        sphere(c, (0.314 * r,) * 3, hole, 8)
    if solo:
        for i in range(7):
            a = tau * i / 7
            tube(
                lambda t: p + d * length * t + (u * cos(a) + v * sin(a)) * 0.969 * r,
                0.00081,
                sun,
                21,
            )
        tube(lambda t: p + d * length * (0.931 + 0.069 * t), 0.019, wood, 9)
    for i in (0, 1):
        c = p + d * length * i
        sphere(c, (0.941 * r,) * 3, hole, 9)
        loop(c, u * r, v * r, 0.136 * r, sun, 11)


b.bone = "Implement"
lip = (points[13] + points[14]) / 2
tube(
    lambda t: lip.lerp(mouth + axis * 0.068, t), lambda t: 0.0098 + 0.0051 * t, cane, 13
)
pipe(mouth + axis * 0.05, axis, across, rail, 0.0149, 0.311, True)
bell = mouth + axis * 0.361
b.bone = "Case"
case = V((-0.279, -0.176, 0.911))
slope = V((-0.273, -0.122, -0.955)).normalized()
x = V((0.831, -0.419, -0.186)).normalized()
y = slope.cross(x).normalized()
x = y.cross(slope).normalized()


def satchel(t, v):
    a = t * tau
    return case + 0.356 * (v - 0.39) * slope + 0.168 * sin(a) * x + 0.061 * cos(a) * y


cloth(satchel, 54, 16, front, lambda t, v: px(218 + 12 * sin(t * tau), 331 + 17 * v))
for j in (0, 1):
    b.grid(
        "Bottom",
        lambda t, v: satchel(t, j).lerp(case + 0.356 * (j - 0.39) * slope, v),
        54,
        4,
        band,
    )
    tube(lambda t: satchel(t, j), 0.007, worn, 39)
for j in range(7):
    p = (
        case
        + x * (j - 3) * 0.042
        + y * (0.074 - 0.003 * (j - 3) ** 2)
        + slope * (-0.159 + 0.021 * sin(j))
    )
    pipe(p, slope, y, x, 0.0157, 0.32 + 0.021 * cos(j * 3.17), False)
    tube(lambda t: p + slope * (0.132 + 0.174 * t), 0.021, worn, 13)
    loop(p + slope * 0.133, y * 0.022, x * 0.022, 0.004, band, 13)
    sphere(p + slope * 0.197 + y * 0.021, (0.0047,) * 3, brass, 7)


def pocket(t, v):
    a = pi * (t - 0.5)
    return (
        case
        + X * 0.007
        + 0.193 * sin(a) * x
        + 0.115 * cos(a) * y
        + slope * (0.059 + 0.127 * v + 0.016 * sin(a * 2))
    )


cloth(pocket, 28, 12, front, lambda t, v: px(209 + 58 * t, 339 + 16 * v))
for j in (0, 1):
    tube(lambda t: pocket(t, j), 0.0057, band, 31)
    for i in range(21):
        tube(lambda t: pocket((i + 0.613 * t) / 21, j) + y * 0.005, 0.0017, dust, 5)
tube(lambda t: pocket(0.5, t), 0.013, band, 14)
loop(pocket(0.5, 0.364) + y * 0.014, x * 0.022, slope * 0.018, 0.0039, brass, 19)
for j in (-1, 1):
    p = case + x * 0.134 * j - slope * 0.113
    loop(p, x * 0.026, slope * 0.026, 0.0051, brass, 19)
    tube(lambda t: p.lerp(V((-0.219, -0.133, 1.178)), t), 0.014, band, 15)
# Each air ring curls into a tiny arc of reed leaves.
pearl = material("Reed gold", (0.633, 0.387, 0.112))
jade = material("Woodbine", (0.163, 0.301, 0.194))
for i in range(3):
    b.bone = f"Note.{i}"
    r = 0.201 - 0.032 * i

    def pulse(t):
        a = t * tau
        return hip + r * (X * sin(a) + Z * cos(a)) + Y * (0.027 * sin(4 * a + i))

    tube(
        pulse,
        lambda t: 0.0037 + 0.009 * sin(t * pi * 3) ** 2,
        pearl if i != 1 else jade,
        49,
    )
    for j in range(9):
        p = pulse(j / 9)
        d = V((cos(j * tau / 9), 0.122, -sin(j * tau / 9)))
        u = (p - hip).normalized()
        b.grid(
            "Oat",
            lambda t, v: p
            + d * 0.061 * t
            + u * (0.046 * t + 0.013 * sin(t * pi) * cos(v * tau))
            + Y * 0.008 * sin(t * pi) * sin(v * tau),
            9,
            5,
            pearl if j % 2 else jade,
        )
finish(body, rig, None)
# Keep swept hair beneath the felt crown, including the flyaway
# fibres on the side opposite the brow buckle.
hair = {
    v
    for p in body.data.polygons
    if body.data.materials[p.material_index].name.startswith("Smoked oak")
    for v in p.vertices
}
for idx in hair:
    vert = body.data.vertices[idx]
    delta = vert.co - face
    x = right.dot(delta)
    y = forward.dot(delta) + 0.018
    z = up.dot(delta)
    radius = sqrt(x * x + y * y)
    capHeight = 0.066 + 0.026 * y / 0.113 + 0.019 * x / 0.113
    f = ease((z - capHeight + 0.029) / 0.042)
    lim = 0.102 - 0.021 * ease((z - 0.082) / 0.057)
    if radius > lim:
        vert.co -= (right * x + forward * y) * f * (1 - lim / radius)
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
    if name == "Hem.1":
        f = ease((1.124 - z) / 0.542)
        left = ease((0.181 - x) / 0.362)
        bind(v, {"Hem.1": f * (1 - left), "Hem.-1": f * left, "Root": 1 - f})
    elif name == "Spine" and z > 1.545 and x * x + y * y < 0.007:
        f = ease((z - 1.545) / 0.087)
        bind(v, {"Head": f, "Spine": 1 - f})
    elif name == "Spine" and z < 1.337:
        f = ease((z - 1.131) / 0.181)
        bind(v, {"Root": 1 - f, "Spine": f})
counts = dict(Idle=144, Move=42, Attack=69, Hit=20, Victory=117, Yield=66)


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
    breath = sin(p) * (name == "Idle")
    listen = beat("Idle", 0.01, 0.174, 0.233, 0.472)
    answer = beat("Idle", 0.329, 0.574, 0.693, 0.941)
    # Take the reed away to inhale. The next three notes descend
    # in thirds as he bows and the case swings out on its strap.
    inhale = beat("Attack", 0.009, 0.148, 0.187, 0.289)
    rise = beat("Attack", 0.088, 0.279, 0.306, 0.451)
    play = beat("Attack", 0.249, 0.421, 0.447, 0.638)
    down = beat("Attack", 0.341, 0.529, 0.559, 0.796)
    turn = beat("Attack", 0.496, 0.673, 0.697, 0.882)
    rest = beat("Attack", 0.733, 0.836, 0.864, 0.976)
    hit = beat("Hit", 0.001, 0.196, 0.223, 0.604)
    tuck = beat("Hit", 0.184, 0.451, 0.566, 0.962)
    listen2 = beat("Victory", 0.027, 0.214, 0.267, 0.409)
    trill = beat("Victory", 0.166, 0.379, 0.733, 0.876)
    swing = beat("Victory", 0.387, 0.551, 0.654, 0.865)
    bow = beat("Victory", 0.671, 0.819, 0.87, 0.982)
    fold = beat("Yield", 0.017, 0.39)
    sink = beat("Yield", 0.242, 0.957)
    shift = V(
        (
            0.039 * pace
            + 0.047 * listen
            - 0.053 * answer
            - 0.041 * inhale
            + 0.089 * rise
            - 0.039 * play
            - 0.047 * down
            + 0.091 * turn
            - 0.032 * rest
            + 0.076 * hit
            - 0.067 * tuck
            - 0.058 * listen2
            + 0.061 * trill
            - 0.095 * swing
            + 0.048 * bow
            - 0.077 * fold
            + 0.121 * sink,
            0.014 * breath
            + 0.031 * listen
            - 0.037 * answer
            - 0.027 * inhale
            + 0.059 * rise
            - 0.097 * play
            - 0.083 * down
            + 0.016 * turn
            - 0.029 * rest
            + 0.121 * hit
            - 0.063 * tuck
            + 0.047 * listen2
            - 0.014 * trill
            - 0.076 * swing
            - 0.053 * bow
            - 0.043 * fold
            - 0.106 * sink,
            -0.029 * pace**2
            + 0.008 * breath
            - 0.019 * listen
            - 0.022 * answer
            - 0.042 * inhale
            + 0.016 * rise
            - 0.047 * play
            - 0.063 * down
            - 0.041 * turn
            - 0.026 * rest
            - 0.074 * hit
            - 0.124 * tuck
            - 0.036 * listen2
            + 0.009 * trill
            - 0.021 * swing
            - 0.098 * bow
            - 0.071 * fold
            - 0.177 * sink,
        )
    )
    yaw = (
        0.127 * pace
        - 0.176 * listen
        + 0.258 * answer
        - 0.236 * inhale
        + 0.281 * rise
        - 0.197 * play
        - 0.194 * down
        + 0.379 * turn
        - 0.181 * rest
        + 0.364 * hit
        - 0.281 * tuck
        - 0.273 * listen2
        + 0.297 * trill
        - 0.657 * swing
        + 0.33 * bow
        - 0.269 * fold
        + 0.297 * sink
    )
    pitch = (
        0.062 * pace**2
        - 0.028 * breath
        - 0.122 * listen
        + 0.139 * answer
        + 0.097 * inhale
        - 0.184 * rise
        + 0.089 * play
        + 0.252 * down
        - 0.116 * turn
        + 0.092 * rest
        - 0.247 * hit
        + 0.283 * tuck
        - 0.113 * listen2
        - 0.181 * trill
        + 0.169 * swing
        + 0.293 * bow
        + 0.13 * fold
        + 0.379 * sink
    )
    roll = (
        0.052 * pace
        + 0.091 * listen
        - 0.119 * answer
        - 0.156 * inhale
        + 0.141 * rise
        - 0.093 * play
        - 0.069 * down
        + 0.188 * turn
        - 0.104 * rest
        + 0.172 * hit
        - 0.188 * tuck
        - 0.144 * listen2
        + 0.181 * trill
        - 0.293 * swing
        + 0.177 * bow
        - 0.144 * fold
        + 0.186 * sink
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, roll)
    head = (
        Q(
            Z,
            -0.592 * yaw
            - 0.278 * listen
            + 0.153 * answer
            - 0.186 * inhale
            + 0.094 * rise
            - 0.125 * play
            + 0.046 * down
            + 0.169 * turn
            - 0.198 * rest
            + 0.271 * hit
            - 0.234 * tuck
            - 0.282 * listen2
            + 0.168 * trill
            - 0.314 * swing
            + 0.231 * bow
            - 0.296 * fold
            + 0.199 * sink,
        )
        @ Q(
            X,
            -0.024 * pace
            + 0.028 * breath
            - 0.121 * listen
            + 0.072 * answer
            + 0.149 * inhale
            - 0.139 * rise
            - 0.216 * play
            - 0.103 * down
            + 0.091 * turn
            + 0.074 * rest
            - 0.146 * hit
            + 0.233 * tuck
            - 0.179 * listen2
            - 0.112 * trill
            + 0.04 * swing
            + 0.16 * bow
            + 0.179 * fold
            + 0.233 * sink,
        )
        @ Q(
            Y,
            -0.647 * roll
            + 0.126 * listen
            - 0.139 * answer
            + 0.066 * rise
            + 0.173 * trill
            - 0.233 * swing,
        )
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    key("Head", head)
    sway = (
        0.134 * pace
        + 0.024 * breath
        + 0.118 * listen
        - 0.154 * answer
        - 0.109 * inhale
        + 0.211 * rise
        - 0.142 * play
        - 0.13 * down
        + 0.273 * turn
        - 0.172 * rest
        + 0.252 * hit
        - 0.243 * tuck
        - 0.191 * listen2
        + 0.219 * trill
        - 0.316 * swing
        + 0.171 * bow
        - 0.171 * fold
        + 0.234 * sink
    )
    key(
        "Case",
        Q(Y, 0.562 * abs(sway))
        @ Q(X, -0.134 * abs(pace) - 0.649 * abs(sway) - 0.313 * sink),
    )
    key(
        "Scarf",
        Q(Y, -0.713 * sway)
        @ Q(X, -0.048 * abs(pace) - 0.83 * abs(sway) - 0.256 * sink),
    )
    key(
        "Shawl",
        Q(Y, 0.819 * sway) @ Q(X, 0.071 * abs(pace) + 0.713 * abs(sway) + 0.213 * sink),
    )
    pivot = face - Z * 0.083
    release = (
        0.31 * listen
        + 0.51 * inhale
        + 0.37 * hit
        + 0.72 * tuck
        + 0.39 * listen2
        + 0.48 * bow
        + 0.917 * fold
    )
    embouchure = (
        pivot
        + head @ (lip - pivot)
        + V((0.025 * release, -0.135 * release, -0.174 * release))
    )
    reed = (
        head
        @ Q(Y, 0.318 * release - 0.112 * turn + 0.067 * trill)
        @ Q(
            X,
            -0.283 * release
            + 0.117 * rise
            - 0.057 * down
            + 0.144 * trill
            - 0.069 * swing,
        )
        @ Q(Z, -0.119 * release + 0.071 * play)
    )
    for side in (-1, 1):
        s = "." + str(side)
        a, k, h = legs[s]
        step = beat("Attack", 0.144, 0.37, 0.507, 0.737) if side < 0 else 0
        target = (
            h
            + Y * (0.153 * side * walk * cos(p) - 0.271 * step)
            + Z * (0.084 * max(0, side * pace) ** 2 + 0.367 * step * (1 - step))
        )
        upper, lower, ext = solve(a, k, h, target - a - shift)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted())
        key(
            "Hem" + s,
            Q(
                X,
                0.163 * side * cos(p) * walk
                - 0.269 * step
                - 0.091 * answer
                - 0.084 * inhale
                - 0.118 * play
                - 0.141 * down
                - 0.096 * turn
                - 0.103 * hit
                - 0.176 * tuck
                - 0.129 * swing
                - 0.107 * bow
                - 0.186 * fold
                - 0.137 * sink,
            )
            @ Q(
                Y,
                -side
                * (
                    0.084 * abs(pace)
                    + 0.091 * inhale
                    + 0.094 * down
                    + 0.077 * hit
                    + 0.146 * tuck
                    + 0.095 * swing
                    + 0.188 * sink
                ),
            ),
            Z * (0.076 * sink + 0.013 * tuck),
        )
        a, e, w, c = arms[side]
        d = embouchure + reed @ (w - lip) - a
        upper, lower, ext = solve(a, e, w, d)
        key("Arm" + s, upper, ext)
        key("Forearm" + s, upper.inverted() @ lower)
        key("Hand" + s, lower.inverted() @ reed)
        for i, n in enumerate(names):
            active = 1 - ease(release)
            phase = (1 - cos(p * (3 + i % 3))) * 0.5
            accent = 0.18 + 0.14 * cos((i + side) * 1.623 + sin(7 * p))
            angle = (0.614 if i else 0.062) * phase * active * (0.578 + accent)
            key(n + s, Q(axis, side * angle))
        key(tugs[side])
    world = hip + shift + spine @ (embouchure + reed @ (bell - lip) - hip)
    for i in range(3):
        delay = 0.048 * i
        u = beat(
            "Attack", 0.263 + delay, 35 / 69 + delay, 35 / 69 + delay, 0.796 + delay
        )
        glow = beat(
            "Attack", 0.282 + delay, 0.412 + delay, 0.555 + delay, 0.653 + delay
        )
        high = beat(
            "Victory", 0.277 + delay, 0.503 + delay, 0.591 + delay, 0.698 + delay
        )
        v = beat("Victory", 0.261 + delay, 0.651 + delay, 0.713 + delay, 0.836 + delay)
        q = world.lerp(V((0.097 * sin(i * 3), -1.62 + 0.137 * i, 1.28 - 0.136 * i)), u)
        q += V((-0.661 * v, -0.57 * v, 0.68 * v))
        label = f"Note.{i}"
        key(label, Q(Y, -3.4 * u + 1.873 * v) @ Q(X, 0.227 * high), q - hip - shift)
        bone = rig.pose.bones[label]
        bone.scale = (0.001 + glow * (0.236 + 0.761 * u) + high * 0.504,) * 3
        bone.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
