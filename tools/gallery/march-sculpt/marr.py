"""Las Marr, footbridge tester. Run on the restored factionless studio blend."""

import bpy, sys, random, json, tempfile
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
source = folder / "march-source-final/las_marr"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert rig.name == "Las Marr" and len(body.data.vertices) == 35397
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj != body:
        bpy.data.objects.remove(obj, do_unlink=True)


def ease(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)


hip = V((0, 0.008, 0.939))
face = V((0.048, -0.274, 1.591))
grip = V((0.358, -0.419, 0.958))
cane = V((0.264, -0.283, -0.922)).normalized()
heel = grip + cane * 0.994
lamp = V((-0.207, -0.174, 1.041))
roll = V((-0.171, 0.129, 1.477))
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
joint("Spine", hip, V((0, -0.142, 1.421)), "Root")
joint("Head", face - Z * 0.083, face + Z * 0.082, "Spine")
legs = {}
for side in (-1, 1):
    s = "." + str(side)
    ankle = V((side * 0.139, -side * 0.148, 0.125))
    start = hip + X * 0.108 * side
    knee = start.lerp(ankle, 0.54) - Y * 0.15
    legs[s] = (start, knee, ankle)
    joint("Thigh" + s, start, knee, "Root")
    joint("Shin" + s, knee, ankle, "Thigh" + s)
    joint("Foot" + s, ankle, ankle - Y * 0.156 - Z * 0.064, "Shin" + s)
arms = {}


for side in (-1, 1):
    s = "." + str(side)
    shoulder = V((0.211 * side, -0.132 + 0.034 * side, 1.397 - 0.017 * side))
    if side < 0:
        elbow = V((-0.363, -0.244, 1.132))
        wrist = V((-0.206, -0.363, 1.331))
        contact = V((-0.147, -0.321, 1.364))
    else:
        elbow = V((0.336, -0.179, 1.149))
        wrist = grip + V((-0.023, 0.064, 0.052))
        contact = grip
    arms[side] = shoulder, elbow, wrist, contact
    joint("Arm" + s, shoulder, elbow, "Spine")
    joint("Forearm" + s, elbow, wrist, "Arm" + s)
    joint("Hand" + s, wrist, contact, "Forearm" + s)
    joint(
        "Tails" + s, hip + side * 0.17 * X, hip + side * 0.221 * X - 0.348 * Z, "Root"
    )
joint("Implement", grip, heel, "Hand.1")
joint("Bridle", arms[-1][3], arms[-1][3] - Z * 0.114, "Hand.-1")
joint("Lamp", lamp, lamp - Z * 0.219, "Root")
joint("Pack", roll, roll - Z * 0.342, "Spine")
joint("Flask", V((-0.055, 0.231, 1.266)), V((-0.055, 0.231, 1.036)), "Pack")
for i in range(3):
    joint("Peal." + str(i), hip, hip + Z * 0.1, "Root")
for old in list(bones):
    if old.name.startswith("Rear drape."):
        bones.remove(old)
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = random.Random(717)
front = paint("Dunmire", folder / "march-concepts/las_marr.webp")
back = paint("Mist", folder / "march-back-paintings/las_marr-rear.webp")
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
    b.tube("Cord", fn, r if callable(r) else lambda t: r, mat, n)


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


# Correct the stooped head and near-profile view in landmark
# space first. Preserve the natural eye cant and irregular cheek shapes.
lm = json.loads((source / "face-landmarks.json").read_text())[:468]
ps = [V((u, 0.9 * d, -v)) for u, v, d in lm]
mid = (ps[33] + ps[263]) * 0.5
xaxis = (ps[263] - ps[33]).normalized()
out = (ps[152] - ps[10]).cross(xaxis).normalized()
vertical = out.cross(xaxis)
fitted = []
for v in ps:
    d = (v - mid) * 3.078
    x, y, z = (u.dot(d) for u in (xaxis, out, vertical))
    x *= 0.968
    z *= 1.021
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
        mesh.vertices[i].co.y -= 0.00374
    eye_sculpt(mesh, **options)
    for i in corners:
        mesh.vertices[i].co.y += 0.00374


b.eyes = windward
with tempfile.TemporaryDirectory() as tmp:
    coords = Path(tmp) / "lasmarr.json"
    coords.write_text(json.dumps(fitted))
    loc, right, forward, up, points, skin = fit_face(
        folder,
        "las_marr",
        rig,
        b,
        front,
        face,
        0.156,
        0.096,
        1,
        False,
        0.533,
        0.00334,
        landmarks=coords,
    )
