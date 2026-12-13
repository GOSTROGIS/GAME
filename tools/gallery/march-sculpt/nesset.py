"""Ivo Nesset, organ tuner. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
from pathlib import Path
from math import sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/ivo_nesset"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Ivo Nesset" and len(body.data.vertices) == 14768
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj != body:
        bpy.data.objects.remove(obj, do_unlink=True)


def ease(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)


hip = V((0, 0.006, 1.012))
face = V((0.012, -0.032, 1.763))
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
    ankle = V((side * 0.133, side * 0.124, 0.125))
    start = hip + X * 0.096 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.121
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)


arms = {}
digits = {}
hands = json.loads((source / "hand-landmarks.json").read_text())
names = ["Thumb", "Index", "Middle", "Ring", "Little"]
for side in (-1, 1):
    s = "." + str(side)
    a = V((0.003 + 0.192 * side, 0.009 + 0.019 * side, 1.528 + 0.012 * side))
    if side < 0:
        e = V((-0.264, -0.168, 1.277))
        w = V((-0.052, -0.289, 1.394))
    else:
        e = V((0.314, -0.063, 1.241))
        w = V((0.231, -0.296, 1.134))
    # The landmark depths are camera-relative. Rewrap them over
    # the bag by rolling the fingertips gently back toward the palm.
    pts = hands[str(side)]

    def map_hand(pt):
        x, y, d = (627 * (p - q) for p, q in zip(pt, pts[0]))
        if side < 0:
            return w + V((0.00376 * x, 0.0021 * d + 0.000017 * x * x, -0.00389 * y))
        return w + V((0.00379 * x, 0.00186 * d + 0.000008 * y * y, -0.00386 * y))

    digits[side] = [[map_hand(p) for p in pts[1 + 4 * j : 5 + 4 * j]] for j in range(5)]
    c = digits[side][2][0]
    arms[side] = a, e, w, c
    joint("Arm" + s, a, e, "Spine")
    joint("Forearm" + s, e, w, "Arm" + s)
    joint("Hand" + s, w, c, "Forearm" + s)
    for name, points in zip(names, digits[side]):
        joint(name + s, points[0], points[-1], "Hand" + s)
    joint("Tail" + s, hip + X * 0.151 * side, hip + X * 0.226 * side - Z * 0.49, "Root")
pivot = V((0.146, -0.083, 1.556))
short = V((0.132, -0.236, 1.428))
long = V((0.207, -0.211, 1.537))
tilt = V((0.136, 0.043, 0.989)).normalized()
joint("Implement", pivot, short, "Hand.1")
joint("Pack", V((0.193, -0.178, 1.181)), V((0.199, -0.209, 0.873)), "Implement")
joint("Tines", V((-0.039, -0.179, 1.137)), V((-0.05, -0.181, 0.886)), "Root")
joint("Curl", face, face - Z * 0.114, "Head")
mouse = V((-0.281, -0.251, 0.054))
joint("Mouse", mouse, mouse - Y * 0.079, "Root")
joint("Scut", mouse + Y * 0.052, mouse + Y * 0.203, "Mouse")
for i in range(3):
    joint("Chime." + str(i), hip, hip + Z * 0.081, "Root")
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(916)
front = paint("Abbey", folder / "march-concepts/ivo_nesset.webp")
back = paint("Nave", folder / "march-back-paintings/ivo_nesset-rear.webp")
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
flesh = material("Windburn", (0.23, 0.139, 0.111))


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
    n = max(3, round((0.58 if hair else 0.76) * n))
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
    d = (v - mid) * 2.736
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x *= 0.958 - 0.087 * ease((-z - 0.038) / 0.041)
    z *= 1.146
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
eye_sculpt = b.eyes


def windward(mesh, **options):
    corners = [33, 133, 362, 263]
    for i in corners:
        mesh.vertices[i].co.y -= 0.00465
    eye_sculpt(mesh, **options)
    for i in corners:
        mesh.vertices[i].co.y += 0.00465


b.eyes = windward
with tempfile.TemporaryDirectory() as tmp:
    coords = Path(tmp) / "ivonesset.json"
    coords.write_text(json.dumps(fitted))
    loc, right, forward, up, points, skin = fit_face(
        folder,
        "ivo_nesset",
        rig,
        b,
        front,
        face,
        0.33,
        -0.143,
        1,
        False,
        0.531,
        0.00361,
        landmarks=coords,
    )
for name, rgb, rough in [
    ("Warm sclera", (0.157, 0.128, 0.105), 0.72),
    ("Hazel", (0.019, 0.012, 0.007), 0.47),
    ("Lid rose", (0.231, 0.128, 0.102), 0.804),
    ("Shadowed sienna", (0.181, 0.105, 0.081), 0.879),
]:
    mat = bpy.data.materials[name]
    mat.diffuse_color = (*rgb, 1)
    mat.roughness = rough
portrait_mesh = bpy.data.objects["Measured portrait"].data
for l in portrait_mesh.loops:
    u, v, d = lm[
        mirror[l.vertex_index] if fitted[l.vertex_index][0] > 0.5 else l.vertex_index
    ]
    # The left temple in the painting is covered by a deep shadow.
    # Ease its value toward the adjacent cheek before returning to ear.
    x, z, depth = fitted[l.vertex_index]
    blend = ease((abs(x - 0.5) - 0.049) / 0.019) * ease((z - 0.432) / 0.059)
    portrait_mesh.uv_layers.active.data[l.index].uv = (
        u * (1 - blend) + 0.496 * blend,
        1 - v * (1 - blend) - 0.068 * blend,
    )
rim = [127, 162, 21, 54, 103, 67, 109, 10, 338, 297, 332, 284, 251, 389, 356]


def crown(t, v):
    a = (t - 0.5) * pi
    return points[rim[round(t * 14)]].lerp(
        loc(0.076 * sin(a), -0.032, 0.032 + 0.071 * cos(a)), v
    ) + up * (0.006 * sin(pi * v))


cloth(
    crown,
    14,
    9,
    front,
    lambda t, v: (lm[rim[round(t * 14)]][0], 1 - lm[rim[round(t * 14)]][1] + 0.006 * v),
)
sphere(loc(0, -0.016, 0.004), (0.073, 0.083, 0.106), skin, 31)


curls = [
    material("Smoked oak", rgb)
    for rgb in [
        (0.008, 0.006, 0.005),
        (0.015, 0.012, 0.01),
        (0.023, 0.019, 0.016),
        (0.045, 0.036, 0.029),
        (0.078, 0.056, 0.043),
    ]
]
rose = material("Burnt sienna", (0.142, 0.054, 0.036))
for side in (-1, 1):
    p = loc(0.079 * side, 0.002, -0.022)
    sphere(p, (0.014, 0.023, 0.032), flesh, 17)
    loop(p + right * side * 0.008, forward * 0.016, up * 0.025, 0.0035, rose, 18)
    tube(
        lambda t: p
        + right * 0.012 * side
        + forward * (0.005 + 0.007 * sin(pi * t))
        + up * (0.025 * t - 0.012),
        0.0026,
        skin,
        10,
    )
    row = [
        points[idx]
        for idx in ([70, 63, 105, 66, 107] if side < 0 else [300, 293, 334, 296, 336])
    ]

    def brow(t):
        idx = min(3, max(0, int(t * 4)))
        return (
            row[idx].lerp(row[idx + 1], 4 * t - idx)
            + forward * 0.0033
            - up * (0.005 - 0.001 * side - 0.003 * sin(t * pi))
        )

    tube(brow, lambda t: 0.0005 + 0.0029 * sin(2.92 * t), curls[0], 22)
for ids, mat in [
    ([61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291], skin),
    ([61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291], rose),
]:

    def lip(t):
        i = min(9, max(0, int(10 * t)))
        return points[ids[i]].lerp(points[ids[i + 1]], 10 * t - i)

    tube(lip, lambda t: 0.0015 * sin(t * pi), mat, 28)
# Close the turn under the ear with a blended mandible and nape.
jaw_obj = bpy.data.objects["Mandible return"]
for vertex in jaw_obj.data.vertices:
    u = vertex.index % 23
    v = vertex.index // 23
    if u < 7 or u > 15:
        blend = ease(v / 9) * ease((abs(11 - u) - 4) / 6)
        vertex.co = vertex.co.lerp(
            loc(0.042 * (1 if u > 11 else -1), -0.021, -0.041), blend
        )
# Carry the measured cheek round the mandible before joining its rim.
# Keep the texture from the outside of the face only at the edge.
jaw_ids = [
    127,
    234,
    93,
    132,
    58,
    172,
    136,
    150,
    149,
    176,
    148,
    152,
    377,
    400,
    378,
    379,
    365,
    397,
    288,
    361,
    323,
    454,
    356,
]
pigment = {
    l.vertex_index: portrait_mesh.uv_layers.active.data[l.index].uv.copy()
    for l in portrait_mesh.loops
}
jaw_obj.data.materials[0] = front
for poly in jaw_obj.data.polygons:
    poly.flip()


def jaw_texture(i):
    u, v = i % 23, i // 23
    a = pigment[jaw_ids[u]]
    f = ease(v / 6)
    return (a.x * (1 - f) + 0.498 * f, a.y * (1 - f) + 0.932 * f)


uv(jaw_obj, jaw_texture)
sphere(loc(0, -0.011, -0.034), (0.059, 0.06, 0.059), skin, 29)
# The portrait is a profile. Roll the open temples back onto the
# head before laying in the fine sideburns under the ear.
for side, seq in [
    (-1, [54, 21, 162, 127, 234, 93, 132, 58]),
    (1, [284, 251, 389, 356, 454, 323, 361, 288]),
]:

    def temple(t, v):
        p = points[seq[round(7 * t)]]
        return p.lerp(
            loc(side * (0.062 - 0.018 * t), -0.029, 0.057 - 0.098 * t), v
        ) + right * side * 0.005 * sin(v * pi)

    b.grid("Temple", temple, 7, 9, skin)
    for i in range(26):
        p = temple(0.32 + 0.013 * i, 0.04 + 0.02 * i)
        tube(
            lambda t: p
            + up * (0.027 - 0.051 * t + 0.004 * sin(i))
            + forward * 0.007 * sin(t * 8 + i)
            + right * side * 0.005,
            lambda t: 0.0024 * (1 - t * t),
            curls[i % 4],
            12,
        )


def px(x, y):
    return x / 627, 1 - y / 627


# Wave the hair away from the right temple. A few longer pieces tumble
# over the left cheek and follow the conducting hand a beat late.
def scalp(t, v):
    a = t * tau
    q = (2.077 - 1.09 * cos(a) + 0.11 * sin(4 * a)) * v
    return loc(
        0.092 * sin(a) * sin(q),
        -0.018 + 0.116 * cos(a) * sin(q),
        0.013 + 0.107 * cos(q),
    )


b.grid("Crown", scalp, 54, 29, curls[0])
sphere(loc(0, -0.057, 0.002), (0.081, 0.07, 0.101), curls[1], 27)
for side in (-1, 1):
    for j in range(53):
        f = j / 53
        p = loc(
            0.019 + 0.011 * sin(j),
            0.055 - 0.161 * f,
            0.085 + 0.028 * sin(f * pi) - 0.037 * f * f,
        )
        q = loc(side * (0.064 - 0.016 * f), -0.042 - 0.086 * f, -0.014 - 0.057 * f)
        phase = rng.uniform(0.09, 6.281)

        def rake(t):
            a = 9 * t + phase
            return (
                p.lerp(q, t)
                + right * side * (0.059 * sin(pi * t) + 0.009 * cos(a))
                + up * (0.043 * sin(t * pi) + 0.006 * sin(a))
                + forward * (0.011 * sin(a) + 0.029 * sin(t * pi))
            )

        tube(rake, lambda t: 0.001 + 0.0055 * sin(pi * t), curls[j % 3], 24)
        tube(
            lambda t: rake(t) + right * side * 0.006 + up * 0.003,
            lambda t: 0.0013 * sin(t * pi),
            curls[1 + j % 4],
            21,
        )
    for j in range(53):
        f = j / 53
        p = loc(0.016 + 0.019 * side, 0.054 - 0.042 * f, 0.085 - 0.01 * f)
        q = loc(side * (0.078 + 0.012 * f), -0.017 - 0.074 * f, -0.006 - 0.061 * f)
        phase = rng.uniform(0.07, 6.243)

        def turn(t):
            a = 12 * t + phase
            arc = sin(t * pi)
            return (
                p.lerp(q, t)
                + right * side * (0.031 * arc + 0.008 * sin(a))
                + up * (0.039 * arc + 0.007 * cos(a))
                + forward * (0.016 * arc + 0.011 * sin(a))
            )

        tube(turn, lambda t: 0.0005 + 0.0049 * sin(t * pi), curls[j % 3], 25)
        tube(
            lambda t: turn(t) + right * side * 0.004 + Z * 0.002,
            lambda t: 0.0012 * sin(t * pi),
            curls[1 + j % 4],
            21,
        )
    for j in range(32):
        f = j / 32
        p = loc(side * (0.051 + 0.027 * f), 0.049 - 0.051 * f, 0.032 - 0.017 * f)
        q = loc(side * 0.062, -0.099, -0.057 + 0.039 * sin(6 * f))
        phase = rng.uniform(0.17, 6.25)

        def flick(t):
            k = 9 * t + phase
            return (
                p.lerp(q, t)
                + right * side * (0.036 * sin(t * pi) + 0.011 * sin(k))
                + up * 0.012 * cos(8 * t + phase)
                + up * 0.019 * sin(t * pi)
                + forward * 0.019 * sin(k)
            )

        tube(flick, lambda t: 0.0008 + 0.0051 * sin(t * pi), curls[j % 3], 21)
        tube(
            lambda t: flick(t) + right * 0.005 * side,
            lambda t: 0.0012 * sin(t * pi),
            curls[1 + j % 4],
            18,
        )
        # Separate the side waves into a soft loose fringe above each ear.
        for layer in range(3):
            spread = 0.006 + 0.011 * (0.5 + 0.5 * sin(54 * f + layer * 0.72))
            shift = 0.006 * sin(5 * phase + layer)

            def stray(t):
                e = phase + 11 * t + 0.41 * layer
                return (
                    flick(t)
                    + right * side * (spread * sin(t * 2.73) + shift + 0.005 * cos(e))
                    + forward * (0.012 * sin(e) - t * t * 0.018)
                    + up * (0.011 * sin(e + 0.53) + shift - 0.007 * t)
                )

            tube(
                stray,
                lambda t: 0.0004 + (0.00145 - 0.00042 * layer) * sin(pi * t),
                curls[(j + layer) % 5],
                27,
            )
    b.bone = "Curl" if side < 0 else "Head"
    for j in range(21):
        f = j / 21
        p = loc(0.018, 0.047, 0.079 + 0.017 * sin(f * pi))
        q = loc(side * (0.061 + 0.027 * f), 0.061 - 0.033 * f, 0.021 - 0.063 * f)
        phase = 0.29 * j

        def lock(t):
            k = 9 * t + phase
            return (
                p.lerp(q, t)
                + right * side * (0.014 * sin(5 * t) + 0.007 * sin(k))
                + up * (0.026 * sin(t * pi) + 0.006 * cos(k))
                + forward * (0.028 * sin(t * pi) + 0.007 * sin(k))
            )

        tube(lock, lambda t: 0.00011 + 0.0038 * sin(pi * t), curls[j % 4], 27)
    b.bone = "Head"
for j in range(47):
    a = j * tau / 47
    p = loc(0.083 * cos(a), -0.078 + 0.049 * sin(a), 0.018 + 0.026 * cos(3 * a))
    q = loc(0.059 * cos(a), -0.076 + 0.049 * sin(a), -0.088 + 0.021 * sin(5 * a))

    def nape(t):
        return (
            p.lerp(q, t)
            + right * 0.021 * sin(8 * t + a * 7)
            - forward * (0.011 * sin(9 * t + a) + 0.019 * sin(t * pi))
        )

    tube(nape, lambda t: 0.0062 * sin(pi * t), curls[j % 3], 18)
# Separate the shadow of the temple from the glossy turn of each
# lock with fine sideburns, then take the wave around the occiput.
for side in (-1, 1):
    for j in range(22):
        f = j / 22
        p = loc(side * (0.026 + 0.029 * f), 0.059, 0.079 + 0.018 * sin(f * pi))
        q = loc(side * (0.069 + 0.013 * f), 0.036 - 0.014 * f, -0.026 + 0.01 * sin(j))

        def shadow(t):
            return (
                p.lerp(q, t)
                + right * side * (0.018 * sin(pi * t) + 0.004 * cos(t * 9 + j))
                + forward * 0.012 * sin(pi * t)
                + up * 0.008 * cos(8 * t + j * 0.4)
            )

        tube(shadow, lambda t: 0.0004 + 0.0044 * sin(t * pi), curls[j % 3], 22)
        tube(
            lambda t: shadow(t) + right * side * 0.004,
            lambda t: 0.0013 * sin(t * pi),
            curls[2 + j % 3],
            21,
        )
for j in range(71):
    a = tau * j / 93
    f = sin(a)
    g = cos(a)
    p = loc(0.016 + 0.004 * f, 0.028 + 0.034 * g, 0.096 + 0.012 * f)
    q = loc(0.071 * f, -0.083 + 0.039 * g, -0.084 + 0.031 * g + 0.021 * sin(a * 7))
    delta = rng.uniform(0.07, 6.278)

    def backlock(t):
        b = 9 * t + delta
        return (
            p.lerp(q, t)
            + right * (0.042 * f * sin(t * pi) + 0.009 * sin(b))
            + forward * ((-0.077 + 0.017 * g) * sin(pi * t) + 0.012 * cos(b))
            + up * ((0.049 + 0.012 * g) * sin(pi * t) + 0.009 * sin(b))
        )

    tube(backlock, lambda t: 0.001 + 0.0058 * sin(pi * t), curls[j % 3], 26)
    tube(
        lambda t: backlock(t) - forward * 0.005 + up * 0.004,
        lambda t: 0.0012 * sin(pi * t),
        curls[j % 5],
        24,
    )
    for layer in range(2):
        bend = 0.003 + 0.014 * abs(cos(a * 6.7 + layer))

        def fringe(t):
            w = 15 * t + 3 * a + layer * 0.58
            arc = sin(pi * t)
            return (
                backlock(t)
                + right * (f * bend * arc + 0.008 * sin(w))
                - forward * ((0.013 + 0.01 * cos(w)) * arc + 0.017 * t * t)
                + up * (bend * arc - 0.014 * t * t + 0.004 * sin(w))
            )

        tube(
            fringe,
            lambda t: 0.00041 + 0.00105 * sin(pi * t),
            curls[1 + (j + layer) % 4],
            28,
        )
for j in range(41):
    f = j / 41
    p = loc(0.017, 0.026 - 0.067 * f, 0.112 + 0.006 * sin(j))
    q = loc(-0.078, 0.027 - 0.062 * f, 0.01 - 0.026 * f)

    def wave(t):
        return (
            p.lerp(q, t)
            - right * 0.023 * sin(pi * t)
            + up * (0.03 * sin(t * pi) + 0.006 * sin(11 * t + j * 0.56))
            + forward * 0.018 * sin(6 * t + j * 0.3)
        )

    tube(wave, lambda t: 0.0051 * sin(pi * t), curls[j % 4], 24)
for side in (-1, 1):
    for j in range(33):
        f = j / 33
        p = loc(
            side * (0.012 + 0.023 * f), 0.067 - 0.027 * f, 0.092 + 0.01 * sin(5 * f)
        )
        q = loc(side * (0.064 + 0.017 * f), 0.042 - 0.033 * f, -0.018 - 0.032 * f)
        phase = rng.uniform(0.07, 6.15)

        def wavefront(t):
            return (
                p.lerp(q, t)
                + right * side * (0.022 * sin(pi * t) + 0.008 * sin(12 * t + phase))
                + forward * (0.019 * sin(5 * t) + 0.009 * cos(9 * t + phase))
                + up * 0.015 * sin(5 * t + f)
            )

        tube(wavefront, lambda t: 0.0046 * sin(pi * t), curls[j % 3], 25)
        if j % 2 == 0:
            tube(
                lambda t: wavefront(t) + right * side * 0.003,
                lambda t: 0.0014 * sin(pi * t),
                curls[j % 5],
                21,
            )
    for j in range(16):
        p = loc(0.054 * side, 0.055, 0.063 + 0.013 * sin(j))
        q = loc(0.076 * side, 0.029, -0.044 + 0.025 * sin(j * 0.63))
        tube(
            lambda t: p.lerp(q, t)
            + right * 0.006 * sin(8 * t + 0.8 * j)
            + forward * 0.012 * sin(8 * t + j * 0.64),
            lambda t: 0.002 * (1 - 0.981 * t * t),
            curls[j % 3],
            24,
        )
for j in range(53):
    a = tau * j / 53
    p = loc(0.048 * sin(a), -0.093, 0.077 + 0.017 * cos(a))
    q = loc(0.078 * sin(a), -0.084 + 0.03 * cos(a), -0.089 + 0.023 * cos(3 * a))

    def broken(t):
        return (
            p.lerp(q, t)
            - forward * (0.044 * sin(pi * t) + 0.014 * sin(9 * t + j))
            + right * 0.016 * sin(7 * t + 2 * j)
            + up * 0.014 * cos(10 * t + j)
        )

    tube(broken, lambda t: 0.0003 + 0.0055 * sin(pi * t), curls[j % 3], 23)
    tube(
        lambda t: broken(t) - forward * 0.005,
        lambda t: 0.0014 * sin(pi * t),
        curls[1 + j % 4],
        18,
    )
# Break up the upper temple shadow with short overlapping locks.
for side in (-1, 1):
    for j in range(28):
        f = j / 28
        p = loc(side * (0.016 + 0.029 * f), 0.064, 0.082 + 0.007 * sin(j))
        q = loc(side * (0.065 + 0.008 * f), 0.047 - 0.022 * f, 0.001 - 0.036 * f)

        def templewave(t):
            return (
                p.lerp(q, t)
                + right * side * (0.019 * sin(pi * t) + 0.004 * sin(11 * t + j))
                + forward * (0.013 * sin(5 * t) + 0.004 * cos(12 * t + j))
                + up * (0.012 * sin(t * pi) + 0.005 * cos(7 * t + j))
            )

        tube(templewave, lambda t: 0.0039 * sin(pi * t), curls[j % 4], 21)
        if j % 2:
            tube(
                lambda t: templewave(t) + forward * 0.003,
                lambda t: 0.0011 * sin(pi * t),
                curls[j % 5],
                21,
            )
    for j in range(16):
        p = loc(side * 0.065, 0.038, 0.044 + 0.008 * sin(j))
        q = loc(side * 0.069, 0.033, -0.03 + 0.019 * cos(j * 0.9))
        tube(
            lambda t: p.lerp(q, t)
            + right * 0.006 * sin(6 * t + 0.33 * j)
            + forward * 0.007 * sin(8 * t + j * 0.3),
            lambda t: 0.0023 * (1 - t * t),
            curls[j % 4],
            18,
        )
# Fine displaced locks over the ear and at the nape.
for side in (-1, 1):
    for i in range(22):
        f = i / 21
        a = 17 * f
        p = loc(side * 0.069, 0.021, 0.048 + 0.021 * cos(a))
        q = loc(
            side * (0.079 + 0.017 * f),
            -0.076 + 0.031 * cos(a),
            -0.087 + 0.023 * sin(2 * a),
        )

        def tendril(t):
            shift = 12 * t + a
            return (
                p.lerp(q, t)
                + right * side * (0.017 + 0.005 * sin(shift)) * sin(pi * t)
                + forward * (0.012 * sin(shift) + 0.023 * t * t * cos(a))
                + up * 0.009 * cos(shift + 1)
            )

        tube(
            tendril,
            lambda t: (0.001 + 0.0009 * cos(a) ** 2) * (1 - 0.957 * t**3),
            curls[1 + i % 4],
            32,
        )
b.bone = "Spine"


def neck(t, v):
    a = tau * t
    r = 0.046 + 0.037 * (1 - v) ** 2 + 0.004 * cos(6 * a - 4 * v)
    return V(
        (
            0.011 * v + r * sin(a),
            -0.019 * v - (r + 0.006) * cos(a),
            1.491 + 0.224 * v - 0.006 * sin(pi * v),
        )
    )


cloth(neck, 37, 21, front, lambda t, v: px(313 + 5 * sin(t * tau + v), 73 - 11 * v))
for side in (-1, 1):
    s = "." + str(side)
    a, k, h = legs[s]
    base = h - Z * 0.125
    b.bone = "Foot" + s
    thread = hemp

    def shoe(t, v):
        z, w, d, y = [
            (0, 0.076, 0.16, -0.067),
            (0.018, 0.079, 0.161, -0.067),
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
            (316 if side > 0 else 243) + 14 * sin(t * tau),
            (555 if side > 0 else 571) - 31 * v,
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
        41,
        29,
        front,
        lambda t, v: px(
            (315 if side > 0 else 253) + 13 * sin(t * tau),
            (535 - 48 * v if side > 0 else 549 - 46 * v),
        ),
    )

    for i in range(5):
        v = 0.069 + 0.043 * i
        for sign in (-1, 1):
            sphere(boot(sign * 0.069, v), (0.006, 0.006, 0.006), brass, 8)
            tube(
                lambda t: boot(sign * 0.069 * (1 - 2 * t), v + 0.039 * t) - Y * 0.003,
                0.0029,
                knot,
                11,
            )
    for j in range(3):
        tube(
            lambda t: boot(t, 0.279 + 0.042 * j + 0.036 * cos(t * tau + j)),
            0.006,
            knot,
            31,
        )
    for sign in (-1, 1):
        tube(
            lambda t: boot(0.079 * sign, 0.257)
            + X * sign * (0.046 * sin(pi * t))
            + Z * (0.024 * sin(t * tau) - 0.058 * t),
            0.0031,
            hemp,
            12,
        )
    b.bone = "Thigh" + s

    def breech(t, v):
        a = t * tau
        p = h.lerp(k, 0.31 + 1.38 * v) if v < 0.5 else k.lerp(legs[s][0], 2 * v - 1)
        r = (
            0.079
            + 0.038 * v
            + 0.009 * cos(a * 7 + 5 * v)
            + 0.006 * sin(11 * a - 6 * v)
            + 0.012 * cos(37 * v + 2 * sin(4 * a))
        )
        return p + V((r * sin(a), -(r + 0.008) * cos(a), 0.015 * sin(a * 3 + 5 * v)))

    cloth(
        breech,
        37,
        36,
        front,
        lambda t, v: px(261 + 12 * v + 11 * sin(t * tau + 2 * v), 466 - 134 * v),
    )
    b.grid(
        "Gathered knee", lambda t, v: breech(t, 0).lerp(h.lerp(k, 0.37), v), 37, 4, knot
    )
    for q in (0.019, 0.082):
        tube(lambda t: breech(t, q), 0.007, knot, 31)
b.bone = "Root"
sphere(hip, (0.176, 0.126, 0.146), night, 24)
gold = material("Organ brass", (0.529, 0.294, 0.114))
gold.metallic = 0.714
gold.roughness = 0.29
silk = material("Velvet nap", (0.097, 0.016, 0.016))
honey = material("Worn embroidery", (0.273, 0.127, 0.042))
woven = material("Black jacquard", (0.031, 0.019, 0.013))
linen = material("Old parchment", (0.363, 0.26, 0.151))
# Layer lined coat panels around a slotted vent. Both knee lines stay
# open in front. The shorter overpanel lifts at the right hip.
for side in (-1, 1):
    b.bone = "Tail." + str(side)
    for layer in range(2):

        def drape(t, v):
            a = 0.39 + 0.233 * v + 0.116 * v * sin(4 * v)
            a += t * (pi - a - 0.067 * v)
            length = (0.731 + 0.147 * t + 0.061 * side + 0.117 * sin(3 * a + side)) * (
                1 - layer * 0.336
            )
            h = v * length
            r = (
                0.178
                + 0.127 * h
                + 0.019 * layer
                + 0.012 * sin(14 * a + 6 * h)
                + 0.011 * cos(21 * a - 3 * h)
                + 0.006 * cos(29 * a + h)
            )
            wear = (
                0.025 * sin(5 * a)
                + 0.019 * sin(17 * a)
                + 0.013 * cos(23 * a)
                + 0.009 * sin(41 * a)
            )
            return hip + V(
                (
                    (r + 0.043 * h) * side * sin(a),
                    -(r + 0.009 + 0.051 * h) * cos(a),
                    0.166 - h + wear * v**5,
                )
            )

        if layer:
            cloth(
                drape,
                79,
                32,
                back,
                lambda t, v: px(
                    358 + 19 * sin(t * 17 + v * 3), 221 + 128 * v + 11 * sin(t * 8)
                ),
            )
        else:
            cloth(
                drape,
                79,
                43,
                back,
                lambda t, v: px(
                    363 + 21 * sin(t * 21 + v * 4), 227 + 187 * v + 14 * sin(t * 17)
                ),
            )

        def lining(t, v):
            p = drape(t, v)
            return V((p.x * 0.976, p.y * 0.969, p.z + 0.003))

        cloth(
            lining,
            46,
            15,
            back,
            lambda t, v: px(
                297 + 8 * sin(15 * t + v * 4), 355 + 53 * v + 8 * cos(t * 16)
            ),
        )
        for edge in (0, 1):
            tube(lambda t: drape(edge, t), 0.0053, woven, 42)
            tube(lambda t: drape(0.018 + edge * 0.964, t), 0.0023, honey, 43)
        tube(lambda t: drape(t, 1), 0.005, woven, 83)
        for j in range(19):
            u = 0.052 * j + 0.003
            p = drape(u, 1)
            tube(
                lambda t: p
                + Z * (-0.01 - 0.027 * sin(j) ** 2) * t
                + X * 0.003 * sin(6 * t),
                lambda t: 0.0034 * (1 - t * t),
                honey if j % 3 else woven,
                6,
            )
        if layer:
            for i in range(8):
                p = drape(0.037, 0.103 + i * 0.087)
                sphere(p, (0.007, 0.008, 0.007), brass, 9)
b.bone = "Spine"


def coat(t, v):
    a = tau * t
    z, w, d = [
        (1.11, 0.186, 0.15),
        (1.167, 0.169, 0.137),
        (1.211, 0.147, 0.126),
        (1.274, 0.152, 0.13),
        (1.365, 0.168, 0.142),
        (1.461, 0.191, 0.147),
        (1.527, 0.212, 0.128),
        (1.571, 0.206, 0.118),
        (1.591, 0.127, 0.084),
        (1.608, 0.075, 0.067),
    ][round(9 * v)]
    r = (
        0.006 * sin(14 * a + 4 * v)
        + 0.004 * sin(19 * a - 5 * v)
        + 0.005 * cos(29 * v + 2 * sin(3 * a))
    )
    return V(
        (
            (w + r) * sin(a),
            -0.009 * v - (d + r) * cos(a),
            z + 0.009 * sin(4 * a + 7 * v),
        )
    )


for k in (0, 0.5):
    cloth(
        lambda t, v: coat(0.5 * t + k - 0.25, v),
        51,
        9,
        back,
        lambda t, v: px(317 + 20 * sin(t * 5 + v), 216 - 124 * v),
    )
b.grid("Collar return", lambda t, v: coat(t, 1).lerp(neck(t, 0.518), v), 42, 5, knot)


# Bring the tails into a gathered waist. The cut edge folds under the
# narrow belt so that it cannot open into a gap at the back.
def seam(t, v):
    p = hip + V((0.213 * sin(t * tau), -0.219 * cos(t * tau), 0.131))
    return p.lerp(coat(t, 2 / 9), v) + V(
        (sin(t * tau), -cos(t * tau), 0)
    ) * 0.005 * sin(t * tau * 19 + 4 * v)


cloth(seam, 74, 11, back, lambda t, v: px(346 + 14 * sin(t * tau), 175 + 21 * v))
b.grid("Belt return", lambda t, v: seam(t, 0).lerp(hip, v), 73, 6, woven)
b.grid("Coat seam", lambda t, v: coat(t, 0).lerp(hip, v), 42, 5, woven)
# Hooks and gold piping continue down the centre seam on the reverse.
for side in (-1, 1):
    tube(lambda t: coat(0.5 + 0.013 * side, t) + Y * 0.006, 0.004, woven, 45)
for i in range(11):
    p = coat(0.5, 0.089 + i * 0.071) + Y * 0.007
    tube(
        lambda t: p + X * 0.031 * (t - 0.5) + Y * 0.003 * sin(pi * t), 0.0028, honey, 7
    )
    for side in (-1, 1):
        sphere(p + X * 0.018 * side, (0.0045,) * 3, brass, 8)


def waistcoat(t, v):
    x = 2 * t - 1
    return V(
        (
            x * (0.105 + 0.028 * v),
            -0.168 + 0.032 * x * x - 0.018 * sin(pi * v) + 0.057 * v**7,
            1.143 + 0.443 * v - 0.051 * abs(sin(pi * x)) * (1 - v) ** 4,
        )
    )


cloth(waistcoat, 31, 35, front, lambda t, v: px(306 + 18 * (t - 0.5), 214 - 78 * v))
for i in range(7):
    p = waistcoat(0.494, 0.081 + 0.084 * i)
    loop(p - Y * 0.006, X * 0.009, Z * 0.009, 0.0028, woven, 12)
    sphere(p - Y * 0.007, (0.007, 0.004, 0.007), brass, 10)
for side in (-1, 1):

    def lapel(t, v):
        p = waistcoat(0.5 + side * (0.084 + 0.221 * v), v)
        notch = 1 - 0.411 * max(0, 1 - abs(v - 0.817) * 34)
        return p + V(
            (
                side * 0.075 * t * notch,
                -0.012 + 0.039 * t * t + 0.019 * v * v,
                0.044 * t * (v - 0.41),
            )
        )

    cloth(lapel, 14, 54, back, lambda t, v: px(286 + 13 * t, 194 - 93 * v))
    tube(lambda t: lapel(0, t), 0.0036, wood, 41)
    tube(lambda t: lapel(0.93, t), 0.0027, honey, 51)
    cloth(
        lambda t, v: lapel(t, 1).lerp(coat(0.121 * side + 0.037 * t, 0.84), v),
        8,
        5,
        back,
        lambda t, v: px(341 + 9 * t, 117 + 16 * v),
    )

    def collar(t, v):
        return V(
            (
                side * (0.036 * v + 0.067 * t * v + 0.017),
                -0.196 + 0.103 * v**3 + 0.012 * t,
                1.422 + 0.202 * v - 0.047 * t * v,
            )
        )

    cloth(collar, 13, 23, front, lambda t, v: px(302 - 6 * t, 122 - 32 * v))
    tube(lambda t: collar(0.997, t), 0.0047, linen, 28)


# Inner stock runs down into the knot, closing the open throat.
def stock(t, v):
    a = t * tau
    r = 0.067 + 0.026 * (1 - v) + 0.006 * sin(30 * v + 3 * sin(a))
    return V(
        (
            0.008 + r * sin(a),
            -0.025 - (r + 0.082 * max(0, cos(a)) * (1 - v)) * cos(a),
            1.514
            + 0.112 * v
            + 0.011 * sin(4 * a + v)
            - 0.056 * max(0, cos(a)) * (1 - v),
        )
    )


cloth(stock, 54, 32, front, lambda t, v: px(311 + 6 * sin(t * tau), 101 - 17 * v))
for i in range(4):

    def cravat(t):
        a = t * tau
        return V(
            (
                0.011 + 0.077 * sin(a),
                -0.042 - (0.147 - 0.02 * i) * cos(a),
                1.558
                + 0.021 * i
                - 0.044 * max(0, cos(a)) ** 4
                + 0.009 * sin(3 * a + i),
            )
        )

    tube(cravat, 0.011, silk if i % 2 else night, 42)
# Fold the stock into a small flat knot under the collar.
for j in range(3):
    loop(
        V((0, -0.181, 1.508 + 0.009 * j)),
        X * 0.029,
        Y * 0.028,
        0.011,
        silk if j != 1 else night,
        24,
    )
tube(lambda t: V((0.026 * t - 0.012, -0.207, 1.487 + 0.053 * t)), 0.012, silk, 11)
for j in range(6):
    tube(
        lambda t: V(
            (
                0.009 * (j - 2.5) * (1 - t),
                -0.213 + 0.009 * t + 0.006 * sin(7 * t + j),
                1.508 - 0.091 * t,
            )
        ),
        lambda t: 0.008 * (1 - t * t),
        silk if j % 2 else night,
        14,
    )
b.bone = "Root"
for i in range(2):

    def belt(t, v):
        a = t * tau
        return V(
            (
                0.216 * sin(a),
                -0.225 * cos(a),
                1.112 + 0.038 * v + 0.028 * i + 0.024 * sin(a - 0.51),
            )
        )

    cloth(belt, 47, 9, back, lambda t, v: px(324 + 11 * sin(t * tau), 177 + 26 * v))
    tube(lambda t: belt(t, 0), 0.004, wood, 44)
for i in range(4):
    p = V((-0.041, -0.233, 1.149)) + Z * 0.022 * (1 if i % 2 else -1)
    tube(lambda t: p + X * (t - 0.5) * 0.057, 0.0042, brass, 8)
    tube(
        lambda t: p
        + X * 0.029 * (1 if i > 1 else -1)
        - Z * 0.044 * t * (1 if i % 2 else -1),
        0.0036,
        brass,
        9,
    )
b.bone = "Tines"
for i in range(3):
    p = V((-0.09 + 0.034 * i, -0.231, 1.094 + 0.011 * i))
    loop(p, X * 0.022, Z * 0.033, 0.0036, brass, 19)
    tube(
        lambda t: p - Z * (0.029 + 0.188 * t) + X * 0.006 * sin(i * 3) * t,
        0.005,
        brass,
        11,
    )
    for k in (0.071, 0.09, 0.206):
        sphere(p - Z * k, (0.007, 0.007, 0.009), gold, 9)
    tube(lambda t: p - Z * (0.096 + 0.093 * t), 0.008, wood, 9)
# Follow the real load path of the sling across the shoulder. The
# bearing strap and pipe sockets are rigid, the empty fold lags below.
b.bone = "Implement"


def strap(t, v):
    knots = [
        (-0.163, 0.152, 1.036),
        (-0.094, 0.171, 1.172),
        (-0.024, 0.157, 1.331),
        (0.082, 0.126, 1.498),
        (0.14, 0.065, 1.573),
        (0.146, -0.041, 1.588),
        (0.126, -0.136, 1.516),
        (0.088, -0.181, 1.329),
        (0.075, -0.232, 1.171),
    ]
    j = min(7, max(0, int(8 * v)))
    p = V(knots[j]).lerp(V(knots[j + 1]), 8 * v - j)
    return p + V((0.056 * (t - 0.5), 0.004 * cos(t * pi), -0.023 * (t - 0.5)))


cloth(strap, 8, 39, front, lambda t, v: px(353 + 6 * t, 99 + 39 * v))
for edge in (0, 1):
    tube(lambda t: strap(edge, t), 0.0039, silk, 49)
    for j in range(28):
        tube(
            lambda t: strap(0.067 + 0.866 * edge, (j + 0.611 * t) / 28), 0.0012, hemp, 4
        )
for v in (0.271, 0.834):
    p = strap(0.5, v)
    for side in (-1, 1):
        tube(
            lambda t: strap(0.5 + 0.536 * side, v + 0.044 * (t - 0.5)), 0.0044, brass, 9
        )
        tube(lambda t: strap(t, v + 0.022 * side), 0.0041, brass, 9)
# Twin drawn brass pipes with a dark bore, rolled top lip, file marks,
# a mouth cut and a sliding tuning collar at different heights.
axis_x = tilt.cross(Y).normalized()
axis_y = tilt.cross(axis_x)
for i, top in enumerate((short, long)):
    length = 0.452 + 0.101 * i

    def stem(t):
        return top - tilt * length * t

    def radial(t):
        a = t * tau
        return axis_x * cos(a) + axis_y * sin(a)

    def pipe(t, v):
        return stem(v) + radial(t) * (0.018 + 0.0016 * i + 0.00043 * sin(t * tau * 9))

    b.grid("Reed", pipe, 29, 15, gold)
    b.grid("Bore", lambda t, v: stem(v * 0.117) + radial(t) * 0.016, 25, 8, night)
    b.grid("Stop", lambda t, v: stem(0.115) + radial(t) * 0.016 * v, 25, 4, night)
    for v in (0, 0.014, 0.036, 0.279, 0.317, 0.469, 0.507, 0.539, 0.794, 0.809):
        tube(
            lambda t: pipe(t, v),
            0.0029 if v else 0.0039,
            brass if v > 0.18 else gold,
            28,
        )
    tube(lambda t: stem(0.316 + 0.151 * t), 0.0218, brass, 12)
    for j in range(8):
        u = 0.33 + j * 0.017
        tube(
            lambda t: stem(u)
            + radial(0.171 + t * (0.171 if j % 3 == 0 else 0.099)) * 0.022,
            0.00092,
            iron,
            6,
        )
    b.grid(
        "Mouth",
        lambda t, v: stem(0.186 + 0.059 * v) + radial(0.176 + 0.148 * t) * 0.0215,
        13,
        5,
        night,
    )
    tube(lambda t: stem(0.244) + radial(0.176 + 0.148 * t) * 0.022, 0.0026, gold, 11)
    sphere(stem(0.913), (0.024, 0.023, 0.026), brass, 13)


def pouch(t, v):
    a = t * tau
    r = 0.013 * sin(a * 7 + v * 9) + 0.008 * cos(14 * a - 5 * v)
    return V(
        (
            0.173 + (0.102 + r + 0.009 * v) * sin(a),
            -0.214 - (0.07 + r + 0.016 * v) * cos(a),
            1.216 - 0.321 * v - 0.043 * cos(a) ** 2 + 0.017 * sin(4 * a + v),
        )
    )


cloth(
    pouch, 57, 39, front, lambda t, v: px(340 + 7 * sin(t * tau) + 13 * v, 216 + 88 * v)
)
b.grid(
    "Sling return",
    lambda t, v: pouch(t, 1).lerp(V((0.18, -0.238, 0.838)), v),
    57,
    12,
    silk,
)
b.grid(
    "Deep lining",
    lambda t, v: pouch(t, 0).lerp(V((0.171, -0.221, 1.102)), v),
    57,
    8,
    night,
)
for v in (0.001, 0.047, 0.934, 0.987):
    tube(lambda t: pouch(t, v), 0.0047, silk, 54)
for j in range(22):
    u = j / 22
    tube(lambda t: pouch(u + 0.037 * t, 0.863 + 0.032 * sin(pi * t)), 0.0018, honey, 8)
    sphere(pouch(u, 0.866), (0.003,) * 3, brass, 7)
for side in (-1, 1):
    s = "." + str(side)
    a, e, w, c = arms[side]
    b.bone = "Spine"
    cloth(
        lambda t, v: a
        + V(
            (
                0.083 * sin(pi * v) * sin(t * tau),
                0.078 * sin(pi * v) * cos(t * tau),
                0.071 * cos(pi * v),
            )
        ),
        28,
        14,
        back,
        lambda t, v: px(361 + 8 * sin(t * tau), 114 + 38 * v),
    )
    for section, start, end in [("Arm", a, e), ("Forearm", e, w)]:
        b.bone = section + s
        axis = (end - start).normalized()
        cross = axis.cross(Z).normalized()
        across = cross.cross(axis)

        def sleeve(t, v):
            a = t * tau
            if section == "Arm":
                r = 0.074 - 0.003 * v + 0.005 * sin(v * pi)
                p = start.lerp(end, -0.071 + 1.157 * v)
            else:
                r = 0.076 + 0.014 * v + 0.012 * sin(pi * v)
                p = start.lerp(end, -0.056 + 0.921 * v)
            r += 0.006 * sin(7 * a + 5 * v) + 0.009 * cos(19 * v + 2 * sin(3 * a))
            return p + r * (across * sin(a) + cross * cos(a))

        cloth(
            sleeve,
            37,
            23,
            back,
            lambda t, v: px(
                367 + 13 * sin(t * tau + 3 * v), 119 + 72 * v + 7 * cos(t * tau * 3)
            ),
        )
        b.grid(
            "Coat fold",
            lambda t, v: sleeve(t, 0).lerp(start - axis * 0.067, v),
            37,
            4,
            woven,
        )
        b.grid("Cuff return", lambda t, v: sleeve(t, 1).lerp(end, v), 37, 6, woven)
        if section == "Arm":
            sphere(e, (0.079, 0.079, 0.079), woven, 16)
        else:
            for v in (0.73, 0.787, 0.933, 0.984):
                tube(
                    lambda t: sleeve(t, v),
                    0.0043,
                    honey if v > 0.77 and v < 0.96 else woven,
                    38,
                )
            for j in range(4):
                sphere(
                    sleeve(0.334, 0.439 + 0.084 * j), (0.007, 0.006, 0.006), brass, 9
                )

            def cuff(t, v):
                a = tau * t
                r = 0.067 - 0.014 * v + 0.006 * sin(a * 11 + v * 4) + 0.005 * cos(a * 6)
                return (
                    end
                    + axis * (-0.069 + 0.077 * v + 0.013 * sin(4 * a) * v)
                    + r * (across * sin(a) + cross * cos(a))
                )

            cloth(
                cuff,
                45,
                17,
                front,
                lambda t, v: px(270 + 3 * sin(t * tau) + 9 * v, 199 - 32 * v),
            )
            tube(lambda t: cuff(t, 0.942), 0.0038, linen, 43)
            b.grid("Flax return", lambda t, v: cuff(t, 1).lerp(end, v), 45, 4, linen)
nail = material("Nail ivory", (0.381, 0.262, 0.211))
crease = material("Joint crease", (0.144, 0.064, 0.042))
for side in (-1, 1):
    s = "." + str(side)
    a, e, w, c = arms[side]
    b.bone = "Hand" + s
    sphere(w, (0.036, 0.031, 0.037), skin, 17)
    rows = digits[side]

    # Construct the metacarpal fan over the measured knuckles rather
    # than closing the hand around a generic cylindrical grip.
    def palm(t, v):
        a = t * tau
        u = (1 + sin(a)) * 0.5
        j = min(2, int(3 * u))
        p = rows[1 + j][0].lerp(rows[2 + j][0], u * 3 - j)
        d = (rows[4][0] - rows[1][0]).normalized()
        return (
            w.lerp(p, v)
            + d * (0.034 - 0.024 * v) * sin(a)
            - Y * (0.026 - 0.01 * v) * cos(a)
        )

    b.grid("Palm", palm, 37, 13, flesh)
    tube(lambda t: w.lerp(rows[0][0], t), 0.022, flesh, 13)
    for j, path in enumerate(rows):
        knuckle = path[0]
        if j:
            tube(
                lambda t: w.lerp(knuckle, t) - Y * (0.018 + 0.006 * sin(pi * t)),
                lambda t: 0.0023 * sin(pi * t),
                skin,
                11,
            )
        b.bone = names[j] + s

        def finger(t):
            i = max(0, min(2, int(3 * t)))
            return path[i].lerp(path[i + 1], 3 * t - i) - Y * 0.004 * sin(t * pi)

        radius = 0.0118 - 0.00072 * j
        tube(
            finger,
            lambda t: radius * (1 - 0.264 * t + 0.06 * cos(6 * pi * t)),
            flesh,
            18,
        )
        sphere(knuckle, (radius * 1.033,) * 3, flesh, 11)
        sphere(path[-1], (radius * 0.747,) * 3, flesh, 11)
        sphere(finger(0.913) - Y * radius * 0.702, (0.005, 0.0025, 0.006), nail, 10)
        for k in (0.315, 0.364, 0.651):
            d = (path[-1] - knuckle).cross(Y).normalized()
            tube(
                lambda t: finger(k) - Y * (0.848 * radius) + d * (0.011 * t - 0.005),
                0.00081,
                crease,
                5,
            )
        b.bone = "Hand" + s
# The answering abbey mouse tucks its feet near its belly on the hop.
b.bone = "Mouse"
mole = material("Mousy grey", (0.115, 0.083, 0.051))
blush = material("Shell pink", (0.393, 0.167, 0.11))
pearl = material("Ivory glint", (0.823, 0.638, 0.399))
sphere(mouse, (0.041, 0.068, 0.033), mole, 21)
sphere(mouse - Y * 0.059 + Z * 0.014, (0.031, 0.036, 0.029), mole, 19)
sphere(mouse - Y * 0.084 + Z * 0.009, (0.022, 0.028, 0.017), pale, 14)
sphere(mouse - Y * 0.112 + Z * 0.013, (0.007, 0.006, 0.006), blush, 10)
for sign in (-1, 1):
    ear = mouse + X * sign * 0.026 - Y * 0.046 + Z * 0.04
    sphere(ear, (0.019, 0.009, 0.022), mole, 15)
    sphere(ear - Y * 0.005, (0.014, 0.006, 0.016), blush, 12)
    eye = mouse + X * sign * 0.022 - Y * 0.079 + Z * 0.024
    sphere(eye, (0.007,) * 3, night, 11)
    sphere(eye - Y * 0.005 + Z * 0.004, (0.002,) * 3, pearl, 7)
    for j in range(3):
        tube(
            lambda t: mouse
            - Y * 0.101
            + X * sign * (0.011 + 0.046 * t)
            + Z * (0.013 + 0.011 * t * (j - 1))
            + 0.013 * Y * t * t,
            0.00092,
            pearl,
            6,
        )
    for j in (-1, 1):
        foot = mouse + X * sign * 0.023 + Y * j * 0.036 - Z * 0.046
        sphere(foot + Z * 0.012, (0.011, 0.014, 0.018), mole, 10)
        sphere(foot, (0.011, 0.019, 0.007), blush, 10)
b.bone = "Scut"
tube(
    lambda t: mouse
    + Y * (0.048 + 0.147 * t)
    + Z * (-0.031 * t + 0.009 * sin(6 * t))
    + X * 0.047 * sin(5 * t),
    lambda t: 0.0056 * (1 - 0.81 * t),
    blush,
    27,
)
# Three concentric voices. The first has long radial strokes, the
# second and third only the broken inner echo and small joint dots.
for i in range(3):
    b.bone = "Chime." + str(i)
    for j in range(6):

        def pulse(t):
            a = (j + 0.031 + 0.934 * t) * tau / 6
            return hip + 0.253 * (X * cos(a) + Z * sin(a))

        tube(pulse, 0.008 if i == 0 else 0.0058, pearl if j % 2 else gold, 16)
        sphere(pulse(1), (0.011,) * 3, gold, 9)
    if not i:
        for j in range(16):
            a = j * tau / 16
            tube(
                lambda t: hip + (0.279 + 0.067 * t) * (X * cos(a) + Z * sin(a)),
                lambda t: 0.0063 * sin(pi * t),
                gold,
                7,
            )
        loop(hip, X * 0.197, Z * 0.197, 0.0036, pearl, 44)
finish(body, rig, None)
import bmesh

m = bmesh.new()
m.from_mesh(body.data)
border = {tuple(round(x, 5) for x in points[i]) for i in jaw_ids + rim}
seam = [v for v in m.verts if tuple(round(x, 5) for x in v.co) in border]
bmesh.ops.remove_doubles(m, verts=seam, dist=0.000001)
m.to_mesh(body.data)
m.free()
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
    if name.startswith("Thigh"):
        s = name[5:]
        a, k, h = legs[s]
        low = ease((k.z + 0.108 - z) / 0.226)
        high = ease((z - 0.868) / 0.144)
        bind(v, {"Shin" + s: low, "Thigh" + s: 1 - low - high, "Root": high})
    if name.startswith("Tail"):
        s = name[4:]
        loose = ease((1.15 - z) / 0.48)
        knee = ease((-y - 0.013) / 0.17) * ease((1.139 - z) / 0.408)
        bind(
            v,
            {
                "Root": (1 - loose) * (1 - knee),
                "Tail" + s: loose * (1 - knee),
                "Thigh" + s: knee,
            },
        )
    if name == "Spine" and z < 1.349:
        bend = ease((z - 1.142) / 0.193)
        bind(v, {"Root": 1 - bend, "Spine": bend})
    if name == "Implement" and z < 1.02:
        fold = ease((1.02 - z) / 0.172)
        bind(v, {"Implement": 1 - fold, "Pack": fold})
counts = dict(Idle=108, Move=38, Attack=70, Hit=20, Victory=92, Yield=55)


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
    listen = beat("Idle", 0.097, 0.237, 0.481, 0.713)
    tune = beat("Idle", 0.125, 0.263, 0.284, 0.363) + beat(
        "Idle", 0.351, 0.424, 0.455, 0.533
    )
    answer = beat("Idle", 0.503, 0.711, 0.82, 0.968)
    hush = beat("Attack", 0.016, 0.113, 0.197, 0.316)
    tap = beat("Attack", 0.072, 0.164, 0.195, 0.257) + beat(
        "Attack", 0.233, 0.314, 0.343, 0.437
    )
    wind = beat("Attack", 0.238, 0.357, 0.386, 0.481)
    thrust = beat("Attack", 0.374, 0.511, 0.549, 0.694)
    echo = beat("Attack", 0.524, 0.666, 0.717, 0.877)
    close = beat("Attack", 0.696, 0.843, 0.859, 0.978)
    flinch = beat("Hit", 0.022, 0.207, 0.254, 0.573)
    shelter = beat("Hit", 0.178, 0.438, 0.593, 0.976)
    salute = beat("Victory", 0.02, 0.18, 0.242, 0.316)
    pluck = beat("Victory", 0.092, 0.215, 0.246, 0.296)
    rise = beat("Victory", 0.269, 0.469, 0.701, 0.923)
    sweep = beat("Victory", 0.431, 0.528, 0.579, 0.766)
    smile = beat("Victory", 0.596, 0.938)
    fold = beat("Yield", 0.021, 0.437)
    bow = beat("Yield", 0.261, 0.918)
    shift = V(
        (
            0.036 * pace
            - 0.023 * listen
            + 0.034 * answer
            + 0.029 * hush
            + 0.041 * wind
            - 0.066 * thrust
            - 0.069 * echo
            + 0.036 * close
            + 0.064 * flinch
            - 0.039 * shelter
            + 0.031 * salute
            - 0.044 * rise
            - 0.017 * smile
            + 0.046 * fold
            - 0.019 * bow,
            0.013 * breath
            - 0.031 * listen
            + 0.017 * answer
            - 0.031 * hush
            + 0.047 * wind
            - 0.173 * thrust
            - 0.152 * echo
            - 0.039 * close
            + 0.087 * flinch
            - 0.048 * shelter
            - 0.028 * salute
            - 0.076 * rise
            + 0.028 * smile
            - 0.042 * fold
            - 0.067 * bow,
            0.009 * breath
            - 0.022 * pace**2
            - 0.019 * listen
            - 0.021 * hush
            - 0.043 * wind
            - 0.058 * thrust
            - 0.069 * echo
            - 0.027 * close
            - 0.042 * flinch
            - 0.068 * shelter
            - 0.029 * salute
            - 0.031 * rise
            + 0.017 * smile
            - 0.036 * fold
            - 0.077 * bow,
        )
    )
    yaw = (
        0.144 * pace
        + 0.118 * listen
        - 0.181 * answer
        - 0.185 * hush
        - 0.298 * wind
        + 0.387 * thrust
        + 0.26 * echo
        - 0.161 * close
        - 0.414 * flinch
        + 0.174 * shelter
        - 0.13 * salute
        + 0.227 * rise
        - 0.23 * sweep
        - 0.194 * smile
        + 0.216 * fold
        - 0.155 * bow
    )
    bend = (
        0.019 * breath
        + 0.034 * pace**2
        + 0.093 * listen
        - 0.082 * answer
        + 0.089 * hush
        - 0.058 * wind
        + 0.167 * thrust
        + 0.19 * echo
        + 0.052 * close
        - 0.248 * flinch
        + 0.21 * shelter
        + 0.113 * salute
        + 0.108 * rise
        - 0.095 * smile
        + 0.149 * fold
        + 0.327 * bow
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, bend)
        @ Q(
            Y,
            0.037 * pace
            + 0.092 * listen
            - 0.081 * answer
            + 0.103 * hush
            + 0.124 * wind
            - 0.116 * thrust
            + 0.087 * echo
            + 0.153 * flinch
            - 0.105 * shelter
            + 0.098 * salute
            - 0.169 * rise
            + 0.093 * smile
            - 0.061 * bow,
        )
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.761 * yaw
            + 0.137 * listen
            - 0.414 * answer
            + 0.09 * hush
            - 0.211 * wind
            - 0.297 * thrust
            - 0.256 * echo
            + 0.113 * close
            + 0.248 * flinch
            + 0.197 * shelter
            + 0.072 * salute
            - 0.647 * rise
            + 0.218 * smile
            - 0.326 * fold,
        )
        @ Q(
            X,
            0.041 * pace
            + 0.286 * listen
            + 0.41 * answer
            + 0.244 * hush
            + 0.164 * wind
            + 0.038 * thrust
            + 0.121 * echo
            - 0.212 * flinch
            + 0.286 * shelter
            + 0.264 * salute
            + 0.333 * rise
            - 0.194 * smile
            + 0.16 * fold
            + 0.184 * bow,
        )
        @ Q(
            Y,
            0.17 * listen
            - 0.241 * answer
            + 0.174 * hush
            - 0.094 * wind
            + 0.167 * echo
            - 0.143 * flinch
            + 0.091 * salute
            - 0.188 * rise
            + 0.127 * smile
            - 0.072 * bow,
        ),
    )
    key(
        "Curl",
        Q(
            X,
            -0.086 * pace
            - 0.164 * listen
            + 0.137 * answer
            + 0.229 * wind
            - 0.341 * thrust
            + 0.147 * echo
            + 0.266 * flinch
            - 0.174 * rise
            - 0.191 * bow,
        )
        @ Q(
            Y,
            -0.096 * pace + 0.187 * wind - 0.33 * echo + 0.14 * shelter + 0.154 * rise,
        ),
    )
    key(
        "Tines",
        Q(
            X,
            -0.201 * abs(pace)
            - 0.086 * listen
            - 0.091 * hush
            - 0.233 * wind
            - 0.196 * thrust
            - 0.289 * echo
            - 0.18 * flinch
            - 0.213 * shelter
            - 0.176 * salute
            - 0.128 * rise
            - 0.231 * bow,
        )
        @ Q(
            Y,
            0.176 * pace
            + 0.143 * wind
            - 0.246 * thrust
            + 0.346 * echo
            - 0.259 * flinch
            + 0.174 * shelter
            + 0.196 * rise
            - 0.222 * sweep,
        ),
    )
    for side in (-1, 1):
        s = "." + str(side)
        a, k, h = legs[s]
        step = beat("Attack", 0.227, 0.484, 0.68, 0.958) if side < 0 else 0
        foot = (
            h
            + Y * (side * 0.133 * walk * cos(p) - 0.217 * step)
            + Z * (0.068 * max(0, side * pace) ** 2 + 0.336 * step * (1 - step))
        )
        upper, lower, ext = solve(a, k, h, foot - a - shift)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted())
        key(
            "Tail" + s,
            Q(
                X,
                0.229 * side * cos(p) * walk
                + 0.143 * abs(pace)
                + 0.144 * wind
                + 0.3 * thrust
                + 0.171 * echo
                - 0.114 * close
                + 0.163 * flinch
                + 0.147 * rise
                + 0.127 * bow,
            )
            @ Q(
                Y,
                -side
                * (
                    0.056 * abs(pace)
                    + 0.068 * wind
                    + 0.137 * thrust
                    + 0.106 * echo
                    + 0.104 * flinch
                    + 0.133 * rise
                    + 0.099 * bow
                ),
            )
            @ Q(
                Z,
                -0.106 * pace
                - 0.119 * wind
                + 0.184 * thrust
                + 0.216 * echo
                - 0.144 * flinch
                + 0.139 * rise
                - 0.137 * sweep,
            ),
        )
    # A shoulder pendulum. The wrist must follow the strap without
    # dragging its pivot off the coat. Solve both elbows in chest space.
    carry = Q(
        X,
        -0.054 * abs(pace)
        - 0.042 * listen
        - 0.046 * hush
        - 0.071 * wind
        - 0.148 * thrust
        - 0.119 * echo
        - 0.037 * flinch
        - 0.105 * shelter
        - 0.021 * salute
        - 0.119 * rise
        - 0.172 * bow,
    ) @ Q(
        Y,
        -0.043 * pace
        - 0.036 * wind
        - 0.068 * thrust
        - 0.071 * flinch
        - 0.063 * rise
        + 0.034 * fold,
    )
    a, e, w, c = arms[1]
    target = pivot + carry @ (w - pivot)
    upper, lower, ext = solve(a, e, w, target - a)
    key("Arm.1", upper, ext)
    key("Forearm.1", upper.inverted() @ lower)
    key("Hand.1", lower.inverted() @ carry)
    key("Implement")
    key(
        "Pack",
        Q(
            X,
            0.201 * pace
            - 0.163 * wind
            + 0.172 * thrust
            - 0.111 * echo
            + 0.151 * flinch
            - 0.164 * rise
            + 0.166 * bow,
        ),
    )
    for i, label in enumerate(names):
        key(
            label + ".1",
            Q(
                X,
                0.063 * breath
                + 0.057 * pace
                + 0.064 * thrust
                + 0.086 * flinch
                + 0.119 * fold,
            ),
        )
    # Finger pad, pipe lip and first wave share a precise contact.
    press = tune + tap + pluck
    a, e, w, c = arms[-1]
    reach = beat("Attack", 0.347, 0.504, 0.578, 0.765)
    phrase = beat("Victory", 0.284, 0.51, 0.619, 0.856)
    orient = (
        Q(
            Z,
            -0.114 * pace
            - 0.072 * listen
            - 0.148 * wind
            - 1.352 * reach
            - 0.308 * echo
            + 0.133 * close
            - 0.388 * flinch
            - 0.274 * phrase
            - 0.304 * bow,
        )
        @ Q(
            Y,
            0.057 * breath
            + 0.097 * pace
            - 0.226 * listen
            - 0.246 * hush
            - 0.327 * wind
            - 0.186 * reach
            + 0.241 * echo
            - 0.181 * flinch
            - 0.434 * phrase
            + 0.163 * sweep
            + 0.211 * fold
            + 0.226 * bow,
        )
        @ Q(
            X,
            0.167 * wind
            + 0.174 * reach
            - 0.126 * echo
            - 0.149 * flinch
            + 0.191 * rise
            - 0.131 * sweep,
        )
    )
    for j, label in enumerate(names):
        amount = (
            0.103 * pace
            + 0.112 * listen * sin(4 * p + j * 0.68)
            + 0.087 * answer
            + 0.096 * hush
            + 0.212 * wind
            - 0.207 * reach
            + 0.327 * echo
            + 0.194 * flinch
            + 0.103 * fold
            + 0.258 * bow
            + 0.234 * rise * sin(6 * p + j * 0.671)
        )
        if j == 1:
            amount = (
                0.071 * breath
                + 0.156 * wind
                - 0.104 * reach
                + 0.164 * echo
                + 0.186 * flinch
                + 0.079 * rise
            )
        else:
            amount += 0.174 * press
        finger = Q(Y, amount) @ Q(
            Z, 0.094 * (j - 2) * (reach + phrase + 0.061 * breath)
        )
        key(label + ".-1", finger)
        if j == 1:
            start = digits[-1][1][0]
            point = start + finger @ (digits[-1][1][-1] - start)
    rim = pivot + carry @ (short - pivot - X * 0.013 - Y * 0.011 + Z * 0.007)
    base = w + V(
        (
            0.027 * pace
            - 0.032 * answer
            - 0.057 * wind
            - 0.093 * echo
            - 0.046 * close
            - 0.082 * flinch
            + 0.022 * shelter
            - 0.087 * rise
            - 0.085 * sweep
            - 0.025 * bow,
            -0.024 * abs(pace)
            - 0.056 * listen
            - 0.041 * hush
            - 0.041 * wind
            - 0.074 * echo
            - 0.043 * close
            - 0.047 * flinch
            - 0.083 * shelter
            - 0.127 * rise
            - 0.063 * sweep
            - 0.061 * bow,
            0.009 * breath
            + 0.039 * pace
            + 0.071 * listen
            + 0.077 * hush
            + 0.023 * answer
            + 0.141 * wind
            - 0.079 * echo
            - 0.046 * close
            + 0.13 * flinch
            + 0.042 * shelter
            + 0.076 * salute
            - 0.115 * rise
            - 0.073 * sweep
            + 0.063 * fold
            - 0.101 * bow,
        )
    )
    base = base.lerp(V((-0.158, -0.541, 1.392)), reach)
    target = base.lerp(rim - orient @ (point - w), press)
    upper, lower, ext = solve(a, e, w, target - a)
    key("Arm.-1", upper, ext)
    key("Forearm.-1", upper.inverted() @ lower)
    key("Hand.-1", lower.inverted() @ orient)
    pad = hip + shift + spine @ (target + orient @ (point - w) - hip)

    def animate(label, pos, rotation, scale):
        key(label, rotation, pos - shift - (mouse if label == "Mouse" else hip))
        bone = rig.pose.bones[label]
        bone.scale = V((1, 1, 1)) * max(0.0001, scale)
        bone.keyframe_insert("scale", frame=round(t * counts[name]))

    for j in range(3):
        first = 22 + 3 * j
        size = beat(
            "Attack", first / 70, (first + 8) / 70, (37 + 3 * j) / 70, (44 + 4 * j) / 70
        )
        progress = ease((t * 70 - first) / (37 + 3 * j - first)) * ease(64 * size)
        center = pad.lerp(V((0, -1.49, 1.256)), progress)
        spin = Q(Z, 0.331 * size * (1 - progress)) @ Q(
            Y, size * (j * 0.41 + progress * 1.348)
        )
        animate(
            "Chime." + str(j),
            hip.lerp(center, ease(64 * size)),
            spin,
            size * (0.394 + 0.606 * progress) * (1 - 0.13 * j),
        )
    # Mice answer the smallest pipe first. Two short hops land in the
    # open, followed by a longer scurry back behind the front boot.
    show = beat("Idle", 0.43, 0.587, 0.707, 0.916) + beat(
        "Victory", 0.251, 0.386, 0.71, 0.879
    )
    skip = beat("Idle", 0.45, 0.631, 0.71, 0.919) + beat(
        "Victory", 0.274, 0.486, 0.678, 0.893
    )
    drift = beat("Victory", 0.46, 0.617, 0.702, 0.863)
    bounce = sin(skip * pi * 2) ** 2
    pos = mouse + V(
        (
            -0.14 * skip + 0.194 * drift,
            -0.176 * skip - 0.184 * drift,
            0.074 * bounce + 0.004 * skip + 0.023 * drift,
        )
    )
    animate(
        "Mouse",
        pos,
        Q(Z, -0.439 * skip + 1.486 * drift) @ Q(X, -0.021 * skip + 0.151 * bounce),
        show,
    )
    key("Scut", Q(Z, show * 0.627 * sin(9 * p)) @ Q(X, show * 0.029 * sin(8 * p)))


bake(rig, tuple(counts.values()), pose)
