"""Maud Weir, wader stitcher. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/maud_weir"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Maud Weir" and len(body.data.vertices) == 37642
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj != body:
        bpy.data.objects.remove(obj, do_unlink=True)


def ease(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)


hip = V((0, 0.015, 0.958))
face = V((0.009, -0.156, 1.641))
mount = V((-0.069, 0.157, 1.406))
basket = V((-0.069, 0.27, 1.104))
hands = json.loads((source / "hand-landmarks.json").read_text())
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


joint("Root", hip - Z * 0.181, hip, None)
joint("Spine", hip, V((0, -0.06, 1.442)), "Root")
joint("Head", face - Z * 0.083, face + Z * 0.082, "Spine")
legs = {}
for side in (-1, 1):
    s = "." + str(side)
    ankle = V((side * 0.174, -side * 0.112, 0.125))
    start = hip + X * 0.108 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.124
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)
arms = {}


for side in (-1, 1):
    s = "." + str(side)
    a = V((0.201 * side, -0.043 + 0.012 * side, 1.417 - 0.007 * side))
    e = V((0.304 * side, -0.088, 1.128 - 0.023 * side))
    c = V((0.149 * side, -0.255, 1.367 - 0.027 * side))
    w = c + V((0.064 * side, -0.011, -0.059))
    arms[side] = a, e, w, c
    joint("Arm" + s, a, e, "Spine")
    joint("Forearm" + s, e, w, "Arm" + s)
    joint("Hand" + s, w, c, "Forearm" + s)
    for idx, name in enumerate(["Thumb", "Index", "Middle", "Ring", "Little"]):
        p = c + Z * (0.032 - 0.02 * (idx - 1)) + X * side * 0.035
        joint(name + s, p, p - X * side * 0.035, "Hand" + s)
    joint("Strap" + s, c, c - Z * 0.121, "Hand" + s)
    joint(
        "Skirt" + s, hip + X * side * 0.119, hip + X * 0.186 * side - Z * 0.532, "Root"
    )
    joint(
        "Tie" + s,
        hip + X * side * 0.185 + Z * 0.166,
        hip + X * side * 0.211 - Z * 0.312,
        "Root",
    )
joint("Implement", mount, mount - Z * 0.377, "Spine")
joint("Yarn", basket + X * 0.214, basket + X * 0.214 - Z * 0.194, "Implement")
joint("Shears", basket - X * 0.11, basket - X * 0.11 - Z * 0.147, "Implement")
joint("Fringe", face + X * 0.071 + Z * 0.051, face + X * 0.089 - Z * 0.065, "Head")
joint("Wake", hip, hip + Z * 0.075, "Root")
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(375)
front = paint("Dunmire", folder / "march-concepts/maud_weir.webp")
back = paint("Mist", folder / "march-back-paintings/maud_weir-rear.webp")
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
flesh = material("Windburn", (0.196, 0.094, 0.059))
pink = material("Nails", (0.269, 0.157, 0.122))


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
    d = (v - mid) * 2.271
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x *= 0.968
    z *= 1.054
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
        mesh.vertices[i].co.y -= 0.00461
    eye_sculpt(mesh, **options)
    for i in corners:
        mesh.vertices[i].co.y += 0.00461


b.eyes = windward
with tempfile.TemporaryDirectory() as tmp:
    coords = Path(tmp) / "maudweir.json"
    coords.write_text(json.dumps(fitted))
    loc, right, forward, up, points, skin = fit_face(
        folder,
        "maud_weir",
        rig,
        b,
        front,
        face,
        0.213,
        -0.13,
        1,
        False,
        0.51,
        0.00357,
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
    material("Chestnut", rgb)
    for rgb in [
        (0.021, 0.011, 0.008),
        (0.053, 0.026, 0.016),
        (0.078, 0.033, 0.018),
        (0.151, 0.093, 0.066),
        (0.239, 0.167, 0.132),
    ]
]
rose = material("Cracked lip", (0.181, 0.079, 0.057))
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
            - up * (0.007 - 0.002 * side - 0.004 * sin(t * pi))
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
sphere(loc(0, -0.011, -0.034), (0.063, 0.061, 0.06), skin, 29)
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


def uvpx(x, y):
    return x / 520, 1 - y / 520


# Build swept chestnut hair in sections along the temples, gathered
# into a fraying knot. A loose strand above the ear swings separately.
def scalp(t, v):
    a = t * tau
    q = (2.012 - 0.976 * cos(a)) * v
    return loc(
        0.086 * sin(a) * sin(q),
        -0.017 + 0.117 * cos(a) * sin(q),
        0.011 + 0.106 * cos(q),
    )


b.grid("Swept hair", scalp, 46, 31, curls[0])
bun = loc(-0.021, -0.127, 0.048)
sphere(bun, (0.063, 0.064, 0.06), curls[1], 22)
for i in range(139):
    a = i / 139 + 0.004 * cos(i)
    p = scalp(a, 0.99)
    q = bun + right * 0.038 * sin(34 * a) + up * 0.033 * cos(26 * a)
    h = rng.uniform(0.001, 0.009)

    def strand(t):
        u = tau * a
        s = p.lerp(q, t)
        s += right * (0.046 * sin(u) * sin(pi * t) + 0.003 * cos(13 * t + i))
        s += up * ((0.026 + 0.033 * cos(u) + h) * sin(pi * t) + 0.003 * sin(13 * t + i))
        s += forward * 0.011 * cos(u) * sin(7 * t)
        return s

    tube(strand, lambda t: 0.001 + 0.0044 * sin(t * pi), curls[i % 3], 23)
    tube(
        lambda t: strand(t) + 0.004 * (up + right * sin(t * 12 + i)),
        lambda t: 0.00086 * sin(t * pi),
        rng.choice(curls),
        21,
    )
for side in (-1, 1):
    for i in range(26):
        p = loc(side * (0.018 + 0.002 * i), 0.062, 0.079 - 0.0011 * i)
        q = loc(side * 0.072, -0.051, 0.017 - 0.0021 * i)

        def curl(t):
            return p.lerp(q, t) + V(
                (
                    side * (0.018 * sin(t * pi) + 0.006 * sin(10 * t + i)),
                    0.011 * cos(t * 11 + i),
                    0.019 * sin(t * pi),
                )
            )

        tube(curl, lambda t: 0.0038 * sin(t * pi), curls[i % 4], 17)
for side in (-1, 1):
    for i in range(43):
        u = i / 42
        p = loc(side * (0.038 + 0.039 * u), 0.066 - 0.047 * u, 0.072 - 0.078 * u)
        q = bun + right * (side * 0.036) + up * (0.034 - 0.077 * u)

        def sweep(t):
            return (
                p.lerp(q, t)
                + right * side * (0.042 * sin(t * pi) + 0.003 * cos(t * 8 + i))
                + up * (0.038 * sin(t * pi) + 0.004 * sin(11 * t + i))
            )

        tube(sweep, lambda t: 0.002 + 0.0061 * sin(pi * t), curls[i % 3], 21)
        tube(
            lambda t: sweep(t) + right * side * 0.006,
            lambda t: 0.0011 * sin(pi * t),
            curls[i % 4],
            17,
        )
for side in (-1, 1):
    for i in range(24):
        p = loc(side * (0.024 + 0.0011 * i), 0.068, 0.084 - 0.001 * i)
        q = loc(side * 0.078, -0.043, 0.011 - 0.002 * i)

        def wisps(t):
            return p.lerp(q, t) + V(
                (
                    side * (0.047 * sin(pi * t) + 0.003 * cos(8 * t + i)),
                    0.019 * sin(2 * pi * t),
                    0.012 * sin(t * 7 + i),
                )
            )

        tube(wisps, lambda t: 0.004 * sin(t * pi), curls[i % 4], 23)
    for i in range(11):
        p = loc(side * (0.047 + 0.0025 * i), 0.052 - 0.002 * i, 0.059 - 0.002 * i)
        q = loc(side * 0.085, -0.023, 0.012 - 0.002 * i)
        tube(
            lambda t: p.lerp(q, t)
            + right * side * 0.016 * sin(pi * t)
            + forward * 0.012 * sin(pi * t)
            + up * 0.004 * cos(7 * t + i),
            lambda t: 0.0031 * sin(t * pi),
            curls[i % 3],
            17,
        )
    for i in range(15):
        p = loc(side * 0.068, -0.036, 0.02 - 0.002 * i)
        q = loc(side * 0.057, -0.049, -0.073 + 0.0016 * i)
        tube(
            lambda t: p.lerp(q, t)
            + right * side * 0.006 * sin(9 * t + i)
            + forward * 0.008 * sin(13 * t + i),
            lambda t: 0.0036 * (1 - 0.926 * t),
            curls[i % 4],
            17,
        )
for i in range(42):
    a = tau * i / 42

    def coil(t):
        u = a + t * 4.071
        r = 0.056 + 0.014 * sin(9 * t + i)
        return bun + r * (right * cos(u) + up * sin(u)) + 0.066 * forward * cos(t * pi)

    tube(coil, lambda t: 0.0041 * sin(pi * t), curls[i % 4], 21)
    tube(
        lambda t: coil(t) + right * 0.017 * sin(t * 8),
        lambda t: 0.0012 * sin(t * pi),
        rng.choice(curls),
        22,
    )
tube(lambda t: bun + V((0.167 * (t - 0.5), -0.012, 0.084 * (t - 0.5))), 0.005, wood, 12)
sphere(bun + V((-0.084, -0.012, -0.042)), (0.01, 0.012, 0.011), brass, 11)
for side in (-1, 1):
    if side > 0:
        b.bone = "Fringe"
    for i in range(10):
        r = rng.uniform(0.061, 0.123)

        def lock(t):
            return loc(
                side * (0.029 + 0.057 * t + 0.01 * sin(t * 11 + i)),
                0.046 + 0.014 * cos(7 * t + i) + 0.024 * sin(t * pi),
                0.074 - (0.052 + r) * t + 0.011 * sin(t * 5 + i),
            )

        tube(lock, lambda t: 0.003 * (1 - 0.943 * t), curls[i % 4], 21)
b.bone = "Spine"


def neck(t, v):
    a = t * tau
    r = 0.062 + 0.041 * (1 - v) ** 3 + 0.004 * cos(a * 5 + v * 4)
    return V(
        (
            0.008 * v + r * sin(a),
            -0.044 - 0.111 * v - (r + 0.009) * cos(a),
            1.329 + 0.298 * v,
        )
    )


cloth(neck, 41, 21, front, lambda t, v: uvpx(311 + 6 * sin(t * tau), 87 - 15 * v))
# Maud works with two different colours of gut, even along the soles.
ochre = material("Yellow gut", (0.52, 0.236, 0.034))
wax = material("Waxed red thread", (0.27, 0.049, 0.031))
for side in (-1, 1):
    s = "." + str(side)
    a, k, h = legs[s]
    base = h - Z * 0.125
    b.bone = "Foot" + s
    thread = ochre if side > 0 else wax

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
            (w * sin(t * tau) + 0.11 * side * d * cos(t * tau), y - d * cos(t * tau), z)
        )

    cloth(
        shoe,
        43,
        7,
        front,
        lambda t, v: uvpx(
            (342 if side > 0 else 242) + 14 * sin(t * tau),
            (477 if side > 0 else 484) - 26 * v,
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
            + 0.019 * v
            + 0.008 * cos(7 * a + v * 4)
            + 0.008 * cos(v * 29 + 4 * sin(a)) * (1 - v)
        )
        return p + V((r * sin(a), -(r + 0.003) * cos(a), 0.017 * sin(a * 3 + v * 8)))

    cloth(
        boot,
        41,
        29,
        front,
        lambda t, v: uvpx(
            (336 if side > 0 else 242) + 10 * sin(t * tau),
            (454 - 69 * v if side > 0 else 461 - 41 * v),
        ),
    )
    if side > 0:
        for u in (0.51, 0.536, 0.559):
            tube(lambda t: boot(t, u), 0.007, hemp if u < 0.55 else ochre, 37)
        for i in range(17):
            tube(
                lambda t: boot(0.373 + 0.018 * t, 0.063 + i * 0.029), 0.0037, thread, 6
            )
    else:
        for j in range(5):
            tube(
                lambda t: boot(t, 0.048 + j * 0.059 + 0.037 * cos(t * tau + j)),
                0.006,
                knot,
                32,
            )
        for sign in (-1, 1):
            tube(
                lambda t: boot(sign * 0.053 * cos(17 * t), 0.045 + 0.344 * t),
                0.004,
                hemp,
                44,
            )
    b.bone = "Thigh" + s
    tube(lambda t: k.lerp(a, t), 0.092, knot, 13)
    sphere(k, (0.094, 0.095, 0.092), knot, 14)
# The lace, oxblood, indigo and sacking layers overlap on both hips.
# A broad weighted hem is pushed up by the raised knee under it.
lace = material("Parchment lace", (0.354, 0.223, 0.133))
b.bone = "Root"


def skirt(t, v):
    a = t * tau
    r = 0.173 + 0.118 * v + 0.014 * sin(14 * a + v * 5) + 0.009 * cos(a * 23 - v * 6)
    hem = 0.026 * sin(a * 3) + 0.016 * cos(9 * a) + 0.01 * sin(19 * a)
    return hip + V((r * sin(a), -(r + 0.018) * cos(a), 0.162 - 0.798 * v + hem * v**6))


cloth(
    skirt,
    99,
    36,
    back,
    lambda t, v: uvpx(
        206 + 23 * sin(t * tau) + 7 * sin(11 * t), 318 + 67 * v + 12 * cos(6 * tau * t)
    ),
)
b.grid("Skirt lining", lambda t, v: skirt(t, 1).lerp(hip - Z * 0.528, v), 99, 5, knot)
for i in range(86):
    a = i / 86
    tube(
        lambda t: skirt(a + 0.009 * t, 1) - Z * 0.007 * sin(t * pi),
        0.0025,
        lace if i % 4 else knot,
        7,
    )
for a0, a1, length, centre, spread, y0, layer in [
    (-0.1, 0.612, 0.673, 317, 12, 307, 0),
    (0.543, 0.985, 0.713, 231, 11, 348, 0),
    (-0.357, 0.074, 0.659, 246, 17, 286, 1),
    (0.152, 0.737, 0.677, 300, 11, 301, 1),
    (-0.073, 0.219, 0.511, 329, 17, 254, 2),
    (0.414, 0.696, 0.535, 242, 13, 233, 2),
]:

    def panel(t, v):
        a = (a0 + (a1 - a0) * t) * tau
        r = (
            0.201
            + 0.114 * v
            + 0.027 * layer
            + 0.018 * sin(11 * a + v * 5)
            + 0.011 * cos(16 * a + v * 9)
        )
        hem = 0.081 * (t - 0.5) + 0.014 * cos(13 * a) + 0.013 * sin(a * 7)
        return hip + V(
            (r * sin(a), -(r + 0.013) * cos(a), 0.168 - length * v + hem * v**4)
        )

    if layer == 2:
        centre, spread, y0 = (323, 24, 253) if a0 < 0 else (232, 20, 246)
    if layer == 1:
        centre, spread, y0 = (246, 15, 311) if a0 < 0 else (299, 16, 298)
    if layer == 0:
        centre, spread, y0 = 302, 15, 347
    total = 4 - layer
    for strip in range(total):
        cloth(
            lambda t, v: panel((strip + t) / total, v),
            19,
            27,
            front if a0 < 0 else back,
            lambda t, v: uvpx(
                centre + spread * (t - 0.5) * 1.67 + 3 * sin(5 * v),
                y0 - 38 + 71 * v + 3 * sin(8 * t + strip),
            ),
        )
        tube(lambda t: panel((strip + 0.028) / total, t), 0.0024, knot, 26)
        for i in range(13):
            tube(
                lambda t: panel((strip + 0.02 + 0.042 * t) / total, 0.091 + i * 0.067),
                0.002,
                hemp,
                4,
            )
    tube(lambda t: panel(t, 0.964), 0.003, knot, 59)
    for i in range(21):
        tube(lambda t: panel((i + 0.57 * t) / 21, 0.955 + 0.021 * t), 0.0024, lace, 7)
        u = rng.uniform(0.026, 0.947)
        tube(
            lambda t: panel(u, 1) - Z * 0.018 * t + X * 0.004 * sin(6 * t),
            lambda t: 0.002 * (1 - t),
            hemp,
            7,
        )
for side in (-1, 1):
    b.bone = "Tie." + str(side)

    def sash(t, v):
        a = side * (1.442 + 0.411 * t + 0.264 * v)
        r = 0.221 + 0.123 * v + 0.019 * sin(t * 16 + v * 6)
        return hip + V(
            (
                r * sin(a),
                -r * cos(a),
                0.175 - 0.351 * v + 0.061 * t + 0.02 * sin(t * 11),
            )
        )

    cloth(sash, 23, 21, back, lambda t, v: uvpx(181 + 11 * t, 198 + 49 * v))
b.bone = "Spine"


def jacket(t, v):
    a = t * tau
    z, r, d, y = [
        (0.951, 0.193, 0.166, 0.021),
        (1.043, 0.189, 0.163, 0.012),
        (1.128, 0.171, 0.153, 0.004),
        (1.211, 0.166, 0.149, -0.017),
        (1.284, 0.183, 0.194, -0.043),
        (1.356, 0.201, 0.189, -0.051),
        (1.413, 0.218, 0.161, -0.059),
        (1.469, 0.192, 0.118, -0.071),
        (1.503, 0.081, 0.079, -0.093),
    ][round(8 * v)]
    wrinkle = 0.007 * sin(9 * a + v * 8) + 0.007 * cos(13 * a - 11 * v)
    return V(
        ((r + wrinkle) * sin(a), y - (d + wrinkle) * cos(a), z + 0.009 * sin(a * 11))
    )


cloth(jacket, 68, 8, back, lambda t, v: uvpx(231 + 19 * sin(t * tau), 171 - 71 * v))
b.grid("Neck seam", lambda t, v: jacket(t, 1).lerp(neck(t, 0.62), v), 41, 5, knot)
sphere(V((0.004, -0.087, 1.445)), (0.104, 0.113, 0.081), knot, 26)
for j in range(4):

    def belt(t):
        a = t * tau
        return V(
            (
                0.182 * sin(a),
                -0.012 - 0.165 * cos(a),
                1.116 + 0.014 * j + 0.019 * sin(2 * a + j * 0.43),
            )
        )

    tube(belt, 0.013, knot if j != 2 else night, 44)
    tube(lambda t: belt(t) + Z * 0.012, 0.003, wood, 42)
for side in (-1, 1):

    def strap(t, v):
        c = arms[side][3]
        path = [
            V((side * 0.112, -0.211, 1.163)),
            V((side * 0.137, -0.236, 1.257)),
            c,
            V((side * 0.16, -0.188, 1.442)),
            V((side * 0.143, -0.056, 1.506)),
            V((side * 0.123, 0.077, 1.488)),
            mount + side * X * 0.146,
        ]
        return path[round(6 * v)] + X * 0.052 * (t - 0.5)

    cloth(strap, 6, 6, front, lambda t, v: uvpx(287 + 9 * t, 156 - 59 * v))
    for t0 in (0.042, 0.962):
        for j in range(6):
            tube(
                lambda t: strap(t0, j / 6).lerp(strap(t0, (j + 1) / 6), t),
                0.0046,
                knot,
                8,
            )
    for j in range(2):
        loop(
            strap(0.5, (1 + 3 * j) / 6),
            X * 0.03,
            Y * 0.011 + Z * 0.021,
            0.004,
            brass,
            16,
        )
wine = material("Plum wool", (0.094, 0.022, 0.022))
for i in range(4):
    tube(
        lambda t: V(
            (
                0.104 * sin(t * tau),
                -0.108 - 0.118 * cos(t * tau),
                1.44 + 0.026 * i - 0.026 * cos(t * tau) + 0.009 * cos(2 * tau * t + i),
            )
        ),
        0.024,
        wine if i % 2 else knot,
        37,
    )
for i in range(5):

    def wrap(t):
        a = t * tau
        return V(
            (
                0.127 * sin(a),
                -0.098 - 0.139 * cos(a),
                1.442 + 0.017 * i - 0.067 * cos(a) + 0.015 * sin(a * 2 + i),
            )
        )

    tube(wrap, 0.018, wine if i % 3 else knot, 46)
    tube(lambda t: wrap(t) + Z * 0.013, 0.0037, wax, 45)
sphere(V((0.012, -0.244, 1.401)), (0.039, 0.031, 0.032), wine)
for side in (-1, 1):

    def flap(t, v):
        return V(
            (
                0.012 + side * 0.056 * v + 0.057 * (t - 0.5),
                -0.263 + 0.018 * v + 0.009 * sin(t * 7 + v * 9),
                1.403 - 0.191 * v + 0.039 * t + 0.031 * v * side,
            )
        )

    cloth(flap, 14, 22, front, lambda t, v: uvpx(327 + 6 * t, 109 + 36 * v))
    tube(lambda t: flap(0.97, t), 0.0036, wax, 21)
linen = material("Salt-stained roll", (0.207, 0.139, 0.093))
for side in (-1, 1):
    s = "." + str(side)
    shoulder, elbow, wrist, contact = arms[side]
    b.bone = "Spine"
    cloth(
        lambda t, v: shoulder
        + V(
            (
                0.083 * sin(pi * v) * sin(t * tau),
                0.081 * sin(pi * v) * cos(t * tau),
                0.079 * cos(pi * v),
            )
        ),
        31,
        17,
        back,
        lambda t, v: (0.431 + 0.016 * sin(t * tau), 0.786 - 0.067 * v),
    )
    b.bone = "Arm" + s
    axis = (elbow - shoulder).normalized()
    cross = axis.cross(X).normalized()
    lateral = cross.cross(axis)

    def puff(t, v):
        angle = tau * t
        radius = (
            0.083
            - 0.012 * v
            + 0.008 * sin(v * pi)
            + 0.008 * sin(7 * angle + v * 5)
            + 0.008 * cos(29 * v + 2 * sin(angle * 3))
        )
        return shoulder.lerp(elbow, -0.063 + 0.997 * v) + radius * (
            lateral * sin(angle) + cross * cos(angle)
        )

    cloth(
        puff,
        44,
        26,
        back,
        lambda t, v: uvpx(211 - 24 * v + 7 * sin(t * tau), 112 + 34 * v),
    )
    cloth(
        lambda t, v: puff(t, 0).lerp(shoulder - axis * 0.075, v)
        - axis * (0.009 * sin(v * pi)),
        44,
        14,
        back,
        lambda t, v: uvpx(202 + 8 * sin(t * tau), 91 + 11 * v),
    )
    for v in (0.801, 0.876, 0.937, 0.987):
        tube(
            lambda t: puff(t, v),
            0.014 if v > 0.9 else 0.009,
            knot if v < 0.87 else linen,
            42,
        )
    b.grid("Fold lining", lambda t, v: puff(t, 1).lerp(elbow, v), 44, 6, skin)
    sphere(elbow, (0.045, 0.045, 0.046), flesh, 19)
    b.bone = "Forearm" + s
    axis = (wrist - elbow).normalized()
    cross = axis.cross(Z).normalized()
    lateral = cross.cross(axis)

    def arm(t, v):
        angle = t * tau
        radius = (
            0.041
            - 0.015 * v
            + 0.011 * sin(pi * v) ** 2
            + 0.004 * cos(4 * angle + v * 2)
        )
        return elbow.lerp(wrist, v) + radius * (
            lateral * sin(angle) + cross * cos(angle)
        )

    cloth(
        arm,
        38,
        21,
        front,
        lambda t, v: uvpx(265 + 19 * v + 3 * sin(t * tau), 153 - 17 * v),
    )
    for i in range(5):
        tube(
            lambda t: arm(i * 0.153 + 0.04 * sin(5 * t + i), 0.126 + 0.832 * t),
            lambda t: 0.0015 * sin(t * pi),
            skin,
            13,
        )
    tube(lambda t: arm(t, 0.916), 0.0016, knot, 27)
    b.bone = "Strap" + s
    tube(lambda t: contact + V((0, 0.005, 0.121 * (t - 0.5))), 0.022, wood, 14)
    b.bone = "Hand" + s
    sphere(wrist, (0.036, 0.031, 0.039), flesh, 16)
    sphere(wrist.lerp(contact, 0.53), (0.051, 0.031, 0.046), flesh, 16)
    lm = hands[str(side)]
    for idx, name in enumerate(["Thumb", "Index", "Middle", "Ring", "Little"]):
        b.bone = name + s
        row = lm[1 + 4 * idx : 5 + 4 * idx]
        reach = sum((V(row[j + 1]) - V(row[j])).length for j in range(3))
        if idx == 0:
            tube(
                lambda t: wrist.lerp(contact, t)
                + V((-0.018 * side * t, 0.029 * sin(t * pi), 0.026 * t)),
                0.014,
                flesh,
                14,
            )
        else:

            def finger(t):
                u = t * min(3.95, max(2.884, 161 * reach)) - 0.782
                return contact + V(
                    (
                        side * 0.035 * cos(u),
                        -0.034 * sin(u),
                        0.03 - 0.02 * (idx - 1) + 0.006 * sin(pi * t),
                    )
                )

            tube(finger, lambda t: 0.0118 - 0.0026 * t, flesh, 14)
            sphere(finger(1), (0.008, 0.008, 0.008), pink, 10)
# Suspended embroidery rack. Four uprights, diagonal stays and a
# sloping cloth clamped between ash rollers. Darn the central split.
b.bone = "Implement"


def tarp(t, v):
    x = 0.453 * (t - 0.5)
    return mount + V(
        (
            x,
            0.131 + 0.179 * v + 0.011 * sin(9 * t) * sin(pi * v),
            0.328 - 0.47 * v - 0.024 * sin(t * pi) + 0.006 * sin(11 * t + v * 3),
        )
    )


cloth(tarp, 43, 39, front, lambda t, v: uvpx(179 + 21 * t - 17 * v, 66 + 53 * v))
for i in range(16):
    for side in (-1, 1):
        u = 0.062 if side < 0 else 0.948
        tube(lambda t: tarp(u, (i + 0.613 * t) / 16) + Y * 0.003, 0.0025, knot, 5)
for side in (-1, 1):
    x = side * 0.224

    def upright(t):
        return mount + V((x, 0.031 + 0.065 * t, 0.402 - 0.928 * t))

    tube(upright, 0.021, wood, 21)
    for j in (0, 1):
        p = tarp(0.5 + 0.5 * side, j)
        tube(lambda t: upright(0.073 + 0.481 * j).lerp(p, t), 0.013, knot, 13)
        tube(lambda t: p.lerp(upright(0.402 * (1 - j) + 0.121), t), 0.0048, hemp, 17)
        for i in range(3):
            loop(p + X * (i - 1) * 0.012, Y * 0.031, Z * 0.027, 0.0054, hemp, 19)
            loop(
                upright(0.073 + 0.481 * j) + Z * 0.012 * (i - 1),
                X * 0.026,
                Y * 0.025,
                0.005,
                hemp,
                18,
            )
    tube(lambda t: tarp(0.5 + 0.5 * side, t), 0.013, wood, 19)
    tube(lambda t: tarp(t, 0.5 + 0.5 * side), 0.022, wood, 41)
    for j in (0, 1):
        p = tarp(j, 0.5 + 0.5 * side)
        tube(lambda t: p + X * (j - 0.5) * 0.167 * t, 0.021, wood, 9)
        sphere(p + X * (j - 0.5) * 0.167, (0.019, 0.02, 0.021), knot, 11)
        for i in range(11):
            u = 0.025 + 0.092 * i
            loop(tarp(u, j), Y * 0.032, Z * 0.031, 0.0037, hemp, 13)


def split(v):
    return 0.539 + 0.066 * sin(5 * v) - 0.118 * v


tube(lambda t: tarp(split(t), t) + Y * 0.003, 0.0054, knot, 32)
for i in range(18):
    v = 0.074 + i * 0.049
    tube(
        lambda t: tarp(split(v) + 0.092 * (t - 0.5), v + 0.013 * t)
        + Y * 0.011 * sin(pi * t),
        0.0037,
        night,
        11,
    )


def sack(t, v):
    a = t * tau
    r = 0.162 + 0.047 * sin(v * pi) + 0.011 * cos(8 * a + v * 4)
    return basket + V(
        (
            r * sin(a),
            -0.016 - 0.579 * r * cos(a),
            -0.199 + 0.341 * v + 0.018 * sin(a * 3),
        )
    )


cloth(sack, 39, 21, back, lambda t, v: uvpx(361 + 17 * sin(t * tau), 243 - 24 * v))
b.grid("Pack bottom", lambda t, v: sack(t, 0).lerp(basket - Z * 0.181, v), 39, 4, knot)
for v in (0.189, 0.886):
    tube(lambda t: sack(t, v), 0.008, hemp, 34)
for side in (-1, 1):
    tube(lambda t: sack(side * 0.072, t), 0.01, wood, 24)
    tube(
        lambda t: tarp(0.5 + 0.341 * side, 1).lerp(sack(0.5 + 0.183 * side, 0.857), t),
        0.0051,
        hemp,
        15,
    )
b.bone = "Yarn"
ball = basket + X * 0.214 - Z * 0.094
loop(ball + Z * 0.092, X * 0.026, Y * 0.02 + Z * 0.066, 0.005, wood)
sphere(ball, (0.078, 0.079, 0.079), wine, 21)
for j in range(17):
    q = Q(Y, j * 0.081) @ Q(X, 0.136 * j)
    loop(ball, q @ (X * 0.079), q @ (Z * 0.08), 0.0029, wax if j % 4 else hemp, 22)
b.bone = "Shears"
p = basket - X * 0.11 + Y * 0.121 - Z * 0.09
tube(lambda t: p.lerp(tarp(0.26, 1), t), 0.0036, hemp, 14)
for side in (-1, 1):
    loop(p + X * side * 0.021, X * 0.016, Z * 0.022, 0.004, brass, 16)
    tube(
        lambda t: p + V((side * (0.019 - 0.032 * t), 0.005 * side, -0.02 - 0.106 * t)),
        0.0044,
        iron,
        13,
    )
sphere(p - Z * 0.084, (0.008, 0.009, 0.008), brass, 10)
# A shallow tide rolls out from the yellow sole when it comes down.
b.bone = "Wake"
foam = material("Foam", (0.293, 0.422, 0.411))
for i in range(41):
    a = i * tau / 41
    r = 0.324 + 0.035 * cos(13 * a)
    tube(
        lambda t: hip
        + V((r * sin(a + 0.129 * t), r * cos(a + 0.129 * t), 0.011 * sin(pi * t))),
        lambda t: 0.011 * sin(pi * t),
        foam,
        6,
    )
finish(body, rig, None)
# The hem has three weights: its own sweep on each side and a central
# band around the hips. Leave the rows of embroidery on the cloth.
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
    if name == "Root":
        low = ease((1.121 - z) / 0.492)
        side = ease((x + 0.134) / 0.214)
        bind(v, {"Skirt.1": side * low, "Skirt.-1": (1 - side) * low, "Root": 1 - low})
    elif name == "Spine" and z < 1.216:
        weight = ease((z - 0.978) / 0.212)
        bind(v, {"Root": 1 - weight, "Spine": weight})
    elif name.startswith("Thigh"):
        s = name[5:]
        start, knee, ankle = legs[s]
        low = ease((knee.z + 0.131 - z) / 0.182)
        bind(v, {"Shin" + s: low, "Thigh" + s: 1 - low})
counts = dict(Idle=108, Move=44, Attack=64, Hit=21, Victory=78, Yield=62)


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
    adjust = beat("Idle", 0.064, 0.283, 0.416, 0.713)
    glance = beat("Idle", 0.319, 0.576, 0.697, 0.926)
    brace = beat("Attack", 0.036, 0.202, 0.291, 0.415)
    lift = beat("Attack", 0.208, 27 / 64, 0.438, 36 / 64)
    stamp = beat("Attack", 0.419, 36 / 64, 0.596, 0.769)
    rock = beat("Attack", 0.558, 0.677, 0.717, 0.933)
    recoil = beat("Hit", 0, 0.169, 0.241, 0.733)
    catch = beat("Hit", 0.194, 0.408, 0.494, 0.976)
    inspect = beat("Victory", 0.047, 0.263, 0.368, 0.61)
    smile = beat("Victory", 0.318, 0.571, 0.612, 0.794)
    proud = beat("Victory", 0.596, 0.94)
    settle = beat("Yield", 0.031, 0.721)
    tired = beat("Yield", 0.304, 0.944)
    shift = V(
        (
            0.049 * pace
            + 0.016 * breath
            - 0.041 * brace
            - 0.134 * lift
            + 0.025 * stamp
            + 0.026 * rock
            + 0.052 * recoil
            + 0.073 * inspect
            - 0.039 * settle,
            0.043 * brace
            + 0.014 * lift
            - 0.217 * stamp
            - 0.17 * rock
            + 0.078 * recoil
            - 0.029 * inspect
            + 0.035 * proud
            - 0.056 * settle,
            0.01 * breath
            - 0.024 * pace**2
            - 0.038 * adjust
            - 0.073 * brace
            + 0.026 * lift
            - 0.189 * stamp
            - 0.089 * rock
            - 0.051 * recoil
            - 0.064 * catch
            - 0.041 * inspect
            + 0.014 * proud
            - 0.164 * settle,
        )
    )
    twist = (
        0.136 * pace
        - 0.084 * adjust
        + 0.123 * glance
        + 0.212 * brace
        - 0.29 * lift
        - 0.501 * stamp
        + 0.152 * rock
        + 0.299 * recoil
        - 0.174 * catch
        + 0.246 * inspect
        - 0.24 * smile
        + 0.158 * proud
        - 0.123 * settle
    )
    lean = (
        0.036 * pace**2
        + 0.093 * adjust
        + 0.126 * brace
        - 0.213 * lift
        + 0.32 * stamp
        - 0.049 * rock
        - 0.279 * recoil
        + 0.201 * catch
        + 0.167 * inspect
        - 0.133 * smile
        - 0.059 * proud
        + 0.16 * settle
        + 0.169 * tired
    )
    spine = (
        Q(Z, twist)
        @ Q(X, lean)
        @ Q(
            Y,
            -0.064 * pace
            + 0.098 * adjust
            - 0.106 * brace
            - 0.173 * lift
            + 0.154 * stamp
            - 0.112 * rock
            + 0.087 * recoil
            - 0.112 * catch
            + 0.123 * inspect
            - 0.107 * smile
            - 0.061 * settle,
        )
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.613 * twist
            - 0.135 * adjust
            + 0.421 * glance
            + 0.137 * brace
            - 0.146 * lift
            + 0.083 * stamp
            - 0.108 * rock
            - 0.183 * recoil
            + 0.234 * inspect
            - 0.367 * smile
            + 0.057 * proud
            - 0.237 * tired,
        )
        @ Q(
            X,
            0.039 * breath
            + 0.116 * adjust
            - 0.03 * glance
            + 0.061 * brace
            + 0.261 * lift
            - 0.129 * stamp
            + 0.138 * rock
            - 0.152 * recoil
            + 0.149 * catch
            + 0.238 * inspect
            - 0.129 * smile
            - 0.077 * proud
            + 0.226 * tired,
        )
        @ Q(Y, -0.091 * glance + 0.113 * lift - 0.173 * inspect + 0.135 * smile),
    )
    key(
        "Fringe",
        Q(
            X,
            0.18 * pace
            + 0.081 * breath
            - 0.219 * adjust
            + 0.217 * glance
            - 0.172 * brace
            + 0.311 * lift
            - 0.312 * stamp
            + 0.174 * rock
            + 0.231 * recoil
            - 0.244 * catch
            + 0.244 * smile
            - 0.236 * tired,
        ),
    )
    # The full frame moves as a unit. Left and right elbow flares pull
    # the straps taut before the impact; the wool ball and shears lag.
    key(
        "Implement",
        Q(
            X,
            0.04 * breath
            + 0.139 * abs(pace)
            + 0.121 * adjust
            + 0.128 * brace
            - 0.061 * lift
            + 0.166 * stamp
            + 0.089 * rock
            + 0.103 * catch
            + 0.138 * inspect
            + 0.143 * tired,
        )
        @ Q(Z, -0.221 * twist),
    )
    key(
        "Yarn",
        Q(
            X,
            0.226 * pace
            - 0.093 * breath
            + 0.164 * adjust
            - 0.211 * lift
            + 0.261 * stamp
            - 0.147 * rock
            + 0.262 * recoil
            - 0.145 * inspect
            + 0.196 * proud
            + 0.237 * tired,
        )
        @ Q(Y, 0.64 * twist),
    )
    key(
        "Shears",
        Q(
            X,
            -0.132 * pace
            + 0.061 * breath
            + 0.215 * brace
            - 0.291 * lift
            + 0.349 * stamp
            - 0.179 * rock
            + 0.191 * catch
            + 0.146 * smile
            + 0.229 * tired,
        )
        @ Q(Y, 0.397 * twist),
    )
    for side in (-1, 1):
        s = "." + str(side)
        start, knee, ankle = legs[s]
        yellow = side > 0
        step = beat("Attack", 0.221, 0.552, 0.693, 0.968) if yellow else 0
        returned = beat("Attack", 0.669, 0.79, 0.827, 0.972) if yellow else 0
        rise = lift if yellow else 0
        boot = ankle + V(
            (
                -0.149 * step,
                -0.638 * step + 0.179 * side * cos(p) * walk,
                0.082 * max(0, side * pace) ** 2 + 0.346 * rise + 0.108 * returned,
            )
        )
        upper, lower, ext = solve(start, knee, ankle, boot - shift - start)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted() @ Q(X, -0.311 * rise + 0.171 * returned))
        sweep = (
            -0.326 * side * walk * cos(p)
            - 0.519 * rise
            - 0.416 * step
            + 0.077 * rock
            - 0.123 * catch
            - 0.131 * inspect
            - 0.153 * settle
        )
        key(
            "Skirt" + s,
            Q(X, sweep)
            @ Q(
                Y,
                -side
                * (
                    0.027 * breath
                    + 0.074 * pace**2
                    + 0.082 * brace
                    + 0.143 * rise
                    + 0.123 * stamp
                    + 0.091 * catch
                    + 0.132 * settle
                ),
            ),
        )
        key(
            "Tie" + s,
            Q(
                X,
                0.172 * pace
                - 0.146 * adjust
                - 0.189 * brace
                - 0.277 * step
                + 0.192 * rock
                + 0.179 * recoil
                - 0.114 * catch
                - 0.224 * settle,
            )
            @ Q(Y, -side * (0.081 * breath + 0.178 * stamp + 0.144 * smile)),
        )
        a, e, w, c = arms[side]
        flare = (
            0.084 * breath
            + 0.16 * pace
            + 0.263 * side * adjust
            + 0.362 * brace
            + 0.12 * lift
            + 0.249 * stamp
            - 0.183 * rock
            + 0.316 * recoil
            + 0.236 * inspect
            - 0.112 * smile
            - 0.186 * settle
        )
        pull = Q((w - a).normalized(), side * flare)
        key("Arm" + s, pull)
        key("Forearm" + s)
        key("Hand" + s, pull.inverted())
        key("Strap" + s)
        for idx, finger in enumerate(("Thumb", "Index", "Middle", "Ring", "Little")):
            key(
                finger + s,
                Q(
                    Z,
                    side
                    * (
                        0.089 * adjust
                        + 0.174 * brace
                        + 0.052 * stamp
                        + 0.104 * catch
                        + 0.052 * inspect
                        - 0.144 * tired
                    )
                    * (1 - 0.069 * idx),
                ),
            )
    # Start the wake under the outsole on the first frame of contact.
    u = (t * 64 - 35) / 15 if name == "Attack" else 0
    if not 0 < u < 1:
        u = 0
    key("Wake", Q(), V((0.025, -0.829, 0.011)) - hip - shift)
    ring = rig.pose.bones["Wake"]
    ring.scale = (
        V((0.421 + 2.036 * u, 0.421 + 2.036 * u, 0.996 - u)) if u else V((0.0001,) * 3)
    )
    ring.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
