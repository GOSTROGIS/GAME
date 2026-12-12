"""Anis Bask, tile painter. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
from pathlib import Path
from math import sin, cos, pi, tau, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/anis_bask"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Anis Bask" and len(body.data.vertices) == 19849
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj != body:
        bpy.data.objects.remove(obj, do_unlink=True)


def ease(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)


hip = V((0, 0.005, 0.973))
face = V((0.026, -0.031, 1.729))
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
    ankle = V((side * 0.149, side * 0.086, 0.125))
    start = hip + X * 0.096 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.121
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)

# Wrist pivots are independent. She curls her fingers under the tile
# edge and holds the brush between thumb and index pad.
arms = {}
for side in (-1, 1):
    s = "." + str(side)
    a = V((0.014 + 0.177 * side, 0.008 + 0.016 * side, 1.454 + 0.013 * side))
    if side < 0:
        e = V((-0.219, -0.012, 1.16))
        w = V((-0.288, -0.122, 0.948))
        c = V((-0.316, -0.184, 0.866))
    else:
        e = V((0.278, 0.003, 1.176))
        w = V((0.323, -0.245, 1.212))
        c = V((0.338, -0.313, 1.24))
    arms[side] = a, e, w, c
    joint("Arm" + s, a, e, "Spine")
    joint("Forearm" + s, e, w, "Arm" + s)
    joint("Hand" + s, w, c, "Forearm" + s)
    joint("Hem" + s, hip + X * 0.124 * side, hip + X * 0.157 * side - Z * 0.405, "Root")
tile = arms[1][3]
axis = V((-0.331, -0.312, -0.89)).normalized()
brush = arms[-1][3]
joint("Implement", tile, tile + Z * 0.17, "Hand.1")
joint("Brush", brush, brush + axis * 0.246, "Hand.-1")
panel = V((0.216, -0.177, 1.127))
joint("Pack", panel, panel - Z * 0.41, "Root")
joint("Pot", V((-0.18, 0, 1.145)), V((-0.205, 0, 0.916)), "Root")
joint("Fringe", face, face - Z * 0.083, "Head")
joint("Swallow", hip, hip - Y * 0.15, "Root")
for side in (-1, 1):
    joint("Pinion." + str(side), hip, hip + X * 0.18 * side, "Swallow")
for i in range(9):
    joint("Daub." + str(i), hip, hip - Z * 0.03, "Root")
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(181)
front = paint("Cinderward", folder / "march-concepts/anis_bask.webp")
back = paint("Soot", folder / "march-back-paintings/anis_bask-rear.webp")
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
flesh = material("Windburn", (0.243, 0.112, 0.075))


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
    if radius(0.5) > 0.007:
        b.tube("Cord", fn, radius, mat, n)
        return
    # A separate, lighter cross section for individual stitches and
    # flyaway hair. Transport each section to avoid twisting the seam.
    sides = 4 if radius(0.5) < 0.003 else 5
    n = max(3, round(0.76 * n))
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
    d = (v - mid) * 2.448
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x *= 0.933 - 0.082 * ease((-z - 0.038) / 0.041)
    z *= 1.034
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
        mesh.vertices[i].co.y -= 0.00363
    eye_sculpt(mesh, **options)
    for i in corners:
        mesh.vertices[i].co.y += 0.00363


b.eyes = windward
with tempfile.TemporaryDirectory() as tmp:
    coords = Path(tmp) / "anisbask.json"
    coords.write_text(json.dumps(fitted))
    loc, right, forward, up, points, skin = fit_face(
        folder,
        "anis_bask",
        rig,
        b,
        front,
        face,
        0.336,
        -0.148,
        1,
        False,
        0.555,
        0.00404,
        landmarks=coords,
    )
for name, rgb, rough in [
    ("Warm sclera", (0.289, 0.207, 0.162), 0.72),
    ("Hazel", (0.058, 0.031, 0.014), 0.47),
    ("Lid rose", (0.207, 0.097, 0.071), 0.804),
    ("Shadowed sienna", (0.193, 0.096, 0.072), 0.879),
]:
    mat = bpy.data.materials[name]
    mat.diffuse_color = (*rgb, 1)
    mat.roughness = rough
portrait_mesh = bpy.data.objects["Measured portrait"].data
for l in portrait_mesh.loops:
    u, v, d = lm[
        mirror[l.vertex_index] if fitted[l.vertex_index][0] > 0.5 else l.vertex_index
    ]
    portrait_mesh.uv_layers.active.data[l.index].uv = (u, 1 - v)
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
    material("Black walnut", rgb)
    for rgb in [
        (0.009, 0.005, 0.004),
        (0.023, 0.012, 0.007),
        (0.043, 0.023, 0.012),
        (0.076, 0.037, 0.018),
        (0.132, 0.082, 0.04),
    ]
]
rose = material("Rose petal", (0.256, 0.083, 0.055))
for side in (-1, 1):
    p = loc(0.074 * side, 0.001, -0.019)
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
            - up * (0.004 - 0.001 * side - 0.002 * sin(t * pi))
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


# Black curls drawn back into a low looped chignon. The tendril
# draped above her left eye is weighted at the root.
def scalp(t, v):
    a = t * tau
    q = (1.94 - 0.999 * cos(a) + 0.056 * sin(6 * a)) * v
    return loc(
        0.089 * sin(a) * sin(q),
        -0.018 + 0.117 * cos(a) * sin(q),
        0.015 + 0.112 * cos(q),
    )


b.grid("Hairline", scalp, 66, 31, curls[0])
# Knit the crown at the part. Small variations break up the silhouette
# between the upper turns of each lock.
for i in range(34):
    sign = 1 if i % 2 else -1
    f = i / 34

    def crownwave(t):
        return loc(
            sign * (0.009 * f + 0.052 * t) + 0.005 * sin(9 * t + i),
            0.066 - 0.148 * f - 0.027 * t,
            0.103
            + 0.016 * sin(pi * f)
            + 0.008 * sin(pi * t)
            - 0.028 * t * t
            + 0.004 * sin(12 * t + i),
        )

    tube(crownwave, lambda t: 0.0048 * (1 - t * t), curls[i % 4], 19)

bun = loc(-0.009, -0.127, 0.02)
sphere(bun, (0.062, 0.053, 0.067), curls[1], 25)
for side in (-1, 1):
    for i in range(67):
        a = side * (i / 136 + 0.003 * cos(i))
        p = scalp(a, 0.996)
        q = bun + right * side * 0.039 * sin(29 * a) + up * 0.034 * cos(24 * a)
        wave = rng.uniform(0.004, 0.015)

        def twist(t):
            arc = sin(pi * t)
            v = t * 11 + i
            return (
                p.lerp(q, t)
                + right
                * side
                * ((0.039 + 0.017 * cos(a * tau)) * arc + wave * cos(v) * sin(pi * t))
                + up * ((0.036 + 0.016 * cos(a * tau)) * arc + wave * sin(v))
                + forward * (0.018 * cos(6 * t + a * 14))
            )

        tube(twist, lambda t: 0.0014 + 0.006 * sin(t * pi), curls[i % 3], 24)
        tube(
            lambda t: twist(t) + 0.006 * (up + right * side * sin(t * 13 + i)),
            lambda t: 0.00093 * sin(t * pi),
            curls[i % 5],
            21,
        )
    for j in range(29):
        p = loc(side * (0.016 + 0.0017 * j), 0.073 - 0.001 * j, 0.079 - 0.001 * j)
        q = loc(side * 0.089, -0.027, -0.002 - 0.0016 * j)

        def tendril(t):
            return p.lerp(q, t) + V(
                (
                    side * (0.021 * sin(pi * t) + 0.008 * sin(12 * t + j * 0.37)),
                    0.014 * sin(7 * t + j * 0.37),
                    0.022 * sin(pi * t),
                )
            )

        tube(tendril, lambda t: 0.0038 * sin(t * pi), curls[j % 4], 19)
    b.bone = "Fringe" if side == 1 else "Head"
    for j in range(14):
        r = 0.123 + 0.058 * sin(3 * j)

        def plume(t):
            return loc(
                side * (0.036 + 0.051 * sin(2 * t) + 0.012 * sin(16 * t + j * 0.68)),
                0.069 - 0.035 * t + 0.016 * cos(16 * t + j * 0.68),
                0.088 - r * t + 0.012 * cos(11 * t + j * 0.33),
            )

        tube(plume, lambda t: 0.0033 * (1 - 0.981 * t * t), curls[j % 4], 27)
    b.bone = "Head"
    loop(
        loc(0.083 * side, 0.006, -0.052), forward * 0.009, Z * 0.017, 0.0018, brass, 16
    )

# A narrow centre part framed by two broken waves and a loose curl.
for i in range(41):
    side = 1 if i % 2 else -1
    f = i / 41
    start = loc(side * (0.013 + f * 0.026), 0.066 - 0.061 * f, 0.091 + 0.022 * f)
    end = loc(side * 0.076, 0.024 - 0.07 * f, 0.032 - 0.027 * f)

    def wave(t):
        return (
            start.lerp(end, t)
            + up * (0.017 * sin(1.72 * pi * t) + 0.004 * cos(11 * t + i))
            + right * side * (0.017 * sin(t * pi) + 0.003 * sin(11 * t + i))
            + forward * 0.021 * sin(t * pi)
        )

    tube(wave, lambda t: 0.002 + 0.005 * sin(t * pi), curls[i % 3], 22)
    tube(
        lambda t: wave(t) + up * 0.006,
        lambda t: 0.00094 * sin(t * pi),
        curls[i % 4],
        19,
    )
for i in range(12):
    p = loc(0.011, 0.051, 0.102)

    def spring(t):
        return p + V(
            (
                0.095 * t + 0.009 * sin(14 * t + i * 0.14),
                -0.026 * t - 0.01 * sin(7 * t + i * 0.2),
                0.031 * sin(5 * t) - 0.094 * t,
            )
        )

    tube(spring, lambda t: 0.0027 * (1 - t * t), curls[i % 4], 24)
for i in range(58):
    a = tau * i / 58

    def coil(t):
        u = a + t * 3.261
        r = 0.058 + 0.019 * sin(7 * t + i)
        return bun + r * (right * cos(u) + up * sin(u)) + 0.071 * forward * cos(t * pi)

    tube(coil, lambda t: 0.0058 * sin(pi * t), curls[i % 3], 19)
    tube(
        lambda t: coil(t) + right * 0.01 * sin(t * 11),
        lambda t: 0.0012 * sin(t * pi),
        curls[i % 5],
        25,
    )
b.bone = "Spine"


def neck(t, v):
    a = t * tau
    r = 0.054 + 0.045 * (1 - v) ** 3 + 0.003 * cos(a * 5 + v * 4)
    return V(
        (
            0.009 + 0.016 * v + r * sin(a),
            -0.024 * v - (r + 0.006) * cos(a),
            1.426 + 0.263 * v,
        )
    )


cloth(neck, 39, 19, front, lambda t, v: px(325 + 7 * sin(t * tau), 98 - 17 * v))
ochre = material("Pigment leather", (0.271, 0.099, 0.012))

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
            (w * sin(t * tau) + 0.31 * side * d * cos(t * tau), y - d * cos(t * tau), z)
        )

    cloth(
        shoe,
        43,
        7,
        front,
        lambda t, v: px(
            (352 if side > 0 else 248) + 14 * sin(t * tau),
            (589 if side > 0 else 601) - 31 * v,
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
            (353 if side > 0 else 253) + 13 * sin(t * tau),
            (568 - 61 * v if side > 0 else 583 - 74 * v),
        ),
    )

    for i in range(5):
        v = 0.071 + 0.047 * i
        for sign in (-1, 1):
            sphere(boot(sign * 0.083, v), (0.006, 0.007, 0.006), brass, 8)
            tube(
                lambda t: boot(sign * 0.083 * (1 - 2 * t), v + 0.047 * t) - Y * 0.004,
                0.0036,
                hemp,
                13,
            )
    for j in range(2):
        tube(
            lambda t: boot(t, 0.317 + 0.052 * j + 0.045 * cos(t * tau + j)),
            0.007,
            knot,
            32,
        )
    tube(
        lambda t: boot(0.011 * t, 0.319)
        - Y * (0.034 * sin(2 * pi * t))
        - X * (0.061 * sin(t * tau))
        - Z * (0.077 * sin(pi * t)),
        0.0032,
        hemp,
        23,
    )
    b.bone = "Thigh" + s
    tube(lambda t: k.lerp(a, t), 0.053, knot, 13)
    sphere(k, (0.058, 0.058, 0.059), knot, 14)
# Linen underskirt, loose overtunic and asymmetric spattered apron.
# Sample only the painter's clean panels; the tiles move separately.
b.bone = "Root"
linen = material("Cotton", (0.288, 0.194, 0.133))
chalk = material("Kiln dust", (0.568, 0.459, 0.33))
indigo = material("Cobalt wash", (0.026, 0.028, 0.071))


def skirt(t, v, layer=0):
    a = t * tau
    hem = (
        0.019 * sin(a * 4)
        + 0.021 * cos(a * 9)
        + 0.016 * sin(a * 15)
        + 0.009 * cos(a * 29)
    )
    depth = (0.806, 0.648 + 0.041 * sin(4 * a), 0.595 + 0.092 * sin(3 * a + 0.24))[
        layer
    ]
    h = v * depth
    r = (
        0.158
        + 0.158 * h
        + 0.017 * layer
        + 0.016 * sin(12 * a - 4 * h)
        + 0.011 * sin(23 * a + 2 * h)
        + 0.006 * sin(31 * a - 4 * h)
    )
    return hip + V(
        (
            (r + h * 0.047) * sin(a),
            -(r + 0.02 + 0.058 * ease(h / 0.35)) * cos(a),
            0.155 - h + hem * v**4,
        )
    )


cloth(
    skirt,
    111,
    39,
    back,
    lambda t, v: px(
        352 + 25 * sin(t * 21 + v * 3), 384 + 101 * v + 13 * cos(6 * tau * t)
    ),
)
b.grid("Hem return", lambda t, v: skirt(t, 1).lerp(hip - Z * 0.492, v), 111, 6, knot)
for layer, lo, hi in [(1, 0.057, 1.128), (2, -0.076, 0.668)]:

    def tail(t, v):
        return skirt(lo + t * (hi - lo) + 0.052 * (1 - v), v, layer)

    if layer == 1:
        cloth(
            tail,
            105,
            39,
            back,
            lambda t, v: px(
                366 + 15 * sin(27 * t + v * 4) - 9 * v, 327 + 153 * v + 17 * cos(16 * t)
            ),
        )
    else:
        cloth(
            tail,
            87,
            36,
            back,
            lambda t, v: px(
                318 - 14 * v + (16 + 21 * v) * sin(19 * t + v * 2),
                255 + 138 * v + 13 * sin(21 * t),
            ),
        )
    for k in (0, 1):
        tube(lambda t: tail(k, t), 0.004, indigo if layer == 2 else linen, 36)
    tube(lambda t: tail(t, 1), 0.004, indigo if layer == 2 else linen, 110)
    for i in range(51 if layer == 2 else 25):
        u = rng.uniform(0.015, 0.98)
        v = rng.uniform(0.186, 0.962)
        c = tail(u, v)
        d = 0.0016 + 0.0046 * rng.random() ** 2
        sphere(c, (d, d, d * 1.51), chalk if layer == 2 else indigo, 6)
b.bone = "Spine"


def shirt(t, v):
    a = t * tau
    z, w, d = [
        (1.041, 0.163, 0.126),
        (1.127, 0.133, 0.118),
        (1.21, 0.132, 0.126),
        (1.25, 0.151, 0.14),
        (1.293, 0.162, 0.144),
        (1.366, 0.17, 0.161),
        (1.432, 0.172, 0.14),
        (1.484, 0.177, 0.103),
        (1.506, 0.125, 0.087),
        (1.533, 0.067, 0.061),
    ][round(9 * v)]
    fold = (
        0.008 * sin(12 * a + v * 7)
        + 0.008 * cos(a * 9 + v * 4)
        + 0.007 * sin(35 * v + 2 * sin(4 * a))
    )
    return V(
        (
            0.013 * v + (w + fold) * sin(a),
            -(d + fold) * cos(a) - 0.012 * v,
            z + 0.013 * sin(3 * a + v * 4),
        )
    )


for i in range(2):
    cloth(
        lambda t, v: shirt(0.5 * t - 0.25 + 0.5 * i, v),
        49,
        9,
        front,
        lambda t, v: px(287 + 11 * sin((t - 0.5) * pi) - 6 * v, 187 - 55 * v),
    )
b.grid("Blouse return", lambda t, v: shirt(t, 1).lerp(neck(t, 0.39), v), 37, 6, knot)


# Turn a facing over the clavicles, tucked under the rolled scarf.
def yoke(t, v):
    a = t * tau
    return V(
        (
            0.012 + (0.211 - 0.143 * v) * sin(a),
            -0.014 - (0.104 - 0.049 * v) * cos(a),
            1.45 + 0.084 * v + 0.023 * sin(a) ** 2 + 0.011 * cos(3 * a),
        )
    )


cloth(
    yoke, 48, 16, front, lambda t, v: px(274 + 6 * sin(t * tau + v * 2), 159 - 26 * v)
)


def scarf(t, v):
    a = t * tau
    r = (
        0.152
        - 0.074 * v
        + 0.01 * cos(37 * v + 2 * sin(4 * a))
        + 0.006 * cos(8 * a + 2 * v)
    )
    return V(
        (
            0.011 + sin(a) * r,
            -0.011 - cos(a) * (r + 0.012),
            1.481
            + 0.092 * v
            - 0.119 * abs(cos(a)) ** 4 * (1 - v)
            + 0.022 * sin(3 * a + 3 * v),
        )
    )


cloth(scarf, 69, 37, back, lambda t, v: px(315 + 11 * sin(t * tau), 133 - 35 * v))
for v in (0, 0.23, 0.88, 0.97):
    tube(lambda t: scarf(t, v), 0.004, wood if v > 0.5 else knot, 61)
b.bone = "Root"
for layer in range(3):

    def band(t, v):
        a = t * tau
        z = (1.116, 1.172, 1.089)[layer] + v * (0.13, 0.047, 0.049)[layer]
        z += (0.015, 0.005, 0.053)[layer] * sin(a + 0.021)
        r = (0.163, 0.174, 0.198)[layer] + 0.003 * cos(5 * a + v * 7)
        return V((r * sin(a), -(r - 0.004) * cos(a), z))

    cloth(
        band,
        59,
        12,
        front,
        lambda t, v: px(
            312 + 4 * sin(t * tau), 192 - 12 * v if not layer else 207 - 10 * v
        ),
    )
    for v in (0, 1):
        tube(lambda t: band(t, v), 0.004, knot if layer else indigo, 57)
    if layer:
        for i in range(21):
            sphere(band(i / 21, 0.51), (0.004, 0.004, 0.004), brass, 8)


# Two ends of the satchel strap meet at the top of the tile carrier.
# Run the outside seam over the shoulder and down the back.
def strap(t, v):
    keypoints = [
        (-0.091, 0.182, 1.109),
        (0.036, 0.158, 1.294),
        (0.046, 0.151, 1.338),
        (-0.089, 0.119, 1.48),
        (-0.108, 0.024, 1.542),
        (-0.112, -0.086, 1.531),
        (-0.082, -0.147, 1.455),
        (-0.032, -0.198, 1.363),
        (0.059, -0.199, 1.236),
        (0.114, -0.211, 1.144),
    ]
    i = min(8, max(0, int(9 * v)))
    p = V(keypoints[i]).lerp(V(keypoints[i + 1]), v * 9 - i)
    return p + V(
        ((t - 0.5) * 0.063, 0.006 * sin(pi * t), 0.021 * (t - 0.5) * sin(pi * v))
    )


b.bone = "Spine"
cloth(strap, 9, 36, front, lambda t, v: px(303 + 4 * t + 27 * v, 133 + 56 * v))
for k in (0, 1):
    tube(lambda t: strap(k, t), 0.004, knot, 42)
    for i in range(31):
        tube(
            lambda t: strap(0.07 + 0.86 * k, (i + 0.45 * t) / 31) - Y * 0.002,
            0.0012,
            hemp,
            4,
        )
for v in (0.18, 0.708, 0.929):
    for j in (-1, 1):
        tube(
            lambda t: strap(0.5 + j * 0.536, v + 0.036 * (t - 0.5)) - Y * 0.004,
            0.0043,
            brass,
            11,
        )
        tube(lambda t: strap(t, v + 0.018 * j) - Y * 0.004, 0.0043, brass, 9)
# The ochre cuffs flare over a strip of bare forearm.
for side in (-1, 1):
    s = "." + str(side)
    shoulder, elbow, wrist, contact = arms[side]
    b.bone = "Spine"
    cloth(
        lambda t, v: shoulder
        + V(
            (
                0.077 * sin(pi * v) * sin(t * tau),
                0.074 * sin(pi * v) * cos(t * tau),
                0.068 * cos(pi * v),
            )
        ),
        31,
        17,
        front,
        lambda t, v: px(274 + 6 * sin(t * tau), 133 + 22 * v),
    )
    b.bone = "Arm" + s
    axis_arm = (elbow - shoulder).normalized()
    cross = axis_arm.cross(X).normalized()
    lateral = cross.cross(axis_arm)

    def puff(t, v):
        angle = tau * t
        radius = (
            0.067
            + 0.012 * v
            + 0.006 * sin(v * pi)
            + 0.009 * sin(7 * angle + v * 4)
            + 0.009 * cos(25 * v + 2 * sin(angle * 3))
        )
        return shoulder.lerp(elbow, -0.096 + 0.997 * v) + radius * (
            lateral * sin(angle) + cross * cos(angle)
        )

    cloth(
        puff,
        44,
        31,
        front,
        lambda t, v: px(
            271 - 13 * v + 10 * sin(t * tau + 2 * v),
            135 + 65 * v + 5 * sin(3 * tau * t),
        ),
    )
    cloth(
        lambda t, v: puff(t, 0).lerp(shoulder - axis_arm * 0.079, v)
        - axis_arm * (0.012 * sin(v * pi)),
        44,
        14,
        front,
        lambda t, v: px(271 + 7 * sin(t * tau), 121 + 14 * v),
    )
    for v in (0.856, 0.926, 0.989):
        tube(
            lambda t: puff(t, v),
            0.014 if v > 0.9 else 0.009,
            knot if v < 0.9 else linen,
            43,
        )
    b.grid("Fold lining", lambda t, v: puff(t, 1).lerp(elbow, v), 44, 6, skin)
    sphere(elbow, (0.046, 0.045, 0.049), flesh, 17)
    b.bone = "Forearm" + s
    axis_arm = (wrist - elbow).normalized()
    cross = axis_arm.cross(Z).normalized()
    lateral = cross.cross(axis_arm)

    def arm(t, v):
        angle = t * tau
        radius = (
            0.044 - 0.017 * v + 0.008 * sin(pi * v) + 0.002 * cos(4 * angle + v * 2)
        )
        return elbow.lerp(wrist, v) + radius * (
            lateral * sin(angle) + cross * cos(angle)
        )

    cloth(
        arm,
        37,
        19,
        front,
        lambda t, v: px(256 - 10 * v + 4 * sin(t * tau), 222 + 42 * v),
    )

    def cuff(t, v):
        angle = t * tau
        r = (
            0.037
            + 0.021 * (1 - v) ** 2
            + 0.003 * sin(14 * t + v * 6)
            + 0.005 * cos(17 * v + 4 * sin(angle * 2))
        )
        return elbow.lerp(wrist, 0.594 + 0.487 * v) + r * (
            lateral * sin(angle) + cross * cos(angle)
        )

    cloth(
        cuff,
        39,
        21,
        front,
        lambda t, v: px(241 + 7 * sin(t * tau) - 6 * v, 272 + 24 * v),
    )
    for v in (0, 0.441, 0.495):
        tube(lambda t: cuff(t, v), 0.0047, ochre if not v else wood, 39)
    b.grid(
        "Cuff return",
        lambda t, v: cuff(t, 0).lerp(elbow.lerp(wrist, 0.632), v),
        39,
        4,
        knot,
    )
    b.bone = "Hand" + s
    sphere(wrist, (0.036, 0.039, 0.038), ochre, 18)
    tube(
        lambda t: wrist.lerp(contact, t),
        lambda t: 0.034 + 0.006 * sin(pi * t),
        ochre,
        19,
    )
cobalt = material("Cobalt glaze", (0.019, 0.035, 0.146))
blue = material("Lapislazuli", (0.037, 0.124, 0.562))
sky = material("White slip", (0.471, 0.626, 0.81))
cobalt.roughness = 0.29
blue.roughness = 0.22
glaze = material("Bone white", (0.61, 0.497, 0.391))
gold = material("Orpiment", (0.761, 0.356, 0.041))


def finger(path, r):
    tube(path, lambda t: r * (1 + 0.086 * cos(4 * t * pi) - 0.164 * t), ochre, 17)
    sphere(path(1), (r * 0.893,) * 3, ochre, 10)
    tube(lambda t: path(t) - Y * r * 0.94, lambda t: 0.0013 * sin(pi * t), wood, 14)


b.bone = "Hand.-1"
d = axis.cross(Y).normalized()
m = d.cross(axis).normalized()
sphere(brush + d * 0.021, (0.029, 0.041, 0.055), ochre, 21)
for i in range(4):
    base = brush + axis * (0.023 * i - 0.034)

    def curled(t):
        a = -1.19 + 4.561 * t
        return base + 0.022 * (d * cos(a) - m * sin(a)) + axis * 0.009 * t

    finger(curled, 0.0124 - i * 0.00056)
finger(
    lambda t: brush
    - axis * (0.041 - 0.053 * t)
    + d * (0.043 - 0.056 * t)
    - Y * (0.017 + 0.013 * sin(pi * t)),
    0.014,
)
b.bone = "Brush"


def ferrule(t):
    return brush + axis * t


tube(
    lambda t: ferrule(-0.135 + 0.318 * t),
    lambda t: 0.006 + 0.0032 * sin(pi * t),
    wood,
    19,
)
sphere(ferrule(-0.135), (0.006,) * 3, brass, 9)
tube(lambda t: ferrule(0.149 + 0.045 * t), 0.009, brass, 12)
for j in (0.151, 0.157, 0.184, 0.192):
    loop(ferrule(j), d * 0.009, m * 0.009, 0.0017, iron, 14)
tube(
    lambda t: ferrule(0.191 + 0.061 * t),
    lambda t: 0.009 * (1 - t) + 0.008 * sin(pi * t),
    cobalt,
    17,
)
for j in range(11):
    a = j * tau / 11
    tube(
        lambda t: ferrule(0.192 + 0.055 * t)
        + (d * sin(a) + m * cos(a)) * (0.009 * (1 - t) + 0.008 * sin(t * pi)),
        lambda t: 0.0012 * (1 - 0.941 * t),
        blue if j % 3 else cobalt,
        9,
    )


# Hand-painted fleurons are sampled using a separate quadrilateral
# on the primary painting, avoiding the gloved fingers.
def slab(p, x, z, h, w, mat):
    n = z.cross(x).normalized()
    for a, b0, c in [(x, z, n * h), (n * h, z, x), (x, n * h, z)]:
        for side in (-1, 1):
            b.grid(
                "Slab",
                lambda t, v: p + c * side + a * (2 * t - 1) + b0 * (2 * v - 1),
                2,
                2,
                mat,
            )
    if w:
        for side in (-1, 1):
            tube(lambda t: p + z * side + x * (2 * t - 1), w, mat, 8)
            tube(lambda t: p + x * side + z * (2 * t - 1), w, mat, 8)


def ceramic(p, x, z, h):
    n = z.cross(x).normalized()
    slab(p, x, z, h, h * 0.64, glaze)

    def stylize(t, v):
        return px(402 + 48 * t - 18 * v, 198 - 14 * t - 42 * v)

    cloth(
        lambda t, v: p
        + x * (2 * t - 1)
        + z * (2 * v - 1)
        - n * (h + 0.0008 + 0.0013 * sin(pi * v) * sin(pi * t)),
        17,
        17,
        front,
        stylize,
    )
    for k in (-1, 1):
        tube(lambda t: p + x * (2 * t - 1) + z * k - n * h, 0.0018, cobalt, 12)
        tube(lambda t: p + x * k + z * (2 * t - 1) - n * h, 0.0018, cobalt, 12)


# A tiny swallow left for the roofer on the reverse.
def motif(p, x, z):
    def line(fn, r=0.0028):
        tube(
            lambda t: p + x * fn(t)[0] + z * fn(t)[1],
            lambda t: r * sin(pi * t) ** 0.6,
            cobalt,
            17,
        )

    for side in (-1, 1):
        for i in range(4):
            line(
                lambda t: (
                    side * (0.049 + 0.005 * i) * t,
                    0.002 + 0.029 * sin(pi * t) + (0.026 - 0.011 * i) * t,
                ),
                0.0044,
            )
        line(lambda t: (0.026 * t * side, -0.017 - 0.039 * t), 0.0041)
    line(lambda t: (0.006 * sin(t * pi), -0.042 + 0.079 * t), 0.009)
    sphere(p + z * 0.028, (0.009, 0.008, 0.008), cobalt, 11)
    sphere(p + z * 0.029 + x * 0.004, (0.0026,) * 3, glaze, 8)


orientation = Q(Z, -0.24) @ Q(Y, -0.215) @ Q(X, 0.162)
ex, ey, ez = (orientation @ a for a in (X, Y, Z))
b.bone = "Hand.1"
sphere(tile + ey * 0.024 - ez * 0.013, (0.046, 0.026, 0.031), ochre, 19)
for i in range(4):
    base = tile + ex * (0.024 * i - 0.036)

    def cradle(t):
        return (
            base
            + ey * (0.009 + 0.031 * cos(3.17 * t))
            - ez * (0.024 * sin(3.77 * t) - 0.013 * t - 0.019 * t**4 + 0.004 * i)
        )

    finger(cradle, 0.0133 - 0.00061 * i)
finger(
    lambda t: tile + ey * 0.024 - ex * (0.024 + 0.036 * t) + ez * (0.057 * t - 0.019),
    0.014,
)
b.bone = "Implement"
ceramic(tile + ez * 0.082, ex * 0.084, ez * 0.082, 0.009)
motif(tile + ez * 0.082 + ey * 0.011, ex, ez)
b.bone = "Pack"
tilt = Q(Z, 0.772) @ Q(X, -0.247)
tx, ty, tz = (tilt @ a for a in (X, Y, Z))
mid = panel - tz * 0.204
slab(mid, tx * 0.142, tz * 0.211, 0.021, 0.016, knot)
for i in range(2):
    for j in range(3):
        pos = mid + tx * (0.126 * i - 0.063) + tz * (0.126 * j - 0.126) - ty * 0.029
        ceramic(pos, tx * 0.059, tz * 0.059, 0.008)
for sign in (-1, 1):
    tube(
        lambda t: mid + tx * 0.137 * sign + tz * (0.401 * t - 0.2) - ty * 0.023,
        0.012,
        wood,
        16,
    )
    tube(
        lambda t: mid + tz * 0.202 * sign + tx * (0.277 * t - 0.138) - ty * 0.023,
        0.011,
        wood,
        14,
    )
    for k in (-1, 1):
        sphere(
            mid + tx * 0.136 * sign + tz * 0.202 * k - ty * 0.031,
            (0.014,) * 3,
            brass,
            12,
        )
        loop(panel + tx * 0.107 * sign, tx * 0.022, tz * 0.031, 0.005, brass, 20)
        tube(
            lambda t: (panel + tx * 0.107 * sign + tz * 0.021).lerp(
                V((0.145, -0.118, 1.169)), t
            ),
            0.013,
            knot,
            13,
        )
b.bone = "Pot"
pot = V((-0.204, -0.179, 0.94))
tube(lambda t: pot.lerp(V((-0.159, 0.004, 1.143)), t), 0.014, knot, 15)
sphere(pot, (0.052, 0.052, 0.064), wood, 23)
for i in range(5):
    a = i * tau / 5
    tube(
        lambda t: pot
        + Z * 0.064 * cos(pi * t)
        + (X * sin(a) + Y * cos(a)) * 0.053 * sin(pi * t),
        0.0036,
        brass,
        16,
    )
tube(lambda t: pot + Z * (0.049 + 0.029 * t), 0.031, knot, 9)
loop(pot + Z * 0.078, X * 0.031, Y * 0.031, 0.005, brass, 25)
sphere(pot + Z * 0.074, (0.029, 0.029, 0.006), blue, 15)
# The roof-tile sketch comes off her brush, breaking up into
# nine flecks of wet cobalt. The two forked tail marks echo the glyph.
b.bone = "Swallow"
sphere(hip, (0.046, 0.102, 0.049), blue, 19)
sphere(hip - Z * 0.024 - Y * 0.013, (0.038, 0.079, 0.032), sky, 17)
sphere(hip - Y * 0.078 + Z * 0.02, (0.039, 0.048, 0.04), cobalt, 19)
tube(
    lambda t: hip - Y * (0.104 + 0.057 * t) + Z * 0.022,
    lambda t: 0.015 * (1 - t),
    gold,
    9,
)
for side in (-1, 1):
    b.bone = "Swallow"
    eye = hip - Y * 0.092 + Z * 0.027 + X * 0.033 * side
    sphere(eye, (0.007,) * 3, sky, 9)
    sphere(eye + X * 0.005 * side, (0.004,) * 3, night, 8)
    for i in range(3):
        tube(
            lambda t: hip
            + Y * (0.061 + 0.167 * t)
            + X * side * (0.017 + 0.049 * t * t - 0.006 * i)
            + Z * (0.016 * sin(t * pi) + 0.007 * i),
            lambda t: 0.012 * (1 - t),
            blue if i else sky,
            12,
        )
    b.bone = "Pinion." + str(side)

    def flight(t, v):
        return (
            hip
            + X * side * (0.018 + (0.234 - 0.056 * v) * t)
            + Y * (-0.041 + 0.114 * t**2 + 0.099 * v * (1 - t))
            + Z * (0.024 + 0.042 * sin(pi * t) - 0.018 * v)
        )

    b.grid("Wing", flight, 27, 9, blue)
    tube(lambda t: flight(t, 0), lambda t: 0.012 * (1 - t), sky, 19)
    for j in range(8):
        p = flight(0.241 + 0.09 * j, 0.49)
        q = (
            hip
            + X * side * (0.142 + 0.019 * j)
            + Y * (0.148 - 0.007 * j)
            + Z * (0.011 + 0.005 * j)
        )
        tube(
            lambda t: p.lerp(q, t) - Z * 0.016 * sin(pi * t),
            lambda t: 0.004 * (1 - t) + 0.01 * sin(pi * t),
            blue if j % 3 else sky,
            16,
        )
for j in range(9):
    b.bone = "Daub." + str(j)
    sphere(hip, (0.013, 0.028 + 0.006 * (j % 3), 0.014), blue if j % 2 else sky, 10)
finish(body, rig, None)
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
    if name in ("Head", "Fringe"):
        # Round the waves over the forehead without flattening the bun.
        q = v.co - face
        lateral = q.dot(right)
        outer = ease((q.dot(forward) + 0.142) / 0.033)
        radius = (
            0.119
            - 0.038 * (lateral / 0.092) ** 2
            - 0.012 * (q.dot(forward) / 0.087) ** 2
        )
        if q.z > radius:
            v.co.z -= outer * 0.866 * (q.z - radius)
    if name.startswith("Thigh"):
        s = name[5:]
        a, k, h = legs[s]
        low = ease((k.z + 0.094 - z) / 0.227)
        high = ease((z - 0.823) / 0.165)
        bind(v, {"Shin" + s: low, "Thigh" + s: 1 - low - high, "Root": high})
    if name == "Root" and z < 1.102:
        flow = ease((1.062 - z) / 0.541)
        left = ease((0.092 - x) / 0.184)
        # The knee lifts the apron before the trailing hem catches up.
        # Carry the front panels with the thigh, tapering to the hips.
        knee = ease((-y - 0.056) / 0.132) * ease((0.979 - z) / 0.241)
        lift = ease((0.041 - x) / 0.12)
        bind(
            v,
            {
                "Root": (1 - flow) * (1 - knee),
                "Hem.1": flow * (1 - left) * (1 - knee),
                "Hem.-1": flow * left * (1 - knee),
                "Thigh.1": knee * (1 - lift),
                "Thigh.-1": knee * lift,
            },
        )
    if name == "Spine" and z < 1.314:
        bend = ease((z - 1.127) / 0.194)
        bind(v, {"Root": 1 - bend, "Spine": bend})
counts = dict(Idle=98, Move=36, Attack=72, Hit=22, Victory=84, Yield=58)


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
    inhale = sin(p) * (name == "Idle")
    inspect = beat("Idle", 0.062, 0.302, 0.469, 0.713)
    spot = beat("Idle", 0.473, 0.694, 0.768, 0.981)
    brace = beat("Attack", 0.004, 0.134, 0.226, 0.383)
    draw = beat("Attack", 0.138, 0.311, 0.349, 0.479)
    flick = beat("Attack", 0.334, 0.453, 0.487, 0.656)
    arc = beat("Attack", 0.434, 0.573, 0.607, 0.837)
    follow = beat("Attack", 0.556, 0.711, 0.781, 0.956)
    recoil = beat("Hit", 0.007, 0.182, 0.263, 0.584)
    guard = beat("Hit", 0.207, 0.443, 0.597, 0.982)
    raise_tile = beat("Victory", 0.027, 0.333, 0.74, 0.958)
    turn = beat("Victory", 0.289, 0.511, 0.653, 0.837)
    proud = beat("Victory", 0.469, 0.916)
    fold = beat("Yield", 0.012, 0.472)
    resign = beat("Yield", 0.285, 0.957)
    shift = V(
        (
            0.037 * pace
            + 0.012 * inhale
            + 0.017 * inspect
            + 0.041 * brace
            + 0.056 * draw
            - 0.082 * flick
            - 0.064 * arc
            - 0.023 * follow
            + 0.047 * recoil
            - 0.026 * guard
            - 0.028 * raise_tile
            + 0.052 * resign,
            0.016 * inspect
            + 0.034 * brace
            - 0.048 * draw
            - 0.167 * flick
            - 0.144 * arc
            - 0.042 * follow
            + 0.071 * recoil
            - 0.073 * guard
            + 0.028 * raise_tile
            - 0.101 * resign,
            0.009 * inhale
            - 0.019 * pace**2
            - 0.018 * inspect
            - 0.051 * brace
            - 0.022 * draw
            - 0.054 * flick
            - 0.049 * arc
            - 0.019 * follow
            - 0.047 * recoil
            - 0.072 * guard
            + 0.011 * raise_tile
            + 0.008 * proud
            - 0.034 * fold
            - 0.173 * resign,
        )
    )
    yaw = (
        -0.182 * pace
        + 0.139 * inspect
        - 0.276 * spot
        - 0.32 * brace
        - 0.461 * draw
        + 0.463 * flick
        + 0.359 * arc
        + 0.289 * follow
        - 0.419 * recoil
        - 0.38 * guard
        - 0.125 * raise_tile
        - 0.491 * turn
        + 0.152 * proud
        + 0.216 * fold
        - 0.138 * resign
    )
    bend = (
        0.015 * inhale
        + 0.041 * pace**2
        + 0.086 * inspect
        - 0.082 * spot
        + 0.131 * brace
        - 0.097 * draw
        + 0.156 * flick
        + 0.126 * arc
        - 0.032 * follow
        - 0.207 * recoil
        + 0.231 * guard
        - 0.068 * raise_tile
        - 0.044 * proud
        + 0.114 * fold
        + 0.226 * resign
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, bend)
        @ Q(
            Y,
            0.04 * pace
            + 0.086 * inspect
            - 0.134 * draw
            - 0.089 * flick
            + 0.15 * arc
            + 0.165 * recoil
            - 0.096 * guard
            - 0.11 * raise_tile
            - 0.107 * resign,
        )
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.69 * yaw
            + 0.173 * inspect
            - 0.316 * spot
            - 0.461 * brace
            - 0.176 * draw
            - 0.269 * flick
            - 0.183 * arc
            + 0.182 * follow
            + 0.235 * recoil
            - 0.276 * guard
            + 0.255 * raise_tile
            - 0.027 * turn
            - 0.43 * fold,
        )
        @ Q(
            X,
            0.261 * inspect
            - 0.133 * spot
            + 0.179 * brace
            - 0.112 * draw
            + 0.207 * flick
            + 0.076 * arc
            - 0.047 * follow
            - 0.159 * recoil
            + 0.218 * guard
            - 0.074 * raise_tile
            + 0.088 * turn
            - 0.067 * proud
            + 0.224 * fold
            + 0.208 * resign
            + 0.033 * pace,
        )
        @ Q(
            Y,
            -0.184 * inspect
            + 0.117 * spot
            + 0.112 * draw
            - 0.126 * arc
            - 0.198 * recoil
            + 0.114 * turn
            + 0.159 * resign,
        ),
    )
    key(
        "Fringe",
        Q(
            Y,
            0.07 * inhale
            + 0.171 * pace
            + 0.318 * draw
            - 0.431 * flick
            + 0.351 * arc
            - 0.166 * follow
            + 0.406 * recoil
            - 0.222 * guard
            + 0.116 * turn
            - 0.206 * resign,
        ),
    )
    key(
        "Pack",
        Q(
            X,
            0.117 * pace
            - 0.071 * brace
            - 0.158 * flick
            - 0.093 * arc
            - 0.12 * guard
            - 0.176 * resign,
        )
        @ Q(
            Z, -0.113 * pace - 0.146 * draw + 0.173 * arc - 0.109 * recoil - 0.11 * turn
        ),
    )
    key(
        "Pot",
        Q(
            X,
            0.124 * pace
            - 0.116 * brace
            - 0.29 * flick
            - 0.251 * arc
            - 0.18 * recoil
            - 0.231 * guard
            - 0.147 * resign,
        )
        @ Q(Y, 0.142 * abs(pace) + 0.196 * draw + 0.18 * arc + 0.174 * recoil),
    )
    for side in (-1, 1):
        s = "." + str(side)
        a, k, h = legs[s]
        step = beat("Attack", 0.183, 0.443, 0.662, 0.933) if side < 0 else 0
        foot = (
            h
            + Y * (0.139 * side * cos(p) * walk - 0.254 * step)
            + Z * (0.071 * max(0, side * pace) ** 2 + 0.302 * step * (1 - step))
        )
        upper, lower, ext = solve(a, k, h, foot - a - shift)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted())
        key(
            "Hem" + s,
            Q(
                X,
                0.202 * side * cos(p) * walk
                - 0.302 * step
                + 0.101 * draw
                - 0.119 * arc
                - 0.077 * guard
                - 0.168 * resign,
            )
            @ Q(
                Y,
                -side
                * (0.053 * abs(pace) + 0.076 * draw + 0.072 * arc + 0.094 * resign),
            )
            @ Q(
                Z,
                -0.11 * draw
                + 0.131 * arc
                + 0.184 * follow
                - 0.147 * recoil
                - 0.073 * turn,
            ),
        )
    # Curl the display hand, then roll the tile to show the hidden bird.
    key(
        "Arm.1",
        Q(
            Y,
            -0.128 * abs(pace)
            - 0.109 * inspect
            - 0.159 * brace
            - 0.207 * draw
            - 0.426 * flick
            - 0.279 * arc
            - 0.144 * follow
            - 0.208 * recoil
            - 0.261 * guard
            - 0.617 * raise_tile
            - 0.193 * fold
            - 0.196 * resign,
        )
        @ Q(
            X,
            0.142 * pace
            - 0.327 * inspect
            - 0.177 * brace
            - 0.173 * draw
            + 0.096 * flick
            + 0.195 * arc
            - 0.218 * recoil
            - 0.572 * guard
            - 0.416 * raise_tile
            + 0.066 * fold
            + 0.041 * resign,
        ),
    )
    key(
        "Forearm.1",
        Q(
            X,
            0.098 * pace
            - 0.139 * inspect
            + 0.109 * brace
            - 0.14 * draw
            + 0.117 * flick
            - 0.12 * arc
            - 0.16 * recoil
            - 0.211 * guard
            - 0.252 * raise_tile
            + 0.193 * fold
            + 0.13 * resign,
        )
        @ Q(Z, -0.116 * inspect + 0.181 * draw - 0.197 * guard + 0.163 * turn),
    )
    key(
        "Hand.1",
        Q(
            Z,
            0.126 * pace
            - 0.204 * inspect
            + 0.164 * recoil
            + 0.188 * raise_tile
            - 0.795 * turn,
        )
        @ Q(
            X,
            0.211 * inspect
            + 0.087 * draw
            + 0.252 * guard
            + 0.674 * raise_tile
            - 0.191 * resign,
        )
        @ Q(
            Y,
            -0.156 * inspect
            - 0.204 * guard
            + 0.182 * raise_tile
            + 0.463 * turn
            + 0.079 * fold,
        ),
    )
    key("Implement")
    # Paint a high comma with the brush before snapping the wrist
    # forward. Use the actual bristle tip as the launch point.
    arm = Q(
        Y,
        0.119 * abs(pace)
        + 0.147 * inspect
        + 0.348 * brace
        + 0.852 * draw
        + 0.099 * flick
        + 0.133 * arc
        + 0.278 * follow
        + 0.22 * recoil
        + 0.231 * guard
        + 0.325 * raise_tile
        + 0.126 * resign,
    ) @ Q(
        X,
        -0.36 * pace
        - 0.21 * inspect
        + 0.089 * spot
        + 0.241 * brace
        - 0.246 * draw
        - 1.091 * flick
        - 0.861 * arc
        - 0.478 * follow
        + 0.193 * recoil
        - 0.476 * guard
        - 0.225 * raise_tile
        + 0.11 * fold,
    )
    elbow = Q(
        Z,
        0.188 * inspect
        + 0.446 * draw
        + 0.056 * flick
        + 0.37 * arc
        + 0.171 * follow
        + 0.169 * guard
        + 0.167 * turn,
    ) @ Q(
        X,
        -0.103 * pace
        - 0.514 * inspect
        - 0.38 * brace
        - 1.678 * draw
        - 0.206 * flick
        - 0.312 * arc
        - 0.073 * follow
        + 0.117 * recoil
        - 0.32 * guard
        - 0.428 * raise_tile
        + 0.176 * fold,
    )
    wrist = Q(
        X,
        0.119 * pace
        - 0.296 * inspect
        - 0.264 * brace
        - 0.328 * draw
        + 0.117 * flick
        + 0.512 * arc
        + 0.298 * follow
        + 0.272 * recoil
        - 0.12 * guard
        - 0.62 * raise_tile
        + 0.199 * resign,
    ) @ Q(
        Y,
        0.284 * draw
        - 0.288 * flick
        - 0.228 * arc
        + 0.212 * follow
        + 0.263 * recoil
        - 0.139 * resign,
    )
    key("Arm.-1", arm)
    key("Forearm.-1", elbow)
    key("Hand.-1", wrist)
    key("Brush")
    a, e, w, c = arms[-1]
    tip = (
        hip
        + shift
        + spine
        @ (a - hip + arm @ (e - a + elbow @ (w - e + wrist @ (c + axis * 0.252 - w))))
    )
    f = t * 72
    flight = beat("Attack", 31 / 72, 39 / 72)
    size = beat("Attack", 27 / 72, 34 / 72, 39 / 72, 44 / 72)
    pos = (
        tip.lerp(V((0, -1.48, 1.158)), flight)
        + Z * 0.113 * sin(pi * flight)
        - Y * 0.138 * ease((f - 39) / 6) * size
    )

    def paint_bone(name0, q, position, scale):
        key(name0, q, position - hip - shift)
        bone = rig.pose.bones[name0]
        bone.scale = V((1, 1, 1)) * max(0.0001, scale)
        bone.keyframe_insert("scale", frame=round(t * counts[name]))

    paint_bone(
        "Swallow",
        Q(Z, 0.443 * (1 - flight) * size) @ Q(X, (0.56 * flight - 0.22) * size),
        hip.lerp(pos, ease(size * 36)),
        size,
    )
    for side in (-1, 1):
        key(
            "Pinion." + str(side),
            Q(Y, side * size * (0.944 * sin((f - 32) * 1.096) - 0.253)),
        )
    for i in range(9):
        age = f - 37 - 0.42 * i
        amount = beat(
            "Attack",
            (37 + 0.42 * i) / 72,
            (40 + 0.42 * i) / 72,
            (44 + 0.42 * i) / 72,
            (51 + 0.42 * i) / 72,
        )
        u = min(1, max(0, age / 14))
        a = i * tau / 9
        blob = V(
            (
                0.349 * cos(a) * u,
                -1.48 - 0.166 * u,
                1.158 + 0.361 * sin(a) * u - 0.421 * u * u,
            )
        )
        paint_bone(
            "Daub." + str(i),
            Q(X, a) @ Q(Z, amount * 3.111),
            hip.lerp(blob, ease(amount * 36)),
            amount,
        )


bake(rig, tuple(counts.values()), pose)
