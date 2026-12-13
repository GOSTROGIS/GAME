"""Mera Glade, cold tea carrier. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
import bmesh
from pathlib import Path
from math import sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/mera_glade"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Mera Glade" and len(body.data.vertices) > 0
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
    ankle = V((side * 0.173, -side * -0.067, 0.13))
    start = hip + X * 0.109 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.121
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)


arms = {}
names = ["Thumb", "Index", "Middle", "Ring", "Little"]
digits = {}


# A shallow yoke across the shoulder blades keeps both wrists at
# the painted height and carries the kettle on a single pivot.
def yoke(x):
    return V(
        (x, 0.069 - 0.228 * abs(x), 1.578 - 0.127 * abs(x) - 0.041 * abs(sin(3 * x)))
    )


grips = {}
tugs = {}
for side in (-1, 1):
    s = "." + str(side)
    a = V((side * 0.171, 0.006, 1.463))
    e = V((side * 0.314, -0.077, 1.206))
    g = yoke(0.354 * side)
    w = g + V((side * 0.042, 0.003, -0.084))
    rows = [
        [
            g + V((side * x, y, z))
            for x, y, z in [
                (-0.027, 0.014, -0.046),
                (-0.041, -0.014, -0.031),
                (-0.036, -0.031, -0.011),
                (-0.017, -0.026, 0.008),
            ]
        ]
    ]
    for i in range(4):
        rows.append(
            [
                g
                + V(
                    (
                        side * (-0.031 + 0.021 * i - 0.006 * t),
                        0.017 + 0.023 * sin(t * tau) - 0.048 * t,
                        -0.041 + 0.072 * sin(t * pi * 0.792),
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
    joint("Hem" + s, hip + X * 0.101 * side, hip + X * 0.294 * side - Z * 0.651, "Root")
    grips[side] = g
    tugs[side] = "Implement" if side > 0 else "Left grip"
    joint(tugs[side], g, g + X * 0.079, "Hand" + s)
pivot = yoke(0.511)
base = pivot - Z * 0.701
tap = base + V((0.047, -0.239, 0.011))
joint("Kettle", pivot, base, "Implement")
joint("Cup", tap, tap - Z * 0.146, "Kettle")
joint("Stopcock", tap + Z * 0.077, tap, "Kettle")
joint("Tassels", yoke(-0.482), yoke(-0.482) - Z * 0.533, "Implement")
joint("Herbs", V((-0.168, -0.147, 1.126)), V((-0.21, -0.241, 0.879)), "Root")
joint("Shawl", V((0, 0.156, 1.431)), V((0, 0.287, 0.61)), "Spine")
joint("Tie", V((-0.028, 0.122, 1.673)), V((-0.05, 0.172, 1.419)), "Head")
joint("Cascade", hip, hip + Z * 0.065, "Root")
for j in range(9):
    joint(f"Drop.{j}", hip, hip + Z * 0.044, "Root")
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(966)
front = paint("Graven Road", folder / "march-concepts/mera_glade.webp")
back = paint("Cobbles", folder / "march-back-paintings/mera_glade-rear.webp")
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
    if radius(0.5) > 0.013 and not hair:
        b.tube("Cord", fn, radius, mat, n)
        return
    # A separate, lighter cross section for individual stitches and
    # flyaway hair. Transport each section to avoid twisting the seam.
    sides = 4 if radius(0.5) < 0.003 else 5
    if hair:
        sides = 3 if radius(0.5) < 0.0027 else 4
    n = max(3, round((0.394 if hair else 0.619) * n))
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
    d = (v - mid) * 2.476
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x *= 0.983 - 0.131 * ease((-z - 0.038) / 0.041)
    z *= 1.059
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
        "mera_glade",
        rig,
        b,
        front,
        face,
        0.291,
        -0.142,
        1,
        False,
        0.489,
        0.00419,
        landmarks=coords,
    )
for name, rgb, rough in [
    ("Warm sclera", (0.211, 0.138, 0.104), 0.72),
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
    lower = ease((627 * v - 65) / 4.5)
    middle = ease((627 * u - 319) / 12)
    return (
        u + 0.011 * ease((316 - 627 * u) / 12) - 0.0085 * lower * middle,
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
x = 318 - 5 * np.sin(a) * np.cos(r * pi / 2) + 4 * np.sin(5 * v + a) * np.sin(v * pi)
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
    d = 0.291 * f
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


cloth(neck, 60, 31, front, lambda t, v: px(324 + 6 * cos(t * tau + v), 95 - 14 * v))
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
        (0.096 + r) * sin(a) * sin(p),
        (0.109 + r) * cos(a) * sin(p) - 0.014,
        0.013 + (0.126 + r) * cos(p),
    )


b.grid("Hair", lambda t, v: cap(t * tau, v), 43, 17, curls[0])
bun = loc(-0.007, -0.139, -0.016)
for side in (-1, 1):
    for i in range(18):
        u = i / 17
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
            0.0081,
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
    for j in range(16):
        f = j / 15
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
        0.096 + 0.011 * sin(i * 0.122),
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
    for i in range(13):
        p = cap(side * (1.082 + 0.056 * i), 0.732)
        h = loc(side * (0.103 + 0.006 * sin(i)), 0.041 - 0.089 * sin(i), -0.048)
        q = loc(
            side * (0.092 + 0.012 * cos(i * 3)),
            0.039 - 0.083 * i / 18,
            -0.052 - 0.019 * cos(i),
        )
        lock(
            lambda t: arc(p, h, q, t)
            + right * 0.009 * sin(14 * t + i * 0.337)
            + forward * 0.008 * cos(13 * t + 0.514 * i),
            0.0081,
            i % 4,
            32,
        )
sphere(bun, (0.076, 0.066, 0.059), curls[1], 18)
for i in range(19):
    a = i * tau / 19
    d = up * cos(a) + right * sin(a)

    def twist(t):
        return (
            bun
            + d * (0.079 * sin(pi * t) + 0.008 * sin(16 * t + a * 4))
            + forward * 0.061 * cos(pi * t)
            + (0.016 * sin(9 * t + a)) * (right * cos(a) - up * sin(a))
        )

    tube(twist, 0.0097, curls[i % 3], 28)
    lock(lambda t: twist(t) + d * 0.006, 0.0043, 1 + i % 4, 32)
for side in (-1, 1):
    for i in range(18):
        f = i / 17
        p = cap(side * (0.051 + 0.347 * f), 0.723)
        q = loc(side * (0.069 + 0.036 * f), 0.128 - 0.071 * f, 0.128 - 0.064 * f)
        end = loc(
            side * (0.087 + 0.027 * f), 0.028 - 0.084 * f, -0.059 + 0.037 * sin(i)
        )
        lock(
            lambda t: arc(p, q, end, t)
            + right * 0.009 * sin(16 * t + 0.617 * i)
            + up * 0.006 * cos(14 * t + i * 0.886),
            0.0082,
            i % 4,
            28,
        )
for j in range(18):
    p = cap(0.081 * j, 0.651)
    q = loc(0.067, 0.016, 0.176 + 0.017 * sin(j))
    r = loc(0.087, -0.072, -0.074 + 0.056 * sin(j * 0.12))
    lock(
        lambda t: arc(p, q, r, t)
        + right * 0.009 * sin(14 * t + 1.037 * j)
        + up * 0.011 * cos(16 * t + j),
        0.0089,
        j % 3,
        31,
    )
b.bone = "Tie"
for side in (-1, 1):

    def pennant(t, v):
        return bun + V(
            (
                0.026 * side + 0.038 * side * v + 0.027 * t - 0.022,
                0.041 + 0.054 * v + 0.012 * sin(7 * v),
                0.012 - v * (0.189 + 0.052 * side + 0.022 * t),
            )
        )

    cloth(pennant, 9, 21, back, lambda t, v: px(321 + 5 * t, 96 + 17 * v))
    tube(lambda t: pennant(1, t), 0.0024, berry, 19)
loop(bun + Y * 0.044, X * 0.051, Z * 0.044, 0.0061, dye, 24)
b.bone = "Head"
# Pull the crown into the low bun, letting a handful of curls
# escape the ribbon beside each ear.
for i in range(36):
    f = i / 35
    a = cap((f - 0.5) * 1.88, 0.834)
    mid = loc((f - 0.5) * 0.157, -0.043, 0.143 - 0.042 * (2 * f - 1) ** 2)
    q = loc(0.172 * (f - 0.5), 0.102, 0.174 - 0.052 * (2 * f - 1) ** 2)
    h = loc(0.176 * (f - 0.5), -0.141, 0.116)

    def crown(t):
        p = arc(a, q, mid, 2 * t) if t < 0.5 else arc(mid, h, bun, 2 * t - 1)
        return (
            p
            + up * 0.007 * cos(21 * t + i * 2.67)
            + right * 0.011 * sin(13 * t + i * 0.479)
        )

    lock(crown, 0.0118, i % 4, 32)
    if i % 3 == 0:
        tube(lambda t: crown(t) + up * 0.006, 0.0014, curls[4], 39)
for side in (-1, 1):
    for i in range(14):
        p = cap(side * (0.123 + 0.062 * i), 0.891)
        q = loc(side * (0.09 + 0.036 * i / 13), 0.138 - 0.067 * i / 13, 0.11)
        r = loc(
            side * (0.121 + 0.015 * sin(i)),
            0.023 + 0.022 * sin(i * 3),
            -0.041 + 0.026 * sin(i * 0.781),
        )
        lock(
            lambda t: arc(p, q, r, t)
            + 0.009 * (up * cos(t * 14 + i) + right * sin(t * 16 + i)),
            0.0054,
            i % 4,
            29,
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
                w * sin(t * tau) + 0.181 * side * d * cos(t * tau),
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
            (357 if side > 0 else 266) + 9 * sin(t * tau),
            (576 if side > 0 else 571) - 26 * v,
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
            0.056
            + 0.034 * v
            + 0.008 * cos(7 * a + v * 4)
            + 0.008 * cos(v * 29 + 4 * sin(a)) * (1 - v)
        )
        return p + V((r * sin(a), -(r + 0.003) * cos(a), 0.017 * sin(a * 3 + v * 8)))

    cloth(
        boot,
        33,
        19,
        back,
        lambda t, v: px((273 if side > 0 else 348) + 8 * sin(t * tau), (571 - 51 * v)),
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
        (1.266, 0.148, 0.126),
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
            (w * 0.87 + r) * sin(a),
            -(d * 0.811 + r) * cos(a),
            z + 0.005 * cos(4 * a - 7 * v),
        )
    )


cloth(
    lambda t, v: blouse(t * tau, v),
    86,
    10,
    front,
    lambda t, v: px(277 + 10 * sin(6 * tau * t + v * 2), 166 - 21 * v),
)
b.grid("Liner", lambda t, v: blouse(t * tau, 0).lerp(hip, v), 86, 4, knot)
b.grid(
    "Collar return",
    lambda t, v: blouse(t * tau, 1).lerp(V((0, 0, 1.527)), v),
    86,
    4,
    strap,
)


# Three pieced, laced vest. The short front corners turn out above
# the apron tie, with an alternating row of dull brass buttons.
def vest(a, v):
    r = (
        0.179
        - 0.043 * sin(1.77 * pi * v)
        + 0.018 * v
        - 0.127 * v**5
        + 0.006 * sin(16 * v + 4 * a)
    )
    return V(
        (
            (r + 0.025) * sin(a),
            -r * cos(a),
            1.092
            + 0.444 * v
            - 0.059 * cos(6 * a) * (1 - v) ** 3
            - 0.057 * max(0, cos(a)) ** 5 * v**4,
        )
    )


for j, (start, stop, u) in enumerate(
    [
        (-1.852, -0.263, 274),
        (-0.263, 0.322, 320),
        (0.322, pi + 0.286, 383),
        (pi + 0.286, tau - 1.852, 387),
    ]
):

    def panel(t, v):
        return vest(start + (stop - start) * t, v)

    cloth(panel, 26, 21, front, lambda t, v: px(u + 8 * sin(t * tau + v), 174 - 29 * v))
    for i in (0, 1):
        tube(lambda t: panel(i, t), 0.0038, worn, 21)
        tube(lambda t: panel(t, i), 0.0049, knot, 27)
    if j == 1:
        for i in range(6):
            p = panel(0.924, 0.117 + 0.121 * i) - Y * 0.008
            sphere(p, (0.009,) * 3, brass, 9)
            sphere(p - Y * 0.007, (0.003,) * 3, iron, 7)
b.bone = "Hem.1"


def skirt(a, v, d, offset):
    r = (
        0.183
        + 0.137 * v
        + 0.016 * sin(14 * a + v * 3)
        + 0.011 * cos(12 * a + 5 * v)
        + offset
    )
    return V(
        (
            r * sin(a),
            -(r - 0.026 * v) * cos(a) + 0.009 * v,
            1.123 - v * d + 0.018 * sin(8 * a + v),
        )
    )


cloth(
    lambda t, v: skirt(t * tau, v, 0.813, 0.006),
    83,
    19,
    back,
    lambda t, v: px(308 + 23 * sin(t * tau * 4), 402 + 48 * v),
)
for j in range(15):

    def fall(t, v):
        a = tau * (j + t * 1.216) / 15 + 0.124 * sin(pi * v)
        return skirt(
            a,
            v,
            0.691 + 0.036 * sin(j * 4) + 0.014 * sin(t * 6) + 0.066 * t,
            0.017 + 0.019 * t + 0.024 * v,
        )

    cloth(fall, 13, 14, back, lambda t, v: px(286 + 23 * t, 413 + 73 * v))
    tube(lambda t: fall(t, 1), 0.0021, worn, 15)
    for k in range(7):
        tube(
            lambda t: fall(k / 7, 1) - Z * t * (0.016 + 0.029 * sin(13 * k) ** 2),
            0.00146,
            hemp,
            5,
        )
for j in range(9):

    def kirtle(t, v):
        a = -2.921 + 0.614 * (j + t * 1.193) - 0.31 * sin(v * 1.921)
        return skirt(
            a,
            v,
            0.453 + 0.181 * sin(a * 2 + 0.616) ** 2 + 0.061 * t + 0.022 * sin(t * 29),
            0.061 + 0.022 * t + 0.011 * v,
        )

    cloth(
        kirtle,
        21,
        16,
        back,
        lambda t, v: px((324 if j % 3 else 294) + 15 * t, 334 + 89 * v),
    )
    tube(lambda t: kirtle(1, t), 0.0032, knot, 21)
    for k in range(23):
        tube(
            lambda t: kirtle(k / 23, 1)
            + V((0.004 * cos(t * 8 + k), 0.007 * t, -0.029 * t * sin(k * 17) ** 2)),
            0.00186,
            hemp,
            7,
        )
b.bone = "Root"
for i in range(2):

    def belt(t, v):
        a = t * tau
        return V(
            (
                (0.211 + 0.058 * v + 0.02 * i) * sin(a),
                -(0.175 + 0.087 * v + 0.018 * i) * cos(a),
                1.177 - 0.084 * v + 0.061 * i * sin(a) - 0.032 * i,
            )
        )

    cloth(belt, 63, 9, back, lambda t, v: px(329 + 14 * sin(2 * tau * t), 221 + 9 * v))
    for k in (0, 1):
        tube(lambda t: belt(t, k), 0.0059, night, 58)
    loop(
        belt(0.026 - 0.083 * i, 0.421) - Y * 0.014,
        X * 0.027,
        Z * 0.022,
        0.0039,
        brass,
        18,
    )
    for j in range(23):
        sphere(belt(j / 23, 0.38), (0.0048,) * 3, brass, 8)
b.bone = "Herbs"
# Two stalks of dried meadow mint and the little canvas spice bag.
sage = material("Dry sage", (0.145, 0.117, 0.051))
golden = material("Seed", (0.316, 0.201, 0.077))


def spice(t, v):
    a = t * tau
    r = 0.047 + 0.052 * sin(pi * v) ** 0.86 + 0.008 * sin(a * 7 + v * 3)
    return V(
        (
            -0.174 + r * sin(a) - 0.045 * v,
            -0.18 - 0.779 * r * cos(a) - 0.061 * v,
            1.106 - 0.234 * v + 0.011 * sin(3 * a),
        )
    )


cloth(spice, 37, 17, front, lambda t, v: px(241 + 13 * sin(t * tau), 296 + 34 * v))
for k in (0, 1):
    b.grid(
        "Round",
        lambda t, v: spice(t, k).lerp((spice(0.25, k) + spice(0.75, k)) * 0.5, v),
        37,
        4,
        knot,
    )
    tube(lambda t: spice(t, k), 0.0047, hemp, 33)
for k in range(3):
    tube(lambda t: spice(t, 0.014 * k), 0.0044, strap, 29)
for i in range(6):
    p = V((-0.179 + 0.021 * sin(i), -0.203 + 0.017 * cos(i), 1.083))
    q = p + V(
        (0.151 * (i / 5 - 0.5), -0.058 - 0.021 * sin(i * 2), 0.148 + 0.053 * sin(i * 4))
    )
    tube(lambda t: p.lerp(q, t), 0.0034, sage, 9)
    for j in range(7):
        p0 = p.lerp(q, 0.191 + 0.112 * j)
        for k in (-1, 1):
            end = p0 + V((0.041 * k, 0.014 * sin(i + j), 0.027))
            b.grid(
                "Leaf",
                lambda t, v: p0.lerp(end, t)
                + V(
                    (
                        0,
                        0.011 * sin(v * tau) * sin(pi * t),
                        0.008 * cos(v * tau) * sin(pi * t),
                    )
                ),
                6,
                4,
                sage,
            )
            sphere(end, (0.004, 0.003, 0.007), golden, 7)
b.bone = "Spine"
navy = material("Indigo", (0.015, 0.021, 0.038))
edge = material("Faded indigo", (0.029, 0.035, 0.058))


def wrap(t, v):
    a = t * tau
    r = 0.087 + 0.172 * v + 0.007 * sin(7 * a + v * 5) + 0.014 * sin(22 * v + 2 * a)
    return V(
        (
            (r + 0.023 * v) * sin(a),
            -0.016 - r * cos(a),
            1.588
            - 0.173 * v
            - 0.034 * cos(a)
            - 0.141 * v * cos(a) ** 4
            + 0.009 * sin(2 * a + v * 4),
        )
    )


cloth(wrap, 61, 24, back, lambda t, v: px(327 + 15 * sin(t * tau + v), 114 + 64 * v))
b.grid("Collar", lambda t, v: wrap(t, 0).lerp(V((0, -0.011, 1.56)), v), 61, 4, navy)
b.grid("Underside", lambda t, v: wrap(t, 1).lerp(V((0, 0, 1.367)), v), 61, 4, navy)
for j in range(4):

    def band(t, v):
        a = t * tau
        return wrap(
            t, 0.016 + 0.218 * j + 0.315 * v + 0.061 * sin(a * 3 + v * 2 + j)
        ) + V((0.043 * sin(a), -0.041 * cos(a), 0.021 * sin(a + j + v * 3)))

    cloth(
        band,
        54,
        9,
        front,
        lambda t, v: px(299 + 17 * sin(t * tau + v), 121 + 4 * v + 11 * j),
    )
    tube(lambda t: band(t, 0), 0.007, navy, 59)
    b.grid(
        "Inside",
        lambda t, v: band(t, 0).lerp(wrap(t, 0.142 + 0.22 * j), v),
        54,
        3,
        edge,
    )
    if j == 3:
        for k in range(68):
            p = band(k / 68, 1)
            tube(
                lambda t: p
                + V(
                    (
                        0.007 * sin(13 * t + k),
                        0.004 * cos(11 * t + k),
                        -0.071 * t * sin(k) ** 2,
                    )
                ),
                0.0039,
                edge if k % 2 else navy,
                13,
            )
b.bone = "Shawl"
# Weave indigo diamonds down each pleat with a faded guard stripe
# where the lower return folds double.
navyweave = back.copy()
navyweave.name = "Midnight damask"
# Lay a continuous field of sun-faded diagonal twill across the panels.
# The high side of each fold wears through first, especially at the hem.
n = 768
loom = bpy.data.images.new("Diamond twill", n, n, alpha=False)
v, u = np.mgrid[:n, :n]
x = u / n
h = 1 - v / n
grain = np.random.default_rng(129)
a = pi * (0.518 + 0.969 * x)
crest = np.clip(
    0.47 + 0.43 * np.sin(15 * a + 3 * h) + 0.27 * np.cos(9 * a + 5 * h), 0, 1
)
cloud = sum(
    np.sin(u * f + np.cos(v * f * 0.75) + 0.4 * np.sin(v * f * 2.4))
    * np.sin(v * f * 0.61 + np.cos(u * f * 0.24))
    for f in [0.058, 0.17, 0.291, 0.53]
)
nap = np.clip(
    crest**1.7 * (0.55 + 0.21 * cloud + 0.15 * np.sin(36 * x - 12 * h))
    + 0.17 * cloud
    + 0.34 * h**5,
    0,
    1,
)
thread = np.cos(2.8 * u + 0.5 * v) * np.sin(2.6 * v - 0.31 * u)
dye = grain.normal(1, 0.132, u.shape) + 0.105 * thread
diamond = np.abs(np.sin(u * pi / 23 + np.sin(v * 0.03))) + np.abs(np.sin(v * pi / 36))
dye += 0.295 * np.exp(-(((diamond - 0.872) / 0.097) ** 2))
dye += 0.56 * np.exp(-(((v - 44) / 3.2) ** 2)) + 0.39 * np.exp(
    -(((v - 51) / 2.13) ** 2)
)
rgba = np.ones((n, n, 4), np.float32)
rgba[:, :, :3] = np.clip(
    dye[:, :, None]
    * (
        np.array([0.084, 0.098, 0.154])
        + nap[:, :, None] * np.array([0.132, 0.123, 0.126])
    ),
    0,
    1,
)
loom.pixels.foreach_set(rgba.ravel())
loom.update()
loom.pack()
next(n for n in navyweave.node_tree.nodes if n.type == "TEX_IMAGE").image = loom


def cloak(t, v):
    a = pi * (0.518 + 0.969 * t)
    # Draw the cape under the shoulder wrap. Damp the pleats around
    # the gathered neckline to keep their open ends under the fold.
    fall = ease(v / 0.316)
    r = (
        0.142
        + 0.144 * v
        + 0.084 * fall
        + 0.018 * sin(pi * v) ** 2
        + 0.018 * sin(2 * pi * v) ** 2
        + fall
        * (
            0.026 * sin(15 * a + 3 * v)
            + 0.014 * cos(9 * a + 5 * v)
            + 0.004 * sin(27 * a + v * 9)
            + 0.0021 * sin(23 * v + 43 * a)
        )
    )
    return V(
        (
            r * sin(a),
            0.018 - r * cos(a),
            1.476 - v * (0.799 + 0.132 * cos(a * 2) + 0.027 * sin(27 * a)),
        )
    )


b.grid("Indigo back", lambda t, v: cloak(1 - t, v), 101, 34, navy)
pale_indigo = material("Scuffed thread", (0.08, 0.086, 0.116))
fray = random.Random(2017)
for j in range(11):

    def pleat(t, v):
        u = (j + t * 1.167) / 11
        return cloak(u, v) + V(
            (
                0.009 * cos(t * 3),
                0.017 * sin(t * pi) + 0.004 * sin(32 * v + 13 * t + j),
                0.039 * cos(t * 4 + j) * v,
            )
        )

    cloth(
        lambda t, v: pleat(1 - t, v),
        19,
        42,
        navyweave,
        lambda t, v: ((j + 1 - t) / 11, 1 - v),
    )
    # Loose yarns along abrasion lines, split into short, uneven runs.
    for k in range(17):
        x = fray.uniform(0.17, 0.832)
        y = fray.uniform(0.241, 0.956)
        length = fray.uniform(0.009, 0.061)
        for strand in range(2):

            def fuzz(t):
                return pleat(
                    x + 0.013 * strand + 0.023 * sin(4 * t + k), y + length * t
                ) + Y * (0.0016 + 0.003 * sin(pi * t))

            tube(
                fuzz,
                lambda t: 0.00137 * (1 - 0.91 * t),
                pale_indigo if k % 3 == 0 else edge,
                9,
            )
    # Two repaired pulls in the outer weave.
    if j in (3, 7):
        y = 0.417 if j == 3 else 0.731
        for k in range(13):
            w = 0.096 + 0.118 * sin(pi * k / 13)
            tube(
                lambda t: pleat(0.465 + w * (2 * t - 1), y + 0.005 * k + 0.004 * t)
                + Y * 0.0037,
                0.00156,
                pale_indigo if k % 4 else hemp,
                8,
            )
        for k in range(8):
            tube(
                lambda t: pleat(0.361 + 0.031 * k, y - 0.007 + 0.084 * t)
                + Y * (0.0039 + 0.002 * sin(t * 9 * pi)),
                0.00124,
                edge,
                19,
            )
    tube(lambda t: pleat(1, t), 0.0038, edge, 25)
    tube(lambda t: pleat(t, 0.936), 0.0024, edge, 14)
    for k in range(4):
        tube(lambda t: pleat((k + 0.52 * t) / 4, 0.891), 0.0021, edge, 7)
for i in (0, 1):
    tube(lambda t: cloak(i, t), 0.0073, navy, 32)
for j in range(71):
    tube(
        lambda t: cloak(j / 71, 1)
        + V(
            (
                0.007 * sin(9 * t + j),
                0.006 * cos(11 * t + 2 * j),
                -t * (0.025 + 0.052 * sin(j) ** 2),
            )
        ),
        0.0043,
        navy,
        11,
    )
# Rolled sleeves, long linen cuffs.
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
        lambda t, v: px(217 + 6 * sin(t * tau), 178 + 13 * v),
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
        lambda t, v: px(218 + 6 * sin(t * tau + 2 * v), 184 + 22 * v),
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
            0.011,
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

    cloth(forearm, 31, 22, front, lambda t, v: px(447 + 5 * sin(t * tau), 139 - 17 * v))

    def sleeveend(t, v):
        return forearm(t, 0.019 + 0.571 * v) + (
            0.016 + 0.009 * sin(6 * tau * t + v * 4) + 0.008 * sin(13 * v)
        ) * (cross * sin(tau * t) + depth * cos(tau * t))

    cloth(
        sleeveend, 36, 17, back, lambda t, v: px(451 + 6 * sin(t * tau), 176 - 28 * v)
    )
    for i in range(3):
        tube(
            lambda t: sleeveend(t, 0.673 + 0.106 * i + 0.056 * sin(13 * t + i)),
            0.0068,
            knot,
            33,
        )
    for j in range(19):
        tube(lambda t: sleeveend((j + 0.551 * t) / 19, 0.917), 0.0024, hemp, 7)
    b.bone = "Hand" + s
    rows = digits[side]
    sphere(w, (0.027, 0.029, 0.026), flesh, 13)
    palm = w.lerp(rows[2][0], 0.631)
    sphere(palm, (0.04, 0.034, 0.036), flesh, 17)
    for j, path in enumerate(rows):
        b.bone = "Hand" + s
        p = path[0]
        tube(lambda t: w.lerp(p, t), 0.018 if j else 0.017, flesh, 9)
        b.bone = names[j] + s

        def finger(t):
            i = max(0, min(2, int(3 * t)))
            f = t * 3 - i
            r, p, q, u = [path[min(3, max(0, k))] for k in range(i - 1, i + 3)]
            return p.lerp(q, f) + 0.5 * f * (1 - f) * (
                (1 - f) * (p * 2 - r - q) + f * (q * 2 - u - p)
            )

        r = 0.0112 - 0.00061 * j
        tube(finger, lambda t: r * (1 - 0.229 * t + 0.062 * cos(6 * pi * t)), flesh, 17)
        tube(lambda t: finger(0.251 * t), lambda t: r * (1.131 - 0.118 * t), skin, 7)
        sphere(p, (r * 1.147,) * 3, flesh, 9)
        sphere(path[-1], (r * 0.821,) * 3, flesh, 9)
        if j:
            sphere(finger(0.932) + X * (0.005 * side), (0.004, 0.0043, 0.0038), skin, 8)
    b.bone = "Hand" + s
    tube(lambda t: w.lerp(palm, t), lambda t: 0.025 + 0.008 * t, flesh, 13)
    b.bone = "Forearm" + s
    for i in range(3):
        loop(
            w - along * (0.014 + 0.009 * i),
            cross * 0.03,
            depth * 0.032,
            0.0041,
            hemp if i == 1 else knot,
            23,
        )
base = pivot - Z * 0.701
# Ash yoke, leather returns, kettle chains. The entire yoke is
# carried by one hand transform, with the other matched by IK.
b.bone = "Implement"
oak = material("Smoke", (0.094, 0.042, 0.019))
tube(lambda t: yoke(1.123 * (t - 0.5)), 0.024, oak, 41)
for i in range(8):
    a = tau * i / 8
    tube(
        lambda t: yoke(1.123 * (t - 0.5))
        + Y * 0.023 * cos(a)
        + Z * (0.023 * sin(a) + 0.002 * sin(t * 14 + i)),
        0.00171,
        worn,
        26,
    )
for side in (-1, 1):
    sphere(yoke(0.561 * side), (0.01, 0.024, 0.024), wood, 13)
    for x in (0.114, 0.251, 0.481, 0.518):
        p = yoke(side * x)
        for j in (-1, 0, 1):
            loop(
                p + X * 0.009 * j,
                Y * 0.024,
                Z * 0.024,
                0.0056,
                knot if j else brass,
                16,
            )
b.bone = "Tassels"
top = yoke(-0.482)
tube(lambda t: top - Z * 0.331 * t, 0.008, oak, 16)
loop(top - Z * 0.341, X * 0.027, Z * 0.034, 0.005, brass, 19)
for i in range(7):

    def streamer(t, v):
        return top + V(
            (
                0.011 * (i - 3) + 0.014 * sin(v * 8 + i) + 0.026 * t - 0.013,
                0.037 * sin(2.513 * i + v * 6) + 0.014 * cos(t * 3 + v),
                -0.369 - (0.249 + 0.067 * sin(3 * i) + 0.021 * cos(7 * t)) * v,
            )
        )

    cloth(streamer, 9, 19, back, lambda t, v: px(470 + 9 * t, 235 + 61 * v))
    tube(lambda t: streamer(0.041, t), 0.00217, berry, 21)
b.bone = "Kettle"
bronze = material("Brushed brass", (0.283, 0.148, 0.062))
bronze.metallic = 0.765
pewter = material("Pewter", (0.21, 0.171, 0.127))
pewter.metallic = 0.719
matting = material("Wool batting", (0.163, 0.104, 0.072))
for j in (-1, 1):
    p = base + X * j * 0.15 + Z * 0.392
    q = pivot - X * 0.021 * j
    tube(lambda t: p.lerp(q, t), 0.009, oak, 13)
    for k in range(11):
        loop(
            p.lerp(q, k / 11),
            X * 0.011 if k % 2 else Y * 0.011,
            (q - p).normalized() * 0.018,
            0.0037,
            iron if k % 2 else brass,
            12,
        )
    loop(p, X * 0.024, Z * 0.029, 0.0056, bronze)


# Hammered dome, lid, rolled rims and a quilted diamond jacket.
def boiler(t, v):
    a = t * tau
    r, z = [
        (0.04, 0.002),
        (0.119, 0.002),
        (0.144, 0.016),
        (0.151, 0.056),
        (0.151, 0.326),
        (0.144, 0.372),
        (0.143, 0.409),
        (0.129, 0.441),
        (0.089, 0.478),
        (0.045, 0.481),
        (0.018, 0.497),
    ][round(v * 10)]
    return base + V((r * sin(a), -r * cos(a), z))


b.grid("Copper", boiler, 51, 10, bronze)
for k in range(1, 10):
    tube(lambda t: boiler(t, k / 10), 0.0058, brass if k % 3 else iron, 44)
tube(lambda t: base + Z * (0.461 + 0.078 * t), 0.02, bronze, 9)
sphere(base + Z * 0.547, (0.047, 0.047, 0.017), pewter, 17)
for k in range(18):
    sphere(boiler(k / 18, 0.6), (0.008,) * 3, iron, 8)


def jacket(t, v):
    a = t * tau
    bulge = abs(sin(8 * a + 4 * pi * v) * sin(8 * a - 4 * pi * v))
    r = 0.159 + 0.018 * bulge
    return base + V((r * sin(a), -r * cos(a), 0.041 + 0.319 * v))


cloth(jacket, 97, 43, front, lambda t, v: px(428 + 21 * sin(t * tau + v), 265 + 51 * v))
for j in (-1, 1):
    for i in range(16):
        tube(lambda t: jacket(i / 16 + j * t / 4, t), 0.0023, matting, 27)
for k in (0, 1):
    tube(lambda t: jacket(t, k), 0.0117, oak, 46)
p = base + V((0.047, -0.107, 0.076))
tube(lambda t: arc(p, tap + Z * 0.076, tap, t), 0.0149, bronze, 19)
for i in range(3):
    loop(tap + Z * (0.008 + 0.007 * i), X * 0.016, Y * 0.016, 0.0033, brass, 17)
tube(lambda t: tap + Z * 0.077 * t, 0.007, bronze, 13)
b.bone = "Stopcock"
tube(lambda t: tap + Z * 0.078 + X * 0.073 * (t - 0.5), 0.0074, brass, 11)
b.bone = "Cup"


def cup(t, v):
    a = t * tau
    r = 0.038 + 0.011 * v
    return tap + V((r * sin(a), -r * cos(a), -0.148 + 0.101 * v))


b.grid("Measure", cup, 36, 9, pewter)
b.grid("Well", lambda t, v: cup(t, 0).lerp(tap - Z * 0.148, v), 36, 4, pewter)
for i in (0, 1):
    tube(lambda t: cup(t, i), 0.0048, brass, 37)
tube(
    lambda t: tap
    + V((0.049 * cos(t * pi), 0.017 * sin(pi * t), -0.048 + 0.047 * sin(pi * t))),
    0.0047,
    iron,
    23,
)
loop(tap + X * 0.058 - Z * 0.093, X * 0.027, Z * 0.031, 0.0048, pewter, 19)
# Frosted cold tea forms a crescent ahead of the second measure.
tea = material("Jade tea", (0.064, 0.239, 0.251))
frost = material("Ice flecks", (0.381, 0.672, 0.647))
b.bone = "Cascade"
for i in range(4):

    def splash(t):
        a = t * 3.743 + 0.611 * i
        return hip + V(
            (0.173 * cos(a), 0.197 * t - 0.143 * sin(a), 0.133 * sin(a + 0.397 * i))
        )

    tube(
        splash, lambda t: 0.0011 + 0.027 * sin(t * pi) ** 2, tea if i % 2 else frost, 29
    )
    tube(
        lambda t: splash(t) - Y * 0.017,
        lambda t: 0.0013 + 0.006 * sin(pi * t) ** 2,
        frost,
        23,
    )
for i in range(9):
    b.bone = f"Drop.{i}"
    sphere(hip, (0.018, 0.034, 0.019), tea, 11)
    sphere(hip + X * 0.011 + Z * 0.008, (0.009, 0.017, 0.011), frost, 9)
finish(body, rig, None)
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
    if name == "Shawl" and z > 1.168:
        f = ease((1.425 - z) / 0.257)
        bind(v, {"Spine": 1 - f, "Shawl": f})
    elif name == "Hem.1":
        f = ease((1.124 - z) / 0.542)
        left = ease((0.181 - x) / 0.362)
        bind(v, {"Hem.1": f * (1 - left), "Hem.-1": f * left, "Root": 1 - f})
    elif name == "Spine" and z > 1.545 and x * x + y * y < 0.007:
        f = ease((z - 1.545) / 0.087)
        bind(v, {"Head": f, "Spine": 1 - f})
    elif name == "Spine" and z < 1.337:
        f = ease((z - 1.131) / 0.181)
        bind(v, {"Root": 1 - f, "Spine": f})
counts = dict(Idle=132, Move=46, Attack=78, Hit=21, Victory=101, Yield=70)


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
    read = beat("Idle", 0.013, 0.196, 0.242, 0.481)
    measure = beat("Idle", 0.373, 0.543, 0.681, 0.934)
    # One small measure, then a leftward dip. The kettle continues
    # to turn as she braces the yoke. The second pour frosts over.
    pour = beat("Attack", 0.011, 0.143, 0.169, 0.324)
    dip = beat("Attack", 0.075, 0.267, 0.283, 0.444)
    turn = beat("Attack", 0.217, 0.413, 0.447, 0.664)
    openTap = beat("Attack", 0.284, 0.379, 0.509, 0.687)
    throw = beat("Attack", 0.343, 42 / 78, 42 / 78, 0.769)
    sway = beat("Attack", 0.482, 0.619, 0.672, 0.814)
    brake = beat("Attack", 0.659, 0.801, 0.863, 0.993)
    hit = beat("Hit", 0.003, 0.134, 0.226, 0.521)
    catch = beat("Hit", 0.191, 0.456, 0.511, 0.972)
    raiseCup = beat("Victory", 0.014, 0.27, 0.389, 0.627)
    offer = beat("Victory", 0.201, 0.476, 0.591, 0.813)
    greet = beat("Victory", 0.512, 0.676, 0.711, 0.898)
    nod = beat("Victory", 0.721, 0.838, 0.859, 0.991)
    bow = beat("Yield", 0.009, 0.456)
    rest = beat("Yield", 0.317, 0.946)
    shift = V(
        (
            0.043 * pace
            + 0.047 * read
            - 0.073 * measure
            + 0.055 * pour
            - 0.106 * dip
            + 0.067 * turn
            + 0.034 * throw
            - 0.076 * sway
            + 0.045 * brake
            + 0.071 * hit
            - 0.083 * catch
            + 0.048 * raiseCup
            - 0.071 * offer
            + 0.083 * greet
            - 0.049 * nod
            + 0.061 * bow
            - 0.119 * rest,
            0.016 * breath
            - 0.021 * read
            + 0.028 * measure
            - 0.039 * pour
            + 0.082 * dip
            - 0.134 * turn
            - 0.071 * throw
            + 0.068 * sway
            - 0.027 * brake
            + 0.108 * hit
            - 0.056 * catch
            + 0.047 * raiseCup
            - 0.099 * offer
            + 0.019 * greet
            - 0.064 * nod
            - 0.049 * bow
            - 0.097 * rest,
            -0.031 * pace**2
            + 0.008 * breath
            - 0.014 * read
            - 0.022 * measure
            - 0.042 * pour
            - 0.081 * dip
            - 0.029 * turn
            - 0.069 * throw
            - 0.067 * sway
            - 0.036 * brake
            - 0.074 * hit
            - 0.123 * catch
            + 0.016 * raiseCup
            - 0.057 * offer
            - 0.027 * greet
            - 0.082 * nod
            - 0.069 * bow
            - 0.174 * rest,
        )
    )
    yaw = (
        -0.097 * pace
        + 0.194 * read
        - 0.218 * measure
        + 0.191 * pour
        + 0.237 * dip
        - 0.511 * turn
        - 0.103 * throw
        + 0.293 * sway
        - 0.228 * brake
        - 0.267 * hit
        + 0.258 * catch
        + 0.239 * raiseCup
        - 0.419 * offer
        + 0.339 * greet
        - 0.267 * nod
        + 0.238 * bow
        - 0.267 * rest
    )
    pitch = (
        0.057 * pace**2
        - 0.03 * breath
        + 0.061 * read
        - 0.094 * measure
        + 0.119 * pour
        - 0.106 * dip
        + 0.157 * turn
        + 0.144 * throw
        - 0.059 * sway
        + 0.112 * brake
        - 0.228 * hit
        + 0.278 * catch
        - 0.197 * raiseCup
        + 0.227 * offer
        - 0.216 * greet
        + 0.229 * nod
        + 0.163 * bow
        + 0.347 * rest
    )
    roll = (
        0.067 * pace
        + 0.106 * read
        - 0.129 * measure
        + 0.147 * pour
        - 0.201 * dip
        + 0.125 * turn
        + 0.096 * throw
        - 0.243 * sway
        + 0.119 * brake
        + 0.19 * hit
        - 0.194 * catch
        - 0.121 * raiseCup
        + 0.271 * offer
        - 0.159 * greet
        + 0.181 * nod
        + 0.205 * bow
        - 0.169 * rest
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, roll)
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.678 * yaw
            + 0.418 * read
            - 0.538 * measure
            + 0.469 * pour
            - 0.234 * dip
            + 0.127 * turn
            - 0.086 * throw
            + 0.271 * sway
            + 0.177 * brake
            - 0.369 * hit
            + 0.291 * catch
            + 0.36 * raiseCup
            - 0.227 * offer
            + 0.414 * greet
            - 0.274 * nod
            + 0.236 * bow
            - 0.311 * rest,
        )
        @ Q(
            X,
            -0.038 * pace
            + 0.021 * breath
            + 0.269 * read
            - 0.171 * measure
            + 0.331 * pour
            - 0.154 * dip
            - 0.085 * turn
            - 0.169 * throw
            + 0.174 * sway
            + 0.203 * brake
            - 0.243 * hit
            + 0.234 * catch
            - 0.181 * raiseCup
            + 0.249 * offer
            - 0.184 * greet
            + 0.263 * nod
            + 0.229 * bow
            + 0.319 * rest,
        )
        @ Q(Y, -0.805 * roll),
    )
    jerk = (
        0.162 * pace
        + 0.031 * breath
        + 0.147 * read
        - 0.187 * measure
        + 0.133 * pour
        - 0.211 * dip
        + 0.293 * turn
        + 0.132 * throw
        - 0.241 * sway
        + 0.163 * brake
        + 0.297 * hit
        - 0.227 * catch
        - 0.211 * raiseCup
        + 0.278 * offer
        - 0.217 * greet
        + 0.221 * nod
        + 0.206 * bow
        - 0.239 * rest
    )
    key("Tie", Q(X, 1.047 * abs(jerk)) @ Q(Y, 1.617 * jerk))
    key(
        "Herbs",
        Q(Y, 0.47 * jerk) @ Q(X, -0.117 * abs(pace) - 0.628 * abs(jerk) - 0.171 * rest),
    )
    key(
        "Shawl",
        Q(X, 0.143 * abs(pace) + 0.449 * abs(jerk) + 0.141 * turn + 0.061 * hit)
        @ Q(Y, -0.345 * jerk)
        @ Q(Z, -0.212 * yaw),
    )
    origin = yoke(0)
    lift = V((-0.011 * jerk, -0.012 * abs(jerk), 0.049 * abs(jerk)))
    yq = Q(Z, -0.274 * jerk) @ Q(Y, -0.268 * jerk + 0.093 * raiseCup - 0.081 * rest)
    for side in (-1, 1):
        s = "." + str(side)
        a, k, h = legs[s]
        step = beat("Attack", 0.16, 0.358, 0.49, 0.756) if side < 0 else 0
        target = (
            h
            + Y * (0.149 * side * walk * cos(p) - 0.321 * step)
            + Z * (0.081 * max(0, side * pace) ** 2 + 0.317 * step * (1 - step))
        )
        upper, lower, ext = solve(a, k, h, target - a - shift)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted())
        key(
            "Hem" + s,
            Q(
                X,
                0.139 * side * cos(p) * walk
                - 0.259 * step
                - 0.068 * read
                - 0.103 * dip
                - 0.114 * turn
                - 0.171 * throw
                - 0.079 * sway
                - 0.106 * hit
                - 0.169 * catch
                - 0.126 * offer
                - 0.106 * nod
                - 0.157 * bow
                - 0.182 * rest,
            )
            @ Q(
                Y,
                -side
                * (
                    0.076 * abs(pace)
                    + 0.071 * dip
                    + 0.104 * throw
                    + 0.116 * hit
                    + 0.141 * catch
                    + 0.078 * offer
                    + 0.186 * rest
                ),
            ),
            Z * (0.124 * rest + 0.046 * catch + 0.017 * dip + 0.019 * throw),
        )
        a, e, w, c = arms[side]
        d = origin + lift + yq @ (w - origin) - a
        upper, lower, ext = solve(a, e, w, d)
        key("Arm" + s, upper, ext)
        key("Forearm" + s, upper.inverted() @ lower)
        key("Hand" + s, lower.inverted() @ yq)
        for i, n in enumerate(names):
            key(n + s, Q(X, 0.111 * jerk * (0.783 + 0.087 * i)))
        key(tugs[side])
    yokeWorld = spine @ yq
    kettle = (
        Q(Z, 0.586 * yaw - 0.242 * turn - 0.23 * offer + 0.142 * hit)
        @ Q(
            Y,
            -0.309 * abs(jerk)
            - 0.147 * hit
            - 0.133 * catch
            - 0.103 * dip
            - 0.135 * bow,
        )
        @ Q(
            X,
            0.121 * pace
            - 0.021 * breath
            + 0.092 * read
            - 0.112 * measure
            - 0.123 * pour
            + 0.184 * dip
            - 0.392 * turn
            - 0.134 * throw
            + 0.296 * sway
            - 0.183 * brake
            - 0.236 * hit
            + 0.192 * catch
            + 0.123 * raiseCup
            - 0.337 * offer
            + 0.193 * greet
            - 0.136 * nod
            - 0.116 * bow
            + 0.164 * rest,
        )
    )
    key("Kettle", yokeWorld.inverted() @ kettle)
    key(
        "Tassels",
        yokeWorld.inverted()
        @ Q(Y, 0.581 * abs(jerk))
        @ Q(X, -0.138 * pace + 0.497 * jerk),
    )
    key("Stopcock", Q(Z, 1.273 * (measure + pour + openTap + offer)))
    key(
        "Cup",
        Q(
            X,
            -0.318 * jerk
            - 0.284 * measure
            - 0.344 * pour
            - 0.271 * offer
            - 0.86 * openTap
            - 0.135 * bow,
        )
        @ Q(Y, -0.613 * openTap - 0.319 * offer),
    )
    wpivot = hip + shift + spine @ (origin + lift - hip) + yokeWorld @ (pivot - origin)
    source = wpivot + kettle @ (tap - pivot)

    def effect(n, pos, r, scale):
        key(n, r, pos - hip - shift)
        bone = rig.pose.bones[n]
        bone.scale = (max(0.001, scale),) * 3
        bone.keyframe_insert("scale", frame=round(t * counts[name]))

    wave = source.lerp(V((0, -1.68, 1)), throw)
    wave.z += 0.876 * throw * (1 - throw)
    show = beat("Attack", 0.363, 0.464, 0.558, 0.651)
    effect("Cascade", wave, Q(Y, throw * pi * 1.432) @ Q(X, 0.253 * turn), show)
    for i in range(9):
        lag = i * 0.012
        a = tau * i / 9
        u = beat("Attack", 0.311 + lag, 0.551 + lag, 0.642 + lag, 0.763 + lag)
        scatter = beat("Attack", 0.347 + lag, 0.443 + lag, 0.582 + lag, 0.683 + lag)
        first = beat("Attack", 0.066 + lag, 0.124 + lag, 0.129 + lag, 0.169 + lag)
        serve = beat("Victory", 0.293 + lag, 0.437 + lag, 0.448 + lag, 0.517 + lag)
        pos = source.lerp(
            V((0.166 * cos(a), -1.569 + 0.042 * i, 0.895 + 0.211 * sin(a))), u
        )
        pos.z += 0.807 * u * (1 - u) - 0.082 * (serve + first)
        effect(f"Drop.{i}", pos, Q(Y, a + u * 0.245), scatter + 0.393 * (first + serve))


bake(rig, tuple(counts.values()), pose)
