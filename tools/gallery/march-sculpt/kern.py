"""Ola Kern, salt shoe cutter. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
import bmesh
from pathlib import Path
from math import sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/ola_kern"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Ola Kern" and len(body.data.vertices) == 36253
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj != body:
        bpy.data.objects.remove(obj, do_unlink=True)


def ease(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)


hip = V((0, 0.006, 1.02))
face = V((0.009, -0.024, 1.71))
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
    ankle = V((side * 0.188, side * 0.091, 0.144))
    start = hip + X * 0.109 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.121
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)


arms = {}
names = ["Thumb", "Index", "Middle", "Ring", "Little"]
digits = {}
grip = V((-0.199, -0.319, 1.178))
block = V((0.237, -0.319, 1.177))
for side in (-1, 1):
    s = "." + str(side)
    a = V((0.213 * side, 0.011 * side, 1.489 - 0.013 * side))
    e = V((0.341 * side, -0.032, 1.213 + 0.027 * side))
    rows = []
    if side < 0:
        w = grip + V((-0.095, 0.041, 0.046))
        # Four measured knuckles around the sandal scraper handle.
        measured = json.loads((source / "hand-landmarks.json").read_text())[str(side)]
        rows.append(
            [
                grip + V(o)
                for o in [
                    (-0.033, 0.024, 0.025),
                    (0.005, 0.036, 0.024),
                    (0.036, 0.032, 0.008),
                    (0.051, 0.018, -0.013),
                ]
            ]
        )
        for j in range(4):
            x = (measured[5 + j * 4][0] * 627 - 313.58) * 0.00329
            path = []
            for i, ang in enumerate([0.511, 1.632, 2.739, 3.721]):
                p = ang - 0.091 * j
                path.append(
                    grip
                    + V(
                        (
                            x - 0.004 * i,
                            -(0.037 - 0.001 * j) * sin(p),
                            (0.036 - 0.001 * j) * cos(p),
                        )
                    )
                )
            rows.append(path)
    else:
        w = block + V((0.074, 0.069, -0.061))
        rows.append(
            [
                block + V(o)
                for o in [
                    (0.079, 0.044, 0.001),
                    (0.079, 0.019, 0.032),
                    (0.047, 0.004, 0.045),
                    (0.004, -0.011, 0.039),
                ]
            ]
        )
        for j in range(4):
            rows.append(
                [
                    block
                    + V((x, -0.047 + 0.026 * j + 0.007 * i, z + 0.008 * (j - 1.5)))
                    for i, (x, z) in enumerate(
                        [
                            (0.021, -0.053),
                            (-0.036, -0.05),
                            (-0.084, -0.029),
                            (-0.092, 0.001),
                        ]
                    )
                ]
            )
    c = rows[2][0]
    digits[side] = rows
    arms[side] = a, e, w, c
    joint("Arm" + s, a, e, "Spine")
    joint("Forearm" + s, e, w, "Arm" + s)
    joint("Hand" + s, w, c, "Forearm" + s)
    for label, row in zip(names, rows):
        joint(label + s, row[0], row[-1], "Hand" + s)
    joint(
        "Apron" + s, hip + X * 0.093 * side, hip + X * 0.17 * side - Z * 0.511, "Root"
    )
joint("Implement", grip, grip + X * 0.132, "Hand.-1")
joint("New sole", block, block - Y * 0.208, "Hand.1")
joint(
    "Hat tie",
    face + V((0.146, -0.129, 0.074)),
    face + V((0.158, -0.145, -0.137)),
    "Head",
)
joint("Knot", hip + V((0, 0.169, 0.12)), hip + V((-0.07, 0.219, -0.293)), "Root")
for i in range(12):
    joint(f"Salt.{i}", hip, hip + Z * 0.064, "Root")
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(719)
front = paint("Waste", folder / "march-concepts/ola_kern.webp")
back = paint("Shed", folder / "march-back-paintings/ola_kern-rear.webp")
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
flesh = material("Windburn", (0.136, 0.056, 0.029))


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
    n = max(3, round((0.478 if hair else 0.677) * n))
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
    d = (v - mid) * 2.38
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x *= 1.017 - 0.074 * ease((-z - 0.038) / 0.041)
    z *= 1.095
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
eye_sculpt = b.eyes


def windward(mesh, **options):
    corners = [33, 133, 362, 263]
    for i in corners:
        mesh.vertices[i].co.y -= 0.00466
    eye_sculpt(mesh, **options)
    for i in corners:
        mesh.vertices[i].co.y += 0.00466


b.eyes = windward
with tempfile.TemporaryDirectory() as tmp:
    coords = Path(tmp) / "palaster.json"
    coords.write_text(json.dumps(fitted))
    loc, right, forward, up, points, skin = fit_face(
        folder,
        "ola_kern",
        rig,
        b,
        front,
        face,
        0.182,
        -0.041,
        1,
        False,
        0.486,
        0.00431,
        landmarks=coords,
    )
for name, rgb, rough in [
    ("Warm sclera", (0.154, 0.104, 0.084), 0.72),
    ("Hazel", (0.015, 0.008, 0.004), 0.47),
    ("Lid rose", (0.167, 0.082, 0.059), 0.804),
    ("Shadowed sienna", (0.156, 0.073, 0.044), 0.879),
]:
    mat = bpy.data.materials[name]
    mat.diffuse_color = (*rgb, 1)
    mat.roughness = rough
portrait_mesh = bpy.data.objects["Measured portrait"].data
for l in portrait_mesh.loops:
    u, v, d = lm[
        mirror[l.vertex_index] if fitted[l.vertex_index][0] > 0.5 else l.vertex_index
    ]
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
    x = 0.089 * sin(a) * (1 - 0.078 * max(0, -cos(a)))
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
rc = np.array([lm[mirror[i] if fitted[i][0] > 0.5 else i][:2] for i in rim + [rim[0]]])
u, y = [np.interp(t * 36, np.arange(37), col) * 627 for col in rc.T]


# The source portrait already has a cast shadow under the brim.
# Lift the painted midtones before the woven hat casts its own shadow.
def under_brim(rgb):
    return rgb * (1 + 0.736 * np.exp(-2.4 * rgb))


lit = front.copy()
lit.name = "Salt light"
albedo = bpy.data.images.new("Ola complexion", 627, 627, alpha=False)
rgba0 = np.ones((627, 627, 4), dtype=np.float32)
sx, sy = np.meshgrid(np.arange(627), np.arange(626, -1, -1))
col = plate(front)(np.minimum(625.99, sx), np.minimum(625.99, sy))
rgba0[:, :, :3] = np.clip(1.055 * under_brim(col) ** (1 / 2.4) - 0.055, 0, 1)
albedo.pixels.foreach_set(rgba0.ravel())
albedo.update()
albedo.pack()
next(n for n in lit.node_tree.nodes if n.type == "TEX_IMAGE").image = albedo
portrait_mesh.materials[0] = lit
edge = under_brim(plate(front)(u, y))
# Wrap a strip across the temple. Sample the upper cheek in a radial
# fan and scatter fine mottling under the parietal ridge.
r = smoothstep((v - 0.321) / 0.679)
x = 347 - 8 * np.sin(a) * np.cos(r * pi / 2) + 4 * np.sin(5 * v + a) * np.sin(v * pi)
z = 93 - 5 * np.cos(a) * np.cos(r * pi / 2) + 2 * np.sin(10 * a + 7 * v) * (1 - r)
rear = plate(front)(x, z)
# Retain the muted shading of the cheeks, without carrying
# highlights in the portrait into long stripes across the crown.
rng0 = np.random.default_rng(229)
noise = rng0.normal(1, 0.065, (height, width, 1))
tone = 0.53 + 0.45 * np.cos(a) * np.cos(r * pi * 0.5) + 0.14 * r
reddening = 0.025 * np.sin(19 * t + 7 * v) * np.cos(a * 3 - 31 * v)
side = np.array([0.109, 0.046, 0.023]) * (
    0.85 + 0.28 * tone[..., None] + reddening[..., None]
)
# Diffuse the extreme highlights into the scalp over the first
# centimetre while matching the colour of the cut edge exactly.
soft = edge.copy()
for _ in range(4):
    soft = 0.15 * np.roll(soft, 5, 1) + 0.7 * soft + 0.15 * np.roll(soft, -5, 1)
edge = edge + (soft - edge) * smoothstep(v / 0.061)[..., None]
blend = smoothstep(v / 0.163)[..., None]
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
rose = material("Chapped lip", (0.157, 0.064, 0.042))
for side in (-1, 1):
    p = loc(0.086 * side, -0.003, -0.016)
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
            + forward * 0.0043
            - up * (0.004 + 0.002 * t - 0.003 * sin(t * pi))
        )

    tube(brow, lambda t: 0.0004 + 0.0035 * sin(2.92 * t), umber, 21)
    for j in range(16):
        p = brow(0.043 + j * 0.056)
        tube(
            lambda t: p
            + up * 0.004 * (t - 0.39)
            + right * side * 0.005 * t
            + forward * 0.002,
            0.00071,
            grey,
            5,
        )
    # Fine creases run out from the brow, under the lid, and down
    # around the corner of his tightly shut mouth.
    for row in (
        ([33, 130, 226], [48, 205, 61])
        if side < 0
        else ([263, 359, 446], [278, 425, 291])
    ):
        p, q, r = [points[i] for i in row]
        tube(
            lambda t: p.lerp(q, t).lerp(q.lerp(r, t), t) + forward * 0.001,
            lambda t: 0.00079 * sin(pi * t),
            rose,
            15,
        )
    p = points[61 if side < 0 else 291]
    tube(
        lambda t: p - up * 0.019 * t + right * 0.008 * side * t - forward * 0.006 * t,
        0.0012,
        rose,
        8,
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
    d = 0.182 * f
    upper = ease((v - 0.764) / 0.236)
    ridges = (
        0.009
        * sin(pi * v) ** 2
        * (max(0, cos(abs((a + pi) % tau - pi) - (0.173 + 1.466 * v)))) ** 27
    )
    r = 0.057 + 0.064 * (1 - v) ** 2 + 0.009 * f - 0.031 * upper + ridges
    front = (r + 0.005) * cos(a)
    return V(
        (
            0.009 * f + r * sin(a) * cos(d) + front * sin(d),
            -0.023 * f + r * sin(a) * sin(d) - front * cos(d) + 0.014 * (1 - v),
            1.445 + 0.278 * v,
        )
    )


cloth(neck, 60, 31, front, lambda t, v: px(305 + 6 * cos(t * tau + v), 144 - 28 * v))
# Sunburnt beard and a tangle of grey curls flattened under straw.
b.bone = "Head"
fibres = [
    material(f"Smoked oak {i}", c)
    for i, c in enumerate(
        [
            (0.013, 0.007, 0.005),
            (0.021, 0.012, 0.009),
            (0.042, 0.026, 0.018),
            (0.087, 0.064, 0.051),
            (0.178, 0.146, 0.118),
            (0.292, 0.267, 0.234),
        ]
    )
]


def arc(a, h, c, t):
    return a.lerp(h, t).lerp(h.lerp(c, t), t)


def locks(fn, rad, tone, n):
    tube(fn, lambda t: rad * (1 - 0.83 * t), fibres[tone], n)
    offset = V((rng.uniform(-0.004, 0.004), -0.003, 0.001))
    tube(
        lambda t: fn(t) + offset + right * 0.002 * sin(17 * t),
        lambda t: rad * 0.23 * (1 - t),
        fibres[(tone + 2) % 5],
        n,
    )


def haircap(t, v):
    a = t * tau
    q = v * (1.695 - 0.788 * cos(a) + 0.057 * cos(5 * a))
    return loc(
        0.101 * sin(a) * sin(q), 0.099 * cos(a) * sin(q) - 0.018, 0.011 + 0.114 * cos(q)
    )


b.grid("Hairline", haircap, 42, 17, fibres[1])
for i in range(86):
    a = tau * i / 86
    p = haircap(i / 86, 0.543)
    d = right * sin(a) + forward * cos(a)
    tangent = right * cos(a) - forward * sin(a)
    q = p + d * 0.047
    r = (
        haircap(i / 86, 1)
        + d * (0.015 + 0.019 * abs(sin(i * 1.03)))
        - up
        * (
            0.008
            + 0.046 * abs(sin(i * 7.03)) * ease((abs(a - pi) - pi + 0.78) / -1)
            + 0.025 * (1 - cos(a))
        )
    )

    def curl(t):
        return arc(p, q, r, t) + (0.004 + 0.008 * t) * (
            tangent * sin(19 * t + i * 7.4) + d * cos(19 * t + i * 7.4)
        )

    locks(curl, 0.0119, rng.choice((0, 1, 1, 2, 2, 3)), 27)
for side in (-1, 1):
    for i in range(19):
        a = i / 18
        p = loc(side * (0.017 + 0.073 * a), 0.078 - 0.029 * a, 0.091)
        r = loc(
            side * (0.014 + 0.072 * a),
            0.094 - 0.027 * a,
            0.057 - 0.019 * a + 0.013 * sin(i * 7),
        )
        locks(
            lambda t: p.lerp(r, t)
            + right * 0.009 * sin(t * 10 + i)
            + forward * 0.008 * sin(t * 7 + i),
            0.0057,
            i % 4,
            21,
        )
    for i in range(18):
        a = i / 17
        p = (
            points[2]
            + forward * 0.002
            + right * side * (0.013 * a - 0.002)
            - up * 0.002 * cos(17 * a)
        )
        r = (
            points[61 if side < 0 else 291]
            + right * side * (0.006 + a * 0.011)
            - up * (0.019 * a + 0.006)
            + forward * 0.005
        )
        q = p.lerp(r, 0.42) + forward * (0.007 + 0.008 * a) + up * (0.006 - 0.011 * a)
        locks(
            lambda t: arc(p, q, r, t) + up * 0.0018 * sin(t * 9 + i * 0.55),
            0.0039,
            i % 4,
            19,
        )
    for i in range(49):
        u = i / 48
        p = loc(
            side * (0.004 + 0.078 * sin(pi * 0.5 * u)),
            0.082 - 0.065 * u**2,
            -0.054 + 0.043 * u,
        )
        r = p + V(
            (
                0.007 * side * sin(i),
                -0.003,
                -0.037 - 0.048 * (1 - u) + 0.011 * sin(5 * i),
            )
        )

        def whisker(t):
            return (
                p.lerp(r, t)
                + forward * 0.011 * sin(t * pi)
                + right * 0.004 * sin(19 * t + i * 7.4)
                + up * 0.003 * cos(17 * t)
            )

        tone = rng.choice((0, 1, 1, 2, 3, 3, 4, 5))
        locks(whisker, 0.0081, tone, 21)
for i in range(26):
    a = tau * i / 26
    p = loc(0.038 * sin(a), 0.067 + 0.014 * cos(a), -0.071)
    locks(
        lambda t: p
        + right * 0.003 * sin(t * 13 + i)
        - up * t * (0.065 + 0.004 * cos(4 * i))
        + forward * 0.012 * t,
        0.0094,
        i % 4,
        22,
    )
# Grow the central tuft forward from the lower lip, blending the
# chin into the longer grey curls around the jaw.
for i in range(57):
    f = (i - 28) / 28
    start = (
        points[17]
        + right * (0.021 * f)
        - up * (0.003 + 0.009 * f * f)
        - forward * 0.002
    )
    tip = loc(
        0.026 * f + 0.003 * sin(i), 0.089 + 0.006 * cos(5 * i), -0.104 + 0.013 * cos(i)
    )
    mid = (start + tip) * 0.5 + forward * (0.024 + 0.003 * sin(i))
    tube(
        lambda t: arc(start, mid, tip, t)
        + right * (0.0025 * sin(16 * t + i) * t)
        + up * 0.002 * sin(11 * t + i),
        lambda t: (0.00235 + 0.00066 * cos(i)) * (1 - 0.94 * t * t),
        fibres[(i * 7 % 13) % 5],
        17,
    )
# Broad woven brim shielding an upturned face, with a frayed edge
# and a doubled cord on one side of the crown.
straw = material("Straw", (0.285, 0.167, 0.088))
twist = material("Bleached straw", (0.43, 0.302, 0.178))
felt = material("Shade", (0.119, 0.06, 0.033))
# Alternate over and under around the crown, broken up with
# sun-bleached strands and a few dark fibres at the seam.
width, height = 768, 160
u, v = np.meshgrid(np.arange(width), np.arange(height))
w = 2 * pi * u / width
f = 2 * pi * v / height
weft = np.sin(114 * w + 1.2 * np.sin(7 * f))
warp = np.sin(18 * f + 0.528 * np.cos(9 * w))
basket = np.where(np.sin(57 * w) * np.cos(9 * f) > 0, weft, warp)
pixels = np.clip(
    0.903
    + 0.102 * weft
    + 0.153 * warp
    + 0.089 * basket
    + 0.178 * np.sin(3 * w + np.sin(f))
    + 0.091 * np.sin(7 * w + f)
    + rng0.normal(0, 0.102, w.shape),
    0.5,
    1.34,
)
raw = bpy.data.images.new("Crown weave", width, height, alpha=False)
rgba = np.ones((height, width, 4), dtype=np.float32)
rgba[:, :, :3] = pixels[..., None] * [0.504, 0.371, 0.259]
raw.pixels.foreach_set(rgba.ravel())
raw.update()
raw.pack()
weave = back.copy()
weave.name = "Plaited straw"
next(n for n in weave.node_tree.nodes if n.type == "TEX_IMAGE").image = raw


def brim(t, v):
    a = t * tau
    r = 0.092 + v * (
        0.327 + 0.008 * sin(7 * a) + 0.017 * cos(3 * a) + 0.004 * sin(34 * a)
    )
    z = (
        0.107
        + 0.011 * sin(4 * a) * v
        - 0.033 * v * v
        + 0.122 * cos(a) * v
        - 0.033 * sin(a) * v
        + 0.004 * cos(31 * a + v * 2) * v
    )
    # A thumb-worn upturn over the working eye. Keep the turned-down
    # back and the doubled cord tied at the original crown.
    flare = max(0, cos(a + 0.136))
    z += 0.055 * flare**2 * ease((v - 0.058) / 0.911) + 0.012 * v**4 * flare * sin(
        5 * a - 0.37
    )
    z += 0.009 * v**2 * sin(3 * a + 0.43) + 0.003 * v * cos(12 * a - 2 * v)
    return loc(r * sin(a), (0.892 - 0.112 * flare**2 * v) * r * cos(a) - 0.017, z)


cloth(lambda t, v: brim(1 - t, v), 112, 23, weave, lambda t, v: (1 - t, v))
cloth(
    lambda t, v: brim(t, v) - Z * 0.009,
    112,
    14,
    front,
    lambda t, v: px(263 + 22 * sin(t * tau), 71 + 11 * v + 5 * cos(t * tau * 5)),
)
tube(lambda t: brim(t, 1) - Z * 0.005, 0.0072, straw, 132)
for i in (1, 3, 5, 8, 13):
    tube(lambda t: brim(t, i / 14) - Z * 0.008, 0.003, felt, 94)
# Overcast the rim where the plait has worn through. A handful of
# broken runs expose the cane edge and release the longer wisps.
for i in range(94):
    if i % 21 in (6, 7, 9):
        continue

    def stitch(t):
        u = (i + 0.38 * t) / 94
        return brim(u, 0.967 + 0.049 * sin(pi * t)) + Z * (-0.004 + 0.008 * cos(pi * t))

    tube(stitch, 0.00165, twist if i % 4 else straw, 9)
for i in range(141):
    a = rng.random()
    direction = (brim(a, 1) - brim(a, 0.86)).normalized()
    w = rng.uniform(0.013, 0.057)
    tube(
        lambda t: brim(a, 1) + direction * w * t - up * 0.023 * t * t * sin(i * 7),
        lambda t: 0.0019 * (1 - t),
        twist if i % 3 else straw,
        6,
    )


def crown(t, v):
    a = t * tau
    r = 0.142 - 0.041 * v + 0.003 * cos(a * 11 + v * 3) + 0.003 * sin(a * 21 - v * 6)
    return loc(
        r * sin(a),
        r * cos(a) - 0.014,
        0.091 + 0.113 * v + 0.029 * ease((v - 0.36) / 0.64) + 0.005 * sin(7 * a + v),
    )


cloth(crown, 70, 16, weave, lambda t, v: (t, v))
cloth(
    lambda t, v: crown(t, 1).lerp(loc(0, -0.012, 0.237), v),
    70,
    7,
    weave,
    lambda t, v: (t, v),
)
for i in range(3):
    tube(lambda t: crown(t, 0.26 + 0.057 * i), 0.0086, knot if i != 1 else hemp, 66)
b.bone = "Hat tie"
tie = loc(0.127, 0.083, 0.106)
for i in range(2):
    tube(
        lambda t: tie
        + right * (0.015 * i + 0.01 * sin(t * 11 + i))
        - up * t * (0.231 + 0.033 * i),
        0.0033,
        knot,
        27,
    )
    sphere(
        tie + right * (0.015 * i + 0.01 * sin(11 + i)) - up * (0.231 + 0.033 * i),
        (0.005, 0.005, 0.009),
        brass,
        9,
    )
b.bone = "Head"
# Fill the shadow under the jaw between the greying guard hairs.
sphere(loc(0, 0.067, -0.086), (0.046, 0.023, 0.036), fibres[1], 18)
for side in (-1, 1):
    sphere(loc(0.045 * side, 0.054, -0.062), (0.028, 0.018, 0.023), fibres[2], 13)
for i in range(8):
    tube(
        lambda t: brim(t, 0.102 + 0.117 * i) + Z * 0.001,
        0.0026,
        hemp if i % 3 else felt,
        121,
    )
for i in range(94):
    tube(
        lambda t: crown((i + 0.613 * t) / 94, 0.217 + 0.249 * t),
        0.0026,
        straw if i % 3 else knot,
        5,
    )
welt = material("Waxed cord", (0.306, 0.186, 0.112))
tread = material("Pitch", (0.032, 0.014, 0.008))
worn = material("Saddle tan", (0.141, 0.061, 0.028))
nail = material("Nail", (0.235, 0.127, 0.086))
rawhide = material("Rawhide", (0.359, 0.234, 0.149))


# Handcut sole profile: broad toe, tucked waist, rounded heel. Seven
# journey marks bite into the medial side and cross all five layers.
def outline(t, side=1):
    a = t * tau
    y = -0.159 * cos(a)
    x = sin(a) * (0.076 + 0.012 * cos(a) + 0.007 * cos(3 * a))
    if x * side < 0:
        x += side * (
            0.018 * max(0, 1 - abs(y / 0.063))
            + 0.005 * max(0, 1 - abs(y / 0.083)) * max(0, 1 - abs(sin(124 * y)))
        )
    return x, y


def soles(origin, d, h, side):
    lateral = h.cross(d)

    def layer(t, v):
        x, y = outline(t, side)
        return (
            origin
            + (lateral * x - d * y) * (1 - 0.03 * sin(5 * v * pi) ** 2)
            + h * (0.049 * v)
        )

    for j, m in enumerate([tread, welt, worn, rawhide, knot]):
        b.grid("Layer", lambda t, v: layer(t, 0.2 * (j + v)), 64, 2, m)
    for k in (0, 1):
        b.grid(
            "Inner",
            lambda t, v: layer(t, k).lerp(origin + h * (0.049 * k), v),
            64,
            3,
            worn if k else knot,
        )
    for i in range(39):
        tube(
            lambda t: layer((i + 0.568 * t) / 39, 0.83 + 0.081 * sin(pi * t)),
            0.00193,
            welt,
            4,
        )
    for i in range(7):
        p = layer(0.75 + (i - 3) * 0.025 if side > 0 else 0.25 + (i - 3) * 0.025, 1)
        tube(lambda t: p + lateral * 0.014 * side * t, 0.0021, tread, 4)
    for i in range(6):
        tube(
            lambda t: origin
            + d * (-0.106 + 0.042 * i + 0.009 * abs(t - 0.5))
            + lateral * (0.084 * t - 0.042)
            + h * 0.0009,
            0.0021,
            tread,
            6,
        )


for side in (-1, 1):
    s = "." + str(side)
    a, k, h = legs[s]
    b.bone = "Foot" + s
    base = h - Z * 0.144
    d = V((0.146 * side, -1, 0)).normalized()
    cross = Z.cross(d)
    soles(base + d * 0.067, d, Z, side)
    sphere(h, (0.053, 0.053, 0.068), flesh, 13)

    def foot(t, v):
        p = base + d * (0.062 + 0.133 * cos(v * pi))
        r = sin(v * pi)
        return (
            p
            + cross * (0.068 * r * sin(tau * t))
            + Z * (0.077 + 0.041 * r * cos(t * tau) + 0.021 * v)
        )

    b.grid("Arch", foot, 25, 16, flesh)
    sphere(base - d * 0.016 + Z * 0.094, (0.058, 0.066, 0.055), flesh, 15)
    for j in range(5):
        toe = (
            base
            + d * (0.181 - 0.003 * j * j * 0.278)
            + cross * side * (-0.048 + 0.0247 * j)
            + Z * (0.069 - 0.0019 * j)
        )
        size = 0.0189 - 0.00174 * j
        sphere(toe, (size, 0.033 - 0.0021 * j, size), flesh, 12)
        sphere(
            toe + Z * (size * 0.879) + d * 0.008,
            (size * 0.506, 0.0095, 0.0033),
            nail,
            8,
        )
    for j in range(3):

        def sandal(t, v):
            u = t * pi
            return (
                base
                + d
                * (
                    (0.142, 0.057, 0.001)[j]
                    + 0.028 * v
                    + 0.029 * cos(u) * (-1 if j == 1 else 1)
                )
                + cross * ((0.073 - 0.009 * j) * cos(u))
                + Z * (0.043 + (0.058 + 0.026 * j) * sin(u))
            )

        cloth(sandal, 24, 5, front, lambda t, v: px(294 + 11 * t, 554 + 6 * v))
        for k0 in (0, 1):
            tube(lambda t: sandal(t, k0), 0.0036, knot, 21)
    b.bone = "Shin" + s

    def calf(t, v):
        a = t * tau
        r = 0.052 + 0.027 * sin(v * pi) + 0.008 * v
        return h.lerp(k, -0.069 + 0.888 * v) + V((r * sin(a), -r * cos(a), 0))

    cloth(
        calf, 27, 21, front, lambda t, v: px(276 + 10 * sin(t * tau + v), 506 - 76 * v)
    )
    for j in range(2):

        def lace(t, v):
            a = t * 2.17 * (1 - 2 * j) + 0.4 * j
            return calf(a, 0.096 + 0.719 * t + 0.046 * v) + V(
                (0.005 * sin(a * tau), -0.005 * cos(a * tau), 0)
            )

        b.grid("Cross tie", lace, 61, 4, knot if j else worn)
        tube(lambda t: lace(t, 1), 0.0022, welt, 57)
    b.bone = "Thigh" + s

    def leg(t, v):
        ax = t * tau
        p = h.lerp(k, 0.593 + 1.313 * v) if v < 0.31 else k.lerp(a, (v - 0.31) / 0.69)
        r = (
            0.096
            + 0.033 * v
            + 0.009 * sin(9 * ax + 3 * v)
            + 0.008 * cos(15 * ax - 3 * v)
            + 0.012 * cos(27 * v + 2 * sin(ax * 4))
        )
        return p + V((r * sin(ax), -(r + 0.009) * cos(ax), 0.017 * sin(ax * 4 + 3 * v)))

    cloth(
        leg, 44, 27, front, lambda t, v: px(259 + 13 * sin(t * tau + v), 379 - 84 * v)
    )
    b.grid("Turnup", lambda t, v: leg(t, 0).lerp(h.lerp(k, 0.65), v), 44, 4, knot)
    for j in (0, 0.046):
        tube(lambda t: leg(t, j), 0.006, knot, 47)
    for i in range(19):
        tube(lambda t: leg((i + 0.37 * t) / 19, 0.108 + 0.014 * t), 0.00184, hemp, 4)
b.bone = "New sole"
d = V((-0.228, -0.937, 0.267)).normalized()
normal = X.cross(d).normalized() * -1
soles(block - normal * 0.024 + d * 0.063, d, normal, 1)
linen = material("Salt dust", (0.284, 0.201, 0.154))
red = material("Oxblood", (0.087, 0.02, 0.017))
b.bone = "Root"
sphere(hip, (0.179, 0.178, 0.164), knot, 23)
b.bone = "Spine"


# Dusty unbleached linen shirt. The open stand collar reveals a
# dark red fold of cloth. The leather bib rides over the front.
def shirt(a, v):
    z, w, d = [
        (1.045, 0.208, 0.172),
        (1.132, 0.18, 0.151),
        (1.19, 0.161, 0.154),
        (1.229, 0.183, 0.158),
        (1.277, 0.191, 0.163),
        (1.341, 0.204, 0.164),
        (1.419, 0.209, 0.149),
        (1.474, 0.229, 0.147),
        (1.512, 0.213, 0.123),
        (1.539, 0.161, 0.102),
        (1.563, 0.089, 0.084),
    ][round(v * 10)]
    r = (
        0.008 * cos(11 * a + 4 * v)
        + 0.007 * cos(19 * a - v * 2)
        + 0.007 * sin(17 * v + 3 * sin(5 * a))
    )
    return V(((w + r) * sin(a), -(d + r) * cos(a), z + 0.011 * sin(a * 5 + v * 8)))


cloth(
    lambda t, v: shirt(t * tau, v),
    92,
    10,
    back,
    lambda t, v: px(359 + 16 * sin(19 * t + v) + 6 * sin(31 * t), 243 - 102 * v),
)
b.grid("Lining", lambda t, v: shirt(t * tau, 0).lerp(hip, v), 92, 4, knot)
b.grid(
    "Collar facing",
    lambda t, v: shirt(t * tau, 1).lerp(V((0.005, -0.009, 1.555)), v),
    92,
    4,
    knot,
)


def shawl(t, v):
    a = t * tau
    r = 0.091 + 0.015 * sin(pi * v) + 0.006 * cos(7 * a + 2 * v)
    return V(
        (
            r * sin(a),
            -0.009 - (r + 0.017) * cos(a),
            1.524 + 0.072 * v - 0.038 * cos(a) + 0.011 * sin(3 * a + v),
        )
    )


cloth(shawl, 61, 13, front, lambda t, v: px(301 + 5 * sin(14 * t), 167 - 27 * v))
tube(lambda t: shawl(t, 1), 0.0049, red, 67)
for side in (-1, 1):

    def fold(t, v):
        return V(
            (
                side * (0.09 - 0.088 * v + 0.036 * t),
                -0.091 - 0.084 * v - 0.018 * sin(pi * v) - 0.014 * sin(t * pi),
                1.565 - 0.153 * v + 0.013 * sin(6 * v + t),
            )
        )

    cloth(fold, 9, 15, front, lambda t, v: px(298 + 8 * t, 151 + 22 * v))
    for k in (0, 1):
        tube(lambda t: fold(k, t), 0.0051, red, 22)


def bib(t, v):
    a = (t - 0.5) * (2.31 - 1.41 * v)
    return shirt(a, 0.2 + 0.4 * v) + V((sin(a), -cos(a), 0)) * 0.024


cloth(bib, 47, 8, front, lambda t, v: px(296 + 17 * t + 3 * sin(t * 14), 206 - 17 * v))
for side in (-1, 1):

    def strap(t, v):
        a = side * (0.438 + 0.647 * v + 0.152 * t)
        return shirt(a, 0.411 + 0.547 * v) + V((sin(a), -cos(a), 0)) * 0.032

    cloth(strap, 6, 12, back, lambda t, v: px(280 + 8 * t, 133 + 11 * v))
    for k in (0, 1):
        tube(lambda t: strap(k, t), 0.0044, knot, 15)
    for j in range(8):
        tube(lambda t: strap(0.071, (j + 0.631 * t) / 8), 0.00191, rawhide, 5)
    loop(strap(0.5, 0.371), X * 0.022, Z * 0.024, 0.0037, brass, 21)

    def brace(t, v):
        a = pi + side * (-0.632 + 1.527 * v + 0.172 * t)
        return shirt(a, 0.231 + 0.725 * v) + V((sin(a), -cos(a), 0)) * (
            0.018 + 0.007 * side
        )

    cloth(brace, 6, 12, back, lambda t, v: px(274 + 8 * t, 137 + 11 * v))
    for j in range(2):
        tube(lambda t: brace(j, t), 0.0044, knot, 16)
    tube(
        lambda t: strap(0.53, 1).lerp(brace(0.5, 1), t)
        + X * side * 0.056 * sin(t * pi)
        + Z * 0.038 * sin(t * pi),
        0.013,
        worn,
        13,
    )
loop(V((0.003, 0.19, 1.349)), X * 0.033, Z * 0.029, 0.0041, brass, 22)


def patch(t, v):
    return shirt(pi + 0.651 + 0.516 * t, 0.4 + 0.263 * v) + V((-0.013, 0.017, 0))


cloth(patch, 12, 7, back, lambda t, v: px(250 + 12 * t, 171 + 19 * v))
for k in (0, 1):
    for j in range(6):
        tube(lambda t: patch(k, (j + 0.57 * t) / 6), 0.0023, hemp, 5)
        tube(lambda t: patch((j + 0.57 * t) / 6, k), 0.0023, hemp, 5)
# Two separate halves of the apron can kick up over the knee.
for side in (-1, 1):
    b.bone = "Apron." + str(side)

    def apron(t, v):
        a = side * (2.441 * t - 0.079 + 0.104 * v)
        r = 0.189 + 0.129 * v + 0.014 * sin(12 * a + v * 4) + 0.013 * cos(8 * a - 3 * v)
        z = 1.171 - v * (
            0.532 + 0.061 * cos(4 * a) + 0.009 * sin(66 * t) + 0.023 * side
        )
        return V((sin(a) * r, -cos(a) * (r - 0.09 * v) - 0.062 * v, z))

    cloth(
        apron,
        53,
        19,
        front,
        lambda t, v: px(325 + 39 * t + 5 * sin(t * 17 + v), 320 + 57 * v),
    )
    for i in (0, 1):
        tube(lambda t: apron(i, t), 0.005, knot, 28)
    tube(lambda t: apron(t, 1), 0.0042, worn, 58)
    for j in range(28):
        tube(lambda t: apron((j + 0.63 * t) / 28, 0.966), 0.0018, welt, 5)
        tube(
            lambda t: apron((j + 0.27 * t) / 28, 1)
            - Z * (0.006 + 0.017 * abs(sin(j * 5))) * t,
            0.00138,
            hemp,
            5,
        )
b.bone = "Root"
for i in range(2):

    def cinch(t, v):
        a = t * tau
        return V(
            (
                0.222 * sin(a),
                -0.215 * cos(a),
                1.105 + 0.083 * v + 0.028 * i + 0.018 * cos(a * 2 + i),
            )
        )

    cloth(cinch, 60, 5, back, lambda t, v: px(316 + 8 * sin(13 * t), 271 + 7 * v))
    tube(lambda t: cinch(t, 0), 0.005, knot, 54)
sphere(V((-0.018, 0.197, 1.147)), (0.043, 0.038, 0.031), knot, 12)
b.bone = "Knot"
for i in range(4):

    def tail(t, v):
        return V(
            (
                -0.016 + 0.044 * (t - 0.5) + (0.041 * i - 0.112) * v,
                0.207 + 0.056 * v + 0.028 * sin(t * 5 + v * 6),
                1.147 - v * (0.327 + 0.053 * i + 0.013 * cos(13 * t)),
            )
        )

    cloth(tail, 12, 14, back, lambda t, v: px(257 + 15 * t, 343 + 67 * v))
    tube(lambda t: tail(0, t), 0.0031, worn, 14)
# A stitched pocket holds slivers of bright salt, caught in the
# leather grain. The worn cross at the corner is a repair.
b.bone = "Spine"


def pocket(t, v):
    return bib(0.164 + 0.543 * t, 0.214 + 0.436 * v) - Y * (
        0.011 + 0.026 * sin(pi * t) * v
    )


cloth(pocket, 18, 7, back, lambda t, v: px(285 + 8 * t, 316 + 18 * v))
for k in (0, 1):
    tube(lambda t: pocket(k, t), 0.0046, worn, 16)
    tube(lambda t: pocket(t, k), 0.0043, worn, 22)
    for j in range(11):
        tube(lambda t: pocket(k, (j + 0.521 * t) / 11) - Y * 0.004, 0.0013, hemp, 5)
for i in range(3):
    p = pocket(0.217 + 0.106 * i, 1)
    tube(
        lambda t: p + Z * t * (0.042 + 0.014 * cos(i * 11)) + X * 0.011 * t,
        0.006,
        rawhide if i else hemp,
        9,
    )
for k in (0, 1):
    tube(
        lambda t: pocket(0.761 + 0.144 * t, 0.137 + 0.208 * (t if k else 1 - t))
        - Y * 0.006,
        0.0029,
        hemp,
        8,
    )
b.bone = "Root"
for j in range(2):
    p = V((-0.042 + j * 0.075, -0.219, 1.168))
    loop(p, X * 0.028, Z * 0.031, 0.0044, brass, 25)
    tube(lambda t: p - X * 0.029 + X * 0.036 * t - Y * 0.006, 0.0038, brass, 8)
for i in range(17):
    tube(lambda t: cinch((i + 0.461 * t - 8.5) / 46, 0.123), 0.0016, welt, 5)
for side in (-1, 1):
    s = "." + str(side)
    a, e, w, c = arms[side]
    b.bone = "Spine"
    cloth(
        lambda t, v: a
        + V(
            (
                0.085 * sin(pi * v) * sin(t * tau),
                0.081 * sin(pi * v) * cos(t * tau),
                0.075 * cos(pi * v),
            )
        ),
        21,
        11,
        back,
        lambda t, v: px(354 + 12 * sin(t * tau), 143 + 26 * v),
    )
    b.bone = "Arm" + s
    axis = (e - a).normalized()
    across = axis.cross(Y).normalized()
    depth = axis.cross(across)

    def sleeve(t, v):
        u = t * tau
        r = (
            0.076
            + 0.019 * sin(pi * v)
            + 0.009 * sin(8 * u + v * 3)
            + 0.011 * cos(23 * v + 2 * sin(4 * u))
        )
        return a.lerp(e, -0.112 + 1.059 * v) + r * (across * sin(u) + depth * cos(u))

    cloth(
        sleeve,
        43,
        23,
        front,
        lambda t, v: px(225 + 12 * sin(t * tau + 2 * v), 133 + 51 * v),
    )
    b.grid(
        "Sleeve return",
        lambda t, v: sleeve(t, 0).lerp(a - axis * 0.083, v),
        43,
        5,
        linen,
    )
    b.grid("Sleeve lining", lambda t, v: sleeve(t, 1).lerp(e, v), 43, 5, hemp)
    for i in range(3):
        tube(
            lambda t: sleeve(t, 0.746 + 0.085 * i + 0.054 * cos(9 * t + i)),
            0.016,
            linen if i != 1 else hemp,
            41,
        )
    b.bone = "Forearm" + s
    axis = (w - e).normalized()
    across = axis.cross(Z).normalized()
    depth = axis.cross(across)

    def forearm(t, v):
        u = t * tau
        r = 0.053 - 0.021 * v + 0.009 * sin(pi * v) + 0.0035 * sin(4 * u + v)
        return e.lerp(w, v) + r * (across * sin(u) + depth * cos(u))

    sphere(e, (0.053, 0.051, 0.054), flesh, 14)
    for i in range(3):

        def cuff(t):
            return forearm(t, 0.83 + 0.056 * i + 0.018 * cos(t * tau + 1.1 * i))

        tube(cuff, 0.0081, worn if i != 1 else welt, 27)
    cloth(forearm, 33, 21, front, lambda t, v: px(216 + 55 * v, 218 + 8 * sin(t * tau)))
    for j in range(5):
        tube(
            lambda t: forearm(0.165 * j + 0.014 * sin(t * 6 + j), 0.069 + 0.866 * t),
            lambda t: 0.00161 * sin(t * pi),
            flesh,
            14,
        )
    b.bone = "Hand" + s
    rows = digits[side]
    sphere(w, (0.032, 0.032, 0.032), flesh, 14)
    if side < 0:
        sphere(grip + V((-0.017, 0.004, 0.032)), (0.067, 0.035, 0.023), flesh, 17)
        sphere(grip + V((-0.057, 0.018, 0.041)), (0.049, 0.038, 0.027), flesh, 14)
    else:
        sphere(block + V((0.072, 0.015, -0.014)), (0.031, 0.054, 0.039), flesh, 19)
        sphere(block + V((0.049, 0.041, -0.037)), (0.041, 0.049, 0.032), flesh, 14)
    for j, path in enumerate(rows):
        knuckle = path[0]
        tube(lambda t: w.lerp(knuckle, t), 0.023 if j else 0.024, flesh, 9)
        if j:
            tube(
                lambda t: w.lerp(knuckle, t)
                + (Z if side < 0 else -Z) * (0.026 - 0.009 * t),
                lambda t: 0.0032 * sin(t * pi),
                flesh,
                12,
            )
        b.bone = names[j] + s

        def finger(t):
            i = max(0, min(2, int(3 * t)))
            f = t * 3 - i
            r, p, q, u = [path[min(3, max(0, k))] for k in range(i - 1, i + 3)]
            return p.lerp(q, f) + 0.5 * f * (1 - f) * (
                (1 - f) * (p * 2 - r - q) + f * (q * 2 - u - p)
            )

        radius = 0.0147 - 0.00077 * j
        tube(
            finger,
            lambda t: radius * (1 - 0.24 * t + 0.073 * cos(6 * pi * t)),
            flesh,
            18,
        )
        sphere(knuckle, (radius * 1.069,) * 3, flesh, 11)
        sphere(path[-1], (radius * 0.795,) * 3, flesh, 11)
        if j and side > 0:
            sphere(finger(0.902) - X * radius * 0.733, (0.002, 0.0066, 0.008), nail, 9)
        if j and side < 0:
            for k in (0.331, 0.673):
                tube(
                    lambda t: finger(k)
                    + X * 0.012 * (t - 0.5)
                    + V((0, -sin(3 * k + 0.531), cos(3 * k + 0.531))) * radius * 0.926,
                    0.0008,
                    knot,
                    5,
                )
# The scraper hangs inside the knuckles, clear of the reference sole.
b.bone = "Implement"
steel = material("Blued steel", (0.136, 0.152, 0.167))
steel.metallic = 0.677
bright = material("Salt-polished edge", (0.334, 0.305, 0.249))
bright.metallic = 0.743
tube(lambda t: grip + X * (0.177 * t - 0.094), 0.023, knot, 21)
for i in (0, 1):
    p = grip + X * (0.159 * i - 0.088)
    loop(p, Z * 0.023, Y * 0.023, 0.0047, brass, 16)
    sphere(p, (0.009, 0.023, 0.023), worn, 12)


def crescent(t, v):
    outer = grip + V((0.069 + 0.161 * t - 0.063 * t * t, 0, 0.031 - 0.121 * t * t))
    inner = grip + V(
        (
            0.069 + 0.126 * t - 0.028 * t * t,
            0,
            -0.026 - 0.071 * t * t + 0.042 * t * (1 - t),
        )
    )
    return outer.lerp(inner, v)


for side in (-1, 1):
    b.grid("Scraper", lambda t, v: crescent(t, v) + Y * 0.004 * side, 19, 5, steel)
for k in (0, 1):
    tube(lambda t: crescent(t, k), 0.0046, bright if k else iron, 19)
tube(lambda t: crescent(1, t), 0.0047, bright, 5)
salt = material("Halite", (0.801, 0.714, 0.591))
# Twelve small salt crystals caught under the heel.
for i in range(12):
    b.bone = "Salt." + str(i)
    sphere(hip, (0.009 + 0.003 * sin(i), 0.015, 0.007), salt, 6)
finish(body, rig, None)
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
    if name.startswith("Thigh"):
        side = name[-2:] if name.endswith("-1") else "1"
        s = "." + side
        low = ease((legs[s][1].z + 0.091 - z) / 0.207)
        high = ease((z - 0.89) / 0.149)
        bind(v, {"Shin" + s: low, "Root": high, "Thigh" + s: 1 - high - low})
    elif name.startswith("Apron"):
        s = name[5:]
        drape = ease((1.177 - z) / 0.344)
        knee = ease((-y - 0.03) / 0.147) * ease((1.052 - z) / 0.264)
        bind(
            v,
            {
                "Root": 1 - drape,
                "Apron" + s: drape * (1 - knee),
                "Thigh" + s: drape * knee,
            },
        )
    elif name == "Spine" and z > 1.566 and x * x + y * y < 0.007:
        f = ease((z - 1.566) / 0.078)
        bind(v, {"Head": f, "Spine": 1 - f})
    elif name == "Spine" and z < 1.344:
        f = ease((z - 1.127) / 0.207)
        bind(v, {"Root": 1 - f, "Spine": f})
counts = dict(Idle=103, Move=34, Attack=62, Hit=20, Victory=77, Yield=55)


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
    stride = sin(p) * walk
    breathe = sin(p) * (name == "Idle")
    check = beat("Idle", 0.027, 0.263, 0.514, 0.739)
    turn = beat("Idle", 0.491, 0.647, 0.751, 0.979)
    hold = beat("Attack", 0.004, 0.176, 0.324, 0.527)
    knee = beat("Attack", 0.153, 0.374, 0.695, 0.941)
    strike = beat("Attack", 0.381, 0.548, 0.553, 0.747)
    retract = beat("Attack", 0.566, 0.713, 0.772, 0.958)
    land = beat("Attack", 0.811, 0.921, 0.931, 0.998)
    sting = beat("Hit", 0.011, 0.192, 0.219, 0.568)
    clutch = beat("Hit", 0.152, 0.47, 0.57, 0.957)
    gaze = beat("Victory", 0.053, 0.236, 0.351, 0.577)
    mark = beat("Victory", 0.113, 0.263, 0.28, 0.372) + beat(
        "Victory", 0.314, 0.396, 0.42, 0.497
    )
    raise_sole = beat("Victory", 0.414, 0.714, 0.807, 0.963)
    smile = beat("Victory", 0.724, 0.949)
    slump = beat("Yield", 0.007, 0.334)
    drop = beat("Yield", 0.219, 0.871)
    shift = V(
        (
            -0.047 * stride
            - 0.015 * breathe
            + 0.017 * check
            - 0.032 * turn
            - 0.079 * hold
            - 0.082 * knee
            - 0.024 * strike
            - 0.031 * retract
            + 0.018 * land
            - 0.071 * sting
            + 0.052 * clutch
            + 0.046 * gaze
            - 0.051 * raise_sole
            - 0.047 * slump
            - 0.066 * drop,
            -0.019 * check
            + 0.014 * turn
            - 0.037 * hold
            - 0.069 * knee
            - 0.121 * strike
            + 0.041 * retract
            - 0.018 * land
            + 0.113 * sting
            - 0.041 * clutch
            - 0.051 * gaze
            + 0.024 * raise_sole
            - 0.066 * drop,
            -0.029 * stride**2
            + 0.006 * breathe
            - 0.017 * check
            - 0.071 * hold
            - 0.047 * knee
            - 0.016 * strike
            - 0.022 * retract
            - 0.048 * land
            - 0.049 * sting
            - 0.083 * clutch
            - 0.021 * gaze
            + 0.011 * smile
            - 0.055 * slump
            - 0.171 * drop,
        )
    )
    yaw = (
        0.138 * stride
        - 0.087 * breathe
        + 0.213 * check
        - 0.367 * turn
        + 0.315 * hold
        - 0.184 * knee
        - 0.386 * strike
        + 0.152 * retract
        - 0.353 * sting
        + 0.263 * clutch
        + 0.241 * gaze
        - 0.363 * raise_sole
        + 0.094 * smile
        + 0.127 * drop
    )
    pitch = (
        0.044 * stride**2
        + 0.019 * breathe
        + 0.117 * check
        - 0.051 * turn
        + 0.171 * hold
        - 0.116 * knee
        - 0.172 * strike
        + 0.123 * retract
        + 0.069 * land
        - 0.251 * sting
        + 0.219 * clutch
        + 0.163 * gaze
        - 0.119 * raise_sole
        - 0.056 * smile
        + 0.131 * slump
        + 0.347 * drop
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, pitch)
        @ Q(
            Y,
            -0.054 * stride
            - 0.042 * check
            - 0.117 * hold
            - 0.104 * knee
            - 0.069 * strike
            + 0.114 * retract
            + 0.179 * sting
            - 0.172 * clutch
            + 0.083 * gaze
            - 0.146 * raise_sole
            + 0.126 * drop,
        )
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.84 * yaw
            - 0.402 * check
            + 0.377 * turn
            - 0.269 * hold
            - 0.124 * knee
            - 0.159 * strike
            - 0.134 * retract
            - 0.461 * sting
            - 0.132 * clutch
            - 0.142 * gaze
            + 0.211 * raise_sole
            - 0.067 * smile
            - 0.344 * drop,
        )
        @ Q(
            X,
            0.026 * stride
            + 0.014 * breathe
            + 0.209 * check
            - 0.097 * turn
            - 0.078 * hold
            + 0.134 * knee
            + 0.144 * strike
            - 0.111 * retract
            + 0.097 * land
            - 0.207 * sting
            + 0.147 * clutch
            + 0.184 * gaze
            - 0.154 * raise_sole
            - 0.084 * smile
            + 0.172 * slump
            + 0.113 * drop,
        )
        @ Q(
            Y,
            -0.107 * check
            + 0.091 * turn
            - 0.063 * hold
            + 0.087 * strike
            - 0.246 * sting
            + 0.158 * clutch
            - 0.136 * raise_sole
            + 0.138 * slump,
        ),
    )
    key(
        "Hat tie",
        Q(
            Y,
            0.191 * stride
            + 0.119 * check
            - 0.224 * hold
            + 0.198 * knee
            - 0.31 * strike
            + 0.281 * retract
            - 0.216 * sting
            + 0.311 * clutch
            + 0.281 * raise_sole
            + 0.19 * drop,
        )
        @ Q(
            X,
            0.146 * stride
            + 0.137 * check
            - 0.163 * knee
            - 0.443 * strike
            + 0.276 * retract
            - 0.156 * land
            + 0.358 * sting
            - 0.158 * clutch
            + 0.327 * drop,
        ),
    )
    key(
        "Knot",
        Q(
            Y,
            -0.166 * stride
            + 0.127 * turn
            + 0.252 * hold
            - 0.127 * knee
            + 0.227 * strike
            - 0.179 * retract
            + 0.194 * sting
            - 0.189 * raise_sole
            - 0.117 * drop,
        )
        @ Q(
            X,
            0.137 * abs(stride)
            + 0.151 * hold
            + 0.297 * strike
            + 0.089 * retract
            + 0.422 * sting
            + 0.196 * clutch
            + 0.161 * raise_sole
            + 0.383 * drop,
        ),
    )
    # Anchor the standing foot, draw the other low heel up behind
    # the knee, then extend the sole to the centre of the lane.
    for side in (-1, 1):
        s = "." + str(side)
        a, k, h = legs[s]
        rise = 0.091 * max(0, side * stride) ** 2
        target = h + Y * 0.142 * side * cos(p) * walk + Z * rise
        roll = Q(X, -0.274 * rise / 0.091)
        if side > 0:
            target += V((-0.041 * knee, -0.223 * knee, 0.409 * knee))
            target = target.lerp(V((0, -1.043, 0.867)), strike)
            roll = Q(X, 0.583 * knee - 1.804 * strike - 0.09 * retract) @ Q(
                Z, -0.145 * strike
            )
        upper, lower, ext = solve(a, k, h, target - a - shift)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted() @ roll)
        lift = (
            0.345 * knee + 0.591 * strike + 0.114 * retract
            if side > 0
            else 0.042 * hold
        )
        key(
            "Apron" + s,
            Q(
                X,
                0.176 * side * cos(p) * walk
                - lift
                - 0.177 * sting
                - 0.144 * clutch
                - 0.173 * drop,
            )
            @ Q(
                Y,
                -side
                * (
                    0.043 * abs(stride)
                    + 0.083 * knee
                    + 0.087 * strike
                    + 0.067 * sting
                    + 0.137 * drop
                ),
            ),
        )
    for side in (-1, 1):
        a, e, w, c = arms[side]
        s = "." + str(side)
        if side > 0:
            drift = V(
                (
                    0.042 * stride
                    - 0.091 * check
                    - 0.014 * turn
                    + 0.036 * hold
                    + 0.091 * knee
                    + 0.11 * strike
                    + 0.051 * retract
                    - 0.028 * land
                    + 0.088 * sting
                    - 0.126 * clutch
                    + 0.041 * gaze
                    - 0.019 * mark
                    + 0.107 * raise_sole
                    + 0.063 * smile
                    - 0.096 * slump
                    + 0.074 * drop,
                    0.092 * cos(p) * walk
                    - 0.031 * check
                    + 0.046 * turn
                    - 0.076 * hold
                    + 0.045 * knee
                    + 0.139 * strike
                    + 0.063 * retract
                    - 0.051 * sting
                    - 0.036 * clutch
                    - 0.033 * gaze
                    + 0.094 * raise_sole
                    - 0.061 * smile
                    + 0.074 * slump
                    - 0.14 * drop,
                    0.037 * abs(stride)
                    + 0.029 * breathe
                    + 0.124 * check
                    + 0.061 * turn
                    + 0.206 * hold
                    + 0.098 * knee
                    + 0.159 * strike
                    + 0.071 * retract
                    - 0.052 * land
                    + 0.045 * sting
                    + 0.186 * clutch
                    + 0.096 * gaze
                    + 0.462 * raise_sole
                    + 0.075 * smile
                    - 0.047 * slump
                    + 0.062 * drop,
                )
            )
            orient = (
                Q(
                    X,
                    -0.157 * stride
                    - 0.134 * check
                    - 0.833 * hold
                    - 0.423 * knee
                    - 0.263 * strike
                    + 0.281 * retract
                    - 0.521 * sting
                    + 0.329 * clutch
                    - 0.181 * gaze
                    - 1.038 * raise_sole
                    - 0.211 * smile
                    + 0.317 * drop,
                )
                @ Q(
                    Y,
                    -0.421 * check
                    - 0.177 * turn
                    + 0.311 * hold
                    + 0.377 * strike
                    - 0.312 * sting
                    - 0.239 * gaze
                    + 0.431 * raise_sole
                    + 0.558 * drop,
                )
                @ Q(
                    Z,
                    -0.209 * check
                    - 0.231 * hold
                    + 0.551 * strike
                    - 0.547 * gaze
                    + 0.374 * raise_sole,
                )
            )
        else:
            drift = V(
                (
                    -0.022 * stride
                    + 0.021 * check
                    - 0.026 * turn
                    - 0.019 * hold
                    - 0.096 * knee
                    - 0.067 * strike
                    + 0.023 * retract
                    - 0.038 * sting
                    + 0.082 * clutch
                    + 0.048 * gaze
                    + 0.029 * mark
                    - 0.133 * raise_sole
                    - 0.056 * smile
                    + 0.027 * slump
                    - 0.095 * drop,
                    -0.117 * cos(p) * walk
                    - 0.015 * check
                    + 0.059 * turn
                    - 0.023 * hold
                    + 0.046 * knee
                    + 0.132 * strike
                    - 0.049 * retract
                    - 0.092 * sting
                    + 0.064 * clutch
                    - 0.019 * gaze
                    - 0.036 * mark
                    + 0.027 * raise_sole
                    + 0.034 * smile
                    + 0.047 * slump
                    - 0.085 * drop,
                    0.031 * abs(stride)
                    + 0.021 * breathe
                    + 0.024 * check
                    + 0.062 * turn
                    + 0.085 * hold
                    + 0.181 * knee
                    + 0.055 * strike
                    + 0.062 * retract
                    - 0.067 * land
                    + 0.229 * sting
                    + 0.054 * clutch
                    + 0.105 * gaze
                    - 0.018 * mark
                    - 0.053 * raise_sole
                    - 0.097 * smile
                    - 0.081 * slump
                    + 0.039 * drop,
                )
            )
            orient = (
                Q(
                    X,
                    0.125 * stride
                    + 0.141 * hold
                    - 0.273 * knee
                    + 0.073 * strike
                    + 0.181 * sting
                    - 0.208 * clutch
                    + 0.104 * mark
                    + 0.318 * drop,
                )
                @ Q(
                    Y,
                    -0.141 * check
                    - 0.233 * turn
                    + 0.271 * hold
                    - 0.088 * knee
                    + 0.522 * strike
                    - 0.543 * sting
                    + 0.201 * clutch
                    - 0.184 * gaze
                    + 0.176 * mark
                    + 0.492 * raise_sole
                    + 0.287 * smile
                    + 0.527 * drop,
                )
                @ Q(
                    Z,
                    0.152 * stride
                    - 0.459 * hold
                    - 0.413 * knee
                    + 0.212 * strike
                    - 0.385 * retract
                    + 0.251 * sting
                    - 0.179 * gaze
                    + 0.129 * mark
                    - 0.671 * drop,
                )
            )
        upper, lower, ext = solve(a, e, w, w + drift - a)
        key("Arm" + s, upper, ext)
        key("Forearm" + s, upper.inverted() @ lower)
        key("Hand" + s, lower.inverted() @ orient)
        key("New sole" if side > 0 else "Implement")
        for j, label in enumerate(names):
            key(
                label + s,
                Q(
                    X,
                    (
                        0.049 * breathe
                        + 0.053 * hold
                        + 0.036 * knee
                        + 0.062 * strike
                        - 0.024 * land
                        + 0.042 * sting
                        + 0.043 * mark
                        + 0.048 * raise_sole
                        - 0.057 * drop
                    )
                    * side
                    * (0.43 + 0.126 * j),
                ),
            )
    # Salt flies clear of the sole in a short arc. End at the
    # original transform to support an exact loop and crossfade.
    for i in range(12):
        offset = (33.6 + i * 0.16) / 62
        show = beat("Attack", offset, offset + 0.032, offset + 0.188, offset + 0.241)
        q = min(1, max(0, (t - offset) / 0.241)) if show else 0
        pos = V(
            (
                0.053 * cos(7 * i) + (0.36 * sin(19 * i)) * q,
                -1.181 - (0.049 + 0.109 * sin(i) ** 2) * q,
                0.925
                + 0.127 * sin(4 * i)
                + (0.126 + 0.174 * cos(i)) * q
                - 0.697 * q * q,
            )
        )
        name0 = f"Salt.{i}"
        key(name0, Q(Z, 6 * q + i) @ Q(X, i * 0.44 + q * 5), pos - hip - shift)
        bone = rig.pose.bones[name0]
        bone.scale = V((1, 1, 1)) * max(0.0001, show)
        bone.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
