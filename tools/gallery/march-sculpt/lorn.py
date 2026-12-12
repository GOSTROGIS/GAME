"""Faye Lorn, shore chart seller. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
import bmesh
from pathlib import Path
from math import sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/faye_lorn"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Faye Lorn" and len(body.data.vertices) == 32793
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj != body:
        bpy.data.objects.remove(obj, do_unlink=True)


def ease(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)


hip = V((0, 0.006, 1.02))
face = V((0.005, -0.021, 1.693))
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
    ankle = V((side * 0.173, -side * 0.096, 0.13))
    start = hip + X * 0.109 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.121
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)


arms = {}
names = ["Thumb", "Index", "Middle", "Ring", "Little"]
digits = {}
# A triangular stack of three charts, held diagonally across the
# ribs. Wrap the fingers in two alternating directions.
grip = V((0.019, -0.322, 1.294))
axis = V((0.821, -0.089, 0.562)).normalized()
right0 = Y.cross(axis).normalized()
across = axis.cross(right0)


def atlas(t, d, r):
    return grip + axis * d + r * (right0 * sin(t) - across * cos(t))


for side in (-1, 1):
    s = "." + str(side)
    a = V((0.177 * side, 0.004 * side, 1.457 + 0.004 * side))
    e = V((0.264 * side, -0.086, 1.184 + 0.021 * side))
    if side > 0:
        w = grip + V((0.144, -0.021, -0.032))
        rows = [
            [
                atlas(t, d, r)
                for t, d, r in [
                    (0.714, 0.056, 0.104),
                    (0.363, 0.058, 0.099),
                    (0.097, 0.067, 0.093),
                    (-0.114, 0.076, 0.086),
                ]
            ]
        ]
        for j in range(4):
            rows.append(
                [
                    atlas(
                        0.764 + 0.246 * j - 0.731 * f,
                        0.072 - 0.013 * j - (0.073 + 0.006 * sin(1.5 * j)) * f,
                        0.091 - 0.011 * f + 0.006 * sin(f * pi),
                    )
                    for f in (0, 0.334, 0.667, 1)
                ]
            )
    else:
        w = grip + V((-0.156, 0.018, -0.049))
        rows = [
            [
                atlas(t, d, r)
                for t, d, r in [
                    (-0.907, -0.104, 0.096),
                    (-0.501, -0.087, 0.094),
                    (-0.264, -0.071, 0.095),
                    (-0.092, -0.054, 0.088),
                ]
            ]
        ]
        for j in range(4):
            rows.append(
                [
                    atlas(
                        -1.811 - 0.216 * j - 0.927 * f,
                        -0.059 - 0.023 * j + 0.017 * f,
                        0.096 - 0.012 * f,
                    )
                    for f in (0, 0.334, 0.667, 1)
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
    joint("Hem" + s, hip + X * 0.094 * side, hip + X * 0.248 * side - Z * 0.74, "Root")
joint("Implement", grip, grip + axis * 0.396, "Hand.1")
pendant = V((0.161, -0.184, 1.104))
joint("Compass", pendant, pendant - Z * 0.237, "Root")
joint("Satchel", V((-0.179, -0.218, 1.086)), V((-0.221, -0.274, 0.756)), "Root")


def braid(t):
    return V(
        (
            -0.081 - 0.088 * t - 0.023 * sin(t * pi),
            -0.024 - 0.186 * sin(1.693 * t) - 0.029 * t,
            1.672 - 0.326 * t,
        )
    )


for i in range(4):
    joint(
        f"Braid.{i}", braid(i / 4), braid((i + 1) / 4), f"Braid.{i-1}" if i else "Head"
    )
for i in range(3):
    joint(f"Rose.{i}", hip, hip + Z * 0.079, "Root")
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(966)
front = paint("Harbour", folder / "march-concepts/faye_lorn.webp")
back = paint("Flood tide", folder / "march-back-paintings/faye_lorn-rear.webp")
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
    d = (v - mid) * 2.281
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


# The portrait looks over the distant surf. Fit both lids to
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
        "faye_lorn",
        rig,
        b,
        front,
        face,
        0.326,
        -0.122,
        1,
        False,
        0.515,
        0.00424,
        landmarks=coords,
    )
for name, rgb, rough in [
    ("Warm sclera", (0.289, 0.218, 0.183), 0.72),
    ("Hazel", (0.025, 0.031, 0.023), 0.47),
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
    lower = ease((627 * v - 69) / 4.5)
    middle = ease((627 * u - 328) / 12)
    return (
        u + 0.011 * ease((324 - 627 * u) / 12) - 0.0085 * lower * middle,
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
x = 327 - 5 * np.sin(a) * np.cos(r * pi / 2) + 4 * np.sin(5 * v + a) * np.sin(v * pi)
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
    d = 0.326 * f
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


cloth(neck, 60, 31, front, lambda t, v: px(330 + 6 * cos(t * tau + v), 96 - 18 * v))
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
bun = loc(0.004, -0.088, -0.061)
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
for i in range(14):
    p = cap(0.929 + i * 0.051, 0.752)
    q = loc(0.103, 0.072, 0.054)
    r = loc(
        0.108 + 0.025 * sin(i * 0.122),
        0.017 + 0.047 * sin(i * 1.723),
        0.041 - 0.091 * i / 14,
    )
    lock(
        lambda t: arc(p, q, r, t) + Z * 0.011 * sin(18 * t + 0.528 * i),
        0.0041,
        i % 4,
        26,
    )
# Hollow hood. The opening sweeps towards a brow peak and the cloth
# gathers at the nape, leaving room for the near braid.
blue = material("Indigo", (0.014, 0.022, 0.042))
selvedge = material("Weathered silk", (0.033, 0.044, 0.068))


def hood(t, v):
    a = (t - 0.5) * 4.472
    b = v * pi * 0.542
    x = (0.157 - 0.018 * cos(a) + 0.006 * sin(9 * a + 6 * v)) * sin(a)
    z = 0.157 * cos(a) - 0.009 * sin(a * 2)
    f = 0.118 - 0.096 * sin(0.813 * a) ** 2 - 0.009 * sin(a * 4)
    return loc(
        x * cos(b) - 0.021 * v,
        f * (1 - v) ** 2 - 0.219 * sin(b),
        z * cos(b) - 0.097 * v**3 + 0.006 * sin(11 * a + 6 * v),
    )


cloth(hood, 63, 24, back, lambda t, v: px(296 + 28 * t, 34 + 39 * v))
b.grid(
    "Inner hood",
    lambda t, v: hood(t, 1).lerp(loc(-0.017, -0.031, -0.143), v),
    63,
    4,
    blue,
)
tube(lambda t: hood(t, 0), 0.0062, blue, 61)
tube(lambda t: hood(t, 0.101), 0.0047, selvedge, 64)
for i in range(57):
    tube(lambda t: hood((i + 0.413 * t) / 57, 0.057) + up * 0.002, 0.00152, hemp, 6)
for i in range(12):
    p = loc(-0.063, 0.075, 0.021)
    q = loc(-0.099, 0.049, -0.019)
    r = braid(0.2)
    lock(
        lambda t: arc(p, q, r, t) + right * 0.008 * sin(16 * t + i * 0.481),
        0.0096,
        i % 4,
        22,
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
            (354 if side > 0 else 353) + 9 * sin(t * tau),
            (602 if side > 0 else 608) - 26 * v,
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
            0.064
            + 0.049 * v
            + 0.008 * cos(7 * a + v * 4)
            + 0.008 * cos(v * 29 + 4 * sin(a)) * (1 - v)
        )
        return p + V((r * sin(a), -(r + 0.003) * cos(a), 0.017 * sin(a * 3 + v * 8)))

    cloth(
        boot,
        33,
        19,
        back,
        lambda t, v: px((250 if side > 0 else 256) + 8 * sin(t * tau), (587 - 36 * v)),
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
    lambda t, v: px(
        320 + 7 * sin(6 * tau * t + v * 2) + 3 * sin(t * tau * 13 + v * 4), 162 - 22 * v
    ),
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


cloth(band, 44, 11, front, lambda t, v: px(342 + 6 * sin(11 * t + v), 116 - 12 * v))
b.grid("Collar backing", lambda t, v: band(t, 1).lerp(V((0, 0, 1.537)), v), 44, 4, hemp)
tube(lambda t: band(t, 1), 0.003, hemp, 41)
for i in range(3):

    def cowl(t, v):
        a = t * tau
        r = 0.142 - 0.028 * v - 0.014 * i + 0.007 * cos(9 * a - 3 * v)
        return V(
            (
                r * sin(a),
                -(r + 0.028) * cos(a),
                1.453
                + 0.087 * v
                + 0.036 * i
                - 0.042 * cos(a)
                + (-1) ** i * 0.028 * sin(a * 2),
            )
        )

    cloth(cowl, 48, 8, front, lambda t, v: px(336 + 6 * sin(t * tau), 128 - 13 * v))
    tube(lambda t: cowl(t, 1), 0.0043, knot, 41)
    b.grid(
        "Cowl lining",
        lambda t, v: cowl(t, 1).lerp(V((0, 0, 1.525 + 0.031 * i)), v),
        48,
        3,
        night,
    )
# A split, flared riding coat, lapped over homespun breeches.
b.bone = "Hem.1"


def hem(a, v, length, flute):
    r = 0.171 + 0.159 * v + 0.016 * sin(13 * a + 2 * v) + flute
    return V(
        (
            r * sin(a),
            -(r + 0.019 - 0.063 * v) * cos(a) - 0.026 * sin(pi * v),
            1.167 - length * v + 0.011 * cos(9 * a + v),
        )
    )


for i in range(12):

    def panel(t, v):
        a = (i + 1.286 * t - 0.654) * tau / 12 - 0.071 * v
        length = 0.886 + 0.048 * sin(3 * a) + 0.014 * cos(19 * t) + 0.023 * sin(11 * a)
        return hem(
            a, v, length, 0.013 * cos(3 * t + i + 3 * v) + 0.01 * cos(11 * t - v)
        )

    cloth(panel, 17, 18, back, lambda t, v: px(257 + 29 * t, 416 + 82 * v))
    tube(lambda t: panel(0, t), 0.0032, knot, 16)
    for j in range(8):
        tube(
            lambda t: panel(j / 8, 1) + V((0.007 * sin(t * 4), 0.009 * t, -0.024 * t)),
            0.00168,
            hemp,
            5,
        )
b.bone = "Root"


def belt(t, v):
    a = t * tau
    return V(
        (
            (0.192 + 0.039 * v) * sin(a),
            -(0.168 + 0.055 * v) * cos(a),
            1.216 - 0.128 * v + 0.016 * sin(a * 3 + v),
        )
    )


cloth(belt, 56, 9, front, lambda t, v: px(364 + 6 * sin(t * tau), 228 + 12 * v))
for k in (0, 1, 0.21, 0.61):
    tube(lambda t: belt(t, k), 0.0068, worn, 51)
for j in range(18):
    sphere(belt(j / 18, 0.41), (0.008,) * 3, brass, 9)
loop(belt(0.027, 0.427) - Y * 0.014, X * 0.039, Z * 0.038, 0.0061, brass)
tube(lambda t: belt(0.027, 0.427) - Y * 0.024 + X * (t - 0.5) * 0.068, 0.0047, brass, 6)
# Pouch and its deep overlapping flap.
b.bone = "Satchel"


def bag(t, v):
    a = t * tau
    r = 0.047 + 0.036 * sin(pi * v) + 0.007 * sin(6 * a + v * 5)
    return V(
        (
            -0.213 + 0.117 * sin(a),
            -0.212 - r * cos(a) - 0.061 * v,
            0.948 - 0.236 * v + 0.009 * cos(4 * a + v) + 0.028 * sin(a),
        )
    )


cloth(bag, 34, 14, front, lambda t, v: px(257 + 15 * sin(t * tau), 332 + 37 * v))
for end in (0, 1):
    b.grid(
        "Pouch lining",
        lambda t, v: bag(t, end).lerp(V((-0.218, -0.247, 0.948 - 0.236 * end)), v),
        34,
        3,
        knot,
    )


def flap(t, v):
    return bag((t - 0.5) * 0.487, v * (0.412 + 0.254 * sin(t * pi))) - Y * 0.014


cloth(flap, 23, 8, front, lambda t, v: px(253 + 29 * t, 312 + 18 * v))
tube(lambda t: flap(t, 1), 0.0041, strap, 25)
sphere(flap(0.59, 0.786) - Y * 0.008, (0.013, 0.009, 0.013), brass, 12)
for j in range(23):
    tube(lambda t: flap((j + 0.574 * t) / 23, 0.929) - Y * 0.002, 0.00139, hemp, 5)
for k in (0, 1):
    tube(lambda t: bag((k - 0.5) * 0.492, t), 0.0051, knot, 19)
    tube(
        lambda t: flap(0.088 + 0.824 * k, 0).lerp(belt(-0.223 + 0.143 * k, 0.456), t),
        0.0124,
        worn,
        9,
    )
# Long salt-stained mantle with two shorter overlapping capes.
# The back hem hangs in a train, the front is open for the step.
b.bone = "Hem.1"


def robe(a, v, depth, extra=0):
    r = (
        0.194
        + 0.229 * v
        + 0.019 * cos(13 * a + v * 3)
        + 0.012 * cos(19 * a - v * 2)
        + extra
    )
    return V(
        (
            r * sin(a) - 0.059 * v**2,
            -(r - 0.04 * v) * cos(a) + 0.057 * v,
            1.159 - depth * v + 0.011 * sin(8 * a - v),
        )
    )


for i in range(9):

    def pleat(t, v):
        a = 0.866 + (i + 1.138 * t) * 0.549 + 0.181 * v
        depth = 0.85 - 0.093 * sin(a * 2.719) + 0.068 * sin(pi * t) - 0.081 * sin(a)
        return robe(a, v, depth, 0.019 * t)

    cloth(pleat, 19, 18, back, lambda t, v: px(307 + 44 * t, 256 + 156 * v))
    tube(lambda t: pleat(t, 1), 0.0037, blue, 21)
    for j in range(11):
        tube(lambda t: pleat((j + t * 0.377) / 11, 0.968) + Z * 0.002, 0.0016, hemp, 4)


def panel(t, v):
    return robe(
        -1.392 + 1.361 * t + 0.047 * sin(4 * v),
        v,
        0.863 + 0.094 * t + 0.061 * sin(3 * t),
        0.038 + 0.012 * cos(t * 19 + v),
    )


cloth(panel, 39, 28, front, lambda t, v: px(227 + 46 * t, 437 + 73 * v))
for k in (0, 1):
    tube(lambda t: panel(k, t), 0.006, blue, 25)
    tube(lambda t: panel(0.048 + 0.902 * k, t), 0.0027, hemp, 28)
tube(lambda t: panel(t, 1), 0.005, selvedge, 32)
for j in range(31):
    tube(
        lambda t: panel((j + 0.46 * t) / 31, 0.967 - 0.017 * sin(pi * t)),
        0.00183,
        hemp,
        5,
    )
b.bone = "Spine"


def cape(a, v, k):
    r = (
        0.129
        + 0.179 * v
        + 0.041 * k * v
        + 0.011 * cos(11 * a - 4 * v)
        + 0.016 * cos(16 * a + 3 * v) * v
    )
    return V(
        (
            r * sin(a),
            -(r - 0.037 * v) * cos(a) + 0.081 * v,
            1.521
            - (0.168 + 0.176 * k) * v
            + 0.023 * cos(a * 4 + 2 * v)
            + 0.033 * cos(a) * v,
        )
    )


for k in (1, 0):

    def shoulder(t, v):
        a = pi + (t - 0.5) * (5.569 - 1.319 * v)
        return cape(a, v, k)

    cloth(
        shoulder,
        91,
        14,
        back,
        lambda t, v: px(313 + 52 * sin(t * tau * 3), 139 + 39 * v),
    )
    for j in (0, 1):
        tube(lambda t: shoulder(j, t), 0.0067, blue, 21)
    tube(lambda t: shoulder(t, 1), 0.0056, blue, 93)
    for i in range(72):
        tube(
            lambda t: shoulder((i + 0.663 * t) / 72, 0.942 - 0.018 * sin(pi * t)),
            0.00199,
            hemp,
            5,
        )
for side in (-1, 1):

    def collar(t, v):
        a = tau * t
        r = 0.148 + 0.008 * cos(7 * a + v * 4) + 0.021 * sin(v * pi)
        return V(
            (
                r * sin(a),
                -0.021 - (r + 0.019) * cos(a),
                1.426 + 0.119 * v - 0.053 * cos(a) + 0.024 * side * sin(2 * a + v),
            )
        )

    cloth(collar, 47, 14, front, lambda t, v: px(319 + 21 * sin(t * tau), 126 - 14 * v))
    tube(lambda t: collar(t, 1), 0.0061, knot, 44)
# Continuous diagonal shoulder strap over hood folds.
for sign in (-1, 1):

    def strapPath(t, v):
        start = V((-0.159, 0.194 if sign > 0 else -0.172, 1.104))
        mid = V((0.039, 0.614 if sign > 0 else -0.263, 1.412))
        end = V((0.103, 0.021, 1.518))
        return arc(start, mid, end, v) + V(
            (0.053 * (t - 0.5), 0.005 * sign * sin(t * pi), -0.026 * (t - 0.5))
        )

    cloth(strapPath, 7, 28, back, lambda t, v: px(373 + 6 * t, 204 + 17 * v))
    for k in (0, 1):
        tube(lambda t: strapPath(k, t), 0.0033, knot, 29)
        for j in range(16):
            tube(lambda t: strapPath(k, (j + 0.48 * t) / 16), 0.00128, hemp, 5)
    if sign > 0:
        loop(strapPath(0.5, 0.647) + Y * 0.01, X * 0.029, Z * 0.023, 0.0042, brass, 17)
# Flatten the collar edges where they are tucked into the yoke.
for k in range(2):

    def fold(t, v):
        a = (t - 0.5) * 3.631
        r = 0.154 + 0.029 * sin(pi * v) + 0.008 * cos(9 * a + 3 * v)
        return V(
            (
                r * sin(a),
                -0.029 - r * cos(a),
                1.417
                + 0.084 * v
                + 0.023 * k
                - 0.041 * cos(a)
                + 0.024 * sin(2 * a + 2.86 * k),
            )
        )

    cloth(fold, 37, 9, front, lambda t, v: px(312 + 17 * t, 126 - 11 * v))
    tube(lambda t: fold(t, 1), 0.0045, worn, 36)
# Rolled sleeves, stitched gauntlets and the two curved grips.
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
        lambda t, v: px(264 + 8 * sin(t * tau), 129 + 26 * v),
    )
    b.bone = "Arm" + s
    along = (e - a).normalized()
    cross = along.cross(Y).normalized()
    depth = along.cross(cross)

    def sleeve(t, v):
        u = t * tau
        r = (
            0.059
            + 0.019 * sin(pi * v)
            + 0.007 * sin(8 * u + v * 3)
            + 0.007 * cos(21 * v + 2 * sin(4 * u))
        )
        return a.lerp(e, -0.084 + 1.019 * v) + r * (cross * sin(u) + depth * cos(u))

    cloth(
        sleeve,
        37,
        23,
        front,
        lambda t, v: px(262 + 10 * sin(t * tau + 2 * v), 148 + 34 * v),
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
            selvedge if i != 1 else blue,
            36,
        )
    sphere(e, (0.067, 0.069, 0.064), blue, 13)
    b.bone = "Forearm" + s
    along = (w - e).normalized()
    cross = along.cross(Z).normalized()
    depth = along.cross(cross)

    def forearm(t, v):
        u = t * tau
        r = 0.048 - 0.022 * v + 0.009 * sin(pi * v) + 0.002 * sin(4 * u + v)
        return e.lerp(w, v) + r * (cross * sin(u) + depth * cos(u))

    cloth(
        forearm,
        28,
        17,
        front,
        lambda t, v: px(275 + 16 * v, 213 + 6 * v + 6 * sin(t * tau)),
    )

    def cuff(t, v):
        u = t * tau
        r = 0.008 + 0.005 * cos(v * 14 + 2 * sin(4 * u)) + 0.008 * (1 - v) ** 2
        return forearm(t, 0.672 + 0.395 * v) + (cross * sin(u) + depth * cos(u)) * r

    cloth(cuff, 29, 11, back, lambda t, v: px(271 + 6 * sin(t * tau), 133 + 11 * v))
    for k in (0, 1):
        tube(lambda t: cuff(t, k), 0.0037, hemp, 28)
        for j in range(15):
            tube(
                lambda t: cuff((j + 0.5 * t) / 15, 0.166 + 0.703 * k), 0.00142, linen, 4
            )
    b.bone = "Hand" + s
    sphere(w, (0.034, 0.037, 0.033), flesh, 14)
    rows = digits[side]
    palm = w.lerp(rows[2][0], 0.606)
    sphere(palm, (0.042, 0.033, 0.038), flesh, 17)
    for j, path in enumerate(rows):
        knuckle = path[0]
        tube(lambda t: w.lerp(knuckle, t), 0.0171 if j else 0.0186, flesh, 9)
        b.bone = names[j] + s

        def finger(t):
            i = max(0, min(2, int(3 * t)))
            f = t * 3 - i
            r, p, q, u = [path[min(3, max(0, k))] for k in range(i - 1, i + 3)]
            return p.lerp(q, f) + 0.5 * f * (1 - f) * (
                (1 - f) * (p * 2 - r - q) + f * (q * 2 - u - p)
            )

        radius = 0.0133 - 0.00077 * j
        tube(
            finger,
            lambda t: radius * (1 - 0.217 * t + 0.057 * cos(6 * pi * t)),
            flesh,
            16,
        )
        sphere(knuckle, (radius * 1.027,) * 3, flesh, 9)
        sphere(path[-1], (radius * 0.826,) * 3, flesh, 9)
        if j and side > 0:
            sphere(finger(0.929) - Y * 0.007, (0.0061, 0.0031, 0.0049), skin, 9)
            for k in (0.341, 0.671):
                tube(
                    lambda t: finger(k) - Y * radius * 0.917 + Z * (0.016 * t - 0.008),
                    0.00069,
                    rose,
                    5,
                )


# Solid brass wind rose suspended on alternating chain links.
def compass(p, r, mat):
    loop(p, X * r, Z * r, r * 0.061, mat, 41)
    loop(p, X * (r * 0.817), Z * (r * 0.817), r * 0.027, mat, 36)
    for i in range(8):
        a = i * pi / 4
        d = X * sin(a) + Z * cos(a)
        length = r * (0.924 if i % 2 == 0 else 0.604)
        cross = X * cos(a) - Z * sin(a)
        for k in (-1, 1):
            b.grid(
                "Point",
                lambda t, v: p
                + (cross * 0.141 * k * t - Y * 0.116 * (1 - t)) * r * (1 - v)
                + d * v * length,
                2,
                3,
                mat if k > 0 else pale,
            )
    sphere(p - Y * 0.077 * r, (r * 0.121,) * 3, gold, 9)


b.bone = "Compass"
center = pendant + V((0.029, -0.111, -0.241))
for j in range(13):
    p = pendant.lerp(center + Z * 0.067, j / 12)
    loop(p, (X if j % 2 else Y) * 0.01, V((0.0017, -0.006, 0.013)), 0.0029, brass, 13)
compass(center, 0.067, gold)
tube(lambda t: pendant.lerp(V((0.102, -0.154, 1.143)), t), 0.013, worn, 8)
# Each chart is a separately wound sheet. Spiral turns on both ends
# and a thin drawn line on the exposed leaf reveal the grain.
b.bone = "Implement"
boneWhite = material("Chart hem", (0.521, 0.384, 0.251))
inkBlue = material("Soundings", (0.052, 0.076, 0.082))
vellum = material("Vellum", (0.319, 0.209, 0.124))
tips = []
for j, (a, start, end) in enumerate(
    [(-1.068, -0.211, 0.381), (1.283, -0.227, 0.394), (3.145, -0.184, 0.417)]
):
    offset = (right0 * sin(a) - across * cos(a)) * 0.042

    def roll(t, v, depth=0):
        alpha = tau * t + 0.497 * j
        return (
            grip
            + offset
            + axis * (start + (end - start) * v + 0.0021 * cos(5 * alpha))
            + (right0 * cos(alpha) + across * sin(alpha))
            * (0.0385 + depth + 0.0015 * sin(6 * alpha + v * 3))
        )

    tips.append(grip + offset + axis * end)
    cloth(
        roll,
        38,
        18,
        front,
        lambda t, v: px(
            (388 + 21 * v + 3 * cos(t * tau)) if j != 1 else 422 + 11 * v,
            (
                146 - 17 * v + 3 * cos(tau * t)
                if j != 1
                else 168 - 6 * v + 4 * cos(tau * t)
            ),
        ),
    )
    for k in (0, 1):
        p = grip + offset + axis * (end if k else start)
        b.grid(
            "Interior",
            lambda t, v: roll(t, k).lerp(p + axis * (0.041 - 0.082 * k), v),
            39,
            5,
            knot,
        )

        def spiral(t):
            d = right0 * cos(t * tau * 2.91) + across * sin(t * tau * 2.91)
            return (
                p + d * (0.039 - 0.026 * t) + axis * (0.003 - 0.003 * t) * (-1 + 2 * k)
            )

        tube(spiral, 0.0024, boneWhite if j != 1 else hemp, 66)
        tube(lambda t: roll(t, k), 0.0027, vellum, 38)
        for m in (0, 1):
            tube(lambda t: roll(t, 0.025 + 0.932 * k + 0.017 * m), 0.0017, knot, 34)
    for h in (0.209, 0.714):
        for n in range(3):
            tube(
                lambda t: roll(t, h + 0.013 * n + 0.009 * sin(5 * t + n), 0.0021),
                0.0036,
                knot if n != 1 else hemp,
                33,
            )
        sphere(roll(0.669, h, 0.001), (0.009,) * 3, strap, 8)
    # Contours, navigational meridian and marked ports.
    for n in range(2):
        tube(
            lambda t: roll(
                0.549
                + 0.118 * n
                + 0.026 * sin(26 * t + 0.391 * n)
                + 0.011 * sin(69 * t),
                0.322 + 0.58 * t,
                0.0011,
            ),
            0.00094,
            inkBlue,
            49,
        )
        for i in range(5):
            sphere(
                roll(0.649 + 0.09 * n, 0.391 + 0.103 * i, 0.001),
                (0.0029,) * 3,
                night,
                6,
            )
for k in (0, 1):
    tube(lambda t: atlas(t * tau, -0.192 + 0.349 * k, 0.082), 0.0047, strap, 43)
    tube(lambda t: atlas(t * tau, -0.181 + 0.349 * k, 0.082), 0.0036, hemp, 43)
# The three blank spaces spin into three wind roses.
shine = material("Starboard", (0.534, 0.409, 0.146))
shine.use_nodes = True
shader = shine.node_tree.nodes.get("Principled BSDF")
shader.inputs["Emission Color"].default_value = (1, 0.493, 0.127, 1)
shader.inputs["Emission Strength"].default_value = 1.17
for i in range(3):
    b.bone = f"Rose.{i}"
    compass(hip, 0.131 - 0.019 * i, shine)
    for j in range(12):
        a = j * tau / 12
        d = X * sin(a) + Z * cos(a)
        tube(lambda t: hip + d * (0.144 - 0.019 * i + 0.026 * t), 0.0037, gold, 5)
finish(body, rig, None)
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
    if name == "Hem.1":
        f = ease((1.124 - z) / 0.542)
        left = ease((0.181 - x) / 0.362)
        bind(v, {"Hem.1": f * (1 - left), "Hem.-1": f * left, "Root": 1 - f})
    elif name == "Braid.0":
        d = (1.672 - z) * 4 / 0.326 - 0.518
        i = max(0, min(2, int(d)))
        f = ease(d - i)
        bind(v, {f"Braid.{i}": 1 - f, f"Braid.{i+1}": f})
    elif name == "Spine" and z > 1.545 and x * x + y * y < 0.007:
        f = ease((z - 1.545) / 0.087)
        bind(v, {"Head": f, "Spine": 1 - f})
    elif name == "Spine" and z < 1.337:
        f = ease((z - 1.131) / 0.181)
        bind(v, {"Root": 1 - f, "Spine": f})
counts = dict(Idle=118, Move=38, Attack=72, Hit=21, Victory=87, Yield=67)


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
    read = beat("Idle", 0.013, 0.267, 0.351, 0.551)
    offing = beat("Idle", 0.362, 0.664, 0.768, 0.974)
    trace = beat("Attack", 0.016, 0.154, 0.194, 0.338)
    lift = beat("Attack", 0.13, 0.272, 0.304, 0.471)
    aim = beat("Attack", 0.213, 0.403, 0.486, 0.728)
    steer = beat("Attack", 0.404, 0.592, 0.638, 0.812)
    close = beat("Attack", 0.656, 0.774, 0.821, 0.986)
    jolt = beat("Hit", 0.004, 0.159, 0.214, 0.536)
    tuck = beat("Hit", 0.146, 0.426, 0.533, 0.986)
    sight = beat("Victory", 0.025, 0.243, 0.314, 0.488)
    sing = beat("Victory", 0.239, 0.432, 0.508, 0.783)
    wave = beat("Victory", 0.412, 0.608, 0.693, 0.921)
    dock = beat("Victory", 0.671, 0.947)
    stow = beat("Yield", 0.025, 0.396)
    stoop = beat("Yield", 0.272, 0.921)
    shift = V(
        (
            -0.044 * pace
            + 0.024 * read
            - 0.031 * offing
            + 0.054 * trace
            - 0.037 * lift
            - 0.033 * aim
            + 0.061 * steer
            - 0.03 * close
            - 0.076 * jolt
            + 0.047 * tuck
            + 0.029 * sight
            - 0.043 * sing
            + 0.052 * wave
            - 0.024 * dock
            - 0.051 * stow
            + 0.089 * stoop,
            0.012 * breath
            - 0.009 * read
            + 0.024 * offing
            + 0.048 * trace
            + 0.013 * lift
            - 0.176 * aim
            - 0.084 * steer
            + 0.021 * close
            + 0.108 * jolt
            - 0.066 * tuck
            - 0.024 * sight
            - 0.011 * sing
            - 0.062 * wave
            + 0.019 * dock
            + 0.018 * stow
            - 0.112 * stoop,
            -0.031 * pace**2
            + 0.008 * breath
            - 0.015 * read
            + 0.008 * offing
            - 0.054 * trace
            + 0.003 * lift
            - 0.084 * aim
            - 0.056 * steer
            - 0.033 * close
            - 0.063 * jolt
            - 0.142 * tuck
            - 0.026 * sight
            + 0.009 * sing
            - 0.043 * wave
            + 0.008 * dock
            - 0.042 * stow
            - 0.139 * stoop,
        )
    )
    yaw = (
        -0.124 * pace
        + 0.169 * read
        - 0.241 * offing
        + 0.369 * trace
        - 0.069 * lift
        - 0.432 * aim
        - 0.081 * steer
        + 0.224 * close
        - 0.371 * jolt
        + 0.229 * tuck
        + 0.29 * sight
        - 0.318 * sing
        + 0.293 * wave
        - 0.16 * dock
        + 0.218 * stow
        - 0.377 * stoop
    )
    pitch = (
        0.069 * pace**2
        + 0.021 * breath
        + 0.137 * read
        - 0.092 * offing
        + 0.151 * trace
        - 0.134 * lift
        + 0.287 * aim
        + 0.089 * steer
        + 0.019 * close
        - 0.289 * jolt
        + 0.379 * tuck
        + 0.12 * sight
        - 0.146 * sing
        + 0.094 * wave
        - 0.081 * dock
        + 0.096 * stow
        + 0.286 * stoop
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, pitch)
        @ Q(
            Y,
            0.048 * pace
            - 0.062 * read
            + 0.057 * offing
            + 0.133 * trace
            - 0.096 * lift
            + 0.077 * aim
            - 0.144 * steer
            + 0.093 * close
            + 0.213 * jolt
            - 0.174 * tuck
            - 0.114 * sight
            + 0.097 * sing
            - 0.118 * wave
            + 0.138 * stow
            - 0.169 * stoop,
        )
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    head = (
        Q(
            Z,
            -0.678 * yaw
            - 0.157 * read
            - 0.352 * offing
            - 0.399 * trace
            - 0.304 * lift
            - 0.237 * aim
            - 0.298 * steer
            - 0.103 * close
            - 0.369 * jolt
            - 0.198 * tuck
            - 0.433 * sight
            - 0.341 * sing
            + 0.097 * wave
            + 0.216 * dock
            - 0.172 * stow
            - 0.318 * stoop,
        )
        @ Q(
            X,
            0.042 * pace
            + 0.024 * breath
            + 0.41 * read
            - 0.09 * offing
            + 0.306 * trace
            - 0.112 * lift
            - 0.154 * aim
            - 0.009 * steer
            + 0.161 * close
            - 0.179 * jolt
            + 0.248 * tuck
            + 0.327 * sight
            - 0.193 * sing
            + 0.073 * wave
            + 0.129 * dock
            + 0.211 * stow
            + 0.247 * stoop,
        )
        @ Q(
            Y,
            0.117 * read
            - 0.091 * offing
            + 0.146 * trace
            - 0.101 * lift
            - 0.082 * aim
            + 0.112 * steer
            - 0.194 * jolt
            + 0.121 * tuck
            + 0.071 * sight
            + 0.158 * sing
            - 0.17 * wave
            + 0.158 * stow
            - 0.091 * stoop,
        )
    )
    key("Head", head)
    previous = spine @ head
    for i in range(4):
        lag = 0.034 * i
        fall = beat("Attack", 0.241 + lag, 0.433 + lag, 0.481 + lag, 0.713 + lag)
        toss = beat("Attack", 0.497 + lag, 0.663 + lag, 0.703 + lag, 0.851 + lag)
        # A plait over the collar follows the upper chest with the
        # lower links lagging in the wind.
        q = (
            spine
            @ Q(Z, 0.243 * yaw - 0.163 * fall + 0.113 * toss)
            @ Q(
                Y,
                0.083 * pace
                + 0.036 * breath
                + 0.125 * read
                - 0.069 * offing
                - 0.092 * trace
                + 0.139 * lift
                + 0.163 * fall
                - 0.083 * toss
                + 0.114 * jolt
                - 0.161 * tuck
                + 0.077 * sight
                + 0.141 * sing
                - 0.094 * wave
                + 0.134 * stow
                - 0.098 * stoop,
            )
            @ Q(
                X,
                -0.094 * abs(pace)
                - 0.039 * breath
                - 0.101 * read
                + 0.037 * offing
                - 0.077 * trace
                - 0.139 * lift
                - 0.211 * fall
                + 0.028 * toss
                - 0.143 * jolt
                - 0.083 * tuck
                - 0.111 * sight
                - 0.103 * wave
                - 0.089 * stoop,
            )
        )
        key(f"Braid.{i}", previous.inverted() @ q)
        previous = q
    key(
        "Compass",
        Q(
            Y,
            -0.221 * pace
            - 0.087 * read
            + 0.111 * offing
            - 0.212 * trace
            + 0.093 * lift
            - 0.139 * aim
            + 0.181 * steer
            - 0.121 * close
            + 0.357 * jolt
            - 0.173 * tuck
            - 0.11 * sight
            + 0.201 * sing
            - 0.173 * wave
            + 0.102 * stow
            - 0.289 * stoop,
        )
        @ Q(
            X,
            -0.167 * abs(pace)
            - 0.079 * read
            - 0.143 * trace
            - 0.083 * lift
            - 0.239 * aim
            - 0.279 * steer
            - 0.086 * close
            - 0.307 * jolt
            - 0.123 * tuck
            - 0.094 * sight
            - 0.142 * sing
            - 0.177 * wave
            - 0.183 * stoop,
        ),
    )
    key(
        "Satchel",
        Q(
            X,
            -0.099 * abs(pace)
            - 0.097 * read
            - 0.084 * trace
            - 0.131 * lift
            - 0.091 * aim
            - 0.206 * steer
            - 0.064 * close
            - 0.193 * jolt
            - 0.139 * tuck
            - 0.094 * sing
            - 0.101 * wave
            - 0.153 * stoop,
        )
        @ Q(
            Y,
            0.137 * pace
            + 0.116 * trace
            - 0.069 * lift
            + 0.154 * aim
            - 0.079 * steer
            + 0.173 * jolt
            - 0.113 * tuck
            + 0.143 * sight
            - 0.082 * sing
            + 0.12 * wave
            + 0.193 * stoop,
        ),
    )
    for side in (-1, 1):
        s = "." + str(side)
        a, k, h = legs[s]
        step = beat("Attack", 0.131, 0.363, 0.623, 0.913) if side < 0 else 0
        target = (
            h
            + Y * (0.126 * side * walk * cos(p) - 0.306 * step)
            + Z * (0.092 * max(0, side * pace) ** 2 + 0.391 * step * (1 - step))
        )
        upper, lower, ext = solve(a, k, h, target - a - shift)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted())
        key(
            "Hem" + s,
            Q(
                X,
                0.126 * side * cos(p) * walk
                - 0.212 * step
                - 0.073 * trace
                + 0.051 * aim
                + 0.09 * steer
                - 0.094 * jolt
                - 0.109 * tuck
                - 0.077 * sight
                + 0.091 * wave
                - 0.111 * stoop,
            )
            @ Q(
                Y,
                -side
                * (
                    0.042 * abs(pace)
                    + 0.036 * trace
                    + 0.046 * aim
                    + 0.058 * steer
                    + 0.072 * jolt
                    + 0.097 * tuck
                    + 0.096 * stoop
                ),
            ),
            Z * (0.096 * tuck + 0.137 * stoop + 0.029 * aim + 0.036 * steer),
        )
    # The charts brace against the sternum, tilt under her chin,
    # then pivot as one bundle to face the three blank bearings.
    glance = (
        Q(
            Z,
            -0.22 * yaw
            + 0.151 * read
            - 0.138 * offing
            + 0.121 * trace
            - 0.213 * lift
            - 0.17 * steer
            + 0.153 * close
            - 0.167 * jolt
            + 0.202 * tuck
            + 0.189 * sight
            - 0.359 * sing
            + 0.147 * wave
            - 0.107 * stow,
        )
        @ Q(
            Y,
            0.071 * pace
            + 0.021 * breath
            + 0.167 * read
            - 0.115 * offing
            + 0.233 * trace
            - 0.291 * lift
            + 0.119 * steer
            + 0.133 * close
            + 0.317 * jolt
            - 0.251 * tuck
            + 0.318 * sight
            - 0.414 * sing
            + 0.266 * wave
            - 0.116 * dock
            + 0.193 * stow
            + 0.111 * stoop,
        )
        @ Q(
            X,
            0.063 * pace
            + 0.091 * trace
            - 0.114 * lift
            + 0.089 * close
            - 0.11 * tuck
            + 0.219 * sight
            + 0.161 * sing
            - 0.137 * wave
            + 0.177 * stoop,
        )
    )
    point = V((0.12 + 0.051 * steer, -1, -0.031 - 0.136 * steer)).normalized()
    orient = glance.slerp(spine.inverted() @ axis.rotation_difference(point), aim)
    center = grip + V(
        (
            0.036 * pace
            - 0.031 * read
            + 0.058 * offing
            + 0.044 * trace
            - 0.091 * lift
            + 0.174 * aim
            - 0.021 * steer
            + 0.046 * close
            - 0.076 * jolt
            + 0.031 * tuck
            - 0.097 * sight
            + 0.044 * sing
            + 0.101 * wave
            - 0.042 * dock
            + 0.043 * stow
            - 0.091 * stoop,
            0.012 * breath
            - 0.037 * abs(pace)
            - 0.057 * read
            + 0.014 * offing
            + 0.031 * trace
            - 0.083 * lift
            - 0.177 * aim
            - 0.061 * steer
            + 0.041 * close
            - 0.085 * jolt
            + 0.037 * tuck
            - 0.068 * sight
            - 0.104 * sing
            - 0.039 * wave
            + 0.024 * dock
            + 0.023 * stow
            - 0.097 * stoop,
            0.014 * breath
            + 0.019 * abs(pace)
            - 0.064 * read
            + 0.043 * offing
            - 0.078 * trace
            + 0.148 * lift
            + 0.118 * aim
            - 0.083 * steer
            - 0.097 * close
            + 0.073 * jolt
            + 0.096 * tuck
            + 0.014 * sight
            + 0.207 * sing
            + 0.041 * wave
            + 0.083 * dock
            + 0.041 * stow
            - 0.166 * stoop,
        )
    )
    # Project the midpoint back into both reach spheres before IK.
    for i in range(7):
        for a, e, w, c in arms.values():
            d = center + orient @ (w - grip) - a
            extra = d.length - (e - a).length - (w - e).length + 0.004
            center -= d.normalized() * max(0, extra)
    for side in (-1, 1):
        s = "." + str(side)
        a, e, w, c = arms[side]
        upper, lower, ext = solve(a, e, w, center + orient @ (w - grip) - a)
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
                        0.034 * breath
                        + 0.029 * read
                        - 0.026 * trace
                        + 0.038 * aim
                        - 0.024 * steer
                        + 0.051 * jolt
                        + 0.032 * sight
                        - 0.023 * sing
                        + 0.039 * stow
                    ),
                ),
            )
    key("Implement")
    for i, tip in enumerate(tips):
        sign = 0 if i == 0 else 1 if i == 1 else -1
        start = (28.5 + 1.14 * i) / 72
        peak = (38 + 1.25 * i) / 72
        fade = beat("Attack", start, start + 0.067, peak + 0.043, peak + 0.214)
        travel = ease((t - start) / (peak - start))
        scatter = ease((t - peak) / 0.214)
        if fade:
            origin = hip + shift + spine @ (center - hip + orient @ (tip - grip))
            destination = V(
                (
                    sign * (0.321 + 0.179 * scatter),
                    -1.621 + 0.112 * i + 0.193 * scatter,
                    1.194 + sign * 0.147 - 0.479 * scatter,
                )
            )
            pos = origin.lerp(destination, travel) + Z * 0.116 * sin(pi * travel)
            spin = (
                Q(Z, -0.41 + 0.471 * sin(pi * travel) + 0.412 * sign * scatter)
                @ Q(X, scatter * 0.817)
                @ Q(Y, (1 - 0.217 * i) * (4.966 * travel + 3.437 * scatter))
            )
        else:
            pos = hip
            spin = Q()
        label = f"Rose.{i}"
        key(label, spin, pos - hip - shift)
        bone = rig.pose.bones[label]
        bone.scale = V((1, 1, 1)) * max(0.0001, fade)
        bone.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
