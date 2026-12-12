"""Sae Dune, shingle listener. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
import bmesh
from pathlib import Path
from math import sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/sae_dune"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Sae Dune" and len(body.data.vertices) == 34694
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj != body:
        bpy.data.objects.remove(obj, do_unlink=True)


def ease(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)


hip = V((0, 0.006, 1.02))
face = V((0.005, -0.021, 1.699))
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
# Measure the earpiece against the turned cheek. Lay the four
# fingers in succession around the taper of the listening horn.
ear = V((0.084, 0.016, 1.675))
bell = V((0.418, -0.163, 1.687))
ray = (bell - ear).normalized()
radial = Z.cross(ray).normalized()
normal = ray.cross(radial)
grip = ear + ray * 0.116


def wrap(x, a, r):
    return grip + ray * x + r * (radial * cos(a) + normal * sin(a))


for side in (-1, 1):
    s = "." + str(side)
    a = V((0.184 * side, 0.008, 1.474 + 0.012 * side))
    if side > 0:
        e = V((0.294, -0.221, 1.352))
        w = grip + V((0.017, 0.007, -0.091))
        rows = [
            [
                wrap(x, a, r)
                for x, a, r in [
                    (-0.024, -1.03, 0.04),
                    (-0.031, -0.55, 0.033),
                    (-0.038, 0.049, 0.029),
                    (-0.042, 0.75, 0.026),
                ]
            ]
        ]
        for i in range(4):
            rows.append(
                [
                    wrap(0.022 * (i - 1.5) + 0.004 * sin(j + i), a - 0.164 * i, r)
                    for j, (a, r) in enumerate(
                        [(2.99, 0.034), (2.104, 0.031), (1.267, 0.027), (0.619, 0.024)]
                    )
                ]
            )
    else:
        e = V((-0.274, -0.007, 1.183))
        w = V((-0.311, -0.163, 0.943))
        rows = [
            [
                w + V(p)
                for p in [
                    (0.025, -0.013, -0.042),
                    (0.046, -0.015, -0.06),
                    (0.058, -0.005, -0.084),
                    (0.058, 0.006, -0.108),
                ]
            ]
        ]
        for i in range(4):
            rows.append(
                [
                    w
                    + V(
                        (
                            (1.5 - i) * 0.022 + 0.007 * j,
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
joint("Implement", grip, bell, "Hand.1")
lamp = V((0.157, -0.192, 1.102))
joint("Lantern", lamp, lamp - Z * 0.36, "Root")
joint("Satchel", V((-0.122, -0.183, 1.127)), V((-0.122, -0.246, 0.939)), "Root")
for i in range(5):
    point = V((0.14 * (i - 2), 0.197, 1.388))
    joint(f"Mantle.{i}", point, point - Z * 0.722, "Spine")
for i in range(23):
    joint(f"Shingle.{i}", hip, hip + Z * 0.039, "Root")
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(966)
front = paint("Shingle", folder / "march-concepts/sae_dune.webp")
back = paint("Mantle", folder / "march-back-paintings/sae_dune-rear.webp")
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
    d = (v - mid) * 2.357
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
        "sae_dune",
        rig,
        b,
        front,
        face,
        0.412,
        -0.176,
        1,
        False,
        0.579,
        0.00431,
        landmarks=coords,
    )
for name, rgb, rough in [
    ("Warm sclera", (0.306, 0.204, 0.158), 0.72),
    ("Hazel", (0.046, 0.024, 0.013), 0.47),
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
    lower = ease((627 * v - 64) / 4.5)
    middle = ease((627 * u - 307) / 12)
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
x = 306 - 5 * np.sin(a) * np.cos(r * pi / 2) + 4 * np.sin(5 * v + a) * np.sin(v * pi)
z = 52 - 3 * np.cos(a) * np.cos(r * pi / 2) + 2 * np.sin(10 * a + 7 * v) * (1 - r)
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
    d = 0.412 * f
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


cloth(neck, 60, 31, front, lambda t, v: px(296 + 6 * cos(t * tau + v), 88 - 16 * v))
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
        (0.1 + r) * sin(a) * sin(p),
        (0.112 + r) * cos(a) * sin(p) - 0.014,
        0.011 + (0.116 + r) * cos(p),
    )


b.grid("Hair", lambda t, v: cap(t * tau, v), 43, 17, curls[0])
bun = loc(-0.047, -0.138, -0.022)
sphere(bun, (0.072, 0.058, 0.066), curls[0], 18)
for side in (-1, 1):
    for i in range(31):
        u = i / 30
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
            lambda t: swept(t) + right * 0.005 * sin(21 * t + i * 0.936),
            0.0114,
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
for i in range(39):
    a = tau * i / 39
    d = right * cos(a) + up * sin(a)
    tangent = up * cos(a) - right * sin(a)

    def curl(t):
        return (
            bun
            + d * (0.014 + 0.061 * sin(pi * t) + 0.011 * cos(12 * t + 3 * a))
            + 0.03 * tangent * sin(9 * t + 3 * a)
            - forward * 0.076 * cos(pi * t)
        )

    tube(curl, 0.0114, curls[i % 3], 23)
    if i % 2:
        lock(
            lambda t: curl(t)
            + d * (0.017 + 0.018 * sin(t * pi))
            + 0.014 * tangent * sin(10 * t + i)
            - Z * t * 0.023,
            0.0032,
            i % 4,
            28,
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
# Small overlapping flyaways break the sharp edge at the hairline.
for side in (-1, 1):
    for j in range(16):
        p = loc(0.063 * side, 0.071, 0.061 - 0.028 * j / 16)
        m = loc(0.088 * side, 0.059, 0.042 - 0.023 * j / 16)
        q = loc(0.092 * side, 0.023, 0.029 - 0.048 * j / 16)
        lock(
            lambda t: arc(p, m, q, t) + Z * 0.004 * sin(17 * t + j * 0.74),
            0.0041,
            1 + j % 3,
            25,
        )
for i in range(20):
    p = cap(-0.36 - 0.034 * i, 0.921)
    r = loc(-0.067, -0.063, 0.089 - 0.013 * cos(i))
    lock(
        lambda t: arc(p, loc(-0.098, 0.032, 0.136), r, t)
        + X * 0.006 * sin(9 * t + i * 0.5),
        0.0041,
        i % 4,
        17,
    )
for j in range(15):
    p = bun + Z * (0.061 - 0.008 * j)
    tube(
        lambda t: p
        + V(
            (
                -0.153 * t,
                0.079 * t + 0.022 * sin(13 * t + j * 0.65),
                0.022 * cos(14 * t + j * 0.442) - 0.031 * t,
            )
        ),
        lambda t: 0.0037 * (1 - t),
        curls[j % 4],
        36,
    )
for i in (0, 1):
    loop(
        bun + forward * (0.043 + 0.012 * i),
        right * 0.075,
        up * 0.077,
        0.0032,
        brass,
        32,
    )
for i in range(14):
    p = cap(1.101 + i * 0.022, 0.887)
    q = loc(0.092, 0.071, 0.019)
    r = loc(0.087, 0.032, -0.056 + 0.021 * cos(i * 0.611))
    lock(
        lambda t: arc(p, q, r, t)
        + V((0.004 * sin(19 * t + i * 0.37), 0.007 * cos(14 * t + i * 0.54), 0)),
        0.0047,
        i % 4,
        22,
    )
for j in range(14):
    p = cap(0.546 + 0.026 * j, 0.921)
    q = loc(0.102, 0.045, 0.106 - 0.046 * j / 14)
    r = loc(0.043, -0.122, 0.037)
    lock(
        lambda t: arc(p, q, r, t) + Z * 0.013 * sin(10 * t + 0.223 * j),
        0.0064,
        j % 4,
        26,
    )
# Short wisps bridge the part where wind has lifted the hair.
for i in range(39):
    a = 0.039 * i - 0.577
    p = cap(a, 1.011, 0.003) - Z * 0.008
    q = cap(a + 0.314, 0.816, 0.021)
    r = cap(a + 0.711, 0.699, 0.012)
    lock(
        lambda t: arc(p, q, r, t) + Y * 0.003 * cos(11 * t + i * 0.983),
        0.0045,
        i % 4,
        18,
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
            (319 if side > 0 else 225) + 9 * sin(t * tau),
            (577 if side > 0 else 594) - 26 * v,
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
        lambda t, v: px((263 if side > 0 else 379) + 8 * sin(t * tau), (571 - 51 * v)),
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
        298 + 7 * sin(6 * tau * t + v * 2) + 3 * sin(t * tau * 13 + v * 4), 181 - 41 * v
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


cloth(band, 44, 11, front, lambda t, v: px(284 + 6 * sin(11 * t + v), 116 - 13 * v))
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

    cloth(cowl, 48, 8, front, lambda t, v: px(270 + 6 * sin(t * tau), 115 - 8 * v))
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
        length = 0.745 + 0.066 * sin(3 * a) + 0.014 * cos(19 * t) + 0.023 * sin(11 * a)
        return hem(
            a, v, length, 0.013 * cos(3 * t + i + 3 * v) + 0.01 * cos(11 * t - v)
        )

    cloth(panel, 17, 18, back, lambda t, v: px(331 + 28 * t, 356 + 96 * v))
    tube(lambda t: panel(0, t), 0.0032, knot, 16)
    for j in range(8):
        tube(
            lambda t: panel(j / 8, 1) + V((0.007 * sin(t * 4), 0.009 * t, -0.024 * t)),
            0.00168,
            hemp,
            5,
        )
for side in (-1, 1):

    def tail(t, v):
        a = side * (0.158 + 0.942 * t + 0.161 * v)
        return hem(
            a,
            v,
            0.382 + 0.211 * t + 0.019 * cos(19 * t),
            0.049 + 0.018 * sin(13 * t + v * 5),
        )

    cloth(tail, 28, 16, front, lambda t, v: px(224 + 13 * t, 328 + 55 * v))
    for j in range(19):
        tube(
            lambda t: tail(j / 19, 1) - Z * (0.041 * t * sin(9 * j) ** 2),
            0.00154,
            hemp,
            5,
        )


def sash(t, v):
    a = -0.439 + 0.508 * t - 0.142 * v + 0.122 * sin(4 * v)
    return hem(
        a,
        v,
        0.554 - 0.157 * t + 0.017 * sin(t * 35),
        0.076 + 0.016 * cos(17 * t + 4 * v),
    )


cloth(sash, 32, 20, front, lambda t, v: px(289 + 16 * t, 301 + 44 * v))
for j in range(34):
    tube(
        lambda t: sash(j / 34, 1) - Z * t * (0.029 + 0.028 * sin(3 * j) ** 2),
        0.0021,
        hemp,
        6,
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


cloth(belt, 56, 9, front, lambda t, v: px(304 + 9 * sin(t * tau), 205 + 7 * v))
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
            -0.124 + 0.121 * sin(a),
            -0.207 - r * cos(a) - 0.047 * v,
            1.12 - 0.174 * v + 0.009 * cos(4 * a + v) + 0.028 * sin(a),
        )
    )


cloth(bag, 34, 14, front, lambda t, v: px(267 + 17 * sin(t * tau), 242 + 22 * v))
for end in (0, 1):
    b.grid(
        "Pouch lining",
        lambda t, v: bag(t, end).lerp(V((-0.116, -0.247, 1.127 - 0.183 * end)), v),
        34,
        3,
        knot,
    )


def flap(t, v):
    return bag((t - 0.5) * 0.487, v * (0.412 + 0.254 * sin(t * pi))) - Y * 0.014


cloth(flap, 23, 8, front, lambda t, v: px(254 + 26 * t, 233 + 13 * v))
tube(lambda t: flap(t, 1), 0.0041, strap, 25)
sphere(flap(0.59, 0.786) - Y * 0.008, (0.013, 0.009, 0.013), brass, 12)
for j in range(23):
    tube(lambda t: flap((j + 0.574 * t) / 23, 0.929) - Y * 0.002, 0.00139, hemp, 5)
for k in (0, 1):
    tube(lambda t: bag((k - 0.5) * 0.492, t), 0.0051, knot, 19)
    tube(
        lambda t: flap(0.088 + 0.824 * k, 0).lerp(belt(-0.202 + 0.173 * k, 0.342), t),
        0.0124,
        worn,
        9,
    )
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
        lambda t, v: px(366 + 8 * sin(t * tau), 129 + 26 * v),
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
        lambda t, v: px(367 + 8 * sin(t * tau + 2 * v), 124 + 17 * v),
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
        r = 0.049 - 0.019 * v + 0.011 * sin(pi * v) + 0.0035 * sin(4 * u + v)
        return e.lerp(w, v) + r * (across * sin(u) + depth * cos(u))

    sphere(e, (0.052, 0.051, 0.053), knot, 14)
    cloth(forearm, 31, 21, front, lambda t, v: px(359 + 5 * sin(tau * t), 92 + 27 * v))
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
    if side > 0:
        sphere(grip - Z * 0.043, (0.046, 0.034, 0.044), flesh, 19)
        sphere(grip - Z * 0.034 - radial * 0.013, (0.043, 0.018, 0.038), flesh, 15)
        for j in range(1, 5):
            tube(
                lambda t: w.lerp(rows[j][0], t) - radial * 0.007 * sin(pi * t),
                0.0106,
                flesh,
                13,
            )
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
            palm, 33, 12, front, lambda t, v: px(247 + 6 * sin(t * tau), 290 + 13 * v)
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
        if j and side < 0:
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
        if j and side > 0:
            sphere(
                finger(0.927) + radial * radius * 0.756 + Z * 0.004,
                (0.006, 0.004, 0.006),
                pale,
                9,
            )
# The leather trumpet has a rolled bell and a separate dark throat.
b.bone = "Implement"
burnished = material("Polished rim", (0.449, 0.234, 0.079))
burnished.metallic = 0.781
burnished.roughness = 0.351
bronze = material("Aged brass", (0.182, 0.091, 0.034))
bronze.metallic = 0.651


def horn(t, v, inside=False):
    a = tau * t
    r = 0.013 + 0.009 * v + 0.063 * v**7 + 0.0014 * sin(9 * a) * v**3
    return (
        ear.lerp(bell, v)
        + (0.007 * sin(pi * v)) * Z
        + (r - 0.004 * inside) * (radial * cos(a) + normal * sin(a))
    )


cloth(horn, 49, 24, front, lambda t, v: px(369 + 23 * v, 61 + 1.84 * cos(t * tau)))
b.grid("Throat", lambda t, v: horn(1 - t, v, True), 49, 21, bronze)
b.grid(
    "Dark opening",
    lambda t, v: horn(t, 0.646, True).lerp(ear.lerp(bell, 0.618), v),
    49,
    3,
    night,
)
for v in (0.006, 0.061, 0.167, 0.471, 0.512, 0.646, 0.673, 0.82, 0.976, 1):
    tube(lambda t: horn(t, v), 0.0057 if v == 1 else 0.0037, burnished, 41)
for i in range(9):
    tube(
        lambda t: horn(i / 9 + 0.021 * sin(pi * t), 0.676 + 0.291 * t),
        0.0017,
        bronze,
        15,
    )
    sphere(horn(i / 9, 0.921), (0.0036,) * 3, burnished, 7)
loop(ear, radial * 0.021, normal * 0.021, 0.0091, knot, 17)
# Lamp cage with chased metal caps and a small emissive wick.
b.bone = "Lantern"
light = material("Wick", (0.89, 0.392, 0.041))
light.use_nodes = True
shader = light.node_tree.nodes.get("Principled BSDF")
shader.inputs["Emission Color"].default_value = (1, 0.373, 0.051, 1)
shader.inputs["Emission Strength"].default_value = 2.3
loop(lamp, X * 0.022, Z * 0.026, 0.0056, brass, 19)
tube(
    lambda t: lamp - Z * 0.026 + V((0.073 * sin(pi * 2 * t), -0.083 * t, -0.199 * t)),
    0.0052,
    iron,
    23,
)
tube(
    lambda t: lamp - Z * 0.026 + V((-0.073 * sin(pi * 2 * t), -0.083 * t, -0.199 * t)),
    0.0052,
    iron,
    23,
)
core = lamp + V((0, -0.092, -0.231))


def casing(t, v):
    r, z = [
        (0.001, 0.142),
        (0.022, 0.14),
        (0.039, 0.123),
        (0.042, 0.106),
        (0.064, 0.098),
        (0.078, 0.084),
        (0.041, 0.057),
        (0.041, -0.073),
        (0.074, -0.084),
        (0.059, -0.104),
        (0.054, -0.112),
        (0.002, -0.112),
    ][round(v * 11)]
    return core + V((r * cos(t * tau), r * sin(t * tau), z))


b.grid("Tin", casing, 27, 11, iron)
for k in (1, 3, 5, 8, 10):
    tube(lambda t: casing(t, k / 11), 0.0043, brass, 26)
for j in range(5):
    for sign in (-1, 1):
        tube(
            lambda t: casing(j / 5, 5 / 11).lerp(casing((j + sign) / 5, 8 / 11), t),
            0.0034,
            brass,
            12,
        )
    tube(
        lambda t: casing(j / 5, 5 / 11).lerp(casing(j / 5, 8 / 11), t), 0.0042, iron, 11
    )
    sphere(casing(j / 5, 3 / 11), (0.008,) * 3, bronze, 8)
sphere(core, (0.051, 0.051, 0.063), light, 18)
# Weathered oilskin. Each cut follows the prevailing wind; use a
# separate strip of the back painting across each bias-cut gore.
rust = material("Oilskin edge", (0.289, 0.073, 0.012))
salt = material("Salt bleached seam", (0.407, 0.192, 0.069))
b.bone = "Mantle.2"


def fall(u, v):
    a = (u - 0.5) * pi
    flutter = (
        0.017 * sin(61 * u + 9 * v)
        + 0.009 * cos(113 * u - 4 * v)
        + 0.012 * sin(26 * u + 22 * v)
    )
    x = (
        (0.245 + 0.331 * v) * (u * 2 - 1)
        + 0.274 * abs(v) ** 1.88
        + 0.024 * sin(11 * v + 8 * u) * v
    )
    y = 0.063 + 0.097 * cos(a) + 0.207 * v + 0.182 * v * cos(a) + flutter * (1 + v)
    z = (
        1.516
        + 0.027 * cos(a)
        - v * (1.053 + 0.162 * cos(a) - 0.243 * u**2)
        + 0.052 * v * sin(16 * u - 4 * v)
    )
    return V((x, y, z))


for i in range(8):

    def gore(t, v):
        u = (i + 1.093 * t) / 8
        drop = (
            0.941
            + 0.067 * cos(5 * t + i)
            + 0.021 * cos(t * 31)
            + 0.039 * sin(19 * t + i)
        )
        return fall(u, v * drop) + Y * (0.016 * t + 0.009 * sin(t * 11 + v * 5))

    cloth(
        gore,
        25,
        22,
        back,
        lambda t, v: px(248 + 44 * t - 133 * v, 152 + 168 * v + 31 * t),
    )
    for k in (0, 1):
        tube(lambda t: gore(k, t), 0.0043, rust, 28)
        for j in range(11):
            tube(lambda t: gore(k, (j + 0.37 * t) / 11), 0.00156, salt, 6)
    for j in range(18):
        p = gore((j + 0.47) / 18, 1)
        d = V((0.056 * rng.random(), 0.023 * rng.random(), -0.116 * rng.random()))
        tube(
            lambda t: p + d * t + Y * 0.014 * sin(t * 9) * t,
            lambda t: 0.0037 * (1 - t),
            rust if j % 3 else salt,
            7,
        )
# Rounded yoke, overlapping side flaps and collapsed hood.
b.bone = "Spine"


def yoke(t, v):
    a = (t - 0.5) * (6.19 - 1.97 * v)
    radius = 0.113 + 0.203 * v + 0.016 * cos(a * 9 + v * 5)
    return V(
        (
            radius * sin(a),
            -(radius - 0.107 * v) * cos(a),
            1.547
            - 0.149 * v
            - 0.037 * cos(a)
            + 0.018 * sin(7 * a + 2 * v)
            - 0.049 * v * sin(3 * a),
        )
    )


cloth(yoke, 85, 16, back, lambda t, v: px(277 + 19 * sin(t * tau * 3), 120 + 56 * v))
tube(lambda t: yoke(t, 1), 0.0057, rust, 71)
for k in (0, 1):
    tube(lambda t: yoke(k, t), 0.0067, rust, 23)
for side in (-1, 1):

    def shoulder(t, v):
        a = side * (0.113 + 1.944 * t + 0.751 * v - 0.447 * t * v)
        r = 0.179 + 0.108 * t + 0.116 * v + 0.016 * cos(13 * t + 7 * v)
        return V(
            (
                r * sin(a),
                -(r - 0.016) * cos(a) + 0.092 * v,
                1.449
                - 0.423 * v
                + 0.028 * cos(5 * t + v)
                + 0.019 * sin(18 * t) * v
                + 0.039 * t,
            )
        )

    cloth(shoulder, 34, 16, front, lambda t, v: px(394 + 21 * t, 225 + 19 * v))
    for k in (0, 1):
        tube(lambda t: shoulder(k, t), 0.0057, rust, 19)
        tube(lambda t: shoulder(t, k), 0.0032, salt, 27)
    for j in range(23):
        tube(
            lambda t: shoulder(j / 23, 1) - Z * t * 0.039 * sin(6 * j) ** 2,
            0.0014,
            rust,
            6,
        )


def hood(t, v):
    a = (t - 0.5) * 3.872
    r = 0.131 + 0.104 * sin(pi * v) + 0.029 * cos(17 * v + 4 * t)
    return V(
        (
            r * sin(a),
            r * cos(a) + 0.021 + 0.128 * v,
            1.584
            - 0.283 * v
            + 0.159 * v * sin(a * 0.772) ** 2
            + 0.027 * sin(a * 3 + v),
        )
    )


cloth(hood, 46, 21, back, lambda t, v: px(303 + 62 * t, 103 + 59 * v))
for k in (0, 1):
    tube(lambda t: hood(t, k), 0.0078, rust, 38)
    tube(lambda t: hood(k, t), 0.0061, rust, 21)
b.grid("Hood tuck", lambda t, v: hood(t, 1).lerp(V((0, 0.132, 1.473)), v), 46, 5, strap)
for side in (-1, 1):
    tube(
        lambda t: arc(
            V((0, -0.207, 1.424)),
            V((0.139 * side, -0.151, 1.482)),
            V((0.105 * side, 0.033, 1.597)),
            t,
        ),
        0.022,
        rust,
        25,
    )
loop(V((0, -0.229, 1.424)), X * 0.029, Z * 0.026, 0.0072, brass)
tube(lambda t: V((0.069 * t - 0.036, -0.234, 1.411 + 0.025 * t)), 0.0049, brass, 7)


def sling(t, v):
    return arc(
        V((-0.184, -0.179, 1.117)),
        V((0.024, -0.256, 1.421)),
        V((0.156, -0.044, 1.585)),
        v,
    ) + V((0.041 * (t - 0.5), -0.008 * sin(pi * t), -0.027 * (t - 0.5)))


cloth(sling, 8, 23, back, lambda t, v: px(356 + 7 * t, 197 + 18 * v))
for k in (0, 1):
    tube(lambda t: sling(k, t), 0.0042, knot, 24)
    for j in range(19):
        tube(lambda t: sling(k, (j + t * 0.51) / 19), 0.00132, hemp, 5)
loop(sling(0.5, 0.263) - Y * 0.014, X * 0.025, Z * 0.024, 0.0041, brass)
# Irregular, surf-worn stones with lines of wet foam.
shale = material("Basalt", (0.072, 0.061, 0.058))
pearl = material("Sea foam", (0.459, 0.604, 0.583))
foam = material("Spray", (0.139, 0.317, 0.327))
for i in range(23):
    b.bone = f"Shingle.{i}"
    r = 0.047 - 0.022 * (i / 22) + 0.012 * cos(i * 3)

    def pebble(t, v):
        a = t * tau
        radius = r * (1 + 0.083 * sin(4 * a + v))
        return hip + V(
            (
                1.18 * radius * cos(a) * sin(v * pi),
                0.772 * radius * sin(a) * sin(v * pi),
                radius * cos(pi * v),
            )
        )

    b.grid("Stone", pebble, 11, 8, shale if i % 3 else grey)
    tube(lambda t: pebble(t, 0.393 + 0.122 * sin(7 * t)), 0.0026, pearl, 15)
    for k in (0, 1):
        tube(
            lambda t: hip
            + V(
                (
                    0.038 * k + 0.013 * sin(t * 5),
                    0.227 * t,
                    0.056 * sin(pi * t) - 0.146 * t * t,
                )
            ),
            lambda t: 0.012 * (1 - t),
            pearl if k else foam,
            8,
        )
        sphere(hip + V((0.021, 0.218, -0.167 * k)), (0.008,) * 3, pearl, 6)
finish(body, rig, None)
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
    if name == "Hem.1":
        f = ease((1.124 - z) / 0.542)
        left = ease((0.181 - x) / 0.362)
        bind(v, {"Hem.1": f * (1 - left), "Hem.-1": f * left, "Root": 1 - f})
    elif name == "Mantle.2":
        wind = ease((1.477 - z) / 0.656)
        d = max(0, min(4, (x + 0.232 + 0.058 * (1.511 - z)) / 0.157))
        j = min(3, int(d))
        f = ease(d - j)
        bind(
            v,
            {
                f"Mantle.{j}": wind * (1 - f),
                f"Mantle.{j+1}": wind * f,
                "Spine": 1 - wind,
            },
        )
    elif name == "Spine" and z > 1.545 and x * x + y * y < 0.007:
        f = ease((z - 1.545) / 0.087)
        bind(v, {"Head": f, "Spine": 1 - f})
    elif name == "Spine" and z < 1.337:
        f = ease((z - 1.131) / 0.181)
        bind(v, {"Root": 1 - f, "Spine": f})
counts = dict(Idle=123, Move=42, Attack=74, Hit=19, Victory=83, Yield=61)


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
    turn = beat("Idle", 0.029, 0.323, 0.438, 0.683)
    listen = beat("Idle", 0.386, 0.674, 0.831, 0.981)
    scan = beat("Attack", 0.009, 0.138, 0.191, 0.327)
    cast = beat("Attack", 0.111, 0.269, 0.339, 0.481)
    beach = beat("Attack", 0.208, 0.434, 0.461, 0.688)
    rise = beat("Attack", 0.491, 0.684, 0.746, 0.954)
    flinch = beat("Hit", 0, 0.198, 0.238, 0.581)
    brace = beat("Hit", 0.166, 0.424, 0.513, 0.971)
    salute = beat("Victory", 0.038, 0.339, 0.497, 0.752)
    sweep = beat("Victory", 0.292, 0.584, 0.678, 0.913)
    horizon = beat("Victory", 0.666, 0.936)
    hush = beat("Yield", 0.011, 0.398)
    bow = beat("Yield", 0.347, 0.918)
    shift = V(
        (
            0.047 * pace
            - 0.027 * turn
            + 0.022 * listen
            + 0.047 * scan
            + 0.019 * cast
            - 0.062 * beach
            - 0.035 * rise
            - 0.091 * flinch
            + 0.036 * brace
            - 0.024 * salute
            + 0.031 * sweep
            - 0.018 * horizon
            + 0.041 * hush
            - 0.098 * bow,
            0.009 * breath
            + 0.014 * turn
            - 0.028 * listen
            + 0.041 * scan
            + 0.029 * cast
            - 0.191 * beach
            - 0.144 * rise
            + 0.101 * flinch
            - 0.083 * brace
            + 0.017 * salute
            - 0.039 * sweep
            + 0.026 * horizon
            - 0.039 * hush
            - 0.066 * bow,
            -0.036 * pace**2
            + 0.008 * breath
            - 0.023 * turn
            - 0.017 * listen
            - 0.047 * scan
            - 0.084 * cast
            - 0.298 * beach
            - 0.064 * rise
            - 0.053 * flinch
            - 0.123 * brace
            - 0.014 * salute
            - 0.043 * sweep
            + 0.012 * horizon
            - 0.038 * hush
            - 0.144 * bow,
        )
    )
    yaw = (
        0.114 * pace
        + 0.259 * turn
        - 0.187 * listen
        + 0.347 * scan
        + 0.242 * cast
        - 0.267 * beach
        - 0.349 * rise
        - 0.372 * flinch
        + 0.121 * brace
        - 0.411 * salute
        + 0.279 * sweep
        + 0.201 * horizon
        - 0.291 * hush
        + 0.198 * bow
    )
    pitch = (
        0.012 * breath
        + 0.068 * pace**2
        - 0.038 * turn
        + 0.106 * listen
        - 0.107 * scan
        + 0.073 * cast
        + 0.923 * beach
        + 0.261 * rise
        - 0.231 * flinch
        + 0.331 * brace
        - 0.137 * salute
        + 0.086 * sweep
        - 0.071 * horizon
        + 0.115 * hush
        + 0.367 * bow
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, pitch)
        @ Q(
            Y,
            0.038 * pace
            + 0.079 * turn
            - 0.122 * listen
            + 0.121 * scan
            + 0.083 * cast
            + 0.196 * beach
            - 0.077 * rise
            + 0.163 * flinch
            - 0.114 * brace
            + 0.085 * salute
            - 0.079 * sweep
            + 0.039 * horizon
            + 0.098 * hush
            - 0.172 * bow,
        )
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    head = (
        Q(
            Z,
            -0.733 * yaw
            + 0.341 * turn
            - 0.361 * listen
            + 0.117 * scan
            - 0.202 * cast
            - 0.347 * beach
            - 0.346 * rise
            - 0.358 * flinch
            + 0.139 * brace
            + 0.146 * salute
            - 0.582 * sweep
            + 0.133 * horizon
            - 0.289 * hush
            - 0.344 * bow,
        )
        @ Q(
            X,
            0.028 * pace
            - 0.043 * breath
            - 0.147 * turn
            + 0.183 * listen
            - 0.211 * scan
            + 0.127 * cast
            + 0.117 * beach
            - 0.152 * rise
            - 0.174 * flinch
            + 0.212 * brace
            - 0.148 * salute
            + 0.111 * sweep
            - 0.047 * horizon
            + 0.193 * hush
            + 0.241 * bow,
        )
        @ Q(
            Y,
            0.042 * breath
            + 0.171 * turn
            - 0.124 * listen
            + 0.169 * scan
            - 0.176 * beach
            + 0.133 * rise
            + 0.244 * flinch
            - 0.137 * brace
            + 0.131 * salute
            - 0.104 * sweep
            - 0.097 * hush
            + 0.107 * bow,
        )
    )
    key("Head", head)
    key(
        "Lantern",
        Q(
            X,
            -0.151 * abs(pace)
            - 0.053 * turn
            - 0.093 * listen
            - 0.146 * scan
            - 0.163 * cast
            - 0.226 * beach
            - 0.281 * rise
            - 0.271 * flinch
            - 0.121 * brace
            - 0.137 * sweep
            - 0.104 * hush
            - 0.198 * bow,
        )
        @ Q(
            Y,
            0.181 * pace
            - 0.096 * turn
            + 0.088 * listen
            - 0.131 * scan
            - 0.214 * cast
            - 0.292 * beach
            - 0.181 * rise
            + 0.189 * flinch
            - 0.164 * brace
            + 0.094 * salute
            - 0.173 * sweep
            + 0.126 * bow,
        ),
    )
    key(
        "Satchel",
        Q(
            X,
            -0.084 * pace
            - 0.064 * scan
            - 0.094 * cast
            - 0.114 * beach
            - 0.218 * rise
            - 0.138 * flinch
            - 0.063 * brace
            - 0.084 * sweep
            - 0.198 * bow,
        )
        @ Q(
            Y,
            0.121 * pace
            - 0.072 * turn
            + 0.069 * listen
            + 0.121 * scan
            + 0.197 * beach
            + 0.103 * rise
            - 0.117 * flinch
            + 0.113 * sweep
            + 0.107 * bow,
        ),
    )
    for i in range(5):
        lag = 0.019 * (4 - i)
        gust = beat("Attack", 0.181 + lag, 0.402 + lag, 0.516 + lag, 0.789 + lag)
        ebb = beat("Attack", 0.493 + lag, 0.667 + lag, 0.721 + lag, 0.899 + lag)
        wave = 0.061 * (sin(p - 0.62 * i) + sin(0.62 * i)) * (walk or name == "Idle")
        key(
            f"Mantle.{i}",
            Q(
                X,
                -0.512 * pitch
                + wave
                + 0.073 * turn
                + 0.057 * listen
                + 0.142 * scan
                + 0.31 * gust
                + 0.121 * ebb
                + 0.221 * flinch
                + 0.164 * brace
                + 0.114 * salute
                + 0.151 * sweep
                + 0.041 * hush
                + 0.064 * bow,
            )
            @ Q(
                Y,
                0.26 * yaw
                - 0.086 * pace
                - 0.066 * breath
                - 0.147 * scan
                - 0.212 * gust
                + 0.096 * ebb
                - 0.122 * flinch
                - 0.121 * salute
                + 0.087 * sweep
                + 0.113 * bow,
            ),
        )
    for side in (-1, 1):
        s = "." + str(side)
        a, k, h = legs[s]
        step = beat("Attack", 0.103, 0.322, 0.645, 0.927) if side < 0 else 0
        target = (
            h
            + Y * (0.132 * side * walk * cos(p) - 0.304 * step)
            + Z * (0.084 * max(0, side * pace) ** 2 + 0.397 * step * (1 - step))
        )
        upper, lower, ext = solve(a, k, h, target - a - shift)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted())
        key(
            "Hem" + s,
            Q(
                X,
                0.169 * side * cos(p) * walk
                - 0.317 * step
                - 0.167 * beach
                + 0.121 * rise
                - 0.119 * flinch
                - 0.124 * brace
                - 0.181 * bow,
            )
            @ Q(
                Y,
                -side
                * (
                    0.036 * abs(pace)
                    + 0.037 * cast
                    + 0.226 * beach
                    + 0.062 * rise
                    + 0.076 * brace
                    + 0.119 * bow
                ),
            ),
            Z * 0.171 * beach + Z * 0.071 * bow,
        )
    # Keep the mouthpiece registered to the ear as she listens.
    # When the tide turns solve the wrist in world space instead,
    # lowering the broad end to the rippled shore.
    lower_horn = beat("Attack", 0.145, 0.426, 0.461, 0.741)
    open_ = beat("Victory", 0.114, 0.365, 0.636, 0.903)
    pivot = face - Z * 0.083
    a, e, w, c = arms[1]
    aim = head
    goal = pivot + head @ (w - pivot)
    for amount, offset, orient in [
        (lower_horn, V((0.258, -0.733, 0.417)), Q(Z, -0.469) @ Q(Y, 1.388)),
        (open_, V((0.349, -0.282, 1.873)), Q(Z, -0.682 + 0.711 * sweep) @ Q(Y, -0.508)),
        (
            min(1, flinch + 0.762 * brace),
            V((0.431, -0.268, 1.311)),
            Q(Z, -0.437) @ Q(Y, 0.457),
        ),
        (
            hush,
            V((0.324, -0.372, 1.276 - 0.306 * bow)),
            Q(Z, -0.817) @ Q(Y, 0.143 + 0.711 * bow),
        ),
    ]:
        if amount:
            goal = goal.lerp(hip + spine.inverted() @ (offset - hip - shift), amount)
            aim = aim.slerp(spine.inverted() @ orient, amount)
    for side in (1, -1):
        s = "." + str(side)
        a, e, w, c = arms[side]
        if side < 0:
            swing = (
                0.336 * walk * cos(p)
                - 0.068 * breath
                - 0.167 * turn
                + 0.112 * listen
                - 0.309 * scan
                + 0.292 * cast
                + 0.538 * beach
                - 0.419 * rise
                + 0.411 * flinch
                - 0.476 * brace
                + 0.163 * salute
                - 0.577 * sweep
                - 0.073 * horizon
                - 0.216 * hush
                - 0.398 * bow
            )
            spread = (
                0.056 * abs(pace)
                + 0.086 * turn
                + 0.103 * scan
                + 0.347 * cast
                + 0.516 * beach
                + 0.193 * rise
                + 0.418 * flinch
                + 0.231 * brace
                + 0.146 * salute
                + 0.276 * sweep
                + 0.081 * hush
                + 0.126 * bow
            )
            aim = Q(Y, spread) @ Q(X, swing)
            goal = a + aim @ (w - a)
        d = goal - a
        d = d.normalized() * min(d.length, (e - a).length + (w - e).length - 0.003)
        upper, lower, ext = solve(a, e, w, d)
        key("Arm" + s, upper, ext)
        key("Forearm" + s, upper.inverted() @ lower)
        key("Hand" + s, lower.inverted() @ aim)
        for j, label in enumerate(names):
            curl = (
                0.063 * pace
                + 0.061 * turn
                + 0.143 * scan
                - 0.157 * beach
                + 0.318 * flinch
                - 0.184 * sweep
                + 0.206 * hush
            )
            key(
                label + s,
                Q(X, curl * (0.674 + j * 0.091) if side < 0 else -0.027 * curl),
            )
    key("Implement")
    # Stones break the surface in successive arcs. The central
    # stone peaks first, followed by two curling wings of spray.
    for i in range(23):
        u = i / 22
        side = 1 if i % 2 else -1
        start = (30.741 + 4.761 * u) / 74
        peak = (40 + 3.991 * u) / 74
        show = beat("Attack", start, start + 0.041, peak + 0.019, peak + 0.167)
        travel = ease((t - start) / (peak - start))
        turn_back = ease((t - peak) / 0.167)
        if show:
            pos = V(
                (
                    0.321 * (1 - travel)
                    + side * (0.372 * u + 0.058 * sin(7 * i) * u + 0.161 * turn_back),
                    -0.912 - 0.648 * travel + 0.261 * u + 0.149 * turn_back,
                    0.217
                    + (0.393 + 0.114 * sin(5 * i) * u - 0.173 * u) * travel
                    - 0.274 * turn_back,
                )
            )
            q = Q(Y, side * travel * 1.342) @ Q(X, -0.379 + 0.531 * travel)
        else:
            pos = hip
            q = Q()
        stone = f"Shingle.{i}"
        key(stone, q, pos - hip - shift)
        bone = rig.pose.bones[stone]
        bone.scale = V((1, 1, 1)) * max(0.0001, show)
        bone.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
