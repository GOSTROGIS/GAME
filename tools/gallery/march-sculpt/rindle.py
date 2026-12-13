"""Cor Rindle, glass sweeper. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/cor_rindle"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Cor Rindle" and len(body.data.vertices) == 16542
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj != body:
        bpy.data.objects.remove(obj, do_unlink=True)


def ease(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)


hip = V((0.018, 0.008, 1.008))
face = V((-0.021, -0.034, 1.764))
# The rake and shaft are one rigid piece. The beam stays level, the
# angled socket fixes a slight leftward rake to the handle. The drivers
# use the same coordinate system as the tine geometry below.
pitch = 0.184
bevel = 0.39
shaft = Q(Y, bevel) @ Z
mount = Q(X, -pitch)


def rake_height(theta):
    return 0.117 * cos(theta) + 0.083 * sin(theta) + 0.0065


bar = V((-0.423, -0.486, rake_height(pitch)))
spans = {-1: 0.965, 1: 1.704}
grips = {k: bar + mount @ shaft * d for k, d in spans.items()}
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
joint("Spine", hip, V((0, 0.001, 1.505)), "Root")
joint("Head", face - Z * 0.083, face + Z * 0.082, "Spine")
legs = {}
for side in (-1, 1):
    s = "." + str(side)
    ankle = V((side * 0.161, -side * 0.111, 0.125))
    start = hip + X * 0.096 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.121
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)
arms = {}


for side in (-1, 1):
    s = "." + str(side)
    a = V((-0.021 + 0.209 * side, 0.018 - 0.034 * side, 1.471 + 0.038 * side))
    c = grips[side]
    if side < 0:
        e = V((-0.359, -0.096, 1.156))
        w = c + V((-0.071, 0.046, 0.043))
    else:
        e = V((0.38, -0.173, 1.284))
        w = c + V((0.081, 0.044, -0.051))
    arms[side] = a, e, w, c
    joint("Arm" + s, a, e, "Spine")
    joint("Forearm" + s, e, w, "Arm" + s)
    joint("Hand" + s, w, c, "Forearm" + s)
    joint(
        "Flap" + s, hip + X * 0.156 * side, hip + X * 0.169 * side - Z * 0.218, "Root"
    )
joint("Implement", grips[1], bar, "Hand.1")
knot_pos = V((0.179, -0.093, 1.181))
joint("Saffron", knot_pos, knot_pos - Z * 0.309, "Root")
joint("Tassels", knot_pos - Z * 0.302, knot_pos - Z * 0.559, "Saffron")
for i in range(13):
    joint("Glass." + str(i), hip, hip + Z * 0.076, "Root")
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(514)
front = paint("Cinderward", folder / "march-concepts/cor_rindle.webp")
back = paint("Soot", folder / "march-back-paintings/cor_rindle-rear.webp")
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
flesh = material("Windburn", (0.159, 0.071, 0.041))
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
    d = (v - mid) * 2.423
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x *= 0.968
    z *= 1.203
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
        mesh.vertices[i].co.y -= 0.00631
    eye_sculpt(mesh, **options)
    for i in corners:
        mesh.vertices[i].co.y += 0.00631


b.eyes = windward
with tempfile.TemporaryDirectory() as tmp:
    coords = Path(tmp) / "corrindle.json"
    coords.write_text(json.dumps(fitted))
    loc, right, forward, up, points, skin = fit_face(
        folder,
        "cor_rindle",
        rig,
        b,
        front,
        face,
        0.196,
        -0.156,
        1,
        False,
        0.5,
        0.00386,
        landmarks=coords,
    )
for name, rgb, rough in [
    ("Warm sclera", (0.193, 0.122, 0.075), 0.72),
    ("Hazel", (0.021, 0.011, 0.006), 0.47),
    ("Lid rose", (0.207, 0.097, 0.071), 0.804),
    ("Shadowed sienna", (0.106, 0.051, 0.029), 0.879),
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

# Jet black curls, the salt in the chin stubble and the long creases
# at the corners of the mouth are legible even from the shoulders up.
curls = [
    material("Wet curl", rgb)
    for rgb in [
        (0.012, 0.008, 0.006),
        (0.021, 0.014, 0.011),
        (0.039, 0.025, 0.019),
        (0.068, 0.049, 0.041),
        (0.111, 0.091, 0.082),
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

    tube(brow, lambda t: 0.0005 + 0.0047 * sin(2.92 * t), curls[0], 22)
for ids, mat in [
    ([61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291], skin),
    ([61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291], rose),
]:

    def lip(t):
        i = min(9, max(0, int(10 * t)))
        return points[ids[i]].lerp(points[ids[i + 1]], 10 * t - i)

    tube(lip, lambda t: 0.0015 * sin(t * pi), mat, 28)
# The portrait is a profile. Roll the open temples back onto the
# head before laying in the fine sideburns under the ear.
for side, seq in [
    (-1, [54, 21, 162, 127, 234, 93, 132, 58]),
    (1, [284, 251, 389, 356, 454, 323, 361, 288]),
]:

    def temple(t, v):
        p = points[seq[round(7 * t)]]
        return p.lerp(
            loc(side * (0.064 - 0.023 * t), -0.026, 0.055 - 0.104 * t), v
        ) + right * side * 0.008 * sin(v * pi)

    cloth(
        temple,
        7,
        9,
        front,
        lambda t, v: (0.501 + 0.004 * sin(t * 11) - 0.012 * v, 0.939 - 0.024 * t),
    )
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
    for i in range(17):
        z = rng.uniform(-0.037, -0.006)
        y = rng.uniform(0.016, 0.032)
        tube(
            lambda t: loc(
                side * (0.076 + 0.004 * cos(13 * t + i)),
                y + 0.014 * (1 - t),
                0.067 * (1 - t) + z * t,
            ),
            lambda t: 0.003 * (1 - 0.87 * t),
            curls[i % 4],
            16,
        )

# Fine, short hairs along the jaw shades where the trim beard grows out.
jaw = [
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
jaw_obj = bpy.data.objects["Mandible return"]
jaw_obj.data.materials.clear()
jaw_obj.data.materials.append(front)
uv(
    jaw_obj,
    lambda i: (
        0.5 + 0.009 * sin(pi * (i % 23) / 22),
        0.906 - 0.007 * sin(pi * (i % 23) / 22) - 0.006 * (i // 23) / 9,
    ),
)
for i in range(152):
    k = rng.randrange(2, 20)
    p = points[jaw[k]].lerp(points[jaw[k + 1]], rng.random())
    side = -1 if k < 11 else 1
    tube(
        lambda t: p + side * right * 0.002 + up * (0.006 - 0.012 * t) + forward * 0.002,
        lambda t: 0.00086 * (1 - 0.78 * t),
        rng.choice(curls),
        4,
    )
for i in range(116):
    a = tau * i / 116
    phi = rng.uniform(0, tau)
    swing = rng.uniform(-0.68, 0.54)
    length = rng.uniform(-0.18, 0.18)

    def curl(t):
        ang = a + swing * t + 0.223 * sin(10 * t + phi)
        h = 0.169 + t * (1.953 - 0.977 * cos(a) + length)
        r = (0.092 + 0.024 * cos(16 * t + phi)) * sin(h)
        return loc(
            (r + 0.009 * t) * sin(ang),
            -0.018 + (r + 0.014) * cos(ang) - 0.041 * t**2,
            0.019 + 0.118 * cos(h) + 0.011 * sin(16 * t + phi),
        )

    tube(curl, lambda t: 0.0005 + 0.0047 * sin(pi * t), rng.choice(curls[:3]), 23)
    for k in (-1, 1):
        tube(
            lambda t: curl(t) + 0.007 * (up * cos(14 * t) + right * k * sin(14 * t)),
            lambda t: 0.0009 * sin(pi * t),
            rng.choice(curls),
            31,
        )
for side in (-1, 1):
    for i in range(5):
        phase = rng.uniform(0, tau)

        def lock(t):
            return loc(
                side * (0.026 + 0.049 * t + 0.011 * sin(9 * t + phase)),
                0.065 + 0.025 * sin(t * pi) + 0.009 * cos(11 * t + phase),
                0.091 - 0.042 * t + 0.013 * sin(7 * t + phase),
            )

        tube(lock, lambda t: 0.0037 * (1 - 0.961 * t), curls[i % 4], 23)
    for j in range(52):
        z = rng.uniform(-0.006, 0.002)
        row = [
            points[k]
            for k in (
                [164, 37, 39, 40, 185, 61]
                if side < 0
                else [164, 267, 269, 270, 409, 291]
            )
        ]
        u = rng.uniform(0, 4.99)
        p = row[int(u)].lerp(row[int(u) + 1], u % 1) + forward * 0.0028 + up * 0.005
        tube(
            lambda t: p + up * (z - 0.004 * t) + right * (0.006 * t * side),
            lambda t: 0.001 * (1 - 0.81 * t),
            curls[j % 4],
            6,
        )
    for j in range(42):
        k = rng.choice([152, 148, 176, 149, 150, 136, 172, 58])
        p = points[k if side < 0 else mirror[k]].copy()
        p += (
            up * rng.uniform(-0.001, 0.009)
            + forward * 0.002
            + right * rng.uniform(-0.004, 0.004)
        )
        tube(
            lambda t: p + up * (-0.007 * t) + right * (0.004 * t * side),
            lambda t: 0.0013 * (1 - 0.87 * t),
            curls[j % 5],
            6,
        )


def px(x, y):
    return x / 520, 1 - y / 520


# A storm of thin, almost wiry furnace curls opens above the brow.
for i in range(32):
    side = (-1, 1)[i % 2]
    a = rng.uniform(0.036, 0.079)
    phi = rng.uniform(0, tau)

    def flyaway(t):
        return loc(
            side * (a + 0.037 * t + 0.016 * sin(10 * t + phi)),
            0.016 + 0.041 * cos(phi) + 0.021 * sin(11 * t),
            0.082 + 0.036 * sin(t * pi) - 0.127 * t * t + 0.016 * sin(14 * t + phi),
        )

    tube(flyaway, lambda t: 0.0017 * (1 - 0.831 * t), curls[i % 3], 29)
b.bone = "Spine"


def throat(t, v):
    a = t * tau
    ridge = 0.004 * exp(-(((abs(sin(a)) - 0.229 - 0.456 * v) / 0.176) ** 2))
    r = 0.051 + 0.044 * (1 - v) ** 3 + 0.012 * v**4 + ridge
    return V(
        (-0.021 * v + r * sin(a), -0.031 * v - (r + 0.008) * cos(a), 1.453 + 0.268 * v)
    )


cloth(throat, 47, 17, front, lambda t, v: px(268 + 7 * sin(t * tau), 87 - 27 * v))
for side in (-1, 1):
    tube(
        lambda t: throat(side * (0.082 + 0.049 * t), 0.15 + 0.61 * t),
        lambda t: 0.0033 * sin(t * pi),
        skin,
        15,
    )
# Fit the arch, heel and five toes separately. The thickened callus is
# visible along the ball, outer heel and tips where he bears his weight.
sole = material("Sooty callus", (0.107, 0.044, 0.021))
nail = material("Toenail", (0.221, 0.121, 0.073))
for side in (-1, 1):
    s = "." + str(side)
    a, k, h = legs[s]
    base = h - Z * 0.125
    b.bone = "Foot" + s
    turnout = Q(Z, 0.263 * side)

    def foot(x, y, z):
        return base + turnout @ V((x, y, z))

    # Model extensor ridges in the arch surface. Keep the tendons embedded
    # through the changing section from ankle to metatarsals.
    def instep(t, v):
        a = -t * tau
        rows = [
            (0.069, 0.001, 0.038, 0.039, 0),
            (0.061, 0.029, 0.009, 0.091, 0),
            (0.047, 0.039, 0.001, 0.124, 0),
            (0.018, 0.045, 0, 0.139, 0),
            (-0.027, 0.046, 0.003, 0.128, 0),
            (-0.061, 0.043, 0.007, 0.094, 0.003),
            (-0.092, 0.044, 0.006, 0.077, 0.005),
            (-0.133, 0.061, 0, 0.061, 0.003),
            (-0.155, 0.064, 0.001, 0.051, 0.002),
            (-0.169, 0.059, 0.003, 0.044, 0),
            (-0.181, 0.045, 0.006, 0.036, -0.006),
            (-0.187, 0.007, 0.013, 0.023, -0.014),
        ]
        k = min(int(v * 11), 10)
        y, w, lo, hi, off = (
            p + (q - p) * (v * 11 - k) for p, q in zip(rows[k], rows[k + 1])
        )
        arch = 0.017 * exp(-(((y + 0.077) / 0.04) ** 2)) * max(0, -side * sin(a))
        x = w * sin(a) + side * off
        tendons = sum(
            exp(-(((side * x - r * (0.43 - 2.6 * y)) / 0.0044) ** 2))
            for r in (-0.043, -0.011, 0.014, 0.036, 0.054)
        )
        relief = 0.0043 * tendons * max(0, cos(a)) * exp(-(((y + 0.091) / 0.068) ** 2))
        return foot(x, y, lo + (hi - lo) * (0.5 + 0.5 * cos(a)) + arch + relief)

    cloth(
        instep,
        76,
        33,
        front,
        lambda t, v: px((254 if side < 0 else 325) - 5 * sin(t * tau), 430 + 12 * v),
    )
    for y, w, l in [(0.023, 0.033, 0.031), (-0.139, 0.052, 0.029)]:
        b.grid(
            "Ground pad",
            lambda u, v: foot(
                w * cos(u * tau) * sin(pi * v),
                y - l * sin(u * tau) * sin(pi * v),
                0.006 + 0.006 * cos(pi * v),
            ),
            24,
            10,
            sole,
        )
    # Stagger lengths and angles. The first joint bends up, the pad flattens
    # at ground contact and the nail follows the curvature of the distal toe.
    for i, (x, r, length) in enumerate(
        [
            (-0.049, 0.0168, 0.089),
            (-0.013, 0.0127, 0.087),
            (0.016, 0.0115, 0.077),
            (0.042, 0.0103, 0.062),
            (0.065, 0.0089, 0.045),
        ]
    ):

        def toe(u, v):
            q = -u * tau
            spread = x * (0.713 + 0.287 * ease(v * 1.42)) + 0.0025 * sin(
                pi * v + i
            ) * sin(pi * v)
            lift = (0.007 + 0.0009 * i) * sin(pi * v) ** 2
            breadth = (
                0.92
                + 0.24 * (1 - v) ** 3
                + 0.093 * exp(-(((v - 0.41) / 0.12) ** 2))
                - 0.122 * exp(-(((v - 0.59) / 0.098) ** 2))
                + 0.07 * exp(-(((v - 0.79) / 0.14) ** 2))
            )
            radius = r * breadth * sqrt(max(0, 1 - max(0, (v - 0.78) / 0.22) ** 2))
            height = 0.0006 + 0.97 * r + 0.003 * (1 - v) + lift
            return foot(
                side * spread + radius * sin(q),
                -0.149 - length * v,
                height + 0.886 * radius * cos(q),
            )

        b.grid("Toe", toe, 20, 24, flesh)

        def plate(u, v):
            k = u * 2 - 1
            return toe(
                0.118 * k, 0.658 + 0.047 * k * k + (0.217 - 0.084 * k * k) * v
            ) + Z * (0.0007 + 0.0005 * (1 - k * k))

        b.grid("Cut nail", plate, 13, 7, nail)
        tube(lambda t: plate(t, 0.98), 0.00058, pink, 12)
        for j in range(2):
            tube(
                lambda t: toe(
                    0.214 * (t - 0.5), 0.422 + 0.044 * j - 0.057 * (t - 0.5) ** 2
                ),
                lambda t: 0.00067 * sin(pi * t),
                sole,
                11,
            )
        b.grid(
            "Toe pad",
            lambda u, v: toe(0.5 + 0.33 * (u - 0.5), 0.61 + 0.283 * v) - Z * 0.00064,
            10,
            8,
            sole,
        )
    for sign in (-1, 1):
        sphere(
            foot(0.037 * sign, 0.004, 0.107 + sign * side * 0.008),
            (0.011, 0.022, 0.022),
            flesh,
            13,
        )
    b.bone = "Shin" + s

    def calf(t, v):
        angle = t * tau
        r = (
            0.041
            + 0.015 * v
            + 0.013 * exp(-(((v - 0.652) / 0.249) ** 2))
            + 0.003 * cos(angle * 4 + v * 3)
        )
        return h.lerp(k, -0.085 + 1.176 * v) + V(
            (r * sin(angle), -(r + 0.006) * cos(angle), 0)
        )

    cloth(
        calf,
        36,
        26,
        front,
        lambda t, v: px((254 if side < 0 else 325) + 4 * sin(t * tau), 430 - 59 * v),
    )
    for u in (0.126, 0.636):
        tube(
            lambda t: calf(u + 0.035 * t, 0.09 + 0.819 * t),
            lambda t: 0.0028 * sin(t * pi),
            skin,
            14,
        )
    # Ragged knee-length trousers; the near patch is darned all around
    # with contrasting cord sunk into its perimeter.
    b.bone = "Thigh" + s

    def breeches(t, v):
        angle = t * tau
        r = (
            0.086
            + 0.021 * v
            + 0.011 * sin(7 * angle + v * 4)
            + 0.008 * sin(11 * angle - 7 * v)
            + 0.013 * sin(pi * v)
        )
        p = k.lerp(a, -0.301 + 1.534 * v)
        tear = (
            0.032 * sin(2 * angle + side * 0.93)
            + 0.013 * cos(5 * angle + side)
            + 0.011 * sin(11 * angle)
            + 0.008 * cos(19 * angle + side)
            + 0.004 * sin(31 * angle)
            + 0.038 * exp(-((sin((angle - side * 0.24) * 0.5) / 0.192) ** 2))
        )
        return p + V(
            (
                r * sin(angle),
                -(r + 0.013) * cos(angle),
                tear * (1 - v) ** 6 + 0.014 * sin(4 * angle + v * 5),
            )
        )

    cloth(
        breeches,
        104,
        37,
        back,
        lambda t, v: px(
            (312 - 15 * v if side < 0 else 227 + 9 * v) + 13 * sin(t * tau),
            361 - 143 * v,
        ),
    )
    b.grid(
        "Trouser lining",
        lambda t, v: breeches(t, 0).lerp(k - Z * 0.111, v),
        104,
        4,
        night,
    )

    # Fold back a scalloped facing, broken by small missing runs of weft.
    def facing(u, v):
        a = u * tau
        width = 0.019 + 0.009 * cos(9 * a) + 0.008 * sin(7 * a + side)
        return breeches(u, v * width) + V((sin(a), -cos(a), 0)) * (
            0.002 + 0.003 * sin(v * pi)
        )

    cloth(
        facing,
        104,
        6,
        back,
        lambda u, v: px((312 if side < 0 else 227) + 13 * sin(u * tau), 352 + 4 * v),
    )
    for j in range(25):
        if j % 6 == 1:
            continue
        tube(lambda t: facing((j + t * 0.84) / 25, 0.81), 0.0011, knot, 8)
        for kthread in range(3):
            u = (j + 0.21 * kthread) / 25
            phi = tau * u
            wind = V((sin(phi), -cos(phi), 0))
            tube(
                lambda t: facing(u, 0)
                + wind * (0.01 * sin(3.7 * t) + 0.004 * sin(t * 9 + j))
                - Z * t * (0.011 + 0.014 * sin(5 * phi) ** 2 + 0.009 * kthread),
                lambda t: 0.00131 * (1 - 0.86 * t),
                knot if kthread else hemp,
                10,
            )
    for j in range(32):
        u = rng.random()
        l = rng.uniform(0.009, 0.054)
        tube(
            lambda t: breeches(u, 0)
            + V((0.005 * sin(8 * t), 0.004 * cos(t * 7), -l * t)),
            lambda t: 0.0027 * (1 - 0.89 * t),
            knot if j % 4 else hemp,
            7,
        )
    if side < 0:

        def patch(t, v):
            return breeches(0.201 * (t - 0.53), 0.162 + 0.181 * v) - Y * 0.013

        cloth(patch, 19, 13, front, lambda t, v: px(239 + 13 * t, 327 - 21 * v))
        for i in range(9):
            for u in (0, 1):
                tube(
                    lambda t: patch(u - 0.081 * t, (i + 0.365 * t) / 9), 0.0024, hemp, 4
                )
                tube(
                    lambda t: patch((i + 0.365 * t) / 9, u - 0.081 * t), 0.0024, hemp, 4
                )
    b.bone = "Flap" + s

    def flap(t, v):
        u = side * (t * pi - 0.166 + 0.418 * v)
        r = 0.174 + 0.032 * v + 0.012 * sin(9 * u + v * 3)
        return hip + V(
            (
                r * sin(u),
                -r * cos(u),
                0.119 - 0.178 * v - 0.059 * v * sin(u * 3) + 0.013 * sin(15 * u),
            )
        )

    cloth(flap, 36, 12, back, lambda t, v: px(263 + 37 * t, 166 + 65 * v))
b.bone = "Spine"


def shirt(t, v):
    a = t * tau
    z, w, d, y = [
        (0.979, 0.173, 0.148, 0),
        (1.102, 0.154, 0.123, 0.014),
        (1.168, 0.135, 0.133, 0.019),
        (1.234, 0.163, 0.149, 0.02),
        (1.302, 0.168, 0.159, 0.018),
        (1.379, 0.18, 0.15, 0.013),
        (1.471, 0.209, 0.146, 0.004),
        (1.542, 0.202, 0.119, 0.002),
        (1.574, 0.125, 0.083, -0.012),
        (1.599, 0.076, 0.067, -0.018),
    ][round(9 * v)]
    fold = (
        0.007 * sin(a * 8 + 7 * v)
        + 0.009 * cos(a * 14 + v * 6)
        + 0.007 * cos(31 * v + 2 * sin(4 * a))
    )
    open_neck = exp(-((sin(a) / 0.436) ** 2)) * max(0, cos(a)) * ease((v - 0.53) / 0.23)
    return V(
        (
            0.017 - 0.035 * v + (w + fold) * sin(a),
            y - (d + fold) * cos(a) + open_neck * 0.016,
            z + 0.013 * sin(4 * a + v * 8) - 0.073 * open_neck,
        )
    )


for i in range(2):
    cloth(
        lambda t, v: shirt(0.5 * t - 0.25 + 0.5 * i, v),
        41,
        9,
        back,
        lambda t, v: px(265 + 29 * sin((t - 0.5) * pi), 166 - 84 * v),
    )
b.grid("Shirt hem", lambda t, v: shirt(t, 0).lerp(hip, v), 39, 4, knot)
b.grid("Shirt lining", lambda t, v: shirt(t, 1).lerp(throat(t, 0.53), v), 39, 3, knot)


def bib(t, v):
    return V(
        (
            -0.017 + (0.016 + 0.119 * v) * (t - 0.5),
            -0.154 + 0.068 * v * v - 0.011 * sin(pi * t),
            1.387 + 0.189 * v,
        )
    )


# Close the neckline by turning the linen back onto the exposed throat
# at the clavicle instead of terminating the panel in a flat edge.
def opening(t, v):
    u = min(1, v * 1.23)
    target = throat((t - 0.5) * 0.41, 0.609 + 0.046 * abs(2 * t - 1))
    return bib(t, u).lerp(target, max(0, (v - 0.813) / 0.187))


cloth(opening, 26, 29, front, lambda t, v: px(259 + 13 * t, 115 - 32 * v))
for side in (-1, 1):

    def lapel(t, v):
        p = bib(0.5 + 0.5 * side, v)
        return p + V(
            (
                side * 0.042 * t,
                -0.022 * t + 0.046 * v * v * t,
                0.012 * t + 0.011 * t * cos(7 * v),
            )
        )

    cloth(lapel, 8, 18, front, lambda t, v: px(275 + 4 * t, 113 - 19 * v))
    tube(lambda t: lapel(0.957, t), 0.0041, knot, 21)
    for i in range(3):
        sphere(lapel(0.697, 0.154 * i), (0.005, 0.005, 0.005), iron, 10)
# The burn on the back is small but the split and irregular blanket
# stitching break the even weave in the reverse portrait.
linen_collar = material("Smoke linen", (0.144, 0.092, 0.057))
for j in range(2):

    def collar(t):
        a = t * tau
        return V(
            (
                -0.015 + 0.081 * sin(a),
                -0.018 - 0.083 * cos(a),
                1.569 - 0.044 * cos(a) + 0.016 * j + 0.008 * sin(4 * a + j),
            )
        )

    tube(collar, 0.012, linen_collar if j else knot, 41)
    tube(lambda t: collar(t) + Z * 0.013, 0.0037, hemp, 36)
for i in range(9):
    u = 0.414 + 0.013 * sin(0.7 * i)
    p = shirt(u, (5 + i // 3) / 9)
    tube(lambda t: p + V((0.022 * t, 0.014, 0.021 * t - 0.008)), 0.0026, hemp, 5)
saffron = material("Saffron", (0.39, 0.139, 0.014))
marigold = material("Marigold", (0.531, 0.227, 0.052))
b.bone = "Root"


def sash(t, v):
    a = t * tau
    r = 0.18 + 0.008 * cos(11 * a + v * 7) + 0.011 * sin(14 * v + 2 * cos(a * 3))
    return V(
        (
            0.017 + r * sin(a),
            0.014 - (r - 0.016) * cos(a),
            1.085 + 0.139 * v + 0.021 * sin(2 * a + v * 3),
        )
    )


cloth(sash, 66, 21, back, lambda t, v: px(255 + 26 * sin(t * tau), 194 - 22 * v))
for i in range(6):
    tube(lambda t: sash(t, 0.013 + 0.171 * i), 0.0054, saffron if i % 3 else wood, 57)
sphere(knot_pos, (0.043, 0.052, 0.05), saffron, 17)
b.bone = "Saffron"
for side in (-1, 1):

    def tail(t, v):
        return knot_pos + V(
            (
                0.067 * v
                + 0.069 * (t - 0.5)
                + side * 0.036 * v
                + 0.017 * sin(t * 14 + 4 * v),
                -0.046 * v + 0.095 * (t - 0.5) + 0.018 * cos(t * 11 + v * 7),
                -0.459 * v - 0.089 * side * v + 0.032 * t + 0.024 * v * cos(7 * t),
            )
        )

    cloth(tail, 29, 31, front, lambda t, v: px(322 + 15 * t + 6 * v, 196 + 68 * v))
    for u in (0.09, 0.947):
        tube(lambda t: tail(u, t), 0.003, marigold if side > 0 else wood, 26)
    for i in range(31):
        length = rng.uniform(0.038, 0.118)
        tube(
            lambda t: tail(i / 31, 1)
            + V((0.006 * sin(t * 7 + i), 0.005 * cos(t * 5), -length * t)),
            lambda t: 0.0026 * (1 - 0.81 * t),
            saffron if i % 3 else marigold,
            9,
        )
hands = json.loads((source / "hand-landmarks.json").read_text())
linen = material("Salt-stained roll", (0.207, 0.139, 0.093))
for side in (-1, 1):
    s = "." + str(side)
    shoulder, elbow, wrist, contact = arms[side]
    b.bone = "Spine"
    cloth(
        lambda t, v: shoulder.lerp(V((-0.017, 0, 1.507)), 0.256)
        + V(
            (
                0.109 * sin(pi * v) * sin(t * tau),
                0.086 * sin(pi * v) * cos(t * tau),
                0.092 * cos(pi * v),
            )
        ),
        33,
        16,
        back,
        lambda t, v: px(248 + 12 * sin(t * tau), 107 + 22 * v),
    )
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
        lambda t, v: (0.482 + 0.027 * sin(t * tau), 0.812 - 0.058 * v),
    )
    b.bone = "Arm" + s
    axis = (elbow - shoulder).normalized()
    cross = axis.cross(X).normalized()
    lateral = cross.cross(axis)

    def puff(t, v):
        angle = tau * t
        radius = (
            0.072
            - 0.006 * v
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
        lambda t, v: px(215 - 25 * v + 8 * sin(t * tau), 106 + 32 * v),
    )
    cloth(
        lambda t, v: puff(t, 0).lerp(shoulder - axis * 0.075, v)
        - axis * (0.009 * sin(v * pi)),
        44,
        14,
        back,
        lambda t, v: px(213 + 8 * sin(t * tau), 91 + 11 * v),
    )
    for v in (0.827, 0.884, 0.931, 0.987):
        tube(
            lambda t: puff(t, v),
            0.014 if v > 0.9 else 0.009,
            knot if v < 0.92 else linen,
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
        lambda t, v: px(219 + 12 * v + 3 * sin(t * tau), 194 + 25 * v),
    )
    for i in range(5):
        tube(
            lambda t: arm(i * 0.153 + 0.04 * sin(5 * t + i), 0.126 + 0.832 * t),
            lambda t: 0.0015 * sin(t * pi),
            skin,
            13,
        )
    tube(lambda t: arm(t, 0.91), 0.0034, knot, 27)
    b.bone = "Hand" + s
    lm = hands[str(side)]
    sphere(wrist, (0.035, 0.03, 0.037), flesh, 14)
    palm = wrist.lerp(contact, 0.516) + V((side * 0.011, 0.006, 0))
    sphere(palm, (0.049, 0.035, 0.051), flesh, 16)
    along = mount @ shaft
    outer = along.cross(Y).normalized() * (-side)
    palmface = along.cross(outer) * side
    for j in range(4):
        row = lm[5 + 4 * j : 9 + 4 * j]
        span = sum((V(row[k + 1]) - V(row[k])).length for k in range(3))

        def finger(t):
            a = -0.888 + min(4.914, 3.601 + 17 * span) * t
            return (
                contact
                + outer * 0.036 * cos(a)
                + palmface * 0.037 * sin(a)
                + along * (side * (0.033 - 0.021 * j) + 0.009 * sin(t * 4))
            )

        tube(finger, lambda t: 0.012 - 0.003 * t, flesh, 17)
        tube(lambda t: finger(0).lerp(palm, t), 0.011, skin, 8)
        sphere(finger(1), (0.008, 0.008, 0.008), flesh, 9)
    tube(
        lambda t: wrist.lerp(contact, t)
        + along * (side * 0.046 * t)
        + palmface * 0.034 * t,
        0.013,
        flesh,
        13,
    )
    tube(
        lambda t: wrist.lerp(palm, t) + outer * 0.029 + along * (0.023 * sin(pi * t)),
        0.009,
        flesh,
        9,
    )
    tube(lambda t: wrist.lerp(palm, t), 0.032, flesh, 12)
b.bone = "Implement"
cross = mount @ X
along = mount @ shaft
handle = along.cross(Y).normalized()
perp = along.cross(handle)


def haft(t, v):
    u = t * tau
    r = 0.022 + 0.002 * cos(6 * u + v * 7) + 0.004 * sin(pi * v)
    return bar + along * (1.765 * v) + r * (handle * cos(u) + perp * sin(u))


cloth(
    haft,
    23,
    34,
    front,
    lambda t, v: px(200 + 1.5 * sin(t * tau) + 27 * v, 320 - 68 * v),
)
sphere(bar + along * 1.765, (0.027, 0.026, 0.026), knot, 15)
for i in range(7):
    tube(lambda t: haft(i / 7, t), 0.0012, knot if i % 3 else wood, 29)
for z in (0.083, 0.159, 0.184, 0.874, 1.035, 1.592, 1.613, 1.754):
    loop(
        bar + along * z,
        handle * 0.025,
        perp * 0.025,
        0.0043,
        brass if z in (0.159, 1.613) else iron,
        19,
    )
tube(lambda t: bar + along * 0.151 * t, 0.038, iron, 16)
tube(lambda t: bar + cross * (t - 0.5) * 0.528, 0.022, iron, 19)
for side in (-1, 1):
    tube(
        lambda t: (bar + cross * 0.119 * side).lerp(bar + along * 0.125, t),
        0.01,
        iron,
        9,
    )
    sphere(bar + cross * 0.264 * side, (0.02, 0.02, 0.02), iron, 12)
for i in range(8):
    p = bar + cross * (i - 3.5) * 0.073

    def tine(t):
        return p + mount @ V(
            (0.002 * sin(pi * t * i), 0.083 * t + 0.018 * sin(t * pi), -0.117 * t * t)
        )

    tube(tine, lambda t: 0.013 - 0.007 * t, iron, 19)
    sphere(tine(1), (0.006, 0.006, 0.006), iron, 10)
    sphere(p - mount @ Y * 0.017, (0.007, 0.007, 0.007), brass, 8)
# Opaque facets keep their turquoise glints in the courtyard's mobile
# renderer. The glass slivers are separate bones for staggered travel.
glass = material("Furnace blue", (0.032, 0.253, 0.34))
glass.roughness = 0.149
glass.metallic = 0.35
glint = material("Broken edge", (0.296, 0.682, 0.719))
glint.roughness = 0.178
for i in range(13):
    b.bone = "Glass." + str(i)
    width = 0.013 + 0.005 * (i % 3)
    length = 0.017 + 0.009 * (i % 4)

    def facet(t, v):
        u = round(t * 4) * pi * 0.5
        return hip + V(
            (
                width * sin(u) * sin(v * pi),
                length * cos(u) * sin(v * pi),
                0.007 * cos(v * pi) + 0.009 * sin(u) * sin(v * pi),
            )
        )

    b.grid("Facet", facet, 4, 2, glass)
    tube(lambda t: facet(0.25, 0.5).lerp(facet(0.5, 0.5), t), 0.0018, glint, 4)
finish(body, rig, None)
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
    if name.startswith("Thigh"):
        s = name[5:]
        a, k, h = legs[s]
        low = ease((k.z + 0.097 - z) / 0.229)
        high = ease((z - 0.872) / 0.174)
        bind(v, {"Shin" + s: low, "Thigh" + s: 1 - low - high, "Root": high})
    elif name == "Spine" and z < 1.261:
        bend = ease((z - 1.107) / 0.144)
        bind(v, {"Root": 1 - bend, "Spine": bend})
    elif name == "Saffron":
        drag = ease((0.936 - z) / 0.131)
        bind(v, {"Saffron": 1 - drag, "Tassels": drag})
counts = dict(Idle=104, Move=38, Attack=68, Hit=19, Victory=78, Yield=54)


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
    search = beat("Idle", 0.033, 0.286, 0.394, 0.691)
    hear = beat("Idle", 0.324, 0.618, 0.748, 0.968)
    listen = beat("Attack", 0.014, 0.162, 0.246, 0.411)
    wind = beat("Attack", 0.146, 0.327, 0.354, 0.547)
    scrape = beat("Attack", 0.32, 0.498, 0.559, 0.71)
    finish_sweep = beat("Attack", 0.52, 0.682, 0.723, 0.894)
    reset = beat("Attack", 0.669, 0.799, 0.854, 0.981)
    flinch = beat("Hit", 0.012, 0.172, 0.232, 0.661)
    catch = beat("Hit", 0.19, 0.425, 0.473, 0.979)
    tap = beat("Victory", 0.093, 0.186, 0.212, 0.312)
    again = beat("Victory", 0.304, 0.411, 0.439, 0.533)
    test = beat("Victory", 0.041, 0.174, 0.47, 0.706)
    smile = beat("Victory", 0.506, 0.892)
    weary = beat("Yield", 0.023, 0.657)
    lean = beat("Yield", 0.299, 0.941)
    shift = V(
        (
            0.047 * pace
            + 0.014 * breath
            - 0.035 * listen
            - 0.093 * wind
            + 0.094 * scrape
            + 0.101 * finish_sweep
            - 0.057 * flinch
            + 0.061 * catch
            + 0.024 * test
            + 0.046 * weary,
            0.019 * search
            - 0.049 * listen
            - 0.091 * wind
            - 0.259 * scrape
            - 0.134 * finish_sweep
            - 0.071 * reset
            + 0.085 * flinch
            - 0.058 * catch
            - 0.032 * test
            - 0.131 * weary,
            0.009 * breath
            - 0.018 * pace**2
            - 0.036 * search
            - 0.049 * listen
            - 0.069 * wind
            - 0.095 * scrape
            - 0.062 * finish_sweep
            - 0.046 * flinch
            - 0.041 * catch
            - 0.021 * test
            + 0.013 * smile
            - 0.194 * weary,
        )
    )
    yaw = (
        0.114 * pace
        - 0.083 * search
        + 0.196 * hear
        - 0.224 * listen
        - 0.357 * wind
        + 0.387 * scrape
        + 0.476 * finish_sweep
        - 0.206 * reset
        - 0.28 * flinch
        + 0.155 * catch
        + 0.199 * test
        - 0.156 * smile
        + 0.113 * weary
    )
    bend = (
        0.028 * pace**2
        + 0.092 * search
        + 0.114 * listen
        + 0.066 * wind
        + 0.302 * scrape
        + 0.165 * finish_sweep
        - 0.187 * flinch
        + 0.238 * catch
        + 0.106 * test
        - 0.057 * smile
        + 0.124 * weary
        + 0.224 * lean
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, bend)
        @ Q(
            Y,
            0.036 * pace
            - 0.122 * wind
            + 0.049 * scrape
            + 0.115 * finish_sweep
            - 0.147 * flinch
            + 0.087 * catch
            + 0.039 * weary,
        )
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.593 * yaw
            - 0.221 * search
            + 0.436 * hear
            - 0.239 * listen
            - 0.156 * wind
            + 0.096 * scrape
            + 0.102 * finish_sweep
            + 0.203 * flinch
            - 0.427 * test
            + 0.173 * smile
            - 0.194 * lean,
        )
        @ Q(
            X,
            0.037 * breath
            + 0.181 * search
            - 0.143 * hear
            + 0.247 * listen
            + 0.134 * wind
            - 0.131 * scrape
            - 0.044 * finish_sweep
            - 0.182 * flinch
            + 0.144 * catch
            + 0.176 * test
            - 0.104 * smile
            + 0.173 * lean,
        )
        @ Q(
            Y, 0.171 * hear - 0.133 * wind + 0.114 * reset - 0.171 * test - 0.081 * lean
        ),
    )
    key(
        "Saffron",
        Q(
            X,
            0.225 * pace
            + 0.081 * breath
            - 0.209 * listen
            + 0.193 * wind
            - 0.182 * scrape
            - 0.214 * finish_sweep
            + 0.26 * flinch
            - 0.176 * catch
            + 0.165 * test
            - 0.351 * weary,
        )
        @ Q(
            Y,
            -0.18 * abs(pace)
            - 0.213 * wind
            - 0.167 * scrape
            - 0.17 * finish_sweep
            - 0.213 * flinch
            - 0.196 * lean,
        ),
    )
    key(
        "Tassels",
        Q(
            X,
            -0.176 * pace
            + 0.102 * wind
            + 0.436 * scrape
            - 0.481 * finish_sweep
            + 0.218 * reset
            - 0.342 * flinch
            + 0.166 * catch
            + 0.24 * test
            + 0.172 * weary,
        )
        @ Q(Y, -0.171 * scrape + 0.16 * finish_sweep - 0.166 * lean),
    )
    for side in (-1, 1):
        s = "." + str(side)
        a, k, h = legs[s]
        step = beat("Attack", 0.201, 0.471, 0.714, 0.957) if side < 0 else 0
        foot = (
            h
            + Y * (0.167 * side * cos(p) * walk - 0.248 * step)
            + Z * (0.066 * max(0, side * pace) ** 2 + 0.339 * step * (1 - step))
        )
        upper, lower, ext = solve(a, k, h, foot - a - shift)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted())
        key(
            "Flap" + s,
            Q(
                X,
                0.141 * side * pace
                - 0.17 * step
                + 0.123 * wind
                - 0.17 * scrape
                - 0.214 * flinch
                - 0.169 * weary,
            )
            @ Q(
                Y,
                -side
                * (
                    0.113 * abs(pace)
                    + 0.134 * scrape
                    + 0.134 * finish_sweep
                    + 0.179 * weary
                ),
            ),
        )
    # Control keys are the beam centre in the ground plane, pitch,
    # azimuth and free height. On the rake stroke the teeth run along
    # the floor. For the return he lifts them clear of the lead foot.
    u = (
        bar.x
        + 0.051 * pace
        - 0.063 * search
        - 0.142 * flinch
        - 0.061 * catch
        + 0.112 * test
        + 0.117 * weary
    )
    v = (
        bar.y
        + 0.042 * pace
        - 0.109 * search
        + 0.024 * flinch
        - 0.278 * catch
        - 0.246 * test
        - 0.701 * weary
    )
    theta = (
        pitch
        - 0.063 * pace
        + 0.056 * search
        + 0.097 * flinch
        + 0.092 * catch
        + 0.118 * test
        + 0.036 * smile
        + 0.285 * weary
    )
    swivel = (
        0.04 * breath
        + 0.126 * pace
        - 0.062 * search
        - 0.167 * flinch
        - 0.086 * catch
        + 0.143 * test
        + 0.055 * weary
    )
    lift = 0.079 * walk + 0.129 * flinch + 0.144 * tap + 0.121 * again + 0.082 * smile
    if name == "Attack":
        stops = [
            (0, -0.423, -0.486, 0.184, 0, 0),
            (12, -0.558, -0.663, 0.231, -0.11, 0),
            (23, -0.616, -0.878, 0.251, -0.034, 0.148),
            (29, -0.481, -1.268, 0.411, 0.002, 0.045),
            (36, -0.015, -1.446, 0.478, 0.216, 0),
            (43, 0.427, -1.23, 0.386, 0.65, 0.03),
            (49, 0.507, -0.937, 0.205, 1.172, 0.136),
            (56, 0.045, -0.793, 0.144, 0.457, 0.154),
            (63, -0.368, -0.623, 0.189, 0.108, 0.087),
            (68, -0.423, -0.486, 0.184, 0, 0),
        ]
        f = t * 68
        j = next(i for i in range(1, len(stops)) if stops[i][0] >= f)
        left, first, last, right = [
            stops[max(0, min(len(stops) - 1, i))] for i in [j - 2, j - 1, j, j + 1]
        ]
        dt = last[0] - first[0]
        q = (f - first[0]) / dt

        def hermite(k):
            m0 = (last[k] - left[k]) * dt / (last[0] - left[0]) if j > 1 else 0
            m1 = (
                (right[k] - first[k]) * dt / (right[0] - first[0])
                if j < len(stops) - 1
                else 0
            )
            return (
                first[k] * (1 - ease(q))
                + last[k] * ease(q)
                + q * (1 - q) * ((1 - q) * m0 - q * m1)
            )

        u, v, theta, swivel = [hermite(k) for k in range(1, 5)]
        lift = first[5] * (1 - ease(q)) + last[5] * ease(q)
    frame = Q(Z, swivel) @ Q(X, -theta)
    orientation = frame @ mount.inverted()
    beam = V((u, v, rake_height(theta) + lift))
    for side in (-1, 1):
        s = "." + str(side)
        a, e, w, c = arms[side]
        shoulder = hip + shift + spine @ (a - hip)
        target = beam + orientation @ (w - bar)
        upper, lower, ext = solve(a, e, w, target - shoulder)
        key("Arm" + s, spine.inverted() @ upper, spine.inverted() @ ext)
        key("Forearm" + s, upper.inverted() @ lower)
        key("Hand" + s, lower.inverted() @ orientation)
    key("Implement")
    # The first sliver rings on its own. Smaller ones fan away from
    # the staggered contacts along the beam and settle with one bounce.
    for i in range(13):
        label = "Glass." + str(i)
        age = t * 68 - (33.884 + 0.319 * i)
        alive = beat(
            "Attack",
            0.127 + 0.009 * i,
            0.243 + 0.011 * i,
            0.714 + 0.006 * i,
            0.821 + 0.009 * i,
        )
        elapsed = min(1, max(0, age / (8 + i % 5)))
        bounce = min(1, max(0, (age - 8 - i % 5) / 4))
        if alive == 0:
            elapsed = bounce = 0
        x = -0.163 + i * 0.029
        z = (
            0.023
            + (0.516 + 0.137 * sin(i * 4)) * elapsed * (1 - elapsed)
            + 0.184 * bounce * (1 - bounce)
        )
        pos = V(
            (
                x + (0.241 + 0.116 * sin(i * 7)) * (elapsed + 0.31 * bounce),
                -1.458 + 0.061 * sin(3 * i) - (0.133 + 0.113 * cos(4 * i)) * elapsed,
                z,
            )
        )
        key(
            label,
            Q(Z, i * 0.873 + elapsed * 3.463) @ Q(X, elapsed * tau + bounce * pi),
            pos - shift - hip,
        )
        piece = rig.pose.bones[label]
        piece.scale = V((1, 1, 1)) * max(0.0001, alive)
        piece.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
