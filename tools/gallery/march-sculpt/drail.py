"""Tess Drail, hull tapper. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
import bmesh
from pathlib import Path
from math import sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/tess_drail"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Tess Drail" and len(body.data.vertices) == 17487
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
    ankle = V((side * 0.213, -side * 0.082, 0.13))
    start = hip + X * 0.109 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.121
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)


arms = {}
names = ["Thumb", "Index", "Middle", "Ring", "Little"]
digits = {}
# One wrist loop on each padded tapper. The mallets hang from
# the grips when relaxed, so the cords must travel with the hands.
grips = {}
hammers = {-1: "Implement", 1: "Sounder"}
for side in (-1, 1):
    s = "." + str(side)
    a = V((side * 0.183, 0.009, 1.471 + 0.011 * side))
    e = V((side * 0.246, -0.014, 1.196))
    w = V((side * 0.171, -0.203, 1.102 - 0.033 * side))
    grip = w + V((-0.043 * side, -0.071, 0.021))
    grips[side] = grip

    def wind(t, z, r):
        return grip + V((-side * r * sin(t), -r * cos(t), z))

    rows = [
        [
            wind(t, z, r)
            for t, z, r in [
                (2.151, 0.013, 0.053),
                (1.841, 0.041, 0.043),
                (1.169, 0.047, 0.032),
                (0.591, 0.044, 0.029),
            ]
        ]
    ]
    for i in range(4):
        rows.append(
            [
                wind(t - 0.051 * i, 0.033 - 0.022 * i + 0.004 * sin(j * 1.31), r)
                for j, (t, r) in enumerate(
                    [(-1.211, 0.046), (-0.404, 0.037), (0.396, 0.033), (1.274, 0.032)]
                )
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
    joint("Hem" + s, hip + X * 0.094 * side, hip + X * 0.248 * side - Z * 0.74, "Root")
    joint(hammers[side], grip, grip - Z * 0.378, "Hand" + s)
    joint("Loop" + s, grip + Z * 0.053, grip - Z * 0.127, hammers[side])
joint("Knot", V((-0.063, 0.084, 1.711)), V((-0.156, 0.193, 1.696)), "Head")
joint("Clasp", V((0.129, -0.139, 1.12)), V((0.172, -0.176, 0.836)), "Root")
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(966)
front = paint("Harbour", folder / "march-concepts/tess_drail.webp")
back = paint("Quayside", folder / "march-back-paintings/tess_drail-rear.webp")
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
    d = (v - mid) * 2.249
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x *= 0.996 - 0.113 * ease((-z - 0.038) / 0.041)
    z *= 1.077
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
        "tess_drail",
        rig,
        b,
        front,
        face,
        0.431,
        -0.156,
        1,
        False,
        0.547,
        0.00444,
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
    lower = ease((627 * v - 68) / 4.5)
    middle = ease((627 * u - 348) / 12)
    return (
        u + 0.011 * ease((345 - 627 * u) / 12) - 0.0085 * lower * middle,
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
x = 347 - 5 * np.sin(a) * np.cos(r * pi / 2) + 4 * np.sin(5 * v + a) * np.sin(v * pi)
z = 54 - 3 * np.cos(a) * np.cos(r * pi / 2) + 2 * np.sin(10 * a + 7 * v) * (1 - r)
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
    d = 0.431 * f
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


cloth(neck, 60, 31, front, lambda t, v: px(334 + 6 * cos(t * tau + v), 95 - 14 * v))
b.bone = "Head"
curls = [
    material(f"Smoked oak {i}", c)
    for i, c in enumerate(
        [
            (0.011, 0.006, 0.005),
            (0.019, 0.009, 0.007),
            (0.039, 0.017, 0.009),
            (0.056, 0.027, 0.012),
            (0.114, 0.053, 0.031),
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
        lambda t: r * (0.096 + 0.904 * ease(t / 0.137)) * (1 - 0.929 * t),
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
        (0.1 + r) * sin(a) * sin(p),
        (0.111 + r) * cos(a) * sin(p) - 0.014,
        0.011 + (0.119 + r) * cos(p),
    )


b.grid("Hair", lambda t, v: cap(t * tau, v), 43, 17, curls[0])
bun = loc(-0.047, -0.138, -0.022)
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
                    0.005 + 0.004 * cos(21 * t + i),
                )
            return arc(
                swept(0.6709),
                loc(0.059 * side, -0.152, 0.029 - 0.081 * u),
                bun,
                (t - 0.671) / 0.329,
            )

        lock(
            lambda t: swept(t) + right * 0.005 * sin(23 * t + i * 0.936),
            0.0092,
            i % 3,
            37,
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
        q = loc(side * (0.081 + 0.023 * f), 0.062 - 0.034 * f, 0.072 - 0.059 * f)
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
    for i in range(17):
        u = i / 16
        start = cap(side * (0.26 + 1.827 * u), 0.94)
        tuck = loc(side * (0.077 + 0.028 * u), 0.058 - 0.141 * u, 0.127 - 0.188 * u)
        end = loc(side * (0.081 + 0.034 * u), 0.061 - 0.126 * u, 0.049 - 0.134 * u)

        def cork(t):
            r = 0.012 * sin(t * pi)
            return arc(start, tuck, end, t) + r * (
                Z * cos(19 * t + 0.517 * i) + right * sin(19 * t + 0.517 * i)
            )

        lock(cork, 0.0051, 1 + i % 3, 37)
for i in range(7):
    start = cap(-0.814 - 0.049 * i, 0.709)
    end = loc(
        -0.147 - 0.063 * abs(sin(3 * i)),
        0.027 - 0.089 * cos(i),
        0.023 + 0.081 * cos(i * 0.838),
    )

    def fly(t):
        r = 0.017 * sin(t * pi * 0.835)
        return start.lerp(end, t) + r * (
            up * sin(15 * t + 0.49 * i) + forward * cos(14 * t + 0.38 * i)
        )

    lock(fly, 0.0043, i % 5, 67)
b.bone = "Knot"
for n in range(2):
    p = V((-0.091, 0.115 + 0.039 * n, 1.742 - 0.047 * n))
    sphere(p, (0.065 - 0.019 * n, 0.054, 0.059), curls[0], 21)
    for i in range(24):
        a = i * tau / 24
        d = right * sin(a) + up * cos(a)

        def knotcurl(t):
            return (
                p
                + d * ((0.069 - 0.018 * n) * sin(pi * t) + 0.008 * cos(13 * t + a))
                + 0.059 * forward * cos(pi * t)
                + 0.019 * (right * cos(a) - up * sin(a)) * sin(9 * t + a)
            )

        tube(knotcurl, 0.0087, curls[i % 3], 21)
        lock(
            lambda t: knotcurl(t) + d * (0.009 + 0.006 * sin(i + 18 * t)),
            0.0046,
            1 + i % 4,
            29,
        )
    loop(p - Z * 0.053, X * (0.046 - 0.013 * n), Y * 0.041, 0.006, knot, 24)
b.bone = "Head"
for side in (-1, 1):
    for i in range(19):
        p = cap((0.029 + 0.059 * i) * side, 0.963)
        q = loc(side * 0.052, 0.099, 0.148 - 0.042 * i / 18)
        h = loc(side * 0.079, -0.041, 0.089 - 0.057 * i / 18)
        lock(
            lambda t: arc(p, q, h, t) + Z * 0.008 * sin(18 * t + 0.731 * i),
            0.0071,
            i % 4,
            34,
        )
for i in range(24):
    p = cap(-0.246 + 0.017 * i, 0.959, 0.003)
    q = loc(-0.018, 0.108, 0.144)
    h = loc(-0.054, -0.051, 0.106)
    lock(
        lambda t: arc(p, q, h, t)
        + X * 0.016 * sin(14 * t + i * 0.446)
        + Z * 0.009 * cos(12 * t + i),
        0.0071,
        i % 4,
        33,
    )
# Tuck sideburns behind the helix, tapering both ends into the hair.
for side in (-1, 1):
    for i in range(25):
        f = i / 24
        p = cap(side * (0.42 + 1.22 * f), 0.799)
        q = loc(side * 0.119, 0.077 - 0.072 * f, 0.079 - 0.048 * f)
        h = loc(side * 0.077, -0.094, 0.017 - 0.061 * f)

        def strand(t):
            return (
                arc(p, q, h, t)
                + Z * 0.014 * sin(t * 15 + f * 9) * sin(pi * t)
                + X * 0.006 * sin(12 * t + i * 0.45)
            )

        tube(strand, lambda t: 0.0057 * sin(t * pi), curls[i % 4], 37)
b.bone = "Knot"
for j in range(17):
    p = V((-0.094, 0.141, 1.733))
    end = p + V(
        (
            -0.12 - 0.072 * cos(7 * j),
            0.054 + 0.031 * cos(9 * j),
            -0.044 - 0.136 * abs(sin(j)),
        )
    )

    def curl(t):
        return p.lerp(end, t) + 0.018 * (
            X * sin(21 * t + j * 0.543)
            + Y * cos(17 * t + 0.621 * j)
            + Z * cos(12 * t + j * 0.513)
        )

    lock(curl, 0.0081, 1 + j % 4, 47)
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
            (435 if side > 0 else 262) + 9 * sin(t * tau),
            (583 if side > 0 else 572) - 26 * v,
        ),
    )
    b.grid("Tread", lambda t, v: shoe(t, 0).lerp(base, v), 43, 5, night)
    for j in (1, 2):
        tube(lambda t: shoe(t, j / 7), 0.006, knot if j == 2 else night, 41)
    for j in range(34):
        tube(lambda t: shoe((j + 0.65 * t) / 34, 2 / 7), 0.0023, thread, 5)
    b.bone = "Shin" + s

    def boot(t, v):
        p = h.lerp(k, -0.047 + 0.561 * v)
        a = t * tau
        r = (
            0.067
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
        lambda t, v: px((242 if side > 0 else 374) + 8 * sin(t * tau), (571 - 51 * v)),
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
            0.101
            + 0.017 * v
            + 0.008 * cos(u * 8 + v * 2)
            + 0.008 * cos(v * 29 + 2 * sin(u * 3))
        )
        return h.lerp(k, 0.677 + 0.486 * v) + V(
            (r * sin(u), -r * cos(u), 0.012 * cos(5 * u + v))
        )

    cloth(leg, 38, 18, back, lambda t, v: px(277 + 13 * sin(t * tau), 451 - 22 * v))
    b.grid("Turn", lambda t, v: leg(t, 0).lerp(h.lerp(k, 0.721), v), 38, 3, knot)
    for i in (0, 1):
        tube(
            lambda t: leg(t, 0.09 + 0.146 * i + 0.047 * sin(4 * tau * t)),
            0.008,
            knot,
            37,
        )
    b.bone = "Thigh" + s

    def thigh(t, v):
        u = t * tau
        r = 0.112 + 0.009 * cos(u * 8 + v * 2) + 0.012 * cos(v * 9 + 3 * sin(4 * u))
        return k.lerp(a, -0.102 + 1.277 * v) + V(
            (r * sin(u), -(r + 0.018 * v) * cos(u), 0.032 * sin(v * 3 + u))
        )

    cloth(thigh, 41, 21, front, lambda t, v: px(374 + 16 * sin(t * tau), 413 - 131 * v))
    sphere(k, (0.106, 0.111, 0.117), night, 15)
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
    lambda t, v: px(332 + 6 * sin(6 * tau * t + v * 2), 196 - 26 * v),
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
    r = 0.094 - 0.014 * v + 0.006 * sin(a * 7 + v * 3)
    return V(
        (
            r * sin(a),
            -0.009 - (r + 0.004) * cos(a),
            1.518 + 0.047 * v - 0.018 * cos(a) + 0.005 * sin(a * 4 + v),
        )
    )


cloth(band, 44, 11, front, lambda t, v: px(324 + 5 * sin(11 * t + v), 134 - 13 * v))
b.grid("Collar backing", lambda t, v: band(t, 1).lerp(V((0, 0, 1.537)), v), 44, 4, hemp)
tube(lambda t: band(t, 1), 0.003, hemp, 41)
# Flared mustard oilskin with a broad yoke and turned collar.
mustard = material("Oilskin piping", (0.281, 0.138, 0.021))
slate = material("Shirt", (0.031, 0.023, 0.023))
b.bone = "Spine"


def slicker(t, v):
    a = pi + (t - 0.5) * (5.493 - 0.591 * v)
    r = 0.198 - 0.034 * sin(v * pi) + 0.038 * v + 0.009 * sin(14 * a + 4 * v)
    return V(
        (
            r * sin(a),
            -(r - 0.048 * v) * cos(a),
            1.068 + 0.431 * v + 0.012 * cos(5 * a + 8 * v),
        )
    )


cloth(
    slicker,
    82,
    29,
    back,
    lambda t, v: px(315 + 38 * sin(t * tau * 4 + v), 221 - 82 * v),
)
for i in (0, 1):
    tube(lambda t: slicker(i, t), 0.0064, mustard, 22)
    for j in range(6):
        sphere(slicker(0.021 + 0.958 * i, 0.112 + 0.139 * j), (0.0091,) * 3, brass, 8)
    side = 2 * i - 1

    def lapel(t, v):
        a = side * (0.206 + 0.572 * v + 0.279 * t)
        r = 0.179 + 0.019 * sin(11 * v + 3 * t)
        return V((r * sin(a), -r * cos(a), 1.171 + 0.332 * v + 0.047 * t))

    cloth(lapel, 12, 21, front, lambda t, v: px(346 + 14 * t, 172 - 34 * v))
    for k in (0, 1):
        tube(lambda t: lapel(k, t), 0.0048, hemp, 21)
    for j in range(3):
        sphere(lapel(0.266, 0.122 + 0.249 * j), (0.011,) * 3, iron, 10)


def yoke(t, v):
    a = pi + (t - 0.5) * (5.129 - 1.076 * v)
    r = 0.099 + 0.246 * v + 0.009 * cos(8 * a + v * 3) + 0.011 * sin(14 * a - v) * v
    return V(
        (
            r * sin(a),
            -(r - 0.068 * v) * cos(a) + 0.048 * v,
            1.537 - 0.189 * v + 0.024 * sin(7 * a + v * 3) * v,
        )
    )


cloth(yoke, 86, 16, back, lambda t, v: px(297 + 48 * sin(t * tau * 2), 111 + 42 * v))
tube(lambda t: yoke(t, 1), 0.0046, mustard, 61)
for j in range(48):
    tube(lambda t: yoke((j + t * 0.549) / 48, 0.944), 0.00149, hemp, 5)


def inner(t, v):
    a = t * tau
    r = 0.134 - 0.053 * v + 0.008 * sin(7 * a - 11 * v)
    return V(
        (
            r * sin(a),
            -(r + 0.029) * cos(a),
            1.409 + 0.152 * v - 0.039 * cos(a) + 0.007 * cos(3 * a + v),
        )
    )


cloth(inner, 48, 14, front, lambda t, v: px(323 + 4 * sin(t * tau), 143 - 17 * v))
b.grid("Lining", lambda t, v: inner(t, 1).lerp(V((0, 0, 1.547)), v), 48, 3, slate)


def collar(t, v):
    a = pi + (t - 0.5) * (4.819 + 0.412 * v)
    r = 0.101 + 0.079 * v + 0.008 * cos(6 * a + v * 2)
    return V(
        (
            r * sin(a),
            -(r - 0.037 * v) * cos(a),
            1.501 + 0.076 * v - 0.059 * cos(a) - 0.031 * v * v + 0.017 * sin(a * 3),
        )
    )


cloth(collar, 67, 14, front, lambda t, v: px(365 + 9 * sin(t * 15), 99 + 7 * v))
tube(lambda t: collar(t, 1), 0.0063, mustard, 52)
for k in (0, 1):
    tube(lambda t: collar(k, t), 0.0056, hemp, 15)
tube(
    lambda t: V(
        (
            0.251 * t - 0.127,
            -0.194 + 0.042 * abs(t * 2 - 1),
            1.487 - 0.148 * sin(pi * t),
        )
    ),
    0.0047,
    knot,
    28,
)
sphere(V((0, -0.197, 1.341)), (0.013, 0.009, 0.014), gold, 12)
b.bone = "Hem.1"


def skirt(a, v):
    r = 0.176 + 0.254 * v + 0.013 * sin(13 * a + 4 * v) + 0.016 * cos(11 * a - 4 * v)
    return V(
        (
            r * sin(a),
            -(r - 0.037 * v) * cos(a) + 0.075 * v,
            1.119 - v * (0.653 + 0.063 * sin(3 * a) + 0.031 * cos(8 * a)),
        )
    )


for i in range(7):

    def gore(t, v):
        return skirt(0.713 + (i + t * 1.159) * 0.697 + 0.073 * sin(pi * v), v)

    cloth(gore, 24, 23, back, lambda t, v: px(282 + 43 * t, 244 + 159 * v))
    tube(lambda t: gore(t, 1), 0.005, mustard, 22)
    tube(lambda t: gore(0, t), 0.0031, mustard, 19)
    for j in range(13):
        tube(lambda t: gore((j + 0.476 * t) / 13, 0.972), 0.00155, hemp, 4)
    if i in (0, 6):
        k = 0 if i == 0 else 1
        for j in range(7):
            sphere(gore(0.073 + 0.843 * k, 0.086 + 0.121 * j), (0.008,) * 3, brass, 9)
b.bone = "Root"


def belt(t, v):
    a = t * tau
    return V(
        (
            (0.213 + 0.017 * v) * sin(a),
            -(0.184 + 0.034 * v) * cos(a),
            1.165 - 0.089 * v + 0.021 * sin(2 * a),
        )
    )


cloth(belt, 51, 8, front, lambda t, v: px(323 + 11 * sin(t * tau), 224 + 9 * v))
for i in (0, 1):
    tube(lambda t: belt(t, i), 0.0052, worn, 43)
loop(belt(0.003, 0.5) - Y * 0.011, X * 0.033, Z * 0.031, 0.0056, brass)
for i in range(17):
    sphere(belt((i + 0.5) / 17, 0.45), (0.0079,) * 3, brass, 8)
b.bone = "Clasp"
for j in range(2):
    p = V((0.129, -0.139, 1.12))
    q = V((0.212 + 0.021 * j, -0.187, 0.894 - 0.064 * j))
    tube(lambda t: arc(p, q + X * 0.041, q, t), 0.009, worn, 19)
    loop(q, X * 0.028, Z * 0.038, 0.0062, iron if j else brass, 22)
b.bone = "Spine"
# Join the folded collar to the back neck below the turned edge.
cloth(
    lambda t, v: collar(t, 0).lerp(V((0, 0, 1.497)), v),
    67,
    4,
    back,
    lambda t, v: px(316 + 21 * sin(3 * tau * t), 128 + 9 * v),
)
for k in (0, 1):
    tube(
        lambda t: collar(k, 0).lerp(V((0.064 * (2 * k - 1), -0.139, 1.397)), t),
        0.012,
        mustard,
        13,
    )
b.bone = "Root"
sphere(hip + Z * 0.051, (0.207, 0.162, 0.156), knot, 23)
for side in (-1, 1):
    s = "." + str(side)
    a, e, w, c = arms[side]
    b.bone = "Spine"
    cloth(
        lambda t, v: a
        + V(
            (
                0.081 * sin(pi * v) * sin(t * tau),
                0.079 * sin(pi * v) * cos(t * tau),
                0.068 * cos(pi * v),
            )
        ),
        21,
        11,
        front,
        lambda t, v: px(394 + 9 * sin(t * tau), 129 + 26 * v),
    )
    b.bone = "Arm" + s
    axis = (e - a).normalized()
    across = axis.cross(Y).normalized()
    depth = axis.cross(across)

    def sleeve(t, v):
        u = t * tau
        r = (
            0.084
            + 0.019 * sin(pi * v)
            + 0.008 * sin(7 * u + v * 3)
            + 0.009 * cos(22 * v + 2 * sin(4 * u))
        )
        return a.lerp(e, -0.077 + 0.912 * v) + r * (across * sin(u) + depth * cos(u))

    cloth(
        sleeve,
        37,
        17,
        front,
        lambda t, v: px(392 + 13 * sin(t * tau + 2 * v), 167 + 45 * v),
    )
    b.grid(
        "Sleeve turn", lambda t, v: sleeve(t, 0).lerp(a - axis * 0.064, v), 37, 4, linen
    )
    b.grid("Sleeve hem", lambda t, v: sleeve(t, 1).lerp(e, v), 37, 4, knot)
    for i in range(2):
        tube(
            lambda t: sleeve(t, 0.156 + 0.788 * i),
            0.0086,
            worn if i == 0 else mustard,
            33,
        )
    for i in range(25):
        tube(
            lambda t: sleeve(i / 25, 1)
            + axis * t * (0.014 + 0.032 * sin(i * 11) ** 2)
            + Z * 0.005 * sin(t * 7),
            0.002,
            hemp,
            6,
        )
    tube(lambda t: a.lerp(e, t), 0.056, knot, 14)
    b.bone = "Forearm" + s
    axis = (w - e).normalized()
    across = axis.cross(Y).normalized()
    depth = axis.cross(across)

    def forearm(t, v):
        u = t * tau
        r = 0.063 - 0.013 * v + 0.018 * sin(pi * v) + 0.0035 * sin(4 * u + v)
        return e.lerp(w, v) + r * (across * sin(u) + depth * cos(u))

    sphere(e, (0.077, 0.076, 0.073), mustard, 14)
    cloth(forearm, 31, 21, front, lambda t, v: px(393 + 9 * sin(tau * t), 184 + 31 * v))
    for j in (0, 1):
        tube(
            lambda t: forearm(t, 0.791 + 0.113 * j + 0.036 * cos(t * tau + j)),
            0.009,
            linen if j else hemp,
            36,
        )
    cloth(
        lambda t, v: forearm(t, 1).lerp(w, v),
        31,
        5,
        front,
        lambda t, v: px(393 + 7 * sin(t * tau), 221 + 7 * v),
    )
    loop(w, across * 0.042, depth * 0.043, 0.013, knot, 27)
    b.bone = "Hand" + s
    rows = digits[side]
    sphere(w, (0.032, 0.031, 0.033), flesh, 17)
    grip = grips[side]
    sphere(grip + X * 0.023 * side + Y * 0.026, (0.038, 0.039, 0.047), flesh, 19)
    for j, path in enumerate(rows):
        knuckle = path[0]
        tube(lambda t: w.lerp(knuckle, t), (0.016) if j else 0.022, flesh, 9)
        b.bone = names[j] + s

        def finger(t):
            i = max(0, min(2, int(3 * t)))
            f = t * 3 - i
            r, p, q, u = [path[min(3, max(0, k))] for k in range(i - 1, i + 3)]
            return p.lerp(q, f) + 0.5 * f * (1 - f) * (
                (1 - f) * (p * 2 - r - q) + f * (q * 2 - u - p)
            )

        radius = 0.0131 - 0.00071 * j
        tube(
            finger,
            lambda t: radius * (1 - 0.234 * t + 0.061 * cos(6 * pi * t)),
            flesh,
            17,
        )
        sphere(knuckle, (radius * 1.042,) * 3, flesh, 9)
        sphere(path[-1], (radius * 0.784,) * 3, flesh, 9)
        if j:
            sphere(
                finger(0.862) - side * X * radius * 0.529 - Y * radius * 0.461,
                (0.005, 0.005, 0.0064),
                pale,
                8,
            )
# Padded sounding heads, stitched leather end caps and soft wrist loops.
for side in (-1, 1):
    b.bone = hammers[side]
    grip = grips[side]
    center = grip - Z * 0.378

    def handle(t, v):
        r = 0.021 + 0.002 * cos(11 * v) + 0.004 * v
        return grip + V((r * cos(t * tau), r * sin(t * tau), 0.086 - 0.461 * v))

    cloth(handle, 23, 18, front, lambda t, v: px(290 + 3 * sin(t * tau), 299 + 13 * v))
    for k in (0.063, 0.69, 0.814, 0.838, 0.862, 0.89):
        tube(lambda t: handle(t, k), 0.0041, brass if k < 0.8 else iron, 23)
    sphere(grip + Z * 0.084, (0.024, 0.024, 0.016), wood, 16)

    def pad(t, v):
        r = 0.062 + 0.006 * sin(pi * v) + 0.002 * cos(7 * t * tau)
        return center + V((0.176 * (v - 0.5), r * sin(t * tau), r * cos(t * tau)))

    cloth(
        pad,
        36,
        17,
        front,
        lambda t, v: px(
            268 + 28 * v, 348 + 9 * sin(t * tau) + 5 * cos(11 * v + t * tau * 2)
        ),
    )
    for k in (0, 1):
        sphere(center + X * (k - 0.5) * 0.173, (0.017, 0.062, 0.062), worn, 22)
        for j in (0, 1):
            tube(
                lambda t: pad(t, 0.061 + 0.846 * k + 0.032 * j),
                0.0037,
                hemp if j else knot,
                32,
            )
        for j in range(21):
            tube(
                lambda t: pad((j + 0.447 * t) / 21, 0.146 + 0.71 * k), 0.0017, linen, 6
            )
    loop(grip + Z * 0.086, X * 0.021, Z * 0.029, 0.0049, brass, 18)
    b.bone = "Loop." + str(side)

    def sling(t):
        return grip + V(
            (
                side * 0.081 * sin(t * pi),
                0.082 * sin(t * tau) ** 2,
                0.108 - 0.284 * sin(pi * t) ** 2,
            )
        )

    tube(sling, 0.0067, knot, 44)
    tube(
        lambda t: sling(t) + V((0.004 * sin(41 * t), 0.003 * cos(41 * t), 0)),
        0.0031,
        hemp,
        51,
    )
finish(body, rig, None)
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
counts = dict(Idle=114, Move=40, Attack=64, Hit=18, Victory=82, Yield=58)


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
    salt = sin(p) * (name == "Idle")
    hear = beat("Idle", 0.014, 0.237, 0.327, 0.571)
    mark = beat("Idle", 0.377, 0.674, 0.811, 0.966)
    probe = beat("Attack", 0.013, 0.176, 0.204, 0.327)
    draw = beat("Attack", 0.173, 0.308, 0.343, 0.483)
    knock = beat("Attack", 0.302, 0.486, 0.528, 0.687)
    roll = beat("Attack", 0.536, 0.641, 0.706, 0.873)
    catch = beat("Attack", 0.667, 0.816, 0.847, 0.982)
    hurt = beat("Hit", 0.014, 0.189, 0.227, 0.581)
    fold = beat("Hit", 0.183, 0.453, 0.517, 0.946)
    first = beat("Victory", 0.029, 0.197, 0.233, 0.403)
    second = beat("Victory", 0.177, 0.331, 0.373, 0.509)
    ring = beat("Victory", 0.341, 0.576, 0.713, 0.907)
    smile = beat("Victory", 0.644, 0.948)
    lay = beat("Yield", 0.011, 0.419)
    rest = beat("Yield", 0.286, 0.947)
    shift = V(
        (
            0.047 * pace
            - 0.032 * hear
            + 0.029 * mark
            + 0.037 * probe
            - 0.057 * draw
            + 0.061 * knock
            + 0.033 * roll
            - 0.067 * catch
            - 0.079 * hurt
            + 0.044 * fold
            - 0.043 * first
            + 0.046 * second
            - 0.013 * ring
            + 0.038 * smile
            - 0.049 * lay
            + 0.108 * rest,
            0.008 * salt
            - 0.027 * hear
            + 0.027 * mark
            - 0.061 * probe
            + 0.064 * draw
            - 0.251 * knock
            - 0.089 * roll
            + 0.022 * catch
            + 0.11 * hurt
            - 0.082 * fold
            - 0.017 * first
            - 0.031 * second
            + 0.037 * ring
            - 0.014 * smile
            + 0.019 * lay
            - 0.129 * rest,
            -0.038 * pace**2
            + 0.009 * salt
            - 0.017 * hear
            - 0.009 * mark
            - 0.033 * probe
            - 0.07 * draw
            - 0.074 * knock
            - 0.051 * roll
            - 0.041 * catch
            - 0.059 * hurt
            - 0.116 * fold
            - 0.027 * first
            - 0.032 * second
            + 0.007 * ring
            - 0.016 * smile
            - 0.041 * lay
            - 0.181 * rest,
        )
    )
    yaw = (
        -0.132 * pace
        - 0.216 * hear
        + 0.228 * mark
        - 0.286 * probe
        - 0.26 * draw
        + 0.414 * knock
        + 0.187 * roll
        - 0.207 * catch
        - 0.394 * hurt
        + 0.152 * fold
        + 0.243 * first
        - 0.237 * second
        + 0.171 * ring
        - 0.251 * smile
        - 0.169 * lay
        + 0.303 * rest
    )
    pitch = (
        0.079 * pace**2
        + 0.016 * salt
        + 0.113 * hear
        - 0.097 * mark
        + 0.123 * probe
        - 0.14 * draw
        + 0.27 * knock
        + 0.117 * roll
        + 0.091 * catch
        - 0.253 * hurt
        + 0.31 * fold
        + 0.124 * first
        + 0.103 * second
        - 0.178 * ring
        + 0.027 * smile
        + 0.102 * lay
        + 0.379 * rest
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, pitch)
        @ Q(
            Y,
            0.042 * pace
            - 0.148 * hear
            + 0.059 * mark
            + 0.081 * probe
            - 0.12 * draw
            + 0.087 * knock
            - 0.134 * roll
            + 0.078 * catch
            + 0.171 * hurt
            - 0.107 * fold
            - 0.132 * first
            + 0.157 * second
            + 0.083 * ring
            - 0.063 * smile
            - 0.107 * lay
            + 0.158 * rest,
        )
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    head = (
        Q(
            Z,
            -0.827 * yaw
            - 0.44 * hear
            + 0.243 * mark
            - 0.307 * probe
            - 0.218 * draw
            - 0.436 * knock
            - 0.191 * roll
            - 0.388 * catch
            - 0.334 * hurt
            - 0.252 * fold
            - 0.267 * first
            - 0.093 * second
            + 0.184 * ring
            - 0.342 * smile
            - 0.431 * lay
            - 0.276 * rest,
        )
        @ Q(
            X,
            0.033 * pace
            - 0.047 * salt
            + 0.232 * hear
            - 0.089 * mark
            + 0.121 * probe
            - 0.074 * draw
            - 0.147 * knock
            + 0.039 * roll
            + 0.187 * catch
            - 0.183 * hurt
            + 0.141 * fold
            + 0.269 * first
            + 0.191 * second
            - 0.137 * ring
            + 0.136 * smile
            + 0.176 * lay
            + 0.213 * rest,
        )
        @ Q(
            Y,
            0.261 * hear
            - 0.116 * mark
            + 0.137 * probe
            - 0.128 * draw
            - 0.089 * knock
            + 0.124 * roll
            - 0.173 * hurt
            + 0.113 * fold
            + 0.123 * first
            - 0.173 * second
            + 0.138 * ring
            - 0.137 * lay
            + 0.131 * rest,
        )
    )
    key("Head", head)
    key(
        "Knot",
        Q(
            X,
            0.093 * abs(pace)
            + 0.074 * salt
            + 0.117 * hear
            - 0.097 * mark
            + 0.129 * probe
            + 0.165 * draw
            + 0.257 * knock
            + 0.129 * roll
            + 0.211 * hurt
            + 0.092 * fold
            + 0.125 * ring
            + 0.166 * rest,
        )
        @ Q(
            Y,
            0.139 * pace
            - 0.144 * hear
            + 0.121 * mark
            + 0.173 * probe
            - 0.21 * knock
            + 0.19 * roll
            - 0.141 * catch
            + 0.191 * hurt
            - 0.144 * first
            + 0.147 * second
            - 0.095 * smile
            + 0.16 * lay,
        ),
    )
    key(
        "Clasp",
        Q(
            X,
            -0.187 * abs(pace)
            - 0.082 * hear
            - 0.116 * probe
            - 0.124 * draw
            - 0.207 * knock
            - 0.284 * roll
            - 0.092 * catch
            - 0.22 * hurt
            - 0.138 * fold
            - 0.142 * second
            - 0.113 * ring
            - 0.28 * rest,
        )
        @ Q(
            Y,
            -0.163 * pace
            + 0.12 * hear
            - 0.112 * mark
            + 0.211 * probe
            - 0.223 * knock
            + 0.189 * roll
            - 0.217 * hurt
            + 0.149 * fold
            - 0.111 * first
            + 0.099 * second
            - 0.164 * ring
            + 0.143 * rest,
        ),
    )
    for side in (-1, 1):
        s = "." + str(side)
        a, k, h = legs[s]
        step = beat("Attack", 0.188, 0.411, 0.616, 0.913) if side < 0 else 0
        target = (
            h
            + Y * (0.142 * side * walk * cos(p) - 0.318 * step)
            + Z * (0.091 * max(0, side * pace) ** 2 + 0.391 * step * (1 - step))
        )
        upper, lower, ext = solve(a, k, h, target - a - shift)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted())
        key(
            "Hem" + s,
            Q(
                X,
                0.171 * side * cos(p) * walk
                - 0.228 * step
                - 0.093 * probe
                - 0.061 * draw
                + 0.163 * knock
                + 0.067 * roll
                - 0.113 * hurt
                - 0.136 * fold
                - 0.108 * first
                + 0.041 * ring
                - 0.219 * rest,
            )
            @ Q(
                Y,
                -side
                * (
                    0.059 * abs(pace)
                    + 0.045 * draw
                    + 0.093 * knock
                    + 0.069 * roll
                    + 0.091 * fold
                    + 0.118 * rest
                ),
            ),
            Z * 0.083 * rest,
        )
        a, e, w, c = arms[side]
        grip = grips[side]
        lead = side < 0
        tap = first if lead else second
        off = second if lead else first
        target = grip + V(
            (
                side
                * (
                    0.057 * abs(pace)
                    + 0.079 * hear
                    + 0.052 * mark
                    + 0.081 * probe
                    + 0.174 * draw
                    + 0.199 * knock
                    + 0.126 * roll
                    + 0.047 * catch
                    + 0.151 * hurt
                    + 0.057 * fold
                    + 0.093 * tap
                    + 0.059 * off
                    + 0.219 * ring
                    + 0.074 * smile
                    + 0.073 * lay
                    + 0.116 * rest
                ),
                0.115 * side * walk * cos(p)
                - 0.021 * salt
                - 0.087 * hear
                - 0.059 * mark
                - 0.077 * probe
                + 0.127 * draw
                + 0.191 * knock
                + 0.031 * roll
                - 0.124 * catch
                - 0.111 * hurt
                - 0.037 * fold
                - 0.191 * tap
                - 0.103 * off
                - 0.098 * ring
                - 0.033 * smile
                + 0.046 * lay
                - 0.161 * rest,
                0.034 * pace
                + 0.013 * salt
                + 0.091 * hear
                + 0.067 * mark
                - 0.057 * probe
                + 0.031 * draw
                + 0.083 * knock
                - 0.087 * roll
                + 0.069 * catch
                + 0.154 * hurt
                + 0.091 * fold
                + 0.123 * tap
                + 0.234 * off
                + 0.387 * ring
                + 0.083 * smile
                - 0.096 * lay
                + 0.014 * rest,
            )
        )
        orient = Q(
            Y,
            -side
            * (
                0.083 * pace
                + 0.111 * hear
                + 0.157 * mark
                + 0.121 * probe
                + 0.319 * draw
                + 0.232 * knock
                + 0.274 * roll
                + 0.123 * catch
                + 0.346 * hurt
                + 0.108 * fold
                + 0.239 * tap
                + 0.317 * off
                + 0.467 * ring
                + 0.091 * smile
                + 0.157 * rest
            ),
        ) @ Q(
            X,
            0.174 * side * walk * cos(p)
            - 0.055 * salt
            - 0.387 * hear
            - 0.193 * mark
            - 0.164 * probe
            + 0.273 * draw
            + 0.176 * knock
            + 0.079 * roll
            - 0.172 * catch
            - 0.413 * hurt
            - 0.187 * fold
            - 0.928 * tap
            - 0.347 * off
            - 1.791 * ring
            - 0.173 * smile
            - 0.119 * lay
            - 0.213 * rest,
        )
        # A tentative sound with the right hand, then the full beat.
        impact = beat("Attack", 0.318, 33 / 64, 33 / 64, 0.743) if lead else probe
        if impact:
            world = V((0, -0.837, 1.271)) if lead else V((0.114, -0.528, 1.319))
            target = target.lerp(hip + spine.inverted() @ (world - hip - shift), impact)
            orient = orient.slerp(
                spine.inverted() @ Q(X, -1.469 if lead else -1.136), impact
            )
        d = target + orient @ (w - grip) - a
        d = d.normalized() * min(d.length, (e - a).length + (w - e).length - 0.004)
        upper, lower, ext = solve(a, e, w, d)
        key("Arm" + s, upper, ext)
        key("Forearm" + s, upper.inverted() @ lower)
        key("Hand" + s, lower.inverted() @ orient)
        for j, label in enumerate(names):
            key(
                label + s,
                Q(
                    Z,
                    side
                    * (
                        0.026 * pace
                        + 0.041 * hear
                        - 0.021 * probe
                        + 0.039 * draw
                        - 0.041 * knock
                        + 0.026 * roll
                        + 0.041 * hurt
                        + 0.039 * tap
                        - 0.024 * ring
                        + 0.041 * lay
                    ),
                ),
            )
        key(hammers[side])
        loopq = Q(
            X,
            0.169 * side * pace
            - 0.091 * hear
            + 0.261 * probe
            + 0.206 * draw
            - 0.183 * knock
            + 0.367 * roll
            - 0.133 * catch
            + 0.253 * hurt
            - 0.133 * tap
            + 0.197 * ring
            + 0.117 * rest,
        ) @ Q(
            Y,
            side
            * (
                0.177 * abs(pace)
                + 0.092 * probe
                + 0.164 * draw
                + 0.14 * knock
                - 0.117 * roll
                + 0.31 * hurt
                + 0.127 * tap
                - 0.151 * ring
                + 0.107 * rest
            ),
        )
        key("Loop" + s, (spine @ orient).inverted() @ loopq)


bake(rig, tuple(counts.values()), pose)
