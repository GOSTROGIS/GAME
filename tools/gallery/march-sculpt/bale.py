"""Marnie Bale, sail salvager. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
import bmesh
from pathlib import Path
from math import sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/marnie_bale"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Marnie Bale" and len(body.data.vertices) == 33587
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
# Left hand closes on the bight. Three lengths of line lead to the
# glass fishing float and its loose net skirt.
grip = V((-0.211, -0.306, 1.343))
span = V((-0.211, -0.137, -0.726))
buoy = grip + span


def wind(t, z, r):
    return grip + V((r * sin(t), -r * cos(t), z))


for side in (-1, 1):
    s = "." + str(side)
    a = V((side * 0.184, -0.008, 1.461 - 0.013 * side))
    if side < 0:
        e = V((-0.311, -0.033, 1.224))
        w = grip + V((-0.043, 0.071, -0.032))
        rows = [
            [
                wind(t, z, r)
                for t, z, r in [
                    (2.104, 0.004, 0.049),
                    (1.973, 0.027, 0.04),
                    (1.441, 0.044, 0.033),
                    (0.596, 0.048, 0.027),
                ]
            ]
        ]
        for i in range(4):
            rows.append(
                [
                    wind(t - 0.041 * i, 0.033 - 0.022 * i + 0.004 * sin(j * 1.31), r)
                    for j, (t, r) in enumerate(
                        [
                            (-1.211, 0.044),
                            (-0.404, 0.034),
                            (0.396, 0.031),
                            (1.274, 0.029),
                        ]
                    )
                ]
            )
    else:
        e = V((0.287, 0.016, 1.162))
        w = V((0.319, -0.156, 0.938))
        rows = [
            [
                w + V(p)
                for p in [
                    (-0.025, -0.013, -0.042),
                    (-0.046, -0.015, -0.06),
                    (-0.058, -0.005, -0.084),
                    (-0.058, 0.006, -0.108),
                ]
            ]
        ]
        for i in range(4):
            rows.append(
                [
                    w
                    + V(
                        (
                            -(1.5 - i) * 0.022 - 0.007 * j,
                            -0.008 + 0.007 * i + 0.004 * j * j,
                            -0.078 - 0.022 * j + 0.008 * abs(i - 1),
                        )
                    )
                    for j in range(4)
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
joint("Implement", grip, grip + Z * 0.084, "Hand.-1")
for i in range(3):
    joint(
        f"Line.{i}",
        grip + span * (i / 3),
        grip + span * ((i + 1) / 3),
        f"Line.{i-1}" if i else "Implement",
    )
joint("Float", buoy, buoy - Z * 0.142, "Line.2")
joint("Net", buoy - Z * 0.132, buoy - Z * 0.428, "Float")
joint("Coil", grip, grip - Z * 0.295, "Implement")
joint("Keys", V((-0.108, -0.203, 1.098)), V((-0.199, -0.275, 0.794)), "Root")
joint("Knot", V((-0.054, 0.111, 1.691)), V((-0.075, 0.194, 1.563)), "Head")
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(966)
front = paint("Wreck", folder / "march-concepts/marnie_bale.webp")
back = paint("Sailcloth", folder / "march-back-paintings/marnie_bale-rear.webp")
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
    d = (v - mid) * 2.367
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
        "marnie_bale",
        rig,
        b,
        front,
        face,
        0.403,
        -0.097,
        1,
        False,
        0.532,
        0.00444,
        landmarks=coords,
    )
for name, rgb, rough in [
    ("Warm sclera", (0.306, 0.204, 0.158), 0.72),
    ("Hazel", (0.022, 0.049, 0.041), 0.47),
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
    middle = ease((627 * u - 305) / 12)
    return (
        u + 0.011 * ease((302 - 627 * u) / 12) - 0.0085 * lower * middle,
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
x = 304 - 5 * np.sin(a) * np.cos(r * pi / 2) + 4 * np.sin(5 * v + a) * np.sin(v * pi)
z = 53 - 3 * np.cos(a) * np.cos(r * pi / 2) + 2 * np.sin(10 * a + 7 * v) * (1 - r)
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
    d = 0.403 * f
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


cloth(neck, 60, 31, front, lambda t, v: px(298 + 6 * cos(t * tau + v), 97 - 17 * v))
b.bone = "Head"
curls = [
    material(f"Smoked oak {i}", c)
    for i, c in enumerate(
        [
            (0.038, 0.013, 0.004),
            (0.089, 0.024, 0.006),
            (0.149, 0.039, 0.011),
            (0.181, 0.069, 0.023),
            (0.229, 0.097, 0.031),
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
        lambda t: r * (0.096 + 0.904 * ease(t / 0.137)) * (1 - 0.929 * t),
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
        (0.1 + r) * sin(a) * sin(p),
        (0.116 + r) * cos(a) * sin(p) - 0.014,
        0.011 + (0.12 + r) * cos(p),
    )


b.grid("Hair", lambda t, v: cap(t * tau, v), 43, 17, curls[0])
bun = loc(-0.047, -0.138, -0.022)
for side in (-1, 1):
    for i in range(24):
        u = i / 23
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
                loc(0.059 * side, -0.152, 0.029 - 0.081 * u),
                bun,
                (t - 0.671) / 0.329,
            )

        lock(
            lambda t: swept(t) + right * 0.005 * sin(23 * t + i * 0.936),
            0.0092,
            i % 3,
            37,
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
            27,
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
# Wind lifts the short auburn spirals from the face. Follow each
# with a thinner sunlit thread of its own.
for side in (-1, 1):
    for i in range(27):
        u = i / 26
        start = cap(side * (0.26 + 1.827 * u), 0.94)
        tuck = loc(side * (0.077 + 0.028 * u), 0.058 - 0.141 * u, 0.127 - 0.188 * u)
        end = loc(side * (0.081 + 0.034 * u), 0.061 - 0.126 * u, 0.049 - 0.134 * u)

        def cork(t):
            r = 0.012 * sin(t * pi)
            return arc(start, tuck, end, t) + r * (
                Z * cos(19 * t + 0.517 * i) + right * sin(19 * t + 0.517 * i)
            )

        lock(cork, 0.0051, 1 + i % 3, 37)
for i in range(13):
    start = cap(-0.814 - 0.049 * i, 0.709)
    end = loc(
        -0.143 - 0.103 * abs(sin(3 * i)),
        0.027 - 0.089 * cos(i),
        0.023 + 0.081 * cos(i * 0.838),
    )

    def fly(t):
        r = 0.017 * sin(t * pi * 0.835)
        return start.lerp(end, t) + r * (
            up * sin(15 * t + 0.49 * i) + forward * cos(14 * t + 0.38 * i)
        )

    lock(fly, 0.0043, i % 5, 67)
b.bone = "Knot"
for n in range(2):
    p = V((-0.059, 0.136 + 0.039 * n, 1.683 - 0.071 * n))
    sphere(p, (0.065 - 0.019 * n, 0.054, 0.059), curls[0], 21)
    for i in range(24):
        a = i * tau / 24
        d = right * sin(a) + up * cos(a)

        def knotcurl(t):
            return (
                p
                + d * ((0.069 - 0.018 * n) * sin(pi * t) + 0.008 * cos(13 * t + a))
                + 0.059 * forward * cos(pi * t)
                + 0.019 * (right * cos(a) - up * sin(a)) * sin(9 * t + a)
            )

        tube(knotcurl, 0.0087, curls[i % 3], 21)
        lock(
            lambda t: knotcurl(t) + d * (0.009 + 0.006 * sin(i + 18 * t)),
            0.0046,
            1 + i % 4,
            29,
        )
    loop(p - Z * 0.053, X * (0.046 - 0.013 * n), Y * 0.041, 0.006, knot, 24)
b.bone = "Head"
for side in (-1, 1):
    for i in range(19):
        p = cap((0.029 + 0.059 * i) * side, 0.963)
        q = loc(side * 0.052, 0.099, 0.148 - 0.042 * i / 18)
        h = loc(side * 0.079, -0.041, 0.089 - 0.057 * i / 18)
        lock(
            lambda t: arc(p, q, h, t) + Z * 0.008 * sin(18 * t + 0.731 * i),
            0.0071,
            i % 4,
            34,
        )
for i in range(24):
    p = cap(-0.246 + 0.017 * i, 0.959, 0.003)
    q = loc(-0.018, 0.108, 0.144)
    h = loc(-0.054, -0.051, 0.106)
    lock(
        lambda t: arc(p, q, h, t)
        + X * 0.016 * sin(14 * t + i * 0.446)
        + Z * 0.009 * cos(12 * t + i),
        0.0071,
        i % 4,
        33,
    )
# Tuck sideburns behind the helix, tapering both ends into the hair.
for side in (-1, 1):
    for i in range(25):
        f = i / 24
        p = cap(side * (0.42 + 1.22 * f), 0.799)
        q = loc(side * 0.119, 0.077 - 0.072 * f, 0.079 - 0.048 * f)
        h = loc(side * 0.077, -0.094, 0.017 - 0.061 * f)

        def strand(t):
            return (
                arc(p, q, h, t)
                + Z * 0.014 * sin(t * 15 + f * 9) * sin(pi * t)
                + X * 0.006 * sin(12 * t + i * 0.45)
            )

        tube(strand, lambda t: 0.0057 * sin(t * pi), curls[i % 4], 37)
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
            (346 if side > 0 else 248) + 9 * sin(t * tau),
            (595 if side > 0 else 601) - 26 * v,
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
        lambda t, v: px((228 if side > 0 else 349) + 8 * sin(t * tau), (571 - 51 * v)),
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
        344 + 7 * sin(6 * tau * t + v * 2) + 3 * sin(t * tau * 13 + v * 4), 206 - 31 * v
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


cloth(band, 44, 11, front, lambda t, v: px(274 + 6 * sin(11 * t + v), 134 - 13 * v))
b.grid("Collar backing", lambda t, v: band(t, 1).lerp(V((0, 0, 1.537)), v), 44, 4, hemp)
tube(lambda t: band(t, 1), 0.003, hemp, 41)
# Full, asymmetric sail coat and dark inner sea dress.
b.bone = "Hem.1"


def coat(a, v, extra=0):
    flare = ease(0.949 * v)
    r = (
        0.184
        + 0.162 * v
        + 0.111 * flare
        + 0.017 * sin(14 * a + v * 4)
        + 0.013 * cos(19 * a - 3 * v)
        + extra
    )
    z = 1.173 - v * (
        0.927 + 0.047 * cos(a * 3 - v) + 0.023 * cos(7 * a) - 0.166 * max(0, sin(a))
    )
    return V(
        (
            r * sin(a) + 0.179 * flare,
            -(r - 0.021 * v) * cos(a) + 0.152 * v * v,
            z + 0.011 * cos(21 * a - v),
        )
    )


def under(t, v):
    a = t * tau
    r = 0.173 + 0.157 * v + 0.014 * sin(11 * a + v * 3)
    return V(
        (
            r * sin(a),
            -(r - 0.024 * v) * cos(a),
            1.16 - v * (0.684 + 0.076 * cos(3 * a) + 0.023 * sin(11 * a)),
        )
    )


cloth(under, 79, 23, front, lambda t, v: px(261 + 11 * sin(t * tau), 347 + 62 * v))
for i in range(9):

    def clothPanel(t, v):
        a = 0.071 + 0.683 * (i + 1.181 * t) + 0.072 * v
        return coat(a, v, 0.013 * t + 0.012 * sin(i * 3 + v * 5))

    cloth(clothPanel, 23, 21, back, lambda t, v: px(284 + 43 * t, 241 + 206 * v))
    for k in (0, 1):
        tube(lambda t: clothPanel(k, t), 0.0045, linen, 27)
    tube(lambda t: clothPanel(t, 1), 0.0041, linen, 25)
    for j in range(12):
        tube(
            lambda t: clothPanel((j + t * 0.473) / 12, 0.981 - 0.007 * sin(pi * t)),
            0.00162,
            hemp,
            5,
        )
# One triangular patch, shaped to the rippling cloth and whipstitched
# through both layers at the starboard hip.
black = material("Pitch black", (0.021, 0.013, 0.014))


def patch(t, v):
    a = 0.674 + 0.881 * v + 1.151 * t * (1 - v)
    return coat(a, 0.543 - 0.147 * t * (1 - v) + 0.286 * v, 0.042)


cloth(patch, 36, 26, front, lambda t, v: px(419 + 24 * t, 381 + 26 * v))
for edge in [lambda t: patch(t, 0), lambda t: patch(0, t), lambda t: patch(1, t)]:
    tube(edge, 0.0054, black, 32)
    for j in range(14):
        h = (j + 0.5) / 14
        p = edge(h)
        n = (edge(h + 0.01) - p).cross(p - V((0.151, 0.041, p.z))).normalized()
        tube(
            lambda t: p + n * (0.027 * t - 0.013) + X * 0.004 * sin(pi * t),
            0.0027,
            linen,
            5,
        )
b.bone = "Root"


def waist(t, v):
    a = t * tau
    return V(
        (
            (0.189 + 0.039 * v) * sin(a),
            -(0.17 + 0.044 * v) * cos(a),
            1.212 - 0.119 * v + 0.014 * sin(3 * a + 2 * v),
        )
    )


cloth(waist, 58, 11, front, lambda t, v: px(261 + 9 * sin(16 * t), 216 + 13 * v))
for k in (0, 1):
    tube(lambda t: waist(t, k), 0.0059, knot, 54)
loop(waist(-0.053, 0.452) - Y * 0.016, X * 0.034, Z * 0.031, 0.006, brass, 21)
for j in range(23):
    sphere(waist(j / 23, 0.57), (0.0068,) * 3, brass, 8)
b.bone = "Spine"
for i in (0, 1):

    def cape(t, v):
        a = pi + (t - 0.5) * (5.824 - 1.389 * v)
        r = (
            0.109
            + (0.244 + 0.042 * i) * v
            + 0.012 * cos(8 * a - v * 4)
            + 0.013 * sin(21 * a + v * 3) * v
        )
        return V(
            (
                r * sin(a),
                -(r - 0.057 * v) * cos(a) + 0.077 * v,
                1.519
                - (0.178 + 0.093 * i) * v
                + 0.021 * cos(4 * a + v)
                + 0.039 * v * cos(a),
            )
        )

    cloth(cape, 92, 14, back, lambda t, v: px(243 + 19 * sin(t * 26), 142 + 45 * v))
    tube(lambda t: cape(t, 1), 0.0049, linen, 73)
    for j in range(38):
        tube(
            lambda t: cape(j / 38, 1)
            + V((0.009 * t, 0.013 * sin(t * 5), -0.038 * t * sin(j * 17) ** 2)),
            0.0023,
            hemp,
            7,
        )
for side in (-1, 1):

    def lapel(t, v):
        a = side * (0.11 + 0.516 * t + 0.251 * v)
        r = 0.181 + 0.016 * cos(t * 14 + v * 3)
        return V(
            (r * sin(a), -r * cos(a) + 0.121 * v**3, 1.138 + 0.331 * v + 0.007 * t)
        )

    cloth(lapel, 18, 24, front, lambda t, v: px(336 + 13 * t, 144 + 35 * v))
    for k in (0, 1):
        tube(lambda t: lapel(k, t), 0.0057, linen, 21)


def cowl(t, v):
    a = pi + (t - 0.5) * 5.601
    r = 0.134 + 0.105 * sin(pi * v) + 0.019 * sin(19 * v + 7 * a)
    return V(
        (
            r * sin(a),
            -r * cos(a) + 0.099 * v,
            1.542
            - 0.247 * v
            + 0.079 * v * sin(a / 2) ** 2
            + 0.021 * sin(a * 4 + 2 * v),
        )
    )


cloth(cowl, 77, 27, back, lambda t, v: px(281 + 53 * t, 118 + 43 * v))
for k in (0, 1):
    tube(lambda t: cowl(t, k), 0.011, linen, 66)
b.grid(
    "Hood lining", lambda t, v: cowl(t, 1).lerp(V((0, 0.093, 1.444)), v), 77, 4, worn
)
for i in range(4):
    b.bone = "Spine" if i == 0 else "Hem.1"
    p = V((0.011 + 0.029 * i, -0.207 - 0.017 * i, 1.343 - 0.208 * i))
    q = V((p.x + 0.133, p.y + 0.015, p.z + 0.019))
    for j in (-1, 1):
        tube(lambda t: p.lerp(q, t) + Z * 0.009 * j, 0.0082, worn, 8)
    loop(q, X * 0.018, Z * 0.022, 0.0051, brass, 15)
    tube(lambda t: q + Z * 0.067 * (t - 0.5) - Y * 0.007, 0.0084, wood, 9)
    tube(lambda t: p.lerp(V((0.019, -0.126, p.z)), t), 0.018, knot, 8)
b.bone = "Keys"
for j in range(3):
    p = V((-0.108, -0.203, 1.098))
    q = p + V((-0.089 - 0.024 * j, -0.112, -0.19 - 0.047 * j))
    tube(lambda t: p.lerp(q, t), 0.0113, knot, 18)
    loop(q, X * 0.028, Z * 0.034, 0.0071, iron if j == 1 else brass, 16)
    tube(lambda t: q - Z * (0.031 + 0.071 * t), 0.0087, iron, 9)
    tube(lambda t: q - Z * 0.093 - X * 0.023 * t, 0.0066, iron, 6)
b.bone = "Spine"


# Slip a dark linen collar into the neck of the reclaimed sail.
def throat(t, v):
    a = tau * t
    r = 0.129 - 0.039 * v + 0.007 * cos(17 * v + 4 * a)
    return V(
        (
            r * sin(a),
            -0.011 - (r + 0.044 - 0.023 * v) * cos(a),
            1.447 + 0.134 * v - 0.041 * cos(a) + 0.013 * sin(3 * a + 6 * v),
        )
    )


cloth(throat, 52, 14, front, lambda t, v: px(272 + 4 * sin(t * tau), 138 - 23 * v))
b.grid("Turn under", lambda t, v: throat(t, 1).lerp(V((0, 0, 1.529)), v), 52, 3, knot)
for j in (0, 1):
    tube(lambda t: throat(t, 0.073 + 0.885 * j), 0.0041, knot, 41)
for side in (-1, 1):

    def tuck(t, v):
        p = V((0.126 * side, 0.021, 1.558))
        h = V((0.146 * side, -0.146, 1.521))
        q = V((0.081 * side, -0.176, 1.427))
        return arc(p, h, q, v) + V(
            (side * 0.039 * (t - 0.5), 0.018 * sin(pi * t), 0.041 * (t - 0.5))
        )

    cloth(tuck, 9, 18, front, lambda t, v: px(354 + 13 * t, 104 + 31 * v))
    tube(lambda t: tuck(1, t), 0.0057, linen, 22)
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
        lambda t, v: px(354 + 12 * sin(t * tau), 129 + 26 * v),
    )
    b.bone = "Arm" + s
    axis = (e - a).normalized()
    across = axis.cross(Y).normalized()
    depth = axis.cross(across)

    def sleeve(t, v):
        u = t * tau
        r = (
            0.084
            + 0.019 * sin(pi * v)
            + 0.008 * sin(7 * u + v * 3)
            + 0.009 * cos(22 * v + 2 * sin(4 * u))
        )
        return a.lerp(e, -0.077 + 0.912 * v) + r * (across * sin(u) + depth * cos(u))

    cloth(
        sleeve,
        37,
        17,
        front,
        lambda t, v: px(348 + 15 * sin(t * tau + 2 * v), 162 + 41 * v),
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
    tube(lambda t: a.lerp(e, t), 0.056, knot, 14)
    b.bone = "Forearm" + s
    axis = (w - e).normalized()
    across = axis.cross(Y).normalized()
    depth = axis.cross(across)

    def forearm(t, v):
        u = t * tau
        r = 0.069 + 0.018 * v + 0.016 * sin(pi * v) + 0.0035 * sin(4 * u + v)
        return e.lerp(w, v) + r * (across * sin(u) + depth * cos(u))

    sphere(e, (0.052, 0.051, 0.053), knot, 14)
    cloth(
        forearm, 31, 21, front, lambda t, v: px(356 + 17 * sin(tau * t), 215 + 39 * v)
    )
    for j in (0, 1):
        tube(
            lambda t: forearm(t, 0.791 + 0.113 * j + 0.036 * cos(t * tau + j)),
            0.009,
            linen if j else hemp,
            36,
        )
    cloth(
        lambda t, v: forearm(t, 1).lerp(w, v),
        31,
        5,
        front,
        lambda t, v: px(362 + 8 * sin(t * tau), 261 + 8 * v),
    )
    loop(w, across * 0.042, depth * 0.043, 0.013, knot, 27)
    b.bone = "Hand" + s
    rows = digits[side]
    sphere(w, (0.032, 0.031, 0.033), glove, 17)
    if side < 0:
        sphere(grip - X * 0.021 + Y * 0.026, (0.036, 0.041, 0.049), glove, 18)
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
            palm, 33, 12, front, lambda t, v: px(334 + 7 * sin(t * tau), 307 + 18 * v)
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
            (0.014 if side < 0 else 0.017) if j else 0.022,
            glove,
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
            sphere(
                finger(0.927) + X * radius * 0.756 + Z * 0.004,
                (0.006, 0.004, 0.006),
                pale,
                9,
            )
# Flemished rope through the palm with a separate coil over the wrist.
lay = material("Hemp lay", (0.183, 0.109, 0.057))
straw = material("Buff fibre", (0.311, 0.191, 0.096))


def rope(fn, r, n, k):
    tube(fn, r * 0.788, lay, n)
    for j in range(3):

        def strand(t):
            a = tau * (k * t + j / 3)
            return fn(t) + r * 0.613 * (X * sin(a) + Y * cos(a))

        tube(strand, r * 0.438, straw if j == 1 else hemp if j else knot, n)


b.bone = "Implement"
rope(lambda t: grip + Z * (0.136 * t - 0.061), 0.018, 43, 4)
loop(grip + Z * 0.074, X * 0.023, Y * 0.016, 0.0082, knot, 15)
b.bone = "Coil"
for i in range(3):

    def loose(t):
        return grip + V(
            (
                -0.071 + 0.073 * cos(t * tau) - 0.028 * sin(pi * t),
                -0.023 * i * sin(t * pi) - 0.045 * sin(t * tau),
                -0.381 * sin(t * pi) ** 2 - 0.071 * i * sin(t * pi),
            )
        )

    rope(loose, 0.0097, 86, 19)
b.bone = "Line.0"
for j in range(2):
    rope(lambda t: grip + span * t - X * j * 0.031 * sin(pi * t), 0.0094, 117, 17)
# A dark green glass float inside a crisscross bag. The two families
# of knots meet where the counterwound spirals cross.
b.bone = "Float"
sea = material("Bottle green", (0.045, 0.121, 0.116))
sea.metallic = 0.543
sea.roughness = 0.199
foam = material("Surf reflection", (0.306, 0.416, 0.411))
sphere(buoy, (0.132, 0.138, 0.136), sea, 42)


def net(a, v, r=0.142):
    phi = 0.228 + 2.68 * v
    return buoy + V((r * sin(phi) * sin(a), -r * sin(phi) * cos(a), r * cos(phi)))


for j in range(8):
    for side in (-1, 1):

        def diamond(t):
            return net(tau * j / 8 + side * t * 1.9635, t)

        tube(diamond, 0.0061, lay, 27)
        tube(
            lambda t: diamond(t) + 0.005 * V((sin(36 * t), cos(36 * t), sin(29 * t))),
            0.00166,
            straw,
            38,
        )
    for k in range(1, 5):
        p = net((j + 0.5 * k) * tau / 8, k / 5)
        sphere(p, (0.009,) * 3, hemp, 8)
for i in (0, 1):
    loop(buoy + Z * (0.137 - 0.274 * i), X * 0.032, Y * 0.032, 0.0097, lay, 26)
for n in (0, 1):
    tube(
        lambda t: net(0.32 + 0.914 * t, 0.186 + 0.006 * sin(t * 6) + 0.026 * n, 0.139),
        lambda t: 0.0041 * sin(pi * t),
        foam,
        16,
    )
# Loose strands hanging from the bottom knot.
b.bone = "Net"
for i in range(8):

    def string(t):
        a = i * tau / 8 + 0.433 * sin(9 * t + i)
        r = 0.029 + 0.063 * t + 0.007 * sin(26 * t + i)
        return buoy + V(
            (
                r * sin(a) - 0.111 * t,
                r * cos(a) - 0.046 * t,
                -0.132 - t * (0.307 + 0.056 * sin(i)),
            )
        )

    tube(string, 0.0039, hemp, 26)
    p = string(1)
    sphere(p, (0.0076,) * 3, knot, 8)
    if i == 0:
        continue
    for t0 in (0.283, 0.598):
        p = string(t0)
        tube(
            lambda t: p + V((0.056 * t, 0.011 * t, -0.048 * sin(pi * t))),
            0.0027,
            lay,
            8,
        )
finish(body, rig, None)
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
    if name == "Hem.1":
        f = ease((1.124 - z) / 0.542)
        left = ease((0.181 - x) / 0.362)
        bind(v, {"Hem.1": f * (1 - left), "Hem.-1": f * left, "Root": 1 - f})
    elif name == "Line.0":
        d = (v.co - grip).dot(span) / span.length_squared * 3 - 0.5
        i = max(0, min(1, int(d)))
        f = ease(d - i)
        bind(v, {f"Line.{i}": 1 - f, f"Line.{i+1}": f})
    elif name == "Spine" and z > 1.545 and x * x + y * y < 0.007:
        f = ease((z - 1.545) / 0.087)
        bind(v, {"Head": f, "Spine": 1 - f})
    elif name == "Spine" and z < 1.337:
        f = ease((z - 1.131) / 0.181)
        bind(v, {"Root": 1 - f, "Spine": f})
counts = dict(Idle=128, Move=44, Attack=78, Hit=22, Victory=91, Yield=69)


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
    tide = sin(p) * (name == "Idle")
    watch = beat("Idle", 0.021, 0.331, 0.413, 0.614)
    weigh = beat("Idle", 0.384, 0.653, 0.774, 0.951)
    draw = beat("Attack", 0.011, 0.184, 0.257, 0.398)
    fall = beat("Attack", 0.197, 0.319, 0.349, 0.478)
    send = beat("Attack", 0.288, 0.459, 0.502, 0.727)
    curl = beat("Attack", 0.516, 0.659, 0.711, 0.867)
    gather = beat("Attack", 0.673, 0.817, 0.859, 0.993)
    pain = beat("Hit", 0.011, 0.164, 0.229, 0.564)
    sway = beat("Hit", 0.16, 0.437, 0.568, 0.969)
    rescue = beat("Victory", 0.021, 0.338, 0.471, 0.739)
    cheer = beat("Victory", 0.306, 0.542, 0.638, 0.836)
    relief = beat("Victory", 0.604, 0.931)
    reef = beat("Yield", 0.01, 0.321)
    kneel = beat("Yield", 0.226, 0.923)
    shift = V(
        (
            -0.051 * pace
            - 0.024 * watch
            + 0.034 * weigh
            - 0.061 * draw
            + 0.023 * fall
            + 0.064 * send
            + 0.034 * curl
            - 0.077 * gather
            + 0.078 * pain
            - 0.036 * sway
            - 0.046 * rescue
            + 0.063 * cheer
            - 0.024 * relief
            + 0.062 * reef
            - 0.118 * kneel,
            0.013 * tide
            + 0.016 * watch
            - 0.029 * weigh
            + 0.054 * draw
            - 0.076 * fall
            - 0.199 * send
            - 0.086 * curl
            + 0.043 * gather
            + 0.094 * pain
            - 0.057 * sway
            - 0.018 * rescue
            + 0.044 * cheer
            - 0.033 * relief
            + 0.013 * reef
            - 0.126 * kneel,
            -0.033 * pace**2
            + 0.009 * tide
            - 0.012 * watch
            - 0.028 * weigh
            - 0.073 * draw
            - 0.114 * fall
            - 0.069 * send
            - 0.081 * curl
            - 0.043 * gather
            - 0.063 * pain
            - 0.11 * sway
            - 0.017 * rescue
            + 0.008 * cheer
            - 0.031 * relief
            - 0.054 * reef
            - 0.191 * kneel,
        )
    )
    yaw = (
        0.123 * pace
        + 0.247 * watch
        - 0.174 * weigh
        - 0.449 * draw
        - 0.161 * fall
        + 0.394 * send
        + 0.226 * curl
        - 0.29 * gather
        + 0.438 * pain
        - 0.192 * sway
        - 0.369 * rescue
        + 0.276 * cheer
        - 0.141 * relief
        + 0.276 * reef
        - 0.263 * kneel
    )
    pitch = (
        0.069 * pace**2
        + 0.013 * tide
        - 0.049 * watch
        + 0.087 * weigh
        - 0.094 * draw
        + 0.212 * fall
        + 0.198 * send
        + 0.136 * curl
        - 0.026 * gather
        - 0.24 * pain
        + 0.303 * sway
        - 0.102 * rescue
        - 0.131 * cheer
        + 0.138 * relief
        + 0.091 * reef
        + 0.255 * kneel
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, pitch)
        @ Q(
            Y,
            -0.043 * pace
            + 0.056 * watch
            - 0.077 * weigh
            - 0.147 * draw
            + 0.073 * fall
            + 0.097 * send
            - 0.163 * curl
            - 0.077 * gather
            - 0.198 * pain
            + 0.104 * sway
            - 0.143 * rescue
            + 0.133 * cheer
            + 0.082 * relief
            + 0.134 * reef
            - 0.149 * kneel,
        )
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    head = (
        Q(
            Z,
            -0.759 * yaw
            + 0.302 * watch
            - 0.521 * weigh
            - 0.227 * draw
            - 0.391 * fall
            - 0.477 * send
            - 0.182 * curl
            - 0.476 * gather
            + 0.316 * pain
            - 0.291 * sway
            - 0.237 * rescue
            + 0.173 * cheer
            - 0.276 * relief
            - 0.326 * reef
            - 0.463 * kneel,
        )
        @ Q(
            X,
            0.033 * pace
            - 0.023 * tide
            - 0.093 * watch
            + 0.371 * weigh
            + 0.112 * draw
            + 0.196 * fall
            - 0.159 * send
            + 0.091 * curl
            + 0.224 * gather
            - 0.169 * pain
            + 0.153 * sway
            - 0.226 * rescue
            + 0.087 * cheer
            + 0.179 * relief
            + 0.217 * reef
            + 0.194 * kneel,
        )
        @ Q(
            Y,
            0.083 * watch
            - 0.161 * weigh
            + 0.097 * draw
            - 0.118 * fall
            - 0.119 * send
            + 0.092 * curl
            - 0.104 * gather
            - 0.211 * pain
            + 0.123 * sway
            + 0.076 * rescue
            - 0.153 * cheer
            + 0.174 * reef,
        )
    )
    key("Head", head)
    key(
        "Knot",
        Q(
            X,
            0.096 * abs(pace)
            + 0.073 * tide
            + 0.127 * watch
            + 0.103 * draw
            + 0.193 * fall
            + 0.178 * send
            + 0.094 * curl
            + 0.198 * pain
            + 0.096 * rescue
            + 0.113 * cheer
            + 0.163 * kneel,
        )
        @ Q(
            Y,
            -0.157 * pace
            + 0.097 * watch
            - 0.093 * weigh
            + 0.137 * draw
            - 0.191 * send
            + 0.183 * curl
            - 0.173 * pain
            + 0.13 * rescue
            - 0.169 * cheer
            + 0.139 * reef,
        ),
    )
    key(
        "Keys",
        Q(
            X,
            -0.213 * abs(pace)
            - 0.039 * tide
            - 0.117 * weigh
            - 0.127 * draw
            - 0.236 * fall
            - 0.139 * send
            - 0.241 * curl
            - 0.103 * gather
            - 0.197 * pain
            - 0.186 * sway
            - 0.097 * rescue
            - 0.17 * cheer
            - 0.217 * kneel,
        )
        @ Q(
            Y,
            0.186 * pace
            + 0.16 * draw
            - 0.069 * fall
            - 0.208 * send
            + 0.184 * curl
            - 0.148 * gather
            + 0.207 * pain
            - 0.169 * sway
            + 0.166 * rescue
            - 0.197 * cheer
            + 0.19 * reef,
        ),
    )
    for side in (-1, 1):
        s = "." + str(side)
        a, k, h = legs[s]
        step = beat("Attack", 0.164, 0.392, 0.599, 0.837) if side < 0 else 0
        target = (
            h
            + Y * (0.137 * side * walk * cos(p) - 0.312 * step)
            + Z * (0.087 * max(0, side * pace) ** 2 + 0.414 * step * (1 - step))
        )
        upper, lower, ext = solve(a, k, h, target - a - shift)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted())
        key(
            "Hem" + s,
            Q(
                X,
                0.163 * side * cos(p) * walk
                - 0.263 * step
                - 0.114 * draw
                - 0.073 * fall
                + 0.087 * send
                + 0.119 * curl
                - 0.091 * pain
                - 0.119 * sway
                - 0.071 * rescue
                + 0.069 * cheer
                - 0.193 * kneel,
            )
            @ Q(
                Y,
                -side
                * (
                    0.041 * abs(pace)
                    + 0.038 * draw
                    + 0.061 * fall
                    + 0.097 * send
                    + 0.063 * curl
                    + 0.091 * sway
                    + 0.143 * kneel
                ),
            ),
            Z
            * (
                0.029 * draw
                + 0.082 * fall
                + 0.036 * send
                + 0.042 * curl
                + 0.059 * sway
                + 0.158 * kneel
            ),
        )
    # The free arm provides counterweight. Keep the bight in her
    # closed hand and lead the float from the shoulder.
    for side in (1, -1):
        s = "." + str(side)
        a, e, w, c = arms[side]
        if side > 0:
            counter = Q(
                Y,
                -0.062 * abs(pace)
                - 0.093 * watch
                - 0.129 * weigh
                - 0.317 * draw
                - 0.123 * fall
                - 0.451 * send
                - 0.266 * curl
                - 0.183 * gather
                - 0.312 * pain
                - 0.237 * sway
                - 0.229 * rescue
                - 0.369 * cheer
                - 0.094 * relief
                - 0.164 * reef
                - 0.217 * kneel,
            ) @ Q(
                X,
                0.329 * cos(p) * walk
                - 0.054 * tide
                - 0.193 * watch
                + 0.183 * weigh
                - 0.318 * draw
                + 0.137 * fall
                + 0.527 * send
                + 0.137 * curl
                - 0.232 * gather
                + 0.447 * pain
                - 0.457 * sway
                - 0.138 * rescue
                - 0.594 * cheer
                + 0.234 * relief
                + 0.193 * reef
                - 0.427 * kneel,
            )
            d = counter @ (w - a)
            orient = counter @ Q(
                Z, 0.197 * send - 0.268 * draw + 0.257 * sway - 0.336 * cheer
            )
        else:
            orient = Q(
                Y,
                0.051 * pace
                - 0.163 * weigh
                + 0.213 * draw
                - 0.111 * fall
                - 0.193 * send
                + 0.087 * curl
                - 0.14 * gather
                + 0.237 * pain
                + 0.061 * sway
                - 0.241 * rescue
                + 0.132 * cheer
                + 0.217 * kneel,
            ) @ Q(
                X,
                0.107 * pace
                - 0.032 * watch
                + 0.046 * weigh
                + 0.196 * draw
                + 0.238 * fall
                - 0.236 * send
                + 0.191 * curl
                + 0.149 * gather
                - 0.224 * pain
                + 0.16 * sway
                - 0.274 * rescue
                - 0.451 * cheer
                + 0.086 * reef
                + 0.29 * kneel,
            )
            target = grip + V(
                (
                    -0.057 * abs(pace)
                    + 0.038 * watch
                    - 0.118 * weigh
                    - 0.251 * draw
                    - 0.232 * fall
                    - 0.129 * curl
                    + 0.054 * gather
                    + 0.074 * pain
                    - 0.059 * sway
                    - 0.136 * rescue
                    + 0.029 * cheer
                    - 0.083 * relief
                    + 0.021 * reef
                    - 0.173 * kneel,
                    0.028 * pace
                    + 0.019 * watch
                    - 0.055 * weigh
                    + 0.21 * draw
                    + 0.026 * fall
                    - 0.144 * curl
                    + 0.022 * gather
                    - 0.087 * pain
                    + 0.021 * sway
                    - 0.116 * rescue
                    - 0.12 * cheer
                    + 0.017 * relief
                    + 0.026 * reef
                    - 0.106 * kneel,
                    0.027 * pace
                    + 0.019 * tide
                    + 0.031 * watch
                    + 0.139 * weigh
                    - 0.176 * draw
                    - 0.173 * fall
                    + 0.137 * curl
                    - 0.041 * gather
                    + 0.092 * pain
                    + 0.113 * sway
                    + 0.286 * rescue
                    + 0.172 * cheer
                    + 0.101 * relief
                    + 0.061 * reef
                    - 0.061 * kneel,
                )
            )
            target = target.lerp(
                hip + spine.inverted() @ (V((-0.116, -0.819, 1.241)) - hip - shift),
                send,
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
                    (
                        0.054 * pace
                        + 0.171 * draw
                        - 0.107 * send
                        + 0.114 * curl
                        + 0.218 * pain
                        - 0.134 * cheer
                        + 0.091 * kneel
                    )
                    * (0.084 if side < 0 else 0.844 + j * 0.041),
                ),
            )
    key("Implement")
    hand = spine @ orient
    current = hip + shift + spine @ (a + d + orient @ (grip - w) - hip)
    qcoil = Q(
        X,
        -0.113 * pace
        - 0.084 * watch
        - 0.138 * weigh
        + 0.18 * draw
        + 0.164 * fall
        - 0.439 * send
        - 0.147 * curl
        - 0.243 * pain
        - 0.113 * rescue
        - 0.191 * kneel,
    ) @ Q(
        Y,
        0.103 * pace
        - 0.161 * weigh
        + 0.216 * draw
        - 0.253 * send
        + 0.136 * curl
        - 0.104 * cheer
        + 0.143 * kneel,
    )
    key("Coil", hand.inverted() @ qcoil)
    previous = hand
    for i in range(3):
        lag = i * 0.031
        back = beat("Attack", 0.018 + lag, 0.213 + lag, 0.271 + lag, 0.418 + lag)
        cast = beat("Attack", 0.268 + lag, 0.493 + lag * 0.109, 0.501, 0.781 + lag)
        tail = beat("Attack", 0.551 + lag, 0.727 + lag, 0.759 + lag, 0.923 + lag)
        depth = beat("Attack", 0.386, 0.5, 0.5, 0.649)
        q = Q(
            X,
            0.163 * pace
            - 0.039 * tide
            + 0.052 * watch
            - 0.117 * weigh
            + 0.494 * back
            - 0.194 * tail
            - 0.221 * pain
            - 0.137 * sway
            - 0.149 * rescue
            - 0.221 * cheer
            - 0.077 * relief
            - 0.14 * reef
            - 0.198 * kneel,
        ) @ Q(
            Y,
            -0.068 * pace
            + 0.073 * watch
            + 0.086 * weigh
            + 0.413 * back
            + 0.271 * tail
            + 0.112 * pain
            - 0.102 * sway
            + 0.127 * rescue
            - 0.081 * cheer
            + 0.147 * kneel,
        )
        direction = (
            (q @ span)
            .normalized()
            .lerp(
                V((0.151, -0.899 - 0.056 * depth, -0.479 + 0.222 * depth)).normalized(),
                cast,
            )
            .normalized()
        )
        q = span.normalized().rotation_difference(direction)
        key(f"Line.{i}", previous.inverted() @ q)
        previous = q
        current += q @ span / 3
    # Lag the heavy glass and keep the net trailing above the ground.
    rush = beat("Attack", 0.318, 0.476, 0.537, 0.797)
    turn = beat("Attack", 0.614, 0.802, 0.843, 0.987)
    q = Q(
        X,
        -0.121 * pace
        - 0.044 * tide
        + 0.117 * watch
        - 0.171 * weigh
        + 0.299 * draw
        + 0.257 * rush
        + 0.152 * turn
        - 0.24 * pain
        + 0.141 * sway
        - 0.214 * rescue
        + 0.116 * cheer
        - 0.192 * kneel,
    ) @ Q(
        Y,
        0.041 * pace
        + 0.211 * draw
        + 0.107 * rush
        - 0.182 * turn
        - 0.197 * pain
        + 0.114 * sway
        + 0.115 * cheer
        - 0.071 * kneel,
    )
    key("Float", previous.inverted() @ q)
    avoid = ease((0.601 - current.z) / 0.264)
    netq = Q(
        X,
        0.146 * pace
        - 0.083 * watch
        + 0.163 * weigh
        + 0.512 * draw
        + 0.93 * rush
        - 0.221 * turn
        + 0.253 * pain
        - 0.089 * sway
        - 0.184 * rescue
        + 0.247 * cheer
        + 0.084 * kneel
        + 1.441 * avoid,
    ) @ Q(
        Y,
        0.053 * pace
        + 0.146 * draw
        - 0.187 * rush
        + 0.179 * turn
        + 0.137 * cheer
        + 0.101 * kneel,
    )
    key("Net", q.inverted() @ netq)


bake(rig, tuple(counts.values()), pose)
