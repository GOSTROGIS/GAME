"""Rolm Thaw, ice cellar porter. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
import bmesh
from pathlib import Path
from math import sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/rolm_thaw"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Rolm Thaw" and len(body.data.vertices) == 36005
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
    ankle = V((side * 0.222, -side * 0.038, 0.13))
    start = hip + X * 0.109 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.121
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)


arms = {}
names = ["Thumb", "Index", "Middle", "Ring", "Little"]
digits = {}
# Each wooden carrying grip sits between two plates. The steel
# bows turn at a shared pin, each enclosing one block of river ice.
grips = {}
tongs = {}
for side in (-1, 1):
    s = "." + str(side)
    a = V((side * 0.239, 0.011, 1.489))
    e = V((side * 0.378, -0.031, 1.194))
    g = V((side * 0.473, -0.153, 0.901))
    w = g + V((-side * 0.023, 0.019, 0.091))
    rows = [
        [
            g + V((side * x, y, z))
            for x, y, z in [
                (-0.034, 0.014, 0.054),
                (-0.056, -0.012, 0.039),
                (-0.061, -0.038, 0.017),
                (-0.047, -0.043, -0.015),
            ]
        ]
    ]
    for i in range(4):
        rows.append(
            [
                g
                + V(
                    (
                        side * (-0.043 + 0.028 * i + 0.007 * t),
                        -0.014 - 0.03 * sin(pi * t) + 0.038 * t * t,
                        0.046 - 0.091 * t,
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
    joint("Hem" + s, hip + X * 0.101 * side, hip + X * 0.281 * side - Z * 0.619, "Root")
    grips[side] = g
    name = "Implement" if side > 0 else "Port"
    tongs[side] = name
    joint(name, g, g - Z * 0.412, "Hand" + s)
    joint("Block" + s, g - Z * 0.624, g - Z * 0.789, name)
    for sign in (-1, 1):
        joint(
            "Bow" + s + "." + str(sign),
            g - Z * 0.412,
            g + X * sign * 0.126 - Z * 0.711,
            name,
        )
joint("Rope", V((-0.163, 0.176, 1.121)), V((-0.197, 0.236, 0.762)), "Root")
joint("Bag", V((0.149, 0.163, 1.119)), V((0.178, 0.216, 0.902)), "Root")
joint("Apron", V((0, -0.203, 1.119)), V((0, -0.349, 0.616)), "Root")
joint("Scarf", V((0.039, -0.187, 1.481)), V((0.069, -0.274, 1.171)), "Spine")
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(966)
front = paint("Underways", folder / "march-concepts/rolm_thaw.webp")
back = paint("Vault", folder / "march-back-paintings/rolm_thaw-rear.webp")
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
    if radius(0.5) > 0.012 and not hair and not mat.name.startswith("Shearling"):
        b.tube("Cord", fn, radius, mat, n)
        return
    # A separate, lighter cross section for individual stitches and
    # flyaway hair. Transport each section to avoid twisting the seam.
    sides = 4 if radius(0.5) < 0.003 else 5
    if hair:
        sides = 3 if radius(0.5) < 0.0027 else 4
    n = max(3, round((0.466 if hair else 0.573) * n))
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
    d = (v - mid) * 2.538
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x *= 1.103 - 0.083 * ease((-z - 0.038) / 0.041)
    z *= 1.121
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
def keen(mesh, offset=0, gaze=0.392, opening=0.00386):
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
            (ink, 0.00683, 0.00019),
            (iris, 0.00583, 0.00033),
            (ink, 0.00378, 0.00057),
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
        sphere(disk(2.344, 0.00341, 0.00076), (0.00074,) * 3, glint, 8)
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
        "rolm_thaw",
        rig,
        b,
        front,
        face,
        0.143,
        -0.126,
        1,
        False,
        0.467,
        0.00437,
        landmarks=coords,
    )
for name, rgb, rough in [
    ("Warm sclera", (0.187, 0.114, 0.085), 0.72),
    ("Hazel", (0.011, 0.019, 0.013), 0.47),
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
tile = arr[29:81, 296:343, :3]
v, u = np.mgrid[29:81, 296:343]
mask = np.exp(-(((v - 54) / 6.76) ** 4) - ((u - 318.5) / 11.46) ** 4)[..., None]
avg = tile.copy()
for _ in range(12):
    avg = 0.5 * avg + 0.125 * (
        np.roll(avg, 1, axis=0)
        + np.roll(avg, -1, axis=0)
        + np.roll(avg, 1, axis=1)
        + np.roll(avg, -1, axis=1)
    )
tile[:] += (avg - tile) * 0.89 * mask
source_image.pixels.foreach_set(pixels)
source_image.update()
source_image.pack()


# The centre of the chin was almost outside the painting. Keep it
# away from the dark background pixels and let its highlight roll
# into the jaw instead of mirroring the shadow under the lower lip.
def face_uv(i):
    u, v, d = lm[mirror[i] if fitted[i][0] > 0.5 else i]
    lower = ease((627 * v - 69) / 4.5)
    middle = ease((627 * u - 322) / 12)
    return (
        u + 0.011 * ease((319 - 627 * u) / 12) - 0.0085 * lower * middle,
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
    x = 0.095 * sin(a) * (1 - 0.078 * max(0, -cos(a)))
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
x = 321 - 5 * np.sin(a) * np.cos(r * pi / 2) + 4 * np.sin(5 * v + a) * np.sin(v * pi)
z = 54 - 3 * np.cos(a) * np.cos(r * pi / 2) + 2 * np.sin(10 * a + 7 * v) * (1 - r)
rear = plate(front)(x, z)
# Retain the muted shading of the cheeks, without carrying
# highlights in the portrait into long stripes across the crown.
rng0 = np.random.default_rng(229)
noise = rng0.normal(1, 0.065, (height, width, 1))
tone = 0.53 + 0.45 * np.cos(a) * np.cos(r * pi * 0.5) + 0.14 * r
reddening = 0.025 * np.sin(19 * t + 7 * v) * np.cos(a * 3 - 31 * v)
side = np.array([0.162, 0.079, 0.056]) * (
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
    p = loc(0.092 * side, -0.003, -0.016)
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

    tube(brow, lambda t: 0.0004 + 0.0041 * sin(2.92 * t), umber, 21)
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
    d = 0.229 * f
    upper = ease((v - 0.764) / 0.236)
    ridges = (
        0.009
        * sin(pi * v) ** 2
        * (max(0, cos(abs((a + pi) % tau - pi) - (0.173 + 1.466 * v)))) ** 27
    )
    r = 0.062 + 0.059 * (1 - v) ** 2 + 0.009 * f - 0.031 * upper + ridges
    front = (r + 0.005) * cos(a)
    return V(
        (
            0.009 * f + r * sin(a) * cos(d) + front * sin(d),
            -0.023 * f + r * sin(a) * sin(d) - front * cos(d) + 0.014 * (1 - v),
            1.437 + 0.267 * v,
        )
    )


cloth(neck, 60, 31, front, lambda t, v: px(323 + 6 * cos(t * tau + v), 95 - 14 * v))
b.bone = "Head"
curls = [
    material(f"Smoked oak {i}", c)
    for i, c in enumerate(
        [
            (0.013, 0.007, 0.004),
            (0.031, 0.016, 0.009),
            (0.046, 0.027, 0.017),
            (0.095, 0.071, 0.048),
            (0.126, 0.104, 0.086),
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
            0.159 - 0.103 * f + 0.009 * cos(4 * i),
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

        lock(comb, 0.014, i % 3, 37)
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
        end = p - up * (0.013 + 0.021 * t + 0.026 * sin(j * 4.2) ** 2) + out * 0.004
        lock(
            lambda t: arc(head, p + out * 0.024, end, t)
            + right * 0.004 * sin(9 * t + j * 2.71),
            0.0089,
            j % 3,
            15,
        )
    for j in range(16):
        f = j / 16
        p = points[0] + up * (0.012 + 0.004 * f) + right * side * 0.003 * f
        r = (
            points[61 if side < 0 else 291]
            + up * (0.009 - 0.023 * f)
            + right * side * (0.012 + 0.004 * f)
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
# Loose crown over the part and down the nape.
for i in range(32):
    f = i / 31
    x = 0.191 * (f - 0.5)
    a = cap(0.774 * (2 * f - 1), 0.938)
    q = loc(x - 0.014, 0.098, 0.188 - 0.035 * (2 * f - 1) ** 2)
    mid = loc(x, -0.026, 0.119 - 0.028 * (2 * f - 1) ** 2)
    h = loc(x + 0.024, -0.188, 0.086)
    z = loc(0.967 * x, -0.106, -0.081)

    def crown(t):
        p = arc(a, q, mid, 2 * t) if t < 0.5 else arc(mid, h, z, 2 * t - 1)
        return (
            p
            + up * 0.011 * cos(16 * t + 2 * i)
            + right * 0.007 * sin(18 * t + i * 0.697)
        )

    lock(crown, 0.0121, i % 3, 39)
    if i % 3 == 0:
        tube(lambda t: crown(t) + up * 0.007 - forward * 0.003, 0.0017, curls[3], 33)
# Coarse russet goatee covers the break between the narrow
# moustache and the greying underchin.
for j in range(46):
    f = j / 45
    p = points[17] + right * 0.059 * (f - 0.5) + up * (0.002 + 0.011 * cos(f * tau))
    q = p - up * 0.027 + forward * 0.026
    r = p - up * (0.062 + 0.018 * sin(2.11 * j) ** 2) + forward * 0.007
    lock(lambda t: arc(p, q, r, t) + 0.003 * right * sin(13 * t + j), 0.0054, j % 4, 17)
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
            (392 if side > 0 else 214) + 9 * sin(t * tau),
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
        lambda t, v: px((239 if side > 0 else 381) + 8 * sin(t * tau), (571 - 51 * v)),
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
        lambda t, v: px((366 if side > 0 else 246) + 19 * sin(t * tau), 506 - 29 * v),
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
            (1.471 * w + r) * sin(a),
            -(1.321 * d + r) * cos(a),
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
# Belt straps cross between the shoulders. Leather buckle made in
# the inclined frame so the tongue lies over the loaded strap.
for side in (-1, 1):
    for rear in (0, 1):

        def brace(t, v):
            a = (
                pi + side * (0.597 - 1.368 * v + 0.189 * t)
                if rear
                else side * (1.014 - 0.438 * v + 0.209 * t)
            )
            r = 0.184 + 0.031 * sin(v * pi) - 0.041 * v**5 + 0.009 * side * rear
            return V(((r + 0.057) * sin(a), -r * cos(a), 1.148 + 0.329 * v - 0.023 * t))

        cloth(brace, 8, 23, back, lambda t, v: px(355 + 6 * t, 203 - 11 * v))
        for k in (0, 1):
            tube(lambda t: brace(k, t), 0.0041, worn, 26)
            for j in range(16):
                tube(lambda t: brace(k, (j + 0.441 * t) / 16), 0.0013, hemp, 5)
        if not rear or side > 0:
            f = 0.507 if rear else 0.46
            p = brace(0.5, f) + Y * (0.013 if rear else -0.013)
            dx = (brace(1, f) - brace(0, f)).normalized() * 0.033
            dy = (brace(0.5, f + 0.1) - brace(0.5, f - 0.1)).normalized() * 0.025
            for j in (-1, 1):
                tube(lambda t: p + j * dx + dy * (2 * t - 1), 0.0047, brass, 7)
                tube(lambda t: p + j * dy + dx * (2 * t - 1), 0.0047, brass, 7)
            tube(lambda t: p + dx * (2 * t - 1) + Y * 0.004, 0.004, iron, 7)
# Split work coat.
b.bone = "Hem.1"


def apron(a, v):
    r = 0.245 + 0.129 * v + 0.016 * sin(11 * a + v * 4) + 0.017 * cos(6 * a + v * 3)
    return V(
        (
            r * sin(a),
            -(r - 0.063 * v) * cos(a),
            1.134
            - v
            * (0.582 + 0.025 * sin(7 * a) + 0.009 * cos(21 * a) + 0.034 * cos(2 * a)),
        )
    )


for i in range(4):

    def panel(t, v):
        return apron((t - 0.5) * (1.907 - 0.217 * v) + pi * i / 2, v)

    cloth(panel, 34, 23, back, lambda t, v: px(221 + 18 * t, 329 + 61 * v))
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
b.bone = "Apron"


def clothfront(t, v):
    return apron((t - 0.5) * (1.154 - 0.212 * v), v * 0.868) - Y * (
        0.036 + 0.016 * cos(t * 31 + v)
    )


cloth(clothfront, 37, 17, front, lambda t, v: px(341 + 56 * t, 267 + 121 * v))
for i in (0, 1):
    tube(lambda t: clothfront(i, t), 0.0049, hemp, 24)
    tube(lambda t: clothfront(t, 0.924 + 0.026 * i), 0.0021, worn, 37)
for i in range(48):
    tube(
        lambda t: clothfront(i / 48, 1)
        + V((0.004 * sin(i + t * 6), 0.003 * t, -0.042 * t * sin(3 * i) ** 2)),
        0.002,
        hemp,
        6,
    )
b.bone = "Root"


def belt(t, v):
    a = t * tau
    return V(
        (
            (0.247 + 0.019 * v) * sin(a),
            -(0.221 + 0.042 * v) * cos(a),
            1.194 - 0.117 * v + 0.013 * sin(2 * a + 2 * v),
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
            0.126 + 0.117 * sin(a) + 0.032 * v,
            0.197 + 0.057 * v - 0.069 * cos(a),
            1.117 - 0.207 * v + 0.009 * sin(4 * a + v),
        )
    )


cloth(bag, 34, 14, back, lambda t, v: px(324 + 48 * t, 263 + 33 * v))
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


cloth(flap, 22, 7, back, lambda t, v: px(324 + 39 * t, 251 + 15 * v))
tube(lambda t: flap(t, 1), 0.0049, worn, 24)
for t in (0.32, 0.68):
    tube(lambda v: flap(t, v) + Y * 0.002, 0.011, strap, 12)
    sphere(flap(t, 0.814) + Y * 0.01, (0.011,) * 3, brass, 10)
b.bone = "Rope"
coil = V((-0.137, 0.224, 1.094))
loop(coil, X * 0.034, Z * 0.046, 0.007, brass)
for i in range(7):

    def cord(t):
        a = t * tau
        return coil + V(
            (
                0.052 * sin(a) * (1.6 - 0.849 * cos(a)) - 0.042 * t + 0.005 * i,
                0.017 + 0.011 * i + 0.017 * sin(a * 2),
                (0.124 + 0.009 * i) * (cos(a) - 1) - 0.031,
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
# Shaggy mantle, ringlets in overlapping rows. Leave a cutout for the scarf.
b.bone = "Spine"


def shoulder(a, v):
    return V(
        (
            (0.128 + 0.253 * v) * sin(a),
            (0.109 + 0.154 * v) * cos(a),
            1.568 - 0.169 * v**1.67 + 0.016 * cos(13 * a + v * 4) - 0.034 * cos(a) ** 2,
        )
    )


cloth(
    lambda t, v: shoulder((t - 0.5) * 5.56, v),
    97,
    16,
    back,
    lambda t, v: px(253 + 138 * t, 109 + 29 * v),
)
wools = [
    material("Shearling" + str(i), rgb)
    for i, rgb in enumerate(
        [
            (0.117, 0.084, 0.059),
            (0.169, 0.139, 0.116),
            (0.214, 0.174, 0.141),
            (0.259, 0.218, 0.179),
        ]
    )
]
for j in range(5):
    for i in range(44 + 6 * j):
        a = (rng.random() + i) / (44 + 6 * j) * 5.54 - 2.77
        length = 0.101 + 0.074 * rng.random()
        radius = 0.014 + 0.018 * rng.random()
        u = V((cos(a), -sin(a), 0))
        d = V((sin(a), cos(a), 0))
        phase = 26 * rng.random()

        def lockfur(t):
            return (
                shoulder(a, 0.133 + 0.162 * j + length * 1.384 * t)
                + d * (0.027 * sin(pi * t) + 0.014)
                + Z * (0.026 * sin(pi * t) + 0.008 - 0.043 * t * t)
                + 0.009 * (u * cos(14 * t + phase) + d * sin(11 * t + phase))
            )

        tube(lockfur, lambda t: radius * (1 - 0.981 * t), rng.choice(wools), 7)
        tube(
            lambda t: lockfur(t) + u * (0.013 + 0.006 * sin(9 * t + phase)) + d * 0.016,
            0.0026,
            rng.choice(wools),
            13,
        )


def muff(t, v):
    a = t * tau
    r = 0.132 + 0.079 * v + 0.01 * sin(5 * a + v * 7) + 0.013 * cos(12 * v + 2 * a)
    return V(
        (
            r * sin(a),
            -0.037 - r * cos(a),
            1.588 - 0.126 * v - 0.023 * cos(a) + 0.013 * sin(2 * a + v * 6),
        )
    )


cloth(muff, 64, 24, front, lambda t, v: px(339 + 8 * sin(t * tau + v), 88 + 15 * v))
b.grid("Inside", lambda t, v: muff(t, 0).lerp(V((0, 0, 1.574)), v), 64, 5, night)
b.bone = "Scarf"
for j in (0, 1):

    def tail(t, v):
        return V(
            (
                0.018 + 0.109 * t + 0.051 * j + 0.047 * v,
                -0.241 - 0.036 * v + 0.021 * sin(9 * t + v) + j * 0.024,
                1.498 - (0.297 - 0.032 * j + 0.022 * sin(4 * t)) * v,
            )
        )

    cloth(tail, 17, 19, front, lambda t, v: px(367 + 17 * t, 131 + 51 * v))
    for k in range(20):
        tube(
            lambda t: tail(k / 20, 1)
            + V((0.004 * t, 0.009 * sin(5 * t), -0.032 * t * sin(k) ** 2)),
            0.002,
            worn,
            7,
        )
# Wadding, gaiter wraps and oiled leather gauntlets.
for side in (-1, 1):
    s = "." + str(side)
    a, e, w, c = arms[side]
    b.bone = "Spine"
    cloth(
        lambda t, v: a
        + V(
            (
                0.102 * sin(pi * v) * sin(t * tau),
                0.101 * sin(pi * v) * cos(t * tau),
                0.089 * cos(pi * v),
            )
        ),
        19,
        10,
        front,
        lambda t, v: px(238 + 12 * sin(t * tau), 129 + 26 * v),
    )
    b.bone = "Arm" + s
    along = (e - a).normalized()
    cross = along.cross(Y).normalized()
    depth = along.cross(cross)

    def sleeve(t, v):
        u = t * tau
        r = (
            0.103
            + 0.016 * sin(pi * v)
            + 0.007 * sin(8 * u + v * 3)
            + 0.007 * cos(21 * v + 2 * sin(4 * u))
        )
        return a.lerp(e, -0.084 + 1.019 * v) + r * (cross * sin(u) + depth * cos(u))

    cloth(
        sleeve,
        37,
        23,
        front,
        lambda t, v: px(236 + 11 * sin(t * tau + 2 * v), 143 + 61 * v),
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
        u = t * tau
        r = (
            0.093
            - 0.041 * v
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
        lambda t, v: px(
            237 + 13 * v + 12 * sin(t * tau + 0.58 * v),
            208 + 43 * v + 1 * sin(t * tau + 0.58 * v),
        ),
    )
    for j in range(3):
        tube(
            lambda t: forearm(t, 0.09 * j + 0.029 * sin(t * tau * 4 + j)),
            0.0147,
            linen if j != 1 else hemp,
            27,
        )
    loop(w, depth * 0.054, cross * 0.056, 0.0056, worn, 27)
    b.bone = "Hand" + s
    sphere(w, (0.052, 0.055, 0.049), night, 14)
    for j in range(3):
        loop(
            w + along * (0.003 - 0.008 * j),
            depth * 0.058,
            cross * 0.056,
            0.0051,
            knot if j != 1 else brass,
            24,
        )
    rows = digits[side]
    palm = w.lerp(rows[2][0], 0.606)
    sphere(palm, (0.067, 0.051, 0.044), night, 17)
    for j, path in enumerate(rows):
        knuckle = path[0]
        b.bone = "Hand" + s
        tube(lambda t: w.lerp(knuckle, t), 0.021 if j else 0.023, night, 9)
        if j:
            tube(
                lambda t: w.lerp(knuckle, t)
                + X * side * 0.012
                + Z * 0.011 * sin(pi * t),
                0.002,
                knot,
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

        radius = 0.0159 - 0.0007 * j
        tube(
            finger,
            lambda t: radius * (1 - 0.217 * t + 0.057 * cos(6 * pi * t)),
            night,
            16,
        )
        sphere(knuckle, (radius * 1.027,) * 3, night, 9)
        sphere(path[-1], (radius * 0.826,) * 3, night, 9)
        if j:
            tube(lambda t: finger(0.114 + 0.601 * t) - Y * 0.012, 0.0024, knot, 10)
# Iron ice tongs and sawn river ice. Offset the two shanks on
# opposite faces of the pin so each casting clears the other.
steel = material("Salt pitting", (0.197, 0.158, 0.127))
steel.metallic = 0.783
milk = material("Snow rind", (0.548, 0.664, 0.697))
deep = material("Blue fracture", (0.152, 0.241, 0.297))
glass = material("Clear bands", (0.339, 0.481, 0.539))
for side in (-1, 1):
    s = "." + str(side)
    b.bone = tongs[side]
    g = grips[side]
    tube(lambda t: g + X * (0.204 * t - 0.102), 0.0221, wood, 22)
    for i in range(11):
        loop(g + X * (0.013 * i - 0.065), Y * 0.021, Z * 0.021, 0.0024, worn, 15)
    pin = g - 0.412 * Z
    tube(lambda t: pin + Y * (t - 0.5) * 0.141, 0.026, steel, 11)
    for j in (-1, 1):
        p = g + X * 0.094 * j
        q = g + X * 0.103 * j - Z * 0.143
        tube(lambda t: p.lerp(q, t), 0.019, wood, 12)
        sphere(p, (0.021,) * 3, wood, 10)
        sphere(pin + Y * 0.071 * j, (0.015, 0.007, 0.015), iron, 10)
        p = q + Z * 0.013

        def ferrule(t, v):
            k = t * tau
            return p + V((0.032 * sin(k), 0.037 * cos(k), 0.079 - 0.128 * v))

        cloth(
            ferrule, 9, 6, front, lambda t, v: px(304 + 9 * sin(t * tau), 332 + 21 * v)
        )
        for k in (0, 1):
            b.grid(
                "End grain",
                lambda t, v: ferrule(t, k).lerp(ferrule(t + 0.5, k), v * 0.5),
                9,
                3,
                wood,
            )
            for h in (-1, 1):
                sphere(
                    p + Z * (0.057 - 0.089 * k) + Y * 0.036 * h, (0.009,) * 3, iron, 8
                )
        b.bone = "Bow" + s + "." + str(j)

        def bow(t):
            if t < 0.5:
                u = t * 2
                return arc(p + Z * 0.03, p - Z * 0.204, pin, u) + Y * j * 0.018
            if t < 0.825:
                u = (t - 0.5) / 0.325
                return (
                    arc(
                        pin,
                        pin - X * 0.206 * j - Z * 0.125,
                        pin - X * 0.149 * j - Z * 0.269,
                        u,
                    )
                    + Y * j * 0.018
                )
            u = (t - 0.825) / 0.175
            return (
                arc(
                    pin - X * 0.149 * j - Z * 0.269,
                    pin - X * 0.135 * j - Z * 0.341,
                    pin - X * 0.084 * j - Z * 0.327,
                    u,
                )
                + Y * j * 0.018
            )

        tube(bow, lambda t: 0.0183 * (1 - 0.797 * ease((t - 0.887) / 0.113)), iron, 37)
        tube(lambda t: bow(t) + Y * 0.016 * j, 0.0037, steel, 33)
        b.bone = tongs[side]
    b.bone = "Block" + s
    # Sharp hewn corners. Thin striations follow the freezing line.
    core = g - Z * 0.624
    corners = [
        (-0.096, -0.107),
        (0.086, -0.107),
        (0.123, -0.077),
        (0.123, 0.071),
        (0.093, 0.109),
        (-0.089, 0.109),
        (-0.122, 0.074),
        (-0.122, -0.086),
    ]

    def ice(t, v):
        i = int(t * 8 % 8)
        p = V((*corners[i], 0)).lerp(V((*corners[(i + 1) % 8], 0)), t * 8 % 1)
        return (
            core
            + p * (0.914 + 0.103 * sin(v * pi) + 0.042 * cos(17 * t + 12 * v))
            + Z * (0.152 - 0.309 * v + 0.008 * cos(t * tau * 3 + v * 4))
        )

    for i in range(8):
        cloth(
            lambda t, v: ice((t + i) / 8, v),
            3,
            7,
            front,
            lambda t, v: px(503 + 62 * t + 9 * sin(i * 4), 116 + 19 * sin(t) + 45 * v),
        )
    for i in (0, 1):
        b.grid(
            "Glaze",
            lambda t, v: ice(t, i).lerp(core + Z * (0.13 - 0.295 * i), v),
            24,
            2,
            glass,
        )
        tube(lambda t: ice(t, i), 0.0038, milk, 29)
    for j in range(8):
        tube(lambda t: ice(j / 8, t), 0.0027, glass, 9)
        for i in range(5):
            f = 0.064 + 0.836 * rng.random()
            tube(
                lambda t: ice(
                    (j + 0.731 * t + 0.09) / 8, f + 0.048 * t + 0.017 * sin(14 * t + j)
                ),
                lambda t: 0.0022 * sin(pi * t),
                milk if i % 2 else deep,
                10,
            )
    for i in range(28):
        sphere(ice(rng.random(), rng.random()), (0.003, 0.003, 0.004), milk, 6)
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
counts = dict(Idle=119, Move=48, Attack=84, Hit=24, Victory=103, Yield=65)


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
    # A porter braces before setting the load in motion. Arrest
    # its upward swing by pulling the elbow down, then let it settle.
    breath = sin(p) * (name == "Idle")
    feel = beat("Idle", 0.034, 0.216, 0.273, 0.581)
    glance = beat("Idle", 0.415, 0.652, 0.772, 0.941)
    dip = beat("Attack", 0.018, 0.148, 0.183, 0.321)
    wind = beat("Attack", 0.084, 0.279, 0.29, 0.445)
    hit = beat("Attack", 0.291, 44 / 84, 44 / 84, 0.783)
    arrest = beat("Attack", 0.525, 0.658, 0.687, 0.903)
    settle = beat("Attack", 0.681, 0.801, 0.834, 0.984)
    flinch = beat("Hit", 0, 0.187, 0.213, 0.496)
    stagger = beat("Hit", 0.179, 0.521, 0.557, 0.981)
    check = beat("Victory", 0.014, 0.208, 0.234, 0.456)
    hoist = beat("Victory", 0.177, 0.376, 0.67, 0.914)
    weigh = beat("Victory", 0.336, 0.481, 0.629, 0.722)
    laugh = beat("Victory", 0.517, 0.734, 0.763, 0.947)
    rest = beat("Yield", 0.017, 0.371)
    bow = beat("Yield", 0.298, 0.943)
    shift = V(
        (
            0.041 * pace
            + 0.057 * feel
            - 0.026 * glance
            + 0.072 * dip
            - 0.046 * wind
            - 0.054 * hit
            + 0.078 * arrest
            + 0.033 * settle
            + 0.068 * flinch
            - 0.031 * stagger
            - 0.047 * check
            + 0.047 * hoist
            - 0.069 * weigh
            + 0.051 * laugh
            - 0.059 * rest
            + 0.062 * bow,
            0.017 * breath
            - 0.026 * feel
            + 0.018 * glance
            + 0.044 * dip
            + 0.069 * wind
            - 0.158 * hit
            - 0.073 * arrest
            + 0.052 * settle
            + 0.139 * flinch
            - 0.081 * stagger
            + 0.051 * check
            - 0.04 * hoist
            + 0.026 * weigh
            - 0.016 * laugh
            - 0.097 * rest
            - 0.071 * bow,
            -0.031 * pace**2
            + 0.008 * breath
            - 0.012 * feel
            - 0.018 * glance
            - 0.093 * dip
            - 0.021 * wind
            - 0.083 * hit
            - 0.057 * arrest
            - 0.031 * settle
            - 0.072 * flinch
            - 0.112 * stagger
            - 0.06 * check
            + 0.012 * hoist
            - 0.027 * weigh
            - 0.018 * laugh
            - 0.085 * rest
            - 0.127 * bow,
        )
    )
    yaw = (
        0.136 * pace
        + 0.118 * feel
        - 0.128 * glance
        + 0.083 * dip
        + 0.407 * wind
        - 0.21 * hit
        - 0.279 * arrest
        + 0.13 * settle
        - 0.348 * flinch
        + 0.246 * stagger
        - 0.136 * check
        + 0.133 * hoist
        - 0.226 * weigh
        + 0.231 * laugh
        + 0.208 * rest
        - 0.194 * bow
    )
    tilt = (
        0.046 * pace**2
        - 0.03 * breath
        + 0.079 * feel
        - 0.063 * glance
        + 0.162 * dip
        - 0.126 * wind
        + 0.253 * hit
        + 0.075 * arrest
        + 0.087 * settle
        - 0.234 * flinch
        + 0.304 * stagger
        + 0.145 * check
        - 0.115 * hoist
        + 0.079 * weigh
        - 0.114 * laugh
        + 0.155 * rest
        + 0.367 * bow
    )
    roll = (
        0.072 * pace
        + 0.116 * feel
        - 0.068 * glance
        + 0.104 * dip
        - 0.162 * wind
        + 0.143 * hit
        - 0.083 * arrest
        + 0.047 * settle
        + 0.205 * flinch
        - 0.146 * stagger
        - 0.109 * check
        + 0.092 * hoist
        - 0.171 * weigh
        + 0.115 * laugh
        - 0.134 * rest
        + 0.163 * bow
    )
    spine = Q(Z, yaw) @ Q(X, tilt) @ Q(Y, roll)
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.67 * yaw
            + 0.281 * feel
            - 0.414 * glance
            - 0.14 * dip
            - 0.269 * wind
            + 0.068 * hit
            - 0.125 * arrest
            - 0.251 * settle
            + 0.391 * flinch
            + 0.126 * stagger
            - 0.376 * check
            + 0.253 * hoist
            - 0.537 * weigh
            + 0.163 * laugh
            - 0.339 * rest
            + 0.289 * bow,
        )
        @ Q(
            X,
            -0.052 * pace
            + 0.043 * breath
            + 0.293 * feel
            - 0.144 * glance
            + 0.162 * dip
            - 0.101 * wind
            - 0.197 * hit
            + 0.073 * arrest
            + 0.232 * settle
            - 0.202 * flinch
            + 0.219 * stagger
            + 0.263 * check
            - 0.159 * hoist
            + 0.328 * weigh
            - 0.296 * laugh
            + 0.204 * rest
            + 0.261 * bow,
        )
        @ Q(Y, -0.618 * roll),
    )
    sway = (
        0.171 * pace
        - 0.026 * breath
        + 0.113 * feel
        - 0.072 * glance
        + 0.156 * dip
        - 0.23 * wind
        + 0.197 * hit
        - 0.216 * arrest
        + 0.098 * settle
        - 0.258 * flinch
        + 0.198 * stagger
        + 0.157 * check
        - 0.115 * hoist
        + 0.205 * weigh
        - 0.154 * laugh
        - 0.129 * rest
        + 0.134 * bow
    )
    key(
        "Scarf",
        Q(Y, sway)
        @ Q(
            X,
            -0.083 * abs(pace)
            - 0.122 * wind
            - 0.161 * hit
            - 0.237 * arrest
            - 0.169 * flinch
            - 0.157 * stagger
            - 0.139 * hoist
            - 0.136 * rest
            - 0.238 * bow,
        ),
    )
    key("Bag", Q(Y, -0.517 * sway) @ Q(X, 0.579 * abs(sway)))
    key("Rope", Q(Y, -1.054 * sway) @ Q(X, 0.887 * abs(sway)))
    key(
        "Apron",
        Q(Y, 0.365 * sway)
        @ Q(
            X,
            -0.183 * abs(pace)
            - 0.084 * feel
            - 0.14 * dip
            - 0.176 * hit
            - 0.139 * arrest
            - 0.147 * flinch
            - 0.249 * stagger
            - 0.116 * check
            - 0.131 * hoist
            - 0.191 * rest
            - 0.273 * bow,
        ),
    )
    for side in (-1, 1):
        s = "." + str(side)
        a, k, h = legs[s]
        step = beat("Attack", 0.265, 0.451, 0.594, 0.836) if side < 0 else 0
        target = (
            h
            + Y * (0.159 * side * walk * cos(p) - 0.291 * step)
            + Z * (0.091 * max(0, side * pace) ** 2 + 0.339 * step * (1 - step))
        )
        upper, lower, ext = solve(a, k, h, target - a - shift)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted())
        key(
            "Hem" + s,
            Q(
                X,
                0.173 * side * cos(p) * walk
                - 0.293 * step
                - 0.125 * dip
                - 0.076 * wind
                - 0.125 * hit
                - 0.11 * arrest
                - 0.083 * flinch
                - 0.161 * stagger
                - 0.086 * check
                - 0.057 * hoist
                - 0.176 * rest
                - 0.119 * bow,
            )
            @ Q(
                Y,
                -side
                * (
                    0.086 * abs(pace)
                    + 0.094 * dip
                    + 0.121 * hit
                    + 0.073 * flinch
                    + 0.064 * stagger
                    + 0.097 * rest
                    + 0.148 * bow
                ),
            ),
        )
        a, e, w, c = arms[side]
        g = grips[side]
        lead = side > 0
        displacement = V(
            (
                side
                * (
                    0.03 * abs(pace)
                    + 0.045 * feel
                    + 0.027 * glance
                    + 0.069 * dip
                    + 0.046 * wind
                    + 0.074 * hit
                    + 0.105 * arrest
                    + 0.043 * settle
                    + 0.126 * flinch
                    + 0.055 * stagger
                    + 0.04 * check
                    + 0.091 * hoist
                    + 0.03 * laugh
                    + 0.051 * rest
                    + 0.039 * bow
                ),
                -0.148 * side * walk * cos(p)
                - 0.086 * side * feel
                - 0.058 * glance
                - 0.064 * dip
                + 0.283 * side * wind
                + 0.197 * hit
                - 0.121 * arrest
                + 0.091 * settle
                - 0.181 * flinch
                - 0.027 * stagger
                + 0.064 * side * check
                - 0.288 * hoist
                + 0.127 * side * weigh
                + 0.086 * laugh
                - 0.094 * rest
                + 0.209 * bow,
                0.044 * abs(pace)
                + 0.013 * breath
                + 0.061 * side * feel
                + 0.042 * glance
                + 0.053 * dip
                + (0.196 if lead else 0.091) * wind
                + 0.171 * hit
                + 0.212 * arrest
                + 0.094 * settle
                + 0.143 * flinch
                + 0.081 * stagger
                + 0.059 * check
                + 0.349 * hoist
                - 0.115 * side * weigh
                + 0.079 * laugh
                + 0.062 * rest
                + 0.143 * bow,
            )
        )
        world = hip + shift + spine @ (g + displacement - hip)
        rot = (
            Q(Z, 0.418 * yaw)
            @ Q(
                Y,
                -side
                * (
                    0.044 * abs(pace)
                    + 0.039 * feel
                    + 0.052 * glance
                    + 0.064 * dip
                    + 0.151 * wind
                    + 0.036 * hit
                    + 0.196 * arrest
                    + 0.074 * settle
                    + 0.269 * flinch
                    + 0.074 * stagger
                    + 0.116 * hoist
                    + 0.067 * rest
                ),
            )
            @ Q(
                X,
                -0.126 * side * pace
                - 0.026 * breath
                + 0.053 * feel
                - 0.036 * glance
                + 0.115 * dip
                + 0.352 * side * wind
                + 0.137 * hit
                - 0.332 * arrest
                + 0.163 * settle
                - 0.274 * flinch
                + 0.239 * stagger
                - 0.151 * check
                - 0.264 * hoist
                + 0.176 * side * weigh
                - 0.083 * laugh
                - 0.102 * rest
                + 0.073 * bow,
            )
        )
        if lead and hit:
            lock = Q(Z, -0.337) @ Q(X, -1.332)
            world = world.lerp(V((0, -1.39, 0.83)) - lock @ (-0.789 * Z), hit)
            rot = rot.slerp(lock, hit)
        if lead:
            world.x += 0.145 * beat("Attack", 0.217, 0.346, 0.384, 0.487)
        z = (rot @ Z).z
        world.z = max(world.z, 0.789 * z + 0.192 * sqrt(max(0, 1 - z * z)) + 0.028)
        orient = spine.inverted() @ rot
        d = hip + spine.inverted() @ (world - hip - shift) + orient @ (w - g) - a
        d = d.normalized() * min((e - a).length + (w - e).length - 0.003, d.length)
        upper, lower, ext = solve(a, e, w, d)
        key("Arm" + s, upper, ext)
        key("Forearm" + s, upper.inverted() @ lower)
        key("Hand" + s, lower.inverted() @ orient)
        for i, n in enumerate(names):
            key(n + s, Q(X, -sway * (0.063 + 0.019 * i)))
        key(tongs[side])
        for j in (-1, 1):
            key("Bow" + s + "." + str(j), Q(Y, j * 0.047 * sway))
        key("Block" + s, Q(X, 0.087 * side * sway))


bake(rig, tuple(counts.values()), pose)