for name, rgb, rough in [
    ("Warm sclera", (0.357, 0.287, 0.244), 0.72),
    ("Hazel", (0.058, 0.031, 0.014), 0.47),
    ("Lid rose", (0.207, 0.097, 0.071), 0.804),
    ("Shadowed sienna", (0.148, 0.082, 0.064), 0.879),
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


# Ash-white flecks in the beard, a long nose, and a flat cap that
# shades his eyes as he checks each board at the waterline.
curls = [
    material("Grey whiskers", rgb)
    for rgb in [
        (0.041, 0.022, 0.012),
        (0.081, 0.054, 0.036),
        (0.133, 0.112, 0.093),
        (0.246, 0.214, 0.186),
        (0.351, 0.319, 0.281),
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
            loc(side * (0.069 - 0.013 * t), -0.029, 0.054 - 0.108 * t), v
        ) + right * side * 0.008 * sin(v * pi)

    b.grid("Weathered temples", temple, 7, 9, skin)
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
        0.549 + 0.007 * sin(pi * (i % 23) / 22),
        0.861 - 0.007 * sin(pi * (i % 23) / 22) - 0.006 * (i // 23) / 9,
    ),
)

# Bring the grey undercoat back to the jaw at the ears.
for j in range(1, 21):
    for i in range(12):
        p = points[jaw[j]].lerp(points[jaw[j + 1]], rng.random())
        q = p.lerp(
            loc(0.056 * sin((j - 11) * 0.144), -0.012, -0.092), rng.uniform(0.05, 0.86)
        )
        tube(
            lambda t: q + up * (0.006 - 0.029 * t) + forward * 0.005 * sin(i + t * 4),
            lambda t: 0.0037 * (1 - t * t),
            rng.choice(curls[:4]),
            7,
        )
for i in range(241):
    j = rng.randrange(2, 20)
    side = -1 if j < 11 else 1
    p = points[jaw[j]].lerp(points[jaw[j + 1]], rng.random()) + up * rng.uniform(
        -0.001, 0.017
    )
    length = rng.uniform(0.01, 0.021) + 0.029 * exp(-(((j - 11) / 3) ** 2))

    def bristle(t):
        return (
            p
            + forward * (0.007 + 0.008 * sin(t * pi))
            + 0.003 * right * (side + cos(7 * t + i))
            - length * up * t
        )

    tube(bristle, lambda t: 0.0019 * (1 - 0.947 * t), rng.choice(curls), 9)
for side in (-1, 1):
    for i in range(49):
        p = points[0] + forward * 0.003 + up * (0.006 + rng.uniform(-0.004, 0.004))
        tube(
            lambda t: p
            + right * side * (0.028 * t + 0.003 * cos(8 * t + i))
            + forward * (0.008 * sin(pi * t) - 0.009 * t)
            - up * 0.014 * t,
            lambda t: 0.0017 * (1 - 0.93 * t),
            rng.choice(curls),
            9,
        )
for i in range(131):
    a = tau * i / 131
    length = rng.uniform(0.082, 0.15)

    def lock(t):
        u = a + 0.195 * sin(6 * t + i) + 0.24 * t
        radius = 0.077 + 0.013 * cos(t * 9 + i)
        return loc(
            radius * sin(u),
            -0.028 + (radius + 0.018) * cos(u),
            0.076 - t * (length - 0.061 * cos(a)) + 0.01 * sin(8 * t + i),
        )

    tube(lock, lambda t: 0.0041 * (1 - t * t), rng.choice(curls[:4]), 16)


def uvpx(x, y):
    return x / 520, 1 - y / 520


def cap(t, v):
    a = t * tau
    w, d, z = [
        (0.088, 0.106, 0.036),
        (0.093, 0.114, 0.044),
        (0.096, 0.112, 0.076),
        (0.127, 0.129, 0.082),
        (0.131, 0.137, 0.105),
        (0.116, 0.123, 0.127),
        (0.079, 0.079, 0.141),
        (0.002, 0.005, 0.142),
    ][round(7 * v)]
    r = 0.006 * cos(8 * a + 4 * v)
    return loc(
        (w + r) * sin(a) - 0.026 * v,
        -0.023 + (d + r) * cos(a) - 0.023 * v,
        z + (0.016 * cos(a) + 0.006 * sin(4 * a + v * 11)) * (1 - v**5),
    )


cloth(cap, 51, 7, front, lambda t, v: uvpx(269 + 22 * sin(t * tau), 40 - 22 * v))
for v in (0, 2 / 7, 3 / 7):
    tube(lambda t: cap(t, v), 0.0046, knot if v == 2 / 7 else night, 46)
for i in range(7):
    for v in range(3, 7):
        tube(
            lambda t: cap(i / 7, v / 7).lerp(cap(i / 7, (v + 1) / 7), t),
            0.0029,
            knot,
            6,
        )
    for j in range(8):
        tube(
            lambda t: cap((i * 8 + j + 0.24 * t) / 56, 1 / 7) + up * (0.008 * t),
            0.0014,
            hemp,
            4,
        )
b.bone = "Spine"


def throat(t, v):
    a = t * tau
    r = 0.063 + 0.039 * (1 - v) ** 3
    return V(
        (0.048 * v + r * sin(a), -0.149 - 0.126 * v - r * cos(a), 1.366 + 0.232 * v)
    )


cloth(throat, 39, 19, front, lambda t, v: uvpx(249 + 4 * sin(t * tau), 85 - 18 * v))
for side in (-1, 1):
    suffix = "." + str(side)
    base = legs[suffix][2] - Z * 0.125
    b.bone = "Foot" + suffix

    def boot(t, v):
        z, w, l, off = [
            (0.0, 0.068, 0.143, -0.067),
            (0.025, 0.072, 0.149, -0.067),
            (0.061, 0.074, 0.151, -0.067),
            (0.089, 0.07, 0.133, -0.052),
            (0.124, 0.059, 0.089, -0.021),
            (0.158, 0.057, 0.07, 0),
            (0.208, 0.061, 0.069, 0),
        ][round(v * 6)]
        return base + V(
            (
                w * sin(t * tau) + 0.11 * side * (l * cos(t * tau) - off),
                off - l * cos(t * tau),
                z,
            )
        )

    cloth(
        boot,
        37,
        6,
        front,
        lambda t, v: uvpx(
            (161 if side < 0 else 223) + 12 * sin(t * tau),
            (438 if side < 0 else 462) - 41 * v,
        ),
    )
    b.grid("Heel", lambda t, v: boot(t, 0).lerp(base, v), 37, 3, night)
    tube(lambda t: boot(t, 1 / 6), 0.004, iron, 36)
    b.bone = "Shin" + suffix
    start, knee, ankle = legs[suffix]

    def calf(t, v):
        a = t * tau
        p = ankle.lerp(knee, -0.053 + 1.126 * v)
        r = 0.058 + 0.021 * v + 0.004 * cos(a * 6 + v * 4)
        return p + V((r * sin(a), -r * cos(a), 0))

    cloth(
        calf,
        37,
        21,
        back,
        lambda t, v: uvpx((306 if side < 0 else 224) + 11 * sin(t * tau), 469 - 45 * v),
    )
    for i in range(2):
        tube(
            lambda t: calf(t * 2, 0.069 + 0.223 * t + 0.047 * cos(t * tau) + i * 0.071),
            0.005,
            knot if i else hemp,
            52,
        )

    def shins(t, v):
        a = t * tau
        r = (
            0.084
            + 0.009 * sin(7 * a - 3 * v)
            + 0.009 * sin(a * 4 + v * 8)
            + 0.011 * cos(24 * v + 2 * sin(a)) * (v**3)
        )
        p = ankle.lerp(knee, 0.311 + 0.756 * v)
        edge = 0.012 * cos(a * 4) + 0.012 * sin(11 * a) + 0.009 * sin(17 * a)
        return p + V(
            (r * sin(a), -r * cos(a), edge * (1 - v) ** 5 + 0.01 * sin(3 * a + v * 6))
        )

    cloth(
        shins,
        48,
        27,
        back,
        lambda t, v: uvpx(
            (307 + 3 * v if side < 0 else 219 + 4 * v) + 15 * sin(t * tau), 407 - 51 * v
        ),
    )
    b.grid("Lining", lambda t, v: shins(t, 0).lerp(calf(t, 0.294), v), 48, 3, knot)
    for i in range(23):
        t0 = rng.random()
        d = rng.uniform(0.011, 0.046)
        tube(
            lambda t: shins(t0, 0)
            + V((0.004 * cos(t * 8), 0.003 * sin(t * 6), -d * t)),
            lambda t: 0.0028 * (1 - t),
            hemp if i % 4 == 0 else knot,
            7,
        )
    b.bone = "Thigh" + suffix

    def thigh(t, v):
        a = t * tau
        p = knee.lerp(start, -0.054 + 1.14 * v)
        r = (
            0.084
            + 0.017 * v
            + 0.007 * sin(7 * a + 3 * v)
            + 0.011 * sin(31 * v + 3 * cos(a)) * (1 - v)
            + 0.013 * sin(v * pi)
        )
        return p + V((r * sin(a), -r * cos(a), 0.012 * sin(4 * a + v * 7)))

    cloth(
        thigh,
        41,
        33,
        back,
        lambda t, v: uvpx(
            (295 if side < 0 else 235) + 16 * sin(t * tau), 341 - 115 * v
        ),
    )
    # Curved staves of split bark, staggered ends and loose chips over
    # both knees. The pad sits on the shin and flexes beneath the coat.
    b.bone = "Shin" + suffix

    def pad(a, v):
        r = 0.123 + 0.009 * sin(21 * a) + 0.009 * sin(8 * v + a * 6)
        return knee + V(
            (r * sin(a), -r * cos(a), -0.138 + 0.241 * v + 0.009 * sin(11 * a))
        )

    b.grid(
        "Bark backing", lambda t, v: pad((t - 0.5) * 2.99, v) + Y * 0.014, 34, 15, knot
    )
    for i in range(11):
        a = (i - 5) * 0.251
        h = rng.uniform(0.921, 1.029)

        def stave(t, v):
            return pad(a + (t - 0.5) * 0.243, h * v + 0.043 * cos(4 * t + i))

        cloth(stave, 7, 13, front, lambda t, v: uvpx(223 + 3 * i + 4 * t, 317 - 35 * v))
        for k in (0, 0.32):
            tube(
                lambda t: stave(k + 0.053 * cos(t * 7), t),
                0.0024,
                night if k == 0 else hemp,
                15,
            )
        for v in (0.192, 0.811):
            sphere(stave(0.5, v), (0.006, 0.007, 0.006), brass, 8)
    for v in (0.194, 0.79):
        tube(lambda t: pad((t - 0.5) * 2.851, v) - Y * 0.008, 0.007, knot, 42)
        tube(lambda t: pad((t - 0.5) * 2.851, v + 0.021) - Y * 0.009, 0.0038, hemp, 42)
    b.bone = "Tails" + suffix
    for layer in range(2):

        def tail(t, v):
            a = (t - 0.552) * 3.11 + 0.326
            r = 0.166 + 0.079 * v + 0.012 * sin(11 * a + v * 4) + 0.021 * layer
            edge = 0.043 * sin(8 * a) + 0.014 * cos(19 * a)
            return hip + V(
                (
                    side * r * cos(a),
                    r * sin(a) + 0.113 * v,
                    0.09
                    - (0.358 - 0.132 * layer) * v
                    + edge * v**6
                    - 0.09 * v * sin(a),
                )
            )

        cloth(
            tail,
            44,
            22,
            back,
            lambda t, v: uvpx((275 if side < 0 else 232) + 26 * t, 191 + 71 * v),
        )
        for i in range(23):
            a = rng.random()
            tube(
                lambda t: tail(a, 1) - Z * 0.032 * t + X * 0.008 * cos(5 * t + i),
                lambda t: 0.0032 * (1 - t),
                knot if i % 4 else hemp,
                7,
            )
b.bone = "Spine"


def tunic(t, v):
    a = t * tau
    z, w, d, y = [
        (0.879, 0.192, 0.139, 0.018),
        (0.984, 0.161, 0.132, 0.009),
        (1.028, 0.169, 0.133, -0.009),
        (1.117, 0.166, 0.142, -0.028),
        (1.191, 0.179, 0.147, -0.051),
        (1.271, 0.197, 0.157, -0.081),
        (1.352, 0.213, 0.153, -0.124),
        (1.425, 0.197, 0.121, -0.153),
        (1.463, 0.151, 0.107, -0.174),
        (1.51, 0.074, 0.071, -0.196),
    ][round(v * 9)]
    fold = 0.009 * sin(a * 15 + 5 * v) + 0.006 * cos(a * 6 - v * 7)
    return V(
        ((w + fold) * sin(a), y - (d + fold) * cos(a), z + 0.012 * sin(3 * a + 6 * v))
    )


cloth(
    tunic,
    63,
    9,
    back,
    lambda t, v: uvpx(268 + 23 * sin(t * tau) - 7 * v, 266 - 163 * v),
)
b.grid("Hem", lambda t, v: tunic(t, 0).lerp(hip, v), 54, 4, knot)
for side in (-1, 1):

    def lapel(t, v):
        a = side * (0.074 * t + 0.11 * v - 0.045)
        return tunic(a, (2 + round(v * 6)) / 9) + V((0.006 * side, -0.017, 0))

    cloth(lapel, 9, 6, front, lambda t, v: uvpx(217 + 17 * t, 148 - 23 * v))
    for i in range(6):
        tube(
            lambda t: lapel(0.12, i / 6).lerp(lapel(0.12, (i + 1) / 6), t),
            0.005,
            knot,
            7,
        )
# The marsh traveller wears a long woollen wrap. The material is
# heavier and the knot is tucked well behind the strap on his left.
moss = material("Lichen", (0.116, 0.099, 0.051))
for j in range(5):

    def scarf(t):
        a = t * tau
        return V(
            (
                0.018 + 0.122 * sin(a),
                -0.194 - 0.127 * cos(a),
                1.412 - 0.059 * cos(a) + 0.022 * sin(2 * a + j * 0.83) + 0.019 * j,
            )
        )

    tube(scarf, 0.022, moss if j % 2 else knot, 51)
    tube(lambda t: scarf(t) + 0.018 * Z, 0.003, hemp, 47)
b.bone = "Root"


def belt(t, v):
    a = t * tau
    return V(
        (
            0.187 * sin(a),
            -0.009 - 0.167 * cos(a),
            0.972 + 0.073 * v + 0.027 * sin(a - 0.27),
        )
    )


b.grid("Belt", belt, 58, 5, knot)
for v in (0.046, 0.961):
    tube(lambda t: belt(t, v), 0.0047, wood, 51)
for i in range(17):
    tube(lambda t: belt(i / 17, t), 0.011, iron, 5)
for side in (-1, 1):
    tube(lambda t: V((0.052 * side, -0.181, 0.966 + 0.074 * t)), 0.006, brass, 7)
    tube(
        lambda t: V((0.104 * (t - 0.5), -0.181, 1.003 + 0.037 * side)), 0.006, brass, 7
    )
for i in range(6):
    loop(
        V((-0.193 - 0.01 * i, -0.031, 0.918)),
        X * 0.033 + Y * 0.046,
        Z * 0.111,
        0.005,
        hemp if i % 3 == 0 else wood,
    )
# Rear split pack, spare bedroll and the stopper of his little flask.
b.bone = "Pack"


def bag(t, v):
    a = t * tau
    r = 0.072 + 0.136 * max(0, sin(pi * v)) ** 0.42 + 0.009 * cos(11 * a + v)
    return V(
        (
            r * sin(a),
            0.152 - 0.134 * v - 0.64 * r * cos(a),
            1.065 + 0.378 * v + 0.024 * cos(a * 3 + v),
        )
    )


cloth(bag, 41, 29, back, lambda t, v: uvpx(303 + 14 * sin(t * tau), 182 - 70 * v))
for v in (0.25, 0.683):
    tube(lambda t: bag(t, v), 0.007, knot, 36)
for side in (-1, 1):
    tube(lambda t: bag(0.484 + side * 0.06, t), 0.008, hemp, 31)


def bolt(t, v):
    r = 0.086 + 0.004 * sin(t * tau * 7 + v * 3)
    return roll + V(
        (0.43 * v, r * sin(t * tau) + 0.051 - 0.03 * v, r * cos(t * tau) - 0.15 * v)
    )


cloth(
    bolt, 36, 23, back, lambda t, v: uvpx(339 + 21 * v + 9 * sin(t * tau), 107 + 51 * v)
)
for v in (0, 1):
    p = roll + V((0.43 * v, 0.051 - 0.03 * v, -0.15 * v))
    b.grid("Roll end", lambda t, u: bolt(t, v).lerp(p, u), 37, 7, knot)
    tube(lambda t: bolt(3 * t, v).lerp(p, t) + X * (v - 0.5) * 0.006, 0.006, wood, 68)
for v in (0.116, 0.145, 0.825, 0.862):
    tube(lambda t: bolt(t, v), 0.009, hemp if v < 0.14 else knot, 37)
# The shoulder strap runs behind the knuckles of the closed hand and
# follows the pack as the other hand sounds each board.
b.bone = "Spine"
strap = [
    V((-0.143, -0.166, 1.024)),
    V((-0.124, -0.232, 1.216)),
    arms[-1][3],
    V((-0.16, -0.253, 1.424)),
    V((-0.154, -0.122, 1.513)),
    V((-0.17, 0.013, 1.501)),
    roll,
]
for a, c in zip(strap, strap[1:]):
    for side in (-1, 1):
        tube(lambda t: a.lerp(c, t) + side * X * 0.014, 0.017, knot, 9)
        tube(lambda t: a.lerp(c, t) + side * X * 0.019 - Y * 0.016, 0.003, hemp, 8)
b.bone = "Pack"
for side in (-1, 1):
    tube(
        lambda t: bag(0.43, 0.47).lerp(V((-0.055, 0.231, 1.266)), t) + X * side * 0.008,
        0.007,
        wood,
        13,
    )
b.bone = "Flask"
flask = V((-0.055, 0.211, 1.266))
for side in (-1, 1):
    tube(
        lambda t: flask + V((side * 0.009, -0.103 + 0.149 * t, 0.056 * (1 - t))),
        0.005,
        knot,
        12,
    )


def bottle(t, v):
    a = t * tau
    r = 0.014 + 0.059 * max(0, sin(pi * v)) ** 0.58 * (1 - v * 0.846)
    return flask + V((r * sin(a), 0.048 + r * cos(a), -0.186 + 0.189 * v))


cloth(bottle, 26, 23, back, lambda t, v: uvpx(293 + 9 * sin(t * tau), 199 - 26 * v))
for i in range(8):
    for side in (-1, 1):
        tube(lambda t: bottle(i / 8 + side * 0.236 * t, t), 0.0024, hemp, 25)
loop(flask + Y * 0.038, X * 0.021, Y * 0.016 + Z * 0.043, 0.006, brass)
# A candle under four arched brass stays.
b.bone = "Lamp"
loop(lamp - Z * 0.049, Y * 0.033 + X * 0.021, Z * 0.064, 0.005, brass)
amber = material("Lantern pane", (0.78, 0.361, 0.048))
amber.use_nodes = True
light = amber.node_tree.nodes.get("Principled BSDF")
light.inputs["Emission Color"].default_value = (1, 0.307, 0.032, 1)
light.inputs["Emission Strength"].default_value = 2.1
p = lamp - Z * 0.173
sphere(p, (0.041, 0.041, 0.062), amber, 16)
for side in (-1, 1):
    sphere(p + Z * side * 0.066, (0.058, 0.058, 0.018), iron, 16)
    loop(p + Z * side * 0.055, X * 0.048, Y * 0.048, 0.006, brass, 19)
for i in range(6):
    a = tau * i / 6
    tube(
        lambda t: p + V((0.046 * sin(a), 0.046 * cos(a), 0.123 * (t - 0.5))),
        0.004,
        iron,
        7,
    )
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
        lambda t, v: (0.461 + 0.016 * sin(t * tau), 0.786 - 0.067 * v),
    )
    b.bone = "Arm" + s
    axis = (elbow - shoulder).normalized()
    cross = axis.cross(X).normalized()
    lateral = cross.cross(axis)

    def puff(t, v):
        angle = tau * t
        radius = (
            0.079
            - 0.015 * v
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
        lambda t, v: uvpx(228 - 19 * v + 11 * sin(t * tau), 83 + 123 * v),
    )
    cloth(
        lambda t, v: puff(t, 0).lerp(shoulder - axis * 0.075, v)
        - axis * (0.009 * sin(v * pi)),
        44,
        14,
        back,
        lambda t, v: uvpx(214 + 11 * sin(t * tau), 91 + 11 * v),
    )
    for v in (0.69, 0.8, 0.911, 0.987):
        tube(
            lambda t: puff(t, v),
            0.011 if v > 0.9 else 0.005,
            knot if v < 0.93 else linen,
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
        lambda t, v: uvpx(290 + 15 * v + 4 * sin(t * tau), 179 + 23 * v),
    )
    for i in range(5):
        tube(
            lambda t: arm(i * 0.153 + 0.04 * sin(5 * t + i), 0.126 + 0.832 * t),
            lambda t: 0.0015 * sin(t * pi),
            skin,
            13,
        )
    tube(lambda t: arm(t, 0.916), 0.0076, knot, 27)
    b.bone = "Hand" + s
    for v in (0.733, 0.791, 0.844, 0.872):
        tube(lambda t: arm(t, v), 0.009, knot if v < 0.86 else iron, 29)
    sphere(wrist, (0.037, 0.036, 0.032), skin, 14)
    sphere(wrist.lerp(contact, 0.475), (0.042, 0.042, 0.047), flesh, 19)
    # One hand folds around the strap and the other over the shaft.
    axis = -cane if side > 0 else Z
    forward = axis.cross(X)
    outward = forward.cross(axis) * side
    for i in range(4):
        p = contact + axis * (0.031 - 0.021 * i)

        def finger(t):
            a = 4.317 * t - 0.969
            return (
                p
                + 0.037 * outward * cos(a)
                - 0.032 * forward * sin(a)
                + 0.009 * axis * sin(t * 4)
            )

        tube(finger, lambda t: 0.012 - 0.003 * t, flesh, 16)
        sphere(finger(1), (0.009, 0.01, 0.01), pink, 10)
    tube(
        lambda t: wrist.lerp(contact, t)
        + axis * 0.03 * sin(t * pi)
        - forward * 0.038 * t,
        0.014,
        skin,
        13,
    )
