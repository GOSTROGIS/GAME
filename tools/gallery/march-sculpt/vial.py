"""Rik Vial, dew trapper. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
import bmesh
from pathlib import Path
from math import sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/rik_vial"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Rik Vial" and len(body.data.vertices) == 28242
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj != body:
        bpy.data.objects.remove(obj, do_unlink=True)


def ease(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)


hip = V((0, 0.006, 1.02))
face = V((0.006, -0.024, 1.68))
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
    ankle = V((side * 0.193, -side * 0.083, 0.13))
    start = hip + X * 0.109 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.121
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)


arms = {}
names = ["Thumb", "Index", "Middle", "Ring", "Little"]
digits = {}
grip = V((-0.418, -0.328, 1.481))
heel = V((-0.425, -0.282, 0.006))
hands = json.loads((source / "hand-landmarks.json").read_text())
for side in (-1, 1):
    s = "." + str(side)
    a = V((0.196 * side, 0.009 * side, 1.451 + 0.011 * side))
    rows = []
    data = hands[str(side)]
    if side < 0:
        e = V((-0.416, -0.081, 1.302))
        w = grip + V((0.052, 0.041, -0.051))
        # The thumb passes behind the staff. Preserve the measured
        # finger spacing as the pads wrap around the opposite side.
        rows.append(
            [
                grip + V(o)
                for o in [
                    (0.029, 0.036, -0.006),
                    (0.003, 0.041, 0.024),
                    (-0.029, 0.023, 0.041),
                    (-0.037, -0.009, 0.033),
                ]
            ]
        )
        for i in range(4):
            y = data[5 + i * 4][1] * 627
            path = []
            for j, angle in enumerate([1.261, 0.173, -0.831, -1.874]):
                a0 = angle - 0.096 * i
                z = (134 - y) * 0.00385 + 0.006 * sin(j * 1.58 - i * 0.29)
                path.append(
                    grip
                    + V(
                        (
                            (0.036 - 0.001 * i) * sin(a0),
                            -(0.035 - 0.001 * i) * cos(a0),
                            z,
                        )
                    )
                )
            rows.append(path)
    else:
        e = V((0.364, -0.068, 1.212))
        w = V((0.396, -0.16, 0.937))

        def finger_point(j):
            x, y, d = [(v - u) * 627 for v, u in zip(data[j], data[0])]
            if j <= 4:
                return w + V((0.00356 * x, -0.005 + 0.0031 * d, -0.00408 * y))
            finger = (j - 5) // 4
            phalanx = (j - 5) % 4
            return w + V(
                (
                    0.0041 * x + 0.005 + 0.005 * (finger - 1.5) * phalanx,
                    0.0031 * d + 0.000038 * y * y + 0.004 * phalanx,
                    -0.0041 * y + 0.004 * abs(finger - 1),
                )
            )

        for j in range(5):
            rows.append([finger_point(i) for i in range(1 + 4 * j, 5 + 4 * j)])
    c = rows[2][0]
    digits[side] = rows
    arms[side] = a, e, w, c
    joint("Arm" + s, a, e, "Spine")
    joint("Forearm" + s, e, w, "Arm" + s)
    joint("Hand" + s, w, c, "Forearm" + s)
    for label, row in zip(names, rows):
        joint(label + s, row[0], row[-1], "Hand" + s)
    joint(
        "Coat" + s, hip + X * 0.123 * side, hip + X * 0.267 * side - Z * 0.689, "Root"
    )
    joint(
        "Veil" + s,
        face + X * 0.184 * side + Z * 0.044,
        face + X * 0.189 * side - Z * 0.354,
        "Head",
    )
joint("Implement", grip, heel, "Hand.-1")
joint("Sail", grip + Z * 0.274, grip - Z * 0.437, "Implement")
joint("Condenser", arms[1][1], arms[1][2], "Forearm.1")
spout = arms[1][2] + V((0.152, -0.02, 0.025))
joint("Bottle", spout, spout - Z * 0.151, "Condenser")
pack = V((-0.247, -0.085, 1.128))
joint("Pack", pack, pack - Z * 0.291, "Root")
for i in range(11):
    joint(f"Dew.{i}", hip, hip + Z * 0.061, "Root")
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(472)
front = paint("Waste", folder / "march-concepts/rik_vial.webp")
back = paint("Shed", folder / "march-back-paintings/rik_vial-rear.webp")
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
flesh = material("Windburn", (0.161, 0.078, 0.044))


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
    d = (v - mid) * 2.526
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x *= 1.027 - 0.142 * ease((-z - 0.038) / 0.041)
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
        "rik_vial",
        rig,
        b,
        front,
        face,
        0.379,
        -0.158,
        1,
        False,
        0.557,
        0.00423,
        landmarks=coords,
    )
for name, rgb, rough in [
    ("Warm sclera", (0.193, 0.127, 0.092), 0.72),
    ("Hazel", (0.021, 0.011, 0.005), 0.47),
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
    x = 0.084 * sin(a) * (1 - 0.078 * max(0, -cos(a)))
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
edge = plate(front)(u, y)
# Wrap a strip across the temple. Sample the upper cheek in a radial
# fan and scatter fine mottling under the parietal ridge.
r = smoothstep((v - 0.321) / 0.679)
x = 318 - 6 * np.sin(a) * np.cos(r * pi / 2) + 4 * np.sin(5 * v + a) * np.sin(v * pi)
z = 52 - 5 * np.cos(a) * np.cos(r * pi / 2) + 2 * np.sin(10 * a + 7 * v) * (1 - r)
rear = plate(front)(x, z)
# Retain the muted shading of the cheeks, without carrying
# highlights in the portrait into long stripes across the crown.
rng0 = np.random.default_rng(229)
noise = rng0.normal(1, 0.065, (height, width, 1))
tone = 0.53 + 0.45 * np.cos(a) * np.cos(r * pi * 0.5) + 0.14 * r
reddening = 0.025 * np.sin(19 * t + 7 * v) * np.cos(a * 3 - 31 * v)
side = np.array([0.122, 0.058, 0.034]) * (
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
    p = loc(0.081 * side, -0.003, -0.016)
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

    tube(brow, lambda t: 0.0004 + 0.0032 * sin(2.92 * t), umber, 21)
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
    d = 0.35 * f
    upper = ease((v - 0.764) / 0.236)
    ridges = (
        0.009
        * sin(pi * v) ** 2
        * (max(0, cos(abs((a + pi) % tau - pi) - (0.173 + 1.466 * v)))) ** 27
    )
    r = 0.052 + 0.059 * (1 - v) ** 2 + 0.009 * f - 0.031 * upper + ridges
    front = (r + 0.005) * cos(a)
    return V(
        (
            0.009 * f + r * sin(a) * cos(d) + front * sin(d),
            -0.023 * f + r * sin(a) * sin(d) - front * cos(d) + 0.014 * (1 - v),
            1.421 + 0.27 * v,
        )
    )


cloth(neck, 60, 31, front, lambda t, v: px(312 + 4 * cos(t * tau + v), 99 - 26 * v))
b.bone = "Head"
copper = material("Chased copper", (0.483, 0.217, 0.094))
copper.metallic = 0.769
copper.roughness = 0.293
edge = material("Beaten rim", (0.68, 0.393, 0.176))
edge.metallic = 0.654
wet = material("Dew", (0.229, 0.532, 0.623))
wet.metallic = 0.24
wet.roughness = 0.097
highlight = material("Sunlight", (0.846, 0.947, 0.953))
gauze = material("Unbleached net", (0.298, 0.212, 0.147))
cord = material("Smoked oak cord", (0.195, 0.133, 0.099))
linen = material("Bleached flax", (0.37, 0.236, 0.149))


def drop(p, r):
    sphere(p, (r * 0.8, r * 0.8, r), wet, 6)
    sphere(p + V((-0.32, -0.59, 0.364)) * r, (0.29 * r,) * 3, highlight, 5)


fibres = [
    material(f"Smoked oak {i}", c)
    for i, c in enumerate(
        [
            (0.012, 0.008, 0.006),
            (0.021, 0.014, 0.011),
            (0.041, 0.027, 0.018),
            (0.066, 0.046, 0.032),
            (0.093, 0.064, 0.042),
        ]
    )
]


def arc(a, h, c, t):
    return a.lerp(h, t).lerp(h.lerp(c, t), t)


def locks(fn, rad, tone, n):
    tube(fn, lambda t: rad * (1 - 0.842 * t), fibres[tone], n)
    tube(
        lambda t: fn(t) + right * 0.003 * sin(17 * t) + forward * 0.002,
        lambda t: rad * 0.23 * (1 - t),
        fibres[(tone + 2) % 5],
        n,
    )


def haircap(t, v):
    a = t * tau
    q = v * (1.722 - 0.849 * cos(a) + 0.051 * cos(5 * a))
    return loc(
        0.093 * sin(a) * sin(q), 0.094 * cos(a) * sin(q) - 0.014, 0.014 + 0.109 * cos(q)
    )


b.grid("Hairline", haircap, 41, 16, fibres[1])
for i in range(68):
    a = tau * i / 68
    p = haircap(i / 68, 0.591)
    d = right * sin(a) + forward * cos(a)
    tangent = right * cos(a) - forward * sin(a)
    q = p + d * 0.043
    r = (
        haircap(i / 68, 1)
        + d * (0.009 + 0.014 * abs(sin(i * 1.03)))
        - up
        * (
            0.013
            + 0.033 * abs(sin(i * 7.03)) * ease((pi - 0.83 - abs(a - pi)))
            + 0.017 * (1 - cos(a))
        )
    )

    def curl(t):
        return arc(p, q, r, t) + (0.003 + 0.007 * t) * (
            tangent * sin(16 * t + i * 2.33) + d * cos(16 * t + i * 0.93)
        )

    locks(curl, 0.0146, rng.choice((0, 1, 1, 2, 2, 3)), 21)
# Narrow moustache above a steel-grey pointed beard.
for side in (-1, 1):
    for i in range(11):
        a = i / 10
        p = points[2] + forward * 0.003 - right * side * 0.003
        r = (
            points[61 if side < 0 else 291]
            + right * side * (0.008 + a * 0.006)
            - up * (0.007 * a + 0.003)
            + forward * 0.008
        )
        q = p.lerp(r, 0.48) + forward * (0.007 + 0.005 * a) + up * (0.005 - 0.008 * a)
        locks(
            lambda t: arc(p, q, r, t) + up * 0.0015 * sin(t * 9 + i * 0.55),
            0.0039,
            i % 4,
            18,
        )
    for i in range(28):
        u = i / 27
        p = loc(
            side * (0.004 + 0.079 * sin(pi * 0.5 * u)),
            0.073 - 0.059 * u**2,
            -0.059 + 0.039 * u,
        )
        r = p + V(
            (-0.009 * side, -0.003, -0.019 - 0.045 * (1 - u) + 0.009 * sin(5 * i))
        )
        locks(
            lambda t: p.lerp(r, t)
            + forward * 0.009 * sin(t * pi)
            + right * 0.003 * sin(13 * t + i),
            0.0056,
            i % 4,
            16,
        )
sphere(loc(0, 0.062, -0.081), (0.041, 0.019, 0.031), fibres[1], 15)
for i in range(21):
    p = loc(0.028 * sin(i * 7), 0.077 + 0.009 * cos(i * 5), -0.069)
    locks(
        lambda t: p
        + right * 0.003 * sin(t * 13 + i)
        - up * t * (0.058 + 0.008 * cos(4 * i))
        + forward * 0.008 * t,
        0.009,
        i % 4,
        18,
    )


# The lifted brim keeps the open section of the net clear of his eyes.
def brim(t, v):
    a = t * tau
    r = 0.081 + v * (0.147 + 0.005 * sin(a * 6))
    z = (
        0.101
        - 0.031 * v
        + 0.076 * cos(a) * v
        + 0.018 * sin(a) * v
        + 0.002 * cos(17 * a + v)
    )
    return loc(r * sin(a), r * cos(a) - 0.013, z)


cloth(brim, 69, 11, back, lambda t, v: px(309 + 15 * sin(t * tau * 4), 36 + 6 * v))
b.grid("Hat lining", lambda t, v: brim(t, v) - Z * 0.007, 69, 8, knot)
tube(lambda t: brim(t, 1) - Z * 0.004, 0.006, hemp, 78)
for i in range(39):
    tube(lambda t: brim((i + t * 0.267) / 39, 0.943 + 0.091 * t), 0.0027, linen, 4)


def crown(t, v):
    a = t * tau
    r = 0.106 - 0.028 * v + 0.004 * cos(a * 9 + v * 3)
    return loc(
        r * sin(a), r * cos(a) - 0.014, 0.089 + 0.074 * v + 0.0028 * sin(7 * a + v)
    )


cloth(crown, 47, 11, back, lambda t, v: px(309 + 14 * sin(3 * t * tau), 29 - 16 * v))
b.grid("Hat top", lambda t, v: crown(t, 1).lerp(loc(0, -0.014, 0.165), v), 47, 7, knot)
for i in range(2):
    tube(lambda t: crown(t, 0.31 + 0.147 * i), 0.008, knot if i == 0 else hemp, 43)


# Linked gauze. Keep the central window empty so that the gaze and
# jaw silhouette remain legible even at courtyard scale.
def veil(t, v):
    a = 0.621 + (tau - 1.242) * t
    p = brim(a / tau, 1)
    q = V((0.242 * sin(a), -0.221 * cos(a), 1.477 + 0.018 * cos(5 * a)))
    r = V(
        (
            0.177 * sin(a) - 0.057 * cos(a),
            -0.188 * cos(a) - 0.067,
            1.395 - 0.182 * cos(a) + 0.021 * sin(7 * a),
        )
    )
    return (
        arc(p, q, r, v)
        + X * 0.007 * sin(11 * v + 4 * a)
        + Y * 0.011 * sin(17 * v + 5 * a)
    )


b.bone = "Veil.1"
for i in range(47):
    tube(
        lambda t: veil(i / 46, t),
        0.00112 if i % 5 else 0.00211,
        gauze if i % 5 == 0 else cord,
        18,
    )
    if i % 2:
        drop(veil(i / 46, rng.uniform(0.164, 0.943)), rng.uniform(0.0031, 0.0061))
for i in range(15):
    tube(lambda t: veil(t, (i + 0.156 * sin(tau * 9 * t)) / 15), 0.00089, cord, 87)
for i in range(42):
    tube(lambda t: veil((i + t * 4) / 46, t), 0.00077, cord, 17)
for i in (0, 1):
    tube(lambda t: veil(i, t), 0.0036, linen, 27)
tube(lambda t: veil(t, 1), 0.0038, hemp, 68)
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
            (390 if side > 0 else 253) + 9 * sin(t * tau),
            (595 if side > 0 else 581) - 26 * v,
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
            0.068
            - 0.013 * v
            + 0.008 * cos(7 * a + v * 4)
            + 0.008 * cos(v * 29 + 4 * sin(a)) * (1 - v)
        )
        return p + V((r * sin(a), -(r + 0.003) * cos(a), 0.017 * sin(a * 3 + v * 8)))

    cloth(
        boot,
        41,
        29,
        back,
        lambda t, v: px((383 if side > 0 else 230) + 8 * sin(t * tau), (563 - 97 * v)),
    )

    for sign in (-1, 1):

        def strip(t, v):
            u = 0.313 + t * 3.271 * sign
            return boot(u, 0.043 + 0.711 * t + 0.029 * v) + V(
                (0.003 * sin(tau * u), -0.003 * cos(tau * u), 0)
            )

        b.grid("Crossing laces", strip, 81, 3, worn if sign > 0 else knot)
        tube(lambda t: strip(t, 1), 0.0024, hemp, 72)
    for i in range(4):
        tube(
            lambda t: boot(t, 0.709 + 0.051 * i + 0.037 * sin(7 * t + i)),
            0.008,
            knot if i % 2 == 0 else worn,
            36,
        )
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
        leg, 44, 27, front, lambda t, v: px(270 + 14 * sin(t * tau + v), 444 - 88 * v)
    )
    b.grid("Turnup", lambda t, v: leg(t, 0).lerp(h.lerp(k, 0.65), v), 44, 4, knot)
    for j in (0, 0.046):
        tube(lambda t: leg(t, j), 0.006, knot, 47)
    for i in range(19):
        tube(lambda t: leg((i + 0.37 * t) / 19, 0.108 + 0.014 * t), 0.00184, hemp, 4)
b.bone = "Root"
sphere(hip, (0.171, 0.148, 0.161), night, 23)
b.bone = "Spine"


def shirt(a, v):
    z, w, d = [
        (1.034, 0.193, 0.164),
        (1.118, 0.169, 0.145),
        (1.17, 0.161, 0.134),
        (1.208, 0.169, 0.145),
        (1.257, 0.176, 0.151),
        (1.305, 0.197, 0.153),
        (1.378, 0.207, 0.136),
        (1.427, 0.214, 0.133),
        (1.477, 0.198, 0.111),
        (1.509, 0.146, 0.093),
        (1.537, 0.082, 0.072),
    ][round(v * 10)]
    r = (
        0.006 * cos(13 * a + 5 * v)
        + 0.007 * cos(16 * a - v * 2)
        + 0.008 * sin(21 * v + 2 * sin(5 * a))
    )
    return V(((w + r) * sin(a), -(d + r) * cos(a), z + 0.007 * cos(5 * a - 7 * v)))


cloth(
    lambda t, v: shirt(t * tau, v),
    88,
    10,
    back,
    lambda t, v: px(322 + 25 * sin(25 * t + v), 216 - 80 * v),
)
b.grid("Lining", lambda t, v: shirt(t * tau, 0).lerp(hip, v), 88, 4, knot)
b.grid(
    "Collar facing",
    lambda t, v: shirt(t * tau, 1).lerp(V((0.005, -0.009, 1.535)), v),
    88,
    4,
    knot,
)


def shawl(t, v):
    a = t * tau
    r = (
        0.144
        - 0.069 * v
        + 0.011 * sin(pi * v)
        + 0.009 * cos(7 * a + 2 * v)
        + 0.011 * sin(7 * pi * v + 2 * cos(a * 3))
    )
    return V(
        (
            r * sin(a),
            -0.023 - (r + 0.009) * cos(a),
            1.46
            + 0.134 * v
            - (1 - v) * (0.119 * abs(cos(a)) + 0.026 * cos(a))
            + 0.023 * sin(3 * a + v),
        )
    )


cloth(shawl, 66, 23, back, lambda t, v: px(304 + 16 * sin(13 * t + v), 161 - 52 * v))
for j in range(4):
    tube(lambda t: shawl(t, 0.271 * j + 0.051), 0.0069, hemp if j % 2 else knot, 64)


def scarf(t, v):
    x = 0.327 * v - 0.186 + 0.092 * (t - 0.5)
    return V(
        (
            x,
            -0.219 + 0.108 * v**4 + 0.012 * sin(14 * t + v * 4),
            1.093 + 0.433 * v + 0.027 * cos(6 * v + t) - 0.026 * t,
        )
    )


cloth(scarf, 14, 27, front, lambda t, v: px(290 + 6 * t, 171 + 11 * v))
for i in (0, 1):
    tube(lambda t: scarf(i, t), 0.0048, hemp, 21)
    for j in range(19):
        tube(
            lambda t: scarf(i + sin(14 * t + j) * 0.046, (j + t * 0.132) / 19)
            + X * (i - 0.5) * 0.031 * t,
            0.00181,
            hemp,
            7,
        )
for side in (-1, 1):

    def strap(t, v):
        a = pi + side * (-0.751 + 1.769 * v + 0.177 * t)
        return shirt(a, 0.211 + 0.702 * v) + V((sin(a), -cos(a), 0)) * (
            0.017 + 0.006 * side
        )

    cloth(strap, 7, 15, back, lambda t, v: px(277 + 7 * t, 141 + 8 * v))
    for i in (0, 1):
        tube(lambda t: strap(i, t), 0.0039, knot, 24)
        for j in range(11):
            tube(lambda t: strap(i, (j + 0.507 * t) / 11), 0.00199, hemp, 4)
    loop(strap(0.5, 0.31), X * 0.019, Z * 0.021, 0.0035, brass, 16)

    def strapfront(t, v):
        a = side * (0.647 + 0.439 * v + 0.153 * t)
        return shirt(a, 0.219 + 0.692 * v) + V((sin(a), -cos(a), 0)) * 0.023

    cloth(strapfront, 7, 13, back, lambda t, v: px(274 + 8 * t, 141 + 9 * v))
    tube(
        lambda t: arc(
            strap(0.514, 1), V((0.169 * side, 0, 1.583)), strapfront(0.524, 1), t
        ),
        0.0191,
        worn,
        13,
    )
    for j in range(7):
        sphere(strapfront(0.512, 0.093 + 0.127 * j), (0.005,) * 3, brass, 6)
# Overlapping coat skirts, left open at the knees. Longer tabs trail
# at the back where the hem is not worn thin from crouching.
for side in (-1, 1):
    s = "." + str(side)
    b.bone = "Coat" + s

    def coat(t, v):
        a = side * (0.148 + 0.411 * v + (pi - 0.129 - 0.387 * v) * t)
        r = 0.194 + 0.151 * v + 0.008 * sin(9 * a + 5 * v) + 0.011 * cos(17 * a - 4 * v)
        return V(
            (
                r * sin(a),
                -(r - 0.068 * v) * cos(a) - 0.051 * sin(v * pi),
                1.181 - v * (0.77 - 0.126 * cos(a) + 0.011 * sin(68 * t)),
            )
        )

    cloth(
        coat,
        57,
        18,
        back,
        lambda t, v: px(303 + 17 * sin(t * 19 + v * 5), 259 + 191 * v),
    )
    for j in range(5):

        def panel(t, v):
            a = side * (0.078 + 0.429 * v + 0.54 * j + 0.708 * t - 0.051 * v * j)
            r = (
                0.199
                + 0.165 * v
                + 0.008 * sin(9 * a + 5 * v)
                + 0.011 * cos(17 * a - 4 * v)
                + 0.012 * (j % 2)
            )
            length = (
                0.694
                + 0.061 * sin(j * 4 + side)
                - 0.152 * cos(a)
                + 0.039 * sin(t * 11 + j)
                + 0.021 * sin(37 * t + j)
            )
            return V(
                (
                    r * sin(a),
                    -(r - 0.072 * v) * cos(a) - 0.069 * sin(pi * v),
                    1.166 - length * v,
                )
            )

        cloth(
            panel,
            27,
            17,
            back if j % 2 else front,
            lambda t, v: px(
                (259 if j % 2 else 368) + 13 * sin(t * 4 + v), 276 + 115 * v
            ),
        )
        for k in (0, 1):
            tube(lambda t: panel(k, t), 0.0034, hemp if j % 2 else worn, 18)
        for i in range(12):
            q = panel((i + 0.3) / 12, 1)
            tube(
                lambda t: q
                + Z * (-0.006 - 0.041 * sin(i * 5 + j) ** 2) * t
                + X * 0.006 * sin(t * 9 + i) * t,
                0.00194,
                hemp,
                7,
            )
b.bone = "Root"
for j in range(2):

    def belt(t, v):
        a = t * tau
        return V(
            (
                0.21 * sin(a),
                -0.202 * cos(a),
                1.109 + 0.061 * v + 0.033 * j + 0.014 * cos(2 * a + j),
            )
        )

    cloth(belt, 66, 5, front, lambda t, v: px(336 + 6 * sin(14 * t), 228 + 8 * v))
    for k in (0, 1):
        tube(lambda t: belt(t, k), 0.0046, worn, 57)
    p = belt(0.062 * j, 0.496)
    loop(p - Y * 0.009, X * 0.031, Z * 0.031, 0.0048, brass, 17)
    tube(lambda t: p + X * (0.031 * t - 0.029) - Y * 0.011, 0.0036, brass, 7)
# A field basket and separate stitched half-flap.
b.bone = "Pack"


def basket(t, v):
    a = t * tau
    p = pack + V((-0.031 - 0.023 * v, -0.045 - 0.051 * v, -0.032 - 0.286 * v))
    r = 0.091 + 0.006 * cos(9 * a) + 0.008 * sin(v * pi) - 0.031 * v * v
    return p + V((r * sin(a), -(r + 0.012) * cos(a), 0.022 * sin(a)))


cloth(basket, 47, 18, front, lambda t, v: px(235 + 9 * sin(t * tau), 306 + 34 * v))
b.grid("Inside", lambda t, v: basket(t, 0).lerp(pack - Z * 0.139, v), 47, 5, night)
b.grid(
    "Base",
    lambda t, v: basket(t, 1).lerp(pack - Z * 0.29 - X * 0.043 - Y * 0.089, v),
    47,
    4,
    worn,
)
for i in range(14):
    tube(lambda t: basket(t, i / 14), 0.0031, hemp, 37)
for i in range(18):
    tube(lambda t: basket(i / 18, t), 0.0039, worn, 13)
tube(lambda t: basket(t, 0), 0.011, knot, 37)
for i in (-1, 1):
    tube(
        lambda t: arc(
            basket(i * 0.25, 0), pack + Z * 0.11, V((-0.163, -0.051, 1.17)), t
        ),
        0.012,
        worn,
        14,
    )
b.bone = "Spine"
b.grid(
    "Gathered collar", lambda t, v: shawl(t, 1).lerp(V((0, 0, 1.539)), v), 66, 4, knot
)
# Two loose ends under the sash and a pair of seal rings.
b.bone = "Root"
for i in range(2):

    def loose(t, v):
        a = -0.079 + 0.263 * t + 0.117 * i - 0.101 * v
        r = 0.212 + 0.091 * v + 0.013 * cos(t * 11 + 3 * v)
        return V(
            (
                r * sin(a),
                -r * cos(a),
                1.131 - v * (0.347 + 0.057 * i + 0.013 * cos(t * 24)),
            )
        )

    cloth(loose, 16, 15, front, lambda t, v: px(314 + 6 * t, 292 + 87 * v))
    tube(lambda t: loose(1, t), 0.0032, hemp, 18)
    loop(loose(0.51, 0.192), X * 0.017, Z * 0.016, 0.0038, copper, 17)
b.bone = "Root"
tube(
    lambda t: arc(scarf(0.49, 0), V((-0.226, -0.244, 1.051)), pack - Y * 0.061, t),
    0.016,
    knot,
    12,
)
loop(scarf(0.5, 0.053), X * 0.029, Z * 0.026, 0.0042, brass, 18)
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
        lambda t, v: px(385 + 11 * sin(t * tau), 129 + 26 * v),
    )
    b.bone = "Arm" + s
    axis = (e - a).normalized()
    across = axis.cross(Y).normalized()
    depth = axis.cross(across)

    def sleeve(t, v):
        u = t * tau
        r = (
            0.071
            + 0.014 * sin(pi * v)
            + 0.008 * sin(7 * u + v * 3)
            + 0.009 * cos(22 * v + 2 * sin(4 * u))
        )
        return a.lerp(e, -0.077 + 0.912 * v) + r * (across * sin(u) + depth * cos(u))

    cloth(
        sleeve,
        37,
        17,
        front,
        lambda t, v: px(389 + 9 * sin(t * tau + 2 * v), 132 + 47 * v),
    )
    b.grid(
        "Sleeve turn", lambda t, v: sleeve(t, 0).lerp(a - axis * 0.064, v), 37, 4, linen
    )
    b.grid("Sleeve hem", lambda t, v: sleeve(t, 1).lerp(e, v), 37, 4, knot)
    for i in range(2):
        tube(
            lambda t: sleeve(t, 0.156 + 0.788 * i), 0.0086, worn if i == 0 else hemp, 33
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
    tube(lambda t: a.lerp(e, t), 0.056, flesh, 14)
    b.bone = "Forearm" + s
    axis = (w - e).normalized()
    across = axis.cross(Y).normalized()
    depth = axis.cross(across)

    def forearm(t, v):
        u = t * tau
        r = 0.049 - 0.019 * v + 0.011 * sin(pi * v) + 0.0035 * sin(4 * u + v)
        return e.lerp(w, v) + r * (across * sin(u) + depth * cos(u))

    sphere(e, (0.052, 0.051, 0.053), flesh, 14)
    cloth(forearm, 31, 21, front, lambda t, v: px(215 + 5 * sin(tau * t), 168 + 13 * v))
    for j in range(6):
        tube(
            lambda t: forearm(t, 0.131 + 0.157 * j + 0.051 * cos(t * tau + j)),
            0.0063,
            knot if j % 2 else worn,
            31,
        )
    tube(lambda t: forearm(t, 0.96), 0.0082, brass if side > 0 else hemp, 28)
    b.bone = "Hand" + s
    rows = digits[side]
    sphere(w, (0.032, 0.031, 0.033), flesh, 17)
    if side < 0:
        sphere(grip + V((0.039, 0.009, -0.003)), (0.019, 0.032, 0.042), flesh, 16)
        sphere(grip + V((0.032, 0.019, -0.021)), (0.029, 0.027, 0.033), flesh, 15)
    else:

        def palm(t, v):
            u = t * tau
            return w + V(
                (
                    -0.006 * v + (0.031 + 0.014 * sin(v * 2.213)) * sin(u),
                    0.002 * v + (0.025 - 0.008 * v) * cos(u),
                    -(0.086 - 0.009 * sin(u) ** 2) * v,
                )
            )

        cloth(
            palm, 33, 12, front, lambda t, v: px(399 + 6 * sin(t * tau), 302 + 15 * v)
        )
        b.grid("Web", lambda t, v: palm(t, 1).lerp(w - Z * 0.081, v), 33, 3, flesh)
        for i in range(4):
            tube(
                lambda t: palm(
                    0.5 + (0.081 * (i - 1.5)) * (0.423 + 0.577 * t), 0.111 + 0.794 * t
                ),
                lambda t: 0.0021 * sin(pi * t),
                flesh,
                10,
            )
    for j, path in enumerate(rows):
        knuckle = path[0]
        tube(
            lambda t: w.lerp(knuckle, t),
            (0.014 if side > 0 else 0.018) if j else 0.022,
            flesh,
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

        radius = 0.0131 - 0.00071 * j
        tube(
            finger,
            lambda t: radius * (1 - 0.234 * t + 0.061 * cos(6 * pi * t)),
            flesh,
            17,
        )
        sphere(knuckle, (radius * 1.042,) * 3, flesh, 9)
        sphere(path[-1], (radius * 0.784,) * 3, flesh, 9)
        if j and side > 0:
            sphere(
                finger(0.901) - Y * radius * 0.469 - Z * radius * 0.471,
                (0.0054, 0.004, 0.0043),
                hemp,
                8,
            )
            for k in (0.343, 0.673):
                tube(
                    lambda t: finger(k) - Y * (radius * 0.928) + X * 0.011 * (t - 0.5),
                    0.0008,
                    knot,
                    5,
                )
        if j and side < 0:
            sphere(finger(0.927) - X * radius * 0.756, (0.002, 0.007, 0.005), hemp, 8)
# Copper coil held off the wrist by two leather bands and a brace.
b.bone = "Condenser"
a, e, w, c = arms[1]
axis = (w - e).normalized()
across = axis.cross(Y).normalized()
depth = axis.cross(across)


def coil(t):
    angle = 5.33 * tau * t
    r = 0.091 - 0.027 * t + 0.009 * sin(t * pi)
    return e.lerp(w, 0.043 + 0.848 * t) + r * (across * cos(angle) + depth * sin(angle))


tube(coil, 0.0107, copper, 157)
tube(lambda t: coil(t) + Z * 0.0065 - Y * 0.006, 0.00197, edge, 163)
for i in (0, 1):

    def band(t, v):
        angle = t * tau
        return e.lerp(w, 0.126 + 0.619 * i + 0.099 * v) + (0.063 - 0.014 * i) * (
            across * cos(angle) + depth * sin(angle)
        )

    b.grid("Cuff", band, 32, 5, knot)
    for k in (0, 1):
        tube(lambda t: band(t, k), 0.0036, brass, 32)
    tube(lambda t: band(0.004, 0.5).lerp(coil(0.188 + 0.562 * i), t), 0.0072, copper, 8)
    sphere(coil(0.188 + 0.562 * i), (0.014,) * 3, edge, 8)
for i in (0, 1):
    p = coil(i)
    q = spout if i else e + across * 0.106 + axis * 0.142
    tube(lambda t: arc(p, q + Z * 0.117 + X * 0.047, q, t), 0.0077, copper, 29)
    for j in range(2):
        loop(q + Z * 0.011 * j, X * 0.014, Y * 0.014, 0.0049, edge, 13)
p = e + across * 0.106 + axis * 0.142
tube(
    lambda t: p.lerp(spout + Z * 0.052, t) + X * 0.029 * sin(pi * t), 0.0069, copper, 17
)
# Curved glass, two specular streaks and a distinct water line.
# A clear opening between the neck and lip keeps silhouettes legible.
b.bone = "Bottle"
glass = material("Blue glass", (0.167, 0.249, 0.271))
glass.roughness = 0.119
glass.metallic = 0.428
water = material("Deep dew", (0.047, 0.198, 0.237))
water.roughness = 0.11


def flask(t, v):
    a = t * tau
    z, r = [
        (0, 0.016),
        (0.042, 0.016),
        (0.064, 0.026),
        (0.084, 0.048),
        (0.113, 0.056),
        (0.135, 0.052),
        (0.149, 0.042),
        (0.162, 0.023),
        (0.165, 0.0001),
    ][round(v * 8)]
    return spout + V((r * sin(a), -r * cos(a), -z))


for i, m in enumerate([glass, water]):
    b.grid("Reservoir", lambda t, v: flask(t, (i + v) / 2), 39, 4, m)
for i in (0, 1, 4, 6):
    tube(lambda t: flask(t, i / 8), 0.0044, copper if i != 4 else wet, 37)
for a0 in (0.059, -0.111):
    tube(
        lambda t: flask(a0 + 0.021 * sin(pi * t), 0.172 + 0.533 * t),
        lambda t: 0.0025 * sin(pi * t),
        highlight,
        18,
    )
# A forked, cane-supported dew trap. Tie the collection net to the
# three upper corners and to the pole just below the gripping hand.
b.bone = "Implement"
top = V((-0.514, -0.297, 1.953))
far = V((-0.791, -0.258, 1.869))
near = V((-0.462, -0.317, 1.749))
base = V((-0.425, -0.318, 1.336))
tail = V((-0.562, -0.368, 0.953))


def staff(t):
    if t < 0.75:
        u = t / 0.75
        return heel.lerp(grip, u) + V(
            (0.009 * sin(4 * pi * u), 0.007 * sin(5 * pi * u), 0)
        )
    return arc(grip, V((-0.436, -0.306, 1.737)), top, (t - 0.75) * 4)


tube(
    staff,
    lambda t: 0.016 + 0.003 * sin(t * 43) ** 2 + 0.003 * cos(t * 11) ** 2,
    wood,
    61,
)
for i in range(3):
    tube(
        lambda t: staff(t)
        + V((0.016 * sin(i * 2 + t * 8), 0.017 * cos(i * 2 + t * 8), 0)),
        0.0028,
        knot,
        44,
    )
for j in (0.023, 0.33, 0.611, 0.664, 0.704, 0.786, 0.883, 0.957, 0.99):
    for i in (-1, 0, 1):
        loop(
            staff(j + 0.004 * i), X * 0.021, Y * 0.021, 0.0045, worn if i else hemp, 17
        )
tube(lambda t: far.lerp(near, t), 0.0112, wood, 14)
tube(lambda t: arc(far, V((-0.603, -0.31, 1.853)), top, t), 0.0043, hemp, 17)
tube(lambda t: far.lerp(far + V((-0.019, 0, 0.047)), t), 0.011, wood, 7)
for j, p in enumerate([top, far, near, base]):
    sphere(p, (0.021,) * 3, knot, 11)
    for i in (-1, 1):
        loop(p + Z * 0.009 * i, X * 0.018, Y * 0.018, 0.0044, hemp, 13)
b.bone = "Sail"


def mesh(t, v):
    edge = arc(far, V((-0.699, -0.319, 1.364)), tail, v)
    pole = arc(near, base - X * 0.128, tail, v)
    return (
        edge.lerp(pole, t)
        - Z * (0.073 * sin(pi * t) * (1 - v))
        + Y
        * sin(pi * t)
        * (0.024 * sin(13 * v) + 0.018 * sin(17 * t) + 0.021)
        * sin(pi * v)
    )


def upper(t, v):
    return mesh(t, 0).lerp(arc(far, V((-0.603, -0.31, 1.853)), top, t), v)


for j in range(23):
    tube(lambda t: upper(j / 22, t), 0.00142, cord, 9)
for j in range(8):
    tube(lambda t: upper(t, j / 8), 0.00116, cord, 26)
for j in range(34):
    tube(lambda t: mesh(j / 33, t), 0.00117, cord, 39)
    if j % 3 == 0:
        for k in range(2):
            drop(mesh(j / 33, rng.uniform(0.037, 0.91)), 0.0043 + 0.0038 * rng.random())
for j in range(38):
    tube(lambda t: mesh(t, j / 38), 0.00093, cord, 30)
for i in (0, 1):
    tube(lambda t: mesh(i, t), 0.0032, hemp, 36)
    for j in range(14):
        p = mesh(i, 0.058 * j + 0.042)
        length = 0.017 + 0.087 * rng.random()
        tube(
            lambda t: p - Z * length * t + Y * 0.006 * sin(t * 6) * t, 0.00159, cord, 9
        )
        drop(p - Z * length + Y * 0.006 * sin(6), 0.0074)
# Sag from the pole down to the loose side. The long lower line
# finishes in a single dew bead that moves with the corner.
tube(
    lambda t: arc(base, base - X * 0.063 - Z * 0.073, mesh(0, 0.197), t),
    0.0041,
    hemp,
    28,
)
tube(lambda t: tail - Z * 0.102 * t, 0.00174, cord, 10)
drop(tail - Z * 0.102, 0.012)
# The middle bead clears the lens first. Smaller droplets run out
# along either side of the fan in the next few frames.
for i in range(11):
    b.bone = f"Dew.{i}"
    rad = 0.017 + 0.018 * sin(i * pi / 10)
    drop(hip, rad)
    tube(
        lambda t: hip + Y * 0.066 * t + X * 0.007 * sin(t * pi),
        lambda t: 0.411 * rad * (1 - t),
        wet,
        11,
    )
finish(body, rig, None)
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
    if name.startswith("Thigh"):
        s = name[5:]
        low = ease((legs[s][1].z + 0.093 - z) / 0.208)
        high = ease((z - 0.875) / 0.152)
        bind(v, {"Shin" + s: low, "Root": high, "Thigh" + s: 1 - high - low})
    elif name.startswith("Coat"):
        side = name[4:]
        foot = ease((1.176 - z) / 0.522)
        knee = ease((-y - 0.01) / 0.21) * ease((1.041 - z) / 0.299)
        bind(
            v,
            {
                "Root": 1 - foot,
                name: foot * (1 - knee * 0.49),
                "Thigh" + side: foot * knee * 0.49,
            },
        )
    elif name.startswith("Veil"):
        side = ease((x + 0.096) / 0.192)
        neck = ease((1.572 - z) / 0.238)
        lower = ease((1.725 - z) / 0.255)
        bind(
            v,
            {
                "Head": 1 - lower,
                "Spine": lower * neck,
                "Veil.1": side * lower * (1 - neck),
                "Veil.-1": (1 - side) * lower * (1 - neck),
            },
        )
    elif name == "Sail":
        flap = ease((1.814 - z) / 0.49)
        bind(v, {"Sail": flap, "Implement": 1 - flap})
    elif name == "Spine" and z > 1.533 and x * x + y * y < 0.006:
        f = ease((z - 1.533) / 0.083)
        bind(v, {"Head": f, "Spine": 1 - f})
    elif name == "Spine" and z < 1.307:
        f = ease((z - 1.112) / 0.183)
        bind(v, {"Root": 1 - f, "Spine": f})
counts = dict(Idle=114, Move=42, Attack=68, Hit=20, Victory=81, Yield=63)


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
    dry = sin(p) * (name == "Idle")
    test = beat("Idle", 0.021, 0.296, 0.456, 0.672)
    sky = beat("Idle", 0.491, 0.711, 0.764, 0.962)
    dip = beat("Attack", 0.013, 0.134, 0.194, 0.361)
    lift = beat("Attack", 0.119, 0.279, 0.312, 0.467)
    wave = beat("Attack", 0.293, 0.451, 0.483, 0.667)
    fall = beat("Attack", 0.466, 0.604, 0.659, 0.819)
    recoil = beat("Attack", 0.647, 0.813, 0.859, 0.986)
    pain = beat("Hit", 0.014, 0.208, 0.273, 0.611)
    fold = beat("Hit", 0.188, 0.492, 0.598, 0.947)
    show = beat("Victory", 0.074, 0.327, 0.509, 0.719)
    measure = beat("Victory", 0.218, 0.399, 0.441, 0.588)
    bow = beat("Victory", 0.51, 0.724, 0.758, 0.881)
    proud = beat("Victory", 0.713, 0.989)
    quit = beat("Yield", 0.041, 0.456)
    lean = beat("Yield", 0.244, 0.974)
    shift = V(
        (
            0.039 * pace
            - 0.014 * dry
            + 0.022 * test
            - 0.027 * sky
            - 0.071 * dip
            - 0.024 * lift
            + 0.026 * wave
            - 0.031 * fall
            - 0.058 * recoil
            - 0.074 * pain
            - 0.056 * fold
            + 0.016 * show
            - 0.041 * bow
            - 0.041 * quit
            - 0.062 * lean,
            -0.012 * dry
            - 0.026 * test
            + 0.021 * sky
            - 0.051 * dip
            + 0.054 * lift
            - 0.157 * wave
            - 0.099 * fall
            + 0.013 * recoil
            + 0.071 * pain
            - 0.032 * fold
            - 0.024 * show
            - 0.074 * bow
            - 0.021 * quit
            - 0.118 * lean,
            -0.023 * pace**2
            + 0.006 * dry
            - 0.019 * test
            - 0.061 * dip
            - 0.032 * lift
            - 0.054 * wave
            - 0.046 * fall
            - 0.032 * recoil
            - 0.037 * pain
            - 0.084 * fold
            - 0.029 * show
            - 0.047 * bow
            - 0.043 * quit
            - 0.128 * lean,
        )
    )
    yaw = (
        -0.107 * pace
        + 0.062 * dry
        - 0.204 * test
        + 0.173 * sky
        - 0.149 * dip
        + 0.28 * lift
        - 0.419 * wave
        - 0.229 * fall
        + 0.139 * recoil
        + 0.319 * pain
        - 0.208 * fold
        - 0.245 * show
        + 0.102 * bow
        + 0.197 * proud
        + 0.143 * quit
        - 0.136 * lean
    )
    bend = (
        0.026 * pace**2
        - 0.019 * dry
        + 0.119 * test
        - 0.099 * sky
        + 0.162 * dip
        - 0.093 * lift
        + 0.153 * wave
        + 0.063 * fall
        - 0.042 * recoil
        - 0.171 * pain
        + 0.192 * fold
        + 0.099 * show
        - 0.181 * measure
        + 0.193 * bow
        - 0.074 * proud
        + 0.136 * quit
        + 0.183 * lean
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, bend)
        @ Q(
            Y,
            0.038 * pace
            + 0.046 * test
            - 0.087 * dip
            + 0.093 * lift
            + 0.039 * wave
            - 0.074 * fall
            - 0.082 * recoil
            - 0.149 * pain
            - 0.134 * fold
            + 0.088 * show
            - 0.163 * bow
            - 0.084 * quit
            - 0.09 * lean,
        )
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.86 * yaw
            + 0.353 * test
            - 0.514 * sky
            - 0.327 * dip
            - 0.13 * lift
            - 0.211 * wave
            - 0.394 * fall
            - 0.278 * pain
            - 0.381 * fold
            + 0.241 * show
            - 0.264 * bow
            + 0.171 * proud
            - 0.327 * quit
            - 0.23 * lean,
        )
        @ Q(
            X,
            0.021 * pace
            + 0.031 * dry
            + 0.457 * test
            - 0.194 * sky
            + 0.276 * dip
            - 0.059 * lift
            + 0.089 * wave
            + 0.152 * fall
            + 0.013 * recoil
            - 0.212 * pain
            + 0.241 * fold
            + 0.282 * show
            - 0.247 * measure
            + 0.371 * bow
            - 0.088 * proud
            + 0.164 * quit
            + 0.212 * lean,
        )
        @ Q(
            Y,
            -0.189 * test
            + 0.121 * sky
            - 0.094 * dip
            + 0.113 * lift
            - 0.142 * wave
            + 0.086 * fall
            + 0.213 * pain
            - 0.134 * fold
            + 0.158 * show
            - 0.129 * bow
            + 0.121 * lean,
        ),
    )
    key(
        "Pack",
        Q(
            Y,
            0.094 * pace
            - 0.153 * dip
            + 0.087 * lift
            - 0.126 * wave
            + 0.173 * fall
            - 0.069 * recoil
            + 0.131 * pain
            + 0.167 * fold
            + 0.074 * bow
            - 0.155 * lean,
        )
        @ Q(
            X,
            -0.107 * pace**2
            - 0.184 * dip
            - 0.265 * wave
            - 0.156 * fall
            - 0.194 * pain
            - 0.273 * fold
            - 0.141 * bow
            - 0.379 * lean,
        ),
    )
    for side in (-1, 1):
        s = "." + str(side)
        a, k, h = legs[s]
        step = beat("Attack", 0.182, 0.414, 0.673, 0.94) if side > 0 else 0
        target = (
            h
            + Y * (0.133 * side * walk * cos(p) - 0.216 * step)
            + Z * (0.076 * max(0, side * pace) ** 2 + 0.344 * step * (1 - step))
        )
        upper, lower, ext = solve(a, k, h, target - a - shift)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted())
        key(
            "Coat" + s,
            Q(
                X,
                0.117 * side * cos(p) * walk
                - 0.191 * step
                + 0.021 * sky
                - 0.079 * dip
                + 0.112 * wave
                + 0.074 * fall
                - 0.151 * pain
                - 0.099 * fold
                - 0.131 * bow
                - 0.151 * lean,
            )
            @ Q(
                Y,
                -side
                * (
                    0.042 * abs(pace)
                    + 0.043 * dip
                    + 0.031 * wave
                    + 0.048 * pain
                    + 0.074 * lean
                ),
            ),
            Z * 0.077 * lean,
        )
        key(
            "Veil" + s,
            Q(
                Y,
                0.067 * pace
                + 0.037 * dry
                + 0.074 * test
                - 0.064 * sky
                - 0.106 * dip
                + 0.129 * lift
                - 0.142 * wave
                + 0.158 * fall
                - 0.13 * recoil
                - 0.182 * pain
                + 0.086 * fold
                + 0.119 * show
                - 0.157 * measure
                - 0.104 * bow
                + 0.174 * lean,
            )
            @ Q(
                X,
                -0.043 * dry
                - 0.007 * pace**2
                - 0.101 * test
                + 0.092 * sky
                - 0.074 * dip
                + 0.118 * lift
                - 0.217 * wave
                + 0.131 * fall
                - 0.053 * recoil
                + 0.192 * pain
                - 0.173 * fold
                - 0.111 * show
                + 0.133 * measure
                - 0.183 * bow
                - 0.119 * lean,
            ),
        )
    # World-space grip on the dew trap. Its cane tip only leaves the
    # ground when the actor is walking. The lower corners lag the rod.
    a, e, w, c = arms[-1]
    shoulder = hip + shift + spine @ (a - hip)
    pole = Q(
        X,
        0.023 * pace
        + 0.019 * test
        - 0.014 * sky
        + 0.017 * dip
        - 0.021 * lift
        + 0.025 * wave
        + 0.012 * fall
        - 0.018 * recoil
        - 0.026 * pain
        + 0.029 * fold
        + 0.011 * show
        + 0.038 * bow
        + 0.048 * lean,
    ) @ Q(
        Y,
        0.027 * walk * cos(p)
        - 0.026 * sky
        + 0.017 * dip
        - 0.017 * lift
        - 0.016 * wave
        + 0.041 * fall
        - 0.014 * pain
        + 0.016 * fold
        - 0.034 * show
        + 0.014 * bow
        - 0.011 * lean,
    )
    base = heel + Y * 0.121 * pace + Z * (0.112 * walk + 0.005 * pace * pace)
    target = base + pole @ (w - heel)
    upper, lower, ext = solve(a, e, w, spine.inverted() @ (target - shoulder))
    key("Arm.-1", upper, ext)
    key("Forearm.-1", upper.inverted() @ lower)
    key("Hand.-1", (spine @ lower).inverted() @ pole)
    key("Implement")
    key(
        "Sail",
        Q(
            X,
            0.124 * walk * cos(p)
            + 0.062 * dry
            + 0.079 * test
            - 0.183 * sky
            + 0.148 * dip
            - 0.113 * lift
            + 0.19 * wave
            - 0.115 * fall
            + 0.108 * recoil
            - 0.143 * pain
            + 0.175 * fold
            + 0.096 * show
            - 0.181 * bow
            + 0.195 * lean,
        ),
    )
    for j, label in enumerate(names):
        key(
            label + ".-1",
            Q(
                Z,
                -0.025 * pace
                + 0.037 * dry
                - 0.056 * dip
                - 0.032 * wave
                - 0.039 * pain
                - 0.059 * show
                - 0.041 * lean,
            ),
        )
    # Lift the condenser, push it ahead of the body, then allow the
    # suspended bottle to swing independently about its upper ring.
    a, e, w, c = arms[1]
    shoulder = hip + shift + spine @ (a - hip)
    local = w + V(
        (
            0.019 * pace
            - 0.166 * test
            + 0.079 * sky
            - 0.112 * dip
            + 0.124 * lift
            - 0.227 * wave
            - 0.17 * fall
            + 0.103 * recoil
            + 0.109 * pain
            - 0.191 * fold
            - 0.176 * show
            - 0.034 * measure
            + 0.033 * bow
            + 0.093 * proud
            - 0.156 * quit
            + 0.101 * lean,
            0.081 * walk * cos(p)
            - 0.167 * test
            - 0.036 * sky
            - 0.087 * dip
            + 0.032 * lift
            - 0.327 * wave
            - 0.158 * fall
            - 0.031 * recoil
            - 0.123 * pain
            - 0.144 * fold
            - 0.214 * show
            + 0.078 * measure
            - 0.043 * bow
            - 0.111 * proud
            - 0.171 * quit
            + 0.093 * lean,
            0.021 * walk
            + 0.028 * abs(pace)
            + 0.018 * dry
            + 0.196 * test
            + 0.106 * sky
            + 0.066 * dip
            + 0.461 * lift
            + 0.381 * wave
            + 0.239 * fall
            + 0.113 * recoil
            + 0.216 * pain
            + 0.283 * fold
            + 0.413 * show
            + 0.149 * measure
            + 0.117 * bow
            + 0.086 * proud
            + 0.211 * quit
            + 0.068 * lean,
        )
    )
    upper, lower, ext = solve(a, e, w, local - a)
    key("Arm.1", upper, ext)
    key("Forearm.1", upper.inverted() @ lower)
    key(
        "Hand.1",
        Q(
            Y,
            0.101 * pace
            + 0.214 * test
            - 0.327 * lift
            + 0.561 * wave
            - 0.36 * fall
            + 0.131 * recoil
            - 0.192 * pain
            + 0.313 * fold
            + 0.284 * show
            - 0.261 * measure
            - 0.34 * bow
            - 0.236 * lean,
        )
        @ Q(
            X,
            -0.23 * dip
            - 0.19 * lift
            + 0.32 * wave
            - 0.176 * fall
            - 0.124 * recoil
            + 0.291 * pain
            + 0.089 * show
            - 0.33 * bow
            - 0.257 * lean,
        ),
    )
    key("Condenser")
    for j, label in enumerate(names):
        key(
            label + ".1",
            Q(
                X,
                (
                    0.131 * pace
                    + 0.083 * dry
                    + 0.279 * test
                    + 0.234 * dip
                    + 0.414 * lift
                    - 0.277 * wave
                    + 0.019 * fall
                    + 0.352 * recoil
                    - 0.158 * pain
                    + 0.351 * fold
                    + 0.181 * show
                    - 0.226 * measure
                    - 0.206 * proud
                    + 0.289 * quit
                    - 0.159 * lean
                )
                * (0.527 + j * 0.131),
            ),
        )
    bottle = Q(
        X,
        -0.211 * pace
        - 0.109 * dry
        - 0.247 * test
        + 0.166 * sky
        - 0.326 * dip
        + 0.478 * lift
        - 1.166 * wave
        + 0.178 * fall
        + 0.286 * recoil
        - 0.452 * pain
        + 0.341 * fold
        - 0.293 * show
        + 0.247 * measure
        - 0.228 * bow
        - 0.373 * lean,
    ) @ Q(
        Y,
        0.213 * pace
        + 0.135 * dry
        - 0.169 * test
        + 0.203 * dip
        - 0.493 * lift
        + 0.257 * wave
        - 0.361 * fall
        + 0.322 * recoil
        + 0.233 * pain
        - 0.219 * fold
        - 0.253 * show
        + 0.41 * measure
        + 0.271 * bow
        - 0.193 * lean,
    )
    key("Bottle", (spine @ lower).inverted() @ bottle)
    wrist = shoulder + spine @ (local - a)
    source = wrist + spine @ lower @ (spout - w) - bottle @ Z * 0.105
    for i in range(11):
        u = (i - 5) / 5
        offset = (29.5 + 1.97 * abs(u)) / 68
        crest = (38 + 1.11 * abs(u)) / 68
        launch = ease((t - offset) / (crest - offset))
        # Finish the forward travel at contact and split sideways.
        slide = ease((t - crest) / 0.225)
        visible = beat("Attack", offset, offset + 0.032, crest + 0.128, crest + 0.218)
        if visible:
            target = V(
                (
                    0.282 * u,
                    -1.549 + 0.214 * u * u,
                    1.093 + 0.147 * u + 0.118 * cos(2.4 * u),
                )
            )
            pos = (
                source.lerp(target, launch)
                + Z * 0.125 * sin(pi * launch)
                + V((0.281 * u * slide, 0.129 * slide, -0.86 * slide))
            )
        else:
            pos = hip
        id0 = f"Dew.{i}"
        key(
            id0,
            Q(Z, 1.553 * u * slide if visible else 0)
            @ Q(X, 1.2 * slide if visible else 0),
            pos - hip - shift,
        )
        bone = rig.pose.bones[id0]
        bone.scale = V((1, 1, 1)) * max(0.0001, visible)
        bone.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
