"""Soren Rooke, cart awning painter. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
import bmesh
from pathlib import Path
from math import sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/soren_rooke"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Soren Rooke" and len(body.data.vertices) > 0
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
    ankle = V((side * 0.203, -side * 0.081, 0.13))
    start = hip + X * 0.109 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.121
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)


arms = {}
names = ["Thumb", "Index", "Middle", "Ring", "Little"]
digits = {}
grip = V((-0.166, -0.309, 1.102))
roller = grip - Z * 0.206
for side in (-1, 1):
    s = "." + str(side)
    a = V((side * 0.186, 0.008, 1.466))
    if side < 0:
        e = V((-0.304, -0.079, 1.232))
        w = grip + V((-0.043, 0.056, 0.063))
        rows = [
            [
                grip + V((x, y, z))
                for x, y, z in [
                    (0.026, 0.014, 0.054),
                    (0.052, -0.012, 0.039),
                    (0.053, -0.038, 0.017),
                    (0.041, -0.043, -0.015),
                ]
            ]
        ]
        for i in range(4):
            rows.append(
                [
                    grip
                    + V(
                        (
                            0.031 - 0.021 * i - 0.007 * t,
                            -0.014 - 0.026 * sin(pi * t) + 0.034 * t * t,
                            0.038 - 0.074 * t,
                        )
                    )
                    for t in (0, 0.333, 0.667, 1)
                ]
            )
    else:
        e = V((0.392, -0.061, 1.229))
        w = V((0.29, -0.223, 1.066))
        rows = [
            [
                w + V((x, y, z))
                for x, y, z in [
                    (-0.032, -0.007, 0.009),
                    (-0.061, -0.014, 0.017),
                    (-0.078, -0.029, 0.013),
                    (-0.094, -0.033, 0.003),
                ]
            ]
        ]
        for i in range(4):
            rows.append(
                [
                    w
                    + V(
                        (
                            -0.028 + 0.021 * i - 0.039 * t,
                            -0.029 - 0.019 * sin(pi * t) + 0.008 * t,
                            -0.051 - 0.071 * t + 0.016 * i * t,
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
    joint("Hem" + s, hip + X * 0.112 * side, hip + X * 0.257 * side - Z * 0.481, "Root")
    start = V((side * 0.191, 0.084, 1.476))
    mid = V((side * 0.324, 0.181, 0.911))
    joint("Cape" + s, start, mid, "Spine")
    joint("Train" + s, mid, V((side * 0.411, 0.248, 0.313)), "Cape" + s)
joint("Implement", grip, roller, "Hand.-1")
joint("Roller", roller, roller + X * 0.113, "Implement")
joint("Rag", V((0.183, -0.123, 1.144)), V((0.253, -0.173, 0.741)), "Root")
for i in range(7):
    joint(f"Star.{i}", hip, hip + Z * 0.047, "Root")
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(966)
front = paint("Graven Road", folder / "march-concepts/soren_rooke.webp")
back = paint("Cobbles", folder / "march-back-paintings/soren_rooke-rear.webp")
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
    d = (v - mid) * 2.688
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x *= 1.042 - 0.086 * ease((-z - 0.038) / 0.041)
    z *= 1.039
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
        "soren_rooke",
        rig,
        b,
        front,
        face,
        0.263,
        -0.253,
        1,
        False,
        0.501,
        0.00422,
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


# The centre of the chin was almost outside the painting. Keep it
# away from the dark background pixels and let its highlight roll
# into the jaw instead of mirroring the shadow under the lower lip.
def face_uv(i):
    u, v, d = lm[mirror[i] if fitted[i][0] > 0.5 else i]
    lower = ease((627 * v - 55) / 4.5)
    middle = ease((627 * u - 346) / 12)
    return (
        u + 0.011 * ease((343 - 627 * u) / 12) - 0.0085 * lower * middle,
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
x = 345 - 5 * np.sin(a) * np.cos(r * pi / 2) + 4 * np.sin(5 * v + a) * np.sin(v * pi)
z = 47 - 3 * np.cos(a) * np.cos(r * pi / 2) + 2 * np.sin(10 * a + 7 * v) * (1 - r)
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
    p = loc(0.088 * side, -0.003, -0.016)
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
    d = 0.246 * f
    upper = ease((v - 0.764) / 0.236)
    ridges = (
        0.009
        * sin(pi * v) ** 2
        * (max(0, cos(abs((a + pi) % tau - pi) - (0.173 + 1.466 * v)))) ** 27
    )
    r = 0.061 + 0.056 * (1 - v) ** 2 + 0.009 * f - 0.031 * upper + ridges
    front = (r + 0.005) * cos(a)
    return V(
        (
            0.009 * f + r * sin(a) * cos(d) + front * sin(d),
            -0.023 * f + r * sin(a) * sin(d) - front * cos(d) + 0.014 * (1 - v),
            1.437 + 0.267 * v,
        )
    )


cloth(neck, 60, 31, front, lambda t, v: px(341 + 6 * cos(t * tau + v), 95 - 14 * v))
b.bone = "Head"
curls = [
    material(f"Smoked oak {i}", c)
    for i, c in enumerate(
        [
            (0.013, 0.007, 0.004),
            (0.031, 0.016, 0.009),
            (0.039, 0.021, 0.017),
            (0.057, 0.036, 0.024),
            (0.088, 0.056, 0.039),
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
        (0.091 + r) * sin(a) * sin(p),
        (0.106 + r) * cos(a) * sin(p) - 0.014,
        0.011 + (0.112 + r) * cos(p),
    )


b.grid("Hair", lambda t, v: cap(t * tau, v), 43, 17, curls[0])
# Corkscrews falling left across the forehead. Vary pitch, radius
# and the position of the free ends to break up the crown.
for i in range(84):
    a = tau * i / 84
    top = 0.271 + 0.437 * rng.random()
    start = cap(a, top)
    end = cap(a + 0.24 * sin(6 * i), 1.031, 0.013) - up * (
        0.011 + 0.036 * rng.random() - 0.023 * max(0, cos(a))
    )
    h = cap(a, 0.733, 0.031 + 0.029 * sin(i * 4))

    def ringlet(t):
        twist = 17 * t + i * 2.166 + 3.1 * sin(4 * i + t)
        r = 0.013 + 0.004 * cos(i * 3)
        return arc(start, h, end, t) + r * (
            right * cos(twist) + forward * sin(twist) + up * sin(twist + 0.518)
        )

    lock(ringlet, 0.0111, i % 4, 53)
    if i % 2 == 0:
        tube(lambda t: ringlet(t) + up * 0.006 + forward * 0.004, 0.00168, curls[4], 28)
for i in range(37):
    a = tau * i / 37
    p = cap(a, 0.344)
    q = cap(a, 0.641, 0.034)
    h = loc(0.044 * sin(a), -0.027 + 0.071 * cos(a), 0.169 + 0.021 * cos(7 * a))
    lock(
        lambda t: arc(p, h, q, t)
        + right * 0.009 * cos(14 * t + 2 * i)
        + up * 0.012 * sin(13 * t + 0.47 * i),
        0.0119,
        i % 3,
        27,
    )
for i in range(16):
    p = cap(0.036 + 0.031 * i, 0.827)
    q = loc(-0.071, 0.116, 0.127 + 0.017 * sin(4 * i))
    r = loc(-0.081 + 0.016 * sin(i), 0.057, 0.029 + 0.022 * cos(i * 1.267))
    lock(
        lambda t: arc(p, q, r, t) + up * 0.009 * sin(17 * t + 0.571 * i),
        0.0073,
        i % 4,
        46,
    )
for side in (-1, 1):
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
            + up * (0.017 + 0.012 * abs(sin(6 * t)) + 0.008 * cos(2 * j))
            + out * 0.006
            - right * 0.006 * side
        )
        end = p - up * (0.008 + 0.011 * t + 0.014 * sin(j * 4.2) ** 2) + out * 0.004
        lock(
            lambda t: arc(head, p + out * 0.024, end, t)
            + right * 0.004 * sin(9 * t + j * 2.71),
            0.0074,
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
            0.00351,
            j % 2,
            13,
        )
    for j in range(12):
        p = loc(0.091 * side, 0.011, 0.027 - 0.007 * j)
        r = along(0.301) + right * side * 0.008
        lock(
            lambda t: arc(p, loc(0.107 * side, 0.026, -0.039), r, t), 0.0067, j % 3, 18
        )
    for j in range(22):
        f = j / 21
        p = along(0.633 + 0.361 * f)
        q = p + up * 0.016 + forward * 0.013
        r = p + forward * 0.009 - up * (0.013 + 0.011 * sin(j * 7) ** 2)
        lock(
            lambda t: arc(q, p + forward * 0.021, r, t)
            + 0.0019 * right * sin(13 * t + j),
            0.0049,
            j % 4,
            18,
        )
for side in (-1, 1):
    for i in range(14):
        f = i / 13
        p = cap((0.44 + 0.371 * f) * side, 0.763)
        q = loc(side * 0.136, 0.096 - 0.057 * f, 0.089 + 0.055 * cos(4 * i))
        r = loc(
            side * (0.118 + 0.015 * sin(i)),
            0.007 - 0.068 * f,
            -0.017 + 0.059 * sin(4 * i),
        )
        lock(
            lambda t: arc(p, q, r, t)
            + 0.016 * (right * cos(11 * t + 2.188 * i) + up * sin(13 * t + 2.174 * i)),
            0.0073,
            i % 4,
            41,
        )
    for i in range(17):
        p = points[17] + right * side * (0.016 * i / 17) + up * 0.004
        h = p + forward * 0.016 - up * 0.02
        r = p + forward * 0.004 - up * 0.041
        lock(
            lambda t: arc(p, h, r, t) + 0.0027 * sin(13 * t + i * 3) * right,
            0.0042,
            i % 3,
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
            (334 if side > 0 else 244) + 9 * sin(t * tau),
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
        lambda t, v: px((278 if side > 0 else 353) + 8 * sin(t * tau), (571 - 51 * v)),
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
        lambda t, v: px((337 if side > 0 else 255) + 10 * sin(t * tau), 511 - 28 * v),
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
sphere(hip, (0.192, 0.171, 0.178), night, 23)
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
            (1.192 * w + r) * sin(a),
            -(1.071 * d + r) * cos(a),
            z + 0.005 * cos(4 * a - 7 * v),
        )
    )


cloth(
    lambda t, v: blouse(t * tau, v),
    86,
    10,
    front,
    lambda t, v: px(339 + 8 * sin(6 * tau * t + v * 2), 192 - 34 * v),
)
b.grid("Liner", lambda t, v: blouse(t * tau, 0).lerp(hip, v), 86, 4, knot)
b.grid(
    "Collar return",
    lambda t, v: blouse(t * tau, 1).lerp(V((0, 0, 1.527)), v),
    86,
    4,
    strap,
)
b.bone = "Root"


def belt(t, v):
    a = t * tau
    return V(
        (
            (0.226 + 0.014 * v) * sin(a),
            -(0.183 + 0.033 * v) * cos(a),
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
# Waxed apron, a dusting of stars, rag tucked into the belt.
chalk = material("Cream distemper", (0.594, 0.417, 0.274))
rust = material("Brick", (0.246, 0.046, 0.027))
wine = material("Oxblood", (0.087, 0.011, 0.008))
ground = material("Ground pigment", (0.127, 0.039, 0.018))


def star(p, x, z, r, m):
    def body(t, v):
        return p + r * v * (x * sin(t * tau) + z * cos(t * tau)) * (
            0.494 if round(10 * t) % 2 else 1
        )

    b.grid("Star", body, 10, 3, m)


b.bone = "Hem.1"


def apron(t, v):
    a = (t - 0.5) * (3.838 - 0.971 * v) + 0.127 * v
    r = 0.221 + 0.119 * v + 0.008 * sin(14 * a + v * 5) + 0.011 * cos(9 * a + 4 * v)
    return V(
        (
            r * sin(a),
            -r * cos(a),
            1.11 - v * (0.451 + 0.031 * sin(a * 3) + 0.014 * cos(13 * a)),
        )
    )


cloth(apron, 72, 23, front, lambda t, v: px(256 + 112 * t, 274 + 119 * v))
for i in (0, 1):
    tube(lambda t: apron(i, t), 0.0049, worn, 23)
tube(lambda t: apron(t, 0.937), 0.0042, night, 64)
for i in range(73):
    t = 0.19 + 0.617 * rng.random()
    p = apron(t, 0.087 + 0.803 * rng.random()) - Y * 0.002
    r = 0.0011 + 0.0056 * rng.random()
    sphere(p, (r, r * 0.661, r * 1.22), chalk if i % 3 else rust, 6)
    if i % 7 == 0:
        tube(lambda t: p - Z * 0.039 * t, lambda t: r * (1 - 0.96 * t), chalk, 7)
b.bone = "Rag"
for i in range(3):

    def rag(t, v):
        return V(
            (
                0.158 + 0.046 * t + 0.026 * i + 0.056 * v + 0.014 * sin(8 * t + v),
                -0.169 - 0.021 * i - 0.016 * v + 0.019 * cos(8 * t + v * 4),
                1.126 - (0.262 + 0.041 * i + 0.061 * sin(5 * t + i)) * v,
            )
        )

    cloth(rag, 13, 16, front, lambda t, v: px(403 + 9 * t, 273 + 34 * v))
    tube(lambda t: rag(1, t), 0.0038, hemp, 21)
b.bone = "Spine"
for side in (-1, 1):

    def vest(t, v):
        a = side * (0.138 + 3.077 * t + 0.101 * v)
        r = 0.191 + 0.024 * sin(pi * v) + 0.006 * sin(a * 6 + v * 11) - 0.079 * v**6
        return V(
            (
                (r + 0.03) * sin(a),
                -r * cos(a),
                1.074 + 0.45 * v - 0.136 * max(0, cos(a)) ** 6 * v + 0.007 * cos(7 * a),
            )
        )

    cloth(vest, 39, 19, front, lambda t, v: px(308 + 6 * sin(t * tau), 201 - 38 * v))
    for k in (0, 1):
        tube(lambda t: vest(k, t), 0.0054, night, 21)

    def collar(t, v):
        a = side * (0.139 + 3.034 * t)
        r = 0.116 - 0.033 * v + 0.017 * sin(4 * a + v * 7)
        return V(
            (
                r * sin(a),
                -0.017 - r * cos(a),
                1.437 + 0.146 * v - 0.063 * cos(a) + 0.032 * v * sin(a * 3),
            )
        )

    cloth(collar, 32, 17, front, lambda t, v: px(313 + 5 * t, 132 - 12 * v))
    tube(lambda t: collar(t, 1), 0.0058, hemp, 23)
    b.grid("Tuck", lambda t, v: collar(t, 1).lerp(V((0, 0, 1.478)), v), 32, 6, worn)

    def strapcross(t, v):
        a = -0.796 + 1.687 * v + 0.176 * (t - 0.5)
        d = (0.235 - 0.036 * v + 0.016 * sin(pi * v)) * cos(
            ease((v - 0.872) / 0.128) * pi * 0.5
        )
        return V(
            (
                (0.247 - 0.034 * v) * sin(a),
                side * d * cos(a),
                1.079 + 0.449 * v - 0.024 * t + 0.023 * ease((v - 0.854) / 0.146),
            )
        )

    cloth(strapcross, 7, 26, front, lambda t, v: px(312 + 6 * t, 203 + 14 * v))
    for i in (0, 1):
        tube(lambda t: strapcross(i, t), 0.0041, worn, 27)
        for j in range(18):
            tube(lambda t: strapcross(i, (j + 0.488 * t) / 18), 0.00149, hemp, 5)
    for j in range(7):
        sphere(
            strapcross(0.5, j * 0.126 + 0.077) + Y * 0.004 * side,
            (0.0064,) * 3,
            brass,
            9,
        )
    loop(
        strapcross(0.5, 0.27) + Y * 0.007 * side,
        0.026 * (X + Z),
        0.019 * (X - Z),
        0.0047,
        brass,
        18,
    )


# Hand-cut acanthus stencil. Build a tile once, use it on the
# cape border and again as the negative on the printing cylinder.
def stencil(reverse):
    m = front.copy()
    m.name = "Burnished stencil" if reverse else "Printed homespun"
    image = bpy.data.images.new(m.name, 256, 512, alpha=False)
    v, u = np.mgrid[:512, :256]
    u = u / 256
    v = v / 512
    mask = np.zeros_like(v)
    for i in range(2):
        yy = (2 * v + 0.237 * i) % 1
        xx = u if i == 0 else 1 - u
        blade = yy - 0.123 - 0.751 * xx - 0.103 * np.sin(xx * tau)
        mask = np.maximum(mask, np.exp(-((blade / 0.036) ** 4)))
    for i in range(2):
        a = (u - 0.516) * 0.864
        d = v - 0.247 - 0.497 * i
        r = np.sqrt(a * a + d * d)
        tilt = np.arctan2(d, (1 - 2 * i) * a)
        c = np.sin(tilt + r * 19 + 0.63)
        mask = np.maximum(
            mask,
            np.exp(-((c / 0.422) ** 4))
            * smoothstep((0.205 - r) / 0.033)
            * smoothstep((r - 0.022) / 0.036),
        )
        for j in range(4):
            d0 = u - 0.097 - 0.245 * j
            d1 = v - 0.054 - 0.383 * (j % 2) - 0.49 * i
            t = np.exp(
                -(((d0 + (0.87 if j % 2 else -0.87) * d1) / 0.046) ** 2)
                - (d1 / 0.081) ** 2
            )
            mask = np.maximum(mask, smoothstep((t - 0.322) / 0.118))
    dye = np.random.default_rng(417)
    tooth = (
        dye.normal(1, 0.154, v.shape)
        + 0.084 * np.sin(u * 566)
        + 0.076 * np.sin(v * 948)
    )
    mask *= smoothstep((tooth - 0.652) / 0.193)
    if reverse:
        mask = 1 - mask
    rgb = (
        np.array([0.341, 0.076, 0.049])
        + mask[..., None] * np.array([0.481, 0.625, 0.493])
    ) * tooth[..., None]
    rgba = np.ones((512, 256, 4), np.float32)
    rgba[:, :, :3] = np.clip(rgb, 0, 1)
    image.pixels.foreach_set(rgba.ravel())
    image.update()
    image.pack()
    next(n for n in m.node_tree.nodes if n.type == "TEX_IMAGE").image = image
    return m


printcloth = stencil(False)
negative = stencil(True)
b.bone = "Cape.1"


def cape(t, v):
    a = 1.06 + 4.087 * t + 0.114 * v * sin(t * pi)
    r = 0.277 + 0.197 * v + 0.023 * cos(14 * a + v * 3) + 0.017 * sin(6 * a + v * 2)
    return V(
        (
            r * sin(a),
            0.08 - 0.646 * r * cos(a),
            1.479
            - v
            * (1.063 + 0.136 * cos(a) ** 2 + 0.083 * sin(a * 3) + 0.029 * cos(13 * a))
            - 0.019 * cos(a * 6),
        )
    )


cloth(cape, 93, 27, back, lambda t, v: px(277 + 73 * t, 167 + 266 * v))
for j in range(15):

    def fold(t, v):
        f = (j + 1.21 * t) / 15
        a = 1.06 + 4.087 * f
        return cape(f, v) + 0.026 * sin(pi * t) * V((sin(a), -cos(a), 0))

    cloth(fold, 12, 21, back, lambda t, v: px(274 + 34 * t, 166 + 262 * v))
    tube(lambda t: fold(0.991, t), 0.0027, wine, 24)
for sign in (-1, 1):

    def border(t, v):
        f = 0.5 + sign * (0.5 - 0.134 * t)
        return cape(f, v) + V((-sign * 0.031, -0.033 + 0.067 * t, 0.004 * sin(t * 7)))

    cloth(border, 19, 29, printcloth, lambda t, v: (t, v * 2.11))
    for j in (0, 1):
        tube(lambda t: border(j, t), 0.0047, rust, 31)
    for j in range(42):
        tube(
            lambda t: border(0.041, (j + 0.484 * t) / 42) - Y * 0.006, 0.0024, chalk, 5
        )
    for j in range(7):
        p = border(0.294, 0.081 + 0.136 * j)
        star(p + X * sign * 0.011, Y, Z, 0.018, chalk)
for j in range(75):
    p = cape(j / 75, 1)
    tube(
        lambda t: p
        + V((0.006 * sin(t * 7 + j), 0.004 * cos(t * 6), -0.042 * t * sin(j * 3) ** 2)),
        0.0029,
        wine,
        7,
    )
b.bone = "Spine"


# The neck opening rises at the nape. Front folds run down and
# across the clavicles into the pin, revealing the painted breast.
def mantle(t, v):
    a = t * tau
    c = cos(a)
    side = sin(a)
    f = 0.125 + 0.197 * v + 0.009 * sin(17 * v + 2 * a) + 0.007 * sin(5 * a + v)
    d = 0.103 + 0.152 * v + 0.012 * cos(15 * v + 3 * a)
    return V(
        (
            f * side,
            0.019 - d * c,
            1.579
            - 0.148 * v
            - 0.031 * c
            + 0.021 * sin(3 * a + v * 7)
            + 0.059 * max(0, c) ** 4 * v
            - 0.072 * max(0, -c) ** 4 * v,
        )
    )


cloth(mantle, 83, 27, back, lambda t, v: px(285 + 13 * sin(t * tau * 3), 122 + 31 * v))
b.grid("Underlap", lambda t, v: mantle(t, 1).lerp(V((0, 0.016, 1.34)), v), 83, 5, wine)
b.grid("Neck facing", lambda t, v: mantle(t, 0).lerp(V((0, 0, 1.514)), v), 83, 5, wine)
for j in range(3):

    def scarf(t, v):
        a = t * tau
        q = 0.043 + 0.261 * j + 0.367 * v + 0.027 * sin(t * tau * 3 + v * 2)
        return mantle(t, q) + V(
            (0.013 * sin(a), -0.019 * cos(a), 0.007 * cos(3 * a + v))
        )

    cloth(
        scarf,
        63,
        12,
        front,
        lambda t, v: px(389 + 16 * sin(t * tau * 3), 103 + 13 * v + j * 6),
    )
    b.grid(
        "Turn",
        lambda t, v: scarf(t, 1).lerp(mantle(t, 0.43 + 0.259 * j), v),
        63,
        4,
        wine,
    )
    tube(lambda t: scarf(t, 0), 0.0056, wine, 67)
    if j == 2:
        cloth(
            lambda t, v: scarf(t * 0.969, v) + Z * 0.009,
            67,
            12,
            printcloth,
            lambda t, v: (v, t * 2.437),
        )
buckle = V((0.086, -0.236, 1.457))
loop(buckle, X * 0.039, Z * 0.039, 0.0058, brass, 24)
tube(lambda t: buckle + Y * 0.079 * t, 0.017, brass, 11)
star(buckle - Y * 0.019, X, Z, 0.036, chalk)
# Rolled sleeves, exposed forearms and hand contours.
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
        lambda t, v: px(432 + 6 * sin(t * tau), 161 + 17 * v),
    )
    b.bone = "Arm" + s
    along = (e - a).normalized()
    cross = along.cross(Y).normalized()
    depth = along.cross(cross)

    def sleeve(t, v):
        u = t * tau
        r = (
            0.073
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
        lambda t, v: px(432 + 7 * sin(t * tau + 2 * v), 154 + 29 * v),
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
    sphere(e, (0.06, 0.06, 0.062), flesh, 13)
    b.bone = "Forearm" + s
    along = (w - e).normalized()
    cross = along.cross(Z).normalized()
    depth = along.cross(cross)

    def forearm(t, v):
        u = t * tau
        r = (
            0.057
            - 0.026 * v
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
            483 + 11 * v + 3 * sin(t * tau), 206 + 11 * v + 3 * cos(t * tau)
        ),
    )
    for j in range(3):
        tube(
            lambda t: forearm(t, 0.09 * j + 0.029 * sin(t * tau * 4 + j)),
            0.0147,
            linen if j != 1 else hemp,
            27,
        )
    loop(w, depth * 0.031, cross * 0.036, 0.0056, worn, 27)
    b.bone = "Hand" + s
    sphere(w, (0.034, 0.037, 0.033), flesh, 14)
    rows = digits[side]
    palm = w.lerp(rows[2][0], 0.606)
    sphere(palm, (0.043, 0.037, 0.041), flesh, 17)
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

        radius = 0.0122 - 0.00064 * j
        tube(
            finger,
            lambda t: radius * (1 - 0.217 * t + 0.057 * cos(6 * pi * t)),
            flesh,
            16,
        )
        sphere(knuckle, (radius * 1.027,) * 3, flesh, 9)
        sphere(path[-1], (radius * 0.826,) * 3, flesh, 9)
        if j:
            sphere(
                finger(0.919) + (-Y if side > 0 else -X) * 0.007,
                (0.005, 0.004, 0.006),
                skin,
                9,
            )
    b.bone = "Hand" + s
    tube(lambda t: w.lerp(palm, t), 0.031, flesh, 9)
    for i in range(13):
        p = palm + V((0.024 * sin(i * 4), -0.032 + 0.003 * sin(i), 0.02 * cos(i * 4)))
        sphere(p, (0.0037, 0.0032, 0.0036), rust if i % 2 else chalk, 7)
    b.bone = "Forearm" + s
    for i in range(2):
        loop(
            w - along * (0.019 + 0.013 * i),
            cross * 0.039,
            depth * 0.035,
            0.0047,
            knot if i else rust,
            19,
        )
# Slotted axle and a single continuous turn of the engraved face.
b.bone = "Implement"
tube(lambda t: grip + X * (t - 0.5) * 0.276, 0.0167, wood, 19)
for i in range(7):
    loop(grip + X * (i - 3) * 0.013, Y * 0.016, Z * 0.017, 0.0037, knot, 17)
for j in (-1, 1):
    p = grip + X * j * 0.131
    q = roller + X * j * 0.131
    tube(lambda t: p.lerp(q, t), 0.0083, brass, 11)
    tube(lambda t: q - X * j * 0.044 * t, 0.0093, iron, 9)
    for h in (p, q):
        sphere(h, (0.012,) * 3, brass, 9)
    loop(p, X * 0.017, Z * 0.021, 0.0047, knot, 17)
b.bone = "Roller"


def drum(t, v):
    a = t * tau
    return roller + V((0.227 * v - 0.1135, -0.057 * cos(a), 0.057 * sin(a)))


cloth(drum, 44, 17, negative, lambda t, v: (v, t))
for i in (0, 1):
    b.grid(
        "End grain",
        lambda t, v: drum(t, i).lerp(roller + X * (i - 0.5) * 0.227, v),
        44,
        4,
        wood,
    )
    tube(lambda t: drum(t, i), 0.0047, brass, 37)
    for k in range(7):
        sphere(
            drum(k / 7, i).lerp(roller + X * (i - 0.5) * 0.227, 0.257),
            (0.0046,) * 3,
            iron,
            7,
        )
for i in range(7):
    b.bone = f"Star.{i}"
    star(hip, X, Z, 0.081, brass)
    star(hip - Y * 0.002, X, Z, 0.069, chalk if i % 3 else rust)
    star(hip + Y * 0.002, X, Z, 0.069, chalk if i % 3 else rust)
    for j in range(5):
        a = tau * j / 5
        p = hip + 0.081 * (X * sin(a) + Z * cos(a))
        tube(lambda t: hip.lerp(p, t), 0.0044, brass, 6)
        sphere(p, (0.01, 0.006, 0.01), chalk, 8)
finish(body, rig, None)
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
    if name == "Hem.1":
        f = ease((1.124 - z) / 0.542)
        left = ease((0.181 - x) / 0.362)
        bind(v, {"Hem.1": f * (1 - left), "Hem.-1": f * left, "Root": 1 - f})
    elif name == "Cape.1":
        f = ease((1.495 - z) / 0.277)
        tail = ease((1.168 - z) / 0.439)
        left = ease((0.211 - x) / 0.422)
        w = {"Spine": 1 - f}
        for side, d in [(-1, left), (1, 1 - left)]:
            w[f"Cape.{side}"] = f * d * (1 - tail)
            w[f"Train.{side}"] = f * d * tail
        bind(v, w)
    elif name == "Spine" and z > 1.545 and x * x + y * y < 0.007:
        f = ease((z - 1.545) / 0.087)
        bind(v, {"Head": f, "Spine": 1 - f})
    elif name == "Spine" and z < 1.337:
        f = ease((z - 1.131) / 0.181)
        bind(v, {"Root": 1 - f, "Spine": f})
counts = dict(Idle=115, Move=40, Attack=73, Hit=22, Victory=93, Yield=64)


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
    # Load the stencil, reach high and lay down a descending trail
    # of stars. At the bottom the roller lifts clear before returning.
    breath = sin(p) * (name == "Idle")
    sight = beat("Idle", 0.014, 0.184, 0.271, 0.487)
    mix = beat("Idle", 0.374, 0.612, 0.761, 0.957)
    draw = beat("Attack", 0.011, 0.16, 0.194, 0.323)
    high = beat("Attack", 0.106, 0.312, 0.349, 0.484)
    press = beat("Attack", 0.314, 40 / 73, 40 / 73, 0.768)
    sweep = beat("Attack", 0.548, 0.687, 0.716, 0.851)
    check = beat("Attack", 0.711, 0.839, 0.863, 0.981)
    hit = beat("Hit", 0.012, 0.169, 0.218, 0.506)
    flinch = beat("Hit", 0.172, 0.413, 0.557, 0.964)
    sign = beat("Victory", 0.014, 0.193, 0.257, 0.471)
    flourish = beat("Victory", 0.131, 0.391, 0.673, 0.91)
    wave = beat("Victory", 0.376, 0.56, 0.641, 0.818)
    bow = beat("Victory", 0.66, 0.803, 0.857, 0.984)
    wipe = beat("Yield", 0.011, 0.367, 0.529, 0.79)
    lowerPaint = beat("Yield", 0.268, 0.961)
    shift = V(
        (
            0.044 * pace
            + 0.034 * sight
            - 0.048 * mix
            - 0.081 * draw
            + 0.064 * high
            + 0.031 * press
            - 0.063 * sweep
            + 0.045 * check
            - 0.077 * hit
            + 0.046 * flinch
            - 0.043 * sign
            + 0.066 * flourish
            - 0.113 * wave
            + 0.061 * bow
            + 0.048 * wipe
            - 0.068 * lowerPaint,
            0.014 * breath
            + 0.029 * sight
            - 0.033 * mix
            + 0.066 * draw
            - 0.057 * high
            - 0.414 * press
            - 0.051 * sweep
            - 0.023 * check
            + 0.137 * hit
            - 0.049 * flinch
            - 0.067 * sign
            + 0.027 * flourish
            - 0.094 * wave
            - 0.091 * bow
            - 0.108 * wipe
            - 0.142 * lowerPaint,
            -0.033 * pace**2
            + 0.008 * breath
            - 0.018 * sight
            - 0.03 * mix
            - 0.071 * draw
            + 0.008 * high
            - 0.167 * press
            - 0.103 * sweep
            - 0.033 * check
            - 0.074 * hit
            - 0.119 * flinch
            - 0.037 * sign
            + 0.014 * flourish
            - 0.048 * wave
            - 0.099 * bow
            - 0.077 * wipe
            - 0.201 * lowerPaint,
        )
    )
    yaw = (
        0.137 * pace
        + 0.149 * sight
        - 0.203 * mix
        - 0.421 * draw
        + 0.226 * high
        + 0.563 * press
        - 0.199 * sweep
        - 0.251 * check
        - 0.327 * hit
        + 0.286 * flinch
        + 0.265 * sign
        - 0.317 * flourish
        + 0.493 * wave
        - 0.261 * bow
        + 0.269 * wipe
        - 0.371 * lowerPaint
    )
    pitch = (
        0.048 * pace**2
        - 0.027 * breath
        - 0.115 * sight
        + 0.124 * mix
        + 0.093 * draw
        - 0.183 * high
        + 0.693 * press
        - 0.094 * sweep
        + 0.119 * check
        - 0.235 * hit
        + 0.269 * flinch
        + 0.147 * sign
        - 0.178 * flourish
        + 0.216 * wave
        + 0.294 * bow
        + 0.142 * wipe
        + 0.392 * lowerPaint
    )
    roll = (
        0.067 * pace
        + 0.078 * sight
        - 0.115 * mix
        - 0.174 * draw
        + 0.216 * high
        - 0.049 * press
        - 0.21 * sweep
        + 0.116 * check
        - 0.209 * hit
        + 0.153 * flinch
        - 0.136 * sign
        + 0.189 * flourish
        - 0.241 * wave
        + 0.171 * bow
        + 0.147 * wipe
        - 0.178 * lowerPaint
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, roll)
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.776 * yaw
            + 0.361 * sight
            - 0.447 * mix
            - 0.239 * draw
            + 0.231 * high
            - 0.061 * press
            - 0.318 * sweep
            - 0.142 * check
            - 0.298 * hit
            + 0.16 * flinch
            - 0.249 * sign
            + 0.286 * flourish
            - 0.396 * wave
            + 0.257 * bow
            + 0.311 * wipe
            - 0.247 * lowerPaint,
        )
        @ Q(
            X,
            -0.049 * pace
            + 0.043 * breath
            - 0.203 * sight
            + 0.314 * mix
            + 0.203 * draw
            - 0.237 * high
            - 0.421 * press
            + 0.251 * sweep
            + 0.173 * check
            - 0.273 * hit
            + 0.259 * flinch
            + 0.245 * sign
            - 0.211 * flourish
            + 0.16 * wave
            + 0.198 * bow
            + 0.282 * wipe
            + 0.253 * lowerPaint,
        )
        @ Q(Y, -0.792 * roll),
    )
    flutter = (
        0.171 * pace
        + 0.032 * breath
        + 0.154 * sight
        - 0.177 * mix
        - 0.233 * draw
        + 0.303 * high
        - 0.164 * press
        - 0.316 * sweep
        + 0.183 * check
        - 0.314 * hit
        + 0.316 * flinch
        - 0.193 * sign
        + 0.214 * flourish
        - 0.339 * wave
        + 0.211 * bow
        + 0.182 * wipe
        - 0.288 * lowerPaint
    )
    key(
        "Rag",
        Q(X, -0.129 * abs(pace) - 0.571 * abs(flutter) - 0.223 * lowerPaint)
        @ Q(Y, -0.527 * abs(flutter)),
    )
    for side in (-1, 1):
        s = "." + str(side)
        a, k, h = legs[s]
        step = beat("Attack", 0.198, 0.423, 0.629, 0.882) if side < 0 else 0
        target = (
            h
            + Y * (0.153 * side * walk * cos(p) - 0.367 * step)
            + Z * (0.084 * max(0, side * pace) ** 2 + 0.347 * step * (1 - step))
        )
        upper, lower, ext = solve(a, k, h, target - a - shift)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted())
        key(
            "Hem" + s,
            Q(
                X,
                0.174 * side * cos(p) * walk
                - 0.307 * step
                - 0.082 * mix
                - 0.104 * draw
                - 0.127 * press
                - 0.117 * sweep
                - 0.096 * hit
                - 0.169 * flinch
                - 0.106 * wave
                - 0.107 * bow
                - 0.171 * wipe
                - 0.194 * lowerPaint,
            )
            @ Q(
                Y,
                -side
                * (
                    0.079 * abs(pace)
                    + 0.063 * draw
                    + 0.119 * press
                    + 0.103 * hit
                    + 0.118 * flinch
                    + 0.082 * wave
                    + 0.163 * lowerPaint
                ),
            ),
        )
        lag = 0.043 if side > 0 else 0
        billow = beat("Attack", 0.316 + lag, 0.468 + lag, 0.549 + lag, 0.744 + lag)
        settle = beat("Attack", 0.571 + lag, 0.704 + lag, 0.747 + lag, 0.949 + lag)
        cape = (
            Q(Z, 0.234 * yaw)
            @ Q(
                X,
                0.137 * abs(pace)
                + 0.388 * abs(flutter)
                + 0.181 * billow
                + 0.179 * settle
                + 0.114 * lowerPaint,
            )
            @ Q(Y, -side * (0.441 * abs(flutter) + 0.117 * billow + 0.133 * wave))
        )
        key("Cape" + s, cape)
        key(
            "Train" + s,
            Q(
                X,
                -0.34 * pitch
                + 0.446 * abs(flutter)
                + 0.209 * settle
                + 0.287 * lowerPaint,
            )
            @ Q(Y, -side * 0.563 * abs(flutter)),
            Z * (0.087 * lowerPaint + 0.056 * flinch),
        )
        a, e, w, c = arms[side]
        if side < 0:
            world = grip + V(
                (
                    0.046 * pace
                    + 0.019 * breath
                    - 0.063 * sight
                    + 0.114 * mix
                    - 0.321 * draw
                    - 0.198 * high
                    + 0.463 * sweep
                    - 0.039 * check
                    - 0.198 * hit
                    + 0.149 * flinch
                    + 0.137 * sign
                    - 0.231 * flourish
                    + 0.369 * wave
                    + 0.164 * bow
                    + 0.241 * wipe
                    - 0.137 * lowerPaint,
                    -0.061 * abs(pace)
                    - 0.073
                    - 0.044 * sight
                    - 0.12 * mix
                    + 0.206 * draw
                    - 0.094 * high
                    - 0.281 * sweep
                    - 0.053 * check
                    - 0.047 * hit
                    - 0.162 * flinch
                    - 0.173 * sign
                    - 0.033 * flourish
                    - 0.223 * wave
                    - 0.119 * bow
                    - 0.147 * wipe
                    - 0.293 * lowerPaint,
                    0.059 * pace
                    + 0.018 * breath
                    + 0.027 * sight
                    + 0.141 * mix
                    + 0.131 * draw
                    + 0.649 * high
                    - 0.087 * sweep
                    + 0.162 * check
                    + 0.234 * hit
                    - 0.064 * flinch
                    + 0.214 * sign
                    + 0.649 * flourish
                    - 0.223 * wave
                    + 0.081 * bow
                    - 0.091 * wipe
                    - 0.429 * lowerPaint,
                )
            )
            rot = Q(
                Y,
                0.199 * pace
                + 0.146 * sight
                - 0.278 * mix
                + 0.408 * draw
                + 0.611 * high
                - 0.637 * sweep
                - 0.194 * check
                + 0.517 * hit
                + 0.23 * flinch
                - 0.314 * sign
                + 0.728 * flourish
                - 0.967 * wave
                - 0.131 * bow
                + 0.373 * wipe
                + 0.411 * lowerPaint,
            ) @ Q(
                X,
                -0.122
                - 0.211 * pace
                + 0.039 * breath
                - 0.163 * sight
                - 0.437 * mix
                + 0.421 * draw
                - 1.439 * high
                - 0.703 * sweep
                - 0.34 * check
                - 0.541 * hit
                + 0.222 * flinch
                - 0.541 * sign
                - 1.673 * flourish
                - 0.391 * wave
                - 0.274 * bow
                - 0.241 * wipe
                - 0.417 * lowerPaint,
            )
            if press:
                lock = Q(X, -1.397)
                world = world.lerp(V((0, -1.48, 1.18)) - lock @ (roller - grip), press)
                rot = rot.slerp(lock, press)
            orient = spine.inverted() @ rot
            d = hip + spine.inverted() @ (world - hip - shift) + orient @ (w - grip) - a
        else:
            d = (
                w
                - a
                + V(
                    (
                        0.136 * abs(pace)
                        - 0.057 * sight
                        + 0.146 * mix
                        + 0.217 * draw
                        + 0.158 * high
                        + 0.319 * press
                        + 0.193 * sweep
                        + 0.083 * check
                        + 0.274 * hit
                        + 0.093 * flinch
                        + 0.147 * sign
                        + 0.161 * flourish
                        + 0.197 * wave
                        + 0.056 * bow
                        + 0.029 * wipe
                        + 0.117 * lowerPaint,
                        0.093 * walk * cos(p)
                        + 0.037 * sight
                        - 0.119 * mix
                        - 0.181 * draw
                        + 0.113 * high
                        + 0.357 * press
                        - 0.117 * sweep
                        - 0.063 * check
                        - 0.183 * hit
                        - 0.089 * flinch
                        - 0.214 * sign
                        + 0.191 * flourish
                        - 0.127 * wave
                        - 0.167 * bow
                        - 0.116 * wipe
                        - 0.247 * lowerPaint,
                        0.048 * pace
                        + 0.019 * breath
                        + 0.063 * sight
                        + 0.164 * mix
                        + 0.277 * draw
                        + 0.036 * high
                        + 0.341 * press
                        + 0.117 * sweep
                        + 0.16 * check
                        + 0.314 * hit
                        + 0.093 * flinch
                        + 0.161 * sign
                        + 0.117 * flourish
                        + 0.33 * wave
                        + 0.093 * bow
                        + 0.047 * wipe
                        - 0.078 * lowerPaint,
                    )
                )
            )
            orient = Q(
                Y,
                -0.231 * pace
                + 0.169 * sight
                - 0.371 * mix
                - 0.591 * draw
                - 0.33 * high
                - 0.944 * press
                - 0.171 * sweep
                - 0.328 * check
                - 0.894 * hit
                - 0.173 * flinch
                - 0.239 * sign
                - 0.601 * flourish
                - 1.11 * wave
                - 0.041 * bow
                - 0.137 * wipe
                - 0.471 * lowerPaint,
            ) @ Q(
                X,
                0.117 * pace
                - 0.137 * sight
                - 0.334 * mix
                - 0.847 * draw
                + 0.214 * high
                + 0.831 * press
                - 0.114 * sweep
                - 0.19 * check
                - 0.363 * hit
                - 0.237 * flinch
                - 0.673 * sign
                + 0.32 * flourish
                - 0.373 * wave
                - 0.224 * bow
                - 0.21 * wipe
                - 0.407 * lowerPaint,
            )
        d = d.normalized() * min((e - a).length + (w - e).length - 0.002, d.length)
        upper, lower, ext = solve(a, e, w, d)
        key("Arm" + s, upper, ext)
        key("Forearm" + s, upper.inverted() @ lower)
        key("Hand" + s, lower.inverted() @ orient)
        for i, n in enumerate(names):
            angle = (
                0.171 * flutter
                if side < 0
                else -0.203 * abs(pace)
                - 0.162 * sight
                - 0.431 * mix
                - 0.251 * draw
                - 0.211 * high
                + 0.171 * press
                - 0.419 * sweep
                - 0.327 * hit
                - 0.167 * flinch
                - 0.479 * sign
                + 0.263 * flourish
                - 0.187 * wave
                - 0.491 * bow
                - 0.234 * wipe
                - 0.284 * lowerPaint
            )
            key(n + s, Q(X, angle * (0.511 + 0.118 * i)))
        if side < 0:
            contact = hip + shift + spine @ (a + d + orient @ (roller - w) - hip)
    key("Implement")
    key(
        "Roller",
        Q(
            X,
            -0.176 * pace
            + 0.189 * sight
            + 2.61 * mix
            + 0.477 * draw
            - 0.671 * high
            + 5.713 * press
            + 0.422 * sweep
            + 0.524 * check
            + 0.732 * hit
            - 0.414 * flinch
            + 1.317 * sign
            - 3.45 * flourish
            + 2.127 * wave
            + 0.73 * bow
            + 3.176 * wipe
            - 0.73 * lowerPaint,
        ),
    )
    for i in range(7):
        a = tau * i / 7
        lag = 0.019 * i
        star = beat("Attack", 0.402 + lag, 0.526 + lag, 0.623 + lag, 0.751 + lag)
        glimmer = beat("Victory", 0.253 + lag, 0.409 + lag, 0.587 + lag, 0.709 + lag)
        night = V(
            (
                -0.324 + 0.107 * i,
                -1.389 + 0.031 * cos(i * 4),
                1.396 - 0.079 * i + 0.054 * sin(i * 4),
            )
        )
        pos = contact.lerp(night, star).lerp(
            V((0.471 * cos(a), -0.571, 1.623 + 0.318 * sin(a))), glimmer
        )
        mark = f"Star.{i}"
        key(
            mark, Q(Y, 0.483 * sin(2 * a) + 2.276 * (star + glimmer)), pos - hip - shift
        )
        bone = rig.pose.bones[mark]
        bone.scale = (0.001 + 0.721 * star + 0.917 * glimmer,) * 3
        bone.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
