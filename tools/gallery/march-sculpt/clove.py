"""Fira Clove, cellar cat minder. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
import bmesh
from pathlib import Path
from math import sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/fira_clove"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Fira Clove" and len(body.data.vertices) == 29825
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
    ankle = V((side * 0.188, -side * 0.104, 0.13))
    start = hip + X * 0.109 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.121
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)


arms = {}
names = ["Thumb", "Index", "Middle", "Ring", "Little"]
digits = {}
# Wrist holding the upright bow of the basket. Second hand curled
# around the waist, with the thumb resting on the sash.
grip = V((0.537, -0.177, 0.859))
basket = grip - Z * 0.19
for side in (-1, 1):
    s = "." + str(side)
    a = V((side * 0.174, 0, 1.463))
    if side > 0:
        e = V((0.289, 0.009, 1.176))
        w = grip + V((-0.026, 0.034, 0.084))
        rows = [
            [
                grip + V(v)
                for v in [
                    (-0.041, 0.034, 0.049),
                    (-0.059, 0.009, 0.027),
                    (-0.061, -0.009, 0.019),
                    (-0.051, -0.028, 0.003),
                ]
            ]
        ]
        for i in range(4):
            rows.append(
                [
                    grip
                    + V(
                        (
                            -0.029 + 0.022 * i + 0.004 * t,
                            -0.009 - 0.026 * sin(pi * t) + 0.027 * t * t,
                            0.049 - 0.081 * t,
                        )
                    )
                    for t in (0, 0.333, 0.667, 1)
                ]
            )
    else:
        e = V((-0.417, -0.053, 1.278))
        w = V((-0.226, -0.122, 1.169))
        rows = [
            [
                w + V(v)
                for v in [
                    (0.019, -0.023, 0.027),
                    (0.046, -0.042, 0.054),
                    (0.068, -0.056, 0.062),
                    (0.083, -0.062, 0.057),
                ]
            ]
        ]
        for i in range(4):
            rows.append(
                [
                    w
                    + V(
                        (
                            0.054 + 0.075 * t - 0.009 * abs(i - 1),
                            -0.053 - 0.039 * t - 0.009 * sin(t * pi),
                            0.021 - 0.019 * i - 0.037 * t + 0.011 * sin(pi * t),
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
    joint("Hem" + s, hip + X * 0.089 * side, hip + X * 0.224 * side - Z * 0.703, "Root")
joint("Implement", grip, basket, "Hand.1")
joint("Wicker", basket, basket - Z * 0.192, "Implement")
joint("Keys", V((-0.019, -0.183, 1.074)), V((-0.03, -0.271, 0.863)), "Root")
joint("Pouch", V((-0.167, -0.119, 1.121)), V((-0.257, -0.141, 0.911)), "Root")
joint("Apron", V((0.087, -0.191, 1.124)), V((0.101, -0.376, 0.556)), "Root")
# Calico. Keep four distinct chains so the front paw can reach
# independently while the hindquarters tuck up beneath the spine.
cat = V((-0.494, -0.118, 0.257))
chin = cat + V((0, -0.191, 0.081))
joint("Calico", cat, cat - Y * 0.169, "Root")
joint("Muzzle", chin, chin - Y * 0.083, "Calico")
pets = {}
for fore in (False, True):
    for side in (-1, 1):
        suffix = (".Front" if fore else ".Rear") + "." + str(side)
        a = cat + V((0.042 * side, -0.121 if fore else 0.104, 0.012))
        k = a + V((0.006 * side, 0.042 if fore else -0.079, -0.127))
        w = V((a.x + 0.003 * side, a.y + (0.003 if fore else 0.021), 0.032))
        pets[suffix] = a, k, w
        joint("Leg" + suffix, a, k, "Calico")
        joint("Shank" + suffix, k, w, "Leg" + suffix)
        joint("Paw" + suffix, w, w - Y * 0.052, "Shank" + suffix)
        if fore:
            p = chin + V((0.042 * side, 0.009, 0.039))
            joint("Ear." + str(side), p, p + V((0.013 * side, 0, 0.041)), "Muzzle")


def tail(t):
    return cat + V(
        (
            -0.066 * t + 0.044 * sin(pi * t),
            0.178 + 0.169 * sin(t * 3.239),
            0.039 + 0.361 * t - 0.031 * sin(t * 6),
        )
    )


for i in range(6):
    joint(
        f"Tail.{i}",
        tail(i / 6),
        tail((i + 1) / 6),
        "Calico" if not i else f"Tail.{i-1}",
    )
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(966)
front = paint("Underways", folder / "march-concepts/fira_clove.webp")
back = paint("Vault", folder / "march-back-paintings/fira_clove-rear.webp")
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
    n = max(3, round((0.357 if hair else 0.483) * n))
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
    d = (v - mid) * 2.366
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x *= 0.978 - 0.117 * ease((-z - 0.038) / 0.041)
    z *= 1.042
    y -= 0.003 * ease((y - 0.023) / 0.023)
    z += (
        0.0021
        * ease((abs(x) - 0.007) / 0.018)
        * ease((-z - 0.032) / 0.019)
        * (1 - ease((-z - 0.063) / 0.024))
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
        "fira_clove",
        rig,
        b,
        front,
        face,
        0.397,
        -0.169,
        1,
        False,
        0.631,
        0.00413,
        landmarks=coords,
    )
for name, rgb, rough in [
    ("Warm sclera", (0.262, 0.179, 0.136), 0.72),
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
    middle = ease((627 * u - 320) / 12)
    return (
        u + 0.014 * ease((324 - 627 * u) / 11) - 0.0085 * lower * middle,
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
x = 319 - 5 * np.sin(a) * np.cos(r * pi / 2) + 4 * np.sin(5 * v + a) * np.sin(v * pi)
z = 51 - 3 * np.cos(a) * np.cos(r * pi / 2) + 2 * np.sin(10 * a + 7 * v) * (1 - r)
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

    tube(brow, lambda t: 0.0004 + 0.00237 * sin(2.92 * t), umber, 21)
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
    d = 0.397 * f
    upper = ease((v - 0.764) / 0.236)
    ridges = (
        0.009
        * sin(pi * v) ** 2
        * (max(0, cos(abs((a + pi) % tau - pi) - (0.173 + 1.466 * v)))) ** 27
    )
    r = 0.052 + 0.061 * (1 - v) ** 2 + 0.009 * f - 0.031 * upper + ridges
    front = (r + 0.005) * cos(a)
    return V(
        (
            0.009 * f + r * sin(a) * cos(d) + front * sin(d),
            -0.023 * f + r * sin(a) * sin(d) - front * cos(d) + 0.014 * (1 - v),
            1.437 + 0.267 * v,
        )
    )


cloth(neck, 60, 31, front, lambda t, v: px(319 + 7 * cos(t * tau + v), 97 - 17 * v))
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
bun = loc(-0.007, -0.131, -0.033)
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
            56,
        )
sphere(bun, (0.068, 0.061, 0.057), curls[1], 18)
for i in range(23):
    a = i * tau / 23
    d = up * cos(a) + right * sin(a)

    def twist(t):
        return (
            bun
            + d * (0.068 * sin(pi * t) + 0.008 * sin(16 * t + a * 4))
            + forward * 0.061 * cos(pi * t)
            + (0.016 * sin(9 * t + a)) * (right * cos(a) - up * sin(a))
        )

    tube(twist, 0.0097, curls[i % 3], 28)
    lock(lambda t: twist(t) + d * 0.006, 0.0043, 1 + i % 4, 32)
# Folded cotton headscarf crossing behind the left ear.
flax = material("Flour dust", (0.407, 0.287, 0.186))


def headscarf(t, v):
    a = -2.31 + 4.563 * t
    r = 0.129 + 0.007 * sin(6 * a + v * 4) + 0.006 * sin(v * 12 + 3 * a)
    return loc(
        r * sin(a) + 0.009 * v,
        0.049 - 0.151 * v - 0.037 * (sin(a) ** 2),
        r * cos(a) + 0.017 - 0.036 * v**2 + 0.014 * sin(2 * a),
    )


# Matte linen weave with faint mineral flecks and two seam lines.
hess = front.copy()
hess.name = "Mill linen"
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
cloth(headscarf, 67, 21, hess, lambda t, v: (t, v))
for k in (0, 1):
    tube(lambda t: headscarf(t, k), 0.004, flax, 51)
p = loc(-0.109, -0.061, -0.032)
sphere(p, (0.036, 0.027, 0.025), flax, 11)
for j in range(2):

    def pennant(t, v):
        return p + V(
            (
                0.043 * t - 0.051 * v + 0.059 * v * j - 0.022,
                0.032 * sin(2.9 * t) + 0.05 * v * j,
                -v * (0.081 + 0.041 * j + 0.026 * t),
            )
        )

    cloth(pennant, 11, 13, hess, lambda t, v: (t, v))
    tube(lambda t: pennant(1, t), 0.0037, hemp, 12)
for side in (-1, 1):
    for i in range(24):
        f = i / 23
        start = cap(0.31 * side, 0.861)
        mid = loc(side * (0.052 + 0.031 * f), 0.098, 0.138 - 0.071 * f)
        end = loc(side * (0.083 + 0.012 * sin(i)), 0.008, -0.011 - 0.041 * f)
        lock(
            lambda t: arc(start, mid, end, t)
            + up * 0.007 * sin(18 * t + i * 0.716)
            + right * 0.007 * cos(17 * t + i),
            0.0076,
            i % 4,
            31,
        )
    for j in range(7):
        p = cap(0.884 * side, 0.768)
        q = loc(side * 0.119, 0.083, 0.017)
        r = loc(side * 0.089, 0.056, -0.031 - 0.042 * sin(j * 3.4))
        lock(
            lambda t: arc(p, q, r, t)
            + 0.011
            * (right * cos(t * 16 + j * 0.741) + forward * sin(17 * t + j * 0.447)),
            0.0041,
            j % 4,
            47,
        )
for i in range(27):
    p = loc(-0.049 + 0.084 * i / 26, 0.064, 0.089)
    q = loc(-0.027, 0.113, 0.121 + 0.018 * cos(i * 4))
    r = loc(-0.079 + 0.104 * i / 26, 0.067, 0.058 + 0.012 * sin(i))
    lock(
        lambda t: arc(p, q, r, t) + right * 0.007 * cos(16 * t + i * 0.636),
        0.0061,
        i % 3,
        37,
    )
# Fill the turned-back edge with a dark felt facing following
# the folds of the wrap and pin the loose locks under it.
b.grid(
    "Lining",
    lambda t, v: headscarf(t, 0.12).lerp(loc(0, -0.036, 0.001), v),
    61,
    7,
    curls[0],
)
for side in (-1, 1):
    for i in range(39):
        f = i / 38
        p = headscarf(0.5 + side * (0.032 + 0.383 * f), 0.163).lerp(loc(0, 0, 0), 0.111)
        q = loc(side * (0.068 + 0.028 * f), 0.095 - 0.076 * f, 0.124 - 0.134 * f)
        h = loc(
            side * (0.061 + 0.034 * f),
            0.058 - 0.034 * f,
            0.068 - 0.108 * f + 0.012 * cos(i),
        )
        lock(
            lambda t: arc(p, q, h, t)
            + 0.008
            * sin(t * pi)
            * (up * sin(13 * t + 1.61 * i) + right * cos(12 * t + i * 0.57)),
            0.0112,
            i % 3,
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
            (348 if side > 0 else 232) + 9 * sin(t * tau),
            (571 if side > 0 else 592) - 26 * v,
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
        lambda t, v: px((266 if side > 0 else 379) + 8 * sin(t * tau), (571 - 51 * v)),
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
    lambda t, v: px(243 + 10 * sin(6 * tau * t + v * 2), 166 - 21 * v),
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
        (-1.852, -0.263, 303),
        (-0.263, 0.322, 331),
        (0.322, pi + 0.286, 352),
        (pi + 0.286, tau - 1.852, 298),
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
for sign in (-1, 1):
    for i in range(6):
        p = vest(pi + 0.113 * sign, 0.126 + 0.102 * i) + Y * 0.01
        q = vest(pi - 0.113 * sign, 0.225 + 0.102 * i) + Y * 0.01
        sphere(p, (0.007,) * 3, brass, 8)
        tube(lambda t: p.lerp(q, t) + Y * 0.009 * sin(pi * t), 0.0031, hemp, 6)

    def epaulette(t, v):
        return V(
            (
                sign * (0.097 + 0.071 * t),
                0.232 * (v - 0.5),
                1.469 + 0.053 * sin(pi * v) - 0.01 * t,
            )
        )

    cloth(
        epaulette,
        9,
        14,
        front,
        lambda t, v: px((302 if sign < 0 else 354) + 8 * t, 155 + 18 * v),
    )
    tube(lambda t: epaulette(1, t), 0.0043, worn, 14)
# Narrow russet kerchief tucked into the collar.
madder = material("Cellar madder", (0.099, 0.026, 0.014))


def scarf(t, v):
    a = tau * t
    r = (
        0.207
        - 0.124 * v
        + 0.013 * sin(v * pi)
        + 0.004 * sin(a * 7 + v * 3)
        - 0.059 * (1 - v) * max(0, -cos(a))
    )
    return V(
        (
            (0.827 + 0.131 * v) * r * sin(a),
            -0.012 - r * cos(a),
            1.409 + 0.141 * v - 0.026 * cos(a) + 0.007 * sin(5 * a + v),
        )
    )


b.grid("Folded linen", scarf, 54, 13, madder)
for u in (0, 0.71, 1):
    tube(lambda t: scarf(t, u), 0.0042, berry, 54)
b.grid("Inner wrap", lambda t, v: scarf(t, 1).lerp(V((0, 0, 1.491)), v), 43, 5, knot)
b.grid("Return", lambda t, v: scarf(t, 0).lerp(V((0, 0, 1.36)), v), 43, 5, knot)
sphere(V((-0.008, -0.224, 1.41)), (0.027, 0.024, 0.03), berry, 11)
for side in (-1, 1):
    tube(
        lambda t: V((-0.006 + 0.046 * t * side, -0.221 + 0.009 * t, 1.408 - 0.071 * t)),
        0.012,
        berry,
        11,
    )
b.bone = "Hem.1"


def skirt(a, v, d, offset):
    r = (
        0.191
        + 0.174 * v
        + 0.012 * sin(14 * a + v * 3)
        + 0.017 * cos(12 * a + 5 * v)
        + offset
    )
    return V(
        (
            r * sin(a),
            -(r - 0.056 * v) * cos(a) + 0.014 * v,
            1.117 - v * d + 0.018 * sin(8 * a + v),
        )
    )


cloth(
    lambda t, v: skirt(t * tau, v, 0.826, 0.008),
    77,
    19,
    back,
    lambda t, v: px(263 + 19 * sin(t * tau * 4), 462 + 36 * v),
)
for j in range(13):

    def fall(t, v):
        a = tau * (j + t * 1.176) / 13 + 0.114 * sin(pi * v)
        return skirt(
            a,
            v,
            0.704 + 0.031 * sin(j * 4) + 0.018 * sin(t * 6) + 0.066 * t,
            0.019 + 0.019 * t + 0.024 * v,
        )

    cloth(
        fall,
        11,
        12,
        back,
        lambda t, v: px((249 if j % 3 else 343) + 29 * t, 393 + 84 * v),
    )
    tube(lambda t: fall(t, 1), 0.0038, worn, 14)
    for k in range(6):
        tube(
            lambda t: fall(k / 6, 1) - Z * t * (0.013 + 0.021 * sin(13 * k) ** 2),
            0.00154,
            knot,
            5,
        )
b.bone = "Apron"


def apron(t, v):
    a = -0.749 + 2.924 * t - 0.036 * v
    r = 0.249 + 0.151 * v + 0.014 * sin(t * 27 + v * 4) + 0.011 * cos(v * 11 - t * 19)
    return V(
        (
            r * sin(a),
            -r * cos(a),
            1.113 - (0.423 + 0.167 * sin(4.41 * t) + 0.016 * cos(71 * t)) * v,
        )
    )


cloth(apron, 62, 16, front, lambda t, v: px(316 + 32 * sin(3 * t), 326 + 66 * v))
for j in range(36):
    tube(
        lambda t: apron(j / 36, 1) - Z * t * 0.027 * sin(j * 17) ** 2, 0.00184, hemp, 6
    )
for i in (0, 1):
    tube(lambda t: apron(i, t), 0.0047, hemp, 19)
b.bone = "Root"


def belt(t, v):
    a = t * tau
    return V(
        (
            (0.176 + 0.078 * v) * sin(a),
            -(0.156 + 0.107 * v) * cos(a),
            1.124 - 0.082 * v + 0.016 * sin(3 * a),
        )
    )


cloth(belt, 51, 7, back, lambda t, v: px(298 + 17 * sin(2 * tau * t), 226 + 19 * v))
for k in (0, 1):
    tube(lambda t: belt(t, k), 0.0068, worn, 48)
b.bone = "Keys"
loop(V((-0.018, -0.286, 1.046)), X * 0.032, Z * 0.033, 0.0041, brass, 18)
for i in range(4):
    p = V((-0.046 + 0.019 * i, -0.294, 1.029 + 0.013 * cos(i * 3)))
    q = p + V((0.021 * (i - 1.5), -0.083, -0.137 - 0.027 * cos(4 * i)))
    loop(p, X * 0.012, Z * 0.017, 0.0036, iron, 17)
    tube(lambda t: p.lerp(q, t), 0.0051, iron if i % 2 else brass, 8)
    for j in (0, 1):
        tube(lambda t: q + X * 0.015 * t + Z * 0.013 * j, 0.0038, iron, 7)
b.bone = "Pouch"


def bag(t, v):
    a = tau * t
    return V(
        (
            -0.21 + 0.083 * sin(a) - 0.069 * v,
            -0.158 - 0.046 * cos(a) - 0.044 * v,
            1.084 - 0.164 * v + 0.029 * sin(a),
        )
    )


cloth(bag, 28, 12, front, lambda t, v: px(264 + 13 * sin(t * tau), 266 + 33 * v))
for j in (0, 1):
    b.grid(
        "Turn",
        lambda t, v: bag(t, j).lerp((bag(0.25, j) + bag(0.75, j)) * 0.5, v),
        28,
        3,
        knot,
    )
    tube(lambda t: bag(t, j), 0.0054, worn, 28)
tube(lambda t: bag(0, t) - Y * 0.006, 0.012, knot, 16)
loop(bag(0, 0.314) - Y * 0.021, X * 0.017, Z * 0.013, 0.003, brass, 12)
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
        lambda t, v: px(236 + 11 * sin(t * tau), 129 + 26 * v),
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
        lambda t, v: px(238 + 8 * sin(t * tau + 2 * v), 148 + 31 * v),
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

    cloth(
        forearm,
        28,
        17,
        front,
        lambda t, v: px(402 + 8 * v + 6 * sin(t * tau), 219 + 27 * v),
    )
    for j in range(3):
        tube(
            lambda t: forearm(t, 0.09 * j + 0.029 * sin(t * tau * 4 + j)),
            0.011,
            linen if j != 1 else hemp,
            27,
        )

    def wrap(t, v):
        return (
            forearm(t, 0.606 + 0.412 * v)
            + (depth * cos(t * tau) + cross * sin(t * tau)) * 0.007
        )

    cloth(wrap, 27, 9, front, lambda t, v: px(421 + 7 * sin(t * tau), 266 + 19 * v))
    for j in range(5):
        tube(
            lambda t: wrap(t, 0.056 + 0.217 * j + 0.062 * sin(tau * t + 2 * j)),
            0.005,
            worn if j % 2 else knot,
            28,
        )
    b.bone = "Hand" + s
    rows = digits[side]
    sphere(w, (0.031, 0.032, 0.031), glove, 13)
    palm = w.lerp(rows[2][0], 0.577)
    sphere(palm, (0.039, 0.034, 0.041), glove, 17)
    for j, path in enumerate(rows):
        b.bone = "Hand" + s
        p = path[0]
        tube(lambda t: w.lerp(p, t), 0.016 if j else 0.017, glove, 9)
        b.bone = names[j] + s

        def finger(t):
            i = max(0, min(2, int(3 * t)))
            f = t * 3 - i
            r, p, q, u = [path[min(3, max(0, k))] for k in range(i - 1, i + 3)]
            return p.lerp(q, f) + 0.5 * f * (1 - f) * (
                (1 - f) * (p * 2 - r - q) + f * (q * 2 - u - p)
            )

        r = 0.0126 - 0.00081 * j
        tube(finger, lambda t: r * (1 - 0.229 * t + 0.062 * cos(6 * pi * t)), flesh, 17)
        tube(lambda t: finger(0.251 * t), lambda t: r * (1.131 - 0.118 * t), knot, 7)
        sphere(p, (r * 1.147,) * 3, glove, 9)
        sphere(path[-1], (r * 0.821,) * 3, flesh, 9)
        if j:
            sphere(
                finger(0.94) + (-Y if side > 0 else Z) * r * 0.708,
                (0.0047, 0.0041, 0.0044),
                skin,
                8,
            )
b.bone = "Implement"


# A willow bow seated on two bronze swivels.
def handle(t):
    a = (t - 0.5) * pi
    return basket + V((0.178 * sin(a), 0.029 * sin(a), 0.19 * cos(a)))


tube(handle, 0.0173, wood, 31)
tube(lambda t: handle(t) + Z * 0.014, 0.0037, pale, 34)
for k in (0, 1):
    p = handle(k)
    loop(p, X * 0.021, Z * 0.023, 0.008, brass, 17)
    sphere(p, (0.016,) * 3, iron, 9)
b.bone = "Wicker"


# Broad split stakes cross alternating rows of willow. Turn the
# grey padded rim over the edges and line the bottom in felt.
def willow(t, v, d=0):
    a = t * tau
    return basket + V(
        (
            (0.218 - 0.048 * v + d) * sin(a),
            -(0.173 - 0.033 * v + d) * cos(a),
            -0.21 * v + 0.009 * sin(4 * a + v),
        )
    )


cloth(
    lambda t, v: willow(t, v, -0.009),
    57,
    13,
    back,
    lambda t, v: px(282 + 8 * sin(t * tau), 411 + 32 * v),
)
for i in range(24):

    def stake(t, v):
        return willow((i + 0.29 * t) / 24, v, 0.006 * cos(9 * pi * v + pi * i))

    b.grid("Upright", stake, 4, 21, wood if i % 3 else pale)
for i in range(9):

    def weave(t, v):
        return willow(t, (i + 0.88 * v) / 9, -0.008 * cos(12 * t * tau + pi * i))

    cloth(
        weave, 74, 3, front, lambda t, v: px(434 + 19 * sin(t * tau * 5), 395 + 17 * v)
    )
    tube(lambda t: weave(t, 0), 0.0022, worn, 65)
b.grid("Wicker base", lambda t, v: willow(t, 1).lerp(basket - Z * 0.21, v), 47, 4, worn)
felt = material("Felt", (0.129, 0.096, 0.079))


def cushion(t, v):
    a = tau * t
    return basket + V(
        (
            0.159 * v * sin(a),
            -0.116 * v * cos(a),
            -0.151 + 0.036 * v * v + 0.007 * v * cos(6 * a),
        )
    )


cloth(
    cushion,
    41,
    11,
    front,
    lambda t, v: px(422 + 31 * v * sin(t * tau), 345 + 6 * v * cos(t * tau)),
)


def cuff(t, v):
    a = v * pi * 1.177 - 0.311
    return willow(t, 0.073, -0.019 + 0.046 * cos(a)) + Z * (
        0.043 * sin(a) + 0.005 * cos(29 * t * tau + 4 * v)
    )


cloth(cuff, 94, 13, front, lambda t, v: px(446 + 32 * sin(t * tau), 338 + 13 * v))
for end in (0, 1):
    tube(lambda t: cuff(t, end), 0.0054, hemp if end == 0 else felt, 67)
for j in range(73):
    t = j / 73
    p = cuff(t, 0.267 + 0.157 * cos(j * 7))
    tube(
        lambda v: p + V((0.009 * v, 0.004 * sin(v * 7 + j), 0.014 * v)), 0.0021, flax, 6
    )
for sign in (-1, 1):
    for side in (0, 1):

        def brace(t, v):
            return willow(
                0.5 * side + sign * (0.183 * t + 0.013 * v),
                0.107 + 0.48 * t + 0.107 * v,
                0.018,
            )

        cloth(brace, 21, 4, front, lambda t, v: px(420 + 11 * t, 393 + 14 * v))
        for j in (0, 0.5, 1):
            sphere(brace(j, 0.5), (0.0091,) * 3, brass, 7)
# Cellar calico. Russet and soot islands across the back with finer
# tabby marks within the dark patches. The belly and bib stay white.
cream = material("Cream", (0.512, 0.373, 0.237))
russet = material("Marmalade", (0.271, 0.101, 0.027))
soot = material("Soot", (0.027, 0.02, 0.017))
onyx = material("Pupil", (0.006, 0.003, 0.002))
lemon = material("Lamp gold", (0.49, 0.349, 0.081))
pink = material("Nose", (0.281, 0.083, 0.067))
fur = front.copy()
fur.name = "Patchwork"
image = bpy.data.images.new("Calico", 768, 512, alpha=False)
v, t = np.mgrid[0:1:512j, 0:1:768j]
a = t * tau
furNoise = np.random.default_rng(2244).normal(1, 0.089, v.shape)
furNoise *= 1 + 0.075 * np.sin(a * 136 + v * 27 + np.sin(7 * a + 11 * v) * 7)
blot = (
    np.sin(a * 3 + v * 13) * 0.6
    + np.cos(21 * v - 2 * a) * 0.47
    + np.sin(6 * a + 33 * v) * 0.39
    + 0.1 * np.cos(79 * v - 11 * a)
)
stripe = np.cos(9 * a - 31 * v + 2 * np.sin(4 * a - 17 * v))
tone = np.where(
    (blot > 0.4)[..., None],
    np.array([0.653, 0.368, 0.171]),
    np.array([0.192, 0.139, 0.106]),
)
tone += np.minimum(0.01, 0.104 * stripe)[..., None]
tone = np.where(
    (
        (np.cos(a) + 0.19 * blot < -0.367)
        | (v > 0.689 + 0.188 * np.cos(a) + 0.078 * np.sin(a * 4))
    )[..., None],
    np.array([0.769, 0.677, 0.537]),
    tone,
)
rgba = np.ones((512, 768, 4), np.float32)
rgba[:, :, :3] = np.clip(tone * furNoise[:, :, None], 0, 1)
image.pixels.foreach_set(rgba.ravel())
image.update()
image.pack()
next(n for n in fur.node_tree.nodes if n.type == "TEX_IMAGE").image = image
b.bone = "Calico"


def pelt(t, v):
    a = t * tau
    r = 0.079 + 0.009 * cos(v * tau) + 0.013 * sin(v * 11)
    f = 0.137 + 0.863 * ease(v / 0.21) * ease((1 - v) / 0.18)
    return cat + V(
        (
            r * f * sin(a),
            0.182 - 0.389 * v,
            (r + 0.017) * f * cos(a) + 0.004 * sin(v * 9) + 0.032 * v**5,
        )
    )


cloth(pelt, 47, 34, fur, lambda t, v: (t, v))
for k in (0, 1):
    b.grid(
        "Chest",
        lambda t, v: pelt(t, k).lerp((pelt(0.25, k) + pelt(0.75, k)) * 0.5, v),
        43,
        3,
        cream,
    )
tube(
    lambda t: cat + V((0, -0.137 - 0.055 * t, 0.016 + 0.074 * t)),
    lambda t: 0.073 - 0.016 * t,
    cream,
    16,
)
for i in range(26):
    p = pelt(0.223 + 0.568 * i / 25, 0.806)
    tube(
        lambda t: p + V((0.009 * cos(7 * i) * t, -0.029 * sin(t * pi), -0.06 * t)),
        lambda t: 0.006 * (1 - t),
        cream,
        7,
    )
for suffix, (a, k, w) in pets.items():
    rear = "Rear" in suffix
    b.bone = "Leg" + suffix
    sphere(
        a,
        (0.052, 0.064, 0.071),
        russet if rear and suffix.endswith(".1") else cream,
        14,
    )
    tube(
        lambda t: a.lerp(k, t),
        lambda t: (0.053 if rear else 0.037) * (1 - 0.376 * t),
        russet if rear else cream,
        13,
    )
    sphere(k, (0.029, 0.032, 0.034), cream, 11)
    b.bone = "Shank" + suffix
    tube(
        lambda t: k.lerp(w, t) + Y * ((0.032 if rear else 0.011) * sin(pi * t)),
        lambda t: 0.026 - 0.009 * t,
        cream,
        15,
    )
    if rear:
        tube(
            lambda t: k.lerp(w, 0.148 * t) + Y * (0.032 * sin(pi * 0.148 * t)),
            0.027,
            soot,
            6,
        )
    b.bone = "Paw" + suffix
    sphere(w, (0.023, 0.022, 0.027), cream, 11)
    sphere(w + V((0, -0.017, -0.014)), (0.03, 0.036, 0.018), cream, 12)
    for j in (-1, 0, 1):
        sphere(
            w + V((0.015 * j, -0.046 + 0.007 * abs(j), -0.018)),
            (0.012, 0.017, 0.014),
            cream,
            10,
        )
b.bone = "Muzzle"


def skullcat(t, v):
    a = t * tau
    p = pi * v
    w = 0.076 - 0.013 * cos(p) + 0.005 * sin(p * 4)
    return chin + V((w * sin(a) * sin(p), -0.069 * cos(a) * sin(p), 0.071 * cos(p)))


cloth(skullcat, 37, 19, front, lambda t, v: px(231 + 10 * sin(t * tau), 434 + 15 * v))
for side in (-1, 1):
    # White whisker pillows, coloured eye patches and inner pinnae.
    p = chin + V((side * 0.033, -0.039, 0.012))
    sphere(p, (0.033, 0.026, 0.032), soot if side < 0 else russet, 16)
    p = chin + V((side * 0.031, -0.065, 0.011))
    sphere(p, (0.014, 0.009, 0.009), onyx, 14)
    sphere(p - Y * 0.003, (0.0127, 0.008, 0.008), lemon, 13)
    sphere(p - Y * 0.009, (0.0031, 0.003, 0.007), onyx, 11)
    sphere(p + V((-0.004, -0.011, 0.003)), (0.0019,) * 3, cream, 7)
    tube(
        lambda t: p
        + V(
            (
                side * (0.037 * t - 0.018),
                -0.006,
                0.002 + 0.008 * sin(pi * t) + 0.004 * t,
            )
        ),
        0.0017,
        soot,
        8,
    )
    p = chin + V((0.019 * side, -0.066, -0.019))
    sphere(p, (0.026, 0.023, 0.023), cream, 14)
    for i in range(6):
        start = p + V((side * (0.009 + 0.003 * (i % 3)), -0.019, 0.007 - 0.003 * i))
        tube(
            lambda t: start
            + V(
                (side * 0.086 * t, -0.051 * t + 0.057 * t * t, (0.024 - 0.012 * i) * t)
            ),
            lambda t: 0.00091 - 0.00069 * t,
            flax,
            10,
        )
        sphere(start, (0.0015,) * 3, soot, 6)
    b.bone = "Ear." + str(side)

    def ear(t, v):
        a = t * tau
        return chin + V(
            (
                side * (0.042 + 0.023 * v) + 0.033 * (1 - 0.958 * v) * sin(a),
                -0.009 - 0.028 * (1 - v) * cos(a),
                0.028 + 0.071 * v,
            )
        )

    b.grid("Ear", ear, 16, 7, soot if side > 0 else russet)
    b.grid(
        "Inside ear",
        lambda t, v: ear(-0.161 + 0.322 * t, 0.129 + 0.69 * v) - Y * 0.0017,
        11,
        5,
        pink,
    )
    for i in range(8):
        p = ear(-0.153 + 0.042 * i, 0.257)
        tube(
            lambda t: p + V((0.009 * side * t, -0.014 * t, 0.021 * t)),
            lambda t: 0.0021 * (1 - t),
            cream,
            5,
        )
    b.bone = "Muzzle"
sphere(chin + V((0, -0.069, -0.001)), (0.009, 0.007, 0.026), cream, 13)
sphere(chin + V((0, -0.086, -0.012)), (0.009, 0.006, 0.006), pink, 12)
sphere(chin + V((0, -0.066, -0.039)), (0.022, 0.014, 0.013), cream, 12)
for side in (-1, 1):
    tube(
        lambda t: chin
        + V((side * 0.021 * t, -0.083 + 0.008 * t, -0.022 - 0.009 * sin(pi * t))),
        0.0012,
        soot,
        8,
    )
b.bone = "Tail.0"
for i in range(15):
    tube(
        lambda t: tail((i + t) / 15),
        lambda t: 0.021 - 0.006 * (i + t) / 15,
        soot if i % 2 == 0 else russet,
        7,
    )
sphere(tail(1), (0.017,) * 3, soot, 10)
b.bone = "Muzzle"
for side in (-1, 1):
    for j in range(21):
        f = j / 21
        p = chin + V((side * (0.033 + 0.026 * f), -0.047, -0.019 + 0.046 * f))
        q = chin + V((side * (0.061 + 0.021 * f), -0.017, -0.058 + 0.066 * f))
        tube(
            lambda t: arc(p, p + X * 0.029 * side, q, t) + Z * 0.004 * cos(9 * t + j),
            lambda t: 0.0071 * (1 - t),
            cream if j < 8 else russet if side > 0 else soot,
            9,
        )
    for j in range(6):
        p = chin + V((0.021 * side, -0.074, 0.021))
        tube(
            lambda t: p
            + V((0.043 * t * side, -0.009 * t, 0.007 * sin(t * pi) + 0.003 * j * t)),
            lambda t: 0.00071 * (1 - t),
            flax,
            7,
        )
for i in range(57):
    t = i / 57
    p = pelt(0.217 + 0.572 * (i % 2), t)
    b.bone = "Calico"
    tube(
        lambda a: p + V((0.007 * (1 - 2 * (i % 2)) * a, 0.021 * a, -0.019 * a)),
        lambda a: 0.0034 * (1 - a),
        cream if t > 0.681 else russet if i % 3 else soot,
        5,
    )
finish(body, rig, None)
hidden = set()
for poly in body.data.polygons:
    if body.data.materials[poly.material_index] in curls:
        hidden.update(poly.vertices)
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
    if name == "Head" and v.index in hidden:
        u = v.co - face
        f = (
            ease((0.049 - u.dot(forward)) / 0.024)
            * ease((0.128 + u.dot(forward)) / 0.029)
            * ease((u.z + 0.049) / 0.036)
        )
        v.co -= right * (0.089 * f * u.dot(right)) + Z * 0.006 * f
    if name == "Hem.1":
        f = ease((1.124 - z) / 0.542)
        left = ease((0.181 - x) / 0.362)
        bind(v, {"Hem.1": f * (1 - left), "Hem.-1": f * left, "Root": 1 - f})
    elif name == "Tail.0":
        u = np.interp(z, [tail(i / 36).z for i in range(37)], np.arange(37) / 6) - 0.5
        i = min(4, max(0, int(u)))
        f = ease(u - i)
        bind(v, {f"Tail.{i}": 1 - f, f"Tail.{i+1}": f})
    elif name == "Spine" and z > 1.545 and x * x + y * y < 0.007:
        f = ease((z - 1.545) / 0.087)
        bind(v, {"Head": f, "Spine": 1 - f})
    elif name == "Spine" and z < 1.337:
        f = ease((z - 1.131) / 0.181)
        bind(v, {"Root": 1 - f, "Spine": f})
counts = dict(Idle=137, Move=48, Attack=80, Hit=21, Victory=105, Yield=72)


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
    listen = beat("Idle", 0.032, 0.213, 0.321, 0.512)
    inspect = beat("Idle", 0.349, 0.632, 0.743, 0.951)
    whistle = beat("Attack", 0.014, 0.156, 0.218, 0.339)
    tell = beat("Attack", 0.126, 0.309, 0.352, 0.462)
    release = beat("Attack", 0.29, 0.464, 0.505, 0.664)
    contact = beat("Attack", 0.302, 41 / 80, 41 / 80, 0.669)
    land = beat("Attack", 0.572, 0.671, 0.703, 0.793)
    call = beat("Attack", 0.644, 0.771, 0.808, 0.939)
    hop = beat("Attack", 0.703, 0.809, 0.811, 0.934)
    wince = beat("Hit", 0.018, 0.16, 0.204, 0.46)
    shrink = beat("Hit", 0.101, 0.437, 0.513, 0.914)
    rattle = beat("Victory", 0.023, 0.177, 0.229, 0.369)
    pet = beat("Victory", 0.153, 0.417, 0.544, 0.71)
    stretch = beat("Victory", 0.458, 0.689, 0.769, 0.924)
    pride = beat("Victory", 0.713, 0.96)
    hush = beat("Yield", 0.019, 0.438)
    crouch = beat("Yield", 0.29, 0.944)
    shift = V(
        (
            0.054 * pace
            - 0.049 * listen
            + 0.045 * inspect
            - 0.061 * whistle
            + 0.114 * tell
            - 0.085 * release
            - 0.045 * contact
            + 0.081 * land
            - 0.048 * call
            + 0.082 * wince
            - 0.046 * shrink
            + 0.069 * rattle
            - 0.136 * pet
            + 0.113 * stretch
            - 0.048 * pride
            - 0.077 * hush
            + 0.118 * crouch,
            0.011 * breath
            + 0.024 * listen
            - 0.059 * inspect
            - 0.068 * whistle
            + 0.094 * tell
            - 0.134 * release
            - 0.086 * contact
            - 0.027 * land
            + 0.073 * call
            + 0.12 * wince
            - 0.098 * shrink
            - 0.054 * rattle
            - 0.084 * pet
            + 0.123 * stretch
            - 0.046 * pride
            + 0.024 * hush
            - 0.139 * crouch,
            -0.039 * pace**2
            + 0.009 * breath
            - 0.026 * listen
            - 0.017 * inspect
            - 0.058 * whistle
            - 0.047 * tell
            - 0.068 * release
            - 0.013 * contact
            - 0.094 * land
            - 0.046 * call
            - 0.067 * wince
            - 0.132 * shrink
            - 0.029 * rattle
            - 0.137 * pet
            + 0.005 * stretch
            - 0.024 * pride
            - 0.047 * hush
            - 0.154 * crouch,
        )
    )
    yaw = (
        0.133 * pace
        - 0.228 * listen
        + 0.231 * inspect
        - 0.311 * whistle
        + 0.306 * tell
        - 0.297 * release
        + 0.217 * contact
        + 0.314 * land
        - 0.274 * call
        + 0.271 * wince
        - 0.201 * shrink
        + 0.169 * rattle
        - 0.329 * pet
        + 0.274 * stretch
        - 0.159 * pride
        - 0.311 * hush
        + 0.233 * crouch
    )
    pitch = (
        0.089 * pace**2
        + 0.018 * breath
        + 0.138 * listen
        + 0.093 * inspect
        + 0.187 * whistle
        - 0.184 * tell
        + 0.244 * release
        + 0.067 * contact
        + 0.114 * land
        - 0.091 * call
        - 0.237 * wince
        + 0.279 * shrink
        + 0.143 * rattle
        + 0.351 * pet
        - 0.289 * stretch
        + 0.087 * pride
        + 0.146 * hush
        + 0.321 * crouch
    )
    roll = (
        -0.059 * pace
        - 0.165 * listen
        + 0.117 * inspect
        - 0.104 * whistle
        + 0.197 * tell
        - 0.167 * release
        - 0.108 * contact
        + 0.149 * land
        - 0.153 * call
        + 0.139 * wince
        - 0.173 * shrink
        + 0.177 * rattle
        - 0.271 * pet
        + 0.19 * stretch
        - 0.136 * pride
        - 0.142 * hush
        + 0.157 * crouch
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, roll)
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.63 * yaw
            - 0.61 * listen
            + 0.37 * inspect
            - 0.546 * whistle
            - 0.121 * tell
            - 0.281 * release
            - 0.14 * contact
            - 0.327 * land
            - 0.54 * call
            + 0.282 * wince
            - 0.41 * shrink
            + 0.189 * rattle
            - 0.611 * pet
            + 0.137 * stretch
            - 0.236 * pride
            - 0.31 * hush
            + 0.113 * crouch,
        )
        @ Q(
            X,
            0.041 * pace
            - 0.046 * breath
            + 0.453 * listen
            + 0.324 * inspect
            + 0.438 * whistle
            - 0.133 * tell
            - 0.147 * release
            + 0.19 * contact
            + 0.137 * land
            + 0.317 * call
            - 0.198 * wince
            + 0.172 * shrink
            + 0.291 * rattle
            + 0.374 * pet
            - 0.177 * stretch
            + 0.146 * pride
            + 0.336 * hush
            + 0.188 * crouch,
        )
        @ Q(
            Y,
            -0.714 * roll
            + 0.196 * listen
            - 0.113 * inspect
            + 0.167 * whistle
            - 0.123 * tell
            + 0.145 * land
            - 0.129 * call
            + 0.186 * wince
            - 0.199 * pet
            + 0.164 * stretch
            - 0.149 * hush,
        ),
    )
    sway = (
        0.219 * pace
        - 0.033 * breath
        - 0.191 * listen
        + 0.163 * inspect
        - 0.255 * whistle
        + 0.276 * tell
        - 0.301 * release
        + 0.171 * contact
        + 0.191 * land
        - 0.217 * call
        + 0.271 * wince
        - 0.176 * shrink
        + 0.213 * rattle
        - 0.204 * pet
        + 0.292 * stretch
        - 0.218 * pride
        - 0.173 * hush
        + 0.217 * crouch
    )
    swing = (
        -0.214 * abs(pace)
        - 0.071 * listen
        - 0.121 * inspect
        - 0.153 * whistle
        - 0.109 * tell
        - 0.284 * release
        - 0.138 * land
        - 0.097 * call
        - 0.147 * wince
        - 0.307 * shrink
        - 0.161 * rattle
        - 0.269 * pet
        - 0.114 * stretch
        - 0.173 * hush
        - 0.287 * crouch
    )
    key("Keys", Q(X, swing) @ Q(Y, -sway))
    key("Pouch", Q(X, 0.735 * swing) @ Q(Y, 0.786 * sway))
    key("Apron", Q(X, 0.581 * swing) @ Q(Y, 0.289 * sway), Z * 0.095 * crouch)
    for side in (-1, 1):
        s = "." + str(side)
        a, k, h = legs[s]
        step = beat("Attack", 0.119, 0.383, 0.582, 0.898) if side < 0 else 0
        target = (
            h
            + Y * (0.154 * side * cos(p) * walk - 0.19 * step)
            + Z * (0.083 * max(0, side * pace) ** 2 + 0.429 * step * (1 - step))
        )
        upper, lower, ext = solve(a, k, h, target - a - shift)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted())
        key(
            "Hem" + s,
            Q(
                X,
                0.181 * side * cos(p) * walk
                - 0.23 * step
                - 0.093 * whistle
                + 0.131 * release
                - 0.086 * land
                - 0.139 * shrink
                - 0.178 * pet
                - 0.182 * crouch,
            )
            @ Q(
                Y,
                -side
                * (
                    0.061 * abs(pace)
                    + 0.081 * tell
                    + 0.103 * release
                    + 0.091 * land
                    + 0.08 * shrink
                    + 0.118 * pet
                    + 0.129 * crouch
                ),
            ),
            Z * (0.105 * crouch + 0.057 * pet),
        )
        a, e, w, c = arms[side]
        if side > 0:
            # Present the basket, swing it up as a cue and then
            # withdraw it while the cat lands on the far side.
            d = (
                w
                - a
                + V(
                    (
                        0.061 * abs(pace)
                        + 0.041 * listen
                        + 0.061 * inspect
                        + 0.091 * whistle
                        + 0.096 * tell
                        + 0.153 * release
                        + 0.083 * contact
                        + 0.149 * land
                        + 0.05 * call
                        + 0.098 * wince
                        + 0.14 * shrink
                        + 0.071 * rattle
                        + 0.133 * pet
                        + 0.163 * stretch
                        + 0.051 * pride
                        + 0.038 * hush
                        + 0.159 * crouch,
                        -0.123 * walk * cos(p)
                        + 0.027 * breath
                        + 0.134 * listen
                        - 0.271 * inspect
                        + 0.144 * whistle
                        - 0.196 * tell
                        - 0.339 * release
                        + 0.037 * contact
                        + 0.183 * land
                        - 0.123 * call
                        - 0.241 * wince
                        + 0.139 * shrink
                        - 0.211 * rattle
                        + 0.163 * pet
                        - 0.32 * stretch
                        - 0.129 * pride
                        - 0.184 * hush
                        - 0.066 * crouch,
                        0.069 * abs(pace)
                        + 0.036 * breath
                        + 0.117 * listen
                        + 0.231 * inspect
                        + 0.147 * whistle
                        + 0.43 * tell
                        + 0.293 * release
                        + 0.096 * contact
                        + 0.123 * land
                        + 0.079 * call
                        + 0.243 * wince
                        + 0.176 * shrink
                        + 0.233 * rattle
                        + 0.139 * pet
                        + 0.443 * stretch
                        + 0.123 * pride
                        + 0.165 * hush
                        + 0.049 * crouch,
                    )
                )
            )
            orient = (
                spine.inverted()
                @ Q(
                    Z,
                    0.337 * pace
                    - 0.119 * listen
                    + 0.281 * inspect
                    - 0.344 * whistle
                    + 0.331 * tell
                    - 0.412 * release
                    + 0.127 * contact
                    + 0.317 * land
                    - 0.207 * call
                    + 0.371 * wince
                    - 0.158 * shrink
                    + 0.289 * rattle
                    - 0.379 * pet
                    + 0.297 * stretch
                    - 0.198 * pride
                    - 0.286 * hush
                    + 0.174 * crouch,
                )
                @ Q(
                    X,
                    -0.231 * walk * cos(p)
                    + 0.129 * listen
                    - 0.314 * inspect
                    + 0.216 * whistle
                    - 0.411 * tell
                    - 0.471 * release
                    + 0.311 * contact
                    + 0.276 * land
                    - 0.166 * call
                    - 0.408 * wince
                    + 0.171 * shrink
                    - 0.336 * rattle
                    + 0.346 * pet
                    - 0.317 * stretch
                    + 0.187 * pride
                    - 0.156 * hush
                    + 0.23 * crouch,
                )
                @ Q(Y, 0.311 * sway - 0.351 * release - 0.213 * land - 0.354 * crouch)
            )
            handleQ = spine @ orient
        else:
            d = (
                w
                - a
                + V(
                    (
                        -0.056 * abs(pace)
                        - 0.14 * listen
                        - 0.061 * inspect
                        + 0.129 * whistle
                        - 0.146 * tell
                        - 0.092 * release
                        - 0.193 * contact
                        - 0.201 * land
                        + 0.131 * call
                        - 0.23 * wince
                        - 0.104 * shrink
                        - 0.118 * rattle
                        - 0.191 * pet
                        - 0.169 * stretch
                        - 0.062 * pride
                        + 0.083 * hush
                        - 0.149 * crouch,
                        0.111 * walk * cos(p)
                        - 0.092 * listen
                        - 0.051 * inspect
                        - 0.187 * whistle
                        - 0.142 * tell
                        - 0.111 * release
                        - 0.251 * contact
                        + 0.029 * land
                        - 0.186 * call
                        - 0.271 * wince
                        - 0.114 * shrink
                        - 0.182 * rattle
                        - 0.096 * pet
                        - 0.143 * stretch
                        - 0.044 * pride
                        - 0.207 * hush
                        - 0.112 * crouch,
                        0.076 * pace
                        + 0.017 * breath
                        - 0.091 * listen
                        + 0.083 * inspect
                        + 0.467 * whistle
                        + 0.248 * tell
                        + 0.132 * release
                        + 0.233 * contact
                        - 0.124 * land
                        + 0.429 * call
                        + 0.237 * wince
                        + 0.031 * shrink
                        + 0.067 * rattle
                        - 0.284 * pet
                        + 0.439 * stretch
                        + 0.074 * pride
                        + 0.447 * hush
                        - 0.206 * crouch,
                    )
                )
            )
            orient = Q(
                Y,
                -0.117 * pace
                + 0.562 * listen
                - 0.137 * inspect
                - 0.987 * whistle
                - 0.41 * tell
                - 0.179 * release
                - 0.57 * contact
                + 0.661 * land
                - 1.122 * call
                - 0.817 * wince
                + 0.146 * shrink
                + 0.247 * rattle
                + 0.911 * pet
                - 1.141 * stretch
                - 0.267 * pride
                - 0.887 * hush
                + 0.714 * crouch,
            ) @ Q(
                Z,
                0.163 * pace
                - 0.287 * listen
                + 0.116 * inspect
                + 0.342 * whistle
                - 0.418 * tell
                - 0.871 * release
                - 0.211 * contact
                + 0.219 * land
                + 0.449 * call
                - 0.48 * wince
                + 0.117 * shrink
                - 0.186 * rattle
                - 0.529 * pet
                - 0.121 * stretch
                + 0.139 * pride
                + 0.326 * hush
                - 0.339 * crouch,
            )
        d = d.normalized() * min(d.length, (e - a).length + (w - e).length - 0.005)
        upper, fore, ext = solve(a, e, w, d)
        key("Arm" + s, upper, ext)
        key("Forearm" + s, upper.inverted() @ fore)
        key("Hand" + s, fore.inverted() @ orient)
        for j, label in enumerate(names):
            curl = (
                0.039 * sway
                if side > 0
                else (0.391 + 0.15 * j)
                * (
                    0.111 * pace
                    - 0.174 * listen
                    + 0.129 * inspect
                    + 0.514 * whistle
                    + 0.119 * tell
                    - 0.233 * release
                    - 0.136 * contact
                    + 0.147 * land
                    + 0.487 * call
                    - 0.254 * wince
                    + 0.331 * shrink
                    + 0.319 * rattle
                    - 0.237 * pet
                    - 0.21 * stretch
                    + 0.137 * pride
                    + 0.48 * hush
                    - 0.112 * crouch
                )
            )
            key(label + s, Q(Y, curl))
    key("Implement")
    key(
        "Wicker",
        handleQ.inverted()
        @ Q(
            X,
            0.216 * walk * cos(p)
            - 0.017 * breath
            + 0.201 * listen
            - 0.198 * inspect
            + 0.231 * whistle
            + 0.364 * tell
            - 0.518 * release
            + 0.242 * contact
            + 0.246 * land
            - 0.173 * call
            - 0.216 * wince
            + 0.137 * shrink
            - 0.164 * rattle
            + 0.217 * pet
            - 0.333 * stretch
            + 0.259 * pride
            - 0.157 * hush
            - 0.131 * crouch,
        )
        @ Q(Y, 0.57 * sway - 0.35 * release),
    )
    # The cat compresses at the whistle, arcs across the step and
    # lands with the forepaws first. A shorter bound returns it home.
    creep = beat("Attack", 0.094, 0.271, 0.277, 0.374)
    stretchOut = beat("Attack", 0.305, 0.412, 0.501, 0.623)
    skim = beat("Attack", 0.309, 0.499, 0.562, 0.666)
    step = beat("Attack", 0.361, 41 / 80, 41 / 80, 0.654)
    flight = max(0, 1 - ((80 * t - 41) / 9) ** 2) * (name == "Attack")
    stepBack = beat("Attack", 0.518, 0.679, 0.718, 0.913)
    pawDown = beat("Attack", 0.571, 0.637, 0.677, 0.799)
    release0 = ease((t - 0.37) / 0.26) if name == "Attack" else 0
    return0 = ease((t - 0.699) / 0.231) if name == "Attack" else 0
    forward0 = release0 - return0
    peek = beat("Idle", 0.152, 0.361, 0.523, 0.816)
    squat = beat("Victory", 0.316, 0.462, 0.583, 0.766)
    hello = beat("Victory", 0.073, 0.284, 0.396, 0.588)
    heavy = beat("Yield", 0.149, 0.899)
    swingTail = (
        sin(2 * p) * walk
        + 0.41 * breath
        - 0.911 * peek
        + 0.49 * whistle
        - 0.57 * tell
        + 0.633 * release
        - 0.749 * land
        + 0.612 * hop
        + 0.711 * wince
        - 0.713 * shrink
        + 0.741 * hello
        - 0.814 * pet
        + 0.735 * stretch
        - 0.696 * hush
    )
    hipCat = cat + V(
        (
            0.012 * pace
            - 0.016 * peek
            - 0.046 * creep
            + 0.304 * forward0
            + 0.067 * hop
            - 0.023 * wince
            + 0.024 * shrink
            + 0.015 * hello
            + 0.027 * pet
            - 0.019 * stretch
            - 0.037 * hush,
            0.012 * walk * cos(2 * p)
            - 0.017 * peek
            + 0.049 * creep
            - 0.847 * forward0
            - 0.039 * hop
            + 0.034 * wince
            - 0.017 * shrink
            + 0.01 * hello
            + 0.013 * pet
            + 0.018 * stretch
            + 0.024 * heavy,
            -0.021 * walk
            - 0.009 * walk * cos(4 * p)
            - 0.009 * breath
            - 0.013 * peek
            - 0.083 * creep
            - 0.078 * land
            - 0.019 * wince
            - 0.049 * shrink
            - 0.019 * hello
            - 0.056 * squat
            - 0.014 * stretch
            - 0.037 * hush
            - 0.084 * heavy,
        )
    )
    destination = V((-0.068, -1.194, 0.713))
    baseZ = hipCat.z
    hipCat = hipCat.lerp(destination, step)
    hipCat.z = baseZ + (0.713 - baseZ) * flight + 0.164 * hop
    rollCat = Q(
        Z,
        0.066 * pace
        + 0.094 * peek
        + 0.119 * creep
        + 0.168 * contact
        + 0.227 * land
        - 0.207 * hop
        - 0.119 * wince
        + 0.158 * pet
        - 0.133 * heavy,
    ) @ Q(
        X,
        0.041 * walk * cos(p * 2)
        - 0.063 * peek
        + 0.181 * creep
        - 0.117 * stretchOut
        + 0.148 * contact
        + 0.196 * land
        - 0.197 * hop
        - 0.111 * wince
        + 0.179 * shrink
        - 0.085 * hello
        - 0.243 * squat
        - 0.068 * stretch
        - 0.223 * heavy,
    )
    key("Calico", rollCat, hipCat - cat - shift)
    key(
        "Muzzle",
        Q(
            Z,
            0.073 * pace
            + 0.771 * peek
            - 0.153 * inspect
            + 0.414 * whistle
            - 0.192 * tell
            - 0.144 * release
            - 0.172 * contact
            - 0.217 * land
            + 0.61 * call
            + 0.47 * wince
            - 0.281 * shrink
            + 0.562 * hello
            + 0.683 * pet
            - 0.21 * stretch
            + 0.109 * pride
            + 0.481 * hush
            - 0.151 * heavy,
        )
        @ Q(
            X,
            -0.036 * breath
            - 0.065 * pace
            - 0.424 * peek
            + 0.233 * inspect
            - 0.427 * whistle
            + 0.142 * tell
            - 0.187 * release
            - 0.084 * contact
            - 0.096 * land
            - 0.297 * call
            + 0.118 * hop
            - 0.181 * wince
            + 0.24 * shrink
            - 0.359 * hello
            - 0.121 * pet
            - 0.358 * stretch
            - 0.223 * pride
            - 0.142 * hush
            + 0.154 * heavy,
        )
        @ Q(Y, swingTail * 0.184),
    )
    for i in range(6):
        key(
            f"Tail.{i}",
            Q(
                X,
                (
                    -0.091 * walk * cos(p * 2 - 0.37 * i)
                    + 0.072 * peek
                    + 0.121 * creep
                    - 0.185 * stretchOut
                    - 0.117 * contact
                    + 0.139 * land
                    - 0.173 * hop
                    - 0.116 * wince
                    + 0.094 * shrink
                    - 0.136 * squat
                    + 0.113 * stretch
                    - 0.103 * heavy
                )
                * (1 - 0.071 * i),
            )
            @ Q(Y, swingTail * (0.151 - 0.016 * i))
            @ Q(Z, 0.084 * swingTail),
        )
    for side in (-1, 1):
        key(
            f"Ear.{side}",
            Q(
                Y,
                side
                * (
                    0.111 * pace
                    - 0.182 * peek
                    + 0.216 * tell
                    + 0.274 * contact
                    + 0.391 * wince
                    + 0.211 * shrink
                    - 0.163 * pet
                    + 0.237 * hush
                ),
            ),
        )
    for label, (a, k, w) in pets.items():
        side = 1 if label.endswith(".1") else -1
        fore = "Front" in label
        footphase = 2 * p + (0.58 if fore else 2.79)
        airborne = max(0, side * sin(footphase)) ** 2 * walk
        travel = 0.847 * forward0
        landing = V((0.304 * forward0, -travel, 0))
        target = (
            w
            + landing
            + V(
                (
                    0.084 * side * land + 0.011 * side * shrink + 0.026 * side * heavy,
                    0.093 * walk * side * cos(footphase)
                    + -0.022 * shrink
                    + (-0.037 if not fore else -0.016) * squat,
                    0.061 * airborne,
                )
            )
        )
        if fore:
            point = V(
                (
                    0 if side > 0 else -0.136,
                    -1.54 if side > 0 else -1.465,
                    0.72 if side > 0 else 0.662,
                )
            )
        else:
            point = V((-0.093 + 0.041 * side, -0.937, 0.594 + 0.034 * side))
        baseZ = target.z
        target = target.lerp(point, step)
        target.z = baseZ + (point.z - baseZ) * flight
        target += V((0.067 * hop, -0.039 * hop, 0.187 * hop)) + Z * (
            0.036 * stretchOut * (1 - step)
        )
        if fore:
            target += Z * (0.046 * (1 - side) * 0.5 * peek + 0.039 * hello)
        d = rollCat.inverted() @ (target - hipCat) + cat - a
        upper, shin, ext = solve(a, k, w, d)
        key("Leg" + label, upper, ext)
        key("Shank" + label, upper.inverted() @ shin)
        key(
            "Paw" + label,
            (rollCat @ shin).inverted()
            @ Q(X, 0.166 * airborne + 0.131 * flight - 0.292 * hop),
        )


bake(rig, tuple(counts.values()), pose)
