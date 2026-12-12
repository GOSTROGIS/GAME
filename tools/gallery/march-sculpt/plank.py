"""Viko Plank, gangway carpenter. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
import bmesh
from pathlib import Path
from math import sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/viko_plank"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Viko Plank" and len(body.data.vertices) == 20386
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
    ankle = V((side * 0.214, -side * 0.042, 0.13))
    start = hip + X * 0.109 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.121
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)


arms = {}
names = ["Thumb", "Index", "Middle", "Ring", "Little"]
digits = {}
# Lift the board by its upper edge. Lock the fingertips against
# the worn front face, with the thumb supporting the back.
grip = V((-0.317, 0.048, 1.584))
rail = V((0.921, 0.293, 0.249)).normalized()
depthRail = Z.cross(rail).normalized()
heightRail = rail.cross(depthRail)


def plank(x, y, z):
    return grip + rail * x + depthRail * y + heightRail * z


for side in (-1, 1):
    s = "." + str(side)
    a = V((side * 0.203, 0, 1.459 + 0.008 * side))
    if side < 0:
        e = V((-0.38, -0.153, 1.281))
        w = V((-0.369, -0.035, 1.576))
        rows = [
            [
                plank(0.038, -0.036, 0.027),
                plank(0.048, -0.041, 0.008),
                plank(0.063, -0.038, -0.016),
                plank(0.068, -0.029, -0.041),
            ]
        ]
        for j in range(4):
            rows.append(
                [
                    plank(0.028 - 0.026 * j - 0.003 * i, y, z)
                    for i, (y, z) in enumerate(
                        [
                            (-0.041, 0.062),
                            (-0.017, 0.081),
                            (0.019, 0.08),
                            (0.039, 0.054),
                        ]
                    )
                ]
            )
    else:
        e = V((0.454, -0.093, 1.288))
        w = V((0.233, -0.15, 1.153))
        rows = [
            [
                w + V(v)
                for v in [
                    (-0.019, -0.025, 0.029),
                    (-0.054, -0.043, 0.044),
                    (-0.081, -0.063, 0.051),
                    (-0.103, -0.073, 0.057),
                ]
            ]
        ]
        for j in range(4):
            rows.append(
                [
                    w
                    + V(
                        (
                            -0.068 - 0.062 * t + 0.006 * j,
                            -0.058 - 0.023 * t - 0.011 * sin(pi * t),
                            0.021 - 0.022 * j - 0.036 * t - 0.009 * t * t,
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
joint("Implement", grip, plank(0.613, 0, 0), "Hand.-1")
joint("Foot rule", plank(-0.152, 0.031, 0), plank(-0.398, 0.031, 0), "Implement")
joint("Return", plank(-0.398, 0.059, 0), plank(0.023, 0.059, 0), "Foot rule")
joint("Tail", plank(0.621, 0.031, 0), plank(0.896, 0.031, 0), "Implement")
joint("Square", V((-0.138, -0.151, 1.109)), V((-0.214, -0.198, 0.812)), "Root")
joint("Purse", V((-0.133, 0.087, 1.119)), V((-0.206, 0.118, 0.839)), "Root")
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(966)
front = paint("Harbour", folder / "march-concepts/viko_plank.webp")
back = paint("Quayside", folder / "march-back-paintings/viko_plank-rear.webp")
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
    d = (v - mid) * 2.629
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x *= 0.995 - 0.019 * ease((-z - 0.038) / 0.041)
    z *= 1.019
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
        p += normal * 0.00269
        q += normal * 0.00269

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
        "viko_plank",
        rig,
        b,
        front,
        face,
        0.101,
        -0.201,
        1,
        False,
        0.482,
        0.00391,
        landmarks=coords,
    )
for name, rgb, rough in [
    ("Warm sclera", (0.306, 0.204, 0.158), 0.72),
    ("Hazel", (0.024, 0.014, 0.009), 0.47),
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
    lower = ease((627 * v - 58) / 4.5)
    middle = ease((627 * u - 313) / 12)
    return (
        u + 0.011 * ease((310 - 627 * u) / 12) - 0.0085 * lower * middle,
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
x = 312 - 5 * np.sin(a) * np.cos(r * pi / 2) + 4 * np.sin(5 * v + a) * np.sin(v * pi)
z = 45 - 3 * np.cos(a) * np.cos(r * pi / 2) + 2 * np.sin(10 * a + 7 * v) * (1 - r)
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

    tube(brow, lambda t: 0.0004 + 0.00387 * sin(2.92 * t), umber, 21)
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
    d = 0.101 * f
    upper = ease((v - 0.764) / 0.236)
    ridges = (
        0.009
        * sin(pi * v) ** 2
        * (max(0, cos(abs((a + pi) % tau - pi) - (0.173 + 1.466 * v)))) ** 27
    )
    r = 0.058 + 0.048 * (1 - v) ** 2 + 0.009 * f - 0.031 * upper + ridges
    front = (r + 0.005) * cos(a)
    return V(
        (
            0.009 * f + r * sin(a) * cos(d) + front * sin(d),
            -0.023 * f + r * sin(a) * sin(d) - front * cos(d) + 0.014 * (1 - v),
            1.437 + 0.267 * v,
        )
    )


cloth(neck, 60, 31, front, lambda t, v: px(317 + 6 * cos(t * tau + v), 95 - 14 * v))
b.bone = "Head"
curls = [
    material(f"Smoked oak {i}", c)
    for i, c in enumerate(
        [
            (0.014, 0.011, 0.009),
            (0.031, 0.023, 0.017),
            (0.069, 0.055, 0.047),
            (0.112, 0.104, 0.093),
            (0.188, 0.174, 0.159),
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
        (0.103 + r) * sin(a) * sin(p),
        (0.119 + r) * cos(a) * sin(p) - 0.014,
        0.011 + (0.116 + r) * cos(p),
    )


b.grid("Hair", lambda t, v: cap(t * tau, v), 43, 17, curls[0])
# Silver curls turning back over the ears, with a high central part.
for side in (-1, 1):
    for i in range(39):
        f = i / 38
        p = cap(side * (0.05 + 1.739 * f), 0.913)
        h = loc(
            side * (0.056 + 0.091 * f + 0.019 * cos(3 * i)),
            0.111 - 0.133 * f,
            0.147 - 0.102 * f + 0.009 * cos(4 * i),
        )
        r = loc(
            side * (0.072 - 0.006 * f + 0.023 * sin(6 * i)),
            -0.081 - 0.063 * f,
            0.079 - 0.153 * f,
        )

        def comb(t):
            return arc(p, h, r, t) + (0.008 * sin(t * pi)) * (
                Z * sin(16 * t + i * 2.361) + right * cos(13 * t + 1.715 * i)
            )

        lock(comb, 0.0128, i % 3, 42)
        tube(
            lambda t: comb(t) + up * 0.006 + right * 0.008 * side,
            lambda t: 0.00215 * sin(pi * t),
            curls[2 + i % 3],
            41,
        )
    for i in range(24):
        a = side * (1.021 + 0.086 * i)
        p = cap(a, 0.535)
        q = loc(
            side * 0.158 * cos(0.065 * i),
            0.001 - 0.218 * sin(0.073 * i),
            0.041 - 0.073 * sin(0.13 * i),
        )
        h = loc(
            0.068 * side * cos(0.065 * i),
            -0.029 - 0.077 * sin(0.081 * i),
            -0.114 + 0.036 * cos(i),
        )
        lock(
            lambda t: arc(p, q, h, t)
            + 0.012 * (right * sin(16 * t + i) + forward * cos(13 * t + i * 0.388)),
            0.0103,
            i % 4,
            37,
        )
    # Sideburns follow the measured jaw. Vary pointed salt-and-pepper
    # tufts across the chin, leaving a visible gap at the lower lip.
    ids = [234, 93, 132, 58, 172, 136, 150, 149, 176, 148, 152]
    if side > 0:
        ids = [mirror[i] for i in ids]

    def along(t):
        i = max(0, min(9, int(10 * t)))
        return points[ids[i]].lerp(points[ids[i + 1]], 10 * t - i)

    for j in range(58):
        t = j / 58
        p = along(t)
        out = right * side * cos(t * pi / 2) + forward * sin(t * pi / 2)
        head = (
            p
            + up * (0.014 + 0.017 * abs(sin(6 * t)) + 0.008 * cos(2 * j))
            + out * 0.006
            - right * 0.006 * side
        )
        end = p - up * (0.012 + 0.011 * t + 0.013 * sin(j * 4.2) ** 2) + out * 0.004
        lock(
            lambda t: arc(head, p + out * 0.024, end, t)
            + right * 0.004 * sin(9 * t + j * 2.71),
            0.0089,
            j % 3,
            15,
        )
    for j in range(23):
        f = j / 23
        p = points[0] + up * (0.009 + 0.004 * f) + right * side * 0.003 * f
        r = (
            points[61 if side < 0 else 291]
            + up * (0.009 - 0.023 * f)
            + right * side * (0.009 + 0.004 * f)
        )
        lock(
            lambda t: arc(
                p, points[0] + up * 0.016 + forward * 0.011 + right * side * 0.019, r, t
            )
            + up * 0.0017 * sin(11 * t + j),
            0.00341,
            1 + j % 4,
            13,
        )
    for j in range(12):
        p = loc(0.076 * side, 0.011, 0.027 - 0.007 * j)
        r = along(0.301) + right * side * 0.008
        lock(
            lambda t: arc(p, loc(0.093 * side, 0.026, -0.039), r, t), 0.0067, j % 3, 18
        )
    for j in range(31):
        f = j / 31
        p = cap(side * (0.169 + 1.417 * f), 0.945)
        r = loc(
            side * (0.017 + 0.112 * f),
            0.076 - 0.077 * f,
            0.094 - 0.089 * f + 0.011 * cos(7 * j),
        )
        h = loc(side * (0.069 + 0.056 * f), 0.106 - 0.046 * f, 0.146 - 0.088 * f)
        lock(
            lambda t: arc(r, h, p, t)
            + 0.006 * right * cos(9 * t + j)
            + 0.008 * up * sin(12 * t + j * 2),
            0.008,
            j % 4,
            23,
        )
        a = along(0.43 + 0.559 * f)
        q = a + up * 0.028 + forward * 0.01 + right * 0.009 * side
        z = a - up * (0.021 + 0.021 * sin(4 * j) ** 2) + forward * 0.014
        lock(
            lambda t: arc(q, a + forward * 0.023, z, t)
            + right * 0.003 * cos(11 * t + j),
            0.0047,
            j % 5,
            19,
        )
# Loose crown over the part and down the nape.
for i in range(48):
    f = i / 47
    x = 0.163 * (f - 0.5)
    a = cap(0.774 * (2 * f - 1), 0.938)
    q = loc(x - 0.014, 0.098, 0.187 - 0.035 * (2 * f - 1) ** 2)
    mid = loc(x, -0.026, 0.129 - 0.032 * (2 * f - 1) ** 2)
    h = loc(x + 0.024, -0.188, 0.086)
    z = loc(0.967 * x, -0.106, -0.081)

    def crown(t):
        p = arc(a, q, mid, 2 * t) if t < 0.5 else arc(mid, h, z, 2 * t - 1)
        return (
            p
            + up * 0.005 * cos(16 * t + 2 * i)
            + right * 0.007 * sin(18 * t + i * 0.697)
        )

    lock(crown, 0.0099, i % 3, 39)
    if i % 3 == 0:
        tube(lambda t: crown(t) + up * 0.007 - forward * 0.003, 0.0017, curls[3], 33)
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
            (392 if side > 0 else 214) + 9 * sin(t * tau),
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
            0.067
            + 0.004 * v
            + 0.008 * cos(7 * a + v * 4)
            + 0.008 * cos(v * 29 + 4 * sin(a)) * (1 - v)
        )
        return p + V((r * sin(a), -(r + 0.003) * cos(a), 0.017 * sin(a * 3 + v * 8)))

    cloth(
        boot,
        33,
        19,
        back,
        lambda t, v: px((244 if side > 0 else 384) + 8 * sin(t * tau), (571 - 51 * v)),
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
            0.101
            + 0.017 * v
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
        lambda t, v: px((376 if side > 0 else 258) + 19 * sin(t * tau), 475 - 28 * v),
    )
    for k0 in (0, 1):
        tube(lambda t: cuff(t, k0), 0.0061, knot, 39)
    for j in range(15):
        tube(lambda t: cuff((j + 0.552 * t) / 15, 0.089), 0.0019, hemp, 6)
    b.bone = "Thigh" + s

    def thigh(t, v):
        u = t * tau
        r = 0.121 + 0.009 * cos(u * 8 + v * 2) + 0.012 * cos(v * 9 + 3 * sin(4 * u))
        return k.lerp(a, -0.102 + 1.277 * v) + V(
            (r * sin(u), -(r + 0.018 * v) * cos(u), 0.032 * sin(v * 3 + u))
        )

    cloth(thigh, 41, 21, front, lambda t, v: px(378 + 16 * sin(t * tau), 399 - 122 * v))
    sphere(k, (0.106, 0.111, 0.117), night, 15)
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
    lambda t, v: px(364 + 7 * sin(6 * tau * t + v * 2), 161 - 43 * v),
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


cloth(band, 44, 11, front, lambda t, v: px(305 + 6 * sin(11 * t + v), 134 - 13 * v))
b.grid("Collar backing", lambda t, v: band(t, 1).lerp(V((0, 0, 1.537)), v), 44, 4, hemp)
tube(lambda t: band(t, 1), 0.003, hemp, 41)
# Split leather apron, waist strap and twin shoulder braces.
umberHide = material("Scuffed hide", (0.095, 0.046, 0.024))
for side in (-1, 1):
    for rear in (0, 1):

        def brace(t, v):
            a = (
                pi + side * (0.423 - 0.963 * v + 0.198 * t)
                if rear
                else side * (0.434 + 0.357 * v + 0.196 * t)
            )
            r = 0.143 + 0.033 * sin(v * pi) + 0.013 * t - 0.043 * v**5
            return V(((r + 0.033) * sin(a), -r * cos(a), 1.162 + 0.359 * v - 0.007 * t))

        cloth(brace, 7, 23, front, lambda t, v: px(331 + 7 * t, 149 - 17 * v))
        for k in (0, 1):
            tube(lambda t: brace(k, t), 0.0046, worn, 26)
            for j in range(14):
                tube(lambda t: brace(k, (j + 0.441 * t) / 14), 0.0015, hemp, 5)
        if not rear:
            p = brace(0.461, 0.393)
            loop(p - Y * 0.011, X * 0.023, Z * 0.017, 0.0042, brass, 17)

            def top(t, v):
                return arc(
                    brace(t, 1),
                    V((0.158 * side, 0, 1.536)),
                    V((0.085 * side, 0.091, 1.494)),
                    v,
                )

            cloth(top, 7, 17, front, lambda t, v: px(328 + 6 * t, 127 + 13 * v))
            for k in (0, 1):
                tube(lambda t: top(k, t), 0.0044, worn, 17)

    def neckband(t, v):
        return V(
            (
                side * (0.073 + 0.067 * t + 0.058 * v),
                -0.141 + 0.103 * v + 0.011 * sin(t * pi),
                1.381 + 0.167 * v + 0.017 * sin(pi * t) - 0.028 * t,
            )
        )

    cloth(neckband, 14, 16, front, lambda t, v: px(390 + 12 * t, 109 + 17 * v))
    tube(lambda t: neckband(0, t), 0.0044, knot, 21)


def bib(t, v):
    a = (t - 0.5) * (2.721 - 1.415 * v)
    r = (
        0.178
        + 0.019 * cos(4 * v)
        + 0.006 * sin(7 * a + v * 6)
        + 0.007 * cos(a * 9 + v * 8)
    )
    return V(
        (
            (r + 0.024) * sin(a),
            -r * cos(a),
            1.133 + 0.227 * v + 0.018 * cos(4 * a + 2 * v),
        )
    )


cloth(bib, 37, 17, front, lambda t, v: px(289 + 35 * t, 194 - 34 * v))
for k in (0, 1):
    tube(lambda t: bib(k, t), 0.0042, worn, 23)
tube(lambda t: bib(t, 1), 0.005, knot, 42)
for j in range(21):
    tube(lambda t: bib((j + 0.57 * t) / 21, 1) - Y * 0.0049, 0.0016, hemp, 4)
for t in (0.067, 0.933):
    sphere(bib(t, 0.962) - Y * 0.004, (0.009,) * 3, brass, 8)
b.bone = "Hem.1"


def apron(a, v):
    r = 0.216 + 0.137 * v + 0.013 * sin(11 * a + v * 4) + 0.016 * cos(6 * a + v * 3)
    return V(
        (
            r * sin(a),
            -(r - 0.046 * v) * cos(a),
            1.134 - v * (0.484 + 0.019 * sin(7 * a) + 0.009 * cos(21 * a)),
        )
    )


for i in range(2):

    def panel(t, v):
        return apron((t - 0.5) * (3.377 - 0.566 * v) + pi * i, v)

    cloth(
        panel,
        64,
        23,
        front if not i else back,
        lambda t, v: px((286 + 64 * t) if i == 0 else 266 + 63 * t, 316 + 37 * v),
    )
    for k in (0, 1):
        tube(lambda t: panel(k, t), 0.0061, knot, 26)
    for j in range(37):
        tube(
            lambda t: panel(j / 37, 1)
            + V((0.008 * sin(t * 8), 0.011 * t, -0.037 * t * sin(7 * j) ** 2)),
            0.0024,
            worn,
            8,
        )
b.bone = "Root"


def belt(t, v):
    a = t * tau
    return V(
        (
            (0.224 + 0.014 * v) * sin(a),
            -(0.194 + 0.028 * v) * cos(a),
            1.194 - 0.127 * v + 0.028 * sin(2 * a + 2 * v),
        )
    )


cloth(belt, 58, 9, front, lambda t, v: px(310 + 9 * sin(t * tau), 205 + 9 * v))
for k in (0, 1, 0.519):
    tube(lambda t: belt(t, k), 0.0073, worn if k == 1 else knot, 57)
loop(belt(-0.044, 0.489) - Y * 0.014, X * 0.038, Z * 0.031, 0.0059, brass, 22)
for i in range(19):
    sphere(belt(i / 19, 0.536), (0.0092,) * 3, iron, 8)
# Three iron-capped chalk holders in fitted leather channels.
for j in range(3):
    p = V((0.004 + 0.047 * j, -0.237, 1.091 - 0.01 * j))

    def chalk(t):
        return p + V((0.016 * t, -0.074 * t, -0.169 * t))

    tube(chalk, 0.0183, wood, 11)
    tube(lambda t: chalk(0.075 + 0.124 * t), 0.02, iron, 8)
    sphere(p, (0.017, 0.017, 0.014), iron, 9)
    tube(lambda t: chalk(0.82 + 0.213 * t), 0.022, iron, 8)
    for i in (0, 1):
        loop(chalk(0.329 + 0.093 * i), X * 0.023, Y * 0.024, 0.0058, knot, 16)
b.bone = "Purse"


def bag(t, v):
    a = t * tau
    return V(
        (
            -0.171 + 0.113 * sin(a) - 0.038 * v,
            0.166 + 0.056 * v - 0.071 * cos(a),
            1.127 - 0.246 * v + 0.017 * sin(4 * a + v),
        )
    )


cloth(bag, 34, 14, back, lambda t, v: px(261 + 17 * sin(t * tau), 284 + 37 * v))
for end in (0, 1):
    b.grid(
        "Lining",
        lambda t, v: bag(t, end).lerp((bag(0.25, end) + bag(0.75, end)) * 0.5, v),
        34,
        4,
        knot,
    )
    tube(lambda t: bag(t, end), 0.0048, worn, 32)


def flap(t, v):
    return bag(0.25 + 0.5 * t, 0.511 * v + 0.177 * v * sin(t * pi)) + Y * 0.013


cloth(flap, 22, 7, back, lambda t, v: px(245 + 28 * t, 273 + 12 * v))
tube(lambda t: flap(t, 1), 0.0049, worn, 24)
sphere(flap(0.5, 0.814), (0.012,) * 3, brass, 10)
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
        lambda t, v: px(381 + 9 * sin(t * tau), 129 + 26 * v),
    )
    b.bone = "Arm" + s
    along = (e - a).normalized()
    cross = along.cross(Y).normalized()
    depth = along.cross(cross)

    def sleeve(t, v):
        u = t * tau
        r = (
            0.083
            + 0.023 * sin(pi * v)
            + 0.007 * sin(8 * u + v * 3)
            + 0.007 * cos(21 * v + 2 * sin(4 * u))
        )
        return a.lerp(e, -0.084 + 1.019 * v) + r * (cross * sin(u) + depth * cos(u))

    cloth(
        sleeve,
        37,
        23,
        front,
        lambda t, v: px(395 + 14 * sin(t * tau + 2 * v), 106 + 41 * v),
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
            0.062
            - 0.031 * v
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
            434 - 32 * v + 5 * sin(t * tau + 0.58 * v),
            164 + 41 * v + 1 * sin(t * tau + 0.58 * v),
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


# Worn boxwood rule. Cross-section loops cut the sharp arrises down
# on each leaf, including the smaller folding return on the back.
def board(origin, end, y, w, h):
    section = [
        (-w, -h + 0.005),
        (-w, h - 0.005),
        (-w + 0.005, h),
        (w - 0.005, h),
        (w, h - 0.005),
        (w, -h + 0.005),
        (w - 0.005, -h),
        (-w + 0.005, -h),
    ]
    for i, (j, k) in enumerate(zip(section, section[1:] + section[:1])):

        def surface(t, v):
            return plank(
                origin + (end - origin) * t,
                y + j[0] + (k[0] - j[0]) * v,
                j[1] + (k[1] - j[1]) * v,
            )

        if i == 0:
            cloth(
                surface,
                23,
                5,
                front,
                lambda t, v: px(127 + 51 * t, 146 - 14 * t - 26 * v),
            )
        elif i == 4:
            cloth(
                surface,
                21,
                5,
                back,
                lambda t, v: px(186 + 41 * t, 34 + 14 * t + 21 * v),
            )
        else:
            b.grid("Arris", surface, 2, 2, pale if i % 2 else wood)
    for x in (origin, end):
        for j, k in zip(section, section[1:] + section[:1]):
            b.grid(
                "End grain",
                lambda t, v: plank(
                    x,
                    y + v * (j[0] + (k[0] - j[0]) * t),
                    v * (j[1] + (k[1] - j[1]) * t),
                ),
                2,
                2,
                knot,
            )
    for i in range(1, int((end - origin) / 0.015)):
        x = origin + 0.015 * i
        tube(
            lambda t: plank(
                x,
                y - w,
                h - 0.005 - (0.012 + 0.012 * (i % 5 == 0) + 0.011 * (i % 10 == 0)) * t,
            ),
            0.00147,
            night,
            5,
        )
    for x in (origin + 0.017, end - 0.017):
        for size, z in ((0.004, 0.023), (0.006, -0.023)):
            for side in (-1, 1):
                sphere(plank(x, y + w * side, z), (size,) * 3, iron, 8)
    for i in range(9):
        x = rng.uniform(origin + 0.009, end - 0.075)
        z = rng.uniform(-0.027, 0.012)
        tube(
            lambda t: plank(x + 0.052 * t, y - w, z + 0.001 * sin(8 * t + i)),
            lambda t: 0.00014 + 0.00081 * sin(pi * t),
            knot,
            6,
        )


def hinge(x, y):
    for j in range(5):
        tube(
            lambda t: plank(x, y, -0.057 + 0.0228 * (j + t)),
            0.011 if j % 2 else 0.013,
            brass if j % 2 else iron,
            5,
        )
    for s in (-1, 1):
        sphere(plank(x, y, 0.057 * s), (0.012, 0.012, 0.005), brass, 9)


b.bone = "Implement"
board(-0.149, 0.618, 0, 0.023, 0.054)
for x in (-0.152, 0.621):
    hinge(x, 0.028)
    for side in (-1, 1):
        b.grid(
            "Hinge plate",
            lambda t, v: plank(
                x + side * (0.003 + 0.032 * t), -0.025, -0.045 + 0.09 * v
            ),
            3,
            3,
            brass,
        )
        loop(
            plank(x + 0.019 * side, -0.026, 0),
            rail * 0.013,
            heightRail * 0.029,
            0.0017,
            iron,
            19,
        )
        for z in (-0.023, 0.023):
            sphere(plank(x + 0.017 * side, -0.027, z), (0.006, 0.005, 0.006), brass, 8)
b.bone = "Foot rule"
board(-0.396, -0.155, 0, 0.023, 0.054)
hinge(-0.398, 0.039)
b.bone = "Return"
board(-0.398, 0.023, 0.059, 0.011, 0.041)
b.bone = "Tail"
board(0.624, 0.896, 0, 0.023, 0.054)
b.bone = "Square"
# Twin beams of a marking gauge in its belt loop.
for i in range(2):
    p = V((-0.22 + 0.086 * i, -0.185 - 0.041 * i, 1.065 + 0.039 * i))

    def rod(t):
        return p + V((0.022 * t, -0.083 * t, -0.333 * t))

    tube(rod, 0.018, wood, 9)
    loop(rod(0.277), X * 0.022, Y * 0.025, 0.008, iron, 18)
    for j in range(14):
        tube(
            lambda t: rod(0.041 + 0.061 * j) + V((0.011 * t, -0.017, 0)),
            0.0017,
            night,
            4,
        )
    sphere(rod(1), (0.018, 0.019, 0.008), brass, 9)
tube(
    lambda t: V((-0.251 + 0.159 * t, -0.194 - 0.082 * t, 0.958 + 0.059 * t)),
    0.022,
    pale,
    12,
)
for i in (0.198, 0.743):
    sphere(
        V((-0.251 + 0.159 * i, -0.217 - 0.082 * i, 0.958 + 0.059 * i)),
        (0.009,) * 3,
        iron,
        10,
    )
finish(body, rig, None)
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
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
counts = dict(Idle=116, Move=42, Attack=76, Hit=21, Victory=94, Yield=64)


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
    # Sight along the grain, draw the elbow up, clear the shoulder
    # and flip the return leaf on the last third of the forward step.
    breathe = sin(p) * (name == "Idle")
    squint = beat("Idle", 0.036, 0.183, 0.282, 0.443)
    count = beat("Idle", 0.351, 0.589, 0.678, 0.921)
    bend = beat("Attack", 0.018, 0.173, 0.204, 0.343)
    rise = beat("Attack", 0.106, 0.295, 0.316, 0.481)
    lunge = beat("Attack", 0.291, 41 / 76, 41 / 76, 0.741)
    turn = beat("Attack", 0.149, 0.39, 0.685, 0.931)
    flip = beat("Attack", 0.326, 0.519, 0.602, 0.791)
    returnUp = beat("Attack", 0.574, 0.755, 0.769, 0.966)
    hit = beat("Hit", 0.002, 0.149, 0.212, 0.572)
    wince = beat("Hit", 0.163, 0.459, 0.542, 0.967)
    check = beat("Victory", 0.025, 0.192, 0.283, 0.478)
    lift = beat("Victory", 0.213, 0.462, 0.707, 0.918)
    wave = beat("Victory", 0.402, 0.556, 0.662, 0.859)
    nod = beat("Victory", 0.747, 0.981)
    lay = beat("Yield", 0.01, 0.487)
    kneel = beat("Yield", 0.339, 0.952)
    shift = V(
        (
            0.051 * pace
            - 0.025 * squint
            + 0.021 * count
            + 0.073 * bend
            - 0.084 * rise
            - 0.038 * lunge
            + 0.044 * returnUp
            + 0.089 * hit
            - 0.053 * wince
            + 0.034 * check
            - 0.029 * lift
            + 0.047 * wave
            - 0.039 * nod
            - 0.048 * lay
            + 0.086 * kneel,
            -0.012 * breathe
            + 0.027 * squint
            - 0.035 * count
            + 0.064 * bend
            + 0.023 * rise
            - 0.191 * lunge
            - 0.049 * returnUp
            + 0.11 * hit
            - 0.067 * wince
            - 0.047 * check
            + 0.019 * lift
            + 0.029 * wave
            - 0.044 * nod
            - 0.079 * lay
            - 0.061 * kneel,
            -0.033 * pace**2
            - 0.008 * breathe
            - 0.014 * squint
            - 0.021 * count
            - 0.091 * bend
            - 0.029 * rise
            - 0.088 * lunge
            - 0.037 * returnUp
            - 0.091 * hit
            - 0.113 * wince
            - 0.034 * check
            + 0.013 * lift
            - 0.017 * wave
            - 0.014 * nod
            - 0.057 * lay
            - 0.172 * kneel,
        )
    )
    yaw = (
        -0.162 * pace
        - 0.153 * squint
        + 0.142 * count
        - 0.221 * bend
        - 0.173 * rise
        + 0.283 * lunge
        + 0.174 * returnUp
        - 0.351 * hit
        + 0.137 * wince
        + 0.169 * check
        - 0.117 * lift
        + 0.207 * wave
        - 0.164 * nod
        + 0.24 * lay
        - 0.21 * kneel
    )
    pitch = (
        0.069 * pace**2
        + 0.033 * breathe
        - 0.061 * squint
        + 0.114 * count
        + 0.16 * bend
        - 0.137 * rise
        + 0.199 * lunge
        + 0.093 * returnUp
        - 0.21 * hit
        + 0.287 * wince
        + 0.084 * check
        - 0.141 * lift
        + 0.032 * wave
        + 0.087 * nod
        + 0.102 * lay
        + 0.311 * kneel
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, pitch)
        @ Q(
            Y,
            0.062 * pace
            - 0.071 * squint
            + 0.104 * count
            + 0.131 * bend
            - 0.121 * rise
            - 0.042 * lunge
            + 0.092 * returnUp
            + 0.146 * hit
            - 0.198 * wince
            + 0.089 * check
            + 0.114 * lift
            - 0.132 * wave
            - 0.112 * nod
            - 0.142 * lay
            + 0.161 * kneel,
        )
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.831 * yaw
            - 0.31 * squint
            + 0.47 * count
            - 0.24 * bend
            - 0.32 * rise
            - 0.09 * lunge
            - 0.431 * returnUp
            + 0.38 * hit
            - 0.31 * wince
            + 0.278 * check
            - 0.219 * lift
            + 0.213 * wave
            - 0.177 * nod
            - 0.29 * lay
            + 0.159 * kneel,
        )
        @ Q(
            X,
            0.03 * pace
            - 0.06 * breathe
            - 0.14 * squint
            + 0.412 * count
            + 0.094 * bend
            - 0.067 * rise
            - 0.136 * lunge
            + 0.117 * returnUp
            - 0.227 * hit
            + 0.261 * wince
            + 0.231 * check
            - 0.207 * lift
            - 0.124 * wave
            + 0.173 * nod
            + 0.243 * lay
            + 0.391 * kneel,
        )
        @ Q(
            Y,
            0.079 * squint
            - 0.186 * count
            + 0.19 * bend
            - 0.189 * rise
            + 0.064 * lunge
            + 0.177 * hit
            - 0.166 * wince
            + 0.087 * check
            - 0.117 * wave
            + 0.115 * nod
            + 0.145 * lay
            - 0.138 * kneel,
        ),
    )
    clatter = (
        0.146 * pace
        + 0.01 * breathe
        - 0.078 * squint
        + 0.085 * count
        - 0.171 * bend
        + 0.158 * rise
        - 0.17 * lunge
        + 0.169 * returnUp
        + 0.239 * hit
        - 0.176 * wince
        + 0.153 * check
        - 0.128 * lift
        + 0.176 * wave
        - 0.116 * nod
        + 0.155 * lay
        - 0.17 * kneel
    )
    key(
        "Square",
        Q(Y, clatter)
        @ Q(
            X,
            -0.165 * abs(pace)
            - 0.131 * bend
            - 0.273 * lunge
            - 0.098 * returnUp
            - 0.218 * hit
            - 0.204 * wince
            - 0.144 * check
            - 0.097 * lift
            - 0.194 * lay
            - 0.212 * kneel,
        ),
    )
    key(
        "Purse",
        Q(Y, -0.826 * clatter)
        @ Q(
            X,
            0.171 * abs(pace)
            + 0.087 * bend
            + 0.14 * rise
            + 0.211 * lunge
            + 0.171 * returnUp
            + 0.183 * hit
            + 0.148 * wince
            + 0.144 * lift
            + 0.228 * kneel,
        ),
    )
    for side in (-1, 1):
        s = "." + str(side)
        a, k, h = legs[s]
        step = beat("Attack", 0.227, 0.437, 0.597, 0.886) if side < 0 else 0
        target = (
            h
            + Y * (0.141 * side * walk * cos(p) - 0.329 * step)
            + Z * (0.086 * max(0, side * pace) ** 2 + 0.414 * step * (1 - step))
        )
        upper, lower, ext = solve(a, k, h, target - a - shift)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted())
        key(
            "Hem" + s,
            Q(
                X,
                0.183 * side * cos(p) * walk
                - 0.238 * step
                - 0.157 * bend
                + 0.063 * rise
                + 0.174 * lunge
                - 0.084 * returnUp
                - 0.128 * hit
                - 0.167 * wince
                - 0.107 * check
                + 0.086 * lift
                - 0.276 * kneel,
            )
            @ Q(
                Y,
                -side
                * (
                    0.086 * abs(pace)
                    + 0.093 * bend
                    + 0.077 * lunge
                    + 0.091 * hit
                    + 0.076 * wince
                    + 0.087 * lay
                    + 0.171 * kneel
                ),
            ),
            Z * 0.078 * kneel,
        )
        a, e, w, c = arms[side]
        if side < 0:
            # Board stays aft until the top rail clears his head.
            point = grip + V(
                (
                    -0.029 * abs(pace)
                    - 0.044 * squint
                    - 0.017 * count
                    - 0.036 * bend
                    - 0.082 * rise
                    - 0.131 * turn
                    - 0.089 * returnUp
                    - 0.093 * hit
                    - 0.084 * wince
                    - 0.057 * check
                    - 0.142 * lift
                    + 0.073 * wave
                    - 0.102 * lay,
                    0.023 * pace
                    - 0.014 * breathe
                    + 0.019 * squint
                    + 0.028 * count
                    + 0.019 * bend
                    - 0.053 * rise
                    - 0.248 * turn
                    - 0.083 * returnUp
                    - 0.036 * hit
                    + 0.027 * wince
                    + 0.029 * check
                    - 0.069 * lift
                    - 0.093 * wave
                    - 0.277 * lay
                    - 0.091 * kneel,
                    0.028 * abs(pace)
                    + 0.01 * breathe
                    + 0.037 * squint
                    + 0.021 * count
                    + 0.037 * bend
                    + 0.226 * rise
                    + 0.061 * turn
                    + 0.131 * returnUp
                    + 0.124 * hit
                    + 0.034 * wince
                    + 0.027 * check
                    + 0.367 * lift
                    + 0.057 * wave
                    - 0.086 * lay
                    - 0.29 * kneel,
                )
            )
            rotation = Q(
                Z,
                0.043 * pace
                + 0.067 * squint
                - 0.038 * count
                + 0.073 * bend
                + 0.239 * rise
                + 1.178 * turn
                + 0.11 * returnUp
                + 0.562 * hit
                + 0.22 * wince
                + 0.04 * check
                + 0.193 * lift
                - 0.139 * wave
                + 1.136 * lay,
            ) @ Q(
                depthRail,
                0.032 * pace
                + 0.05 * squint
                - 0.086 * count
                + 0.048 * bend
                - 0.107 * rise
                + 0.361 * turn
                - 0.173 * returnUp
                - 0.143 * hit
                + 0.029 * wince
                - 0.239 * lift
                + 0.519 * wave
                + 0.293 * lay
                - 0.817 * kneel,
            )
            if lunge:
                lock = Q(Z, 1.564) @ Q(depthRail, 0.214)
                world = V(
                    (
                        0,
                        -1.501 - 0.041 * beat("Attack", 0.449, 41 / 76, 41 / 76, 0.606),
                        1.237,
                    )
                ) - lock @ (-0.819 * rail + 0.059 * depthRail)
                point = point.lerp(
                    hip + spine.inverted() @ (world - hip - shift), lunge
                )
                rotation = rotation.slerp(spine.inverted() @ lock, lunge)
            d = point + rotation @ (w - grip) - a
        else:
            d = (
                w
                - a
                + V(
                    (
                        0.038 * abs(pace)
                        + 0.03 * squint
                        + 0.092 * count
                        + 0.125 * bend
                        + 0.051 * rise
                        + 0.283 * lunge
                        + 0.089 * returnUp
                        + 0.118 * hit
                        + 0.049 * wince
                        + 0.097 * check
                        + 0.166 * lift
                        + 0.092 * wave
                        + 0.059 * nod
                        + 0.143 * lay
                        + 0.026 * kneel,
                        0.093 * walk * cos(p)
                        - 0.019 * squint
                        - 0.169 * count
                        - 0.131 * bend
                        - 0.197 * rise
                        + 0.333 * lunge
                        - 0.112 * returnUp
                        - 0.139 * hit
                        - 0.163 * wince
                        - 0.21 * check
                        - 0.159 * lift
                        - 0.121 * wave
                        - 0.034 * nod
                        - 0.124 * lay
                        - 0.102 * kneel,
                        0.037 * pace
                        + 0.015 * breathe
                        + 0.027 * squint
                        - 0.063 * count
                        + 0.083 * bend
                        + 0.177 * rise
                        - 0.061 * lunge
                        + 0.188 * returnUp
                        + 0.286 * hit
                        + 0.099 * wince
                        + 0.078 * check
                        + 0.169 * lift
                        + 0.422 * wave
                        + 0.052 * nod
                        - 0.197 * lay
                        + 0.064 * kneel,
                    )
                )
            )
            rotation = Q(
                Y,
                0.154 * pace
                - 0.061 * squint
                - 0.297 * count
                + 0.262 * bend
                + 0.479 * rise
                - 0.213 * lunge
                + 0.363 * returnUp
                + 0.943 * hit
                + 0.254 * wince
                + 0.489 * check
                + 0.369 * lift
                + 1.275 * wave
                + 0.128 * nod
                - 0.717 * lay
                + 0.128 * kneel,
            ) @ Q(
                Z,
                0.296 * walk * cos(p)
                + 0.193 * count
                + 0.277 * bend
                + 0.344 * rise
                - 1.746 * lunge
                + 0.143 * returnUp
                + 0.172 * hit
                + 0.219 * wince
                + 0.214 * check
                + 0.408 * lift
                + 0.13 * wave
                - 0.172 * lay,
            )
        d = d.normalized() * min(d.length, (e - a).length + (w - e).length - 0.003)
        upper, lower, ext = solve(a, e, w, d)
        key("Arm" + s, upper, ext)
        key("Forearm" + s, upper.inverted() @ lower)
        key("Hand" + s, lower.inverted() @ rotation)
        for j, label in enumerate(names):
            angle = (
                0.017 * clatter
                if side < 0
                else (
                    0.049 * pace
                    + 0.046 * count
                    + 0.03 * bend
                    + 0.151 * rise
                    - 0.127 * lunge
                    + 0.207 * hit
                    + 0.16 * wince
                    + 0.281 * check
                    - 0.19 * wave
                    + 0.19 * lay
                    + 0.117 * kneel
                )
            )
            key(label + s, Q(Y, -angle * (0.72 + 0.127 * j)))
    key("Implement")
    key("Foot rule", Q(heightRail, 0.046 * (rise + hit + lay)))
    key("Return", Q(heightRail, pi * flip + 0.29 * wave + 0.128 * hit + 0.095 * rise))
    key(
        "Tail",
        Q(
            heightRail,
            0.021 * abs(pace)
            + 0.069 * rise
            + 0.137 * returnUp
            + 0.14 * hit
            + 0.487 * wave
            + 0.174 * kneel,
        ),
    )


bake(rig, tuple(counts.values()), pose)