b.bone = "Bridle"
tube(lambda t: arms[-1][3] + Z * (0.131 * t - 0.065), 0.024, knot, 11)
b.bone = "Implement"
across = cane.cross(X).normalized()
across2 = across.cross(cane)
tube(lambda t: grip + cane * (1.096 * t - 0.133), lambda t: 0.019 - 0.006 * t, wood, 47)
for i in range(9):
    p = grip + cane * (0.119 * i - 0.122)
    for k in (-1, 1):
        loop(
            p + cane * k * 0.011,
            across * 0.016,
            across2 * 0.016,
            0.004,
            iron if k == 1 else brass,
            18,
        )
sphere(grip - 0.131 * cane, (0.027, 0.027, 0.027), brass)


def bell(t, v):
    r = 0.027 + 0.028 * v * v
    return (
        heel
        + cane * (0.127 * (v - 1))
        + r * (across * cos(t * tau) + across2 * sin(t * tau))
    )


b.grid("Bell shoe", bell, 33, 14, brass)
b.grid(
    "Throat of bell",
    lambda t, v: bell(t, 1 - v)
    - 0.003 * (across * cos(t * tau) + across2 * sin(t * tau)),
    33,
    9,
    iron,
)
for v in (0.057, 0.223, 0.869, 1):
    tube(lambda t: bell(t, v), 0.0041, knot if v == 0.223 else brass, 29)
