"""Wenna Slip, bunk curtain maker. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
import bmesh
from pathlib import Path
from math import sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/wenna_slip"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Wenna Slip" and len(body.data.vertices) == 32061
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
    ankle = V((side * 0.157, -side * -0.119, 0.13))
    start = hip + X * 0.109 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.121
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)


arms = {}
names = ["Thumb", "Index", "Middle", "Ring", "Little"]
digits = {}
# Carry a tightly wound bolt against the shoulder. The fingertips
# curve up its outside edge, the thumb rests in the inner valley.
origin = V((0.224, 0.187, 1.502))
clothEdge = V((0.427, -0.493, 1.319))
boltAxis = (clothEdge - origin).normalized()
boltRight = boltAxis.cross(-Z).normalized()
up0 = boltAxis.cross(boltRight).normalized()
grip = origin.lerp(clothEdge, 0.738)


def ring(a, z, r):
    return grip + boltAxis * z + r * (boltRight * sin(a) - up0 * cos(a))


snip = V((-0.461, -0.186, 0.899))
for side in (-1, 1):
    s = "." + str(side)
    a = V((side * 0.177, 0.009, 1.454 + 0.011 * side))
    if side > 0:
        e = V((0.333, -0.063, 1.176))
        w = ring(0.226, -0.097, 0.172)
        rows = [
            [
                ring(a, z, r)
                for a, z, r in [
                    (-0.034, -0.067, 0.161),
                    (-0.213, -0.053, 0.163),
                    (-0.373, -0.034, 0.164),
                    (-0.504, -0.023, 0.161),
                ]
            ]
        ]
        for i in range(4):
            rows.append(
                [
                    ring(
                        0.303 + 0.033 * i + 0.471 * t,
                        -0.032 + 0.023 * i + 0.014 * t,
                        0.161 + 0.004 * sin(pi * t),
                    )
                    for t in (0, 0.333, 0.667, 1)
                ]
            )
    else:
        e = V((-0.314, -0.006, 1.181))
        w = V((-0.423, -0.154, 0.953))
        rows = [
            [
                snip + V(v)
                for v in [
                    (0.023, -0.021, 0.014),
                    (0.045, -0.022, -0.013),
                    (0.05, -0.017, -0.042),
                    (0.043, -0.008, -0.058),
                ]
            ]
        ]
        for i in range(4):
            rows.append(
                [
                    snip
                    + V(
                        (
                            -0.011 - 0.02 * i,
                            -0.013 + 0.008 * i + 0.049 * t * t,
                            -0.024 - 0.056 * t + 0.012 * i / 3,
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
    joint("Hem" + s, hip + X * 0.094 * side, hip + X * 0.248 * side - Z * 0.74, "Root")
joint("Implement", grip, clothEdge, "Hand.1")
joint("Shears", snip, snip - Z * 0.37, "Hand.-1")
joint("Pinbag", V((0.068, -0.201, 1.101)), V((0.084, -0.25, 0.9)), "Root")
joint("Apron", V((-0.141, -0.19, 1.072)), V((-0.221, -0.308, 0.529)), "Root")
for i in range(7):
    joint(
        f"Drape.{i}",
        hip + Y * (0.088 * i / 6),
        hip + Y * (0.088 * i / 6) + Z * 0.044,
        "Root",
    )
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(966)
front = paint("Harbour", folder / "march-concepts/wenna_slip.webp")
back = paint("Quayside", folder / "march-back-paintings/wenna_slip-rear.webp")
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
    d = (v - mid) * 2.155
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
            (ink, 0.00321, 0.00052),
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
        "wenna_slip",
        rig,
        b,
        front,
        face,
        0.264,
        -0.209,
        1,
        False,
        0.501,
        0.00444,
        landmarks=coords,
    )
for name, rgb, rough in [
    ("Warm sclera", (0.306, 0.204, 0.158), 0.72),
    ("Hazel", (0.016, 0.031, 0.029), 0.47),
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
    lower = ease((627 * v - 66) / 4.5)
    middle = ease((627 * u - 328) / 12)
    return (
        u + 0.011 * ease((325 - 627 * u) / 12) - 0.0085 * lower * middle,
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
z = 55 - 3 * np.cos(a) * np.cos(r * pi / 2) + 2 * np.sin(10 * a + 7 * v) * (1 - r)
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
    d = 0.264 * f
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


cloth(neck, 60, 31, front, lambda t, v: px(335 + 6 * cos(t * tau + v), 95 - 14 * v))
b.bone = "Head"
curls = [
    material(f"Smoked oak {i}", c)
    for i, c in enumerate(
        [
            (0.012, 0.006, 0.005),
            (0.021, 0.009, 0.005),
            (0.031, 0.014, 0.008),
            (0.046, 0.026, 0.013),
            (0.053, 0.029, 0.022),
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
for side in (-1, 1):
    for i in range(19):
        p = cap(side * (1.082 + 0.056 * i), 0.732)
        h = loc(side * (0.113 + 0.011 * sin(i)), 0.046 - 0.092 * sin(i), -0.048)
        q = loc(
            side * (0.091 + 0.011 * cos(i * 3)),
            0.041 - 0.096 * i / 18,
            -0.147 - 0.033 * cos(i),
        )
        lock(
            lambda t: arc(p, h, q, t)
            + right * 0.009 * sin(14 * t + i * 0.337)
            + forward * 0.008 * cos(13 * t + 0.514 * i),
            0.0081,
            i % 4,
            56,
        )


# Woven madder checks. Warp and weft cross in a small repeating
# tile shared by the coif, neckerchief and the unfurled curtain.
def weave():
    image = bpy.data.images.new("Madder check", 512, 512, alpha=False)
    v, u = np.mgrid[:512, :512]
    ix, iy = (u // 64) % 2, (v // 64) % 2
    colors = np.array(
        [[0.296, 0.143, 0.106], [0.52, 0.308, 0.237], [0.758, 0.554, 0.432]]
    )[ix + iy]
    rng = np.random.default_rng(420)
    colors *= rng.normal(1, 0.06, (512, 512, 1))
    colors *= 1 + 0.041 * np.cos(3 * u + v)[..., None]
    colors[(u % 64 < 3) | (v % 64 < 3)] *= 0.699
    rgba = np.ones((512, 512, 4), np.float32)
    rgba[:, :, :3] = np.clip(colors, 0, 1)
    image.pixels.foreach_set(rgba.ravel())
    image.update()
    image.pack()
    mat = front.copy()
    mat.name = "Checked homespun"
    next(n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE").image = image
    return mat


checked = weave()
# Hollow hood. The opening sweeps towards a brow peak and the cloth
# gathers at the nape, leaving room for the loose curls.
blue = material("Wine", (0.091, 0.029, 0.018))
selvedge = material("Faded edge", (0.34, 0.173, 0.112))


def hood(t, v):
    a = (t - 0.5) * 4.472
    b = v * pi * 0.542
    x = (0.154 - 0.017 * cos(a) + 0.006 * sin(9 * a + 6 * v)) * sin(a)
    z = 0.153 * cos(a) - 0.009 * sin(a * 2)
    f = 0.088 - 0.081 * sin(0.813 * a) ** 2 - 0.009 * sin(a * 4)
    return loc(
        x * cos(b) - 0.009 * v,
        f * (1 - v) ** 2 - 0.197 * sin(b),
        z * cos(b) - 0.097 * v**3 + 0.006 * sin(11 * a + 6 * v),
    )


cloth(hood, 63, 24, checked, lambda t, v: (2.876 * t + 0.119 * v, 1.19 * v))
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
            (377 if side > 0 else 252) + 9 * sin(t * tau),
            (563 if side > 0 else 599) - 26 * v,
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
        lambda t, v: px((248 if side > 0 else 394) + 8 * sin(t * tau), (571 - 51 * v)),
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
    lambda t, v: px(349 + 17 * sin(6 * tau * t + v * 2), 188 - 31 * v),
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


cloth(band, 44, 11, front, lambda t, v: px(334 + 7 * sin(11 * t + v), 134 - 13 * v))
b.grid("Collar backing", lambda t, v: band(t, 1).lerp(V((0, 0, 1.537)), v), 44, 4, hemp)
tube(lambda t: band(t, 1), 0.003, hemp, 41)
# Kerchief, stitched crossed braces and a fishtail back.
b.bone = "Spine"
for i in (0, 1):

    def wrap(t, v):
        a = t * tau
        r = 0.164 - 0.051 * v - 0.012 * i + 0.009 * cos(5 * a + 11 * v)
        return V(
            (
                r * sin(a),
                -(r + 0.023) * cos(a),
                1.451
                + 0.105 * v
                + 0.029 * i
                - 0.032 * cos(a)
                + 0.029 * sin(2 * a + 2.947 * i),
            )
        )

    cloth(
        wrap, 63, 16, checked, lambda t, v: (3.42 * t, 0.471 * v + 0.041 * sin(tau * t))
    )
    tube(lambda t: wrap(t, 1), 0.0047, selvedge, 61)
    b.grid("Backing", lambda t, v: wrap(t, 1).lerp(V((0, 0, 1.521)), v), 63, 3, knot)
for i in (0, 1):

    def strapline(t, v):
        a = (pi - 0.73 + 1.686 * v if i else 0.732 - 1.674 * v) + 0.269 * t
        return V(
            (
                (0.17 + 0.014 * sin(pi * v)) * sin(a),
                -(0.149 + 0.048 * sin(pi * v)) * cos(a),
                1.164 + 0.347 * v,
            )
        )

    cloth(strapline, 8, 16, back, lambda t, v: px(324 + 7 * t, 157 + 16 * v))
    for k in (0, 1):
        tube(lambda t: strapline(k, t), 0.0044, knot, 23)
        for j in range(11):
            tube(lambda t: strapline(k, (j + 0.52 * t) / 11), 0.00138, hemp, 6)
b.bone = "Hem.1"


def skirt(a, v, length, extra=0):
    r = (
        0.184
        + 0.204 * v
        + 0.014 * sin(17 * a + v * 3)
        + 0.014 * cos(12 * a + 5 * v)
        + extra
    )
    return V(
        (
            r * sin(a),
            -(r - 0.063 * v) * cos(a) + 0.018 * v,
            1.131 - length * v + 0.019 * sin(6 * a + v),
        )
    )


cloth(
    lambda t, v: skirt(t * tau, v, 0.901),
    97,
    24,
    front,
    lambda t, v: px(292 + 22 * sin(t * tau * 6), 433 + 61 * v),
)
for j in range(15):

    def fall(t, v):
        a = tau * (j + t * 1.246) / 15 + 0.106 * sin(pi * v)
        return skirt(
            a,
            v,
            0.843 + 0.039 * sin(j * 3) + 0.023 * sin(t * 7) + 0.017 * sin(21 * t),
            0.023 + 0.013 * t,
        )

    cloth(
        fall,
        17,
        14,
        back,
        lambda t, v: px((241 if j % 3 else 298) + 21 * t, 402 + 76 * v),
    )
    tube(lambda t: fall(t, 1), 0.0041, worn, 16)
    for k in range(11):
        tube(
            lambda t: fall(k / 11, 1) - Z * t * (0.013 + 0.028 * sin(16 * k) ** 2),
            0.00137,
            hemp,
            5,
        )
for j in range(9):

    def patch(t, v):
        a = tau * (j + t * 1.23) / 9 - 0.212
        return skirt(
            a,
            v,
            0.583 + 0.071 * sin(5 * j) + 0.024 * sin(t * 13) + 0.079 * t,
            0.036 + 0.059 * v + 0.012 * sin(17 * t),
        )

    cloth(
        patch,
        25,
        17,
        front,
        lambda t, v: px(
            (338 if j % 3 else 391) + 21 * t, (331 if j % 3 else 376) + 43 * v
        ),
    )
    tube(lambda t: patch(1, t), 0.0038, worn, 19)
    for k in range(12):
        tube(
            lambda t: patch((k + t * 0.671) / 12, 0.967 - 0.024 * sin(pi * t)),
            0.0021,
            hemp,
            7,
        )
b.bone = "Apron"


def apron(t, v):
    a = -0.948 + 0.773 * t - 0.306 * v
    r = 0.257 + 0.162 * v + 0.011 * sin(t * 23 + v * 3) + 0.012 * cos(v * 9 - t * 14)
    return V(
        (r * sin(a), -r * cos(a), 1.079 - (0.582 + 0.094 * t + 0.023 * cos(31 * t)) * v)
    )


cloth(apron, 37, 19, front, lambda t, v: px(273 + 19 * t, 318 + 101 * v))
for i in range(32):
    tube(lambda t: apron(i / 32, 1) - Z * t * 0.033 * sin(i * 11) ** 2, 0.002, berry, 5)
b.bone = "Root"


def belt(t, v):
    a = t * tau
    return V(
        (
            (0.194 + 0.046 * v) * sin(a),
            -(0.157 + 0.074 * v) * cos(a),
            1.195 - 0.141 * v + 0.009 * sin(3 * a),
        )
    )


cloth(belt, 64, 8, back, lambda t, v: px(287 + 23 * sin(17 * t), 218 + 16 * v))
for k in (0, 1, 0.354, 0.695):
    tube(lambda t: belt(t, k), 0.0086, worn if k != 1 else berry, 63)
loop(belt(-0.046, 0.451) - Y * 0.016, X * 0.031, Z * 0.034, 0.0053, brass)
for j in range(3):
    b.bone = "Pinbag" if j == 0 else "Root"

    def bag(t, v):
        a = tau * t
        s = 0.381 - 1.687 * j
        return V((0.197 * sin(s), -0.201 * cos(s), 1.119)) + V(
            (
                0.111 * sin(a) + 0.061 * v * sin(s),
                -(0.054 + 0.023 * sin(pi * v)) * cos(a) - 0.085 * v * cos(s),
                -0.192 * v + 0.013 * sin(5 * a + v),
            )
        )

    cloth(bag, 34, 14, back, lambda t, v: px(304 + 17 * sin(tau * t), 276 + 36 * v))
    for i in (0, 1):
        b.grid(
            "Pouch end",
            lambda t, v: bag(t, i).lerp((bag(0.25, i) + bag(0.75, i)) * 0.5, v),
            34,
            3,
            knot,
        )
        tube(lambda t: bag(t, i), 0.0057, knot, 31)
    if j:

        def flap(t, v):
            a = (t - 0.5) * 0.491
            return bag(a, v * (0.394 + 0.181 * sin(pi * t))) - Y * 0.009

        cloth(flap, 25, 8, front, lambda t, v: px(342 + 19 * t, 263 + 12 * v))
        tube(lambda t: flap(t, 1), 0.0042, hemp, 21)
        sphere(flap(0.5, 0.846), (0.0099,) * 3, brass, 9)
    else:
        pillow = V((0.082, -0.241, 1.109))
        sphere(pillow, (0.083, 0.047, 0.046), pale, 21)
        for i in range(11):
            a = (i - 5) * 0.239
            p = pillow + V((0.09 * sin(a), -0.024, 0.104 * cos(a)))
            tube(lambda t: pillow.lerp(p, t), 0.00191, iron, 6)
            sphere(p, (0.0051,) * 3, berry if i % 2 else gold, 7)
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
        lambda t, v: px(286 + 8 * sin(t * tau), 129 + 26 * v),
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
        lambda t, v: px(282 + 12 * sin(t * tau + 2 * v), 126 + 54 * v),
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
    sphere(e, (0.047, 0.047, 0.048), flesh, 13)
    b.bone = "Forearm" + s
    along = (w - e).normalized()
    cross = along.cross(Z).normalized()
    depth = along.cross(cross)

    def forearm(t, v):
        u = t * tau
        r = 0.048 - 0.022 * v + 0.009 * sin(pi * v) + 0.002 * sin(4 * u + v)
        return e.lerp(w, v) + r * (cross * sin(u) + depth * cos(u))

    cloth(forearm, 28, 17, front, lambda t, v: px(280 + 6 * sin(t * tau), 222 + 49 * v))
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
    sphere(palm, (0.04, 0.041, 0.04), flesh, 17)
    for j, path in enumerate(rows):
        knuckle = path[0]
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

        radius = 0.0139 - 0.00077 * j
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
                finger(0.931) + (X if side > 0 else -Y) * 0.007,
                (0.005, 0.004, 0.006),
                skin,
                9,
            )
# Canvas cylinder with a ragged, spiral cut and tightened bands.
b.bone = "Implement"


def roll(t, v, r=0):
    a = tau * t
    f = 0.144 + 0.004 * cos(6 * a + v * 3) + 0.006 * sin(4 * a - v * 5) + r
    return (
        origin.lerp(clothEdge, v)
        + f * (boltRight * sin(a) - up0 * cos(a))
        + boltAxis * (0.007 * sin(7 * a + v * 2))
    )


cloth(
    roll, 46, 37, front, lambda t, v: px(421 + 41 * v, 132 + 18 * v + 11 * sin(t * tau))
)
for k in (0, 1):
    p = clothEdge if k else origin
    d = boltAxis * (2 * k - 1)
    b.grid("Canvas end", lambda t, v: roll(t, k).lerp(p - d * 0.043, v), 46, 8, worn)

    def spiral(t, v):
        a = t * tau * 3.569
        return (
            p
            + (boltRight * sin(a) - up0 * cos(a))
            * (0.141 - 0.128 * t + 0.003 * cos(6 * a) + 0.003 * sin(9 * a))
            + d * (0.021 * v - 0.014 * t + 0.009 * cos(7 * a) - 0.011)
        )

    cloth(spiral, 132, 5, front, lambda t, v: px(465 + 22 * t, 159 + 12 * v))
    tube(lambda t: spiral(t, 1), 0.0049, linen, 193)
    tube(lambda t: roll(t, k), 0.0048, hemp, 45)
for v in (0.211, 0.611):
    for j in range(4):
        tube(
            lambda t: roll(t, v + 0.019 * j + 0.013 * cos(t * tau * 2 + j), 0.0053),
            0.0072,
            hemp if j != 3 else worn,
            47,
        )
    p = roll(0.489, v + 0.026, 0.017)
    for side in (-1, 1):
        loop(
            p + boltRight * 0.031 * side, boltRight * 0.032, Z * 0.027, 0.0058, hemp, 23
        )
        tube(
            lambda t: p
            + boltRight * 0.078 * side * t
            + boltAxis * 0.018 * sin(6 * t)
            - Z * t * t * 0.057,
            0.0041,
            hemp,
            15,
        )
# Closed tailoring shears with horn loops.
b.bone = "Shears"
horn = material("Carved bone", (0.572, 0.417, 0.247))
metal = material("Cloth steel", (0.146, 0.113, 0.082))
metal.metallic = 0.656
metal.roughness = 0.356
pivot = snip - Z * 0.169 - X * 0.009
for side in (-1, 1):
    p = snip + X * (0.041 * side - 0.01) - Z * 0.046
    loop(p, X * 0.029, Z * 0.054, 0.0091, horn, 27)
    tube(lambda t: arc(p - Z * 0.046, p - Z * 0.114, pivot, t), 0.013, horn, 19)

    def leaf(t, v):
        r = 0.022 * (1 - v)
        return (
            pivot
            - Z * 0.237 * v
            + V(
                (
                    r * (side + 0.801 * sin(t * tau)) - 0.019 * v,
                    0.007 * cos(t * tau) + 0.005 * side,
                    0,
                )
            )
        )

    b.grid("Closed blades", leaf, 14, 8, metal)
    tube(lambda t: leaf(0.25 if side < 0 else 0.75, t), 0.0022, brass, 14)
sphere(pivot, (0.027, 0.016, 0.027), iron, 14)
sphere(pivot - Y * 0.014, (0.013, 0.007, 0.013), brass, 10)
# Six lengths between seven batten joints. Keep one continuous
# woven face across each fold and embroider both selvedges.
b.bone = "Drape.0"


def clothStrip(t, v):
    return hip + V(
        (
            0.526 * (t - 0.5),
            v * 0.88,
            0.012 * sin(24 * t + 5 * v) + 0.017 * sin(9 * v + 5 * t),
        )
    )


cloth(clothStrip, 46, 62, checked, lambda t, v: (1.369 * t, 2.483 * v))
for k in (0, 1):
    tube(lambda t: clothStrip(k, t), 0.0095, berry, 37)
    tube(lambda t: clothStrip(t, k), 0.0081, hemp, 37)
    for j in range(23):
        tube(
            lambda t: clothStrip((j + 0.636 * t) / 23, 0.042 + 0.916 * k),
            0.00261,
            horn,
            5,
        )
for j in range(31):
    tube(
        lambda t: clothStrip(j / 31, 1) + Y * 0.046 * t - Z * 0.025 * t * t,
        0.0041,
        berry,
        6,
    )
finish(body, rig, None)
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
    if name == "Hem.1":
        f = ease((1.124 - z) / 0.542)
        left = ease((0.181 - x) / 0.362)
        bind(v, {"Hem.1": f * (1 - left), "Hem.-1": f * left, "Root": 1 - f})
    elif name == "Drape.0":
        v.co = hip + (v.co - hip) * 0.1
        d = max(0, min(6, (y - hip.y) * 6 / 0.88))
        i = min(5, int(d))
        f = d - i
        bind(v, {f"Drape.{i}": 1 - f, f"Drape.{i+1}": f})
    elif name == "Spine" and z > 1.545 and x * x + y * y < 0.007:
        f = ease((z - 1.545) / 0.087)
        bind(v, {"Head": f, "Spine": 1 - f})
    elif name == "Spine" and z < 1.337:
        f = ease((z - 1.131) / 0.181)
        bind(v, {"Root": 1 - f, "Spine": f})
counts = dict(Idle=126, Move=42, Attack=70, Hit=20, Victory=86, Yield=65)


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
    sway = sin(p) * (name == "Idle")
    check = beat("Idle", 0.018, 0.293, 0.407, 0.581)
    peer = beat("Idle", 0.369, 0.673, 0.729, 0.982)
    grip_ = beat("Attack", 0.016, 0.163, 0.187, 0.351)
    lift = beat("Attack", 0.106, 0.271, 0.316, 0.468)
    flick = beat("Attack", 0.271, 0.427, 0.492, 0.694)
    air = beat("Attack", 0.439, 0.611, 0.674, 0.879)
    draw = beat("Attack", 0.668, 0.817, 0.861, 0.976)
    hurt = beat("Hit", 0.019, 0.178, 0.256, 0.537)
    mend = beat("Hit", 0.176, 0.422, 0.506, 0.98)
    up = beat("Victory", 0.024, 0.322, 0.391, 0.655)
    fan = beat("Victory", 0.244, 0.478, 0.614, 0.782)
    tip = beat("Victory", 0.48, 0.716, 0.773, 0.947)
    pride = beat("Victory", 0.693, 0.948)
    fold = beat("Yield", 0.016, 0.383)
    bend = beat("Yield", 0.307, 0.972)
    shift = V(
        (
            0.043 * pace
            + 0.021 * sway
            + 0.031 * check
            - 0.026 * peer
            + 0.047 * grip_
            + 0.034 * lift
            - 0.071 * flick
            - 0.042 * air
            + 0.054 * draw
            + 0.073 * hurt
            - 0.038 * mend
            - 0.052 * up
            + 0.047 * fan
            + 0.033 * tip
            - 0.04 * pride
            - 0.051 * fold
            + 0.105 * bend,
            0.007 * sway
            - 0.013 * check
            + 0.019 * peer
            - 0.028 * grip_
            + 0.059 * lift
            - 0.184 * flick
            - 0.087 * air
            + 0.037 * draw
            + 0.088 * hurt
            - 0.057 * mend
            + 0.009 * up
            - 0.041 * fan
            + 0.028 * tip
            - 0.022 * pride
            - 0.033 * fold
            - 0.109 * bend,
            -0.037 * pace**2
            + 0.01 * sway
            - 0.019 * check
            - 0.011 * peer
            - 0.038 * grip_
            - 0.059 * lift
            - 0.079 * flick
            - 0.041 * air
            - 0.062 * draw
            - 0.058 * hurt
            - 0.106 * mend
            + 0.008 * up
            - 0.031 * fan
            - 0.047 * tip
            + 0.008 * pride
            - 0.061 * fold
            - 0.119 * bend,
        )
    )
    yaw = (
        0.102 * pace
        + 0.273 * check
        - 0.19 * peer
        + 0.274 * grip_
        + 0.284 * lift
        - 0.394 * flick
        - 0.221 * air
        + 0.206 * draw
        + 0.389 * hurt
        - 0.221 * mend
        - 0.309 * up
        + 0.307 * fan
        - 0.167 * tip
        - 0.139 * pride
        + 0.26 * fold
        - 0.355 * bend
    )
    pitch = (
        0.068 * pace**2
        + 0.019 * sway
        + 0.074 * check
        - 0.039 * peer
        + 0.149 * grip_
        - 0.14 * lift
        + 0.243 * flick
        + 0.094 * air
        - 0.076 * draw
        - 0.231 * hurt
        + 0.309 * mend
        - 0.174 * up
        + 0.094 * fan
        + 0.138 * tip
        - 0.064 * pride
        + 0.101 * fold
        + 0.34 * bend
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, pitch)
        @ Q(
            Y,
            0.049 * pace
            + 0.083 * check
            - 0.091 * peer
            + 0.149 * grip_
            - 0.13 * lift
            + 0.121 * flick
            - 0.08 * air
            + 0.11 * draw
            - 0.176 * hurt
            + 0.117 * mend
            - 0.084 * up
            + 0.137 * fan
            - 0.077 * tip
            + 0.118 * fold
            - 0.169 * bend,
        )
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    head = (
        Q(
            Z,
            -0.742 * yaw
            + 0.331 * check
            - 0.403 * peer
            + 0.148 * grip_
            - 0.199 * lift
            - 0.216 * flick
            - 0.276 * air
            + 0.231 * draw
            + 0.29 * hurt
            - 0.268 * mend
            + 0.15 * up
            - 0.244 * fan
            - 0.427 * tip
            + 0.206 * pride
            + 0.217 * fold
            - 0.193 * bend,
        )
        @ Q(
            X,
            0.024 * pace
            - 0.047 * sway
            + 0.307 * check
            - 0.117 * peer
            + 0.253 * grip_
            - 0.081 * lift
            - 0.167 * flick
            + 0.154 * air
            - 0.082 * draw
            - 0.193 * hurt
            + 0.167 * mend
            - 0.159 * up
            + 0.022 * fan
            + 0.247 * tip
            - 0.033 * pride
            + 0.228 * fold
            + 0.263 * bend,
        )
        @ Q(
            Y,
            0.104 * check
            - 0.179 * peer
            + 0.153 * grip_
            - 0.087 * lift
            - 0.102 * flick
            + 0.146 * air
            + 0.096 * draw
            - 0.213 * hurt
            + 0.141 * mend
            - 0.131 * up
            + 0.077 * fan
            + 0.141 * tip
            - 0.139 * fold,
        )
    )
    key("Head", head)
    key(
        "Pinbag",
        Q(
            X,
            -0.136 * abs(pace)
            - 0.093 * check
            - 0.11 * grip_
            - 0.079 * lift
            - 0.158 * flick
            - 0.239 * air
            - 0.091 * draw
            - 0.234 * hurt
            - 0.102 * mend
            - 0.131 * up
            - 0.164 * fan
            - 0.117 * tip
            - 0.243 * bend,
        )
        @ Q(
            Y,
            0.169 * pace
            - 0.084 * check
            + 0.126 * grip_
            - 0.134 * lift
            + 0.191 * flick
            - 0.173 * air
            + 0.101 * draw
            - 0.163 * hurt
            + 0.137 * mend
            + 0.138 * up
            - 0.121 * fan
            + 0.073 * fold,
        ),
    )
    key(
        "Apron",
        Q(
            X,
            0.136 * walk * cos(p)
            - 0.092 * check
            - 0.117 * grip_
            - 0.071 * lift
            - 0.291 * flick
            - 0.228 * air
            - 0.146 * draw
            - 0.204 * hurt
            - 0.173 * mend
            - 0.176 * fan
            - 0.117 * tip
            - 0.349 * bend,
        )
        @ Q(
            Y,
            0.103 * pace
            + 0.153 * grip_
            - 0.126 * lift
            + 0.237 * flick
            - 0.041 * air
            + 0.112 * draw
            + 0.198 * hurt
            + 0.13 * up
            - 0.124 * fan
            + 0.159 * tip
            - 0.106 * fold,
        ),
    )
    for side in (-1, 1):
        s = "." + str(side)
        a, k, h = legs[s]
        step = beat("Attack", 0.167, 0.394, 0.597, 0.847) if side < 0 else 0
        target = (
            h
            + Y * (0.129 * side * walk * cos(p) - 0.286 * step)
            + Z * (0.093 * max(0, side * pace) ** 2 + 0.39 * step * (1 - step))
        )
        upper, lower, ext = solve(a, k, h, target - a - shift)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted())
        key(
            "Hem" + s,
            Q(
                X,
                0.118 * side * cos(p) * walk
                - 0.201 * step
                - 0.038 * lift
                + 0.073 * flick
                + 0.036 * air
                - 0.092 * hurt
                - 0.107 * mend
                - 0.071 * fan
                + 0.041 * tip
                - 0.119 * bend,
            )
            @ Q(
                Y,
                -side
                * (
                    0.029 * abs(pace)
                    + 0.043 * grip_
                    + 0.073 * flick
                    + 0.069 * air
                    + 0.078 * mend
                    + 0.098 * bend
                ),
            ),
            Z
            * (
                0.047 * abs(pace)
                + 0.053 * lift
                + 0.092 * flick
                + 0.053 * air
                + 0.047 * draw
                + 0.089 * hurt
                + 0.118 * mend
                + 0.044 * fan
                + 0.039 * tip
                + 0.134 * bend
            ),
        )
        a, e, w, c = arms[side]
        if side < 0:
            counter = (
                0.401 * walk * cos(p)
                + 0.061 * sway
                - 0.157 * check
                + 0.231 * peer
                + 0.103 * grip_
                - 0.383 * lift
                + 0.534 * flick
                + 0.157 * air
                - 0.187 * draw
                + 0.497 * hurt
                - 0.27 * mend
                - 0.114 * up
                + 0.237 * fan
                - 0.194 * tip
                + 0.079 * pride
                - 0.148 * fold
                - 0.319 * bend
            )
            spread = (
                0.043 * abs(pace)
                + 0.078 * check
                + 0.114 * grip_
                + 0.311 * lift
                + 0.419 * flick
                + 0.217 * air
                + 0.117 * draw
                + 0.268 * hurt
                + 0.137 * mend
                + 0.204 * up
                + 0.291 * fan
                + 0.118 * tip
                + 0.169 * fold
                + 0.328 * bend
            )
            armq = Q(Y, spread) @ Q(X, counter)
            d = armq @ (w - a)
            orient = armq @ Q(X, -0.19 * flick - 0.39 * bend)
        else:
            orient = Q(
                Z,
                0.083 * pace
                - 0.147 * check
                + 0.131 * peer
                + 0.176 * grip_
                + 0.09 * lift
                + 0.164 * flick
                + 0.241 * air
                - 0.174 * draw
                - 0.119 * hurt
                - 0.092 * mend
                - 0.183 * up
                + 0.197 * fan
                - 0.109 * tip
                + 0.081 * pride
                - 0.216 * fold
                + 0.142 * bend,
            ) @ Q(
                X,
                0.039 * pace
                + 0.089 * check
                - 0.067 * peer
                + 0.139 * grip_
                - 0.399 * lift
                + 0.203 * flick
                - 0.139 * air
                + 0.089 * draw
                - 0.217 * hurt
                - 0.112 * mend
                - 0.524 * up
                - 0.183 * fan
                + 0.297 * tip
                - 0.061 * pride
                + 0.172 * fold
                + 0.115 * bend,
            )
            target = grip + V(
                (
                    0.037 * pace
                    + 0.049 * check
                    - 0.043 * peer
                    - 0.066 * grip_
                    + 0.071 * lift
                    - 0.029 * flick
                    - 0.094 * air
                    + 0.063 * draw
                    + 0.099 * hurt
                    - 0.089 * mend
                    + 0.017 * up
                    + 0.132 * fan
                    - 0.086 * tip
                    + 0.061 * pride
                    - 0.086 * fold
                    + 0.029 * bend,
                    -0.051 * abs(pace)
                    - 0.029 * check
                    + 0.036 * peer
                    - 0.071 * grip_
                    - 0.061 * lift
                    - 0.197 * flick
                    - 0.073 * air
                    + 0.061 * draw
                    + 0.097 * hurt
                    - 0.033 * mend
                    - 0.134 * up
                    - 0.031 * fan
                    + 0.023 * tip
                    - 0.066 * fold
                    - 0.113 * bend,
                    0.019 * sway
                    + 0.03 * abs(pace)
                    - 0.047 * check
                    + 0.019 * peer
                    - 0.107 * grip_
                    + 0.159 * lift
                    + 0.041 * flick
                    + 0.109 * air
                    - 0.066 * draw
                    + 0.038 * hurt
                    + 0.119 * mend
                    + 0.214 * up
                    + 0.091 * fan
                    - 0.102 * tip
                    + 0.047 * pride
                    - 0.139 * fold
                    - 0.173 * bend,
                )
            )
            d = target + orient @ (w - grip) - a
        d = d.normalized() * min(d.length, (e - a).length + (w - e).length - 0.003)
        upper, lower, ext = solve(a, e, w, d)
        key("Arm" + s, upper, ext)
        key("Forearm" + s, upper.inverted() @ lower)
        key("Hand" + s, lower.inverted() @ orient)
        for j, label in enumerate(names):
            key(
                label + s,
                Q(
                    X,
                    0.024 * pace
                    + 0.017 * check
                    - 0.026 * grip_
                    + 0.023 * lift
                    + 0.061 * flick
                    - 0.021 * air
                    + 0.029 * hurt
                    + 0.036 * up
                    - 0.028 * tip
                    + 0.029 * fold,
                ),
            )
    key("Implement")
    key("Shears")
    # The roller feeds out the hem first. Each batten follows the
    # previous one, then the embroidered edge curls back under.
    source = hip + shift + spine @ (a + d + orient @ (clothEdge - w))
    for i in range(7):
        v = i / 6
        lag = 0.033 * (1 - v)
        show = beat("Attack", 0.306, 0.417, 0.627, 0.789)
        arc0 = beat(
            "Attack",
            0.301 + lag,
            37 / 70 + 0.016 * (0.5 - v),
            37 / 70 + 0.016 * (0.5 - v),
            0.794 + lag,
        )
        release = beat("Attack", 0.526, 0.66, 0.712, 0.81)
        pos = source.lerp(
            V(
                (
                    0.174 * (0.5 - v),
                    -1.561 + 0.271 * (2 * v - 1) ** 2,
                    1.171 + 0.788 * (0.5 - v),
                )
            ),
            arc0,
        )
        pos += V((-0.266 * release, 0.247 * release, -0.522 * release))
        label = f"Drape.{i}"
        q = (
            Q(Z, 0.364 * arc0 - 0.614 * release)
            @ Q(X, -pi * 0.5 + arc0 * (v - 0.5) * 1.938 + release * 0.466)
            if show
            else Q()
        )
        key(label, q, (pos if show else hip) - hip - shift - Y * (0.088 * v))
        bone = rig.pose.bones[label]
        bone.scale = V((1, 1, 1)) * max(0.001, show * 10)
        bone.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
