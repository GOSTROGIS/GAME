"""Pia Loam, mushroom cave cook. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
import bmesh
from pathlib import Path
from math import sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/pia_loam"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Pia Loam" and len(body.data.vertices) == 27515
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
    ankle = V((side * 0.197, -side * 0.091, 0.13))
    start = hip + X * 0.109 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.121
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)


arms = {}
names = ["Thumb", "Index", "Middle", "Ring", "Little"]
digits = {}
# The handle is held in the right fist. The other hand supports the
# far edge under a folded dish towel.
pan = V((0.169, -0.367, 1.243))
grip = pan + V((-0.352, 0.031, -0.047))
carry = pan + V((0.147, 0.01, -0.111))
for side in (-1, 1):
    s = "." + str(side)
    a = V((side * 0.207, 0.006, 1.443 + 0.006 * side))
    if side < 0:
        e = V((-0.384, -0.076, 1.204))
        w = grip + V((-0.086, 0.047, 0.017))
        rows = [
            [
                grip + V(v)
                for v in [
                    (-0.036, 0.037, 0.009),
                    (-0.017, 0.029, 0.027),
                    (0.012, 0.018, 0.034),
                    (0.048, -0.008, 0.029),
                ]
            ]
        ]
        for i in range(4):
            rows.append(
                [
                    grip
                    + V(
                        (
                            0.033 - 0.025 * i + 0.007 * t,
                            -0.013 - 0.023 * sin(t * pi) + 0.026 * t * t,
                            0.039 - 0.076 * t,
                        )
                    )
                    for t in (0, 0.333, 0.667, 1)
                ]
            )
    else:
        e = V((0.374, -0.036, 1.173))
        w = carry + V((0.022, 0.094, -0.029))
        rows = [
            [
                carry + V(v)
                for v in [
                    (0.029, 0.047, 0.004),
                    (0.065, 0.034, 0.017),
                    (0.083, 0.007, 0.028),
                    (0.084, -0.023, 0.034),
                ]
            ]
        ]
        for i in range(4):
            rows.append(
                [
                    carry
                    + V(
                        (
                            0.034 - 0.022 * i - 0.003 * t,
                            0.039 - 0.091 * t,
                            -0.028 + 0.034 * t * t - 0.006 * i,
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
    joint("Hem" + s, hip + X * 0.112 * side, hip + X * 0.301 * side - Z * 0.707, "Root")
joint("Implement", grip, pan, "Hand.-1")
joint("Support", carry, carry + X * 0.077, "Hand.1")
joint("Lid", pan + Y * 0.188, pan, "Implement")
joint("Towel", carry + X * 0.061, carry + X * 0.115 - Z * 0.301, "Support")
joint("Pouch", V((-0.208, -0.147, 1.078)), V((-0.264, -0.219, 0.721)), "Root")
joint("Ladle", V((-0.074, -0.256, 1.112)), V((-0.107, -0.346, 0.677)), "Root")
joint("Sieve", V((-0.006, -0.257, 1.112)), V((-0.021, -0.346, 0.78)), "Root")
joint("Apron", V((0.09, -0.217, 1.105)), V((0.117, -0.38, 0.477)), "Root")
for j in range(9):
    joint(f"Steam.{j}", pan, pan + Z * 0.041, "Implement")
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(966)
front = paint("Underways", folder / "march-concepts/pia_loam.webp")
back = paint("Vault", folder / "march-back-paintings/pia_loam-rear.webp")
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
    n = max(3, round((0.378 if hair else 0.56) * n))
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
    d = (v - mid) * 2.118
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x *= 1.033 - 0.069 * ease((-z - 0.038) / 0.041)
    z *= 1.025
    y -= 0.003 * ease((y - 0.023) / 0.023)
    z += (
        0.006
        * ease((abs(x) - 0.004) / 0.024)
        * ease((-z - 0.038) / 0.017)
        * (1 - ease((-z - 0.074) / 0.018))
    )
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
        "pia_loam",
        rig,
        b,
        front,
        face,
        0.251,
        -0.238,
        1,
        False,
        0.548,
        0.00381,
        landmarks=coords,
    )
for name, rgb, rough in [
    ("Warm sclera", (0.245, 0.161, 0.123), 0.72),
    ("Hazel", (0.073, 0.031, 0.009), 0.47),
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
    lower = ease((627 * v - 92) / 4.5)
    middle = ease((627 * u - 318) / 12)
    return (
        u + 0.011 * ease((315 - 627 * u) / 12) - 0.0085 * lower * middle,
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
x = 317 - 5 * np.sin(a) * np.cos(r * pi / 2) + 4 * np.sin(5 * v + a) * np.sin(v * pi)
z = 76 - 3 * np.cos(a) * np.cos(r * pi / 2) + 2 * np.sin(10 * a + 7 * v) * (1 - r)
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

    tube(brow, lambda t: 0.0004 + 0.00212 * sin(2.92 * t), umber, 21)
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
seam = [points[i] for i in (61, 78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308, 291)]


def crease(t):
    i = max(0, min(11, int(12 * t)))
    return seam[i].lerp(seam[i + 1], 12 * t - i) + forward * 0.0016


tube(crease, lambda t: 0.00083 * sin(t * pi), night, 27)
b.bone = "Spine"


# Shape the sternomastoid ridges from the clavicles to just behind
# the ears. Tuck the nape inside the occiput and blend the neck
# into the head joint across its full range of rotation.
def neck(t, v):
    a = tau * t
    f = ease((v - 0.367) / 0.633)
    d = 0.251 * f
    upper = ease((v - 0.764) / 0.236)
    ridges = (
        0.005
        * sin(pi * v) ** 2
        * (max(0, cos(abs((a + pi) % tau - pi) - (0.173 + 1.466 * v)))) ** 27
    )
    r = 0.063 + 0.044 * (1 - v) ** 2 + 0.009 * f - 0.031 * upper + ridges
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
        (0.088 + r) * sin(a) * sin(p),
        (0.089 + r) * cos(a) * sin(p) - 0.014,
        0.011 + (0.099 + r) * cos(p),
    )


b.grid("Hair", lambda t, v: cap(t * tau, v), 43, 17, curls[0])
bun = loc(-0.033, -0.116, -0.049)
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
            side * (0.099 + 0.012 * cos(i * 3)),
            0.039 - 0.083 * i / 18,
            -0.079 - 0.024 * cos(i),
        )
        lock(
            lambda t: arc(p, h, q, t)
            + right * 0.009 * sin(14 * t + i * 0.337)
            + forward * 0.008 * cos(13 * t + 0.514 * i),
            0.0081,
            i % 4,
            56,
        )
# Bandana, wrapped over a low bun.
flax = material("Unbleached flax", (0.314, 0.224, 0.152))
sphere(bun, (0.061, 0.057, 0.061), curls[0], 18)
for j in range(26):
    a = j * tau / 26
    p = cap(a, 0.531)
    q = bun + right * 0.073 * sin(a) + up * 0.067 * cos(a) - forward * 0.068
    lock(
        lambda t: arc(p, q, bun, t)
        + 0.012 * (up * cos(16 * t + j) + right * sin(14 * t + j * 0.63)),
        0.0112,
        j % 4,
        34,
    )


def linenfold(t, v):
    a = (t - 0.5) * 4.781
    q = v * pi * 0.463
    w = 0.133 + 0.008 * sin(7 * a - 9 * v) + 0.004 * sin(13 * a + 5 * v)
    f = 0.049 - 0.041 * sin(0.671 * a) ** 2 - 0.008 * sin(a * 4)
    return loc(
        w * sin(a) * cos(q) - 0.014 * v,
        f * (1 - v) ** 2 - 0.177 * sin(q),
        w * cos(a) * cos(q) - 0.016 * v + 0.004 * sin(7 * a + 11 * v),
    )


# Matte linen weave with faint mineral flecks and two seam lines.
hess = front.copy()
hess.name = "Mushroom linen"
linenTex = bpy.data.images.new("Flax weave", 512, 256, alpha=False)
v, u = np.mgrid[:256, :512]
salt = np.random.default_rng(71).normal(1, 0.064, u.shape)
salt *= 1 + 0.052 * np.sin(2.21 * v) + 0.039 * np.sin(2.16 * u)
salt *= (
    1
    - 0.217 * np.exp(-(((v - 14) / 1.49) ** 2))
    - 0.191 * np.exp(-(((v - 21) / 1.48) ** 2))
)
rgba = np.ones((256, 512, 4), np.float32)
rgba[:, :, :3] = np.array([0.581, 0.469, 0.351]) * salt[:, :, None]
linenTex.pixels.foreach_set(rgba.ravel())
linenTex.update()
linenTex.pack()
next(n for n in hess.node_tree.nodes if n.type == "TEX_IMAGE").image = linenTex
cloth(linenfold, 83, 26, hess, lambda t, v: (t, v))
for j in (0, 1):
    tube(lambda t: linenfold(t, j), 0.0049, flax, 51)
for i in range(44):
    tube(lambda t: linenfold((i + t * 0.49) / 44, 0.029), 0.0014, knot, 5)
p = loc(-0.048, -0.144, -0.077)
sphere(p, (0.041, 0.031, 0.033), flax, 16)
for side in (-1, 1):

    def tie(t, v):
        return p + V(
            (
                side * (0.042 * t + 0.014 * v),
                0.023 * sin(pi * t) + 0.025 * sin(v * pi),
                -0.131 * v + 0.024 * cos(6 * t + v),
            )
        )

    cloth(tie, 11, 14, hess, lambda t, v: (t, v))
    tube(lambda t: tie(1, t), 0.003, hemp, 17)
for side in (-1, 1):
    for j in range(18):
        f = j / 17
        p = loc(side * 0.013 * f, 0.061, 0.089)
        h = loc(side * (0.067 + 0.041 * f), 0.109, 0.124 - 0.017 * f)
        q = loc(side * 0.086, 0.029 - 0.027 * f, 0.012 - 0.044 * f)
        lock(
            lambda t: arc(p, h, q, t)
            + 0.007 * (up * sin(15 * t + j * 0.441) + right * cos(13 * t + j)),
            0.0074,
            j % 4,
            37,
        )
    for j in range(6):
        p = loc(side * 0.086, 0.047, 0.036)
        h = loc(side * 0.123, 0.062, -0.024)
        q = loc(side * 0.116, 0.058, -0.112 + 0.041 * sin(j * 6))
        lock(
            lambda t: arc(p, h, q, t)
            + right * 0.011 * sin(21 * t + j * 0.483)
            + forward * 0.008 * cos(19 * t + j * 0.224),
            0.0051,
            1 + j % 4,
            57,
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
            (387 if side > 0 else 231) + 9 * sin(t * tau),
            (581 if side > 0 else 598) - 26 * v,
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
        lambda t, v: px((247 if side > 0 else 385) + 8 * sin(t * tau), (571 - 51 * v)),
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
sphere(hip, (0.219, 0.199, 0.161), night, 23)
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
            (1.284 * w + r) * sin(a),
            -(1.293 * d + r) * cos(a),
            z + 0.005 * cos(4 * a - 7 * v),
        )
    )


cloth(
    lambda t, v: blouse(t * tau, v),
    86,
    10,
    front,
    lambda t, v: px(344 + 17 * sin(6 * tau * t + v * 2), 188 - 31 * v),
)
b.grid("Liner", lambda t, v: blouse(t * tau, 0).lerp(hip, v), 86, 4, knot)
b.grid(
    "Collar return",
    lambda t, v: blouse(t * tau, 1).lerp(V((0, 0, 1.527)), v),
    86,
    4,
    strap,
)


# Green smock with a gathered neckline, waist and crossed braces.
def ruff(t, v):
    a = t * tau
    r = 0.081 + 0.106 * v + 0.003 * cos(17 * a + 3 * v) + 0.015 * sin(pi * v)
    return V(
        (
            r * sin(a),
            -(r + 0.016) * cos(a),
            1.561 - 0.103 * v - 0.011 * cos(a) + 0.005 * sin(11 * a + v),
        )
    )


cloth(ruff, 87, 12, front, lambda t, v: px(328 + 13 * sin(t * tau), 166 + 17 * v))
b.grid("Collar lining", lambda t, v: ruff(t, 0).lerp(V((0, 0, 1.502)), v), 87, 4, knot)
tube(lambda t: ruff(t, 0), 0.0041, knot, 71)
tube(lambda t: ruff(t, 1), 0.0041, worn, 71)
for j in range(4):
    sphere(
        V((0.011, -0.206 + 0.026 * j / 3, 1.288 + 0.049 * j)), (0.009,) * 3, brass, 8
    )
for side in (-1, 1):
    # Follow the front of the blouse, pass over the shoulder seam
    # and cross the other strap between the shoulder blades.
    def braces(t, v):
        path = [
            (0.11, -0.151, 1.13),
            (0.101, -0.167, 1.229),
            (0.112, -0.189, 1.321),
            (0.127, -0.189, 1.381),
            (0.146, -0.139, 1.451),
            (0.154, -0.092, 1.488),
            (0.156, -0.048, 1.517),
            (0.159, 0.016, 1.519),
            (0.143, 0.081, 1.506),
            (0.104, 0.123, 1.469),
            (0.051, 0.183, 1.416),
            (0.003, 0.223, 1.355),
            (-0.064, 0.204, 1.277),
            (-0.121, 0.153, 1.142),
        ]
        u = v * (len(path) - 1)
        i = max(0, min(len(path) - 2, int(u)))
        p = V(path[i]).lerp(V(path[i + 1]), u - i)
        return V(
            (
                side * (p.x + 0.041 * (t - 0.5)),
                p.y + 0.004 * side * sin(pi * v) ** 2,
                p.z,
            )
        )

    cloth(braces, 7, 39, back, lambda t, v: px(349 + 9 * t, 152 + 22 * v))
    for i in (0, 1):
        tube(lambda t: braces(i, t), 0.0048, worn, 47)
    for j in range(21):
        tube(lambda t: braces(0.13, (j + 0.49 * t) / 21) + Y * 0.003, 0.00153, hemp, 6)
    p = braces(0.513, 0.241)
    loop(p - Y * 0.014, X * 0.027, Z * 0.016, 0.0048, brass, 19)
b.bone = "Hem.1"


def skirt(a, v, d, offset):
    r = (
        0.249
        + 0.185 * v
        + 0.014 * sin(18 * a + v * 3)
        + 0.011 * cos(13 * a + 5 * v)
        + offset
    )
    return V(
        (
            r * sin(a),
            -(r - 0.066 * v) * cos(a) + 0.018 * v,
            1.116 - v * d + 0.017 * sin(9 * a + v),
        )
    )


cloth(
    lambda t, v: skirt(t * tau, v, 0.846, 0.006),
    86,
    21,
    back,
    lambda t, v: px(312 + 27 * sin(t * tau * 4), 519 + 19 * v),
)
cloth(
    lambda t, v: skirt(t * tau, v, 0.784, 0.039),
    91,
    21,
    back,
    lambda t, v: px(319 + 44 * sin(t * tau * 4), 386 + 79 * v),
)
for j in range(15):

    def fall(t, v):
        a = tau * (j + t * 1.112) / 15 + 0.127 * sin(pi * v)
        return skirt(
            a,
            v,
            0.731 + 0.031 * sin(j * 3) + 0.017 * sin(t * 6) + 0.012 * sin(19 * t),
            0.037 + 0.022 * t + 0.019 * v,
        )

    cloth(
        fall,
        12,
        16,
        back,
        lambda t, v: px((231 if j % 3 else 343) + 27 * t, 381 + 86 * v),
    )
    tube(lambda t: fall(t, 1), 0.0041, worn, 16)
    for k in range(7):
        tube(
            lambda t: fall(k / 7, 1) - Z * t * (0.012 + 0.027 * sin(16 * k) ** 2),
            0.00181,
            knot,
            5,
        )
b.bone = "Apron"


def apron(t, v):
    a = -0.541 + 1.389 * t - 0.098 * v
    r = 0.316 + 0.161 * v + 0.016 * sin(t * 24 + v * 4) + 0.013 * cos(v * 11 - t * 19)
    return V(
        (r * sin(a), -r * cos(a), 1.116 - (0.604 + 0.038 * t + 0.008 * cos(31 * t)) * v)
    )


cloth(apron, 42, 23, front, lambda t, v: px(354 + 51 * t, 286 + 151 * v))
for j in range(32):
    tube(lambda t: apron(j / 32, 1) - Z * t * 0.029 * sin(j * 11) ** 2, 0.002, flax, 5)
for i in (0, 1):
    tube(lambda t: apron(i, t), 0.005, hemp, 23)
b.bone = "Root"


def belt(t, v):
    a = t * tau
    return V(
        (
            (0.239 + 0.082 * v) * sin(a),
            -(0.222 + 0.102 * v) * cos(a),
            1.173 - 0.094 * v + 0.009 * sin(3 * a),
        )
    )


cloth(belt, 64, 11, back, lambda t, v: px(278 + 13 * sin(2 * tau * t), 236 + 13 * v))
for k in (0, 1, 0.367, 0.709):
    tube(lambda t: belt(t, k), 0.0072, worn if k != 1 else hemp, 59)
for side in (-1, 1):
    p = belt(0.5, 0.741)
    loop(p + X * 0.04 * side + Y * 0.016, X * 0.048, Z * 0.028, 0.011, hemp, 23)

    def bow(t, v):
        return p + V(
            (
                side * (0.031 + 0.046 * t + 0.081 * v),
                0.032 + 0.036 * v + 0.014 * sin(8 * t + v),
                -0.376 * v + 0.021 * cos(7 * t + v),
            )
        )

    cloth(bow, 13, 17, back, lambda t, v: px(323 + 15 * t, 286 + 57 * v))
sphere(p, (0.032, 0.029, 0.026), hemp, 11)
b.bone = "Pouch"


def sack(t, v):
    a = t * tau
    return V(
        (
            -0.256 + 0.117 * sin(a) - 0.069 * v,
            -0.214 - 0.087 * cos(a) - 0.034 * v,
            0.998 - 0.261 * v - 0.051 * cos(a) + 0.017 * sin(5 * a + v),
        )
    )


cloth(sack, 32, 16, front, lambda t, v: px(249 + 19 * sin(t * tau), 363 + 33 * v))
for j in (0, 1):
    b.grid(
        "Pocket",
        lambda t, v: sack(t, j).lerp(
            V((-0.256 - 0.069 * j, -0.214 - 0.034 * j, 0.916 - 0.191 * j)), v
        ),
        32,
        3,
        knot,
    )
    tube(lambda t: sack(t, j), 0.0056, hemp, 32)
for i in range(2):
    tube(
        lambda t: sack(0.25 + 0.5 * i, 0).lerp(belt(-0.064 - 0.137 * i, 0.551), t),
        0.012,
        worn,
        14,
    )
gill = material("Ochre gill", (0.394, 0.187, 0.041))


def mushroom(root, stem, r):
    p = root + stem
    tube(
        lambda t: root.lerp(p, t) + X * 0.006 * sin(pi * t),
        lambda t: 0.009 + 0.005 * t,
        flax,
        11,
    )

    def dome(t, v):
        a = t * tau
        f = pi * v * 0.616
        return p + V(
            (
                r * sin(a) * sin(f),
                r * cos(a) * sin(f),
                r * (0.783 * cos(f) + 0.093 * sin(5 * a) * sin(f)),
            )
        )

    cloth(dome, 19, 8, front, lambda t, v: px(161 + 14 * sin(t * tau), 16 + 7 * v))
    b.grid("Gill", lambda t, v: p.lerp(dome(t, 1), v), 19, 3, gill)
    for k in range(9):
        tube(lambda t: p.lerp(dome(k / 9, 1), t), 0.0018, flax, 6)


for j in range(8):
    p = V((-0.261 + 0.073 * cos(j * 2.4), -0.232 + 0.046 * sin(j * 2.4), 0.912))
    mushroom(
        p,
        V(
            (
                0.038 * cos(2.4 * j),
                0.022 * sin(2.4 * j),
                0.071 + 0.109 * cos(j * 0.547) ** 2,
            )
        ),
        0.034 + 0.011 * sin(j) ** 2,
    )
for i, name in enumerate(("Ladle", "Sieve")):
    b.bone = name
    p = V((-0.074 + 0.079 * i, -0.324, 1.112))
    end = p + V((-0.027, -0.162 + 0.01 * i, -0.385 + 0.094 * i))
    tube(lambda t: p.lerp(end, t), 0.016, wood, 13)
    loop(p, X * 0.011, Z * 0.014, 0.0037, iron, 14)
    tube(lambda t: end - Z * 0.046 * t, 0.009, iron, 8)
    p = end - Z * 0.056

    def spoon(t, v):
        a = t * tau
        return p + V((0.056 * v * sin(a), 0.037 * cos(v * pi / 2), 0.063 * v * cos(a)))

    cloth(
        spoon,
        21,
        7,
        front,
        lambda t, v: px(
            (330 if i else 306) + 7 * sin(t * tau), (339 if i else 375) + 14 * v
        ),
    )
    tube(lambda t: spoon(t, 1), 0.0055, iron if i else brass, 22)
    if i:
        for j in range(15):
            sphere(
                spoon(j * 0.271, 0.355 + 0.411 * (j % 2)) - Y * 0.003,
                (0.0039,) * 3,
                night,
                7,
            )
# Rolled sleeves, stitched gauntlets and the two curved grips.
for side in (-1, 1):
    s = "." + str(side)
    a, e, w, c = arms[side]
    b.bone = "Spine"
    cloth(
        lambda t, v: a
        + V(
            (
                0.091 * sin(pi * v) * sin(t * tau),
                0.097 * sin(pi * v) * cos(t * tau),
                0.088 * cos(pi * v),
            )
        ),
        19,
        10,
        front,
        lambda t, v: px(263 + 11 * sin(t * tau), 129 + 26 * v),
    )
    b.bone = "Arm" + s
    along = (e - a).normalized()
    cross = along.cross(Y).normalized()
    depth = along.cross(cross)

    def sleeve(t, v):
        u = t * tau
        r = (
            0.094
            + 0.027 * sin(pi * v)
            + 0.007 * sin(8 * u + v * 3)
            + 0.007 * cos(21 * v + 2 * sin(4 * u))
        )
        return a.lerp(e, -0.084 + 1.019 * v) + r * (cross * sin(u) + depth * cos(u))

    cloth(
        sleeve,
        37,
        23,
        front,
        lambda t, v: px(259 + 16 * sin(t * tau + 2 * v), 144 + 31 * v),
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
    sphere(e, (0.077, 0.078, 0.081), flesh, 13)
    b.bone = "Forearm" + s
    along = (w - e).normalized()
    cross = along.cross(Z).normalized()
    depth = along.cross(cross)

    def forearm(t, v):
        u = t * tau
        r = 0.072 - 0.038 * v + 0.009 * sin(pi * v) + 0.002 * sin(4 * u + v)
        return e.lerp(w, v) + r * (cross * sin(u) + depth * cos(u))

    cloth(forearm, 28, 17, front, lambda t, v: px(247 + 79 * v, 222 + 8 * sin(t * tau)))
    for j in range(3):
        tube(
            lambda t: forearm(t, 0.09 * j + 0.029 * sin(t * tau * 4 + j)),
            0.0175,
            linen if j != 1 else hemp,
            27,
        )
    loop(w, depth * 0.031, cross * 0.036, 0.0056, worn, 27)
    b.bone = "Hand" + s
    sphere(w, (0.034, 0.037, 0.033), flesh, 14)
    rows = digits[side]
    palm = w.lerp(rows[2][0], 0.606)
    sphere(palm, (0.048, 0.045, 0.042), flesh, 17)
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
# Hand-beaten copper skillet. Leave the lid openwork all the way
# through. Bridge each round vent to its four curved patch edges.
copper = material("Seasoned copper", (0.151, 0.069, 0.032))
copper.metallic = 0.582
rimMetal = material("Old pewter", (0.106, 0.079, 0.063))
rimMetal.metallic = 0.627
b.bone = "Implement"


def bowl(t, v):
    a = t * tau
    r = 0.107 + 0.091 * sin(pi * v * 0.5)
    return pan + V((r * sin(a), -r * cos(a), -0.136 + 0.136 * v))


cloth(bowl, 58, 17, front, lambda t, v: px(435 + 22 * sin(t * tau), 226 - 14 * v))
b.grid("Skillet base", lambda t, v: bowl(t, 0).lerp(pan - Z * 0.136, v), 55, 4, copper)
for i in (0, 1):
    tube(lambda t: bowl(t, i), 0.009, brass if i == 0 else rimMetal, 57)
for j in range(12):
    mushroom(
        pan + V((0.131 * sin(j * 2.4), 0.104 * cos(j * 2.4), -0.109)),
        V((0.017 * sin(j), 0.013 * cos(j), 0.079 + 0.021 * cos(j * 4))),
        0.039,
    )
sphere(pan - Z * 0.079, (0.175, 0.171, 0.071), copper, 29)
handle = (grip - pan + Z * 0.047).normalized()
tube(
    lambda t: grip + handle * (0.111 - 0.326 * t),
    lambda t: 0.022 + 0.005 * cos(t * tau * 2),
    iron,
    19,
)
for j in range(6):
    loop(grip + handle * (0.09 - 0.031 * j), Y * 0.026, Z * 0.026, 0.0035, worn, 21)
loop(grip + handle * 0.141, handle * 0.028, Y * 0.022, 0.0058, brass, 23)
for side in (-1, 1):
    tube(
        lambda t: grip + handle * (-0.097 - 0.097 * t) + Y * 0.069 * t * side,
        0.013,
        iron,
        9,
    )
    sphere(grip + handle * (-0.173) + Y * 0.067 * side, (0.011,) * 3, brass, 9)
b.bone = "Lid"


def lid(t, v):
    a = t * tau
    return pan + V(
        (0.191 * v * sin(a), -0.191 * v * cos(a), 0.011 + 0.091 * (1 - v * v))
    )


b.grid("Crown", lambda t, v: lid(t, 0.269 * v), 53, 6, copper)
for i, n in enumerate((10, 16, 23)):
    lo = 0.269 + 0.221 * i
    for j in range(n):

        def ringplate(t, v):
            a = t * tau
            d = max(abs(sin(a)), abs(cos(a)))
            x = 0.5 + sin(a) * (0.151 * (1 - v) + 0.5 * v / d)
            y = 0.5 + cos(a) * (0.167 * (1 - v) + 0.5 * v / d)
            return lid((j + x) / n, lo + y * 0.221)

        b.grid("Steam vent", ringplate, 16, 3, copper)
        tube(lambda t: ringplate(t, 0), 0.00183, rimMetal, 22)
b.grid("Edge", lambda t, v: lid(t, 0.932 + 0.068 * v), 56, 3, copper)
for v in (0.268, 0.49, 0.711, 0.934, 1):
    tube(lambda t: lid(t, v), 0.0024 if v < 1 else 0.0057, rimMetal, 52)
loop(pan + Z * 0.127, X * 0.037, Z * 0.027, 0.0076, iron, 27)
for sign in (-1, 1):
    sphere(pan + Z * 0.103 + X * sign * 0.023, (0.009,) * 3, brass, 9)
# A folded rag protects the left palm under the hot base.
b.bone = "Support"


def towel(t, v):
    f = ease(v / 0.319)
    return carry + V(
        (
            -0.045 + 0.156 * f + 0.018 * sin(t * 21 + v * 2),
            0.187 * t - 0.102,
            -0.017
            + 0.042 * sin(pi * f)
            - 0.329 * ease((v - 0.214) / 0.786)
            + 0.016 * cos(t * 11 + v)
            + 0.073 * t * v,
        )
    )


cloth(towel, 37, 26, front, lambda t, v: px(465 + 16 * t, 244 + 73 * v))
for j in (0, 1):
    tube(lambda t: towel(j, t), 0.0031, flax, 23)
for k in (0, 1):
    b.grid(
        "Madder stripe",
        lambda t, v: towel(t, 0.688 + 0.068 * k + 0.029 * v) + X * 0.002,
        34,
        4,
        berry,
    )
for j in range(27):
    tube(
        lambda t: towel(j / 27, 1) + V((0.009 * t, 0.001 * t, -0.019 * t)),
        0.00167,
        flax,
        6,
    )
# Alternating warm and cool steam curls with a few ochre caps.
mist = material("Steam", (0.737, 0.642, 0.527))
mist.diffuse_color = (0.737, 0.642, 0.527, 0.561)
for j in range(9):
    b.bone = f"Steam.{j}"
    for i in range(3):

        def curl(t):
            a = (0.863 * t + i / 3 + 0.047 * j) * tau
            r = 0.061 * sin(pi * t) + 0.024
            return pan + V((r * cos(a), r * sin(a), 0.207 * (t - 0.5)))

        tube(curl, lambda t: 0.00084 + 0.0093 * sin(pi * t), mist, 24)
    if j % 3 == 0:
        mushroom(pan - Z * 0.04, V((0.02, 0, 0.066)), 0.044)
finish(body, rig, None)
underCap = set()
for poly in body.data.polygons:
    if body.data.materials[poly.material_index] in curls:
        underCap.update(poly.vertices)
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
    if name == "Head" and v.index in underCap:
        # Keep loose strands near the temples but gather the hair
        # tightly under the cap behind the ears.
        p = v.co - face
        d = p.dot(forward)
        r = p.dot(right)
        z = p.z
        f = (
            ease((0.032 - d) / 0.029)
            * ease((z + 0.094) / 0.037)
            * ease((0.125 - z) / 0.039)
        )
        v.co -= right * (0.214 * f * r)
    if name.startswith("Steam."):
        v.co = pan + (v.co - pan) * 0.085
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
counts = dict(Idle=124, Move=46, Attack=74, Hit=22, Victory=96, Yield=68)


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
    simmer = sin(p) * (name == "Idle")
    nose = beat("Idle", 0.022, 0.276, 0.334, 0.579)
    taste = beat("Idle", 0.341, 0.608, 0.754, 0.94)
    dip = beat("Attack", 0.014, 0.137, 0.179, 0.29)
    draw = beat("Attack", 0.101, 0.274, 0.293, 0.431)
    flip = beat("Attack", 0.246, 0.39, 0.412, 0.579)
    send = beat("Attack", 0.341, 39 / 74, 39 / 74, 0.733)
    vent = beat("Attack", 0.271, 0.424, 0.596, 0.781)
    catch = beat("Attack", 0.542, 0.719, 0.764, 0.882)
    settle = beat("Attack", 0.723, 0.864, 0.891, 0.991)
    recoil = beat("Hit", 0.012, 0.156, 0.202, 0.439)
    guard = beat("Hit", 0.162, 0.421, 0.556, 0.971)
    offer = beat("Victory", 0.029, 0.197, 0.238, 0.423)
    toss = beat("Victory", 0.187, 0.349, 0.409, 0.601)
    bounce = beat("Victory", 0.403, 0.547, 0.577, 0.711)
    lift = beat("Victory", 0.509, 0.729, 0.806, 0.945)
    smile = beat("Victory", 0.706, 0.962)
    close = beat("Yield", 0.007, 0.365)
    lower = beat("Yield", 0.211, 0.937)
    # The shifting weight drives the hips. Torso and head lead the
    # pan into the scoop and follow the rising steam in recovery.
    shift = V(
        (
            0.044 * pace
            - 0.032 * nose
            + 0.021 * taste
            - 0.069 * dip
            + 0.127 * draw
            - 0.073 * flip
            - 0.055 * send
            + 0.067 * catch
            - 0.067 * settle
            - 0.092 * recoil
            + 0.053 * guard
            - 0.054 * offer
            + 0.089 * toss
            - 0.068 * bounce
            + 0.031 * lift
            - 0.041 * smile
            - 0.037 * close
            + 0.064 * lower,
            0.013 * simmer
            + 0.018 * nose
            - 0.021 * taste
            - 0.058 * dip
            + 0.091 * draw
            - 0.116 * flip
            - 0.179 * send
            + 0.018 * catch
            - 0.047 * settle
            + 0.124 * recoil
            - 0.073 * guard
            - 0.108 * offer
            + 0.071 * toss
            - 0.073 * bounce
            + 0.036 * lift
            - 0.051 * smile
            + 0.066 * close
            - 0.183 * lower,
            -0.031 * pace**2
            + 0.008 * simmer
            - 0.022 * nose
            - 0.009 * taste
            - 0.072 * dip
            - 0.042 * draw
            - 0.019 * flip
            - 0.091 * send
            - 0.062 * catch
            - 0.033 * settle
            - 0.081 * recoil
            - 0.139 * guard
            - 0.047 * offer
            + 0.003 * toss
            - 0.059 * bounce
            + 0.015 * lift
            - 0.027 * smile
            - 0.049 * close
            - 0.149 * lower,
        )
    )
    yaw = (
        -0.169 * pace
        + 0.213 * nose
        - 0.314 * taste
        - 0.371 * dip
        + 0.416 * draw
        - 0.273 * flip
        - 0.103 * send
        + 0.363 * catch
        - 0.217 * settle
        - 0.297 * recoil
        + 0.229 * guard
        - 0.31 * offer
        + 0.239 * toss
        - 0.237 * bounce
        + 0.194 * lift
        - 0.219 * smile
        + 0.234 * close
        - 0.437 * lower
    )
    pitch = (
        0.076 * pace**2
        + 0.024 * simmer
        + 0.118 * nose
        - 0.094 * taste
        + 0.163 * dip
        - 0.164 * draw
        + 0.094 * flip
        + 0.207 * send
        - 0.161 * catch
        + 0.126 * settle
        - 0.267 * recoil
        + 0.311 * guard
        + 0.194 * offer
        - 0.187 * toss
        + 0.153 * bounce
        - 0.246 * lift
        + 0.171 * smile
        - 0.113 * close
        + 0.48 * lower
    )
    sideRoll = (
        0.063 * pace
        - 0.091 * nose
        + 0.082 * taste
        - 0.153 * dip
        + 0.129 * draw
        - 0.084 * flip
        - 0.081 * send
        + 0.158 * catch
        - 0.134 * settle
        - 0.173 * recoil
        + 0.181 * guard
        - 0.143 * offer
        + 0.096 * toss
        - 0.114 * bounce
        + 0.123 * lift
        - 0.131 * smile
        - 0.107 * close
        + 0.164 * lower
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, sideRoll)
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.741 * yaw
            + 0.287 * nose
            - 0.338 * taste
            - 0.164 * dip
            + 0.107 * draw
            - 0.271 * flip
            - 0.134 * send
            + 0.279 * catch
            + 0.126 * settle
            - 0.408 * recoil
            + 0.307 * guard
            - 0.214 * offer
            + 0.134 * toss
            + 0.184 * bounce
            + 0.146 * lift
            - 0.216 * smile
            + 0.148 * close
            + 0.267 * lower,
        )
        @ Q(
            X,
            0.047 * pace
            - 0.033 * simmer
            + 0.464 * nose
            - 0.133 * taste
            + 0.142 * dip
            + 0.067 * draw
            + 0.178 * flip
            - 0.219 * send
            + 0.137 * catch
            + 0.328 * settle
            - 0.173 * recoil
            + 0.292 * guard
            + 0.133 * offer
            - 0.261 * toss
            + 0.231 * bounce
            - 0.174 * lift
            + 0.141 * smile
            + 0.189 * close
            + 0.178 * lower,
        )
        @ Q(
            Y,
            -sideRoll
            - 0.166 * nose
            + 0.104 * taste
            + 0.105 * flip
            + 0.137 * catch
            + 0.188 * recoil
            - 0.173 * guard
            + 0.108 * offer
            - 0.139 * bounce
            + 0.132 * smile
            - 0.104 * lower,
        ),
    )
    sway = (
        0.211 * pace
        - 0.021 * simmer
        + 0.133 * nose
        - 0.153 * taste
        - 0.193 * dip
        + 0.251 * draw
        - 0.237 * flip
        - 0.119 * send
        + 0.248 * catch
        - 0.174 * settle
        - 0.234 * recoil
        + 0.193 * guard
        - 0.174 * offer
        + 0.231 * toss
        - 0.217 * bounce
        + 0.149 * lift
        - 0.142 * smile
        + 0.154 * close
        - 0.231 * lower
    )
    swing = (
        -0.213 * abs(pace)
        - 0.094 * nose
        - 0.094 * dip
        - 0.123 * draw
        - 0.285 * flip
        - 0.154 * send
        - 0.146 * catch
        - 0.107 * settle
        - 0.237 * recoil
        - 0.164 * guard
        - 0.181 * offer
        - 0.139 * toss
        - 0.159 * bounce
        - 0.084 * lift
        - 0.193 * smile
        - 0.221 * lower
    )
    key("Pouch", Q(Y, sway * 0.841) @ Q(X, swing * 0.768))
    key("Sieve", Q(X, swing) @ Q(Y, -0.771 * sway))
    key("Ladle", Q(Y, -0.936 * sway) @ Q(X, 1.357 * swing))
    key("Apron", Q(Y, 0.198 * sway) @ Q(X, 0.803 * swing), Z * 0.134 * lower)
    goal = pan + V(
        (
            0.066 * pace
            - 0.053 * nose
            + 0.047 * taste
            - 0.239 * dip
            + 0.087 * draw
            - 0.193 * flip
            - 0.169 * send
            + 0.119 * catch
            - 0.151 * settle
            - 0.179 * recoil
            + 0.07 * guard
            - 0.28 * offer
            + 0.037 * toss
            - 0.169 * bounce
            - 0.108 * lift
            + 0.026 * smile
            - 0.179 * close
            + 0.061 * lower,
            -0.031 * abs(pace)
            + 0.023 * simmer
            - 0.022 * nose
            - 0.04 * taste
            - 0.035 * dip
            + 0.013 * draw
            - 0.108 * flip
            - 0.178 * send
            - 0.067 * catch
            - 0.033 * settle
            - 0.054 * recoil
            + 0.011 * guard
            - 0.163 * offer
            - 0.057 * toss
            - 0.036 * bounce
            - 0.149 * lift
            - 0.062 * smile
            - 0.036 * close
            - 0.181 * lower,
            0.048 * pace**2
            + 0.021 * simmer
            + 0.101 * nose
            + 0.034 * taste
            - 0.066 * dip
            + 0.102 * draw
            + 0.16 * flip
            + 0.038 * send
            + 0.17 * catch
            - 0.043 * settle
            + 0.14 * recoil
            + 0.027 * guard
            + 0.083 * offer
            + 0.311 * toss
            - 0.063 * bounce
            + 0.396 * lift
            + 0.037 * smile
            + 0.042 * close
            - 0.153 * lower,
        )
    )
    # Solve the feasible region of both wrists together. Neither
    # support can slide on the skillet, even at full extension.
    orient = (
        spine.inverted()
        @ Q(
            Z,
            yaw * 0.714
            + 0.142 * pace
            - 0.177 * nose
            + 0.149 * taste
            - 0.133 * dip
            + 0.133 * draw
            - 0.273 * flip
            + 0.171 * send
            + 0.114 * catch
            - 0.164 * settle
            - 0.277 * recoil
            + 0.124 * guard
            - 0.167 * offer
            + 0.123 * toss
            - 0.157 * bounce
            + 0.134 * lift
            - 0.163 * smile
            + 0.137 * close
            - 0.324 * lower,
        )
        @ Q(
            Y,
            0.097 * pace
            + 0.071 * nose
            - 0.136 * taste
            + 0.154 * dip
            - 0.169 * draw
            + 0.212 * flip
            - 0.096 * send
            - 0.174 * catch
            + 0.117 * settle
            + 0.261 * recoil
            - 0.192 * guard
            + 0.119 * offer
            - 0.247 * toss
            + 0.199 * bounce
            - 0.084 * lift
            + 0.119 * smile
            + 0.078 * close
            - 0.167 * lower,
        )
        @ Q(
            X,
            0.027 * pace
            - 0.027 * simmer
            - 0.073 * nose
            + 0.051 * taste
            + 0.076 * dip
            - 0.169 * draw
            - 0.316 * flip
            + 0.477 * send
            - 0.264 * catch
            + 0.103 * settle
            + 0.21 * recoil
            - 0.183 * guard
            + 0.143 * offer
            - 0.251 * toss
            + 0.146 * bounce
            - 0.176 * lift
            + 0.131 * smile
            - 0.133 * close
            + 0.121 * lower,
        )
    )
    for i in range(6):
        for a, e, w, c in arms.values():
            d = goal + orient @ (w - pan) - a
            goal -= d.normalized() * max(
                0, d.length - (a - e).length - (w - e).length + 0.006
            )
    for side in (-1, 1):
        s = "." + str(side)
        a, k, h = legs[s]
        step = beat("Attack", 0.14, 0.365, 0.608, 0.871) if side < 0 else 0
        target = (
            h
            + Y * (0.119 * side * cos(p) * walk - 0.261 * step)
            + Z * (0.083 * max(0, side * pace) ** 2 + 0.419 * step * (1 - step))
        )
        upper, shin, ext = solve(a, k, h, target - a - shift)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ shin)
        key("Foot" + s, shin.inverted())
        key(
            "Hem" + s,
            Q(
                X,
                0.182 * side * cos(p) * walk
                - 0.287 * step
                - 0.057 * dip
                + 0.159 * send
                - 0.089 * catch
                - 0.094 * recoil
                - 0.097 * guard
                - 0.147 * offer
                - 0.168 * lower,
            )
            @ Q(
                Y,
                -side
                * (
                    0.053 * abs(pace)
                    + 0.066 * dip
                    + 0.091 * draw
                    + 0.11 * send
                    + 0.078 * catch
                    + 0.096 * guard
                    + 0.081 * bounce
                    + 0.168 * lower
                ),
            ),
            Z * 0.096 * lower,
        )
        a, e, w, c = arms[side]
        upper, fore, ext = solve(a, e, w, goal + orient @ (w - pan) - a)
        key("Arm" + s, upper, ext)
        key("Forearm" + s, upper.inverted() @ fore)
        key("Hand" + s, fore.inverted() @ orient)
        for j, label in enumerate(names):
            key(label + s, Q(X, side * (0.019 + 0.013 * j) * sway))
    key("Implement")
    key("Support")
    vessel = spine @ orient
    key(
        "Towel",
        vessel.inverted()
        @ Q(Y, -0.731 * sway + 0.181 * vent)
        @ Q(
            X,
            0.173 * pace
            + 0.172 * dip
            - 0.316 * draw
            + 0.267 * flip
            + 0.271 * send
            - 0.25 * catch
            + 0.16 * settle
            - 0.296 * recoil
            + 0.166 * guard
            + 0.22 * offer
            - 0.341 * toss
            + 0.148 * lift
            + 0.209 * lower,
        ),
    )
    key(
        "Lid",
        Q(
            X,
            -0.019 * abs(pace)
            - 0.068 * nose
            - 0.149 * taste
            - 0.197 * dip
            - 0.063 * draw
            - 1.226 * vent
            - 0.107 * settle
            - 0.316 * recoil
            - 0.066 * offer
            - 0.502 * toss
            - 0.132 * bounce
            - 0.417 * lift,
        ),
    )
    origin = hip + shift + spine @ (goal - hip)
    for i in range(9):
        lag = 0.0141 * i
        release = beat("Attack", 0.327 + lag, 39 / 74 + lag, 39 / 74 + lag, 0.776 + lag)
        life = beat("Attack", 0.322 + lag, 0.449 + lag, 0.547 + lag, 0.719 + lag)
        steam = beat("Victory", 0.251 + lag, 0.326 + lag, 0.393 + lag, 0.512 + lag)
        arc = V((0.122 * sin(2.518 * i), 0, 0.149 * sin(i * 2.417)))
        pos = origin.lerp(
            V((0, -1.58 + 0.061 * i, 1.31)) + arc, release
        ) + Z * 0.199 * sin(pi * release)
        if name == "Attack" and t > 39 / 74 + lag:
            fade = ease((t - 39 / 74 - lag) / 0.194)
            pos = (
                V((0, -1.58 + 0.061 * i, 1.31))
                + arc
                + V((-0.144 * fade, 0.13 * fade, 0.41 * fade))
            )
            pos = pos.lerp(origin, ease((t - 0.724 - lag) / 0.149))
        if steam:
            pos = (
                origin + V((0.167 * sin(2.399 * i), -0.163, 0.473 + 0.019 * i)) * steam
            )
        q = Q(Z, release * 4.167 + steam * 3.281) @ Q(
            X, 0.781 * release + 0.496 * steam
        )
        label = f"Steam.{i}"
        key(label, vessel.inverted() @ q, vessel.inverted() @ (pos - origin))
        bone = rig.pose.bones[label]
        bone.scale = V((1, 1, 1)) * max(
            0.001, (life * (1.09 - 0.033 * i) + steam * 0.631) / 0.085
        )
        bone.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