sphere(heel - 0.126 * cane, (0.027, 0.027, 0.029), iron)
# Very thin overlapping amber rings spread outward at the second note.
for i in range(3):
    b.bone = "Peal." + str(i)
    loop(hip, X * 0.37, Y * 0.37, 0.0062, amber, 51)
finish(body, rig, None)
# Reweight creases to the knee bend. The belt and the upper vest flex
# with the waist while the strap drapes from the moving shoulder.
for v in body.data.vertices:
    x, y, z = v.co
    name = body.vertex_groups[v.groups[0].group].name
    if name.startswith("Thigh"):
        s = name[5:]
        start, knee, ankle = legs[s]
        low = ease((knee.z + 0.108 - z) / 0.163)
        high = ease((z - 0.778) / 0.162)
        bind(v, {"Shin" + s: low, "Thigh" + s: 1 - low - high, "Root": high})
    if name == "Spine" and z < 1.128:
        bend = ease((z - 0.927) / 0.214)
        bind(v, {"Root": 1 - bend, "Spine": bend})
    if name == "Root" and z > 1.081:
        weight = ease((z - 1.066) / 0.258)
        bind(v, {"Root": 1 - weight, "Spine": weight})
counts = dict(Idle=94, Move=42, Attack=66, Hit=19, Victory=80, Yield=54)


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
    pace = walk * sin(p)
    breath = sin(p) * (name == "Idle")
    listen = beat("Idle", 0.104, 0.338, 0.547, 0.816)
    nod = beat("Idle", 0.601, 0.777, 0.824, 0.981)
    test = beat("Attack", 0.031, 0.157, 0.175, 19 / 66)
    tap = beat("Attack", 0.162, 19 / 66, 0.331, 0.436)
    raise_cane = beat("Attack", 0.314, 0.466, 0.473, 38 / 66)
    weigh = beat("Attack", 0.148, 0.397, 0.423, 0.578)
    peal = beat("Attack", 0.461, 38 / 66, 0.641, 0.854)
    echo = beat("Attack", 0.614, 0.729, 0.762, 0.959)
    hit = beat("Hit", 0.022, 0.146, 0.239, 0.606)
    stagger = beat("Hit", 0.191, 0.431, 0.494, 0.973)
    hoist = beat("Victory", 0.083, 0.301, 0.524, 0.78)
    judge = beat("Victory", 0.316, 0.54, 0.633, 0.811)
    clear = beat("Victory", 0.584, 0.905)
    down = beat("Yield", 0.073, 0.729)
    rest = beat("Yield", 0.481, 0.961)
    shift = V(
        (
            0.044 * pace
            + 0.018 * breath
            - 0.028 * test
            + 0.042 * tap
            - 0.051 * weigh
            + 0.083 * peal
            + 0.058 * hit
            - 0.054 * hoist
            + 0.034 * down,
            0.031 * test
            - 0.063 * tap
            + 0.023 * weigh
            - 0.181 * peal
            - 0.067 * echo
            + 0.086 * hit
            - 0.036 * judge
            - 0.101 * down,
            0.007 * breath
            - 0.023 * pace**2
            + 0.012 * test
            - 0.076 * tap
            - 0.022 * weigh
            - 0.142 * peal
            - 0.072 * echo
            - 0.056 * hit
            - 0.066 * stagger
            + 0.014 * hoist
            - 0.051 * judge
            + 0.017 * clear
            - 0.204 * down,
        )
    )
    twist = (
        0.162 * pace
        + 0.071 * listen
        + 0.103 * test
        - 0.18 * tap
        + 0.242 * raise_cane
        - 0.412 * peal
        - 0.106 * echo
        + 0.263 * hit
        - 0.213 * stagger
        + 0.14 * hoist
        - 0.183 * judge
        - 0.168 * clear
        + 0.081 * rest
    )
    lean = (
        0.038 * pace**2
        + 0.079 * listen
        + 0.049 * nod
        - 0.069 * test
        + 0.14 * tap
        - 0.13 * raise_cane
        + 0.238 * peal
        + 0.072 * echo
        - 0.266 * hit
        + 0.229 * stagger
        - 0.159 * hoist
        + 0.176 * judge
        - 0.086 * clear
        + 0.148 * down
        + 0.161 * rest
    )
    spine = (
        Q(Z, twist)
        @ Q(X, lean)
        @ Q(
            Y,
            0.044 * pace
            + 0.052 * tap
            - 0.077 * weigh
            + 0.111 * peal
            + 0.146 * hit
            - 0.062 * judge
            + 0.092 * rest,
        )
    )
    key("Root", Q(), shift)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.464 * twist
            + 0.314 * listen
            - 0.061 * nod
            + 0.119 * test
            - 0.081 * tap
            + 0.171 * peal
            + 0.113 * hit
            + 0.213 * judge
            - 0.271 * clear
            + 0.136 * rest,
        )
        @ Q(
            X,
            0.028 * breath
            + 0.113 * listen
            + 0.134 * nod
            + 0.162 * test
            + 0.071 * tap
            - 0.178 * raise_cane
            - 0.122 * peal
            + 0.137 * echo
            - 0.211 * hit
            + 0.112 * stagger
            - 0.121 * hoist
            + 0.24 * judge
            - 0.091 * clear
            + 0.124 * rest,
        )
        @ Q(
            Y,
            -0.157 * listen
            + 0.18 * tap
            - 0.089 * raise_cane
            - 0.109 * echo
            - 0.156 * judge,
        ),
    )
    key(
        "Pack",
        Q(
            X,
            0.085 * abs(pace)
            + 0.037 * breath
            + 0.119 * tap
            + 0.062 * raise_cane
            + 0.144 * peal
            - 0.053 * echo
            + 0.138 * hit
            + 0.114 * stagger
            + 0.127 * down,
        )
        @ Q(Z, -0.263 * twist),
    )
    key(
        "Flask",
        Q(
            X,
            0.148 * pace
            - 0.061 * breath
            + 0.063 * tap
            + 0.176 * weigh
            - 0.115 * peal
            + 0.324 * echo
            + 0.178 * hit
            - 0.131 * hoist
            + 0.142 * judge
            + 0.202 * rest,
        )
        @ Q(Y, 0.344 * twist),
    )
    key(
        "Lamp",
        Q(
            X,
            0.294 * pace
            - 0.054 * breath
            - 0.289 * test
            + 0.148 * weigh
            - 0.241 * peal
            + 0.237 * echo
            - 0.337 * hit
            + 0.141 * stagger
            - 0.162 * judge
            - 0.246 * rest,
        )
        @ Q(
            Y,
            0.127 * abs(pace)
            + 0.092 * test
            + 0.156 * tap
            + 0.237 * peal
            + 0.331 * hit
            + 0.163 * judge
            + 0.226 * down,
        ),
    )
    for side in (-1, 1):
        s = "." + str(side)
        start, knee, ankle = legs[s]
        toe = beat("Attack", 0.277, 0.509, 0.703, 0.941) if side > 0 else 0
        foot = (
            ankle
            + Y * (0.152 * side * cos(p) * walk - 0.186 * toe)
            + Z * (0.085 * max(0, side * pace) ** 2 + 0.385 * toe * (1 - toe))
        )
        upper, lower, ext = solve(start, knee, ankle, foot - shift - start)
        key("Thigh" + s, upper, ext)
        key("Shin" + s, upper.inverted() @ lower)
        key("Foot" + s, lower.inverted())
        key(
            "Tails" + s,
            Q(
                X,
                -0.225 * toe
                - 0.146 * side * pace
                + 0.081 * test
                - 0.122 * tap
                + 0.152 * raise_cane
                - 0.131 * peal
                + 0.156 * echo
                - 0.203 * down,
            )
            @ Q(
                Y,
                -side
                * (
                    0.061 * breath
                    + 0.111 * tap
                    + 0.132 * peal
                    + 0.094 * judge
                    + 0.214 * rest
                ),
            ),
        )
    # The ferrule stays on its low edge as Las listens. Two distinct
    # contacts, a quick test near his feet followed by the long note.
    delta = V(
        (
            0.264
            + 0.041 * pace
            + 0.094 * test
            - 0.064 * tap
            + 0.031 * raise_cane
            - 0.406 * peal
            - 0.081 * echo
            + 0.127 * hit
            - 0.209 * hoist
            + 0.172 * judge
            - 0.113 * down,
            -0.283
            + 0.071 * pace
            - 0.095 * test
            - 0.208 * tap
            - 0.124 * raise_cane
            - 0.396 * peal
            - 0.162 * echo
            - 0.127 * hit
            - 0.368 * hoist
            - 0.102 * judge
            - 0.262 * down,
            0,
        )
    )
    delta.z = -sqrt(0.994**2 - delta.length_squared)
    orient = cane.rotation_difference(delta)
    ground = 0.0046 + 0.055 * sqrt(1 - (delta.z / 0.994) ** 2)
    lift = (
        0.068 * walk
        + 0.143 * test
        + 0.397 * raise_cane
        + 0.114 * echo
        + 0.244 * hit
        + 0.516 * hoist
        + 0.083 * clear
    )
    pos = V(
        (
            0.358
            + 0.044 * pace
            + 0.036 * test
            - 0.02 * tap
            + 0.089 * raise_cane
            - 0.216 * peal
            - 0.086 * echo
            + 0.094 * hit
            - 0.171 * hoist
            + 0.023 * judge
            - 0.042 * rest,
            -0.419
            + 0.117 * pace
            + 0.049 * test
            - 0.068 * tap
            + 0.064 * raise_cane
            - 0.372 * peal
            - 0.156 * echo
            + 0.076 * hit
            - 0.164 * hoist
            - 0.079 * judge
            - 0.131 * down,
            ground - delta.z + lift,
        )
    )
    a, e, w, g = arms[1]
    shoulder = hip + shift + spine @ (a - hip)
    upper, lower, ext = solve(a, e, w, pos + orient @ (w - g) - shoulder)
    key("Arm.1", spine.inverted() @ upper, spine.inverted() @ ext)
    key("Forearm.1", upper.inverted() @ lower)
    key("Hand.1", lower.inverted() @ orient)
    key("Implement")
    # Roll the elbow under pack load while maintaining the shoulder grip.
    a, e, w, g = arms[-1]
    twist_elbow = Q(
        (w - a).normalized(),
        0.139 * pace
        + 0.058 * breath
        + 0.173 * listen
        + 0.211 * tap
        - 0.232 * raise_cane
        + 0.31 * peal
        - 0.241 * hit
        + 0.27 * hoist
        + 0.196 * rest,
    )
    key("Arm.-1", twist_elbow)
    key("Forearm.-1")
    key("Hand.-1", twist_elbow.inverted())
    key("Bridle")
    for i in range(3):
        u = (t * 66 - 37.5 - i * 2) / 10 if name == "Attack" else 0
        if u <= 0 or u >= 1:
            u = 0
        center = V((0, -1.47, 0.019))
        label = "Peal." + str(i)
        key(label, Q(), center - hip - shift)
        ctrl = rig.pose.bones[label]
        ctrl.scale = V((1, 1, max(0.0001, 1 - u**3))) * max(0.0001, 1.32 * u)
        ctrl.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
