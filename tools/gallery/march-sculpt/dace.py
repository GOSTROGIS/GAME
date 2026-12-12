"""Borin Dace, road wheel seller. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
import bmesh
from pathlib import Path
from math import sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/borin_dace"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Borin Dace" and len(body.data.vertices) > 0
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
    ankle = V((side * 0.197, -side * -0.081, 0.13))
    start = hip + X * 0.109 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.121
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)


arms = {}
names = ["Thumb", "Index", "Middle", "Ring", "Little"]
digits = {}
# The tugs are anchored at the acromion. Both hands stay on their
# solid buckles as tension changes through the shoulder returns.
grips = {}
tugs = {}
for side in (-1, 1):
    s = "." + str(side)
    a = V((side * 0.212, 0.006, 1.476))
    e = V((side * 0.31, -0.109, 1.186))
    g = V((side * 0.174, -0.242, 1.414))
    w = g + V((side * 0.062, -0.043, -0.068))
    rows = [
        [
            g + V((0.013 * side, 0.016, -0.021)),
            g + V((-0.016 * side, 0.03, -0.007)),
            g + V((-0.034 * side, 0.012, 0.022)),
            g + V((-0.017 * side, -0.012, 0.031)),
        ]
    ]
    for i in range(4):
        rows.append(
            [
                g
                + V(
                    (
                        side * (0.034 - 0.064 * t),
                        -0.013 - 0.024 * sin(pi * t) + 0.022 * t * t,
                        0.036 - 0.022 * i + 0.008 * t,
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
    joint("Hem" + s, hip + X * 0.097 * side, hip + X * 0.249 * side - Z * 0.647, "Root")
    grips[side] = g
    tugs[side] = "Implement" if side > 0 else "Pull"
    joint(tugs[side], g, g - Z * 0.073, "Hand" + s)
hub = V((0.093, -0.284, 1.189))
joint("Wheel", hub, hub - Y * 0.081, "Spine")
joint("Axle", hub, hub + Z * 0.097, "Wheel")
joint("Rope", V((-0.19, 0.143, 1.083)), V((-0.231, 0.191, 0.681)), "Root")
joint("Bag", V((0.193, 0.045, 1.121)), V((0.279, 0.012, 0.847)), "Root")
joint("Scarf", V((-0.011, 0.097, 1.566)), V((0.218, 0.263, 1.064)), "Spine")
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(966)
front = paint("Graven Road", folder / "march-concepts/borin_dace.webp")
back = paint("Cobbles", folder / "march-back-paintings/borin_dace-rear.webp")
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
    d = (v - mid) * 2.334
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x *= 1.084 - 0.071 * ease((-z - 0.038) / 0.041)
    z *= 1.102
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
            (ink, 0.0063, 0.00019),
            (iris, 0.00557, 0.00034),
            (ink, 0.00368, 0.00054),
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
        "borin_dace",
        rig,
        b,
        front,
        face,
        0.127,
        -0.196,
        1,
        False,
        0.492,
        0.00421,
        landmarks=coords,
    )
for name, rgb, rough in [
    ("Warm sclera", (0.21, 0.136, 0.094), 0.72),
    ("Hazel", (0.022, 0.049, 0.041), 0.47),
    ("Lid rose", (0.237, 0.099, 0.059), 0.804),
    ("Shadowed sienna", (0.23, 0.094, 0.046), 0.879),
]:
    mat = bpy.data.materials[name]
    mat.diffuse_color = (*rgb, 1)
    mat.roughness = rough
portrait_mesh = bpy.data.objects["Measured portrait"].data
# Resolve the sharp horizontal reflection across the far cheek in
# the source before the landmark triangles elongate it at the jaw.
import numpy as np

source_image = next(n.image for n in front.node_tree.nodes if n.type == "TEX_IMAGE")
pixels = np.empty(len(source_image.pixels), np.float32)
source_image.pixels.foreach_get(pixels)
arr = pixels.reshape(627, 627, 4)[::-1]
tile = arr[28:86, 272:327, :3]
v, u = np.mgrid[28:86, 272:327]
mask = np.exp(-(((v - 54) / 7.31) ** 4) - ((u - 291.5) / 14.6) ** 4)[..., None]
avg = tile.copy()
for _ in range(12):
    avg = 0.5 * avg + 0.125 * (
        np.roll(avg, 1, axis=0)
        + np.roll(avg, -1, axis=0)
        + np.roll(avg, 1, axis=1)
        + np.roll(avg, -1, axis=1)
    )
tile[:] += (0.81 * avg - tile) * 0.716 * mask
source_image.pixels.foreach_set(pixels)
source_image.update()
source_image.pack()


# The centre of the chin was almost outside the painting. Keep it
# away from the dark background pixels and let its highlight roll
# into the jaw instead of mirroring the shadow under the lower lip.
def face_uv(i):
    u, v, d = lm[mirror[i] if fitted[i][0] > 0.5 else i]
    lower = ease((627 * v - 62) / 4.5)
    middle = ease((627 * u - 300) / 12)
    return (
        u + 0.011 * ease((297 - 627 * u) / 12) - 0.0085 * lower * middle,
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
    x = 0.094 * sin(a) * (1 - 0.078 * max(0, -cos(a)))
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
x = 299 - 5 * np.sin(a) * np.cos(r * pi / 2) + 4 * np.sin(5 * v + a) * np.sin(v * pi)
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
    p = loc(0.089 * side, -0.003, -0.016)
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

    tube(brow, lambda t: 0.0004 + 0.00386 * sin(2.92 * t), umber, 21)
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
    d = 0.127 * f
    upper = ease((v - 0.764) / 0.236)
    ridges = (
        0.009
        * sin(pi * v) ** 2
        * (max(0, cos(abs((a + pi) % tau - pi) - (0.173 + 1.466 * v)))) ** 27
    )
    r = 0.059 + 0.057 * (1 - v) ** 2 + 0.009 * f - 0.031 * upper + ridges
    front = (r + 0.005) * cos(a)
    return V(
        (
            0.009 * f + r * sin(a) * cos(d) + front * sin(d),
            -0.023 * f + r * sin(a) * sin(d) - front * cos(d) + 0.014 * (1 - v),
            1.437 + 0.267 * v,
        )
    )


cloth(neck, 60, 31, front, lambda t, v: px(310 + 6 * cos(t * tau + v), 95 - 14 * v))
b.bone = "Head"
curls = [
    material(f"Smoked oak {i}", c)
    for i, c in enumerate(
        [
            (0.013, 0.007, 0.004),
            (0.031, 0.016, 0.009),
            (0.066, 0.046, 0.033),
            (0.128, 0.101, 0.077),
            (0.234, 0.214, 0.179),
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
        (0.103 + r) * sin(a) * sin(p),
        (0.119 + r) * cos(a) * sin(p) - 0.014,
        0.011 + (0.116 + r) * cos(p),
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
            0.108 - 0.084 * f + 0.009 * cos(4 * i),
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
        end = p - up * (0.016 + 0.023 * t + 0.023 * sin(j * 4.2) ** 2) + out * 0.004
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
    r = p - up * (0.054 + 0.019 * sin(4 * j) ** 2) + forward * 0.004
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
            48,
        )
# Long-weathered felt. The lowered side carries stitch repairs and
# overhead sun catches the exposed edge of the brass-bound cord.
band = material("Chestnut", (0.065, 0.024, 0.011))
dust = material("Tan", (0.204, 0.111, 0.051))


def brim(t, v):
    a = tau * t
    r = 0.103 + 0.144 * v + 0.011 * v * sin(5 * a + v * 3)
    return loc(
        r * sin(a),
        0.949 * r * cos(a) - 0.018,
        0.069
        + 0.031 * v * v
        + 0.048 * cos(a)
        + r * 0.136 * sin(a)
        + 0.026 * v * sin(3 * a + v)
        + 0.005 * sin(14 * a) * v,
    )


cloth(brim, 93, 19, back, lambda t, v: px(285 + 18 * sin(t * tau * 2), 51 + 13 * v))
b.grid("Facing", lambda t, v: brim(t, v) - Z * 0.006, 93, 13, band)
tube(lambda t: brim(t, 1) - Z * 0.003, 0.0051, band, 87)
for i in range(91):
    tube(lambda t: brim((i + 0.617 * t) / 91, 0.986) + Z * 0.0015, 0.00187, dust, 6)


def crown(t, v):
    a = tau * t
    r = 0.134 - 0.022 * v + 0.004 * sin(a * 7 + v * 3) + 0.003 * cos(v * 10)
    return loc(
        r * sin(a),
        r * cos(a) - 0.018,
        0.062
        + 0.099 * v
        + 0.048 * cos(a)
        + 0.015 * sin(a)
        + 0.013 * sin(v * 3 + a * 4),
    )


cloth(crown, 61, 19, front, lambda t, v: px(267 + 11 * sin(t * tau), 22 + 6 * v))
b.grid(
    "Pinched crown",
    lambda t, v: crown(t, 1).lerp(loc(0, -0.018, 0.157), v) - Z * 0.018 * sin(pi * v),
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
            (338 if side > 0 else 187) + 9 * sin(t * tau),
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
        lambda t, v: px((255 if side > 0 else 342) + 8 * sin(t * tau), (571 - 51 * v)),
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
        lambda t, v: px((328 if side > 0 else 213) + 10 * sin(t * tau), 511 - 28 * v),
    )
    for k0 in (0, 1):
        tube(lambda t: cuff(t, k0), 0.0061, knot, 39)
    for j in range(15):
        tube(lambda t: cuff((j + 0.552 * t) / 15, 0.089), 0.0019, hemp, 6)
    b.bone = "Thigh" + s

    def thigh(t, v):
        u = t * tau
        r = 0.121 + 0.009 * cos(u * 8 + v * 2) + 0.012 * cos(v * 9 + 3 * sin(4 * u))
        return k.lerp(a, -0.102 + 1.277 * v) + V(
            (r * sin(u), -(r + 0.018 * v) * cos(u), 0.032 * sin(v * 3 + u))
        )

    cloth(thigh, 41, 21, front, lambda t, v: px(213 + 11 * sin(t * tau), 449 - 31 * v))
    sphere(k, (0.106, 0.111, 0.117), night, 15)
b.bone = "Root"
sphere(hip, (0.233, 0.198, 0.178), night, 23)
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
            (1.381 * w + r) * sin(a),
            -(1.171 * d + r) * cos(a),
            z + 0.005 * cos(4 * a - 7 * v),
        )
    )


cloth(
    lambda t, v: blouse(t * tau, v),
    86,
    10,
    front,
    lambda t, v: px(295 + 8 * sin(6 * tau * t + v * 2), 191 - 53 * v),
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
    r = 0.24 + 0.156 * v + 0.016 * sin(11 * a + v * 4) + 0.017 * cos(6 * a + v * 3)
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
        lambda t, v: px((237 if i % 2 else 344) + 29 * t, 357 + 64 * v),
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
            (0.247 + 0.019 * v) * sin(a),
            -(0.221 + 0.042 * v) * cos(a),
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
b.bone = "Bag"


def bag(t, v):
    a = t * tau
    return V(
        (
            0.237 + 0.107 * sin(a) + 0.067 * v,
            0.11 + 0.036 * v - 0.084 * cos(a),
            1.071 - 0.243 * v + 0.009 * sin(4 * a + v),
        )
    )


cloth(bag, 34, 14, back, lambda t, v: px(209 + 41 * t, 334 + 41 * v))
for end in (0, 1):
    b.grid(
        "Lining",
        lambda t, v: bag(t, end).lerp((bag(0.25, end) + bag(0.75, end)) * 0.5, v),
        34,
        4,
        knot,
    )
    tube(lambda t: bag(t, end), 0.0048, worn, 32)


def flap(t, v):
    return bag(0.25 + 0.5 * t, 0.511 * v + 0.177 * v * sin(t * pi)) + Y * 0.013


cloth(flap, 22, 7, back, lambda t, v: px(211 + 36 * t, 314 + 14 * v))
tube(lambda t: flap(t, 1), 0.0049, worn, 24)
for t in (0.32, 0.68):
    tube(lambda v: flap(t, v) + Y * 0.002, 0.011, strap, 12)
    sphere(flap(t, 0.814) + Y * 0.01, (0.011,) * 3, brass, 10)
b.bone = "Rope"
coil = V((-0.231, 0.187, 1.076))
loop(coil, X * 0.034, Z * 0.046, 0.007, brass)
for i in range(7):

    def cord(t):
        a = t * tau
        return coil + V(
            (
                0.052 * sin(a) * (1.6 - 0.849 * cos(a)) - 0.042 * t + 0.005 * i,
                0.017 + 0.011 * i + 0.017 * sin(a * 2),
                (0.139 + 0.009 * i) * (cos(a) - 1) - 0.031,
            )
        )

    tube(cord, 0.0084, hemp, 34)
    tube(
        lambda t: cord(t) + 0.007 * (X * cos(132 * t) + Y * sin(132 * t)),
        0.0016,
        worn,
        106,
    )
for i in range(4):
    loop(
        coil - Z * (0.049 + 0.009 * i) + Y * 0.051,
        X * 0.047,
        Y * 0.061,
        0.006,
        knot,
        18,
    )
# Aligned shoulder tabs cross the yoke and terminate in stitched
# spade ends at the rear display rack.
b.bone = "Spine"
for side in (-1, 1):

    def harness(t, v):
        a = side * (0.827 - 1.577 * v + 0.197 * t)
        r = 0.209 - 0.088 * v**7 + 0.009 * side
        return V(((r + 0.057) * sin(a), r * cos(a), 1.123 + 0.391 * v - 0.011 * t))

    cloth(harness, 8, 23, back, lambda t, v: px(274 + 8 * t, 172 + 21 * v))
    for i in (0, 1):
        tube(lambda t: harness(i, t), 0.0048, band, 25)
        for j in range(21):
            tube(lambda t: harness(i, (j + 0.53 * t) / 21), 0.0016, dust, 6)
    for j in range(6):
        sphere(harness(0.5, 0.089 + 0.136 * j) + Y * 0.003, (0.0064,) * 3, brass, 9)

    def pad(t, v):
        return V(
            (
                side * (0.073 + 0.237 * t),
                -0.113 + 0.241 * v,
                1.521 + 0.052 * sin(v * pi) - 0.071 * t + 0.009 * sin(19 * t + 7 * v),
            )
        )

    cloth(pad, 23, 19, back, lambda t, v: px(221 + 27 * t, 122 + 19 * v))
    for j in range(27):
        p = pad(1, j / 27)
        tube(
            lambda t: p
            + V(
                (
                    side * 0.029 * t,
                    0.007 * sin(j + 6 * t),
                    -t * (0.031 + 0.039 * sin(j) ** 2),
                )
            ),
            0.0049,
            dust,
            9,
        )

    def leather(t, v):
        return arc(
            harness(t, 1),
            V((side * (0.124 + 0.048 * t), -0.007, 1.638)),
            V((side * (0.135 + 0.046 * t), -0.139, 1.512)),
            v,
        )

    cloth(leather, 7, 13, back, lambda t, v: px(266 + 7 * t, 133 + 21 * v))
    for i in (0, 1):
        tube(lambda t: leather(i, t), 0.0041, band, 17)
    # Half below and half above the pull travel with the hand,
    # with the top and bottom ends pinned against the chest.
    g = grips[side]
    b.bone = tugs[side]

    def tug(t):
        return g + Z * (0.091 - 0.167 * t) + X * 0.009 * side * sin(4 * t)

    tube(tug, 0.0213, band, 21)
    for i in (0, 1):
        p = tug(i)
        loop(p, X * 0.023, Z * 0.017, 0.0048, brass, 18)

        def stay(t, v):
            end = V((side * (0.157 + 0.019 * t), -0.258, 1.231)) if i else leather(t, 1)
            return (p + X * (0.033 * (t - 0.5))).lerp(end, v) - Y * 0.011 * sin(v * pi)

        cloth(stay, 7, 13, back, lambda t, v: px(276 + 7 * t, 172 + 11 * v))
        for j in (0, 1):
            tube(lambda t: stay(j, t), 0.0039, band, 13)
            for k in range(6):
                tube(lambda t: stay(j, (k + 0.416 * t) / 6), 0.0013, hemp, 6)
    b.bone = "Spine"
for rear in (-1, 1):

    def rack(t, v):
        return V(
            (
                0.397 * (t - 0.5),
                rear * (0.244 + 0.012 * sin(t * pi)),
                1.284 - 0.181 * v + 0.011 * sin(4 * t),
            )
        )

    cloth(rack, 19, 9, back, lambda t, v: px(277 + 61 * t, 221 + 21 * v))
    for i in (0, 1):
        tube(lambda t: rack(t, i), 0.011, strap, 23)
    for i in (0, 1):
        p = rack(i, 0.041)
        loop(p, X * 0.023, Z * 0.027, 0.0042, brass, 21)
        sphere(p, (0.012,) * 3, iron, 9)


def muff(t, v):
    a = t * tau
    r = 0.119 + 0.076 * v + 0.007 * sin(7 * a + v * 4) + 0.014 * cos(13 * v + 3 * a)
    return V(
        (
            r * sin(a),
            -0.023 - r * cos(a),
            1.605
            - 0.136 * v
            - 0.013 * cos(a)
            - 0.047 * v * cos(a) ** 8
            + 0.012 * sin(2 * a + 5 * v),
        )
    )


cloth(muff, 64, 24, back, lambda t, v: px(318 + 14 * sin(t * tau), 109 + 31 * v))
b.grid("Lining", lambda t, v: muff(t, 0).lerp(V((0, 0, 1.551)), v), 64, 5, night)
b.grid("Tuck", lambda t, v: muff(t, 1).lerp(V((0, 0, 1.411)), v), 64, 5, knot)
b.bone = "Scarf"


def drop(t, v):
    return V(
        (
            0.056 + 0.174 * t + 0.125 * v,
            0.139 + 0.102 * v + 0.021 * sin(17 * t + v * 4),
            1.557 - (0.511 + 0.037 * sin(t * 7) + 0.012 * cos(t * 51)) * v,
        )
    )


cloth(drop, 43, 21, back, lambda t, v: px(253 + 16 * t, 177 + 89 * v))
for j in range(27):
    tube(
        lambda t: drop(j / 27, 1) - Z * t * (0.018 + 0.022 * sin(j) ** 2),
        0.0022,
        berry,
        7,
    )
# Asymmetric sales coat over a lighter, split lining.
b.bone = "Hem.1"
for side in (-1, 1):
    for j in range(5):

        def overpanel(t, v):
            return apron(side * (0.31 + 0.55 * j + 0.671 * t + 0.18 * v), v) + V(
                (
                    side * 0.031 * (1 + j * 0.081),
                    -0.033 * cos(0.67 * j),
                    -0.049 - 0.007 * v * sin(3 * j + 4 * t) ** 2 + 0.013 * cos(37 * t),
                )
            )

        cloth(
            overpanel,
            17,
            16,
            back,
            lambda t, v: px((286 if j % 2 else 362) + 17 * t, 321 + 119 * v),
        )
        tube(lambda t: overpanel(0, t), 0.0034, worn, 17)
        for k in range(12):
            tube(
                lambda t: overpanel(k / 12, 1)
                + V((0.003 * t, 0.004 * sin(7 * t + k), -0.034 * t * sin(k * 5) ** 2)),
                0.0019,
                hemp,
                6,
            )
# Rolled linen turnbacks and bare hands wrapped around the buckles.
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
        lambda t, v: px(215 + 6 * sin(t * tau), 168 + 18 * v),
    )
    b.bone = "Arm" + s
    along = (e - a).normalized()
    cross = along.cross(Y).normalized()
    depth = along.cross(cross)

    def sleeve(t, v):
        u = t * tau
        r = (
            0.091
            + 0.014 * sin(pi * v)
            + 0.007 * sin(8 * u + v * 3)
            + 0.007 * cos(21 * v + 2 * sin(4 * u))
        )
        return a.lerp(e, -0.084 + 1.083 * v) + r * (cross * sin(u) + depth * cos(u))

    cloth(
        sleeve,
        37,
        23,
        back,
        lambda t, v: px(207 + 7 * sin(t * tau + 2 * v), 169 + 37 * v),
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
    sphere(e, (0.089, 0.089, 0.087), night, 13)
    b.bone = "Forearm" + s
    along = (w - e).normalized()
    cross = along.cross(Z).normalized()
    depth = along.cross(cross)

    def forearm(t, v):
        a = t * tau
        r = 0.064 - 0.024 * v + 0.008 * sin(pi * v) + 0.003 * sin(5 * a + 3 * v)
        return e.lerp(w, v) + r * (cross * sin(a) + depth * cos(a))

    cloth(
        forearm,
        32,
        19,
        front,
        lambda t, v: px(
            372 - 19 * v + 4 * sin(t * tau), 186 - 19 * v + 4 * sin(t * tau)
        ),
    )

    def gusset(t, v):
        a = t * tau
        r = 0.089 + 0.009 * sin(6 * a + 4 * v) + 0.012 * sin(18 * v + 3 * cos(a))
        return e.lerp(w, -0.198 + 0.544 * v) + r * (cross * sin(a) + depth * cos(a))

    cloth(gusset, 32, 21, front, lambda t, v: px(412 + 9 * sin(t * tau), 198 + 14 * v))
    b.grid("Turn", lambda t, v: gusset(t, 1).lerp(forearm(t, 0.346), v), 32, 4, hemp)
    for i in range(3):
        tube(
            lambda t: gusset(t, 0.681 + 0.103 * i + 0.047 * sin(7 * t)),
            0.0081,
            worn if i == 1 else hemp,
            33,
        )
    for j in range(2):
        loop(
            w - along * (0.009 + 0.012 * j),
            cross * 0.049,
            depth * 0.048,
            0.006,
            knot,
            24,
        )
    b.bone = "Hand" + s
    sphere(w, (0.037, 0.038, 0.037), flesh, 14)
    rows = digits[side]
    palm = w.lerp(rows[2][0], 0.606)
    sphere(palm, (0.046, 0.041, 0.043), flesh, 17)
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

        radius = 0.0134 - 0.00071 * j
        tube(
            finger,
            lambda t: radius * (1 - 0.217 * t + 0.057 * cos(6 * pi * t)),
            flesh,
            16,
        )
        sphere(knuckle, (radius * 1.027,) * 3, flesh, 9)
        sphere(path[-1], (radius * 0.826,) * 3, flesh, 9)
        if j:
            sphere(finger(0.876) - X * side * 0.009, (0.005, 0.004, 0.006), skin, 9)
    b.bone = "Hand" + s
    tube(lambda t: w.lerp(palm, t), lambda t: 0.037 + 0.004 * t, flesh, 12)
    for i in range(3):
        edge = rows[i + 1][0]
        tube(lambda t: palm.lerp(edge, t) - Y * 0.029 * sin(t * pi), 0.0027, skin, 9)
# Six samples on the racks and belt. Quartered felloes with
# inner ash pins. The forward sample is the returning wheel.
oak = material("Ash heart", (0.166, 0.073, 0.026))
oakEnd = material("End grain", (0.214, 0.109, 0.039))


def wheel(p, r, faceIndex, quality):
    def rim(t, v):
        a = t * tau
        y, h = [
            (-0.113, 0.833),
            (-0.111, 0.981),
            (-0.089, 1),
            (0.089, 1),
            (0.112, 0.973),
            (0.111, 0.833),
            (-0.113, 0.833),
        ][round(v * 6)]
        return p + r * V((h * sin(a), y, h * cos(a)))

    n = 56 if quality else 34
    cloth(
        rim,
        n,
        6,
        front,
        lambda t, v: px(237 + 5 * sin(t * tau * 4), 228 + 7 * cos(t * tau * 3 + v)),
    )
    for j in (-1, 1):
        loop(p + Y * r * 0.107 * j, X * r * 0.922, Z * r * 0.922, 0.041 * r, oakEnd, n)
    loop(p, X * r * 0.992, Z * r * 0.992, 0.032 * r, iron, n)
    tube(lambda t: p + Y * (t - 0.5) * r * 0.424, 0.198 * r, oak, 11)
    for j in (-1, 1):
        q = p + Y * r * 0.219 * j
        sphere(q, (r * 0.201, r * 0.079, r * 0.201), iron, 14)
        sphere(q + Y * r * 0.061 * j, (0.132 * r, 0.071 * r, 0.132 * r), brass, 11)
    for i in range(12):
        a = tau * i / 12
        d = X * sin(a) + Z * cos(a)
        tube(
            lambda t: p + r * d * (0.15 + 0.712 * t),
            lambda t: r * (0.054 - 0.017 * t),
            oak if i % 2 else oakEnd,
            13,
        )
        q = p + r * d * 0.917 + Y * r * 0.138 * faceIndex
        sphere(q, (r * 0.046,) * 3, iron, 7)
        if quality:
            tube(
                lambda t: p + r * d * (0.174 + 0.63 * t) + Y * 0.039 * r * faceIndex,
                0.008 * r,
                hemp,
                11,
            )
            sphere(q + Y * r * 0.041 * faceIndex, (r * 0.021,) * 3, brass, 7)
            tube(lambda t: p + r * d * (0.137 + 0.142 * t), 0.069 * r, brass, 9)


for sign in (-1, 1):
    b.bone = "Spine"
    wheel(V((0.093 * sign, 0.291, 1.189)), 0.086, 1, False)
    b.bone = "Root"
    wheel(V((0.248 * sign, -0.222, 1.022)), 0.061, -1, False)
b.bone = "Spine"
wheel(V((-0.093, -0.284, 1.189)), 0.089, -1, False)
b.bone = "Axle"
wheel(hub, 0.089, -1, True)
finish(body, rig, None)
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
    if name == "Hem.1":
        f = ease((1.124 - z) / 0.542)
        left = ease((0.181 - x) / 0.362)
        bind(v, {"Hem.1": f * (1 - left), "Hem.-1": f * left, "Root": 1 - f})
    elif name in tugs.values():
        f = ease(max((z - 1.501) / 0.031, (1.341 - z) / 0.101))
        bind(v, {name: 1 - f, "Spine": f})
    elif name == "Spine" and z > 1.545 and x * x + y * y < 0.007:
        f = ease((z - 1.545) / 0.087)
        bind(v, {"Head": f, "Spine": 1 - f})
    elif name == "Spine" and z < 1.337:
        f = ease((z - 1.131) / 0.181)
        bind(v, {"Root": 1 - f, "Spine": f})
counts = dict(Idle=129, Move=42, Attack=76, Hit=21, Victory=98, Yield=67)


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
    # A squeeze on the brass tugs unlocks a cart sample. The hub
    # turns to the line of travel before the rim meets the road.
    breath = sin(p) * (name == "Idle")
    smile = beat("Idle", 0.017, 0.231, 0.303, 0.481)
    lean = beat("Idle", 0.341, 0.583, 0.721, 0.931)
    wind = beat("Attack", 0.011, 0.169, 0.211, 0.348)
    pull = beat("Attack", 0.061, 0.249, 0.289, 0.467)
    send = beat("Attack", 0.215, 0.439, 0.51, 0.679)
    follow = beat("Attack", 0.403, 0.554, 0.581, 0.749)
    brake = beat("Attack", 0.604, 0.722, 0.764, 0.893)
    settle = beat("Attack", 0.756, 0.861, 0.894, 0.99)
    hit = beat("Hit", 0.003, 0.16, 0.214, 0.524)
    wince = beat("Hit", 0.145, 0.439, 0.538, 0.961)
    check = beat("Victory", 0.015, 0.176, 0.241, 0.451)
    boast = beat("Victory", 0.164, 0.399, 0.637, 0.898)
    tip = beat("Victory", 0.398, 0.557, 0.592, 0.717)
    nod = beat("Victory", 0.683, 0.814, 0.863, 0.979)
    descent = beat("Yield", 0.012, 0.409)
    slump = beat("Yield", 0.266, 0.913)
    shift = V(
        (
            0.044 * pace
            + 0.039 * smile
            - 0.051 * lean
            + 0.067 * wind
            - 0.037 * pull
            - 0.057 * send
            + 0.039 * follow
            + 0.063 * brake
            - 0.039 * settle
            - 0.081 * hit
            + 0.061 * wince
            - 0.049 * check
            + 0.055 * boast
            - 0.098 * tip
            - 0.061 * nod
            + 0.059 * descent
            - 0.081 * slump,
            0.011 * breath
            + 0.024 * smile
            - 0.021 * lean
            + 0.033 * wind
            + 0.037 * pull
            - 0.134 * send
            - 0.048 * follow
            + 0.047 * brake
            - 0.042 * settle
            + 0.114 * hit
            - 0.069 * wince
            - 0.031 * check
            + 0.067 * boast
            - 0.061 * tip
            - 0.071 * nod
            - 0.058 * descent
            - 0.079 * slump,
            -0.029 * pace**2
            + 0.006 * breath
            - 0.012 * smile
            - 0.011 * lean
            - 0.068 * wind
            - 0.027 * pull
            - 0.067 * send
            - 0.058 * follow
            - 0.028 * brake
            - 0.021 * settle
            - 0.089 * hit
            - 0.121 * wince
            - 0.064 * check
            + 0.014 * boast
            - 0.061 * tip
            - 0.078 * nod
            - 0.072 * descent
            - 0.167 * slump,
        )
    )
    yaw = (
        -0.143 * pace
        + 0.211 * smile
        - 0.193 * lean
        - 0.281 * wind
        + 0.462 * pull
        - 0.071 * send
        - 0.296 * follow
        + 0.247 * brake
        - 0.114 * settle
        + 0.386 * hit
        - 0.273 * wince
        - 0.204 * check
        + 0.379 * boast
        - 0.537 * tip
        - 0.474 * nod
        + 0.224 * descent
        - 0.306 * slump
    )
    pitch = (
        0.041 * pace**2
        - 0.038 * breath
        - 0.062 * smile
        + 0.089 * lean
        + 0.121 * wind
        - 0.311 * pull
        + 0.217 * send
        + 0.148 * follow
        - 0.151 * brake
        + 0.11 * settle
        - 0.292 * hit
        + 0.286 * wince
        + 0.116 * check
        - 0.243 * boast
        + 0.22 * tip
        + 0.196 * nod
        + 0.154 * descent
        + 0.413 * slump
    )
    roll = (
        0.063 * pace
        + 0.097 * smile
        - 0.096 * lean
        + 0.13 * wind
        - 0.212 * pull
        + 0.134 * send
        - 0.111 * follow
        + 0.147 * brake
        - 0.088 * settle
        - 0.194 * hit
        + 0.158 * wince
        - 0.114 * check
        + 0.147 * boast
        - 0.271 * tip
        + 0.132 * nod
        + 0.118 * descent
        - 0.167 * slump
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, roll)
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.771 * yaw
            + 0.337 * smile
            - 0.427 * lean
            + 0.173 * wind
            - 0.187 * pull
            - 0.141 * send
            + 0.159 * follow
            - 0.184 * brake
            + 0.192 * settle
            + 0.32 * hit
            - 0.137 * wince
            + 0.297 * check
            - 0.146 * boast
            + 0.428 * tip
            - 0.248 * nod
            + 0.214 * descent
            - 0.264 * slump,
        )
        @ Q(
            X,
            -0.041 * pace
            + 0.023 * breath
            - 0.168 * smile
            + 0.269 * lean
            + 0.212 * wind
            - 0.171 * pull
            + 0.113 * send
            + 0.211 * follow
            + 0.227 * brake
            + 0.114 * settle
            - 0.241 * hit
            + 0.251 * wince
            + 0.271 * check
            - 0.207 * boast
            + 0.277 * tip
            + 0.291 * nod
            + 0.287 * descent
            + 0.292 * slump,
        )
        @ Q(Y, -0.627 * roll),
    )
    sway = (
        0.189 * pace
        + 0.031 * breath
        + 0.161 * smile
        - 0.143 * lean
        + 0.187 * wind
        - 0.273 * pull
        + 0.215 * send
        - 0.209 * follow
        + 0.243 * brake
        - 0.121 * settle
        - 0.271 * hit
        + 0.207 * wince
        - 0.167 * check
        + 0.247 * boast
        - 0.33 * tip
        + 0.187 * nod
        + 0.177 * descent
        - 0.213 * slump
    )
    key("Rope", Q(Y, 0.843 * sway) @ Q(X, 0.917 * abs(sway)))
    key("Bag", Q(Y, -0.667 * abs(sway)) @ Q(X, 0.511 * sway))
    key(
        "Scarf",
        Q(Y, -0.879 * sway) @ Q(X, 1.142 * abs(sway) + 0.214 * send + 0.176 * hit),
    )
    for side in (-1, 1):
        s = "." + str(side)
        a, k, h = legs[s]
        step = beat("Attack", 0.171, 0.402, 0.531, 0.821) if side < 0 else 0
        target = (
            h
            + Y * (0.152 * side * walk * cos(p) - 0.346 * step)
            + Z * (0.094 * max(0, side * pace) ** 2 + 0.381 * step * (1 - step))
        )
        upper, lower, ext = solve(a, k, h, target - a - shift)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted())
        key(
            "Hem" + s,
            Q(
                X,
                0.167 * side * cos(p) * walk
                - 0.277 * step
                - 0.087 * wind
                - 0.108 * send
                - 0.144 * follow
                - 0.095 * hit
                - 0.155 * wince
                - 0.09 * check
                - 0.112 * tip
                - 0.127 * nod
                - 0.103 * descent
                - 0.243 * slump,
            )
            @ Q(
                Y,
                -side
                * (
                    0.073 * abs(pace)
                    + 0.052 * wind
                    + 0.114 * send
                    + 0.129 * hit
                    + 0.062 * wince
                    + 0.076 * tip
                    + 0.148 * slump
                ),
            ),
        )
        a, e, w, c = arms[side]
        d = (
            w
            - a
            + V(
                (
                    side
                    * (
                        0.024 * abs(pace)
                        + 0.019 * smile
                        + 0.027 * lean
                        + 0.039 * wind
                        + 0.041 * pull
                        + 0.026 * send
                        + 0.024 * follow
                        + 0.021 * brake
                        + 0.012 * settle
                        + 0.051 * hit
                        + 0.036 * wince
                        + 0.029 * check
                        + 0.036 * boast
                        + 0.031 * tip
                        + 0.047 * nod
                        + 0.014 * descent
                        + 0.047 * slump
                    ),
                    0.039 * side * pace
                    + 0.012 * breath
                    - 0.023 * smile
                    - 0.041 * lean
                    - 0.031 * wind
                    - 0.128 * pull
                    - 0.073 * send
                    - 0.023 * follow
                    - 0.113 * brake
                    - 0.038 * settle
                    - 0.09 * hit
                    - 0.051 * wince
                    - 0.037 * check
                    - 0.121 * boast
                    - 0.073 * tip
                    - 0.046 * nod
                    - 0.039 * descent
                    - 0.071 * slump,
                    0.036 * side * pace
                    + 0.012 * breath
                    + 0.032 * smile
                    - 0.043 * lean
                    - 0.047 * wind
                    + 0.061 * pull
                    - 0.077 * send
                    - 0.016 * follow
                    + 0.049 * brake
                    - 0.044 * settle
                    + 0.067 * hit
                    - 0.053 * wince
                    - 0.037 * check
                    + 0.069 * boast
                    - 0.058 * tip
                    - 0.043 * nod
                    - 0.053 * descent
                    - 0.061 * slump,
                )
            )
        )
        orient = Q(
            X,
            -0.618 * sway
            - 0.337 * pull
            + 0.231 * send
            - 0.316 * brake
            - 0.331 * boast
            + 0.193 * slump,
        ) @ Q(Y, side * 0.447 * sway)
        upper, lower, ext = solve(a, e, w, d)
        key("Arm" + s, upper, ext)
        key("Forearm" + s, upper.inverted() @ lower)
        key("Hand" + s, lower.inverted() @ orient)
        for i, n in enumerate(names):
            key(n + s, Q(Z, 0.189 * side * sway))
        key(tugs[side])
    throw = beat("Attack", 0.231, 38 / 76, 38 / 76, 0.807)
    release = beat("Attack", 0.231, 0.348, 0.637, 0.807)
    roll = beat("Attack", 0.295, 0.409, 0.592, 0.764)
    push = beat("Victory", 0.137, 0.413, 0.701, 0.904)
    hold = beat("Victory", 0.278, 0.561, 0.61, 0.842)
    hubrest = hip + shift + spine @ (hub - hip)
    target = V((0, -1.55, 0.321))
    center = hubrest.lerp(target, throw) + V(
        (
            0.034 * release * (1 - roll),
            -0.361 * release * (1 - throw),
            0.171 * (release - roll),
        )
    )
    center += spine @ V((-0.074 * hold, -0.281 * push, 0.049 * hold))
    center.z = 0.321 * roll + (1 - roll) * center.z
    spin = spine.slerp(Q(Z, pi * 0.5), release)
    key("Wheel", spine.inverted() @ spin, spine.inverted() @ (center - hubrest))
    key(
        "Axle",
        Q(
            Y,
            -3.227 * throw
            - 2 * pi * push
            + 0.32 * lean
            + 0.448 * wind
            - 0.342 * pull
            + 0.481 * hit
            + 0.14 * wince
            - 0.274 * check
            + 0.416 * nod
            - 0.32 * descent
            + 0.199 * slump,
        ),
    )
    # The miniature unfolds to the diameter of a child's cart wheel.
    axle = rig.pose.bones["Axle"]
    axle.scale = (1 + 2.453 * roll + 0.534 * hold,) * 3
    axle.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
