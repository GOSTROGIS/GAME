"""Ysol Knot, bell-rope tester. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
import bmesh
from pathlib import Path
from math import sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/ysol_knot"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Ysol Knot" and len(body.data.vertices) == 23128
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj != body:
        bpy.data.objects.remove(obj, do_unlink=True)


def ease(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)


hip = V((0, 0.006, 1.02))
face = V((0.003, -0.015, 1.706))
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
    ankle = V((side * 0.249, side * 0.059, 0.125))
    start = hip + X * 0.109 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.121
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)


arms = {}
names = ["Thumb", "Index", "Middle", "Ring", "Little"]
digits = {}
grip = V((-0.383, -0.298, 1.588))
# Running eye above the bare hand; the knotted fall below it
# hinges every 12 cm. The bell itself stays in the abbey.
for side in (-1, 1):
    s = "." + str(side)
    if side < 0:
        a, e, w = (
            V((-0.19, 0.014, 1.455)),
            V((-0.434, -0.134, 1.329)),
            grip + V((-0.054, 0.021, -0.091)),
        )
        # Preserve the portrait's finger heights, wrap the finger
        # pads around the back of the hawser in three dimensions.
        lmhand = json.loads((source / "hand-landmarks.json").read_text())[str(side)]
        rows = [
            [
                grip + V(offset)
                for offset in [
                    (-0.042, 0.021, -0.031),
                    (-0.019, 0.044, 0.013),
                    (0.021, 0.035, 0.04),
                    (0.041, 0.004, 0.042),
                ]
            ]
        ]
        for i in range(4):
            path = []
            for j, angle in enumerate([-1.31, -0.141, 0.801, 1.911]):
                x, y, d = lmhand[5 + i * 4 + j]
                z = (
                    0.034
                    - 0.023 * i
                    - 0.004 * j
                    + 0.005 * sin(j * 1.5 + i * 0.377)
                    + 0.001 * (81 + 6 * i - y * 627)
                )
                path.append(
                    grip
                    + V(
                        (
                            (0.044 - 0.001 * i) * sin(angle - 0.055 * i),
                            -(0.043 - 0.00074 * i) * cos(angle - 0.055 * i),
                            z,
                        )
                    )
                )
            rows.append(path)
        digits[side] = rows
    else:
        a, e, w = (
            V((0.198, -0.006, 1.484)),
            V((0.336, -0.087, 1.241)),
            V((0.398, -0.209, 1.029)),
        )
        rows = []
        for j in range(5):
            q = V(((j - 2.5) * 0.023, -0.009, 0.009 * abs(j - 2)))
            if j == 0:
                rows.append(
                    [
                        w + V(o)
                        for o in [
                            (-0.025, 0.004, -0.016),
                            (-0.051, -0.003, -0.044),
                            (-0.064, 0.014, -0.078),
                            (-0.067, 0.026, -0.103),
                        ]
                    ]
                )
            else:
                rows.append(
                    [
                        w
                        + q
                        + V(
                            (
                                0.017 + (j - 2.5) * 0.032 * t,
                                -0.027 + 0.041 * t * t,
                                -0.096 - (0.098 - 0.011 * abs(j - 2)) * t,
                            )
                        )
                        for t in (0, 0.374, 0.721, 1)
                    ]
                )
        digits[side] = rows
    c = digits[side][2][0]
    arms[side] = a, e, w, c
    joint("Arm" + s, a, e, "Spine")
    joint("Forearm" + s, e, w, "Arm" + s)
    joint("Hand" + s, w, c, "Forearm" + s)
    for name, points in zip(names, digits[side]):
        joint(name + s, points[0], points[-1], "Hand" + s)
    joint(
        "Panel" + s, hip + X * 0.091 * side, hip + X * 0.249 * side - Z * 0.829, "Root"
    )
joint("Implement", grip, grip + Z * 0.232, "Hand.-1")
for i in range(7):
    joint(
        f"Fall.{i}",
        grip - Z * (0.06 + 0.12 * i),
        grip - Z * (0.18 + 0.12 * i),
        f"Fall.{i-1}" if i else "Implement",
    )
joint("Sash", V((0.122, -0.212, 1.158)), V((0.075, -0.263, 0.542)), "Root")
joint("Locks", face + Y * 0.111, face + Y * 0.187 - Z * 0.042, "Head")
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(571)
front = paint("Abbey", folder / "march-concepts/ysol_knot.webp")
back = paint("Nave", folder / "march-back-paintings/ysol_knot-rear.webp")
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
flesh = material("Windburn", (0.194, 0.093, 0.057))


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
    n = max(3, round((0.512 if hair else 0.677) * n))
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
    d = (v - mid) * 2.32
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x *= 1.002 - 0.153 * ease((-z - 0.038) / 0.041)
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
        "ysol_knot",
        rig,
        b,
        front,
        face,
        0.456,
        -0.211,
        1,
        False,
        0.572,
        0.00486,
        landmarks=coords,
    )
for name, rgb, rough in [
    ("Warm sclera", (0.202, 0.137, 0.095), 0.72),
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
    x = 0.083 * sin(a) * (1 - 0.078 * max(0, -cos(a)))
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
x = 310 - 14 * np.sin(a) * np.cos(r * pi / 2) + 4 * np.sin(5 * v + a) * np.sin(v * pi)
z = 45 - 13 * np.cos(a) * np.cos(r * pi / 2) + 2 * np.sin(10 * a + 7 * v) * (1 - r)
rear = plate(front)(x, z)
# Retain the muted shading of the cheeks, without carrying
# highlights in the portrait into long stripes across the crown.
rng0 = np.random.default_rng(229)
noise = rng0.normal(1, 0.065, (height, width, 1))
tone = 0.53 + 0.45 * np.cos(a) * np.cos(r * pi * 0.5) + 0.14 * r
reddening = 0.025 * np.sin(19 * t + 7 * v) * np.cos(a * 3 - 31 * v)
side = np.array([0.151, 0.077, 0.049]) * (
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

    tube(brow, lambda t: 0.0004 + 0.0024 * sin(2.92 * t), umber, 21)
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
    d = 0.456 * f
    upper = ease((v - 0.764) / 0.236)
    ridges = (
        0.009
        * sin(pi * v) ** 2
        * (max(0, cos(abs((a + pi) % tau - pi) - (0.173 + 1.466 * v)))) ** 27
    )
    r = 0.048 + 0.061 * (1 - v) ** 2 + 0.009 * f - 0.031 * upper + ridges
    front = (r + 0.005) * cos(a)
    return V(
        (
            0.009 * f + r * sin(a) * cos(d) + front * sin(d),
            -0.023 * f + r * sin(a) * sin(d) - front * cos(d) + 0.014 * (1 - v),
            1.445 + 0.278 * v,
        )
    )


cloth(neck, 60, 31, front, lambda t, v: px(301 + 4 * cos(t * tau + v), 101 - 29 * v))
# Coat an offset ellipsoid down to the temples. Reserve a high
# widow's peak for the silver forelock and draw the darker strands
# down to an off-centre bun behind the left ear.
b.bone = "Head"
hair = [
    material("Smoked oak " + str(i), rgb)
    for i, rgb in enumerate(
        [
            (0.017, 0.009, 0.006),
            (0.028, 0.014, 0.009),
            (0.041, 0.023, 0.015),
            (0.085, 0.061, 0.046),
            (0.171, 0.148, 0.129),
            (0.302, 0.282, 0.259),
        ]
    )
]


def cap(a, v, offset=0):
    p = v * (1.891 - 0.923 * cos(a) + 0.066 * cos(6 * a) + 0.071 * sin(3 * a))
    return loc(
        (0.1 + offset) * sin(a) * sin(p),
        (0.104 + offset) * cos(a) * sin(p) - 0.009,
        0.016 + (0.112 + offset) * cos(p),
    )


b.grid("Swept hair", lambda t, v: cap(t * tau, v), 56, 19, hair[0])
bun = loc(-0.029, -0.134, -0.011)


def arc(p, q, r, u):
    return p.lerp(q, u).lerp(q.lerp(r, u), u)


for side in (-1, 1):
    for i in range(31):
        u = i / 30
        a = side * (0.012 + 1.94 * u + 0.041 * sin(33 * i))
        start = cap(a, 1)

        def lock(t):
            if t <= 0.763:
                x = t / 0.763
                v = 1 - (0.883 - 0.837 * u) * sin(pi * x * 0.8)
                p = cap(a + (side * 3.04 - a) * x, v, 0.008 + 0.006 * sin(x * pi))
            else:
                p = arc(
                    lock(0.763),
                    loc(0.035 * side, -0.146, 0.023 - 0.073 * u),
                    bun,
                    (t - 0.763) / 0.237,
                )
            return (
                p
                + Z * 0.005 * sin(23 * t + i * 0.74)
                + right * 0.005 * sin(17 * t + i * 8)
            )

        tube(
            lock, lambda t: 0.0038 + 0.009 * (sin(pi * t) ** 2) ** 0.25, hair[i % 3], 38
        )
        for j in range(2):
            offset = V((rng.uniform(-0.003, 0.003), 0.001, rng.uniform(0.004, 0.01)))
            tone = (
                4 + j if (i < 12 and i % 5 == 0) else rng.choice([0, 1, 2, 2, 3, 3, 4])
            )
            tube(
                lambda t: lock(t) + offset + side * right * 0.004 * sin(23 * t + i),
                lambda t: 0.00035 + 0.00131 * sin(pi * t),
                hair[tone],
                41,
            )
    for i in range(10):
        p = cap((0.684 + 0.039 * i) * side, 0.893)
        q = loc(side * (0.067 + 0.003 * i), 0.061, -0.065 - 0.031 * cos(3 * i))

        def curl(t):
            return arc(p, loc(side * 0.085, 0.092, 0.033), q, t) + (
                0.008 + 0.0006 * i
            ) * sin(t * pi) * (
                right * side * cos(16 * t + i * 0.6) + forward * sin(t * 17 + i * 0.6)
            )

        tone = 4 if i in (2, 7) else 1 + i % 3
        tube(curl, lambda t: 0.00019 + 0.00247 * abs(1 - t) ** 0.72, hair[tone], 31)
b.bone = "Locks"
sphere(bun, (0.075, 0.098, 0.069), hair[0], 20)
for i in range(39):
    a = i * tau / 39
    radial = right * cos(a) + up * sin(a)
    tangent = up * cos(a) - right * sin(a)

    def coil(t):
        return (
            bun
            + radial * (0.014 + 0.061 * sin(t * pi) + 0.009 * cos(13 * t + 3 * a))
            + 0.029 * tangent * sin(9 * t + 3 * a)
            - forward * (0.081 * cos(pi * t))
        )

    tube(coil, 0.0098, hair[i % 3], 26)
    tube(lambda t: coil(t) + 0.01 * radial, 0.00148, hair[2 + i % 3], 28)
    if i % 3 == 0:
        tube(
            lambda t: coil(t)
            + radial * (0.011 + 0.023 * sin(t * pi))
            + 0.021 * tangent * sin(t * 7 + i)
            - Z * 0.06 * t,
            0.00129,
            hair[3 if i % 2 else 1],
            39,
        )
for j in range(6):
    start = bun + right * (0.007 * j)
    tube(
        lambda t: start
        + 0.023 * right * sin(13 * t + j)
        - Z * (0.198 * t + 0.012 * sin(t * 23 + j))
        - forward * 0.036 * sin(5 * t),
        lambda t: 0.0038 * (1 - t),
        hair[1 + j % 4],
        29,
    )
loop(bun + forward * 0.054, right * 0.069, up * 0.064, 0.008, brass, 38)
b.bone = "Head"
# Fine wisps over the temples, falling across the cheek on the
# near side and tucked up behind the far ear.
for side in (-1, 1):
    for i in range(22):
        u = i / 21
        p = loc(side * (0.068 + 0.013 * u), 0.075 - 0.022 * u, 0.087 - 0.086 * u)
        q = loc(side * (0.108 + 0.014 * u), 0.049 - 0.063 * u, 0.063 - 0.052 * u)
        r = loc(side * (0.058 + 0.034 * u), -0.077, 0.065 - 0.067 * u)

        def sweep(t):
            return (
                arc(p, q, r, t)
                + Z * 0.0047 * sin(t * 12 + i * 0.31)
                + right * 0.003 * sin(21 * t + i)
            )

        tube(sweep, lambda t: 0.001 + 0.007 * sin(t * pi) ** 2, hair[i % 3], 27)
        tube(
            lambda t: sweep(t) + right * side * 0.004,
            0.00133,
            hair[3 + i % 3] if i % 3 else hair[0],
            31,
        )
        if i % 4 == 0:
            tube(
                lambda t: p
                + V(
                    (0.012 * sin(t * 8 + i), -0.018 * sin(9 * t + 0.45 * i), -0.122 * t)
                )
                + 0.012 * t * right * side,
                lambda t: 0.0022 * (1 - t),
                hair[2],
                27,
            )
for side in (-1, 1):
    for j in range(9):
        p = loc(side * (0.064 + 0.0016 * j), 0.071, 0.078)
        q = loc(side * 0.1, 0.083, 0.034)
        r = loc(side * 0.086, 0.035, 0.011 - 0.006 * j)
        tube(
            lambda t: arc(p, q, r, t) + right * 0.004 * sin(16 * t + j * 0.33),
            lambda t: 0.00021 + 0.00214 * sin(pi * t),
            hair[4 if j % 3 else 0],
            26,
        )
for side in (-1, 1):
    s = "." + str(side)
    a, k, h = legs[s]
    base = h - Z * 0.125
    b.bone = "Foot" + s
    thread = hemp

    def shoe(t, v):
        z, w, d, y = [
            (0, 0.076, 0.16, -0.067),
            (0.018, 0.079, 0.161, -0.067),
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
            (402 if side > 0 else 211) + 9 * sin(t * tau),
            (599 if side > 0 else 598) - 26 * v,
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
        front,
        lambda t, v: px((400 if side > 0 else 215) + 13 * sin(t * tau), (578 - 28 * v)),
    )

    for i in range(5):
        v = 0.069 + 0.043 * i
        for sign in (-1, 1):
            sphere(boot(sign * 0.069, v), (0.006, 0.006, 0.006), brass, 8)
            tube(
                lambda t: boot(sign * 0.069 * (1 - 2 * t), v + 0.039 * t) - Y * 0.003,
                0.0029,
                knot,
                11,
            )
    for j in range(3):
        tube(
            lambda t: boot(t, 0.279 + 0.042 * j + 0.036 * cos(t * tau + j)),
            0.006,
            knot,
            31,
        )
    for sign in (-1, 1):
        tube(
            lambda t: boot(0.079 * sign, 0.257)
            + X * sign * (0.046 * sin(pi * t))
            + Z * (0.024 * sin(t * tau) - 0.058 * t),
            0.0031,
            hemp,
            12,
        )
    sphere(k, (0.067, 0.075, 0.179), night, 16)
    b.bone = "Thigh" + s
    tube(lambda t: k.lerp(a, t), 0.083, night, 13)
linen = material("Flax", (0.302, 0.216, 0.156))
worn = material("Worn hide", (0.113, 0.052, 0.028))
red = material("Oxide", (0.064, 0.011, 0.012))
gold = material("Buckles", (0.312, 0.192, 0.11))
gold.metallic = 0.684
glove = material("Oxblood", (0.067, 0.023, 0.015))
b.bone = "Root"
sphere(hip, (0.179, 0.158, 0.182), night, 24)
# One continuous underskirt behind staggered strips of cloth. Move
# the folds with their respective knees; let the ragged ends trail.
b.bone = "Panel.1"


def kirtle(a, v, drop, f):
    k = drop * v
    r = (
        0.147
        + 0.289 * k
        + 0.013 * sin(19 * a + v * 4)
        + 0.008 * sin(7 * a + 4 * v)
        + 0.008 * cos(34 * a - 3 * v)
        + f
    )
    return V(
        (
            r * sin(a),
            -(r - 0.107 * k) * cos(a) - 0.052 * sin(pi * v),
            1.168 - k + 0.008 * sin(37 * a + v * 4),
        )
    )


cloth(
    lambda t, v: kirtle(t * tau, v, 0.908, 0.002),
    94,
    18,
    back,
    lambda t, v: px(267 + 15 * sin(t * tau * 8 + 4 * v), 264 + 241 * v),
)
for i in range(16):
    a = (i - 0.6) * tau / 16
    # Shadows peek through the laddered hem of each separate flag.
    drop = [
        0.714,
        0.566,
        0.679,
        0.859,
        0.763,
        0.893,
        0.801,
        0.87,
        0.761,
        0.824,
        0.761,
        0.822,
        0.865,
        0.634,
        0.884,
        0.611,
    ][i]
    x, y, w, h = [
        (259, 366, 12, 96),
        (288, 319, 12, 89),
        (361, 322, 6, 49),
        (289, 482, 15, 58),
        (247, 300, 6, 55),
        (288, 378, 10, 107),
    ][[0, 1, 2, 3, 1, 0, 1, 4, 0, 1, 2, 3, 3, 1, 2, 4][i]]

    def panel(t, v):
        u = a + 0.461 * t - 0.117 * sin(v * 2.12) + 0.043 * sin(a * 4) * v
        length = (
            drop
            + 0.031 * (t - 0.5)
            + 0.009 * cos(32 * t + i)
            + 0.011 * sin(56 * t + i)
            + 0.012 * sin(18 * t + i)
        )
        return kirtle(
            u, v, length, 0.021 + 0.017 * (i % 2) + 0.011 * sin(8 * t + 3 * v)
        )

    cloth(panel, 27, 14, front, lambda t, v: px(x + (t - 0.5) * w * 2, y + h * v))
    for j in range(11):
        start = panel((j + 0.21) / 11, 1)
        tube(
            lambda t: start
            + V(
                (
                    0.005 * sin(7 * t) * t,
                    0.004 * cos(13 * t + j) * t,
                    -(0.012 + 0.032 * sin(j * 0.541 + i) ** 2) * t,
                )
            ),
            lambda t: 0.00172 * (1 - 0.91 * t),
            hemp if j % 3 else linen,
            6,
        )
    for j in range(9):
        tube(
            lambda t: panel(0.075 + 0.014 * cos(pi * t), (0.061 + j + 0.467 * t) / 12),
            0.00161,
            hemp,
            4,
        )
    if i % 2:
        for j in range(2):
            p = panel(0.5, 0.168 + 0.099 * j)
            sphere(p, (0.008,) * 3, gold, 8)
b.bone = "Spine"


def vest(a, v):
    z, w, d = [
        (1.078, 0.185, 0.16),
        (1.125, 0.203, 0.176),
        (1.183, 0.17, 0.151),
        (1.213, 0.149, 0.131),
        (1.245, 0.157, 0.147),
        (1.289, 0.177, 0.151),
        (1.339, 0.184, 0.163),
        (1.388, 0.191, 0.162),
        (1.442, 0.19, 0.133),
        (1.494, 0.176, 0.105),
        (1.525, 0.099, 0.09),
    ][round(v * 10)]
    r = (
        0.005 * cos(a * 9 + 6 * v)
        + 0.005 * cos(19 * a - 3 * v)
        + 0.006 * sin(3 * a + v * 26)
    )
    return V(((w + r) * sin(a), -(d + r) * cos(a), z + 0.013 * sin(a + 5 * v)))


cloth(
    lambda t, v: vest(t * tau, v),
    95,
    10,
    back,
    lambda t, v: px(287 + 13 * sin(9 * t * tau + v), 209 - 68 * v),
)
b.grid("Turn", lambda t, v: vest(t * tau, 1).lerp(neck(t, 0.263), v), 60, 6, night)
b.grid("Facing", lambda t, v: vest(t * tau, 0).lerp(hip, v), 60, 6, night)
# Crossed straps on both sides with hand set rivets and dull buckles.
for side in (-1, 1):
    for rear in (0, pi):

        def brace(t, v):
            a = rear + side * (1.192 - 2.158 * v + 0.232 * (t - 0.5))
            return vest(a, v) + V((sin(a), -cos(a), 0)) * (0.017 + 0.009 * side)

        cloth(brace, 9, 10, back, lambda t, v: px(310 + 4 * t, 167 + 7 * v))
        for k in (0, 1):
            tube(lambda t: brace(k, t), 0.0032, worn, 23)
        for j in range(9):
            sphere(brace(0.224, 0.054 + 0.099 * j), (0.004,) * 3, gold, 7)
        for k in (0, 1):
            tube(
                lambda t: brace(k + 0.081 * (2 * k - 1), 0.33 + 0.127 * t),
                0.0046,
                gold,
                9,
            )
            tube(lambda t: brace(1.176 * t - 0.088, 0.33 + 0.127 * k), 0.0046, gold, 9)
for i in range(3):

    def wrap(t, v):
        a = t * tau
        r = 0.097 + 0.006 * i + 0.012 * sin(pi * v) + 0.007 * sin(a * 4 + 4 * v)
        return V(
            (
                sin(a) * r,
                -(r + 0.014) * cos(a) - 0.013,
                1.512 + 0.069 * v - 0.017 * i - 0.053 * cos(a) + 0.013 * sin(3 * a + i),
            )
        )

    cloth(
        wrap,
        54,
        12,
        front,
        lambda t, v: px(280 + 7 * sin(4 * t * tau), 119 + 8 * v + 3 * i),
    )
    tube(lambda t: wrap(t, 1), 0.0041, red if i % 2 else knot, 56)
sphere(V((-0.062, -0.148, 1.421)), (0.042, 0.035, 0.04), red, 15)
tube(
    lambda t: V((-0.066 - 0.067 * t, -0.146 - 0.027 * sin(t * pi), 1.426 - 0.141 * t)),
    lambda t: 0.022 - 0.021 * t,
    red,
    12,
)
for j in range(2):

    def belt(t, v):
        a = t * tau
        return V(
            (
                (0.178 + 0.011 * j) * sin(a),
                -(0.172 + 0.011 * j) * cos(a),
                1.18 + 0.036 * v + 0.031 * j - 0.037 * sin(a + j),
            )
        )

    cloth(belt, 68, 6, back, lambda t, v: px(320 + 9 * sin(t * tau), 202 + 6 * v))
    for k in (0, 1):
        tube(lambda t: belt(t, k), 0.0035, knot, 67)
    p = belt(0.051 * j, 0.5)
    loop(p - Y * 0.007, X * 0.019, Z * 0.023, 0.0041, gold, 19)
# Split gauntlet under loose gathered cuffs.
for side in (-1, 1):
    s = "." + str(side)
    a, e, w, c = arms[side]
    b.bone = "Spine"
    cloth(
        lambda t, v: a
        + V(
            (
                0.079 * sin(pi * v) * sin(t * tau),
                0.083 * sin(pi * v) * cos(t * tau),
                0.072 * cos(pi * v),
            )
        ),
        29,
        15,
        back,
        lambda t, v: px(364 + 9 * sin(t * tau), 129 + 21 * v),
    )
    b.bone = "Arm" + s
    axis = (e - a).normalized()
    across = axis.cross(Y).normalized()
    depth = axis.cross(across)

    def sleeve(t, v):
        u = t * tau
        r = (
            0.073
            + 0.013 * sin(pi * v)
            + 0.008 * sin(8 * u + v * 3)
            + 0.009 * cos(21 * v + 2 * sin(4 * u))
        )
        return a.lerp(e, -0.093 + 1.065 * v) + r * (across * sin(u) + depth * cos(u))

    cloth(
        sleeve,
        48,
        28,
        front,
        lambda t, v: px(377 + 22 * v + 11 * sin(t * tau + 2 * v), 124 + 55 * v),
    )
    b.grid(
        "Sleeve return",
        lambda t, v: sleeve(t, 0).lerp(a - axis * 0.083, v),
        46,
        5,
        linen,
    )
    b.grid("Sleeve lining", lambda t, v: sleeve(t, 1).lerp(e, v), 46, 5, hemp)
    tube(lambda t: sleeve(t, 0.073), 0.0071, hemp, 36)
    for j in range(3):
        tube(
            lambda t: sleeve(t, 0.726 + 0.078 * j + 0.038 * cos(11 * t + j)),
            0.0146,
            linen if j != 1 else hemp,
            46,
        )
    sphere(e, (0.048, 0.049, 0.049), flesh, 18)
    b.bone = "Forearm" + s
    axis = (w - e).normalized()
    across = axis.cross(Z).normalized()
    depth = axis.cross(across)

    def forearm(t, v):
        u = t * tau
        r = 0.049 - 0.021 * v + 0.009 * sin(pi * v) + 0.002 * sin(4 * u + v)
        return e.lerp(w, v) + r * (across * sin(u) + depth * cos(u))

    if side < 0:
        b.grid("Raised forearm", forearm, 39, 23, flesh)
    else:
        cloth(
            forearm,
            39,
            23,
            front,
            lambda t, v: px(407 + 11 * v + 7 * sin(t * tau), 212 + 28 * v),
        )
    if side > 0:

        def cuff(t, v):
            r = 0.009 + 0.006 * sin(v * 19 + 3 * cos(t * tau)) + 0.014 * (1 - v) ** 6
            return (
                forearm(t, 0.534 + 0.525 * v)
                + (across * sin(t * tau) + depth * cos(t * tau)) * r
            )

        cloth(
            cuff, 41, 19, front, lambda t, v: px(419 + 10 * sin(t * tau), 253 + 31 * v)
        )
        for j in range(4):
            tube(lambda t: cuff(t, j * 0.28), 0.0039, worn, 36)
            for k in range(2):
                sphere(
                    cuff(-0.017 + 0.091 * k, 0.102 + 0.24 * j), (0.0041,) * 3, brass, 7
                )
    else:
        for j in range(4):
            tube(
                lambda t: forearm(
                    0.147 * j + 0.021 * sin(t * 6 + j), 0.164 + 0.799 * t
                ),
                lambda t: 0.00119 * sin(t * pi),
                skin,
                15,
            )
nail = material("Horn", (0.253, 0.147, 0.096))
crease = material("Crease", (0.116, 0.048, 0.032))
for side in (-1, 1):
    s = "." + str(side)
    a, e, w, c = arms[side]
    b.bone = "Hand" + s
    leather = glove if side > 0 else flesh
    stitch = worn if side > 0 else skin
    rows = digits[side]
    sphere(w, (0.031, 0.031, 0.031), leather, 15)
    # The palm presses into the rope from the outside. Roll the
    # thenar mass up to the thumb and round out the heel of the hand.
    if side < 0:

        def palm(t, v):
            a = t * tau
            p = w.lerp(grip + V((-0.044, 0.008, 0.042)), v)
            size = (0.82 + 0.21 * sin(pi * v)) * (
                1 - 0.993 * ease((v - 0.794) / 0.206) ** 2
            )
            return (
                p
                + V(
                    (
                        (0.024 + 0.005 * (1 - v)) * sin(a),
                        (0.029 + 0.009 * sin(pi * v)) * cos(a),
                        0,
                    )
                )
                * size
            )

        b.grid("Grasp", palm, 29, 19, leather)
        sphere(grip + V((-0.033, 0.026, -0.024)), (0.031, 0.025, 0.037), leather, 15)
        tube(lambda t: w.lerp(rows[0][0], t), 0.022, leather, 11)
        for j in range(3):
            tube(
                lambda t: palm(0.613 + 0.031 * j + 0.085 * t, 0.151 + 0.44 * t),
                lambda t: 0.00111 * sin(pi * t),
                leather,
                11,
            )
    else:

        def palm(t, v):
            a = t * tau
            p = w + V((0.015 * v, -0.027 * v, -0.104 * v))
            return p + V(
                (
                    (0.036 + 0.014 * sin(pi * v * 0.706)) * sin(a),
                    (0.033 - 0.014 * v) * cos(a),
                    0.014 * sin(a) ** 2 * v,
                )
            )

        cloth(
            palm, 31, 17, front, lambda t, v: px(421 + 9 * sin(t * tau), 267 + 41 * v)
        )
        b.grid(
            "Glove web",
            lambda t, v: palm(t, 1).lerp(w + V((0.017, -0.027, -0.101)), v),
            31,
            3,
            glove,
        )
        tube(lambda t: w.lerp(rows[0][0], t), 0.021, leather, 11)
        for j in range(4):
            tube(
                lambda t: palm((j - 1.5) * (0.031 + 0.057 * t), 0.164 + t * 0.719),
                0.00198,
                worn,
                12,
            )
        tube(lambda t: palm(t, 0.061), 0.0034, brass, 21)
    for j, path in enumerate(rows):
        knuckle = path[0]
        b.bone = names[j] + s

        # Interpolate the phalanges through the measured joints
        # without faceting the curl where the pads touch the hemp.
        def finger(t):
            i = max(0, min(2, int(3 * t)))
            f = t * 3 - i
            r, p, q, u = [path[min(3, max(0, k))] for k in range(i - 1, i + 3)]
            return p.lerp(q, f) + 0.5 * f * (1 - f) * (
                (1 - f) * (p * 2 - r - q) + f * (q * 2 - u - p)
            )

        radius = (0.0139 if side < 0 else 0.0143) - 0.00077 * j
        tube(
            finger,
            lambda t: radius * (1 - 0.271 * t + 0.105 * cos(6 * pi * t)),
            leather,
            22,
        )
        sphere(knuckle, (radius * 1.061,) * 3, leather, 11)
        sphere(path[-1], (radius * 0.795,) * 3, leather, 11)
        if side > 0:
            tube(lambda t: finger(0.23 + 0.621 * t) - Y * 0.011, 0.00163, worn, 9)
            loop(finger(0.293), X * 0.013, Y * 0.013, 0.0015, hemp, 11)
        elif j:
            sphere(finger(0.899) + X * radius * 0.697, (0.002, 0.0069, 0.005), nail, 9)
            for k in (0.314, 0.666):
                d = V((sin(3 * k - 1), -cos(3 * k - 1), 0))
                tube(
                    lambda t: finger(k)
                    + d * (radius * (0.983 - 0.207 * k) - 0.002 * cos(pi * t) ** 2)
                    + Z * (0.014 * t - 0.007),
                    0.00078,
                    crease,
                    5,
                )
# Three-strand rope. Advance each lobed ring with the lay of the
# cord. The sampling frame follows bends in the belt and the splice.
flax = material("Bell hemp", (0.294, 0.213, 0.134))
twine = material("Old tow", (0.206, 0.131, 0.078))


def rope(fn, r, n, turns):
    frames = []
    for i in range(n + 1):
        t = i / n
        d = (fn(t + 0.0001) - fn(t - 0.0001)).normalized()
        x = previous.rotation_difference(d) @ x if i else d.orthogonal().normalized()
        frames.append((x, x.cross(d)))
        previous = d

    def strand(t, v):
        x, y = frames[round(n * t)]
        a = tau * (v + turns * t)
        return fn(t) + r * (0.916 - 0.166 * cos(v * 3 * tau)) * (
            x * cos(a) + y * sin(a)
        )

    b.grid("Twisted lay", strand, n, 15, flax)
    for i in (0, 5, 10):
        tube(lambda t: strand(t, (i + 0.37) / 15), 0.00172, twine, n)


def hitch(p, r):
    for i in range(2):

        def wrap(t):
            a = t * tau
            return p + V(
                (r * cos(a), r * sin(a), 0.51 * r * sin(2 * a + i) + r * (i - 0.5))
            )

        rope(wrap, 0.587 * r, 26, 3)


def fringe(p, length):
    for i in range(24):
        a = i * 2.4
        d = V((cos(a), sin(a), 0))

        def end(t):
            return (
                p
                + d * (0.013 + 0.052 * (i / 24) ** 0.6 * t + 0.003 * sin(11 * t + i))
                - Z * ((length - 0.038 * sin(7 * i) ** 2) * t)
            )

        tube(end, lambda t: 0.0069 - 0.0033 * t, twine if i % 3 == 0 else flax, 15)
    for i in range(3):
        loop(p - Z * (0.012 + 0.005 * i), X * 0.024, Y * 0.024, 0.0031, twine, 17)


b.bone = "Root"
for i in range(2):

    def coil(t):
        a = t * tau
        return V(
            (
                0.223 * sin(a),
                -0.216 * cos(a),
                1.136 + 0.049 * i + 0.024 * sin(a + 0.2 * i),
            )
        )

    rope(coil, 0.027, 97, 10)
p = V((0.122, -0.212, 1.158))
hitch(p, 0.054)
b.bone = "Sash"
rope(
    lambda t: p + V((0.051 * sin(t * tau), -0.115 * sin(t * pi), -0.296 * sin(pi * t))),
    0.022,
    67,
    7,
)
rope(
    lambda t: p + V((-0.043 * t, -0.179 * t - 0.019 * sin(5 * t), -0.472 * t)),
    0.024,
    42,
    5,
)
q = p + V((-0.043, -0.179 - 0.019 * sin(5), -0.472))
hitch(q, 0.035)
fringe(q - Z * 0.043 - Y * 0.006, 0.181)
# Finish the lifted line with an eye splice. The grip and eye are
# rigid together, while a pressure wave runs down the loose end.
b.bone = "Implement"
rope(lambda t: grip + Z * (0.207 * t - 0.06), 0.031, 21, 2)
anchor = grip + Z * 0.203
rope(
    lambda t: anchor + X * 0.046 * sin(t * tau) - Z * 0.071 * cos(t * tau), 0.019, 36, 4
)
for i in range(5):
    loop(grip + Z * (0.114 + 0.006 * i), X * 0.032, Y * 0.032, 0.0044, twine, 17)
b.bone = "Fall.0"
rope(lambda t: grip - Z * (0.06 + 0.563 * t), 0.029, 61, -6)
b.bone = "Fall.4"
hitch(grip - Z * 0.551, 0.041)
hitch(grip - Z * 0.621, 0.035)
b.bone = "Fall.5"
fringe(grip - Z * 0.661, 0.232)
finish(body, rig, None)
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
    if name == "Panel.1":
        f = ease((1.154 - z) / 0.538)
        side = ease((x + 0.173) / 0.346)
        bind(v, {"Panel.1": side * f, "Panel.-1": (1 - side) * f, "Root": 1 - f})
    elif name == "Spine" and z > 1.545 and x * x + y * y < 0.007:
        f = ease((z - 1.545) / 0.093)
        bind(v, {"Head": f, "Spine": 1 - f})
    elif name == "Spine" and z < 1.341:
        f = ease((z - 1.131) / 0.181)
        bind(v, {"Root": 1 - f, "Spine": f})
    elif name.startswith("Fall."):
        d = (grip.z - z - 0.116) / 0.12
        idx = max(0, min(5, int(d)))
        f = ease(d - idx)
        bind(v, {f"Fall.{idx}": 1 - f, f"Fall.{idx+1}": f})
counts = dict(Idle=109, Move=38, Attack=66, Hit=19, Victory=72, Yield=57)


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
    gait = sin(p) * walk
    breathe = sin(p) * (name == "Idle")
    listen = beat("Idle", 0.077, 0.319, 0.469, 0.731)
    tug = beat("Idle", 0.262, 0.342, 0.378, 0.517) + 0.613 * beat(
        "Idle", 0.503, 0.567, 0.606, 0.764
    )
    brace = beat("Attack", 0.009, 0.218, 0.305, 0.477)
    lift = beat("Attack", 0.085, 0.237, 0.304, 0.435)
    cast = beat("Attack", 0.292, 0.494, 0.535, 0.758)
    follow = beat("Attack", 0.509, 0.657, 0.728, 0.876)
    collect = beat("Attack", 0.634, 0.823, 0.86, 0.998)
    hit = beat("Hit", 0, 0.148, 0.212, 0.579)
    recoil = beat("Hit", 0.104, 0.401, 0.521, 0.932)
    salute = beat("Victory", 0.042, 0.341, 0.617, 0.868)
    bow = beat("Victory", 0.355, 0.516, 0.58, 0.776)
    smile = beat("Victory", 0.649, 0.969)
    kneel = beat("Yield", 0.038, 0.731)
    release = beat("Yield", 0.163, 0.927)
    shift = V(
        (
            0.044 * gait
            + 0.016 * breathe
            - 0.02 * tug
            + 0.018 * listen
            + 0.064 * brace
            - 0.036 * cast
            - 0.041 * follow
            + 0.032 * collect
            + 0.079 * hit
            + 0.056 * recoil
            + 0.01 * salute
            - 0.081 * kneel,
            -0.014 * breathe
            + 0.021 * listen
            - 0.023 * tug
            + 0.087 * brace
            - 0.19 * cast
            - 0.084 * follow
            + 0.015 * collect
            + 0.102 * hit
            - 0.03 * recoil
            + 0.029 * salute
            - 0.045 * bow
            - 0.12 * kneel,
            -0.031 * gait * gait
            - 0.004 * breathe
            - 0.026 * tug
            - 0.062 * brace
            - 0.056 * cast
            - 0.053 * follow
            - 0.018 * collect
            - 0.049 * hit
            - 0.082 * recoil
            - 0.013 * salute
            - 0.019 * bow
            - 0.247 * kneel,
        )
    )
    yaw = (
        -0.121 * gait
        + 0.034 * breathe
        - 0.137 * listen
        + 0.084 * tug
        - 0.472 * brace
        + 0.621 * cast
        + 0.322 * follow
        - 0.139 * collect
        - 0.392 * hit
        - 0.189 * recoil
        + 0.156 * salute
        + 0.094 * bow
        - 0.214 * kneel
    )
    pitch = (
        0.032 * gait**2
        + 0.019 * breathe
        - 0.052 * listen
        + 0.066 * tug
        - 0.092 * lift
        + 0.203 * cast
        + 0.117 * follow
        + 0.046 * collect
        - 0.242 * hit
        + 0.227 * recoil
        - 0.108 * salute
        + 0.224 * bow
        - 0.028 * smile
        + 0.218 * kneel
        + 0.112 * release
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, pitch)
        @ Q(
            Y,
            -0.041 * gait
            - 0.062 * tug
            + 0.121 * brace
            - 0.145 * cast
            + 0.081 * follow
            + 0.019 * collect
            + 0.143 * hit
            + 0.206 * recoil
            - 0.074 * salute
            - 0.104 * kneel,
        )
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.633 * yaw
            - 0.872 * listen
            - 0.114 * tug
            - 0.357 * lift
            - 0.428 * cast
            - 0.29 * follow
            - 0.119 * collect
            - 0.337 * hit
            - 0.263 * recoil
            - 0.612 * salute
            + 0.106 * smile
            - 0.313 * kneel
            - 0.259 * release,
        )
        @ Q(
            X,
            0.033 * gait
            + 0.031 * breathe
            + 0.231 * listen
            - 0.109 * tug
            + 0.137 * brace
            + 0.042 * cast
            + 0.195 * follow
            - 0.193 * hit
            + 0.184 * recoil
            - 0.134 * salute
            + 0.483 * bow
            - 0.069 * smile
            + 0.287 * kneel
            + 0.229 * release,
        )
        @ Q(
            Y,
            -0.119 * listen
            - 0.153 * brace
            + 0.109 * cast
            - 0.269 * hit
            + 0.111 * recoil
            - 0.086 * salute
            - 0.136 * release,
        ),
    )
    key(
        "Locks",
        Q(
            X,
            0.109 * gait
            - 0.102 * tug
            + 0.28 * lift
            - 0.417 * cast
            + 0.249 * follow
            - 0.124 * collect
            + 0.43 * hit
            - 0.238 * recoil
            + 0.139 * bow
            - 0.223 * release,
        )
        @ Q(
            Z,
            -0.074 * breathe
            + 0.092 * listen
            - 0.166 * brace
            + 0.201 * cast
            - 0.283 * follow
            + 0.275 * hit
            - 0.169 * salute,
        ),
    )
    key(
        "Sash",
        Q(
            X,
            -0.104 * abs(gait)
            - 0.063 * tug
            - 0.114 * brace
            - 0.312 * cast
            - 0.468 * follow
            - 0.119 * collect
            - 0.367 * hit
            - 0.131 * recoil
            - 0.143 * bow
            - 0.402 * kneel,
        )
        @ Q(
            Y,
            0.228 * gait
            + 0.176 * brace
            - 0.216 * cast
            + 0.249 * follow
            + 0.268 * hit
            - 0.213 * recoil
            - 0.096 * salute
            - 0.154 * kneel,
        ),
    )
    for side in (-1, 1):
        s = "." + str(side)
        a, k, h = legs[s]
        step = beat("Attack", 0.201, 0.442, 0.706, 0.958) if side < 0 else 0
        foot = (
            h
            + Y * (-0.146 * side * cos(p) * walk - 0.231 * step)
            + Z * (0.089 * max(0, side * gait) ** 2 + 0.389 * step * (1 - step))
        )
        upper, lower, ext = solve(a, k, h, foot - a - shift)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted())
        key(
            "Panel" + s,
            Q(
                X,
                -0.163 * side * cos(p) * walk
                - 0.227 * step
                - 0.041 * brace
                + 0.128 * cast
                + 0.069 * follow
                - 0.184 * hit
                - 0.123 * recoil
                - 0.164 * kneel,
            )
            @ Q(
                Y,
                -side
                * (
                    0.043 * abs(gait)
                    + 0.036 * brace
                    + 0.032 * cast
                    + 0.019 * hit
                    + 0.128 * kneel
                ),
            ),
            Z * (0.108 * kneel),
        )
    # The split glove spreads out for balance and folds to the
    # sternum for the silent salute.
    a, e, w, c = arms[1]
    local = w + V(
        (
            0.023 * abs(gait)
            + 0.067 * listen
            + 0.191 * brace
            + 0.134 * cast
            + 0.057 * follow
            - 0.019 * hit
            - 0.18 * recoil
            - 0.291 * salute
            - 0.123 * smile
            + 0.046 * kneel,
            0.095 * cos(p) * walk
            - 0.056 * listen
            - 0.094 * brace
            + 0.139 * cast
            + 0.116 * follow
            - 0.135 * hit
            - 0.13 * recoil
            - 0.126 * salute
            - 0.061 * smile
            - 0.109 * kneel,
            0.067 * abs(gait)
            + 0.052 * cos(p) ** 2 * walk
            + 0.082 * listen
            + 0.223 * brace
            + 0.184 * cast
            + 0.061 * follow
            + 0.112 * hit
            + 0.179 * recoil
            + 0.339 * salute
            + 0.101 * smile
            + 0.179 * kneel,
        )
    )
    upper, lower, ext = solve(a, e, w, local - a)
    key("Arm.1", upper, ext)
    key("Forearm.1", upper.inverted() @ lower)
    orient = Q(
        Y,
        -0.251 * listen
        - 0.756 * brace
        - 1.043 * cast
        - 0.551 * follow
        + 0.351 * hit
        + 0.932 * recoil
        + 1.972 * salute
        + 0.611 * smile
        + 0.388 * kneel,
    ) @ Q(
        X,
        0.276 * cos(p) * walk
        - 0.211 * brace
        + 0.511 * cast
        - 0.188 * hit
        + 0.341 * salute
        - 0.209 * kneel,
    )
    key("Hand.1", lower.inverted() @ orient)
    for j, label in enumerate(names):
        key(
            label + ".1",
            Q(
                Y,
                (j - 2)
                * (
                    0.038 * breathe
                    + 0.081 * lift
                    + 0.112 * cast
                    + 0.062 * hit
                    - 0.114 * salute
                    - 0.046 * release
                ),
            )
            @ Q(
                X,
                0.112 * tug
                - 0.156 * brace
                - 0.217 * cast
                + 0.347 * collect
                + 0.572 * recoil
                + 0.189 * bow
                + 0.581 * kneel
                - 0.694 * release,
            ),
        )
    a, e, w, c = arms[-1]
    local = w + V(
        (
            -0.016 * abs(gait)
            + 0.048 * listen
            + 0.031 * tug
            - 0.131 * lift
            - 0.029 * cast
            - 0.033 * follow
            - 0.028 * collect
            - 0.055 * hit
            + 0.126 * recoil
            + 0.109 * salute
            - 0.083 * kneel,
            -0.101 * cos(p) * walk
            - 0.064 * listen
            - 0.031 * tug
            + 0.083 * lift
            - 0.139 * cast
            + 0.051 * follow
            + 0.063 * collect
            - 0.014 * hit
            - 0.073 * recoil
            - 0.098 * salute
            + 0.063 * kneel,
            0.034 * gait
            + 0.016 * breathe
            + 0.073 * listen
            - 0.131 * tug
            + 0.164 * lift
            - 0.113 * cast
            - 0.142 * follow
            - 0.111 * collect
            + 0.087 * hit
            - 0.209 * recoil
            + 0.222 * salute
            - 0.083 * bow
            - 0.143 * kneel
            - 0.095 * release,
        )
    )
    upper, lower, ext = solve(a, e, w, local - a)
    key("Arm.-1", upper, ext)
    key("Forearm.-1", upper.inverted() @ lower)
    hand = Q(
        Y,
        0.117 * gait
        + 0.069 * listen
        - 0.323 * lift
        + 0.126 * cast
        + 0.069 * follow
        - 0.346 * hit
        + 0.109 * salute
        - 0.363 * kneel,
    ) @ Q(
        X,
        0.156 * gait
        + 0.109 * tug
        + 0.242 * brace
        - 0.574 * cast
        - 0.236 * follow
        + 0.089 * collect
        + 0.206 * hit
        - 0.229 * recoil
        + 0.122 * salute
        - 0.321 * kneel,
    )
    key("Hand.-1", (spine @ lower).inverted() @ hand)
    key("Implement")
    for j, label in enumerate(names):
        key(
            label + ".-1",
            Q(
                Z,
                (
                    0.049 * tug
                    + 0.048 * cast
                    + 0.032 * recoil
                    + 0.039 * salute
                    - 0.099 * release
                )
                * (-1 if j == 0 else 1),
            ),
        )
    # Delay each link in the fall. Swing it clear of the hem on
    # the backswing and drive the knot through the centre at f36.
    previous = hand
    for i in range(7):
        d = i / 6
        wind = beat(
            "Attack",
            0.079 + 0.085 * d,
            0.244 + 0.073 * d,
            0.282 + 0.091 * d,
            0.418 + 0.092 * d,
        )
        whip = beat(
            "Attack",
            0.293 + 0.107 * d,
            0.483 + 0.061 * d,
            0.511 + 0.024 * d,
            0.731 + 0.098 * d,
        )
        return_swing = beat(
            "Attack", 0.659 + 0.071 * d, 0.787 + 0.058 * d, 0.813 + 0.067 * d, 0.996
        )
        angle = (
            0.198 * walk * sin(p - 1.737 * d)
            + 0.044 * breathe
            - 0.134 * tug
            - 0.118 * listen
            + 0.481 * wind
            - 1.545 * whip
            + 0.233 * return_swing
            + 0.322 * hit
            - 0.376 * recoil
            - 0.229 * salute
            + 0.122 * bow
            - 0.193 * release
        )
        lateral = (
            0.086 * gait
            + 0.044 * breathe
            + 0.153 * tug
            + 0.543 * wind
            - 0.109 * whip
            + 0.314 * return_swing
            + 0.349 * hit
            + 0.174 * recoil
            + 0.106 * salute
            + 0.321 * kneel
        )
        q = Q(Z, 0.011 * whip) @ Q(X, angle) @ Q(Y, lateral)
        key("Fall." + str(i), previous.inverted() @ q)
        previous = q


bake(rig, tuple(counts.values()), pose)
