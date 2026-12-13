"""Pal Aster, bench joiner. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
from pathlib import Path
from math import asin, sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/pal_aster"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Pal Aster" and len(body.data.vertices) == 21090
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj != body:
        bpy.data.objects.remove(obj, do_unlink=True)


def ease(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)


hip = V((0, 0.006, 1.02))
face = V((0.009, -0.023, 1.764))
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
    ankle = V((side * 0.181, -side * 0.116, 0.125))
    start = hip + X * 0.109 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.121
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)


arms = {}
digits = {}
hands = json.loads((source / "hand-landmarks.json").read_text())
names = ["Thumb", "Index", "Middle", "Ring", "Little"]
for side in (-1, 1):
    s = "." + str(side)
    a = V((0.001 + 0.236 * side, 0.009 - 0.023 * side, 1.534 - 0.016 * side))
    if side < 0:
        e = V((-0.476, -0.085, 1.356))
        w = V((-0.345, -0.332, 1.391))
    else:
        e = V((0.449, -0.012, 1.242))
        w = V((0.307, -0.183, 1.124))
    # Reconstruct the callused hands from the two measured sets.
    # Seat the resting fingers against the hip, the others over oak.
    pts = hands[str(side)]

    def map_hand(pt):
        x, y, d = (627 * (p - q) for p, q in zip(pt, pts[0]))
        if side < 0:
            return w + V((0.00352 * x, 0.0017 * d + 0.000008 * y * y, -0.00336 * y))
        return w + V((0.00334 * x, 0.00228 * d - 0.0011 * abs(x), -0.00334 * y))

    digits[side] = [[map_hand(p) for p in pts[1 + 4 * j : 5 + 4 * j]] for j in range(5)]
    c = digits[side][2][0]
    arms[side] = a, e, w, c
    joint("Arm" + s, a, e, "Spine")
    joint("Forearm" + s, e, w, "Arm" + s)
    joint("Hand" + s, w, c, "Forearm" + s)
    for name, points in zip(names, digits[side]):
        joint(name + s, points[0], points[-1], "Hand" + s)
    joint("Tail" + s, hip + X * 0.151 * side, hip + X * 0.226 * side - Z * 0.49, "Root")

head = V((-0.463, -0.203, 1.302))
heel = V((-0.608, -0.141, 0.005))
joint("Implement", head, heel, "Hand.-1")
joint("Cramp", V((-0.102, -0.225, 1.174)), V((-0.168, -0.238, 0.892)), "Root")
joint("Satchel", V((0.183, -0.159, 1.166)), V((0.206, -0.21, 0.933)), "Root")
joint("Rag", V((0.173, -0.158, 1.047)), V((0.223, -0.179, 0.688)), "Root")
for j in range(9):
    joint("Chip." + str(j), hip, hip + Z * 0.053, "Root")
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(113)
front = paint("Abbey", folder / "march-concepts/pal_aster.webp")
back = paint("Nave", folder / "march-back-paintings/pal_aster-rear.webp")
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
    n = max(3, round((0.58 if hair else 0.76) * n))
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
    d = (v - mid) * 2.43
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x *= 1.004 - 0.032 * ease((-z - 0.038) / 0.041)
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
        "pal_aster",
        rig,
        b,
        front,
        face,
        0.302,
        -0.115,
        1,
        False,
        0.548,
        0.00331,
        landmarks=coords,
    )
for name, rgb, rough in [
    ("Warm sclera", (0.139, 0.093, 0.076), 0.72),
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
# including the underside of the squared jaw. Register the rear plate
# independently so scalp mottling survives in the over-shoulder view.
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
    x = 0.091 * sin(a) * (1 - 0.078 * max(0, -cos(a)))
    z = 0.009 + 0.114 * cos(a)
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
import numpy as np, bmesh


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
# Wrap a strip across the temple and sample the rear in an orthographic
# fan. Give the cut hair a fine, broken texture below the parietal ridge.
r = smoothstep((v - 0.321) / 0.679)
x = 320 - 20 * np.sin(a) * np.cos(r * pi / 2) + 4 * np.sin(5 * v + a) * np.sin(v * pi)
z = 41 - 22 * np.cos(a) * np.cos(r * pi / 2) + 2 * np.sin(10 * a + 7 * v) * (1 - r)
rear = plate(back)(x, z)
# Retain the muted shading of the back plate, without carrying
# highlights in the portrait into long stripes across the crown.
rng0 = np.random.default_rng(229)
noise = rng0.normal(1, 0.065, (height, width, 1))
tone = 0.53 + 0.45 * np.cos(a) * np.cos(r * pi * 0.5) + 0.14 * r
reddening = 0.025 * np.sin(19 * t + 7 * v) * np.cos(a * 3 - 31 * v)
side = np.array([0.142, 0.074, 0.049]) * (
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
tex = bpy.data.images.new("Shorn temple", width, height, alpha=False)
rgba = np.ones((height, width, 4), dtype=np.float32)
rgba[:, :, :3] = np.clip(1.055 * np.maximum(pixels, 0) ** (1 / 2.4) - 0.055, 0, 1)
tex.pixels.foreach_set(rgba.ravel())
tex.update()
tex.pack()
scalp = front.copy()
scalp.name = "Tonsure"
next(n for n in scalp.node_tree.nodes if n.type == "TEX_IMAGE").image = tex
shell = cloth(
    skull,
    36,
    44,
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
for i in range(3):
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
# The razor leaves just a stippled line around the ears and jaw.
umber = material("Charcoal stubble", (0.041, 0.021, 0.013))
grey = material("Pewter grey", (0.113, 0.084, 0.066))
rose = material("Chapped lip", (0.157, 0.064, 0.042))
for i in range(446):
    t = rng.uniform(0.206, 0.794)
    frac = t * 36 % 1
    t = int(t * 36) / 36
    if 0.316 < t < 0.683 and rng.random() > 0.238:
        continue
    v = rng.uniform(0.056, 0.697)
    p = skull(t, v).lerp(skull(t + 1 / 36, v), frac)
    tube(
        lambda u: p + Z * (0.0017 - 0.0031 * u) + right * 0.0017 * sin(t * 7) * u,
        0.00048,
        grey if i % 4 else umber,
        4,
    )
for side in (-1, 1):
    p = loc(0.087 * side, -0.003, -0.016)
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

    tube(brow, lambda t: 0.0004 + 0.0033 * sin(2.92 * t), umber, 21)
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
            lambda t: 0.0015 * sin(pi * t),
            night,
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
    d = 0.302 * f
    upper = ease((v - 0.764) / 0.236)
    ridges = (
        0.009
        * sin(pi * v) ** 2
        * (max(0, cos(abs((a + pi) % tau - pi) - (0.173 + 1.466 * v)))) ** 27
    )
    r = 0.058 + 0.071 * (1 - v) ** 2 + 0.009 * f - 0.031 * upper + ridges
    front = (r + 0.005) * cos(a)
    return V(
        (
            0.009 * f + r * sin(a) * cos(d) + front * sin(d),
            -0.023 * f + r * sin(a) * sin(d) - front * cos(d) + 0.014 * (1 - v),
            1.49 + 0.288 * v,
        )
    )


cloth(neck, 60, 31, front, lambda t, v: px(307 + 7 * sin(t * tau + v), 97 - 19 * v))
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
            (343 if side > 0 else 238) + 14 * sin(t * tau),
            (574 if side > 0 else 598) - 31 * v,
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
        lambda t, v: px(
            (339 if side > 0 else 250) + 13 * sin(t * tau),
            (546 - 76 * v if side > 0 else 557 - 85 * v),
        ),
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
    b.bone = "Thigh" + s

    def breech(t, v):
        a = t * tau
        p = h.lerp(k, 0.31 + 1.38 * v) if v < 0.5 else k.lerp(legs[s][0], 2 * v - 1)
        r = (
            0.094
            + 0.039 * v
            + 0.009 * cos(a * 7 + 5 * v)
            + 0.006 * sin(11 * a - 6 * v)
            + 0.012 * cos(37 * v + 2 * sin(4 * a))
        )
        return p + V((r * sin(a), -(r + 0.008) * cos(a), 0.015 * sin(a * 3 + 5 * v)))

    cloth(
        breech,
        37,
        36,
        front,
        lambda t, v: px(267 + 18 * v + 17 * sin(t * tau + 2 * v), 446 - 91 * v),
    )
    b.grid(
        "Gathered knee", lambda t, v: breech(t, 0).lerp(h.lerp(k, 0.37), v), 37, 4, knot
    )
    for q in (0.019, 0.082):
        tube(lambda t: breech(t, q), 0.007, knot, 31)
    b.bone = "Shin" + s
    for j in range(6):

        def wrap(t, v):
            return (
                boot(t, 0.041 + j * 0.086 + 0.086 * v + 0.042 * sin(tau * t + j))
                + V((sin(tau * t), -cos(tau * t), 0)) * 0.009
            )

        cloth(
            wrap,
            36,
            5,
            back,
            lambda t, v: px(274 + 7 * sin(t * tau), 528 - 10 * v - 5 * j),
        )
        tube(lambda t: wrap(t, 0), 0.0041, knot, 33)
b.bone = "Root"
sphere(hip, (0.199, 0.153, 0.17), night, 26)
linen = material("Oat linen", (0.286, 0.178, 0.103))
worn = material("Worn hide", (0.125, 0.057, 0.03))
red = material("Cured leather", (0.083, 0.025, 0.017))
gold = material("Cast brass", (0.488, 0.244, 0.077))
gold.metallic = 0.698
gold.roughness = 0.348
# Two short doublet skirts, split at the thigh and mended with coarse
# tan blanket stitches. A long cloth hangs beneath the tool roll.
for side in (-1, 1):
    b.bone = "Tail." + str(side)

    def skirt(t, v):
        a = 0.13 + 0.15 * v + (pi - 0.15 - 0.173 * v) * t
        h = (
            0.339
            + 0.021 * sin(4 * a)
            + 0.033 * side
            + 0.013 * cos(16 * a)
            + 0.006 * cos(37 * a)
        )
        r = 0.203 + 0.076 * v + 0.009 * sin(11 * a + 5 * v) + 0.011 * cos(18 * a - v)
        return hip + V((side * r * sin(a), -(r + 0.006) * cos(a), 0.169 - v * h))

    cloth(
        skirt,
        63,
        28,
        back,
        lambda t, v: px(313 + 20 * sin(13 * t + v * 3), 254 + 89 * v + 9 * cos(t * 14)),
    )
    b.grid("Felt lining", lambda t, v: skirt(t, 1).lerp(hip - Z * 0.133, v), 63, 7, red)
    for k in (0, 1):
        tube(lambda t: skirt(k, t), 0.006, worn, 32)
    for j in range(38):
        tube(lambda t: skirt((j + 0.71 * t) / 38, 0.986 + 0.028 * t), 0.0028, hemp, 5)
b.bone = "Rag"


def rag(t, v):
    a = 0.27 + 1.317 * t - 0.101 * v
    r = 0.227 + 0.086 * v + 0.009 * cos(17 * a + 2 * v) + 0.009 * sin(23 * a - 3 * v)
    return hip + V(
        (
            r * sin(a),
            -r * cos(a),
            0.134
            - v * (0.439 + 0.066 * t + 0.016 * cos(24 * t) + 0.009 * sin(113 * t)),
        )
    )


cloth(rag, 59, 33, back, lambda t, v: px(262 + 15 * sin(t * 9 + v), 291 + 93 * v))
for i in range(41):
    p = rag(i / 41, 1)
    tube(
        lambda t: p
        - Z * (0.009 + 0.019 * sin(6 * i) ** 2) * t
        + X * 0.004 * sin(t * 4),
        lambda t: 0.003 * (1 - t * t),
        hemp,
        6,
    )
b.bone = "Spine"


def doublet(t, v):
    a = tau * t
    z, w, d = [
        (1.11, 0.216, 0.181),
        (1.16, 0.211, 0.183),
        (1.208, 0.181, 0.161),
        (1.272, 0.203, 0.173),
        (1.304, 0.196, 0.168),
        (1.371, 0.204, 0.173),
        (1.453, 0.228, 0.182),
        (1.522, 0.248, 0.161),
        (1.578, 0.214, 0.139),
        (1.6, 0.143, 0.107),
        (1.626, 0.088, 0.079),
    ][round(v * 10)]
    wrinkle = (
        0.006 * sin(a * 14 + 6 * v)
        + 0.005 * cos(17 * a - 4 * v)
        + 0.006 * sin(29 * v + 3 * sin(5 * a))
    )
    return V(
        (
            (w + wrinkle) * sin(a),
            -0.003 - (d + wrinkle) * cos(a),
            z + 0.011 * sin(5 * a + v * 7),
        )
    )


for side in (-1, 1):
    cloth(
        lambda t, v: doublet(t * 0.5 * side, v),
        63,
        10,
        back,
        lambda t, v: px(338 + 11 * sin(t * 9 + v), 201 - 102 * v),
    )


# Gather the patched body into the twin belts.
def seam(t, v):
    p = V((0.227 * sin(t * tau), -0.227 * cos(t * tau), 1.162))
    return p.lerp(doublet(t, 0.3), v) + V(
        (sin(t * tau), -cos(t * tau), 0)
    ) * 0.006 * sin(17 * tau * t + v * 7)


cloth(seam, 69, 18, back, lambda t, v: px(301 + 10 * sin(t * tau), 211 - 26 * v))
b.grid("Waist turn", lambda t, v: seam(t, 0).lerp(hip, v), 67, 6, night)


def band(t, v):
    a = t * tau
    r = (
        0.106
        - 0.018 * v
        + 0.0025 * sin(22 * v + 2 * sin(3 * a))
        + 0.0028 * sin(11 * a + 3 * v)
    )
    return V(
        (
            0.003 + r * sin(a),
            -0.006 - (r + 0.003) * cos(a),
            1.599 + v * 0.049 - 0.015 * cos(a) + 0.005 * sin(a * 4),
        )
    )


cloth(band, 63, 21, front, lambda t, v: px(293 + 5 * sin(t * tau + v), 120 - 8 * v))
for i in (0, 1):
    tube(lambda t: band(t, i), 0.0039, hemp, 53)
b.grid(
    "Throat return",
    lambda t, v: band(t, 1).lerp(V((0.005, -0.011, 1.628)), v),
    63,
    6,
    knot,
)
b.grid(
    "Doublet backing",
    lambda t, v: band(t, 0).lerp(V((0.005, -0.011, 1.591)), v),
    63,
    6,
    knot,
)
b.grid("Doublet return", lambda t, v: doublet(t, 0).lerp(hip, v), 43, 6, night)
for side in (-1, 1):
    for back_side in (0, 0.5):

        def facing(t, v):
            u = back_side + side * (0.064 + 0.047 * v + 0.032 * t)
            return doublet(u, v) + V((sin(tau * u), -cos(tau * u), 0)) * 0.013

        cloth(facing, 11, 10, back, lambda t, v: px(352 + 6 * t, 176 - 66 * v))
        for k in (0, 1):
            tube(lambda t: facing(k, t), 0.0042, knot, 21)
            for j in range(21):
                tube(
                    lambda t: facing(
                        k + 0.03 * side * sin(pi * t), (j + 0.51 * t) / 21
                    ),
                    0.0017,
                    hemp,
                    4,
                )
    for seam in (0, 0.5):
        tube(lambda t: doublet(seam + side * 0.009, t), 0.006, night, 39)
for seam in (0, 0.5):
    for j in range(8 if seam else 6):
        v = 0.205 + 0.084 * j
        p = doublet(seam, v) + Y * (0.012 if seam else -0.012)
        for side in (-1, 1):
            loop(p + X * 0.028 * side, X * 0.006, Z * 0.006, 0.0023, gold, 11)
        tube(
            lambda t: p + X * 0.056 * (t - 0.5) + Y * 0.007 * sin(t * pi),
            0.0036,
            wood,
            9,
        )


def patch(t, v):
    a = tau * (0.041 + 0.046 * t + 0.013 * v)
    return (
        doublet(a / tau, 0.301 + 0.222 * v + 0.022 * t)
        + V((sin(a), -cos(a), 0)) * 0.013
    )


cloth(patch, 16, 18, front, lambda t, v: px(331 + 19 * t + 7 * v, 199 - 33 * v))
for edge in (0, 1):
    for j in range(10):
        tube(
            lambda t: patch(edge + 0.061 * (t - 0.5), (j + 0.61 * t) / 10),
            0.0018,
            hemp,
            6,
        )
        tube(
            lambda t: patch((j + 0.54 * t) / 10, edge + 0.074 * (t - 0.5)),
            0.0018,
            hemp,
            6,
        )


# Open folded collar, gathered undershirt, knot and raw drawstrings.
def bib(t, v):
    return V(
        (
            (t - 0.5) * (0.038 + 0.151 * v),
            -0.198 + 0.114 * v * v + 0.006 * cos(31 * t + v * 4),
            1.451 + 0.163 * v + 0.014 * cos(8 * t),
        )
    )


cloth(bib, 28, 24, front, lambda t, v: px(304 + 6 * t, 127 - 22 * v))
for side in (-1, 1):

    def collar(t, v):
        a = t * pi
        return V(
            (
                side * (0.096 + 0.058 * v) * sin(a)
                + 0.098 * side * (1 - v) * (1 - t) ** 3,
                -0.011 - (0.107 + 0.078 * v) * cos(a),
                1.637 - 0.021 * t - 0.035 * v - 0.155 * v * max(0, cos(a)) ** 3,
            )
        )

    cloth(collar, 37, 14, back, lambda t, v: px(318 + 21 * sin(t * pi), 77 + 16 * v))
    tube(lambda t: collar(t, 0), 0.007, wood, 37)
    tube(lambda t: collar(0, t), 0.005, knot, 14)
    for i in range(3):
        tube(
            lambda t: V(
                (
                    side * 0.082 * (1 - t),
                    -0.125 - 0.089 * t - 0.016 * sin(pi * t),
                    1.632 - 0.131 * t + 0.011 * i + 0.007 * sin(6 * t + i),
                )
            ),
            0.0058,
            linen,
            16,
        )
    tube(
        lambda t: V((side * 0.027 * t, -0.207 + 0.008 * sin(t * 5), 1.516 - 0.083 * t)),
        0.0036,
        hemp,
        16,
    )
b.bone = "Root"
for j in range(2):

    def cinch(t, v):
        a = tau * t
        return V(
            (
                (0.224 + 0.009 * j) * sin(a),
                -(0.222 + 0.009 * j) * cos(a),
                1.125 + 0.043 * v + 0.032 * j + 0.032 * (2 * j - 1) * sin(a + 0.284),
            )
        )

    cloth(cinch, 72, 8, back, lambda t, v: px(314 + 19 * sin(t * tau), 227 + 14 * v))
    for k in (0, 1):
        tube(lambda t: cinch(t, k), 0.0052, knot, 64)
    p = cinch(0.009 * j, 0.611)
    if j:
        for side in (-1, 1):
            tube(
                lambda t: p + X * 0.033 * side + Z * (0.06 * t - 0.03) - Y * 0.007,
                0.0044,
                brass,
                9,
            )
            tube(
                lambda t: p + Z * 0.03 * side + X * (0.068 * t - 0.034) - Y * 0.007,
                0.0044,
                brass,
                9,
            )
    else:
        loop(p - Y * 0.012, X * 0.031, Z * 0.03, 0.0046, brass, 23)
b.bone = "Satchel"
bag = V((0.224, -0.181, 0.99))


def pocket(t, v):
    a = t * tau
    r = 0.051 + 0.004 * cos(5 * a + v * 4)
    return bag + V(
        (
            0.067 * sin(a) + 0.021 * v,
            -r * cos(a) - 0.044 * v,
            0.048 - 0.151 * v + 0.011 * sin(4 * a),
        )
    )


cloth(pocket, 42, 17, back, lambda t, v: px(267 + 15 * sin(t * tau), 283 + 41 * v))
b.grid(
    "Deep pocket",
    lambda t, v: pocket(t, 1).lerp(bag + V((0.014, -0.042, -0.112)), v),
    43,
    6,
    worn,
)
b.grid("Liner", lambda t, v: pocket(t, 0).lerp(bag - Z * 0.054, v), 43, 5, night)
for v in (0, 0.071, 0.886, 0.968):
    tube(lambda t: pocket(t, v), 0.0047, knot if v else pale, 44)
for j in range(4):
    p = bag + X * (0.027 * j - 0.033)
    q = p + Z * (0.124 + 0.027 * sin(11 * j)) + X * (0.014 * j - 0.009)
    tube(
        lambda t: p.lerp(q, t),
        lambda t: 0.008 + 0.004 * sin(pi * t),
        wood if j % 2 else night,
        13,
    )
    sphere(q, (0.013, 0.013, 0.014), pale if j % 2 else knot, 11)
    tube(lambda t: p.lerp(q, 0.711 + 0.13 * t), 0.012, brass, 7)
# A well-used joiner's cramp. The coarse square collar and two
# dark mortises interrupt the glint of the helical thread.
b.bone = "Cramp"
axis = V((-0.214, -0.119, -0.97)).normalized()
lateral = axis.cross(Y).normalized()
normal = lateral.cross(axis)
origin = V((-0.112, -0.245, 1.176))


def stem(t):
    return origin + axis * 0.294 * t


tube(stem, 0.0129, brass, 18)
tube(
    lambda t: stem(t)
    + 0.014 * (lateral * cos(tau * t * 22) + normal * sin(tau * t * 22)),
    0.0034,
    gold,
    264,
)
for t in (0, 0.04, 0.92, 0.974):
    tube(
        lambda u: stem(t) + lateral * (u - 0.5) * (0.089 if t == 0 else 0.053),
        0.0083 if t == 0 else 0.012,
        gold,
        11,
    )
sphere(stem(1), (0.021, 0.02, 0.009), brass, 15)
p = stem(0.406)


def block(p, x, y, z, mat):
    for a, d, h in ((x, y, z), (y, z, x), (z, x, y)):
        for side in (-1, 1):
            b.grid(
                "Face",
                lambda t, v: p + h * side + a * (2 * t - 1) + d * (2 * v - 1),
                2,
                2,
                mat,
            )


block(p, lateral * 0.071, normal * 0.029, axis * 0.026, gold)
for side in (-1, 1):
    center = p + lateral * 0.041 * side
    block(center, lateral * 0.012, normal * 0.0296, axis * 0.011, knot)
    for k in (-1, 1):
        tube(
            lambda t: p
            + axis * 0.025 * side
            + normal * 0.029 * k
            + lateral * 0.142 * (t - 0.5),
            0.0031,
            brass,
            9,
        )
tube(lambda t: origin.lerp(V((-0.104, -0.186, 1.149)), t), 0.018, knot, 9)
# Patched sleeve caps, rolled linen and a bare forearm on either side.
for side in (-1, 1):
    s = "." + str(side)
    a, e, w, c = arms[side]
    b.bone = "Spine"
    cloth(
        lambda t, v: a
        + V(
            (
                0.09 * sin(pi * v) * sin(t * tau),
                0.086 * sin(pi * v) * cos(t * tau),
                0.084 * cos(pi * v),
            )
        ),
        33,
        17,
        back,
        lambda t, v: px(370 + 9 * sin(t * tau), 113 + 21 * v),
    )
    b.bone = "Arm" + s
    axis = (e - a).normalized()
    across = axis.cross(Y).normalized()
    depth = axis.cross(across)

    def sleeve(t, v):
        u = t * tau
        r = (
            0.083
            + 0.013 * sin(pi * v)
            + 0.007 * sin(8 * u + v * 3)
            + 0.007 * cos(21 * v + 2 * sin(4 * u))
        )
        return a.lerp(e, -0.112 + 1.015 * v) + r * (across * sin(u) + depth * cos(u))

    cloth(
        sleeve,
        44,
        26,
        back,
        lambda t, v: px(377 + 16 * v + 8 * sin(t * tau + 2 * v), 111 + 56 * v),
    )
    b.grid(
        "Sleeve return",
        lambda t, v: sleeve(t, 0).lerp(a - axis * 0.089, v),
        44,
        8,
        worn,
    )
    b.grid("Sleeve lining", lambda t, v: sleeve(t, 1).lerp(e, v), 44, 6, night)
    for j in range(2):

        def cap(t, v):
            u = t - 0.03 * j
            p = sleeve(u, 0.258 * j + 0.36 * v + 0.034 * cos(11 * t))
            return p + (across * sin(tau * u) + depth * cos(tau * u)) * (
                0.013 + 0.014 * v
            )

        cloth(
            cap,
            44,
            13,
            front,
            lambda t, v: px(384 + 7 * v + 6 * sin(t * tau), 117 + 8 * j + 10 * v),
        )
        tube(lambda t: cap(t, 1), 0.004, knot, 44)
        for i in range(33):
            tube(lambda t: cap((i + 0.43 * t) / 33, 0.939 + 0.077 * t), 0.0021, hemp, 5)
    for j in range(4):
        tube(
            lambda t: sleeve(t, 0.782 + 0.054 * j), 0.016, linen if j % 2 else hemp, 47
        )
    sphere(e, (0.057, 0.058, 0.057), flesh, 18)
    b.bone = "Forearm" + s
    # Carry the wrist to the corner of the seat and flatten the underside
    # of the forearm slightly where it rests against the oak.
    if side < 0:
        w = w + V((-0.018, 0.027, -0.008))
    axis = (w - e).normalized()
    across = axis.cross(Z).normalized()
    depth = axis.cross(across)

    def forearm(t, v):
        u = t * tau
        r = 0.056 - 0.024 * v + 0.012 * sin(pi * v) + 0.004 * sin(4 * u + v)
        p = e.lerp(w, v) + r * (across * sin(u) + depth * cos(u))
        if side < 0 and p.z < 1.304:
            p.z = 1.304 - (1.304 - p.z) * 0.32
        return p

    cloth(
        forearm,
        42,
        23,
        front,
        lambda t, v: px(432 - 26 * v + 4 * sin(t * tau), 211 + 29 * v),
    )

    # A tapered carpal dome seals the elliptical distal opening even
    # at maximum forearm pronation in the forward palm strike.
    def carpal(t, v):
        return w.lerp(forearm(t, 1), cos(0.5 * pi * v)) + axis * (
            0.024 * sin(0.5 * pi * v)
        )

    b.grid("Carpal arch", carpal, 42, 10, flesh)
    for j in range(6):
        tube(
            lambda t: forearm(0.147 * j + 0.021 * sin(t * 6 + j), 0.164 + 0.799 * t),
            lambda t: 0.00161 * sin(t * pi),
            skin,
            15,
        )
nail = material("Sawdust", (0.302, 0.157, 0.086))
crease = material("Crease", (0.104, 0.043, 0.029))
knuckle = material("Sun on the knuckles", (0.212, 0.106, 0.065))
for side in (-1, 1):
    s = "." + str(side)
    a, e, w, c = arms[side]
    b.bone = "Hand" + s
    # The outside edge of the little finger just grazes the oak in the
    # resting pose. Tuck the thumb behind the radial side of the palm.
    rows = [list(path) for path in digits[side]]
    if side < 0:
        w = w + V((-0.018, 0.027, -0.008))
        for j, path in enumerate(rows):
            for k, p in enumerate(path):
                delta = V((-0.024, 0.033 + 0.003 * k + 0.0046 * j, -0.0007 * k))
                if j == 0:
                    delta += V((0.012, 0.019 + 0.003 * k, 0.011 * k))
                path[k] = p + delta
    if side < 0:
        anchors = [p[0] for p in rows]
    sphere(w, (0.032, 0.029, 0.029), flesh, 18)
    # Follow the arc under the four measured knuckles. Allow the dorsal
    # tendons to disappear into a continuous skin as the hand bends.
    d = (rows[4][0] - rows[1][0]).normalized()
    sign = -side

    def palm(t, v):
        turn = t * tau
        x = (1 + sin(turn)) * 0.5
        u = min(2, int(3 * x))
        edge = rows[1 + u][0].lerp(rows[2 + u][0], 3 * x - u)
        edge += V((0, 0, 0.006 * sin(3 * pi * x) ** 2 - 0.009)) if side < 0 else V()
        collar = 1 - 0.39 * max(0, 1 - v * 6) ** 2
        arch = (0.026 - 0.014 * v + 0.004 * sin(pi * v)) * collar
        return (
            w.lerp(edge, v)
            + d * (0.033 - 0.023 * v) * collar * sin(turn)
            - sign * Y * arch * cos(turn)
            - Y * 0.004 * sin(pi * v)
        )

    b.grid("Palm", palm, 44, 15, flesh)
    tube(lambda t: w.lerp(rows[0][0], t), lambda t: 0.023 - 0.006 * t, flesh, 13)
    for j, path in enumerate(rows):
        node = path[0]
        if j:
            lane = (j - 1) / 3
            angle = (
                asin(2 * lane - 1) / tau if sign > 0 else 0.5 - asin(2 * lane - 1) / tau
            )
            tube(
                lambda t: palm(
                    angle * 0.82 + (0.09 if sign < 0 else 0), 0.16 + 0.78 * t
                ),
                lambda t: 0.00136 * sin(pi * t),
                knuckle,
                12,
            )
        b.bone = names[j] + s

        def finger(t):
            i = min(2, max(0, int(3 * t)))
            r = 3 * t - i
            start, end = path[i], path[i + 1]
            ta = (end - path[i - 1]) * 0.5 if i else end - start
            tb = (path[i + 2] - start) * 0.5 if i < 2 else end - start
            return (
                start.lerp(end, r * r * (3 - 2 * r))
                + ta * r * (1 - r) ** 2
                - tb * r * r * (1 - r)
                - Y * 0.003 * sin(t * pi)
            )

        radius = 0.0131 - 0.00049 * j

        def profile(t):
            return radius * (1.01 - 0.264 * t + 0.08 * cos(6 * pi * t))

        tube(finger, profile, flesh, 24)
        sphere(node, (radius * 1.12,) * 3, knuckle, 12)
        sphere(path[-1], (radius * 0.813,) * 3, flesh, 12)
        tangent = (path[-1] - path[-2]).normalized()
        across = tangent.cross(Y).normalized()
        normal = tangent.cross(across)

        def nailcap(u, v):
            a = tau * u
            return (
                finger(0.917)
                + normal * (radius * 0.752 + 0.0013 * sin(pi * v) * cos(a))
                + across * (0.005 * sin(pi * v) * sin(a))
                + tangent * (0.0065 * cos(pi * v))
            )

        b.grid("Paring", nailcap, 13, 8, nail)
        for k in (0.312, 0.356, 0.638, 0.679):
            tangent = (finger(k + 0.02) - finger(k - 0.02)).normalized()
            across = tangent.cross(Y).normalized()
            normal = tangent.cross(across)
            tube(
                lambda t: finger(k)
                + profile(k) * (normal * cos(t - 0.5) + across * sin(t - 0.5)),
                lambda t: 0.00074 * sin(pi * t),
                crease,
                7,
            )
        b.bone = "Hand" + s
# The oak seat is being rejoined. Plane marks, paired dowels, checks
# in the end grain, and a tiny incised monogram on the unseen side.
b.bone = "Implement"


def plank(t, v, edge=-1):
    u = 2 * t - 1
    split = 0.019 * sin(7 * t) * v**31 + 0.012 * cos(t * 11) * v**26
    return heel.lerp(head, v) + V(
        (
            0.109 * u + 0.002 * sin(11 * v + 2 * t),
            edge
            * (0.066 + 0.0017 * sin(31 * t + 2 * v) + 0.0013 * cos(t * 14 + v * 3)),
            split,
        )
    )


for edge in (-1, 1):
    cloth(
        lambda t, v: plank(t, v, edge),
        39,
        58,
        front,
        lambda t, v: px(133 + 47 * t + 21 * v, 579 - 224 * v),
    )
    cloth(
        lambda t, v: plank((1 + edge) * 0.5, v, 2 * t - 1),
        9,
        47,
        front,
        lambda t, v: px(173 + 14 * t + 21 * v, 577 - 207 * v),
    )
    cloth(
        lambda t, v: plank(t, (1 + edge) * 0.5, 2 * v - 1),
        39,
        9,
        front,
        lambda t, v: px(151 + 38 * t, 373 + 57 * v),
    )
    for i in range(19):
        u = rng.uniform(0.026, 0.974)
        v = rng.uniform(0.043, 0.918)
        span = min(0.982 - v, rng.uniform(0.039, 0.267))
        tube(
            lambda t: plank(u + 0.011 * sin(7 * t + i), v + t * span, edge),
            lambda t: 0.0017 * sin(pi * t),
            knot if i % 4 else wood,
            11,
        )
    for i in (0.226, 0.776):
        p = plank(i, 0.837, edge)
        tube(lambda t: p + Y * edge * (0.006 * t - 0.002), 0.012, knot, 6)
        loop(p + Y * edge * 0.004, X * 0.012, Z * 0.012, 0.002, wood, 17)
    for i in range(5):
        u = 0.137 + i * 0.16
        tube(
            lambda t: plank(u + 0.013 * sin(9 * t + i), (0.076 + 0.014 * i) * t, edge),
            lambda t: 0.0026 * (1 - t),
            night,
            15,
        )
for k in (0, 1):
    for edge in (-1, 1):
        tube(lambda t: plank(k, t, edge), 0.0036, wood, 37)


# Preserve the sister's hand-cut initial and the little leaf above it.
def mark(fn):
    tube(
        lambda t: plank(*fn(t), 1) + Y * 0.001,
        lambda t: 0.0019 * sin(t * pi) ** 0.5,
        night,
        18,
    )


mark(lambda t: (0.48 + 0.076 * sin(5.71 * t), 0.798 - 0.049 * t))
mark(lambda t: (0.37 + 0.227 * t, 0.741 + 0.003 * sin(8 * t)))
for side in (-1, 1):
    mark(lambda t: (0.479 + side * 0.076 * sin(pi * t), 0.803 + 0.019 * t))
# The strike shakes loose small curled shavings from the braced seat.
for i in range(9):
    b.bone = "Chip." + str(i)

    def curl(t, v):
        a = t * (5.316 + 0.427 * i)
        return hip + V(
            ((0.01 + 0.01 * t) * sin(a), 0.035 * t + 0.007 * v, 0.009 * cos(a))
        )

    b.grid("Oak curl", curl, 14, 3, pale if i % 2 else wood)
finish(body, rig, None)
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
    # Let the wrist and the intervening skin flex with both bones. The
    # hanging fingers spring from the palm before curling under its edge.
    if name in ("Forearm.-1", "Hand.-1"):
        wrist = V((-0.363, -0.305, 1.383))
        bend = ease((0.066 - (v.co - wrist).length) / 0.04)
        if bend > 0:
            weight = 1 - 0.32 * bend if name == "Hand.-1" else 0.68 * bend
            bind(v, {"Hand.-1": weight, "Forearm.-1": 1 - weight})
    if name in {label + ".-1" for label in names}:
        j = names.index(name.split(".")[0])
        start = anchors[j]
        flex = ease(((v.co - start).length - 0.009) / 0.053)
        bind(v, {"Hand.-1": 1 - flex, name: flex})
    if name.startswith("Thigh"):
        s = name[5:]
        a, k, h = legs[s]
        low = ease((k.z + 0.104 - z) / 0.219)
        high = ease((z - 0.889) / 0.136)
        bind(v, {"Shin" + s: low, "Thigh" + s: 1 - low - high, "Root": high})
    if name.startswith("Tail"):
        s = name[4:]
        loose = ease((1.17 - z) / 0.339)
        knee = ease((-y - 0.016) / 0.173) * ease((1.14 - z) / 0.234)
        bind(
            v,
            {
                "Root": (1 - loose) * (1 - knee),
                "Tail" + s: loose * (1 - knee),
                "Thigh" + s: knee,
            },
        )
    elif name == "Rag":
        flow = ease((1.12 - z) / 0.276)
        bind(v, {"Rag": flow * 0.58, "Root": 1 - flow, "Thigh.1": flow * 0.42})
    elif name == "Spine" and z > 1.612 and x * x + y * y < 0.012:
        turn = ease((z - 1.612) / 0.095)
        bind(v, {"Head": turn, "Spine": 1 - turn})
    elif name == "Spine" and z < 1.361:
        bend = ease((z - 1.137) / 0.192)
        bind(v, {"Root": 1 - bend, "Spine": bend})
counts = dict(Idle=116, Move=40, Attack=60, Hit=18, Victory=79, Yield=61)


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
    rub = beat("Idle", 0.071, 0.296, 0.446, 0.621)
    notice = beat("Idle", 0.441, 0.656, 0.728, 0.961)
    plant = beat("Attack", 0.022, 0.147, 0.217, 0.442)
    chamber = beat("Attack", 0.109, 0.303, 0.366, 0.495)
    push = beat("Attack", 0.341, 0.514, 0.563, 0.717)
    linger = beat("Attack", 0.547, 0.688, 0.732, 0.892)
    draw = beat("Attack", 0.688, 0.824, 0.873, 0.989)
    pain = beat("Hit", 0.009, 0.179, 0.253, 0.649)
    catch = beat("Hit", 0.153, 0.438, 0.592, 0.98)
    test = beat("Victory", 0.064, 0.206, 0.443, 0.644)
    knuckle = beat("Victory", 0.111, 0.234, 0.26, 0.342) + beat(
        "Victory", 0.312, 0.394, 0.433, 0.511
    )
    nod = beat("Victory", 0.546, 0.647, 0.676, 0.817)
    proud = beat("Victory", 0.526, 0.948)
    tired = beat("Yield", 0.013, 0.473)
    lean = beat("Yield", 0.312, 0.931)
    shift = V(
        (
            -0.042 * pace
            - 0.018 * breath
            - 0.029 * rub
            + 0.017 * notice
            - 0.069 * plant
            - 0.014 * chamber
            + 0.021 * push
            + 0.013 * linger
            - 0.027 * draw
            - 0.044 * pain
            - 0.081 * catch
            - 0.049 * test
            + 0.043 * proud
            - 0.05 * tired
            - 0.057 * lean,
            0.012 * breath
            - 0.035 * rub
            + 0.019 * notice
            + 0.013 * plant
            - 0.064 * chamber
            - 0.281 * push
            - 0.203 * linger
            - 0.037 * draw
            + 0.084 * pain
            - 0.063 * catch
            - 0.051 * test
            + 0.029 * proud
            - 0.072 * tired
            - 0.061 * lean,
            0.007 * breath
            - 0.019 * pace**2
            - 0.023 * rub
            - 0.041 * plant
            - 0.056 * chamber
            - 0.087 * push
            - 0.062 * linger
            - 0.023 * draw
            - 0.057 * pain
            - 0.092 * catch
            - 0.036 * test
            + 0.008 * proud
            - 0.057 * tired
            - 0.106 * lean,
        )
    )
    yaw = (
        0.147 * pace
        - 0.089 * rub
        + 0.164 * notice
        + 0.166 * plant
        + 0.233 * chamber
        - 0.577 * push
        - 0.239 * linger
        + 0.154 * draw
        + 0.341 * pain
        - 0.108 * catch
        - 0.178 * test
        + 0.149 * proud
        - 0.116 * tired
        + 0.141 * lean
    )
    bend = (
        0.034 * pace**2
        + 0.016 * breath
        + 0.117 * rub
        - 0.081 * notice
        + 0.06 * plant
        - 0.071 * chamber
        + 0.294 * push
        + 0.074 * linger
        + 0.057 * draw
        - 0.197 * pain
        + 0.191 * catch
        + 0.154 * test
        - 0.043 * proud
        + 0.116 * tired
        + 0.231 * lean
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, bend)
        @ Q(
            Y,
            0.034 * pace
            - 0.081 * rub
            - 0.092 * plant
            + 0.073 * chamber
            + 0.106 * push
            - 0.082 * linger
            - 0.163 * pain
            - 0.104 * catch
            - 0.149 * test
            - 0.087 * tired
            - 0.129 * lean,
        )
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.884 * yaw
            - 0.54 * rub
            + 0.422 * notice
            - 0.262 * plant
            - 0.279 * chamber
            - 0.31 * push
            - 0.196 * linger
            + 0.092 * draw
            - 0.43 * pain
            + 0.117 * catch
            - 0.614 * test
            + 0.149 * proud
            - 0.382 * tired
            - 0.146 * lean,
        )
        @ Q(
            X,
            0.032 * pace
            + 0.046 * breath
            + 0.342 * rub
            - 0.098 * notice
            + 0.184 * plant
            + 0.039 * chamber
            - 0.073 * push
            + 0.091 * linger
            - 0.177 * pain
            + 0.212 * catch
            + 0.274 * test
            + 0.237 * nod
            - 0.136 * proud
            + 0.194 * tired
            + 0.284 * lean,
        )
        @ Q(
            Y,
            -0.126 * rub
            + 0.112 * notice
            + 0.149 * plant
            - 0.129 * push
            + 0.187 * pain
            - 0.217 * test
            - 0.083 * lean,
        ),
    )
    key(
        "Cramp",
        Q(
            X,
            -0.19 * abs(pace)
            - 0.081 * rub
            - 0.08 * plant
            - 0.23 * chamber
            - 0.187 * push
            - 0.271 * linger
            - 0.131 * pain
            - 0.237 * catch
            - 0.17 * test
            - 0.192 * lean,
        )
        @ Q(
            Y,
            0.192 * pace
            - 0.061 * plant
            - 0.127 * chamber
            + 0.229 * push
            - 0.196 * linger
            + 0.082 * draw
            + 0.226 * pain
            - 0.112 * catch
            + 0.212 * knuckle
            - 0.091 * tired,
        ),
    )
    key(
        "Satchel",
        Q(
            X,
            -0.159 * abs(pace)
            - 0.107 * plant
            - 0.216 * push
            - 0.249 * linger
            - 0.214 * pain
            - 0.114 * test
            - 0.221 * lean,
        )
        @ Q(
            Y,
            -0.084 * pace
            - 0.093 * chamber
            - 0.189 * push
            - 0.079 * linger
            - 0.132 * catch,
        ),
    )
    key(
        "Rag",
        Q(
            X,
            -0.232 * abs(pace)
            - 0.093 * rub
            - 0.146 * plant
            - 0.191 * push
            - 0.132 * linger
            - 0.171 * pain
            - 0.123 * catch
            - 0.147 * test
            - 0.187 * lean,
        )
        @ Q(
            Y,
            -0.139 * abs(pace)
            - 0.164 * chamber
            - 0.21 * push
            - 0.176 * pain
            - 0.137 * lean,
        ),
    )
    for side in (-1, 1):
        s = "." + str(side)
        a, k, h = legs[s]
        step = beat("Attack", 0.184, 0.438, 0.678, 0.945) if side > 0 else 0
        foot = (
            h
            + Y * (0.151 * side * cos(p) * walk - 0.261 * step)
            + Z * (0.072 * max(0, side * pace) ** 2 + 0.341 * step * (1 - step))
        )
        upper, lower, ext = solve(a, k, h, foot - a - shift)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted())
        key(
            "Tail" + s,
            Q(
                X,
                0.189 * side * walk * cos(p)
                - 0.27 * step
                + 0.144 * chamber
                - 0.118 * push
                - 0.087 * catch
                - 0.153 * lean,
            )
            @ Q(
                Y,
                -side
                * (0.064 * abs(pace) + 0.073 * chamber + 0.127 * push + 0.166 * lean),
            ),
        )
    # World-space seat plant. Let the elbow move out to the side
    # while the wrist stays fixed, including the lean of the plank.
    a, e, w, c = arms[-1]
    shoulder = hip + shift + spine @ (a - hip)
    rock = 0.012 * plant - 0.016 * push + 0.011 * linger - 0.007 * draw + 0.009 * lean
    seat_q = Q(X, 0.059 * pace + 0.009 * push - 0.007 * catch) @ Q(
        Y, 0.046 * walk * cos(p) + rock
    )
    base = (
        heel
        + Y * 0.117 * pace
        + Z * (0.123 * walk + 0.014 * pace * pace + 0.11 * abs(rock) + 0.00064 * push)
    )
    target = base + seat_q @ (w - heel)
    upper, lower, ext = solve(a, e, w, spine.inverted() @ (target - shoulder))
    key("Arm.-1", upper, ext)
    key("Forearm.-1", upper.inverted() @ lower)
    key("Hand.-1", (spine @ lower).inverted() @ seat_q)
    key("Implement")
    for j, label in enumerate(names):
        key(
            label + ".-1",
            Q(
                X,
                -0.068 * breath
                - 0.104 * pace
                - 0.171 * rub
                - 0.39 * plant
                - 0.266 * chamber
                - 0.367 * push
                - 0.312 * pain
                - 0.199 * catch
                + 0.094 * test
                - 0.222 * lean,
            )
            @ Q(
                Y, 0.127 * rub * sin(p * 7 + j * 0.718) + 0.172 * knuckle - 0.137 * push
            ),
        )
    # Right side of the image. Start at the belt, wind up with the
    # near foot, then open all five fingers as he presses forward.
    a, e, w, c = arms[1]
    shoulder = hip + shift + spine @ (a - hip)
    open_hand = beat("Attack", 0.156, 0.431, 0.648, 0.869)
    reach = beat("Attack", 0.352, 0.523, 0.558, 0.762)
    gather = beat("Attack", 0.081, 0.237, 0.692, 0.876)
    arm_target = w + V(
        (
            0.041 * pace
            + 0.022 * rub
            + 0.132 * gather
            - 0.057 * chamber
            - 0.097 * linger
            - 0.112 * pain
            - 0.147 * catch
            - 0.198 * test
            - 0.056 * proud
            - 0.161 * tired
            - 0.023 * lean,
            -0.051 * abs(pace)
            - 0.042 * rub
            - 0.036 * plant
            - 0.151 * gather
            - 0.039 * chamber
            - 0.056 * linger
            - 0.184 * pain
            - 0.157 * catch
            - 0.181 * test
            - 0.061 * knuckle
            - 0.079 * tired
            - 0.051 * lean,
            0.009 * breath
            - 0.031 * pace
            + 0.026 * notice
            + 0.148 * gather
            + 0.101 * chamber
            + 0.084 * linger
            + 0.126 * pain
            + 0.208 * catch
            + 0.158 * test
            + 0.103 * knuckle
            + 0.173 * tired
            - 0.109 * lean,
        )
    )
    push_target = V((0.013, -1.11, 1.232))
    local = arm_target.lerp(a + spine.inverted() @ (push_target - shoulder), reach)
    upper, lower, ext = solve(a, e, w, local - a)
    key("Arm.1", upper, ext)
    key("Forearm.1", upper.inverted() @ lower)
    roll = Q(
        Z,
        0.11 * pace
        + 0.139 * rub
        + 0.239 * plant
        + 0.197 * chamber
        + 0.285 * catch
        - 0.132 * test
        + 0.37 * knuckle
        - 0.179 * tired,
    ) @ Q(
        Y,
        0.052 * breath
        + 0.108 * pain
        + 0.418 * catch
        + 0.27 * test
        + 0.198 * knuckle
        + 0.205 * tired,
    )
    press = Q((X - Z).normalized(), pi - 0.092)
    orient = (spine @ roll).slerp(press, open_hand)
    key("Hand.1", (spine @ lower).inverted() @ orient)
    for j, label in enumerate(names):
        key(
            label + ".1",
            Q(
                Z,
                (
                    -0.092 * pace
                    - 0.246 * chamber
                    + 0.19 * push
                    - 0.302 * linger
                    - 0.128 * pain
                    - 0.248 * catch
                    - 0.437 * test
                    - 0.339 * knuckle
                    + 0.14 * lean
                )
                * (0.53 + 0.127 * j),
            )
            @ Q(Y, (j - 2) * (0.098 * push + 0.069 * open_hand + 0.043 * catch)),
        )
    # Delayed fall from the edge of the shaken board. Prevent pieces
    # from showing in the opening or closing crossfade.
    for i in range(9):
        age = t * 60 - 28 - 0.79 * i
        visible = beat(
            "Attack",
            (28 + 0.79 * i) / 60,
            (31 + 0.79 * i) / 60,
            (43 + 0.79 * i) / 60,
            (48 + 0.79 * i) / 60,
        )
        q = min(1, max(0, age / (14 + i % 4)))
        if visible == 0:
            q = 0
        p0 = head + V((-0.103 + 0.021 * i, -0.073, -0.029 - 0.031 * sin(i) ** 2))
        pos = (
            p0
            + X * (0.157 * cos(i * 6.61) * q)
            - Y * ((0.174 + 0.067 * sin(i)) * q)
            + Z * (0.066 * sin(4 * q) - 1.121 * q * q)
        )
        name0 = "Chip." + str(i)
        key(name0, Q(Z, i + 0.419 * q) @ Q(X, (5 + i) * q), pos - hip - shift)
        chip = rig.pose.bones[name0]
        chip.scale = V((1, 1, 1)) * max(0.0001, visible)
        chip.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
