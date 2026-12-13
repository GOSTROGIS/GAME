"""Yara Speargrass, cactus grafter. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
import bmesh
from pathlib import Path
from math import sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/yara_speargrass"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Yara Speargrass" and len(body.data.vertices) == 26076
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj != body:
        bpy.data.objects.remove(obj, do_unlink=True)


def ease(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)


hip = V((0, 0.006, 1.02))
face = V((0.005, -0.021, 1.691))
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
# The keeper's hands meet at the base of the wicker sleeve. Lay
# out each joint on the cylinder, then solve both wrists together.
grip = V((0.047, -0.342, 1.293))
axis = V((0.316, 0.014, 0.949)).normalized()
right0 = Y.cross(axis).normalized()
across = axis.cross(right0)


def cane(t, z, r):
    return grip + axis * z + r * (right0 * sin(t) - across * cos(t))


for side in (-1, 1):
    s = "." + str(side)
    a = V((0.179 * side, 0.009 * side, 1.469 + 0.009 * side))
    e = V((0.263 * side, -0.064, 1.215 + 0.019 * side))
    w = grip + V((0.14 * side, 0.049 + 0.037 * side, -0.081 + 0.016 * side))
    rows = []
    for i in range(5):
        if side < 0:
            if i == 0:
                rows.append(
                    [
                        cane(angle, z, r)
                        for angle, z, r in [
                            (-1.971, -0.039, 0.094),
                            (-2.093, -0.018, 0.091),
                            (-2.274, 0.011, 0.089),
                            (-2.498, 0.034, 0.086),
                        ]
                    ]
                )
            else:
                rows.append(
                    [
                        cane(
                            angle - 0.054 * i,
                            0.051 - 0.021 * i + 0.006 * sin(j * 1.6) - 0.004 * j,
                            r,
                        )
                        for j, (angle, r) in enumerate(
                            [
                                (-0.821, 0.093),
                                (-0.32, 0.089),
                                (0.063, 0.088),
                                (0.374, 0.086),
                            ]
                        )
                    ]
                )
        else:
            if i == 0:
                rows.append(
                    [
                        cane(angle, z, r)
                        for angle, z, r in [
                            (1.23, -0.025, 0.101),
                            (0.973, -0.012, 0.094),
                            (0.783, 0.009, 0.092),
                            (0.628, 0.036, 0.086),
                        ]
                    ]
                )
            else:
                rows.append(
                    [
                        cane(
                            angle + 0.057 * i,
                            0.051 - 0.021 * i + 0.006 * sin(j * 1.36) - 0.004 * j,
                            r,
                        )
                        for j, (angle, r) in enumerate(
                            [
                                (1.657, 0.098),
                                (2.104, 0.091),
                                (2.498, 0.088),
                                (2.803, 0.086),
                            ]
                        )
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
joint("Implement", grip, grip + axis * 0.152, "Hand.1")
flower = grip + axis * 0.314
for i in range(10):
    joint(f"Petal.{i}", flower, flower + axis * 0.083, "Implement")
joint("Satchel", V((0.158, 0.139, 1.107)), V((0.153, 0.222, 0.891)), "Root")
joint("Kerchief", V((-0.202, -0.056, 1.01)), V((-0.263, -0.106, 0.653)), "Root")
joint("Shears", V((-0.084, -0.201, 1.077)), V((-0.137, -0.252, 0.757)), "Root")


def braid(t):
    return V(
        (
            -0.061 - 0.091 * t - 0.031 * sin(pi * t),
            0.133 + 0.104 * sin(t * 2.08),
            1.662 - 0.497 * t,
        )
    )


for i in range(4):
    joint(
        f"Braid.{i}", braid(i / 4), braid((i + 1) / 4), f"Braid.{i-1}" if i else "Head"
    )
for i in range(13):
    joint(f"Seed.{i}", hip, hip + Z * 0.039, "Root")
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(966)
front = paint("Waste", folder / "march-concepts/yara_speargrass.webp")
back = paint("Shed", folder / "march-back-paintings/yara_speargrass-rear.webp")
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
    d = (v - mid) * 2.296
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


# The portrait looks over the distant salt flats. Fit both lids to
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
        "yara_speargrass",
        rig,
        b,
        front,
        face,
        0.376,
        -0.155,
        1,
        False,
        0.543,
        0.00368,
        landmarks=coords,
    )
for name, rgb, rough in [
    ("Warm sclera", (0.193, 0.145, 0.119), 0.72),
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
    lower = ease((627 * v - 60) / 4.5)
    middle = ease((627 * u - 297) / 12)
    return u - 0.0085 * lower * middle, v - 0.0017 * lower * middle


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
x = 290 - 5 * np.sin(a) * np.cos(r * pi / 2) + 4 * np.sin(5 * v + a) * np.sin(v * pi)
z = 49 - 3 * np.cos(a) * np.cos(r * pi / 2) + 2 * np.sin(10 * a + 7 * v) * (1 - r)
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
    d = 0.376 * f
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


cloth(neck, 60, 31, front, lambda t, v: px(292 + 6 * cos(t * tau + v), 98 - 24 * v))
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
bun = loc(-0.027, -0.127, -0.022)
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
            0.0099,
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

    tube(curl, 0.0099, curls[i % 3], 23)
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


# Folded red scarf over the crown and a small tied knot.
def scarf(t, v):
    a = (t - 0.5) * 3.91
    r = 0.122 + 0.006 * sin(pi * v) + 0.003 * cos(26 * v + 3 * sin(4 * a))
    sweep = 0.223 - 0.848 * v - 0.612 * sin(a / 2) ** 2 - 0.069 * sin(3 * a)
    return loc(
        0.931 * r * cos(sweep) * sin(a),
        r * sin(sweep) - 0.014,
        0.011 + r * cos(sweep) * cos(a),
    )


cloth(scarf, 62, 26, back, lambda t, v: px(329 + 18 * sin(12 * t + v * 3), 34 + 22 * v))
for k in (0, 1):
    tube(lambda t: scarf(t, k), 0.0047, berry, 61)
    b.grid(
        "Turned lining", lambda t, v: scarf(t, k).lerp(face, v * 0.231), 62, 3, berry
    )
    for i in range(28):
        tube(lambda t: scarf((i + 0.597 * t) / 28, 0.024 + 0.95 * k), 0.00144, dye, 4)
    tube(lambda t: scarf(k, t), 0.0057, berry, 28)
    b.grid("Scarf lining", lambda t, v: scarf(k, t).lerp(face, v * 0.271), 23, 3, berry)
    for i in range(8):
        start = scarf(k, i / 8)
        tube(
            lambda t: arc(start, bun + right * (k - 0.5) * 0.19 - up * 0.045, bun, t),
            0.011,
            berry if i % 3 else dye,
            15,
        )
for side in (-1, 1):
    for j in range(39):
        f = j / 38
        p = cap(side * (0.03 + 1.411 * f), 1)
        q = loc(side * (0.042 + 0.073 * f), 0.087 - 0.022 * f, 0.142 - 0.116 * f)
        r = loc(side * (0.077 + 0.024 * f), -0.012, 0.091 - 0.089 * f)
        lock(
            lambda t: arc(p, q, r, t)
            + right * 0.004 * sin(17 * t + 11 * j)
            + up * 0.003 * sin(22 * t + j),
            0.0031,
            1 + j % 3,
            24,
        )
    for i in range(10):
        p = loc(0.071 * side, 0.064, 0.063 - 0.003 * i)
        q = loc(0.094 * side, 0.074, 0.033)
        r = loc(0.084 * side, 0.042, -0.017 + 0.012 * cos(i))
        lock(
            lambda t: arc(p, q, r, t) + right * 0.005 * cos(9 * t + i * 0.51),
            0.0046,
            i % 4,
            28,
        )
sphere(bun - Y * 0.027 + Z * 0.048, (0.034, 0.036, 0.027), berry, 13)
for side in (-1, 1):
    p = bun + right * side * 0.047 - Z * 0.014 + Y * 0.041
    loop(p, right * 0.026, up * 0.037, 0.008, berry, 19)
    tube(lambda t: p - Z * 0.064 * t + X * 0.011 * sin(t * 9), 0.007, dye, 12)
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
        lambda t: p + V((0.028 * sin(8 * t + i) * t, 0.037 * t, -0.082 * t)),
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
# Small overlapping flyaways break the sharp edge below the wrap.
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
            (349 if side > 0 else 247) + 9 * sin(t * tau),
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
            0.068
            - 0.013 * v
            + 0.008 * cos(7 * a + v * 4)
            + 0.008 * cos(v * 29 + 4 * sin(a)) * (1 - v)
        )
        return p + V((r * sin(a), -(r + 0.003) * cos(a), 0.017 * sin(a * 3 + v * 8)))

    cloth(
        boot,
        33,
        19,
        back,
        lambda t, v: px((361 if side > 0 else 242) + 8 * sin(t * tau), (571 - 51 * v)),
    )

    for sign in (-1, 1):

        def strip(t, v):
            u = 0.313 + t * 2.466 * sign
            return boot(u, 0.043 + 0.711 * t + 0.029 * v) + V(
                (0.003 * sin(tau * u), -0.003 * cos(tau * u), 0)
            )

        b.grid("Crossing laces", strip, 49, 3, worn if sign > 0 else knot)
        tube(lambda t: strip(t, 1), 0.0024, hemp, 72)
    for i in range(4):
        tube(
            lambda t: boot(t, 0.709 + 0.051 * i + 0.037 * sin(7 * t + i)),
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


# Fitted blouse with broad, square apron bib and crossed braces.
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
        249 + 7 * sin(6 * tau * t + v * 2) + 3 * sin(t * tau * 13 + v * 4), 164 - 31 * v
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


cloth(band, 44, 11, front, lambda t, v: px(246 + 6 * sin(11 * t + v), 147 - 13 * v))
b.grid("Collar backing", lambda t, v: band(t, 1).lerp(V((0, 0, 1.537)), v), 44, 4, hemp)
tube(lambda t: band(t, 1), 0.003, hemp, 41)
for side in (-1, 1):

    def collar(t, v):
        return V(
            (
                side * (0.008 + 0.081 * v + 0.046 * t),
                -0.16 + 0.102 * v + 0.022 * t - 0.017 * sin(t * pi),
                1.424 + 0.135 * v - 0.021 * t + 0.019 * sin(t * pi),
            )
        )

    cloth(collar, 11, 16, front, lambda t, v: px(248 + 6 * t, 141 + 13 * v))
    for k in (0, 1):
        tube(lambda t: collar(k, t), 0.0039, hemp, 19)
    for rear in (0, 1):

        def web(t, v):
            a = (
                pi + side * (-0.624 + 1.537 * v + 0.174 * t)
                if rear
                else side * (0.436 + 0.44 * v + 0.18 * t)
            )
            return blouse(a, 0.228 + 0.688 * v) + V((sin(a), -cos(a), 0)) * (
                0.012 + 0.004 * side
            )

        cloth(web, 7, 11, back, lambda t, v: px(293 + 4 * t, 132 + 6 * v))
        for k in (0, 1):
            tube(lambda t: web(k, t), 0.0042, strap, 21)
            for j in range(9):
                tube(lambda t: web(k, (j + 0.56 * t) / 9), 0.00166, hemp, 4)
        if rear:

            def shoulder(t, v):
                return (
                    arc(start, V((side * 0.159, 0, 1.572)), web(0.5, 1), v)
                    + X * 0.032 * (t - 0.5)
                    + Z * 0.004 * sin(pi * t)
                )

            b.grid("Strap bridge", shoulder, 6, 17, worn)
            for k in (0, 1):
                tube(lambda t: shoulder(k, t), 0.0035, strap, 17)
                for j in range(6):
                    tube(
                        lambda t: shoulder(k, (j + 0.462 * t) / 6) + Z * 0.0026,
                        0.00156,
                        hemp,
                        5,
                    )
        else:
            start = web(0.5, 1)
            loop(web(0.5, 0.677) - Y * 0.009, X * 0.018, Z * 0.021, 0.0041, brass, 17)
            tube(
                lambda t: web(0.5, 0.694) - Y * 0.014 + Z * (0.032 * t - 0.016),
                0.0027,
                brass,
                6,
            )


def bib(t, v):
    a = (t - 0.5) * (2.069 - 0.74 * v)
    return blouse(a, 0.213 + 0.49 * v) + V((sin(a), -cos(a), 0)) * 0.022


cloth(bib, 37, 14, front, lambda t, v: px(297 + 36 * t, 192 - 43 * v))
tube(lambda t: bib(t, 1), 0.0057, linen, 33)
for k in (0, 1):
    tube(lambda t: bib(k, t), 0.0042, hemp, 19)
    p = bib(k, 0.974)
    sphere(p, (0.0083,) * 3, gold, 8)
# Skirt, lower apron and short over-apron each have their own cut.
b.bone = "Hem.1"


def skirt(a, v, depth, margin):
    r = (
        0.178
        + 0.211 * v
        + 0.012 * sin(17 * a + 4 * v)
        + 0.008 * cos(27 * a - 3 * v)
        + margin
    )
    return V(
        (
            r * sin(a),
            -(r - 0.061 * v) * cos(a) - 0.021 * sin(pi * v),
            1.158 - depth * v + 0.008 * sin(37 * a + 4 * v),
        )
    )


cloth(
    lambda t, v: skirt(t * tau, v, 0.896, 0),
    116,
    24,
    back,
    lambda t, v: px(318 + 15 * sin(tau * 9 * t + v), 261 + 247 * v),
)
for i in range(11):

    def layer(t, v):
        a = tau * (i + 1.113 * t) / 11 - 0.061 * v - 0.063
        d = 0.871 + 0.027 * cos(3 * a) + 0.012 * sin(18 * t + i)
        return skirt(a, v, d, 0.016 + 0.007 * sin(i * 6.91 + 4 * v))

    cloth(layer, 19, 12, back, lambda t, v: px(286 + 21 * t, 281 + 214 * v))
    for j in range(6):
        p = layer((j + 0.5) / 6, 0.938)
        tube(
            lambda t: layer((j + 0.1 + 0.78 * t) / 6, 0.933 - 0.026 * sin(pi * t)),
            0.0021,
            hemp,
            8,
        )
        sphere(p, (0.003,) * 3, linen, 5)
for n in range(2):

    def apron(t, v):
        a = (t - 0.5) * (2.019 - 0.219 * n) - 0.021 * n
        r = (
            0.198
            + (0.214 - 0.037 * n) * v
            + 0.013 * n
            + 0.008 * sin(a * 13 + v * 4)
            + 0.006 * sin(a * 23 - v * 6)
        )
        return V(
            (
                r * sin(a),
                -(r - 0.029 * v) * cos(a) - 0.016,
                1.161
                - v * (0.747 - 0.182 * n + 0.009 * sin(41 * t + n) + 0.028 * cos(a)),
            )
        )

    cloth(
        apron,
        53,
        21,
        front,
        lambda t, v: px((262 + 107 * t), (413 + 32 * v if n == 0 else 355 + 37 * v)),
    )
    for k in (0, 1):
        tube(lambda t: apron(k, t), 0.0037, hemp, 21)
    tube(lambda t: apron(t, 1), 0.0031, linen, 53)
    for j in range(41):
        tube(lambda t: apron((j + 0.594 * t) / 41, 0.967), 0.0015, hemp, 4)
        tube(
            lambda t: apron(j / 41, 1) - Z * t * (0.007 + 0.018 * sin(j * 13) ** 2),
            0.00142,
            linen,
            5,
        )


def pocket(t, v):
    return apron(0.436 + 0.316 * t, 0.231 + 0.377 * v) - Y * (
        0.014 + 0.016 * sin(pi * t)
    )


cloth(pocket, 19, 13, front, lambda t, v: px(321 + 47 * t, 275 + 51 * v))
for edge in (0, 1):
    tube(lambda t: pocket(t, edge), 0.0038, hemp, 16)
    tube(lambda t: pocket(edge, t), 0.0043, hemp, 16)
    for j in range(13):
        tube(lambda t: pocket(edge, (j + 0.594 * t) / 13), 0.00163, linen, 4)
    sphere(pocket(edge, 0.968), (0.008,) * 3, brass, 9)
b.bone = "Root"


def waistband(t, v):
    a = t * tau
    return V(
        (
            (0.179 + 0.033 * v) * sin(a),
            -(0.151 + 0.066 * v) * cos(a),
            1.21 - 0.116 * v + 0.011 * sin(4 * a + v),
        )
    )


cloth(
    waistband, 58, 9, back, lambda t, v: px(316 + 8 * sin(7 * tau * t + v), 228 + 6 * v)
)
b.grid(
    "Belt return", lambda t, v: waistband(t, 0).lerp(hip + Z * 0.134, v), 58, 4, knot
)
for j in range(3):

    def belt(t):
        a = t * tau
        return V(
            (
                0.201 * sin(a),
                -0.206 * cos(a),
                1.125 + 0.017 * j + 0.022 * sin(a + j * 2),
            )
        )

    tube(belt, 0.012, worn if j == 1 else hemp, 57)
for side in (-1, 1):
    p = belt(0.5)
    loop(p + X * 0.027 * side, X * 0.021, Z * 0.039, 0.009, hemp, 19)
    tube(
        lambda t: p
        + X * side * (0.019 + 0.021 * sin(8 * t))
        + Y * t * 0.096
        - Z * (0.257 + 0.041 * side) * t,
        0.0091,
        hemp,
        18,
    )
# Small waxed pouch and a hanging cloth for wiping sap.
b.bone = "Satchel"


def bag(t, v):
    a = t * tau
    r = 0.078 + 0.008 * sin(a * 3 + 4 * v) - 0.014 * v
    return V(
        (
            0.169 + 0.109 * sin(a) + 0.019 * v,
            0.178 - r * cos(a) + 0.083 * v,
            1.103 - 0.227 * v + 0.011 * cos(a * 3),
        )
    )


cloth(bag, 37, 18, back, lambda t, v: px(273 + 17 * sin(t * tau), 279 + 13 * v))
b.grid(
    "Pouch bottom",
    lambda t, v: bag(t, 1).lerp(V((0.178, 0.244, 0.874)), v),
    37,
    3,
    knot,
)
b.grid(
    "Pouch lid", lambda t, v: bag(t, 0).lerp(V((0.157, 0.157, 1.116)), v), 37, 3, knot
)


def flap(t, v):
    return bag(0.25 + 0.51 * t, 0.556 * v + 0.119 * v * sin(pi * t)) + Y * 0.011


cloth(flap, 24, 7, back, lambda t, v: px(269 + 29 * t, 241 + 11 * v))
tube(lambda t: flap(t, 1), 0.0042, hemp, 21)
sphere(flap(0.54, 0.841), (0.012,) * 3, brass, 9)
for i in (0, 1):
    tube(lambda t: bag(0.236 + i * 0.547, t), 0.0043, strap, 17)
    tube(
        lambda t: arc(
            bag(0.236 + i * 0.547, 0),
            V((0.131, 0.164, 1.198)),
            V((0.146, 0.139, 1.089)),
            t,
        ),
        0.011,
        worn,
        13,
    )
b.bone = "Kerchief"
for i in range(3):

    def rag(t, v):
        a = -1.273 + 0.437 * t - 0.216 * i + 0.146 * sin(4 * v)
        r = 0.263 + 0.097 * v + 0.011 * cos(t * 14 + 2 * i)
        return V(
            (
                r * sin(a),
                -r * cos(a),
                0.983
                - v * (0.287 + 0.059 * i + 0.028 * sin(t * 8) + 0.013 * sin(t * 23)),
            )
        )

    cloth(rag, 16, 13, front, lambda t, v: px(225 + 10 * t, 352 + 28 * v))
    tube(lambda t: rag(t, 1), 0.0041, berry, 13)
    for j in range(13):
        tube(lambda t: rag(j / 13, 1) - Z * 0.027 * t, 0.0021, dye, 4)
tube(
    lambda t: arc(
        V((-0.179, -0.064, 1.149)), V((-0.268, -0.077, 1.129)), rag(0.441, 0), t
    ),
    0.017,
    knot,
    15,
)
b.bone = "Shears"
p = V((-0.144, -0.261, 0.976))
for side in (-1, 1):
    q = p + X * 0.021 * side
    loop(q, X * 0.019, Z * 0.034, 0.0058, iron, 21)
    tube(
        lambda t: q - Z * (0.034 + 0.084 * t) - X * side * 0.036 * t - Y * 0.066 * t,
        0.0067,
        iron,
        9,
    )
    tube(
        lambda t: p
        + X * (0.022 * side - 0.044 * side * t)
        - Y * 0.068 * t
        - Z * (0.043 + 0.136 * t),
        0.008,
        iron,
        9,
    )
    tube(
        lambda t: arc(q, V((-0.106, -0.217, 1.131)), V((-0.112, -0.164, 1.136)), t),
        0.007,
        strap,
        11,
    )
sphere(p - Z * 0.083 - Y * 0.039, (0.009,) * 3, brass, 9)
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
        lambda t, v: px(246 + 8 * sin(t * tau), 129 + 26 * v),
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
        lambda t, v: px(248 + 10 * sin(t * tau + 2 * v), 126 + 54 * v),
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

    cloth(
        forearm,
        28,
        17,
        front,
        lambda t, v: px(285 + 37 * v, 197 - 9 * v + 6 * sin(t * tau)),
    )

    def cuff(t, v):
        u = t * tau
        r = 0.008 + 0.005 * cos(v * 14 + 2 * sin(4 * u)) + 0.008 * (1 - v) ** 2
        return forearm(t, 0.672 + 0.395 * v) + (cross * sin(u) + depth * cos(u)) * r

    cloth(cuff, 29, 11, back, lambda t, v: px(278 + 9 * sin(t * tau), 262 + 11 * v))
    for k in (0, 1):
        tube(lambda t: cuff(t, k), 0.0037, hemp, 28)
        for j in range(15):
            tube(
                lambda t: cuff((j + 0.5 * t) / 15, 0.166 + 0.703 * k), 0.00142, linen, 4
            )
    b.bone = "Hand" + s
    sphere(w, (0.034, 0.037, 0.033), glove, 14)
    rows = digits[side]
    palm = w.lerp(rows[2][0], 0.606)
    # Follow the rise from the gauntlet to the four knuckles with a
    # continuous worn hide patch instead of a ball between the digits.
    ridge = (rows[1][0] + rows[4][0]) * 0.5
    palm_axis = (ridge - w).normalized()
    normal = palm_axis.cross(rows[1][0] - rows[4][0]).normalized()
    span = normal.cross(palm_axis)

    def gauntlet(t, v):
        q = tau * t
        width = 0.03 + 0.016 * ease(v * 1.5) - 0.005 * v**4
        depth = (
            0.029
            + 0.005 * sin(pi * v)
            - 0.016 * v**3
            + 0.0017 * sin(10 * q + 5 * v) * sin(pi * v)
        )
        return w.lerp(ridge, v) + normal * depth * sin(q) + span * width * cos(q)

    b.grid("Grafting glove", gauntlet, 38, 17, glove)
    for edge in (0.024, 0.493):
        tube(lambda t: gauntlet(edge + 0.008 * sin(6 * t), t), 0.0018, worn, 17)
    for i in range(14):
        tube(
            lambda t: gauntlet((i + 0.57 * t) / 14, 0.323 + 0.029 * t), 0.00123, hemp, 5
        )
    for j, path in enumerate(rows):
        b.bone = "Hand" + s
        knuckle = path[0]
        tube(lambda t: w.lerp(knuckle, t), 0.018 if j else 0.021, glove, 9)
        if j:
            tube(
                lambda t: w.lerp(knuckle, t)
                + X * side * 0.016
                + Z * 0.015 * sin(pi * t),
                0.002,
                worn,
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
            glove,
            16,
        )
        sphere(knuckle, (radius * 1.027,) * 3, glove, 9)
        sphere(path[-1], (radius * 0.826,) * 3, glove, 9)
        if j:
            tube(lambda t: finger(0.064 + 0.849 * t) + Z * 0.009, 0.00131, hemp, 11)
# The wicker sleeve has a dark lining, fourteen split canes and
# alternating weft. The hands stay attached to its lower ring.
b.bone = "Implement"
husk = material("Willow", (0.209, 0.111, 0.047))
straw = material("Stem", (0.354, 0.216, 0.106))
olive = material("Scion", (0.117, 0.149, 0.044))
dark = material("Rib", (0.061, 0.073, 0.016))
tip = material("Tomentose bud", (0.226, 0.204, 0.056))
coral = material("Coral", (0.566, 0.098, 0.046))
peach = material("Petal", (0.847, 0.221, 0.054))
anther = material("Pollen", (0.955, 0.576, 0.087))
b.grid("Felt", lambda t, v: cane(t * tau, -0.064 + 0.196 * v, 0.066), 35, 6, strap)
for j in range(14):
    tube(
        lambda t: cane(j * tau / 14, -0.069 + 0.211 * t, 0.073),
        0.0051,
        husk if j % 3 else straw,
        11,
    )
for j in range(12):
    tube(
        lambda t: cane(
            t * tau, -0.059 + j * 0.0161, 0.072 + 0.0045 * cos(tau * 7 * t + j * pi)
        ),
        0.0033,
        husk if j % 3 else straw,
        52,
    )
for h in (-0.062, 0.059, 0.13):
    loop(grip + axis * h, right0 * 0.076, across * 0.076, 0.0083, wood, 32)
    loop(grip + axis * (h + 0.006), right0 * 0.081, across * 0.081, 0.00266, straw, 36)
for h in (-0.066, 0.125):
    b.grid("Soil", lambda t, v: cane(t * tau, h, v * 0.069), 28, 3, night)


def stem(a, d, r, top):
    x = d.cross(Y).normalized()
    y = d.normalized().cross(x)

    def pad(t, v):
        u = t * tau
        f = (0.403 + 0.657 * abs(sin(pi * v)) ** 0.39) * (0.922 + 0.078 * cos(u * 8))
        return a + d * v + (x * cos(u) + y * sin(u)) * r * f

    b.grid("Ribbed pad", pad, 32, 13, olive)
    b.grid(
        "Crown",
        lambda t, v: pad(t, 1).lerp(a + d + d.normalized() * 0.004, v),
        32,
        3,
        tip,
    )
    for j in range(8):
        tube(lambda t: pad((j + 0.5) / 8, t), 0.0016, dark, 13)
        radial = x * cos(j * tau / 8) + y * sin(j * tau / 8)
        for k in range(3):
            p = pad(j / 8, 0.33 + 0.25 * k + 0.04 * (j % 2))
            sphere(p, (0.0032,) * 3, straw, 5)
            for i in (-1, 1):
                tube(
                    lambda t: p
                    + t * (radial * 0.012 + d.normalized() * 0.013 + y * i * 0.007),
                    lambda t: 0.00138 * (1 - t),
                    straw,
                    4,
                )
    if not top:
        sphere(a + d, (0.012, 0.011, 0.015), berry, 8)
        for j in range(4):
            q = a + d + V((0.007 * cos(tau * j / 4), 0.007 * sin(tau * j / 4), 0.012))
            sphere(q, (0.006, 0.006, 0.011), coral if j % 2 else peach, 7)


stem(grip + axis * 0.111, axis * 0.203, 0.036, True)
for side in (-1, 1):
    p = grip + axis * 0.108 + right0 * side * 0.044
    stem(p, axis * (0.14 - 0.018 * side) + right0 * 0.039 * side, 0.024, False)
# A young flattened paddle at the outer graft. Its axis angles away
# from the ten opening petals, with a low scar at the graft union.
root = grip + axis * 0.186 + right0 * 0.069 - across * 0.006
rise = (right0 * 0.857 + axis * 0.524 - across * 0.182).normalized()
span = rise.cross(across).normalized()
normal = rise.cross(span)
glaucous = material("Young pad", (0.143, 0.201, 0.067))
cork = material("Cork scar", (0.233, 0.136, 0.057))


def paddle(t, v):
    q = tau * t
    wave = sin(pi * v) ** 0.57 if 0 < v < 1 else 0
    width = 0.031 * wave * (0.71 + 0.511 * v + 0.036 * cos(18 * v))
    thickness = 0.0134 * wave * (1 + 0.046 * cos(9 * q + v * 3))
    return (
        root
        + rise * (0.091 * v)
        + span * (width * cos(q) + 0.006 * sin(v * pi))
        + normal * (thickness * sin(q) + 0.009 * v * v)
    )


b.grid("New growth", paddle, 38, 25, glaucous)
for t in (0, 0.5):
    tube(
        lambda v: paddle(t, 0.119 + 0.796 * v),
        lambda v: 0.00121 * sin(pi * v),
        olive,
        21,
    )
for j in range(9):
    q = j / 9
    for k in range(3):
        v = 0.281 + 0.239 * k + 0.062 * (j % 2)
        p = paddle(q, v)
        radial = (span * cos(tau * q) + normal * sin(tau * q)).normalized()
        sphere(p, (0.00228,) * 3, tip if k else cork, 7)
        for i in (-1, 1):
            tip_dir = (
                radial * (0.007 + 0.0022 * sin(j * 2 + k))
                + rise * (0.006 + 0.002 * i)
                + span * 0.0042 * i
            )
            tube(
                lambda t: p + tip_dir * t, lambda t: 0.00091 * (1 - 0.98 * t), straw, 5
            )
tube(lambda t: paddle(t, 0.222), 0.00143, cork, 31)
sphere(flower, (0.024, 0.024, 0.021), anther, 11)
for i in range(11):
    d = right0 * cos(i * 7) + across * sin(i * 7)
    p = flower + d * 0.013 + axis * (0.028 + 0.008 * cos(i * 3))
    tube(lambda t: flower.lerp(p, t), 0.00167, anther, 4)
    sphere(p, (0.003,) * 3, straw, 5)
# Each petal pivots at the receptacle. The tips stay folded around
# the bud until the two hands present the plant to the light.
for i in range(10):
    b.bone = f"Petal.{i}"
    a = i * tau / 10
    outer = right0 * cos(a) + across * sin(a)
    lateral = across * cos(a) - right0 * sin(a)

    def petal(t, v):
        return (
            flower
            + axis * ((0.083 + 0.011 * sin(3 * i)) * v)
            + outer
            * (
                0.016
                + 0.017 * sin(pi * v)
                - 0.009 * v
                + 0.007 * cos(2 * pi * t) * sin(pi * v)
            )
            + lateral * ((2 * t - 1) * (0.003 + 0.015 * sin(pi * v)))
        )

    b.grid("Corolla", petal, 7, 12, coral if i % 2 else peach)
    tube(lambda t: petal(0.5, t), 0.00131, dye, 11)
for i in range(13):
    b.bone = f"Seed.{i}"
    r = 0.013 + 0.011 * sin(i * 2.426) ** 2
    sphere(hip, (r * 0.89, r * 1.81, r * 0.74), anther if i % 3 else peach, 7)
    sphere(hip + Y * r, (r * 0.61,) * 3, peach if i % 3 else coral, 6)
finish(body, rig, None)
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
    if name == "Hem.1":
        f = ease((1.124 - z) / 0.542)
        left = ease((0.181 - x) / 0.362)
        bind(v, {"Hem.1": f * (1 - left), "Hem.-1": f * left, "Root": 1 - f})
    elif name == "Braid.0":
        d = (1.662 - z) * 4 / 0.497 - 0.518
        i = max(0, min(2, int(d)))
        f = ease(d - i)
        bind(v, {f"Braid.{i}": 1 - f, f"Braid.{i+1}": f})
    elif name == "Spine" and z > 1.545 and x * x + y * y < 0.007:
        f = ease((z - 1.545) / 0.087)
        bind(v, {"Head": f, "Spine": 1 - f})
    elif name == "Spine" and z < 1.337:
        f = ease((z - 1.131) / 0.181)
        bind(v, {"Root": 1 - f, "Spine": f})
counts = dict(Idle=121, Move=40, Attack=70, Hit=19, Victory=86, Yield=64)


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
    tend = beat("Idle", 0.017, 0.29, 0.464, 0.659)
    seek = beat("Idle", 0.462, 0.704, 0.747, 0.961)
    cup = beat("Attack", 0.008, 0.127, 0.166, 0.309)
    gather = beat("Attack", 0.099, 0.257, 0.307, 0.445)
    give = beat("Attack", 0.307, 0.438, 0.481, 0.687)
    drift = beat("Attack", 0.472, 0.606, 0.678, 0.831)
    return_ = beat("Attack", 0.682, 0.823, 0.868, 0.986)
    pain = beat("Hit", 0, 0.161, 0.221, 0.546)
    fold = beat("Hit", 0.116, 0.43, 0.496, 0.96)
    raise_ = beat("Victory", 0.039, 0.354, 0.537, 0.796)
    nod = beat("Victory", 0.366, 0.574, 0.671, 0.852)
    pride = beat("Victory", 0.621, 0.944)
    guard = beat("Yield", 0.015, 0.424)
    rest = beat("Yield", 0.296, 0.958)
    shift = V(
        (
            0.043 * pace
            + 0.012 * dry
            - 0.026 * tend
            + 0.031 * seek
            + 0.039 * cup
            + 0.041 * gather
            - 0.033 * give
            - 0.038 * drift
            + 0.029 * return_
            + 0.061 * pain
            - 0.027 * fold
            + 0.014 * raise_
            - 0.041 * nod
            + 0.017 * pride
            - 0.053 * guard
            - 0.026 * rest,
            -0.022 * tend
            + 0.019 * seek
            + 0.014 * cup
            + 0.041 * gather
            - 0.168 * give
            - 0.104 * drift
            + 0.018 * return_
            + 0.081 * pain
            - 0.029 * fold
            - 0.038 * raise_
            - 0.031 * nod
            + 0.031 * pride
            - 0.061 * guard
            - 0.079 * rest,
            -0.026 * pace**2
            + 0.007 * dry
            - 0.021 * tend
            - 0.048 * cup
            - 0.057 * gather
            - 0.061 * give
            - 0.053 * drift
            - 0.026 * return_
            - 0.048 * pain
            - 0.097 * fold
            - 0.024 * raise_
            - 0.034 * nod
            + 0.01 * pride
            - 0.046 * guard
            - 0.189 * rest,
        )
    )
    yaw = (
        0.102 * pace
        - 0.037 * dry
        - 0.233 * tend
        + 0.287 * seek
        - 0.193 * cup
        - 0.253 * gather
        + 0.237 * give
        + 0.271 * drift
        - 0.129 * return_
        + 0.388 * pain
        - 0.114 * fold
        - 0.286 * raise_
        + 0.172 * nod
        + 0.143 * pride
        - 0.196 * guard
        + 0.199 * rest
    )
    pitch = (
        0.016 * dry
        + 0.043 * pace**2
        + 0.127 * tend
        - 0.039 * seek
        + 0.148 * cup
        - 0.08 * gather
        + 0.238 * give
        + 0.061 * drift
        + 0.034 * return_
        - 0.227 * pain
        + 0.221 * fold
        - 0.139 * raise_
        + 0.236 * nod
        - 0.056 * pride
        + 0.129 * guard
        + 0.241 * rest
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, pitch)
        @ Q(
            Y,
            0.04 * pace
            - 0.084 * tend
            + 0.066 * seek
            + 0.071 * cup
            + 0.093 * gather
            - 0.108 * give
            + 0.067 * drift
            + 0.071 * return_
            - 0.178 * pain
            + 0.117 * fold
            + 0.061 * raise_
            - 0.133 * nod
            - 0.077 * guard
            - 0.112 * rest,
        )
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    head_q = (
        Q(
            Z,
            -0.862 * yaw
            - 0.118 * tend
            + 0.273 * seek
            - 0.457 * cup
            - 0.201 * gather
            - 0.276 * give
            - 0.197 * drift
            - 0.463 * pain
            - 0.264 * fold
            + 0.076 * raise_
            - 0.358 * nod
            + 0.084 * pride
            - 0.279 * guard
            - 0.17 * rest,
        )
        @ Q(
            X,
            0.023 * dry
            + 0.035 * pace
            + 0.417 * tend
            - 0.09 * seek
            + 0.349 * cup
            + 0.103 * gather
            - 0.062 * give
            + 0.089 * drift
            + 0.141 * return_
            - 0.153 * pain
            + 0.216 * fold
            - 0.147 * raise_
            + 0.411 * nod
            - 0.067 * pride
            + 0.176 * guard
            + 0.241 * rest,
        )
        @ Q(
            Y,
            0.119 * tend
            - 0.107 * seek
            + 0.126 * cup
            - 0.152 * gather
            + 0.111 * give
            + 0.186 * pain
            - 0.137 * fold
            - 0.134 * raise_
            + 0.173 * nod
            - 0.117 * guard,
        )
    )
    key("Head", head_q)
    # Solving each link against gravity avoids multiplying the pitch
    # of her head when she bows to examine a graft.
    previous = spine @ head_q
    for i in range(4):
        lag = i * 0.031
        lash = beat("Attack", 0.303 + lag, 0.461 + lag, 0.483 + lag, 0.638 + lag)
        sweep = beat("Attack", 0.502 + lag, 0.657 + lag, 0.712 + lag, 0.877 + lag)
        hair_q = (
            Q(Z, 0.387 * yaw)
            @ Q(
                Y,
                0.074 * sin(p - 0.772 * i) * walk
                + 0.047 * dry
                - 0.137 * tend
                + 0.164 * seek
                - 0.124 * cup
                + 0.171 * gather
                - 0.167 * lash
                + 0.133 * sweep
                - 0.078 * return_
                + 0.24 * pain
                - 0.106 * fold
                + 0.151 * raise_
                - 0.131 * nod
                + 0.094 * pride
                - 0.083 * rest,
            )
            @ Q(
                X,
                0.381 * pitch
                + 0.041 * abs(pace)
                + 0.051 * dry
                + 0.067 * tend
                - 0.043 * seek
                + 0.061 * cup
                + 0.091 * gather
                + 0.231 * lash
                - 0.031 * sweep
                + 0.061 * return_
                + 0.216 * pain
                + 0.061 * fold
                + 0.071 * raise_
                + 0.036 * nod
                + 0.021 * guard
                - 0.021 * rest,
            )
        )
        key(f"Braid.{i}", previous.inverted() @ hair_q)
        previous = hair_q
    key(
        "Shears",
        Q(
            X,
            -0.092 * pace
            - 0.063 * cup
            - 0.118 * gather
            - 0.179 * give
            - 0.361 * drift
            - 0.129 * return_
            - 0.269 * pain
            - 0.119 * fold
            - 0.143 * nod
            - 0.371 * rest,
        )
        @ Q(
            Y,
            0.217 * pace
            + 0.149 * cup
            - 0.113 * gather
            + 0.133 * give
            + 0.081 * drift
            - 0.196 * pain
            + 0.168 * fold
            + 0.116 * raise_
            - 0.167 * rest,
        ),
    )
    key(
        "Satchel",
        Q(
            X,
            0.169 * abs(pace)
            + 0.072 * tend
            + 0.112 * gather
            + 0.236 * give
            + 0.091 * drift
            + 0.217 * pain
            + 0.113 * fold
            + 0.086 * raise_
            + 0.127 * nod
            + 0.213 * rest,
        )
        @ Q(
            Y,
            -0.181 * pace
            + 0.085 * cup
            - 0.091 * gather
            + 0.184 * give
            - 0.12 * drift
            + 0.134 * pain
            - 0.162 * fold
            + 0.141 * nod,
        ),
    )
    key(
        "Kerchief",
        Q(
            Y,
            0.126 * pace
            + 0.076 * cup
            + 0.096 * gather
            - 0.087 * give
            + 0.213 * drift
            + 0.24 * pain
            + 0.076 * fold
            + 0.111 * raise_
            + 0.159 * rest,
        )
        @ Q(
            X,
            -0.15 * abs(pace)
            - 0.142 * tend
            - 0.119 * cup
            - 0.184 * give
            - 0.152 * drift
            - 0.119 * pain
            - 0.113 * nod
            - 0.273 * rest,
        ),
    )
    for side in (-1, 1):
        s = "." + str(side)
        a, k, h = legs[s]
        step = beat("Attack", 0.184, 0.392, 0.661, 0.929) if side < 0 else 0
        target = (
            h
            + Y * (0.134 * side * walk * cos(p) - 0.249 * step)
            + Z * (0.083 * max(0, side * pace) ** 2 + 0.369 * step * (1 - step))
        )
        upper, lower, ext = solve(a, k, h, target - a - shift)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted())
        key(
            "Hem" + s,
            Q(
                X,
                0.149 * side * cos(p) * walk
                - 0.251 * step
                + 0.107 * give
                + 0.074 * drift
                - 0.156 * pain
                - 0.076 * fold
                - 0.079 * nod
                - 0.177 * rest,
            )
            @ Q(
                Y,
                -side
                * (
                    0.029 * abs(pace)
                    + 0.046 * gather
                    + 0.068 * give
                    + 0.036 * drift
                    + 0.049 * pain
                    + 0.116 * rest
                ),
            ),
            Z * 0.078 * rest,
        )
    # Solve the two hands as a rigid carriage. Clip the requested
    # displacement to the reachable intersection of both arm spans,
    # preserving the relative wrist orientations and finger contact.
    aim = (
        Q(
            Z,
            -0.52 * yaw
            + 0.214 * tend
            - 0.123 * seek
            + 0.269 * cup
            - 0.283 * gather
            - 0.157 * give
            - 0.137 * drift
            + 0.121 * return_
            - 0.347 * pain
            + 0.177 * fold
            + 0.312 * raise_
            - 0.211 * nod
            + 0.174 * guard,
        )
        @ Q(
            X,
            0.053 * pace
            + 0.029 * dry
            - 0.218 * tend
            + 0.116 * seek
            + 0.057 * cup
            - 0.119 * gather
            + 0.857 * give
            + 0.386 * drift
            + 0.184 * return_
            + 0.171 * pain
            - 0.086 * fold
            + 0.101 * raise_
            + 0.198 * nod
            + 0.168 * guard
            + 0.192 * rest,
        )
        @ Q(
            Y,
            -0.06 * pace
            - 0.061 * dry
            + 0.121 * tend
            - 0.087 * seek
            - 0.299 * cup
            + 0.116 * gather
            - 0.427 * give
            - 0.389 * drift
            + 0.204 * return_
            + 0.21 * pain
            - 0.406 * fold
            + 0.394 * raise_
            - 0.391 * nod
            - 0.216 * guard
            + 0.079 * rest,
        )
    )
    center = grip + V(
        (
            0.028 * pace
            + 0.071 * tend
            - 0.046 * seek
            - 0.09 * cup
            + 0.083 * gather
            - 0.069 * give
            - 0.061 * drift
            + 0.091 * return_
            + 0.084 * pain
            - 0.029 * fold
            + 0.11 * raise_
            - 0.107 * nod
            + 0.049 * pride
            - 0.048 * guard
            + 0.043 * rest,
            -0.021 * abs(pace)
            - 0.014 * tend
            + 0.041 * seek
            - 0.072 * cup
            + 0.018 * gather
            - 0.189 * give
            - 0.073 * drift
            + 0.039 * return_
            - 0.054 * pain
            + 0.062 * fold
            - 0.102 * raise_
            + 0.031 * nod
            - 0.054 * pride
            + 0.057 * guard
            - 0.143 * rest,
            0.019 * dry
            + 0.031 * abs(pace)
            + 0.046 * tend
            - 0.059 * seek
            - 0.107 * cup
            + 0.091 * gather
            + 0.037 * give
            - 0.066 * drift
            - 0.072 * return_
            + 0.098 * pain
            + 0.031 * fold
            + 0.268 * raise_
            - 0.154 * nod
            + 0.064 * pride
            + 0.045 * guard
            - 0.159 * rest,
        )
    )
    for iteration in range(6):
        for a, e, w, c in arms.values():
            d = center + aim @ (w - grip) - a
            margin = d.length - (e - a).length - (w - e).length + 0.002
            if margin > 0:
                center -= d.normalized() * margin
    for side in (-1, 1):
        s = "." + str(side)
        a, e, w, c = arms[side]
        d = center + aim @ (w - grip) - a
        upper, lower, ext = solve(a, e, w, d)
        key("Arm" + s, upper, ext)
        key("Forearm" + s, upper.inverted() @ lower)
        key("Hand" + s, lower.inverted() @ aim)
        for j, label in enumerate(names):
            key(
                label + s,
                Q(
                    Z,
                    side
                    * (
                        0.031 * dry
                        + 0.026 * tend
                        - 0.022 * gather
                        + 0.032 * give
                        + 0.038 * pain
                        + 0.027 * raise_
                        + 0.021 * guard
                    ),
                ),
            )
    key("Implement")
    # Ten petals unfurl in a staggered spiral. The flower remains
    # open after victory, and closes over the seeds in surrender.
    for i in range(10):
        lag = 0.008 * ((i * 3) % 10)
        bloom = beat("Attack", 0.164 + lag, 0.346 + lag, 0.597 + lag, 0.811 + lag)
        open_ = beat("Victory", 0.121 + lag, 0.338 + lag)
        radius = 1.386 + 0.177 * sin(11 * i)
        outward = right0 * cos(i * tau / 10) + across * sin(i * tau / 10)
        key(
            f"Petal.{i}",
            Q(
                axis.cross(outward).normalized(),
                radius * (0.087 * tend + bloom + open_ - 0.036 * guard),
            ),
        )
    # Emit the seed heads from the moving receptacle. The first
    # reaches the lane at frame 37. Outer seeds wind down after it.
    source = hip + shift + spine @ (center - hip + aim @ (flower - grip))
    for i in range(13):
        u = i / 12
        offset = (27.85 + 3.61 * u) / 70
        crest = (37 + 2.51 * u) / 70
        travel = ease((t - offset) / (crest - offset))
        settle = ease((t - crest) / 0.239)
        visible = beat("Attack", offset, offset + 0.029, crest + 0.089, crest + 0.232)
        angle = i * 2.412 + 4.613 * travel + 2 * settle
        radius = (0.119 + 0.144 * u + 0.221 * settle) * travel if i else 0
        if visible:
            target = V((0, -1.548 + 0.201 * u, 1.226))
            pos = source.lerp(target, travel) + V(
                (
                    radius * cos(angle),
                    0.164 * settle,
                    0.103 * sin(pi * travel) + radius * sin(angle) - 0.673 * settle,
                )
            )
        else:
            pos = hip
        name0 = f"Seed.{i}"
        key(
            name0,
            Q(Z, 0.737 * cos(angle) if visible else 0)
            @ Q(X, 0.683 * sin(angle) if visible else 0),
            pos - hip - shift,
        )
        bone = rig.pose.bones[name0]
        bone.scale = V((1, 1, 1)) * max(0.0001, visible)
        bone.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
