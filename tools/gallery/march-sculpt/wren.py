"""Neve Wren, tunnel ribbon marker. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
import bmesh
from pathlib import Path
from math import sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/neve_wren"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Neve Wren" and len(body.data.vertices) == 20546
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
    ankle = V((side * 0.155, -side * -0.117, 0.13))
    start = hip + X * 0.109 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.121
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)


arms = {}
names = ["Thumb", "Index", "Middle", "Ring", "Little"]
digits = {}
grip = V((0.148, -0.348, 1.281))
for side in (-1, 1):
    s = "." + str(side)
    a = V((side * 0.158, 0.006, 1.457))
    e = V((side * 0.231, -0.072, 1.166))
    g = grip if side > 0 else grip - X * 0.126 + Y * 0.014
    w = g + V((side * 0.078, 0.061, -0.026))
    rows = [
        [
            g + V((side * x, y, z))
            for x, y, z in [
                (0.033, 0.022, 0.009),
                (0.016, 0.028, 0.024),
                (-0.012, 0.019, 0.034),
                (-0.036, -0.002, 0.024),
            ]
        ]
    ]
    for i in range(4):
        rows.append(
            [
                g
                + V(
                    (
                        side * (0.007 * i - 0.017 - 0.037 * t),
                        -0.028 - 0.009 * sin(pi * t) + 0.048 * t**3,
                        0.023 - 0.017 * i + 0.011 * sin(pi * t),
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
    joint("Hem" + s, hip + X * 0.098 * side, hip + X * 0.235 * side - Z * 0.645, "Root")
joint("Implement", grip, grip - Z * 0.083, "Hand.1")
ribbons = {}
for j in range(5):
    offset = V((0.015 * (j - 2), 0.004 * (j - 2), -0.018))
    start = grip + offset
    axis = V((0.105 * (j - 2), -0.227, -1)).normalized()
    length = [0.831, 1.128, 0.794, 0.903, 0.713][j]
    ribbons[j] = (start, axis, length)
    for i in range(5):
        joint(
            f"Ribbon.{j}.{i}",
            start + axis * length * i / 5,
            start + axis * length * (i + 1) / 5,
            "Implement" if i == 0 else f"Ribbon.{j}.{i-1}",
        )


def braid(t):
    return V(
        (
            -0.036 - 0.049 * t + 0.021 * sin(t * 7),
            0.083 + 0.156 * sin(1.67 * t),
            1.662 - 0.393 * t,
        )
    )


for i in range(4):
    joint(
        f"Braid.{i}", braid(i / 4), braid((i + 1) / 4), f"Braid.{i-1}" if i else "Head"
    )
joint("Pouch", V((-0.184, -0.144, 1.018)), V((-0.232, -0.214, 0.842)), "Root")
joint("Loft", V((0.054, 0.149, 1.112)), V((0.042, 0.237, 0.865)), "Root")
joint("Loops", V((-0.048, -0.188, 1.121)), V((-0.034, -0.282, 0.721)), "Root")
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(966)
front = paint("Underways", folder / "march-concepts/neve_wren.webp")
back = paint("Vault", folder / "march-back-paintings/neve_wren-rear.webp")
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
    d = (v - mid) * 2.277
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x *= 0.973 - 0.144 * ease((-z - 0.038) / 0.041)
    z *= 1.073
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


# The portrait looks over the stone arch. Fit both lids to
# the measured canthi and draw the iris on the curved cornea, with
# a darker limbal ring, tiny amber spokes and a high catchlight.
def keen(mesh, offset=0, gaze=0.581, opening=0.00549):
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
            (ink, 0.00631, 0.00019),
            (iris, 0.00549, 0.000337),
            (ink, 0.00366, 0.00049),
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
        "neve_wren",
        rig,
        b,
        front,
        face,
        0.232,
        -0.224,
        1,
        False,
        0.491,
        0.00428,
        landmarks=coords,
    )
for name, rgb, rough in [
    ("Warm sclera", (0.21, 0.138, 0.104), 0.72),
    ("Hazel", (0.012, 0.023, 0.021), 0.47),
    ("Lid rose", (0.237, 0.099, 0.059), 0.804),
    ("Shadowed sienna", (0.23, 0.094, 0.046), 0.879),
]:
    mat = bpy.data.materials[name]
    mat.diffuse_color = (*rgb, 1)
    mat.roughness = rough
portrait_mesh = bpy.data.objects["Measured portrait"].data
# Resolve the strand drawing down across the far cheek in
# the source before the landmark triangles elongate it at the jaw.
import numpy as np

source_image = next(n.image for n in front.node_tree.nodes if n.type == "TEX_IMAGE")
pixels = np.empty(len(source_image.pixels), np.float32)
source_image.pixels.foreach_get(pixels)
arr = pixels.reshape(627, 627, 4)[::-1]
tile = arr[44:99, 307:366, :3]
v, u = np.mgrid[44:99, 307:366]
mask = np.exp(-(((v - 72) / 6.39) ** 4) - ((u - 325.5) / 8.21) ** 4)[..., None]
avg = tile.copy()
for _ in range(19):
    avg = 0.5 * avg + 0.125 * (
        np.roll(avg, 1, axis=0)
        + np.roll(avg, -1, axis=0)
        + np.roll(avg, 1, axis=1)
        + np.roll(avg, -1, axis=1)
    )
tile[:] += (avg - tile) * 0.95 * mask
source_image.pixels.foreach_set(pixels)
source_image.update()
source_image.pack()


# The centre of the chin was almost outside the painting. Keep it
# away from the dark background pixels and let its highlight roll
# into the jaw instead of mirroring the shadow under the lower lip.
def face_uv(i):
    u, v, d = lm[mirror[i] if fitted[i][0] > 0.5 else i]
    lower = ease((627 * v - 85) / 4.5)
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
z = 67 - 3 * np.cos(a) * np.cos(r * pi / 2) + 2 * np.sin(10 * a + 7 * v) * (1 - r)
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
    d = 0.232 * f
    upper = ease((v - 0.764) / 0.236)
    ridges = (
        0.009
        * sin(pi * v) ** 2
        * (max(0, cos(abs((a + pi) % tau - pi) - (0.173 + 1.466 * v)))) ** 27
    )
    r = 0.044 + 0.052 * (1 - v) ** 2 + 0.009 * f - 0.031 * upper + ridges
    front = (r + 0.005) * cos(a)
    return V(
        (
            0.009 * f + r * sin(a) * cos(d) + front * sin(d),
            -0.023 * f + r * sin(a) * sin(d) - front * cos(d) + 0.014 * (1 - v),
            1.437 + 0.267 * v,
        )
    )


cloth(neck, 60, 31, front, lambda t, v: px(333 + 6 * cos(t * tau + v), 95 - 14 * v))
b.bone = "Head"
curls = [
    material(f"Smoked oak {i}", c)
    for i, c in enumerate(
        [
            (0.011, 0.006, 0.005),
            (0.019, 0.009, 0.007),
            (0.032, 0.016, 0.009),
            (0.058, 0.029, 0.016),
            (0.063, 0.031, 0.017),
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
    tube(fn, lambda t: r * (1 - 0.929 * t), curls[i], n)
    tube(
        lambda t: fn(t) + right * 0.002 * sin(14 * t + i) + Z * 0.003,
        lambda t: r * 0.261 * (1 - t),
        curls[(i + 2) % 5],
        n,
    )


def cap(a, v, r=0):
    p = v * (1.836 - 0.939 * cos(a) + 0.047 * cos(7 * a))
    return loc(
        (0.097 + r) * sin(a) * sin(p),
        (0.1 + r) * cos(a) * sin(p) - 0.014,
        0.011 + (0.113 + r) * cos(p),
    )


b.grid("Hair", lambda t, v: cap(t * tau, v), 43, 17, curls[0])
bun = braid(0)
for side in (-1, 1):
    for i in range(21):
        u = i / 20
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
                loc(0.059 * side, -0.113, 0.029 - 0.081 * u),
                bun,
                (t - 0.671) / 0.329,
            )

        lock(
            lambda t: swept(t) + right * 0.005 * sin(21 * t + i * 0.936),
            0.0077,
            i % 3,
            29,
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
        lambda t: p + V((0.028 * sin(8 * t + i) * t, -0.009 * t, -0.042 * t)),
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
            23,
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
for i in range(19):
    u = i / 19
    p = cap(0.021 + u * 0.843, 0.785)
    q = loc(0.061 + 0.032 * u, 0.104, 0.09 - 0.021 * u)
    r = loc(0.109 + 0.013 * sin(i * 4), 0.048 - 0.082 * u, -0.063 + 0.025 * cos(i))
    lock(
        lambda t: arc(p, q, r, t)
        + right * 0.007 * cos(19 * t + 0.742 * i)
        + up * 0.009 * sin(22 * t + 0.362 * i),
        0.0048,
        i % 4,
        39,
    )
# Sagging plum cap set on the diagonal, a doubled band with two
# copper pins secured through the loose crown.
plum = material("Bramble", (0.054, 0.017, 0.026))
mauve = material("Heather", (0.109, 0.044, 0.064))


def bonnet(t, v):
    a = t * tau
    d = pi * v * 0.5
    r = (
        0.123
        + 0.043 * sin(3.39 * v)
        + 0.005 * sin(9 * a + v * 3)
        + 0.011 * cos(6 * a - v * 5) * v
    ) * cos(d)
    return loc(
        r * sin(a) - 0.026 * v,
        -0.039 + 0.963 * r * cos(a),
        0.011
        + 0.145 * sin(d)
        + 0.011 * sin(3 * a + v) * cos(d)
        + r * (0.446 * cos(a) + 0.314 * sin(a)),
    )


cloth(
    bonnet, 73, 31, back, lambda t, v: px(302 + 8 * sin(t * tau * 2 + v), 43 + 11 * v)
)


def brim(t, v):
    return bonnet(t, 0.011 + 0.126 * v) + V(
        (0.003 * sin(t * tau), -0.003 * cos(t * tau), -0.006)
    )


cloth(brim, 77, 9, front, lambda t, v: px(299 + 5 * sin(t * tau * 4 + v), 54 - 11 * v))
b.grid("Cap lining", lambda t, v: brim(t, 0).lerp(loc(0, -0.01, 0.055), v), 77, 5, plum)
for k in (0, 1):
    tube(lambda t: brim(t, k), 0.0048, plum, 74)
    for i in range(61):
        tube(lambda t: brim((i + 0.51 * t) / 61, k) + Z * 0.004, 0.0014, mauve, 6)
for k in range(7):
    tube(lambda t: bonnet((k + 0.167 * t) / 7, 0.11 + 0.887 * t), 0.0021, mauve, 35)
for j in range(2):
    p = brim(0.183 + 0.024 * j, 0.557)
    sphere(p, (0.005,) * 3, brass, 9)
for i in range(23):
    p = loc(-0.065 + 0.069 * i / 23, 0.044, 0.089)
    q = loc(-0.069 + 0.057 * i / 23, 0.104, 0.076 + 0.019 * sin(i))
    r = loc(
        -0.095 + 0.018 * sin(i * 2), 0.079 - 0.061 * i / 23, -0.027 + 0.039 * sin(i)
    )
    lock(
        lambda t: arc(p, q, r, t)
        + right * 0.006 * cos(19 * t + 1.414 * i)
        + up * 0.005 * sin(17 * t + 2.716 * i),
        0.0066,
        i % 4,
        28,
    )
b.bone = "Braid.0"
for k in (0, 1):
    p = braid(0.192 + 0.543 * k)
    loop(p, X * 0.043, Y * 0.031, 0.009, berry, 21)
    for j in (-1, 1):
        loop(
            p + Y * 0.029 + X * 0.021 * j,
            X * 0.019,
            Z * 0.013 + X * 0.008,
            0.0064,
            dye,
            19,
        )
        tube(
            lambda t: p
            + V((j * (0.016 + 0.013 * t), 0.036 + 0.009 * sin(5 * t), -0.081 * t)),
            0.0071,
            berry,
            13,
        )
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
                w * sin(t * tau) + 0.181 * side * d * cos(t * tau),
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
            (346 if side > 0 else 255) + 9 * sin(t * tau),
            (578 if side > 0 else 544) - 26 * v,
        ),
    )
    b.grid("Tread", lambda t, v: shoe(t, 0).lerp(base, v), 43, 5, night)
    for j in (1, 2):
        tube(lambda t: shoe(t, j / 7), 0.006, knot if j == 2 else night, 41)
    for j in range(34):
        tube(lambda t: shoe((j + 0.65 * t) / 34, 2 / 7), 0.0023, thread, 5)
    b.bone = "Shin" + s

    def boot(t, v):
        p = h.lerp(k, -0.047 + 1.176 * v)
        a = t * tau
        r = (
            0.056
            + 0.034 * v
            + 0.008 * cos(7 * a + v * 4)
            + 0.008 * cos(v * 29 + 4 * sin(a)) * (1 - v)
        )
        return p + V((r * sin(a), -(r + 0.003) * cos(a), 0.017 * sin(a * 3 + v * 8)))

    cloth(
        boot,
        33,
        19,
        back,
        lambda t, v: px((276 if side > 0 else 341) + 8 * sin(t * tau), (571 - 51 * v)),
    )

    for sign in (-1, 1):

        def strip(t, v):
            u = 0.313 + t * 2.466 * sign
            return boot(u, 0.043 + 0.453 * t + 0.029 * v) + V(
                (0.003 * sin(tau * u), -0.003 * cos(tau * u), 0)
            )

        b.grid("Crossing laces", strip, 49, 3, worn if sign > 0 else knot)
        tube(lambda t: strip(t, 1), 0.0024, hemp, 72)
    for i in range(4):
        tube(
            lambda t: boot(t, 0.429 + 0.044 * i + 0.037 * sin(7 * t + i)),
            0.008,
            knot if i % 2 == 0 else worn,
            36,
        )
    b.bone = "Thigh" + s
    tube(lambda t: k.lerp(a, t), 0.077, knot, 14)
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
        (1.266, 0.148, 0.126),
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
            (w * 0.87 + r) * sin(a),
            -(d * 0.811 + r) * cos(a),
            z + 0.005 * cos(4 * a - 7 * v),
        )
    )


cloth(
    lambda t, v: blouse(t * tau, v),
    86,
    10,
    front,
    lambda t, v: px(277 + 10 * sin(6 * tau * t + v * 2), 166 - 21 * v),
)
b.grid("Liner", lambda t, v: blouse(t * tau, 0).lerp(hip, v), 86, 4, knot)
b.grid(
    "Collar return",
    lambda t, v: blouse(t * tau, 1).lerp(V((0, 0, 1.527)), v),
    86,
    4,
    strap,
)


# Three pieced, laced vest. The short front corners turn out above
# the apron tie, with an alternating row of dull brass buttons.
def vest(a, v):
    r = (
        0.179
        - 0.043 * sin(1.77 * pi * v)
        + 0.018 * v
        - 0.127 * v**5
        + 0.006 * sin(16 * v + 4 * a)
    )
    return V(
        (
            (r + 0.025) * sin(a),
            -r * cos(a),
            1.092
            + 0.444 * v
            - 0.059 * cos(6 * a) * (1 - v) ** 3
            - 0.057 * max(0, cos(a)) ** 5 * v**4,
        )
    )


for j, (start, stop, u) in enumerate(
    [
        (-1.852, -0.263, 274),
        (-0.263, 0.322, 320),
        (0.322, pi + 0.286, 383),
        (pi + 0.286, tau - 1.852, 387),
    ]
):

    def panel(t, v):
        return vest(start + (stop - start) * t, v)

    cloth(panel, 26, 21, front, lambda t, v: px(u + 8 * sin(t * tau + v), 174 - 29 * v))
    for i in (0, 1):
        tube(lambda t: panel(i, t), 0.0038, worn, 21)
        tube(lambda t: panel(t, i), 0.0049, knot, 27)
    if j == 1:
        for i in range(6):
            p = panel(0.924, 0.117 + 0.121 * i) - Y * 0.008
            sphere(p, (0.009,) * 3, brass, 9)
            sphere(p - Y * 0.007, (0.003,) * 3, iron, 7)
# Shoulder bag on a leather baldric. Its front and rear returns
# share a small fold on the right shoulder.
for sign in (-1, 1):

    def strapcurve(t, v):
        a = -1.019 + 1.953 * v + 0.207 * (t - 0.5)
        r = (0.248 - 0.081 * v + 0.023 * sin(pi * v) - 0.049 * sin(v * 5)) * cos(
            ease((v - 0.82) / 0.18) * pi * 0.5
        )
        return V(
            (
                (0.254 - 0.071 * v) * sin(a),
                r * sign * cos(a),
                1.046 + 0.469 * v - 0.019 * t + 0.029 * ease((v - 0.854) / 0.146),
            )
        )

    cloth(strapcurve, 8, 29, back, lambda t, v: px(298 + 6 * t + 9 * v, 233 - 11 * v))
    for i in (0, 1):
        tube(lambda t: strapcurve(i, t), 0.0046, worn, 27)
        for j in range(24):
            tube(lambda t: strapcurve(i, (j + t * 0.61) / 24), 0.0014, hemp, 6)
    for j in range(7):
        sphere(
            strapcurve(0.5, 0.11 + j * 0.11) + Y * 0.003 * sign, (0.0062,) * 3, brass, 8
        )
    loop(
        strapcurve(0.5, 0.267) + Y * 0.008 * sign,
        (X + Z) * 0.027,
        (X - Z) * 0.019,
        0.0048,
        iron,
        19,
    )
# A linen cowl folded back toward the chin. Close each fold on the
# neck side so no cut edge can open under a raised head.
flax = material("Linen selvage", (0.169, 0.114, 0.077))


def neckcloth(t, v):
    a = t * tau
    r = 0.077 + 0.124 * v + 0.007 * sin(7 * a + v * 5) + 0.009 * sin(19 * v + 2 * a)
    return V(
        (
            r * sin(a),
            -0.018 - r * cos(a),
            1.582
            - 0.149 * v
            - 0.034 * cos(a)
            - 0.062 * v * max(0, cos(a)) ** 9
            + 0.008 * sin(2 * a + v * 4),
        )
    )


cloth(
    neckcloth, 71, 22, back, lambda t, v: px(331 + 11 * sin(t * tau + v), 106 + 22 * v)
)
b.grid(
    "Inside", lambda t, v: neckcloth(t, 0).lerp(V((0, -0.011, 1.56)), v), 71, 6, flax
)
b.grid("Underfold", lambda t, v: neckcloth(t, 1).lerp(V((0, 0, 1.367)), v), 71, 6, knot)
for j in range(3):

    def wrap(t, v):
        a = t * tau
        return neckcloth(
            t, 0.009 + 0.289 * j + 0.315 * v + 0.056 * sin(a * 3 + v * 2 + j)
        ) + V((0.027 * sin(a), -0.024 * cos(a), 0.017 * sin(a + j + v * 3)))

    cloth(
        wrap,
        62,
        11,
        back,
        lambda t, v: px(331 + 12 * sin(t * tau + v), 108 + 6 * v + 5 * j),
    )
    tube(lambda t: wrap(t, 0), 0.0059, flax, 62)
    b.grid(
        "Return",
        lambda t, v: wrap(t, 0).lerp(neckcloth(t, 0.19 + 0.227 * j), v),
        62,
        4,
        flax,
    )
b.bone = "Hem.1"


def skirt(a, v, d, offset):
    r = (
        0.181
        + 0.141 * v
        + 0.016 * sin(14 * a + v * 3)
        + 0.011 * cos(12 * a + 5 * v)
        + offset
    )
    return V(
        (
            r * sin(a),
            -(r - 0.026 * v) * cos(a) + 0.009 * v,
            1.123 - v * d + 0.018 * sin(8 * a + v),
        )
    )


cloth(
    lambda t, v: skirt(t * tau, v, 0.789, 0.006),
    83,
    19,
    back,
    lambda t, v: px(308 + 23 * sin(t * tau * 4), 402 + 48 * v),
)
for j in range(15):

    def fall(t, v):
        a = tau * (j + t * 1.216) / 15 + 0.124 * sin(pi * v)
        return skirt(
            a,
            v,
            0.634 + 0.041 * sin(j * 4) + 0.014 * sin(t * 6) + 0.066 * t,
            0.017 + 0.019 * t + 0.024 * v,
        )

    cloth(fall, 13, 14, back, lambda t, v: px(307 + 33 * t, 387 + 43 * v))
    tube(lambda t: fall(t, 1), 0.0021, worn, 15)
    for k in range(7):
        tube(
            lambda t: fall(k / 7, 1) - Z * t * (0.016 + 0.029 * sin(13 * k) ** 2),
            0.00146,
            hemp,
            5,
        )
for j in range(9):

    def kirtle(t, v):
        a = -2.921 + 0.614 * (j + t * 1.193) - 0.31 * sin(v * 1.921)
        return skirt(
            a,
            v,
            0.337 + 0.213 * sin(a * 2 + 0.616) ** 2 + 0.061 * t + 0.022 * sin(t * 29),
            0.061 + 0.022 * t + 0.011 * v,
        )

    cloth(kirtle, 21, 16, back, lambda t, v: px(301 + 24 * t, 286 + 48 * v))
    tube(lambda t: kirtle(1, t), 0.0032, plum, 21)
    for k in range(23):
        tube(
            lambda t: kirtle(k / 23, 1)
            + V((0.004 * cos(t * 8 + k), 0.007 * t, -0.029 * t * sin(k * 17) ** 2)),
            0.00186,
            mauve,
            7,
        )
b.bone = "Root"
for i in range(2):

    def belt(t, v):
        a = t * tau
        return V(
            (
                (0.211 + 0.058 * v + 0.02 * i) * sin(a),
                -(0.175 + 0.087 * v + 0.018 * i) * cos(a),
                1.177 - 0.084 * v + 0.061 * i * sin(a) - 0.032 * i,
            )
        )

    cloth(belt, 63, 9, back, lambda t, v: px(301 + 15 * sin(2 * tau * t), 221 + 13 * v))
    for k in (0, 1):
        tube(lambda t: belt(t, k), 0.0059, night, 58)
    loop(
        belt(0.026 - 0.083 * i, 0.421) - Y * 0.014,
        X * 0.027,
        Z * 0.022,
        0.0039,
        brass,
        18,
    )
    for j in range(23):
        sphere(belt(j / 23, 0.38), (0.0048,) * 3, brass, 8)
b.bone = "Pouch"
chalk = material("Chalk", (0.57, 0.5, 0.417))


def bag(t, v):
    a = tau * t
    r = 0.061 + 0.021 * sin(v * pi) + 0.004 * sin(a * 6 + v * 7)
    return V(
        (
            -0.226 + r * sin(a) - 0.048 * v,
            -0.179 - r * 0.773 * cos(a) - 0.034 * v,
            1.061 - 0.146 * v + 0.011 * sin(a),
        )
    )


cloth(bag, 31, 14, front, lambda t, v: px(244 + 6 * sin(t * tau), 291 + 10 * v))
b.grid("Fold", lambda t, v: bag(t, 1).lerp(V((-0.274, -0.209, 0.897)), v), 31, 5, hemp)
tube(lambda t: bag(t, 0), 0.0058, hemp, 31)
loop(V((-0.227, -0.181, 1.056)), X * 0.062, Z * 0.074, 0.0065, iron, 24)
for j in range(9):
    a = j * tau / 9
    p = V(
        (-0.233 + 0.038 * cos(a), -0.176 + 0.028 * sin(a), 1.054 + 0.018 * sin(7 * a))
    )
    sphere(p, (0.013, 0.012, 0.014), chalk, 9)
    tube(lambda t: p - V((0.021, 0.011, 0.054)) * t, 0.013, chalk, 8)
b.bone = "Loft"


def pouch(t, v):
    a = t * tau
    r = 0.047 + 0.057 * sin(v * pi) ** 0.83 + 0.005 * cos(7 * a + v * 4)
    return V(
        (
            0.007 + r * sin(a),
            0.217 + 0.083 * v - 0.671 * r * cos(a),
            1.083 - 0.213 * v + 0.012 * sin(3 * a),
        )
    )


cloth(pouch, 37, 17, back, lambda t, v: px(292 + 11 * sin(t * tau), 266 + 21 * v))
for k in (0, 1):
    b.grid(
        "Round",
        lambda t, v: pouch(t, k).lerp((pouch(0.25, k) + pouch(0.75, k)) * 0.5, v),
        37,
        4,
        plum,
    )
    tube(lambda t: pouch(t, k), 0.0047, mauve, 33)
# Rolled sleeves, chalk on the fingertips.
for side in (-1, 1):
    s = "." + str(side)
    a, e, w, c = arms[side]
    b.bone = "Spine"
    cloth(
        lambda t, v: a
        + V(
            (
                0.073 * sin(pi * v) * sin(t * tau),
                0.072 * sin(pi * v) * cos(t * tau),
                0.064 * cos(pi * v),
            )
        ),
        19,
        10,
        front,
        lambda t, v: px(273 + 8 * sin(t * tau), 129 + 26 * v),
    )
    b.bone = "Arm" + s
    along = (e - a).normalized()
    cross = along.cross(Y).normalized()
    depth = along.cross(cross)

    def sleeve(t, v):
        u = t * tau
        r = (
            0.061
            + 0.014 * sin(pi * v)
            + 0.007 * sin(8 * u + v * 3)
            + 0.007 * cos(21 * v + 2 * sin(4 * u))
        )
        return a.lerp(e, -0.084 + 1.019 * v) + r * (cross * sin(u) + depth * cos(u))

    cloth(
        sleeve,
        37,
        23,
        front,
        lambda t, v: px(274 + 9 * sin(t * tau + 2 * v), 148 + 31 * v),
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
            lambda t: sleeve(t, 0.628 + 0.087 * i + 0.043 * cos(7 * t + i)),
            0.012,
            plum if i != 1 else mauve,
            35,
        )
    for i in range(31):
        u = i / 31
        tube(
            lambda t: sleeve(u, 0.783 + 0.061 * t + 0.051 * cos(17 * u))
            + 0.002 * cos(11 * t) * cross,
            0.00194,
            hemp,
            6,
        )
    sphere(e, (0.057, 0.053, 0.051), plum, 14)
    b.bone = "Forearm" + s
    along = (w - e).normalized()
    cross = along.cross(Z).normalized()
    depth = along.cross(cross)

    def forearm(t, v):
        a = t * tau
        r = 0.043 - 0.019 * v + 0.007 * sin(pi * v) + 0.0013 * sin(4 * a + v * 3)
        return e.lerp(w, v) + r * (cross * sin(a) + depth * cos(a))

    cloth(
        forearm,
        33,
        19,
        front,
        lambda t, v: px(
            308 + 24 * v + 4 * sin(t * tau), 203 - 11 * v + 3 * sin(t * tau)
        ),
    )

    def gusset(t, v):
        a = t * tau
        r = 0.064 + 0.006 * sin(6 * a + v * 4) + 0.009 * sin(v * 15 + 3 * sin(2 * a))
        return e.lerp(w, -0.093 + 0.561 * v) + r * (cross * sin(a) + depth * cos(a))

    cloth(gusset, 39, 22, front, lambda t, v: px(261 + 11 * sin(t * tau), 206 + 16 * v))
    b.grid("Rolled", lambda t, v: gusset(t, 1).lerp(forearm(t, 0.468), v), 39, 5, knot)
    for j in range(3):
        tube(
            lambda t: gusset(t, 0.769 + 0.093 * j + 0.07 * sin(tau * t * 3 + j)),
            0.007,
            worn if j == 1 else hemp,
            32,
        )
    for i in range(22):
        tube(
            lambda t: gusset((i + 0.437 * t) / 22, 0.866 + 0.034 * sin(i)),
            0.002,
            linen,
            7,
        )
    b.bone = "Hand" + s
    rows = digits[side]
    sphere(w, (0.026, 0.03, 0.028), flesh, 13)
    palm = w.lerp(rows[2][0], 0.577)
    sphere(palm, (0.035, 0.031, 0.033), flesh, 17)
    for j, path in enumerate(rows):
        b.bone = "Hand" + s
        p = path[0]
        tube(lambda t: w.lerp(p, t), 0.016 if j else 0.017, flesh, 9)
        b.bone = names[j] + s

        def finger(t):
            i = max(0, min(2, int(3 * t)))
            f = t * 3 - i
            r, p, q, u = [path[min(3, max(0, k))] for k in range(i - 1, i + 3)]
            return p.lerp(q, f) + 0.5 * f * (1 - f) * (
                (1 - f) * (p * 2 - r - q) + f * (q * 2 - u - p)
            )

        r = 0.0104 - 0.00067 * j
        tube(finger, lambda t: r * (1 - 0.229 * t + 0.062 * cos(6 * pi * t)), flesh, 17)
        tube(lambda t: finger(0.251 * t), lambda t: r * (1.131 - 0.118 * t), skin, 7)
        sphere(p, (r * 1.147,) * 3, flesh, 9)
        sphere(path[-1], (r * 0.821,) * 3, flesh, 9)
        if j:
            sphere(
                finger(0.932) + X * (0.005 * side), (0.004, 0.0043, 0.0038), chalk, 8
            )
            for k in range(3):
                tube(
                    lambda t: finger(0.18 + 0.121 * k + 0.123 * t) - Y * r * 0.923,
                    0.0019,
                    chalk,
                    5,
                )
# A wooden counter and a tight gathering of madder, straw, grey,
# blue and ochre route tapes. Each tape has two selvages, an inset
# running stitch and a torn swallowtail. Rebend at five joints.
b.bone = "Implement"
tube(lambda t: grip + Z * (0.061 - 0.162 * t), 0.0227, wood, 15)
sphere(grip + 0.059 * Z, (0.028, 0.028, 0.019), brass, 13)
for i in range(3):
    loop(grip - Z * (0.031 + i * 0.013), X * 0.025, Y * 0.024, 0.005, plum, 21)
tints = [
    material("Dyed linen " + str(i), rgb)
    for i, rgb in enumerate(
        [
            (0.223, 0.037, 0.039),
            (0.394, 0.278, 0.174),
            (0.082, 0.108, 0.129),
            (0.194, 0.166, 0.126),
            (0.36, 0.19, 0.048),
        ]
    )
]
for j, (start, axis, length) in ribbons.items():
    b.bone = f"Ribbon.{j}.0"

    def path(t, v):
        w = (0.014 + 0.041 * ease(v / 0.14)) * (t - 0.5)
        z = v * length - 0.061 * max(0, 1 - abs(2 * t - 1)) * ease((v - 0.851) / 0.149)
        twist = 0.683 * sin(9 * v + j) + 0.317 * cos(14 * v + 2 * j) + 0.228 * j
        return (
            start
            + axis * z
            + V(
                (
                    w * cos(twist),
                    w * sin(twist)
                    - 0.01 * sin(21 * v + j) * v
                    + 0.004 * sin(9 * t + v * 3),
                    0.006 * sin(14 * v + 2 * j),
                )
            )
        )

    b.grid("Path ribbon", path, 11, 61, tints[j])
    for k in (0, 1):
        tube(lambda t: path(k, t), 0.0023, tints[j], 77)
        for i in range(26):
            tube(
                lambda t: path(0.097 + 0.817 * k, (i + 0.692 * t) / 26) - Y * 0.002,
                0.00092,
                linen,
                5,
            )
        for i in range(9):
            tube(
                lambda t: path(k + (1 - 2 * k) * 0.339 * i / 9, 1)
                + V((0.002 * sin(9 * t + i), -0.005 * t, -0.023 * t * sin(i) ** 2)),
                0.00127,
                tints[j],
                5,
            )
b.bone = "Loops"
for j in range(3):
    p = V((-0.049 + 0.052 * (j - 1), -0.256, 1.127 - 0.021 * j))

    def spare(t, v):
        a = v * tau
        return p + V(
            (
                0.038 * sin(a) + 0.021 * (t - 0.5) * cos(a),
                -0.099 * (1 - cos(a)) - 0.026 * t + 0.032 * sin(pi * v),
                (0.137 + 0.022 * j) * (cos(a) - 1) + 0.027 * sin(a) * t,
            )
        )

    b.grid("Folded tape", spare, 7, 32, tints[(0, 1, 4)[j]])
    tube(lambda t: spare(0, t), 0.0028, tints[(0, 1, 4)[j]], 37)
    loop(p, X * 0.017, Z * 0.022, 0.0037, brass, 16)
finish(body, rig, None)
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
    if name == "Hem.1":
        f = ease((1.124 - z) / 0.542)
        left = ease((0.181 - x) / 0.362)
        bind(v, {"Hem.1": f * (1 - left), "Hem.-1": f * left, "Root": 1 - f})
    elif name == "Braid.0":
        d = (1.662 - z) * 4 / 0.393 - 0.518
        i = max(0, min(2, int(d)))
        f = ease(d - i)
        bind(v, {f"Braid.{i}": 1 - f, f"Braid.{i+1}": f})
    elif name.startswith("Ribbon."):
        j = int(name.split(".")[1])
        start, axis, length = ribbons[j]
        d = (v.co - start).dot(axis) * 5 / length - 0.5
        i = max(0, min(3, int(d)))
        f = ease(d - i)
        bind(v, {f"Ribbon.{j}.{i}": 1 - f, f"Ribbon.{j}.{i+1}": f})
    elif name == "Spine" and z > 1.545 and x * x + y * y < 0.007:
        f = ease((z - 1.545) / 0.087)
        bind(v, {"Head": f, "Spine": 1 - f})
    elif name == "Spine" and z < 1.337:
        f = ease((z - 1.131) / 0.181)
        bind(v, {"Root": 1 - f, "Spine": f})
counts = dict(Idle=120, Move=36, Attack=66, Hit=19, Victory=93, Yield=72)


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
    # Chalk the route on a wall, free one ribbon and toss the bundle
    # up and across. The linen snaps open a beat after the wrist.
    breath = sin(p) * (name == "Idle")
    read = beat("Idle", 0.021, 0.216, 0.329, 0.562)
    point = beat("Idle", 0.371, 0.618, 0.768, 0.944)
    trace = beat("Attack", 0.011, 0.173, 0.188, 0.319)
    reel = beat("Attack", 0.092, 0.263, 0.294, 0.453)
    cast = beat("Attack", 0.287, 0.448, 0.487, 0.629)
    snap = beat("Attack", 0.317, 34 / 66, 34 / 66, 0.768)
    sweep = beat("Attack", 0.544, 0.698, 0.719, 0.929)
    catch = beat("Attack", 0.718, 0.814, 0.841, 0.967)
    hit = beat("Hit", 0.008, 0.17, 0.216, 0.537)
    duck = beat("Hit", 0.171, 0.411, 0.481, 0.945)
    flag = beat("Victory", 0.017, 0.284, 0.602, 0.872)
    chalk = beat("Victory", 0.163, 0.431, 0.682, 0.942)
    turn = beat("Victory", 0.386, 0.546, 0.627, 0.89)
    curtsy = beat("Victory", 0.677, 0.814, 0.836, 0.989)
    knot = beat("Yield", 0.016, 0.439, 0.563, 0.833)
    kneel = beat("Yield", 0.27, 0.952)
    shift = V(
        (
            0.043 * pace
            + 0.017 * read
            - 0.041 * point
            - 0.066 * trace
            + 0.077 * reel
            - 0.061 * cast
            - 0.014 * snap
            + 0.062 * sweep
            - 0.034 * catch
            - 0.093 * hit
            + 0.061 * duck
            + 0.057 * flag
            - 0.036 * chalk
            - 0.038 * turn
            + 0.057 * curtsy
            + 0.074 * knot
            - 0.064 * kneel,
            0.012 * breath
            - 0.022 * read
            + 0.023 * point
            - 0.024 * trace
            + 0.059 * reel
            - 0.117 * cast
            - 0.062 * snap
            + 0.036 * sweep
            - 0.029 * catch
            + 0.124 * hit
            - 0.068 * duck
            + 0.057 * flag
            - 0.036 * chalk
            + 0.014 * turn
            - 0.082 * curtsy
            - 0.079 * knot
            - 0.087 * kneel,
            -0.036 * pace**2
            + 0.006 * breath
            - 0.014 * read
            + 0.011 * point
            - 0.06 * trace
            - 0.036 * reel
            - 0.053 * cast
            - 0.047 * snap
            - 0.052 * sweep
            - 0.029 * catch
            - 0.073 * hit
            - 0.126 * duck
            + 0.014 * flag
            - 0.011 * chalk
            - 0.037 * turn
            - 0.113 * curtsy
            - 0.087 * knot
            - 0.199 * kneel,
        )
    )
    yaw = (
        0.146 * pace
        + 0.106 * read
        - 0.214 * point
        - 0.194 * trace
        + 0.486 * reel
        - 0.119 * cast
        - 0.271 * snap
        - 0.317 * sweep
        + 0.107 * catch
        + 0.432 * hit
        - 0.231 * duck
        + 0.242 * flag
        - 0.143 * chalk
        - 0.317 * turn
        + 0.324 * curtsy
        + 0.245 * knot
        - 0.329 * kneel
    )
    tilt = (
        0.039 * pace**2
        - 0.024 * breath
        + 0.111 * read
        - 0.121 * point
        + 0.139 * trace
        - 0.079 * reel
        + 0.139 * cast
        + 0.099 * snap
        + 0.074 * sweep
        + 0.119 * catch
        - 0.239 * hit
        + 0.314 * duck
        - 0.161 * flag
        + 0.052 * chalk
        + 0.11 * turn
        + 0.268 * curtsy
        + 0.156 * knot
        + 0.306 * kneel
    )
    roll = (
        0.059 * pace
        + 0.063 * read
        - 0.093 * point
        - 0.126 * trace
        + 0.163 * reel
        - 0.141 * cast
        - 0.067 * snap
        + 0.128 * sweep
        - 0.078 * catch
        - 0.218 * hit
        + 0.16 * duck
        - 0.179 * flag
        + 0.143 * chalk
        - 0.167 * turn
        + 0.104 * curtsy
        + 0.147 * knot
        - 0.138 * kneel
    )
    spine = Q(Z, yaw) @ Q(X, tilt) @ Q(Y, roll)
    head = (
        Q(
            Z,
            -0.773 * yaw
            + 0.183 * read
            - 0.549 * point
            - 0.299 * trace
            + 0.196 * reel
            - 0.161 * cast
            + 0.092 * snap
            - 0.317 * sweep
            + 0.136 * catch
            + 0.303 * hit
            - 0.163 * duck
            + 0.341 * flag
            - 0.457 * chalk
            - 0.212 * turn
            + 0.329 * curtsy
            + 0.218 * knot
            - 0.314 * kneel,
        )
        @ Q(
            X,
            0.047 * pace
            + 0.038 * breath
            + 0.371 * read
            - 0.27 * point
            + 0.222 * trace
            - 0.127 * reel
            - 0.081 * cast
            - 0.147 * snap
            + 0.132 * sweep
            + 0.229 * catch
            - 0.291 * hit
            + 0.298 * duck
            - 0.227 * flag
            + 0.079 * chalk
            + 0.189 * turn
            + 0.291 * curtsy
            + 0.33 * knot
            + 0.241 * kneel,
        )
        @ Q(Y, -0.739 * roll)
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    key("Head", head)
    swing = (
        0.213 * pace
        + 0.035 * breath
        + 0.081 * read
        - 0.094 * point
        - 0.218 * trace
        + 0.276 * reel
        - 0.221 * cast
        + 0.147 * snap
        - 0.277 * sweep
        + 0.173 * catch
        + 0.311 * hit
        - 0.196 * duck
        + 0.193 * flag
        - 0.23 * chalk
        + 0.272 * turn
        - 0.177 * curtsy
        + 0.139 * knot
        - 0.176 * kneel
    )
    previous = spine @ head
    for i in range(4):
        lag = i * 0.026
        toss = beat("Attack", 0.251 + lag, 0.401 + lag, 0.456 + lag, 0.634 + lag)
        fall = beat("Attack", 0.499 + lag, 0.631 + lag, 0.712 + lag, 0.864 + lag)
        q = (
            spine
            @ Q(Y, -0.561 * swing + 0.247 * toss - 0.44 * fall)
            @ Q(X, 0.123 * abs(pace) + 0.793 * abs(swing) + 0.176 * toss + 0.04 * fall)
        )
        key(f"Braid.{i}", previous.inverted() @ q)
        previous = q
    key(
        "Loops",
        Q(Y, 0.918 * swing)
        @ Q(X, -0.149 * abs(pace) - 0.712 * abs(swing) - 0.31 * kneel),
    )
    key(
        "Pouch",
        Q(Y, 0.319 * swing)
        @ Q(X, -0.131 * abs(pace) - 0.651 * abs(swing) - 0.236 * kneel),
    )
    key("Loft", Q(Y, -0.409 * swing) @ Q(X, 0.134 * abs(pace) + 0.71 * abs(swing)))
    for side in (-1, 1):
        s = "." + str(side)
        a, k, h = legs[s]
        step = beat("Attack", 0.197, 0.401, 0.602, 0.791) if side < 0 else 0
        target = (
            h
            + Y * (0.148 * side * walk * cos(p) - 0.243 * step)
            + Z * (0.078 * max(0, side * pace) ** 2 + 0.372 * step * (1 - step))
        )
        upper, lower, ext = solve(a, k, h, target - a - shift)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted())
        key(
            "Hem" + s,
            Q(
                X,
                0.184 * side * cos(p) * walk
                - 0.285 * step
                - 0.084 * read
                - 0.137 * trace
                - 0.072 * reel
                - 0.149 * snap
                - 0.064 * sweep
                - 0.135 * hit
                - 0.167 * duck
                - 0.147 * curtsy
                - 0.19 * knot
                - 0.246 * kneel,
            )
            @ Q(
                Y,
                -side
                * (
                    0.086 * abs(pace)
                    + 0.091 * trace
                    + 0.106 * snap
                    + 0.056 * hit
                    + 0.107 * duck
                    + 0.084 * curtsy
                    + 0.073 * knot
                    + 0.191 * kneel
                ),
            ),
            Z * (0.086 * kneel + 0.032 * duck + 0.029 * curtsy),
        )
        a, e, w, c = arms[side]
        if side < 0:
            d = (
                w
                - a
                + V(
                    (
                        -0.137 * abs(pace)
                        - 0.044 * read
                        - 0.391 * point
                        - 0.293 * trace
                        - 0.217 * reel
                        - 0.467 * cast
                        - 0.131 * snap
                        - 0.151 * sweep
                        - 0.049 * catch
                        - 0.386 * hit
                        - 0.21 * duck
                        - 0.262 * flag
                        - 0.373 * chalk
                        + 0.121 * turn
                        - 0.312 * curtsy
                        - 0.011 * knot
                        - 0.241 * kneel,
                        0.122 * walk * cos(p)
                        + 0.027 * read
                        + 0.114 * point
                        - 0.078 * trace
                        - 0.031 * reel
                        + 0.171 * cast
                        + 0.159 * snap
                        - 0.083 * sweep
                        - 0.036 * catch
                        - 0.123 * hit
                        + 0.104 * duck
                        + 0.137 * flag
                        + 0.079 * chalk
                        - 0.197 * turn
                        + 0.012 * curtsy
                        - 0.086 * knot
                        + 0.043 * kneel,
                        0.077 * pace
                        + 0.024 * breath
                        + 0.139 * read
                        + 0.313 * point
                        + 0.018 * trace
                        + 0.162 * reel
                        - 0.098 * cast
                        - 0.076 * snap
                        + 0.153 * sweep
                        - 0.051 * catch
                        + 0.219 * hit
                        - 0.14 * duck
                        + 0.151 * flag
                        + 0.29 * chalk
                        + 0.069 * turn
                        - 0.182 * curtsy
                        - 0.14 * knot
                        - 0.197 * kneel,
                    )
                )
            )
            orient = Q(
                Z,
                -0.284 * abs(pace)
                - 0.193 * read
                - 1.166 * point
                - 0.671 * trace
                - 0.423 * reel
                - 1.628 * cast
                - 0.762 * snap
                - 0.647 * sweep
                - 0.184 * catch
                - 1.091 * hit
                - 0.67 * duck
                - 0.719 * flag
                - 0.982 * chalk
                - 0.472 * turn
                - 1.173 * curtsy
                - 0.139 * knot
                - 0.769 * kneel,
            ) @ Q(
                Y,
                -0.318 * read
                - 0.554 * point
                + 0.217 * trace
                - 0.179 * reel
                + 0.398 * snap
                - 0.221 * sweep
                - 0.534 * hit
                + 0.239 * duck
                - 0.272 * flag
                - 0.421 * chalk
                + 0.461 * curtsy
                + 0.33 * knot
                + 0.579 * kneel,
            )
        else:
            world = grip + V(
                (
                    0.068 * pace
                    + 0.038 * breath
                    - 0.053 * read
                    + 0.114 * point
                    - 0.186 * trace
                    + 0.359 * reel
                    + 0.194 * cast
                    - 0.311 * sweep
                    + 0.093 * catch
                    + 0.196 * hit
                    - 0.097 * duck
                    + 0.377 * flag
                    - 0.101 * turn
                    + 0.109 * curtsy
                    - 0.184 * knot
                    - 0.087 * kneel,
                    -0.112 * abs(pace)
                    - 0.031 * read
                    - 0.043 * point
                    - 0.073 * trace
                    + 0.134 * reel
                    - 0.244 * cast
                    - 0.159 * sweep
                    - 0.073 * catch
                    - 0.091 * hit
                    - 0.171 * duck
                    + 0.038 * flag
                    - 0.109 * turn
                    - 0.163 * curtsy
                    - 0.176 * knot
                    - 0.293 * kneel,
                    0.061 * pace
                    + 0.017 * breath
                    + 0.071 * read
                    + 0.044 * point
                    - 0.109 * trace
                    + 0.244 * reel
                    + 0.173 * cast
                    + 0.061 * sweep
                    - 0.069 * catch
                    + 0.139 * hit
                    - 0.097 * duck
                    + 0.57 * flag
                    + 0.069 * chalk
                    - 0.138 * turn
                    - 0.117 * curtsy
                    - 0.149 * knot
                    - 0.263 * kneel,
                )
            )
            handrot = Q(
                Y, -0.739 * swing - 0.654 * flag + 0.294 * duck + 0.453 * kneel
            ) @ Q(
                X,
                -0.126 * pace
                + 0.213 * read
                - 0.217 * point
                + 0.177 * trace
                - 0.222 * reel
                - 0.564 * cast
                - 0.321 * sweep
                + 0.211 * catch
                + 0.267 * hit
                - 0.337 * duck
                - 0.453 * flag
                + 0.641 * turn
                + 0.271 * curtsy
                - 0.496 * knot
                - 0.158 * kneel,
            )
            world = world.lerp(V((0.161, -0.608, 1.256)), snap)
            handrot = handrot.slerp(Q(), snap)
            orient = spine.inverted() @ handrot
            d = hip + spine.inverted() @ (world - hip - shift) + orient @ (w - grip) - a
        d = d.normalized() * min(d.length, (e - a).length + (w - e).length - 0.003)
        upper, lower, ext = solve(a, e, w, d)
        key("Arm" + s, upper, ext)
        key("Forearm" + s, upper.inverted() @ lower)
        key("Hand" + s, lower.inverted() @ orient)
        for i, n in enumerate(names):
            angle = (
                0.065 * swing
                if side > 0
                else -0.289 * swing
                - 0.22 * abs(pace)
                - 0.318 * read
                - 0.387 * trace
                - 0.431 * reel
                - 0.641 * snap
                - 0.302 * hit
                - 0.431 * flag
                - 0.37 * turn
                - 0.591 * kneel
            )
            key(n + s, Q(Z, angle * (0.571 + 0.103 * i)))
    key("Implement")
    for j, (start, axis, length) in ribbons.items():
        prev = handrot
        for i in range(5):
            lag = 0.026 * i + 0.012 * abs(j - 1)
            raiseUp = beat("Attack", 0.086 + lag, 0.26 + lag, 0.271 + lag, 0.369 + lag)
            shoot = beat(
                "Attack",
                0.244 + lag,
                34 / 66 + 0.018 * abs(j - 1),
                34 / 66 + 0.018 * abs(j - 1),
                0.721 + lag,
            )
            flick = beat("Attack", 0.534 + lag, 0.661 + lag, 0.701 + lag, 0.837 + lag)
            fan = sin(i * 0.711 + 0.42 * j)
            x = (
                0.174 * (j - 2)
                + 0.114 * fan
                + 0.158 * pace
                - 0.165 * read
                + 0.161 * point
                - 0.324 * trace
                + 0.838 * raiseUp
                - 0.712 * flick
                + 0.531 * hit
                - 0.257 * duck
                + 0.622 * flag
                - 0.581 * turn
                + 0.186 * curtsy
                - 0.281 * knot
                + 0.162 * kneel
            )
            y = (
                -0.369
                - 0.143 * abs(pace)
                - 0.121 * read
                - 0.087 * point
                - 0.297 * trace
                - 0.374 * raiseUp
                - 0.261 * flick
                - 0.327 * hit
                - 0.448 * duck
                - 0.087 * flag
                - 0.221 * turn
                - 0.462 * curtsy
                - 0.713 * knot
                - 1.541 * kneel
            )
            z = (
                -1
                + 0.11 * fan
                + 0.051 * breath
                - 0.17 * pace
                + 0.211 * flag
                + 0.236 * turn
                + 0.33 * duck
                + 0.462 * kneel
            )
            path = V((x, y, z)).normalized()
            aim = V(
                (
                    -0.146 + 0.274 * (j - 1),
                    -1.118,
                    -0.038 + (0.123 + 0.071 * fan) * (j - 1),
                )
            ).normalized()
            rot = axis.rotation_difference(path.lerp(aim, shoot).normalized()) @ Q(
                axis, 0.816 * swing + 0.187 * fan
            )
            key(f"Ribbon.{j}.{i}", prev.inverted() @ rot)
            prev = rot


bake(rig, tuple(counts.values()), pose)
